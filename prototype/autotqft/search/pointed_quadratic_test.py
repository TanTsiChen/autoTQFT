#!/usr/bin/env python3
"""Exact finite-abelian quadratic-form constructor controls."""

from __future__ import annotations

import argparse
from collections import Counter
import copy
import hashlib
from itertools import product
import os
from pathlib import Path
import subprocess
import tempfile
import time

import canonical_identity as CI
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import finite_symmetry as EVIDENCE
from autotqft.search import candidate as CANDIDATE
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import finite_symmetry as VERIFICATION
from . import pointed_quadratic as POINTED_QUADRATIC
from . import pointed_quadratic_s2 as S2
from . import pointed_quadratic_z3_z3 as POINTED_Z3_Z3


PROTOTYPE = Path(__file__).resolve().parents[2]
V4 = POINTED_QUADRATIC.V4
Z2_Z4 = POINTED_QUADRATIC.Z2_Z4
Z3_Z3 = POINTED_Z3_Z3.CONSTRUCTOR
_V4_SPEC_LIST_SHA256 = (
    "db48349d65997ccc6602d0dc86a1a10984b7e587f69ef89cb9c0975404c25837")


def _rejects(action, label):
    try:
        action()
    except POINTED_QUADRATIC.PointedQuadraticRejected:
        return
    raise AssertionError("pointed quadratic constructor accepted " + label)


def _s2_rejects(action, label):
    try:
        action()
    except S2.PointedQuadraticS2Rejected:
        return
    raise AssertionError("pointed quadratic S2 plan accepted " + label)


