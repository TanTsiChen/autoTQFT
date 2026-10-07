"""Read original complete primary and parent-dependent category evidence.

This module checks recorded subjects, complete traces, source and parent joins.
It performs no verification, source snapshot or new receipt production. Fresh
mathematics and records are owned by verification.category/category_execution.
"""

import hashlib
from pathlib import PurePosixPath

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT


KERNEL_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
COEFFICIENT_COORDINATES_SCHEMA = "coefficient-home-coordinates@v1"
SPLITTING_BASIS_SCHEMA = "complete-splitting-basis@v1"
NEAR_GROUP_SOURCE_SCHEMAS = (
    "cyclic-near-group-exact-invariants@v1-candidate",
    "abelian-near-group-exact-invariants@v1-candidate",
)
KERNEL_SCOPE = (
    "one_frozen_closed_presentation_only_no_solver_no_set_claim")
IMPLEMENTATION_SCHEMA = (
    "scientific-closed-object-implementation@v1-candidate")

CHILD_ROUTE = (
    "shared-process-local-batch-parent-dependent-scalar-or-matrix-hexagon@v1")
CHILD_KERNEL_SCHEMA = "scientific-braided-child-kernel@v1-candidate"
CHILD_KERNEL_SCOPE = (
    "one_complete_r_child_bound_to_one_proved_fusion_parent_no_fusion_replay")
CHILD_PARENT_PROPOSITION_PROFILE = "fusion-category-validity@v1"
CHILD_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
CHILD_VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1")

PROPOSITION_PROFILES = {
    "fusion_category": "fusion-category-validity@v1",
    "braided_fusion_category": "braided-fusion-category-validity@v1",
}
_IMPLEMENTATION_PROFILES = {
    False: "exact-spec-v3-scalar-or-multiplicity-closed-object@v1",
    True: "exact-spec-v3-scalar-braided-closed-object@v1",
}
BATCH_SCHEMA = (
    "scientific-local-verification-batch-kernel@v1-candidate")
BATCH_SCOPE = (
    "one_immutable_batch_one_process_item_scoped_exact_local_verification")
CAMPAIGN_BATCH_SCHEMA = (
    "scientific-local-verification-campaign-batch@v1-candidate")
CAMPAIGN_BATCH_SCOPE = (
    "one_immutable_batch_in_one_bound_persistent_exact_worker")

BATCH_IMPLEMENTATION_SCHEMA = "scientific-local-verification-batch-implementation@v1-candidate"
CAMPAIGN_IMPLEMENTATION_SCHEMA = (
    "scientific-local-verification-campaign-implementation@v1-candidate")




BATCH_PRIMARY_ROUTES = {
    "scalar@v1": "shared-process-local-batch-exact-scalar-closed-object@v1",
    "multiplicity@v2": "shared-process-local-batch-exact-matrix-closed-object@v1",
    "UNKNOWN": "shared-process-local-batch-exact-closed-object-input-contract@v1",
}
_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
}


class ClosedObjectRejected(ValueError):
    """The frozen subject, kernel, or typed receipt contract failed."""


