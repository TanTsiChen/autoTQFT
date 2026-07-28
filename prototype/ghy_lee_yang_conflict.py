"""Primary proposal certificate for the GHY Lee--Yang cardinality conflict.

The certificate parses the official ``.m`` and ``.std`` representations,
accounts for every record in the frozen listing-defined source universe, and
records the source-format relation placed under human review.  It is a strong
dossier *candidate*, not an external-error verdict.  It cannot rewrite the
source, release a mapping, enter the product, or grant writer authority.
"""

import argparse
import hashlib
import json
import os
import tempfile

import jsonschema

import ghy_online_capture as CAPTURE
import ghy_residual_resolution as RESIDUAL
import source_universe as SOURCE
import source_universe_ghy_online as GHY
import theory_candidate as CANDIDATE


SCHEMA = "ghy-lee-yang-conflict-certificate@v1"
AUTHORITY = (
    "untrusted_strong_external_error_candidate_pending_human_review_"
    "no_release_authority")
ROLE = "PRIMARY_MACHINE_REPRESENTATIONS"
IMPLEMENTATION_ID = "ghy-m-std-cardinality-replayer@v1"
TARGET_LOCATOR = "lee_yang-.qu2"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_lee_yang_conflict_certificate_v1.schema.json")
SOURCE_REGISTRY_PATH = os.path.join(REPO, "sources", "manifest.json")
_STATES = (
    "ENDPOINTS_NOT_ALL_PRESENT",
    "REPRESENTATION_PARSE_UNRESOLVED",
    "REPRESENTATIONS_DISAGREE",
    "CARDINALITY_CONSISTENT",
    "CARDINALITY_CONFLICT",
)
_SUMMARY_KEYS = {
    "ENDPOINTS_NOT_ALL_PRESENT": "endpoints_not_all_present_count",
    "REPRESENTATION_PARSE_UNRESOLVED": (
        "representation_parse_unresolved_count"),
    "REPRESENTATIONS_DISAGREE": "representations_disagree_count",
    "CARDINALITY_CONSISTENT": "cardinality_consistent_count",
    "CARDINALITY_CONFLICT": "cardinality_conflict_count",
}
_NUMBER_LINE = "%%number: number of simple objects."
_WEIGHTS_LINE = (
    "%%weights: list of conformal weights simple objects "
    "(rational numbers modulo 1).")
_IMPLEMENTATION_PATHS = (
    "prototype/ghy_lee_yang_conflict.py",
    "prototype/ghy_online_capture.py",
    "prototype/ghy_residual_resolution.py",
    "prototype/schemas/ghy_lee_yang_conflict_certificate_v1.schema.json",
    "prototype/source_universe.py",
    "prototype/source_universe_ghy_online.py",
    "prototype/theory_candidate.py",
)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _implementation():
    sources = []
    for relative in sorted(_IMPLEMENTATION_PATHS):
        raw = open(os.path.join(REPO, relative), "rb").read()
        sources.append({"path": relative, "sha256": _sha(raw)})
    return {
        "role": ROLE,
        "implementation_id": IMPLEMENTATION_ID,
        "implementation_sha256": _sha(
            b"autoTQFT\0ghy-cardinality-primary-implementation@v1\0" +
            _canonical_bytes(sources)),
        "sources": sources,
    }


def _certificate_id(body):
    return "ghy-lee-yang-conflict-certificate-sha256:" + _sha(
        b"autoTQFT\0ghy-lee-yang-conflict-certificate@v1\0" +
        _canonical_bytes(body))


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _read(capture_root, response):
    return open(
        os.path.join(capture_root, response["body"]["file"]), "rb").read()


def _raw_binding(response, endpoint_suffix=None):
    value = {
        "request_id": response["request_id"],
        "relative_path": response["body"]["file"],
        "byte_length": response["body"]["byte_length"],
        "sha256": response["body"]["sha256"],
    }
    if endpoint_suffix is not None:
        value = {"endpoint_suffix": endpoint_suffix, **value}
    return value


def _std_source_tokens(raw):
    text = raw.decode("utf-8", errors="strict")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    simple = GHY._std_block(lines, "simple")
    return {
        "simple.number": GHY._std_child_value(simple, "%%number"),
        "simple.weights": GHY._std_child_value(simple, "%%weights"),
    }


