"""Standalone D numerical producer/reopener for a reviewed C execution stage.

The archive contains the physical model, returned states and diagnostics. It
does not use the shared complete-spectrum writer or mint a phase verdict.
Loading checks bound bytes, physical basis and double-precision array metadata.
Explicit reopening also revalidates returned eigenpairs; neither operation
reruns empirical start/block comparisons or establishes missing indices.
"""

import argparse
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import sys
import zipfile

from autotqft.lattice.expressions import load
from autotqft.realization.numerical_input import prepare_numerical_input


FILES = ("physical.json", "summary.json", "states.npz")
ARCHIVED_METHODS = {"standard_hermitian_low_energy_matrix_free", "standard_hermitian_low_energy_sparse",
                       "standard_hermitian_low_energy_sparse_verified_sector",
                       "scipy.sparse.linalg.lobpcg_matrix_free_block", "adaptive_matrix_free_block",
                       "scipy.sparse.linalg.lobpcg_sparse_block", "adaptive_sparse_block",
                       "scipy.linalg.eigh_complete_sector"}


def validate_interval_counts(summary):
    """Validate count/frame joins using bound metadata, without doing a count."""
    counts = summary["quality"].get("interval_count_evidence")
    if counts is None:
        return {}
    block_method = counts.get("method") == "clifford_blocks_exact_integer_congruence_and_norm_bound"
    majorana_method = counts.get("method") == "cubic_pauli_majorana_complete_parity_and_exact_intervals"
    if (counts.get("method") not in {"commuting_pauli_reference_and_exact_norm_bound",
                                    "clifford_blocks_exact_integer_congruence_and_norm_bound",
                                    "cubic_pauli_majorana_complete_parity_and_exact_intervals"} or
            counts.get("status") not in {"unavailable", "counted_reference"} or
            counts.get("eigensolver_data_consumed") is not (block_method or majorana_method) or
            type(counts.get("frame_conflict")) is not bool):
        raise ValueError("Unexpected interval-count evidence scope.")
    if block_method and (counts.get("physical_eigensolver_data_consumed") is not False or
                         counts.get("verification") != "exact_integer_congruence_diagonal_dominance"):
        raise ValueError("Unexpected exact block-count verification scope.")
    intervals = counts["intervals"]
    if counts["status"] == "unavailable":
        if counts["counted_sectors"] != 0 or intervals or counts["frame_checks"]:
            raise ValueError("An unavailable count acquired interval evidence.")
    elif (counts["dimension"] != summary["dimension"] or
          type(counts["reference_rank"]) is not int or not 0 <= counts["reference_rank"] < summary["dimension"].bit_length() or
          counts["counted_sectors"] != counts["total_sectors"] or
          counts["total_sectors"] != 2**counts["reference_rank"] or
          not 1 <= counts["counted_sectors"] <= counts["max_sectors"] or
          counts["total_sectors"] * counts["sector_multiplicity"] != counts["dimension"]):
        raise ValueError("The count lost its complete physical denominator.")
    if majorana_method:
        if (counts.get("physical_eigensolver_data_consumed") is not False or
                counts.get("verification") != "integer_congruence_cluster_bounds_and_complete_parity_order_statistics"):
            raise ValueError("Unexpected exact Majorana-count verification scope.")
        if counts['status'] == 'counted_reference':
            n = counts.get('single_particle_dimension')
            if (type(n) is not int or n < 4 or n % 2 or 2**n != summary['dimension'] or
                    counts.get('reference_rank') != n//2+1 or
                    counts.get('parity_projection') != 'global_bond_relation_and_exact_pfaffian' or
                    counts.get('counted_physical_states') != summary['dimension'] or
                    type(counts.get('requested_count')) is not int or
                    not 1 <= counts['requested_count'] <= summary['dimension'] or
                    counts.get('order_statistics') != min(counts['requested_count']+1, summary['dimension']) or
                    type(counts.get('zero_mode_sectors')) is not int or
                    not 0 <= counts['zero_mode_sectors'] <= counts['counted_sectors'] or
                    counts.get('rounding_bits') != 40):
                raise ValueError("The Majorana count lost parity or complete order-statistic accounting.")

    def rational(encoded):
        pair = encoded["rational"]
        if (len(pair) != 2 or any(type(v) is not int for v in pair) or pair[1] <= 0):
            raise ValueError("Invalid exact interval endpoint.")
        return Fraction(*pair)

    previous, by_q = 0, {}
    for row in intervals:
        q = row["count"]
        inside, cut, outside = [rational(row[key]) for key in
                               ("inside_upper_bound", "threshold", "outside_lower_bound")]
        if (type(q) is not int or not previous < q < summary["dimension"] or
                row["status"] != "exact_interval_count" or not inside < cut < outside or
                rational(row["gap_lower_bound"]) != outside - inside):
            raise ValueError("Invalid counted interval or ordering.")
        if block_method and (row.get("reference_threshold_counts") != [q, q] or
                             type(row.get("minimum_dominance_numerator")) is not int or
                             row["minimum_dominance_numerator"] <= 0):
            raise ValueError("Exact block count lost a threshold or strict dominance.")
        if majorana_method and q > counts['requested_count']:
            raise ValueError("The Majorana count exceeded its declared prefix scope.")
        previous, by_q[q] = q, row
    checks = counts["frame_checks"]
    passed = summary["quality"]["status"] == "passed_returned_pair_checks"
    if [r["count"] for r in checks] != (list(by_q) if passed else []):
        raise ValueError("Counted interval/frame comparison inventory changed.")
    for check in checks:
        q = check["count"]
        if check["threshold"] != by_q[q]["threshold"]:
            raise ValueError("The numerical check moved its counted threshold.")
        cut = float(rational(check["threshold"]))
        conversion = summary["quality"]["coefficient_conversion_operator_norm_error_estimate"]
        pairs = list(zip(summary["energies"], summary["quality"]["residuals"]))
        factor = 1.
        defect = summary["quality"]["orthonormality_frobenius_error"]
        span_rule = "span_orthonormalization_factor" in check
        if span_rule:
            factor = 1/math.sqrt(1-defect) if 0 <= defect < 1 else None
            if check["span_orthonormalization_factor"] != factor:
                raise ValueError("Counted-subspace normalization changed its frame bound.")
        elif summary["window"].get("subspace_precision_rule") == "covered_gap_residual_estimate":
            raise ValueError("Counted-subspace precision lost its frame normalization bound.")
        below = sum(e + (r*factor + conversion) < cut for e, r in pairs) if factor is not None else 0
        above = sum(e - (r*factor + conversion) > cut for e, r in pairs) if factor is not None else 0
        ambiguous = len(pairs) - below - above
        conflict = not ambiguous and (below > q or (above > 0 and below < q))
        if (check["returned_below"] != below or check["returned_above"] != above or
                check["ambiguous"] != ambiguous or
                (check["status"] == "count_conflict") != conflict or
                check["status"] not in {"count_conflict", "unresolved", "counted_subspace_numerically_checked",
                                        "returned_window_ends_inside_counted_interval"}):
            raise ValueError("Count evidence contradicts its returned frame.")
        expected = "count_conflict" if conflict else "unresolved"
        tolerance = check["subspace_tolerance"]
        if type(tolerance) not in (int, float) or not math.isfinite(tolerance) or tolerance <= 0:
            raise ValueError("Invalid counted-subspace tolerance.")
        leakage = None
        if not conflict and not ambiguous and below == q:
            separation = float(rational(by_q[q]["outside_lower_bound"])) - pairs[q-1][0] - conversion
            if check.get("exterior_separation_lower_estimate") != separation:
                raise ValueError("The subspace comparison changed its exterior separation.")
            if separation > 0 and factor is not None:
                scale = math.sqrt(1+defect) if span_rule else 1.
                leakage = math.sqrt(math.fsum((r+conversion*scale)**2 for _, r in pairs[:q]))*factor / separation
                if leakage <= tolerance:
                    expected = "counted_subspace_numerically_checked"
        elif factor is not None and not conflict and below < q and not above:
            expected = "returned_window_ends_inside_counted_interval"
        retained = check["leakage_frobenius_estimate"]
        if (check["status"] != expected or
                (retained is not None if leakage is None else
                 type(retained) not in (int, float) or not math.isfinite(retained) or
                 not math.isclose(retained, leakage, rel_tol=1e-12, abs_tol=0.))):
            raise ValueError("The counted-subspace status differs from its retained residuals.")
    if counts["frame_conflict"] != any(c["status"] == "count_conflict" for c in checks):
        raise ValueError("The window hid a count conflict.")
    return {c["count"]: c["status"] for c in checks}