class BatchProtocolRejected(ClosedObjectRejected):
    """One shared-kernel invariant failed; no sibling proof may be retained."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _implementation_kind(profile):
    if profile in _IMPLEMENTATION_PROFILES.values():
        return "closed-object", IMPLEMENTATION_SCHEMA
    if profile == "exact-parent-bound-scalar-or-matrix-braided-child@v1":
        return "braided-child", "scientific-braided-child-implementation@v1-candidate"
    if profile == "exact-local-primary-batch@v1":
        return "local-verification-batch", BATCH_IMPLEMENTATION_SCHEMA
    if profile == "exact-local-c1-c4-c5-persistent-worker@v1":
        return "local-verification-campaign", CAMPAIGN_IMPLEMENTATION_SCHEMA
    raise ClosedObjectRejected("unknown exact-verifier implementation profile")


def loads_recorded_implementation(raw, *, scalar_only=None, dependent=False):
    """Check the recorded contract, not a fingerprint of today's source files."""
    document = CI.loads_canonical_document(raw, "closed-object implementation")
    body = document.get("body", {})
    profiles = (("exact-parent-bound-scalar-or-matrix-braided-child@v1",
                 "exact-local-c1-c4-c5-persistent-worker@v1") if dependent else
                (*_IMPLEMENTATION_PROFILES.values(), "exact-local-primary-batch@v1",
                 "exact-local-c1-c4-c5-persistent-worker@v1"))
    if not isinstance(body, dict) or body.get("implementation_profile") not in profiles:
        raise ClosedObjectRejected("retained implementation profile is unknown")
    observed_scalar = body["implementation_profile"] == _IMPLEMENTATION_PROFILES[True]
    namespace, schema = _implementation_kind(body["implementation_profile"])
    if scalar_only is not None and (type(scalar_only) is not bool or scalar_only != observed_scalar):
        raise ClosedObjectRejected("retained implementation uses a different verifier profile")
    rows = body.get("components")
    if not isinstance(rows, list):
        raise ClosedObjectRejected("retained implementation component closure is malformed")
    names, identities = set(), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"logical_name", "artifact"}:
            raise ClosedObjectRejected("retained implementation component is malformed")
        name = row["logical_name"]
        if (not isinstance(name, str) or not name or name in names or
                PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or
                PurePosixPath(name).as_posix() != name or "\\" in name):
            raise ClosedObjectRejected("retained implementation logical name is invalid")
        reference = REFERENCE.validate(row["artifact"])
        if reference["artifact_id"] in identities:
            raise ClosedObjectRejected("retained implementation component binding changed")
        names.add(name)
        identities.add(reference["artifact_id"])
    sources = body.get("sources")
    if sources is not None:
        if rows or not isinstance(sources, dict) or not sources:
            raise ClosedObjectRejected("retained implementation needs one source representation")
        for name, source in sources.items():
            if (not isinstance(name, str) or not name or "\\" in name or
                    PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or
                    PurePosixPath(name).as_posix() != name or not isinstance(source, str)):
                raise ClosedObjectRejected("retained source entry is malformed")
    elif not rows:
        raise ClosedObjectRejected("retained implementation has no actual source")
    identity = namespace + "-implementation-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-" + namespace + "-implementation@v1", body]))
    if document.get("schema") != schema or document.get("implementation_id") != identity:
        raise ClosedObjectRejected("retained implementation binding changed")
    return document


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or "outcome" not in stage:
        raise ClosedObjectRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ClosedObjectRejected(label + " kernel outcome is unknown")


