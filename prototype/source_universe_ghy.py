"""Audit-only GHY local-mirror universe generator and replayer.

The record universe is derived mechanically from every object-bearing ``.m``,
``.std``, or HTML object page in one pinned mirror. Listing pages, the glossary,
and capture logs remain exactly-once auxiliary source items. Exact rank,
conformal-weight/twist, and central-charge invariants come from the structured
``.std`` record when present; a directly parseable ``.m`` representation is
independently compared and any disagreement fails closed. The one current
object without ``.std`` is parsed from its self-contained ``.m`` record. No T
fingerprint is used for identity or deduplication.

This adapter proves completeness only relative to that local file tree. It
does not prove the official online listing universe complete and must not be
registered as the released GHY reference universe. The release path is
``ghy_online_capture.py`` plus ``source_universe_ghy_online.py``.
"""

import argparse
from fractions import Fraction
import hashlib
import json
import os
import re
import tempfile

import db_gannonhoehn as GH
import gen_sources_manifest as SOURCE_MANIFEST
import source_universe as SOURCE


UNIVERSE_DEFINITION_ID = "gannon-hoehn-local-mirror-record-model@v1"


class SourceIdentityError(ValueError):
    """The file group cannot be assigned one lossless source-local identity."""


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _m_string(raw, field):
    match = re.search(
        r'"%s"\["((?:[^"\\]|\\.)*)"\]' % re.escape(field),
        raw, flags=re.DOTALL)
    if not match:
        raise ValueError("missing %s field in .m record" % field)
    return match.group(1).replace('\\"', '"')


def _parse_m(path):
    raw = open(path, encoding="utf-8", errors="strict").read()
    raw = raw.replace("\\\n", "")
    record_id = _m_string(raw, "id")
    rank = int(_m_string(raw, "number"))
    weights = [
        Fraction(token.strip())
        for token in _m_string(raw, "weights").split(",")
        if token.strip()
    ]
    central_charge = Fraction(_m_string(raw, "central_charge"))
    if rank != len(weights):
        raise ValueError(".m rank does not equal conformal-weight count")
    return {
        "id": record_id,
        "rank": rank,
        "weights": weights,
        "c": central_charge,
    }


def _parse_std(path):
    record, reason = GH.record(path)
    if record is None:
        raise ValueError(reason)
    return {
        "id": record["id"],
        "rank": record["rank"],
        "weights": record["weights"],
        "c": record["c"],
    }


