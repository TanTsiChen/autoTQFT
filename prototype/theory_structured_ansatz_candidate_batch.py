#!/usr/bin/env python3
"""Freeze a finite ordered batch of untrusted structured-ansatz proposals.

This manifest is an execution input, not an execution result.  Each row is a
content-bound existing ``theory-candidate@v1`` envelope and its payload.  The
manifest grants no category, coverage, identity, novelty, lifecycle, resume,
or writer authority; later claim-specific executors must still exactify and
verify every selected row through their existing public paths.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

import jsonschema

import canonical_identity as CI
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_candidate as CANDIDATE


SCHEMA = "structured-ansatz-candidate-batch@v1-candidate"
ID_PREFIX = "structured-ansatz-candidate-batch-sha256-"
AUTHORITY = "finite_ordered_untrusted_proposal_plan_no_verdict_no_execution"
_DOMAIN = b"autoTQFT\0structured-ansatz-candidate-batch@v1\0"
_SUPPORTED_BLOCKING_PROFILES = ("fusion_category", "braided_fusion_category")
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "equivalence_authority": False,
    "own_canon_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}

_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_structured_ansatz_candidate_batch_v1_candidate.schema.json")


class StructuredAnsatzCandidateBatchRejected(ValueError):
    """The finite untrusted input manifest or one candidate changed."""


def _reject(message):
    raise StructuredAnsatzCandidateBatchRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _safe_relative(root, relative):
    try:
        return Path(CANDIDATE._payload_path(root, relative))
    except (OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzCandidateBatchRejected(
            "candidate envelope path is not one safe regular file") from exc


def _load_candidate(root, relative, blocking_profile):
    path = _safe_relative(root, relative)
    try:
        raw = path.read_bytes()
        candidate = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(candidate) != raw:
            _reject("candidate envelope is not canonical exact JSON")
        CANDIDATE.validate_envelope(candidate, root=root)
        body = candidate["body"]
        payload = body["payload"]
        request = body["requested_claim"]
        if (
                body["authority"] != CANDIDATE.AUTHORITY or
                body["origin"]["coordinate_lane"] != "category_coordinate" or
                payload["kind"] != "structured_ansatz" or
                payload["media_type"] != "application/json" or
                payload["payload_schema"] != EXACTIFIER.ANSATZ_SCHEMA or
                payload["object_coordinate_closure_assertion"] !=
                    "not_claimed" or
                request["presentation_profile"] != "scalar@v1" or
                request["blocking_profile"] != blocking_profile):
            _reject("candidate is outside the selected structured-ansatz lane")
    except StructuredAnsatzCandidateBatchRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise StructuredAnsatzCandidateBatchRejected(
            "candidate envelope could not be reopened") from exc
    return {
        "candidate_record_id": candidate["candidate_record_id"],
        "envelope_file": relative,
        "envelope_byte_count": len(raw),
        "envelope_sha256": _sha256(raw),
        "payload_file": payload["file"],
        "payload_byte_count": payload["byte_length"],
        "payload_sha256": payload["sha256"],
        "payload_schema": payload["payload_schema"],
        "producer_kind": body["origin"]["producer_kind"],
        "producer_ruleset": body["origin"]["producer_ruleset"],
    }


def _batch_id(body):
    return ID_PREFIX + _sha256(_DOMAIN + CI.canonical_bytes(body))


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise StructuredAnsatzCandidateBatchRejected(
            "structured-ansatz batch schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate(document, *, root):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise StructuredAnsatzCandidateBatchRejected(
            "structured-ansatz batch fails its strict schema") from exc
    body = document["body"]
    rows = body["candidates"]
    if (
            document["batch_id"] != _batch_id(body) or
            body["authority"] != AUTHORITY or
            body["candidate_count"] != len(rows) or
            [row["candidate_ordinal"] for row in rows] !=
                list(range(1, len(rows) + 1)) or
            len({row["candidate_record_id"] for row in rows}) != len(rows) or
            len({row["envelope_file"] for row in rows}) != len(rows) or
            len({row["payload_sha256"] for row in rows}) != len(rows) or
            body["execution_started"] is not False or
            body["exactification_started"] is not False or
            body["solver_invoked"] is not False or
            body["verifier_invoked"] is not False or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("structured-ansatz batch crossed its finite input boundary")
    blocking_profile = body["blocking_profile"]
    expected = []
    for ordinal, row in enumerate(rows, 1):
        reopened = _load_candidate(
            root, row["envelope_file"], blocking_profile)
        expected.append({"candidate_ordinal": ordinal, **reopened})
    if rows != expected:
        _reject("structured-ansatz batch differs from current exact inputs")
    return document


def build(root, candidate_files, *, blocking_profile):
    if blocking_profile not in _SUPPORTED_BLOCKING_PROFILES:
        _reject("structured-ansatz batch selected an unsupported route")
    if isinstance(candidate_files, (str, bytes)):
        _reject("candidate files must be one finite ordered sequence")
    try:
        files = list(candidate_files)
    except TypeError as exc:
        raise StructuredAnsatzCandidateBatchRejected(
            "candidate files are not iterable") from exc
    if not files:
        _reject("structured-ansatz batch must contain at least one candidate")
    if any(type(relative) is not str or not relative for relative in files):
        _reject("structured-ansatz batch contains an invalid candidate path")
    rows = [
        {"candidate_ordinal": ordinal,
         **_load_candidate(root, relative, blocking_profile)}
        for ordinal, relative in enumerate(files, 1)]
    body = {
        "authority": AUTHORITY,
        "blocking_profile": blocking_profile,
        "presentation_profile": "scalar@v1",
        "candidate_count": len(rows),
        "candidates": rows,
        "finite_plan_frozen": True,
        "candidate_order_scientifically_verdict_inert": True,
        "all_payloads_untrusted": True,
        "execution_started": False,
        "exactification_started": False,
        "solver_invoked": False,
        "verifier_invoked": False,
        **dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": SCHEMA,
        "batch_id": _batch_id(body),
        "body": body,
    }
    return validate(document, root=root)


def loads(raw, *, root):
    if not isinstance(raw, bytes):
        _reject("structured-ansatz batch is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise StructuredAnsatzCandidateBatchRejected(
            "structured-ansatz batch is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("structured-ansatz batch is not canonical exact JSON")
    return validate(document, root=root)


def main(argv=None):
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("--root", required=True)
    build_parser.add_argument(
        "--blocking-profile", required=True,
        choices=_SUPPORTED_BLOCKING_PROFILES)
    build_parser.add_argument("candidate", nargs="+")
    load_parser = subparsers.add_parser("validate")
    load_parser.add_argument("manifest")
    load_parser.add_argument("--root", required=True)
    arguments = parser.parse_args(argv)
    if arguments.command is None:
        print(
            "structured-ansatz candidate batch: UNRUN "
            "(explicit build or validate required)")
        return 0
    if arguments.command == "build":
        document = build(
            arguments.root, arguments.candidate,
            blocking_profile=arguments.blocking_profile)
        print(CI.canonical_json(document))
        return 0
    raw = _safe_relative(
        os.path.dirname(os.path.abspath(arguments.manifest)),
        os.path.basename(arguments.manifest)).read_bytes()
    document = loads(raw, root=arguments.root)
    print("structured-ansatz candidate batch: %s (%d candidates)" % (
        document["batch_id"], document["body"]["candidate_count"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
