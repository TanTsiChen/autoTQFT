"""Exact v1 claim-key and N-claim compatibility for compact successors.

This module deliberately implements only the stable semantic boundary reused
by receipt-backed claim-v2: the v1 N/F/R claim key and the v1 N claim over an
already validated subject-resolution record.  It does not import the legacy
claim implementation, its F/R support stack, or any admission path.  Focused
differential controls require byte-for-byte equality with
``atlas_successor_claim_v1`` before this compatibility implementation can be
used by the fixed successor source closure.
"""

import copy
import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_profile_registry as ATLAS
import canonical_identity as CI
import kb_identity_v2 as K2


CLAIM_DOCUMENT_SCHEMA = "scientific-successor-claim-record@v1-candidate"
CLAIM_BODY_SCHEMA = "scientific-successor-claim-record-body@v1"
KEY_BODY_SCHEMA = "scientific-successor-claim-key-body@v1"
ASSERTION_SCHEMA = "scientific-successor-claim-assertion@v1"
VALUE_SCHEMA = "scientific-successor-claim-exact-value@v1"
PROPOSITION_REFERENCE_SCHEMA = "atlas-proposition-entry-reference@v2"
SEMANTIC_CONTEXT_SCHEMA = "scientific-claim-semantic-context@v2"
QUANTIFIER_SCHEMA = "single-exact-subject-quantifier@v1"
EQUIVALENCE_SCOPE_SCHEMA = "scientific-claim-equivalence-scope@v2"
PRIMARY_ARTIFACT_SCHEMA = "scientific-successor-claim-primary-artifact@v1"
SCOPE_SCHEMA = "scientific-successor-claim-scope-boundary@v1"
CLAIM_CONTRACT = "successor-nfr-predicate-claims@candidate-v1"

SUBJECT_DOCUMENT_SCHEMA = "scientific-subject-resolution-record@v1-candidate"
SUBJECT_BODY_SCHEMA = "scientific-subject-resolution-record-body@v1"
SUBJECT_SUPPORT_PROFILE = (
    "based-ring-from-n-validity-and-canonical@candidate-v1")

# These are the released candidate-v12 identity-profile values selected by
# scientific-successor-claim-key-body@v1 and
# scientific-successor-claim-record-body@v1.  The focused differential test
# below the component boundary prevents this compatibility copy from drifting
# from the legacy registry-selected implementation.
KEY_DOMAIN = "autotqft.atlas.claim-key.successor@candidate-v2"
KEY_NAMESPACE = "CK"
CLAIM_DOMAIN = "autotqft.atlas.claim-record.successor@candidate-v3"
CLAIM_NAMESPACE = "CL"

_LEVEL = {
    "N": {
        "subject_kind": "based_ring",
        "section": "core_data",
        "proposition_id": "based_ring_identity",
        "equivalence_profile": "unit-duality-layout-lexmin@v1",
    },
    "F": {
        "subject_kind": "fusion_parent",
        "section": "categorical_profiles",
        "proposition_id": "fusion_category",
        "equivalence_profile": "equivalence@v1",
    },
    "R": {
        "subject_kind": "braided_parent",
        "section": "categorical_profiles",
        "proposition_id": "braided_fusion_category",
        "equivalence_profile": "equivalence@v1-joint-fr-gauge@2",
    },
}

_HERE = os.path.dirname(os.path.abspath(__file__))
_CLAIM_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_claim_v1_candidate.schema.json")
_SUPPORT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_support_records_v1_candidate.schema.json")


