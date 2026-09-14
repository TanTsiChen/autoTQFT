#!/usr/bin/env python3
"""Declared quantum-group inputs and complete SO(5)2 mathematical controls."""

import copy
import os
from pathlib import Path
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.evidence import finite_symmetry as EVIDENCE
from autotqft.search import candidate as CANDIDATE
from autotqft.completion import quantum_group as MATERIALIZER
from . import quantum_group as QUANTUM_GROUP

METAPLECTIC = QUANTUM_GROUP.SO5




def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("odd-metaplectic contract accepted " + label)


def _write_source(root, parameter):
    parameter_file = "metaplectic-parameter.json"
    candidate_file = "metaplectic-candidate.json"
    (root / parameter_file).write_bytes(CI.canonical_bytes(parameter))
    candidate = CANDIDATE.build_parameter_candidate(
        root, parameter_file, METAPLECTIC.PARAMETER_SCHEMA,
        "symmetry_coordinate", "deterministic_constructor",
        "fixed-odd-metaplectic-formula-feasibility@v1")
    (root / candidate_file).write_bytes(CI.canonical_bytes(candidate))
    return candidate_file


def main():
    parameter = METAPLECTIC.build_parameter()
    assert METAPLECTIC.validate_parameter(parameter) == parameter
    assert {name: parameter["body"][name]
            for name in ("p", "r", "kappa", "lambda")} == {
                "p": 2, "r": 1, "kappa": 1, "lambda": 1}
    assert METAPLECTIC.stratum_document()["body"]["parameter_count"] == 1
    ruleset = METAPLECTIC.ruleset_document()
    assert ruleset["body"]["formula_source"] == (
        "Ardonne_Finch_Titsworth_metaplectic_FR@arxiv_1608_03762v2")
    assert "components" not in ruleset["body"]
    for level in range(1, 5):
        selected = QUANTUM_GROUP.A1.build_parameter(level=level)
        assert QUANTUM_GROUP.A1.validate_parameter(selected) == selected
        assert selected["body"]["point_ordinal"] == level
    for level in (0, 5, -1, True, 1.0, "1"):
        _rejects(lambda: QUANTUM_GROUP.A1.build_parameter(level=level), "off-window A1 input")

    bad_parameter = copy.deepcopy(parameter)
    bad_parameter["body"]["p"] = 3
    bad_parameter = METAPLECTIC._document("parameter", bad_parameter["body"])
    _rejects(
        lambda: METAPLECTIC.validate_parameter(bad_parameter),
        "a self-hashed parameter outside the fixed member")

    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "autotqft.search.quantum_group_test: PASS static declared-domain "
            "contracts; exact vertical UNRUN (Julia runtime unavailable)")
        return

    primary = MATERIALIZER.metaplectic_primary()
    construction = METAPLECTIC.construct_from_primary(parameter, primary)
    assert construction["body"]["scientific_verdict"] == "NONE"
    spec = construction["body"]["spec"]
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (58, 725, 47)
    assert spec["F"]["phi1|phi1|phi1|phi1|1|1"] == {"rat": [1, 2]}
    assert spec["R"]["psi+|psi+|1"] == {"rat": [-1, 1]}

    bad_primary = copy.deepcopy(primary)
    bad_primary["spec"]["R"]["psi+|psi+|1"] = {"rat": [1, 1]}
    # An output hash is not a verifier. The complete supplied proposal is
    # untrusted; the ordinary mathematical checker must catch this R defect.
    bad = METAPLECTIC.construct_from_primary(parameter, bad_primary)
    from autotqft.verification import closed_object as CLOSED
    raw = CI.canonical_bytes(bad["body"]["spec"])
    execution = CLOSED.execute_closed_presentation(
        REFERENCE.build("quantum-group-bad-R", "spec@v3", raw), raw,
        "braided_fusion_category", scalar_only=True)
    assert execution.receipt["body"]["outcome"] == "DISPROVED"
    missing = copy.deepcopy(primary)
    missing["spec"]["F"].pop(next(iter(missing["spec"]["F"])))
    _rejects(lambda: METAPLECTIC.construct_from_primary(parameter, missing), "missing admissible F")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-metaplectic-test-") as temporary:
        root = Path(temporary)
        candidate_file = _write_source(root, parameter)
        output = root / "retained"
        result = EVIDENCE.run_real(
            candidate_file, source_root=root, output_directory=output,
            environment=os.environ.copy())
        assert EVIDENCE.reopen(output) == result
        retained = EVIDENCE.inspect_retained_result(output, result)
        assert retained["complete_spec_raw"] == CI.canonical_bytes(spec)
        assert result["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
        assert result["complete_exact_nfr_materialized"] is True
        assert result["public_durable_reopen_passed"] is True

    print(
        "autotqft.search.quantum_group_test: PASS fixed=(2,1,1,1) "
        "N/F/R=58/725/47 exact_verifier=PROVED identity=SP2 "
        "retained_reopen=true authority=false")


if __name__ == "__main__":
    main()
