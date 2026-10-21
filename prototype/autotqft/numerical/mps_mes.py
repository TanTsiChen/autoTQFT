"""Finite-MPS entropy candidates using native contractions and SciPy search.

Renyi-2 caches Tr(rho_ij rho_kl); von Neumann entropy caches charge-resolved
Schmidt coefficient blocks. Neither constructs a physical reduced density
matrix. TeNPy supplies overlaps, coherent sums and charge-block contractions;
SciPy supplies factorizations and constrained optimization. All attempts remain
observations; no MES-basis selection or topological verdict is made.
"""

from copy import copy
import itertools
import math
import time

import numpy as np
from scipy import linalg, optimize

from autotqft.numerical import mps, schmidt
from autotqft.numerical.basis import _factor_indices
from autotqft.numerical.precision import double_array, require_double_dtype


def combine(states, coefficients, *, cutoff=1e-15):
    """A native coherent sum in matching physical coordinates and charges.

    Coefficients multiply the full native states, including their stored norms.
    The result is a native canonical MPS; its norm is retained, not forced to one.
    ``cutoff`` is MPS.add's native SVD cutoff (default 1e-15); zero disables it.
    Addition can enlarge the bonds. Tensor charge conventions are aligned using
    native gauge_total_charge on private metadata, without changing physical charge.
    Different physical sectors/coordinates are not converted. Source data are
    unchanged; there is no solve, compression sweep or phase assessment.
    """
    states = list(states)
    coefficients = double_array(coefficients, 'MPS combination coefficients')
    if coefficients.shape != (len(states),) or not np.all(np.isfinite(coefficients)):
        raise ValueError('Supply one finite coefficient per native MPS.')
    if cutoff is not None and (not math.isfinite(cutoff) or cutoff < 0):
        raise ValueError('Use a nonnegative native addition cutoff, or None.')
    selected = []
    for state, coefficient in zip(states, coefficients):
        require_double_dtype(state.dtype, 'Native MPS')
        if state.bc != 'finite':
            raise ValueError('Supply finite native MPS in matching physical coordinates.')
        if coefficient != 0:
            selected.append((state, coefficient))
    if not selected:
        raise ValueError('An MPS combination requires nonzero coefficients.')
    state, coefficient = selected[0]
    if len(selected) == 1:
        state = state.copy()
        # A scalar phase preserves canonicality; its magnitude belongs in the
        # native norm. No full-chain SVD is needed for this exact operation.
        state.set_B(0, state.get_B(0, form=None)*(coefficient/abs(coefficient)), form=state.form[0])
        state.norm *= abs(coefficient)
        return state
    for index, (state, coefficient) in enumerate(selected):
        # Native gauge_total_charge replaces tensor/leg metadata, sharing the
        # numerical blocks. Follow TeNPy's own _gauge_compatible_vL_vR pattern:
        # detach the MPS and its tensor list, not every input amplitude array.
        prepared = copy(state)
        prepared._B = prepared._B[:]
        prepared.gauge_total_charge(prepared.get_total_charge())
        selected[index] = (prepared, coefficient)
    state, coefficient = selected[0]
    state = state.add(selected[1][0], coefficient, selected[1][1], cutoff=cutoff)
    for other, coefficient in selected[2:]:
        state = state.add(other, 1., coefficient, cutoff=cutoff)
    return state


def _gram(states):
    q = len(states)
    dtype = np.result_type(*[s.dtype for s in states], *[np.asarray(s.norm).dtype for s in states])
    gram = np.empty((q, q), dtype)
    for i in range(q):
        for j in range(i, q):
            gram[i, j] = states[i].overlap(states[j])
            gram[j, i] = gram[i, j].conjugate()
    return gram


