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
from autotqft.evidence.category_contract import fusion_coefficients
from autotqft.verification import environment as ENV, scalar_spec as SPEC

_REPO = Path(__file__).resolve().parents[3]
_DRIVER = _REPO / "prototype" / "jl" / "quantum_group_generate.jl"

_SO5_LABELS = ("1", "epsilon", "phi1", "phi2", "psi+", "psi-")


def fusion_rows(level):
    """Return the exact nonzero A1 level-k fusion rows."""
    if type(level) is not int or level <= 0:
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


def _so5_fusion_rows():
    def product(left, right):
        if left == "1":
            return [right]
        if right == "1":
            return [left]
        if left == right == "epsilon":
            return ["1"]
        if left == "epsilon" or right == "epsilon":
            other = right if left == "epsilon" else left
            if other.startswith("phi"):
                return [other]
            return ["psi-" if other == "psi+" else "psi+"]
        if left.startswith("phi") and right.startswith("phi"):
            i, j = int(left[-1]), int(right[-1])
            g = lambda value: min(value % 5, 5 - value % 5)
            outputs = (
                ["1", "epsilon", "phi%d" % g(2*i)] if i == j else
                ["phi%d" % g(i-j), "phi%d" % g(i+j)])
            return sorted(set(outputs), key=_SO5_LABELS.index)
        if left.startswith("phi") or right.startswith("phi"):
            return ["psi+", "psi-"]
        return (
            ["1", "phi1", "phi2"] if left == right else
            ["epsilon", "phi1", "phi2"])
    return [
        [left, right, output, 1]
        for left in _SO5_LABELS for right in _SO5_LABELS
        for output in product(left, right)
    ]


def _native_spec(family, *arguments, environment=None, launch_observer=None):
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
        raise RuntimeError("exact quantum-group materializer failed: " +
                           JULIA.process_failure_detail(process.returncode, stderr))
    return SPEC.validate_complete(CI.loads_exact_json(stdout.decode("utf-8")))


def generate_a1(level, *, environment=None, launch_observer=None):
    """Construct complete positive-chiral A1 level-k N/F/R, without validity authority."""
    if type(level) is not int or level <= 0:
        raise ValueError("A1 level must be a positive integer")
    spec = _native_spec("a1", str(level), environment=environment,
                        launch_observer=launch_observer)
    if (spec["labels"] != [str(label) for label in range(level + 1)] or
            spec["unit"] != "0" or
            fusion_coefficients(spec["labels"], spec["N"]) !=
            fusion_coefficients(spec["labels"], fusion_rows(level))):
        raise ValueError("A1 complete fusion input changed")
    return spec


def generate_so5(*, environment=None):
    """Construct the fixed complete SO(5)2 member, without validity authority."""
    spec = _native_spec("so5", environment=environment)
    if (spec["labels"] != list(_SO5_LABELS) or spec["unit"] != "1" or
            fusion_coefficients(spec["labels"], spec["N"]) !=
            fusion_coefficients(spec["labels"], _so5_fusion_rows())):
        raise ValueError("SO(5)2 complete fusion input changed")
    return spec
