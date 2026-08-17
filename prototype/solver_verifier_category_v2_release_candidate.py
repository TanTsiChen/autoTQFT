"""ADR-0042 scalar/A1 category release-basis candidate records.

This module is deliberately pre-activation.  It remints route-independent
mathematical F and joint-F/R category identities from a complete canonical
``spec@v3`` presentation, binds a mechanically complete route-role manifest,
joins that evidence into a proposed release assurance, and records one exact
presentation membership.  Every output is content-addressed under the v17
proposal registry and carries no released, current-view, writer, product,
census, or genesis authority.

Pair, selected-scope, and partition records are implemented in the same
identity registry but remain separate propositions.  No function in this
module invokes a solver, ideal engine, pentagon/hexagon evaluator, C6, C7, or
category-equivalence search.
"""

import copy
import hashlib
import json
import os
import re
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import identity_domain_registry as IDR
import identity_domain_registry_current_candidate as IDENTITIES
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT


ROUTE_SCHEMA = "scientific-category-release-route-manifest@v1-candidate"
ASSURANCE_SCHEMA = "scientific-category-release-assurance@v1-candidate"
MEMBERSHIP_SCHEMA = "scientific-category-release-membership@v2-candidate"
PAIR_SCHEMA = (
    "scientific-category-release-pair-disposition@v2-candidate")
SCOPE_SCHEMA = "scientific-category-release-selected-scope@v2-candidate"
PARTITION_SCHEMA = (
    "scientific-category-release-scope-partition@v2-candidate")

MATH_F_BODY_SCHEMA = (
    "scientific-fusion-category-mathematical-identity-body@v1")
MATH_R_BODY_SCHEMA = (
    "scientific-braided-category-mathematical-identity-body@v1")
ROUTE_BODY_SCHEMA = (
    "scientific-category-release-route-manifest-body@v1")
ASSURANCE_BODY_SCHEMA = "scientific-category-release-assurance-body@v1"
MEMBERSHIP_BODY_SCHEMA = "scientific-category-release-membership-body@v2"
PAIR_BODY_SCHEMA = (
    "scientific-category-release-pair-disposition-body@v2")
SCOPE_BODY_SCHEMA = (
    "scientific-category-release-selected-scope-body@v2")
PARTITION_BODY_SCHEMA = (
    "scientific-category-release-scope-partition-body@v2")

ROLE_REQUIREMENT_SCHEMA = (
    "scientific-category-release-role-requirement@v1")
ROLE_BINDING_SCHEMA = "scientific-category-release-role-binding@v1"
PAIR_SUBJECT_SCHEMA = "scientific-category-release-pair-subject@v2"
PARTITION_CLASS_SCHEMA = "scientific-category-release-partition-class@v2"
PARTITION_PROOF_SCHEMA = "scientific-category-release-partition-proof@v2"

SCALAR_ROUTE = "scalar_category"
A1_ROUTE = "a1_symmetry"
SUPPORTED_ROUTES = frozenset({SCALAR_ROUTE, A1_ROUTE})

_CATEGORICAL_PROFILES = {
    "F": "fusion-category@v1",
    "R": "braided-fusion-category@v1",
}
# Complete saturated scalar gauge invariants together with the complete
# based-ring automorphism action provide the multiplicity-free F and joint-F/R
# identity profiles used below.  The repository-specific joint sufficiency and
# strict-unit argument are recorded in ADR 0034 and audited by ADR 0042.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
_MATHEMATICAL_RULESETS = {
    "F": "equivalence@v1",
    "R": "equivalence@v1-joint-fr-gauge@2",
}

_FALSE_AUTHORITY_FIELDS = (
    "released_authority",
    "released_category_identity_authority",
    "released_membership_authority",
    "released_pair_disposition_authority",
    "selected_scope_uniqueness_authority",
    "current_scope_authority",
    "domain_coverage_authority",
    "census_authority",
    "novelty_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
)

_PROFILE_DESCRIPTORS = {
    "math_f": {
        "object_kind": "scientific_fusion_category_mathematical_identity",
        "identity_profile": (
            "complete-scalar-fusion-category-mathematical-identity@v1"),
        "equivalence_ruleset": "equivalence@v1",
    },
    "math_r": {
        "object_kind": "scientific_braided_category_mathematical_identity",
        "identity_profile": (
            "complete-scalar-braided-category-mathematical-identity@v1"),
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
    },
    ROUTE_SCHEMA: {
        "object_kind": "scientific_category_release_route_manifest",
        "identity_profile": (
            "scientific-category-release-route-manifest-body@v1"),
        "equivalence_ruleset": (
            "exact-closure-role-cardinality-body-equality@v1"),
        "address_field": "route_manifest_id",
        "body_schema": ROUTE_BODY_SCHEMA,
    },
    ASSURANCE_SCHEMA: {
        "object_kind": "scientific_category_release_assurance",
        "identity_profile": (
            "scientific-category-release-assurance-body@v1"),
        "equivalence_ruleset": "exact-release-assurance-body-equality@v1",
        "address_field": "assurance_id",
        "body_schema": ASSURANCE_BODY_SCHEMA,
    },
    MEMBERSHIP_SCHEMA: {
        "object_kind": "scientific_category_release_membership",
        "identity_profile": (
            "scientific-category-release-membership-body@v2"),
        "equivalence_ruleset": (
            "exact-presentation-category-profile-parent-body-equality@v2"),
        "address_field": "membership_id",
        "body_schema": MEMBERSHIP_BODY_SCHEMA,
    },
    PAIR_SCHEMA: {
        "object_kind": "scientific_category_release_pair_disposition",
        "identity_profile": (
            "scientific-category-release-pair-disposition-body@v2"),
        "equivalence_ruleset": (
            "exact-released-mathematical-identity-pair-body-equality@v2"),
        "address_field": "pair_disposition_id",
        "body_schema": PAIR_BODY_SCHEMA,
    },
    SCOPE_SCHEMA: {
        "object_kind": "scientific_category_release_selected_scope",
        "identity_profile": (
            "scientific-category-release-selected-scope-body@v2"),
        "equivalence_ruleset": (
            "exact-released-membership-selected-scope-body-equality@v2"),
        "address_field": "selected_scope_id",
        "body_schema": SCOPE_BODY_SCHEMA,
    },
    PARTITION_SCHEMA: {
        "object_kind": "scientific_category_release_scope_partition",
        "identity_profile": (
            "scientific-category-release-scope-partition-body@v2"),
        "equivalence_ruleset": (
            "exact-released-scope-class-proof-body-equality@v2"),
        "address_field": "partition_id",
        "body_schema": PARTITION_BODY_SCHEMA,
    },
}
_IDENTITY_SELECTOR_FIELDS = (
    "object_kind", "identity_profile", "equivalence_ruleset")

_ROLE_SCHEMAS_COMMON = {
    "candidate_admission_receipt": (
        "scientific-cr1-candidate-admission-receipt@v1-candidate",),
    "candidate_closure_manifest": (CLOSURE.MANIFEST_SCHEMA,),
    "candidate_membership_receipt": (
        "scientific-cr1-category-membership-receipt@v1-candidate",),
    "component_registry_root": ("json-document-source@v1",),
    "identity_registry_root": ("json-document-source@v1",),
    "independent_c6_assurance": (
        "scientific-cr1-c6-assurance-composite@v1-candidate",),
    "independent_c7_replay": (
        "scientific-cr1-independent-c7-replay@v1-candidate",),
    "logical_f_presentation": (F_ARTIFACT.LOGICAL_SCHEMA,),
    "logical_n_presentation": (N_ARTIFACT.LOGICAL_SCHEMA,),
    "native_equivalence_context": (
        "atlas-native-compact-equivalence-context@v1-candidate",),
    "native_n_support": ("atlas-native-compact-n-support@v1-candidate",),
    "portable_environment_attestation": ("exact-runtime-attestation@v3",),
    "primary_local_validity": (
        "scientific-cr1-resolved-claim-validation@v1-candidate",),
    "production_spec_v3": (DBS.SPEC_V3,),
    "runtime_contract_root": ("json-document-source@v1",),
}

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "scientific_category_v2_release_candidate.schema.json")

_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/:-]*$")
_SPEC_PREFIX = "category-production-spec-v3-sha256-"
_SUBJECT_PREFIX = "category-release-subject-sha256-"


