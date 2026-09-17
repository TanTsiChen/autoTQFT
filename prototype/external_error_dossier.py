"""Mechanical admission rules for claims that a pinned external record is wrong.

This validator checks the dossier contract. It does not prove the mathematical
certificate itself; the named primary checker and independent replayer do that.
Only a strong exact grade plus confirmed human review is release-admissible.
"""
import re

SCHEMA = "external-error-dossier@v2"
STRONG_GRADES = {
    "REFUTED_DATA_INTERNAL",
    "REFUTED_THEOREM_REPLAYED",
}
UNRESOLVED_GRADE = "DISPUTED_UNRESOLVED"
REVIEW_STATES = {"PENDING", "CONFIRMED", "REJECTED"}
AUDIT_STATES = {"PASSED", "NOT_APPLICABLE"}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class DossierContractError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise DossierContractError(message)


def _mapping(value, label):
    _require(isinstance(value, dict), "%s must be an object" % label)
    return value


def _nonempty_text(value, label):
    _require(
        isinstance(value, str) and bool(value.strip()),
        "%s must be nonempty text" % label)
    return value


def _sha(value, label):
    _require(
        isinstance(value, str) and _SHA256.fullmatch(value) is not None,
        "%s must be a lowercase sha256" % label)
    return value


def _repo_path(value, label):
    _nonempty_text(value, label)
    _require(not value.startswith("/"), "%s must be repo-relative" % label)
    _require(
        ".." not in value.split("/"),
        "%s must not escape the repository" % label)
    _require("\x00" not in value, "%s contains NUL" % label)
    return value


def _artifact(value, label):
    value = _mapping(value, label)
    _repo_path(value.get("path"), label + ".path")
    _sha(value.get("sha256"), label + ".sha256")
    return value


def _audit_station(value, label, exhaustive=False):
    value = _mapping(value, label)
    status = value.get("status")
    _require(status in AUDIT_STATES, "%s has invalid status" % label)
    if status == "PASSED":
        _artifact(value.get("artifact"), label + ".artifact")
        if exhaustive:
            _require(
                value.get("scope_exhaustive") is True,
                "%s must bind an exhaustive scope" % label)
    else:
        _nonempty_text(value.get("reason"), label + ".reason")
    return value


def _validate_scope(scope):
    scope = _mapping(scope, "claim.scope")
    for key in ("source_database", "source_record_id", "source_version"):
        _nonempty_text(scope.get(key), "claim.scope." + key)
    _sha(
        scope.get("source_snapshot_sha256"),
        "claim.scope.source_snapshot_sha256")
    paths = scope.get("claim_paths")
    _require(
        isinstance(paths, list) and paths and
        all(isinstance(path, str) and path.strip() for path in paths),
        "claim.scope.claim_paths must be a nonempty string list")
    _require(
        len(paths) == len(set(paths)),
        "claim.scope.claim_paths contains duplicates")
    _require(
        scope.get("scope_kind") in {
            "RECORD_FIELD", "RECORD_RELATION", "VERSIONED_FAMILY_RELATION"},
        "claim.scope.scope_kind is invalid")
    _require(
        scope.get("database_wide") is False,
        "v2 does not admit a database-wide external-error claim")
    return scope


