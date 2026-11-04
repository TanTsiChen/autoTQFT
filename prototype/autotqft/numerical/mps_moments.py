"""Optional second moments and selected products of prepared finite native MPS.

TeNPy owns the MPO, its local operators, charge-block contractions and cached
environments. Complete local Hamiltonian products share identical contraction
prefixes in one Hamiltonian environment; this does not form H|psi>, a double-MPO
environment or a dense physical state. It can be slower than MPO.variance.
It does not solve, truncate, canonicalize or classify the supplied state.
"""

import math
import time
from dataclasses import dataclass, field

import numpy as np

from autotqft.numerical.precision import double_array, require_double_dtype


@dataclass
class ProductPrefix:
    """A local-product prefix, shared by contraction and its memory estimate."""

    children: dict = field(default_factory=dict)
    ends: list = field(default_factory=list)
    sites: int = 0


def product_prefixes(terms, length):
    """Plan ordered native products without tensor operations or term omission.

    Return roots by first site, scalar terms, shared site count and summed
    term-support size. Endpoints retain original indices and coefficients.
    A missing factor is None. The largest continuation follows other children
    so long identity/JW tails run iteratively instead of retaining every prefix.
    This mathematical plan is also consumed by the operation's memory estimate.
    """
    double_array(terms.strength, 'Native local-product coefficients')
    roots, scalars, support = {}, [], 0
    for index, (term, coefficient) in enumerate(terms):
        indices = [i for _, i in term]
        if indices != sorted(set(indices)) or any(i < 0 or i >= length for i in indices):
            raise ValueError('Native terms need ordered, distinct sites in this finite chain.')
        if not np.isfinite(coefficient):
            raise ValueError('Native term coefficients must be finite.')
        if not indices:
            scalars.append((index, coefficient))
            continue
        operators = {i: name for name, i in term}
        first, last = indices[0], indices[-1]
        node = roots.setdefault(first, ProductPrefix())
        for i in range(first, last+1):
            node = node.children.setdefault(operators.get(i), ProductPrefix())
        node.ends.append((index, coefficient))
        support += last-first+1
    pending = list(roots.values())
    for node in pending:
        pending.extend(node.children.values())
    for node in reversed(pending):
        node.sites = sum(1+child.sites for child in node.children.values())
        if node.children:
            tail = max(node.children, key=lambda name: node.children[name].sites)
            node.children[tail] = node.children.pop(tail)
    return roots, scalars, sum(node.sites for node in roots.values()), support


def _products(environment, roots, scalars, count, observe):
    """Exact local insertions, retaining shared prefixes only while in use."""
    from tenpy.linalg import np_conserved as npc

    bra, ket, mpo = environment.bra, environment.ket, environment.H
    values, completed = [0j]*count, 0

    def record(ends, value):
        nonlocal completed
        for index, coefficient in ends:
            values[index] = coefficient*value
            completed += 1
            observe('term_return', completed=completed, total=count)
            if completed < count:
                observe('term_start', completed=completed, total=count)

    def step(i, left, name):
        prefix = npc.tensordot(left, ket.get_B(i, form='A'), axes=('vR', 'vL'))
        prefix = npc.tensordot(mpo.get_W(i), prefix,
                              axes=(['p*', 'wL'], ['p', 'wR']))
        b = bra.get_B(i, form='A').conj()
        if name is not None:
            b = npc.tensordot(b, mpo.sites[i].get_op(name), axes=('p*', 'p'))
        return npc.tensordot(b, prefix, axes=(['p*', 'vL*'], ['p', 'vR*']))

    # Pass recursion on the stack: capturing walk itself would retain the
    # native environment in a closure cycle after this operation returns.
    def walk(recurse, i, left, node):
        while True:
            if node.ends:
                # Join A-form left and B-form right through native Schmidt data.
                right = left.scale_axis(bra.get_SR(i-1).conj(), 'vR*')
                right = right.scale_axis(ket.get_SR(i-1), 'vR')
                value = npc.inner(right, environment.get_RP(i-1),
                    axes=[['vR*', 'wR', 'vR'], ['vL*', 'wL', 'vL']], do_conj=False)
                del right
                record(node.ends, value)
            if not node.children:
                return
            children = list(node.children.items())
            # Keep the smaller completed prefix across branches, not a tensor
            # with an extra physical leg. Recompute that one site's work.
            for name, child in children[:-1]:
                recurse(recurse, i+1, step(i, left, name), child)
            name, node = children[-1]
            left = step(i, left, name)
            i += 1

    observe('term_start', completed=0, total=count)
    for first, node in roots.items():
        walk(walk, first, environment.get_LP(first), node)
    if scalars:
        record(scalars, environment.full_contraction(0))
    return values


