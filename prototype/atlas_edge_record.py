"""Proposal-only role-typed Stage-I edge claims over the MC-4 ledger.

An admitted edge is an ordinary MC-4 scientific claim.  Its exact subject is
an edge key (profile, key endpoints, equivalence scope, and semantic context),
and its exact value is the positive role-typed result.  Therefore admission,
validity, availability, policy coverage, equal-proof retention, unequal-value
conflict blocking, and assembled-view rules are shared with every other Atlas
claim rather than reimplemented here.

This module supplies structural proposal validators and adapters.  The
profile-specific mathematical callbacks are not released authority.
"""

import copy
import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass

import atlas_claim_record as CLAIMS
import atlas_edge_profile_registry as PROFILES
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
import kb_identity_v2 as K2


EDGE_KEY_BODY_SCHEMA = "scientific-edge-key-body@v1"
EDGE_ENDPOINT_SCHEMA = "scientific-edge-endpoint@v1"
EDGE_SEMANTIC_CONTEXT_SCHEMA = "scientific-edge-semantic-context@v1"
EDGE_RESULT_SCHEMA = "role-typed-positive-edge-result@v1"
EDGE_INVARIANT_CONTEXT_SCHEMA = "edge-invariant-comparison-context@v1"
EDGE_INVARIANT_RESULT_SCHEMA = "scientific-edge-invariant-agreement@v1"
EDGE_WITNESS_BODY_SCHEMA = "scientific-edge-witness-body@v1"
EDGE_ENDPOINT_VERDICT_SCHEMA = "scientific-edge-endpoint-verdict@v1"
EDGE_DEPENDENCY_VERDICT_SCHEMA = "scientific-edge-dependency-verdict@v1"
EDGE_WITNESS_VERDICT_SCHEMA = "scientific-edge-witness-verdict@v1"
EDGE_CLAIM_CONTEXT_SCHEMA = "scientific-edge-claim-context@v1"
EDGE_RECORD_PROJECTION_SCHEMA = "scientific-edge-record-projection@v1"

EDGE_SUBJECT_KIND = "scientific_edge_key"
EDGE_PROPOSITION_SECTION = "edge_propositions"
EDGE_PROPOSITION_ID = "registered_positive_scientific_edge"
EDGE_ARTIFACT_PROFILE = "scientific_edge_witness"

_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")

