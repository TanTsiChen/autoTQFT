"""Standalone D numerical producer/reopener for a reviewed C execution stage.

The archive contains the physical model, returned states and diagnostics. It
does not use the shared complete-spectrum writer or mint a phase verdict.
Reopening checks bound bytes, physical basis and all returned eigenpairs; it
does not rerun empirical start/block comparisons or establish missing indices.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path
import resource
import sys
import zipfile

from autotqft.lattice.expressions import load
from autotqft.realization.numerical_input import prepare_numerical_input


FILES = ("physical.json", "summary.json", "states.npz")


def validate_metadata(physical, summary, manifest):
    """Check the archive's declared scope without loading states or a solver.

    Callers separately check file bindings. This does not reexecute pair or
    empirical stability checks; those remain the bound producer's evidence.
    """
    if (manifest["format"] != "matrix-free-low-energy-run@v1" or
            set(manifest["files"]) != set(FILES) or prepare_numerical_input(physical) != physical):
        raise ValueError("Unexpected low-energy archive definition or inventory.")
    quality, energies = summary["quality"], summary["energies"]
    if (type(summary["dimension"]) is not int or summary["dimension"] < 1 or
            type(summary["returned_count"]) is not int or
            not 0 <= summary["returned_count"] <= summary["dimension"] or
            not isinstance(energies, list) or len(energies) != summary["returned_count"] or
            any(type(x) not in (int, float) or not math.isfinite(x) for x in energies) or
            any(b < a for a, b in zip(energies, energies[1:])) or
            quality["coverage"] != "unresolved" or quality["ordered_energy_error_estimate"] is not None or
            summary["method"] != "scipy.sparse.linalg.lobpcg_matrix_free_block"):
        raise ValueError("Low-energy archive changed its returned-frame scope.")
    if ((quality["status"] == "passed_returned_pair_checks" and not energies) or
            (quality["status"] == "failed_returned_pair_checks" and energies) or
            quality["status"] not in {"passed_returned_pair_checks", "failed_returned_pair_checks"}):
        raise ValueError("Unsupported low-energy frame disposition.")


def _encoded(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode()


def _binding(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular numerical artifact file.")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {"sha256": digest.hexdigest(), "byte_count": path.stat().st_size}


def save(result, directory):
    """Publish a fresh archive through this producer; never overwrite a run."""
    import numpy as np
    from autotqft.realization import matrix_free
    if not isinstance(result.matrix, matrix_free.Hamiltonian):
        raise ValueError("This producer is scoped to the matrix-free consumer.")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "physical.json").write_bytes(_encoded(prepare_numerical_input(result.model.document)))
    (directory / "summary.json").write_bytes(_encoded(result.summary()))
    with (directory / "states.npz").open("xb") as stream:
        np.savez(stream, energies=result.energies, states=result.states)
    manifest = {"format": "matrix-free-low-energy-run@v1",
                "files": {name: _binding(directory / name) for name in FILES},
                "scope": "returned states and source-bound diagnostics; no lowest-index or phase certificate"}
    (directory / "manifest.json").write_bytes(_encoded(manifest))
    return _binding(directory / "manifest.json")


def reopen(directory, *, expected_manifest_sha256, memory_bytes, observer=None):
    """Recheck a bound returned frame, without an eigensolve or global matrix.

    The caller binds the manifest through retained execution evidence. A
    producer-local digest alone is not independent authenticity or science.
    """
    import numpy as np
    from autotqft.realization import low_energy as low, matrix_free
    from autotqft.realization.dense_reference import ReferenceUnavailable

    directory = Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Expected a regular numerical archive directory.")
    if _binding(directory / "manifest.json")["sha256"] != expected_manifest_sha256:
        raise ValueError("Numerical manifest binding mismatch.")
    manifest = json.loads((directory / "manifest.json").read_bytes())
    if (manifest["format"] != "matrix-free-low-energy-run@v1" or set(manifest["files"]) != set(FILES)
            or {p.name for p in directory.iterdir()} != {*FILES, "manifest.json"}):
        raise ValueError("Unexpected numerical archive inventory.")
    for name in FILES:
        if _binding(directory / name) != manifest["files"][name]:
            raise ValueError("Numerical artifact binding mismatch: " + name)
    physical = load(directory / "physical.json")
    if prepare_numerical_input(physical) != physical:
        raise ValueError("Archive input is not the normalized physical-only document.")
    summary = json.loads((directory / "summary.json").read_bytes())
    validate_metadata(physical, summary, manifest)
    with zipfile.ZipFile(directory / "states.npz") as archive:
        unpacked = sum(entry.file_size for entry in archive.infolist())
    if type(memory_bytes) is not int or unpacked * 6 + low.RUNTIME_ALLOWANCE_BYTES > memory_bytes:
        raise ReferenceUnavailable("Returned-frame reopening exceeds its memory allocation.")
    operator = matrix_free.compile_hamiltonian(physical, memory_bytes=memory_bytes, observer=observer)
    with np.load(directory / "states.npz", allow_pickle=False) as archive:
        if set(archive.files) != {"energies", "states"}:
            raise ValueError("Unexpected numerical array inventory.")
        energies, states = archive["energies"], archive["states"]
    if (energies.dtype != np.float64 or states.dtype != np.complex128
            or energies.ndim != 1 or states.shape != (operator.shape[0], len(energies))
            or summary["dimension"] != operator.shape[0] or summary["returned_count"] != len(energies)
            or summary["energies"] != energies.tolist()
            or summary["quality"]["coverage"] != "unresolved"
            or summary["quality"]["ordered_energy_error_estimate"] is not None):
        raise ValueError("Numerical frame shape, type, energies or claim scope mismatch.")
    result = low.LowEnergyResult(operator.model, operator, energies, states, summary["quality"],
                                summary["costs"], summary["attempts"], summary["window"],
                                producer_versions={name: summary[name] for name in
                                                   ("scipy_version", "numpy_version")})
    if summary["basis"] != json.loads(_encoded(result.summary()["basis"])):
        raise ValueError("Numerical physical basis mismatch.")
    passed = summary["quality"]["status"] == "passed_returned_pair_checks"
    if passed:
        quality = low.validate_pairs(operator, energies, states, tolerance=summary["quality"]["tolerance"])
        if not np.allclose(quality["residuals"], summary["quality"]["residuals"], rtol=1e-5, atol=1e-12):
            raise ValueError("Reopened eigenpair residuals disagree with the retained diagnostics.")
    elif len(energies) or summary["quality"]["status"] != "failed_returned_pair_checks":
        raise ValueError("Unsupported failed-frame disposition.")
    return result, {"manifest_sha256": expected_manifest_sha256,
        "status": "returned_pairs_revalidated" if passed else "failed_attempt_reopened",
        "returned_count": len(energies), "dimension": operator.shape[0],
        "spectral_coverage": "unresolved", "global_matrix_materialized": False,
        "stability": "bound producer diagnostic retained; start/block comparisons not reexecuted"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    solve = commands.add_parser("solve")
    solve.add_argument("--input", type=Path, required=True)
    solve.add_argument("--options", type=Path, required=True)
    solve.add_argument("--output", type=Path, required=True)
    read = commands.add_parser("reopen")
    read.add_argument("--result", type=Path, required=True)
    read.add_argument("--binding", type=Path, required=True)
    read.add_argument("--memory-bytes", type=int, required=True)
    read.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    observer = lambda event: print(json.dumps(event, sort_keys=True, allow_nan=False), flush=True)
    if arguments.command == "solve":
        from autotqft.realization import low_energy as low
        document = load(arguments.input)
        options = json.loads(arguments.options.read_bytes())
        result = low.solve_matrix_free(document, observer=observer, **options)
        binding = save(result, arguments.output)
        with arguments.output.with_suffix(".binding.json").open("xb") as stream:
            stream.write(_encoded(binding))
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        observer({"phase": "result_saved", "returned_count": len(result.energies),
                  "window": result.window, "peak_rss_bytes": peak if sys.platform == "darwin" else peak * 1024})
    else:
        binding = json.loads(arguments.binding.read_bytes())
        _, checked = reopen(arguments.result, expected_manifest_sha256=binding["sha256"],
                            memory_bytes=arguments.memory_bytes, observer=observer)
        with arguments.output.open("xb") as stream:
            stream.write(_encoded(checked))
        observer({"phase": "result_reopened", **checked})


if __name__ == "__main__":
    main()
