"""Entanglement subtraction, MES searches and conditional modular measurements.

Inputs are physical states, regions and explicit cycle/action conventions.
No model name, target category or stored benchmark answer is consumed.
Finite estimates and optimizer evidence do not establish a topological phase.
"""

from itertools import combinations
import math
import time

import numpy as np
from scipy import linalg, optimize

from autotqft.realization import observables as obs
from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.numerical_precision import MODULAR_INPUT_TOLERANCE, OVERLAP_CONSISTENCY_TOLERANCE, double_array


_MES_RAY_TOLERANCE = 1e-5
_MES_PURITY_RELATIVE_TOLERANCE = 1e-8
_MES_ORTHOGONALITY_TOLERANCE = 1e-8


def _observe(observer, phase, **values):
    if observer is not None:
        try:
            observer({'phase': phase, **values})
        except Exception:
            pass


def _frame(result, count):
    if type(count) is not int or not 1 <= count <= result.states.shape[1]:
        raise ValueError('Select a nonempty retained frame.')
    states = double_array(result.states[:, :count], 'Entanglement frame')
    tolerance = result.quality['tolerance']
    if np.linalg.norm(states.conj().T @ states-np.eye(count), 'fro') > 2*tolerance:
        raise ValueError('The supplied physical frame must be orthonormal.')
    return states, tolerance


def tee(result, count, *, regions, construction, memory_bytes=None):
    """Finite KP or LW entropy combination, with explicit geometry obligations.

    KP uses disjoint A,B,C in the disk construction: gamma=-I3.
    LW uses disjoint A,C and the two separated connecting pieces B of an
    annulus: gamma=I(A:C|B)/2. Factor sets alone cannot establish those shapes
    or the required separation from the correlation length.
    """
    if type(count) is not int or not 1 <= count <= result.states.shape[1]:
        raise ValueError('Select nonempty retained pure columns for TEE.')
    states = double_array(result.states[:, :count], 'TEE pure columns')
    tolerance = result.quality['tolerance']
    # Each subtraction concerns one pure state; different columns need not
    # be mutually orthogonal. Schmidt checks retain their normalization duty.
    indices = getattr(result, 'physical_indices', None)
    parities = obs.column_parities(result.model, states, tolerance, physical_indices=indices)
    def entropy(region):
        if indices is None:
            columns = obs.subsystem_columns(result.model, states, region)
            return [obs.schmidt_data(columns[:, :, i], tolerance=2*tolerance)['entropy_nats'] for i in range(count)]
        blocks, _ = obs.compressed_subsystem_blocks(result.model, states, indices, region, memory_bytes=memory_bytes)
        return [obs.schmidt_block_data([b[:, :, i] for b in blocks], tolerance=2*tolerance)['entropy_nats'] for i in range(count)]
    return entropy_subtraction(result.model, parities, entropy, regions=regions,
                               construction=construction)


def subtraction_regions(model, regions, construction):
    """Physical supports and coefficients shared by ED and MPS KP/LW routes."""
    if construction not in {'kitaev_preskill', 'levin_wen'} or len(regions) != 3:
        raise ValueError('Declare a KP/LW construction with three disjoint regions A,B,C.')
    obs.selected_regions(model, regions)
    sets = [set(region) for region in regions]
    if any(a & b for a, b in combinations(sets, 2)):
        raise ValueError('The elementary regions A,B,C must be disjoint.')
    if len(set.union(*sets)) == len(model.assignment):
        raise ValueError('The entropy subtraction needs a nonempty physical exterior.')
    weights = ({(0,): -1., (1,): -1., (2,): -1., (0, 1): 1., (0, 2): 1.,
                (1, 2): 1., (0, 1, 2): -1.} if construction == 'kitaev_preskill' else
               {(0, 1): .5, (1, 2): .5, (1,): -.5, (0, 1, 2): -.5})
    return [(sorted(set.union(*(sets[i] for i in pieces))), coefficient)
            for pieces, coefficient in weights.items()]


def entropy_subtraction(model, parities, entropy, *, regions, construction):
    """Evaluate the same finite subtraction using a representation-owned entropy.

    The callback returns one entropy per supplied state. Geometry and length
    scales remain physical obligations, not consequences of these set checks.
    """
    selected = subtraction_regions(model, regions, construction)
    values, terms = np.zeros(len(parities), np.float64), []
    for region, coefficient in selected:
        entropies = double_array(entropy(region), 'Region entropies', real=True)
        if entropies.shape != values.shape or not np.all(np.isfinite(entropies)) or np.min(entropies) < -1e-12:
            raise ValueError('Supply one finite nonnegative region entropy per physical state.')
        values += coefficient*entropies
        terms.append({'factor_indices': region, 'coefficient': coefficient, 'entropy_nats': entropies.tolist()})
    return {'status': 'computed', 'construction': construction, 'terms': terms,
        'states': [{'state_index': i+1, 'status': 'computed' if p['status'] != 'mixed' else 'parity_unresolved',
            'gamma_estimate_nats': float(values[i]) if p['status'] != 'mixed' else None}
            for i, p in enumerate(parities)],
        'thermodynamic_gamma': None,
        'geometry_obligation': 'KP disk or LW thick annulus; regions and exterior large relative to correlation length',
        'scope': 'finite entropy combination; shape/size scaling and physical state evidence remain required'}


