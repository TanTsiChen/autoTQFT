"""Physical local and entanglement measurements of a declared numerical frame.

These are local/entanglement observations and finite correlation analyses,
not TEE, MES, a correlation-length fit or a topological classifier. No target data are read.
The state columns use the lattice interpreter's physical product basis.
"""

from copy import deepcopy
from functools import lru_cache
from itertools import combinations
import math
from types import SimpleNamespace

import numpy as np
from autotqft.realization import product_indices
from autotqft.realization.numerical_precision import double_array, coordinate_overlap_roundoff


def selected_states(result, count, coefficients, *, orthonormal=True):
    """Select physical columns in the original retained frame.

    This is a measurement basis change, never a new diagonalization or a
    multiplicity decision. A general superposition need not be an eigenstate.
    Original state arrays and scientific coverage records are untouched.
    Explicit selections require orthonormal columns; retained MES reuse may
    select normalized nonorthogonal rays, with their actual metric retained.
    """
    if type(count) is not int or not 1 <= count <= len(result.energies):
        raise ValueError("Select a retained source prefix.")
    c = double_array(coefficients, "Physical state coefficients")
    if (c.ndim != 2 or c.shape[0] != count or not 1 <= c.shape[1] <= count or
            not np.all(np.isfinite(c))):
        raise ValueError("State coefficients must have source-count rows and nonempty selected columns.")
    tolerance = result.quality['tolerance']
    defect = float(np.linalg.norm(c.conj().T @ c-np.eye(c.shape[1]), 'fro'))
    if orthonormal and defect > tolerance:
        raise ValueError("Explicit state columns must be orthonormal; no implicit normalization or orthogonalization.")
    states = result.states[:, :count] @ c
    actual = float(np.linalg.norm(states.conj().T @ states-np.eye(c.shape[1]), 'fro'))
    if orthonormal and actual > 2*tolerance:
        raise ValueError("Selected physical columns fail orthonormality.")
    if not orthonormal:
        selection = coefficient_selection(result.states[:, :count].conj().T @ result.states[:, :count], c)
    # Subtract the common origin before summing. Values describe the retained
    # Ritz operator, with the source residual uncertainty still attached.
    relative = result.energies[:count]-result.energies[0]
    mean = np.abs(c)**2
    shifted = relative @ mean
    energies = shifted+result.energies[0]
    spread = np.sqrt(np.sum(mean*(relative[:, None]-shifted)**2, axis=0))
    metadata = {'source_count': count, 'selected_count': c.shape[1], 'coefficients': matrix_record(c),
        'coefficient_orthogonality_error': defect, 'physical_orthogonality_error': actual,
        'retained_energy_standard_deviations': spread.tolist(),
        'energy_scope': 'expectations and spreads of the retained Ritz operator; source residual uncertainty remains',
        'state_kind': 'explicit_coherent_combinations',
        'meaning': 'specified physical states within the retained span; no eigenstate, ground-state or sector inference'}
    if not orthonormal:
        metadata.update(selection)
    coordinates = ({'physical_indices': result.physical_indices} if hasattr(result, 'physical_indices') else {})
    return SimpleNamespace(model=result.model, states=states, energies=energies, quality=result.quality,
                           state_selection=metadata, **coordinates), metadata


def coefficient_selection(gram, coefficients):
    """Keep normalized physical rays in their original, possibly nonorthogonal coordinates.

    This validates a measurement source, not its energy or physical origin.
    It never normalizes or orthogonalizes the supplied columns.
    """
    from autotqft.realization.numerical_precision import MODULAR_INPUT_TOLERANCE
    g = double_array(gram, 'Source Gram matrix')
    c = double_array(coefficients, 'Selected state coefficients')
    if (g.ndim != 2 or g.shape[0] != g.shape[1] or c.ndim != 2 or c.shape[0] != len(g) or
            not 0 < c.shape[1] <= len(g) or not np.all(np.isfinite(g)) or not np.all(np.isfinite(c))):
        raise ValueError('Use finite coefficient columns in the original source coordinates.')
    selected = c.conj().T @ g @ c
    if (np.linalg.norm(g-g.conj().T, 'fro') > MODULAR_INPUT_TOLERANCE or
            np.linalg.norm(np.diag(selected)-1) > MODULAR_INPUT_TOLERANCE):
        raise ValueError('Selected physical state columns must be normalized in their source Gram metric.')
    weights = np.linalg.eigvalsh(selected)
    if weights[0] <= 128*np.finfo(np.float64).eps*weights[-1]:
        raise ValueError('Selected physical states have unresolved linear independence.')
    return {'source_count': len(g), 'selected_count': c.shape[1], 'coefficients': matrix_record(c),
            'source_gram_matrix': matrix_record(g), 'selected_gram_matrix': matrix_record(selected),
            'state_kind': 'retained_coherent_combinations',
            'meaning': 'original normalized physical rays; finite nonorthogonality retained, no source orthogonalization'}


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
    parities = [model.spaces[s].parities for s in model.assignment]
    tensor = reorder_factors(states, dimensions, parities, order)
    return tensor.reshape(math.prod(dimensions[i] for i in region),
                          math.prod(dimensions[i] for i in complement), states.shape[1])


def _graded_inversions(parities, order):
    position = {site: i for i, site in enumerate(order)}
    return [(i, j) for i, j in combinations(range(len(parities)), 2)
            if position[i] > position[j] and -1 in parities[i] and -1 in parities[j]]


def reorder_factors(states, dimensions, parities, order):
    """Change the ordered tensor coordinates, including fermionic signs.

    Output axes are the input factors listed in ``order``. This same graded
    permutation serves subsystem cuts and explicitly supplied physical gates.
    It does not change which order defines the Hamiltonian's JW convention.
    """
    states = double_array(states, 'Ordered physical states')
    count = len(dimensions)
    if (any(type(i) is not int for i in order) or sorted(order) != list(range(count)) or
            states.ndim != 2 or states.shape[0] != math.prod(dimensions) or
            not np.all(np.isfinite(states)) or len(parities) != count or
            any(len(p) != d or any(v not in (-1, 1) for v in p) for d, p in zip(dimensions, parities))):
        raise ValueError('Use a complete factor permutation and matching finite graded state coordinates.')
    signs = np.ones(dimensions, dtype=np.int8)
    for i, j in _graded_inversions(parities, order):
        si, sj = [1]*len(dimensions), [1]*len(dimensions)
        si[i], sj[j] = dimensions[i], dimensions[j]
        odd_i = np.array(parities[i]).reshape(si) == -1
        odd_j = np.array(parities[j]).reshape(sj) == -1
        signs *= 1 - 2*(odd_i & odd_j)
    tensor = states.reshape(*dimensions, states.shape[1]) * signs[..., None]
    return tensor.transpose(*order, len(dimensions)).reshape(states.shape)


def _compressed_index_bytes(rows, columns):
    # Coordinate maps, unique/sort work, bipartite CSR and its transpose,
    # component/position arrays, signs and selected-column copies. Reserve
    # 64 int64 coordinate buffers plus four complex column buffers per row.
    # Factor digits are streamed; no factor-count times row-count table lives
    # here. Coefficient blocks and native contractions are counted separately.
    return rows*(512+64*columns)


