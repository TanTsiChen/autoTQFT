"""The one validation verb: route a candidate through the public evidence bridge.

Completion, verification, identity, and evidence decide; this module only
reports the typed outcome back to the worker.  The bridge raises one
rejection type for every non-terminal end; the outcome class is recovered
from the exception chain so that a resource, runtime, or domain stop is
reported as ``unresolved`` or ``unsupported`` and never as a verifier
rejection (a typed nonresult is not a mathematical statement).
"""

from __future__ import annotations

import json
import os
import re
import resource
import time

from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import finite_symmetry as VERIFICATION

_STAGES = ("completion", "verification", "identity", "retention")
_DOMAIN_MESSAGES = re.compile(r"wrong finite-symmetry verifier binding|family is unsupported|is unsupported")
_NONRESULT_OUTCOMES = re.compile(r"\b(UNRESOLVED|IMPLEMENTATION_FAILURE|UNSUPPORTED|INPUT_INCOMPLETE)\b")


def _children_cpu_seconds():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def _identity_of(output):
    """Read the retained identity envelope (id and domain only) from RESULT.json."""
    result = json.loads((output / "RESULT.json").read_text(encoding="utf-8"))
    identity = result["body"]["braided_category_identity"]
    return {"id": identity["id"], "domain": identity["domain"]}


def _chain(exc):
    seen = []
    while exc is not None and exc not in seen and len(seen) < 12:
        seen.append(exc)
        exc = exc.__cause__ if exc.__cause__ is not None else exc.__context__
    return seen


_EXACT_REJECTIONS = ("FiniteSymmetryCompletionRejected",)


def classify(exc):
    """Map the bridge's exception chain onto an outcome class and a one-line reason.

    ``verifier_rejection`` is reserved for a typed exact rejection of the
    candidate: the exact constructor refused the parameter
    (``FiniteSymmetryCompletionRejected``) or the qualified verifier's receipt
    is bound to this input and says ``DISPROVED`` or ``INPUT_INVALID``.
    Human-readable exception text cannot authorize either verdict.
    Everything else is a nonresult:
    ``unsupported`` for a domain the binding does not cover and
    ``unresolved`` for runtime unavailability, resource exhaustion, kernel
    disagreement, contract drift, and any failure the chain does not type.
    A nonresult is never a mathematical statement about the candidate.
    """
    chain = _chain(exc)
    messages = " | ".join(str(e) for e in chain)
    reason = _reason(chain)
    if _DOMAIN_MESSAGES.search(messages):
        return "unsupported", reason
    if any(isinstance(e, (RuntimeError, OSError, MemoryError, TimeoutError)) for e in chain) or \
            _NONRESULT_OUTCOMES.search(messages):
        return "unresolved", reason
    if (any(type(e).__name__ in _EXACT_REJECTIONS for e in chain) or
            any(isinstance(e, VERIFICATION.FiniteSymmetryVerificationRejected) and
                e.receipt_outcome in {"DISPROVED", "INPUT_INVALID"} for e in chain)):
        return "verifier_rejection", reason
    return "unresolved", reason


_OWNER_PREFIXES = ("FiniteSymmetry", "CompleteScalar", "ClosedScalar", "ClosedObject", "ExactBackend")


def _reason(chain):
    """One line from the deepest owner-typed exception; a foreign exception contributes its class name only (no paths, no commands)."""
    typed = [e for e in chain if type(e).__name__.startswith(_OWNER_PREFIXES)]
    innermost = chain[-1]
    if typed:
        owner = typed[-1]
        tail = "" if owner is innermost else " (%s)" % type(innermost).__name__
        return "%s: %s%s" % (type(owner).__name__, str(owner)[:160], tail)
    return type(innermost).__name__


_STAGE_BY_EXCEPTION = (
    ("CompleteScalarIdentity", "identity"),
    ("FiniteSymmetryVerification", "verification"),
    ("ClosedScalar", "verification"),
    ("FiniteSymmetryCompletion", "completion"),
)


