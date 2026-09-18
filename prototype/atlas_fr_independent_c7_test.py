"""Scientific and adversarial controls for independent complete C7 replay."""

import copy
from fractions import Fraction
import io
import os
from unittest.mock import patch

from autotqft.evidence.matrix_artifact import F as F_ARTIFACT
from autotqft.evidence import matrix_artifact_test as ARTIFACT_TEST
import atlas_fr_independent_c7 as INDEPENDENT
from autotqft.evidence.matrix_artifact import R as R_ARTIFACT
from autotqft.evidence import exact_json as CI
from autotqft.identity import complete_scalar as LIVE_IDENTITY
from autotqft.identity import spine as SPINE


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, IndexError, KeyError):
        return
    raise AssertionError("invalid independent C7 behavior accepted: " + label)


def _rank_one_f():
    logical, proposition = ARTIFACT_TEST._pointed_f(1, lambda *_args: ARTIFACT_TEST._rat(1))
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    subject = LIVE_IDENTITY.compute_complete_scalar_fusion_identity(
        CI.canonical_bytes(ARTIFACT_TEST._scalar_spec(logical)))
    return logical, subject


def _r_logical(f_logical, entries):
    document = ARTIFACT_TEST._r_compact_blob(f_logical, entries)
    decoding = R_ARTIFACT.decode_blob(CI.canonical_bytes(document))
    return decoding["logical_presentation"]


def _scalar_spec(logical):
    """Transport this test's complete logical R fixture to the live owner."""
    R_ARTIFACT.validate_logical_presentation_identity(logical)
    payload = logical["payload"]
    spec = ARTIFACT_TEST._scalar_spec(payload["f_logical_presentation"])
    tokens = dict(zip(payload["basis_labels"], spec["labels"]))
    spec["R"] = {
        "|".join(tokens[row[key]] for key in ("a", "b", "c")): row["value"]
        for row in payload["coordinates"]
        if payload["unit_label"] not in (row["a"], row["b"])
    }
    assert len(spec["R"]) == payload["independent_nonunit_coordinate_count"]
    return CI.canonical_bytes(spec)


