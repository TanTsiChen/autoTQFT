"""Finite entropy combinations, independent of state solvers and research hosts."""

from itertools import combinations

import numpy as np

from autotqft.numerical.precision import double_array
from autotqft.numerical.basis import _factor_indices


def entropy_subtraction(entropy, *, regions, construction='kitaev_preskill'):
    """Measure a finite KP or LW combination on explicitly chosen A, B, C.

    ``entropy(region)`` returns a real scalar, or a one-dimensional array for
    the same ordered pure states on every call, in nats. Bind the chosen state
    and numerical options in that function; retain its state/parity/truncation
    diagnostics there. Neither energies nor a producer/session are inputs.
    For example, for a native MPS::

        psi.canonical_form()
        entropy_subtraction(
            lambda r: mps.entropy(psi, basis, region=r)['entropy_nats'],
            regions=[A, B, C])

    KP returns -S(A)-S(B)-S(C)+S(AB)+S(AC)+S(BC)-S(ABC).
    LW returns (S(AB)+S(BC)-S(B)-S(ABC))/2. Its annular B has two
    separated connecting pieces. KP uses a disk partition with triple junctions.
    Factor sets alone cannot establish either geometry or the relevant length
    scales. Examine regions, boundaries, state/cut precision and size dependence
    before interpreting this finite value as log(total quantum dimension).
    See hep-th/0510092 and cond-mat/0510613. Signed finite values are preserved;
    the function neither infers a phase nor sets an entropy-error allowance.

    The callback owns valid factor ranges and Schmidt calculations. This
    operation checks only the disjoint elementary sets, finite binary64
    entropies and consistent scalar/column shape. It evaluates each required
    union once and returns all terms. No solve, state selection or refinement
    is implicit. Exceptions from the measurement propagate to the caller.
    """
    if construction not in ('kitaev_preskill', 'levin_wen') or len(regions) != 3:
        raise ValueError('Select a KP/LW construction and three elementary regions A, B, C.')
    regions = [_factor_indices(r) for r in regions]
    if any(not r or any(i < 0 for i in r)
           or len(set(r)) != len(r) for r in regions):
        raise ValueError('Each elementary region needs distinct nonnegative factor indices.')
    sets = [set(r) for r in regions]
    if any(a & b for a, b in combinations(sets, 2)):
        raise ValueError('The elementary regions A, B, C must be disjoint.')
    weights = ({'A': -1., 'B': -1., 'C': -1., 'AB': 1., 'AC': 1., 'BC': 1., 'ABC': -1.}
               if construction == 'kitaev_preskill' else
               {'AB': .5, 'BC': .5, 'B': -.5, 'ABC': -.5})
    pieces = dict(zip('ABC', sets))
    terms, values = [], []
    for name, coefficient in weights.items():
        region = sorted(set.union(*(pieces[p] for p in name)))
        value = double_array(entropy(region), 'Region entropy', real=True)
        if (value.ndim > 1 or not value.size or not np.all(np.isfinite(value))
                or values and value.shape != values[0].shape):
            raise ValueError('Return finite entropies with the same scalar or column shape for every region.')
        values.append(value.copy())
        terms.append({'name': name, 'region': region, 'coefficient': coefficient,
                      'entropy_nats': value.tolist()})
    result = np.tensordot(np.asarray(list(weights.values()), np.float64), np.stack(values), axes=1)
    return {'construction': construction, 'terms': terms, 'gamma_finite_nats': result.tolist()}
