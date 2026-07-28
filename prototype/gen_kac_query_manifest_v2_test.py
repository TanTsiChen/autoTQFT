"""Hermetic replay tests for the expanded finite Kac query contract."""

import copy
import json
import os
import tempfile

import gen_kac_query_manifest_v2 as QUERY
import gen_kac_reference as KAC_REFERENCE
import gen_sources_manifest as SOURCE_MANIFEST
import ghy_online_capture as CAPTURE


BASE = "https://www.math.ksu.edu/~gerald/voas/mtc/"
LOCATORS = ("kmA1_1", "kmA9_9", "kmA2_3.3fieldsx")


def _listing():
    links = "".join(
        '<a href="%s.html">%s</a>' % (locator, locator)
        for locator in LOCATORS)
    return ("<html>%s</html>\n" % links).encode("ascii")


def _responses():
    table = {}
    for relative in (
            "index.html", "mtc-bycc.html", "mtc-bydisc.html",
            "mtc-bylevel.html", "mtc-byrank.html"):
        table[BASE + relative] = (200, BASE + relative, _listing())
    table[BASE + "glossary.txt"] = (
        200, BASE + "glossary.txt", b"synthetic glossary\n")
    for locator in LOCATORS:
        for suffix in (".html", ".m", ".std"):
            url = BASE + locator + suffix
            table[url] = (200, url, (locator + suffix + "\n").encode("ascii"))
    return table


def _fetcher(table):
    return lambda url, **_kwargs: table[url]


def _clock():
    values = iter(("2026-07-28T12:00:00Z", "2026-07-28T12:00:01Z"))
    return lambda: next(values)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _must_fail(action):
    try:
        action()
    except (KeyError, ValueError):
        return
    raise AssertionError("invalid expanded Kac query was accepted")


def main():
    with tempfile.TemporaryDirectory() as root:
        capture_root = os.path.join(root, "capture")
        capture = CAPTURE.capture(
            capture_root, fetcher=_fetcher(_responses()), clock=_clock(),
            transport_parallelism=2)
        tree_sha, _files, _suffixes = SOURCE_MANIFEST.portable_tree_identity(
            capture_root)
        source_manifest_path = os.path.join(root, "sources.json")
        source_manifest = {
            "sources": {
                "gannon_hoehn": {
                    "tree_sha256": tree_sha,
                    "online_capture_snapshot": {
                        "capture_id": capture["capture_id"],
                    },
                    "source_universe_replay": {
                        "universe_id": "synthetic-universe",
                        "universe_definition_id": "synthetic-definition",
                    },
                },
            },
        }
        _write(source_manifest_path, source_manifest)

        document = QUERY.build(
            capture_root, source_manifest_path=source_manifest_path)
        assert QUERY.validate(document) is document
        summary = document["selection_provenance"]["union_summary"]
        assert summary == {
            "baseline_query_point_count": 168,
            "ghy_single_factor_query_point_count": 2,
            "overlap_query_point_count": 1,
            "union_query_point_count": 169,
        }
        assert document["selection_provenance"][
            "ghy_unmapped_km_source_locators"] == ["kmA2_3.3fieldsx"]
        points = {
            (point["algebra_type"], point["lie_rank"], point["level"]):
                point["selection_sources"]
            for point in document["query_points"]
        }
        assert points[("A", 1, 1)] == [
            "baseline_v1", "ghy_listing_universe"]
        assert points[("A", 9, 9)] == ["ghy_listing_universe"]

        def unavailable(_kind, _rank, _level, include_full_data):
            return KAC_REFERENCE.KAC.parse_source_output(
                None, include_full_data=include_full_data)

        source_capture = KAC_REFERENCE._build_source_capture(
            capture=unavailable)
        assert source_capture["query_contract"] == {
            "capability_boundary": False,
            "id": QUERY.MANIFEST_ID,
            "manifest_sha256": KAC_REFERENCE._sha_file(
                KAC_REFERENCE.QUERY_MANIFEST_PATH),
            "path": "sources/kac_query_manifest_v2.json",
            "schema": QUERY.SCHEMA,
            "source_membership_boundary": False,
        }
        assert source_capture["capture_summary"]["n_query_points"] == 426
        assert source_capture["capture_summary"][
            "query_coordinate_mode"] == "EXPLICIT_VERSIONED_POINTS"
        assert source_capture["capture_summary"]["capture_terminal"] is False

        duplicate = copy.deepcopy(document)
        duplicate["query_points"].append(duplicate["query_points"][-1])
        _must_fail(lambda: QUERY.validate(duplicate))

        stale_manifest = copy.deepcopy(source_manifest)
        stale_manifest["sources"]["gannon_hoehn"]["tree_sha256"] = "0" * 64
        _write(source_manifest_path, stale_manifest)
        _must_fail(lambda: QUERY.build(
            capture_root, source_manifest_path=source_manifest_path))

    print(
        "gen_kac_query_manifest_v2_test=PASS exact baseline/listing union, "
        "overlap provenance, explicit deferral, and source-pin binding")


if __name__ == "__main__":
    main()
