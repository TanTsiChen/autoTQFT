#!/usr/bin/env python3
"""Focused Python ownership controls for the frozen Z14 trial inputs."""

import copy
from dataclasses import replace
import hashlib
from pathlib import Path
import tempfile

import canonical_identity as CI
from autotqft.search import cyclic_near_group_z14_trial as TRIAL


def _must_reject(action):
    try:
        action()
    except (TRIAL.Z14TrialRejected, TRIAL.Z14TrialUnavailable):
        return
    raise AssertionError("Z14 trial owner accepted invalid input")


def _write(path, document):
    path.write_bytes(CI.canonical_bytes(document))


def main():
    binding = TRIAL.reopen_selected_z14_trial()
    plan = binding.plan
    proposal = binding.proposal
    assert plan == TRIAL.build_z14_trial_plan(binding.target)
    assert proposal == TRIAL.build_z14_mechanical_proposal(
        binding.target, plan)
    assert plan["plan_id"] == TRIAL.SELECTED_PLAN_ID
    assert proposal["proposal_id"] == TRIAL.SELECTED_PROPOSAL_ID
    assert len(binding.plan_raw) == TRIAL.SELECTED_PLAN_BYTE_COUNT
    assert hashlib.sha256(binding.plan_raw).hexdigest() == (
        TRIAL.SELECTED_PLAN_SHA256)
    assert len(binding.proposal_raw) == TRIAL.SELECTED_PROPOSAL_BYTE_COUNT
    assert hashlib.sha256(binding.proposal_raw).hexdigest() == (
        TRIAL.SELECTED_PROPOSAL_SHA256)
    assert plan["body"]["arms"] == ["mechanical_control"]
    assert plan["body"]["total_seed_slots_per_arm"] == 144
    assert proposal["body"]["proposal_slot_count"] == 144
    assert len(proposal["body"]["branch_seed_sets"]) == 36
    assert all(len(row["seeds"]) == 4
               for row in proposal["body"]["branch_seed_sets"])
    assert plan["body"]["common_route"][
        "coarse_maximum_residual_evaluations"] == 4500
    assert plan["body"]["common_route"]["fine_precision_bits"] == 2048
    assert plan["body"]["trial_execution"] == {
        "maximum_concurrent_seed_slots": 1,
        "fresh_invocation_maximum_new_slots": 1,
        "resume_invocation_maximum_new_slots": 4,
        "slot_progress_minimum_interval_seconds": 300,
    }
    assert all(value is False
               for value in plan["body"]["authorities"].values())
    assert all(value is False
               for value in proposal["body"]["authorities"].values())
    assert all(value is False for value in proposal["body"][
        "payload_absence"].values())
    assert all(getattr(binding, field) is False for field in (
        "scientific_authority", "execution_authority", "resume_authority",
        "standalone_authority", "category_validity_authority",
        "category_existence_authority", "category_identity_authority",
        "negative_authority", "equivalence_authority",
        "external_comparison_authority", "novelty_authority",
        "proposal_method_advantage_authority",
        "permanent_proposer_share_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority"))

    changed_target_document = copy.deepcopy(binding.target.document)
    changed_target_document["body"]["target_key"] = "changed"
    changed_target = replace(
        binding.target, document=changed_target_document)
    _must_reject(lambda: TRIAL.build_z14_trial_plan(changed_target))

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        target_path = root / "target.json"
        plan_path = root / "plan.json"
        proposal_path = root / "proposal.json"
        target_path.write_bytes(binding.target.raw)
        plan_path.write_bytes(binding.plan_raw)
        proposal_path.write_bytes(binding.proposal_raw)
        reopened = TRIAL.reopen_selected_z14_trial(
            target_path=target_path,
            plan_path=plan_path,
            proposal_path=proposal_path)
        assert reopened.plan_raw == binding.plan_raw
        assert reopened.proposal_raw == binding.proposal_raw

        changed_budget = copy.deepcopy(plan)
        changed_budget["body"]["common_route"][
            "coarse_maximum_residual_evaluations"] = 4499
        changed_budget["plan_id"] = TRIAL._content_id(
            TRIAL.PLAN_ID_PREFIX, TRIAL.PLAN_DOMAIN, changed_budget["body"])
        _must_reject(lambda: TRIAL.build_z14_mechanical_proposal(
            binding.target, changed_budget))
        changed_plan_path = root / "changed-plan.json"
        _write(changed_plan_path, changed_budget)
        _must_reject(lambda: TRIAL.reopen_selected_z14_trial(
            target_path=target_path,
            plan_path=changed_plan_path,
            proposal_path=proposal_path))

        changed_seed = copy.deepcopy(proposal)
        changed_seed["body"]["branch_seed_sets"][0]["seeds"][0][
            "phase_turns"][0] = [1, 15]
        changed_seed["proposal_id"] = TRIAL._content_id(
            TRIAL.PROPOSAL_ID_PREFIX,
            TRIAL.PROPOSAL_DOMAIN,
            changed_seed["body"])
        changed_proposal_path = root / "changed-proposal.json"
        _write(changed_proposal_path, changed_seed)
        _must_reject(lambda: TRIAL.reopen_selected_z14_trial(
            target_path=target_path,
            plan_path=plan_path,
            proposal_path=changed_proposal_path))

        newline_plan = root / "newline-plan.json"
        newline_plan.write_bytes(binding.plan_raw + b"\n")
        _must_reject(lambda: TRIAL.reopen_selected_z14_trial(
            target_path=target_path,
            plan_path=newline_plan,
            proposal_path=proposal_path))

        linked_plan = root / "linked-plan.json"
        linked_plan.symlink_to(plan_path)
        _must_reject(lambda: TRIAL.reopen_selected_z14_trial(
            target_path=target_path,
            plan_path=linked_plan,
            proposal_path=proposal_path))

    print(
        "cyclic_near_group_z14_trial_test: Python target/plan/proposal "
        "rederivation, exact bytes, 36x4 denominator, budgets, schemas, "
        "authority firewalls, mutation, canonical-byte, and direct-file "
        "controls pass; backend_executed=false")


if __name__ == "__main__":
    main()
