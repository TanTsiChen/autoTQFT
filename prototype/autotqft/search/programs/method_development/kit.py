"""Helper module a generated method may import inside the confined execution.

The worker embeds this file's text into every method program as the module
``autotqft_method_kit``; nothing from the repository is importable there.
The helpers produce exact literals, optionally enumerate coordinates, load
shared exact algebra and tensor-basis mathematics, and assemble ``spec@v3`` data.
Complete accounting belongs to the worker's shared
intake; coherence belongs to the exact verifier. Neither is a helper verdict.
"""

import math
from itertools import product
from operator import index

ROOT_ORDER = "real_imag_lex_exact@v1"


def _math_module(name, source):
    import types
    module = types.ModuleType(name)
    exec(compile(source, name + ".py", "exec"), module.__dict__)
    return module


def exact_algebraic():
    """Load frozen exact scalar codecs and number-field arithmetic (SymPy).

    decode(literal) preserves its canonical root embedding; serialize(value,
    field=K) encodes a SymPy expression or an element of the supplied exact
    domain. Field(generators) builds a common number field; its .K is the
    domain. LiteralDecoder(generator) reads selected shared-field power
    coordinates without expanding a complete category or historical chart. The
    tools supply mathematics, not category or identity verdicts.
    No current checkout is consulted, including when reusing an older method.
    """
    return _math_module("autotqft_exact_algebraic", _EXACT_ALGEBRAIC_SOURCE)


def tensor_basis():
    """Load the frozen exact tensor-basis mathematics for this method version.

    Returns reynolds_basis, recouple, basis_change, kronecker and column.
    SymPy is loaded only on request. The worker embeds its shared source in
    this helper; no checkout is read inside confinement or during later reuse.
    These functions generate candidate data, never verification evidence.
    """
    return _math_module("autotqft_tensor_basis", _TENSOR_BASIS_SOURCE)


def pentagon():
    """Load frozen coefficient-independent matrix-pentagon research tools.

    pentagon_coordinates selects whole boundary path sets; pentagon_terms
    returns their full signed contractions as F keys. Supply exact values or
    symbolic unknowns yourself. No solver, category verdict or checkout access.
    """
    return _math_module("autotqft_pentagon", _PENTAGON_SOURCE)


def hexagon():
    """Load frozen selected matrix-hexagon coordinates and signed products.

    Both orientations retain every multiplicity channel. R_inverse denotes
    inverse matrix entries, not reciprocals. The method supplies arithmetic,
    unknowns and inverse constraints; complete outputs still need verification.
    """
    return _math_module("autotqft_hexagon", _HEXAGON_SOURCE)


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


def presentation(labels, unit, fusion, F, R=None, ring="generated", cat="generated", *,
                 indexing="scalar@v1", coefficient_field=None):
    """Assemble supplied scalar/matrix data; R=None selects N/F only.

    Preserve all supplied entries, including explicit zero and unit entries.
    Do not enumerate a second coordinate universe or hide malformed data:
    the shared intake owns completeness diagnostics and the verifier owns
    every mathematical predicate. This function grants neither claim.
    """
    labels = [str(label) for label in labels]
    rows = [[str(a), str(b), str(c), n] for a, b, c, n in fusion]
    result = {"schema": "spec@v3", "indexing": indexing, "ring": str(ring), "cat": str(cat),
            "labels": labels, "unit": unit, "N": rows,
            "F": dict(F), "R": {} if R is None else dict(R),
            "unrecognised": [], "multiplicity_free": all(type(row[3]) is int and 0 <= row[3] <= 1 for row in rows)}
    if coefficient_field is not None:
        result["coefficient_field"] = coefficient_field
    return result
