"""Selected-proposal origin support for the ADR-0042 release candidate.

Category membership and mathematical category identity remain route and
origin independent.  This module records a separate operational-provenance
proposition: for one exact membership/assurance occurrence, which complete
set of proposal origins owned the exact proposal selected by that assurance's
source route.  The set is derived from the closed source bytes; callers cannot
provide, truncate, or summarize it.

The partition support record covers every membership-assurance obligation in
one assurance-qualified partition.  Both records are candidate-only.  They do
not infer scientific construction edges and grant no release, scientific,
current-view, writer, product, census, novelty, or genesis authority.
"""

import copy
import hashlib
from functools import lru_cache
import json
import os

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import identity_domain_registry as IDR
import identity_domain_registry_current_candidate as IDENTITIES
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_proposal_adapters as PROPOSAL


ORIGIN_SUPPORT_SCHEMA = (
    "scientific-category-release-membership-proposal-origin-support@"
    "v1-candidate")
PARTITION_ORIGIN_SUPPORT_SCHEMA = (
    "scientific-category-release-partition-origin-support-qualification@"
    "v1-candidate")

ORIGIN_SUPPORT_BODY_SCHEMA = (
    "scientific-category-release-membership-proposal-origin-support-body@v1")
PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA = (
    "scientific-category-release-partition-origin-support-"
    "qualification-body@v1")
ORIGIN_SUPPORT_ROW_SCHEMA = (
    "scientific-category-release-qualified-membership-origin-support@v1")
CR1_MEMBERSHIP_RECEIPT_SCHEMA = (
    "scientific-cr1-category-membership-receipt@v1-candidate")
INDEPENDENT_C7_REPLAY_SCHEMA = (
    "scientific-cr1-independent-c7-replay@v1-candidate")
PRESENTATION_EVIDENCE_SCHEMA = (
    "scientific-verification-receipt-adapter-record@v1-candidate")

_NO_AUTHORITY_FIELDS = QUAL._NO_AUTHORITY_FIELDS

_PROFILE_DESCRIPTORS = {
    ORIGIN_SUPPORT_SCHEMA: {
        "object_kind": (
            "scientific_category_release_membership_proposal_origin_support"),
        "identity_profile": (
            "scientific-category-release-membership-proposal-origin-"
            "support-body@v1"),
        "equivalence_ruleset": (
            "exact-route-selected-proposal-origin-set-body-equality@v1"),
        "address_field": "origin_support_id",
        "body_schema": ORIGIN_SUPPORT_BODY_SCHEMA,
    },
    PARTITION_ORIGIN_SUPPORT_SCHEMA: {
        "object_kind": (
            "scientific_category_release_partition_origin_support_"
            "qualification"),
        "identity_profile": (
            "scientific-category-release-partition-origin-support-"
            "qualification-body@v1"),
        "equivalence_ruleset": (
            "exact-partition-origin-support-coverage-body-equality@v1"),
        "address_field": "origin_support_qualification_id",
        "body_schema": PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA,
    },
}
_IDENTITY_SELECTOR_FIELDS = (
    "object_kind", "identity_profile", "equivalence_ruleset")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_category_v2_release_origin_support_v1_candidate.schema.json")


class CategoryV2ReleaseOriginSupportRejected(ValueError):
    """The selected-proposal origin-support boundary failed closed."""


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=1)
def _schema_validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support structural contract failed") from exc


def _profile_key(descriptor):
    return IDR.profile_key(
        descriptor["object_kind"], descriptor["identity_profile"],
        descriptor["equivalence_ruleset"], CI.CANONICALIZER)


def _identity_selector(descriptor):
    """Project local record metadata onto the exact registry key contract."""
    return {
        field: descriptor[field] for field in _IDENTITY_SELECTOR_FIELDS}


@lru_cache(maxsize=1)
def _profile_entries():
    registry = IDENTITIES.open_default_current_identity_registry()
    selectors = tuple(
        _identity_selector(descriptor)
        for descriptor in _PROFILE_DESCRIPTORS.values())
    return registry.resolve_profile_map(selectors)


def _profile(schema):
    descriptor = _PROFILE_DESCRIPTORS[schema]
    return _profile_entries()[_profile_key(descriptor)]


def _mint(schema, body):
    entry = _profile(schema)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], _copy_exact(body))


def _validate_registered_identity(schema, identity):
    entry = _profile(schema)
    descriptor = _PROFILE_DESCRIPTORS[schema]
    try:
        RECORD_ENGINE.validate_identity_streaming(
            identity, expected_domain=entry["domain"],
            expected_namespace=entry["namespace"])
    except (TypeError, ValueError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support identity differs from its registered profile") \
            from exc
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"] or
            identity["payload"].get("schema") !=
                descriptor["body_schema"]):
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support identity profile or body schema changed")
    return identity


def _document(schema, identity):
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    return {
        "schema": schema,
        field: identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document, schema):
    _schema_validate(document)
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    if (
            document.get("schema") != schema or
            set(document) != {"schema", field, "canonical_identity"}):
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support record has the wrong typed envelope")
    identity = _validate_registered_identity(
        schema, document["canonical_identity"])
    if document[field] != identity["id"]:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support address differs from its identity")
    return identity


def _loads(raw, validator):
    if not isinstance(raw, bytes):
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support record is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support record bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support record bytes are not canonical")
    return validator(document)


def _reference(document, schema, validator):
    validator(document)
    raw = CI.canonical_bytes(document)
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    return CONTRACT.artifact_reference(document[field], schema, raw)


