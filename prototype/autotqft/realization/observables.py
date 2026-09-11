"""Physical local and entanglement measurements of a declared numerical frame.

These are ordinary local and entanglement observations, not TEE, MES, a
correlation-length fit, or a topological classifier. No target data are read.
The state columns use the lattice interpreter's physical product basis.
"""

from itertools import combinations
import math

import numpy as np
from autotqft.realization.numerical_precision import double_array


def subsystem_columns(model, states, region):
    """Return C[region, complement, state], with the graded permutation.

    Both subsets preserve their original factor order. Moving an occupied odd
    factor past another odd factor contributes a minus sign. This is the basis
    change for the chosen physical subsystem, not an extra Hamiltonian JW string.
    """
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    if any(d is None for d in dimensions):
        raise ValueError("Finite local dimensions are required.")
    region = tuple(region)
    if (not region or len(region) == len(dimensions) or
            any(type(i) is not int or i < 0 or i >= len(dimensions) for i in region) or
            tuple(sorted(set(region))) != region):
        raise ValueError("Use a nonempty proper region in physical factor order.")
    states = double_array(states, "Subsystem state columns")
    if (states.ndim != 2 or states.shape[0] != math.prod(dimensions) or
            not np.all(np.isfinite(states))):
        raise ValueError("Expected finite pure-state columns in the physical product basis.")
    complement = tuple(i for i in range(len(dimensions)) if i not in region)
    order = region + complement
    position = {site: i for i, site in enumerate(order)}
    parities = [model.spaces[s].parities for s in model.assignment]
    inversions = [(i, j) for i, j in combinations(range(len(dimensions)), 2)
                  if position[i] > position[j] and -1 in parities[i] and -1 in parities[j]]
    signs = np.ones(dimensions, dtype=np.int8)
    for i, j in inversions:
        si, sj = [1]*len(dimensions), [1]*len(dimensions)
        si[i], sj[j] = dimensions[i], dimensions[j]
        odd_i = np.array(parities[i]).reshape(si) == -1
        odd_j = np.array(parities[j]).reshape(sj) == -1
        signs *= 1 - 2*(odd_i & odd_j)
    tensor = states.reshape(*dimensions, states.shape[1]) * signs[..., None]
    return tensor.transpose(*order, len(dimensions)).reshape(
        math.prod(dimensions[i] for i in region),
        math.prod(dimensions[i] for i in complement), states.shape[1])


def onsite_basis(space):
    """Complete Hermitian parity-even onsite algebra, each operator of norm one."""
    matrices, descriptions = [], []
    d = space.dimension
    for i in range(d):
        matrix = np.zeros((d, d), complex)
        matrix[i, i] = 1
        matrices.append(matrix)
        descriptions.append({"kind": "diagonal_matrix_unit", "indices": [i]})
    for i, j in combinations(range(d), 2):
        if space.parities[i] != space.parities[j]:
            continue
        for kind, value in (("real_pair", 1), ("imaginary_pair", -1j)):
            matrix = np.zeros((d, d), complex)
            matrix[i, j], matrix[j, i] = value, np.conjugate(value)
            matrices.append(matrix)
            descriptions.append({"kind": kind, "indices": [i, j]})
    return matrices, descriptions


def matrix_record(matrix):
    matrix = double_array(matrix, "Measured operator matrix")
    return {"real": matrix.real.tolist(), "imaginary": matrix.imag.tolist()}


def local_selection(model, factor_indices=None, pairs=None):
    """Resolve requested support without changing the physical factor order."""
    n = len(model.assignment)
    factors = list(range(n)) if factor_indices is None else list(factor_indices)
    selected_pairs = list(combinations(range(n), 2)) if pairs is None else [tuple(p) for p in pairs]
    if (any(type(i) is not int or not 0 <= i < n for i in factors) or
            len(set(factors)) != len(factors) or
            any(len(p) != 2 or any(type(i) is not int for i in p) or not 0 <= p[0] < p[1] < n for p in selected_pairs) or
            len(set(selected_pairs)) != len(selected_pairs)):
        raise ValueError("Use distinct physical factors and ordered distinct pairs.")
    needed = sorted(set(factors) | {i for p in selected_pairs for i in p})
    return factors, selected_pairs, needed


def selected_regions(model, regions=None):
    if regions is None:
        return entropy_regions(model)
    n = len(model.assignment)
    if (not regions or len({tuple(r) for r in regions}) != len(regions) or
            any(not r or len(r) >= n or sorted(set(r)) != r or
                any(type(i) is not int or not 0 <= i < n for i in r) for r in regions)):
        raise ValueError("Use distinct nonempty proper regions in physical factor order.")
    return [{"axis": None, "cell_cut": None, "factor_indices": list(r)} for r in regions]