def _record_disposition(capture_root, capture_record, response_by_id):
    endpoints = {
        suffix: response_by_id[request_id]
        for suffix, request_id in capture_record[
            "endpoint_request_ids"].items()
    }
    statuses = {
        suffix: endpoints[suffix]["http_status"]
        for suffix in (".html", ".m", ".std")
    }
    row = {
        "source_locator": capture_record["source_locator"],
        "endpoint_statuses": statuses,
        "declared_simple_number": None,
        "listed_weight_count": None,
        "diagnostic": None,
    }
    if set(statuses.values()) != {200}:
        row.update({
            "state": "ENDPOINTS_NOT_ALL_PRESENT",
            "diagnostic": "one_or_more_configured_endpoints_not_http_200",
        })
        return row, endpoints, None, None
    try:
        parsed_m = RESIDUAL._m_unchecked_simple(
            _read(capture_root, endpoints[".m"]))
        parsed_std = RESIDUAL._std_unchecked_simple(
            _read(capture_root, endpoints[".std"]))
    except (KeyError, UnicodeError, ValueError) as exc:
        row.update({
            "state": "REPRESENTATION_PARSE_UNRESOLVED",
            "diagnostic": "%s:%s" % (type(exc).__name__, str(exc)),
        })
        return row, endpoints, None, None
    if parsed_m != parsed_std:
        row.update({
            "state": "REPRESENTATIONS_DISAGREE",
            "diagnostic": "m_and_std_exact_projections_disagree",
        })
        return row, endpoints, None, None
    declared = parsed_m["declared_rank"]
    listed = len(parsed_m["weights"])
    row.update({
        "state": (
            "CARDINALITY_CONSISTENT" if declared == listed else
            "CARDINALITY_CONFLICT"),
        "declared_simple_number": declared,
        "listed_weight_count": listed,
    })
    return row, endpoints, parsed_m, _std_source_tokens(
        _read(capture_root, endpoints[".std"]))


def _summary(records):
    counts = {state: 0 for state in _STATES}
    for row in records:
        counts[row["state"]] += 1
    return {
        "source_record_count": len(records),
        **{
            _SUMMARY_KEYS[state]: counts[state]
            for state in _STATES
        },
    }


