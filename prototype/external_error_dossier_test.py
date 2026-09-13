"""Regress the strict external-error claim admission boundary."""
import copy
from collections import Counter
import json
from pathlib import Path

import external_error_dossier as EED

SHA_A = "a" * 64
SHA_B = "b" * 64


def artifact(path, digest=SHA_A):
    return {"path": path, "sha256": digest}


def audit(path, exhaustive=False):
    value = {"status": "PASSED", "artifact": artifact(path)}
    if exhaustive:
        value["scope_exhaustive"] = True
    return value


def strong_dossier():
    return {
        "schema": "external-error-dossier@v2",
        "artifact_layer": "validation_annex",
        "dossier_id": "external-error:test-source:test-row:test-field",
        "claim": {
            "grade": "REFUTED_THEOREM_REPLAYED",
            "scope": {
                "source_database": "test-source",
                "source_version": "snapshot-v1",
                "source_snapshot_sha256": SHA_A,
                "source_record_id": "test-source:row-7",
                "claim_paths": ["fields.S[1,2]"],
                "scope_kind": "RECORD_FIELD",
                "database_wide": False,
            },
            "source_assertion": {
                "raw_source_artifact": artifact(
                    "validation/source-row.json"),
                "raw_tokens_under_judgment": "S(1,2)=...",
                "asserted_meaning": (
                    "the displayed entry belongs to the claimed modular "
                    "S-matrix under the source convention"),
            },
            "theorem": {
                "id": "modular-unitarity",
                "statement": "S times its adjoint is the identity",
                "exact_domain": "cyclotomic number field",
                "assumptions": [
                    "the source row is parsed under an admissible convention"],
            },
            "exact_contradiction": {
                "arithmetic": "EXACT",
                "outcome": "CONTRADICTION_REPLAYED",
                "implementation_id": "julia-exact-checker",
                "checker_version": "rules@1",
                "certificate": artifact(
                    "validation/primary-certificate.json"),
            },
            "independent_replay": {
                "arithmetic": "EXACT",
                "outcome": "CONTRADICTION_REPLAYED",
                "implementation_id": "lean-certificate-replayer",
                "checker_version": "replayer@1",
                "certificate": artifact(
                    "validation/independent-certificate.json", SHA_B),
            },
            "our_side_audits": {
                "source_acquisition": audit(
                    "validation/source-acquisition.json"),
                "parser": audit("validation/parser-roundtrip.json"),
                "normalization": audit(
                    "validation/normalization.json"),
                "entity_resolution": audit(
                    "validation/entity-resolution.json", exhaustive=True),
                "conventions": audit(
                    "validation/convention-cover.json", exhaustive=True),
                "solver": audit("validation/solver-control.json"),
                "checker": audit("validation/checker-controls.json"),
            },
            "controls": [{
                "description": "passing sibling under the same pipeline",
                "artifact": artifact("validation/passing-control.json"),
            }],
        },
        "review": {"status": "PENDING"},
    }


def rejected(callable_, message):
    try:
        callable_()
    except EED.DossierContractError:
        return
    raise AssertionError(message)


