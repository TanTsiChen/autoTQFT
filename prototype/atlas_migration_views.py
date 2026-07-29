"""Proposal-only MC-6 legacy disposition and public-query mechanism.

ADR 0030 reuses ADR 0023's all-root migration universe.  It does not permit a
second, hand-selected legacy inventory.  This module adds three orthogonal
layers over that universe:

* every universe item is classified as one identity occurrence or one
  semantic occurrence and receives one immutable reviewed disposition;
* one manifest accounts for every occurrence exactly once, without allowing a
  migration disposition or successor reference to establish current product
  authority; and
* one independently scoped public snapshot separates current admitted
  records, historical assertions, nonterminal assessments, and the validation
  annex.  Historical and annex material is never an input to the current
  projection.

The optional count report is restricted to an explicitly enumerated finite
subject domain.  Proved false requires current admitted support; absence is
represented as UNKNOWN, never as false.

Every callback below is proposal-only.  The module does not migrate real
roots, admit claims, mutate the product, release a query API, or certify
genesis.  Those steps require released content-bound components and real-root
replay under ADRs 0023 and 0030.
"""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

import atlas_migration_policy_registry as POLICY
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
import kb_identity_v2 as K2
import migration_universe as UNIVERSE


OCCURRENCE_DISPOSITION_SCHEMA = "migration-occurrence-disposition@v1"
OCCURRENCE_DISPOSITION_BODY_SCHEMA = (
    "migration-occurrence-disposition-body@v1")
OCCURRENCE_KIND_VERDICT_SCHEMA = "migration-occurrence-kind-verdict@v1"
DISPOSITION_VERDICT_SCHEMA = "migration-occurrence-disposition-verdict@v1"

DISPOSITION_MANIFEST_SCHEMA = "migration-disposition-manifest@v1"
DISPOSITION_MANIFEST_BODY_SCHEMA = "migration-disposition-manifest-body@v1"

QUERY_SCOPE_SCHEMA = "scientific-public-query-scope@v1"
QUERY_SCOPE_BODY_SCHEMA = "scientific-public-query-scope-body@v1"
QUERY_SCOPE_VERDICT_SCHEMA = "scientific-public-query-scope-verdict@v1"
PUBLIC_RECORD_SELECTION_SCHEMA = "scientific-public-record-selection@v1"
PUBLIC_RECORD_VERDICT_SCHEMA = "scientific-public-record-verdict@v1"

VIEW_SNAPSHOT_SCHEMA = "scientific-public-view-snapshot@v1"
VIEW_SNAPSHOT_BODY_SCHEMA = "scientific-public-view-snapshot-body@v1"
PUBLIC_VIEW_ENTRY_SCHEMA = "scientific-public-view-entry@v1"

COUNT_REPORT_SCHEMA = "scientific-public-count-report@v1"
COUNT_REPORT_BODY_SCHEMA = "scientific-public-count-report-body@v1"
COUNT_VERDICT_SCHEMA = "scientific-public-count-verdict@v1"
SUBJECT_STATE_SCHEMA = "scientific-public-subject-state@v1"

_ACTIVATION = "proposal-only"
_NAME = re.compile(r"^[a-z][a-z0-9._@/-]*$")

