"""Physical pure columns: ordinary NPZ storage, contractions and Schmidt entropy.

Columns can be supplied analytically or computed; energies and solve reports
are not measurement inputs. Optional sorted product indices give each stored
row its physical coordinate; omitted amplitudes are exactly zero. Momentum or
other non-product coordinates must first be expanded by their actual basis map.
"""

import json
import math
from pathlib import Path

import numpy as np
from scipy import linalg

from autotqft.numerical.basis import ProductBasis
from autotqft.numerical.precision import double_array
from autotqft.numerical.basis import reorder_factors, reordered_indices, _factor_indices
from autotqft.numerical.schmidt import schmidt_data, schmidt_block_data, coefficient_blocks
from autotqft.numerical import product_indices


def _columns(states, basis, indices=None):
    states = double_array(states, 'Physical state columns')
    if indices is not None:
        indices = product_indices.array(indices, basis.dimension)
    rows = basis.dimension if indices is None else len(indices)
    if (states.ndim != 2 or states.shape[0] != rows or states.shape[1] < 1
            or not np.all(np.isfinite(states))):
        raise ValueError('Supply finite columns on the declared physical product coordinates.')
    return states, indices


def save(path, states, basis, *, indices=None):
    """Save amplitudes and their basis to a new file; no Hamiltonian is stored."""
    states, indices = _columns(states, basis, indices)
    coordinates = {} if indices is None else {'indices': product_indices.encode(indices, basis.dimension)}
    with Path(path).open('xb') as stream:
        np.savez(stream, states=states, basis=np.asarray(json.dumps(basis.record(), allow_nan=False)), **coordinates)


def load(path):
    """Return (columns, basis, indices); indices=None denotes the full product basis."""
    with np.load(path, allow_pickle=False) as archive:
        basis = ProductBasis(**json.loads(str(archive['basis'])))
        states = archive['states']
        indices = product_indices.decode(archive['indices'], basis.dimension) if 'indices' in archive else None
    states, indices = _columns(states, basis, indices)
    return states, basis, indices


def concatenate(sources):
    """Join explicitly selected columns on their union of physical coordinates.

    Each source is (columns, basis, indices), as returned by load. Slice columns
    before calling; apply explicit coherent coefficients to the returned array.
    Neither path identity, eigenvalue order nor a sector label selects states.
    No normalization, orthogonalization or ambient zero filling is implicit.
    """
    sources = list(sources)
    if not sources:
        raise ValueError('Supply at least one selected source.')
    basis = sources[0][1]
    if any(b != basis for _, b, _ in sources):
        raise ValueError('Selected columns must use the same ordered physical basis.')
    checked = [_columns(s, basis, i) for s, _, i in sources]
    full = any(i is None for _, i in checked)
    if full:
        indices = None
    elif all(np.array_equal(checked[0][1], i) for _, i in checked[1:]):
        indices = checked[0][1]
    else:
        indices = np.unique(np.concatenate([i for _, i in checked]))
    rows = basis.dimension if full else len(indices)
    result = np.zeros((rows, sum(s.shape[1] for s, _ in checked)),
                      dtype=np.result_type(*(s.dtype for s, _ in checked)))
    first = 0
    for states, support in checked:
        destination = slice(None) if support is None else (support if full else np.searchsorted(indices, support))
        result[destination, first:first+states.shape[1]] = states
        first += states.shape[1]
    return result, basis, indices


def overlap(left, left_basis, right, right_basis, *, left_indices=None, right_indices=None):
    """Actual cross-overlap, preserving phases and norms; no self-Gram shortcut."""
    if left_basis != right_basis:
        raise ValueError('Contract states in the same ordered physical basis.')
    left, li = _columns(left, left_basis, left_indices)
    right, ri = _columns(right, right_basis, right_indices)
    if li is None and ri is None:
        return left.conj().T @ right
    if li is None:
        return left[ri].conj().T @ right
    if ri is None:
        return left.conj().T @ right[li]
    if np.array_equal(li, ri):
        return left.conj().T @ right
    _, a, b = np.intersect1d(li, ri, assume_unique=True, return_indices=True)
    return left[a].conj().T @ right[b]


