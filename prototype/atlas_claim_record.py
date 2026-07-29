"""Proposal-only immutable MC-4 claim, assessment, and attempt records.

This module implements a mechanism boundary, not scientific admission.  It
separates logical claim keys (CK), proved-value claim records (CL), epistemic
assessments (AS), operational attempts (AT), exact replay results (ER), and
exactly accounted assurance bundles (AB).  Each v2 CL/AS/AT record binds one
AB; AB v1 binds one self-contained complete proof-artifact package to the
exact record assertion, freshly replays it, and accounts for the complete
evidence-to-replay support index.  Independent proof paths remain independent
compatible records rather than being collapsed into one AB.
Every dependency uses a complete canonical identity envelope.  Callers supply
proposal-context subject, proposition, dependency, parser, and replay
callbacks; they are not a released/content-bound validator registry.  The
proposal registry itself has no verdict, writer, KB, or product authority.
The AB mechanism cannot establish that a producer supplied every expected
record from a run; that is a separate expected-run manifest/receipt obligation.

Categorical claim construction enforces value-scoped artifact-role coverage
and exact registered artifact identities through those callbacks.  Ordinary
profiles require every declared parent profile proved true; a proved-true
same-subject conjunction requires every conjunct true, while a proved-false
conjunction requires one or more supplied conjuncts and every supplied
refuting conjunct proved false on the exact same subject.

Nominal ``supersedes`` references do not invalidate prior claims.  The set
validator therefore detects conflicts across every supplied proposal record,
including records named by supersession.  A future exact claim-validity event
and dependency-invalidation contract is required before an effective product
view may remove one of them.
"""

import copy
import hashlib
import re
from dataclasses import dataclass, replace
from types import MappingProxyType
from collections.abc import Mapping

import atlas_claim_contract_registry as CONTRACTS
import atlas_profile_registry as ATLAS
import atlas_subject_artifact_registry as SUBJECT_ARTIFACTS
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
import kb_identity_v2 as K2


CLAIM_KEY_BODY_SCHEMA = "scientific-claim-key-body@v1"
CLAIM_SCHEMA = "scientific-claim-record@v2"
CLAIM_BODY_SCHEMA = "scientific-claim-record-body@v2"
CLAIM_ASSERTION_SCHEMA = "scientific-claim-assertion@v1"
ASSESSMENT_SCHEMA = "scientific-assessment-record@v2"
ASSESSMENT_BODY_SCHEMA = "scientific-assessment-record-body@v2"
ASSESSMENT_ASSERTION_SCHEMA = "scientific-assessment-assertion@v1"
ATTEMPT_SCHEMA = "scientific-attempt-record@v2"
ATTEMPT_BODY_SCHEMA = "scientific-attempt-record-body@v2"
ATTEMPT_ASSERTION_SCHEMA = "scientific-attempt-assertion@v1"
ASSURANCE_BUNDLE_SCHEMA = "scientific-assurance-proof-bundle@v1"
ASSURANCE_BUNDLE_BODY_SCHEMA = "scientific-assurance-proof-bundle-body@v1"
ASSURANCE_SUPPORT_ITEM_SCHEMA = "scientific-assurance-support-item@v1"
EVIDENCE_REFERENCE_SCHEMA = "atlas-evidence-reference@v2"
EVIDENCE_REPLAY_VERDICT_SCHEMA = "atlas-evidence-replay-verdict@v1"
EVIDENCE_REPLAY_BODY_SCHEMA = "scientific-evidence-replay-result-body@v1"
CLAIM_EVIDENCE_TARGET_SCHEMA = "scientific-claim-evidence-target@v1"
PROPOSITION_REFERENCE_SCHEMA = "atlas-proposition-entry-reference@v1"
SEMANTIC_CONTEXT_SCHEMA = "scientific-claim-semantic-context@v1"
QUANTIFIER_SCHEMA = "single-exact-subject-quantifier@v1"
EQUIVALENCE_SCOPE_SCHEMA = "scientific-claim-equivalence-scope@v1"
VALUE_SCHEMA = "scientific-claim-exact-value@v1"
REQUIRED_PROFILE_CLAIM_SCHEMA = "required-profile-claim-reference@v1"
SUBJECT_VERDICT_SCHEMA = "scientific-claim-subject-verdict@v1"
PARENT_VERDICT_SCHEMA = "scientific-claim-parent-verdict@v1"
DEPENDENCY_VERDICT_SCHEMA = "scientific-claim-dependency-verdict@v1"
PROPOSITION_VERDICT_SCHEMA = "scientific-proposition-verdict@v1"
ASSESSMENT_VERDICT_SCHEMA = "scientific-assessment-verdict@v1"
PRIMARY_ARTIFACT_VERDICT_SCHEMA = (
    "scientific-claim-primary-artifact-verdict@v1")
PRIMARY_ARTIFACT_SUBJECT_BINDING_VERDICT_SCHEMA = (
    "scientific-claim-primary-artifact-subject-binding-verdict@v1")
ADDITIONAL_ARTIFACT_CONNECTION_VERDICT_SCHEMA = (
    "scientific-claim-additional-artifact-connection-verdict@v1")

_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))(?!.*\\)(?!.*\/$)[^\x00]+$")
_ABSOLUTE_PATH_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:/")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")

