"""Evidence-backed proposal admission for the exact four A1 construction edges.

The upstream edge packages retain proposal-only MC-4 claims whose own proof is
structural.  The separate four-edge join proves that those unchanged claims
name the same complete presentations and F/R outputs as the independently
replayed A1 formula, general verifier, C6, C7, and typed closure.

This adapter consumes that live join capability and applies the existing
``atlas_claim_state`` admission machinery to exactly those four claims.  It
creates one selected-scope proposal validation suite, four admission receipts,
one closed admission manifest, and one baseline state fold.  Nothing is
released or serialized as a standalone authority.  Catalog assembly, conflict
closure, P2 adequacy, ADR-0050 projection, writer, and product work remain
downstream.
"""

from __future__ import annotations

import builtins
import hashlib
from collections.abc import Mapping
from dataclasses import replace

import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import atlas_edge_record as EDGES
import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_a1_construction_edge_claim as EDGE
import solver_verifier_cr1_a1_construction_edge_replay_join as JOIN


SCHEMA = "scientific-cr1-a1-construction-edge-admission@v1-candidate"
AUTHORITY = (
    "proposal_scientific_admission_of_four_joined_a1_construction_edges_"
    "no_release_no_catalog_no_product")
RESULT_PREFIX = "cr1-a1-construction-edge-admission-sha256-"
RESULT_TAG = "autotqft-cr1-a1-construction-edge-admission@v1"

_LEVELS = (1, 2, 3, 4)
_COMPONENT_DOMAIN = (
    "autotqft.atlas.a1-construction-edge-admission-component@v1")
_COMPONENT_NAMESPACE = "EA"
_COMPONENT_SCHEMA = "a1-construction-edge-admission-component@v1"

_TRUE_FIELDS = (
    "source_evidence_join_revalidated",
    "exact_four_claim_scope_reopened",
    "unchanged_proposal_claims_retained",
    "proposal_validation_suite_role_cover_complete",
    "proposal_admission_receipts_established",
    "proposal_closed_admission_manifest_established",
    "proposal_baseline_valid_active_state_fold_established",
    "category_algebra_not_recomputed_by_admission",
)

_FALSE_FIELDS = (
    "proposal_edge_replaced",
    "standalone_durable_authority",
    "released_scientific_edge_admission_established",
    "selected_edge_catalog_scope_established",
    "edge_conflict_resolution_established",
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
    "edge_claim_package",
    "proposal_edge_claim",
    "edge_claim_key",
    "scientific_edge_key",
    "admission_receipt",
    "braided_source_sp2_identity",
}

_RESULT_FIELDS = {
    "activation",
    "authority",
    "source_evidence_join",
    "validation_suite",
    "admission_manifest",
    "claim_state_fold",
    "members",
    "levels",
    "member_count",
    "admission_receipt_count",
    *_TRUE_FIELDS,
    *_FALSE_FIELDS,
}


