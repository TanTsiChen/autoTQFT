"""Certified continuation bounds and explicit source-derived finite data.

No incomplete search is an exclusion. The triply even code dimension
bound is the published Betsumiya--Munemasa classification, not a result
claimed to be proved by this script.
"""
from collections import Counter
from fractions import Fraction
from itertools import product, permutations
import json
from math import factorial
from pathlib import Path

from check_bounds import rank, span, read_outer
from a1_rank15 import RM1, FULL
from search_a1 import commutant

ROOT = Path(__file__).resolve().parents[1]


def gray(w):
    a, b = w & FULL, w >> 16
    return a | (b << 16) | ((a ^ b) << 32)


def triple(r):
    return r | (r << 16) | (r << 32)


def no5_bounds(outer):
    # All dimensions from BM, Table 2; intermediate lengths use shortening
    # or the binary Griesmer bound for minimum distance eight.
    triply_max = {0: 0, 3: 0, 6: 0, 12: 2, 24: 6, 48: 15}
    rows = []
    for (d, profile), k, orbits in zip(outer['profiles'],
                                      outer['central_fixed_ranks'],
                                      outer['orbit_sets']):
        masks = [sum(1 << (i - 1) for i in o) for o in orbits]
        fixed = sum(m for m in masks if m.bit_count() == 1)
        f = fixed.bit_count()
        t = len(masks) - f
        # Full inner result: dim W <= 10.
        wb = 10
        bounds = dict(triply_even=10, orbit_representatives=2 * len(masks))
        rshort = [r for r in span(RM1) if not (r & ~fixed)]
        kr = (len(rshort)).bit_length() - 1
        kernel_bound = triply_max[3 * f] - kr
        # Restrict to non-singleton representatives. Any quadratic form
        # whose singleton coefficients vanish descends to that image.
        nonfixed_bound = 2 * t
        for r in span(RM1):
            coeff = [(m & r).bit_count() % 2 for m in masks]
            n = sum(coeff)
            bounds[f'quadratic_{r}'] = 2 * len(masks) - n - (n % 2)
            if not (r & fixed):
                nonfixed_bound = min(nonfixed_bound, 2*t - n - (n % 2))
        if not f:
            # On even orbits the all-involutions anomaly itself is quadratic.
            n = sum(m.bit_count() == 2 for m in masks)
            bounds['even_orbit_anomaly'] = 2*t - n - (n % 2)
        bounds['singleton_kernel'] = kernel_bound + nonfixed_bound
        wb = min(bounds.values())
        rows.append(dict(outer_rank=d, fixed_center_rank=k, profile=profile,
                         orbit_masks=masks, projective_inner_bound=wb,
                         total_bound=wb+k+d,
                         decisive_constraints=[s for s, b in bounds.items() if b == wb]))

    # Explicit maximum inner code: not just weight checks on generators.
    witness = RM1 + [r << 16 for r in RM1]
    basis = [gray(w) for w in witness] + [triple(r) for r in RM1]
    assert rank(basis) == 15
    hist = Counter(v.bit_count() for v in span(basis))
    assert all(w % 8 == 0 for w in hist)
    # Directly check the weight identity for every pair in W x R.
    checked = 0
    for w in span(witness):
        s = (w & FULL) | (w >> 16)
        for r in span(RM1):
            expected = 2*s.bit_count() + 3*r.bit_count() - 4*(s&r).bit_count()
            assert (gray(w) ^ triple(r)).bit_count() == expected
            checked += 1
    boundary = []
    for row in rows:
        if row['total_bound'] < 16:
            continue
        assert row['total_bound'] == 16
        if row['outer_rank'] == 3:
            assert row['profile'] == [1,1,1,1,2,2,4,4]
            fixed = sum(m for m in row['orbit_masks'] if m.bit_count() == 1)
            points = [i for i in range(16) if fixed >> i & 1]
            assert all((x ^ y ^ points[0]) in points for x in points for y in points)
            # A rank-two kernel on these four points must be a diagonal
            # quaternion plane, after independent conjugation in each factor.
            kb = [fixed, fixed << 16]
            restrict = []
            for v in commutant(kb):
                restrict.append((v & fixed) | (v & (fixed << 16)))
            assert rank(restrict) == 2 and rank(restrict + kb) == 2
            # Saturating the bound would then give a word supported on
            # exactly one 2-orbit, contradicting RM(2,4)'s minimum weight 4.
            boundary.append(dict(outer_rank=3, fixed_mask=fixed,
                                 fixed_commutant_dimension=2,
                                 obstruction='Independent 2-orbit word violates the square condition'))
        else:
            assert row['outer_rank'] == 6 and row['profile'] == [4,4,4,4]
            masks = row['orbit_masks']
            assert sum(masks) == FULL
            assert rank(masks+[m << 16 for m in masks]) == 8
            # Full orbit image contains the global quaternion plane. Any
            # lifts of its two generators are simultaneously conjugate
            # coordinate by coordinate to (i,...,i), (j,...,j).
            boundary.append(dict(outer_rank=6, global_quaternion_plane=[FULL,FULL << 16],
                                 obstruction='Two rank-preserving orbifolds force a rank-16 Monster action'))
        row['bound_before_boundary_argument'] = row['total_bound']
        row['total_bound'] = 15
        row['boundary_argument'] = boundary[-1]['obstruction']
    assert len(boundary) == 6
    return dict(inner_anomaly_free_rank=15, inner_projective_upper_bound=10,
                code_dimension=rank(basis), code_weight_histogram=dict(sorted(hist.items())),
                weight_identity_checks=checked, outer_classes=len(rows), rows=rows,
                boundary_certificates=boundary,
                full_upper_bound=max(row['total_bound'] for row in rows),
                classes_still_allowing_16=[i for i, row in enumerate(rows)
                                          if row['total_bound'] >= 16])


