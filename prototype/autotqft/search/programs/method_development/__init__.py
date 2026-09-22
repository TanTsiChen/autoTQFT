"""Method-development program: propose, execute, diagnose, revise, qualify and reuse generated methods."""


def candidate_outcome(validations):
    """Classify recorded worker validations; return the class and deciding row.

    The shared validator binds typed outcomes to the attempt's original exact
    evidence. This operational view neither re-verifies nor grants a verdict.
    Human-readable reasons have no authority. An exact rejection is never
    displaced by a retry or terminal identity for the same candidate bytes.
    """
    if not validations:
        return "not_validated", None
    for row in validations:
        if (row.get("outcome") == "verifier_rejection" and row.get("stage") == "verification" and
                row.get("verification_outcome") == "DISPROVED" and
                bool(row.get("verification_receipt_id")) and
                bool(row.get("complete_verification_root"))):
            return "mathematical_counterexample", row
    for row in validations:
        if row.get("outcome") == "verifier_rejection":
            return "contract_rejection", row
    for row in validations:
        if row.get("outcome") == "verifier_positive_identity_terminal":
            return "terminal_complete_verified_identity", row
    for row in validations:
        if (row.get("outcome") in {"unsupported", "unresolved"} and
                row.get("verification_proved") is True and row.get("verification_outcome") == "PROVED" and
                row.get("verification_receipt_id") and row.get("complete_verification_root")):
            return "complete_verified_identity_unresolved", row
    last = validations[-1]
    return ("unsupported" if last.get("outcome") == "unsupported" else "unresolved"), last
