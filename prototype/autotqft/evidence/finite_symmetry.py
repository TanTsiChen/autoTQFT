#!/usr/bin/env python3
"""Retain one complete, exactly verified finite-symmetry category.

The input is one method-labelled, untrusted symmetry-parameter candidate.
Completion materializes complete N/F or N/F/R; qualified closed-object
verification retains either proof with its complete construction provenance.
Scalar N/F/R can additionally retain exact SP2 identity; other proved profiles
remain identity-unresolved, not distinct search results. This module checks the
bindings and retains the terminal's complete proposal closure atomically.
Reopening checks recorded evidence, not today's constructor or fresh algebra.
Historical v2 lacks those bytes; use its producing Git revision for replay.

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

from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as COMPLETION_CONTRACT
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import files as EVIDENCE_FILES, category_contract as SPEC_CONTRACT
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.search import candidate as CANDIDATE
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import scalar_spec as SPEC


SCHEMA = "finite-symmetry-verified-category@v4-candidate"
_V3_SCHEMA = "finite-symmetry-verified-category@v3-candidate"
ID_PREFIX = "finite-symmetry-verified-category-sha256-"
AUTHORITY = (
    "one_finite_symmetry_parameter_completed_verified_and_identified_"
    "no_method_or_lifecycle_authority")
_UNIDENTIFIED_AUTHORITY = "one_finite_symmetry_parameter_completed_verified_no_identity_or_method_or_lifecycle_authority"
_PROTOTYPE = Path(__file__).resolve().parents[2]
DEFAULT_REPO = os.fspath(_PROTOTYPE.parent)
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "finite_symmetry_verified_category_v3_candidate.schema.json")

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
    "construction": "CONSTRUCTION.json",
    "complete_presentation": _SPEC_FILE,
    "verification_receipt": _RECEIPT_FILE,
    "verification_kernel": _VERIFIER_KERNEL_FILE,
    "identity_kernel": _IDENTITY_KERNEL_FILE,
}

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
    domain = b"autoTQFT\0" + schema.removesuffix("-candidate").encode("ascii") + b"\0"
    return ID_PREFIX + _sha256(domain + CI.canonical_bytes(body))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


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


def _parse_source(candidate_raw, parameter_raw=None, *, root=None):
    try:
        candidate = CI.loads_canonical_document(candidate_raw, "source candidate")
        # The source reader or retained evidence boundary already froze these
        # bytes. Validate this exact input, not a second filesystem reading.
        candidate, parameter, parameter_raw = CANDIDATE.load_parameter_candidate(
            candidate, root=root, parameter_raw=parameter_raw)
        body = candidate["body"]
        payload = body["payload"]
        family = _family(payload["payload_schema"])
        # This is an untrusted proposal's recorded reference, not permission
        # to rerun today's parameter validator on a completed database.
        # Fresh completion owns family-input validation; the closure below
        # binds these original bytes to the complete, separately proved spec.
        parameter_reference = {
            "schema": REFERENCE.SCHEMA,
            "artifact_id": parameter.get("parameter_id", "source-parameter-sha256-" + payload["sha256"]),
            "artifact_schema": payload["payload_schema"], "media_type": payload["media_type"],
            "byte_count": payload["byte_length"], "sha256": payload["sha256"],
        }
        if body["origin"]["coordinate_lane"] != "symmetry_coordinate":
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
        return _parse_source(candidate_raw, root=source_root)
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry source files could not be frozen") from exc


def _resolve(source, source_mode):
    try:
        if source_mode not in COMPLETION_CONTRACT.SOURCE_MODES:
            _reject("unsupported finite-symmetry source mode")
        construction = COMPLETION.complete_parameter(source["parameter"])
        spec_raw = CI.canonical_bytes(construction["body"]["spec"])
        profile = getattr(source["family"]["constructor"], "PRESENTATION_PROFILE",
                          COMPLETION.BRAIDED_PRESENTATION_PROFILE)
        presentation = COMPLETION_CONTRACT.presentation_reference(spec_raw, profile)
        # Store the complete output once, not both inside CONSTRUCTION and SPEC.
        recorded = {"schema": construction["schema"], "body": {
            **{k: v for k, v in construction["body"].items() if k != "spec"},
            "parameter": source["parameter_reference"], "complete_presentation": presentation,
        }}
        construction_raw = CI.canonical_bytes(recorded)
        producer = _reference("construction", recorded["schema"], construction_raw)
        candidate_reference = _reference(source["candidate"]["candidate_record_id"],
                                          CANDIDATE.SCHEMA, source["candidate_raw"])
        raw_by_id = {
            source["candidate"]["candidate_record_id"]: source["candidate_raw"],
            source["parameter_reference"]["artifact_id"]: source["parameter_raw"],
            presentation["artifact_id"]: spec_raw, producer["artifact_id"]: construction_raw,
        }
        # Pass the construction onward. Reading and validating our own freshly
        # assembled archive here repeats intake, serialization and schema work;
        # the retained-result boundary checks the published proof and joins.
        return {
            "source_mode": source_mode, "presentation_profile": profile,
            "proposal_reference": presentation, "spec": construction["body"]["spec"],
            "spec_raw": spec_raw,
            "construction_artifacts": {"availability": "retained",
                "references": {"construction": producer}, "provenance_only": []},
            "construction_data": {"construction": recorded},
            "artifact_bytes": raw_by_id,
            "artifact_inventory": sorted(
                ({"artifact_id": ref["artifact_id"], "byte_count": ref["byte_count"], "sha256": ref["sha256"]}
                 for ref in (candidate_reference, source["parameter_reference"], presentation, producer)),
                key=lambda row: row["artifact_id"]),
        }
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError,
            COMPLETION.FiniteSymmetryCompletionUnavailable) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry proposal did not materialize exactly") from exc


def _closed_construction(source, producer, spec_raw, read_artifact, source_mode):
    """Bind original construction inputs to the complete proof subject.

    Shared by fresh single outputs and original v3 reads. The constructor is
    untrusted; recorded joins do not substitute for complete exact verification.
    """
    try:
        artifacts = {}
        def read(reference):
            artifact_id = reference["artifact_id"]
            if artifact_id not in artifacts:
                artifacts[artifact_id] = read_artifact(artifact_id)
            raw = artifacts[artifact_id]
            COMPLETION_CONTRACT.validate_artifact_bytes(reference, raw, "proposal")
            return raw
        if source_mode not in COMPLETION_CONTRACT.SOURCE_MODES:
            _reject("unsupported finite-symmetry source mode")
        constructor = source["family"]["constructor"]
        presentation_profile = getattr(constructor, "PRESENTATION_PROFILE", COMPLETION.BRAIDED_PRESENTATION_PROFILE)
        braided = presentation_profile == COMPLETION.BRAIDED_PRESENTATION_PROFILE
        candidate_reference = _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"])
        spec = CI.loads_canonical_document(spec_raw, "complete construction presentation")
        if spec.get("indexing") == "multiplicity@v2" or not braided:
            SPEC_CONTRACT.validate_complete_spec_v3(spec, braided=braided)
        else:
            SPEC.validate_complete(spec)
        if constructor in (COMPLETION.PRESENTED_SCALAR, COMPLETION.PRESENTED_FUSION, COMPLETION.PRESENTED_BRAIDED):
            if spec != source["parameter"]["body"]["spec"]:
                _reject("presented parameter and complete construction differ")
        elif constructor in (COMPLETION.SUBCATEGORY.SCALAR, COMPLETION.SUBCATEGORY.FUSION, COMPLETION.SUBCATEGORY.BRAIDED):
            constructor.check_presentation(source["parameter"], spec)
        proposal_reference = COMPLETION_CONTRACT.presentation_reference(
            spec_raw, presentation_profile)
        construction_raw = read(producer)
        construction = CI.loads_canonical_document(construction_raw, "retained construction")
        body = construction["body"]
        if (producer["artifact_schema"] != constructor.CONSTRUCTION_SCHEMA or
                construction["schema"] != producer["artifact_schema"] or
                construction.get("construction_id", producer["artifact_id"]) != producer["artifact_id"] or
                body["parameter"] != source["parameter_reference"] or
                body["constructor_route"] != source["family"]["route"] or
                (body["spec"] != spec if "spec" in body else
                 body.get("complete_presentation") != proposal_reference) or spec["unrecognised"]):
            _reject("finite-symmetry recorded construction join changed")
        for reference, raw in (
                (candidate_reference, source["candidate_raw"]),
                (source["parameter_reference"], source["parameter_raw"]),
                (proposal_reference, spec_raw)):
            if read(reference) != raw:
                _reject("finite-symmetry recorded proposal bytes changed")
        # Read historical metadata only when the original result retained it.
        # A fresh single-object construction has no catalogue/ruleset archive.
        metadata = {}
        for role in ("stratum", "ruleset"):
            if role not in body:
                continue
            reference = body[role]
            record = CI.loads_canonical_document(read(reference), "retained construction metadata")
            if record.get("schema") != reference["artifact_schema"]:
                _reject("retained construction metadata schema changed")
            metadata[role] = record
        provenance = metadata.get("ruleset", {}).get("body", {}).get("components", [])
        for component in provenance:
            REFERENCE.validate(component["artifact"])
        return {
            "source_mode": source_mode,
            "presentation_profile": presentation_profile,
            "proposal_reference": proposal_reference,
            "spec": spec,
            "spec_raw": spec_raw,
            "construction_artifacts": {
                "availability": "retained",
                "references": {"construction": producer, **{role: body[role] for role in metadata}},
                "provenance_only": provenance,
            },
            "construction_data": {**metadata, "construction": construction},
            "artifact_bytes": artifacts,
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


def _closed_proposal(source, request, bundle, spec_raw, read_artifact):
    """Read the original v3 generic accounting; never generate it for new data."""
    try:
        COMPLETION_CONTRACT.validate_bundle(bundle, request)
        inputs, mode = request["body"]["input_artifacts"], request["body"]["source_mode"]
        row, = bundle["body"]["proposals"]
        origin_id, = row["origin_ids"]
        origin_raw = read_artifact(origin_id)
        origin = CI.loads_canonical_document(origin_raw, "retained origin")
        producer, = origin["body"]["producer_artifacts"]
        resolved = _closed_construction(source, producer, spec_raw, read_artifact, mode)
        references = resolved["construction_artifacts"]["references"]
        expected_inputs = [_reference(source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
                                      source["candidate_raw"]), source["parameter_reference"],
                           references["stratum"], references["ruleset"]]
        expected_request = COMPLETION_CONTRACT.build_request(
            "braided-fusion-category-validity@v1" if resolved["presentation_profile"] == COMPLETION.BRAIDED_PRESENTATION_PROFILE else "fusion-category-validity@v1",
            resolved["presentation_profile"], expected_inputs, source["parameter_reference"],
            source["family"]["route"], "no-equivalence-claim@v1", mode)
        raw_origin = origin["body"]["raw_origin_id"]
        expected_origin = COMPLETION_CONTRACT.build_origin("symmetry_coordinates", source["family"]["route"],
            mode, inputs, [producer], raw_origin, 1, resolved["proposal_reference"])
        accounting = bundle["body"]["materialization_accounting"]
        if (request != expected_request or origin != expected_origin or origin["origin_id"] != origin_id or
                not raw_origin.startswith(source["candidate"]["candidate_record_id"] + "/") or
                bundle["body"]["execution_outcome"] != "COMPLETED" or
                any(accounting[key] != 1 for key in ("raw_engine_candidates_seen", "complete_presentations_materialized",
                                                     "distinct_complete_presentations", "emitted_distinct_proposals")) or
                accounting["all_raw_candidate_dispositions_accounted"] is not True or
                row["proposal_artifact"] != resolved["proposal_reference"] or
                row["verification_state"] != "NOT_YET_VERIFIED" or
                row["coordinate_closure"] != "solver_asserted_complete_unverified"):
            _reject("finite-symmetry original v3 accounting changed")
        references["origin"] = _reference(origin_id, COMPLETION_CONTRACT.ORIGIN_SCHEMA, origin_raw)
        resolved["construction_artifacts"]["availability"] = "retained_v3"
        for key, reference, raw in (
                ("request", COMPLETION_CONTRACT.document_reference(request), CI.canonical_bytes(request)),
                ("bundle", COMPLETION_CONTRACT.bundle_reference(bundle, request), CI.canonical_bytes(bundle)),
                ("origin", references["origin"], origin_raw)):
            actual = read_artifact(reference["artifact_id"])
            COMPLETION_CONTRACT.validate_artifact_bytes(reference, actual, "original v3 proposal")
            if actual != raw:
                _reject("finite-symmetry original v3 bytes changed")
            resolved[key + "_reference"] = reference
            resolved["artifact_bytes"][reference["artifact_id"]] = raw
        resolved["artifact_inventory"] = [{"artifact_id": key, "byte_count": len(raw), "sha256": _sha256(raw)}
                                          for key, raw in sorted(resolved["artifact_bytes"].items())]
        return resolved
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected("original v3 proposal closure is invalid") from exc


def _identity_reference(kernel, raw):
    return _reference(
        "finite-symmetry-identity-kernel-sha256-" + _sha256(raw),
        IDENTITY.KERNEL_SCHEMA, raw)


def _artifacts(source, resolved, proof, identity_kernel, identity_raw, schema):
    return {
        "source_candidate": _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"]),
        "source_parameter": _copy_exact(source["parameter_reference"]),
        **({"solver_request": resolved["request_reference"], "proposal_bundle": resolved["bundle_reference"]}
           if schema == _V3_SCHEMA else {"construction": resolved["construction_artifacts"]["references"]["construction"]}),
        "complete_presentation": _copy_exact(resolved["proposal_reference"]),
        "verification_receipt": _reference(
            proof["receipt"]["receipt_id"], RECEIPT.SCHEMA,
            proof["receipt_raw"]),
        "verification_kernel": _copy_exact(proof["kernel_reference"]),
        **({"identity_kernel": _identity_reference(identity_kernel, identity_raw)}
           if identity_kernel is not None else {}),
    }


def _document(source, resolved, proof, identity_kernel, identity_raw, *, schema=SCHEMA):
    identified = identity_kernel is not None
    body = {
        "authority": AUTHORITY if identified else _UNIDENTIFIED_AUTHORITY,
        "parameter_schema": source["parameter"]["schema"],
        "constructor_route": source["family"]["route"],
        "proposal_method_origin": _copy_exact(
            source["candidate"]["body"]["origin"]),
        "artifacts": _artifacts(
            source, resolved, proof, identity_kernel, identity_raw, schema),
        **({"source_mode": resolved["source_mode"]} if schema == SCHEMA else {}),
        "proposal_artifact_inventory": _copy_exact(
            resolved["artifact_inventory"]),
        "braided_category_identity": _copy_exact(identity_kernel["semantic_subject"]) if identified else None,
        "proposal_slot_count": 1,
        "complete_exact_nfr_materialized_count": int(resolved["presentation_profile"] == COMPLETION.BRAIDED_PRESENTATION_PROFILE),
        "verified_category_count": 1,
        "all_submitted_slots_accounted": True,
        "proposal_method_origin_is_accounting_only": True,
        "qualified_exact_verification_proved": True,
        "verifier_selected_unknown_coordinates": False,
        "verifier_invoked_solver": False,
        "identity_domain_lattice_and_envelope_validated_against_complete_spec":
            identified,
        "scalar_sp2_identity_established": identified,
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
    if not isinstance(document, dict) or document.get("schema") not in (SCHEMA, _V3_SCHEMA):
        _reject("unsupported finite-symmetry storage; historical archives require their producing Git revision, not reconstruction or migration")
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result fails its strict schema") from exc
    body = document["body"]
    identified = body["braided_category_identity"] is not None
    inventory_ids = [row["artifact_id"] for row in body["proposal_artifact_inventory"]]
    if (document["result_id"] != _content_id(body, document["schema"]) or
            body["authority"] != (AUTHORITY if identified else _UNIDENTIFIED_AUTHORITY) or
            ("identity_kernel" in body["artifacts"]) != identified or
            body["identity_domain_lattice_and_envelope_validated_against_complete_spec"] != identified or
            body["scalar_sp2_identity_established"] != identified or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            inventory_ids != sorted(set(inventory_ids))):
        _reject("finite-symmetry result identity or accounting changed")
    return document


def _sidecars(document):
    named = {reference["artifact_id"] for reference in
             document["body"]["artifacts"].values()}
    return {row["artifact_id"]: row["sha256"] + ".bin"
            for row in document["body"]["proposal_artifact_inventory"]
            if row["artifact_id"] not in named}


def _topology(output, document):
    try:
        if output.is_symlink() or not output.is_dir():
            _reject("finite-symmetry result root is unavailable")
        files = {_ARTIFACT_FILES[role] for role in document["body"]["artifacts"]} | {RESULT_FILE}
        if {path.name for path in output.iterdir()} != files | set(_sidecars(document).values()):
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
        "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY" if identity else "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED",
        "braided_category_identity_id": identity["id"] if identity else None,
        "proposal_method_origin": _copy_exact(
            document["body"]["proposal_method_origin"]),
        "complete_exact_nfr_materialized": document["body"]["complete_exact_nfr_materialized_count"] == 1,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def reopen(output_directory, *, repo=DEFAULT_REPO):
    """Validate the complete recorded result without rerunning its producer."""
    del repo
    return _summary(inspect_retained_result(output_directory)["result"])


def inspect_retained_result(output_directory, reopened=None):
    """Validate one complete recorded result and expose its checked data.

    The optional prior summary is a comparison hint, never proof authority.
    Each call freezes the recorded members once and checks all proof/identity
    joins. Construction data comes from that same closure, not a second read
    or a current constructor. Nothing is cached between calls.
    """
    output = Path(output_directory).absolute()
    result, result_raw = _read_exact(
        output / RESULT_FILE, "stored finite-symmetry result")
    validate_document(result)
    _topology(output, result)
    candidate_raw = _read_regular(
        output / _SOURCE_CANDIDATE_FILE, "archived source candidate")
    parameter_raw = _read_regular(
        output / _SOURCE_PARAMETER_FILE, "archived source parameter")
    spec, spec_raw = _read_exact(output / _SPEC_FILE, "stored complete spec")
    source = _parse_source(candidate_raw, parameter_raw)
    references = result["body"]["artifacts"]
    core = {references[name]["artifact_id"]: raw for name, raw in (
        ("source_candidate", candidate_raw),
        ("source_parameter", parameter_raw),
        ("complete_presentation", spec_raw))}
    sidecars = _sidecars(result)

    def read_artifact(artifact_id):
        if artifact_id not in core:
            filename = next((_ARTIFACT_FILES[role] for role, reference in references.items()
                             if artifact_id == reference["artifact_id"]), None)
            core[artifact_id] = _read_regular(
                output / (filename if filename is not None else sidecars[artifact_id]),
                "retained artifact")
        return core[artifact_id]

    if result["schema"] == _V3_SCHEMA:
        request = CI.loads_canonical_document(read_artifact(references["solver_request"]["artifact_id"]))
        bundle = CI.loads_canonical_document(read_artifact(references["proposal_bundle"]["artifact_id"]))
        resolved = _closed_proposal(source, request, bundle, spec_raw, read_artifact)
    else:
        resolved = _closed_construction(source, references["construction"], spec_raw,
                                        read_artifact, result["body"]["source_mode"])
    receipt_raw = _read_regular(
        output / _RECEIPT_FILE, "stored verification receipt")
    verifier_kernel_raw = _read_regular(
        output / _VERIFIER_KERNEL_FILE, "stored verification kernel")
    braided = resolved["presentation_profile"] == COMPLETION.BRAIDED_PRESENTATION_PROFILE
    scalar_only = braided and spec["indexing"] == "scalar@v1"
    identified = result["body"]["braided_category_identity"] is not None
    if identified and not scalar_only:
        _reject("retained identity is outside its scalar braided domain")
    try:
        proof = _proved_proof(
            resolved["proposal_reference"], receipt_raw,
            verifier_kernel_raw, categorical_profile="braided_fusion_category" if braided else "fusion_category",
            scalar_only=scalar_only, splitting_basis=source["parameter"]["body"].get("splitting_basis"))
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "stored finite-symmetry verification proof is invalid") from exc
    identity_kernel, identity_raw = None,None
    if identified:
        identity_kernel, identity_raw = _read_exact(output / _IDENTITY_KERNEL_FILE, "stored identity kernel")
        try:
            IDENTITY.validate_complete_scalar_braided_identity_kernel(spec_raw, identity_kernel)
        except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            raise FiniteSymmetryVerifiedCategoryRejected("stored finite-symmetry identity proof is invalid") from exc
    expected = _document(source, resolved, proof, identity_kernel, identity_raw, schema=result["schema"])
    if result != expected:
        _reject("finite-symmetry result join changed")
    if reopened is not None and (not isinstance(reopened, dict) or
            reopened.get("public_durable_reopen_passed") is not True or
            reopened.get("result_id") != result["result_id"] or
            reopened.get("braided_category_identity_id") !=
                _summary(result)["braided_category_identity_id"]):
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
        "construction_artifacts": resolved["construction_artifacts"],
        "construction_data": resolved["construction_data"],
        "source_mode": resolved["source_mode"],
        "artifact_bytes": {
            **resolved["artifact_bytes"], **core, result["result_id"]: result_raw,
            references["verification_receipt"]["artifact_id"]: receipt_raw,
            references["verification_kernel"]["artifact_id"]: verifier_kernel_raw,
            **({references["identity_kernel"]["artifact_id"]: identity_raw} if identified else {}),
        },
    }


def _read_retained_artifact(output, result, reference):
    """Resolve only recorded members; a reference never supplies a path."""
    try:
        REFERENCE.validate(reference)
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
    """Read one exact recorded member; see ``read_retained_artifacts``."""
    return read_retained_artifacts(output_directory, [reference])[0]


def read_retained_artifacts(output_directory, references):
    """Read ordered recorded members through one fresh directory check.

    Use reopen/inspect first for category qualification. This operation checks
    membership and byte bindings only, not category validity or a new theorem.
    Every requested occurrence is checked; duplicates and order are preserved.
    The parsed terminal is local to this call, not a cache or proof authority.
    References nested in rulesets are not automatically archived dependencies.
    Historical v2 requires its producing Git revision.
    """
    output = Path(output_directory).absolute()
    result, _raw = _read_exact(output / RESULT_FILE, "stored finite-symmetry result")
    validate_document(result)
    _topology(output, result)
    return [_read_retained_artifact(output, result, reference)[1]
            for reference in references]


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


def _proved_proof(reference, receipt_raw, kernel_raw, *, categorical_profile="braided_fusion_category", scalar_only=True,
                  splitting_basis=None):
    """Require the complete generic proof for this exact presentation/profile."""
    try:
        proof = CLOSED.validate_proof(
            receipt_raw, kernel_raw, categorical_profile, scalar_only=scalar_only)
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected("complete verification proof is invalid") from exc
    body = proof["receipt"]["body"]
    if body["subject"] != reference:
        _reject("complete verification proof binds a different subject")
    basis_refs = [ref for ref in body["execution_trace"][0]["evidence_artifacts"]
                  if ref["artifact_schema"] == CLOSED.SPLITTING_BASIS_SCHEMA]
    basis_raw = None if splitting_basis is None else CI.canonical_bytes(splitting_basis)
    expected_basis = [] if basis_raw is None else [REFERENCE.build(
        "splitting-basis-sha256-" + _sha256(basis_raw), CLOSED.SPLITTING_BASIS_SCHEMA, basis_raw)]
    if basis_refs != expected_basis:
        _reject("complete verification proof binds a different splitting-basis proposal")
    if body["outcome"] != "PROVED":
        failure = FiniteSymmetryVerifiedCategoryRejected(
            "complete presentation was not exactly proved (receipt outcome %s)" % body["outcome"])
        failure.receipt_outcome = body["outcome"]
        failure.stage_reached = "verification"
        raise failure
    return proof


def _production_verify(source, resolved, environment):
    reference, raw = resolved["proposal_reference"], resolved["spec_raw"]
    braided = resolved["presentation_profile"] == COMPLETION.BRAIDED_PRESENTATION_PROFILE
    categorical_profile = "braided_fusion_category" if braided else "fusion_category"
    scalar_only = braided and resolved["spec"]["indexing"] == "scalar@v1"
    splitting_basis = source["parameter"]["body"].get("splitting_basis")
    auxiliary = {} if splitting_basis is None else {"splitting_basis_raw": CI.canonical_bytes(splitting_basis)}
    execution = CLOSED.execute_closed_presentation(
        reference, raw, categorical_profile, environment=environment, scalar_only=scalar_only, **auxiliary)
    if not isinstance(execution, CLOSED.ClosedObjectExecution):
        _reject("complete verifier returned an untyped execution")
    receipt = execution.receipt
    kernel = RECEIPT.recorded_kernel(receipt, execution.artifact_bytes, schema=CLOSED.KERNEL_SCHEMA)
    try:
        proof = _proved_proof(reference, CI.canonical_bytes(receipt), CI.canonical_bytes(kernel),
                              categorical_profile=categorical_profile, scalar_only=scalar_only,
                              splitting_basis=splitting_basis)
    except FiniteSymmetryVerifiedCategoryRejected as exc:
        if exc.receipt_outcome is not None:
            exc.execution = execution
        raise
    return dict(proof, execution=execution)


def run_real(source_candidate_file, *, source_root, output_directory,
             repo=DEFAULT_REPO, environment=None, verification_output_directory=None,
             source_mode="source_blind_discovery"):
    """Complete one proposal, optionally preserving its full verification.

    The optional fresh, separate directory receives the same execution's
    source/runtime artifacts through the existing closed-object writer. No
    verification is repeated and the compact category result is unchanged.
    An operationally unavailable identity does not discard a complete category;
    it remains explicitly unidentified. Malformed identity output still rejects.
    A matching
    negative or operational verifier result is also retained before rejection;
    neither it nor a positive proof alone establishes successful search.
    Source mode is provenance, not verification authority. Retained readers use
    each result's recorded mode, without rewriting existing records.
    """
    configured = os.environ.copy() if environment is None else dict(environment)
    target = _fresh_target(output_directory, repo)
    proof_target = (None if verification_output_directory is None else
                    _fresh_target(verification_output_directory, repo))
    if proof_target is not None and proof_target.resolve() == target.resolve():
        _reject("category and complete verification outputs must be separate")
    source = _load_source(source_candidate_file, source_root)
    resolved = _observed(
        "EXACT_COMPLETION", "deterministic complete N/F or N/F/R materialization",
        _resolve, source, source_mode)
    staging = Path(tempfile.mkdtemp(
        prefix=".autotqft-finite-symmetry-",
        dir=os.fspath(target.parent)))
    stage = "verification"
    try:
        try:
            proof = _observed(
                "QUALIFIED_EXACT_VERIFICATION", "closed-presentation verifier",
                _production_verify, source, resolved, configured)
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
        identity_kernel, identity_raw, identity_unavailable = None, None, None
        if (resolved["spec"]["indexing"] == "scalar@v1" and
                resolved["presentation_profile"] == COMPLETION.BRAIDED_PRESENTATION_PROFILE):
            try:
                identity_kernel = _observed(
                    "SP2_IDENTITY", "exact SP2 identity",
                    IDENTITY.compute_complete_scalar_braided_identity_kernel,
                    resolved["spec_raw"], configured)
            except IDENTITY.CompleteScalarIdentityUnavailable as exc:
                # This operational failure cannot refute an already proved
                # category. Do not catch a malformed/disagreeing identity.
                identity_unavailable = type(exc).__name__
            else:
                identity_raw = CI.canonical_bytes(identity_kernel)
        # Construction checks its output; the retained-data boundary below
        # checks the complete serialized proof before publication.
        stage = "retention"
        result = _document(
            source, resolved, proof, identity_kernel, identity_raw)
        retained = {**resolved["artifact_bytes"],
                    proof["receipt"]["receipt_id"]: proof["receipt_raw"],
                    proof["kernel_reference"]["artifact_id"]: proof["kernel_raw"]}
        if identity_raw is not None:
            retained[result["body"]["artifacts"]["identity_kernel"]["artifact_id"]] = identity_raw
        for role, reference in result["body"]["artifacts"].items():
            _write(staging / _ARTIFACT_FILES[role], retained[reference["artifact_id"]], role)
        for artifact_id, name in _sidecars(result).items():
            raw = retained[artifact_id]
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
        return dict(reopened, **({"identity_unavailable": identity_unavailable}
                                if identity_unavailable else {}))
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
    parser.add_argument("--source-mode", choices=sorted(COMPLETION_CONTRACT.SOURCE_MODES),
                        default="source_blind_discovery")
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
        verification_output_directory=arguments.verification_output,
        source_mode=arguments.source_mode)
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
