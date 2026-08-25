"""Shared exact N/F/R batch-verification archive mechanics.

Lane-specific modules own their input theorem, result schema, and authority
boundary.  This module owns only the repeated mechanical layer: collecting a
shared ``LocalVerificationBatch`` execution, retaining its full artifact
closure, compiling the common child profiles, and replaying the exact positive
receipt/kernel joins after physical archive reopen.
"""

from __future__ import annotations

import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH
import solver_verifier_object_executor as OBJECT


PROFILE = "braided_fusion_category"
SUBJECT_SCHEMA = "complete-exact-nfr-presentation@v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_COMMON_CHILD_PROFILES = {
    SUBJECT_SCHEMA: "application/json",
    RUNTIME.SCHEMA: "application/json",
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
    OBJECT.KERNEL_SCHEMA: "application/json",
    BATCH.IMPLEMENTATION_SCHEMA: "application/json",
    BATCH.BATCH_SCHEMA: "application/json",
    CONTRACT.RECEIPT_SCHEMA: "application/json",
}
_OPAQUE_JSON_SCHEMAS = {
    "json-document-source@v1",
    "json-schema-source@v1",
}


class ExactLocalVerificationArchiveCoreRejected(ValueError):
    """A shared batch, receipt, artifact, or physical replay changed."""


def _reject(message):
    raise ExactLocalVerificationArchiveCoreRejected(message)


def copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise ExactLocalVerificationArchiveCoreRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def collect_references(value, target):
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            artifact_id = value["artifact_id"]
            prior = target.get(artifact_id)
            if prior is not None and prior != value:
                _reject("one artifact identity has unequal references")
            target[artifact_id] = copy_exact(value)
        for item in value.values():
            collect_references(item, target)
    elif isinstance(value, list):
        for item in value:
            collect_references(item, target)