def _validate_reference(reference, label, schemas):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] not in set(schemas):
        raise CategoryV2ReleaseOriginSupportRejected(
            label + " has the wrong artifact schema")
    return reference


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _NO_AUTHORITY_FIELDS):
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin support crossed a downstream authority boundary")


def _resolved_document(resolved, reference, loader, label):
    try:
        if resolved.artifact_reference(
                reference["artifact_id"]) != reference:
            raise CategoryV2ReleaseOriginSupportRejected(
                label + " reference differs from the exact closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = loader(raw)
        if CI.canonical_bytes(document) != raw:
            raise CategoryV2ReleaseOriginSupportRejected(
                label + " changed after exact closure resolution")
        return document
    except CI.IdentityCollisionError:
        raise
    except CategoryV2ReleaseOriginSupportRejected:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            label + " does not resolve exactly once") from exc


def _require_exact_identity(left, right, label):
    """Require full identity equality and propagate equal-ID byte collisions."""
    try:
        left_raw = CI.canonical_bytes(left)
        right_raw = CI.canonical_bytes(right)
        left_id = left["id"]
        right_id = right["id"]
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            label + " is not an exact identity envelope") from exc
    if left_id == right_id and left_raw != right_raw:
        raise CI.IdentityCollisionError(label + " address collided")
    if left_raw != right_raw:
        raise CategoryV2ReleaseOriginSupportRejected(label + " differs")
    return left


def _expected_selected_schema(route, level):
    if route == RELEASE.SCALAR_ROUTE and level == "F":
        return PROPOSAL.FUSION_PRESENTATION_PROFILE
    return PROPOSAL.BRAIDED_PRESENTATION_PROFILE


def _expected_route_root_schema(route):
    if route == RELEASE.SCALAR_ROUTE:
        return CR1.CHAIN_SCHEMA
    if route == RELEASE.A1_ROUTE:
        return CR1.SYMMETRY_ROOT_SCHEMA
    raise CategoryV2ReleaseOriginSupportRejected(
        "origin support received an unsupported release route")


def _validate_origin_references(references):
    if not isinstance(references, list) or not references:
        raise CategoryV2ReleaseOriginSupportRejected(
            "selected proposal has no retained origin references")
    if references != sorted(
            references, key=lambda row: row["artifact_id"]):
        raise CategoryV2ReleaseOriginSupportRejected(
            "selected proposal origin references are not ordered")
    ids = []
    for reference in references:
        _validate_reference(
            reference, "selected proposal origin", (PROPOSAL.ORIGIN_SCHEMA,))
        ids.append(reference["artifact_id"])
    if len(ids) != len(set(ids)):
        raise CategoryV2ReleaseOriginSupportRejected(
            "selected proposal origin references repeat")
    return references


def validate_membership_origin_support(document):
    identity = _document_identity(document, ORIGIN_SUPPORT_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "membership_claim",
        "matching_assurance", "route_manifest", "source_closure_manifest",
        "proposal_route_root", "candidate_membership_receipt",
        "independent_c7_replay", "presentation_evidence",
        "category_level", "categorical_profile", "mathematical_ruleset",
        "route", "proposal_bundle", "selected_proposal",
        "selected_proposal_origins",
        "selected_origin_count", "selected_origin_accounting_sha256",
        "exact_selected_proposal_owner_projection_derived",
        "complete_selected_origin_set_bound", "operational_provenance_only",
        "scientific_construction_claim_established",
        "independent_projection_replay_established",
        "released_origin_support_established", *_NO_AUTHORITY_FIELDS,
    }
    level = body.get("category_level")
    route = body.get("route")
    if (
            set(body) != required or
            body["schema"] != ORIGIN_SUPPORT_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_selected_proposal_origin_projection_no_release" or
            level not in {"F", "R"} or
            route not in RELEASE.SUPPORTED_ROUTES or
            body["categorical_profile"] !=
                RELEASE._CATEGORICAL_PROFILES[level] or
            body["mathematical_ruleset"] !=
                RELEASE._MATHEMATICAL_RULESETS[level] or
            any(body[field] is not True for field in (
                "exact_selected_proposal_owner_projection_derived",
                "complete_selected_origin_set_bound",
                "operational_provenance_only")) or
            any(body[field] is not False for field in (
                "scientific_construction_claim_established",
                "independent_projection_replay_established",
                "released_origin_support_established"))):
        raise CategoryV2ReleaseOriginSupportRejected(
            "membership origin support crossed its candidate boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["membership_claim"], "origin-supported membership",
        (RELEASE.MEMBERSHIP_SCHEMA,))
    _validate_reference(
        body["matching_assurance"], "matching origin-support assurance",
        (RELEASE.ASSURANCE_SCHEMA,))
    _validate_reference(
        body["route_manifest"], "origin-support route manifest",
        (RELEASE.ROUTE_SCHEMA,))
    _validate_reference(
        body["source_closure_manifest"], "origin-support source closure",
        (CLOSURE.MANIFEST_SCHEMA,))
    _validate_reference(
        body["proposal_route_root"], "origin-support proposal route root",
        (_expected_route_root_schema(route),))
    _validate_reference(
        body["candidate_membership_receipt"],
        "origin-support candidate membership receipt",
        (CR1_MEMBERSHIP_RECEIPT_SCHEMA,))
    _validate_reference(
        body["independent_c7_replay"],
        "origin-support independent C7 replay",
        (INDEPENDENT_C7_REPLAY_SCHEMA,))
    _validate_reference(
        body["presentation_evidence"],
        "origin-support presentation evidence", (PRESENTATION_EVIDENCE_SCHEMA,))
    _validate_reference(
        body["proposal_bundle"], "origin-support proposal bundle",
        (CONTRACT.BUNDLE_SCHEMA,))
    _validate_reference(
        body["selected_proposal"], "origin-support selected proposal",
        (_expected_selected_schema(route, level),))
    origins = _validate_origin_references(body["selected_proposal_origins"])
    if (
            body["selected_origin_count"] != len(origins) or
            body["selected_origin_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(origins))):
        raise CategoryV2ReleaseOriginSupportRejected(
            "selected proposal origin accounting changed")
    return document


def membership_origin_support_reference(document):
    return _reference(
        document, ORIGIN_SUPPORT_SCHEMA,
        validate_membership_origin_support)


def loads_membership_origin_support(raw):
    return _loads(raw, validate_membership_origin_support)


@lru_cache(maxsize=2)
def _compile_independent_c7_source_registry(registry_id):
    """Reconstruct exactly the historical-70 or current-73 source mode."""
    import solver_verifier_cr1_independent_c7 as independent_c7

    if registry_id == independent_c7.COMBINED_PROFILE_REGISTRY_ID:
        registry = (
            independent_c7.
            compile_independent_c7_profile_registry_candidate())
    elif registry_id == independent_c7.CURRENT_COMBINED_PROFILE_REGISTRY_ID:
        # Lazy import avoids a module-initialization cycle: the current direct
        # compiler binds callbacks from this module, while this path is needed
        # only later when an origin-support replay opens an embedded C7 source
        # closure.
        import scalar_a1_release_current_direct_profile_registry as current
        registry = current.compile_current_independent_c7_profile_registry_candidate()
    else:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin support received an unsupported independent-C7 source "
            "registry")
    if registry.reference["artifact_id"] != registry_id:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin support reconstructed another independent-C7 source "
            "registry")
    return registry