def permute(states, basis, order, *, indices=None):
    """Apply a supplied physical factor permutation, including fermionic signs.

    Output factor j receives input factor order[j]. This is an active operation
    in the SAME physical basis, so corresponding local labels/grading must agree.
    It is not a lattice symmetry or modular operation merely because it is a
    permutation. The caller owns that physical interpretation and any extra
    on-site/gauge phases. Return (columns, basis, indices), also for reduced
    support; no ambient Hilbert-space array is constructed in that case.
    """
    states, indices = _columns(states, basis, indices)
    order = _factor_indices(order)
    if (sorted(order) != list(range(len(basis.factors))) or
            any(basis.states[j] != basis.states[i] or basis.parities[j] != basis.parities[i]
                for j, i in enumerate(order))):
        raise ValueError('Use a complete physical permutation preserving local labels and grading.')
    if indices is None:
        return reorder_factors(states, basis.dimensions, basis.parities, order), basis, None
    rows, signs = reordered_indices(basis.dimensions, basis.parities, indices, order)
    sort = np.argsort(rows)
    return states[sort]*signs[sort, None], basis, rows[sort]


def project(states, images, basis, *, indices=None, image_indices=None):
    """Raw V†W and distance of each supplied image W to span(V).

    Both arrays use the same physical basis; their row supports may differ.
    No norm, phase, orthogonality or unitary repair is performed. SciPy pivoted
    QR supplies only the projector used in the DIRECT vector residual, avoiding
    cancellation from subtracting two nearly equal squared Gram contractions.
    Source rank, norms, Gram change and leakage remain numerical observations,
    not physical acceptance gates. Images may come from an explicit microscopic
    operation or another independently computed frame, without a solve receipt.
    For a symmetry action, leakage checks span closure, not individual eigenrays.
    Even zero leakage does not make the original columns symmetry eigenvectors.
    A phase of matrix's diagonal is not a quantum number: check W[:, j]-lambda*V[:, j]
    in aligned physical coordinates for each proposed symmetry eigenvalue.
    An energy window cutting a degenerate multiplet can fail closure even when
    all retained vectors are accurate energy eigenstates.
    """
    states, indices = _columns(states, basis, indices)
    images, image_indices = _columns(images, basis, image_indices)
    if states.shape[1] != images.shape[1]:
        raise ValueError('Supply one image for each original column.')
    gram = states.conj().T @ states
    image_gram = images.conj().T @ images
    matrix = overlap(states, basis, images, basis,
                     left_indices=indices, right_indices=image_indices)
    q, r, _ = linalg.qr(states, mode='economic', pivoting=True)
    resolution = np.finfo(np.float64).eps*max(states.shape)*abs(r[0, 0])
    rank = int(np.count_nonzero(abs(np.diag(r)) > resolution))
    q = q[:, :rank]
    coefficients = overlap(q, basis, images, basis,
                           left_indices=indices, right_indices=image_indices) if rank else np.empty((0, images.shape[1]), images.dtype)
    same = ((indices is None and image_indices is None) or
            (indices is not None and image_indices is not None and np.array_equal(indices, image_indices)))
    if same:
        residual = images-q @ coefficients
    else:
        rows = None if indices is None or image_indices is None else np.union1d(indices, image_indices)
        residual = np.zeros((basis.dimension if rows is None else len(rows), images.shape[1]),
                            np.result_type(states.dtype, images.dtype))
        def positions(support):
            return slice(None) if support is None else support if rows is None else np.searchsorted(rows, support)
        residual[positions(image_indices)] = images
        residual[positions(indices)] -= q @ coefficients
    leakage = np.linalg.norm(residual, axis=0)
    return {'matrix': matrix, 'source_gram': gram, 'image_gram': image_gram,
            'span_rank': rank, 'rank_resolution': float(resolution),
            'leakage_per_column': leakage, 'leakage_frobenius': float(np.linalg.norm(leakage)),
            'gram_change_frobenius': float(np.linalg.norm(image_gram-gram))}