class ClaimCompatibilityRejected(ValueError):
    """The compact compatibility input differs from exact v1 semantics."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _same(left, right, label):
    try:
        CI.validate_identity(left)
        CI.validate_identity(right)
    except ValueError as exc:
        raise ClaimCompatibilityRejected(
            label + " is not an exact canonical identity") from exc
    if CI.canonical_bytes(left) != CI.canonical_bytes(right):
        raise ClaimCompatibilityRejected(label + " identity changed")


def _reference(identity):
    CI.validate_identity(identity)
    return {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ClaimCompatibilityRejected(
            label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    try:
        CI.validate_identity(identity)
    except ValueError as exc:
        raise ClaimCompatibilityRejected(
            label + " contains an invalid identity") from exc
    if reference["id"] != identity["id"]:
        raise ClaimCompatibilityRejected(label + " address changed")
    return identity


@lru_cache(maxsize=1)
def _claim_schema_validator():
    with open(_CLAIM_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@lru_cache(maxsize=1)
def _support_schema_validator():
    with open(_SUPPORT_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@lru_cache(maxsize=1)
def _atlas_rows():
    document, _raw = ATLAS.load_registry()
    ATLAS.validate_registry(document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    rows = {}
    for section in ("categorical_profiles", "core_data"):
        for row in document[section]:
            rows[(section, row["id"])] = _copy_exact(row)
    return _copy_exact(document), digest, rows


def _proposition_reference(level):
    profile = _LEVEL[level]
    registry, digest, rows = _atlas_rows()
    key = (profile["section"], profile["proposition_id"])
    if key not in rows:
        raise ClaimCompatibilityRejected(
            "v1 compatibility proposition is absent from Atlas")
    return {
        "schema": PROPOSITION_REFERENCE_SCHEMA,
        "atlas_profile_registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": digest,
        },
        "section": key[0],
        "entry": rows[key],
    }


def _semantic_context(level, subject):
    return {
        "schema": SEMANTIC_CONTEXT_SCHEMA,
        "hypotheses": [],
        "quantifier": {"schema": QUANTIFIER_SCHEMA},
        "conventions": [],
        "equivalence_scope": {
            "schema": EQUIVALENCE_SCOPE_SCHEMA,
            "subject_identity_domain": subject["domain"],
            "equivalence_profile": _LEVEL[level]["equivalence_profile"],
        },
    }


def claim_key(level, subject):
    """Mint the exact legacy v1 semantic claim key without legacy imports."""
    if level not in _LEVEL:
        raise ClaimCompatibilityRejected(
            "v1 compatibility claim level is unsupported")
    try:
        CI.validate_identity(subject)
    except ValueError as exc:
        raise ClaimCompatibilityRejected(
            "v1 compatibility subject is not exact") from exc
    payload = {
        "schema": KEY_BODY_SCHEMA,
        "claim_contract": CLAIM_CONTRACT,
        "subject_kind": _LEVEL[level]["subject_kind"],
        "subject": _reference(subject),
        "proposition": _proposition_reference(level),
        "semantic_context": _semantic_context(level, subject),
    }
    return CI.mint_identity(KEY_DOMAIN, KEY_NAMESPACE, payload)


def claim_key_identity(value):
    try:
        CI.validate_identity(
            value, expected_domain=KEY_DOMAIN,
            expected_namespace=KEY_NAMESPACE)
    except ValueError as exc:
        raise ClaimCompatibilityRejected(
            "v1 compatibility claim key has the wrong identity profile") \
            from exc
    return value


def _subject_projection(subject_record):
    try:
        _support_schema_validator().validate(subject_record)
    except jsonschema.ValidationError as exc:
        raise ClaimCompatibilityRejected(
            "N-claim compatibility subject support is not exact support-v1") \
            from exc
    if (
            subject_record.get("schema") != SUBJECT_DOCUMENT_SCHEMA or
            set(subject_record) != {
                "schema", "support_record_id", "canonical_identity"}):
        raise ClaimCompatibilityRejected(
            "N-claim compatibility subject support changed document profile")
    identity = subject_record["canonical_identity"]
    try:
        CI.validate_identity(
            identity,
            expected_domain=(
                "autotqft.atlas.support.subject-resolution@candidate-v1"),
            expected_namespace="SR")
    except ValueError as exc:
        raise ClaimCompatibilityRejected(
            "N-claim compatibility subject support identity changed") \
            from exc
    if subject_record["support_record_id"] != identity["id"]:
        raise ClaimCompatibilityRejected(
            "N-claim compatibility subject support address changed")
    body = identity["payload"]
    if (
            body["schema"] != SUBJECT_BODY_SCHEMA or
            body["support_profile"] != SUBJECT_SUPPORT_PROFILE or
            body["subject_kind"] != "based_ring" or
            body["outcome"] != "PROVED_RESOLVED" or
            body["equivalence_context_consumed"] is not False or
            body["complete_support_accounting"] is not True or
            body["released_authority"] is not False or
            body["product_authority"] is not False or
            body["support_dependencies"] != []):
        raise ClaimCompatibilityRejected(
            "N-claim compatibility support crossed its v1 boundary")
    runtime = reference_identity(
        body["runtime_contract"], "N support runtime")
    subject = reference_identity(body["subject"], "N support subject")
    if len(body["primary_artifacts"]) != 1:
        raise ClaimCompatibilityRejected(
            "N-claim compatibility support lacks one primary artifact")
    primary = body["primary_artifacts"][0]
    if (
            set(primary) != {"role", "artifact_profile", "artifact"} or
            primary["role"] != "subject_coordinates" or
            primary["artifact_profile"] != "n_coordinates"):
        raise ClaimCompatibilityRejected(
            "N-claim compatibility primary artifact changed role")
    artifact = reference_identity(primary["artifact"], "N support artifact")
    propositions = {}
    for row in body["propositions"]:
        if set(row) != {"role", "proposition"} or row["role"] in propositions:
            raise ClaimCompatibilityRejected(
                "N-claim compatibility propositions are noncanonical")
        propositions[row["role"]] = reference_identity(
            row["proposition"], "N support proposition")
    if set(propositions) != {
            "based_ring_canonical_identity", "n_based_ring_validity_v2"}:
        raise ClaimCompatibilityRejected(
            "N-claim compatibility proposition set changed")
    return {
        "record": identity,
        "runtime": runtime,
        "subject": subject,
        "artifact": artifact,
        "validity": propositions["n_based_ring_validity_v2"],
    }


def _scope_boundary():
    return {
        "schema": SCOPE_SCHEMA,
        "single_valid_presentation_orbit_only": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "category_census_completeness_computed": False,
    }


def build_n_claim(runtime_identity, subject_record):
    """Build the exact v1 N claim from an already validated support record."""
    try:
        CI.validate_identity(runtime_identity)
    except ValueError as exc:
        raise ClaimCompatibilityRejected(
            "N-claim compatibility runtime is not exact") from exc
    projection = _subject_projection(subject_record)
    _same(projection["runtime"], runtime_identity, "N claim runtime")
    key = claim_key("N", projection["subject"])
    assertion = {
        "schema": ASSERTION_SCHEMA,
        "claim_key": _reference(key),
        "value": {
            "schema": VALUE_SCHEMA,
            "value_profile": "canonical-based-ring-reference@v1",
            "exact_value": _reference(projection["subject"]),
        },
        "primary_artifacts": [{
            "schema": PRIMARY_ARTIFACT_SCHEMA,
            "role": "subject_coordinates",
            "artifact_profile": "n_coordinates",
            "artifact": _reference(projection["artifact"]),
        }],
        "validity_proposition": _reference(projection["validity"]),
        "subject_support": _reference(projection["record"]),
        "support_dependencies": [_reference(projection["record"])],
        "required_claims": [],
        "claim_scope": _scope_boundary(),
    }
    payload = {
        "schema": CLAIM_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _reference(runtime_identity),
        "claim_contract": CLAIM_CONTRACT,
        "claim_level": "N",
        "assertion": assertion,
        "augments": [],
        "supersedes": [],
        "complete_support_accounting": True,
        "released_authority": False,
        "product_authority": False,
    }
    identity = CI.mint_identity(CLAIM_DOMAIN, CLAIM_NAMESPACE, payload)
    document = {
        "schema": CLAIM_DOCUMENT_SCHEMA,
        "claim_id": identity["id"],
        "canonical_identity": identity,
    }
    try:
        _claim_schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ClaimCompatibilityRejected(
            "constructed N-claim compatibility document is invalid") from exc
    return document


def validate_n_claim(document, runtime_identity, subject_record):
    """Require exact byte equality with the deterministic compatible N claim."""
    expected = build_n_claim(runtime_identity, subject_record)
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        raise ClaimCompatibilityRejected(
            "N-parent claim differs from exact v1 N semantics")
    return document
