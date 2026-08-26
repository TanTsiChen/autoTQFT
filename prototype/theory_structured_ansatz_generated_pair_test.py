#!/usr/bin/env python3
"""Focused generated-response to existing exactifier bridge controls."""

from __future__ import annotations

import copy
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile

import canonical_identity as CI
import literature_proposal_context as LITERATURE
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_candidate as CANDIDATE
import theory_structured_ansatz_exactification_observation as OBSERVATION
import theory_structured_ansatz_generated_pair as PAIR
import theory_structured_ansatz_proposal_method_experiment as EXPERIMENT
import theory_structured_ansatz_proposal_response as RESPONSE


_HERE = Path(__file__).resolve().parent


def _cyclic(order, key):
    labels = [str(value) for value in range(order)]
    return {
        "schema": RESPONSE.ANSATZ_SCHEMA,
        "ansatz_key": key,
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": order,
            "labels": labels,
            "unit_label": "0",
            "coefficients": [
                [left, right, str((int(left) + int(right)) % order), 1]
                for left in labels for right in labels
            ],
            "zero_coefficients_implicit": True,
        },
    }


def _response(arm, prefix):
    return RESPONSE.build(
        experiment_key=RESPONSE.EXPERIMENT_KEY,
        arm=arm,
        producer_ruleset=RESPONSE.PRODUCER_RULESET,
        proposals=[
            _cyclic(4, prefix + "-rank4"),
            _cyclic(5, prefix + "-rank5"),
        ])


def _response_raw(response):
    return (json.dumps(response, indent=1, sort_keys=True) + "\n").encode(
        "utf-8")


def _manifest(response, arm, *, model="matched-test-model", run=None,
              task=None, generation_update=None, usage="default"):
    if usage == "default":
        usage = (
            {"input_tokens": 700, "output_tokens": 300,
             "total_tokens": 1000}
            if arm == "context_free" else
            {"input_tokens": 900, "output_tokens": 300,
             "total_tokens": 1200})
    artifact_raw = _response_raw(response)
    generation = {
        "protocol": "bounded-agent-generation-observation@v1-candidate",
        "configured_wall_time_budget_seconds": 1800,
        "configured_max_output_tokens": 4096,
        "configured_tools": [],
        "configured_tool_count": 0,
        "feedback_round_count": 0,
        "reported_usage": usage,
        "reported_usage_complete": usage is not None,
        "actual_hidden_compute_equality_attested": False,
        "scientific_authority": False,
        "execution_authority": False,
        "permanent_proposer_role_authority": False,
    }
    if generation_update is not None:
        generation.update(generation_update)
    suffix = "control" if arm == "context_free" else "informed"
    document = {
        "schema": "agent-run@v1",
        "run": run or "RUN-" + suffix,
        "task": task or "TASK-" + suffix,
        "kind": "experimental-propose-structured-ansatz",
        "profile": "theory-proposer-experiment",
        "backend": "openai-compat",
        "model": model,
        "started": 1 if arm == "context_free" else 2,
        "seconds": 1.25 if arm == "context_free" else 1.5,
        "verdict": "ACCEPTED",
        "adjudicator": (
            "theory_structured_ansatz_proposal_response.validate"),
        "artifact": "proposals/theory/%s__%s.json" % (
            "TASK-" + suffix, arm),
        "prompt_sha256": ("a" if arm == "context_free" else "b") * 64,
        "output_sha256": ("c" if arm == "context_free" else "d") * 64,
        "artifact_sha256": hashlib.sha256(artifact_raw).hexdigest(),
        "generation": generation,
    }
    return (json.dumps(document, indent=1, sort_keys=True) + "\n").encode(
        "utf-8")


def _changed_manifest(raw, transform):
    document = json.loads(raw)
    transform(document)
    return (json.dumps(document, indent=1, sort_keys=True) + "\n").encode(
        "utf-8")


def _expect_materialize_rejected(root, context, control_raw, informed_raw,
                                 control_manifest, informed_manifest):
    try:
        PAIR.materialize(
            root, context, control_raw, informed_raw,
            control_manifest, informed_manifest)
    except PAIR.GeneratedStructuredAnsatzPairRejected:
        pass
    else:
        raise AssertionError("generated pair accepted changed run provenance")
    assert not any(root.iterdir())


def _candidate(root, relative):
    document = CI.loads_exact_json((root / relative).read_text())
    CANDIDATE.validate_envelope(document, root=str(root))
    return document


def _tree_bytes(root):
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*")) if path.is_file()
    }