def _source_route_projection(route_manifest, resolved, cache):
    # The deep predecessor stack is loaded only when this scientific replay is
    # actually requested.  Profile-registry compilation needs only the fixed
    # schema constants above and must not execute predecessor construction.
    import solver_verifier_cr1_candidate_admission as ADMISSION
    import solver_verifier_cr1_category_membership as CR1_MEMBERSHIP
    import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7
    import solver_verifier_cr1_native_n_context as NATIVE
    import solver_verifier_cr1_successor_compact as COMPACT

    RELEASE.validate_route_manifest(route_manifest)
    route_body = route_manifest["canonical_identity"]["payload"]
    key = (
        "route-projection",
        route_body["source_closure_manifest"]["artifact_id"],
        route_body["route"], route_body["category_level"])
    prior = cache.get(key)
    if prior is not None:
        return prior

    manifest_reference = route_body["source_closure_manifest"]
    manifest = _resolved_document(
        resolved, manifest_reference, CLOSURE.loads_exact_closure_manifest,
        "route source closure manifest")
    manifest_raw = CI.canonical_bytes(manifest)
    source_body = manifest["body"]
    if (
            source_body["profile_registry"] !=
                route_body["source_profile_registry"] or
            source_body["roots"] != route_body["source_roots"] or
            source_body["artifact_index"] !=
                route_body["source_artifact_index"] or
            source_body["artifact_count"] !=
                route_body["source_artifact_count"]):
        raise CategoryV2ReleaseOriginSupportRejected(
            "route source manifest differs from its exact route inventory")
    for reference in source_body["artifact_index"]:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryV2ReleaseOriginSupportRejected(
                "route source artifact differs in the resolved closure")

    source_key = ("source-resolved", manifest_reference["artifact_id"])
    source_resolved = cache.get(source_key)
    if source_resolved is None:
        source_registry = _compile_independent_c7_source_registry(
            source_body["profile_registry"]["artifact_id"])
        if source_body["profile_registry"] != source_registry.reference:
            raise CategoryV2ReleaseOriginSupportRejected(
                "origin support requires the fixed independent-C7 source "
                "registry")
        source_assignments = tuple((
            _copy_exact(reference),
            resolved.artifact_bytes(reference["artifact_id"]))
            for reference in source_body["artifact_index"])
        try:
            source_resolved = CLOSURE.resolve_closure(
                manifest_raw, source_assignments, source_registry)
        except CI.IdentityCollisionError:
            raise
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            raise CategoryV2ReleaseOriginSupportRejected(
                "route source closure did not freshly resolve under its fixed "
                "registry") from exc
        cache[source_key] = source_resolved

    expected_root_schema = _expected_route_root_schema(route_body["route"])
    root_references = [
        reference for reference in source_body["artifact_index"]
        if reference["artifact_schema"] == expected_root_schema]
    if len(root_references) != 1:
        raise CategoryV2ReleaseOriginSupportRejected(
            "route source closure does not select one exact proposal root")
    root_reference = root_references[0]
    root_key = (
        "validated-proposal-root", manifest_reference["artifact_id"],
        root_reference["artifact_id"])
    root = cache.get(root_key)
    try:
        if root is None and route_body["route"] == RELEASE.SCALAR_ROUTE:
            root = CR1._validate_resolved_chain(
                source_resolved, root_reference)[0]
        elif root is None:
            root = CR1._validate_resolved_symmetry(
                source_resolved, root_reference)[0]
        if route_body["route"] == RELEASE.SCALAR_ROUTE:
            if route_body["category_level"] == "F":
                bundle_reference = root["body"]["fusion_bundle"]
                selected_proposal = root["body"]["fusion_proposal"]
                origin_references = root["body"]["fusion_origins"]
            else:
                bundle_reference = root["body"]["braiding_bundle"]
                selected_proposal = root["body"]["braided_proposal"]
                origin_references = root["body"]["braiding_origins"]
        else:
            bundle_reference = root["body"]["symmetry_bundle"]
            selected_proposal = root["body"]["symmetry_proposal"]
            origin_references = root["body"]["symmetry_origins"]
    except CI.IdentityCollisionError:
        raise
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise CategoryV2ReleaseOriginSupportRejected(
            "full CR1 proposal-origin route replay failed") from exc
    cache[root_key] = root

    bundle = _resolved_document(
        source_resolved, bundle_reference,
        CLOSURE.parse_canonical_exact_json,
        "selected proposal bundle")
    selected_rows = [
        row for row in bundle["body"]["proposals"]
        if row["proposal_artifact"] == selected_proposal]
    if len(selected_rows) != 1:
        raise CategoryV2ReleaseOriginSupportRejected(
            "route-selected proposal does not occur exactly once")
    owner_ids = selected_rows[0]["origin_ids"]
    if not owner_ids:
        raise CategoryV2ReleaseOriginSupportRejected(
            "route-selected proposal has an empty origin owner set")
    origin_index = {}
    for reference in origin_references:
        artifact_id = reference["artifact_id"]
        if artifact_id in origin_index:
            raise CategoryV2ReleaseOriginSupportRejected(
                "proposal route root repeats an origin reference")
        origin_index[artifact_id] = reference
    all_owner_ids = [
        origin_id for row in bundle["body"]["proposals"]
        for origin_id in row["origin_ids"]]
    if set(all_owner_ids) != set(origin_index) or len(all_owner_ids) != len(
            origin_index):
        raise CategoryV2ReleaseOriginSupportRejected(
            "proposal bundle and route-root origin ownership differ")
    if any(origin_id not in origin_index for origin_id in owner_ids):
        raise CategoryV2ReleaseOriginSupportRejected(
            "selected proposal names an unretained origin")
    selected_origins = [
        _copy_exact(origin_index[origin_id]) for origin_id in owner_ids]
    _validate_origin_references(selected_origins)
    for reference in selected_origins:
        origin = _resolved_document(
            source_resolved, reference, CLOSURE.parse_canonical_exact_json,
            "selected proposal origin")
        if (
                origin.get("schema") != PROPOSAL.ORIGIN_SCHEMA or
                origin.get("origin_id") != reference["artifact_id"] or
                origin.get("body", {}).get("proposal_artifact") !=
                    selected_proposal):
            raise CategoryV2ReleaseOriginSupportRejected(
                "selected origin does not own the selected proposal")

    membership_receipt_reference = RELEASE._role_artifact(
        route_manifest, "candidate_membership_receipt")
    independent_replay_reference = RELEASE._role_artifact(
        route_manifest, "independent_c7_replay")
    independent_replay = _resolved_document(
        source_resolved, independent_replay_reference,
        INDEPENDENT_C7.loads_replay, "route independent-C7 replay")
    # Origin support does not re-prove the category membership proposition.
    # The assurance-qualified membership remains the scientific input.  Here
    # the exact independently produced C7 record is resolved and joined to its
    # route roles, while the selected proposal/owner projection is replayed
    # separately.  Re-running C7 category algebra in this operational-
    # provenance layer would duplicate a different proposition and violate
    # the ADR-0042 responsibility boundary.
    replay_body = independent_replay["body"]
    logical_role = RELEASE._role_artifact(
        route_manifest,
        "logical_f_presentation" if route_body["category_level"] == "F"
        else "logical_r_presentation")
    if (
            replay_body["route"] != route_body["route"] or
            replay_body["level"] != route_body["category_level"] or
            replay_body["candidate_membership_receipt"] !=
                membership_receipt_reference or
            replay_body["logical_presentation"] != logical_role):
        raise CategoryV2ReleaseOriginSupportRejected(
            "release route roles differ from the independent-C7 replay")

    membership_receipt = _resolved_document(
        source_resolved, membership_receipt_reference,
        CR1_MEMBERSHIP.loads_receipt, "route candidate membership receipt")
    membership_assurance = _resolved_document(
        source_resolved, membership_receipt["body"]["membership_assurance"],
        CR1_MEMBERSHIP.loads_assurance,
        "route candidate membership assurance")
    admission_reference = membership_receipt["body"][
        "candidate_admission_receipt"]
    admission_receipt = _resolved_document(
        source_resolved, admission_reference, ADMISSION.loads_receipt,
        "route candidate admission receipt")
    claim_validation = _resolved_document(
        source_resolved, admission_receipt["body"]["target_validation"],
        NATIVE.loads_claim_validation, "route native claim validation")
    claim = _resolved_document(
        source_resolved, claim_validation["body"]["primary_claim"],
        COMPACT.loads_claim, "route primary receipt-backed claim")
    primary_support = _resolved_document(
        source_resolved, claim["body"]["support_record"],
        COMPACT.loads_support, "route primary receipt-backed support")
    presentation_evidence_reference = primary_support["body"][
        "presentation_evidence"]
    presentation_evidence = _resolved_document(
        source_resolved, presentation_evidence_reference,
        COMPACT.loads_adapter, "route receipt-backed presentation evidence")
    evidence_body = presentation_evidence["canonical_identity"]["payload"]
    membership_category_identity = membership_receipt["body"][
        "category_identity"]
    _require_exact_identity(
        membership_assurance["body"]["category_identity"],
        membership_category_identity,
        "membership receipt/assurance category identity")
    _require_exact_identity(
        replay_body["primary_category_identity"],
        membership_category_identity,
        "independent replay primary membership identity")
    _require_exact_identity(
        replay_body["independent_category_identity"],
        membership_category_identity,
        "independent replay reconstructed membership identity")
    if (
            membership_receipt["body"]["level"] !=
                route_body["category_level"] or
            membership_receipt["body"]["route"] != route_body["route"] or
            admission_receipt["body"]["level"] !=
                route_body["category_level"] or
            replay_body["candidate_admission_receipt"] !=
                admission_reference or
            membership_assurance["body"]["candidate_admission_receipt"] !=
                admission_reference or
            membership_assurance["body"]["target_validation"] !=
                admission_receipt["body"]["target_validation"] or
            claim_validation["body"]["level"] !=
                route_body["category_level"] or
            claim["body"]["level"] != route_body["category_level"] or
            primary_support["body"]["level"] !=
                route_body["category_level"] or
            evidence_body["record_level"] != route_body["category_level"] or
            evidence_body["source_presentation"] != selected_proposal):
        raise CategoryV2ReleaseOriginSupportRejected(
            "membership/claim/presentation chain selects another proposal")
    projection = {
        "source_closure_manifest": _copy_exact(manifest_reference),
        "proposal_route_root": _copy_exact(root_reference),
        "candidate_membership_receipt": _copy_exact(
            membership_receipt_reference),
        "independent_c7_replay": _copy_exact(independent_replay_reference),
        "presentation_evidence": _copy_exact(
            presentation_evidence_reference),
        "source_sp2_identity": _copy_exact(membership_category_identity),
        "proposal_bundle": _copy_exact(bundle_reference),
        "selected_proposal": _copy_exact(selected_proposal),
        "selected_proposal_origins": selected_origins,
    }
    cache[key] = projection
    return projection


