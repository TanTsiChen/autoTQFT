"""Lightweight exact SP2 pair adapter for category-v2 memberships.

This module compares already adapted complete multiplicity-free memberships.
It intentionally does not import the historical 70-profile CR-1/C7 route:
the memberships retain those exact dependencies, while this downstream step
needs only deterministic identity-envelope comparison.
"""

import copy

import solver_verifier_category_v2_candidate as CATEGORY_V2


class SP2PairAdapterRejected(ValueError):
    """Two memberships cannot enter one exact SP2 pair comparison."""


def compare_complete_memberships(
        left_membership, left_evidence, right_membership, right_evidence, *,
        left_fusion_parent=None, right_fusion_parent=None):
    """Use the complete scalar/A1 SP2 invariant for one exact pair."""
    CATEGORY_V2.validate_membership_with_dependencies(
        left_membership, left_evidence, fusion_parent=left_fusion_parent)
    CATEGORY_V2.validate_membership_with_dependencies(
        right_membership, right_evidence, fusion_parent=right_fusion_parent)
    left = CATEGORY_V2.comparison_subject_from_membership(left_membership)
    right = CATEGORY_V2.comparison_subject_from_membership(right_membership)
    if (
            left["category_level"] != right["category_level"] or
            left["categorical_profile"] != right["categorical_profile"] or
            left["mathematical_ruleset"] != right["mathematical_ruleset"]):
        raise SP2PairAdapterRejected(
            "complete scalar/A1 pair changed level, profile, or ruleset")
    evidence = (
        CATEGORY_V2.membership_reference(left_membership),
        CATEGORY_V2.membership_reference(right_membership),
    )
    if not CATEGORY_V2._same_category_identity(left, right):
        disposition = "DISTINCT"
        basis = "exact_distinctness_obstruction"
        profile = "complete-sp2-identity-mismatch-obstruction@candidate-v1"
    else:
        disposition = "EQUIVALENT"
        basis = "complete_candidate_identity_invariant"
        profile = "complete-sp2-identity-invariant@candidate-v1"
    return CATEGORY_V2._assemble_pair_disposition_candidate(
        left, right, disposition=disposition, decision_basis=basis,
        assurance_profile=profile, terminal_evidence=evidence)


def category_identity(document):
    """Return a defensive copy of one adapted membership's SP2 identity."""
    CATEGORY_V2.validate_membership(document)
    return copy.deepcopy(
        document["canonical_identity"]["payload"]["category_identity"])
