"""Capture the versioned local Kac external source.

``KacSourceCapture@v1`` retains official-program observations: query identity,
normalized transcript, exact source tokens, integer fusion parses and explicit
field states. It contains neither inferred exact values nor product-DB data.
``source_universe_kac`` derives the comparison fields directly from this
capture; a separately generated validation database is not required.

Example:

  KAC_BIN=/path/to/pristine/Kac8 \\
  KAC_SOURCE_CAPTURE=/path/to/external/kac_source_capture.json \\
    python3 prototype/gen_kac_reference.py --write-source-v1

Kac is third-party software (NIKHEF). Its executable, archive and captured
output stay in the external-data workspace unless redistribution is approved.
Historical mixed-layer and validation-cache artifacts remain unchanged; their
retired writers and audits are recoverable from the producing Git revisions.
"""
import argparse
import hashlib
import json
import os
import tempfile

import kac_backend as KAC

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
QUERY_MANIFEST_PATH = os.path.join(
    _REPO, "sources", "kac_query_manifest_v2.json")
SOURCE_CAPTURE_PATH = os.environ.get(
    "KAC_SOURCE_CAPTURE",
    os.path.join(_HERE, "fixtures", "kac_source_capture.json"))


def _sha_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _positive_sorted_unique(values):
    return (
        isinstance(values, list) and values and
        all(isinstance(value, int) and not isinstance(value, bool) and value > 0
            for value in values) and
        values == sorted(set(values))
    )


def _load_query_manifest(path=QUERY_MANIFEST_PATH):
    with open(path) as handle:
        document = json.load(handle)
    admission = document.get("admission_window")
    policy = document.get("source_capture_policy")
    layers = document.get("artifact_layer_contract")
    if (
        document.get("schema") not in {
            "kac-query-manifest@v1", "kac-query-manifest@v2"} or
        not isinstance(document.get("id"), str) or
        document.get("query_family") != "single_factor_affine_wzw" or
        document.get("source_database") != "Kac" or
        document.get("retain_every_query_point") is not True or
        document.get("capability_boundary") is not False or
        not isinstance(admission, dict) or
        admission.get("source_membership_boundary") is not False or
        admission.get("kac_capability_boundary") is not False or
        not isinstance(policy, dict) or
        policy.get("no_backfill") is not True or
        policy.get("missing_field_state") != KAC.SOURCE_FIELD_ABSENT or
        policy.get("unrequested_field_state") != KAC.SOURCE_NOT_REQUESTED or
        not isinstance(layers, dict) or
        set(layers) != {
            "external_source_capture",
            "validation_derived",
            "product_database",
        }
    ):
        raise ValueError("Kac query manifest has invalid layer/scope semantics")
    if policy.get("metadata_fields") != [
            "header", "display", "central_charge"]:
        raise ValueError("Kac metadata field request is not canonical")
    if policy.get("full_data_fields") != [
            "header", "display", "central_charge", "s_matrix", "fusion"]:
        raise ValueError("Kac full-data field request is not canonical")
    if document["schema"] == "kac-query-manifest@v1":
        types_ranks = document.get("types_ranks")
        if (
            not isinstance(types_ranks, dict) or not types_ranks or
            any(not isinstance(kind, str) or not _positive_sorted_unique(ranks)
                for kind, ranks in types_ranks.items()) or
            not _positive_sorted_unique(document.get("levels"))
        ):
            raise ValueError(
                "Kac query manifest has an invalid finite query grid")
    else:
        points = document.get("query_points")
        keys = []
        if not isinstance(points, list) or not points:
            raise ValueError("Kac query manifest has no explicit query points")
        for point in points:
            if set(point) != {
                    "algebra_type", "lie_rank", "level",
                    "selection_sources"}:
                raise ValueError("Kac explicit query point is malformed")
            key = (
                point["algebra_type"], point["lie_rank"], point["level"])
            if not (
                    key[0] in "ABCDEFG" and len(key[0]) == 1 and
                    all(isinstance(value, int) and not isinstance(value, bool)
                        and value > 0 for value in key[1:])):
                raise ValueError("Kac explicit query coordinate is invalid")
            keys.append(key)
        if keys != sorted(set(keys)):
            raise ValueError(
                "Kac explicit query points are duplicated or unordered")
    max_primaries = admission.get("max_primaries")
    if (
        not isinstance(max_primaries, int) or isinstance(max_primaries, bool) or
        max_primaries <= 0
    ):
        raise ValueError("Kac query manifest has an invalid data-depth window")
    return document


