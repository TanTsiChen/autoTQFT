#!/usr/bin/env python3
"""Focused exact controls for the braided Tambara--Yamagami V4 family."""

import copy
from collections import Counter
import os
from pathlib import Path
import tempfile

import sympy

from autotqft.evidence import exact_json as CI
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.completion import tambara_yamagami as TY_FUSION
from autotqft.search import candidate as CANDIDATE
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import finite_symmetry as VERIFICATION
from autotqft.verification import scalar_spec as SPEC
import db_schema as DBS
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from autotqft.backends import exact_algebraic as ALGEBRAIC
from . import braided_ty as MATH
from .braided_ty import V4 as TY


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("braided TY V4 accepted " + label)


def _parameter(code, tau_sign=1, deltas=(1, 1), epsilon_sign=1):
    for parameter in TY.all_parameters():
        body = parameter["body"]
        if (
                body["matrix_code"] == code and
                body["tau_sign"] == tau_sign and
                body["generator_delta_signs"] == list(deltas) and
                body["epsilon_sign"] == epsilon_sign):
            return parameter
    raise AssertionError("requested braided TY V4 parameter is absent")


def _write_candidate(root, name, parameter, producer_kind, producer_ruleset):
    payload_file = name + "-parameter.json"
    (Path(root) / payload_file).write_bytes(CI.canonical_bytes(parameter))
    envelope = CANDIDATE.build_parameter_candidate(
        root, payload_file, TY.PARAMETER_SCHEMA, "symmetry_coordinate",
        producer_kind, producer_ruleset)
    return envelope, CI.canonical_bytes(envelope)


def _exercise_exact_root_contract():
    for exponent in range(8):
        value = sympy.expand_complex(
            sympy.cos(sympy.pi * exponent / 4) +
            sympy.I * sympy.sin(sympy.pi * exponent / 4))
        assert MATH._zeta8(exponent) == ALGEBRAIC.serialize(value)


def _exercise_cyclic_four_fusion():
    for pairing in (1, 3):
        for sign in (-1, 1):
            spec = TY_FUSION.cyclic_four_fusion(pairing, sign)
            assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (28, 106, 0)
            assert spec["F"]["m|m|m|m|1|1"] == ALGEBRAIC.serialize(
                sympy.Rational(sign, 2) * sympy.I**(-pairing))
            SPEC.validate_complete_fusion(spec)
            rejects(lambda: SPEC.validate_complete(spec), "NF as complete NFR")
    for args in ((0, 1), (2, 1), (1, 0), (True, 1), (1, True)):
        rejects(lambda: TY_FUSION.cyclic_four_fusion(*args), "invalid C4 parameters")
    products = {("0", "0"): "0"}
    character = {("0", "0"): {"rat": [1, 1]}}
    rows, values = TY_FUSION.fusion_data(("0",), products, character, character)
    assert len(rows) == 4 and values == {"m|m|m|m|0|0": {"rat": [1, 1]}}
    values["m|m|m|m|0|0"]["rat"][0] = -1
    assert character["0", "0"] == {"rat": [1, 1]}
    for group, product_table, chi in (
            (("0", "0"), products, character),
            (("m",), products, character),
            (("0",), {}, character),
            (("0",), {("0", "0"): "absent"}, character),
            (("0",), products, {})):
        rejects(lambda: TY_FUSION.fusion_data(group, product_table, chi, character),
                "incomplete TY fusion tables")
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        return "C4 structural-only runtime-unavailable control"
    positive = TY_FUSION.cyclic_four_fusion(1, 1)
    negative = copy.deepcopy(positive)
    for key in negative["F"]:
        a, b, c, d, e, f = key.split("|")
        if a == b == c == "m":
            negative["F"][key] = ALGEBRAIC.serialize(
                sympy.Rational(1, 2) * sympy.I**(int(e) * int(f)))
    for name, spec, expected in (("positive", positive, "PROVED"),
                                 ("wrong-inverse", negative, "DISPROVED")):
        raw = CI.canonical_bytes(spec)
        reference = REFERENCE.build("TY-C4-" + name, "spec@v3", raw)
        execution = CLOSED.execute_closed_presentation(reference, raw, "fusion_category")
        assert execution.receipt["body"]["outcome"] == expected
    return "C4 complete NF positive and inverse-character negative controls"


