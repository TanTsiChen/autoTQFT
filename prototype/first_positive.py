"""Candidate-scoped first-positive exact solver and replay adapter.

This module is intentionally separate from ``ring_runner.jl`` and
``production-campaign@v2``.  It may expose one exact presentation only after
the released local verifier proves the requested profile.  It never assigns
negative, exhaustion, quotient, novelty, ingest, or writer authority.

The current scalar solver APIs materialize their current exact solution list
before returning it.  Consequently, "first" describes the first verified
witness exposed by this adapter and the work skipped after that witness; it is
not a streaming-solver or solution-family-exhaustion assertion.
"""

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile

import jsonschema

import db_schema as DBS
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as SV_CONTRACT
import theory_candidate as CANDIDATE


RESULT_SCHEMA = "first-positive-result@v1"
REPLAY_SCHEMA = "first-positive-replay@v1"
AUTHORITY = "exact_local_positive_solver_result_no_admission_no_writer"
REPLAY_AUTHORITY = "fresh_process_exact_replay_no_admission_no_writer"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
RESULT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "first_positive_result_v1.schema.json")
REPLAY_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "first_positive_replay_v1.schema.json")
RUNNER = os.path.join(_HERE, "jl", "first_positive_runner.jl")
REPLAYER = os.path.join(_HERE, "jl", "first_positive_replay.jl")
RESULT_FILE = "first_positive_result.json"
POSITIVE_SPEC_FILE = "verified_positive_spec.json"
SOLVER_REQUEST_FILE = "scientific_solver_request.json"
SOLVER_PROPOSAL_BUNDLE_FILE = "scientific_solver_proposal_bundle.json"
SOLVER_PROPOSAL_DIRECTORY = "solver_proposals"

_SUPPORTED_PROFILES = {
    "fusion_category",
    "braided_fusion_category",
}
_METHODS = {
    ("scalar@v1", "fusion_category"):
        "Verify.verify_fusion_category",
    ("scalar@v1", "braided_fusion_category"):
        "Verify.verify_braided",
    ("multiplicity@v2", "fusion_category"):
        "Verify.verify_fusion_category_v2",
    ("multiplicity@v2", "braided_fusion_category"):
        "Verify.verify_braided_v2",
}
_CLAIM_LIMITS = {
    "negative_or_nonexistence_claim": "FORBIDDEN",
    "solution_family_exhaustion": "NOT_CLAIMED",
    "global_equivalence_quotient_exhaustion": "NOT_CLAIMED",
    "coverage_manifest_exhaustion": "NOT_CLAIMED",
    "candidate_distinctness_or_novelty": "NOT_CLAIMED",
    "product_ingest": "FORBIDDEN",
    "product_writer": "FORBIDDEN",
}
_FRESH_REPLAY = {
    "requirement": "REQUIRED_BEFORE_ADMISSION",
    "required_artifact_schema": REPLAY_SCHEMA,
    "carried_by_this_result": False,
}
_GUARDED_REPOSITORY_ROOTS = (
    "kb",
    "rings",
    "symmetry",
    "prototype/fixtures",
    "tasks",
)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _result_id(body):
    return "first-positive-result-sha256:" + _sha256(
        b"autoTQFT\0first-positive-result@v1\0" +
        _canonical_bytes(body))


def _replay_id(body):
    return "first-positive-replay-sha256:" + _sha256(
        b"autoTQFT\0first-positive-replay@v1\0" +
        _canonical_bytes(body))


def _reject_floats(value, label):
    if isinstance(value, float):
        raise ValueError("%s contains a floating-point value" % label)
    if isinstance(value, list):
        for item in value:
            _reject_floats(item, label)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item, label)