def _validate_kernel_trace(kernel, categorical_profile=None, *, scalar_only=False, dependent=False):
    """Check the two fixed proof routes, not their mathematical predicates."""
    rejected = BraidedChildRejected if dependent else ClosedObjectRejected
    label = "braided-child" if dependent else "closed-object"
    middle = "parent_binding" if dependent else "fusion"
    required = {
        "schema", "indexing", "contract", middle, "braided", "outcome",
    }
    if not dependent:
        required.add("categorical_profile")
    if not isinstance(kernel, dict) or not required <= kernel.keys():
        raise rejected(label + " kernel fields changed")
    schema = CHILD_KERNEL_SCHEMA if dependent else KERNEL_SCHEMA
    if kernel["schema"] != schema:
        raise rejected(label + " kernel scope changed")
    if not dependent and kernel["categorical_profile"] != categorical_profile:
        raise ClosedObjectRejected("closed-object kernel profile changed")
    if kernel["indexing"] not in {"scalar@v1", "multiplicity@v2", "UNKNOWN"}:
        raise rejected(label + " kernel indexing changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise rejected(label + " kernel outcome is unknown")
    # Primary: contract -> F -> optional R. Dependent: contract -> NF binding
    # -> R, without recomputing F. Every non-proof stops its own route.
    outcome = "PROVED"
    for name in ("contract", middle, "braided"):
        if outcome != "PROVED" or (name == "braided" and categorical_profile == "fusion_category"):
            if kernel[name] is not None:
                raise rejected(label + " kernel evaluated an unlicensed stage: " + name)
            continue
        _validate_stage(kernel[name], name)
        outcome = kernel[name]["outcome"]
        # Child indexing is established by parent binding, not JSON loading.
        if (name == (middle if dependent else "contract") and
                outcome == "PROVED" and kernel["indexing"] == "UNKNOWN"):
            raise rejected(label + " proved " + name + " omitted its indexing")
        if name == "contract" and scalar_only and kernel["indexing"] != (
                "scalar@v1" if outcome == "PROVED" else "UNKNOWN"):
            raise ClosedObjectRejected("scalar-only kernel changed its indexing")
    if kernel["outcome"] != outcome:
        raise rejected(label + " outcome differs from its final predicate")
    return kernel


def validate_closed_object_kernel(kernel, categorical_profile, *, scalar_only=False):
    """Check the complete stage trace and profile. Diagnostics confer no authority."""
    if categorical_profile not in PROPOSITION_PROFILES:
        raise ClosedObjectRejected("unsupported closed-object profile")
    if scalar_only and categorical_profile != "braided_fusion_category":
        raise ClosedObjectRejected("scalar-only kernel requires the braided profile")
    return _validate_kernel_trace(kernel, categorical_profile, scalar_only=scalar_only)


def validate_kernel_batch(
        document, mode, subject_bindings, categorical_profile, *,
        parent_sha256=None, parent_receipt_sha256=None,
        persistent_worker=False, child_validator=None):
    """Check every subject, parent binding and complete mathematical result.

    Process topology, launch counters and evaluation telemetry are observations,
    not acceptance conditions. Malformed scientific rows still invalidate the
    shared response before any sibling proof can be retained.
    """
    if type(persistent_worker) is not bool or mode not in {"primary", "braided_child"}:
        raise ClosedObjectRejected("local-verification batch transport or mode is invalid")
    if mode == "braided_child" and child_validator is None:
        raise ClosedObjectRejected("dependent batch requires its qualified child validator")
    if (not subject_bindings or any(
            not isinstance(identity, str) or not identity or
            not isinstance(digest, str) or len(digest) != 64 or
            any(c not in "0123456789abcdef" for c in digest)
            for identity, digest in subject_bindings) or
            len({identity for identity, _ in subject_bindings}) != len(subject_bindings)):
        raise ClosedObjectRejected("batch subject bindings are empty, repeated or malformed")
    if not isinstance(document, dict):
        raise ClosedObjectRejected("batch must be an object")
    expected_ids = [identity for identity, _ in subject_bindings]
    if (document.get("schema") != (CAMPAIGN_BATCH_SCHEMA if persistent_worker else BATCH_SCHEMA) or
            document.get("mode") != mode or document.get("item_ids") != expected_ids or
            type(document.get("item_count")) is not int or
            type(document.get("result_count")) is not int or
            document["item_count"] != len(subject_bindings) or
            document["result_count"] != len(subject_bindings) or
            not isinstance(document.get("results"), list) or
            len(document["results"]) != len(subject_bindings)):
        raise ClosedObjectRejected("local-verification batch subject accounting changed")
    if (document.get("parent_sha256") != (None if mode == "primary" else parent_sha256) or
            document.get("parent_receipt_sha256") != (None if mode == "primary" else parent_receipt_sha256)):
        raise ClosedObjectRejected("local-verification batch parent binding changed")
    for (identity, digest), row in zip(subject_bindings, document["results"]):
        if (not isinstance(row, dict) or row.get("item_id") != identity or
                row.get("subject_sha256") != digest or "kernel" not in row):
            raise ClosedObjectRejected("local-verification batch changed an item binding")
        for key in ("coefficient_home_sha256", "splitting_basis_sha256", "near_group_source_sha256"):
            if key in row and (not persistent_worker or mode != "primary" or
                    not isinstance(row[key], str) or len(row[key]) != 64 or
                    any(c not in "0123456789abcdef" for c in row[key])):
                raise ClosedObjectRejected("invalid auxiliary mathematical input binding")
        try:
            if mode == "primary":
                validate_closed_object_kernel(row["kernel"], categorical_profile)
            else:
                child_validator(row["kernel"])
        except (KeyError, TypeError, ValueError) as exc:
            raise BatchProtocolRejected("shared kernel emitted an invalid mathematical result") from exc
    return document


def kernel_reference(kernel):
    """Bind the exact native result bytes shared by single and batch consumers."""
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "closed-object-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _route(indexing, *, scalar_only=False, batch=False):
    if batch:
        if scalar_only:
            raise ClosedObjectRejected("local batch is not the narrow scalar kernel")
        return BATCH_PRIMARY_ROUTES[indexing]
    if scalar_only:
        return "exact-scalar-closed-object@v1"
    return {
        "scalar@v1": "exact-scalar-closed-object@v1",
        "multiplicity@v2": "exact-matrix-closed-object@v1",
        "UNKNOWN": "exact-closed-object-input-contract@v1",
    }[indexing]


def plan_and_trace(kernel, kernel_reference, coefficient_reference=None, *,
                   splitting_reference=None, source_reference=None, batch_reference=None):
    """Account for every required stage and the first non-proof, without solving."""
    kernel_evidence = [kernel_reference]
    if batch_reference is not None:
        kernel_evidence.append(batch_reference)
        if len({ref["artifact_id"] for ref in kernel_evidence}) != len(kernel_evidence):
            raise ClosedObjectRejected("batch evidence identity repeated")
        kernel_evidence.sort(key=lambda ref: ref["artifact_id"])
    input_evidence = list(kernel_evidence)
    input_evidence.extend(ref for ref in (coefficient_reference, splitting_reference, source_reference) if ref is not None)
    input_evidence.sort(key=lambda ref: ref["artifact_id"])
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-spec-v3-contract-and-indexing@v1",
    }]
    if kernel["contract"]["outcome"] != "PROVED":
        return plan, [{
            "predicate_id": "contract",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": input_evidence,
        }]
    plan.append({
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "exact-fusion-category-validity@v1",
    })
    if kernel["categorical_profile"] == "braided_fusion_category":
        plan.append({
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["fusion_coherence"],
            "proposition": "exact-braided-fusion-category-validity@v1",
        })
    trace = [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": input_evidence,
    }, {
        "predicate_id": "fusion_coherence",
        "outcome": kernel["fusion"]["outcome"],
        "evidence_artifacts": kernel_evidence,
    }]
    if kernel["fusion"]["outcome"] != "PROVED":
        return plan, trace
    if kernel["categorical_profile"] == "braided_fusion_category":
        trace.append({
            "predicate_id": "braided_coherence",
            "outcome": kernel["braided"]["outcome"],
            "evidence_artifacts": kernel_evidence,
        })
    return plan, trace