def _purity_tensor(states, bond, observe):
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.mps import MPSEnvironment
    q = len(states)
    left, right = {}, {}
    dtype = np.result_type(*[s.dtype for s in states], *[np.asarray(s.norm).dtype for s in states])
    gram = np.empty((q, q), dtype)
    observe(phase='contraction_start', pairs=q*q)
    if q == 1:
        # There is no interference term to cache: native stored Schmidt data
        # already supplies the only entropy. Avoid bond-matrix products.
        gram[0, 0] = states[0].overlap(states[0])
        entropy = states[0].entanglement_entropy(n=2, bonds=[bond])[0]
        tensor = np.full((1, 1, 1, 1), math.exp(-entropy)*abs(gram[0, 0])**2,
                         dtype)
        observe(phase='contraction_return', pairs=1)
        return tensor, gram
    for i, j in itertools.product(range(q), repeat=2):
        env = MPSEnvironment(states[j], states[i])
        left[j, i] = env.get_LP(bond, store=False).transpose(['vR*', 'vR'])
        right[i, j] = (env.get_RP(bond-1, store=False).transpose(['vL', 'vL*'])
                       .scale_axis(states[i].get_SL(bond), 0)
                       .scale_axis(states[j].get_SL(bond), 1)
                       * (states[i].norm*np.conj(states[j].norm)))
        gram[j, i] = npc.inner(left[j, i], right[i, j],
                              axes=([0, 1], [1, 0]), do_conj=False)
        observe(phase='contraction_pair', completed=i*q+j+1, total=q*q)
        del env
    tensor = np.empty((q,)*4, dtype)
    # Tr(R_ij L_jk R_kl L_li). Reuse each matrix product across the opposite
    # pair index, with at most 2q temporary native matrices; keep charge blocks.
    for i in range(q):
        for k in range(i, q):
            a = [npc.tensordot(right[i, j], left[j, k], axes=(1, 0)) for j in range(q)]
            b = a if i == k else [npc.tensordot(right[k, ell], left[ell, i], axes=(1, 0))
                                  for ell in range(q)]
            for j, ell in itertools.product(range(q), repeat=2):
                value = npc.inner(a[j], b[ell], axes=([0, 1], [1, 0]), do_conj=False)
                tensor[i, j, k, ell] = tensor[k, ell, i, j] = value
            observe(phase='contraction_block', left=i, right=k)
    observe(phase='contraction_return', pairs=q*q)
    return tensor, gram


def _objective(tensor):
    q = tensor.shape[0]

    def evaluate(x):
        raw = x[:q]+1j*x[q:]
        norm = np.linalg.norm(raw)
        if not math.isfinite(norm) or norm == 0:
            raise ValueError('Entropy requires finite nonzero coefficient coordinates.')
        c = raw/norm
        purity = float(np.einsum('i,j,k,l,ijkl->', c, c.conj(), c, c.conj(), tensor).real)
        if not math.isfinite(purity) or purity <= 0:
            raise FloatingPointError('Invalid positive purity in the native MPS contraction.')
        derivative = (np.einsum('i,k,l,imkl->m', c, c, c.conj(), tensor)
                      + np.einsum('i,j,k,ijkm->m', c, c.conj(), c, tensor))
        gradient = -2*(derivative-2*purity*c)/(norm*purity)
        return -math.log(purity), np.r_[gradient.real, gradient.imag]

    return evaluate


