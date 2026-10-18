"""Large elementary glue on explicit D4/D8 lattices, including c=40.

Full normalized phase spaces are solved, not guessed.  A unique maximal
elementary completion has an explicit anomaly polynomial.  The upper
bound uses the supplied Liu code theorem and quadratic absorption.
"""
from pathlib import Path
from itertools import combinations
import json
import random
import sympy as sp
from algebra import bits, pack, rank, span, affine_solve, quadratic_index
from lattices import d_graph, droot

ROOT = Path(__file__).resolve().parents[1]


def glue_words(adj):
    h = len(adj)
    rows = [pack(row) for row in adj]
    return [(sum(((x & row).bit_count() & 1) << j for j, row in enumerate(rows)), x)
            for x in range(1 << h)]


def glue_minima(sizes, adj):
    out = []
    for a, b in glue_words(adj):
        norm = 0
        for j, size in enumerate(sizes):
            x, y = (a >> j) & 1, (b >> j) & 1
            norm += 1 if x and y else size // 4 if x or y else 0
        out.append(norm)
    return out


def random_graph(sizes, rng):
    h = len(sizes)
    w = [s//4 % 2 for s in sizes]
    edges = list(combinations(range(h), 2))
    eq = []
    for i in range(h):
        row = sum((w[j] if i == k else w[k] if i == j else 0) << e
                  for e, (k, j) in enumerate(edges))
        eq.append((row, w[i]))
    sol = affine_solve(eq, len(edges))
    assert sol['consistent']
    fallback = None
    for _ in range(1000):
        v = sol['particular']
        for x in sol['kernel']:
            if rng.getrandbits(1):
                v ^= x
        adj = [[0]*h for _ in range(h)]
        for e, (i, j) in enumerate(edges):
            adj[i][j] = adj[j][i] = (v >> e) & 1
        if not all(any(row) for row in adj):
            continue
        fallback = adj
        if min(glue_minima(sizes, adj)[1:]) >= 4:
            return adj
    if fallback is not None:
        return fallback
    raise RuntimeError('No graph without single-block glue found')


def product_phase(L, S, t, T, u):
    phase = [(int(u[i]) + sum(int(T[i,j])*int(t[j]) for j in range(L.n))
              + L.F(S, T[i,:])) % 2 for i in range(L.n)]
    return T*S, phase


def analyze(name, sizes, adj, make_witness=False):
    L = d_graph(name, sizes, adj)
    h, n = len(sizes), sum(sizes)
    offsets = [sum(sizes[:i]) for i in range(h)]
    masks = [((1 << size)-1) << off for size, off in zip(sizes, offsets)]
    signs = [L.sign(mask) for mask in masks]
    norms = glue_minima(sizes, adj)
    assert min(norms[1:]) >= 2
    assert all((a|b).bit_count()>=2 for a,b in glue_words(adj)[1:])
    normalized = L.phase_system(signs[:-1])
    assert normalized['consistent']
    assert normalized['section_quotient_dimension'] == 0
    standard = L.phase_system(signs, standard=True)
    assert standard['consistent']
    phases = standard['generator_phases']
    J = sp.diag(*[droot(s) for s in sizes])
    T = J * L.Binv
    assert all(x.q == 1 for x in T)
    assert abs(T.det()) == 2**h
    assert all(x.q == 1 for x in 2*T.inv())
    F = L.fixed_binary(signs)
    assert len(F) == n-h
    assert rank(pack(row) for row in T.tolist()) == n-h
    # Every block lift is standard on the FULL saturated fixed lattice.
    # Products with disjoint flipped supports are therefore standard too.
    fixed = []
    for S, phase in zip(signs, phases):
        U = L.fixed_rows(S)
        assert all((sum(int(U[i,j])*phase[j] for j in range(n))+L.F(S,U[i,:]))%2 == 0
                   for i in range(U.rows))
        fixed.append([[int(x) for x in row] for row in U.tolist()])
    local = []
    for size in sizes:
        D = droot(size)
        G = D*D.T
        q = quadratic_index(G.tolist())
        assert q['radical_dimension'] == 2 and not q['radical_odd']
        assert q['arf'] == size//4 % 2
        local.append(q)
    a = sizes.count(8)
    p = sizes.count(4)
    assert a+p == h
    upper = 5*a + (5*p)//2
    assert upper == 5*n//8
    root_count = sum(2*s*(s-1) for s in sizes)
    for (aa,bb),norm in zip(glue_words(adj),norms):
        if norm != 2: continue
        mult=1
        for j,size in enumerate(sizes):
            a0,b0=(aa>>j)&1,(bb>>j)&1
            if a0 and b0: mult*=2*size
            elif a0 or b0: mult*=2**(size-1)
        root_count+=mult
    rec = {**L.serialize(), 'sizes': sizes, 'adjacency': adj, 'image_sign_basis': masks,
           'glue': {'d': h, 'log2_order': h, 'elementary': True, 'H_B_dimension': 0},
           'coset_minimum_norm_histogram': {str(x):norms.count(x) for x in sorted(set(norms))},
           'root_count': root_count, 'no_additional_roots': min(norms[1:])>=4, 'normalized_phase_system': normalized,
           'standard_phase_system': standard, 'standard_fixed_bases': fixed,
           'local_quadratic_spaces': local, 'fixed_torus_dimension': len(F),
           'maximal_elementary_group_dimension': n,
           'anomaly_formula': 'sum_i [ (n_i/4)*epsilon_i + (1+epsilon_i)*q_i(v_i) ] mod 2; h radical variables absent',
           'all_phase_rank_upper': upper,
           'bound_accounting': {'D8_sign_hyperplanes': a, 'D8_free_radicals': a,
                                'hyperbolic_absorption': 3*a, 'D4_Liu_bound': (5*p)//2}}
    if make_witness:
        assert all(s == 4 for s in sizes) and h % 2 == 0
        toral = []
        for j, off in enumerate(offsets):
            for first in [1, -1]:
                v = sp.zeros(1, n)
                for k in range(4):
                    v[off+k] = first if k == 0 else 1
                x = pack(v*L.Binv)
                if rank(toral+[x]) > len(toral):
                    toral.append(x)
        assert len(toral) == h
        for i in range(0,h,2):
            for j,k in [(0,1),(1,2)]:
                v = sp.zeros(1,n)
                for off in offsets[i:i+2]:
                    v[off+j], v[off+k] = 1, -1
                toral.append(pack(v*L.Binv))
        assert len(toral) == rank(toral) == n//2
        sig, phasegen, fixedgen = [], [], []
        for i in range(0,h,2):
            S,t = product_phase(L, signs[i], phases[i], signs[i+1], phases[i+1])
            sig.append(masks[i]^masks[i+1])
            phasegen.append(t)
            U = L.fixed_rows(S)
            fixedgen.append([[int(x) for x in row] for row in U.tolist()])
            assert all((sum(int(U[k,j])*t[j] for j in range(n))+L.F(S,U[k,:]))%2 == 0
                       for k in range(U.rows))
        V = sp.Matrix([bits(x,n) for x in toral])
        projected = []
        for mask in span(sig):
            S = L.sign(mask)
            P = V*(sp.eye(n)+S)/2
            assert all(x.q == 1 for x in P)
            G = P*L.G*P.T
            assert all(int(x)%2 == 0 for x in G)
            assert all(int(G[i,i])%4 == 0 for i in range(G.rows))
            projected.append({'mask':mask,'minus_rank':mask.bit_count(),
                              'projected_gram':[[int(x) for x in row] for row in G.tolist()]})
        witness = {**L.serialize(), 'toral_basis':toral, 'image_sign_basis':sig,
                   'generator_phases':phasegen, 'standard_fixed_bases':fixedgen,
                   'toral_rank':n//2,'image_rank':h//2,'rank':5*n//8,
                   'projection_certificates':projected,
                   'method1':'Exact full lift equations, saturated standard fixed lattices, projected Gram identities'}
        (ROOT/'results'/f'{name}_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
    return rec


def main():
    rng = random.Random(9051310)
    cube = [[int((i^j).bit_count()==1) for j in range(8)] for i in range(8)]
    petersen = [[0]*10 for _ in range(10)]
    for i in range(5):
        for a,b in [(i,(i+1)%5),(i,i+5),(i+5,5+(i+2)%5)]:
            petersen[a][b]=petersen[b][a]=1
    records = []
    for n in [32,40]:
        for h in range(6,n//4+1):
            a = n//4-h
            p = h-a
            sizes = [4]*p+[8]*a
            graph_rng = random.Random(9051310+h) if n==40 else rng
            adj = cube if n==32 and h==8 else petersen if n==40 and h==10 else random_graph(sizes,graph_rng)
            name=f'D4D8_c{n}_d{h}'
            rec=analyze(name,sizes,adj,make_witness=(a==0))
            records.append(rec)
            print(name,'phase quotient',rec['normalized_phase_system']['section_quotient_dimension'],
                  'rank upper',rec['all_phase_rank_upper'],flush=True)
    (ROOT/'results/graph_glue.json').write_text(json.dumps(records,indent=2)+'\n')


if __name__=='__main__':
    main()
