#!/usr/bin/env python3
"""Exact ordered-field controls: arithmetic identities, exact signs, square detection, JSON."""

from __future__ import annotations

from fractions import Fraction as F
import math
import random

import exact_real_field_candidate as RF


def _expect_rejected(callback) -> None:
    try:
        callback()
    except RF.ExactRealFieldRejected:
        return
    raise AssertionError("invalid exact-field input was accepted")


def _rational_field_test() -> None:
    Q = RF.rational_field()
    assert Q.depth == 0 and Q.is_rational_field() and Q.to_json() == {"kind": "QQ"}
    x = Q.embed("3/4")
    assert x + 1 == F(7, 4) and x * x == F(9, 16) and (x / 3) == F(1, 4) and -x < 0 < x
    assert abs(-x) == x and bool(Q.zero()) is False and bool(x) is True
    assert x.to_json() == {"numerator": 3, "denominator": 4}
    assert Q.parse({"numerator": 3, "denominator": 4}) == x
    assert x.as_rational() == F(3, 4)
    assert x.decimal_lower_bound(1) == "0.7" and x.decimal_upper_bound(1) == "0.8"
    assert Q.embed(-2).decimal_lower_bound(3) == "-2.000"
    for bad in (0.75, True, "abc", {"numerator": 2, "denominator": 4}, {"numerator": 1, "denominator": 0}):
        _expect_rejected(lambda bad=bad: Q.embed(bad))
    assert RF.RealQuadraticTower.from_json({"kind": "QQ"}) == Q


def _quadratic_field_test() -> None:
    K = RF.quadratic_field(2)
    r2 = K.sqrt_of_radicand(1)
    assert r2 * r2 == 2 and (r2 - 1) > 0 and (r2 - F(3, 2)) < 0 and (r2 - F(7, 5)) > 0
    assert (1 / (2 + r2)) == (2 - r2) / 2                       # checkerboard t' = 1/(2+sqrt 2)
    assert ((r2 / 2) * (r2 / 2)) * 2 == 1                        # cos^2(pi/4) + sin^2(pi/4) = 1
    assert (r2 / 2).sign() == 1 and (-r2 / 2 + F(1, 2)).sign() < 0
    assert K.embed(9).square_root() == 3 and K.embed(2).square_root() == r2
    assert K.embed(3).square_root() is None and (r2 + 1).square_root() is None
    assert (3 + 2 * r2).square_root() == 1 + r2                  # (1 + sqrt 2)^2
    assert r2.to_json() == {"a": {"numerator": 0, "denominator": 1}, "b": {"numerator": 1, "denominator": 1}}
    assert K.parse(r2.to_json()) == r2 and K.coerce(r2.to_json()) == r2 and K.coerce("1/3") == F(1, 3)
    assert abs(r2.to_float() - math.sqrt(2)) < 1e-15
    assert r2.decimal_lower_bound(5) == "1.41421" and r2.decimal_upper_bound(5) == "1.41422"
    _expect_rejected(lambda: r2.as_rational())
    _expect_rejected(lambda: r2 + RF.quadratic_field(3).sqrt_of_radicand(1))
    _expect_rejected(lambda: K.parse({"numerator": 1, "denominator": 1}))
    # Degenerate declarations: squares and non-positive radicands are not fields.
    for radicand in (4, "9/4", 0, -2, 1):
        _expect_rejected(lambda radicand=radicand: RF.quadratic_field(radicand))
    _expect_rejected(lambda: RF.RealQuadraticTower.from_json({"kind": "real-quadratic-tower", "radicands": []}))
    _expect_rejected(lambda: RF.RealQuadraticTower.from_json({"kind": "other"}))


def _tower_test() -> None:
    G = RF.golden_ratio_field()
    r5 = G.sqrt_of_radicand(1)
    phi = (1 + r5) / 2
    assert phi * phi == phi + 1 and phi > F(8, 5) and phi < F(13, 8)
    cos72 = (r5 - 1) / 4
    assert 4 * cos72 * cos72 + 2 * cos72 - 1 == 0                 # minimal polynomial of cos(2 pi/5)
    D2 = 1 + phi * phi                                              # Fibonacci total dimension squared
    assert D2 == (5 + r5) / 2 and (phi / D2) == (1 + r5) / (5 + r5)
    T = RF.pentagonal_trigonometric_field()
    assert T.depth == 2
    sin72 = T.sqrt_of_radicand(2) / 4
    cos72_t = (T.sqrt_of_radicand(1) - 1) / 4
    assert sin72 * sin72 + cos72_t * cos72_t == 1
    assert abs(sin72.to_float() - math.sin(2 * math.pi / 5)) < 1e-15
    assert abs(cos72_t.to_float() - math.cos(2 * math.pi / 5)) < 1e-15
    assert sin72 > cos72_t > 0 and (sin72 - 1) < 0
    assert T.radicand_element(2) == 10 + 2 * T.sqrt_of_radicand(1)
    # sqrt(10 + 2 sqrt 5) is not in QQ(sqrt 5): the constructor's square test is exact.
    assert G.parse(T.to_json()["radicands"][1]).square_root() is None
    R = RF.golden_ratio_root_field()
    sqrt_phi = R.sqrt_of_radicand(2)
    phi_r = (1 + R.sqrt_of_radicand(1)) / 2
    assert sqrt_phi * sqrt_phi == phi_r and (1 / sqrt_phi) * (1 / sqrt_phi) == 1 / phi_r
    # Unitary Fibonacci F-matrix [[1/phi, 1/sqrt phi], [1/sqrt phi, -1/phi]] squares to the identity.
    a, b = 1 / phi_r, 1 / sqrt_phi
    assert a * a + b * b == 1 and a * b - b * a == 0 and b * b + a * a == 1
    # A square radicand at depth two is rejected exactly: phi^2 is a square in QQ(sqrt 5).
    _expect_rejected(lambda: RF.RealQuadraticTower([5, (phi * phi).to_json()]))
    # Tower JSON round trip and field equality.
    assert RF.RealQuadraticTower.from_json(T.to_json()) == T and T != G and hash(T) != hash(G)
    assert T.parse(sin72.to_json()) == sin72


