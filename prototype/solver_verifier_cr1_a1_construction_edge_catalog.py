"""Proposal catalog closure for the exact four admitted A1 construction edges.

The upstream process-local admission binds unchanged MC-4 claims to the
independent A1 formula/general-verifier, C6, C7, and typed-closure evidence.
This adapter reopens that exact capability and routes only those four claims
through the existing Atlas expected-run, availability, current-policy,
global-conflict, and edge-catalog mechanisms.

The resulting catalog revision is a closed selected-run proposal.  It is not
universal relation completeness, released admission, P2 edge adequacy, an
ADR-0050 projection, a writer decision, or product/scientific authority.
"""

from __future__ import annotations

import builtins
import hashlib
from dataclasses import replace

import atlas_assembly as ASSEMBLY
import atlas_claim_bundle as BUNDLES
import atlas_claim_record as CLAIMS
import atlas_edge_catalog as CATALOG
import atlas_release_gate as GATES
import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_a1_construction_edge_admission as ADMISSION


SCHEMA = "scientific-cr1-a1-construction-edge-catalog@v1-candidate"
AUTHORITY = (
    "proposal_selected_four_a1_construction_edge_catalog_conflict_closure_"
    "no_p2_no_release_no_product")
RESULT_PREFIX = "cr1-a1-construction-edge-catalog-sha256-"
RESULT_TAG = "autotqft-cr1-a1-construction-edge-catalog@v1"

_LEVELS = (1, 2, 3, 4)
_COMPONENT_ROLES = (
    "availability-observer",
    "availability-scope-replayer",
    "edge-catalog-scope-replayer",
    "expected-run-replayer",
    "policy-coverage-replayer",
    "policy-manifest-replayer",
)
_COMPONENT_DOMAIN = (
    "autotqft.atlas.a1-construction-edge-catalog-component@v1")
_COMPONENT_NAMESPACE = "EC"
_COMPONENT_SCHEMA = "a1-construction-edge-catalog-component@v1"
_DEPENDENCY_DOMAIN = (
    "autotqft.atlas.a1-construction-edge-catalog-dependency@v1")
_DEPENDENCY_NAMESPACE = "ED"
_DEPENDENCY_SCHEMA = "a1-construction-edge-catalog-dependency@v1"

_SCOPE_PROFILE = "a1-construction-edges-levels-1-4@v1"
_EXPECTATION_PROFILE = "a1-construction-edge-claims-levels-1-4@v1"
_AVAILABILITY_SCOPE_PROFILE = (
    "a1-construction-edge-live-proof-closure@v1")
_AVAILABILITY_PROFILE = "a1-construction-edge-live-proof@v1"
_POLICY_PROFILE = "a1-construction-edge-selected-current-policy@v1"
_POLICY_COVERAGE_PROFILE = "a1-construction-edge-policy-coverage@v1"

_TRUE_FIELDS = (
    "source_proposal_admission_revalidated",
    "proposal_selected_edge_catalog_scope_established",
    "exact_four_edge_claim_key_scope_replayed",
    "exact_expected_claim_run_closure_replayed",
    "proposal_evidence_availability_fold_established",
    "proposal_current_policy_coverage_fold_established",
    "proposal_global_edge_conflict_closure_established",
    "global_selected_scope_exact_value_conflict_free",
    "proposal_edge_catalog_revision_established",
    "proposal_catalog_single_active_revision_validated",
    "exact_four_construction_lineage_edges_enter_proposal_product_partition",
    "category_algebra_not_recomputed_by_catalog",
)

_FALSE_FIELDS = (
    "source_proposal_claims_replaced",
    "standalone_durable_authority",
    "released_scientific_edge_admission_established",
    "universal_relation_completeness_claimed",
    "product_current_edge_catalog_established",
    "product_edge_adequacy_established",
    "adr0050_p1_p2_established",
    "category_identity_authority",
    "equivalence_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
    "scientific_authority",
)

_MEMBER_FIELDS = {
    "level",
    "proposal_edge_claim",
    "edge_claim_key",
    "scientific_edge_key",
    "admission_receipt",
    "catalog_current_edge",
}

_RESULT_FIELDS = {
    "activation",
    "authority",
    "source_proposal_admission",
    "edge_catalog_scope",
    "claim_bundle",
    "expected_run_receipt",
    "availability_fold",
    "policy_fold",
    "conflict_report",
    "edge_catalog_revision",
    "members",
    "levels",
    "member_count",
    "catalog_current_edge_count",
    *_TRUE_FIELDS,
    *_FALSE_FIELDS,
}

_RETAINED_KEYS = (
    "claim_bundle",
    "expected_run_manifest",
    "expected_run_receipt",
    "availability_scope",
    "availability_events",
    "availability_fold",
    "policy_manifest",
    "policy_events",
    "policy_fold",
    "conflict_report",
    "edge_catalog_scope",
    "edge_catalog_revision",
)