def variance(state, mpo, terms, *, observer=None):
    """Measure <(H - Re<E>)**2> using complete native local products of H.

    Supply a prepared finite native MPS, a complete Hermitian finite MPO and
    its matching native TermList. For the lattice-contract path obtain the
    latter two together from hamiltonian.mpo(..., return_terms=True). Each
    term must use ordered distinct physical sites and already include JW
    strings; this operation neither inserts them nor checks equality by
    constructing a second Hamiltonian. A changed MPO needs matching terms.
    Hermiticity belongs to construction, not a repeated measurement scan.

    As with native MPO.variance, normalize the represented ray independently
    of state.norm. Load/solve prepares the tensor gauge once; independently
    changed tensors require native canonical_form() before measurement.
    No compression, solver, state modification or automatic route choice occurs.

    Center H before contraction to reduce subtraction of extensive energies.
    Return raw complex energy/variance, the sum of absolute contributions and
    actual term/shared-site counts and summed term-support size. Roundoff can
    leave a small signed or imaginary variance; no clipping or physical
    tolerance turns it into acceptance.
    Small variance alone does not identify a ground state or complete manifold.

    observer receives phase, elapsed time and finite-loop counts. Observation
    errors are counted without changing the calculation or its inputs.
    """
    return _measure(state, mpo, state, terms, shift=None, observer=observer)


def second_moment(bra, mpo, ket, terms, *, shift=0., observer=None):
    """Measure the raw physical matrix element <bra|(H-shift)**2|ket>.

    Use matching prepared finite native MPS, a complete Hermitian MPO and its
    matching ordered native TermList, as for :func:`variance`. A common real
    energy shift near the candidate energies reduces extensive cancellation.
    Unlike normalized-ray variance, this bilinear element includes both stored
    MPS norms and tensor phases, consistently with native MPS.overlap. Native
    MPS.norm is real: put complex phases in tensors, as mps_mes.combine does,
    rather than assigning a complex value to norm metadata.
    Distinct Schmidt ranks and nonorthogonal rays are allowed. No coherent MPS
    sum, truncation, H|psi> or H**2 MPO is constructed; inputs are unchanged.

    Together with G[a,b]=<a|b> and A[a,b]=<a|(H-shift)|b>, the returned matrix B
    gives the full-space residual squared of a normalized Ritz combination c:
    c.H @ (B - 2*delta*A + delta**2*G) @ c, delta=E-shift. An internally zero
    Ritz residual alone does not give this quantity. Retain raw complex values
    and cancellation diagnostics; neither residual size nor rank classifies
    ground-space coverage or topology. Near-dependent frames need independent
    accuracy checks before interpreting amplified combinations.

    Measured moment matrices need not be bitwise Hermitian after contraction.
    Keep raw entries and anti-Hermitian defects. Taking a Hermitian part for
    an eigensolve is an explicit numerical choice, not accuracy certification.

    Residual squares and the exterior form B-A @ solve(G, A) are semidefinite:
    zero is valid, unlike the positive-definite Gram needed for independent
    coordinates. Preserve signed roundoff instead of asserting strict positivity
    or clipping negative values. A negative raw square has no real residual
    norm until its numerical uncertainty has been assessed.

    This optional route can be slower than native variance of one combined
    state. It is useful when several combinations share the same original rays
    or forming their larger-bond coherent sum is undesirable. The caller owns
    the selected matrix entries, state coordinates and physical interpretation.
    """
    if np.ndim(shift) != 0 or not np.isrealobj(shift) or not np.isfinite(shift):
        raise ValueError('Use a finite real energy shift.')
    return _measure(bra, mpo, ket, terms, shift=float(shift), observer=observer)


