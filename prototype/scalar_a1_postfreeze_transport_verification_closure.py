"""Exact closure of every scalar post-freeze transport verification sibling.

The root is the typed verification summary.  Its closure retains the complete
post-freeze handoff, source and transported bytes, every transport batch and
lineage, both F receipts, all four dependent F/R receipts, and every exact
runtime/kernel/implementation byte referenced by those receipts.  Fresh
resolution repeats structural validation and all cross-document joins but
does not rerun category algebra.

This is transport provenance, not producer provenance.  It grants no solver
normal-return, scientific, equivalence, admission, release, writer, or product
authority.
"""

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_postfreeze_transport_profile_registry as PROFILES
import scalar_a1_source_blind_postfreeze_bridge as BRIDGE
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_transport_batch as TRANSPORT


class ScalarA1PostfreezeTransportVerificationClosureRejected(ValueError):
    """The exact transport verification closure failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _is_reference(value):
    return (
        isinstance(value, dict) and
        value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA and
        set(value) == {
            "schema", "artifact_id", "artifact_schema", "media_type",
            "byte_count", "sha256"})


def _walk_references(value):
    if _is_reference(value):
        CONTRACT._validate_artifact_reference(value)
        yield _copy_exact(value)
        return
    if isinstance(value, dict):
        for key in sorted(value):
            yield from _walk_references(value[key])
    elif isinstance(value, list):
        for item in value:
            yield from _walk_references(item)


def _put(store, reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            label + " has an invalid exact reference") from exc
    if expected != reference:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            label + " bytes differ from their reference")
    artifact_id = reference["artifact_id"]
    prior = store.get(artifact_id)
    if prior is not None and prior != (reference, raw):
        raise CI.IdentityCollisionError(
            "transport verification closure retained unequal exact bytes")
    store[artifact_id] = (_copy_exact(reference), raw)


def _execution_assignments(execution, label):
    try:
        receipt = execution.receipt
        CONTRACT.validate_verification_receipt(receipt)
        receipt_reference = CONTRACT.document_reference(receipt)
        artifact_ids = execution.artifact_ids
    except (AttributeError, KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            label + " is not one exact verification execution") from exc

    reference_index = {}

    def retain(reference):
        artifact_id = reference["artifact_id"]
        prior = reference_index.get(artifact_id)
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                "execution contains unequal references for one address")
        reference_index[artifact_id] = _copy_exact(reference)

    retain(receipt_reference)
    raw_by_id = {}
    for artifact_id in artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        if not isinstance(raw, bytes):
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                label + " contains a non-byte artifact")
        raw_by_id[artifact_id] = raw
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            continue
        if CI.canonical_bytes(document) != raw:
            # Some implementation/source profiles deliberately retain opaque
            # bytes whose content happens to be JSON with source formatting.
            # Their compact references occur in canonical parent documents;
            # they are not exact-JSON artifacts and must not be normalized.
            continue
        for reference in _walk_references(document):
            retain(reference)
    assignments = []
    for artifact_id in artifact_ids:
        reference = reference_index.get(artifact_id)
        if reference is None:
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                label + " contains an artifact with no typed reference")
        raw = raw_by_id[artifact_id]
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
        if expected != reference:
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                label + " artifact bytes changed")
        assignments.append((reference, raw))
    return tuple(assignments)


def _resolved_document(resolved, reference, loader, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise ValueError("reference differs from closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = loader(raw)
    except (KeyError, TypeError, ValueError, RuntimeError,
            jsonschema.ValidationError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            label + " failed exact replay") from exc
    return document, raw


def _rows_for_references(resolved, references):
    by_id = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = by_id.get(artifact_id)
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                "one closure subset has unequal compact references")
        by_id[artifact_id] = reference
    return tuple(
        (_copy_exact(by_id[artifact_id]), resolved.artifact_bytes(artifact_id))
        for artifact_id in sorted(by_id))


def _transport_batch_rows(resolved, batch_reference):
    batch, batch_raw = _resolved_document(
        resolved, batch_reference, TRANSPORT.loads_transport_batch,
        "transport batch")
    references = [batch_reference]
    references.extend(_walk_references(batch))
    for row in batch["body"]["presentations"]:
        for lineage_reference in row["lineages"]:
            lineage, _lineage_raw = _resolved_document(
                resolved, lineage_reference,
                TRANSPORT.loads_transport_lineage,
                "transport lineage")
            references.extend(_walk_references(lineage))
    rows = _rows_for_references(resolved, references)
    try:
        reopened = TRANSPORT.reopen_transport_batch(batch_raw, rows)
    except (TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "transport batch dependency replay failed") from exc
    return reopened


def _validate_scalar_receipt(receipt, *, braided):
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "scalar transport receipt failed its exact contract") from exc
    body = receipt["body"]
    if (
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "scalar transport receipt crossed its one-presentation scope")
    expected = ({
        "verifier_role": "dependent_exact",
        "proposition_profile": "braided-fusion-category-validity@v1",
        "verification_route_profile": (
            "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1"),
        "subject_schema": PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "parent_count": 1,
        "plan": [
            ("parent_receipt_contract", "C0_contract_bytes"),
            ("parent_nf_binding", "C0_contract_bytes"),
            ("braided_coherence", "C5_child_profile"),
        ],
    } if braided else {
        "verifier_role": "primary_exact",
        "proposition_profile": "fusion-category-validity@v1",
        "verification_route_profile": "exact-scalar-closed-object@v1",
        "subject_schema": PROPOSAL.FUSION_PRESENTATION_PROFILE,
        "parent_count": 0,
        "plan": [
            ("contract", "C0_contract_bytes"),
            ("fusion_coherence", "C4_global_coherence"),
        ],
    })
    actual_plan = [
        (row["predicate_id"], row["cost_class"])
        for row in body["predicate_plan"]]
    if (
            body["verifier_role"] != expected["verifier_role"] or
            body["proposition_profile"] != expected["proposition_profile"] or
            body["verification_route_profile"] !=
                expected["verification_route_profile"] or
            body["subject"]["artifact_schema"] !=
                expected["subject_schema"] or
            len(body["parent_receipt_ids"]) != expected["parent_count"] or
            actual_plan != expected["plan"]):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "scalar transport receipt changed its fixed verifier route")
    return receipt


def validate_transport_verification_closure(resolved):
    """Replay every typed source, batch, receipt, and parent join."""
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "transport verification requires a resolved exact closure")
    if (
            resolved.manifest["body"]["profile_registry"]["artifact_id"] !=
                PROFILES.COMBINED_PROFILE_REGISTRY_ID or
            len(resolved.root_ids) != 1):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "transport verification closure changed registry or root count")
    root_reference = resolved.artifact_reference(resolved.root_ids[0])
    if root_reference["artifact_schema"] != (
            BRIDGE.TRANSPORT_VERIFICATION_SCHEMA):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "transport verification closure has another root profile")
    summary, _summary_raw = _resolved_document(
        resolved, root_reference,
        BRIDGE.loads_transport_verification_summary,
        "transport verification summary")
    body = summary["body"]
    handoff, handoff_raw = _resolved_document(
        resolved, body["handoff"], BRIDGE.loads_postfreeze_handoff,
        "post-freeze handoff")
    handoff_rows = _rows_for_references(
        resolved, [body["handoff"], *_walk_references(handoff)])
    try:
        opened = BRIDGE.open_postfreeze_handoff(handoff_raw, handoff_rows)
    except (TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "post-freeze handoff dependency replay failed") from exc

    fusion_batch = _transport_batch_rows(
        resolved, body["fusion_transport_batch"])
    if (
            body["fusion_transport_batch"] !=
                handoff["body"]["fusion_transport_batch"]["batch"] or
            fusion_batch.batch["body"]["mode"] != "fusion"):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "fusion transport batch differs from the handoff")

    fusion_receipts = {}
    fusion_presentations = {}
    for row in body["fusion_receipts"]:
        receipt, _raw = _resolved_document(
            resolved, row["receipt"], CONTRACT.loads_exact_document,
            "transported F receipt")
        _validate_scalar_receipt(receipt, braided=False)
        if (
                receipt["body"]["subject"] != row["presentation"] or
                row["presentation"]["artifact_id"] not in
                    fusion_batch.presentation_ids):
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                "transported F receipt names another presentation")
        fusion_receipts[row["f_k"]] = receipt
        fusion_presentations[row["f_k"]] = row["presentation"]

    braiding_batches = {}
    for row in body["braiding_transport_batches"]:
        batch = _transport_batch_rows(resolved, row["batch"])
        f_k = row["f_k"]
        f_receipt = fusion_receipts[f_k]
        if (
                batch.batch["body"]["mode"] != "braiding" or
                batch.batch["body"]["parent_presentation"] !=
                    fusion_presentations[f_k] or
                batch.batch["body"]["parent_receipt"] !=
                    CONTRACT.document_reference(f_receipt)):
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                "braiding transport batch changed its exact F parent")
        braiding_batches[f_k] = batch

    for row in body["braiding_receipts"]:
        receipt, _raw = _resolved_document(
            resolved, row["receipt"], CONTRACT.loads_exact_document,
            "transported F/R receipt")
        _validate_scalar_receipt(receipt, braided=True)
        f_receipt = fusion_receipts[row["f_k"]]
        if (
                receipt["body"]["subject"] != row["presentation"] or
                receipt["body"]["parent_receipt_ids"] !=
                    [f_receipt["receipt_id"]] or
                row["presentation"]["artifact_id"] not in
                    braiding_batches[row["f_k"]].presentation_ids):
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                "transported F/R receipt changed subject or F parent")

    handoff_body = opened["document"]["body"]
    expected_f = {
        row["f_k"]: row["transport_artifact"]
        for row in handoff_body["fusion_presentations"]}
    expected_r = {
        row["pair_ordinal"]: (row["f_k"], row["transport_artifact"])
        for row in handoff_body["braided_presentations"]}
    actual_f = {
        row["f_k"]: row["presentation"] for row in body["fusion_receipts"]}
    actual_r = {
        row["pair_ordinal"]: (row["f_k"], row["presentation"])
        for row in body["braiding_receipts"]}
    selected = handoff_body["selected_intersection"]
    if (
            actual_f != expected_f or actual_r != expected_r or
            set(braiding_batches) != set(expected_f) or
            body["selected_pair_ordinal"] != selected["pair_ordinal"] or
            body["selected_f_k"] != selected["f_k"] or
            body["selected_r_k"] != selected["r_k"]):
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "transport verification omitted or changed a declared sibling")
    return resolved


class ScalarA1PostfreezeTransportVerificationClosure:
    """Process-local capability over one fully replayed transport closure."""

    __slots__ = ("_resolved",)

    def __init__(self, resolved):
        self._resolved = resolved

    def __reduce__(self):
        raise TypeError("transport verification closures are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("transport verification closures are process-local")

    @property
    def manifest(self):
        return self._resolved.manifest

    @property
    def root(self):
        reference = self._resolved.artifact_reference(
            self._resolved.root_ids[0])
        return BRIDGE.loads_transport_verification_summary(
            self._resolved.artifact_bytes(reference["artifact_id"]))

    @property
    def scientific_authority(self):
        return False

    @property
    def producer_causality_authority(self):
        return False

    @property
    def category_algebra_evaluations_during_closure(self):
        return 0

    def fresh_resolve(self):
        registry = (
            PROFILES.compile_postfreeze_transport_profile_registry_candidate())
        assignments = tuple(
            (self._resolved.artifact_reference(artifact_id),
             self._resolved.artifact_bytes(artifact_id))
            for artifact_id in self._resolved.artifact_ids)
        resolved = CLOSURE.resolve_closure(
            CI.canonical_bytes(self.manifest), assignments, registry)
        return validate_transport_verification_closure(resolved)


def close_verified_transport_handoff(frozen, verified):
    """Close all verified scalar siblings without producer reinterpretation."""
    try:
        handoff_raw = frozen["raw"]
        handoff_assignments = tuple(frozen["assignments"])
        summary_record = verified["scalar_transport_verification_summary"]
        summary = BRIDGE.loads_transport_verification_summary(
            summary_record["raw"])
        if (
                summary != summary_record["document"] or
                BRIDGE.transport_verification_summary_reference(summary) !=
                    summary_record["reference"] or
                verified["category_solver_invoked_by_bridge"] is not False or
                verified[
                    "category_producer_normal_return_claimed_by_bridge"] is
                    not False or
                verified["scalar_proposal_cr1_integrated"] is not False):
            raise ValueError("verified transport result changed boundary")
        BRIDGE.open_postfreeze_handoff(handoff_raw, handoff_assignments)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeTransportVerificationClosureRejected(
            "transport closure input changed its reviewed boundary") from exc

    assignments = {}
    for reference, raw in handoff_assignments:
        _put(assignments, reference, raw, "post-freeze handoff artifact")
    batches = [verified["fusion_transport_batch"]]
    batches.extend(
        verified["braiding_transport_batches"][f_k]
        for f_k in sorted(verified["braiding_transport_batches"]))
    for batch in batches:
        if type(batch) is not TRANSPORT.ResolvedTransportBatch:
            raise ScalarA1PostfreezeTransportVerificationClosureRejected(
                "transport closure received another batch type")
        batch = batch.fresh_resolve()
        for reference, raw in batch.assignments:
            _put(assignments, reference, raw, "transport batch artifact")
    executions = [
        verified["fusion_executions"][f_k]
        for f_k in sorted(verified["fusion_executions"])]
    executions.extend(
        verified["braiding_executions"][pair_ordinal]
        for pair_ordinal in sorted(verified["braiding_executions"]))
    for index, execution in enumerate(executions):
        for reference, raw in _execution_assignments(
                execution, "transport execution %d" % index):
            _put(assignments, reference, raw, "transport receipt artifact")
    _put(
        assignments, summary_record["reference"], summary_record["raw"],
        "transport verification summary")

    registry = PROFILES.compile_postfreeze_transport_profile_registry_candidate()
    resolved, _canonical_assignments = CLOSURE.build_and_resolve_closure(
        (summary_record["reference"],),
        tuple(assignments[artifact_id]
              for artifact_id in sorted(assignments)),
        registry)
    validate_transport_verification_closure(resolved)
    return ScalarA1PostfreezeTransportVerificationClosure(resolved)