def _exercise_parameter_and_construction_contracts():
    stratum = TY.stratum_document()
    body = stratum["body"]
    assert body["parameter_count"] == 64
    assert body["symmetric_nondegenerate_bicharacter_count"] == 4
    assert body["tau_sign_count"] == 2
    assert body["generator_delta_tuple_count"] == 4
    assert body["epsilon_sign_count"] == 2
    assert [
        row["ordinal"] for row in body["parameter_points"]
    ] == list(range(1, 65))
    assert sorted({
        row["matrix_code"] for row in body["parameter_points"]
    }) == ["0110", "0111", "1001", "1110"]

    ruleset = TY.ruleset_document()
    assert ruleset["body"]["normal_form_parameter_count"] == 64
    assert len(ruleset["body"]["components"]) == len(
        TY._implementation_files)
    assert {
        row["reference_id"] for row in ruleset["body"]["scientific_sources"]
    } == {
        "Turaev_Vainerman_TY_associator@arxiv_1009_1798v2",
        "Siehler_braided_neargroup_formulas@arxiv_math_0011037v1",
    }

    parameters = TY.all_parameters()
    assert len(parameters) == 64
    assert len({row["parameter_id"] for row in parameters}) == 64
    constructions = []
    for parameter in parameters:
        assert TY.validate_parameter(parameter) == parameter
        construction = TY.construct(parameter)
        assert TY.validate_construction(
            construction, parameter=parameter) == construction
        spec = construction["body"]["spec"]
        DBS.validate_spec_v3(spec)
        assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
            28, 106, 19)
        checks = construction["body"]["structural_checks"]
        assert checks["fusion_associativity_checks"] == 125
        assert checks["left_bicharacter_checks"] == 64
        assert checks["right_bicharacter_checks"] == 64
        assert checks["nonzero_character_rows_checked"] == 3
        assert checks["quadratic_refinement_checks"] == 16
        assert checks["reduced_hexagon_checks"] == 32
        assert checks["quadratic_gauss_sum_magnitude_squared"] == 4
        assert checks["ordinary_category_verifier_invoked"] is False
        assert all(
            value is False
            for value in construction["body"]["authorities"].values())
        constructions.append(construction)
    assert len({row["construction_id"] for row in constructions}) == 64
    assert sorted({
        row["body"]["structural_checks"]["nonrational_coordinate_count"]
        for row in constructions
    }) == [0, 4, 6, 8]

    hyperbolic = _parameter("0110")
    hyperbolic_spec = TY.construct(hyperbolic)["body"]["spec"]
    assert hyperbolic_spec["F"]["m|m|m|m|e1|e2"] == {
        "rat": [-1, 2]}
    assert hyperbolic_spec["F"]["m|e1|m|e2|m|m"] == {
        "rat": [-1, 1]}
    assert all(
        set(value) == {"rat"}
        for value in hyperbolic_spec["R"].values())

    anisotropic = _parameter("1001")
    anisotropic_construction = TY.construct(anisotropic)
    assert anisotropic_construction["body"]["structural_checks"][
        "nonrational_coordinate_count"] > 0
    assert MATH._sigma3_exponents_for(
        TY.geometry, anisotropic,
        MATH._sigma1_exponents_for(TY.geometry, anisotropic))["0"] % 2 == 1

    bad_ordinal = copy.deepcopy(parameters[0])
    bad_ordinal["body"]["point_ordinal"] = True
    bad_ordinal["parameter_id"] = TY._content_id(
        TY._parameter_prefix, "PARAMETER", bad_ordinal["body"])
    rejects(
        lambda: TY.validate_parameter(bad_ordinal),
        "a Boolean parameter ordinal")

    bad_matrix = copy.deepcopy(parameters[0])
    bad_matrix["body"]["matrix"][0][0] ^= 1
    bad_matrix["parameter_id"] = TY._content_id(
        TY._parameter_prefix, "PARAMETER", bad_matrix["body"])
    rejects(
        lambda: TY.validate_parameter(bad_matrix),
        "a self-hashed parameter outside its frozen point")

    bad_construction = copy.deepcopy(constructions[0])
    coordinate = next(iter(bad_construction["body"]["spec"]["R"]))
    bad_construction["body"]["spec"]["R"][coordinate] = {"rat": [7, 1]}
    bad_construction["construction_id"] = TY._content_id(
        TY._construction_prefix, "CONSTRUCTION", bad_construction["body"])
    rejects(
        lambda: TY.validate_construction(
            bad_construction, parameter=parameters[0]),
        "a self-hashed mutated construction")

    bad_ruleset = copy.deepcopy(ruleset)
    bad_ruleset["body"]["normal_form_parameter_count"] = 63
    bad_ruleset["ruleset_id"] = TY._content_id(
        TY._ruleset_prefix, "RULESET", bad_ruleset["body"])
    rejects(lambda: TY.validate_ruleset(bad_ruleset), "a mutated ruleset")
    return parameters, constructions


