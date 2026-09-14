"""Existing exact A1/WZW and fixed SO(5)2 formula materializers.

Python owns launch, source-blind inputs and complete scalar shape. The two
native mathematical kernels remain distinct from the canonical verifier and
independent replay. Positive integral A1 construction has no family cutoff;
the public search window is selected separately.
"""

import os
from pathlib import Path
import subprocess

from autotqft.backends import julia_process as JULIA
from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as ENV, scalar_spec as SPEC

_REPO = Path(__file__).resolve().parents[3]
_DRIVER = _REPO / "prototype" / "jl" / "quantum_group_generate.jl"

RULESET = "a1-wzw-q6j-fr@v1"
DATA_PROFILE = "COMPLETE_EXACT_N_F_R"
PRIMARY_SCHEMA = "symmetry-a1-s1-primary-output@v1"


FORMULA_CONTRACT = {
    "label_convention": "doubled_spins_0_through_level",
    "root_convention":
        "zeta=exp(2*pi*i/(8*(level+2)));q=zeta^4",
    "q_integer_convention":
        "[n]=(q^n-q^(-n))/(q-q^(-1))",
    "F_index_convention":
        "F[a|b|c|d|e|f]=[F^{abc}_d]_{e,f}",
    "F_gauge":
        "(-1)^((a+b+c+d)/2)*sqrt([e+1][f+1])*q6j(a,b,e;c,d,f);positive_triangle_square_roots",
    "R_index_convention": "R[a|b|c]=R^{ab}_c",
    "R_orientation":
        "(-1)^((a+b-c)/2)*zeta^(c(c+2)-a(a+2)-b(b+2))",
}


PRODUCER_CHECKS = {
    "exact_level_fusion_rule": True,
    "complete_allowed_nonunit_F_key_universe": True,
    "complete_allowed_nonunit_R_key_universe": True,
    "positive_qfactorials_fix_square_root_gauge": True,
    "pentagon_or_hexagon_authority_claimed": False,
}


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def fusion_rows(level):
    """Return the exact nonzero A1 level-k fusion rows."""
    if not _is_int(level) or level <= 0:
        raise ValueError("A1 level must be a positive integer")
    return [
        [str(left), str(right), str(target), 1]
        for left in range(level + 1)
        for right in range(level + 1)
        for target in range(level + 1)
        if (
            (left + right + target) % 2 == 0 and
            abs(left - right) <= target <=
            min(left + right, 2 * level - left - right))
    ]


def _validate_algnum(value):
    if not isinstance(value, dict):
        raise ValueError("A1 exact algebraic value is not an object")
    fields = set(value)
    if fields == {"rat"}:
        pair = value["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(item) for item in pair) or
                pair[1] <= 0):
            raise ValueError("A1 exact rational value is malformed")
        return value
    if fields == {"coeffs", "root_order", "root_index"}:
        coefficients = value["coeffs"]
        if (
                not isinstance(coefficients, list) or
                len(coefficients) < 3 or
                not all(_is_int(item) for item in coefficients) or
                coefficients[-1] <= 0 or
                value["root_order"] !=
                    "real_imag_lex_exact@v1" or
                not _is_int(value["root_index"]) or
                not 1 <= value["root_index"] < len(coefficients)):
            raise ValueError("A1 indexed exact algebraic value is malformed")
        return value
    raise ValueError("A1 exact algebraic value uses an unsupported field set")


def validate_primary_output(output, expected_level=None):
    required = {
        "schema", "level", "standard_zeta",
        "qfactorial_index_max", "spec", "coverage",
        "producer_checks",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != PRIMARY_SCHEMA or
            not _is_int(output.get("level")) or
            output["level"] <= 0 or
            (expected_level is not None and
             output["level"] != expected_level) or
            output.get("qfactorial_index_max") !=
                2 * output["level"] + 1 or
            output.get("producer_checks") != PRODUCER_CHECKS):
        raise ValueError("invalid A1 S1 primary output")
    _validate_algnum(output["standard_zeta"])
    SPEC.validate_complete(output["spec"])
    level = output["level"]
    spec = output["spec"]
    if (
            spec["indexing"] != "scalar@v1" or
            spec["ring"] != "A1-level-%d-fusion-ring" % level or
            spec["cat"] !=
                "A1-level-%d-positive-q6j-gauge" % level or
            spec["labels"] != [str(label) for label in range(level + 1)] or
            spec["unit"] != "0" or
            spec["N"] != fusion_rows(level) or
            spec["unrecognised"] != [] or
            spec["multiplicity_free"] is not True):
        raise ValueError("A1 S1 primary spec envelope changed")
    coverage = output["coverage"]
    expected_coverage = {
        "fusion_nonzero_row_count": len(spec["N"]),
        "required_all_nonunit_F_key_count": len(spec["F"]),
        "emitted_all_nonunit_F_key_count": len(spec["F"]),
        "required_all_nonunit_R_key_count": len(spec["R"]),
        "emitted_all_nonunit_R_key_count": len(spec["R"]),
    }
    if coverage != expected_coverage:
        raise ValueError("A1 S1 primary coverage statement is inconsistent")
    CI.canonical_bytes(output)
    return output


def _native_primary(family, *arguments, environment=None, launch_observer=None):
    environment = ENV.scrub_source_blind(os.environ if environment is None else environment)
    command = JULIA.configured_julia_command(
        environment, _DRIVER, family, *arguments, repo=_REPO)
    if launch_observer is not None and not callable(launch_observer):
        raise TypeError("quantum-group launch observer is not callable")
    process = subprocess.Popen(command, cwd=_REPO, env=environment,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        if launch_observer is not None:
            launch_observer()
        stdout, stderr = process.communicate()
    except BaseException:
        if process.poll() is None:
            process.terminate()
        process.communicate()
        raise
    if process.returncode:
        raise ValueError("exact quantum-group materializer failed: " + stderr.decode(errors="replace").strip())
    return CI.loads_exact_json(stdout.decode("utf-8"))


def generate_primary(level, *, environment=None, launch_observer=None):
    """Construct complete positive-chiral A1 level-k N/F/R, without validity authority."""
    if not _is_int(level) or level <= 0:
        raise ValueError("A1 level must be a positive integer")
    output = _native_primary("a1", str(level), environment=environment,
                             launch_observer=launch_observer)
    return validate_primary_output(output, expected_level=level)


def metaplectic_primary(*, environment=None):
    """Return the fixed SO(5)2 formula output for the ordinary proposal owner."""
    return _native_primary("so5", environment=environment)
