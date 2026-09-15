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


def _binary_widths(dimensions):
    if any(type(d) is not int or d < 1 or d & (d-1) for d in dimensions):
        raise ReferenceUnavailable("Binary Pauli coordinates require power-of-two local dimensions.")
    return [d.bit_length()-1 for d in dimensions]


def _binary_pauli_factor(matrix):
    """Prove equality to one scalar Pauli word in the complete local basis.

    A Pauli word has one XOR permutation and a binary character of columns.
    Check every matrix entry; no local states or small entries are discarded.
    Bit zero here is the least significant bit of the local basis index.
    """
    dimension = matrix.rows
    width = _binary_widths([dimension])[0]
    if matrix.cols != dimension:
        raise ReferenceUnavailable("Pauli coordinates require square local factors.")
    rows = [row for row in range(dimension) if matrix[row,0] != 0]
    if len(rows) != 1:
        raise ReferenceUnavailable("Count bound requires scalar Pauli tensor factors.")
    x, z = rows[0], 0
    amplitude = matrix[x,0]
    for bit in range(width):
        column = 1 << bit
        sign = sp.simplify(matrix[x ^ column,column] / amplitude)
        if sign == -1:
            z |= column
        elif sign != 1:
            raise ReferenceUnavailable("Local factor is not a scalar Pauli word.")
    for column in range(dimension):
        entry = amplitude * (-1 if (z & column).bit_count() % 2 else 1)
        for row in range(dimension):
            if sp.simplify(matrix[row,column] - (entry if row == (x ^ column) else 0)) != 0:
                raise ReferenceUnavailable("Local factor is not a scalar Pauli word.")
    return x, z, sp.simplify(amplitude / sp.I**((x & z).bit_count()))


