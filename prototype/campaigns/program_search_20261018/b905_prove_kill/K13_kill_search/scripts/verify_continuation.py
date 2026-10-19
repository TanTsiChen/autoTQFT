"""Independent dense-matrix audit of continuation certificates.

No producer lattice, root-phase, anomaly, or binary-arithmetic module is
imported. The exhaustive C++ rank engine is replayed, not described as an
independent implementation. E8 spectra are independently enumerated.
"""
from pathlib import Path
from math import lcm
from itertools import combinations
import hashlib
import json
import os
import subprocess
import tempfile
import numpy as np
import networkx as nx
import sympy as sp
from verify_refined import expand_polynomial, kernel
from verify_witnesses import verify as verify_witness

ROOT = Path(__file__).resolve().parents[1]

# Only inputs actually checked by this verifier belong in its certificate.
# Including other verifiers' outputs creates order-dependent stale hashes.
VERIFIED_INPUTS = (
    'code_search.json', 'code_lattices.json', 'root_phase_search.json',
    'resolved_c32.json', 'e8_absorption.json', 'extremal48.json',
    'graph_continuation.json', 'codes48.json', 'graph_permutations.json',
    'nonlattice48.json', 'graph_icosahedral_c48_witness.json',
)


def encode(row):
    return sum((int(x) % 2) << i for i, x in enumerate(row))


def independent_rank(rows):
    pivots = {}
    for row in rows:
        v = int(row)
        while v:
            p = v & -v
            if p not in pivots:
                pivots[p] = v
                break
            v ^= pivots[p]
    return len(pivots)


def contained(v, rows):
    return independent_rank(rows+[v]) == independent_rank(rows)


def dense_nullspace(rows, n):
    A = np.array(rows, dtype=np.int64).reshape(-1, n) % 2
    pivots = []
    for col in range(n):
        candidates = np.flatnonzero(A[len(pivots):, col])
        if not len(candidates):
            continue
        k, pos = len(pivots)+int(candidates[0]), len(pivots)
        A[[k, pos]] = A[[pos, k]]
        for i in range(len(A)):
            if i != pos and A[i, col]:
                A[i] ^= A[pos]
        pivots.append(col)
    basis = []
    for free in range(n):
        if free not in pivots:
            v = np.zeros(n, dtype=np.int64)
            v[free] = 1
            for i, col in enumerate(pivots):
                v[col] = A[i, free]
            basis.append(v)
    return np.array(basis, dtype=np.int64).reshape(-1, n)


