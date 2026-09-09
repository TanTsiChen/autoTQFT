"""Bounded input conformance to one pinned hu test worker, not an ED backend.

Every executed case has at most two cells and dimension 16. The probe maps
the complete interpreted operator, runs the original Julia worker, and uses
a separately hashed diagnostic copy to observe its unsorted diagonal.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tomllib

import sympy as sp

from .expressions import load
from .model import interpret


HU_COMMIT = "7c6329ed45817c318da4cd6b2d04760374198028"
HU_PATH = "lattice_numerics/harness/test/integration/planned_execution_summary.jl"
SOURCE_SHA256 = "56f48a7e399d73f44d821fab9ec2a6d3dba6d29c9f03415f37206e8964638677"
WORKER_SHA256 = "dc0df63f8cc92d4b91355d0614be074e336ff8963389084b0d13289db54254db"
MAX_DIMENSION = 16
TOLERANCE = 1e-12  # Absolute error in the candidate's declared energy unit.


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise AssertionError(message)


class UnsupportedWorker(ValueError):
    """A valid candidate is outside this consumer/probe's supported scope."""


@dataclass
class Binding:
    model: object
    reference_to_worker: list[int]
    bit_positions: list[int]
    matrix: sp.ImmutableMatrix  # Complete matrix in the worker basis.
    coefficients: tuple
    numeric_coefficients: tuple[float, ...]

    def view(self):
        return {
            "shape": self.model.geometry.shape,
            "dimension": self.model.dimension,
            "reference_to_worker_rows_zero_based": self.reference_to_worker,
            "factors": [{"reference_index": i, "factor": factor, "worker_bit": bit}
                        for i, (factor, bit) in enumerate(zip(self.model.geometry.factors, self.bit_positions))],
            "coefficient_order": ["onsite_bit_0", "onsite_bit_1", "intracell_density"],
            "exact_coefficients": list(map(str, self.coefficients)),
            "float64_coefficients": self.numeric_coefficients,
            "coefficient_absolute_errors": [float(abs(sp.Rational(y)-x))
                                            for x, y in zip(self.coefficients, self.numeric_coefficients)],
            "exact_diagonal_worker_order": [str(self.matrix[i, i]) for i in range(self.model.dimension)],
        }


def bind_worker(document):
    """Match a complete tiny operator, without relying on names or term syntax.

    This exhaustive finite check is a conformance probe, not a scalable
    compiler or proof of equivalence for other instances of the family.
    """
    model = interpret(document)
    if (model.geometry.dimension != 2 or len(model.geometry.positions) != 2 or
            any(model.spaces[s].dimension != 2 or model.spaces[s].parities != (1, 1)
                for s in model.assignment)):
        raise UnsupportedWorker("This probe maps only two ungraded binary factors per two-dimensional cell.")
    if model.dimension > MAX_DIMENSION:
        raise UnsupportedWorker("Probe budget: at most two cells / dimension 16; no basis was enumerated.")
    slots = {name: i for i, name in enumerate(model.geometry.positions)}
    bits = [2*(cell[0]+model.geometry.shape[0]*cell[1])+slots[name]
            for cell, name in model.geometry.factors]
    basis = list(model.full_basis())
    permutation = [sum(q << bit for q, bit in zip(state, bits)) for state in basis]
    check(sorted(permutation) == list(range(model.dimension)), "The basis map must be bijective.")
    inverse = [permutation.index(i) for i in range(model.dimension)]
    matrix = model.matrix(basis).extract(inverse, inverse)
    alpha, beta = matrix[1, 1], matrix[2, 2]
    gamma = sp.simplify(matrix[3, 3]-alpha-beta)
    coefficients = (alpha, beta, gamma)
    cell_count = math.prod(model.geometry.shape)
    for i in range(model.dimension):
        expected = sum(alpha*((i >> (2*c)) & 1) + beta*((i >> (2*c+1)) & 1) +
                       gamma*((i >> (2*c)) & 1)*((i >> (2*c+1)) & 1) for c in range(cell_count))
        for j in range(model.dimension):
            if sp.simplify(matrix[i, j]-(expected if i == j else 0)) != 0:
                raise UnsupportedWorker("The complete H does not match this worker's uniform intracell density formula.")
    numeric = []
    for coefficient in coefficients:
        if coefficient.is_real is not True:
            raise UnsupportedWorker("The worker requires real coefficients.")
        try:
            value = float(coefficient)
        except (OverflowError, ValueError) as error:
            raise UnsupportedWorker("Float64 coefficient conversion failed.") from error
        if not math.isfinite(value) or (value == 0 and coefficient != 0):
            raise UnsupportedWorker("Float64 coefficient overflow or nonzero-to-zero underflow.")
        numeric.append(value)
    return Binding(model, permutation, bits, matrix, coefficients, tuple(numeric))


