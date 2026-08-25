"""Shared independent-C6 execution and durable replay mechanics.

Claim-specific lanes own their source-root contract, result schema, scientific
coordinates, and authority boundary.  This module only transports already
proved complete scalar N/F/R presentations into the existing independent Atlas
F/R kernel, mints parent-bound independent receipts, collects its exact source
and runtime closure, and replays those joins after a physical archive reopen.
"""

from __future__ import annotations

import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH


PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
ROUTE_PROFILE = "category-l0-independent-matrix-fusion-braided@v1"
SUBJECT_SCHEMA = "complete-exact-nfr-presentation@v1"
_COMMON_CHILD_PROFILES = {
    SUBJECT_SCHEMA: "application/json",
    CONTRACT.RECEIPT_SCHEMA: "application/json",
    C6.INPUT_SCHEMA: "application/json",
    C6.KERNEL_SCHEMA: "application/json",
    C6.IMPLEMENTATION_SCHEMA: "application/json",
    RUNTIME.SCHEMA: "application/json",
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}
_OPAQUE_SOURCE_SCHEMAS = {
    "json-document-source@v1",
    "json-schema-source@v1",
}


class ExactIndependentC6ArchiveCoreRejected(ValueError):
    """The source receipt, independent kernel, or archive join changed."""


class ExactIndependentC6ArchiveCoreUnavailable(RuntimeError):
    """The fresh independent Julia C6 process did not return normally."""


def _reject(message):
    raise ExactIndependentC6ArchiveCoreRejected(message)


def copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _subject_loader(raw):
    document = parse_json(raw, "independent C6 subject")
    try:
        C6.DBS.validate_spec_v3(document)
    except (jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 subject is not exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != [] or
            not document["F"] or not document["R"]):
        _reject("independent C6 subject is not complete scalar N/F/R")
    return document


