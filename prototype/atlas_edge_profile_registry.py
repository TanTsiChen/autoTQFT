"""Validate proposal-only Stage-I construction and relation edge semantics.

The registry names exact endpoint identity profiles and the first accepted
role-typed edge profiles from ADR 0029.  It has no scientific verdict,
admission, writer, migration, or product authority.  Exact equivalence remains
an identity operation rather than an edge profile.

Reverse and Deligne conventions: scientific-ref:
EGNO_reverse_braiding_deligne_product@tensor_categories_2015
Modular data is not a complete category invariant: scientific-ref:
Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2
"""

import hashlib
import json
import os

import jsonschema

import atlas_profile_registry as ATLAS
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY


SCHEMA = "atlas-edge-profile-registry@v1"
AUTHORITY = "edge_semantics_only_no_verdict_no_writer"
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "da0a02ce610a4d950cabe7511894b287f97627534378602e2669e353e41e9bae")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_edge_profile_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_edge_profile_registry_v1_proposal.schema.json")

_ENDPOINT_BINDINGS = {
    "balanced_child": (
        "balanced_child", "categorical_refinement_child",
        "balanced-refinement-child-key@v1",
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1"),
    "braided_parent": (
        "braided_parent", "categorical_spine", "spine-canonical-key@v3",
        "equivalence@v1-joint-fr-gauge@2"),
    "construction_presentation": (
        "construction_presentation", "construction_presentation",
        "construction-presentation-key@v1",
        "exact-construction-parameters-and-conventions@v1"),
    "external_source_record": (
        "external_source_record", "external_source_record",
        "external-source-record-key@v1",
        "exact-source-and-captured-record-envelope-equality@v1"),
    "fusion_parent": (
        "fusion_parent", "categorical_spine", "spine-canonical-key@v3",
        "equivalence@v1"),
    "pivotal_child": (
        "pivotal_child", "categorical_refinement_child",
        "pivotal-refinement-child-key@v1",
        "equivalence@v1-parent-stabilizer@v1"),
    "ribbon_child": (
        "ribbon_child", "ribbon_refinement_child",
        "ribbon-refinement-child-key@v2",
        "restricted-balanced-and-induced-spherical-child-equivalence@v2"),
    "spherical_child": (
        "spherical_child", "spherical_refinement_child",
        "spherical-refinement-child-key@v1",
        "restricted-pivotal-child-equivalence@v1"),
}

# Per-profile semantic pins keep every accepted role, cardinality, scope,
# operation law, projection, and evidence policy mechanically immutable while
# avoiding a second handwritten copy of the complete registry rows.
_EDGE_PROFILE_SEMANTIC_SHA256 = {
    "braided_deligne_product_equivalence@v1":
        "6e410052416ae72fe7bfb16b716f5b23471a2afc2eae4ee5af755602dab20b1e",
    "braided_reverse_operation@v1":
        "0390a581f77cef32cbe7e7e0e510023661693c568bcdc5b5d465edeec9f605d7",
    "external_record_exact_category_mapping@v1":
        "f8eb1333f78ee63c67abc3633bd6ce6697e47859e4e1012bea8154e2390f5a3c",
    "external_record_invariant_agreement@v1":
        "a8cee4f9d1fd513ddecf09ca85166b9493a507a67b302954f8f3e3d9484b726a",
    "internal_category_construction@v1":
        "5e4fb030db77e340aebda583f2946018f2913e75d092fc91d054d84781dd4188",
    "monoidal_deligne_product_equivalence@v1":
        "6885c33474bd4dcf58a998f43ecde215deeb0dfbe1e988b3e3c93e2f36fa8d6f",
    "ribbon_deligne_product_equivalence@v1":
        "f1603de4f681f5bb12d0f6e940c7ca24ec54da452f0f297f0d6e2ab3dc708d5e",
    "ribbon_reverse_operation@v1":
        "2427e42db4ee72ae05b318684433c03af8706720bfe7a20b3dec4ee37e384ded",
}

_GLOBAL_SEMANTICS = {
    "admitted_edges_are_positive_only": True,
    "absence_is_unknown": True,
    "exact_equivalence_resolves_identity_not_relation": True,
    "failed_rejected_timeout_or_unresolved_is_assessment_or_attempt": True,
    "historical_generic_edges_gain_authority": False,
    "unregistered_inference_allowed": False,
    "external_mapping_can_mint_product_origin_or_missing_source_fields": False,
    "capability_implies_relation_completeness": False,
    "claim_record_is_edge_record_identity": True,
    "multiple_equal_proofs_are_retained": True,
}

_OPEN_REQUIREMENTS = (
    "content_bound_profile_specific_edge_witness_validators",
    "released_global_edge_catalog_conflict_assembly_and_writer",
    "independent_a1_complete_n_f_r_construction_edge_replay",
    "independent_deligne_product_coordinate_and_equivalence_replay",
    "independent_reverse_transformation_and_involution_replay",
    "lossless_historical_edge_occurrence_migration",
    "released_edge_profile_registry_and_claim_adapters",
    "zero_source_to_product_leakage_validation",
)


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _unique_index(rows, label):
    result = {}
    for row in rows:
        item_id = row["id"]
        if item_id in result:
            raise ValueError("duplicate %s %s" % (label, item_id))
        result[item_id] = row
    if list(result) != sorted(result):
        raise ValueError("%s rows are not ordered by id" % label)
    return result


def _binding(document, digest):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": digest,
    }