def matrix_error(binding, observed):
    """Compare all entries; the pinned worker constructs Diagonal(observed)."""
    dimension = binding.model.dimension
    check(len(observed) == dimension and all(math.isfinite(x) for x in observed),
          "Missing or nonfinite matrix observation.")
    return max(float(abs(binding.matrix[i, j]-(sp.Rational(observed[i]) if i == j else 0)))
               for i in range(dimension) for j in range(dimension))


def controls(document):
    """Small valid candidates that this worker cannot consume, plus bad maps."""
    results = {}
    base = deepcopy(document)
    base["instance"]["shape"] = [2, 1]
    changes = {}
    offdiagonal = deepcopy(base)
    offdiagonal["local_spaces"]["Q"]["operators"]["x"] = {"matrix": [[0, 1], [1, 0]]}
    offdiagonal["terms"].append({"id": "extra", "domain": "cells", "coefficient": 1,
                               "operators": [["Q", "x", "a"]]})
    changes["offdiagonal_action"] = offdiagonal
    nonuniform = deepcopy(base)
    nonuniform["domains"]["one"] = deepcopy(nonuniform["domains"]["cells"])
    nonuniform["domains"]["one"]["anchors"] = [[0, 0]]
    nonuniform["terms"].append({"id": "extra", "domain": "one", "coefficient": 1,
                               "operators": [["Q", "n", "a"]]})
    changes["nonuniform_onsite"] = nonuniform
    crosscell = deepcopy(base)
    crosscell["domains"]["pair"] = {"members": ["a", "b"], "records": [{"id": "p", "members": {
        "a": {"basis": "A", "cell": [0, 0]}, "b": {"basis": "B", "cell": [1, 0]}}}]}
    crosscell["terms"].append({"id": "extra", "domain": "pair", "coefficient": 1,
                             "operators": [["Q", "n", "a"], ["Q", "n", "b"]]})
    changes["crosscell_density"] = crosscell
    shift = deepcopy(base)
    shift["terms"].append({"id": "extra", "domain": "cells", "coefficient": 1, "operators": []})
    changes["constant_shift"] = shift
    graded = deepcopy(base)
    graded["local_spaces"]["Q"]["parity"] = [1, -1]
    changes["graded_basis_unqualified"] = graded
    qutrit = deepcopy(base)
    qutrit["local_spaces"]["Q"] = {"basis": {"states": [0, 1, 2]},
                                  "operators": {"n": {"matrix": [[0, 0, 0], [0, 1, 0], [0, 0, 2]]}}}
    changes["nonbinary_space"] = qutrit
    over_budget = deepcopy(base)
    over_budget["instance"]["shape"] = [3, 1]
    changes["dimension_budget_before_basis"] = over_budget
    for name, value in (("float64_overflow", 10**400), ("float64_underflow", {"rational": [1, 10**400]})):
        changed = deepcopy(base)
        changed["instance"]["parameters"]["alpha"] = value
        changes[name] = changed
    for name, candidate in changes.items():
        interpret(candidate)  # Establish that rejection is consumer scope, not invalid syntax.
        try:
            bind_worker(candidate)
        except UnsupportedWorker as error:
            results[name] = {"candidate_valid": True, "consumer": "unsupported", "reason": str(error)}
        else:
            raise AssertionError(f"Unsupported-worker control was accepted: {name}")
    binding = bind_worker(base)
    observed = [float(binding.matrix[i, i]) for i in range(binding.model.dimension)]
    wrong = observed.copy()
    wrong[1], wrong[2] = wrong[2], wrong[1]
    check(sorted(wrong) == sorted(observed) and matrix_error(binding, wrong) > TOLERANCE,
          "The isospectral wrong-basis control must fail the complete matrix comparison.")
    results["isospectral_wrong_basis"] = {"spectrum_equal": True, "matrix_rejected": True}
    normalized = deepcopy(base)
    normalized["local_spaces"]["Q"]["operators"]["n"]["matrix"][1][1] = 2
    check(matrix_error(bind_worker(normalized), observed) > TOLERANCE,
          "Reusing parameter values after changing the operator normalization must fail.")
    results["wrong_operator_normalization"] = {"matrix_rejected": True}
    return results


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def write_toml(path, values):
    # The worker request uses only top-level strings, numbers and arrays.
    text = "".join(f"{key} = {json.dumps(value, allow_nan=False)}\n" for key, value in values.items())
    check(tomllib.loads(text) == values, "TOML request did not round-trip.")
    path.write_text(text)


