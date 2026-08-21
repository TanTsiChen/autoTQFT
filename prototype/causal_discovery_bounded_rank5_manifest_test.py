#!/usr/bin/env python3
"""Cheap exact and adversarial checks for the bounded rank-five A0 manifest."""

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
import causal_discovery_bounded_rank5_manifest as RANK5


def _must_fail(action, label):
    try:
        action()
    except (ValueError, TypeError):
        return
    raise AssertionError("bounded rank-five A0 accepted " + label)


def _remint(document):
    document["manifest_id"] = RANK5.manifest_identity(document["body"])
    return document


def _mutated_manifest(manifest, expected, mutate, label):
    changed = copy.deepcopy(manifest)
    mutate(changed)
    _remint(changed)
    _must_fail(
        lambda: RANK5._validate_document(changed, expected), label)


def _source_only_repo():
    temporary = tempfile.TemporaryDirectory(
        prefix="autotqft-bounded-rank5-source-only-")
    root = Path(temporary.name)
    shutil.copytree(RANK5.REPO.joinpath("rings"), root.joinpath("rings"))
    return temporary, root


class _PathSentinel:
    def __init__(self, entered):
        self._entered = entered

    def __fspath__(self):
        self._entered.append(True)
        return "must-not-be-normalized-before-callpoint-guard"


def _guarded_public_calls(manifest, downstream_entered):
    path = _PathSentinel(downstream_entered)
    return (
        lambda: RANK5.expected_document(repo=path),
        lambda: RANK5.validate_manifest(manifest, repo=path),
        lambda: RANK5.load_manifest(path, repo=path),
        lambda: RANK5.load_cohort(path, repo=path),
    )


def _check_callpoint_closure(manifest):
    targets = (
        (RANK5.L0_CANON, "load_canon", "_PRODUCTION_L0_LOAD_CANON"),
        (RANK5, "_load_exact_json", "_PRODUCTION_LOAD_EXACT_JSON"),
        (RANK5, "_derive", "_PRODUCTION_DERIVE"),
        (RANK5, "_validate_document", "_PRODUCTION_VALIDATE_DOCUMENT"),
    )
    for owner, direct_name, alias_name in targets:
        original_direct = getattr(owner, direct_name)
        original_alias = getattr(RANK5, alias_name)
        replacement_entered = []

        def replacement(*_args, **_kwargs):
            replacement_entered.append(True)
            raise AssertionError("forged rank-five callpoint entered")

        try:
            for mode in ("direct", "alias", "dual"):
                setattr(
                    owner, direct_name,
                    replacement if mode in ("direct", "dual") else
                    original_direct)
                setattr(
                    RANK5, alias_name,
                    replacement if mode in ("alias", "dual") else
                    original_alias)
                downstream_entered = []
                for call in _guarded_public_calls(
                        manifest, downstream_entered):
                    _must_fail(call, direct_name + " " + mode + " replacement")
                assert replacement_entered == []
                assert downstream_entered == []
        finally:
            setattr(owner, direct_name, original_direct)
            setattr(RANK5, alias_name, original_alias)

    original_guard = RANK5._require_production_callpoints
    guard_entered = []

    def replacement_guard(*_args, **_kwargs):
        guard_entered.append(True)

    try:
        RANK5._require_production_callpoints = replacement_guard
        downstream_entered = []
        for call in _guarded_public_calls(manifest, downstream_entered):
            _must_fail(call, "production guard replacement")
        assert guard_entered == []
        assert downstream_entered == []
    finally:
        RANK5._require_production_callpoints = original_guard


