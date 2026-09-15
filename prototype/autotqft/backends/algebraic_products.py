"""Bulk exact coefficient products for untrusted category construction.

Rational arithmetic stays in Python. Nonrational products reuse the existing
QQBar value codec; no new field representation or category verdict is added.
The small process-local cache contains coefficient literals, not completed
categories, verifier state or resumable work.
"""

from fractions import Fraction
import functools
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


@functools.lru_cache(maxsize=16)
def _native_products(raw):
    environment = ENVIRONMENT.scrub_source_blind()
    resolved = JULIA.resolve_configured_julia_process(environment, repo=_REPO)
    with JULIA.staged_julia_inputs({"pairs.json": raw}, prefix="autotqft-products-") as root:
        output = Path(root) / "products.json"
        def observe(line):
            sys.stderr.write(line.decode("utf-8", errors="replace"))
            sys.stderr.flush()
        result = JULIA.stream_resolved_julia_process(
            resolved, _REPO / "prototype/jl/algebraic_products.jl",
            Path(root) / "pairs.json", output, repo=_REPO,
            environment=environment, observe_stderr_line=observe)
        if result.returncode != 0 or not output.is_file():
            raise ValueError("exact coefficient multiplication did not complete")
        return output.read_bytes()


def multiply(pairs):
    """Return exact products, in input order, without approximate root choices.

    Factor literals must already satisfy the complete spec contract. The
    native codec independently rejects malformed nonrational input. Only
    identical input pairs share a multiplication; every output slot remains.
    """
    pairs = list(pairs)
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
            pending[key] = pair
    if pending:
        result = CI.loads_exact_json(_native_products(CI.canonical_bytes(list(pending.values()))).decode("utf-8"))
        if type(result) is not list or len(result) != len(pending):
            raise ValueError("exact coefficient multiplication lost output slots")
        products.update(zip(pending, result))
    # Do not alias mutable coefficient dictionaries between coordinates.
    return [CI.loads_exact_json(CI.canonical_json(products[key])) for key in keys]
