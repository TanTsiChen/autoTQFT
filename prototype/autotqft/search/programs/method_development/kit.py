"""Helper module a generated method may import inside the confined execution.

The worker embeds this file's text into every method program as the module
``autotqft_method_kit``; nothing from the repository is importable there.
The helpers only produce canonical exact literals and assemble a ``spec@v3``
document.  They decide nothing: the qualified exact verifier recomputes every
pentagon and hexagon equation on the emitted presentation, and this module's
completeness check is a convenience mirror of the worker-side diagnostic.
"""

import math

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


def fkey(a, b, c, d, e, f):
    """Key of the F coordinate F^{abc}_d from ((a b) c) with e in a*b to (a (b c)) with f in b*c."""
    return "|".join((a, b, c, d, e, f))


def rkey(a, b, c):
    """Key of the R coordinate: eigenvalue of the braiding a*b -> b*a in the channel c."""
    return "|".join((a, b, c))


def coordinate_universe(labels, unit, fusion):
    """The F and R keys a complete scalar presentation must carry (unit legs excluded).

    ``fusion`` is the list of ``[a, b, c, 1]`` rows with nonzero multiplicity.
    """
    products = {}
    for a, b, c, value in fusion:
        if value > 0:
            products.setdefault((a, b), set()).add(c)
    nonunit = [label for label in labels if label != unit]
    f_keys = set()
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                for e in products.get((a, b), ()):
                    for f in products.get((b, c), ()):
                        for d in products.get((e, c), set()) & products.get((a, f), set()):
                            f_keys.add(fkey(a, b, c, d, e, f))
    r_keys = {rkey(a, b, c) for a in nonunit for b in nonunit for c in products.get((a, b), ())}
    return {"F": sorted(f_keys), "R": sorted(r_keys)}


def presentation(labels, unit, fusion, F, R, ring="generated", cat="generated"):
    """Assemble one ``spec@v3`` scalar braided presentation and check its key sets.

    ``F`` and ``R`` map keys (see ``fkey``/``rkey``) to exact literals; every
    key of ``coordinate_universe`` must be present and no other key may
    appear.  Missing or extra keys raise ``ValueError`` naming them.
    """
    labels = [str(label) for label in labels]
    if len(set(labels)) != len(labels) or unit not in labels or any("|" in label for label in labels):
        raise ValueError("labels must be distinct strings without '|' and contain the unit")
    rows = []
    seen = set()
    for row in fusion:
        a, b, c, value = row
        if (a, b, c) in seen:
            raise ValueError("fusion row repeated: %s" % ((a, b, c),))
        seen.add((a, b, c))
        if value not in (0, 1):
            raise ValueError("this presentation profile is multiplicity-free: N must be 0 or 1")
        if value == 1:
            rows.append([str(a), str(b), str(c), 1])
    universe = coordinate_universe(labels, unit, rows)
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
    return {"schema": "spec@v3", "indexing": "scalar@v1", "ring": str(ring), "cat": str(cat),
            "labels": labels, "unit": unit, "N": rows,
            "F": {key: F[key] for key in universe["F"]}, "R": {key: R[key] for key in universe["R"]},
            "unrecognised": [], "multiplicity_free": True}