def _schmidt_coefficients(states, bond):
    """Coefficient blocks on the union of native left/right Schmidt bases.

    The caller supplies the already materialized stable physical frame. Native
    cross environments are Gram matrices of its Schmidt vectors. PSD square
    roots embed their union without an inverse or a singular-value cutoff.
    Roundoff-negative Gram eigenvalues contribute zero; every positive value
    is retained. The original tensors, norms and charge metadata are unchanged.
    This changes neither the physical span nor the selected cut.
    """
    from tenpy.networks.mps import MPSEnvironment
    q = len(states)
    dtype = np.result_type(*[s.dtype for s in states], *[np.asarray(s.norm).dtype for s in states])
    first = states[0]
    left = first.get_B(0, form=None).get_leg('vL')
    right = first.get_B(first.L-1, form=None).get_leg('vR')
    aligned = []
    for state in states:
        prepared = copy(state)
        prepared._B = prepared._B[:]
        prepared.gauge_total_charge(None, left, right)
        aligned.append(prepared)
    legs = [state.get_B(bond, form=None).get_leg('vL') for state in aligned]
    charges = sorted({tuple(charge) for leg in legs for charge in leg.charges})
    groups = []
    for charge in charges:
        parts = [[i for i, row in enumerate(leg.charges) if tuple(row) == charge] for leg in legs]
        indices = [np.concatenate([np.arange(leg.slices[i], leg.slices[i+1]) for i in chosen])
                   if chosen else np.empty(0, np.int64) for leg, chosen in zip(legs, parts)]
        offsets = np.r_[0, np.cumsum([len(row) for row in indices])]
        size = int(offsets[-1])
        groups.append(dict(parts=parts, indices=indices, offsets=offsets,
                           left=np.zeros((size, size), dtype), right=np.zeros((size, size), dtype)))
    for i, bra in enumerate(aligned):
        for j in range(i, q):
            env = MPSEnvironment(bra, aligned[j])
            pair = [env.get_LP(bond, store=False).transpose(['vR*', 'vR']),
                    env.get_RP(bond-1, store=False).transpose(['vL*', 'vL'])]
            for group in groups:
                for key, native in zip(('left', 'right'), pair):
                    a0 = int(group['offsets'][i])
                    for a in group['parts'][i]:
                        na = int(legs[i].slices[a+1]-legs[i].slices[a])
                        b0 = int(group['offsets'][j])
                        for b in group['parts'][j]:
                            nb = int(legs[j].slices[b+1]-legs[j].slices[b])
                            value = native.get_block([a, b])
                            if value is not None:
                                group[key][a0:a0+na, b0:b0+nb] = value
                                if i != j:
                                    group[key][b0:b0+nb, a0:a0+na] = value.conj().T
                            del value
                            b0 += nb
                        a0 += na
            del pair, env, native
    blocks = []
    for group in groups:
        roots = []
        for key in ('left', 'right'):
            gram = group.pop(key)
            values, vectors = linalg.eigh(gram, driver='evd')
            roots.append(np.sqrt(np.maximum(values, 0.))[:, None]*vectors.conj().T)
            del gram, values, vectors
        size = roots[0].shape[0]
        block = np.empty((size, size, q), dtype)
        for i, state in enumerate(aligned):
            selected = slice(group['offsets'][i], group['offsets'][i+1])
            weights = state.get_SL(bond)[group['indices'][i]]*state.norm
            block[:, :, i] = (roots[0][:, selected]*weights) @ roots[1][:, selected].T
        blocks.append(block)
        del roots, block
    return blocks


def _von_neumann_objective(states, bond, transform):
    """S1 in a fixed stable native span, without per-iteration MPS addition."""
    q = len(states)
    if q == 1:
        # The native Schmidt spectrum already represents this only ray.
        entropy = float(states[0].entanglement_entropy(n=1, bonds=[bond])[0])

        def single(x):
            if not np.all(np.isfinite(x)) or np.linalg.norm(x) == 0:
                raise ValueError('Entropy requires finite nonzero coefficient coordinates.')
            return entropy, np.zeros_like(x)

        return single
    objective = schmidt._von_neumann_objective(_schmidt_coefficients(states, bond))

    def evaluate(x):
        point = transform @ (x[:q]+1j*x[q:])
        entropy, gradient = objective(np.r_[point.real, point.imag])
        gradient = transform.conj().T @ (gradient[:q]+1j*gradient[q:])
        return entropy, np.r_[gradient.real, gradient.imag]

    return evaluate


