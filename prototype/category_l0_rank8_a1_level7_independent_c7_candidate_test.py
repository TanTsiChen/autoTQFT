#!/usr/bin/env python3
"""Cheap controls for rank-eight A1 level-7 independent C7."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_exact_independent_c7_archive_core_candidate as CORE
import category_l0_rank8_a1_level7_independent_c7_candidate as ASSURE
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except ASSURE.Rank8A1Level7IndependentC7Rejected:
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
    identity = _reference(
        ASSURE.IDENTITY_ROOT.ID_PREFIX + "1" * 64,
        ASSURE.IDENTITY_ROOT.SCHEMA, 1)
    implementation = CORE.C7_RECORD.implementation_reference(
        CORE.C7_RECORD.implementation_document())
    artifacts = [identity]
    artifacts.extend(
        reference for reference, _raw in
        CORE.C7_RECORD.implementation_assignments())
    subject = _reference("subject", CORE.SUBJECT_SCHEMA, 100)
    kernel = _reference("kernel", CORE.SP2.KERNEL_SCHEMA, 101)
    math = _reference(
        ASSURE.MATH_PREFIX + "%064x" % 102, CORE.C7.MATH_SCHEMA, 102)
    artifacts.extend((subject, kernel, math))
    row = {
        "coordinates": _coordinates(),
        "occurrence_id": "rank8-a1-level7-000031",
        "subject": subject,
        "sp2_kernel": kernel,
        "joint_c7_math": math,
        "fusion_category_identity_id": "SP2-sha256-" + "2" * 64,
        "braided_category_identity_id": "SP2-sha256-" + "3" * 64,
        "based_ring_automorphism_order": 4,
        "joint_candidate_count": 8,
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
    }
    body = {
        "implementation": ASSURE._implementation_reference(),
        "source_identity_manifest_id": (
            "closed-artifact-closure-manifest-sha256-" + "4" * 64),
        "source_identity": identity,
        "independent_c7_implementation": implementation,
        "rows": [row],
        "artifact_index": sorted(artifacts, key=lambda item: item["artifact_id"]),
        "member_count": 1,
        "joint_replay_count": 1,
        "evaluator_launch_count": 1,
        "based_ring_minimizer_count": 4,
        "invariant_candidate_count": 8,
        "all_source_identities_deep_reopened": True,
        "all_complete_minimizer_fibres_consumed": True,
        "all_independent_sp2_envelopes_agreed": True,
        "complete_independent_implementation_closure_retained": True,
        "independent_c7_assurance_established": True,
        "primary_c7_implementation_imported": False,
        "category_algebra_recomputed": False,
        "durable_reopen_reexecutes_c7": False,
        **dict(ASSURE._FALSE_AUTHORITIES),
    }
    return ASSURE._root_document(body)


def _core_observer_controls():
    subject_raw = CI.canonical_bytes({"subject": "focused"})
    kernel_raw = CI.canonical_bytes({"kernel": "focused"})
    subject = CONTRACT.artifact_reference(
        "focused-subject", CORE.SUBJECT_SCHEMA, subject_raw)
    kernel_reference = CONTRACT.artifact_reference(
        "focused-kernel", CORE.SP2.KERNEL_SCHEMA, kernel_raw)
    validated = ({
        "coordinates": _coordinates(),
        "occurrence_id": "rank8-a1-level7-000031",
        "subject": subject,
        "subject_raw": subject_raw,
        "sp2_kernel": kernel_reference,
        "kernel_raw": kernel_raw,
        "logical": {"R": {}},
        "kernel": {
            "semantic_subject": {"id": "SP2-sha256-" + "1" * 64},
            "fusion_semantic_parent": {"id": "SP2-sha256-" + "2" * 64},
            "based_ring_automorphism_order": 2,
        },
    },)
    implementation_reference = _reference(
        "focused-implementation", CORE.C7_RECORD.IMPLEMENTATION_SCHEMA, 1)
    original_validate = CORE.validate_source_rows
    original_document = CORE.C7_RECORD.implementation_document
    original_assignments = CORE.C7_RECORD.implementation_assignments
    original_reference = CORE.C7_RECORD.implementation_reference
    original_replay = CORE.C7.replay_category_identity
    original_math = CORE.validate_math
    try:
        CORE.validate_source_rows = lambda _rows: validated
        CORE.C7_RECORD.implementation_document = lambda: {}
        CORE.C7_RECORD.implementation_assignments = lambda _value=None: ()
        CORE.C7_RECORD.implementation_reference = (
            lambda _value=None: implementation_reference)
        calls = []

        def replay(*_args, **_kwargs):
            calls.append(1)
            return {"schema": "focused-math", "body": {"value": 1}}

        CORE.C7.replay_category_identity = replay
        CORE.validate_math = lambda document, *_args, **_kwargs: document
        expected = CORE.execute((), math_prefix="focused-math-")
        assert calls == [1]

        def broken(*_args):
            raise OSError("focused broken progress")

        calls.clear()
        observed = CORE.execute(
            (), math_prefix="focused-math-", progress=broken)
        assert calls == [1]
        assert CI.canonical_bytes(expected["rows"]) == CI.canonical_bytes(
            observed["rows"])
        assert expected["artifacts"] == observed["artifacts"]

        CORE.C7.replay_category_identity = lambda *_args, **_kwargs: (
            (_ for _ in ()).throw(CORE.C7.IndependentC7Disagreement("focused")))
        try:
            CORE.execute((), math_prefix="focused-math-")
        except CORE.ExactIndependentC7ArchiveCoreRejected:
            pass
        else:
            raise AssertionError("C7 disagreement was classified unavailable")
        CORE.C7.replay_category_identity = lambda *_args, **_kwargs: (
            (_ for _ in ()).throw(CORE.C7.IndependentC7Unavailable("focused")))
        try:
            CORE.execute((), math_prefix="focused-math-")
        except CORE.ExactIndependentC7ArchiveCoreUnavailable:
            pass
        else:
            raise AssertionError("C7 unavailable was classified rejected")
    finally:
        CORE.validate_source_rows = original_validate
        CORE.C7_RECORD.implementation_document = original_document
        CORE.C7_RECORD.implementation_assignments = original_assignments
        CORE.C7_RECORD.implementation_reference = original_reference
        CORE.C7.replay_category_identity = original_replay
        CORE.validate_math = original_math


def main():
    root = _fixture()
    body = root["body"]
    assert ASSURE._validate_root(copy.deepcopy(root)) == root
    assert body["member_count"] == 1
    assert body["joint_replay_count"] == 1
    assert body["evaluator_launch_count"] == 1
    assert body["based_ring_minimizer_count"] == 4
    assert body["invariant_candidate_count"] == 8
    assert body["rows"][0]["coordinates"] == _coordinates()
    assert len(body["artifact_index"]) == 48
    assert all(body[field] is False for field in ASSURE._FALSE_AUTHORITIES)
    assert len(body["implementation"]["source_bindings"]) == 11
    for binding in body["implementation"]["source_bindings"]:
        raw = (ASSURE._ROOT / binding["path"]).read_bytes()
        assert binding == {
            "path": binding["path"],
            "byte_count": len(raw),
            "sha256": ASSURE._sha256(raw),
        }
    assert {
        row["artifact_schema"]
        for row in ASSURE._profile_registry().document["body"]["profiles"]
    } == {ASSURE.SCHEMA, ASSURE.IDENTITY_ROOT.SCHEMA,
          *CORE.common_child_profiles()}

    changed = copy.deepcopy(root)
    changed["body"]["invariant_candidate_count"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "bool-as-int invariant count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "C7 identity authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "noncanonical artifact index survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        ASSURE._emit_progress(
            "JOINT_C7", "STARTED", unit_id="rank8-a1-level7-000031",
            unit_ordinal=1, unit_count=1)
        ASSURE._emit_progress(
            "JOINT_C7", "RETURNED", unit_id="rank8-a1-level7-000031",
            unit_ordinal=1, unit_count=1)
    events = [CI.loads_exact_json(line.removeprefix(
        ASSURE._PROGRESS_PREFIX)) for line in progress.getvalue().splitlines()]
    assert [event["state"] for event in events] == ["STARTED", "RETURNED"]
    assert all(event["unit_ordinal"] == event["unit_count"] == 1
               for event in events)
    assert all(not any(event[field] for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)
    _core_observer_controls()

    repo_output = ASSURE._ROOT / ".focused-rank8-a1-c7-must-not-exist"
    assert not repo_output.exists()
    _must_reject(
        lambda: ASSURE.run_real(
            "absent", "absent", "absent", "absent",
            "absent", "absent", repo_output),
        "output inside repository reached identity reopen")
    with tempfile.TemporaryDirectory() as parent:
        identity = Path(parent) / "identity"
        identity.mkdir()
        _must_reject(
            lambda: ASSURE._require_output(
                identity / "output", Path(parent) / "primary",
                Path(parent) / "c6", identity, {}),
            "output inside identity archive survived")

    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        assert ASSURE.main([]) == 0
    assert stdout.getvalue() == (
        "rank8 A1 level7 independent C7: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "category_l0_rank8_a1_level7_independent_c7_candidate_test: "
        "PASS members=1 joint_replays=1 observer_fail_open=true "
        "artifact_index=48 default_unrun=true authority=false")


if __name__ == "__main__":
    main()
