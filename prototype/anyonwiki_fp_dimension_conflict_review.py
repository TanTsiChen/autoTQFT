"""Bind the accepted AnyonWiki FP review to successor dossier evidence.

This module does not authenticate a reviewer and does not assign a record
disposition.  It remints each strictly PENDING assertion dossier as a distinct
CONFIRMED successor whose identity binds both the predecessor bytes and the
standalone human-review report bytes.  The generic candidate admission layer
then derives its review event from the complete successor dossier.
"""

import copy
import hashlib
import os
import re

import canonical_identity as CI
import external_error_dossier as EED
import external_error_dossier_admission as ADMISSION
import theory_candidate as CANDIDATE


REPORT_PATH = (
    "docs/reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md")
MANIFEST_SCHEMA = (
    "anyonwiki-fp-symbolic-assertion-human-review-manifest@v1")
SOURCE_VERSION = "a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc"
EXPECTED_ASSERTION_KEYS = (
    "anyonwiki:based-ring:FR_3_1_0_3#total",
    "anyonwiki:based-ring:FR_5_1_0_10#total",
    "anyonwiki:based-ring:FR_6_1_0_14#total",
    "anyonwiki:based-ring:FR_8_1_0_36#object:2",
    "anyonwiki:based-ring:FR_8_1_0_36#object:3",
    "anyonwiki:based-ring:FR_8_1_0_36#object:4",
    "anyonwiki:based-ring:FR_8_1_0_36#object:5",
    "anyonwiki:based-ring:FR_8_1_0_36#object:7",
    "anyonwiki:based-ring:FR_8_1_0_36#object:8",
    "anyonwiki:based-ring:FR_8_1_0_36#total",
)

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_BEGIN = b"<!-- autotqft-machine-review-manifest:begin -->\n```json\n"
_END = b"\n```\n<!-- autotqft-machine-review-manifest:end -->"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SUCCESSOR_PROTOCOL = b"autoTQFT\0anyonwiki-fp-reviewed-dossier@candidate-v1\0"
_PREDECESSOR_DESCRIPTION = (
    "exact PENDING predecessor dossier; no predecessor authority is inherited")
_REPORT_DESCRIPTION = (
    "standalone accepted human-expert assertion-scope review report")


