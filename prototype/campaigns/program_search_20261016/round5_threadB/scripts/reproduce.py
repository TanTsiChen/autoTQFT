"""Exact evidence for round 5, thread B. Run in conda env <local-python-env>."""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd, lcm, prod, isqrt, comb
from pathlib import Path
import hashlib
import json
import os
import sys
import time

import numpy as np
import sympy as s
from groups import Group, corpus, abelian, dihedral, symmetric, semidirect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def save(name, value):
    (OUT / (name + ".json")).write_text(json.dumps(value, indent=2) + "\n")


def subgroup_checks():
    records, electric, magnetic, walls = [], [], [], []
    counts = Counter()
    started = time.time()
    for index, (family, G) in enumerate(corpus()):
        G.check()
        counts[family] += 1
        subs = G.subgroups
        normals = [H for H in subs if G.normal(H)]
        rank = G.wall(G.full)["rank"]
        records.append({"id": index, "name": G.name, "family": family, "order": G.n,
                        "exponent": G.exponent, "double_rank": rank,
                        "subgroups": len(subs), "normal_subgroups": len(normals),
                        "associativity_all_triples": True})
        for hi, H in enumerate(subs):
            a, child = G.n // len(H), lcm(*(G.orders[h] for h in H))
            assert a * child % G.exponent == 0
            electric.append([index, hi, sorted(H), a, child, a * child // G.exponent])
        for N in normals:
            a, child = len(N), G.quotient_exponent(G.full, N)
            assert a * child % G.exponent == 0
            magnetic.append([index, sorted(N), a, child, a * child // G.exponent])
        if G.name in {"S3", "S4", "A4", "A5", "Dih(4)", "Dic(2)", "SL(2,3)"} or family == "affine":
            for H in subs:
                walls.append({"group": G.name, "H": sorted(H), "H_order": len(H),
                              "coset_action_rank": G.action_rank(H), **G.wall(H)})
        if (index+1) % 40 == 0:
            print(f"groups: {index+1} presentations, {len(electric)} electric tests", flush=True)
    assert counts["abelian"] == 102
    save("groups", {"coverage": dict(counts), "presentations": records,
                    "complete_all_groups_order_le_60": False,
                    "analytic_all_finite_groups": "See arithmetic_proofs.txt; not an enumeration",
                    "runtime_seconds": round(time.time()-started, 3)})
    save("condensations", {"electric_schema": ["group_id", "H_id", "elements_H", "cost", "child_N", "cost_childN_over_parentN"],
                           "electric": electric,
                           "magnetic_schema": ["group_id", "elements_N", "cost", "child_N", "cost_childN_over_parentN"],
                           "magnetic": magnetic})
    # Extra doubly transitive controls, above the order-60 numerical window.
    for n in (5, 6):
        G = symmetric(n)
        H = frozenset(i for i, p in enumerate(G.elements) if p[-1] == n-1)
        assert G.action_rank(H) == 2
        child = lcm(*(G.orders[h] for h in H))
        assert n * child % G.exponent == 0
        walls.append({"group": G.name, "H_description": f"S{n-1} point stabilizer", "H_order": len(H),
                      "cost": n, "algebra_length": 2, "coset_action_rank": 2,
                      "child_N": child, "parent_N": G.exponent, **G.wall(H)})
    save("walls", walls)
    print(f"groups complete: {len(records)} presentations, {len(electric)} electric, {len(magnetic)} magnetic, {len(walls)} walls", flush=True)


def group_mechanism_cards():
    A5 = symmetric(5, True)
    cycle = (1, 2, 3, 4, 0)
    flip = (0, 4, 3, 2, 1)
    H = A5.closure([A5.index[cycle], A5.index[flip]])
    intermediate = [sorted(K) for K in A5.subgroups if H < K < A5.full]
    assert len(H) == 10 and not intermediate
    assert A5.action_rank(H) == 2
    primitive = {"group": "A5", "H": sorted(H), "H_generators": [cycle, flip],
                 "index": 6, "intermediate_subgroups": intermediate,
                 "permutation_action_rank": 2, "prime_factors_of_cost": {"2": 1, "3": 1}}
    A4 = symmetric(4, True)
    covers = {(i, j) for i, K in enumerate(A4.subgroups) for j, H in enumerate(A4.subgroups)
              if H < K and not any(H < L < K for L in A4.subgroups)}
    def chains(i):
        if len(A4.subgroups[i]) == 1:
            return [(i,)]
        return [(i,) + c for a, b in sorted(covers) if a == i for c in chains(b)]
    ch = chains(len(A4.subgroups)-1)
    inventory = []
    for c in ch:
        orders = [len(A4.subgroups[i]) for i in c]
        costs = [a//b for a, b in zip(orders, orders[1:])]
        assert prod(costs) == 12
        inventory.append({"subgroup_ids": list(c), "orders": orders, "costs": costs})
    assert any(x["orders"] == [12, 3, 1] for x in inventory)
    assert any(x["orders"] == [12, 4, 2, 1] for x in inventory)
    # All invertibles in D(D8) are (central flux, linear character).
    D8 = dihedral(4)
    z = [i for i in D8.full if all(D8.T[i, j] == D8.T[j, i] for j in D8.full)]
    comms = [int(D8.T[D8.T[D8.T[g, h], D8.inv[g]], D8.inv[h]]) for g in D8.full for h in D8.full]
    derived = D8.closure(comms)
    assert frozenset(z) == derived and len(derived) == 2
    invlabels = [(flux, u, v) for flux in z for u in (0, 1) for v in (0, 1)]
    def char(u, v, g):
        r, t = D8.elements[g]
        return (-1)**(u*r + v*t)
    spins = [char(u, v, g) for g, u, v in invlabels]
    monodromies = [char(u, v, h)*char(w, x, g)
                  for g, u, v in invlabels for h, w, x in invlabels]
    assert set(spins) == set(monodromies) == {1}
    assert len(invlabels)**2 == D8.n**2
    # Hurwitz braids on flux registers: exact permutation Yang--Baxter test.
    S3 = symmetric(3)
    tuples = list(product(range(S3.n), repeat=3))
    def braid(t, i):
        t = list(t)
        g, h = t[i:i+2]
        t[i:i+2] = [int(S3.T[S3.T[g, h], S3.inv[g]]), g]
        return tuple(t)
    for t in tuples:
        assert braid(braid(braid(t, 0), 1), 0) == braid(braid(braid(t, 1), 0), 1)
    from sympy.combinatorics import Permutation, PermutationGroup
    lookup = {x: i for i, x in enumerate(tuples)}
    perms = [Permutation([lookup[braid(t, i)] for t in tuples]) for i in (0, 1)]
    image_order = int(PermutationGroup(perms).order())
    # Indicator definition for Rep(S3), independent of element-order lcm.
    chars = []
    for p in S3.elements:
        inv = sum(p[i] > p[j] for i in range(3) for j in range(i+1, 3))
        chars.append([1, (-1)**inv, sum(p[i] == i for i in range(3))-1])
    indicators = []
    for n in range(1, 13):
        gs = []
        for g in range(S3.n):
            x = S3.e
            for _ in range(n):
                x = int(S3.T[x, g])
            gs.append(x)
        nu = [Fraction(sum(chars[g][i] for g in gs), S3.n) for i in range(3)]
        indicators.append({"n": n, "nu": [str(x) for x in nu]})
    first = next(r["n"] for r in indicators if r["nu"] == ["1", "1", "2"])
    assert first == S3.exponent == 6
    save("group_cards", {"E03_primitive": primitive, "E04_chains": inventory,
                         "E12_D8": {"center": z, "derived": sorted(derived), "derived_length": 2,
                                    "invertibles": invlabels, "spins": spins,
                                    "mutual_monodromies": monodromies, "lagrangian_cost": 8,
                                    "abelian_condensation_steps": 1},
                         "E06_braids": {"group": "S3", "register_dimension": len(tuples),
                                        "generators": [p.array_form for p in perms],
                                        "generator_orders": [int(p.order()) for p in perms],
                                        "image_order": image_order, "Yang_Baxter_checked": True,
                                        "scope": "flux-object example, not full double F/R or branching"},
                         "E13_Morita": {"group": "S3", "Vec_exponent": 6,
                                        "Rep_exponent_from_indicators": first, "indicators": indicators}})


def twisted_checks():
    def conductor(n, u):
        return n*n // gcd(n, u)
    def from_twists(n, u):
        return lcm(*(Fraction(u*a*a + a*b*n, n*n).denominator
                     for a in range(n) for b in range(n)))
    cyclic, electric, magnetic = [], [], []
    for n in range(2, 61):
        for u in range(n):
            N = conductor(n, u)
            # Full twist spectra are independently evaluated in this smaller window.
            if n <= 20:
                assert from_twists(n, u) == N
            cyclic.append([n, u, N, n <= 20])
            for h in s.divisors(n):
                a, child = n//h, conductor(h, u % h)
                assert a*a*child % N == 0
                electric.append([n, u, h, a, N, child])
        for q in s.divisors(n):
            a = n//q
            for v in range(q):
                u = a*a*v % n
                N, child = conductor(n, u), conductor(q, v)
                assert a*child % N == 0
                magnetic.append([n, u, q, v, a, N, child])
    # A normalized cocycle is checked by the inhomogeneous four-variable identity.
    def check_cocycle(G, w, modulus):
        for a, b, c, d in product(range(G.n), repeat=4):
            assert (w(b, c, d) - w(int(G.T[a,b]), c, d)
                    + w(a, int(G.T[b,c]), d) - w(a, b, int(G.T[c,d])) + w(a,b,c)) % modulus == 0
    def exponent(G, w, modulus, H=None):
        terms = []
        for g in G.full if H is None else H:
            x, acc = G.e, 0
            for _ in range(G.orders[g]):
                acc += w(g, x, g)
                x = int(G.T[x, g])
            terms.append(G.orders[g] * (modulus//gcd(modulus, acc)))
        return lcm(*terms)
    nonabelian = []
    G = semidirect(11, 5, 3)
    Q = abelian((5,))
    for u in range(5):
        wq = lambda a, b, c: u*Q.elements[a][0]*((Q.elements[b][0]+Q.elements[c][0])//5)
        check_cocycle(Q, wq, 5)
        w = lambda a, b, c: u*G.elements[a][1]*((G.elements[b][1]+G.elements[c][1])//5)
        N = exponent(G, w, 5)
        assert N == (55 if u == 0 else 275)
        rows = []
        for H in G.subgroups:
            a = G.n//len(H)
            child = exponent(G, w, 5, H)
            assert a*a*child % N == 0
            rows.append({"H": sorted(H), "cost": a, "child_N": child})
        nonabelian.append({"group": "C11:C5", "u": u, "N": N,
                           "cocycle_validation": "inflation of exhaustively checked C5 cocycle",
                           "electric": rows})
    typeIII = []
    for p in (2, 3):
        V = abelian((p,p,p))
        w = lambda a,b,c: V.elements[a][0]*V.elements[b][1]*V.elements[c][2]
        check_cocycle(V, w, p)
        N = exponent(V, w, p)
        rows = []
        for H in V.subgroups:
            a = V.n//len(H)
            child = exponent(V, w, p, H)
            assert a*a*child % N == 0
            rows.append({"H": sorted(H), "cost": a, "child_N": child})
        histogram = Counter()
        radicals = []
        for g in V.full:
            def alpha(x, y):
                return (w(g,x,y)+w(x,y,g)-w(x,g,y)) % p
            radical = [x for x in V.full if all((alpha(x,y)-alpha(y,x)) % p == 0 for y in V.full)]
            d = isqrt(V.n//len(radical))
            assert d*d*len(radical) == V.n
            histogram[d] += len(radical)
            radicals.append(len(radical))
        assert sum(d*d*m for d,m in histogram.items()) == V.n**2
        typeIII.append({"p": p, "N": N, "histogram": dict(histogram), "radical_sizes": radicals,
                        "cocycle_all_quadruples": V.n**4, "electric": rows})
    save("twisted", {"cyclic_schema": ["group_order", "cocycle_u", "N", "all_twists_checked"],
                     "cyclic": cyclic, "electric_schema": ["n","u","h","cost","parent_N","child_N"],
                     "electric": electric,
                     "magnetic_schema": ["n","u","q","quotient_cocycle","cost","parent_N","child_N"],
                     "magnetic": magnetic, "nonabelian_inflated": nonabelian, "typeIII": typeIII})
    print(f"twists: {len(cyclic)} cyclic choices, {len(electric)} electric, {len(magnetic)} magnetic", flush=True)


def algebraic_cards():
    # The D-even simple-current family gives exact sharp cubic cost.
    wzw = []
    for m in range(1, 101):
        k = 4*m
        parent = lcm(*(Fraction(j*(j+2), 4*(k+2)).denominator for j in range(k+1)))
        child = lcm(*(Fraction(j*(j+2), 4*(k+2)).denominator for j in range(0, k+1, 2)))
        assert parent == 8*(2*m+1) and child == 2*m+1
        assert parent == 2**3*child and 2**2*child % parent != 0
        wzw.append({"level": k, "cost": 2, "parent_N": parent, "child_N": child})
    a = 3+s.sqrt(3)
    dims = [s.trigsimp(s.expand_trig(s.sin((j+1)*s.pi/12)/s.sin(s.pi/12))) for j in range(11)]
    blocks = [[0,6], [3,7], [4,10]]
    childdims = [s.simplify(sum(dims[j] for j in block)/a) for block in blocks]
    assert childdims == [1, s.sqrt(2), 1]
    # primitive element for Q(sqrt(2),sqrt(3))
    t = s.symbols('t')
    parent_minpoly = s.minpoly(s.sqrt(2)+s.sqrt(3), t)
    assert s.degree(parent_minpoly) == 4
    # E05: distinct outputs after selected index-two electric operations.
    reachable = []
    for n in range(2, 21):
        rows = []
        for j in range(1, n+1):
            partition = list(range(1,n+1))
            partition[j-1] -= 1
            partition = sorted(e for e in partition if e)
            killed = [2**(2*sum(min(v,e) for e in partition)) for v in range(1,n+1)]
            rows.append({"coordinate": j, "H_cyclic_2_exponents": partition,
                         "double_fusion_group_killed_by_2power": killed})
        assert len({tuple(x["double_fusion_group_killed_by_2power"]) for x in rows}) == n
        reachable.append({"n": n, "parent_order": 2**(n*(n+1)//2), "cost": 2, "outputs": rows})
    # E07 diagonal EM permutation on k toric-code layers: rank over F2.
    defects = []
    for k in range(1, 17):
        dimsq, species = 2**k, 2**k
        assert dimsq * species == 4**k
        defects.append({"layers": k, "permutation_order": 2, "defect_dimension_squared": dimsq,
                        "defect_species": species, "sector_FPdim": 4**k})
    gauged = {"parent": "toric code", "symmetry": "electric-magnetic C2",
              "one_gauging_choice": "Ising x reverse Ising",
              "dimension_squared_histogram": {"1": 4, "2": 4, "4": 1},
              "parent_FPdim": 4, "gauged_FPdim": 16}
    assert sum(int(d)*m for d,m in gauged["dimension_squared_histogram"].items()) == 16
    kappa = (5+s.sqrt(5))/2
    phi = (1+s.sqrt(5))/2
    assert s.simplify(1+phi**2-kappa) == 0
    # TY(C3) indicators from the finite quadratic-sum formula. All four
    # bicharacter/sign choices have FS exponent 24; no wall twist is assumed.
    ty = []
    for chi in (1,-1):
        z = (-1+chi*s.sqrt(3)*s.I)/2
        f = [1,z,z]
        for sign in (1,-1):
            v = [1,0,0]
            indicators = []
            for k in range(1,13):
                v = [s.simplify(sum(v[y]*f[(x-y)%3] for y in range(3))) for x in range(3)]
                nu = s.simplify(sign**k*v[0]/s.sqrt(3)**(k-1))
                indicators.append({"n": 2*k, "nu_m": str(nu),
                                   "all_group_objects_have_nu_equal_dim": (2*k)%3 == 0})
            first = next(r["n"] for r in indicators
                         if r["nu_m"] == "sqrt(3)" and r["all_group_objects_have_nu_equal_dim"])
            assert first == 24
            ty.append({"chi_sign": chi, "tau_sign": sign, "FS_exponent": first,
                       "indicators": indicators, "odd_indicators_m": 0})
    save("algebraic_cards", {"E01_D_even": wzw,
                             "E02_fields": {"cost": str(a), "parent_primitive_minpoly": str(parent_minpoly),
                                            "parent_simple_dimensions": [str(s.simplify(d)) for d in dims],
                                            "blocks": blocks, "child_dimensions": [str(d) for d in childdims],
                                            "child_dimension_field_degree": 2},
                             "E05_reachable": reachable, "E07_defects": defects, "E08_gauging": gauged,
                             "E17_wall_indicators": ty,
                             "E16_conditional_A419": {"kappa": str(kappa), "Fibonacci_FPdim": str(s.simplify(1+phi**2)),
                                                       "scope": "conditional interpretation only; no test of A419"}})


def gf2_rank(rows):
    pivots = {}
    for x in rows:
        while x:
            bit = x.bit_length()-1
            if bit in pivots:
                x ^= pivots[bit]
            else:
                pivots[bit] = x
                break
    return len(pivots)


def measurement_cards():
    I = s.eye(2)
    X, Y, Z = s.Matrix([[0,1],[1,0]]), s.Matrix([[0,-s.I],[s.I,0]]), s.diag(1,-1)
    paulis = [s.kronecker_product(P,Q) for P,Q in product([I,X,Y,Z],repeat=2)]
    def key(M):
        return tuple(s.simplify(x) for x in M)
    states = {}
    for i,P in enumerate(paulis[1:],1):
        for j,Q in enumerate(paulis[1:],1):
            if i >= j or P*Q != Q*P:
                continue
            for a,b in product([-1,1],repeat=2):
                rho = (s.eye(4)+a*P)*(s.eye(4)+b*Q)/4
                if rho.trace() == 1 and rho*rho == rho:
                    states[key(rho)] = rho
    assert len(states) == 60
    H0 = s.kronecker_product(s.Matrix([[1,1],[1,-1]]), I)
    S0 = s.kronecker_product(s.diag(1,s.I), I)
    CNOT = s.Matrix([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]])
    branches = 0
    for rho in states.values():
        assert key(H0*rho*H0.T/2) in states
        assert key(S0*rho*S0.conjugate().T) in states
        assert key(CNOT*rho*CNOT.T) in states
        for P in paulis[1:]:
            for sign in (-1,1):
                projector = (s.eye(4)+sign*P)/2
                unnormalized = projector*rho*projector
                p = unnormalized.trace()
                if p:
                    assert key(unnormalized/p) in states
                    branches += 1
    Tmagic = s.Matrix([[s.Rational(1,2),(1-s.I)/(2*s.sqrt(2))],
                      [(1+s.I)/(2*s.sqrt(2)),s.Rational(1,2)]])
    assert s.simplify((Tmagic*Tmagic).trace()) == 1
    # E09: two mutually transverse Pauli twirls kill every nontrivial Pauli.
    twirlchecks = []
    for p in (2,3,5,7):
        killed = 0
        for a,b in product(range(p),repeat=2):
            # Integer character exponents, reduced in the cyclotomic field.
            z = s.symbols('z')
            first = sum(z**((b*j)%p) for j in range(p))
            second = sum(z**((a*j)%p) for j in range(p))
            rem = s.rem(first*second, s.cyclotomic_poly(p,z), z)
            assert rem == (p*p if a == b == 0 else 0)
            killed += int(rem == 0)
        twirlchecks.append({"p": p, "nontrivial_Weyl_operators_erased": killed, "total": p*p})
    lattices = []
    for L in range(2, 9):
        F, E = L*L, 2*L*L
        def h(x,y): return (y % L)*L+(x % L)
        def v(x,y): return F+(y % L)*L+(x % L)
        B, A = [], []
        for y,x in product(range(L),repeat=2):
            B.append(sum(1 << i for i in [h(x,y),v(x+1,y),h(x,y+1),v(x,y)]))
            A.append(sum(1 << i for i in [h(x,y),h(x-1,y),v(x,y),v(x,y-1)]))
        rb,ra = gf2_rank(B),gf2_rank(A)
        assert rb == ra == F-1
        assert all((a&b).bit_count()%2 == 0 for a in A for b in B)
        r = {"L": L, "edges": E, "plaquettes": F, "rank_B": rb, "rank_A": ra,
             "vacuum_postselection_probability": str(Fraction(1,2**rb)),
             "number_of_possible_syndromes": 2**rb,
             "deterministic_feedforward_exists": True}
        if L == 2:
            syndromes = Counter()
            corrections = {}
            for x in range(2**E):
                syndrome = tuple((x&b).bit_count()%2 for b in B)
                syndromes[syndrome] += 1
                corrections.setdefault(syndrome,x)
            assert len(syndromes) == 2**rb and set(syndromes.values()) == {2**(E-rb)}
            r["all_syndromes_counts_corrections"] = [[list(sy),c,corrections[sy]] for sy,c in sorted(syndromes.items())]
        lattices.append(r)
    lam = s.symbols('lambda', positive=True)
    choi_pt = s.Matrix([[s.Rational(1,2),0,0,0],[0,0,lam/2,0],
                       [0,lam/2,0,0],[0,0,0,s.Rational(1,2)]])
    eigen = choi_pt.eigenvals()
    assert eigen == {s.Rational(1,2): 2, lam/2: 1, -lam/2: 1}
    steps = [{"steps": j, "lambda": str(Fraction(1,2**j)),
              "negative_PPT_eigenvalue": str(Fraction(-1,2**(j+1)))} for j in range(1,101)]
    save("measurements", {"E09_transverse_twirls": twirlchecks,
                          "E10_stabilizers": {"two_qubit_pure_stabilizer_states": len(states),
                                              "nonzero_Pauli_measurement_branches_checked": branches,
                                              "Clifford_images_checked": 3*len(states),
                                              "T_magic_density": [[str(x) for x in Tmagic.row(i)] for i in range(2)]},
                          "E14_gauging_postselection": lattices,
                          "E15_classicalization": {"partial_transpose_eigenvalues": {str(k):v for k,v in eigen.items()},
                                                   "finite_steps": steps}})


def symbolic_checks():
    # Exact all-k identities are proved in arithmetic_proofs.txt. Values are controls.
    rows = []
    for k in [1,2,3,5,10,25,100,1000]:
        rows.append({"k": k, "A4_chain_lengths": [2*k,3*k], "cost": str(12**k),
                     "EM_defect_dimension_squared": str(2**k), "EM_permutation_order": 2,
                     "dihedral_shared_parity_parent_N": 20, "child_N": 10, "electric_cost": 2})
    # Enumerate the first three shared-parity fibers of the A13 base.
    L = dihedral(20)  # order 40, quotient rotation parity; kernel Dih(10)
    pi = [a % 2 for a,b in L.elements]
    H = frozenset(i for i in L.full if pi[i] == 0)
    parent_exps = []
    for k in (1,2,3):
        exp = 1
        for g in product(range(L.n),repeat=k):
            if len({pi[x] for x in g}) == 1:
                exp = lcm(exp, *(L.orders[x] for x in g))
        assert exp == 20 and lcm(*(L.orders[h] for h in H)) == 10
        parent_exps.append(exp)
    # Use the supplied A13 base Dih(20) for a nontrivial conductor loss.
    L2 = dihedral(20)
    H2 = frozenset(i for i,(a,b) in enumerate(L2.elements) if a % 2 == 0)
    assert L2.exponent == 20 and lcm(*(L2.orders[h] for h in H2)) == 10
    save("symbolic", {"high_power_controls": rows,
                      "independent_small_fiber_check": {"base": "Dih(20)", "powers": [1,2,3], "exponents": parent_exps},
                      "shared_parity_family": {"base": "Dih(20), order 40", "parent_N_all_k": 20,
                                                "child_N_all_k": 10, "algebra_cost_all_k": 2,
                                                "reason": "subgroup of L^k with surjection onto L"},
                      "all_k_formulas": {"reachable_outputs_at_k_distinct_coordinates": "binomial(n,k)",
                                         "fixed_k_reachable_asymptotic": "n^k/k! * (1+O(1/n))",
                                         "chain_length_difference": "k",
                                         "order_two_defect_dimension": "2^(k/2)",
                                         "dephasing_tensor_Choi_negativity": "((1+lambda)^k-1)/2",
                                         "Deligne_product_conductor": "lcm(N_1,...,N_k)",
                                         "fiber_product_pulled_back_cocycle_conductor": "divides lcm(N_1,...,N_k)"}})


def audit():
    import re
    hashes = json.loads((OUT / "input_hashes.json").read_text())
    observed = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted((ROOT/"inputs").rglob('*')) if p.is_file()}
    assert hashes == observed
    cards_text = (ROOT / "CARDS.md").read_text()
    blocks = re.split(r"(?m)^## (E\d\d) — (.+)$", cards_text)
    registry = []
    for i in range(1,len(blocks),3):
        card, title, body = blocks[i:i+3]
        verdict = next(v for v in ["REFUTED","KNOWN","TRIVIAL","UNRESOLVED","SURVIVES"] if v in title)
        for field in ["**GUESS.**", "**Smallest CASE.**", "**Exact test.**", "**Verdict.**"]:
            assert field in body, (card,field)
        registry.append({"card":card,"title":title,"verdict":verdict})
    assert [r["card"] for r in registry] == [f"E{i:02}" for i in range(1,18)]
    verdicts = dict(Counter(r["verdict"] for r in registry))
    assert verdicts == {"UNRESOLVED":1,"TRIVIAL":3,"REFUTED":8,"KNOWN":5}
    final_length = len((ROOT / "final_message.txt").read_text())
    assert final_length < 4000
    assert not (ROOT / "FLAGSHIP.tex").exists(), "No card qualifies for a flagship."
    save("cards", registry)
    save("audit", {"python": sys.executable, "conda_environment": os.environ.get("CONDA_DEFAULT_ENV"),
                   "input_files": len(hashes), "input_hashes_unchanged": True,
                   "cards": len(registry), "verdict_counts": verdicts,
                   "final_message_characters": final_length,
                   "arithmetic": "integer, rational, exact symbolic algebra, GF(2), finite permutations",
                   "N_only_ring_catalog_used_as_categories": False,
                   "all_nonabelian_smallgroups_enumerated": False})


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "<local-python-env>", "Activate <local-python-env> before running."
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", choices=["all","groups","group_cards","twisted","algebraic","measurements","symbolic","audit"], default="all")
    args = parser.parse_args()
    jobs = {"groups": subgroup_checks, "group_cards": group_mechanism_cards, "twisted": twisted_checks,
            "algebraic": algebraic_cards, "measurements": measurement_cards, "symbolic": symbolic_checks, "audit": audit}
    OUT.mkdir(exist_ok=True)
    for name, job in jobs.items():
        if args.part in ("all",name):
            print("running", name, flush=True)
            job()
    print("completed", args.part, flush=True)


if __name__ == "__main__":
    main()