def _release_inputs(membership, assurance, resolved, cache):
    RELEASE.validate_membership(membership)
    RELEASE.validate_assurance(assurance)
    membership_reference = RELEASE.membership_reference(membership)
    assurance_reference = RELEASE.assurance_reference(assurance)
    exact_membership = _resolved_document(
        resolved, membership_reference, RELEASE.loads_membership,
        "origin-supported membership")
    exact_assurance = _resolved_document(
        resolved, assurance_reference, RELEASE.loads_assurance,
        "matching origin-support assurance")
    if exact_membership != membership or exact_assurance != assurance:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support inputs differ from exact closure bytes")
    assured_membership = QUAL._resolved_assurance(assurance, resolved)
    if RELEASE.membership_reference(assured_membership) != membership_reference:
        raise CategoryV2ReleaseOriginSupportRejected(
            "origin-support assurance names another membership")
    assurance_body = assurance["canonical_identity"]["payload"]
    route_manifest = _resolved_document(
        resolved, assurance_body["route_manifest"],
        RELEASE.loads_route_manifest, "origin-support route manifest")
    route_body = route_manifest["canonical_identity"]["payload"]
    membership_body = membership["canonical_identity"]["payload"]
    # QUAL._resolved_assurance has already validated the exact assurance,
    # membership, and route-manifest dependency join above.  In particular,
    # the route owns the category level and selected route, while the
    # membership/assurance own the categorical profile and mathematical
    # ruleset.  Do not duplicate those latter scientific fields into the
    # operational route identity or read them from a schema that does not own
    # them.
    projection = _source_route_projection(route_manifest, resolved, cache)
    source_sp2 = projection["source_sp2_identity"]
    release_sp2_payload = membership_body[
        "mathematical_category_identity"]["payload"][
            "complete_scalar_sp2_payload"]
    release_sp2 = RELEASE._sp2_from_payload(
        release_sp2_payload, membership_body["category_level"])
    _require_exact_identity(
        source_sp2, release_sp2,
        "release membership versus source SP2 identity")
    return (
        membership_reference, assurance_reference, route_manifest,
        membership_body, route_body, projection)


