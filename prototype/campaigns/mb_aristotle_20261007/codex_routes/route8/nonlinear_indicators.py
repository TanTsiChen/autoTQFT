"""Pivotal rotation diagnostics in Izumi's trivial-character coordinates.

Run with python in <local-python-env>, from this directory.  --exact uses exact
number-field arithmetic; --search performs local C* optimization only.
Neither a failed search nor a compatible indicator constructs/excludes a
general spherical NGDimSystem. See NONLINEAR_INDICATORS.tex for the proofs.
"""

import argparse
from dataclasses import asdict
from itertools import product
import json
from pathlib import Path
import time

import numpy as np
from scipy import linalg
from scipy.optimize import least_squares
import sympy as sp

from izumi_experiment import (GramProblem, affine_basis, gram_residuals,
                              linear_residuals, report, trivial_branch)
from trivial_branch_exact import z3_plus_6_data


def encoded(z):
    return [float(complex(z).real), float(complex(z).imag)]


def scalar_indicators(br, b):
    """Trace formulas, meaningful as categorical indicators only at solutions.

    nu4_raw is the contraction of the rho-rho-rho recoupling block L with
    the two Frobenius rotations (Izumi, the remark after period three).
    The odd-order simplification uses linear Fourier/reflection equations,
    and therefore holds at our approximate candidates too.
    """
    n, k = br.n, br.k
    assert br.charges == (0,) * k and len(set(br.roots)) == 1
    assert br.epsilon == 1 and br.pairing == tuple(range(k))
    beta, a, _, c = br.phases()
    q = np.trace(beta.conj())
    nu3 = c.sum() / np.sqrt(n) * np.sum(a * np.diag(beta.conj()))
    raw = q / br.d
    for h, j in product(range(n), repeat=2):
        raw += (c[0] / np.sqrt(n) * beta[h, (-j-h) % n]
                * beta[j, (-j) % n] * a[h] * a[j]
                * np.einsum('rruu->', b[(j-h) % n]))
    out = {'nu3': encoded(nu3), 'nu4_raw': encoded(raw)}
    if n % 2:
        simplified = q * (1 / br.d + np.einsum('urru->', b[0]))
        assert abs(raw - simplified) < 2e-9
        gamma = q / np.sqrt(n)
        sdim, adim = k * (k+1)//2 - 1, k * (k-1)//2
        allowed = [gamma * (s - 1j*t)
                   for s in range(-sdim, sdim+1, 2)
                   for t in range(-adim, adim+1, 2)]
        out.update(nu4_zero_block=encoded(simplified),
                   nu4_allowed=[encoded(x) for x in allowed],
                   distance_to_nu4_inventory=float(min(abs(raw-x) for x in allowed)))
    else:
        # Necessary Gaussian-integer condition, without an unjustified
        # odd-order reduction. This is not a sufficient indicator test.
        out['distance_to_gaussian_integer'] = float(abs(
            raw - round(raw.real) - 1j*round(raw.imag)))
    return out


