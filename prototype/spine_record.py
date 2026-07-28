"""Proposal-only normalized immutable edges and spine-record revisions.

This module implements the accepted ADR 0023 D5 record model without
activating it in the product database.  A mathematical spine keeps its SP
identity.  Origins, provenance, membership, scientific relations, and
theory--realization correspondences receive independent content-derived
identities.  An SR identity assembles exact references to those immutable
edges and to event-v3 evidence; later evidence creates another SR revision
that names the exact revisions it supersedes.

Every scientific endpoint is an embedded complete canonical identity and is
resolved byte-for-byte through a caller-supplied closed registry.  Artifact
digests are integrity checks only: each cited edge artifact must also pass a
registered replay validator whose result states the exact assertion it
establishes.  Validator registries default to empty and therefore fail closed.

The proposal registry is content-bound but not released.  Nothing here writes
``kb/`` or grants product authority.
"""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

import canonical_identity as CI
import identity_domain_registry as IDR
import kb_identity_v2 as K2
import spine_origin as ORIGIN


ORIGIN_EDGE_SCHEMA = "spine-origin-edge@v1"
ORIGIN_EDGE_BODY_SCHEMA = "spine-origin-edge-body@v1"
PROVENANCE_EDGE_SCHEMA = "spine-provenance-edge@v1"
PROVENANCE_EDGE_BODY_SCHEMA = "spine-provenance-edge-body@v1"
MEMBERSHIP_EDGE_SCHEMA = "spine-membership-edge@v1"
MEMBERSHIP_EDGE_BODY_SCHEMA = "spine-membership-edge-body@v1"
RELATION_EDGE_SCHEMA = "spine-relation-edge@v1"
RELATION_EDGE_BODY_SCHEMA = "spine-relation-edge-body@v1"
CORRESPONDENCE_EDGE_SCHEMA = "realization-correspondence-edge@v1"
CORRESPONDENCE_EDGE_BODY_SCHEMA = (
    "realization-correspondence-edge-body@v1")
RECORD_SCHEMA = "spine-record@v1"
RECORD_BODY_SCHEMA = "spine-record-body@v1"

EVIDENCE_REFERENCE_SCHEMA = "normalized-edge-evidence-reference@v1"
EVIDENCE_REPLAY_SCHEMA = "normalized-edge-evidence-replay@v1"
EDGE_ASSERTION_SCHEMA = "normalized-edge-assertion@v1"
PROFILE_VERDICT_SCHEMA = "normalized-edge-profile-verdict@v1"
EXCLUSIVE_CLAIM_SCHEMA = "exclusive-scientific-claim@v1"
EXTERNAL_IDENTITY_VERDICT_SCHEMA = "external-identity-profile-verdict@v1"

IDENTITY_DOMAIN_REGISTRY_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")
_IDENTITY_DOMAIN_REGISTRY = IDR.load_registry(
    IDR.proposal_registry_path(),
    expected_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256,
    require_released=False)

_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")


class ScientificRecordConflict(ValueError):
    """Two independently valid immutable claims cannot coexist."""


def _profile(object_kind, identity_profile, equivalence_ruleset):
    return MappingProxyType({
        "object_kind": object_kind,
        "identity_profile": identity_profile,
        "equivalence_ruleset": equivalence_ruleset,
    })


_ORIGIN_PROFILE = _profile(
    "spine_origin_edge",
    ORIGIN_EDGE_BODY_SCHEMA,
    "validated-origin-edge@v1")
_PROVENANCE_PROFILE = _profile(
    "spine_provenance_edge",
    PROVENANCE_EDGE_BODY_SCHEMA,
    "exact-evidence-bound-edge@v1")
_MEMBERSHIP_PROFILE = _profile(
    "spine_membership_edge",
    MEMBERSHIP_EDGE_BODY_SCHEMA,
    "exact-evidence-bound-edge@v1")
_RELATION_PROFILE = _profile(
    "spine_relation_edge",
    RELATION_EDGE_BODY_SCHEMA,
    "exact-evidence-bound-edge@v1")
_CORRESPONDENCE_PROFILE = _profile(
    "realization_correspondence_edge",
    CORRESPONDENCE_EDGE_BODY_SCHEMA,
    "exact-evidence-bound-edge@v1")
_RECORD_PROFILE = _profile(
    "spine_record_revision",
    RECORD_BODY_SCHEMA,
    "normalized-immutable-edge-assembly@v1")
_EVENT_V3_PROFILE = _profile(
    "evidence_validity_event",
    K2.EVENT_V3_BODY_SCHEMA,
    "exact-event-body-equality@v3")