QUERY_MANIFEST = _load_query_manifest()
if QUERY_MANIFEST["schema"] == "kac-query-manifest@v1":
    QUERY_POINTS = tuple(
        (kind, rank, level)
        for kind, ranks in QUERY_MANIFEST["types_ranks"].items()
        for rank in ranks for level in QUERY_MANIFEST["levels"])
else:
    QUERY_POINTS = tuple(
        (point["algebra_type"], point["lie_rank"], point["level"])
        for point in QUERY_MANIFEST["query_points"])
MAX_PRIMARIES = QUERY_MANIFEST["admission_window"]["max_primaries"]

_NAMES = {
    ("A", 1): "SU(2)", ("A", 2): "SU(3)", ("A", 3): "SU(4)",
    ("A", 4): "SU(5)", ("A", 5): "SU(6)", ("A", 6): "SU(7)",
    ("A", 7): "SU(8)", ("A", 8): "SU(9)",
    ("B", 2): "SO(5)", ("B", 3): "SO(7)", ("B", 4): "SO(9)",
    ("C", 2): "Sp(4)", ("C", 3): "Sp(6)", ("C", 4): "Sp(8)",
    ("D", 4): "SO(8)", ("D", 5): "SO(10)",
    ("G", 2): "(G2)", ("F", 4): "(F4)",
    ("E", 6): "(E6)", ("E", 7): "(E7)", ("E", 8): "(E8)",
}


def _name(kind, rank, level):
    return "%s_%d" % (
        _NAMES.get((kind, rank), "%s%d" % (kind, rank)), level)


def _source_id(kind, rank, level, manifest_id=None):
    manifest_id = QUERY_MANIFEST["id"] if manifest_id is None else manifest_id
    return "KAC:%s:%s:%d:%d" % (manifest_id, kind, rank, level)


def _field_tokens(observation):
    """Small exact projection used only to compare two observations."""
    fields = observation.get("fields", {})
    header = fields.get("header", {})
    display = fields.get("display", {})
    central = fields.get("central_charge", {})
    return {
        "n_primaries": header.get("n_primaries"),
        "display_tokens": [
            (
                row.get("label"),
                row.get("dynkin_label_token"),
                row.get("weight_decimal_token"),
                row.get("conformal_weight_token"),
            )
            for row in display.get("rows", [])
        ],
        "central_charge_token": central.get("token"),
    }


def _capture_record(capture, kind, rank, level, max_primaries):
    """Capture one manifest query, retaining both observations when probed twice."""
    source_id = _source_id(kind, rank, level)
    metadata = capture(kind, rank, level, False)
    header = metadata.get("fields", {}).get("header", {})
    n_primaries = (
        header.get("n_primaries")
        if header.get("state") == KAC.SOURCE_PRESENT_PARSED else None)
    record = {
        "source_record_id": source_id,
        "source_database": "Kac",
        "query": {
            "family": "single_factor_affine_wzw",
            "algebra_type": kind,
            "lie_rank": rank,
            "level": level,
        },
        "display_name": _name(kind, rank, level),
        "source_membership": "RETAINED_QUERY_POINT",
        "data_depth_window": {
            "max_primaries": max_primaries,
            "source_membership_boundary": False,
        },
    }
    if n_primaries is not None and n_primaries <= max_primaries:
        full = capture(kind, rank, level, True)
        repeat_status = (
            "EXACT_TOKEN_MATCH"
            if _field_tokens(metadata) == _field_tokens(full)
            else "REPEATED_QUERY_MISMATCH_UNRESOLVED")
        record.update({
            "capture_depth": "FULL_S_AND_FUSION_REQUESTED",
            "canonical_observation": "full_capture",
            "observations": {
                "metadata_probe": metadata,
                "full_capture": full,
            },
            "repeat_query_consistency": repeat_status,
            "n_primaries": n_primaries,
            "record_status": (
                full.get("capture_status")
                if repeat_status == "EXACT_TOKEN_MATCH"
                else repeat_status),
        })
    else:
        record.update({
            "capture_depth": (
                "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW"
                if n_primaries is not None
                else "METADATA_ONLY_HEADER_UNRESOLVED"),
            "canonical_observation": "metadata_capture",
            "observations": {"metadata_capture": metadata},
            "repeat_query_consistency": "NOT_APPLICABLE",
            "n_primaries": n_primaries,
            "record_status": metadata.get(
                "capture_status", KAC.SOURCE_CALL_FAILED),
        })
    return record