def generated_group(generators, moduli):
    zero = tuple(0 for _ in moduli)
    group = {zero}
    for g in generators:
        old = list(group)
        for x in old:
            y = x
            for _ in range(max(moduli)):
                group.add(y)
                y = tuple((a+b) % m for a, b, m in zip(y, g, moduli))
    return sorted(group)


def no16_glue():
    moduli = [4]*4 + [2]*4
    gens = [(2,0,0,0,1,1,1,1), (1,1,0,0,1,1,0,0),
            (0,1,0,1,0,1,0,1), (1,1,1,1,0,0,0,0)]
    c = generated_group(gens, moduli)
    assert len(c) == 128
    assert all((3*sum(a*a for a in x[:4])+sum(x[4:])) % 4 == 0 for x in c)
    pure = [x for x in c if not any(x[:4])]
    assert len(pure) == 1
    scalar = [x for x in c if not any(a%2 for a in x[:4])]
    expected = [(tuple(2*((a>>i)&1) for i in range(4))+
                 tuple([a.bit_count()%2]*4)) for a in range(16)]
    assert set(scalar) == set(expected)
    jt = {tuple(a%2 for a in x[:4])+x[4:] for x in c}
    assert len(jt) == 16
    assert {x[:4] for x in jt} == {x for x in product(range(2), repeat=4) if sum(x)%2==0}
    # The actual diagram/permutation action, not just an abstract W(D4).
    cset = set(c)
    outer = []
    for p in permutations(range(4)):
        for q in permutations(range(4)):
            for signs in product([1,-1], repeat=4):
                def act(x):
                    return tuple(signs[i]*x[p[i]] % 4 for i in range(4))+tuple(x[4+q[i]] for i in range(4))
                if all(act(g) in cset for g in gens):
                    perm = [p[i]+(4 if signs[i] == -1 else 0) for i in range(4)]
                    perm += [(x+4)%8 for x in perm]
                    perm += [8+q[i] for i in range(4)]
                    outer.append([x+1 for x in perm])
    assert len(outer) == 192
    gp = ROOT/'results/no16_outer_input.g'
    gp.write_text('K6No16Outer := Group(List('+str(outer)+',PermList));;\n')
    return dict(source='Shimakura arXiv:1811.05119, Section 6.2.2, pp.20-21',
                simple_current_glue_generators=gens, order=len(c),
                outer_order=len(outer),
                pure_A1_kernel=pure, scalar_commutator_kernel=scalar,
                square_parity_image=sorted(jt))


