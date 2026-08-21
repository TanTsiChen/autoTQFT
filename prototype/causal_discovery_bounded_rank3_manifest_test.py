#!/usr/bin/env python3
"""Cheap exact and adversarial checks for the bounded rank-3 A0 manifest."""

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
import causal_discovery_bounded_rank3_manifest as RANK3


def _must_fail(action, label):
    try:
        action()
    except (ValueError, TypeError):
        return
    raise AssertionError("bounded rank-3 A0 accepted " + label)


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
    document["manifest_id"] = RANK3.manifest_identity(document["body"])
    return document


def _mutated_manifest(manifest, mutate, label):
    changed = copy.deepcopy(manifest)
    mutate(changed)
    _remint(changed)
    path = _write_document(changed)
    try:
        _must_fail(lambda: RANK3.load_manifest(path), label)
    finally:
        path.unlink(missing_ok=True)


def _source_only_repo():
    temporary = tempfile.TemporaryDirectory(
        prefix="autotqft-bounded-rank3-source-only-")
    root = Path(temporary.name)
    shutil.copytree(RANK3.REPO.joinpath("rings"), root.joinpath("rings"))
    return temporary, root


def main():
    for function in (RANK3.load_manifest, RANK3.load_cohort):
        signature = inspect.signature(function)
        assert set(signature.parameters) == {"path", "repo"}
        assert all(name not in signature.parameters for name in (
            "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
            "candidate_cap", "rank_cap", "expected_outcomes", "kb_dir",
            "external_database"))

    manifest = RANK3.load_manifest()
    assert manifest == RANK3.expected_document()
    assert manifest["manifest_id"] == RANK3.FROZEN_MANIFEST_ID
    body = manifest["body"]
    assert body["authority"] == RANK3.AUTHORITY
    selection = body["selection_contract"]
    assert selection["released_rank3_denominator_replayed"] is True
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
    assert tuple(row["ring_id"] for row in records) == RANK3.COHORT_IDS
    assert [row["cohort_ordinal"] for row in records] == [1, 2, 3, 4]
    assert [row["canon_position"] for row in records] == [1, 2, 3, 4]
    assert [row["nonzero_n_row_count"] for row in records] == [10, 11, 14, 9]
    assert cohort["totals"] == {
        "record_count": 4,
        "nonzero_n_row_count": 44,
        "n_multiplicity_sum": 44,
        "maximum_fusion_multiplicity": 1,
    }
    assert len({row["source_record_sha256"] for row in records}) == 4
    assert all(row["maximum_fusion_multiplicity"] == 1 for row in records)

    execution = body["future_execution_contract"]
    assert execution["full_frozen_cohort_required_for_cohort_completion"] is True
    assert execution["arbitrary_subset_may_claim_cohort_completion"] is False
    assert execution["first_ordinal_profile_may_claim_cohort_completion"] is False
    assert execution["external_or_prior_product_data_may_seed_proposals"] is False
    assert execution[
        "timeout_ram_candidate_count_or_rank_scientific_cap_applied"] is False
    assert all(value is False for value in body["authority_boundaries"].values())

    loaded = RANK3.load_cohort()
    assert loaded["manifest"] == manifest
    assert tuple(row["ring_id"] for row in loaded["records"]) == RANK3.COHORT_IDS
    assert sum(len(row["source_record"]["N"])
               for row in loaded["records"]) == 44
    assert all(row["source_record"]["rank"] == 3
               for row in loaded["records"])
    assert [
        RANK3._sha256(CI.canonical_bytes(row["source_record"]))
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
            assert RANK3.load_manifest(repo=source_root) == manifest
            assert RANK3.load_cohort(repo=source_root)["manifest"] == manifest
    finally:
        source_temp.cleanup()

    source_temp, source_root = _source_only_repo()
    try:
        path = source_root.joinpath("rings", "rings_rank3.json")
        changed = CI.loads_exact_json(path.read_text(encoding="utf-8"))
        changed["replay"]["rings"][0]["N"][0][3] = 2
        path.write_bytes(CI.canonical_bytes(changed))
        _must_fail(
            lambda: RANK3.load_manifest(repo=source_root),
            "a changed live released rank-3 source")
    finally:
        source_temp.cleanup()

    _mutated_manifest(
        manifest,
        lambda row: row["body"]["cohort"]["records"].pop(),
        "a reminted three-record denominator")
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
            "timeout_ram_candidate_count_or_rank_scientific_cap_applied", True),
        "a scientific resource cap")
    _mutated_manifest(
        manifest,
        lambda row: row["body"]["authority_boundaries"].__setitem__(
            "search_execution_authority", True),
        "search-execution authority")

    duplicate_key = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".json", delete=False)
    try:
        duplicate_key.write(
            '{"schema":"x","schema":"y","manifest_version":"z",'
            '"manifest_id":"q","body":{}}')
        duplicate_key.close()
        _must_fail(
            lambda: RANK3.load_manifest(duplicate_key.name),
            "duplicate-key JSON")
    finally:
        duplicate_key.close()
        Path(duplicate_key.name).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
