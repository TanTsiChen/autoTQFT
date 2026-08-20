#!/usr/bin/env python3
"""Focused exact controls for the source-blind modular product projection."""

import copy
import os

import canonical_identity as CI
import solver_verifier_causal_product_modular_projection as PROJECTION
import solver_verifier_causal_product_modular_projection_independent as \
    INDEPENDENT
import solver_verifier_product_exact_algebraic as EXACT


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1",
    "evidence", "category", "R2_001")


def _must_fail(action, label, expected=(ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("product modular projection accepted " + label)


def _spec(name):
    path = os.path.join(RELEASE, name)
    with open(path, "rb") as handle:
        raw = handle.read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document, raw


def main():
    environment = dict(os.environ)
    if not environment.get("JULIA_BIN") or not environment.get(
            "JULIA_VERIFY_PROJECT"):
        print(
            "solver_verifier_causal_product_modular_projection_test: "
            "runtime unavailable; no scientific verdict")
        return

    # The independent root contract uses no finite selector and agrees with
    # the repository's exact real/imaginary lexicographic order.
    roots = [
        EXACT.decode({
            "coeffs": [1, 0, 1], "root_order": EXACT.ROOT_ORDER,
            "root_index": index})
        for index in (1, 2)]
    assert [EXACT.serialize(root) for root in roots] == [
        {
            "coeffs": [1, 0, 1], "root_order": EXACT.ROOT_ORDER,
            "root_index": index}
        for index in (1, 2)]
    assert complex(roots[0].evalf()).imag < 0
    assert complex(roots[1].evalf()).imag > 0
    assert EXACT.serialize(EXACT.decode({"rat": [-3, 7]})) == {
        "rat": [-3, 7]}
    _must_fail(
        lambda: EXACT.decode({
            "coeffs": [1, 0, 1], "root_order": EXACT.ROOT_ORDER,
            "root_index": 3}),
        "an out-of-range exact root")
    _must_fail(
        lambda: EXACT.decode({
            "coeffs": [1, 0, 1], "root_order": "decimal-nearest",
            "root_index": 1}),
        "a finite-selector root profile")

    modular = (
        "solved_R2_001_2_R1.json",
        "solved_R2_001_2_R2.json",
    )
    central_charges = []
    for name in modular:
        spec, raw = _spec(name)
        primary = PROJECTION._run_primary(raw, environment)
        independent = INDEPENDENT.project(spec)
        joined, joined_raw = PROJECTION._require_equal_projections(
            primary, independent)
        assert joined_raw == CI.canonical_bytes(primary)
        assert all(joined[field] is False for field in (
            "source_input_used", "external_mapping_used",
            "source_correctness_authority", "external_error_authority",
            "record_disposition_authority", "category_admission_authority",
            "release_authority", "writer_authority", "product_authority",
            "external_union_authority"))
        central_charges.append(joined["central_charge_mod_8"])
    assert sorted(central_charges) == [[1, 1], [7, 1]]

    # A genuinely non-self-dual pointed category locks the convention bridge:
    # AnyonWiki-facing S uses the dual on its first index.  Directly dividing
    # s_EGNO(a,b) by D gives the conjugate entry for this example and therefore
    # cannot be silently substituted.
    z3_path = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    with open(z3_path, "rb") as handle:
        z3_raw = handle.read()
    z3_spec = CI.loads_exact_json(z3_raw.decode("utf-8"))
    z3_primary = PROJECTION._run_primary(z3_raw, environment)
    z3_independent = INDEPENDENT.project(z3_spec)
    PROJECTION._require_equal_projections(z3_primary, z3_independent)
    assert z3_primary["dual_labels"] == {"1": "1", "a": "b", "b": "a"}
    total_dimension = EXACT.decode(z3_primary["total_dimension"])
    standard = {
        (row["row_label"], row["column_label"]):
            EXACT.decode(row["exact_value"])
        for row in z3_primary["unnormalized_s_egno"]}
    anyonwiki = {
        (row["row_label"], row["column_label"]):
            EXACT.decode(row["exact_value"])
        for row in z3_primary["anyonwiki_convention_s"]}
    assert EXACT.serialize(standard[("a", "a")] / total_dimension) != \
        EXACT.serialize(anyonwiki[("a", "a")])
    assert EXACT.serialize(standard[("b", "a")] / total_dimension) == \
        EXACT.serialize(anyonwiki[("a", "a")])

    # Symmetric braided categories are valid lower-rung objects, not malformed
    # inputs or operational failures.
    for name in (
            "solved_R2_001_1_R1.json",
            "solved_R2_001_1_R2.json"):
        spec, raw = _spec(name)
        _must_fail(
            lambda raw=raw: PROJECTION._run_primary(raw, environment),
            "a symmetric category promoted to modular",
            expected=(PROJECTION.CausalProductModularProjectionInapplicable,))
        _must_fail(
            lambda spec=spec: INDEPENDENT.project(spec),
            "an independently replayed symmetric category promoted to modular",
            expected=(
                INDEPENDENT.IndependentProductModularProjectionInapplicable,))

    base, _raw = _spec("solved_R2_001_2_R2.json")
    symmetric_mutation = copy.deepcopy(base)
    symmetric_mutation["R"]["2|2|1"] = {"rat": [1, 1]}
    _must_fail(
        lambda: INDEPENDENT.project(symmetric_mutation),
        "a nontrivial Müger centre",
        expected=(INDEPENDENT.IndependentProductModularProjectionInapplicable,))
    malformed = copy.deepcopy(base)
    malformed["N"].append(copy.deepcopy(malformed["N"][0]))
    _must_fail(
        lambda: INDEPENDENT.project(malformed),
        "a duplicate fusion coefficient")

    independent = INDEPENDENT.project(base)
    escalated = copy.deepcopy(independent)
    escalated["product_authority"] = True
    _must_fail(
        lambda: INDEPENDENT.validate_kernel(escalated),
        "kernel product authority")
    drift = copy.deepcopy(independent)
    drift["central_charge_mod_8"] = [3, 1]
    _must_fail(
        lambda: PROJECTION._require_equal_projections(independent, drift),
        "a primary/independent exact-value disagreement")

    # External answer-key variables are absent from the child environment.
    poisoned = dict(environment)
    for key in (
            "AUTOTQFT_EXTERNAL_DB_ROOT", "ANYONWIKI_DIR",
            "GANNONHOEHN_DIR", "KAC_ARCHIVE", "KAC_BIN"):
        poisoned[key] = os.path.join(
            REPO, "test-only-external-answer-key-poison", key)
    clean = PROJECTION._clean_julia_environment(poisoned)
    assert not any(key in clean for key in (
        "AUTOTQFT_EXTERNAL_DB_ROOT", "ANYONWIKI_DIR",
        "GANNONHOEHN_DIR", "KAC_ARCHIVE", "KAC_BIN"))
    primary = PROJECTION._run_primary(CI.canonical_bytes(base), poisoned)
    PROJECTION._require_equal_projections(primary, independent)

    _must_fail(
        lambda: PROJECTION.eligible_r_assurance_ids(base),
        "a raw spec in place of a freshly loaded qualification package")
    _must_fail(
        lambda: PROJECTION.execute_projection(
            base, "forged-assurance", environment=environment),
        "a raw spec passed to the public projection interface")

    print(
        "solver_verifier_causal_product_modular_projection_test=PASS "
        "source-blind exact Julia/SymPy equality; typed symmetric "
        "inapplicability; no authority")


if __name__ == "__main__":
    main()
