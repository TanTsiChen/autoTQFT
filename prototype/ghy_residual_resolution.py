"""Proposal-only evidence for unresolved GHY source-local records.

The released GHY source universe deliberately preserves missing fields and
parse conflicts.  This module does not change that universe.  It builds a
separate, content-bound proposal describing what can be recovered from the raw
listing context and, for single-factor WZW coordinates, which exact Kac
validation record would supply necessary invariants if a future human-reviewed
rule authorizes that cross-source reconstruction.

The proposal grants no comparison-mapping, equivalence, source-correctness,
external-error, product-input, ingest, or writer authority.
"""

import argparse
from fractions import Fraction
import hashlib
from html.parser import HTMLParser
import json
import os
import re
import tempfile

import jsonschema

import gen_kac_query_manifest_v2 as KAC_QUERY
import ghy_online_capture as CAPTURE
import source_universe as SOURCE
import source_universe_ghy_online as GHY
import theory_candidate as CANDIDATE


SCHEMA = "ghy-residual-resolution-proposal@v1"
AUTHORITY = (
    "untrusted_ghy_residual_resolution_proposal_no_mapping_no_equivalence_"
    "no_external_error_no_writer_authority")
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_residual_resolution_proposal_v1.schema.json")
SOURCE_REGISTRY_PATH = os.path.join(REPO, "sources", "manifest.json")
_WZW = re.compile(r"^km([ABCDEFG])(\d+)_(\d+)$")
_UNRESOLVED_STATES = {"SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"}
_KINDS = (
    "WZW_COORDINATE_RECONSTRUCTION_PROPOSED",
    "BROKEN_LISTING_LOCATOR",
    "SOURCE_FIELD_CARDINALITY_CONFLICT",
    "OTHER_UNRESOLVED",
)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _proposal_id(body):
    return "ghy-residual-resolution-proposal-sha256:" + _sha(
        b"autoTQFT\0ghy-residual-resolution-proposal@v1\0" +
        _canonical_bytes(body))


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _fraction(value):
    value = Fraction(value)
    return "%d/%d" % (value.numerator, value.denominator)


def _binding(document, raw):
    return {
        "schema": document["schema"],
        "universe_id": document["universe_id"],
        "sha256": _sha(raw),
    }


def _query_binding(document, raw):
    return {
        "schema": document["schema"],
        "id": document["id"],
        "sha256": _sha(raw),
    }


def _normal_text(parts):
    return " ".join("".join(parts).split())