def _expected_membership_origin_support_body(
        membership, assurance, resolved, cache):
    (membership_reference, assurance_reference, route_manifest,
     membership_body, route_body, projection) = _release_inputs(
        membership, assurance, resolved, cache)
    origins = projection["selected_proposal_origins"]
    return {
        "schema": ORIGIN_SUPPORT_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_selected_proposal_origin_projection_no_release",
        "membership_claim": _copy_exact(membership_reference),
        "matching_assurance": _copy_exact(assurance_reference),
        "route_manifest": RELEASE.route_manifest_reference(route_manifest),
        "source_closure_manifest": _copy_exact(
            projection["source_closure_manifest"]),
        "proposal_route_root": _copy_exact(
            projection["proposal_route_root"]),
        "candidate_membership_receipt": _copy_exact(
            projection["candidate_membership_receipt"]),
        "independent_c7_replay": _copy_exact(
            projection["independent_c7_replay"]),
        "presentation_evidence": _copy_exact(
            projection["presentation_evidence"]),
        "category_level": membership_body["category_level"],
        "categorical_profile": membership_body["categorical_profile"],
        "mathematical_ruleset": membership_body["mathematical_ruleset"],
        "route": route_body["route"],
        "proposal_bundle": _copy_exact(projection["proposal_bundle"]),
        "selected_proposal": _copy_exact(projection["selected_proposal"]),
        "selected_proposal_origins": _copy_exact(origins),
        "selected_origin_count": len(origins),
        "selected_origin_accounting_sha256": _sha256(
            CI.canonical_bytes(origins)),
        "exact_selected_proposal_owner_projection_derived": True,
        "complete_selected_origin_set_bound": True,
        "operational_provenance_only": True,
        "scientific_construction_claim_established": False,
        "independent_projection_replay_established": False,
        "released_origin_support_established": False,
        **{field: False for field in _NO_AUTHORITY_FIELDS},
    }


