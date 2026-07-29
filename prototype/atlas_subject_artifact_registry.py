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
    "6435f4ff38002851a9342bc276791d0dcdbe8ec71488c603292061852e9db9c9")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_subject_artifact_registry_v1_proposal.schema.json")

_OPEN_REQUIREMENTS = (
    "artifact_endpoint_and_join_policy_enforcement",
    "claim_record_artifact_instance_coverage_and_coalescence_enforcement",
    "claim_record_connected_additional_artifact_enforcement",
    "claim_record_registry_policy_enforcement",
    "complete_scalar_and_matrix_primary_artifact_validators",
    "compatible_unitary_effective_root_runtime_enforcement",
    "content_bound_artifact_relation_validator_registry",
    "content_bound_edge_key_and_witness_validators",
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
    "scientific_edge_key": (
        ("scientific_edge_key", "scientific-edge-key-body@v1",
         "exact-edge-profile-key-endpoints-and-context-equality@v1"), ()),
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
    "scientific_edge_witness": (
        "profile_witness", "scientific_edge_key",
        ("atlas_edge_witness_artifact", "scientific-edge-witness-body@v1",
         "exact-edge-witness-body-equality@v1"),
        ("construction_relation_lineage",), (), (),
        "artifact-body-binds-exact-subject-envelope@v1",
        "complete-profile-specific-edge-replay-closure@v1", False),
}

_LOCAL_PROFILE_ARTIFACT_ROLES = {
    "balanced_braided_fusion_category": (
        ("subject_coordinates", "balanced_coordinates",
         "all_exact_values"),),
    "braided_fusion_category": (
        ("subject_coordinates", "r_coordinates", "all_exact_values"),),
    "compatible_unitary_ribbon_category": (
        ("subject_coordinates", "balanced_coordinates", "all_exact_values"),
        ("compatible_unitary_witness", "compatible_unitary_metric",
         "proved_true_only")),
    "fusion_category": (
        ("subject_coordinates", "f_coordinates", "all_exact_values"),),
    "modular_category": (
        ("subject_coordinates", "balanced_coordinates",
         "all_exact_values"),),
    "pivotal_fusion_category": (
        ("subject_coordinates", "pivotal_coordinates",
         "all_exact_values"),),
    "ribbon_fusion_category": (
        ("subject_coordinates", "balanced_coordinates",
         "all_exact_values"),),
    "spherical_fusion_category": (
        ("subject_coordinates", "pivotal_coordinates",
         "all_exact_values"),),
    "unitary_modular_tensor_category": (
        ("subject_coordinates", "balanced_coordinates",
         "all_exact_values"),),
}

_SUBJECT_DEFAULT_ARTIFACTS = {
    "balanced_child": ("balanced_coordinates",),
    "based_ring": ("n_coordinates",),
    "braided_parent": ("r_coordinates",),
    "construction_presentation": (),
    "fusion_parent": ("f_coordinates",),
    "pivotal_child": ("pivotal_coordinates",),
    "ribbon_child": ("balanced_coordinates",),
    "scientific_edge_key": ("scientific_edge_witness",),
    "spherical_child": ("pivotal_coordinates",),
    "theorem_domain": (),
}