class _ListingParser(HTMLParser):
    """Recover anchors together with the nearest preceding bold heading."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.heading = ""
        self._bold = None
        self._anchor = None
        self.anchors = []

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "b":
            self._bold = []
        elif tag == "a":
            attrs = dict(attrs)
            self._anchor = {
                "href": attrs.get("href", ""),
                "heading": self.heading,
                "label_parts": [],
            }

    def handle_data(self, data):
        if self._bold is not None:
            self._bold.append(data)
        if self._anchor is not None:
            self._anchor["label_parts"].append(data)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "b" and self._bold is not None:
            heading = _normal_text(self._bold)
            if heading:
                self.heading = heading
            self._bold = None
        elif tag == "a" and self._anchor is not None:
            self.anchors.append({
                "href": self._anchor["href"],
                "label": _normal_text(self._anchor["label_parts"]),
                "heading": self._anchor["heading"],
            })
            self._anchor = None


def _listing_anchors(raw):
    parser = _ListingParser()
    parser.feed(raw.decode("utf-8", errors="strict"))
    parser.close()
    return parser.anchors


def _response_bytes(capture_root, response):
    return open(os.path.join(capture_root, response["body"]["file"]), "rb").read()


def _listing_occurrences(
        capture_root, capture_record, response_by_id, item_by_path):
    expected_href = capture_record["source_locator"] + ".html"
    occurrences = []
    for relative in capture_record["listing_relative_paths"]:
        response = next(
            value for value in response_by_id.values()
            if value["request_role"] == "listing" and
            value["listing_relative_path"] == relative)
        item = item_by_path[response["body"]["file"]]
        selected = [
            anchor for anchor in _listing_anchors(
                _response_bytes(capture_root, response))
            if anchor["href"] == expected_href
        ]
        if not selected:
            raise ValueError(
                "GHY residual has no exact listing anchor occurrence")
        occurrences.extend({
            "listing_relative_path": relative,
            "raw_item_id": item["item_id"],
            **anchor,
        } for anchor in selected)
    return sorted(
        occurrences,
        key=lambda row: (
            row["listing_relative_path"], row["raw_item_id"], row["href"],
            row["label"], row["heading"]))


def _m_unchecked_simple(raw):
    text = raw.decode("utf-8", errors="strict").replace("\\\n", "")
    simple, _end = GHY._bracket_content(text, "simple")
    central = GHY._single_string_field(
        text, "central_charge", required=False)
    return {
        "id": GHY._single_string_field(text, "id"),
        "declared_rank": int(GHY._single_string_field(simple, "number")),
        "weights": [
            _fraction(token.strip())
            for token in GHY._single_string_field(
                simple, "weights").split(",") if token.strip()
        ],
        "central_charge": (
            _fraction(central) if central is not None else None),
    }


def _std_unchecked_simple(raw):
    text = raw.decode("utf-8", errors="strict")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    simple = GHY._std_block(lines, "simple")
    central = GHY._std_top_value(
        lines, "central_charge", required=False)
    return {
        "id": GHY._std_top_value(lines, "id"),
        "declared_rank": int(GHY._std_child_value(simple, "%%number")),
        "weights": [
            _fraction(token.strip())
            for token in GHY._std_child_value(
                simple, "%%weights").split(",") if token.strip()
        ],
        "central_charge": (
            _fraction(central) if central is not None else None),
    }


def _cardinality_conflict(capture_root, endpoints):
    parsed = []
    parsers = {".m": _m_unchecked_simple, ".std": _std_unchecked_simple}
    for suffix in (".m", ".std"):
        response = endpoints[suffix]
        if response["http_status"] != 200:
            return None
        try:
            record = parsers[suffix](_response_bytes(capture_root, response))
        except (UnicodeError, ValueError):
            return None
        parsed.append((suffix, record))
    baseline = parsed[0][1]
    if any(record != baseline for _suffix, record in parsed[1:]):
        return None
    if baseline["declared_rank"] == len(baseline["weights"]):
        return None
    return {
        "source_record_declared_id": baseline["id"],
        "declared_simple_number": baseline["declared_rank"],
        "listed_weight_count": len(baseline["weights"]),
        "listed_weights": baseline["weights"],
        "central_charge": baseline["central_charge"],
        "agreeing_machine_representations": [
            suffix for suffix, _record in parsed],
        "exact_relation_under_test": (
            "declared_simple_number_equals_listed_weight_count"),
        "exact_contradiction": "%d != %d" % (
            baseline["declared_rank"], len(baseline["weights"])),
        "external_error_dossier_state": "NOT_CREATED_OR_RELEASED",
    }


def _kac_mapping(kac_record, kac_artifact_root):
    mappings = [
        mapping for mapping in kac_record["comparison_mappings"]
        if mapping["mapping_kind"] == "exact_necessary_invariants"
    ]
    if len(mappings) != 1 or mappings[0]["state"] != "AVAILABLE":
        raise ValueError("Kac coordinate lacks one exact-invariant mapping")
    mapping = mappings[0]
    artifact = mapping["artifact"]
    profile, raw = _load(
        os.path.join(kac_artifact_root, artifact["file"]),
        "Kac exact-invariant profile")
    SOURCE.validate_exact_reference_invariants(profile)
    if not (
            len(raw) == artifact["byte_length"] and
            _sha(raw) == artifact["sha256"] and
            profile["schema"] == artifact["schema"] and
            profile["body"]["source_record_id"] == kac_record["record_id"] and
            profile["body"]["mapping_id"] == mapping["mapping_id"]):
        raise ValueError("Kac exact-invariant artifact binding is stale")
    return {
        "record_id": kac_record["record_id"],
        "source_locator": kac_record["source_locator"],
        "mapping_id": mapping["mapping_id"],
        "profile_id": profile["profile_id"],
        "artifact": artifact,
    }


def _wzw_resolution(
        locator, occurrences, query_points, kac_by_locator, kac_artifact_root):
    match = _WZW.fullmatch(locator)
    if match is None:
        return None
    algebra_type, rank_text, level_text = match.groups()
    rank = int(rank_text)
    level = int(level_text)
    expected_label = algebra_type + rank_text
    expected_heading = "Level %d:" % level
    if not all(
            occurrence["href"] == locator + ".html" and
            occurrence["label"] == expected_label and
            occurrence["heading"] == expected_heading
            for occurrence in occurrences):
        raise ValueError(
            "GHY WZW locator, anchor label, and level heading disagree")
    point = query_points.get((algebra_type, rank, level))
    if point is None or "ghy_listing_universe" not in point[
            "selection_sources"]:
        raise ValueError("authenticated GHY WZW coordinate is absent from Kac v2")
    kac_locator = "%s%d_%d" % (algebra_type, rank, level)
    if kac_locator not in kac_by_locator:
        raise ValueError("Kac source universe omitted an authenticated coordinate")
    return {
        "state": "AVAILABLE_PROPOSAL",
        "coordinate": {
            "algebra_type": algebra_type,
            "lie_rank": rank,
            "level": level,
        },
        "coordinate_authentication": (
            "source_locator_anchor_label_and_level_heading_agree"),
        "kac_mapping": _kac_mapping(
            kac_by_locator[kac_locator], kac_artifact_root),
        "comparison_authority": (
            "proposed_exact_necessary_invariants_only_never_equivalence"),
        "release_rule_required": True,
    }


def validate(document):
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(json.load(open(
        SCHEMA_PATH, encoding="utf-8"))).validate(document)
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise ValueError("GHY residual proposal authority is stale")
    if document["proposal_id"] != _proposal_id(body):
        raise ValueError("GHY residual proposal identity is stale")
    records = body["records"]
    keys = [(row["record_id"], row["source_locator"]) for row in records]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise ValueError("GHY residual proposal records are not unique and ordered")
    counts = {kind: 0 for kind in _KINDS}
    for row in records:
        kind = row["adjudication_kind"]
        counts[kind] += 1
        if row["source_parse_state"] not in _UNRESOLVED_STATES:
            raise ValueError("resolved GHY row entered the residual proposal")
        reconstruction = row["validation_reconstruction"]
        if kind == _KINDS[0]:
            match = _WZW.fullmatch(row["source_locator"])
            coordinate = reconstruction["coordinate"]
            if match is None or coordinate != {
                    "algebra_type": match.group(1),
                    "lie_rank": int(match.group(2)),
                    "level": int(match.group(3))}:
                raise ValueError("WZW proposal coordinate is stale")
            if set(reconstruction["kac_mapping"]["artifact"]) != {
                    "file", "byte_length", "sha256", "schema",
                    "artifact_layer", "source_assertion"}:
                raise ValueError("Kac mapping artifact binding is incomplete")
        else:
            expected_reason = {
                _KINDS[1]: "BROKEN_LISTING_LOCATOR",
                _KINDS[2]: "SOURCE_FIELD_CARDINALITY_CONFLICT",
                _KINDS[3]: "NO_AUTHENTICATED_RECONSTRUCTION",
            }[kind]
            if not (
                    reconstruction["state"] == "UNRESOLVED" and
                    reconstruction["reason"] == expected_reason):
                raise ValueError(
                    "non-WZW residual classification and evidence disagree")
            if kind == _KINDS[2]:
                evidence = reconstruction["evidence"]
                declared = evidence["declared_simple_number"]
                listed = evidence["listed_weight_count"]
                if not (
                        listed == len(evidence["listed_weights"]) and
                        declared != listed and
                        evidence["exact_contradiction"] ==
                        "%d != %d" % (declared, listed)):
                    raise ValueError(
                        "source-field conflict evidence is not exact")
    summary = body["summary"]
    expected = {
        "source_residual_count": len(records),
        "wzw_coordinate_reconstruction_count": counts[_KINDS[0]],
        "broken_listing_locator_count": counts[_KINDS[1]],
        "source_field_conflict_count": counts[_KINDS[2]],
        "other_unresolved_count": counts[_KINDS[3]],
    }
    if summary != expected:
        raise ValueError("GHY residual proposal summary is stale")
    return document


def build(
        *, capture_root, ghy_universe_path, ghy_artifact_root,
        kac_universe_path, kac_artifact_root, query_manifest_path,
        source_registry_path=SOURCE_REGISTRY_PATH):
    """Build one untrusted proposal from frozen source-universe artifacts."""
    source_registry, _registry_raw = _load(
        source_registry_path, "source registry")
    capture_root = os.path.realpath(capture_root)
    capture = CAPTURE.validate_capture(capture_root)
    ghy_universe, ghy_raw = _load(
        ghy_universe_path, "GHY source universe")
    SOURCE.validate_source_universe(
        ghy_universe, artifact_root=ghy_artifact_root,
        source_registry=source_registry)
    kac_universe, kac_raw = _load(
        kac_universe_path, "Kac source universe")
    SOURCE.validate_source_universe(
        kac_universe, artifact_root=kac_artifact_root,
        source_registry=source_registry)
    if not (
            ghy_universe["body"]["source_id"] == "gannon_hoehn" and
            kac_universe["body"]["source_id"] == "kac"):
        raise ValueError("GHY residual proposal received the wrong source universe")
    query, query_raw = _load(query_manifest_path, "Kac query manifest")
    KAC_QUERY.validate(query)

    response_by_id = {
        response["request_id"]: response
        for response in capture["body"]["responses"]
    }
    capture_by_locator = {
        record["source_locator"]: record
        for record in capture["body"]["records"]
    }
    item_by_path = {
        item["relative_path"]: item
        for item in ghy_universe["body"]["source_items"]
    }
    kac_by_locator = {
        record["source_locator"]: record
        for record in kac_universe["body"]["records"]
    }
    query_points = {
        (point["algebra_type"], point["lie_rank"], point["level"]): point
        for point in query["query_points"]
    }

    records = []
    for source_record in ghy_universe["body"]["records"]:
        if source_record["parse_state"] not in _UNRESOLVED_STATES:
            continue
        locator = source_record["source_locator"]
        capture_record = capture_by_locator[locator]
        occurrences = _listing_occurrences(
            capture_root, capture_record, response_by_id, item_by_path)
        endpoints = {
            suffix: response_by_id[request_id]
            for suffix, request_id in capture_record[
                "endpoint_request_ids"].items()
        }
        endpoint_statuses = {
            suffix: endpoints[suffix]["http_status"]
            for suffix in (".html", ".m", ".std")
        }
        reconstruction = _wzw_resolution(
            locator, occurrences, query_points, kac_by_locator,
            kac_artifact_root)
        if reconstruction is not None:
            if not (
                    source_record["parse_state"] == "SOURCE_FIELD_ABSENT" and
                    set(endpoint_statuses.values()) == {404}):
                raise ValueError(
                    "WZW residual proposal expected three absent endpoints")
            kind = _KINDS[0]
        elif set(endpoint_statuses.values()) == {404} and locator.endswith("-"):
            if source_record["parse_state"] != "SOURCE_FIELD_ABSENT":
                raise ValueError(
                    "broken listing locator has an unexpected source state")
            kind = _KINDS[1]
            reconstruction = {
                "state": "UNRESOLVED",
                "reason": "BROKEN_LISTING_LOCATOR",
                "evidence": {
                    "anchor_labels": sorted(set(
                        occurrence["label"] for occurrence in occurrences)),
                    "hrefs": sorted(set(
                        occurrence["href"] for occurrence in occurrences)),
                    "all_configured_endpoints_http_404": True,
                    "inference_from_anchor_label_authorized": False,
                },
                "release_rule_required": True,
            }
        else:
            conflict = _cardinality_conflict(capture_root, endpoints)
            if conflict is not None:
                if source_record["parse_state"] != "SOURCE_PARSE_UNRESOLVED":
                    raise ValueError(
                        "cardinality conflict has an unexpected source state")
                kind = _KINDS[2]
                reconstruction = {
                    "state": "UNRESOLVED",
                    "reason": "SOURCE_FIELD_CARDINALITY_CONFLICT",
                    "evidence": conflict,
                    "release_rule_required": True,
                }
            else:
                kind = _KINDS[3]
                reconstruction = {
                    "state": "UNRESOLVED",
                    "reason": "NO_AUTHENTICATED_RECONSTRUCTION",
                    "evidence": {
                        "source_diagnostics": source_record[
                            "source_diagnostics"],
                    },
                    "release_rule_required": False,
                }
        records.append({
            "record_id": source_record["record_id"],
            "source_locator": locator,
            "source_parse_state": source_record["parse_state"],
            "source_state_preserved": True,
            "listing_occurrences": occurrences,
            "endpoint_statuses": endpoint_statuses,
            "adjudication_kind": kind,
            "validation_reconstruction": reconstruction,
        })
    records.sort(key=lambda row: (row["record_id"], row["source_locator"]))
    kind_counts = {
        kind: sum(row["adjudication_kind"] == kind for row in records)
        for kind in _KINDS
    }
    body = {
        "authority": AUTHORITY,
        "inputs": {
            "ghy_capture_id": capture["capture_id"],
            "ghy_source_universe": _binding(ghy_universe, ghy_raw),
            "kac_source_universe": _binding(kac_universe, kac_raw),
            "kac_query_manifest": _query_binding(query, query_raw),
        },
        "summary": {
            "source_residual_count": len(records),
            "wzw_coordinate_reconstruction_count": kind_counts[_KINDS[0]],
            "broken_listing_locator_count": kind_counts[_KINDS[1]],
            "source_field_conflict_count": kind_counts[_KINDS[2]],
            "other_unresolved_count": kind_counts[_KINDS[3]],
        },
        "records": records,
        "claim_boundaries": {
            "source_fields_rewritten": False,
            "comparison_mapping_released": False,
            "category_equivalence_claimed": False,
            "source_correctness_claimed": False,
            "external_error_claimed": False,
            "source_records_deduplicated": False,
            "product_input_authorized": False,
            "writer_authority": False,
        },
    }
    document = {
        "schema": SCHEMA,
        "proposal_id": _proposal_id(body),
        "body": body,
    }
    return validate(document)


def _write_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".ghy_residual_resolution.", suffix=".json", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(document, handle, indent=1, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", action="store_true")
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    parser.add_argument("--capture-root", required=True)
    parser.add_argument("--ghy-universe", required=True)
    parser.add_argument("--ghy-artifact-root", required=True)
    parser.add_argument("--kac-universe", required=True)
    parser.add_argument("--kac-artifact-root", required=True)
    parser.add_argument("--kac-query-manifest", required=True)
    parser.add_argument("--source-registry", default=SOURCE_REGISTRY_PATH)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    document = build(
        capture_root=args.capture_root,
        ghy_universe_path=args.ghy_universe,
        ghy_artifact_root=args.ghy_artifact_root,
        kac_universe_path=args.kac_universe,
        kac_artifact_root=args.kac_artifact_root,
        query_manifest_path=args.kac_query_manifest,
        source_registry_path=args.source_registry)
    if args.dry_run:
        print(json.dumps(document, indent=1, sort_keys=True))
        return 0
    if args.check:
        try:
            current, _raw = _load(args.output, "GHY residual proposal")
            validate(current)
        except (OSError, ValueError, jsonschema.ValidationError):
            print("GHY residual proposal is absent or invalid")
            return 1
        if current != document:
            print("GHY residual proposal differs from frozen inputs")
            return 1
        print("GHY residual proposal matches frozen inputs")
        return 0
    _write_atomic(args.output, document)
    print(
        "wrote GHY residual proposal records=%d WZW=%d broken=%d conflict=%d other=%d" % (
            document["body"]["summary"]["source_residual_count"],
            document["body"]["summary"][
                "wzw_coordinate_reconstruction_count"],
            document["body"]["summary"]["broken_listing_locator_count"],
            document["body"]["summary"]["source_field_conflict_count"],
            document["body"]["summary"]["other_unresolved_count"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