def validate_proof(receipt_raw, kernel_raw, categorical_profile, *, scalar_only=False, batch_raw=None):
    """Join a recorded receipt to its complete exact kernel, without new algebra."""
    receipt = RECEIPT.loads_exact_document(receipt_raw)
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    validate_closed_object_kernel(kernel, categorical_profile, scalar_only=scalar_only)
    reference, expected_raw = kernel_reference(kernel)
    if expected_raw != kernel_raw:
        raise ClosedObjectRejected("retained kernel is not canonical exact JSON")
    body = receipt["body"]
    auxiliary = []
    for schemas, prefix in (((COEFFICIENT_COORDINATES_SCHEMA,), "coefficient-home"),
                            ((SPLITTING_BASIS_SCHEMA,), "splitting-basis"),
                            (NEAR_GROUP_SOURCE_SCHEMAS, "near-group-source")):
        refs = [ref for ref in body["execution_trace"][0]["evidence_artifacts"]
                if ref["artifact_schema"] in schemas]
        if len(refs) > 1 or (refs and (scalar_only or kernel["indexing"] not in {"multiplicity@v2", "UNKNOWN"})):
            raise ClosedObjectRejected("auxiliary proposal changed its matrix-only input scope")
        ref = refs[0] if refs else None
        if ref is not None and (ref["artifact_id"] != prefix + "-sha256-" + ref["sha256"] or
                                ref["media_type"] != "application/json"):
            raise ClosedObjectRejected("auxiliary proposal reference changed")
        auxiliary.append(ref)
    coefficient_reference, splitting_reference, source_reference = auxiliary
    if splitting_reference is not None and source_reference is not None:
        raise ClosedObjectRejected("retained proof has competing coherence witnesses")
    batch_reference = None
    if batch_raw is not None:
        if scalar_only or any(ref is not None for ref in auxiliary):
            raise ClosedObjectRejected("batch evidence crossed its general-kernel input scope")
        batch = CI.loads_canonical_document(batch_raw, "closed-object batch evidence")
        bindings = tuple((row["item_id"], row["subject_sha256"]) for row in batch["results"])
        persistent = batch.get("schema") == CAMPAIGN_BATCH_SCHEMA
        validate_kernel_batch(batch, "primary", bindings, categorical_profile,
                              persistent_worker=persistent)
        matches = [row for row in batch["results"] if row["item_id"] == body["subject"]["artifact_id"]]
        if (len(matches) != 1 or matches[0]["subject_sha256"] != body["subject"]["sha256"] or
                CI.canonical_bytes(matches[0]["kernel"]) != kernel_raw or
                any(key in matches[0] for key in ("coefficient_home_sha256", "splitting_basis_sha256", "near_group_source_sha256"))):
            raise ClosedObjectRejected("retained batch changed this subject or kernel")
        batch_reference = REFERENCE.build(
            ("local-verification-campaign-batch-sha256-" if persistent else
             "local-verification-batch-kernel-sha256-") + _sha256(batch_raw),
            batch["schema"], batch_raw)
    plan, trace = plan_and_trace(
        kernel, reference, coefficient_reference, splitting_reference=splitting_reference,
        source_reference=source_reference, batch_reference=batch_reference)
    # Match the mathematical proof, not a receipt rebuilt with today's
    # incidental metadata fields (historical receipts may have a reuse key).
    expected = {
        "proposition_profile": PROPOSITION_PROFILES[categorical_profile],
        "verification_route_profile": _route(kernel["indexing"], scalar_only=scalar_only, batch=batch_raw is not None),
        "predicate_plan": plan, "execution_trace": trace, "outcome": kernel["outcome"],
    }
    if any(body[key] != value for key, value in expected.items()):
        raise ClosedObjectRejected("retained receipt differs from its complete kernel trace")
    return {"receipt": receipt, "receipt_raw": receipt_raw, "kernel": kernel,
            "kernel_raw": kernel_raw, "kernel_reference": reference}