_CONTRACT_REGISTRY, _CONTRACT_RAW = CONTRACTS.load_registry(
    expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ATLAS_REGISTRY, _ATLAS_RAW = ATLAS.load_registry()
_SUBJECT_ARTIFACT_REGISTRY, _SUBJECT_ARTIFACT_RAW = (
    SUBJECT_ARTIFACTS.load_registry(
        expected_semantic_sha256=
            SUBJECT_ARTIFACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256))
_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
CONTRACT_REGISTRY_SEMANTIC_SHA256 = (
    CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
ATLAS_REGISTRY_SEMANTIC_SHA256 = CONTRACTS.atlas_semantic_sha256(
    _ATLAS_REGISTRY)

_IDENTITY_PROFILE_BINDINGS = MappingProxyType({
    row["id"]: row
    for row in _CONTRACT_REGISTRY["identity_profile_bindings"]
})
_IDENTITY_PROFILES = MappingProxyType({
    profile_id: CONTRACTS.identity_profile(
        _CONTRACT_REGISTRY, profile_id)
    for profile_id in _IDENTITY_PROFILE_BINDINGS
})
_ASSESSMENT_OUTCOMES = frozenset(
    _CONTRACT_REGISTRY["assessment_outcomes"])
_ATTEMPT_OUTCOMES = frozenset(
    _CONTRACT_REGISTRY["attempt_outcomes"])
_ARTIFACT_BINDINGS = MappingProxyType({
    row["id"]: row
    for row in _SUBJECT_ARTIFACT_REGISTRY["artifact_bindings"]
})
_SUBJECT_BINDINGS = MappingProxyType({
    row["id"]: row
    for row in _SUBJECT_ARTIFACT_REGISTRY["subject_bindings"]
})
_SUBJECT_DEFAULT_ARTIFACTS = MappingProxyType({
    row["id"]: tuple(row["required_artifact_profiles"])
    for row in _SUBJECT_ARTIFACT_REGISTRY["subject_default_artifacts"]
})


def _artifact_role_applies(value_applicability, exact_value):
    return (
        value_applicability == "all_exact_values" or
        (value_applicability == "proved_true_only" and exact_value is True) or
        (value_applicability == "proved_false_only" and exact_value is False))


# The exact registry was digest-checked and fully validated once above.  This
# immutable projection avoids recursively revalidating static registry/schema
# bytes during every claim and prerequisite replay; artifact, subject, parent,
# and evidence instances are still freshly validated on every use.
_EFFECTIVE_ARTIFACT_ROLES_BY_PROFILE_AND_VALUE = MappingProxyType({
    (row["id"], exact_value): tuple(
        (role["role"], role["artifact_profile"])
        for role in row["effective_required_artifact_roles"]
        if _artifact_role_applies(role["value_applicability"], exact_value))
    for row in _SUBJECT_ARTIFACT_REGISTRY["profile_artifact_policies"]
    for exact_value in (False, True)
})
_ARTIFACT_IDENTITY_PROFILES = MappingProxyType({
    artifact_profile: IDENTITY.resolve_profile(
        _IDENTITY_REGISTRY,
        object_kind=row["identity_profile"]["object_kind"],
        identity_profile=row["identity_profile"]["identity_profile"],
        equivalence_ruleset=row["identity_profile"]["equivalence_ruleset"],
        expected_registry_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    for artifact_profile, row in _ARTIFACT_BINDINGS.items()
})
_ARTIFACT_PROFILE_BY_DOMAIN = MappingProxyType({
    profile["domain"]: artifact_profile
    for artifact_profile, profile in _ARTIFACT_IDENTITY_PROFILES.items()
})
if len(_ARTIFACT_PROFILE_BY_DOMAIN) != len(_ARTIFACT_IDENTITY_PROFILES):
    raise ValueError("artifact identity domains are not profile-unique")


class ProposalRecordConflict(ValueError):
    """Supplied proposal records cannot coexist under the mechanism rules."""


@dataclass(frozen=True)
class ValidationContext:
    subject_resolver: object
    subject_validators: object
    dependency_resolver: object
    dependency_validators: object
    artifact_loaders: object
    artifact_parsers: object
    evidence_replayers: object
    proposition_validators: object
    assessment_validators: object
    primary_artifact_validators: object = None
    artifact_subject_parent_validator: object = None
    additional_artifact_relation_validator: object = None
    parent_validator: object = None
    claim_resolver: object = None
    attempt_resolver: object = None
    assessment_resolver: object = None


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _profile(profile_id):
    if profile_id not in _IDENTITY_PROFILES:
        raise ValueError("unknown MC-4 identity profile")
    return _IDENTITY_PROFILES[profile_id]


def _mint(profile_id, payload):
    # The process-local entry was resolved once from the content-bound
    # successor registry.  This is a metadata reuse, not a verdict cache.
    profile = _profile(profile_id)
    return CI.mint_identity(
        profile["domain"], profile["namespace"], payload)


def _validate_profile_identity(profile_id, identity):
    profile = _profile(profile_id)
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    return identity


def _document(schema, id_field, identity):
    return {
        "schema": schema,
        id_field: identity["id"],
        "canonical_identity": identity,
    }


def _validate_document(document, schema, id_field, profile_id):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", id_field, "canonical_identity"} or
            document.get("schema") != schema or
            not isinstance(document.get(id_field), str)):
        raise ValueError("invalid %s document" % schema)
    identity = _validate_profile_identity(
        profile_id, document["canonical_identity"])
    if document[id_field] != identity["id"]:
        raise ValueError("record address does not bind its identity")
    return identity


def _identity_from_value(value, schema, id_field, profile_id):
    if isinstance(value, dict) and value.get("schema") == schema:
        return _validate_document(value, schema, id_field, profile_id)
    return _validate_profile_identity(profile_id, value)


def _reference(identity):
    CI.validate_identity(identity)
    canonical = copy.deepcopy(identity)
    return {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": canonical["id"],
        "canonical_identity": canonical,
    }


def _resolve_reference(reference, resolver, label, *, profile_id=None):
    if resolver is None:
        raise ValueError("%s requires a closed resolver" % label)
    K2.validate_identity_reference(reference, resolver=resolver)
    identity = reference["canonical_identity"]
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    return identity


def _canonical_object_set(values, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    result = [_copy_exact(value) for value in values]
    for value in result:
        if not isinstance(value, dict):
            raise ValueError("%s entries must be exact objects" % label)
    result.sort(key=CI.canonical_json)
    if len({CI.canonical_json(value) for value in result}) != len(result):
        raise ValueError("%s contains a duplicate" % label)
    return result


def _validate_canonical_object_set(values, label):
    if _canonical_object_set(values, label) != values:
        raise ValueError("%s is not canonically ordered" % label)
    return values


def _canonical_reference_set(values, label, *, kind=None):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    identities = []
    for value in values:
        if kind == "claim":
            identity = _identity_from_value(
                value, CLAIM_SCHEMA, "claim_id", "scientific_claim_record")
        elif kind == "assessment":
            identity = _identity_from_value(
                value, ASSESSMENT_SCHEMA, "assessment_id",
                "scientific_assessment_record")
        elif kind == "attempt":
            identity = _identity_from_value(
                value, ATTEMPT_SCHEMA, "attempt_id",
                "scientific_attempt_record")
        else:
            CI.validate_identity(value)
            identity = value
        identities.append(_reference(identity))
    identities.sort(key=CI.canonical_json)
    if len({CI.canonical_json(value) for value in identities}) != len(identities):
        raise ValueError("%s contains a duplicate" % label)
    return identities


def _validate_canonical_reference_set(values, label):
    if not isinstance(values, list):
        raise ValueError("%s must be an array" % label)
    for value in values:
        K2.validate_identity_reference(value)
    if values != sorted(values, key=CI.canonical_json):
        raise ValueError("%s is not canonically ordered" % label)
    if len({CI.canonical_json(value) for value in values}) != len(values):
        raise ValueError("%s contains a duplicate" % label)
    return values


def _atlas_binding():
    return {
        "schema": _ATLAS_REGISTRY["schema"],
        "registry_version": _ATLAS_REGISTRY["registry_version"],
        "semantic_sha256": ATLAS_REGISTRY_SEMANTIC_SHA256,
    }


def proposition_reference(section, proposition_id):
    if section not in {
            "categorical_profiles", "core_predicates", "core_data",
            "edge_propositions"}:
        raise ValueError("unsupported Atlas proposition section")
    matches = [
        row for row in _ATLAS_REGISTRY[section]
        if row["id"] == proposition_id
    ]
    if len(matches) != 1:
        raise ValueError("Atlas proposition does not resolve exactly once")
    return {
        "schema": PROPOSITION_REFERENCE_SCHEMA,
        "atlas_profile_registry": _atlas_binding(),
        "section": section,
        "entry": _copy_exact(matches[0]),
    }


def _validate_proposition_reference(reference):
    if (
            not isinstance(reference, dict) or
            set(reference) != {
                "schema", "atlas_profile_registry", "section", "entry"} or
            reference.get("schema") != PROPOSITION_REFERENCE_SCHEMA or
            not isinstance(reference.get("entry"), dict) or
            not isinstance(reference["entry"].get("id"), str)):
        raise ValueError("invalid Atlas proposition reference")
    expected = proposition_reference(
        reference["section"], reference["entry"]["id"])
    if reference != expected:
        raise ValueError("Atlas proposition reference changed exact semantics")
    return reference


def _proposition_spec(reference, subject_kind, *, allow_not_applicable=False):
    _validate_proposition_reference(reference)
    section = reference["section"]
    entry = reference["entry"]
    if section == "categorical_profiles":
        applicable = entry["subject_kind"] == subject_kind
        requirements = tuple(
            (row["profile"], row["subject_binding"])
            for row in entry["parent_requirements"])
        value_profile = "proved-boolean@v1"
        composition = entry["composition"]
    elif section == "core_predicates":
        applicable = entry["subject_kind"] == subject_kind
        requirements = tuple(
            (profile_id, "same_exact_subject")
            for profile_id in entry["requires_profiles"])
        value_profile = entry["value_profile"]
        composition = None
    elif section == "core_data":
        matches = [
            row for row in entry["applicabilities"]
            if row["subject_kind"] == subject_kind
        ]
        applicable = len(matches) == 1
        requirements = (
            tuple(
                (profile_id, "same_exact_subject")
                for profile_id in matches[0]["requires_profiles"])
            if applicable else ())
        value_profile = entry["value_profile"]
        composition = None
    else:
        applicable = entry["subject_kind"] == subject_kind
        requirements = ()
        value_profile = entry["value_profile"]
        composition = None
    if not applicable and not allow_not_applicable:
        raise ValueError("proposition is not applicable to the exact subject kind")
    return {
        "applicable": applicable,
        "composition": composition,
        "requirements": requirements,
        "value_profile": value_profile,
        "value_relation_profile": "exclusive_exact_value@v1",
    }


def _validate_subject(reference, subject_kind, context):
    identity = _resolve_reference(
        reference, context.subject_resolver, "claim subject")
    validator = (
        context.subject_validators.get(subject_kind)
        if isinstance(context.subject_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("subject kind has no supplied proposal validator")
    verdict = validator(_copy_exact(identity), subject_kind=subject_kind)
    expected = {
        "schema": SUBJECT_VERDICT_SCHEMA,
        "subject_kind": subject_kind,
        "outcome": "VALID",
        "validated_identity": identity,
    }
    if verdict != expected:
        raise ValueError("subject validator did not establish the exact subject")
    return identity


def _semantic_context(
        subject_identity, *, equivalence_profile,
        hypotheses=(), conventions=()):
    if (
            not isinstance(equivalence_profile, str) or
            not _PROFILE.fullmatch(equivalence_profile)):
        raise ValueError("claim equivalence profile is invalid")
    return {
        "schema": SEMANTIC_CONTEXT_SCHEMA,
        "hypotheses": _canonical_object_set(hypotheses, "hypotheses"),
        "quantifier": {"schema": QUANTIFIER_SCHEMA},
        "conventions": _canonical_object_set(conventions, "conventions"),
        "equivalence_scope": {
            "schema": EQUIVALENCE_SCOPE_SCHEMA,
            "subject_identity_domain": subject_identity["domain"],
            "equivalence_profile": equivalence_profile,
        },
    }


def mint_claim_key(
        subject_identity, subject_kind, section, proposition_id, *,
        equivalence_profile, hypotheses=(), conventions=(),
        allow_not_applicable=False, context):
    subject_reference = _reference(subject_identity)
    _validate_subject(subject_reference, subject_kind, context)
    proposition = proposition_reference(section, proposition_id)
    _proposition_spec(
        proposition, subject_kind,
        allow_not_applicable=allow_not_applicable)
    body = {
        "schema": CLAIM_KEY_BODY_SCHEMA,
        "claim_contract_registry": {
            "schema": _CONTRACT_REGISTRY["schema"],
            "registry_version": _CONTRACT_REGISTRY["registry_version"],
            "semantic_sha256": CONTRACT_REGISTRY_SEMANTIC_SHA256,
        },
        "subject": subject_reference,
        "subject_kind": subject_kind,
        "proposition": proposition,
        "semantic_context": _semantic_context(
            subject_identity,
            equivalence_profile=equivalence_profile,
            hypotheses=hypotheses,
            conventions=conventions),
    }
    identity = _mint("scientific_claim_key", body)
    return validate_claim_key(
        identity, context,
        allow_not_applicable=allow_not_applicable)


def validate_claim_key(identity, context, *, allow_not_applicable=False):
    _validate_profile_identity("scientific_claim_key", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "claim_contract_registry", "subject",
                "subject_kind", "proposition", "semantic_context"} or
            body.get("schema") != CLAIM_KEY_BODY_SCHEMA or
            body["claim_contract_registry"] != {
                "schema": _CONTRACT_REGISTRY["schema"],
                "registry_version": _CONTRACT_REGISTRY["registry_version"],
                "semantic_sha256": CONTRACT_REGISTRY_SEMANTIC_SHA256,
            } or
            not isinstance(body.get("subject_kind"), str)):
        raise ValueError("invalid scientific claim-key body")
    subject = _validate_subject(
        body["subject"], body["subject_kind"], context)
    _proposition_spec(
        body["proposition"], body["subject_kind"],
        allow_not_applicable=allow_not_applicable)
    semantic = body["semantic_context"]
    if (
            not isinstance(semantic, dict) or
            set(semantic) != {
                "schema", "hypotheses", "quantifier", "conventions",
                "equivalence_scope"} or
            semantic.get("schema") != SEMANTIC_CONTEXT_SCHEMA or
            semantic.get("quantifier") != {"schema": QUANTIFIER_SCHEMA}):
        raise ValueError("invalid claim semantic context")
    _validate_canonical_object_set(semantic["hypotheses"], "hypotheses")
    _validate_canonical_object_set(semantic["conventions"], "conventions")
    scope = semantic["equivalence_scope"]
    if (
            not isinstance(scope, dict) or
            set(scope) != {
                "schema", "subject_identity_domain", "equivalence_profile"} or
            scope.get("schema") != EQUIVALENCE_SCOPE_SCHEMA or
            scope.get("subject_identity_domain") != subject["domain"] or
            not isinstance(scope.get("equivalence_profile"), str) or
            not _PROFILE.fullmatch(scope["equivalence_profile"])):
        raise ValueError("claim equivalence scope is invalid")
    CI.canonical_bytes(body)
    return identity


def _exact_value(spec, exact_value):
    if (
            spec["value_profile"] == "proved-boolean@v1" and
            not isinstance(exact_value, bool)):
        raise ValueError("proved Boolean value must be true or false")
    CI.canonical_bytes(exact_value)
    return {
        "schema": VALUE_SCHEMA,
        "value_profile": spec["value_profile"],
        "exact_value": _copy_exact(exact_value),
    }


def _validate_exact_value(value, spec):
    if (
            not isinstance(value, dict) or
            set(value) != {"schema", "value_profile", "exact_value"} or
            value.get("schema") != VALUE_SCHEMA or
            value.get("value_profile") != spec["value_profile"]):
        raise ValueError("claim value differs from its proposition profile")
    if (
            value["value_profile"] == "proved-boolean@v1" and
            not isinstance(value["exact_value"], bool)):
        raise ValueError("proved Boolean value is not Boolean")
    CI.canonical_bytes(value["exact_value"])
    return value


def _validate_dependency(reference, context, role):
    identity = _resolve_reference(
        reference, context.dependency_resolver, role)
    validator = (
        context.dependency_validators.get(identity["domain"])
        if isinstance(context.dependency_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError(
            "%s domain has no supplied proposal validator" % role)
    verdict = validator(_copy_exact(identity), role=role)
    expected = {
        "schema": DEPENDENCY_VERDICT_SCHEMA,
        "role": role,
        "outcome": "VALID",
        "validated_identity": identity,
    }
    if verdict != expected:
        raise ValueError("%s validator did not establish the exact identity" % role)
    return identity


def artifact_identity_profile(artifact_profile):
    """Return one exact proposal identity profile for test/adapter wiring."""
    if artifact_profile not in _ARTIFACT_IDENTITY_PROFILES:
        raise ValueError("unknown primary-artifact profile")
    return _copy_exact(_ARTIFACT_IDENTITY_PROFILES[artifact_profile])


def required_categorical_artifact_roles(profile_id, exact_value):
    """Resolve value-scoped effective roles from the bound proposal registry."""
    if not isinstance(exact_value, bool):
        raise ValueError("categorical-profile artifact roles require Boolean value")
    key = (profile_id, exact_value)
    if key not in _EFFECTIVE_ARTIFACT_ROLES_BY_PROFILE_AND_VALUE:
        raise ValueError("unknown categorical-profile artifact policy")
    return _EFFECTIVE_ARTIFACT_ROLES_BY_PROFILE_AND_VALUE[key]


def _artifact_profile(identity):
    CI.validate_identity(identity)
    profile_id = _ARTIFACT_PROFILE_BY_DOMAIN.get(identity["domain"])
    if profile_id is None:
        raise ValueError("primary artifact has no registered artifact profile")
    profile = _ARTIFACT_IDENTITY_PROFILES[profile_id]
    CI.validate_identity(
        identity, expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    if (
            identity["canonicalizer"] != profile["canonicalizer"] or
            identity["digest_algorithm"] != profile["digest_algorithm"]):
        raise ValueError("primary artifact differs from its registered profile")
    return profile_id


def _validate_primary_artifact(reference, context):
    identity = _resolve_reference(
        reference, context.dependency_resolver, "primary artifact")
    profile_id = _artifact_profile(identity)
    binding = _ARTIFACT_BINDINGS[profile_id]
    validator = (
        context.primary_artifact_validators.get(profile_id)
        if isinstance(context.primary_artifact_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError(
            "primary artifact profile has no supplied proposal validator")
    verdict = validator(
        _copy_exact(identity), artifact_profile=profile_id,
        artifact_binding=_copy_exact(binding))
    if (
            not isinstance(verdict, dict) or
            set(verdict) != {
                "schema", "artifact_profile", "artifact_subject_kind",
                "artifact_subject", "outcome", "validated_identity"} or
            verdict.get("schema") != PRIMARY_ARTIFACT_VERDICT_SCHEMA or
            verdict.get("artifact_profile") != profile_id or
            verdict.get("artifact_subject_kind") != binding["subject_kind"] or
            verdict.get("outcome") != "VALID"):
        raise ValueError(
            "primary-artifact validator did not establish its exact profile")
    _same_identity(
        verdict["validated_identity"], identity,
        "validated primary artifact")
    artifact_subject = _validate_subject(
        verdict["artifact_subject"], binding["subject_kind"], context)
    return profile_id, identity, artifact_subject


def _direct_artifact_subject_binding(
        artifact_subject, artifact_subject_kind,
        claim_subject, claim_subject_kind, context):
    if artifact_subject_kind == claim_subject_kind:
        _same_identity(
            artifact_subject, claim_subject,
            "primary-artifact exact subject")
        return {
            "binding": "same_exact_subject",
            "extractor_profile": None,
        }
    parent_rows = [
        row for row in _SUBJECT_BINDINGS[claim_subject_kind]["parent_extractors"]
        if row["parent_kind"] == artifact_subject_kind]
    if len(parent_rows) != 1:
        return None
    validator = context.artifact_subject_parent_validator
    if not callable(validator):
        raise ValueError(
            "artifact subject parent has no supplied proposal validator")
    extractor_profile = parent_rows[0]["extractor_profile"]
    verdict = validator(
        _copy_exact(claim_subject), child_kind=claim_subject_kind,
        parent_identity=_copy_exact(artifact_subject),
        parent_kind=artifact_subject_kind,
        extractor_profile=extractor_profile)
    expected = {
        "schema": PRIMARY_ARTIFACT_SUBJECT_BINDING_VERDICT_SCHEMA,
        "child_kind": claim_subject_kind,
        "child_identity": claim_subject,
        "parent_kind": artifact_subject_kind,
        "parent_identity": artifact_subject,
        "extractor_profile": extractor_profile,
        "outcome": "VALID",
    }
    if verdict != expected:
        raise ValueError(
            "artifact subject validator did not establish exact lineage")
    return {
        "binding": "exact_direct_parent",
        "extractor_profile": extractor_profile,
    }


def _validate_additional_artifact_connection(
        profile_id, identity, artifact_subject, claim_subject,
        claim_subject_kind, context):
    artifact_subject_kind = _ARTIFACT_BINDINGS[profile_id]["subject_kind"]
    direct = _direct_artifact_subject_binding(
        artifact_subject, artifact_subject_kind,
        claim_subject, claim_subject_kind, context)
    if direct is not None:
        return direct
    validator = context.additional_artifact_relation_validator
    if not callable(validator):
        raise ValueError(
            "additional artifact has no validated connection to the claim")
    verdict = validator(
        _copy_exact(identity), artifact_profile=profile_id,
        artifact_subject_kind=artifact_subject_kind,
        artifact_subject_identity=_copy_exact(artifact_subject),
        claim_subject_kind=claim_subject_kind,
        claim_subject_identity=_copy_exact(claim_subject))
    if (
            not isinstance(verdict, dict) or
            set(verdict) != {
                "schema", "artifact_profile", "artifact_identity",
                "artifact_subject_kind", "artifact_subject_identity",
                "claim_subject_kind", "claim_subject_identity",
                "connection_profile", "validated_connection_endpoints",
                "outcome"} or
            verdict.get("schema") !=
                ADDITIONAL_ARTIFACT_CONNECTION_VERDICT_SCHEMA or
            verdict.get("artifact_profile") != profile_id or
            verdict.get("artifact_subject_kind") != artifact_subject_kind or
            verdict.get("claim_subject_kind") != claim_subject_kind or
            verdict.get("outcome") != "CONNECTED" or
            not isinstance(verdict.get("connection_profile"), str) or
            not _PROFILE.fullmatch(verdict["connection_profile"]) or
            not isinstance(verdict.get("validated_connection_endpoints"), dict) or
            not verdict["validated_connection_endpoints"]):
        raise ValueError(
            "additional-artifact validator did not establish a connection")
    _same_identity(
        verdict["artifact_identity"], identity,
        "connected additional artifact")
    _same_identity(
        verdict["artifact_subject_identity"], artifact_subject,
        "additional artifact subject")
    _same_identity(
        verdict["claim_subject_identity"], claim_subject,
        "additional artifact claim subject")
    CI.canonical_bytes(verdict["validated_connection_endpoints"])
    return verdict


def _required_primary_artifact_roles(key_body, exact_value):
    section = key_body["proposition"]["section"]
    proposition_id = key_body["proposition"]["entry"]["id"]
    if section == "categorical_profiles":
        return required_categorical_artifact_roles(
            proposition_id, exact_value)
    return tuple(
        ("subject_coordinates", artifact_profile)
        for artifact_profile in _SUBJECT_DEFAULT_ARTIFACTS[
            key_body["subject_kind"]])


def _validate_claim_primary_artifacts(
        references, key_body, exact_value, context):
    _validate_canonical_reference_set(references, "primary artifacts")
    claim_subject = key_body["subject"]["canonical_identity"]
    claim_subject_kind = key_body["subject_kind"]
    required_roles = _required_primary_artifact_roles(key_body, exact_value)
    required_profiles = {profile for _role, profile in required_roles}
    covered_profiles = set()
    for reference in references:
        profile_id, identity, artifact_subject = _validate_primary_artifact(
            reference, context)
        artifact_subject_kind = _ARTIFACT_BINDINGS[profile_id]["subject_kind"]
        if profile_id in required_profiles:
            if _direct_artifact_subject_binding(
                    artifact_subject, artifact_subject_kind,
                    claim_subject, claim_subject_kind, context) is None:
                raise ValueError(
                    "required artifact subject is not the exact claim endpoint")
            covered_profiles.add(profile_id)
        else:
            _validate_additional_artifact_connection(
                profile_id, identity, artifact_subject,
                claim_subject, claim_subject_kind, context)
    missing = [
        (role, profile)
        for role, profile in required_roles
        if profile not in covered_profiles]
    if missing:
        raise ValueError("claim omits a value-applicable primary-artifact role")
    return references


def canonical_evidence_reference(
        path, raw, *, locator_profile, artifact_profile, parser_profile,
        replay_validator_profile, asserted_outcome):
    if not isinstance(raw, bytes):
        raise ValueError("evidence reference requires exact bytes")
    reference = {
        "schema": EVIDENCE_REFERENCE_SCHEMA,
        "path": path,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "locator_profile": locator_profile,
        "artifact_profile": artifact_profile,
        "parser_profile": parser_profile,
        "replay_validator_profile": replay_validator_profile,
        "asserted_outcome": asserted_outcome,
    }
    _validate_evidence_reference(reference)
    return reference


def _validate_evidence_reference(reference):
    if (
            not isinstance(reference, dict) or
            set(reference) != {
                "schema", "path", "byte_length", "sha256",
                "locator_profile", "artifact_profile", "parser_profile",
                "replay_validator_profile", "asserted_outcome"} or
            reference.get("schema") != EVIDENCE_REFERENCE_SCHEMA or
            not isinstance(reference.get("path"), str) or
            not _SAFE_PATH.fullmatch(reference["path"]) or
            _ABSOLUTE_PATH_SCHEME.match(reference["path"]) is not None or
            not isinstance(reference.get("byte_length"), int) or
            isinstance(reference.get("byte_length"), bool) or
            reference["byte_length"] < 0 or
            not isinstance(reference.get("sha256"), str) or
            not _SHA256.fullmatch(reference["sha256"]) or
            any(
                not isinstance(reference.get(field), str) or
                not _PROFILE.fullmatch(reference[field])
                for field in (
                    "locator_profile", "artifact_profile", "parser_profile",
                    "replay_validator_profile")) or
            not isinstance(reference.get("asserted_outcome"), str) or
            not reference["asserted_outcome"]):
        raise ValueError("invalid Atlas evidence reference")
    CI.canonical_bytes(reference)
    return reference


def _canonical_evidence_set(values):
    if not isinstance(values, (list, tuple)) or len(values) != 1:
        raise ValueError(
            "assurance bundle v1 requires one complete proof-artifact reference")
    result = []
    for value in values:
        _validate_evidence_reference(value)
        result.append(_copy_exact(value))
    result.sort(key=CI.canonical_json)
    if len({CI.canonical_json(value) for value in result}) != len(result):
        raise ValueError("evidence set contains a duplicate")
    return result


def _validate_canonical_evidence_set(values):
    if _canonical_evidence_set(values) != values:
        raise ValueError("evidence set is not canonically ordered")
    return values


def _validate_evidence_outcome(evidence, expected_outcome):
    if any(
            reference["asserted_outcome"] != expected_outcome
            for reference in evidence):
        raise ValueError(
            "evidence outcome label differs from the exact record assertion")
    return evidence


def _claim_evidence_projection(reference):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    _validate_profile_identity("scientific_claim_record", identity)
    assertion = identity["payload"]["assertion"]
    return {
        "claim_id": identity["id"],
        "claim_key": _copy_exact(assertion["claim_key"]),
        "value": _copy_exact(assertion["value"]),
    }


def evidence_replay_target(assertion):
    """Return the exact semantic target an evidence artifact must replay.

    A claim target retains the complete CK and value, method and primary
    artifacts, and the exact semantic projections of every prerequisite.  It
    deliberately does not duplicate prerequisite evidence histories inside
    an ER record: the enclosing CL retains those complete identities and
    separately resolves and replays them through supplied proposal callbacks.
    This removes ER-local duplication of prerequisite
    evidence histories without dropping any claim, dependency, or replay
    obligation.  The enclosing logical CL graph can still repeat shared full
    envelopes; a collision-safe canonical DAG-pack bundle remains a release
    requirement.
    """
    if not isinstance(assertion, dict):
        raise ValueError("evidence replay target requires an exact assertion")
    if assertion.get("schema") != CLAIM_ASSERTION_SCHEMA:
        CI.canonical_bytes(assertion)
        return _copy_exact(assertion)
    required = []
    for row in assertion["required_profile_claims"]:
        required.append({
            "schema": row["schema"],
            "profile_id": row["profile_id"],
            "subject_binding": row["subject_binding"],
            "proved_claim": _claim_evidence_projection(row["claim"]),
        })
    premises = [
        _claim_evidence_projection(reference)
        for reference in assertion["premise_claims"]
    ]
    target = {
        "schema": CLAIM_EVIDENCE_TARGET_SCHEMA,
        "claim_key": _copy_exact(assertion["claim_key"]),
        "value": _copy_exact(assertion["value"]),
        "method": _copy_exact(assertion["method"]),
        "required_profile_claims": required,
        "premise_claims": premises,
        "primary_artifacts": _copy_exact(assertion["primary_artifacts"]),
    }
    CI.canonical_bytes(target)
    return target


def _replay_evidence(reference, assertion, context):
    loader = (
        context.artifact_loaders.get(reference["locator_profile"])
        if isinstance(context.artifact_loaders, Mapping)
        else None)
    if not callable(loader):
        raise ValueError("evidence locator profile has no supplied loader")
    try:
        raw = loader(reference["path"])
    except (KeyError, OSError) as exc:
        raise ValueError("evidence artifact is absent") from exc
    if not isinstance(raw, bytes):
        raise ValueError("artifact loader must return exact bytes")
    if (
            len(raw) != reference["byte_length"] or
            hashlib.sha256(raw).hexdigest() != reference["sha256"]):
        raise ValueError("evidence artifact bytes changed")
    parser = (
        context.artifact_parsers.get(reference["parser_profile"])
        if isinstance(context.artifact_parsers, Mapping)
        else None)
    if not callable(parser):
        raise ValueError("evidence parser profile has no supplied parser")
    parsed = parser(raw, artifact_profile=reference["artifact_profile"])
    CI.canonical_bytes(parsed)
    replayer = (
        context.evidence_replayers.get(reference["replay_validator_profile"])
        if isinstance(context.evidence_replayers, Mapping)
        else None)
    if not callable(replayer):
        raise ValueError("evidence replay profile has no supplied validator")
    verdict = replayer(parsed)
    target = evidence_replay_target(assertion)
    expected = {
        "schema": EVIDENCE_REPLAY_VERDICT_SCHEMA,
        "locator_profile": reference["locator_profile"],
        "artifact_profile": reference["artifact_profile"],
        "parser_profile": reference["parser_profile"],
        "replay_validator_profile": reference["replay_validator_profile"],
        "asserted_outcome": reference["asserted_outcome"],
        "replay_target": target,
    }
    if verdict != expected:
        raise ValueError("evidence replay did not establish the exact assertion")
    body = {
        "schema": EVIDENCE_REPLAY_BODY_SCHEMA,
        "evidence_reference": _copy_exact(reference),
        "verdict": _copy_exact(verdict),
    }
    return _mint("scientific_evidence_replay_result", body)


def _replay_evidence_set(evidence, assertion, context):
    results = [
        _replay_evidence(reference, assertion, context)
        for reference in evidence
    ]
    return _canonical_reference_set(
        results, "evidence replay results")


def _record_assertion_outcome(assertion):
    if not isinstance(assertion, dict):
        raise ValueError("assurance bundle requires an exact record assertion")
    if assertion.get("schema") == CLAIM_ASSERTION_SCHEMA:
        return "PROVED_EXACT_VALUE"
    if assertion.get("schema") in {
            ATTEMPT_ASSERTION_SCHEMA, ASSESSMENT_ASSERTION_SCHEMA}:
        outcome = assertion.get("outcome")
        if not isinstance(outcome, str) or not outcome:
            raise ValueError("record assertion has no exact outcome")
        return outcome
    raise ValueError("unsupported assurance-bundle assertion type")


def _validate_record_assertion(assertion, context):
    if assertion.get("schema") == CLAIM_ASSERTION_SCHEMA:
        return _validate_claim_assertion(assertion, context)
    if assertion.get("schema") == ATTEMPT_ASSERTION_SCHEMA:
        return _validate_attempt_assertion(assertion, context)
    if assertion.get("schema") == ASSESSMENT_ASSERTION_SCHEMA:
        return _validate_assessment_assertion(assertion, context)
    raise ValueError("unsupported assurance-bundle assertion type")


def _assurance_support_item_index(evidence, replay_results):
    _validate_canonical_evidence_set(evidence)
    _validate_canonical_reference_set(
        replay_results, "assurance replay results")
    replay_by_evidence = {}
    for reference in replay_results:
        identity = reference["canonical_identity"]
        _validate_profile_identity(
            "scientific_evidence_replay_result", identity)
        body = identity["payload"]
        if (
                not isinstance(body, dict) or
                body.get("schema") != EVIDENCE_REPLAY_BODY_SCHEMA or
                not isinstance(body.get("evidence_reference"), dict)):
            raise ValueError("assurance replay result has an invalid body")
        key = CI.canonical_json(body["evidence_reference"])
        if key in replay_by_evidence:
            raise ValueError("assurance evidence has multiple replay results")
        replay_by_evidence[key] = reference
    result = []
    for evidence_reference in evidence:
        key = CI.canonical_json(evidence_reference)
        replay_reference = replay_by_evidence.pop(key, None)
        if replay_reference is None:
            raise ValueError("assurance evidence has no replay result")
        result.append({
            "schema": ASSURANCE_SUPPORT_ITEM_SCHEMA,
            "evidence_reference": _copy_exact(evidence_reference),
            "replay_result": _copy_exact(replay_reference),
        })
    if replay_by_evidence:
        raise ValueError("assurance replay result has no evidence item")
    result.sort(key=CI.canonical_json)
    return result


def _support_item_accounting_sha256(support_item_index):
    return hashlib.sha256(CI.canonical_bytes(support_item_index)).hexdigest()


def mint_assurance_bundle(assertion, evidence, *, context):
    """Mint one proposal-only, exactly accounted proof-support bundle."""
    _validate_record_assertion(assertion, context)
    asserted_outcome = _record_assertion_outcome(assertion)
    evidence_set = _canonical_evidence_set(evidence)
    _validate_evidence_outcome(evidence_set, asserted_outcome)
    replay_results = _replay_evidence_set(
        evidence_set, assertion, context)
    support_item_index = _assurance_support_item_index(
        evidence_set, replay_results)
    body = {
        "schema": ASSURANCE_BUNDLE_BODY_SCHEMA,
        "activation": "proposal-only",
        "asserted_outcome": asserted_outcome,
        "record_assertion_target": evidence_replay_target(assertion),
        "evidence": evidence_set,
        "replay_results": replay_results,
        "support_item_index": support_item_index,
        "support_item_accounting_sha256":
            _support_item_accounting_sha256(support_item_index),
    }
    identity = _mint("scientific_assurance_bundle", body)
    document = _document(
        ASSURANCE_BUNDLE_SCHEMA, "assurance_bundle_id", identity)
    checked_identity = _validate_document(
        document, ASSURANCE_BUNDLE_SCHEMA, "assurance_bundle_id",
        "scientific_assurance_bundle")
    _validate_assurance_bundle_identity(
        checked_identity, assertion, context, assertion_validated=True)
    return document


def _validate_assurance_bundle_identity(
        identity, assertion, context, *, assertion_validated=False):
    _validate_profile_identity("scientific_assurance_bundle", identity)
    if not assertion_validated:
        _validate_record_assertion(assertion, context)
    asserted_outcome = _record_assertion_outcome(assertion)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "asserted_outcome",
                "record_assertion_target", "evidence", "replay_results",
                "support_item_index", "support_item_accounting_sha256"} or
            body.get("schema") != ASSURANCE_BUNDLE_BODY_SCHEMA or
            body.get("activation") != "proposal-only" or
            body.get("asserted_outcome") != asserted_outcome or
            body.get("record_assertion_target") !=
                evidence_replay_target(assertion) or
            not isinstance(body.get("support_item_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["support_item_accounting_sha256"])):
        raise ValueError("invalid scientific assurance-bundle body")
    _validate_canonical_evidence_set(body["evidence"])
    _validate_evidence_outcome(body["evidence"], asserted_outcome)
    expected_replays = _replay_evidence_set(
        body["evidence"], assertion, context)
    if body["replay_results"] != expected_replays:
        raise ValueError(
            "assurance replay-result set differs from fresh replay")
    # ``expected_replays`` was freshly reconstructed from the exact evidence
    # bytes above.  Exact equality here already checks each complete ER
    # identity and body; replaying the same callback a second time in this
    # transaction would add no independent scientific evidence.
    expected_index = _assurance_support_item_index(
        body["evidence"], body["replay_results"])
    if body["support_item_index"] != expected_index:
        raise ValueError("assurance support-item index is incomplete")
    if body["support_item_accounting_sha256"] != (
            _support_item_accounting_sha256(expected_index)):
        raise ValueError("assurance support-item accounting changed")
    CI.canonical_bytes(body)
    return identity


def validate_assurance_bundle(document, assertion, context):
    identity = _validate_document(
        document, ASSURANCE_BUNDLE_SCHEMA, "assurance_bundle_id",
        "scientific_assurance_bundle")
    _validate_assurance_bundle_identity(identity, assertion, context)
    return document


def _assurance_bundle_identity(value):
    return _identity_from_value(
        value, ASSURANCE_BUNDLE_SCHEMA, "assurance_bundle_id",
        "scientific_assurance_bundle")


def _claim_identity(value):
    return _identity_from_value(
        value, CLAIM_SCHEMA, "claim_id", "scientific_claim_record")


def _attempt_identity(value):
    return _identity_from_value(
        value, ATTEMPT_SCHEMA, "attempt_id", "scientific_attempt_record")


def _assessment_identity(value):
    return _identity_from_value(
        value, ASSESSMENT_SCHEMA, "assessment_id",
        "scientific_assessment_record")


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError("%s references a different exact identity" % label)


def _required_profile_claims(
        spec, supplied, subject_identity, subject_kind, context,
        *, exact_value, seen=None, validated=None):
    if not isinstance(supplied, Mapping):
        raise ValueError("required profile claims must be a mapping")
    expected_ids = [profile_id for profile_id, _binding in spec["requirements"]]
    supplied_ids = set(supplied)
    expected_id_set = set(expected_ids)
    false_conjunction = (
        spec["composition"] == "same_subject_conjunction" and
        exact_value is False)
    if false_conjunction:
        if not supplied_ids or not supplied_ids.issubset(expected_id_set):
            raise ValueError(
                "false conjunction requires one or more registered conjuncts")
    elif supplied_ids != expected_id_set:
        raise ValueError("required profile claim set is incomplete")
    result = []
    profiles = {
        row["id"]: row for row in _ATLAS_REGISTRY["categorical_profiles"]}
    for profile_id, binding in spec["requirements"]:
        if false_conjunction and profile_id not in supplied:
            continue
        claim_identity = _claim_identity(supplied[profile_id])
        claim = _validate_claim_identity(
            claim_identity, context, seen=set(seen or ()),
            validated=validated)
        claim_assertion = claim["payload"]["assertion"]
        parent_key = claim_assertion["claim_key"]["canonical_identity"]
        parent_body = parent_key["payload"]
        parent_proposition = parent_body["proposition"]
        if (
                parent_proposition["section"] != "categorical_profiles" or
                parent_proposition["entry"]["id"] != profile_id):
            raise ValueError(
                "required profile premise proves a different profile")
        required_parent_value = False if false_conjunction else True
        if claim_assertion["value"] != {
                "schema": VALUE_SCHEMA,
                "value_profile": "proved-boolean@v1",
                "exact_value": required_parent_value,
        }:
            raise ValueError(
                "required profile premise has the wrong proved polarity")
        parent_subject = parent_body["subject"]["canonical_identity"]
        if binding == "same_exact_subject":
            _same_identity(
                subject_identity, parent_subject,
                "same-subject profile requirement")
        else:
            validator = context.parent_validator
            if not callable(validator):
                raise ValueError("exact-parent requirement has no validator")
            expected_parent_kind = profiles[profile_id]["subject_kind"]
            verdict = validator(
                _copy_exact(subject_identity),
                child_kind=subject_kind,
                parent_identity=_copy_exact(parent_subject),
                parent_kind=expected_parent_kind,
                binding=binding)
            expected = {
                "schema": PARENT_VERDICT_SCHEMA,
                "binding": binding,
                "child_kind": subject_kind,
                "child_identity": subject_identity,
                "parent_kind": expected_parent_kind,
                "parent_identity": parent_subject,
                "outcome": "VALID",
            }
            if verdict != expected:
                raise ValueError("parent validator did not establish exact lineage")
        result.append({
            "schema": REQUIRED_PROFILE_CLAIM_SCHEMA,
            "profile_id": profile_id,
            "subject_binding": binding,
            "claim": _reference(claim_identity),
        })
    return result


def _validate_claim_reference_set(
        values, context, label, *, seen=None, validated=None):
    _validate_canonical_reference_set(values, label)
    result = []
    for reference in values:
        identity = _resolve_reference(
            reference, context.claim_resolver, label,
            profile_id="scientific_claim_record")
        result.append(_validate_claim_identity(
            identity, context, seen=set(seen or ()), validated=validated))
    return result


def prepare_claim_assertion(
        claim_key_identity, exact_value, *, method_identity,
        required_profile_claims, premise_claims=(), primary_artifacts,
        context):
    validate_claim_key(claim_key_identity, context)
    key_body = claim_key_identity["payload"]
    spec = _proposition_spec(
        key_body["proposition"], key_body["subject_kind"])
    value = _exact_value(spec, exact_value)
    subject_identity = key_body["subject"]["canonical_identity"]
    requirements = _required_profile_claims(
        spec, required_profile_claims, subject_identity,
        key_body["subject_kind"], context,
        exact_value=value["exact_value"])
    premise_refs = _canonical_reference_set(
        [_claim_identity(value) for value in premise_claims],
        "premise claims")
    _validate_claim_reference_set(
        premise_refs, context, "premise claims")
    artifact_refs = _canonical_reference_set(
        primary_artifacts, "primary artifacts")
    _validate_claim_primary_artifacts(
        artifact_refs, key_body, value["exact_value"], context)
    method_ref = _reference(method_identity)
    _validate_dependency(method_ref, context, "method")
    assertion = {
        "schema": CLAIM_ASSERTION_SCHEMA,
        "claim_key": _reference(claim_key_identity),
        "value": value,
        "method": method_ref,
        "required_profile_claims": requirements,
        "premise_claims": premise_refs,
        "primary_artifacts": artifact_refs,
    }
    CI.canonical_bytes(assertion)
    return assertion


def _validate_claim_assertion(
        assertion, context, *, seen=None, validated=None):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "claim_key", "value", "method",
                "required_profile_claims", "premise_claims",
                "primary_artifacts"} or
            assertion.get("schema") != CLAIM_ASSERTION_SCHEMA):
        raise ValueError("invalid scientific claim assertion")
    key = _resolve_reference(
        assertion["claim_key"],
        {assertion["claim_key"]["id"]:
            assertion["claim_key"]["canonical_identity"]},
        "claim key", profile_id="scientific_claim_key")
    validate_claim_key(key, context)
    key_body = key["payload"]
    spec = _proposition_spec(
        key_body["proposition"], key_body["subject_kind"])
    _validate_exact_value(assertion["value"], spec)
    _validate_dependency(assertion["method"], context, "method")
    if not isinstance(assertion["required_profile_claims"], list):
        raise ValueError("required profile claims must be an array")
    supplied = {}
    for row in assertion["required_profile_claims"]:
        if (
                not isinstance(row, dict) or
                set(row) != {
                    "schema", "profile_id", "subject_binding", "claim"} or
                row.get("schema") != REQUIRED_PROFILE_CLAIM_SCHEMA or
                row["profile_id"] in supplied):
            raise ValueError("invalid required profile claim reference")
        identity = _resolve_reference(
            row["claim"], context.claim_resolver,
            "required profile claim",
            profile_id="scientific_claim_record")
        supplied[row["profile_id"]] = identity
    expected_rows = _required_profile_claims(
        spec, supplied, key_body["subject"]["canonical_identity"],
        key_body["subject_kind"], context,
        exact_value=assertion["value"]["exact_value"], seen=seen,
        validated=validated)
    if assertion["required_profile_claims"] != expected_rows:
        raise ValueError("required profile claims are not canonical")
    _validate_claim_reference_set(
        assertion["premise_claims"], context, "premise claims", seen=seen,
        validated=validated)
    _validate_claim_primary_artifacts(
        assertion["primary_artifacts"], key_body,
        assertion["value"]["exact_value"], context)
    validator_key = (
        key_body["proposition"]["section"],
        key_body["proposition"]["entry"]["id"],
    )
    validator = (
        context.proposition_validators.get(validator_key)
        if isinstance(context.proposition_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("proposition has no supplied proposal validator")
    verdict = validator(_copy_exact(assertion))
    expected = {
        "schema": PROPOSITION_VERDICT_SCHEMA,
        "section": validator_key[0],
        "proposition_id": validator_key[1],
        "outcome": "VALID",
        "validated_assertion": assertion,
    }
    if verdict != expected:
        raise ValueError("proposition validator did not establish the claim")
    CI.canonical_bytes(assertion)
    return assertion


def mint_claim_record(
        assertion, assurance_bundle, *, augments=(), supersedes=(), context):
    _validate_claim_assertion(assertion, context)
    assurance_identity = _assurance_bundle_identity(assurance_bundle)
    _validate_assurance_bundle_identity(
        assurance_identity, assertion, context, assertion_validated=True)
    body = {
        "schema": CLAIM_BODY_SCHEMA,
        "assertion": _copy_exact(assertion),
        "assurance_bundle": _reference(assurance_identity),
        "augments": _canonical_reference_set(
            [_claim_identity(value) for value in augments],
            "augmented claims"),
        "supersedes": _canonical_reference_set(
            [_claim_identity(value) for value in supersedes],
            "superseded claims"),
    }
    identity = _mint("scientific_claim_record", body)
    document = _document(CLAIM_SCHEMA, "claim_id", identity)
    return validate_claim_record(document, context)


def _validate_claim_identity(
        identity, context, *, seen=None, validated=None):
    _validate_profile_identity("scientific_claim_record", identity)
    if seen is None:
        seen = set()
    if validated is None:
        validated = {}
    if identity["id"] in seen:
        raise ProposalRecordConflict("claim dependency graph contains a cycle")
    exact_identity_bytes = CI.canonical_bytes(identity)
    prior_bytes = validated.get(identity["id"])
    if prior_bytes is not None:
        if prior_bytes != exact_identity_bytes:
            raise CI.IdentityCollisionError(
                "one claim address names unequal complete identities")
        return identity
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "assertion", "assurance_bundle", "augments",
                "supersedes"} or
            body.get("schema") != CLAIM_BODY_SCHEMA):
        raise ValueError("invalid scientific claim-record body")
    _validate_claim_assertion(
        body["assertion"], context, seen=seen, validated=validated)
    assurance_identity = _resolve_reference(
        body["assurance_bundle"], {
            body["assurance_bundle"]["id"]:
                body["assurance_bundle"]["canonical_identity"]},
        "claim assurance bundle", profile_id="scientific_assurance_bundle")
    _validate_assurance_bundle_identity(
        assurance_identity, body["assertion"], context,
        assertion_validated=True)
    augmented = {CI.canonical_json(row) for row in body["augments"]}
    superseded = {CI.canonical_json(row) for row in body["supersedes"]}
    if augmented & superseded:
        raise ValueError("one prior claim cannot be both augmented and superseded")
    current_key = body["assertion"]["claim_key"]["canonical_identity"]
    current_value = body["assertion"]["value"]
    for field, require_same_value in (("augments", True), ("supersedes", False)):
        prior_claims = _validate_claim_reference_set(
            body[field], context, field, seen=seen, validated=validated)
        for prior in prior_claims:
            prior_assertion = prior["payload"]["assertion"]
            _same_identity(
                current_key,
                prior_assertion["claim_key"]["canonical_identity"],
                field)
            if require_same_value and prior_assertion["value"] != current_value:
                raise ValueError("augmentation changed the exact claim value")
    CI.canonical_bytes(body)
    seen.remove(identity["id"])
    validated[identity["id"]] = exact_identity_bytes
    return identity


def validate_claim_record(document, context):
    identity = _validate_document(
        document, CLAIM_SCHEMA, "claim_id", "scientific_claim_record")
    _validate_claim_identity(identity, context)
    return document


def prepare_attempt_assertion(
        claim_key_identity, outcome, *, method_identity,
        primary_artifacts, operational_controls, details, context):
    validate_claim_key(claim_key_identity, context, allow_not_applicable=True)
    if outcome not in _ATTEMPT_OUTCOMES:
        raise ValueError("invalid operational attempt outcome")
    method_ref = _reference(method_identity)
    _validate_dependency(method_ref, context, "method")
    artifacts = _canonical_reference_set(
        primary_artifacts, "attempt primary artifacts")
    for reference in artifacts:
        _validate_dependency(reference, context, "primary_artifact")
    CI.canonical_bytes(operational_controls)
    CI.canonical_bytes(details)
    assertion = {
        "schema": ATTEMPT_ASSERTION_SCHEMA,
        "claim_key": _reference(claim_key_identity),
        "method": method_ref,
        "primary_artifacts": artifacts,
        "operational_controls": _copy_exact(operational_controls),
        "outcome": outcome,
        "details": _copy_exact(details),
    }
    CI.canonical_bytes(assertion)
    return assertion


def _validate_attempt_assertion(assertion, context):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "claim_key", "method", "primary_artifacts",
                "operational_controls", "outcome", "details"} or
            assertion.get("schema") != ATTEMPT_ASSERTION_SCHEMA or
            assertion.get("outcome") not in _ATTEMPT_OUTCOMES):
        raise ValueError("invalid scientific attempt assertion")
    key = assertion["claim_key"]["canonical_identity"]
    K2.validate_identity_reference(assertion["claim_key"])
    validate_claim_key(key, context, allow_not_applicable=True)
    _validate_dependency(assertion["method"], context, "method")
    _validate_canonical_reference_set(
        assertion["primary_artifacts"], "attempt primary artifacts")
    for reference in assertion["primary_artifacts"]:
        _validate_dependency(reference, context, "primary_artifact")
    CI.canonical_bytes(assertion["operational_controls"])
    CI.canonical_bytes(assertion["details"])
    return assertion


def mint_attempt_record(assertion, assurance_bundle, *, context):
    _validate_attempt_assertion(assertion, context)
    assurance_identity = _assurance_bundle_identity(assurance_bundle)
    _validate_assurance_bundle_identity(
        assurance_identity, assertion, context, assertion_validated=True)
    body = {
        "schema": ATTEMPT_BODY_SCHEMA,
        "assertion": _copy_exact(assertion),
        "assurance_bundle": _reference(assurance_identity),
    }
    identity = _mint("scientific_attempt_record", body)
    document = _document(ATTEMPT_SCHEMA, "attempt_id", identity)
    return validate_attempt_record(document, context)


def _validate_attempt_identity(identity, context):
    _validate_profile_identity("scientific_attempt_record", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {"schema", "assertion", "assurance_bundle"} or
            body.get("schema") != ATTEMPT_BODY_SCHEMA):
        raise ValueError("invalid scientific attempt-record body")
    _validate_attempt_assertion(body["assertion"], context)
    assurance_identity = _resolve_reference(
        body["assurance_bundle"], {
            body["assurance_bundle"]["id"]:
                body["assurance_bundle"]["canonical_identity"]},
        "attempt assurance bundle", profile_id="scientific_assurance_bundle")
    _validate_assurance_bundle_identity(
        assurance_identity, body["assertion"], context,
        assertion_validated=True)
    CI.canonical_bytes(body)
    return identity


def validate_attempt_record(document, context):
    identity = _validate_document(
        document, ATTEMPT_SCHEMA, "attempt_id", "scientific_attempt_record")
    _validate_attempt_identity(identity, context)
    return document


def prepare_assessment_assertion(
        claim_key_identity, outcome, *, method_identity,
        attempts=(), details, context):
    if outcome not in _ASSESSMENT_OUTCOMES:
        raise ValueError("invalid scientific assessment outcome")
    allow_not_applicable = outcome == "NOT_APPLICABLE"
    validate_claim_key(
        claim_key_identity, context,
        allow_not_applicable=allow_not_applicable)
    method_ref = _reference(method_identity)
    _validate_dependency(method_ref, context, "method")
    attempt_refs = _canonical_reference_set(
        [_attempt_identity(value) for value in attempts],
        "assessment attempts")
    for reference in attempt_refs:
        attempt = _resolve_reference(
            reference, context.attempt_resolver, "assessment attempt",
            profile_id="scientific_attempt_record")
        _validate_attempt_identity(attempt, context)
        _same_identity(
            claim_key_identity,
            attempt["payload"]["assertion"]["claim_key"]["canonical_identity"],
            "assessment attempt")
    CI.canonical_bytes(details)
    assertion = {
        "schema": ASSESSMENT_ASSERTION_SCHEMA,
        "claim_key": _reference(claim_key_identity),
        "outcome": outcome,
        "method": method_ref,
        "attempts": attempt_refs,
        "details": _copy_exact(details),
    }
    CI.canonical_bytes(assertion)
    return assertion


def _validate_assessment_assertion(assertion, context):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "claim_key", "outcome", "method", "attempts",
                "details"} or
            assertion.get("schema") != ASSESSMENT_ASSERTION_SCHEMA or
            assertion.get("outcome") not in _ASSESSMENT_OUTCOMES):
        raise ValueError("invalid scientific assessment assertion")
    key = assertion["claim_key"]["canonical_identity"]
    K2.validate_identity_reference(assertion["claim_key"])
    validate_claim_key(
        key, context,
        allow_not_applicable=assertion["outcome"] == "NOT_APPLICABLE")
    _validate_dependency(assertion["method"], context, "method")
    _validate_canonical_reference_set(assertion["attempts"], "assessment attempts")
    for reference in assertion["attempts"]:
        attempt = _resolve_reference(
            reference, context.attempt_resolver, "assessment attempt",
            profile_id="scientific_attempt_record")
        _validate_attempt_identity(attempt, context)
        _same_identity(
            key,
            attempt["payload"]["assertion"]["claim_key"]["canonical_identity"],
            "assessment attempt")
    validator_key = (
        key["payload"]["proposition"]["section"],
        key["payload"]["proposition"]["entry"]["id"],
        assertion["outcome"],
    )
    validator = (
        context.assessment_validators.get(validator_key)
        if isinstance(context.assessment_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("assessment has no supplied proposal validator")
    verdict = validator(_copy_exact(assertion))
    expected = {
        "schema": ASSESSMENT_VERDICT_SCHEMA,
        "section": validator_key[0],
        "proposition_id": validator_key[1],
        "assessment_outcome": validator_key[2],
        "outcome": "VALID",
        "validated_assertion": assertion,
    }
    if verdict != expected:
        raise ValueError("assessment validator did not establish the outcome")
    CI.canonical_bytes(assertion["details"])
    return assertion


def mint_assessment_record(
        assertion, assurance_bundle, *, supersedes=(), context):
    _validate_assessment_assertion(assertion, context)
    assurance_identity = _assurance_bundle_identity(assurance_bundle)
    _validate_assurance_bundle_identity(
        assurance_identity, assertion, context, assertion_validated=True)
    body = {
        "schema": ASSESSMENT_BODY_SCHEMA,
        "assertion": _copy_exact(assertion),
        "assurance_bundle": _reference(assurance_identity),
        "supersedes": _canonical_reference_set(
            [_assessment_identity(value) for value in supersedes],
            "superseded assessments"),
    }
    identity = _mint("scientific_assessment_record", body)
    document = _document(ASSESSMENT_SCHEMA, "assessment_id", identity)
    return validate_assessment_record(document, context)


def _validate_assessment_identity(identity, context, *, seen=None):
    _validate_profile_identity("scientific_assessment_record", identity)
    if seen is None:
        seen = set()
    if identity["id"] in seen:
        raise ProposalRecordConflict("assessment supersession contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "assertion", "assurance_bundle", "supersedes"} or
            body.get("schema") != ASSESSMENT_BODY_SCHEMA):
        raise ValueError("invalid scientific assessment-record body")
    _validate_assessment_assertion(body["assertion"], context)
    assurance_identity = _resolve_reference(
        body["assurance_bundle"], {
            body["assurance_bundle"]["id"]:
                body["assurance_bundle"]["canonical_identity"]},
        "assessment assurance bundle",
        profile_id="scientific_assurance_bundle")
    _validate_assurance_bundle_identity(
        assurance_identity, body["assertion"], context,
        assertion_validated=True)
    _validate_canonical_reference_set(body["supersedes"], "superseded assessments")
    current_key = body["assertion"]["claim_key"]["canonical_identity"]
    for reference in body["supersedes"]:
        prior = _resolve_reference(
            reference, context.assessment_resolver,
            "superseded assessment",
            profile_id="scientific_assessment_record")
        _validate_assessment_identity(prior, context, seen=seen)
        _same_identity(
            current_key,
            prior["payload"]["assertion"]["claim_key"]["canonical_identity"],
            "superseded assessment")
    CI.canonical_bytes(body)
    seen.remove(identity["id"])
    return identity


def validate_assessment_record(document, context):
    identity = _validate_document(
        document, ASSESSMENT_SCHEMA, "assessment_id",
        "scientific_assessment_record")
    _validate_assessment_identity(identity, context)
    return document


def validate_claim_set(documents, context):
    """Check a supplied proposal set; this is not admission or current validity."""
    if not isinstance(documents, (list, tuple)) or not documents:
        raise ValueError("claim set must be nonempty")
    identities = []
    for document in documents:
        identities.append(_validate_document(
            document, CLAIM_SCHEMA, "claim_id", "scientific_claim_record"))
    resolver = {}
    for identity in identities:
        if identity["id"] in resolver:
            if not CI.compare_identity_for_write(resolver[identity["id"]], identity):
                raise ProposalRecordConflict("claim ID collision")
            raise ValueError("claim set contains a duplicate record")
        resolver[identity["id"]] = identity
    closed_context = replace(context, claim_resolver=resolver)
    for identity in identities:
        _validate_claim_identity(identity, closed_context)

    grouped = {}
    for identity in identities:
        assertion = identity["payload"]["assertion"]
        key = assertion["claim_key"]["canonical_identity"]
        key_bytes = CI.canonical_bytes(key)
        grouped.setdefault(key_bytes, []).append(identity)
    equal_value_multi_record_groups = []
    for claims in grouped.values():
        values = {
            CI.canonical_json(identity["payload"]["assertion"]["value"])
            for identity in claims
        }
        if len(values) > 1:
            raise ProposalRecordConflict(
                "exclusive exact values disagree under one complete claim key")
        if len(claims) > 1:
            equal_value_multi_record_groups.append(claims)
    return {
        "schema": "proposal-claim-set-mechanism-check@v1",
        "claim_count": len(identities),
        "claim_key_count": len(grouped),
        "equal_value_multi_record_group_count": len(
            equal_value_multi_record_groups),
        "equal_value_multi_record_count": sum(
            len(claims) for claims in equal_value_multi_record_groups),
        "nominal_supersession_invalidates_claims": False,
        "admission_or_current_validity_established": False,
        "product_authority": False,
    }


def registered_domains():
    return {
        profile_id: row["domain"]
        for profile_id, row in _IDENTITY_PROFILES.items()
    }