_REGISTRY, _REGISTRY_RAW = PROFILES.load_registry(
    expected_semantic_sha256=PROFILES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_IDENTITIES, _IDENTITIES_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_EDGE_KEY_IDENTITY_PROFILE = {
    "object_kind": "scientific_edge_key",
    "identity_profile": "scientific-edge-key-body@v1",
    "equivalence_ruleset":
        "exact-edge-profile-key-endpoints-and-context-equality@v1",
}
_EDGE_WITNESS_IDENTITY_PROFILE = {
    "object_kind": "atlas_edge_witness_artifact",
    "identity_profile": "scientific-edge-witness-body@v1",
    "equivalence_ruleset": "exact-edge-witness-body-equality@v1",
}
_EDGE_PROFILES = {
    row["id"]: row for row in _REGISTRY["edge_profiles"]}
_ENDPOINT_PROFILES = {
    row["id"]: row for row in _REGISTRY["endpoint_profiles"]}
_IDENTITY_PROFILE_ENTRIES = {
    CI.canonical_json(profile): IDENTITY.resolve_profile(
        _IDENTITIES, **profile,
        expected_registry_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    for profile in (
        [_EDGE_KEY_IDENTITY_PROFILE, _EDGE_WITNESS_IDENTITY_PROFILE] +
        [row["identity_profile"] for row in _REGISTRY["endpoint_profiles"]])
}


@dataclass(frozen=True)
class EdgeValidationContext:
    endpoint_resolver: object
    endpoint_validators: object
    dependency_resolver: object
    dependency_validators: object
    witness_validators: object


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    if not CI.compare_identity_for_write(left, right):
        raise ValueError("%s differs from the exact bound identity" % label)


def _registry_binding():
    return {
        "schema": _REGISTRY["schema"],
        "registry_version": _REGISTRY["registry_version"],
        "semantic_sha256": PROFILES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    }


def _edge_profile(profile_id):
    try:
        return _copy_exact(_EDGE_PROFILES[profile_id])
    except (KeyError, TypeError):
        raise ValueError("edge profile does not resolve exactly once")


def _endpoint_profile(profile_id):
    try:
        return _copy_exact(_ENDPOINT_PROFILES[profile_id])
    except (KeyError, TypeError):
        raise ValueError("edge endpoint profile does not resolve exactly once")


def _mint(profile, payload):
    try:
        entry = _IDENTITY_PROFILE_ENTRIES[CI.canonical_json(profile)]
    except KeyError:
        raise ValueError("identity profile is not in the bound edge projection")
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_registered(profile, identity):
    try:
        entry = _IDENTITY_PROFILE_ENTRIES[CI.canonical_json(profile)]
    except KeyError:
        raise ValueError("identity profile is not in the bound edge projection")
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("edge identity differs from its registered profile")
    return identity


def edge_endpoint(role, endpoint_profile, identity):
    if (
            not isinstance(role, str) or not _PROFILE.fullmatch(role) or
            not isinstance(endpoint_profile, str) or
            not _PROFILE.fullmatch(endpoint_profile)):
        raise ValueError("invalid edge endpoint role or profile")
    CI.validate_identity(identity)
    return {
        "schema": EDGE_ENDPOINT_SCHEMA,
        "role": role,
        "endpoint_profile": endpoint_profile,
        "subject_kind": _endpoint_profile(endpoint_profile)["subject_kind"],
        "identity": _reference(identity),
    }


def _resolve_endpoint(endpoint, context):
    if (
            not isinstance(endpoint, dict) or
            set(endpoint) != {
                "schema", "role", "endpoint_profile", "subject_kind",
                "identity"} or
            endpoint.get("schema") != EDGE_ENDPOINT_SCHEMA or
            not isinstance(endpoint.get("role"), str) or
            not _PROFILE.fullmatch(endpoint["role"]) or
            not isinstance(endpoint.get("endpoint_profile"), str)):
        raise ValueError("invalid role-typed edge endpoint")
    profile = _endpoint_profile(endpoint["endpoint_profile"])
    if endpoint["subject_kind"] != profile["subject_kind"]:
        raise ValueError("edge endpoint subject kind differs from its profile")
    K2.validate_identity_reference(
        endpoint["identity"], resolver=context.endpoint_resolver)
    identity = endpoint["identity"]["canonical_identity"]
    _validate_registered(profile["identity_profile"], identity)
    validator = (
        context.endpoint_validators.get(endpoint["endpoint_profile"])
        if isinstance(context.endpoint_validators, Mapping) else None)
    if not callable(validator):
        raise ValueError("edge endpoint profile has no proposal validator")
    verdict = validator(
        _copy_exact(identity),
        endpoint_profile=endpoint["endpoint_profile"],
        subject_kind=endpoint["subject_kind"])
    expected = {
        "schema": EDGE_ENDPOINT_VERDICT_SCHEMA,
        "endpoint_profile": endpoint["endpoint_profile"],
        "subject_kind": endpoint["subject_kind"],
        "outcome": "VALID",
        "validated_identity": identity,
    }
    if verdict != expected:
        raise ValueError("endpoint validator did not establish the exact endpoint")
    return identity


def _canonical_endpoints(values, roles, context, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an endpoint array" % label)
    role_index = {row["role"]: row for row in roles}
    if len(role_index) != len(roles):
        raise ValueError("edge profile repeats an endpoint role")
    supplied = {role: [] for role in role_index}
    for value in values:
        copied = _copy_exact(value)
        if copied.get("role") not in supplied:
            raise ValueError("%s uses an unregistered endpoint role" % label)
        role = role_index[copied["role"]]
        if copied.get("endpoint_profile") not in role["endpoint_profiles"]:
            raise ValueError("%s uses a forbidden endpoint profile" % label)
        _resolve_endpoint(copied, context)
        supplied[copied["role"]].append(copied)
    result = []
    for role in roles:
        rows = supplied[role["role"]]
        maximum = role["maximum"]
        if len(rows) < role["minimum"] or (
                maximum is not None and len(rows) > maximum):
            raise ValueError("%s violates endpoint-role cardinality" % label)
        rows.sort(key=CI.canonical_json)
        encoded = [CI.canonical_json(row) for row in rows]
        if role["distinct_endpoints"] and len(encoded) != len(set(encoded)):
            raise ValueError("%s repeats a distinct endpoint" % label)
        # canonical_multiset deliberately retains byte-identical repetitions:
        # they encode Deligne-factor multiplicity, not duplicate records.
        result.extend(rows)
    return result


def _canonical_object_set(values, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    result = [_copy_exact(value) for value in values]
    if any(not isinstance(value, dict) for value in result):
        raise ValueError("%s entries must be exact objects" % label)
    result.sort(key=CI.canonical_json)
    if len({CI.canonical_json(value) for value in result}) != len(result):
        raise ValueError("%s contains a duplicate" % label)
    return result


def invariant_comparison_context(
        invariant_profile, comparison_profile, comparison_parameters):
    if any(
            not isinstance(value, str) or not _PROFILE.fullmatch(value)
            for value in (invariant_profile, comparison_profile)):
        raise ValueError("invalid invariant comparison profile")
    CI.canonical_bytes(comparison_parameters)
    return {
        "schema": EDGE_INVARIANT_CONTEXT_SCHEMA,
        "invariant_profile": invariant_profile,
        "comparison_profile": comparison_profile,
        "comparison_parameters": _copy_exact(comparison_parameters),
    }


def _validate_invariant_context(profile, parameters):
    if profile["id"] != "external_record_invariant_agreement@v1":
        return
    if len(parameters) != 1:
        raise ValueError("invariant agreement requires one exact comparison context")
    row = parameters[0]
    if (
            not isinstance(row, dict) or
            set(row) != {
                "schema", "invariant_profile", "comparison_profile",
                "comparison_parameters"} or
            row.get("schema") != EDGE_INVARIANT_CONTEXT_SCHEMA or
            any(
                not isinstance(row.get(field), str) or
                not _PROFILE.fullmatch(row[field])
                for field in ("invariant_profile", "comparison_profile"))):
        raise ValueError("invalid invariant comparison semantic context")
    CI.canonical_bytes(row["comparison_parameters"])


def mint_edge_key(
        profile_id, key_endpoints, *, equivalence_profile,
        parameters=(), conventions=(), context):
    profile = _edge_profile(profile_id)
    if (
            not isinstance(equivalence_profile, str) or
            not _PROFILE.fullmatch(equivalence_profile)):
        raise ValueError("invalid edge equivalence profile")
    canonical_parameters = _canonical_object_set(parameters, "edge parameters")
    _validate_invariant_context(profile, canonical_parameters)
    body = {
        "schema": EDGE_KEY_BODY_SCHEMA,
        "edge_profile_registry": _registry_binding(),
        "edge_profile": profile,
        "key_endpoints": _canonical_endpoints(
            key_endpoints, profile["key_roles"], context,
            "edge-key endpoints"),
        "semantic_context": {
            "schema": EDGE_SEMANTIC_CONTEXT_SCHEMA,
            "equivalence_profile": equivalence_profile,
            "parameters": canonical_parameters,
            "conventions": _canonical_object_set(
                conventions, "edge conventions"),
        },
    }
    identity = _mint(_EDGE_KEY_IDENTITY_PROFILE, body)
    return validate_edge_key(identity, context)


def validate_edge_key(identity, context):
    _validate_registered(_EDGE_KEY_IDENTITY_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "edge_profile_registry", "edge_profile",
                "key_endpoints", "semantic_context"} or
            body.get("schema") != EDGE_KEY_BODY_SCHEMA or
            body.get("edge_profile_registry") != _registry_binding() or
            not isinstance(body.get("edge_profile"), dict) or
            body["edge_profile"] != _edge_profile(
                body["edge_profile"].get("id"))):
        raise ValueError("invalid scientific edge-key body")
    profile = body["edge_profile"]
    if body["key_endpoints"] != _canonical_endpoints(
            body["key_endpoints"], profile["key_roles"], context,
            "edge-key endpoints"):
        raise ValueError("edge-key endpoints are not canonical")
    semantic = body["semantic_context"]
    if (
            not isinstance(semantic, dict) or
            set(semantic) != {
                "schema", "equivalence_profile", "parameters",
                "conventions"} or
            semantic.get("schema") != EDGE_SEMANTIC_CONTEXT_SCHEMA or
            not isinstance(semantic.get("equivalence_profile"), str) or
            not _PROFILE.fullmatch(semantic["equivalence_profile"]) or
            semantic["parameters"] != _canonical_object_set(
                semantic["parameters"], "edge parameters") or
            semantic["conventions"] != _canonical_object_set(
                semantic["conventions"], "edge conventions")):
        raise ValueError("invalid edge semantic context")
    _validate_invariant_context(profile, semantic["parameters"])
    if (
            profile["equivalence_scope_policy"] ==
                "comparison_conventions_only_no_category_equivalence" and
            semantic["equivalence_profile"] !=
                "comparison-conventions-only-no-category-equivalence@v1"):
        raise ValueError("invariant agreement asserted category equivalence")
    CI.canonical_bytes(body)
    return identity


def invariant_agreement_result(
        invariant_profile, comparison_profile, left_value, right_value):
    if any(
            not isinstance(value, str) or not _PROFILE.fullmatch(value)
            for value in (invariant_profile, comparison_profile)):
        raise ValueError("invalid invariant agreement result profile")
    CI.canonical_bytes(left_value)
    CI.canonical_bytes(right_value)
    return {
        "schema": EDGE_INVARIANT_RESULT_SCHEMA,
        "invariant_profile": invariant_profile,
        "comparison_profile": comparison_profile,
        "left_value": _copy_exact(left_value),
        "right_value": _copy_exact(right_value),
        "outcome": "AGREES",
    }


def _validate_result_payload(profile, payload, key_body):
    payload_profile = profile["result_payload_profile"]
    if payload_profile == "empty_exact_object@v1":
        if payload != {}:
            raise ValueError("edge profile requires an empty result payload")
        return
    if payload_profile != "complete_exact_or_numerical_invariant_agreement@v1":
        raise ValueError("unknown edge result-payload profile")
    if (
            not isinstance(payload, dict) or
            set(payload) != {
                "schema", "invariant_profile", "comparison_profile",
                "left_value", "right_value", "outcome"} or
            payload.get("schema") != EDGE_INVARIANT_RESULT_SCHEMA or
            payload.get("outcome") != "AGREES"):
        raise ValueError("invalid exact invariant-agreement result")
    comparison = key_body["semantic_context"]["parameters"][0]
    if (
            payload["invariant_profile"] != comparison["invariant_profile"] or
            payload["comparison_profile"] != comparison["comparison_profile"]):
        raise ValueError("invariant result differs from its comparison context")
    CI.canonical_bytes(payload["left_value"])
    CI.canonical_bytes(payload["right_value"])


def edge_result(
        edge_key_identity, result_endpoints, *, assertion_payload, context):
    validate_edge_key(edge_key_identity, context)
    key_body = edge_key_identity["payload"]
    profile = key_body["edge_profile"]
    endpoints = _canonical_endpoints(
        result_endpoints, profile["result_roles"], context,
        "edge-result endpoints")
    payload = _copy_exact(assertion_payload)
    _validate_result_payload(profile, payload, key_body)
    if profile["equivalence_scope_policy"] == (
            "must_equal_single_result_endpoint_equivalence_ruleset"):
        if len(endpoints) != 1:
            raise ValueError("edge result has no unique equivalence endpoint")
        endpoint = _endpoint_profile(endpoints[0]["endpoint_profile"])
        if key_body["semantic_context"]["equivalence_profile"] != (
                endpoint["identity_profile"]["equivalence_ruleset"]):
            raise ValueError("edge equivalence scope differs from its output")
    result = {
        "schema": EDGE_RESULT_SCHEMA,
        "positive": True,
        "result_payload_profile": profile["result_payload_profile"],
        "result_endpoints": endpoints,
        "assertion_payload": payload,
    }
    CI.canonical_bytes(result)
    return result


def validate_edge_result(result, edge_key_identity, context):
    if (
            not isinstance(result, dict) or
            set(result) != {
                "schema", "positive", "result_payload_profile",
                "result_endpoints", "assertion_payload"} or
            result.get("schema") != EDGE_RESULT_SCHEMA or
            result.get("positive") is not True):
        raise ValueError("invalid positive edge result")
    expected = edge_result(
        edge_key_identity, result["result_endpoints"],
        assertion_payload=result["assertion_payload"], context=context)
    if result != expected:
        raise ValueError("edge result differs from exact profile semantics")
    return result


def _resolve_dependency(reference, role, context):
    K2.validate_identity_reference(
        reference, resolver=context.dependency_resolver)
    identity = reference["canonical_identity"]
    validator = (
        context.dependency_validators.get(identity["domain"])
        if isinstance(context.dependency_validators, Mapping) else None)
    if not callable(validator):
        raise ValueError("edge dependency has no proposal validator")
    verdict = validator(_copy_exact(identity), role=role)
    expected = {
        "schema": EDGE_DEPENDENCY_VERDICT_SCHEMA,
        "role": role,
        "outcome": "VALID",
        "validated_identity": identity,
    }
    if verdict != expected:
        raise ValueError("edge dependency validator changed the exact identity")
    return identity


def _canonical_dependency_references(identities, role, context):
    if not isinstance(identities, (list, tuple)):
        raise ValueError("edge supporting artifacts must be an array")
    result = [_reference(identity) for identity in identities]
    result.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in result}) != len(result):
        raise ValueError("edge supporting artifacts contain a duplicate")
    for reference in result:
        _resolve_dependency(reference, role, context)
    return result


def mint_edge_witness(
        edge_key_identity, result, *, method_identity,
        supporting_artifacts, validation_controls, context):
    validate_edge_key(edge_key_identity, context)
    validate_edge_result(result, edge_key_identity, context)
    method = _reference(method_identity)
    _resolve_dependency(method, "edge_method", context)
    supporting = _canonical_dependency_references(
        supporting_artifacts, "edge_supporting_artifact", context)
    if not supporting:
        raise ValueError("positive edge witness has no supporting artifact")
    if not isinstance(validation_controls, dict) or not validation_controls:
        raise ValueError("edge witness requires explicit validation controls")
    CI.canonical_bytes(validation_controls)
    body = {
        "schema": EDGE_WITNESS_BODY_SCHEMA,
        "edge_key": _reference(edge_key_identity),
        "edge_result": _copy_exact(result),
        "method": method,
        "supporting_artifacts": supporting,
        "validation_controls": _copy_exact(validation_controls),
    }
    identity = _mint(_EDGE_WITNESS_IDENTITY_PROFILE, body)
    return validate_edge_witness(identity, context)


def validate_edge_witness(identity, context):
    _validate_registered(_EDGE_WITNESS_IDENTITY_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "edge_key", "edge_result", "method",
                "supporting_artifacts", "validation_controls"} or
            body.get("schema") != EDGE_WITNESS_BODY_SCHEMA or
            not isinstance(body.get("validation_controls"), dict) or
            not body["validation_controls"]):
        raise ValueError("invalid scientific edge-witness body")
    K2.validate_identity_reference(body["edge_key"])
    edge_key = body["edge_key"]["canonical_identity"]
    validate_edge_key(edge_key, context)
    validate_edge_result(body["edge_result"], edge_key, context)
    _resolve_dependency(body["method"], "edge_method", context)
    references = body["supporting_artifacts"]
    if not isinstance(references, list) or not references:
        raise ValueError("edge witness has no supporting artifact")
    if references != sorted(references, key=CI.canonical_json) or len({
            CI.canonical_json(row) for row in references}) != len(references):
        raise ValueError("edge supporting artifacts are not a canonical set")
    for reference in references:
        _resolve_dependency(reference, "edge_supporting_artifact", context)
    CI.canonical_bytes(body["validation_controls"])
    profile = edge_key["payload"]["edge_profile"]
    validator = (
        context.witness_validators.get(profile["id"])
        if isinstance(context.witness_validators, Mapping) else None)
    if not callable(validator):
        raise ValueError("edge profile has no supplied witness validator")
    verdict = validator(
        _copy_exact(identity), edge_profile=_copy_exact(profile),
        evidence_policy=profile["evidence_policy"])
    expected = {
        "schema": EDGE_WITNESS_VERDICT_SCHEMA,
        "edge_profile": profile["id"],
        "evidence_policy": profile["evidence_policy"],
        "outcome": "VALID",
        "validated_witness_identity": identity,
        "validated_edge_key": body["edge_key"],
        "validated_edge_result": body["edge_result"],
        "validated_method": body["method"],
        "validated_supporting_artifacts": body["supporting_artifacts"],
        "validation_controls": body["validation_controls"],
    }
    if verdict != expected:
        raise ValueError("edge witness callback did not establish its full closure")
    CI.canonical_bytes(body)
    return identity


