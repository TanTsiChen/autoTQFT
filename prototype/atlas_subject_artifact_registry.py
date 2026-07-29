"""Validate proposal-only Atlas subject and primary-artifact contracts.

This registry declares which successor-proposal identity profile realizes
each Atlas subject kind, how exact parents are intended to be extracted, and
which artifact-profile closure is proposed for each categorical proposition.
It has no
subject verdict, coordinate verifier, claim admission, writer, or product
authority.
"""

import hashlib
import json
import os

import jsonschema

import atlas_profile_registry as ATLAS
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY


SCHEMA = "atlas-subject-artifact-registry@v1"
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "b2a5432a0fad7c50c77dcd068bb93a9c4e1e785a0d73a74d4c7328a32d299da7")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_subject_artifact_registry_v1_proposal.schema.json")

_OPEN_REQUIREMENTS = (
    "artifact_endpoint_and_join_policy_enforcement",
    "artifact_role_cardinality_coalescence_and_additional_artifact_policy",
    "claim_record_registry_policy_enforcement",
    "complete_scalar_and_matrix_primary_artifact_validators",
    "compatible_unitary_required_root_coalescence",
    "content_bound_artifact_relation_validator_registry",
    "content_bound_subject_and_parent_extractors",
    "human_reviewed_release_manifest",
    "released_independent_scalar_and_matrix_mathematical_replay",
    "released_positive_metric_validator",
)

_SUBJECT_BINDINGS = {
    "balanced_child": (
        ("categorical_refinement_child", "balanced-refinement-child-key@v1",
         "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1"),
        (("braided_parent", "refinement-child-parent@v1"),)),
    "based_ring": (
        ("based_ring", "based-ring-canonical-key@v1",
         "unit-duality-layout-lexmin@v1"), ()),
    "braided_parent": (
        ("categorical_spine", "spine-canonical-key@v3",
         "equivalence@v1-joint-fr-gauge@2"),
        (("fusion_parent", "r-spine-f-parent@v1"),)),
    "construction_presentation": (
        ("construction_presentation", "construction-presentation-key@v1",
         "exact-construction-parameters-and-conventions@v1"), ()),
    "fusion_parent": (
        ("categorical_spine", "spine-canonical-key@v3", "equivalence@v1"),
        (("based_ring", "f-spine-based-ring-parent@v1"),)),
    "pivotal_child": (
        ("categorical_refinement_child", "pivotal-refinement-child-key@v1",
         "equivalence@v1-parent-stabilizer@v1"),
        (("fusion_parent", "refinement-child-parent@v1"),)),
    "ribbon_child": (
        ("ribbon_refinement_child", "ribbon-refinement-child-key@v2",
         "restricted-balanced-and-induced-spherical-child-equivalence@v2"),
        (
            ("balanced_child", "ribbon-wrapper-balanced-child@v1"),
            ("spherical_child", "ribbon-wrapper-spherical-child@v1"),
        )),
    "spherical_child": (
        ("spherical_refinement_child", "spherical-refinement-child-key@v1",
         "restricted-pivotal-child-equivalence@v1"),
        (("pivotal_child", "spherical-wrapper-pivotal-child@v1"),)),
    "theorem_domain": (
        ("theorem_domain", "theorem-domain-key@v1",
         "exact-theorem-or-census-scope-equality@v1"), ()),
}