def _write_source(
        root, parameter, constructor,
        producer_kind="deterministic_enumerator"):
    payload_file = "parameter.json"
    candidate_file = "candidate.json"
    (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
    candidate = CANDIDATE.build_parameter_candidate(
        os.fspath(root), payload_file, constructor.PARAMETER_SCHEMA,
        "symmetry_coordinate", producer_kind,
        constructor.PRODUCER_RULESET)
    raw = CI.canonical_bytes(candidate)
    (root / candidate_file).write_bytes(raw)
    return raw


def _z2_z4_parameter_orbit_audit(control_construction):
    """Independently quotient the finite parameter cover by Aut(Z/2 x Z/4)."""
    body = Z2_Z4.stratum_document()["body"]
    coordinates = tuple(
        tuple(row["coordinate"]) for row in body["label_coordinates"])
    coordinate_index = {
        coordinate: index for index, coordinate in enumerate(coordinates)}

    def add(left, right):
        return ((left[0] + right[0]) % 2, (left[1] + right[1]) % 4)

    def scale(multiplier, value):
        return ((multiplier * value[0]) % 2,
                (multiplier * value[1]) % 4)

    def apply(images, value):
        return add(scale(value[0], images[0]),
                   scale(value[1], images[1]))

    automorphisms = []
    for images in product(coordinates, repeat=2):
        if scale(2, images[0]) != (0, 0):
            continue
        if scale(4, images[1]) != (0, 0):
            continue
        mapping = tuple(apply(images, value) for value in coordinates)
        if len(set(mapping)) != len(coordinates):
            continue
        assert all(
            apply(images, add(left, right)) ==
            add(apply(images, left), apply(images, right))
            for left in coordinates for right in coordinates)
        automorphisms.append(mapping)
    assert len(set(automorphisms)) == len(automorphisms) == 8

    signatures = {}
    for row in body["parameter_points"]:
        p0, p1 = row["p_parameters"]
        q01 = row["q01_parameter"]
        signature = tuple(
            (2 * p0 * x0 * x0 + p1 * x1 * x1 +
             4 * q01 * x0 * x1) % 8
            for x0, x1 in coordinates)
        assert signature not in signatures
        signatures[signature] = row["parameter_code"]
    assert len(signatures) == 64
    control_signature = next(
        signature for signature, code in signatures.items()
        if code == "p11-q1")
    assert list(control_signature) == control_construction["body"][
        "structural_checks"]["quadratic_trace_zeta8_exponents"]

    action = {}
    for signature, code in signatures.items():
        action[code] = frozenset(
            signatures[tuple(
                signature[coordinate_index[image]] for image in mapping)]
            for mapping in automorphisms)
    assert all(action[mate] == orbit for orbit in action.values()
               for mate in orbit)
    orbits = {orbit for orbit in action.values()}
    histogram = Counter(map(len, orbits))
    assert len(orbits) == 30
    assert histogram == Counter({1: 8, 2: 16, 4: 6})
    control_orbit = action["p11-q1"]
    assert control_orbit == frozenset({
        "p11-q1", "p17-q0", "p31-q0", "p37-q1"})
    s2_plan = S2.validate_plan(S2.build_plan())
    denominator = s2_plan["body"]["finite_denominator"]
    plan_orbits = {
        frozenset(row["member_codes"])
        for row in denominator["eligible_orbits"]}
    plan_orbits.add(frozenset(denominator["reserved_observed_control_orbit"][
        "member_codes"]))
    assert plan_orbits == orbits
    # A fresh plan binds its current constructor, not a historical code hash.
    # The independently computed orbit cover above is the scientific control.
    misbound = copy.deepcopy(s2_plan)
    misbound["plan_id"] += "-changed"
    _s2_rejects(lambda: S2.validate_plan(misbound), "a changed plan binding")
    assert denominator["source_parameter_count"] == 64
    assert denominator["automorphism_count"] == 8
    assert denominator["automorphism_orbit_count"] == 30
    assert denominator["eligible_source_parameter_count"] == 60
    assert denominator["eligible_orbit_count"] == 29
    # Retired S2 still owns recorded finite accounting, not new model trials.
    response_schema = CI.loads_exact_json(S2._RESPONSE_SCHEMA_PATH.read_text())
    assert response_schema["properties"]["parameter_codes"]["items"]["enum"] == (
        s2_plan["body"]["proposal_methods"]["llm_guided"]["allowed_parameter_codes"])
    for withheld in control_orbit:
        assert withheld not in response_schema["properties"]["parameter_codes"]["items"]["enum"]
    rows = S2._slots({"parameter_codes": ["p00-q1", "p24-q1", "p32-q1", "p00-q1"]})
    for row in rows:
        row["braided_category_identity_id"] = "synthetic-" + row["parameter_code"]
    assert S2._comparison(rows) == {
        "terminal_slots_per_arm": {"deterministic_control": 4, "llm_guided": 4},
        "repeated_parameter_slots_per_arm": {"deterministic_control": 0, "llm_guided": 1},
        "distinct_identity_count_per_arm": {"deterministic_control": 4, "llm_guided": 3},
        "shared_identity_count": 1, "deterministic_only_identity_count": 3,
        "llm_only_identity_count": 2, "method_advantage_claimed": False,
        "external_novelty_computed": False, "permanent_method_share_selected": False}
    assert s2_plan["body"]["proposal_budget"] == {
        "proposal_slots_per_arm": 4,
        "total_proposal_slots": 8,
        "feedback_round_count": 0,
        "repeated_slots_retained_in_denominator": True,
        "deterministic_floor_slots": 4,
        "permanent_method_share_selected": False,
    }
    assert s2_plan["body"]["proposal_methods"][
        "deterministic_control"]["parameter_codes"] == [
            "p00-q0", "p24-q1", "p01-q1", "p15-q0"]
    assert s2_plan["body"]["execution_state"] == {
        "source_blind_generation_opened": False,
        "terminal_results_observed": 0,
        "scientific_verdict": "NONE",
    }
    mutated = copy.deepcopy(s2_plan)
    mutated["body"]["proposal_budget"]["proposal_slots_per_arm"] = 5
    _s2_rejects(lambda: S2.validate_plan(mutated), "a changed slot budget")
    return {
        "automorphism_count": len(automorphisms),
        "parameter_point_count": len(signatures),
        "parameter_orbit_count": len(orbits),
        "orbit_size_histogram": {
            str(size): count for size, count in sorted(histogram.items())},
        "control_parameter_code": "p11-q1",
        "sample_mate_parameter_code": "p17-q0",
        "control_orbit": sorted(control_orbit),
    }


def _local_controls():
    stratum = V4.stratum_document()
    body = stratum["body"]
    assert body["parameter_count"] == 32
    assert body["nontrivial_associator_parameter_count"] == 24
    assert body["source_parameter_domain_exactly_enumerated"] is True
    assert body["automorphism_quotient_computed"] is False
    assert body["sp2_identity_partition_computed"] is False
    assert body["external_novelty_computed"] is False
    assert [row["ordinal"] for row in body["parameter_points"]] == list(
        range(1, 33))
    assert len({row["parameter_code"] for row in body["parameter_points"]}) == 32

    ruleset = V4.ruleset_document()
    assert ruleset["body"]["parameter_point_count"] == 32
    assert ruleset["body"]["scientific_sources"][0]["reference_id"] == (
        V4.SCIENTIFIC_REFERENCE_ID)
    assert ruleset["body"]["authorities"] == dict(
        V4._FALSE_AUTHORITIES)

    parameters = V4.all_parameters()
    assert len(parameters) == 32
    assert len({parameter["parameter_id"] for parameter in parameters}) == 32
    constructions = [V4.construct(parameter) for parameter in parameters]
    assert hashlib.sha256(CI.canonical_bytes([
        row["body"]["spec"] for row in constructions
    ])).hexdigest() == _V4_SPEC_LIST_SHA256
    assert len({row["construction_id"] for row in constructions}) == 32
    assert len({
        CI.canonical_bytes(row["body"]["spec"])
        for row in constructions
    }) == 32
    assert sum(
        row["body"]["structural_checks"]["nontrivial_associator"]
        for row in constructions) == 24

    for construction in constructions:
        construction_body = construction["body"]
        spec = construction_body["spec"]
        checks = construction_body["structural_checks"]
        assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
            16, 27, 9)
        assert checks["group_product_checks"] == 16
        assert checks["associativity_checks"] == 64
        assert checks["normalized_cocycle_checks"] == 192
        assert checks["normalized_braiding_checks"] == 32
        assert checks["pentagon_cocycle_checks"] == 256
        assert checks["left_hexagon_checks"] == 64
        assert checks["right_hexagon_checks"] == 64
        assert checks["solver_invoked"] is False
        assert checks["ordinary_category_verifier_invoked"] is False
        assert construction_body["coordinate_closure"] == (
            "complete-exact-nfr-materialized-unverified")
        assert construction_body["authorities"] == dict(
            V4._FALSE_AUTHORITIES)

    semion_factor = V4.construct(
        V4.build_parameter([1, 0], 0))["body"]["spec"]
    assert semion_factor["F"]["e1|e1|e1|e1|0|0"] == {
        "rat": [-1, 1]}
    assert semion_factor["R"]["e1|e1|0"] == {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    anti_semion_factor = V4.construct(
        V4.build_parameter([3, 0], 0))["body"]["spec"]
    assert anti_semion_factor["F"]["e1|e1|e1|e1|0|0"] == {
        "rat": [-1, 1]}
    assert anti_semion_factor["R"]["e1|e1|0"]["root_index"] == 1
    cross_term = V4.construct(
        V4.build_parameter([0, 0], 1))["body"]["spec"]
    assert cross_term["R"]["e1|e2|e12"] == {"rat": [-1, 1]}
    assert cross_term["R"]["e2|e1|e12"] == {"rat": [1, 1]}

    _rejects(lambda: V4.build_parameter([0, 4], 0),
             "an out-of-range p parameter")
    _rejects(lambda: V4.build_parameter([0, 0], 2),
             "an out-of-range q parameter")
    _rejects(lambda: V4.build_parameter({"p0": 0, "p1": 0}, 0),
             "a non-list p parameter")

    changed_parameter = copy.deepcopy(parameters[0])
    changed_parameter["body"]["q01_parameter"] = 1
    _rejects(lambda: V4.validate_parameter(changed_parameter),
             "changed parameter bytes under the old identity")
    changed_construction = copy.deepcopy(constructions[0])
    changed_construction["body"]["spec"]["R"]["e1|e1|0"] = {
        "rat": [-1, 1]}
    _rejects(lambda: V4.validate_construction(
        changed_construction, parameter=parameters[0]),
        "changed complete coordinates")
    _rejects(lambda: V4.validate_construction(constructions[0]),
             "a construction without its exact parameter")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-quadratic-v4-adapter-") as temporary:
        root = Path(temporary)
        parameter = V4.build_parameter([1, 3], 1)
        candidate_raw = _write_source(root, parameter, V4)
        batch = COMPLETION.complete_pointed_quadratic_v4(
            candidate_raw, root=os.fspath(root))
        assert len(batch.proposal_ids) == 1
        proposal_id = batch.proposal_ids[0]
        proposal_reference, proposal_raw = batch.proposal(proposal_id)
        proposal_spec = CI.loads_exact_json(proposal_raw.decode("utf-8"))
        assert proposal_reference["artifact_id"] == proposal_id
        assert (len(proposal_spec["N"]), len(proposal_spec["F"]),
                len(proposal_spec["R"])) == (16, 27, 9)
        assert batch.request["body"]["solver_route_profile"] == (
            V4.CONSTRUCTOR_ROUTE)
        assert batch.bundle["body"]["materialization_accounting"][
            "emitted_distinct_proposals"] == 1

        original_execute = CLOSED.execute_closed_presentation
        calls = []

        def fake_execute(reference, raw, profile, *, environment=None, scalar_only=False):
            assert profile == "braided_fusion_category" and scalar_only is True
            calls.append((reference, raw, environment))
            return "POINTED_QUADRATIC_V4_VERIFIED"

        CLOSED.execute_closed_presentation = fake_execute
        try:
            try:
                VERIFICATION.verify_complete_presentation(
                    batch, proposal_id,
                    environment={"AUTOTQFT_TEST": "quadratic-v4"})
            except VERIFICATION.FiniteSymmetryVerificationRejected:
                pass
            else:
                raise AssertionError(
                    "finite-symmetry verification accepted an untyped result")
        finally:
            CLOSED.execute_closed_presentation = original_execute
        assert len(calls) == 1
        assert calls[0][0] == proposal_reference
        assert calls[0][1] == proposal_raw
        assert calls[0][2] == {"AUTOTQFT_TEST": "quadratic-v4"}

    z2_z4_stratum = Z2_Z4.stratum_document()
    z2_z4_body = z2_z4_stratum["body"]
    assert z2_z4_body["group_decomposition"] == ["Z/2", "Z/4"]
    assert z2_z4_body["parameter_count"] == 64
    assert z2_z4_body["nontrivial_associator_parameter_count"] == 48
    assert z2_z4_body["parameter_ranges"] == {
        "p_parameters_by_coordinate": [[0, 1, 2, 3], list(range(8))],
        "q01_parameter": [0, 1],
    }
    assert z2_z4_body["label_coordinates"][0] == {
        "label": "0", "coordinate": [0, 0]}
    assert z2_z4_body["label_coordinates"][-1] == {
        "label": "e1+3e2", "coordinate": [1, 3]}
    assert z2_z4_body["development_control_parameter_codes"] == ["p11-q1"]
    assert z2_z4_body["source_blind_search_opened"] is False
    assert z2_z4_body["source_parameter_domain_exactly_enumerated"] is True
    assert z2_z4_body["automorphism_quotient_computed"] is False
    assert z2_z4_body["sp2_identity_partition_computed"] is False
    assert z2_z4_body["external_novelty_computed"] is False
    z2_z4_parameters = Z2_Z4.all_parameters()
    assert len(z2_z4_parameters) == 64
    assert len({row["parameter_id"] for row in z2_z4_parameters}) == 64

    z2_z4_control = Z2_Z4.construct(Z2_Z4.build_parameter([1, 1], 1))
    z2_z4_spec = z2_z4_control["body"]["spec"]
    z2_z4_checks = z2_z4_control["body"]["structural_checks"]
    assert (len(z2_z4_spec["N"]), len(z2_z4_spec["F"]),
            len(z2_z4_spec["R"])) == (64, 343, 49)
    assert z2_z4_spec["F"]["e2|3e2|e2|e2|0|0"] == {"rat": [-1, 1]}
    assert z2_z4_spec["R"]["e2|e2|2e2"] == {
        "coeffs": [1, 0, 0, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 4,
    }
    assert z2_z4_spec["R"]["e1|e2|e1+e2"] == {"rat": [-1, 1]}
    assert z2_z4_spec["R"]["e2|e1|e1+e2"] == {"rat": [1, 1]}
    assert z2_z4_checks["group_product_checks"] == 64
    assert z2_z4_checks["associativity_checks"] == 512
    assert z2_z4_checks["normalized_cocycle_checks"] == 1536
    assert z2_z4_checks["normalized_braiding_checks"] == 128
    assert z2_z4_checks["pentagon_cocycle_checks"] == 4096
    assert z2_z4_checks["left_hexagon_checks"] == 512
    assert z2_z4_checks["right_hexagon_checks"] == 512
    assert z2_z4_checks["solver_invoked"] is False
    assert z2_z4_checks["ordinary_category_verifier_invoked"] is False

    _rejects(lambda: Z2_Z4.build_parameter([4, 0], 0),
             "an out-of-range Z2 p parameter")
    _rejects(lambda: Z2_Z4.build_parameter([0, 8], 0),
             "an out-of-range Z4 p parameter")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-quadratic-z2-z4-adapter-") as temporary:
        root = Path(temporary)
        candidate_raw = _write_source(
            root, Z2_Z4.build_parameter([1, 1], 1), Z2_Z4,
            producer_kind="deterministic_constructor")
        batch = COMPLETION.complete_pointed_quadratic_z2_z4(
            candidate_raw, root=os.fspath(root))
        assert len(batch.proposal_ids) == 1
        proposal_id = batch.proposal_ids[0]
        _reference, raw = batch.proposal(proposal_id)
        completed = CI.loads_exact_json(raw.decode("utf-8"))
        assert (len(completed["N"]), len(completed["F"]),
                len(completed["R"])) == (64, 343, 49)
        assert batch.request["body"]["solver_route_profile"] == (
            Z2_Z4.CONSTRUCTOR_ROUTE)

    z3_z3_body = Z3_Z3.stratum_document()["body"]
    assert z3_z3_body["group_decomposition"] == ["Z/3", "Z/3"]
    assert z3_z3_body["parameter_count"] == 27
    assert z3_z3_body["nontrivial_associator_parameter_count"] == 0
    assert z3_z3_body["parameter_ranges"] == {
        "p_parameters_by_coordinate": [list(range(3)), list(range(3))],
        "q01_parameter": list(range(3)),
    }
    assert z3_z3_body["development_control_parameter_codes"] == ["p11-q0"]
    assert z3_z3_body["source_blind_search_opened"] is False
    z3_z3_parameters = Z3_Z3.all_parameters()
    assert len(z3_z3_parameters) == 27
    assert len({row["parameter_id"] for row in z3_z3_parameters}) == 27

    z3_z3_control = Z3_Z3.construct(Z3_Z3.build_parameter([1, 1], 0))
    z3_z3_spec = z3_z3_control["body"]["spec"]
    z3_z3_checks = z3_z3_control["body"]["structural_checks"]
    assert (len(z3_z3_spec["N"]), len(z3_z3_spec["F"]),
            len(z3_z3_spec["R"])) == (81, 512, 64)
    assert z3_z3_spec["F"]["e1|e1|e1|0|2e1|2e1"] == {"rat": [1, 1]}
    assert z3_z3_spec["R"]["e1|e1|2e1"] == {
        "coeffs": [1, 1, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    assert z3_z3_spec["R"]["2e1|e1|0"]["root_index"] == 1
    assert z3_z3_checks["group_product_checks"] == 81
    assert z3_z3_checks["associativity_checks"] == 729
    assert z3_z3_checks["normalized_cocycle_checks"] == 2187
    assert z3_z3_checks["normalized_braiding_checks"] == 162
    assert z3_z3_checks["pentagon_cocycle_checks"] == 6561
    assert z3_z3_checks["left_hexagon_checks"] == 729
    assert z3_z3_checks["right_hexagon_checks"] == 729
    coordinates = [
        tuple(row["coordinate"]) for row in z3_z3_body["label_coordinates"]]
    assert all(any(
        (2 * x[0] * y[0] + 2 * x[1] * y[1]) % 3
        for y in coordinates) for x in coordinates[1:])

    _rejects(lambda: Z3_Z3.build_parameter([3, 0], 0),
             "an out-of-range first Z3 p parameter")
    _rejects(lambda: Z3_Z3.build_parameter([0, 0], 3),
             "an out-of-range Z3 cross parameter")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-quadratic-z3-z3-adapter-") as temporary:
        root = Path(temporary)
        candidate_raw = _write_source(
            root, Z3_Z3.build_parameter([1, 1], 0), Z3_Z3,
            producer_kind="deterministic_constructor")
        batch = COMPLETION.complete_pointed_quadratic_z3_z3(
            candidate_raw, root=os.fspath(root))
        proposal_id = batch.proposal_ids[0]
        _reference, raw = batch.proposal(proposal_id)
        completed = CI.loads_exact_json(raw.decode("utf-8"))
        assert (len(completed["N"]), len(completed["F"]),
                len(completed["R"])) == (81, 512, 64)
        assert batch.request["body"]["solver_route_profile"] == (
            Z3_Z3.CONSTRUCTOR_ROUTE)

    return constructions, z2_z4_control, z3_z3_control


def _julia_controls(constructions, z2_z4_control, z3_z3_control):
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise AssertionError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for --julia")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-quadratic-v4-julia-") as temporary:
        root = Path(temporary)
        rows = []
        for ordinal, construction in enumerate(constructions, start=1):
            path = root / ("point-%02d.json" % ordinal)
            path.write_bytes(CI.canonical_bytes(construction["body"]["spec"]))
            rows.append({"path": os.fspath(path), "expected": "PROVED"})

        mutation = copy.deepcopy(
            V4.construct(
                V4.build_parameter([1, 0], 0))["body"]["spec"])
        mutation["R"]["e1|e1|0"] = {"rat": [1, 1]}
        mutation_path = root / "semion-r-mutation.json"
        mutation_path.write_bytes(CI.canonical_bytes(mutation))
        rows.append({
            "path": os.fspath(mutation_path),
            "expected": "DISPROVED",
        })
        z2_z4_path = root / "z2-z4-control.json"
        z2_z4_path.write_bytes(CI.canonical_bytes(
            z2_z4_control["body"]["spec"]))
        rows.append({"path": os.fspath(z2_z4_path), "expected": "PROVED"})
        z2_z4_mutation = copy.deepcopy(z2_z4_control["body"]["spec"])
        z2_z4_mutation["R"]["e2|e2|2e2"] = {"rat": [1, 1]}
        z2_z4_mutation_path = root / "z2-z4-r-mutation.json"
        z2_z4_mutation_path.write_bytes(CI.canonical_bytes(z2_z4_mutation))
        rows.append({
            "path": os.fspath(z2_z4_mutation_path),
            "expected": "DISPROVED",
        })
        z3_z3_path = root / "z3-z3-control.json"
        z3_z3_path.write_bytes(CI.canonical_bytes(
            z3_z3_control["body"]["spec"]))
        rows.append({"path": os.fspath(z3_z3_path), "expected": "PROVED"})
        z3_z3_mutation = copy.deepcopy(z3_z3_control["body"]["spec"])
        z3_z3_mutation["R"]["e1|e1|2e1"] = {"rat": [1, 1]}
        z3_z3_mutation_path = root / "z3-z3-r-mutation.json"
        z3_z3_mutation_path.write_bytes(CI.canonical_bytes(z3_z3_mutation))
        rows.append({
            "path": os.fspath(z3_z3_mutation_path),
            "expected": "DISPROVED",
        })
        manifest_path = root / "manifest.json"
        manifest_path.write_bytes(CI.canonical_bytes({
            "schema": "pointed-quadratic-verifier-manifest@test-v1",
            "expected_counts": {"PROVED": 34, "DISPROVED": 3},
            "rows": rows,
        }))
        result = subprocess.run(
            [julia, "--startup-file=no", "--history-file=no",
             "--project=" + project,
             os.fspath(PROTOTYPE / "jl" /
                       "pointed_quadratic_verifier_driver.jl"),
             os.fspath(manifest_path)],
            cwd=PROTOTYPE, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, check=False)
        if result.returncode != 0:
            raise AssertionError(
                "pointed quadratic Julia verifier failed:\n" +
                result.stdout + result.stderr)
        assert result.stdout.strip() == (
            "pointed_quadratic_verifier_driver: PASS "
            "proved=34 disproved=3")


def _real_z2_z4_member(output_directory, p_parameters, q01_parameter):
    started = time.monotonic_ns()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-z2-z4-real-source-") as temporary:
        source = Path(temporary)
        _write_source(
            source,
            Z2_Z4.build_parameter(p_parameters, q01_parameter), Z2_Z4,
            producer_kind="deterministic_constructor")
        summary = EVIDENCE.run_real(
            "candidate.json", source_root=os.fspath(source),
            output_directory=output_directory, environment=os.environ.copy())
    assert EVIDENCE.reopen(output_directory) == summary
    assert summary["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
    assert summary["complete_exact_nfr_materialized"] is True
    assert summary["public_durable_reopen_passed"] is True
    spec = CI.loads_exact_json(
        (Path(output_directory) / "SPEC.json").read_text(encoding="utf-8"))
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (64, 343, 49)
    assert all(summary[key] is False for key in (
        "scientific_authority", "category_identity_authority",
        "external_comparison_authority", "novelty_authority",
        "release_authority", "product_authority"))
    return summary, time.monotonic_ns() - started


def _real_z2_z4_control(output_directory):
    _real_z2_z4_member(output_directory, [1, 1], 1)


def _real_z3_z3_control(output_directory):
    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-z3-z3-real-source-") as temporary:
        source = Path(temporary)
        _write_source(
            source, Z3_Z3.build_parameter([1, 1], 0), Z3_Z3,
            producer_kind="deterministic_constructor")
        summary = EVIDENCE.run_real(
            "candidate.json", source_root=os.fspath(source),
            output_directory=output_directory, environment=os.environ.copy())
    assert EVIDENCE.reopen(output_directory) == summary
    assert summary["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
    assert summary["complete_exact_nfr_materialized"] is True
    assert summary["public_durable_reopen_passed"] is True
    spec = CI.loads_exact_json(
        (Path(output_directory) / "SPEC.json").read_text(encoding="utf-8"))
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (81, 512, 64)
    assert all(summary[key] is False for key in (
        "scientific_authority", "category_identity_authority",
        "external_comparison_authority", "novelty_authority",
        "release_authority", "product_authority"))
    print("z3_z3_real_control " + CI.canonical_json(summary))


def _real_z2_z4_orbit_audit(output_directory, parameter_audit):
    root = Path(output_directory).absolute()
    root.mkdir()
    control, control_elapsed = _real_z2_z4_member(
        root / "p11-q1", [1, 1], 1)
    mate, mate_elapsed = _real_z2_z4_member(
        root / "p17-q0", [1, 7], 0)
    assert (control["braided_category_identity_id"] ==
            mate["braided_category_identity_id"])
    observation = {
        "parameter_audit": parameter_audit,
        "members": [
            {
                "parameter_code": "p11-q1",
                "result_id": control["result_id"],
                "braided_category_identity_id":
                    control["braided_category_identity_id"],
                "elapsed_nanoseconds": control_elapsed,
            },
            {
                "parameter_code": "p17-q0",
                "result_id": mate["result_id"],
                "braided_category_identity_id":
                    mate["braided_category_identity_id"],
                "elapsed_nanoseconds": mate_elapsed,
            },
        ],
        "sample_mate_identity_agreement": True,
    }
    print(
        "z2_z4_parameter_orbit_real_audit " +
        CI.canonical_bytes(observation).decode("utf-8"))


def main():
    parser = argparse.ArgumentParser(
        description="check finite-abelian pointed quadratic constructors")
    parser.add_argument("--julia", action="store_true")
    real = parser.add_mutually_exclusive_group()
    real.add_argument("--real-z2-z4")
    real.add_argument("--real-z3-z3")
    real.add_argument("--real-z2-z4-orbit-audit")
    options = parser.parse_args()
    constructions, z2_z4_control, z3_z3_control = _local_controls()
    parameter_audit = _z2_z4_parameter_orbit_audit(z2_z4_control)
    if options.julia:
        _julia_controls(constructions, z2_z4_control, z3_z3_control)
    if options.real_z2_z4:
        _real_z2_z4_control(options.real_z2_z4)
    if options.real_z3_z3:
        _real_z3_z3_control(options.real_z3_z3)
    if options.real_z2_z4_orbit_audit:
        _real_z2_z4_orbit_audit(
            options.real_z2_z4_orbit_audit, parameter_audit)
    print(
        "autotqft.search.pointed_quadratic_test: PASS v4_points=32 "
        "v4_spec_bytes_unchanged=true z2_z4_domain_points=64 "
        "z2_z4_automorphisms=8 z2_z4_parameter_orbits=30 "
        "z2_z4_development_controls=1 complete_nfr=true adapter=true "
        "z3_z3_domain_points=27 z3_z3_development_controls=1 "
        "s2_eligible_orbits=29 s2_slots=4+4 s2_opened=false "
        "julia=%s real_z2_z4=%s real_z3_z3=%s "
        "real_z2_z4_orbit_audit=%s authority=false" % (
            str(options.julia).lower(),
            str(bool(options.real_z2_z4)).lower(),
            str(bool(options.real_z3_z3)).lower(),
            str(bool(options.real_z2_z4_orbit_audit)).lower()))


if __name__ == "__main__":
    main()
