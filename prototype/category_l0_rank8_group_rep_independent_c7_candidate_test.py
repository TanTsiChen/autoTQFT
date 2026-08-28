#!/usr/bin/env python3
"""Cheap and optional real controls for rank-eight group independent C7."""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_exact_independent_c7_archive_core_candidate as CORE
import category_l0_rank8_group_rep_independent_c7_candidate as CANDIDATE
import category_l0_rank8_group_rep_receipt_campaign_candidate as PRIMARY
import solver_verifier_contract as CONTRACT


def _must_reject(action, label):
    try:
        action()
    except CANDIDATE.Rank8GroupRepIndependentC7Rejected:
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
    proposal_rows, _items, _references, _resolver = PRIMARY._source_state()
    identity_reference = _reference(
        CANDIDATE.IDENTITY_ROOT.ID_PREFIX + "1" * 64,
        CANDIDATE.IDENTITY_ROOT.SCHEMA, 1)
    implementation_reference = CORE.C7_RECORD.implementation_reference(
        CORE.C7_RECORD.implementation_document())
    artifact_index = [identity_reference]
    artifact_index.extend(
        reference for reference, _raw in
        CORE.C7_RECORD.implementation_assignments())
    rows = []
    ordinal = 100
    for index, proposal in enumerate(proposal_rows):
        coordinates = copy.deepcopy(proposal["coordinates"])
        subject = _reference(
            "subject-%d" % index, CORE.SUBJECT_SCHEMA, ordinal)
        ordinal += 1
        kernel = _reference(
            "kernel-%d" % index, CORE.SP2.KERNEL_SCHEMA, ordinal)
        ordinal += 1
        math = _reference(
            CANDIDATE.MATH_PREFIX + "%064x" % ordinal,
            CORE.C7.MATH_SCHEMA, ordinal)
        ordinal += 1
        artifact_index.extend((subject, kernel, math))
        rows.append({
            "coordinates": coordinates,
            "occurrence_id": "rank8-group-rep-%06d" % coordinates[
                "workload_ordinal"],
            "subject": subject,
            "sp2_kernel": kernel,
            "joint_c7_math": math,
            "fusion_category_identity_id": "SP2-sha256-" + "%064x" % (
                10 + index),
            "braided_category_identity_id": "SP2-sha256-" + "%064x" % (
                20 + index),
            "based_ring_automorphism_order": 4,
            "joint_candidate_count": 8,
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
    body = {
        "implementation": CANDIDATE._implementation_reference(),
        "source_identity_manifest_id": (
            "closed-artifact-closure-manifest-sha256-" + "2" * 64),
        "source_identity": identity_reference,
        "independent_c7_implementation": implementation_reference,
        "rows": rows,
        "artifact_index": sorted(
            artifact_index, key=lambda row: row["artifact_id"]),
        "member_count": 3,
        "joint_replay_count": 3,
        "evaluator_launch_count": 3,
        "based_ring_minimizer_count": 12,
        "invariant_candidate_count": 24,
        "all_source_identities_deep_reopened": True,
        "all_complete_minimizer_fibres_consumed": True,
        "all_independent_sp2_envelopes_agreed": True,
        "complete_independent_implementation_closure_retained": True,
        "independent_c7_assurance_established": True,
        "primary_c7_implementation_imported": False,
        "category_algebra_recomputed": False,
        "durable_reopen_reexecutes_c7": False,
        **dict(CANDIDATE._FALSE_AUTHORITIES),
    }
    return CANDIDATE._root_document(body)


def _core_observer_controls():
    subject_raw = CI.canonical_bytes({"subject": "focused"})
    kernel_raw = CI.canonical_bytes({"kernel": "focused"})
    subject = CONTRACT.artifact_reference(
        "focused-subject", CORE.SUBJECT_SCHEMA, subject_raw)
    kernel_reference = CONTRACT.artifact_reference(
        "focused-kernel", CORE.SP2.KERNEL_SCHEMA, kernel_raw)
    validated = tuple({
        "coordinates": {"category_family": "focused-%d" % ordinal},
        "occurrence_id": "focused-occurrence-%d" % ordinal,
        "subject": subject,
        "subject_raw": subject_raw,
        "sp2_kernel": kernel_reference,
        "kernel_raw": kernel_raw,
        "logical": {"R": {}},
        "kernel": {
            # Deliberately repeat the same identities: occurrence-level C7
            # assurance must never be skipped after an identity collision.
            "semantic_subject": {"id": "SP2-sha256-" + "1" * 64},
            "fusion_semantic_parent": {"id": "SP2-sha256-" + "2" * 64},
            "based_ring_automorphism_order": 2,
        },
    } for ordinal in range(1, 4))
    implementation_reference = _reference(
        "focused-implementation",
        CORE.C7_RECORD.IMPLEMENTATION_SCHEMA, 1)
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
        replay_calls = []

        def replay(*_args, **_kwargs):
            replay_calls.append(len(replay_calls) + 1)
            return {"schema": "focused-math", "body": {"value": 1}}

        CORE.C7.replay_category_identity = replay
        CORE.validate_math = lambda document, *_args, **_kwargs: document
        expected = CORE.execute((), math_prefix="focused-math-")
        assert replay_calls == [1, 2, 3]

        def broken(*_args):
            raise OSError("focused broken progress")

        replay_calls.clear()
        observed = CORE.execute(
            (), math_prefix="focused-math-", progress=broken)
        assert replay_calls == [1, 2, 3]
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


def _cheap_controls():
    schema = CI.loads_exact_json(
        CANDIDATE._SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    root = _fixture()
    body = root["body"]
    assert CANDIDATE._schema_validator().is_valid(root)
    assert body["member_count"] == 3
    assert body["joint_replay_count"] == 3
    assert body["evaluator_launch_count"] == 3
    assert body["based_ring_minimizer_count"] == 12
    assert body["invariant_candidate_count"] == 24
    assert len(body["artifact_index"]) == 56
    assert all(body[field] is False for field in CANDIDATE._FALSE_AUTHORITIES)
    implementation = body["implementation"]
    assert len(implementation["source_bindings"]) == 11
    for row in implementation["source_bindings"]:
        raw = (CANDIDATE._ROOT / row["path"]).read_bytes()
        assert row == {
            "path": row["path"], "byte_count": len(raw),
            "sha256": CANDIDATE._sha256(raw)}
    expected_profiles = {
        CANDIDATE.SCHEMA, CANDIDATE.IDENTITY_ROOT.SCHEMA,
        *CORE.common_child_profiles()}
    assert {
        row["artifact_schema"] for row in
        CANDIDATE._profile_registry().document["body"]["profiles"]
    } == expected_profiles

    changed = copy.deepcopy(root)
    changed["body"]["invariant_candidate_count"] = True
    _must_reject(
        lambda: CANDIDATE._validate_root(changed),
        "bool-as-int C7 candidate count survived")
    changed = copy.deepcopy(root)
    changed["body"]["category_identity_authority"] = True
    _must_reject(
        lambda: CANDIDATE._validate_root(changed),
        "C7 category identity authority survived")
    changed = copy.deepcopy(root)
    changed["body"]["artifact_index"].reverse()
    _must_reject(
        lambda: CANDIDATE._validate_root(changed),
        "noncanonical C7 artifact index survived")

    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        CANDIDATE._emit_progress(
            "JOINT_C7", "STARTED", unit_id="focused",
            unit_ordinal=1, unit_count=3)
        CANDIDATE._emit_progress(
            "JOINT_C7", "RETURNED", unit_id="focused",
            unit_ordinal=1, unit_count=3)
    events = [CI.loads_exact_json(line.removeprefix(
        CANDIDATE._PROGRESS_PREFIX)) for line in progress.getvalue().splitlines()]
    assert [event["state"] for event in events] == ["STARTED", "RETURNED"]
    assert all(not any(event[field] for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)
    _core_observer_controls()

    repo_output = CANDIDATE._ROOT / ".focused-group-c7-must-not-exist"
    assert not repo_output.exists()
    _must_reject(
        lambda: CANDIDATE.run_real(
            "absent", "absent", "absent", "absent",
            "absent", "absent", repo_output),
        "C7 output inside repository reached identity reopen")
    with tempfile.TemporaryDirectory() as parent:
        identity = Path(parent) / "identity"
        identity.mkdir()
        _must_reject(
            lambda: CANDIDATE._require_output(
                identity / "output", Path(parent) / "primary",
                Path(parent) / "c6", identity, {}),
            "C7 output inside identity archive survived")
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert CANDIDATE.main([]) == 0
    assert output.getvalue() == (
        "rank8 group independent C7: UNRUN (explicit --run-real required)\n")
    print(
        "category_l0_rank8_group_rep_independent_c7_candidate_test: PASS "
        "members=3 joint_replays=3 observer_fail_open=true "
        "default_unrun=true authority=false")


def _archive_controls(primary_archive, primary_manifest,
                      c6_archive, c6_manifest,
                      identity_archive, identity_manifest,
                      archive, manifest):
    result = CANDIDATE.reopen(
        primary_archive, primary_manifest, c6_archive, c6_manifest,
        identity_archive, identity_manifest, archive, manifest)
    assert result["member_count"] == 3
    assert result["category_families"] == [
        "Rep(D20)", "Rep(D26)", "Rep(Dic5)"]
    assert result["joint_replay_count"] == 3
    assert result["invariant_candidate_count"] == 2 * sum(
        result["based_ring_automorphism_orders"])
    assert result["public_durable_reopen_passed"] is True
    assert all(result[field] is False for field in CANDIDATE._FALSE_AUTHORITIES)


def _real_controls(primary_archive, primary_manifest,
                   c6_archive, c6_manifest,
                   identity_archive, identity_manifest):
    with tempfile.TemporaryDirectory() as parent:
        archive = Path(parent) / "archive"
        result = CANDIDATE.run_real(
            primary_archive, primary_manifest, c6_archive, c6_manifest,
            identity_archive, identity_manifest, archive)
        _archive_controls(
            primary_archive, primary_manifest, c6_archive, c6_manifest,
            identity_archive, identity_manifest,
            archive, result["manifest_id"])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--primary-archive")
    parser.add_argument("--primary-manifest")
    parser.add_argument("--c6-archive")
    parser.add_argument("--c6-manifest")
    parser.add_argument("--identity-archive")
    parser.add_argument("--identity-manifest")
    parser.add_argument("--archive")
    parser.add_argument("--manifest")
    args = parser.parse_args(argv)
    _cheap_controls()
    required = (
        args.primary_archive, args.primary_manifest,
        args.c6_archive, args.c6_manifest,
        args.identity_archive, args.identity_manifest)
    if args.run_real:
        if not all(required):
            parser.error("--run-real requires all input archives/manifests")
        _real_controls(*required)
    elif args.archive or args.manifest:
        if not all(required) or not args.archive or not args.manifest:
            parser.error("archive reopen requires all input and result paths")
        _archive_controls(*required, args.archive, args.manifest)
    else:
        print(
            "category_l0_rank8_group_rep_independent_c7_candidate_test: "
            "PASS cheap; real=UNRUN")


if __name__ == "__main__":
    main()
