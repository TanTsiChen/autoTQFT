"""Kac--Peterson Weyl sums and numerical Verlinde recognition controls.

These independent mathematical proposals compute S at 60-digit precision and
check unitarity and integer-rounding residuals against 1e-30. They are not
exact certificates, complete F/R categories, source identifications or a
capability ceiling for multiplicity-bearing categories.

Conventions (G2): alpha1 LONG (d1=1), alpha2 SHORT (d2=1/3); Cartan [[2,-1],[-3,2]];
Gram [[2,-1],[-1,2/3]] on the root basis; theta = 2a1+3a2 = Lambda1; h_dual = 4;
level-k integrable weights (m1,m2): 2*m1+m2 <= k; kappa = k + 4.
The second control is the neutral rank-five factor of A2 at level four.

Scientific dependencies:
  scientific-ref: Kac_Peterson_affine_modular_S@doi_10.1016_0001-8708_84_90032-X
  scientific-ref: Verlinde_fusion_from_modular_S@doi_10.1016_0550-3213_88_90603-7
The Kac--Peterson source fixes the affine modular transformation and the
Verlinde source gives equations (3.11)--(3.13). The latter paper states the
general RCFT identification conjecturally; a theorem-level consumer must
additionally bind an applicable proof and check its hypotheses.

The old GHY fingerprint matcher and fixture-writing campaign are retired.
Original fixtures remain historical observations, not reminted source claims.
Current source-native comparison has its own exact, independently checked
consumer. This module performs no source lookup or persistent write.
"""
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 60
TOL = mp.mpf("1e-30")

GRAM = [[F(2), F(-1)], [F(-1), F(2, 3)]]
RHO = (F(3), F(5))                                         # to_roots(1, 1)


def _ip(u, v):
    return sum(GRAM[i][j] * u[i] * v[j] for i in range(2) for j in range(2))


def _to_roots(m1, m2):
    return (F(2 * m1 + m2), F(3 * m1 + 2 * m2))


def _s1(c):
    m = 2 * c[0] - c[1]
    return (c[0] - m, c[1])


def _s2(c):
    m = -3 * c[0] + 2 * c[1]
    return (c[0], c[1] - m)


def _weyl_words():
    """Closure of {s1, s2} acting on a generic probe; G2 gives exactly 12 words."""
    def act(word, c):
        for g in reversed(word):
            c = _s1(c) if g == 1 else _s2(c)
        return c
    probe = (F(1, 7), F(1, 11))
    seen, words, frontier = set(), [], [()]
    while frontier:
        nxt = []
        for w in frontier:
            img = act(w, probe)
            if img not in seen:
                seen.add(img)
                words.append(w)
                nxt += [w + (1,), w + (2,)]
        frontier = nxt
    assert len(words) == 12, len(words)
    return words


def g2_modular_data(k):
    """(weights, twists, S) for affine G2 at level k; S unitary to TOL."""
    kappa = F(k + 4)
    weights = [(a, b) for a in range(k + 1) for b in range(k + 1) if 2 * a + b <= k]
    weights.sort()
    coords = [_to_roots(*m) for m in weights]
    twists = [_ip(c, (c[0] + 2 * RHO[0], c[1] + 2 * RHO[1])) / (2 * kappa) for c in coords]
    words = _weyl_words()

    def act(word, c):
        for g in reversed(word):
            c = _s1(c) if g == 1 else _s2(c)
        return c

    def phase(x):
        return mp.e ** (-2j * mp.pi * mp.mpf(x.numerator) / mp.mpf(x.denominator))

    def stilde(la, mu):
        a = (la[0] + RHO[0], la[1] + RHO[1])
        b = (mu[0] + RHO[0], mu[1] + RHO[1])
        return sum((-1) ** len(w) * phase(_ip(act(w, a), b) / kappa) for w in words)

    n = len(coords)
    St = [[stilde(coords[i], coords[j]) for j in range(n)] for i in range(n)]
    norm = mp.sqrt(sum(abs(St[0][j]) ** 2 for j in range(n)))
    S = [[St[i][j] / norm for j in range(n)] for i in range(n)]
    uerr = max(abs(sum(S[i][x] * mp.conj(S[j][x]) for x in range(n)) - (1 if i == j else 0))
               for i in range(n) for j in range(n))
    assert uerr < TOL, "unitarity failed: %s" % mp.nstr(uerr, 5)
    return weights, twists, S, uerr


