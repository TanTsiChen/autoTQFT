"""Proposal-only immutable MC-4 claim, assessment, and attempt records.

This module implements a mechanism boundary, not scientific admission.  It
separates logical claim keys (CK), proved-value claim records (CL), epistemic
assessments (AS), operational attempts (AT), and exact replay results (ER).
Every dependency uses a complete canonical identity envelope.  Callers supply
proposal-context subject, proposition, dependency, parser, and replay
callbacks; they are not a released/content-bound validator registry.  The
proposal registry itself has no verdict, writer, KB, or product authority.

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
import canonical_identity as CI
import kb_identity_v2 as K2


CLAIM_KEY_BODY_SCHEMA = "scientific-claim-key-body@v1"
CLAIM_SCHEMA = "scientific-claim-record@v1"
CLAIM_BODY_SCHEMA = "scientific-claim-record-body@v1"
CLAIM_ASSERTION_SCHEMA = "scientific-claim-assertion@v1"
ASSESSMENT_SCHEMA = "scientific-assessment-record@v1"
ASSESSMENT_BODY_SCHEMA = "scientific-assessment-record-body@v1"
ASSESSMENT_ASSERTION_SCHEMA = "scientific-assessment-assertion@v1"
ATTEMPT_SCHEMA = "scientific-attempt-record@v1"
ATTEMPT_BODY_SCHEMA = "scientific-attempt-record-body@v1"
ATTEMPT_ASSERTION_SCHEMA = "scientific-attempt-assertion@v1"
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

_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))(?!.*\\)(?!.*\/$)[^\x00]+$")
_ABSOLUTE_PATH_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:/")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")

_CONTRACT_REGISTRY, _CONTRACT_RAW = CONTRACTS.load_registry(
    expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ATLAS_REGISTRY, _ATLAS_RAW = ATLAS.load_registry()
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
            "categorical_profiles", "core_predicates", "core_data"}:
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
    elif section == "core_predicates":
        applicable = entry["subject_kind"] == subject_kind
        requirements = tuple(
            (profile_id, "same_exact_subject")
            for profile_id in entry["requires_profiles"])
        value_profile = entry["value_profile"]
    else:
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
    if not applicable and not allow_not_applicable:
        raise ValueError("proposition is not applicable to the exact subject kind")
    return {
        "applicable": applicable,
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
            "record requires exactly one intended assurance-bundle reference")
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


def _validate_replay_result(identity, assertion, context):
    _validate_profile_identity("scientific_evidence_replay_result", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {"schema", "evidence_reference", "verdict"} or
            body.get("schema") != EVIDENCE_REPLAY_BODY_SCHEMA):
        raise ValueError("invalid evidence replay-result body")
    _validate_evidence_reference(body["evidence_reference"])
    expected = _replay_evidence(
        body["evidence_reference"], assertion, context)
    if not CI.compare_identity_for_write(identity, expected):
        raise ValueError("stored evidence replay result differs from fresh replay")
    return identity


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
    if not CI.compare_identity_for_write(left, right):
        raise ValueError("%s references a different exact identity" % label)


def _required_profile_claims(
        spec, supplied, subject_identity, subject_kind, context,
        *, seen=None):
    if not isinstance(supplied, Mapping):
        raise ValueError("required profile claims must be a mapping")
    expected_ids = [profile_id for profile_id, _binding in spec["requirements"]]
    if set(supplied) != set(expected_ids):
        raise ValueError("required profile claim set is incomplete")
    result = []
    profiles = {
        row["id"]: row for row in _ATLAS_REGISTRY["categorical_profiles"]}
    for profile_id, binding in spec["requirements"]:
        claim_identity = _claim_identity(supplied[profile_id])
        claim = _validate_claim_identity(
            claim_identity, context, seen=set(seen or ()))
        claim_assertion = claim["payload"]["assertion"]
        parent_key = claim_assertion["claim_key"]["canonical_identity"]
        parent_body = parent_key["payload"]
        parent_proposition = parent_body["proposition"]
        if (
                parent_proposition["section"] != "categorical_profiles" or
                parent_proposition["entry"]["id"] != profile_id or
                claim_assertion["value"] != {
                    "schema": VALUE_SCHEMA,
                    "value_profile": "proved-boolean@v1",
                    "exact_value": True,
                }):
            raise ValueError("required profile premise is not a proved profile")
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


def _validate_claim_reference_set(values, context, label, *, seen=None):
    _validate_canonical_reference_set(values, label)
    result = []
    for reference in values:
        identity = _resolve_reference(
            reference, context.claim_resolver, label,
            profile_id="scientific_claim_record")
        result.append(_validate_claim_identity(
            identity, context, seen=set(seen or ())))
    return result


def prepare_claim_assertion(
        claim_key_identity, exact_value, *, method_identity,
        required_profile_claims, premise_claims=(), primary_artifacts,
        context):
    validate_claim_key(claim_key_identity, context)
    key_body = claim_key_identity["payload"]
    spec = _proposition_spec(
        key_body["proposition"], key_body["subject_kind"])
    subject_identity = key_body["subject"]["canonical_identity"]
    requirements = _required_profile_claims(
        spec, required_profile_claims, subject_identity,
        key_body["subject_kind"], context)
    premise_refs = _canonical_reference_set(
        [_claim_identity(value) for value in premise_claims],
        "premise claims")
    _validate_claim_reference_set(
        premise_refs, context, "premise claims")
    artifact_refs = _canonical_reference_set(
        primary_artifacts, "primary artifacts")
    for reference in artifact_refs:
        _validate_dependency(reference, context, "primary_artifact")
    method_ref = _reference(method_identity)
    _validate_dependency(method_ref, context, "method")
    assertion = {
        "schema": CLAIM_ASSERTION_SCHEMA,
        "claim_key": _reference(claim_key_identity),
        "value": _exact_value(spec, exact_value),
        "method": method_ref,
        "required_profile_claims": requirements,
        "premise_claims": premise_refs,
        "primary_artifacts": artifact_refs,
    }
    CI.canonical_bytes(assertion)
    return assertion


def _validate_claim_assertion(assertion, context, *, seen=None):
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
        key_body["subject_kind"], context, seen=seen)
    if assertion["required_profile_claims"] != expected_rows:
        raise ValueError("required profile claims are not canonical")
    _validate_claim_reference_set(
        assertion["premise_claims"], context, "premise claims", seen=seen)
    _validate_canonical_reference_set(
        assertion["primary_artifacts"], "primary artifacts")
    for reference in assertion["primary_artifacts"]:
        _validate_dependency(reference, context, "primary_artifact")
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
        assertion, evidence, *, augments=(), supersedes=(), context):
    _validate_claim_assertion(assertion, context)
    evidence_set = _canonical_evidence_set(evidence)
    _validate_evidence_outcome(evidence_set, "PROVED_EXACT_VALUE")
    body = {
        "schema": CLAIM_BODY_SCHEMA,
        "assertion": _copy_exact(assertion),
        "evidence": evidence_set,
        "replay_results": _replay_evidence_set(
            evidence_set, assertion, context),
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


def _validate_claim_identity(identity, context, *, seen=None):
    _validate_profile_identity("scientific_claim_record", identity)
    if seen is None:
        seen = set()
    if identity["id"] in seen:
        raise ProposalRecordConflict("claim dependency graph contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "assertion", "evidence", "replay_results",
                "augments", "supersedes"} or
            body.get("schema") != CLAIM_BODY_SCHEMA):
        raise ValueError("invalid scientific claim-record body")
    _validate_claim_assertion(body["assertion"], context, seen=seen)
    _validate_canonical_evidence_set(body["evidence"])
    _validate_evidence_outcome(body["evidence"], "PROVED_EXACT_VALUE")
    _validate_canonical_reference_set(
        body["replay_results"], "evidence replay results")
    expected_replays = _replay_evidence_set(
        body["evidence"], body["assertion"], context)
    if body["replay_results"] != expected_replays:
        raise ValueError("claim replay-result set differs from fresh replay")
    for reference in body["replay_results"]:
        replay = _resolve_reference(
            reference,
            {reference["id"]: reference["canonical_identity"]},
            "evidence replay result",
            profile_id="scientific_evidence_replay_result")
        _validate_replay_result(replay, body["assertion"], context)
    augmented = {CI.canonical_json(row) for row in body["augments"]}
    superseded = {CI.canonical_json(row) for row in body["supersedes"]}
    if augmented & superseded:
        raise ValueError("one prior claim cannot be both augmented and superseded")
    current_key = body["assertion"]["claim_key"]["canonical_identity"]
    current_value = body["assertion"]["value"]
    for field, require_same_value in (("augments", True), ("supersedes", False)):
        prior_claims = _validate_claim_reference_set(
            body[field], context, field, seen=seen)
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


def mint_attempt_record(assertion, evidence, *, context):
    _validate_attempt_assertion(assertion, context)
    evidence_set = _canonical_evidence_set(evidence)
    _validate_evidence_outcome(evidence_set, assertion["outcome"])
    body = {
        "schema": ATTEMPT_BODY_SCHEMA,
        "assertion": _copy_exact(assertion),
        "evidence": evidence_set,
        "replay_results": _replay_evidence_set(
            evidence_set, assertion, context),
    }
    identity = _mint("scientific_attempt_record", body)
    document = _document(ATTEMPT_SCHEMA, "attempt_id", identity)
    return validate_attempt_record(document, context)


def _validate_attempt_identity(identity, context):
    _validate_profile_identity("scientific_attempt_record", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {"schema", "assertion", "evidence", "replay_results"} or
            body.get("schema") != ATTEMPT_BODY_SCHEMA):
        raise ValueError("invalid scientific attempt-record body")
    _validate_attempt_assertion(body["assertion"], context)
    _validate_canonical_evidence_set(body["evidence"])
    _validate_evidence_outcome(
        body["evidence"], body["assertion"]["outcome"])
    if body["replay_results"] != _replay_evidence_set(
            body["evidence"], body["assertion"], context):
        raise ValueError("attempt replay-result set differs from fresh replay")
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
        assertion, evidence, *, supersedes=(), context):
    _validate_assessment_assertion(assertion, context)
    evidence_set = _canonical_evidence_set(evidence)
    _validate_evidence_outcome(evidence_set, assertion["outcome"])
    body = {
        "schema": ASSESSMENT_BODY_SCHEMA,
        "assertion": _copy_exact(assertion),
        "evidence": evidence_set,
        "replay_results": _replay_evidence_set(
            evidence_set, assertion, context),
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
                "schema", "assertion", "evidence", "replay_results",
                "supersedes"} or
            body.get("schema") != ASSESSMENT_BODY_SCHEMA):
        raise ValueError("invalid scientific assessment-record body")
    _validate_assessment_assertion(body["assertion"], context)
    _validate_canonical_evidence_set(body["evidence"])
    _validate_evidence_outcome(
        body["evidence"], body["assertion"]["outcome"])
    if body["replay_results"] != _replay_evidence_set(
            body["evidence"], body["assertion"], context):
        raise ValueError("assessment replay-result set differs from fresh replay")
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
