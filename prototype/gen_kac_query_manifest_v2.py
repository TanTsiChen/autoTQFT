"""Generate the expanded finite Kac query from baseline plus frozen GHY WZW rows.

This is an external-validation query only.  It mechanically projects every
single-factor ``km<type><rank>_<level>`` source locator in the pinned GHY
listing universe and unions those coordinates with the v1 Kac baseline.  A
nonmatching GHY ``km`` locator remains explicitly deferred rather than being
guessed or dropped.  The resulting finite list is a versioned validation
scope, never Kac's capability boundary and never a blind-product input.
"""

import argparse
import hashlib
import json
import os
import re
import tempfile

import ghy_online_capture as GHY_CAPTURE
import gen_sources_manifest as SOURCE_MANIFEST
import theory_candidate as CANDIDATE


SCHEMA = "kac-query-manifest@v2"
MANIFEST_ID = "kac-single-factor-wzw-baseline-plus-ghy-v2"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
BASELINE_PATH = os.path.join(REPO, "sources", "kac_query_manifest_v1.json")
SOURCE_MANIFEST_PATH = os.path.join(REPO, "sources", "manifest.json")
OUTPUT_PATH = os.path.join(REPO, "sources", "kac_query_manifest_v2.json")
_KM = re.compile(r"^km([ABCDEFG])(\d+)_(\d+)$")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _baseline_points(document):
    if (
            document.get("schema") != "kac-query-manifest@v1" or
            document.get("id") != "kac-single-factor-wzw-baseline-v1"):
        raise ValueError("unexpected Kac baseline query manifest")
    return {
        (kind, rank, level)
        for kind, ranks in document["types_ranks"].items()
        for rank in ranks for level in document["levels"]
    }


def validate(document):
    if (
            document.get("schema") != SCHEMA or
            document.get("id") != MANIFEST_ID or
            document.get("query_family") != "single_factor_affine_wzw" or
            document.get("source_database") != "Kac" or
            document.get("retain_every_query_point") is not True or
            document.get("capability_boundary") is not False):
        raise ValueError("expanded Kac query has invalid top-level semantics")
    admission = document.get("admission_window", {})
    if not (
            admission.get("source_membership_boundary") is False and
            admission.get("kac_capability_boundary") is False and
            isinstance(admission.get("max_primaries"), int) and
            not isinstance(admission.get("max_primaries"), bool) and
            admission["max_primaries"] > 0):
        raise ValueError("expanded Kac data-depth window is invalid")
    points = document.get("query_points")
    if not isinstance(points, list) or not points:
        raise ValueError("expanded Kac query has no points")
    keys = []
    for point in points:
        if set(point) != {
                "algebra_type", "lie_rank", "level", "selection_sources"}:
            raise ValueError("expanded Kac query point has unexpected fields")
        key = (point["algebra_type"], point["lie_rank"], point["level"])
        if not (
                key[0] in "ABCDEFG" and len(key[0]) == 1 and
                all(isinstance(value, int) and not isinstance(value, bool) and
                    value > 0 for value in key[1:]) and
                point["selection_sources"] == sorted(set(
                    point["selection_sources"])) and
                set(point["selection_sources"]).issubset({
                    "baseline_v1", "ghy_listing_universe"}) and
                point["selection_sources"]):
            raise ValueError("expanded Kac query point is malformed")
        keys.append(key)
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise ValueError("expanded Kac query points are not unique and ordered")
    provenance = document.get("selection_provenance", {})
    summary = provenance.get("union_summary", {})
    baseline_count = sum(
        "baseline_v1" in point["selection_sources"] for point in points)
    ghy_count = sum(
        "ghy_listing_universe" in point["selection_sources"] for point in points)
    overlap = sum(
        set(point["selection_sources"]) == {
            "baseline_v1", "ghy_listing_universe"}
        for point in points)
    if summary != {
            "baseline_query_point_count": baseline_count,
            "ghy_single_factor_query_point_count": ghy_count,
            "overlap_query_point_count": overlap,
            "union_query_point_count": len(points)}:
        raise ValueError("expanded Kac query summary is stale")
    unmatched = provenance.get("ghy_unmapped_km_source_locators")
    if (
            not isinstance(unmatched, list) or
            unmatched != sorted(set(unmatched)) or
            any(not isinstance(value, str) or not value.startswith("km")
                for value in unmatched)):
        raise ValueError("expanded Kac query has invalid deferred GHY locators")
    return document


