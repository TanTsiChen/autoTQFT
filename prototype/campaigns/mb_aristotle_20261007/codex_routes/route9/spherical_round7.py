"""Exact round-7 checks; run with python in conda env <local-python-env>.

The control uses composition-dual coordinates.  Its reverse coefficients
are stored separately, and Galois maps are applied to both arrays.  No
claim of categorical realizability is made for arbitrary rotation data.
"""

from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
import argparse
import json

import sympy as sp

from trivial_branch_exact import z3_plus_6_data


def exact_control(k=2, lengths=(2, 3, 4, 6), check_galois=True):
    if k == 2:
        field, q, ii, z, c, d, a, b, reverse = z3_plus_6_data()
    else:
        assert k == 1
        xexpr = sp.sqrt((3+sp.sqrt(21))/24)
        field = sp.QQ.algebraic_field(sp.I, sp.sqrt(3), xexpr)
        cv = field.from_sympy
        q, ii, xx = cv(sp.sqrt(3)), cv(sp.I), cv(xexpr)
        one = field.one
        z = (-one+ii*q)/field.convert(2)
        c = (q-ii)/field.convert(2)
        t = field.convert(4)*xx*xx-one
        d = one/t
        a = [one,z,z]
        bs = [-t,z*(t/field.convert(2)+ii*xx),z*(t/field.convert(2)-ii*xx)]
        b = lambda g,r,s,t0,u: bs[g % 3]
        reverse = {(g,0,0,0,0): cv(sp.conjugate(field.to_sympy(bs[g])).expand(complex=True))
                   for g in range(3)}
    one, zero = field.one, field.zero
    integer = lambda n: field.convert(int(n))
    show = lambda x: str(sp.simplify(field.to_sympy(x)))
    n, m, X = 3, 3*k, 3
    beta = lambda g, h: z ** ((g * h) % n)

    def matmul(A, B):
        return [[sum((A[i][r] * B[r][j] for r in range(len(B))), zero)
                 for j in range(len(B[0]))] for i in range(len(A))]

    def eye(size):
        return [[integer(i == j) for j in range(size)] for i in range(size)]

    def transpose(A):
        return list(map(list, zip(*A)))

    U, V = [], []
    for g in range(n):
        U.append([[integer(i % k == j % k and i // k == (j // k - g) % n)
                   for j in range(m)] for i in range(m)])
        V.append([[beta(g, i // k) * integer(i == j)
                   for j in range(m)] for i in range(m)])
    J1 = [[a[j // k] * integer(i == (-(j // k) % n) * k + j % k)
           for j in range(m)] for i in range(m)]
    J1inv = [[one / a[i // k] * integer(j == (-(i // k) % n) * k + i % k)
              for j in range(m)] for i in range(m)]
    J2 = [[one / (c * q * beta(i // k, j // k)) * integer(i % k == j % k)
           for j in range(m)] for i in range(m)]
    J2inv = [[c * beta(i // k, j // k) / q * integer(i % k == j % k)
              for j in range(m)] for i in range(m)]
    assert matmul(J1, J1inv) == matmul(J2, J2inv) == eye(m)
    K = matmul(J2, J1inv)
    R = matmul(J1, J2inv)
    assert matmul(K, R) == eye(m)
    assert matmul(matmul(R, R), R) == eye(m)
    for g in range(n):
        assert matmul(matmul(K, V[g]), R) == U[g]
    M, F = [], []
    size = n + m * m
    M = [[zero for _ in range(size)] for _ in range(size)]
    F = [[zero for _ in range(size)] for _ in range(size)]
    # Gauge: multiply every inclusion g -> X X by sqrt(d), and its dual
    # by 1/sqrt(d).  All F entries then belong to Q(i,y), y^4=1/192.
    for g, h in product(range(n), repeat=2):
        M[g][h], F[g][h] = beta(g, h) / d, one / (beta(g, h) * d)
    for g in range(n):
        lower = matmul(U[g], transpose(J1))
        upper = transpose(matmul(V[g], J2))
        for i, j in product(range(m), repeat=2):
            M[n + i * m + j][g] = lower[i][j]
            F[n + i * m + j][g] = upper[i][j]
            # Formal reversed phases (inverse roots), not conjugation.
            if lower[i][j]:
                F[g][n + i * m + j] = one / (d * lower[i][j])
            if upper[i][j]:
                M[g][n + i * m + j] = one / (d * q * q * upper[i][j])
    for y, zz, g, r, s, t, u in product(range(n), range(n), range(n),
                                        range(k), range(k), range(k), range(k)):
        x = (zz - y) % n
        left = n + (x * k + r) * m + y * k + s
        right = n + (g * k + u) * m + zz * k + t
        phase = beta(g, zz) * a[-y % n]
        M[left][right] = phase * b(g-y, r, s, t, u)
        F[right][left] = reverse[(g-y) % n, r, s, t, u] / phase
    assert matmul(F, M) == matmul(M, F) == eye(size)

    def fusion(a0, b0):
        if a0 < n and b0 < n:
            return [((a0 + b0) % n, 1)]
        if a0 == b0 == X:
            return [(g, 1) for g in range(n)] + [(X, m)]
        return [(X, 1)]

    @lru_cache(None)
    def channels(a0, b0, c0, out):
        left, right = [], []
        for e, ni in fusion(a0, b0):
            for zz, nj in fusion(e, c0):
                if zz == out:
                    left.extend((e, i, j) for i in range(ni) for j in range(nj))
        for f, ng in fusion(b0, c0):
            for zz, nd in fusion(a0, f):
                if zz == out:
                    right.extend((f, g, dd) for g in range(ng) for dd in range(nd))
        return left, right

    matrices = {}
    for aa, bb, cc, out in product(range(n+1), repeat=4):
        left, right = channels(aa, bb, cc, out)
        if not left:
            continue
        val = eye(len(left))
        count = (aa == X) + (bb == X) + (cc == X)
        if count == 1 and aa < n and bb == X and cc < n:
            val = [[v * beta(cc, aa) for v in row] for row in val]
        elif count == 2:
            if aa < n and out == X:
                val = [[one / V[aa][i][i] * integer(i == j)
                        for j in range(m)] for i in range(m)]
            elif bb < n:
                val = U[bb] if out == X else [[beta(bb, out)]]
            elif cc < n and out == X:
                val = matmul(matmul(K, U[-cc % n]), R)
        elif count == 3:
            val = F if out == X else [
                [R[i][j] / beta(out, j // k) for j in range(m)] for i in range(m)]
        matrices[aa, bb, cc, out] = val

    @lru_cache(None)
    def fentry(aa, bb, cc, out, left, right):
        ll, rr = channels(aa, bb, cc, out)
        if left not in ll or right not in rr:
            return zero
        return matrices[aa, bb, cc, out][rr.index(right)][ll.index(left)]

    def paths(length):
        current = [((X,), ())]
        for _ in range(1, length):
            current = [(objs + (out,), mults + (j,))
                       for objs, mults in current
                       for out, multiplicity in fusion(objs[-1], X)
                       for j in range(multiplicity)]
        return [(objs, mults) for objs, mults in current if objs[-1] == 0]

    def rotation_trace(length):
        if length == 2:
            return one, 1
        basis = paths(length)
        total = zero
        # Left comb -> (first leaf, left comb of remaining leaves), then
        # bend the first leaf to the end. The control has FS sign +1.
        # For a diagonal entry all remaining comb labels are prescribed;
        # only the moving top vertex labels are summed.
        for objects, labels in basis:
            state = {labels[0]: one}
            for j in range(1, length-1):
                # At j=1 the middle input is X; subsequently it is the
                # fixed output of the already rotated subcomb.
                middle = objects[j-1]
                out = objects[j+1]
                target_mid = objects[j]
                incoming_mid = objects[j]
                new_state = {}
                candidates = [r for r in channels(X, middle, X, out)[1]
                              if r[0] == target_mid and r[1] == labels[j-1]]
                for right in candidates:
                    val = sum((weight * fentry(X, middle, X, out,
                                    (incoming_mid, qtop, labels[j]), right)
                               for qtop, weight in state.items()), zero)
                    if val:
                        new_state[right[2]] = val
                state = new_state
            total += state.get(0, zero)
        return total, len(basis)

    indicators, dimensions = {}, {}
    for length in lengths:
        indicators[length], dimensions[length] = rotation_trace(length)
        print(f"exact control nu{length} = {show(indicators[length])}", flush=True)
    if 3 in indicators:
        assert indicators[3] == integer(k)*(integer(3)-ii*q)/integer(2)
    if 4 in indicators:
        assert indicators[4] == (one+integer(2)*ii if k == 2 else zero)
    if not check_galois:
        return {'scope': f'Exact Z/3+{3*k} associator contractions, no centre inference',
                'field_degree': field.mod.degree(),
                'indicators': {str(j): show(v) for j,v in indicators.items()},
                'rotation_dimensions': dimensions,
                'checks': ['F M = M F = I', 'R3^3 = I', 'R3 covariance']}
    assert k == 2

    yy = field.from_sympy(sp.sqrt(sp.sqrt(3)/24))
    automorphisms = []
    for sign_i, power_y in product((1, -1), range(4)):
        image_i = integer(sign_i) * ii
        image_y = ii ** power_y * yy
        image_q = integer(24) * image_y ** 2
        image_generator = image_i + image_q + image_y

        def sigma(value):
            answer = zero
            for coefficient in value.to_list():
                answer = answer * image_generator + field.convert(coefficient)
            return answer

        poly = zero
        for coefficient in field.mod.to_list():
            poly = poly * image_generator + field.convert(coefficient)
        assert poly == zero
        assert sigma(ii) == image_i and sigma(q) == image_q and sigma(yy) == image_y
        transported_R = [[sigma(v) for v in row] for row in R]
        transported_K = [[sigma(v) for v in row] for row in K]
        assert matmul(matmul(transported_R, transported_R), transported_R) == eye(m)
        for g in range(n):
            transported_V = [[sigma(v) for v in row] for row in V[g]]
            assert matmul(matmul(transported_K, transported_V), transported_R) == U[g]
        automorphisms.append({"i_sign": sign_i, "y_image": f"i^{power_y} y",
            "d": show(sigma(d)), "indicators": {str(j): show(sigma(v))
                                                 for j, v in indicators.items()}})
    return {"scope": "Exact known Z/3+6 associator, dual-basis gauge; no general normal-form theorem",
            "field_degree": field.mod.degree(),
            "indicators": {str(j): show(v) for j, v in indicators.items()},
            "rotation_dimensions": dimensions,
            "checks": ["F M = M F = I, all 39 by 39 entries",
                       "R^3 = I", "R^-1 V(g) R = U(g), all entries",
                       "nu2,nu3,nu4,nu6 from reassociation and pivotal bending",
                       "all eight field automorphisms preserve rotation covariance"],
            "galois": automorphisms}


def finite_group_checks():
    """Exhaust the subgroup and alternating-form assertions in the proof."""
    import itertools

    def perm_group(degree, even_only=False):
        elems = list(itertools.permutations(range(degree)))
        if even_only:
            elems = [p for p in elems if sum(p[i] > p[j]
                     for i in range(degree) for j in range(i+1, degree)) % 2 == 0]
        return elems, tuple(range(degree)), lambda p, q: tuple(p[q[i]] for i in range(degree))

    def binary_group(half_order, square):
        elems = list(product(range(half_order), range(2)))
        return elems, (0, 0), lambda a, b: (
            (a[0] + (-1)**a[1] * b[0] + square*a[1]*b[1]) % half_order,
            (a[1] + b[1]) % 2)

    specs = {"S3": perm_group(3), "D4_order8": binary_group(4, 0),
             "Q8": binary_group(4, 2), "A4": perm_group(4, True),
             "Dic3_order12": binary_group(6, 3)}
    degree_vectors = {"S3": [1, 1, 2], "D4_order8": [1, 1, 1, 1, 2],
                      "Q8": [1, 1, 1, 1, 2], "A4": [1, 1, 1, 3],
                      "Dic3_order12": [1, 1, 1, 1, 2, 2]}
    reports = {}
    for name, (elems, unit, mul) in specs.items():
        assert all(mul(mul(a, b), c) == mul(a, mul(b, c))
                   for a, b, c in product(elems, repeat=3))
        inv = {g: next(h for h in elems if mul(g, h) == unit == mul(h, g)) for g in elems}
        subgroups = []
        others = [g for g in elems if g != unit]
        for size in range(1, len(elems)+1):
            if len(elems) % size:
                continue
            for chosen in combinations(others, size-1):
                H = frozenset([unit, *chosen])
                if all(mul(a, b) in H for a, b in product(H, repeat=2)):
                    subgroups.append(H)
        squares = []
        for H in subgroups:
            if sp.integer_nthroot(len(H), 2)[1] is False:
                continue
            assert len(H) in (1, 4)
            cyclic = any(len({unit, g, mul(g, g), mul(mul(g, g), g)}) == len(H) for g in H)
            normal = all(mul(mul(g, h), inv[g]) in H for g, h in product(elems, H))
            invariant = None
            if len(H) == 4 and not cyclic:
                assert normal and name in ("D4_order8", "A4")
                v = [h for h in H if h != unit]
                coords = {unit: (0, 0), v[0]: (1, 0), v[1]: (0, 1), mul(v[0], v[1]): (1, 1)}
                pairing = lambda a, b: (coords[a][0]*coords[b][1] + coords[a][1]*coords[b][0]) % 2
                invariant = all(pairing(mul(mul(g, a), inv[g]), mul(mul(g, b), inv[g]))
                                == pairing(a, b) for g, a, b in product(elems, H, H))
                assert invariant
            squares.append({"order": len(H), "cyclic": cyclic, "normal": normal,
                            "alternating_form_invariant": invariant})
        dc = degree_vectors[name]
        N = len(elems)
        assert sum(v*v for v in dc) == N
        for k in (1, 2, 3, 4, 8):
            b = [k*v for v in dc]
            assert all(N*bj == N*k*nj for bj, nj in zip(b, dc))
            assert sum(nj*bj for nj, bj in zip(dc, b)) == N*k
        reports[name] = {"order": N, "degree_vector": dc,
                         "subgroups": len(subgroups), "square_order_subgroups": squares,
                         "possible_nontrivial_central_type_supports": sum(
                             h["order"] == 4 and not h["cyclic"] for h in squares)}
    v4 = list(product(range(2), repeat=2))
    plus = lambda a, b: tuple((a[i]+b[i]) % 2 for i in range(2))
    alpha = lambda a, b: (-1)**(a[0]*b[1])
    alternating = lambda a, b: alpha(a, b)*alpha(b, a)
    assert all(alpha(a, b)*alpha(plus(a,b), c) == alpha(b, c)*alpha(a, plus(b,c))
               for a, b, c in product(v4, repeat=3))
    assert all(a == (0, 0) or any(alternating(a, b) == -1 for b in v4) for a in v4)
    reports["V4_cocycle"] = {"formula": "alpha(a,b)=(-1)^(a1*b2)",
                            "exact_cocycle_equations": 64,
                            "nondegenerate_alternating_commutator": True}
    return reports


def moment_checks():
    q, ii = sp.sqrt(3), sp.I
    z12 = (q + ii)/2
    field = sp.QQ.algebraic_field(ii, q)
    cv = lambda value: field.from_sympy(sp.sympify(value))
    d, delta = 3+2*q, 4*q
    B = list(map(cv, [42, 6-4*q, 6, 18-12*ii, 6+8*q*ii, 6+4*q,
                     18, 6+4*q, 6-8*q*ii, 18+12*ii, 6, 6-4*q]))
    z = cv(z12)
    masses = [12, 0, 0, 4, 8, 0, 2, 8, 4, 0, 4, 0]
    for j in range(12):
        assert sum((field.convert(w)*z**(r*j) for r, w in enumerate(masses)), field.zero) == B[j]
    nu = [(B[j] - cv(2*(6-d)*(3 if j % 3 == 0 else 1)))/cv(delta) for j in range(12)]
    assert nu[2] == field.one
    assert nu[3] == cv(3-ii*q) and nu[4] == cv(1+2*ii) and nu[6] == cv(3)
    for u in (1, 5, 7, 11):
        qi = q if u in (1, 11) else -q
        imag = ii if u % 4 == 1 else -ii
        gen = cv(qi+imag)
        assert field.ext.as_expr() == q+ii

        def sigma(value):
            answer = field.zero
            for coefficient in value.to_list():
                answer = answer*gen + field.convert(coefficient)
            return answer

        sign = 1 if u in (1, 11) else -1
        for j in range(12):
            t = 3 if j % 3 == 0 else 1
            assert B[(u*j) % 12] == sigma(B[j])
            assert nu[(u*j) % 12] == sign*sigma(nu[j]) + field.convert((1-sign)*t)
    # An inventory witness, not an asserted identification of centre simples.
    inventory = [(1, 0, g*g*4 % 12) for g in range(3)]
    inventory += [(1, 2, g*g*4 % 12) for g in range(3)]
    inventory += [(2, 2, g*h*4 % 12) for g, h in combinations(range(3), 2)]
    integral_B = [0]*12
    for aa, bb, r in inventory:
        integral_B[r] += bb*bb
    pure_B = [v-w for v, w in zip(masses, integral_B)]
    assert all(v >= 0 for v in pure_B) and sum(pure_B) == 18
    inventory += [(0, 1, r) for r, number in enumerate(pure_B) for _ in range(number)]
    for j in range(12):
        t = 3 if j % 3 == 0 else 1
        assert sum((field.convert(aa*aa)*z**(r*j) for aa, bb, r in inventory), field.zero) == field.convert(6*t)
        assert sum((field.convert(aa*bb)*z**(r*j) for aa, bb, r in inventory), field.zero) == field.convert(6*t)
        assert sum((field.convert(bb*bb)*z**(r*j) for aa, bb, r in inventory), field.zero) == B[j]
    # Spectral multiplicities indexed by +omega^j and -omega^j.
    positive, negative = [287, 278, 272], [270, 264, 258]
    omega = z**4
    eigen = [omega**j for j in range(3)] + [-omega**j for j in range(3)]
    counts = positive + negative
    assert sum(counts) == 1629
    traces = [sum((field.convert(t)*ev**power for t, ev in zip(counts, eigen)), field.zero)
              for power in range(6)]
    assert traces[1] == cv(3) and traces[2] == cv(21-6*ii*q) and traces[3] == cv(45)
    return {"scope": "Exact indicator calibration and an explicit compatible inventory moment witness; not a computed centre",
            "witness_modulus": 12, "B_class_weights": masses, "pure_B_class_weights": pure_B,
            "moment_checks": "all 12 moments and all four unit Galois actions",
            "E6_inferred_counts_plus_omega_powers": positive,
            "E6_inferred_counts_minus_omega_powers": negative,
            "E6_power_traces": [str(sp.simplify(field.to_sympy(v))) for v in traces],
            "conductor_warning": "nu2-k*t2/2=0 at k=2: the k>=3 conductor-doubling conclusion does not apply"}


def arithmetic_checks():
    """Cyclotomic Gauss identities and finite rotation compatibility."""
    variable = sp.Symbol("z")
    checked = 0
    for N in (3, 5, 6, 7, 8, 9, 10, 12, 15):
        modulus = sp.Poly(sp.cyclotomic_poly(2*N, variable), variable, domain=sp.QQ)

        def poly(exponents):
            return sp.Poly(sum(variable**(e % (2*N)) for e in exponents),
                           variable, domain=sp.QQ).rem(modulus)

        def equal(left, right):
            assert (left-right).rem(modulus).is_zero

        for beta_label in range(1, N):
            if sp.gcd(beta_label, N) != 1:
                continue
            for charge in range(N):
                ae = [beta_label*g*(N-g) + 2*charge*g for g in range(N)]
                fe = [3*beta_label*g*(N-g) + 2*charge*g for g in range(N)]
                Sa, Sf = poly(ae), poly(fe)
                radical = int(sp.gcd(3, N))
                norm = radical if charge % radical == 0 else 0
                equal(Sf*poly([-e for e in fe]), sp.Poly(N*norm, variable))
                equal(Sa*poly([-e for e in ae]), sp.Poly(N, variable))
                if N % 3:
                    sign = 1 if N % 3 == 1 else -1
                    equal(Sf**3, sign*N*Sa)
                checked += 1
    # These satisfy precisely the listed rotation and local third-moment
    # constraints. No uncomputed centre moment or associator is asserted.
    examples = []
    for N, k, t2, t3, ab, uv, xy in (
            (5, 8, 1, 1, (-8, 0), (1, 0), (1, 0)),
            (9, 4, 1, 9, (0, 0), (1, 0), (3, 0))):
        kap = N*k
        L4, H4 = N+kap*kap, t2+kap
        u, v = uv
        numerators = [L4+H4+2*u, L4+H4-2*u, L4-H4+2*v, L4-H4-2*v]
        assert all(num >= 0 and num % 4 == 0 for num in numerators)
        L6, H6 = N*N+3*N*kap*kap+kap**4, kap*t2+N+kap*kap
        aa, bb = ab
        U, V = t3+kap*aa, kap*bb
        xx, yy = xy
        snum = [L6+2*U-V, L6-U-V, L6-U+2*V]
        rnum = [H6+2*xx-yy, H6-xx+2*yy, H6-xx-yy]
        assert all(v % 3 == 0 for v in snum+rnum)
        ss, rr = [v//3 for v in snum], [v//3 for v in rnum]
        assert all(s >= abs(r) and (s-r) % 2 == 0 for s, r in zip(ss, rr))
        examples.append({"N": N, "k": k, "t2": t2, "t3": t3,
                         "nu3_coefficients_1_omega": ab, "nu4_coefficients_1_i": uv,
                         "nu6_coefficients_1_omega": xy,
                         "E4_counts": [v//4 for v in numerators],
                         "E6_positive_counts": [(s+r)//2 for s, r in zip(ss, rr)],
                         "E6_negative_counts": [(s-r)//2 for s, r in zip(ss, rr)]})
    return {"cyclic_character_gauss_cases": checked,
            "checks": "S(a) S(a^-1)=N; S(f) S(f^-1)=N*radical_or_zero; S(f)^3=sign*N*S(a) when 3 does not divide N",
            "scope_of_examples": "compatible rotation spectra and the stated local third-moment restrictions only",
            "surviving_spectral_examples": examples}


def mate_checks():
    """Exact tests of the typed mate identity in symmetric/skew dualities.

    Arbitrary nonorthogonal rational absorption matrices test the identity
    independently of the unitary control and catch the pivotal sign.
    These vector-space examples are tests of a tensor identity, not
    near-group categories.
    """
    records = []
    for epsilon, evaluation in ((1, sp.Matrix([[2, 1], [1, 3]])),
                                (-1, sp.Matrix([[0, 1], [-1, 0]]))):
        cup = evaluation.inv()
        absorb = sp.Matrix([[1, 2], [0, 3]])
        inverse = absorb.inv()
        mate = cup*inverse.T*evaluation
        assert evaluation*mate == inverse.T*evaluation
        R0, U, V = sp.zeros(8), sp.zeros(8), sp.zeros(8)
        index = lambda a, b, c: 4*a+2*b+c
        for a, b, c, p, q, r in product(range(2), repeat=6):
            row, col = index(a, b, c), index(p, q, r)
            R0[row, col] = evaluation[c, p]*cup[r, b]*int(q == a)
            U[row, col] = mate[a, p]*absorb[b, q]*int(r == c)
            V[row, col] = absorb[a, p]*int(b == q)*inverse[r, c]
        assert R0*U == V*R0
        assert R0**3 == epsilon*sp.eye(8)
        assert (epsilon*R0)**3 == sp.eye(8)
        records.append({"self_duality_sign": epsilon,
                        "mate_and_covariance": True, "pivotal_period_three": True})
    return {"scope": "finite vector-space audit of the typed rigid-mate calculation",
            "cases": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--finite", action="store_true")
    args = parser.parse_args()
    if args.finite:
        result = {"groups": finite_group_checks(), "moments": moment_checks(),
                  "arithmetic": arithmetic_checks(), "mates": mate_checks()}
        output = "results/spherical_round7_finite.json"
    else:
        result = exact_control()
        output = "results/spherical_round7_control.json"
    Path(output).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
