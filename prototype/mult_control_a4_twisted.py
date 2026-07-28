"""Construct the second fusion category with the Rep(A4) fusion ring.

The fusion rule is the near-group rule Z3+2.  Etingof--Gelaki--Ostrik
classify its two complex categorifications.  Both arise from

    C[Z3] semidirect Fun(V4)

with the usual coproduct; the second one inserts the nontrivial
Z3-invariant class in H^3(V4,C*).  This writer starts from the standard
type-I/type-II representative with parameters (1,1,1), then applies an
explicit sign coboundary to obtain a strictly Z3-invariant normalized
cocycle.  Strict invariance, the cocycle equation, and nontriviality of the
cohomology class are replayed by mult_control_a4_twisted_test.py.

The underlying representations and tensor-product intertwiners are the same
explicit finite-group data used by mult_control.py.  Only the associator on a
triple tensor product changes.  The emitted object is fusion-only: existence
of a braiding is neither assumed nor proposed here.
"""

import json
import sys

import mpmath
from mpmath import matrix, mp, mpf

import db_numeric_categories as DNC
import db_schema as DBS
import mult_control as A4


V4 = ((0, 0), (1, 0), (0, 1), (1, 1))
WEIGHTS = {
    "1": ((0, 0),),
    "1p": ((0, 0),),
    "1pp": ((0, 0),),
    # The explicit A4 three-dimensional representation diagonalizes V4.
    # Its coordinate axes are the three nontrivial V4 characters.
    "3": ((1, 0), (0, 1), (1, 1)),
}


def v4_add(x, y):
    return (x[0] ^ y[0], x[1] ^ y[1])


def v4_action(x):
    """The order-three action e1 -> e2 -> e1+e2 -> e1."""
    return (x[1], x[0] ^ x[1])


def _theta_exponent(x, y):
    negative_pairs = {
        ((0, 1), (1, 1)),
        ((1, 1), (1, 0)),
        ((1, 1), (0, 1)),
    }
    return 1 if (x, y) in negative_pairs else 0


def omega(x, y, z):
    # Standard H^3((Z2)^2,U(1)) parameters (p1,p2,p12)=(1,1,1).
    base = (
        x[0] * y[0] * z[0] +
        x[1] * y[1] * z[1] +
        x[1] * y[0] * z[0])
    # Multiplication by the coboundary d theta.  Minus and plus coincide
    # modulo two.
    coboundary = (
        _theta_exponent(y, z) +
        _theta_exponent(v4_add(x, y), z) +
        _theta_exponent(x, v4_add(y, z)) +
        _theta_exponent(x, y))
    exponent = (base + coboundary) % 2
    return -1 if exponent else 1


def _associator(a, b, c):
    """The exact diagonal quasi-Hopf associator on Va tensor Vb tensor Vc."""
    diagonal = []
    for x in WEIGHTS[a]:
        for y in WEIGHTS[b]:
            for z in WEIGHTS[c]:
                diagonal.append(omega(x, y, z))
    out = matrix(len(diagonal), len(diagonal))
    for index, value in enumerate(diagonal):
        out[index, index] = value
    return out


def _recognize(value, key, unrecognised):
    if abs(value) < mpf("1e-40"):
        return {"rat": [0, 1]}
    recognised = DNC.recognize_minpoly_hp(
        mp.nstr(value.real, 55),
        mp.nstr(value.imag, 55))
    if recognised is None:
        unrecognised.append("F[%s]" % key)
    return recognised


def build():
    N = {}
    for a in A4.LABELS:
        for b in A4.LABELS:
            for c in A4.LABELS:
                multiplicity = A4._nmult(a, b, c)
                if multiplicity:
                    N[(a, b, c)] = multiplicity
    assert N[("3", "3", "3")] == 2

    intertwiners = {}
    for (a, b, c), multiplicity in N.items():
        intertwiners[(a, b, c)] = A4._intertwiners(
            a, b, c, multiplicity)
        assert len(intertwiners[(a, b, c)]) == multiplicity

    F = {}
    unrecognised = []
    nonunit = [
        label for label in A4.LABELS
        if label != "1"]
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                associator = _associator(a, b, c)
                for d in A4.LABELS:
                    lefts = []
                    rights = []
                    for e in A4.LABELS:
                        for alpha, first in enumerate(
                                intertwiners.get(
                                    (a, b, e), []), 1):
                            for beta, second in enumerate(
                                    intertwiners.get(
                                        (e, c, d), []), 1):
                                lefts.append((
                                    (e, alpha, beta),
                                    second * A4._kron(
                                        first,
                                        A4._eye(A4.DIM[c]))))
                    for f in A4.LABELS:
                        for gamma, first in enumerate(
                                intertwiners.get(
                                    (b, c, f), []), 1):
                            for delta, second in enumerate(
                                    intertwiners.get(
                                        (a, f, d), []), 1):
                                # A right-tree morphism is pulled back to the
                                # left-associated source by the quasi-Hopf
                                # associator.
                                rights.append((
                                    (f, gamma, delta),
                                    second * A4._kron(
                                        A4._eye(A4.DIM[a]),
                                        first) * associator))
                    if not lefts:
                        continue
                    assert len(lefts) == len(rights)
                    size = len(rights)
                    gram = matrix(size, size)
                    for row, (_, right_row) in enumerate(
                            rights):
                        for col, (_, right_col) in enumerate(
                                rights):
                            gram[row, col] = A4._hs(
                                right_col, right_row)
                    for left_key, left in lefts:
                        rhs = matrix(size, 1)
                        for index, (_, right) in enumerate(
                                rights):
                            rhs[index] = A4._hs(left, right)
                        solution = mpmath.lu_solve(gram, rhs)
                        for index, (right_key, _) in enumerate(
                                rights):
                            key = "|".join([
                                a, b, c, d,
                                left_key[0], right_key[0],
                                str(left_key[1]),
                                str(left_key[2]),
                                str(right_key[1]),
                                str(right_key[2])])
                            recognised = _recognize(
                                solution[index], key,
                                unrecognised)
                            if recognised is not None:
                                F[key] = recognised

    return {
        "schema": DBS.SPEC_V2,
        "ring": "A4_NEARGROUP",
        "cat": "nontrivial_v4_3cocycle_control",
        "labels": A4.LABELS,
        "unit": "1",
        "N": [
            [a, b, c, multiplicity]
            for (a, b, c), multiplicity in
            sorted(N.items())],
        "F": F,
        "R": {},
        "unrecognised": unrecognised,
        "multiplicity_free": False,
    }


def main():
    output = sys.argv[1]
    document = DBS.validate_spec_v2(build())
    with open(output, "w") as handle:
        json.dump(document, handle, sort_keys=True)
    print(json.dumps({
        "ring": document["ring"],
        "nF": len(document["F"]),
        "unrecognised": len(document["unrecognised"]),
        "mult_channels": [
            row for row in document["N"]
            if row[3] > 1],
    }))


if __name__ == "__main__":
    main()