# The balanced lineage and positive-metric roles inherit the convention and
# theorem hypotheses of the exact verifier; this registry only names their
# future content-bound validators.
# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
# scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955
_ARTIFACT_BINDINGS = {
    "balanced_coordinates": (
        "coordinate", "balanced_child",
        ("atlas_primary_artifact", "complete-balanced-primary-artifact-body@v1",
         "exact-presentation-and-closure-equality@v1"),
        ("twist_theta",),
        (("induced_pivotal", "pivotal_coordinates",
          "drinfeld-induced-pivotal-of-exact-balanced-subject@v1"),
         ("r_parent", "r_coordinates",
          "artifact-subject-is-exact-parent-of-bound-subject@v1")),
        ("r-and-induced-pivotal-share-exact-fusion-parent@v1",),
        "artifact-body-binds-exact-subject-envelope@v1",
        "complete-balanced-universe-and-drinfeld-lineage@v1", True),
    "compatible_unitary_metric": (
        "profile_witness", "ribbon_child",
        ("atlas_profile_witness_artifact",
         "complete-positive-dagger-metric-witness-body@v1",
         "exact-positive-dagger-metric-witness-equality@v1"),
        ("positive_dagger_metric",),
        (("balanced_parent", "balanced_coordinates",
          "artifact-subject-is-exact-parent-of-bound-subject@v1"),),
        ("metric-and-balanced-parent-bind-same-exact-ribbon-child@v1",),
        "artifact-body-binds-exact-subject-envelope@v1",
        "complete-positive-gram-block-and-induced-isometry-universe@v1", False),
    "f_coordinates": (
        "coordinate", "fusion_parent",
        ("atlas_primary_artifact", "complete-f-primary-artifact-body@v1",
         "exact-presentation-and-closure-equality@v1"),
        ("associator_f",),
        (("n_parent", "n_coordinates",
          "artifact-subject-is-exact-parent-of-bound-subject@v1"),),
        (), "artifact-body-binds-exact-subject-envelope@v1",
        "complete-f-block-universe-with-strict-unit-reconstruction@v1", True),
    "n_coordinates": (
        "coordinate", "based_ring",
        ("atlas_primary_artifact", "complete-n-primary-artifact-body@v1",
         "exact-presentation-and-closure-equality@v1"),
        ("fusion_tensor_n",), (), (),
        "artifact-body-binds-exact-subject-envelope@v1",
        "complete-fusion-coefficient-universe@v1", True),
    "pivotal_coordinates": (
        "coordinate", "pivotal_child",
        ("atlas_primary_artifact", "complete-pivotal-primary-artifact-body@v1",
         "exact-presentation-and-closure-equality@v1"),
        ("pivotal_j",),
        (("f_parent", "f_coordinates",
          "artifact-subject-is-exact-parent-of-bound-subject@v1"),),
        (), "artifact-body-binds-exact-subject-envelope@v1",
        "complete-pivotal-simple-coordinate-universe@v1", True),
    "r_coordinates": (
        "coordinate", "braided_parent",
        ("atlas_primary_artifact", "complete-r-primary-artifact-body@v1",
         "exact-presentation-and-closure-equality@v1"),
        ("braiding_r",),
        (("f_parent", "f_coordinates",
          "artifact-subject-is-exact-parent-of-bound-subject@v1"),),
        (), "artifact-body-binds-exact-subject-envelope@v1",
        "complete-r-block-universe-with-strict-unit-reconstruction@v1", True),
}

_PROFILE_ARTIFACT_POLICIES = {
    "balanced_braided_fusion_category": ("balanced_coordinates",),
    "braided_fusion_category": ("r_coordinates",),
    "compatible_unitary_ribbon_category": (
        "balanced_coordinates", "compatible_unitary_metric"),
    "fusion_category": ("f_coordinates",),
    "modular_category": ("balanced_coordinates",),
    "pivotal_fusion_category": ("pivotal_coordinates",),
    "ribbon_fusion_category": ("balanced_coordinates",),
    "spherical_fusion_category": ("pivotal_coordinates",),
    "unitary_modular_tensor_category": ("balanced_coordinates",),
}

_SUBJECT_DEFAULT_ARTIFACTS = {
    "balanced_child": ("balanced_coordinates",),
    "based_ring": ("n_coordinates",),
    "braided_parent": ("r_coordinates",),
    "construction_presentation": (),
    "fusion_parent": ("f_coordinates",),
    "pivotal_child": ("pivotal_coordinates",),
    "ribbon_child": ("balanced_coordinates",),
    "spherical_child": ("pivotal_coordinates",),
    "theorem_domain": (),
}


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


def _binding_tuple(binding):
    return (
        binding["object_kind"], binding["identity_profile"],
        binding["equivalence_ruleset"])


def _registry_binding(document, digest):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": digest,
    }