def _gl2_automorphisms():
    automorphisms = []
    for value in range(16):
        bits = [int(bit) for bit in format(value, "04b")]
        matrix = (tuple(bits[:2]), tuple(bits[2:]))
        determinant = (
            matrix[0][0] * matrix[1][1] -
            matrix[0][1] * matrix[1][0]) % 2
        if determinant == 1:
            automorphisms.append(matrix)
    assert len(automorphisms) == 6
    return tuple(automorphisms)


def _matrix_vector(matrix, vector):
    return tuple(
        sum(matrix[row][column] * vector[column] for column in range(2)) % 2
        for row in range(2))


def _bicharacter_bit(matrix, left, right):
    return sum(
        left[row] * matrix[row][column] * right[column]
        for row in range(2) for column in range(2)) % 2


def _quadratic_exponent(parameter, vector):
    body = parameter["body"]
    matrix = body["matrix"]
    generator_exponents = [
        2 * matrix[index][index] +
        (4 if body["generator_delta_signs"][index] == -1 else 0)
        for index in range(2)]
    return (
        sum(vector[index] * generator_exponents[index]
            for index in range(2)) +
        4 * vector[0] * vector[1] * matrix[0][1]) % 8


def _pullback_parameter(parameter, automorphism):
    """Independently pull chi and its quadratic refinement back along GL(2,2)."""
    body = parameter["body"]
    generators = ((1, 0), (0, 1))
    images = tuple(
        _matrix_vector(automorphism, generator)
        for generator in generators)
    matrix = [
        [_bicharacter_bit(body["matrix"], images[row], images[column])
         for column in range(2)]
        for row in range(2)]
    delta_signs = []
    for index, image in enumerate(images):
        residual = (
            _quadratic_exponent(parameter, image) -
            2 * matrix[index][index]) % 8
        assert residual in (0, 4)
        delta_signs.append(1 if residual == 0 else -1)
    return TY.build_parameter(
        matrix, body["tau_sign"], delta_signs, body["epsilon_sign"])


