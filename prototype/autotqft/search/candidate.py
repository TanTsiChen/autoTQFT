"""Untrusted structured parameters and complete mathematical research inputs."""

from __future__ import annotations

import functools
import hashlib
import os
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI, files as FILES


SCHEMA = "theory-candidate@v1"
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = _PROTOTYPE / "schemas" / "theory_candidate_v1.schema.json"


class ParameterRejected(ValueError):
    """The selected proposal's mathematical input failed its parameter check."""


def write_complete_input(run_root, ordinal, value, profile):
    """Write supplied mathematical data once and return its run-local locator.

    The producing caller checks its intake; full scientific verification is
    still owed. Provenance and accounting belong to the caller's research row,
    not a second envelope around the complete data.
    """
    if type(ordinal) is not int or ordinal < 1:
        raise ValueError("a complete input needs a positive run-local ordinal")
    if profile not in ("fusion_category", "braided_fusion_category"):
        raise ValueError("unsupported complete-input profile")
    artifact = "candidates/%04d-input.json" % ordinal
    target = Path(run_root) / artifact
    target.parent.mkdir(parents=True, exist_ok=True)
    # An uncommitted slot can contain bytes left by failed ingestion. The
    # ledger chooses fresh committed ordinals; retry may replace that scratch
    # file. Completed proof publication has its own non-overwriting writer.
    FILES.replace_bytes(target, CI.source_bytes(value))
    return {"candidate_record_id": "complete-input:%d" % ordinal,
            "artifact": artifact, "categorical_profile": profile}


def parameter_body(document, schema, family, profile="complete-exact-nfr-presentation@v1"):
    """Select mathematical input, not an identity of its current description.

    Old proposal IDs, stratum references and diagnostic declarations are not
    input-validation rules. Retained-file integrity belongs to the reader.
    Each constructor checks its own coordinates after this routing check.
    """
    if not isinstance(document, dict) or document.get("schema") != schema:
        raise ParameterRejected("unsupported parameter schema")
    body = document.get("body")
    if (not isinstance(body, dict) or body.get("family") != family or
            body.get("requested_output") != profile):
        raise ParameterRejected("parameter changed its construction family or output profile")
    return body


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


def _relative_file(relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("finite-symmetry source path is not safe and relative")


def resolve_file(root, relative):
    """Resolve one regular source file without symlinks or root escape."""
    _relative_file(relative)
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


def load_parameter_candidate(document, *, root=None, parameter_raw=None):
    """Validate once and return the envelope, research parameter and frozen bytes.

    Use source files OR already frozen payload bytes, never both. Consumers
    use the returned bytes; later filesystem changes cannot replace this input.
    """
    _validator().validate(document)
    body = document["body"]
    payload = body["payload"]
    claim = body["requested_claim"]
    if (
            body["authority"] != AUTHORITY or
            document["candidate_record_id"] != _candidate_id(body) or
            claim["blocking_profile"] not in ("fusion_category", "braided_fusion_category") or
            claim["blocking_claims"] != ["object_existence"] or
            claim["optional_enrichment_profiles"] != [] or
            payload["kind"] != "structured_ansatz" or
            payload["media_type"] != "application/json" or
            payload["object_coordinate_closure_assertion"] != "not_claimed"):
        raise ValueError("finite-symmetry parameter candidate crossed its scope")
    if (root is None) == (parameter_raw is None):
        raise ValueError("candidate needs exactly one payload source")
    _relative_file(payload["file"])
    raw = (Path(resolve_file(root, payload["file"])).read_bytes()
           if parameter_raw is None else parameter_raw)
    if not isinstance(raw, bytes):
        raise ValueError("candidate payload is not frozen bytes")
    if (
            len(raw) != payload["byte_length"] or
            hashlib.sha256(raw).hexdigest() != payload["sha256"]):
        raise ValueError("finite-symmetry parameter bytes changed")
    parameter = CI.loads_source_json(raw, "finite-symmetry parameter", allow_float=True)
    if (
            not isinstance(parameter, dict) or
            parameter.get("schema") != payload["payload_schema"]):
        raise ValueError("finite-symmetry parameter is not a JSON object of its declared schema")
    return document, parameter, raw


def build_parameter_candidate(
        root, payload_file, payload_schema, coordinate_lane,
        producer_kind, producer_ruleset, *, presentation_profile="scalar@v1",
        blocking_profile="braided_fusion_category"):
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
        "requested_claim": {
            "presentation_profile": presentation_profile,
            "blocking_profile": blocking_profile,
            "blocking_claims": ["object_existence"],
            "optional_enrichment_profiles": [],
        },
    }
    document = {
        "schema": SCHEMA,
        "candidate_record_id": _candidate_id(body),
        "body": body,
    }
    return load_parameter_candidate(document, parameter_raw=raw)[0]
