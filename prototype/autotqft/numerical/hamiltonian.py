"""A finite physical Hamiltonian, as local products, matrix-free action or MPO.

The lattice interpreter owns exact geometry and local definitions. This owner
lowers its ordered products with Jordan-Wigner signs once. ED and TeNPy consume
the same products; neither route stores the many-body Hamiltonian. Symmetry
charges are explicit local integer tables, not inferred from model names.
No solve request, scientific assessment, execution or storage protocol enters.
"""

from functools import lru_cache
from itertools import product
import math
from numbers import Integral

import numpy as np
import sympy as sp
from scipy.sparse.linalg import LinearOperator

from autotqft.numerical.basis import ProductBasis, charge_parity_weights
from autotqft.numerical import product_indices
from autotqft.numerical.precision import (
    CONSTRUCTION_TOLERANCE, REALNESS_TOLERANCE, double_array, local_matrix_norm_bound,
    require_double_dtype)


def _normalized_local(matrix):
    matrix = matrix.applyfunc(sp.simplify)
    entries = [entry for entry in matrix if entry != 0]
    # A tiny first entry must not inflate the other factor entries. Selection
    # uses magnitudes only; division and coefficient cancellation remain exact.
    pivot = max(entries, key=lambda value: abs(complex(value.evalf()))) if entries else None
    return (0, matrix) if pivot is None else (pivot, matrix/pivot)


def _combine(terms):
    """Combine proportional products without expanding their tensor matrices."""
    collected = {}
    local_cache = {}
    for coefficient, factors in terms:
        normalized = []
        for site, matrix in sorted(factors):
            matrix = sp.ImmutableMatrix(matrix)
            if matrix not in local_cache:
                local_cache[matrix] = _normalized_local(matrix)
            pivot, matrix = local_cache[matrix]
            if pivot == 0:
                coefficient = 0
                break
            coefficient *= pivot
            if matrix != sp.eye(matrix.rows):
                normalized.append((site, matrix))
        key = tuple(normalized)
        collected[key] = collected.get(key, 0)+coefficient
    result = []
    simplified = {}
    for factors, coefficient in collected.items():
        if coefficient not in simplified:
            simplified[coefficient] = sp.simplify(coefficient)
        coefficient = simplified[coefficient]
        if coefficient != 0:
            result.append((coefficient, factors))
    return tuple(result)


def _lower(model, basis, destination=None):
    parities = [sp.diag(*p) for p in basis.parities]

    @lru_cache(None)
    def occupation_word(space_name, states, operands):
        """Project a complete same-factor word, never its individual ladders."""
        space = model.spaces[space_name]
        columns = []
        for state in states:
            current = {state: sp.Integer(1)}
            for operator, winding, adjoint in reversed(operands):
                following = {}
                for ket, amplitude in current.items():
                    for bra, value in space.action(operator, ket, winding, adjoint).items():
                        following[bra] = following.get(bra, 0) + amplitude*value
                # Retain intermediate occupations outside the selected basis.
                current = {q: value for q, value in following.items() if value != 0}
            columns.append(current)
        # Boundary phases are exact numbers. Put their local entries in real/
        # imaginary form before product normalization; principal-root spellings
        # of the same phase must not hide exact adjoint cancellation.
        return sp.ImmutableMatrix(len(states), len(states),
            lambda i, j: sp.expand_complex(columns[j].get(states[i], 0)))

    @lru_cache(None)
    def placed(operand):
        site = operand.factor if destination is None else destination[operand.factor]
        space = model.spaces[operand.space]
        if not space.cycles or not any(operand.winding):
            matrix = space.matrix(operand.operator)
            if operand.adjoint:
                matrix = matrix.H
        else:
            # Boundary transport remains owned by the physical interpreter.
            columns = [space.action(operand.operator, j, operand.winding, operand.adjoint)
                       for j in range(space.dimension)]
            matrix = sp.ImmutableMatrix(space.dimension, space.dimension,
                                        lambda i, j: columns[j].get(i, 0))
        parts = []
        for odd in (False, True):
            part = sp.ImmutableMatrix(space.dimension, space.dimension, lambda i, j:
                matrix[i, j] if (space.parities[i] != space.parities[j]) == odd else 0)
            if part.is_zero_matrix is True:
                continue
            factors = {site: part}
            if odd:
                factors.update({i: parities[i] for i in range(site)
                                if parities[i] != sp.eye(parities[i].rows)})
            parts.append(factors)
        return parts

    lowered = []
    for term in model.terms:
        # Occupation spaces in the physical interpreter are bosonic. Their
        # words commute with other factors, including finite fermionic ones;
        # finite grading and JW strings continue through placed() unchanged.
        words = {}
        for operand in term.operators:
            if model.spaces[operand.space].dimension is None:
                words.setdefault(operand.factor, []).append(operand)
        factors = {(site if destination is None else destination[site]): occupation_word(
                       word[0].space, basis.states[site],
                       tuple((op.operator, op.winding, op.adjoint) for op in word))
                   for site, word in words.items()}
        current = [(term.coefficient, factors)]
        for operand in term.operators:
            if operand.factor in words:
                continue
            following = []
            for coefficient, left in current:
                for right in placed(operand):
                    factors = left.copy()
                    for axis, matrix in right.items():
                        factors[axis] = factors[axis]*matrix if axis in factors else matrix
                    following.append((coefficient, factors))
            current = following
        lowered.extend((coefficient, tuple(factors.items())) for coefficient, factors in current)

    # NumPy and native MPO construction accept complex local factors. Keep
    # each product intact; expanding Re/Im here creates up to 2**support terms.
    return _combine(lowered)