def claim_context_hypotheses(edge_key_identity, context):
    validate_edge_key(edge_key_identity, context)
    body = edge_key_identity["payload"]
    return [{
        "schema": EDGE_CLAIM_CONTEXT_SCHEMA,
        "edge_profile_registry": _registry_binding(),
        "edge_profile_id": body["edge_profile"]["id"],
        "parameters": _copy_exact(body["semantic_context"]["parameters"]),
    }]


def mint_edge_claim_key(edge_key_identity, *, claim_context, edge_context):
    validate_edge_key(edge_key_identity, edge_context)
    semantic = edge_key_identity["payload"]["semantic_context"]
    return CLAIMS.mint_claim_key(
        edge_key_identity, EDGE_SUBJECT_KIND,
        EDGE_PROPOSITION_SECTION, EDGE_PROPOSITION_ID,
        equivalence_profile=semantic["equivalence_profile"],
        hypotheses=claim_context_hypotheses(edge_key_identity, edge_context),
        conventions=semantic["conventions"], context=claim_context)


def claim_subject_validator(edge_context):
    def validate(identity, *, subject_kind):
        if subject_kind != EDGE_SUBJECT_KIND:
            raise ValueError("edge subject adapter received another subject kind")
        validate_edge_key(identity, edge_context)
        return {
            "schema": CLAIMS.SUBJECT_VERDICT_SCHEMA,
            "subject_kind": EDGE_SUBJECT_KIND,
            "outcome": "VALID",
            "validated_identity": identity,
        }
    return validate


