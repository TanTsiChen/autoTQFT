#!/usr/bin/env python3
"""Cheap controls for the R4_005 A1 level-7 independent C7 wrapper."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_exact_independent_c7_archive_core_candidate as CORE
import category_l0_rank4_a1_level7_even_independent_c7_candidate as ASSURE
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except ASSURE.Rank4A1Level7EvenIndependentC7Rejected:
        return
    raise AssertionError(label)


def _must_be_unavailable(action, label):
    try:
        action()
    except ASSURE.Rank4A1Level7EvenIndependentC7Unavailable:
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
        "coordinates": ASSURE.IDENTITY_ROOT.PRIMARY._coordinates(),
        "occurrence_id": ASSURE.IDENTITY_ROOT.OCCURRENCE_ID,
        "subject": subject,
        "sp2_kernel": kernel,
        "joint_c7_math": math,
        "fusion_category_identity_id": "SP2-sha256-" + "2" * 64,
        "braided_category_identity_id": "SP2-sha256-" + "3" * 64,
        "based_ring_automorphism_order": 2,
        "joint_candidate_count": 4,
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
        "based_ring_minimizer_count": 2,
        "invariant_candidate_count": 4,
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


def main():
    root = _fixture()
    body = root["body"]
    assert ASSURE._validate_root(copy.deepcopy(root)) == root
    assert body["member_count"] == body["joint_replay_count"] == 1
    assert body["based_ring_minimizer_count"] == 2
    assert body["invariant_candidate_count"] == 4
    assert body["rows"][0]["coordinates"] == (
        ASSURE.IDENTITY_ROOT.PRIMARY._coordinates())
    assert len(body["artifact_index"]) == 50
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
    changed["body"]["r4_search_disposition_authority"] = True
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "R4 search disposition authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: ASSURE._validate_root(changed),
        "noncanonical artifact index survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        ASSURE._emit_progress(
            "JOINT_C7", "STARTED",
            unit_id=ASSURE.IDENTITY_ROOT.OCCURRENCE_ID,
            unit_ordinal=1, unit_count=1)
        ASSURE._emit_progress(
            "JOINT_C7", "RETURNED",
            unit_id=ASSURE.IDENTITY_ROOT.OCCURRENCE_ID,
            unit_ordinal=1, unit_count=1)
    events = [CI.loads_exact_json(line.removeprefix(
        ASSURE._PROGRESS_PREFIX)) for line in progress.getvalue().splitlines()]
    assert [event["state"] for event in events] == ["STARTED", "RETURNED"]
    assert all(event["unit_ordinal"] == event["unit_count"] == 1
               for event in events)
    assert all(not any(event[field] for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)
    _must_be_unavailable(
        lambda: ASSURE._require_live_evaluator_runtime({}),
        "absent evaluator runtime survived fail-fast preflight")

    repo_output = ASSURE._ROOT / ".focused-rank4-r4-005-c7-must-not-exist"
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
        "rank4 R4_005 A1 level7 even independent C7: UNRUN "
        "(explicit --run-real required)\n")
    print(
        "category_l0_rank4_a1_level7_even_independent_c7_candidate_test: "
        "PASS members=1 joint_replays=1 artifact_index=50 "
        "default_unrun=true authority=false")


if __name__ == "__main__":
    main()
