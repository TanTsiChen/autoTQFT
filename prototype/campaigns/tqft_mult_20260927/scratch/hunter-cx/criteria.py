"""Exact necessary-condition battery for near-group rings R(G, m), G abelian of order n,
and the status table of the violating rings.

Criteria (all exact in Q(sqrt(Delta)), Delta = m^2 + 4n):
  NO   : Nikshych-Ostrik (1309.4822 App. A, Thm A.6; any fusion category via Thornton's
         Galois-conjugation theorem): irrational d  =>  n | m and G abelian.
  FC   : Ostrik formal-codegree / d-number test: f_+/f_- = d_+^2/n algebraic integer  <=> n | m^2.
  SCH  : Liu-Palcoux-Wu commutative Schur product criterion (1910.12059 Cor 8.5, unitary):
         only nontrivial triple is (chi_-,chi_-,chi_-): n + d_-^3/d_+ >= 0.
  PUI  : Ostrik pseudo-unitary inequality (1309.4822 Thm 2.21): sum_E 1/f_E^2 <= (1+1/f_+)/2
         (applies to all categorifications: near-groups are Galois conjugate to pseudo-unitary).
  LPIT : local version at X = rho (proof of Thm 2.21), for m = kn: k/f_- + k(n-1)/n <= d_+/2;
         at X = g invertible: 1/n <= 1/2.
"""
import json
import sympy as sp
from exactlib import quad_sign


class Q2:
    """a + b*sqrt(D) with rational a, b."""
    def __init__(self, a, b, D):
        self.a, self.b, self.D = sp.Rational(a), sp.Rational(b), D
    def __add__(s, o):
        o = o if isinstance(o, Q2) else Q2(o, 0, s.D)
        return Q2(s.a + o.a, s.b + o.b, s.D)
    __radd__ = __add__
    def __neg__(s):
        return Q2(-s.a, -s.b, s.D)
    def __sub__(s, o):
        return s + (-(o if isinstance(o, Q2) else Q2(o, 0, s.D)))
    def __rsub__(s, o):
        return Q2(o, 0, s.D) - s
    def __mul__(s, o):
        o = o if isinstance(o, Q2) else Q2(o, 0, s.D)
        return Q2(s.a * o.a + s.b * o.b * s.D, s.a * o.b + s.b * o.a, s.D)
    __rmul__ = __mul__
    def inv(s):
        den = s.a * s.a - s.b * s.b * s.D
        return Q2(s.a / den, -s.b / den, s.D)
    def __truediv__(s, o):
        o = o if isinstance(o, Q2) else Q2(o, 0, s.D)
        return s * o.inv()
    def sign(s):
        return quad_sign(s.a, s.b, s.D)
    def expr(s):
        return sp.nsimplify(s.a + s.b * sp.sqrt(s.D))
    def __float__(s):
        return float(s.a + s.b * sp.sqrt(s.D))


def near_group_battery(n, m):
    D = m * m + 4 * n
    dp = Q2(sp.Rational(m, 2), sp.Rational(1, 2), D)
    dm = Q2(sp.Rational(m, 2), sp.Rational(-1, 2), D)
    fp = 2 * n + m * dp
    fm = 2 * n + m * dm
    slack = (n + 1) + m * dp - m * m - m
    irr = sp.sqrt(D).is_irrational
    res = dict(n=n, m=m, k=sp.Rational(m, n), rank=n + 1, D_exact=str(sp.nsimplify(2 * n + m * dp.expr())),
               slack=str(slack.expr()), slack_float=float(slack), violates=slack.sign() < 0, irrational=bool(irr))
    res['NO_pass'] = (m % n == 0) or not irr
    res['FC_pass'] = (m * m) % n == 0 or not irr
    sch = n + dm * dm * dm / dp
    res['SCH_pass'] = sch.sign() >= 0
    pui = Q2(sp.Rational(n - 1, n * n), 0, D) + fp.inv() * fp.inv() + fm.inv() * fm.inv()
    rhs = (1 + fp.inv()) * sp.Rational(1, 2)
    res['PUI_pass'] = (rhs - pui).sign() >= 0
    if m % n == 0 and irr:
        k = m // n
        lhs = k * fm.inv() + sp.Rational(k * (n - 1), n)
        res['LPIT_rho_pass'] = (dp * sp.Rational(1, 2) - lhs).sign() >= 0
        res['LPIT_g_pass'] = (n >= 2) or (n == 1)
    else:
        res['LPIT_rho_pass'] = None
    return res


def prop45_survivors(p, kmax):
    """Schopieray 2208.07319 Props 4.4/4.5 for p = 3 mod 4 prime: surviving k in 3..kmax.
    k odd != 1 excluded (Prop 4.4). k = 2m: need phi(x)^2/x <= ((p+1)/(p-1))^2 (p + 1/m^2),
    x = squarefree part of m^2 p + 1 (exact rational comparison)."""
    out = []
    for k in range(3, kmax + 1):
        if k % 2 == 1:
            continue
        mm = k // 2
        v = mm * mm * p + 1
        x = 1
        for q, e in sp.factorint(v).items():
            if e % 2 == 1:
                x *= q
        lhs = sp.Rational(sp.totient(x) ** 2, x)
        rhs = sp.Rational(p + 1, p - 1) ** 2 * (p + sp.Rational(1, mm * mm))
        if lhs <= rhs:
            out.append((k, x))
    return out


if __name__ == '__main__':
    rows = []
    scope = [(1, m) for m in range(3, 9)] + [(2, m) for m in range(5, 9)] + [(3, m) for m in range(7, 9)]
    ext = [(4, m) for m in range(9, 25)] + [(n, k * n) for n in range(5, 14) for k in (3, 4)]
    for n, m in scope + ext:
        r = near_group_battery(n, m)
        rows.append(r)
    for r in rows:
        print('n=%-2d m=%-3d k=%-5s rank=%d viol=%s slack=%s (~%.5f)  NO=%s FC=%s SCH=%s PUI=%s LPITrho=%s'
              % (r['n'], r['m'], r['k'], r['rank'], r['violates'], r['slack'], r['slack_float'], r['NO_pass'],
                 r['FC_pass'], r['SCH_pass'], r['PUI_pass'], r['LPIT_rho_pass']))
    surv = {p: prop45_survivors(p, 200) for p in (3, 7, 11, 19, 23)}
    for p, s in surv.items():
        print('p=%d Prop4.4/4.5 surviving k in [3,200]:' % p, s)
    json.dump(dict(rows=rows, prop45=surv), open('criteria.json', 'w'), indent=1, default=str)
