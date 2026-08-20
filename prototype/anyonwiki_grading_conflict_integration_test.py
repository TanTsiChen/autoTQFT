"""Real pinned 353-record grading candidate replay and pending dossiers."""

import copy
import json
import os
import tempfile
from pathlib import Path

import anyonwiki_grading_conflict as PRIMARY
import anyonwiki_grading_conflict_dossier as DOSSIER
import anyonwiki_grading_conflict_independent as INDEPENDENT
import external_error_dossier as EED
import source_universe_anyonwiki as UNIVERSE


EXPECTED_CONFLICTS = {
    "anyonwiki:based-ring:FR_9_1_4_3",
    "anyonwiki:based-ring:FR_9_1_4_4",
    "anyonwiki:based-ring:FR_9_1_6_5",
}


def _must_fail(action):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("mutated real grading evidence was accepted")


def main():
    configured = os.environ.get("ANYONWIKI_DIR")
    if not configured:
        raise RuntimeError("ANYONWIKI_DIR is required")
    source_registry = json.load(open(
        PRIMARY.SOURCE_REGISTRY_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory() as root:
        source_artifact_root = os.path.join(root, "source-derived")
        os.makedirs(source_artifact_root)
        universe = UNIVERSE.generate(
            configured, source_artifact_root, source_registry)
        universe_path = os.path.join(root, "source_universe.json")
        DOSSIER._write_atomic(universe_path, universe)
        replay_kwargs = {
            "root": configured,
            "source_universe_path": universe_path,
            "artifact_root": source_artifact_root,
        }

        primary = PRIMARY.build(**replay_kwargs)
        independent = INDEPENDENT.build(**replay_kwargs)
        primary_path = os.path.join(root, "evidence", "primary.json")
        independent_path = os.path.join(root, "evidence", "independent.json")
        DOSSIER._write_atomic(primary_path, primary)
        DOSSIER._write_atomic(independent_path, independent)

        audit_path = os.path.join(root, "evidence", "audit.json")
        audit = DOSSIER.build_audit(
            primary_path=primary_path,
            independent_path=independent_path,
            artifact_root=root,
            replay_kwargs=replay_kwargs)
        dossiers = DOSSIER.build_dossiers(
            primary_path=primary_path,
            independent_path=independent_path,
            audit=audit,
            audit_path=audit_path,
            artifact_root=root,
            replay_kwargs=replay_kwargs)

        assert primary["body"]["records"] == independent["body"]["records"]
        assert primary["body"]["summary"] == {
            "source_record_count": 353,
            "source_group_axioms_hold_count": 353,
            "source_group_name_match_count": 353,
            "page_csv_exact_N_match_count": 353,
            "grading_compatible_count": 350,
            "grading_table_conflict_count": 3,
            "abstractly_isomorphic_conflict_count": 3,
            "degree_map_compatible_conflict_count": 0,
            "unresolved_count": 0,
        }
        assert set(dossiers) == EXPECTED_CONFLICTS
        for record_id, dossier in dossiers.items():
            EED.validate(dossier)
            assert dossier["claim"]["scope"]["source_record_id"] == record_id
            assert dossier["claim"]["grade"] == "REFUTED_THEOREM_REPLAYED"
            assert dossier["review"] == {"status": "PENDING"}
            assert not EED.release_admissible(dossier)

        DOSSIER._write_atomic(audit_path, audit)
        for record_id, dossier in dossiers.items():
            path = os.path.join(
                root, "evidence", "dossiers",
                record_id.split(":")[-1] + ".pending.json")
            DOSSIER._write_atomic(path, dossier)
            stored = json.loads(Path(path).read_text(encoding="utf-8"))
            assert stored == dossier

        # A content-addressed mutation is stronger than a stale-hash control:
        # the independent certificate remains structurally valid, but fresh
        # source replay must reject it before an audit can be minted.
        forged = copy.deepcopy(independent)
        target = next(
            row for row in forged["body"]["records"]
            if row["source_record_id"] in EXPECTED_CONFLICTS)
        target["raw_artifacts"][0]["sha256"] = "0" * 64
        forged["certificate_id"] = INDEPENDENT._certificate_id(
            forged["body"])
        INDEPENDENT.validate(forged)
        DOSSIER._write_atomic(independent_path, forged)
        _must_fail(lambda: DOSSIER.build_audit(
            primary_path=primary_path,
            independent_path=independent_path,
            artifact_root=root,
            replay_kwargs=replay_kwargs))

    print(
        "anyonwiki_grading_conflict_integration_test=PASS records=353 "
        "compatible_sibling_controls=350 exact_candidate_conflicts=3 "
        "abstract_group_isomorphisms_exist=3 compatible_relabellings=0 "
        "pending_dossiers=3 external_error_verdicts=0")


if __name__ == "__main__":
    main()
