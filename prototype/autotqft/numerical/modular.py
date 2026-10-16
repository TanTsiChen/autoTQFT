"""Small-matrix modular extraction formulas over measured complex overlaps.

These are the phase fixing, three-cut interferometry and rotation decomposition
already used in the qualified numerical science line. They now consume ordinary
arrays, without MES receipts, a study, target data or physical tolerance gates.
NumPy/SciPy own contractions and linear solves. Original overlap magnitudes and
finite nonorthogonality are preserved; no polar/Lowdin repair or theory fit.

Physical inputs still matter: a suitable candidate span, physical MES cuts,
their orientations/label correspondence, and (for action extraction) a justified
microscopic mapping-class operation. An array alone establishes none of these.
See Zhang--Grover--Vishwanath, arXiv:1412.0677, and Zhu--Sheng--Haldane,
arXiv:1305.2255. Their diagonal twist U is called T here. Matrix words below
are explicit representation conventions, not automatic angle-to-word rules.
"""

import numpy as np
from scipy import linalg

from autotqft.numerical.precision import double_array


def subspace_parallel_transport(overlaps, *, endpoint_overlap=None):
    """Discrete subspace parallel transport, optionally closed by a physical map.

    Supply chronological links X[j] = Q[j+1].adjoint @ Q[j] along a sampled
    parameter path. The returned open_transport maps initial-frame coefficients
    to final-frame coefficients; the endpoints may be different Hamiltonians.
    Without endpoint_overlap, matrix and endpoint_overlap are None: an open
    path does not supply a closed operation or require an invented closure.
    For a closed operation, also supply C = Q[0].adjoint @ R @ Q[-1]. R identifies
    final physical coordinates with initial ones; it is not inferred from shape.
    ED columns and native MPS overlaps can supply these same small arrays.
    The caller checks frame orthonormality and physical coordinate conventions.

    SciPy SVD gives each link's polar factor, the standard discrete projector
    parallel transport. Its singular values are returned for path-step refinement.
    Numerically singular links have no unique polar transport and raise
    LinAlgError; there is no physical gap or fidelity threshold. The closure
    is NOT replaced by its polar factor: endpoint loss remains in the result.
    No dynamical energy phase is accumulated and no final matrix is repaired.

    Return U[-1] ... U[0] and link diagnostics; matrix is C times this transport
    only when C was supplied. Under Q[j] -> Q[j] G[j], open_transport transforms
    as G[-1].adjoint @ open_transport @ G[0].
    Under Q[j] -> Q[j] G[j], the matrix changes by G[0].adjoint @ M @ G[0].
    This computes a matrix for the selected subspaces, not automatically
    modular T. The Hamiltonian path, selected low-energy space, intervening gap,
    endpoint action, finite-size effects and common nonuniversal phase require their
    own physical justification. Refine the path to assess discretization.
    See You--Cheng, arXiv:1502.03192, for physical lattice-shear extraction.
    """
    closure = None if endpoint_overlap is None else _matrix(endpoint_overlap)
    q = None if closure is None else len(closure)
    transport = None if q is None else np.eye(q, dtype=np.complex128)
    singular_values = []
    for number, overlap in enumerate(overlaps):
        overlap = _matrix(overlap)
        if q is None:
            q = len(overlap)
            transport = np.eye(q, dtype=np.complex128)
        if overlap.shape != (q, q):
            raise ValueError('All links and any endpoint overlap must have the same rank.')
        try:
            u, singular, vh = linalg.svd(overlap, full_matrices=False, lapack_driver='gesdd')
        except linalg.LinAlgError:
            u, singular, vh = linalg.svd(overlap, full_matrices=False, lapack_driver='gesvd')
        if singular[-1] <= np.finfo(np.float64).eps*q*max(1., singular[0]):
            raise linalg.LinAlgError(
                f'Subspace overlap link {number} is numerically singular; inspect tracking or refine the path.')
        singular_values.append(singular)
        transport = (u @ vh) @ transport
    if not singular_values:
        raise ValueError('Supply at least one chronological overlap link.')
    return {'matrix': None if closure is None else closure @ transport, 'open_transport': transport,
            'endpoint_overlap': closure, 'link_singular_values': np.asarray(singular_values),
            'scope': 'Discrete subspace parallel transport; no modular identification or physical acceptance.'}


def _matrix(value):
    value = double_array(value, 'Measured overlap')
    if value.ndim != 2 or not len(value) or value.shape[0] != value.shape[1] or not np.all(np.isfinite(value)):
        raise ValueError('Supply a finite nonempty square overlap matrix.')
    return value