def minimize_entropy(states, basis, *, region, trunc_params=None, starts=16, seed=0,
                     initial=None, gradient_tolerance=1e-8, max_iterations=400,
                     addition_cutoff=1e-15, observer=None, n=2):
    """Search complex rays in a supplied finite native-MPS span and graded cut.

    n=2 preserves the cached Renyi-2 search. n=1 explicitly minimizes von
    Neumann entropy through native Schmidt coefficient blocks and their analytic
    derivative. S1 requires an SVD at each evaluation; it is
    a different objective, not an automatic refinement of S2 or a physical
    acceptance test. Both searches use the whole supplied span.

    Inputs are canonical MPS in the same physical basis and compatible native
    charge representation. prepare_cut supplies the single adjustable swap
    preparation; refinement starts from the original inputs. Its truncation
    can change the span and is reported separately from optimizer convergence.

    Native sums construct an orthonormal working frame before objective caching,
    avoiding cancellation from whitening a nearly dependent quartic tensor.
    SciPy Cholesky/triangular solves own that coordinate change. Numerically
    dependent inputs are rejected rather than silently dropping a state.
    The returned native ``frame``, ``basis`` and complex ``coordinates`` define
    actual candidate rays through combine(frame, coordinates[:, column]). The
    frame uses the region-first order; input and output coordinates differ.
    No inverse coefficients on ill-conditioned input states are required.

    ``initial`` columns, when supplied, refer to the original input states
    including their stored norms, and replace seeded random starts.
    ``addition_cutoff`` is native MPS.add's numerical SVD cutoff, distinct from
    swap trunc_params and the SciPy gradient tolerance. It applies to physical
    frame preparation; S1 evaluations introduce no further MPS-addition cutoff.
    Reliable defaults need not be selected anew per call. S2 uses cached native
    purity contractions; S1 caches charge-resolved Schmidt coefficient blocks
    after the same stable physical frame preparation. A selected
    ray can independently be reconstructed with
    combine(frame, coordinates[:, column]) and measured with mps.entropy on the
    returned prefix/basis. Search does not reconstruct a whole MPS per return.

    Iteration observations include native iteration/evaluation counts, gradient
    norm, SciPy's constrained ``optimizer_optimality`` (maximum Lagrangian-gradient
    component) and ``normalization_constraint_violation``. They use already
    computed optimizer values without another native contraction. These are
    progress diagnostics, not physical accuracy or a stopping policy.

    Native success, small gradients and agreement of two contractions do not
    establish isolated minima, a complete MES basis, ground-space coverage or
    topological order. Flat, maximum and incomplete returns stay inspectable.
    Fermionic entropy has physical meaning in an appropriate parity sector;
    this function does not select that scientific subspace. It does not compare
    to a target TQFT or force independent minima to be orthogonal.
    """
    started = time.perf_counter()
    if isinstance(n, bool) or n not in (1, 2):
        raise ValueError('Select n=1 (von Neumann) or n=2 (Renyi-2) for MES search.')
    states = list(states)
    region = _factor_indices(region)
    q = len(states)
    if q == 0:
        raise ValueError('Supply a nonempty set of native candidate states.')
    if not math.isfinite(gradient_tolerance) or gradient_tolerance <= 0:
        raise ValueError('Use a positive finite optimizer gradient tolerance.')
    if not isinstance(max_iterations, (int, np.integer)) or max_iterations < 1:
        raise ValueError('Use a positive integer iteration count.')
    if not isinstance(starts, (int, np.integer)) or starts < 1:
        raise ValueError('Use a positive integer number of random starts.')
    if initial is not None:
        initial = double_array(initial, 'Initial MPS MES coefficients')
        if (initial.ndim != 2 or initial.shape[0] != q or initial.shape[1] < 1
                or not np.all(np.isfinite(initial))):
            raise ValueError('Supply finite initial coefficients on the input MPS states.')
    source_norms = np.asarray([state.norm for state in states], np.complex128)
    if np.any(source_norms == 0) or not np.all(np.isfinite(source_norms)):
        raise ValueError('Each candidate must represent a finite nonzero physical ray.')
    observation_failures = 0

    def observe(**event):
        nonlocal observation_failures
        if observer is not None:
            try:
                observer(event)
            except Exception:
                observation_failures += 1

    prepared, movements = [], []
    for number, state in enumerate(states):
        observe(phase='cut_start', candidate=number)
        cut, ordered_basis, movement = mps.prepare_cut(
            state, basis, region=region, trunc_params=trunc_params,
            observer=lambda event: observe(candidate=number, **event))
        cut.norm = 1.
        prepared.append(cut)
        movements.append(movement)
    input_gram = _gram(prepared)
    weights = linalg.eigvalsh(input_gram)
    if weights[0] <= np.finfo(np.float64).eps*q*weights[-1]:
        raise ValueError('Cut-prepared candidate span is numerically dependent; '
                         'check candidate independence and rearrangement truncation.')
    upper = linalg.cholesky(input_gram, lower=False)
    transform = linalg.solve_triangular(upper, np.eye(q))
    observe(phase='frame_start', count=q)
    frame = []
    for column in range(q):
        frame.append(combine(prepared, transform[:, column], cutoff=addition_cutoff))
        observe(phase='frame_column', completed=column+1, total=q)
    del prepared, cut
    try:
        if n == 2:
            tensor, frame_gram = _purity_tensor(frame, movements[0]['bond'], observe)
        else:
            frame_gram = _gram(frame)
    except Exception as exc:
        observe(phase='contraction_failure', error=str(exc))
        raise
    # Remaining measured frame roundoff is well-conditioned; account for it
    # in coefficient normalization and return coordinates on the actual MPS.
    metric_root = linalg.cholesky(frame_gram, lower=False)
    metric_inverse = linalg.solve_triangular(metric_root, np.eye(q))
    if n == 2:
        tensor = np.einsum('ia,jb,kc,ld,ijkl->abcd', metric_inverse, metric_inverse.conj(),
                           metric_inverse, metric_inverse.conj(), tensor, optimize=True)
        objective = _objective(tensor)
    else:
        objective = _von_neumann_objective(frame, movements[0]['bond'], metric_inverse)
    evaluation_seconds = 0.

    def evaluate(x):
        nonlocal evaluation_seconds
        before = time.perf_counter()
        result = objective(x)
        evaluation_seconds += time.perf_counter()-before
        return result
    if initial is None:
        rng = np.random.default_rng(seed)
        seeds = rng.normal(size=(q, starts))+1j*rng.normal(size=(q, starts))
    else:
        seeds = metric_root @ upper @ (source_norms[:, None]*initial)
    norms = np.linalg.norm(seeds, axis=0)
    if np.any(norms == 0) or not np.all(np.isfinite(norms)):
        raise ValueError('Initial coefficients must define finite nonzero rays.')
    seeds /= norms
    if q == 1:
        seeds = seeds[:, :1]
    unit_norm = optimize.NonlinearConstraint(
        lambda x: np.dot(x, x), 1., 1., jac=lambda x: 2*x[None, :],
        hess=lambda x, multipliers: 2*multipliers[0]*np.eye(2*q))
    prepared_at = time.perf_counter()
    entropy_key = 'renyi2_nats' if n == 2 else 'von_neumann_nats'
    coordinates, attempts = [], []
    for number, c in enumerate(seeds.T):
        observe(phase='search_start', attempt=number)

        def callback(intermediate_result):
            observe(phase='iteration', attempt=number,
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
        c = metric_inverse @ (c/np.linalg.norm(c))
        coordinates.append(c)
        attempt = {entropy_key: float(result.fun), 'entropy_nats': float(result.fun),
                   'optimizer_success': bool(result.success), 'status': int(result.status),
                   'message': str(result.message), 'iterations': int(result.nit), 'evaluations': int(result.nfev),
                   'gradient_norm': float(np.linalg.norm(result.grad)),
                   'normalization_constraint_error': float(np.dot(result.x, result.x)-1)}
        attempts.append(attempt)
        observe(phase='completed', attempt=number, **attempt)
    coordinates = np.column_stack(coordinates)
    return {'region': sorted(region), 'n': int(n), 'search_constraint': 'full_span',
            'basis': ordered_basis, 'bond': movements[0]['bond'],
            'frame': frame, 'frame_gram': frame_gram, 'coordinates': coordinates,
            'overlap': coordinates.conj().T @ frame_gram @ coordinates,
            'input_ray_gram': input_gram, 'input_frame_condition_number': float(np.sqrt(weights[-1]/weights[0])),
            'candidate_rearrangements': movements, 'addition_cutoff': addition_cutoff,
            'attempts': attempts, 'observation_failures': observation_failures,
            'timing_seconds': {'preparation': prepared_at-started,
                               'optimization': time.perf_counter()-prepared_at,
                               'objective_gradient': evaluation_seconds},
            'scope': 'Entropy candidates in the prepared finite MPS span and graded cut; no isolation, MES-basis completeness or phase assertion.'}
