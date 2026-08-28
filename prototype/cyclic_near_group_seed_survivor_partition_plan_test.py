#!/usr/bin/env python3
"""Focused adaptive and fail-closed Z5 partition-plan controls."""

import hashlib

import canonical_identity as CI
import cyclic_near_group_seed_survivor_partition_plan as PLAN
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_contract as CONTRACT


def _must_fail(callback):
    try:
        callback()
    except (TypeError, ValueError):
        return
    raise AssertionError("expected selected partition-plan rejection")


def _reference(prefix, schema, value):
    raw = CI.canonical_bytes(value)
    return CONTRACT.artifact_reference(
        prefix + hashlib.sha256(raw).hexdigest(), schema, raw)


def _subject(name):
    presentation = _reference(
        "z5-plan-presentation-sha256-", "spec@v3",
        {"schema": "spec@v3", "name": name})
    receipt = _reference(
        "z5-plan-validity-sha256-", "scientific-verification-receipt@v1-candidate",
        {"schema": "scientific-verification-receipt@v1-candidate",
         "name": name})
    return CATEGORY_V2.unclassified_comparison_subject(
        category_level="F",
        categorical_profile="fusion_category",
        mathematical_ruleset="equivalence@v2",
        presentation=presentation,
        local_validity_evidence=receipt,
    )


def _pair(left, right, disposition):
    evidence = _reference(
        "z5-plan-pair-evidence-sha256-", "pair-evidence@v1-candidate",
        {"schema": "pair-evidence@v1-candidate",
         "left": left["subject_key"], "right": right["subject_key"],
         "disposition": disposition})
    return CATEGORY_V2._assemble_pair_disposition_candidate(
        left, right,
        disposition=disposition,
        decision_basis=(
            "exact_equivalence_witness" if disposition == "EQUIVALENT"
            else "exact_distinctness_obstruction"),
        assurance_profile="z5-adaptive-plan-test@v1",
        terminal_evidence=(evidence,),
    )


def _key(left, right):
    return tuple(sorted((left["subject_key"], right["subject_key"])))


def _assert_no_authority(plan):
    assert all(plan[field] is False for field in PLAN._FALSE_AUTHORITIES)


def main():
    subjects = sorted(
        (_subject("member-%d" % index) for index in range(5)),
        key=lambda row: row["subject_key"])
    s0, s1, s2, s3, s4 = subjects
    pairs = []

    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert plan["status"] == "PAIR_REQUIRED"
    assert tuple(row["subject_key"] for row in plan["next_pair"]) == _key(s0, s1)
    _assert_no_authority(plan)

    pairs.append(_pair(s0, s1, "DISTINCT"))
    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert tuple(row["subject_key"] for row in plan["next_pair"]) == _key(s0, s2)

    pairs.append(_pair(s0, s2, "EQUIVALENT"))
    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert tuple(row["subject_key"] for row in plan["next_pair"]) == _key(s0, s3)

    pairs.append(_pair(s0, s3, "DISTINCT"))
    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert tuple(row["subject_key"] for row in plan["next_pair"]) == _key(s1, s3)

    pairs.append(_pair(s1, s3, "EQUIVALENT"))
    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert tuple(row["subject_key"] for row in plan["next_pair"]) == _key(s0, s4)

    pairs.append(_pair(s0, s4, "DISTINCT"))
    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert tuple(row["subject_key"] for row in plan["next_pair"]) == _key(s1, s4)

    pairs.append(_pair(s1, s4, "DISTINCT"))
    plan = PLAN.plan_selected_partition(subjects, pairs)
    assert plan["status"] == "COMPLETE"
    assert plan["next_pair"] is None
    assert plan["selected_member_count"] == 5
    assert plan["processed_member_count"] == 5
    assert plan["terminal_input_pair_count"] == 6
    assert tuple(len(row) for row in plan["classes"]) == (2, 2, 1)
    assert len(plan["required_pair_keys"]) == 5
    assert _key(s0, s3) not in plan["required_pair_keys"]
    body = plan["partition"]["canonical_identity"]["payload"]
    assert body["scope_member_count"] == 5
    assert body["class_count"] == 3
    assert body["pair_proof_count"] == 5
    assert body["indeterminate_residual_count"] == 0
    _assert_no_authority(plan)

    reordered = PLAN.plan_selected_partition(
        tuple(reversed(subjects)), tuple(reversed(pairs)))
    assert reordered == plan

    _must_fail(lambda: PLAN.plan_selected_partition(
        subjects, (pairs[0], pairs[0])))
    nonterminal_support = _reference(
        "z5-plan-nonterminal-support-sha256-",
        "pair-search-observation@v1-candidate",
        {"schema": "pair-search-observation@v1-candidate",
         "outcome": "miss_without_negative_meaning"})
    indeterminate = CATEGORY_V2.assemble_indeterminate_pair_candidate(
        s0, s1,
        assurance_profile="z5-adaptive-plan-test@v1",
        nonterminal_support=(nonterminal_support,),
        nonterminal_reason="test miss has no negative meaning")
    _must_fail(lambda: PLAN.plan_selected_partition(
        subjects, (indeterminate,)))

    crossed = list(pairs[:2])
    crossed.append(_pair(s1, s2, "EQUIVALENT"))
    _must_fail(lambda: PLAN.plan_selected_partition(subjects, crossed))

    future_contradiction = (
        _pair(s2, s3, "EQUIVALENT"),
        _pair(s3, s4, "EQUIVALENT"),
        _pair(s2, s4, "DISTINCT"),
    )
    _must_fail(lambda: PLAN.plan_selected_partition(
        subjects, future_contradiction))

    outside = _subject("outside")
    _must_fail(lambda: PLAN.plan_selected_partition(
        subjects, (_pair(s0, outside, "DISTINCT"),)))

    print(
        "cyclic_near_group_seed_survivor_partition_plan_test: stable-order "
        "adaptive pair requests, sparse sufficient 5/3/5 partition proof, "
        "extra-pair omission, input-order invariance, duplicate, nonterminal, "
        "direct/transitive contradiction, out-of-scope, and all-false "
        "authority controls pass")


if __name__ == "__main__":
    main()