def _validate_membership_origin_support_with_dependencies(
        document, membership, assurance, resolved, cache):
    validate_membership_origin_support(document)
    expected = _expected_membership_origin_support_body(
        membership, assurance, resolved, cache)
    if document["canonical_identity"]["payload"] != expected:
        raise CategoryV2ReleaseOriginSupportRejected(
            "membership origin support differs from its exact route projection")
    return document


def validate_membership_origin_support_with_dependencies(
        document, membership, assurance, resolved):
    """Freshly derive the projection with a non-caller-controlled cache."""
    return _validate_membership_origin_support_with_dependencies(
        document, membership, assurance, resolved, {})


def _build_membership_origin_support_candidate(
        membership, assurance, resolved, cache):
    body = _expected_membership_origin_support_body(
        membership, assurance, resolved, cache)
    document = _document(
        ORIGIN_SUPPORT_SCHEMA, _mint(ORIGIN_SUPPORT_SCHEMA, body))
    return _validate_membership_origin_support_with_dependencies(
        document, membership, assurance, resolved, cache)


def build_membership_origin_support_candidate(
        membership, assurance, *, resolved):
    """Build only from exact source bytes; no projection input is accepted."""
    return _build_membership_origin_support_candidate(
        membership, assurance, resolved, {})


def _validate_origin_support_row(row):
    if (
            not isinstance(row, dict) or
            set(row) != {
                "schema", "subject_key", "membership", "assurance",
                "origin_support"} or
            row["schema"] != ORIGIN_SUPPORT_ROW_SCHEMA or
            not isinstance(row["subject_key"], str) or
            not row["subject_key"]):
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition origin-support row changed")
    _validate_reference(
        row["membership"], "partition origin-supported membership",
        (RELEASE.MEMBERSHIP_SCHEMA,))
    _validate_reference(
        row["assurance"], "partition matching assurance",
        (RELEASE.ASSURANCE_SCHEMA,))
    _validate_reference(
        row["origin_support"], "partition membership origin support",
        (ORIGIN_SUPPORT_SCHEMA,))
    return row


def _validate_origin_support_rows(rows):
    if not isinstance(rows, list) or not rows:
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition has no selected-proposal origin support")
    for row in rows:
        _validate_origin_support_row(row)
    expected = sorted(rows, key=lambda row: (
        row["subject_key"], row["membership"]["artifact_id"],
        row["assurance"]["artifact_id"]))
    keys = [(
        row["membership"]["artifact_id"],
        row["assurance"]["artifact_id"]) for row in rows]
    if rows != expected or len(keys) != len(set(keys)):
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition origin support repeats or is not ordered")
    return rows


