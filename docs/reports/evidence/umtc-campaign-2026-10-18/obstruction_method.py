"""Untrusted selected-pentagon obstruction method over positive radicals/Q(zeta35).

An experimental consumer, not a maintained solver or category verifier. Missing
F entries are variables. Only a derived nonzero linear-combination certificate
can support an obstruction to the supplied partial table, never to the ring.
The existing audited Radicals class is supplied by the qualification driver;
construct() receives its frozen source, not access to the historical workflow.
"""
from functools import cache
from itertools import product
import json

import sympy as S
from sympy.polys.matrices import DomainMatrix
from flint import acb, ctx, fmpq


def encode(Q, value):
    return [{"coefficient": Q.enc(c),
             "positive_root_ids": [i for i in range(len(Q.roots)) if mask & (1 << i)]}
            for mask, c in sorted(value.items())]


def analyze(data, *, tools, radical_type):
    Q = radical_type(data["positive_roots"])
    labels = data["labels"]
    if labels != list(range(len(labels))):
        raise ValueError("this experimental method uses consecutive integer labels")
    N = {tuple(row[:3]): row[3] for row in data["N"]}
    if len(N) != len(data["N"]):
        raise ValueError("duplicate fusion coordinate")
    F = {}
    for row in data["F"]:
        key = tuple(row["coordinate"])
        if len(key) != 10 or any(type(v) is not int for v in key) or key in F:
            raise ValueError("invalid or duplicate fixed F coordinate")
        a, b, c, d, e, f, al, be, ga, de = key
        if (any(v not in labels for v in key[:6]) or
                not (1 <= al <= N.get((a, b, e), 0) and
                     1 <= be <= N.get((e, c, d), 0) and
                     1 <= ga <= N.get((b, c, f), 0) and
                     1 <= de <= N.get((a, f, d), 0))):
            raise ValueError("inadmissible fixed F coordinate")
        F[key] = Q.expression(row["value"])

    @cache
    def admissible(inputs, output):
        return set(tools.pentagon_coordinates(labels, N, inputs=inputs, outputs=(output,)))

    rows, coordinates, term_counts = [], [], []
    for context in data["equations"]:
        inputs, output = tuple(context["inputs"]), context["output"]
        f, g, m1, m2, m3 = context["left_path"]
        ell, k, n1, r1, r2 = context["right_path"]
        coordinate = (*inputs, output, f, g, k, ell, m1, m2, m3, n1, r1, r2)
        if (any(type(v) is not int for v in coordinate) or
                coordinate not in admissible(inputs, output) or coordinate in coordinates):
            raise ValueError("inadmissible or duplicate pentagon coordinate")
        coordinates.append(coordinate)
        polynomial, count = {}, 0
        for sign, keys in tools.pentagon_terms(labels, N, coordinate):
            count += 1
            coefficient, missing = {0: sign * Q.K.one}, []
            for key in keys:
                if key in F:
                    coefficient = Q.mul(coefficient, F[key])
                else:
                    missing.append(key)
            monomial = tuple(sorted(missing))
            polynomial[monomial] = Q.add(polynomial.get(monomial, {}), coefficient)
        rows.append({m: c for m, c in polynomial.items() if c})
        term_counts.append(count)
    if not rows:
        raise ValueError("select at least one equation")
    unknowns = sorted({key for row in rows for monomial in row for key in monomial})
    report = dict(equations=len(rows), contraction_terms=term_counts, fixed_F=len(F),
                  unknown_coordinates=unknowns,
                  scope="selected equations with these fixed F values; not fusion-ring nonexistence",
                  complete_category=False, ring_nonexistence=False)
    if any(len(m) > 1 for row in rows for m in row):
        return dict(report, status="nonlinear_not_decided")

    # Derive row scales from the actual coefficients, not an archived reduction.
    # Support need not be a complete radical normal form: only formal zero and
    # single-monomial nonzero certificates are used.
    scaled, inverse_scales = [], []
    for row in rows:
        masks = {mask for m, c in row.items() if m for mask in c}
        if len(masks) > 1:
            return dict(report, status="normalization_unresolved")
        scale = {next(iter(masks), 0): Q.K.one}
        inverse = Q.inverse(scale)
        inverse_scales.append(inverse)
        scaled.append({m: Q.mul(inverse, c) for m, c in row.items()})
    constant_masks = {mask for row in scaled for mask in row.get((), {})}
    if len(constant_masks) > 1:
        return dict(report, status="normalization_unresolved")
    common = {next(iter(constant_masks), 0): Q.K.one}

    def base(value):
        if value and set(value) != {0}:
            raise ValueError("row normalization did not descend to the base field")
        return value.get(0, Q.K.zero)

    A = [[base(row.get((u,), {})) for u in unknowns] for row in scaled]
    b = [-base(Q.mul(row.get((), {}), Q.inverse(common))) for row in scaled]
    matrix = DomainMatrix(A, (len(rows), len(unknowns)), Q.K)
    augmented = DomainMatrix([row + [c] for row, c in zip(A, b)],
                             (len(rows), len(unknowns) + 1), Q.K)
    ranks = dict(coefficient_rank=len(matrix.rref()[1]),
                 augmented_rank=len(augmented.rref()[1]))
    if ranks["coefficient_rank"] == ranks["augmented_rank"]:
        return dict(report, **ranks, status="consistent_selected_equations")
    for vector in matrix.transpose().nullspace(divide_last=True).to_list():
        if sum((v * c for v, c in zip(vector, b)), Q.K.zero):
            weights = [Q.mul({0: v}, scale) for v, scale in zip(vector, inverse_scales)]
            combined = {}
            for row, weight in zip(rows, weights):
                for m, c in row.items():
                    combined[m] = Q.add(combined.get(m, {}), Q.mul(weight, c))
            combined = {m: c for m, c in combined.items() if c}
            if set(combined) != {()}:
                raise ValueError("derived weights did not eliminate every unknown")
            residual = combined[()]
            Q.nonzero_monomial(residual)
            mask, c = next(iter(residual.items()))
            return dict(report, **ranks, status="fixed_partial_F_inconsistent",
                        weights=[encode(Q, w) for w in weights],
                        residual=encode(Q, residual),
                        squared_norm=Q.enc(c * Q.conjugate(c) * Q.square(mask)))
    raise ValueError("rank disagreement without a derived inconsistency witness")


def construct(parameters):
    from autotqft_method_kit import pentagon
    with open("partial.json", encoding="utf-8") as stream:
        data = json.load(stream)
    return analyze(data, tools=pentagon(), radical_type=Radicals)