def _load_exact_file(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _plain_file(path, label):
    resolved = os.path.realpath(path)
    if os.path.islink(path) or not os.path.isfile(resolved):
        raise ValueError("%s is absent or uses a symlink" % label)
    return resolved


def _artifact_path(root, relative, label):
    return CANDIDATE._payload_path(root, relative)


def _schema(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _unguarded_output_path(path, repo, label):
    """Resolve an output while excluding every canonical scientific tree."""
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    repo_direct = os.path.abspath(repo)
    repo_resolved = os.path.realpath(repo)
    for relative in _GUARDED_REPOSITORY_ROOTS:
        for guarded in {
                os.path.abspath(os.path.join(repo_direct, relative)),
                os.path.realpath(os.path.join(repo_resolved, relative)),
        }:
            if _within(guarded, direct) or _within(guarded, resolved):
                raise ValueError(
                    "%s cannot enter guarded scientific state" % label)

    # A path lexically below the repository may not escape it through a
    # symlinked ancestor.  External system aliases (for example /var on
    # macOS) remain portable because they are outside the repository.
    if _within(repo_direct, direct):
        expected = os.path.join(
            repo_resolved, os.path.relpath(direct, repo_direct))
        if resolved != expected:
            raise ValueError("%s may not traverse a repository symlink" % label)
    return direct, resolved


def _guard_output_directory(output_dir, repo):
    direct, resolved = _unguarded_output_path(
        output_dir, repo, "first-positive output")
    if os.path.lexists(output_dir) and direct != resolved:
        raise ValueError("first-positive output directory may not be a symlink")
    os.makedirs(resolved, exist_ok=True)
    if any(os.path.lexists(os.path.join(resolved, name)) for name in (
            RESULT_FILE, POSITIVE_SPEC_FILE, SOLVER_REQUEST_FILE,
            SOLVER_PROPOSAL_BUNDLE_FILE, SOLVER_PROPOSAL_DIRECTORY)):
        raise ValueError("first-positive output already exists; no overwrite allowed")
    return resolved


def _guard_output_file(output_path, repo):
    direct, _resolved = _unguarded_output_path(
        output_path, repo, "first-positive replay output")
    if os.path.lexists(output_path):
        raise ValueError(
            "first-positive replay output exists; no overwrite allowed")
    parent = os.path.dirname(direct)
    if not os.path.isdir(parent) or os.path.islink(parent):
        raise ValueError(
            "first-positive replay output parent is absent or a symlink")
    return direct


def _fusion_tensor(document):
    return {
        (row[0], row[1], row[2]): row[3]
        for row in document["N"]
    }


def _campaign_context(campaign_path, *, root, repo=REPO):
    campaign_path = _plain_file(campaign_path, "discovery campaign")
    campaign, campaign_raw = _load_exact_file(
        campaign_path, "discovery campaign")
    CAMPAIGN.validate_campaign(campaign, root=root, repo=repo)

    body = campaign["body"]
    candidate_path = _artifact_path(
        root, body["candidate"]["file"], "theory-candidate envelope")
    candidate, candidate_raw = _load_exact_file(
        candidate_path, "theory-candidate envelope")
    CANDIDATE.validate_envelope(candidate, root=root)
    if (
            body["candidate"]["file_sha256"] != _sha256(candidate_raw) or
            body["candidate"]["candidate_record_id"] != candidate[
                "candidate_record_id"]):
        raise ValueError(
            "theory-candidate envelope changed during first-positive freeze")
    payload_metadata = candidate["body"]["payload"]
    payload_path = _artifact_path(
        root, payload_metadata["file"], "theory-candidate payload")
    payload_raw = open(payload_path, "rb").read()
    if (
            payload_metadata["byte_length"] != len(payload_raw) or
            payload_metadata["sha256"] != _sha256(payload_raw)):
        raise ValueError(
            "theory-candidate payload changed during first-positive freeze")

    input_spec = None
    input_document = None
    if (
            payload_metadata["media_type"] == "application/json" and
            payload_metadata["payload_schema"] == DBS.SPEC_V3 and
            payload_metadata["kind"] in {
                "claimed_exact_presentation",
                "partial_exact_constraints",
            }):
        input_document = CANDIDATE._load_json_bytes(
            payload_raw, "first-positive input spec", allow_float=False)
        DBS.validate_spec_v3(input_document)
        input_spec = {
            "schema": DBS.SPEC_V3,
            "indexing": input_document["indexing"],
            "file_sha256": _sha256(payload_raw),
            "byte_length": len(payload_raw),
        }

    request = dict(candidate["body"]["requested_claim"])
    prefix = {
        "authority": AUTHORITY,
        "campaign": {
            "campaign_id": campaign["campaign_id"],
            "file_sha256": _sha256(campaign_raw),
            "byte_length": len(campaign_raw),
        },
        "candidate": {
            "candidate_record_id": candidate["candidate_record_id"],
            "envelope_file_sha256": _sha256(candidate_raw),
            "envelope_byte_length": len(candidate_raw),
            "payload_kind": payload_metadata["kind"],
            "payload_schema": payload_metadata["payload_schema"],
            "payload_file_sha256": _sha256(payload_raw),
            "payload_byte_length": len(payload_raw),
        },
        "obligation_plan": {
            "canonicalization": "canonical-json-sort-keys-utf8@v1",
            "sha256": _sha256(_canonical_bytes(body["obligation_plan"])),
        },
        "input_spec": input_spec,
        "request": request,
        "ruleset": {
            "id": body["ruleset"]["ruleset"],
            "registry_file_sha256": body["ruleset"]["file_sha256"],
        },
    }
    return {
        "campaign": campaign,
        "campaign_raw": campaign_raw,
        "candidate": candidate,
        "candidate_raw": candidate_raw,
        "payload_path": payload_path,
        "payload_raw": payload_raw,
        "input_document": input_document,
        "body_prefix": prefix,
    }


def _body(prefix, execution, runtime_attestation):
    body = dict(prefix)
    body["runtime_attestation"] = runtime_attestation
    body["execution"] = execution
    body["claim_limits"] = dict(_CLAIM_LIMITS)
    body["fresh_replay"] = dict(_FRESH_REPLAY)
    return body


def _solver_request(context, operational_timeout_seconds):
    """Compile the legacy first-positive intent into ADR 0039's query."""
    document = context["input_document"]
    prefix = context["body_prefix"]
    if (
            document is None or
            prefix["candidate"]["payload_kind"] !=
            "partial_exact_constraints" or
            prefix["request"]["presentation_profile"] != "scalar@v1" or
            prefix["request"]["blocking_profile"] not in
            _SUPPORTED_PROFILES):
        return None

    supplied_f = bool(document["F"])
    supplied_r = bool(document["R"])
    blocking_profile = prefix["request"]["blocking_profile"]
    if not supplied_f:
        if blocking_profile == "braided_fusion_category" and supplied_r:
            return None
        query_kind = "find_one_presentation"
        target_profile = (
            "fusion-category@v1"
            if blocking_profile == "fusion_category" else
            "braided-fusion-category@v1")
        route_profile = (
            "first-positive-scalar-pentagon-with-full-ideal-fallback@v1")
    elif blocking_profile == "braided_fusion_category" and not supplied_r:
        query_kind = "complete_partial_presentation"
        target_profile = "braided-fusion-category@v1"
        route_profile = "first-positive-scalar-hexagon@v1"
    else:
        # The current runner does not complete a partially supplied F table or
        # replace supplied R constraints. It either verifies those exact bytes
        # directly or returns a nonterminal result without invoking a solver.
        return None

    payload = prefix["candidate"]
    input_reference = SV_CONTRACT.artifact_reference(
        payload["candidate_record_id"],
        payload["payload_schema"],
        context["payload_raw"],
        "application/json")
    controls = SV_CONTRACT.operational_controls(
        wall_time_stop_seconds=operational_timeout_seconds)
    return SV_CONTRACT.build_solver_request(
        query_kind=query_kind,
        target_profile=target_profile,
        presentation_profile="complete-exact-scalar-presentation@v1",
        input_artifacts=[input_reference],
        exact_coordinate_domain=input_reference,
        solver_route_profile=route_profile,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="source_blind_discovery",
        operational_controls=controls)


def _validate_solver_request_context(request, context):
    SV_CONTRACT.validate_solver_request(request)
    expected = _solver_request(context, None)
    if expected is None:
        raise ValueError("a solver request was attached to a verifier-only route")
    expected_body = dict(expected["body"])
    expected_body["operational_controls"] = request[
        "body"]["operational_controls"]
    if request["body"] != expected_body:
        raise ValueError("first-positive solver request changed its science")
    return request


def _proposal_file_name(artifact_id):
    prefix = "first-positive-proposal-sha256-"
    digest = artifact_id[len(prefix):] if artifact_id.startswith(prefix) else ""
    if len(digest) != 64 or any(character not in "0123456789abcdef"
                                for character in digest):
        raise ValueError("first-positive proposal identity is not path-safe")
    return artifact_id + ".json"


def _validate_solver_archive(
        archive_root, solver_request, *, result=None,
        allowed_outcomes=None):
    request_path = os.path.join(archive_root, SOLVER_REQUEST_FILE)
    request, request_raw = _load_exact_file(
        request_path, "first-positive scientific solver request")
    SV_CONTRACT.validate_solver_request(request)
    if request != solver_request:
        raise ValueError("first-positive solver request changed")

    bundle_path = os.path.join(
        archive_root, SOLVER_PROPOSAL_BUNDLE_FILE)
    bundle_raw = open(bundle_path, "rb").read()
    bundle = SV_CONTRACT.loads_exact_document(
        bundle_raw, linked_request=request)
    if allowed_outcomes is not None and bundle["body"][
            "execution_outcome"] not in allowed_outcomes:
        raise ValueError("first-positive proposal bundle has the wrong outcome")

    proposal_directory = os.path.join(
        archive_root, SOLVER_PROPOSAL_DIRECTORY)
    expected_files = set()
    proposal_bytes = {}
    for proposal in bundle["body"]["proposals"]:
        reference = proposal["proposal_artifact"]
        filename = _proposal_file_name(reference["artifact_id"])
        expected_files.add(filename)
        path = os.path.join(proposal_directory, filename)
        if os.path.islink(path) or not os.path.isfile(path):
            raise ValueError("first-positive proposal artifact is unavailable")
        raw = open(path, "rb").read()
        if (
                len(raw) != reference["byte_count"] or
                _sha256(raw) != reference["sha256"]):
            raise ValueError("first-positive proposal bytes changed")
        proposal_document = CANDIDATE._load_json_bytes(
            raw, "first-positive solver proposal", allow_float=False)
        DBS.validate_spec_v3(proposal_document)
        if (
                proposal_document["indexing"] != "scalar@v1" or
                proposal_document["unrecognised"]):
            raise ValueError(
                "first-positive solver proposal is not a complete exact scalar spec")
        proposal_bytes[reference["artifact_id"]] = raw
    actual_files = set()
    if os.path.isdir(proposal_directory):
        if os.path.islink(proposal_directory):
            raise ValueError("first-positive proposal directory is a symlink")
        actual_files = set(os.listdir(proposal_directory))
    if actual_files != expected_files:
        raise ValueError(
            "first-positive proposal directory and bundle are not bijective")

    if result is not None:
        execution = result["body"]["execution"]
        if execution["outcome"] == "VERIFIED_POSITIVE" and execution[
                "route"] != "supplied_exact_presentation":
            selected_path = os.path.join(
                archive_root, execution["output_spec"]["file"])
            selected_raw = open(selected_path, "rb").read()
            if selected_raw not in proposal_bytes.values():
                raise ValueError(
                    "selected first-positive presentation is absent from its "
                    "lossless proposal bundle")
    return request, request_raw, bundle, bundle_raw, proposal_bytes


def _copy_solver_archive(
        source_root, target_root, solver_request, *, result=None,
        allowed_outcomes=None):
    request, request_raw, bundle, bundle_raw, proposal_bytes = (
        _validate_solver_archive(
            source_root, solver_request, result=result,
            allowed_outcomes=allowed_outcomes))
    _write_raw_new(
        os.path.join(target_root, SOLVER_REQUEST_FILE), request_raw)
    _write_raw_new(
        os.path.join(target_root, SOLVER_PROPOSAL_BUNDLE_FILE), bundle_raw)
    if proposal_bytes:
        proposal_directory = os.path.join(
            target_root, SOLVER_PROPOSAL_DIRECTORY)
        if os.path.lexists(proposal_directory):
            raise ValueError("first-positive proposal directory already exists")
        os.makedirs(proposal_directory)
        for artifact_id, raw in sorted(proposal_bytes.items()):
            _write_raw_new(
                os.path.join(
                    proposal_directory, _proposal_file_name(artifact_id)),
                raw)
    _validate_solver_archive(
        target_root, request, result=result,
        allowed_outcomes=allowed_outcomes)
    return bundle


def _unresolved(
        prefix, reason, runtime_attestation, route="not_attempted"):
    body = _body(prefix, {
        "outcome": "UNRESOLVED",
        "route": route,
        "reason": reason,
    }, runtime_attestation)
    return {
        "schema": RESULT_SCHEMA,
        "result_id": _result_id(body),
        "body": body,
    }


def _write_canonical_new(path, document):
    if os.path.lexists(path):
        raise ValueError("refusing to overwrite %s" % path)
    with open(path, "xb") as handle:
        handle.write(_canonical_bytes(document))


def _write_raw_new(path, raw):
    if os.path.lexists(path):
        raise ValueError("refusing to overwrite %s" % path)
    with open(path, "xb") as handle:
        handle.write(raw)


def _expected_method(presentation_profile, blocking_profile):
    try:
        return _METHODS[(presentation_profile, blocking_profile)]
    except KeyError as exc:
        raise ValueError("no released exact verifier for requested profile") from exc


def _validate_output_spec(result, context, result_root):
    execution = result["body"]["execution"]
    binding = execution["output_spec"]
    path = _artifact_path(result_root, binding["file"], "positive exact spec")
    if binding["byte_length"] != len(raw := open(path, "rb").read()):
        raise ValueError("positive output spec byte length is stale")
    if binding["file_sha256"] != _sha256(raw):
        raise ValueError("positive output spec digest is stale")
    output = CANDIDATE._load_json_bytes(
        raw, "positive exact spec", allow_float=False)
    DBS.validate_spec_v3(output)
    request = result["body"]["request"]
    if (
            output["indexing"] != request["presentation_profile"] or
            binding["indexing"] != output["indexing"] or
            binding["schema"] != output["schema"] or
            output["unrecognised"]):
        raise ValueError("positive output spec profile or exactness is stale")
    source = context["input_document"]
    if source is None:
        raise ValueError("a positive result has no exact input spec")
    if (
            output["labels"] != source["labels"] or
            output["unit"] != source["unit"] or
            output["ring"] != source["ring"] or
            _fusion_tensor(output) != _fusion_tensor(source)):
        raise ValueError("positive solver changed the proposed based ring")
    for coordinate_kind in ("F", "R"):
        for key, value in source[coordinate_kind].items():
            if output[coordinate_kind].get(key) != value:
                raise ValueError(
                    "positive solver did not extend every supplied exact %s "
                    "constraint" % coordinate_kind)
    if execution["route"] == "supplied_exact_presentation" and (
            raw != context["payload_raw"]):
        raise ValueError("supplied-exact positive bytes were not preserved")
    return output, raw


def validate_result(
        result, campaign_path, *, root, result_root, repo=REPO):
    """Validate every result binding; this does not replace fresh replay."""
    _reject_floats(result, "first-positive result")
    jsonschema.Draft202012Validator(
        _schema(RESULT_SCHEMA_PATH)).validate(result)
    if result["schema"] != RESULT_SCHEMA:
        raise ValueError("unsupported first-positive result schema")
    body = result["body"]
    if body["authority"] != AUTHORITY:
        raise ValueError("first-positive result authority changed")
    if result["result_id"] != _result_id(body):
        raise ValueError("first-positive result identity is stale")

    context = _campaign_context(campaign_path, root=root, repo=repo)
    expected = context["body_prefix"]
    for field, value in expected.items():
        if body[field] != value:
            raise ValueError("first-positive %s binding is stale" % field)
    if body["claim_limits"] != _CLAIM_LIMITS:
        raise ValueError("first-positive claim limits changed")
    if body["fresh_replay"] != _FRESH_REPLAY:
        raise ValueError("first-positive fresh-replay requirement changed")
    required_runtime = context["campaign"]["body"][
        "execution_policy"]["runtime_attestation_required"]
    RUNTIME.validate_recorded(
        body["runtime_attestation"],
        required_keys=required_runtime,
        repo=repo)
    if body["runtime_attestation"]["observation_context"] != (
            "first_positive_solver_process"):
        raise ValueError("first-positive result has the wrong runtime context")

    execution = body["execution"]
    if execution["outcome"] == "VERIFIED_POSITIVE":
        if body["input_spec"] is None:
            raise ValueError("positive result lacks an exact input spec")
        expected_method = _expected_method(
            body["request"]["presentation_profile"],
            body["request"]["blocking_profile"])
        verifier = execution["verifier"]
        if (
                verifier["implementation"] != expected_method or
                verifier["profile"] != body["request"]["blocking_profile"] or
                verifier["outcome"] != "PROVED"):
            raise ValueError("positive exact-verifier binding is stale")
        _validate_output_spec(result, context, result_root)
    elif execution["outcome"] != "UNRESOLVED":
        raise ValueError("unsupported first-positive outcome")
    if body["candidate"]["payload_kind"] == "claimed_exact_presentation":
        if (
                execution["outcome"] == "VERIFIED_POSITIVE" and
                execution["route"] != "supplied_exact_presentation"):
            raise ValueError(
                "claimed exact presentation entered solver completion")
        if (
                execution["outcome"] == "UNRESOLVED" and
                execution["route"] != "not_attempted"):
            raise ValueError(
                "claimed exact presentation acquired a solver route")

    request_path = os.path.join(result_root, SOLVER_REQUEST_FILE)
    bundle_path = os.path.join(result_root, SOLVER_PROPOSAL_BUNDLE_FILE)
    has_request = os.path.isfile(request_path) and not os.path.islink(request_path)
    has_bundle = os.path.isfile(bundle_path) and not os.path.islink(bundle_path)
    if has_request != has_bundle:
        raise ValueError(
            "first-positive solver request and proposal bundle are not paired")
    solver_routes = {
        "scalar_pentagon_first_verified",
        "scalar_full_ideal_first_verified",
        "scalar_hexagon_first_verified",
        "scalar_full_ideal_hexagon_first_verified",
    }
    if execution["route"] in solver_routes and not has_bundle:
        raise ValueError(
            "solver-positive result lacks lossless proposal accounting")
    if has_bundle:
        request, _raw = _load_exact_file(
            request_path, "first-positive scientific solver request")
        _validate_solver_request_context(request, context)
        allowed = {"COMPLETED"}
        if execution["outcome"] == "UNRESOLVED":
            allowed = {
                "COMPLETED", "RESOURCE_STOPPED", "INTERRUPTED",
                "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
            }
        _validate_solver_archive(
            result_root, request, result=result, allowed_outcomes=allowed)
    return result


def _julia_command(script, environment=None):
    environment = os.environ if environment is None else environment
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be set by the "
            "machine-local environment")
    return [
        julia,
        "--startup-file=no",
        "--history-file=no",
        "--project=" + project,
        script,
    ]


def _finalize(
        document, temporary_root, output_dir, campaign_path, root, repo,
        solver_request):
    validate_result(
        document, campaign_path, root=root,
        result_root=temporary_root, repo=repo)
    if document["body"]["execution"]["outcome"] == "VERIFIED_POSITIVE":
        source = os.path.join(temporary_root, POSITIVE_SPEC_FILE)
        target = os.path.join(output_dir, POSITIVE_SPEC_FILE)
        if os.path.lexists(target):
            raise ValueError("positive output spec already exists")
        shutil.copyfile(source, target)
    if os.path.isfile(os.path.join(
            temporary_root, SOLVER_PROPOSAL_BUNDLE_FILE)):
        if solver_request is None:
            raise ValueError("runner emitted proposals without a solver request")
        _copy_solver_archive(
            temporary_root, output_dir, solver_request, result=document,
            allowed_outcomes={"COMPLETED"})
    target_result = os.path.join(output_dir, RESULT_FILE)
    _write_canonical_new(target_result, document)
    validate_result(
        document, campaign_path, root=root,
        result_root=output_dir, repo=repo)
    return document


def _harvest_nonterminal_solver_archive(
        temporary_root, output_dir, solver_request):
    bundle_path = os.path.join(
        temporary_root, SOLVER_PROPOSAL_BUNDLE_FILE)
    if solver_request is None or not os.path.isfile(bundle_path):
        return False
    _copy_solver_archive(
        temporary_root, output_dir, solver_request,
        allowed_outcomes={
            "COMPLETED", "RESOURCE_STOPPED", "INTERRUPTED",
            "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
        })
    return True


def run(
        campaign_path, *, root, output_dir, repo=REPO,
        operational_timeout_seconds=None):
    """Run one candidate-scoped positive route with no product authority."""
    if operational_timeout_seconds is not None:
        if (
                isinstance(operational_timeout_seconds, bool) or
                not isinstance(operational_timeout_seconds, (int, float)) or
                not math.isfinite(operational_timeout_seconds) or
                operational_timeout_seconds <= 0):
            raise ValueError(
                "operational timeout must be finite, positive, or absent")
    output_dir = _guard_output_directory(output_dir, repo)
    context = _campaign_context(campaign_path, root=root, repo=repo)
    prefix = context["body_prefix"]
    profile = prefix["request"]["blocking_profile"]

    environment = CAMPAIGN.source_blind_environment(
        context["campaign"], os.environ, root=root, repo=repo)
    runtime_attestation = RUNTIME.observe(
        environment,
        observation_context="first_positive_solver_process",
        operational_timeout_seconds=operational_timeout_seconds,
        repo=repo)
    solver_request = _solver_request(
        context, operational_timeout_seconds)

    immediate_reason = None
    if prefix["input_spec"] is None:
        immediate_reason = "PAYLOAD_IS_NOT_AN_EXACT_SPEC"
    elif profile not in _SUPPORTED_PROFILES:
        immediate_reason = "BLOCKING_PROFILE_HAS_NO_RELEASED_POSITIVE_ROUTE"
    if immediate_reason is not None:
        result = _unresolved(
            prefix, immediate_reason, runtime_attestation)
        _write_canonical_new(os.path.join(output_dir, RESULT_FILE), result)
        validate_result(
            result, campaign_path, root=root,
            result_root=output_dir, repo=repo)
        return result

    request = {
        "schema": "first-positive-run-request@v1",
        "body_prefix": prefix,
        "runtime_attestation": runtime_attestation,
        "solver_request": solver_request,
    }
    with tempfile.TemporaryDirectory(
            prefix="autotqft-first-positive-") as temporary:
        request_path = os.path.join(temporary, "request.json")
        frozen_input_path = os.path.join(temporary, "frozen_input_spec.json")
        _write_canonical_new(request_path, request)
        _write_raw_new(frozen_input_path, context["payload_raw"])
        if solver_request is not None:
            _write_canonical_new(
                os.path.join(temporary, SOLVER_REQUEST_FILE),
                solver_request)
        try:
            completed = subprocess.run(
                [
                    *_julia_command(RUNNER, environment),
                    frozen_input_path,
                    request_path,
                    temporary,
                ],
                cwd=repo,
                env=environment,
                check=False,
                capture_output=True,
                text=True,
                timeout=operational_timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            _harvest_nonterminal_solver_archive(
                temporary, output_dir, solver_request)
            result = _unresolved(
                prefix, "OPERATIONAL_TIMEOUT", runtime_attestation)
            _write_canonical_new(os.path.join(output_dir, RESULT_FILE), result)
            validate_result(
                result, campaign_path, root=root,
                result_root=output_dir, repo=repo)
            return result
        except (OSError, RuntimeError):
            _harvest_nonterminal_solver_archive(
                temporary, output_dir, solver_request)
            result = _unresolved(
                prefix, "RUNNER_PROCESS_FAILED", runtime_attestation)
            _write_canonical_new(os.path.join(output_dir, RESULT_FILE), result)
            validate_result(
                result, campaign_path, root=root,
                result_root=output_dir, repo=repo)
            return result

        engine_result_path = os.path.join(temporary, RESULT_FILE)
        if completed.returncode != 0 or not os.path.isfile(engine_result_path):
            _harvest_nonterminal_solver_archive(
                temporary, output_dir, solver_request)
            result = _unresolved(
                prefix, "RUNNER_PROCESS_FAILED", runtime_attestation)
            _write_canonical_new(os.path.join(output_dir, RESULT_FILE), result)
            validate_result(
                result, campaign_path, root=root,
                result_root=output_dir, repo=repo)
            return result
        try:
            result, _raw = _load_exact_file(
                engine_result_path, "first-positive engine result")
            return _finalize(
                result, temporary, output_dir,
                campaign_path, root, repo, solver_request)
        except (ValueError, jsonschema.ValidationError):
            _harvest_nonterminal_solver_archive(
                temporary, output_dir, solver_request)
            result = _unresolved(
                prefix, "RUNNER_RESULT_INVALID", runtime_attestation)
            _write_canonical_new(os.path.join(output_dir, RESULT_FILE), result)
            validate_result(
                result, campaign_path, root=root,
                result_root=output_dir, repo=repo)
            return result


def _expected_replay_body(result, result_raw, runtime_attestation):
    body = result["body"]
    execution = body["execution"]
    if execution["outcome"] != "VERIFIED_POSITIVE":
        raise ValueError("only a verified-positive result can be replayed")
    return {
        "authority": REPLAY_AUTHORITY,
        "result": {
            "result_id": result["result_id"],
            "file_sha256": _sha256(result_raw),
            "byte_length": len(result_raw),
        },
        "output_spec": {
            "file_sha256": execution["output_spec"]["file_sha256"],
            "byte_length": execution["output_spec"]["byte_length"],
        },
        "campaign_id": body["campaign"]["campaign_id"],
        "candidate_record_id": body["candidate"]["candidate_record_id"],
        "presentation_profile": body["request"]["presentation_profile"],
        "blocking_profile": body["request"]["blocking_profile"],
        "ruleset": body["ruleset"]["id"],
        "runtime_attestation": runtime_attestation,
        "verifier": {
            "implementation": execution["verifier"]["implementation"],
            "outcome": "PROVED",
        },
        "process_freshness":
            "new_julia_process_from_frozen_result_and_spec_bytes",
        "replayed": True,
    }


def _freeze_replay_inputs(result_path, campaign_path, *, root, repo=REPO):
    """Freeze every shared byte string before a scientific replay process."""
    result_path = _plain_file(result_path, "first-positive result")
    result, result_raw = _load_exact_file(
        result_path, "first-positive result")
    result_root = os.path.dirname(result_path)
    validate_result(
        result, campaign_path, root=root,
        result_root=result_root, repo=repo)
    if result["body"]["execution"]["outcome"] != "VERIFIED_POSITIVE":
        raise ValueError("an unresolved first-positive result cannot replay")

    # Re-read the campaign/candidate/payload freeze once and bind it to the
    # already-loaded result.  A concurrent source mutation cannot silently
    # choose a different runtime environment or proposition.
    result_context = _campaign_context(
        campaign_path, root=root, repo=repo)
    for field, expected in result_context["body_prefix"].items():
        if result["body"][field] != expected:
            raise ValueError(
                "first-positive %s changed during replay freeze" % field)

    binding = result["body"]["execution"]["output_spec"]
    spec_path = _artifact_path(
        result_root, binding["file"], "positive exact spec")
    spec_raw = open(spec_path, "rb").read()
    if (
            binding["byte_length"] != len(spec_raw) or
            binding["file_sha256"] != _sha256(spec_raw)):
        raise ValueError("positive exact spec changed during replay freeze")
    return {
        "result": result,
        "result_raw": result_raw,
        "spec_raw": spec_raw,
        "context": result_context,
    }


def _validate_replay_frozen(replay, frozen, *, repo=REPO):
    _reject_floats(replay, "first-positive replay")
    jsonschema.Draft202012Validator(
        _schema(REPLAY_SCHEMA_PATH)).validate(replay)
    RUNTIME.validate_recorded(
        replay["body"]["runtime_attestation"],
        required_keys=frozen["context"]["campaign"]["body"][
            "execution_policy"]["runtime_attestation_required"],
        repo=repo)
    if replay["body"]["runtime_attestation"][
            "observation_context"] != (
                "first_positive_fresh_replay_process"):
        raise ValueError("first-positive replay has the wrong runtime context")
    expected = _expected_replay_body(
        frozen["result"], frozen["result_raw"],
        replay["body"]["runtime_attestation"])
    if replay["body"] != expected:
        raise ValueError("first-positive replay binding is stale")
    if replay["replay_id"] != _replay_id(replay["body"]):
        raise ValueError("first-positive replay identity is stale")
    return replay


def _validate_replay_structure(
        replay, result_path, campaign_path, *, root, repo=REPO):
    frozen = _freeze_replay_inputs(
        result_path, campaign_path, root=root, repo=repo)
    _validate_replay_frozen(replay, frozen, repo=repo)
    return replay, frozen["result"], frozen["result_raw"]


def _fresh_replay_document(
        result_path, campaign_path, *, root, repo=REPO, frozen=None):
    """Re-run the bound exact verifier in a fresh process without output."""
    if frozen is None:
        frozen = _freeze_replay_inputs(
            result_path, campaign_path, root=root, repo=repo)
    result_context = frozen["context"]
    environment = CAMPAIGN.source_blind_environment(
        result_context["campaign"],
        os.environ, root=root, repo=repo)
    runtime_attestation = RUNTIME.observe(
        environment,
        observation_context="first_positive_fresh_replay_process",
        operational_timeout_seconds=None,
        repo=repo)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-first-positive-replay-") as temporary:
        request_path = os.path.join(temporary, "runtime.json")
        frozen_result_path = os.path.join(temporary, RESULT_FILE)
        frozen_spec_path = os.path.join(temporary, POSITIVE_SPEC_FILE)
        _write_canonical_new(request_path, runtime_attestation)
        _write_raw_new(frozen_result_path, frozen["result_raw"])
        _write_raw_new(frozen_spec_path, frozen["spec_raw"])
        completed = subprocess.run(
            [
                *_julia_command(REPLAYER, environment),
                frozen_result_path,
                request_path,
            ],
            cwd=repo,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
    if completed.returncode != 0:
        raise ValueError("fresh exact replay did not reproduce the positive")
    replay_document = CANDIDATE._load_json_bytes(
        completed.stdout.encode("utf-8"),
        "first-positive replay output", allow_float=False)
    _validate_replay_frozen(replay_document, frozen, repo=repo)
    return replay_document


def validate_replay(replay, result_path, campaign_path, *, root, repo=REPO):
    """Validate bindings and independently replay the exact verifier now."""
    frozen = _freeze_replay_inputs(
        result_path, campaign_path, root=root, repo=repo)
    _validate_replay_frozen(replay, frozen, repo=repo)
    fresh = _fresh_replay_document(
        result_path, campaign_path, root=root, repo=repo, frozen=frozen)
    frozen_body = dict(replay["body"])
    fresh_body = dict(fresh["body"])
    frozen_body.pop("runtime_attestation")
    fresh_body.pop("runtime_attestation")
    if frozen_body != fresh_body:
        raise ValueError("fresh exact replay changed the scientific binding")
    return replay


def replay(result_path, campaign_path, *, root, output_path, repo=REPO):
    """Fresh-process exact replay of one verified-positive solver result."""
    output_path = _guard_output_file(output_path, repo)
    frozen = _freeze_replay_inputs(
        result_path, campaign_path, root=root, repo=repo)
    replay_document = _fresh_replay_document(
        result_path, campaign_path, root=root, repo=repo, frozen=frozen)
    _write_canonical_new(output_path, replay_document)
    return replay_document


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run, validate, or replay one exact first-positive route")
    sub = parser.add_subparsers(dest="command", required=True)

    run_parser = sub.add_parser("run")
    run_parser.add_argument("campaign")
    run_parser.add_argument("--root", required=True)
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--repo", default=REPO)
    run_parser.add_argument(
        "--operational-timeout-seconds", type=float, default=None)

    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("result")
    validate_parser.add_argument("campaign")
    validate_parser.add_argument("--root", required=True)
    validate_parser.add_argument("--repo", default=REPO)

    replay_parser = sub.add_parser("replay")
    replay_parser.add_argument("result")
    replay_parser.add_argument("campaign")
    replay_parser.add_argument("--root", required=True)
    replay_parser.add_argument("--output", required=True)
    replay_parser.add_argument("--repo", default=REPO)
    args = parser.parse_args(argv)

    if args.command == "run":
        result = run(
            args.campaign,
            root=args.root,
            output_dir=args.output_dir,
            repo=args.repo,
            operational_timeout_seconds=args.operational_timeout_seconds)
        print("first-positive result: %s (%s)" % (
            result["result_id"], result["body"]["execution"]["outcome"]))
        return 0
    if args.command == "validate":
        result_path = _plain_file(args.result, "first-positive result")
        result, _raw = _load_exact_file(
            result_path, "first-positive result")
        validate_result(
            result, args.campaign,
            root=args.root,
            result_root=os.path.dirname(result_path),
            repo=args.repo)
        print("first-positive result: %s (%s)" % (
            result["result_id"], result["body"]["execution"]["outcome"]))
        return 0
    replay_document = replay(
        args.result, args.campaign,
        root=args.root, output_path=args.output, repo=args.repo)
    print("first-positive replay: %s" % replay_document["replay_id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
