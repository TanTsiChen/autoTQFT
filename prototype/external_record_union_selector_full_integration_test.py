#!/usr/bin/env python3
"""Real pinned three-source integration for the external-record selector.

This test reconstructs the complete source-local universes selected by the
current source registry, checks each universe with its separate independent
replayer, and then builds and exactly replays the no-dedup union selection.
The observed finite record counts are pinned-snapshot facts, never search or
capability limits.  All generated mapping artifacts are temporary; the test
has no timeout, RAM cap, fixed output digest, or product-write authority.
"""

import json
import os
import tempfile
import time

from autotqft.evidence import exact_json as CI
import external_record_union_selector as SELECTOR
import source_universe as SOURCE
import source_universe_anyonwiki as ANYONWIKI
import source_universe_anyonwiki_independent as ANYONWIKI_INDEPENDENT
import source_universe_ghy_independent as GHY_INDEPENDENT
import source_universe_ghy_online as GHY
import source_universe_kac as KAC
import source_universe_kac_independent as KAC_INDEPENDENT


# Exact facts about the currently pinned source snapshots.  They are
# regression sentinels for this capture, not capability, rank, or search
# limits.  In particular, GHY membership is the 677-record legacy database;
# the 657 current-support profiles are a validation annex, not a fourth DB.
PINNED_SOURCE_RECORD_COUNTS = {
    "anyonwiki": 2745,
    "gannon_hoehn": 677,
    "kac": 426,
}
PINNED_INDEPENDENT_REPLAY_SUMMARIES = {
    "anyonwiki": {
        "source_item_count": 5393,
        "source_record_count": 2745,
        "based_ring_record_count": 353,
        "modular_data_record_count": 410,
        "listed_categorification_record_count": 989,
        "aggregate_categorification_record_count": 993,
        "shared_categorification_locator_count": 723,
        "listed_only_categorification_locator_count": 266,
        "aggregate_only_categorification_locator_count": 270,
    },
    "gannon_hoehn": {
        "source_item_count": 2038,
        "source_record_count": 677,
        "parsed_record_count": 655,
        "field_absent_record_count": 21,
        "parse_unresolved_record_count": 1,
    },
    "kac": {
        "query_point_count": 426,
        "parsed_record_count": 426,
        "full_fusion_record_count": 130,
        "metadata_only_record_count": 296,
    },
}


def _required_path(name):
    value = os.environ.get(name)
    if not value:
        raise ValueError("%s is required for external validation" % name)
    path = os.path.realpath(value)
    if not os.path.exists(path):
        raise ValueError("%s does not resolve to a present path" % name)
    return path


def _write_universe(root, document):
    path = os.path.join(root, "source_universe.json")
    with open(path, "xb") as handle:
        handle.write(CI.canonical_bytes(document))
    return path


def _assert_registry_count(universe, source_registry):
    body = universe["body"]
    source_id = body["source_id"]
    enumeration = body["enumeration"]
    replay = source_registry["sources"][source_id]["source_universe_replay"]
    assert enumeration["entire_pinned_snapshot"] is True
    assert enumeration["source_item_accounting_complete"] is True
    assert enumeration["source_local_record_identity_preserved"] is True
    assert enumeration["deduplicated_before_accounting"] is False
    assert universe["universe_id"] == replay["universe_id"]
    assert enumeration["source_item_count"] == replay["source_item_count"]
    assert enumeration["source_record_count"] == replay["source_record_count"]
    assert enumeration["source_record_count"] == (
        PINNED_SOURCE_RECORD_COUNTS[source_id])


def _assert_independent_membership_projection(selection, universes):
    """Rebuild union membership without selector construction helpers."""
    by_source = {
        universe["body"]["source_id"]: universe
        for universe in universes
    }
    assert set(by_source) == set(SELECTOR.MEMBERSHIP_SOURCES)
    core = selection["body"]["selection_core"]
    projections = core["membership_projections"]
    assert [row["body"]["source_id"] for row in projections] == list(
        SELECTOR.MEMBERSHIP_SOURCES)

    expected_identities = []
    for source_id, projection in zip(
            SELECTOR.MEMBERSHIP_SOURCES, projections):
        universe_body = by_source[source_id]["body"]
        expected_memberships = [{
            "record_id": record["record_id"],
            "source_locator": record["source_locator"],
        } for record in universe_body["records"]]
        projection_body = projection["body"]
        assert projection_body["source_id"] == source_id
        assert projection_body["snapshot"] == universe_body["snapshot"]
        assert projection_body["universe_definition_id"] == (
            universe_body["universe_definition_id"])
        assert projection_body["record_memberships"] == expected_memberships
        assert projection_body["enumeration"] == {
            "source_record_count": len(expected_memberships),
            "deduplicated_before_accounting": False,
        }
        expected_identities.extend({
            "source_id": source_id,
            "membership_projection_id": projection[
                "membership_projection_id"],
            "record_id": membership["record_id"],
        } for membership in expected_memberships)
    assert core["record_identities"] == expected_identities
    return expected_identities


