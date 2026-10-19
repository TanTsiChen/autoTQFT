"""Optional lower-workspace energy variance of a prepared finite native MPS.

TeNPy owns the MPO, its local operators, charge-block contractions and cached
environments. This operation inserts each complete local Hamiltonian product
into one Hamiltonian environment; it does not form H|psi>, a double-MPO
environment or a dense physical state. It can be slower than MPO.variance.
It does not solve, truncate, canonicalize or classify the supplied state.
"""

import math
import time

import numpy as np

from autotqft.numerical.precision import double_array, require_double_dtype


def _insert(environment, factors):
    """Normalized-tensor <psi|product(factors) H|psi>, without MPS.norm."""
    from tenpy.linalg import np_conserved as npc

    state, mpo = environment.ket, environment.H
    if not factors:
        return environment.full_contraction(0)
    operators = dict(factors)
    first, last = min(operators), max(operators)
    left = environment.get_LP(first)
    for i in range(first, last + 1):
        left = npc.tensordot(left, state.get_B(i, form='A'), axes=('vR', 'vL'))
        left = npc.tensordot(mpo.get_W(i), left,
                            axes=(['p*', 'wL'], ['p', 'wR']))
        if i in operators:
            left = npc.tensordot(operators[i], left, axes=('p*', 'p'))
        left = npc.tensordot(state.get_B(i, form='A').conj(), left,
                            axes=(['p*', 'vL*'], ['p', 'vR*']))
    # A-form left contraction joins the cached B-form right contraction
    # through the actual native Schmidt data, not an assumed unit metric.
    left = left.scale_axis(state.get_SR(last).conj(), 'vR*')
    left = left.scale_axis(state.get_SR(last), 'vR')
    return npc.inner(left, environment.get_RP(last),
        axes=[['vR*', 'wR', 'vR'], ['vL*', 'wL', 'vL']], do_conj=False)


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
    actual term/support counts. Roundoff can leave a small signed or imaginary
    variance; no clipping or physical tolerance turns it into acceptance.
    Small variance alone does not identify a ground state or complete manifold.

    observer receives phase, elapsed time and finite-loop counts. Observation
    errors are counted without changing the calculation or its inputs.
    """
    from tenpy.networks.mpo import MPOEnvironment, MPOGraph
    from tenpy.networks.terms import TermList

    if state.bc != 'finite' or mpo.bc != 'finite' or state.L != mpo.L:
        raise ValueError('Match finite native MPS and MPO lengths.')
    if mpo.explicit_plus_hc:
        raise ValueError('Supply the complete physical MPO, without explicit_plus_hc.')
    if not np.isfinite(state.norm) or state.norm == 0:
        raise ValueError('The represented ray must have a finite nonzero norm.')
    require_double_dtype(state.dtype, 'Native MPS')
    require_double_dtype(mpo.dtype, 'Hamiltonian MPO')
    double_array(terms.strength, 'Native Hamiltonian term coefficients')
    products = []
    for term, coefficient in terms:
        indices = [i for _, i in term]
        if indices != sorted(set(indices)) or any(i < 0 or i >= state.L for i in indices):
            raise ValueError('Native terms need ordered, distinct sites in this finite chain.')
        if not np.isfinite(coefficient):
            raise ValueError('Native term coefficients must be finite.')
        factors = [(i, mpo.sites[i].get_op(name)) for name, i in term]
        for _, operator in factors:
            require_double_dtype(operator.dtype, 'Native Hamiltonian local operator')
        products.append((coefficient, factors))

    started, failures = time.monotonic(), 0

    def observe(phase, **values):
        nonlocal failures
        if observer is not None:
            try:
                observer({'phase': phase, 'elapsed_seconds': time.monotonic()-started, **values})
            except Exception:
                failures += 1

    observe('variance_energy_start')
    energy = complex(mpo.expectation_value(state))
    observe('variance_energy_return', energy_real=energy.real, energy_imag=energy.imag)
    observe('variance_center_start')
    scalar = MPOGraph.from_term_list(TermList([[('Id', 0)]], [-energy.real]),
        mpo.sites, 'finite', unit_cell_width=mpo.unit_cell_width).build_MPO()
    centered = mpo + scalar
    del scalar
    products.append((-energy.real, []))
    environment = MPOEnvironment(state, centered, state)
    observe('variance_center_return', mpo_bond=max(centered.chi))
    real, imag, absolute, support = [], [], [], 0
    for index, (coefficient, factors) in enumerate(products):
        observe('variance_term_start', completed=index, total=len(products))
        value = coefficient*_insert(environment, factors)
        real.append(float(np.real(value)))
        imag.append(float(np.imag(value)))
        absolute.append(float(abs(value)))
        if factors:
            support += factors[-1][0]-factors[0][0]+1
        observe('variance_term_return', completed=index+1, total=len(products))
    value = complex(math.fsum(real), math.fsum(imag))
    observe('variance_return', variance_real=value.real, variance_imag=value.imag)
    return {'energy': energy, 'variance': value, 'sum_abs_terms': math.fsum(absolute),
            'term_count': len(products), 'contracted_sites': support,
            'method': 'native_environment_local_products',
            'observer_failures': failures}