def stage_of(exc):
    """The pipeline stage the bridge stopped in, read from its exception chain.

    The evidence owner runs completion, verification, identity, and retention
    in order and wraps the first failure; the innermost typed exception names
    the stage. This diagnostic classification is not proof of verification;
    the saved whole execution is reopened separately for that claim.
    """
    chain = _chain(exc)
    for error in chain:
        if (isinstance(error, BRIDGE.FiniteSymmetryVerifiedCategoryRejected) and
                getattr(error, "stage_reached", None) in _STAGES):
            return error.stage_reached
    names = [type(e).__name__ for e in chain]
    messages = " | ".join(str(e) for e in chain)
    for prefix, stage in _STAGE_BY_EXCEPTION:
        if any(name.startswith(prefix) for name in names):
            return stage
    if "result root" in messages or "reopen" in messages or "publication" in messages:
        return "retention"
    return "completion" if "candidate" in messages or "parameter" in messages or "proposal" in messages else "verification"


@parameters({
    "type": "object",
    "properties": {"candidate_record_id": {"type": "string", "description": "A theory-candidate@v1 record id returned by propose."}},
    "required": ["candidate_record_id"],
})
def validate_candidate(params, worker, program):
    """Run completion, qualified exact verification, identity, and retention for one candidate and report only the typed outcome."""
    from autotqft.dshworker import WorkerRefused
    record_id = params.get("candidate_record_id")
    if not isinstance(record_id, str) or not record_id:
        raise WorkerRefused("invalid_request", "candidate_record_id must be a nonempty string")
    record = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == record_id), None)
    if record is None:
        raise WorkerRefused("invalid_request", "unknown candidate record id in this run")
    # In the free-exploration union every program's validate verb is served;
    # a candidate crosses validation only through the verb of the program
    # that wrote it, so program-owned follow-up (method-development's
    # qualification reconciliation) is never bypassed.
    owner = record.get("program")
    if isinstance(owner, str) and owner != program.manifest["name"]:
        raise WorkerRefused("invalid_request", "candidate %s was written by program %s; validate it through that program's validate verb"
                            % (record_id[:48], owner))
    ordinal = len(worker.ledger["validations"]) + 1
    output = worker.run_root / "validations" / ("%04d" % ordinal)
    output.parent.mkdir(parents=True, exist_ok=True)
    proof_output = worker.run_root / "verification" / ("%04d" % ordinal)
    proof_output.parent.mkdir(parents=True, exist_ok=True)
    proof_existed = proof_output.exists()
    started = time.time()
    cpu0 = time.process_time()
    children0 = _children_cpu_seconds()
    entry = {"ordinal": ordinal, "candidate_record_id": record_id, "requested_by": "model",
             "stage": "completion", "outcome": "unresolved", "seconds": 0.0, "cpu_seconds": 0.0,
             "verifier_cpu_seconds": 0.0, "verification_proved": False,
             "verification_outcome": None, "verification_receipt_id": None,
             "complete_verification_root": None}
    rejected_execution = None
    budget = os.environ.get("AUTOTQFT_IDENTITY_WALL_SECONDS", "").strip()
    try:
        entry["identity_wall_budget_seconds"] = float(budget) if budget else None
    except ValueError:
        raise WorkerRefused("invalid_request", "AUTOTQFT_IDENTITY_WALL_SECONDS is not a number: " + budget[:40]) from None
    # The candidate summary follows the current attempt; earlier successes
    # remain independently readable in their validation rows and retained roots.
    record["outcome"] = entry["outcome"]
    record.pop("identity_id", None)
    record.pop("retained_root_reference", None)
    worker.ledger["validations"].append(entry)
    worker.checkpoint()  # the in-flight validation is visible on disk while the owners run
    try:
        summary = BRIDGE.run_real(
            record["artifact"].split("/", 1)[1],
            source_root=os.fspath(worker.run_root / "candidates"),
            output_directory=os.fspath(output),
            verification_output_directory=os.fspath(proof_output))
        identity = _identity_of(output)
    except Exception as exc:  # the bridge's typed end; class and stage recovered from the chain
        entry["outcome"], entry["reason"] = classify(exc)
        entry["stage"] = stage_of(exc)
        rejected_execution = next((error.execution for error in _chain(exc)
            if isinstance(error, VERIFICATION.FiniteSymmetryVerificationRejected) and
            error.execution is not None), None)
        record["outcome"] = entry["outcome"]
    else:
        entry["outcome"] = "verifier_positive_identity_terminal"
        entry["stage"] = "retention"
        entry["verification_proved"] = True
        entry["retained_root_reference"] = summary["result_id"]
        entry["identity"] = identity
        entry["retained_root"] = "validations/%04d" % ordinal
        record["outcome"] = "verifier_positive_identity_terminal"
        record["retained_root_reference"] = entry["retained_root_reference"]
        record["identity_id"] = identity["id"]
    finally:
        # Only this attempt's independently reopened whole execution can
        # establish the saved-proof claim. Never adopt a pre-existing root or
        # infer it merely from an exception name. This is not automatic resume.
        if not proof_existed and (proof_output / "RECEIPT.json").is_file():
            try:
                execution = CLOSED.reopen_closed_execution(proof_output)
                if (rejected_execution is not None and
                        execution.receipt != rejected_execution.receipt):
                    raise ValueError("retained verification differs from this attempt's verdict")
            except (OSError, ValueError) as exc:
                entry["complete_verification_read_error"] = type(exc).__name__
            else:
                entry["verification_proved"] = execution.receipt["body"]["outcome"] == "PROVED"
                entry["verification_outcome"] = execution.receipt["body"]["outcome"]
                entry["verification_receipt_id"] = execution.receipt["receipt_id"]
                entry["complete_verification_root"] = "verification/%04d" % ordinal
        if rejected_execution is not None and entry["complete_verification_root"] is None:
            entry["outcome"] = record["outcome"] = "unresolved"
        entry["seconds"] = round(time.time() - started, 3)
        entry["cpu_seconds"] = round(time.process_time() - cpu0, 3)
        entry["verifier_cpu_seconds"] = round(_children_cpu_seconds() - children0, 3)
    # Compare qualified identities only within this run and the same domain.
    # Expose this immediately to the proposer; the host's final manifest is
    # too late to inform its next proposal in the current session.
    prior = [row["ordinal"] for row in worker.ledger["validations"][:-1]
             if row.get("outcome") == "verifier_positive_identity_terminal"
             and entry.get("identity") is not None
             and row.get("identity") == entry["identity"]]
    entry["identity_comparison"] = {
        "scope": "earlier successful validations in this run and identity domain",
        "status": ("duplicate" if prior else "first_observed") if entry.get("identity") else "not_computed",
        "prior_validation_ordinals": prior,
        "novelty_assessed": False,
    }
    return {"authority": AUTHORITY, "candidate_record_id": record_id, "outcome": entry["outcome"],
            "stage_reached": entry["stage"], "verification_proved": entry["verification_proved"],
            "verification_outcome": entry["verification_outcome"],
            "verification_receipt_id": entry["verification_receipt_id"],
            "reason": entry.get("reason"),
            "retained_root_reference": entry.get("retained_root_reference"),
            "identity": ({"status": "computed", **entry["identity"]}
                         if entry.get("retained_root_reference") else {"status": "not_computed"}),
            "identity_comparison": entry["identity_comparison"],
            "complete_verification_root": entry["complete_verification_root"],
            "retained_root": entry.get("retained_root"),
            "seconds": entry["seconds"],
            "verifier_cpu_seconds": entry["verifier_cpu_seconds"],
            "identity_wall_budget_seconds": entry["identity_wall_budget_seconds"]}
