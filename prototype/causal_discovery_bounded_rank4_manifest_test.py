#!/usr/bin/env python3
"""Cheap exact and adversarial checks for the bounded rank-four A0 manifest."""

from __future__ import annotations

import copy
import inspect
import json
import os
from pathlib import Path
import shutil
import tempfile
from unittest import mock

import canonical_identity as CI
import causal_discovery_bounded_rank4_manifest as RANK4


def _must_fail(action, label):
    try:
        action()
    except (ValueError, TypeError):
        return
    raise AssertionError("bounded rank-four A0 accepted " + label)


def _write_document(document):
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".json", delete=False)
    try:
        json.dump(document, handle, sort_keys=True, separators=(",", ":"))
        handle.close()
        return Path(handle.name)
    except BaseException:
        handle.close()
        Path(handle.name).unlink(missing_ok=True)
        raise


def _remint(document):
    document["manifest_id"] = RANK4.manifest_identity(document["body"])
    return document


def _mutated_manifest(manifest, mutate, label):
    changed = copy.deepcopy(manifest)
    mutate(changed)
    _remint(changed)
    path = _write_document(changed)
    try:
        _must_fail(lambda: RANK4.load_manifest(path), label)
    finally:
        path.unlink(missing_ok=True)


def _source_only_repo():
    temporary = tempfile.TemporaryDirectory(
        prefix="autotqft-bounded-rank4-source-only-")
    root = Path(temporary.name)
    shutil.copytree(RANK4.REPO.joinpath("rings"), root.joinpath("rings"))
    return temporary, root


