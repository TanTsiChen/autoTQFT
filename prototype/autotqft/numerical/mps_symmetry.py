"""Finite-MPS partial physical permutations through native charge-block contractions.

This measures an explicitly supplied action, not a symmetry or momentum label.
"""

import numpy as np

from autotqft.numerical import mps
from autotqft.numerical.basis import _factor_indices, reordered_indices


def permuted_prefixes(state, basis, blocks):
    """Yield Schmidt-weighted partial actions at explicit block boundaries.

    Each item of ``blocks`` permutes the next contiguous group of physical
    factors: [(2, 0, 1), (5, 3, 4)] shifts two three-site rings. Output position
    j receives the specified input factor, as in mps.permute. Blocks cover a
    prefix, not necessarily the entire chain. Their physical interpretation
    and compatibility with a desired cut are the caller's responsibility.

    Supply a canonically prepared finite MPS in the declared physical basis.
    TeNPy contracts left-canonical tensors, retaining native charge blocks.
    The existing graded-coordinate operation supplies fermionic signs. There
    is no state swap, new SVD, truncation, inverse Gram matrix or division of
    a measured action by small Schmidt values. Source tensors are unchanged.

    At bond b, ``weighted_action`` is the native charge-block matrix
    diag(s) L.conj().T T_prefix L diag(s), where L denotes the original left
    Schmidt vectors. Its trace is the normalized state's partial-permutation
    expectation. Its nonzero eigenvalues equal those of T_prefix rho_prefix.
    They combine probabilities with symmetry phases only when the physical
    reduced state and the action have the required compatibility. Generic
    nonnormal matrices and tiny eigenvalues need their own conditioning review;
    this operation neither assigns momentum nor repairs/projectively fits data.

    A block temporarily groups its explicit physical legs; its cost grows with
    the product of those local dimensions and the two boundary bonds. Choose
    blocks for the actual action, rather than grouping a long prefix blindly.
    Results are yielded so callers need not retain every boundary matrix.
    """
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.mps import MPSEnvironment

    mps._check(state, basis)
    if state.norm == 0 or any(form is None for form in state.form):
        raise ValueError('Supply a nonzero, canonically prepared finite MPS.')
    if any(s.ndim != 1 for s in state._S):
        raise ValueError('Prepare the native MPS before measuring Schmidt actions.')
    groups, start = [], 0
    for block in blocks:
        order = _factor_indices(block)
        end = start+len(order)
        if not order or end > state.L or sorted(order) != list(range(start, end)):
            raise ValueError('Each block must permute the next nonempty contiguous group.')
        for j, i in enumerate(order, start):
            if basis.states[i] != basis.states[j] or basis.parities[i] != basis.parities[j]:
                raise ValueError('A physical permutation needs matching local bases and grading.')
            state.sites[i].leg.test_equal(state.sites[j].leg)
        groups.append((start, end, order))
        start = end
    if not groups:
        raise ValueError('Supply at least one physical permutation block.')

    action = MPSEnvironment(state, state).get_LP(0, store=False)
    for start, end, order in groups:
        labels = [f'p{i}' for i in range(start, end)]
        tensor = state.get_B(start, form='A').replace_label('p', labels[0])
        for i in range(start+1, end):
            following = state.get_B(i, form='A').replace_label('p', f'p{i}')
            tensor = npc.tensordot(tensor, following, axes=('vR', 'vL'))
        tensor = tensor.transpose(['vL', *labels, 'vR'])
        changed = tensor.transpose(['vL', *[f'p{i}' for i in order], 'vR'])
        changed = changed.replace_labels([f'p{i}' for i in order], labels)
        if any(-1 in p for p in basis.parities[start:end]):
            dimensions = basis.dimensions[start:end]
            rows = np.arange(int(np.prod(dimensions)), dtype=np.int64)
            mapped, signs = reordered_indices(dimensions, basis.parities[start:end],
                                             rows, [i-start for i in order])
            physical_signs = np.empty_like(signs)
            physical_signs[mapped] = signs
            pipe = npc.LegPipe([changed.get_leg(p) for p in labels], sort=False, bunch=False)
            changed = changed.combine_legs([labels], pipes=[pipe])
            changed.iscale_axis(physical_signs, changed.get_leg_labels()[1])
            changed = changed.split_legs()
        contracted = npc.tensordot(action, changed, axes=('vR', 'vL'))
        action = npc.tensordot(tensor.conj(), contracted,
            axes=([p+'*' for p in labels]+['vL*'], labels+['vR*']))
        singular = state.get_SR(end-1)
        weighted = action.scale_axis(singular, 'vR*').scale_axis(singular, 'vR')
        del tensor, changed, contracted
        yield {'bond': end, 'weighted_action': weighted.transpose(['vR*', 'vR']),
               'probabilities': singular**2}
        del weighted
