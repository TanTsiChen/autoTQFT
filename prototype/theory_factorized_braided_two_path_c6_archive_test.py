#!/usr/bin/env python3
"""Cheap durable controls for the factorized F/R two-path C6 archive."""

from __future__ import annotations

import contextlib
import copy
import io
import os
from pathlib import Path
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate_test as FIXTURE
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_two_path_c6_archive as ASSURE


def _must_reject(action, label):
    try:
        action()
    except ASSURE.FactorizedBraidedTwoPathC6Rejected:
        return
    raise AssertionError("factorized two-path C6 accepted " + label)


def _source():
    identity = {
        "schema": ASSURE.SOURCE.IDENTITY.SCHEMA,
        "result_id": "causal-discovery-braided-identity-sha256-" + "1" * 64,
        "body": {
            "survivor_identity_result": {
                "result_id": "causal-survivor-identity-sha256:" + "2" * 64,
            },
        },
    }
    raw = CI.canonical_bytes(identity)
    reference = CONTRACT.artifact_reference(
        identity["result_id"], identity["schema"], raw)
    return {
        "identity": identity,
        "identity_raw": raw,
    }, reference, FIXTURE._pair()


def main():
    schema = CI.loads_exact_json(
        ASSURE._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    source, source_reference, pair = _source()

    original_source_state = ASSURE._source_state
    original_kernel = ASSURE.CORE._kernel_execution
    original_runtime_loader = ASSURE.CORE._runtime_loader
    original_c6_repo = ASSURE.CORE.C6._REPO

    def source_state(_discovery, _source_root, _repo):
        return copy.deepcopy(source), copy.deepcopy(source_reference), copy.deepcopy(pair)

    def runtime_loader(raw):
        assert CI.loads_exact_json(raw.decode("utf-8")) == {
            "focused": "runtime"}
        return {"attestation_id": "focused-independent-runtime"}

    ASSURE._source_state = source_state
    ASSURE.CORE._kernel_execution = FIXTURE._fake_kernel_execution
    ASSURE.CORE._runtime_loader = runtime_loader
    ASSURE._profile_registry.cache_clear()
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-factorized-two-path-c6-") as temporary:
            base = Path(temporary)
            repository = base / "repository"
            discovery = base / "discovery"
            component_files = (
                set(ASSURE.CORE.C6._COMPONENT_FILES) |
                set(ASSURE._SOURCE_PATHS) | {
                    "prototype/category_l0_exact_independent_c6_archive_"
                    "core_candidate.py",
                })
            for relative in sorted(component_files):
                source_path = Path(original_c6_repo) / relative
                target_path = repository / relative
                target_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source_path, target_path)
            registry_path = repository / "prototype/theory_boundary_registry.json"
            registry = CI.loads_exact_json(
                registry_path.read_text(encoding="utf-8"))
            registry["focused_verdict_inert_metadata"] = {
                "purpose": "prove source-bound historical replay",
            }
            registry_path.write_bytes(CI.canonical_bytes(registry))
            discovery.mkdir()
            output = base / "assurance"
            ASSURE.CORE.C6._REPO = str(repository)
            summary = ASSURE.run_real(
                discovery, base, output, repo=repository,
                environment=dict(os.environ))
            assert summary["member_count"] == 1
            assert summary["fusion_execution_count"] == 1
            assert summary["braided_execution_count"] == 1
            assert summary["all_six_receipts_proved"] is True
            assert summary["public_durable_reopen_passed"] is True
            ASSURE.CORE.C6._REPO = original_c6_repo
            _must_reject(
                lambda: ASSURE.reopen(
                    discovery, base, output, summary["manifest_id"],
                    repo=original_c6_repo),
                "a different implementation checkout")
            assert ASSURE.reopen(
                discovery, base, output, summary["manifest_id"],
                repo=repository) == summary
            receipt_ids = [
                summary[field] for field in (
                    "fusion_primary_receipt_id",
                    "fusion_independent_receipt_id",
                    "fusion_assurance_receipt_id",
                    "braided_primary_receipt_id",
                    "braided_independent_receipt_id",
                    "braided_assurance_receipt_id")]
            assert len(receipt_ids) == len(set(receipt_ids)) == 6
            assert all(summary[field] is False
                       for field in ASSURE._FALSE_AUTHORITIES)

            archive = ASSURE.ARCHIVE.open_archive_session(
                ASSURE._profile_registry())
            resolved = archive.load(str(output), summary["manifest_id"])
            root_id = resolved.root_ids[0]
            root = ASSURE._root_loader(resolved.artifact_bytes(root_id))
            assert root["body"]["source_discovery"] == source_reference
            assert root["body"]["paths"]["fusion"][
                "primary_receipt"] == pair["fusion_receipt_reference"]
            assert root["body"]["paths"]["braided"][
                "primary_receipt"] == pair["braided_receipt_reference"]
            assert len(root["body"]["artifact_index"]) == len(
                set(row["artifact_id"]
                    for row in root["body"]["artifact_index"]))

            changed = copy.deepcopy(root)
            changed["body"]["category_identity_authority"] = True
            _must_reject(
                lambda: ASSURE._validate_root(changed),
                "category-identity authority")
            changed = copy.deepcopy(root)
            changed["body"]["fusion_execution_count"] = True
            _must_reject(
                lambda: ASSURE._validate_root(changed),
                "bool-as-int execution count")
            changed = copy.deepcopy(root)
            changed["body"]["artifact_index"].reverse()
            _must_reject(
                lambda: ASSURE._validate_root(changed),
                "a noncanonical artifact index")
            _must_reject(
                lambda: ASSURE.run_real(
                    discovery, base, output, repo=repository,
                    environment=dict(os.environ)),
                "an existing output")
    finally:
        ASSURE._source_state = original_source_state
        ASSURE.CORE._kernel_execution = original_kernel
        ASSURE.CORE._runtime_loader = original_runtime_loader
        ASSURE.CORE.C6._REPO = original_c6_repo
        ASSURE._profile_registry.cache_clear()

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        for phase in ASSURE._PROGRESS_PHASES:
            ASSURE._emit_progress(phase, "STARTED")
            ASSURE._emit_progress(phase, "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(
            ASSURE._PROGRESS_PREFIX).rstrip("\n"))
        for line in progress.getvalue().splitlines(keepends=True)]
    assert len(events) == 6
    assert [event["unit_ordinal"] for event in events] == [1, 1, 2, 2, 3, 3]
    assert all(not any(event[field] for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert ASSURE.main([]) == 0
    assert output.getvalue() == (
        "factorized braided two-path C6: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "theory_factorized_braided_two_path_c6_archive_test=PASS "
        "one_kernel=true six_receipts=true durable_reopen=true "
        "historical_source_bound=true default_unrun=true authority=false")


if __name__ == "__main__":
    main()
