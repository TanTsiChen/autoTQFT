"""Hermetic and mutation controls for the pending GHY conflict dossier."""

import copy
import json
import os
import tempfile

import external_error_dossier as EED
import ghy_lee_yang_conflict as PRIMARY
import ghy_lee_yang_conflict_independent as INDEPENDENT
import ghy_lee_yang_dossier as DOSSIER
import ghy_online_capture as CAPTURE
import ghy_residual_resolution_test as FIXTURE
import source_universe_ghy_online as GHY


def _must_fail(action):
    try:
        action()
    except (KeyError, ValueError):
        return
    raise AssertionError("invalid GHY conflict evidence was accepted")


def _check_args(primary, independent, root, audit, dossier):
    return [
        "--check",
        "--primary", primary,
        "--independent", independent,
        "--artifact-root", root,
        "--audit-output", audit,
        "--dossier-output", dossier,
    ]


def main():
    with tempfile.TemporaryDirectory() as parent:
        capture_root = os.path.join(parent, "capture")
        CAPTURE.capture(
            capture_root, fetcher=FIXTURE._fetch, clock=FIXTURE._clock(),
            transport_parallelism=2)
        registry = FIXTURE._registry(capture_root)
        registry_path = os.path.join(parent, "sources.json")
        FIXTURE._write(registry_path, registry)

        universe_root = os.path.join(parent, "ghy-derived")
        os.makedirs(universe_root)
        universe = GHY.generate(capture_root, universe_root, registry)
        universe_path = os.path.join(universe_root, "source_universe.json")
        FIXTURE._write(universe_path, universe)

        staging_root = os.path.join(parent, "repo-staging")
        output = os.path.join(
            staging_root, "validation", "ghy-lee-yang-qu2")
        primary_path = os.path.join(output, "primary.json")
        independent_path = os.path.join(output, "independent.json")
        audit_path = os.path.join(output, "audit.json")
        dossier_path = os.path.join(output, "dossier.pending.json")

        primary = PRIMARY.build(
            capture_root=capture_root,
            source_universe_path=universe_path,
            artifact_root=universe_root,
            source_registry_path=registry_path)
        independent = INDEPENDENT.build(
            capture_root=capture_root,
            source_universe_path=universe_path,
            artifact_root=universe_root,
            source_registry_path=registry_path)
        assert primary["body"]["summary"] == {
            "source_record_count": 5,
            "endpoints_not_all_present_count": 3,
            "representation_parse_unresolved_count": 0,
            "representations_disagree_count": 0,
            "cardinality_consistent_count": 1,
            "cardinality_conflict_count": 1,
        }
        assert independent["body"]["summary"] == primary["body"]["summary"]
        assert primary["body"]["target"]["exact_contradiction"] == "2 != 3"
        assert independent["body"]["target"] == primary["body"]["target"]
        FIXTURE._write(primary_path, primary)
        FIXTURE._write(independent_path, independent)

        audit = DOSSIER.build_audit(
            primary_path, independent_path, staging_root)
        FIXTURE._write(audit_path, audit)
        dossier = DOSSIER.build_dossier(
            primary_path, independent_path, audit, audit_path, staging_root)
        FIXTURE._write(dossier_path, dossier)
        assert dossier["claim"]["grade"] == "REFUTED_DATA_INTERNAL"
        assert dossier["review"] == {"status": "PENDING"}
        assert not EED.release_admissible(dossier)
        assert DOSSIER.main(_check_args(
            primary_path, independent_path, staging_root,
            audit_path, dossier_path)) == 0

        omitted = copy.deepcopy(primary)
        passing_index = next(
            index for index, row in enumerate(omitted["body"]["records"])
            if row["source_locator"] == "passing")
        omitted["body"]["records"].pop(passing_index)
        omitted["body"]["summary"]["source_record_count"] -= 1
        omitted["body"]["summary"]["cardinality_consistent_count"] -= 1
        omitted["certificate_id"] = PRIMARY._certificate_id(omitted["body"])
        PRIMARY.validate(omitted)
        FIXTURE._write(primary_path, omitted)
        _must_fail(lambda: DOSSIER.build_audit(
            primary_path, independent_path, staging_root))

        changed = copy.deepcopy(primary)
        target_row = next(
            row for row in changed["body"]["records"]
            if row["source_locator"] == PRIMARY.TARGET_LOCATOR)
        target_row["declared_simple_number"] = 7
        changed["body"]["target"]["declared_simple_number"] = 7
        changed["body"]["target"]["exact_contradiction"] = "7 != 3"
        changed["certificate_id"] = PRIMARY._certificate_id(changed["body"])
        PRIMARY.validate(changed)
        FIXTURE._write(primary_path, changed)
        _must_fail(lambda: DOSSIER.build_audit(
            primary_path, independent_path, staging_root))

        stale_code = copy.deepcopy(primary)
        stale_code["body"]["implementation"]["implementation_sha256"] = (
            "0" * 64)
        stale_code["certificate_id"] = PRIMARY._certificate_id(
            stale_code["body"])
        _must_fail(lambda: PRIMARY.validate(stale_code))

        FIXTURE._write(primary_path, primary)
        false_review = copy.deepcopy(dossier)
        false_review["review"] = {
            "status": "CONFIRMED",
            "reviewer_kind": "HUMAN_EXPERT",
            "event_id": "fabricated-event-must-not-pass-specific-check",
        }
        FIXTURE._write(dossier_path, false_review)
        assert DOSSIER.main(_check_args(
            primary_path, independent_path, staging_root,
            audit_path, dossier_path)) == 1

        FIXTURE._write(dossier_path, dossier)
        with open(independent_path, "ab") as handle:
            handle.write(b" ")
        assert DOSSIER.main(_check_args(
            primary_path, independent_path, staging_root,
            audit_path, dossier_path)) == 1

    print(
        "ghy_lee_yang_dossier_test=PASS full-record controls, independent "
        "exact replay, PENDING-only dossier, and mutations")


if __name__ == "__main__":
    main()