def build(
        capture_root, *, baseline_path=BASELINE_PATH,
        source_manifest_path=SOURCE_MANIFEST_PATH):
    baseline, baseline_raw = _load(
        baseline_path, "Kac baseline query manifest")
    baseline_points = _baseline_points(baseline)
    source_manifest, _source_manifest_raw = _load(
        source_manifest_path, "external source manifest")
    ghy_pin = source_manifest["sources"]["gannon_hoehn"]
    capture = GHY_CAPTURE.validate_capture(capture_root)
    tree_sha, _count, _suffixes = SOURCE_MANIFEST.portable_tree_identity(
        capture_root)
    if not (
            tree_sha == ghy_pin["tree_sha256"] and
            capture["capture_id"] ==
            ghy_pin["online_capture_snapshot"]["capture_id"]):
        raise ValueError("GHY capture differs from the source manifest pin")

    ghy_points = set()
    unmatched = []
    for record in capture["body"]["records"]:
        locator = record["source_locator"]
        if not locator.startswith("km"):
            continue
        match = _KM.fullmatch(locator)
        if match is None:
            unmatched.append(locator)
            continue
        kind, rank, level = match.groups()
        ghy_points.add((kind, int(rank), int(level)))
    all_points = sorted(baseline_points | ghy_points)
    query_points = [{
        "algebra_type": kind,
        "lie_rank": rank,
        "level": level,
        "selection_sources": sorted(
            (["baseline_v1"] if point in baseline_points else []) +
            (["ghy_listing_universe"] if point in ghy_points else [])),
    } for point in all_points for kind, rank, level in [point]]
    overlap = len(baseline_points & ghy_points)
    document = {
        "schema": SCHEMA,
        "id": MANIFEST_ID,
        "query_family": "single_factor_affine_wzw",
        "source_database": "Kac",
        "source_kind": (
            "local_external_database_generated_from_official_program"),
        "retain_every_query_point": True,
        "capability_boundary": False,
        "query_points": query_points,
        "selection_provenance": {
            "baseline": {
                "schema": baseline["schema"],
                "id": baseline["id"],
                "file": "sources/kac_query_manifest_v1.json",
                "sha256": _sha(baseline_raw),
            },
            "ghy_listing_universe": {
                "capture_id": capture["capture_id"],
                "source_tree_sha256": tree_sha,
                "source_universe_id": ghy_pin[
                    "source_universe_replay"]["universe_id"],
                "source_universe_definition_id": ghy_pin[
                    "source_universe_replay"]["universe_definition_id"],
                "locator_projection": "^km([ABCDEFG])(\\d+)_(\\d+)$",
            },
            "ghy_unmapped_km_source_locators": sorted(unmatched),
            "union_summary": {
                "baseline_query_point_count": len(baseline_points),
                "ghy_single_factor_query_point_count": len(ghy_points),
                "overlap_query_point_count": overlap,
                "union_query_point_count": len(all_points),
            },
        },
        "admission_window": {
            "max_primaries": baseline["admission_window"]["max_primaries"],
            "purpose": (
                "full_S_and_Fusion_source_capture_depth_for_this_validation_"
                "release"),
            "rationale": (
                "Source membership includes every explicit point. The primary "
                "count only selects full-data versus metadata capture and is "
                "not a Kac, family, rank, level, or product boundary."),
            "source_membership_boundary": False,
            "kac_capability_boundary": False,
        },
        "source_capture_policy": baseline["source_capture_policy"],
        "artifact_layer_contract": baseline["artifact_layer_contract"],
        "deferred_capabilities": sorted(set(
            baseline["deferred_capabilities"] + [
                "GHY km locators that are not single-factor affine WZW "
                "coordinates",
            ])),
        "scope_statement": (
            "This finite validation query is the exact union of the v1 "
            "baseline and every mechanically parsed single-factor WZW "
            "coordinate in the frozen GHY listing universe. It is neither a "
            "permanent boundary nor an absolute WZW catalogue."),
    }
    validate(document)
    return document


def _write_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".kac_query_manifest_v2.", suffix=".json", dir=directory)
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
    parser.add_argument(
        "--capture-root", default=os.environ.get("GANNONHOEHN_DIR"))
    parser.add_argument("--baseline", default=BASELINE_PATH)
    parser.add_argument("--source-manifest", default=SOURCE_MANIFEST_PATH)
    parser.add_argument("--output", default=OUTPUT_PATH)
    args = parser.parse_args(argv)
    if not args.capture_root:
        raise SystemExit("GANNONHOEHN_DIR or --capture-root is required")
    document = build(
        args.capture_root, baseline_path=args.baseline,
        source_manifest_path=args.source_manifest)
    if args.dry_run:
        print(json.dumps(document, indent=1, sort_keys=True))
        return 0
    if args.check:
        try:
            current, _raw = _load(args.output, "expanded Kac query manifest")
        except (OSError, ValueError):
            print("expanded Kac query manifest is absent or unreadable")
            return 1
        if current != document:
            print("expanded Kac query manifest differs from frozen sources")
            return 1
        print("expanded Kac query manifest matches frozen sources")
        return 0
    _write_atomic(args.output, document)
    print(
        "wrote sources/kac_query_manifest_v2.json points=%d deferred=%d" % (
            len(document["query_points"]),
            len(document["selection_provenance"][
                "ghy_unmapped_km_source_locators"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
