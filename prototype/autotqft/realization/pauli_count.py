"""Exact interval counts from a complete commuting Pauli reference and norm bound.

This is independent of Ritz vectors and eigensolver convergence. It shares the
qualified physical tensor compiler. All reference characters are counted, or
the calculation returns unavailable. Bounds that overlap remain inconclusive.
No symmetry sector is removed from the physical Hilbert space.
"""

from collections import Counter
from fractions import Fraction
import math
import time

import sympy as sp

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.matrix_free import exact_local_products, RUNTIME_ALLOWANCE_BYTES
from autotqft.realization.numerical_input import prepare_numerical_input


def _emit(observer, phase, **values):
    if observer is not None:
        try:
            observer({"phase": phase, **values})
        except Exception:
            pass


def _rational(value):
    return {"rational": [value.numerator, value.denominator]}


def _product(a, b):
    """Product of canonical Hermitian Paulis, retaining its power of i."""
    x, z = a[0] ^ b[0], a[1] ^ b[1]
    phase = ((a[0] & a[1]).bit_count() + (b[0] & b[1]).bit_count()
             + 2 * (a[1] & b[0]).bit_count() - (x & z).bit_count()) % 4
    return (x, z), phase


def _commutes(a, b):
    return ((a[0] & b[1]).bit_count() + (a[1] & b[0]).bit_count()) % 2 == 0


def _paulis(products):
    matrices = ((0, 0, sp.eye(2)), (1, 0, sp.Matrix([[0, 1], [1, 0]])),
                (0, 1, sp.diag(1, -1)), (1, 1, sp.Matrix([[0, -sp.I], [sp.I, 0]])))
    terms = Counter()
    for factors, coefficient in products.items():
        x, z = 0, 0
        for axis, matrix in factors:
            for px, pz, pauli in matrices:
                scale = sp.simplify(sp.trace(pauli.H * matrix) / 2)
                if scale != 0 and matrix == scale * pauli:
                    coefficient *= scale
                    x |= px << axis
                    z |= pz << axis
                    break
            else:
                raise ReferenceUnavailable("Count bound requires scalar Pauli tensor factors.")
        coefficient = sp.simplify(coefficient)
        if coefficient.is_Rational is not True:
            raise ReferenceUnavailable("Count bound requires real rational Pauli coefficients.")
        terms[x, z] += Fraction(int(sp.numer(coefficient)), int(sp.denom(coefficient)))
    return {key: value for key, value in terms.items() if value}


