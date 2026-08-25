"""Shared SP2 batch execution and durable identity replay mechanics.

Claim-specific lanes own their input archives, coordinates, result schema, and
authority boundary.  This module only transports already proved complete
scalar N/F/R presentations into the existing SP2 batch kernel, retains the
exact primary and independent receipts, and revalidates every kernel after a
physical archive reopen.
"""

from __future__ import annotations

import hashlib

import jsonschema

import canonical_identity as CI
import exact_runtime_attestation_v3 as RUNTIME
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_adapter as COORDINATES


class ExactSP2IdentityArchiveCoreRejected(ValueError):
    """An input receipt, SP2 kernel, or durable byte join changed."""


class ExactSP2IdentityArchiveCoreUnavailable(RuntimeError):
    """The exact runtime or one-process SP2 batch was unavailable."""


def _reject(message):
    raise ExactSP2IdentityArchiveCoreRejected(message)


def copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise ExactSP2IdentityArchiveCoreRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def put_artifact(store, reference, raw):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (
            CONTRACT.ExecutionContractRejected,
            jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise ExactSP2IdentityArchiveCoreRejected(
            "SP2 archive reference is invalid") from exc
    if (
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        _reject("SP2 archive reference changed bytes")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        _reject("SP2 archive artifact address collided")
    store[reference["artifact_id"]] = (copy_exact(reference), raw)


def _require_reference_bytes(reference, raw, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (
            CONTRACT.ExecutionContractRejected,
            jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise ExactSP2IdentityArchiveCoreRejected(
            label + " reference is invalid") from exc
    if (
            reference["artifact_schema"] != schema or
            reference["media_type"] != "application/json" or
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        _reject(label + " reference changed its exact bytes")


def _receipt(raw, subject, label):
    try:
        receipt = CONTRACT.loads_exact_document(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactSP2IdentityArchiveCoreRejected(
            label + " is not an exact receipt") from exc
    if (
            receipt["body"]["subject"] != subject or
            receipt["body"]["outcome"] != "PROVED"):
        _reject(label + " does not prove the exact SP2 subject")
    return receipt


def validate_source_rows(rows):
    if not isinstance(rows, tuple) or not rows:
        _reject("SP2 source denominator is empty")
    seen_occurrences = set()
    validated = []
    required = {
        "coordinates", "occurrence_id", "subject", "subject_raw",
        "primary_receipt", "primary_receipt_raw",
        "independent_receipt", "independent_receipt_raw",
    }
    for row in rows:
        if not isinstance(row, dict) or set(row) != required:
            _reject("SP2 source row shape changed")
        occurrence_id = row["occurrence_id"]
        if (
                not isinstance(occurrence_id, str) or not occurrence_id or
                occurrence_id in seen_occurrences):
            _reject("SP2 occurrence identity changed")
        seen_occurrences.add(occurrence_id)
        subject = row["subject"]
        _require_reference_bytes(
            subject, row["subject_raw"],
            "complete-exact-nfr-presentation@v1", "SP2 subject")
        spec = parse_json(row["subject_raw"], "SP2 subject")
        try:
            logical = COORDINATES._logical_coordinates(
                spec, include_r=True)
        except (KeyError, TypeError, ValueError) as exc:
            raise ExactSP2IdentityArchiveCoreRejected(
                "SP2 subject is not complete scalar N/F/R") from exc
        primary = _receipt(
            row["primary_receipt_raw"], subject, "primary SP2 receipt")
        independent = _receipt(
            row["independent_receipt_raw"], subject,
            "independent SP2 receipt")
        _require_reference_bytes(
            row["primary_receipt"], row["primary_receipt_raw"],
            CONTRACT.RECEIPT_SCHEMA, "primary SP2 receipt")
        _require_reference_bytes(
            row["independent_receipt"], row["independent_receipt_raw"],
            CONTRACT.RECEIPT_SCHEMA, "independent SP2 receipt")
        if (
                row["primary_receipt"] != CONTRACT.document_reference(primary) or
                row["independent_receipt"] !=
                    CONTRACT.document_reference(independent)):
            _reject("SP2 receipt document reference changed")
        if independent["body"]["parent_receipt_ids"] != [
                primary["receipt_id"]]:
            _reject("independent SP2 receipt changed its primary parent")
        validated.append({
            **row,
            "logical": logical,
            "primary_document": primary,
            "independent_document": independent,
        })
    return tuple(validated)


def exact_n_domain_count(rows):
    """Count exact N byte domains without asserting semantic nonisomorphism."""
    validated = validate_source_rows(rows)
    return len({
        CI.canonical_bytes(row["logical"]["N"])
        for row in validated
    })


def execute(rows, environment, *, kernel_prefix):
    """Run one SP2 batch over the exact ordered source-row denominator."""
    validated = validate_source_rows(rows)
    prepared = [{
        "occurrence_id": row["occurrence_id"],
        "braided_raw": row["subject_raw"],
        "coordinates": row["logical"],
    } for row in validated]
    try:
        runtime = RUNTIME.observe(
            environment, operational_timeout_seconds=None,
            repo=IDENTITY._REPO)
        kernels, diagnostics = IDENTITY._run_kernel_batch(
            prepared, environment)
    except (
            IDENTITY.CausalSurvivorIdentityRejected,
            IDENTITY.CausalSurvivorIdentityDisagreement,
            jsonschema.ValidationError,
            KeyError, TypeError, ValueError) as exc:
        raise ExactSP2IdentityArchiveCoreRejected(
            "SP2 batch contract changed") from exc
    except (
            IDENTITY.CausalSurvivorIdentityUnavailable,
            OSError) as exc:
        raise ExactSP2IdentityArchiveCoreUnavailable(
            "SP2 batch did not return normally") from exc
    if len(kernels) != len(validated):
        _reject("SP2 result denominator changed")

    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    artifacts = {}
    put_artifact(artifacts, runtime_reference, runtime_raw)
    output_rows = []
    for source, kernel in zip(validated, kernels):
        kernel_raw = CI.canonical_bytes(kernel)
        kernel_reference = CONTRACT.artifact_reference(
            kernel_prefix + _sha256(kernel_raw),
            IDENTITY.KERNEL_SCHEMA, kernel_raw)
        for reference, raw in (
                (source["subject"], source["subject_raw"]),
                (source["primary_receipt"],
                 source["primary_receipt_raw"]),
                (source["independent_receipt"],
                 source["independent_receipt_raw"]),
                (kernel_reference, kernel_raw)):
            put_artifact(artifacts, reference, raw)
        subject = kernel["semantic_subject"]
        output_rows.append({
            "coordinates": copy_exact(source["coordinates"]),
            "occurrence_id": source["occurrence_id"],
            "subject": copy_exact(source["subject"]),
            "primary_receipt": copy_exact(source["primary_receipt"]),
            "independent_c6_receipt": copy_exact(
                source["independent_receipt"]),
            "sp2_kernel": kernel_reference,
            "fusion_category_identity_id": kernel[
                "fusion_semantic_parent"]["id"],
            "braided_category_identity_id": subject["id"],
            "based_ring_identity_id": subject["payload"][
                "based_ring_identity"]["id"],
            "based_ring_automorphism_order": kernel[
                "based_ring_automorphism_order"],
            "identity_outcome": "PROVED",
        })
    return {
        "runtime_reference": runtime_reference,
        "diagnostics": diagnostics,
        "rows": output_rows,
        "artifacts": artifacts,
    }


def validate_reopened(
        resolved, body_rows, source_rows, runtime_reference, *, kernel_prefix):
    """Replay exact source bytes, receipts, kernels, and semantic IDs."""
    validated = validate_source_rows(source_rows)
    runtime_raw = resolved.artifact_bytes(runtime_reference["artifact_id"])
    try:
        runtime = RUNTIME.validate_recorded(
            parse_json(runtime_raw, "SP2 runtime"), repo=IDENTITY._REPO)
    except (jsonschema.ValidationError, KeyError, OSError,
            TypeError, ValueError) as exc:
        raise ExactSP2IdentityArchiveCoreRejected(
            "SP2 runtime binding changed") from exc
    if CONTRACT.artifact_reference(
            runtime["attestation_id"], RUNTIME.SCHEMA,
            runtime_raw) != runtime_reference:
        _reject("SP2 runtime reference changed")
    referenced = {runtime_reference["artifact_id"]: runtime_reference}
    if len(body_rows) != len(validated):
        _reject("SP2 durable row denominator changed")
    kernels = []
    for source, row in zip(validated, body_rows):
        if (
                row["coordinates"] != source["coordinates"] or
                row["occurrence_id"] != source["occurrence_id"] or
                row["subject"] != source["subject"] or
                row["primary_receipt"] != source["primary_receipt"] or
                row["independent_c6_receipt"] !=
                    source["independent_receipt"] or
                row["identity_outcome"] != "PROVED"):
            _reject("SP2 durable row changed its input join")
        for reference, raw in (
                (row["subject"], source["subject_raw"]),
                (row["primary_receipt"], source["primary_receipt_raw"]),
                (row["independent_c6_receipt"],
                 source["independent_receipt_raw"])):
            if resolved.artifact_bytes(reference["artifact_id"]) != raw:
                _reject("SP2 copied input bytes changed")
            referenced[reference["artifact_id"]] = reference
        kernel_raw = resolved.artifact_bytes(row["sp2_kernel"]["artifact_id"])
        kernel = parse_json(kernel_raw, "SP2 kernel")
        try:
            IDENTITY._validate_kernel(kernel, source["logical"]["R"])
        except (
                IDENTITY.CausalSurvivorIdentityRejected,
                IDENTITY.CausalSurvivorIdentityDisagreement,
                KeyError, TypeError, ValueError) as exc:
            raise ExactSP2IdentityArchiveCoreRejected(
                "SP2 kernel changed") from exc
        expected_kernel = CONTRACT.artifact_reference(
            kernel_prefix + _sha256(kernel_raw),
            IDENTITY.KERNEL_SCHEMA, kernel_raw)
        subject = kernel["semantic_subject"]
        if (
                row["sp2_kernel"] != expected_kernel or
                row["fusion_category_identity_id"] !=
                    kernel["fusion_semantic_parent"]["id"] or
                row["braided_category_identity_id"] != subject["id"] or
                row["based_ring_identity_id"] != subject["payload"][
                    "based_ring_identity"]["id"] or
                row["based_ring_automorphism_order"] !=
                    kernel["based_ring_automorphism_order"]):
            _reject("SP2 semantic identity summary changed")
        referenced[expected_kernel["artifact_id"]] = expected_kernel
        kernels.append(kernel)
    return tuple(kernels), referenced