def _zero_operator(terms, dimensions):
    """Exact fallback for different factorizations of the same operator.

    The usual normalized-product cancellation is linear in the term count.
    Only unresolved expressions need this quadratic Hilbert-Schmidt contraction;
    no global matrix is constructed and no floating cancellation proves zero.
    """
    if not terms:
        return True
    def inner(left_f, right_f):
        left, right = dict(left_f), dict(right_f)
        value = sp.Integer(1)
        for site in left.keys() | right.keys():
            a = left.get(site, sp.eye(dimensions[site]))
            b = right.get(site, sp.eye(dimensions[site]))
            value *= sum(sp.conjugate(x)*y for x, y in zip(a, b))/dimensions[site]
            if value == 0:
                break
        return value

    # One exact nonzero inner product proves nonzero. Ordinary complex hopping
    # therefore avoids the quadratic fallback, without treating a sample as a
    # zero/Hermiticity proof.
    first = sum(c*inner(terms[0][1], f) for c, f in terms)
    if sp.simplify(first) != 0:
        return False
    total = 0
    for i, (left_c, left_f) in enumerate(terms):
        for j in range(i, len(terms)):
            right_c, right_f = terms[j]
            value = sp.conjugate(left_c)*right_c*inner(left_f, right_f)
            total += value if i == j else 2*sp.re(value)
    return sp.simplify(total) == 0


def _numeric(terms):
    result = []
    local_arrays = {}
    for coefficient, factors in terms:
        c = complex(coefficient.evalf())
        c = c.real if c.imag == 0 else c
        matrices = []
        for axis, matrix in factors:
            if matrix not in local_arrays:
                array = np.array(matrix.evalf(), dtype=np.complex128)
                if not np.all(np.isfinite(array)):
                    raise ValueError('Local Hamiltonian factors must be finite in double precision.')
                if not np.any(array.imag):
                    array = array.real.copy()
                array.setflags(write=False)
                local_arrays[matrix] = array
            matrices.append((axis, local_arrays[matrix]))
        if not np.isfinite(c):
            raise ValueError('Hamiltonian coefficients must be finite in double precision.')
        result.append((c, tuple(matrices)))
    return tuple(result)


def _remove_imaginary_residue(terms):
    """Take real parts of unresolved numerical residue once, before consumers.

    Known nonreal physical numbers survive at every scale. For unresolved
    expressions, SymPy's real/imaginary parts retain that distinction when
    possible. A local-product norm bound limits the *whole* numerical change;
    large real backgrounds cannot hide a local imaginary term. No tensor
    product is expanded and the unchanged real/known-complex path has no
    additional numerical evaluation.
    """
    def real_part(value):
        if value.is_real is not None or sp.im(value).is_zero is False:
            return value
        return sp.re(value)

    selected, error = [], 0.
    for coefficient, factors in terms:
        candidate = (real_part(coefficient), tuple(
            (site, matrix.applyfunc(real_part)) for site, matrix in factors))
        selected.append(candidate)
        if candidate == (coefficient, factors):
            continue
        (c, old), (d, new) = _numeric(((coefficient, factors), candidate))
        difference, scale = abs(c-d), abs(d)
        for (_, a), (_, b) in zip(old, new):
            difference = (difference*local_matrix_norm_bound(a)
                          + scale*local_matrix_norm_bound(a-b))
            scale *= local_matrix_norm_bound(b)
        error += difference
    if not np.isfinite(error) or error > REALNESS_TOLERANCE:
        return terms, 0.
    return tuple(selected), float(error)


