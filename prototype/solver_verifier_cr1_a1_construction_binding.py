"""Candidate-only A1 construction-to-category evidence binding.

This module is deliberately narrower than a category validator and narrower
than an Atlas edge record.  A receipt records the exact evidence roots behind
one candidate instance of the accepted
``internal_category_construction@v1`` profile:

    construction_presentation -> one braided ``category_output``

The F-SP2 identity is retained only as the exact parent support of the R-SP2
output.  No N/F/R coordinates, coherence verdict, category-validity claim,
edge-record identity, admission, current view, release, or product authority
is minted here.

The operational path requires a process-local result credential.  Such a
credential is issued only by :func:`issue_after_fresh_replay`, after the
source-bound CR-1 closure and the complete selected independent-C7 manifest
have been freshly replayed.  Historical and flat-current manifests are
accepted only in their own exact Runtime mode; they can never be mixed.
Receipt replay and passive MC-5 projection then compare exact bytes only and
never rerun category algebra.
"""

import hashlib
import importlib
import json
import os
import threading
from functools import lru_cache

import jsonschema

import atlas_edge_profile_registry as EDGE_PROFILES
import atlas_edge_record as EDGES
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import identity_domain_registry_successor as IDENTITIES
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_archive as CR1_ARCHIVE
import solver_verifier_cr1_successor_adapter as ADAPTER
import symmetry_a1_s1 as A1
import symmetry_a1_s1_campaign as A1_CAMPAIGN

# Formula/convention dependency inherited from the released A1 lane only:
# scientific-ref: Bonderson_SU2k_q6j_FR@caltech_thesis_2007
# Independently replayed evidence is this binding's scientific support basis.
# The binding itself mints no theorem or category-validity claim and grants no
# scientific authority or release authority.

RECEIPT_SCHEMA = (
    "scientific-cr1-a1-construction-binding-receipt@v1-candidate")
PROJECTION_SCHEMA = (
    "internal-category-construction-edge-projection@v1-candidate")
RECEIPT_AUTHORITY = (
    "exact_construction_lineage_evidence_no_verdict_no_claim_no_release")
PROJECTION_AUTHORITY = (
    "passive_exact_mc5_input_no_verdict_no_claim_no_release")
EDGE_PROFILE = "internal_category_construction@v1"
ROUTE = ADAPTER.A1_ROUTE

_RECEIPT_PREFIX = "cr1-a1-construction-binding-receipt-sha256-"
_RECEIPT_TAG = "autotqft-cr1-a1-construction-binding-receipt@v1"
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)
_LEVELS = ("F", "R")
_MEMBERSHIP_MANIFEST_SCHEMA = (
    "scientific-cr1-category-membership-manifest@v1-candidate")
_MEMBERSHIP_RECEIPT_SCHEMA = (
    "scientific-cr1-category-membership-receipt@v1-candidate")
_MEMBERSHIP_RUNTIME_SCHEMA = (
    "atlas-cr1-category-membership-runtime@v1-candidate")
_INDEPENDENT_MANIFEST_SCHEMA = (
    "scientific-cr1-independent-c7-manifest@v1-candidate")
_INDEPENDENT_REPLAY_SCHEMA = (
    "scientific-cr1-independent-c7-replay@v1-candidate")
_INDEPENDENT_RUNTIME_SCHEMA = (
    "atlas-cr1-independent-c7-runtime@v1-candidate")
_CONSTRUCTION_REPLAY_IDENTITY_ARTIFACT_SCHEMA = (
    "symmetry-construction-replay-identity@v1")
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_cr1_a1_construction_binding_v1_candidate.schema.json")
_A1_RELEASE_ROOT = os.path.join(
    _REPO, *A1_CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
_A1_RELEASE_REPLAY_SEMANTIC_SHA256 = (
    "2aac172f292b6624ac9c2a015224099e2be1aef71e13de23ccb3da048bd5e042")

class A1ConstructionBindingRejected(ValueError):
    """The proposed evidence receipt or one of its exact joins changed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _snapshot_independent_manifest(document):
    """Detach one exact immutable-by-convention manifest transaction input."""
    try:
        raw = CI.canonical_bytes(document)
        snapshot = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            "independent-C7 manifest is not canonical exact JSON") from exc
    if CI.canonical_bytes(snapshot) != raw:
        raise A1ConstructionBindingRejected(
            "independent-C7 manifest snapshot changed exact bytes")
    return snapshot, raw


def _require_manifest_snapshot(snapshot, raw):
    """Reject mutation of the private manifest snapshot between stages."""
    try:
        current = CI.canonical_bytes(snapshot)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            "private independent-C7 manifest snapshot became invalid") \
            from exc
    if current != raw:
        raise A1ConstructionBindingRejected(
            "private independent-C7 manifest snapshot changed exact bytes")
    return snapshot


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _category_validator_modules():
    """Load only the two mode-aware category-record validators lazily."""
    return (
        importlib.import_module("solver_verifier_cr1_category_membership"),
        importlib.import_module("solver_verifier_cr1_independent_c7"),
    )


def _science_modules():
    """Load historical fixed-Runtime dependencies only for that mode."""
    return (
        *_category_validator_modules(),
        importlib.import_module("atlas_validator_component_effective_v22"),
        importlib.import_module("atlas_validator_component_registry_v22"),
        importlib.import_module("atlas_runtime_contract_v8"),
        importlib.import_module("atlas_runtime_contract_v9"),
    )


def _current_category_runtime_documents():
    """Return detached exact membership/C7 documents from one current stack."""
    current = importlib.import_module(
        "scalar_a1_release_current_control_runtime")
    stack = current.open_current_control_runtime_stack()
    return stack.document("membership"), stack.document("independent_c7")


@lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _content_id(body):
    return _RECEIPT_PREFIX + _sha256(CI.canonical_bytes([
        _RECEIPT_TAG, RECEIPT_SCHEMA, body]))


def _artifact_reference(document, id_field, artifact_schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], artifact_schema, raw)


def _content_reference(document, artifact_schema, prefix):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), artifact_schema, raw)


def _identity(reference, label):
    try:
        K2.validate_identity_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            label + " is not an exact identity reference") from exc
    return reference["canonical_identity"]


def _same_identity(left, right, label):
    try:
        if not CI.compare_identity_for_write(left, right):
            raise ValueError(label + " changed")
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(label + " changed") from exc


def _require_exact_presentation_bytes(left, right, label):
    """Compare exact JSON bytes, never Python's value-coercing equality."""
    try:
        left_raw = CI.canonical_bytes(left)
        right_raw = CI.canonical_bytes(right)
    except (TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            label + " is not canonical exact JSON") from exc
    if left_raw != right_raw:
        raise A1ConstructionBindingRejected(label + " exact bytes differ")
    return left


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            label + " is not an exact artifact reference") from exc
    allowed = {schema} if isinstance(schema, str) else set(schema)
    if (
            reference["artifact_schema"] not in allowed or
            reference["media_type"] != "application/json"):
        raise A1ConstructionBindingRejected(label + " changed profile")
    return reference