def main():
    for function in (RANK4.load_manifest, RANK4.load_cohort):
        signature = inspect.signature(function)
        assert set(signature.parameters) == {"path", "repo"}
        assert all(name not in signature.parameters for name in (
            "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
            "candidate_cap", "rank_cap", "expected_outcomes", "kb_dir",
            "external_database"))

    manifest = RANK4.load_manifest()
    assert manifest == RANK4.expected_document()
    assert manifest["manifest_id"] == RANK4.FROZEN_MANIFEST_ID
    body = manifest["body"]
    assert body["authority"] == RANK4.AUTHORITY
    selection = body["selection_contract"]
    assert selection["released_rank4_denominator_replayed"] is True
    assert selection["record_order_source_derived"] is True
    assert all(selection[field] is False for field in (
        "historical_ring_list_used_for_selection",
        "prior_product_catalogue_used_for_selection",
        "external_database_used_for_selection",
        "historical_solver_result_used_for_selection",
        "proposal_or_verifier_outcome_used_for_selection",
        "literature_or_model_output_used_for_selection"))

    cohort = body["cohort"]
    records = cohort["records"]
    ordinals = list(range(1, 11))
    assert tuple(row["ring_id"] for row in records) == RANK4.COHORT_IDS
    assert [row["cohort_ordinal"] for row in records] == ordinals
    assert [row["canon_position"] for row in records] == ordinals
    assert [row["nonzero_n_row_count"] for row in records] == [
        16, 20, 24, 22, 30, 25, 16, 24, 18, 19]
    assert cohort["totals"] == {
        "record_count": 10,
        "nonzero_n_row_count": 214,
        "n_multiplicity_sum": 214,
        "maximum_fusion_multiplicity": 1,
    }
    assert len({row["source_record_sha256"] for row in records}) == 10
    assert all(row["maximum_fusion_multiplicity"] == 1 for row in records)

    execution = body["future_execution_contract"]
    required_true = (
        "full_frozen_cohort_required_for_cohort_completion",
        "one_persistent_untrusted_proposer_for_complete_cohort_required",
        "one_persistent_exact_verifier_for_complete_cohort_required",
        "global_request_ordinals_required",
        "every_normal_f_return_must_be_preserved",
        "every_normal_f_return_must_be_verified",
        "every_proved_f_parent_must_open_dependent_r",
        "every_normal_r_return_must_be_preserved",
        "every_normal_r_return_must_be_verified",
        "every_proved_r_occurrence_must_be_retained",
        "validity_freeze_and_reopen_before_identity_required",
        "one_atomic_exact_sp2_batch_for_all_retained_occurrences_required",
        "one_exact_sp2_result_per_retained_occurrence_required",
        "empty_survivor_set_must_launch_zero_sp2_processes",
    )
    assert all(execution[field] is True for field in required_true)
    assert execution["arbitrary_subset_may_claim_cohort_completion"] is False
    assert execution["first_ordinal_profile_may_claim_cohort_completion"] is False
    assert execution["external_or_prior_product_data_may_seed_proposals"] is False
    assert execution["own_canon_result_status_required"] == \
        "PENDING_NOT_EVALUATED"
    assert execution["three_database_result_status_required"] == \
        "NOT_EVALUATED"
    assert execution[
        "timeout_ram_candidate_count_or_rank_scientific_cap_applied"] is False
    assert all(value is False for value in body["authority_boundaries"].values())

    loaded = RANK4.load_cohort()
    assert loaded["manifest"] == manifest
    assert tuple(row["ring_id"] for row in loaded["records"]) == RANK4.COHORT_IDS
    assert sum(len(row["source_record"]["N"])
               for row in loaded["records"]) == 214
    assert all(row["source_record"]["rank"] == 4
               for row in loaded["records"])
    assert [
        RANK4._sha256(CI.canonical_bytes(row["source_record"]))
        for row in loaded["records"]
    ] == [row["source_record_sha256"] for row in records]

    source_temp, source_root = _source_only_repo()
    try:
        assert not source_root.joinpath("kb").exists()
        assert not source_root.joinpath("sources").exists()
        poisoned = {
            "KB_DIR": str(source_root.joinpath("absent-kb")),
            "ANYONWIKI_DIR": str(source_root.joinpath("absent-anyonwiki")),
            "GANNONHOEHN_DIR": str(source_root.joinpath("absent-ghy")),
            "KAC_ARCHIVE": str(source_root.joinpath("absent-kac")),
        }
        with mock.patch.dict(os.environ, poisoned, clear=False):
            assert RANK4.load_manifest(repo=source_root) == manifest
            assert RANK4.load_cohort(repo=source_root)["manifest"] == manifest
    finally:
        source_temp.cleanup()

    source_temp, source_root = _source_only_repo()
    try:
        path = source_root.joinpath("rings", "rings_rank4.json")
        changed = CI.loads_exact_json(path.read_text(encoding="utf-8"))
        changed["replay"]["rings"][0]["N"][0][3] = 2
        path.write_bytes(CI.canonical_bytes(changed))
        _must_fail(
            lambda: RANK4.load_manifest(repo=source_root),
            "a changed live released rank-four source")
    finally:
        source_temp.cleanup()

    _mutated_manifest(
        manifest,
        lambda row: row["body"]["cohort"]["records"].pop(),
        "a reminted nine-record denominator")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["cohort"]["records"].reverse(),
        "a reminted reversed source order")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["cohort"]["records"].__setitem__(
            1, copy.deepcopy(row["body"]["cohort"]["records"][0])),
        "a reminted duplicate record")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["cohort"]["records"][0].__setitem__(
            "source_record_sha256", "f" * 64),
        "a reminted source-record digest")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["source_binding"]["rank_file"].__setitem__(
            "sha256", "e" * 64),
        "a reminted released rank-file pin")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["selection_contract"].__setitem__(
            "external_database_used_for_selection", True),
        "external-database selection input")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["selection_contract"].__setitem__(
            "historical_solver_result_used_for_selection", True),
        "historical-outcome selection input")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "arbitrary_subset_may_claim_cohort_completion", True),
        "subset completion authority")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "one_atomic_exact_sp2_batch_for_all_retained_occurrences_required",
            False),
        "a non-atomic future SP2 contract")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "own_canon_result_status_required", "EXACT_KNOWN_MATCH"),
        "an evaluated own-canon status")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "three_database_result_status_required",
            "THREE_DATABASE_UNMATCHED"),
        "an evaluated three-database status")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "timeout_ram_candidate_count_or_rank_scientific_cap_applied", True),
        "a scientific resource cap")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["authority_boundaries"].__setitem__(
            "search_execution_authority", True),
        "search-execution authority")
    _mutated_manifest(
        manifest,
        lambda row: row["body"].__setitem__("unexpected", 1),
        "an additional body property")

    duplicate_key = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".json", delete=False)
    try:
        duplicate_key.write(
            '{"schema":"x","schema":"y","manifest_version":"z",'
            '"manifest_id":"q","body":{}}')
        duplicate_key.close()
        _must_fail(
            lambda: RANK4.load_manifest(duplicate_key.name),
            "duplicate-key JSON")
    finally:
        duplicate_key.close()
        Path(duplicate_key.name).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
