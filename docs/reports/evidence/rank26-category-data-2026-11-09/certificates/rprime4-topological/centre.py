"""Exact NF-to-centre replay, with no temporary-workspace dependencies.

All acceptance conditions use require(), including under python -O.
Coordinates are rational polynomials in w modulo Phi_24(w).
"""
from collections import Counter
from itertools import product
import math
import time

from flint import fmpq, fmpq_mat, fmpq_poly, fmpz, nmod_mat
from ufc.verify import (Category, CertificateError, LABELS, ZERO, ONE, W,
                        RADICAL_BASIS, require, mul, power, conjugate, decode,
                        encode, inverse_matrix, transport, GALOIS_POWERS,
                        expect_rejection)


def mm(a, b):
    require(bool(a) and bool(b) and len(a[0]) == len(b), 'matrix shape mismatch')
    out = [[ZERO for _ in b[0]] for _ in a]
    support = [[(j, x) for j, x in enumerate(row) if x] for row in b]
    for i, row in enumerate(a):
        for k, x in enumerate(row):
            if x:
                for j, y in support[k]:
                    out[i][j] = out[i][j] + mul(x, y)
    return out


def identity(n):
    return [[ONE if i == j else ZERO for j in range(n)] for i in range(n)]


def matrix(rows):
    return [[decode(x) for x in row] for row in rows]


def exact_integer(x):
    require(all(x[j] == 0 for j in range(1, len(x))) and x[0].denominator == 1,
            'expected an exact integer')
    return int(x[0])