def main():
    for function in (RANK5.load_manifest, RANK5.load_cohort):
        signature = inspect.signature(function)
        assert set(signature.parameters) == {"path", "repo"}
        assert all(name not in signature.parameters for name in (
            "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
            "candidate_cap", "rank_cap", "expected_outcomes", "kb_dir",
            "external_database", "history", "model"))

    manifest = RANK5.load_manifest()
    expected = RANK5.expected_document()
    assert manifest == expected
    assert manifest["manifest_id"] == RANK5.FROZEN_MANIFEST_ID
    body = manifest["body"]
    assert body["authority"] == RANK5.AUTHORITY

    source = body["source_binding"]
    assert source["released_window"]["sha256"] == \
        RANK5.RELEASE_WINDOW_SHA256
    assert source["canon_manifest"]["sha256"] == \
        RANK5.CANON_MANIFEST_SHA256
    assert source["rank_file"]["sha256"] == RANK5.RANK_FILE_SHA256
    assert source["release_plan_id"] == RANK5.RELEASE_PLAN_ID
    assert source["release_plan_sha256"] == RANK5.RELEASE_PLAN_SHA256
    assert source["accepted_ring_list_sha256"] == \
        RANK5.ACCEPTED_RING_LIST_SHA256
    assert source["based_ring_identity_list_sha256"] == \
        RANK5.BASED_RING_IDENTITY_LIST_SHA256

    selection = body["selection_contract"]
    assert selection["released_rank5_denominator_replayed"] is True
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
    ordinals = list(range(1, 17))
    assert tuple(row["ring_id"] for row in records) == RANK5.COHORT_IDS
    assert [row["cohort_ordinal"] for row in records] == ordinals
    assert [row["canon_position"] for row in records] == ordinals
    assert tuple(row["nonzero_n_row_count"] for row in records) == \
        RANK5.NONZERO_N_ROWS
    assert tuple(row["n_multiplicity_sum"] for row in records) == \
        RANK5.NONZERO_N_ROWS
    assert cohort["totals"] == {
        "record_count": 16,
        "nonzero_n_row_count": 620,
        "n_multiplicity_sum": 620,
        "maximum_fusion_multiplicity": 1,
    }
    assert len({row["source_record_sha256"] for row in records}) == 16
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
    assert execution["first_ordinal_profile_may_claim_cohort_completion"] is \
        False
    assert execution["external_or_prior_product_data_may_seed_proposals"] is \
        False
    assert execution["own_canon_result_status_required"] == \
        "PENDING_NOT_EVALUATED"
    assert execution["three_database_result_status_required"] == \
        "NOT_EVALUATED"
    assert execution[
        "timeout_ram_candidate_count_or_rank_scientific_cap_applied"] is False
    assert all(value is False for value in body["authority_boundaries"].values())

    _check_callpoint_closure(manifest)

    loaded = RANK5.load_cohort()
    assert loaded["manifest"] == manifest
    assert tuple(row["ring_id"] for row in loaded["records"]) == \
        RANK5.COHORT_IDS
    assert tuple(len(row["source_record"]["N"])
                 for row in loaded["records"]) == RANK5.NONZERO_N_ROWS
    assert all(row["source_record"]["rank"] == 5
               for row in loaded["records"])
    assert [
        RANK5._sha256(CI.canonical_bytes(row["source_record"]))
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
            "MODEL_OUTPUT": str(source_root.joinpath("absent-model")),
        }
        with mock.patch.dict(os.environ, poisoned, clear=False):
            assert RANK5.load_manifest(repo=source_root) == manifest
    finally:
        source_temp.cleanup()

    source_temp, source_root = _source_only_repo()
    try:
        path = source_root.joinpath("rings", "rings_rank5.json")
        changed = CI.loads_exact_json(path.read_text(encoding="utf-8"))
        changed["replay"]["rings"][0]["N"][0][3] = 2
        path.write_bytes(CI.canonical_bytes(changed))
        _must_fail(
            lambda: RANK5.load_manifest(repo=source_root),
            "a changed live released rank-five source")
    finally:
        source_temp.cleanup()

    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["cohort"]["records"].pop(),
        "a reminted fifteen-record denominator")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["cohort"]["records"].reverse(),
        "a reminted reversed source order")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["cohort"]["records"].__setitem__(
            1, copy.deepcopy(row["body"]["cohort"]["records"][0])),
        "a reminted duplicate record")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["cohort"]["records"][0].__setitem__(
            "nonzero_n_row_count", 27),
        "a reminted per-record N-row denominator")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["cohort"]["records"][0].__setitem__(
            "source_record_sha256", "f" * 64),
        "a reminted source-record digest")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["source_binding"]["rank_file"].__setitem__(
            "sha256", "e" * 64),
        "a reminted released rank-file pin")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["source_binding"].__setitem__(
            "release_plan_sha256", "d" * 64),
        "a reminted release-plan pin")
    for field in (
            "historical_ring_list_used_for_selection",
            "prior_product_catalogue_used_for_selection",
            "external_database_used_for_selection",
            "historical_solver_result_used_for_selection",
            "proposal_or_verifier_outcome_used_for_selection",
            "literature_or_model_output_used_for_selection"):
        _mutated_manifest(
            manifest, expected,
            lambda row, field=field: row["body"]["selection_contract"]
                .__setitem__(field, True),
            field + " true")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "arbitrary_subset_may_claim_cohort_completion", True),
        "subset completion authority")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "one_atomic_exact_sp2_batch_for_all_retained_occurrences_required",
            False),
        "a non-atomic future SP2 contract")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "own_canon_result_status_required", "EXACT_KNOWN_MATCH"),
        "an evaluated own-canon status")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "three_database_result_status_required",
            "THREE_DATABASE_UNMATCHED"),
        "an evaluated three-database status")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["future_execution_contract"].__setitem__(
            "timeout_ram_candidate_count_or_rank_scientific_cap_applied", True),
        "a scientific resource cap")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["authority_boundaries"].__setitem__(
            "search_execution_authority", True),
        "search-execution authority")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"].__setitem__("unexpected", 1),
        "an additional body property")
    _mutated_manifest(
        manifest, expected,
        lambda row: row["body"]["cohort"]["totals"].__setitem__(
            "record_count", True),
        "a boolean integer counter")

    duplicate_key = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".json", delete=False)
    try:
        duplicate_key.write(
            '{"schema":"x","schema":"y","manifest_version":"z",'
            '"manifest_id":"q","body":{}}')
        duplicate_key.close()
        _must_fail(
            lambda: RANK5.load_manifest(duplicate_key.name),
            "duplicate-key JSON")
    finally:
        duplicate_key.close()
        Path(duplicate_key.name).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