def _exactify_all(package_root, package):
    exact_root = package_root.parent / "exactification"
    exact_root.mkdir()
    ranks = []
    for arm in ("context_free", "literature_informed"):
        for ordinal, relative in enumerate(
                package[arm]["candidate_files"], 1):
            candidate = _candidate(package_root, relative)
            payload = candidate["body"]["payload"]["file"]
            target = exact_root / payload
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(package_root / payload, target)
            successor, observation = OBSERVATION.exactify_with_observation(
                candidate, root=str(exact_root),
                output_file="%s-exact-%02d.json" % (arm, ordinal),
                observation_file="%s-observation-%02d.json" %
                    (arm, ordinal))
            ranks.append(observation["body"]["exactification"]["rank"])
            assert successor["body"]["payload"]["kind"] == (
                "partial_exact_constraints")
    return ranks


def main():
    context, _raw = LITERATURE.load_context(
        _HERE / "literature" / "initial_theory_proposal_context_v1.json")
    control = _response("context_free", "generated-control")
    informed = _response("literature_informed", "generated-informed")
    control_raw = _response_raw(control)
    informed_raw = _response_raw(informed)
    control_manifest = _manifest(control, "context_free")
    informed_manifest = _manifest(informed, "literature_informed")

    with tempfile.TemporaryDirectory() as temporary:
        parent = Path(temporary)
        root = parent / "package"
        root.mkdir()
        package = PAIR.materialize(
            root, context, control_raw, informed_raw,
            control_manifest, informed_manifest)
        assert PAIR.reopen_inputs(root, context) == package
        assert package["execution_started"] is False
        assert package["exactification_started"] is False
        assert package["solver_invoked"] is False
        assert package["verifier_invoked"] is False
        assert all(value is False for value in package["authorities"].values())
        assert package["context_free"]["attributions"] is None
        assert len(package["literature_informed"]["attributions"]) == 2
        assert package[
            "same_backend_model_and_configured_generation_envelope"] is True
        assert package["equal_provider_reported_token_usage_required"] is False
        assert package["equal_hidden_inference_compute_attested"] is False
        assert package["generation"]["context_free"][
            "reported_usage"]["total_tokens"] == 1000
        assert package["generation"]["literature_informed"][
            "reported_usage"]["total_tokens"] == 1200
        assert _exactify_all(root, package) == [4, 5, 4, 5]

        before_review = _tree_bytes(root)
        review = PAIR.observe_exactification_yield(root, context)
        assert _tree_bytes(root) == before_review
        assert review["protocol"] == PAIR.REVIEW_PROTOCOL
        assert review["candidate_count"] == 4
        assert review["exactified_count"] == 4
        assert review["rejected_count"] == 0
        assert [row["rank"] for row in review["members"]] == [4, 5, 4, 5]
        assert all(
            row["disposition"] == "EXACTIFIED_N_ONLY"
            for row in review["members"])
        assert [
            (
                row["structural_profile"]["fusion_coordinate_count"],
                row["structural_profile"]["gauge_character_rank"],
                row["structural_profile"]["pentagon_raw_row_count"],
                row["structural_profile"][
                    "pentagon_structurally_nonzero_rhs_term_count"],
            )
            for row in review["members"]
        ] == [
            (27, 6, 1024, 256),
            (64, 12, 3125, 625),
            (27, 6, 1024, 256),
            (64, 12, 3125, 625),
        ]
        assert all(
            row["structural_profile"]["solver_executed"] is False and
            row["structural_profile"]["verifier_executed"] is False
            for row in review["members"])
        assert review["execution_accounting"] == {
            "based_ring_exactifier_invocation_count": 4,
            "structural_profile_invocation_count": 4,
            "category_coordinate_solver_invocation_count": 0,
            "category_verifier_invocation_count": 0,
            "f_symbols_solved": False,
            "r_symbols_solved": False,
            "package_files_written": 0,
        }
        assert review["generation_manifest_consumed_by_exactifier"] is False
        assert all(value is False for value in review["authorities"].values())
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            assert PAIR.main([
                "review-exactification", "--root", str(root),
                "--context", str(
                    _HERE / "literature" /
                    "initial_theory_proposal_context_v1.json"),
            ]) == 0
        assert CI.loads_exact_json(captured.getvalue()) == review
        assert _tree_bytes(root) == before_review

        for arm in ("context_free", "literature_informed"):
            for relative in package[arm]["candidate_files"]:
                candidate = _candidate(root, relative)
                assert candidate["body"]["origin"] == {
                    "coordinate_lane": "category_coordinate",
                    "producer_kind": "untrusted_worker",
                    "producer_ruleset": RESPONSE.PRODUCER_RULESET,
                }

        payload = root / "context_free" / "payload-01.json"
        original = payload.read_bytes()
        payload.write_bytes(original + b"\n")
        try:
            PAIR.reopen_inputs(root, context)
        except PAIR.GeneratedStructuredAnsatzPairRejected:
            pass
        else:
            raise AssertionError("generated pair accepted changed payload bytes")
        payload.write_bytes(original)

        response_path = root / "context-free-response.json"
        original_response = response_path.read_bytes()
        response_path.write_bytes(original_response + b"\n")
        try:
            PAIR.reopen_inputs(root, context)
        except PAIR.GeneratedStructuredAnsatzPairRejected:
            pass
        else:
            raise AssertionError("generated pair accepted changed response bytes")
        response_path.write_bytes(original_response)

        manifest_path = root / "context-free-agent-run.json"
        original_manifest = manifest_path.read_bytes()
        manifest_path.write_bytes(original_manifest + b"\n")
        try:
            PAIR.reopen_inputs(root, context)
        except PAIR.GeneratedStructuredAnsatzPairRejected:
            pass
        else:
            raise AssertionError("generated pair accepted changed manifest bytes")
        manifest_path.write_bytes(original_manifest)

        extra = root / "unexpected.json"
        extra.write_text("{}")
        try:
            PAIR.reopen_inputs(root, context)
        except PAIR.GeneratedStructuredAnsatzPairRejected:
            pass
        else:
            raise AssertionError("generated pair accepted an extra root leaf")
        extra.unlink()

        swapped = parent / "swapped"
        swapped.mkdir()
        try:
            PAIR.materialize(
                swapped, context, informed_raw, control_raw,
                control_manifest, informed_manifest)
        except PAIR.GeneratedStructuredAnsatzPairRejected:
            pass
        else:
            raise AssertionError("generated pair accepted swapped arms")

        invalid_control = copy.deepcopy(control)
        invalid_control["proposals"][0]["fusion_tensor"][
            "coefficients"][0][2] = "1"
        RESPONSE.validate(
            invalid_control, experiment_key=RESPONSE.EXPERIMENT_KEY,
            arm="context_free",
            producer_ruleset=RESPONSE.PRODUCER_RULESET)
        invalid_root = parent / "invalid-package"
        invalid_root.mkdir()
        invalid_control_manifest = _manifest(
            invalid_control, "context_free")
        invalid_package = PAIR.materialize(
            invalid_root, context, _response_raw(invalid_control), informed_raw,
            invalid_control_manifest, informed_manifest)
        before_invalid_review = _tree_bytes(invalid_root)
        invalid_review = PAIR.observe_exactification_yield(
            invalid_root, context)
        assert _tree_bytes(invalid_root) == before_invalid_review
        assert invalid_review["exactified_count"] == 3
        assert invalid_review["rejected_count"] == 1
        assert invalid_review["members"][0]["disposition"] == (
            "REJECTED_BY_BASED_RING_EXACTIFIER")
        assert invalid_review["members"][0][
            "exactification_observation_id"] is None
        assert invalid_review["members"][0]["structural_profile"] is None
        assert invalid_review["execution_accounting"][
            "structural_profile_invocation_count"] == 3
        invalid_candidate = _candidate(
            invalid_root,
            invalid_package["context_free"]["candidate_files"][0])
        invalid_exact = parent / "invalid-exactification"
        (invalid_exact / "context_free").mkdir(parents=True)
        invalid_payload = invalid_candidate["body"]["payload"]["file"]
        shutil.copyfile(
            invalid_root / invalid_payload,
            invalid_exact / invalid_payload)
        try:
            OBSERVATION.exactify_with_observation(
                invalid_candidate, root=str(invalid_exact),
                output_file="invalid-exact.json",
                observation_file="invalid-observation.json")
        except EXACTIFIER.BasedRingAnsatzExactifierRejected:
            pass
        else:
            raise AssertionError(
                "schema-valid invalid proposal crossed exactification")

        original_run = EXPERIMENT.run_arm
        original_reopen = EXPERIMENT.reopen_arm
        original_validate = EXPERIMENT.validate_evaluation
        original_compare = EXPERIMENT.compare_evaluations
        calls = []

        def fake_evaluation(arm, positive):
            return {
                "schema": EXPERIMENT.EVALUATION_SCHEMA,
                "body": {
                    "arm": arm,
                    "summary": {
                        "verified_positive_candidate_count": positive,
                    },
                },
            }

        def fake_run(plan, candidate_files, **keywords):
            calls.append((
                "run", plan["body"]["arm"], list(candidate_files), keywords))
            if keywords["review_after_fresh_candidates"] is not None:
                return {"review_boundary_reached": True}
            return fake_evaluation(plan["body"]["arm"], len(candidate_files))

        def fake_reopen(plan, candidate_files, **keywords):
            calls.append((
                "reopen", plan["body"]["arm"], list(candidate_files),
                keywords))
            return fake_evaluation(plan["body"]["arm"], len(candidate_files))

        def fake_validate(document):
            return document

        def fake_compare(left, right, **keywords):
            calls.append(("compare", left, right, keywords))
            return {"comparison": [left["body"]["arm"], right["body"]["arm"]]}

        try:
            EXPERIMENT.run_arm = fake_run
            EXPERIMENT.reopen_arm = fake_reopen
            EXPERIMENT.validate_evaluation = fake_validate
            EXPERIMENT.compare_evaluations = fake_compare

            run_observation = PAIR.run_exactified_arm(
                root, context, "literature_informed", parent / "run-output",
                review_after_fresh_candidates=1)
            assert run_observation["experimental_axes"] == {
                **PAIR._EXPERIMENTAL_AXES,
                "proposal_knowledge_condition": "literature_informed",
            }
            assert run_observation["proposed_candidate_count"] == 2
            assert run_observation["exactified_candidate_count"] == 2
            assert run_observation["based_ring_rejected_candidate_count"] == 0
            assert run_observation["terminal_method_observation"] is False
            assert run_observation["outcome_state"] == (
                "WHOLE_CANDIDATE_REVIEW_BOUNDARY")
            assert calls[-1][0:3] == (
                "run", "literature_informed",
                ["literature_informed/candidate-01.json",
                 "literature_informed/candidate-02.json"])
            assert len(calls[-1][3]["attributions"]) == 2

            mixed_observation = PAIR.run_exactified_arm(
                invalid_root, context, "context_free",
                parent / "mixed-output")
            assert mixed_observation["proposed_candidate_count"] == 2
            assert mixed_observation["exactified_candidate_count"] == 1
            assert mixed_observation[
                "based_ring_rejected_candidate_count"] == 1
            assert mixed_observation["selected_original_ordinals"] == [2]
            assert mixed_observation["verified_positive_candidate_count"] == 1
            assert calls[-1][0:3] == (
                "run", "context_free",
                ["context_free/candidate-02.json"])
            assert calls[-1][3]["attributions"] is None

            invalid_informed = copy.deepcopy(informed)
            invalid_informed["proposals"][0]["fusion_tensor"][
                "coefficients"][0][2] = "1"
            invalid_informed_root = parent / "invalid-informed-package"
            invalid_informed_root.mkdir()
            informed_package = PAIR.materialize(
                invalid_informed_root, context, control_raw,
                _response_raw(invalid_informed), control_manifest,
                _manifest(invalid_informed, "literature_informed"))
            informed_observation = PAIR.run_exactified_arm(
                invalid_informed_root, context, "literature_informed",
                parent / "mixed-informed-output")
            assert informed_observation["selected_original_ordinals"] == [2]
            assert calls[-1][0:3] == (
                "run", "literature_informed",
                ["literature_informed/candidate-02.json"])
            assert calls[-1][3]["attributions"] == [
                informed_package["literature_informed"]["attributions"][1]]

            comparison = PAIR.compare_exactified_arms(
                root, context, parent / "left-output",
                parent / "right-output")
            assert comparison["proposed_candidate_count_per_arm"] == 2
            assert comparison["experimental_axes"] == {
                "proposal_method": "tool_free_model_generated",
                "coordinate_lane": "category_coordinate",
                "proposal_representation": "structured_based_ring_ansatz",
                "varied_factor": "proposal_knowledge_condition",
                "deterministic_symmetry_control_present": False,
                "symmetry_constructor_parameter_proposal_present": False,
                "project_wide_llm_share_determined": False,
            }
            assert comparison["outcome_comparison"] == {
                "comparison": ["context_free", "literature_informed"]}
            assert comparison[
                "same_backend_model_and_configured_generation_envelope"] is True
            assert comparison[
                "equal_provider_reported_token_usage_required"] is False
            assert comparison[
                "equal_hidden_inference_compute_attested"] is False
            assert calls[-1][0] == "compare"
            assert calls[-1][3]["context"] == context

            cli_stream = io.StringIO()
            with contextlib.redirect_stdout(cli_stream):
                assert PAIR.main([
                    "run-arm", "--root", str(root),
                    "--context", str(
                        _HERE / "literature" /
                        "initial_theory_proposal_context_v1.json"),
                    "--arm", "context_free",
                    "--output-directory", str(parent / "cli-output"),
                    "--review-after-fresh-candidates", "1",
                ]) == 0
            cli_observation = CI.loads_exact_json(cli_stream.getvalue())
            assert cli_observation["arm"] == "context_free"
            assert cli_observation["terminal_method_observation"] is False
        finally:
            EXPERIMENT.run_arm = original_run
            EXPERIMENT.reopen_arm = original_reopen
            EXPERIMENT.validate_evaluation = original_validate
            EXPERIMENT.compare_evaluations = original_compare

        zero_control = copy.deepcopy(control)
        for proposal in zero_control["proposals"]:
            proposal["fusion_tensor"]["coefficients"][0][2] = "1"
        zero_root = parent / "zero-package"
        zero_root.mkdir()
        PAIR.materialize(
            zero_root, context, _response_raw(zero_control), informed_raw,
            _manifest(zero_control, "context_free"), informed_manifest)
        zero_output = parent / "zero-output"
        zero_observation = PAIR.run_exactified_arm(
            zero_root, context, "context_free", zero_output)
        assert zero_observation["exactified_candidate_count"] == 0
        assert zero_observation["based_ring_rejected_candidate_count"] == 2
        assert zero_observation["outcome_route_entered"] is False
        assert zero_observation["terminal_method_observation"] is True
        assert zero_observation["verified_positive_candidate_count"] is None
        assert not zero_output.exists()
        broken_output = parent / "zero-broken-output"
        broken_output.symlink_to(parent / "absent-output-target")
        try:
            PAIR.run_exactified_arm(
                zero_root, context, "context_free", broken_output)
        except PAIR.GeneratedStructuredAnsatzPairRejected:
            pass
        else:
            raise AssertionError("zero-exactified arm accepted a broken symlink")
        broken_output.unlink()

        EXPERIMENT.reopen_arm = fake_reopen
        EXPERIMENT.validate_evaluation = fake_validate
        EXPERIMENT.compare_evaluations = fake_compare
        try:
            zero_comparison = PAIR.compare_exactified_arms(
                zero_root, context, parent / "absent-zero-left",
                parent / "zero-right")
            assert zero_comparison["context_free"][
                "outcome_route_entered"] is False
            assert zero_comparison["literature_informed"][
                "outcome_route_entered"] is True
            assert zero_comparison["outcome_comparison"] is None
        finally:
            EXPERIMENT.reopen_arm = original_reopen
            EXPERIMENT.validate_evaluation = original_validate
            EXPERIMENT.compare_evaluations = original_compare

        mismatched_model = parent / "mismatched-model"
        mismatched_model.mkdir()
        _expect_materialize_rejected(
            mismatched_model, context, control_raw, informed_raw,
            control_manifest,
            _manifest(
                informed, "literature_informed", model="different-model"))

        reencoded_response = parent / "reencoded-response"
        reencoded_response.mkdir()
        _expect_materialize_rejected(
            reencoded_response, context, CI.canonical_bytes(control),
            informed_raw, control_manifest, informed_manifest)

        changed_config = parent / "changed-config"
        changed_config.mkdir()
        _expect_materialize_rejected(
            changed_config, context, control_raw, informed_raw,
            control_manifest,
            _manifest(
                informed, "literature_informed",
                generation_update={"configured_max_output_tokens": 2048}))

        changed_artifact = parent / "changed-artifact"
        changed_artifact.mkdir()
        _expect_materialize_rejected(
            changed_artifact, context, control_raw, informed_raw,
            _changed_manifest(
                control_manifest,
                lambda document: document.__setitem__(
                    "artifact_sha256", "0" * 64)),
            informed_manifest)

        reused_run = parent / "reused-run"
        reused_run.mkdir()
        _expect_materialize_rejected(
            reused_run, context, control_raw, informed_raw, control_manifest,
            _manifest(
                informed, "literature_informed", run="RUN-control"))

        bad_usage = parent / "bad-usage"
        bad_usage.mkdir()
        _expect_materialize_rejected(
            bad_usage, context, control_raw, informed_raw, control_manifest,
            _manifest(
                informed, "literature_informed",
                usage={"input_tokens": 900, "output_tokens": 300,
                       "total_tokens": 1199}))

    print(
        "theory_structured_ansatz_generated_pair_test=PASS "
        "responses=2 candidates=4 exactified=4 invalid_rejected=1 "
        "review=4+3/1+0/2 profiles=8 selected_outcomes=2+1+1+0 cli=2 "
        "zero_compare=1 symlink=1 "
        "package_writes=0 matched_runs=2 "
        "provenance_faults=7 execution=UNRUN authority=false")


if __name__ == "__main__":
    main()