def _a2_ip(u, v):
    gram = ((F(2), F(-1)), (F(-1), F(2)))
    return sum(
        gram[i][j] * u[i] * v[j]
        for i in range(2) for j in range(2))


def _a2_to_roots(m1, m2):
    return (F(2 * m1 + m2, 3), F(m1 + 2 * m2, 3))


def _a2_s1(c):
    m = 2 * c[0] - c[1]
    return (c[0] - m, c[1])


def _a2_s2(c):
    m = -c[0] + 2 * c[1]
    return (c[0], c[1] - m)


def _a2_weyl_words():
    def act(word, c):
        for generator in reversed(word):
            c = _a2_s1(c) if generator == 1 else _a2_s2(c)
        return c

    probe = (F(1, 7), F(1, 11))
    seen, words, frontier = set(), [], [()]
    while frontier:
        nxt = []
        for word in frontier:
            image = act(word, probe)
            if image not in seen:
                seen.add(image)
                words.append(word)
                nxt += [word + (1,), word + (2,)]
        frontier = nxt
    assert len(words) == 6, len(words)
    return words


def a2_level4_factor_modular_data():
    """Rank-5 neutral factor of affine A2 level 4, normalized independently."""
    level = 4
    kappa = F(level + 3)
    rho = (F(1), F(1))
    all_weights = [
        (a, b)
        for a in range(level + 1)
        for b in range(level + 1 - a)
    ]
    all_coords = [_a2_to_roots(*weight) for weight in all_weights]
    words = _a2_weyl_words()

    def act(word, c):
        for generator in reversed(word):
            c = _a2_s1(c) if generator == 1 else _a2_s2(c)
        return c

    def phase(x):
        return mp.e ** (
            -2j * mp.pi * mp.mpf(x.numerator) /
            mp.mpf(x.denominator))

    def stilde(la, mu):
        a = (la[0] + rho[0], la[1] + rho[1])
        b = (mu[0] + rho[0], mu[1] + rho[1])
        return sum(
            (-1) ** len(word) *
            phase(_a2_ip(act(word, a), b) / kappa)
            for word in words)

    full_stilde = [
        [stilde(a, b) for b in all_coords]
        for a in all_coords
    ]
    full_norm = mp.sqrt(sum(abs(z) ** 2 for z in full_stilde[0]))
    full_s = [
        [z / full_norm for z in row]
        for row in full_stilde
    ]

    neutral = [
        i for i, (a, b) in enumerate(all_weights)
        if (a + 2 * b) % 3 == 0
    ]
    weights = [all_weights[i] for i in neutral]
    coords = [all_coords[i] for i in neutral]
    restricted = [
        [full_s[i][j] for j in neutral]
        for i in neutral
    ]
    factor_norm = mp.sqrt(sum(abs(z) ** 2 for z in restricted[0]))
    S = [[z / factor_norm for z in row] for row in restricted]
    twists = [
        _a2_ip(
            c, (c[0] + 2 * rho[0], c[1] + 2 * rho[1])) /
        (2 * kappa)
        for c in coords
    ]
    n = len(S)
    uerr = max(
        abs(sum(
            S[i][x] * mp.conj(S[j][x])
            for x in range(n)) - (1 if i == j else 0))
        for i in range(n) for j in range(n))
    assert weights == [(0, 0), (0, 3), (1, 1), (2, 2), (3, 0)]
    assert uerr < TOL, "A2 level-4 factor unitarity failed: %s" % mp.nstr(uerr, 5)
    return weights, twists, S, uerr


def verlinde(S):
    """Integer N from unitary S (unit object = index 0); asserts the 1e-30 margin."""
    n = len(S)
    N, maxdev = {}, mp.mpf(0)
    for a in range(n):
        for b in range(n):
            for c in range(n):
                z = sum(S[a][x] * S[b][x] * mp.conj(S[c][x]) / S[0][x] for x in range(n))
                kk = int(mp.nint(mp.re(z)))
                dev = max(abs(mp.re(z) - kk), abs(mp.im(z)))
                maxdev = max(maxdev, dev)
                assert dev < TOL and kk >= 0, (a, b, c, mp.nstr(z, 5))
                if kk:
                    N[(a, b, c)] = kk
    return N, maxdev
