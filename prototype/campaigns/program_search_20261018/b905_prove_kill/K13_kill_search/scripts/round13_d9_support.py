"""Conditional frame mixed-map and top-residue bounds, for every U and p.

Only necessary parameter ranges are enumerated here. No residual parameter
row is claimed to be an action, a lift, or a conjugacy class of subimages.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import echelon, nullspace, pack, rank, span
from round10_d9_kernel_bounds import subspaces
from round10_d9_mixed import peak_bytes

ROOT = Path(__file__).resolve().parents[1]


def canonical(rows):
    rows = echelon(rows)
    for i, x in enumerate(rows):
        for y in reversed(rows[:i]):
            if x >> (y.bit_length()-1) & 1:
                x ^= y
        rows[i] = x
    return tuple(rows)


def walsh(values):
    out = np.asarray(values, dtype=np.int64).copy()
    for k in range(out.size.bit_length()-1):
        width = 1 << k
        blocks = out.reshape(-1, 2*width)
        a, b = blocks[:, :width].copy(), blocks[:, width:].copy()
        blocks[:, :width], blocks[:, width:] = a+b, a-b
    return out


def frame_action(affine, permutations):
    columns = [pack((x >> i) & 1 for x in affine) for i in range(40)]
    independent, places = [], []
    for i, x in enumerate(columns):
        if rank(independent+[x]) > len(independent):
            independent.append(x)
            places.append(i)
    assert len(independent) == 6
    values = span(independent)
    maps = [dict(zip(values, span([columns[p[i]] for i in places]))) for p in permutations]
    moving = canonical(x ^ m[x] for m in maps for x in values)
    fixed = canonical(x for x in values if all(m[x] == x for m in maps))
    return moving, fixed


class ConditionalSupport:
    def __init__(self, affine, polynomial, invariant, class_index):
        self.affine_words = span(affine)
        self.invariant = invariant
        self.dimension = len(invariant)
        polynomial_words = span(polynomial)
        self.polynomial_values = [polynomial_words[x] & ((1 << 32)-1) for x in span(invariant)]
        self.polynomial_basis_values = [polynomial_words[x] & ((1 << 32)-1) for x in invariant]
        self.incidence = np.zeros(1 << self.dimension, dtype=np.uint64)
        for i, value in enumerate(self.polynomial_values):
            self.incidence[i] = sum(1 << a for a in range(1, 64)
                                    if not value & self.affine_words[a] & ((1 << 32)-1))
        self.class_index = class_index
        self.queries = []
        self.cache = {}
        self.reduction_cache = {}
        self.top_cache = {}

    def query(self, basis, lam):
        key = (tuple(basis), lam)
        if key not in self.cache:
            words = span(basis)
            support_mask = sum(1 << a for i, a in enumerate(words) if (i & lam).bit_count() & 1)
            support = (self.incidence & np.uint64(support_mask)) != 0
            spectrum = walsh(support)
            ordered = sorted(map(int, spectrum[1:]), reverse=True)
            sums = np.cumsum([0]+ordered, dtype=np.int64)
            bounds = []
            for p in range(self.dimension+1):
                size = 1 << (self.dimension-p)
                numerator = int(spectrum[0])+int(sums[size-1])
                bounds.append(numerator//size)
            rec = dict(query_index=len(self.queries), mixed_basis=list(basis), functional=lam,
                       support_size=int(spectrum[0]),
                       nonzero_fourier_histogram=dict(sorted(Counter(map(int, spectrum[1:])).items())),
                       intersection_bounds_by_polynomial_dimension=bounds)
            self.cache[key] = rec
            self.queries.append(rec)
        return self.cache[key]

    def reduce(self, basis, p):
        basis = canonical(basis)
        key = (basis, p)
        if key in self.reduction_cache:
            return self.reduction_cache[key]
        current, trace = basis, []
        while current:
            forbidden, indices = [], []
            for lam in range(1, 1 << len(current)):
                query = self.query(current, lam)
                upper = query['intersection_bounds_by_polynomial_dimension'][p]
                if 4*upper < 1 << p and rank(forbidden+[lam]) > len(forbidden):
                    forbidden.append(lam)
                    indices.append(query['query_index'])
            if not forbidden:
                break
            values = span(current)
            current = canonical(values[x] for x in nullspace(forbidden, len(current)))
            trace.append(indices)
        result = dict(mixed_basis=list(current), mixed_dimension=len(current), trace=trace,
                      **self.top_bound(current, p))
        self.reduction_cache[key] = result
        return result

    def top_bound(self, basis, p):
        key = (tuple(basis), p)
        if key in self.top_cache:
            return self.top_cache[key]
        words = span(basis)
        targets = [self.affine_words[x] & ((1 << 32)-1) for x in basis]
        dimensions = []
        eligible = {0}
        for i, a in enumerate(words[1:], 1):
            values = [v & self.affine_words[a] for v in self.polynomial_basis_values]
            dimension = self.dimension-(rank(targets+values)-len(targets))
            dimensions.append(dimension)
            if p <= dimension:
                eligible.add(i)
        best = 0
        for sub in subspaces(len(basis)):
            if len(sub) > best and all(x in eligible for x in span(sub)):
                best = len(sub)
        result = dict(top_multiplier_dimensions=dimensions,
                      top_dimension_upper=best)
        self.top_cache[key] = result
        return result


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_sign_transfer.json',
             'results/round12_d9_frame_kernel.json',
             'results/round12_d9_frame_kernel_verification.json',
             'results/round9_d9_sections.json',
             'results/round13_d9_graded_verification.json']
    sign, frame, frame_check, sections, graded = [json.loads((ROOT/n).read_text()) for n in names]
    assert frame_check['status'].startswith('PASS') and graded['status'].startswith('PASS')
    affine = sign['residue_code_basis']
    records = []
    for row, section, middle in zip(frame['records'], sections['records'], graded['records']):
        ci, q = row['class_index'], row['permutation_rank']
        if ci in (0, 12):
            continue
        moving, fixed = frame_action(affine, section['permutations'])
        d, f = len(moving), len(fixed)
        assert (d, f) == (row['moving_frame_dimension'], row['fixed_frame_dimension'])
        support = ConditionalSupport(affine, sign['polynomial_basis'], row['invariant_polynomial_basis'], ci)
        fixed_words = span(fixed)
        intersections = []
        for coordinates in subspaces(f):
            u = canonical(fixed_words[x] for x in coordinates)
            h = len(u)
            e = h+d-rank(list(u)+list(moving))
            m = canonical(nullspace(list(u)+list(moving), 6))
            assert len(m) == 6-d-h+e
            if q-d+e <= 0:
                intersections.append(dict(frame_intersection_basis=list(u), h=h, e=e,
                                          mixed_initial_basis=list(m), frame_bound_excluded=True))
                continue
            profiles = [dict(polynomial_rank=p, **support.reduce(m, p))
                        for p in range(len(row['invariant_polynomial_basis'])+1)]
            intersections.append(dict(frame_intersection_basis=list(u), h=h, e=e,
                                      mixed_initial_basis=list(m), frame_bound_excluded=False,
                                      profiles=profiles))
        records.append(dict(class_index=ci, permutation_rank=q,
                            moving_frame_basis=list(moving), fixed_frame_basis=list(fixed),
                            invariant_polynomial_basis=row['invariant_polynomial_basis'],
                            fixed_middle_witt_index=middle['fixed_middle_witt_index'],
                            frame_intersections=intersections, support_queries=support.queries))
        print('class', ci, 'frame intersections', len(intersections), 'support queries', len(support.queries), flush=True)
    out = dict(status='CONDITIONAL_MIXED_SUPPORT_AND_TOP_RESIDUE_COVER', full_branch_closed=False,
               frame_intersections=sum(len(r['frame_intersections']) for r in records),
               support_queries=sum(len(r['support_queries']) for r in records), records=records,
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round13_d9_support.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], out['frame_intersections'], out['support_queries'], flush=True)


if __name__ == '__main__':
    main()
