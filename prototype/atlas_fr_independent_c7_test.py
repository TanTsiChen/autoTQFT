"""Scientific and adversarial controls for independent complete C7 replay."""

import copy
from fractions import Fraction
import os

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_f_primary_artifact_test as F_TEST
import atlas_f_scalar_subject as F_PRIMARY
import atlas_f_scalar_subject_test as F_SUBJECT_TEST
import atlas_fr_context_subject as CONTEXT_PRIMARY
import atlas_fr_independent_c7 as INDEPENDENT
import atlas_fr_receipt_backed_subject as RECEIPT_PRIMARY
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_r_primary_artifact_test as R_TEST
import atlas_r_scalar_subject as R_PRIMARY
import atlas_r_scalar_subject_test as R_SUBJECT_TEST
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, IndexError, KeyError):
        return
    raise AssertionError("invalid independent C7 behavior accepted: " + label)


def _rank_one_f():
    parent, parent_proposition = F_TEST._pointed_n(1)
    _document, decoding, proposition = F_SUBJECT_TEST._proposition(
        parent, parent_proposition, [])
    subject = F_PRIMARY.semantic_subject_from_proposition(proposition)
    return decoding["logical_presentation"], subject


def _r_logical(f_logical, entries):
    _document, decoding = R_SUBJECT_TEST._r_presentation(
        f_logical, entries)
    return decoding["logical_presentation"]


def _semion():
    f_logical, f_proposition = R_TEST._pointed_f(
        2, lambda _a, _b, _c: R_TEST._rat(-1))
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    logical = _r_logical(
        f_logical,
        R_TEST._pointed_r_entries(
            2, lambda _a, _b: positive_i))
    proposition = R_ARTIFACT.build_validity_proposition(
        logical, f_proposition)
    subject = R_PRIMARY.semantic_subject_from_proposition(proposition)
    return logical, subject


def _z3_source():
    f_logical, f_proposition = R_TEST._pointed_f(
        3, lambda _a, _b, _c: R_TEST._rat(1))
    logical = _r_logical(
        f_logical,
        R_TEST._pointed_r_entries(
            3, lambda _a, _b: R_TEST._rat(1)))
    proposition = R_ARTIFACT.build_validity_proposition(
        logical, f_proposition)
    subject = R_PRIMARY.semantic_subject_from_proposition(proposition)
    return logical, subject


def _z3_gauged():
    def cochain(a, b):
        if a == 0 or b == 0:
            return Fraction(1)
        return Fraction(2) if (a, b) == (1, 2) else Fraction(1)

    def gauged_f(a, b, c):
        return R_TEST._rat(
            cochain(a, b) * cochain((a + b) % 3, c) /
            (cochain(b, c) * cochain(a, (b + c) % 3)))

    def gauged_r(a, b):
        return R_TEST._rat(cochain(a, b) / cochain(b, a))

    f_logical, _f_proposition = R_TEST._pointed_f(3, gauged_f)
    return _r_logical(
        f_logical, R_TEST._pointed_r_entries(3, gauged_r))


def _z3_relabeled():
    names = {0: "unit", 1: "right", 2: "left"}
    n_logical, _n_proposition = F_SUBJECT_TEST._pointed_n_presentation(
        3, [2, 0, 1], names)
    f_entries = F_SUBJECT_TEST._pointed_entries_named(
        3, names, lambda _a, _b, _c: F_TEST._rat(1))
    f_document = F_TEST._compact_blob(n_logical, f_entries)
    f_logical = F_ARTIFACT.decode_f_blob(
        CI.canonical_bytes(f_document))["logical_presentation"]
    return _r_logical(
        f_logical,
        R_SUBJECT_TEST._named_r_entries(
            3, names, lambda _a, _b: R_TEST._rat(1)))


def _poison_primary_c7():
    def fatal(*_args, **_kwargs):
        raise AssertionError("independent replay invoked primary C7")

    targets = (
        (F_PRIMARY, "_run_kernel"),
        (R_PRIMARY, "_run_kernel"),
        (CONTEXT_PRIMARY, "_run_kernel"),
        (RECEIPT_PRIMARY, "_run_kernel"),
    )
    saved = [(module, name, getattr(module, name)) for module, name in targets]
    for module, name, _old in saved:
        setattr(module, name, fatal)
    return saved


def _restore(saved):
    for module, name, old in saved:
        setattr(module, name, old)


