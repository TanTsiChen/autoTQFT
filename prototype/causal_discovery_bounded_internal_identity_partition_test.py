#!/usr/bin/env python3
"""Focused checks for the lane-neutral bounded identity partition."""

import ast
import copy
from pathlib import Path

import canonical_identity as CI
import causal_discovery_bounded_internal_identity_partition as PARTITION
import causal_discovery_bounded_scientific_projection as PROJECTION


def _must_fail(action):
    try:
        action()
    except PARTITION.BoundedInternalIdentityPartitionRejected:
        return
    raise AssertionError("identity partition accepted an off-contract value")


def _subject(subject_id, payload_marker):
    return {
        "schema": "scientific-identity@v1",
        "id": subject_id,
        "payload": {"marker": payload_marker},
    }


def _occurrence(ordinal, subject, ruleset="equivalence@v1"):
    return {
        "survivor_locator": {
            "survivor_ordinal": ordinal,
            "ring_id": "R3_%03d" % ((ordinal % 4) + 1),
            "child_receipt_id": "child-%03d" % ordinal,
        },
        "fusion_archive_binding": {"attempt_id": "f-%03d" % ordinal},
        "braided_archive_binding": {"attempt_id": "r-%03d" % ordinal},
        "fusion_semantic_parent": {"id": "parent-%03d" % ordinal},
        "semantic_subject": copy.deepcopy(subject),
        "equivalence_ruleset": ruleset,
    }


def _projection():
    first = _subject("same-display-id", 1)
    collision = _subject("same-display-id", 2)
    third = _subject("third-id", 3)
    occurrences = [
        _occurrence(1, first),
        _occurrence(2, collision),
        _occurrence(3, first),
        _occurrence(4, third),
        _occurrence(5, first, ruleset="equivalence@v2"),
    ]
    return {
        "validity": {
            "source_mode": "SOURCE_BLIND",
            "cohort": {"rank": 3},
            "operational_scope": {},
            "ring_runs": [],
            "survivor_locators": [
                copy.deepcopy(row["survivor_locator"]) for row in occurrences],
            "all_proved_f_parents_opened": True,
            "all_normal_return_batches_locally_verified_in_full": True,
            "all_proved_r_occurrences_retained": True,
            "identity_phase_started": True,
            "execution_topology_observation": {},
        },
        "outcome": "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED",
        "identity_occurrence_count": len(occurrences),
        "identity_occurrences": occurrences,
        "all_exact_valid_identity_occurrences_retained": True,
        "first_positive_short_circuit_used": False,
        "local_category_algebra_recomputed_post_freeze": False,
    }


def _runner_documents(projection):
    occurrences = []
    for row in projection["identity_occurrences"]:
        identity_body = {
            field: copy.deepcopy(row[field]) for field in (
                "fusion_archive_binding", "braided_archive_binding",
                "fusion_semantic_parent", "semantic_subject",
                "equivalence_ruleset")}
        occurrences.append({
            "survivor_locator": copy.deepcopy(row["survivor_locator"]),
            "survivor_identity_result": {"body": identity_body},
        })
    result = {"body": {
        "outcome": projection["outcome"],
        "identity_occurrences": occurrences,
        "identity_kernel_execution_count": len(occurrences),
        "all_exact_valid_identity_occurrences_retained": True,
        "first_positive_short_circuit_used": False,
        "local_category_algebra_recomputed_post_freeze": False,
    }}
    return result, copy.deepcopy(projection["validity"])


def _remint(document):
    exact = copy.deepcopy(document)
    exact["partition_id"] = PARTITION._partition_id(exact["body"])
    return exact