class ClosedObjectExecution(RECEIPT.ReceiptEvidence):
    """Original primary-scoped receipt evidence."""

    __slots__ = ()

    def __init__(self, receipt_raw, artifact_bytes, *additional_artifacts):
        super().__init__(receipt_raw, artifact_bytes.items(), *additional_artifacts, primary_only=True)

def _recorded_artifacts(receipt, read_artifact):
    """Read the complete direct evidence bytes for either closed-object role."""
    references = RECEIPT.artifact_references(receipt)
    artifacts = {}
    for reference in references.values():
        raw = read_artifact(reference)
        if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"],
                raw, media_type=reference["media_type"]) != reference:
            raise ClosedObjectRejected("retained artifact bytes changed")
        artifacts[reference["artifact_id"]] = raw
    return references, artifacts


def resolve_recorded_execution(receipt_raw, read_artifact):
    """Resolve recorded evidence; do not rerun algebra or grant new authority."""
    receipt = RECEIPT.loads_exact_document(receipt_raw)
    if receipt["schema"] != RECEIPT.SCHEMA:
        raise ClosedObjectRejected("retained root is not a verification receipt")
    body = receipt["body"]
    if body["verifier_role"] != "primary_exact" or body["verification_scope"] != "one_closed_presentation":
        raise ClosedObjectRejected("retained receipt is not one primary closed object")
    references, artifacts = _recorded_artifacts(receipt, read_artifact)
    kernel_references = [reference for reference in references.values()
                         if reference["artifact_schema"] == KERNEL_SCHEMA]
    if len(kernel_references) != 1:
        raise ClosedObjectRejected("retained receipt must resolve one exact kernel result")
    kernel_ref = kernel_references[0]
    kernel_raw = artifacts[kernel_ref["artifact_id"]]
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    implementation_raw = artifacts[body["implementation"]["artifact_id"]]
    implementation = loads_recorded_implementation(implementation_raw)
    implementation_profile = implementation["body"]["implementation_profile"]
    scalar_only = implementation_profile == _IMPLEMENTATION_PROFILES[True]
    batch_schema = {
        "exact-local-primary-batch@v1": BATCH_SCHEMA,
        "exact-local-c1-c4-c5-persistent-worker@v1": CAMPAIGN_BATCH_SCHEMA,
    }.get(implementation_profile)
    batch_refs = [ref for ref in references.values()
                  if ref["artifact_schema"] in {BATCH_SCHEMA, CAMPAIGN_BATCH_SCHEMA}]
    if (len(batch_refs) != int(batch_schema is not None) or
            any(ref["artifact_schema"] != batch_schema for ref in batch_refs)):
        raise ClosedObjectRejected("retained implementation and batch evidence disagree")
    batch_raw = artifacts[batch_refs[0]["artifact_id"]] if batch_refs else None
    validate_proof(receipt_raw, kernel_raw, kernel["categorical_profile"],
                   scalar_only=scalar_only, batch_raw=batch_raw)
    rows = implementation["body"]["components"]
    expected_reference = REFERENCE.build(
        implementation["implementation_id"], implementation["schema"], implementation_raw)
    expected_closure = sorted([row["artifact"] for row in rows], key=lambda ref: ref["artifact_id"])
    if expected_reference != body["implementation"] or expected_closure != body["component_closure"]:
        raise ClosedObjectRejected("retained implementation closure changed")
    artifacts[receipt["receipt_id"]] = receipt_raw
    return ClosedObjectExecution(receipt_raw, artifacts)