def rational_pauli_terms(products, *, dimensions=None):
    """Complete exact Hermitian Pauli sum; bit i labels tensor factor i."""
    matrices = ((0, 0, sp.eye(2)), (1, 0, sp.Matrix([[0, 1], [1, 0]])),
                (0, 1, sp.diag(1, -1)), (1, 1, sp.Matrix([[0, -sp.I], [sp.I, 0]])))
    widths = _binary_widths(dimensions) if dimensions is not None else None
    offsets = [sum(widths[:i]) for i in range(len(widths))] if widths is not None else None
    cache, terms = {}, Counter()
    for factors, coefficient in products.items():
        x, z = 0, 0
        for axis, matrix in factors:
            if widths is not None:
                if not 0 <= axis < len(widths) or matrix.shape != (dimensions[axis],)*2:
                    raise ReferenceUnavailable("Local Pauli coordinates do not match the physical dimensions.")
                if matrix not in cache:
                    cache[matrix] = _binary_pauli_factor(matrix)
                px, pz, scale = cache[matrix]
                coefficient *= scale
                # Original tensor-factor order, then most-significant local
                # basis bit first, preserves the complete product basis.
                for bit in range(widths[axis]):
                    shift = widths[axis]-1-bit
                    x |= ((px >> shift) & 1) << (offsets[axis]+bit)
                    z |= ((pz >> shift) & 1) << (offsets[axis]+bit)
                continue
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
                    reference_coefficient_floor=None, pauli_backend="python", native_seconds=30):
    """Count isolated low prefixes for a deterministic commuting reference.

    The greedy reference is an allocation choice, not a claim of optimality.
    An optional exact coefficient floor selects a coarser reference. Every
    unselected physical term remains in the rigorous perturbation norm bound.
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
    if reference_coefficient_floor is not None and (
            type(reference_coefficient_floor) not in (int, Fraction) or reference_coefficient_floor < 0):
        raise ValueError("A reference coefficient floor must be a nonnegative exact rational.")
    started = time.monotonic()
    result = {"method": "commuting_pauli_reference_and_exact_norm_bound", "status": "unavailable",
              "max_sectors": max_sectors, "requested_count": requested_count, "intervals": [],
              "counted_sectors": 0, "eigensolver_data_consumed": False,
              "scope": "named finite energy intervals only; no exact GSD, bulk gap or phase inference"}
    if reference_coefficient_floor is not None:
        result["reference_coefficient_floor"] = _rational(Fraction(reference_coefficient_floor))
    _emit(observer, "count_start", max_sectors=max_sectors)
    try:
        model, products = exact_local_products(prepare_numerical_input(document), memory_bytes=memory_bytes,
                                               observer=observer)
        if requested_count > model.dimension:
            raise ValueError("Requested count exceeds the complete physical dimension.")
        dimensions = [model.spaces[s].dimension for s in model.assignment]
        widths = _binary_widths(dimensions)
        binary = any(d != 2 for d in dimensions)
        terms = rational_pauli_terms(products, dimensions=dimensions if binary else None)
        if binary:
            result['pauli_coordinates'] = {'physical_factor_dimensions': dimensions,
                'binary_factor_widths': widths, 'local_basis_bit_order': 'most_significant_first',
                'physical_dimension_preserved': math.prod(dimensions) == 1 << sum(widths)}
        reference, remainder = {}, {}
        for key, coefficient in sorted(terms.items(), key=lambda item: (-abs(item[1]), item[0])):
            eligible = reference_coefficient_floor is None or abs(coefficient) >= reference_coefficient_floor
            destination = reference if eligible and all(_commutes(key, other) for other in reference) else remainder
            destination[key] = coefficient
        n = sum(widths)
        if pauli_backend == "julia":
            ordered = list(reference.items())
            native = native_reference({"qubits": n, "max_sectors": str(max_sectors),
                "paulis": [[str(x), str(z)] for (x, z), _ in ordered]},
                seconds=native_seconds, memory_bytes=memory_bytes, observer=observer)
            result["native_execution"] = native["execution"]
            if native["status"] == "resource_limit" and "reference_rank_lower_bound" in native:
                result.update(reference_rank_lower_bound=native["reference_rank_lower_bound"],
                              total_sectors_lower_bound=int(native["total_sectors_lower_bound"]))
                raise ReferenceUnavailable("Complete commuting-reference character count exceeds its allocation.")
            if native["status"] != "complete":
                raise ReferenceUnavailable("Julia Pauli reference did not complete: " + native["status"])
            if native["remainder"] or [r["term"] for r in native["reference"]] != list(range(len(ordered))):
                raise ValueError("Julia changed the selected complete commuting reference.")
            characters = [(int(row["mask"]), ordered[row["term"]][1]*row["sign"]) for row in native["reference"]]
            rank = native["rank"]
        else:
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


def isolated_reference_block(document, *, memory_bytes, max_sectors,
                             reference_coefficient_floor, observer=None):
    """Exactly restrict H to a proved isolated lowest invariant reference band.

    This optional reduction requires every selected reference Pauli to commute
    with every physical term, one lowest reference character, and a positive
    full-H exterior bound from complete character counting. Otherwise it
    declines. No sampled flux sector or energy-minimizing guess is accepted.
    Clifford coordinates describe an isometry, not physical onsite operators;
    reduced vectors cannot enter original-space observable readers untransported.
    """
    from autotqft.realization.pauli_reference import diagonalizing_circuit, conjugate
    if type(reference_coefficient_floor) not in (int, Fraction) or reference_coefficient_floor < 0:
        raise ValueError('The invariant-block reference requires a nonnegative exact coefficient floor.')
    evidence = interval_counts(document, memory_bytes=memory_bytes, max_sectors=max_sectors,
        requested_count=1, reference_coefficient_floor=reference_coefficient_floor, observer=observer)
    result = {'status': 'unavailable', 'method': 'isolated_invariant_commuting_reference_block',
        'count_evidence': evidence,
        'scope': 'all lowest-band states through an exact Clifford isometry; no band-internal gap, GSD or phase conclusion'}
    try:
        if not evidence['intervals']:
            raise ReferenceUnavailable('No isolated lowest reference band is proved.')
        band = evidence['intervals'][0]
        if band['count'] != evidence['reference_ground_multiplicity']:
            raise ReferenceUnavailable('The isolated interval contains multiple reference energy bands.')
        model, products = exact_local_products(prepare_numerical_input(document), memory_bytes=memory_bytes,
                                               observer=observer)
        dimensions = [model.spaces[s].dimension for s in model.assignment]
        n = sum(_binary_widths(dimensions))
        terms = rational_pauli_terms(products, dimensions=dimensions)
        reference = {p: c for p, c in terms.items() if abs(c) >= reference_coefficient_floor}
        if any(not _commutes(a, b) for a in reference for b in terms):
            raise ReferenceUnavailable('A reference term does not commute with every physical term.')
        generators, pivots = [], {}
        for pauli in sorted(reference):
            vector = pauli[0] | (pauli[1] << n)
            for pivot in sorted(pivots, reverse=True):
                if vector & (1 << pivot):
                    vector ^= pivots[pivot]
            if vector:
                pivots[vector.bit_length()-1] = vector
                generators.append(pauli)
        rank = len(generators)
        if rank != evidence['reference_rank'] or band['count'] != 1 << (n-rank):
            raise ReferenceUnavailable('The lowest reference band is not one complete character block.')
        circuit = diagonalizing_circuit(generators, n)
        transformed, transformed_reference = Counter(), Counter()
        fixed_mask = (1 << rank)-1
        for original, coefficient in terms.items():
            pauli = original
            for gate in circuit:
                pauli, sign = conjugate(pauli, gate)
                coefficient *= sign
            if pauli[0] & fixed_mask:
                raise ValueError('A physical term changes the proved invariant block label.')
            transformed[pauli] += coefficient
            if original in reference:
                if pauli[0] or pauli[1] >> rank:
                    raise ValueError('Reference Clifford coordinates have a non-scalar block action.')
                transformed_reference[pauli] += coefficient
        ground, chosen, multiplicity = None, None, 0
        for character in range(1 << rank):
            energy = sum((c * (-1 if (p[1] & character).bit_count() % 2 else 1)
                          for p, c in transformed_reference.items()), Fraction())
            if ground is None or energy < ground:
                ground, chosen, multiplicity = energy, character, 1
            elif energy == ground:
                multiplicity += 1
        if multiplicity != 1 or _rational(ground) != evidence['reference_low_bands'][0]['energy']:
            raise ValueError('Complete reference counting and the transformed lowest block disagree.')
        reduced = Counter()
        for (x, z), coefficient in transformed.items():
            coefficient *= -1 if (z & chosen).bit_count() % 2 else 1
            reduced[x >> rank, z >> rank] += coefficient
        result.update(status='isolated_invariant_block', physical_dimension=model.dimension,
            physical_factor_dimensions=dimensions, binary_qubits=n, rank=rank,
            block_qubits=n-rank, block_dimension=1 << (n-rank),
            checked_commutators=len(reference)*len(terms), checked_characters=1 << rank,
            circuit=[list(g) for g in circuit], character=chosen,
            character_convention='bit i is the fixed Z eigenvalue sign (-1)**bit on transformed factor i',
            terms=[{'x': x, 'z': z, 'coefficient': _rational(c)}
                   for (x, z), c in sorted(reduced.items()) if c],
            outside_lower_bound=band['outside_lower_bound'],
            band_gap_lower_bound=band['gap_lower_bound'],
            isometry='inverse Clifford circuit applied to |fixed character> tensor |block state>')
    except ReferenceUnavailable as exc:
        result['reason'] = str(exc)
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


def native_reference(request, *, seconds, memory_bytes, observer=None):
    """Selected signed Pauli-character kernel; not a general symbolic solver."""
    import json
    from pathlib import Path
    from autotqft.backends.julia_process import isolated_julia

    root = Path(__file__).resolve().parents[2] / "jl"
    execution, files = isolated_julia((root / "pauli_reference_driver.jl").read_bytes(),
        {"src/PauliAlgebra.jl": (root / "src/PauliAlgebra.jl").read_bytes(),
         "request.json": json.dumps(request, sort_keys=True, allow_nan=False).encode()},
        ["result.json"], seconds=seconds, memory_bytes=memory_bytes, observer=observer)
    if execution["status"] != "completed":
        return {"status": execution["status"], "execution": execution}
    try:
        result = json.loads(files["output-result.json"])
        if not isinstance(result, dict) or not isinstance(result.get("status"), str):
            raise ValueError("Missing native result status.")
    except (ValueError, UnicodeError, KeyError):
        return {"status": "implementation_failure", "execution": execution}
    return {**result, "execution": execution}
