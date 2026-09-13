"""Generated, complete-spectrum controls for adaptive ED development.

This is a qualification driver, not a physical study or a new solver. Synthetic
spectra replace only the Hamiltonian factory; finite local models exercise the
public compiler. No reference state, multiplicity or gap reaches the solver.
Run disjoint seed ranges for exploration and subsequent validation. Each run
has a declared finite denominator and retains every case, including failures.
"""

import argparse
from collections import Counter
from contextlib import ExitStack, nullcontext
import hashlib
import json
import multiprocessing
from pathlib import Path
import time
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.realization import ed_local_controls, low_energy, low_energy_run, matrix_free, spectral_window
from autotqft.realization.numerical_precision import double_array


FAMILIES = ("degenerate", "nested", "first_gap", "closing_gap", "crowded_exterior",
            "log_ladder", "energy_scale", "energy_offset", "local_fields",
            "ising_disorder", "heisenberg_exchange", "random_pauli")
PAULI_FAMILIES = FAMILIES[8:]
LOCAL_FAMILIES = ed_local_controls.FAMILIES


def _document(qubits, terms):
    names = [f"s{i:02d}" for i in range(qubits)]
    return {"format": "lattice-model@v2", "id": "generated_ed_control",
        "units": {"energy": "E0", "length": "a"},
        "lattice": {"vectors": [[1]], "basis": [
            {"id": name, "position": [{"rational": [i, qubits]}]}
            for i, name in enumerate(names)]},
        "local_spaces": {"Q": {"basis": {"states": [0, 1]}, "operators": {
            "X": {"matrix": [[0, 1], [1, 0]]},
            "Y": {"matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]},
            "Z": {"matrix": [[1, 0], [0, -1]]}}}},
        "assignment": {name: "Q" for name in names},
        "domains": {"cell": {"members": names, "patterns": [{"id": "r",
            "members": {name: {"basis": name, "offset": [0]} for name in names}}]}},
        "terms": [{"id": f"t{i}", "domain": "cell", "coefficient": {"rational": [a, b]},
            "operators": [["Q", axis, names[site]] for site, axis in support]}
            for i, (a, b, support) in enumerate(terms)],
        "instance": {"shape": [1], "periodic": [True], "parameters": {}}}


def _local_case(family, qubits, rng):
    terms = []
    for site in range(qubits):
        if family == "local_fields":
            # Random local axes, free qubits and separated coefficient scales.
            if site < qubits-2 or rng.integers(2):
                terms.append((int(rng.integers(1, 8)), 2**int(rng.integers(0, 6)),
                              [(site, str(rng.choice(["X", "Y", "Z"])))]))
        elif family == "ising_disorder":
            terms.append((int(rng.integers(-8, 0)), 8, [(site, "Z"), ((site+1) % qubits, "Z")]))
            terms.append((int(rng.integers(1, 8)), 2**int(rng.integers(2, 10)), [(site, "X")]))
        elif family == "heisenberg_exchange":
            strength = int(rng.integers(1, 9))
            terms += [(strength, 8, [(site, axis), ((site+1) % qubits, axis)]) for axis in "XYZ"]
        else:
            for _ in range(3):
                support = sorted(int(x) for x in rng.choice(qubits, int(rng.integers(1, 5)), replace=False))
                terms.append((int(rng.choice([-1, 1]))*int(rng.integers(1, 9)),
                    2**int(rng.integers(0, 7)), [(s, str(rng.choice(["X", "Y", "Z"]))) for s in support]))
    paulis = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]),
              "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1., -1.])}
    matrix = np.zeros((2**qubits, 2**qubits), dtype=complex)
    # Independent explicit Kronecker assembly, without compiler masks/actions.
    for a, b, support in terms:
        axes = dict(support)
        term = np.array([[a/b]])
        for site in range(qubits):
            term = np.kron(term, paulis[axes.get(site, "I")])
        matrix += term
    if not np.any(matrix.imag):
        matrix = matrix.real.copy()
    return _document(qubits, terms), matrix


