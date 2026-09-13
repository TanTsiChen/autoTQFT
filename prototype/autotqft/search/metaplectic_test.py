#!/usr/bin/env python3
"""Focused exact controls for the fixed odd-metaplectic feasibility member."""

import copy
import os
from pathlib import Path
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.backends import julia_process as JULIA_PROCESS
from autotqft.evidence import finite_symmetry as EVIDENCE
from autotqft.search import candidate as CANDIDATE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from . import metaplectic as METAPLECTIC


_ROOT = Path(__file__).resolve().parents[3]
_DRIVER = _ROOT / "prototype" / "jl" / "odd_metaplectic_so5_generate.jl"


def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("odd-metaplectic contract accepted " + label)


def _primary_output():
    environment = VERIFY_ENVIRONMENT.scrub_source_blind(os.environ)
    command = JULIA_PROCESS.configured_julia_command(
        environment, _DRIVER, repo=_ROOT)
    completed = subprocess.run(
        command, cwd=_ROOT, env=environment, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=None, check=False)
    assert completed.returncode == 0
    return CI.loads_exact_json(completed.stdout.decode("utf-8"))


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
    assert len(ruleset["body"]["components"]) == len(
        METAPLECTIC._IMPLEMENTATION_FILES)

    bad_parameter = copy.deepcopy(parameter)
    bad_parameter["body"]["p"] = 3
    bad_parameter["parameter_id"] = METAPLECTIC._content_id(
        METAPLECTIC._PARAMETER_PREFIX, "PARAMETER", bad_parameter["body"])
    _rejects(
        lambda: METAPLECTIC.validate_parameter(bad_parameter),
        "a self-hashed parameter outside the fixed member")

    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "autotqft.search.metaplectic_test: PASS static fixed-member "
            "contracts; exact vertical UNRUN (Julia runtime unavailable)")
        return

    primary = _primary_output()
    construction = METAPLECTIC.construct_from_primary(parameter, primary)
    assert METAPLECTIC.validate_construction(
        construction, parameter=parameter) == construction
    spec = construction["body"]["spec"]
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (58, 725, 47)
    assert spec["F"]["phi1|phi1|phi1|phi1|1|1"] == {"rat": [1, 2]}
    assert spec["R"]["psi+|psi+|1"] == {"rat": [-1, 1]}

    bad_primary = copy.deepcopy(primary)
    bad_primary["spec"]["R"]["psi+|psi+|1"] = {"rat": [1, 1]}
    _rejects(
        lambda: METAPLECTIC.construct_from_primary(parameter, bad_primary),
        "a complete but formula-different primary output")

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
        "autotqft.search.metaplectic_test: PASS fixed=(2,1,1,1) "
        "N/F/R=58/725/47 exact_verifier=PROVED identity=SP2 "
        "retained_reopen=true authority=false")


if __name__ == "__main__":
    main()