def parity(states, basis, *, indices=None):
    """Normalized total-parity weights, computed once independently of cuts.

    A parity-mixed ray remains pure. This diagnostic neither projects it nor
    classifies a small minority weight through a physical tolerance.
    """
    states, indices = _columns(states, basis, indices)
    if not any(-1 in signs for signs in basis.parities):
        norms = np.linalg.norm(states, axis=0)
        if np.any(norms == 0) or not np.all(np.isfinite(norms)):
            raise ValueError('Parity weights require a finite nonzero ray.')
        return [{'even_weight': 1., 'odd_weight': 0., 'minority_amplitude': 0.}
                for _ in states.T]
    parity = np.ones(len(states), dtype=np.int8)
    rows = np.arange(len(states)) if indices is None else indices
    for i, signs in enumerate(basis.parities):
        if -1 not in signs:
            continue
        digit = product_indices.digits(rows, math.prod(basis.dimensions[i+1:]), len(signs))
        parity *= np.asarray(signs, dtype=np.int8)[digit]
    odd = parity == -1
    result = []
    for column in states.T:
        weights = [float(np.vdot(column[mask], column[mask]).real) for mask in (~odd, odd)]
        norm = sum(weights)
        if not math.isfinite(norm) or norm <= 0:
            raise ValueError('Parity weights require a finite nonzero ray.')
        result.append({'even_weight': weights[0]/norm, 'odd_weight': weights[1]/norm,
                       'minority_amplitude': math.sqrt(min(weights)/norm)})
    return result


def schmidt_blocks(states, basis, *, region, indices=None):
    """Bipartite coefficient blocks for one explicit graded physical cut.

    Each block has axes (region, complement, supplied column). Distinct blocks
    have disjoint left and right support. This prepares reusable coefficients,
    not density matrices: arbitrary coherent combinations can be contracted
    without repeating the physical-coordinate permutation for every ray.
    """
    states, indices = _columns(states, basis, indices)
    region, complement = basis.partition(region)
    if indices is None:
        reshaped = reorder_factors(states, basis.dimensions, basis.parities, region+complement)
        return [reshaped.reshape(math.prod(basis.dimensions[i] for i in region), -1, states.shape[1])]
    return coefficient_blocks(states, basis.dimensions, basis.parities, indices, region)


def entropy(states, basis, *, region, indices=None, normalization_tolerance=1e-8):
    """Schmidt quantities of the explicit graded cut, for each supplied ray.

    region contains integer positions in this state's basis. For physical
    (cell, site_name) labels, use basis.indices(factors), repeating the lookup
    on the returned basis after rearrangement. These are tensor-factor indices,
    not the many-body support rows supplied through indices.

    Return a dict with ``region``, ``states`` and ``scope``. ``states`` contains
    one observation dict per input column, with both ``entropy_nats`` (von
    Neumann) and ``renyi2_nats`` from the same Schmidt calculation. Select the
    desired field from each item; this operation has no entropy-order argument.

    Rays need not be orthogonal or eigenstates. A parity-mixed fermionic ray is
    still pure, but its conditional Schmidt entropy is not automatically a
    physical fermion entropy. Use parity() separately if that diagnostic is
    needed. normalization_tolerance checks only the squared norm; no projection
    or parity classification changes the requested cut.
    """
    if not math.isfinite(normalization_tolerance) or not 0 < normalization_tolerance < 1:
        raise ValueError('Use a positive finite normalization tolerance below one.')
    region = _factor_indices(region)
    blocks = schmidt_blocks(states, basis, region=region, indices=indices)
    observations = []
    for j in range(blocks[0].shape[2]):
        measured = (schmidt_data(blocks[0][:, :, j], tolerance=normalization_tolerance) if indices is None
                    else schmidt_block_data([b[:, :, j] for b in blocks], tolerance=normalization_tolerance))
        observations.append(measured)
    return {'region': sorted(region), 'states': observations,
            'scope': 'Schmidt quantities of the explicit graded cut; physical fermion entropy requires definite total parity. No eigenstate, ground-space or TEE inference.'}
