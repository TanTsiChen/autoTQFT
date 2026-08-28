#!/usr/bin/env python3
"""Cheap complete-closure controls for the factorized common archive."""

from __future__ import annotations

import contextlib
from dataclasses import replace
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import theory_factorized_braided_lane_neutral_archive as LANE
import theory_factorized_braided_verified_category_adapter as ADAPTER
import theory_factorized_braided_verified_category_adapter_test as FIXTURE


def _must_reject(action, label):
    try:
        action()
    except (
            LANE.FactorizedBraidedLaneNeutralArchiveRejected,
            LANE.ARCHIVE.DurableArchiveRejected):
        return
    raise AssertionError("factorized lane-neutral archive accepted " + label)


def _test_registry():
    production = (
        LANE.REGISTRY.
        compile_lane_neutral_factorized_profile_registry_candidate())
    profiles = []
    for schema, profile in production._profiles.items():
        if schema == C6_RECORDS.RUNTIME.SCHEMA:
            profile = replace(
                profile,
                validator=lambda raw: CI.loads_exact_json(raw.decode("utf-8")))
        profiles.append(profile)
    registry = CLOSURE.compile_candidate_profile_registry(tuple(profiles))
    assert registry.document == production.document
    return registry


def main():
    compiled = ADAPTER._compile_reopened(*FIXTURE._fixture())
    registry = _test_registry()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-common-archive-") as temporary:
        base = Path(temporary)
        output = base / "archive"
        summary = LANE._archive_compiled(compiled, output, registry)
        assert summary["artifact_count"] == 100
        assert summary["artifact_count"] == (
            len(compiled["artifact_assignments"]) + 1)
        assert summary["root_count"] == 1
        assert summary["source_route"] == "category_factorized_v1"
        assert summary["source_primary_receipts_atomically_validated"] is True
        assert summary[
            "source_primary_receipt_internal_artifacts_rehydrated"] is False
        assert summary["c6_receipt_dependencies_resolved"] is True
        assert summary["category_algebra_recomputed"] is False
        assert summary["public_durable_reopen_passed"] is True
        assert all(summary[field] is False for field in LANE._FALSE_AUTHORITIES)
        archive = LANE.ARCHIVE.open_archive_session(registry)
        reopened = archive.load(str(output), summary["manifest_id"])
        assert LANE._validate_resolved(reopened) == summary
        assert set(reopened.artifact_ids) == {
            reference["artifact_id"]
            for reference, _raw in compiled["artifact_assignments"]} | {
                registry.reference["artifact_id"]}
        assert LANE._archive_compiled(
            compiled, output, registry) == summary

        member_id = summary["verified_category_member"]["artifact_id"]
        member_path = Path(LANE.ARCHIVE._object_path(
            str(output / "objects"), member_id))
        original = member_path.read_bytes()
        member_path.write_bytes(original + b"\n")
        try:
            _must_reject(
                lambda: LANE._validate_resolved(
                    archive.load(str(output), summary["manifest_id"])),
                "changed member bytes")
        finally:
            member_path.write_bytes(original)
        assert LANE._validate_resolved(
            archive.load(str(output), summary["manifest_id"])) == summary

        protected = base / "protected"
        protected.mkdir()
        _must_reject(
            lambda: LANE._require_fresh_output(
                protected / "nested-output", (protected,)),
            "an output nested in an input")

        original_compile = LANE.ADAPTER.compile_factorized_verified_member
        entered = []

        def forged(*_args, **_kwargs):
            entered.append(True)
            return compiled

        LANE.ADAPTER.compile_factorized_verified_member = forged
        try:
            _must_reject(
                lambda: LANE.run_real(
                    "unused", "unused", "unused", "unused", "unused",
                    "unused", base / "fresh", repo=base / "repo"),
                "a replaced adapter callpoint")
            assert entered == []
        finally:
            LANE.ADAPTER.compile_factorized_verified_member = original_compile
        LANE._require_callpoints()

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert LANE.main([]) == 0
    assert output.getvalue() == (
        "theory factorized braided lane-neutral archive: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "theory_factorized_braided_lane_neutral_archive_test=PASS "
        "artifacts=100 root=1 physical_reopen=true idempotent=true "
        "category_algebra_recomputed=false authority=false")


if __name__ == "__main__":
    main()