def phase_fixed_overlap(matrix, *, row=0, column=0):
    """Make one chosen row and column real-positive using ray phases only.

    ``matrix`` is a finite nonempty square overlap array. Unequal frame sizes
    still have raw overlaps; they do not supply this square representative.

    Reuses the two-cut convention of the fermion scientific study. This is a
    representative of the measured overlap, not automatically a labelled S:
    independent cut labels and the Abelian/vacuum anchor remain hypotheses.
    Exactly zero anchors cannot fix a phase; small nonzero anchors are retained
    with their magnitudes for sensitivity analysis, without a physical cutoff.
    Returned left/right phases reproduce the representative from the raw input.
    """
    raw = _matrix(matrix)
    if any(type(i) is not int or not 0 <= i < len(raw) for i in (row, column)):
        raise ValueError('Select an existing anchor row and column.')
    anchor = float(min(np.min(abs(raw[row])), np.min(abs(raw[:, column]))))
    if anchor == 0:
        raise ValueError('A zero anchor does not define a ray phase.')
    right = np.exp(-1j*np.angle(raw[row]))
    changed = raw*right
    left = np.exp(-1j*np.angle(changed[:, column]))
    return {'matrix': left[:, None]*changed, 'left_phases': left,
            'right_phases': right, 'minimum_anchor_magnitude': anchor}


def s_from_three_cuts(overlap21, overlap23, overlap31):
    """Conditional S = R(X21)^-1 R(X23) R(X31) by native linear solve.

    Xab is the physical <MES_a|MES_b>, including the actual source metric.
    Three oriented boundary cycles are b1, b2, b3=b1+b2 with intersection +1;
    the first MES of EACH cut is assumed Abelian. All frames describe the same
    physical span. These are the three-cut interferometry assumptions, not
    facts inferred here. The output uses cut 1's labels, retaining its Abelian
    anchor ambiguity. Two cuts alone do not remove independent label ambiguity.

    Raw finite overlaps need not be unitary. A singular solve fails normally;
    its condition number is reported, not repaired with a pseudoinverse.
    No T is inferred from this formula alone. Retained right phases for X21
    and X31 can additionally enter spins_from_three_cuts under its hypotheses.

    Match bra/ket conventions before comparing with an active operation. If
    M2 = A M1, then X21 = M2† M1 = M1† A† M1, the adjoint of the active
    projection M1† A M1. Independent ray labels/phases must also be matched.
    This identity remains true for nonorthogonal finite MES; it is not a
    reason to conjugate an output merely to improve agreement with a target.
    """
    fixed = [phase_fixed_overlap(x) for x in (overlap21, overlap23, overlap31)]
    a, b, c = [x['matrix'] for x in fixed]
    if a.shape != b.shape or a.shape != c.shape:
        raise ValueError('All three overlaps must have the same dimension.')
    s = linalg.solve(a, b @ c)
    return {'S': s, 'phase_conventions': fixed, 'solve_condition_number': float(np.linalg.cond(a))}


def spins_from_three_cuts(s, right21, right31, *, attachment, vacuum):
    """One conditional relative-spin branch from retained three-cut phases.

    Implements Zhang--Grover--Vishwanath, arXiv:1412.0677v2, Eq. (24):
    theta[a] is proportional to right31[a]/right21[a] * abs(S[a,p])/S[a,p].
    Supply S and the X21/X31 right_phases from s_from_three_cuts, in the same
    cut-1 column order. No new state, overlap or matrix solve is needed.

    All three-cut MES/span/cycle assumptions still apply. ``attachment`` is
    ONE hypothesized Abelian anyon p, not a label selected here from S.
    ``vacuum`` is an explicit cut-1 identity hypothesis used to fix the common
    phase. Repeat for other justified attachments/anchors if unresolved; a
    single returned branch does not establish uniqueness or Abelian character.
    Label permutations must also be applied to the phase vectors. Conjugating
    the complete oriented input conjugates the result; S alone is insufficient.

    This estimator uses phases by definition, including the phases of the two
    supplied vectors. It does not unitarize S or change original overlaps.
    Keep those arrays, their Gram/quality diagnostics and physical assumptions
    with the result. Small nonzero S-column entries are retained with their
    minimum magnitude for sensitivity analysis; an exact zero has no phase.
    No physical tolerance, target fit or branch ranking is imposed.

    These are relative-spin candidates, not a measured Dehn-twist action,
    common framing phase or chiral central charge. Fermionic application needs
    separately justified spin-structure and particle-attachment conventions;
    this formula does not establish a unique fermionic T.
    """
    s = _matrix(s)
    if any(type(i) is not int or not 0 <= i < len(s) for i in (attachment, vacuum)):
        raise ValueError('Select explicit attachment and vacuum label hypotheses.')
    phases = [double_array(v, 'Three-cut right phases') for v in (right21, right31)]
    if any(v.shape != (len(s),) or not np.all(np.isfinite(v)) or np.any(v == 0)
           for v in phases):
        raise ValueError('Supply two finite nonzero phase vectors in the S label order.')
    column = s[:, attachment]
    minimum = float(np.min(abs(column)))
    if minimum == 0:
        raise ValueError('A zero S-column entry leaves this spin branch unresolved.')
    ratio = np.exp(1j*(np.angle(phases[1])-np.angle(phases[0])))
    correction = np.exp(-1j*np.angle(column))
    spin = ratio*correction
    return {'relative_spins': spin/spin[vacuum], 'attachment': attachment,
            'vacuum': vacuum, 'phase_ratio': ratio, 'column_phase_correction': correction,
            'minimum_column_magnitude': minimum}


