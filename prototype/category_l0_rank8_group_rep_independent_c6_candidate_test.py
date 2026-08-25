#!/usr/bin/env python3
"""Cheap and optional real controls for rank-eight group independent C6."""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as CORE
import category_l0_rank8_group_rep_independent_c6_candidate as ASSURE
import category_l0_rank8_group_rep_receipt_campaign_candidate as PRIMARY
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except ASSURE.Rank8GroupRepIndependentC6Rejected:
        return
    raise AssertionError(label)


def _reference(identity, schema, ordinal, media_type="application/json"):
    return {
        "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id": identity,
        "artifact_schema": schema,
        "media_type": media_type,
        "byte_count": ordinal,
        "sha256": "%064x" % ordinal,
    }


def _fixture():
    proposal_rows, items, _references, _resolver = PRIMARY._source_state()
    rows = []
    for ordinal, item in enumerate(items, 1):
        rows.append({
            "coordinates": item["coordinates"],
            "subject": item["subject"],
            "primary_receipt": _reference(
                "primary-receipt-%d" % ordinal,
                CONTRACT.RECEIPT_SCHEMA, ordinal),
            "independent_receipt": _reference(
                "independent-receipt-%d" % ordinal,
                CONTRACT.RECEIPT_SCHEMA, ordinal + 3),
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
            "outcome": "PROVED",
        })
    body = {
        "implementation": ASSURE._implementation_reference(),
        "source_verification_manifest_id": (
            "closed-artifact-closure-manifest-sha256-" + "1" * 64),
        "source_verification": _reference(
            PRIMARY.ID_PREFIX + "2" * 64, PRIMARY.SCHEMA, 1),
        "independent_implementation": _reference(
            "independent-implementation", C6.IMPLEMENTATION_SCHEMA, 2),
        "runtime_contract": _reference(
            "runtime", CORE.RUNTIME.SCHEMA, 3),
        "kernel_input": _reference("input", C6.INPUT_SCHEMA, 4),
        "kernel_result": _reference("kernel", C6.KERNEL_SCHEMA, 5),
        "rows": rows,
        "artifact_index": [
            _reference(
                "artifact-%02d" % ordinal,
                "python-source@v1",
                ordinal,
                media_type="text/plain")
            for ordinal in range(1, 37)
        ],
        "member_count": 3,
        "fusion_execution_count": 3,
        "braided_execution_count": 3,
        "one_fresh_independent_process": True,
        "primary_implementation_excluded_from_independent_kernel": True,
        "every_primary_and_independent_outcome_proved": True,
        "independent_c6_assurance_established": True,
        "solver_invoked": False,
        "independent_c7_executed": False,
        **dict(ASSURE._FALSE_AUTHORITIES),
    }
    return ASSURE._root_document(body), proposal_rows


def _cheap_controls():
    root, proposal_rows = _fixture()
    body = root["body"]
    assert body["member_count"] == 3
    assert body["fusion_execution_count"] == 3
    assert body["braided_execution_count"] == 3
    assert body["one_fresh_independent_process"] is True
    assert body["independent_c6_assurance_established"] is True
    assert all(body[name] is False for name in ASSURE._FALSE_AUTHORITIES)
    assert [row["coordinates"] for row in body["rows"]] == [
        row["coordinates"] for row in proposal_rows]
    implementation = body["implementation"]
    assert len(implementation["source_bindings"]) == 14
    for row in implementation["source_bindings"]:
        raw = (ASSURE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"],
            "byte_count": len(raw),
            "sha256": ASSURE._sha256(raw),
        }
    registry = ASSURE._profile_registry()
    assert ASSURE.SCHEMA in registry._profiles
    assert PRIMARY.SCHEMA in registry._profiles
    assert CORE.SUBJECT_SCHEMA in registry._profiles

    changed = copy.deepcopy(root)
    changed["body"]["fusion_execution_count"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "bool-as-int C6 count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "category identity authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "noncanonical C6 artifact index survived")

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
    assert all(event["unit_count"] == 3 for event in events)
    assert all(not any(event[name] for name in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)

    class BrokenStderr:
        def write(self, _value):
            raise OSError("focused broken stderr")

        def flush(self):
            raise OSError("focused broken stderr")

    before = CI.canonical_bytes(root)
    with contextlib.redirect_stderr(BrokenStderr()):
        ASSURE._emit_progress("INDEPENDENT_C6", "STARTED")
    assert CI.canonical_bytes(root) == before

    repo_output = ASSURE._ROOT / ".focused-rank8-group-c6-must-not-exist"
    assert not repo_output.exists()
    _must_reject(
        lambda: ASSURE.run_real("absent", "absent", repo_output),
        "output inside repository reached source reopen")
    with tempfile.TemporaryDirectory() as parent:
        source = Path(parent) / "source"
        source.mkdir()
        _must_reject(
            lambda: ASSURE._require_output(
                source / "nested-output", source, {}),
            "output inside the source archive survived")
        future_source = Path(parent) / "output" / "future-source"
        _must_reject(
            lambda: ASSURE._require_output(
                Path(parent) / "output",
                future_source, {}),
            "output containing the source archive survived")
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert ASSURE.main([]) == 0
    assert output.getvalue() == (
        "rank8 group independent C6: UNRUN (explicit --run-real required)\n")
    print(
        "category_l0_rank8_group_rep_independent_c6_candidate_test: PASS "
        "members=3 fusion=3 braided=3 fresh_process=1 default_unrun=true "
        "authority=false")


def _real_controls(source_archive, source_manifest):
    with tempfile.TemporaryDirectory() as parent:
        output = Path(parent) / "archive"
        result = ASSURE.run_real(source_archive, source_manifest, output)
        assert result["member_count"] == 3
        assert result["category_families"] == [
            "Rep(D20)", "Rep(D26)", "Rep(Dic5)"]
        assert result["fusion_execution_count"] == 3
        assert result["braided_execution_count"] == 3
        assert result["independent_c6_assurance_established"] is True
        assert result["public_durable_reopen_passed"] is True
        assert ASSURE.reopen(
            source_archive, source_manifest,
            output, result["manifest_id"]) == result
    print(
        "category_l0_rank8_group_rep_independent_c6_candidate_test: PASS "
        "real=true members=3 independent_receipts=3 durable_reopen=true")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--source-archive")
    parser.add_argument("--source-manifest")
    arguments = parser.parse_args(argv)
    _cheap_controls()
    if arguments.run_real:
        if not arguments.source_archive or not arguments.source_manifest:
            parser.error("--run-real requires source archive and manifest")
        _real_controls(arguments.source_archive, arguments.source_manifest)


if __name__ == "__main__":
    main()
