#!/usr/bin/env python3
"""Retain one finite-symmetry proposal through the shared scalar outcome.

The input is one frozen ``theory-candidate@v1`` symmetry parameter.  An
existing finite-symmetry proposal adapter deterministically materializes one
complete exact scalar N/F/R presentation.  This bridge then builds the
ordinary claimed-presentation candidate and discovery campaign and delegates
all verification, fresh replay, logical replay, and SP2 identity work to
``theory_complete_scalar_braided_candidate_outcome``.

The bridge does not invoke a verifier before that delegation, define a new
solver or identity, compare methods, infer novelty, or introduce resume.  A
complete bridge root is durable evidence that can be publicly reopened; it is
not a resume input.  Interrupted staging is deleted and recomputed from the
frozen source candidate.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import discovery_campaign as CAMPAIGN
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_braided_tambara_yamagami_v4 as BRAIDED_TY
import symmetry_pointed_bicharacter as POINTED
import symmetry_pointed_quadratic_form_v4 as POINTED_QUADRATIC
import theory_candidate as CANDIDATE
import theory_complete_scalar_braided_candidate_outcome as OUTCOME


SCHEMA = "finite-symmetry-complete-scalar-braided-outcome@v1-candidate"
ID_PREFIX = "finite-symmetry-complete-scalar-braided-outcome-sha256-"
AUTHORITY = (
    "one_frozen_finite_symmetry_parameter_materialized_to_shared_complete_"
    "scalar_outcome_no_method_scientific_or_lifecycle_authority")
_DOMAIN = b"autoTQFT\0finite-symmetry-complete-scalar-outcome@v1\0"
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "finite_symmetry_complete_scalar_braided_outcome_v1_candidate.schema.json")

_SOURCE_CANDIDATE_FILE = "SOURCE_CANDIDATE.json"
_SOURCE_PARAMETER_FILE = "SOURCE_PARAMETER.json"
_REQUEST_FILE = "SOLVER_REQUEST.json"
_BUNDLE_FILE = "PROPOSAL_BUNDLE.json"
_SPEC_FILE = "SPEC.json"
_CANDIDATE_FILE = "CANDIDATE.json"
_CAMPAIGN_FILE = "CAMPAIGN.json"
_OUTCOME_DIRECTORY = "OUTCOME"
_BRIDGE_FILE = "BRIDGE.json"

_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_llm_share_authority": False,
    "permanent_proposer_role_authority": False,
})

_FAMILIES = MappingProxyType({
    POINTED.PARAMETER_SCHEMA: MappingProxyType({
        "constructor": POINTED,
        "label": "pointed bicharacter V4",
        "proposer": PROPOSAL.propose_pointed_bicharacter_symmetry_category,
        "route": POINTED.CONSTRUCTOR_ROUTE,
    }),
    BRAIDED_TY.PARAMETER_SCHEMA: MappingProxyType({
        "constructor": BRAIDED_TY,
        "label": "braided TY V4",
        "proposer": PROPOSAL.propose_braided_ty_v4_symmetry_category,
        "route": BRAIDED_TY.CONSTRUCTOR_ROUTE,
    }),
    POINTED_QUADRATIC.PARAMETER_SCHEMA: MappingProxyType({
        "constructor": POINTED_QUADRATIC,
        "label": "pointed quadratic-form V4",
        "proposer": PROPOSAL.propose_pointed_quadratic_v4_symmetry_category,
        "route": POINTED_QUADRATIC.CONSTRUCTOR_ROUTE,
    }),
})


class FiniteSymmetryCompleteScalarOutcomeRejected(ValueError):
    """The source parameter, materialization, campaign, or outcome changed."""


def _reject(message):
    raise FiniteSymmetryCompleteScalarOutcomeRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry bridge value is not exact JSON") from exc


def _content_id(body):
    return ID_PREFIX + _sha256(_DOMAIN + CI.canonical_bytes(body))


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry bridge schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _reference(artifact_id, artifact_schema, raw):
    try:
        return CONTRACT.artifact_reference(
            artifact_id, artifact_schema, raw)
    except (TypeError, ValueError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry bridge artifact reference is invalid") from exc


def _read_regular_raw(path, label):
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject(label + " is not one regular file")
        raw = path.read_bytes()
        after = path.lstat()
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except (OSError, TypeError, ValueError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            label + " is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject(label + " changed while read")
    return raw


def _read_exact(path, label):
    raw = _read_regular_raw(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _write_raw_new(path, raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " bytes are not frozen")
    try:
        with open(path, "xb", buffering=0) as handle:
            offset = 0
            while offset < len(raw):
                written = handle.write(raw[offset:])
                if not written:
                    _reject(label + " write made no progress")
                offset += written
            os.fsync(handle.fileno())
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            label + " could not be written") from exc
    return raw


def _write_new(path, document, label):
    return _write_raw_new(path, CI.canonical_bytes(document), label)


def _fsync_directory(path):
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _family(payload_schema):
    try:
        return _FAMILIES[payload_schema]
    except (KeyError, TypeError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry parameter family is unsupported") from exc


def _parse_source(candidate_raw, parameter_raw, root):
    try:
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
        parameter = CI.loads_exact_json(parameter_raw.decode("utf-8"))
        if (CI.canonical_bytes(candidate) != candidate_raw or
                CI.canonical_bytes(parameter) != parameter_raw):
            _reject("finite-symmetry source bytes are not canonical")
        CANDIDATE.validate_envelope(candidate, root=root)
        body = candidate["body"]
        payload = body["payload"]
        request = body["requested_claim"]
        family = _family(payload["payload_schema"])
        exact_parameter = family["constructor"].validate_parameter(parameter)
        parameter_reference, expected_raw = family[
            "constructor"].parameter_reference(exact_parameter)
        if (
                body["origin"]["coordinate_lane"] != "symmetry_coordinate" or
                payload["kind"] != "structured_ansatz" or
                payload["media_type"] != "application/json" or
                payload["object_coordinate_closure_assertion"] !=
                    "not_claimed" or
                request != {
                    "presentation_profile": "scalar@v1",
                    "blocking_profile": "braided_fusion_category",
                    "blocking_claims": ["object_existence"],
                    "optional_enrichment_profiles": [],
                } or
                payload["byte_length"] != len(parameter_raw) or
                payload["sha256"] != _sha256(parameter_raw) or
                expected_raw != parameter_raw):
            _reject("finite-symmetry source changed its proposal boundary")
        return {
            "candidate": candidate,
            "candidate_raw": candidate_raw,
            "parameter": exact_parameter,
            "parameter_raw": parameter_raw,
            "parameter_reference": parameter_reference,
            "family": family,
            "root": os.path.realpath(root),
        }
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry source candidate is invalid") from exc


def _load_source(source_candidate_file, source_root):
    try:
        path = Path(CANDIDATE._payload_path(
            source_root, source_candidate_file))
        candidate_raw = _read_regular_raw(
            path, "finite-symmetry source candidate")
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
        if CI.canonical_bytes(candidate) != candidate_raw:
            _reject("finite-symmetry source candidate is not canonical")
        parameter_path = Path(CANDIDATE._payload_path(
            source_root, candidate["body"]["payload"]["file"]))
        parameter_raw = _read_regular_raw(
            parameter_path, "finite-symmetry source parameter")
        return _parse_source(candidate_raw, parameter_raw, source_root)
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry source files could not be frozen") from exc


def _resolve(source):
    family = source["family"]
    try:
        batch = family["proposer"](
            source["candidate_raw"], root=source["root"],
            source_mode="source_blind_discovery")
        request = batch.request
        bundle = batch.bundle
        CONTRACT.validate_solver_proposal_bundle(bundle, request)
        if len(batch.proposal_ids) != 1:
            _reject("one finite-symmetry parameter did not produce one proposal")
        proposal_id = batch.proposal_ids[0]
        proposal_reference, spec_raw = batch.proposal(proposal_id)
        spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
        DBS.validate_spec_v3(spec)
        request_raw = CI.canonical_bytes(request)
        bundle_raw = CI.canonical_bytes(bundle)
        request_reference = CONTRACT.document_reference(request)
        bundle_reference = PROPOSAL._bundle_reference(bundle)
        proposal = bundle["body"]["proposals"]
        accounting = bundle["body"]["materialization_accounting"]
        if (
                request["body"]["solver_route_profile"] != family["route"] or
                request["body"]["source_mode"] != "source_blind_discovery" or
                request["body"]["presentation_profile"] !=
                    PROPOSAL.BRAIDED_PRESENTATION_PROFILE or
                bundle["body"]["execution_outcome"] != "COMPLETED" or
                accounting["raw_engine_candidates_seen"] != 1 or
                accounting["complete_presentations_materialized"] != 1 or
                accounting["distinct_complete_presentations"] != 1 or
                accounting["emitted_distinct_proposals"] != 1 or
                accounting["all_raw_candidate_dispositions_accounted"]
                    is not True or
                len(proposal) != 1 or
                proposal[0]["proposal_artifact"] != proposal_reference or
                proposal[0]["verification_state"] != "NOT_YET_VERIFIED" or
                proposal[0]["coordinate_closure"] !=
                    "solver_asserted_complete_unverified" or
                spec["indexing"] != "scalar@v1" or
                spec["unrecognised"] or
                CI.canonical_bytes(spec) != spec_raw):
            _reject("finite-symmetry proposal changed its complete-data contract")
        inventory = []
        for artifact_id in batch.artifact_ids:
            raw = batch.artifact_bytes(artifact_id)
            inventory.append({
                "artifact_id": artifact_id,
                "byte_count": len(raw),
                "sha256": _sha256(raw),
            })
        return {
            "request": request,
            "request_raw": request_raw,
            "request_reference": request_reference,
            "bundle": bundle,
            "bundle_raw": bundle_raw,
            "bundle_reference": bundle_reference,
            "proposal_reference": proposal_reference,
            "spec": spec,
            "spec_raw": spec_raw,
            "artifact_inventory": inventory,
        }
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError,
            PROPOSAL.ProposalAdapterRejected,
            PROPOSAL.ProposalAdapterUnavailable) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry proposal did not materialize exactly") from exc


def _source_replay(candidate_raw, parameter_raw):
    candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
    relative = candidate["body"]["payload"]["file"]
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        _reject("finite-symmetry source parameter path is unsafe")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-finite-symmetry-source-replay-") as temporary:
        root = Path(temporary)
        parameter_path = root.joinpath(*relative.split("/"))
        parameter_path.parent.mkdir(parents=True, exist_ok=True)
        _write_raw_new(
            parameter_path, parameter_raw,
            "finite-symmetry replay source parameter")
        source = _parse_source(candidate_raw, parameter_raw, temporary)
        resolved = _resolve(source)
    source.pop("root", None)
    return source, resolved


def _artifact_references(source, resolved, candidate, candidate_raw,
                         campaign, campaign_raw, outcome, outcome_raw):
    return {
        "source_candidate": _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"]),
        "source_parameter": _copy_exact(source["parameter_reference"]),
        "solver_request": _copy_exact(resolved["request_reference"]),
        "proposal_bundle": _copy_exact(resolved["bundle_reference"]),
        "proposal_artifact": _copy_exact(resolved["proposal_reference"]),
        "claimed_candidate": _reference(
            candidate["candidate_record_id"], CANDIDATE.SCHEMA, candidate_raw),
        "discovery_campaign": _reference(
            campaign["campaign_id"], CAMPAIGN.SCHEMA, campaign_raw),
        "retained_outcome": _reference(
            outcome["outcome_id"], OUTCOME.SCHEMA, outcome_raw),
    }


def _document(source, resolved, candidate, candidate_raw,
              campaign, campaign_raw, outcome, outcome_raw, reopened):
    terminal = reopened["disposition"] == (
        "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
    body = {
        "authority": AUTHORITY,
        "parameter_schema": source["parameter"]["schema"],
        "constructor_route": source["family"]["route"],
        "proposal_method_origin": _copy_exact(
            source["candidate"]["body"]["origin"]),
        "artifacts": _artifact_references(
            source, resolved, candidate, candidate_raw,
            campaign, campaign_raw, outcome, outcome_raw),
        "reconstructed_proposal_artifact_inventory": _copy_exact(
            resolved["artifact_inventory"]),
        "retained_outcome_disposition": reopened["disposition"],
        "braided_category_identity_id": reopened[
            "braided_category_identity_id"],
        "proposal_slot_count": 1,
        "complete_exact_nfr_materialized_count": 1,
        "completed_outcome_count": 1,
        "terminal_complete_verified_identity_count": 1 if terminal else 0,
        "unresolved_normal_return_count": 0 if terminal else 1,
        "all_submitted_slots_accounted": True,
        "proposal_method_origin_is_accounting_only": True,
        "no_verifier_invoked_before_shared_outcome_owner": True,
        "shared_outcome_owns_verifier_fresh_replay_logical_replay_and_identity":
            True,
        "complete_bridge_root_is_resume_input": False,
        "partial_step_reusable": False,
        "published_last_inside_atomic_bridge": True,
        "known_family_status_or_novelty_computed": False,
        "claim_selected_assurance_computed": False,
        "external_comparison_computed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "bridge_id": _content_id(body),
        "body": body,
    })


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry bridge document fails its strict schema") from exc
    body = document["body"]
    terminal = body["retained_outcome_disposition"] == (
        "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
    if (
            document["bridge_id"] != _content_id(body) or
            body["authority"] != AUTHORITY or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            body["proposal_slot_count"] != 1 or
            body["complete_exact_nfr_materialized_count"] != 1 or
            body["completed_outcome_count"] != 1 or
            body["terminal_complete_verified_identity_count"] !=
                (1 if terminal else 0) or
            body["unresolved_normal_return_count"] !=
                (0 if terminal else 1) or
            terminal != (body["braided_category_identity_id"] is not None) or
            [row["artifact_id"] for row in
             body["reconstructed_proposal_artifact_inventory"]] != sorted(
                 row["artifact_id"] for row in
                 body["reconstructed_proposal_artifact_inventory"])):
        _reject("finite-symmetry bridge identity or accounting changed")
    return document


def _topology(output):
    expected = {
        _SOURCE_CANDIDATE_FILE, _SOURCE_PARAMETER_FILE,
        _REQUEST_FILE, _BUNDLE_FILE, _SPEC_FILE, _CANDIDATE_FILE,
        _CAMPAIGN_FILE, _OUTCOME_DIRECTORY, _BRIDGE_FILE,
    }
    try:
        if output.is_symlink() or not output.is_dir():
            _reject("finite-symmetry bridge root is unavailable")
        if {path.name for path in output.iterdir()} != expected:
            _reject("finite-symmetry bridge root topology changed")
        outcome = output / _OUTCOME_DIRECTORY
        if outcome.is_symlink() or not outcome.is_dir():
            _reject("finite-symmetry retained outcome changed type")
        for name in expected - {_OUTCOME_DIRECTORY}:
            path = output / name
            info = path.lstat()
            if (path.is_symlink() or not stat.S_ISREG(info.st_mode) or
                    info.st_nlink != 1):
                _reject("finite-symmetry bridge leaf changed type")
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry bridge topology is unavailable") from exc


def _claimed_candidate(output, source, spec_raw):
    if _read_regular_raw(
            output / _SPEC_FILE,
            "finite-symmetry claimed exact spec") != spec_raw:
        _reject("finite-symmetry claimed exact spec changed")
    candidate = CANDIDATE.build_envelope(
        os.fspath(output), _SPEC_FILE, "claimed_exact_presentation",
        "application/json", DBS.SPEC_V3, "symmetry_coordinate",
        source["candidate"]["body"]["origin"]["producer_kind"],
        source["candidate"]["body"]["origin"]["producer_ruleset"],
        "scalar@v1", "braided_fusion_category", ["object_existence"])
    return candidate, CI.canonical_bytes(candidate)


def _summary(document, reopened):
    return {
        "bridge_id": document["bridge_id"],
        "source_candidate_record_id": document["body"]["artifacts"][
            "source_candidate"]["artifact_id"],
        "proposal_artifact_id": document["body"]["artifacts"][
            "proposal_artifact"]["artifact_id"],
        "claimed_candidate_record_id": document["body"]["artifacts"][
            "claimed_candidate"]["artifact_id"],
        "campaign_id": document["body"]["artifacts"][
            "discovery_campaign"]["artifact_id"],
        "outcome_id": reopened["outcome_id"],
        "disposition": reopened["disposition"],
        "braided_category_identity_id": reopened[
            "braided_category_identity_id"],
        "proposal_method_origin": _copy_exact(
            document["body"]["proposal_method_origin"]),
        "complete_exact_nfr_materialized": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _validate_core(output_directory, repo, reopened=None, *, operations=None):
    output = Path(output_directory).absolute()
    _topology(output)
    source_candidate_raw = _read_regular_raw(
        output / _SOURCE_CANDIDATE_FILE,
        "finite-symmetry archived source candidate")
    source_parameter_raw = _read_regular_raw(
        output / _SOURCE_PARAMETER_FILE,
        "finite-symmetry archived source parameter")
    source, resolved = _source_replay(
        source_candidate_raw, source_parameter_raw)
    request, request_raw = _read_exact(
        output / _REQUEST_FILE, "finite-symmetry solver request")
    bundle, bundle_raw = _read_exact(
        output / _BUNDLE_FILE, "finite-symmetry proposal bundle")
    spec, spec_raw = _read_exact(
        output / _SPEC_FILE, "finite-symmetry complete exact spec")
    if (
            request != resolved["request"] or
            request_raw != resolved["request_raw"] or
            bundle != resolved["bundle"] or
            bundle_raw != resolved["bundle_raw"] or
            spec != resolved["spec"] or
            spec_raw != resolved["spec_raw"]):
        _reject("finite-symmetry materialization changed on reopen")
    candidate, candidate_raw = _read_exact(
        output / _CANDIDATE_FILE,
        "finite-symmetry claimed candidate")
    expected_candidate, expected_candidate_raw = _claimed_candidate(
        output, source, spec_raw)
    if candidate != expected_candidate or candidate_raw != expected_candidate_raw:
        _reject("finite-symmetry claimed candidate changed")
    try:
        CANDIDATE.validate_envelope(candidate, root=os.fspath(output))
    except (OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry claimed candidate is invalid") from exc
    campaign, campaign_raw = _read_exact(
        output / _CAMPAIGN_FILE, "finite-symmetry discovery campaign")
    try:
        CAMPAIGN.validate_campaign(
            campaign, root=os.fspath(output), repo=repo)
        expected_campaign = CAMPAIGN.build_campaign(
            os.fspath(output), _CANDIDATE_FILE,
            campaign["body"]["code_snapshot"], repo=repo)
    except (OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry discovery campaign is invalid") from exc
    if campaign != expected_campaign:
        _reject("finite-symmetry discovery campaign changed")
    if reopened is None:
        if operations is None:
            _reject("finite-symmetry retained outcome reopen is unavailable")
        campaign_path = os.fspath(output / _CAMPAIGN_FILE)
        reopened = operations["outcome_reopen"](
            campaign_path, root=os.fspath(output),
            output_directory=os.fspath(output / _OUTCOME_DIRECTORY), repo=repo)
    if not isinstance(reopened, dict):
        _reject("finite-symmetry retained outcome reopen is invalid")
    outcome, outcome_raw = _read_exact(
        output / _OUTCOME_DIRECTORY / OUTCOME._OUTCOME_FILE,
        "finite-symmetry retained outcome")
    if (
            outcome.get("outcome_id") != reopened.get("outcome_id") or
            reopened.get("public_durable_reopen_passed") is not True):
        _reject("finite-symmetry retained outcome reopen changed")
    bridge, _bridge_raw = _read_exact(
        output / _BRIDGE_FILE, "finite-symmetry bridge join")
    expected_bridge = _document(
        source, resolved, candidate, candidate_raw,
        campaign, campaign_raw, outcome, outcome_raw, reopened)
    if bridge != expected_bridge:
        _reject("finite-symmetry bridge join changed")
    return _summary(bridge, reopened)


def _reopen_core(output_directory, repo, operations):
    return _validate_core(
        output_directory, repo, operations=operations)


def _fresh_target(output_directory, repo):
    try:
        direct, _resolved = OUTCOME.POSITIVE._unguarded_output_path(
            output_directory, repo, "finite-symmetry bridge output")
    except (OSError, TypeError, ValueError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry bridge output path is invalid") from exc
    target = Path(direct)
    parent = target.parent
    if (
            os.path.lexists(os.fspath(target)) or
            parent.is_symlink() or not parent.is_dir()):
        _reject("finite-symmetry bridge output must be one fresh path")
    return target


def _execute(source_candidate_file, source_root, output_directory, repo,
             environment, operations, *, _test_token=None):
    if _test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("finite-symmetry bridge operations are not production")
    source = _load_source(source_candidate_file, source_root)
    resolved = _resolve(source)
    target = _fresh_target(output_directory, repo)
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-finite-symmetry-outcome-",
        dir=os.fspath(target.parent)))
    try:
        _write_raw_new(
            staging / _SOURCE_CANDIDATE_FILE, source["candidate_raw"],
            "finite-symmetry archived source candidate")
        _write_raw_new(
            staging / _SOURCE_PARAMETER_FILE, source["parameter_raw"],
            "finite-symmetry archived source parameter")
        _write_raw_new(
            staging / _REQUEST_FILE, resolved["request_raw"],
            "finite-symmetry solver request")
        _write_raw_new(
            staging / _BUNDLE_FILE, resolved["bundle_raw"],
            "finite-symmetry proposal bundle")
        _write_raw_new(
            staging / _SPEC_FILE, resolved["spec_raw"],
            "finite-symmetry complete exact spec")
        candidate, candidate_raw = _claimed_candidate(
            staging, source, resolved["spec_raw"])
        _write_raw_new(
            staging / _CANDIDATE_FILE, candidate_raw,
            "finite-symmetry claimed candidate")
        snapshot = operations["code_snapshot"](repo)
        campaign = CAMPAIGN.build_campaign(
            os.fspath(staging), _CANDIDATE_FILE, snapshot, repo=repo)
        campaign_raw = _write_new(
            staging / _CAMPAIGN_FILE, campaign,
            "finite-symmetry discovery campaign")
        campaign_path = os.fspath(staging / _CAMPAIGN_FILE)
        returned = operations["outcome_run"](
            campaign_path, root=os.fspath(staging),
            output_directory=os.fspath(staging / _OUTCOME_DIRECTORY),
            repo=repo, environment=environment)
        if not isinstance(returned, dict):
            _reject("finite-symmetry outcome run returned an invalid summary")
        outcome, outcome_raw = _read_exact(
            staging / _OUTCOME_DIRECTORY / OUTCOME._OUTCOME_FILE,
            "new finite-symmetry retained outcome")
        if (
                outcome.get("outcome_id") != returned.get("outcome_id") or
                returned.get("public_durable_reopen_passed") is not True):
            _reject("finite-symmetry retained outcome identity changed")
        current = _load_source(source_candidate_file, source_root)
        if any(current[field] != source[field] for field in (
                "candidate_raw", "parameter_raw")):
            _reject("finite-symmetry source changed during execution")
        bridge = _document(
            source, resolved, candidate, candidate_raw,
            campaign, campaign_raw, outcome, outcome_raw, returned)
        _write_new(
            staging / _BRIDGE_FILE, bridge,
            "finite-symmetry bridge join")
        _fsync_directory(staging)
        _validate_core(staging, repo, returned)
        operations["replace"](os.fspath(staging), os.fspath(target))
        _fsync_directory(target.parent)
        return _reopen_core(target, repo, operations)
    except FiniteSymmetryCompleteScalarOutcomeRejected:
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompleteScalarOutcomeRejected(
            "finite-symmetry proposal did not reach one normal bridge outcome") \
            from exc
    finally:
        if staging.exists():
            operations["rmtree"](os.fspath(staging), ignore_errors=True)


_PRODUCTION_OPERATIONS = MappingProxyType({
    "code_snapshot": CAMPAIGN.current_code_snapshot,
    "outcome_run": OUTCOME.run_real,
    "outcome_reopen": OUTCOME.reopen,
    "mkdtemp": tempfile.mkdtemp,
    "replace": os.replace,
    "rmtree": shutil.rmtree,
})
_TEST_TOKEN = object()


def run_real(source_candidate_file, *, source_root, output_directory,
             repo=OUTCOME.POSITIVE.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("finite-symmetry bridge requires the current environment")
    return _execute(
        source_candidate_file, source_root, output_directory, repo,
        configured, _PRODUCTION_OPERATIONS)


def reopen(output_directory, *, repo=OUTCOME.POSITIVE.REPO):
    return _reopen_core(
        output_directory, repo, _PRODUCTION_OPERATIONS)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="retain one finite-symmetry proposal through shared outcome")
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--source-root")
    parser.add_argument("--source-candidate")
    parser.add_argument("--output")
    parser.add_argument("--repo", default=OUTCOME.POSITIVE.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "finite-symmetry complete scalar braided outcome: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not all((arguments.source_root, arguments.source_candidate,
                arguments.output)):
        parser.error(
            "--run-real requires source root, source candidate, and output")
    result = run_real(
        arguments.source_candidate, source_root=arguments.source_root,
        output_directory=arguments.output, repo=arguments.repo,
        environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
