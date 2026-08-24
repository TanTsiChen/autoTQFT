"""Bind one completed bounded scalar F/R pair to the existing CR-1 lane.

The causal attempt layer deliberately keeps producer archives and live exact
verification capabilities separate.  CR-1, in turn, consumes the complete
resolved proposal batches together with those exact verification executions.
This module is the narrow process-local join between the two existing APIs.

It does not enumerate a family, establish C8 coverage, persist a checkpoint,
rehydrate a capability, compute identity/equivalence, or publish scientific
state.  Independent C6 remains an explicit downstream execution.  The public
constructor route and every function it invokes are captured in one private
closure, so caller mutation cannot remint a handoff or redirect the join.
"""

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6 as INDEPENDENT_C6
import solver_verifier_cr1_runtime_adapter as CR1_RUNTIME
import solver_verifier_cr1_successor_adapter as SUCCESSOR


class BoundedCR1HandoffRejected(ValueError):
    """The completed attempts and live verifications did not form one chain."""


def _build_public_api():
    """Create the sole process-local route; no mint token escapes this scope."""
    completed_type = ATTEMPT.CompletedCausalCategoryAttempt
    verification_type = ATTEMPT.ArchiveQualifiedProposalVerification
    completed_attempt_id = completed_type.attempt_id
    completed_proposal_ids = completed_type.proposal_ids
    reopen_proposal_batch = completed_type.reopen_proposal_batch
    verification_attempt_id = verification_type.attempt_id
    verification_proposal_id = verification_type.proposal_id
    verification_qualification = verification_type.qualification
    verification_receipt = verification_type.receipt
    verification_execution = verification_type.execution
    validate_receipt = CONTRACT.validate_verification_receipt
    receipt_reference = CONTRACT.document_reference
    loads_receipt = CONTRACT.loads_exact_document
    validate_contract_document = CONTRACT.validate_document
    close_cr1 = CR1_RUNTIME.close_scalar_category_receipt_chain
    open_successor = SUCCESSOR.open_adapter_session
    validate_successor = SUCCESSOR.validate_adapter_records
    execute_c6 = INDEPENDENT_C6.execute_route
    closure_type = CR1_RUNTIME.RuntimeBoundCategoryReceiptChain
    closure_root = closure_type.root
    closure_manifest = closure_type.manifest
    fresh_resolve = closure_type.fresh_resolve
    successor_session_type = SUCCESSOR.CR1SuccessorAdapterSession
    build_adapter_records = successor_session_type.build_adapter_records
    validate_adapter_session_records = (
        successor_session_type.validate_adapter_records)
    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    factory_token = object()
    guarded_callpoints = (
        (ATTEMPT.CompletedCausalCategoryAttempt, "reopen_proposal_batch",
         reopen_proposal_batch),
        (ATTEMPT.CompletedCausalCategoryAttempt, "attempt_id",
         completed_attempt_id),
        (ATTEMPT.CompletedCausalCategoryAttempt, "proposal_ids",
         completed_proposal_ids),
        (ATTEMPT.ArchiveQualifiedProposalVerification, "attempt_id",
         verification_attempt_id),
        (ATTEMPT.ArchiveQualifiedProposalVerification, "proposal_id",
         verification_proposal_id),
        (ATTEMPT.ArchiveQualifiedProposalVerification, "qualification",
         verification_qualification),
        (ATTEMPT.ArchiveQualifiedProposalVerification, "receipt",
         verification_receipt),
        (ATTEMPT.ArchiveQualifiedProposalVerification, "execution",
         verification_execution),
        (CONTRACT, "validate_verification_receipt", validate_receipt),
        (CONTRACT, "document_reference", receipt_reference),
        (CONTRACT, "loads_exact_document", loads_receipt),
        (CONTRACT, "validate_document", validate_contract_document),
        (CR1_RUNTIME, "close_scalar_category_receipt_chain", close_cr1),
        (SUCCESSOR, "open_adapter_session", open_successor),
        (SUCCESSOR, "validate_adapter_records", validate_successor),
        (SUCCESSOR.CR1SuccessorAdapterSession, "build_adapter_records",
         build_adapter_records),
        (SUCCESSOR.CR1SuccessorAdapterSession, "validate_adapter_records",
         validate_adapter_session_records),
        (INDEPENDENT_C6, "execute_route", execute_c6),
        (CR1_RUNTIME.RuntimeBoundCategoryReceiptChain, "root", closure_root),
        (CR1_RUNTIME.RuntimeBoundCategoryReceiptChain, "manifest",
         closure_manifest),
        (CR1_RUNTIME.RuntimeBoundCategoryReceiptChain, "fresh_resolve",
         fresh_resolve),
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded_callpoints):
            raise BoundedCR1HandoffRejected(
                "bounded CR-1 handoff callpoint closure changed")

    def copy_exact(value):
        return loads_exact_json(canonical_bytes(value).decode("utf-8"))

    def validated_level(attempt, verification, *, level):
        if type(attempt) is not completed_type:
            raise BoundedCR1HandoffRejected(
                level + " handoff requires an exact completed attempt")
        if type(verification) is not verification_type:
            raise BoundedCR1HandoffRejected(
                level + " handoff requires an archive-qualified verification")
        if verification_attempt_id.fget(verification) != (
                completed_attempt_id.fget(attempt)):
            raise BoundedCR1HandoffRejected(
                level + " verification belongs to another completed attempt")

        # Call the captured method implementation directly.  This is a fresh
        # physical terminal/intent/batch replay; it reconstructs no proposer
        # or verifier capability and runs no category algebra.
        batch = reopen_proposal_batch(attempt)
        proposal_id = verification_proposal_id.fget(verification)
        if proposal_id not in completed_proposal_ids.fget(attempt):
            raise BoundedCR1HandoffRejected(
                level + " verification subject is outside its reopened batch")
        qualification = verification_qualification.fget(verification)
        receipt = verification_receipt.fget(verification)
        try:
            validate_receipt(receipt)
            reference = receipt_reference(receipt)
        except (KeyError, TypeError, ValueError) as exc:
            raise BoundedCR1HandoffRejected(
                level + " verification receipt is invalid") from exc
        if (
                qualification["body"]["selected_proposal"] !=
                    receipt["body"]["subject"] or
                receipt["body"]["subject"]["artifact_id"] !=
                    proposal_id or
                receipt["body"]["outcome"] != "PROVED"):
            raise BoundedCR1HandoffRejected(
                level + " archive selection is not its exact positive receipt")
        return {
            "batch": batch,
            "execution": verification_execution.fget(verification),
            "receipt": receipt,
            "receipt_reference": reference,
        }

    class BoundedCR1Handoff:
        """Immutable process-local CR-1 handoff and its F/R adapter records."""

        __slots__ = ("_closure", "_adapter_raw", "_sealed")

        def __init__(self, closure, adapter_records, *, _token=None):
            if _token is not factory_token:
                raise BoundedCR1HandoffRejected(
                    "bounded CR-1 handoff lacks its exact private factory")
            if type(closure) is not closure_type:
                raise BoundedCR1HandoffRejected(
                    "bounded CR-1 handoff received another closure type")
            object.__setattr__(self, "_closure", closure)
            object.__setattr__(self, "_adapter_raw", tuple(
                canonical_bytes(row) for row in adapter_records))
            object.__setattr__(self, "_sealed", True)

        def __setattr__(self, _name, _value):
            raise AttributeError("bounded CR-1 handoffs are immutable")

        def __reduce__(self):
            raise TypeError("bounded CR-1 handoffs are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("bounded CR-1 handoffs are process-local")

        def __copy__(self):
            raise TypeError("bounded CR-1 handoffs cannot be copied")

        def __deepcopy__(self, _memo):
            raise TypeError("bounded CR-1 handoffs cannot be copied")

        @property
        def adapter_records(self):
            return tuple(loads_exact_json(raw.decode("utf-8"))
                         for raw in self._adapter_raw)

        @property
        def cr1_root(self):
            return copy_exact(closure_root.fget(self._closure))

        @property
        def cr1_manifest(self):
            return copy_exact(closure_manifest.fget(self._closure))

        @property
        def scientific_authority(self):
            return False

        @property
        def identity_authority(self):
            return False

        @property
        def resume_authority(self):
            return False

        @property
        def product_authority(self):
            return False

        @property
        def runtime_bound_route(self):
            """Return the existing process-local route after a fresh replay.

            This is the exact input type already consumed by the reviewed
            current downstream vertical.  It is not serialized, reminted, or
            promoted by this handoff.
            """
            require_callpoints()
            fresh_resolve(self._closure)
            return self._closure

        def execute_independent_c6(self, *, environment=None):
            """Run the fixed independent C6 route from a fresh CR-1 replay."""
            require_callpoints()
            resolved = fresh_resolve(self._closure)
            records = self.adapter_records
            validate_successor(records, resolved)
            return execute_c6(records, resolved, environment=environment)

    def close_completed_scalar_fr_chain(
            fusion_attempt, fusion_verification,
            braided_attempt, braided_verification):
        """Close one exact completed F->R chain without family/C8 semantics."""
        require_callpoints()
        fusion = validated_level(
            fusion_attempt, fusion_verification, level="F")
        braided = validated_level(
            braided_attempt, braided_verification, level="R")
        if completed_attempt_id.fget(fusion_attempt) == (
                completed_attempt_id.fget(braided_attempt)):
            raise BoundedCR1HandoffRejected(
                "F and R handoff attempts must be distinct")

        f_receipt = fusion["receipt"]
        r_receipt = braided["receipt"]
        f_subject = f_receipt["body"]["subject"]
        expected_r_inputs = [f_subject, fusion["receipt_reference"]]
        if (
                fusion["batch"].request["body"]["solver_route_profile"] !=
                    "scalar-pentagon-normal-return-batch@v1" or
                braided["batch"].request["body"]["solver_route_profile"] !=
                    "scalar-hexagon-normal-return-batch@v1" or
                f_receipt["body"]["parent_receipt_ids"] != [] or
                r_receipt["body"]["parent_receipt_ids"] !=
                    [f_receipt["receipt_id"]] or
                braided["batch"].request["body"]["input_artifacts"] !=
                    expected_r_inputs):
            raise BoundedCR1HandoffRejected(
                "completed scalar R chain changed its exact positive F parent")

        closure = close_cr1(
            fusion["batch"], fusion["execution"],
            braided["batch"], braided["execution"])
        if type(closure) is not closure_type:
            raise BoundedCR1HandoffRejected(
                "CR-1 route returned another closure type")
        resolved = fresh_resolve(closure)
        session = open_successor()
        if type(session) is not successor_session_type:
            raise BoundedCR1HandoffRejected(
                "successor adapter returned another session type")
        records = build_adapter_records(session, resolved)
        validate_adapter_session_records(session, records, resolved)
        return BoundedCR1Handoff(
            closure, records, _token=factory_token)

    return BoundedCR1Handoff, close_completed_scalar_fr_chain


BoundedCR1Handoff, close_completed_scalar_fr_chain = _build_public_api()
del _build_public_api