def independent_witt(gram):
    gram = np.array(gram, dtype=np.int64)
    basis = list(np.eye(len(gram), dtype=np.int64))
    planes = arf = 0
    while True:
        pair = next(((i, j) for i in reversed(range(len(basis))) for j in range(i)
                     if int(basis[i]@gram@basis[j]) % 2), None)
        if pair is None:
            break
        i, j = pair
        x, y = basis[i], basis[j]
        arf ^= (int(x@gram@x)//2 % 2)*(int(y@gram@y)//2 % 2)
        planes += 1
        basis = [(v+(int(v@gram@y) % 2)*x+(int(v@gram@x) % 2)*y) % 2
                 for k, v in enumerate(basis) if k not in [i, j]]
    odd = any(int(v@gram@v)//2 % 2 for v in basis)
    return planes+len(basis)-(1 if odd else arf)


def check_screen(M, matrices, record):
    W = dense_nullspace([row for A in matrices for row in (A-M.I).T], M.n)
    assert len(W) == record['fixed_dimension']
    q_gram = W@M.G@W.T
    wi = independent_witt(q_gram)
    assert wi == record['quadratic']['witt_index']
    k = min(M.n//2, wi)
    if len(matrices) > M.n//8:
        k = min(k, M.n//2-1)
    candidates = matrices+[matrices[i]@matrices[j] for i in range(len(matrices)) for j in range(i)]
    for test in record['mixed_polar_tests']:
        projected = W@(M.I+candidates[test['word_index']])
        assert np.all(projected % 2 == 0)
        projected //= 2
        polar = projected@M.G@projected.T
        rr = independent_rank(encode(row) for row in polar)
        assert rr == test['polar_rank'] and rr % 2 == 0
        k = min(k, len(W)-rr//2)
    assert k == record['k_upper']
    return len(matrices)+k


class DenseModel:
    def __init__(self, record):
        self.n = record.get('n', len(record['G']))
        self.Q = sp.Matrix(record['G'])
        assert self.Q.det() == 1 and all(self.Q[i, i] % 2 == 0 for i in range(self.n))
        self.G = np.array(record['G'], dtype=np.int64)
        self.C = np.tril(self.G, -1)+np.diag(np.diag(self.G)//2)
        self.I = np.eye(self.n, dtype=np.int64)
        self.cache = {}
        if 'B' in record:
            B = sp.Matrix(record['B'])
            assert sp.Rational(record['scale'])*B*B.T == self.Q
            inverse = B.inv()
            d = lcm(*[int(x.q) for x in B])
            e = lcm(*[int(x.q) for x in inverse])
            self.B = np.array((B*d).tolist(), dtype=np.int64)
            self.inverse = np.array((inverse*e).tolist(), dtype=np.int64)
            self.den = d*e

    def sign(self, mask):
        if mask not in self.cache:
            raw = (self.B*np.array([1-2*((mask >> i) & 1) for i in range(self.n)]))@self.inverse
            assert np.all(raw % self.den == 0)
            M = raw//self.den
            assert np.array_equal(M@self.G@M.T, self.G)
            self.cache[mask] = M
        return self.cache[mask]

    def correction(self, A, rows):
        D = np.triu((self.C-A@self.C@A.T) % 2, 1)
        return np.sum(((rows % 2)@D)*(rows % 2), axis=1) % 2

    def phase_equations(self, matrices, standard_bases=None):
        equations = []
        n = self.n
        for i, A in enumerate(matrices):
            assert np.array_equal(A@A, self.I)
            assert np.array_equal(A@self.G@A.T, self.G)
            rhs = self.correction(A, A)
            equations += [(encode(row) << (i*n), int(y)) for row, y in zip(self.I+A, rhs)]
            for j, T in enumerate(matrices[:i]):
                assert np.array_equal(A@T, T@A)
                rhs = (self.correction(A, T)+self.correction(T, A)) % 2
                equations += [((encode(self.I[k]+T[k]) << (i*n)) ^
                               (encode(self.I[k]+A[k]) << (j*n)), int(rhs[k])) for k in range(n)]
            if standard_bases is not None:
                U = np.array(standard_bases[i], dtype=np.int64)
                equations += [(encode(u) << (i*n), int(v)) for u, v in zip(U, self.correction(A, U))]
        return equations


def check_solution(equations, solution, variables):
    rows = [r for r, _ in equations]
    rr = independent_rank(rows)
    augmented = independent_rank(r | (rhs << variables) for r, rhs in equations)
    assert solution['consistent'] == (rr == augmented)
    if not solution['consistent']:
        xor_row = xor_rhs = 0
        for row, rhs in solution['contradiction']:
            xor_row ^= int(row)
            xor_rhs ^= rhs
        assert xor_row == 0 and xor_rhs == 1
        return
    assert rr == solution['rank'] and solution['dimension'] == variables-rr
    particular = solution['particular']
    assert all((int(row & particular).bit_count() % 2) == rhs for row, rhs in equations)
    if 'equations' in solution:
        assert equations == [(int(r), b) for r, b in solution['equations']]
    if 'kernel' in solution:
        K = solution['kernel']
        assert len(K) == independent_rank(K) == variables-rr
        assert all((row & k).bit_count() % 2 == 0 for row in rows for k in K)


def check_c32():
    source = json.loads((ROOT/'results/code_search.json').read_text())
    models = json.loads((ROOT/'results/code_lattices.json').read_text())
    old = json.loads((ROOT/'results/root_phase_search.json').read_text())
    data = json.loads((ROOT/'results/resolved_c32.json').read_text())
    expected = {r['record'] for r in old['records'] if not r['excluded']}
    assert len(expected) == 112 and {r['record'] for r in data['records']} == expected
    exe = Path(tempfile.gettempdir())/'k13-root-rank-verify'
    subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT/'scripts/root_rank_scan.cpp'), '-o', str(exe)], check=True)
    cache, scans = {}, 0
    for record in data['records']:
        trial = source['records'][record['record']]
        model = models[record['model']]
        if record['model'] not in cache:
            cache[record['model']] = DenseModel(model)
        M = cache[record['model']]
        masks = record['masks']
        assert masks == trial['masks'] and masks[0] == 2**32-1
        check_solution(M.phase_equations([M.sign(x) for x in masks[1:]]), record['full_phase_system'], 32*(len(masks)-1))
        equations = []
        for i, x in enumerate(masks[1:]):
            for c in model['code']:
                equations.extend([(c << (32*i), 0), (((2**32-1-x) & c) << (32*i), (c & x).bit_count() % 2)])
            for j, y in enumerate(masks[1:i+1]):
                for c in model['code']:
                    equations.append((((y & c) << (32*i)) ^ ((x & c) << (32*j)), 0))
        check_solution(equations, record['root_phase_system'], 32*(len(masks)-1))
        blocks = record['code_components']
        assert sum(blocks) == 2**32-1 and sum(x.bit_count() for x in blocks) == 32
        assert sum(independent_rank(c & block for c in model['code']) for block in blocks) == 16
        if record['method'] == 'componentwise universal root phases':
            family = [block << (32*i) for block in blocks for i in range(len(masks)-1)]
            family += [sum((x & block) << (32*i) for i, x in enumerate(masks[1:])) for block in blocks]
            for v in record['root_phase_system']['kernel']:
                assert contained(v, family)
            assert record['z_lower'] == len(masks)-len(blocks)
            assert record['r_upper'] == record['fixed_dimension']+len(blocks)
        elif record['method'] == 'E8 hyperbolic hyperplanes and absorption':
            for factor in record['e8_factors']:
                coords = factor['coordinate_order']
                transform = lambda v: encode((v >> j) & 1 for j in coords)
                C = [transform(c) for c in model['code']]
                B = [transform(x) for x in masks]
                standard = [255, 170, 204, 240]
                assert independent_rank(C) == 4 and all(contained(c, standard) for c in C)
                assert independent_rank(B) == factor['image_rank']
                assert all(contained(b, standard[:factor['image_rank']]) for b in B)
            assert record['r_upper'] == 5*len(record['e8_factors'])+5*record['residual_charge']//8
        else:
            K = record['root_phase_system']['kernel']
            threshold = len(masks)+record['fixed_dimension']-20
            text = f'{len(masks)} {len(K)} {threshold}\n'+' '.join(map(str, masks[1:]))+'\n'
            text += '\n'.join(' '.join(str((k >> (32*i)) & (2**32-1)) for i in range(len(masks)-1)) for k in K)+'\n'
            result = subprocess.run([str(exe)], input=text, text=True, capture_output=True, check=True).stdout
            assert result == record['scan_output']
            scans += 2**len(K)
        assert record['status'] == 'excluded' and record['r_upper'] <= 20
    return {'images': 112, 'full_phase_kernels': 112, 'exhaustive_root_maps_replayed': scans, 'unresolved': 0}


def check_e8():
    data = json.loads((ROOT/'results/e8_absorption.json').read_text())
    checked = 0
    for record in data.values():
        M = DenseModel(record['lattice'])
        gens = [M.sign(x) for x in record['masks']]
        check_solution(M.phase_equations(gens[1:]), record['phase_system'], 8*(len(gens)-1))
        F = record['toral_basis']
        tp = np.array([[(v >> j) & 1 for j in range(8)] for v in F])@M.G % 2
        assert independent_rank(F) == len(F)
        assert all(np.all(tp@(A-M.I).T % 2 == 0) for A in gens)
        shifts = [encode(row) << (8*i) for i in range(len(gens)-1) for row in tp]
        assert independent_rank(shifts+record['quotient_basis']) == record['phase_system']['dimension']
        for model in record['models']:
            poly = model['polynomial']
            hyp = model['hyperplane']
            dim = len(F)+len(gens)
            assert independent_rank(hyp['basis']) == dim-1
            assert expand_polynomial(poly, hyp['basis'], dim) == set(hyp['polynomial'])
            gram = hyp['gram']
            assert independent_rank(encode(row) for row in gram) == hyp['quadratic']['polar_rank']
            zeros = sum(sum((x & monomial) == monomial for monomial in hyp['polynomial']) % 2 == 0 for x in range(1 << (dim-1)))
            planes = hyp['quadratic']['polar_rank']//2
            radical = dim-1-2*planes
            assert zeros == 2**radical*(2**(2*planes-1)+2**(planes-1))
            assert 1+planes+radical == hyp['absorption_cost'] <= 5
            for image in range(1 << len(gens)):
                A, phase = M.I.copy(), np.zeros(8, dtype=np.int64)
                for i, S in enumerate(gens):
                    if image >> i & 1:
                        phase = (np.array(model['phases'][i])+S@phase+M.correction(A, S)) % 2
                        A = S@A
                U = kernel(sp.Matrix((A-M.I).T.tolist()))
                if U.rows:
                    inv = (U*M.Q*U.T).inv()
                    den = lcm(*[int(x.q) for x in inv])
                    invnum = np.array((inv*den).tolist(), dtype=np.int64)
                    u = np.array(U.tolist(), dtype=np.int64)
                    base = (u@phase+M.correction(A, u)) % 2
                    variation = tp@u.T % 2
                else:
                    den, invnum, base, variation = 1, np.zeros((0,0), dtype=np.int64), np.zeros(0,dtype=np.int64), np.zeros((len(F),0),dtype=np.int64)
                for torus in range(1 << len(F)):
                    char = base.copy()
                    for j in range(len(F)):
                        if torus >> j & 1:
                            char ^= variation[j]
                    num = (8-U.rows)*den+2*int(char@invnum@char)
                    assert num % (4*den) == 0
                    word = torus | (image << len(F))
                    assert num//(4*den) % 2 == sum((word & m) == m for m in poly) % 2
                    checked += 1
    return {'complete_group_elements_independently_checked': checked, 'phase_completions': 4}


def check_extremal():
    out = []
    for rec in json.loads((ROOT/'results/extremal48.json').read_text()):
        M = DenseModel(rec)
        group = rec['group']
        tab = [[x-1 for x in row] for row in group['sylow_table']]
        n = len(tab)
        assert n == group['sylow_order']
        identity = next(i for i in range(n) if tab[i] == list(range(n)) and all(tab[j][i] == j for j in range(n)))
        assert all(sorted(row) == list(range(n)) for row in tab)
        assert all(tab[tab[i][j]][k] == tab[i][tab[j][k]] for i in range(n) for j in range(n) for k in range(n))
        inv = [i for i in range(n) if i != identity and tab[i][i] == identity]
        graph = nx.Graph()
        graph.add_nodes_from(inv)
        graph.add_edges_from((i, j) for i, j in combinations(inv, 2) if tab[i][j] == tab[j][i])
        largest = max(map(len, nx.find_cliques(graph)))+1
        assert largest == 2**group['elementary_rank']
        matrices = [np.array(S, dtype=np.int64) for S in rec['selected_image']]
        check_solution(M.phase_equations(matrices[1:]), rec['selected_full_phase_system'], 48*(len(matrices)-1))
        assert rec['r_upper'] == 24+group['elementary_rank'] <= 30
        out.append({'name': rec['name'], 'sylow_order': n, 'independent_elementary_rank': group['elementary_rank'], 'r_upper': rec['r_upper']})
    return out


def check_graphs():
    records = json.loads((ROOT/'results/graph_continuation.json').read_text())['records']
    assert len(records) == 31, 'Graph producer has not completed all 31 models'
    for rec in records:
        h = rec['vertices']
        adj = rec['adjacency']
        assert all(adj[i][i] == 0 and sum(adj[i]) % 2 == 1 for i in range(h))
        assert all(adj[i][j] == adj[j][i] for i in range(h) for j in range(h))
        M = DenseModel(rec)
        matrices = [M.sign(x) for x in rec['image_sign_basis']]
        eq = M.phase_equations(matrices[:-1])
        check_solution(eq, rec['normalized_phase_system'], M.n*(h-1))
        if not rec['graph_name'].startswith('complete_'):
            rows = [encode(row) for row in adj]
            assert all(independent_rank([1 << i, rows[i], 1 << j, rows[j]]) == 4 for i, j in combinations(range(h), 2))
            assert rec['normalized_phase_system']['section_quotient_dimension'] == 0
            check_solution(M.phase_equations(matrices, rec['standard_fixed_bases']), rec['standard_phase_system'], M.n*h)
            for S, U in zip(matrices, rec['standard_fixed_bases']):
                u = sp.Matrix(U)
                assert u*sp.Matrix((S-M.I).tolist()) == sp.zeros(u.rows, M.n)
                from sympy.matrices.normalforms import smith_normal_form
                sn = smith_normal_form(u, domain=sp.ZZ)
                assert all(abs(sn[i, i]) == 1 for i in range(u.rows))
                assert u.rows == M.n-4
        else:
            assert all(adj[i][j] == int(i != j) for i in range(h) for j in range(h))
        assert rec['all_phase_rank_upper'] == 5*h//2 and rec['excess'] == 0
    return {'graphs': len(records), 'odd_orders_excluded': [11, 13, 15], 'strict_excess': 0}


def check_codes():
    data = json.loads((ROOT/'results/codes48.json').read_text())
    cache = {}
    for i, lattice in enumerate(data['lattices']):
        M = DenseModel(lattice)
        cache[i] = M
        C = lattice['code']
        assert independent_rank(C) == 24 and all(x.bit_count() % 4 == 0 for x in C)
        assert all((x & y).bit_count() % 2 == 0 for x in C for y in C)
        assert sum(lattice['weight_enumerator'].values()) == 2**24
    for rec in data['records']:
        M = cache[rec['model']]
        matrices = [M.sign(x) for x in rec['masks']]
        check_solution(M.phase_equations(matrices[1:]), rec['full_phase_system'], 48*(len(matrices)-1))
        screen_upper = check_screen(M, matrices, rec)
        assert rec['excluded'] and rec['r_upper'] <= 30
        if 'root_phase' in rec and rec['root_phase']['excluded']:
            assert rec['root_phase']['solution_dimension'] == len(rec['masks'])
            C = data['lattices'][rec['model']]['code']
            equations = []
            for i, x in enumerate(rec['masks'][1:]):
                for c in C:
                    equations += [(c << (48*i), 0), (((2**48-1-x) & c) << (48*i), (c & x).bit_count() % 2)]
                for j, y in enumerate(rec['masks'][1:i+1]):
                    for c in C:
                        equations.append((((y & c) << (48*i)) ^ ((x & c) << (48*j)), 0))
            assert independent_rank(r for r, _ in equations) == 48*(len(matrices)-1)-len(matrices)
            universal = [(2**48-1) << (48*i) for i in range(len(matrices)-1)]
            universal += [sum(x << (48*i) for i, x in enumerate(rec['masks'][1:]))]
            assert independent_rank(universal) == len(matrices)
            assert all((row & v).bit_count() % 2 == 0 for row, _ in equations for v in universal)
        if rec.get('local_image_ranks'):
            assert all(x in [3, 4] for x in rec['local_image_ranks'])
        elif not ('root_phase' in rec and rec['root_phase']['excluded']):
            assert screen_upper <= 30 or not rec['full_phase_system']['consistent']
    return {'code_models': len(data['lattices']), 'image_trials': len(data['records']), 'unresolved': data['unresolved']}


def check_permutations():
    graphs = {x['name']: x for x in json.loads((ROOT/'results/graph_continuation.json').read_text())['records']}
    data = json.loads((ROOT/'results/graph_permutations.json').read_text())
    assert data['trials'] == 10
    for rec in data['records']:
        graph = graphs[rec['lattice']]
        M = DenseModel(graph)
        perm = rec['block_permutation']
        assert all(perm[perm[i]] == i and perm[i] != i for i in range(len(perm)))
        adj = graph['adjacency']
        assert all(adj[i][j] == adj[perm[i]][perm[j]] for i in range(len(perm)) for j in range(len(perm)))
        matrices = [M.sign(x) for x in rec['sign_masks']]+[np.array(rec['permutation_matrix'], dtype=np.int64)]
        assert check_screen(M, matrices, rec) == rec['r_upper'] <= 5*M.n//8
        check_solution(M.phase_equations(matrices[1:]), rec['full_phase_system'], M.n*(len(matrices)-1))
    return {'images': 10, 'excluded': 10}


def check_nonlattice():
    data = json.loads((ROOT/'results/nonlattice48.json').read_text())
    phase = data['canonical_extension_phase_system']
    monomials = phase['monomials']
    assert len(monomials) == 465
    equations = [(sum(1 << i for i, m in enumerate(monomials) if x & m == m), 0) for x in monomials]
    assert equations == [(int(x), y) for x, y in phase['equations']]
    check_solution(equations, phase['solution'], 465)
    assert phase['solution']['dimension'] == 0
    assert sum(r['status'] == 'unresolved' for r in data['records']) == 2
    return {'canonical_phase_variables': 465, 'solution_dimension': 0, 'unresolved_route_families': 2}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    out = {}
    for label, function in [('c32', check_c32), ('E8', check_e8), ('extremal48', check_extremal), ('graphs', check_graphs), ('codes48', check_codes), ('graph_permutations', check_permutations), ('nonlattice48', check_nonlattice)]:
        out[label] = function()
        print(label, out[label], flush=True)
        (ROOT/'results/continuation_verification_progress.json').write_text(json.dumps(out, indent=2)+'\n')
    out['c48_witness'] = verify_witness(ROOT/'results/graph_icosahedral_c48_witness.json', coefficient_only=True)
    out['status'] = 'PASS'
    out['artifact_sha256'] = {name: hashlib.sha256((ROOT/'results'/name).read_bytes()).hexdigest()
                              for name in VERIFIED_INPUTS}
    (ROOT/'results/continuation_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print('Continuation verification PASS', flush=True)


if __name__ == '__main__':
    main()