def validate_prefix_evidence(summary):
    """Check the declared evidence scopes; never reexecute producer comparisons."""
    from autotqft.realization import spectral_window
    spectral_window.validate(summary)
    quality, window = summary["quality"], summary["window"]
    if summary["costs"].get("native_solver") in {"primme", "arpack", "slepc"}:
        complete = (summary["returned_count"] == window["requested_count"]
                    and summary["costs"].get("native_status", "returned") == "returned")
        if (window.get("native_request_completion") != ("full_count" if complete else "partial_count")
                or (not complete and window["status"] != "unresolved")):
            raise ValueError("A native partial return cannot declare the requested window complete.")
    if quality["status"] == "passed_returned_pair_checks":
        defect = quality.get("orthonormality_frobenius_error")
        if type(defect) not in (int, float) or not math.isfinite(defect) or not 0 <= defect < 1:
            raise ValueError("A qualified numerical frame requires an independent represented span.")
    count_statuses = validate_interval_counts(summary)
    count_conflict = quality.get("interval_count_evidence", {}).get("frame_conflict", False)
    stability = quality.get("stability", {})
    if "comparison_scope" not in stability:
        return  # Historical whole-window producers keep their original meaning.
    rows = stability.get("observed_prefixes", [])
    required = window.get("exterior_levels")
    if (stability["comparison_scope"] != "per_prefix" or
            stability.get("residual_scope") != "prefix_and_first_exterior" or
            quality["status"] != "passed_returned_pair_checks" or
            len(rows) != summary["returned_count"] or type(required) is not int or required < 1):
        raise ValueError("Unexpected per-prefix numerical evidence scope.")
    precision = None
    if "prefix_precision" in quality or "subspace_precision_rule" in window:
        if window.get("subspace_precision_rule") != "covered_gap_residual_estimate":
            raise ValueError("Unexpected subspace precision rule.")
        if window.get("counted_minimum_count") != window["minimum_count"]:
            raise ValueError("An early counted boundary cannot reduce the declared observation requirement.")
        precision = spectral_window.prefix_precision_checks(summary,
            subspace_tolerance=window.get("subspace_tolerance"))
        if quality.get("prefix_precision") != precision:
            raise ValueError("Subspace precision differs from its residual and coverage evidence.")
    qualified = []
    for q, row in enumerate(rows, 1):
        evidence = row.get("evidence", {})
        if (type(row.get("q")) is not int or row["q"] != q or
                evidence.get("returned_pair_status") != "passed_returned_pair_checks" or
                evidence.get("lowest_index_coverage") != "unresolved" or
                evidence.get("exterior_levels_required") != required or
                evidence.get("exterior_levels_observed") != min(required, len(rows) - q)):
            raise ValueError("Prefix evidence changed its states or coverage scope.")
        subspace = (evidence.get("independent_start_status") == "passed" and
                    evidence.get("expanded_block_status") == "passed")
        expected = bool(row["diagnostic_candidate"] and subspace and
                        evidence["exterior_levels_observed"] == required and
                        evidence.get("exterior_start_status") == "passed" and
                        evidence.get("exterior_expansion_status") in {"passed", "unavailable"} and
                        not count_conflict)
        if window.get("prefix_residual_rule") == "whole_prefix_and_first_exterior":
            separated = spectral_window.prefix_separated(summary["energies"], quality["residuals"],
                summary["costs"]["operator"]["conversion_operator_norm_error_estimate"], q)
            if evidence.get("prefix_residual_separation_passed") is not separated:
                raise ValueError("Prefix separation ignored its internal residual uncertainty.")
            expected &= separated
        counted_support = count_statuses.get(q) == "counted_subspace_numerically_checked"
        if "containing_interval_count" in evidence:
            containing = next((count for count in sorted(count_statuses) if count >= q and
                               count_statuses[count] == "counted_subspace_numerically_checked"), None)
            if (stability.get("counted_interval_stop_rule") != "count_and_independent_start" or
                    evidence["containing_interval_count"] != containing or
                    (containing is not None and type(evidence["containing_interval_count"]) is not int)):
                raise ValueError("Prefix evidence changed its containing counted subspace.")
            counted_support |= containing is not None
        if stability.get("counted_interval_stop_rule") == "count_and_independent_start":
            expected |= bool(not count_conflict and row["diagnostic_candidate"] and
                counted_support and
                evidence.get("independent_start_status") == "passed" and
                evidence.get("exterior_start_status") == "passed" and
                evidence["exterior_levels_observed"] == required and
                evidence.get("prefix_residual_separation_passed", False))
            if q in count_statuses and count_statuses[q] != "counted_subspace_numerically_checked":
                expected = False
        assessment = window.get("search_assessment")
        if assessment is not None:
            if evidence.get("window_search_status") != assessment["status"]:
                raise ValueError("Prefix eligibility lost its window exploration evidence.")
            expected &= ((assessment["status"] in {"empirically_checked", "counted_interval_checked", "partially_checked"} and
                          q <= assessment["checked_prefix_count"]) or
                         counted_support)
            if stability.get("candidate_rule") == "all_resolved_boundaries":
                cuts = assessment["boundaries"]
                if row["diagnostic_candidate"] != (q <= len(cuts) and cuts[q-1]["resolved_in_returned_frame"]):
                    raise ValueError("Window candidates dropped a resolution-separated boundary.")
        if "interval_count_evidence" in quality and (evidence.get("interval_count_status") != count_statuses.get(q, "unresolved") or
                                                     evidence.get("count_conflict") != count_conflict):
            raise ValueError("Prefix evidence changed its independent count support.")
        if precision is not None:
            check = precision["checks"][q-1]
            if (type(evidence.get("spectral_candidate")) is not bool or
                    evidence["spectral_candidate"] != expected or
                    evidence.get("subspace_precision_status") != check["status"]):
                raise ValueError("Prefix eligibility lost its separate spectrum and subspace precision checks.")
            expected &= check["status"] == "passed"
        if (evidence.get("subspace_status") != ("empirically_stable" if subspace else "unresolved") or
                type(evidence.get("empirical_candidate")) is not bool or
                evidence["empirical_candidate"] != expected or
                (q == len(rows) and (row["returned_exterior_gap"] is not None or
                                    evidence.get("exterior_status") != "missing_exterior_level"))):
            raise ValueError("Prefix evidence promotes an unresolved subspace or exterior.")
        if expected:
            qualified.append(q)
    if window["diagnostic_candidates"] != qualified:
        raise ValueError("Window candidates disagree with per-prefix evidence.")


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
            summary["method"] not in ARCHIVED_METHODS):
        raise ValueError("Low-energy archive changed its returned-frame scope.")
    if ((quality["status"] == "passed_returned_pair_checks" and not energies) or
            (quality["status"] == "failed_returned_pair_checks" and energies) or
            quality["status"] not in {"passed_returned_pair_checks", "failed_returned_pair_checks"}):
        raise ValueError("Unsupported low-energy frame disposition.")
    validate_prefix_evidence(summary)
    sector = summary['basis'].get('sector')
    if sector is not None:
        from autotqft.lattice.model import interpret
        model = interpret(physical)
        if (summary['basis']['kind'] != 'selected_sector_product_basis' or
                summary['basis'].get('physical_indices') != 'states.npz:physical_indices' or
                sector['dimension'] != summary['dimension'] or
                sector['full_dimension'] != model.dimension or
                sector['accounted_charge_dimension'] != model.dimension or
                sector['scope'] != 'explicitly selected conserved sector; other sectors are unsolved' or
                sector['selection']['charges'] != [{k: proof[k] for k in ('kind', 'local_values')}
                                                   for proof in sector['invariance']] or
                any(proof['status'] != 'exact' for proof in sector['invariance'])):
            raise ValueError('Sector evidence changed its physical denominator or scope.')
    if summary['method'] == 'scipy.linalg.eigh_complete_sector':
        if (sector is None or summary['returned_count'] != summary['dimension'] or
                quality.get('complete_selected_sector', {}).get('dimension') != summary['dimension']):
            raise ValueError('Complete sector ED requires every state in the declared sector.')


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
    from autotqft.realization import matrix_free, conserved_sectors
    from autotqft.realization.numerical_precision import require_double_dtype
    if not isinstance(result.matrix, (matrix_free.Hamiltonian, conserved_sectors.SectorOperator)):
        raise ValueError("This producer requires a compiled full or verified-sector Hamiltonian.")
    require_double_dtype(result.energies.dtype, "Archived eigenvalues", real=True)
    require_double_dtype(result.states.dtype, "Archived eigenvectors")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "physical.json").write_bytes(_encoded(prepare_numerical_input(result.model.document)))
    (directory / "summary.json").write_bytes(_encoded(result.summary()))
    with (directory / "states.npz").open("xb") as stream:
        coordinates = {} if result.physical_indices is None else {'physical_indices': result.physical_indices}
        np.savez(stream, energies=result.energies, states=result.states, **coordinates)
    manifest = {"format": "matrix-free-low-energy-run@v1",
                "files": {name: _binding(directory / name) for name in FILES},
                "scope": "returned states and source-bound diagnostics; no lowest-index or phase certificate"}
    (directory / "manifest.json").write_bytes(_encoded(manifest))
    return _binding(directory / "manifest.json")