def main():
    rank_one_logical, rank_one_subject = _rank_one_f()
    semion_logical, semion_subject = _semion()
    z3_logical, z3_subject = _z3_source()
    z3_gauged = _z3_gauged()
    z3_relabeled = _z3_relabeled()

    driver = open(INDEPENDENT.JULIA_DRIVER, encoding="utf-8").read()
    for prohibited in (
            "Spine.jl", "GaugeClasses.jl", "CanonicalGaugeLattice.jl",
            "atlas_fr_receipt_backed_subject_driver.jl"):
        assert prohibited not in driver

    saved = _poison_primary_c7()
    try:
        rank_one = INDEPENDENT.replay_category_identity(
            rank_one_logical, rank_one_subject, level="F")
        assert rank_one["body"]["scalar_f_coordinate_count"] == 0
        assert rank_one["body"]["complete_minimizer_fibre"] is True
        assert rank_one["body"]["complete_sp2_envelope_agreement"] is True

        semion = INDEPENDENT.replay_category_identity(
            semion_logical, semion_subject, level="R")
        assert semion["body"]["scalar_f_coordinate_count"] == 1
        assert semion["body"]["scalar_r_coordinate_count"] == 1
        assert semion["body"]["canonical_joint_fr_orbit_signature"]

        z3 = INDEPENDENT.replay_category_identity(
            z3_logical, z3_subject, level="R")
        assert z3["body"]["based_ring_automorphism_order"] == 2
        assert len(z3["body"]["canonical_to_source_minimizers"]) == 2
        assert len(z3["body"]["all_f_signature_candidates"]) == 2
        assert len(z3["body"]["all_joint_fr_signature_candidates"]) == 2

        gauged = INDEPENDENT.replay_category_identity(
            z3_gauged, z3_subject, level="R")
        relabeled = INDEPENDENT.replay_category_identity(
            z3_relabeled, z3_subject, level="R")
        assert CI.compare_identity_for_write(
            gauged["body"]["independent_semantic_subject"], z3_subject)
        assert CI.compare_identity_for_write(
            relabeled["body"]["independent_semantic_subject"], z3_subject)
    finally:
        _restore(saved)

    # A sampled minimizer fibre is not a legal performance optimization.
    original_canonicalizer = INDEPENDENT._canonical_ring_and_minimizers

    def partial_fibre(*args, **kwargs):
        payload, minimizers = original_canonicalizer(*args, **kwargs)
        return payload, minimizers[:1]

    INDEPENDENT._canonical_ring_and_minimizers = partial_fibre
    try:
        rejects(
            lambda: INDEPENDENT.replay_category_identity(
                z3_logical, z3_subject, level="R"),
            "partial Aut(N) minimizer fibre")
    finally:
        INDEPENDENT._canonical_ring_and_minimizers = original_canonicalizer

    # A finite-index sublattice cannot stand in for the complete character
    # lattice, even if it would produce some gauge-invariant monomials.
    original_kernel = (
        INDEPENDENT.GAUGE_INCREMENTAL.canonical_saturated_left_kernel)

    def nonsaturated(matrix, *, observer=None):
        basis = original_kernel(matrix, observer=observer)
        if basis:
            basis = copy.deepcopy(basis)
            basis[0] = [2 * value for value in basis[0]]
        return basis

    INDEPENDENT.GAUGE_INCREMENTAL.canonical_saturated_left_kernel = (
        nonsaturated)
    try:
        rejects(
            lambda: INDEPENDENT.replay_category_identity(
                semion_logical, semion_subject, level="R"),
            "nonsaturated character sublattice")
    finally:
        INDEPENDENT.GAUGE_INCREMENTAL.canonical_saturated_left_kernel = (
            original_kernel)

    # A complete matrix presentation never enters the scalar theorem lane.
    matrix_f = F_SUBJECT_TEST._matrix_logical_presentation()
    rejects(
        lambda: INDEPENDENT.replay_category_identity(
            matrix_f, rank_one_subject, level="F"),
        "genuine multiplicity scalarization")

    collision = copy.deepcopy(semion_subject)
    collision["payload"]["level"] = "F"
    rejects(
        lambda: INDEPENDENT.replay_category_identity(
            semion_logical, collision, level="R"),
        "equal-address unequal-envelope substitution")

    for result in (rank_one, semion, z3, gauged, relabeled):
        body = result["body"]
        INDEPENDENT.EXECUTION_RUNTIME.validate_recorded(
            body["exact_runtime_attestation"])
        assert body["exact_runtime_attestation"]["schema"] == (
            INDEPENDENT.EXECUTION_RUNTIME.SCHEMA)
        assert body["exact_runtime_attestation"]["body"][
            "resource_controls"]["wall_time_seconds"] == "DISABLED"
        assert body["category_algebra_recomputed"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["solution_set_orbit_partition_computed"] is False
        assert body["global_braiding_enumeration_computed"] is False
        assert body["c8_computed"] is False
        assert body["admission_authority"] is False
        assert body["current_view_authority"] is False
        assert body["released_authority"] is False
        assert body["writer_authority"] is False
        assert body["product_authority"] is False

    print(
        "atlas_fr_independent_c7_test: full minimizer-fibre C7 replay, "
        "rank-one, exact semion, asymmetric gauge, relabel, partial-Aut(N), "
        "saturation, multiplicity, collision, primary-core poison, and "
        "authority controls pass")


if __name__ == "__main__":
    main()