def validate_partition_origin_support(document):
    identity = _document_identity(document, PARTITION_ORIGIN_SUPPORT_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "partition_qualification",
        "partition_claim", "selected_scope", "runtime_contract_root",
        "origin_support_rows", "membership_count", "assurance_count",
        "support_count", "support_accounting_sha256",
        "every_qualified_membership_assurance_origin_supported_candidate",
        "exact_qualification_support_set_bound",
        "selected_proposal_projection_complete_candidate",
        "operational_provenance_only",
        "scientific_construction_edges_inferred",
        "independent_projection_replay_established",
        "released_partition_origin_support_established",
        *_NO_AUTHORITY_FIELDS,
    }
    if (
            set(body) != required or
            body["schema"] != PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_partition_origin_support_coverage_no_release" or
            any(body[field] is not True for field in (
                "every_qualified_membership_assurance_origin_supported_"
                "candidate",
                "exact_qualification_support_set_bound",
                "selected_proposal_projection_complete_candidate",
                "operational_provenance_only")) or
            any(body[field] is not False for field in (
                "scientific_construction_edges_inferred",
                "independent_projection_replay_established",
                "released_partition_origin_support_established"))):
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition origin support crossed its candidate boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["partition_qualification"], "origin-support qualification",
        (QUAL.PARTITION_QUALIFICATION_SCHEMA,))
    _validate_reference(
        body["partition_claim"], "origin-supported partition claim",
        (RELEASE.PARTITION_SCHEMA,))
    _validate_reference(
        body["selected_scope"], "origin-supported selected scope",
        (RELEASE.SCOPE_SCHEMA,))
    _validate_reference(
        body["runtime_contract_root"], "origin-support Runtime root",
        (QUAL.QUALIFICATION_RUNTIME_SCHEMA,))
    rows = _validate_origin_support_rows(body["origin_support_rows"])
    memberships = {
        row["membership"]["artifact_id"] for row in rows}
    assurances = {
        row["assurance"]["artifact_id"] for row in rows}
    if (
            body["membership_count"] != len(memberships) or
            body["assurance_count"] != len(assurances) or
            body["support_count"] != len(rows) or
            body["support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(rows))):
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition origin-support accounting changed")
    return document


def partition_origin_support_reference(document):
    return _reference(
        document, PARTITION_ORIGIN_SUPPORT_SCHEMA,
        validate_partition_origin_support)


def loads_partition_origin_support(raw):
    return _loads(raw, validate_partition_origin_support)


def _qualification_obligations(partition_qualification, resolved):
    QUAL.validate_partition_qualification(partition_qualification)
    reference = QUAL.partition_qualification_reference(
        partition_qualification)
    exact = _resolved_document(
        resolved, reference, QUAL.loads_partition_qualification,
        "partition assurance qualification")
    if exact != partition_qualification:
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition qualification differs from exact closure bytes")
    q_body = partition_qualification["canonical_identity"]["payload"]
    QUAL.validate_qualification_closure(
        partition_qualification, resolved, q_body["runtime_contract_root"])
    obligations = {}

    def add_obligation(membership, assurance, expected_subject_key):
        membership_reference = RELEASE.membership_reference(membership)
        assurance_reference = RELEASE.assurance_reference(assurance)
        subject_key = RELEASE.comparison_subject(membership)["subject_key"]
        if subject_key != expected_subject_key:
            raise CategoryV2ReleaseOriginSupportRejected(
                "origin-support obligation subject differs from membership")
        key = (
            membership_reference["artifact_id"],
            assurance_reference["artifact_id"])
        row = {
            "subject_key": subject_key,
            "membership": membership,
            "assurance": assurance,
        }
        prior = obligations.get(key)
        if prior is not None:
            if prior != row:
                raise CI.IdentityCollisionError(
                    "coalesced origin-support obligation address collided")
            return
        obligations[key] = row

    for row in q_body["membership_assurance_supports"]:
        membership = _resolved_document(
            resolved, row["membership"], RELEASE.loads_membership,
            "qualified origin-supported membership")
        assurance = _resolved_document(
            resolved, row["assurance"], RELEASE.loads_assurance,
            "qualified matching assurance")
        add_obligation(membership, assurance, row["subject_key"])

        membership_body = membership["canonical_identity"]["payload"]
        assurance_body = assurance["canonical_identity"]["payload"]
        if membership_body["category_level"] == "R":
            parent_membership_reference = membership_body[
                "fusion_parent_membership"]
            parent_assurance_reference = assurance_body[
                "fusion_parent_assurance"]
            if (parent_membership_reference is None or
                    parent_assurance_reference is None):
                raise CategoryV2ReleaseOriginSupportRejected(
                    "qualified R origin support lacks its exact F parent")
            parent_membership = _resolved_document(
                resolved, parent_membership_reference,
                RELEASE.loads_membership,
                "qualified origin-supported F parent membership")
            parent_assurance = _resolved_document(
                resolved, parent_assurance_reference,
                RELEASE.loads_assurance,
                "qualified origin-supported F parent assurance")
            parent_subject_key = RELEASE.comparison_subject(
                parent_membership)["subject_key"]
            add_obligation(
                parent_membership, parent_assurance, parent_subject_key)

    ordered = sorted(obligations.values(), key=lambda value: (
        value["subject_key"],
        RELEASE.membership_reference(value["membership"])["artifact_id"],
        RELEASE.assurance_reference(value["assurance"])["artifact_id"]))
    return q_body, ordered


def _support_rows(obligations, supports):
    if not isinstance(supports, (tuple, list)):
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition membership origin supports are not a sequence")
    support_index = {}
    for support in supports:
        validate_membership_origin_support(support)
        body = support["canonical_identity"]["payload"]
        key = (
            body["membership_claim"]["artifact_id"],
            body["matching_assurance"]["artifact_id"])
        prior = support_index.get(key)
        if prior is not None:
            raise CategoryV2ReleaseOriginSupportRejected(
                "partition membership origin support repeats")
        support_index[key] = support
    rows = []
    for obligation in obligations:
        membership_reference = RELEASE.membership_reference(
            obligation["membership"])
        assurance_reference = RELEASE.assurance_reference(
            obligation["assurance"])
        key = (
            membership_reference["artifact_id"],
            assurance_reference["artifact_id"])
        support = support_index.get(key)
        if support is None:
            raise CategoryV2ReleaseOriginSupportRejected(
                "qualified membership-assurance pair lacks origin support")
        support_body = support["canonical_identity"]["payload"]
        if (
                support_body["membership_claim"] != membership_reference or
                support_body["matching_assurance"] != assurance_reference):
            raise CI.IdentityCollisionError(
                "origin-support obligation address collided")
        rows.append({
            "schema": ORIGIN_SUPPORT_ROW_SCHEMA,
            "subject_key": obligation["subject_key"],
            "membership": _copy_exact(membership_reference),
            "assurance": _copy_exact(assurance_reference),
            "origin_support": membership_origin_support_reference(support),
        })
    if len(support_index) != len(obligations):
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition received unrelated membership origin support")
    rows.sort(key=lambda row: (
        row["subject_key"], row["membership"]["artifact_id"],
        row["assurance"]["artifact_id"]))
    return _validate_origin_support_rows(rows)


def _expected_partition_origin_support_body(
        partition_qualification, supports, resolved):
    q_body, obligations = _qualification_obligations(
        partition_qualification, resolved)
    rows = _support_rows(obligations, supports)
    return {
        "schema": PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_partition_origin_support_coverage_no_release",
        "partition_qualification": QUAL.partition_qualification_reference(
            partition_qualification),
        "partition_claim": _copy_exact(q_body["partition_claim"]),
        "selected_scope": _copy_exact(q_body["selected_scope"]),
        "runtime_contract_root": _copy_exact(
            q_body["runtime_contract_root"]),
        "origin_support_rows": rows,
        "membership_count": len({
            row["membership"]["artifact_id"] for row in rows}),
        "assurance_count": len({
            row["assurance"]["artifact_id"] for row in rows}),
        "support_count": len(rows),
        "support_accounting_sha256": _sha256(CI.canonical_bytes(rows)),
        "every_qualified_membership_assurance_origin_supported_candidate":
            True,
        "exact_qualification_support_set_bound": True,
        "selected_proposal_projection_complete_candidate": True,
        "operational_provenance_only": True,
        "scientific_construction_edges_inferred": False,
        "independent_projection_replay_established": False,
        "released_partition_origin_support_established": False,
        **{field: False for field in _NO_AUTHORITY_FIELDS},
    }


def validate_partition_origin_support_with_dependencies(
        document, partition_qualification, supports, resolved):
    validate_partition_origin_support(document)
    _q_body, obligations = _qualification_obligations(
        partition_qualification, resolved)
    support_by_key = {}
    cache = {}
    for support in supports:
        body = support["canonical_identity"]["payload"]
        key = (
            body["membership_claim"]["artifact_id"],
            body["matching_assurance"]["artifact_id"])
        if key in support_by_key:
            raise CategoryV2ReleaseOriginSupportRejected(
                "partition membership origin support repeats")
        support_by_key[key] = support
    for obligation in obligations:
        membership = obligation["membership"]
        assurance = obligation["assurance"]
        key = (
            RELEASE.membership_reference(membership)["artifact_id"],
            RELEASE.assurance_reference(assurance)["artifact_id"])
        support = support_by_key.get(key)
        if support is None:
            raise CategoryV2ReleaseOriginSupportRejected(
                "partition origin-support obligation is missing")
        _validate_membership_origin_support_with_dependencies(
            support, membership, assurance, resolved, cache)
    expected = _expected_partition_origin_support_body(
        partition_qualification, supports, resolved)
    if document["canonical_identity"]["payload"] != expected:
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition origin support differs from exact qualification cover")
    return document


def build_partition_origin_support_candidate(
        partition_qualification, *, resolved):
    _q_body, obligations = _qualification_obligations(
        partition_qualification, resolved)
    cache = {}
    supports = tuple(
        _build_membership_origin_support_candidate(
            obligation["membership"], obligation["assurance"],
            resolved, cache)
        for obligation in obligations)
    body = _expected_partition_origin_support_body(
        partition_qualification, supports, resolved)
    qualification = _document(
        PARTITION_ORIGIN_SUPPORT_SCHEMA,
        _mint(PARTITION_ORIGIN_SUPPORT_SCHEMA, body))
    validate_partition_origin_support_with_dependencies(
        qualification, partition_qualification, supports, resolved)
    return {
        "partition_origin_support_qualification": qualification,
        "membership_origin_supports": supports,
        "released_authority": False,
        "scientific_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def validate_origin_support_closure(
        partition_origin_support, resolved):
    """Freshly replay all origin projections from one final closure root."""
    validate_partition_origin_support(partition_origin_support)
    reference = partition_origin_support_reference(partition_origin_support)
    exact = _resolved_document(
        resolved, reference, loads_partition_origin_support,
        "partition origin-support root")
    if exact != partition_origin_support:
        raise CategoryV2ReleaseOriginSupportRejected(
            "partition origin-support root differs from closure bytes")
    body = partition_origin_support["canonical_identity"]["payload"]
    partition_qualification = _resolved_document(
        resolved, body["partition_qualification"],
        QUAL.loads_partition_qualification,
        "origin-support assurance qualification")
    supports = tuple(_resolved_document(
        resolved, row["origin_support"], loads_membership_origin_support,
        "membership selected-proposal origin support")
        for row in body["origin_support_rows"])
    return validate_partition_origin_support_with_dependencies(
        partition_origin_support, partition_qualification, supports, resolved)


def artifact_occurrences(document):
    """Return exact occurrences for the selected origin-support closure."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == ORIGIN_SUPPORT_SCHEMA:
        validate_membership_origin_support(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("origin_supported_membership", "membership",
             body["membership_claim"]),
            ("matching_release_assurance", "assurance",
             body["matching_assurance"]),
            ("origin_support_route_manifest", "route-manifest",
             body["route_manifest"]),
            ("origin_support_source_manifest", "source-closure-manifest",
             body["source_closure_manifest"]),
            ("proposal_route_root", "proposal-route-root",
             body["proposal_route_root"]),
            ("candidate_membership_receipt", "candidate-membership-receipt",
             body["candidate_membership_receipt"]),
            ("independent_c7_replay", "independent-c7-replay",
             body["independent_c7_replay"]),
            ("presentation_evidence", "presentation-evidence",
             body["presentation_evidence"]),
            ("proposal_bundle", "proposal-bundle",
             body["proposal_bundle"]),
            ("selected_proposal", "selected-proposal",
             body["selected_proposal"]),
        ]
        for index, reference in enumerate(body["selected_proposal_origins"]):
            rows.append((
                "selected_proposal_origin", "origin-%08d" % index,
                reference))
    elif schema == PARTITION_ORIGIN_SUPPORT_SCHEMA:
        validate_partition_origin_support(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("partition_assurance_qualification", "partition-qualification",
             body["partition_qualification"]),
            ("origin_supported_partition_claim", "partition-claim",
             body["partition_claim"]),
            ("origin_supported_selected_scope", "selected-scope",
             body["selected_scope"]),
            ("origin_support_runtime_root", "runtime-contract-root",
             body["runtime_contract_root"]),
        ]
        for index, support in enumerate(body["origin_support_rows"]):
            rows.extend((
                ("origin_supported_membership", "membership-%08d" % index,
                 support["membership"]),
                ("matching_release_assurance", "assurance-%08d" % index,
                 support["assurance"]),
                ("membership_origin_support", "support-%08d" % index,
                 support["origin_support"]),
            ))
    else:
        raise CategoryV2ReleaseOriginSupportRejected(
            "unknown selected-proposal origin-support occurrence profile")
    return tuple(CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))
        for role, occurrence, reference in rows)
