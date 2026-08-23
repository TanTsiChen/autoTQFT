"""Untrusted open-literature context for theory proposal generation.

This module deliberately sits beside, rather than inside, ``theory-candidate``.
Literature context may change which candidate a proposer emits, but it is not
an input to validation of a fixed candidate and is never a discovery,
equivalence, novelty, admission, or release receipt.

The context stores inspected-source metadata and concise proposal notes, not
source documents or verbatim excerpts.  A theorem or convention later used to
support a scientific claim must be promoted independently through the
scientific-reference policy.
"""

import argparse
import copy
import hashlib
import json
import os
import re

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import theory_candidate as CANDIDATE


CONTEXT_SCHEMA = "literature-proposal-context@v1-candidate"
ATTRIBUTION_SCHEMA = "literature-candidate-attribution@v1-candidate"
SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "schemas",
    "literature_proposal_context_v1_candidate.schema.json",
)

_CONTEXT_PREFIX = b"autoTQFT\0literature-proposal-context@v1-candidate\0"
_ATTRIBUTION_PREFIX = (
    b"autoTQFT\0literature-candidate-attribution@v1-candidate\0")
_ENTRY_ID = re.compile(r"^[a-z][a-z0-9._-]{0,99}$")
_LOCATOR_PREFIXES = (
    "https://", "doi:", "isbn:", "arxiv:", "repo-reference:")

_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "verifier_authority": False,
    "equivalence_authority": False,
    "three_database_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "standalone_evidence_authority": False,
}


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _document_id(prefix, label, body):
    return "%s-sha256:%s" % (
        label, hashlib.sha256(prefix + CI.canonical_bytes(body)).hexdigest())