_KINDS = MappingProxyType({
    "origin": MappingProxyType({
        "document_schema": ORIGIN_EDGE_SCHEMA,
        "body_schema": ORIGIN_EDGE_BODY_SCHEMA,
        "id_field": "edge_id",
        "profile": _ORIGIN_PROFILE,
    }),
    "provenance": MappingProxyType({
        "document_schema": PROVENANCE_EDGE_SCHEMA,
        "body_schema": PROVENANCE_EDGE_BODY_SCHEMA,
        "id_field": "edge_id",
        "profile": _PROVENANCE_PROFILE,
    }),
    "membership": MappingProxyType({
        "document_schema": MEMBERSHIP_EDGE_SCHEMA,
        "body_schema": MEMBERSHIP_EDGE_BODY_SCHEMA,
        "id_field": "edge_id",
        "profile": _MEMBERSHIP_PROFILE,
    }),
    "relation": MappingProxyType({
        "document_schema": RELATION_EDGE_SCHEMA,
        "body_schema": RELATION_EDGE_BODY_SCHEMA,
        "id_field": "edge_id",
        "profile": _RELATION_PROFILE,
    }),
    "correspondence": MappingProxyType({
        "document_schema": CORRESPONDENCE_EDGE_SCHEMA,
        "body_schema": CORRESPONDENCE_EDGE_BODY_SCHEMA,
        "id_field": "edge_id",
        "profile": _CORRESPONDENCE_PROFILE,
    }),
    "record": MappingProxyType({
        "document_schema": RECORD_SCHEMA,
        "body_schema": RECORD_BODY_SCHEMA,
        "id_field": "record_id",
        "profile": _RECORD_PROFILE,
    }),
})

_RECORD_EDGE_FIELDS = MappingProxyType({
    "origin_edges": "origin",
    "provenance_edges": "provenance",
    "membership_edges": "membership",
    "relation_edges": "relation",
    "realization_correspondence_edges": "correspondence",
})


@dataclass(frozen=True)
class ValidationContext:
    """Runtime-only authorities needed to validate normalized records.

    These values are deliberately not persisted.  A release writer will bind
    their concrete registries and roots in a released manifest.  The defaults
    authorize nothing.
    """

    spine_resolver: object = None
    edge_resolvers: object = None
    evidence_artifact_loader: object = None
    evidence_validators: object = None
    provenance_validators: object = None
    membership_validators: object = None
    relation_validators: object = None
    correspondence_validators: object = None
    member_resolver: object = None
    member_identity_validators: object = None
    realization_resolver: object = None
    realization_identity_validators: object = None
    event_resolver: object = None
    event_evidence_artifact_loader: object = None
    event_evidence_validators: object = None
    origin_artifact_loader: object = None
    l0_replay_validator: object = None
    released_l0_window: object = None
    symmetry_origin_validators: object = None


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _canonical_identity_reference(identity):
    return K2.canonical_identity_reference(identity)


def _require_profile_name(value, field):
    if not isinstance(value, str) or not _PROFILE_NAME.fullmatch(value):
        raise ValueError("%s is not a registered-profile name" % field)
    return value


def _registered_entry(profile):
    return IDR.resolve_profile(
        _IDENTITY_DOMAIN_REGISTRY,
        expected_registry_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256,
        **profile)


def _mint_registered(profile, payload):
    return IDR.mint_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        profile,
        payload,
        expected_registry_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256)


def _validate_registered(profile, identity):
    return IDR.validate_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        profile,
        identity,
        expected_registry_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256)


def _document(kind, identity):
    spec = _KINDS[kind]
    return {
        "schema": spec["document_schema"],
        spec["id_field"]: identity["id"],
        "canonical_identity": identity,
    }


def _validate_document_envelope(document, kind):
    spec = _KINDS[kind]
    required = {
        "schema", spec["id_field"], "canonical_identity",
    }
    if (
            not isinstance(document, dict) or
            set(document) != required or
            document.get("schema") != spec["document_schema"] or
            not isinstance(document.get(spec["id_field"]), str)):
        raise ValueError("invalid %s document shape" % kind)
    identity = document["canonical_identity"]
    _validate_registered(spec["profile"], identity)
    if document[spec["id_field"]] != identity["id"]:
        raise ValueError(
            "%s address does not bind its canonical identity" % kind)
    return identity


def _identity_from_value(value, kind):
    if (
            isinstance(value, dict) and
            value.get("schema") == _KINDS[kind]["document_schema"]):
        return _validate_document_envelope(value, kind)
    _validate_registered(_KINDS[kind]["profile"], value)
    return value