def _charge_tables(basis, charges, moduli):
    if len(charges) != len(basis.factors):
        raise ValueError('Supply one integer local-charge table per physical factor.')
    tables = []
    for d, values in zip(basis.dimensions, charges):
        table = np.asarray(values)
        if table.ndim == 1:
            table = table[:, None]
        if table.ndim != 2 or table.shape[0] != d or not table.shape[1] or table.dtype.kind not in 'iu':
            raise ValueError('Local charges have shape (local dimension, number of charges).')
        tables.append(tuple(tuple(int(v) for v in row) for row in table))
    count = len(tables[0][0])
    moduli = (1,)*count if moduli is None else tuple(moduli)
    if (len(moduli) != count or any(not isinstance(m, Integral) or isinstance(m, bool) or m < 1
                                  for m in moduli)
            or any(len(row) != count for table in tables for row in table)):
        raise ValueError('Charge moduli use 1 for integer conservation, m>1 for Z_m.')
    moduli = tuple(int(m) for m in moduli)
    return tuple(tuple(_reduce_charge(row, moduli) for row in table) for table in tables), moduli


def _reduce_charge(values, moduli):
    return tuple(v if m == 1 else v % m for v, m in zip(values, moduli))


_compiled_charge_support = None
_COMPILED_CHARGE_SUPPORT_MIN_ROWS = 262144


def _compile_charge_support():
    """Compile ordered integer path traversal, not charge or solver decisions."""
    from numba import njit

    @njit(cache=True)
    def materialize(starts, children, root, length, count):
        rows = np.empty(count, np.int64)
        nodes = np.empty(length, np.int64)
        edges = np.empty(length, np.int64)
        prefixes = np.empty(length, np.int64)
        nodes[0], edges[0], prefixes[0] = root, starts[root], 0
        depth, written = 0, 0
        while depth >= 0:
            node, edge = nodes[depth], edges[depth]
            if edge == starts[node+1]:
                depth -= 1
                continue
            edges[depth] += 1
            child = children[edge]
            if child < 0:
                continue
            digit = edge-starts[node]
            value = prefixes[depth]*(starts[node+1]-starts[node])+digit
            if depth == length-1:
                rows[written] = value
                written += 1
            else:
                depth += 1
                nodes[depth], edges[depth], prefixes[depth] = child, starts[child], value
        assert written == count
        return rows

    return materialize


def _prepare(model, hermiticity_tolerance, occupations=None):
    """Lower the physical input and check the current Hermitian-method premise.

    Rejection concerns these ED/DMRG consumers, not general lattice-model
    validity or category unitarity. Do not symmetrize the supplied operator.
    """
    if not np.isfinite(hermiticity_tolerance) or hermiticity_tolerance < 0:
        raise ValueError('Use a finite nonnegative construction tolerance.')
    basis = ProductBasis.from_model(model, occupations=occupations)
    terms, imaginary_residue = _remove_imaginary_residue(_lower(model, basis))
    adjoint = [(sp.conjugate(c), tuple((i, a.H) for i, a in f)) for c, f in terms]
    difference = _combine((*terms, *((-c, f) for c, f in adjoint)))
    bound = sum(abs(c)*math.prod(local_matrix_norm_bound(a) for _, a in f)
                for c, f in _numeric(difference))
    if difference and _zero_operator(difference, basis.dimensions):
        bound = 0.
    # Removing a residue must not hide an adjoint defect. This triangle
    # bound includes its possible effect on the original numerical action.
    bound += 2*imaginary_residue
    if not np.isfinite(bound) or bound > hermiticity_tolerance:
        raise ValueError('Cannot establish Hermiticity for the current ED/DMRG methods: '
                         f'adjoint-difference bound {bound:g}, allowed {hermiticity_tolerance:g}.')
    return basis, terms, imaginary_residue, bound


