#!/usr/bin/env python3
"""Exact 32-point, adapter, negative, and opt-in Julia verifier controls."""

from __future__ import annotations

import copy
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import canonical_identity as CI
from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.search import candidate as CANDIDATE
from autotqft.verification import closed_scalar as CLOSED
from autotqft.verification import finite_symmetry as VERIFICATION
from . import pointed_quadratic_v4 as QUADRATIC


PROTOTYPE = Path(__file__).resolve().parents[2]


def _rejects(action, label):
    try:
        action()
    except QUADRATIC.PointedQuadraticV4Rejected:
        return
    raise AssertionError("pointed quadratic V4 accepted " + label)


def _write_source(root, parameter):
    payload_file = "parameter.json"
    candidate_file = "candidate.json"
    (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
    candidate = CANDIDATE.build_parameter_candidate(
        os.fspath(root), payload_file, QUADRATIC.PARAMETER_SCHEMA,
        "symmetry_coordinate", "deterministic_enumerator",
        "v4-quadratic-form-lexicographic@v1")
    raw = CI.canonical_bytes(candidate)
    (root / candidate_file).write_bytes(raw)
    return raw


def _local_controls():
    stratum = QUADRATIC.stratum_document()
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

    ruleset = QUADRATIC.ruleset_document()
    assert ruleset["body"]["parameter_point_count"] == 32
    assert ruleset["body"]["scientific_sources"][0]["reference_id"] == (
        QUADRATIC.SCIENTIFIC_REFERENCE_ID)
    assert ruleset["body"]["authorities"] == dict(
        QUADRATIC._FALSE_AUTHORITIES)

    parameters = QUADRATIC.all_parameters()
    assert len(parameters) == 32
    assert len({parameter["parameter_id"] for parameter in parameters}) == 32
    constructions = [QUADRATIC.construct(parameter) for parameter in parameters]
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
            QUADRATIC._FALSE_AUTHORITIES)

    semion_factor = QUADRATIC.construct(
        QUADRATIC.build_parameter([1, 0], 0))["body"]["spec"]
    assert semion_factor["F"]["e1|e1|e1|e1|0|0"] == {
        "rat": [-1, 1]}
    assert semion_factor["R"]["e1|e1|0"] == {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    anti_semion_factor = QUADRATIC.construct(
        QUADRATIC.build_parameter([3, 0], 0))["body"]["spec"]
    assert anti_semion_factor["F"]["e1|e1|e1|e1|0|0"] == {
        "rat": [-1, 1]}
    assert anti_semion_factor["R"]["e1|e1|0"]["root_index"] == 1
    cross_term = QUADRATIC.construct(
        QUADRATIC.build_parameter([0, 0], 1))["body"]["spec"]
    assert cross_term["R"]["e1|e2|e12"] == {"rat": [-1, 1]}
    assert cross_term["R"]["e2|e1|e12"] == {"rat": [1, 1]}

    _rejects(lambda: QUADRATIC.build_parameter([0, 4], 0),
             "an out-of-range p parameter")
    _rejects(lambda: QUADRATIC.build_parameter([0, 0], 2),
             "an out-of-range q parameter")
    _rejects(lambda: QUADRATIC.build_parameter({"p0": 0, "p1": 0}, 0),
             "a non-list p parameter")

    changed_parameter = copy.deepcopy(parameters[0])
    changed_parameter["body"]["q01_parameter"] = 1
    _rejects(lambda: QUADRATIC.validate_parameter(changed_parameter),
             "changed parameter bytes under the old identity")
    changed_construction = copy.deepcopy(constructions[0])
    changed_construction["body"]["spec"]["R"]["e1|e1|0"] = {
        "rat": [-1, 1]}
    _rejects(lambda: QUADRATIC.validate_construction(
        changed_construction, parameter=parameters[0]),
        "changed complete coordinates")
    _rejects(lambda: QUADRATIC.validate_construction(constructions[0]),
             "a construction without its exact parameter")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-pointed-quadratic-v4-adapter-") as temporary:
        root = Path(temporary)
        parameter = QUADRATIC.build_parameter([1, 3], 1)
        candidate_raw = _write_source(root, parameter)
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
            QUADRATIC.CONSTRUCTOR_ROUTE)
        assert batch.bundle["body"]["materialization_accounting"][
            "emitted_distinct_proposals"] == 1

        original_execute = CLOSED.execute
        calls = []

        def fake_execute(reference, raw, *, environment=None):
            calls.append((reference, raw, environment))
            return "POINTED_QUADRATIC_V4_VERIFIED"

        CLOSED.execute = fake_execute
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
            CLOSED.execute = original_execute
        assert len(calls) == 1
        assert calls[0][0] == proposal_reference
        assert calls[0][1] == proposal_raw
        assert calls[0][2] == {"AUTOTQFT_TEST": "quadratic-v4"}

    return constructions


def _julia_controls(constructions):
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
            QUADRATIC.construct(
                QUADRATIC.build_parameter([1, 0], 0))["body"]["spec"])
        mutation["R"]["e1|e1|0"] = {"rat": [1, 1]}
        mutation_path = root / "semion-r-mutation.json"
        mutation_path.write_bytes(CI.canonical_bytes(mutation))
        rows.append({
            "path": os.fspath(mutation_path),
            "expected": "DISPROVED",
        })
        manifest_path = root / "manifest.json"
        manifest_path.write_bytes(CI.canonical_bytes({
            "schema": "pointed-quadratic-v4-verifier-manifest@test-v1",
            "rows": rows,
        }))
        result = subprocess.run(
            [julia, "--startup-file=no", "--history-file=no",
             "--project=" + project,
             os.fspath(PROTOTYPE / "jl" /
                       "pointed_quadratic_v4_verifier_driver.jl"),
             os.fspath(manifest_path)],
            cwd=PROTOTYPE, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, check=False)
        if result.returncode != 0:
            raise AssertionError(
                "pointed quadratic V4 Julia verifier failed:\n" +
                result.stdout + result.stderr)
        assert result.stdout.strip() == (
            "pointed_quadratic_v4_verifier_driver: PASS "
            "proved=32 disproved=1")


def main():
    constructions = _local_controls()
    run_julia = sys.argv[1:] == ["--julia"]
    if sys.argv[1:] not in ([], ["--julia"]):
        raise SystemExit(
            "usage: python -m autotqft.search.pointed_quadratic_v4_test "
            "[--julia]")
    if run_julia:
        _julia_controls(constructions)
    print(
        "autotqft.search.pointed_quadratic_v4_test: PASS points=32 "
        "nontrivial_associator=24 complete_nfr=true local_pentagon=256 "
        "local_hexagons=64+64 adapter=true julia=%s authority=false" %
        str(run_julia).lower())


if __name__ == "__main__":
    main()