def _receipt_loader(raw):
    try:
        return CONTRACT.loads_exact_document(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 receipt is invalid") from exc


def _runtime_loader(raw):
    try:
        return RUNTIME.validate_recorded(
            parse_json(raw, "independent C6 runtime"), repo=C6._REPO)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 runtime binding changed") from exc


def _canonical_loader(raw):
    return parse_json(raw, "independent C6 evidence")


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("independent C6 source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


def common_artifact_schemas():
    return tuple(sorted(_COMMON_CHILD_PROFILES))


def compile_profile_registry(additional_profiles):
    profiles = list(additional_profiles)
    supplied = {profile.artifact_schema for profile in profiles}
    if len(supplied) != len(profiles) or supplied & set(_COMMON_CHILD_PROFILES):
        _reject("independent C6 extra profile universe is ambiguous")
    for schema, media_type in sorted(_COMMON_CHILD_PROFILES.items()):
        if schema == SUBJECT_SCHEMA:
            loader = _subject_loader
        elif schema == CONTRACT.RECEIPT_SCHEMA:
            loader = _receipt_loader
        elif schema == RUNTIME.SCHEMA:
            loader = _runtime_loader
        elif schema in _OPAQUE_SOURCE_SCHEMAS:
            loader = _opaque_loader
        elif media_type == "application/json":
            loader = _canonical_loader
        else:
            loader = _opaque_loader
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type=media_type,
            byte_validation_profile=(
                "exact-byte-sequence@v1"
                if schema in _OPAQUE_SOURCE_SCHEMAS or
                   media_type != "application/json"
                else "autotqft-exact-json@v1"),
            identity_validation_profile=(
                "category-l0-independent-c6-child-content-address@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def source_inventory(resolved, verification_rows):
    """Extract exact subjects and ordinary receipts from a reopened root."""
    fusion = []
    braided = []
    rows = []
    for row in verification_rows:
        if set(row) != {
                "coordinates", "subject", "receipt", "outcome",
                "contract_outcome", "fusion_outcome", "braided_outcome"}:
            _reject("independent C6 source row shape changed")
        subject = row["subject"]
        subject_raw = resolved.artifact_bytes(subject["artifact_id"])
        spec = _subject_loader(subject_raw)
        receipt_raw = resolved.artifact_bytes(row["receipt"]["artifact_id"])
        receipt = _receipt_loader(receipt_raw)
        body = receipt["body"]
        if (
                body["subject"] != subject or
                body["outcome"] != "PROVED" or
                body["proposition_profile"] != PROPOSITION_PROFILE or
                body["verification_scope"] != "one_closed_presentation" or
                body["verification_route_profile"] !=
                    BATCH.PRIMARY_ROUTE["scalar@v1"] or
                [trace["predicate_id"] for trace in body["execution_trace"]]
                    != ["contract", "fusion_coherence", "braided_coherence"] or
                any(trace["outcome"] != "PROVED"
                    for trace in body["execution_trace"])):
            _reject("independent C6 source lacks one complete positive receipt")
        common = {"presentation": subject, "spec": spec}
        fusion.append(common)
        braided.append({
            **common,
            "parent_fusion_presentation": subject,
        })
        rows.append({
            "coordinates": copy_exact(row["coordinates"]),
            "subject": copy_exact(subject),
            "subject_raw": subject_raw,
            "primary_receipt": receipt,
            "primary_receipt_reference": copy_exact(row["receipt"]),
            "primary_receipt_raw": receipt_raw,
        })
    if not rows:
        _reject("independent C6 source denominator is empty")
    return fusion, braided, tuple(rows)


def _predicate_plan(contract_proposition):
    if not isinstance(contract_proposition, str) or not contract_proposition:
        _reject("independent C6 contract proposition is absent")
    return [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": contract_proposition,
    }, {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "independent-exact-fusion-category-validity@v1",
    }, {
        "predicate_id": "braided_coherence",
        "cost_class": "C5_child_profile",
        "depends_on": ["fusion_coherence"],
        "proposition": "independent-exact-braided-category-validity@v1",
    }]


def _put(store, reference, raw):
    try:
        C6._reference_matches_raw(reference, raw, "independent C6 evidence")
    except C6.CausalFamilyIndependentC6Rejected as exc:
        raise ExactIndependentC6ArchiveCoreRejected(str(exc)) from exc
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        _reject("independent C6 artifact identity collided")
    store[reference["artifact_id"]] = (copy_exact(reference), raw)


def execute(source_id, source_schema, source_root_raw,
            fusion, braided, rows, environment, *, contract_proposition):
    """Run one fresh independent F/R process and mint scoped receipts."""
    input_state = C6._input_document(source_id, fusion, braided)
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = C6._implementation_snapshot()
    clean = C6._scrubbed_environment(environment)
    try:
        runtime = RUNTIME.observe(
            clean, observation_context=RUNTIME.OBSERVATION_CONTEXT,
            operational_timeout_seconds=None, repo=C6._REPO)
        kernel, kernel_raw = C6._run_kernel(input_state, runtime, clean)
    except C6.CausalFamilyIndependentC6Unavailable as exc:
        raise ExactIndependentC6ArchiveCoreUnavailable(
            "independent C6 kernel did not close") from exc
    except (
            C6.CausalFamilyIndependentC6Rejected,
            jsonschema.ValidationError,
            KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 runtime or kernel contract changed") from exc
    except (OSError, RuntimeError) as exc:
        raise ExactIndependentC6ArchiveCoreUnavailable(
            "independent C6 runtime observation was unavailable") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    kernel_reference = CONTRACT.artifact_reference(
        C6.KERNEL_PREFIX + C6._sha256(kernel_raw), C6.KERNEL_SCHEMA, kernel_raw)
    source_reference = CONTRACT.artifact_reference(
        source_id, source_schema, source_root_raw)
    f_by_id = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_by_id = {
        row["presentation_id"]: row["braided"]
        for row in kernel["braided_results"]}
    artifacts = {}
    for reference, raw in (
            (source_reference, source_root_raw),
            (implementation_reference, implementation_raw),
            (runtime_reference, runtime_raw),
            (input_state["reference"], input_state["raw"]),
            (kernel_reference, kernel_raw)):
        _put(artifacts, reference, raw)
    for component in implementation["body"]["components"]:
        _put(
            artifacts, component["artifact"],
            sources[component["logical_name"]])
    output_rows = []
    for row in rows:
        subject = row["subject"]
        presentation_id = subject["artifact_id"]
        fusion_stage = f_by_id[presentation_id]
        braided_stage = r_by_id[presentation_id]
        outcome = (
            fusion_stage["outcome"] if fusion_stage["outcome"] != "PROVED"
            else braided_stage["outcome"])
        trace = [{
            "predicate_id": "contract",
            "outcome": "PROVED",
            "evidence_artifacts": [input_state["reference"]],
        }, {
            "predicate_id": "fusion_coherence",
            "outcome": fusion_stage["outcome"],
            "evidence_artifacts": [kernel_reference],
        }]
        if fusion_stage["outcome"] == "PROVED":
            trace.append({
                "predicate_id": "braided_coherence",
                "outcome": braided_stage["outcome"],
                "evidence_artifacts": [kernel_reference],
            })
        primary = row["primary_receipt"]
        receipt = CONTRACT.build_independent_object_receipt(
            subject=subject,
            proposition_profile=PROPOSITION_PROFILE,
            verification_route_profile=ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary["body"]["implementation"][
                "artifact_id"],
            predicate_plan=_predicate_plan(contract_proposition),
            execution_trace=trace,
            outcome=outcome)
        receipt_raw = CI.canonical_bytes(receipt)
        receipt_reference = CONTRACT.document_reference(receipt)
        for reference, raw in (
                (subject, row["subject_raw"]),
                (row["primary_receipt_reference"], row["primary_receipt_raw"]),
                (receipt_reference, receipt_raw)):
            _put(artifacts, reference, raw)
        output_rows.append({
            "coordinates": copy_exact(row["coordinates"]),
            "subject": copy_exact(subject),
            "primary_receipt": copy_exact(row["primary_receipt_reference"]),
            "independent_receipt": receipt_reference,
            "fusion_outcome": fusion_stage["outcome"],
            "braided_outcome": braided_stage["outcome"],
            "outcome": outcome,
        })
    return {
        "source_reference": source_reference,
        "implementation": implementation,
        "implementation_reference": implementation_reference,
        "runtime_reference": runtime_reference,
        "input_reference": input_state["reference"],
        "kernel_reference": kernel_reference,
        "kernel": kernel,
        "rows": output_rows,
        "artifacts": artifacts,
    }


def validate_reopened(
        resolved, root_id, artifact_index, source_id, source_schema,
        source_root_raw, source_rows, body, *, contract_proposition):
    """Replay the independent implementation, kernel, and receipt joins."""
    indexed = {row["artifact_id"]: row for row in artifact_index}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if len(indexed) != len(artifact_index) or set(indexed) != physical:
        _reject("independent C6 index differs from its physical closure")
    source_reference = CONTRACT.artifact_reference(
        source_id, source_schema, source_root_raw)
    if (
            body["source_verification"] != source_reference or
            resolved.artifact_bytes(source_id) != source_root_raw):
        _reject("independent C6 copied source root changed")
    fusion = [{"presentation": row["subject"],
               "spec": _subject_loader(row["subject_raw"])}
              for row in source_rows]
    braided = [{**row, "parent_fusion_presentation": row["presentation"]}
               for row in fusion]
    input_state = C6._input_document(source_id, fusion, braided)
    if (
            body["kernel_input"] != input_state["reference"] or
            resolved.artifact_bytes(input_state["reference"]["artifact_id"]) !=
                input_state["raw"]):
        _reject("independent C6 input changed")
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = C6._implementation_snapshot()
    if (
            body["independent_implementation"] != implementation_reference or
            resolved.artifact_bytes(implementation_reference["artifact_id"]) !=
                implementation_raw):
        _reject("independent C6 implementation changed")
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        if resolved.artifact_bytes(reference["artifact_id"]) != sources[
                component["logical_name"]]:
            _reject("independent C6 component bytes changed")
    runtime_raw = resolved.artifact_bytes(body["runtime_contract"]["artifact_id"])
    runtime = _runtime_loader(runtime_raw)
    if CONTRACT.artifact_reference(
            runtime["attestation_id"], RUNTIME.SCHEMA,
            runtime_raw) != body["runtime_contract"]:
        _reject("independent C6 runtime reference changed")
    kernel_raw = resolved.artifact_bytes(body["kernel_result"]["artifact_id"])
    kernel = C6._validate_kernel(
        _canonical_loader(kernel_raw), input_state["document"])
    expected_kernel = CONTRACT.artifact_reference(
        C6.KERNEL_PREFIX + C6._sha256(kernel_raw), C6.KERNEL_SCHEMA, kernel_raw)
    if expected_kernel != body["kernel_result"]:
        _reject("independent C6 kernel reference changed")
    f_by_id = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_by_id = {
        row["presentation_id"]: row["braided"]
        for row in kernel["braided_results"]}
    recursively_referenced = {
        source_reference["artifact_id"]: source_reference,
        implementation_reference["artifact_id"]: implementation_reference,
        body["runtime_contract"]["artifact_id"]: body["runtime_contract"],
        body["kernel_input"]["artifact_id"]: body["kernel_input"],
        body["kernel_result"]["artifact_id"]: body["kernel_result"],
    }
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        recursively_referenced[reference["artifact_id"]] = reference
    receipt_ids = []
    if len(source_rows) != len(body["rows"]):
        _reject("independent C6 row denominator changed")
    for source_row, row in zip(source_rows, body["rows"]):
        if (
                row["coordinates"] != source_row["coordinates"] or
                row["subject"] != source_row["subject"] or
                row["primary_receipt"] !=
                    source_row["primary_receipt_reference"]):
            _reject("independent C6 row changed its primary binding")
        for reference, raw in (
                (row["subject"], source_row["subject_raw"]),
                (row["primary_receipt"], source_row["primary_receipt_raw"])):
            if resolved.artifact_bytes(reference["artifact_id"]) != raw:
                _reject("independent C6 copied primary bytes changed")
            recursively_referenced[reference["artifact_id"]] = reference
        receipt_raw = resolved.artifact_bytes(
            row["independent_receipt"]["artifact_id"])
        receipt = _receipt_loader(receipt_raw)
        primary = source_row["primary_receipt"]
        presentation_id = row["subject"]["artifact_id"]
        if (
                CONTRACT.document_reference(receipt) !=
                    row["independent_receipt"] or
                receipt["body"]["subject"] != row["subject"] or
                receipt["body"]["proposition_profile"] !=
                    PROPOSITION_PROFILE or
                receipt["body"]["verification_route_profile"] !=
                    ROUTE_PROFILE or
                receipt["body"]["parent_receipt_ids"] != [
                    primary["receipt_id"]] or
                receipt["body"]["parent_implementation_ids"] != [
                    primary["body"]["implementation"]["artifact_id"]] or
                receipt["body"]["implementation"] != implementation_reference or
                receipt["body"]["component_closure"] != component_closure or
                receipt["body"]["runtime_contract"] != body["runtime_contract"] or
                receipt["body"]["predicate_plan"] !=
                    _predicate_plan(contract_proposition) or
                [trace["predicate_id"] for trace in receipt["body"][
                    "execution_trace"]] != [
                        "contract", "fusion_coherence", "braided_coherence"] or
                any(trace["outcome"] != "PROVED"
                    for trace in receipt["body"]["execution_trace"]) or
                receipt["body"]["outcome"] != "PROVED" or
                row["fusion_outcome"] != f_by_id[presentation_id]["outcome"] or
                row["braided_outcome"] != r_by_id[presentation_id]["outcome"] or
                row["outcome"] != "PROVED"):
            _reject("independent C6 receipt changed")
        recursively_referenced[row["independent_receipt"][
            "artifact_id"]] = row["independent_receipt"]
        receipt_ids.append(receipt["receipt_id"])
    if set(recursively_referenced) != set(indexed):
        _reject("independent C6 retained an extra or missing artifact")
    if any(indexed[key] != value
           for key, value in recursively_referenced.items()):
        _reject("independent C6 artifact index reference changed")
    return tuple(receipt_ids), kernel
