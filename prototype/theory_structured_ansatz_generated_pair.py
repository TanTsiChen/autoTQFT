#!/usr/bin/env python3
"""Materialize one generated response pair for the existing exact route.

The two source responses remain untrusted proposal provenance.  This module
only freezes their four ansatz rows as ordinary ``theory-candidate@v1``
inputs, builds the already existing proposal-method plans and informed-arm
attributions, and deeply reopens the resulting finite package.  It does not
exactify an ansatz, solve F/R coordinates, invoke a verifier, define resume,
or publish a scientific result.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import stat
import tempfile

import canonical_identity as CI
import causal_discovery_scalar_fusion_structural_profile as PROFILE
import literature_proposal_context as LITERATURE
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_candidate as CANDIDATE
import theory_structured_ansatz_exactification_observation as OBSERVATION
import theory_structured_ansatz_proposal_method_experiment as EXPERIMENT
import theory_structured_ansatz_proposal_response as RESPONSE


AUTHORITY = "generated_response_pair_materialized_as_untrusted_inputs_no_verdict"
REVIEW_PROTOCOL = (
    "generated-structured-ansatz-exactification-review@v1-candidate")
ARM_PROTOCOL = "generated-structured-ansatz-arm-observation@v1-candidate"
COMPARISON_PROTOCOL = (
    "generated-structured-ansatz-pair-comparison@v1-candidate")
PRODUCER_KIND = "untrusted_worker"
MAX_TOTAL_PAYLOAD_BYTES = 100000
_ARMS = ("context_free", "literature_informed")
_EXPERIMENTAL_AXES = {
    "proposal_method": "tool_free_model_generated",
    "coordinate_lane": "category_coordinate",
    "proposal_representation": "structured_based_ring_ansatz",
    "varied_factor": "proposal_knowledge_condition",
    "deterministic_symmetry_control_present": False,
    "symmetry_constructor_parameter_proposal_present": False,
    "project_wide_llm_share_determined": False,
}
_ROOT_FILES = frozenset({
    "context-free-response.json",
    "literature-informed-response.json",
    "context-free-agent-run.json",
    "literature-informed-agent-run.json",
    "context-free-plan.json",
    "literature-informed-plan.json",
})
_ARM_FILES = {
    "context_free": frozenset({
        "payload-01.json", "payload-02.json",
        "candidate-01.json", "candidate-02.json",
    }),
    "literature_informed": frozenset({
        "payload-01.json", "payload-02.json",
        "candidate-01.json", "candidate-02.json",
        "attribution-01.json", "attribution-02.json",
    }),
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_proposer_role_authority": False,
}


class GeneratedStructuredAnsatzPairRejected(ValueError):
    """The response pair or its materialized finite package changed."""


def _reject(message):
    raise GeneratedStructuredAnsatzPairRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("generated-pair write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except OSError as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair input could not be materialized") from exc
    return raw


def _write_raw_new(path, raw):
    if not isinstance(raw, bytes) or not raw:
        _reject("generated-pair raw input is absent")
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject("generated-pair raw write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except OSError as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair raw input could not be materialized") from exc


def _fsync_directory(path):
    descriptor = os.open(
        os.fspath(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _read_document(root, relative):
    try:
        path = Path(CANDIDATE._payload_path(os.fspath(root), relative))
        metadata = path.lstat()
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
            _reject("generated-pair leaf is not one regular file")
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(document) != raw:
            _reject("generated-pair leaf is not canonical exact JSON")
        return document, raw
    except GeneratedStructuredAnsatzPairRejected:
        raise
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair leaf could not be reopened") from exc


def _read_raw_leaf(root, relative, label):
    try:
        path = Path(CANDIDATE._payload_path(os.fspath(root), relative))
        metadata = path.lstat()
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
            _reject(label + " changed type")
        return path.read_bytes()
    except GeneratedStructuredAnsatzPairRejected:
        raise
    except (OSError, TypeError, ValueError) as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            label + " could not be reopened") from exc


def _validate_response(document, arm):
    try:
        return RESPONSE.validate(
            document,
            experiment_key=RESPONSE.EXPERIMENT_KEY,
            arm=arm,
            producer_ruleset=RESPONSE.PRODUCER_RULESET)
    except (KeyError, TypeError, ValueError) as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair response changed") from exc


def _manifest_artifact_bytes(response):
    return (json.dumps(response, indent=1, sort_keys=True) + "\n").encode(
        "utf-8")


def _validate_response_raw(raw, arm):
    if not isinstance(raw, bytes) or not raw:
        _reject("generated-pair response artifact is absent")
    try:
        document = CANDIDATE._load_json_bytes(
            raw, "generated-pair response artifact", allow_float=False)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair response artifact is invalid JSON") from exc
    validated = _validate_response(document, arm)
    if raw != _manifest_artifact_bytes(validated):
        _reject("generated-pair response artifact bytes changed")
    return validated


def _validate_usage(generation):
    usage = generation["reported_usage"]
    if usage is None:
        if generation["reported_usage_complete"] is not False:
            _reject("generated-pair provider usage completeness changed")
        return
    if (
            generation["reported_usage_complete"] is not True or
            not isinstance(usage, dict) or
            set(usage) != {"input_tokens", "output_tokens", "total_tokens"} or
            any(type(usage[name]) is not int or usage[name] < 0
                for name in usage) or
            usage["total_tokens"] !=
                usage["input_tokens"] + usage["output_tokens"]):
        _reject("generated-pair provider usage changed")


def _validate_manifest(raw, response, arm):
    if not isinstance(raw, bytes) or not raw:
        _reject("generated-pair agent manifest is absent")
    try:
        manifest = CANDIDATE._load_json_bytes(
            raw, "generated-pair agent manifest", allow_float=True)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair agent manifest is invalid JSON") from exc
    if not isinstance(manifest, dict):
        _reject("generated-pair agent manifest is not an object")
    required = {
        "schema", "run", "task", "kind", "profile", "backend", "model",
        "started", "seconds", "verdict", "adjudicator", "artifact",
        "prompt_sha256", "output_sha256", "artifact_sha256", "generation",
    }
    generation = manifest.get("generation")
    canonical_manifest = (
        json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode("utf-8")
    if (
            raw != canonical_manifest or set(manifest) != required or
            manifest["schema"] != "agent-run@v1" or
            manifest["kind"] != "experimental-propose-structured-ansatz" or
            manifest["profile"] != "theory-proposer-experiment" or
            manifest["backend"] != "openai-compat" or
            manifest["verdict"] != "ACCEPTED" or
            manifest["adjudicator"] !=
                "theory_structured_ansatz_proposal_response.validate" or
            type(manifest["model"]) is not str or not manifest["model"] or
            type(manifest["run"]) is not str or not manifest["run"] or
            type(manifest["task"]) is not str or not manifest["task"] or
            type(manifest["artifact"]) is not str or not manifest["artifact"] or
            os.path.isabs(manifest["artifact"]) or
            "\\" in manifest["artifact"] or
            any(part in ("", ".", "..")
                for part in manifest["artifact"].split("/")) or
            not manifest["artifact"].startswith("proposals/theory/") or
            not manifest["artifact"].endswith(".json") or
            type(manifest["started"]) is not int or manifest["started"] < 0 or
            type(manifest["seconds"]) not in {int, float} or
            not math.isfinite(manifest["seconds"]) or manifest["seconds"] < 0 or
            any(type(manifest[name]) is not str or
                len(manifest[name]) != 64 or
                any(character not in "0123456789abcdef"
                    for character in manifest[name])
                for name in (
                    "prompt_sha256", "output_sha256", "artifact_sha256")) or
            manifest["artifact_sha256"] !=
                _sha256(_manifest_artifact_bytes(response)) or
            not isinstance(generation, dict) or
            set(generation) != {
                "protocol", "configured_wall_time_budget_seconds",
                "configured_max_output_tokens", "configured_tools",
                "configured_tool_count", "feedback_round_count",
                "reported_usage", "reported_usage_complete",
                "actual_hidden_compute_equality_attested",
                "scientific_authority", "execution_authority",
                "permanent_proposer_role_authority",
            } or
            generation["protocol"] !=
                "bounded-agent-generation-observation@v1-candidate" or
            generation["configured_wall_time_budget_seconds"] != 1800 or
            generation["configured_max_output_tokens"] != 4096 or
            generation["configured_tools"] != [] or
            generation["configured_tool_count"] != 0 or
            generation["feedback_round_count"] != 0 or
            generation["actual_hidden_compute_equality_attested"] is not False or
            generation["scientific_authority"] is not False or
            generation["execution_authority"] is not False or
            generation["permanent_proposer_role_authority"] is not False):
        _reject("generated-pair agent manifest boundary changed")
    _validate_usage(generation)
    if response["arm"] != arm:
        _reject("generated-pair manifest response arm changed")
    return manifest


def _matched_generation(control, informed):
    if (
            control["model"] != informed["model"] or
            control["backend"] != informed["backend"] or
            control["run"] == informed["run"] or
            control["task"] == informed["task"]):
        _reject("generated-pair runs are not one matched distinct pair")
    omitted = {"reported_usage", "reported_usage_complete"}
    left = {
        key: value for key, value in control["generation"].items()
        if key not in omitted}
    right = {
        key: value for key, value in informed["generation"].items()
        if key not in omitted}
    if left != right:
        _reject("generated-pair configured generation envelopes differ")


def _plans(context):
    return EXPERIMENT.build_paired_plans(
        RESPONSE.EXPERIMENT_KEY,
        producer_kind=PRODUCER_KIND,
        producer_ruleset=RESPONSE.PRODUCER_RULESET,
        blocking_claims=["object_existence"],
        max_proposals=RESPONSE.PROPOSAL_COUNT,
        max_total_payload_bytes=MAX_TOTAL_PAYLOAD_BYTES,
        context=context)


def _candidate(root, arm, ordinal, ansatz):
    payload_relative = "%s/payload-%02d.json" % (arm, ordinal)
    candidate_relative = "%s/candidate-%02d.json" % (arm, ordinal)
    _write_new(root / payload_relative, ansatz)
    candidate = CANDIDATE.build_envelope(
        os.fspath(root), payload_relative,
        "structured_ansatz", "application/json", RESPONSE.ANSATZ_SCHEMA,
        "category_coordinate", PRODUCER_KIND, RESPONSE.PRODUCER_RULESET,
        "scalar@v1", "braided_fusion_category", ["object_existence"])
    _write_new(root / candidate_relative, candidate)
    return candidate_relative, candidate


def _expected_candidate(root, arm, ordinal, ansatz):
    payload_relative = "%s/payload-%02d.json" % (arm, ordinal)
    candidate_relative = "%s/candidate-%02d.json" % (arm, ordinal)
    observed_payload, _raw = _read_document(root, payload_relative)
    if observed_payload != ansatz:
        _reject("generated-pair ansatz payload changed")
    expected = CANDIDATE.build_envelope(
        os.fspath(root), payload_relative,
        "structured_ansatz", "application/json", RESPONSE.ANSATZ_SCHEMA,
        "category_coordinate", PRODUCER_KIND, RESPONSE.PRODUCER_RULESET,
        "scalar@v1", "braided_fusion_category", ["object_existence"])
    observed, _raw = _read_document(root, candidate_relative)
    if observed != expected:
        _reject("generated-pair candidate envelope changed")
    return candidate_relative, observed


def _require_topology(root):
    if root.is_symlink() or not root.is_dir():
        _reject("generated-pair root is absent, external, or a symlink")
    try:
        root_entries = {path.name: path for path in root.iterdir()}
    except OSError as exc:
        raise GeneratedStructuredAnsatzPairRejected(
            "generated-pair root could not be inventoried") from exc
    if set(root_entries) != _ROOT_FILES | set(_ARMS):
        _reject("generated-pair root topology changed")
    for name in _ROOT_FILES:
        path = root_entries[name]
        metadata = path.lstat()
        if (
                path.is_symlink() or
                not stat.S_ISREG(metadata.st_mode) or
                metadata.st_nlink != 1):
            _reject("generated-pair root leaf changed type")
    for arm in _ARMS:
        directory = root_entries[arm]
        if directory.is_symlink() or not directory.is_dir():
            _reject("generated-pair arm directory changed type")
        entries = {path.name: path for path in directory.iterdir()}
        if set(entries) != _ARM_FILES[arm]:
            _reject("generated-pair arm topology changed")
        for path in entries.values():
            metadata = path.lstat()
            if (
                    path.is_symlink() or
                    not stat.S_ISREG(metadata.st_mode) or
                    metadata.st_nlink != 1):
                _reject("generated-pair arm leaf changed type")


def _response_reference(relative, document, raw):
    return {
        "file": relative,
        "schema": document["schema"],
        "arm": document["arm"],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _package(root, context, responses, response_raw, manifests, manifest_raw,
             plans,
             candidate_files, attributions, attribution_files):
    control_plan, control_batch = EXPERIMENT._prepare_batch(
        plans["context_free"], candidate_files["context_free"],
        os.fspath(root), None, None)
    informed_plan, informed_batch = EXPERIMENT._prepare_batch(
        plans["literature_informed"],
        candidate_files["literature_informed"], os.fspath(root),
        context, attributions)
    return {
        "authority": AUTHORITY,
        "root": os.fspath(root),
        "responses": {
            arm: _response_reference(
                ("context-free-response.json" if arm == "context_free" else
                 "literature-informed-response.json"),
                responses[arm], response_raw[arm])
            for arm in _ARMS
        },
        "generation": {
            arm: {
                "file": (
                    "context-free-agent-run.json"
                    if arm == "context_free" else
                    "literature-informed-agent-run.json"),
                "run": manifests[arm]["run"],
                "task": manifests[arm]["task"],
                "backend": manifests[arm]["backend"],
                "model": manifests[arm]["model"],
                "prompt_sha256": manifests[arm]["prompt_sha256"],
                "output_sha256": manifests[arm]["output_sha256"],
                "manifest_byte_count": len(manifest_raw[arm]),
                "manifest_sha256": _sha256(manifest_raw[arm]),
                "reported_usage": manifests[arm]["generation"][
                    "reported_usage"],
            }
            for arm in _ARMS
        },
        "same_backend_model_and_configured_generation_envelope": True,
        "equal_provider_reported_token_usage_required": False,
        "equal_hidden_inference_compute_attested": False,
        "experimental_axes": dict(_EXPERIMENTAL_AXES),
        "context_free": {
            "plan": control_plan,
            "plan_file": "context-free-plan.json",
            "candidate_files": candidate_files["context_free"],
            "candidate_batch_id": control_batch["batch_id"],
            "attributions": None,
        },
        "literature_informed": {
            "plan": informed_plan,
            "plan_file": "literature-informed-plan.json",
            "candidate_files": candidate_files["literature_informed"],
            "candidate_batch_id": informed_batch["batch_id"],
            "attributions": attributions,
            "attribution_files": attribution_files,
        },
        "execution_started": False,
        "exactification_started": False,
        "solver_invoked": False,
        "verifier_invoked": False,
        "generation_provenance_consumed_by_science_route": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def reopen_inputs(root_directory, context):
    """Deep-validate and rebuild one generated finite input package."""
    root = Path(root_directory).absolute()
    LITERATURE.validate_context(context)
    _require_topology(root)
    responses = {}
    response_raw = {}
    for arm, relative in (
            ("context_free", "context-free-response.json"),
            ("literature_informed", "literature-informed-response.json")):
        raw = _read_raw_leaf(root, relative, "generated-pair response")
        responses[arm] = _validate_response_raw(raw, arm)
        response_raw[arm] = raw
    manifests = {}
    manifest_raw = {}
    for arm, relative in (
            ("context_free", "context-free-agent-run.json"),
            ("literature_informed", "literature-informed-agent-run.json")):
        raw = _read_raw_leaf(
            root, relative, "generated-pair agent manifest")
        manifests[arm] = _validate_manifest(raw, responses[arm], arm)
        manifest_raw[arm] = raw
    _matched_generation(
        manifests["context_free"], manifests["literature_informed"])

    control_plan, informed_plan = _plans(context)
    plans = {
        "context_free": control_plan,
        "literature_informed": informed_plan,
    }
    for arm, relative in (
            ("context_free", "context-free-plan.json"),
            ("literature_informed", "literature-informed-plan.json")):
        observed, _raw = _read_document(root, relative)
        if observed != plans[arm]:
            _reject("generated-pair plan changed")

    candidate_files = {arm: [] for arm in _ARMS}
    attributions = []
    attribution_files = []
    for arm in _ARMS:
        for ordinal, ansatz in enumerate(responses[arm]["proposals"], 1):
            relative, candidate = _expected_candidate(
                root, arm, ordinal, ansatz)
            candidate_files[arm].append(relative)
            if arm == "literature_informed":
                attribution_relative = (
                    "literature_informed/attribution-%02d.json" % ordinal)
                attribution, _raw = _read_document(
                    root, attribution_relative)
                expected = LITERATURE.build_attribution(
                    context, candidate, root=os.fspath(root))
                if attribution != expected:
                    _reject("generated-pair literature attribution changed")
                attributions.append(attribution)
                attribution_files.append(attribution_relative)
    return _package(
        root, context, responses, response_raw, manifests, manifest_raw, plans,
        candidate_files, attributions, attribution_files)


def materialize(root_directory, context,
                control_response_raw, informed_response_raw,
                control_manifest_raw, informed_manifest_raw):
    """Freeze two exact accepted response artifacts as untrusted inputs."""
    root = Path(root_directory).absolute()
    LITERATURE.validate_context(context)
    responses = {
        "context_free": _validate_response_raw(
            control_response_raw, "context_free"),
        "literature_informed": _validate_response_raw(
            informed_response_raw, "literature_informed"),
    }
    manifests = {
        "context_free": _validate_manifest(
            control_manifest_raw, responses["context_free"], "context_free"),
        "literature_informed": _validate_manifest(
            informed_manifest_raw, responses["literature_informed"],
            "literature_informed"),
    }
    _matched_generation(
        manifests["context_free"], manifests["literature_informed"])
    if (
            root.is_symlink() or not root.is_dir() or
            any(root.iterdir())):
        _reject("generated-pair root must be one empty real directory")
    for arm in _ARMS:
        (root / arm).mkdir()
    _fsync_directory(root)

    control_plan, informed_plan = _plans(context)
    _write_raw_new(
        root / "context-free-response.json", control_response_raw)
    _write_raw_new(
        root / "literature-informed-response.json",
        informed_response_raw)
    _write_raw_new(root / "context-free-agent-run.json", control_manifest_raw)
    _write_raw_new(
        root / "literature-informed-agent-run.json", informed_manifest_raw)
    _write_new(root / "context-free-plan.json", control_plan)
    _write_new(root / "literature-informed-plan.json", informed_plan)
    for arm in _ARMS:
        for ordinal, ansatz in enumerate(responses[arm]["proposals"], 1):
            _relative, candidate = _candidate(
                root, arm, ordinal, ansatz)
            if arm == "literature_informed":
                attribution = LITERATURE.build_attribution(
                    context, candidate, root=os.fspath(root))
                _write_new(
                    root / arm / ("attribution-%02d.json" % ordinal),
                    attribution)
    for arm in _ARMS:
        _fsync_directory(root / arm)
    _fsync_directory(root)
    return reopen_inputs(root, context)


def observe_exactification_yield(root_directory, context):
    """Run four cheap exactifier probes without mutating or extending the input.

    This diagnostic is intentionally ephemeral.  It may decide whether a row
    should be submitted to the existing expensive outcome route, but neither a
    successful row nor a rejection is reusable scientific evidence.
    """
    package = reopen_inputs(root_directory, context)
    root = Path(root_directory).absolute()
    rows = []
    exactified = 0
    rejected = 0
    with tempfile.TemporaryDirectory(
            prefix="autotqft-generated-pair-exactification-") as temporary:
        review_root = Path(temporary)
        for arm in _ARMS:
            (review_root / arm).mkdir()
            for ordinal, relative in enumerate(
                    package[arm]["candidate_files"], 1):
                source, _raw = _read_document(root, relative)
                source_payload = source["body"]["payload"]["file"]
                target_payload = review_root / source_payload
                target_payload.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(root / source_payload, target_payload)
                base = "%s/%02d" % (arm, ordinal)
                try:
                    successor, observation = (
                        OBSERVATION.exactify_with_observation(
                            source, root=os.fspath(review_root),
                            output_file=base + "-exact-spec.json",
                            observation_file=base + "-observation.json"))
                except (
                        EXACTIFIER.BasedRingAnsatzExactifierRejected,
                        OBSERVATION.StructuredAnsatzObservationRejected):
                    rejected += 1
                    rows.append({
                        "arm": arm,
                        "candidate_ordinal": ordinal,
                        "source_candidate_record_id":
                            source["candidate_record_id"],
                        "disposition": "REJECTED_BY_BASED_RING_EXACTIFIER",
                        "exactified_candidate_record_id": None,
                        "exactification_observation_id": None,
                        "rank": None,
                        "nonzero_n_row_count": None,
                        "structural_profile": None,
                    })
                    continue
                exactified += 1
                exactification = observation["body"]["exactification"]
                exact_spec, _raw = _read_document(
                    review_root, successor["body"]["payload"]["file"])
                rows.append({
                    "arm": arm,
                    "candidate_ordinal": ordinal,
                    "source_candidate_record_id": source["candidate_record_id"],
                    "disposition": "EXACTIFIED_N_ONLY",
                    "exactified_candidate_record_id":
                        successor["candidate_record_id"],
                    "exactification_observation_id":
                        observation["observation_id"],
                    "rank": exactification["rank"],
                    "nonzero_n_row_count":
                        exactification["nonzero_n_row_count"],
                    "structural_profile": PROFILE.profile_spec(exact_spec),
                })
    return {
        "protocol": REVIEW_PROTOCOL,
        "authority": AUTHORITY,
        "experiment_key": RESPONSE.EXPERIMENT_KEY,
        "candidate_count": RESPONSE.PROPOSAL_COUNT * len(_ARMS),
        "exactified_count": exactified,
        "rejected_count": rejected,
        "members": rows,
        "execution_accounting": {
            "based_ring_exactifier_invocation_count": len(rows),
            "structural_profile_invocation_count": exactified,
            "category_coordinate_solver_invocation_count": 0,
            "category_verifier_invocation_count": 0,
            "f_symbols_solved": False,
            "r_symbols_solved": False,
            "package_files_written": 0,
        },
        "diagnostic_only_not_reusable_as_scientific_evidence": True,
        "generation_manifest_consumed_by_exactifier": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def _selected_arm_arguments(package, review, arm, context):
    if arm not in _ARMS:
        _reject("generated-pair execution arm changed")
    rows = [row for row in review["members"] if row["arm"] == arm]
    if (
            len(rows) != RESPONSE.PROPOSAL_COUNT or
            [row["candidate_ordinal"] for row in rows] !=
                list(range(1, RESPONSE.PROPOSAL_COUNT + 1))):
        _reject("generated-pair exactification review denominator changed")
    selected_ordinals = [
        row["candidate_ordinal"] for row in rows
        if row["disposition"] == "EXACTIFIED_N_ONLY"]
    selected = package[arm]
    candidate_files = [
        selected["candidate_files"][ordinal - 1]
        for ordinal in selected_ordinals]
    attributions = None
    if arm == "literature_informed":
        attributions = [
            selected["attributions"][ordinal - 1]
            for ordinal in selected_ordinals]
    return {
        "plan": selected["plan"],
        "candidate_files": candidate_files,
        "root": package["root"],
        "context": context if arm == "literature_informed" else None,
        "attributions": attributions,
    }, rows, selected_ordinals


def _arm_observation(package, review, arm, rows, selected_ordinals, outcome):
    exactified = len(selected_ordinals)
    rejected = RESPONSE.PROPOSAL_COUNT - exactified
    if outcome is None:
        terminal = True
        outcome_state = "NOT_ENTERED_NO_EXACTIFIED_CANDIDATES"
        positive = None
    elif outcome.get("schema") == EXPERIMENT.EVALUATION_SCHEMA:
        outcome = EXPERIMENT.validate_evaluation(outcome)
        terminal = True
        outcome_state = "TERMINAL_EVALUATION"
        positive = outcome["body"]["summary"][
            "verified_positive_candidate_count"]
    elif outcome.get("review_boundary_reached") is True:
        terminal = False
        outcome_state = "WHOLE_CANDIDATE_REVIEW_BOUNDARY"
        positive = None
    else:
        _reject("generated-pair outcome observation changed")
    return {
        "protocol": ARM_PROTOCOL,
        "authority": AUTHORITY,
        "experiment_key": RESPONSE.EXPERIMENT_KEY,
        "arm": arm,
        "experimental_axes": {
            **dict(_EXPERIMENTAL_AXES),
            "proposal_knowledge_condition": arm,
        },
        "response": package["responses"][arm],
        "generation": package["generation"][arm],
        "proposed_candidate_count": RESPONSE.PROPOSAL_COUNT,
        "schema_valid_candidate_count": RESPONSE.PROPOSAL_COUNT,
        "exactified_candidate_count": exactified,
        "based_ring_rejected_candidate_count": rejected,
        "selected_original_ordinals": selected_ordinals,
        "selected_source_candidate_record_ids": [
            row["source_candidate_record_id"] for row in rows
            if row["candidate_ordinal"] in selected_ordinals],
        "pre_fr_review": {
            "protocol": review["protocol"],
            "members": rows,
            "diagnostic_only_not_reusable_as_scientific_evidence": True,
        },
        "outcome_route_entered": outcome is not None,
        "outcome_state": outcome_state,
        "terminal_method_observation": terminal,
        "verified_positive_candidate_count": positive,
        "outcome_evaluation_or_review": outcome,
        "rejected_candidates_count_in_proposal_method_denominator": True,
        "rejected_candidates_count_in_outcome_denominator": False,
        "no_exactified_candidate_is_not_nonexistence": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def run_exactified_arm(root_directory, context, arm, output_directory, *,
                       review_after_fresh_candidates=None):
    """Run only exactified rows through the existing outcome/resume owner."""
    package = reopen_inputs(root_directory, context)
    review = observe_exactification_yield(root_directory, context)
    arguments, rows, selected_ordinals = _selected_arm_arguments(
        package, review, arm, context)
    if selected_ordinals:
        outcome = EXPERIMENT.run_arm(
            **arguments,
            output_directory=os.fspath(Path(output_directory).absolute()),
            review_after_fresh_candidates=review_after_fresh_candidates)
    else:
        output = Path(output_directory).absolute()
        if os.path.lexists(os.fspath(output)):
            _reject("zero-exactified arm output path already exists")
        outcome = None
    return _arm_observation(
        package, review, arm, rows, selected_ordinals, outcome)


def reopen_exactified_arm(root_directory, context, arm, output_directory):
    """Rebuild one terminal generated-arm observation without new F/R work."""
    package = reopen_inputs(root_directory, context)
    review = observe_exactification_yield(root_directory, context)
    arguments, rows, selected_ordinals = _selected_arm_arguments(
        package, review, arm, context)
    if selected_ordinals:
        outcome = EXPERIMENT.reopen_arm(
            **arguments,
            output_directory=os.fspath(Path(output_directory).absolute()))
    else:
        output = Path(output_directory).absolute()
        if os.path.lexists(os.fspath(output)):
            _reject("zero-exactified arm acquired an output path")
        outcome = None
    return _arm_observation(
        package, review, arm, rows, selected_ordinals, outcome)


def compare_exactified_arms(root_directory, context,
                            control_output_directory,
                            informed_output_directory):
    """Compare terminal method observations while retaining rejected rows."""
    control = reopen_exactified_arm(
        root_directory, context, "context_free", control_output_directory)
    informed = reopen_exactified_arm(
        root_directory, context, "literature_informed",
        informed_output_directory)
    if (
            control["terminal_method_observation"] is not True or
            informed["terminal_method_observation"] is not True):
        _reject("generated-pair comparison requires two terminal arms")
    left = control["outcome_evaluation_or_review"]
    right = informed["outcome_evaluation_or_review"]
    package = reopen_inputs(root_directory, context)
    outcome_comparison = None
    if left is not None and right is not None:
        outcome_comparison = EXPERIMENT.compare_evaluations(
            left, right,
            control_plan=package["context_free"]["plan"],
            informed_plan=package["literature_informed"]["plan"],
            context=context)
    return {
        "protocol": COMPARISON_PROTOCOL,
        "authority": AUTHORITY,
        "experiment_key": RESPONSE.EXPERIMENT_KEY,
        "context_free": control,
        "literature_informed": informed,
        "proposed_candidate_count_per_arm": RESPONSE.PROPOSAL_COUNT,
        "experimental_axes": dict(_EXPERIMENTAL_AXES),
        "same_backend_model_and_configured_generation_envelope": package[
            "same_backend_model_and_configured_generation_envelope"],
        "equal_provider_reported_token_usage_required": package[
            "equal_provider_reported_token_usage_required"],
        "equal_hidden_inference_compute_attested": package[
            "equal_hidden_inference_compute_attested"],
        "outcome_comparison": outcome_comparison,
        "outcome_comparison_requires_at_least_one_exactified_row_per_arm": True,
        "category_equivalence_classes_compared": False,
        "novelty_computed": False,
        "permanent_proposer_role_decided": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)

    def add_root_context(command):
        command.add_argument("--root", required=True)
        command.add_argument("--context", required=True)

    materialize_parser = commands.add_parser("materialize")
    add_root_context(materialize_parser)
    materialize_parser.add_argument("--control-response", required=True)
    materialize_parser.add_argument("--informed-response", required=True)
    materialize_parser.add_argument("--control-manifest", required=True)
    materialize_parser.add_argument("--informed-manifest", required=True)
    reopen_parser = commands.add_parser("reopen")
    add_root_context(reopen_parser)
    review_parser = commands.add_parser("review-exactification")
    add_root_context(review_parser)
    run_parser = commands.add_parser("run-arm")
    add_root_context(run_parser)
    run_parser.add_argument("--arm", required=True, choices=_ARMS)
    run_parser.add_argument("--output-directory", required=True)
    run_parser.add_argument("--review-after-fresh-candidates", type=int)
    reopen_arm_parser = commands.add_parser("reopen-arm")
    add_root_context(reopen_arm_parser)
    reopen_arm_parser.add_argument("--arm", required=True, choices=_ARMS)
    reopen_arm_parser.add_argument("--output-directory", required=True)
    compare_parser = commands.add_parser("compare")
    add_root_context(compare_parser)
    compare_parser.add_argument(
        "--context-free-output-directory", required=True)
    compare_parser.add_argument(
        "--literature-informed-output-directory", required=True)
    arguments = parser.parse_args(argv)
    context, _context_raw = LITERATURE.load_context(arguments.context)
    if arguments.command == "materialize":
        package = materialize(
            arguments.root, context,
            Path(arguments.control_response).read_bytes(),
            Path(arguments.informed_response).read_bytes(),
            Path(arguments.control_manifest).read_bytes(),
            Path(arguments.informed_manifest).read_bytes())
    elif arguments.command == "reopen":
        package = reopen_inputs(arguments.root, context)
    elif arguments.command == "review-exactification":
        review = observe_exactification_yield(arguments.root, context)
        print(CI.canonical_json(review))
        return 0
    elif arguments.command == "run-arm":
        observation = run_exactified_arm(
            arguments.root, context, arguments.arm,
            arguments.output_directory,
            review_after_fresh_candidates=
                arguments.review_after_fresh_candidates)
        print(CI.canonical_json(observation))
        return 0
    elif arguments.command == "reopen-arm":
        observation = reopen_exactified_arm(
            arguments.root, context, arguments.arm,
            arguments.output_directory)
        print(CI.canonical_json(observation))
        return 0
    else:
        comparison = compare_exactified_arms(
            arguments.root, context,
            arguments.context_free_output_directory,
            arguments.literature_informed_output_directory)
        print(CI.canonical_json(comparison))
        return 0
    print(
        "generated structured pair: control=%s informed=%s execution=UNRUN" %
        (package["context_free"]["candidate_batch_id"],
         package["literature_informed"]["candidate_batch_id"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
