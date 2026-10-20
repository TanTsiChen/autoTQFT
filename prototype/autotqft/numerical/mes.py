"""ED entropy-minimization candidates from explicit states and a physical cut.

SciPy owns QR, SVD and constrained minimization. This module supplies the
selected entropy and its derivative. A stationary optimizer return is not evidence
of an isolated minimum, a complete MES basis or topological order.
"""

import math
import time

import numpy as np
from scipy import linalg, optimize

from autotqft.numerical import vectors
from autotqft.numerical.basis import _factor_indices
from autotqft.numerical.precision import double_array


def _objective(blocks):
    # Contract the smaller reduced density matrix. Prepare each coefficient
    # layout once. This is also the independent check of cached candidates.
    blocks = [np.ascontiguousarray(b if b.shape[0] <= b.shape[1] else b.swapaxes(0, 1))
              for b in blocks]
    q = blocks[0].shape[2]
    flat = [b.reshape(-1, q) for b in blocks]

    def evaluate(x):
        z = x[:q]+1j*x[q:]
        norm = np.linalg.norm(z)
        if not math.isfinite(norm) or norm == 0:
            raise ValueError('Entropy requires a finite nonzero coefficient ray.')
        c = z/norm
        purity = 0.
        u = np.zeros(q, np.complex128)
        for b, a in zip(blocks, flat):
            m = b @ c
            rho = m @ m.conj().T
            purity += float(np.vdot(rho, rho).real)
            u += ((rho @ m).ravel().conj() @ a).conj()
        gradient = -4*(u-purity*c)/(purity*norm)
        return -math.log(purity), np.r_[gradient.real, gradient.imag]

    return evaluate


def _cached_objective(blocks):
    """Contract the physical replica-SWAP tensor once, then optimize in q.

    The caller has already orthonormalized the physical columns with QR; no
    ill-conditioned inverse Gram transformation acts on this quartic cache.
    Each support block is processed separately, releasing its cross-RDMs.
    """
    q = blocks[0].shape[2]
    tensor = np.zeros((q,)*4, np.result_type(*(b.dtype for b in blocks)))
    for block in blocks:
        b = block if block.shape[0] <= block.shape[1] else block.swapaxes(0, 1)
        rho = np.empty((q, q, b.shape[0], b.shape[0]), b.dtype)
        for i in range(q):
            for j in range(q):
                rho[i, j] = b[:, :, i] @ b[:, :, j].conj().T
        tensor += np.einsum('ijab,klba->ijkl', rho, rho, optimize=True)
        del rho

    def evaluate(x):
        z = x[:q]+1j*x[q:]
        norm = np.linalg.norm(z)
        if not math.isfinite(norm) or norm == 0:
            raise ValueError('Entropy requires a finite nonzero coefficient ray.')
        c = z/norm
        purity = float(np.einsum('i,j,k,l,ijkl->', c, c.conj(), c, c.conj(),
                                tensor).real)
        u = (np.einsum('i,k,l,imkl->m', c, c, c.conj(), tensor)
             + np.einsum('i,j,k,ijkm->m', c, c.conj(), c, tensor))
        gradient = -2*(u-2*purity*c)/(purity*norm)
        return -math.log(purity), np.r_[gradient.real, gradient.imag]

    return evaluate


def _von_neumann_objective(blocks):
    """S1 and its real-coordinate derivative on actual coefficient blocks.

    Contract [-log(rho_A)-S] |psi> through the native Schmidt decomposition.
    Exactly zero Schmidt weights contribute zero; no probability floor,
    inverse Gram transformation or finite-difference gradient is used.
    """
    q = blocks[0].shape[2]
    flat = [b.reshape(-1, q) for b in blocks]

    def evaluate(x):
        c = x[:q]+1j*x[q:]
        matrices = [b @ c for b in blocks]
        norm = sum(float(np.vdot(a, a).real) for a in matrices)
        if not math.isfinite(norm) or norm <= 0:
            raise ValueError('Entropy requires a finite nonzero physical ray.')
        entropy = 0.
        action = np.zeros(q, np.complex128)
        metric = np.zeros_like(action)
        for matrix, coefficients in zip(matrices, flat):
            try:
                u, singular, vh = linalg.svd(matrix, full_matrices=False,
                                             lapack_driver='gesdd')
            except linalg.LinAlgError:
                u, singular, vh = linalg.svd(matrix, full_matrices=False,
                                             lapack_driver='gesvd')
            probabilities = singular**2/norm
            weight = np.zeros_like(probabilities)
            positive = probabilities > 0
            weight[positive] = -np.log(probabilities[positive])
            entropy += float(np.dot(probabilities, weight))
            action += coefficients.conj().T @ ((u*(singular*weight)) @ vh).ravel()
            metric += coefficients.conj().T @ matrix.ravel()
        gradient = 2*(action-entropy*metric)/norm
        return entropy, np.r_[gradient.real, gradient.imag]

    return evaluate


