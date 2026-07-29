"""Validate the proposal-only MC-6 migration/query policy registry.

The registry freezes which occurrence kinds, dispositions, public projections,
record validators, query scopes, and count semantics the proposal runtime may
select.  It binds the one ADR 0023 migration-surface registry and the successor
identity-domain registry by portable content digests.  It has no scientific
verdict, migration, query-release, genesis, or writer authority.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
import migration_universe as UNIVERSE


SCHEMA = "atlas-migration-query-policy-registry@v1"
AUTHORITY = "migration_query_semantics_only_no_verdict_no_writer"
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "5a9fe581891ff0112c1aa75b5c925e93542612907feeb08454838f4cb5f435ea")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_migration_policy_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_migration_policy_registry_v1_proposal.schema.json")

_OCCURRENCE_CLASSIFIER_PROFILES = {
    "registered-format-aware-occurrence-kind@v1": (
        "EXACT_REGISTERED_OCCURRENCE_KIND",
        (
            "legacy_identity_occurrence",
            "legacy_semantic_occurrence",
        )),
}
_DISPOSITION_VALIDATOR_PROFILES = {
    "independent-reviewed-occurrence-disposition@v1":
        "EXACT_DISPOSITION_REVIEWED",
}
_IDENTITY_DISPOSITIONS = {
    "exactly_migrated_current": (True, True),
    "invalidated_history_only": (True, False),
    "regenerated_reference": (True, True),
    "reminted_current": (True, True),
    "retained_history_only": (True, False),
    "retired_fixture_or_diagnostic": (True, False),
    "unresolved": (False, False),
}
_SEMANTIC_DISPOSITIONS = {
    "invalidated_history_only": (
        True, False, "historical_asserted"),
    "moved_to_validation_annex": (
        True, True, "validation_annex"),
    "regenerated_derived_view": (
        True, True, "historical_asserted"),
    "retained_history_only": (
        True, False, "historical_asserted"),
    "retired_fixture_or_diagnostic": (
        True, False, "historical_asserted"),
    "reverified_current": (
        True, True, "historical_asserted"),
    "unresolved": (
        False, False, "nonterminal_assessments"),
}
_PUBLIC_VIEWS = {
    "current_admitted": (True, False),
    "historical_asserted": (False, True),
    "nonterminal_assessments": (False, True),
    "validation_annex": (False, True),
}
_PUBLIC_RECORD_VALIDATOR_PROFILES = {
    "exact-current-admitted-record@v1": (
        "current_admitted", "EXACT_PUBLIC_RECORD_CLASSIFICATION", False),
    "exact-nonterminal-assessment-record@v1": (
        "nonterminal_assessments", "EXACT_PUBLIC_RECORD_CLASSIFICATION", False),
    "exact-validation-annex-record@v1": (
        "validation_annex", "EXACT_PUBLIC_RECORD_CLASSIFICATION", True),
}
_QUERY_SCOPE_PROFILES = {
    "exact-public-snapshot-scope@v1": (
        "COMPLETE_EXACT_PUBLIC_RECORD_SCOPE",
        "complete_selected_snapshot_records_not_global_atlas_census"),
}
_COUNT_PROFILES = {
    "exact-current-state-count@v1": {
        "view": "current_admitted",
        "outcome": "COMPLETE_EXACT_DECLARED_DOMAIN_STATE_PARTITION",
        "states": (
            "CONFLICT", "PROVED_FALSE", "PROVED_TRUE", "UNKNOWN"),
        "proved_true_minimum_current_support": 1,
        "proved_false_minimum_current_support": 1,
        "conflict_minimum_current_support": 2,
        "absence_establishes_false": False,
    },
}
_GLOBAL_POLICY = {
    "one_all_root_occurrence_universe": True,
    "identity_and_semantic_dispositions_are_separate": True,
    "every_occurrence_disposition_requires_decision_evidence": True,
    "disposition_or_successor_reference_grants_current_authority": False,
    "four_public_views_are_mutually_scoped": True,
    "current_view_requires_independent_product_scope": True,
    "legacy_or_external_data_may_seed_product": False,
    "counts_require_explicit_finite_subject_domain": True,
    "absence_without_current_support_requires_unknown": True,
}
_OPEN_REQUIREMENTS = (
    "complete_real_root_identity_and_semantic_occurrence_inventory",
    "real_zero_unresolved_disposition_manifest_and_independent_remint",
    "released_citable_public_view_and_count_snapshot",
    "released_content_bound_occurrence_classifiers_and_disposition_validators",
    "released_content_bound_public_record_scope_and_validators",
    "released_content_bound_public_count_domain_membership_and_state_validator",
    "released_guarded_product_and_annex_writers",
    "three_campaign_genesis_validation_sandwich_evidence",
)


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _index(rows, label):
    if not isinstance(rows, list):
        raise ValueError("%s must be an array" % label)
    result = {}
    for row in rows:
        item_id = row.get("id") if isinstance(row, dict) else None
        if not isinstance(item_id, str) or item_id in result:
            raise ValueError("%s IDs are invalid or duplicated" % label)
        result[item_id] = row
    if list(result) != sorted(result):
        raise ValueError("%s rows are not canonically ordered" % label)
    return result


def _surface_registry_binding():
    registry = UNIVERSE.load_surface_registry(
        expected_sha256=UNIVERSE.SURFACE_REGISTRY_SHA256)
    return {
        "schema": registry["schema"],
        "registry_version": registry["registry_version"],
        "file_sha256": UNIVERSE.SURFACE_REGISTRY_SHA256,
    }


def _identity_registry_binding():
    registry, _raw = IDENTITY.load_registry(
        expected_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return {
        "schema": registry["schema"],
        "registry_version": registry["registry_version"],
        "semantic_sha256": IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    }


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            document["schema"] != SCHEMA or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["product_authority"] is not False):
        raise ValueError("unsupported migration/query policy authority")
    if require_released:
        raise ValueError(
            "proposal migration/query policy has no release authority")
    if document["migration_surface_registry"] != _surface_registry_binding():
        raise ValueError("migration/query policy binds a different all-root registry")
    if document["identity_domain_registry"] != _identity_registry_binding():
        raise ValueError("migration/query policy binds a different identity registry")

    classifiers = _index(
        document["occurrence_classifier_profiles"],
        "occurrence-classifier profiles")
    if {
            item_id: (row["outcome"], tuple(row["occurrence_kinds"]))
            for item_id, row in classifiers.items()
            } != _OCCURRENCE_CLASSIFIER_PROFILES:
        raise ValueError("occurrence-classifier semantics changed")
    validators = _index(
        document["disposition_validator_profiles"],
        "disposition-validator profiles")
    if {
            item_id: row["outcome"]
            for item_id, row in validators.items()
            } != _DISPOSITION_VALIDATOR_PROFILES:
        raise ValueError("disposition-validator semantics changed")
    identities = _index(
        document["identity_dispositions"], "identity dispositions")
    if {
            item_id: (row["terminal"], row["successor_required"])
            for item_id, row in identities.items()
            } != _IDENTITY_DISPOSITIONS:
        raise ValueError("identity-disposition semantics changed")
    semantics = _index(
        document["semantic_dispositions"], "semantic dispositions")
    if {
            item_id: (
                row["terminal"], row["successor_required"],
                row["public_view"])
            for item_id, row in semantics.items()
            } != _SEMANTIC_DISPOSITIONS:
        raise ValueError("semantic-disposition semantics changed")
    views = _index(document["public_views"], "public views")
    if {
            item_id: (row["default"], row["migration_projection_allowed"])
            for item_id, row in views.items()
            } != _PUBLIC_VIEWS:
        raise ValueError("public-view semantics changed")
    records = _index(
        document["public_record_validator_profiles"],
        "public-record validator profiles")
    if {
            item_id: (
                row["authorized_view"],
                row["outcome"],
                row["legacy_or_external_answer_causality_allowed"])
            for item_id, row in records.items()
            } != _PUBLIC_RECORD_VALIDATOR_PROFILES:
        raise ValueError("public-record validator semantics changed")
    scopes = _index(document["query_scope_profiles"], "query-scope profiles")
    if {
            item_id: (row["outcome"], row["scope_semantics"])
            for item_id, row in scopes.items()
            } != _QUERY_SCOPE_PROFILES:
        raise ValueError("query-scope semantics changed")
    counts = _index(document["count_profiles"], "count profiles")
    actual_counts = {
        item_id: {
            "view": row["view"],
            "outcome": row["outcome"],
            "states": tuple(row["states"]),
            "proved_true_minimum_current_support":
                row["proved_true_minimum_current_support"],
            "proved_false_minimum_current_support":
                row["proved_false_minimum_current_support"],
            "conflict_minimum_current_support":
                row["conflict_minimum_current_support"],
            "absence_establishes_false": row["absence_establishes_false"],
        }
        for item_id, row in counts.items()
    }
    if actual_counts != _COUNT_PROFILES:
        raise ValueError("public-count semantics changed")
    if document["global_policy"] != _GLOBAL_POLICY:
        raise ValueError("migration/query global policy changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("migration/query release blockers changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("migration/query policy registry is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "migration/query policy differs from the bound semantic digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def _resolve(registry, section, profile_id):
    validate_registry(registry)
    rows = _index(registry[section], section)
    try:
        row = rows[profile_id]
    except KeyError as exc:
        raise ValueError(
            "unregistered migration/query policy profile") from exc
    return CI.loads_exact_json(CI.canonical_json(row))


def occurrence_classifier_profile(registry, profile_id):
    return _resolve(registry, "occurrence_classifier_profiles", profile_id)


def disposition_validator_profile(registry, profile_id):
    return _resolve(registry, "disposition_validator_profiles", profile_id)


def identity_disposition(registry, disposition):
    return _resolve(registry, "identity_dispositions", disposition)


def semantic_disposition(registry, disposition):
    return _resolve(registry, "semantic_dispositions", disposition)


def public_record_validator_profile(registry, profile_id):
    return _resolve(registry, "public_record_validator_profiles", profile_id)


def query_scope_profile(registry, profile_id):
    return _resolve(registry, "query_scope_profiles", profile_id)


def count_profile(registry, profile_id):
    return _resolve(registry, "count_profiles", profile_id)