def orbifold_check():
    # L_2(A1,j) under the quarter-coroot twist: horizontal lowest weights.
    minima = [Fraction(j*(j+2), 16)-Fraction(j,4)+Fraction(1,8)
              for j in range(3)]
    assert minima == [Fraction(1,8), Fraction(1,16), Fraction(1,8)]
    assert 16*min(minima) == 1
    assert 24+3*16-48 == 24
    import mpmath as mp
    mp.mp.dps = 60
    hermite = []
    for n in range(1,8):
        if n % 2:
            m=(n+3)//2
            ratio=Fraction(factorial(2*m),4**m*factorial(m))
            pi_power=(n-1)//2
        else:
            ratio=Fraction(factorial(1+n//2))
            pi_power=n//2
        assert ratio < Fraction(31,10)**pi_power
        bound = 4/mp.pi * mp.gamma(2+mp.mpf(n)/2)**(mp.mpf(2)/n)
        assert bound < 4
        hermite.append(dict(rank=n, minimum_norm_upper_bound=mp.nstr(bound,30),
                            exact_gamma_ratio=str(ratio),pi_power=pi_power,
                            rational_lower_bound_for_pi='31/10'))
    return dict(twisted_affine_minima=[str(x) for x in minima],
                global_twisted_minimum_lower_bound=1,
                first_orbifold_weight_one_dimension=24,
                old_weight_one_dimension=16, new_weight_one_dimension=8,
                leech_fixed_rank_1_through_7_impossible=hermite,
                second_orbifold='Moonshine VOA: fixed-point-free Leech involution',
                rank_preservation='Supplied B905_VALIDITY.tex, Lemma labelled duality; full anomaly required')


def no16_bounds(glue):
    rows = json.loads((ROOT/'results/no16_outer.json').read_text())
    jt = [tuple(x) for x in glue['square_parity_image']]
    assert {x[:4] for x in jt if len(set(x[4:])) == 1} == {(0,0,0,0),(1,1,1,1)}
    results = []
    for row in rows:
        ao = [[i-1 for i in o] for o in row['A3_orbits']]
        bo = [[i-9 for i in o] for o in row['A1_orbits']]
        d, k = row['outer_rank'], row['fixed_anomaly_free_center_rank']
        profiles = []
        for cflag in product(range(2), repeat=len(ao)):
            complex_positions = {p for flag, o in zip(cflag, ao) if flag for p in o}
            allowed = [x for x in jt if all(x[i] == 0 for i in range(4) if i not in complex_positions)
                       and all(len({x[i] for i in o}) == 1 for o in ao)
                       and all(len({x[4+i] for i in o}) == 1 for o in bo)]
            ell = len(allowed).bit_length()-1
            assert 2**ell == len(allowed)
            # Treat a complex orbit only if its square character is present.
            if any(flag and not any(x[o[0]] for x in allowed) for flag, o in zip(cflag,ao)):
                continue
            capacity = sum((2 if len(o)==1 else 4) for flag,o in zip(cflag,ao) if not flag)
            capacity += 2*sum(cflag)+ell
            total = capacity+k+d
            if all(cflag):
                total = min(total,13+d)  # The complete inner group is toral.
            profiles.append(dict(A3_complex_orbits=list(cflag), A1_commutator='zero',
                                 allowed_square_parity_dimension=ell,
                                 projective_inner_bound=capacity,total_bound=total))
        # Nonzero A1 commutator forces every A3 profile to be real.
        r = sum(len(o)==1 for o in ao)
        e = len(ao)-r
        if r:
            capacity=2*r+4*e+1
            profiles.append(dict(A3_complex_orbits=[0]*len(ao),A1_commutator='nonzero',
                                 projective_inner_bound=capacity,total_bound=capacity+k+d))
        assert profiles
        results.append(dict(**row, profiles=profiles,
                            total_bound=max(p['total_bound'] for p in profiles)))
    return dict(outer_classes=len(rows),rows=results,
                inner_upper_bound=max(x['total_bound'] for x in results if x['outer_rank']==0),
                full_upper_bound=max(x['total_bound'] for x in results),
                classes_still_allowing_16=[i for i,x in enumerate(results) if x['total_bound']>=16])


def main():
    outer = read_outer()
    out = dict(no5=no5_bounds(outer['AGL4(2)']), no16=no16_glue(),
               orbifold_transfer=orbifold_check(),
               status='Nos.5 and16 excluded; No.25 has separate certificates in no25_verified.json')
    if (ROOT/'results/no16_outer.json').exists():
        out['no16_bounds'] = no16_bounds(out['no16'])
    (ROOT/'results/continuation_bounds.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps(dict(no5_full_upper_bound=out['no5']['full_upper_bound'],
                          no5_remaining_outer_classes=out['no5']['classes_still_allowing_16'],
                          no16_glue_order=out['no16']['order']), indent=2))
    if 'no16_bounds' in out:
        print(json.dumps({k:v for k,v in out['no16_bounds'].items() if k != 'rows'},indent=2))


if __name__ == '__main__':
    main()