def main():
    # The old report incorrectly called errors and incomplete inputs violations.
    # Preserve all original outcomes; its prose grade never satisfies v2.
    legacy = json.loads((Path(__file__).parent / "fixtures" /
        "convention_sweep_FR_7_1_2_12.json").read_text())
    outcomes = Counter(verdict for row in legacy["cats"].values()
        for verdict in row["variants"].values())
    assert outcomes == {"DISPROVED": 16, "INPUT_INCOMPLETE": 8, "ERROR": 8}
    rejected(lambda: EED.validate(legacy), "legacy sweep was admitted")
    for ring, size in (("6_1_0_6", 32), ("7_1_2_12", 4)):
        numerical = json.loads((Path(__file__).parent / "fixtures" /
            ("corpus_finding_fr_" + ring + ".json")).read_text())
        assert numerical["ring"] == "FR_" + ring
        assert len(numerical["rows"]) == size
        assert len({row["cat"] for row in numerical["rows"]}) == size
        assert numerical["precision_dps"] == 30
        rejected(lambda: EED.validate(numerical),
            "historical numerical residual was admitted as exact refutation")
    gh = json.loads((Path(__file__).parent / "fixtures" /
        "gh_s_level.json").read_text())
    assert len(gh["rows"]) == gh["aggregate"]["n_rows"] == 85
    assert len({row["id"] for row in gh["rows"]}) == 85
    rejected(lambda: EED.validate(gh),
        "historical numerical S diagnostics were admitted as exact refutation")
    grades = json.loads((Path(__file__).parent / "fixtures" /
        "gh_one_by_one_grades.json").read_text())
    assert len(grades["rows"]) == sum(grades["aggregate"].values()) == 476
    rejected(lambda: EED.validate(grades),
        "historical rounded fingerprint grades were admitted as exact refutation")
    dossier = strong_dossier()
    assert EED.validate(dossier)
    assert not EED.release_admissible(dossier)

    confirmed = copy.deepcopy(dossier)
    confirmed["review"] = {
        "status": "CONFIRMED",
        "reviewer_kind": "HUMAN_EXPERT",
        "event_id": "review-event:test-only",
    }
    assert EED.release_admissible(confirmed)

    same_f_only = copy.deepcopy(confirmed)
    del same_f_only["claim"]["our_side_audits"]["conventions"]
    same_f_only["claim"]["controls"] = [{
        "description": "passing and failing R inputs share the same F table",
        "artifact": artifact("validation/same-f-observation.json"),
    }]
    rejected(lambda: EED.validate(same_f_only),
        "same F with different R replaced the convention proof")

    legacy_grade = copy.deepcopy(confirmed)
    legacy_grade["claim"]["grade"] = "REFUTED-CONVENTION-ROBUST"
    rejected(lambda: EED.validate(legacy_grade), "legacy strong grade was admitted")
    for outcome in ("ERROR", "INPUT_INCOMPLETE", "UNRESOLVED", "TIMEOUT"):
        operational = copy.deepcopy(confirmed)
        operational["claim"]["exact_contradiction"]["outcome"] = outcome
        rejected(lambda: EED.validate(operational),
            "nonterminal observation was admitted as exact contradiction")

    no_typo_hypothesis = copy.deepcopy(confirmed)
    assert "cause_hypothesis" not in no_typo_hypothesis["claim"]
    assert EED.release_admissible(no_typo_hypothesis)
    systematic = copy.deepcopy(confirmed)
    systematic["claim"]["cause_hypothesis"] = {
        "description": "systematic generator defect across the versioned family",
        "logical_prerequisite": False,
    }
    assert EED.release_admissible(systematic)

    same_checker = copy.deepcopy(confirmed)
    same_checker["claim"]["independent_replay"]["implementation_id"] = (
        "julia-exact-checker")
    rejected(
        lambda: EED.validate(same_checker),
        "same-implementation replay was admitted as independent")

    broad = copy.deepcopy(confirmed)
    broad["claim"]["scope"]["database_wide"] = True
    rejected(
        lambda: EED.validate(broad),
        "database-wide extrapolation was admitted")

    missing_replay = copy.deepcopy(confirmed)
    del missing_replay["claim"]["independent_replay"]
    rejected(
        lambda: EED.validate(missing_replay),
        "strong claim without independent replay was admitted")

    nonexact = copy.deepcopy(confirmed)
    nonexact["claim"]["exact_contradiction"]["arithmetic"] = "NUMERIC"
    rejected(
        lambda: EED.validate(nonexact),
        "numeric residual was admitted as theorem-level refutation")

    unresolved = {
        "schema": "external-error-dossier@v2",
        "artifact_layer": "validation_annex",
        "dossier_id": "external-dispute:test-source:test-row",
        "claim": {
            "grade": "DISPUTED_UNRESOLVED",
            "scope": {
                "source_database": "test-source",
                "source_version": "snapshot-v1",
                "source_snapshot_sha256": SHA_A,
                "source_record_id": "test-source:row-9",
                "claim_paths": ["fields.T"],
                "scope_kind": "RECORD_FIELD",
                "database_wide": False,
            },
            "blockers": [
                "source convention map has not been exhausted",
            ],
        },
        "review": {"status": "PENDING"},
    }
    assert EED.validate(unresolved)
    assert not EED.release_admissible(unresolved)

    print(
        "external_error_dossier_test: theorem/replay/review boundary passes")


if __name__ == "__main__":
    main()
