#!/usr/bin/env python3
"""Focused exact-accounting controls for the pointed S2 DB comparison."""

from __future__ import annotations

import os

from autotqft.evidence import reference as REFERENCE
import canonical_identity as CI
import pointed_quadratic_s2_three_database_comparison as COMPARISON
import solver_verifier_complete_based_ring_isomorphism as FIBRE


def _group_subject(operation):
    labels = [str(value) for value in range(8)]
    return {
        "labels": labels,
        "unit": "0",
        "N": [
            [a, b, str(operation(int(a), int(b))), 1]
            for a in labels for b in labels],
        "zero_coefficients_implicit": True,
    }


def _reference(name):
    return REFERENCE.build(
        name, "focused-exact-control@v1", b"{}")


def _fixture():
    candidate_subject = _group_subject(lambda left, right: (left + right) % 8)
    other_subject = _group_subject(lambda left, right: left ^ right)
    candidate_sha = COMPARISON._sha256(CI.canonical_bytes(candidate_subject))
    identities = ["SP2-sha256-" + str(index).zfill(64) for index in range(6)]
    candidate = {
        "reference": _reference("focused-s2-trial"),
        "trial_id": "focused-s2-trial",
        "subject": candidate_subject,
        "subject_sha256": candidate_sha,
        "exact_rank": 8,
        "identity_ids": identities,
        "slots": [{
            "ordinal": ordinal,
            "arm": "deterministic_control" if ordinal <= 4 else "llm_guided",
            "arm_ordinal": (ordinal - 1) % 4 + 1,
            "parameter_code": "p" + str(ordinal),
            "braided_category_identity_id": identities[(ordinal - 1) % 6],
            "result": _reference("focused-result-" + str(ordinal)),
        } for ordinal in range(1, 9)],
    }
    actions = {
        COMPARISON._ACTION_KEYS[0]: list(range(2736)),
        COMPARISON._ACTION_KEYS[1]: [2736, 2737],
        COMPARISON._ACTION_KEYS[2]: list(range(9)),
        COMPARISON._ACTION_KEYS[3]: [],
        COMPARISON._ACTION_KEYS[4]: list(range(22)),
        COMPARISON._ACTION_KEYS[5]: list(range(426)),
        COMPARISON._ACTION_KEYS[6]: list(range(653)),
    }
    reference = {
        "reference": _reference("focused-three-db-scope"),
        "action_plan_reference": _reference("focused-rank8-action-plan"),
        "actions_by_rank": {8: actions},
        "occurrence_count": 3848,
        "scope_reopen_count": 1,
        "artifact_reopen_count": 2,
    }
    fibres = []
    for ordinal, subject in ((2736, candidate_subject), (2737, other_subject)):
        result = FIBRE.enumerate_complete_fibre(candidate_subject, subject)
        fibres.append({
            "reference_subject_sha256": result["product_subject_sha256"],
            "reference_occurrences": [{
                "occurrence_ordinal": ordinal,
                "source_id": "anyonwiki",
                "record_id": "focused-record-" + str(ordinal),
                "reference_role": "CATEGORY_REFERENCE_OCCURRENCE",
            }],
            "complete_fibre_result": result,
            "mapping_count": result["mapping_count"],
            "disposition": (
                "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE"
                if result["mapping_count"] == 0 else
                "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"),
        })
    return COMPARISON._document(candidate, reference, fibres, COMPARISON.REPO)


def _must_reject(document):
    try:
        COMPARISON.validate_document(document)
    except COMPARISON.PointedS2ThreeDatabaseComparisonRejected:
        return
    raise AssertionError("mutated S2 external comparison was accepted")


def main():
    os.environ.pop("PYTHONHASHSEED", None)
    document = _fixture()
    assert COMPARISON.validate_document(document) == document
    counts = document["body"]["summary"][
        "reference_occurrence_disposition_counts"]
    assert counts["UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"] == 1
    assert counts["NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE"] == 1

    mutated = CI.loads_exact_json(CI.canonical_json(document))
    mutated["body"]["claim_boundaries"]["novelty_authority"] = True
    mutated["result_id"] = COMPARISON._result_id(mutated["body"])
    _must_reject(mutated)

    mutated = CI.loads_exact_json(CI.canonical_json(document))
    mutated["body"]["complete_n_fibres"][0]["mapping_count"] += 1
    mutated["result_id"] = COMPARISON._result_id(mutated["body"])
    _must_reject(mutated)

    mutated = CI.loads_exact_json(CI.canonical_json(document))
    mutated["body"]["summary"]["reference_occurrence_count"] -= 1
    mutated["result_id"] = COMPARISON._result_id(mutated["body"])
    _must_reject(mutated)
    print("pointed_quadratic_s2_three_database_comparison_test: PASS")


if __name__ == "__main__":
    main()