def make_case(family, seed, qubits=None, *, sites=None, fault="none", count_physical=False, precision_policy="fixed"):
    """Generate an independently reproducible problem and a complete oracle."""
    local = sites is not None
    if type(seed) is not int or seed < 0:
        raise ValueError("Choose a nonnegative integer seed.")
    if local:
        if qubits is not None:
            raise ValueError("Declare local sites or qubits, never both.")
        ed_local_controls.local_kinds(family, sites)
    elif family not in FAMILIES or type(qubits) is not int or not 6 <= qubits <= 10:
        raise ValueError("Choose a named legacy family and 6..10 qubits, or local --sites.")
    if fault not in {"none", "omit_lowest", "biased_boundary", "biased_all_methods"} or precision_policy not in {"fixed", "arithmetic_floor"}:
        raise ValueError("Unknown fault or precision policy.")
    parameters = {}
    if local:
        document, matrix, parameters = ed_local_controls.make_model(family, seed, sites)
        n, analytic = len(matrix), None
    else:
        n = 2**qubits
        rng = np.random.default_rng(np.random.SeedSequence([0x454451, FAMILIES.index(family), seed, qubits]))
    maximum, required = min(24, n//10), []
    floor = min(8, maximum)
    if local:
        pass
    elif family in PAULI_FAMILIES:
        document, matrix = _local_case(family, qubits, rng)
        analytic = None
    else:
        m = int(rng.integers(1, max(2, maximum+7))) if family == "degenerate" else int(rng.integers(2, 5))
        values = np.r_[np.zeros(m), np.linspace(1., 5., n-m)]
        if family == "degenerate":
            required = [m] if m+2 <= maximum else []
        elif family == "nested":
            m2 = min(maximum-2, m+int(rng.integers(2, 5)))
            values = np.r_[np.linspace(0., 1e-5, m), np.linspace(.01, .011, m2-m), np.linspace(1., 5., n-m2)]
            required = [q for q in [m, m2] if q+2 <= maximum]
        elif family == "first_gap":
            values = np.r_[-10.**int(rng.integers(1, 4)), np.linspace(0., .01, 15), np.linspace(1., 5., n-16)]
            required = [1]
        elif family == "closing_gap":
            gap = float(10.**rng.uniform(-7, -2))
            values = np.r_[np.zeros(m), gap, np.linspace(1., 5., n-m-1)]
            parameters["small_gap"] = gap
            required = [m+1] if m+3 <= maximum else []
        elif family == "crowded_exterior":
            width = int(rng.integers(maximum, maximum+16))
            values = np.r_[np.linspace(0., 1e-5, m), np.ones(width), np.linspace(1.00001, 5., n-m-width)]
            required = [m] if m+2 <= maximum else []
        elif family == "log_ladder":
            values = np.r_[0., np.cumsum(10.**rng.uniform(-6, -1, n-1))]
        elif family == "energy_scale":
            scale = float(10.**int(rng.integers(-12, 9)))
            values *= scale
            parameters["energy_scale"] = scale
            required = [m] if scale >= .01 and m+2 <= maximum else []
        elif family == "energy_offset":
            offset = float(rng.choice([-1, 1])*10.**int(rng.integers(4, 13)))
            values += offset
            parameters["energy_offset"] = offset
        rotation = rng.normal(size=(n, n))
        if seed % 2:
            rotation = rotation+1j*rng.normal(size=(n, n))
        basis = np.linalg.qr(rotation)[0]
        matrix = (basis*values) @ basis.conj().T
        matrix = (matrix+matrix.conj().T)/2
        analytic = values
        document = _document(qubits, [(0, 1, [(0, "Z")])])
    values, basis = np.linalg.eigh(matrix)
    oracle_residual = np.linalg.norm(matrix @ basis-basis*values, axis=0)
    norm = float(np.max(np.abs(values)))
    resolution = float(max(np.max(oracle_residual), 16*np.finfo(float).eps*max(1., norm)))
    if local or family in PAULI_FAMILIES:
        # Reference-only positive controls also demand the first resolvable
        # larger local multiplet when no smaller cut meets this test criterion.
        # No reference cut sets the solver allocation or physical band choice.
        separated = [q for q in range(1, (maximum-2 if local else min(floor, maximum-2))+1)
                     if values[q]-values[q-1] > .01*max(1., norm)]
        required = [q for q in separated if q <= floor] or separated[:1]
    norm_bound = float(np.max(np.sum(np.abs(matrix), axis=1)))
    tolerance = float(1e-8 if precision_policy == "fixed" else max(1e-8, 64*np.finfo(float).eps*norm_bound))
    reference_relative = float(np.max(oracle_residual[:maximum]/(1+np.abs(values[:maximum]))))
    recovery = {"candidate_counts": required, "reference_max_relative_residual": reference_relative,
        "tolerance": tolerance, "status": "required"}
    if fault != "none":
        recovery["status"] = "deliberately_faulted_solver; recovery_optional"
        required = []
    elif reference_relative > tolerance:
        # A positive recovery expectation needs a reference that meets the
        # declared numerical accuracy. This does not loosen the producer's
        # tolerance or turn an unresolved output into an accepted subspace.
        recovery["status"] = "reference_does_not_meet_requested_pair_accuracy"
        required = []
    size = {"sites": sites} if local else {"qubits": qubits}
    identity = f"{family}-l{sites}-s{seed}" if local else f"{family}-q{qubits}-s{seed}"
    return {"id": identity, "family": family, "seed": seed, **size,
        "dimension": n, "parameters": parameters, "document": document, "matrix": matrix,
        "fault": fault, "count_physical": count_physical, "precision_policy": precision_policy,
        "recovery_expectation": recovery,
        "oracle_values": values, "oracle_states": basis, "oracle_residuals": oracle_residual,
        "oracle_resolution": resolution, "analytic_spectrum": analytic,
        "required_counts": required, "matrix_sha256": hashlib.sha256(matrix.tobytes()).hexdigest(),
        "options": {"initial_count": 2, "minimum_count": floor, "max_count": maximum,
            "memory_bytes": 2**30, "max_iterations": 160,
            "seed": 100000+seed, "solver": "default",
            "count_max_sectors": n if count_physical and (local or family in PAULI_FAMILIES) else 0,
            "subspace_tolerance": 1e-5, "tolerance": tolerance}}


def assess_eigenpairs(energies, states, reference_values, reference_states, *, requested_count,
                     energy_tolerance, subspace_tolerance, cluster_tolerance,
                     hamiltonian=None, residual_tolerance=None):
    """Qualify an entire lowest-k return against a complete ordered spectrum.

    Every ordered energy, multiplicity and resolved eigenspace is required.
    A boundary cutting a reference cluster requires containment of the returned
    directions, not equality with the larger cluster. This is an oracle-based
    qualification check, never an input to an ordinary numerical solver.
    Reference energies cover the full physical dimension. Reference state
    columns may omit higher clusters, but must include the entire cluster
    intersecting k. This permits complete sector references without retaining
    every high-energy vector in the full physical space.
    When H and a residual requirement are supplied, qualification also requires
    physical residuals and orthogonality at that unchanged pair tolerance.
    Without H, the result covers only the reference comparison.
    """
    exact = double_array(reference_values, "Complete reference energies", real=True)
    basis = double_array(reference_states, "Complete reference states")
    n = len(exact)
    if (exact.shape != (n,) or basis.ndim != 2 or basis.shape[0] != n or
            not 1 <= basis.shape[1] <= n or
            not all(np.all(np.isfinite(x)) for x in (exact, basis)) or
            np.any(np.diff(exact) < 0) or type(requested_count) is not int or
            not 1 <= requested_count <= n or
            any(not np.isfinite(x) or x <= 0 for x in
                (energy_tolerance, subspace_tolerance, cluster_tolerance))):
        raise ValueError("Declare a complete ordered reference and positive comparison tolerances.")
    cuts = np.r_[0, np.flatnonzero(np.diff(exact) > cluster_tolerance)+1, n]
    needed = next(last for last in cuts if last >= requested_count)
    if basis.shape[1] < needed:
        raise ValueError("Reference states must contain every direction of the cluster intersecting the requested boundary.")
    h = None
    if hamiltonian is not None or residual_tolerance is not None:
        if hamiltonian is None or residual_tolerance is None or not np.isfinite(residual_tolerance) or residual_tolerance <= 0:
            raise ValueError('Supply both the physical Hamiltonian and a positive residual tolerance.')
        h = double_array(hamiltonian, 'Independent physical Hamiltonian')
        if h.shape != (n, n) or not np.all(np.isfinite(h)):
            raise ValueError('The physical Hamiltonian must cover the complete finite space.')
    values = double_array(energies, "Returned eigenvalues", real=True)
    vectors = double_array(states, "Returned eigenvectors")
    k = requested_count
    errors = []
    # Reference scope belongs to the requested lowest-k problem, including
    # failed/empty native returns. An empty comparison must not make a later
    # reference-precision audit pass by checking no clusters.
    clusters = [{"first_index": int(first), "reference_count": int(last-first),
                 "compared_count": 0, "complete": bool(last <= k), "subspace_error": None}
                for first, last in zip(cuts[:-1], cuts[1:]) if first < k]
    report = {"status": "failed", "requested_count": k, "returned_count": len(values),
              "energy_tolerance": energy_tolerance, "subspace_tolerance": subspace_tolerance,
              "cluster_tolerance": cluster_tolerance, "clusters": clusters, "errors": errors}
    if (values.shape != (k,) or vectors.shape != (n, k) or
            not all(np.all(np.isfinite(x)) for x in (values, vectors)) or
            np.any(np.diff(values) < 0)):
        errors.append({"kind": "invalid_or_incomplete_eigenpair_return"})
        return report
    energy_error = float(np.max(np.abs(values-exact[:k])))
    orthogonality = float(np.linalg.norm(vectors.conj().T @ vectors-np.eye(k), "fro"))
    report.update(maximum_energy_error=energy_error, orthogonality_error=orthogonality)
    if energy_error > energy_tolerance:
        errors.append({"kind": "incorrect_lowest_k_energies", "error": energy_error})
    if orthogonality > subspace_tolerance:
        errors.append({"kind": "nonorthonormal_eigenvectors", "error": orthogonality})
    if h is not None:
        norms = np.linalg.norm(vectors, axis=0)
        residuals = np.linalg.norm(h @ vectors-vectors*values, axis=0)
        with np.errstate(divide='ignore', invalid='ignore'):
            relative = residuals/((1+np.abs(values))*norms)
        maximum = float(np.max(relative))
        pair_pass = (np.isfinite(maximum) and maximum <= residual_tolerance
                     and orthogonality < 1 and orthogonality <= residual_tolerance)
        report['physical_pair_check'] = {'status': 'passed' if pair_pass else 'failed',
            'tolerance': residual_tolerance, 'maximum_relative_residual': maximum if np.isfinite(maximum) else None,
            'orthogonality_error': orthogonality,
            'scope': 'independent physical H action; all returned columns; no lowest-index claim from residuals'}
        if not pair_pass:
            errors.append({'kind': 'physical_pair_requirement_failed'})
    for cluster in clusters:
        first = cluster["first_index"]
        last = first+cluster["reference_count"]
        found, reference = vectors[:, first:min(last, k)], basis[:, first:last]
        leakage = float(np.linalg.norm(found-reference @ (reference.conj().T @ found), 2))
        cluster.update(compared_count=found.shape[1], subspace_error=leakage)
        if leakage > subspace_tolerance:
            errors.append({"kind": "incorrect_eigenspace", "first_index": int(first), "error": leakage})
    report["status"] = "failed" if errors else "passed"
    return report


def reference_subspace_precision(matrix, values, states, clusters, *, subspace_tolerance):
    """Audit a complete floating reference before interpreting a disagreement.

    The residual/separation estimate is conditional on the complete Hermitian
    reference. It is not a certified enclosure. Scalar centering removes an
    irrelevant energy origin from action-rounding estimates, but cannot repair
    vectors or energies already damaged by an uncentered diagonalization.
    Cluster membership and the requested comparison tolerance are unchanged.
    """
    if not clusters:
        raise ValueError("Reference precision needs a nonempty requested cluster scope.")
    h = double_array(matrix, "Reference Hamiltonian")
    e = double_array(values, "Reference energies", real=True)
    u = double_array(states, "Reference states")
    n = len(e)
    if (h.shape != (n, n) or u.shape != (n, n) or not n or
            not all(np.all(np.isfinite(x)) for x in (h, e, u)) or
            np.any(np.diff(e) < 0) or not np.isfinite(subspace_tolerance) or subspace_tolerance <= 0):
        raise ValueError("A finite complete ordered reference and positive state tolerance are required.")
    origin = float(np.mean(h.diagonal().real))
    centered = h.copy()
    centered[np.diag_indices(n)] -= origin
    residuals = np.linalg.norm(centered @ u-u*(e-origin), axis=0)
    norm_bound = float(np.max(np.sum(np.abs(centered), axis=1)))
    rounding = 16*np.finfo(np.float64).eps*norm_bound
    defect = float(np.linalg.norm(u.conj().T @ u-np.eye(n), "fro"))
    root = np.sqrt(1-defect) if defect < 1 else 0.
    radius = float(2*(np.linalg.norm(residuals)+rounding*np.sqrt(n))/root) if root else float("inf")
    rows = []
    for cluster in clusters:
        first, width = cluster["first_index"], cluster["reference_count"]
        last = first+width
        if not 0 <= first < last <= n:
            raise ValueError("Reference cluster lies outside the complete frame.")
        gaps = ([float(e[first]-e[first-1])] if first else []) + ([float(e[last]-e[last-1])] if last < n else [])
        separation = min(gaps)-2*radius if gaps else None
        leakage = (0. if not gaps and root else
            float(np.linalg.norm(residuals[first:last]+rounding)/(root*separation))
            if root and separation > 0 else None)
        rows.append({"first_index": first, "reference_count": width,
            "exterior_separation_lower_estimate": separation,
            "reference_leakage_estimate": leakage,
            "status": "adequate_estimated_precision" if leakage is not None and leakage <= subspace_tolerance
                      else "unresolved_reference_precision"})
    return {"status": "adequate_estimated_precision" if all(
                row["status"] == "adequate_estimated_precision" for row in rows) else "unresolved_reference_precision",
        "clusters": rows, "subspace_tolerance": subspace_tolerance,
        "scalar_energy_origin": origin, "action_roundoff_estimate": rounding,
        "complete_frame_residual_radius_estimate": radius if np.isfinite(radius) else None,
        "orthogonality_error": defect, "floating_point_certified": False,
        "meaning": "reference-only residual/separation estimate; strict comparison and cluster cuts are unchanged"}


def conditioned_reference_comparison(case, energies, states, *, requested_count):
    """Resolve a dominant scalar-origin defect in the *reference*, separately.

    Compare the same represented matrix and the unchanged original cluster
    cuts/tolerances. Diagonalize H-cI with two standard Hermitian LAPACK
    drivers; audit residuals before restoring c. The original unconditioned
    comparison is never overwritten. This is developer reference work, not
    a solver input, an automatic tolerance change or a certified enclosure.
    """
    h = double_array(case["matrix"], "Complete reference Hamiltonian")
    origin = float(np.mean(h.diagonal().real))
    centered = h.copy()
    centered[np.diag_indices(len(h))] -= origin
    bound = float(np.max(np.sum(np.abs(centered), axis=1)))
    if abs(origin) <= bound:
        return {"status": "not_applicable", "reason": "no_dominant_scalar_origin"}
    resolution = case["oracle_resolution"]
    options = dict(requested_count=requested_count,
        energy_tolerance=max(case["options"]["tolerance"], 4*resolution),
        subspace_tolerance=case["options"]["subspace_tolerance"],
        cluster_tolerance=4*resolution)
    # Fix membership to the original reference. A corrected reference must
    # not make a previously failed comparison easier by combining clusters.
    cuts = np.r_[0, np.flatnonzero(np.diff(case["oracle_values"]) > 4*resolution)+1, len(h)]
    original_clusters = [{"first_index": int(a), "reference_count": int(b-a)}
                         for a, b in zip(cuts[:-1], cuts[1:]) if a < requested_count]
    frames, rows = [], []
    for driver in ("evd", "evr"):
        values, vectors = linalg.eigh(centered, driver=driver)
        compared = assess_eigenpairs(energies, states, values+origin, vectors, **options)
        reference_cuts = np.r_[0, np.flatnonzero(np.diff(values+origin) > 4*resolution)+1, len(h)]
        reference_clusters = [{'first_index': int(a), 'reference_count': int(b-a)}
                              for a, b in zip(reference_cuts[:-1], reference_cuts[1:]) if a < requested_count]
        membership = reference_clusters == original_clusters
        precision = reference_subspace_precision(centered, values, vectors, original_clusters,
            subspace_tolerance=options["subspace_tolerance"])
        rows.append({"driver": driver, "comparison": compared, "reference_precision": precision,
                     "original_cluster_membership_preserved": membership})
        frames.append((values, vectors))
    agreement = assess_eigenpairs(frames[0][0][:requested_count]+origin,
        frames[0][1][:, :requested_count], frames[1][0]+origin, frames[1][1], **options)
    reference_ok = agreement['status'] == 'passed' and all(
        row['reference_precision']['status'] == 'adequate_estimated_precision' and
        row['original_cluster_membership_preserved'] for row in rows)
    passed = all(row['comparison']['status'] == 'passed' for row in rows)
    return {"status": ('passed' if passed else 'failed') if reference_ok else 'unresolved',
            "scalar_energy_origin": origin, "centered_norm_upper_estimate": bound,
            "drivers": rows, "driver_agreement": agreement,
            "floating_point_certified": False,
            "scope": "same represented H; independently audited conditioned references; original strict result retained"}


def assess_case(case, result):
    """Check supported claims and, separately, the entire requested frame."""
    summary = result.summary()
    low_energy_run.validate_prefix_evidence(summary)
    report = spectral_window.gap_report(summary)
    values, basis = case["oracle_values"], case["oracle_states"]
    resolution = case["oracle_resolution"]
    errors, accepted, metrics = [], [], []
    for row in report["prefixes"]:
        q = row["q"]
        if not row["spectral_prefix_supported"] and not row["subspace_supported"]:
            continue
        gap = float(values[q]-values[q-1])
        energy_error = float(np.max(np.abs(result.energies[:q]-values[:q])))
        if row["spectral_prefix_supported"]:
            allowance = row["collective_residual_radius_estimate"]+resolution+row["subtraction_roundoff_allowance"]
            if energy_error > allowance:
                errors.append({"kind": "missing_or_wrong_lowest_energy", "q": q, "error": energy_error, "allowance": allowance})
            for name, truth in [("gap_interval_estimate", gap),
                                ("splitting_interval_estimate", float(values[q-1]-values[0]))]:
                interval = row[name]
                if interval is not None and not interval[0]-2*resolution <= truth <= interval[1]+2*resolution:
                    errors.append({"kind": "incorrect_"+name, "q": q, "truth": truth, "interval": interval})
            if row["gap_lower_estimate"] is not None and row["gap_lower_estimate"] > gap+2*resolution:
                errors.append({"kind": "incorrect_gap_lower_estimate", "q": q,
                               "truth": gap, "lower": row["gap_lower_estimate"]})
        if row["subspace_supported"]:
            accepted.append(q)
            vectors = result.states[:, :q]
            leakage = float(np.linalg.norm(vectors-basis[:, :q] @ (basis[:, :q].conj().T @ vectors), "fro"))
            analytic = case["analytic_spectrum"]
            if (analytic is not None and analytic[q] == analytic[q-1]) or gap <= 2*resolution:
                errors.append({"kind": "accepted_unresolved_or_degenerate_boundary", "q": q, "oracle_gap": gap})
            else:
                oracle_allowance = min(1e-6, 2*float(np.linalg.norm(case["oracle_residuals"][:q]))/gap)
                if leakage > case["options"]["subspace_tolerance"]+oracle_allowance:
                    errors.append({"kind": "inaccurate_accepted_subspace", "q": q, "leakage": leakage,
                                   "tolerance": case["options"]["subspace_tolerance"], "oracle_allowance": oracle_allowance})
            metrics.append({"q": q, "energy_error": energy_error, "subspace_leakage": leakage, "oracle_gap": gap})
    missing = sorted(set(case["required_counts"])-set(accepted))
    if missing:
        errors.append({"kind": "useful_recovery_missing", "counts": missing})
    whole = assess_eigenpairs(result.energies, result.states, values, basis,
        requested_count=summary["window"]["requested_count"],
        energy_tolerance=max(case["options"]["tolerance"], 4*resolution),
        subspace_tolerance=case["options"]["subspace_tolerance"], cluster_tolerance=4*resolution,
        hamiltonian=case['matrix'], residual_tolerance=case['options']['tolerance'])
    whole.update(reference_resolution=resolution,
        scope="entire requested frame versus complete floating-point reference; no claim of reference accuracy below its resolution")
    whole["reference_precision"] = reference_subspace_precision(case["matrix"], values, basis,
        whole["clusters"], subspace_tolerance=case["options"]["subspace_tolerance"])
    reference_independent_failure = any(error['kind'] in {
        'physical_pair_requirement_failed', 'nonorthonormal_eigenvectors', 'invalid_or_incomplete_eigenpair_return'}
        for error in whole['errors'])
    whole["qualification_status"] = ('failed' if reference_independent_failure else whole["status"] if
        whole["reference_precision"]["status"] == "adequate_estimated_precision" else "unresolved_reference_precision")
    if whole["status"] == "failed":
        whole["conditioned_reference"] = conditioned_reference_comparison(case, result.energies,
            result.states, requested_count=summary["window"]["requested_count"])
    return {"status": "failed" if errors else "passed", "errors": errors, "accepted_counts": accepted,
        "status_scope": "supported claims and required recovery; whole-request correctness is assessed separately",
        "eigenpair_comparison": whole,
        "required_counts": case["required_counts"], "metrics": metrics, "returned_count": len(result.energies),
        "window_status": summary["window"]["status"], "window_reason": summary["window"]["reason"],
        "solve_costs": summary["costs"], "gap_report": report}


def run_case(case, *, observer=None, states_path=None):
    """Run the actual ED policy. Reference information remains in the assessor."""
    document, matrix = case["document"], case["matrix"]
    before, action = time.monotonic(), None
    operator = matrix_free.compile_hamiltonian(document, memory_bytes=case["options"]["memory_bytes"])
    if case["family"] in PAULI_FAMILIES+LOCAL_FAMILIES or case.get("physical_document") is True:
        action_error = float(np.max(np.abs(operator @ np.eye(case["dimension"])-matrix)))
        if action_error > case["oracle_resolution"]:
            raise ValueError(f"Independent full local action disagrees: {action_error}")
        action = {"maximum_absolute_error": action_error, "dimension": case["dimension"],
                  "compile_and_full_action_seconds": time.monotonic()-before}
        factory = nullcontext()
    else:
        operator.dtype = matrix.dtype
        # The complete matrix gives a cheap Gershgorin bound. The solver must
        # not receive an oracle-informed extreme eigenvalue or spectral gap.
        operator.norm_bound = float(np.max(np.sum(np.abs(matrix), axis=1)))
        operator._matmat = lambda v: matrix @ v
        operator.diagonal = lambda: np.diag(matrix).real.copy()
        # Synthetic controls replace the complete action, including its trace
        # coordinates. Neither operation uses an oracle eigenvalue or vector.
        origin = float(np.mean(matrix.diagonal().real))
        operator.energy_origin = lambda: origin
        def centered_action():
            if not hasattr(operator, "_centered_action"):
                centered_matrix = matrix.copy()
                centered_matrix[np.diag_indices(len(matrix))] -= origin
                centered = matrix_free.Hamiltonian(operator.model, {},
                    {"status": "exact", "method": "synthetic_full_matrix_scalar_subtraction"},
                    memory_bytes=operator.memory_bytes, chunk_rows=operator.chunk_rows, observer=None)
                centered.dtype = matrix.dtype
                centered.norm_bound = float(np.max(np.sum(np.abs(centered_matrix), axis=1)))
                centered._matmat = lambda vectors: centered_matrix @ vectors
                centered.diagonal = lambda: centered_matrix.diagonal().real.copy()
                operator._centered_action = centered
            return operator._centered_action, origin
        operator.centered = centered_action
        factory = patch.object(low_energy, "compile_hamiltonian", return_value=operator)
    def faulted_native(native_operator, initial, **unused_options):
        width = initial.shape[1]
        indices = np.arange(1, width+1) if case["fault"] == "omit_lowest" else np.arange(width)
        vectors = case["oracle_states"][:, indices].copy()
        energies = case["oracle_values"][indices].copy()
        if case["fault"] in {"biased_boundary", "biased_all_methods"}:
            candidates = np.flatnonzero(np.diff(energies) > 4*case["oracle_resolution"])
            if len(candidates):
                i = int(candidates[0])
                angle = 4*case["options"]["subspace_tolerance"]
                vectors[:, [i, i+1]] = vectors[:, [i, i+1]] @ np.array([
                    [np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
                energies = np.real(np.sum(vectors.conj()*(matrix @ vectors), axis=0))
        # The deliberately incorrect return uses the native energy units;
        # the omission/rotation fault remains exactly the same physical one.
        scale = getattr(native_operator, "physical_energy_scale", 1.)
        shift = getattr(native_operator, "physical_energy_shift", 0.)
        return (energies-shift)/scale, vectors, [np.linalg.norm(matrix @ vectors-vectors*energies, axis=0)/scale]

    def faulted_requested(unused_operator, initial, count, **options):
        # The native requested-count interface returns no auxiliary pairs.
        if initial.shape[1] != count:
            initial = np.empty((case["dimension"], count), dtype=matrix.dtype)
        energies, vectors, history = faulted_native(unused_operator, initial)
        return energies, vectors, {"library": "slepc", "version": "fault_control", "status": "returned",
            "requested_count": count, "returned_count": count, "completion": "full_count",
            "numMatvecs": options.get("max_matvecs", 1), "rnorms": history[-1].tolist(),
            "scope": "deliberately incorrect native candidates; no library qualification"}

    with ExitStack() as stack:
        stack.enter_context(factory)
        if case["fault"] != "none":
            # Explicit negative controls emulate an untrusted, consistently
            # wrong native solver. Oracle vectors never enter ordinary runs.
            from autotqft.realization import slepc_solver
            standard = slepc_solver.solve
            def adversary(operator, initial, count, **options):
                if case['fault'] == 'biased_boundary' and options['method'] == 'gd':
                    return standard(operator, initial, count, **options)
                return faulted_requested(operator, initial, count, **options)
            stack.enter_context(patch.object(slepc_solver, "solve", side_effect=adversary))
        result = low_energy.solve_iterative(document, **case["options"], observer=observer)
    if states_path is not None:
        # Qualification evidence only: synthetic cases deliberately replace H,
        # so these arrays must not masquerade as a public physical-run archive.
        with Path(states_path).open("xb") as stream:
            np.savez(stream, energies=result.energies, states=result.states)
    assessment = assess_case(case, result)
    if action is not None:
        assessment["independent_action_check"] = action
    return assessment, result.summary()


def run_case_isolated(case, *, states_path=None, observer=None):
    """Qualify one small case in its own native scalar process.

    A campaign may alternate real and complex Hamiltonians. PETSc selects one
    scalar build per process, so use the ordinary per-Hamiltonian process
    boundary rather than cast a real problem or reload native libraries.
    This one-shot test worker provides no solver, scheduler or RPC interface.
    """
    worker = multiprocessing.get_context('spawn').Pool(1)
    try:
        return worker.apply(run_case, (case,), {'states_path': states_path, 'observer': observer})
    finally:
        # Pool.__exit__ terminates idle native processes. Let the completed
        # numerical worker finalize normally, without a spurious SIGTERM log.
        worker.close()
        worker.join()


def campaign(output, *, families=FAMILIES, seeds, qubits=None, sites=None, fault="none", count_physical=False, precision_policy="fixed"):
    """Retain a complete finite campaign; a failed case never erases later cases."""
    if (sites is None) == (qubits is None):
        raise ValueError("Declare exactly one size coordinate: qubits or local sites.")
    local, size_key = sites is not None, "sites" if sites is not None else "qubits"
    families, seeds, sizes = tuple(families), tuple(seeds), tuple(sites if local else qubits)
    if (not all((families, seeds, sizes)) or any(len(set(xs)) != len(xs) for xs in [families, seeds, sizes]) or
            any(f not in (LOCAL_FAMILIES if local else FAMILIES) for f in families) or
            any(type(s) is not int or s < 0 for s in seeds) or
            (not local and any(type(q) is not int or not 6 <= q <= 10 for q in sizes))):
        raise ValueError("Declare unique nonempty families, seeds and supported dimensions.")
    if local:
        for family in families:
            for count in sizes:
                ed_local_controls.local_kinds(family, count)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    planned = [(f, s, q) for f in families for q in sizes for s in seeds]
    plan = {"families": list(families), "seeds": list(seeds), size_key: list(sizes),
        "case_count": len(planned), "scope": "finite generated ED qualification; no universal miss probability",
        "required_policy": "no false acceptance and all declared useful-recovery controls pass",
        "resume": "none; start a fresh campaign; preserve completed source-bound reports",
        "fault": fault, "count_physical": count_physical, "precision_policy": precision_policy,
        "oracle_boundary": "ordinary solver receives no reference states/count/gap; named fault controls alone inject deliberately wrong oracle-derived native frames"}
    (output/"plan.json").write_text(json.dumps(plan, indent=2)+"\n")
    rows, started = [], time.monotonic()
    for index, (family, seed, size) in enumerate(planned):
        identity = f"{family}-{'l' if local else 'q'}{size}-s{seed}"
        print(json.dumps({"phase": "ed_qualification_case_start", "case": identity,
                          "completed": index, "total": len(planned)}), flush=True)
        before, case = time.monotonic(), None
        try:
            case = make_case(family, seed, **{size_key: size}, fault=fault,
                             count_physical=count_physical, precision_policy=precision_policy)
            record, summary = run_case_isolated(case, states_path=output/(identity+".states.npz"))
            if record["status"] != "passed" or record["eigenpair_comparison"]["status"] != "passed":
                (output/(identity+".summary.json")).write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
        except Exception as error:
            record = {"status": "failed", "family": family, "seed": seed, size_key: size,
                "errors": [{"kind": "execution_or_assessment_failure", "type": type(error).__name__, "message": str(error)}]}
        record.update(id=identity, elapsed_seconds=time.monotonic()-before)
        if case is not None:
            # Solver/assessor exceptions still belong to the same generated
            # problem and requirements; retain them for subsequent repairs.
            record.update({k: case[k] for k in ["family", "seed", size_key, "dimension", "parameters", "matrix_sha256", "options", "required_counts", "oracle_resolution", "recovery_expectation", "fault", "count_physical", "precision_policy"]})
            record["oracle_energies"] = case["oracle_values"].tolist()
        if case is not None and (record["status"] != "passed" or
                record.get("eigenpair_comparison", {}).get("status") == "failed"):
            np.savez(output/(identity+".oracle.npz"), matrix=case["matrix"],
                     energies=case["oracle_values"], states=case["oracle_states"])
            (output/(identity+".physical.json")).write_text(json.dumps(case["document"], indent=2)+"\n")
        (output/(identity+".json")).write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
        rows.append({k: record[k] for k in ["id", "family", "seed", size_key, "status", "elapsed_seconds", "errors"]})
        rows[-1].update(fault=fault,
            whole_request_status=record.get("eigenpair_comparison", {}).get("status", "unavailable"),
            whole_request_qualification_status=record.get("eigenpair_comparison", {}).get("qualification_status", "failed"))
        print(json.dumps({"phase": "ed_qualification_case_return", **rows[-1],
                          "completed": index+1, "total": len(planned)}), flush=True)
    failures = Counter(error["kind"] for row in rows for error in row["errors"])
    whole = Counter(row["whole_request_qualification_status"] for row in rows)
    status = ('failed' if failures or whole['failed'] else
              'unresolved' if any(key != 'passed' for key in whole) else 'passed')
    result = {"status": status, "planned": len(planned), "completed": len(rows),
        "failure_counts": dict(failures), "cases": rows, "elapsed_seconds": time.monotonic()-started,
        "claim_checks_status": "failed" if failures else "passed",
        "status_scope": "complete requested eigensystems and supported claims; unresolved reference precision is not a pass",
        "whole_request_counts": dict(Counter(row["whole_request_status"] for row in rows)),
        "whole_request_qualification_counts": dict(whole),
        "next_action": "retain and investigate counterexamples and reference precision; validate fixes on disjoint seeds" if status != 'passed' else
                       "extend the declared dimensions, seed ranges and structural families; retain this completed result"}
    (output/"report.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    return result


def compare_campaigns(before, after, *, compare_representations=False):
    """Compare identical problems and accuracy requirements before a promotion.

    Changing a case, allocation or expected recovery is not a solver repair.
    A complete holdout run is still needed after a successful comparison.
    """
    def read(root):
        root = Path(root)
        report = json.loads((root/"report.json").read_text())
        if report["completed"] != report["planned"] or len(report["cases"]) != report["planned"]:
            raise ValueError("Only complete campaigns can be compared.")
        cases = {r["id"]: json.loads((root/(r["id"]+".json")).read_text()) for r in report["cases"]}
        if len(cases) != report["planned"]:
            raise ValueError("Repeated campaign cases changed the denominator.")
        return cases
    previous, current = read(before), read(after)
    changed, repairs, regressions, ratios = [], [], [], []
    keys = ["matrix_sha256", "required_counts", "fault", "count_physical", "precision_policy"]
    representations = []
    shared = sorted(previous.keys() & current.keys())
    for name in shared:
        left, right = previous[name], current[name]
        left_options, right_options = dict(left.get('options', {})), dict(right.get('options', {}))
        if compare_representations:
            old_rep = left_options.pop('representation', 'matrix_free')
            new_rep = right_options.pop('representation', 'matrix_free')
            if {old_rep, new_rep}-{'matrix_free', 'sparse', 'auto'}:
                raise ValueError('Unknown representation in a matched action comparison.')
            if old_rep != new_rep:
                representations.append({'id': name, 'before': old_rep, 'after': new_rep})
        if left_options != right_options or any(left.get(k) != right.get(k) for k in keys):
            changed.append(name)
            continue
        if right["status"] != "passed":
            regressions.append({"id": name, "reason": "candidate_still_fails_qualification", "errors": right["errors"]})
        elif left["status"] != "passed":
            repairs.append(name)
        # Every previously correct subspace is a recovery obligation, even
        # if it was not in the original minimum required-count list.
        # Incorrect baseline cuts are excluded from this check.
        wrong = {r.get("q") for r in left["errors"]}
        useful = set(left.get("accepted_counts", []))-wrong
        lost = sorted(useful-set(right.get("accepted_counts", [])))
        if lost:
            regressions.append({"id": name, "counts": lost,
                "reason": "all_previously_correct_subspaces_lost" if len(lost) == len(useful)
                          else "previously_correct_subspaces_lost"})
        if (left.get("eigenpair_comparison", {}).get("status") == "passed" and
                right.get("eigenpair_comparison", {}).get("status") != "passed"):
            regressions.append({"id": name, "reason": "whole_request_correctness_lost",
                "comparison": right.get("eigenpair_comparison")})
        a = left.get("solve_costs", {}).get("total_seconds")
        b = right.get("solve_costs", {}).get("total_seconds")
        if a and b is not None:
            ratios.append(b/a)
    different = sorted(previous.keys() ^ current.keys())
    comparable = not changed and not different and bool(shared)
    return {"status": "comparison_scope_changed" if not comparable else
                      "regression_observed" if regressions else "no_regression_observed",
        "same_input_and_requirement_cases": len(shared)-len(changed), "changed_cases": changed,
        "representation_changes": representations,
        "unmatched_cases": different, "repaired_cases": repairs, "regressions": regressions,
        "median_solve_cost_ratio": float(np.median(ratios)) if ratios else None,
        "cost_scope": "observed solver-path elapsed ratios; not normalized hardware benchmarks",
        "eligible_for_disjoint_validation": comparable and not regressions,
        "next_action": "run complete disjoint seeds and retain their evidence; this comparison does not authorize automatic code promotion"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--compare", nargs=2, metavar=("BASELINE", "CANDIDATE"))
    parser.add_argument("--families", nargs="+", choices=FAMILIES+LOCAL_FAMILIES)
    parser.add_argument("--seed-start", type=int, default=0)
    parser.add_argument("--seed-count", type=int, default=4)
    dimensions = parser.add_mutually_exclusive_group()
    dimensions.add_argument("--qubits", nargs="+", type=int, choices=range(6, 11))
    dimensions.add_argument("--sites", nargs="+", type=int, choices=range(3, 11),
                            help="Local controls only; complete Hilbert dimension must be 64..2048.")
    parser.add_argument("--fault", choices=["none", "omit_lowest", "biased_boundary", "biased_all_methods"], default="none")
    parser.add_argument("--count-physical", action="store_true")
    parser.add_argument("--precision-policy", choices=["fixed", "arithmetic_floor"], default="fixed")
    args = parser.parse_args()
    if args.compare:
        result = compare_campaigns(*args.compare)
        with Path(args.output).open("x") as stream:
            stream.write(json.dumps(result, indent=2, allow_nan=False)+"\n")
        print(json.dumps(result), flush=True)
        raise SystemExit(0 if result["eligible_for_disjoint_validation"] else 1)
    families = args.families or list(LOCAL_FAMILIES if args.sites is not None else FAMILIES)
    qubits = args.qubits if args.sites is not None else args.qubits or [7, 8]
    if args.seed_start < 0 or args.seed_count < 1:
        parser.error("Declare a nonempty seed range and unique families and dimensions.")
    result = campaign(args.output, families=families,
                      seeds=range(args.seed_start, args.seed_start+args.seed_count), qubits=qubits, sites=args.sites,
                      fault=args.fault, count_physical=args.count_physical, precision_policy=args.precision_policy)
    print(json.dumps({k: result[k] for k in ["status", "status_scope", "planned", "completed",
                                          "failure_counts", "whole_request_counts"]}), flush=True)
    raise SystemExit(0 if result["status"] == "passed" else 1)


if __name__ == "__main__":
    main()