def load_frame(directory, *, expected_manifest_sha256, memory_bytes):
    """Load the producer's bound frame, without rebuilding H or rechecking pairs.

    The caller binds the manifest through retained execution evidence. A
    producer-local digest alone is not independent authenticity or science.
    The returned result has no matrix; its quality is the original evidence.
    """
    import numpy as np
    from autotqft.lattice.model import interpret
    from autotqft.realization import low_energy as low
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
    # Load only the returned frame. No H action or residual workspace is live
    # here; the explicit revalidator accounts for those additional buffers.
    if type(memory_bytes) is not int or unpacked * 2 + low.RUNTIME_ALLOWANCE_BYTES > memory_bytes:
        raise ReferenceUnavailable("Returned-frame reopening exceeds its memory allocation.")
    model = interpret(physical)
    sector = summary['basis'].get('sector')
    with np.load(directory / "states.npz", allow_pickle=False) as archive:
        if set(archive.files) != ({"energies", "states", 'physical_indices'} if sector else {"energies", "states"}):
            raise ValueError("Unexpected numerical array inventory.")
        energies, states = archive["energies"], archive["states"]
        indices = archive['physical_indices'] if sector else None
    if indices is not None:
        coordinate_count = sector.get('physical_coordinate_count', summary['dimension'])
        if (indices.dtype != np.int64 or indices.shape != (coordinate_count,) or
                np.any(indices < 0) or np.any(indices >= model.dimension) or np.any(indices[1:] <= indices[:-1])):
            raise ValueError('Invalid archived physical product indices.')
    if (energies.dtype != np.float64 or states.dtype not in (np.dtype(np.float64), np.dtype(np.complex128))
            or energies.ndim != 1 or states.shape != (len(indices) if indices is not None else summary['dimension'], len(energies))
            or not np.all(np.isfinite(states))
            or (sector is None and summary["dimension"] != model.dimension) or summary["returned_count"] != len(energies)
            or summary["energies"] != energies.tolist()
            or summary["quality"]["coverage"] != "unresolved"
            or summary["quality"]["ordered_energy_error_estimate"] is not None):
        raise ValueError("Numerical frame shape, type, energies or claim scope mismatch.")
    result = low.LowEnergyResult(model, None, energies, states, summary["quality"],
                                summary["costs"], summary["attempts"], summary["window"],
                                producer_versions={name: summary[name] for name in
                                                   ("scipy_version", "numpy_version")},
                                physical_indices=indices, sector=sector)
    if summary["basis"] != json.loads(_encoded(result.summary()["basis"])):
        raise ValueError("Numerical physical basis mismatch.")
    return result, {"manifest_sha256": expected_manifest_sha256, "status": "bound_producer_frame_loaded",
        "returned_count": len(energies), "dimension": model.dimension,
        "spectral_coverage": "unresolved", "global_matrix_materialized": False,
        "stability": "bound producer diagnostic retained; start/block comparisons not reexecuted"}