_POLICY_REGISTRY, _POLICY_RAW = POLICY.load_registry(
    expected_semantic_sha256=POLICY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


def _freeze_policy(value):
    if isinstance(value, dict):
        return MappingProxyType({
            key: _freeze_policy(item) for key, item in value.items()
        })
    if isinstance(value, list):
        return tuple(_freeze_policy(item) for item in value)
    return value


def _policy_index(section):
    return MappingProxyType({
        row["id"]: _freeze_policy(row)
        for row in _POLICY_REGISTRY[section]
    })


def _registered_policy(index, profile_id, label):
    try:
        return index[profile_id]
    except KeyError as exc:
        raise ValueError(
            "unregistered migration/query %s" % label) from exc


_OCCURRENCE_CLASSIFIER_POLICY = _policy_index(
    "occurrence_classifier_profiles")
_DISPOSITION_VALIDATOR_POLICY = _policy_index(
    "disposition_validator_profiles")
_PUBLIC_RECORD_VALIDATOR_POLICY = _policy_index(
    "public_record_validator_profiles")
_QUERY_SCOPE_POLICY = _policy_index("query_scope_profiles")
_COUNT_POLICY = _policy_index("count_profiles")
OCCURRENCE_KINDS = frozenset(
    kind
    for profile in _POLICY_REGISTRY["occurrence_classifier_profiles"]
    for kind in profile["occurrence_kinds"])
_IDENTITY_DISPOSITION_POLICY = MappingProxyType({
    row["id"]: _freeze_policy(row)
    for row in _POLICY_REGISTRY["identity_dispositions"]
})
_SEMANTIC_DISPOSITION_POLICY = MappingProxyType({
    row["id"]: _freeze_policy(row)
    for row in _POLICY_REGISTRY["semantic_dispositions"]
})
IDENTITY_DISPOSITIONS = frozenset(_IDENTITY_DISPOSITION_POLICY)
SEMANTIC_DISPOSITIONS = frozenset(_SEMANTIC_DISPOSITION_POLICY)
PUBLIC_VIEWS = tuple(row["id"] for row in _POLICY_REGISTRY["public_views"])
_DEFAULT_VIEW = next(
    row["id"] for row in _POLICY_REGISTRY["public_views"]
    if row["default"])

_PROFILE_SPECS = MappingProxyType({
    "migration_disposition_manifest": {
        "object_kind": "migration_disposition_manifest",
        "identity_profile": "migration-disposition-manifest-body@v1",
        "equivalence_ruleset":
            "exact-all-occurrence-disposition-manifest-equality@v1",
    },
    "migration_occurrence_disposition": {
        "object_kind": "migration_occurrence_disposition",
        "identity_profile": "migration-occurrence-disposition-body@v1",
        "equivalence_ruleset":
            "exact-reviewed-occurrence-disposition-body-equality@v1",
    },
    "scientific_public_count_report": {
        "object_kind": "scientific_public_count_report",
        "identity_profile": "scientific-public-count-report-body@v1",
        "equivalence_ruleset":
            "exact-snapshot-domain-qualified-count-report-equality@v1",
    },
    "scientific_public_query_scope": {
        "object_kind": "scientific_public_query_scope",
        "identity_profile": "scientific-public-query-scope-body@v1",
        "equivalence_ruleset":
            "exact-independent-public-record-scope-equality@v1",
    },
    "scientific_public_view_snapshot": {
        "object_kind": "scientific_public_view_snapshot",
        "identity_profile": "scientific-public-view-snapshot-body@v1",
        "equivalence_ruleset":
            "exact-four-way-public-view-snapshot-equality@v1",
    },
})

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_PROFILES = MappingProxyType({
    profile_id: IDENTITY.resolve_profile(
        _IDENTITY_REGISTRY,
        expected_registry_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
        **profile)
    for profile_id, profile in _PROFILE_SPECS.items()
})
_DOCUMENT_SPECS = MappingProxyType({
    "migration_disposition_manifest": (
        DISPOSITION_MANIFEST_SCHEMA, "disposition_manifest_id"),
    "migration_occurrence_disposition": (
        OCCURRENCE_DISPOSITION_SCHEMA, "disposition_id"),
    "scientific_public_count_report": (
        COUNT_REPORT_SCHEMA, "count_report_id"),
    "scientific_public_query_scope": (
        QUERY_SCOPE_SCHEMA, "query_scope_id"),
    "scientific_public_view_snapshot": (
        VIEW_SNAPSHOT_SCHEMA, "view_snapshot_id"),
})


@dataclass(frozen=True)
class ValidationContext:
    """Runtime-only exact resolvers and proposal validators."""

    occurrence_classifier_component_resolver: object = None
    occurrence_kind_resolvers: object = None
    disposition_component_resolver: object = None
    disposition_validators: object = None
    migration_manifest_resolver: object = None
    disposition_resolver: object = None
    disposition_manifest_resolver: object = None
    reference_resolver: object = None
    query_scope_component_resolver: object = None
    query_scope_validators: object = None
    query_scope_resolver: object = None
    public_record_component_resolver: object = None
    public_record_validators: object = None
    view_snapshot_resolver: object = None
    count_component_resolver: object = None
    count_validators: object = None
    root_resolver: object = None
    scanner_registry: object = None


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _name(value, label):
    if not isinstance(value, str) or not _NAME.fullmatch(value):
        raise ValueError("invalid %s" % label)
    return value


def _profile(profile_id):
    try:
        return _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError("unknown migration/query identity profile") from exc


def _mint(profile_id, body):
    profile = _profile(profile_id)
    return CI.mint_identity(profile["domain"], profile["namespace"], body)


def _validate_profile_identity(profile_id, identity):
    profile = _profile(profile_id)
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    if (
            identity["canonicalizer"] != profile["canonicalizer"] or
            identity["digest_algorithm"] != profile["digest_algorithm"]):
        raise ValueError("migration/query identity differs from its profile")
    return identity


def _document(profile_id, identity):
    schema, address = _DOCUMENT_SPECS[profile_id]
    return {
        "schema": schema,
        address: identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validate_document(document, profile_id):
    schema, address = _DOCUMENT_SPECS[profile_id]
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", address, "canonical_identity"} or
            document.get("schema") != schema or
            not isinstance(document.get(address), str)):
        raise ValueError("invalid %s document" % schema)
    identity = _validate_profile_identity(
        profile_id, document["canonical_identity"])
    if document[address] != identity["id"]:
        raise ValueError("migration/query address differs from its identity")
    return identity


def _identity_from_value(value, profile_id):
    schema, _address = _DOCUMENT_SPECS[profile_id]
    if isinstance(value, dict) and value.get("schema") == schema:
        return _validate_document(value, profile_id)
    return _validate_profile_identity(profile_id, value)


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    try:
        same = CI.compare_identity_for_write(left, right)
    except CI.IdentityCollisionError as exc:
        raise CI.IdentityCollisionError(
            "%s address names unequal complete identities" % label) from exc
    if not same or left["id"] != right["id"]:
        raise ValueError("%s identities differ" % label)
    return left


def _resolver_value(resolver, item_id, label):
    if resolver is None:
        raise ValueError("%s has no closed resolver" % label)
    try:
        return resolver(item_id) if callable(resolver) else resolver[item_id]
    except (KeyError, TypeError) as exc:
        raise ValueError("%s does not resolve in the closed set" % label) from exc


def _resolved_reference(reference, resolver, label, *, profile_id=None):
    K2.validate_identity_reference(reference)
    embedded = reference["canonical_identity"]
    resolved = _resolver_value(resolver, embedded["id"], label)
    if profile_id is not None:
        schema, _address = _DOCUMENT_SPECS[profile_id]
        if isinstance(resolved, dict) and resolved.get("schema") == schema:
            resolved = _validate_document(resolved, profile_id)
    CI.validate_identity(resolved)
    _same_identity(embedded, resolved, label)
    if profile_id is not None:
        _validate_profile_identity(profile_id, embedded)
    return embedded


def _canonical_references(values, label, *, allow_empty=True):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    by_id = {}
    for value in values:
        identity = value.get("canonical_identity") if (
            isinstance(value, dict) and
            value.get("schema") == K2.IDENTITY_REFERENCE_SCHEMA) else value
        CI.validate_identity(identity)
        prior = by_id.get(identity["id"])
        if prior is not None:
            _same_identity(prior, identity, label)
            raise ValueError("%s contains a duplicate identity" % label)
        by_id[identity["id"]] = identity
    if not allow_empty and not by_id:
        raise ValueError("%s must not be empty" % label)
    return [_reference(by_id[item_id]) for item_id in sorted(by_id)]


def _validate_canonical_references(values, label, *, allow_empty=True):
    canonical = _canonical_references(
        values, label, allow_empty=allow_empty)
    if canonical != values:
        raise ValueError("%s is not a canonical identity-reference set" % label)
    return values


def _resolve_universe(document, context):
    K2.validate_identity_reference(document)
    embedded = document["canonical_identity"]
    resolved = _resolver_value(
        context.migration_manifest_resolver,
        embedded["id"],
        "migration-universe manifest")
    if isinstance(resolved, dict) and resolved.get("schema") == UNIVERSE.MANIFEST_SCHEMA:
        manifest = resolved
        identity = manifest.get("canonical_identity")
    else:
        CI.validate_identity(resolved)
        identity = resolved
        manifest = {
            "schema": UNIVERSE.MANIFEST_SCHEMA,
            "manifest_id": identity["id"],
            "canonical_identity": identity,
        }
    _same_identity(embedded, identity, "migration-universe manifest")
    replay = context.root_resolver is not None or context.scanner_registry is not None
    if replay and (
            context.root_resolver is None or context.scanner_registry is None):
        raise ValueError(
            "migration-universe replay requires both roots and scanners")
    UNIVERSE.validate_manifest(
        manifest,
        root_resolver=context.root_resolver if replay else None,
        scanner_registry=context.scanner_registry if replay else None)
    return manifest


def _universe_item_index(manifest):
    items = UNIVERSE.universe_items(manifest)
    return {item["id"]: item for item in items}


def _callable(registry, profile, label):
    if not isinstance(registry, Mapping):
        raise ValueError("%s registry is unavailable" % label)
    function = registry.get(profile)
    if not callable(function):
        raise ValueError("%s has no registered implementation" % label)
    return function


def _validate_occurrence_kind(
        occurrence, universe, *, classifier_profile,
        classifier_component, context):
    UNIVERSE.validate_universe_item(occurrence)
    _name(classifier_profile, "occurrence-classifier profile")
    profile_policy = _registered_policy(
        _OCCURRENCE_CLASSIFIER_POLICY, classifier_profile,
        "occurrence-classifier profile")
    component = _resolved_reference(
        classifier_component,
        context.occurrence_classifier_component_resolver,
        "occurrence-classifier component")
    classifier = _callable(
        context.occurrence_kind_resolvers,
        classifier_profile,
        "occurrence-classifier profile")
    verdict = classifier(
        _copy_exact(occurrence),
        universe=_copy_exact(universe),
        component=_copy_exact(component))
    expected_common = {
        "schema": OCCURRENCE_KIND_VERDICT_SCHEMA,
        "classifier_profile": classifier_profile,
        "classifier_component": _reference(component),
        "occurrence": _reference(occurrence),
        "outcome": profile_policy["outcome"],
        "product_authority": False,
    }
    if (
            not isinstance(verdict, dict) or
            set(verdict) != set(expected_common) | {"occurrence_kind"} or
            any(verdict.get(key) != value for key, value in expected_common.items()) or
            verdict.get("occurrence_kind") not in OCCURRENCE_KINDS):
        raise ValueError("occurrence classifier returned a non-exact verdict")
    return _copy_exact(verdict)


def _allowed_dispositions(occurrence_kind):
    if occurrence_kind == "legacy_identity_occurrence":
        return IDENTITY_DISPOSITIONS
    if occurrence_kind == "legacy_semantic_occurrence":
        return SEMANTIC_DISPOSITIONS
    raise ValueError("unknown legacy occurrence kind")


def _disposition_policy(occurrence_kind, disposition):
    if occurrence_kind == "legacy_identity_occurrence":
        return _registered_policy(
            _IDENTITY_DISPOSITION_POLICY, disposition,
            "identity disposition")
    if occurrence_kind == "legacy_semantic_occurrence":
        return _registered_policy(
            _SEMANTIC_DISPOSITION_POLICY, disposition,
            "semantic disposition")
    raise ValueError("unknown legacy occurrence kind")


def _validate_disposition_verdict(
        body, occurrence, component, validator, profile_policy):
    verdict = validator(
        _copy_exact(occurrence),
        occurrence_kind=body["occurrence_kind"],
        disposition=body["disposition"],
        successor_records=_copy_exact(body["successor_records"]),
        decision_evidence=_copy_exact(body["decision_evidence"]),
        component=_copy_exact(component))
    expected = {
        "schema": DISPOSITION_VERDICT_SCHEMA,
        "disposition_profile": body["disposition_profile"],
        "disposition_component": _reference(component),
        "occurrence": _reference(occurrence),
        "occurrence_kind": body["occurrence_kind"],
        "disposition": body["disposition"],
        "successor_records": body["successor_records"],
        "decision_evidence": body["decision_evidence"],
        "outcome": profile_policy["outcome"],
        "successor_references_grant_current_authority": False,
        "product_authority": False,
    }
    if verdict != expected:
        raise ValueError("disposition validator returned a non-exact verdict")
    return _copy_exact(verdict)


def mint_occurrence_disposition(
        universe_manifest, occurrence, *, occurrence_kind, disposition,
        classifier_profile, classifier_component,
        disposition_profile, disposition_component,
        successor_records=(), decision_evidence=(), context):
    """Mint one reviewed disposition without granting successor authority."""
    if not isinstance(context, ValidationContext):
        raise ValueError("disposition minting requires a typed context")
    universe_identity = _identity_from_manifest(universe_manifest)
    universe_ref = _reference(universe_identity)
    manifest = _resolve_universe(universe_ref, context)
    item_index = _universe_item_index(manifest)
    CI.validate_identity(occurrence)
    actual = item_index.get(occurrence["id"])
    if actual is None:
        raise ValueError("disposition occurrence is outside the migration universe")
    _same_identity(actual, occurrence, "migration occurrence")
    kind_verdict = _validate_occurrence_kind(
        occurrence, universe_identity,
        classifier_profile=classifier_profile,
        classifier_component=_reference(classifier_component),
        context=context)
    if occurrence_kind != kind_verdict["occurrence_kind"]:
        raise ValueError("caller-selected occurrence kind differs from replay")
    if disposition not in _allowed_dispositions(occurrence_kind):
        raise ValueError("disposition is invalid for the exact occurrence kind")
    disposition_policy = _disposition_policy(
        occurrence_kind, disposition)
    _name(disposition_profile, "disposition profile")
    profile_policy = _registered_policy(
        _DISPOSITION_VALIDATOR_POLICY, disposition_profile,
        "disposition-validator profile")
    successor_refs = _canonical_references(
        successor_records, "successor records")
    evidence_refs = _canonical_references(
        decision_evidence, "disposition decision evidence",
        allow_empty=False)
    if disposition_policy["successor_required"] and not successor_refs:
        raise ValueError(
            "current, regenerated, reminted, or annex disposition lacks an "
            "exact successor reference")
    for reference in successor_refs:
        _resolved_reference(
            reference, context.reference_resolver,
            "disposition successor record")
    for reference in evidence_refs:
        _resolved_reference(
            reference, context.reference_resolver,
            "disposition decision evidence")
    component = _resolved_reference(
        _reference(disposition_component),
        context.disposition_component_resolver,
        "disposition component")
    body = {
        "schema": OCCURRENCE_DISPOSITION_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "migration_universe": universe_ref,
        "occurrence": _reference(occurrence),
        "occurrence_kind": occurrence_kind,
        "occurrence_kind_verdict": kind_verdict,
        "disposition": disposition,
        "disposition_profile": disposition_profile,
        "disposition_component": _reference(component),
        "successor_records": successor_refs,
        "decision_evidence": evidence_refs,
        "terminal": disposition_policy["terminal"],
        "legacy_or_external_data_may_seed_product": False,
        "successor_references_grant_current_authority": False,
        "product_authority": False,
    }
    validator = _callable(
        context.disposition_validators,
        disposition_profile,
        "disposition-validator profile")
    body["disposition_verdict"] = _validate_disposition_verdict(
        body, occurrence, component, validator, profile_policy)
    identity = _mint("migration_occurrence_disposition", body)
    document = _document("migration_occurrence_disposition", identity)
    validate_occurrence_disposition(document, context=context)
    return document


def _identity_from_manifest(manifest):
    if (
            isinstance(manifest, dict) and
            manifest.get("schema") == UNIVERSE.MANIFEST_SCHEMA):
        UNIVERSE.validate_manifest(manifest)
        return manifest["canonical_identity"]
    CI.validate_identity(manifest)
    return manifest


def validate_occurrence_disposition(document, *, context):
    if not isinstance(context, ValidationContext):
        raise ValueError("disposition validation requires a typed context")
    identity = _validate_document(
        document, "migration_occurrence_disposition")
    body = identity["payload"]
    required = {
        "schema", "activation", "migration_universe", "occurrence",
        "occurrence_kind", "occurrence_kind_verdict", "disposition",
        "disposition_profile", "disposition_component",
        "successor_records", "decision_evidence", "terminal",
        "legacy_or_external_data_may_seed_product",
        "successor_references_grant_current_authority",
        "product_authority", "disposition_verdict",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body.get("schema") != OCCURRENCE_DISPOSITION_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("occurrence_kind") not in OCCURRENCE_KINDS or
            body.get("disposition") not in
                _allowed_dispositions(body.get("occurrence_kind")) or
            body.get("legacy_or_external_data_may_seed_product") is not False or
            body.get("successor_references_grant_current_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid migration occurrence-disposition body")
    disposition_policy = _disposition_policy(
        body["occurrence_kind"], body["disposition"])
    if body["terminal"] != disposition_policy["terminal"]:
        raise ValueError("stored disposition terminal state differs from policy")
    manifest = _resolve_universe(body["migration_universe"], context)
    universe_identity = manifest["canonical_identity"]
    occurrence = body["occurrence"]["canonical_identity"]
    K2.validate_identity_reference(body["occurrence"])
    item_index = _universe_item_index(manifest)
    if occurrence["id"] not in item_index:
        raise ValueError("disposition occurrence is outside the bound universe")
    _same_identity(
        occurrence, item_index[occurrence["id"]], "migration occurrence")
    kind_verdict = _validate_occurrence_kind(
        occurrence, universe_identity,
        classifier_profile=body["occurrence_kind_verdict"].get(
            "classifier_profile") if isinstance(
                body["occurrence_kind_verdict"], dict) else None,
        classifier_component=body["occurrence_kind_verdict"].get(
            "classifier_component") if isinstance(
                body["occurrence_kind_verdict"], dict) else None,
        context=context)
    if (
            body["occurrence_kind_verdict"] != kind_verdict or
            body["occurrence_kind"] != kind_verdict["occurrence_kind"]):
        raise ValueError("stored occurrence kind differs from exact replay")
    _name(body["disposition_profile"], "disposition profile")
    profile_policy = _registered_policy(
        _DISPOSITION_VALIDATOR_POLICY, body["disposition_profile"],
        "disposition-validator profile")
    _validate_canonical_references(
        body["successor_records"], "successor records")
    _validate_canonical_references(
        body["decision_evidence"], "disposition decision evidence",
        allow_empty=False)
    if (
            disposition_policy["successor_required"] and
            not body["successor_records"]):
        raise ValueError(
            "current, regenerated, reminted, or annex disposition lacks an "
            "exact successor reference")
    for reference in body["successor_records"]:
        _resolved_reference(
            reference, context.reference_resolver,
            "disposition successor record")
    for reference in body["decision_evidence"]:
        _resolved_reference(
            reference, context.reference_resolver,
            "disposition decision evidence")
    component = _resolved_reference(
        body["disposition_component"],
        context.disposition_component_resolver,
        "disposition component")
    validator = _callable(
        context.disposition_validators,
        body["disposition_profile"],
        "disposition-validator profile")
    if body["disposition_verdict"] != _validate_disposition_verdict(
            body, occurrence, component, validator, profile_policy):
        raise ValueError("stored disposition verdict differs from replay")
    return document


def _disposition_identity(value):
    return _identity_from_value(value, "migration_occurrence_disposition")


def _disposition_reference(value):
    return _reference(_disposition_identity(value))


def _resolve_disposition(reference, context):
    identity = _resolved_reference(
        reference,
        context.disposition_resolver,
        "migration occurrence disposition",
        profile_id="migration_occurrence_disposition")
    document = _document("migration_occurrence_disposition", identity)
    validate_occurrence_disposition(document, context=context)
    return document


def _disposition_set_digest(identity_refs, semantic_refs):
    return _sha256({
        "schema": "migration-disposition-set@v1",
        "identity_dispositions": identity_refs,
        "semantic_dispositions": semantic_refs,
    })


def mint_disposition_manifest(
        universe_manifest, dispositions, *, context,
        require_zero_unresolved=False):
    """Account every ADR 0023 occurrence exactly once."""
    if not isinstance(context, ValidationContext):
        raise ValueError("disposition manifest requires a typed context")
    universe_identity = _identity_from_manifest(universe_manifest)
    manifest = _resolve_universe(_reference(universe_identity), context)
    if not isinstance(dispositions, (list, tuple)):
        raise ValueError("migration dispositions must be an array")
    rows = []
    for value in dispositions:
        identity = _disposition_identity(value)
        resolved = _resolve_disposition(_reference(identity), context)
        rows.append(resolved["canonical_identity"])
    by_occurrence = {}
    by_disposition = {}
    identity_rows = []
    semantic_rows = []
    unresolved = []
    for identity in rows:
        body = identity["payload"]
        occurrence_id = body["occurrence"]["id"]
        if identity["id"] in by_disposition:
            raise ValueError("migration disposition identity is duplicated")
        if occurrence_id in by_occurrence:
            raise ValueError("one migration occurrence has multiple dispositions")
        by_disposition[identity["id"]] = identity
        by_occurrence[occurrence_id] = identity
        destination = identity_rows if body[
            "occurrence_kind"] == "legacy_identity_occurrence" else semantic_rows
        destination.append(identity)
        if body["disposition"] == "unresolved":
            unresolved.append(occurrence_id)
    UNIVERSE.validate_item_accounting(manifest, sorted(by_occurrence))
    identity_refs = _canonical_references(
        identity_rows, "identity occurrence dispositions")
    semantic_refs = _canonical_references(
        semantic_rows, "semantic occurrence dispositions")
    unresolved = sorted(unresolved)
    if require_zero_unresolved and unresolved:
        raise ValueError(
            "migration disposition manifest retains unresolved occurrences")
    body = {
        "schema": DISPOSITION_MANIFEST_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "migration_universe": _reference(universe_identity),
        "identity_dispositions": identity_refs,
        "semantic_dispositions": semantic_refs,
        "n_occurrences": len(by_occurrence),
        "disposition_set_sha256": _disposition_set_digest(
            identity_refs, semantic_refs),
        "unresolved_occurrence_ids": unresolved,
        "zero_unresolved": not unresolved,
        "legacy_disposition_supplies_product_coverage": False,
        "genesis_authority": False,
        "product_authority": False,
    }
    identity = _mint("migration_disposition_manifest", body)
    document = _document("migration_disposition_manifest", identity)
    validate_disposition_manifest(
        document, context=context,
        require_zero_unresolved=require_zero_unresolved)
    return document


def validate_disposition_manifest(
        document, *, context, require_zero_unresolved=False,
        require_released=False):
    if not isinstance(context, ValidationContext):
        raise ValueError("disposition manifest validation requires a typed context")
    identity = _validate_document(
        document, "migration_disposition_manifest")
    body = identity["payload"]
    required = {
        "schema", "activation", "migration_universe",
        "identity_dispositions", "semantic_dispositions",
        "n_occurrences", "disposition_set_sha256",
        "unresolved_occurrence_ids", "zero_unresolved",
        "legacy_disposition_supplies_product_coverage",
        "genesis_authority", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body.get("schema") != DISPOSITION_MANIFEST_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            not isinstance(body.get("n_occurrences"), int) or
            isinstance(body.get("n_occurrences"), bool) or
            body.get("n_occurrences") < 0 or
            body.get("legacy_disposition_supplies_product_coverage") is not False or
            body.get("genesis_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid migration disposition-manifest body")
    if require_released:
        raise ValueError(
            "proposal migration dispositions have no genesis authority")
    manifest = _resolve_universe(body["migration_universe"], context)
    _validate_canonical_references(
        body["identity_dispositions"],
        "identity occurrence dispositions")
    _validate_canonical_references(
        body["semantic_dispositions"],
        "semantic occurrence dispositions")
    if set(ref["id"] for ref in body["identity_dispositions"]) & set(
            ref["id"] for ref in body["semantic_dispositions"]):
        raise ValueError("identity and semantic disposition sets overlap")
    by_occurrence = {}
    unresolved = []
    for expected_kind, references in (
            ("legacy_identity_occurrence", body["identity_dispositions"]),
            ("legacy_semantic_occurrence", body["semantic_dispositions"])):
        for reference in references:
            disposition = _resolve_disposition(reference, context)
            disposition_body = disposition["canonical_identity"]["payload"]
            if disposition_body["migration_universe"] != body[
                    "migration_universe"]:
                raise ValueError("disposition binds a different universe")
            if disposition_body["occurrence_kind"] != expected_kind:
                raise ValueError(
                    "identity and semantic disposition authority crossed")
            occurrence_id = disposition_body["occurrence"]["id"]
            if occurrence_id in by_occurrence:
                raise ValueError(
                    "one migration occurrence has multiple dispositions")
            by_occurrence[occurrence_id] = reference["id"]
            if disposition_body["disposition"] == "unresolved":
                unresolved.append(occurrence_id)
    UNIVERSE.validate_item_accounting(manifest, sorted(by_occurrence))
    unresolved = sorted(unresolved)
    if (
            body["n_occurrences"] != len(by_occurrence) or
            body["disposition_set_sha256"] != _disposition_set_digest(
                body["identity_dispositions"],
                body["semantic_dispositions"]) or
            body["unresolved_occurrence_ids"] != unresolved or
            body["zero_unresolved"] != (not unresolved)):
        raise ValueError("disposition-manifest accounting is inconsistent")
    if require_zero_unresolved and unresolved:
        raise ValueError(
            "migration disposition manifest retains unresolved occurrences")
    return document


def _resolve_disposition_manifest(reference, context):
    identity = _resolved_reference(
        reference,
        context.disposition_manifest_resolver,
        "migration disposition manifest",
        profile_id="migration_disposition_manifest")
    document = _document("migration_disposition_manifest", identity)
    validate_disposition_manifest(document, context=context)
    return document


def _selection(record, *, record_profile, record_component):
    _name(record_profile, "public-record validation profile")
    CI.validate_identity(record)
    CI.validate_identity(record_component)
    return {
        "schema": PUBLIC_RECORD_SELECTION_SCHEMA,
        "record": _reference(record),
        "record_profile": record_profile,
        "record_component": _reference(record_component),
    }


def _selection_sort_key(selection):
    return (
        selection["record"]["id"],
        selection["record_profile"],
        selection["record_component"]["id"],
    )


def _canonical_selections(values, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    rows = []
    record_ids = set()
    for value in values:
        if (
                not isinstance(value, dict) or
                set(value) != {
                    "schema", "record", "record_profile", "record_component"} or
                value.get("schema") != PUBLIC_RECORD_SELECTION_SCHEMA):
            raise ValueError("invalid %s selection" % label)
        K2.validate_identity_reference(value["record"])
        K2.validate_identity_reference(value["record_component"])
        _name(value["record_profile"], "public-record validation profile")
        record_id = value["record"]["id"]
        if record_id in record_ids:
            raise ValueError("%s repeats a logical record" % label)
        record_ids.add(record_id)
        rows.append(_copy_exact(value))
    rows.sort(key=_selection_sort_key)
    return rows


def _validate_canonical_selections(values, label):
    if _canonical_selections(values, label) != values:
        raise ValueError("%s selections are not canonically ordered" % label)
    return values


def _validate_public_record(selection, expected_view, product_snapshot, context):
    profile_policy = _registered_policy(
        _PUBLIC_RECORD_VALIDATOR_POLICY, selection["record_profile"],
        "public-record validator profile")
    if profile_policy["authorized_view"] != expected_view:
        raise ValueError(
            "public-record profile cannot authorize the selected view")
    record = _resolved_reference(
        selection["record"], context.reference_resolver,
        "public-query record")
    component = _resolved_reference(
        selection["record_component"],
        context.public_record_component_resolver,
        "public-record validator component")
    validator = _callable(
        context.public_record_validators,
        selection["record_profile"],
        "public-record validator profile")
    verdict = validator(
        _copy_exact(record),
        product_snapshot=_copy_exact(product_snapshot),
        component=_copy_exact(component))
    expected_common = {
        "schema": PUBLIC_RECORD_VERDICT_SCHEMA,
        "record": _reference(record),
        "record_profile": selection["record_profile"],
        "record_component": _reference(component),
        "product_snapshot": _reference(product_snapshot),
        "authorized_view": expected_view,
        "outcome": profile_policy["outcome"],
        "released_authority": False,
        "product_authority": False,
    }
    if (
            not isinstance(verdict, dict) or
            set(verdict) != set(expected_common) | {
                "legacy_or_external_answer_causality"} or
            any(verdict.get(key) != value for key, value in expected_common.items()) or
            not isinstance(
                verdict.get("legacy_or_external_answer_causality"), bool)):
        raise ValueError("public-record validator returned a non-exact verdict")
    if (
            verdict["legacy_or_external_answer_causality"] and
            not profile_policy[
                "legacy_or_external_answer_causality_allowed"]):
        raise ValueError(
            "legacy or external answer causality entered a forbidden view")
    return _copy_exact(verdict)


def _query_scope_digest(current, assessments, annex):
    return _sha256({
        "schema": "scientific-public-query-record-set@v1",
        "current_admitted": current,
        "nonterminal_assessments": assessments,
        "validation_annex": annex,
    })


def mint_query_scope(
        product_snapshot, disposition_manifest, *, scope_profile,
        scope_component, current_admitted=(), nonterminal_assessments=(),
        validation_annex=(), context):
    """Bind an independently replayed complete public-record selection."""
    if not isinstance(context, ValidationContext):
        raise ValueError("query scope requires a typed context")
    CI.validate_identity(product_snapshot)
    _resolved_reference(
        _reference(product_snapshot), context.reference_resolver,
        "product snapshot")
    disposition_identity = _identity_from_value(
        disposition_manifest, "migration_disposition_manifest")
    _resolve_disposition_manifest(_reference(disposition_identity), context)
    _name(scope_profile, "public-query scope profile")
    scope_policy = _registered_policy(
        _QUERY_SCOPE_POLICY, scope_profile,
        "query-scope profile")
    component = _resolved_reference(
        _reference(scope_component),
        context.query_scope_component_resolver,
        "public-query scope component")
    current = _canonical_selections(
        current_admitted, "current_admitted")
    assessments = _canonical_selections(
        nonterminal_assessments, "nonterminal_assessments")
    annex = _canonical_selections(validation_annex, "validation_annex")
    all_ids = [
        row["record"]["id"] for rows in (current, assessments, annex)
        for row in rows
    ]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("one public record was selected into multiple views")
    for expected_view, rows in (
            ("current_admitted", current),
            ("nonterminal_assessments", assessments),
            ("validation_annex", annex)):
        for row in rows:
            _validate_public_record(
                row, expected_view, product_snapshot, context)
    validator = _callable(
        context.query_scope_validators,
        scope_profile,
        "public-query scope-validator profile")
    verdict = validator(
        _copy_exact(product_snapshot),
        disposition_manifest=_copy_exact(disposition_identity),
        current_admitted=_copy_exact(current),
        nonterminal_assessments=_copy_exact(assessments),
        validation_annex=_copy_exact(annex),
        component=_copy_exact(component))
    expected_verdict = {
        "schema": QUERY_SCOPE_VERDICT_SCHEMA,
        "scope_profile": scope_profile,
        "scope_component": _reference(component),
        "product_snapshot": _reference(product_snapshot),
        "migration_disposition_manifest": _reference(disposition_identity),
        "current_admitted": current,
        "nonterminal_assessments": assessments,
        "validation_annex": annex,
        "outcome": scope_policy["outcome"],
        "legacy_or_external_data_may_seed_product": False,
        "product_authority": False,
    }
    if verdict != expected_verdict:
        raise ValueError("public-query scope validator returned a non-exact verdict")
    body = {
        "schema": QUERY_SCOPE_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "product_snapshot": _reference(product_snapshot),
        "migration_disposition_manifest": _reference(disposition_identity),
        "scope_profile": scope_profile,
        "scope_component": _reference(component),
        "scope_verdict": _copy_exact(verdict),
        "current_admitted": current,
        "nonterminal_assessments": assessments,
        "validation_annex": annex,
        "record_set_sha256": _query_scope_digest(
            current, assessments, annex),
        "scope_semantics": scope_policy["scope_semantics"],
        "default_view": _DEFAULT_VIEW,
        "legacy_or_external_data_may_seed_product": False,
        "product_authority": False,
    }
    identity = _mint("scientific_public_query_scope", body)
    document = _document("scientific_public_query_scope", identity)
    validate_query_scope(document, context=context)
    return document


def validate_query_scope(document, *, context, require_released=False):
    if not isinstance(context, ValidationContext):
        raise ValueError("query-scope validation requires a typed context")
    identity = _validate_document(document, "scientific_public_query_scope")
    body = identity["payload"]
    required = {
        "schema", "activation", "product_snapshot",
        "migration_disposition_manifest", "scope_profile",
        "scope_component", "scope_verdict", "current_admitted",
        "nonterminal_assessments", "validation_annex",
        "record_set_sha256", "scope_semantics", "default_view",
        "legacy_or_external_data_may_seed_product", "product_authority",
    }
    if isinstance(body, dict):
        _name(body.get("scope_profile"), "public-query scope profile")
        scope_policy = _registered_policy(
            _QUERY_SCOPE_POLICY, body["scope_profile"],
            "query-scope profile")
    else:
        scope_policy = None
    if (
            not isinstance(body, dict) or set(body) != required or
            body.get("schema") != QUERY_SCOPE_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("scope_semantics") !=
                scope_policy["scope_semantics"] or
            body.get("default_view") != _DEFAULT_VIEW or
            body.get("legacy_or_external_data_may_seed_product") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid public-query scope body")
    if require_released:
        raise ValueError("proposal public-query scope has no release authority")
    product_snapshot = _resolved_reference(
        body["product_snapshot"], context.reference_resolver,
        "product snapshot")
    disposition_manifest = _resolve_disposition_manifest(
        body["migration_disposition_manifest"], context)
    disposition_identity = disposition_manifest["canonical_identity"]
    component = _resolved_reference(
        body["scope_component"], context.query_scope_component_resolver,
        "public-query scope component")
    current = _validate_canonical_selections(
        body["current_admitted"], "current_admitted")
    assessments = _validate_canonical_selections(
        body["nonterminal_assessments"],
        "nonterminal_assessments")
    annex = _validate_canonical_selections(
        body["validation_annex"], "validation_annex")
    all_ids = [
        row["record"]["id"] for rows in (current, assessments, annex)
        for row in rows
    ]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("one public record was selected into multiple views")
    for expected_view, rows in (
            ("current_admitted", current),
            ("nonterminal_assessments", assessments),
            ("validation_annex", annex)):
        for row in rows:
            _validate_public_record(
                row, expected_view, product_snapshot, context)
    validator = _callable(
        context.query_scope_validators,
        body["scope_profile"],
        "public-query scope-validator profile")
    expected_verdict = {
        "schema": QUERY_SCOPE_VERDICT_SCHEMA,
        "scope_profile": body["scope_profile"],
        "scope_component": _reference(component),
        "product_snapshot": _reference(product_snapshot),
        "migration_disposition_manifest": _reference(disposition_identity),
        "current_admitted": current,
        "nonterminal_assessments": assessments,
        "validation_annex": annex,
        "outcome": scope_policy["outcome"],
        "legacy_or_external_data_may_seed_product": False,
        "product_authority": False,
    }
    replay = validator(
        _copy_exact(product_snapshot),
        disposition_manifest=_copy_exact(disposition_identity),
        current_admitted=_copy_exact(current),
        nonterminal_assessments=_copy_exact(assessments),
        validation_annex=_copy_exact(annex),
        component=_copy_exact(component))
    if body["scope_verdict"] != expected_verdict or replay != expected_verdict:
        raise ValueError("stored public-query scope verdict differs from replay")
    if body["record_set_sha256"] != _query_scope_digest(
            current, assessments, annex):
        raise ValueError("public-query record-set digest is inconsistent")
    return document


def _resolve_query_scope(reference, context):
    identity = _resolved_reference(
        reference,
        context.query_scope_resolver,
        "public-query scope",
        profile_id="scientific_public_query_scope")
    document = _document("scientific_public_query_scope", identity)
    validate_query_scope(document, context=context)
    return document


def _selection_entry(selection, view):
    return {
        "schema": PUBLIC_VIEW_ENTRY_SCHEMA,
        "record": _copy_exact(selection["record"]),
        "authorized_view": view,
        "basis": {
            "kind": "independent_query_scope_selection",
            "record_profile": selection["record_profile"],
            "record_component": _copy_exact(selection["record_component"]),
        },
    }


def _migration_entry(disposition_reference, disposition_body, view):
    return {
        "schema": PUBLIC_VIEW_ENTRY_SCHEMA,
        "record": _copy_exact(disposition_body["occurrence"]),
        "authorized_view": view,
        "basis": {
            "kind": "legacy_semantic_disposition",
            "disposition": _copy_exact(disposition_reference),
        },
    }


def _entry_sort_key(entry):
    return (entry["record"]["id"], CI.canonical_json(entry["basis"]))


def _expected_views(scope_body, disposition_manifest, context):
    views = {view: [] for view in PUBLIC_VIEWS}
    for selection in scope_body["current_admitted"]:
        views["current_admitted"].append(
            _selection_entry(selection, "current_admitted"))
    for selection in scope_body["nonterminal_assessments"]:
        views["nonterminal_assessments"].append(
            _selection_entry(selection, "nonterminal_assessments"))
    for selection in scope_body["validation_annex"]:
        views["validation_annex"].append(
            _selection_entry(selection, "validation_annex"))

    disposition_body = disposition_manifest["canonical_identity"]["payload"]
    for reference in disposition_body["semantic_dispositions"]:
        disposition = _resolve_disposition(reference, context)
        row = disposition["canonical_identity"]["payload"]
        view = _SEMANTIC_DISPOSITION_POLICY[
            row["disposition"]]["public_view"]
        views[view].append(_migration_entry(reference, row, view))
    for view in PUBLIC_VIEWS:
        views[view].sort(key=_entry_sort_key)
    record_ids = [
        entry["record"]["id"] for view in PUBLIC_VIEWS
        for entry in views[view]
    ]
    if len(record_ids) != len(set(record_ids)):
        raise ValueError("one logical record appears in multiple public views")
    return views


def mint_public_view_snapshot(query_scope, *, context):
    """Build the four mutually scoped views without a product write."""
    if not isinstance(context, ValidationContext):
        raise ValueError("public-view snapshot requires a typed context")
    scope_identity = _identity_from_value(
        query_scope, "scientific_public_query_scope")
    scope = _resolve_query_scope(_reference(scope_identity), context)
    scope_body = scope["canonical_identity"]["payload"]
    disposition_manifest = _resolve_disposition_manifest(
        scope_body["migration_disposition_manifest"], context)
    views = _expected_views(scope_body, disposition_manifest, context)
    counts = {view: len(views[view]) for view in PUBLIC_VIEWS}
    body = {
        "schema": VIEW_SNAPSHOT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "query_scope": _reference(scope_identity),
        "product_snapshot": _copy_exact(scope_body["product_snapshot"]),
        "migration_disposition_manifest": _copy_exact(
            scope_body["migration_disposition_manifest"]),
        "default_view": _DEFAULT_VIEW,
        "views": views,
        "view_counts": counts,
        "all_view_records_sha256": _sha256({
            "schema": "scientific-public-four-view-records@v1",
            "views": views,
        }),
        "views_are_mutually_scoped": True,
        "absence_is_proved_false": False,
        "legacy_or_external_data_may_seed_product": False,
        "product_authority": False,
    }
    identity = _mint("scientific_public_view_snapshot", body)
    document = _document("scientific_public_view_snapshot", identity)
    validate_public_view_snapshot(document, context=context)
    return document


def validate_public_view_snapshot(
        document, *, context, require_released=False):
    if not isinstance(context, ValidationContext):
        raise ValueError("public-view validation requires a typed context")
    identity = _validate_document(
        document, "scientific_public_view_snapshot")
    body = identity["payload"]
    required = {
        "schema", "activation", "query_scope", "product_snapshot",
        "migration_disposition_manifest", "default_view", "views",
        "view_counts", "all_view_records_sha256",
        "views_are_mutually_scoped", "absence_is_proved_false",
        "legacy_or_external_data_may_seed_product", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body.get("schema") != VIEW_SNAPSHOT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("default_view") != _DEFAULT_VIEW or
            body.get("views_are_mutually_scoped") is not True or
            body.get("absence_is_proved_false") is not False or
            body.get("legacy_or_external_data_may_seed_product") is not False or
            body.get("product_authority") is not False or
            not isinstance(body.get("views"), dict) or
            tuple(body["views"]) != PUBLIC_VIEWS):
        raise ValueError("invalid scientific public-view snapshot body")
    if require_released:
        raise ValueError("proposal public-view snapshot has no release authority")
    scope = _resolve_query_scope(body["query_scope"], context)
    scope_body = scope["canonical_identity"]["payload"]
    if (
            body["product_snapshot"] != scope_body["product_snapshot"] or
            body["migration_disposition_manifest"] !=
                scope_body["migration_disposition_manifest"]):
        raise ValueError("public view detached from its exact source snapshots")
    disposition_manifest = _resolve_disposition_manifest(
        body["migration_disposition_manifest"], context)
    expected = _expected_views(scope_body, disposition_manifest, context)
    if body["views"] != expected:
        raise ValueError("public four-view projection differs from exact replay")
    counts = {view: len(expected[view]) for view in PUBLIC_VIEWS}
    if (
            body["view_counts"] != counts or
            body["all_view_records_sha256"] != _sha256({
                "schema": "scientific-public-four-view-records@v1",
                "views": expected,
            })):
        raise ValueError("public-view counts or aggregate binding changed")
    return document


def _resolve_view_snapshot(reference, context):
    identity = _resolved_reference(
        reference,
        context.view_snapshot_resolver,
        "public-view snapshot",
        profile_id="scientific_public_view_snapshot")
    document = _document("scientific_public_view_snapshot", identity)
    validate_public_view_snapshot(document, context=context)
    return document


def _canonical_subjects(subjects):
    return _canonical_references(
        subjects, "declared count-domain subjects")


def _validate_subject_states(
        rows, subjects, current_records, count_policy):
    if not isinstance(rows, list):
        raise ValueError("count subject states must be an array")
    states = tuple(count_policy["states"])
    minimum_support = {
        "PROVED_TRUE":
            count_policy["proved_true_minimum_current_support"],
        "PROVED_FALSE":
            count_policy["proved_false_minimum_current_support"],
        "CONFLICT":
            count_policy["conflict_minimum_current_support"],
        "UNKNOWN": 0,
    }
    expected_subjects = {reference["id"]: reference for reference in subjects}
    actual = {}
    canonical_rows = []
    for row in rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"schema", "subject", "state", "support_records"} or
                row.get("schema") != SUBJECT_STATE_SCHEMA or
                row.get("state") not in states):
            raise ValueError("invalid public count subject-state row")
        K2.validate_identity_reference(row["subject"])
        subject_id = row["subject"]["id"]
        if subject_id not in expected_subjects or subject_id in actual:
            raise ValueError("count subject partition is not exact")
        _same_identity(
            row["subject"]["canonical_identity"],
            expected_subjects[subject_id]["canonical_identity"],
            "count-domain subject")
        supports = _validate_canonical_references(
            row["support_records"], "count state support records")
        for reference in supports:
            admitted = current_records.get(reference["id"])
            if admitted is None:
                raise ValueError(
                    "count state uses support outside current_admitted")
            _same_identity(
                reference["canonical_identity"],
                admitted["canonical_identity"],
                "count state current support")
        if len(supports) < minimum_support[row["state"]]:
            raise ValueError(
                "count state lacks its policy-required admitted exact support")
        actual[subject_id] = row
        canonical_rows.append(_copy_exact(row))
    if set(actual) != set(expected_subjects):
        raise ValueError("count state partition omits a declared subject")
    canonical_rows.sort(key=lambda row: row["subject"]["id"])
    if canonical_rows != rows:
        raise ValueError("count subject-state rows are not canonically ordered")
    return rows


def mint_public_count_report(
        view_snapshot, domain_manifest, *, claim_profile, subjects,
        count_profile, count_component, context):
    """Count four epistemic states over one explicit finite current domain."""
    if not isinstance(context, ValidationContext):
        raise ValueError("public count report requires a typed context")
    view_identity = _identity_from_value(
        view_snapshot, "scientific_public_view_snapshot")
    view = _resolve_view_snapshot(_reference(view_identity), context)
    view_body = view["canonical_identity"]["payload"]
    CI.validate_identity(domain_manifest)
    _resolved_reference(
        _reference(domain_manifest), context.reference_resolver,
        "count domain manifest")
    _name(claim_profile, "count claim profile")
    _name(count_profile, "count-validator profile")
    count_policy = _registered_policy(
        _COUNT_POLICY, count_profile, "count profile")
    subject_refs = _canonical_subjects(subjects)
    for reference in subject_refs:
        _resolved_reference(
            reference, context.reference_resolver,
            "count-domain subject")
    component = _resolved_reference(
        _reference(count_component), context.count_component_resolver,
        "count-validator component")
    current_records = [
        entry["record"]
        for entry in view_body["views"][count_policy["view"]]
    ]
    validator = _callable(
        context.count_validators,
        count_profile,
        "public count-validator profile")
    verdict = validator(
        _copy_exact(domain_manifest),
        view_snapshot=_copy_exact(view_identity),
        claim_profile=claim_profile,
        subjects=_copy_exact(subject_refs),
        current_admitted_records=_copy_exact(current_records),
        component=_copy_exact(component))
    expected_common = {
        "schema": COUNT_VERDICT_SCHEMA,
        "count_profile": count_profile,
        "count_component": _reference(component),
        "view_snapshot": _reference(view_identity),
        "view": count_policy["view"],
        "domain_manifest": _reference(domain_manifest),
        "claim_profile": claim_profile,
        "subjects": subject_refs,
        "current_admitted_records": current_records,
        "outcome": count_policy["outcome"],
        "absence_is_proved_false":
            count_policy["absence_establishes_false"],
        "product_authority": False,
    }
    if (
            not isinstance(verdict, dict) or
            set(verdict) != set(expected_common) | {"subject_states"} or
            any(verdict.get(key) != value for key, value in expected_common.items())):
        raise ValueError("count validator returned a non-exact verdict")
    current_index = {reference["id"]: reference for reference in current_records}
    _validate_subject_states(
        verdict["subject_states"], subject_refs, current_index,
        count_policy)
    counts = {
        state: sum(
            row["state"] == state for row in verdict["subject_states"])
        for state in count_policy["states"]
    }
    body = {
        "schema": COUNT_REPORT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "view_snapshot": _reference(view_identity),
        "view": count_policy["view"],
        "domain_manifest": _reference(domain_manifest),
        "claim_profile": claim_profile,
        "count_profile": count_profile,
        "count_component": _reference(component),
        "count_verdict": _copy_exact(verdict),
        "subject_states": _copy_exact(verdict["subject_states"]),
        "state_counts": counts,
        "declared_domain_size": len(subject_refs),
        "open_world_global_count": False,
        "absence_is_proved_false":
            count_policy["absence_establishes_false"],
        "citable_released_result": False,
        "product_authority": False,
    }
    identity = _mint("scientific_public_count_report", body)
    document = _document("scientific_public_count_report", identity)
    validate_public_count_report(document, context=context)
    return document


def validate_public_count_report(
        document, *, context, require_released=False):
    if not isinstance(context, ValidationContext):
        raise ValueError("public count validation requires a typed context")
    identity = _validate_document(
        document, "scientific_public_count_report")
    body = identity["payload"]
    required = {
        "schema", "activation", "view_snapshot", "view",
        "domain_manifest", "claim_profile", "count_profile",
        "count_component", "count_verdict", "subject_states",
        "state_counts", "declared_domain_size", "open_world_global_count",
        "absence_is_proved_false", "citable_released_result",
        "product_authority",
    }
    if isinstance(body, dict):
        _name(body.get("count_profile"), "count-validator profile")
        count_policy = _registered_policy(
            _COUNT_POLICY, body["count_profile"], "count profile")
    else:
        count_policy = None
    if (
            not isinstance(body, dict) or set(body) != required or
            body.get("schema") != COUNT_REPORT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("view") != count_policy["view"] or
            body.get("open_world_global_count") is not False or
            body.get("absence_is_proved_false") !=
                count_policy["absence_establishes_false"] or
            body.get("citable_released_result") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid scientific public-count report body")
    if require_released:
        raise ValueError("proposal public count report is not citable")
    view = _resolve_view_snapshot(body["view_snapshot"], context)
    view_identity = view["canonical_identity"]
    view_body = view_identity["payload"]
    domain = _resolved_reference(
        body["domain_manifest"], context.reference_resolver,
        "count domain manifest")
    _name(body["claim_profile"], "count claim profile")
    component = _resolved_reference(
        body["count_component"], context.count_component_resolver,
        "count-validator component")
    verdict = body["count_verdict"]
    if not isinstance(verdict, dict):
        raise ValueError("public count report lacks an exact verdict")
    subject_refs = verdict.get("subjects")
    _validate_canonical_references(
        subject_refs, "declared count-domain subjects")
    for reference in subject_refs:
        _resolved_reference(
            reference, context.reference_resolver,
            "count-domain subject")
    current_records = [
        entry["record"]
        for entry in view_body["views"][count_policy["view"]]
    ]
    expected_common = {
        "schema": COUNT_VERDICT_SCHEMA,
        "count_profile": body["count_profile"],
        "count_component": _reference(component),
        "view_snapshot": _reference(view_identity),
        "view": count_policy["view"],
        "domain_manifest": _reference(domain),
        "claim_profile": body["claim_profile"],
        "subjects": subject_refs,
        "current_admitted_records": current_records,
        "outcome": count_policy["outcome"],
        "absence_is_proved_false":
            count_policy["absence_establishes_false"],
        "product_authority": False,
    }
    if (
            set(verdict) != set(expected_common) | {"subject_states"} or
            any(verdict.get(key) != value for key, value in expected_common.items()) or
            body["subject_states"] != verdict.get("subject_states")):
        raise ValueError("stored public count verdict is inconsistent")
    current_index = {reference["id"]: reference for reference in current_records}
    _validate_subject_states(
        body["subject_states"], subject_refs, current_index,
        count_policy)
    validator = _callable(
        context.count_validators,
        body["count_profile"],
        "public count-validator profile")
    replay = validator(
        _copy_exact(domain),
        view_snapshot=_copy_exact(view_identity),
        claim_profile=body["claim_profile"],
        subjects=_copy_exact(subject_refs),
        current_admitted_records=_copy_exact(current_records),
        component=_copy_exact(component))
    if replay != verdict:
        raise ValueError("stored public count verdict differs from replay")
    counts = {
        state: sum(row["state"] == state for row in body["subject_states"])
        for state in count_policy["states"]
    }
    if (
            body["state_counts"] != counts or
            body["declared_domain_size"] != len(subject_refs)):
        raise ValueError("public count totals are inconsistent")
    return document