def _validate_strong_claim(document):
    claim = document["claim"]
    assertion = _mapping(claim.get("source_assertion"), "claim.source_assertion")
    _artifact(
        assertion.get("raw_source_artifact"),
        "claim.source_assertion.raw_source_artifact")
    _nonempty_text(
        assertion.get("asserted_meaning"),
        "claim.source_assertion.asserted_meaning")
    _nonempty_text(
        assertion.get("raw_tokens_under_judgment"),
        "claim.source_assertion.raw_tokens_under_judgment")

    theorem = _mapping(claim.get("theorem"), "claim.theorem")
    for key in ("id", "statement", "exact_domain"):
        _nonempty_text(theorem.get(key), "claim.theorem." + key)
    assumptions = theorem.get("assumptions")
    _require(
        isinstance(assumptions, list) and
        all(isinstance(item, str) and item.strip() for item in assumptions),
        "claim.theorem.assumptions must be a string list")

    primary = _mapping(
        claim.get("exact_contradiction"), "claim.exact_contradiction")
    _require(
        primary.get("arithmetic") == "EXACT",
        "primary contradiction must use exact arithmetic")
    _require(
        primary.get("outcome") == "CONTRADICTION_REPLAYED",
        "primary contradiction is not replayed")
    _nonempty_text(
        primary.get("implementation_id"),
        "claim.exact_contradiction.implementation_id")
    _nonempty_text(
        primary.get("checker_version"),
        "claim.exact_contradiction.checker_version")
    _artifact(
        primary.get("certificate"),
        "claim.exact_contradiction.certificate")

    independent = _mapping(
        claim.get("independent_replay"), "claim.independent_replay")
    _require(
        independent.get("arithmetic") == "EXACT",
        "independent replay must use exact arithmetic")
    _require(
        independent.get("outcome") == "CONTRADICTION_REPLAYED",
        "independent contradiction was not replayed")
    _nonempty_text(
        independent.get("implementation_id"),
        "claim.independent_replay.implementation_id")
    _nonempty_text(
        independent.get("checker_version"),
        "claim.independent_replay.checker_version")
    _require(
        independent["implementation_id"] != primary["implementation_id"],
        "independent replay reuses the primary implementation")
    _artifact(
        independent.get("certificate"),
        "claim.independent_replay.certificate")

    audits = _mapping(claim.get("our_side_audits"), "claim.our_side_audits")
    expected = {
        "source_acquisition",
        "parser",
        "normalization",
        "entity_resolution",
        "conventions",
        "solver",
        "checker",
    }
    _require(
        set(audits) == expected,
        "our-side audit station set is incomplete")
    for key in sorted(expected):
        _audit_station(
            audits[key], "claim.our_side_audits." + key,
            exhaustive=key in {"entity_resolution", "conventions"})

    controls = claim.get("controls")
    _require(
        isinstance(controls, list) and controls,
        "strong external-error claim requires controls")
    for index, control in enumerate(controls):
        control = _mapping(control, "claim.controls[%d]" % index)
        _nonempty_text(
            control.get("description"),
            "claim.controls[%d].description" % index)
        _artifact(
            control.get("artifact"),
            "claim.controls[%d].artifact" % index)


def validate(document):
    """Validate one v2 dossier; return True or raise DossierContractError."""
    _require(isinstance(document, dict), "dossier must be an object")
    _require(document.get("schema") == SCHEMA, "unexpected dossier schema")
    _require(
        document.get("artifact_layer") == "validation_annex",
        "external-error dossier must remain in the validation annex")
    _nonempty_text(document.get("dossier_id"), "dossier_id")
    claim = _mapping(document.get("claim"), "claim")
    _validate_scope(claim.get("scope"))
    grade = claim.get("grade")
    _require(
        grade in STRONG_GRADES | {UNRESOLVED_GRADE},
        "claim.grade is not admitted by v2")

    if grade in STRONG_GRADES:
        _validate_strong_claim(document)
    else:
        blockers = claim.get("blockers")
        _require(
            isinstance(blockers, list) and blockers and
            all(isinstance(item, str) and item.strip() for item in blockers),
            "unresolved dossier must name its blockers")

    cause = claim.get("cause_hypothesis")
    if cause is not None:
        cause = _mapping(cause, "claim.cause_hypothesis")
        _nonempty_text(
            cause.get("description"), "claim.cause_hypothesis.description")
        _require(
            cause.get("logical_prerequisite") is False,
            "a cause/typo hypothesis cannot be a logical prerequisite")

    review = _mapping(document.get("review"), "review")
    _require(
        review.get("status") in REVIEW_STATES,
        "review.status is invalid")
    if review["status"] == "CONFIRMED":
        _require(
            review.get("reviewer_kind") == "HUMAN_EXPERT",
            "only human-expert confirmation admits release")
        _nonempty_text(review.get("event_id"), "review.event_id")
    elif review["status"] == "REJECTED":
        _nonempty_text(review.get("reason"), "review.reason")
    return True


def release_admissible(document):
    """Return the dossier-only grade/review precondition, never admission.

    This historical predicate does not replay any named source, proof,
    component, or runtime bytes.  A consumer must not use or persist this
    Boolean as external-error evidence.  A future release admission must be a
    minimum consumed, content-bound, independently replayed boundary.
    """
    validate(document)
    return (
        document["claim"]["grade"] in STRONG_GRADES and
        document["review"]["status"] == "CONFIRMED")
