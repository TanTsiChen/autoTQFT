"""Complete Clifford-block reference used only as a positive preconditioner.

The reference may omit explicitly accounted small terms. The eigensolver still
uses the full physical Hamiltonian and every reference block is represented.
Neither reference eigenvalues nor this inverse supply spectral-index evidence.
"""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import math
import time

import numpy as np
from scipy import linalg
from scipy.sparse.linalg import LinearOperator

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.matrix_free import exact_local_products, execution_threads, RUNTIME_ALLOWANCE_BYTES
from autotqft.realization.pauli_count import rational_pauli_terms
from autotqft.realization.numerical_precision import double_array, require_double_dtype


def _symplectic(a, b, n):
    mask = (1 << n)-1
    return (((a & mask) & (b >> n)).bit_count()+((a >> n) & (b & mask)).bit_count()) % 2


def commuting_symmetries(terms, n):
    """A complete maximal commuting subgroup of the binary Pauli centralizer."""
    pivots = {}
    for x, z in terms:
        row = z | (x << n)
        for pivot in sorted(pivots, reverse=True):
            if row & (1 << pivot):
                row ^= pivots[pivot]
        if row:
            pivots[row.bit_length()-1] = row
    pending = []
    for free in range(2*n):
        if free in pivots:
            continue
        vector = 1 << free
        for pivot in sorted(pivots):
            if (pivots[pivot] & vector).bit_count() % 2:
                vector ^= 1 << pivot
        pending.append(vector)
    chosen = []
    while pending:
        a = pending.pop(0)
        index = next((i for i, b in enumerate(pending) if _symplectic(a, b, n)), None)
        chosen.append(a)
        if index is not None:
            b = pending.pop(index)
            pending = [v ^ (a if _symplectic(v, b, n) else 0) ^
                       (b if _symplectic(v, a, n) else 0) for v in pending]
    mask = (1 << n)-1
    result = [(v & mask, v >> n) for v in chosen]
    if len(result) > n or any(_symplectic(a, b, n) for i, a in enumerate(chosen) for b in chosen[i+1:]):
        raise ValueError("Invalid commuting centralizer construction.")
    return result


def conjugate(pauli, gate):
    """Clifford conjugation of a canonical Hermitian Pauli, with its sign."""
    # scientific-ref:Aaronson_Gottesman_Clifford@quant-ph_0406196v5
    x, z = pauli
    kind, a, *rest = gate
    xa, za = (x >> a) & 1, (z >> a) & 1
    sign = 1
    if kind == 'h':
        sign = -1 if xa and za else 1
        if xa != za:
            x ^= 1 << a
            z ^= 1 << a
    elif kind == 's':
        sign = -1 if xa and za else 1
        z ^= xa << a
    elif kind == 'cx':
        b = rest[0]
        xb, zb = (x >> b) & 1, (z >> b) & 1
        sign = -1 if xa and zb and (xb ^ za ^ 1) else 1
        x ^= xa << b
        z ^= zb << a
    elif kind == 'swap':
        b = rest[0]
        if xa != (x >> b) & 1:
            x ^= (1 << a) | (1 << b)
        if za != (z >> b) & 1:
            z ^= (1 << a) | (1 << b)
    else:
        raise ValueError("Unknown Clifford gate.")
    return (x, z), sign


def diagonalizing_circuit(generators, n):
    """Move an independent commuting group to the first Z coordinates."""
    rows, circuit = list(generators), []
    def apply(gate):
        nonlocal rows
        rows = [conjugate(row, gate)[0] for row in rows]
        circuit.append(gate)
    for i in range(len(rows)):
        for j in range(i):
            if rows[i][1] & (1 << j):
                rows[i] = rows[i][0] ^ rows[j][0], rows[i][1] ^ rows[j][1]
        for j in range(i, n):
            if rows[i][0] & (1 << j):
                if rows[i][1] & (1 << j):
                    apply(('s', j))
                apply(('h', j))
        pivot = next(j for j in range(i, n) if rows[i][1] & (1 << j))
        if pivot != i:
            apply(('swap', i, pivot))
        for j in range(i+1, n):
            if rows[i][1] & (1 << j):
                apply(('cx', j, i))
        if rows[i] != (0, 1 << i):
            raise ValueError("Clifford elimination failed to isolate a generator.")
    return circuit


def _gate_runs(circuit):
    runs = []
    for gate in circuit:
        if gate[0] in ('cx', 'swap'):
            if not runs or runs[-1][0] != 'perm':
                runs.append(('perm', []))
            runs[-1][1].append(gate)
        elif gate[0] in ('h', 's'):
            runs.append(tuple(gate))
        else:
            raise ValueError("Unknown Clifford gate.")
    return runs