class PurityFunctional:
    """Exact finite-frame Renyi-2 objective, using q^4 cached contractions.

    The replica-SWAP tensor is evaluated from physical Schmidt matrices. Work
    during optimization depends on q rather than repeating full-state SVDs.
    The original full matrices remain available for an independent direct
    contraction check of each candidate minimum before acceptance.
    """

    def __init__(self, result, count, region, *, memory_bytes, observer=None):
        states, tolerance = _frame(result, count)
        region = obs.selected_regions(result.model, [region])[0]['factor_indices']
        indices = getattr(result, 'physical_indices', None)
        parities = obs.column_parities(result.model, states, tolerance, physical_indices=indices)
        if any(p['status'] == 'mixed' for p in parities) or len({p.get('value') for p in parities}) != 1:
            raise ReferenceUnavailable('A fermionic MES search requires one resolved total-parity sector.')
        dimensions = [result.model.spaces[s].dimension for s in result.model.assignment]
        a = math.prod(dimensions[i] for i in region)
        small = min(a, result.model.dimension//a)
        blocks = None
        estimate = 128*2**20 + 16*(6*states.size + 3*count*count*small*small + 4*count**4)
        if indices is not None:
            blocks, storage = obs.compressed_subsystem_blocks(result.model, states, indices, region, memory_bytes=memory_bytes)
            estimate = storage['estimated_peak_bytes'] + 16*(3*count*count*sum(min(b.shape[:2])**2 for b in blocks)+4*count**4)
        started = time.monotonic()
        total = count*count*(len(blocks) if blocks is not None else 1)
        _observe(observer, 'mes_contraction_start', dimension=states.shape[0], columns=count, total=total)
        try:
            if blocks is None:
                blocks = [obs.subsystem_columns(result.model, states, region)]
            self.blocks = [b if b.shape[0] <= b.shape[1] else b.transpose(1, 0, 2) for b in blocks]
            self.count, self.estimated_peak_bytes = count, estimate
            self.tensor = np.zeros((count,)*4, dtype=states.dtype)
            completed = 0
            for columns in self.blocks:
                small = columns.shape[0]
                rho = np.empty((count, count, small, small), dtype=columns.dtype)
                for i in range(count):
                    for j in range(count):
                        rho[i, j] = columns[:, :, i] @ columns[:, :, j].conj().T
                        completed += 1
                        _observe(observer, 'mes_contraction_progress', completed=completed,
                                 total=total, elapsed_seconds=time.monotonic()-started)
                self.tensor += np.einsum('ijab,klba->ijkl', rho, rho, optimize=True)
        except Exception:
            _observe(observer, 'mes_contraction_failure', elapsed_seconds=time.monotonic()-started)
            raise
        _observe(observer, 'mes_contraction_return', completed=total, total=total,
                 elapsed_seconds=time.monotonic()-started)

    def value_gradient(self, coordinates):
        x = double_array(coordinates, 'MES real coordinates', real=True)
        if x.shape != (2*self.count,) or not np.all(np.isfinite(x)):
            raise ValueError('Use real and imaginary coefficient coordinates in double precision.')
        raw = x[:self.count]+1j*x[self.count:]
        norm = np.linalg.norm(raw)
        if norm == 0:
            raise ValueError('MES coefficients must be nonzero.')
        c = raw/norm
        purity, z = self._purity_derivative(c)
        tangent = (z-2*purity*c)/norm
        return -math.log(purity), -2*np.r_[tangent.real, tangent.imag]/purity

    def _purity_derivative(self, c):
        tensor = self.tensor
        purity = float(np.einsum('i,j,k,l,ijkl->', c, c.conj(), c, c.conj(), tensor, optimize=True).real)
        z = (np.einsum('i,k,l,imkl->m', c, c, c.conj(), tensor, optimize=True) +
             np.einsum('i,j,k,ijkm->m', c, c.conj(), c, tensor, optimize=True))
        if not 0 < purity <= 1+1e-8:
            raise ValueError('Invalid physical purity during MES optimization.')
        return purity, z

    def projective_hessian(self, c):
        """Analytic Hessian of the cached Renyi-2 objective at a unit ray.

        d spans real projective tangent coordinates, c* d = 0. Differentiating
        the cubic purity derivative gives dz. The +4I term comes from
        normalizing c+d u; omitting it would include radial curvature.
        Only the small coefficient tensor is contracted, never a full state.
        """
        purity, z = self._purity_derivative(c)
        complement = linalg.null_space(c.conj()[None, :])
        d = np.column_stack((complement, 1j*complement))
        tensor = self.tensor
        dz = (np.einsum('ia,k,l,imkl->ma', d, c, c.conj(), tensor, optimize=True) +
              np.einsum('i,ka,l,imkl->ma', c, d, c.conj(), tensor, optimize=True) +
              np.einsum('i,k,la,imkl->ma', c, c, d.conj(), tensor, optimize=True) +
              np.einsum('ia,j,k,ijkm->ma', d, c.conj(), c, tensor, optimize=True) +
              np.einsum('i,ja,k,ijkm->ma', c, d.conj(), c, tensor, optimize=True) +
              np.einsum('i,j,ka,ijkm->ma', c, c.conj(), d, tensor, optimize=True))
        first = 2*(d.conj().T @ z).real
        hessian = -2*(d.conj().T @ dz).real/purity + np.outer(first, first)/purity**2 + 4*np.eye(d.shape[1])
        # An evaluation-scale estimate, not a bound on errors in the supplied
        # physical states or the cached contraction. Flat and unresolved
        # curvature must not become isolated minima through rounding alone.
        resolution = 64*np.finfo(np.float64).eps*self.count*max(1., float(np.linalg.norm(tensor))/purity)
        return (hessian+hessian.T)/2, float(resolution)

    def direct(self, coefficients):
        c = double_array(coefficients, 'MES coefficients')
        purity = 0.
        for columns in self.blocks:
            matrix = np.einsum('abi,i->ab', columns, c, optimize=True)
            rho = matrix @ matrix.conj().T
            purity += float(np.vdot(rho, rho).real)
        return purity


def mes(result, count, *, region, starts, seed, memory_bytes, tolerance=1e-8, max_iterations=400, observer=None):
    """Independent multi-start stationary minima, retaining all found bases.

    Searches use standard SciPy BFGS, with checked LM stationarity refinement
    of unresolved directions if no usable basis was obtained. Later columns are
    not forced into the orthogonal complement of earlier minima. Every linearly independent set of
    isolated stationary minima is checked for independence against its local
    direction-error estimate and retained with its Gram matrix and repeat
    discovery evidence. Finite-size overlap is not optimizer failure, and is
    never removed by orthogonalizing the measured minima. This is finite search
    evidence, not a global-optimization or direction-error certificate.
    """
    objective = PurityFunctional(result, count, region,
        memory_bytes=memory_bytes, observer=observer)
    return mes_search(objective, region=region, starts=starts, seed=seed, memory_bytes=memory_bytes,
                      tolerance=tolerance, max_iterations=max_iterations, observer=observer)


def _mes_candidate(objective, coordinates, tolerance):
    """Check a normalized physical ray independently of native optimizer status."""
    count = objective.count
    raw = double_array(coordinates, 'MES coordinates', real=True)
    if raw.shape != (2*count,) or not np.all(np.isfinite(raw)) or np.linalg.norm(raw) == 0:
        raise ValueError('MES coordinates must be finite and nonzero.')
    c = raw[:count]+1j*raw[count:]
    c /= np.linalg.norm(c)
    x = np.r_[c.real, c.imag]
    entropy, gradient = objective.value_gradient(x)
    # Phase/radial zero modes must not disguise a saddle or a flat manifold.
    hessian, curvature_resolution = objective.projective_hessian(c) if count > 1 else (None, None)
    curvature = float(linalg.eigvalsh(hessian)[0]) if count > 1 else None
    gradient_norm = float(np.linalg.norm(gradient))
    stationary = gradient_norm <= tolerance
    isolated = count == 1 or curvature > curvature_resolution
    # Native direct checks can reconstruct and canonicalize a complete MPS.
    # Only prospective minima need this additional acceptance check; keep
    # already rejected attempts explicitly unmeasured rather than rebuilding
    # their states or weakening any condition for an accepted minimum.
    agreement = relative_agreement = None
    if stationary and isolated:
        direct, cached = objective.direct(c), math.exp(-entropy)
        if not math.isfinite(direct) or direct <= 0:
            raise FloatingPointError('Direct MES purity must be finite and positive.')
        agreement = abs(direct-cached)
        # The two paths evaluate the same physical state. Their consistency
        # cannot be relaxed by stopping optimization earlier, nor can a small
        # absolute difference conceal a large error at small purity.
        relative_agreement = agreement/max(direct, cached)
    accepted = relative_agreement is not None and relative_agreement <= _MES_PURITY_RELATIVE_TOLERANCE
    # A small objective gradient alone does not localize a shallow minimum.
    # This local residual/curvature estimate is conditional on the measured
    # Hessian describing the nearby basin; it is not a global error bound.
    direction_error = (max(gradient_norm, 64*np.finfo(np.float64).eps*(1+abs(entropy)))/(curvature-curvature_resolution)
                       if accepted and count > 1 else 0. if accepted else None)
    return {'gradient_norm': gradient_norm, 'minimum_tangent_curvature': curvature,
        'tangent_curvature_resolution_estimate': curvature_resolution,
        'direction_error_estimate': direction_error, 'renyi2_nats': entropy,
        'direct_purity_difference': agreement,
        'direct_purity_relative_difference': relative_agreement,
        'status': 'isolated_stationary_minimum' if accepted else 'unresolved_or_nonisolated',
        'coefficients': obs.matrix_record(c)}


def mes_search(objective, *, region, starts, seed, memory_bytes, tolerance=1e-8, max_iterations=400, observer=None):
    """Shared standard SciPy search for a checked physical purity functional.

    Representation owners provide the cached tensor and an independent direct
    contraction. This routine never decides whether the input is a ground span.
    max_iterations limits each BFGS call and configures the function-call limit
    of each eligible LM call separately; actual work is reported in native units.
    """
    count = objective.count
    if (type(starts) is not int or starts < 2 or type(seed) is not int or seed < 0 or
            type(max_iterations) is not int or max_iterations < 1 or not 0 < tolerance < 1):
        raise ValueError('Declare positive optimizer work and a numerical tolerance.')
    rng = np.random.default_rng(seed)
    attempts = []
    for number in range(starts):
        started = time.monotonic()
        _observe(observer, 'mes_search_start', completed=number, total=starts)
        initial = rng.standard_normal(2*count, dtype=np.float64)
        initial /= np.linalg.norm(initial)
        iteration = 0
        def progress(coordinates):
            nonlocal iteration
            iteration += 1
            entropy, gradient = objective.value_gradient(coordinates)
            _observe(observer, 'mes_search_progress', completed=number, total=starts,
                     iteration=iteration, renyi2_nats=entropy, gradient_norm=float(np.linalg.norm(gradient)),
                     elapsed_seconds=time.monotonic()-started)
        try:
            solved = optimize.minimize(objective.value_gradient, initial, jac=True, method='BFGS',
                callback=progress if observer is not None else None,
                options={'gtol': tolerance/10, 'maxiter': max_iterations})
        except Exception:
            _observe(observer, 'mes_search_failure', completed=number, total=starts,
                     elapsed_seconds=time.monotonic()-started)
            raise
        record = {'start': number, 'iterations': int(solved.nit), 'native_success': bool(solved.success),
                  **_mes_candidate(objective, solved.x, tolerance)}
        attempts.append(record)
        _observe(observer, 'mes_search_return', completed=number+1, total=starts,
                 iteration=int(solved.nit), renyi2_nats=record['renyi2_nats'], gradient_norm=record['gradient_norm'],
                 passed=record['status'] == 'isolated_stationary_minimum', elapsed_seconds=time.monotonic()-started)
    result = _mes_bases(objective, attempts, region, starts, seed)
    if result['bases'] or count == 1:
        return result
    # Preserve resolved minima and avoid native MPS reconstruction when there is
    # already a usable basis. A stopped BFGS call can leave a shallow direction
    # unresolved even with an accurate entropy and a small objective gradient.
    changed = False
    for record in attempts:
        error = record['direction_error_estimate']
        if (record['iterations'] >= max_iterations or
                record['minimum_tangent_curvature'] <= record['tangent_curvature_resolution_estimate'] or
                (error is not None and error <= _MES_RAY_TOLERANCE) or
                (record['direct_purity_relative_difference'] is not None and
                 record['direct_purity_relative_difference'] > _MES_PURITY_RELATIVE_TOLERANCE)):
            continue
        c = np.asarray(record['coefficients']['real'], np.float64)+1j*np.asarray(record['coefficients']['imaginary'], np.float64)
        x = np.r_[c.real, c.imag]
        details = {'method': 'scipy_root_lm', 'configured_maxiter': max_iterations,
                   'function_evaluations': 0, 'selected': 'original',
                   'initial_gradient_norm': record['gradient_norm'],
                   'initial_direction_error_estimate': error}
        started = time.monotonic()
        _observe(observer, 'mes_refinement_start', completed=record['start'], total=starts)
        def gradient(coordinates):
            details['function_evaluations'] += 1
            value, derivative = objective.value_gradient(coordinates)
            _observe(observer, 'mes_refinement_progress', completed=record['start'], total=starts,
                     function_evaluations=details['function_evaluations'], renyi2_nats=value,
                     gradient_norm=float(np.linalg.norm(derivative)), elapsed_seconds=time.monotonic()-started)
            return derivative
        try:
            refined = optimize.root(gradient, x, method='lm', options={
                'ftol': tolerance/10, 'xtol': tolerance/10, 'gtol': tolerance/10, 'maxiter': max_iterations})
            candidate = _mes_candidate(objective, refined.x, tolerance)
            details.update(native_success=bool(refined.success), candidate_status=candidate['status'],
                candidate_gradient_norm=candidate['gradient_norm'],
                candidate_tangent_curvature=candidate['minimum_tangent_curvature'],
                candidate_direct_purity_difference=candidate['direct_purity_difference'],
                candidate_direct_purity_relative_difference=candidate['direct_purity_relative_difference'])
            improved = candidate['direction_error_estimate']
            if improved is not None and (error is None or improved < error):
                record.update(candidate)
                details['selected'] = 'refined'
                changed = True
        except (ValueError, FloatingPointError, RuntimeError) as failure:
            details['failure'] = type(failure).__name__+': '+str(failure)
            _observe(observer, 'mes_refinement_failure', completed=record['start'], total=starts,
                     function_evaluations=details['function_evaluations'], elapsed_seconds=time.monotonic()-started)
        record['refinement'] = details
        _observe(observer, 'mes_refinement_return', completed=record['start']+1, total=starts,
                 function_evaluations=details['function_evaluations'], passed=details['selected'] == 'refined',
                 elapsed_seconds=time.monotonic()-started)
    return _mes_bases(objective, attempts, region, starts, seed) if changed else result


def _mes_bases(objective, attempts, region, starts, seed):
    """Assemble checked minima without repairing overlap or dropping uncertainty."""
    count = objective.count
    # All coefficient columns are normalized, so ||B||_2 <= sqrt(q). Rank
    # resolution belongs to the SVD, independently of optimizer stopping.
    rank_tolerance = float(64*np.finfo(np.float64).eps*count*math.sqrt(count))
    search_storage = starts*(3072+256*count) + 256*count*count
    minima = []
    for record in attempts:
        if record['status'] != 'isolated_stationary_minimum':
            continue
        c = np.asarray(record['coefficients']['real'], np.float64)+1j*np.asarray(record['coefficients']['imaginary'], np.float64)
        entropy, direction_error = record['renyi2_nats'], record['direction_error_estimate']
        c *= np.exp(-1j*np.angle(c[np.argmax(np.abs(c))]))
        found = next((item for item in minima if np.linalg.norm(c-item['vector']*np.vdot(item['vector'], c)) <= _MES_RAY_TOLERANCE), None)
        if found is not None:
            found['repetitions'] += 1
            if direction_error < found['direction_error_estimate']:
                found.update(vector=c, renyi2_nats=entropy, direction_error_estimate=direction_error)
        else:
            minima.append({'vector': c, 'renyi2_nats': entropy, 'repetitions': 1,
                           'direction_error_estimate': direction_error})
    bases = []
    combinations_count = math.comb(len(minima), count) if len(minima) >= count else 0
    rejected = {'numerically_dependent': 0, 'unresolved_direction_precision': 0}
    global_independence = None
    if combinations_count:
        all_columns = np.column_stack([m['vector'] for m in minima])
        singular_upper = float(linalg.svdvals(all_columns)[-1]+64*np.finfo(np.float64).eps*np.linalg.norm(all_columns, 'fro'))
        least_uncertainty = math.sqrt(sum(e**2 for e in sorted(m['direction_error_estimate'] for m in minima)[:count]))
        # For every q-column subset B, BB* <= AA*, hence s_min(B) <= s_min(A).
        # Its error norm is at least that of the q most accurate columns.
        # These bounds can reject ALL subsets without a hidden combination cap.
        global_independence = {'singular_value_upper_estimate': singular_upper,
            'least_coefficient_error_estimate_frobenius': least_uncertainty,
            'all_combinations_unresolved': singular_upper <= max(rank_tolerance, 2*least_uncertainty)}
        if global_independence['all_combinations_unresolved']:
            rejected['numerically_dependent' if singular_upper <= rank_tolerance else
                     'unresolved_direction_precision'] = combinations_count
    enumerate_bases = not (global_independence and global_independence['all_combinations_unresolved'])
    assembly_estimate = objective.estimated_peak_bytes + search_storage + (combinations_count if enumerate_bases else 0)*(2048+1024*count*count)
    for chosen in combinations(range(len(minima)), count) if enumerate_bases else ():
        basis = np.column_stack([minima[i]['vector'] for i in chosen])
        gram = basis.conj().T @ basis
        defect = float(np.linalg.norm(gram-np.eye(count), 'fro'))
        singular = linalg.svdvals(basis)
        uncertainty = math.sqrt(sum(minima[i]['direction_error_estimate']**2 for i in chosen))
        if singular[-1] <= rank_tolerance:
            rejected['numerically_dependent'] += 1
        elif singular[-1] <= 2*uncertainty:
            # A collection of inaccurate approximations to one minimum can be
            # formally full rank. Do not promote that optimizer scatter to an
            # independent MES frame. The factor two retains a local error margin.
            rejected['unresolved_direction_precision'] += 1
        else:
            bases.append({'minimum_indices': list(chosen), 'coefficients': obs.matrix_record(basis),
                          'gram_matrix': obs.matrix_record(gram), 'orthogonality_error': defect,
                          'minimum_singular_value': float(singular[-1]),
                          'coefficient_error_estimate_frobenius': uncertainty,
                          'independence_margin_estimate': float(singular[-1])-2*uncertainty,
                          'orthogonality_tolerance': _MES_ORTHOGONALITY_TOLERANCE,
                          'orthogonality_status': 'within_numerical_tolerance' if defect <= _MES_ORTHOGONALITY_TOLERANCE else 'finite_overlap',
                          'repeat_discovery': 'all_minima_repeated' if all(minima[i]['repetitions'] >= 2 for i in chosen)
                                              else 'some_minima_found_once'})
    status = ('candidate_bases_found' if any(b['orthogonality_status'] == 'within_numerical_tolerance' for b in bases)
              else 'finite_overlap_bases_found' if bases else 'unresolved_basis_direction_precision'
              if rejected['unresolved_direction_precision'] else 'unresolved')
    return {'status': status, 'source_count': count,
        'factor_indices': list(region), 'starts': starts, 'seed': seed, 'attempts': attempts,
        'direct_purity_relative_tolerance': _MES_PURITY_RELATIVE_TOLERANCE,
        'basis_rank_tolerance': rank_tolerance, 'ray_clustering_tolerance': _MES_RAY_TOLERANCE,
        'minima': [{'coefficients': obs.matrix_record(m['vector']), 'renyi2_nats': m['renyi2_nats'],
                   'repetitions': m['repetitions'], 'direction_error_estimate': m['direction_error_estimate']}
                   for m in minima], 'bases': bases,
        'rejected_basis_counts': rejected,
        'global_independence_check': global_independence,
        'direction_precision_scope': 'local gradient/positive tangent-curvature estimate with a binary64 gradient floor; independence needs a two-estimate margin, not a certified basin or completeness bound',
        'basis_combinations': combinations_count, 'estimated_peak_bytes': assembly_estimate,
        'scope': 'Renyi-2 minima in the supplied span; direct_purity_difference is null when stationarity or isolation already fails; finite overlap and repeat discovery retained without basis repair; completeness, ground-space and topology remain separate'}


def _mes_frames(bases, number):
    """Check common physical coordinates without replacing any MES column."""
    tolerance = MODULAR_INPUT_TOLERANCE
    if len(bases) != number:
        raise ValueError('Supply the required MES frames.')
    matrices = [double_array(b, 'MES basis coefficients') for b in bases]
    if any(m.ndim != 2 for m in matrices):
        raise ValueError('MES coefficients must be matrices.')
    ambient, q = matrices[0].shape
    if not q or q > ambient or any(m.shape != (ambient, q) or not np.all(np.isfinite(m)) or
           np.max(np.abs(np.linalg.norm(m, axis=0)-1.)) > tolerance or
           linalg.svdvals(m)[-1] <= tolerance for m in matrices):
        raise ValueError('MES bases must be normalized, linearly independent coefficient matrices in the same frame.')
    # QR is used only to check span equality. It never replaces an MES column
    # in the physical overlaps or the reported modular estimate.
    span = linalg.qr(matrices[0], mode='economic')[0]
    if any(np.linalg.norm(m-span @ (span.conj().T @ m), 'fro') > tolerance for m in matrices[1:]):
        raise ValueError('MES bases must span the same retained physical subspace.')
    grams = [m.conj().T @ m for m in matrices]
    defects = [float(np.linalg.norm(g-np.eye(q), 'fro')) for g in grams]
    return matrices, grams, defects


def _rephase_overlap(matrix):
    if min(np.min(np.abs(matrix[0])), np.min(np.abs(matrix[:, 0]))) <= MODULAR_INPUT_TOLERANCE:
        raise ValueError('An anchor overlap vanishes; the Abelian first-MES convention is unavailable.')
    right = np.exp(-1j*np.angle(matrix[0]))
    changed = matrix*right
    return np.exp(-1j*np.angle(changed[:, 0]))[:, None]*changed


def _three_cut_matrix(raw):
    r21, r23, r31 = [_rephase_overlap(m) for m in raw]
    singular = linalg.svdvals(r21)
    conditioning = {'minimum_singular_value': float(singular[-1]),
                    'condition_number': float(singular[0]/singular[-1])}
    return (None if singular[-1] <= MODULAR_INPUT_TOLERANCE else linalg.solve(r21, r23 @ r31)), conditioning


def dimensions_from_s(matrix, *, vacuum_column, entry_error_bound=None):
    """Conditional complex S ratios, without a target or a vacuum selection.

    An optional absolute entry-error assumption propagates through the same
    denominator, using complex-disk bounds. It is not inferred from a solver,
    overlap or comparison tolerance. These are analytic perturbation estimates,
    not floating-point certificates or estimates of finite-size corrections.
    """
    s = double_array(matrix, 'Measured S')
    if (s.ndim != 2 or s.shape[0] != s.shape[1] or not len(s) or
            not np.all(np.isfinite(s))):
        raise ValueError('Use a finite nonempty square measured S.')
    if type(vacuum_column) is not int or not 0 <= vacuum_column < len(s):
        raise ValueError('Identify one retained column as a conditional vacuum.')
    if entry_error_bound is not None and (type(entry_error_bound) not in (int, float, np.float64) or
            not math.isfinite(entry_error_bound) or entry_error_bound < 0):
        raise ValueError('Use a finite nonnegative absolute S-entry error assumption, or omit it.')
    entry_error_bound = None if entry_error_bound is None else float(entry_error_bound)
    v = vacuum_column
    denominator = np.complex128(s[v, v])
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        magnitude = float(np.abs(denominator))
    result = {'vacuum_column': v, 'status': 'vacuum_or_nonzero_denominator_unavailable',
        'denominator_magnitude': magnitude if math.isfinite(magnitude) else None,
        'vacuum_row_imaginary_max': float(np.max(np.abs(s[v].imag))),
        'vacuum_row_min_real': float(np.min(s[v].real)),
        'entry_error_bound': entry_error_bound, 'error_status': 'not_estimated',
        'absolute_error_bounds': None, 'floating_point_certified': False,
        'scope': 'd_a=S_va/S_vv and D=1/S_vv, conditional on this vacuum and the normalized bosonic modular S convention. Derived from the same S, not independent evidence; complex finite defects and vacuum ambiguity remain.',
        'error_scope': 'Optional uniform absolute entry-error assumption in this fixed S convention; not a comparison tolerance, an inferred state-error bound, or a finite-size estimate.'}
    if denominator == 0:
        return result
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        dimensions = np.asarray(s[v], dtype=np.complex128)/denominator
        total = np.asarray([[1/denominator]], dtype=np.complex128)
    if not np.all(np.isfinite(dimensions)) or not np.all(np.isfinite(total)):
        return {**result, 'status': 'finite_ratio_unavailable'}
    result.update(status='conditional_S_ratios',
        quantum_dimensions=obs.matrix_record(dimensions[:, None]),
        total_quantum_dimension=obs.matrix_record(total))
    if entry_error_bound is None:
        return result
    if not math.isfinite(magnitude):
        return {**result, 'error_status': 'finite_bound_unavailable'}
    lower = magnitude-entry_error_bound
    if lower <= 0:
        return {**result, 'error_status': 'denominator_not_resolved'}
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        bounds = (entry_error_bound/lower)*(1+np.abs(dimensions))
        # The vacuum ratio has the same numerator and denominator, not two
        # independently perturbed entries.
        bounds[v] = 0.
        total_bound = float((entry_error_bound/magnitude)/lower)
    if not np.all(np.isfinite(bounds)) or not math.isfinite(total_bound):
        return {**result, 'error_status': 'finite_bound_unavailable'}
    return {**result, 'error_status': 'conditional_entry_error_propagation',
        'absolute_error_bounds': {'quantum_dimensions': bounds.tolist(),
                                  'total_quantum_dimension': total_bound}}


def modular_s_two_bases(bases, cycles, *, overlap_tolerance=1e-7):
    """Two-cut MES overlaps with independent label and phase ambiguity.

    Eq. (11) of arXiv:1412.0677 explains why phase fixing does not determine
    a uniquely labelled S. No expected matrix, anyon order, vacuum assignment
    or unitarity repair is used. A first-row/column phase convention is retained
    as a conditional representative, alongside the unchanged physical overlap.
    """
    if not math.isfinite(overlap_tolerance) or not 0 < overlap_tolerance < 1:
        raise ValueError('Use a positive finite-overlap diagnostic tolerance below one.')
    matrices, grams, defects = _mes_frames(bases, 2)
    if (len(cycles) != 2 or
            any(len(c) != 2 or any(type(v) is not int for v in c) for c in cycles) or
            cycles[0][0]*cycles[1][1]-cycles[0][1]*cycles[1][0] != 1):
        raise ValueError('Use two oriented primitive cycles with intersection +1.')
    raw = matrices[1].conj().T @ matrices[0]
    anchor = min(np.min(np.abs(raw[0])), np.min(np.abs(raw[:, 0]))) > MODULAR_INPUT_TOLERANCE
    value = _rephase_overlap(raw) if anchor else None
    return {'status': 'computed_overlap_with_label_ambiguity', 'S': None,
        'raw_overlap': obs.matrix_record(raw),
        'phase_fixed_overlap': obs.matrix_record(value) if anchor else None,
        'anchor_status': 'nonzero_first_row_and_column' if anchor else 'unresolved_anchor_convention',
        'basis_gram_matrices': [obs.matrix_record(g) for g in grams],
        'basis_orthogonality_errors': defects,
        'orthogonality_status': 'within_overlap_tolerance' if max(defects) <= overlap_tolerance else 'finite_overlap',
        'overlap_tolerance': overlap_tolerance, 'input_consistency_tolerance': MODULAR_INPUT_TOLERANCE,
        'raw_overlap_unitarity_error': float(np.linalg.norm(raw.conj().T @ raw-np.eye(raw.shape[0]), 'fro')),
        'cycles': cycles,
        'assumptions': 'same complete ground span and correctly oriented physical MES cuts; an Abelian first column is additionally required to interpret the phase-fixed representative',
        'ambiguities': ['independent MES label permutations', 'vacuum/Abelian anchor identification',
                        'physical cut and cycle interpretation'],
        'scope': 'finite two-cut overlaps; phase fixing alone does not identify S or T; finite nonorthogonality and all input columns remain unchanged'}


def modular_s_three_bases(bases, cycles, *, overlap_tolerance=1e-7):
    """Three-cut entanglement interferometry, Eq. (7) of arXiv:1412.0677.

    Each first column must be an Abelian MES. The cycle vectors have oriented
    intersection +1, with the third their sum. The physical region/cycle and
    MES hypotheses are explicit obligations, not inferred from unitary arrays.
    """
    if not math.isfinite(overlap_tolerance) or not 0 < overlap_tolerance < 1:
        raise ValueError('Use a positive finite-overlap diagnostic tolerance below one.')
    matrices, grams, defects = _mes_frames(bases, 3)
    q = matrices[0].shape[1]
    if (len(cycles) != 3 or any(len(c) != 2 or any(type(v) is not int for v in c) for c in cycles) or
            cycles[0][0]*cycles[1][1]-cycles[0][1]*cycles[1][0] != 1 or
            list(cycles[2]) != [cycles[0][i]+cycles[1][i] for i in range(2)]):
        raise ValueError('Use oriented primitive cycles with intersection +1 and third=first+second.')
    one, two, three = matrices
    raw = [two.conj().T @ one, two.conj().T @ three, three.conj().T @ one]
    value, conditioning = _three_cut_matrix(raw)
    if value is None:
        return {'status': 'unresolved_overlap_conditioning', 'S': None,
            'overlap_solve': conditioning, 'basis_gram_matrices': [obs.matrix_record(g) for g in grams],
            'basis_orthogonality_errors': defects, 'raw_overlaps': [obs.matrix_record(m) for m in raw],
            'cycles': cycles, 'input_consistency_tolerance': MODULAR_INPUT_TOLERANCE,
            'scope': 'overlap inversion is unresolved at the numerical input precision; no matrix repair'}
    return {'status': 'computed_conditional' if max(defects) <= overlap_tolerance else 'finite_overlap_estimate',
        'overlap_tolerance': overlap_tolerance, 'input_consistency_tolerance': MODULAR_INPUT_TOLERANCE,
        'S': obs.matrix_record(value), 'basis_gram_matrices': [obs.matrix_record(g) for g in grams],
        'dimension_candidates': [dimensions_from_s(value, vacuum_column=v) for v in range(q)],
        'basis_orthogonality_errors': defects, 'overlap_solve': conditioning,
        'raw_overlaps': [obs.matrix_record(m) for m in raw], 'cycles': cycles,
        'unitarity_error': float(np.linalg.norm(value.conj().T @ value-np.eye(q), 'fro')),
        'symmetry_error': float(np.linalg.norm(value-value.T, 'fro')),
        'assumptions': 'same complete ground span; three correctly oriented physical MES cuts; first MES in each basis Abelian',
        'scope': 'finite interferometry in the first-cut label convention; nonorthogonality retained without basis or matrix repair; no automatic phase or T determination'}


def compare_mes_overlaps(reference, candidate, *, basis_column_orders,
                         source_tolerances=(1e-7, 1e-7), tolerance=None):
    """Compare retained cut overlaps under an explicit ordering for each cut.

    Align the raw matrices before applying the existing algebraic phase
    convention. Permuting only the final S cannot align a changed first MES
    in an intermediate cut. No target, polar repair or cross-size ket overlap
    enters this calculation. Two-cut data retains its label ambiguity.
    """
    number = 2 if 'raw_overlap' in reference else 3
    if ((('raw_overlap' in candidate) != (number == 2)) or
            reference.get('cycles') != candidate.get('cycles') or
            len(basis_column_orders) != number or len(source_tolerances) != 2 or
            any(not math.isfinite(t) or t <= 0 for t in source_tolerances) or
            tolerance is not None and (not math.isfinite(tolerance) or tolerance <= 0)):
        raise ValueError('Compare the same cut convention with one ordering per basis and positive tolerances.')
    raw = [[obs.matrix_from_record(r['raw_overlap'])] if number == 2 else
           [obs.matrix_from_record(m) for m in r['raw_overlaps']] for r in (reference, candidate)]
    q = raw[0][0].shape[0]
    if (not q or any(len(items) != (1 if number == 2 else 3) or any(
            m.shape != (q, q) or not np.all(np.isfinite(m)) for m in items) for items in raw) or
            any(any(type(i) is not int for i in order) or sorted(order) != list(range(q))
                for order in basis_column_orders)):
        raise ValueError('Retained overlaps need finite equal square matrices and complete basis permutations.')
    pairs = [(1, 0)] if number == 2 else [(1, 0), (1, 2), (2, 0)]
    aligned = [matrix[np.ix_(basis_column_orders[row], basis_column_orders[column])]
               for matrix, (row, column) in zip(raw[1], pairs)]
    answer = {'status': 'retained_mes_overlaps_compared',
        'compared_quantity': 'phase_fixed_two_cut_overlap' if number == 2 else 'three_cut_S',
        'basis_column_orders': basis_column_orders, 'source_statuses': [r['status'] for r in (reference, candidate)],
        'source_tolerances': list(source_tolerances), 'tolerance': tolerance,
        'input_consistency_tolerance': MODULAR_INPUT_TOLERANCE,
        'physical_correspondence': 'caller_declared_not_verified',
        'max_entry_error': None, 'frobenius_error': None, 'within_tolerance': None,
        'scope': 'Finite complex cut-overlap comparison in explicitly corresponding MES labels and the reference first-MES phase convention. Original finite defects remain. No label/anchor identification, target fit, state-accuracy certificate, matrix repair or thermodynamic interpretation; two-cut phase fixing alone does not identify S.'}
    values, conditioning = [], []
    for items in (raw[0], aligned):
        try:
            value, condition = ((_rephase_overlap(items[0]), None) if number == 2 else
                                _three_cut_matrix(items))
        except ValueError:
            answer['status'] = 'unresolved_overlap_anchor'
            return answer
        values.append(value)
        conditioning.append(condition)
    answer['overlap_conditioning'] = conditioning
    if any(value is None for value in values):
        answer['status'] = 'unresolved_overlap_conditioning'
        return answer
    difference = values[1]-values[0]
    error = float(np.max(np.abs(difference)))
    answer.update(reference_matrix=obs.matrix_record(values[0]), candidate_matrix=obs.matrix_record(values[1]),
        difference=obs.matrix_record(difference), max_entry_error=error,
        frobenius_error=float(linalg.norm(difference, 'fro')),
        within_tolerance=error <= tolerance if tolerance is not None else None)
    return answer


def mapping_class_matrix(states, transformed_states, *, tolerance=1e-7):
    """Project a supplied microscopic mapping-class action or transported frame.

    The caller specifies whether the physical operation realizes S, a Dehn
    twist T, or another action, including its cycle and framing conventions.
    A large subspace leakage is retained as failure, never polar-corrected away.
    """
    v = double_array(states, 'Mapping-class source states')
    changed = double_array(transformed_states, 'Mapping-class transformed states')
    if (v.ndim != 2 or not all(v.shape) or changed.shape != v.shape or
            not np.all(np.isfinite(changed)) or not np.all(np.isfinite(v)) or
            not math.isfinite(tolerance) or not 0 < tolerance < 1):
        raise ValueError('Use two finite frames in the same physical product ordering.')
    q = v.shape[1]
    source_gram = v.conj().T @ v
    changed_gram = changed.conj().T @ changed
    source_defect = float(np.linalg.norm(source_gram-np.eye(q), 'fro'))
    changed_defect = float(np.linalg.norm(changed_gram-np.eye(q), 'fro'))
    gram_change = float(np.linalg.norm(changed_gram-source_gram, 'fro'))
    normalization = float(max(np.max(np.abs(np.diag(source_gram)-1)),
                              np.max(np.abs(np.diag(changed_gram)-1))))
    value = v.conj().T @ changed
    # VV† is a projector only for an orthonormal frame. Measure the actual
    # distance to its span with standard SVD, without changing V or V†AV.
    # Otherwise finite MES nonorthogonality masquerades as physical leakage.
    span, singular, _ = linalg.svd(v, full_matrices=False)
    # Resolve the represented span at binary64 SVD precision. Relaxing a
    # projection check must not discard a physically distinct column.
    rank_tolerance = max(v.shape)*np.finfo(np.float64).eps*singular[0]
    rank = int(np.count_nonzero(singular > rank_tolerance))
    span = span[:, :rank]
    leakage = float(np.linalg.norm(changed-span @ (span.conj().T @ changed), 'fro'))
    unitary = float(np.linalg.norm(value.conj().T @ value-np.eye(q), 'fro'))
    # A normalized, independent finite MES frame need not be orthogonal.
    # V†AV then need not be unitary even for an exactly invariant span and
    # unitary A. Keep that finite estimate distinct from a leaking action,
    # rank loss or a norm-changing operation; do not repair the raw overlap.
    span_preserved = rank == q and max(leakage, gram_change, normalization) <= tolerance
    status = ('computed_conditional' if span_preserved and
              max(source_defect, changed_defect, unitary) <= tolerance else
              'finite_overlap_projection' if span_preserved else 'failed_subspace_checks')
    return {'status': status,
        'matrix': obs.matrix_record(value), 'leakage_frobenius': leakage, 'unitarity_error': unitary,
        'source_gram_matrix': obs.matrix_record(source_gram),
        'transformed_gram_matrix': obs.matrix_record(changed_gram),
        'gram_preservation_error': gram_change, 'normalization_error': normalization,
        'gram_condition_number': float((singular[0]/singular[-1])**2) if rank == q else None,
        'span_rank': rank, 'span_singular_values': singular.tolist(),
        'span_rank_tolerance': float(rank_tolerance), 'tolerance': tolerance,
        'leakage_method': 'distance_to_SVD_span; raw_frame_and_projected_matrix_unchanged',
        'source_orthogonality_error': source_defect, 'transformed_orthogonality_error': changed_defect,
        'scope': 'supplied physical action in the declared basis; cycle/framing, gap and transport convergence require separate evidence'}


def mapping_class_overlaps(source_gram, changed_gram, value, *, tolerance=1e-6, coordinate_roundoff=None):
    """Physical projection from contracted MPS Gram/cross-overlap matrices.

    Tr(G_image - M* G_source^+ M) is the squared distance to the actual
    source span. Unlike a direct vector residual it subtracts close numbers;
    retain a conditioning-dependent binary64 allowance and use its upper
    estimate for acceptance. An interval crossing the requested tolerance
    leaves preservation unresolved; it does not detect physical leakage.
    Never polar-repair a physical overlap.
    """
    source_gram, changed_gram, value = [double_array(a, 'Physical overlap matrix')
                                      for a in (source_gram, changed_gram, value)]
    if (source_gram.ndim != 2 or not len(source_gram) or
            source_gram.shape[0] != source_gram.shape[1] or
            any(a.shape != source_gram.shape or not np.all(np.isfinite(a))
                for a in (source_gram, changed_gram, value)) or
            not math.isfinite(tolerance) or not 0 < tolerance < 1):
        raise ValueError('Supply finite square source/image Gram and cross-overlap matrices.')
    q = len(value)
    errors = np.zeros_like(source_gram.real) if coordinate_roundoff is None else double_array(
        coordinate_roundoff, 'Coordinate overlap roundoff', real=True)
    if errors.shape != source_gram.shape or not np.all(np.isfinite(errors)) or np.min(errors) < 0:
        raise ValueError('Supply finite nonnegative entrywise coordinate roundoff allowances.')
    error = float(np.linalg.norm(errors, 'fro'))
    hermitian_floor = 128*np.finfo(np.float64).eps*max(
        1., np.linalg.norm(source_gram, 'fro'), np.linalg.norm(changed_gram, 'fro'))+2*error
    if max(np.linalg.norm(a-a.conj().T, 'fro') for a in (source_gram, changed_gram)) > hermitian_floor:
        raise ValueError('Physical Gram matrices must be Hermitian.')
    weights, vectors = linalg.eigh(source_gram)
    floor = 128*np.finfo(np.float64).eps*max(1., float(weights[-1]))+error
    if min(weights[0], linalg.eigvalsh(changed_gram)[0]) < -floor:
        raise ValueError('Physical Gram matrices must be positive semidefinite.')
    # Gram contractions lose more rank resolution than a direct SVD. Keep
    # their roundoff/input-error floor independent of empirical checks.
    retained = weights > floor
    rank = int(retained.sum())
    inverse = (vectors[:, retained]/weights[retained]) @ vectors[:, retained].conj().T
    squared = float(np.trace(changed_gram-value.conj().T @ inverse @ value).real)
    condition = float(weights[-1]/weights[retained][0]) if rank else 1.
    allowance = 128*np.finfo(np.float64).eps*q*condition*max(1., float(np.linalg.norm(changed_gram, 2)))
    # Propagate overlap input error through Tr(H - M* G^-1 M), including
    # the inverse perturbation. A small final Gram condition alone misses
    # cancellation already incurred in the original candidate coordinates.
    inverse_norm = 1/weights[retained][0] if rank else 0.
    z = np.abs(inverse @ value)
    allowance += float(np.trace(errors)+(2*np.sum(z*errors)+np.sum((z@z.T)*errors)+
        inverse_norm*error*error)/(1-inverse_norm*error))
    if squared < -allowance:
        raise ValueError('Inconsistent physical overlaps give negative squared leakage.')
    leakage = math.sqrt(max(0., squared))
    lower = math.sqrt(max(0., squared-allowance))
    upper = math.sqrt(max(0., squared)+allowance)
    source_defect = float(np.linalg.norm(source_gram-np.eye(q), 'fro'))
    changed_defect = float(np.linalg.norm(changed_gram-np.eye(q), 'fro'))
    gram_change = float(np.linalg.norm(changed_gram-source_gram, 'fro'))
    normalization = float(max(np.max(np.abs(np.diag(source_gram)-1)), np.max(np.abs(np.diag(changed_gram)-1))))
    unitary = float(np.linalg.norm(value.conj().T @ value-np.eye(q), 'fro'))
    frame_preserved = rank == q and max(gram_change, normalization) <= tolerance
    preserved = frame_preserved and upper <= tolerance
    status = ('computed_conditional' if preserved and max(source_defect, changed_defect, unitary) <= tolerance
              else 'finite_overlap_projection' if preserved
              else 'unresolved_projection_precision' if frame_preserved and lower <= tolerance
              else 'failed_subspace_checks')
    return {'status': status, 'matrix': obs.matrix_record(value),
        'leakage_frobenius': upper, 'leakage_central_estimate': leakage,
        'leakage_lower_estimate': lower,
        'leakage_squared_roundoff_allowance': allowance,
        'coordinate_overlap_roundoff_frobenius': error,
        'leakage_method': 'Gram pseudoinverse span distance with conditioning-dependent binary64 upper allowance',
        'unitarity_error': unitary, 'source_gram_matrix': obs.matrix_record(source_gram),
        'transformed_gram_matrix': obs.matrix_record(changed_gram),
        'gram_preservation_error': gram_change, 'normalization_error': normalization,
        'gram_condition_number': condition if rank == q else None, 'span_rank': rank,
        'span_singular_values': np.sqrt(np.maximum(weights[::-1], 0)).tolist(),
        'span_rank_tolerance': math.sqrt(floor),
        'source_orthogonality_error': source_defect, 'transformed_orthogonality_error': changed_defect,
        'tolerance': tolerance,
        'scope': 'finite physical overlap and floating leakage interval; an interval crossing the requested tolerance is unresolved precision, not detected leakage. Ground-space coverage, cycle/framing interpretation and physical state precision remain separate obligations'}


def match_physical_rays(reference_gram, candidate_gram, overlap, *, overlap_errors=(0., 0., 0.)):
    """Match retained rays by their physical overlaps, independently of observables.

    Only a column permutation and individual phases are allowed. The action
    matrices never determine the correspondence; nonorthogonal rays are not
    whitened, mixed, normalized or fitted to an expected modular matrix.
    Independent physical contractions carry a numerical consistency margin;
    small coefficient-product roundoff alone does not describe those inputs.
    """
    ga, gb, cross = [double_array(v, 'Retained frame matrix')
                     for v in (reference_gram, candidate_gram, overlap)]
    if (ga.ndim != 2 or not len(ga) or ga.shape[0] != ga.shape[1] or
            any(v.shape != ga.shape or not np.all(np.isfinite(v)) for v in (ga, gb, cross))):
        raise ValueError('Compare finite equal-size Gram and physical-overlap matrices.')
    q = len(ga)
    errors = double_array(overlap_errors, 'Gram and cross-overlap roundoff', real=True)
    if errors.shape != (3,) or not np.all(np.isfinite(errors)) or np.min(errors) < 0:
        raise ValueError('Supply nonnegative finite Frobenius roundoff allowances for both Grams and the cross overlap.')
    # G_A, G_B and X can come from direct ED/MPS contractions and from
    # C_A* G_source C_B respectively. Their disagreement is not limited by
    # the roundoff of the small coefficient matrices. Apply the same 1e-10
    # consistency scale used when accepting retained overlap entries, plus
    # the supplied coordinate-cancellation allowances. Carry these through
    # PSD, phase/assignment and distance checks, without changing any matrix
    # or the downstream observable-comparison tolerance.
    contraction_errors = np.array([OVERLAP_CONSISTENCY_TOLERANCE*max(1., float(linalg.norm(g, 'fro')))
                                   for g in (ga, gb, cross)])
    ea, eb, ec = map(float, errors+contraction_errors)
    scale = max(1., float(linalg.norm(ga, 2)), float(linalg.norm(gb, 2)))
    floor = 256*np.finfo(np.float64).eps*q*scale
    if any(linalg.norm(g-g.conj().T, 'fro') > floor+2*error for g, error in ((ga, ea), (gb, eb))):
        raise ValueError('Retained frame Gram matrices must be Hermitian.')
    norms_a, norms_b = np.diag(ga).real, np.diag(gb).real
    if min(np.min(norms_a), np.min(norms_b)) <= 0:
        raise ValueError('Frame comparison requires nonzero physical rays.')
    joint = np.block([[ga, cross], [cross.conj().T, gb]])
    joint_allowance = floor+float(linalg.norm(np.array([[ea, ec], [ec, eb]]), 2))
    if linalg.eigvalsh((joint+joint.conj().T)/2)[0] < -joint_allowance:
        raise ValueError('The supplied cross overlaps are inconsistent with the physical Gram matrices.')
    scores = np.abs(cross)/np.sqrt(norms_a[:, None]*norms_b[None, :])
    rows, order = optimize.linear_sum_assignment(-scores)
    best = float(scores[rows, order].sum())
    alternatives = []
    if q > 1:
        for i, j in zip(rows, order):
            cost = -scores.copy()
            cost[i, j] = np.inf
            ri, ci = optimize.linear_sum_assignment(cost)
            alternatives.append(float(scores[ri, ci].sum()))
    margin = best-max(alternatives) if alternatives else None
    selected = cross[rows, order]
    phase_resolved = bool(np.all(np.abs(selected) > floor+ec))
    score_error = (ec + .5*float(np.max(scores))*(ea/np.min(norms_a)+eb/np.min(norms_b)))/math.sqrt(float(np.min(norms_a)*np.min(norms_b)))
    tied = bool(margin is not None and margin <= 256*np.finfo(np.float64).eps*q+2*q*score_error)
    answer = {'status': ('ambiguous_ray_matching' if tied else 'aligned') if phase_resolved else 'unresolved_ray_phases',
        'candidate_column_order': order.tolist(), 'overlap_matrix': obs.matrix_record(cross),
        'matched_overlap_magnitudes': scores[rows, order].tolist(),
        'assignment_score': best, 'alternative_assignment_margin': margin,
        'assignment_tied_at_roundoff': tied,
        'overlap_roundoff_frobenius': [ea, eb, ec],
        'physical_contraction_consistency_frobenius': contraction_errors.tolist(),
        'joint_gram_roundoff_allowance': joint_allowance,
        'reference_gram_matrix': obs.matrix_record(ga), 'candidate_gram_matrix': obs.matrix_record(gb),
        'scope': 'Measured physical-ray correspondence and distances only; no anyon identification, ground-space coverage or state-accuracy certificate. A separated assignment score is not a physical ambiguity bound.'}
    if not phase_resolved:
        return answer
    phases = selected.conj()/np.abs(selected)
    aligned_gram = phases.conj()[:, None]*gb[np.ix_(order, order)]*phases[None, :]
    squared = norms_a+norms_b[order]-2*np.abs(selected)
    answer.update(candidate_ray_phases=obs.matrix_record(phases[:, None]),
        aligned_gram_matrix=obs.matrix_record(aligned_gram),
        gram_difference_frobenius=float(linalg.norm(aligned_gram-ga, 'fro')),
        ray_distance_squared=squared.tolist(), ray_distance_squared_roundoff_allowance=floor+ea+eb+2*ec,
        ray_distance_estimates=np.sqrt(np.maximum(0., squared)).tolist())
    return answer


def compare_action_frames(reference, candidate, reference_gram, candidate_gram, overlap, *,
                          tolerance=None, overlap_errors=(0., 0., 0.)):
    """Compare an action after the observable-independent physical-ray match."""
    a, b = [double_array(v, 'Retained action matrix') for v in (reference, candidate)]
    if (a.ndim != 2 or not len(a) or a.shape[0] != a.shape[1] or
            b.shape != a.shape or any(not np.all(np.isfinite(v)) for v in (a, b)) or
            np.shape(reference_gram) != a.shape or
            tolerance is not None and (not math.isfinite(tolerance) or tolerance <= 0)):
        raise ValueError('Compare finite equal-size action, Gram and physical-overlap matrices.')
    answer = match_physical_rays(reference_gram, candidate_gram, overlap, overlap_errors=overlap_errors)
    answer.update(reference_matrix=obs.matrix_record(a), candidate_matrix=obs.matrix_record(b),
        tolerance=tolerance, within_tolerance=None,
        scope='Finite same-operation comparison in rays matched by physical overlaps. Permutation and ray phases only; no anyon identification, ground-space coverage, state-accuracy certificate or modular-matrix fitting. A separated assignment score is not a physical ambiguity bound.')
    if 'candidate_ray_phases' not in answer:
        return answer
    order = answer['candidate_column_order']
    phases = obs.matrix_from_record(answer['candidate_ray_phases'])[:, 0]
    aligned = phases.conj()[:, None]*b[np.ix_(order, order)]*phases[None, :]
    difference = aligned-a
    maximum = float(np.max(np.abs(difference)))
    answer.update(aligned_matrix=obs.matrix_record(aligned), difference=obs.matrix_record(difference),
        max_entry_error=maximum, frobenius_error=float(linalg.norm(difference, 'fro')),
        within_tolerance=maximum <= tolerance if tolerance is not None and answer['status'] == 'aligned' else None)
    return answer


def _generator_branch_correspondence(reference, candidate, frame_comparison, column_order, tolerance):
    """Keep the declared generator, column labels and every vacuum branch."""
    if (reference.get('word') not in {'S', 'U*S^-1'} or candidate.get('word') != reference['word'] or
            tolerance is not None and (not math.isfinite(tolerance) or tolerance <= 0)):
        raise ValueError('Compare the same retained generator word with a positive tolerance.')
    if (frame_comparison is None) == (column_order is None):
        raise ValueError('Supply measured frame correspondence or a declared column order, not both.')
    order = frame_comparison['candidate_column_order'] if frame_comparison is not None else column_order
    q = len(order)
    if not q or any(type(i) is not int for i in order) or sorted(order) != list(range(q)):
        raise ValueError('Modular correspondence must be a complete column permutation.')
    branches = []
    for value in (reference, candidate):
        rows = value['candidates']
        if len(rows) != q or sorted(row['vacuum_column'] for row in rows) != list(range(q)):
            raise ValueError('Retain every original vacuum branch exactly once.')
        branches.append({row['vacuum_column']: row for row in rows})
    return order, branches


def compare_relative_twists(reference, candidate, frame_comparison=None, *, column_order=None, tolerance=None):
    """Compare every saved generator branch under one column correspondence.

    Tolerance is a complex-plane chord distance between relative phases, not
    the error in the action matrix. No vacuum, chirality or common phase is
    fitted; agreement leaves each source's physical interpretation unchanged.
    Different Hilbert spaces require an explicitly declared column order,
    not a fabricated physical overlap. Such correspondence stays unverified.
    """
    order, branches = _generator_branch_correspondence(reference, candidate, frame_comparison, column_order, tolerance)
    q = len(order)
    result = {'status': 'retained_relative_twists_compared', 'word': reference['word'],
        'frame_comparison': frame_comparison, 'vacuum_comparisons': [],
        'tolerance': tolerance, 'max_phase_chord_error': None, 'within_tolerance': None,
        'scope': 'Empirical relative-phase differences in physically matched rays; all vacuum branches retained. Chord tolerance is dimensionless. No anyon/vacuum identification, physical modular interpretation, state-accuracy bound, bulk limit or forward/inverse twist reassignment.'}
    if frame_comparison is None:
        result.update(candidate_column_order=list(order), physical_correspondence='caller_declared_not_verified',
            scope='Empirical relative-phase differences under a caller-declared column correspondence; all vacuum branches retained. No physical overlap across Hilbert spaces, target-driven matching, anyon/vacuum identification, numerical-accuracy certification or thermodynamic extrapolation. The original operation direction and interpretation remain unchanged.')
    elif frame_comparison['status'] != 'aligned':
        result['status'] = 'unresolved_ray_correspondence'
        return result
    for vacuum in range(q):
        left, right = branches[0][vacuum], branches[1][order[vacuum]]
        row = {'reference_vacuum_column': vacuum, 'candidate_vacuum_column': order[vacuum],
            'source_statuses': [left['status'], right['status']],
            'status': 'relative_twist_unavailable', 'within_tolerance': None}
        if all('relative_twist' in v for v in (left, right)):
            matrices = [obs.matrix_from_record(v['relative_twist']) for v in (left, right)]
            if any(m.shape != (q, q) or not np.all(np.isfinite(m)) or
                   np.max(np.abs(m-np.diag(np.diag(m)))) > 1e-12 or
                   np.max(np.abs(np.abs(np.diag(m))-1.)) > 1e-12 for m in matrices):
                raise ValueError('Saved relative twists must be finite diagonal phase matrices.')
            a, b = np.diag(matrices[0]), np.diag(matrices[1])[order]
            difference = b-a
            error = float(np.max(np.abs(difference)))
            row.update(status='compared', reference_relative_twists=obs.matrix_record(a[:, None]),
                candidate_relative_twists=obs.matrix_record(b[:, None]),
                difference=obs.matrix_record(difference[:, None]),
                phase_difference_radians=np.angle(b*a.conj()).tolist(),
                max_phase_chord_error=error,
                within_tolerance=error <= tolerance if tolerance is not None else None)
        result['vacuum_comparisons'].append(row)
    if all(row['status'] == 'compared' for row in result['vacuum_comparisons']):
        error = max(row['max_phase_chord_error'] for row in result['vacuum_comparisons'])
        result.update(max_phase_chord_error=error,
                      within_tolerance=error <= tolerance if tolerance is not None else None)
    else:
        result['status'] = 'incomplete_relative_twist_comparison'
    return result


def compare_generator_s(reference, candidate, frame_comparison=None, *, column_order=None, tolerance=None):
    """Compare complete complex S candidates in their saved vacuum gauges.

    Each decomposition already fixes the row/column phases from the declared
    generator and its possible vacuum. Only the simultaneous label permutation
    from physical ray matching or an explicit declaration is applied here.
    No phase fitting, symmetrization, polar projection or state overlap between
    different Hilbert spaces is used.
    """
    order, branches = _generator_branch_correspondence(reference, candidate, frame_comparison, column_order, tolerance)
    q = len(order)
    result = {'status': 'retained_modular_s_compared', 'word': reference['word'],
        'candidate_column_order': list(order), 'frame_comparison': frame_comparison,
        'physical_correspondence': 'caller_declared_not_verified' if frame_comparison is None else 'measured_ray_overlaps',
        'vacuum_comparisons': [], 'tolerance': tolerance,
        'max_entry_error': None, 'frobenius_error': None, 'within_tolerance': None,
        'scope': 'Empirical complex S differences of saved generator decompositions under the supplied column correspondence and each original vacuum gauge. Every branch and finite defect is retained. No target matching, chirality reversal, state-accuracy certificate, modular interpretation or thermodynamic extrapolation.'}
    if frame_comparison is not None and frame_comparison['status'] != 'aligned':
        return {**result, 'status': 'unresolved_ray_correspondence'}
    for vacuum in range(q):
        left, right = branches[0][vacuum], branches[1][order[vacuum]]
        row = {'reference_vacuum_column': vacuum, 'candidate_vacuum_column': order[vacuum],
            'source_statuses': [left['status'], right['status']],
            'status': 'modular_s_unavailable', 'within_tolerance': None}
        if all('S' in v for v in (left, right)):
            a, b = [obs.matrix_from_record(v['S']) for v in (left, right)]
            if any(m.shape != (q, q) or not np.all(np.isfinite(m)) for m in (a, b)):
                raise ValueError('Saved S candidates must be finite equal-size square matrices.')
            b = b[np.ix_(order, order)]
            difference = b-a
            error = float(np.max(np.abs(difference)))
            row.update(status='compared', reference_S=obs.matrix_record(a), candidate_S=obs.matrix_record(b),
                difference=obs.matrix_record(difference), max_entry_error=error,
                frobenius_error=float(linalg.norm(difference, 'fro')),
                within_tolerance=error <= tolerance if tolerance is not None else None)
        result['vacuum_comparisons'].append(row)
    if all(row['status'] == 'compared' for row in result['vacuum_comparisons']):
        error = max(row['max_entry_error'] for row in result['vacuum_comparisons'])
        result.update(max_entry_error=error,
            frobenius_error=max(row['frobenius_error'] for row in result['vacuum_comparisons']),
            within_tolerance=error <= tolerance if tolerance is not None else None)
    else:
        result['status'] = 'incomplete_modular_s_comparison'
    return result


def modular_generator_candidates(projection, *, word, tolerance=1e-7):
    """Interpret a declared S or U S^-1 action in one physical MES basis.

    The measured matrix is V† A V, with the *same* MES frame on both sides.
    For each possible vacuum v, fix the MES phases using row v, extract the
    diagonal phases of U from column v, and obtain S† = U† R. This uses the
    vacuum-row positivity and diagonal-twist hypotheses, not supplied anyon
    data. U includes the framing phase; normalized spins are U_aa/U_vv.
    For a direct S action, that row instead fixes the MES phases and common
    action phase; retain S without inferring U or any relative twists.
    A candidate is conditional even when its floating-point checks pass.

    Nonorthogonal finite MES frames retain finite estimates and their defects;
    a leaking physical action remains a failed projection. Neither receives
    exact modular-data acceptance. Phase fixing never orthogonalizes a frame
    or replaces the measured R.
    """
    if word not in {'S', 'U*S^-1'}:
        raise ValueError('The qualified generator words are S and U*S^-1 in the measured action direction.')
    if not math.isfinite(tolerance) or not 0 < tolerance < 1:
        raise ValueError('Use a finite positive numerical tolerance below one.')
    raw = obs.matrix_from_record(projection['matrix'])
    if raw.ndim != 2 or raw.shape[0] != raw.shape[1] or not len(raw) or not np.all(np.isfinite(raw)):
        raise ValueError('Use a finite square physical projection.')
    q, candidates = len(raw), []
    projection_checks = ('leakage_frobenius', 'unitarity_error', 'source_orthogonality_error',
                         'transformed_orthogonality_error')
    valid_projection = (projection.get('status') == 'computed_conditional' and
        all(math.isfinite(projection[k]) and 0 <= projection[k] <= tolerance for k in projection_checks))
    finite_projection = (projection.get('status') == 'finite_overlap_projection' and
        projection.get('span_rank') == q and
        all(math.isfinite(projection.get(k, float('inf'))) and
            0 <= projection[k] <= tolerance for k in
            ('leakage_frobenius', 'gram_preservation_error', 'normalization_error')))
    for vacuum in range(q):
        anchor = np.min(np.abs(raw[vacuum]))
        column = np.min(np.abs(raw[:, vacuum]))
        if min(anchor, column) <= tolerance:
            candidates.append({'vacuum_column': vacuum, 'status': 'unresolved_vacuum_anchor',
                               'minimum_anchor_magnitude': float(min(anchor, column))})
            continue
        phases = raw[vacuum]/np.abs(raw[vacuum])
        gauge = phases[vacuum]/phases
        changed = gauge.conj()[:, None]*raw*gauge[None, :]
        if word == 'S':
            s = phases[vacuum].conjugate()*changed
            additional = {'common_action_phase': obs.matrix_record(np.array([[phases[vacuum]]]))}
        else:
            u = changed[:, vacuum]/np.abs(changed[:, vacuum])
            s = (u.conj()[:, None]*changed).conj().T
            additional = {'U': obs.matrix_record(np.diag(u)),
                          'relative_twist': obs.matrix_record(np.diag(u/u[vacuum]))}
        errors = {'S_unitarity_frobenius': float(np.linalg.norm(s.conj().T @ s-np.eye(q), 'fro')),
            'S_symmetry_frobenius': float(np.linalg.norm(s-s.T, 'fro')),
            'vacuum_row_imaginary_norm': float(np.linalg.norm(s[vacuum].imag))}
        if word == 'U*S^-1':
            errors['generator_product_frobenius'] = float(np.linalg.norm(changed @ s-np.diag(u), 'fro'))
        qualified = valid_projection and max(errors.values()) <= tolerance and np.min(s[vacuum].real) > 0
        candidates.append({'vacuum_column': vacuum,
            'status': ('computed_conditional' if qualified else
                       'finite_overlap_estimate' if finite_projection else 'finite_decomposition_only'),
            'basis_phases': obs.matrix_record(gauge[:, None]),
            'S': obs.matrix_record(s), **additional,
            'dimensions': dimensions_from_s(s, vacuum_column=vacuum),
            'errors': errors})
    count = sum(c.get('status') == 'computed_conditional' for c in candidates)
    finite_count = sum(c.get('status') == 'finite_overlap_estimate' for c in candidates)
    return {'status': ('conditional_candidates' if count else 'finite_overlap_estimates'
                       if finite_count else 'unresolved_modular_interpretation'),
        'S': None, 'T': None, 'word': word, 'projection': projection,
        'candidates': candidates, 'conditional_candidate_count': count,
        'finite_estimate_count': finite_count,
        'tolerance': tolerance,
        'matrix_convention': 'V.adjoint @ physical_action @ V; columns use the same retained MES basis',
        'assumptions': ('physical action realizes the declared word up to a common phase on a complete torus ground span; '
            'basis columns are MES flux states; the vacuum row of S is positive'+
            (' and U is diagonal in this basis' if word == 'U*S^-1' else '')),
        'ambiguities': ['all vacuum-column choices retained', 'unidentified anyon labels',
                        'physical orientation and chirality', 'framing and physical meaning of the common action phase'],
        'scope': ('conditional generator interpretation, not category identification; no vacuum is chosen from expected data. '+
            ('Relative twists remove the common phase without determining central charge. '
             'Their unit modulus is constructed, and generator_product_frobenius is algebraically the S-unitarity residual; neither supplies an independent physical T check.' if word == 'U*S^-1'
             else 'A direct S action supplies no T, topological spins or central charge.'))}


def parallel_transport(frames, *, endpoint_image=None, gap_lower_estimates=None, tolerance=1e-7, observer=None):
    """Discrete forward Berry transport, with an explicit endpoint identification.

    A link is the adjoint of polar(V_j† V_{j+1}). The final physical operation
    maps the last frame into the initial Hamiltonian's coordinates. This keeps
    non-Abelian gauge covariance and distinguishes transport from an arbitrary
    phase convention. Path refinement is still needed for convergence.
    """
    if len(frames) < 2 or not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError('Supply at least two ordered frames and a positive tolerance.')
    frames = [double_array(v, 'Transport frame') for v in frames]
    shape = frames[0].shape
    if len(shape) != 2 or not shape[1] or any(v.shape != shape or not np.all(np.isfinite(v)) for v in frames):
        raise ValueError('All transport frames must have the same physical dimensions.')
    q = shape[1]
    endpoint = frames[-1] if endpoint_image is None else double_array(endpoint_image, 'Identified endpoint frame')
    if endpoint.shape != shape or not np.all(np.isfinite(endpoint)):
        raise ValueError('Endpoint identification must preserve the physical frame dimensions.')
    if any(np.linalg.norm(v.conj().T @ v-np.eye(q), 'fro') > tolerance for v in [*frames, endpoint]):
        raise ValueError('Transport requires orthonormal physical frames.')
    gaps = gap_lower_estimates
    if gaps is not None and (len(gaps) != len(frames) or any(not math.isfinite(g) for g in gaps)):
        raise ValueError('Supply one finite retained gap lower estimate per path frame.')
    accumulated = np.eye(q, dtype=np.complex128)
    records = []
    closure = float(np.linalg.norm(endpoint-frames[0] @ (frames[0].conj().T @ endpoint), 'fro'))
    links = [(frames[i], frames[i+1]) for i in range(len(frames)-1)] + [(endpoint, frames[0])]
    for number, (left, right) in enumerate(links):
        started = time.monotonic()
        _observe(observer, 'transport_link_start', completed=number, total=len(links), columns=q)
        try:
            overlap = left.conj().T @ right
            u, singular, vh = linalg.svd(overlap, full_matrices=False)
        except Exception:
            _observe(observer, 'transport_link_failure', completed=number, total=len(links),
                     elapsed_seconds=time.monotonic()-started)
            raise
        _observe(observer, 'transport_link_return', completed=number+1, total=len(links),
                 elapsed_seconds=time.monotonic()-started)
        records.append({'link': number, 'singular_values': singular.tolist(),
                        'minimum_singular_value': float(np.min(singular))})
        if np.min(singular) <= tolerance:
            return {'status': 'unresolved_singular_link', 'holonomy': None, 'links': records,
                    'endpoint_leakage_frobenius': closure,
                    'reason': 'Refine or revise the path and verify subspace tracking; no arbitrary null-space completion.'}
        accumulated = (u @ vh).conj().T @ accumulated
    # Endpoint leakage is physical, independent of a polar link's unitarity.
    return {'status': 'computed_conditional' if closure <= tolerance else 'unresolved_endpoint_subspace',
        'holonomy': obs.matrix_record(accumulated), 'links': records, 'endpoint_leakage_frobenius': closure,
        'unitarity_error': float(np.linalg.norm(accumulated.conj().T @ accumulated-np.eye(q), 'fro')),
        'gap_status': 'unassessed' if gaps is None else 'positive_sampled_lower_estimates' if min(gaps) > 0 else 'unresolved',
        'minimum_sampled_gap_lower_estimate': min(gaps) if gaps is not None else None,
        'convention': 'forward parallel transport; adjoint polar overlaps; mapped endpoint closed onto initial frame',
        'scope': 'discrete geometric holonomy; path/size convergence, intervening gaps and mapping-class identification remain required'}


def chern_grid(frames, *, tolerance=1e-7, observer=None):
    """Fukui--Hatsugai--Suzuki determinant links on a periodic parameter grid.

    Physical coordinates are periodically identified in both directions.
    Caller-side endpoint and spectral checks justify that identification.
    SciPy SVD supplies the polar overlaps, including non-Abelian frames.
    Discrete integrality does not establish the continuum Chern number.
    Reference: https://arxiv.org/abs/cond-mat/0503172, equations (7)--(9),(16).
    """
    if (not isinstance(frames, (list, tuple)) or len(frames) < 2 or
            not isinstance(frames[0], (list, tuple)) or len(frames[0]) < 2 or
            any(len(row) != len(frames[0]) for row in frames) or
            not math.isfinite(tolerance) or not 0 < tolerance < 1):
        raise ValueError('Supply a rectangular periodic grid of frames and a positive tolerance below one.')
    grid = [[double_array(v, 'Chern grid physical frame') for v in row] for row in frames]
    nx, ny, shape = len(grid), len(grid[0]), grid[0][0].shape
    if (len(shape) != 2 or not shape[1] or shape[0] < shape[1] or
            any(v.shape != shape or not np.all(np.isfinite(v)) for row in grid for v in row)):
        raise ValueError('Every grid point must have the same finite physical dimension and retained rank.')
    q = shape[1]
    grams = [float(np.linalg.norm(v.conj().T @ v - np.eye(q), 'fro')) for row in grid for v in row]
    if max(grams) > tolerance:
        raise ValueError('Chern measurement requires orthonormal physical frames; no implicit repair.')
    links = np.empty((2, nx, ny), np.complex128)
    records = []
    for axis in range(2):
        for i in range(nx):
            for j in range(ny):
                ordinal = len(records)
                _observe(observer, 'chern_link_start', completed=ordinal, total=2*nx*ny, columns=q)
                other = grid[(i+1) % nx][j] if axis == 0 else grid[i][(j+1) % ny]
                try:
                    u, singular, vh = linalg.svd(grid[i][j].conj().T@other, full_matrices=False)
                except Exception:
                    _observe(observer, 'chern_link_failure', completed=ordinal, total=2*nx*ny)
                    raise
                smallest = float(min(singular))
                records.append({'axis': axis, 'point': [i, j], 'singular_values': singular.tolist(),
                                'minimum_singular_value': smallest})
                _observe(observer, 'chern_link_return', completed=ordinal+1, total=2*nx*ny, columns=q)
                if smallest <= tolerance:
                    return {'status': 'unresolved_singular_link', 'chern_integer': None,
                            'links': records, 'grid_shape': [nx, ny], 'rank': q,
                            'grid_convergence': 'unassessed', 'continuum_chern_number': None}
                # The determinant of the polar overlap is det(V†W)/|det(V†W)|.
                # It avoids determinant underflow for a multi-column frame.
                links[axis, i, j] = np.linalg.slogdet(u@vh)[0]
    ux, uy = links
    flux = np.angle(ux*np.roll(uy, -1, axis=0)*np.roll(ux, -1, axis=1).conj()*uy.conj())
    total = math.fsum(float(v) for v in flux.flat)/(2*math.pi)
    nearest = round(total)
    integer_error = abs(total-nearest)
    margin = float(math.pi-np.max(np.abs(flux)))
    status = ('unresolved_branch_cut' if margin <= tolerance else
              'computed_discrete' if integer_error <= tolerance else 'unresolved_integrality')
    return {'status': status, 'grid_shape': [nx, ny], 'rank': q,
        'chern_integer': nearest if status == 'computed_discrete' else None,
        'unrounded_flux_over_2pi': total, 'integer_roundoff_error': integer_error,
        'plaquette_phases': flux.tolist(), 'minimum_branch_margin_radians': margin,
        'minimum_link_singular_value': min(r['minimum_singular_value'] for r in records),
        'maximum_frame_gram_error': max(grams), 'links': records,
        'convention': 'positive axis-0 then axis-1 orientation; det(V†W) links; C=(2*pi*i)^-1 integral Tr(F)',
        'grid_convergence': 'unassessed', 'continuum_chern_number': None,
        'hall_conductance': None, 'chiral_central_charge': None,
        'scope': 'discrete determinant-line invariant of supplied periodic frames; physical parameter identification, gaps, mesh and size convergence remain separate'}