def claim_primary_artifact_validator(edge_context):
    def validate(identity, *, artifact_profile, artifact_binding):
        if (
                artifact_profile != EDGE_ARTIFACT_PROFILE or
                artifact_binding["id"] != EDGE_ARTIFACT_PROFILE or
                artifact_binding["subject_kind"] != EDGE_SUBJECT_KIND):
            raise ValueError("edge artifact adapter received another profile")
        validate_edge_witness(identity, edge_context)
        edge_key = identity["payload"]["edge_key"]
        return {
            "schema": CLAIMS.PRIMARY_ARTIFACT_VERDICT_SCHEMA,
            "artifact_profile": EDGE_ARTIFACT_PROFILE,
            "artifact_subject_kind": EDGE_SUBJECT_KIND,
            "artifact_subject": edge_key,
            "outcome": "VALID",
            "validated_identity": identity,
        }
    return validate


def claim_proposition_validator(edge_context):
    def validate(assertion):
        key = assertion["claim_key"]["canonical_identity"]
        key_body = key["payload"]
        if (
                key_body["subject_kind"] != EDGE_SUBJECT_KIND or
                key_body["proposition"]["section"] !=
                    EDGE_PROPOSITION_SECTION or
                key_body["proposition"]["entry"]["id"] !=
                    EDGE_PROPOSITION_ID):
            raise ValueError("edge proposition adapter received another claim")
        edge_key = key_body["subject"]["canonical_identity"]
        validate_edge_key(edge_key, edge_context)
        result = assertion["value"]
        if (
                result["value_profile"] != EDGE_RESULT_SCHEMA or
                not isinstance(result["exact_value"], dict) or
                result["exact_value"].get("positive") is not True):
            raise ValueError("edge claim is not a positive exact edge result")
        validate_edge_result(result["exact_value"], edge_key, edge_context)
        semantic = edge_key["payload"]["semantic_context"]
        if key_body["semantic_context"] != {
                "schema": CLAIMS.SEMANTIC_CONTEXT_SCHEMA,
                "hypotheses": claim_context_hypotheses(
                    edge_key, edge_context),
                "quantifier": {"schema": CLAIMS.QUANTIFIER_SCHEMA},
                "conventions": semantic["conventions"],
                "equivalence_scope": {
                    "schema": CLAIMS.EQUIVALENCE_SCOPE_SCHEMA,
                    "subject_identity_domain": edge_key["domain"],
                    "equivalence_profile": semantic["equivalence_profile"],
                },
            }:
            raise ValueError("claim context differs from its exact edge key")
        witnesses = []
        for reference in assertion["primary_artifacts"]:
            identity = reference["canonical_identity"]
            try:
                _validate_registered(_EDGE_WITNESS_IDENTITY_PROFILE, identity)
            except ValueError as exc:
                raise ValueError(
                    "edge claim contains a non-edge primary artifact") from exc
            validate_edge_witness(identity, edge_context)
            body = identity["payload"]
            _same_identity(
                body["edge_key"]["canonical_identity"], edge_key,
                "edge witness key")
            if body["edge_result"] != result["exact_value"]:
                raise ValueError("edge witness proves another exact result")
            if body["method"] != assertion["method"]:
                raise ValueError("edge witness and claim use different methods")
            witnesses.append(identity)
        if not witnesses:
            raise ValueError("positive edge claim has no exact witness")
        return {
            "schema": CLAIMS.PROPOSITION_VERDICT_SCHEMA,
            "section": EDGE_PROPOSITION_SECTION,
            "proposition_id": EDGE_PROPOSITION_ID,
            "outcome": "VALID",
            "validated_assertion": assertion,
        }
    return validate