def main():
    projection = _projection()
    result, validity = _runner_documents(projection)
    assert PROJECTION.scientific_projection(result, {"body": validity}) == (
        projection)
    document = PARTITION.build_partition(projection)
    assert PARTITION.validate_partition(document, projection) == document
    PARTITION._schema_validator().validate(document)
    body = document["body"]

    # Exact bytes, not a caller-supplied display ID, define each group.
    assert body["candidate_identity_occurrence_count"] == 5
    assert body["unique_identity_subject_group_count"] == 4
    assert body["duplicate_candidate_occurrence_count"] == 1
    groups = body["identity_subject_groups"]
    assert [row["identity_subject_group_ordinal"] for row in groups] == [
        1, 2, 3, 4]
    assert [row["first_candidate_occurrence_ordinal"] for row in groups] == [
        1, 2, 4, 5]
    assert groups[0]["candidate_occurrence_ordinals"] == [1, 3]
    assert groups[0]["candidate_occurrence_count"] == 2
    assert groups[1]["semantic_subject"]["id"] == "same-display-id"
    assert groups[0]["identity_subject_group_id"] != groups[1][
        "identity_subject_group_id"]
    assert groups[0]["identity_subject_group_id"] != groups[3][
        "identity_subject_group_id"]
    assert [row["candidate_occurrence_ordinal"]
            for row in body["candidate_occurrence_index"]] == [1, 2, 3, 4, 5]
    assert [row["survivor_locator"]["survivor_ordinal"]
            for row in body["candidate_occurrence_index"]] == [1, 2, 3, 4, 5]
    assert body["group_order_is_first_occurrence_order"] is True
    assert body["all_candidate_occurrences_retained"] is True
    assert body["candidate_occurrence_multiplicity_preserved"] is True
    assert body["distinct_group_inequivalence_interpreted"] is False
    assert body["own_canon_lookup_performed"] is False
    assert body["external_database_lookup_performed"] is False
    assert body["persistent_artifact_emitted"] is False
    assert all(body[field] is False for field in PARTITION._FALSE_AUTHORITIES)

    # The input projection is content-bound, while the candidate partition is
    # deterministic and does not mutate its caller input.
    before = CI.canonical_bytes(projection)
    assert PARTITION.build_partition(projection) == document
    assert CI.canonical_bytes(projection) == before
    changed_validity = copy.deepcopy(projection)
    changed_validity["validity"]["operational_scope"]["marker"] = 1
    changed_document = PARTITION.build_partition(changed_validity)
    assert changed_document["body"]["identity_subject_groups"] == groups
    assert changed_document["partition_id"] != document["partition_id"]
    _must_fail(lambda: PARTITION.validate_partition(
        document, changed_validity))

    # Dropping/reordering an occurrence, aliasing two distinct subjects, or
    # changing a ruleset cannot be hidden by reminting the outer ID.
    dropped = copy.deepcopy(document)
    dropped["body"]["candidate_occurrence_index"].pop()
    dropped = _remint(dropped)
    _must_fail(lambda: PARTITION.validate_partition(dropped, projection))

    forged_group = copy.deepcopy(document)
    forged_group["body"]["identity_subject_groups"][1][
        "identity_subject_group_id"] = groups[0]["identity_subject_group_id"]
    forged_group = _remint(forged_group)
    _must_fail(lambda: PARTITION.validate_partition(forged_group, projection))

    wrong_rule = copy.deepcopy(document)
    wrong_rule["body"]["identity_subject_groups"][0][
        "equivalence_ruleset"] = "equivalence@v2"
    wrong_rule = _remint(wrong_rule)
    _must_fail(lambda: PARTITION.validate_partition(wrong_rule, projection))

    promoted = copy.deepcopy(document)
    promoted["body"]["new_product_identity_authority"] = True
    promoted = _remint(promoted)
    _must_fail(lambda: PARTITION.validate_partition(promoted, projection))

    bad_count = copy.deepcopy(projection)
    bad_count["identity_occurrence_count"] = True
    _must_fail(lambda: PARTITION.build_partition(bad_count))

    reordered = copy.deepcopy(projection)
    reordered["identity_occurrences"][0], reordered[
        "identity_occurrences"][1] = (
            reordered["identity_occurrences"][1],
            reordered["identity_occurrences"][0])
    _must_fail(lambda: PARTITION.build_partition(reordered))

    extra = copy.deepcopy(projection)
    extra["external_database_answer"] = {"matched": False}
    _must_fail(lambda: PARTITION.build_partition(extra))

    # The real rank-three denominator is 31 ordered occurrences representing
    # 20 exact semantic subjects.  Exercise that topology without importing a
    # rank-specific runner or any source/reference database.
    rank3_projection = _projection()
    rank3_occurrences = [
        _occurrence(
            ordinal,
            _subject("rank3-subject-%02d" % ((ordinal - 1) % 20),
                     (ordinal - 1) % 20))
        for ordinal in range(1, 32)
    ]
    rank3_projection["identity_occurrences"] = rank3_occurrences
    rank3_projection["identity_occurrence_count"] = 31
    rank3_projection["validity"]["survivor_locators"] = [
        copy.deepcopy(row["survivor_locator"])
        for row in rank3_occurrences]
    rank3_result, rank3_validity = _runner_documents(rank3_projection)
    rank3_projection = PROJECTION.scientific_projection(
        rank3_result, {"body": rank3_validity})
    rank3_partition = PARTITION.build_partition(rank3_projection)
    assert rank3_partition["body"][
        "candidate_identity_occurrence_count"] == 31
    assert rank3_partition["body"][
        "unique_identity_subject_group_count"] == 20
    assert rank3_partition["body"][
        "duplicate_candidate_occurrence_count"] == 11

    # The reusable partition primitive is source-blind by construction: its
    # non-standard imports are exact JSON plus schema validation only.
    source = Path(PARTITION.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert imported == {
        "__future__", "functools", "hashlib", "os", "typing",
        "jsonschema", "canonical_identity",
    }

    print(
        "causal_discovery_bounded_internal_identity_partition_test: PASS; "
        "all occurrences and multiplicities retained, exact byte collisions "
        "and rulesets separated, and no own-canon/external/product authority")


if __name__ == "__main__":
    main()
