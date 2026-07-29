"""Validate the proposal-only successor Modular Category Atlas profiles.

This registry is the first executable boundary for ADRs 0025--0027.  It
records open-world semantics, exact subject levels, the parent/profile DAG,
the same-child UMTC conjunction, and the frozen Stage-I core vocabulary.  It
does not verify a category, issue a scientific verdict, write ``kb/``, or
activate a product ruleset.  The historical ``kb/registry/profiles.json`` is
append-only and is deliberately not modified by this proposal.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI


SCHEMA = "atlas-profile-registry@v1"
AUTHORITY = "profile_semantics_only_no_verdict_no_writer"
PROFILE_SET = "stage-i-modular-category-atlas@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_profile_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_profile_registry_v1_proposal.schema.json")

_FACETS = (
    "categorical_profile",
    "intrinsic_predicate",
    "construction_lineage",
    "categorical_relation",
    "theorem_or_census_domain",
    "epistemic_and_provenance_state",
)

_SUBJECT_PARENTS = {
    "based_ring": (),
    "fusion_parent": ("based_ring",),
    "braided_parent": ("fusion_parent",),
    "pivotal_child": ("fusion_parent",),
    "spherical_child": ("pivotal_child",),
    "balanced_child": ("braided_parent",),
    "ribbon_child": ("balanced_child", "spherical_child"),
    "construction_presentation": (),
    "scientific_edge_key": (),
    "theorem_domain": (),
}

# The balanced-to-pivotal lineage convention is inherited from the exact
# verifier contract, not re-derived by this proposal registry.
# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
# The positive fusion-space metric profile follows the independently checked
# basis-independent criterion used by the verifier.
# scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955
_PROFILE_SPECS = {
    "fusion_category": {
        "subject_kind": "fusion_parent",
        "parents": (),
        "composition": "base_profile",
        "display_aliases": (),
        "primary_data_layers": ("fusion_tensor_n", "associator_f"),
        "local_obligations": (
            "complete_exact_n_f_presentation",
            "exact_based_ring_axioms",
            "exact_associator_block_invertibility",
            "exact_pentagon",
            "exact_rigidity",
        ),
    },
    "braided_fusion_category": {
        "subject_kind": "braided_parent",
        "parents": (("fusion_category", "exact_parent"),),
        "composition": "refinement_profile",
        "display_aliases": (),
        "primary_data_layers": ("braiding_r",),
        "local_obligations": (
            "complete_exact_r_presentation",
            "exact_hexagons",
            "exact_muger_center",
        ),
    },
    "pivotal_fusion_category": {
        "subject_kind": "pivotal_child",
        "parents": (("fusion_category", "exact_parent"),),
        "composition": "refinement_profile",
        "display_aliases": (),
        "primary_data_layers": ("pivotal_j",),
        "local_obligations": (
            "complete_exact_pivotal_child",
            "exact_pivotal_coherence",
        ),
    },
    "spherical_fusion_category": {
        "subject_kind": "spherical_child",
        "parents": (("pivotal_fusion_category", "exact_parent"),),
        "composition": "refinement_profile",
        "display_aliases": (),
        "primary_data_layers": (),
        "local_obligations": ("exact_spherical_trace_equality",),
    },
    "balanced_braided_fusion_category": {
        "subject_kind": "balanced_child",
        "parents": (("braided_fusion_category", "exact_parent"),),
        "composition": "refinement_profile",
        "display_aliases": (),
        "primary_data_layers": ("twist_theta",),
        "local_obligations": (
            "complete_exact_balanced_child",
            "exact_balancing_coherence",
            "exact_drinfeld_induced_pivotal_lineage",
        ),
    },
    "ribbon_fusion_category": {
        "subject_kind": "ribbon_child",
        "parents": (
            ("balanced_braided_fusion_category", "exact_parent"),
            ("spherical_fusion_category", "exact_parent"),
        ),
        "composition": "refinement_profile",
        "display_aliases": (),
        "primary_data_layers": (),
        "local_obligations": (
            "exact_ribbon_dual_compatibility",
            "exact_ribbon_spherical_agreement",
        ),
    },
    "modular_category": {
        "subject_kind": "ribbon_child",
        "parents": (("ribbon_fusion_category", "same_exact_subject"),),
        "composition": "same_subject_extension",
        "display_aliases": (),
        "primary_data_layers": (),
        "local_obligations": (
            "exact_braiding_nondegeneracy",
            "exact_modular_identities",
        ),
    },
    "compatible_unitary_ribbon_category": {
        "subject_kind": "ribbon_child",
        "parents": (("ribbon_fusion_category", "same_exact_subject"),),
        "composition": "same_subject_extension",
        "display_aliases": (),
        "primary_data_layers": ("positive_dagger_metric",),
        "local_obligations": (
            "complete_positive_parent_metric_witness",
            "exact_child_compatible_unitarity",
        ),
    },
    "unitary_modular_tensor_category": {
        "subject_kind": "ribbon_child",
        "parents": (
            ("compatible_unitary_ribbon_category", "same_exact_subject"),
            ("modular_category", "same_exact_subject"),
        ),
        "composition": "same_subject_conjunction",
        "display_aliases": ("UMTC",),
        "primary_data_layers": (),
        "local_obligations": ("exact_same_child_profile_join",),
    },
}

_CORE_PREDICATES = {
    "all_simples_self_dual": ("based_ring", ()),
    "commutative_grothendieck_ring": ("based_ring", ()),
    "integral": ("fusion_parent", ("fusion_category",)),
    "pointed": ("fusion_parent", ("fusion_category",)),
    "pseudo_unitary": ("fusion_parent", ("fusion_category",)),
    "weakly_integral": ("fusion_parent", ("fusion_category",)),
}

_CORE_DATA = {
    "based_ring_identity": (
        (("based_ring", ()),), "canonical-based-ring-reference@v1"),
    "duality_map": (
        (("based_ring", ()),), "complete-simple-permutation@v1"),
    "exact_gauss_sums": (
        (("ribbon_child", ("modular_category",)),),
        "exact-gauss-sum-pair@v1"),
    "fp_global_dimension": (
        (("fusion_parent", ("fusion_category",)),),
        "exact-positive-real-algebraic-number@v1"),
    "global_dimension": (
        (("fusion_parent", ("fusion_category",)),),
        "exact-global-dimension-with-squared-norm-replay@v1"),
    "invertible_simple_inventory": (
        (("fusion_parent", ("fusion_category",)),),
        "complete-invertible-simple-inventory@v1"),
    "modular_data": (
        (("ribbon_child", ("modular_category",)),),
        "exact-convention-bound-modular-data@v1"),
    "muger_center_kind": (
        (("braided_parent", ("braided_fusion_category",)),),
        "muger-center-kind@v1"),
    "muger_center_simple_objects": (
        (("braided_parent", ("braided_fusion_category",)),),
        "complete-simple-object-set@v1"),
    "multiplicative_central_charge": (
        (("ribbon_child", ("modular_category",)),),
        "exact-root-of-unity@v1"),
    "order_two_twist_minus_one_invertible_simple_objects": (
        (("ribbon_child", ("ribbon_fusion_category",)),),
        "complete-simple-object-set@v1"),
    "order_two_twist_plus_one_invertible_simple_objects": (
        (("ribbon_child", ("ribbon_fusion_category",)),),
        "complete-simple-object-set@v1"),
    "rank": ((("based_ring", ()),), "positive-integer@v1"),
    "ribbon_twist_by_simple": (
        (("ribbon_child", ("ribbon_fusion_category",)),),
        "complete-exact-root-of-unity-simple-map@v1"),
    "simple_categorical_dimensions": (
        (
            ("ribbon_child", ("ribbon_fusion_category",)),
            ("spherical_child", ("spherical_fusion_category",)),
        ),
        "complete-exact-simple-map@v1"),
    "simple_fp_dimensions": (
        (("fusion_parent", ("fusion_category",)),),
        "complete-exact-positive-real-simple-map@v1"),
    "topological_central_charge_mod_8": (
        (("ribbon_child", ("modular_category",)),),
        "exact-rational-mod-8-after-phase-identification@v1"),
}

_EDGE_PROPOSITIONS = {
    "registered_positive_scientific_edge": (
        "scientific_edge_key",
        "role-typed-positive-edge-result@v1",
        "failed_rejected_unresolved_or_absent_edges_are_not_negative_claims",
    ),
}


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _unique_index(rows, label):
    index = {}
    for row in rows:
        item_id = row["id"]
        if item_id in index:
            raise ValueError("duplicate %s %s" % (label, item_id))
        index[item_id] = row
    if list(index) != sorted(index):
        raise ValueError("%s rows are not ordered by id" % label)
    return index


def _acyclic(index, parent_ids, label):
    state = {}

    def visit(item_id):
        if item_id not in index:
            raise ValueError("unknown %s %s" % (label, item_id))
        if state.get(item_id) == "visiting":
            raise ValueError("cyclic %s ancestry at %s" % (label, item_id))
        if state.get(item_id) == "done":
            return
        state[item_id] = "visiting"
        for parent in parent_ids(index[item_id]):
            visit(parent)
        state[item_id] = "done"

    for item_id in index:
        visit(item_id)


def _parent_pairs(profile):
    return tuple(
        (row["profile"], row["subject_binding"])
        for row in profile["parent_requirements"])


def validate_registry(document, *, require_released=False):
    """Validate structure and the accepted MC-1 through MC-3 semantics."""
    jsonschema.Draft202012Validator(_load_schema()).validate(document)
    if (
            document["schema"] != SCHEMA or
            document["authority"] != AUTHORITY or
            document["profile_set"] != PROFILE_SET):
        raise ValueError("unsupported atlas profile registry authority")
    if document["activation"] != "proposal-only":
        raise ValueError(
            "the proposal atlas schema cannot acquire released authority")
    if require_released:
        raise ValueError("proposal atlas registry has no product authority")
    if tuple(document["facets"]) != _FACETS:
        raise ValueError("atlas facets differ from ADR 0025")
    if document["open_world_semantics"] != {
            "absence": "unknown_not_false",
            "closed_world": "released_theorem_or_census_domain_only",
            "negative_claim": "affirmative_exact_evidence_required",
            "novelty": "separate_scoped_evidence_claim",
            "overlap": "facets_and_named_families_may_overlap",
            }:
        raise ValueError("atlas open-world semantics differ from ADR 0025")

    subjects = _unique_index(document["subject_kinds"], "subject kind")
    if {
            key: tuple(row["parent_kinds"])
            for key, row in subjects.items()} != _SUBJECT_PARENTS:
        raise ValueError("atlas subject hierarchy differs from accepted scope")
    _acyclic(subjects, lambda row: row["parent_kinds"], "subject kind")

    profiles = _unique_index(
        document["categorical_profiles"], "categorical profile")
    if set(profiles) != set(_PROFILE_SPECS):
        raise ValueError("atlas categorical profile set is incomplete")
    _acyclic(
        profiles,
        lambda row: [
            parent["profile"] for parent in row["parent_requirements"]],
        "categorical profile")
    for profile_id, expected in _PROFILE_SPECS.items():
        profile = profiles[profile_id]
        actual = {
            "subject_kind": profile["subject_kind"],
            "parents": _parent_pairs(profile),
            "composition": profile["composition"],
            "display_aliases": tuple(profile["display_aliases"]),
            "primary_data_layers": tuple(profile["primary_data_layers"]),
            "local_obligations": tuple(profile["local_obligations"]),
        }
        if actual != expected:
            raise ValueError(
                "categorical profile %s differs from accepted semantics" %
                profile_id)
        for parent in profile["parent_requirements"]:
            parent_subject = profiles[parent["profile"]]["subject_kind"]
            binding = parent["subject_binding"]
            if binding == "same_exact_subject":
                if parent_subject != profile["subject_kind"]:
                    raise ValueError(
                        "same-subject profile parent changes subject kind")
            elif parent_subject not in subjects[
                    profile["subject_kind"]]["parent_kinds"]:
                raise ValueError(
                    "exact-parent profile binding is not a direct subject parent")

    umtc = profiles["unitary_modular_tensor_category"]
    if (
            umtc["display_aliases"] != ["UMTC"] or
            {row["profile"] for row in umtc["parent_requirements"]} != {
                "modular_category",
                "compatible_unitary_ribbon_category",
            } or
            any(
                row["subject_binding"] != "same_exact_subject"
                for row in umtc["parent_requirements"])):
        raise ValueError("UMTC is not the exact same-child conjunction")
    if "pseudo_unitary" in CI.canonical_json(umtc):
        raise ValueError("pseudo-unitarity cannot establish the UMTC join")

    predicates = _unique_index(
        document["core_predicates"], "core predicate")
    if {
            key: (
                row["subject_kind"],
                tuple(row["requires_profiles"]),
            )
            for key, row in predicates.items()} != _CORE_PREDICATES:
        raise ValueError("Stage-I core predicate vocabulary is incomplete")
    for row in predicates.values():
        if (
                row["value_profile"] != "proved-boolean@v1" or
                row["false_semantics"] != "affirmative_exact_negation"):
            raise ValueError("core predicate collapses absence into false")

    core_data = _unique_index(document["core_data"], "core data")
    actual_data = {
        key: (
            tuple(
                (
                    applicability["subject_kind"],
                    tuple(applicability["requires_profiles"]),
                )
                for applicability in row["applicabilities"]),
            row["value_profile"])
        for key, row in core_data.items()
    }
    if actual_data != _CORE_DATA:
        raise ValueError("Stage-I core data vocabulary is incomplete")
    for row in core_data.values():
        for applicability in row["applicabilities"]:
            if applicability["subject_kind"] not in subjects:
                raise ValueError("core data names an unknown subject kind")
            unknown = set(applicability["requires_profiles"]) - set(profiles)
            if unknown:
                raise ValueError(
                    "core data names unknown profiles %s" % sorted(unknown))

    edge_propositions = _unique_index(
        document["edge_propositions"], "edge proposition")
    actual_edges = {
        key: (
            row["subject_kind"], row["value_profile"],
            row["nonpositive_semantics"])
        for key, row in edge_propositions.items()
    }
    if actual_edges != _EDGE_PROPOSITIONS:
        raise ValueError(
            "Stage-I typed-edge proposition vocabulary is incomplete")
    if any(row["subject_kind"] not in subjects
           for row in edge_propositions.values()):
        raise ValueError("edge proposition names an unknown subject kind")

    CI.canonical_bytes(document)
    return document


def load_registry(path=DEFAULT_REGISTRY, *, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("atlas profile registry is not valid UTF-8") from exc
    validate_registry(document, require_released=require_released)
    return document, raw


def registry_sha256(path=DEFAULT_REGISTRY):
    _document, raw = load_registry(path)
    return hashlib.sha256(raw).hexdigest()