def probe_elements(model, candidates, *, factor_indices=None, pairs=None, regions=None):
    """Cheap allocation proxies; count dense bases and output before building them.

    This is not an RSS or time bound. In particular, a small total Hilbert space
    need not make an exhaustive high-dimensional onsite algebra affordable.
    """
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    counts = [sum(model.spaces[s].parities.count(p)**2 for p in (1, -1)) for s in model.assignment]
    _, selected_pairs, needed = local_selection(model, factor_indices, pairs)
    basis = sum(counts[i]*dimensions[i]**2 for i in needed)
    pair_work = max(((dimensions[i]*dimensions[j])**2 for i, j in selected_pairs), default=0)
    pair_count = sum(counts[i]*counts[j] for i, j in selected_pairs)
    columns = 2*model.dimension*max(candidates)
    local = basis + 2*pair_work + columns + sum(2*q*q+1 for q in candidates)*sum(counts[i] for i in needed) + len(candidates)*pair_count
    entanglement = columns
    for region in selected_regions(model, regions):
        da = math.prod(dimensions[i] for i in region["factor_indices"])
        entanglement += max(candidates)*(2*min(da, model.dimension//da)+1)
    return {"local": local, "entanglement": entanglement}


def storage_estimate(model, candidates, kind, *, frame_bytes, factor_indices=None, pairs=None, regions=None):
    """Conservative live allocation upper estimate, including Python/JSON output.

    ``frame_bytes`` counts the archived states and energies actually loaded,
    never an unused archived H. Work arrays may be complex128 even for real
    states because physical observables include imaginary Hermitian operators.
    Six selected-column buffers cover graded permutations, layout/conjugation,
    contractions and native work. The output allowance includes Python objects
    plus simultaneous JSON text/bytes; it is not a measured RSS prediction.
    """
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    n, q = model.dimension, max(candidates)
    if type(frame_bytes) is not int or frame_bytes < 0 or not 1 <= q <= n:
        raise ValueError("A finite frame size and physical prefixes are required.")
    workspace = 16 * 6 * n * q
    if kind == "local":
        counts = [sum(model.spaces[s].parities.count(p)**2 for p in (1, -1)) for s in model.assignment]
        selected, selected_pairs, needed = local_selection(model, factor_indices, pairs)
        basis = sum(counts[i]*dimensions[i]**2 for i in needed)
        pair_work = max(((dimensions[i]*dimensions[j])**2 for i, j in selected_pairs), default=0)
        pair_count = sum(counts[i]*counts[j] for i, j in selected_pairs)
        projected = q*q*sum(counts[i] for i in needed)
        workspace += 16 * (basis + 6*pair_work + projected + 8*q*q)
        scalar_outputs = sum(2*c*c + 2*c + 2 for c in candidates)*sum(counts[i] for i in selected)
        records = len(candidates)*(sum(counts[i] for i in selected) + pair_count) + sum(counts[i] for i in needed)
        scalar_outputs += len(candidates)*pair_count
    elif kind == "entanglement":
        cuts = selected_regions(model, regions)
        ranks = [min(math.prod(dimensions[i] for i in cut["factor_indices"]),
                     n // math.prod(dimensions[i] for i in cut["factor_indices"])) for cut in cuts]
        workspace += 16 * (4*n + 8*max(ranks, default=0)**2)
        scalar_outputs = q*sum(2*rank + 4 for rank in ranks)
        records = q*len(cuts)
    else:
        raise ValueError("Unknown observable kind.")
    output = 256*scalar_outputs + 2048*records
    # Loading/finite checks and observation are consecutive phases. Include a
    # second frame allowance for array-reader temporaries/allocator retention,
    # rather than charging six copies of every file in the ZIP inventory.
    return {"loaded_frame_bytes": frame_bytes, "array_workspace_bytes": workspace,
            "output_storage_bytes": output, "runtime_allowance_bytes": 128*2**20,
            "estimated_peak_bytes": 128*2**20 + 2*frame_bytes + workspace + output,
            "scope": "conservative loaded-frame, workspace and output upper estimate; no archived Hamiltonian allocation"}


def local_diagnostics(result, candidates, *, factor_indices=None, pairs=None):
    """Measure onsite subspace matrices and even-onsite connected correlations.

    Correlations use the normalized projector P/q, not an arbitrary state chosen
    inside a degenerate subspace. Odd-odd fermionic correlators and larger-support
    local indistinguishability are outside this initial probe family.
    """
    double_array(result.states, "Local-observable state columns")
    model = result.model
    selected, selected_pairs, needed = local_selection(model, factor_indices, pairs)
    bases = {i: onsite_basis(model.spaces[model.assignment[i]]) for i in needed}
    factors = model.geometry.factors
    records = []
    for q in candidates:
        states = result.states[:, :q]
        projected, onsite = {}, []
        for i, (operators, _) in bases.items():
            columns = (states[:, None, :] if len(factors) == 1 else
                       subsystem_columns(model, states, [i]))
            values = []
            for number, operator in enumerate(operators):
                value = np.einsum("acm,ab,bcn->mn", columns.conj(), operator, columns, optimize=True)
                mean = np.trace(value)/q
                deviation = float(np.linalg.norm(value - mean*np.eye(q), 2))
                values.append(value)
                if i in selected:
                    onsite.append({"factor_index": i, "operator_index": number,
                               "projected_matrix": matrix_record(value),
                               "mean_over_subspace": float(mean.real),
                               "scalar_deviation_norm": deviation})
            projected[i] = values
        correlations = []
        for i, j in selected_pairs:
            columns = (states[:, None, :] if len(factors) == 2 else
                       subsystem_columns(model, states, [i, j]))
            rho = np.einsum("acm,bcm->ab", columns, columns.conj(), optimize=True)/q
            for a, oi in enumerate(bases[i][0]):
                for b, oj in enumerate(bases[j][0]):
                    joint = np.trace(rho @ np.kron(oi, oj))
                    connected = joint - np.trace(projected[i][a])*np.trace(projected[j][b])/(q*q)
                    correlations.append({"factor_indices": [i, j], "operator_indices": [a, b],
                                         "connected": float(connected.real)})
        records.append({"q": q, "onsite": onsite, "connected_correlations": correlations,
                        "local_indistinguishability_test_informative": q > 1,
                        "maximum_onsite_scalar_deviation": max((x["scalar_deviation_norm"] for x in onsite), default=None)})
    return {"status": "computed", "operator_norm": 1,
            "operator_bases": [{"factor": factors[i], "operators": definitions}
                               for i, (_, definitions) in bases.items()],
            "correlation_state": "normalized measured-prefix projector P/q",
            "scope": ("all onsite parity-even Hermitian basis operators and all pairs of these operators; no symmetry/translation assumption"
                      if factor_indices is None and pairs is None else
                      "declared parity-even onsite bases and pairs only; no symmetry/translation assumption"),
            **({"selection": {"factor_indices": selected, "pairs": [list(p) for p in selected_pairs]}}
               if factor_indices is not None or pairs is not None else {}),
            "limitations": ["q=1 scalar projection is vacuous", "no larger-support indistinguishability test",
                            "no odd-odd fermionic correlations", "no fitted correlation length or phase decision"],
            "manifolds": records}


def entropy_regions(model):
    """Resolve one half-cell slab per nontrivial axis; a one-factor fallback.

    These are ordinary physical regions. None is labelled a TEE estimator.
    """
    regions = []
    for axis, extent in enumerate(model.geometry.shape):
        indices = [i for i, (cell, _) in enumerate(model.geometry.factors) if cell[axis] < extent//2]
        if indices and len(indices) < len(model.geometry.factors):
            regions.append({"axis": axis, "cell_cut": extent//2, "factor_indices": indices})
    if not regions and len(model.geometry.factors) > 1:
        regions.append({"axis": None, "cell_cut": None, "factor_indices": [0]})
    return regions


def ordinary_entanglement(result, candidates, *, regions=None):
    """Total von Neumann EE and the full Schmidt spectrum of each selected column."""
    model = result.model
    regions = selected_regions(model, regions)
    q = max(candidates)
    records = []
    for region in regions:
        indices = region["factor_indices"]
        columns = subsystem_columns(model, result.states[:, :q], indices)
        states = []
        for k in range(q):
            probabilities = np.linalg.svd(columns[:, :, k], compute_uv=False)**2
            norm = float(probabilities.sum())
            if not math.isfinite(norm) or abs(norm-1) > result.quality["tolerance"]:
                raise ValueError("Schmidt state normalization failed.")
            probabilities /= norm
            positive = probabilities > 0
            states.append({"state_index": k + 1, "energy": float(result.energies[k]),
                           "schmidt_probabilities": probabilities.tolist(),
                           "entanglement_energies": [-math.log(p) if p > 0 else None for p in probabilities],
                           "entropy_nats": float(-np.dot(probabilities[positive], np.log(probabilities[positive]))),
                           "normalization_correction": norm-1})
        records.append({**region, "factors": [model.geometry.factors[i] for i in indices],
                        "complement": [f for i, f in enumerate(model.geometry.factors) if i not in indices],
                        "states": states})
    return {"status": "computed" if regions else "inapplicable_single_factor",
            "entropy": "total von Neumann entropy in nats; not entropy density",
            "zero_schmidt_weight": "null entanglement energy denotes positive infinity; no weight clipping",
            "basis_scope": "individual numerical eigenvectors, not MES; degenerate-subspace rotations can change these entropies",
            "gamma": None, "edge_CFT": None, "chiral_central_charge": None,
            "limitations": ["ordinary cuts do not define a TEE subtraction", "ES alone has no universal category-to-spectrum match"],
            "regions": records}
