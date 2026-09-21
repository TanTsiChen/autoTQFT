"""Lossless source-local universe for a versioned Kac program capture.

The universe is the explicit query projection retained by
``KacSourceCapture@v1``.  Every query remains a distinct source-local record;
records are never merged with GHY rows or autoTQFT objects.  Exact comparison
profiles are validation-derived and bind rank and conformal weights to the
captured transcript, fusion coefficients to lossless integer parses when they
were requested, and central charge to the affine WZW theorem applied to the
captured Lie coordinates.  Per-field provenance keeps those claims distinct.

This adapter proves neither source correctness nor category equivalence and
has no product-database authority.
"""

from fractions import Fraction
import argparse
import hashlib
import json
import os
import tempfile

import gen_kac_reference as KAC_REFERENCE
import source_universe as SOURCE
from autotqft.evidence import exact_json as CI


LOGICAL_CAPTURE_PATH = "kac_source_capture.json"


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path, label):
    raw = open(path, "rb").read()
    return CI.loads_source_json(
        raw, label, allow_float=False), raw


def _canonical_document_sha(document):
    return _sha256(json.dumps(
        document, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8"))


def _item_id():
    return "kac:item-sha256:" + _sha256(
        b"autoTQFT\0kac-source-item@v1\0" +
        LOGICAL_CAPTURE_PATH.encode("ascii"))


def _fraction_mod(value, modulus):
    reduced = Fraction(value) % modulus
    return "%d/%d" % (reduced.numerator, reduced.denominator)


def _mapping_filename(record_id):
    return "mappings/kac/%s.invariants.json" % _sha256(
        record_id.encode("utf-8"))


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _artifact_binding(artifact_root, relative):
    raw = open(os.path.join(artifact_root, relative), "rb").read()
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": _sha256(raw),
        "schema": SOURCE.INVARIANT_SCHEMA,
        "artifact_layer": "validation_derived",
        "source_assertion": False,
    }


def _fusion_tensor(source_record):
    observation = source_record["observations"][
        source_record["canonical_observation"]]
    field = observation["fields"]["fusion"]
    if field["state"] != "SOURCE_PRESENT_PARSED":
        return None
    rank = source_record["n_primaries"]
    if len(field["rows"]) != rank * (rank + 1) // 2:
        raise ValueError("Kac fusion source does not contain every pair")
    coefficients = {}
    for row in field["rows"]:
        left, right = row["left"], row["right"]
        for a, b in ((left, right), (right, left)):
            for term in row["terms"]:
                key = (a, b, term["label"])
                value = term["multiplicity"]
                if key in coefficients and coefficients[key] != value:
                    raise ValueError("Kac commutative fusion expansion disagrees")
                coefficients[key] = value
    labels = [str(index) for index in range(rank)]
    return {
        "labels": labels,
        "unit": "0",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())
        ],
        "zero_coefficients_implicit": True,
    }


def _record_profile(source_record, derived_entry):
    rank = source_record["n_primaries"]
    twists = sorted(
        Fraction(value) % 1
        for value in derived_entry["conformal_weights_exact"])
    if len(twists) != rank:
        raise ValueError("Kac exact weight count differs from source rank")
    invariants = {
        "rank": rank,
        "twist_exponents_mod_1_multiset": [
            _fraction_mod(value, 1) for value in twists],
        "central_charge_mod_8": _fraction_mod(
            derived_entry["central_charge_exact"], 8),
    }
    fusion = _fusion_tensor(source_record)
    if fusion is not None:
        invariants["fusion_tensor"] = fusion
    field_order = (
        "rank", "fusion_tensor", "twist_exponents_mod_1_multiset",
        "central_charge_mod_8")
    invariants["exact_comparison_fields"] = [
        field for field in field_order if field in invariants]
    bases = {
        "rank": "SOURCE_EXACT_FIELD",
        "fusion_tensor": "SOURCE_EXACT_FIELD",
        "twist_exponents_mod_1_multiset": (
            "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD"),
        "central_charge_mod_8": (
            "EXACT_THEOREM_DERIVATION_FROM_SOURCE_COORDINATES"),
    }
    invariants["field_provenance"] = [
        {"field": field, "basis": bases[field]}
        for field in invariants["exact_comparison_fields"]
    ]
    return invariants


def _record_assertions(source_record, raw_item_id, expected_binary_sha):
    query = source_record["query"]
    observations = source_record["observations"]
    for observation in observations.values():
        if observation.get("query") != query:
            raise ValueError("Kac observation query differs from its record")
        if observation.get("source_binary_sha256") != expected_binary_sha:
            raise ValueError("Kac observation names another source binary")
    values = {
        "query.algebra_type": query["algebra_type"],
        "query.lie_rank": str(query["lie_rank"]),
        "query.level": str(query["level"]),
        "source_binary_sha256": expected_binary_sha,
    }
    return [
        {"raw_item_id": raw_item_id, "field": field, "value": value}
        for field, value in sorted(values.items())
    ]