def worker_sources(repository):
    source = subprocess.check_output(["git", "-C", str(repository), "show", f"{HU_COMMIT}:{HU_PATH}"])
    check(digest(source) == SOURCE_SHA256, "Pinned hu source bytes changed.")
    worker = (source.decode().split('const ANONYMOUS_NUMERICAL_WORKER = raw"""\n', 1)[1]
              .split('\n"""', 1)[0]+"\n").encode()
    check(digest(worker) == WORKER_SHA256, "Worker extraction changed its bytes.")
    marker = b'representation = configuration["representation"]\n'
    check(worker.count(marker) == 1, "Ambiguous diagnostic insertion point.")
    observation = (b'open(ARGS[3], "w") do io\n'
                   b'    TOML.print(io, Dict("diagonal" => diagonal); sorted=true)\nend\n')
    return {"original": worker, "diagnostic": worker.replace(marker, observation+marker)}


def run_case(name, document, root, sources, julia, project, runtime, environment):
    binding = bind_worker(document)
    print(f"{name}: {math.prod(binding.model.geometry.shape)} cells, dimension {binding.model.dimension}", flush=True)
    case = root / name
    (case / "inputs").mkdir(parents=True)
    write_json(case / "inputs/candidate.json", document)
    write_json(case / "inputs/basis-map.json", binding.view())
    alpha, beta, gamma = binding.numeric_coefficients
    worker_input = {"local_dimensions": [2, 2], "onsite_coefficients": [alpha, beta],
                    "interaction_coefficient": gamma, "clustering_window": 1e-6}
    write_toml(case / "inputs/parameters.toml", worker_input)
    snapshot = "# Derived worker input\n\n```toml\n"+(case / "inputs/parameters.toml").read_text()+"```\n"
    (case / "inputs/model.md").write_text(snapshot)
    snapshot_hash = digest((case / "inputs/model.md").read_bytes())
    outcomes = []
    for representation in ("diagonal_occupation_basis", "dense_occupation_basis"):
        outputs = {}
        for variant in sources:
            run_id = f"{representation}.{variant}"
            request = {"phase": "smoke", "execution_id": run_id, "size_id": name,
                       "lattice_size": list(binding.model.geometry.shape), "candidate_id": name,
                       "snapshot_file": "inputs/model.md", "model_snapshot_sha256": snapshot_hash,
                       "environment_id": "existing-julia-project", "representation": representation,
                       "method_family": "full diagonalization", "residual_tolerance": TOLERANCE}
            request_path = case / f"{run_id}.request.toml"
            output_path = case / f"{run_id}.result.toml"
            write_toml(request_path, request)
            command = [julia, "--startup-file=no", "--history-file=no", f"--project={project}",
                       str(root / f"{variant}.jl"), str(request_path), str(output_path)]
            observed_path = case / f"{run_id}.matrix.toml"
            if variant == "diagnostic":
                command.append(str(observed_path))
            with (case / f"{run_id}.log").open("w") as log:
                subprocess.run(command, cwd=case, env=environment, stdout=log, stderr=subprocess.STDOUT, check=True)
            result = tomllib.loads(output_path.read_text())
            for key in ("phase", "execution_id", "size_id", "lattice_size", "candidate_id",
                        "model_snapshot_sha256", "environment_id", "representation", "method_family"):
                check(result[key] == request[key], f"Worker result binding mismatch: {key}")
            check(result["implementation_identity"] == digest(sources[variant]), "Worker identity mismatch.")
            check(result["runtime_version"] == runtime["version"] and
                  result["runtime_lock_sha256"] == runtime["lock_sha256"], "Runtime identity mismatch.")
            check(result["hilbert_dimension"] == binding.model.dimension and
                  result["cell_count"] == math.prod(binding.model.geometry.shape), "Worker dimension mismatch.")
            check(result["independent_check_passed"] is True, "Worker tensor-product smoke check failed.")
            energies, residuals = result["energies"], result["residuals"]
            check(len(energies) == len(residuals) == binding.model.dimension and
                  all(math.isfinite(x) for x in energies+residuals) and
                  all(0 <= x <= TOLERANCE for x in residuals), "Incomplete or failed eigenpair residual checks.")
            exact_energies = sorted((binding.matrix[i, i] for i in range(binding.model.dimension)), key=float)
            spectrum_error = max(float(abs(sp.Rational(y)-x)) for x, y in zip(exact_energies, energies))
            check(spectrum_error <= TOLERANCE, "Worker spectrum disagrees with the exact candidate.")
            measurement = {"representation": representation, "variant": variant,
                           "spectrum_max_absolute_error": spectrum_error, "max_residual": max(residuals)}
            if variant == "diagnostic":
                error = matrix_error(binding, tomllib.loads(observed_path.read_text())["diagonal"])
                check(error <= TOLERANCE, "Worker matrix disagrees with the exact candidate in the mapped basis.")
                measurement["matrix_entries_checked"] = binding.model.dimension**2
                measurement["matrix_max_absolute_error"] = error
            outcomes.append(measurement)
            outputs[variant] = result
            print(f"  {run_id}: PASS", flush=True)
        check(outputs["original"]["energies"] == outputs["diagnostic"]["energies"],
              "The observation copy changed the original worker's spectrum.")
    check(digest((case / "inputs/model.md").read_bytes()) == snapshot_hash, "Worker input changed during execution.")
    return {"case": name, **binding.view(), "candidate_sha256": digest((case / "inputs/candidate.json").read_bytes()),
            "worker_snapshot_sha256": snapshot_hash, "runs": outcomes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hu-repository", type=Path, required=True, help="Read-only repository containing the pinned commit")
    parser.add_argument("--output", type=Path, required=True, help="Fresh directory outside the checkout")
    parser.add_argument("--julia", default=os.environ.get("JULIA_BIN"))
    parser.add_argument("--project", default=os.environ.get("JULIA_VERIFY_PROJECT"))
    args = parser.parse_args()
    if not args.julia or not args.project:
        parser.error("Supply --julia and --project, or JULIA_BIN and JULIA_VERIFY_PROJECT.")
    checkout = Path(__file__).resolve().parents[3]
    root, project = args.output.resolve(), Path(args.project).resolve()
    if root.is_relative_to(checkout) or root.exists():
        parser.error("--output must be a fresh directory outside this checkout.")
    sources = worker_sources(args.hu_repository)
    document = load(checkout / "docs/design/examples/binary-cell-model.json")
    control_results = controls(document)
    print(f"{len(control_results)} scope/mutation controls: PASS; no eigensolve", flush=True)
    environment = dict(os.environ, JULIA_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                       OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", JULIA_PKG_OFFLINE="true")
    runtime_code = ('using SHA,TOML; TOML.print(stdout, Dict("version"=>string(VERSION), '
                    '"lock_sha256"=>bytes2hex(sha256(read(Base.project_file_manifest_path(Base.active_project()))))))')
    runtime = tomllib.loads(subprocess.check_output(
        [args.julia, "--startup-file=no", "--history-file=no", f"--project={project}", "-e", runtime_code],
        env=environment, text=True))
    root.mkdir(parents=True)
    for variant, source in sources.items():
        (root / f"{variant}.jl").write_bytes(source)
    # Preserve the exact local interpreter/probe sources used by this bounded run.
    (root / "python-source").mkdir()
    for source in Path(__file__).parent.glob("*.py"):
        (root / "python-source" / source.name).write_bytes(source.read_bytes())
    cases = {}
    cases["one_cell"] = deepcopy(document)
    cases["one_cell"]["instance"]["shape"] = [1, 1]
    cases["two_cells_reordered"] = deepcopy(document)
    cases["two_cells_reordered"]["reference_order"] = {"axes": [0, 1], "basis": ["B", "A"]}
    cases["two_cells_reordered"]["instance"]["parameters"] = {
        "alpha": {"rational": [1, 3]}, "beta": {"rational": [-2, 5]}, "gamma": {"rational": [3, 7]}}
    cases["two_cells_normalized"] = deepcopy(document)
    cases["two_cells_normalized"]["instance"]["shape"] = [1, 2]
    cases["two_cells_normalized"]["local_spaces"]["Q"]["operators"]["n"]["matrix"][1][1] = 2
    outcomes = [run_case(name, candidate, root, sources, args.julia, project, runtime, environment)
                for name, candidate in cases.items()]
    summary = {"scope": "tiny binary-cell worker input conformance; no low-energy TQFT assessment",
               "hu_commit": HU_COMMIT, "hu_source_path": HU_PATH, "hu_source_sha256": SOURCE_SHA256,
               "worker_sha256": {name: digest(data) for name, data in sources.items()},
               "runtime": runtime, "max_dimension": MAX_DIMENSION, "absolute_tolerance": TOLERANCE,
               "source_sha256": {p.name: digest(p.read_bytes()) for p in sorted((root / "python-source").glob("*.py"))},
               "controls": control_results, "cases": outcomes, "status": "PASS"}
    write_json(root / "summary.json", summary)
    print("PASS: 12 worker executions; every H has dimension <= 16. See summary.json.", flush=True)


if __name__ == "__main__":
    main()
