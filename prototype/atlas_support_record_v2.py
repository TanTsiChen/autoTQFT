"""Context-bound F/R support from complete scalar-lane presentations.

Each record retains only its own complete primary artifact, validity
proposition, direct component result, exact component binding, and direct
support dependencies.  The based-ring E3 package remains in the admitted v1
subject/context records below this layer and is not copied here.

``scalar`` describes the multiplicity-free equivalence algorithm, not a
partial artifact or a weaker category subject.  Each input is a complete F or
R presentation and therefore retains the registered ``f_coordinates`` or
``r_coordinates`` artifact and ``fusion_parent`` or ``braided_parent``
subject kind.  The records resolve one proved-valid presentation orbit.  They
do not prove solution-family exhaustion, enumerate all braidings, admit
themselves, mutate state, call a writer, or grant release/product authority.
"""

import copy
import json
import os
from functools import cmp_to_key, lru_cache

import jsonschema

import atlas_fr_context_subject as CONTEXT
import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_support_record_v1 as SUPPORT_V1
import canonical_identity as CI
import identity_domain_registry_artifact_v11 as IDENTITIES
import kb_identity_v2 as K2


DOCUMENT_SCHEMA = "scientific-subject-resolution-record@v2-candidate"
BODY_SCHEMA = "scientific-subject-resolution-record-body@v2"
F_SUPPORT_PROFILE = (
    "fusion-category-from-complete-scalar-presentation-validity-and-"
    "admitted-based-ring-context@candidate-v3")
R_SUPPORT_PROFILE = (
    "braided-fusion-category-from-complete-scalar-presentation-validity-"
    "fusion-parent-and-admitted-based-ring-context@candidate-v3")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_support_records_v2_candidate.schema.json")

_SUBJECT_PROFILE = {
    "object_kind": "scientific_subject_resolution_record",
    "identity_profile": "scientific-subject-resolution-record-body@v2",
    "equivalence_ruleset": (
        "exact-subject-parent-artifact-proposition-direct-result-"
        "dependency-body-equality@v2"),
}

_LEVEL = {
    "F": {
        "scope": CONTEXT.F_SCOPE,
        "support_profile": F_SUPPORT_PROFILE,
        "subject_kind": "fusion_parent",
        "parent_kind": "based_ring",
        "artifact_profile": "f_coordinates",
        "proposition_role": "fusion_category_validity",
    },
    "R": {
        "scope": CONTEXT.R_SCOPE,
        "support_profile": R_SUPPORT_PROFILE,
        "subject_kind": "braided_parent",
        "parent_kind": "fusion_parent",
        "artifact_profile": "r_coordinates",
        "proposition_role": "braided_fusion_category_validity",
    },
}


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _profile_entry():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_SUBJECT_PROFILE,),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)[
                _SUBJECT_PROFILE["identity_profile"]]


def _mint(payload):
    entry = _profile_entry()
    # One whole-payload snapshot isolates the returned immutable candidate
    # while preserving repeated identity objects as an in-memory DAG.  The
    # logical exact-JSON expansion and resulting ID are unchanged.
    snapshot = copy.deepcopy(payload)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], snapshot)


def _validate_profile_identity(identity):
    entry = _profile_entry()
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("support-v2 identity differs from its bound profile")
    return identity


def _reference(identity):
    RECORD_ENGINE.validate_identity_streaming(identity)
    return {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": identity["id"],
        "canonical_identity": identity,
    }


def _reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ValueError(label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    RECORD_ENGINE.validate_identity_streaming(identity)
    if reference["id"] != identity["id"]:
        raise ValueError(label + " reference changed")
    return identity


def _same_identity(left, right, label):
    RECORD_ENGINE.validate_identity_streaming(left)
    RECORD_ENGINE.validate_identity_streaming(right)
    if (
            left["id"] != right["id"] or
            not RECORD_ENGINE.compare_identity_for_write_streaming(
                left, right)):
        raise ValueError(label + " identities differ")


def _document(identity):
    return {
        "schema": DOCUMENT_SCHEMA,
        "support_record_id": identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "support_record_id", "canonical_identity"} or
            document.get("schema") != DOCUMENT_SCHEMA):
        raise ValueError("invalid typed support-v2 document")
    identity = _validate_profile_identity(document["canonical_identity"])
    if document["support_record_id"] != identity["id"]:
        raise ValueError("support-v2 address changed")
    return identity


def _runtime_components(runtime_identity):
    contract = RUNTIME.validate_runtime_contract_identity(runtime_identity)
    result = {}
    for row in contract["required_component_scopes"]:
        key = (row["role"], row["scope"])
        if key in result:
            raise ValueError("runtime repeats a validator-component scope")
        result[key] = row["component"]
    return contract, result