def _level_rows(rows, label):
    if (
            not isinstance(rows, list) or len(rows) != 2 or
            [row.get("level") for row in rows
             if isinstance(row, dict)] != list(_LEVELS) or
            any(not isinstance(row, dict) or
                set(row) != {"level", "artifact"} for row in rows)):
        raise A1ConstructionBindingRejected(
            label + " is not one exact F-to-R pair")
    return rows


@lru_cache(maxsize=1)
def _construction_profile():
    registry, _raw = EDGE_PROFILES.load_registry(
        expected_semantic_sha256=
            EDGE_PROFILES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    endpoint = EDGE_PROFILES.endpoint_profile(
        registry, "construction_presentation")
    return endpoint["identity_profile"]


@lru_cache(maxsize=1)
def _identity_registry():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return registry


def _validate_a1_manifest_member_pair(
        family_manifest_identity, family_member_identity):
    """Validate an exact FM/FPM pair and finite-manifest membership."""
    try:
        CI.validate_identity(
            family_manifest_identity,
            expected_domain=A1.ORIGIN.FAMILY_MANIFEST_DOMAIN,
            expected_namespace="FM")
        manifest = A1.validate_manifest(family_manifest_identity["payload"])
        expected_manifest = CI.mint_identity(
            A1.ORIGIN.FAMILY_MANIFEST_DOMAIN, "FM", manifest)
        _same_identity(
            family_manifest_identity, expected_manifest,
            "A1 family-manifest identity")

        CI.validate_identity(
            family_member_identity,
            expected_domain=A1.ORIGIN.FAMILY_MEMBER_DOMAIN,
            expected_namespace="FPM")
        member = family_member_identity["payload"]
        coordinates = member.get("coordinates") if isinstance(
            member, dict) else None
        level = coordinates.get("level") if isinstance(
            coordinates, dict) else None
        if (
                set(member) != {
                    "schema", "family_manifest_id", "construction_ruleset",
                    "admission_grade", "coverage_ordinal", "coordinates"} or
                member.get("schema") != A1.MEMBER_SCHEMA or
                member.get("family_manifest_id") !=
                    family_manifest_identity["id"] or
                member.get("construction_ruleset") != A1.RULESET or
                member.get("admission_grade") != A1.ADMISSION_GRADE):
            raise ValueError("A1 family-member profile changed")
        expected_member = CI.mint_identity(
            A1.ORIGIN.FAMILY_MEMBER_DOMAIN, "FPM",
            A1._member_payload(family_manifest_identity, manifest, level))
        _same_identity(
            family_member_identity, expected_member,
            "A1 family-member identity")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, A1ConstructionBindingRejected):
            raise
        raise A1ConstructionBindingRejected(
            "A1 construction key requires an exact finite-manifest member") \
            from exc
    return manifest, member


