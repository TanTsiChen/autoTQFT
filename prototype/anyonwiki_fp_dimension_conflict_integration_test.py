"""Real source-bound FP certificates and ten strictly pending dossiers."""

import copy
import json
import os
import tempfile
from pathlib import Path

import jsonschema

import anyonwiki_fp_dimension_conflict_dossier as DOSSIER
import anyonwiki_fp_dimension_conflict_evidence as EVIDENCE
import external_error_dossier as EED
import source_universe_anyonwiki as UNIVERSE


EXPECTED_CANDIDATES = {
    "anyonwiki:based-ring:FR_3_1_0_3#total",
    "anyonwiki:based-ring:FR_5_1_0_10#total",
    "anyonwiki:based-ring:FR_6_1_0_14#total",
    "anyonwiki:based-ring:FR_8_1_0_36#total",
    *{
        "anyonwiki:based-ring:FR_8_1_0_36#object:" + label
        for label in ("2", "3", "4", "5", "7", "8")
    },
}


def _required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(name + " is required")
    return value


def _must_fail(action):
    try:
        action()
    except (
            KeyError, OSError, TypeError, ValueError,
            jsonschema.ValidationError, EED.DossierContractError):
        return
    raise AssertionError("mutated real FP dossier evidence was accepted")


def main():
    source_root = _required("ANYONWIKI_DIR")
    julia_bin = _required("JULIA_BIN")
    julia_project = _required("JULIA_VERIFY_PROJECT")
    source_registry = json.load(open(
        EVIDENCE.SOURCE_REGISTRY_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory() as root:
        source_artifact_root = os.path.join(root, "source-derived")
        os.makedirs(source_artifact_root)
        universe = UNIVERSE.generate(
            source_root, source_artifact_root, source_registry)
        universe_path = os.path.join(root, "source_universe.json")
        DOSSIER._write_atomic(universe_path, universe)
        replay_kwargs = {
            "root": source_root,
            "source_universe_path": universe_path,
            "artifact_root": source_artifact_root,
            "julia_bin": julia_bin,
            "julia_project": julia_project,
        }

        primary = EVIDENCE.build(
            role=EVIDENCE.PRIMARY_ROLE, **replay_kwargs)
        independent = EVIDENCE.build(
            role=EVIDENCE.INDEPENDENT_ROLE, **replay_kwargs)
        assert primary["body"]["records"] == independent["body"]["records"]
        expected_summary = {
            "source_record_count": 353,
            "source_object_count": 2718,
            "page_csv_exact_N_match_count": 353,
            "based_ring_proved_count": 353,
            "fully_symbolic_matching_record_count": 349,
            "symbolic_conflict_record_count": 4,
            "exact_symbolic_equality_count": 3061,
            "symbolic_conflict_occurrence_count": 10,
            "object_symbolic_conflict_count": 6,
            "total_symbolic_conflict_count": 4,
            "golden_ratio_definition_count": 5,
            "page_decimal_unique_nearest_count": 3071,
            "csv_decimal_unique_nearest_count": 3071,
            "decimal_conflict_count": 0,
            "mathematical_comparison_unresolved_count": 0,
        }
        assert primary["body"]["summary"] == expected_summary
        assert independent["body"]["summary"] == expected_summary

        primary_path = os.path.join(root, "evidence", "primary.json")
        independent_path = os.path.join(root, "evidence", "independent.json")
        audit_path = os.path.join(root, "evidence", "audit.json")
        DOSSIER._write_atomic(primary_path, primary)
        DOSSIER._write_atomic(independent_path, independent)
        audit, dossiers = DOSSIER.compose(
            primary_path=primary_path,
            independent_path=independent_path,
            audit_path=audit_path,
            artifact_root=root,
            replay_kwargs=replay_kwargs)

        assert set(dossiers) == EXPECTED_CANDIDATES
        assert set(audit["body"]["cross_checks"][
            "candidate_assertion_keys"]) == EXPECTED_CANDIDATES
        for candidate_key, dossier in dossiers.items():
            EED.validate(dossier)
            record_id = candidate_key.split("#", 1)[0]
            assert dossier["claim"]["scope"]["source_record_id"] == record_id
            assert dossier["claim"]["grade"] == "REFUTED_THEOREM_REPLAYED"
            assert dossier["review"] == {"status": "PENDING"}
            assert not EED.release_admissible(dossier)

        DOSSIER._write_atomic(audit_path, audit)
        dossier_directory = os.path.join(root, "evidence", "dossiers")
        for candidate_key, dossier in dossiers.items():
            path = os.path.join(
                dossier_directory, DOSSIER._filename(candidate_key))
            DOSSIER._write_atomic(path, dossier)
            stored = json.loads(Path(path).read_text(encoding="utf-8"))
            assert stored == dossier

        # Re-sealing the outer certificate does not rescue a changed source
        # token: fresh source replay must reject it before an audit/dossier can
        # be composed.
        forged = copy.deepcopy(independent)
        target = next(
            row for row in forged["body"]["records"]
            if row["source_record_id"] ==
            "anyonwiki:based-ring:FR_3_1_0_3")
        target["scientific_residuals"][0]["source_token"] = "1"
        forged["certificate_id"] = EVIDENCE._certificate_id(forged["body"])
        EVIDENCE.validate(forged)
        _must_fail(lambda: EVIDENCE.replay(forged, **replay_kwargs))

        forged_audit = copy.deepcopy(audit)
        forged_audit["body"]["cross_checks"][
            "candidate_assertion_keys"].pop()
        forged_audit["audit_id"] = DOSSIER._audit_id(
            forged_audit["body"])
        _must_fail(lambda: DOSSIER.validate_audit(forged_audit))

    print(
        "anyonwiki_fp_dimension_conflict_integration_test=PASS "
        "records=353 symbolic_siblings=3061 decimal_controls=6142 "
        "exact_candidate_conflicts=10 pending_dossiers=10 "
        "external_error_verdicts=0")


if __name__ == "__main__":
    main()