def _subject_loader(raw):
    document = parse_json(raw, "local verification subject")
    try:
        DBS.validate_spec_v3(document)
    except (jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise ExactLocalVerificationArchiveCoreRejected(
            "local verification subject is not exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            not document["F"] or not document["R"]):
        _reject("local verification subject is not complete scalar N/F/R")
    return document


def _runtime_loader(raw):
    return RUNTIME.validate_recorded(
        parse_json(raw, "local verification runtime"), repo=_ROOT)


def _receipt_loader(raw):
    return CONTRACT.loads_exact_document(raw)


def _json_loader(raw):
    return parse_json(raw, "local verification evidence")


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("local verification source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


def common_artifact_schemas():
    """Return the mechanically shared child-schema universe."""
    return tuple(sorted(_COMMON_CHILD_PROFILES))


def compile_profile_registry(additional_profiles):
    profiles = list(additional_profiles)
    supplied = {profile.artifact_schema for profile in profiles}
    if len(supplied) != len(profiles) or supplied & set(_COMMON_CHILD_PROFILES):
        _reject("local verification extra profile universe is ambiguous")
    for schema, media_type in sorted(_COMMON_CHILD_PROFILES.items()):
        if schema == SUBJECT_SCHEMA:
            loader = _subject_loader
        elif schema == RUNTIME.SCHEMA:
            loader = _runtime_loader
        elif schema == CONTRACT.RECEIPT_SCHEMA:
            loader = _receipt_loader
        elif schema in _OPAQUE_JSON_SCHEMAS:
            loader = _opaque_loader
        elif media_type == "application/json":
            loader = _json_loader
        else:
            loader = _opaque_loader
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type=media_type,
            byte_validation_profile=(
                "exact-byte-sequence@v1"
                if schema in _OPAQUE_JSON_SCHEMAS or
                   media_type != "application/json"
                else "autotqft-exact-json@v1"),
            identity_validation_profile=(
                "category-l0-local-verification-child-content-address@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def execution_state(items, executions):
    """Collect one shared positive batch without granting lane authority."""
    if (
            not isinstance(items, tuple) or not items or
            not isinstance(executions, tuple) or len(executions) != len(items)):
        _reject("local verification item/execution denominator changed")
    references = {}
    resolver = {}
    rows = []
    batch_reference = None
    for item, execution in zip(items, executions):
        if set(item) != {"coordinates", "subject", "raw"}:
            _reject("local verification item shape changed")
        if not isinstance(execution, OBJECT.ClosedObjectExecution):
            _reject("local verifier returned an unknown execution type")
        receipt = execution.receipt
        receipt_reference = CONTRACT.document_reference(receipt)
        collect_references(receipt, references)
        references[receipt_reference["artifact_id"]] = receipt_reference
        for artifact_id in execution.artifact_ids:
            raw = execution.artifact_bytes(artifact_id)
            prior = resolver.get(artifact_id)
            if prior is not None and prior != raw:
                _reject("local verifier artifact collision changed bytes")
            resolver[artifact_id] = raw
        if (
                receipt["body"]["subject"] != item["subject"] or
                resolver.get(item["subject"]["artifact_id"]) != item["raw"] or
                receipt["body"]["verification_scope"] !=
                    "one_closed_presentation" or
                receipt["body"]["verification_route_profile"] !=
                    BATCH.PRIMARY_ROUTE["scalar@v1"] or
                receipt["body"]["outcome"] != "PROVED"):
            _reject("local verifier did not prove its exact subject")
        evidence = {}
        collect_references(receipt["body"]["execution_trace"], evidence)
        batches = [
            reference for reference in evidence.values()
            if reference["artifact_schema"] == BATCH.BATCH_SCHEMA]
        if len(batches) != 1:
            _reject("local verifier receipt lacks one shared batch")
        if batch_reference is None:
            batch_reference = batches[0]
        elif batch_reference != batches[0]:
            _reject("local verifier receipts name different shared batches")
        rows.append({
            "coordinates": copy_exact(item["coordinates"]),
            "subject": copy_exact(item["subject"]),
            "receipt": receipt_reference,
            "outcome": "PROVED",
            "contract_outcome": "PROVED",
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
    if set(resolver) != set(references) or batch_reference is None:
        _reject("local verifier reference and byte closures differ")
    return rows, references, resolver, batch_reference


def validate_reopened(
        resolved, root_id, artifact_index, expected_items,
        verification_rows, batch_reference, root_owned_references):
    """Replay common receipt/kernel joins after physical archive load."""
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("local verification reopen is not a resolved closure")
    indexed = {row["artifact_id"]: row for row in artifact_index}
    closure_children = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if (
            len(indexed) != len(artifact_index) or
            set(indexed) != closure_children):
        _reject("local verification root index differs from physical closure")
    if len(expected_items) != len(verification_rows):
        _reject("local verification reopened item denominator changed")
    recursively_referenced = {
        reference["artifact_id"]: copy_exact(reference)
        for reference in root_owned_references}
    batch_items = []
    receipts = []
    for expected, row in zip(expected_items, verification_rows):
        if row["coordinates"] != expected["coordinates"]:
            _reject("local verification row coordinates changed")
        subject = row["subject"]
        if subject != expected["subject"] or resolved.artifact_bytes(
                subject["artifact_id"]) != expected["raw"]:
            _reject("local verification subject bytes changed")
        receipt_raw = resolved.artifact_bytes(row["receipt"]["artifact_id"])
        receipt = _receipt_loader(receipt_raw)
        if (
                CONTRACT.document_reference(receipt) != row["receipt"] or
                receipt["body"]["subject"] != subject or
                receipt["body"]["verification_scope"] !=
                    "one_closed_presentation" or
                receipt["body"]["verification_route_profile"] !=
                    BATCH.PRIMARY_ROUTE["scalar@v1"] or
                receipt["body"]["outcome"] != "PROVED" or
                [trace["predicate_id"] for trace in receipt["body"][
                    "execution_trace"]] != [
                        "contract", "fusion_coherence", "braided_coherence"] or
                any(trace["outcome"] != "PROVED" for trace in receipt[
                    "body"]["execution_trace"])):
            _reject("local verification receipt changed its positive trace")
        collect_references(receipt, recursively_referenced)
        recursively_referenced[row["receipt"]["artifact_id"]] = row["receipt"]
        batch_items.append((subject, expected["raw"]))
        receipts.append(receipt)
    batch_raw = resolved.artifact_bytes(batch_reference["artifact_id"])
    batch = _json_loader(batch_raw)
    normalized = BATCH._validate_batch(
        batch, "primary", tuple(batch_items), PROFILE)
    if CI.canonical_bytes(normalized) != batch_raw:
        _reject("local verification shared batch normalization changed")
    implementation, implementation_raw, implementation_ref, closure, sources = (
        BATCH._implementation_snapshot("primary"))
    if (
            any(receipt["body"]["implementation"] != implementation_ref
                for receipt in receipts) or
            any(receipt["body"]["component_closure"] != closure
                for receipt in receipts) or
            resolved.artifact_bytes(implementation_ref["artifact_id"]) !=
                implementation_raw):
        _reject("local verification implementation closure changed")
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        if resolved.artifact_bytes(reference["artifact_id"]) != sources[
                component["logical_name"]]:
            _reject("local verification component source bytes changed")
    for receipt in receipts:
        evidence = {}
        collect_references(receipt["body"]["execution_trace"], evidence)
        kernels = [
            reference for reference in evidence.values()
            if reference["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
        batches = [
            reference for reference in evidence.values()
            if reference["artifact_schema"] == BATCH.BATCH_SCHEMA]
        if len(kernels) != 1 or batches != [batch_reference]:
            _reject("local verification receipt evidence topology changed")
        kernel = _json_loader(
            resolved.artifact_bytes(kernels[0]["artifact_id"]))
        OBJECT.validate_closed_object_kernel(kernel, PROFILE)
        if (
                kernel["outcome"] != "PROVED" or
                kernel["fusion"]["outcome"] != "PROVED" or
                kernel["braided"]["outcome"] != "PROVED"):
            _reject("local verification kernel is not fully positive")
    if set(recursively_referenced) != set(indexed):
        _reject("local verification root retained an extra or missing object")
    if any(indexed[key] != reference
           for key, reference in recursively_referenced.items()):
        _reject("local verification root reference changed")
    return tuple(receipt["receipt_id"] for receipt in receipts)