def generate(capture_path, validation_path, artifact_root, source_registry):
    """Generate one typed Kac universe from pinned source/derived artifacts."""
    capture, capture_raw = _load(capture_path, "Kac source capture")
    derived, derived_raw = _load(
        validation_path, "Kac validation-derived artifact")
    KAC_REFERENCE._validate_source_capture(capture)
    KAC_REFERENCE._validate_validation_derived(derived, capture)
    expected_snapshot = SOURCE.source_snapshot_from_registry(
        "kac", source_registry)
    kac_pin = source_registry["sources"]["kac"]
    if _sha256(capture_raw) != expected_snapshot["sha256"]:
        raise ValueError("Kac source capture differs from its registry pin")
    validation_pin = kac_pin["validation_derived_snapshot"]
    if (
            _sha256(derived_raw) != validation_pin["sha256"] or
            _canonical_document_sha(capture) !=
            validation_pin["source_document_sha256"]):
        raise ValueError("Kac validation-derived artifact is not pinned")

    records_by_id = {
        record["source_record_id"]: record
        for record in capture["records"]}
    entries_by_id = {
        entry["source_record_id"]: entry
        for entry in derived["entries"]}
    unresolved_by_id = {
        entry["source_record_id"]: entry
        for entry in derived["unresolved_source_records"]}
    if set(entries_by_id).union(unresolved_by_id) != set(records_by_id):
        raise ValueError("Kac derived partition differs from source records")

    raw_item_id = _item_id()
    expected_binary_sha = kac_pin["pristine_binary_sha256"]
    records = []
    for record_id, source_record in records_by_id.items():
        query = source_record["query"]
        locator = "%s%d_%d" % (
            query["algebra_type"], query["lie_rank"], query["level"])
        assertions = _record_assertions(
            source_record, raw_item_id, expected_binary_sha)
        diagnostics = []
        if source_record["capture_depth"] != "FULL_S_AND_FUSION_REQUESTED":
            diagnostics.append({
                "code": (
                    "FULL_S_AND_FUSION_NOT_REQUESTED_BY_VERSIONED_DATA_DEPTH"),
                "raw_item_ids": [raw_item_id],
            })
        invariant_id = "kac:%s:exact-invariants@v1" % locator
        if record_id in entries_by_id:
            profile = SOURCE.seal_exact_reference_invariants({
                "authority": SOURCE.INVARIANT_AUTHORITY,
                "source_id": "kac",
                "source_record_id": record_id,
                "mapping_id": invariant_id,
                "invariants": _record_profile(
                    source_record, entries_by_id[record_id]),
                "comparison_authority": (
                    "necessary_invariants_may_prove_distinctness_but_never_"
                    "equivalence"),
            })
            relative = _mapping_filename(record_id)
            _write_json(os.path.join(artifact_root, relative), profile)
            invariant_mapping = {
                "mapping_id": invariant_id,
                "mapping_kind": "exact_necessary_invariants",
                "state": "AVAILABLE",
                "artifact": _artifact_binding(artifact_root, relative),
            }
            parse_state = "SOURCE_PRESENT_PARSED"
        else:
            unresolved = unresolved_by_id[record_id]
            diagnostics.append({
                "code": "VALIDATION_MAPPING_%s" % unresolved["status"],
                "raw_item_ids": [raw_item_id],
            })
            invariant_mapping = {
                "mapping_id": invariant_id,
                "mapping_kind": "exact_necessary_invariants",
                "state": "UNAVAILABLE",
                "reason": "SOURCE_PARSE_UNRESOLVED",
            }
            parse_state = "SOURCE_PARSE_UNRESOLVED"
        records.append({
            "record_id": record_id,
            "record_kind": "wzw_query_record",
            "source_locator": locator,
            "raw_item_ids": [raw_item_id],
            "source_identity_assertions": assertions,
            "source_diagnostics": sorted(
                diagnostics,
                key=lambda value: (value["code"], value["raw_item_ids"])),
            "parent_record_ids": [],
            "parse_state": parse_state,
            "comparison_mappings": sorted([
                invariant_mapping,
                {
                    "mapping_id": "kac:%s:exact-presentation@v1" % locator,
                    "mapping_kind": "exact_presentation",
                    "state": "UNAVAILABLE",
                    "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
                },
            ], key=lambda value: value["mapping_id"]),
        })
    records.sort(key=lambda value: value["record_id"])
    source_item = {
        "item_id": raw_item_id,
        "relative_path": LOGICAL_CAPTURE_PATH,
        "byte_length": len(capture_raw),
        "sha256": _sha256(capture_raw),
        "classification": "shared_record_support",
        "record_ids": [record["record_id"] for record in records],
    }
    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "kac",
        "universe_role": "external_source",
        "snapshot": expected_snapshot,
        "universe_definition_id": (
            "kac-versioned-query-universe:" + capture["query_contract"]["id"]),
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": 1,
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": sum(
                record["parse_state"] != "SOURCE_PRESENT_PARSED"
                for record in records),
        },
        "source_items": [source_item],
        "records": records,
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=source_registry)


def replay(
        document, *, capture_path, validation_path, artifact_root,
        source_registry):
    SOURCE.validate_source_universe(
        document, artifact_root=artifact_root,
        source_registry=source_registry)
    with tempfile.TemporaryDirectory() as fresh_root:
        reconstructed = generate(
            capture_path, validation_path, fresh_root, source_registry)
    return reconstructed == document


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", required=True)
    parser.add_argument("--validation-derived", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    source_registry = json.load(open(
        args.source_registry, encoding="utf-8"))
    if args.replay:
        document, _comparisons = SOURCE.load_source_universe(
            args.output, artifact_root=args.artifact_root,
            source_registry=source_registry)
        if not replay(
                document, capture_path=args.capture,
                validation_path=args.validation_derived,
                artifact_root=args.artifact_root,
                source_registry=source_registry):
            raise SystemExit("source_universe_kac=FAIL replay mismatch")
    else:
        document = generate(
            args.capture, args.validation_derived,
            args.artifact_root, source_registry)
        _write_json(args.output, document)
    print("source_universe_kac=PASS records=%d unresolved=%d" % (
        len(document["body"]["records"]),
        document["body"]["enumeration"]["unresolved_source_record_count"]))


if __name__ == "__main__":
    _main()
