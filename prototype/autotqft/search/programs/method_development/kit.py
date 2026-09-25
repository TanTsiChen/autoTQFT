"""Helper module a generated method may import inside the confined execution.

The worker embeds this file's text into every method program as the module
``autotqft_method_kit``; nothing from the repository is importable there.
The helpers only produce canonical exact literals and assemble a ``spec@v3``
document. They decide nothing: every emitted presentation still crosses the
qualified independent verification boundary. Coordinate completeness is a
convenience check, not a coherence proof or a solution to missing data.
"""

import math
from itertools import product
from operator import index

ROOT_ORDER = "real_imag_lex_exact@v1"


def rational(numerator, denominator=1):
    """Canonical exact rational literal ``{"rat": [p, q]}`` with q > 0 and gcd 1."""
    if type(numerator) is not int or type(denominator) is not int or denominator == 0:
        raise ValueError("rational literal needs integer numerator and nonzero integer denominator")
    if denominator < 0:
        numerator, denominator = -numerator, -denominator
    g = math.gcd(abs(numerator), denominator)
    return {"rat": [numerator // g, denominator // g]}


def integer(value):
    return rational(value, 1)


def _cyclotomic_coefficients(order):
    """Ascending integer coefficients of the order-th cyclotomic polynomial."""
    import sympy
    x = sympy.Symbol("x")
    polynomial = sympy.Poly(sympy.cyclotomic_poly(order, x), x)
    coefficients = [int(c) for c in reversed(polynomial.all_coeffs())]
    return coefficients


def root_of_unity(order, exponent):
    """Canonical exact literal for exp(2*pi*i*exponent/order).

    The value is reduced to its primitive order first.  Orders 1 and 2 give
    rational literals; otherwise the literal is the primitive cyclotomic
    polynomial with the root index of the verifier's canonical root order
    (increasing real part, then increasing imaginary part).
    """
    if type(order) is not int or type(exponent) is not int or order < 1:
        raise ValueError("root_of_unity needs a positive integer order and an integer exponent")
    exponent %= order
    g = math.gcd(exponent, order)
    order, exponent = order // g, exponent // g
    if order == 1:
        return rational(1)
    if order == 2:
        return rational(-1)
    primitive = sorted((e for e in range(order) if math.gcd(e, order) == 1),
                       key=lambda e: (-min(e, order - e), 0 if 2 * e > order else 1))
    return {"coeffs": _cyclotomic_coefficients(order), "root_order": ROOT_ORDER,
            "root_index": primitive.index(exponent) + 1}


def _key(labels, indices, arity):
    if indices and (len(indices) != arity or any(isinstance(i, bool) for i in indices)):
        raise ValueError("matrix coordinates require %d positive integer indices" % arity)
    try:
        indices = tuple(index(i) for i in indices)
    except TypeError:
        raise ValueError("matrix coordinates require %d positive integer indices" % arity) from None
    if any(i < 1 for i in indices):
        raise ValueError("matrix coordinates require %d positive integer indices" % arity)
    return "|".join((*labels, *map(str, indices)))


def fkey(a, b, c, d, e, f, *indices):
    """F source row (e,alpha,beta), target column (f,gamma,delta).

    Supply all four multiplicity indices for matrix indexing, none for scalar.
    """
    return _key((a, b, c, d, e, f), indices, 4)


def rkey(a, b, c, *indices):
    """R source row alpha in a*b, target column beta in b*a, both in c.

    Supply both multiplicity indices for matrix indexing, none for scalar.
    """
    return _key((a, b, c), indices, 2)


def coordinate_universe(labels, unit, fusion, *, indexing="scalar@v1", braided=True):
    """Complete F and optionally R keys, with unit identities implicit.

    This enumerates coordinates only. It does not solve coherence, check ring
    axioms or assert the existence of any category/braiding. Matrix blocks
    include every multiplicity coordinate, including those whose value is zero.
    """
    if indexing not in ("scalar@v1", "multiplicity@v2") or type(braided) is not bool:
        raise ValueError("select scalar@v1 or multiplicity@v2 and an explicit braided boolean")
    matrix = indexing == "multiplicity@v2"
    products = {}
    for a, b, c, value in fusion:
        if type(value) is not int or value < 0 or (not matrix and value > 1):
            raise ValueError("fusion multiplicities must be nonnegative integers; scalar indexing requires N <= 1")
        if value:
            products.setdefault((a, b), {})[c] = value
    nonunit = [label for label in labels if label != unit]
    f_keys = []
    for a, b, c in product(nonunit, repeat=3):
        for e, nab in products.get((a, b), {}).items():
            for f, nbc in products.get((b, c), {}).items():
                for d, nec in products.get((e, c), {}).items():
                    naf = products.get((a, f), {}).get(d, 0)
                    if not naf:
                        continue
                    indices = product(*(range(1, n + 1) for n in (nab, nec, nbc, naf))) if matrix else [()]
                    f_keys.extend(fkey(a, b, c, d, e, f, *i) for i in indices)
    r_keys = []
    if braided:
        for a, b in product(nonunit, repeat=2):
            for c, nab in products.get((a, b), {}).items():
                nba = products.get((b, a), {}).get(c, 0)
                indices = product(range(1, nab + 1), range(1, nba + 1)) if matrix else [()]
                r_keys.extend(rkey(a, b, c, *i) for i in indices)
    return {"F": sorted(f_keys), "R": sorted(r_keys)}


def presentation(labels, unit, fusion, F, R=None, ring="generated", cat="generated", *, indexing="scalar@v1"):
    """Assemble complete scalar/matrix spec@v3 data; R=None selects N/F only.

    Keys must match coordinate_universe exactly. This convenience check grants
    no category validity: every output still needs the independent verifier.
    Unit-leg blocks are implicit identities and must not be supplied here.
    """
    labels = [str(label) for label in labels]
    if len(set(labels)) != len(labels) or unit not in labels or any("|" in label for label in labels):
        raise ValueError("labels must be distinct strings without '|' and contain the unit")
    fusion = [[str(a), str(b), str(c), n] for a, b, c, n in fusion]
    universe = coordinate_universe(labels, unit, fusion, indexing=indexing, braided=R is not None)
    rows = []
    seen = set()
    for a, b, c, value in fusion:
        if (a, b, c) in seen:
            raise ValueError("fusion row repeated: %s" % ((a, b, c),))
        if any(x not in labels for x in (a, b, c)):
            raise ValueError("fusion row uses an unknown label")
        seen.add((a, b, c))
        if value:
            rows.append([a, b, c, value])
    R = {} if R is None else R
    problems = []
    for name, table, expected in (("F", F, universe["F"]), ("R", R, universe["R"])):
        missing = sorted(set(expected) - set(table))
        extra = sorted(set(table) - set(expected))
        if missing:
            problems.append("%s missing %d keys, e.g. %s" % (name, len(missing), missing[:6]))
        if extra:
            problems.append("%s has %d unexpected keys (unit legs and forbidden channels are implicit), e.g. %s" % (name, len(extra), extra[:6]))
    if problems:
        raise ValueError("; ".join(problems))
    return {"schema": "spec@v3", "indexing": indexing, "ring": str(ring), "cat": str(cat),
            "labels": labels, "unit": unit, "N": rows,
            "F": {key: F[key] for key in universe["F"]}, "R": {key: R[key] for key in universe["R"]},
            "unrecognised": [], "multiplicity_free": all(row[3] <= 1 for row in rows)}