def _html_object_id(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    if not re.search(r"<LI><B>\s*mtc\s*</B>", raw, flags=re.IGNORECASE):
        return None
    match = re.search(
        r"<LI><B>\s*id\s*</B>\s*<UL><LI><A[^>]*>([^<]+)</A>",
        raw, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        raise ValueError("GHY object HTML has no parseable source id")
    return match.group(1).strip()


def _object_stems(root):
    stems = set()
    html_ids = {}
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            raise ValueError("GHY snapshot root must contain regular files only")
        stem, suffix = os.path.splitext(name)
        if suffix in {".m", ".std"}:
            stems.add(stem)
        if suffix == ".html":
            source_id = _html_object_id(path)
            if source_id is not None:
                stems.add(stem)
                html_ids[stem] = source_id
    return stems, html_ids


def _exact_record(root, stem, html_ids):
    parsed = []
    std_path = os.path.join(root, stem + ".std")
    m_path = os.path.join(root, stem + ".m")
    if os.path.isfile(std_path):
        parsed.append(("std", _parse_std(std_path)))
    if os.path.isfile(m_path):
        try:
            parsed_m = _parse_m(m_path)
        except ValueError:
            if not parsed:
                raise
        else:
            parsed.append(("m", parsed_m))
    if not parsed:
        raise ValueError("GHY object has neither parseable .std nor .m record")
    baseline = parsed[0][1]
    for representation, record in parsed[1:]:
        if record["id"] != baseline["id"]:
            raise SourceIdentityError(
                "GHY machine representations disagree on source id for %s"
                % stem)
        if record != baseline:
            raise ValueError(
                "GHY .std/.m exact fields disagree for %s (%s)" %
                (stem, representation))
    if stem in html_ids and html_ids[stem] != baseline["id"]:
        raise SourceIdentityError(
            "GHY HTML id differs from machine-record id")
    if baseline["rank"] != len(baseline["weights"]):
        raise ValueError(
            "GHY declared rank does not equal conformal-weight count")
    return baseline


def _fraction_mod(value, modulus):
    reduced = value % modulus
    return "%d/%d" % (reduced.numerator, reduced.denominator)


def _mapping_filename(record_id):
    digest = hashlib.sha256(record_id.encode("utf-8")).hexdigest()
    return "mappings/gannon_hoehn/%s.invariants.json" % digest


def _artifact_binding(artifact_root, relative):
    raw = open(os.path.join(artifact_root, relative), "rb").read()
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": SOURCE.INVARIANT_SCHEMA,
        "artifact_layer": "validation_derived",
        "source_assertion": False,
    }


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def generate(root, artifact_root, source_registry):
    """Generate one complete proposal from the pinned local mirror."""
    root = os.path.realpath(root)
    artifact_root = os.path.realpath(artifact_root)
    if not os.path.isdir(root):
        raise ValueError("GHY source root is absent")
    expected_snapshot = SOURCE.source_snapshot_from_registry(
        "gannon_hoehn", source_registry)
    tree_sha, file_count, _suffixes = SOURCE_MANIFEST.portable_tree_identity(root)
    if tree_sha != expected_snapshot["sha256"]:
        raise ValueError("GHY local tree differs from the pinned source snapshot")

    stems, html_ids = _object_stems(root)
    records = []
    parsed_by_stem = {}
    for stem in sorted(stems):
        try:
            parsed_by_stem[stem] = _exact_record(root, stem, html_ids)
        except SourceIdentityError:
            raise
        except ValueError as exc:
            parsed_by_stem[stem] = {
                "id": html_ids.get(stem, stem),
                "error": "%s: %s" % (type(exc).__name__, exc),
            }
    declared_ids = [record["id"] for record in parsed_by_stem.values()]
    if len(declared_ids) != len(set(declared_ids)):
        raise ValueError("GHY source contains duplicate declared object ids")

    files_by_stem = {stem: [] for stem in stems}
    source_items = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        stem, _suffix = os.path.splitext(name)
        record_ids = []
        if stem in stems:
            record_id = "gannon_hoehn:modular-data:%s" % (
                parsed_by_stem[stem]["id"])
            record_ids = [record_id]
            files_by_stem[stem].append("gannon_hoehn:file:%s" % name)
        source_items.append({
            "item_id": "gannon_hoehn:file:%s" % name,
            "relative_path": name,
            "byte_length": os.path.getsize(path),
            "sha256": _sha256(path),
            "classification": (
                "record_payload" if record_ids else "source_auxiliary"),
            "record_ids": record_ids,
        })
    if len(source_items) != file_count:
        raise ValueError("GHY source-file accounting differs from tree accounting")

    ordered = sorted(
        parsed_by_stem.items(), key=lambda item: item[1]["id"])
    for stem, record in ordered:
        declared_id = record["id"]
        record_id = "gannon_hoehn:modular-data:%s" % declared_id
        mapping_id = (
            "gannon_hoehn:%s:exact-invariants@v1" % declared_id)
        if "error" in record:
            invariant_mapping = {
                "mapping_id": mapping_id,
                "mapping_kind": "exact_necessary_invariants",
                "state": "UNAVAILABLE",
                "reason": "SOURCE_PARSE_UNRESOLVED",
            }
            parse_state = "SOURCE_PARSE_UNRESOLVED"
            presentation_reason = "SOURCE_PARSE_UNRESOLVED"
        else:
            body = {
                "authority": SOURCE.INVARIANT_AUTHORITY,
                "source_id": "gannon_hoehn",
                "source_record_id": record_id,
                "mapping_id": mapping_id,
                "invariants": {
                    "rank": record["rank"],
                    "twist_exponents_mod_1_multiset": [
                        _fraction_mod(value, 1)
                        for value in sorted(
                            value % 1 for value in record["weights"])
                    ],
                    "central_charge_mod_8": _fraction_mod(record["c"], 8),
                    "exact_comparison_fields": [
                        "rank", "twist_exponents_mod_1_multiset",
                        "central_charge_mod_8",
                    ],
                    "field_provenance": [
                        {
                            "field": "rank",
                            "basis": "SOURCE_EXACT_FIELD",
                        },
                        {
                            "field": "twist_exponents_mod_1_multiset",
                            "basis": (
                                "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD"),
                        },
                        {
                            "field": "central_charge_mod_8",
                            "basis": (
                                "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD"),
                        },
                    ],
                },
                "comparison_authority": (
                    "necessary_invariants_may_prove_distinctness_but_never_"
                    "equivalence"),
            }
            profile = SOURCE.seal_exact_reference_invariants(body)
            relative = _mapping_filename(record_id)
            _write_json(os.path.join(artifact_root, relative), profile)
            invariant_mapping = {
                "mapping_id": mapping_id,
                "mapping_kind": "exact_necessary_invariants",
                "state": "AVAILABLE",
                "artifact": _artifact_binding(artifact_root, relative),
            }
            parse_state = "SOURCE_PRESENT_PARSED"
            presentation_reason = "SOURCE_FIELD_ABSENT"
        records.append({
            "record_id": record_id,
            "record_kind": "modular_data_record",
            "source_locator": stem,
            "raw_item_ids": sorted(files_by_stem[stem]),
            "source_identity_assertions": sorted([
                {
                    "raw_item_id": "gannon_hoehn:file:%s%s" % (stem, suffix),
                    "field": "id",
                    "value": declared_id,
                }
                for suffix in (".html", ".m", ".std")
                if os.path.isfile(os.path.join(root, stem + suffix)) and (
                    suffix != ".html" or stem in html_ids)
            ], key=lambda assertion: (
                assertion["raw_item_id"], assertion["field"],
                assertion["value"])),
            "source_diagnostics": ([{
                "code": "MACHINE_RECORD_PARSE_UNRESOLVED",
                "raw_item_ids": sorted(files_by_stem[stem]),
            }] if "error" in record else []),
            "parent_record_ids": [],
            "parse_state": parse_state,
            "comparison_mappings": [
                invariant_mapping,
                {
                    "mapping_id": (
                        "gannon_hoehn:%s:exact-presentation@v1" % declared_id),
                    "mapping_kind": "exact_presentation",
                    "state": "UNAVAILABLE",
                    "reason": presentation_reason,
                },
            ],
        })

    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "gannon_hoehn",
        "universe_role": "external_source",
        "snapshot": expected_snapshot,
        "universe_definition_id": UNIVERSE_DEFINITION_ID,
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": len(source_items),
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": sum(
                "error" in record for record in parsed_by_stem.values()),
        },
        "source_items": source_items,
        "records": records,
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=source_registry)


def replay(document, *, source_root, artifact_root, source_registry):
    """Freshly reconstruct the full universe and every exact mapping."""
    SOURCE.validate_source_universe(
        document, artifact_root=artifact_root,
        source_registry=source_registry)
    with tempfile.TemporaryDirectory() as fresh_root:
        reconstructed = generate(source_root, fresh_root, source_registry)
    return reconstructed == document


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    source_registry = json.load(open(
        args.source_registry, encoding="utf-8"))
    if args.replay:
        document = SOURCE.load_source_universe(
            args.output, artifact_root=args.artifact_root,
            source_registry=source_registry)
        if not replay(
                document, source_root=args.source_root,
                artifact_root=args.artifact_root,
                source_registry=source_registry):
            raise SystemExit("source_universe_ghy=FAIL replay mismatch")
    else:
        document = generate(
            args.source_root, args.artifact_root, source_registry)
        _write_json(args.output, document)
    print("source_universe_ghy=PASS records=%d items=%d" % (
        len(document["body"]["records"]),
        len(document["body"]["source_items"])))


if __name__ == "__main__":
    _main()
