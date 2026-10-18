"""Scientific and adversarial controls for independent complete C7 replay."""

import copy
from fractions import Fraction
import io
import os
from unittest.mock import patch

from autotqft.identity.complete_scalar_test import pointed_spec, rat
from autotqft.identity import independent_scalar as INDEPENDENT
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
    spec = pointed_spec(1, lambda *_: rat(1))
    return spec, LIVE_IDENTITY.compute_complete_scalar_fusion_identity(CI.canonical_bytes(spec))


def _braided(order, fvalue, rvalue, *, names=None, source_order=None):
    spec = pointed_spec(order, fvalue, names=names, source_order=source_order)
    names = {a: "o%d" % a for a in range(order)} if names is None else names
    spec["R"] = {"|".join((names[a], names[b], names[(a+b) % order])): rvalue(a, b)
                 for a in range(1, order) for b in range(1, order)}
    return spec


def _semion(root_index=2):
    spec = _braided(2, lambda *_: rat(-1), lambda *_: {
        "coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": root_index})
    return spec, LIVE_IDENTITY.compute_complete_scalar_braided_identity(CI.canonical_bytes(spec))


def _z3_source():
    spec = _braided(3, lambda *_: rat(1), lambda *_: rat(1))
    return spec, LIVE_IDENTITY.compute_complete_scalar_braided_identity(CI.canonical_bytes(spec))


def _z3_gauged():
    def cochain(a, b):
        return Fraction(2) if (a, b) == (1, 2) else Fraction(1)
    return _braided(3, lambda a, b, c: rat(
        cochain(a, b)*cochain((a+b) % 3, c)/cochain(b, c)/cochain(a, (b+c) % 3)),
        lambda a, b: rat(cochain(a, b)/cochain(b, a)))


def _z3_relabeled():
    return _braided(3, lambda *_: rat(1), lambda *_: rat(1),
        names={0: "unit", 1: "right", 2: "left"}, source_order=[2, 0, 1])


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
    payload, _ = INDEPENDENT._canonical_ring_and_minimizers(*INDEPENDENT._n_data(logical))
    subject = {"payload": {"based_ring_identity": {"payload": payload}}}
    original = CI.canonical_bytes(logical)

    def fake_evaluator(document, **_keywords):
        return ({
            "schema": INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA,
            "input_sha256": INDEPENDENT._sha256(CI.canonical_bytes(document)),
            "candidate_count": len(document["candidates"]),
            "results": [{"candidate_id": row["candidate_id"],
                "invariant_vector": [rat(1) for _ in row["saturated_kernel_basis"]]}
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


def check_field_inputs():
    """C7 consumes exact field values without importing the primary orbit code."""
    spec, subject = _semion()
    field = copy.deepcopy(spec)
    field["coefficient_field"] = copy.deepcopy(next(iter(spec["R"].values())))
    field["F"][next(iter(field["F"]))] = {"coordinates": [[-1,1],[0,1]]}
    field["R"][next(iter(field["R"]))] = {"coordinates": [[0,1],[1,1]]}
    field["F"]["o0|o1|o1|o0|o1|o0"] = {"coordinates": [[1,1],[0,1]]}
    field["R"]["o0|o1|o1"] = {"coordinates": [[1,1]]}
    before = CI.canonical_bytes(field)
    saved = _poison_primary_c7()
    try:
        result = INDEPENDENT.replay_category_identity(field,subject,level="R")
        assert result["body"]["independent_semantic_subject"] == subject
        assert result["body"]["complete_presentation"] == field
        assert CI.canonical_bytes(field) == before
        opposite = copy.deepcopy(field)
        opposite["coefficient_field"]["root_index"] = 1
        try:
            INDEPENDENT.replay_category_identity(opposite,subject,level="R")
        except INDEPENDENT.IndependentC7Disagreement:
            pass
        else:
            raise AssertionError("C7 ignored the changed field embedding")
    finally:
        _restore(saved)
    generator = field["coefficient_field"]
    assert INDEPENDENT._is_exact_zero({"coordinates": [[0,1],[0,1]]},generator)
    assert not INDEPENDENT._is_exact_zero({"coordinates": [[0,1],[1,1]]},generator)
    with patch.object(INDEPENDENT,"_run_evaluator",side_effect=AssertionError("invalid input reached native evaluator")):
        for bad in ({"coordinates": [[True,1]]}, {"coordinates": [[1,0]]},
                    {"coordinates": [[1,1],[1,1]]}):
            changed = copy.deepcopy(field)
            changed["R"]["o0|o1|o1"] = bad
            rejects(lambda: INDEPENDENT.replay_category_identity(changed,subject,level="R"),
                    "invalid field or contradictory unit")
    print("independent C7 common-field intake, embedding, units and primary-core poison PASS")


def main():
    check_field_inputs()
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

    # Input completeness is not validity. Refuse incomplete, malformed or
    # contradictory explicit-unit data before running the exact evaluator.
    bad_inputs = []
    for table in ("F", "R"):
        missing = copy.deepcopy(semion_logical)
        missing[table].pop(next(iter(missing[table])))
        bad_inputs.append(missing)
    for table, key in (("F", "o0|o1|o1|o0|o1|o0"), ("R", "o0|o1|o1")):
        bad = copy.deepcopy(semion_logical)
        bad[table][key] = rat(0)
        bad_inputs.append(bad)
    for value in ({"rat": [True, 1]}, {"rat": [2, 2]},
                  {"coeffs": [-1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 1}):
        bad = copy.deepcopy(semion_logical)
        bad["F"][next(iter(bad["F"]))] = value
        bad_inputs.append(bad)
    extra = copy.deepcopy(semion_logical)
    extra["F"]["o1|o1|o1|o0|o0|o0"] = rat(1)
    bad_inputs.append(extra)
    with patch.object(INDEPENDENT, "_run_evaluator", side_effect=AssertionError("invalid data reached evaluator")):
        for bad in bad_inputs:
            rejects(lambda: INDEPENDENT.replay_category_identity(bad, semion_subject, level="R"),
                    "incomplete or contradictory complete spec")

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

    explicit = copy.deepcopy(semion_logical)
    explicit["F"]["o0|o1|o1|o0|o1|o0"] = rat(1)
    explicit["R"]["o0|o1|o1"] = rat(1)
    explicit["N"].append(["o1", "o1", "o1", 0])
    unchanged = CI.canonical_bytes(explicit)
    redundant = INDEPENDENT.replay_category_identity(explicit, semion_subject, level="R")
    assert CI.canonical_bytes(explicit) == unchanged
    assert redundant["body"]["complete_presentation"] == explicit
    assert redundant["body"]["independent_semantic_subject"] == semion["body"]["independent_semantic_subject"]
    assert "logical_presentation" not in redundant["body"]

    # The current complete-scalar owner must retain the same full SP2
    # envelopes as the independent implementation, not just matching hashes.
    # This differential is qualification only, outside the independent replay
    # above. The retired Atlas context/receipt wrappers are not dependencies.
    for logical, independent in (
            (semion_logical, semion), (anti_logical, anti), (z3_logical, z3),
            (z3_gauged, gauged), (z3_relabeled, relabeled)):
        raw = CI.canonical_bytes(logical)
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
    from autotqft.completion import representations
    matrix_f = representations.alternating_four()
    matrix_f["R"] = {}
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
        "independent_scalar_test: full minimizer-fibre C7 replay, "
        "rank-one, exact semion, asymmetric gauge, relabel, partial-Aut(N), "
        "saturation, multiplicity, collision, primary-core poison, and "
        "live-owner differential, and authority controls pass")


if __name__ == "__main__":
    main()