def _conserved_products(products, basis, tables, moduli):
    grouped = {}
    zero = (0,)*len(moduli)
    for coefficient, factors in products:
        current = [(zero, coefficient, ())]
        for site, matrix in factors:
            parts = {}
            for i in range(matrix.rows):
                for j in range(matrix.cols):
                    if matrix[i, j] != 0:
                        q = _reduce_charge([a-b for a, b in zip(tables[site][i], tables[site][j])], moduli)
                        parts.setdefault(q, sp.zeros(matrix.rows))[i, j] = matrix[i, j]
            current = [(_reduce_charge([a+b for a, b in zip(old, q)], moduli), c,
                        (*f, (site, sp.ImmutableMatrix(part))))
                       for old, c, f in current for q, part in parts.items()]
        for q, c, f in current:
            grouped.setdefault(q, []).append((c, f))
    for q, terms in grouped.items():
        if q != zero and not _zero_operator(_combine(terms), basis.dimensions):
            raise ValueError('The Hamiltonian does not conserve the supplied local charges.')
    return _combine(grouped.get(zero, []))


class Hamiltonian:
    """Compile finite matrix-free ED action; own its arithmetic and Hermiticity.

    The adjoint-difference bound is absolute in input energy units (default
    1e-10), with no extensive-background normalization. The operator is never
    symmetrized. Exact source-defined imaginary couplings remain complex, even
    when tiny. Unresolved numerical imaginary residue may be removed under a
    1e-12 absolute local-product bound, with the change recorded at construction.
    Exactly cancelling imaginary products do not force complex ED.

    For unbounded bosonic spaces, supply explicit ``occupations`` as in
    ProductBasis.from_model. The action is J† H J for that retained product
    basis: complete same-site words act before projection. The physical model
    remains unchanged. Conservation of this finite action does not prove that
    its embedding is exact for the original infinite problem; establish sector
    support or cutoff accuracy for the calculation being interpreted.
    """

    def __init__(self, model, *, occupations=None, hermiticity_tolerance=CONSTRUCTION_TOLERANCE):
        self.basis, terms, imaginary_residue, bound = _prepare(model, hermiticity_tolerance, occupations)
        self.model = model
        conjugate = [(sp.conjugate(c), tuple((i, a.conjugate()) for i, a in f)) for c, f in terms]
        imaginary = _combine((*terms, *((-c, f) for c, f in conjugate)))
        real = _zero_operator(imaginary, self.basis.dimensions)
        if real and all(entry.is_real is True for _, f in terms for _, a in f for entry in a):
            # Imaginary coefficients can cancel between differently factored
            # real products. Remove that proven zero without expanding products.
            terms = _combine((sp.re(c), f) for c, f in terms)
        self.dtype = np.dtype(np.float64 if real else np.complex128)
        self._terms = terms
        self.products = _numeric(terms)
        self._product_dtype = np.result_type(self.dtype, *(
            np.result_type(c, *(a.dtype for _, a in f)) for c, f in self.products))
        self.construction = {'scalar_dtype': self.dtype.name,
            'hermiticity_difference_bound': float(bound),
            'hermiticity_tolerance': float(hermiticity_tolerance),
            'imaginary_residue_bound': imaginary_residue,
            'realness_tolerance': REALNESS_TOLERANCE,
            'product_count': len(terms)}

    def action(self):
        """Full product-coordinate LinearOperator; apply to vectors or columns."""
        dimensions = self.basis.dimensions
        products = []
        for coefficient, factors in self.products:
            local = []
            for axis, matrix in factors:
                diagonal = np.diagonal(matrix)
                if np.array_equal(matrix, np.diag(diagonal)):
                    # Compile the broadcast once. In particular, JW signs and
                    # density factors need no dense local matrix contraction.
                    shape = [1] * (len(dimensions) + 1)
                    shape[axis] = dimensions[axis]
                    diagonal = diagonal.reshape(shape)
                else:
                    diagonal = None
                local.append((axis, matrix, diagonal))
            products.append((coefficient, local))

        def apply(columns):
            columns = double_array(columns, 'Hamiltonian input')
            tensor = columns.reshape(*dimensions, -1)
            total = np.zeros(tensor.shape, dtype=np.result_type(columns.dtype, self._product_dtype))
            for coefficient, factors in products:
                value = tensor
                for axis, matrix, diagonal in factors:
                    if diagonal is not None:
                        value = value * diagonal
                    else:
                        value = np.moveaxis(np.tensordot(matrix, value, axes=(1, axis)), 0, axis)
                total += coefficient*value
            # A real operator can have a compact complex factorization. Native
            # contractions retain it; the proved-real action on real vectors
            # returns float64 to the real Hermitian solver.
            result = total.real if self.dtype.kind == columns.dtype.kind == 'f' else total
            return result.reshape(columns.shape)

        return LinearOperator((self.basis.dimension,)*2, dtype=self.dtype, matvec=apply, matmat=apply)

    def _sector_rows(self, tables, target, moduli):
        """Enumerate support after the operation establishes its physical premises."""
        if len(target) != len(moduli) or any(not isinstance(v, Integral) or isinstance(v, bool)
                                             for v in target):
            raise ValueError('Supply one exact target per conserved charge.')
        target = _reduce_charge(tuple(int(v) for v in target), moduli)
        zero = (0,)*len(moduli)
        prefix_bounds = [[(0, 0)]*len(moduli)]
        for table in tables:
            prefix_bounds.append([(low+min(values), high+max(values))
                                  for (low, high), values in zip(prefix_bounds[-1], zip(*table))])
        suffix = [{zero: 1} for _ in range(len(tables)+1)]
        for i in reversed(range(len(tables))):
            # Every valid suffix must be completable by the preceding prefix.
            # These componentwise bounds are necessary, not a replacement for
            # the exact joint-charge membership used during enumeration below.
            # A modular residue is feasible when its congruence class intersects
            # the integer interval; negative and noncanonical targets are valid.
            limits = [(t-high, t-low, m) for t, (low, high), m
                      in zip(target, prefix_bounds[i], moduli)]
            suffix[i] = {}
            for local in tables[i]:
                for tail, count in suffix[i+1].items():
                    total = _reduce_charge([a+b for a, b in zip(local, tail)], moduli)
                    if all(low <= q <= high if m == 1 else (q-low) % m <= high-low
                           for q, (low, high, m) in zip(total, limits)):
                        suffix[i][total] = suffix[i].get(total, 0)+count
        if target not in suffix[0]:
            raise ValueError('The requested charge sector is empty.')

        count = suffix[0][target]
        dtype = product_indices.dtype(self.basis.dimension)
        # Materialize each normal index directly into its final array. Exact
        # charge arithmetic stays in Python; the compiled walk only sees the
        # small graph of allowed local digits. Small or arbitrary-width
        # supports keep their Python path without loading a compiler.
        compiled = None
        global _compiled_charge_support
        if count >= _COMPILED_CHARGE_SUPPORT_MIN_ROWS and dtype is np.int64:
            if _compiled_charge_support is None:
                try:
                    _compiled_charge_support = _compile_charge_support()
                except ModuleNotFoundError as error:
                    if error.name != 'numba':
                        raise
            compiled = _compiled_charge_support
        if compiled is not None:
            levels, offset = [], 0
            for states in suffix:
                levels.append({q: offset+j for j, q in enumerate(states)})
                offset += len(states)
            starts, children = [], []
            for i, states in enumerate(levels):
                for q in states:
                    starts.append(len(children))
                    if i < len(tables):
                        children.extend(levels[i+1].get(
                            _reduce_charge([a-b for a, b in zip(q, local)], moduli), -1)
                            for local in tables[i])
            starts.append(len(children))
            rows = compiled(np.asarray(starts, np.int64), np.asarray(children, np.int64),
                            levels[0][target], len(tables), count)
            rows.setflags(write=False)
            return rows

        def enumerate_rows(i, prefix, remaining):
            if i == len(tables):
                yield prefix
            else:
                for digit, local in enumerate(tables[i]):
                    rest = _reduce_charge([a-b for a, b in zip(remaining, local)], moduli)
                    if rest in suffix[i+1]:
                        yield from enumerate_rows(i+1, prefix*len(tables[i])+digit, rest)

        rows = np.fromiter(enumerate_rows(0, 0, target), dtype=dtype, count=count)
        rows.setflags(write=False)
        return rows

    def sector(self, charges, target, *, moduli=None):
        """Return (matrix-free action, exact product indices) of a proven sector.

        charges[i][s] gives one integer or a sequence of simultaneous charges;
        target and moduli are sequences with one entry per charge, including
        for a single charge. Python and NumPy integers are accepted; Boolean
        and floating-point entries are not charge integers.
        moduli[j]=1 is U(1), m>1 is Z_m. For example,
        sector([[0, 1]]*N, [1], moduli=[2]) selects odd occupation parity on N
        two-level factors when this parity is conserved.
        Enumerate only compatible prefixes, not the ambient Hilbert space.
        Returned physical coordinates compose directly with vector save/measure.
        Translation reduction is the separate translations(...).sector(k) path.
        """
        tables, moduli = _charge_tables(self.basis, charges, moduli)
        products = _numeric(_conserved_products(self._terms, self.basis, tables, moduli))
        rows = self._sector_rows(tables, target, moduli)
        strides = [math.prod(self.basis.dimensions[i+1:]) for i in range(len(self.basis.factors))]
        compiled = None
        if (len(rows) >= 1024 and len(strides) <= 63
                and all(d == 2 for d in self.basis.dimensions)):
            from autotqft.numerical.local_products import row_products, binary_row_product
            from autotqft.numerical.binary_rows import compile_action
            terms = [binary_row_product(c, f, strides) for c, f in row_products(products)]
            compiled = compile_action(terms, rows, rows, np.ones(len(rows), np.int64),
                np.arange(len(rows), dtype=np.int64), np.ones(len(rows), np.float64),
                sites=len(strides), dtype=self._product_dtype)
        if len(rows) >= 1024 and compiled is None:
            from autotqft.numerical.local_products import row_products
            from autotqft.numerical.product_rows import compile_action
            compiled = compile_action(row_products(products), rows, strides, self._product_dtype)
        if compiled is not None:
            def apply(columns):
                columns = double_array(columns, 'Sector Hamiltonian input')
                result = compiled(columns.reshape(len(rows), -1))
                if self.dtype.kind == columns.dtype.kind == 'f':
                    result = result.real
                return result.reshape(columns.shape)
            return LinearOperator((len(rows),)*2, dtype=self.dtype, matvec=apply, matmat=apply), rows
        channels = []
        for coefficient, factors in products:
            choices = []
            for site, matrix in factors:
                d = len(matrix)
                options = []
                for shift in range(d):
                    amplitudes = matrix[(np.arange(d)+shift) % d, np.arange(d)]
                    if np.any(amplitudes):
                        options.append((site, shift, amplitudes))
                choices.append(options)
            channels.extend((coefficient, choice, all(shift == 0 for _, shift, _ in choice))
                            for choice in product(*choices))

        def apply(columns):
            columns = double_array(columns, 'Sector Hamiltonian input')
            values = columns.reshape(len(rows), -1)
            result = np.zeros(values.shape, dtype=np.result_type(columns.dtype, self._product_dtype))
            # Chunking bounds temporary coordinates, not the physical request.
            for start in range(0, len(rows), 16384):
                source = rows[start:start+16384]
                for coefficient, factors, diagonal in channels:
                    destination = None if diagonal else source.copy()
                    weight = np.full(len(source), coefficient, dtype=self._product_dtype)
                    for site, shift, amplitudes in factors:
                        digits = product_indices.digits(source, strides[site], len(amplitudes))
                        if shift:
                            change = (((digits+shift) % len(amplitudes))-digits).astype(rows.dtype)
                            destination += change*strides[site]
                        weight *= amplitudes[digits]
                    nonzero = weight != 0
                    # Construction proved charge conservation and enumerated
                    # the complete sector. Each fixed cyclic-shift channel is
                    # injective. Diagonal channels already have known rows.
                    if diagonal:
                        target = result[start:start+len(source)]
                        locations = nonzero
                    else:
                        target = result
                        locations = np.searchsorted(rows, destination[nonzero])
                    target[locations] += weight[nonzero, None]*values[start:start+len(source)][nonzero]
            if self.dtype.kind == columns.dtype.kind == 'f':
                result = result.real
            return result.reshape(columns.shape)

        return LinearOperator((len(rows),)*2, dtype=self.dtype, matvec=apply, matmat=apply), rows

    def translations(self, axes, *, charges=None, target=None, moduli=None):
        """Prepare ordinary translations, optionally at fixed diagonal charges.

        Return a reusable physical translation space. Its sector(momenta)
        returns (matrix-free LinearOperator, momentum coordinates). Pass the
        action to ed.solve; coordinates.expand(columns) gives physical columns
        on coordinates.indices, suitable for vectors.save/entropy/MES. Their
        compress() supplies warm-start coefficients in the same selected block.

        Positive one-cell translation has eigenvalue exp(+2*pi*i*k/L).
        Axes are Python or NumPy integers and must be periodic; charges have
        exactly the sector() convention.
        Hamiltonian/label checks precede support enumeration. Orbit construction
        checks invariance of the selected physical support: translation may
        permute local equations without fixing each charge component. These
        checks and orbits are shared across momenta. Other blocks are not solved.
        A real H can have both real and complex momentum actions. Solve those
        in separate Python processes: initialized PETSc cannot switch scalar
        builds. Their expanded physical arrays compose normally with vectors.
        Magnetic/gauge-compensated translations require a separate physical
        action; a periodic label does not prove ordinary translation symmetry.
        """
        from autotqft.numerical.translations import TranslationSpace
        axes = tuple(axes)
        geometry = self.model.geometry
        if (not axes or any(not isinstance(a, Integral) or isinstance(a, bool)
                            or not 0 <= a < geometry.dimension for a in axes)
                or len(set(axes)) != len(axes) or any(not geometry.periodic[a] for a in axes)):
            raise ValueError('Select distinct periodic translation axes.')
        axes = tuple(int(a) for a in axes)
        if charges is None:
            if target is not None or moduli is not None:
                raise ValueError('Supply local charges with their target/moduli.')
            tables = None
        else:
            if target is None:
                raise ValueError('Supply a target for the selected diagonal charges.')
            tables, moduli = _charge_tables(self.basis, charges, moduli)
        periods = tuple(geometry.shape[a] for a in axes)
        orders = []
        for axis in axes:
            order = tuple(geometry.index[(tuple((x-int(a == axis)) % geometry.shape[a]
                                                for a, x in enumerate(cell)), name)]
                          for cell, name in geometry.factors)
            if any(self.basis.states[i] != self.basis.states[j] or
                   self.basis.parities[i] != self.basis.parities[j] for i, j in enumerate(order)):
                raise ValueError('Translation must preserve local physical labels and grading.')
            if any(i != j for i, j in enumerate(order)):
                destination = np.argsort(order).tolist()
                moved, _ = _remove_imaginary_residue(_lower(self.model, self.basis, destination))
                difference = _combine((*self._terms, *((-c, f) for c, f in moved)))
                if not _zero_operator(difference, self.basis.dimensions):
                    raise ValueError('The Hamiltonian is not invariant under this ordinary translation.')
            orders.append(order)
        if tables is None:
            products, rows = self.products, np.arange(self.basis.dimension)
        else:
            products = _numeric(_conserved_products(self._terms, self.basis, tables, moduli))
            rows = self._sector_rows(tables, target, moduli)
        return TranslationSpace(self.basis, rows, periods, orders, products, self.dtype)