def compressed_subsystem_blocks(model, states, indices, region, *, memory_bytes):
    """Schmidt blocks of states on explicit physical product indices.

    Omitted coordinates have exactly zero amplitude. The bipartite support
    graph finds independent coefficient blocks without assuming any symmetry
    label or model family. It keeps all supplied coordinates and the same
    graded order as a full tensor reshape. Neither full product-space vectors
    nor their full reduced density matrices are allocated.
    """
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    from autotqft.realization.dense_reference import ReferenceUnavailable
    if memory_bytes is not None and (type(memory_bytes) is not int or memory_bytes < 1):
        raise ValueError('A supplied memory estimate must be a positive integer.')
    states = double_array(states, 'Compressed physical state columns')
    indices = product_indices.array(indices, model.dimension)
    region = selected_regions(model, [region])[0]['factor_indices']
    if (states.ndim != 2 or not states.shape[1] or
            states.shape[0] != len(indices) or not np.all(np.isfinite(states))):
        raise ValueError('Use finite columns on sorted unique physical product indices.')
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    m, q = states.shape
    estimate = 128*2**20 + _compressed_index_bytes(m, q) + 6*product_indices.storage_bytes(model.dimension, m)
    complement = [i for i in range(len(dimensions)) if i not in region]
    parities = [model.spaces[s].parities for s in model.assignment]
    mapped, signs = _reordered_indices(dimensions, parities, indices, list(region)+complement)
    right_dimension = math.prod(dimensions[i] for i in complement)
    left, li = np.unique(mapped//right_dimension, return_inverse=True)
    right, ri = np.unique(mapped % right_dimension, return_inverse=True)
    del mapped
    vertices = len(left)+len(right)
    graph = sparse.coo_array((np.ones(m, np.int8), (li, ri+len(left))), shape=(vertices, vertices)).tocsr()
    count, labels = connected_components(graph, directed=False)
    left_sizes = np.bincount(labels[:len(left)], minlength=count)
    right_sizes = np.bincount(labels[len(left):], minlength=count)
    elements = sum(int(a)*int(b) for a, b in zip(left_sizes, right_sizes))
    # Output blocks plus one block's contractions/layout and native SVD work.
    estimate += 16*(q+12)*elements
    positions = np.empty(vertices, np.int64)
    for sizes, offset in ((left_sizes, 0), (right_sizes, len(left))):
        length = int(sum(sizes))
        ordered = np.argsort(labels[offset:offset+length], kind='stable')
        positions[offset+ordered] = np.arange(length)-np.repeat(np.r_[0, np.cumsum(sizes[:-1])], sizes)
    assignment = labels[li]
    order = np.argsort(assignment, kind='stable')
    boundaries = np.r_[0, np.flatnonzero(np.diff(assignment[order]))+1, m]
    blocks = []
    for first, last in zip(boundaries[:-1], boundaries[1:]):
        chosen = order[first:last]
        component = assignment[chosen[0]]
        block = np.zeros((left_sizes[component], right_sizes[component], q), dtype=states.dtype)
        block[positions[li[chosen]], positions[len(left)+ri[chosen]]] = signs[chosen, None]*states[chosen]
        blocks.append(block)
    return blocks, {'physical_dimension': model.dimension, 'coordinate_count': m,
        'block_shapes': [list(b.shape[:2]) for b in blocks], 'allocated_coefficient_elements': elements*q,
        'estimated_peak_bytes': estimate, 'coordinate_scope': 'all supplied amplitudes; omitted physical coordinates exactly zero'}


def unitary_action(model, states, operations, *, memory_bytes, tolerance=1e-9):
    """Apply an explicit circuit in physical factor coordinates, left to right.

    A step is either a factor permutation (destination i gets source order[i])
    or a parity-even unitary matrix on ordered selected factors. Graded gather
    and scatter use the same convention as Schmidt measurements. No model,
    mapping-class interpretation, phase or gate normalization is inferred.
    """
    from autotqft.realization.dense_reference import ReferenceUnavailable
    states = double_array(states, 'Physical action states')
    if not isinstance(operations, list) or not operations or not math.isfinite(tolerance) or tolerance <= 0:
        raise ReferenceUnavailable('Supply a nonempty explicit circuit and positive tolerance.')
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    parities = [model.spaces[s].parities for s in model.assignment]
    n = len(dimensions)
    if states.ndim != 2 or states.shape[0] != model.dimension or not np.all(np.isfinite(states)):
        raise ValueError('The circuit requires finite physical state columns.')
    parsed, largest, gate_bytes = [], 0, 0
    # Intentional action rejections use the existing unavailable-result path
    # so the research agent can correct its request. Unexpected errors keep
    # their separate implementation-failure handling.
    for step in operations:
        if set(step) == {'factor_permutation'}:
            order = step['factor_permutation']
            if (any(type(i) is not int for i in order) or sorted(order) != list(range(n)) or
                    any(model.assignment[i] != model.assignment[j] for i, j in enumerate(order))):
                raise ReferenceUnavailable('A physical factor permutation must preserve the declared local spaces.')
            parsed.append(('permutation', order, None))
        elif set(step) == {'factor_indices', 'matrix'}:
            region = step['factor_indices']
            if (not region or any(type(i) is not int or not 0 <= i < n for i in region) or
                    sorted(set(region)) != region):
                raise ReferenceUnavailable('Gate support must use distinct increasing physical factor indices; express the gate matrix in that order.')
            matrix = double_array(step['matrix'], 'Physical unitary gate')
            d = math.prod(dimensions[i] for i in region)
            if matrix.shape != (d, d) or not np.all(np.isfinite(matrix)):
                raise ReferenceUnavailable('Gate matrix dimensions must match its ordered physical support.')
            # Check before dense unitarity multiplication or graded state copies.
            largest, gate_bytes = max(largest, matrix.nbytes), gate_bytes+matrix.nbytes
            estimate = 128*2**20 + 16*8*states.size + 6*largest + gate_bytes
            parity = np.array([1], np.int8)
            for i in region:
                parity = np.kron(parity, np.asarray(parities[i], np.int8))
            if (np.linalg.norm(matrix.conj().T @ matrix-np.eye(d), 'fro') > tolerance or
                    np.linalg.norm(matrix*(parity[:, None] != parity[None, :]), 'fro') > tolerance):
                raise ReferenceUnavailable('Each physical gate must be unitary and parity even; no polar repair is applied.')
            parsed.append(('gate', region, matrix))
        else:
            raise ReferenceUnavailable('Declare a factor permutation or one explicit local unitary matrix per circuit step.')
    estimate = 128*2**20 + 16*8*states.size + 6*largest + gate_bytes
    changed = states.copy()
    for kind, support, matrix in parsed:
        if kind == 'permutation':
            changed = reorder_factors(changed, dimensions, parities, support)
        else:
            order = support + [i for i in range(n) if i not in support]
            arranged = reorder_factors(changed, dimensions, parities, order)
            arranged = (matrix @ arranged.reshape(matrix.shape[0], -1)).reshape(changed.shape)
            inverse = [int(i) for i in np.argsort(order)]
            changed = reorder_factors(arranged, [dimensions[i] for i in order],
                                      [parities[i] for i in order], inverse)
    return changed


def factor_permutation_indices(model, indices, order, *, graded=True):
    """Map product indices under a physical graded factor permutation.

    Destination factor i receives source factor order[i]. This coordinate
    action is shared by physical measurements and symmetry representations;
    it never projects support or allocates the ambient product space.
    """
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    parities = [model.spaces[s].parities for s in model.assignment]
    rows = product_indices.array(indices, model.dimension, ordered=False)
    if (any(type(i) is not int for i in order) or
            sorted(order) != list(range(len(dimensions))) or
            any(model.assignment[i] != model.assignment[j] for i, j in enumerate(order))):
        raise ValueError('Use physical indices and a permutation preserving local spaces.')
    return _reordered_indices(dimensions, parities, rows, order, graded=graded)


def _reordered_indices(dimensions, parities, rows, order, *, graded=True):
    """Validated product coordinates in a new tensor order, with O(rows) work.

    Subsystem reshapes can reorder unequal local spaces. Physical symmetry
    actions impose their additional space-preservation check at their owner.
    Both use precisely the same graded coordinate arithmetic here.
    """
    strides = [math.prod(dimensions[i+1:]) for i in range(len(dimensions))]
    destinations = np.zeros(len(rows), product_indices.dtype(math.prod(dimensions)))
    for axis in order:
        destinations *= dimensions[axis]
        destinations += rows//strides[axis] % dimensions[axis]
    signs = np.ones(len(rows), np.int8)
    if graded:
        # Group inversions by their first endpoint, keeping only O(rows)
        # workspace even for long chains with large local spaces.
        inversions = {}
        for i, j in _graded_inversions(parities, order):
            inversions.setdefault(i, []).append(j)
        for i, following in inversions.items():
            crossing = np.zeros(len(rows), np.bool_)
            for j in following:
                crossing ^= np.asarray(parities[j], np.int8)[product_indices.digits(rows, strides[j], dimensions[j])] == -1
            odd = np.asarray(parities[i], np.int8)[product_indices.digits(rows, strides[i], dimensions[i])] == -1
            signs *= 1-2*(odd & crossing)
    return destinations, signs


def compressed_unitary_action(model, states, indices, operations, *, memory_bytes):
    """Apply physical factor permutations without a full product-space vector.

    Return the transformed frame and its sorted physical indices. Coordinates
    outside the source support are retained, so projecting a spatial action
    cannot silently discard physical leakage. General local-gate expansion is
    separate from this qualified spatial-action route.
    """
    from autotqft.realization.dense_reference import ReferenceUnavailable
    states = double_array(states, 'Compressed physical action states')
    indices = product_indices.array(indices, model.dimension)
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    parities = [model.spaces[s].parities for s in model.assignment]
    n = len(dimensions)
    if (states.ndim != 2 or not states.shape[1] or
            states.shape[0] != len(indices) or not np.all(np.isfinite(states)) or
            not isinstance(operations, list) or not operations):
        raise ValueError('Use finite columns on sorted unique physical indices and an explicit circuit.')
    orders = []
    for step in operations:
        if set(step) != {'factor_permutation'}:
            raise ReferenceUnavailable('Compressed spatial actions currently require factor permutations; local gates are not projected into a sector.')
        order = step['factor_permutation']
        if (any(type(i) is not int for i in order) or sorted(order) != list(range(n)) or
                any(model.assignment[i] != model.assignment[j] for i, j in enumerate(order))):
            raise ValueError('A physical factor permutation must preserve the declared local spaces.')
        orders.append(order)
    estimate = (128*2**20+_compressed_index_bytes(len(indices), states.shape[1]) +
                6*product_indices.storage_bytes(model.dimension, len(indices)))
    rows, changed = indices.copy(), states.copy()
    for order in orders:
        destinations, signs = factor_permutation_indices(model, rows, order)
        sorting = np.argsort(destinations)
        changed = (changed*signs[:, None])[sorting]
        rows = destinations[sorting]
    return changed, rows


def align_physical_frames(frames, indices, *, memory_bytes):
    """Embed supplied compressed frames in their exact union of coordinates.

    This adds only zero amplitudes. It makes no sector or spectral inference,
    never truncates support, and never constructs the ambient product space.
    """
    from autotqft.realization.dense_reference import ReferenceUnavailable
    if not frames or len(frames) != len(indices):
        raise ValueError('Supply one physical-index array per frame.')
    frames = [double_array(f, 'Physical coordinate alignment') for f in frames]
    indices = [product_indices.array(i) for i in indices]
    for frame, rows in zip(frames, indices):
        if (frame.ndim != 2 or not frame.shape[1] or len(rows) != len(frame) or
                not np.all(np.isfinite(frame))):
            raise ValueError('Align finite frames on sorted unique physical indices.')
    rows_upper = sum(len(i) for i in indices)
    estimate = 128*2**20+rows_upper*(64+32*sum(f.shape[1] for f in frames))
    union = np.unique(np.concatenate(indices))
    result = []
    for frame, rows in zip(frames, indices):
        aligned = np.zeros((len(union), frame.shape[1]), dtype=frame.dtype)
        aligned[np.searchsorted(union, rows)] = frame
        result.append(aligned)
    return result, union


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


def matrix_from_record(record):
    """Decode finite double matrix coordinates without forcing complex work."""
    if not isinstance(record, dict) or set(record) != {'real', 'imaginary'}:
        raise ValueError('Declare both real and imaginary matrix coordinates.')
    real = double_array(record['real'], 'Real matrix coordinates', real=True)
    imaginary = double_array(record['imaginary'], 'Imaginary matrix coordinates', real=True)
    if (real.ndim != 2 or real.shape != imaginary.shape or
            not np.all(np.isfinite(real)) or not np.all(np.isfinite(imaginary))):
        raise ValueError('Real and imaginary arrays must describe the same finite matrix.')
    return real+1j*imaginary if np.any(imaginary) else real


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


def selected_regions(model, regions=None, *, require_exterior=True):
    """Validate physical sets; canonical order fixes their tensor coordinates."""
    if regions is None:
        return entropy_regions(model)
    n = len(model.assignment)
    if (not regions or
            any(not r or (require_exterior and len(r) >= n) or len(set(r)) != len(r) or
                any(type(i) is not int or not 0 <= i < n for i in r) for r in regions)):
        raise ValueError("Use nonempty physical regions with distinct in-range factor indices and an exterior for entropy cuts.")
    regions = [sorted(r) for r in regions]
    if len({tuple(r) for r in regions}) != len(regions):
        raise ValueError('Select distinct physical regions; factor order does not distinguish regions.')
    return [{"axis": None, "cell_cut": None, "factor_indices": r} for r in regions]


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


def storage_estimate(model, candidates, kind, *, frame_bytes, factor_indices=None, pairs=None, regions=None, products=None,
                     action=None, coordinate_count=None, path_length=None, sector=None, memory_bytes=None):
    """Conservative live allocation upper estimate, including Python/JSON output.

    ``frame_bytes`` counts the archived states and energies actually loaded,
    never an unused archived H. Work arrays may be complex128 even for real
    states because physical observables include imaginary Hermitian operators.
    Six selected-column buffers cover graded permutations, layout/conjugation,
    contractions and native work. The output allowance includes Python objects
    plus simultaneous JSON text/bytes; it is not a measured RSS prediction.
    """
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    n, q = model.dimension if coordinate_count is None else coordinate_count, max(candidates)
    if type(frame_bytes) is not int or frame_bytes < 0 or not 1 <= q <= n:
        raise ValueError("A finite frame size and physical prefixes are required.")
    workspace = 16 * 6 * n * q
    if coordinate_count is not None:
        workspace += 6*product_indices.storage_bytes(model.dimension, n)
        workspace += (_compressed_index_bytes(n, q) if kind in {
            'entanglement', 'tee', 'mes', 'mapping_class', 'modular_s', 'transport', 'chern', 'products'}
            else n*(1024+32*len(dimensions)+64*q))
    if kind == "local":
        counts = [sum(model.spaces[s].parities.count(p)**2 for p in (1, -1)) for s in model.assignment]
        selected, selected_pairs, needed = local_selection(model, factor_indices, pairs)
        basis = sum(counts[i]*dimensions[i]**2 for i in needed)
        pair_work = max(((dimensions[i]*dimensions[j])**2 for i, j in selected_pairs), default=0)
        pair_count = sum(counts[i]*counts[j] for i, j in selected_pairs)
        projected = q*q*sum(counts[i] for i in needed)
        workspace += 16 * (basis + 6*pair_work + projected + 8*q*q)
        workspace += 16*q*q*max([dimensions[i]**2 for i in needed]+[pair_work, 0])
        scalar_outputs = sum(2*c*c + 2*c + 2 for c in candidates)*sum(counts[i] for i in selected)
        records = len(candidates)*(sum(counts[i] for i in selected) + pair_count) + sum(counts[i] for i in needed)
        scalar_outputs += len(candidates)*pair_count
    elif kind == 'local_regions':
        cuts = selected_regions(model, regions, require_exterior=False)
        sizes = [math.prod(dimensions[i] for i in cut['factor_indices']) for cut in cuts]
        d = max(sizes)
        workspace += 16*(8*q*q*d*d + 8*d*d + 8*q**4)
        records = len(candidates)*len(cuts)
        scalar_outputs = len(candidates)*sum(4*s*s+4*q*q+32 for s in sizes)
    elif kind in {'entanglement', 'tee', 'mes'}:
        if kind == 'tee':
            if regions is None or len(regions) != 3:
                raise ValueError('TEE needs three elementary regions.')
            selected_regions(model, regions)
            regions = [sorted({i for r in chosen for i in regions[r]})
                       for width in (1, 2, 3) for chosen in combinations(range(3), width)]
        cuts = selected_regions(model, regions)
        ranks = [min(math.prod(dimensions[i] for i in cut["factor_indices"]),
                     model.dimension // math.prod(dimensions[i] for i in cut["factor_indices"]), n) for cut in cuts]
        shapes, charge_blocks = None, False
        if coordinate_count is not None and sector is not None:
            from autotqft.realization.conserved_sectors import (
                schmidt_dimensions, charge_table_size_bound, SCHMIDT_COUNT_CROSSOVER)
            if 'translation' in sector:
                from autotqft.realization.translation_sectors import diagonal_selection
                sector = diagonal_selection(sector, dimensions)
            if memory_bytes is not None and (type(memory_bytes) is not int or memory_bytes < 1):
                raise ValueError('A supplied memory estimate must be a positive integer.')
            from autotqft.realization.dense_reference import ReferenceUnavailable
            try:
                counter_bound = charge_table_size_bound(dimensions, sector['charges'])
                charge_blocks = True
                if counter_bound <= SCHMIDT_COUNT_CROSSOVER:
                    shapes = [schmidt_dimensions(dimensions, sector, cut['factor_indices'], memory_bytes=memory_bytes)
                              for cut in cuts]
            except ReferenceUnavailable:
                # Unsupported optional tightening preserves the conservative
                # coordinate/rank bounds; it cannot veto the measurement.
                shapes, charge_blocks = None, False
            if shapes:
                if any(s['coefficient_elements'] != coordinate_count for s in shapes):
                    raise ValueError('Measurement coordinates differ from the complete selected charge sector.')
                ranks = [s['schmidt_rank_upper_bound'] for s in shapes]
                workspace += max(s['estimated_counter_peak_bytes'] for s in shapes)
        squares = max((s['schmidt_square_elements'] for s in shapes), default=0) if shapes else max(ranks, default=0)**2
        if charge_blocks:
            # coordinate_count is the complete selected diagonal-charge basis,
            # including the parent coordinates of a momentum block. Each left
            # charge fixes its right charge, so the rectangular Schmidt blocks
            # together contain exactly n coefficients. This remains an upper
            # bound when the support graph splits them further. Consequently
            # sum min(left, right)**2 <= sum left*right = n, even when optional
            # exact charge-table enumeration would be too costly.
            squares = min(squares, n)
        # Total-parity signs/mask and one selected complex column. These are
        # released before Schmidt work; count them conservatively here too.
        workspace += 18*n + 16 * (4*n + 8*squares)
        if coordinate_count is not None:
            elements = n if charge_blocks else max((min(n, math.prod(dimensions[i] for i in cut['factor_indices']))*
                            min(n, model.dimension//math.prod(dimensions[i] for i in cut['factor_indices']))
                            for cut in cuts), default=0)
            workspace += 16*(q+12)*elements
        scalar_outputs = q*sum(2*rank + 12 for rank in ranks)
        records = q*len(cuts)
        if kind == 'mes':
            if len(cuts) != 1:
                raise ValueError('MES searches use one declared physical cut at a time.')
            workspace += 16*(3*q*q*squares + 4*q**4)
    elif kind in {'modular_s', 'mapping_class', 'transport', 'chern'}:
        records, scalar_outputs = 1, 24*q*q
        workspace += 16*(8*n*q + 24*q*q)
        gate_elements = [math.prod(dimensions[i] for i in step['factor_indices'])**2
                         for step in (action or []) if 'factor_indices' in step]
        workspace += 16*(6*max(gate_elements, default=0)+sum(gate_elements))
        scalar_outputs += 2*sum(gate_elements)
        if kind in {'transport', 'chern'}:
            if type(path_length) is not int or path_length < 2:
                raise ValueError('Parameter measurements need at least two ordered frames.')
            # Only q copied columns survive each archive load. frame_bytes is
            # the largest complete source frame, not their sum or an H array.
            workspace += 16*n*q*path_length + 8*n
            records += path_length
            scalar_outputs += path_length*(4*q*q+4*q+64)
    elif kind == "products":
        selected = selected_products(model, products)
        # One ordered product is compiled at a time. Count all even/odd local
        # branches before canonical cancellation, including repeated supports.
        compilation = 0
        sparse_work = 0
        for probe in selected:
            branches, elements = 1, 0
            widths = {}
            for operand in probe["operators"]:
                space = model.spaces[model.assignment[operand["factor_index"]]]
                matrix = space.matrix(operand["operator"])
                kinds = {space.parities[i] != space.parities[j]
                         for i in range(space.dimension) for j in range(space.dimension) if matrix[i, j] != 0}
                branches *= max(1, len(kinds))
                elements += sum(d*d for d in dimensions[:operand["factor_index"]+1])
                axis = operand['factor_index']
                width = max(sum(matrix[i, j] != 0 for j in range(space.dimension))
                            for i in range(space.dimension))
                widths[axis] = min(space.dimension, widths.get(axis, 1)*width)
            compilation = max(compilation, 4096*branches*(1+elements))
            if coordinate_count is not None:
                sparse_work = max(sparse_work, 96*n*branches*math.prod(widths.values()) + 72*n)
        workspace += compilation + sparse_work + 16*(8*q*q + 4*n*q)
        records = len(selected)*len(candidates)
        scalar_outputs = records*(6*q*q + 6*q + 8)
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


def selected_products(model, products):
    """Validate literal ordered words; repeated factors and long paths are legal."""
    if not isinstance(products, list) or not products:
        raise ValueError("Supply nonempty ordered operator products.")
    for probe in products:
        if (not isinstance(probe, dict) or set(probe)-{"operators", "connected_split"} or
                not isinstance(probe.get("operators"), list) or not probe["operators"]):
            raise ValueError("Each product needs an ordered operators list.")
        for op in probe["operators"]:
            if not isinstance(op, dict) or set(op) != {"factor_index", "operator"}:
                raise ValueError("Each operand needs a factor_index and local operator ID.")
            i, name = op["factor_index"], op["operator"]
            if (type(i) is not int or not 0 <= i < len(model.assignment) or
                    not isinstance(name, str) or name not in model.spaces[model.assignment[i]].definitions):
                raise ValueError("Unknown physical factor or local operator.")
        split = probe.get("connected_split")
        if split is not None and (type(split) is not int or not 0 < split < len(probe["operators"])):
            raise ValueError("connected_split must separate two nonempty ordered words.")
    return products


def product_document(model, operands):
    """Place one observable on the existing finite geometry without reordering.

    Coordinates come from Geometry's inverse map. Explicit records prevent a
    path from being accidentally translated over every lattice cell.
    """
    selected_products(model, [{"operators": operands}])
    document = deepcopy(model.document)
    names = [f"m{i}" for i in range(len(operands))]
    members, placements = {}, []
    for name, op in zip(names, operands):
        factor = op["factor_index"]
        cell, basis = model.geometry.factors[factor]
        members[name] = {"cell": list(cell), "basis": basis}
        placements.append([model.assignment[factor], op["operator"], name])
    domain = "observation"
    while domain in document["domains"]:
        domain += "_"
    document["domains"][domain] = {"members": names, "records": [{"id": "r", "members": members}]}
    document["terms"] = [{"id": "product", "domain": domain, "coefficient": 1, "operators": placements}]
    return document


def product_cache_capacity(products, count):
    """Bound request-local projected words within the existing result allowance.

    Both ED and MPS reserve substantially more than this for Python/JSON
    records. Keys keep literal order; their conservative per-operand metadata
    cost can disable reuse for long words. No added admission reserve is needed.
    """
    allowance = 512*len(products)*(1+count*count)
    entry = 512+128*max(len(row['operators']) for row in products)+16*count*count
    return min(3*len(products), allowance//entry)


def product_diagnostics(result, candidates, *, products, memory_bytes):
    """Measure local, string or loop words through the shared graded compiler.

    V†(AB)V is formed by acting in the full physical Hilbert space. Multiplying
    (V†AV)(V†BV) would insert a spurious intermediate low-energy projection.
    Complex and parity-changing transitions are retained without symmetrizing.
    The supplied columns and their phases are never altered.
    """
    from autotqft.realization.matrix_free import compile_operator
    states = double_array(result.states, "Operator-product state columns")
    coordinates = getattr(result, 'physical_indices', None)
    dimension = result.model.dimension if coordinates is None else len(coordinates)
    if (states.ndim != 2 or states.shape[0] != dimension or not np.all(np.isfinite(states)) or
            not candidates or any(type(q) is not int or not 1 <= q <= states.shape[1] for q in candidates)):
        raise ValueError("Use finite state columns and retained positive prefixes.")
    selected = selected_products(result.model, products)
    states = states[:, :max(candidates)]
    # A selected finite MES frame need not be orthogonal. Raw transition
    # matrices stay in those rays; only projector traces use the inverse metric.
    metrics = ({q: states[:, :q].conj().T @ states[:, :q] for q in candidates}
               if 'selected_gram_matrix' in getattr(result, 'state_selection', {}) else {})

    @lru_cache(maxsize=product_cache_capacity(selected, states.shape[1]))
    def projected(word):
        operands = [{'factor_index': i, 'operator': name} for i, name in word]
        operator = compile_operator(product_document(result.model, operands), memory_bytes=memory_bytes)
        if coordinates is not None:
            operator, _ = operator.sparse_matrix(coordinates, memory_bytes=memory_bytes)
        return states.conj().T @ (operator @ states)

    records = []
    for probe in selected:
        word = tuple((o['factor_index'], o['operator']) for o in probe['operators'])
        value = projected(word)
        split = probe.get("connected_split")
        if split is not None:
            left = projected(word[:split])
            right = projected(word[split:])
        prefixes = []
        for q in candidates:
            matrix = value[:q, :q]
            def mean(v):
                return np.trace(np.linalg.solve(metrics[q], v) if q in metrics else v)/q
            row = {"q": q, "projected_matrix": matrix_record(matrix),
                   "column_expectations": matrix_record(np.diag(matrix)),
                   "mean_over_subspace": matrix_record(np.asarray(mean(matrix)))}
            if q in metrics:
                row['gram_matrix'] = matrix_record(metrics[q])
            if split is not None:
                l, r = left[:q, :q], right[:q, :q]
                row.update(connected_over_subspace=matrix_record(np.asarray(
                    mean(matrix)-mean(l)*mean(r))),
                    connected_per_column=matrix_record(np.diag(matrix)-np.diag(l)*np.diag(r)))
            prefixes.append(row)
        records.append({"operators": deepcopy(probe["operators"]), "connected_split": split, "prefixes": prefixes})
    return {"status": "computed", "products": records,
            "basis": "existing ordered physical factors; rightmost operator acts first",
            "correlation_state": "individual supplied columns and normalized measured-prefix projector P/q",
            "scope": "ordered matrix elements, including parity-changing transitions; no parity-breaking expectation or phase inference"}


def correlation_products(operators):
    """Literal first and second moments; no translation or symmetry shortcut."""
    if (not isinstance(operators, list) or not operators or any(
            not isinstance(o, dict) or set(o) != {'factor_index', 'operator'} or
            type(o['factor_index']) is not int or not isinstance(o['operator'], str) for o in operators) or
            len({o['factor_index'] for o in operators}) != len(operators)):
        raise ValueError('Choose one named onsite operator per distinct physical factor.')
    return ([{'operators': [deepcopy(o)]} for o in operators] +
            [{'operators': [deepcopy(a), deepcopy(b)]} for i, a in enumerate(operators) for b in operators[i:]])


def correlation_analysis(model, measured, *, operators, state, momenta, second_moment=None):
    """Finite Fourier moments of saved even Hermitian onsite products.

    S(k)=<M(k)^dagger M(k)>/n, M(k)=sum_i exp(i k.r_i) O_i.
    The connected version subtracts |<M(k)>|^2/n. Full selected-support
    accounting includes onsite squares; omitted sites are not inferred.
    Optional periodic second moments are directional finite estimators under
    caller-declared peak/length-scale assumptions, not decay lengths or fits.
    """
    required = correlation_products(operators)
    selected_products(model, required)
    from autotqft.lattice.operators import matrix_equal
    import sympy as sp
    operator_scales = []
    for op in operators:
        space = model.spaces[model.assignment[op['factor_index']]]
        matrix = space.matrix(op['operator'])
        parity = sp.diag(*space.parities)
        if not matrix_equal(matrix, matrix.H) or not matrix_equal(parity*matrix, matrix*parity):
            raise ValueError('Correlation channels must be Hermitian and parity even; use literal products for other channels.')
        operator_scales.append(float(np.linalg.norm(np.asarray(matrix, np.complex128))))
    if (set(state) not in ({'state_index'}, {'q'}) or
            any(type(v) is not int or v < 1 for v in state.values())):
        raise ValueError('Select one pure state_index or one normalized prefix/span projector q.')
    if measured['request']['kind'] != 'products':
        raise ValueError('Correlation analysis needs retained literal product measurements.')
    result = measured.get('result', {})
    output = {'status': 'unavailable', 'state': deepcopy(state), 'operators': deepcopy(operators),
        'normalization': len(operators), 'normalization_scope': 'number of explicitly selected factors',
        'position_unit': model.document['units']['length'],
        'phase_convention': 'exp(i*k.(r_j-r_i)); k=2*pi*inverse(reference_vectors)*reciprocal_fractions',
        'state_quality': 'original measurement/run evidence; no new state-accuracy or ground-space claim',
        'thermodynamic_correlation_length': None,
        'scope': 'Finite selected-support structure factors and conditional directional second moments; no order, isotropy or topological-phase certificate.'}
    if measured['status'] != 'computed':
        return {**output, 'reason': 'source_measurement_not_computed'}
    mps = measured.get('method') == 'finite_mps'
    basic = mps and 'expectations' in result
    rows = measured['request']['products'] if basic else result.get('products', [])

    def array(record):
        # Product records also contain scalars/vectors; matrix_from_record
        # deliberately accepts only rank-two state/action coefficient arrays.
        real = double_array(record['real'], 'Retained real moments', real=True)
        imag = double_array(record['imaginary'], 'Retained imaginary moments', real=True)
        if real.shape != imag.shape or not np.all(np.isfinite(real)) or not np.all(np.isfinite(imag)):
            raise ValueError('Retained moment components must have matching finite shapes.')
        return real+1j*imag

    values = array(result['expectations'])[:, 0] if basic else None

    def value(index):
        if basic:
            if state not in ({'state_index': 1}, {'q': 1}):
                raise ValueError('A single MPS has only state_index=1 or q=1.')
            return complex(values[index])
        row = rows[index]
        if mps:
            if 'q' in state:
                if state['q'] != result['source_count'] or row['mean_over_span'] is None:
                    raise ValueError('A projector requires the complete resolved candidate span.')
                return complex(array(row['mean_over_span']).item())
            columns = array(row['candidate_expectations'])
        elif 'q' in state:
            selected = next((r for r in row['prefixes'] if r['q'] == state['q']), None)
            if selected is None:
                raise ValueError('Choose an actually measured projector prefix.')
            return complex(array(selected['mean_over_subspace']).item())
        else:
            columns = array(row['prefixes'][-1]['column_expectations'])
        if state['state_index'] > len(columns):
            raise ValueError('Choose an actually measured pure state.')
        return complex(columns[state['state_index']-1])

    def key(word):
        return tuple((o['factor_index'], o['operator']) for o in word)

    lookup = {}
    for i, row in enumerate(rows):
        k = key(row['operators'])
        if k in lookup and value(i) != lookup[k]:
            raise ValueError('Repeated physical products contain different retained values.')
        lookup[k] = value(i)
    missing = [p for p in required if key(p['operators']) not in lookup and
               key(list(reversed(p['operators']))) not in lookup]
    if missing:
        return {**output, 'reason': 'incomplete_selected_support', 'missing_products': missing,
                'missing_product_count': len(missing)}
    n = len(operators)
    means = np.asarray([lookup[key([o])] for o in operators], np.complex128)
    joint = np.empty((n, n), np.complex128)
    for i, a in enumerate(operators):
        for j, b in enumerate(operators):
            k, reverse = key([a, b]), key([b, a])
            joint[i, j] = lookup[k] if k in lookup else lookup[reverse]
    if not np.all(np.isfinite(joint)) or not np.all(np.isfinite(means)):
        raise ValueError('Retained moments must be finite double-precision values.')
    connected = joint - np.outer(means, means)
    exact_positions = [model.geometry.position(*model.geometry.factors[o['factor_index']]) for o in operators]
    # Cancel the arbitrary origin in exact geometry arithmetic. Converting
    # absolute positions first irreversibly loses small offsets at large origins.
    positions = np.asarray([[x-origin for x, origin in zip(position, exact_positions[0])]
                            for position in exact_positions], dtype=np.float64)
    vectors = np.asarray(model.geometry.vectors, np.float64)
    roundoff = 64*np.finfo(np.float64).eps
    coordinate_roundoff = 0.
    if mps and not basic and 'q' in state and result.get('orthonormal_frame_coefficients') is not None:
        coefficients = matrix_from_record(result['orthonormal_frame_coefficients'])
        # Both the operator contraction and the candidate metric enter the
        # normalized span trace. A pure candidate requires neither inversion.
        errors = coordinate_overlap_roundoff(coefficients, coefficients)
        coordinate_roundoff = float(2*np.trace(errors)/state['q'])
    first_allowance = (roundoff+coordinate_roundoff)*np.asarray(operator_scales, np.float64)
    second_allowance = (roundoff+coordinate_roundoff)*np.outer(operator_scales, operator_scales)
    mean_size, mean_error = np.sum(np.abs(means)), first_allowance.sum()
    allowance = float((second_allowance.sum()+roundoff*mean_size**2+2*mean_size*mean_error+mean_error**2)/n)
    first_defect = float(np.max(np.abs(means.imag)))
    second_defect = float(max(np.max(np.abs(joint.imag)), np.max(np.abs(joint-joint.T))))
    output.update(means=matrix_record(means), joint=matrix_record(joint), connected=matrix_record(connected),
        positions=positions.tolist(), arithmetic_allowance=allowance,
        candidate_coordinate_roundoff=coordinate_roundoff,
        position_reference_factor=operators[0]['factor_index'],
        position_convention='relative to the first selected factor; exact subtraction before float64 conversion',
        first_moment_allowances=first_allowance.tolist(), second_moment_allowances=second_allowance.tolist(),
        first_moment_reality_defect=first_defect, second_moment_reality_symmetry_defect=second_defect,
        moment_reality_symmetry_defect=max(first_defect, second_defect),
        arithmetic_scope='binary64 scale for this finite sum and any retained candidate-coordinate projection; no certified contraction, state, truncation or measurement error bound')
    if (np.any(np.abs(means.imag) > first_allowance) or np.any(np.abs(joint.imag) > second_allowance) or
            np.any(np.abs(joint-joint.T) > 2*second_allowance)):
        return {**output, 'reason': 'inconsistent_even_hermitian_moments'}

    def fourier(fractions):
        fractions = double_array(fractions, 'Reciprocal fractions', real=True)
        if fractions.shape != (model.geometry.dimension,) or not np.all(np.isfinite(fractions)):
            raise ValueError('Each momentum needs finite reciprocal fractions on every reference axis.')
        k = 2*np.pi*np.linalg.solve(vectors, fractions)
        phases = np.exp(1j*(positions @ k))
        raw = np.vdot(phases, joint @ phases)/n
        fluctuation = np.vdot(phases, connected @ phases)/n
        return {'reciprocal_fractions': fractions.tolist(), 'wavevector': k.tolist(),
                'raw': float(raw.real), 'connected': float(fluctuation.real),
                'mean_field': float(abs(means @ phases)**2/n),
                'imaginary_defect': float(max(abs(raw.imag), abs(fluctuation.imag))),
                'status': 'computed' if min(raw.real, fluctuation.real) >= -allowance and
                          max(abs(raw.imag), abs(fluctuation.imag)) <= allowance else 'inconsistent_moments'}

    output.update(status='computed', structure_factors=[fourier(k) for k in momenta], second_moments=[])
    if second_moment is not None:
        peak = fourier(second_moment['peak'])
        channel = second_moment['channel']
        if channel not in {'raw', 'connected'}:
            raise ValueError('Choose raw or connected structure factors explicitly.')
        # A periodic estimator needs the same local channel in every cell of
        # each selected sublattice, not a masked/windowed spatial sample.
        selected = {(model.geometry.factors[o['factor_index']]): (model.assignment[o['factor_index']], o['operator'])
                    for o in operators}
        basis = {b for _, b in selected}
        repeated = all(len({selected.get((cell, b)) for cell in model.geometry.cells}) == 1 and
                       None not in {selected.get((cell, b)) for cell in model.geometry.cells} for b in basis)
        inverse = np.linalg.inv(vectors)
        for axis in second_moment['axes']:
            if type(axis) is not int or not 0 <= axis < model.geometry.dimension:
                raise ValueError('Select a valid reference axis.')
            length = model.geometry.shape[axis]
            row = {'axis': axis, 'channel': channel, 'peak': peak, 'xi': None,
                   'status': 'unresolved', 'assumptions': second_moment['assumptions'],
                   'direction': 'reciprocal-axis direction; not a lattice-bond decay length'}
            if not repeated or not model.geometry.periodic[axis] or length < 3:
                row['reason'] = 'requires_complete_repeated_channel_and_periodic_axis_of_length_at_least_three'
            elif any(abs(float(f)*size-round(float(f)*size)) > 1e-10 for f, size, periodic in
                     zip(second_moment['peak'], model.geometry.shape, model.geometry.periodic) if periodic):
                row['reason'] = 'peak_not_on_finite_periodic_momentum_grid'
            else:
                offset = np.eye(model.geometry.dimension, dtype=np.float64)[axis]/length
                plus, minus = fourier(np.asarray(second_moment['peak'])+offset), fourier(np.asarray(second_moment['peak'])-offset)
                neighbor = (plus[channel]+minus[channel])/2
                row.update(plus=plus, minus=minus, neighbor_mean=neighbor,
                           neighbor_asymmetry=abs(plus[channel]-minus[channel]))
                if any(p['status'] != 'computed' for p in (peak, plus, minus)) or peak[channel] <= allowance or neighbor <= allowance:
                    row['reason'] = 'structure_factor_not_resolved_positive_at_roundoff_scale'
                elif peak[channel] < neighbor:
                    row['reason'] = 'declared_peak_below_neighbor_mean'
                else:
                    spacing = 1/float(np.linalg.norm(inverse[:, axis]))
                    xi = spacing/(2*np.sin(np.pi/length))*math.sqrt(peak[channel]/neighbor-1)
                    row.update(status='conditional_finite_estimate', xi=float(xi),
                               xi_over_effective_period=float(xi/(length*spacing)),
                               effective_period=length*spacing, direction_vector=(inverse[:, axis]*spacing).tolist(),
                               length_scope='declared physical position units; second moment, not asymptotic exponential decay')
            output['second_moments'].append(row)
    return output


def region_density_matrices(result, count, region, *, memory_bytes):
    """All transition density matrices Tr_B |n><m| on a bounded region.

    The same graded A-before-B coordinates serve full and compressed states.
    Sparse coefficient matrices retain every supplied amplitude and every
    environment coordinate; no intermediate sector projection is introduced.
    """
    from scipy import sparse
    from autotqft.realization.dense_reference import ReferenceUnavailable
    model = result.model
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    if (not region or sorted(set(region)) != list(region) or
            any(type(i) is not int or not 0 <= i < len(dimensions) for i in region)):
        raise ValueError('Use ordered unique physical region factors.')
    states = double_array(result.states, 'Region state columns')
    if type(count) is not int or not 1 <= count <= states.shape[1]:
        raise ValueError('Use a retained positive state count.')
    states = states[:, :count]
    d = math.prod(dimensions[i] for i in region)
    m = states.shape[0]
    indices = getattr(result, 'physical_indices', None)
    # Match the outer full-coordinate buffers. Only the compressed path
    # creates product-index digits, unique/sort tables and sparse coefficients.
    estimate = 128*2**20 + 16*6*m*count + 16*(count*count+8)*d*d
    if indices is not None:
        estimate += m*(1024+32*len(dimensions)+64*count)
    if indices is None:
        columns = states[:, None, :] if len(region) == len(dimensions) else subsystem_columns(model, states, region)
        return np.einsum('acn,bcm->mnab', columns, columns.conj(), optimize=True)
    indices = product_indices.array(indices, model.dimension)
    if indices.shape != (m,):
        raise ValueError('Use ordered unique physical product indices.')
    digits = [product_indices.digits(indices, math.prod(dimensions[i+1:]), dim) for i, dim in enumerate(dimensions)]
    complement = [i for i in range(len(dimensions)) if i not in region]
    coordinates = []
    for axes in (region, complement):
        values = np.zeros(m, product_indices.dtype(math.prod(dimensions[i] for i in axes)))
        for axis in axes:
            values = values*dimensions[axis]+digits[axis]
        coordinates.append(values)
    right, ri = np.unique(coordinates[1], return_inverse=True)
    parities = [model.spaces[s].parities for s in model.assignment]
    signs = np.ones(m, np.int8)
    for i, j in _graded_inversions(parities, list(region)+complement):
        signs *= 1-2*((np.asarray(parities[i], np.int8)[digits[i]] == -1) &
                      (np.asarray(parities[j], np.int8)[digits[j]] == -1))
    columns = [sparse.coo_array((states[:, k]*signs, (coordinates[0], ri)),
                               shape=(d, len(right))).tocsr() for k in range(count)]
    rho = np.empty((count, count, d, d), dtype=states.dtype)
    for a in range(count):
        for b in range(count):
            rho[a, b] = (columns[b] @ columns[a].conj().T).toarray()
    return rho


def region_distinguishability(result, candidates, *, regions, memory_bytes):
    """Test the complete parity-even local algebra of declared bounded regions.

    All transition density matrices enter, including off-diagonal transitions
    in the measured frame. For D(O)=V*OV-tr(V*OV)I/q, its Hilbert-Schmidt
    operator norm gives ||D(O)||_op <= sqrt(d_A)*||D|| for ||O||_op <= 1.
    A normalized Hermitian witness supplies a measured lower value. These are
    finite-frame floating estimates, with source subspace accuracy separate.
    """
    from scipy import linalg
    from autotqft.realization.dense_reference import ReferenceUnavailable
    states = double_array(result.states, 'Region distinguishability states')
    if (not candidates or any(type(q) is not int or not 1 <= q <= states.shape[1] for q in candidates) or
            not np.all(np.isfinite(states))):
        raise ValueError('Select nonempty retained state prefixes.')
    if np.linalg.norm(states[:, :max(candidates)].conj().T@states[:, :max(candidates)]-np.eye(max(candidates)), 'fro') > 2*result.quality['tolerance']:
        raise ValueError('Region distinguishability requires orthonormal physical state columns.')
    cuts = selected_regions(result.model, regions, require_exterior=False)
    estimate = storage_estimate(result.model, candidates, 'local_regions', frame_bytes=states.nbytes,
        regions=regions, coordinate_count=states.shape[0] if getattr(result, 'physical_indices', None) is not None else None)
    records = []
    for cut in cuts:
        region = cut['factor_indices']
        parity = np.array([1], np.int8)
        for i in region:
            parity = np.kron(parity, np.asarray(result.model.spaces[result.model.assignment[i]].parities, np.int8))
        d = len(parity)
        even = parity[:, None] == parity[None, :]
        for q in candidates:
            rho = region_density_matrices(result, q, region, memory_bytes=memory_bytes)
            mean = np.einsum('mmab->ab', rho)/q
            difference = rho-np.eye(q)[:, :, None, None]*mean
            difference *= even
            # Transpose physical matrix indices so this acts on vec(O).
            linear = difference.transpose(0, 1, 3, 2).reshape(q*q, d*d)
            _, singular, right = linalg.svd(linear, full_matrices=False)
            induced = float(singular[0])
            # SVD may leave roundoff in the forbidden algebra coordinates.
            # Remove it before a small Hermitian component is normalized.
            vector = right[0].conj().reshape(d, d) * even
            candidates_o = [(vector+vector.conj().T)/2, (vector-vector.conj().T)/(2j)]
            witness = np.zeros((d, d), dtype=states.dtype)
            value = np.zeros((q, q), dtype=states.dtype)
            deviation = 0.
            for operator in candidates_o:
                norm = float(np.max(np.abs(linalg.eigvalsh(operator))))
                if norm == 0:
                    continue
                operator = operator/norm
                projected = np.einsum('mnab,ba->mn', difference, operator)
                current = float(linalg.svdvals(projected)[0])
                if current > deviation:
                    witness, value, deviation = operator, projected, current
            records.append({'q': q, 'factor_indices': region, 'region_dimension': d,
                'informative': q > 1, 'hilbert_schmidt_induced_norm': induced,
                'all_unit_norm_local_operators_upper_estimate': float(math.sqrt(d)*induced),
                'witness_scalar_deviation': deviation, 'witness_operator': matrix_record(witness),
                'witness_projected_deviation': matrix_record(value),
                'average_region_density_matrix': matrix_record(mean),
                'frame_orthogonality_error': float(np.linalg.norm(states[:, :q].conj().T@states[:, :q]-np.eye(q), 'fro'))})
    return {'status': 'computed', 'regions': records,
        'algebra': 'all parity-even Hermitian operators on each declared physical region',
        'scope': 'local distinguishability of the supplied span; source accuracy, other supports, size scaling and phase remain separate',
        'floating_point_certified': False,
        'limitations': ['q=1 scalar projection is vacuous', 'no claim outside the declared regions',
                        'matching individual state density matrices alone does not establish subspace indistinguishability']}


def local_diagnostics(result, candidates, *, factor_indices=None, pairs=None, memory_bytes=2**30):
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
            rho = region_density_matrices(result, q, [i], memory_bytes=memory_bytes)
            values = []
            for number, operator in enumerate(operators):
                value = np.einsum('ab,mnba->mn', operator, rho, optimize=True)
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
            transitions = region_density_matrices(result, q, [i, j], memory_bytes=memory_bytes)
            rho = np.einsum('mmab->ab', transitions, optimize=True)/q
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


def column_parities(model, states, tolerance, *, physical_indices=None):
    """Numerical total-parity support, without projecting or rotating columns.

    Sum both sectors directly. Computing a tiny minority weight as 1 minus a
    majority weight would lose the amplitude needed for the parity check.
    """
    states = double_array(states, "Entanglement state columns")
    tolerance = float(double_array(tolerance, "Parity amplitude tolerance", real=True))
    indices = None if physical_indices is None else product_indices.array(physical_indices, model.dimension)
    if (states.ndim != 2 or states.shape[0] != (model.dimension if indices is None else len(indices)) or
            not np.all(np.isfinite(states)) or not math.isfinite(tolerance) or tolerance <= 0):
        raise ValueError("Finite physical columns and a positive state tolerance are required.")
    parities = [model.spaces[s].parities for s in model.assignment]
    if not any(-1 in p for p in parities):
        return [{"status": "ungraded"} for _ in range(states.shape[1])]
    shape = tuple(len(p) for p in parities)
    signs = np.ones(shape if indices is None else len(indices), dtype=np.int8)
    for i, values in enumerate(parities):
        if -1 in values:
            if indices is None:
                axis_shape = [1]*len(shape)
                axis_shape[i] = len(values)
                signs *= np.asarray(values, dtype=np.int8).reshape(axis_shape)
            else:
                digits = product_indices.digits(indices, math.prod(shape[i+1:]), len(values))
                signs *= np.asarray(values, dtype=np.int8)[digits]
    odd = signs.reshape(-1) == -1
    del signs
    records = []
    for column in states.T:
        component = column[odd]
        odd_weight = float(np.vdot(component, component).real)
        del component
        component = column[~odd]
        even_weight = float(np.vdot(component, component).real)
        del component
        norm = even_weight + odd_weight
        if not math.isfinite(norm) or norm <= 0 or abs(norm-1) > tolerance:
            raise ValueError("Parity state normalization failed.")
        even_weight, odd_weight = even_weight/norm, odd_weight/norm
        minority = math.sqrt(min(even_weight, odd_weight))
        resolved = minority <= tolerance
        records.append({"status": "resolved" if resolved else "mixed",
                        "value": (1 if even_weight >= odd_weight else -1) if resolved else None,
                        "even_weight": even_weight, "odd_weight": odd_weight,
                        "minority_amplitude": minority, "amplitude_tolerance": tolerance,
                        "normalization_correction": norm-1})
    return records


def schmidt_data(column, *, tolerance):
    """Double-precision Schmidt probabilities and entropies of one pure state."""
    column = double_array(column, 'Schmidt coefficient matrix')
    if column.ndim != 2 or not np.all(np.isfinite(column)):
        raise ValueError('Use one finite bipartite coefficient matrix.')
    return schmidt_probabilities(np.linalg.svd(column, compute_uv=False)**2, tolerance)


def schmidt_block_data(blocks, *, tolerance):
    """Schmidt spectrum from independent coefficient blocks.

    Ambient zero singular values are represented by an explicit coordinate
    scope rather than allocating an array of product-dimension length.
    """
    blocks = [double_array(b, 'Schmidt coefficient block') for b in blocks]
    if not blocks or any(b.ndim != 2 or not np.all(np.isfinite(b)) for b in blocks):
        raise ValueError('Use nonempty finite bipartite coefficient blocks.')
    probabilities = np.concatenate([np.linalg.svd(b, compute_uv=False)**2 for b in blocks])
    result = schmidt_probabilities(np.sort(probabilities)[::-1], tolerance)
    result['spectrum_scope'] = 'all coefficient-block singular values; omitted ambient singular values are exactly zero'
    return result


def schmidt_probabilities(probabilities, tolerance):
    norm = float(probabilities.sum())
    if not math.isfinite(norm) or norm <= 0 or abs(norm-1) > tolerance:
        raise ValueError('Schmidt state normalization failed.')
    probabilities /= norm
    positive = probabilities > 0
    purity = float(np.dot(probabilities, probabilities))
    return {'schmidt_probabilities': probabilities.tolist(),
            'entanglement_energies': [-math.log(p) if p > 0 else None for p in probabilities],
            'entropy_nats': float(-np.dot(probabilities[positive], np.log(probabilities[positive]))),
            'renyi2_nats': -math.log(purity), 'purity': purity, 'normalization_correction': norm-1}


def ordinary_entanglement(result, candidates, *, regions=None, memory_bytes=None):
    """Pure-column Schmidt data; physical fermion EE requires resolved parity.

    The original A-before-B Schmidt calculation remains available as a labelled
    diagnostic for parity-mixed columns. No state or Hamiltonian is changed.
    """
    model = result.model
    regions = selected_regions(model, regions)
    q = max(candidates)
    coordinates = getattr(result, 'physical_indices', None)
    parities = column_parities(model, result.states[:, :q], result.quality["tolerance"], physical_indices=coordinates)
    records = []
    for region in regions:
        indices = region["factor_indices"]
        coordinate_info = {}
        if coordinates is None:
            columns = subsystem_columns(model, result.states[:, :q], indices)
        else:
            blocks, coordinate_info = compressed_subsystem_blocks(model, result.states[:, :q], coordinates,
                                                                  indices, memory_bytes=memory_bytes)
        states = []
        for k in range(q):
            schmidt = (schmidt_data(columns[:, :, k], tolerance=result.quality['tolerance']) if coordinates is None else
                       schmidt_block_data([b[:, :, k] for b in blocks], tolerance=result.quality['tolerance']))
            normalization = schmidt.pop('normalization_correction')
            applicable = parities[k]["status"] != "mixed"
            states.append({"state_index": k + 1, "energy": float(result.energies[k]),
                           "status": "computed" if applicable else "diagnostic_only_parity_mixed",
                           "parity": parities[k],
                           **(schmidt if applicable else {key: None for key in schmidt}),
                           **({} if applicable else {"schmidt_diagnostic": schmidt}),
                           "normalization_correction": normalization})
        records.append({**region, **({'compressed_coordinates': coordinate_info} if coordinate_info else {}),
                        "factors": [model.geometry.factors[i] for i in indices],
                        "complement": [f for i, f in enumerate(model.geometry.factors) if i not in indices],
                        "states": states})
    return {"status": "computed" if regions else "inapplicable_single_factor",
            "state_kind": "explicit_coherent_combinations" if hasattr(result, 'state_selection') else "individual_pure_solver_columns",
            "subsystem_convention": "region before complement; each preserves physical factor order; graded permutation",
            "parity_criterion": "minority-sector amplitude <= retained state tolerance; no projection or basis rotation",
            "physical_entropy_state_indices": [k+1 for k, p in enumerate(parities) if p["status"] != "mixed"],
            "parity_mixed_state_indices": [k+1 for k, p in enumerate(parities) if p["status"] == "mixed"],
            "entropy": "total von Neumann entropy in nats; not entropy density",
            "zero_schmidt_weight": "null entanglement energy denotes positive infinity; no weight clipping",
            "basis_scope": ("explicit coefficient-selected states; no automatic MES or ground-state inference"
                            if hasattr(result, 'state_selection') else
                            "individual numerical eigenvectors, not MES; degenerate-subspace rotations can change these entropies"),
            "gamma": None, "edge_CFT": None, "chiral_central_charge": None,
            "limitations": ["ordinary cuts do not define a TEE subtraction", "ES alone has no universal category-to-spectrum match",
                            "parity-mixed columns retain mathematical Schmidt diagnostics only; physical entropy fields are null",
                            "resolved parity does not establish ground-state coverage or remove degenerate-basis dependence"],
            "regions": records}