class A1ConstructionEdgeAdmissionRejected(ValueError):
    """The joined A1 edge claims failed exact proposal admission."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission value is not exact JSON") from exc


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
        raise A1ConstructionEdgeAdmissionRejected(
            label + " is not an exact identity") from exc
    if not same:
        raise A1ConstructionEdgeAdmissionRejected(
            label + " differs from its selected identity")


def _same_output(values, label):
    if not values:
        raise A1ConstructionEdgeAdmissionRejected(label + " has no validator")
    first = values[0]
    if any(CI.canonical_bytes(value) != CI.canonical_bytes(first)
           for value in values[1:]):
        raise A1ConstructionEdgeAdmissionRejected(
            label + " validators returned unequal exact outcomes")
    return first


_JOIN_TYPE = JOIN.A1ConstructionEdgeReplayJoinExecution
_JOIN_VALIDATE = JOIN.validate_execution
_JOIN_REOPEN = JOIN.reopen_join_sources
_EDGE_REOPEN = EDGE.reopen_resolved_atlas_claim
_CLAIM_VALIDATE = CLAIMS.validate_claim_record
_SUITE_MINT = STATE.mint_validation_suite
_RECEIPT_MINT = STATE.mint_admission_receipt
_MANIFEST_MINT = STATE.mint_admission_manifest
_STATE_MINT = STATE.mint_state_fold
_STATE_VALIDATE = STATE.validate_state_fold
_SUITE_ROLES_AT = STATE.validation_suite_roles
_SUITE_ROLES = _SUITE_ROLES_AT()
_OPEN_FILE = builtins.open
_SOURCE_PATH = __file__

with _OPEN_FILE(_SOURCE_PATH, "rb") as _source_handle:
    _SOURCE_RAW = _source_handle.read()
_SOURCE_SHA256 = hashlib.sha256(_SOURCE_RAW).hexdigest()

_ROUTE_BINDINGS = (
    (JOIN, "A1ConstructionEdgeReplayJoinExecution", _JOIN_TYPE),
    (JOIN, "validate_execution", _JOIN_VALIDATE),
    (JOIN, "reopen_join_sources", _JOIN_REOPEN),
    (EDGE, "reopen_resolved_atlas_claim", _EDGE_REOPEN),
    (CLAIMS, "validate_claim_record", _CLAIM_VALIDATE),
    (STATE, "mint_validation_suite", _SUITE_MINT),
    (STATE, "mint_admission_receipt", _RECEIPT_MINT),
    (STATE, "mint_admission_manifest", _MANIFEST_MINT),
    (STATE, "mint_state_fold", _STATE_MINT),
    (STATE, "validate_state_fold", _STATE_VALIDATE),
    (STATE, "validation_suite_roles", _SUITE_ROLES_AT),
    (builtins, "open", _OPEN_FILE),
)


def _require_routes():
    if any(getattr(owner, name, None) is not expected
           for owner, name, expected in _ROUTE_BINDINGS):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission route changed after import")
    try:
        with _OPEN_FILE(_SOURCE_PATH, "rb") as handle:
            current = handle.read()
    except OSError as exc:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission source is unavailable") from exc
    if current != _SOURCE_RAW or hashlib.sha256(current).hexdigest() != (
            _SOURCE_SHA256):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission source changed after import")


def _merge_identity_maps(values, label):
    merged = {}
    for value in values:
        if not isinstance(value, Mapping):
            raise A1ConstructionEdgeAdmissionRejected(
                label + " is not a closed identity resolver")
        for identity_id, identity in value.items():
            if identity_id != identity.get("id"):
                raise A1ConstructionEdgeAdmissionRejected(
                    label + " address differs from its identity")
            prior = merged.get(identity_id)
            if prior is not None:
                _same_identity(prior, identity, label)
            else:
                merged[identity_id] = identity
    return merged


def _owner_index(contexts, resolver_name, label):
    index = {}
    for context in contexts:
        resolver = getattr(context, resolver_name)
        if not isinstance(resolver, Mapping):
            raise A1ConstructionEdgeAdmissionRejected(
                label + " is not a closed resolver")
        for identity_id, identity in resolver.items():
            if identity_id != identity.get("id"):
                raise A1ConstructionEdgeAdmissionRejected(
                    label + " address differs from its identity")
            rows = index.setdefault(identity_id, [])
            if rows:
                _same_identity(rows[0][1], identity, label)
            rows.append((context, identity))
    return index


def _owners(index, identity, label):
    try:
        CI.validate_identity(identity)
        rows = index[identity["id"]]
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeAdmissionRejected(
            label + " is outside the selected four-edge scope") from exc
    for _context, expected in rows:
        _same_identity(expected, identity, label)
    return [context for context, _expected in rows]


def _call_identity_validators(
        index, identity, validators_name, validator_key, label, **kwargs):
    results = []
    for context in _owners(index, identity, label):
        validators = getattr(context, validators_name)
        validator = (
            validators.get(validator_key)
            if isinstance(validators, Mapping) else None)
        if not callable(validator):
            raise A1ConstructionEdgeAdmissionRejected(
                label + " lacks its exact validator")
        results.append(validator(_copy_exact(identity), **kwargs))
    return _same_output(results, label)


def _claim_key_from_assertion(assertion):
    try:
        reference = assertion["claim_key"]
        K2.validate_identity_reference(reference)
        return reference["canonical_identity"]
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeAdmissionRejected(
            "edge assertion lacks its exact claim key") from exc


def _edge_key_from_claim_key(claim_key):
    try:
        reference = claim_key["payload"]["subject"]
        K2.validate_identity_reference(reference)
        return reference["canonical_identity"]
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeAdmissionRejected(
            "edge claim key lacks its scientific edge key") from exc


def _composite_contexts(views):
    claim_contexts = [view["claim_context"] for view in views]
    edge_contexts = [view["edge_context"] for view in views]

    claim_subjects = _merge_identity_maps(
        [context.subject_resolver for context in claim_contexts],
        "A1 claim subject resolver")
    claim_dependencies = _merge_identity_maps(
        [context.dependency_resolver for context in claim_contexts],
        "A1 claim dependency resolver")
    claims = _merge_identity_maps(
        [{view["claim"]["claim_id"]: view["claim"]["canonical_identity"]}
         for view in views], "A1 selected claim resolver")
    subject_owners = _owner_index(
        claim_contexts, "subject_resolver", "A1 claim subject")
    dependency_owners = _owner_index(
        claim_contexts, "dependency_resolver", "A1 claim dependency")

    proof_loaders = {}
    proof_replayers = {}
    parser = None
    for view in views:
        context = view["claim_context"]
        path = view["package"]["body"]["edge_proof_path"]
        loader = context.artifact_loaders.get(EDGE.LOCATOR_PROFILE)
        local_parser = context.artifact_parsers.get(EDGE.PARSER_PROFILE)
        replayer = context.evidence_replayers.get(EDGE.REPLAY_PROFILE)
        if not all(callable(value) for value in (loader, local_parser, replayer)):
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge claim lacks its exact proof replay route")
        raw = loader(path)
        parsed = local_parser(raw, artifact_profile=EDGE.PROOF_SCHEMA)
        proof_key = CI.canonical_json(parsed)
        if path in proof_loaders or proof_key in proof_replayers:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge proofs are not one-to-one with selected claims")
        proof_loaders[path] = bytes(raw)
        proof_replayers[proof_key] = replayer
        if parser is None:
            parser = local_parser

    def subject_validator(identity, *, subject_kind):
        return _call_identity_validators(
            subject_owners, identity, "subject_validators", subject_kind,
            "A1 edge claim subject", subject_kind=subject_kind)

    def dependency_validator(identity, *, role):
        try:
            validator_key = identity["domain"]
        except (KeyError, TypeError) as exc:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 claim dependency lacks a domain") from exc
        return _call_identity_validators(
            dependency_owners, identity, "dependency_validators",
            validator_key, "A1 edge claim dependency", role=role)

    def proof_loader(path):
        try:
            return bytes(proof_loaders[path])
        except KeyError as exc:
            raise OSError("A1 edge proof is outside the selected scope") from exc

    def proof_parser(raw, *, artifact_profile):
        return parser(raw, artifact_profile=artifact_profile)

    def proof_replayer(parsed):
        try:
            validator = proof_replayers[CI.canonical_json(parsed)]
        except (KeyError, TypeError, ValueError) as exc:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge proof is outside the selected scope") from exc
        return validator(_copy_exact(parsed))

    def proposition_validator(assertion):
        claim_key = _claim_key_from_assertion(assertion)
        edge_key = _edge_key_from_claim_key(claim_key)
        results = []
        for context in _owners(
                subject_owners, edge_key, "A1 edge proposition subject"):
            validator = context.proposition_validators.get((
                EDGES.EDGE_PROPOSITION_SECTION,
                EDGES.EDGE_PROPOSITION_ID))
            if not callable(validator):
                raise A1ConstructionEdgeAdmissionRejected(
                    "A1 edge proposition lacks its exact validator")
            results.append(validator(_copy_exact(assertion)))
        return _same_output(results, "A1 edge proposition")

    def primary_artifact_validator(
            identity, *, artifact_profile, artifact_binding):
        return _call_identity_validators(
            dependency_owners, identity, "primary_artifact_validators",
            artifact_profile, "A1 edge witness artifact",
            artifact_profile=artifact_profile,
            artifact_binding=_copy_exact(artifact_binding))

    edge_endpoints = _merge_identity_maps(
        [context.endpoint_resolver for context in edge_contexts],
        "A1 edge endpoint resolver")
    edge_dependencies = _merge_identity_maps(
        [context.dependency_resolver for context in edge_contexts],
        "A1 edge dependency resolver")
    endpoint_owners = _owner_index(
        edge_contexts, "endpoint_resolver", "A1 edge endpoint")
    edge_dependency_owners = _owner_index(
        edge_contexts, "dependency_resolver", "A1 edge dependency")

    def endpoint_validator(identity, *, endpoint_profile, subject_kind):
        return _call_identity_validators(
            endpoint_owners, identity, "endpoint_validators",
            endpoint_profile, "A1 edge endpoint",
            endpoint_profile=endpoint_profile, subject_kind=subject_kind)

    def edge_dependency_validator(identity, *, role):
        try:
            validator_key = identity["domain"]
        except (KeyError, TypeError) as exc:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge dependency lacks a domain") from exc
        return _call_identity_validators(
            edge_dependency_owners, identity, "dependency_validators",
            validator_key, "A1 edge dependency", role=role)

    def witness_validator(identity, *, edge_profile, evidence_policy):
        return _call_identity_validators(
            edge_dependency_owners, identity, "witness_validators",
            edge_profile["id"], "A1 edge witness",
            edge_profile=_copy_exact(edge_profile),
            evidence_policy=evidence_policy)

    edge_context = EDGES.EdgeValidationContext(
        endpoint_resolver=edge_endpoints,
        endpoint_validators={
            profile: endpoint_validator
            for profile in ("construction_presentation", "braided_parent")
        },
        dependency_resolver=edge_dependencies,
        dependency_validators={
            EDGE.METHOD_DOMAIN: edge_dependency_validator,
            EDGE.SUPPORT_DOMAIN: edge_dependency_validator,
        },
        witness_validators={
            views[0]["package"]["body"]["edge_profile"]: witness_validator,
        },
    )
    claim_context = CLAIMS.ValidationContext(
        subject_resolver=claim_subjects,
        subject_validators={EDGES.EDGE_SUBJECT_KIND: subject_validator},
        dependency_resolver=claim_dependencies,
        dependency_validators={EDGE.METHOD_DOMAIN: dependency_validator},
        artifact_loaders={EDGE.LOCATOR_PROFILE: proof_loader},
        artifact_parsers={EDGE.PARSER_PROFILE: proof_parser},
        evidence_replayers={EDGE.REPLAY_PROFILE: proof_replayer},
        proposition_validators={
            (EDGES.EDGE_PROPOSITION_SECTION, EDGES.EDGE_PROPOSITION_ID):
                proposition_validator,
        },
        assessment_validators={},
        primary_artifact_validators={
            EDGES.EDGE_ARTIFACT_PROFILE: primary_artifact_validator,
        },
        claim_resolver=claims,
        attempt_resolver={},
        assessment_resolver={},
    )
    for view in views:
        _CLAIM_VALIDATE(view["claim"], claim_context)
        wanted = EDGES.project_edge_claim(
            view["claim"], claim_context=claim_context,
            edge_context=edge_context)
        if wanted != view["projection"]:
            raise A1ConstructionEdgeAdmissionRejected(
                "composite A1 context changed an edge projection")
    return claim_context, edge_context


def _component_identity(role):
    return CI.mint_identity(
        _COMPONENT_DOMAIN, _COMPONENT_NAMESPACE, {
            "schema": _COMPONENT_SCHEMA,
            "role": role,
            "implementation_source_sha256": _SOURCE_SHA256,
            "released_content_bound_component": False,
            "product_authority": False,
        })


def _open_views(join_execution):
    if type(join_execution) is not _JOIN_TYPE:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge admission requires the exact evidence-join capability")
    join_result, edges, _closure = _JOIN_REOPEN(join_execution)
    join_rows = {row["level"]: row for row in join_result["body"]["members"]}
    if tuple(sorted(join_rows)) != _LEVELS or len(edges) != len(_LEVELS):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 evidence join changed its exact four-level scope")
    views = {}
    for edge in edges:
        view = _EDGE_REOPEN(edge)
        level = view["package"]["body"]["level"]
        if level not in _LEVELS or level in views:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge packages repeat or omit a selected level")
        row = join_rows[level]
        if EDGE.package_reference(view["package"]) != row[
                "edge_claim_package"]:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 admission package differs from the evidence join")
        claim_reference = view["package"]["body"]["edge_claim"]
        if claim_reference != row["proposal_edge_claim"]:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 admission claim differs from the evidence join")
        if edge.artifact_bytes(claim_reference["artifact_id"]) != (
                CI.canonical_bytes(view["claim"])):
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 admission claim bytes differ from the evidence join")
        views[level] = view
    if tuple(sorted(views)) != _LEVELS:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 admission does not cover levels 1--4 exactly once")
    return join_result, [views[level] for level in _LEVELS]


def _build(join_execution, *, progress_observer=None):
    _require_routes()
    _observe(progress_observer, "source-evidence-join-replay", "STARTED")
    join_result, views = _open_views(join_execution)
    _observe(progress_observer, "source-evidence-join-replay", "RETURNED")
    _observe(progress_observer, "composite-atlas-context", "STARTED")
    claim_context, edge_context = _composite_contexts(views)
    _observe(progress_observer, "composite-atlas-context", "RETURNED")

    components = {
        role: _component_identity(role)
        for role in _SUITE_ROLES
    }
    component_resolver = {
        identity["id"]: identity for identity in components.values()
    }

    def component_validator(identity, *, role):
        try:
            expected = components[role]
        except KeyError as exc:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 admission received an unknown validator role") from exc
        _same_identity(identity, expected, "A1 admission validator component")
        return {
            "schema": STATE.VALIDATOR_COMPONENT_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_component": identity,
        }

    claims = {
        view["claim"]["claim_id"]: view["claim"]["canonical_identity"]
        for view in views
    }
    suite_holder = {}

    def admission_validator(
            claim, *, assurance_bundle, validation_suite):
        try:
            expected = claims[claim["id"]]
            suite_identity = suite_holder["identity"]
        except (KeyError, TypeError) as exc:
            raise A1ConstructionEdgeAdmissionRejected(
                "admission attempted a claim outside the joined scope") from exc
        _same_identity(claim, expected, "A1 admitted edge claim")
        _same_identity(
            assurance_bundle,
            expected["payload"]["assurance_bundle"]["canonical_identity"],
            "A1 admitted claim assurance bundle")
        _same_identity(
            validation_suite, suite_identity, "A1 admission validation suite")
        return {
            "schema": STATE.ADMISSION_VERDICT_SCHEMA,
            "claim": K2.canonical_identity_reference(claim),
            "assurance_bundle": K2.canonical_identity_reference(
                assurance_bundle),
            "validation_suite": K2.canonical_identity_reference(
                validation_suite),
            "outcome": "PROPOSAL_VALIDATED_NOT_RELEASED",
            "product_authority": False,
        }

    state_context = STATE.ValidationContext(
        claim_context=claim_context,
        component_resolver=component_resolver,
        component_validators={
            role: component_validator for role in components
        },
        admission_validator=admission_validator,
        admission_resolver={},
        admission_manifest_resolver={},
        impact_proof_resolver={},
        validity_event_resolver={},
        lifecycle_event_resolver={},
        support_resolver={},
        validity_cause_validators={},
        lifecycle_cause_validators={},
    )
    _observe(progress_observer, "proposal-validation-suite", "STARTED")
    suite = _SUITE_MINT(components, context=state_context)
    _observe(progress_observer, "proposal-validation-suite", "RETURNED")
    suite_holder["identity"] = suite["canonical_identity"]
    state_context = replace(
        state_context,
        validation_suite_resolver={
            suite["validation_suite_id"]: suite["canonical_identity"]})

    receipts = []
    for level, view in zip(_LEVELS, views):
        phase = "proposal-admission-receipt-level-%d" % level
        _observe(progress_observer, phase, "STARTED")
        receipts.append(_RECEIPT_MINT(
            view["claim"], suite, context=state_context))
        _observe(progress_observer, phase, "RETURNED")
    state_context = replace(
        state_context,
        admission_resolver={
            receipt["receipt_id"]: receipt["canonical_identity"]
            for receipt in receipts
        })
    _observe(progress_observer, "proposal-admission-manifest", "STARTED")
    manifest = _MANIFEST_MINT(receipts, context=state_context)
    _observe(progress_observer, "proposal-admission-manifest", "RETURNED")
    state_context = replace(
        state_context,
        admission_manifest_resolver={
            manifest["manifest_id"]: manifest["canonical_identity"]})
    _observe(progress_observer, "proposal-claim-state-fold", "STARTED")
    state_fold = _STATE_MINT(manifest, context=state_context)
    _STATE_VALIDATE(state_fold, state_context)
    _observe(progress_observer, "proposal-claim-state-fold", "RETURNED")

    state_rows = state_fold["canonical_identity"]["payload"]["claim_states"]
    if (
            len(state_rows) != len(_LEVELS) or
            any(row["effective_validity"] != "VALID" or
                row["lifecycle_state"] != "ACTIVE" for row in state_rows)):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 admission state fold is not exactly four VALID/ACTIVE claims")

    join_rows = {
        row["level"]: row for row in join_result["body"]["members"]
    }
    receipt_by_claim = {
        receipt["canonical_identity"]["payload"]["claim"]["id"]: receipt
        for receipt in receipts
    }
    members = []
    for level, view in zip(_LEVELS, views):
        claim = view["claim"]["canonical_identity"]
        claim_key = _claim_key_from_assertion(claim["payload"]["assertion"])
        edge_key = _edge_key_from_claim_key(claim_key)
        members.append({
            "level": level,
            "edge_claim_package": _copy_exact(
                join_rows[level]["edge_claim_package"]),
            "proposal_edge_claim": K2.canonical_identity_reference(claim),
            "edge_claim_key": K2.canonical_identity_reference(claim_key),
            "scientific_edge_key": K2.canonical_identity_reference(edge_key),
            "admission_receipt": K2.canonical_identity_reference(
                receipt_by_claim[claim["id"]]["canonical_identity"]),
            "braided_source_sp2_identity": _copy_exact(
                join_rows[level]["braided_source_sp2_identity"]),
        })

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_evidence_join": JOIN.result_reference(join_result),
        "validation_suite": K2.canonical_identity_reference(
            suite["canonical_identity"]),
        "admission_manifest": K2.canonical_identity_reference(
            manifest["canonical_identity"]),
        "claim_state_fold": K2.canonical_identity_reference(
            state_fold["canonical_identity"]),
        "members": members,
        "levels": list(_LEVELS),
        "member_count": len(members),
        "admission_receipt_count": len(receipts),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = validate_result({
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "admission_id": _content_id(body),
        "body": body,
    })
    return {
        "result": result,
        "views": views,
        "claim_context": claim_context,
        "edge_context": edge_context,
        "state_context": state_context,
        "validation_suite": suite,
        "admission_receipts": receipts,
        "admission_manifest": manifest,
        "claim_state_fold": state_fold,
    }


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except A1ConstructionEdgeAdmissionRejected:
        raise
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "admission_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _RESULT_FIELDS):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission result envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["levels"] != list(_LEVELS) or
            body["member_count"] != len(_LEVELS) or
            body["admission_receipt_count"] != len(_LEVELS) or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS) or
            exact["admission_id"] != _content_id(body)):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission result crossed its fixed authority boundary")
    try:
        CONTRACT._validate_artifact_reference(body["source_evidence_join"])
        for field in (
                "validation_suite", "admission_manifest", "claim_state_fold"):
            K2.validate_identity_reference(body[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission result has an invalid source reference") from exc
    members = body["members"]
    if (
            not isinstance(members, list) or
            [row.get("level") for row in members
             if isinstance(row, dict)] != list(_LEVELS) or
            any(not isinstance(row, dict) or set(row) != _MEMBER_FIELDS
                for row in members)):
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission member accounting changed")
    for row in members:
        try:
            CONTRACT._validate_artifact_reference(row["edge_claim_package"])
            for field in (
                    "proposal_edge_claim", "edge_claim_key",
                    "scientific_edge_key", "admission_receipt"):
                K2.validate_identity_reference(row[field])
            K2.validate_spine_identity(
                row["braided_source_sp2_identity"], expected_level="R")
        except (KeyError, TypeError, ValueError) as exc:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge-admission member has an invalid exact reference") \
                from exc
    return exact


def result_reference(document):
    """Return the exact content-bound reference owned by this adapter."""
    exact = validate_result(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["admission_id"], SCHEMA, raw)


_EXECUTION_FACTORY_TOKEN = object()


class A1ConstructionEdgeAdmissionExecution:
    """Immutable process-local four-edge admission capability."""

    __slots__ = (
        "_join", "_result_raw", "_suite_raw", "_receipt_raws",
        "_manifest_raw", "_state_fold_raw", "_sealed")

    def __init__(self, join_execution, built, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise A1ConstructionEdgeAdmissionRejected(
                "A1 edge admission lacks its exact factory")
        object.__setattr__(self, "_join", join_execution)
        object.__setattr__(
            self, "_result_raw", CI.canonical_bytes(built["result"]))
        object.__setattr__(
            self, "_suite_raw", CI.canonical_bytes(built["validation_suite"]))
        object.__setattr__(self, "_receipt_raws", tuple(
            CI.canonical_bytes(row) for row in built["admission_receipts"]))
        object.__setattr__(
            self, "_manifest_raw", CI.canonical_bytes(
                built["admission_manifest"]))
        object.__setattr__(
            self, "_state_fold_raw", CI.canonical_bytes(
                built["claim_state_fold"]))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("A1 edge-admission executions are immutable")

    def __reduce__(self):
        raise TypeError("A1 edge-admission executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("A1 edge-admission executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))


def build_a1_construction_edge_admission(
        join_execution, *, progress_observer=None):
    built = _build(join_execution, progress_observer=progress_observer)
    return A1ConstructionEdgeAdmissionExecution(
        join_execution, built, _factory_token=_EXECUTION_FACTORY_TOKEN)


def _validated_build(execution):
    if type(execution) is not A1ConstructionEdgeAdmissionExecution:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission validation requires its exact capability")
    built = _build(execution._join)
    exact = (
        CI.canonical_bytes(built["result"]),
        CI.canonical_bytes(built["validation_suite"]),
        tuple(CI.canonical_bytes(row)
              for row in built["admission_receipts"]),
        CI.canonical_bytes(built["admission_manifest"]),
        CI.canonical_bytes(built["claim_state_fold"]),
    )
    retained = (
        execution._result_raw,
        execution._suite_raw,
        execution._receipt_raws,
        execution._manifest_raw,
        execution._state_fold_raw,
    )
    if exact != retained:
        raise A1ConstructionEdgeAdmissionRejected(
            "A1 edge-admission execution changed after issuance")
    return built


def validate_execution(execution):
    return _validated_build(execution)["result"]


def reopen_admission_execution(execution):
    """Return exact proposal-admission documents and runtime-only contexts."""
    built = _validated_build(execution)
    return {
        key: built[key]
        for key in (
            "result", "views", "claim_context", "edge_context",
            "state_context", "validation_suite", "admission_receipts",
            "admission_manifest", "claim_state_fold")
    }
