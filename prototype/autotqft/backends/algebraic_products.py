"""Bulk exact coefficient products for untrusted category construction.

Rationals and phases of order dividing 48 stay in Python. Other products reuse
the existing QQBar codec; no new field representation or category verdict is added.
The small process-local cache contains coefficient literals, not completed
categories, verifier state or resumable work.
"""

from fractions import Fraction
import functools
import math
from pathlib import Path
import sys

from autotqft.backends import julia_process as JULIA
from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as ENVIRONMENT

_REPO = Path(__file__).resolve().parents[3]
SOURCE_FILES = (
    "prototype/autotqft/backends/algebraic_products.py",
    "prototype/jl/algebraic_products.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
)
_FOURTH_ROOTS = (
    {"rat": [1, 1]},
    {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2},
    {"rat": [-1, 1]},
    {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 1},
)
_FOURTH_ROOT_EXPONENTS = {CI.canonical_bytes(v): i for i, v in enumerate(_FOURTH_ROOTS)}


class ExactProductRequiresNative(ValueError):
    """The admitted literals need the native codec; no product was inferred."""


@functools.lru_cache(maxsize=1)
def _cyclotomic_phases():
    """Canonical literals for exp(2*pi*i*k/48), using exact root ordering.

    Primitive roots of order n have minimal polynomial Phi_n. Their real
    parts increase with |n-2*j|; conjugates tie and negative imaginary part
    sorts first. Thus integer comparisons give real_imag_lex_exact@v1,
    without trigonometric approximation or general algebraic root isolation.
    """
    from sympy import cyclotomic_poly
    values = [None] * 48
    values[0], values[24] = {"rat": [1, 1]}, {"rat": [-1, 1]}
    for order in (3, 4, 6, 8, 12, 16, 24, 48):
        coefficients = [int(c) for c in reversed(cyclotomic_poly(order, polys=True).all_coeffs())]
        powers = sorted((j for j in range(1, order) if math.gcd(j, order) == 1),
                        key=lambda j: (abs(order - 2*j), 2*j < order))
        for index, power in enumerate(powers, 1):
            values[power * (48 // order)] = dict(
                coeffs=coefficients, root_order="real_imag_lex_exact@v1", root_index=index)
    return values, {CI.canonical_bytes(value): k for k, value in enumerate(values)}


def _native_products(raw, *, environment=None, deadline=None, new_session=False):
    # Check even cache hits against the caller's original absolute deadline.
    JULIA.remaining_seconds(deadline)
    selected = ENVIRONMENT.scrub_source_blind(environment)
    result = _cached_native_products(raw, tuple(sorted(selected.items())), deadline, new_session)
    JULIA.remaining_seconds(deadline)
    return result


@functools.lru_cache(maxsize=16)
def _cached_native_products(raw, environment_items, deadline, new_session):
    environment = dict(environment_items)
    resolved = JULIA.resolve_configured_julia_process(environment, repo=_REPO, deadline=deadline,
                                                     new_session=new_session)
    with JULIA.staged_julia_inputs({"pairs.json": raw}, prefix="autotqft-products-") as root:
        output = Path(root) / "products.json"
        def observe(line):
            sys.stderr.write(line.decode("utf-8", errors="replace"))
            sys.stderr.flush()
        result = JULIA.capture_process(
            resolved.command(_REPO / "prototype/jl/algebraic_products.jl",
                             Path(root) / "pairs.json", output), repo=_REPO,
            environment=environment, deadline=deadline, observe_stderr_line=observe,
            new_session=new_session)
        if result.returncode != 0 or not output.is_file():
            raise RuntimeError("exact coefficient multiplication did not complete: "
                               + JULIA.process_failure_detail(result.returncode, result.stderr))
        return output.read_bytes()


def multiply(pairs, *, allow_native=True, coefficient_fields=(None, None),
             environment=None, deadline=None, new_session=False):
    """Return exact products, in input order, without approximate root choices.

    Factor literals must already satisfy the complete spec contract. The
    native codec independently rejects malformed nonrational input. Only
    identical input pairs share a multiplication; every output slot remains.
    Completed-result views may disable native execution; unsupported products
    then raise ExactProductRequiresNative instead of returning partial data.
    Native work stays in the caller's group by default, as in constructors.
    """
    JULIA.remaining_seconds(deadline)
    pairs = list(pairs)
    if len(coefficient_fields) != 2:
        raise ValueError("coefficient products need the two input field contexts")
    if any(g is not None for g in coefficient_fields):
        from autotqft.backends import scalar_alphabets as ALPHABETS, exact_algebraic as EXACT
        if any(type(pair) not in (tuple, list) or len(pair) != 2 for pair in pairs):
            raise ValueError("an exact product needs two coefficient literals")
        decoded = [ALPHABETS.scalar_field_values((pair[i] for pair in pairs), generator=g)
                   for i,g in enumerate(coefficient_fields)]
        if all(values is not None for values in decoded):
            encoded = {}
            products = []
            for pair in pairs:
                value = decoded[0][CI.canonical_json(pair[0])] * decoded[1][CI.canonical_json(pair[1])]
                if value not in encoded:
                    encoded[value] = EXACT.serialize(value)
                products.append(CI.loads_source_json(CI.source_bytes(encoded[value]), "coefficient product"))
            return products
        if not allow_native:
            raise ExactProductRequiresNative("field-coordinate products require the native coefficient codec")
        result = CI.loads_exact_json(_native_products(CI.canonical_bytes(dict(
            pairs=pairs, coefficient_fields=coefficient_fields)),
            environment=environment, deadline=deadline, new_session=new_session).decode("utf-8"))
        if type(result) is not list or len(result) != len(pairs):
            raise ValueError("exact coefficient multiplication lost output slots")
        return result
    keys = [CI.canonical_bytes(pair) for pair in pairs]
    products, pending = {}, {}
    for key, pair in zip(keys, pairs):
        if type(pair) not in (tuple, list) or len(pair) != 2:
            raise ValueError("an exact product needs two coefficient literals")
        if key in products or key in pending:
            continue
        if all(type(v) is dict and set(v) == {"rat"} for v in pair):
            value = Fraction(*pair[0]["rat"]) * Fraction(*pair[1]["rat"])
            products[key] = {"rat": [value.numerator, value.denominator]}
        elif all(CI.canonical_bytes(v) in _FOURTH_ROOT_EXPONENTS for v in pair):
            # Exact i^a i^b = i^(a+b); no approximate root choice or CAS call.
            exponent = sum(_FOURTH_ROOT_EXPONENTS[CI.canonical_bytes(v)] for v in pair) % 4
            products[key] = _FOURTH_ROOTS[exponent]
        else:
            phases, exponents = _cyclotomic_phases()
            powers = [exponents.get(CI.canonical_bytes(v)) for v in pair]
            if all(power is not None for power in powers):
                products[key] = phases[sum(powers) % 48]
            else:
                pending[key] = pair
    if pending:
        if not allow_native:
            raise ExactProductRequiresNative("exact products require the native coefficient codec")
        result = CI.loads_exact_json(_native_products(CI.canonical_bytes(list(pending.values())),
            environment=environment, deadline=deadline, new_session=new_session).decode("utf-8"))
        if type(result) is not list or len(result) != len(pending):
            raise ValueError("exact coefficient multiplication lost output slots")
        products.update(zip(pending, result))
    # Do not alias mutable coefficient dictionaries between coordinates.
    return [CI.loads_exact_json(CI.canonical_json(products[key])) for key in keys]


def sum_products(sums, *, allow_native=True, coefficient_fields=(None, None),
                 environment=None, deadline=None, new_session=False):
    """Exact finite sums of two-factor products, retaining every output slot.

    Matrix monodromy needs addition as well as scalar multiplication. Arbitrary
    algebraic coefficients use the existing QQBar codec when native work is allowed;
    read-only bounded-field consumers retain an explicit capability nonresult.
    """
    from autotqft.backends import exact_algebraic as EXACT
    JULIA.remaining_seconds(deadline)
    sums = [list(terms) for terms in sums]
    if len(coefficient_fields) != 2:
        raise ValueError("two coefficient field contexts required")
    for terms in sums:
        for pair in terms:
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise ValueError("each product needs two exact literals")
            for value, generator in zip(pair, coefficient_fields):
                EXACT.validate_literal(value, generator=generator)
    if all(set(value) == {"rat"} for terms in sums for pair in terms for value in pair):
        values = [sum((Fraction(*a["rat"])*Fraction(*b["rat"]) for a, b in terms), Fraction(0))
                  for terms in sums]
        return [{"rat": [v.numerator, v.denominator]} for v in values]
    if not allow_native:
        raise ExactProductRequiresNative("algebraic sums require the native exact coefficient codec")
    result = CI.loads_exact_json(_native_products(CI.canonical_bytes(dict(
        sums=sums, coefficient_fields=coefficient_fields)),
        environment=environment, deadline=deadline, new_session=new_session).decode("utf-8"))
    if not isinstance(result, list) or len(result) != len(sums):
        raise ValueError("exact coefficient summation lost output slots")
    for value in result:
        EXACT.validate_literal(value)
    return result