def minimize_entropy(states, basis, *, region, indices=None, starts=16, seed=0,
                     initial=None, gradient_tolerance=1e-8, max_iterations=400,
                     observer=None, contraction='auto', n=2):
    """Search complex rays in the supplied span for low entropy.

    n=2 preserves the cached/direct Renyi-2 search; n=1 explicitly selects
    von Neumann minimization using native SVDs and the physical derivative.
    Measuring S1 on an S2 candidate is a different operation. Only these two
    objectives are supported. S1 uses direct contraction; contraction='cached'
    is inapplicable. Entropy order does not change the full-span search
    constraint or establish a more accurate modular matrix.

    ``initial``, if supplied, is a matrix of starting coefficients relative to
    the original columns; it replaces random starts. Otherwise ``starts``
    independent seeded complex rays are used. The columns must be numerically
    independent, but need not be normalized or orthogonal. Native pivoted QR
    chooses a stable orthonormal frame on the same physical basis/support.
    Candidate rays are ``result['frame'] @ result['coordinates']``. Slice the
    coordinates to select candidates; the original input columns are unchanged.
    No inverse map back to an ill-conditioned input frame is performed.

    Returns that ordinary frame array, candidate coordinates, every attempt, entropies and actual
    ray overlaps. Native convergence/gradient diagnostics do not select a MES
    basis, certify isolated minima or infer ground-space coverage. Compare
    restarts, cuts and relevant state precision before physical interpretation.
    Flat or incomplete searches remain inspectable. Fermionic cuts use the
    same grading as vectors.entropy; physical entropy requires definite parity.

    Defaults control numerical optimization, not physical acceptance. Optional
    ``observer`` receives start, native-iteration and completion records without
    extra observable evaluations. Iterations include native iteration/evaluation
    counts, gradient norm, SciPy's constrained ``optimizer_optimality`` (maximum
    Lagrangian-gradient component) and ``normalization_constraint_violation``.
    These describe optimization progress, not physical accuracy.
    Observer exceptions are counted separately in
    ``observation_failures`` and do not discard candidates; numerical errors
    still propagate. SciPy trust-constr enforces unit coefficient
    norm; an unconstrained scale direction must not hide a nonstationary ray
    behind a small coordinate gradient. No solve receipt or research session is used.

    ``contraction`` selects cached or direct purity evaluation. Auto caches
    larger cuts when the q^4 tensor is smaller than the physical blocks;
    direct remains an explicit lower-workspace path. The cache construction
    processes one charge/support block at a time. Every returned candidate
    includes a direct-contraction check for the cached S2 path, independent of
    optimizer tolerances. S1 has no purity cache or cached/direct comparison.
    """
    started = time.perf_counter()
    if isinstance(n, bool) or n not in (1, 2):
        raise ValueError('Select n=1 (von Neumann) or n=2 (Renyi-2) for MES search.')
    states = double_array(states, 'Selected ED columns')
    if states.ndim != 2 or not 0 < states.shape[1] <= states.shape[0]:
        raise ValueError('Supply a nonempty independent matrix of state columns.')
    if not math.isfinite(gradient_tolerance) or gradient_tolerance <= 0:
        raise ValueError('Use a positive finite optimizer gradient tolerance.')
    if not isinstance(max_iterations, (int, np.integer)) or max_iterations < 1:
        raise ValueError('Use a positive integer iteration count.')
    region = _factor_indices(region)
    q = states.shape[1]
    orthogonal, r, permutation = linalg.qr(states, mode='economic', pivoting=True)
    resolution = np.finfo(np.float64).eps*max(states.shape)*abs(r[0, 0])
    if np.any(abs(np.diag(r)) <= resolution):
        raise ValueError('Selected columns are numerically dependent; select an independent span.')
    blocks = vectors.schmidt_blocks(orthogonal, basis, region=region, indices=indices)
    if contraction not in ('auto', 'cached', 'direct'):
        raise ValueError('Select auto, cached or direct purity contraction.')
    if n == 1 and contraction == 'cached':
        raise ValueError('The quartic purity cache represents n=2, not von Neumann entropy.')
    if n == 1:
        contraction = 'direct'
    if contraction == 'auto':
        contraction = ('cached' if q > 1 and q**4 < sum(b.size for b in blocks)
                       and max(min(b.shape[:2]) for b in blocks) >= 32 else 'direct')
    direct = _objective(blocks) if n == 2 else _von_neumann_objective(blocks)
    objective = _cached_objective(blocks) if contraction == 'cached' else direct
    # These are additional construction arrays, not a full command estimate.
    cache_workspace = (np.dtype(orthogonal.dtype).itemsize *
                       (3*q*q*max(min(b.shape[:2])**2 for b in blocks)+2*q**4)
                       if contraction == 'cached' else 0)
    del blocks
    if initial is None:
        if not isinstance(starts, (int, np.integer)) or starts < 1:
            raise ValueError('Use a positive integer number of random starts.')
        rng = np.random.default_rng(seed)
        seeds = rng.normal(size=(q, starts))+1j*rng.normal(size=(q, starts))
    else:
        initial = double_array(initial, 'Initial MES coefficients')
        if (initial.ndim != 2 or initial.shape[0] != q or initial.shape[1] < 1
                or not np.all(np.isfinite(initial))):
            raise ValueError('Supply finite initial coefficients on the selected columns.')
        seeds = r @ initial[permutation]
    norms = np.linalg.norm(seeds, axis=0)
    if np.any(norms == 0) or not np.all(np.isfinite(norms)):
        raise ValueError('Initial coefficients must define finite nonzero rays.')
    seeds /= norms
    # There is only one physical ray in a one-dimensional span.
    if q == 1:
        seeds = seeds[:, :1]
    unit_norm = optimize.NonlinearConstraint(
        lambda x: np.dot(x, x), 1., 1., jac=lambda x: 2*x[None, :],
        hess=lambda x, multipliers: 2*multipliers[0]*np.eye(2*q))
    observation_failures = 0
    evaluation_seconds = 0.

    def evaluate(x):
        nonlocal evaluation_seconds
        before = time.perf_counter()
        result = objective(x)
        evaluation_seconds += time.perf_counter()-before
        return result

    def observe(**event):
        nonlocal observation_failures
        if observer is not None:
            try:
                observer(event)
            except Exception:
                observation_failures += 1

    prepared_at = time.perf_counter()
    entropy_key = 'renyi2_nats' if n == 2 else 'von_neumann_nats'
    coordinates, attempts = [], []
    for number, c in enumerate(seeds.T):
        observe(event='start', attempt=number)

        def callback(intermediate_result):
            observe(event='iteration', attempt=number,
                    iterations=int(intermediate_result.nit),
                    evaluations=int(intermediate_result.nfev),
                    gradient_norm=float(np.linalg.norm(intermediate_result.grad)),
                    optimizer_optimality=float(intermediate_result.optimality),
                    normalization_constraint_violation=float(intermediate_result.constr_violation),
                    **{entropy_key: float(intermediate_result.fun)})

        x0 = np.r_[c.real, c.imag]
        if q == 1:
            value, gradient = evaluate(x0)
            result = optimize.OptimizeResult(x=x0, fun=value, grad=gradient, success=True,
                                             status=0, message='One-dimensional span; no optimization.',
                                             nit=0, nfev=1)
        else:
            result = optimize.minimize(evaluate, x0, method='trust-constr', jac=True,
                                       constraints=unit_norm,
                                       callback=callback if observer is not None else None,
                                       options={'gtol': gradient_tolerance, 'maxiter': max_iterations})
        c = result.x[:q]+1j*result.x[q:]
        coordinates.append(c/np.linalg.norm(c))
        attempt = {entropy_key: float(result.fun), 'entropy_nats': float(result.fun),
                   'optimizer_success': bool(result.success),
                   'status': int(result.status), 'message': str(result.message),
                   'iterations': int(result.nit), 'evaluations': int(result.nfev),
                   'gradient_norm': float(np.linalg.norm(result.grad)),
                   'ray_gradient_norm': float(np.linalg.norm(result.grad)*np.linalg.norm(result.x)),
                   'normalization_constraint_error': float(np.dot(result.x, result.x)-1)}
        if n == 2:
            direct_value, direct_gradient = direct(result.x) if contraction == 'cached' else (result.fun, result.grad)
            attempt.update(direct_renyi2_nats=float(direct_value),
                           cached_direct_entropy_difference=float(result.fun-direct_value),
                           direct_ray_gradient_norm=float(np.linalg.norm(direct_gradient)*np.linalg.norm(result.x)))
        attempts.append(attempt)
        observe(event='completed', attempt=number, **attempt)
    coordinates = np.column_stack(coordinates)
    return {'region': sorted(region), 'n': int(n), 'search_constraint': 'full_span',
            'frame': orthogonal, 'coordinates': coordinates,
            'overlap': coordinates.conj().T @ coordinates,
            'input_frame_condition_number': float(np.linalg.cond(r)),
            'contraction': contraction,
            **({'purity_contraction': contraction} if n == 2 else {}),
            'cache_construction_workspace_bytes': int(cache_workspace),
            'attempts': attempts, 'observation_failures': observation_failures,
            'timing_seconds': {'preparation': prepared_at-started,
                               'optimization': time.perf_counter()-prepared_at,
                               'objective_gradient': evaluation_seconds},
            'scope': 'Entropy optimization candidates in the supplied span and graded cut; no isolation, MES-basis completeness or physical-phase assertion.'}