def _component(components, scope):
    key = ("subject_and_parent_validator", scope)
    if key not in components:
        raise ValueError("runtime omits the context-bound F/R component")
    identity = components[key]
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_namespace="VC")
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("role") != key[0] or
            payload.get("scope") != scope or
            payload.get("released_authority") is not False or
            payload.get("product_authority") is not False):
        raise ValueError("runtime F/R component binding changed scope")
    return identity


def _v1_document_identity(document, schema, label):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "support_record_id", "canonical_identity"} or
            document.get("schema") != schema):
        raise ValueError(label + " has the wrong typed document")
    identity = document["canonical_identity"]
    RECORD_ENGINE.validate_identity_streaming(identity)
    if document["support_record_id"] != identity["id"]:
        raise ValueError(label + " address changed")
    return identity


def _record_runtime(identity, label):
    body = identity.get("payload")
    if not isinstance(body, dict) or "runtime_contract" not in body:
        raise ValueError(label + " has no runtime binding")
    return _reference_identity(body["runtime_contract"], label + " runtime")


def _canonical_dependencies(identities):
    references = [_reference(identity) for identity in identities]
    references.sort(
        key=cmp_to_key(RECORD_ENGINE.iterative_canonical_compare))
    if len({row["id"] for row in references}) != len(references):
        raise ValueError("support-v2 direct dependencies repeat")
    return references