def _atlas_semantic_sha256(document):
    ATLAS.validate_registry(document)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def _role_semantics(profile, endpoints):
    all_roles = profile["key_roles"] + profile["result_roles"]
    names = [row["role"] for row in all_roles]
    if len(names) != len(set(names)):
        raise ValueError("one edge profile repeats an endpoint role")
    for field in ("key_roles", "result_roles"):
        roles = profile[field]
        if roles != sorted(roles, key=lambda row: row["role"]):
            raise ValueError("edge endpoint roles are not canonically ordered")
        for role in roles:
            maximum = role["maximum"]
            if maximum is not None and maximum < role["minimum"]:
                raise ValueError("edge role maximum is smaller than its minimum")
            if role["canonicalization"] == "single_exact_endpoint" and (
                    role["minimum"] != 1 or maximum != 1 or
                    role["distinct_endpoints"] is not True):
                raise ValueError("single edge role does not require one endpoint")
            if role["canonicalization"] == "canonical_multiset" and (
                    role["distinct_endpoints"] is not False):
                raise ValueError("multiset edge role would erase multiplicity")
            if list(role["endpoint_profiles"]) != sorted(
                    role["endpoint_profiles"]):
                raise ValueError("allowed edge endpoint profiles are not ordered")
            if set(role["endpoint_profiles"]) - set(endpoints):
                raise ValueError("edge role names an unknown endpoint profile")


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            document["schema"] != SCHEMA or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["product_authority"] is not False):
        raise ValueError("unsupported Atlas edge-profile authority")
    if require_released:
        raise ValueError("proposal edge registry has no product authority")

    atlas, _atlas_raw = ATLAS.load_registry()
    if document["atlas_profile_registry"] != _binding(
            atlas, _atlas_semantic_sha256(atlas)):
        raise ValueError("edge registry does not bind exact Atlas semantics")
    identities, _identity_raw = IDENTITY.load_registry(
        expected_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    if document["identity_domain_registry"] != _binding(
            identities, IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256):
        raise ValueError("edge registry does not bind exact identity authority")

    endpoints = _unique_index(document["endpoint_profiles"], "endpoint profile")
    actual_endpoints = {
        item_id: (
            row["subject_kind"],
            row["identity_profile"]["object_kind"],
            row["identity_profile"]["identity_profile"],
            row["identity_profile"]["equivalence_ruleset"],
        )
        for item_id, row in endpoints.items()
    }
    if actual_endpoints != _ENDPOINT_BINDINGS:
        raise ValueError("edge endpoint identity semantics changed")
    for row in endpoints.values():
        IDENTITY.resolve_profile(
            identities, **row["identity_profile"],
            expected_registry_semantic_sha256=
                IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

    profiles = _unique_index(document["edge_profiles"], "edge profile")
    actual_profile_hashes = {
        item_id: hashlib.sha256(CI.canonical_bytes(row)).hexdigest()
        for item_id, row in profiles.items()
    }
    if actual_profile_hashes != _EDGE_PROFILE_SEMANTIC_SHA256:
        raise ValueError("accepted edge-profile semantics changed")
    for row in profiles.values():
        _role_semantics(row, endpoints)
        external = any(
            "external_source_record" in role["endpoint_profiles"]
            for role in row["key_roles"] + row["result_roles"])
        if external != (row["authority_scope"] == "validation_annex_only"):
            raise ValueError("external edge escaped or contaminated the annex")
        if row["equivalence_scope_policy"] == (
                "must_equal_single_result_endpoint_equivalence_ruleset"):
            if sum(role["minimum"] for role in row["result_roles"]) != 1:
                raise ValueError("result equivalence scope is not singular")
        elif row["id"] != "external_record_invariant_agreement@v1":
            raise ValueError("non-equivalence edge scope is unregistered")

    if "equivalent_to@v1" in profiles or any(
            "equivalent_to" in row["id"] for row in profiles.values()):
        raise ValueError("exact equivalence was encoded as a relation")
    if document["global_semantics"] != _GLOBAL_SEMANTICS:
        raise ValueError("edge open-world or authority semantics changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("edge release blockers changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("edge registry is not valid UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError("edge registry differs from the bound semantic digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def edge_profile(document, profile_id):
    validate_registry(document)
    matches = [row for row in document["edge_profiles"] if row["id"] == profile_id]
    if len(matches) != 1:
        raise ValueError("edge profile does not resolve exactly once")
    return CI.loads_exact_json(CI.canonical_json(matches[0]))


def endpoint_profile(document, profile_id):
    validate_registry(document)
    matches = [
        row for row in document["endpoint_profiles"] if row["id"] == profile_id]
    if len(matches) != 1:
        raise ValueError("edge endpoint profile does not resolve exactly once")
    return CI.loads_exact_json(CI.canonical_json(matches[0]))