_POLICY_SEMANTICS = {
    "additional_artifacts":
        "zero_or_more_registered_content_bound_connected_never_substitute_for_required_roles",
    "canonical_duplicate_artifact_reference": "reject",
    "categorical_profiles":
        "value_scoped_local_roles_plus_mechanically_compiled_effective_roles",
    "coalescence":
        "obligations_only_same_role_profile_exact_subject_and_validated_relation_endpoints",
    "core_data": "exact_applicability_subject_default",
    "core_predicates": "exact_subject_default",
    "edge_propositions":
        "exact_edge_key_subject_requires_registered_edge_witness",
    "distinct_artifact_instances":
        "retain_all_and_validate_all_no_arbitrary_selection",
    "global_nonempty_primary_artifact_rule": False,
    "positive_witness_absence":
        "nonterminal_never_proves_negative",
    "proof_bundle":
        "one_exact_accounted_assurance_bundle_reference_per_record_proposal_validated_release_deferred",
    "required_role_instance_cardinality": {
        "minimum_validated_instances": 1,
        "maximum_validated_instances": None,
    },
    "required_role_instance_key":
        "role_profile_exact_subject_and_validated_relation_endpoints",
    "required_role_value_applicability":
        "all_exact_values_or_explicit_true_only_or_false_only",
    "subject_remint_required_false":
        "no_remint_but_exact_subject_binding_still_required",
    "witness_parent_does_not_substitute_subject_coordinates": True,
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


def _artifact_profile_closure(artifacts, root):
    """Return every artifact profile structurally required below one root."""
    result = set()

    def visit(item_id):
        if item_id not in artifacts:
            raise ValueError("unknown artifact dependency " + item_id)
        if item_id in result:
            return
        result.add(item_id)
        for parent in artifacts[item_id]["parent_artifact_roles"]:
            visit(parent["artifact_profile"])

    visit(root)
    return result


def _role_specs(row, field):
    return tuple(
        (
            role["role"], role["artifact_profile"],
            role["value_applicability"])
        for role in row[field])


def _applicable_values(value_applicability):
    if value_applicability == "all_exact_values":
        return frozenset((False, True))
    if value_applicability == "proved_false_only":
        return frozenset((False,))
    if value_applicability == "proved_true_only":
        return frozenset((True,))
    raise ValueError("unknown artifact-role value applicability")


def _value_applicability(values):
    if values == frozenset((False, True)):
        return "all_exact_values"
    if values == frozenset((False,)):
        return "proved_false_only"
    if values == frozenset((True,)):
        return "proved_true_only"
    raise ValueError("artifact role has empty value applicability")


def _compiled_effective_artifact_roles(
        profile_id, policies, atlas_profiles, artifacts):
    """Compile inherited obligations, then remove covered coordinate roots.

    Coalescence here is only over registry-level obligation types.  Runtime
    coalescence additionally requires exact subject and relation endpoints.
    A profile witness never replaces the independent coordinate anchor merely
    because its artifact closure references those coordinates.
    """
    visiting = set()
    visited = set()
    obligations = {}

    def visit(item_id):
        if item_id in visiting:
            raise ValueError("categorical-profile artifact-policy cycle")
        if item_id in visited:
            return
        if item_id not in policies or item_id not in atlas_profiles:
            raise ValueError("unknown categorical-profile artifact policy")
        visiting.add(item_id)
        for role, artifact_profile, applicability in _role_specs(
                policies[item_id], "local_required_artifact_roles"):
            key = (role, artifact_profile)
            obligations[key] = obligations.get(key, frozenset()).union(
                _applicable_values(applicability))
        for parent in atlas_profiles[item_id]["parent_requirements"]:
            visit(parent["profile"])
        visiting.remove(item_id)
        visited.add(item_id)

    visit(profile_id)
    retained = []
    for (role, artifact_profile), applicable_values in obligations.items():
        artifact = artifacts.get(artifact_profile)
        if artifact is None:
            raise ValueError("artifact role names an unknown profile")
        if role != "subject_coordinates":
            if artifact["artifact_class"] != "profile_witness":
                raise ValueError("non-coordinate role is not a profile witness")
            retained.append((
                role, artifact_profile,
                _value_applicability(applicable_values)))
            continue
        if artifact["artifact_class"] != "coordinate":
            raise ValueError("subject coordinate role is not coordinate data")
        covered = any(
            other_role == "subject_coordinates" and
            other_profile != artifact_profile and
            other_values.issuperset(applicable_values) and
            artifacts[other_profile]["artifact_class"] == "coordinate" and
            artifact_profile in _artifact_profile_closure(
                artifacts, other_profile)
            for (other_role, other_profile), other_values
            in obligations.items())
        if not covered:
            retained.append((
                role, artifact_profile,
                _value_applicability(applicable_values)))
    return tuple(sorted(
        retained, key=lambda item: (item[1], item[0], item[2])))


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
    actual_local_roles = {
        item_id: _role_specs(row, "local_required_artifact_roles")
        for item_id, row in policies.items()
    }
    if actual_local_roles != _LOCAL_PROFILE_ARTIFACT_ROLES:
        raise ValueError("categorical-profile local artifact roles changed")
    atlas_profiles = {
        row["id"]: row for row in atlas["categorical_profiles"]}
    if set(policies) != set(atlas_profiles):
        raise ValueError("categorical-profile artifact coverage is incomplete")
    for profile_id, row in policies.items():
        local_roles = _role_specs(row, "local_required_artifact_roles")
        local_coordinate_profiles = tuple(
            artifact_profile
            for role, artifact_profile, applicability in local_roles
            if role == "subject_coordinates")
        if any(
                role == "subject_coordinates" and
                applicability != "all_exact_values"
                for role, _artifact_profile, applicability in local_roles):
            raise ValueError(
                "subject coordinate anchor is not required for every value")
        expected_coordinate_profiles = _SUBJECT_DEFAULT_ARTIFACTS[
            atlas_profiles[profile_id]["subject_kind"]]
        if local_coordinate_profiles != expected_coordinate_profiles:
            raise ValueError(
                "categorical profile lost its exact subject-coordinate anchor")
        expected_effective = _compiled_effective_artifact_roles(
            profile_id, policies, atlas_profiles, artifacts)
        actual_effective = _role_specs(
            row, "effective_required_artifact_roles")
        if actual_effective != expected_effective:
            raise ValueError(
                "effective artifact roles differ from compiled profile closure")
        profile_subject_kind = atlas_profiles[profile_id]["subject_kind"]
        direct_parent_kinds = {
            parent["parent_kind"]
            for parent in subjects[profile_subject_kind]["parent_extractors"]}
        for _role, artifact_profile, _applicability in actual_effective:
            artifact_subject_kind = artifacts[artifact_profile]["subject_kind"]
            if (
                    artifact_subject_kind != profile_subject_kind and
                    artifact_subject_kind not in direct_parent_kinds):
                raise ValueError(
                    "effective artifact subject is not exact subject or direct parent")
        roots = tuple(
            artifact_profile
            for _role, artifact_profile, _applicability in actual_effective)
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
    if document["policy_semantics"] != _POLICY_SEMANTICS:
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


def effective_profile_artifact_roles_for_value(
        document, profile_id, exact_value):
    """Return the effective required roles applicable to one proved value."""
    if not isinstance(exact_value, bool):
        raise ValueError("categorical-profile artifact roles require Boolean value")
    validate_registry(document)
    policies = _unique_index(
        document["profile_artifact_policies"], "profile artifact policy")
    if profile_id not in policies:
        raise ValueError("unknown categorical-profile artifact policy")
    return tuple(
        (role, artifact_profile)
        for role, artifact_profile, applicability in _role_specs(
            policies[profile_id], "effective_required_artifact_roles")
        if exact_value in _applicable_values(applicability))


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