class CategoryV2ReleaseCandidateRejected(ValueError):
    """The scalar/A1 proposed release boundary failed closed."""


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _same_identity(left, right, label):
    try:
        if left["id"] != right["id"]:
            return False
        RECORD_ENGINE.same_identity(left, right, label, streaming=True)
    except CI.IdentityCollisionError:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            label + " is not a collision-safe exact identity") from exc
    return True


def _require_same_identity(left, right, label):
    if not _same_identity(left, right, label):
        raise CategoryV2ReleaseCandidateRejected(label + " identities differ")
    return left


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
        raise CategoryV2ReleaseCandidateRejected(
            "scalar/A1 release-candidate structural contract failed") from exc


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


def _profile(name):
    descriptor = _PROFILE_DESCRIPTORS[name]
    return _profile_entries()[_profile_key(descriptor)]


def _mint(name, body):
    entry = _profile(name)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], _copy_exact(body))


def _validate_registered_identity(name, identity, body_schema):
    entry = _profile(name)
    try:
        RECORD_ENGINE.validate_identity_streaming(
            identity, expected_domain=entry["domain"],
            expected_namespace=entry["namespace"])
    except (TypeError, ValueError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate identity differs from its registered profile") \
            from exc
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"] or
            identity["payload"].get("schema") != body_schema):
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate identity profile or body schema changed")
    return identity


def _document(schema, identity):
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    return {"schema": schema, field: identity["id"],
            "canonical_identity": identity}


def _document_identity(document, expected_schema):
    _schema_validate(document)
    descriptor = _PROFILE_DESCRIPTORS[expected_schema]
    field = descriptor["address_field"]
    if (
            document.get("schema") != expected_schema or
            set(document) != {"schema", field, "canonical_identity"}):
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate record has the wrong typed envelope")
    identity = _validate_registered_identity(
        expected_schema, document["canonical_identity"],
        descriptor["body_schema"])
    if document[field] != identity["id"]:
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate record address differs from its identity")
    return identity


def _loads(raw, validator):
    if not isinstance(raw, bytes):
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate record is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate record bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2ReleaseCandidateRejected(
            "release-candidate record bytes are not canonical")
    return validator(document)


def _validate_reference(reference, label, expected_schemas=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            label + " is not an exact artifact reference") from exc
    if (
            expected_schemas is not None and
            reference["artifact_schema"] not in set(expected_schemas)):
        raise CategoryV2ReleaseCandidateRejected(
            label + " has the wrong artifact schema")
    return reference


def _document_reference(document, schema, validator):
    validator(document)
    raw = CI.canonical_bytes(document)
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    return CONTRACT.artifact_reference(document[field], schema, raw)


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        raise CategoryV2ReleaseCandidateRejected(
            "release candidate crossed a downstream authority boundary")


def _sp2_from_payload(payload, level):
    if not isinstance(payload, dict):
        raise CategoryV2ReleaseCandidateRejected(
            "mathematical identity lacks a complete SP2 payload")
    try:
        based_ring = payload["based_ring_identity"]
        K2.validate_based_ring_identity(based_ring)
        ring = based_ring["payload"]
        kwargs = {
            "canonical_f_orbit_signature":
                payload["canonical_f_orbit_signature"]}
        if level == "R":
            kwargs["canonical_joint_fr_orbit_signature"] = (
                payload["canonical_joint_fr_orbit_signature"])
        replayed = K2.mint_spine_identity(
            level, ring["labels"], ring["unit"], ring["N"], **kwargs)
        K2.validate_spine_identity(replayed, expected_level=level)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            "mathematical identity SP2 payload does not replay") from exc
    if replayed["payload"] != payload:
        raise CategoryV2ReleaseCandidateRejected(
            "mathematical identity SP2 payload is not canonical")
    return replayed


def _based_ring_from_complete_n(n_logical):
    N_ARTIFACT.validate_logical_presentation_identity(n_logical)
    payload = n_logical["payload"]
    labels = payload["basis_labels"]
    rank = len(labels)
    coefficients = payload["coefficients"]
    if len(coefficients) != rank ** 3:
        raise CategoryV2ReleaseCandidateRejected(
            "logical N presentation is not coordinate-complete")
    if any(value not in {0, 1} for value in coefficients):
        raise CategoryV2ReleaseCandidateRejected(
            "complete N tensor is not multiplicity-free")
    rows = []
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = coefficients[(a * rank + b) * rank + c]
                if value:
                    rows.append([labels[a], labels[b], labels[c], value])
    identity = K2.mint_based_ring_identity(
        labels, payload["unit_label"], rows)
    K2.validate_based_ring_identity(identity)
    return identity


def _parse_canonical_spec_v3(raw):
    if not isinstance(raw, bytes):
        raise CategoryV2ReleaseCandidateRejected(
            "production spec@v3 is not exact bytes")
    try:
        text = raw.decode("utf-8")
        document = DBS.loads_spec_document(text)
    except (UnicodeDecodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            "production spec@v3 failed duplicate-rejecting validation") from exc
    if document.get("schema") != DBS.SPEC_V3:
        raise CategoryV2ReleaseCandidateRejected(
            "production identity requires spec@v3")
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2ReleaseCandidateRejected(
            "production spec@v3 bytes are not canonical")
    if (
            document["multiplicity_free"] is not True or
            any(row[3] not in {0, 1} for row in document["N"])):
        raise CategoryV2ReleaseCandidateRejected(
            "production spec@v3 is outside the multiplicity-free profile")
    return document


def production_spec_reference(raw):
    _parse_canonical_spec_v3(raw)
    return CONTRACT.artifact_reference(
        _SPEC_PREFIX + _sha256(raw), DBS.SPEC_V3, raw)


def canonical_spec_v3_from_logical(logical_presentation, *, level):
    """Return duplicate-free canonical transport bytes for one F/R logical row."""
    if level not in {"F", "R"}:
        raise CategoryV2ReleaseCandidateRejected(
            "production spec transport requires F or R")
    n_logical, f_logical, r_logical = _logical_parents(
        logical_presentation, level)
    n_payload = n_logical["payload"]
    labels = n_payload["basis_labels"]
    rank = len(labels)
    n_rows = []
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = n_payload["coefficients"][(a * rank + b) * rank + c]
                if value:
                    n_rows.append([labels[a], labels[b], labels[c], value])
    unit = n_payload["unit_label"]
    f_table = {}
    for entry in f_logical["payload"]["coordinates"]:
        if unit in (entry["a"], entry["b"], entry["c"]):
            continue
        key = "|".join([
            entry[field] for field in ("a", "b", "c", "d", "e", "f")
        ] + [str(entry[field]) for field in (
            "alpha", "beta", "gamma", "delta")])
        f_table[key] = _copy_exact(entry["value"])
    r_table = {}
    if r_logical is not None:
        for entry in r_logical["payload"]["coordinates"]:
            if entry["a"] == unit or entry["b"] == unit:
                continue
            key = "|".join([
                entry["a"], entry["b"], entry["c"],
                str(entry["source_row"]), str(entry["target_column"]),
            ])
            r_table[key] = _copy_exact(entry["value"])
    document = {
        "schema": DBS.SPEC_V3,
        "indexing": "multiplicity@v2",
        "ring": "complete-logical-presentation",
        "cat": "scalar-a1-release-remint",
        "labels": list(labels),
        "unit": unit,
        "N": n_rows,
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in n_rows),
    }
    raw = CI.canonical_bytes(DBS.validate_spec_v3(document))
    _parse_canonical_spec_v3(raw)
    return raw


def _logical_parents(logical_presentation, level):
    if level == "F":
        F_ARTIFACT.validate_logical_presentation_identity(logical_presentation)
        f_logical = logical_presentation
        r_logical = None
    elif level == "R":
        R_ARTIFACT.validate_logical_presentation_identity(logical_presentation)
        r_logical = logical_presentation
        f_logical = logical_presentation["payload"]["f_logical_presentation"]
        F_ARTIFACT.validate_logical_presentation_identity(f_logical)
    else:
        raise CategoryV2ReleaseCandidateRejected(
            "logical presentation requires F or R")
    n_logical = f_logical["payload"]["n_logical_presentation"]
    N_ARTIFACT.validate_logical_presentation_identity(n_logical)
    return n_logical, f_logical, r_logical


