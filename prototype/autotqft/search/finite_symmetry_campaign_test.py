#!/usr/bin/env python3
"""Focused family-neutral denominator, continuation, and SP2 controls."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import os
from pathlib import Path
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
from autotqft.evidence import reference as REFERENCE
from . import finite_symmetry_campaign as CAMPAIGN


_IDENTITY_DOMAIN = "autotqft.test.pointed-quadratic-v4.r@v1"
_CONTROL_FAMILY = "pointed-quadratic-v4"


def _rejects(action, label):
    try:
        action()
    except CAMPAIGN.FiniteSymmetryTerminalCampaignRejected:
        return
    raise AssertionError("finite-symmetry campaign accepted " + label)


def _digest(label, ordinal):
    return hashlib.sha256(
        (label + ":%04d" % ordinal).encode("ascii")).hexdigest()


def _identity(ordinal):
    # Eight deliberately repeated test keys exercise exact byte partitioning.
    return CI.mint_identity(
        _IDENTITY_DOMAIN, "SP", {
            "schema": "spine-canonical-key@v3",
            "level": "R",
            "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
            "synthetic_class_index": (ordinal - 1) // 4,
        })


def _parameter_key(input_root, family_key):
    raw = (input_root / CAMPAIGN._PARAMETER_FILE).read_bytes()
    parameter = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(parameter) == raw
    family = CAMPAIGN._family(family_key)
    family["constructor"].validate_parameter(parameter)
    return family["parameter_key"](parameter)


def _marker(input_root, ordinal, family_key):
    return {
        "schema": "synthetic-finite-symmetry-member@v1-test-only",
        "member_ordinal": ordinal,
        "parameter_key": _parameter_key(input_root, family_key),
        "bridge_id": (
            "solver-proposal-sha256-" + _digest("bridge", ordinal)),
        "outcome_id": (
            CAMPAIGN.BRIDGE.ID_PREFIX + _digest("outcome", ordinal)),
        "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY",
        "identity": _identity(ordinal),
    }


def _fake_operations(family_key=_CONTROL_FAMILY):
    state = {
        "snapshot": {
            "commit_sha": "1" * 40,
            "tree_sha": "2" * 40,
            "worktree_state": "clean",
        },
        "run_ordinals": [],
        "accept_ordinals": [],
        "reopen_ordinals": [],
    }

    def snapshot(_repo):
        return copy.deepcopy(state["snapshot"])

    def member_run(input_root, member, _repo, _environment):
        ordinal = int(Path(input_root).name.removeprefix("point-"))
        state["run_ordinals"].append(ordinal)
        document = _marker(Path(input_root), ordinal, family_key)
        member = Path(member)
        member.mkdir()
        (member / "SYNTHETIC_MEMBER.json").write_bytes(
            CI.canonical_bytes(document))
        return {
            "proposal_artifact_id": document["bridge_id"],
            "result_id": document["outcome_id"],
        }

    def member_evidence(input_root, plan_row, member):
        ordinal = plan_row["member_ordinal"]
        marker_path = Path(member) / "SYNTHETIC_MEMBER.json"
        raw = marker_path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        expected = _marker(Path(input_root), ordinal, family_key)
        if (CI.canonical_bytes(document) != raw or document != expected or
                document["parameter_key"] != plan_row["parameter_key"]):
            raise CAMPAIGN.FiniteSymmetryTerminalCampaignRejected(
                "synthetic completed member changed")
        bridge_raw = CI.canonical_bytes({
            "schema": CAMPAIGN.BRIDGE.COMPLETION.BRAIDED_PRESENTATION_PROFILE,
            "proposal_id": document["bridge_id"],
            "body": {"synthetic_test_only": True},
        })
        outcome_raw = CI.canonical_bytes({
            "schema": CAMPAIGN.BRIDGE.SCHEMA,
            "result_id": document["outcome_id"],
            "body": {"synthetic_test_only": True},
        })
        return {
            "parameter": copy.deepcopy(plan_row["parameter"]),
            "source_candidate": copy.deepcopy(plan_row["source_candidate"]),
            "bridge": REFERENCE.build(
                document["bridge_id"],
                CAMPAIGN.BRIDGE.COMPLETION.BRAIDED_PRESENTATION_PROFILE,
                bridge_raw),
            "outcome": REFERENCE.build(
                document["outcome_id"],
                CAMPAIGN.BRIDGE.SCHEMA, outcome_raw),
            "disposition": document["disposition"],
            "identity": copy.deepcopy(document["identity"]),
        }

    def member_accept(input_root, plan_row, member, _repo, returned):
        ordinal = plan_row["member_ordinal"]
        state["accept_ordinals"].append(ordinal)
        evidence = member_evidence(input_root, plan_row, member)
        assert returned == {
            "proposal_artifact_id": evidence["bridge"]["artifact_id"],
            "result_id": evidence["outcome"]["artifact_id"],
        }
        return evidence

    def member_open(input_root, plan_row, member, _repo):
        state["reopen_ordinals"].append(plan_row["member_ordinal"])
        return member_evidence(input_root, plan_row, member)

    return {
        "snapshot": snapshot,
        "member_run": member_run,
        "member_accept": member_accept,
        "member_open": member_open,
        "mkdtemp": tempfile.mkdtemp,
        "replace": os.replace,
        "rmtree": shutil.rmtree,
    }, state


def _execute(output, repo, operations, review_after=None,
             family_key=_CONTROL_FAMILY):
    return CAMPAIGN._execute(
        family_key, output, repo, dict(os.environ), operations,
        review_after_fresh_members=review_after,
        _test_token=CAMPAIGN._TEST_TOKEN)


def _read(path):
    raw = path.read_bytes()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def main():
    for family_key in sorted(CAMPAIGN._FAMILIES):
        family = CAMPAIGN._family(family_key)
        parameter = family["constructor"].all_parameters()[0]
        spec = family["constructor"].construct(parameter)["body"]["spec"]
        assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
            family["coordinate_counts"])

    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert CAMPAIGN.main([]) == 0
    assert stream.getvalue() == (
        "finite-symmetry terminal campaign: UNRUN "
        "(explicit --run-real required)\n")

    captured_bridge_call = {}
    original_bridge_run = CAMPAIGN.BRIDGE.run_real

    def capture_bridge_run(source_candidate_file, **kwargs):
        captured_bridge_call["source_candidate_file"] = source_candidate_file
        captured_bridge_call.update(kwargs)
        return {"captured": True}

    CAMPAIGN.BRIDGE.run_real = capture_bridge_run
    try:
        assert CAMPAIGN._production_member_run(
            Path("synthetic-input-root"), Path("synthetic-member-root"),
            "synthetic-repository-root", {"AUTOTQFT_TEST": "relative-source"}) == {
                "captured": True}
    finally:
        CAMPAIGN.BRIDGE.run_real = original_bridge_run
    assert captured_bridge_call == {
        "source_candidate_file": CAMPAIGN._CANDIDATE_FILE,
        "source_root": "synthetic-input-root",
        "output_directory": "synthetic-member-root",
        "repo": "synthetic-repository-root",
        "environment": {"AUTOTQFT_TEST": "relative-source"},
    }

    repo = os.fspath(Path(__file__).resolve().parents[3])
    with tempfile.TemporaryDirectory(
            prefix="autotqft-finite-symmetry-terminal-test-") as root:
        parent = Path(root)
        output = parent / "campaign"
        operations, state = _fake_operations()

        first_progress = io.StringIO()
        with contextlib.redirect_stderr(first_progress):
            first = _execute(output, repo, operations, review_after=5)
        assert first["campaign_complete"] is False
        assert first["completed_member_count"] == 5
        assert first["next_member_ordinal"] == 6
        assert first["completed_member_reused_count"] == 0
        assert first["completed_member_fresh_count"] == 5
        assert first["review_boundary_reached"] is True
        assert first["campaign_terminal"] is False
        assert first["complete_published"] is False
        assert state["run_ordinals"] == list(range(1, 6))
        assert state["accept_ordinals"] == list(range(1, 6))
        assert state["reopen_ordinals"] == []
        assert len(first_progress.getvalue().splitlines()) == 11
        assert '"phase":"CAMPAIGN_REVIEW_BOUNDARY"' in (
            first_progress.getvalue())
        assert not (output / CAMPAIGN._COMPLETE_FILE).exists()

        prefix_runs = list(state["run_ordinals"])
        _rejects(
            lambda: _execute(
                output, repo, operations, family_key="braided-ty-v4"),
            "a different family as continuation input")
        assert state["run_ordinals"] == prefix_runs

        hidden = (
            output / CAMPAIGN._MEMBERS /
            (CAMPAIGN._BRIDGE_STAGING_PREFIX + "interrupted"))
        hidden.mkdir()
        (hidden / "partial").write_bytes(b"untrusted partial bytes\n")

        resumed_progress = io.StringIO()
        with contextlib.redirect_stderr(resumed_progress):
            resumed = _execute(output, repo, operations)
        assert resumed["terminal_identity_member_count"] == 32
        assert resumed["equivalence_class_count"] == 8
        assert resumed["duplicate_presentation_count"] == 24
        assert resumed["selected_stratum_sp2_partition_established"] is True
        assert resumed["campaign_complete"] is True
        assert resumed["campaign_terminal"] is True
        assert resumed["complete_published"] is True
        assert resumed["completed_member_reused_count"] == 5
        assert resumed["completed_member_fresh_count"] == 27
        assert resumed["terminal_campaign_is_resume_input"] is False
        assert state["run_ordinals"] == list(range(1, 33))
        assert state["accept_ordinals"] == list(range(1, 33))
        assert state["reopen_ordinals"] == (
            list(range(1, 6)) + list(range(1, 33)))
        assert all(resumed[name] is False
                   for name in CAMPAIGN._FALSE_AUTHORITIES)
        assert any("reused=true" in line
                   for line in resumed_progress.getvalue().splitlines())
        assert any("reused=false" in line
                   for line in resumed_progress.getvalue().splitlines())
        assert all(
            "elapsed_seconds=" in line
            for line in resumed_progress.getvalue().splitlines()
            if '"phase":"RETAINED_MEMBER"' in line and
            '"state":"RETURNED"' in line)
        assert all(
            "expected_nfr_coordinates=16/27/9" in line
            for line in resumed_progress.getvalue().splitlines()
            if '"phase":"RETAINED_MEMBER"' in line and
            '"state":"STARTED"' in line)

        orphans = tuple((output / CAMPAIGN._ORPHANS).iterdir())
        assert len(orphans) == 1
        assert (orphans[0] / "partial").read_bytes() == (
            b"untrusted partial bytes\n")
        assert not tuple((output / CAMPAIGN._MEMBERS).glob(
            CAMPAIGN._BRIDGE_STAGING_PREFIX + "*"))

        complete_document = _read(output / CAMPAIGN._COMPLETE_FILE)
        assert complete_document["body"]["equivalence_class_count"] == 8
        assert complete_document["body"]["duplicate_presentation_count"] == 24
        assert [row["member_count"]
                for row in complete_document["body"][
                    "identity_classes"]] == [4] * 8
        assert [ordinal
                for row in complete_document["body"]["identity_classes"]
                for ordinal in row["member_ordinals"]] == list(range(1, 33))

        reopened = CAMPAIGN._reopen_core(output, repo, operations)
        stable_keys = set(reopened) - {
            "completed_member_reused_count", "completed_member_fresh_count"}
        assert {key: resumed[key] for key in stable_keys} == {
            key: reopened[key] for key in stable_keys}
        assert reopened["completed_member_reused_count"] == 0
        assert reopened["completed_member_fresh_count"] == 0
        _rejects(lambda: _execute(output, repo, operations),
                 "a terminal campaign as continuation input")

        marker = (
            output / CAMPAIGN._MEMBERS / "point-0001" /
            "SYNTHETIC_MEMBER.json")
        marker_raw = marker.read_bytes()
        marker.write_bytes(marker_raw + b" ")
        _rejects(lambda: CAMPAIGN._reopen_core(output, repo, operations),
                 "changed completed-member bytes")
        marker.write_bytes(marker_raw)

        parameter = output / CAMPAIGN._INPUTS / "point-0001" / "PARAMETER.json"
        parameter_raw = parameter.read_bytes()
        parameter.write_bytes(parameter_raw + b" ")
        _rejects(lambda: CAMPAIGN._reopen_core(output, repo, operations),
                 "changed input bytes")
        parameter.write_bytes(parameter_raw)

        state["snapshot"]["commit_sha"] = "3" * 40
        _rejects(lambda: CAMPAIGN._reopen_core(output, repo, operations),
                 "a changed code snapshot")
        state["snapshot"]["commit_sha"] = "1" * 40

        extra = output / CAMPAIGN._MEMBERS / "point-9999"
        extra.mkdir()
        _rejects(lambda: CAMPAIGN._reopen_core(output, repo, operations),
                 "an extra member")
        extra.rmdir()

        complete = output / CAMPAIGN._COMPLETE_FILE
        complete_raw = complete.read_bytes()
        complete.unlink()
        with contextlib.redirect_stderr(io.StringIO()):
            finalized = _execute(output, repo, operations)
        assert finalized["completed_member_reused_count"] == 32
        assert finalized["completed_member_fresh_count"] == 0
        assert complete.read_bytes() == complete_raw

        plan = output / CAMPAIGN._PLAN_FILE
        plan_raw = plan.read_bytes()
        linked = parent / "linked-plan.json"
        linked.write_bytes(plan_raw)
        plan.unlink()
        os.link(linked, plan)
        _rejects(lambda: CAMPAIGN._reopen_core(output, repo, operations),
                 "a hard-linked plan")
        plan.unlink()
        plan.write_bytes(plan_raw)

        invalid_count = copy.deepcopy(complete_document)
        invalid_count["body"]["member_count"] = True
        try:
            CAMPAIGN._schema_validator().validate(invalid_count)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError(
                "finite-symmetry schema accepted bool-as-integer")

        invalid_review = parent / "invalid-review"
        _rejects(lambda: _execute(
            invalid_review, repo, operations, review_after=True),
            "a bool review boundary")
        assert not invalid_review.exists()

        forged_terminal = parent / "forged-terminal"
        forged_operations, forged_state = _fake_operations()
        with contextlib.redirect_stderr(io.StringIO()):
            forged_prefix = _execute(
                forged_terminal, repo, forged_operations, review_after=1)
        assert forged_prefix["completed_member_count"] == 1
        os.symlink("missing-complete-target",
                   forged_terminal / CAMPAIGN._COMPLETE_FILE)
        forged_runs = list(forged_state["run_ordinals"])
        _rejects(lambda: _execute(
            forged_terminal, repo, forged_operations),
            "a forged terminal marker")
        assert forged_state["run_ordinals"] == forged_runs

        inside_repo = Path(repo) / ".autotqft-v4-terminal-test-forbidden"
        assert not inside_repo.exists()
        _rejects(lambda: _execute(inside_repo, repo, operations),
                 "an output root inside the repository")
        assert not inside_repo.exists()

        ty_output = parent / "braided-ty-campaign"
        ty_operations, ty_state = _fake_operations("braided-ty-v4")
        ty_prefix_progress = io.StringIO()
        with contextlib.redirect_stderr(ty_prefix_progress):
            ty_prefix = _execute(
                ty_output, repo, ty_operations, review_after=3,
                family_key="braided-ty-v4")
        assert ty_prefix["completed_member_count"] == 3
        assert ty_prefix["next_member_ordinal"] == 4
        assert ty_state["run_ordinals"] == [1, 2, 3]
        assert all(
            "expected_nfr_coordinates=28/106/19" in line
            for line in ty_prefix_progress.getvalue().splitlines()
            if '"phase":"RETAINED_MEMBER"' in line and
            '"state":"STARTED"' in line)
        with contextlib.redirect_stderr(io.StringIO()):
            ty = _execute(
                ty_output, repo, ty_operations,
                family_key="braided-ty-v4")
        assert ty["family_key"] == "braided-ty-v4"
        assert ty["member_count"] == 64
        assert ty["terminal_identity_member_count"] == 64
        assert ty["equivalence_class_count"] == 16
        assert ty["completed_member_reused_count"] == 3
        assert ty["completed_member_fresh_count"] == 61
        ty_plan = _read(ty_output / CAMPAIGN._PLAN_FILE)
        assert [
            row["parameter_key"] for row in ty_plan["body"]["members"]
        ] == ["ty-%04d" % ordinal for ordinal in range(1, 65)]
        assert ty_plan["body"]["coordinate_counts"] == {
            "n": 28, "f": 106, "r": 19}
        assert CAMPAIGN._reopen_core(
            ty_output, repo, ty_operations)["complete_id"] == ty[
                "complete_id"]

    print(
        "autotqft.search.finite_symmetry_campaign_test: PASS "
        "families=2 members=32+64 classes=8+16 "
        "prefix_reused=5 hidden_partial_reused=false root_last=true "
        "fresh_immediate_reopen=false terminal_resume=false authority=false")


if __name__ == "__main__":
    main()