def _semion(root_index=2):
    f_logical, f_proposition = ARTIFACT_TEST._pointed_f(
        2, lambda _a, _b, _c: ARTIFACT_TEST._r_rat(-1))
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": root_index,
    }
    logical = _r_logical(
        f_logical,
        ARTIFACT_TEST._pointed_r_entries(
            2, lambda _a, _b: positive_i))
    proposition = R_ARTIFACT.build_validity_proposition(
        logical, f_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    subject = LIVE_IDENTITY.compute_complete_scalar_braided_identity(
        _scalar_spec(logical))
    return logical, subject


def _z3_source():
    f_logical, f_proposition = ARTIFACT_TEST._pointed_f(
        3, lambda _a, _b, _c: ARTIFACT_TEST._r_rat(1))
    logical = _r_logical(
        f_logical,
        ARTIFACT_TEST._pointed_r_entries(
            3, lambda _a, _b: ARTIFACT_TEST._r_rat(1)))
    proposition = R_ARTIFACT.build_validity_proposition(
        logical, f_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    subject = LIVE_IDENTITY.compute_complete_scalar_braided_identity(
        _scalar_spec(logical))
    return logical, subject


def _z3_gauged():
    def cochain(a, b):
        if a == 0 or b == 0:
            return Fraction(1)
        return Fraction(2) if (a, b) == (1, 2) else Fraction(1)

    def gauged_f(a, b, c):
        return ARTIFACT_TEST._r_rat(
            cochain(a, b) * cochain((a + b) % 3, c) /
            (cochain(b, c) * cochain(a, (b + c) % 3)))

    def gauged_r(a, b):
        return ARTIFACT_TEST._r_rat(cochain(a, b) / cochain(b, a))

    f_logical, _f_proposition = ARTIFACT_TEST._pointed_f(3, gauged_f)
    return _r_logical(
        f_logical, ARTIFACT_TEST._pointed_r_entries(3, gauged_r))


def _z3_relabeled():
    names = {0: "unit", 1: "right", 2: "left"}
    n_logical, _n_proposition = ARTIFACT_TEST._pointed_n(
        3, source_order=[2, 0, 1], names=names)
    f_entries = ARTIFACT_TEST._pointed_entries(
        3, lambda _a, _b, _c: ARTIFACT_TEST._rat(1), names=names)
    f_document = ARTIFACT_TEST._compact_blob(n_logical, f_entries)
    f_logical = F_ARTIFACT.decode_blob(
        CI.canonical_bytes(f_document))["logical_presentation"]
    entries = ARTIFACT_TEST._pointed_r_entries(3, lambda _a, _b: ARTIFACT_TEST._r_rat(1))
    renamed = {"g%d" % index: name for index, name in names.items()}
    for entry in entries:
        for key in ("a", "b", "c"):
            entry[key] = renamed[entry[key]]
    return _r_logical(f_logical, entries)


def _poison_primary_c7():
    def fatal(*_args, **_kwargs):
        raise AssertionError("independent replay invoked primary C7")

    targets = (
        (LIVE_IDENTITY, "_run_kernel"),
    )
    saved = [(module, name, getattr(module, name)) for module, name in targets]
    for module, name, _old in saved:
        setattr(module, name, fatal)
    return saved


def _restore(saved):
    for module, name, old in saved:
        setattr(module, name, old)


def check_progress():
    """Synthetic observation failures leave complete C7 reconstruction unchanged.

    This controls the observation plumbing only. The separate full replay in
    main keeps the real evaluator, primary-core poison and exact comparison.
    """
    logical = _z3_relabeled()
    n_logical = logical["payload"]["f_logical_presentation"]["payload"]["n_logical_presentation"]
    payload, _ = INDEPENDENT._canonical_ring_and_minimizers(*INDEPENDENT._n_data(n_logical))
    subject = {"payload": {"based_ring_identity": {"payload": payload}}}
    original = CI.canonical_bytes(logical)

    def fake_evaluator(document, **_keywords):
        return ({
            "schema": INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA,
            "input_sha256": INDEPENDENT._sha256(CI.canonical_bytes(document)),
            "candidate_count": len(document["candidates"]),
            "results": [{"candidate_id": row["candidate_id"],
                "invariant_vector": [ARTIFACT_TEST._r_rat(1) for _ in row["saturated_kernel_basis"]]}
                for row in document["candidates"]],
            "exact_algebraic_arithmetic": True, "primary_c7_orbit_implementation_imported": False,
            "category_identity_minted": False, "category_verdict_issued": False,
            "released_authority": False, "product_authority": False,
        }, {"schema": "synthetic-runtime@testing-only"})

    class BrokenStderr:
        def write(self, _value):
            raise OSError("synthetic stderr failure")
        def flush(self):
            raise OSError("synthetic stderr failure")

    def events(stream):
        lines = stream.getvalue().splitlines()
        assert lines and all(line.startswith(INDEPENDENT._PROGRESS_PREFIX) for line in lines)
        return [CI.loads_exact_json(line[len(INDEPENDENT._PROGRESS_PREFIX):]) for line in lines]

    stream = io.StringIO()
    with patch.multiple(INDEPENDENT, _run_evaluator=fake_evaluator, _same_identity=lambda *_: True), \
            patch.multiple(SPINE, validate_spine_identity=lambda *_, **__: None,
                validate_based_ring_identity=lambda *_, **__: None, expected_f_parent_identity=lambda *_: {}):
        with patch.object(INDEPENDENT.sys, "stderr", stream):
            observed = INDEPENDENT.replay_category_identity(logical, subject, level="R")
        with patch.object(INDEPENDENT.sys, "stderr", BrokenStderr()):
            broken = INDEPENDENT.replay_category_identity(logical, subject, level="R")
        with patch.object(INDEPENDENT.sys, "stderr", io.StringIO()), \
                patch.object(INDEPENDENT, "_emit_progress", side_effect=RuntimeError("forged emitter failure")):
            broken_emitter = INDEPENDENT.replay_category_identity(logical, subject, level="R")
        assert CI.canonical_bytes(observed) == CI.canonical_bytes(broken) == CI.canonical_bytes(broken_emitter)
        interrupted = io.StringIO()
        with patch.object(INDEPENDENT.sys, "stderr", interrupted), \
                patch.object(INDEPENDENT, "_coordinate_data", side_effect=RuntimeError("synthetic interruption")):
            try:
                INDEPENDENT.replay_category_identity(logical, subject, level="R")
            except RuntimeError:
                pass
            else:
                raise AssertionError("coordinate interruption returned")
    assert CI.canonical_bytes(logical) == original
    rows = events(stream)
    assert all(row[field] is False for row in rows for field in (
        "scientific_authority", "execution_authority", "resume_authority", "standalone_authority"))
    phases = {row["phase"] for row in rows}
    assert {"CANONICAL_MINIMIZER_ATLAS", "COORDINATE_UNIVERSE", "SOURCE_PRESENTATION",
            "SIGNATURE_CANDIDATE", "GAUGE_KERNEL_UNIT_ELIMINATION", "GAUGE_KERNEL_VALIDATION",
            "INVARIANT_EVALUATOR", "SIGNATURE_RECONSTRUCTION", "SP2_RECONSTRUCTION"} <= phases
    candidates = [row for row in rows if row["phase"] == "SIGNATURE_CANDIDATE"]
    assert [(row["unit_ordinal"], row["state"]) for row in candidates] == [
        (i, state) for i in range(1, 5) for state in ("STARTED", "RETURNED")]
    assert {row["unit_count"] for row in candidates} == {4}
    assert not phases & {"GAUGE_KERNEL_PIVOT", "GAUGE_KERNEL_GRAPH_HNF"}
    kernels = [row for row in rows if row["phase"].startswith("GAUGE_KERNEL_")]
    assert all("rows=" in row["message"] and "columns=" in row["message"] for row in kernels)
    assert all("elapsed_seconds=" in row["message"] for row in kernels if row["state"] == "RETURNED")
    starts = [row for row in kernels if row["phase"] == "GAUGE_KERNEL_UNIT_ELIMINATION"
              and row["state"] == "STARTED"]
    assert [row["unit_id"].split("|", 1)[0] for row in starts] == ["F-00000000", "R-00000000"]
    assert [row["state"] for row in events(interrupted)
            if row["phase"] == "COORDINATE_UNIVERSE"] == ["STARTED"]
    print("independent C7 progress: full events, unchanged output and failed-observation controls PASS")


def main():
    check_progress()
    rank_one_logical, rank_one_subject = _rank_one_f()
    semion_logical, semion_subject = _semion()
    anti_logical, anti_subject = _semion(root_index=1)
    assert semion_subject["id"] != anti_subject["id"]
    assert semion_subject["payload"]["canonical_f_orbit_signature"] == (
        anti_subject["payload"]["canonical_f_orbit_signature"])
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
        anti = INDEPENDENT.replay_category_identity(
            anti_logical, anti_subject, level="R")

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

    # The current complete-scalar owner must retain the same full SP2
    # envelopes as the independent implementation, not just matching hashes.
    # This differential is qualification only, outside the independent replay
    # above. The retired Atlas context/receipt wrappers are not dependencies.
    for logical, independent in (
            (semion_logical, semion), (anti_logical, anti), (z3_logical, z3),
            (z3_gauged, gauged), (z3_relabeled, relabeled)):
        raw = _scalar_spec(logical)
        kernel = LIVE_IDENTITY.compute_complete_scalar_braided_identity_kernel(
            raw)
        assert CI.compare_identity_for_write(
            kernel["semantic_subject"],
            independent["body"]["independent_semantic_subject"])
        assert kernel["local_category_algebra_recomputed"] is False
        if logical == semion_logical:
            for field in ("scalar_r_coordinate_count", "based_ring_automorphism_order"):
                changed = copy.deepcopy(kernel)
                changed[field] += 1
                rejects(lambda: LIVE_IDENTITY.validate_complete_scalar_braided_identity_kernel(
                    raw, changed), "complete coordinate or automorphism count")
            for field in ("semantic_subject", "fusion_semantic_parent"):
                changed = copy.deepcopy(kernel)
                changed[field]["id"] = "SP2-sha256-" + "0" * 64
                rejects(lambda: LIVE_IDENTITY.validate_complete_scalar_braided_identity_kernel(
                    raw, changed), "full SP2 envelope binding")
            changed = copy.deepcopy(kernel)
            changed["global_braiding_enumeration_computed"] = True
            rejects(lambda: LIVE_IDENTITY.validate_complete_scalar_braided_identity_kernel(
                raw, changed), "identity became global enumeration")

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
        INDEPENDENT.GAUGE_LATTICE.integer_left_kernel_candidate)

    def nonsaturated(matrix, *, observer=None):
        basis = original_kernel(matrix, observer=observer)
        if basis:
            basis = copy.deepcopy(basis)
            basis[0] = [2 * value for value in basis[0]]
        return basis

    INDEPENDENT.GAUGE_LATTICE.integer_left_kernel_candidate = (
        nonsaturated)
    try:
        rejects(
            lambda: INDEPENDENT.replay_category_identity(
                semion_logical, semion_subject, level="R"),
            "nonsaturated character sublattice")
    finally:
        INDEPENDENT.GAUGE_LATTICE.integer_left_kernel_candidate = (
            original_kernel)

    # A complete matrix presentation never enters the scalar theorem lane.
    matrix_f = ARTIFACT_TEST._matrix_logical_presentation()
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

    for result in (rank_one, semion, anti, z3, gauged, relabeled):
        body = result["body"]
        INDEPENDENT.EXECUTION_RUNTIME.validate_recorded(
            body["exact_runtime_attestation"],
            expected_context=INDEPENDENT.EXECUTION_RUNTIME.INDEPENDENT_C7_CONTEXT)
        assert body["exact_runtime_attestation"]["schema"] == (
            INDEPENDENT.EXECUTION_RUNTIME.INDEPENDENT_C7_SCHEMA)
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
        "live-owner differential, and authority controls pass")


if __name__ == "__main__":
    main()