def reopen(directory, *, expected_manifest_sha256, memory_bytes, observer=None):
    """Explicitly revalidate returned eigenpairs without solving or forming global H."""
    import numpy as np
    from autotqft.realization import low_energy as low, matrix_free

    result, checked = load_frame(directory, expected_manifest_sha256=expected_manifest_sha256,
                                 memory_bytes=memory_bytes)
    if 8*(result.energies.nbytes + result.states.nbytes) + low.RUNTIME_ALLOWANCE_BYTES > memory_bytes:
        raise low.dense_reference.ReferenceUnavailable("Returned-pair revalidation exceeds its workspace allocation.")
    result.matrix = matrix_free.compile_hamiltonian(result.model.document, memory_bytes=memory_bytes, observer=observer)
    if result.sector is not None:
        from autotqft.realization import conserved_sectors
        result.matrix = conserved_sectors.prepare(result.matrix, result.sector['selection'], memory_bytes=memory_bytes)
        if (not np.array_equal(result.matrix.physical_indices, result.physical_indices) or
                result.matrix.sector != result.sector):
            raise ValueError('Reopened sector conservation or physical coordinates disagree.')
    passed = result.quality["status"] == "passed_returned_pair_checks"
    if passed:
        states = result.matrix.solver_states(result.states) if result.sector is not None else result.states
        if result.sector is not None:
            defect = float(np.linalg.norm(result.matrix.physical_states(states)-result.states, 'fro'))
            if defect > result.quality['tolerance']:
                raise ValueError('Retained physical states leave the declared invariant sector.')
        quality = low.validate_pairs(result.matrix, result.energies, states, tolerance=result.quality["tolerance"])
        if not np.allclose(quality["residuals"], result.quality["residuals"], rtol=1e-5, atol=1e-12):
            raise ValueError("Reopened eigenpair residuals disagree with the retained diagnostics.")
    checked["status"] = "returned_pairs_revalidated" if passed else "failed_attempt_reopened"
    return result, checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    solve = commands.add_parser("solve")
    solve.add_argument("--input", type=Path, required=True)
    solve.add_argument("--options", type=Path, required=True)
    solve.add_argument("--output", type=Path, required=True)
    for verb in ("reopen", "assess"):
        read = commands.add_parser(verb)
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
        allocation = os.environ.get('AUTOTQFT_EXECUTION_MEMORY_BYTES')
        if allocation is not None:
            if not allocation.isascii() or not allocation.isdecimal() or int(allocation) <= 0:
                raise ValueError('Invalid execution memory allocation.')
            budget = options.get('memory_bytes')
            if type(budget) is not int or not 0 < budget <= int(allocation):
                raise ValueError('An explicit solver memory budget must fit the execution allocation.')
        result = low.solve_iterative(document, observer=observer, **options)
        binding = save(result, arguments.output)
        with arguments.output.with_suffix(".binding.json").open("xb") as stream:
            stream.write(_encoded(binding))
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        observer({"phase": "result_saved", "returned_count": len(result.energies),
                  "window": result.window, "peak_rss_bytes": peak if sys.platform == "darwin" else peak * 1024})
    else:
        binding = json.loads(arguments.binding.read_bytes())
        result, checked = reopen(arguments.result, expected_manifest_sha256=binding["sha256"],
                                 memory_bytes=arguments.memory_bytes, observer=observer)
        if arguments.command == "assess":
            from autotqft.realization import spectral_window
            checked = {"reopened": checked, "spectrum": spectral_window.gap_report(result.summary()),
                       "instance": result.model.document["instance"],
                       "units": result.model.document["units"]}
        with arguments.output.open("xb") as stream:
            stream.write(_encoded(checked))
        observer({"phase": "result_reopened", **checked})


if __name__ == "__main__":
    main()