def validate(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    body = document["body"]
    if not (
            body["authority"] == AUTHORITY and
            body["implementation"] == _implementation()):
        raise ValueError("primary GHY conflict authority is stale")
    if document["certificate_id"] != _certificate_id(body):
        raise ValueError("primary GHY conflict certificate identity is stale")
    records = body["records"]
    locators = [row["source_locator"] for row in records]
    if locators != sorted(locators) or len(locators) != len(set(locators)):
        raise ValueError("primary GHY control rows are not unique and ordered")
    if body["summary"] != _summary(records):
        raise ValueError("primary GHY conflict summary is stale")
    for row in records:
        has_cardinality = row["state"] in {
            "CARDINALITY_CONSISTENT", "CARDINALITY_CONFLICT"}
        if has_cardinality != (
                row["declared_simple_number"] is not None and
                row["listed_weight_count"] is not None and
                row["diagnostic"] is None):
            raise ValueError("primary GHY row state and payload disagree")
        if row["state"] == "CARDINALITY_CONSISTENT" and (
                row["declared_simple_number"] !=
                row["listed_weight_count"]):
            raise ValueError("consistent GHY row has unequal cardinalities")
        if row["state"] == "CARDINALITY_CONFLICT" and (
                row["declared_simple_number"] ==
                row["listed_weight_count"]):
            raise ValueError("conflicting GHY row has equal cardinalities")
    target = body["target"]
    target_row = next(
        (row for row in records if row["source_locator"] == TARGET_LOCATOR),
        None)
    if not (
            target_row is not None and
            target_row["state"] == "CARDINALITY_CONFLICT" and
            target["source_locator"] == TARGET_LOCATOR and
            target["source_record_declared_id"] == TARGET_LOCATOR and
            target["declared_simple_number"] ==
            target_row["declared_simple_number"] and
            target["listed_weight_count"] ==
            target_row["listed_weight_count"] and
            target["exact_contradiction"] == "%d != %d" % (
                target_row["declared_simple_number"],
                target_row["listed_weight_count"])):
        raise ValueError("primary GHY target contradiction is stale")
    suffixes = [
        value["endpoint_suffix"]
        for value in target["raw_endpoint_artifacts"]]
    if suffixes != [".html", ".m", ".std"]:
        raise ValueError("primary GHY target endpoint bindings are incomplete")
    return document


def build(
        *, capture_root, source_universe_path, artifact_root,
        source_registry_path=SOURCE_REGISTRY_PATH):
    """Build the primary certificate from one frozen GHY snapshot."""
    source_registry, _registry_raw = _load(
        source_registry_path, "source registry")
    capture_root = os.path.realpath(capture_root)
    capture = CAPTURE.validate_capture(capture_root)
    capture_path = os.path.join(capture_root, "capture.json")
    capture_raw = open(capture_path, "rb").read()
    universe, universe_raw = _load(
        source_universe_path, "GHY source universe")
    SOURCE.validate_source_universe(
        universe, artifact_root=artifact_root,
        source_registry=source_registry)
    if universe["body"]["source_id"] != "gannon_hoehn":
        raise ValueError("GHY conflict certificate received the wrong universe")
    snapshot = SOURCE.source_snapshot_from_registry(
        "gannon_hoehn", source_registry)
    if universe["body"]["snapshot"] != snapshot:
        raise ValueError("GHY conflict source snapshot is stale")

    responses = capture["body"]["responses"]
    response_by_id = {row["request_id"]: row for row in responses}
    auxiliary = [
        row for row in responses if row["request_role"] == "source_auxiliary"]
    if len(auxiliary) != 1 or auxiliary[0]["http_status"] != 200:
        raise ValueError("GHY capture lacks one successful source glossary")
    glossary_response = auxiliary[0]
    glossary_raw = _read(capture_root, glossary_response)
    glossary_text = glossary_raw.decode("utf-8", errors="strict")
    if not (
            _NUMBER_LINE in glossary_text and
            _WEIGHTS_LINE in glossary_text):
        raise ValueError("GHY glossary does not support the reviewed relation")

    universe_by_locator = {
        row["source_locator"]: row for row in universe["body"]["records"]}
    if set(universe_by_locator) != {
            row["source_locator"] for row in capture["body"]["records"]}:
        raise ValueError("GHY capture and source universe locator sets disagree")

    records = []
    target_data = None
    for capture_record in capture["body"]["records"]:
        row, endpoints, parsed, source_tokens = _record_disposition(
            capture_root, capture_record, response_by_id)
        records.append(row)
        if capture_record["source_locator"] == TARGET_LOCATOR:
            source_record = universe_by_locator[TARGET_LOCATOR]
            if not (
                    row["state"] == "CARDINALITY_CONFLICT" and
                    parsed is not None and source_tokens is not None and
                    source_record["parse_state"] ==
                    "SOURCE_PARSE_UNRESOLVED"):
                raise ValueError(
                    "GHY Lee--Yang target is not the expected source conflict")
            target_data = {
                "record_id": source_record["record_id"],
                "source_locator": TARGET_LOCATOR,
                "source_record_declared_id": parsed["id"],
                "source_parse_state": source_record["parse_state"],
                "declared_simple_number": row["declared_simple_number"],
                "listed_weight_count": row["listed_weight_count"],
                "source_tokens": source_tokens,
                "raw_endpoint_artifacts": [
                    _raw_binding(endpoints[suffix], suffix)
                    for suffix in (".html", ".m", ".std")
                ],
                "exact_contradiction": "%d != %d" % (
                    row["declared_simple_number"],
                    row["listed_weight_count"]),
            }
    records.sort(key=lambda row: row["source_locator"])
    if target_data is None:
        raise ValueError("GHY Lee--Yang target is absent")

    body = {
        "authority": AUTHORITY,
        "implementation": _implementation(),
        "inputs": {
            "capture": {
                "capture_id": capture["capture_id"],
                "sha256": _sha(capture_raw),
            },
            "source_snapshot": snapshot,
            "source_universe": {
                "schema": universe["schema"],
                "universe_id": universe["universe_id"],
                "sha256": _sha(universe_raw),
            },
        },
        "glossary_contract": {
            "raw_artifact": _raw_binding(glossary_response),
            "number_semantics": "number of simple objects",
            "weights_semantics": (
                "list of conformal weights of the simple objects"),
            "cardinality_relation_under_review": (
                "simple.number_equals_length_of_simple.weights"),
        },
        "records": records,
        "summary": _summary(records),
        "target": target_data,
        "claim_boundaries": {
            "external_error_claimed": False,
            "human_review_complete": False,
            "source_record_rewritten": False,
            "mapping_released": False,
            "product_input_authorized": False,
            "writer_authority": False,
        },
    }
    return validate({
        "schema": SCHEMA,
        "certificate_id": _certificate_id(body),
        "body": body,
    })


def _write_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".ghy_lee_yang_primary.", suffix=".json", dir=directory)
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
    parser.add_argument("--source-universe", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--source-registry", default=SOURCE_REGISTRY_PATH)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    document = build(
        capture_root=args.capture_root,
        source_universe_path=args.source_universe,
        artifact_root=args.artifact_root,
        source_registry_path=args.source_registry)
    if args.dry_run:
        print(json.dumps(document, indent=1, sort_keys=True))
        return 0
    if args.check:
        try:
            current, _raw = _load(args.output, "GHY primary conflict certificate")
            validate(current)
        except (OSError, ValueError, jsonschema.ValidationError):
            print("GHY primary conflict certificate is absent or invalid")
            return 1
        if current != document:
            print("GHY primary conflict certificate differs from frozen inputs")
            return 1
        print("GHY primary conflict certificate matches frozen inputs")
        return 0
    _write_atomic(args.output, document)
    print(
        "wrote GHY primary conflict certificate records=%d consistent=%d "
        "conflict=%d unresolved=%d" % (
            document["body"]["summary"]["source_record_count"],
            document["body"]["summary"]["cardinality_consistent_count"],
            document["body"]["summary"]["cardinality_conflict_count"],
            document["body"]["summary"][
                "representation_parse_unresolved_count"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
