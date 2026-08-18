#!/usr/bin/env python3
"""Focused one-fault controls for the accepted AnyonWiki S/h contract."""

from __future__ import annotations

import copy
import tempfile
from pathlib import Path

import anyonwiki_sl2_source_semantics as SUBJECT


def _must_reject(document: dict) -> None:
    try:
        SUBJECT.validate_profile_document(document)
    except SUBJECT.AnyonWikiSL2SemanticsRejected:
        return
    raise AssertionError("mutated S/h semantics profile was accepted")


def _must_reject_repository_binding(document: dict) -> None:
    try:
        SUBJECT.validate_repository_binding(document)
    except SUBJECT.AnyonWikiSL2SemanticsRejected:
        return
    raise AssertionError("mutated accepted-decision binding was accepted")


def main() -> None:
    profile = SUBJECT.load_profile()
    SUBJECT.validate_repository_binding(profile)

    wrong_index = copy.deepcopy(profile)
    wrong_index["accepted_convention"]["source_matrix"] = (
        "S_AW[a,b]=s_EGNO[a,b]/D"
    )
    _must_reject(wrong_index)

    wrong_phase = copy.deepcopy(profile)
    wrong_phase["accepted_convention"]["theta_from_h"] = (
        "theta[a]=exp(-2*pi*i*h[a])"
    )
    _must_reject(wrong_phase)

    omitted_equation = copy.deepcopy(profile)
    omitted_equation["source_datum_validity_proposition"][
        "required_equations"
    ].remove("DUAL_FIRST_INDEX_SOURCE_BALANCING")
    _must_reject(omitted_equation)

    ambiguous_shape_name = copy.deepcopy(profile)
    equations = ambiguous_shape_name["source_datum_validity_proposition"][
        "required_equations"
    ]
    equations[equations.index("S_AW_COMPLETE_RANK_BY_RANK_MATRIX")] = (
        "S_AW_SQUARE"
    )
    _must_reject(ambiguous_shape_name)

    omitted_source_diagonalization = copy.deepcopy(profile)
    omitted_source_diagonalization["source_datum_validity_proposition"][
        "required_equations"
    ].remove(
        "S_AW_SIMULTANEOUSLY_DIAGONALIZES_ALL_LABELLED_FUSION_MATRICES"
    )
    _must_reject(omitted_source_diagonalization)

    wrong_gauss_translation = copy.deepcopy(profile)
    wrong_gauss_translation["accepted_convention"]["positive_gauss_anomaly"] = (
        "xi_minus=sum_a(d[a]^2*theta[a]^-1)/D"
    )
    _must_reject(wrong_gauss_translation)

    weaker_subject = copy.deepcopy(profile)
    weaker_subject["blind_product_reproduction_proposition"][
        "required_product_subject"
    ] = "based_ring_only"
    _must_reject(weaker_subject)

    hidden_quotient = copy.deepcopy(profile)
    hidden_quotient["comparison_quantifier"]["implicit_quotients_forbidden"].remove(
        "COMPLEX_CONJUGATION"
    )
    _must_reject(hidden_quotient)

    selected_first = copy.deepcopy(profile)
    selected_first["comparison_quantifier"]["first_match_selection_permitted"] = True
    _must_reject(selected_first)

    authority = copy.deepcopy(profile)
    authority["authority_boundaries"]["source_value_truth_authority"] = True
    _must_reject(authority)

    count_as_cap = copy.deepcopy(profile)
    count_as_cap["convention_differential"][
        "counts_are_snapshot_sentinels_not_capability_bounds"
    ] = False
    _must_reject(count_as_cap)

    evidence_reorder = copy.deepcopy(profile)
    evidence_reorder["source_evidence"][0], evidence_reorder["source_evidence"][1] = (
        evidence_reorder["source_evidence"][1],
        evidence_reorder["source_evidence"][0],
    )
    _must_reject(evidence_reorder)

    decision_drift = copy.deepcopy(profile)
    decision_drift["accepted_decision"]["sha256"] = "0" * 64
    _must_reject_repository_binding(decision_drift)

    equation_audit_drift = copy.deepcopy(profile)
    equation_audit_drift["scientific_equation_audit"]["sha256"] = "0" * 64
    _must_reject_repository_binding(equation_audit_drift)

    with tempfile.TemporaryDirectory() as directory:
        missing = Path(directory) / "missing-source-root"
        try:
            SUBJECT.validate_source_binding(profile, missing)
        except SUBJECT.AnyonWikiSL2SemanticsOperationalUnavailable as exc:
            assert not isinstance(exc, SUBJECT.AnyonWikiSL2SemanticsRejected)
        else:
            raise AssertionError("missing source root did not stay operational")

    print(
        "anyonwiki_sl2_source_semantics_test=PASS "
        "accepted_dual_first_index_corrected_fourteen_equations_distinct_propositions_"
        "complete_fibre_all_authorities_false"
    )


if __name__ == "__main__":
    main()