def _build_source_capture(
        capture=KAC.capture_source_record, types_ranks=None,
        levels=None, max_primaries=MAX_PRIMARIES, progress=None,
        query_points=None):
    """Build every query record without exactifying or dropping any point."""
    if query_points is not None and (
            types_ranks is not None or levels is not None):
        raise ValueError("choose an explicit query or a Cartesian test grid")
    if query_points is None and types_ranks is None and levels is None:
        points = QUERY_POINTS
        default_query = max_primaries == MAX_PRIMARIES
        coordinate_summary = {
            "query_coordinate_mode": "EXPLICIT_VERSIONED_POINTS",
            "query_points": [
                {"algebra_type": kind, "lie_rank": rank, "level": level}
                for kind, rank, level in points],
        }
    elif query_points is not None:
        points = tuple(tuple(point) for point in query_points)
        default_query = (
            points == QUERY_POINTS and max_primaries == MAX_PRIMARIES)
        coordinate_summary = {
            "query_coordinate_mode": "EXPLICIT_PARAMETERIZED_POINTS",
            "query_points": [
                {"algebra_type": kind, "lie_rank": rank, "level": level}
                for kind, rank, level in points],
        }
    else:
        if types_ranks is None or levels is None:
            raise ValueError("Cartesian Kac query requires ranks and levels")
        types_ranks = {
            kind: tuple(ranks) for kind, ranks in types_ranks.items()}
        levels = tuple(levels)
        points = tuple(
            (kind, rank, level)
            for kind, ranks in types_ranks.items()
            for rank in ranks for level in levels)
        default_query = False
        coordinate_summary = {
            "query_coordinate_mode": "CARTESIAN_PARAMETERIZED_TEST_GRID",
            "types_ranks": {
                kind: list(ranks) for kind, ranks in types_ranks.items()},
            "levels": list(levels),
        }
    if (
            not points or list(points) != sorted(set(points)) or
            any(
                kind not in "ABCDEFG" or len(kind) != 1 or
                not isinstance(rank, int) or isinstance(rank, bool) or rank <= 0 or
                not isinstance(level, int) or isinstance(level, bool) or level <= 0
                for kind, rank, level in points)):
        raise ValueError("Kac query point projection is invalid")
    manifest_id = (
        QUERY_MANIFEST["id"]
        if default_query else "parameterized-nonproduction-query")
    records = []
    for kind, rank, level in points:
        record = _capture_record(
            capture, kind, rank, level, max_primaries)
        if not default_query:
            record["source_record_id"] = _source_id(
                kind, rank, level, manifest_id=manifest_id)
        records.append(record)
        if progress is not None:
            progress(record)

    expected_points = len(points)
    ids = [record["source_record_id"] for record in records]
    if len(records) != expected_points or len(ids) != len(set(ids)):
        raise RuntimeError("Kac query projection is incomplete or has duplicate IDs")
    statuses = sorted({record["record_status"] for record in records})
    counts = {
        status: sum(record["record_status"] == status for record in records)
        for status in statuses
    }
    capture_terminal = all(
        record["record_status"] == "SOURCE_CAPTURE_COMPLETE"
        for record in records)
    query_contract = {
        "id": manifest_id,
        "schema": (
            QUERY_MANIFEST["schema"] if default_query else
            "kac-query-manifest@v1"),
        "manifest_sha256": (
            _sha_file(QUERY_MANIFEST_PATH) if default_query else None),
        "path": (
            "sources/kac_query_manifest_v2.json" if default_query else None),
        "capability_boundary": False,
        "source_membership_boundary": False,
    }
    document = {
        "schema": "KacSourceCapture@v1",
        "artifact_layer": "external_source_capture",
        "source_database": "Kac",
        "generated_by": (
            "pinned official Kac program via immutable KAC_BIN execution copy; "
            "the binary is not redistributed"),
        "layer_contract": (
            "Only Kac observations are stored here. Raw source tokens, "
            "explicit field absence and parse state are preserved; autoTQFT "
            "exactification or missing-data reconstruction is forbidden."),
        "query_contract": query_contract,
        "capture_summary": {
            **coordinate_summary,
            "full_data_max_primaries": max_primaries,
            "n_query_points": expected_points,
            "n_records": len(records),
            "query_projection_complete": True,
            "capture_terminal": capture_terminal,
            "record_status_counts": counts,
        },
        "records": records,
    }
    validate_source_capture(document)
    return document


def _all_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _all_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _all_keys(child)