class AnyonWikiFPConflictReviewRejected(ValueError):
    """The report, predecessor, or reviewed successor is not exact."""


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _portable_path(value, label):
    if (
            not isinstance(value, str) or not value or value.startswith("/") or
            "\\" in value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise AnyonWikiFPConflictReviewRejected(
            label + " is not a portable repository-relative path")
    return value


def _artifact(path, raw):
    return {"path": _portable_path(path, "review artifact path"),
            "sha256": _sha(raw)}


def _expected_manifest():
    return {
        "schema": MANIFEST_SCHEMA,
        "source_database": "anyonwiki",
        "source_version": SOURCE_VERSION,
        "decision": "CONFIRMED_FALSE_AT_ASSERTION_SCOPE",
        "assertion_keys": list(EXPECTED_ASSERTION_KEYS),
        "database_wide": False,
        "record_disposition_granted": False,
        "external_error_admission_authority": False,
    }


def parse_report(report_raw):
    """Return the unique canonical manifest embedded in exact report bytes."""
    if not isinstance(report_raw, bytes) or not report_raw:
        raise AnyonWikiFPConflictReviewRejected(
            "human-review report is not frozen nonempty bytes")
    if report_raw.count(_BEGIN) != 1 or report_raw.count(_END) != 1:
        raise AnyonWikiFPConflictReviewRejected(
            "human-review report lacks one exact machine manifest")
    before, remainder = report_raw.split(_BEGIN, 1)
    manifest_raw, after = remainder.split(_END, 1)
    if not before or not after.endswith(b"\n"):
        raise AnyonWikiFPConflictReviewRejected(
            "human-review report manifest placement is malformed")
    try:
        manifest = CI.loads_exact_json(manifest_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiFPConflictReviewRejected(
            "human-review manifest is not exact JSON") from exc
    if (
            CI.canonical_bytes(manifest) != manifest_raw or
            manifest != _expected_manifest()):
        raise AnyonWikiFPConflictReviewRejected(
            "human-review manifest scope or canonical bytes changed")
    return manifest


def load_report(path=None):
    if path is None:
        path = os.path.join(REPO, REPORT_PATH)
    direct = os.path.abspath(path)
    resolved = os.path.realpath(direct)
    expected = os.path.realpath(os.path.join(REPO, REPORT_PATH))
    if direct != resolved or resolved != expected or not os.path.isfile(resolved):
        raise AnyonWikiFPConflictReviewRejected(
            "human-review report is absent, symlinked, or not canonical")
    raw = open(resolved, "rb").read()
    parse_report(raw)
    return raw


def _load_dossier(raw, label):
    if not isinstance(raw, bytes):
        raise AnyonWikiFPConflictReviewRejected(label + " is not frozen bytes")
    try:
        value = CANDIDATE._load_json_bytes(raw, label, allow_float=False)
        EED.validate(value)
    except (KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiFPConflictReviewRejected(
            label + " does not satisfy the dossier contract") from exc
    return value


def candidate_key(dossier):
    try:
        scope = dossier["claim"]["scope"]
        tokens = CANDIDATE._load_json_bytes(
            dossier["claim"]["source_assertion"][
                "raw_tokens_under_judgment"].encode("utf-8"),
            "FP dossier raw tokens", allow_float=False)
    except (KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiFPConflictReviewRejected(
            "FP dossier does not expose an exact assertion key") from exc
    if not isinstance(tokens, dict) or set(tokens) != {
            "assertion_key", "source_token", "source_exact_identity",
            "derived_exact_identity"}:
        raise AnyonWikiFPConflictReviewRejected(
            "FP dossier source-token judgment shape changed")
    key = scope["source_record_id"] + "#" + tokens["assertion_key"]
    if key not in EXPECTED_ASSERTION_KEYS:
        raise AnyonWikiFPConflictReviewRejected(
            "FP dossier leaves the accepted assertion scope")
    return key


def _successor_id(predecessor_raw, report_raw, key):
    return "external-error-dossier-sha256:" + _sha(
        _SUCCESSOR_PROTOCOL + _sha(predecessor_raw).encode("ascii") + b"\0" +
        _sha(report_raw).encode("ascii") + b"\0" + key.encode("utf-8"))


def build_successor(predecessor_raw, predecessor_path, report_raw):
    """Remint one assertion dossier and return dossier plus review-event bytes."""
    parse_report(report_raw)
    if report_raw != load_report():
        raise AnyonWikiFPConflictReviewRejected(
            "human-review report bytes differ from the accepted repo document")
    predecessor = _load_dossier(predecessor_raw, "pending FP predecessor")
    if predecessor.get("review") != {"status": "PENDING"}:
        raise AnyonWikiFPConflictReviewRejected(
            "FP reviewed successor requires one strictly PENDING predecessor")
    key = candidate_key(predecessor)
    successor = copy.deepcopy(predecessor)
    successor["claim"]["controls"].extend([
        {
            "description": _PREDECESSOR_DESCRIPTION,
            "artifact": _artifact(predecessor_path, predecessor_raw),
        },
        {
            "description": _REPORT_DESCRIPTION,
            "artifact": _artifact(REPORT_PATH, report_raw),
        },
    ])
    successor["dossier_id"] = _successor_id(
        predecessor_raw, report_raw, key)
    successor["review"] = {
        "status": "CONFIRMED",
        "reviewer_kind": "HUMAN_EXPERT",
        "event_id": "pending-content-binding",
    }
    successor["review"]["event_id"] = ADMISSION.expected_review_event_id(
        successor)
    successor_raw = CI.canonical_bytes(successor)
    review_event_raw = ADMISSION.build_review_event_artifact(successor_raw)
    validate_successor(
        successor_raw, predecessor_raw, predecessor_path, report_raw,
        review_event_raw)
    return successor, successor_raw, review_event_raw


def validate_successor(
        successor_raw, predecessor_raw, predecessor_path, report_raw,
        review_event_raw):
    parse_report(report_raw)
    if report_raw != load_report():
        raise AnyonWikiFPConflictReviewRejected(
            "human-review report bytes differ from the accepted repo document")
    predecessor = _load_dossier(predecessor_raw, "pending FP predecessor")
    successor = _load_dossier(successor_raw, "reviewed FP successor")
    if CI.canonical_bytes(successor) != successor_raw:
        raise AnyonWikiFPConflictReviewRejected(
            "reviewed FP successor is not canonical frozen bytes")
    if predecessor.get("review") != {"status": "PENDING"}:
        raise AnyonWikiFPConflictReviewRejected(
            "reviewed FP predecessor is not strictly PENDING")
    key = candidate_key(predecessor)
    if candidate_key(successor) != key:
        raise AnyonWikiFPConflictReviewRejected(
            "reviewed FP successor changed its assertion scope")
    expected_claim = copy.deepcopy(predecessor["claim"])
    expected_claim["controls"].extend([
        {
            "description": _PREDECESSOR_DESCRIPTION,
            "artifact": _artifact(predecessor_path, predecessor_raw),
        },
        {
            "description": _REPORT_DESCRIPTION,
            "artifact": _artifact(REPORT_PATH, report_raw),
        },
    ])
    expected_id = _successor_id(predecessor_raw, report_raw, key)
    expected_review = {
        "status": "CONFIRMED",
        "reviewer_kind": "HUMAN_EXPERT",
        "event_id": ADMISSION.expected_review_event_id(successor),
    }
    if not (
            successor["claim"] == expected_claim and
            successor["dossier_id"] == expected_id and
            successor["dossier_id"] != predecessor["dossier_id"] and
            successor["review"] == expected_review and
            successor["artifact_layer"] == "validation_annex"):
        raise AnyonWikiFPConflictReviewRejected(
            "reviewed FP successor is not an exact no-inheritance remint")
    try:
        rebuilt_event = ADMISSION.build_review_event_artifact(successor_raw)
    except ValueError as exc:
        raise AnyonWikiFPConflictReviewRejected(
            "reviewed FP event does not bind the complete successor") from exc
    if review_event_raw != rebuilt_event:
        raise AnyonWikiFPConflictReviewRejected(
            "reviewed FP event bytes changed")
    return successor


def confirm_all(pending_paths_by_key, artifact_root, report_path=None):
    """Confirm exactly the ten reviewed predecessor files, no more or fewer."""
    report_raw = load_report(report_path)
    if not isinstance(pending_paths_by_key, dict) or set(
            pending_paths_by_key) != set(EXPECTED_ASSERTION_KEYS):
        raise AnyonWikiFPConflictReviewRejected(
            "pending FP predecessor inventory is incomplete or expanded")
    root = os.path.realpath(artifact_root)
    results = {}
    for key in EXPECTED_ASSERTION_KEYS:
        direct = os.path.abspath(pending_paths_by_key[key])
        resolved = os.path.realpath(direct)
        if (
                os.path.commonpath((root, resolved)) != root or
                os.path.islink(direct) or not os.path.isfile(resolved)):
            raise AnyonWikiFPConflictReviewRejected(
                "pending FP predecessor escapes or is absent from its root")
        relative = os.path.relpath(resolved, root).replace(os.sep, "/")
        raw = open(resolved, "rb").read()
        successor, successor_raw, event_raw = build_successor(
            raw, relative, report_raw)
        if candidate_key(successor) != key:
            raise AnyonWikiFPConflictReviewRejected(
                "pending FP predecessor path is keyed to another assertion")
        results[key] = {
            "dossier": successor,
            "dossier_raw": successor_raw,
            "review_event_raw": event_raw,
            "predecessor_raw": raw,
            "predecessor_path": relative,
        }
    return results


def artifact_closure(dossier, artifact_root, report_raw=None):
    """Load exactly the evidence paths named by one reviewed successor."""
    if report_raw is None:
        report_raw = load_report()
    root = os.path.realpath(artifact_root)
    closure = {}
    for _role, reference in ADMISSION._evidence_specs(dossier):
        path = _portable_path(reference["path"], "dossier evidence path")
        if path == REPORT_PATH:
            raw = report_raw
        else:
            direct = os.path.abspath(os.path.join(root, path))
            resolved = os.path.realpath(direct)
            if (
                    os.path.commonpath((root, resolved)) != root or
                    os.path.islink(direct) or not os.path.isfile(resolved)):
                raise AnyonWikiFPConflictReviewRejected(
                    "dossier evidence is absent, symlinked, or escapes its root")
            raw = open(resolved, "rb").read()
        if _sha(raw) != reference["sha256"]:
            raise AnyonWikiFPConflictReviewRejected(
                "dossier evidence bytes differ from their exact reference")
        previous = closure.setdefault(path, raw)
        if previous != raw:
            raise AnyonWikiFPConflictReviewRejected(
                "one evidence path names two different byte strings")
    return closure
