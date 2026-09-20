#!/usr/bin/env python3
"""Retain one complete, exactly verified finite-symmetry category.

The input is one method-labelled, untrusted symmetry-parameter candidate.
Completion materializes complete N/F or N/F/R; qualified closed-object
verification can retain either proof. The compact category terminal currently
requires scalar N/F/R with exact SP2 identity; other proved profiles remain
identity-unsupported, not distinct search results. This module checks the
bindings and retains the terminal's complete proposal closure atomically.
Reopening v3 checks recorded evidence, not today's constructor or fresh algebra.
Historical v2 lacks those bytes and retains its original reconstruction check.

No partial output is reusable.  The result grants no family-exhaustion,
novelty, admission, release, writer, or product authority.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import time
from types import MappingProxyType

import jsonschema
from referencing import Registry, Resource

from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as COMPLETION_CONTRACT
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import files as EVIDENCE_FILES, category_contract as SPEC_CONTRACT
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import SCALAR, FUSION, BRAIDED
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import scalar_spec as SPEC


SCHEMA = "finite-symmetry-verified-category@v3-candidate"
LEGACY_SCHEMA = "finite-symmetry-verified-category@v2-candidate"
SUPPORTED_SCHEMAS = frozenset({SCHEMA, LEGACY_SCHEMA})
ID_PREFIX = "finite-symmetry-verified-category-sha256-"
AUTHORITY = (
    "one_finite_symmetry_parameter_completed_verified_and_identified_"
    "no_method_or_lifecycle_authority")
_DOMAINS = {
    SCHEMA: b"autoTQFT\0finite-symmetry-verified-category@v3\0",
    LEGACY_SCHEMA: b"autoTQFT\0finite-symmetry-verified-category@v2\0",
}
_PROTOTYPE = Path(__file__).resolve().parents[2]
DEFAULT_REPO = os.fspath(_PROTOTYPE.parent)
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "finite_symmetry_verified_category_v3_candidate.schema.json")
_LEGACY_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "finite_symmetry_verified_category_v2_candidate.schema.json")

_SOURCE_CANDIDATE_FILE = "SOURCE_CANDIDATE.json"
_SOURCE_PARAMETER_FILE = "SOURCE_PARAMETER.json"
_REQUEST_FILE = "SOLVER_REQUEST.json"
_BUNDLE_FILE = "PROPOSAL_BUNDLE.json"
_SPEC_FILE = "SPEC.json"
_RECEIPT_FILE = "VERIFICATION_RECEIPT.json"
_VERIFIER_KERNEL_FILE = "VERIFICATION_KERNEL.json"
_IDENTITY_KERNEL_FILE = "IDENTITY_KERNEL.json"
RESULT_FILE = "RESULT.json"
_ARTIFACT_FILES = {
    "source_candidate": _SOURCE_CANDIDATE_FILE,
    "source_parameter": _SOURCE_PARAMETER_FILE,
    "solver_request": _REQUEST_FILE,
    "proposal_bundle": _BUNDLE_FILE,
    "complete_presentation": _SPEC_FILE,
    "verification_receipt": _RECEIPT_FILE,
    "verification_kernel": _VERIFIER_KERNEL_FILE,
    "identity_kernel": _IDENTITY_KERNEL_FILE,
}
_FILES = set(_ARTIFACT_FILES.values()) | {RESULT_FILE}

_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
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


class FiniteSymmetryVerifiedCategoryRejected(ValueError):
    """The source, completion, proof, identity, or exact join changed."""

    receipt_outcome = None
    execution = None


def _reject(message):
    raise FiniteSymmetryVerifiedCategoryRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    try:
        return CI.copy_exact(value)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry evidence value is not exact JSON") from exc


def _content_id(body, schema=SCHEMA):
    return ID_PREFIX + _sha256(_DOMAINS[schema] + CI.canonical_bytes(body))


@functools.lru_cache(maxsize=2)
def _schema_validator(schema_name=SCHEMA):
    try:
        legacy = CI.loads_exact_json(
            _LEGACY_SCHEMA_PATH.read_text(encoding="utf-8"))
        schema = (legacy if schema_name == LEGACY_SCHEMA else
                  CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8")))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result schema is unavailable") from exc
    registry = Registry().with_resource(
        legacy["$id"], Resource.from_contents(legacy))
    return jsonschema.Draft202012Validator(schema, registry=registry)


def _reference(artifact_id, artifact_schema, raw):
    try:
        return REFERENCE.build(artifact_id, artifact_schema, raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry artifact reference is invalid") from exc


def _read_regular(path, label):
    path = Path(path)
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject(label + " is not one regular leaf")
        raw = path.read_bytes()
        after = path.lstat()
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            label + " could not be read") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject(label + " changed while it was read")
    return raw


def _read_exact(path, label):
    raw = _read_regular(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _write(path, raw, label):
    try:
        return EVIDENCE_FILES.write_bytes_new(path, raw)
    except (OSError, TypeError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            label + " could not be written") from exc


def _write_document(path, document, label):
    return _write(path, CI.canonical_bytes(document), label)


def _flush(path):
    try:
        EVIDENCE_FILES.fsync_directory(path)
    except OSError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry evidence directory could not be flushed") from exc


def _emit_progress(phase, state, message):
    event = {
        "schema": _PROGRESS_SCHEMA,
        "lane": "finite_symmetry_verified_category",
        "context": "ONE_COMPLETE_CATEGORY",
        "phase": phase,
        "unit_kind": "CATEGORY_STAGE",
        "unit_id": "candidate",
        "unit_ordinal": 1,
        "unit_count": 1,
        "state": state,
        "message": message,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    try:
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observed(phase, label, function, /, *args, **kwargs):
    _emit_progress(phase, "STARTED", label + " entered")
    started = time.monotonic()
    try:
        result = function(*args, **kwargs)
    except Exception:
        _emit_progress(
            phase, "FAILED", "%s failed; elapsed_seconds=%.3f" %
            (label, time.monotonic() - started))
        raise
    _emit_progress(
        phase, "RETURNED", "%s returned; elapsed_seconds=%.3f" %
        (label, time.monotonic() - started))
    return result


def resolve_output_path(path, repo, label):
    """Public evidence-output boundary shared by campaign callers."""
    return EVIDENCE_FILES.resolve_output_path(path, repo, label)


def _family(payload_schema):
    try:
        return COMPLETION.FAMILIES[payload_schema]
    except (KeyError, TypeError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry parameter family is unsupported") from exc


def _parse_source(candidate_raw, parameter_raw):
    try:
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
        if CI.canonical_bytes(candidate) != candidate_raw:
            _reject("finite-symmetry source bytes are not canonical")
        # The source reader or retained evidence boundary already froze these
        # bytes. Validate this exact input, not a second filesystem reading.
        candidate, parameter, parameter_raw = CANDIDATE.load_parameter_candidate(
            candidate, parameter_raw=parameter_raw)
        body = candidate["body"]
        payload = body["payload"]
        family = _family(payload["payload_schema"])
        parameter_reference, expected_raw = family[
            "constructor"].parameter_reference(parameter)
        if (
                body["origin"]["coordinate_lane"] != "symmetry_coordinate" or
                expected_raw != parameter_raw):
            _reject("finite-symmetry source changed its proposal boundary")
        return {
            "candidate": candidate,
            "candidate_raw": candidate_raw,
            "parameter": parameter,
            "parameter_raw": parameter_raw,
            "parameter_reference": parameter_reference,
            "family": family,
        }
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry source candidate is invalid") from exc


def _load_source(source_candidate_file, source_root):
    try:
        candidate_path = Path(CANDIDATE.resolve_file(
            source_root, source_candidate_file))
        candidate_raw = _read_regular(
            candidate_path, "finite-symmetry source candidate")
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
        parameter_path = Path(CANDIDATE.resolve_file(
            source_root, candidate["body"]["payload"]["file"]))
        parameter_raw = _read_regular(
            parameter_path, "finite-symmetry source parameter")
        return _parse_source(candidate_raw, parameter_raw)
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry source files could not be frozen") from exc


def _resolve(source):
    try:
        batch = COMPLETION.complete_candidate(
            source["candidate_raw"], parameter_raw=source["parameter_raw"],
            source_mode="source_blind_discovery")
        if len(batch.proposal_ids) != 1:
            _reject("one finite-symmetry parameter did not produce one proposal")
        proposal_id = batch.proposal_ids[0]
        _reference, spec_raw = batch.proposal(proposal_id)
        resolved = _closed_proposal(
            source, batch.request, batch.bundle, spec_raw, batch.artifact_bytes)
        if tuple(row["artifact_id"] for row in resolved[
                "artifact_inventory"]) != batch.artifact_ids:
            _reject("finite-symmetry completion contains unbound artifacts")
        return {**resolved, "batch": batch, "proposal_id": proposal_id}
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError,
            COMPLETION.FiniteSymmetryCompletionUnavailable) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry proposal did not materialize exactly") from exc


def _closed_proposal(source, request, bundle, spec_raw, read_artifact):
    """Validate complete recorded proposal accounting, not family mathematics.

    The constructor is untrusted. Its recorded output is bound to the source
    and to the separately proved complete spec; a hash is not a fresh proof.
    This same check runs before verification and when reading closed evidence.
    """
    try:
        artifacts = {}

        def read(reference):
            raw = read_artifact(reference["artifact_id"])
            COMPLETION_CONTRACT.validate_artifact_bytes(reference, raw, "proposal")
            prior = artifacts.setdefault(reference["artifact_id"], raw)
            if prior != raw:
                _reject("one proposal artifact changed during validation")
            return raw

        COMPLETION_CONTRACT.validate_bundle(bundle, request)
        inputs = request["body"]["input_artifacts"]
        constructor = source["family"]["constructor"]
        presentation_profile = getattr(constructor, "PRESENTATION_PROFILE", COMPLETION.BRAIDED_PRESENTATION_PROFILE)
        braided = presentation_profile == COMPLETION.BRAIDED_PRESENTATION_PROFILE
        candidate_reference = _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"])
        if (len(inputs) != 4 or inputs[:2] != [
                candidate_reference, source["parameter_reference"]] or
                inputs[2]["artifact_schema"] != constructor.STRATUM_SCHEMA or
                inputs[3]["artifact_schema"] != constructor.RULESET_SCHEMA):
            _reject("finite-symmetry recorded inputs changed")
        expected_request = COMPLETION_CONTRACT.build_request(
            "braided-fusion-category-validity@v1" if braided else "fusion-category-validity@v1",
            presentation_profile, inputs,
            source["parameter_reference"], source["family"]["route"],
            "no-equivalence-claim@v1", "source_blind_discovery")
        if request != expected_request:
            _reject("finite-symmetry recorded request changed")
        spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
        if constructor in (COMPLETION.PRESENTED_FUSION, COMPLETION.PRESENTED_BRAIDED):
            SPEC_CONTRACT.validate_complete_spec_v3(spec, braided=braided)
        else:
            SPEC.validate_complete(spec)
        proposal_reference = COMPLETION_CONTRACT.presentation_reference(
            spec_raw, presentation_profile)
        proposal_rows = bundle["body"]["proposals"]
        accounting = bundle["body"]["materialization_accounting"]
        if (
                bundle["body"]["execution_outcome"] != "COMPLETED" or
                accounting["raw_engine_candidates_seen"] != 1 or
                accounting["complete_presentations_materialized"] != 1 or
                accounting["distinct_complete_presentations"] != 1 or
                accounting["emitted_distinct_proposals"] != 1 or
                accounting["all_raw_candidate_dispositions_accounted"]
                    is not True or
                len(proposal_rows) != 1 or
                proposal_rows[0]["proposal_artifact"] != proposal_reference or
                proposal_rows[0]["verification_state"] != "NOT_YET_VERIFIED" or
                proposal_rows[0]["coordinate_closure"] !=
                    "solver_asserted_complete_unverified" or
                spec["unrecognised"] or
                CI.canonical_bytes(spec) != spec_raw):
            _reject("finite-symmetry completion changed its exact contract")
        origin_id, = proposal_rows[0]["origin_ids"]
        origin_raw = read_artifact(origin_id)
        origin = CI.loads_exact_json(origin_raw.decode("utf-8"))
        producer, = origin["body"]["producer_artifacts"]
        raw_origin_id = origin["body"]["raw_origin_id"]
        expected_origin = COMPLETION_CONTRACT.build_origin(
            "symmetry_coordinates", source["family"]["route"],
            "source_blind_discovery", inputs, [producer], raw_origin_id,
            1, proposal_reference)
        if (origin != expected_origin or origin["origin_id"] != origin_id or
                not raw_origin_id.startswith(
                    source["candidate"]["candidate_record_id"] + "/") or
                CI.canonical_bytes(origin) != origin_raw or
                producer["artifact_schema"] != constructor.CONSTRUCTION_SCHEMA):
            _reject("finite-symmetry recorded origin changed")
        read(_reference(origin_id, COMPLETION_CONTRACT.ORIGIN_SCHEMA, origin_raw))
        construction_raw = read(producer)
        construction = CI.loads_exact_json(construction_raw.decode("utf-8"))
        body = construction["body"]
        if (CI.canonical_bytes(construction) != construction_raw or
                construction["schema"] != producer["artifact_schema"] or
                construction["construction_id"] != producer["artifact_id"] or
                body["parameter"] != inputs[1] or body["stratum"] != inputs[2] or
                body["ruleset"] != inputs[3] or
                body["constructor_route"] != source["family"]["route"] or
                body["spec"] != spec or body["scientific_verdict"] != "NONE" or
                body["coordinate_closure"] !=
                    "complete-exact-%s-materialized-unverified" % ("nfr" if braided else "nf")):
            _reject("finite-symmetry recorded construction join changed")
        request_reference = COMPLETION_CONTRACT.document_reference(request)
        bundle_reference = COMPLETION_CONTRACT.bundle_reference(bundle, request)
        for reference, raw in (
                (candidate_reference, source["candidate_raw"]),
                (inputs[1], source["parameter_raw"]),
                (request_reference, CI.canonical_bytes(request)),
                (bundle_reference, CI.canonical_bytes(bundle)),
                (proposal_reference, spec_raw)):
            if read(reference) != raw:
                _reject("finite-symmetry recorded proposal bytes changed")
        for reference in inputs[2:]:
            read(reference)
        return {
            "request": request,
            "request_raw": CI.canonical_bytes(request),
            "request_reference": request_reference,
            "bundle": bundle,
            "bundle_raw": CI.canonical_bytes(bundle),
            "bundle_reference": bundle_reference,
            "proposal_reference": proposal_reference,
            "spec": spec,
            "spec_raw": spec_raw,
            "artifact_inventory": [{
                "artifact_id": artifact_id, "byte_count": len(raw),
                "sha256": _sha256(raw),
            } for artifact_id, raw in sorted(artifacts.items())],
        }
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (AttributeError, KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry recorded proposal closure is invalid") from exc


def _source_replay(candidate_raw, parameter_raw):
    """Historical v2 only: missing retained bytes cannot be invented on read."""
    source = _parse_source(candidate_raw, parameter_raw)
    resolved = _resolve(source)
    resolved.pop("batch")
    resolved.pop("proposal_id")
    return source, resolved


def _identity_reference(kernel, raw):
    return _reference(
        "finite-symmetry-identity-kernel-sha256-" + _sha256(raw),
        IDENTITY.KERNEL_SCHEMA, raw)


def _artifacts(source, resolved, proof, identity_kernel, identity_raw):
    return {
        "source_candidate": _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"]),
        "source_parameter": _copy_exact(source["parameter_reference"]),
        "solver_request": _copy_exact(resolved["request_reference"]),
        "proposal_bundle": _copy_exact(resolved["bundle_reference"]),
        "complete_presentation": _copy_exact(resolved["proposal_reference"]),
        "verification_receipt": _reference(
            proof["receipt"]["receipt_id"], RECEIPT.SCHEMA,
            proof["receipt_raw"]),
        "verification_kernel": _copy_exact(proof["kernel_reference"]),
        "identity_kernel": _identity_reference(identity_kernel, identity_raw),
    }


def _document(source, resolved, proof, identity_kernel, identity_raw, *,
              schema=SCHEMA):
    body = {
        "authority": AUTHORITY,
        "parameter_schema": source["parameter"]["schema"],
        "constructor_route": source["family"]["route"],
        "proposal_method_origin": _copy_exact(
            source["candidate"]["body"]["origin"]),
        "artifacts": _artifacts(
            source, resolved, proof, identity_kernel, identity_raw),
        "proposal_artifact_inventory": _copy_exact(
            resolved["artifact_inventory"]),
        "braided_category_identity": _copy_exact(
            identity_kernel["semantic_subject"]),
        "proposal_slot_count": 1,
        "complete_exact_nfr_materialized_count": 1,
        "verified_category_count": 1,
        "all_submitted_slots_accounted": True,
        "proposal_method_origin_is_accounting_only": True,
        "qualified_exact_verification_proved": True,
        "verifier_selected_unknown_coordinates": False,
        "verifier_invoked_solver": False,
        "identity_domain_lattice_and_envelope_validated_against_complete_spec":
            True,
        "scalar_sp2_identity_established": True,
        "complete_result_is_resume_input": False,
        "partial_step_reusable": False,
        "published_last_inside_atomic_result": True,
        "known_family_status_or_novelty_computed": False,
        "claim_selected_assurance_computed": False,
        "external_comparison_computed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_document({
        "schema": schema,
        "result_id": _content_id(body, schema),
        "body": body,
    })


def validate_document(document):
    if not isinstance(document, dict) or document.get("schema") not in SUPPORTED_SCHEMAS:
        _reject("finite-symmetry result has an unsupported schema")
    try:
        _schema_validator(document["schema"]).validate(document)
    except jsonschema.ValidationError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result fails its strict schema") from exc
    body = document["body"]
    inventory_ids = [row["artifact_id"] for row in body["proposal_artifact_inventory"]]
    if (document["result_id"] != _content_id(body, document["schema"]) or
            body["authority"] != AUTHORITY or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            inventory_ids != sorted(set(inventory_ids))):
        _reject("finite-symmetry result identity or accounting changed")
    return document


def _sidecars(document):
    if document["schema"] == LEGACY_SCHEMA:
        return {}
    named = {reference["artifact_id"] for reference in
             document["body"]["artifacts"].values()}
    return {row["artifact_id"]: row["sha256"] + ".bin"
            for row in document["body"]["proposal_artifact_inventory"]
            if row["artifact_id"] not in named}


def _topology(output, document):
    try:
        if output.is_symlink() or not output.is_dir():
            _reject("finite-symmetry result root is unavailable")
        if {path.name for path in output.iterdir()} != _FILES | set(_sidecars(document).values()):
            _reject("finite-symmetry result topology changed")
        for path in output.iterdir():
            info = path.lstat()
            if (path.is_symlink() or not stat.S_ISREG(info.st_mode) or
                    info.st_nlink != 1):
                _reject("finite-symmetry result leaf changed type")
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result topology is unavailable") from exc


def _summary(document):
    identity = document["body"]["braided_category_identity"]
    return {
        "result_id": document["result_id"],
        "source_candidate_record_id": document["body"]["artifacts"][
            "source_candidate"]["artifact_id"],
        "proposal_artifact_id": document["body"]["artifacts"][
            "complete_presentation"]["artifact_id"],
        "verification_receipt_id": document["body"]["artifacts"][
            "verification_receipt"]["artifact_id"],
        "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY",
        "braided_category_identity_id": identity["id"],
        "proposal_method_origin": _copy_exact(
            document["body"]["proposal_method_origin"]),
        "complete_exact_nfr_materialized": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def reopen(output_directory, *, repo=DEFAULT_REPO):
    """Validate the complete recorded result without rerunning its producer."""
    del repo
    return _summary(_read_retained_result(output_directory)[0])


def _read_retained_result(output_directory):
    """One fresh, complete evidence transaction shared by both public views."""
    output = Path(output_directory).absolute()
    result, result_raw = _read_exact(
        output / RESULT_FILE, "stored finite-symmetry result")
    validate_document(result)
    _topology(output, result)
    candidate_raw = _read_regular(
        output / _SOURCE_CANDIDATE_FILE, "archived source candidate")
    parameter_raw = _read_regular(
        output / _SOURCE_PARAMETER_FILE, "archived source parameter")
    request, request_raw = _read_exact(
        output / _REQUEST_FILE, "stored solver request")
    bundle, bundle_raw = _read_exact(
        output / _BUNDLE_FILE, "stored proposal bundle")
    spec, spec_raw = _read_exact(output / _SPEC_FILE, "stored complete spec")
    if result["schema"] == LEGACY_SCHEMA:
        source, resolved = _source_replay(candidate_raw, parameter_raw)
        if (request_raw != resolved["request_raw"] or
                bundle_raw != resolved["bundle_raw"] or
                spec_raw != resolved["spec_raw"]):
            _reject("historical finite-symmetry completion changed on reopen")
    else:
        source = _parse_source(candidate_raw, parameter_raw)
        references = result["body"]["artifacts"]
        core = {references[name]["artifact_id"]: raw for name, raw in (
            ("source_candidate", candidate_raw),
            ("source_parameter", parameter_raw),
            ("solver_request", request_raw), ("proposal_bundle", bundle_raw),
            ("complete_presentation", spec_raw))}
        sidecars = _sidecars(result)

        def read_artifact(artifact_id):
            if artifact_id in core:
                return core[artifact_id]
            return _read_regular(
                output / sidecars[artifact_id], "retained proposal artifact")

        resolved = _closed_proposal(
            source, request, bundle, spec_raw, read_artifact)
    receipt_raw = _read_regular(
        output / _RECEIPT_FILE, "stored verification receipt")
    verifier_kernel_raw = _read_regular(
        output / _VERIFIER_KERNEL_FILE, "stored verification kernel")
    try:
        proof = _proved_proof(
            resolved["proposal_reference"], receipt_raw,
            verifier_kernel_raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "stored finite-symmetry verification proof is invalid") from exc
    identity_kernel, identity_raw = _read_exact(
        output / _IDENTITY_KERNEL_FILE, "stored identity kernel")
    try:
        IDENTITY.validate_complete_scalar_braided_identity_kernel(spec_raw, identity_kernel)
    except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "stored finite-symmetry identity proof is invalid") from exc
    expected = _document(
        source, resolved, proof, identity_kernel, identity_raw,
        schema=result["schema"])
    if result != expected:
        _reject("finite-symmetry result join changed")
    return result, result_raw, candidate_raw, parameter_raw, spec_raw


def inspect_presented_proof(output_directory, candidate_raw, *, parameter_root):
    """Join a supplied complete presentation to its original positive proof.

    This reads recorded bytes, not a constructor or fresh algebra. A different
    construction family returns None: its proposal needs its own construction
    join. A positive proof supplies neither category identity nor a method
    theorem; callers separately bind their experiment/version/receipt records.
    """
    candidate = CI.loads_canonical_document(candidate_raw, "source candidate")
    _, parameter, _ = CANDIDATE.load_parameter_candidate(candidate, root=parameter_root)
    constructor = next((p for p in (SCALAR, FUSION, BRAIDED)
                        if p.PARAMETER_SCHEMA == parameter.get("schema")), None)
    if constructor is None:
        return None
    execution = CLOSED.reopen_closed_execution(output_directory)
    receipt = execution.receipt
    proof, body = receipt["body"], parameter["body"]
    profile = "braided_fusion_category" if constructor.braided else "fusion_category"
    if proof["outcome"] != "PROVED":
        _reject("presented candidate requires a complete positive proof")
    if (body.get("requested_output") != constructor.PRESENTATION_PROFILE or
            proof["subject"]["artifact_schema"] != constructor.PRESENTATION_PROFILE or
            proof["proposition_profile"] != CLOSED.PROPOSITION_PROFILES[profile] or
            execution.artifact_bytes(proof["subject"]["artifact_id"]) != CI.canonical_bytes(body.get("spec"))):
        _reject("Presented candidate and complete proof do not bind the same data and profile.")
    return {"source_candidate": candidate, "source_parameter": parameter, "execution": execution,
            "receipt": receipt, "receipt_reference": RECEIPT.document_reference(receipt)}


def inspect_retained_result(output_directory, reopened=None):
    """Validate and expose one complete recorded result in a single read.

    The optional prior summary is a comparison hint, never proof authority.
    Each call freshly checks all recorded proof/identity joins. Callers need
    not first call ``reopen``; no result or current-code state is cached.
    """
    result, result_raw, candidate_raw, parameter_raw, spec_raw = (
        _read_retained_result(output_directory))
    output = Path(output_directory).absolute()
    if reopened is not None and (not isinstance(reopened, dict) or
            reopened.get("public_durable_reopen_passed") is not True or
            reopened.get("result_id") != result["result_id"] or
            reopened.get("braided_category_identity_id") !=
                result["body"]["braided_category_identity"]["id"]):
        _reject("finite-symmetry retained result binding changed")
    references = result["body"]["artifacts"]
    return {
        "source_parameter_raw": parameter_raw,
        "source_candidate_raw": candidate_raw,
        "complete_spec_raw": spec_raw,
        "parameter_reference": _copy_exact(references["source_parameter"]),
        "candidate_reference": _copy_exact(references["source_candidate"]),
        "complete_presentation_reference": _copy_exact(references["complete_presentation"]),
        "result": _copy_exact(result),
        "result_reference": _reference(result["result_id"], result["schema"], result_raw),
        "construction_artifacts": _construction_artifacts(output, result),
    }


def _read_retained_artifact(output, result, reference):
    """Resolve only recorded members; a reference never supplies a path."""
    try:
        REFERENCE.validate(reference)
        if result["schema"] != SCHEMA:
            _reject("construction-artifact reading requires retained v3; no legacy replay")
        named = {ref["artifact_id"]: (ref, _ARTIFACT_FILES[role])
                 for role, ref in result["body"]["artifacts"].items()}
        artifact_id = reference["artifact_id"]
        if artifact_id == result["result_id"]:
            named[artifact_id] = (_reference(
                artifact_id, result["schema"], CI.canonical_bytes(result)), RESULT_FILE)
        if artifact_id in named:
            expected, filename = named[artifact_id]
            if reference != expected:
                _reject("retained artifact reference changed")
        else:
            inventory = {row["artifact_id"]: row
                         for row in result["body"]["proposal_artifact_inventory"]}
            row = inventory[artifact_id]
            if any(reference[key] != row[key] for key in ("sha256", "byte_count")):
                _reject("retained artifact inventory binding changed")
            filename = _sidecars(result)[artifact_id]
        document, raw = _read_exact(output / filename, "retained artifact")
        # The complete-presentation reference carries its mathematical profile,
        # while its JSON document uses spec@v3. Preserve both existing types.
        document_schema = (SPEC.SCHEMA if artifact_id == result["body"]["artifacts"][
            "complete_presentation"]["artifact_id"] else reference["artifact_schema"])
        if (document.get("schema") != document_schema or
                _reference(artifact_id, reference["artifact_schema"], raw) != reference):
            _reject("retained artifact bytes or schema changed")
        return document, raw
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "artifact is not an available recorded member") from exc


def read_retained_artifact(output_directory, reference):
    """Read one exact recorded v3 member; see ``read_retained_artifacts``."""
    return read_retained_artifacts(output_directory, [reference])[0]


def read_retained_artifacts(output_directory, references):
    """Read ordered recorded v3 members through one fresh directory check.

    Use reopen/inspect first for category qualification. This operation checks
    membership and byte bindings only, not category validity or a new theorem.
    Every requested occurrence is checked; duplicates and order are preserved.
    The parsed terminal is local to this call, not a cache or proof authority.
    References nested in rulesets are not automatically archived dependencies.
    Historical v2 is unsupported here; its existing reader is unchanged.
    """
    output = Path(output_directory).absolute()
    result, _raw = _read_exact(output / RESULT_FILE, "stored finite-symmetry result")
    validate_document(result)
    _topology(output, result)
    if result["schema"] != SCHEMA:
        _reject("construction-artifact reading requires retained v3; no legacy replay")
    return [_read_retained_artifact(output, result, reference)[1]
            for reference in references]


def _construction_artifacts(output, result):
    if result["schema"] == LEGACY_SCHEMA:
        return {"availability": "not_retained_in_v2", "references": {},
                "provenance_only": []}
    try:
        def read(reference):
            return _read_retained_artifact(output, result, reference)[0]

        artifacts = result["body"]["artifacts"]
        request, bundle = (read(artifacts[role])
                           for role in ("solver_request", "proposal_bundle"))
        origin_id, = bundle["body"]["proposals"][0]["origin_ids"]
        origin, raw = _read_exact(output / _sidecars(result)[origin_id], "retained origin")
        origin_reference = _reference(origin_id, COMPLETION_CONTRACT.ORIGIN_SCHEMA, raw)
        construction, = origin["body"]["producer_artifacts"]
        references = dict(stratum=request["body"]["input_artifacts"][2],
                          ruleset=request["body"]["input_artifacts"][3],
                          origin=origin_reference, construction=construction)
        records = {role: read(ref) for role, ref in references.items()}
        # These source references are provenance, not promises that the task or
        # retained result contains executable source files. Never open them.
        provenance = records["ruleset"]["body"].get("components", [])
        for component in provenance:
            REFERENCE.validate(component["artifact"])
        return {"availability": "retained_v3", "references": _copy_exact(references),
                "provenance_only": _copy_exact(provenance)}
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "retained construction references are invalid") from exc


def _fresh_target(path, repo):
    try:
        direct, _resolved = resolve_output_path(
            path, repo, "finite-symmetry verified-category output")
    except (OSError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry output path is invalid") from exc
    target = Path(direct)
    if (os.path.lexists(os.fspath(target)) or target.parent.is_symlink() or
            not target.parent.is_dir()):
        _reject("finite-symmetry output must be one fresh path")
    return target


def _proved_proof(reference, receipt_raw, kernel_raw, *, categorical_profile="braided_fusion_category", scalar_only=True):
    """Require the complete generic proof for this exact presentation/profile."""
    try:
        proof = CLOSED.validate_proof(
            receipt_raw, kernel_raw, categorical_profile, scalar_only=scalar_only)
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected("complete verification proof is invalid") from exc
    body = proof["receipt"]["body"]
    if body["subject"] != reference:
        _reject("complete verification proof binds a different subject")
    if body["outcome"] != "PROVED":
        failure = FiniteSymmetryVerifiedCategoryRejected(
            "complete presentation was not exactly proved (receipt outcome %s)" % body["outcome"])
        failure.receipt_outcome = body["outcome"]
        failure.stage_reached = "verification"
        raise failure
    return proof


def _production_verify(batch, proposal_id, reference, environment):
    subject, raw = batch.proposal(proposal_id)
    if subject != reference:
        _reject("complete verification subject differs from the resolved proposal")
    categorical_profile = {value: key for key, value in CLOSED.PROPOSITION_PROFILES.items()}[
        batch.request["body"]["target_profile"]]
    scalar_only = (categorical_profile == "braided_fusion_category" and
                   CI.loads_canonical_document(raw)["indexing"] == "scalar@v1")
    execution = CLOSED.execute_closed_presentation(
        subject, raw, categorical_profile, environment=environment, scalar_only=scalar_only)
    if not isinstance(execution, CLOSED.ClosedObjectExecution):
        _reject("complete verifier returned an untyped execution")
    receipt = execution.receipt
    kernel = RECEIPT.recorded_kernel(receipt, execution.artifact_bytes, schema=CLOSED.KERNEL_SCHEMA)
    try:
        proof = _proved_proof(reference, CI.canonical_bytes(receipt), CI.canonical_bytes(kernel),
                              categorical_profile=categorical_profile, scalar_only=scalar_only)
    except FiniteSymmetryVerifiedCategoryRejected as exc:
        if exc.receipt_outcome is not None:
            exc.execution = execution
        raise
    return dict(proof, execution=execution)


def run_real(source_candidate_file, *, source_root, output_directory,
             repo=DEFAULT_REPO, environment=None, verification_output_directory=None):
    """Complete one proposal, optionally preserving its full verification.

    The optional fresh, separate directory receives the same execution's
    source/runtime artifacts through the existing closed-object writer. No
    verification is repeated and the compact category result is unchanged.
    A completed proof can remain if a later identity step fails. A matching
    negative or operational verifier result is also retained before rejection;
    neither it nor a positive proof alone establishes successful search.
    """
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("finite-symmetry verification requires the current environment")
    target = _fresh_target(output_directory, repo)
    proof_target = (None if verification_output_directory is None else
                    _fresh_target(verification_output_directory, repo))
    if proof_target is not None and proof_target.resolve() == target.resolve():
        _reject("category and complete verification outputs must be separate")
    source = _load_source(source_candidate_file, source_root)
    resolved = _observed(
        "EXACT_COMPLETION", "deterministic complete N/F or N/F/R materialization",
        _resolve, source)
    staging = Path(tempfile.mkdtemp(
        prefix=".autotqft-finite-symmetry-v3-",
        dir=os.fspath(target.parent)))
    stage = "verification"
    try:
        try:
            proof = _observed(
                "QUALIFIED_EXACT_VERIFICATION", "closed-presentation verifier",
                _production_verify, resolved["batch"],
                resolved["proposal_id"], resolved["proposal_reference"],
                configured)
        except FiniteSymmetryVerifiedCategoryRejected as exc:
            # Only a fully bound execution crosses this boundary. A malformed
            # or wrong-subject receipt has no execution to preserve as a verdict.
            if proof_target is not None and exc.execution is not None:
                stage = "retention"
                _observed("RETAIN_COMPLETE_VERIFICATION", "complete verification evidence",
                          CLOSED.persist_closed_execution, exc.execution, proof_target)
                stage = "verification"
            raise
        execution = proof["execution"] if proof_target is not None else None
        if proof_target is not None:
            if (not isinstance(execution, CLOSED.ClosedObjectExecution) or
                    CI.canonical_bytes(execution.receipt) != proof["receipt_raw"]):
                _reject("complete verification output changed its category proof")
            stage = "retention"
            _observed("RETAIN_COMPLETE_VERIFICATION", "complete verification evidence",
                      CLOSED.persist_closed_execution, execution, proof_target)
        stage = "identity"
        if (resolved["spec"]["indexing"] != "scalar@v1" or
                resolved["request"]["body"]["presentation_profile"] != COMPLETION.BRAIDED_PRESENTATION_PROFILE):
            # The complete proof is retained above. Do not relabel a fusion
            # proof as braided, invent a GL class, or count it as a distinct
            # search terminal. General matrix receiving is a separate consumer.
            _reject("retained identity terminal for this complete presentation profile is unsupported")
        identity_kernel = _observed(
            "SP2_IDENTITY", "exact SP2 identity",
            IDENTITY.compute_complete_scalar_braided_identity_kernel,
            resolved["spec_raw"], configured)
        # Construction checks its output; the retained-data boundary below
        # checks the complete serialized proof before publication.
        stage = "retention"
        identity_raw = CI.canonical_bytes(identity_kernel)
        for name, raw, label in (
                (_SOURCE_CANDIDATE_FILE, source["candidate_raw"],
                 "source candidate"),
                (_SOURCE_PARAMETER_FILE, source["parameter_raw"],
                 "source parameter"),
                (_REQUEST_FILE, resolved["request_raw"], "solver request"),
                (_BUNDLE_FILE, resolved["bundle_raw"], "proposal bundle"),
                (_SPEC_FILE, resolved["spec_raw"], "complete presentation"),
                (_RECEIPT_FILE, proof["receipt_raw"], "verification receipt"),
                (_VERIFIER_KERNEL_FILE, proof["kernel_raw"],
                 "verification kernel"),
                (_IDENTITY_KERNEL_FILE, identity_raw, "identity kernel")):
            _write(staging / name, raw, label)
        result = _document(
            source, resolved, proof, identity_kernel, identity_raw)
        for artifact_id, name in _sidecars(result).items():
            raw = resolved["batch"].artifact_bytes(artifact_id)
            path = staging / name
            if path.exists():
                if _read_regular(path, "retained proposal artifact") != raw:
                    _reject("proposal artifact digest collision")
            else:
                _write(path, raw, "retained proposal artifact")
        _emit_progress(
            "ATOMIC_RESULT_PUBLICATION", "STARTED",
            "root-last result publication entered")
        _write_document(staging / RESULT_FILE, result, "terminal result")
        _flush(staging)
        reopened = reopen(staging)
        os.replace(os.fspath(staging), os.fspath(target))
        _flush(target.parent)
        # Atomic rename moves the already reopened, closed directory unchanged.
        # Later independent reads validate it afresh; there is no path cache.
        _emit_progress(
            "ATOMIC_RESULT_PUBLICATION", "RETURNED",
            "root-last result publication returned")
        return reopened
    except FiniteSymmetryVerifiedCategoryRejected as exc:
        exc.stage_reached = stage
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        failure = FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry candidate did not reach one verified result")
        failure.stage_reached = stage
        raise failure from exc
    finally:
        if staging.exists():
            shutil.rmtree(os.fspath(staging), ignore_errors=True)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="complete, verify, identify, and retain one symmetry proposal")
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--source-root")
    parser.add_argument("--source-candidate")
    parser.add_argument("--output")
    parser.add_argument("--verification-output", help="Optional fresh separate root for the same complete verification execution; no recomputation.")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "finite-symmetry verified category: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not all((arguments.source_root, arguments.source_candidate,
                arguments.output)):
        parser.error(
            "--run-real requires source root, source candidate, and output")
    result = run_real(
        arguments.source_candidate, source_root=arguments.source_root,
        output_directory=arguments.output, repo=arguments.repo,
        environment=os.environ.copy(),
        verification_output_directory=arguments.verification_output)
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