class BraidedChildRejected(ClosedObjectRejected):
    """The child, parent receipt, runtime, or typed kernel is invalid."""


def _fusion_parent_state(parent_execution):
    """Select NF after the ordinary primary owner has checked the full proof."""
    receipt = parent_execution.receipt
    body = receipt["body"]
    if (body["proposition_profile"] != CHILD_PARENT_PROPOSITION_PROFILE or
            body["outcome"] != "PROVED"):
        raise BraidedChildRejected(
            "braided child requires one exact positive fusion-category parent")
    receipt_raw = parent_execution.artifact_bytes(receipt["receipt_id"])
    receipt_reference = REFERENCE.build(receipt["receipt_id"], RECEIPT.SCHEMA, receipt_raw)
    parent_reference = body["subject"]
    parent_raw = parent_execution.artifact_bytes(
        parent_reference["artifact_id"])
    try:
        parent_document = CI.loads_exact_json(parent_raw.decode("utf-8"))
    except (TypeError, ValueError, UnicodeDecodeError) as exc:
        raise BraidedChildRejected(
            "braided child parent is not exact JSON") from exc
    if parent_document.get("R"):
        raise BraidedChildRejected(
            "braided child NF parent contains supplied R coordinates")
    return (
        receipt, receipt_reference, receipt_raw,
        parent_reference, parent_raw)


