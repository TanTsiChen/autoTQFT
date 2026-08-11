"""Reviewed semantic seeds for the first scalar/A1 release unit.

ADR 0043 requires humans to review a small semantic seed while every complete
profile, component, source, artifact, and occurrence inventory is derived
mechanically from it.  This document fixes the selected proposition, routes,
identity profiles, adapter stages, Runtime roles, and route-role vocabulary.
It is not one of those derived closures and grants no scientific or release
authority.

The multiplicity-free F and joint F/R identity profiles follow the exact
rulesets accepted by ADR 0042.  Their mathematical basis is documented with
the repository's scientific references rather than restated here.
scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI


SCHEMA = "scalar-a1-release-semantic-seed-manifest@v1-candidate"
MANIFEST_VERSION = (
    "autotqft-scalar-a1-release-semantic-seed@candidate-1")
MANIFEST_PREFIX = "scalar-a1-release-semantic-seed-sha256-"
MANIFEST_TAG = "autotqft-scalar-a1-release-semantic-seed@v1"
AUTHORITY = "reviewed_semantic_seed_only_no_scientific_or_release_authority"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_MANIFEST = os.path.join(
    _HERE, "scalar_a1_release_semantic_seed_manifest_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_semantic_seed_manifest_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "release_authority",
    "admission_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)

_COMMON_ROUTE_ROLES = {
    "candidate_admission_receipt": (
        "scientific-cr1-candidate-admission-receipt@v1-candidate",),
    "candidate_closure_manifest": (
        "closed-artifact-closure-manifest@v1-candidate",),
    "candidate_membership_receipt": (
        "scientific-cr1-category-membership-receipt@v1-candidate",),
    "component_registry_root": ("json-document-source@v1",),
    "identity_registry_root": ("json-document-source@v1",),
    "independent_c6_assurance": (
        "scientific-cr1-c6-assurance-composite@v1-candidate",),
    "independent_c7_replay": (
        "scientific-cr1-independent-c7-replay@v1-candidate",),
    "logical_f_presentation": (
        "atlas-f-logical-coordinate-presentation@v1",),
    "logical_n_presentation": (
        "atlas-n-logical-coordinate-presentation@v2",),
    "native_equivalence_context": (
        "atlas-native-compact-equivalence-context@v1-candidate",),
    "native_n_support": (
        "atlas-native-compact-n-support@v1-candidate",),
    "portable_environment_attestation": ("exact-runtime-attestation@v3",),
    "primary_local_validity": (
        "scientific-cr1-resolved-claim-validation@v1-candidate",),
    "production_spec_v3": ("spec@v3",),
    "runtime_contract_root": ("json-document-source@v1",),
}


class ScalarA1ReleaseSemanticSeedRejected(ValueError):
    """The reviewed scalar/A1 semantic seed failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _manifest_id(body):
    return MANIFEST_PREFIX + _sha256(CI.canonical_bytes([
        MANIFEST_TAG, body]))


def _repo_file(repo, relative):
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath((root, path)) != root:
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic-seed source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic-seed source is absent or symbolic")
    return path


def _role_rows(level):
    roles = dict(_COMMON_ROUTE_ROLES)
    if level == "R":
        roles["logical_r_presentation"] = (
            "atlas-r-logical-coordinate-presentation@v1",)
    return [{
        "role": role,
        "cardinality": 1,
        "artifact_schemas": list(roles[role]),
    } for role in sorted(roles)]


