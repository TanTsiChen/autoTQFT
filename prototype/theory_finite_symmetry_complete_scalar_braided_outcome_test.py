#!/usr/bin/env python3
"""Focused atomicity, provenance, and single-owner controls for the bridge."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import canonical_identity as CI
import discovery_candidate_context as CONTEXT
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_braided_tambara_yamagami_v4 as BRAIDED_TY
import symmetry_pointed_bicharacter as POINTED
import symmetry_pointed_quadratic_form_v4 as POINTED_QUADRATIC
import theory_candidate as CANDIDATE
import theory_finite_symmetry_complete_scalar_braided_outcome as BRIDGE


def _rejects(action, label):
    try:
        action()
    except BRIDGE.FiniteSymmetryCompleteScalarOutcomeRejected:
        return
    raise AssertionError("finite-symmetry bridge accepted " + label)


def _write_source(root, stem, parameter, constructor,
                  producer_kind, producer_ruleset, *, lane="symmetry_coordinate"):
    payload = stem + "-parameter.json"
    candidate_file = stem + "-candidate.json"
    (root / payload).write_bytes(CI.canonical_bytes(parameter))
    candidate = CANDIDATE.build_envelope(
        os.fspath(root), payload, "structured_ansatz", "application/json",
        constructor.PARAMETER_SCHEMA, lane, producer_kind, producer_ruleset,
        "scalar@v1", "braided_fusion_category", ["object_existence"])
    (root / candidate_file).write_bytes(CI.canonical_bytes(candidate))
    return candidate_file, candidate


def _snapshot(repo):
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    tree = subprocess.check_output(
        ["git", "rev-parse", "HEAD^{tree}"], cwd=repo, text=True).strip()
    return {
        "commit_sha": commit,
        "tree_sha": tree,
        "worktree_state": "clean",
    }


def _fake_operations(events, *, interrupt=False):
    def outcome_summary(campaign_path, root):
        context = CONTEXT.load(campaign_path, root=root, repo=BRIDGE.OUTCOME.POSITIVE.REPO)
        digest = hashlib.sha256(context["payload_raw"]).hexdigest()
        campaign_digest = hashlib.sha256(context["campaign_raw"]).hexdigest()
        return {
            "outcome_id": (
                "complete-scalar-braided-candidate-outcome-sha256-" +
                campaign_digest),
            "campaign_id": context["campaign"]["campaign_id"],
            "candidate_record_id": context["candidate"]["candidate_record_id"],
            "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY",
            "braided_category_identity_id": "SP2-sha256-" + digest,
            "public_durable_reopen_passed": True,
            **dict(BRIDGE.OUTCOME._FALSE_AUTHORITIES),
        }

    def outcome_run(campaign_path, *, root, output_directory,
                    repo, environment):
        del environment
        assert repo == BRIDGE.OUTCOME.POSITIVE.REPO
        events.append("outcome-run")
        if interrupt:
            raise RuntimeError("synthetic bridge interruption")
        summary = outcome_summary(campaign_path, root)
        output = Path(output_directory)
        output.mkdir()
        document = {
            "schema": BRIDGE.OUTCOME.SCHEMA,
            "outcome_id": summary["outcome_id"],
            "body": {"synthetic_test_only": True},
        }
        (output / BRIDGE.OUTCOME._OUTCOME_FILE).write_bytes(
            CI.canonical_bytes(document))
        return copy.deepcopy(summary)

    def outcome_reopen(campaign_path, *, root, output_directory, repo):
        assert repo == BRIDGE.OUTCOME.POSITIVE.REPO
        events.append("outcome-reopen")
        output = Path(output_directory)
        document = CI.loads_exact_json(
            (output / BRIDGE.OUTCOME._OUTCOME_FILE).read_text(
                encoding="utf-8"))
        summary = outcome_summary(campaign_path, root)
        assert document["outcome_id"] == summary["outcome_id"]
        return copy.deepcopy(summary)

    return {
        "code_snapshot": _snapshot,
        "outcome_run": outcome_run,
        "outcome_reopen": outcome_reopen,
        "mkdtemp": tempfile.mkdtemp,
        "replace": os.replace,
        "rmtree": shutil.rmtree,
    }


def _run(candidate_file, source_root, output, operations):
    return BRIDGE._execute(
        candidate_file, os.fspath(source_root), os.fspath(output),
        BRIDGE.OUTCOME.POSITIVE.REPO, dict(os.environ), operations,
        _test_token=BRIDGE._TEST_TOKEN)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert BRIDGE.main([]) == 0
    assert stream.getvalue() == (
        "finite-symmetry complete scalar braided outcome: UNRUN "
        "(explicit --run-real required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-finite-symmetry-outcome-test-") as temporary:
        parent = Path(temporary)
        source = parent / "source"
        source.mkdir()
        pointed = POINTED.all_parameters()[0]
        control_file, control_candidate = _write_source(
            source, "control", pointed, POINTED,
            "deterministic_enumerator", "pointed-test-control@v1")
        guided_file, guided_candidate = _write_source(
            source, "guided", pointed, POINTED,
            "main_agent", "pointed-test-guided@v1")

        events = []
        operations = _fake_operations(events)
        original_verify = PROPOSAL.verify_one_proposal

        def forbidden_verify(*_arguments, **_keywords):
            raise AssertionError("bridge invoked a verifier before outcome owner")

        PROPOSAL.verify_one_proposal = forbidden_verify
        try:
            control_output = parent / "control-output"
            guided_output = parent / "guided-output"
            control = _run(
                control_file, source, control_output, operations)
            guided = _run(
                guided_file, source, guided_output, operations)
        finally:
            PROPOSAL.verify_one_proposal = original_verify

        assert events.count("outcome-run") == 2
        assert events.count("outcome-reopen") == 2
        assert control["complete_exact_nfr_materialized"] is True
        assert guided["complete_exact_nfr_materialized"] is True
        assert control["braided_category_identity_id"] == guided[
            "braided_category_identity_id"]
        assert control["proposal_artifact_id"] == guided[
            "proposal_artifact_id"]
        assert control["claimed_candidate_record_id"] != guided[
            "claimed_candidate_record_id"]
        assert control["source_candidate_record_id"] == control_candidate[
            "candidate_record_id"]
        assert guided["source_candidate_record_id"] == guided_candidate[
            "candidate_record_id"]
        assert control["proposal_method_origin"]["producer_kind"] == (
            "deterministic_enumerator")
        assert guided["proposal_method_origin"]["producer_kind"] == (
            "main_agent")
        assert (control_output / BRIDGE._SPEC_FILE).read_bytes() == (
            guided_output / BRIDGE._SPEC_FILE).read_bytes()
        assert all(control[field] is False for field in BRIDGE._FALSE_AUTHORITIES)

        runs_before_reopen = events.count("outcome-run")
        reopens_before_reopen = events.count("outcome-reopen")
        assert BRIDGE._reopen_core(
            control_output, BRIDGE.OUTCOME.POSITIVE.REPO,
            operations) == control
        assert events.count("outcome-run") == runs_before_reopen
        assert events.count("outcome-reopen") == reopens_before_reopen + 1

        extra = control_output / "EXTRA"
        extra.write_text("not part of the bridge", encoding="utf-8")
        reopens_before_rejection = events.count("outcome-reopen")
        _rejects(lambda: BRIDGE._reopen_core(
            control_output, BRIDGE.OUTCOME.POSITIVE.REPO, operations),
            "an extra root leaf")
        assert events.count("outcome-reopen") == reopens_before_rejection
        extra.unlink()

        spec_path = control_output / BRIDGE._SPEC_FILE
        spec_raw = spec_path.read_bytes()
        spec_path.write_bytes(spec_raw + b"\n")
        reopens_before_rejection = events.count("outcome-reopen")
        _rejects(lambda: BRIDGE._reopen_core(
            control_output, BRIDGE.OUTCOME.POSITIVE.REPO, operations),
            "changed complete N/F/R bytes")
        assert events.count("outcome-reopen") == reopens_before_rejection
        spec_path.write_bytes(spec_raw)

        _rejects(lambda: _run(
            control_file, source, control_output, operations),
            "a completed bridge as a resume input")

        interrupted_output = parent / "interrupted-output"
        interrupted_operations = _fake_operations([], interrupt=True)
        _rejects(lambda: _run(
            control_file, source, interrupted_output,
            interrupted_operations), "an interrupted outcome")
        assert not interrupted_output.exists()
        assert not tuple(parent.glob(
            ".autotqft-finite-symmetry-outcome-*"))

        wrong_file, _wrong_candidate = _write_source(
            source, "wrong-lane", pointed, POINTED,
            "main_agent", "pointed-test-wrong@v1",
            lane="category_coordinate")
        wrong_output = parent / "wrong-output"
        _rejects(lambda: _run(
            wrong_file, source, wrong_output, operations),
            "a category-coordinate parameter")
        assert not wrong_output.exists()

        ty_parameter = BRAIDED_TY.all_parameters()[0]
        ty_file, _ty_candidate = _write_source(
            source, "ty", ty_parameter, BRAIDED_TY,
            "main_agent", "braided-ty-test@v1")
        ty_output = parent / "ty-output"
        ty = _run(ty_file, source, ty_output, operations)
        assert ty["complete_exact_nfr_materialized"] is True
        ty_spec = CI.loads_exact_json(
            (ty_output / BRIDGE._SPEC_FILE).read_text(encoding="utf-8"))
        assert (len(ty_spec["N"]), len(ty_spec["F"]), len(ty_spec["R"])) == (
            28, 106, 19)

        quadratic_parameter = POINTED_QUADRATIC.build_parameter([1, 3], 1)
        quadratic_file, _quadratic_candidate = _write_source(
            source, "quadratic", quadratic_parameter, POINTED_QUADRATIC,
            "deterministic_enumerator", "pointed-quadratic-test@v1")
        quadratic_output = parent / "quadratic-output"
        quadratic = _run(
            quadratic_file, source, quadratic_output, operations)
        assert quadratic["complete_exact_nfr_materialized"] is True
        quadratic_spec = CI.loads_exact_json(
            (quadratic_output / BRIDGE._SPEC_FILE).read_text(
                encoding="utf-8"))
        assert (
            len(quadratic_spec["N"]),
            len(quadratic_spec["F"]),
            len(quadratic_spec["R"]),
        ) == (16, 27, 9)
        assert quadratic_spec["F"]["e1|e1|e1|e1|0|0"] == {
            "rat": [-1, 1]}

    print(
        "theory_finite_symmetry_complete_scalar_braided_outcome_test: PASS "
        "families=3 method_neutral_spec=true verifier_owner=shared "
        "interrupted=0-complete resume=false authority=false")


if __name__ == "__main__":
    main()