def product_matrix_elements(bra, mpo, ket, insertions, *, shift=0., observer=None):
    """Return each coefficient * <bra|O_j (H-shift)|ket>.

    Supply prepared finite native MPS, the complete Hermitian physical MPO H,
    and a native TermList of selected local products O_j. Unlike variance and
    second_moment, these insertions need not sum to H. Their ordered distinct
    sites and any JW strings are caller inputs; no adjoint is silently applied.
    Results include both stored MPS norms and tensor phases, in the original
    TermList order. An empty product is identity.

    One native H environment and identical local-product prefixes are shared.
    No transformed MPS, canonicalization, truncation, solve or H|ket> is formed.
    A real shift can reduce cancellation when testing residual components.
    These are selected matrix elements, not the full variance, a residual norm
    or an accuracy certificate. Small components can miss a large residual.
    The caller owns test directions, their Gram matrix and interpretation.
    """
    if np.ndim(shift) != 0 or not np.isrealobj(shift) or not np.isfinite(shift):
        raise ValueError('Use a finite real energy shift.')
    return _measure(bra, mpo, ket, insertions, shift=float(shift),
                    observer=observer, elementwise=True)


def _measure(bra, mpo, ket, terms, *, shift, observer, elementwise=False):
    from tenpy.networks.mpo import MPOEnvironment, MPOGraph
    from tenpy.networks.terms import TermList

    for state in (bra, ket):
        if state.bc != 'finite' or mpo.bc != 'finite' or state.L != mpo.L:
            raise ValueError('Match finite native MPS and MPO lengths.')
        if not np.isfinite(state.norm) or state.norm == 0:
            raise ValueError('The represented ray must have a finite nonzero norm.')
        require_double_dtype(state.dtype, 'Native MPS')
    if mpo.explicit_plus_hc:
        raise ValueError('Supply the complete physical MPO, without explicit_plus_hc.')
    require_double_dtype(mpo.dtype, 'Hamiltonian MPO')
    roots, scalars, sites, support = product_prefixes(terms, ket.L)
    for name, i in {(name, i) for term in terms.terms for name, i in term}:
        require_double_dtype(mpo.sites[i].get_op(name).dtype, 'Native Hamiltonian local operator')

    started, failures = time.monotonic(), 0
    normalized = shift is None
    label = 'product_matrix_elements' if elementwise else ('variance' if normalized else 'second_moment')

    def observe(phase, **values):
        nonlocal failures
        if observer is not None:
            try:
                observer({'phase': label+'_'+phase, 'elapsed_seconds': time.monotonic()-started, **values})
            except Exception:
                failures += 1

    if normalized:
        observe('energy_start')
        energy = complex(mpo.expectation_value(ket))
        shift = energy.real
        observe('energy_return', energy_real=energy.real, energy_imag=energy.imag)
    scale = 1. if normalized else np.conj(bra.norm)*ket.norm
    observe('center_start')
    scalar = MPOGraph.from_term_list(TermList([[('Id', 0)]], [-shift]),
        mpo.sites, 'finite', unit_cell_width=mpo.unit_cell_width).build_MPO()
    centered = mpo + scalar
    del scalar
    if not elementwise:
        scalars.append((len(terms.terms), -shift))
    environment = MPOEnvironment(bra, centered, ket)
    observe('center_return', mpo_bond=max(centered.chi))
    count = len(terms.terms)+(not elementwise)
    values = _products(environment, roots, scalars, count, observe)
    if elementwise:
        observe('return', completed=count, total=count)
        return {'matrix_elements': [complex(scale*value) for value in values],
                'shift': shift, 'term_count': count,
                'contracted_sites': sites, 'term_support_sites': support,
                'method': 'native_environment_local_products',
                'observer_failures': failures}
    real = [float(np.real(value)) for value in values]
    imag = [float(np.imag(value)) for value in values]
    absolute = [float(abs(value)) for value in values]
    value = complex(scale*complex(math.fsum(real), math.fsum(imag)))
    measured = {'energy': energy, 'variance': value} if normalized else {
        'second_moment': value, 'shift': shift}
    observe('return', **{label+'_real': value.real, label+'_imag': value.imag})
    return {**measured, 'sum_abs_terms': float(abs(scale))*math.fsum(absolute),
            'term_count': len(values), 'contracted_sites': sites, 'term_support_sites': support,
            'method': 'native_environment_local_products',
            'observer_failures': failures}