def expected_document():
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "accepted_decision_handles": ["CAT-V2-2", "SCA1-RU-A"],
        "accepted_proposition": (
            "complete-exact-one-presentation-validation-and-identity-of-"
            "multiplicity-free-f-and-joint-fr-presentations-from-the-"
            "scalar-category-and-a1-symmetry-routes@v1"),
        "accepted_routes": [{
            "route": "a1_symmetry",
            "coordinate_lane": "symmetry",
            "category_levels": ["F", "R"],
        }, {
            "route": "scalar_category",
            "coordinate_lane": "category",
            "category_levels": ["F", "R"],
        }],
        "accepted_identity_profiles": [{
            "category_level": "F",
            "categorical_profile": "fusion-category@v1",
            "identity_profile": (
                "complete-scalar-fusion-category-mathematical-identity@v1"),
            "equivalence_ruleset": "equivalence@v1",
            "exact_f_parent_required": False,
        }, {
            "category_level": "R",
            "categorical_profile": "braided-fusion-category@v1",
            "identity_profile": (
                "complete-scalar-braided-category-mathematical-identity@v1"),
            "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
            "exact_f_parent_required": True,
        }],
        "complete_n_eligibility": {
            "complete_exact_fusion_tensor_required": True,
            "multiplicity_free_predicate": (
                "for-every-ordered-triple-n_ab_c-is-zero-or-one"),
            "route_label_is_not_eligibility_evidence": True,
            "rank_or_resource_threshold_selected": False,
        },
        "accepted_adapter_chain": [{
            "stage": "route-membership-and-assurance",
            "module": (
                "solver_verifier_category_v2_release_scalar_a1_direct_"
                "adapter"),
            "callable": "adapt_membership_chain",
        }, {
            "stage": "pair-and-partition-assurance-qualification",
            "module": (
                "solver_verifier_category_v2_release_qualification_direct_"
                "adapter"),
            "callable": "qualify_partition_candidate",
        }, {
            "stage": "selected-proposal-origin-support",
            "module": (
                "solver_verifier_category_v2_release_origin_support_direct_"
                "adapter"),
            "callable": "assemble_partition_origin_support_candidate",
        }],
        "accepted_profile_root": (
            "scientific-category-release-partition-origin-support-"
            "qualification@v1-candidate"),
        "qualification_runtime_profile": (
            "atlas-category-release-qualification-runtime@v1-candidate"),
        "selected_component": {
            "role": "atlas_profile_registry_validator",
            "scope": (
                "closed_artifact_scalar_a1_release_origin_support_"
                "projection"),
        },
        "direct_runtime_contract_schema": (
            "scalar-a1-release-runtime-contract@v1-candidate"),
        "direct_runtime_root_roles": [
            "callback_binding_root",
            "component_registry_root",
            "component_root",
            "effective_component_root",
            "identity_registry_root",
            "profile_registry_root",
            "repository_byte_envelope_root",
            "runtime_contract_root",
            "runtime_contract_semantic_root",
            "semantic_seed_manifest_root",
        ],
        "route_manifest_root_roles": [
            "component_registry_root",
            "identity_registry_root",
            "runtime_contract_root",
        ],
        "release_role_requirements": [{
            "category_level": "F",
            "roles": _role_rows("F"),
        }, {
            "category_level": "R",
            "roles": _role_rows("R"),
        }],
        "required_mechanical_closures": [
            "artifact-and-typed-occurrence-closure",
            "authority-acceptance-graph",
            "exact-source-byte-closure",
            "execution-influence-graph",
        ],
        "deferred_claim_classes": [
            "census-or-domain-exhaustion",
            "current-scope-or-product-uniqueness",
            "external-database-union",
            "general-matrix-category-identity",
            "genesis",
            "global-future-database-uniqueness",
            "literature-or-novelty-closure",
            "matrix-product-membership",
            "refinement-child-or-compatible-unitarity",
            "solution-family-global-quotient",
            "symmetry-family-coverage",
            "writer-or-current-view",
        ],
        "human_semantic_seed_inventory_complete": True,
        "mechanical_closures_established": False,
        "immutable_roots_established": False,
        "fresh_release_replay_established": False,
        "activation_blockers": [
            "derive_and_independently_reconstruct_all_four_closures",
            "implement_direct_qualification_runtime_and_successor_adapters",
            "bind_portable_package_and_out_of_package_trust_record",
            "perform_fresh_release_replay_and_human_immutable_activation",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "manifest_version": MANIFEST_VERSION,
        "manifest_id": _manifest_id(body),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic seed has no released authority")
    try:
        schema = _load_schema(repo)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic seed failed its exact schema") from exc
    if document != expected_document():
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic seed differs from the reviewed proposition")
    return document


def load_manifest(
        path=DEFAULT_MANIFEST, *, expected_manifest_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic seed is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic seed bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_manifest_id is not None and
            document["manifest_id"] != expected_manifest_id):
        raise ScalarA1ReleaseSemanticSeedRejected(
            "semantic seed differs from its binding")
    return document, raw


def semantic_sha256(path=DEFAULT_MANIFEST):
    document, _raw = load_manifest(path)
    return _sha256(CI.canonical_bytes(document))