class Tube:
    def __init__(self, spec):
        self.category = cat = Category(spec)
        cat.check_domain()
        self.r = range(1, 7)
        self.ids = {a: i + 1 for i, a in enumerate(LABELS)}
        self.N = {(self.ids[a], self.ids[b], self.ids[c]): n for (a, b, c), n in cat.N.items()}
        self.F, self.FI = {}, {}
        for (a, b, c, d), (left, right, f) in cat.blocks.items():
            if not left:
                continue
            inverse = inverse_matrix(f)
            require(mm(f, inverse) == identity(len(f)), 'associator inverse')
            for ri, (e, i, j) in enumerate(left):
                for ci, (q, k, ell) in enumerate(right):
                    key = tuple(self.ids[x] for x in (a, b, c, d, e, q)) + (i, j, k, ell)
                    if f[ri][ci]:
                        self.F[key] = f[ri][ci]
                    if inverse[ci][ri]:
                        self.FI[key] = inverse[ci][ri]
        self.dual = {i: self.ids[cat.dual[a]] for a, i in self.ids.items()}
        self.dims = {i: ONE if i <= 4 else 4 * ONE + 3 * RADICAL_BASIS[1] for i in self.r}
        self.basis = [(i, j, a, q, mu, nu) for i, j, a, q in product(self.r, repeat=4)
                      for mu in range(1, self.n(a, i, q) + 1)
                      for nu in range(1, self.n(j, a, q) + 1)]
        self.index = {b: i for i, b in enumerate(self.basis)}
        self.diagonal = [i for i, b in enumerate(self.basis) if b[0] == b[1]]
        self.db = [self.basis[i] for i in self.diagonal]
        self.diag_index = {b: i for i, b in enumerate(self.db)}
        require((len(self.basis), len(self.diagonal)) == (432, 168), 'tube basis sizes')

    def n(self, a, b, c):
        return self.N.get((a, b, c), 0)

    def multiply(self, y, x):
        middle, target, b, p, rho, sigma = y
        source, j, a, q, mu, nu = x
        if j != middle:
            return {}
        out = {}
        n, f, fi = self.n, self.F, self.FI
        for c, d in product(self.r, repeat=2):
            if not n(b, a, c) * n(c, source, d) * n(target, c, d):
                continue
            for lam in range(1, n(b, a, c) + 1):
                for u in range(1, n(c, source, d) + 1):
                    for beta in range(1, n(b, q, d) + 1):
                        v1 = fi.get((b, a, source, d, c, q, lam, u, mu, beta), ZERO)
                        if not v1:
                            continue
                        for delta in range(1, n(p, a, d) + 1):
                            v2 = f.get((b, middle, a, d, p, q, rho, delta, nu, beta), ZERO)
                            if not v2:
                                continue
                            v12 = mul(v1, v2)
                            for v in range(1, n(target, c, d) + 1):
                                v3 = fi.get((target, b, a, d, p, c, sigma, delta, lam, v), ZERO)
                                if v3:
                                    key = self.index[source, target, c, d, u, v]
                                    out[key] = out.get(key, ZERO) + mul(v12, v3)
        return {k: v for k, v in out.items() if v}

    def central_lifts(self, witness, controls=False):
        require(witness['coefficient_map'] == 'sigma_5: w -> w^5', 'half-braiding coefficient map')
        require([v['label'] for v in witness['lifts']] == LABELS[:4], 'central lift domain')
        gamma = {}
        for record in witness['lifts']:
            z = self.ids[record['label']]
            require(len(record['half_braiding']) == 6, 'incomplete central lift')
            gamma[z] = {a: transport(decode(row), GALOIS_POWERS)
                        for a, row in zip(self.r, record['half_braiding'])}
        def check_lifts(gammas):
            blocks = coordinates = 0
            cat = self.category
            for z, g in gammas.items():
                require(g[1] == ONE and all(mul(v, conjugate(v)) == ONE for v in g.values()),
                        'half-braiding unit or unitarity')
                for a, b, d in product(self.r, repeat=3):
                    key1 = (z, a, b, d)
                    left, right, f1 = cat.block(*(LABELS[i-1] for i in key1))
                    if not left:
                        continue
                    l2, r2, f2 = cat.block(*(LABELS[i-1] for i in (a, z, b, d)))
                    l3, r3, f3 = cat.block(*(LABELS[i-1] for i in (a, b, z, d)))
                    require(left == l2 and right == l3 and r2 == r3, 'central channel identification')
                    outcomes = {e for e, _, _ in right}
                    require(len(outcomes) == 1, 'non-simple invertible transport')
                    t = self.ids[next(iter(outcomes))]
                    composition = mm(mm(inverse_matrix(f1), f2), inverse_matrix(f3))
                    factor = mul(g[a], g[b])
                    require(all(mul(x, factor) == (g[t] if i == j else ZERO)
                                for i, row in enumerate(composition) for j, x in enumerate(row)),
                            'half-braiding coherence')
                    blocks += 1
                    coordinates += len(left)**2
            return blocks, coordinates
        blocks, coordinates = check_lifts(gamma)
        count = 0
        for z, t in product(gamma, repeat=2):
            zt = next(c for c in self.r if self.n(z, t, c))
            for a in self.r:
                outcome = next(c for c in self.r if self.n(a, zt, c))
                scalars = [self.category.block(*(LABELS[i-1] for i in key))[2][0][0]
                           for key in ((z, t, a, outcome), (z, a, t, outcome), (a, z, t, outcome))]
                p, q, r = scalars
                value = mul(mul(mul(p, power(q, -1)), r), mul(gamma[z][a], gamma[t][a]))
                require(value == gamma[zt][a], 'central tensor product')
                count += 1
        require([gamma[i][i] for i in range(1, 5)] == [ONE, power(W, 6), -ONE, -power(W, 6)],
                'semion/fermion self-braidings')
        require(mul(gamma[2][3], gamma[3][2]) == ONE, 'g/h monodromy')
        negative = []
        if controls:
            bad = {z: values.copy() for z,values in gamma.items()}
            bad[2][5] = -bad[2][5]
            negative.append(expect_rejection('corrupted half-braiding', lambda: check_lifts(bad)))
        # The stated supports force every multiplicative tensor character to
        # be trivial, proving uniqueness of lifts of invertible parent objects.
        require(all(self.n(*x) for x in [(5,5,5), (5,5,6), (5,5,2), (5,5,4), (5,6,3)]),
                'tensor-character argument hypotheses')
        subsets = []
        for mask in product((False, True), repeat=6):
            sub = {a for a, yes in zip(self.r, mask) if yes}
            if 1 not in sub or any(self.dual[a] not in sub for a in sub):
                continue
            if all(not self.n(a, b, c) or c in sub for a, b in product(sub, repeat=2) for c in self.r):
                subsets.append(sorted(sub))
        require(sorted(map(len, subsets)) == [1, 2, 2, 2, 4, 6], 'parent fusion subcategories')
        return gamma, {'half_braiding_blocks': blocks, 'half_braiding_coordinates': coordinates,
                       'central_product_identities': count, 'parent_fusion_subcategory_ranks': sorted(map(len, subsets)),
                       'negative_controls': negative}

    def kernel(self, saved, split, minor, controls=False):
        started = time.perf_counter()
        require(saved['diagonal_tube_basis'] == [list(x) for x in self.db], 'diagonal tube basis')
        k = matrix(saved['kernel'])
        free = [i-1 for i in split['free_rows']]
        require(len(k) == 168 and all(len(row) == 52 for row in k), 'kernel shape')
        require(len(set(free)) == 52 and all(0 <= i < 168 for i in free), 'kernel free rows')
        require([k[i] for i in free] == identity(52), 'kernel independence witness')
        ks = [[(j, v) for j, v in enumerate(row) if v] for row in k]
        self.K, self.free = k, free
        free_lookup = {self.diagonal[i]: j for j, i in enumerate(free)}
        bypair = {(i,j): [x for x,b in enumerate(self.basis) if b[:2] == (i,j)]
                  for i,j in product(self.r, repeat=2)}
        rows_wanted = set(x-1 for x in minor['pivot_rows'])
        cols = [x-1 for x in minor['pivot_columns']]
        require(len(rows_wanted) == len(cols) == len(set(cols)) == 116, 'rank-minor domain')
        require(all(0 <= j < 168 for j in cols), 'rank-minor column')
        selected = {}
        self.traces = [[ZERO for _ in self.db] for _ in self.r]
        self.partial_products = {}
        negative_row = None
        row_number = 0
        units = {i: (i,i,1,i,1,1) for i in self.r}
        for xi, x in enumerate(self.basis):
            targets = bypair[x[:2]]
            rowmap = {out: j for j,out in enumerate(targets)}
            rows = [{} for _ in targets]
            for zi, z in enumerate(self.db):
                if z[0] == x[1]:
                    left = self.multiply(z, x)
                    if z == units[x[1]]:
                        require(left == {xi: ONE}, 'left boundary unit')
                    for out, v in left.items():
                        row = rows[rowmap[out]]
                        row[zi] = row.get(zi, ZERO) + v
                    self.traces[z[1]-1][zi] += left.get(xi, ZERO)
                    if x[0] == x[1]:
                        self.partial_products[zi, self.diag_index[x]] = [
                            (free_lookup[out], v) for out,v in left.items() if out in free_lookup]
                if z[1] == x[0]:
                    right = self.multiply(x, z)
                    if z == units[x[0]]:
                        require(right == {xi: ONE}, 'right boundary unit')
                    for out, v in right.items():
                        row = rows[rowmap[out]]
                        row[zi] = row.get(zi, ZERO) - v
            for row in rows:
                row = {j: a for j,a in row.items() if a}
                accumulator = [ZERO for _ in range(52)]
                for j,a in row.items():
                    for column,b in ks[j]:
                        accumulator[column] += mul(a,b)
                require(not any(accumulator), 'exact centre-kernel equation')
                if row_number in rows_wanted:
                    selected[row_number] = [row.get(j,ZERO) for j in cols]
                if row and negative_row is None:
                    negative_row = row
                row_number += 1
            if (xi+1) % 40 == 0 or xi == 431:
                print(f'Centre kernel: {xi+1}/432 tube generators, {row_number} exact rows', flush=True)
        require(row_number == 19744 and set(selected) == rows_wanted, 'commutator coverage')
        p, root = minor['prime'], minor['root']
        require(p == 1009 and fmpz(p).is_prime(), 'rank-specialization prime')
        require((pow(root,8,p)-pow(root,4,p)+1) % p == 0, 'rank-specialization root')
        def reduce(value):
            answer = 0
            for j in range(len(value)):
                q = value[j]
                require(int(q.denominator) % p != 0, 'rank-minor denominator vanishes')
                answer += int(q.numerator) * pow(int(q.denominator), -1, p) * pow(root,j,p)
            return answer % p
        residue = [[reduce(v) for v in selected[i]] for i in sorted(rows_wanted)]
        rank = nmod_mat(residue, p).rank()
        require(rank == 116, 'rank-minor is singular')
        negative = []
        if controls:
            row = negative_row
            column = next(iter(row))
            bad = [v.copy() for v in k]
            bad[column][0] += ONE
            def corrupt_kernel():
                result = sum((mul(v,bad[j][0]) for j,v in row.items()), ZERO)
                require(result == ZERO, 'corrupted kernel violates centrality')
            negative.append(expect_rejection('corrupted centre kernel', corrupt_kernel))
            bad_rank = [v.copy() for v in residue]
            bad_rank[0] = [0]*116
            negative.append(expect_rejection('singular rank minor',
                lambda: require(nmod_mat(bad_rank,p).rank() == 116, 'singular rank minor rejected')))
        return {'tube_dimension': 432, 'diagonal_coordinates': 168, 'commutator_rows': row_number,
                'kernel_coordinates': row_number*52, 'minor_prime': p, 'minor_rank': rank,
                'centre_rank': 52, 'boundary_unit_identities': 864,
                'elapsed_seconds': time.perf_counter()-started, 'negative_controls': negative}

    def action(self, vector):
        require(mm(self.K, [[vector[i]] for i in self.free]) == [[v] for v in vector],
                'proposed annular element is not central')
        partial = [[ZERO for _ in self.db] for _ in self.free]
        for (zi,xi), terms in self.partial_products.items():
            if vector[zi]:
                for out,value in terms:
                    partial[out][xi] += mul(vector[zi],value)
        return mm(partial,self.K)

    def split_and_spectrum(self, split, spectrum, gamma, controls=False):
        delta = decode(split['quadratic_splitting_discriminant'])
        require(delta != ZERO, 'zero splitting discriminant')
        units = [[(decode(x[0]),decode(x[1])) for x in row]
                 for row in split['primitive_idempotents_in_kernel_coordinates']]
        require(len(units) == 52 and all(len(row) == 52 for row in units), 'idempotent shape')
        u0 = [[x[0] for x in row] for row in units]
        u1 = [[x[1] for x in row] for row in units]
        eigen = [(decode(x[0]),decode(x[1])) for x in split['separating_eigenvalues']]
        require(len(eigen) == 52, 'separating eigenvalue count')
        norm = lambda x: mul(x[0],x[0])-mul(delta,mul(x[1],x[1]))
        require(all(norm((eigen[i][0]-eigen[j][0],eigen[i][1]-eigen[j][1]))
                    for i in range(52) for j in range(i)), 'separating eigenvalues collide')
        require(all(any(norm(units[i][j]) for i in range(52)) for j in range(52)), 'zero eigenvector')
        seed = [[fmpq_poly([(37*j+19*j*j)%101-50])] for j in range(1,53)]
        separating = self.action([row[0] for row in mm(self.K,seed)])
        require(separating == matrix(split['separating_action']), 'NF-derived separating action')
        z0,z1 = mm(separating,u0),mm(separating,u1)
        def check_eigenvalues(values):
            for i,j in product(range(52),repeat=2):
                a,b = units[i][j]
                c,d = values[j]
                require(z0[i][j] == mul(a,c)+mul(delta,mul(b,d)) and
                        z1[i][j] == mul(a,d)+mul(b,c), 'primitive-idempotent eigen-equation')
        check_eigenvalues(eigen)
        tubeunit = [ONE if a == 1 else ZERO for i,j,a,q,mu,nu in self.db]
        require(all(sum(u0[i],ZERO) == tubeunit[self.free[i]] and sum(u1[i],ZERO) == ZERO
                    for i in range(52)), 'primitive idempotents do not sum to the unit')
        # Distinct eigenvalues and sum 1 prove that these nonzero vectors
        # are the complete orthogonal primitive idempotents. Either complex
        # square root of delta is valid; the norm tests certify both choices.
        p0,p1 = mm(self.K,u0),mm(self.K,u1)
        traces0,traces1 = mm(self.traces,p0),mm(self.traces,p1)
        objects = spectrum['objects']
        require(len(objects) == 52 and [x['id'] for x in objects] == list(range(1,53)), 'object domain')
        restrictions,dims,degrees = [],[],[]
        for j,obj in enumerate(objects):
            require(all(traces1[a][j] == ZERO for a in range(6)), 'irrational restriction trace')
            vals = [exact_integer(traces0[a][j]) for a in range(6)]
            require(all(v >= 0 for v in vals), 'negative regular-module trace')
            degree = math.isqrt(sum(vals))
            require(degree > 0 and degree**2 == sum(vals) and all(v % degree == 0 for v in vals),
                    'simple tube-module degree')
            restriction = [v//degree for v in vals]
            require(sum(restriction) == degree, 'restriction multiplicities')
            dim = sum((restriction[a-1]*self.dims[a] for a in self.r),ZERO)
            require(restriction == obj['restriction'] and degree == obj['tube_module_dimension'] and
                    dim == decode(obj['FPdim_coefficients']), 'object dimension or restriction witness')
            require(obj['FPdim_pair_1_d'] == [sum(restriction[:4]),sum(restriction[4:])],
                    'dimension polynomial presentation')
            restrictions.append(restriction)
            dims.append(dim)
            degrees.append(degree)
        require(sum(v*v for v in degrees) == 432, 'Wedderburn dimension')
        rotation = [ONE if a == i and mu == nu else ZERO for i,j,a,q,mu,nu in self.db]
        loops = {z: [power(gamma[z][i],-1) if a == z else ZERO
                     for i,j,a,q,mu,nu in self.db] for z in (2,3)}
        operators = {'twist_inverse': self.action(rotation),
                     'g_monodromy': self.action(loops[2]), 'h_monodromy': self.action(loops[3])}
        twists = [x['twist_exponent_mod24'] for x in objects]
        require(all(type(v) is int and 0 <= v < 24 for v in twists), 'twist exponent domain')
        expected = {'twist_inverse': [power(W,-v) for v in twists]}
        for name in ('g_monodromy','h_monodromy'):
            require(all(x[name] in (-1,1) for x in objects), 'monodromy eigenvalue domain')
            expected[name] = [x[name]*ONE for x in objects]
        for name,op in operators.items():
            for uk in (u0,u1):
                result = mm(op,uk)
                require(all(result[i][j] == mul(uk[i][j],expected[name][j])
                            for i,j in product(range(52),repeat=2)), 'annular action: '+name)
        lifts = {}
        for a in range(4):
            matches = [j for j,r in enumerate(restrictions) if r == [int(i == a) for i in range(6)]]
            require(len(matches) == 1, 'unique invertible central lift')
            lifts[a+1] = matches[0]
            require(power(W,twists[matches[0]]) == gamma[a+1][a+1], 'twist orientation calibration')
        require({j for j,d in enumerate(dims) if d == ONE} == set(lifts.values()), 'centre invertibles')
        bidx = [j for j,x in enumerate(objects) if x['g_monodromy'] == 1]
        fidx = [j for j in bidx if objects[j]['h_monodromy'] == 1]
        require((len(bidx),len(fidx)) == (26,16), 'bosonic/fermionic sector ranks')
        dimc = sum((mul(d,d) for d in self.dims.values()),ZERO)
        globaldims = [sum((mul(dims[j],dims[j]) for j in indices),ZERO)
                      for indices in (range(52),bidx,fidx)]
        require(globaldims == [mul(dimc,dimc),mul(dimc,dimc)/2,mul(dimc,dimc)/4], 'global dimensions')
        gauss = [sum((mul(mul(dims[j],dims[j]),power(W,twists[j])) for j in indices),ZERO)
                 for indices in (range(52),bidx)]
        require(gauss == [dimc,mul(dimc,power(ONE+power(W,6),-1))], 'Gauss sums')
        require(mul(gauss[1],mul(RADICAL_BASIS[1],power(dimc,-1))) == power(W,-3), 'B central charge')
        negative = []
        if controls:
            bad = eigen.copy()
            bad[0] = (bad[0][0]+ONE,bad[0][1])
            negative.append(expect_rejection('corrupted splitting eigenvalue', lambda: check_eigenvalues(bad)))
            altered = twists.copy()
            altered[lifts[2]] = (altered[lifts[2]]+1)%24
            negative.append(expect_rejection('corrupted semion twist',
                lambda: require(power(W,altered[lifts[2]]) == gamma[2][2], 'twist orientation mismatch')))
        self.u0,self.u1,self.objects,self.dims52 = u0,u1,objects,dims
        self.restrictions,self.twists,self.lifts = restrictions,twists,lifts
        self.bidx,self.fidx,self.dimc = bidx,fidx,dimc
        return {'primitive_idempotents': 52, 'restriction_trace_coordinates': 312,
                'annular_actions_checked': list(operators), 'centre_rank': 52, 'bosonic_rank': 26,
                'super_modular_rank': 16, 'central_lift_object_ids': {LABELS[a-1]: j+1 for a,j in lifts.items()},
                'global_dimensions': [encode(d) for d in globaldims],
                'gauss_sums': [encode(v) for v in gauss], 'bosonic_central_charge_mod8': '-1',
                'negative_controls': negative}

    def modular(self, split, modular, controls=False):
        f,fi,n = self.F,self.FI,self.n
        rotation = [[ZERO for _ in self.db] for _ in self.db]
        for col,(i,_,a,q,mu,nu) in enumerate(self.db):
            ib = self.dual[i]
            pref = mul(power(f[ib,i,ib,ib,1,1,1,1,1,1],-1),mul(self.dims[i],power(self.dims[a],-1)))
            for p in self.r:
                for u in range(1,n(ib,a,p)+1):
                    for v in range(1,n(a,ib,p)+1):
                        value = ZERO
                        for lam in range(1,n(p,i,a)+1):
                            first = f.get((p,i,ib,p,a,1,lam,v,1,1),ZERO)
                            if not first:
                                continue
                            for beta in range(1,n(ib,q,a)+1):
                                second = fi.get((ib,a,i,a,p,q,u,lam,mu,beta),ZERO)
                                third = f.get((ib,i,a,a,1,q,1,1,nu,beta),ZERO)
                                if second and third:
                                    value += mul(first,mul(second,third))
                        rotation[self.diag_index[a,a,ib,p,u,v]][col] = mul(pref,value)
        require(rotation == matrix(split['weighted_rotation']), 'NF-derived strand-bending coordinates')
        square = mm(rotation,rotation)
        require(mm(square,square) == identity(168), 'four annular quarter-turns')
        moved = mm(rotation,self.K)
        action = [moved[j] for j in self.free]
        require(mm(self.K,action) == moved, 'strand-bending preserves the centre')
        s = matrix(modular['normalized_S'])
        require(len(s) == 52 and all(len(row) == 52 for row in s), 'S domain')
        # Fix the geometric convention explicitly. The stored modular S is
        # the inverse quarter-turn and T is the positive ribbon twist.
        require(modular['raw_rotation_satisfies_ST_cubed_equals_S_squared'] is False,
                'unexpected annular orientation convention')
        def check_extraction(candidate):
            raw = [[conjugate(x) for x in row] for row in candidate]
            rhs = [[mul(raw[i][j],mul(self.dims52[j],power(self.dims52[i],-1)))
                    for j in range(52)] for i in range(52)]
            require(mm(action,self.u0) == mm(self.u0,rhs) and mm(action,self.u1) == mm(self.u1,rhs),
                    'S is not the NF-derived quarter-turn')
        check_extraction(s)
        require(all(s[i][j] == s[j][i] for i,j in product(range(52),repeat=2)), 'S symmetry')
        dagger = [[conjugate(s[j][i]) for j in range(52)] for i in range(52)]
        require(mm(s,dagger) == identity(52), 'S unitarity')
        require(modular['twists_mod24'] == self.twists, 'T differs from NF-derived annular twists')
        st = [[mul(v,power(W,self.twists[j])) for j,v in enumerate(row)] for row in s]
        c = mm(s,s)
        require(mm(mm(st,st),st) == c, '(ST)^3 = S^2')
        dual = [i-1 for i in modular['duality']]
        require(len(dual) == 52 and sorted(dual) == list(range(52)), 'charge conjugation permutation')
        require(all(c[i][j] == (ONE if j == dual[i] else ZERO) for i,j in product(range(52),repeat=2)),
                'charge conjugation')
        unit = self.lifts[1]
        require(modular['unit'] == unit+1, 'modular unit')
        require(all(s[unit][j] == mul(self.dims52[j],power(self.dimc,-1)) for j in range(52)),
                'vacuum S row')
        for name,parent_label in (('g_monodromy',2),('h_monodromy',3)):
            row = s[self.lifts[parent_label]]
            require(all(mul(row[j],self.dimc) == self.objects[j][name]*self.dims52[j]
                        for j in range(52)), 'S/annular monodromy compatibility')
        b = self.bidx
        sb = [[mul(RADICAL_BASIS[1],s[i][j]) for j in b] for i in b]
        sbt = [[mul(v,power(W,self.twists[b[j]])) for j,v in enumerate(row)] for row in sb]
        require(mm(mm(sbt,sbt),sbt) == [[mul(power(W,-3),v) for v in row] for row in mm(sb,sb)],
                'B modular anomaly')
        require(mm(sb,[[conjugate(sb[j][i]) for j in range(26)] for i in range(26)]) == identity(26),
                'B modular nondegeneracy and unitarity')
        negative = []
        if controls:
            bad = [row.copy() for row in s]
            bad[0][0] += ONE
            negative.append(expect_rejection('corrupted S coordinate', lambda: check_extraction(bad)))
        self.S,self.dual52,self.unit52,self.SB = s,dual,unit,sb
        return {'strand_bending_coordinates': 168**2, 'S_coordinates': 52**2,
                'modular_relations_exact': True, 'vacuum_dimensions_exact': True,
                'orientation': 'inverse geometric quarter-turn; positive ribbon twists',
                'negative_controls': negative}

    def fusion_and_structure(self, fusion, controls=False):
        s,unit,dual = self.S,self.unit52,self.dual52
        nf = fusion['fusion_rules']
        require(len(nf) == 52 and all(len(m) == 52 and all(len(row) == 52 for row in m) for m in nf),
                'fusion tensor shape')
        require(all(type(v) is int and v >= 0 for m in nf for row in m for v in row),
                'nonnegative integral fusion coefficients')
        require(fusion['unit'] == unit+1 and fusion['duality'] == [x+1 for x in dual], 'fusion unit/duality')
        scoeff = [fmpq_mat([[s[i][j][k] for j in range(52)] for i in range(52)]) for k in range(8)]
        ratios = [[mul(s[a][x],power(s[unit][x],-1)) for x in range(52)] for a in range(52)]
        def diagonalization(a, values):
            nm = fmpq_mat(values)
            lhs = [nm*b for b in scoeff]
            for b,x in product(range(52),repeat=2):
                expected = mul(s[b][x],ratios[a][x])
                require(all(lhs[k][b,x] == expected[k] for k in range(8)), 'exact Verlinde diagonalization')
        for a in range(52):
            diagonalization(a,nf[a])
        require(all(nf[a][b][c] == nf[b][a][c] for a,b,c in product(range(52),repeat=3)), 'fusion commutativity')
        require(all(nf[unit][a][b] == int(a == b) and nf[a][b][unit] == int(b == dual[a])
                    for a,b in product(range(52),repeat=2)), 'fusion vacuum/duality')
        # The complete diagonalization by invertible S also proves ring
        # associativity, without enumerating redundant quadruple equations.
        rest = self.restrictions
        for a,b in product(range(52),repeat=2):
            require(sum((nf[a][b][c]*self.dims52[c] for c in range(52)),ZERO) ==
                    mul(self.dims52[a],self.dims52[b]), 'fusion dimension character')
            for k in self.r:
                left = sum(nf[a][b][c]*rest[c][k-1] for c in range(52))
                right = sum(rest[a][i-1]*rest[b][j-1]*self.n(i,j,k) for i,j in product(self.r,repeat=2))
                require(left == right, 'forgetful fusion-ring identity')
        bset,fset = frozenset(self.bidx),frozenset(self.fidx)
        require(fusion['bosonic_indices'] == [j+1 for j in self.bidx] and
                fusion['super_modular_indices'] == [j+1 for j in self.fidx], 'centralizer label sets')
        for sub in (bset,fset):
            require(all(nf[a][b][c] == 0 for a,b in product(sub,repeat=2) for c in set(range(52))-sub),
                    'sector not closed under fusion')
        h = self.lifts[3]
        require(fusion['fermion'] == h+1 and h in fset and self.twists[h] == 12 and nf[h][h][unit] == 1,
                'distinguished fermion')
        permutation = []
        for a in range(52):
            require(sum(nf[h][a]) == 1, 'fermion not invertible')
            permutation.append(nf[h][a].index(1))
        pairs = []
        for a in sorted(fset):
            b = permutation[a]
            require(b in fset and a != b and self.twists[b] == (self.twists[a]+12)%24,
                    'local fermion pair/twist')
            if a < b:
                pairs.append([a+1,b+1])
        require(len(pairs) == 8 and pairs == fusion['fermion_pairs'], 'fermion pairs')
        supports = {(a,b): frozenset(c for c,nc in enumerate(nf[a][b]) if nc)
                    for a,b in product(bset,repeat=2)}
        def close(xs):
            out = set(xs)|{unit}
            while True:
                before = len(out)
                out.update(dual[a] for a in list(out))
                for a,b in product(list(out),repeat=2):
                    out.update(supports[a,b])
                if len(out) == before:
                    return frozenset(out)
        closed = {close({unit})}
        pending = list(closed)
        while pending:
            current = pending.pop()
            for a in bset-current:
                child = close(current|{a})
                if child not in closed:
                    closed.add(child)
                    pending.append(child)
        claimed = [frozenset(x-1 for x in row) for row in fusion['bosonic_fusion_closed_subsets']]
        require(len(claimed) == len(set(claimed)) and closed == set(claimed), 'exhaustive fusion subcategories')
        require(closed == {frozenset({unit}),frozenset({unit,h}),fset,bset}, 'unexpected fusion subcategory')
        def centralizer(subset):
            return frozenset(b for b in bset if all(mul(s[a][b],self.dimc) ==
                             mul(self.dims52[a],self.dims52[b]) for a in subset))
        centers = {sub: centralizer(sub) for sub in closed}
        require(centers[bset] == {unit} and centers[fset] == {unit,h} and centers[frozenset({unit,h})] == fset,
                'Mueger centralizers')
        require(len(fusion['centralizers_in_bosonic_factor']) == len(claimed), 'centralizer table domain')
        for sub,saved in zip(claimed,fusion['centralizers_in_bosonic_factor']):
            require(centers[sub] == {j-1 for j in saved}, 'centralizer table')
        require(all(sub & centers[sub] != {unit} for sub in closed if sub not in ({unit},bset)),
                'prime modular factor criterion')
        require(not any(len(sub) == 8 for sub in closed), 'non-split criterion')
        require(max(nf[a][b][c] for a,b,c in product(bset,repeat=3)) == 9 and
                max(nf[a][b][c] for a,b,c in product(fset,repeat=3)) == 8, 'sector maximum multiplicities')
        # A transparent fermion gives a degenerate 16-object S matrix.
        # Keep the minimal extension, rather than mislabelling this as a UMTC.
        require(all(s[h][j] == s[unit][j] for j in fset), 'transparent fermion S row')
        negative = []
        if controls:
            bad = [row.copy() for row in nf[0]]
            bad[0][0] += 1
            negative.append(expect_rejection('corrupted fusion coefficient', lambda: diagonalization(0,bad)))
            negative.append(expect_rejection('bosonic factor mislabelled as fermion centralizer',
                lambda: require(centralizer({unit,h}) == bset, 'B contains nonlocal fermion defects')))
        self.fusion = nf
        return {'fusion_coefficients': 52**3, 'forgetful_coordinates': 52**2*6,
                'bosonic_fusion_subcategory_ranks': sorted(map(len,closed)),
                'centralizer_ranks_by_subcategory_rank': {str(len(sub)): len(centers[sub]) for sub in closed},
                'prime_modular_factor': True, 'non_split_super_modular': True,
                'fermion_pairs': pairs, 'minimal_modular_extension': 'B',
                'negative_controls': negative}

    def prior_comparison(self, prior, correspondence, controls=False):
        mapping = {int(k)-1:v for k,v in correspondence['our_centre_id_to_reference_zero_based'].items()}
        require(set(mapping) == set(self.bidx) and set(mapping.values()) == set(range(26)), 'prior-data bijection')
        def variable_decode(cs):
            return fmpq_poly([fmpq(str(c).replace('//','/')) for c in reversed(cs)])
        ps = [[variable_decode(cs) for cs in row] for row in prior['normalized_S_descending']]
        require(mapping[self.unit52] == prior['unit'], 'prior-data unit')
        for a in self.bidx:
            require(self.twists[a] == prior['twists_mod24'][mapping[a]], 'prior-data twist')
            for b in self.bidx:
                require(mul(RADICAL_BASIS[1],self.S[a][b]) == ps[mapping[a]][mapping[b]], 'prior-data S')
                for c in self.bidx:
                    require(self.fusion[a][b][c] == prior['fusion'][mapping[a]][mapping[b]][mapping[c]],
                            'prior-data fusion coefficient')
        return {'S_coordinates': 26**2, 'twists': 26, 'fusion_coefficients': 26**3,
                'scope': 'Equality of modular data and fusion rings; no prior categorical realization or braided-equivalence claim.'}