def _artifact_layer_closure(artifacts, roots):
    state = {}
    layers = set()

    def visit(item_id):
        if item_id not in artifacts:
            raise ValueError("unknown artifact dependency " + item_id)
        if state.get(item_id) == "visiting":
            raise ValueError("primary-artifact dependency cycle")
        if state.get(item_id) == "done":
            return
        state[item_id] = "visiting"
        row = artifacts[item_id]
        layers.update(row["data_layers"])
        for parent in row["parent_artifact_roles"]:
            visit(parent["artifact_profile"])
        state[item_id] = "done"

    for root in roots:
        visit(root)
    return layers


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            document["schema"] != SCHEMA or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["product_authority"] is not False):
        raise ValueError("unsupported Atlas subject/artifact authority")
    if require_released:
        raise ValueError("proposal subject/artifact registry has no authority")

    atlas, _atlas_raw = ATLAS.load_registry()
    atlas_digest = hashlib.sha256(CI.canonical_bytes(atlas)).hexdigest()
    if document["atlas_profile_registry"] != _registry_binding(
            atlas, atlas_digest):
        raise ValueError("subject/artifact registry does not bind exact Atlas")
    identity_digest = IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256
    identities, _identity_raw = IDENTITY.load_registry(
        expected_semantic_sha256=identity_digest)
    if document["identity_domain_registry"] != _registry_binding(
            identities, identity_digest):
        raise ValueError(
            "subject/artifact registry does not bind identity authority")

    subjects = _unique_index(document["subject_bindings"], "subject binding")
    actual_subjects = {
        item_id: (
            _binding_tuple(row["identity_profile"]),
            tuple(
                (parent["parent_kind"], parent["extractor_profile"])
                for parent in row["parent_extractors"]))
        for item_id, row in subjects.items()
    }
    if actual_subjects != _SUBJECT_BINDINGS:
        raise ValueError("Atlas subject identity/parent bindings changed")
    atlas_subjects = {
        row["id"]: tuple(row["parent_kinds"])
        for row in atlas["subject_kinds"]
    }
    if set(subjects) != set(atlas_subjects):
        raise ValueError("Atlas subject binding coverage is incomplete")
    for item_id, row in subjects.items():
        if tuple(parent["parent_kind"] for parent in row["parent_extractors"]) != (
                atlas_subjects[item_id]):
            raise ValueError("subject parent extractors differ from Atlas DAG")
        IDENTITY.resolve_profile(
            identities,
            object_kind=row["identity_profile"]["object_kind"],
            identity_profile=row["identity_profile"]["identity_profile"],
            equivalence_ruleset=row["identity_profile"]["equivalence_ruleset"],
            expected_registry_semantic_sha256=identity_digest)

    artifacts = _unique_index(
        document["artifact_bindings"], "artifact binding")
    actual_artifacts = {
        item_id: (
            row["artifact_class"], row["subject_kind"],
            _binding_tuple(row["identity_profile"]),
            tuple(row["data_layers"]),
            tuple(
                (
                    parent["role"], parent["artifact_profile"],
                    parent["subject_relation_profile"])
                for parent in row["parent_artifact_roles"]),
            tuple(row["endpoint_join_profiles"]),
            row["artifact_subject_binding_profile"],
            row["completeness_profile"], row["subject_remint_required"])
        for item_id, row in artifacts.items()
    }
    if actual_artifacts != _ARTIFACT_BINDINGS:
        raise ValueError("primary-artifact closure semantics changed")
    for row in artifacts.values():
        if row["subject_kind"] not in subjects:
            raise ValueError("artifact names an unknown Atlas subject kind")
        IDENTITY.resolve_profile(
            identities,
            object_kind=row["identity_profile"]["object_kind"],
            identity_profile=row["identity_profile"]["identity_profile"],
            equivalence_ruleset=row["identity_profile"]["equivalence_ruleset"],
            expected_registry_semantic_sha256=identity_digest)
        _artifact_layer_closure(artifacts, [row["id"]])

    policies = _unique_index(
        document["profile_artifact_policies"], "profile artifact policy")
    actual_policies = {
        item_id: tuple(row["required_artifact_profiles"])
        for item_id, row in policies.items()
    }
    if actual_policies != _PROFILE_ARTIFACT_POLICIES:
        raise ValueError("categorical-profile artifact policies changed")
    atlas_profiles = {
        row["id"]: row for row in atlas["categorical_profiles"]}
    if set(policies) != set(atlas_profiles):
        raise ValueError("categorical-profile artifact coverage is incomplete")
    for profile_id, roots in actual_policies.items():
        layers = _artifact_layer_closure(artifacts, roots)
        if not set(atlas_profiles[profile_id]["primary_data_layers"]).issubset(
                layers):
            raise ValueError(
                "profile artifact closure omits an Atlas primary data layer")

    defaults = _unique_index(
        document["subject_default_artifacts"], "subject default artifact")
    actual_defaults = {
        item_id: tuple(row["required_artifact_profiles"])
        for item_id, row in defaults.items()
    }
    if actual_defaults != _SUBJECT_DEFAULT_ARTIFACTS:
        raise ValueError("non-categorical artifact resolution changed")
    if document["policy_semantics"] != {
            "additional_artifacts":
                "retained_but_never_substitute_for_required_roles",
            "categorical_profiles": "exact_profile_policy",
            "core_data": "exact_applicability_subject_default",
            "core_predicates": "exact_subject_default",
            "global_nonempty_primary_artifact_rule": False,
            "proof_bundle":
                "one_intended_assurance_bundle_reference_pending_validator",
            "subject_remint_required_false":
                "no_remint_but_exact_subject_binding_still_required",
            }:
        raise ValueError("subject/artifact policy semantics changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("subject/artifact release blockers changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, require_released=False,
        expected_semantic_sha256=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("subject/artifact registry is not valid UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "subject/artifact registry semantics differ from the bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
