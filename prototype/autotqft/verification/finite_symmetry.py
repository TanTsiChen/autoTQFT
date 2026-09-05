"""Qualified exact verification for finite-symmetry completions.

The proposal method stops at the complete, still-unverified presentation.
This module is the only finite-symmetry owner allowed to cross into the
qualified closed-object verifier.  It neither solves missing coordinates nor
assigns identity, novelty, admission, or product authority.
"""

from __future__ import annotations

from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as COMPLETION_CONTRACT
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import reference as REFERENCE
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import metaplectic as METAPLECTIC
from autotqft.search import pointed_bicharacter as POINTED_BICHARACTER
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC
from autotqft.search import pointed_quadratic_z3_z3 as POINTED_Z3_Z3
from autotqft.verification import closed_scalar as CLOSED
from autotqft.verification import receipt as RECEIPT


ClosedObjectRejected = CLOSED.ClosedScalarRejected
ClosedObjectUnavailable = CLOSED.ClosedScalarUnavailable
KERNEL_SCHEMA = CLOSED.KERNEL_SCHEMA
KERNEL_SCOPE = CLOSED.KERNEL_SCOPE
SUPPORTED_CONSTRUCTOR_ROUTES = frozenset({
    POINTED_BICHARACTER.CONSTRUCTOR_ROUTE,
    BRAIDED_TY.CONSTRUCTOR_ROUTE,
    BRAIDED_TY.E3.CONSTRUCTOR_ROUTE,
    POINTED_QUADRATIC.V4.CONSTRUCTOR_ROUTE,
    POINTED_QUADRATIC.Z2_Z4.CONSTRUCTOR_ROUTE,
    POINTED_Z3_Z3.CONSTRUCTOR.CONSTRUCTOR_ROUTE,
    METAPLECTIC.CONSTRUCTOR_ROUTE,
})


class FiniteSymmetryVerificationRejected(ValueError):
    """A completion is not bound to the finite-symmetry verifier route."""


def _require_proved(execution, reference):
    if not isinstance(execution, CLOSED.Execution):
        raise FiniteSymmetryVerificationRejected(
            "finite-symmetry verifier returned an untyped execution")
    _require_receipt_proved(execution.receipt, reference)
    return execution


def validate_proof(reference, receipt_raw, kernel_raw):
    """Validate the compact exact evidence retained for one proved subject."""
    try:
        REFERENCE.validate(reference)
        receipt = RECEIPT.loads_exact_document(receipt_raw)
        body = receipt["body"]
        kernel_references = {
            item["artifact_id"]: item
            for trace in body["execution_trace"]
            for item in trace["evidence_artifacts"]
            if item["artifact_schema"] == KERNEL_SCHEMA
        }
        if len(kernel_references) != 1:
            raise FiniteSymmetryVerificationRejected(
                "finite-symmetry receipt does not name one exact kernel")
        kernel_reference = next(iter(kernel_references.values()))
        expected_kernel_reference = REFERENCE.build(
            kernel_reference["artifact_id"], KERNEL_SCHEMA,
            kernel_raw)
        if kernel_reference != expected_kernel_reference:
            raise FiniteSymmetryVerificationRejected(
                "finite-symmetry kernel bytes differ from their receipt")
        kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
        if CI.canonical_bytes(kernel) != kernel_raw:
            raise FiniteSymmetryVerificationRejected(
                "finite-symmetry kernel is not canonical exact JSON")
    except FiniteSymmetryVerificationRejected:
        raise
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerificationRejected(
            "finite-symmetry proof evidence is invalid") from exc
    _require_receipt_proved(receipt, reference)
    try:
        CLOSED.validate_kernel(kernel)
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerificationRejected(
            "finite-symmetry exact kernel is invalid") from exc
    return {
        "receipt": receipt,
        "receipt_raw": receipt_raw,
        "kernel": kernel,
        "kernel_raw": kernel_raw,
        "kernel_reference": kernel_reference,
    }


def _require_receipt_proved(receipt, reference):
    try:
        RECEIPT.validate(receipt)
        body = receipt["body"]
        if (
                body["verifier_role"] != "primary_exact" or
                body["verification_scope"] != "one_closed_presentation" or
                body["subject"] != reference or
                body["proposition_profile"] !=
                    "braided-fusion-category-validity@v1" or
                body["outcome"] != "PROVED" or
                body["unknown_coordinates_selected"] is not False or
                body["solver_invoked"] is not False):
            raise FiniteSymmetryVerificationRejected(
                "finite-symmetry presentation was not exactly proved")
    except FiniteSymmetryVerificationRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerificationRejected(
            "finite-symmetry verification receipt is invalid") from exc
    return receipt


def freeze_proof(execution, reference):
    """Freeze only the receipt and exact algebra kernel needed by evidence."""
    _require_proved(execution, reference)
    receipt = execution.receipt
    receipt_raw = CI.canonical_bytes(receipt)
    kernel_ids = {
        item["artifact_id"]
        for trace in receipt["body"]["execution_trace"]
        for item in trace["evidence_artifacts"]
        if item["artifact_schema"] == KERNEL_SCHEMA
    }
    if len(kernel_ids) != 1:
        raise FiniteSymmetryVerificationRejected(
            "finite-symmetry execution does not contain one exact kernel")
    kernel_raw = execution.artifact_bytes(next(iter(kernel_ids)))
    return validate_proof(reference, receipt_raw, kernel_raw)


def verify_complete_presentation(batch, proposal_id, *, environment=None):
    """Verify one complete exact N/F/R presentation without other authority."""
    if not isinstance(batch, COMPLETION_CONTRACT.MaterializedProposalBatch):
        raise FiniteSymmetryVerificationRejected(
            "finite-symmetry verification requires a materialized batch")
    request = batch.request
    COMPLETION_CONTRACT.validate_bundle(batch.bundle, request)
    reference, raw = batch.proposal(proposal_id)
    body = request["body"]
    if (
            body["solver_route_profile"] not in SUPPORTED_CONSTRUCTOR_ROUTES or
            body["target_profile"] !=
                "braided-fusion-category-validity@v1" or
            body["presentation_profile"] !=
                COMPLETION.BRAIDED_PRESENTATION_PROFILE):
        raise FiniteSymmetryVerificationRejected(
            "completion has the wrong finite-symmetry verifier binding")
    execution = CLOSED.execute(reference, raw, environment=environment)
    return _require_proved(execution, reference)
