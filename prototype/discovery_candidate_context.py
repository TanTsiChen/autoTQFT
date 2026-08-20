"""Shared exact discovery-campaign/candidate input freeze.

This module owns only path-safe loading and exact content binding.  It assigns
no solver, verifier, equivalence, admission, or writer semantics.  Scientific
adapters construct their own result authorities and execution contracts from
the returned frozen bytes.
"""

import hashlib
import os

import db_schema as DBS
import discovery_campaign as CAMPAIGN
import theory_candidate as CANDIDATE


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _regular_file(path, label):
    if not isinstance(path, str) or not path:
        raise ValueError(label + " path is absent")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(direct)
    # Platform aliases such as macOS /var -> /private/var are allowed; the
    # file itself may not be a symlink. Candidate-root members below use the
    # stricter repository-relative resolver in theory_candidate.
    if os.path.islink(direct) or not os.path.isfile(resolved):
        raise ValueError(label + " is absent, non-regular, or a symlink")
    return resolved


def _load_exact_json(path, label):
    path = _regular_file(path, label)
    raw = open(path, "rb").read()
    document = CANDIDATE._load_json_bytes(raw, label, allow_float=False)
    return path, document, raw


def load(campaign_path, *, root, repo=REPO):
    """Freeze one validated campaign, candidate envelope, and payload.

    The returned dictionaries and byte strings are caller-local observations;
    no process-persistent capability or scientific verdict is minted here.
    """
    root_direct = os.path.abspath(root)
    candidate_root = os.path.realpath(root_direct)
    if (
            os.path.islink(root_direct) or
            not os.path.isdir(candidate_root)):
        raise ValueError(
            "discovery candidate root is absent, non-directory, or a symlink")

    campaign_path, campaign, campaign_raw = _load_exact_json(
        campaign_path, "discovery campaign")
    CAMPAIGN.validate_campaign(campaign, root=candidate_root, repo=repo)

    body = campaign["body"]
    candidate_path = CANDIDATE._payload_path(
        candidate_root, body["candidate"]["file"])
    candidate_path, candidate, candidate_raw = _load_exact_json(
        candidate_path, "theory-candidate envelope")
    CANDIDATE.validate_envelope(candidate, root=candidate_root)
    if (
            body["candidate"]["file_sha256"] != _sha256(candidate_raw) or
            body["candidate"]["candidate_record_id"] !=
                candidate["candidate_record_id"]):
        raise ValueError(
            "theory-candidate envelope changed during discovery freeze")

    payload = candidate["body"]["payload"]
    payload_path = CANDIDATE._payload_path(candidate_root, payload["file"])
    payload_raw = open(payload_path, "rb").read()
    if (
            payload["byte_length"] != len(payload_raw) or
            payload["sha256"] != _sha256(payload_raw)):
        raise ValueError(
            "theory-candidate payload changed during discovery freeze")

    input_document = None
    input_spec = None
    if (
            payload["media_type"] == "application/json" and
            payload["payload_schema"] == DBS.SPEC_V3 and
            payload["kind"] in {
                "claimed_exact_presentation", "partial_exact_constraints"}):
        input_document = CANDIDATE._load_json_bytes(
            payload_raw, "discovery input spec", allow_float=False)
        DBS.validate_spec_v3(input_document)
        input_spec = {
            "schema": DBS.SPEC_V3,
            "indexing": input_document["indexing"],
            "file_sha256": _sha256(payload_raw),
            "byte_length": len(payload_raw),
        }

    return {
        "candidate_root": candidate_root,
        "campaign_path": campaign_path,
        "campaign": campaign,
        "campaign_raw": campaign_raw,
        "candidate_path": candidate_path,
        "candidate": candidate,
        "candidate_raw": candidate_raw,
        "payload_path": payload_path,
        "payload_raw": payload_raw,
        "input_document": input_document,
        "input_spec": input_spec,
        "request": dict(candidate["body"]["requested_claim"]),
        "bindings": {
            "campaign": {
                "campaign_id": campaign["campaign_id"],
                "file_sha256": _sha256(campaign_raw),
                "byte_length": len(campaign_raw),
            },
            "candidate": {
                "candidate_record_id": candidate["candidate_record_id"],
                "envelope_file_sha256": _sha256(candidate_raw),
                "envelope_byte_length": len(candidate_raw),
                "payload_kind": payload["kind"],
                "payload_schema": payload["payload_schema"],
                "payload_file_sha256": _sha256(payload_raw),
                "payload_byte_length": len(payload_raw),
            },
            "ruleset": {
                "id": body["ruleset"]["ruleset"],
                "registry_file_sha256": body["ruleset"]["file_sha256"],
            },
        },
    }
