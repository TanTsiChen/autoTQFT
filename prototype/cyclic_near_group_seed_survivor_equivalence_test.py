#!/usr/bin/env python3
"""Focused proved-parent, exact-C7, and root-last Z5 pair controls."""

import copy
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import cyclic_near_group_seed_survivor_category_v2_handoff as HANDOFF
import cyclic_near_group_seed_survivor_equivalence as EQUIVALENCE
import cyclic_near_group_seed_survivor_partition_plan as PARTITION_PLAN
import cyclic_near_group_seed_survivor_verification as VERIFY
import cyclic_near_group_seed_survivor_verification_test as VERIFY_TEST
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_object_executor as OBJECT


HERE = Path(__file__).resolve().parent


def _must_fail(callback):
    try:
        callback()
    except (OSError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("expected survivor pair boundary rejection")


def _verified_root(parent, name, presentation):
    raw = CI.canonical_bytes(presentation)
    source = VERIFY_TEST._source(raw, presentation)
    execution = OBJECT.execute_closed_presentation(
        source["subject"], raw, "fusion_category")
    assert execution.receipt["body"]["outcome"] == "PROVED"
    document, raws = VERIFY._build_verification_bundle(source, execution)
    root = VERIFY._fresh_output_root(parent / name)
    VERIFY._persist_bundle(root, document, raws)
    return root, document


def main():
    if not (os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "cyclic_near_group_seed_survivor_equivalence_test: "
            "runtime unavailable; no scientific verdict")
        return
    certificate = CI.loads_exact_json((
        HERE / "fixtures" /
        "a4_neargroup_classification_certificate.json").read_text())
    base = certificate["classes"][0]["representative_spec"]
    left = copy.deepcopy(base)
    right = copy.deepcopy(base)
    left["cat"] = "a4-z5-survivor-pair-control-left"
    right["cat"] = "a4-z5-survivor-pair-control-right"

    with tempfile.TemporaryDirectory() as temporary:
        parent = Path(temporary)
        left_root, left_document = _verified_root(parent, "left", left)
        right_root, right_document = _verified_root(parent, "right", right)
        result_root = parent / "pair"
        result = EQUIVALENCE._execute_with_commit(
            left_root, right_root, result_root, "d" * 40,
            environment=dict(os.environ))
        assert result["body"]["pair_receipt_outcome"] == "PROVED"
        assert result["body"]["matrix_pair_outcome"] == "EQUIVALENT"
        assert result["body"]["matrix_pair_proof_kind"] == (
            "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH")
        assert result["body"]["terminal_pair_decision"] is True
        assert {
            row["verification"]["artifact_id"]
            for row in result["body"]["source_verifications"]
        } == {
            left_document["verification_id"],
            right_document["verification_id"],
        }
        assert EQUIVALENCE.reopen_equivalence(result_root) == result

        comparison_subjects = {
            subject["presentation"]["artifact_id"]: subject
            for subject in (
                PARTITION_PLAN.comparison_subject_from_reopened_verification(
                    left_root),
                PARTITION_PLAN.comparison_subject_from_reopened_verification(
                    right_root),
            )
        }
        adapted = HANDOFF.adapt_reopened_terminal_pair(
            result_root,
            julia_bin=os.environ["JULIA_BIN"],
            julia_project=os.environ["JULIA_VERIFY_PROJECT"],
        )
        pair_body = adapted["pair_disposition"]["canonical_identity"][
            "payload"]
        assert pair_body["disposition"] == "EQUIVALENT"
        assert {
            subject["presentation"]["artifact_id"]: subject
            for subject in pair_body["subjects"]
        } == comparison_subjects
        expected_validity = {
            row["subject"]["artifact_id"]: row["parent_receipt"]
            for row in result["body"]["source_verifications"]
        }
        assert {
            row["presentation"]["artifact_id"]:
                row["local_validity_evidence"]
            for row in pair_body["subjects"]
        } == expected_validity
        replay_reference, _replay_raw = adapted[
            "replay_receipt_assignment"]
        assert all(
            row["local_validity_evidence"] != replay_reference
            for row in pair_body["subjects"])
        projection_reference, projection_raw = adapted[
            "matrix_result_projection_assignment"]
        assert projection_reference in pair_body["terminal_evidence"]
        assert adapted["source_matrix_pair_kernel"] not in pair_body[
            "terminal_evidence"]
        assert adapted["projection_grants_additional_authority"] is False
        projection = CI.loads_exact_json(projection_raw.decode("utf-8"))
        assert projection["outcome"] == "EQUIVALENT"
        assert "proved_parent_receipt_mode" not in projection["evidence"]
        assert "scientific_process_runtime_attested" not in projection[
            "evidence"]
        assert {
            reference["artifact_id"]
            for reference, _raw in adapted[
                "positive_parent_receipt_assignments"]
        } == {
            reference["artifact_id"]
            for reference in expected_validity.values()
        }

        rank_distinct = {
            "schema": "spec@v3",
            "indexing": "multiplicity@v2",
            "ring": "Z2_MATRIX_RANK_DISTINCT_CONTROL",
            "cat": "z2-matrix-rank-distinct-control",
            "labels": ["1", "s"],
            "unit": "1",
            "N": [
                ["1", "1", "1", 1],
                ["1", "s", "s", 1],
                ["s", "1", "s", 1],
                ["s", "s", "1", 1],
            ],
            "F": {
                "s|s|s|s|1|1|1|1|1|1": {"rat": [1, 1]},
            },
            "R": {},
            "unrecognised": [],
            "multiplicity_free": True,
        }
        rank_distinct_root, _rank_distinct_document = _verified_root(
            parent, "rank-distinct", rank_distinct)
        equivalent_anchor_id = pair_body["subjects"][0]["presentation"][
            "artifact_id"]
        verified_roots = {
            left_document["body"]["subject"]["artifact_id"]: left_root,
            right_document["body"]["subject"]["artifact_id"]: right_root,
        }
        equivalent_anchor_root = verified_roots[equivalent_anchor_id]
        distinct_root = parent / "pair-distinct"
        distinct = EQUIVALENCE._execute_with_commit(
            equivalent_anchor_root, rank_distinct_root, distinct_root,
            "d" * 40,
            environment=dict(os.environ))
        assert distinct["body"]["matrix_pair_outcome"] == "DISTINCT"
        assert distinct["body"]["matrix_pair_proof_kind"] == (
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")
        distinct_adapted = HANDOFF.adapt_reopened_terminal_pair(
            distinct_root,
            julia_bin=os.environ["JULIA_BIN"],
            julia_project=os.environ["JULIA_VERIFY_PROJECT"],
        )
        distinct_body = distinct_adapted[
            "pair_disposition"]["canonical_identity"]["payload"]
        assert distinct_body["disposition"] == "DISTINCT"
        distinct_projection, _distinct_projection_raw = distinct_adapted[
            "matrix_result_projection_assignment"]
        assert distinct_projection in distinct_body["terminal_evidence"]
        equivalent_keys = {
            row["presentation"]["artifact_id"]: row["subject_key"]
            for row in pair_body["subjects"]
        }
        distinct_keys = {
            row["presentation"]["artifact_id"]: row["subject_key"]
            for row in distinct_body["subjects"]
        }
        assert equivalent_keys[equivalent_anchor_id] == distinct_keys[
            equivalent_anchor_id]

        subjects_by_key = {}
        for body in (pair_body, distinct_body):
            for subject in body["subjects"]:
                key = subject["subject_key"]
                prior = subjects_by_key.setdefault(key, subject)
                assert prior == subject
        selected_scope = CATEGORY_V2.build_selected_scope(
            tuple(subjects_by_key.values()))
        equivalent_class = [
            subject["subject_key"] for subject in pair_body["subjects"]]
        distinct_only_key = next(
            subject["subject_key"] for subject in distinct_body["subjects"]
            if subject["presentation"]["artifact_id"] !=
                equivalent_anchor_id)
        classes = (equivalent_class, (distinct_only_key,))
        partition = CATEGORY_V2.build_partition(
            selected_scope, classes,
            (adapted["pair_disposition"],
             distinct_adapted["pair_disposition"]))
        CATEGORY_V2.validate_partition_with_dependencies(
            partition, selected_scope,
            (adapted["pair_disposition"],
             distinct_adapted["pair_disposition"]))
        scope_body = selected_scope["canonical_identity"]["payload"]
        partition_body = partition["canonical_identity"]["payload"]
        assert scope_body["member_count"] == 3
        assert partition_body["class_count"] == 2
        assert partition_body["pair_proof_count"] == 2
        assert partition_body["indeterminate_residual_count"] == 0
        assert partition_body["domain_cover_established"] is False
        assert partition_body["census_established"] is False

        closed = HANDOFF.build_terminal_partition_closure(
            (adapted, distinct_adapted), classes)
        assert closed["selected_scope"] == selected_scope
        assert closed["partition"] == partition
        assert closed["resolved_closure"].root_ids == (
            CATEGORY_V2.partition_reference(partition)["artifact_id"],)
        assert all(closed[field] is False for field in (
            "scientific_authority", "category_identity_authority",
            "census_authority", "writer_authority", "product_authority"))

        archive_root = parent / "category-v2-partition"
        archived = HANDOFF.archive_terminal_partition_closure(
            (adapted, distinct_adapted), classes, archive_root)
        assert archived["selected_scope"] == selected_scope
        assert archived["partition"] == partition
        assert archived["archive_result"]["root_publication"] == "PUBLISHED"
        assert archived["archive_result"][
            "physical_closure_replayed"] is True
        reopened_partition = HANDOFF.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"])
        assert reopened_partition["selected_scope"] == selected_scope
        assert reopened_partition["partition"] == partition

        incomplete_distinct = copy.deepcopy(distinct_adapted)
        distinct_presentation_id = next(
            row["presentation"]["artifact_id"]
            for row in distinct_body["subjects"]
            if row["subject_key"] == distinct_only_key)
        incomplete_distinct["source_artifact_assignments"] = tuple(
            assignment for assignment in
            incomplete_distinct["source_artifact_assignments"]
            if assignment[0]["artifact_id"] != distinct_presentation_id)
        _must_fail(lambda: HANDOFF.build_terminal_partition_closure(
            (adapted, incomplete_distinct), classes))
        _must_fail(lambda: HANDOFF.archive_terminal_partition_closure(
            (adapted, distinct_adapted), classes, archive_root))

        first = result_root.joinpath(*result["body"]["artifact_index"][0][
            "file"].split("/"))
        original = first.read_bytes()
        first.write_bytes(original + b"x")
        _must_fail(lambda: EQUIVALENCE.reopen_equivalence(result_root))
        first.write_bytes(original)
        assert EQUIVALENCE.reopen_equivalence(result_root) == result

        extra = result_root / EQUIVALENCE.ARTIFACT_DIRECTORY / "extra.bin"
        extra.write_bytes(b"extra")
        _must_fail(lambda: EQUIVALENCE.reopen_equivalence(result_root))
        extra.unlink()

        interrupted = VERIFY._fresh_output_root(parent / "interrupted")
        _must_fail(lambda: EQUIVALENCE.reopen_equivalence(interrupted))
        _must_fail(lambda: VERIFY._fresh_output_root(result_root))
        _must_fail(lambda: EQUIVALENCE._execute_with_commit(
            left_root, left_root, parent / "duplicate", "d" * 40,
            environment=dict(os.environ)))

    print(
        "cyclic_near_group_seed_survivor_equivalence_test: two proved "
        "parents, existing exact matrix C7, complete reachable closure, "
        "equivalent/distinct endpoint-stable projected category-v2 handoff, "
        "three-member two-class finite selected-scope partition and public "
        "partition archive, "
        "artifacts-first/root-last reopen, mutation, extra-file, interrupted-"
        "root, duplicate-pair, and fresh-root controls passed")


if __name__ == "__main__":
    main()