def _resolve_identity_reference(
        reference, resolver, *, expected_profile=None,
        expected_namespace=None, label="identity"):
    if resolver is None:
        raise ValueError(
            "%s reference requires a closed resolver" % label)
    K2.validate_identity_reference(
        reference,
        resolver=resolver,
        expected_namespace=expected_namespace)
    identity = reference["canonical_identity"]
    if expected_profile is not None:
        _validate_registered(expected_profile, identity)
    return identity


def _validate_spine_reference(reference, context, label="spine"):
    identity = _resolve_identity_reference(
        reference,
        context.spine_resolver,
        expected_namespace="SP",
        label=label)
    K2.validate_spine_identity(identity)
    return identity


def _validate_external_reference(
        reference, *, resolver, validators, role):
    identity = _resolve_identity_reference(
        reference, resolver, label=role)
    domain = identity["domain"]
    validator = (
        validators.get(domain)
        if isinstance(validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError(
            "%s identity domain has no released validator" % role)
    result = validator(_copy_exact(identity), role=role)
    expected = {
        "schema": EXTERNAL_IDENTITY_VERDICT_SCHEMA,
        "role": role,
        "outcome": "VALID",
        "validated_identity": identity,
    }
    if result != expected:
        raise ValueError(
            "%s identity validator did not establish the exact identity"
            % role)
    return identity


def canonical_evidence_reference(path, sha256, profile, outcome):
    reference = {
        "schema": EVIDENCE_REFERENCE_SCHEMA,
        "path": path,
        "sha256": sha256,
        "profile": profile,
        "outcome": outcome,
    }
    _validate_evidence_reference(reference)
    return reference


def _validate_evidence_reference(reference):
    if (
            not isinstance(reference, dict) or
            set(reference) != {
                "schema", "path", "sha256", "profile", "outcome"} or
            reference.get("schema") != EVIDENCE_REFERENCE_SCHEMA or
            not isinstance(reference.get("path"), str) or
            not _SAFE_PATH.fullmatch(reference["path"]) or
            not isinstance(reference.get("sha256"), str) or
            not _SHA256.fullmatch(reference["sha256"]) or
            not isinstance(reference.get("profile"), str) or
            not _PROFILE_NAME.fullmatch(reference["profile"]) or
            not isinstance(reference.get("outcome"), str) or
            not reference["outcome"]):
        raise ValueError(
            "normalized-edge evidence reference is invalid")
    CI.canonical_bytes(reference)
    return reference


def _canonical_evidence_set(evidence):
    if not isinstance(evidence, (list, tuple)) or not evidence:
        raise ValueError(
            "evidence-bound edge requires nonempty exact evidence")
    canonical = []
    for reference in evidence:
        _validate_evidence_reference(reference)
        canonical.append(_copy_exact(reference))
    canonical.sort(key=CI.canonical_json)
    if len({CI.canonical_json(item) for item in canonical}) != len(canonical):
        raise ValueError("normalized-edge evidence is duplicated")
    return canonical


def _validate_canonical_evidence_set(evidence):
    canonical = _canonical_evidence_set(evidence)
    if canonical != evidence:
        raise ValueError(
            "normalized-edge evidence is not canonically ordered")
    return evidence


def _edge_assertion(kind, body):
    claim = {
        key: _copy_exact(value)
        for key, value in body.items()
        if key != "evidence"
    }
    return {
        "schema": EDGE_ASSERTION_SCHEMA,
        "edge_kind": kind,
        "claim": claim,
    }


def _load_evidence(reference, assertion, context):
    loader = context.evidence_artifact_loader
    validators = context.evidence_validators
    if not callable(loader):
        raise ValueError(
            "normalized edge requires an evidence artifact loader")
    validator = (
        validators.get(reference["profile"])
        if isinstance(validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError(
            "normalized-edge evidence profile has no released validator")
    try:
        raw = loader(reference["path"])
    except (KeyError, OSError) as exc:
        raise ValueError(
            "normalized-edge evidence artifact is absent") from exc
    if not isinstance(raw, bytes):
        raise ValueError(
            "normalized-edge artifact loader must return exact bytes")
    if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError(
            "normalized-edge evidence artifact bytes changed")
    replay = validator(raw)
    expected = {
        "schema": EVIDENCE_REPLAY_SCHEMA,
        "profile": reference["profile"],
        "outcome": reference["outcome"],
        "assertion": assertion,
    }
    if replay != expected:
        raise ValueError(
            "evidence replay does not establish the exact edge assertion")


def _validate_evidence_body(kind, body, context):
    _validate_canonical_evidence_set(body["evidence"])
    assertion = _edge_assertion(kind, body)
    for reference in body["evidence"]:
        _load_evidence(reference, assertion, context)
    return assertion


def _validate_exclusive_claim(claim):
    if claim is None:
        return None
    if (
            not isinstance(claim, dict) or
            set(claim) != {"schema", "key", "value"} or
            claim.get("schema") != EXCLUSIVE_CLAIM_SCHEMA):
        raise ValueError(
            "edge validator returned an invalid exclusivity claim")
    CI.canonical_bytes(claim["key"])
    CI.canonical_bytes(claim["value"])
    return claim


def _profile_verdict(
        kind, profile, body, validators, *,
        required_exclusive_claim=None):
    validator = (
        validators.get(profile)
        if isinstance(validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError(
            "%s edge profile has no released validator" % kind)
    verdict = validator(_copy_exact(body))
    if (
            not isinstance(verdict, dict) or
            set(verdict) != {
                "schema", "edge_kind", "profile", "outcome",
                "validated_body", "exclusive_claim"} or
            verdict.get("schema") != PROFILE_VERDICT_SCHEMA or
            verdict.get("edge_kind") != kind or
            verdict.get("profile") != profile or
            verdict.get("outcome") != "VALID" or
            verdict.get("validated_body") != body):
        raise ValueError(
            "%s profile validator did not establish the exact edge" % kind)
    exclusive = _validate_exclusive_claim(
        verdict["exclusive_claim"])
    if (
            required_exclusive_claim is not None and
            exclusive != required_exclusive_claim):
        raise ValueError(
            "%s profile validator changed mandatory exclusivity semantics"
            % kind)
    return exclusive


def _mandatory_membership_claim(body, spine_identity):
    return {
        "schema": EXCLUSIVE_CLAIM_SCHEMA,
        "key": {
            "schema": "spine-membership-exclusivity-key@v1",
            "membership_profile": body["membership_profile"],
            "member_record": body["member_record"],
            "spine_identity_domain": spine_identity["domain"],
            "spine_level": spine_identity["payload"]["level"],
        },
        "value": body["spine_object"],
    }


def _mandatory_correspondence_claim(body, spine_identity):
    return {
        "schema": EXCLUSIVE_CLAIM_SCHEMA,
        "key": {
            "schema": "realization-correspondence-exclusivity-key@v1",
            "correspondence_profile": body["correspondence_profile"],
            "realization_record": body["realization_record"],
            "spine_identity_domain": spine_identity["domain"],
            "spine_level": spine_identity["payload"]["level"],
        },
        "value": body["theory_spine"],
    }


def _validate_origin_identity(identity, context):
    _validate_registered(_ORIGIN_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {"schema", "spine_object", "origin"} or
            body.get("schema") != ORIGIN_EDGE_BODY_SCHEMA):
        raise ValueError("invalid origin-edge body")
    spine_identity = _validate_spine_reference(
        body["spine_object"], context, label="origin spine")
    ORIGIN.validate_spine_origin(
        body["origin"],
        spine_identity["payload"]["based_ring_identity"],
        artifact_loader=context.origin_artifact_loader,
        l0_replay_validator=context.l0_replay_validator,
        released_l0_window=context.released_l0_window,
        symmetry_validators=context.symmetry_origin_validators,
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)
    CI.canonical_bytes(body)
    return identity, None


def _validate_provenance_identity(identity, context):
    _validate_registered(_PROVENANCE_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "spine_object", "provenance_profile",
                "source_context", "evidence"} or
            body.get("schema") != PROVENANCE_EDGE_BODY_SCHEMA or
            not isinstance(body.get("source_context"), dict)):
        raise ValueError("invalid provenance-edge body")
    _require_profile_name(
        body["provenance_profile"], "provenance_profile")
    _validate_spine_reference(
        body["spine_object"], context, label="provenance spine")
    _validate_evidence_body("provenance", body, context)
    claim = _profile_verdict(
        "provenance",
        body["provenance_profile"],
        body,
        context.provenance_validators)
    CI.canonical_bytes(body)
    return identity, claim


def _validate_membership_identity(identity, context):
    _validate_registered(_MEMBERSHIP_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "member_record", "spine_object",
                "membership_profile", "source_context", "evidence"} or
            body.get("schema") != MEMBERSHIP_EDGE_BODY_SCHEMA or
            not isinstance(body.get("source_context"), dict)):
        raise ValueError("invalid membership-edge body")
    _require_profile_name(
        body["membership_profile"], "membership_profile")
    _validate_external_reference(
        body["member_record"],
        resolver=context.member_resolver,
        validators=context.member_identity_validators,
        role="membership member")
    spine_identity = _validate_spine_reference(
        body["spine_object"], context, label="membership spine")
    _validate_evidence_body("membership", body, context)
    required = _mandatory_membership_claim(body, spine_identity)
    claim = _profile_verdict(
        "membership",
        body["membership_profile"],
        body,
        context.membership_validators,
        required_exclusive_claim=required)
    CI.canonical_bytes(body)
    return identity, claim


def _validate_relation_identity(identity, context):
    _validate_registered(_RELATION_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "source_spine", "target_spine",
                "relation_profile", "relation_context", "evidence"} or
            body.get("schema") != RELATION_EDGE_BODY_SCHEMA or
            not isinstance(body.get("relation_context"), dict)):
        raise ValueError("invalid relation-edge body")
    _require_profile_name(
        body["relation_profile"], "relation_profile")
    _validate_spine_reference(
        body["source_spine"], context, label="relation source spine")
    _validate_spine_reference(
        body["target_spine"], context, label="relation target spine")
    _validate_evidence_body("relation", body, context)
    claim = _profile_verdict(
        "relation",
        body["relation_profile"],
        body,
        context.relation_validators)
    CI.canonical_bytes(body)
    return identity, claim


def _validate_correspondence_identity(identity, context):
    _validate_registered(_CORRESPONDENCE_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "theory_spine", "realization_record",
                "correspondence_profile", "correspondence_context",
                "evidence"} or
            body.get("schema") != CORRESPONDENCE_EDGE_BODY_SCHEMA or
            not isinstance(body.get("correspondence_context"), dict)):
        raise ValueError("invalid realization-correspondence body")
    _require_profile_name(
        body["correspondence_profile"], "correspondence_profile")
    spine_identity = _validate_spine_reference(
        body["theory_spine"], context, label="correspondence theory spine")
    _validate_external_reference(
        body["realization_record"],
        resolver=context.realization_resolver,
        validators=context.realization_identity_validators,
        role="realization record")
    _validate_evidence_body("correspondence", body, context)
    required = _mandatory_correspondence_claim(
        body, spine_identity)
    claim = _profile_verdict(
        "correspondence",
        body["correspondence_profile"],
        body,
        context.correspondence_validators,
        required_exclusive_claim=required)
    CI.canonical_bytes(body)
    return identity, claim


_EDGE_IDENTITY_VALIDATORS = MappingProxyType({
    "origin": _validate_origin_identity,
    "provenance": _validate_provenance_identity,
    "membership": _validate_membership_identity,
    "relation": _validate_relation_identity,
    "correspondence": _validate_correspondence_identity,
})


def _validate_edge_document(document, kind, context):
    identity = _validate_document_envelope(document, kind)
    _EDGE_IDENTITY_VALIDATORS[kind](identity, context)
    return document


def validate_origin_edge(document, context):
    return _validate_edge_document(document, "origin", context)


def validate_provenance_edge(document, context):
    return _validate_edge_document(document, "provenance", context)


def validate_membership_edge(document, context):
    return _validate_edge_document(document, "membership", context)


def validate_relation_edge(document, context):
    return _validate_edge_document(document, "relation", context)


def validate_correspondence_edge(document, context):
    return _validate_edge_document(document, "correspondence", context)


def mint_origin_edge(spine_identity, origin, context):
    K2.validate_spine_identity(spine_identity)
    identity = _mint_registered(_ORIGIN_PROFILE, {
        "schema": ORIGIN_EDGE_BODY_SCHEMA,
        "spine_object": _canonical_identity_reference(spine_identity),
        "origin": _copy_exact(origin),
    })
    document = _document("origin", identity)
    return validate_origin_edge(document, context)


def mint_provenance_edge(
        spine_identity, provenance_profile, source_context,
        evidence, context):
    K2.validate_spine_identity(spine_identity)
    _require_profile_name(
        provenance_profile, "provenance_profile")
    if not isinstance(source_context, dict):
        raise ValueError("provenance source_context must be an object")
    identity = _mint_registered(_PROVENANCE_PROFILE, {
        "schema": PROVENANCE_EDGE_BODY_SCHEMA,
        "spine_object": _canonical_identity_reference(spine_identity),
        "provenance_profile": provenance_profile,
        "source_context": _copy_exact(source_context),
        "evidence": _canonical_evidence_set(evidence),
    })
    document = _document("provenance", identity)
    return validate_provenance_edge(document, context)


def mint_membership_edge(
        member_identity, spine_identity, membership_profile,
        source_context, evidence, context):
    CI.validate_identity(member_identity)
    K2.validate_spine_identity(spine_identity)
    _require_profile_name(
        membership_profile, "membership_profile")
    if not isinstance(source_context, dict):
        raise ValueError("membership source_context must be an object")
    identity = _mint_registered(_MEMBERSHIP_PROFILE, {
        "schema": MEMBERSHIP_EDGE_BODY_SCHEMA,
        "member_record": _canonical_identity_reference(member_identity),
        "spine_object": _canonical_identity_reference(spine_identity),
        "membership_profile": membership_profile,
        "source_context": _copy_exact(source_context),
        "evidence": _canonical_evidence_set(evidence),
    })
    document = _document("membership", identity)
    return validate_membership_edge(document, context)


def mint_relation_edge(
        source_spine_identity, target_spine_identity,
        relation_profile, relation_context, evidence, context):
    K2.validate_spine_identity(source_spine_identity)
    K2.validate_spine_identity(target_spine_identity)
    _require_profile_name(relation_profile, "relation_profile")
    if not isinstance(relation_context, dict):
        raise ValueError("relation_context must be an object")
    identity = _mint_registered(_RELATION_PROFILE, {
        "schema": RELATION_EDGE_BODY_SCHEMA,
        "source_spine":
            _canonical_identity_reference(source_spine_identity),
        "target_spine":
            _canonical_identity_reference(target_spine_identity),
        "relation_profile": relation_profile,
        "relation_context": _copy_exact(relation_context),
        "evidence": _canonical_evidence_set(evidence),
    })
    document = _document("relation", identity)
    return validate_relation_edge(document, context)


def mint_correspondence_edge(
        theory_spine_identity, realization_identity,
        correspondence_profile, correspondence_context,
        evidence, context):
    K2.validate_spine_identity(theory_spine_identity)
    CI.validate_identity(realization_identity)
    _require_profile_name(
        correspondence_profile, "correspondence_profile")
    if not isinstance(correspondence_context, dict):
        raise ValueError(
            "correspondence_context must be an object")
    identity = _mint_registered(_CORRESPONDENCE_PROFILE, {
        "schema": CORRESPONDENCE_EDGE_BODY_SCHEMA,
        "theory_spine":
            _canonical_identity_reference(theory_spine_identity),
        "realization_record":
            _canonical_identity_reference(realization_identity),
        "correspondence_profile": correspondence_profile,
        "correspondence_context":
            _copy_exact(correspondence_context),
        "evidence": _canonical_evidence_set(evidence),
    })
    document = _document("correspondence", identity)
    return validate_correspondence_edge(document, context)


def _canonical_reference_set(values, *, identity_kind=None):
    if not isinstance(values, (list, tuple)):
        raise ValueError("record reference set must be an array")
    references = []
    for value in values:
        if identity_kind is None:
            CI.validate_identity(value)
            identity = value
        else:
            identity = _identity_from_value(value, identity_kind)
        references.append(_canonical_identity_reference(identity))
    references.sort(key=CI.canonical_json)
    if len({CI.canonical_json(item) for item in references}) != len(references):
        raise ValueError("record reference set contains a duplicate")
    return references


def _validate_canonical_reference_set(references, label):
    if not isinstance(references, list):
        raise ValueError("%s must be an array" % label)
    for reference in references:
        K2.validate_identity_reference(reference)
    if references != sorted(references, key=CI.canonical_json):
        raise ValueError("%s is not canonically ordered" % label)
    if len({CI.canonical_json(item) for item in references}) != len(references):
        raise ValueError("%s contains a duplicate" % label)
    return references


def _validate_event_identity(identity, context):
    _validate_registered(_EVENT_V3_PROFILE, identity)
    if context.event_resolver is None:
        raise ValueError("record evidence event requires a closed resolver")
    resolved = _resolve_identity_reference(
        _canonical_identity_reference(identity),
        context.event_resolver,
        expected_profile=_EVENT_V3_PROFILE,
        label="record evidence event")
    K2.validate_event_body_v3(
        resolved["payload"],
        subject_resolver=context.spine_resolver,
        evidence_artifact_loader=
            context.event_evidence_artifact_loader,
        evidence_validators=context.event_evidence_validators)
    return resolved


def _validate_record_identity_shape(identity):
    _validate_registered(_RECORD_PROFILE, identity)
    body = identity["payload"]
    required = {
        "schema", "spine_object", "origin_edges",
        "provenance_edges", "membership_edges", "relation_edges",
        "realization_correspondence_edges", "evidence_events",
        "supersedes",
    }
    if (
            not isinstance(body, dict) or
            set(body) != required or
            body.get("schema") != RECORD_BODY_SCHEMA):
        raise ValueError("invalid normalized spine-record body")
    _validate_canonical_reference_set(
        [body["spine_object"]], "record spine reference")
    for field in _RECORD_EDGE_FIELDS:
        _validate_canonical_reference_set(body[field], field)
    _validate_canonical_reference_set(
        body["evidence_events"], "evidence_events")
    _validate_canonical_reference_set(
        body["supersedes"], "supersedes")
    if not body["origin_edges"]:
        raise ValueError(
            "spine record requires at least one validated origin edge")
    CI.canonical_bytes(body)
    return identity


def _edge_resolver(context, kind):
    resolvers = context.edge_resolvers
    resolver = (
        resolvers.get(kind)
        if isinstance(resolvers, Mapping)
        else None)
    if resolver is None:
        raise ValueError(
            "%s edge requires a closed resolver" % kind)
    return resolver


def _same_reference_identity(left, right, label):
    if not CI.compare_identity_for_write(
            left["canonical_identity"],
            right["canonical_identity"]):
        raise ValueError("%s references a different exact spine" % label)


def _validate_required_category_origin_coexistence(origin_identities):
    """Require the separate L0 edge promised by an in-window symmetry edge."""
    category_origins = [
        identity["payload"]["origin"]
        for identity in origin_identities
        if identity["payload"]["origin"]["lane"] ==
            ORIGIN.CATEGORY_LANE
    ]
    for identity in origin_identities:
        origin = identity["payload"]["origin"]
        if origin["lane"] != ORIGIN.SYMMETRY_LANE:
            continue
        crosscheck = origin["evidence"]["l0_crosscheck"]
        if crosscheck["state"] != "MATCHED_REPLAYED_L0":
            continue
        expected = crosscheck["category_origin"]
        if not any(
                candidate == expected
                for candidate in category_origins):
            raise ValueError(
                "in-window symmetry origin lacks its separate exact "
                "category-origin edge")


def _validate_record_identity(
        identity, context, *, record_resolver=None):
    _validate_record_identity_shape(identity)
    body = identity["payload"]
    spine_identity = _validate_spine_reference(
        body["spine_object"], context, label="record spine")

    origin_identities = []
    for field, kind in _RECORD_EDGE_FIELDS.items():
        resolver = _edge_resolver(context, kind)
        for reference in body[field]:
            edge_identity = _resolve_identity_reference(
                reference,
                resolver,
                expected_profile=_KINDS[kind]["profile"],
                label=kind + " edge")
            _EDGE_IDENTITY_VALIDATORS[kind](
                edge_identity, context)
            if kind == "origin":
                origin_identities.append(edge_identity)
            edge_body = edge_identity["payload"]
            endpoint_field = {
                "origin": "spine_object",
                "provenance": "spine_object",
                "membership": "spine_object",
                "relation": "source_spine",
                "correspondence": "theory_spine",
            }[kind]
            _same_reference_identity(
                body["spine_object"],
                edge_body[endpoint_field],
                kind + " edge")
    _validate_required_category_origin_coexistence(
        origin_identities)

    for reference in body["evidence_events"]:
        event_identity = _resolve_identity_reference(
            reference,
            context.event_resolver,
            expected_profile=_EVENT_V3_PROFILE,
            label="record evidence event")
        _validate_event_identity(event_identity, context)
        _same_reference_identity(
            body["spine_object"],
            event_identity["payload"]["subject"],
            "evidence event")

    if body["supersedes"] and record_resolver is None:
        raise ValueError(
            "superseding record requires a closed revision resolver")
    for reference in body["supersedes"]:
        previous = _resolve_identity_reference(
            reference,
            record_resolver,
            expected_profile=_RECORD_PROFILE,
            label="superseded record")
        _validate_record_identity_shape(previous)
        if previous["id"] == identity["id"]:
            raise ScientificRecordConflict(
                "a spine-record revision cannot supersede itself")
        _same_reference_identity(
            body["spine_object"],
            previous["payload"]["spine_object"],
            "superseded record")

    # Force evaluation here so malformed exact content cannot hide behind an
    # unused local variable during future refactors.
    K2.validate_spine_identity(spine_identity)
    return identity


def validate_spine_record(
        document, context, *, record_resolver=None):
    identity = _validate_document_envelope(document, "record")
    _validate_record_identity(
        identity, context, record_resolver=record_resolver)
    return document


def mint_spine_record(
        spine_identity, *, origin_edges,
        provenance_edges=(), membership_edges=(), relation_edges=(),
        realization_correspondence_edges=(), evidence_events=(),
        supersedes=(), context, record_resolver=None):
    K2.validate_spine_identity(spine_identity)
    body = {
        "schema": RECORD_BODY_SCHEMA,
        "spine_object": _canonical_identity_reference(spine_identity),
        "origin_edges": _canonical_reference_set(
            origin_edges, identity_kind="origin"),
        "provenance_edges": _canonical_reference_set(
            provenance_edges, identity_kind="provenance"),
        "membership_edges": _canonical_reference_set(
            membership_edges, identity_kind="membership"),
        "relation_edges": _canonical_reference_set(
            relation_edges, identity_kind="relation"),
        "realization_correspondence_edges":
            _canonical_reference_set(
                realization_correspondence_edges,
                identity_kind="correspondence"),
        "evidence_events":
            _canonical_reference_set(evidence_events),
        "supersedes":
            _canonical_reference_set(
                [
                    _identity_from_value(value, "record")
                    for value in supersedes
                ]),
    }
    identity = _mint_registered(_RECORD_PROFILE, body)
    document = _document("record", identity)
    return validate_spine_record(
        document,
        context,
        record_resolver=record_resolver)


def _record_graph_is_acyclic(records):
    graph = {
        record_id: [
            reference["id"]
            for reference in identity["payload"]["supersedes"]
        ]
        for record_id, identity in records.items()
    }
    state = {}

    def visit(record_id):
        status = state.get(record_id)
        if status == "visiting":
            raise ScientificRecordConflict(
                "spine-record supersession graph contains a cycle")
        if status == "done":
            return
        state[record_id] = "visiting"
        for previous in graph[record_id]:
            if previous not in graph:
                raise ValueError(
                    "supersession history is not closed")
            visit(previous)
        state[record_id] = "done"

    for record_id in graph:
        visit(record_id)


def _active_heads(records):
    superseded = {
        reference["id"]
        for identity in records.values()
        for reference in identity["payload"]["supersedes"]
    }
    heads = {}
    for identity in records.values():
        if identity["id"] in superseded:
            continue
        spine_id = identity["payload"]["spine_object"]["id"]
        heads.setdefault(spine_id, []).append(identity)
    return heads


def _record_exclusive_claims(identity, context):
    claims = []
    body = identity["payload"]
    for field, kind in _RECORD_EDGE_FIELDS.items():
        resolver = _edge_resolver(context, kind)
        for reference in body[field]:
            edge_identity = _resolve_identity_reference(
                reference,
                resolver,
                expected_profile=_KINDS[kind]["profile"],
                label=kind + " edge")
            _validated, claim = _EDGE_IDENTITY_VALIDATORS[kind](
                edge_identity, context)
            if claim is not None:
                claims.append(claim)
    return claims


def validate_record_set(
        documents, context, *, require_single_head=True):
    """Validate a closed append-only revision history and active snapshot.

    A duplicate record address is idempotent only for the exact same canonical
    identity and document.  Every superseded revision must be present, the
    graph must be acyclic, and the default release view has exactly one active
    head per mathematical spine.  Exclusive claims are reconciled across all
    active heads; equal keys with unequal exact values raise
    ``ScientificRecordConflict``.
    """
    by_id = {}
    documents_by_id = {}
    for document in documents:
        identity = _validate_document_envelope(document, "record")
        record_id = identity["id"]
        previous = by_id.get(record_id)
        if previous is not None:
            CI.compare_identity_for_write(previous, identity)
            if documents_by_id[record_id] != document:
                raise CI.IdentityCollisionError(
                    "equal spine-record identity has different document bytes")
            continue
        by_id[record_id] = identity
        documents_by_id[record_id] = document

    record_resolver = by_id
    for document in documents_by_id.values():
        validate_spine_record(
            document, context, record_resolver=record_resolver)
    _record_graph_is_acyclic(by_id)

    heads = _active_heads(by_id)
    if require_single_head:
        for spine_id, revisions in heads.items():
            if len(revisions) != 1:
                raise ScientificRecordConflict(
                    "one spine has multiple unsuperseded record revisions: "
                    + spine_id)

    exclusive = {}
    for revisions in heads.values():
        for identity in revisions:
            for claim in _record_exclusive_claims(identity, context):
                key = CI.canonical_json(claim["key"])
                value = CI.canonical_json(claim["value"])
                previous = exclusive.setdefault(key, value)
                if previous != value:
                    raise ScientificRecordConflict(
                        "independently valid exclusive scientific claims "
                        "disagree")
    return {
        "records": by_id,
        "active_heads": {
            spine_id: [identity["id"] for identity in revisions]
            for spine_id, revisions in heads.items()
        },
    }


def registered_domains():
    """Return the six fixed proposal domains for mechanical inspection."""
    return {
        kind: _registered_entry(spec["profile"])["domain"]
        for kind, spec in _KINDS.items()
    }