def prepare_edge_claim_assertion(
        claim_key_identity, result, *, method_identity, edge_witnesses,
        claim_context, edge_context):
    edge_key = claim_key_identity["payload"]["subject"]["canonical_identity"]
    validate_edge_result(result, edge_key, edge_context)
    return CLAIMS.prepare_claim_assertion(
        claim_key_identity, result, method_identity=method_identity,
        required_profile_claims={}, primary_artifacts=edge_witnesses,
        context=claim_context)


def project_edge_claim(claim_document, *, claim_context, edge_context):
    CLAIMS.validate_claim_record(claim_document, claim_context)
    identity = claim_document["canonical_identity"]
    body = identity["payload"]
    assertion = body["assertion"]
    key = assertion["claim_key"]["canonical_identity"]
    if key["payload"]["proposition"]["section"] != EDGE_PROPOSITION_SECTION:
        raise ValueError("claim is not a typed scientific edge")
    edge_key = key["payload"]["subject"]["canonical_identity"]
    validate_edge_key(edge_key, edge_context)
    validate_edge_result(
        assertion["value"]["exact_value"], edge_key, edge_context)
    projection = {
        "schema": EDGE_RECORD_PROJECTION_SCHEMA,
        "edge_record_id": identity["id"],
        "edge_record_identity": _copy_exact(identity),
        "edge_profile": _copy_exact(edge_key["payload"]["edge_profile"]),
        "key_endpoints": _copy_exact(
            edge_key["payload"]["key_endpoints"]),
        "result": _copy_exact(assertion["value"]["exact_value"]),
        "semantic_context": _copy_exact(
            edge_key["payload"]["semantic_context"]),
        "assurance_bundle": _copy_exact(body["assurance_bundle"]),
        "augments": _copy_exact(body["augments"]),
        "supersedes": _copy_exact(body["supersedes"]),
        "projection_authority":
            "validated_view_of_exact_claim_record_no_new_identity",
        "product_authority": False,
    }
    CI.canonical_bytes(projection)
    return projection


def external_source_record_identity(source_id, captured_record_identity):
    if (
            not isinstance(source_id, str) or not _PROFILE.fullmatch(source_id)):
        raise ValueError("invalid external source identifier")
    CI.validate_identity(captured_record_identity)
    payload = {
        "schema": "external-source-record-key@v1",
        "source_id": source_id,
        "captured_record": _reference(captured_record_identity),
        "source_local_only": True,
        "product_origin_authority": False,
    }
    return _mint(
        _endpoint_profile("external_source_record")["identity_profile"],
        payload)


def edge_evidence_bytes(assertion):
    """Return exact bytes suitable for a one-package MC-4 replay fixture."""
    target = CLAIMS.evidence_replay_target(assertion)
    return CI.canonical_bytes({
        "schema": "scientific-edge-claim-proof-package@v1",
        "target": target,
        "target_sha256": hashlib.sha256(CI.canonical_bytes(target)).hexdigest(),
    })