def _result_identity(result, level):
    RECORD_ENGINE.validate_identity_streaming(
        result, expected_namespace="XR")
    body = result.get("payload")
    if (
            not isinstance(body, dict) or
            body.get("schema") != CONTEXT.RESULT_BODY_SCHEMA or
            body.get("level") != level or
            body.get("scope") != _LEVEL[level]["scope"] or
            body.get("context_consumed") is not True or
            body.get("solution_family_exhaustion_computed") is not False or
            body.get("solution_set_orbit_partition_computed") is not False or
            body.get("global_braiding_enumeration_computed") is not False or
            body.get("released_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError("direct F/R result crossed its scientific boundary")
    return result


def _base_inputs(
        level, runtime_identity, proposition_identity, resolution_result,
        subject_record, context_relation_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity):
    _contract, components = _runtime_components(runtime_identity)
    component = _component(components, _LEVEL[level]["scope"])
    subject_identity = _v1_document_identity(
        subject_record, SUPPORT_V1.SUBJECT_DOCUMENT_SCHEMA,
        "based-ring subject dependency")
    relation_identity = _v1_document_identity(
        context_relation_record, SUPPORT_V1.RELATION_DOCUMENT_SCHEMA,
        "context relation dependency")
    for dependency, label in (
            (subject_identity, "based-ring subject dependency"),
            (relation_identity, "context relation dependency")):
        _same_identity(
            _record_runtime(dependency, label), runtime_identity,
            label + " runtime")
    result = _result_identity(resolution_result, level)
    result_body = result["payload"]
    _same_identity(
        _reference_identity(
            result_body["component_binding"], "direct result component"),
        component, "direct result component")
    _same_identity(
        _reference_identity(
            result_body["validity_proposition"],
            "direct result proposition"),
        proposition_identity, "direct result proposition")
    primary_identity = _reference_identity(
        result_body["logical_presentation"],
        "direct result primary artifact")
    _same_identity(
        _reference_identity(
            result_body["based_ring_subject_support"],
            "direct result based-ring support"),
        subject_identity, "direct result based-ring support")
    _same_identity(
        _reference_identity(
            result_body["equivalence_context_relation"],
            "direct result context relation"),
        relation_identity, "direct result context relation")
    return (
        component, subject_identity, relation_identity, result,
        primary_identity)


def _payload(
        level, runtime_identity, proposition_identity, logical_identity,
        resolution_result, component, dependencies):
    profile = _LEVEL[level]
    result_body = resolution_result["payload"]
    subject = _reference_identity(
        result_body["semantic_subject"], "resolved F/R subject")
    parent = _reference_identity(
        result_body["semantic_parent"], "resolved F/R parent")
    return {
        "schema": BODY_SCHEMA,
        "runtime_contract": _reference(runtime_identity),
        "support_profile": profile["support_profile"],
        "resolution_level": level,
        "subject_kind": profile["subject_kind"],
        "subject": _reference(subject),
        "semantic_parent_kind": profile["parent_kind"],
        "semantic_parent": _reference(parent),
        "primary_artifact": {
            "role": "subject_coordinates",
            "artifact_profile": profile["artifact_profile"],
            "artifact": _reference(logical_identity),
        },
        "validity_proposition": {
            "role": profile["proposition_role"],
            "proposition": _reference(proposition_identity),
        },
        "direct_validation_result": _reference(resolution_result),
        "component_binding": {
            "role": "subject_and_parent_validator",
            "scope": profile["scope"],
            "component": _reference(component),
        },
        "support_dependencies": _canonical_dependencies(dependencies),
        "outcome": "PROVED_RESOLVED",
        "complete_primary_artifact": True,
        "complete_direct_validation_result": True,
        "context_consumed": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "complete_support_accounting": True,
        "released_authority": False,
        "product_authority": False,
    }


def build_f_subject_resolution_record(
        runtime_identity, proposition_identity, resolution_result, *,
        subject_record, context_relation_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity, julia_bin=None, julia_project=None):
    """Build one F-orbit support record with exactly two direct supports."""
    (
        component, subject_identity, relation_identity, result,
        primary_identity,
    ) = _base_inputs(
        "F", runtime_identity, proposition_identity, resolution_result,
        subject_record, context_relation_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity)
    CONTEXT.validate_resolution_result(
        result, proposition_identity, scope=CONTEXT.F_SCOPE,
        component_binding=component,
        context_relation_record=context_relation_record,
        subject_record=subject_record,
        equivalence_context=equivalence_context,
        context_relation_admission_receipt=
            context_relation_admission_receipt,
        context_admission_manifest=context_admission_manifest,
        logical_identity=logical_identity,
        julia_bin=julia_bin, julia_project=julia_project)
    payload = _payload(
        "F", runtime_identity, proposition_identity, primary_identity,
        result, component, (subject_identity, relation_identity))
    identity = _mint(payload)
    document = _document(identity)
    jsonschema.validate(document, _load_schema())
    return document


def _f_dependency_record(document, runtime_identity):
    identity = _document_identity(document)
    body = identity["payload"]
    if (
            body.get("resolution_level") != "F" or
            body.get("support_profile") != F_SUPPORT_PROFILE):
        raise ValueError("R support requires an exact F support dependency")
    _same_identity(
        _record_runtime(identity, "F support dependency"), runtime_identity,
        "F support dependency runtime")
    return identity


def build_r_subject_resolution_record(
        runtime_identity, proposition_identity, resolution_result, *,
        fusion_subject_record, subject_record, context_relation_record,
        equivalence_context, context_relation_admission_receipt,
        context_admission_manifest, logical_identity,
        julia_bin=None, julia_project=None):
    """Build one joint-F/R orbit support record with exact F and context deps."""
    (
        component, _subject_identity, relation_identity, result,
        primary_identity,
    ) = _base_inputs(
        "R", runtime_identity, proposition_identity, resolution_result,
        subject_record, context_relation_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity)
    fusion_identity = _f_dependency_record(
        fusion_subject_record, runtime_identity)
    fusion_body = fusion_identity["payload"]
    fusion_result = _reference_identity(
        fusion_body["direct_validation_result"], "F support result")
    fusion_component = _reference_identity(
        fusion_body["component_binding"]["component"],
        "F support component")
    _same_identity(
        _reference_identity(
            result["payload"]["fusion_context_result"],
            "R-result F parent result"),
        fusion_result, "R-result F parent result")
    _same_identity(
        _reference_identity(
            result["payload"]["semantic_parent"],
            "R-result F semantic parent"),
        _reference_identity(fusion_body["subject"], "F support subject"),
        "R-result F semantic parent")
    CONTEXT.validate_resolution_result(
        result, proposition_identity, scope=CONTEXT.R_SCOPE,
        component_binding=component,
        context_relation_record=context_relation_record,
        subject_record=subject_record,
        equivalence_context=equivalence_context,
        context_relation_admission_receipt=
            context_relation_admission_receipt,
        context_admission_manifest=context_admission_manifest,
        logical_identity=logical_identity,
        fusion_context_result=fusion_result,
        fusion_component_binding=fusion_component,
        julia_bin=julia_bin, julia_project=julia_project)
    payload = _payload(
        "R", runtime_identity, proposition_identity, primary_identity,
        result, component, (fusion_identity, relation_identity))
    identity = _mint(payload)
    document = _document(identity)
    jsonschema.validate(document, _load_schema())
    return document


def validate_f_subject_resolution_record(document, **inputs):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(document)
    runtime_identity = _record_runtime(identity, "F support")
    expected = build_f_subject_resolution_record(runtime_identity, **inputs)
    _same_identity(
        identity, expected["canonical_identity"], "F support-v2 record")
    return document


def validate_r_subject_resolution_record(document, **inputs):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(document)
    runtime_identity = _record_runtime(identity, "R support")
    expected = build_r_subject_resolution_record(runtime_identity, **inputs)
    _same_identity(
        identity, expected["canonical_identity"], "R support-v2 record")
    return document


def validate_support_record(document, **inputs):
    identity = _document_identity(document)
    level = identity["payload"].get("resolution_level")
    if level == "F":
        return validate_f_subject_resolution_record(document, **inputs)
    if level == "R":
        return validate_r_subject_resolution_record(document, **inputs)
    raise ValueError("support-v2 record has an unsupported resolution level")