class A1ConstructionEdgeCatalogRejected(ValueError):
    """The exact admitted A1 edge scope failed proposal catalog closure."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog value is not exact JSON") from exc


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return RESULT_PREFIX + _sha256([RESULT_TAG, body])


def _observe(observer, phase, state):
    if not callable(observer):
        return
    try:
        observer(phase, state)
    except Exception:
        # Operational observation is verdict-inert by contract.
        return


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeCatalogRejected(
            label + " is not an exact identity") from exc
    if not same:
        raise A1ConstructionEdgeCatalogRejected(
            label + " differs from its selected identity")


_ADMISSION_TYPE = ADMISSION.A1ConstructionEdgeAdmissionExecution
_ADMISSION_REOPEN = ADMISSION.reopen_admission_execution
_ADMISSION_REFERENCE = ADMISSION.result_reference
_BUNDLE_PACK = BUNDLES.pack_documents
_BUNDLE_VIEWS = BUNDLES.validated_physical_documents
_EXPECTED_MANIFEST_MINT = GATES.mint_expected_run_manifest
_EXPECTED_RECEIPT_MINT = GATES.mint_expected_run_receipt
_AVAILABILITY_RESOURCE = GATES.availability_resource
_AVAILABILITY_SCOPE_MINT = GATES.mint_availability_scope
_AVAILABILITY_PREPARE = GATES.prepare_availability_transition
_AVAILABILITY_EVENT_MINT = GATES.mint_availability_event
_AVAILABILITY_FOLD_MINT = GATES.mint_availability_fold
_POLICY_MANIFEST_MINT = GATES.mint_policy_manifest
_POLICY_PREPARE = GATES.prepare_policy_coverage_transition
_POLICY_EVENT_MINT = GATES.mint_policy_coverage_event
_POLICY_FOLD_MINT = GATES.mint_policy_coverage_fold
_CONFLICT_REPORT_MINT = ASSEMBLY.mint_current_claim_conflict_report
_SCOPE_MINT = CATALOG.mint_edge_catalog_scope_manifest
_REVISION_MINT = CATALOG.mint_edge_catalog_revision
_REVISION_SET_VALIDATE = CATALOG.validate_edge_catalog_revision_set
_ITERATIVE_CANONICAL_BYTES = CI.iterative_canonical_bytes
_OPEN_FILE = builtins.open
_SOURCE_PATH = __file__

with _OPEN_FILE(_SOURCE_PATH, "rb") as _source_handle:
    _SOURCE_RAW = _source_handle.read()
_SOURCE_SHA256 = hashlib.sha256(_SOURCE_RAW).hexdigest()

_ROUTE_BINDINGS = (
    (ADMISSION, "A1ConstructionEdgeAdmissionExecution", _ADMISSION_TYPE),
    (ADMISSION, "reopen_admission_execution", _ADMISSION_REOPEN),
    (ADMISSION, "result_reference", _ADMISSION_REFERENCE),
    (BUNDLES, "pack_documents", _BUNDLE_PACK),
    (BUNDLES, "validated_physical_documents", _BUNDLE_VIEWS),
    (GATES, "mint_expected_run_manifest", _EXPECTED_MANIFEST_MINT),
    (GATES, "mint_expected_run_receipt", _EXPECTED_RECEIPT_MINT),
    (GATES, "availability_resource", _AVAILABILITY_RESOURCE),
    (GATES, "mint_availability_scope", _AVAILABILITY_SCOPE_MINT),
    (GATES, "prepare_availability_transition", _AVAILABILITY_PREPARE),
    (GATES, "mint_availability_event", _AVAILABILITY_EVENT_MINT),
    (GATES, "mint_availability_fold", _AVAILABILITY_FOLD_MINT),
    (GATES, "mint_policy_manifest", _POLICY_MANIFEST_MINT),
    (GATES, "prepare_policy_coverage_transition", _POLICY_PREPARE),
    (GATES, "mint_policy_coverage_event", _POLICY_EVENT_MINT),
    (GATES, "mint_policy_coverage_fold", _POLICY_FOLD_MINT),
    (ASSEMBLY, "mint_current_claim_conflict_report", _CONFLICT_REPORT_MINT),
    (CATALOG, "mint_edge_catalog_scope_manifest", _SCOPE_MINT),
    (CATALOG, "mint_edge_catalog_revision", _REVISION_MINT),
    (CATALOG, "validate_edge_catalog_revision_set", _REVISION_SET_VALIDATE),
    (CI, "iterative_canonical_bytes", _ITERATIVE_CANONICAL_BYTES),
    (builtins, "open", _OPEN_FILE),
)


def _require_routes():
    if any(getattr(owner, name, None) is not expected
           for owner, name, expected in _ROUTE_BINDINGS):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog route changed after import")
    try:
        with _OPEN_FILE(_SOURCE_PATH, "rb") as handle:
            current = handle.read()
    except OSError as exc:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog source is unavailable") from exc
    if current != _SOURCE_RAW or hashlib.sha256(current).hexdigest() != (
            _SOURCE_SHA256):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog source changed after import")


def _component_identity(role):
    if role not in _COMPONENT_ROLES:
        raise A1ConstructionEdgeCatalogRejected(
            "unknown A1 edge-catalog component role")
    return CI.mint_identity(
        _COMPONENT_DOMAIN, _COMPONENT_NAMESPACE, {
            "schema": _COMPONENT_SCHEMA,
            "role": role,
            "implementation_source_sha256": _SOURCE_SHA256,
            "released_content_bound_component": False,
            "product_authority": False,
        })


def _dependency_identity(role, source_admission, payload):
    exact = _copy_exact(payload)
    return CI.mint_identity(
        _DEPENDENCY_DOMAIN, _DEPENDENCY_NAMESPACE, {
            "schema": _DEPENDENCY_SCHEMA,
            "role": role,
            "source_proposal_admission": _copy_exact(source_admission),
            "payload": exact,
            "implementation_source_sha256": _SOURCE_SHA256,
            "product_authority": False,
        })


def _identity_reference(identity):
    return K2.canonical_identity_reference(identity)


def _expected_claim_rows(claims):
    rows = []
    for claim in claims:
        identity = (
            claim.get("canonical_identity")
            if isinstance(claim, dict) else None)
        if (
                not isinstance(claim, dict) or
                set(claim) != {"schema", "claim_id", "canonical_identity"} or
                not isinstance(identity, dict) or
                claim["schema"] != CLAIMS.CLAIM_SCHEMA or
                claim["claim_id"] != identity.get("id")):
            raise A1ConstructionEdgeCatalogRejected(
                "A1 expected run contains a non-claim logical record")
        rows.append({
            "schema": GATES.EXPECTED_ITEM_SCHEMA,
            "record_kind": "claim",
            "record": _identity_reference(identity),
        })
    rows.sort(key=CI.canonical_json)
    return rows


def _claim_key(claim):
    try:
        reference = claim["canonical_identity"]["payload"]["assertion"][
            "claim_key"]
        K2.validate_identity_reference(reference)
        return reference["canonical_identity"]
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 admitted edge claim lacks an exact claim key") from exc


def _claims_by_level(admitted):
    result = admitted["result"]
    views = admitted["views"]
    rows = {row["level"]: row for row in result["body"]["members"]}
    if tuple(sorted(rows)) != _LEVELS or len(views) != len(_LEVELS):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 admission changed its exact four-level scope")
    by_level = {}
    for view in views:
        level = view["package"]["body"]["level"]
        if level not in _LEVELS or level in by_level:
            raise A1ConstructionEdgeCatalogRejected(
                "A1 admission views repeat or omit a selected level")
        claim = view["claim"]
        row = rows[level]
        reference = _identity_reference(claim["canonical_identity"])
        if reference != row["proposal_edge_claim"]:
            raise A1ConstructionEdgeCatalogRejected(
                "A1 catalog claim differs from its admission member")
        key = _claim_key(claim)
        if _identity_reference(key) != row["edge_claim_key"]:
            raise A1ConstructionEdgeCatalogRejected(
                "A1 catalog claim key differs from its admission member")
        by_level[level] = {
            "view": view,
            "claim": claim,
            "claim_key": key,
            "admission_member": row,
        }
    if tuple(sorted(by_level)) != _LEVELS:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 catalog does not cover levels 1--4 exactly once")
    return by_level


def _build(admission_execution, *, progress_observer=None):
    _require_routes()
    if type(admission_execution) is not _ADMISSION_TYPE:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge catalog requires the exact proposal-admission capability")

    _observe(progress_observer, "source-proposal-admission-replay", "STARTED")
    admitted = _ADMISSION_REOPEN(admission_execution)
    source_reference = _ADMISSION_REFERENCE(admitted["result"])
    by_level = _claims_by_level(admitted)
    _observe(progress_observer, "source-proposal-admission-replay", "RETURNED")

    claims = [by_level[level]["claim"] for level in _LEVELS]
    claim_identities = [claim["canonical_identity"] for claim in claims]
    claim_identity_by_id = {
        identity["id"]: identity for identity in claim_identities
    }
    claim_keys = [by_level[level]["claim_key"] for level in _LEVELS]
    required_key_refs = sorted(
        [_identity_reference(key) for key in claim_keys],
        key=CI.canonical_json)

    components = {
        role: _component_identity(role) for role in _COMPONENT_ROLES
    }
    component_resolver = {
        identity["id"]: identity for identity in components.values()
    }

    scope_specification = _dependency_identity(
        "selected-edge-scope-specification", source_reference, {
            "levels": list(_LEVELS),
            "required_edge_claim_keys": required_key_refs,
            "scope_semantics":
                "closed_selected_run_not_universal_relation_completeness",
        })
    scope_input = _dependency_identity(
        "selected-edge-scope-input", source_reference, {
            "source_admission_id": admitted["result"]["admission_id"],
            "proposal_claim_ids": sorted(
                identity["id"] for identity in claim_identities),
        })
    dependencies = {
        identity["id"]: identity
        for identity in (scope_specification, scope_input)
    }

    def scope_validator(
            specification, *, scope_inputs, required_edge_claim_keys,
            optional_edge_claim_keys, support_claim_keys, component):
        if (
                specification != scope_specification or
                scope_inputs != [scope_input] or
                required_edge_claim_keys != required_key_refs or
                optional_edge_claim_keys != [] or
                support_claim_keys != [] or
                component != components["edge-catalog-scope-replayer"]):
            raise A1ConstructionEdgeCatalogRejected(
                "independent A1 selected edge scope changed")
        return {
            "schema": CATALOG.EDGE_CATALOG_SCOPE_VERDICT_SCHEMA,
            "scope_profile": _SCOPE_PROFILE,
            "outcome": "COMPLETE_EXACT_SELECTED_EDGE_KEY_SCOPE",
            "scope_specification": _identity_reference(specification),
            "scope_inputs": [_identity_reference(row) for row in scope_inputs],
            "scope_component": _identity_reference(component),
            "required_edge_claim_keys": required_edge_claim_keys,
            "optional_edge_claim_keys": optional_edge_claim_keys,
            "support_claim_keys": support_claim_keys,
            "scope_semantics":
                "closed_selected_run_not_universal_relation_completeness",
            "product_authority": False,
        }

    bootstrap_context = CATALOG.ValidationContext(
        claim_context=admitted["claim_context"],
        edge_context=admitted["edge_context"],
        gate_context=None,
        assembly_context=None,
        dependency_resolver=dependencies,
        component_resolver=component_resolver,
        scope_validators={_SCOPE_PROFILE: scope_validator},
    )
    _observe(progress_observer, "selected-edge-catalog-scope", "STARTED")
    scope = _SCOPE_MINT(
        scope_specification,
        scope_profile=_SCOPE_PROFILE,
        scope_component=components["edge-catalog-scope-replayer"],
        scope_inputs=[scope_input],
        required_edge_claim_keys=claim_keys,
        context=bootstrap_context)
    _observe(progress_observer, "selected-edge-catalog-scope", "RETURNED")
    scope_identity = scope["canonical_identity"]
    dependencies[scope["edge_catalog_scope_id"]] = scope_identity

    run_spec = _dependency_identity(
        "expected-run-specification", source_reference, {
            "edge_catalog_scope": _identity_reference(scope_identity),
            "expected_levels": list(_LEVELS),
        })
    output_contract = _dependency_identity(
        "expected-run-output-contract", source_reference, {
            "root_profile": "four-unchanged-mc4-claim-records",
            "logical_record_kinds": ["claim"],
            "expected_claim_count": len(_LEVELS),
        })
    dependencies.update({
        run_spec["id"]: run_spec,
        output_contract["id"]: output_contract,
    })

    _observe(progress_observer, "expected-run-claim-bundle", "STARTED")
    bundle = _BUNDLE_PACK(claims)
    bundle_roots, logical = _BUNDLE_VIEWS(bundle)
    expected_rows = _expected_claim_rows(claims)
    if (
            _expected_claim_rows(bundle_roots) != expected_rows or
            _expected_claim_rows(logical) != expected_rows):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 claim bundle changed the exact four-claim logical closure")
    _observe(progress_observer, "expected-run-claim-bundle", "RETURNED")

    def expectation_validator(
            resolved_run_spec, *, output_contract, expected_roots,
            expected_logical_closure, component):
        if (
                resolved_run_spec != run_spec or
                output_contract != output_contract_identity or
                expected_roots != expected_rows or
                expected_logical_closure != expected_rows or
                component != components["expected-run-replayer"]):
            raise A1ConstructionEdgeCatalogRejected(
                "independent A1 expected-run closure changed")
        return {
            "schema": GATES.EXPECTATION_VERDICT_SCHEMA,
            "expectation_profile": _EXPECTATION_PROFILE,
            "outcome": "COMPLETE_EXPECTED_ITEM_COVER",
            "run_spec": _identity_reference(resolved_run_spec),
            "output_contract": _identity_reference(output_contract),
            "expectation_component": _identity_reference(component),
            "expected_roots": expected_roots,
            "expected_logical_closure": expected_logical_closure,
        }

    output_contract_identity = output_contract
    gate_context = GATES.ValidationContext(
        claim_context=admitted["claim_context"],
        state_context=admitted["state_context"],
        dependency_resolver=dependencies,
        component_resolver=component_resolver,
        expectation_validators={
            _EXPECTATION_PROFILE: expectation_validator},
        state_fold_resolver={
            admitted["claim_state_fold"]["state_fold_id"]:
                admitted["claim_state_fold"]["canonical_identity"]},
        support_resolver={},
    )
    _observe(progress_observer, "expected-run-manifest", "STARTED")
    expected_manifest = _EXPECTED_MANIFEST_MINT(
        run_spec, output_contract, claims, logical,
        expectation_profile=_EXPECTATION_PROFILE,
        expectation_component=components["expected-run-replayer"],
        context=gate_context)
    _observe(progress_observer, "expected-run-manifest", "RETURNED")
    gate_context = replace(
        gate_context,
        expected_manifest_resolver={
            expected_manifest["expected_manifest_id"]:
                expected_manifest["canonical_identity"]},
        claim_bundle_resolver={
            bundle["bundle_id"]: bundle["canonical_identity"]},
    )
    _observe(progress_observer, "expected-run-receipt", "STARTED")
    expected_receipt = _EXPECTED_RECEIPT_MINT(
        expected_manifest, bundle, context=gate_context)
    _observe(progress_observer, "expected-run-receipt", "RETURNED")

    inventories = {}
    for level in _LEVELS:
        row = by_level[level]
        claim = row["claim"]["canonical_identity"]
        inventories[claim["id"]] = sorted([
            _AVAILABILITY_RESOURCE(
                "claim-assurance-bundle",
                claim["payload"]["assurance_bundle"]),
            _AVAILABILITY_RESOURCE(
                "edge-claim-package",
                row["admission_member"]["edge_claim_package"]),
            _AVAILABILITY_RESOURCE(
                "joined-proposal-admission", source_reference),
        ], key=CI.canonical_json)
    resource_catalog = _dependency_identity(
        "availability-resource-catalog", source_reference, {
            "inventories": [
                {
                    "claim_id": claim_id,
                    "resources": inventories[claim_id],
                }
                for claim_id in sorted(inventories)
            ],
        })
    dependencies[resource_catalog["id"]] = resource_catalog

    def availability_scope_validator(catalog, *, component):
        if (
                catalog != resource_catalog or
                component != components["availability-scope-replayer"]):
            raise A1ConstructionEdgeCatalogRejected(
                "A1 evidence-availability scope changed")
        return {
            "schema": GATES.AVAILABILITY_SCOPE_VERDICT_SCHEMA,
            "scope_profile": _AVAILABILITY_SCOPE_PROFILE,
            "outcome": "CLOSED_RESOURCE_CATALOG",
            "resource_catalog": _identity_reference(catalog),
            "scope_component": _identity_reference(component),
            "product_authority": False,
        }

    availability_scope_identity = None
    availability_support = {}
    availability_support_by_claim = {}
    for level in _LEVELS:
        claim = by_level[level]["claim"]["canonical_identity"]
        observation = _dependency_identity(
            "availability-observation", source_reference, {
                "level": level,
                "claim": _identity_reference(claim),
                "observation":
                    "live_admission_reopen_exposed_complete_claim_context",
            })
        availability_support[observation["id"]] = observation
        availability_support_by_claim[claim["id"]] = observation

    def availability_validator(
            claim, *, availability_scope, to_state, resource_inventory,
            resolved_support, component):
        try:
            expected_claim = claim_identity_by_id[claim["id"]]
            expected_support = availability_support_by_claim[claim["id"]]
        except (KeyError, TypeError) as exc:
            raise A1ConstructionEdgeCatalogRejected(
                "availability replay received a claim outside A1 scope") \
                from exc
        _same_identity(claim, expected_claim, "available A1 edge claim")
        if (
                availability_scope != availability_scope_identity or
                to_state != "AVAILABLE" or
                resource_inventory != inventories[claim["id"]] or
                resolved_support != [expected_support] or
                component != components["availability-observer"]):
            raise A1ConstructionEdgeCatalogRejected(
                "A1 claim evidence availability changed")
        return {
            "schema": GATES.AVAILABILITY_VERDICT_SCHEMA,
            "validator_profile": _AVAILABILITY_PROFILE,
            "outcome": "VALID",
            "target_claim": _identity_reference(claim),
            "availability_scope": _identity_reference(availability_scope),
            "to_state": to_state,
            "resource_inventory": resource_inventory,
            "validated_support": [
                _identity_reference(row) for row in resolved_support],
            "validator_component": _identity_reference(component),
            "scientific_validity_effect": "NONE",
        }

    gate_context = replace(
        gate_context,
        availability_scope_validators={
            _AVAILABILITY_SCOPE_PROFILE: availability_scope_validator},
        availability_validators={
            _AVAILABILITY_PROFILE: availability_validator},
        support_resolver=availability_support,
    )
    _observe(progress_observer, "evidence-availability-scope", "STARTED")
    availability_scope = _AVAILABILITY_SCOPE_MINT(
        resource_catalog,
        scope_profile=_AVAILABILITY_SCOPE_PROFILE,
        scope_component=components["availability-scope-replayer"],
        context=gate_context)
    availability_scope_identity = availability_scope["canonical_identity"]
    _observe(progress_observer, "evidence-availability-scope", "RETURNED")
    gate_context = replace(
        gate_context,
        availability_scope_resolver={
            availability_scope["availability_scope_id"]:
                availability_scope_identity},
    )
    availability_events = []
    availability_event_resolver = {}
    for level in _LEVELS:
        phase = "evidence-availability-event-level-%d" % level
        _observe(progress_observer, phase, "STARTED")
        claim = by_level[level]["claim"]
        assertion = _AVAILABILITY_PREPARE(
            claim, availability_scope, None, "AVAILABLE",
            validator_profile=_AVAILABILITY_PROFILE,
            validator_component=components["availability-observer"],
            resource_inventory=inventories[claim["claim_id"]],
            support=[availability_support_by_claim[claim["claim_id"]]],
            context=gate_context)
        event = _AVAILABILITY_EVENT_MINT(assertion, context=gate_context)
        availability_events.append(event)
        availability_event_resolver[event["event_id"]] = event[
            "canonical_identity"]
        _observe(progress_observer, phase, "RETURNED")
    gate_context = replace(
        gate_context,
        availability_event_resolver=availability_event_resolver,
    )
    _observe(progress_observer, "evidence-availability-fold", "STARTED")
    availability_fold = _AVAILABILITY_FOLD_MINT(
        admitted["claim_state_fold"], availability_scope,
        availability_events=availability_events, context=gate_context)
    _observe(progress_observer, "evidence-availability-fold", "RETURNED")

    policy_input = _dependency_identity(
        "selected-current-policy-input", source_reference, {
            "edge_catalog_scope": _identity_reference(scope_identity),
            "required_edge_claim_keys": required_key_refs,
            "policy_semantics": "all_valid_active_selected_claims_covered",
        })
    dependencies[policy_input["id"]] = policy_input

    def policy_manifest_validator(
            target, *, validation_suite, required_claim_keys,
            optional_claim_keys, policy_inputs, component):
        if (
                target != scope_identity or
                validation_suite !=
                    admitted["validation_suite"]["canonical_identity"] or
                required_claim_keys != required_key_refs or
                optional_claim_keys != [] or
                policy_inputs != [policy_input] or
                component != components["policy-manifest-replayer"]):
            raise A1ConstructionEdgeCatalogRejected(
                "A1 selected current-policy manifest changed")
        return {
            "schema": GATES.POLICY_MANIFEST_VERDICT_SCHEMA,
            "policy_profile": _POLICY_PROFILE,
            "outcome": "COMPLETE_CURRENT_POLICY_SCOPE",
            "target_object": _identity_reference(target),
            "validation_suite": _identity_reference(validation_suite),
            "required_claim_keys": required_claim_keys,
            "optional_claim_keys": optional_claim_keys,
            "policy_inputs": [
                _identity_reference(row) for row in policy_inputs],
            "policy_component": _identity_reference(component),
            "product_authority": False,
        }

    policy_manifest_identity = None
    policy_support = {}
    policy_support_by_claim = {}
    for level in _LEVELS:
        claim = by_level[level]["claim"]["canonical_identity"]
        observation = _dependency_identity(
            "policy-coverage-observation", source_reference, {
                "level": level,
                "claim": _identity_reference(claim),
                "coverage": "selected_required_edge_claim_key",
            })
        policy_support[observation["id"]] = observation
        policy_support_by_claim[claim["id"]] = observation

    def policy_coverage_validator(
            claim, *, policy_manifest, to_state, resolved_support, component):
        try:
            expected_claim = claim_identity_by_id[claim["id"]]
            expected_support = policy_support_by_claim[claim["id"]]
        except (KeyError, TypeError) as exc:
            raise A1ConstructionEdgeCatalogRejected(
                "policy replay received a claim outside A1 scope") from exc
        _same_identity(claim, expected_claim, "policy-covered A1 edge claim")
        if (
                policy_manifest != policy_manifest_identity or
                to_state != "COVERED" or
                resolved_support != [expected_support] or
                component != components["policy-coverage-replayer"]):
            raise A1ConstructionEdgeCatalogRejected(
                "A1 claim policy coverage changed")
        return {
            "schema": GATES.POLICY_VERDICT_SCHEMA,
            "validator_profile": _POLICY_COVERAGE_PROFILE,
            "outcome": "VALID",
            "target_claim": _identity_reference(claim),
            "policy_manifest": _identity_reference(policy_manifest),
            "to_state": to_state,
            "validated_support": [
                _identity_reference(row) for row in resolved_support],
            "validator_component": _identity_reference(component),
            "scientific_validity_effect": "NONE",
        }

    all_support = {**availability_support, **policy_support}
    gate_context = replace(
        gate_context,
        policy_manifest_validators={
            _POLICY_PROFILE: policy_manifest_validator},
        policy_coverage_validators={
            _POLICY_COVERAGE_PROFILE: policy_coverage_validator},
        support_resolver=all_support,
    )
    _observe(progress_observer, "selected-current-policy-manifest", "STARTED")
    policy_manifest = _POLICY_MANIFEST_MINT(
        scope_identity, admitted["validation_suite"],
        policy_profile=_POLICY_PROFILE,
        policy_component=components["policy-manifest-replayer"],
        policy_inputs=[policy_input],
        required_claim_keys=claim_keys,
        context=gate_context)
    policy_manifest_identity = policy_manifest["canonical_identity"]
    _observe(progress_observer, "selected-current-policy-manifest", "RETURNED")
    gate_context = replace(
        gate_context,
        policy_manifest_resolver={
            policy_manifest["policy_manifest_id"]:
                policy_manifest_identity},
    )
    policy_events = []
    policy_event_resolver = {}
    for level in _LEVELS:
        phase = "selected-current-policy-event-level-%d" % level
        _observe(progress_observer, phase, "STARTED")
        claim = by_level[level]["claim"]
        assertion = _POLICY_PREPARE(
            claim, policy_manifest, None, "COVERED",
            validator_profile=_POLICY_COVERAGE_PROFILE,
            validator_component=components["policy-coverage-replayer"],
            support=[policy_support_by_claim[claim["claim_id"]]],
            context=gate_context)
        event = _POLICY_EVENT_MINT(assertion, context=gate_context)
        policy_events.append(event)
        policy_event_resolver[event["event_id"]] = event[
            "canonical_identity"]
        _observe(progress_observer, phase, "RETURNED")
    gate_context = replace(
        gate_context, policy_event_resolver=policy_event_resolver)
    _observe(progress_observer, "selected-current-policy-fold", "STARTED")
    policy_fold = _POLICY_FOLD_MINT(
        admitted["claim_state_fold"], policy_manifest,
        policy_coverage_events=policy_events, context=gate_context)
    _observe(progress_observer, "selected-current-policy-fold", "RETURNED")

    assembly_context = ASSEMBLY.ValidationContext(
        gate_context=gate_context,
        dependency_resolver=dependencies,
        component_resolver=component_resolver,
    )
    _observe(progress_observer, "global-exact-value-conflict-fold", "STARTED")
    conflict_report = _CONFLICT_REPORT_MINT(
        policy_fold, context=assembly_context)
    conflict_body = conflict_report["canonical_identity"]["payload"]
    if (
            conflict_body["conflict_outcome"] != "CONFLICT_FREE" or
            conflict_body["conflicting_key_count"] != 0):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 selected edge scope is not exact-value conflict-free")
    _observe(progress_observer, "global-exact-value-conflict-fold", "RETURNED")

    catalog_context = replace(
        bootstrap_context,
        gate_context=gate_context,
        assembly_context=assembly_context,
        edge_catalog_scope_resolver={
            scope["edge_catalog_scope_id"]: scope_identity},
    )
    _observe(progress_observer, "edge-catalog-revision", "STARTED")
    _observe(progress_observer, "edge-catalog-revision-mint", "STARTED")
    revision = _REVISION_MINT(
        scope,
        claim_state_fold=admitted["claim_state_fold"],
        availability_fold=availability_fold,
        policy_fold=policy_fold,
        conflict_report=conflict_report,
        expected_run_receipts=[expected_receipt],
        context=catalog_context)
    _observe(progress_observer, "edge-catalog-revision-mint", "RETURNED")
    _observe(
        progress_observer, "edge-catalog-revision-set-validation", "STARTED")
    history = _REVISION_SET_VALIDATE([revision], catalog_context)
    _observe(
        progress_observer, "edge-catalog-revision-set-validation", "RETURNED")
    revision_identity = revision["canonical_identity"]
    _same_identity(
        history["active_head"], revision_identity,
        "A1 selected edge-catalog active revision")
    revision_body = revision_identity["payload"]
    product_edges = revision_body["product_current_edges"]
    if (
            len(product_edges) != len(_LEVELS) or
            revision_body["validation_annex_current_edges"] != [] or
            revision_body["current_support_claims"] != [] or
            {row["id"] for row in product_edges} !=
                {identity["id"] for identity in claim_identities} or
            revision_body["product_current_edge_catalog_established"] is not
                False):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 catalog revision changed its four construction-edge partition")
    _observe(progress_observer, "edge-catalog-revision", "RETURNED")

    _observe(progress_observer, "catalog-member-projection", "STARTED")
    product_by_claim = {row["id"]: row for row in product_edges}
    members = []
    for level in _LEVELS:
        phase = "catalog-member-projection-level-%d" % level
        _observe(progress_observer, phase, "STARTED")
        row = by_level[level]
        claim = row["claim"]["canonical_identity"]
        members.append({
            "level": level,
            "proposal_edge_claim": _identity_reference(claim),
            "edge_claim_key": _identity_reference(row["claim_key"]),
            "scientific_edge_key": _copy_exact(
                row["admission_member"]["scientific_edge_key"]),
            "admission_receipt": _copy_exact(
                row["admission_member"]["admission_receipt"]),
            "catalog_current_edge": _copy_exact(
                product_by_claim[claim["id"]]),
        })
        _observe(progress_observer, phase, "RETURNED")
    _observe(progress_observer, "catalog-member-projection", "RETURNED")

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_proposal_admission": source_reference,
        "edge_catalog_scope": _identity_reference(scope_identity),
        "claim_bundle": _identity_reference(bundle["canonical_identity"]),
        "expected_run_receipt": _identity_reference(
            expected_receipt["canonical_identity"]),
        "availability_fold": _identity_reference(
            availability_fold["canonical_identity"]),
        "policy_fold": _identity_reference(policy_fold["canonical_identity"]),
        "conflict_report": _identity_reference(
            conflict_report["canonical_identity"]),
        "edge_catalog_revision": _identity_reference(revision_identity),
        "members": members,
        "levels": list(_LEVELS),
        "member_count": len(members),
        "catalog_current_edge_count": len(product_edges),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    _observe(progress_observer, "catalog-result-content-id", "STARTED")
    catalog_id = _content_id(body)
    _observe(progress_observer, "catalog-result-content-id", "RETURNED")
    _observe(progress_observer, "catalog-result-validation", "STARTED")
    result = _validate_exact_result({
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "catalog_id": catalog_id,
        "body": body,
    }, _minted_catalog_id=catalog_id)
    _observe(progress_observer, "catalog-result-validation", "RETURNED")
    return {
        "result": result,
        "source_admission": admitted,
        "catalog_context": catalog_context,
        "gate_context": gate_context,
        "assembly_context": assembly_context,
        "claim_bundle": bundle,
        "expected_run_manifest": expected_manifest,
        "expected_run_receipt": expected_receipt,
        "availability_scope": availability_scope,
        "availability_events": availability_events,
        "availability_fold": availability_fold,
        "policy_manifest": policy_manifest,
        "policy_events": policy_events,
        "policy_fold": policy_fold,
        "conflict_report": conflict_report,
        "edge_catalog_scope": scope,
        "edge_catalog_revision": revision,
    }


def _validate_exact_result(
        exact, *, _minted_catalog_id=None, progress_observer=None):
    """Validate one exact result object without choosing its copy policy.

    ``_minted_catalog_id`` is private to ``_build``: it is the recursive-oracle
    ID computed on the immediately preceding line, before the body can escape
    or mutate.  Public validation never supplies it and therefore always
    recomputes the scientific content ID independently.
    """

    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "catalog_id",
                "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _RESULT_FIELDS):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog result envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["levels"] != list(_LEVELS) or
            body["member_count"] != len(_LEVELS) or
            body["catalog_current_edge_count"] != len(_LEVELS) or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog result crossed its fixed authority boundary")
    if _minted_catalog_id is None:
        _observe(
            progress_observer,
            "catalog-result-content-id-validation", "STARTED")
        expected_catalog_id = _content_id(body)
        _observe(
            progress_observer,
            "catalog-result-content-id-validation", "RETURNED")
    else:
        expected_catalog_id = _minted_catalog_id
    if exact["catalog_id"] != expected_catalog_id:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog result crossed its fixed authority boundary")
    try:
        CONTRACT._validate_artifact_reference(
            body["source_proposal_admission"])
        if body["source_proposal_admission"]["artifact_schema"] != (
                ADMISSION.SCHEMA):
            raise ValueError("source proposal admission changed schema")
        for field in (
                "edge_catalog_scope", "claim_bundle",
                "expected_run_receipt", "availability_fold", "policy_fold",
                "conflict_report", "edge_catalog_revision"):
            K2.validate_identity_reference(body[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog result has an invalid exact reference") from exc
    members = body["members"]
    if (
            not isinstance(members, list) or
            [row.get("level") for row in members
             if isinstance(row, dict)] != list(_LEVELS) or
            any(not isinstance(row, dict) or set(row) != _MEMBER_FIELDS
                for row in members)):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog member accounting changed")
    for row in members:
        try:
            for field in _MEMBER_FIELDS - {"level"}:
                K2.validate_identity_reference(row[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise A1ConstructionEdgeCatalogRejected(
                "A1 edge-catalog member has an invalid exact reference") \
                from exc
    return exact


def validate_result(document, *, progress_observer=None):
    _observe(progress_observer, "catalog-result-exact-copy", "STARTED")
    exact = _copy_exact(document)
    _observe(progress_observer, "catalog-result-exact-copy", "RETURNED")
    _observe(
        progress_observer, "catalog-result-structure-validation", "STARTED")
    exact = _validate_exact_result(
        exact, progress_observer=progress_observer)
    _observe(
        progress_observer, "catalog-result-structure-validation", "RETURNED")
    return exact


def result_reference(document, *, progress_observer=None):
    exact = validate_result(
        document, progress_observer=progress_observer)
    _observe(
        progress_observer,
        "catalog-result-reference-canonicalization", "STARTED")
    raw = CI.canonical_bytes(exact)
    _observe(
        progress_observer,
        "catalog-result-reference-canonicalization", "RETURNED")
    return CONTRACT.artifact_reference(exact["catalog_id"], SCHEMA, raw)


_EXECUTION_FACTORY_TOKEN = object()


class A1ConstructionEdgeCatalogExecution:
    """Immutable process-local selected four-edge catalog capability."""

    __slots__ = (
        "_admission", "_result_raw", "_retained_raws", "_sealed")

    def __init__(
            self, admission_execution, built, *, progress_observer=None,
            _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise A1ConstructionEdgeCatalogRejected(
                "A1 edge catalog lacks its exact factory")
        result_raw, retained_raws = _sealed_bytes(
            built, progress_observer=progress_observer)
        object.__setattr__(self, "_admission", admission_execution)
        object.__setattr__(self, "_result_raw", result_raw)
        object.__setattr__(self, "_retained_raws", retained_raws)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("A1 edge-catalog executions are immutable")

    def __reduce__(self):
        raise TypeError("A1 edge-catalog executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("A1 edge-catalog executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))


def build_a1_construction_edge_catalog(
        admission_execution, *, progress_observer=None):
    built = _build(
        admission_execution, progress_observer=progress_observer)
    return A1ConstructionEdgeCatalogExecution(
        admission_execution, built, progress_observer=progress_observer,
        _factory_token=_EXECUTION_FACTORY_TOKEN)


def _retention_bytes(value):
    """Materialize exact bytes linearly after scientific validation closes."""

    return _ITERATIVE_CANONICAL_BYTES(value)


def _retained_bytes(built, *, progress_observer=None):
    retained = []
    for key in _RETAINED_KEYS:
        phase = "retained-canonicalization:" + key
        _observe(progress_observer, phase, "STARTED")
        value = built[key]
        raw = (
            tuple(_retention_bytes(row) for row in value)
            if isinstance(value, list) else _retention_bytes(value))
        retained.append((key, raw))
        _observe(progress_observer, phase, "RETURNED")
    return tuple(retained)


def _sealed_bytes(built, *, progress_observer=None):
    _observe(progress_observer, "catalog-result-canonicalization", "STARTED")
    result_raw = _retention_bytes(built["result"])
    _observe(progress_observer, "catalog-result-canonicalization", "RETURNED")
    retained_raws = _retained_bytes(
        built, progress_observer=progress_observer)
    return result_raw, retained_raws


def _validated_build(execution, *, progress_observer=None):
    if type(execution) is not A1ConstructionEdgeCatalogExecution:
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog validation requires its exact capability")
    built = _build(
        execution._admission, progress_observer=progress_observer)
    result_raw, retained_raws = _sealed_bytes(
        built, progress_observer=progress_observer)
    if (
            result_raw != execution._result_raw or
            retained_raws != execution._retained_raws):
        raise A1ConstructionEdgeCatalogRejected(
            "A1 edge-catalog execution changed after issuance")
    return built


def validate_execution(execution, *, progress_observer=None):
    return _validated_build(
        execution, progress_observer=progress_observer)["result"]


def reopen_catalog_execution(execution, *, progress_observer=None):
    """Return exact proposal catalog documents and runtime-only contexts."""
    return _validated_build(
        execution, progress_observer=progress_observer)
