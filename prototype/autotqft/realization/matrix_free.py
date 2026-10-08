"""Compile finite lattice operators with common tensor and optional CSR actions.

Graded placements are expanded into even/odd local matrices and parity strings.
Ordered products are multiplied locally, including repeated factors and winding.
Exact tensor identities check Hermiticity before numeric conversion. No product
basis list, symmetry sector, or occupation cutoff is used during compilation.
Optional CSR assembly consumes exactly these compiled products.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from itertools import chain, product
import math
import os
import time

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import LinearOperator
import sympy as sp

from autotqft.lattice.model import interpret
from autotqft.realization.dense_reference import (PhysicalCheckFailed, ReferenceUnavailable,
                                                 check_numeric_hermiticity)
from autotqft.realization.numerical_precision import double_array


RUNTIME_ALLOWANCE_BYTES = 128 * 2**20
# Amortize Python scheduling by input bytes per worker, not a Hilbert-dimension
# cutoff. Matched C/F-layout and 1/2/4-worker controls supply this initial grain.
ROW_TASK_BYTES = 2 * 2**20


def execution_threads():
    """Numerical kernel allocation, shared by sequential action stages."""
    for name in ("AUTOTQFT_EXECUTION_THREADS", "OMP_NUM_THREADS"):
        raw = os.environ.get(name)
        if raw is not None:
            if not raw.isascii() or not raw.isdecimal() or int(raw) < 1:
                raise ValueError("Numerical action requires a positive integer thread allocation.")
            return int(raw)
    count = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count()
    if not count:
        raise ReferenceUnavailable("CPU capacity is unknown; supply an explicit thread allocation.")
    return count


def _emit(observer, phase, **values):
    if observer is not None:
        try:
            observer({"phase": phase, **values})
        except Exception:
            pass


def _canonical_matrix(matrix):
    # Rational entries are already canonical in SymPy. Repeated matrix units,
    # permutations and grading factors need no entrywise simplification.
    rational = all(x.is_Rational for x in matrix)
    if not rational:
        matrix = matrix.applyfunc(sp.simplify)
    pivot = next((x for x in matrix if x != 0), None)
    if pivot is None:
        return sp.Integer(0), matrix
    matrix = sp.ImmutableMatrix(matrix if pivot == 1 else matrix / pivot)
    return pivot, matrix if rational else matrix.applyfunc(sp.simplify)


def _normalizer(dimensions, memory_bytes):
    # Per-call exact memoization, released after this stage. Bound its reserve
    # using the same conservative symbolic-element proxy as compilation; cache
    # eviction only repeats work and never drops a Hamiltonian term.
    from functools import lru_cache
    entry = 2*2048*max(dimensions, default=1)**2
    capacity = 128 if memory_bytes is None else min(128, max(0, memory_bytes-RUNTIME_ALLOWANCE_BYTES)//(32*entry))
    cached = lru_cache(maxsize=capacity)(_canonical_matrix)

    def normalize(matrix):
        return cached(matrix)

    def reserve(mandatory_bytes):
        nonlocal cached, capacity
        available = capacity if memory_bytes is None else min(capacity, max(0, memory_bytes-mandatory_bytes)//(32*entry))
        if available < capacity:
            cached.cache_clear()
            capacity = available
            cached = lru_cache(maxsize=capacity)(_canonical_matrix)
        return capacity*entry

    return normalize, reserve


def _canonical(factors, normalizer=_canonical_matrix):
    coefficient, parts = sp.Integer(1), []
    for axis, matrix in sorted(factors.items()):
        pivot, matrix = normalizer(matrix)
        if pivot == 0:
            return sp.Integer(0), ()
        coefficient *= pivot
        if matrix != sp.eye(matrix.rows):
            parts.append((axis, matrix))
    return sp.simplify(coefficient), tuple(parts)


def _add(destination, coefficient, factors, normalizer=_canonical_matrix):
    scale, key = _canonical(factors, normalizer)
    present = key in destination
    value = sp.simplify(destination.get(key, 0) + coefficient * scale)
    # Rational phases can simplify into fractional powers of -1. After
    # quotient-support collisions, conjugate pairs may then be real or zero
    # without SymPy recognizing that form. Resolve their exact real/imaginary
    # parts before either Hermiticity or arithmetic-dtype decisions.
    if value.is_real is None or value.is_zero is None:
        value = sp.simplify(sp.expand_complex(value))
    if value == 0:
        destination.pop(key, None)
    else:
        destination[key] = value
    # The caller can maintain the unchanged storage proxy incrementally.
    # Count only insertion/removal, including exact cancellations to zero.
    change = int(value != 0) - int(present)
    return change * sum(m.rows*m.cols for _, m in key) if change else 0


def _compile(model, memory_bytes, observer, memory_peak=None):
    terms = {}
    elements = 0
    normalize, cache_reserve = _normalizer([model.spaces[s].dimension for s in model.assignment], memory_bytes)
    placement_cache = {}
    parities = [sp.ImmutableMatrix(sp.diag(*model.spaces[s].parities)) for s in model.assignment]
    started = time.monotonic()
    progress_stride = max(1, len(model.terms)//100)
    _emit(observer, "operator_compile_start", total=len(model.terms), dimension=model.dimension)
    for number, term in enumerate(model.terms, 1):
        current = {(): term.coefficient} if term.coefficient != 0 else {}
        for operand in term.operators:
            if not current:
                break
            if operand not in placement_cache:
                local = model.spaces[operand.space]
                columns = [local.action(operand.operator, q, operand.winding, operand.adjoint)
                           for q in range(local.dimension)]
                matrix = sp.ImmutableMatrix(local.dimension, local.dimension,
                                            lambda i, j: columns[j].get(i, 0))
                parts = []
                for odd in (False, True):
                    part = sp.ImmutableMatrix(local.dimension, local.dimension,
                        lambda i, j: matrix[i, j] if (local.parities[i] != local.parities[j]) == odd else 0)
                    if part.is_zero_matrix is True:
                        continue
                    factors = {operand.factor: part}
                    if odd:
                        factors.update({j: parities[j] for j in range(operand.factor)
                                        if parities[j] != sp.eye(parities[j].rows)})
                    parts.append(factors)
                placement_cache[operand] = parts
            following = {}
            # Original operator order is left-to-right multiplication; the
            # rightmost placement therefore acts first, as in model.column.
            for key, coefficient in current.items():
                for factors in placement_cache[operand]:
                    product = dict(key)
                    for axis, local in factors.items():
                        product[axis] = product[axis] * local if axis in product else local
                    _add(following, coefficient, product, normalize)
            current = following
            _compile_estimate(terms, current, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
        for key, coefficient in current.items():
            elements += _add(terms, coefficient, dict(key), normalize)
        _compile_estimate(terms, placement_cache, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
        if number % progress_stride == 0 or number == len(model.terms):
            _emit(observer, "operator_compile_terms", completed=number, total=len(model.terms),
                  tensor_terms=len(terms), elapsed_seconds=time.monotonic() - started)
    return terms


def _compile_estimate(terms, working, memory_bytes, memory_peak=None, *, elements=None, cache_reserve=None):
    # Record complete exact-expansion requirements without treating the prior
    # estimate as a limit. Native arrays/vectors are accounted for separately.
    if elements is None:
        elements = sum(sum(m.rows * m.cols for _, m in key) for key in terms)
    proxy = 2048 * (1 + elements + len(terms) + len(working))
    if cache_reserve is not None:
        proxy += cache_reserve(proxy+RUNTIME_ALLOWANCE_BYTES)
    if memory_peak is not None:
        memory_peak[0] = max(memory_peak[0], proxy + RUNTIME_ALLOWANCE_BYTES)


def _hermiticity(terms, dimensions, memory_bytes, observer, memory_peak=None):
    difference = dict(terms)
    elements = sum(m.rows*m.cols for key in terms for _, m in key)
    normalize, cache_reserve = _normalizer(dimensions, memory_bytes)
    _compile_estimate(terms, difference, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
    for key, coefficient in terms.items():
        _add(difference, -sp.conjugate(coefficient), {axis: matrix.H for axis, matrix in key}, normalize)
        _compile_estimate(terms, difference, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
    if not difference:
        return {"status": "exact", "method": "canonical_local_product_adjoint_cancellation"}
    value = _product_norm_squared(difference, dimensions, memory_bytes, observer, 'hermiticity', memory_peak)
    if value.is_zero is False:
        raise PhysicalCheckFailed("The exact finite Hamiltonian is not Hermitian (local-product Gram identity).")
    if value.is_zero is not True:
        raise ReferenceUnavailable("Exact local-product Hermiticity is unresolved.")
    return {"status": "exact", "method": "normalized_local_product_gram_identity"}


def _product_norm_squared(terms, dimensions, memory_bytes, observer, phase, memory_peak=None):
    """Exact Frobenius norm squared divided by dimension, using local factors."""
    return _product_gram(terms, dimensions, memory_bytes, observer, phase, memory_peak)[0]


def _product_gram(terms, dimensions, memory_bytes, observer, phase, memory_peak=None, *, zero_only=False):
    """Return (squared norm, is_zero); a nonzero witness need not compute the norm.

    For D=sum a_j M_j, a complete nonzero <M_i,D> proves D != 0.
    Finish one Gram row at a time, retaining future row sums and visiting each
    unordered pair once. Cancellation requires the whole row, not a positive
    partial norm. If no row proves nonzero, retain the complete norm decision.
    """
    # Linear dependencies between product strings can defeat direct matching.
    # Tr(D†D)/dimension checks their sum without constructing the full operator.
    # Local overlaps are cached; no R-by-R Gram matrix is allocated.
    rows = [(dict(key), coefficient) for key, coefficient in terms.items()]
    local_dimensions = {dimensions[axis] for factors, _ in rows for axis in factors}
    identities = {d: sp.ImmutableMatrix(sp.eye(d)) for d in local_dimensions}
    overlaps = {}
    pending = [sp.Integer(0)] * len(rows) if zero_only else []
    total = len(rows) * (len(rows) + 1) // 2
    _emit(observer, phase + "_gram_start", total=total)
    value, completed = sp.Integer(0), 0
    for i, (lm, a) in enumerate(rows):
        for j in range(i, len(rows)):
            rm, b = rows[j]
            inner = sp.Integer(1)
            # Scalar local overlaps commute. Visit the support union once,
            # without sorting it or rebuilding identities for every pair.
            for axis in chain(lm, (axis for axis in rm if axis not in lm)):
                x = lm.get(axis, identities[dimensions[axis]])
                y = rm.get(axis, identities[dimensions[axis]])
                key = x, y
                if key not in overlaps:
                    overlaps[key] = sp.simplify(sum(sp.conjugate(u) * v for u, v in zip(x, y)) / x.rows)
                    if memory_peak is not None:
                        memory_peak[0] = max(memory_peak[0], 1024*(len(overlaps)+len(pending)) + RUNTIME_ALLOWANCE_BYTES)
                inner *= overlaps[key]
                if inner == 0:
                    break
            entry = sp.conjugate(a) * b * inner
            value += entry if i == j else entry + sp.conjugate(entry)
            if zero_only:
                pending[i] += b * inner
                if i != j:
                    pending[j] += a * sp.conjugate(inner)
            completed += 1
        _emit(observer, phase + "_gram_pairs", completed=completed, total=total)
        if zero_only:
            nonzero = sp.simplify(pending[i]).is_zero is False
            pending[i] = sp.Integer(0)
            if nonzero:
                _emit(observer, phase + "_gram_return", completed=completed, total=total)
                return None, False
    value = sp.simplify(value)
    _emit(observer, phase + "_gram_return", completed=completed, total=total)
    return value, value.is_zero


def _real_sum(terms, dimensions, memory_bytes, observer, memory_peak=None):
    difference = dict(terms)
    elements = sum(m.rows*m.cols for key in terms for _, m in key)
    normalize, cache_reserve = _normalizer(dimensions, memory_bytes)
    _compile_estimate(terms, difference, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
    for key, coefficient in terms.items():
        _add(difference, -sp.conjugate(coefficient),
             {axis: matrix.conjugate() for axis, matrix in key}, normalize)
        _compile_estimate(terms, difference, memory_bytes, memory_peak, elements=elements, cache_reserve=cache_reserve)
    if not difference:
        return True
    return _product_gram(difference, dimensions, memory_bytes, observer, 'reality', memory_peak, zero_only=True)[1]


def _number(value):
    number = complex(value.evalf(18))
    if not np.isfinite(number) or (number == 0 and value != 0):
        raise ReferenceUnavailable("complex128 overflow or nonzero-to-zero underflow.")
    represented = sp.Rational(number.real) + sp.I * sp.Rational(number.imag)
    error = float(abs(sp.N(value - represented, 30)))
    if not math.isfinite(error):
        raise ReferenceUnavailable("Nonfinite local coefficient conversion diagnostic.")
    return number, error


class LocalProductSum:
    """Double local factors with exact physical ordering and arithmetic evidence.

    No global vectors, matrices or vector-addressability restriction. The same
    conversion and exact action proof serve ED and finite tensor networks.
    """

    def __init__(self, model, terms, hermiticity, *, memory_bytes, observer=None,
                 real_factors=False, memory_peak=None):
        self.model, self.exact_terms, self.hermiticity = model, terms, hermiticity
        self.memory_bytes = memory_bytes
        self.compilation_peak = memory_peak if memory_peak is not None else [RUNTIME_ALLOWANCE_BYTES]
        self.dimensions = tuple(model.spaces[s].dimension for s in model.assignment)
        # Prove the action dtype before conversion. A Hermitian diagonal is
        # real even when its local factors are complex. If every off-diagonal
        # product is real, that establishes a real symmetric full action
        # without enumerating physical rows or changing the physical basis.
        real_products = {key: c.is_real is True and
                         all(x.is_real is True for _, m in key for x in m)
                         for key, c in terms.items()}
        real = all(real_products.values())
        self.real_arithmetic_evidence = 'exact_real_local_products' if real else None
        if not real and hermiticity is not None and all(
                real_products[key] or all(m.is_diagonal() is True for _, m in key)
                for key in terms):
            real = True
            self.real_arithmetic_evidence = 'exact_real_off_diagonal_products_and_Hermiticity'
        reality = True if real else _real_sum(terms, self.dimensions, memory_bytes, observer, self.compilation_peak)
        if not real and reality is True:
            real = True
            self.real_arithmetic_evidence = 'exact_conjugation_local_product_norm_identity'
        self.dtype = np.dtype(np.float64 if real else np.complex128)
        if real and real_factors and not all(real_products.values()):
            terms = _real_factor_products(terms, memory_bytes, self.compilation_peak)
        numeric, cache = [], {}
        self.conversion_error = self.norm_bound = 0.0
        for key, exact_coefficient in terms.items():
            coefficient, coefficient_error = _number(exact_coefficient)
            if real and exact_coefficient.is_real is True:
                coefficient = coefficient.real
            factors, scale, error = [], abs(coefficient), coefficient_error
            for axis, exact_matrix in key:
                if exact_matrix not in cache:
                    pairs = [_number(x) for x in exact_matrix]
                    local_real = real and all(x.is_real is True for x in exact_matrix)
                    local_dtype = np.float64 if local_real else np.complex128
                    matrix = np.array([x.real if local_real else x for x, _ in pairs],
                                      dtype=local_dtype).reshape(exact_matrix.shape)
                    matrix.setflags(write=False)
                    cache[exact_matrix] = matrix, math.hypot(*(e for _, e in pairs))
                matrix, local_error = cache[exact_matrix]
                local_norm = float(np.linalg.norm(matrix, "fro"))
                error = error * (local_norm + local_error) + scale * local_error
                scale *= local_norm
                factors.append((axis, matrix))
            self.conversion_error += error
            self.norm_bound += scale + error
            numeric.append((coefficient, tuple(factors)))
        if not all(math.isfinite(x) for x in (self.conversion_error, self.norm_bound)):
            raise ReferenceUnavailable("Nonfinite compiled operator norm or conversion estimate.")
        self.terms = numeric
        self.imaginary_residue_bound = 0.
        if not real and reality is None and hermiticity is not None:
            from autotqft.realization.numerical_precision import product_imaginary_bound, REALNESS_TOLERANCE
            imaginary = product_imaginary_bound(numeric)
            if imaginary <= REALNESS_TOLERANCE:
                self.dtype = np.dtype(np.float64)
                self.real_arithmetic_evidence = 'absolute_local_product_imaginary_bound'
                self.imaginary_residue_bound = imaginary
                self.conversion_error += imaginary
                if real_factors:
                    # Native MPO factors must themselves be real. Expand Re(H)
                    # only on this rare residue path; keep the original exact
                    # definition and account for the omitted imaginary action.
                    converted = LocalProductSum(model,
                        _real_factor_products(terms, memory_bytes, self.compilation_peak), hermiticity,
                        memory_bytes=memory_bytes, observer=observer, real_factors=True,
                        memory_peak=self.compilation_peak)
                    self.terms = converted.terms
                    self.conversion_error += converted.conversion_error

    def check_diagonal_charge(self, local_values, *, kind):
        return _diagonal_charge_evidence(self, local_values, kind=kind)


def _diagonal_charge_evidence(self, local_values, *, kind):
    """Prove conservation of an explicit additive charge or product grading.

    Values are exact integers in the geometry-owned local basis. They may
    encode 2*Sz, occupation or parity; no operator name selects a sector.
    Canonical cancellation is sufficient, never inferred from samples.
    """
    if (kind not in {'sum', 'product'} or len(local_values) != len(self.dimensions) or
            any(len(values) != dimension or any(type(v) is not int for v in values)
                for values, dimension in zip(local_values, self.dimensions))):
        raise ValueError("Supply one exact integer charge per local basis state and sum/product composition.")
    evidence = {'status': 'exact', 'method': 'local_tensor_commutator_cancellation', 'kind': kind,
                'local_values': [list(values) for values in local_values]}
    # Selection, transition counting and assembly ask the same compiled
    # operator about the same charge. Reuse only successful exact proofs;
    # bind both the charge and the actual immutable local-product terms.
    key_checked = (kind, tuple(map(tuple, local_values)), tuple(self.exact_terms.items()))
    checked = getattr(self, '_diagonal_charge_checks', set())
    if key_checked in checked:
        return evidence
    diagonal = [sp.ImmutableMatrix(sp.diag(*values)) for values in local_values]
    difference = {}
    normalize, cache_reserve = _normalizer(self.dimensions, self.memory_bytes)
    elements = 0
    observer = getattr(self, 'observer', None)
    started = time.monotonic()
    total = len(self.exact_terms)
    stride = max(1, total//100)
    _emit(observer, 'charge_check_start', total=total, kind=kind)
    for number, (key, coefficient) in enumerate(self.exact_terms.items(), 1):
        if kind == 'sum':
            for axis, matrix in key:
                factors = dict(key)
                factors[axis] = diagonal[axis]*matrix-matrix*diagonal[axis]
                elements += _add(difference, coefficient, factors, normalize)
        else:
            factors = dict(key)
            elements += _add(difference, coefficient,
                {i: d*factors.get(i, sp.eye(d.rows)) for i, d in enumerate(diagonal)}, normalize)
            elements += _add(difference, -coefficient,
                {i: factors.get(i, sp.eye(d.rows))*d for i, d in enumerate(diagonal)}, normalize)
        _compile_estimate(difference, self.exact_terms, self.memory_bytes, getattr(self, 'compilation_peak', None),
            elements=elements, cache_reserve=cache_reserve)
        if number % stride == 0 or number == total:
            _emit(observer, 'charge_check_terms', completed=number, total=total,
                elapsed_seconds=time.monotonic()-started)
    _emit(observer, 'charge_check_return', completed=total, total=total,
        established=not difference, elapsed_seconds=time.monotonic()-started)
    if difference:
        raise ReferenceUnavailable("Exact diagonal-charge conservation was not established by tensor cancellation.")
    checked.add(key_checked)
    self._diagonal_charge_checks = checked
    return evidence


def _real_factor_products(terms, memory_bytes, memory_peak=None):
    """Distribute Re(sum c tensor M) exactly after proving the whole sum real.

    Local imaginary factors cannot simply be discarded. No term is truncated;
    the normal symbolic workspace check bounds expansion before MPO assembly.
    """
    result = {}
    for key, coefficient in terms.items():
        current = {(): coefficient}
        for axis, matrix in key:
            following = {}
            for previous, c in current.items():
                for phase, part in ((1, matrix.applyfunc(sp.re)),
                                    (sp.I, matrix.applyfunc(sp.im))):
                    _add(following, c*phase, {**dict(previous), axis: part})
                    _compile_estimate(following, result, memory_bytes, memory_peak)
            current = following
        for product, c in current.items():
            _add(result, sp.simplify(sp.re(c)), dict(product))
            _compile_estimate(result, current, memory_bytes, memory_peak)
    return result


def compile_local_products(document, *, memory_bytes, hermitian=False, real_factors=False,
                           observer=None):
    """Compile finite products without constructing an ED vector action.

    ``real_factors`` selects an exactly equivalent real-factor expansion when
    the complete action is proved real (needed by real tensor-network kernels).
    """
    started = time.monotonic()
    peak = [RUNTIME_ALLOWANCE_BYTES]
    model, terms = exact_local_products(document, memory_bytes=memory_bytes, observer=observer, memory_peak=peak)
    dimensions = tuple(model.spaces[s].dimension for s in model.assignment)
    evidence = _hermiticity(terms, dimensions, memory_bytes, observer, peak) if hermitian else None
    result = LocalProductSum(model, terms, evidence, memory_bytes=memory_bytes,
                             observer=observer, real_factors=real_factors, memory_peak=peak)
    _emit(observer, 'operator_compile_return', dimension=model.dimension, tensor_terms=len(result.terms),
          dtype=result.dtype.name, elapsed_seconds=time.monotonic()-started)
    return result


class ProductOperator(LinearOperator):
    """Full ordered product-space action for Hamiltonians and observables.

    Conversion retains the original ordered products. Exactly qualified
    Hamiltonians may correct checked CSR assembly roundoff after raw matrix
    diagnostics. General observables retain their action and explicit adjoint.
    """

    def __init__(self, model, terms, hermiticity, *, memory_bytes, chunk_rows, observer):
        self.model, self.memory_bytes, self.observer = model, memory_bytes, observer
        self.dimensions = tuple(model.spaces[s].dimension for s in model.assignment)
        self.strides = tuple(math.prod(self.dimensions[i+1:]) for i in range(len(self.dimensions)))
        self.chunk_rows = min(chunk_rows, model.dimension)
        self.hermiticity = hermiticity
        self.exact_terms = terms
        self.calls = self.columns = self.maximum_columns = 0
        self.action_seconds = 0.0
        self.thread_budget = execution_threads()
        self.maximum_action_workers = 1
        self._row_executor = None
        compiled = LocalProductSum(model, terms, hermiticity, memory_bytes=memory_bytes,
                                   observer=observer)
        dtype = compiled.dtype
        real = dtype.kind == 'f'
        self.real_arithmetic_evidence = compiled.real_arithmetic_evidence
        self.conversion_error, self.norm_bound = compiled.conversion_error, compiled.norm_bound
        numeric = compiled.terms
        self.terms = []
        self.local_matrix_bytes = 0
        for coefficient, factors in numeric:
            self.local_matrix_bytes += sum(m.nbytes for _, m in factors)
            monomial = []
            for axis, matrix in factors:
                if np.any(np.count_nonzero(matrix, axis=1) > 1):
                    monomial = None
                    break
                columns = np.argmax(matrix != 0, axis=1)
                monomial.append((axis, columns, matrix[np.arange(matrix.shape[0]), columns]))
            self.terms.append((coefficient, factors, monomial))
        # Scalar Pauli products are signed bit permutations. Group equal
        # permutations so diagonal strings and repeated flips share a gather.
        # Only local descriptors are stored; every physical row is still used.
        self.pauli_groups, self.generic_terms, self.diagonal_terms = {}, [], []
        qubits = all(d == 2 for d in self.dimensions)
        for term in self.terms:
            coefficient, factors, monomial = term
            flip = sign = 0
            phase = coefficient
            pauli = qubits and monomial is not None and not (real and
                (np.iscomplexobj(coefficient) or any(m.dtype.kind == 'c' for _, m in factors)))
            if pauli:
                for axis, columns, elements in monomial:
                    if elements[0] == 0 or elements[1] not in (elements[0], -elements[0]):
                        pauli = False
                        break
                    if np.array_equal(columns, [1, 0]):
                        flip |= self.strides[axis]
                    elif not np.array_equal(columns, [0, 1]):
                        pauli = False
                        break
                    if elements[1] == -elements[0]:
                        sign |= self.strides[axis]
                    phase *= elements[0]
            if pauli:
                self.pauli_groups.setdefault(flip, []).append((sign, phase))
            elif all(np.array_equal(matrix, np.diag(np.diagonal(matrix))) for _, matrix in factors):
                # All diagonal local products have the same physical gather.
                # Sum their row weights once, then multiply the whole RHS
                # block once. This uses local descriptors and bounded chunks;
                # it allocates no full diagonal or model-specific cache.
                self.diagonal_terms.append((coefficient, tuple((axis, np.diagonal(matrix))
                                                               for axis, matrix in factors)))
            else:
                self.generic_terms.append(term)
        super().__init__(dtype=dtype, shape=(model.dimension, model.dimension))

    def statistics(self):
        return {"representation": "matrix_free_local_products", "global_matrix_materialized": False,
                "tensor_terms": len(self.terms), "monomial_terms": sum(m is not None for _, _, m in self.terms),
                "pauli_permutation_groups": len(self.pauli_groups),
                'diagonal_tensor_terms': len(self.diagonal_terms),
                "action_groups": len(self.pauli_groups) + len(self.generic_terms) + bool(self.diagonal_terms),
                "scalar_dtype": self.dtype.name,
                "real_arithmetic_evidence": self.real_arithmetic_evidence,
                "local_matrix_bytes": self.local_matrix_bytes, "chunk_rows": self.chunk_rows,
                "action_thread_budget": self.thread_budget, "maximum_action_workers": self.maximum_action_workers,
                "row_task_minimum_bytes": ROW_TASK_BYTES, "action_input_layout": "row_contiguous",
                "action_calls": self.calls, "action_columns": self.columns,
                "maximum_block_columns": self.maximum_columns, "action_seconds": self.action_seconds,
                "hermiticity": self.hermiticity,
                "operator_norm_upper_estimate": self.norm_bound,
                "conversion_operator_norm_error_estimate": self.conversion_error}

    def sparse_row_entries(self, rows, *, memory_bytes):
        """Yield complete physical input columns for selected output rows.

        No column restriction is applied. Ordinary CSR restriction and orbit
        representations consume these same compiled local/JW transitions.
        Duplicate contributions are intentional and must be summed.
        """
        from autotqft.realization import product_indices
        rows = product_indices.array(rows, self.shape[0])
        for ordinal, (coefficient, factors, _) in enumerate(self.terms, 1):
            tables = []
            for axis, matrix in factors:
                width = int(np.max(np.count_nonzero(matrix, axis=1)))
                columns = np.zeros((matrix.shape[0], width), np.int64)
                elements = np.zeros(columns.shape, dtype=matrix.dtype)
                for i in range(matrix.shape[0]):
                    nonzero = np.flatnonzero(matrix[i])
                    columns[i, :len(nonzero)] = nonzero
                    elements[i, :len(nonzero)] = matrix[i, nonzero]
                tables.append((axis, columns, elements))
            for choices in product(*(range(table[1].shape[1]) for table in tables)):
                source = rows.copy()
                dtype = np.result_type(coefficient, *(elements.dtype for _, _, elements in tables))
                amplitudes = np.full(len(rows), coefficient, dtype=dtype)
                for (axis, columns, elements), choice in zip(tables, choices):
                    local = product_indices.digits(rows, self.strides[axis], self.dimensions[axis])
                    source += (columns[local, choice]-local).astype(rows.dtype, copy=False)*self.strides[axis]
                    amplitudes *= elements[local, choice]
                selected = np.flatnonzero(amplitudes != 0)
                yield selected, source[selected], amplitudes[selected]
            _emit(self.observer, 'sparse_assembly_progress', dimension=len(rows),
                  completed=ordinal, total=len(self.terms))

    def sparse_matrix(self, rows=None, *, memory_bytes, raw=False, sector=None):
        """Represent P O P on explicit product indices, without asserting invariance.

        Observable words must be compiled in full before this final restriction:
        P A B P may differ from (P A P)(P B P). Only sparse_block supplies the
        separate exact Hamiltonian-invariance check required for sector ED.
        """
        from autotqft.realization import product_indices
        m = self.shape[0] if rows is None else len(rows)
        if m > np.iinfo(np.intp).max:
            raise ReferenceUnavailable('Allocated matrix dimension exceeds native array indexing; select an affordable sector.')
        plan = self.sparse_storage_estimate(m, sector=sector)
        full = rows is None
        rows = np.arange(m, dtype=np.int64) if full else product_indices.array(rows, self.shape[0])
        m = len(rows)
        if sector is not None:
            from autotqft.realization import conserved_sectors
            conserved_sectors.check_rows(self, sector, rows)
        started = time.monotonic()
        _emit(self.observer, 'sparse_assembly_start', dimension=m, total=len(self.terms))
        try:
            out_rows, out_columns, out_values = [], [], []
            for selected, source, amplitudes in self.sparse_row_entries(rows, memory_bytes=memory_bytes):
                destination = source if full else np.searchsorted(rows, source)
                inside = destination < m
                if not full:
                    inside[inside] &= rows[destination[inside]] == source[inside]
                out_rows.append(selected[inside])
                out_columns.append(destination[inside])
                out_values.append(amplitudes[inside])
            if not out_values:
                block = sparse.csr_array((m, m), dtype=self.dtype)
            else:
                block = sparse.coo_array((np.concatenate(out_values),
                    (np.concatenate(out_rows), np.concatenate(out_columns))), shape=(m, m)).tocsr()
                block.sum_duplicates()
                block.eliminate_zeros()
            if not raw and self.dtype.kind == 'f':
                block = block.real.astype(np.float64)
            _emit(self.observer, 'sparse_assembly_return', dimension=m, nnz=block.nnz,
                  elapsed_seconds=time.monotonic()-started)
            return block, {'dimension': m,
                'full_dimension': self.shape[0], 'nnz': block.nnz, 'scalar_dtype': block.dtype.name,
                'estimated_peak_bytes': plan['estimated_peak_bytes'],
                **({'sector_transition_count': plan['sector_transition_count']} if sector is not None else {})}
        except Exception as exc:
            _emit(self.observer, 'sparse_assembly_failure', dimension=m,
                  elapsed_seconds=time.monotonic()-started, reason=str(exc))
            raise


    def sparse_storage_estimate(self, dimension=None, *, sector=None):
        """Bound sparse assembly before enumerating or acting on physical rows."""
        from autotqft.realization import product_indices
        dimension = self.shape[0] if dimension is None else dimension
        if type(dimension) is not int or not 1 <= dimension <= self.shape[0]:
            raise ValueError('Sparse assembly requires a nonempty physical subspace dimension.')
        transitions, other_entries, permutations = 0, 0, set()
        for _, factors, monomial in self.terms:
            # A tensor product's total nonzeros are known from its local
            # factors, including identity axes. A restricted block is bounded
            # both by that full count and by its selected-row fanout. No full
            # matrix, sector enumeration or cancellation assumption is needed.
            active_dimension = math.prod(matrix.shape[0] for _, matrix in factors)
            total = self.shape[0]//active_dimension * math.prod(
                int(np.count_nonzero(matrix)) for _, matrix in factors)
            row_fanout = math.prod(int(np.max(np.count_nonzero(matrix, axis=1)))
                                  for _, matrix in factors)
            entries = min(total, dimension*row_fanout)
            transitions += entries
            if monomial is None:
                other_entries += entries
            else:
                # Signs/diagonal weights do not create distinct CSR positions.
                # Terms with the same physical gather coalesce during tocsr().
                # No cancellation of amplitudes is assumed.
                permutations.add(tuple((axis, tuple(map(int, columns))) for axis, columns, _ in monomial
                                       if not np.array_equal(columns, np.arange(len(columns)))))
        counted = None
        if sector is not None:
            from autotqft.realization import conserved_sectors
            counted = conserved_sectors.transition_count(self, sector, memory_bytes=self.memory_bytes)
            if counted['dimension'] != dimension:
                raise ValueError('Sparse dimension differs from the exactly counted charge sector.')
            transitions = min(transitions, counted['transition_entries_upper_bound'])
        tables_bytes = sum(24*matrix.shape[0]*int(np.max(np.count_nonzero(matrix, axis=1)))
                           for _, factors, _ in self.terms for _, matrix in factors)
        unique = min(dimension*dimension, transitions, dimension*len(permutations)+other_entries)
        result = {'dimension': dimension, 'transition_entries_upper_bound': transitions,
                'matrix_entries_upper_bound': unique,
                'matrix_bytes_upper_bound': (self.dtype.itemsize+8)*unique+8*(dimension+1),
                'assembly_matrix_bytes_upper_bound': 24*unique+8*(dimension+1),
                'estimated_peak_bytes': 128*2**20 + self.local_matrix_bytes + tables_bytes + 96*dimension + 96*transitions}
        coordinate_bytes = 6*product_indices.storage_bytes(self.shape[0], dimension)
        result['physical_coordinate_workspace_bytes'] = coordinate_bytes
        result['estimated_peak_bytes'] += coordinate_bytes
        if counted is not None:
            result['sector_transition_count'] = counted
            result['estimated_peak_bytes'] = max(result['estimated_peak_bytes'],
                counted['estimated_counter_peak_bytes']+self.local_matrix_bytes)
        return result

    def _matvec(self, vector):
        return self._matmat(np.asarray(vector).reshape(self.shape[0], 1))[:, 0]

    def _adjoint(self):
        terms = {}
        for key, coefficient in self.exact_terms.items():
            _add(terms, sp.conjugate(coefficient), {axis: matrix.H for axis, matrix in key})
        return ProductOperator(self.model, terms, None, memory_bytes=self.memory_bytes,
                               chunk_rows=self.chunk_rows, observer=self.observer)

    def _matmat(self, vectors):
        vectors = double_array(vectors, "Matrix-free action input")
        dtype = np.result_type(self.dtype, vectors.dtype)
        # Ritz bases are commonly column contiguous. Repeated row gathers from
        # that layout are much more expensive than one explicit layout copy.
        # This preserves double arithmetic and is covered by the six-vector
        # action workspace allowance below.
        vectors = np.ascontiguousarray(vectors, dtype=dtype)
        if vectors.ndim != 2 or vectors.shape[0] != self.shape[0] or not np.all(np.isfinite(vectors)):
            raise ValueError("Expected finite full-product-basis vector columns.")
        columns = vectors.shape[1]
        if columns == 0:
            return np.zeros_like(vectors)
        started = time.monotonic()
        self.calls += 1
        self.columns += columns
        self.maximum_columns = max(self.maximum_columns, columns)
        total = len(self.pauli_groups) + len(self.generic_terms) + bool(self.diagonal_terms)
        _emit(self.observer, "matrix_free_action_start", call=self.calls, columns=columns, total=total)
        result = np.zeros_like(vectors)
        workers = 1
        try:
            row_only = all(monomial is not None for _, _, monomial in self.generic_terms)
            if row_only:
                workers = min(self.thread_budget, max(1, vectors.nbytes // ROW_TASK_BYTES), self.chunk_rows)
                self.maximum_action_workers = max(self.maximum_action_workers, workers)
                chunk = max(1, self.chunk_rows // workers)
                if workers == 1:
                    self._row_partition(vectors, result, 0, chunk, 1)
                else:
                    if self._row_executor is None:
                        self._row_executor = ThreadPoolExecutor(max_workers=self.thread_budget)
                    # At most 'workers' tasks run. Each writes disjoint rows in
                    # chunks whose aggregate scratch fits the original budget.
                    futures = [self._row_executor.submit(self._row_partition, vectors, result, i, chunk, workers)
                               for i in range(workers)]
                    completed = 0
                    last_progress = started
                    try:
                        for future in futures:
                            completed += future.result()
                            now = time.monotonic()
                            # Startup demonstrates real row work. Thereafter
                            # emit intermediate rows only for a long action;
                            # every completed action still has its own record.
                            # Per-worker messages on thousands of short native
                            # calls otherwise dominate numerical review logs.
                            if self.calls == 1 or now-last_progress >= 1.0:
                                _emit(self.observer, "matrix_free_action_rows", call=self.calls,
                                      completed=completed, total=self.shape[0], action_threads=workers)
                                last_progress = now
                    finally:
                        # Do not return/raise while another task can still
                        # write into this call's result buffer.
                        for future in futures:
                            if not future.cancelled():
                                future.exception()
            else:
                # Dense local factors require sequential tensor contractions,
                # but different RHS columns are independent. Each task needs
                # enough vector data to amortize repeated Python dispatch;
                # term count increases that overhead as well as arithmetic.
                workers = min(self.thread_budget, columns, self.chunk_rows,
                              max(1, vectors.nbytes // ROW_TASK_BYTES))
                self.maximum_action_workers = max(self.maximum_action_workers, workers)
                chunk = max(1, self.chunk_rows // workers)
                if workers == 1:
                    self._column_partition(vectors, result, 0, columns, chunk)
                else:
                    if self._row_executor is None:
                        self._row_executor = ThreadPoolExecutor(max_workers=self.thread_budget)
                    boundaries = [i * columns // workers for i in range(workers+1)]
                    futures = [self._row_executor.submit(self._column_partition, vectors, result,
                               boundaries[i], boundaries[i+1], chunk) for i in range(workers)]
                    completed = 0
                    try:
                        for i, future in enumerate(futures):
                            future.result()
                            completed += boundaries[i+1]-boundaries[i]
                            if self.calls == 1 or time.monotonic()-started >= 1.0:
                                _emit(self.observer, "matrix_free_action_columns", call=self.calls,
                                      completed=completed, total=columns, action_threads=workers)
                    finally:
                        for future in futures:
                            if not future.cancelled():
                                future.exception()
            if not np.all(np.isfinite(result)):
                raise FloatingPointError("Nonfinite matrix-free action.")
        except Exception as exc:
            _emit(self.observer, "matrix_free_action_failure", call=self.calls, reason=str(exc))
            raise
        finally:
            self.action_seconds += time.monotonic() - started
        _emit(self.observer, "matrix_free_action_return", call=self.calls, columns=columns,
              elapsed_seconds=time.monotonic() - started, action_threads=workers)
        return result

    def _diagonal_values(self, rows):
        """Sum every generic diagonal term in a bounded physical-row chunk."""
        result = np.zeros(len(rows), dtype=self.dtype)
        for coefficient, factors in self.diagonal_terms:
            term_dtype = np.result_type(coefficient, *(d.dtype for _, d in factors))
            values = np.full(len(rows), coefficient, dtype=term_dtype)
            for axis, diagonal in factors:
                values *= diagonal[rows//self.strides[axis] % self.dimensions[axis]]
            result += values.real if self.dtype.kind == 'f' else values
        return result

    def _column_partition(self, vectors, output, first, stop, chunk):
        """Disjoint columns retain the original term and contraction order.

        The sum of worker vector buffers and row scratch fits the existing
        whole-block allowance. No shared floating-point reduction is added.
        """
        vectors = np.ascontiguousarray(vectors[:, first:stop])
        result = output[:, first:stop]
        columns = stop-first
        diagonal_group = int(bool(self.diagonal_terms))
        total = len(self.pauli_groups) + len(self.generic_terms) + diagonal_group
        if diagonal_group:
            for start in range(0, self.shape[0], chunk):
                end = min(self.shape[0], start+chunk)
                rows = np.arange(start, end, dtype=np.int64)
                result[start:end] += self._diagonal_values(rows)[:, None]*vectors[start:end]
            if first == 0:
                _emit(self.observer, 'matrix_free_action_terms', call=self.calls,
                      completed=1, total=total, column_start=first, column_stop=stop)
        for number, (flip, strings) in enumerate(self.pauli_groups.items(), 1+diagonal_group):
            for start in range(0, self.shape[0], chunk):
                end = min(self.shape[0], start + chunk)
                rows = np.arange(start, end, dtype=np.int64)
                values = np.zeros(end-start, dtype=self.dtype)
                for sign, coefficient in strings:
                    if sign:
                        parity = np.bitwise_count(rows & sign) & 1
                        values += coefficient * (1 - 2*parity.astype(np.int8))
                    else:
                        values += coefficient
                result[start:end] += values[:, None] * vectors[rows ^ flip]
            if first == 0 and (number == total or number % max(1, total // 4) == 0):
                _emit(self.observer, "matrix_free_action_terms", call=self.calls,
                      completed=number, total=total, column_start=first, column_stop=stop)
        for number, (coefficient, factors, monomial) in enumerate(self.generic_terms, len(self.pauli_groups)+1+diagonal_group):
            if monomial is not None:
                for start in range(0, self.shape[0], chunk):
                    end = min(self.shape[0], start + chunk)
                    rows = np.arange(start, end, dtype=np.int64)
                    source = rows.copy()
                    values = np.full(end - start, coefficient,
                                     dtype=np.result_type(coefficient, *(m.dtype for _, m in factors)))
                    for axis, local_columns, elements in monomial:
                        local_rows = (rows // self.strides[axis]) % self.dimensions[axis]
                        source += (local_columns[local_rows] - local_rows) * self.strides[axis]
                        values *= elements[local_rows]
                    if self.dtype.kind == 'f':
                        values = values.real
                    result[start:end] += values[:, None] * vectors[source]
            else:
                term_dtype = np.result_type(coefficient, *(m.dtype for _, m in factors))
                real_sum = self.dtype.kind == 'f' and term_dtype.kind == 'c'
                inputs = ((vectors.real, 1), (vectors.imag, 1j)) if real_sum and np.iscomplexobj(vectors) else ((vectors, 1),)
                for source, multiplier in inputs:
                    current = source.astype(np.result_type(source.dtype, term_dtype), copy=False)
                    for axis, matrix in factors:
                        view = current.reshape(-1, matrix.shape[0], self.strides[axis], columns)
                        following = np.zeros_like(view)
                        for row, column in zip(*np.nonzero(matrix)):
                            following[:, row] += matrix[row, column] * view[:, column]
                        current = following.reshape(vectors.shape)
                    current = coefficient * current
                    result += multiplier * (current.real if real_sum else current)
            # Only the first partition calls the observer; the parent waits
            # for it before reporting collected columns. Logs remain serial.
            if first == 0 and (number == total or number % max(1, total // 4) == 0):
                _emit(self.observer, "matrix_free_action_terms", call=self.calls,
                      completed=number, total=total, column_start=first, column_stop=stop)

    def _row_partition(self, vectors, result, ordinal, chunk, workers):
        """Every row keeps the original term and scalar-addition order."""
        completed = 0
        for start in range(ordinal*chunk, self.shape[0], workers*chunk):
            end = min(self.shape[0], start+chunk)
            rows = np.arange(start, end, dtype=np.int64)
            output = result[start:end]
            if self.diagonal_terms:
                output += self._diagonal_values(rows)[:, None]*vectors[start:end]
            for flip, strings in self.pauli_groups.items():
                values = np.zeros(end-start, dtype=self.dtype)
                for sign, coefficient in strings:
                    if sign:
                        parity = np.bitwise_count(rows & sign) & 1
                        values += coefficient * (1-2*parity.astype(np.int8))
                    else:
                        values += coefficient
                output += values[:, None] * vectors[rows ^ flip]
            for coefficient, factors, monomial in self.generic_terms:
                source = rows.copy()
                values = np.full(end-start, coefficient,
                                 dtype=np.result_type(coefficient, *(m.dtype for _, m in factors)))
                for axis, local_columns, elements in monomial:
                    local_rows = (rows//self.strides[axis]) % self.dimensions[axis]
                    source += (local_columns[local_rows]-local_rows)*self.strides[axis]
                    values *= elements[local_rows]
                if self.dtype.kind == 'f':
                    values = values.real
                output += values[:, None] * vectors[source]
            completed += end-start
        return completed


class Hamiltonian(ProductOperator):
    """Exactly checked Hermitian action; real diagonal for preconditioning."""

    def _adjoint(self):
        return self

    def sparse_storage_estimate(self, dimension=None, *, sector=None):
        result = super().sparse_storage_estimate(dimension, sector=sector)
        # COO accumulation can round conjugate entries differently. A checked
        # Hermitian representation may need an adjoint, difference and paired
        # sum while the original matrix remains live.
        result['hermitian_pairing_workspace_bytes'] = 4*result['assembly_matrix_bytes_upper_bound']
        # sparse_matrix() returns from ProductOperator before starting these
        # checks: its COO lists, concatenations and row scratch are no longer
        # live. Maximize the two phase peaks. The complete-path planner keeps
        # the resulting assembly workspace as a separate allocator allowance;
        # this is a planning estimate, not a guarantee that freed pages leave RSS.
        result['coo_assembly_peak_bytes'] = result['estimated_peak_bytes']
        result['hermitian_check_peak_bytes'] = (128*2**20 + self.local_matrix_bytes +
            result['assembly_matrix_bytes_upper_bound'] + result['hermitian_pairing_workspace_bytes'])
        result['estimated_peak_bytes'] = max(result['coo_assembly_peak_bytes'],
                                             result['hermitian_check_peak_bytes'])
        return result

    def sparse_matrix(self, rows=None, *, memory_bytes, sector=None):
        """Round conjugate pairs together after exact Hermiticity is proved.

        Standard Hermitian dense drivers read one triangle, while iterative
        drivers apply both. Give them the same explicitly Hermitian numeric
        matrix, rather than two triangles differing by assembly roundoff.
        General observable operators do not receive this projection.
        """
        matrix, cost = super().sparse_matrix(rows, memory_bytes=memory_bytes, raw=True, sector=sector)
        started = time.monotonic()
        _emit(self.observer, 'sparse_hermiticity_start', dimension=matrix.shape[0])
        try:
            allowance = math.sqrt(matrix.shape[0]) * (2*self.conversion_error +
                32*np.finfo(np.float64).eps*self.norm_bound*(1+len(self.terms)+len(self.dimensions)))
            raw_checks = check_numeric_hermiticity(matrix, roundoff_allowance=allowance,
                                                  exact_real=self.dtype.kind == 'f')
            correction = raw_checks['hermiticity_frobenius_error']/2
            if correction:
                matrix = (matrix*.5+matrix.conj().T*.5).tocsr()
                matrix.eliminate_zeros()
            if self.dtype.kind == 'f':
                correction += raw_checks['imaginary_frobenius_norm']
                matrix = matrix.real.astype(np.float64)
            cost.update(nnz=matrix.nnz, hermitian_pairing='conjugate_pair_average_after_exact_physical_Hermiticity',
                        scalar_dtype=matrix.dtype.name, raw_matrix_checks=raw_checks,
                        assembly_skew_frobenius=raw_checks['hermiticity_frobenius_error'],
                        pairing_correction_frobenius=correction)
            # ProductOperator already dispatched to this Hamiltonian's storage
            # estimate, including the Hermitian-check workspace. Keep that
            # checked bound rather than recounting all charge transitions.
        except Exception as exc:
            _emit(self.observer, 'sparse_hermiticity_failure', dimension=matrix.shape[0], reason=str(exc))
            raise
        _emit(self.observer, 'sparse_hermiticity_return', dimension=matrix.shape[0],
              elapsed_seconds=time.monotonic()-started)
        return matrix, cost

    def statistics(self):
        result = super().statistics()
        if hasattr(self, '_sparse_matrix'):
            result.update(representation='scipy_csr_local_products', global_matrix_materialized=True,
                          global_matrix_bytes=self.matrix_storage_bytes, assembly=self.assembly_cost,
                          action_parallelism='standard SciPy CSR; native solver uses its declared thread allocation')
        if hasattr(self, "_centered_action"):
            result["centered_native_action"] = self._centered_action.statistics()
        return result

    @property
    def matrix_storage_bytes(self):
        matrix = getattr(self, '_sparse_matrix', None)
        return 0 if matrix is None else matrix.data.nbytes+matrix.indices.nbytes+matrix.indptr.nbytes

    def materialize(self):
        """Build a full CSR action, after the caller's whole-solve preflight."""
        if not hasattr(self, '_sparse_matrix'):
            self._sparse_matrix, self.assembly_cost = self.sparse_matrix(memory_bytes=self.memory_bytes)
            self.conversion_error += self.assembly_cost['pairing_correction_frobenius']
        return self

    def _matmat(self, vectors):
        if not hasattr(self, '_sparse_matrix'):
            return super()._matmat(vectors)
        vectors = double_array(vectors, 'Sparse action input')
        if vectors.ndim != 2 or vectors.shape[0] != self.shape[0] or not np.all(np.isfinite(vectors)):
            raise ValueError('Expected finite physical product-basis columns.')
        started = time.monotonic()
        result = self._sparse_matrix @ vectors
        self.calls += 1
        self.columns += vectors.shape[1]
        self.maximum_columns = max(self.maximum_columns, vectors.shape[1])
        elapsed = time.monotonic()-started
        self.action_seconds += elapsed
        _emit(self.observer, 'sparse_action_return', call=self.calls, columns=vectors.shape[1],
              dimension=self.shape[0], elapsed_seconds=elapsed)
        return result

    def energy_origin(self):
        """Exact normalized trace, converted only after scalar cancellation."""
        if not hasattr(self, "_energy_origin"):
            value = sp.simplify(sum(coefficient * sp.prod(sp.trace(m)/m.rows for _, m in key)
                                    for key, coefficient in self.exact_terms.items()))
            if value.is_real is not True:
                raise ReferenceUnavailable("Hermitian trace did not simplify to a real scalar.")
            number, error = _number(value)
            self._energy_origin = value, number.real, error
        return self._energy_origin[1]

    def check_diagonal_charge(self, local_values, *, kind):
        return _diagonal_charge_evidence(self, local_values, kind=kind)

    def check_factor_permutation(self, order):
        """Prove U H U† = H for the supplied physical graded permutation.

        Conjugate placements before JW expansion. Permuting already expanded
        tensor factors would lose fermionic parity strings. Winding actions
        stay attached to their original operators; twisted boundary conditions
        therefore do not acquire an assumed ordinary translation symmetry.
        """
        from dataclasses import replace
        n = len(self.dimensions)
        if (any(type(i) is not int for i in order) or sorted(order) != list(range(n)) or
                any(self.model.assignment[i] != self.model.assignment[j] for i, j in enumerate(order))):
            raise ValueError('A physical permutation must preserve the declared local spaces.')
        destination = [order.index(i) for i in range(n)]
        translated = replace(self.model, terms=tuple(replace(term, operators=tuple(
            replace(p, factor=destination[p.factor]) for p in term.operators)) for term in self.model.terms))
        terms = _compile(translated, self.memory_bytes, self.observer)
        difference = dict(self.exact_terms)
        for key, coefficient in terms.items():
            _add(difference, -coefficient, dict(key))
        if difference:
            norm = _product_norm_squared(difference, self.dimensions, self.memory_bytes,
                                         self.observer, 'translation_invariance')
            if norm.is_zero is not True:
                raise ReferenceUnavailable('Exact Hamiltonian invariance under the physical permutation was not established.')
        return {'status': 'exact', 'method': 'graded_placement_conjugation_and_local_product_identity',
                'factor_permutation': list(order)}

    def check_same_action(self, document):
        """Check equality in the same physical coordinates by exact local products.

        This is an explicit physical endpoint check, not a model identity
        registry. Different coefficients/expressions may define the same H.
        """
        other = interpret(document)
        def basis(model):
            g = model.geometry
            return (g.factors, g.vectors, g.origin, g.positions, g.shape, g.periodic,
                    [(model.spaces[s].labels, model.spaces[s].parities) for s in model.assignment])
        if basis(self.model) != basis(other):
            raise ValueError('Hamiltonian equality requires the same physical factor coordinates and local bases.')
        difference = dict(self.exact_terms)
        for key, coefficient in _compile(other, self.memory_bytes, self.observer).items():
            _add(difference, -coefficient, dict(key))
        if difference and _product_norm_squared(difference, self.dimensions, self.memory_bytes,
                self.observer, 'endpoint_identity').is_zero is not True:
            raise ReferenceUnavailable('Exact equality of the two physical Hamiltonian actions was not established.')
        return {'status': 'exact', 'method': 'same_physical_basis_and_local_product_identity'}

    def centered(self):
        """Remove the scalar trace before float conversion, without a full H.

        A telescoping tensor identity uses at most one term per local factor;
        a term with a traceless factor needs no expansion. No sector changes.
        """
        origin = self.energy_origin()
        if not self._energy_origin[0]:
            return self, origin
        if not hasattr(self, "_centered_action"):
            terms = {}
            for key, coefficient in self.exact_terms.items():
                means = [sp.trace(matrix)/matrix.rows for _, matrix in key]
                if any(mean == 0 for mean in means):
                    _add(terms, coefficient, dict(key))
                    continue
                for position, (axis, matrix) in enumerate(key):
                    factors = dict(key[:position])
                    factors[axis] = matrix-means[position]*sp.eye(matrix.rows)
                    _add(terms, coefficient*sp.prod(means[position+1:]), factors)
                _compile_estimate(list(self.exact_terms)+list(terms), {}, self.memory_bytes)
            self._centered_action = Hamiltonian(self.model, terms,
                {"status": "exact", "method": "real_scalar_trace_subtraction", "parent": self.hermiticity},
                memory_bytes=self.memory_bytes, chunk_rows=self.chunk_rows, observer=self.observer)
            self._centered_action.conversion_error += self._energy_origin[2]
        if hasattr(self, '_sparse_matrix') and not hasattr(self._centered_action, '_sparse_matrix'):
            # Retain the original matrix for physical pair checks. Its storage
            # is already included in representation selection's double reserve.
            self._centered_action._sparse_matrix, self._centered_action.assembly_cost = self._centered_action.sparse_matrix(memory_bytes=self.memory_bytes)
            self._centered_action.conversion_error += self._centered_action.assembly_cost['pairing_correction_frobenius']
        return self._centered_action, origin

    def diagonal(self):
        """Approximate real preconditioner input, never an eigenvalue bound."""
        if self.shape[0] > np.iinfo(np.intp).max:
            raise ReferenceUnavailable('Full diagonal exceeds native array indexing; select an affordable sector.')
        if hasattr(self, '_sparse_matrix'):
            return self._sparse_matrix.diagonal().real.copy()
        result = np.zeros(self.shape[0], dtype=np.float64)
        for start in range(0, self.shape[0], self.chunk_rows):
            end = min(self.shape[0], start+self.chunk_rows)
            rows = np.arange(start, end, dtype=np.int64)
            for coefficient, factors, _ in self.terms:
                term_dtype = np.result_type(coefficient, *(m.dtype for _, m in factors))
                values = np.full(end-start, coefficient, dtype=term_dtype)
                for axis, matrix in factors:
                    local = (rows//self.strides[axis]) % self.dimensions[axis]
                    values *= matrix[local, local]
                result[start:end] += values.real
        if not np.all(np.isfinite(result)):
            raise FloatingPointError("Nonfinite preconditioning diagonal.")
        return result


def compile_operator(document, *, memory_bytes, chunk_rows=65536, observer=None):
    """Compile a general ordered observable using the Hamiltonian's semantics.

    No Hermitian projection or eigensolve is performed. This is the same exact
    geometry, grading, local-product compiler and double-precision action kernel
    as compile_hamiltonian, including its physical checks.
    """
    if type(chunk_rows) is not int or chunk_rows < 1:
        raise ValueError("chunk_rows must be a positive integer.")
    model, terms = exact_local_products(document, memory_bytes=memory_bytes, observer=observer)
    return ProductOperator(model, terms, None, memory_bytes=memory_bytes,
                           chunk_rows=chunk_rows, observer=observer)


def exact_local_products(document, *, memory_bytes, observer=None, memory_peak=None):
    """Expose complete exact local products without allocating a global vector."""
    if memory_bytes is not None and (type(memory_bytes) is not int or memory_bytes < 1):
        raise ValueError("A supplied memory estimate must be a positive integer.")
    model = interpret(document)
    if model.dimension is None:
        raise ReferenceUnavailable("Infinite local space needs an explicit physical projection.")
    return model, _compile(model, memory_bytes, observer, memory_peak)


def compile_hamiltonian(document, *, memory_bytes, chunk_rows=65536, observer=None):
    """Compile the declared finite operator, with exact graded semantics."""
    if type(chunk_rows) is not int or chunk_rows < 1:
        raise ValueError("chunk_rows must be a positive integer; it chunks every row without sampling.")
    started = time.monotonic()
    try:
        model, terms = exact_local_products(document, memory_bytes=memory_bytes, observer=observer)
        dimensions = [model.spaces[s].dimension for s in model.assignment]
        hermiticity = _hermiticity(terms, dimensions, memory_bytes, observer)
        result = Hamiltonian(model, terms, hermiticity, memory_bytes=memory_bytes,
                             chunk_rows=chunk_rows, observer=observer)
    except Exception as exc:
        _emit(observer, "operator_compile_failure", reason=str(exc))
        raise
    _emit(observer, "operator_compile_return", dimension=model.dimension,
          elapsed_seconds=time.monotonic() - started, **result.statistics())
    return result