def _exercise_parameter_automorphism_quotient(parameters, constructions):
    """Prove the cheap parameter action before using it to skip verification."""
    labels_by_bits = {
        (0, 0): "0", (1, 0): "e1", (0, 1): "e2", (1, 1): "e12"}
    bits_by_label = {label: bits for bits, label in labels_by_bits.items()}
    ordinal_by_id = {
        parameter["parameter_id"]: parameter["body"]["point_ordinal"]
        for parameter in parameters}
    automorphisms = _gl2_automorphisms()

    images_by_ordinal = {}
    for parameter, construction in zip(parameters, constructions):
        ordinal = parameter["body"]["point_ordinal"]
        old_spec = construction["body"]["spec"]
        images = set()
        for automorphism in automorphisms:
            pulled = _pullback_parameter(parameter, automorphism)
            pulled_ordinal = ordinal_by_id[pulled["parameter_id"]]
            images.add(pulled_ordinal)
            new_spec = constructions[pulled_ordinal - 1]["body"]["spec"]
            relabel = {
                label: labels_by_bits[_matrix_vector(
                    automorphism, bits_by_label[label])]
                for label in bits_by_label}
            relabel["m"] = "m"
            assert sorted(
                tuple(relabel[label] for label in row[:3]) + (row[3],)
                for row in new_spec["N"]) == sorted(
                    tuple(row) for row in old_spec["N"])
            for table in ("F", "R"):
                assert {
                    "|".join(relabel[label] for label in key.split("|")): value
                    for key, value in new_spec[table].items()
                } == old_spec[table]
        images_by_ordinal[ordinal] = frozenset(images)

    pending = set(range(1, 65))
    orbits = []
    while pending:
        representative = min(pending)
        orbit = images_by_ordinal[representative]
        assert representative in orbit
        assert all(images_by_ordinal[ordinal] == orbit for ordinal in orbit)
        assert orbit <= pending
        pending -= orbit
        orbits.append(tuple(sorted(orbit)))
    assert len(orbits) == 20
    assert Counter(map(len, orbits)) == {1: 4, 3: 12, 6: 4}
    assert orbits == [
        (1,), (2,), (3, 5, 7), (4, 6, 8),
        (9,), (10,), (11, 13, 15), (12, 14, 16),
        (17, 33, 49), (18, 34, 50),
        (19, 39, 53), (20, 40, 54),
        (21, 23, 35, 37, 51, 55),
        (22, 24, 36, 38, 52, 56),
        (25, 41, 57), (26, 42, 58),
        (27, 47, 61), (28, 48, 62),
        (29, 31, 43, 45, 59, 63),
        (30, 32, 44, 46, 60, 64),
    ]
    assert sorted(ordinal for orbit in orbits for ordinal in orbit) == list(
        range(1, 65))
    view = TY.parameter_orbits()
    assert view["source_parameter_count"] == 64 and view["automorphism_count"] == 6
    assert [tuple(row["member_point_ordinals"]) for row in view["orbits"]] == orbits
    assert not view["category_validity_established"] and not view["sp2_identity_partition_computed"]


