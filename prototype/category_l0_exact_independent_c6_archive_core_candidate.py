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

from autotqft.backends import exact_runtime as RUNTIME
from autotqft.verification import independent_scalar_c6 as KERNEL
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH


PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
ROUTE_PROFILE = "category-l0-independent-matrix-fusion-braided@v1"
SUBJECT_SCHEMA = "complete-exact-nfr-presentation@v1"
PAIR_SUBJECT_SCHEMAS = {
    "F": "complete-exact-nf-presentation@v1",
    "R": SUBJECT_SCHEMA,
}
PAIR_PROPOSITION_PROFILES = {
    "F": "fusion-category-validity@v1",
    "R": "braided-fusion-category-validity@v1",
}
PAIR_ASSURANCE_ROUTES = {
    "F": "category-l0-two-path-c6-assurance-fusion@v1",
    "R": "category-l0-two-path-c6-assurance-braided@v1",
}
_COMMON_CHILD_PROFILES = {
    "complete-exact-nf-presentation@v1": "application/json",
    SUBJECT_SCHEMA: "application/json",
    CONTRACT.RECEIPT_SCHEMA: "application/json",
    KERNEL.INPUT_SCHEMA: "application/json",
    KERNEL.KERNEL_SCHEMA: "application/json",
    KERNEL.IMPLEMENTATION_SCHEMA: "application/json",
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
        KERNEL.validate_braided_spec(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 subject is not exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != [] or
            not document["F"] or not document["R"]):
        _reject("independent C6 subject is not complete scalar N/F/R")
    return document


def _fusion_subject_loader(raw):
    document = parse_json(raw, "independent C6 fusion subject")
    try:
        KERNEL.validate_fusion_spec(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 fusion subject is not exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != [] or document["R"] != {}):
        _reject("independent C6 fusion subject is not complete scalar N/F")
    return document


def _receipt_loader(raw):
    try:
        return CONTRACT.loads_exact_document(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 receipt is invalid") from exc


def _runtime_loader(raw):
    try:
        return KERNEL.validate_runtime(
            parse_json(raw, "independent C6 runtime"))
    except (
            jsonschema.ValidationError,
            KeyError, OSError, TypeError, ValueError) as exc:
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
        if schema == PAIR_SUBJECT_SCHEMAS["F"]:
            loader = _fusion_subject_loader
        elif schema == SUBJECT_SCHEMA:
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
        KERNEL.reference_matches(reference, raw, "independent C6 evidence")
    except KERNEL.IndependentScalarC6Rejected as exc:
        raise ExactIndependentC6ArchiveCoreRejected(str(exc)) from exc
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        _reject("independent C6 artifact identity collided")
    store[reference["artifact_id"]] = (copy_exact(reference), raw)


def _kernel_execution(source_id, source_schema, source_root_raw,
                      fusion, braided, environment):
    """Run the common independent kernel and collect its exact closure."""
    input_state = KERNEL.build_input(source_id, fusion, braided)
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = KERNEL.implementation_snapshot()
    clean = KERNEL.scrubbed_environment(environment)
    try:
        runtime = KERNEL.observe_runtime(clean)
        kernel, kernel_raw = KERNEL.run_kernel(input_state, runtime, clean)
    except KERNEL.IndependentScalarC6Unavailable as exc:
        raise ExactIndependentC6ArchiveCoreUnavailable(
            "independent C6 kernel did not close") from exc
    except (
            KERNEL.IndependentScalarC6Rejected,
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
        KERNEL.KERNEL_PREFIX + KERNEL.sha256(kernel_raw),
        KERNEL.KERNEL_SCHEMA, kernel_raw)
    source_reference = CONTRACT.artifact_reference(
        source_id, source_schema, source_root_raw)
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
    return {
        "source_reference": source_reference,
        "implementation": implementation,
        "implementation_reference": implementation_reference,
        "component_closure": component_closure,
        "runtime_reference": runtime_reference,
        "input_state": input_state,
        "kernel_reference": kernel_reference,
        "kernel": kernel,
        "artifacts": artifacts,
    }


def execute(source_id, source_schema, source_root_raw,
            fusion, braided, rows, environment, *, contract_proposition):
    """Run one fresh independent F/R process and mint scoped receipts."""
    common = _kernel_execution(
        source_id, source_schema, source_root_raw,
        fusion, braided, environment)
    input_state = common["input_state"]
    implementation = common["implementation"]
    implementation_reference = common["implementation_reference"]
    component_closure = common["component_closure"]
    runtime_reference = common["runtime_reference"]
    kernel_reference = common["kernel_reference"]
    kernel = common["kernel"]
    f_by_id = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_by_id = {
        row["presentation_id"]: row["braided"]
        for row in kernel["braided_results"]}
    artifacts = common["artifacts"]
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
        "source_reference": common["source_reference"],
        "implementation": implementation,
        "implementation_reference": implementation_reference,
        "runtime_reference": runtime_reference,
        "input_reference": input_state["reference"],
        "kernel_reference": kernel_reference,
        "kernel": kernel,
        "rows": output_rows,
        "artifacts": artifacts,
    }


def _pair_presentation(reference, raw, level):
    expected_schema = PAIR_SUBJECT_SCHEMAS.get(level)
    if expected_schema is None or reference.get(
            "artifact_schema") != expected_schema:
        _reject("independent C6 pair has an invalid " + level + " profile")
    try:
        KERNEL.reference_matches(
            reference, raw, "independent C6 pair " + level + " subject")
        document = parse_json(raw, "independent C6 pair " + level + " subject")
        (KERNEL.validate_fusion_spec if level == "F" else
         KERNEL.validate_braided_spec)(document)
    except (
            KERNEL.IndependentScalarC6Rejected,
            KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC6ArchiveCoreRejected(
            "independent C6 pair has an invalid " + level + " subject") \
            from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != [] or
            (level == "F" and document["R"] != {})):
        _reject("independent C6 pair left the complete scalar profile")
    return document


def _pair_primary_receipt(reference, raw, subject, level,
                          *, fusion_receipt_id=None):
    receipt = _receipt_loader(raw)
    if CONTRACT.document_reference(receipt) != reference:
        _reject("independent C6 pair primary receipt bytes changed")
    expected_role = "primary_exact" if level == "F" else "dependent_exact"
    expected_parents = [] if level == "F" else [fusion_receipt_id]
    body = receipt["body"]
    if (
            body["subject"] != subject or
            body["verifier_role"] != expected_role or
            body["verification_scope"] != "one_closed_presentation" or
            body["proposition_profile"] != PAIR_PROPOSITION_PROFILES[level] or
            body["outcome"] != "PROVED" or
            body["parent_receipt_ids"] != expected_parents):
        _reject("independent C6 pair lacks its exact positive receipt chain")
    return receipt


def _pair_join_implementation(repo=None):
    relative = "prototype/category_l0_exact_independent_c6_archive_core_candidate.py"
    snapshot_repo = KERNEL.REPO if repo is None else os.fspath(repo)
    try:
        raw = open(os.path.join(snapshot_repo, relative), "rb").read()
    except OSError as exc:
        raise ExactIndependentC6ArchiveCoreUnavailable(
            "independent C6 pair join implementation is unavailable") from exc
    reference = KERNEL.component_reference(relative, raw)
    return reference, raw


def _assurance_plan(level):
    return [{
        "predicate_id": "exact_evidence_binding",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-%s-primary-independent-evidence-binding@v1" %
            level.lower(),
    }, {
        "predicate_id": "two_path_local_validity_join",
        "cost_class": "C6_independent_replay",
        "depends_on": ["exact_evidence_binding"],
        "proposition": "two-path-%s-local-validity-assurance@v1" %
            level.lower(),
    }]


def _assurance_receipt(
        level, subject, primary, primary_reference, independent,
        independent_reference, common, join_reference, join_closure,
        *, fusion_assurance_reference=None):
    evidence = sorted([
        subject, primary_reference, independent_reference,
        common["input_state"]["reference"], common["kernel_reference"],
    ] + ([] if fusion_assurance_reference is None else [
        fusion_assurance_reference]), key=lambda row: row["artifact_id"])
    trace = [{
        "predicate_id": "exact_evidence_binding",
        "outcome": "PROVED",
        "evidence_artifacts": evidence,
    }, {
        "predicate_id": "two_path_local_validity_join",
        "outcome": "PROVED",
        "evidence_artifacts": sorted([
            primary_reference, independent_reference,
        ] + ([] if fusion_assurance_reference is None else [
            fusion_assurance_reference]), key=lambda row: row["artifact_id"]),
    }]
    return CONTRACT.build_assurance_composite_receipt(
        subject=subject,
        proposition_profile=PAIR_PROPOSITION_PROFILES[level],
        verification_route_profile=PAIR_ASSURANCE_ROUTES[level],
        runtime_contract=common["runtime_reference"],
        implementation=join_reference,
        component_closure=join_closure,
        parent_receipt_ids=sorted([
            primary["receipt_id"], independent["receipt_id"]]),
        parent_implementation_ids=sorted([
            primary["body"]["implementation"]["artifact_id"],
            independent["body"]["implementation"]["artifact_id"],
        ]),
        predicate_plan=_assurance_plan(level), execution_trace=trace,
        outcome="PROVED")


def _build_pair_receipts(
        pair, common, fusion_primary, braided_primary,
        *, implementation_repo=None):
    f_stage = common["kernel"]["fusion_results"][0]["fusion"]
    r_kernel = common["kernel"]["braided_results"][0]
    f_trace = KERNEL.fusion_trace(
        f_stage, common["input_state"]["reference"],
        common["kernel_reference"])
    fusion_independent = CONTRACT.build_independent_object_receipt(
        subject=pair["fusion_subject"],
        proposition_profile=PAIR_PROPOSITION_PROFILES["F"],
        verification_route_profile=KERNEL.ROUTE_PROFILE["F"],
        runtime_contract=common["runtime_reference"],
        implementation=common["implementation_reference"],
        component_closure=common["component_closure"],
        primary_receipt_id=fusion_primary["receipt_id"],
        primary_implementation_id=fusion_primary["body"]["implementation"]
            ["artifact_id"],
        predicate_plan=KERNEL.predicate_plan("F"), execution_trace=f_trace,
        outcome=f_stage["outcome"])
    fusion_independent_raw = CI.canonical_bytes(fusion_independent)
    fusion_independent_reference = CONTRACT.document_reference(
        fusion_independent)
    r_trace = KERNEL.braided_trace(
        r_kernel["fusion_parent"], r_kernel["braided"],
        common["input_state"]["reference"], common["kernel_reference"],
        fusion_independent_reference)
    braided_outcome = KERNEL.braided_outcome(r_kernel)
    braided_independent = CONTRACT.build_independent_object_receipt(
        subject=pair["braided_subject"],
        proposition_profile=PAIR_PROPOSITION_PROFILES["R"],
        verification_route_profile=KERNEL.ROUTE_PROFILE["R"],
        runtime_contract=common["runtime_reference"],
        implementation=common["implementation_reference"],
        component_closure=common["component_closure"],
        primary_receipt_id=braided_primary["receipt_id"],
        primary_implementation_id=braided_primary["body"]["implementation"]
            ["artifact_id"],
        predicate_plan=KERNEL.predicate_plan("R"), execution_trace=r_trace,
        outcome=braided_outcome)
    braided_independent_raw = CI.canonical_bytes(braided_independent)
    braided_independent_reference = CONTRACT.document_reference(
        braided_independent)
    if (
            fusion_independent["body"]["outcome"] != "PROVED" or
            braided_independent["body"]["outcome"] != "PROVED"):
        _reject(
            "independent C6 pair cannot compose a non-positive replay")
    join_reference, join_raw = _pair_join_implementation(
        implementation_repo)
    join_closure = sorted(
        [join_reference, *common["component_closure"]],
        key=lambda row: row["artifact_id"])
    fusion_assurance = _assurance_receipt(
        "F", pair["fusion_subject"], fusion_primary,
        pair["fusion_receipt_reference"], fusion_independent,
        fusion_independent_reference, common, join_reference, join_closure)
    fusion_assurance_raw = CI.canonical_bytes(fusion_assurance)
    fusion_assurance_reference = CONTRACT.document_reference(fusion_assurance)
    braided_assurance = _assurance_receipt(
        "R", pair["braided_subject"], braided_primary,
        pair["braided_receipt_reference"], braided_independent,
        braided_independent_reference, common, join_reference, join_closure,
        fusion_assurance_reference=fusion_assurance_reference)
    braided_assurance_raw = CI.canonical_bytes(braided_assurance)
    braided_assurance_reference = CONTRACT.document_reference(
        braided_assurance)
    return {
        "fusion_independent": fusion_independent,
        "fusion_independent_raw": fusion_independent_raw,
        "fusion_independent_reference": fusion_independent_reference,
        "braided_independent": braided_independent,
        "braided_independent_raw": braided_independent_raw,
        "braided_independent_reference": braided_independent_reference,
        "fusion_assurance": fusion_assurance,
        "fusion_assurance_raw": fusion_assurance_raw,
        "fusion_assurance_reference": fusion_assurance_reference,
        "braided_assurance": braided_assurance,
        "braided_assurance_raw": braided_assurance_raw,
        "braided_assurance_reference": braided_assurance_reference,
        "join_reference": join_reference,
        "join_raw": join_raw,
    }


def execute_primary_pair(source_id, source_schema, source_root_raw, pair,
                         environment):
    """Run one F/R kernel and mint genuine F and R two-path receipts."""
    required = {
        "fusion_subject", "fusion_subject_raw", "fusion_receipt",
        "fusion_receipt_raw", "fusion_receipt_reference",
        "braided_subject", "braided_subject_raw", "braided_receipt",
        "braided_receipt_raw", "braided_receipt_reference",
    }
    if not isinstance(pair, dict) or set(pair) != required:
        _reject("independent C6 pair input shape changed")
    fusion_spec = _pair_presentation(
        pair["fusion_subject"], pair["fusion_subject_raw"], "F")
    braided_spec = _pair_presentation(
        pair["braided_subject"], pair["braided_subject_raw"], "R")
    if any(
            CI.canonical_bytes(braided_spec[field]) !=
                CI.canonical_bytes(fusion_spec[field])
            for field in (
                "schema", "indexing", "labels", "unit", "N", "F",
                "unrecognised", "multiplicity_free")):
        _reject("independent C6 pair R subject changed its exact F parent")
    fusion_primary = _pair_primary_receipt(
        pair["fusion_receipt_reference"], pair["fusion_receipt_raw"],
        pair["fusion_subject"], "F")
    braided_primary = _pair_primary_receipt(
        pair["braided_receipt_reference"], pair["braided_receipt_raw"],
        pair["braided_subject"], "R",
        fusion_receipt_id=fusion_primary["receipt_id"])
    if (
            fusion_primary != pair["fusion_receipt"] or
            braided_primary != pair["braided_receipt"]):
        _reject("independent C6 pair receipt document changed")
    fusion = [{
        "presentation": pair["fusion_subject"], "spec": fusion_spec}]
    braided = [{
        "presentation": pair["braided_subject"],
        "parent_fusion_presentation": pair["fusion_subject"],
        "spec": braided_spec,
    }]
    common = _kernel_execution(
        source_id, source_schema, source_root_raw,
        fusion, braided, environment)
    receipts = _build_pair_receipts(
        pair, common, fusion_primary, braided_primary)
    for reference, raw in (
            (pair["fusion_subject"], pair["fusion_subject_raw"]),
            (pair["braided_subject"], pair["braided_subject_raw"]),
            (pair["fusion_receipt_reference"], pair["fusion_receipt_raw"]),
            (pair["braided_receipt_reference"], pair["braided_receipt_raw"]),
            (receipts["fusion_independent_reference"],
             receipts["fusion_independent_raw"]),
            (receipts["braided_independent_reference"],
             receipts["braided_independent_raw"]),
            (receipts["fusion_assurance_reference"],
             receipts["fusion_assurance_raw"]),
            (receipts["braided_assurance_reference"],
             receipts["braided_assurance_raw"]),
            (receipts["join_reference"], receipts["join_raw"])):
        _put(common["artifacts"], reference, raw)
    common["pair"] = {
        "fusion": {
            "subject": pair["fusion_subject"],
            "primary_receipt": pair["fusion_receipt_reference"],
            "independent_receipt": receipts[
                "fusion_independent_reference"],
            "assurance_receipt": receipts["fusion_assurance_reference"],
            "outcome": receipts["fusion_assurance"]["body"]["outcome"],
        },
        "braided": {
            "subject": pair["braided_subject"],
            "parent_fusion_subject": pair["fusion_subject"],
            "primary_receipt": pair["braided_receipt_reference"],
            "independent_receipt": receipts[
                "braided_independent_reference"],
            "independent_fusion_receipt": receipts[
                "fusion_independent_reference"],
            "fusion_assurance_receipt": receipts[
                "fusion_assurance_reference"],
            "assurance_receipt": receipts["braided_assurance_reference"],
            "outcome": receipts["braided_assurance"]["body"]["outcome"],
        },
    }
    common["join_implementation_reference"] = receipts["join_reference"]
    return common


def validate_primary_pair_reopened(
        resolved, root_id, artifact_index, source_id, source_schema,
        source_root_raw, pair, body, *, implementation_repo=None):
    """Deep-replay one F/R chain against its selected source checkout."""
    indexed = {row["artifact_id"]: row for row in artifact_index}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if len(indexed) != len(artifact_index) or set(indexed) != physical:
        _reject("independent C6 pair index differs from its physical closure")
    source_reference = CONTRACT.artifact_reference(
        source_id, source_schema, source_root_raw)
    if (
            body["source_discovery"] != source_reference or
            resolved.artifact_bytes(source_id) != source_root_raw):
        _reject("independent C6 pair copied source root changed")
    fusion_spec = _pair_presentation(
        pair["fusion_subject"], pair["fusion_subject_raw"], "F")
    braided_spec = _pair_presentation(
        pair["braided_subject"], pair["braided_subject_raw"], "R")
    if any(
            CI.canonical_bytes(braided_spec[field]) !=
                CI.canonical_bytes(fusion_spec[field])
            for field in (
                "schema", "indexing", "labels", "unit", "N", "F",
                "unrecognised", "multiplicity_free")):
        _reject("independent C6 reopened pair changed its F parent")
    fusion_primary = _pair_primary_receipt(
        pair["fusion_receipt_reference"], pair["fusion_receipt_raw"],
        pair["fusion_subject"], "F")
    braided_primary = _pair_primary_receipt(
        pair["braided_receipt_reference"], pair["braided_receipt_raw"],
        pair["braided_subject"], "R",
        fusion_receipt_id=fusion_primary["receipt_id"])
    if (
            fusion_primary != pair["fusion_receipt"] or
            braided_primary != pair["braided_receipt"]):
        _reject("independent C6 reopened pair receipt document changed")
    fusion = [{
        "presentation": pair["fusion_subject"], "spec": fusion_spec}]
    braided = [{
        "presentation": pair["braided_subject"],
        "parent_fusion_presentation": pair["fusion_subject"],
        "spec": braided_spec,
    }]
    input_state = KERNEL.build_input(source_id, fusion, braided)
    if (
            body["kernel_input"] != input_state["reference"] or
            resolved.artifact_bytes(input_state["reference"]["artifact_id"]) !=
                input_state["raw"]):
        _reject("independent C6 pair input changed")
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = KERNEL.implementation_snapshot(
         implementation_repo)
    if (
            body["independent_implementation"] != implementation_reference or
            resolved.artifact_bytes(implementation_reference[
                "artifact_id"]) != implementation_raw):
        _reject("independent C6 pair implementation changed")
    expected_artifacts = {
        source_reference["artifact_id"]: (source_reference, source_root_raw),
        implementation_reference["artifact_id"]: (
            implementation_reference, implementation_raw),
    }
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        raw = sources[component["logical_name"]]
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("independent C6 pair component bytes changed")
        expected_artifacts[reference["artifact_id"]] = (reference, raw)
    runtime_raw = resolved.artifact_bytes(body["runtime_contract"][
        "artifact_id"])
    runtime = _runtime_loader(runtime_raw)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    if runtime_reference != body["runtime_contract"]:
        _reject("independent C6 pair runtime reference changed")
    kernel_raw = resolved.artifact_bytes(body["kernel_result"]["artifact_id"])
    kernel = KERNEL.validate_kernel(
        _canonical_loader(kernel_raw), input_state["document"])
    kernel_reference = CONTRACT.artifact_reference(
        KERNEL.KERNEL_PREFIX + KERNEL.sha256(kernel_raw),
        KERNEL.KERNEL_SCHEMA, kernel_raw)
    if kernel_reference != body["kernel_result"]:
        _reject("independent C6 pair kernel reference changed")
    common = {
        "implementation_reference": implementation_reference,
        "component_closure": component_closure,
        "runtime_reference": runtime_reference,
        "input_state": input_state,
        "kernel_reference": kernel_reference,
        "kernel": kernel,
    }
    receipts = _build_pair_receipts(
        pair, common, fusion_primary, braided_primary,
        implementation_repo=implementation_repo)
    expected_paths = {
        "fusion": {
            "subject": pair["fusion_subject"],
            "primary_receipt": pair["fusion_receipt_reference"],
            "independent_receipt": receipts[
                "fusion_independent_reference"],
            "assurance_receipt": receipts["fusion_assurance_reference"],
            "outcome": receipts["fusion_assurance"]["body"]["outcome"],
        },
        "braided": {
            "subject": pair["braided_subject"],
            "parent_fusion_subject": pair["fusion_subject"],
            "primary_receipt": pair["braided_receipt_reference"],
            "independent_receipt": receipts[
                "braided_independent_reference"],
            "independent_fusion_receipt": receipts[
                "fusion_independent_reference"],
            "fusion_assurance_receipt": receipts[
                "fusion_assurance_reference"],
            "assurance_receipt": receipts["braided_assurance_reference"],
            "outcome": receipts["braided_assurance"]["body"]["outcome"],
        },
    }
    if (
            body["paths"] != expected_paths or
            body["join_implementation"] != receipts["join_reference"]):
        _reject("independent C6 pair receipt paths changed")
    for reference, raw in (
            (runtime_reference, runtime_raw),
            (input_state["reference"], input_state["raw"]),
            (kernel_reference, kernel_raw),
            (pair["fusion_subject"], pair["fusion_subject_raw"]),
            (pair["braided_subject"], pair["braided_subject_raw"]),
            (pair["fusion_receipt_reference"], pair["fusion_receipt_raw"]),
            (pair["braided_receipt_reference"], pair["braided_receipt_raw"]),
            (receipts["fusion_independent_reference"],
             receipts["fusion_independent_raw"]),
            (receipts["braided_independent_reference"],
             receipts["braided_independent_raw"]),
            (receipts["fusion_assurance_reference"],
             receipts["fusion_assurance_raw"]),
            (receipts["braided_assurance_reference"],
             receipts["braided_assurance_raw"]),
            (receipts["join_reference"], receipts["join_raw"])):
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("independent C6 pair artifact bytes changed")
        expected_artifacts[reference["artifact_id"]] = (reference, raw)
    if (
            set(expected_artifacts) != set(indexed) or
            any(indexed[identity] != value[0]
                for identity, value in expected_artifacts.items())):
        _reject("independent C6 pair retained an extra or missing artifact")
    return {
        "fusion_primary_receipt_id": fusion_primary["receipt_id"],
        "fusion_independent_receipt_id": receipts[
            "fusion_independent"]["receipt_id"],
        "fusion_assurance_receipt_id": receipts[
            "fusion_assurance"]["receipt_id"],
        "braided_primary_receipt_id": braided_primary["receipt_id"],
        "braided_independent_receipt_id": receipts[
            "braided_independent"]["receipt_id"],
        "braided_assurance_receipt_id": receipts[
            "braided_assurance"]["receipt_id"],
        "kernel": kernel,
    }


def validate_reopened(
        resolved, root_id, artifact_index, source_id, source_schema,
        source_root_raw, source_rows, body, *, contract_proposition,
        implementation_repo=None):
    """Replay implementation, kernel, and receipts from one source checkout."""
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
    input_state = KERNEL.build_input(source_id, fusion, braided)
    if (
            body["kernel_input"] != input_state["reference"] or
            resolved.artifact_bytes(input_state["reference"]["artifact_id"]) !=
                input_state["raw"]):
        _reject("independent C6 input changed")
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = KERNEL.implementation_snapshot(
         implementation_repo)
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
    kernel = KERNEL.validate_kernel(
        _canonical_loader(kernel_raw), input_state["document"])
    expected_kernel = CONTRACT.artifact_reference(
        KERNEL.KERNEL_PREFIX + KERNEL.sha256(kernel_raw),
        KERNEL.KERNEL_SCHEMA, kernel_raw)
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