def _validate_spec_logical_roundtrip(spec, logical_presentation, level):
    n_logical, f_logical, _r_logical = _logical_parents(
        logical_presentation, level)
    f_blob = F_ARTIFACT.blob_document_from_spec_v3(spec, n_logical)
    decoded_f = F_ARTIFACT.decode_f_blob(
        CI.canonical_bytes(f_blob))["logical_presentation"]
    _require_same_identity(
        decoded_f, f_logical, "spec@v3-to-F logical roundtrip")
    if level == "R":
        r_blob = R_ARTIFACT.blob_document_from_spec_v3(spec, f_logical)
        decoded_r = R_ARTIFACT.decode_r_blob(
            CI.canonical_bytes(r_blob))["logical_presentation"]
        _require_same_identity(
            decoded_r, logical_presentation,
            "spec@v3-to-R logical roundtrip")
    return n_logical, f_logical


def _math_body(level, sp2_payload, fusion_parent=None):
    body = {
        "schema": MATH_F_BODY_SCHEMA if level == "F" else MATH_R_BODY_SCHEMA,
        "category_level": level,
        "categorical_profile": _CATEGORICAL_PROFILES[level],
        "mathematical_ruleset": _MATHEMATICAL_RULESETS[level],
        "complete_scalar_sp2_payload": _copy_exact(sp2_payload),
    }
    if level == "R":
        body["fusion_parent_category_identity"] = _copy_exact(fusion_parent)
    return body


def _expected_f_math_from_r_payload(r_payload):
    f_payload = {
        "schema": K2.SPINE_KEY_SCHEMA,
        "level": "F",
        "based_ring_identity": _copy_exact(r_payload["based_ring_identity"]),
        "canonical_f_orbit_signature": _copy_exact(
            r_payload["canonical_f_orbit_signature"]),
    }
    _sp2_from_payload(f_payload, "F")
    return _mint("math_f", _math_body("F", f_payload))


def validate_mathematical_identity(identity, *, expected_level=None):
    if not isinstance(identity, dict) or not isinstance(
            identity.get("payload"), dict):
        raise CategoryV2ReleaseCandidateRejected(
            "mathematical category identity has the wrong envelope")
    level = identity["payload"].get("category_level")
    if level not in {"F", "R"} or (
            expected_level is not None and level != expected_level):
        raise CategoryV2ReleaseCandidateRejected(
            "mathematical category identity has the wrong level")
    body = identity["payload"]
    required = {
        "schema", "category_level", "categorical_profile",
        "mathematical_ruleset", "complete_scalar_sp2_payload",
    }
    if level == "R":
        required.add("fusion_parent_category_identity")
    if (
            set(body) != required or
            body["schema"] != (
                MATH_F_BODY_SCHEMA if level == "F" else MATH_R_BODY_SCHEMA) or
            body["categorical_profile"] != _CATEGORICAL_PROFILES[level] or
            body["mathematical_ruleset"] != _MATHEMATICAL_RULESETS[level]):
        raise CategoryV2ReleaseCandidateRejected(
            "mathematical category identity body changed")
    _validate_registered_identity(
        "math_" + level.lower(), identity, body["schema"])
    sp2 = _sp2_from_payload(body["complete_scalar_sp2_payload"], level)
    if level == "R":
        parent = body["fusion_parent_category_identity"]
        validate_mathematical_identity(parent, expected_level="F")
        expected_parent = _expected_f_math_from_r_payload(sp2["payload"])
        _require_same_identity(
            parent, expected_parent,
            "joint F/R mathematical identity parent projection")
    expected = _mint(
        "math_" + level.lower(),
        _math_body(
            level, sp2["payload"],
            body.get("fusion_parent_category_identity")))
    _require_same_identity(
        identity, expected, "mathematical category identity replay")
    return identity


def remint_mathematical_identity(
        source_sp2_identity, logical_presentation, spec_v3_raw, *,
        fusion_parent=None):
    """Remint a proposed route-independent identity from complete exact data."""
    try:
        K2.validate_spine_identity(source_sp2_identity)
    except (TypeError, ValueError) as exc:
        raise CategoryV2ReleaseCandidateRejected(
            "source SP2 category identity is invalid") from exc
    level = source_sp2_identity["payload"]["level"]
    if level not in {"F", "R"}:
        raise CategoryV2ReleaseCandidateRejected(
            "release basis supports only complete F and joint F/R identities")
    spec = _parse_canonical_spec_v3(spec_v3_raw)
    n_logical, _f_logical = _validate_spec_logical_roundtrip(
        spec, logical_presentation, level)
    based_ring = _based_ring_from_complete_n(n_logical)
    _require_same_identity(
        source_sp2_identity["payload"]["based_ring_identity"], based_ring,
        "complete logical N versus source SP2 based ring")
    if level == "F":
        if fusion_parent is not None:
            raise CategoryV2ReleaseCandidateRejected(
                "F mathematical identity received an F parent")
        body = _math_body("F", source_sp2_identity["payload"])
    else:
        if fusion_parent is None:
            raise CategoryV2ReleaseCandidateRejected(
                "joint F/R mathematical identity lacks its F parent")
        validate_mathematical_identity(fusion_parent, expected_level="F")
        expected_parent = _expected_f_math_from_r_payload(
            source_sp2_identity["payload"])
        _require_same_identity(
            fusion_parent, expected_parent,
            "joint F/R remint exact F parent")
        body = _math_body(
            "R", source_sp2_identity["payload"], fusion_parent)
    identity = _mint("math_" + level.lower(), body)
    return validate_mathematical_identity(identity, expected_level=level)


def _role_schema(level):
    schemas = dict(_ROLE_SCHEMAS_COMMON)
    if level == "R":
        schemas["logical_r_presentation"] = (R_ARTIFACT.LOGICAL_SCHEMA,)
    return tuple({
        "schema": ROLE_REQUIREMENT_SCHEMA,
        "role": role,
        "cardinality": 1,
        "artifact_schemas": list(schemas[role]),
    } for role in sorted(schemas))


def _role_schema_index(level):
    return {row["role"]: row for row in _role_schema(level)}


def _validate_role_rows(level, requirements, bindings):
    expected = _role_schema(level)
    if requirements != list(expected):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest role schema changed")
    if not isinstance(bindings, list):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest role bindings are not a list")
    expected_roles = [row["role"] for row in expected]
    actual_roles = [row.get("role") for row in bindings]
    if actual_roles != expected_roles or len(actual_roles) != len(
            set(actual_roles)):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest roles are missing, repeated, or unordered")
    index = _role_schema_index(level)
    for row in bindings:
        if (
                not isinstance(row, dict) or
                set(row) != {"schema", "role", "occurrence", "artifact"} or
                row["schema"] != ROLE_BINDING_SCHEMA or
                row["occurrence"] != row["role"].replace("_", "-")):
            raise CategoryV2ReleaseCandidateRejected(
                "route manifest role binding changed shape")
        _validate_reference(
            row["artifact"], "route role " + row["role"],
            index[row["role"]]["artifact_schemas"])


def _reference_index(references, label):
    if references != sorted(references, key=lambda row: row["artifact_id"]):
        raise CategoryV2ReleaseCandidateRejected(
            label + " is not ordered by artifact identity")
    values = {}
    for reference in references:
        _validate_reference(reference, label + " artifact")
        artifact_id = reference["artifact_id"]
        if artifact_id in values:
            raise CategoryV2ReleaseCandidateRejected(
                label + " repeats an artifact identity")
        values[artifact_id] = reference
    return values