def _real_storage(operator):
    """Drop an exactly zero imaginary buffer in a newly built native MPO.

    This checks the stored representation, not realness of the contracted
    operator. Complex tensors cannot in general be real-parted even for a
    real Hamiltonian. Source residue handling already belongs to _prepare;
    there is no second, gauge-dependent tensor tolerance here.
    """
    from tenpy.networks.mpo import MPO
    require_double_dtype(operator.dtype, 'Hamiltonian MPO')
    if operator.dtype.kind == 'f' or any(
            np.any(block.imag) for tensor in operator._W for block in tensor._data):
        return operator
    # MPO's constructor owns the final block copies. Use real views here;
    # astype also sets float64 for an empty (identically zero) tensor.
    tensors = [tensor.unary_blockwise(np.real).astype(np.float64, copy=False)
               for tensor in operator._W]
    return MPO(operator.sites, tensors, operator.bc, IdL=operator.IdL, IdR=operator.IdR,
               max_range=operator.max_range, explicit_plus_hc=operator.explicit_plus_hc,
               mps_unit_cell_width=operator.unit_cell_width)


def mpo(model, *, occupations=None, charges=None, moduli=None, hermiticity_tolerance=CONSTRUCTION_TOLERANCE,
        return_terms=False):
    """Build a native finite TeNPy MPOModel for the current Hermitian methods.

    This does not construct ED action, enumerate its basis or prove its global
    realness. Native MPO tensors determine the arithmetic actually used.
    Physical preparation establishes Hermiticity before native construction;
    TeNPy's structural test_sanity is not a Hermiticity check. The existing
    absolute adjoint-difference bound, default 1e-10 in input energy units,
    is independent of real/complex storage and does not symmetrize the input.
    Native state labels are digit strings; ProductBasis retains the physical
    labels. Charge sorting is disabled, so no hidden physical permutation
    enters saved MPS. JW strings are already present in the local products.
    TeNPy's MPOGraph owns assembly. Complex local factors remain compact;
    their tensor dtype need not equal the dtype of a proved-real full action.
    When charges determine the physical grading, retain the native
    charge_to_JW_parity map for subsequent MPS operations.

    ``occupations`` selects the same explicit J† H J representation as
    Hamiltonian, with complete same-site words acting before projection.
    Use ProductBasis.from_model(model, occupations=occupations) for the retained
    physical coordinates. This neither chooses a cutoff nor certifies it.

    The returned model.lat is TeNPy's ordered-site carrier, not the physical
    lattice. Obtain physical geometry, boundary conditions and regions from
    the input model.geometry and ProductBasis. Physical periodic couplings
    remain in H_MPO even though its tensor chain has finite open ends.

    With return_terms=True, return (native_model, native_TermList). The terms
    come from the same charge-homogeneous, JW-complete native containers used
    to build this MPO; they need no second compilation or JW insertion. Their
    operator names refer to native_model.H_MPO.sites. This optional small output
    supports local-product measurements; it does not expand the Hilbert space.
    """
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.site import Site
    from tenpy.networks.mpo import MPOGraph
    from tenpy.networks.terms import OnsiteTerms, MultiCouplingTerms
    from tenpy.models.model import MPOModel
    from tenpy.models.lattice import TrivialLattice

    basis, terms, _, _ = _prepare(model, hermiticity_tolerance, occupations)
    if charges is None:
        if moduli is not None:
            raise ValueError('Supply local charges with their moduli.')
        legs = [npc.LegCharge.from_trivial(d) for d in basis.dimensions]
        products = _numeric(terms)
    else:
        tables, moduli = _charge_tables(basis, charges, moduli)
        products = _numeric(_conserved_products(terms, basis, tables, moduli))
        info = npc.ChargeInfo(list(moduli))
        legs = [npc.LegCharge.from_qflat(info, table) for table in tables]
    sites = [Site(leg, state_labels=list(range(d)), sort_charge=False,
                  JW=np.diag(np.asarray(parity, dtype=np.float64)))
             for leg, d, parity in zip(legs, basis.dimensions, basis.parities)]
    if charges is not None:
        weights = charge_parity_weights(tables, moduli, basis.parities)
        if weights is not None:
            for site in sites:
                site.charge_to_JW_parity = weights.copy()
    onsite, couplings = OnsiteTerms(len(sites)), MultiCouplingTerms(len(sites))
    names = [{} for _ in sites]
    for coefficient, factors in products:
        term = []
        for site, matrix in factors:
            key = matrix.tobytes()
            if key not in names[site]:
                name = f'op{len(names[site])}'
                sites[site].add_op(name, matrix, need_JW=False, permute_dense=False)
                names[site][key] = name
            term.append((site, names[site][key]))
        if len(term) < 2:
            site, name = term[0] if term else (0, 'Id')
            onsite.add_onsite_term(coefficient, site, name)
        else:
            couplings.add_multi_coupling_term(coefficient, [i for i, _ in term],
                [name for _, name in term], switchLR='middle_op')
    if not products:
        onsite.add_onsite_term(0., 0, 'Id')
    graph = MPOGraph.from_terms((onsite, couplings), sites, 'finite', unit_cell_width=len(sites))
    lattice = TrivialLattice(sites, bc_MPS='finite', bc='open')
    # This native carrier supplies ordered sites, not the physical geometry.
    # Its one artificial unit cell is not a cylinder ring of width L. TeNPy's
    # None convention leaves that undefined instead of imposing its ring cap.
    lattice.N_sites_per_ring = None
    native = MPOModel(lattice, _real_storage(graph.build_MPO()))
    if return_terms:
        return native, onsite.to_TermList() + couplings.to_TermList()
    return native
