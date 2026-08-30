"""Method-labelled untrusted parameter input for finite-symmetry search."""

from __future__ import annotations

import functools
import hashlib
import os
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI


SCHEMA = "theory-candidate@v1"
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = _PROTOTYPE / "schemas" / "theory_candidate_v1.schema.json"
_REQUEST = {
    "presentation_profile": "scalar@v1",
    "blocking_profile": "braided_fusion_category",
    "blocking_claims": ["object_existence"],
    "optional_enrichment_profiles": [],
}


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


def resolve_file(root, relative):
    """Resolve one regular source file without symlinks or root escape."""
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("finite-symmetry source path is not safe and relative")
    root_real = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root_real, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([root_real, resolved]) != root_real or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError("finite-symmetry source file escapes, links, or is absent")
    return resolved


def _candidate_id(body):
    digest = hashlib.sha256(
        b"autoTQFT\0theory-candidate@v1\0" +
        CI.canonical_bytes(body)).hexdigest()
    return "theory-candidate-sha256:" + digest


def validate_parameter_candidate(document, *, root):
    """Validate the one proposal shape admitted by current symmetry search."""
    _validator().validate(document)
    body = document["body"]
    payload = body["payload"]
    if (
            body["authority"] != AUTHORITY or
            document["candidate_record_id"] != _candidate_id(body) or
            body["requested_claim"] != _REQUEST or
            payload["kind"] != "structured_ansatz" or
            payload["media_type"] != "application/json" or
            payload["object_coordinate_closure_assertion"] != "not_claimed"):
        raise ValueError("finite-symmetry parameter candidate crossed its scope")
    path = resolve_file(root, payload["file"])
    raw = Path(path).read_bytes()
    if (
            len(raw) != payload["byte_length"] or
            hashlib.sha256(raw).hexdigest() != payload["sha256"]):
        raise ValueError("finite-symmetry parameter bytes changed")
    parameter = CI.loads_exact_json(raw.decode("utf-8"))
    if (
            CI.canonical_bytes(parameter) != raw or
            not isinstance(parameter, dict) or
            parameter.get("schema") != payload["payload_schema"]):
        raise ValueError("finite-symmetry parameter is not canonical exact JSON")
    return document


def build_parameter_candidate(
        root, payload_file, payload_schema, coordinate_lane,
        producer_kind, producer_ruleset):
    """Build one untrusted, content-bound symmetry-parameter candidate."""
    raw = Path(resolve_file(root, payload_file)).read_bytes()
    body = {
        "authority": AUTHORITY,
        "origin": {
            "coordinate_lane": coordinate_lane,
            "producer_kind": producer_kind,
            "producer_ruleset": producer_ruleset,
        },
        "payload": {
            "kind": "structured_ansatz",
            "file": payload_file,
            "media_type": "application/json",
            "payload_schema": payload_schema,
            "byte_length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "object_coordinate_closure_assertion": "not_claimed",
        },
        "requested_claim": dict(_REQUEST),
    }
    document = {
        "schema": SCHEMA,
        "candidate_record_id": _candidate_id(body),
        "body": body,
    }
    return validate_parameter_candidate(document, root=root)
