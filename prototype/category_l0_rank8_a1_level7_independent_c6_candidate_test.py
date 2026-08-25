#!/usr/bin/env python3
"""Cheap controls for rank-eight A1 level-7 independent C6."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as CORE
import category_l0_rank8_a1_level7_independent_c6_candidate as ASSURE
import category_l0_rank8_a1_level7_local_verification_candidate as PRIMARY
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except ASSURE.Rank8A1Level7IndependentC6Rejected:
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


def _coordinates():
    return {
        "source": "A1_LEVEL_7",
        "level": 7,
        "workload_ordinal": 31,
        "ring_ordinal": 14,
        "route_id": (
            "category-l0-rank8-a1-level7-route-sha256-"
            "64fd56d9521fcf196508eed7227344f603bc890951d348a47aec19832243ea95"),
    }


def _fixture():
    row = {
        "coordinates": _coordinates(),
        "subject": _reference(
            "rank8-a1-level7-transported-spec-sha256-" + "1" * 64,
            CORE.SUBJECT_SCHEMA, 1),
        "primary_receipt": _reference(
            "primary-receipt", CONTRACT.RECEIPT_SCHEMA, 2),
        "independent_receipt": _reference(
            "independent-receipt", CONTRACT.RECEIPT_SCHEMA, 3),
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
        "outcome": "PROVED",
    }
    body = {
        "implementation": ASSURE._implementation_reference(),
        "source_verification_manifest_id": (
            "closed-artifact-closure-manifest-sha256-" + "1" * 64),
        "source_verification": _reference(
            PRIMARY.ID_PREFIX + "2" * 64, PRIMARY.SCHEMA, 4),
        "independent_implementation": _reference(
            "independent-implementation", C6.IMPLEMENTATION_SCHEMA, 5),
        "runtime_contract": _reference(
            "runtime", CORE.RUNTIME.SCHEMA, 6),
        "kernel_input": _reference("input", C6.INPUT_SCHEMA, 7),
        "kernel_result": _reference("kernel", C6.KERNEL_SCHEMA, 8),
        "rows": [row],
        "artifact_index": [
            _reference(
                "artifact-%02d" % ordinal,
                "python-source@v1", ordinal, media_type="text/plain")
            for ordinal in range(1, 31)],
        "member_count": 1,
        "fusion_execution_count": 1,
        "braided_execution_count": 1,
        "one_fresh_independent_process": True,
        "primary_implementation_excluded_from_independent_kernel": True,
        "every_primary_and_independent_outcome_proved": True,
        "independent_c6_assurance_established": True,
        "solver_invoked": False,
        "independent_c7_executed": False,
        **dict(ASSURE._FALSE_AUTHORITIES),
    }
    return ASSURE._root_document(body)


def main():
    root = _fixture()
    body = root["body"]
    assert ASSURE._validate_root(copy.deepcopy(root)) == root
    assert body["member_count"] == 1
    assert body["fusion_execution_count"] == 1
    assert body["braided_execution_count"] == 1
    assert body["rows"][0]["coordinates"] == _coordinates()
    assert body["one_fresh_independent_process"] is True
    assert body["independent_c6_assurance_established"] is True
    assert len(body["artifact_index"]) == 30
    assert all(body[name] is False for name in ASSURE._FALSE_AUTHORITIES)
    assert len(body["implementation"]["source_bindings"]) == 14
    for binding in body["implementation"]["source_bindings"]:
        raw = (ASSURE._ROOT / binding["path"]).read_bytes()
        assert binding == {
            "path": binding["path"],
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
    changed["body"]["general_solver_skip_authority"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "solver-skip authority mutation survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "noncanonical artifact index survived")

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

    repo_output = ASSURE._ROOT / ".focused-rank8-a1-c6-must-not-exist"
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
            "output inside source archive survived")
        future_source = Path(parent) / "output" / "future-source"
        _must_reject(
            lambda: ASSURE._require_output(
                Path(parent) / "output", future_source, {}),
            "output containing source archive survived")

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert ASSURE.main([]) == 0
    assert output.getvalue() == (
        "rank8 A1 level7 independent C6: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "category_l0_rank8_a1_level7_independent_c6_candidate_test: "
        "PASS members=1 fusion=1 braided=1 fresh_process=1 "
        "default_unrun=true authority=false")


if __name__ == "__main__":
    main()