def validate_route_manifest(document):
    identity = _document_identity(document, ROUTE_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "route", "category_level",
        "source_closure_manifest", "source_profile_registry", "source_roots",
        "source_artifact_index", "additional_artifact_index",
        "role_requirements", "role_bindings", "role_count",
        "source_artifact_count", "additional_artifact_count",
        "source_artifact_accounting_sha256",
        "additional_artifact_accounting_sha256",
        "role_requirement_accounting_sha256",
        "role_binding_accounting_sha256",
        "candidate_closure_exactly_bound", "route_role_inventory_complete",
        "claim_scope_limited_to_one_membership",
        "released_roots_established", "fresh_release_assurance_established",
        *_FALSE_AUTHORITY_FIELDS,
    }
    level = body.get("category_level")
    if (
            set(body) != required or
            body["schema"] != ROUTE_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] != (
                "exact_scalar_a1_route_role_accounting_no_release") or
            body["route"] not in SUPPORTED_ROUTES or
            level not in {"F", "R"} or
            body["candidate_closure_exactly_bound"] is not True or
            body["route_role_inventory_complete"] is not True or
            body["claim_scope_limited_to_one_membership"] is not True or
            body["released_roots_established"] is not False or
            body["fresh_release_assurance_established"] is not False):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest crossed its candidate scope")
    _validate_no_authority(body)
    _validate_reference(
        body["source_closure_manifest"], "source closure manifest",
        (CLOSURE.MANIFEST_SCHEMA,))
    _validate_reference(
        body["source_profile_registry"], "source profile registry",
        (CLOSURE.PROFILE_REGISTRY_SCHEMA,))
    source = body["source_artifact_index"]
    additional = body["additional_artifact_index"]
    source_index = _reference_index(source, "source artifact index")
    additional_index = _reference_index(
        additional, "additional artifact index")
    overlap = set(source_index) & set(additional_index)
    if overlap:
        raise CategoryV2ReleaseCandidateRejected(
            "source and additional artifact indices overlap")
    if (
            body["source_profile_registry"]["artifact_id"] not in source_index or
            any(root not in source_index for root in body["source_roots"])):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest source closure accounting is incomplete")
    _validate_role_rows(
        level, body["role_requirements"], body["role_bindings"])
    combined = {**source_index, **additional_index}
    for row in body["role_bindings"]:
        reference = row["artifact"]
        if combined.get(reference["artifact_id"]) != reference:
            raise CategoryV2ReleaseCandidateRejected(
                "route role is outside the exact artifact inventory")
    if (
            body["role_count"] != len(body["role_bindings"]) or
            body["source_artifact_count"] != len(source) or
            body["additional_artifact_count"] != len(additional) or
            body["source_artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(source)) or
            body["additional_artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(additional)) or
            body["role_requirement_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(body["role_requirements"])) or
            body["role_binding_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(body["role_bindings"]))):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest accounting changed")
    return document


def route_manifest_reference(document):
    return _document_reference(
        document, ROUTE_SCHEMA, validate_route_manifest)


def loads_route_manifest(raw):
    return _loads(raw, validate_route_manifest)


def _assignment_index(assignments):
    result = {}
    for assignment in assignments:
        if (
                not isinstance(assignment, (tuple, list)) or
                len(assignment) != 2):
            raise CategoryV2ReleaseCandidateRejected(
                "route additional assignment has the wrong shape")
        reference, raw = assignment
        _validate_reference(reference, "route additional assignment")
        if not isinstance(raw, bytes) or (
                reference["byte_count"] != len(raw) or
                reference["sha256"] != _sha256(raw)):
            raise CategoryV2ReleaseCandidateRejected(
                "route additional assignment differs from its exact reference")
        artifact_id = reference["artifact_id"]
        prior = result.get(artifact_id)
        if prior is not None and prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "route additional artifact address has unequal exact bytes")
        result[artifact_id] = (_copy_exact(reference), raw)
    return result


def validate_route_manifest_against_sources(
        document, resolved, additional_assignments):
    validate_route_manifest(document)
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest requires a resolved source closure")
    body = document["canonical_identity"]["payload"]
    source_body = resolved.manifest["body"]
    source_manifest_ref = CLOSURE.manifest_reference(resolved.manifest)
    if (
            body["source_closure_manifest"] != source_manifest_ref or
            body["source_profile_registry"] != source_body["profile_registry"] or
            body["source_roots"] != list(resolved.root_ids) or
            body["source_artifact_index"] != source_body["artifact_index"]):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest differs from the resolved source closure")
    additions = _assignment_index(additional_assignments)
    expected_additional = [
        additions[key][0] for key in sorted(additions)]
    if body["additional_artifact_index"] != expected_additional:
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest differs from additional exact assignments")
    for reference in body["source_artifact_index"]:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryV2ReleaseCandidateRejected(
                "route manifest changed a source artifact")
    return document


def build_route_manifest(
        resolved, *, route, category_level, role_artifacts,
        additional_assignments):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest requires a resolved source closure")
    if route not in SUPPORTED_ROUTES or category_level not in {"F", "R"}:
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest has an unsupported route or level")
    requirements = list(_role_schema(category_level))
    expected_roles = [row["role"] for row in requirements]
    if set(role_artifacts) != set(expected_roles):
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest caller did not supply the exact role set")
    additions = _assignment_index(additional_assignments)
    source_body = resolved.manifest["body"]
    source_index = source_body["artifact_index"]
    additional_index = [additions[key][0] for key in sorted(additions)]
    inventory = {
        reference["artifact_id"]: reference
        for reference in source_index + additional_index}
    bindings = []
    schema_index = _role_schema_index(category_level)
    for role in expected_roles:
        reference = _copy_exact(role_artifacts[role])
        _validate_reference(
            reference, "route role " + role,
            schema_index[role]["artifact_schemas"])
        if inventory.get(reference["artifact_id"]) != reference:
            raise CategoryV2ReleaseCandidateRejected(
                "route role " + role + " is outside the exact inventory")
        bindings.append({
            "schema": ROLE_BINDING_SCHEMA,
            "role": role,
            "occurrence": role.replace("_", "-"),
            "artifact": reference,
        })
    if role_artifacts["candidate_closure_manifest"] != (
            CLOSURE.manifest_reference(resolved.manifest)):
        raise CategoryV2ReleaseCandidateRejected(
            "candidate closure role names another closure manifest")
    body = {
        "schema": ROUTE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_scalar_a1_route_role_accounting_no_release",
        "route": route,
        "category_level": category_level,
        "source_closure_manifest": CLOSURE.manifest_reference(
            resolved.manifest),
        "source_profile_registry": _copy_exact(
            source_body["profile_registry"]),
        "source_roots": list(resolved.root_ids),
        "source_artifact_index": _copy_exact(source_index),
        "additional_artifact_index": _copy_exact(additional_index),
        "role_requirements": requirements,
        "role_bindings": bindings,
        "role_count": len(bindings),
        "source_artifact_count": len(source_index),
        "additional_artifact_count": len(additional_index),
        "source_artifact_accounting_sha256": _sha256(
            CI.canonical_bytes(source_index)),
        "additional_artifact_accounting_sha256": _sha256(
            CI.canonical_bytes(additional_index)),
        "role_requirement_accounting_sha256": _sha256(
            CI.canonical_bytes(requirements)),
        "role_binding_accounting_sha256": _sha256(
            CI.canonical_bytes(bindings)),
        "candidate_closure_exactly_bound": True,
        "route_role_inventory_complete": True,
        "claim_scope_limited_to_one_membership": True,
        "released_roots_established": False,
        "fresh_release_assurance_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(ROUTE_SCHEMA, _mint(ROUTE_SCHEMA, body))
    return validate_route_manifest_against_sources(
        document, resolved, additional_assignments)


def _role_artifact(route_manifest, role):
    validate_route_manifest(route_manifest)
    rows = route_manifest["canonical_identity"]["payload"]["role_bindings"]
    matches = [row["artifact"] for row in rows if row["role"] == role]
    if len(matches) != 1:
        raise CategoryV2ReleaseCandidateRejected(
            "route manifest role does not resolve exactly once")
    return matches[0]


def validate_assurance(document):
    identity = _document_identity(document, ASSURANCE_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "category_level",
        "categorical_profile", "mathematical_ruleset", "route_manifest",
        "presentation", "production_spec_v3", "mathematical_category_identity",
        "membership_claim", "candidate_membership_receipt",
        "independent_c7_replay",
        "fusion_parent_assurance", "complete_spec_logical_roundtrip",
        "complete_n_multiplicity_free_eligibility",
        "complete_candidate_validity_chain_bound",
        "complete_candidate_identity_chain_bound",
        "route_role_inventory_complete", "candidate_release_basis_joined",
        "released_roots_established", "fresh_process_execution_completed",
        "fresh_release_assurance_established", *_FALSE_AUTHORITY_FIELDS,
    }
    level = body.get("category_level")
    if (
            set(body) != required or
            body["schema"] != ASSURANCE_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] != (
                "complete_candidate_release_basis_join_no_release") or
            level not in {"F", "R"} or
            body["categorical_profile"] != _CATEGORICAL_PROFILES[level] or
            body["mathematical_ruleset"] != _MATHEMATICAL_RULESETS[level] or
            any(body[field] is not True for field in (
                "complete_spec_logical_roundtrip",
                "complete_n_multiplicity_free_eligibility",
                "complete_candidate_validity_chain_bound",
                "complete_candidate_identity_chain_bound",
                "route_role_inventory_complete",
                "candidate_release_basis_joined")) or
            any(body[field] is not False for field in (
                "released_roots_established",
                "fresh_process_execution_completed",
                "fresh_release_assurance_established"))):
        raise CategoryV2ReleaseCandidateRejected(
            "release assurance crossed its candidate boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["route_manifest"], "assurance route manifest", (ROUTE_SCHEMA,))
    _validate_reference(
        body["presentation"], "assurance logical presentation",
        (F_ARTIFACT.LOGICAL_SCHEMA,) if level == "F" else
        (R_ARTIFACT.LOGICAL_SCHEMA,))
    _validate_reference(
        body["production_spec_v3"], "assurance production spec",
        (DBS.SPEC_V3,))
    _validate_reference(
        body["membership_claim"], "assurance membership claim",
        (MEMBERSHIP_SCHEMA,))
    _validate_reference(
        body["candidate_membership_receipt"],
        "assurance candidate membership receipt",
        ("scientific-cr1-category-membership-receipt@v1-candidate",))
    _validate_reference(
        body["independent_c7_replay"], "assurance independent C7 replay",
        ("scientific-cr1-independent-c7-replay@v1-candidate",))
    validate_mathematical_identity(
        body["mathematical_category_identity"], expected_level=level)
    parent = body["fusion_parent_assurance"]
    if level == "F":
        if parent is not None:
            raise CategoryV2ReleaseCandidateRejected(
                "F release assurance acquired an F parent")
    else:
        _validate_reference(
            parent, "R release assurance F parent", (ASSURANCE_SCHEMA,))
    return document


def validate_assurance_with_dependencies(
        document, route_manifest, membership, *, fusion_parent=None):
    validate_assurance(document)
    validate_route_manifest(route_manifest)
    validate_membership(membership)
    body = document["canonical_identity"]["payload"]
    route_body = route_manifest["canonical_identity"]["payload"]
    membership_body = membership["canonical_identity"]["payload"]
    if (
            body["route_manifest"] != route_manifest_reference(route_manifest) or
            body["category_level"] != route_body["category_level"] or
            body["membership_claim"] != membership_reference(membership) or
            body["category_level"] != membership_body["category_level"] or
            body["categorical_profile"] !=
                membership_body["categorical_profile"] or
            body["mathematical_ruleset"] !=
                membership_body["mathematical_ruleset"] or
            body["presentation"] != membership_body["presentation"] or
            not _same_identity(
                body["mathematical_category_identity"],
                membership_body["mathematical_category_identity"],
                "assurance versus membership mathematical identity") or
            body["presentation"] != _role_artifact(
                route_manifest,
                "logical_f_presentation" if body["category_level"] == "F"
                else "logical_r_presentation") or
            body["production_spec_v3"] != _role_artifact(
                route_manifest, "production_spec_v3") or
            body["candidate_membership_receipt"] != _role_artifact(
                route_manifest, "candidate_membership_receipt") or
            body["independent_c7_replay"] != _role_artifact(
                route_manifest, "independent_c7_replay")):
        raise CategoryV2ReleaseCandidateRejected(
            "release assurance changed a route-manifest role")
    if body["category_level"] == "F":
        if fusion_parent is not None:
            raise CategoryV2ReleaseCandidateRejected(
                "F release assurance validation received an F parent")
    else:
        if fusion_parent is None:
            raise CategoryV2ReleaseCandidateRejected(
                "R release assurance validation lacks its F parent")
        validate_assurance(fusion_parent)
        parent_body = fusion_parent["canonical_identity"]["payload"]
        if (
                parent_body["category_level"] != "F" or
                body["fusion_parent_assurance"] !=
                    assurance_reference(fusion_parent) or
                membership_body["fusion_parent_membership"] !=
                    parent_body["membership_claim"]):
            raise CategoryV2ReleaseCandidateRejected(
                "R release assurance changed its exact F parent")
        _require_same_identity(
            body["mathematical_category_identity"]["payload"]
                ["fusion_parent_category_identity"],
            parent_body["mathematical_category_identity"],
            "R release assurance mathematical F parent")
    return document


def assurance_reference(document):
    return _document_reference(document, ASSURANCE_SCHEMA, validate_assurance)


def loads_assurance(raw):
    return _loads(raw, validate_assurance)


def build_assurance_candidate(
        route_manifest, mathematical_identity, membership, *, resolved,
        additional_assignments, logical_presentation, spec_v3_raw,
        source_sp2_identity, fusion_parent=None):
    validate_route_manifest_against_sources(
        route_manifest, resolved, additional_assignments)
    route_body = route_manifest["canonical_identity"]["payload"]
    level = route_body["category_level"]
    validate_mathematical_identity(
        mathematical_identity, expected_level=level)
    validate_membership(membership)
    membership_body = membership["canonical_identity"]["payload"]
    expected_identity = remint_mathematical_identity(
        source_sp2_identity, logical_presentation, spec_v3_raw,
        fusion_parent=(
            None if level == "F" else
            mathematical_identity["payload"]
                ["fusion_parent_category_identity"]))
    _require_same_identity(
        mathematical_identity, expected_identity,
        "assurance production spec@v3 mathematical remint")
    logical_raw = CI.canonical_bytes(logical_presentation)
    logical_reference = CONTRACT.artifact_reference(
        logical_presentation["id"],
        F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
        R_ARTIFACT.LOGICAL_SCHEMA,
        logical_raw)
    if (
            membership_body["category_level"] != level or
            membership_body["presentation"] != logical_reference or
            not _same_identity(
                membership_body["mathematical_category_identity"],
                mathematical_identity,
                "assurance input membership mathematical identity") or
            _role_artifact(
                route_manifest,
                "logical_f_presentation" if level == "F" else
                "logical_r_presentation") != logical_reference or
            _role_artifact(route_manifest, "production_spec_v3") !=
                production_spec_reference(spec_v3_raw)):
        raise CategoryV2ReleaseCandidateRejected(
            "assurance exact logical/spec role differs from remint input")
    parent_reference = None
    if fusion_parent is not None:
        validate_assurance(fusion_parent)
        parent_reference = assurance_reference(fusion_parent)
    body = {
        "schema": ASSURANCE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "complete_candidate_release_basis_join_no_release",
        "category_level": level,
        "categorical_profile": _CATEGORICAL_PROFILES[level],
        "mathematical_ruleset": _MATHEMATICAL_RULESETS[level],
        "route_manifest": route_manifest_reference(route_manifest),
        "presentation": _role_artifact(
            route_manifest,
            "logical_f_presentation" if level == "F" else
            "logical_r_presentation"),
        "production_spec_v3": _role_artifact(
            route_manifest, "production_spec_v3"),
        "mathematical_category_identity": _copy_exact(
            mathematical_identity),
        "membership_claim": membership_reference(membership),
        "candidate_membership_receipt": _role_artifact(
            route_manifest, "candidate_membership_receipt"),
        "independent_c7_replay": _role_artifact(
            route_manifest, "independent_c7_replay"),
        "fusion_parent_assurance": parent_reference,
        "complete_spec_logical_roundtrip": True,
        "complete_n_multiplicity_free_eligibility": True,
        "complete_candidate_validity_chain_bound": True,
        "complete_candidate_identity_chain_bound": True,
        "route_role_inventory_complete": True,
        "candidate_release_basis_joined": True,
        "released_roots_established": False,
        "fresh_process_execution_completed": False,
        "fresh_release_assurance_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(
        ASSURANCE_SCHEMA, _mint(ASSURANCE_SCHEMA, body))
    return validate_assurance_with_dependencies(
        document, route_manifest, membership, fusion_parent=fusion_parent)


def validate_membership(document):
    identity = _document_identity(document, MEMBERSHIP_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "category_level",
        "categorical_profile", "mathematical_ruleset", "presentation",
        "mathematical_category_identity", "fusion_parent_membership",
    }
    level = body.get("category_level")
    if (
            set(body) != required or
            body["schema"] != MEMBERSHIP_BODY_SCHEMA or
            level not in {"F", "R"} or
            body["categorical_profile"] != _CATEGORICAL_PROFILES[level] or
            body["mathematical_ruleset"] != _MATHEMATICAL_RULESETS[level]):
        raise CategoryV2ReleaseCandidateRejected(
            "release membership proposition changed")
    _validate_reference(
        body["presentation"], "release membership presentation",
        (F_ARTIFACT.LOGICAL_SCHEMA,) if level == "F" else
        (R_ARTIFACT.LOGICAL_SCHEMA,))
    validate_mathematical_identity(
        body["mathematical_category_identity"], expected_level=level)
    parent = body["fusion_parent_membership"]
    if level == "F":
        if parent is not None:
            raise CategoryV2ReleaseCandidateRejected(
                "F release membership acquired an F parent")
    else:
        _validate_reference(
            parent, "R release membership F parent", (MEMBERSHIP_SCHEMA,))
    return document


def validate_membership_with_dependencies(
        document, *, fusion_parent=None):
    validate_membership(document)
    body = document["canonical_identity"]["payload"]
    if body["category_level"] == "F":
        if fusion_parent is not None:
            raise CategoryV2ReleaseCandidateRejected(
                "F release membership validation received an F parent")
    else:
        if fusion_parent is None:
            raise CategoryV2ReleaseCandidateRejected(
                "R release membership validation lacks its F parent")
        validate_membership(fusion_parent)
        parent_body = fusion_parent["canonical_identity"]["payload"]
        if (
                body["fusion_parent_membership"] !=
                    membership_reference(fusion_parent) or
                not _same_identity(
                    body["mathematical_category_identity"]["payload"]
                        ["fusion_parent_category_identity"],
                    parent_body["mathematical_category_identity"],
                    "R membership mathematical F parent")):
            raise CategoryV2ReleaseCandidateRejected(
                "R release membership changed its exact F parent")
    return document


def membership_reference(document):
    return _document_reference(
        document, MEMBERSHIP_SCHEMA, validate_membership)


def loads_membership(raw):
    return _loads(raw, validate_membership)


def build_membership_candidate(
        mathematical_identity, presentation, *, fusion_parent=None):
    validate_mathematical_identity(mathematical_identity)
    level = mathematical_identity["payload"]["category_level"]
    _validate_reference(
        presentation, "release membership presentation",
        (F_ARTIFACT.LOGICAL_SCHEMA,) if level == "F" else
        (R_ARTIFACT.LOGICAL_SCHEMA,))
    parent_reference = None
    if fusion_parent is not None:
        validate_membership(fusion_parent)
        parent_reference = membership_reference(fusion_parent)
    body = {
        "schema": MEMBERSHIP_BODY_SCHEMA,
        "category_level": level,
        "categorical_profile": _CATEGORICAL_PROFILES[level],
        "mathematical_ruleset": _MATHEMATICAL_RULESETS[level],
        "presentation": _copy_exact(presentation),
        "mathematical_category_identity": _copy_exact(
            mathematical_identity),
        "fusion_parent_membership": parent_reference,
    }
    document = _document(
        MEMBERSHIP_SCHEMA, _mint(MEMBERSHIP_SCHEMA, body))
    return validate_membership_with_dependencies(
        document, fusion_parent=fusion_parent)


def _subject_key(body_without_key):
    return _SUBJECT_PREFIX + _sha256(CI.canonical_bytes([
        "autotqft-category-release-pair-subject@v2", body_without_key]))


def _validate_pair_subject(subject):
    required = {
        "schema", "subject_key", "category_level", "categorical_profile",
        "mathematical_ruleset", "presentation", "membership",
        "mathematical_category_identity",
    }
    level = subject.get("category_level") if isinstance(subject, dict) else None
    if (
            not isinstance(subject, dict) or set(subject) != required or
            subject["schema"] != PAIR_SUBJECT_SCHEMA or
            level not in {"F", "R"} or
            subject["categorical_profile"] != _CATEGORICAL_PROFILES[level] or
            subject["mathematical_ruleset"] != _MATHEMATICAL_RULESETS[level]):
        raise CategoryV2ReleaseCandidateRejected(
            "release pair subject has the wrong shape or profile")
    _validate_reference(
        subject["presentation"], "release pair presentation",
        (F_ARTIFACT.LOGICAL_SCHEMA,) if level == "F" else
        (R_ARTIFACT.LOGICAL_SCHEMA,))
    _validate_reference(
        subject["membership"], "release pair membership",
        (MEMBERSHIP_SCHEMA,))
    validate_mathematical_identity(
        subject["mathematical_category_identity"], expected_level=level)
    keyless = _copy_exact(subject)
    key = keyless.pop("subject_key")
    if key != _subject_key(keyless):
        raise CategoryV2ReleaseCandidateRejected(
            "release pair subject key changed")
    return subject


def comparison_subject(membership):
    validate_membership(membership)
    body = membership["canonical_identity"]["payload"]
    keyless = {
        "schema": PAIR_SUBJECT_SCHEMA,
        "category_level": body["category_level"],
        "categorical_profile": body["categorical_profile"],
        "mathematical_ruleset": body["mathematical_ruleset"],
        "presentation": _copy_exact(body["presentation"]),
        "membership": membership_reference(membership),
        "mathematical_category_identity": _copy_exact(
            body["mathematical_category_identity"]),
    }
    subject = {**keyless, "subject_key": _subject_key(keyless)}
    return _validate_pair_subject(subject)


def _ordered_subjects(subjects):
    values = [_copy_exact(subject) for subject in subjects]
    for subject in values:
        _validate_pair_subject(subject)
    values.sort(key=lambda row: row["subject_key"])
    keys = [row["subject_key"] for row in values]
    if len(values) != 2 or len(set(keys)) != 2:
        raise CategoryV2ReleaseCandidateRejected(
            "release pair requires two distinct exact subjects")
    left, right = values
    for field in (
            "category_level", "categorical_profile", "mathematical_ruleset"):
        if left[field] != right[field]:
            raise CategoryV2ReleaseCandidateRejected(
                "release pair subjects use different mathematical profiles")
    return values


def validate_pair_disposition(document):
    identity = _document_identity(document, PAIR_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "subjects", "category_level",
        "categorical_profile", "mathematical_ruleset", "disposition",
        "decision_basis", "assurance_profile",
        "complete_scalar_identity_invariant_consumed",
        "membership_or_evidence_inequality_used_as_obstruction",
        "candidate_terminal_disposition_established",
        *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != required or body["schema"] != PAIR_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "complete_proposed_scalar_identity_pair_no_release" or
            body["disposition"] not in {"EQUIVALENT", "DISTINCT"} or
            body["assurance_profile"] !=
                "complete-scalar-category-identity@proposed-release-v1" or
            body["complete_scalar_identity_invariant_consumed"] is not True or
            body["membership_or_evidence_inequality_used_as_obstruction"] is
                not False or
            body["candidate_terminal_disposition_established"] is not True):
        raise CategoryV2ReleaseCandidateRejected(
            "release pair disposition crossed its candidate boundary")
    _validate_no_authority(body)
    subjects = _ordered_subjects(body["subjects"])
    left, right = subjects
    if (
            body["subjects"] != subjects or
            body["category_level"] != left["category_level"] or
            body["categorical_profile"] != left["categorical_profile"] or
            body["mathematical_ruleset"] != left["mathematical_ruleset"]):
        raise CategoryV2ReleaseCandidateRejected(
            "release pair profile or subject order changed")
    equal = _same_identity(
        left["mathematical_category_identity"],
        right["mathematical_category_identity"],
        "release pair mathematical category identity")
    expected_disposition = "EQUIVALENT" if equal else "DISTINCT"
    expected_basis = (
        "equal_complete_mathematical_category_identity" if equal else
        "unequal_complete_scalar_mathematical_category_identity")
    if (
            body["disposition"] != expected_disposition or
            body["decision_basis"] != expected_basis):
        raise CategoryV2ReleaseCandidateRejected(
            "release pair disposition does not follow the complete identity")
    return document


def pair_disposition_reference(document):
    return _document_reference(
        document, PAIR_SCHEMA, validate_pair_disposition)


def loads_pair_disposition(raw):
    return _loads(raw, validate_pair_disposition)


def validate_pair_with_dependencies(
        document, left_membership, right_membership):
    validate_pair_disposition(document)
    expected = _ordered_subjects((
        comparison_subject(left_membership),
        comparison_subject(right_membership)))
    if document["canonical_identity"]["payload"]["subjects"] != expected:
        raise CategoryV2ReleaseCandidateRejected(
            "release pair differs from its exact membership dependencies")
    return document


def compare_memberships(left_membership, right_membership):
    subjects = _ordered_subjects((
        comparison_subject(left_membership),
        comparison_subject(right_membership)))
    left, right = subjects
    equal = _same_identity(
        left["mathematical_category_identity"],
        right["mathematical_category_identity"],
        "release pair mathematical category identity")
    body = {
        "schema": PAIR_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "complete_proposed_scalar_identity_pair_no_release",
        "subjects": subjects,
        "category_level": left["category_level"],
        "categorical_profile": left["categorical_profile"],
        "mathematical_ruleset": left["mathematical_ruleset"],
        "disposition": "EQUIVALENT" if equal else "DISTINCT",
        "decision_basis": (
            "equal_complete_mathematical_category_identity" if equal else
            "unequal_complete_scalar_mathematical_category_identity"),
        "assurance_profile": (
            "complete-scalar-category-identity@proposed-release-v1"),
        "complete_scalar_identity_invariant_consumed": True,
        "membership_or_evidence_inequality_used_as_obstruction": False,
        "candidate_terminal_disposition_established": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(PAIR_SCHEMA, _mint(PAIR_SCHEMA, body))
    return validate_pair_with_dependencies(
        document, left_membership, right_membership)


def _validate_scope_members(members):
    if not isinstance(members, list) or not members:
        raise CategoryV2ReleaseCandidateRejected(
            "selected release scope has no members")
    for subject in members:
        _validate_pair_subject(subject)
    if members != sorted(members, key=lambda row: row["subject_key"]):
        raise CategoryV2ReleaseCandidateRejected(
            "selected release scope members are not ordered")
    keys = [row["subject_key"] for row in members]
    if len(keys) != len(set(keys)):
        raise CategoryV2ReleaseCandidateRejected(
            "selected release scope repeats a member")
    first = members[0]
    if any(
            any(member[field] != first[field] for field in (
                "category_level", "categorical_profile",
                "mathematical_ruleset"))
            for member in members[1:]):
        raise CategoryV2ReleaseCandidateRejected(
            "selected release scope crosses mathematical profiles")
    return members


def validate_selected_scope(document):
    identity = _document_identity(document, SCOPE_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "category_level",
        "categorical_profile", "mathematical_ruleset", "members",
        "member_count", "member_accounting_sha256",
        "selected_scope_exactly_frozen", "current_scope_established",
        "domain_cover_established", *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != required or body["schema"] != SCOPE_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] != "exact_selected_membership_scope_no_release" or
            body["selected_scope_exactly_frozen"] is not True or
            body["current_scope_established"] is not False or
            body["domain_cover_established"] is not False):
        raise CategoryV2ReleaseCandidateRejected(
            "selected release scope crossed its finite boundary")
    _validate_no_authority(body)
    members = _validate_scope_members(body["members"])
    first = members[0]
    if (
            body["category_level"] != first["category_level"] or
            body["categorical_profile"] != first["categorical_profile"] or
            body["mathematical_ruleset"] != first["mathematical_ruleset"] or
            body["member_count"] != len(members) or
            body["member_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(members))):
        raise CategoryV2ReleaseCandidateRejected(
            "selected release scope accounting changed")
    return document


def selected_scope_reference(document):
    return _document_reference(
        document, SCOPE_SCHEMA, validate_selected_scope)


def loads_selected_scope(raw):
    return _loads(raw, validate_selected_scope)


def build_selected_scope(memberships):
    members = sorted(
        (comparison_subject(membership) for membership in memberships),
        key=lambda row: row["subject_key"])
    _validate_scope_members(members)
    first = members[0]
    body = {
        "schema": SCOPE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_selected_membership_scope_no_release",
        "category_level": first["category_level"],
        "categorical_profile": first["categorical_profile"],
        "mathematical_ruleset": first["mathematical_ruleset"],
        "members": members,
        "member_count": len(members),
        "member_accounting_sha256": _sha256(CI.canonical_bytes(members)),
        "selected_scope_exactly_frozen": True,
        "current_scope_established": False,
        "domain_cover_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(SCOPE_SCHEMA, _mint(SCOPE_SCHEMA, body))
    return validate_selected_scope(document)


def _identity_classes(members):
    classes = []
    for subject in members:
        identity = subject["mathematical_category_identity"]
        target = None
        for row in classes:
            if identity["id"] == row["identity"]["id"]:
                _require_same_identity(
                    identity, row["identity"],
                    "selected-scope category identity collision")
                target = row
                break
        if target is None:
            target = {"identity": _copy_exact(identity), "members": []}
            classes.append(target)
        target["members"].append(subject)
    for row in classes:
        row["members"].sort(key=lambda subject: subject["subject_key"])
    classes.sort(key=lambda row: row["members"][0]["subject_key"])
    return classes


def _pair_index(pair_dispositions):
    rows = {}
    for pair in pair_dispositions:
        validate_pair_disposition(pair)
        subjects = pair["canonical_identity"]["payload"]["subjects"]
        key = tuple(subject["subject_key"] for subject in subjects)
        if key in rows and rows[key] != pair:
            raise CI.IdentityCollisionError(
                "selected-scope pair key has unequal exact records")
        rows[key] = pair
    return rows


def _required_partition_pairs(classes):
    requests = []
    for row in classes:
        anchor = row["members"][0]
        requests.extend((anchor, member) for member in row["members"][1:])
    for left_index, left in enumerate(classes):
        for right in classes[left_index + 1:]:
            requests.append((left["members"][0], right["members"][0]))
    return requests


def validate_partition(document):
    identity = _document_identity(document, PARTITION_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "selected_scope", "classes",
        "proofs", "scope_member_count", "class_count", "proof_count",
        "class_accounting_sha256", "proof_accounting_sha256",
        "selected_scope_partition_established_candidate",
        "current_scope_established", "domain_cover_established",
        "census_established", *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != required or body["schema"] != PARTITION_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "spanning_selected_scope_partition_no_release" or
            body["selected_scope_partition_established_candidate"] is not True or
            any(body[field] is not False for field in (
                "current_scope_established", "domain_cover_established",
                "census_established"))):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition crossed its candidate boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["selected_scope"], "partition selected scope", (SCOPE_SCHEMA,))
    classes = body["classes"]
    proofs = body["proofs"]
    if (
            not isinstance(classes, list) or not classes or
            not isinstance(proofs, list)):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition classes or proofs are invalid")
    class_members = []
    for row in classes:
        if (
                not isinstance(row, dict) or
                set(row) != {"schema", "class_anchor", "member_subject_keys"} or
                row["schema"] != PARTITION_CLASS_SCHEMA or
                not isinstance(row["member_subject_keys"], list) or
                not row["member_subject_keys"] or
                row["member_subject_keys"] != sorted(
                    row["member_subject_keys"]) or
                len(row["member_subject_keys"]) != len(
                    set(row["member_subject_keys"])) or
                row["class_anchor"] != row["member_subject_keys"][0]):
            raise CategoryV2ReleaseCandidateRejected(
                "selected-scope partition class changed")
        class_members.extend(row["member_subject_keys"])
    if classes != sorted(classes, key=lambda row: row["class_anchor"]):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition classes are not ordered")
    for row in proofs:
        if (
                not isinstance(row, dict) or
                set(row) != {
                    "schema", "left_subject_key", "right_subject_key",
                    "required_disposition", "pair_disposition"} or
                row["schema"] != PARTITION_PROOF_SCHEMA or
                row["left_subject_key"] >= row["right_subject_key"] or
                row["required_disposition"] not in {"EQUIVALENT", "DISTINCT"}):
            raise CategoryV2ReleaseCandidateRejected(
                "selected-scope partition proof changed")
        _validate_reference(
            row["pair_disposition"], "partition pair proof", (PAIR_SCHEMA,))
    proof_key = lambda row: (
        row["left_subject_key"], row["right_subject_key"])
    if proofs != sorted(proofs, key=proof_key) or len(proofs) != len(
            {proof_key(row) for row in proofs}):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition proofs repeat or are unordered")
    if (
            body["scope_member_count"] != len(class_members) or
            body["class_count"] != len(classes) or
            body["proof_count"] != len(proofs) or
            body["class_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(classes)) or
            body["proof_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(proofs))):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition accounting changed")
    return document


def validate_partition_with_dependencies(
        document, selected_scope, pair_dispositions):
    validate_partition(document)
    validate_selected_scope(selected_scope)
    body = document["canonical_identity"]["payload"]
    scope_body = selected_scope["canonical_identity"]["payload"]
    members = scope_body["members"]
    classes = _identity_classes(members)
    expected_classes = [{
        "schema": PARTITION_CLASS_SCHEMA,
        "class_anchor": row["members"][0]["subject_key"],
        "member_subject_keys": [
            member["subject_key"] for member in row["members"]],
    } for row in classes]
    pair_index = _pair_index(pair_dispositions)
    expected_proofs = []
    for left, right in _required_partition_pairs(classes):
        keys = tuple(sorted((left["subject_key"], right["subject_key"])))
        pair = pair_index.get(keys)
        if pair is None:
            raise CategoryV2ReleaseCandidateRejected(
                "selected-scope partition lacks a spanning pair proof")
        pair_body = pair["canonical_identity"]["payload"]
        equal = _same_identity(
            left["mathematical_category_identity"],
            right["mathematical_category_identity"],
            "partition mathematical class identity")
        required_disposition = "EQUIVALENT" if equal else "DISTINCT"
        if pair_body["disposition"] != required_disposition:
            raise CategoryV2ReleaseCandidateRejected(
                "selected-scope partition pair has the wrong disposition")
        expected_proofs.append({
            "schema": PARTITION_PROOF_SCHEMA,
            "left_subject_key": keys[0],
            "right_subject_key": keys[1],
            "required_disposition": required_disposition,
            "pair_disposition": pair_disposition_reference(pair),
        })
    expected_proofs.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"]))
    if (
            body["selected_scope"] != selected_scope_reference(selected_scope) or
            body["classes"] != expected_classes or
            body["proofs"] != expected_proofs or
            body["scope_member_count"] != len(members)):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition differs from exact dependencies")
    if sorted(key for key in pair_index) != sorted(
            (row["left_subject_key"], row["right_subject_key"])
            for row in expected_proofs):
        raise CategoryV2ReleaseCandidateRejected(
            "selected-scope partition retained an unnecessary pair proof")
    return document


def partition_reference(document):
    return _document_reference(
        document, PARTITION_SCHEMA, validate_partition)


def loads_partition(raw):
    return _loads(raw, validate_partition)


def build_partition_candidate(selected_scope):
    validate_selected_scope(selected_scope)
    members = selected_scope["canonical_identity"]["payload"]["members"]
    classes = _identity_classes(members)
    pairs = []
    for left, right in _required_partition_pairs(classes):
        # Reassemble pair records directly from already validated subjects.  No
        # category algebra is executed and the exact membership refs remain in
        # the subjects for closure resolution.
        ordered = _ordered_subjects((left, right))
        equal = _same_identity(
            ordered[0]["mathematical_category_identity"],
            ordered[1]["mathematical_category_identity"],
            "partition pair mathematical category identity")
        pair_body = {
            "schema": PAIR_BODY_SCHEMA,
            "activation": "release-candidate",
            "authority": "complete_proposed_scalar_identity_pair_no_release",
            "subjects": ordered,
            "category_level": ordered[0]["category_level"],
            "categorical_profile": ordered[0]["categorical_profile"],
            "mathematical_ruleset": ordered[0]["mathematical_ruleset"],
            "disposition": "EQUIVALENT" if equal else "DISTINCT",
            "decision_basis": (
                "equal_complete_mathematical_category_identity" if equal else
                "unequal_complete_scalar_mathematical_category_identity"),
            "assurance_profile": (
                "complete-scalar-category-identity@proposed-release-v1"),
            "complete_scalar_identity_invariant_consumed": True,
            "membership_or_evidence_inequality_used_as_obstruction": False,
            "candidate_terminal_disposition_established": True,
            **{field: False for field in _FALSE_AUTHORITY_FIELDS},
        }
        pair = _document(PAIR_SCHEMA, _mint(PAIR_SCHEMA, pair_body))
        validate_pair_disposition(pair)
        pairs.append(pair)
    class_rows = [{
        "schema": PARTITION_CLASS_SCHEMA,
        "class_anchor": row["members"][0]["subject_key"],
        "member_subject_keys": [
            member["subject_key"] for member in row["members"]],
    } for row in classes]
    pair_index = _pair_index(pairs)
    proofs = []
    for left, right in _required_partition_pairs(classes):
        keys = tuple(sorted((left["subject_key"], right["subject_key"])))
        pair = pair_index[keys]
        proofs.append({
            "schema": PARTITION_PROOF_SCHEMA,
            "left_subject_key": keys[0],
            "right_subject_key": keys[1],
            "required_disposition": pair["canonical_identity"]["payload"]
                ["disposition"],
            "pair_disposition": pair_disposition_reference(pair),
        })
    proofs.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"]))
    body = {
        "schema": PARTITION_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "spanning_selected_scope_partition_no_release",
        "selected_scope": selected_scope_reference(selected_scope),
        "classes": class_rows,
        "proofs": proofs,
        "scope_member_count": len(members),
        "class_count": len(class_rows),
        "proof_count": len(proofs),
        "class_accounting_sha256": _sha256(CI.canonical_bytes(class_rows)),
        "proof_accounting_sha256": _sha256(CI.canonical_bytes(proofs)),
        "selected_scope_partition_established_candidate": True,
        "current_scope_established": False,
        "domain_cover_established": False,
        "census_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    partition = _document(
        PARTITION_SCHEMA, _mint(PARTITION_SCHEMA, body))
    validate_partition_with_dependencies(partition, selected_scope, pairs)
    return {"partition": partition, "pair_dispositions": tuple(pairs)}


def artifact_occurrences(document):
    """Return every exact reference occurrence for the fixed closure profile."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == ROUTE_SCHEMA:
        validate_route_manifest(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("source_closure_manifest", "source-closure-manifest",
             body["source_closure_manifest"]),
            ("source_profile_registry", "source-profile-registry",
             body["source_profile_registry"]),
        ]
        rows.extend(
            ("source_closure_artifact", "source-artifact-%08d" % index,
             reference)
            for index, reference in enumerate(body["source_artifact_index"]))
        rows.extend(
            ("additional_release_artifact",
             "additional-artifact-%08d" % index, reference)
            for index, reference in enumerate(
                body["additional_artifact_index"]))
        rows.extend(
            ("route_role_artifact", "role-%08d-%s" % (index, row["role"]),
             row["artifact"])
            for index, row in enumerate(body["role_bindings"]))
    elif schema == ASSURANCE_SCHEMA:
        validate_assurance(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("release_route_manifest", "release-route-manifest",
             body["route_manifest"]),
            ("assured_presentation", "assured-presentation",
             body["presentation"]),
            ("production_spec_v3", "production-spec-v3",
             body["production_spec_v3"]),
            ("membership_claim", "membership-claim",
             body["membership_claim"]),
            ("candidate_membership_receipt", "candidate-membership-receipt",
             body["candidate_membership_receipt"]),
            ("independent_c7_replay", "independent-c7-replay",
             body["independent_c7_replay"]),
        ]
        if body["fusion_parent_assurance"] is not None:
            rows.append((
                "fusion_parent_assurance", "fusion-parent-assurance",
                body["fusion_parent_assurance"]))
    elif schema == MEMBERSHIP_SCHEMA:
        validate_membership(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("membership_presentation", "membership-presentation",
             body["presentation"]),
        ]
        if body["fusion_parent_membership"] is not None:
            rows.append((
                "fusion_parent_membership", "fusion-parent-membership",
                body["fusion_parent_membership"]))
    elif schema == PAIR_SCHEMA:
        validate_pair_disposition(document)
        body = document["canonical_identity"]["payload"]
        rows = []
        for index, subject in enumerate(body["subjects"]):
            rows.extend((
                ("pair_subject_presentation",
                 "subject-%08d-presentation" % index,
                 subject["presentation"]),
                ("pair_subject_membership",
                 "subject-%08d-membership" % index,
                 subject["membership"]),
            ))
    elif schema == SCOPE_SCHEMA:
        validate_selected_scope(document)
        body = document["canonical_identity"]["payload"]
        rows = []
        for index, subject in enumerate(body["members"]):
            rows.extend((
                ("scope_member_presentation",
                 "member-%08d-presentation" % index,
                 subject["presentation"]),
                ("scope_member_membership",
                 "member-%08d-membership" % index,
                 subject["membership"]),
            ))
    elif schema == PARTITION_SCHEMA:
        validate_partition(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("selected_scope", "selected-scope", body["selected_scope"]),
        ]
        rows.extend(
            ("pair_disposition", "pair-%08d" % index,
             row["pair_disposition"])
            for index, row in enumerate(body["proofs"]))
    else:
        raise CategoryV2ReleaseCandidateRejected(
            "unknown scalar/A1 release-candidate occurrence profile")
    return tuple(
        CLOSURE.DependencyOccurrence(
            role=role, occurrence=occurrence, reference=_copy_exact(reference))
        for role, occurrence, reference in rows)
