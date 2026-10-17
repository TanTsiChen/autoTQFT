"""Exact certificates for the round-8 routine cards; no floating point.

Run with Python in conda environment instrMCPdev. Categorical identifications
are cited inputs, not conclusions of these arithmetic computations.
"""
from __future__ import annotations

import hashlib
import itertools as it
import json
import math
import os
from collections import Counter
from fractions import Fraction
from pathlib import Path

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def input_hashes():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((ROOT / "inputs").rglob("*")) if p.is_file()}


def cyclic_doubles():
    records = []
    for n in range(2, 61):
        for u in range(n):
            # This sign gives q(a,b)=u*a^2/n^2+a*b/n from K^{-1}/2.
            # Changing u to -u would not change the Smith invariant factors.
            K = sp.Matrix([[0, n], [n, -2*u]])
            S = smith_normal_form(K, domain=sp.ZZ)
            factors = sorted(abs(int(S[j, j])) for j in range(2))
            assert factors == [math.gcd(n, 2*u), n*n//math.gcd(n, 2*u)]
            hist = Counter((u*a*a+n*a*b) % (n*n)
                           for a in range(n) for b in range(n))
            records.append({"n": n, "u": u, "fusion_invariant_factors": factors,
                            "twist_exponent_histogram": dict(sorted(hist.items()))})
    orbits = []
    for p in list(sp.primerange(3, 61)):
        todo = set(range(p)); parts = []
        while todo:
            u = min(todo)
            part = {u*a*a % p for a in range(1, p)}
            parts.append(sorted(part)); todo -= part
        assert len(parts) == 3
        histograms = {r["u"]: r["twist_exponent_histogram"] for r in records if r["n"] == p}
        assert len({tuple(sorted(h.items())) for h in histograms.values()}) == 3
        assert all(all(histograms[u] == histograms[part[0]] for u in part) for part in parts)
        orbits.append({"p": p, "H3_size": p, "automorphism_orbits": parts,
                       "unmarked_pointed_extensions": len(parts)})
    save("cyclic_doubles.json", {"records": records, "prime_orbits": orbits,
         "scope": "Cyclic formulas and pointed extension classification, not a general F/R solver."})
    return len(records)


def bit(a, j):
    return (a >> j) & 1


def type_iii():
    V = range(8)
    def w(a, b, c):
        return bit(a, 0)*bit(b, 1)*bit(c, 2)
    def alpha(g, x, y):
        return (w(g, x, y)+w(x, y, g)+w(x, g, y)) % 2
    for a, b, c, d in it.product(V, repeat=4):
        assert (w(b,c,d)+w(a^b,c,d)+w(a,b^c,d)+w(a,b,c^d)+w(a,b,c)) % 2 == 0
    rows = []; hist = Counter()
    for g in V:
        for x, y, z in it.product(V, repeat=3):
            assert (alpha(g,y,z)+alpha(g,x^y,z)+alpha(g,x,y^z)+alpha(g,x,y)) % 2 == 0
        radical = [x for x in V if all(alpha(g,x,y) == alpha(g,y,x) for y in V)]
        dim = math.isqrt(8//len(radical)); assert dim*dim*len(radical) == 8
        hist[dim] += len(radical)
        rows.append({"flux": g, "radical": radical, "irreducible_count": len(radical),
                     "projective_degree": dim})
    assert hist == {1: 8, 2: 14}
    save("type_iii.json", {"omega": "(-1)^(a_1 b_2 c_3)", "group": "C2^3",
         "cocycle_quadruples": 8**4, "slant_cocycle_triples": 8**4,
         "sectors": rows, "double_dimension_histogram": dict(hist),
         "rank": sum(hist.values()), "FPdim": sum(d*d*m for d,m in hist.items()),
         "untwisted_histogram": {1: 64},
         "non_braiding_witness": {"g": 1, "x": 2, "y": 4,
            "alpha_g_x_y": alpha(1,2,4), "alpha_g_y_x": alpha(1,4,2)}})


def monomials(n, degree):
    return [x for x in it.product(range(degree+1), repeat=n) if sum(x) == degree]


def mul_poly(a, b):
    ans = set()
    for x in a:
        for y in b:
            z = tuple(s+t for s,t in zip(x,y))
            if z in ans: ans.remove(z)
            else: ans.add(z)
    return frozenset(ans)


def sq1(a):
    ans = set()
    for m in a:
        for j, k in enumerate(m):
            if k % 2:
                z = list(m); z[j] += 1; z = tuple(z)
                if z in ans: ans.remove(z)
                else: ans.add(z)
    return frozenset(ans)


def bar_boundary(chain):
    ans = Counter()
    for word, coeff in chain.items():
        k = len(word)
        terms = [(word[1:], 1), (word[:-1], (-1)**k)]
        terms += [(word[:j]+(word[j]^word[j+1],)+word[j+2:], (-1)**(j+1))
                  for j in range(k-1)]
        for t, s in terms:
            if 0 not in t: ans[t] += coeff*s
    return {w:c for w,c in ans.items() if c}


def fractionalizations():
    records = []
    for n in range(1, 4):
        mons = monomials(n, 2)
        polys = [frozenset(m for j,m in enumerate(mons) if (i>>j)&1)
                 for i in range(2**len(mons))]
        defects = Counter()
        good = []
        for i, a in enumerate(polys):
            for j, b in enumerate(polys):
                s = sq1(mul_poly(a,b))
                defects[tuple(sorted(s))] += 1
                if not s: good.append([i,j])
        records.append({"n": n, "H2_one_anyon_size": len(polys),
             "fractionalizations": len(polys)**2, "unobstructed": len(good),
             "obstruction_fiber_sizes": sorted(defects.values()),
             "monomial_basis": mons, "good_pairs": good,
             "fraction": str(Fraction(len(good), len(polys)**2))})
    assert [r["unobstructed"] for r in records] == [4, 28, 274]
    # Integral normalized bar cycle: [a|a|a] x [b], a=(1,0), b=(0,1).
    cycle = {(2,1,1,1): 1, (1,2,1,1): -1, (1,1,2,1): 1, (1,1,1,2): -1}
    assert bar_boundary(cycle) == {}
    def obstruction(a,b,c,d):
        return bit(a,0)*bit(b,0)*bit(c,0)*bit(d,1)
    for a,b,c,d,e in it.product(range(4), repeat=5):
        assert (obstruction(b,c,d,e)+obstruction(a^b,c,d,e)+obstruction(a,b^c,d,e)
                +obstruction(a,b,c^d,e)+obstruction(a,b,c,d^e)+obstruction(a,b,c,d)) % 2 == 0
    pairing = sum(coeff*obstruction(*word) for word,coeff in cycle.items()) % 2
    assert pairing == 1
    swapped = {tuple(3^x for x in w): c for w,c in cycle.items()}
    assert bar_boundary(swapped) == {}
    def two_cocycle(coeffs, x, y):
        a,b,c = coeffs
        return (a*bit(x,0)*bit(y,0)+b*bit(x,0)*bit(y,1)+c*bit(x,1)*bit(y,1)) % 2
    bar_good = 0
    for e,m in it.product(it.product(range(2),repeat=3),repeat=2):
        pairings = [sum(c*two_cocycle(e,w[0],w[1])*two_cocycle(m,w[2],w[3])
                        for w,c in z.items()) % 2 for z in [cycle,swapped]]
        predicted = [(e[0]*m[1]+e[1]*m[0])%2,(e[1]*m[2]+e[2]*m[1])%2]
        assert pairings == predicted
        bar_good += pairings == [0,0]
    assert bar_good == 28
    save("fractionalization_obstructions.json", {"records": records,
       "cohomological_input": "O4(e,m)=(-1)^(e cup m); vanishing is Sq1(e*m)=0 for elementary abelian 2-groups.",
       "bar_cycle": [{"word": list(w), "coefficient": c} for w,c in cycle.items()],
       "bar_boundary": [], "witness_pairing_exponent_mod2": pairing,
       "independent_bar_pairing_classifications": 64, "independent_bar_unobstructed_count": bar_good,
       "all_k_independent_block_fraction": "(28/64)^k=(7/16)^k -> 0",
       "block_scope": "Independently specified symmetry/fractionalization choices; not the full H2 of the product symmetry.",
       "independent_block_checks": [{"k": k, "allowed": 28**k, "choices": 64**k}
                                     for k in [1,2,3,5,10,25,100]]})


def output_counts():
    rows = []
    for n in range(1, 51):
        # Exact H3 count; an intentionally loose upper bound on each center fiber.
        h3_exp = n + math.comb(n,2) + math.comb(n,3)
        # A subgroup is spanned by n vectors, hence <= p^(n^2) subgroups.
        # Each H2(H,U1) has size <= p^(n(n-1)/2).
        # Each pointed Morita partner permits < p^(n^2) identifications with C_p^n.
        center_fiber_exp = 2*n*n + math.comb(n,2)
        lower_exp = h3_exp-center_fiber_exp
        rows.append({"n": n, "log_p_H3": h3_exp,
                     "log_p_center_fiber_upper_bound": center_fiber_exp,
                     "log_p_distinct_centers_lower_bound": lower_exp,
                     "exceeds_group_order_fourth_power": lower_exp > 4*n})
    first = next(r for r in rows if r["exceeds_group_order_fourth_power"])
    save("output_count_bounds.json", {"rows": rows, "first_fourth_power_witness": first,
         "symbolic_lower_exponent": "n^3/6 - 5*n^2/2 + 4*n/3",
         "scope": "All odd primes p; count braided-inequivalent actual centers via Morita classification. Bound is deliberately non-sharp."})


def elementary_category_checks():
    s = sp.sqrt(5)
    dY = (5-s)/2; dF = (5+s)/2
    assert sp.simplify(dY*dY-dF*dF) == -5*s
    # TY(C2^2, alternating chi, tau=+1/2), the published K counterexample.
    def chi(a,b):
        return (-1)**(bit(a,0)*bit(b,1)+bit(a,1)*bit(b,0))
    q = [1,-1,-1,-1]
    assert all(q[a^b] == q[a]*q[b]*chi(a,b) for a,b in it.product(range(4),repeat=2))
    alpha_sq = Fraction(1,2)*sum(q)
    assert alpha_sq == -1
    save("category_checks.json", {
       "Yang_Lee_center": {"spherical_dimension": str(sp.expand(dY*dY)),
                           "FPdim": str(sp.expand(dF*dF)), "difference": str(-5*s),
                           "conclusion_input": "Center of braided Yang-Lee is Y x Y^rev; universal grading is trivial, so no alternate pivotal dimension repairs this."},
       "TY_K": {"bicharacter": [[chi(a,b) for b in range(4)] for a in range(4)],
                "q": q, "tau": "1/2", "alpha_squared": -1, "rank": 5,
                "FPdim": 8, "Muger_center_dimension": 4, "minimal_target_dimension": 32,
                "nonexistence_input": "Schopieray 2109.04011, Proposition 3.1.2, K in Figure 4"},
       "double_semion_fiber_functor_obstruction": {"order_two_semion_associator": -1,
                "normalized_coboundary_at_111": 1,
                "reason": "On C2, delta j(1,1,1)=1 for every normalized 2-cochain j."},
       "sVec_extensions": {"pointed": 8, "Ising": 8, "pointed_rank": 4,
                "Ising_rank": 3, "central_charge_exponents_mod16": list(range(16)),
                "source": "1603.09294 Proposition 3.11; 1602.05936; 2105.15167"},
       "relative_stacking_order_two": {"obstruction_exponents_mod2": [k%2 for k in range(1,33)],
                "formula": "k*[O4]=0 iff k even for the certified nonzero class"}})


def canon_and_vortex_witness():
    import numpy as np
    records = []; witness = None
    for r in range(1,8):
        rings = json.loads((ROOT/"inputs"/"rings"/f"rings_rank{r}.json").read_text())["replay"]["rings"]
        for number, ring in enumerate(rings):
            N = np.zeros((r,r,r),dtype=np.int64)
            for a,b,c,m in ring["N"]:N[int(a)-1,int(b)-1,int(c)-1] = m
            assert np.array_equal(N[0],np.eye(r,dtype=np.int64))
            assert np.array_equal(N[:,0,:],np.eye(r,dtype=np.int64))
            assert np.array_equal(np.einsum('ijt,tkl->ijkl',N,N),np.einsum('jkt,itl->ijkl',N,N))
            dual = [d-1 for d in ring["dual"]]
            assert all(N[a,b,0] == int(b==dual[a]) for a,b in it.product(range(r),repeat=2))
            inv = [a for a in range(r) if N[a,dual[a],:].sum()==1]
            records.append({"rank":r,"zero_based_index":number,"invertibles":len(inv)})
            if r==7 and len(inv)==6:
                m=next(a for a in range(r) if a not in inv)
                if all(N[m,m,g]==int(g in inv) for g in range(r)):
                    for g in inv:
                        powers=[0]
                        for _ in range(5):powers.append(int(np.argmax(N[g,powers[-1]])))
                        if len(set(powers))==6:
                            assert all(N[powers[a],powers[b],powers[(a+b)%6]]==1
                                       for a,b in it.product(range(6),repeat=2))
                            assert all(N[g,m,m]==1 and N[m,g,m]==1 for g in inv)
                            witness={"file":"inputs/rings/rings_rank7.json","zero_based_index":number,
                                     "cyclic_generator_original_label":g+1,"C6_powers_original_labels":[x+1 for x in powers],
                                     "m_original_label":m+1,"fusion_dimensions":[1]*6+["sqrt(6)"],
                                     "FPdim":12,"neutral_FPdim":6,"odd_square_class":6,
                                     "N":N.tolist()}
                            break
    assert len(records)==115 and witness is not None
    q = [(Fraction(a%2,2)+Fraction((a%3)**2,3)) % 1 for a in range(6)]
    radical=[a for a in range(6) if all((q[(a+b)%6]-q[a]-q[b])%1==0 for b in range(6))]
    assert radical==[0,3] and q[3]==Fraction(1,2)
    witness.update({"neutral_twists_as_turns":[str(x) for x in q],"neutral_radical":radical,
                    "fermion":3,"categorical_status":"TY(C6) has unitary fusion realizations, but no braiding; hence not a counterexample to B816.",
                    "non_braiding_source":"2109.04011 Section 2.5, recalling the braided TY classification"})
    save("ring_audit.json",{"checked":len(records),"records":records,"TY_C6_witness":witness,
           "scope":"N-only replay plus a separately cited TY existence/non-braiding theorem; no modular-data completion claimed."})


def symbolic_products():
    rows=[]
    for k in [1,2,3,10,25,100]:
        rows.append({"k":k,"shared_parity_group_order":2*20**k,
            "electric_subgroup_order":20**k,"cost":2,
            "parent_double_rank":(64**k+7*52**k)//2,"child_double_rank":64**k,
            "type_III_product_rank":22**k,"untwisted_product_rank":64**k,
            "split_supermodular_integral_extensions":8,
            "independent_fractionalization_allowed":28**k,
            "independent_fractionalization_total":64**k})
    save("arbitrary_power_checks.json",{"rows":rows,
       "shared_parity_definition":"G_k={(g_i) in Dih(40)^k: all pi(g_i) equal}, pi(r)=1, pi(s)=0; kernel Dih(20)^k",
       "rank_formula_source":"Supplied A13 refutation; this is a control family, not a redrawn card.",
       "limits":{"fiber_rank_parent_over_child":"1/2 + (7/2)*(13/16)^k -> 1/2",
                 "type_III_rank_over_untwisted":"(11/32)^k -> 0",
                 "unobstructed_independent_block_fraction":"(7/16)^k -> 0",
                 "gauging_count_log_over_log_group_order_lower":"n^2/6 - 5*n/2 + 4/3 -> infinity",
                 "Yang_Lee_center_spherical_over_FPdim":"((3-sqrt(5))/2)^(2*k) -> 0"},
       "B816_all_k_reason":"Finite-group doubles are integral for any group, including these fiber products. Split super-modular inputs have the known 8/8 extension split."})


def main():
    if os.environ.get("CONDA_DEFAULT_ENV") != "instrMCPdev":
        raise SystemExit("Activate conda environment instrMCPdev before running.")
    OUT.mkdir(exist_ok=True)
    before = input_hashes()
    count = cyclic_doubles(); type_iii(); fractionalizations(); output_counts()
    elementary_category_checks(); canon_and_vortex_witness(); symbolic_products()
    assert before == input_hashes(), "An input file changed."
    save("input_manifest.json", before)
    save("exact_checks.json", {"environment": os.environ["CONDA_DEFAULT_ENV"],
        "cyclic_twisted_doubles": count, "input_files_unchanged": len(before),
        "status": "all assertions passed", "arithmetic": "integers, fractions, exact SymPy algebra"})
    print(json.dumps({"status": "passed", "cyclic_twisted_doubles": count,
                      "type_III_rank": 22, "unobstructed_counts": [4,28,274],
                      "input_files_unchanged": len(before)}))


if __name__ == "__main__":
    main()