def interval_counts(document, *, memory_bytes, max_sectors, requested_count, observer=None,
                    pauli_backend="python", native_seconds=30):
    """Count isolated low prefixes for a deterministic commuting reference.

    The greedy reference is an allocation choice, not a claim of optimality.
    A nonpositive bound does not prove that the physical gap is closed.
    The Python implementation remains the supported baseline. Selecting Julia
    explicitly exercises the shared symbolic kernel during qualification; it
    never changes the default numerical runtime or silently falls back.
    """
    if pauli_backend not in ("python", "julia"):
        raise ValueError("Select the python baseline or julia Pauli backend.")
    for name, value in (("max_sectors", max_sectors), ("requested_count", requested_count)):
        if type(value) is not int or value < 1:
            raise ValueError(name + " must be a positive integer.")
    if type(memory_bytes) is not int or memory_bytes <= RUNTIME_ALLOWANCE_BYTES:
        raise ValueError("Counting requires a positive workspace allocation above runtime overhead.")
    started = time.monotonic()
    result = {"method": "commuting_pauli_reference_and_exact_norm_bound", "status": "unavailable",
              "max_sectors": max_sectors, "requested_count": requested_count, "intervals": [],
              "counted_sectors": 0, "eigensolver_data_consumed": False,
              "scope": "named finite energy intervals only; no exact GSD, bulk gap or phase inference"}
    _emit(observer, "count_start", max_sectors=max_sectors)
    try:
        model, products = exact_local_products(prepare_numerical_input(document), memory_bytes=memory_bytes,
                                               observer=observer)
        if requested_count > model.dimension:
            raise ValueError("Requested count exceeds the complete physical dimension.")
        if any(model.spaces[s].dimension != 2 for s in model.assignment):
            raise ReferenceUnavailable("Pauli count bound requires a complete qubit product space.")
        terms = _paulis(products)
        n = len(model.assignment)
        reference, remainder = {}, {}
        ordered = sorted(terms.items(), key=lambda item: (-abs(item[1]), item[0]))
        if pauli_backend == "julia":
            from autotqft.backends.symbolic import pauli_reference
            native, _ = pauli_reference({"qubits": n, "max_sectors": str(max_sectors),
                "paulis": [[str(x), str(z)] for (x, z), _ in ordered]},
                seconds=native_seconds, memory_bytes=memory_bytes, observer=observer)
            result["native_execution"] = native["execution"]
            if native["status"] == "resource_limit" and "reference_rank_lower_bound" in native:
                result.update(reference_rank_lower_bound=native["reference_rank_lower_bound"],
                              total_sectors_lower_bound=int(native["total_sectors_lower_bound"]))
                raise ReferenceUnavailable("Complete commuting-reference character count exceeds its allocation.")
            if native["status"] != "complete":
                raise ReferenceUnavailable("Julia Pauli reference did not complete: " + native["status"])
            characters = []
            for row in native["reference"]:
                key, coefficient = ordered[row["term"]]
                reference[key] = coefficient
                characters.append((int(row["mask"]), coefficient * row["sign"]))
            remainder = dict(ordered[j] for j in native["remainder"])
            rank = native["rank"]
        else:
            for key, coefficient in ordered:
                destination = reference if all(_commutes(key, other) for other in reference) else remainder
                destination[key] = coefficient
            rank, characters = _baseline_characters(reference, n, max_sectors, result)
        sectors, multiplicity = 1 << rank, 1 << (n-rank)
        # Budget complete histogram/sort workspace, rather than count a sample.
        estimate = RUNTIME_ALLOWANCE_BYTES + 512 * sectors + 4096 * len(terms)
        result.update(dimension=model.dimension, reference_rank=rank, total_sectors=sectors,
                      sector_multiplicity=multiplicity, estimated_workspace_bytes=estimate,
                      reference_terms=len(reference), perturbation_terms=len(remainder))
        if estimate > memory_bytes:
            raise ReferenceUnavailable("Complete commuting-reference histogram exceeds its workspace allocation.")
        denominator = math.lcm(*(c.denominator for _, c in characters))
        integer_characters = [(mask, int(c * denominator)) for mask, c in characters]
        histogram = Counter()
        # scientific-ref:Gottesman_stabilizer@quant-ph_9705052v1
        # Independent commuting Paulis have all 2**rank characters. Their
        # projectors have trace 2**(n-rank), since only identity has nonzero trace.
        for sector in range(sectors):
            energy = sum(weight * (-1 if (mask & sector).bit_count() % 2 else 1)
                         for mask, weight in integer_characters)
            histogram[energy] += multiplicity
            if (sector + 1) % 4096 == 0 or sector + 1 == sectors:
                _emit(observer, "count_characters", completed=sector+1, total=sectors)
        if sum(histogram.values()) != model.dimension:
            raise ValueError("Commuting-reference count lost physical states.")
        result["counted_sectors"] = sectors
        delta = sum((abs(c) for c in remainder.values()), Fraction())
        result["perturbation_norm_upper_bound"] = _rational(delta)
        bands, count = sorted(histogram), 0
        result["reference_ground_multiplicity"] = histogram[bands[0]]
        result["reference_low_bands"] = []
        for i, energy in enumerate(bands):
            e = Fraction(energy, denominator)
            result["reference_low_bands"].append({"energy": _rational(e), "multiplicity": histogram[energy]})
            count += histogram[energy]
            if i + 1 < len(bands):
                following = Fraction(bands[i+1], denominator)
                lower_edge, upper_edge = e + delta, following - delta
                # scientific-ref:Li_Hermitian_perturbation@LAWN84_1996
                # H0-delta*I <= H <= H0+delta*I fixes this count when the bands separate.
                if lower_edge < upper_edge:
                    result["intervals"].append({"count": count, "threshold": _rational((e+following)/2),
                        "inside_upper_bound": _rational(lower_edge), "outside_lower_bound": _rational(upper_edge),
                        "gap_lower_bound": _rational(upper_edge-lower_edge),
                        "status": "exact_interval_count"})
                if count >= requested_count:
                    break
        result["status"] = "counted_reference"
        result["reason"] = "isolated_intervals_found" if result["intervals"] else "bound_does_not_separate_a_reported_interval"
    except ReferenceUnavailable as exc:
        result["reason"] = str(exc)
    result["seconds"] = time.monotonic() - started
    _emit(observer, "count_return", status=result["status"], counted_sectors=result["counted_sectors"])
    return result


def _baseline_characters(reference, n, max_sectors, result):
    """Preserved Python elimination for the constant-domain qualification baseline."""
    generators, pivots, characters = [], {}, []
    for key, coefficient in reference.items():
        vector, combination = key[0] | (key[1] << n), 0
        for pivot in sorted(pivots, reverse=True):
            if (vector >> pivot) & 1:
                reduced, witness = pivots[pivot]
                vector ^= reduced
                combination ^= witness
        if vector:
            new_generator = 1 << len(generators)
            pivots[vector.bit_length()-1] = vector, combination ^ new_generator
            generators.append(key)
            combination = new_generator
            sectors = 1 << len(generators)
            if sectors > max_sectors:
                result.update(reference_rank_lower_bound=len(generators),
                              total_sectors_lower_bound=sectors)
                raise ReferenceUnavailable("Complete commuting-reference character count exceeds its allocation.")
        product, phase = (0, 0), 0
        for i, generator in enumerate(generators):
            if (combination >> i) & 1:
                product, extra = _product(product, generator)
                phase = (phase + extra) % 4
        if product != key or phase not in (0, 2):
            raise ValueError("Commuting Pauli character reconstruction failed.")
        characters.append((combination, coefficient * (1 if phase == 0 else -1)))
    return len(generators), characters