def _exercise_adapter_contract():
    parameter = _parameter("0110")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-adapter-test-") as temporary:
        control_envelope, control_raw = _write_candidate(
            temporary, "control", parameter, "deterministic_enumerator",
            "braided-ty-v4-canonical-order@v1")
        guided_envelope, guided_raw = _write_candidate(
            temporary, "guided", parameter, "main_agent",
            "braided-ty-v4-structural-selection@v1")
        control_batch = COMPLETION.complete_candidate(
            control_raw, root=temporary, source_mode="synthetic_regression")
        guided_batch = COMPLETION.complete_candidate(
            guided_raw, root=temporary, source_mode="synthetic_regression")

        control_reference, control_spec_raw = control_batch.proposal(
            control_batch.proposal_ids[0])
        guided_reference, guided_spec_raw = guided_batch.proposal(
            guided_batch.proposal_ids[0])
        assert control_spec_raw == guided_spec_raw
        assert control_reference == guided_reference
        assert control_batch.request["body"]["solver_route_profile"] == (
            TY.CONSTRUCTOR_ROUTE)
        assert guided_batch.request["body"]["solver_route_profile"] == (
            TY.CONSTRUCTOR_ROUTE)
        assert control_batch.request["body"]["input_artifacts"][0] != (
            guided_batch.request["body"]["input_artifacts"][0])
        assert control_envelope["body"]["origin"]["producer_kind"] != (
            guided_envelope["body"]["origin"]["producer_kind"])
        assert control_batch.bundle["body"]["materialization_accounting"] == {
            "raw_engine_candidates_seen": 1,
            "complete_presentations_materialized": 1,
            "distinct_complete_presentations": 1,
            "byte_duplicate_materializations": 0,
            "emitted_distinct_proposals": 1,
            "all_materialized_complete_presentations_accounted": True,
            "all_raw_candidate_dispositions_accounted": True,
        }
        assert len(control_batch.request["body"]["input_artifacts"]) == 4
        assert len(control_batch.bundle["body"]["proposals"]) == 1
        assert control_batch.bundle["body"]["scientific_verdict"] == "NONE"
        assert all(
            row["verification_state"] == "NOT_YET_VERIFIED"
            for row in control_batch.bundle["body"]["proposals"])

        rejects(
            lambda: COMPLETION.complete_candidate(
                control_raw + b"\n", root=temporary,
                source_mode="synthetic_regression"),
            "a noncanonical proposal envelope")
        wrong_lane = CANDIDATE.build_parameter_candidate(
            temporary, "control-parameter.json", TY.PARAMETER_SCHEMA,
            "category_coordinate", "deterministic_enumerator",
            "braided-ty-v4-wrong-lane@v1")
        rejects(
            lambda: COMPLETION.complete_candidate(
                CI.canonical_bytes(wrong_lane), root=temporary,
                source_mode="synthetic_regression"),
            "a category-coordinate TY parameter")


def _subject(spec, artifact_id):
    raw = CI.canonical_bytes(spec)
    return (
        REFERENCE.build(
            artifact_id, "complete-exact-nfr-presentation@v1", raw),
        raw,
    )


def _exercise_real_verifier_gate():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        return "structural-only runtime-unavailable control"

    parameter = _parameter("0110")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-ty-v4-real-gate-") as temporary:
        _envelope, candidate_raw = _write_candidate(
            temporary, "positive", parameter, "deterministic_enumerator",
            "braided-ty-v4-focused-real-gate@v1")
        batch = COMPLETION.complete_candidate(
            candidate_raw, root=temporary,
            source_mode="synthetic_regression")
    proposal_id = batch.proposal_ids[0]
    _reference, raw = batch.proposal(proposal_id)
    spec = CI.loads_exact_json(raw.decode("utf-8"))
    execution = VERIFICATION.verify_complete_presentation(batch, proposal_id)
    RECEIPT.validate_scoped(execution.receipt)
    assert execution.receipt["body"]["outcome"] == "PROVED"

    negative = copy.deepcopy(spec)
    negative["R"]["m|m|0"]["rat"][0] *= -1
    negative["cat"] += "-single-r-sign-negative-control"
    DBS.validate_spec_v3(negative)
    negative_reference, negative_raw = _subject(
        negative, "braided-ty-v4-focused-negative-control")
    negative_execution = CLOSED.execute_closed_presentation(
        negative_reference, negative_raw, "braided_fusion_category", scalar_only=True)
    RECEIPT.validate_scoped(negative_execution.receipt)
    assert negative_execution.receipt["body"]["outcome"] == "DISPROVED"
    return "independent positive and single-R-sign negative exact gates"


def main():
    _exercise_exact_root_contract()
    c4_status = _exercise_cyclic_four_fusion()
    parameters, constructions = _exercise_parameter_and_construction_contracts()
    _exercise_parameter_automorphism_quotient(parameters, constructions)
    _exercise_adapter_contract()
    exact_status = _exercise_real_verifier_gate()
    print(
        "autotqft.search.braided_ty_v4_test: exact 64-point "
        "normal-form denominator, complete 28/106/19 N/F/R materialization, "
        "strict source/ruleset/parameter bindings, exact 6-element GL(2,2) "
        "pullback with 20 parameter orbits, " + c4_status + ", and " + exact_status + " passed")


if __name__ == "__main__":
    main()