def main():
    started = time.monotonic()
    anyonwiki_root = _required_path("ANYONWIKI_DIR")
    ghy_root = _required_path("GANNONHOEHN_DIR")
    kac_capture = _required_path("KAC_SOURCE_CAPTURE")
    kac_validation = _required_path("KAC_VALIDATION_DERIVED")
    with open(SOURCE.SOURCE_REGISTRY_PATH, encoding="utf-8") as handle:
        source_registry = json.load(handle)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-external-union-") as temporary:
        roots = {
            source_id: os.path.join(temporary, source_id)
            for source_id in SELECTOR.MEMBERSHIP_SOURCES
        }
        for root in roots.values():
            os.makedirs(root)

        anyonwiki = ANYONWIKI.generate(
            anyonwiki_root, roots["anyonwiki"], source_registry)
        ghy = GHY.generate(
            ghy_root, roots["gannon_hoehn"], source_registry)
        kac = KAC.generate(
            kac_capture, kac_validation, roots["kac"], source_registry)
        universes = [anyonwiki, ghy, kac]
        paths = {
            universe["body"]["source_id"]: _write_universe(
                roots[universe["body"]["source_id"]], universe)
            for universe in universes
        }

        anyonwiki_replay = ANYONWIKI_INDEPENDENT.replay(
            paths["anyonwiki"], root=anyonwiki_root,
            artifact_root=roots["anyonwiki"],
            source_registry=source_registry)
        ghy_replay = GHY_INDEPENDENT.replay(
            paths["gannon_hoehn"], capture_root=ghy_root,
            artifact_root=roots["gannon_hoehn"],
            source_registry=source_registry)
        kac_replay = KAC_INDEPENDENT.replay(
            paths["kac"], capture_path=kac_capture,
            artifact_root=roots["kac"], source_registry=source_registry,
            query_manifest_path=os.path.join(
                SOURCE.REPO, "sources", "kac_query_manifest_v2.json"))

        for universe in universes:
            _assert_registry_count(universe, source_registry)
        assert anyonwiki_replay["source_record_count"] == len(
            anyonwiki["body"]["records"])
        assert ghy_replay["source_record_count"] == len(
            ghy["body"]["records"])
        assert kac_replay["query_point_count"] == len(kac["body"]["records"])
        assert anyonwiki_replay == (
            PINNED_INDEPENDENT_REPLAY_SUMMARIES["anyonwiki"])
        assert ghy_replay == (
            PINNED_INDEPENDENT_REPLAY_SUMMARIES["gannon_hoehn"])
        assert kac_replay == PINNED_INDEPENDENT_REPLAY_SUMMARIES["kac"]

        selection = SELECTOR.select_external_record_union(
            universes, source_registry=source_registry,
            artifact_roots=roots)
        assert SELECTOR.replay_selection(
            selection, universes, source_registry=source_registry,
            artifact_roots=roots) == selection
        core = selection["body"]["selection_core"]
        expected_identities = _assert_independent_membership_projection(
            selection, universes)
        expected_counts = dict(PINNED_SOURCE_RECORD_COUNTS)
        assert core["enumeration"] == {
            "source_count": 3,
            "source_record_counts": expected_counts,
            "total_record_count": sum(expected_counts.values()),
            "deduplicated_before_accounting": False,
            "every_selected_record_identity_accounted_exactly_once": True,
        }
        identities = core["record_identities"]
        assert identities == expected_identities
        assert len(identities) == sum(expected_counts.values())
        assert len({
            (row["source_id"], row["membership_projection_id"],
             row["record_id"])
            for row in identities
        }) == len(identities)
        assert not any(selection["body"]["claim_boundaries"].values())

        summary = {
            "source_record_counts": expected_counts,
            "total_record_count": len(identities),
            "selection_id": selection["selection_id"],
            "envelope_id": selection["envelope_id"],
            "independent_replayers": {
                "anyonwiki": anyonwiki_replay,
                "gannon_hoehn": ghy_replay,
                "kac": kac_replay,
            },
            "wall_time_seconds": round(time.monotonic() - started, 3),
        }
    print(
        "external_record_union_selector_full_integration_test=PASS " +
        json.dumps(summary, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
