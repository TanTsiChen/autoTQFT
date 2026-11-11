"""Exact joint Lie-span certificates across a supplied list of matrix blocks.

A valid finite-field full rank proves the characteristic-zero full rank.
A smaller specialized rank is inconclusive. This operation does not assert that
the supplied continuous generators are reachable by braids, or that the block
list exhausts a category's fusion sectors. Those are different propositions.
"""
from itertools import accumulate

from flint import fmpz, nmod_mat
import numpy as np
import sympy

from autotqft.backends.cyclotomic import Cyclotomic


def _require(test, reason):
    if not test:
        raise ValueError(reason)


class _Span:
    def __init__(self, width, prime):
        self.width, self.p = width, prime
        self.basis = np.zeros((0, width), dtype=np.int64)
        self.pivots = []

    def add(self, rows):
        rows = np.asarray(rows, dtype=np.int64).reshape(-1, self.width) % self.p
        if self.pivots:
            rows = (rows-rows[:, self.pivots]@self.basis) % self.p
        rows = rows[np.any(rows, axis=1)]
        if not len(rows):
            return rows
        reduced, rank = nmod_mat(rows.tolist(), self.p).rref()
        if not rank:
            return np.zeros((0, self.width), dtype=np.int64)
        fresh = np.array([[int(reduced[i, j]) for j in range(self.width)] for i in range(rank)], dtype=np.int64)
        pivots = [int(np.flatnonzero(row)[0]) for row in fresh]
        _require(not set(pivots)&set(self.pivots), 'overlapping independent pivots')
        if self.pivots:
            self.basis = (self.basis-self.basis[:, pivots]@fresh) % self.p
        self.basis = np.concatenate([self.basis, fresh])
        self.pivots += pivots
        _require(np.array_equal(self.basis[:, self.pivots], np.eye(len(self.pivots), dtype=np.int64)), 'invalid modular RREF')
        return fresh


def joint_lie_span(data, *, prime, root, progress=None):
    """Prove a full direct sum using common, not independently chosen, controls.

    `seeds` and `adjoint_actions` are lists of tuples of matrices. One tuple
    contains one matrix for every declared block. Every seed is traceless.
    Repeated commutators with all adjoint actions give exact Lie expressions.
    No independently supplied rank or Boolean result is read.
    """
    k = Cyclotomic(data['conductor'])
    dims = list(data['block_dimensions'])
    _require(isinstance(dims, list) and bool(dims) and all(type(d) is int and d >= 2 for d in dims), 'nonempty block dimensions at least two required')
    _require(type(prime) is int and bool(fmpz(prime).is_prime()), 'prime modulus required')
    _require(type(root) is int and 0 < root < prime, 'finite-field root must be in 1,...,p-1')
    _require(pow(root, k.n, prime) == 1 and
             all(pow(root, k.n//q, prime) != 1 for q in sympy.factorint(k.n)), 'root must have exactly the declared conductor')
    _require(sum(int(k.mod[i])*pow(root, i, prime) for i in range(len(k.mod))) % prime == 0, 'invalid cyclotomic specialization')
    offsets = [0]+list(accumulate(d*d for d in dims))
    width = offsets[-1]
    _require(width*(prime-1)**2+prime < 2**63-1 and 2*max(dims)*(prime-1)**2 < 2**63-1,
             'selected modulus exceeds safe exact integer-kernel bounds')

    def element(x):
        out = 0
        for i in reversed(range(len(x))):
            numerator, denominator = int(x[i].p), int(x[i].q)
            if denominator % prime == 0:
                raise ValueError('denominator vanishes at selected prime')
            out = (out*root+numerator*pow(denominator, -1, prime)) % prime
        return out

    def tuples(values, *, traceless):
        _require(isinstance(values, list) and bool(values), 'nonempty control tuple list required')
        result = []
        for blocks in values:
            _require(len(blocks) == len(dims), 'every common control must cover every declared block')
            row = []
            for raw, d in zip(blocks, dims):
                a = k.matrix(raw)
                _require(len(a) == d and len(a[0]) == d, 'wrong control block dimension')
                if traceless:
                    _require(k.trace(a) == k.zero, 'seeds must be exactly traceless before specialization')
                row.append(np.array([[element(x) for x in rr] for rr in a], dtype=np.int64))
            result.append(row)
        return result

    seeds = tuples(data['seeds'], traceless=True)
    actions = tuples(data['adjoint_actions'], traceless=False)
    span = _Span(width, prime)
    fresh = span.add(np.array([np.concatenate([a.reshape(-1) for a in blocks]) for blocks in seeds]))
    history, target = [len(span.pivots)], sum(d*d-1 for d in dims)
    def observe(stage):
        if progress is not None:
            try:
                progress({'stage': stage, 'rank': len(span.pivots), 'target': target, 'prime': prime})
            except Exception:
                pass  # Observation is not mathematical authority.
    while len(fresh) and len(span.pivots) < target:
        observe('joint_lie_rank')
        pieces = [fresh[:, offsets[i]:offsets[i+1]].reshape(-1, d, d) for i, d in enumerate(dims)]
        commutators = []
        for controls in actions:
            blocks = [(g@x-x@g) % prime for g, x in zip(controls, pieces)]
            _require(all(np.all(np.trace(x, axis1=1, axis2=2) % prime == 0) for x in blocks), 'commutator trace failed')
            commutators.append(np.concatenate([a.reshape(len(fresh), -1) for a in blocks], axis=1))
        fresh = span.add(np.concatenate(commutators))
        history.append(len(span.pivots))
    rank = len(span.pivots)
    observe('joint_lie_rank_complete')
    return {'claim': 'full_joint_traceless_lie_span', 'status': 'proved' if rank == target else 'inconclusive',
            'block_dimensions': dims, 'prime': prime, 'root': root,
            'rank_lower_bound': rank, 'dimension_upper_bound': target, 'rank_history': history,
            'proof_rule': 'nonzero_specialized_minor_lifts_to_characteristic_zero_v1',
            'category_universality': 'unresolved',
            'unverified_bridges': ['reachability of the supplied seed and adjoint controls from braid words',
                'completeness of category fusion-sector coverage', 'physical code embeddings and register composition']}