class CliffordTransform:
    """Full unitary action with exact fused permutations and disjoint columns.

    Only consecutive CX/SWAP gates are fused. H/S order and arithmetic remain
    unchanged. Cached row indices are exact integers; all state arithmetic is
    complex128, including complex intermediate Clifford coordinates for a real
    physical Hamiltonian. No BLAS work runs inside these column workers.
    """

    TASK_BYTES = 2 * 2**20

    @staticmethod
    def storage_estimate(n, circuit):
        return 8*(1 << n)*sum(kind == 'perm' for kind, _ in _gate_runs(circuit))

    def __init__(self, n, circuit):
        self.n = n
        self.thread_budget = execution_threads()
        self.maximum_workers = 1
        self.seconds = 0.
        self._executor = None
        self.steps = []
        rows = np.arange(1 << n, dtype=np.int64)
        for kind, data in _gate_runs(circuit):
            if kind != 'perm':
                self.steps.append((kind, data))
                continue
            permutation = rows.copy()
            for gate, a, b in data:
                bit_a, bit_b = 1 << (n-a-1), 1 << (n-b-1)
                if gate == 'cx':
                    indices = rows ^ (((rows & bit_a) != 0)*bit_b)
                else:
                    different = ((rows & bit_a) != 0) ^ ((rows & bit_b) != 0)
                    indices = rows ^ (different*(bit_a | bit_b))
                permutation = permutation[indices]
            permutation.setflags(write=False)
            self.steps.append(('perm', permutation))
        self.storage_bytes = sum(data.nbytes for kind, data in self.steps if kind == 'perm')

    def close(self):
        if self._executor is not None:
            self._executor.shutdown(wait=True)
            self._executor = None

    def _columns(self, vectors, inverse):
        result = np.array(vectors, dtype=np.complex128, order='C', copy=True)
        for kind, data in reversed(self.steps) if inverse else self.steps:
            if kind == 'perm':
                if inverse:
                    changed = np.empty_like(result)
                    changed[data] = result
                    result = changed
                else:
                    result = result[data]
                continue
            view = result.reshape(1 << data, 2, 1 << (self.n-data-1), result.shape[1])
            if kind == 's':
                view[:, 1] *= -1j if inverse else 1j
            else:
                left = view[:, 0].copy()
                np.add(left, view[:, 1], out=view[:, 0])
                np.subtract(left, view[:, 1], out=view[:, 1])
                view /= math.sqrt(2)
                del left
            # Do not keep the preceding full buffer alive through a view when
            # the next permutation allocates its replacement. With disjoint
            # columns, aggregate scratch stays within four complex blocks.
            del view
        return result

    def apply(self, vectors, *, inverse=False):
        vectors = double_array(vectors, "Clifford input")
        if vectors.ndim != 2 or vectors.shape[0] != 1 << self.n:
            raise ValueError("Clifford action needs full physical vector columns.")
        started = time.monotonic()
        columns = vectors.shape[1]
        workers = min(self.thread_budget, columns, max(1, vectors.size*16 // self.TASK_BYTES))
        self.maximum_workers = max(self.maximum_workers, workers)
        if workers <= 1:
            result = self._columns(vectors, inverse)
        else:
            result = np.empty(vectors.shape, dtype=np.complex128)
            def write_columns(i):
                a, b = columns*i//workers, columns*(i+1)//workers
                result[:, a:b] = self._columns(vectors[:, a:b], inverse)
            if self._executor is None:
                self._executor = ThreadPoolExecutor(max_workers=self.thread_budget)
            futures = []
            try:
                for i in range(workers):
                    futures.append(self._executor.submit(write_columns, i))
                for future in futures:
                    future.result()
            finally:
                # No worker may still write this result after return or failure.
                for future in futures:
                    if not future.cancelled():
                        future.exception()
        self.seconds += time.monotonic()-started
        return result


def transform(vectors, n, circuit, *, inverse=False):
    """Apply the full unitary basis change; no measurement or sector selection."""
    action = CliffordTransform(n, circuit)
    try:
        return action.apply(vectors, inverse=inverse)
    finally:
        action.close()


def _reverse(mask, n):
    return int(format(mask, '0'+str(n)+'b')[::-1], 2) if n else 0


def reference_plan(terms, n, *, max_block_dimension=256, max_sectors=4096):
    """Choose one completely enumerable reference by exact coefficient groups."""
    reference = dict(terms)
    weights = sorted({abs(c) for c in terms.values()})
    removed = Fraction()
    for threshold in [None, *weights]:
        if threshold is not None:
            dropped = [key for key, c in reference.items() if abs(c) == threshold]
            removed += sum((abs(reference.pop(key)) for key in dropped), Fraction())
        if not reference:
            break
        generators = commuting_symmetries(reference, n)
        sectors, block = 1 << len(generators), 1 << (n-len(generators))
        if block <= max_block_dimension:
            if sectors > max_sectors:
                raise ReferenceUnavailable("Complete reference block enumeration exceeds its allocation.")
            if removed > min(abs(c) for c in reference.values())/16:
                raise ReferenceUnavailable("Reference perturbation is too large for the acceleration policy.")
            circuit = diagonalizing_circuit(generators, n)
            transformed = defaultdict(Fraction)
            for pauli, coefficient in reference.items():
                for gate in circuit:
                    pauli, sign = conjugate(pauli, gate)
                    coefficient *= sign
                if pauli[0] & (sectors-1):
                    raise ValueError("Reference term changes a declared block label.")
                transformed[pauli] += coefficient
            return {'reference':reference, 'transformed':dict(transformed), 'circuit':circuit,
                    'rank':len(generators), 'sectors':sectors, 'block_dimension':block,
                    'perturbation_norm':removed, 'physical_dimension':1 << n}
    raise ReferenceUnavailable("No allocated complete Pauli reference is available.")


def block_matrix(plan, sector):
    """One complete reference block in the declared Clifford basis."""
    sectors, size, rank = plan['sectors'], plan['block_dimension'], plan['rank']
    if type(sector) is not int or not 0 <= sector < sectors:
        raise ValueError("Invalid reference sector.")
    bits, rows = size.bit_length()-1, np.arange(size, dtype=np.int64)
    result = np.zeros((size, size), dtype=np.complex128)
    for (x, z), coefficient in plan['transformed'].items():
        flip, sign = _reverse(x >> rank, bits), _reverse(z >> rank, bits)
        fixed = (_reverse(z & (sectors-1), rank) & sector).bit_count() % 2
        phase = (-1j)**(x & z).bit_count() * (-1 if fixed else 1)
        parity = np.bitwise_count(rows & sign) & 1
        result[rows, rows ^ flip] += float(coefficient)*phase*(1-2*parity.astype(np.int8))
    if not np.array_equal(result, result.conj().T):
        raise ValueError("Reference block lost numerical Hermiticity.")
    return result


def integer_block(plan, sector):
    """Exact real/imaginary integer numerators and a positive denominator."""
    sectors, size, rank = plan['sectors'], plan['block_dimension'], plan['rank']
    if type(sector) is not int or not 0 <= sector < sectors:
        raise ValueError("Invalid reference sector.")
    denominator = math.lcm(*(c.denominator for c in plan['transformed'].values()))
    coefficients = {p:int(c*denominator) for p, c in plan['transformed'].items()}
    if sum(abs(c) for c in coefficients.values()) >= 2**40:
        raise ReferenceUnavailable("Exact block coefficients exceed the integer kernel allocation.")
    real, imag = np.zeros((size, size), dtype=np.int64), np.zeros((size, size), dtype=np.int64)
    bits, rows = size.bit_length()-1, np.arange(size, dtype=np.int64)
    for (x, z), coefficient in coefficients.items():
        flip, mask = _reverse(x >> rank, bits), _reverse(z >> rank, bits)
        fixed = (_reverse(z & (sectors-1), rank) & sector).bit_count() % 2
        phase = ((x & z).bit_count()+2*fixed) % 4
        sign = (1-2*(np.bitwise_count(rows & mask) & 1).astype(np.int64))
        (real if phase % 2 == 0 else imag)[rows, rows ^ flip] += coefficient*sign*((1, -1, -1, 1)[phase])
    if not np.array_equal(real, real.T) or not np.array_equal(imag, -imag.T):
        raise ValueError("Exact reference block is not Hermitian.")
    return real, imag, denominator


def storage_estimate(plan):
    """Array upper estimate from the already chosen exact reference plan."""
    n = plan['physical_dimension'].bit_length()-1
    sectors, size = plan['sectors'], plan['block_dimension']
    stored = 16*sectors*size*size+8*sectors*size+CliffordTransform.storage_estimate(n, plan['circuit'])
    temporary = max(128*size*size, 64*plan['physical_dimension'])
    return {'storage_bytes': stored, 'setup_workspace_bytes': temporary,
            'estimated_peak_bytes': stored+temporary+RUNTIME_ALLOWANCE_BYTES}


class ReferenceInverse(LinearOperator):
    """Positive all-block scaling, not a replacement physical Hamiltonian."""

    def __init__(self, plan, *, dtype, memory_bytes, observer=None):
        require_double_dtype(dtype, "Reference preconditioner")
        self.plan = plan
        self.n = plan['physical_dimension'].bit_length()-1
        self.observer = observer
        sectors, size = plan['sectors'], plan['block_dimension']
        estimate = storage_estimate(plan)
        self.storage_bytes = estimate['storage_bytes']
        if estimate['estimated_peak_bytes'] > memory_bytes:
            raise ReferenceUnavailable("Complete reference eigenbases exceed their workspace allocation.")
        started = time.monotonic()
        self.clifford = CliffordTransform(self.n, plan['circuit'])
        self.vectors = np.empty((sectors, size, size), dtype=np.complex128)
        energies = np.empty((sectors, size))
        self.calls = 0
        self.action_seconds = 0.
        self._emit('reference_preconditioner_start', total=sectors, block_dimension=size,
                   physical_dimension=plan['physical_dimension'])
        for sector in range(sectors):
            matrix = block_matrix(plan, sector)
            values, vectors = linalg.eigh(matrix, check_finite=True, driver='evd')
            require_double_dtype(values.dtype, "Reference eigenvalues", real=True)
            require_double_dtype(vectors.dtype, "Reference eigenvectors")
            energies[sector], self.vectors[sector] = values, vectors
            defect = np.linalg.norm(self.vectors[sector].conj().T @ self.vectors[sector]-np.eye(size), 'fro')
            if not np.all(np.isfinite(energies[sector])) or not defect < 1e-8:
                raise ValueError("Reference preconditioner lost a complete orthonormal block.")
            if (sector+1) % 16 == 0 or sector+1 == sectors:
                self._emit('reference_preconditioner_blocks', completed=sector+1, total=sectors)
        scale = max(float(np.max(np.abs(energies))), np.finfo(float).tiny)
        offset = max(2*float(plan['perturbation_norm']), math.sqrt(np.finfo(float).eps)*scale)
        self.shift = float(np.min(energies))-offset
        self.weights = offset/(energies-self.shift)
        self.offset = offset
        if not np.all(np.isfinite(self.weights)) or not np.min(self.weights) > 0:
            raise ValueError("Reference inverse is not positive finite scaling.")
        self.setup_seconds = time.monotonic()-started
        super().__init__(dtype=np.dtype(dtype), shape=(plan['physical_dimension'],)*2)
        self._emit('reference_preconditioner_return', **self.statistics())

    def _emit(self, phase, **values):
        if self.observer is not None:
            try:
                self.observer({'phase':phase, **values})
            except Exception:
                pass

    def statistics(self):
        return {'method':'complete_clifford_reference_inverse', 'blocks':self.plan['sectors'],
                'block_dimension':self.plan['block_dimension'], 'dimension':self.shape[0],
                'storage_bytes':self.storage_bytes, 'setup_seconds':self.setup_seconds,
                'perturbation_norm_upper_bound':str(self.plan['perturbation_norm']),
                'reference_terms':len(self.plan['reference']), 'clifford_gates':len(self.plan['circuit']),
                'clifford_permutation_passes':sum(kind == 'perm' for kind, _ in self.clifford.steps),
                'clifford_storage_bytes':self.clifford.storage_bytes,
                'clifford_seconds':self.clifford.seconds,
                'transform_thread_budget':self.clifford.thread_budget,
                'maximum_transform_workers':self.clifford.maximum_workers,
                'shift':self.shift, 'action_calls':self.calls, 'action_seconds':self.action_seconds,
                'scope':'positive iterative scaling over every reference block; no physical sector removal or spectral-index evidence'}

    def _matvec(self, v):
        return self._matmat(np.asarray(v).reshape(self.shape[0], 1))[:, 0]

    def _matmat(self, v):
        started = time.monotonic()
        v = double_array(v, "Reference preconditioner input")
        complex_input = np.iscomplexobj(v)
        if self.dtype.kind == 'f' and complex_input:
            combined = np.concatenate((v.real, v.imag), axis=1)
        else:
            combined = v
        changed = self.clifford.apply(combined)
        blocks = changed.reshape(self.plan['sectors'], self.plan['block_dimension'], changed.shape[1])
        for i, basis in enumerate(self.vectors):
            blocks[i] = basis @ (self.weights[i, :, None]*(basis.conj().T @ blocks[i]))
        result = self.clifford.apply(changed, inverse=True)
        if self.dtype.kind == 'f':
            result = result.real
            if complex_input:
                result = result[:, :v.shape[1]]+1j*result[:, v.shape[1]:]
        self.calls += 1
        self.action_seconds += time.monotonic()-started
        return result


def prepare(document, *, dtype, memory_bytes, observer=None, max_block_dimension=256, max_sectors=4096):
    """Build all reference blocks or decline this optional acceleration."""
    model, products = exact_local_products(document, memory_bytes=memory_bytes, observer=observer)
    if any(model.spaces[s].dimension != 2 for s in model.assignment):
        raise ReferenceUnavailable("Reference preconditioning requires finite qubits.")
    terms = rational_pauli_terms(products)
    plan = reference_plan(terms, len(model.assignment), max_block_dimension=max_block_dimension,
                          max_sectors=max_sectors)
    return ReferenceInverse(plan, dtype=dtype, memory_bytes=memory_bytes, observer=observer)