def construction_presentation_identity(
        family_manifest_identity, family_member_identity):
    """Mint the existing A1 construction-presentation key, not a new claim."""
    _manifest, member = _validate_a1_manifest_member_pair(
        family_manifest_identity, family_member_identity)
    if (
            member.get("coordinates", {}).get("root_datum") != "A1" or
            member["coordinates"].get("global_form") !=
                "simply_connected_SU2" or
            member["coordinates"].get("chiral_orientation") !=
                "positive_standard_zeta" or
            not isinstance(member["coordinates"].get("level"), int) or
            isinstance(member["coordinates"].get("level"), bool) or
            member["coordinates"]["level"] <= 0):
        raise A1ConstructionBindingRejected(
            "A1 family member does not bind complete construction conventions")
    payload = {
        "schema": "construction-presentation-key@v1",
        "construction_ruleset": A1.RULESET,
        "family_manifest": K2.canonical_identity_reference(
            family_manifest_identity),
        "family_member": K2.canonical_identity_reference(
            family_member_identity),
        "formula_contract": _copy_exact(A1.FORMULA_CONTRACT),
    }
    return IDENTITIES.mint_registered_identity(
        _identity_registry(), _construction_profile(), payload,
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


def _validate_construction_identity(identity, evidence):
    try:
        IDENTITIES.validate_registered_identity(
            _identity_registry(), _construction_profile(), identity,
            expected_registry_semantic_sha256=
                IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            "construction presentation uses another identity profile") from exc
    manifest = _identity(
        evidence["family_manifest_identity"], "family manifest")
    member = _identity(
        evidence["family_member_identity"], "family member")
    expected = construction_presentation_identity(manifest, member)
    _same_identity(identity, expected, "construction presentation")
    return identity


def _validate_evidence(evidence):
    if not isinstance(evidence, dict):
        raise A1ConstructionBindingRejected("binding evidence is not an object")
    source_profiles = {
        "source_closure_manifest": CLOSURE.MANIFEST_SCHEMA,
        "source_receipt_assembly": CR1.RECEIPT_ASSEMBLY_SCHEMA,
        "source_receipt_root": CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA,
        "source_proposal_origin": CR1.PROPOSAL.ORIGIN_SCHEMA,
        "source_materialization": A1.PRIMARY_SCHEMA,
        "source_presentation": CR1.PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "family_release_replay": A1_CAMPAIGN.REPLAY_SCHEMA,
        "category_membership_manifest": _MEMBERSHIP_MANIFEST_SCHEMA,
        "independent_closure_manifest": CLOSURE.MANIFEST_SCHEMA,
        "independent_c7_manifest": _INDEPENDENT_MANIFEST_SCHEMA,
        "membership_runtime": _MEMBERSHIP_RUNTIME_SCHEMA,
        "independent_c7_runtime": _INDEPENDENT_RUNTIME_SCHEMA,
        "effective_component_registry": "json-document-source@v1",
    }
    for field, schema in source_profiles.items():
        _validate_reference(evidence[field], schema, field.replace("_", " "))

    for row in _level_rows(
            evidence["source_adapter_records"], "source adapter records"):
        _validate_reference(
            row["artifact"], ADAPTER.DOCUMENT_SCHEMA,
            "source " + row["level"] + " adapter record")
    for row in _level_rows(
            evidence["category_membership_receipts"],
            "category membership receipts"):
        _validate_reference(
            row["artifact"], _MEMBERSHIP_RECEIPT_SCHEMA,
            "category membership " + row["level"] + " receipt")
    for row in _level_rows(
            evidence["independent_c7_replays"],
            "independent C7 replays"):
        _validate_reference(
            row["artifact"], _INDEPENDENT_REPLAY_SCHEMA,
            "independent C7 " + row["level"] + " replay")

    manifest = _identity(
        evidence["family_manifest_identity"], "family manifest")
    member = _identity(evidence["family_member_identity"], "family member")
    _validate_reference(
        evidence["construction_replay_identity"],
        _CONSTRUCTION_REPLAY_IDENTITY_ARTIFACT_SCHEMA,
        "construction replay identity")

    for field in (
            "membership_component_binding",
            "independent_c7_component_binding"):
        identity = _identity(evidence[field], field.replace("_", " "))
        if identity.get("namespace") != "VC":
            raise A1ConstructionBindingRejected(
                field.replace("_", " ") + " changed component profile")
    return evidence


def validate_receipt(document):
    """Validate the candidate evidence envelope without category algebra."""
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise A1ConstructionBindingRejected(
            "invalid A1 construction-binding receipt") from exc
    body = document["body"]
    if (
            body["activation"] != "release-candidate" or
            body["authority"] != RECEIPT_AUTHORITY or
            body["route"] != ROUTE or
            body["edge_profile"] != EDGE_PROFILE or
            body["output_equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise A1ConstructionBindingRejected(
            "construction-binding receipt crossed its authority")
    evidence = _validate_evidence(body["evidence"])
    construction = _identity(
        body["construction_presentation"], "construction presentation")
    _validate_construction_identity(construction, evidence)
    fusion = _identity(body["fusion_parent_support"], "F parent support")
    braided = _identity(body["category_output"], "R category output")
    try:
        K2.validate_spine_identity(fusion, expected_level="F")
        K2.validate_spine_identity(braided, expected_level="R")
        expected_parent = K2.expected_f_parent_identity(braided)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            "construction-binding receipt has an invalid SP2 envelope") from exc
    _same_identity(fusion, expected_parent, "R-to-F support projection")
    if document["receipt_id"] != _content_id(body):
        raise A1ConstructionBindingRejected(
            "construction-binding receipt ID does not bind its exact body")
    return document


def _receipt_document(
        evidence, construction_identity, fusion_identity, braided_identity):
    body = {
        "activation": "release-candidate",
        "authority": RECEIPT_AUTHORITY,
        "route": ROUTE,
        "edge_profile": EDGE_PROFILE,
        "construction_presentation": K2.canonical_identity_reference(
            construction_identity),
        "category_output": K2.canonical_identity_reference(
            braided_identity),
        "fusion_parent_support": K2.canonical_identity_reference(
            fusion_identity),
        "output_equivalence_ruleset":
            "equivalence@v1-joint-fr-gauge@2",
        "evidence": _copy_exact(evidence),
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": RECEIPT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "receipt_id": _content_id(body),
        "body": body,
    }
    return validate_receipt(document)


def receipt_reference(document):
    validate_receipt(document)
    return _artifact_reference(document, "receipt_id", RECEIPT_SCHEMA)


def _require_credential_receipt_bytes(document, wanted):
    """Exact comparison shared by the live gate and adversarial unit controls."""
    validate_receipt(document)
    validate_receipt(wanted)
    if CI.canonical_bytes(document) != CI.canonical_bytes(wanted):
        raise A1ConstructionBindingRejected(
            "receipt differs from its fresh-replay credential")
    return document


def _passive_projection_document(document):
    """Build the no-authority MC-5 input after an outer credential check."""
    validate_receipt(document)
    body = document["body"]
    construction = body["construction_presentation"]["canonical_identity"]
    braided = body["category_output"]["canonical_identity"]
    projection = {
        "schema": PROJECTION_SCHEMA,
        "edge_profile": EDGE_PROFILE,
        "key_endpoints": [EDGES.edge_endpoint(
            "construction_presentation", "construction_presentation",
            construction)],
        "result_endpoints": [EDGES.edge_endpoint(
            "category_output", "braided_parent", braided)],
        "equivalence_profile": body["output_equivalence_ruleset"],
        "assertion_payload": {},
        "evidence_receipt": receipt_reference(document),
        "projection_authority": PROJECTION_AUTHORITY,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    CI.canonical_bytes(projection)
    return projection


def _resolved_document(resolved, reference, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise A1ConstructionBindingRejected(
                label + " reference differs from its closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
        if isinstance(exc, A1ConstructionBindingRejected):
            raise
        raise A1ConstructionBindingRejected(
            label + " does not resolve to canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise A1ConstructionBindingRejected(label + " bytes are not canonical")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise A1ConstructionBindingRejected(
            label + " bytes differ from their exact reference")
    return document


def _manifest_reference(resolved):
    manifest = resolved.manifest
    return _artifact_reference(
        manifest, "manifest_id", CLOSURE.MANIFEST_SCHEMA)


def _adapter_reference(document):
    return _artifact_reference(
        document, "adapter_record_id", ADAPTER.DOCUMENT_SCHEMA)


def _source_evidence(source_resolved, independent_resolved):
    context = CR1_ARCHIVE._bound_context()
    CR1_ARCHIVE._validate_runtime_closure(source_resolved, context)
    assembly_reference = source_resolved.artifact_reference(
        source_resolved.root_ids[0])
    assembly = _resolved_document(
        source_resolved, assembly_reference, "source receipt assembly")
    runtime_root_reference = assembly["body"]["receipt_root"]
    runtime_root = _resolved_document(
        source_resolved, runtime_root_reference, "source receipt root")
    if runtime_root_reference["artifact_schema"] != (
            CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA):
        raise A1ConstructionBindingRejected(
            "construction binding requires the A1 symmetry route")
    legacy_reference = runtime_root["body"]["legacy_root"]
    legacy, _receipt = CR1._validate_resolved_symmetry(
        source_resolved, legacy_reference)
    origins = legacy["body"]["symmetry_origins"]
    if len(origins) != 1:
        raise A1ConstructionBindingRejected(
            "A1 source has no unique materialization origin")
    origin_reference = origins[0]
    origin = _resolved_document(
        source_resolved, origin_reference, "A1 proposal origin")
    producers = origin["body"]["producer_artifacts"]
    if len(producers) != 1:
        raise A1ConstructionBindingRejected(
            "A1 source has no unique primary materialization")
    primary_reference = producers[0]
    primary = _resolved_document(
        source_resolved, primary_reference, "A1 primary materialization")
    presentation_reference = legacy["body"]["symmetry_proposal"]
    presentation = _resolved_document(
        source_resolved, presentation_reference, "A1 selected presentation")
    _require_exact_presentation_bytes(
        primary["spec"], presentation,
        "A1 materialization/selected-presentation join")

    records = ADAPTER.open_adapter_session().build_adapter_records(
        source_resolved)
    adapter_rows = []
    expected_ids = set()
    for level, record in zip(_LEVELS, records):
        reference = _adapter_reference(record)
        expected_ids.add(reference["artifact_id"])
        _resolved_document(
            independent_resolved, reference,
            "selected independent-C7 source " + level + " adapter")
        adapter_rows.append({"level": level, "artifact": reference})
    present_adapter_ids = {
        artifact_id for artifact_id in independent_resolved.artifact_ids
        if independent_resolved.artifact_reference(artifact_id)[
            "artifact_schema"] == ADAPTER.DOCUMENT_SCHEMA}
    if present_adapter_ids != expected_ids:
        raise A1ConstructionBindingRejected(
            "independent-C7 closure contains another source adapter universe")
    return {
        "level": primary["level"],
        "presentation": presentation,
        "source_closure_manifest": _manifest_reference(source_resolved),
        "source_receipt_assembly": assembly_reference,
        "source_receipt_root": runtime_root_reference,
        "source_proposal_origin": origin_reference,
        "source_materialization": primary_reference,
        "source_presentation": presentation_reference,
        "source_adapter_records": adapter_rows,
    }


def _load_reference(resolved, reference, loader, id_field, label):
    document = _resolved_document(resolved, reference, label)
    try:
        loader(CI.canonical_bytes(document))
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            label + " failed exact profile validation") from exc
    if document[id_field] != reference["artifact_id"]:
        raise A1ConstructionBindingRejected(label + " address changed")
    return document


def _validate_fixed_category_runtime_documents(
        membership_runtime, independent_runtime, *, registry_id):
    """Reject substitutes and every historical/current provenance crossing."""
    _MEMBERSHIP, INDEPENDENT_C7 = _category_validator_modules()
    if registry_id == INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID:
        (
            _MEMBERSHIP, _INDEPENDENT_C7, _EFFECTIVE, _COMPONENT,
            RUNTIME_V8, RUNTIME_V9,
        ) = _science_modules()
        try:
            RUNTIME_V8.validate_registry(membership_runtime)
            RUNTIME_V9.validate_registry(independent_runtime)
        except (KeyError, TypeError, ValueError) as exc:
            raise A1ConstructionBindingRejected(
                "category evidence does not use the exact historical "
                "Runtime-v8/v9 contracts") from exc
    elif registry_id == INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID:
        expected_membership, expected_independent = (
            _current_category_runtime_documents())
        if (
                membership_runtime != expected_membership or
                independent_runtime != expected_independent):
            raise A1ConstructionBindingRejected(
                "category evidence does not use the exact flat-current "
                "membership/independent-C7 Runtime contracts")
    else:
        raise A1ConstructionBindingRejected(
            "category evidence names an unsupported independent-C7 "
            "Runtime mode")
    return membership_runtime, independent_runtime


def _category_evidence(independent_manifest, independent_resolved):
    MEMBERSHIP, INDEPENDENT_C7 = _category_validator_modules()
    registry_id = INDEPENDENT_C7._registry_id(independent_resolved)
    if registry_id not in INDEPENDENT_C7.ACCEPTED_PROFILE_REGISTRY_IDS:
        raise A1ConstructionBindingRejected(
            "construction binding received an unsupported independent-C7 "
            "profile registry")
    body = independent_manifest["body"]
    if [row["level"] for row in body["replays"]] != list(_LEVELS):
        raise A1ConstructionBindingRejected(
            "construction binding requires the complete F/R replay pair")
    membership = _load_reference(
        independent_resolved, body["category_membership_manifest"],
        MEMBERSHIP.loads_manifest, "manifest_id",
        "category membership manifest")
    membership_rows = membership["body"]["memberships"]
    replay_rows = body["replays"]
    if (
            [row["level"] for row in membership_rows] != list(_LEVELS) or
            [row["receipt"] for row in membership_rows] != [
                _load_reference(
                    independent_resolved, row["replay"],
                    INDEPENDENT_C7.loads_replay, "replay_id",
                    "independent C7 " + row["level"] + " replay")[
                        "body"]["candidate_membership_receipt"]
                for row in replay_rows]):
        raise A1ConstructionBindingRejected(
            "independent C7 and membership F/R accounting differ")
    replays = [
        _load_reference(
            independent_resolved, row["replay"],
            INDEPENDENT_C7.loads_replay, "replay_id",
            "independent C7 " + row["level"] + " replay")
        for row in replay_rows]
    identities = [row["category_identity"] for row in replay_rows]
    for replay, identity, level in zip(replays, identities, _LEVELS):
        _same_identity(
            replay["body"]["independent_category_identity"], identity,
            "independent C7 " + level + " category identity")
        _same_identity(
            membership_rows[0 if level == "F" else 1]["category_identity"],
            identity, "membership/independent C7 " + level + " identity")
    _same_identity(
        identities[0], K2.expected_f_parent_identity(identities[1]),
        "independent C7 R-to-F parent")

    runtime = _load_reference(
        independent_resolved, body["runtime_contract"],
        INDEPENDENT_C7.loads_runtime, "runtime_id",
        "independent C7 runtime")
    membership_runtime = _load_reference(
        independent_resolved, membership["body"]["runtime_contract"],
        MEMBERSHIP.loads_runtime, "runtime_id", "membership runtime")
    _validate_fixed_category_runtime_documents(
        membership_runtime, runtime, registry_id=registry_id)
    if runtime["body"]["base_category_membership_runtime"] != (
            MEMBERSHIP.runtime_reference(membership_runtime)):
        raise A1ConstructionBindingRejected(
            "independent C7 runtime changed its membership parent")

    if registry_id == INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID:
        (
            _MEMBERSHIP, _INDEPENDENT_C7, EFFECTIVE_V22, COMPONENT_V22,
            _RUNTIME_V8, _RUNTIME_V9,
        ) = _science_modules()
        effective, _raw = EFFECTIVE_V22.load_registry(
            expected_semantic_sha256=EFFECTIVE_V22.REGISTRY_SEMANTIC_SHA256)
        expected_component = EFFECTIVE_V22.component_binding(
            COMPONENT_V22.ROLE, scope=COMPONENT_V22.SCOPE,
            registry=effective)
    else:
        _expected_membership, expected_independent = (
            _current_category_runtime_documents())
        expected_component = expected_independent["body"][
            "profile_component_binding"]
    if runtime["body"]["profile_component_binding"] != expected_component:
        raise A1ConstructionBindingRejected(
            "independent C7 runtime uses another component binding")

    return {
        "independent_closure_manifest": _manifest_reference(
            independent_resolved),
        "category_membership_manifest": body[
            "category_membership_manifest"],
        "category_membership_receipts": [
            {"level": row["level"], "artifact": row["receipt"]}
            for row in membership_rows],
        "independent_c7_manifest": INDEPENDENT_C7.manifest_reference(
            independent_manifest),
        "independent_c7_replays": [
            {"level": row["level"], "artifact": row["replay"]}
            for row in replay_rows],
        "membership_runtime": membership["body"]["runtime_contract"],
        "independent_c7_runtime": body["runtime_contract"],
        "effective_component_registry": runtime["body"][
            "effective_component_registry"],
        "membership_component_binding": K2.canonical_identity_reference(
            membership_runtime["body"]["profile_component_binding"]),
        "independent_c7_component_binding":
            K2.canonical_identity_reference(
                runtime["body"]["profile_component_binding"]),
        "fusion_identity": identities[0],
        "braided_identity": identities[1],
    }


def _validate_a1_artifact_structure(artifact, manifest):
    """Validate every A1 lineage join without rerunning formula algebra."""
    if (
            not isinstance(artifact, dict) or
            set(artifact) != {
                "schema", "family_manifest_identity",
                "family_member_identity", "construction_replay_identity"} or
            artifact.get("schema") != A1.ARTIFACT_SCHEMA):
        raise A1ConstructionBindingRejected(
            "committed A1 member has another artifact shape")
    manifest_identity = artifact["family_manifest_identity"]
    member_identity = artifact["family_member_identity"]
    replay_identity = artifact["construction_replay_identity"]
    try:
        CI.validate_identity(
            manifest_identity,
            expected_domain=A1.ORIGIN.FAMILY_MANIFEST_DOMAIN,
            expected_namespace="FM")
        A1.validate_manifest(manifest_identity["payload"])
        expected_manifest = CI.mint_identity(
            A1.ORIGIN.FAMILY_MANIFEST_DOMAIN, "FM", manifest)
        _same_identity(
            manifest_identity, expected_manifest,
            "committed A1 family-manifest identity")

        CI.validate_identity(
            member_identity,
            expected_domain=A1.ORIGIN.FAMILY_MEMBER_DOMAIN,
            expected_namespace="FPM")
        member = member_identity["payload"]
        coordinates = member.get("coordinates")
        level = coordinates.get("level") if isinstance(
            coordinates, dict) else None
        if (
                set(member) != {
                    "schema", "family_manifest_id", "construction_ruleset",
                    "admission_grade", "coverage_ordinal", "coordinates"} or
                member.get("schema") != A1.MEMBER_SCHEMA or
                member.get("family_manifest_id") != manifest_identity["id"] or
                member.get("construction_ruleset") != A1.RULESET or
                member.get("admission_grade") != A1.ADMISSION_GRADE):
            raise ValueError("A1 member profile changed")
        expected_member = CI.mint_identity(
            A1.ORIGIN.FAMILY_MEMBER_DOMAIN, "FPM",
            A1._member_payload(manifest_identity, manifest, level))
        _same_identity(
            member_identity, expected_member,
            "committed A1 family-member identity")

        CI.validate_identity(
            replay_identity,
            expected_domain=A1.ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
            expected_namespace="CR")
        replay = replay_identity["payload"]
        if (
                set(replay) != {
                    "schema", "construction_ruleset", "admission_grade",
                    "family_manifest_id", "family_member_id",
                    "verification_contract", "candidate"} or
                replay.get("schema") != A1.REPLAY_SCHEMA or
                replay.get("construction_ruleset") != A1.RULESET or
                replay.get("admission_grade") != A1.ADMISSION_GRADE or
                replay.get("family_manifest_id") != manifest_identity["id"] or
                replay.get("family_member_id") != member_identity["id"] or
                replay.get("verification_contract") != {
                    "formula_reconstruction":
                        "independent_q_integer_quotient_q6j@v1",
                    "fusion_verifier": "Verify.verify_fusion_category",
                    "braiding_verifier": "Verify.verify_braided",
                    "classification_crosscheck": "Verify.verify_modular",
                    "fresh_reexecution_required_for_authority": True,
                }):
            raise ValueError("A1 construction-replay profile changed")

        candidate = replay["candidate"]
        if (
                not isinstance(candidate, dict) or
                set(candidate) != {
                    "schema", "construction_ruleset", "family_member_id",
                    "data_profile", "product_spine_eligible", "coordinates",
                    "formula_contract", "standard_zeta",
                    "qfactorial_index_max", "spec", "based_ring_identity",
                    "coverage", "producer_checks", "claim_boundaries"} or
                candidate.get("schema") != A1.CANDIDATE_SCHEMA or
                candidate.get("construction_ruleset") != A1.RULESET or
                candidate.get("family_member_id") != member_identity["id"] or
                candidate.get("data_profile") != A1.DATA_PROFILE or
                candidate.get("product_spine_eligible") is not True or
                candidate.get("formula_contract") != A1.FORMULA_CONTRACT or
                candidate.get("producer_checks") != A1.PRODUCER_CHECKS or
                candidate.get("claim_boundaries") != {
                    "braided_fusion_category_presentation": True,
                    "pentagon_and_hexagon_authority_requires_independent_replay":
                        True,
                    "compatible_unitarity_claimed": False,
                    "microscopic_realization_claimed": False,
                }):
            raise ValueError("A1 candidate profile changed")
        _require_exact_presentation_bytes(
            candidate["coordinates"], coordinates,
            "A1 candidate/member coordinate join")
        A1.validate_primary_output({
            "schema": A1.PRIMARY_SCHEMA,
            "level": level,
            "standard_zeta": candidate["standard_zeta"],
            "qfactorial_index_max": candidate["qfactorial_index_max"],
            "spec": candidate["spec"],
            "coverage": candidate["coverage"],
            "producer_checks": candidate["producer_checks"],
        }, expected_level=level)
        K2.validate_based_ring_identity(candidate["based_ring_identity"])
        expected_ring = K2.mint_based_ring_identity(
            candidate["spec"]["labels"], candidate["spec"]["unit"],
            candidate["spec"]["N"])
        _same_identity(
            candidate["based_ring_identity"], expected_ring,
            "A1 candidate based-ring identity")
        expected_replay = CI.mint_identity(
            A1.ORIGIN.CONSTRUCTION_REPLAY_DOMAIN, "CR", replay)
        _same_identity(
            replay_identity, expected_replay,
            "committed A1 construction-replay identity")
        CI.canonical_bytes(artifact)
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, A1ConstructionBindingRejected):
            raise
        raise A1ConstructionBindingRejected(
            "committed A1 member failed no-rerun structural validation") from exc
    return artifact


def _validate_committed_a1_release(run, artifacts, persisted):
    """Bind the immutable promoted family bytes and historical implementation."""
    try:
        A1_CAMPAIGN._validate_historical_implementation(_REPO, run)
        manifest, manifest_raw = A1_CAMPAIGN._exact_json_file(
            os.path.join(
                _REPO, *A1_CAMPAIGN.MANIFEST_RELATIVE.split("/")),
            "committed A1 S1 family manifest", require_canonical=False)
        A1.validate_manifest(manifest)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise A1ConstructionBindingRejected(
            "committed A1 release lost its historical implementation or "
            "manifest binding") from exc
    if (
            run["family_manifest"] != {
                "file": A1_CAMPAIGN.MANIFEST_RELATIVE,
                "sha256": _sha256(manifest_raw),
            } or
            _sha256(CI.canonical_bytes(persisted)) !=
                _A1_RELEASE_REPLAY_SEMANTIC_SHA256):
        raise A1ConstructionBindingRejected(
            "committed A1 release bytes differ from the immutable binding")
    expected_levels = [
        point["level"] for point in manifest["parameter_points"]]
    if [
            artifact["family_member_identity"]["payload"]["coordinates"][
                "level"] for artifact in artifacts] != expected_levels:
        raise A1ConstructionBindingRejected(
            "committed A1 release does not exhaust its manifest in order")
    for artifact in artifacts:
        _validate_a1_artifact_structure(artifact, manifest)
    expected_manifest = CI.mint_identity(
        A1.ORIGIN.FAMILY_MANIFEST_DOMAIN, "FM", manifest)
    family_replay = persisted["family_replay"]
    _same_identity(
        family_replay["family_manifest_identity"], expected_manifest,
        "committed A1 family replay manifest")
    if (
            family_replay["parameter_points"] != manifest["parameter_points"] or
            family_replay["artifact_set_sha256"] != _sha256(
                b"\n".join(CI.canonical_bytes(item) for item in artifacts))):
        raise A1ConstructionBindingRejected(
            "committed A1 family replay does not bind its exact members")
    return persisted


def _family_evidence(level, presentation, fusion_identity, braided_identity):
    run, artifacts, persisted = A1_CAMPAIGN.load_evidence(
        _A1_RELEASE_ROOT, fresh_validate_members=False)
    _validate_committed_a1_release(run, artifacts, persisted)
    matches = [
        artifact for artifact in artifacts
        if artifact["family_member_identity"]["payload"]["coordinates"][
            "level"] == level]
    if len(matches) != 1:
        raise A1ConstructionBindingRejected(
            "committed A1 family release has no unique level member")
    artifact = matches[0]
    construction = artifact["construction_replay_identity"]
    candidate = construction["payload"]["candidate"]
    _require_exact_presentation_bytes(
        candidate["spec"], presentation,
        "released A1 construction/CR-1 presentation join")
    member_rows = [
        row for row in persisted["family_replay"]["members"]
        if row["level"] == level]
    if len(member_rows) != 1:
        raise A1ConstructionBindingRejected(
            "committed A1 family replay has no unique level member")
    ordinary = member_rows[0]["ordinary_spine_integration"]
    _same_identity(
        ordinary["f_spine_identity"], fusion_identity,
        "released A1 F identity")
    _same_identity(
        ordinary["r_spine_identity"], braided_identity,
        "released A1 R identity")
    return {
        "family_release_replay": _content_reference(
            persisted, A1_CAMPAIGN.REPLAY_SCHEMA,
            "a1-family-release-replay-sha256-"),
        "family_manifest_identity": K2.canonical_identity_reference(
            artifact["family_manifest_identity"]),
        "family_member_identity": K2.canonical_identity_reference(
            artifact["family_member_identity"]),
        "construction_replay_identity": _artifact_reference(
            construction, "id",
            _CONSTRUCTION_REPLAY_IDENTITY_ARTIFACT_SCHEMA),
    }


def _derive_receipt_after_exact_joins(
        source_resolved, independent_manifest, independent_resolved):
    """Derive one receipt candidate after every cheap exact join.

    This helper cannot mint the process-local result credential.  Its caller
    must still consume one same-closure fresh-C7 observation or perform the
    complete fresh replay before exposing any operational receipt.  Keeping
    that gate inside the private credential factory prevents a caller-selected
    callback or serialized assertion from replacing the scientific replay.
    """
    if not isinstance(source_resolved, CLOSURE.ResolvedArtifactClosure):
        raise A1ConstructionBindingRejected(
            "credential issuance requires a resolved CR-1 source closure")
    if not isinstance(independent_resolved, CLOSURE.ResolvedArtifactClosure):
        raise A1ConstructionBindingRejected(
            "credential issuance requires a resolved independent-C7 closure")
    # Reject cheap exact source/category/family join failures before spending
    # another full independent replay.  No result credential exists yet.
    source = _source_evidence(source_resolved, independent_resolved)
    category = _category_evidence(
        independent_manifest, independent_resolved)
    family = _family_evidence(
        source["level"], source["presentation"],
        category["fusion_identity"], category["braided_identity"])
    construction = construction_presentation_identity(
        family["family_manifest_identity"]["canonical_identity"],
        family["family_member_identity"]["canonical_identity"])
    evidence = {
        **{key: value for key, value in source.items()
           if key not in {"level", "presentation"}},
        **family,
        **{key: value for key, value in category.items()
           if key not in {"fusion_identity", "braided_identity"}},
    }
    receipt = _receipt_document(
        evidence, construction, category["fusion_identity"],
        category["braided_identity"])
    return receipt


def _index_exact_evidence_assignments(assignments):
    """Testable exact-byte collision boundary used by closure fixtures."""
    return CLOSURE._index_assignments(assignments)


def _require_issuing_process(issuing_pid):
    if issuing_pid != os.getpid():
        raise A1ConstructionBindingRejected(
            "construction credential belongs to another process")
    return issuing_pid


def _build_credential_api():
    """Close replay-observation and result state; expose no issuer token."""
    observed = {}
    issued = {}
    observation_lock = threading.Lock()

    class FreshC7Observation:
        """One-shot A1-local observation of a fresh exact C7 replay.

        This is deliberately not a general independent-C7 proof object.  It
        can only suppress the immediately redundant replay inside this same
        A1 binding wrapper and grants no durable or scientific authority.
        """

        __slots__ = ()

        def __new__(cls, *_args, **_kwargs):
            raise TypeError(
                "fresh-C7 observations require a fixed A1 replay")

        def __setattr__(self, _name, _value):
            raise AttributeError("fresh-C7 observations are immutable")

        def __reduce__(self):
            raise TypeError("fresh-C7 observations are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("fresh-C7 observations are process-local")

        def __copy__(self):
            raise TypeError("fresh-C7 observations cannot be copied")

        def __deepcopy__(self, _memo):
            raise TypeError("fresh-C7 observations cannot be copied")

        @property
        def scientific_authority(self):
            return False

        @property
        def released_authority(self):
            return False

        @property
        def product_authority(self):
            return False

    def observe(independent_manifest, independent_resolved):
        """Freshly replay C7 once and retain only a same-transaction permit."""
        manifest_snapshot, manifest_raw = _snapshot_independent_manifest(
            independent_manifest)
        if type(independent_resolved) is not CLOSURE.ResolvedArtifactClosure:
            raise A1ConstructionBindingRejected(
                "fresh-C7 observation requires a resolved independent-C7 "
                "closure")
        try:
            closure_raw = CI.canonical_bytes(independent_resolved.manifest)
        except (KeyError, TypeError, ValueError) as exc:
            raise A1ConstructionBindingRejected(
                "fresh-C7 observation inputs are not canonical exact bytes") \
                from exc
        _MEMBERSHIP, INDEPENDENT_C7 = _category_validator_modules()
        INDEPENDENT_C7.validate_resolved_manifest(
            manifest_snapshot, independent_resolved)
        _require_manifest_snapshot(manifest_snapshot, manifest_raw)
        if CI.canonical_bytes(independent_resolved.manifest) != closure_raw:
            raise A1ConstructionBindingRejected(
                "fresh-C7 observation closure changed during replay")
        permit = object.__new__(FreshC7Observation)
        with observation_lock:
            observed[id(permit)] = (
                permit, independent_resolved, manifest_raw, closure_raw,
                os.getpid())
        return permit

    def consume_observation(
            observation, manifest_snapshot, manifest_raw,
            independent_resolved, closure_raw):
        """Atomically consume one exact-object replay observation."""
        _require_manifest_snapshot(manifest_snapshot, manifest_raw)
        # Check a forked inherited observation before touching a lock that may
        # itself have been inherited while held by another parent thread.
        row = observed.get(id(observation))
        if row is not None and row[0] is observation and row[4] != os.getpid():
            raise A1ConstructionBindingRejected(
                "fresh-C7 observation belongs to another process")
        with observation_lock:
            row = observed.get(id(observation))
            if (
                    type(observation) is not FreshC7Observation or
                    row is None or row[0] is not observation):
                raise A1ConstructionBindingRejected(
                    "a live unused fresh-C7 observation is required")
            if row[4] != os.getpid():
                raise A1ConstructionBindingRejected(
                    "fresh-C7 observation belongs to another process")
            if row[1] is not independent_resolved:
                raise A1ConstructionBindingRejected(
                    "fresh-C7 observation belongs to another closure "
                    "transaction")
            if row[2] != manifest_raw or row[3] != closure_raw:
                raise A1ConstructionBindingRejected(
                    "fresh-C7 observation exact closure bytes changed")
            # Keep the strong reference until every check succeeds, then make
            # the permit one-shot before the result credential can be minted.
            del observed[id(observation)]
        return observation

    class Credential:
        """Nonserializable result credential from one fresh replay."""

        __slots__ = ()

        def __new__(cls, *_args, **_kwargs):
            raise TypeError(
                "construction-binding credentials require fresh replay")

        def __setattr__(self, _name, _value):
            raise AttributeError(
                "construction-binding credentials are immutable")

        def __reduce__(self):
            raise TypeError(
                "construction-binding credentials are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError(
                "construction-binding credentials are process-local")

        def __copy__(self):
            raise TypeError(
                "construction-binding credentials cannot be copied")

        def __deepcopy__(self, _memo):
            raise TypeError(
                "construction-binding credentials cannot be copied")

        @property
        def scientific_authority(self):
            return False

        @property
        def released_authority(self):
            return False

        @property
        def product_authority(self):
            return False

    def expected(credential):
        row = issued.get(id(credential))
        if (
                not isinstance(credential, Credential) or row is None or
                row[0] is not credential):
            raise A1ConstructionBindingRejected(
                "a live fresh-replay construction credential is required")
        _require_issuing_process(row[2])
        document = CI.loads_exact_json(row[1].decode("utf-8"))
        validate_receipt(document)
        return document

    def issue(
            source_resolved, independent_manifest, independent_resolved, *,
            fresh_c7_observation=None):
        # Detach caller-owned mutable data exactly once at the API boundary.
        # Every later stage consumes this same private snapshot and raw bytes.
        manifest_snapshot, manifest_raw = _snapshot_independent_manifest(
            independent_manifest)
        closure_raw = None
        if fresh_c7_observation is not None:
            try:
                closure_raw = CI.canonical_bytes(
                    independent_resolved.manifest)
            except (AttributeError, KeyError, TypeError, ValueError) as exc:
                raise A1ConstructionBindingRejected(
                    "fresh-C7 observation lacks an exact resolved closure") \
                    from exc
        document = _derive_receipt_after_exact_joins(
            source_resolved, manifest_snapshot, independent_resolved)
        _require_manifest_snapshot(manifest_snapshot, manifest_raw)
        if fresh_c7_observation is None:
            _MEMBERSHIP, INDEPENDENT_C7 = _category_validator_modules()
            INDEPENDENT_C7.validate_resolved_manifest(
                manifest_snapshot, independent_resolved)
            _require_manifest_snapshot(manifest_snapshot, manifest_raw)
        else:
            # An invalid supplied permit is a contract failure.  Only an
            # explicit None selects the scientifically complete fallback.
            consume_observation(
                fresh_c7_observation, manifest_snapshot, manifest_raw,
                independent_resolved, closure_raw)
        permit = object.__new__(Credential)
        issued[id(permit)] = (
            permit, CI.canonical_bytes(document), os.getpid())
        return permit

    def validate_operational(document, *, credential_capability):
        """Reopen one exact receipt; fail closed without the live credential."""
        wanted = expected(credential_capability)
        return _require_credential_receipt_bytes(document, wanted)

    def mint(credential_capability):
        """Materialize the credential-bound receipt without category algebra."""
        document = expected(credential_capability)
        return validate_operational(
            document, credential_capability=credential_capability)

    def project(document, *, credential_capability):
        """Return passive exact inputs for the accepted MC-5 profile.

        The projection is not an edge key, result, verdict, claim record, or
        conflict-fold output.  A later released path must consume it globally
        and retain equal proofs as separate claim evidence.
        """
        validate_operational(
            document, credential_capability=credential_capability)
        return _passive_projection_document(document)

    return (
        FreshC7Observation, observe, Credential, issue,
        validate_operational, mint, project)


(
    _FreshIndependentC7Observation,
    observe_fresh_independent_c7_for_a1,
    ValidatedA1ConstructionBindingCredential,
    issue_after_fresh_replay,
    validate_operational_receipt,
    mint_receipt,
    project_internal_category_construction,
) = _build_credential_api()
del _build_credential_api