def _validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_entry_semantics(entries):
    identifiers = []
    ordinals = []
    for entry in entries:
        entry_id = entry["entry_id"]
        if not _ENTRY_ID.fullmatch(entry_id):
            raise ValueError("literature context entry ID is invalid")
        identifiers.append(entry_id)
        ordinals.append(entry["retrieval"]["ordinal"])
        locator = entry["citation"]["stable_locator"]
        if not locator.startswith(_LOCATOR_PREFIXES):
            raise ValueError("literature source has no portable stable locator")
        if entry["knowledge"]["verbatim_excerpt_included"] is not False:
            raise ValueError("literature context cannot embed verbatim excerpts")
        if entry["context_use_status"] != (
                "proposal_context_only_no_claim_promotion"):
            raise ValueError("literature context use was promoted without review")
    if identifiers != sorted(identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("literature entries are not unique canonical ID order")
    if sorted(ordinals) != list(range(1, len(entries) + 1)):
        raise ValueError("literature retrieval ordinals are not exact 1..N")


def validate_context(document):
    _validator().validate(document)
    if document.get("schema") != CONTEXT_SCHEMA:
        raise ValueError("not a literature proposal context")
    body = document["body"]
    if body["authority_boundaries"] != _FALSE_AUTHORITIES:
        raise ValueError("literature context authority boundary changed")
    firewall = body["source_firewall"]
    if firewall != {
            "exact_external_database_rows_included": False,
            "post_freeze_comparison_answers_included": False,
            "prior_product_catalogue_entries_included": False,
            "literature_search_miss_is_evidence": False,
            "open_literature_is_exhaustive": False,
            "candidate_citation_required": False,
            "scientific_reference_promotion_is_automatic": False,
    }:
        raise ValueError("literature context source firewall changed")
    _validate_entry_semantics(body["entries"])
    expected = _document_id(_CONTEXT_PREFIX, "literature-context", body)
    if document["context_id"] != expected:
        raise ValueError("literature context ID is stale")
    return document


def build_context(purpose, entries):
    """Build one non-exhaustive inspected-literature proposal context."""
    body = {
        "purpose": purpose,
        "source_firewall": {
            "exact_external_database_rows_included": False,
            "post_freeze_comparison_answers_included": False,
            "prior_product_catalogue_entries_included": False,
            "literature_search_miss_is_evidence": False,
            "open_literature_is_exhaustive": False,
            "candidate_citation_required": False,
            "scientific_reference_promotion_is_automatic": False,
        },
        "entries": sorted(copy.deepcopy(list(entries)), key=lambda row: row["entry_id"]),
        "authority_boundaries": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": CONTEXT_SCHEMA,
        "context_id": _document_id(
            _CONTEXT_PREFIX, "literature-context", body),
        "body": body,
    }
    return validate_context(document)


def canonical_context_bytes(document):
    validate_context(document)
    return CI.canonical_bytes(document) + b"\n"


def load_context(path):
    direct = os.path.abspath(path)
    resolved = os.path.realpath(direct)
    # Permit platform aliases such as macOS /var -> /private/var while still
    # rejecting a symlink at the context-file leaf.
    if os.path.islink(direct) or not os.path.isfile(resolved):
        raise ValueError("literature context is absent, non-regular, or a symlink")
    raw = open(resolved, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("literature context is not exact JSON") from exc
    validate_context(document)
    if raw != CI.canonical_bytes(document) + b"\n":
        raise ValueError("literature context is not canonical single-line JSON")
    return document, raw


def source_firewalled_proposal_environment(environment=None):
    """Scrub database answer keys while retaining ordinary proposal context."""
    clean = dict(os.environ if environment is None else environment)
    forbidden = set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT)
    forbidden.update(CAMPAIGN.PRIOR_PRODUCT_ENVIRONMENT)
    for key in forbidden:
        clean.pop(key, None)
    return clean


def render_prompt_context(document):
    """Render inspected notes for an untrusted proposer, never a verifier."""
    validate_context(document)
    rows = sorted(
        document["body"]["entries"],
        key=lambda row: row["retrieval"]["ordinal"])
    payload = []
    for row in rows:
        knowledge = dict(row["knowledge"])
        knowledge.pop("verbatim_excerpt_included")
        payload.append({
            "entry_id": row["entry_id"],
            "citation": row["citation"],
            "knowledge": knowledge,
            "context_use_status": row["context_use_status"],
        })
    return "\n".join([
        "UNTRUSTED OPEN-LITERATURE PROPOSAL CONTEXT",
        "Use these inspected notes only to suggest candidates or strategies.",
        "Do not infer validity, novelty, completeness, or database absence.",
        CI.canonical_json(payload),
    ])


def fixed_candidate_projection(candidate, *, root):
    """Return the exact fixed-candidate verifier input, with no context input."""
    CANDIDATE.validate_envelope(candidate, root=root)
    payload = candidate["body"]["payload"]
    path = CANDIDATE._payload_path(root, payload["file"])
    raw = open(path, "rb").read()
    return {
        "candidate_record_id": candidate["candidate_record_id"],
        "candidate_payload_sha256": _sha256(raw),
        "candidate_payload_byte_length": len(raw),
        "requested_claim": copy.deepcopy(candidate["body"]["requested_claim"]),
    }


def build_attribution(context, candidate, *, root):
    """Record optional proposal provenance without changing candidate input."""
    validate_context(context)
    projection = fixed_candidate_projection(candidate, root=root)
    context_raw = CI.canonical_bytes(context) + b"\n"
    candidate_raw = CI.canonical_bytes(candidate) + b"\n"
    body = {
        "context": {
            "context_id": context["context_id"],
            "canonical_document_sha256": _sha256(context_raw),
            "canonical_document_byte_length": len(context_raw),
        },
        "candidate": {
            "candidate_record_id": candidate["candidate_record_id"],
            "canonical_envelope_sha256": _sha256(candidate_raw),
            "canonical_envelope_byte_length": len(candidate_raw),
            "fixed_verification_projection": projection,
        },
        "verification_boundary": {
            "literature_context_is_optional": True,
            "literature_context_consumed_by_verifier": False,
            "retrieval_rank_consumed_by_verifier": False,
            "provenance_consumed_by_verifier": False,
            "candidate_bytes_are_only_proposal_input_to_verifier": True,
            "claim_support_requires_separate_scientific_reference": True,
        },
        "authority_boundaries": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": ATTRIBUTION_SCHEMA,
        "attribution_id": _document_id(
            _ATTRIBUTION_PREFIX, "literature-attribution", body),
        "body": body,
    }
    validate_attribution(document, context, candidate, root=root)
    return document


def validate_attribution(document, context, candidate, *, root):
    _validator().validate(document)
    if document.get("schema") != ATTRIBUTION_SCHEMA:
        raise ValueError("not a literature candidate attribution")
    validate_context(context)
    CANDIDATE.validate_envelope(candidate, root=root)
    body = document["body"]
    if body["authority_boundaries"] != _FALSE_AUTHORITIES:
        raise ValueError("literature attribution authority boundary changed")
    expected_boundary = {
        "literature_context_is_optional": True,
        "literature_context_consumed_by_verifier": False,
        "retrieval_rank_consumed_by_verifier": False,
        "provenance_consumed_by_verifier": False,
        "candidate_bytes_are_only_proposal_input_to_verifier": True,
        "claim_support_requires_separate_scientific_reference": True,
    }
    if body["verification_boundary"] != expected_boundary:
        raise ValueError("literature attribution verification boundary changed")
    context_raw = CI.canonical_bytes(context) + b"\n"
    candidate_raw = CI.canonical_bytes(candidate) + b"\n"
    if body["context"] != {
            "context_id": context["context_id"],
            "canonical_document_sha256": _sha256(context_raw),
            "canonical_document_byte_length": len(context_raw),
    }:
        raise ValueError("literature attribution context binding changed")
    expected_candidate = {
        "candidate_record_id": candidate["candidate_record_id"],
        "canonical_envelope_sha256": _sha256(candidate_raw),
        "canonical_envelope_byte_length": len(candidate_raw),
        "fixed_verification_projection": fixed_candidate_projection(
            candidate, root=root),
    }
    if body["candidate"] != expected_candidate:
        raise ValueError("literature attribution candidate binding changed")
    expected_id = _document_id(
        _ATTRIBUTION_PREFIX, "literature-attribution", body)
    if document["attribution_id"] != expected_id:
        raise ValueError("literature attribution ID is stale")
    return document


def canonical_attribution_bytes(document, context, candidate, *, root):
    validate_attribution(document, context, candidate, root=root)
    return CI.canonical_bytes(document) + b"\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="validate or render untrusted literature proposal context")
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate")
    validate.add_argument("context")
    render = subparsers.add_parser("render")
    render.add_argument("context")
    args = parser.parse_args(argv)
    context, _raw = load_context(args.context)
    if args.command == "render":
        print(render_prompt_context(context))
    else:
        print("literature proposal context: %s" % context["context_id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