def _random_identity_test() -> None:
    rng = random.Random(20260904)
    T = RF.pentagonal_trigonometric_field()

    def random_element():
        def value(depth):
            if depth == 0:
                return F(rng.randint(-6, 6), rng.randint(1, 4))
            return {"a": value(depth - 1), "b": value(depth - 1)}
        def to_json(v, depth):
            if depth == 0:
                return {"numerator": v.numerator, "denominator": v.denominator}
            return {"a": to_json(v["a"], depth - 1), "b": to_json(v["b"], depth - 1)}
        return T.parse(to_json(value(2), 2))

    for _ in range(60):
        x, y, z = random_element(), random_element(), random_element()
        assert (x + y) * z == x * z + y * z and x * y == y * x and (x - y) + y == x
        if y:
            assert (x / y) * y == x
        # Exact ordering is a total order compatible with floating-point images.
        fx, fy = x.to_float(), y.to_float()
        if abs(fx - fy) > 1e-9:
            assert (x < y) == (fx < fy)
        assert (x * x).sign() >= 0 and ((x * x).sign() == 0) == (not x)
        assert (x * x).square_root() == abs(x)


def _sparse_multiplication_test():
    # Independent polynomial reduction in Q[u,v]/(u^2-5,v^2-10-2u).
    # Exercise absent radical parts on either side, not just dense elements.
    T=RF.pentagonal_trigonometric_field()
    rng=random.Random(170624)
    powers=[(0,0),(1,0),(0,1),(1,1)]
    def scalar(coefficients):
        return RF.Scalar(T,((coefficients[0],coefficients[1]),(coefficients[2],coefficients[3])))
    samples=[[F(int(i==j)) for i in range(4)] for j in range(4)]
    samples += [[F(rng.choice([0,0,0,-2,1,3]),rng.randint(1,5)) for _ in range(4)] for _ in range(20)]
    for left in samples:
        for right in samples:
            expected={p:F(0) for p in powers}
            for (a,b),x in zip(powers,left):
                for (c,d),y in zip(powers,right):
                    terms=[(a+c,b+d,x*y)]
                    if b+d==2:
                        terms=[(a+c,0,10*x*y),(a+c+1,0,2*x*y)]
                    for u,v,z in terms:
                        expected[u%2,v] += z*5**(u//2)
            assert scalar(left)*scalar(right)==scalar([expected[p] for p in powers])


def _dyadic_enclosure_test():
    fields = (RF.rational_field(), RF.quadratic_field(2), RF.pentagonal_trigonometric_field(),
              RF.RealQuadraticTower(["1/10000000000000000000000000000000000000000000000000000003"]))
    original = RF.Scalar.to_float
    try:
        RF.Scalar.to_float = lambda *_: (_ for _ in ()).throw(AssertionError("interval used a float"))
        for field in fields:
            values = [field.zero(), field.embed(F(-7, 3)), field.embed(F(1, 2 ** 300)), field.embed(2 ** 300)]
            for k in range(1, field.depth + 1):
                root = field.sqrt_of_radicand(k)
                values += [root, -root, (root - 1) / 7, root * 2 ** 100 - F(5, 9)]
            for value in values:
                for bits in (1, 8, 128, 256):
                    lo, hi = value.dyadic_enclosure(bits)
                    assert type(lo) is int and type(hi) is int
                    assert field.embed(F(lo, 1 << bits)) <= value <= field.embed(F(hi, 1 << bits))
            for bad in (0, -1, True, 1.5):
                _expect_rejected(lambda: field.one().dyadic_enclosure(bad))
    finally:
        RF.Scalar.to_float = original


def main() -> None:
    _dyadic_enclosure_test()
    _rational_field_test()
    _quadratic_field_test()
    _tower_test()
    _random_identity_test()
    _sparse_multiplication_test()
    print("exact_real_field_candidate_test: PASS fields=QQ,QQ(sqrt2),QQ(sqrt5),QQ(sqrt5)(sqrt(10+2sqrt5)),"
          "QQ(sqrt5)(sqrt phi) exact_sign=true square_detection=true json_roundtrip=true float_only_for_reports=true")


if __name__ == "__main__":
    main()