def validate_source_capture(document):
    """Enforce the source/derived boundary and internal source bindings."""
    if (
        document.get("schema") != "KacSourceCapture@v1" or
        document.get("artifact_layer") != "external_source_capture"
    ):
        raise ValueError("invalid Kac source-capture layer identity")
    forbidden = {
        "central_charge_exact",
        "conformal_weights_exact",
        "twist_exponents_mod_1",
        "quantum_dimensions_from_printed_s",
        "exact_s_reconstruction",
        "f_symbols",
        "r_symbols",
        "validation_status",
    }
    leaked = sorted(forbidden.intersection(_all_keys(document)))
    if leaked:
        raise ValueError(
            "validation-derived keys leaked into Kac source capture: %s" %
            ", ".join(leaked))
    records = document.get("records")
    summary = document.get("capture_summary")
    if not isinstance(records, list) or not isinstance(summary, dict):
        raise ValueError("Kac source capture lacks records or summary")
    if (
        summary.get("n_records") != len(records) or
        summary.get("n_query_points") != len(records) or
        summary.get("query_projection_complete") is not True
    ):
        raise ValueError("Kac source query projection is not complete")
    ids = [record.get("source_record_id") for record in records]
    if (
        any(not isinstance(source_id, str) or not source_id
            for source_id in ids) or
        len(ids) != len(set(ids))
    ):
        raise ValueError("Kac source record IDs are absent or duplicated")
    allowed_states = {
        KAC.SOURCE_PRESENT_PARSED,
        KAC.SOURCE_FIELD_ABSENT,
        KAC.SOURCE_PARSE_UNRESOLVED,
        KAC.SOURCE_NOT_REQUESTED,
        KAC.SOURCE_CALL_FAILED,
    }
    expected_fields = {
        "header", "display", "central_charge", "s_matrix", "fusion"}
    for record in records:
        observations = record.get("observations")
        canonical = record.get("canonical_observation")
        if (
            not isinstance(observations, dict) or
            canonical not in observations
        ):
            raise ValueError("Kac source record lacks a canonical observation")
        for observation in observations.values():
            fields = observation.get("fields")
            if not isinstance(fields, dict) or set(fields) != expected_fields:
                raise ValueError("Kac observation has an invalid field set")
            if any(
                    field.get("state") not in allowed_states
                    for field in fields.values()):
                raise ValueError("Kac observation has an invalid field state")
            transcript = observation.get("normalized_transcript")
            digest = observation.get("normalized_transcript_sha256")
            if transcript is None:
                if digest is not None:
                    raise ValueError("absent Kac transcript has a digest")
            elif (
                not isinstance(transcript, str) or
                hashlib.sha256(transcript.encode("utf-8")).hexdigest() != digest
            ):
                raise ValueError("Kac normalized transcript digest mismatch")
    return True


def _write_json_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".%s." % os.path.basename(path),
        suffix=".json", dir=directory)
    try:
        with os.fdopen(fd, "w") as handle:
            os.fchmod(handle.fileno(), 0o644)
            json.dump(document, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _compare(path, candidate, label):
    try:
        with open(path) as handle:
            current = json.load(handle)
    except (OSError, ValueError):
        print(label, "is missing or unreadable")
        return 1
    if current != candidate:
        print(label, "differs from the regenerated candidate")
        return 1
    print(label, "matches the regenerated candidate")
    return 0


def _summary(document):
    summary = document["capture_summary"]
    return (
        "%d/%d query records retained; terminal=%s; statuses=%s" %
        (summary["n_records"], summary["n_query_points"],
         summary["capture_terminal"], summary["record_status_counts"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description="capture versioned Kac source data")
    action = parser.add_mutually_exclusive_group(required=True)
    for flag in ("dry-run-source-v1", "check-source-v1", "write-source-v1"):
        action.add_argument("--" + flag, action="store_true")
    parser.add_argument(
        "--output", default=SOURCE_CAPTURE_PATH,
        help="source-capture output (outside the checkout)")
    args = parser.parse_args(argv)
    if not KAC._runnable():
        print(
            "Kac not available. Set KAC_BIN to the pristine local "
            "executable; it is not bundled.")
        return 2

    def progress(record):
        query = record["query"]
        print(
            "  %-10s %s%d k=%d  n=%s depth=%s status=%s" %
            (record["display_name"], query["algebra_type"],
             query["lie_rank"], query["level"],
             record.get("n_primaries"), record["capture_depth"],
             record["record_status"]))

    print("Capturing Kac query", QUERY_MANIFEST["id"])
    document = _build_source_capture(progress=progress)
    if args.dry_run_source_v1:
        print("dry-run:", _summary(document), "-- no artifact bytes written")
        return 0
    if args.check_source_v1:
        return _compare(args.output, document, "Kac source capture")
    _write_json_atomic(args.output, document)
    print("wrote Kac source capture:", _summary(document))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