def validate_braided_child_kernel(kernel):
    """Check the complete parent-bound R trace without granting F authority."""
    return _validate_kernel_trace(kernel, dependent=True)


def _child_plan_and_trace(kernel, kernel_reference, child_reference,
                          parent_reference, parent_receipt_reference, batch_reference=None):
    """Join the complete dependent-R obligations to their actual parent and subject."""
    predicate_plan = [
        {
            "predicate_id": "parent_receipt_contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-positive-fusion-parent-receipt-and-child-bytes@v1"),
        },
        {
            "predicate_id": "parent_nf_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": ["parent_receipt_contract"],
            "proposition": "exact-child-to-parent-nf-coordinate-binding@v1",
        },
        {
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["parent_nf_binding"],
            "proposition": "exact-braided-fusion-category-child-validity@v1",
        },
    ]
    contract_evidence = [
        child_reference, parent_reference, parent_receipt_reference,
        kernel_reference,
    ]
    kernel_evidence = [kernel_reference]
    if batch_reference is not None:
        contract_evidence.append(batch_reference)
        kernel_evidence.append(batch_reference)
    for references in (contract_evidence, kernel_evidence):
        references.sort(key=lambda reference: reference["artifact_id"])
        if len({ref["artifact_id"] for ref in references}) != len(references):
            raise BraidedChildRejected(
                "braided-child evidence identity repeated")
    execution_trace = [{
        "predicate_id": "parent_receipt_contract",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": contract_evidence,
    }]
    if kernel["contract"]["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "parent_nf_binding",
            "outcome": kernel["parent_binding"]["outcome"],
            "evidence_artifacts": kernel_evidence,
        })
    if kernel["parent_binding"] is not None and kernel[
            "parent_binding"]["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "braided_coherence",
            "outcome": kernel["braided"]["outcome"],
            "evidence_artifacts": kernel_evidence,
        })
    return predicate_plan, execution_trace


class BraidedChildExecution(RECEIPT.ReceiptEvidence):
    """Original dependent-scoped receipt evidence."""

    __slots__ = ()

    def __init__(self, receipt_raw, artifact_bytes, *additional_artifacts):
        super().__init__(receipt_raw, artifact_bytes.items(), *additional_artifacts)
        if self.receipt["body"]["verifier_role"] != "dependent_exact":
            raise BraidedChildRejected("braided-child evidence requires a dependent receipt")