def from_action(matrix, *, word, vacuum):
    """Conditional generators in ONE MES frame from a supplied physical action.

    ``matrix`` is V† A V, with the same original MES columns on both sides.
    The caller establishes the operation's cycle/framing/fermionic-boundary
    convention, and chooses the explicit hypothesis ``word``: S, T, T*S or
    T*S^-1. No generic spatial rotation is silently assigned a modular word.
    In particular, V† A V and (A V)† V describe opposite operations. The
    latter equals the former's adjoint even for nonorthogonal V. Relate the
    actual frames and oriented cycles before comparing action and cut routes;
    an inverse physical operation requires its own corresponding word.
    ``vacuum`` is one explicit branch; repeat the small calculation for other
    hypotheses if the vacuum is unknown, without selecting by target proximity.

    S and the mixed words use the positive vacuum-row/column convention to fix
    ray phases. For mixed words, phases of the vacuum column give T up to a
    common phase; output relative_T has vacuum entry 1. This phase estimator
    preserves every magnitude in the extracted S and rephased measured action.
    The inverse word uses the ideal-unitary identity S^-1=S†: its finite
    estimator reconstructs the measured action with S†, not necessarily the
    literal inverse of the nonunitary estimated S. It does not repair that
    finite defect or assert an exact modular representation.
    A direct T uses the unchanged complex diagonal ratios and reports its
    off-diagonal norm. Missing S or T is None; a direct S does not supply T.

    Projection leakage/norms are checked separately with the state representation
    in use: vectors.project for ED, native physical overlaps/Grams for MPS.
    No comparison tolerance, phase classifier, central-charge or unique-TQFT claim is added.
    In particular, a fermion operation that changes spin structure needs the
    appropriate sectors and interpretation; the bosonic formula is not a cure.
    """
    raw = _matrix(matrix)
    if word not in {'S', 'T', 'T*S', 'T*S^-1'}:
        raise ValueError('Use an explicitly justified S, T, T*S or T*S^-1 action.')
    if type(vacuum) is not int or not 0 <= vacuum < len(raw):
        raise ValueError('Select one explicit vacuum-column hypothesis.')
    if word == 'T':
        diagonal = np.diag(raw)
        if diagonal[vacuum] == 0:
            raise ValueError('A zero vacuum diagonal does not define relative twists.')
        return {'word': word, 'vacuum': vacuum, 'S': None, 'relative_T': np.diag(diagonal/diagonal[vacuum]),
                'vacuum_amplitude': diagonal[vacuum],
                'offdiagonal_frobenius': float(np.linalg.norm(raw-np.diag(diagonal)))}
    anchor = float(min(np.min(abs(raw[vacuum])), np.min(abs(raw[:, vacuum]))))
    if anchor == 0:
        raise ValueError('A zero vacuum anchor does not define this decomposition.')
    phases = np.exp(1j*np.angle(raw[vacuum]))
    gauge = phases[vacuum]/phases
    changed = gauge.conj()[:, None]*raw*gauge[None, :]
    twists = None
    common = phases[vacuum]
    if word == 'S':
        s = changed/common
    else:
        diagonal = np.exp(1j*np.angle(changed[:, vacuum]))
        s = diagonal.conj()[:, None]*changed
        if word == 'T*S^-1':
            s = s.conj().T
        common = diagonal[vacuum]
        twists = np.diag(diagonal/common)
    return {'word': word, 'vacuum': vacuum, 'S': s, 'relative_T': twists, 'basis_phases': gauge,
            'common_phase': common, 'rephased_matrix': changed,
            'minimum_anchor_magnitude': anchor}