def exact_controls():
    field, q, ii, z, c, d, a, b, _ = z3_plus_6_data()
    one, zero, cv = field.one, field.zero, field.from_sympy
    integer = lambda j: cv(sp.Integer(j))
    conj = lambda v: cv(sp.conjugate(field.to_sympy(v)).expand(complex=True))
    show = lambda v: str(sp.simplify(field.to_sympy(v)))
    beta = lambda g, h: z ** ((g*h) % 3)
    n, k, m = 3, 2, 6
    # Matrix coefficient lists avoid symbolic simplification of algebraic
    # radicals. Every equality below is equality of number-field elements.
    j1 = [[zero for _ in range(m)] for _ in range(m)]
    j2 = [[zero for _ in range(m)] for _ in range(m)]
    for h, r in product(range(n), range(k)):
        j1[((-h) % n)*k+r][h*k+r] = a[h]
        for g in range(n):
            j2[g*k+r][h*k+r] = conj(beta(h,g)*c) / q
    multiply = lambda x, y: [[sum((x[i][h]*y[h][j] for h in range(len(y))), zero)
                              for j in range(len(y[0]))] for i in range(len(x))]
    r3 = multiply(j1, [[conj(v) for v in row] for row in j2])
    cube = multiply(multiply(r3, r3), r3)
    assert all(cube[i][j] == integer(i == j) for i,j in product(range(m), repeat=2))
    nu3 = sum((r3[i][i] for i in range(m)), zero)
    assert nu3 == integer(3) - ii*q
    qsum = sum((conj(beta(g,g)) for g in range(n)), zero)

    def L(left_a, left_i, right_j, right_b):
        x,r = divmod(left_a,k)
        y,s = divmod(left_i,k)
        g,u = divmod(right_j,k)
        zz,t = divmod(right_b,k)
        if x != (zz-y) % n:
            return zero
        return beta(g,zz)*a[(-y) % n]*b((g-y) % n,r,s,t,u)

    # Independent contraction of the full (m^2 by m^2) L block; compare
    # both the collapsed group sum and the zero-block trace formula.
    nu4_full = qsum/d + sum((conj(j2[aa][i])*L(aa,i,j,bb)*j1[bb][j]
                            for aa,i,j,bb in product(range(m), repeat=4)), zero)
    nu4_group = qsum/d + c/q * sum((
        beta(h,(-j-h) % n)*beta(j,(-j) % n)*a[h]*a[j]*b(j-h,r,r,u,u)
        for h,j,r,u in product(range(n),range(n),range(k),range(k))), zero)
    trpb = sum((b(0,u,r,r,u) for r,u in product(range(k), repeat=2)), zero)
    nu4_reduced = qsum*(one/d+trpb)
    assert nu4_full == nu4_group == nu4_reduced == one+integer(2)*ii
    B = [[b(0,i//k,j//k,i % k,j % k) for j in range(k*k)] for i in range(k*k)]
    vectors = [([one,zero,zero,one], -one/d),
               ([one,zero,zero,-one], -one/q),
               ([zero,one,one,zero], -one/q),
               ([zero,one,-one,zero], -ii/q)]
    for vector, eigenvalue in vectors:
        assert all(sum((B[i][j]*vector[j] for j in range(k*k)),zero)
                   == eigenvalue*vector[i] for i in range(k*k))

    # The k=1 control is checked symbolically without adjoining its extra
    # quartic radical: the two nonzero-group coefficients occur only as
    # their sum. The formula is valid for either sign of x.
    t, x = sp.symbols('t x', real=True)
    aa, zz, cc, qq = map(field.to_sympy, (a[1],z,c,q))
    scalar_b = [-t, zz*(t/2+sp.I*x), zz*(t/2-sp.I*x)]
    scalar_raw = field.to_sympy(qsum)*t
    scalar_raw += cc/qq*sum(
        field.to_sympy(beta(h,(-j-h) % n)*beta(j,-j)*a[h]*a[j])
        *scalar_b[(j-h) % n] for h,j in product(range(n),repeat=2))
    assert sp.simplify(sp.expand(scalar_raw)) == 0

    # A genuine automorphism of Q(i,y), y^4=1/192, with sqrt(3)=24y^2.
    # It demonstrates why conjugation cannot replace a formal reverse F
    # after a Galois change of embedding.
    yy = cv(sp.sqrt(sp.sqrt(3)/24))
    assert cv(field.ext.as_expr()) == ii+q+yy
    sigma_gen = ii-q+ii*yy
    def sigma(value):
        result = zero
        for coefficient in value.to_list():
            result = result*sigma_gen + field.convert(coefficient)
        return result
    minpoly_at_sigma = zero
    for coefficient in field.mod.to_list():
        minpoly_at_sigma = minpoly_at_sigma*sigma_gen+field.convert(coefficient)
    assert minpoly_at_sigma == zero
    assert sigma(ii) == ii and sigma(q) == -q and sigma(yy) == ii*yy
    assert sigma(d) == integer(3)-integer(2)*q
    assert sigma(conj(yy)) == ii*yy and conj(sigma(yy)) == -ii*yy
    assert sigma(nu3) == integer(3)+ii*q and sigma(nu4_full) == one+integer(2)*ii
    return {
        'scope': 'exact Izumi C* controls; no general spherical normal form assumed',
        'Z3_plus_6': {'nu2': 1, 'nu3': show(nu3), 'nu4': show(nu4_full),
            'alpha3': 6, 'alpha4': 39,
            'E3_eigenmultiplicities_1_zeta3_zeta3sq': [4,0,2],
            'E4_eigenmultiplicities_1_minus1_i_minusi': [12,11,9,7],
            'E4_square_trace': 7,
            'B0_spectrum': {'-1/d': 1, '-1/sqrt(3)': 2, '-i/sqrt(3)': 1},
            'checked': ['R3^3=I (36 exact entries)',
                        'nu4: full L contraction = group sum = zero-block trace',
                        'four explicit B0 eigenvectors']},
        'Z3_plus_3': {'nu2': 1, 'nu3': show(nu3/integer(2)), 'nu4': 0,
            'alpha3': 3, 'alpha4': 12,
            'E3_eigenmultiplicities_1_zeta3_zeta3sq': [2,0,1],
            'E4_eigenmultiplicities_1_minus1_i_minusi': [4,4,2,2],
            'E4_square_trace': 4,
            'checked': 'nu4 full group sum vanishes identically in t,x'},
        'galois': {'field_degree': field.mod.degree(),
            'automorphism': 'i -> i, y -> i*y, sqrt(3) -> -sqrt(3), y^4=1/192',
            'dimension_image': show(sigma(d)),
            'nu3_image': show(sigma(nu3)), 'nu4_image': show(sigma(nu4_full)),
            'conjugation_commutes': False,
            'scope': 'p1-p10 algebraic identities transport with formal reverse coefficients; C* positivity need not transport'}
    }


def fourth_multiplicity_checks():
    """Exact integer verification of the cyclic odd-order spectral lemma.

    The uniform proof is in the TeX note. These finite checks audit the
    multiplicity formulas, including trace(E4^2), for both Gauss-sum signs.
    """
    count = 0
    for n,k in product(range(3,32,2),range(1,13)):
        alpha, half = n+n*n*k*k, 1+n*k
        ps, pa = k*(k+1)//2-1, k*(k-1)//2
        for S,A,sign in product(range(-ps,ps+1,2),range(-pa,pa+1,2),(-1,1)):
            # gamma= +/-1 for n=1 mod 4; +/-i for n=3 mod 4.
            re, im = (sign*S,-sign*A) if n % 4 == 1 else (sign*A,sign*S)
            numerators = [alpha+half+2*re, alpha+half-2*re,
                          alpha-half+2*im, alpha-half-2*im]
            assert all(v >= 0 and v % 4 == 0 for v in numerators)
            counts = [v//4 for v in numerators]
            assert sum(counts) == alpha
            assert counts[0]-counts[1] == re and counts[2]-counts[3] == im
            assert counts[0]+counts[1]-counts[2]-counts[3] == half
            count += 1
    return {'scope': 'cyclic odd N>=3, positive FS sign, scalar C, all-trivial characters',
            'theorem': 'every allowed zero-block signature gives nonnegative integral fourth-rotation multiplicities for all k>=1',
            'finite_audit': {'odd_N': [3,31], 'k': [1,12], 'signatures_checked': count},
            'not_asserted': 'an allowed zero block extends to b_g or to a category'}


def third_centre_checks():
    """Audit the Eisenstein-integer argument against centre unit moments.

    If 3 is prime to N(k^2*N+4), the Cauchy/centre/Galois inputs force
    nu3=0 or k according to the quadratic character of Delta at 3.
    Rephase c so that a single N-dimensional block has trace +1 (N=1
    modulo 3) or -1 (N=2 modulo 3). Coefficients are integer pairs in
    Z[omega], omega^2=-1-omega. No floating point is used here.
    """
    checked, examples = 0, []
    for n,k in product(range(2,42),range(1,19)):
        delta = n*(n*k*k+4)
        if delta % 3 == 0:
            continue
        forced = 0 if delta % 3 == 1 else k
        sign = 1 if n % 3 == 1 else -1
        solutions = []
        for m0 in range(k+1):
            for m1 in range(k-m0+1):
                m2 = k-m0-m1
                pair = (sign*(m0-m2),sign*(m1-m2))
                if pair == (forced,0):
                    solutions.append([m0,m1,m2])
        expected = ([] if n % 3 == 2 else
                    [[k//3]*3] if k % 3 == 0 else [[k,0,0]])
        assert solutions == expected, (n,k,solutions,expected)
        checked += 1
        if (n,k) in [(5,3),(5,6),(8,3),(8,6),(10,3),(7,6),(7,4),(10,4)]:
            examples.append({'N':n,'k':k,'Delta':delta,'forced_nu3':forced,
                             'allowed_C_multiplicities_up_to_phase':solutions})
    return {'hypotheses': ['all characters trivial in the Izumi rotation normal form',
                           'centre indicator formula and a-b moments',
                           'Cauchy prime support and quadratic cyclotomic Galois action'],
            'exclusion': 'N=2 mod 3 and 3|k: no trivial-character solution',
            'balanced_case': 'N=1 mod 3 and 3|k: the three C phases each have multiplicity k/3',
            'scalar_case': 'N=1 mod 3 and 3 does not divide k: C scalar with nu3=k',
            'finite_integer_audit_cases':checked, 'examples':examples,
            'formal_status':'proved in NONLINEAR_INDICATORS.tex; not yet connected to NGDimSystem'}


def run_exact():
    output = {'controls': exact_controls(), 'fourth_multiplicities': fourth_multiplicity_checks(),
              'third_centre':third_centre_checks()}
    path = Path('results/nonlinear_indicators_exact.json')
    path.write_text(json.dumps(output, indent=2)+'\n')
    print(json.dumps(output, indent=2), flush=True)


def diagnostics(br, b):
    B = b.transpose(0,1,3,2,4).reshape(br.n,br.k**2,br.k**2)
    grams = gram_residuals(br,b)
    diagonal = offdiagonal = 0.0
    by_group = []
    for g in range(br.n):
        dd = oo = 0.0
        for residual in grams.values():
            matrix = residual[g]
            diag = np.diag(np.diag(matrix))
            dd += float(np.linalg.norm(diag)**2)
            oo += float(np.linalg.norm(matrix-diag)**2)
        diagonal += dd
        offdiagonal += oo
        by_group.append({'diagonal_l2': dd**0.5, 'offdiagonal_l2': oo**0.5})
    return {'gram_diagonal_l2': diagonal**0.5, 'gram_offdiagonal_l2': offdiagonal**0.5,
            'gram_by_group': by_group,
            'B0_eigenvalues': [encoded(v) for v in np.linalg.eigvals(B[0])],
            'indicator_diagnostics': scalar_indicators(br,b)}


def run_search(args):
    outdir = Path('results/indicator_search')
    outdir.mkdir(parents=True,exist_ok=True)
    cases = [(3,1),(3,2),(5,3),(5,4),(6,3),(6,4)]
    for n,k in cases:
        for root in (range(3) if k >= 3 else [0]):
            br = trivial_branch(n,k,root=root)
            begin = time.monotonic()
            b0,Z,err,homdim = affine_basis(br)
            assert err < 1e-9
            problem = GramProblem(br,b0,Z)
            seed = args.seed + n*1000+k*100+root
            rng = np.random.default_rng(seed)
            records, best = [], None
            stem = outdir/br.label()
            print(json.dumps({'case': br.label(), 'affine_dim': Z.shape[-1]}),flush=True)
            with stem.with_suffix('.jsonl').open('w') as journal:
                for start in range(args.starts):
                    x = rng.normal(size=Z.shape[-1])
                    if len(x):
                        x *= np.sqrt(max(k*k-k/br.d-np.linalg.norm(b0)**2,0))/np.linalg.norm(x)
                        sol = least_squares(problem.fun,x,jac=problem.jac,method='lm',
                            max_nfev=args.max_nfev,ftol=1e-11,xtol=1e-11,gtol=1e-11)
                        x = sol.x
                        status, nfev, optimality = int(sol.status), int(sol.nfev), float(sol.optimality)
                    else:
                        status, nfev, optimality = 1, 0, 0.0
                    b = problem.b(x)
                    norm = float(np.linalg.norm(problem.fun(x)))
                    row = {'start': start, 'seed': seed, 'gram_l2': norm,
                           'nfev': nfev, 'solver_status': status, 'optimality': optimality,
                           **diagnostics(br,b)}
                    records.append(row)
                    journal.write(json.dumps(row)+'\n')
                    journal.flush()
                    print(json.dumps({'case':br.label(),'start':start,'gram_l2':norm,
                                      'nu4':row['indicator_diagnostics']['nu4_raw'],
                                      'nfev':nfev,'status':status}),flush=True)
                    if best is None or norm < best[0]:
                        best = norm,b.copy()
                        np.savez_compressed(stem.with_suffix('.npz'),b=b,x=x,branch=json.dumps(asdict(br)))
                    # Persist the whole current result after every start.
                    result = {'branch':asdict(br),'affine_dim':Z.shape[-1],
                              'homogeneous_dim':homdim,'starts':records,
                              'best':report(br,best[1]), 'best_diagnostics':diagnostics(br,best[1]),
                              'seconds':time.monotonic()-begin,
                              'scope':'local C* search, scalar C; no nonexistence certificate'}
                    stem.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')


def run_constrained(args):
    """Fix nu4=1 exactly as a linear constraint, then search the quadratics.

    This target is one permitted signature for (N,k)=(5,4). It is selected
    from the nearest permitted value to the best unconstrained candidate;
    this is a small diagnostic, not an exhaustive signature search.
    """
    br = trivial_branch(5,4,root=2)
    b0,Z,err,_ = affine_basis(br)
    assert err < 1e-9
    beta, _, _, _ = br.phases()
    q = np.trace(beta.conj())
    offset = q*(1/br.d+np.einsum('urru->',b0[0]))
    functional = q*np.einsum('urrup->p',Z[0])
    A = np.vstack((functional.real,functional.imag))
    target = 1+0j
    rhs = np.array([(target-offset).real,(target-offset).imag])
    origin = linalg.lstsq(A,rhs)[0]
    assert np.max(abs(A @ origin-rhs)) < 1e-12
    nullspace = linalg.null_space(A)
    constrained0, constrainedZ = b0+Z @ origin, Z @ nullspace
    problem = GramProblem(br,constrained0,constrainedZ)
    rng = np.random.default_rng(args.seed+540021)
    records, best = [], None
    path = Path('results/indicator_constrained_n5_k4.json')
    for start in range(args.starts):
        x = rng.normal(size=constrainedZ.shape[-1])
        x *= np.sqrt(max(br.k**2-br.k/br.d-np.linalg.norm(constrained0)**2,0))/np.linalg.norm(x)
        sol = least_squares(problem.fun,x,jac=problem.jac,method='lm',max_nfev=args.max_nfev,
                            ftol=1e-11,xtol=1e-11,gtol=1e-11)
        b = problem.b(sol.x)
        diagnostic = diagnostics(br,b)
        assert abs(complex(*diagnostic['indicator_diagnostics']['nu4_raw'])-target) < 2e-10
        norm = float(np.linalg.norm(problem.fun(sol.x)))
        row = {'start':start,'gram_l2':norm,'nfev':int(sol.nfev),'solver_status':int(sol.status),
               'optimality':float(sol.optimality),**diagnostic}
        records.append(row)
        if best is None or norm < best[0]:
            best = norm,b.copy()
            np.savez_compressed(path.with_suffix('.npz'),b=b,x=sol.x,branch=json.dumps(asdict(br)))
        result = {'branch':asdict(br),'seed':args.seed+540021,'nu4_target':encoded(target),
                  'affine_dimension_before':Z.shape[-1],'affine_dimension_after':constrainedZ.shape[-1],
                  'starts':records,'best':report(br,best[1]),'best_diagnostics':diagnostics(br,best[1]),
                  'scope':'nu4=1 imposed; four local starts do not exclude this signature'}
        path.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({'start':start,'gram_l2':norm,'nu4':diagnostic['indicator_diagnostics']['nu4_raw']}),flush=True)


def run_validation():
    """Independent full-F checks of controls and an even-order contraction."""
    from spherical_experiment import cuntz_matrices
    controls = []
    for k in (1,2):
        br = trivial_branch(3,k)
        with np.load(Path('results/indicator_search')/(br.label()+'.npz')) as saved:
            b = saved['b']
        trees, reverse = cuntz_matrices(br,b)
        check = trees.verify(all_mixed=True)
        check['specified_reverse_error'] = float(np.max(abs(
            trees.F[3,3,3,3]@reverse-np.eye(len(reverse)))))
        assert check['pentagon_max'] < 2e-12 and check['specified_reverse_error'] < 2e-12
        controls.append({'N':3,'k':k,**check})
    br = trivial_branch(6,3)
    rng = np.random.default_rng(600312)
    b = rng.normal(size=(6,3,3,3,3))+1j*rng.normal(size=(6,3,3,3,3))
    _, reverse = cuntz_matrices(br,b)
    n,k,m = br.n,br.k,br.n*br.k
    beta,a,_,c = br.phases()
    J1,J2 = np.zeros((m,m),complex),np.zeros((m,m),complex)
    for h,r in product(range(n),range(k)):
        J1[((-h) % n)*k+r,h*k+r] = a[h]
        for g in range(n):
            J2[g*k+r,h*k+r] = np.conj(beta[h,g]*c[r])/np.sqrt(n)
    full = np.trace(beta.conj())/br.d + np.einsum(
        'ai,aijb,bj->',J2.conj(),reverse[n:,n:].reshape((m,)*4),J1)
    raw = complex(*scalar_indicators(br,b)['nu4_raw'])
    error = float(abs(full-raw))
    assert error < 2e-12
    output = {'full_pentagon_controls':controls,
              'even_order_full_L_vs_group_sum_error':error,
              'even_order_check_scope':'arbitrary random b, N=6,k=3; not a solution'}
    Path('results/nonlinear_indicators_validation.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exact',action='store_true')
    parser.add_argument('--search',action='store_true')
    parser.add_argument('--constrained',action='store_true')
    parser.add_argument('--validate',action='store_true')
    parser.add_argument('--starts',type=int,default=4)
    parser.add_argument('--max-nfev',type=int,default=250)
    parser.add_argument('--seed',type=int,default=20261015)
    arguments = parser.parse_args()
    if not any((arguments.exact,arguments.search,arguments.constrained,arguments.validate)):
        parser.error('select --exact, --search, --constrained, and/or --validate')
    if arguments.exact:
        run_exact()
    if arguments.search:
        run_search(arguments)
    if arguments.constrained:
        run_constrained(arguments)
    if arguments.validate:
        run_validation()