def resolve_recorded_braided_child(receipt_raw, read_artifact):
    """Reopen one recorded dependent proof and its full NF parent, without algebra.

    The existing kernel/batch validators and mathematical trace check the same
    obligations as production. Primary-only readers keep their narrower scope;
    this is not a generic dependency graph or a new persistence protocol.
    """
    receipt = RECEIPT.loads_exact_document(receipt_raw, primary_only=False)
    body = receipt["body"]
    if body["verifier_role"] != "dependent_exact" or body["verification_scope"] != "one_closed_presentation":
        raise BraidedChildRejected("retained child is not one dependent closed object")
    references, artifacts = _recorded_artifacts(receipt, read_artifact)
    parents = [ref for ref in references.values() if ref["artifact_schema"] == RECEIPT.SCHEMA]
    kernels = [ref for ref in references.values() if ref["artifact_schema"] == CHILD_KERNEL_SCHEMA]
    if (len(parents) != 1 or len(kernels) != 1 or
            body["parent_receipt_ids"] != [parents[0]["artifact_id"]]):
        raise BraidedChildRejected("retained child needs one exact NF parent and one child kernel")
    parent = resolve_recorded_execution(artifacts[parents[0]["artifact_id"]], read_artifact)
    parent_state = _fusion_parent_state(parent)
    kernel_raw = artifacts[kernels[0]["artifact_id"]]
    kernel = CI.loads_canonical_document(kernel_raw, "retained child kernel")
    validate_braided_child_kernel(kernel)
    implementation_raw = artifacts[body["implementation"]["artifact_id"]]
    implementation = loads_recorded_implementation(implementation_raw, dependent=True)
    persistent = implementation["body"]["implementation_profile"] == "exact-local-c1-c4-c5-persistent-worker@v1"
    batches = [ref for ref in references.values()
               if ref["artifact_schema"] in {BATCH_SCHEMA, CAMPAIGN_BATCH_SCHEMA}]
    if len(batches) != int(persistent) or any(ref["artifact_schema"] != CAMPAIGN_BATCH_SCHEMA for ref in batches):
        raise BraidedChildRejected("retained child implementation and batch disagree")
    batch_evidence = None
    if persistent:
        batch_ref, = batches
        batch_raw = artifacts[batch_ref["artifact_id"]]
        batch = CI.loads_canonical_document(batch_raw, "retained child batch")
        validate_kernel_batch(batch, "braided_child",
            tuple((row["item_id"], row["subject_sha256"]) for row in batch["results"]),
            "fusion_category", parent_sha256=_sha256(parent_state[4]),
            parent_receipt_sha256=_sha256(parent_state[2]), persistent_worker=True,
            child_validator=validate_braided_child_kernel)
        matches = [row for row in batch["results"] if row["item_id"] == body["subject"]["artifact_id"]]
        if (len(matches) != 1 or matches[0]["subject_sha256"] != body["subject"]["sha256"] or
                CI.canonical_bytes(matches[0]["kernel"]) != kernel_raw or
                batch_ref != REFERENCE.build("local-verification-campaign-batch-sha256-" +
                    _sha256(batch_raw), CAMPAIGN_BATCH_SCHEMA, batch_raw)):
            raise BraidedChildRejected("retained child batch changed its subject or exact kernel")
        batch_evidence = batch_ref, batch_raw
    rows = implementation["body"]["components"]
    implementation_ref = REFERENCE.build(
        implementation["implementation_id"], implementation["schema"], implementation_raw)
    closure = sorted((row["artifact"] for row in rows), key=lambda ref: ref["artifact_id"])
    if body["implementation"] != implementation_ref or body["component_closure"] != closure:
        raise BraidedChildRejected("retained child implementation closure changed")
    plan, trace = _child_plan_and_trace(
        kernel, kernels[0], body["subject"], parent_state[3], parent_state[1],
        batch_evidence[0] if batch_evidence else None)
    expected = {
        "proposition_profile": CHILD_PROPOSITION_PROFILE,
        "verification_route_profile": CHILD_ROUTE if persistent else CHILD_VERIFICATION_ROUTE_PROFILE,
        "predicate_plan": plan, "execution_trace": trace, "outcome": kernel["outcome"],
    }
    if any(body.get(key) != value for key, value in expected.items()):
        raise BraidedChildRejected("retained child contradicts its complete kernel and parent")
    # Preserve the recorded receipt and parent closure; today's builders do not
    # define the validity of original proof bytes.
    return BraidedChildExecution(receipt_raw, artifacts,
        [(key, parent.artifact_bytes(key)) for key in parent.artifact_ids])



def read_presentation_inputs(execution):
    """Read the exact mathematical input of an already opened complete proof.

    This does not execute, infer construction provenance or assign identity.
    Optional witnesses/coordinates are the original C0 inputs, not new claims.
    """
    body = execution.receipt["body"]
    document = {"spec": CI.loads_exact_json(execution.artifact_bytes(body["subject"]["artifact_id"]).decode("utf-8"))}
    for name, schemas in (("splitting_basis", (SPLITTING_BASIS_SCHEMA,)),
                          ("coefficient_coordinates", (COEFFICIENT_COORDINATES_SCHEMA,)),
                          ("near_group_source", NEAR_GROUP_SOURCE_SCHEMAS)):
        for reference in body["execution_trace"][0]["evidence_artifacts"]:
            if reference["artifact_schema"] in schemas:
                document[name] = CI.loads_exact_json(execution.artifact_bytes(reference["artifact_id"]).decode("utf-8"))
    return document
