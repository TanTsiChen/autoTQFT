"""Schmidt spectra from explicit pure-state coefficients, without solve metadata."""

import math

import numpy as np
from scipy import linalg

from autotqft.numerical.precision import double_array


def _singular_values(matrix):
    """Native SVD of checked coefficients; retry nonconvergence with gesvd."""
    try:
        return linalg.svd(matrix, compute_uv=False, check_finite=False, lapack_driver='gesdd')
    except linalg.LinAlgError:
        # Keep overwrite_a=False so the backup receives the original matrix.
        return linalg.svd(matrix, compute_uv=False, check_finite=False, lapack_driver='gesvd')


def _von_neumann_objective(blocks):
    """S1 and its real-coordinate derivative on actual coefficient blocks.

    Contract [-log(rho_A)-S] |psi> through the native Schmidt decomposition.
    Exactly zero Schmidt weights contribute zero; no probability floor,
    inverse Gram transformation or finite-difference gradient is used.
    """
    q = blocks[0].shape[2]
    flat = [b.reshape(-1, q) for b in blocks]

    def evaluate(x):
        c = x[:q]+1j*x[q:]
        matrices = [b @ c for b in blocks]
        norm = sum(float(np.vdot(a, a).real) for a in matrices)
        if not math.isfinite(norm) or norm <= 0:
            raise ValueError('Entropy requires a finite nonzero physical ray.')
        entropy = 0.
        action = np.zeros(q, np.complex128)
        metric = np.zeros_like(action)
        for matrix, coefficients in zip(matrices, flat):
            try:
                u, singular, vh = linalg.svd(matrix, full_matrices=False,
                                             lapack_driver='gesdd')
            except linalg.LinAlgError:
                u, singular, vh = linalg.svd(matrix, full_matrices=False,
                                             lapack_driver='gesvd')
            probabilities = singular**2/norm
            weight = np.zeros_like(probabilities)
            positive = probabilities > 0
            weight[positive] = -np.log(probabilities[positive])
            entropy += float(np.dot(probabilities, weight))
            action += coefficients.conj().T @ ((u*(singular*weight)) @ vh).ravel()
            metric += coefficients.conj().T @ matrix.ravel()
            del u, singular, vh, probabilities, weight, positive
        gradient = 2*(action-entropy*metric)/norm
        return entropy, np.r_[gradient.real, gradient.imag]

    return evaluate


def schmidt_data(column, *, tolerance):
    """Double-precision Schmidt probabilities and entropies of one pure state."""
    column = double_array(column, 'Schmidt coefficient matrix')
    if column.ndim != 2 or not np.all(np.isfinite(column)):
        raise ValueError('Use one finite bipartite coefficient matrix.')
    return schmidt_probabilities(_singular_values(column)**2, tolerance)


def schmidt_block_data(blocks, *, tolerance):
    """Schmidt spectrum from independent coefficient blocks.

    Ambient zero singular values are represented by an explicit coordinate
    scope rather than allocating an array of product-dimension length.
    """
    blocks = [double_array(b, 'Schmidt coefficient block') for b in blocks]
    if not blocks or any(b.ndim != 2 or not np.all(np.isfinite(b)) for b in blocks):
        raise ValueError('Use nonempty finite bipartite coefficient blocks.')
    probabilities = np.concatenate([_singular_values(b)**2 for b in blocks])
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


def coefficient_blocks(states, dimensions, parities, indices, region):
    """Bipartite coefficients on explicit physical support, without an ambient ket.

    Independent connected components of the left/right support graph retain all
    amplitudes and fermionic signs. Inputs are validated physical columns/indices
    and a proper region; no charge name or research decision enters the split.
    """
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    from autotqft.numerical.basis import reordered_indices

    m, q = states.shape
    selected = set(region)
    complement = [i for i in range(len(dimensions)) if i not in selected]
    mapped, signs = reordered_indices(dimensions, parities, indices, list(region)+complement)
    right_dimension = math.prod(dimensions[i] for i in complement)
    left, li = np.unique(mapped//right_dimension, return_inverse=True)
    right, ri = np.unique(mapped % right_dimension, return_inverse=True)
    del mapped
    vertices = len(left)+len(right)
    graph = sparse.coo_array((np.ones(m, np.int8), (li, ri+len(left))), shape=(vertices, vertices)).tocsr()
    count, labels = connected_components(graph, directed=False)
    left_sizes = np.bincount(labels[:len(left)], minlength=count)
    right_sizes = np.bincount(labels[len(left):], minlength=count)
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
    return blocks
