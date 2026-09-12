"""Matched finite-size physical controls, with complete independent oracles.

Couplings depend on the seed and family, never on the number of sites. All
particle numbers and fermion parities are included. These small chains qualify
numerical methods; they do not replace a two-dimensional physical study.
"""

from fractions import Fraction
import hashlib
import math

import numpy as np

from autotqft.realization.ed_local_controls import occupation_matrix


FAMILIES = ('fermion_critical', 'fermion_massive', 'fermion_edge',
            'ising_ferromagnet', 'ising_antiferromagnet', 'ising_tunneling')
OPEN_CHAIN_FAMILIES = ('fermion_critical', 'fermion_massive',
                       'ising_open_ordered', 'ising_open_critical')

RECTANGULAR_FAMILIES = ('square_fermion_critical', 'square_fermion_massive', 'square_fermion_flux',
    'square_ising_ordered', 'square_ising_paramagnet', 'square_ising_frustrated',
    'square_plaquette', 'square_plaquette_field', 'square_qutrit_ordered', 'square_qutrit_chiral')


def rectangular_parameters(family, seed=0):
    """Fixed couplings across every geometry; seed changes the model, not its size."""
    if family not in RECTANGULAR_FAMILIES or type(seed) is not int or seed < 0:
        raise ValueError('Declare a rectangular control family and nonnegative seed.')
    shift = Fraction(seed % 13, 100)
    field = (Fraction(1, 2)+shift if family == 'square_ising_ordered' else
             5+shift if family == 'square_ising_paramagnet' else
             Fraction(1, 10)+shift if family == 'square_plaquette_field' else
             Fraction(1, 5)+shift if family == 'square_qutrit_chiral' else Fraction())
    return {'field': field, 'mass': 0 if family in ('square_fermion_critical', 'square_fermion_flux') else 1,
            'exchange': 1 if family == 'square_ising_frustrated' else -1,
            'phase': (Fraction(3, 5), Fraction(4 if seed % 2 == 0 else -4, 5))}


def rectangular_model(family, shape, periodic=(True, True), *, seed=0):
    """Translation-local two-dimensional controls in complete physical spaces.

    The XZXZ plaquette has X on opposite corners and Z on the other two.
    Open axes omit crossing bonds/plaquettes without adding boundary terms.
    Length-two periodic axes retain both translated directed bonds, as does
    the independently assembled reference. No target/reference enters export.
    """
    p = rectangular_parameters(family, seed)
    if (len(shape) != 2 or any(type(n) is not int or n < 2 for n in shape) or
            len(periodic) != 2 or any(type(b) is not bool for b in periodic)):
        raise ValueError('Declare two lengths >=2 and two Boolean boundaries.')
    fermion, qutrit = 'fermion' in family, 'qutrit' in family
    kind = 'F' if fermion else 'T' if qutrit else 'Q'
    dimension = 3 if qutrit else 2
    matrices = ({'c': [[0, 1], [0, 0]], 'cd': [[0, 0], [1, 0]], 'n': [[0, 0], [0, 1]]} if fermion else
                {'X': [[0, 0, 1], [1, 0, 0], [0, 1, 0]],
                 **{f'P{j}': [[int(a == b == j) for b in range(3)] for a in range(3)] for j in range(3)}} if qutrit else
                {'X': [[0, 1], [1, 0]], 'Z': [[1, 0], [0, -1]]})
    supports = {'on': {'a': [0, 0]}, 'bx': {'a': [0, 0], 'b': [1, 0]},
                'by': {'a': [0, 0], 'b': [0, 1]},
                'pl': {'a': [0, 0], 'b': [1, 0], 'c': [1, 1], 'd': [0, 1]}}
    terms = []
    def add(domain, coefficient, operators, hc=False):
        terms.append({'id': f't{len(terms)}', 'domain': domain, 'coefficient': coefficient,
                      'operators': [[kind, op, member] for op, member in operators], **({'hc': True} if hc else {})})
    if fermion:
        add('on', 4+p['mass'], [('n', 'a')])
        phase = {'complex': [_number(-p['phase'][0]), _number(-p['phase'][1])]} if family.endswith('flux') else -1
        for domain in ('bx', 'by'):
            add(domain, phase, [('cd', 'a'), ('c', 'b')], True)
    elif qutrit:
        for domain in ('bx', 'by'):
            for j in range(3):
                add(domain, -1, [(f'P{j}', 'a'), (f'P{j}', 'b')])
        if p['field']:
            add('on', {'complex': [_number(-p['field']*p['phase'][0]), _number(-p['field']*p['phase'][1])]}, [('X', 'a')], True)
    else:
        if 'plaquette' in family:
            add('pl', -1, [('X', 'a'), ('Z', 'b'), ('X', 'c'), ('Z', 'd')])
        else:
            for domain in ('bx', 'by'):
                add(domain, p['exchange'], [('Z', 'a'), ('Z', 'b')])
        if p['field']:
            add('on', _number(-p['field']), [('X', 'a')])
    domains = {term['domain'] for term in terms}
    return {'format': 'lattice-model@v2', 'id': 'rectangular_local_control',
        'reference_order': {'axes': [0, 1], 'basis': ['s']},
        'units': {'energy': 'E0', 'length': 'a'},
        'lattice': {'vectors': [[1, 0], [0, 1]], 'basis': [{'id': 's', 'position': [0, 0]}]},
        'local_spaces': {kind: {'basis': {'states': list(range(dimension))},
            **({'parity': [1, -1]} if fermion else {}),
            'operators': {name: {'matrix': value} for name, value in matrices.items()}}},
        'assignment': {'s': kind}, 'domains': {name: {'members': list(members), 'outside': 'omit',
            'patterns': [{'id': 'r', 'members': {k: {'basis': 's', 'offset': v} for k, v in members.items()}}]}
            for name, members in supports.items() if name in domains},
        'terms': terms, 'instance': {'shape': list(shape), 'periodic': list(periodic), 'parameters': {}}}


def rectangular_action(family, shape, periodic, vectors, *, seed=0):
    """Independent bit/occupation action, without the lattice interpreter.

    Inputs use lexicographic cells and last-factor-fast product coordinates.
    The reference enumerates real-space neighbors directly. Fermion hopping
    counts occupied factors strictly between its endpoints, including wraps.
    """
    p = rectangular_parameters(family, seed)
    lx, ly = shape
    sites = lx*ly
    local = 3 if 'qutrit' in family else 2
    size = local**sites
    vectors = np.asarray(vectors)
    if vectors.dtype not in (np.dtype('float64'), np.dtype('complex128')) or vectors.shape[0] != size:
        raise ValueError('Reference action requires a double complete product-space frame.')
    complex_action = family in ('square_fermion_flux', 'square_qutrit_chiral')
    dtype = np.result_type(vectors.dtype, np.complex128 if complex_action else np.float64)
    result = np.zeros_like(vectors, dtype=dtype)
    labels = np.arange(size, dtype=np.int64)
    powers = [local**(sites-1-j) for j in range(sites)]
    states = [(labels//power) % local for power in powers]
    phase = complex(*map(float, p['phase'])) if complex_action else 1.
    def scatter(destination, source, coefficient):
        factor = np.asarray(coefficient)
        if factor.ndim and vectors.ndim == 2:
            factor = factor[:, None]
        result[destination] += factor*vectors[source]
    def neighbor(x, y):
        if (x >= lx and not periodic[0]) or (y >= ly and not periodic[1]):
            return None
        return (x % lx)*ly+y % ly
    for x in range(lx):
        for y in range(ly):
            a = x*ly+y
            if 'fermion' in family:
                scatter(labels, labels, (4+p['mass'])*states[a])
            elif p['field']:
                if local == 3:
                    for direction, z in ((1, phase), (-1, phase.conjugate())):
                        destination = labels+powers[a]*((states[a]+direction) % 3-states[a])
                        scatter(destination, labels, -float(p['field'])*z)
                else:
                    scatter(labels ^ powers[a], labels, -float(p['field']))
            if 'plaquette' in family:
                b, c, d = neighbor(x+1, y), neighbor(x+1, y+1), neighbor(x, y+1)
                if None not in (b, c, d):
                    scatter(labels ^ powers[a] ^ powers[c], labels, -(1-2*states[b])*(1-2*states[d]))
                continue
            for b in (neighbor(x+1, y), neighbor(x, y+1)):
                if b is None:
                    continue
                if 'fermion' in family:
                    for target, source, z in ((a, b, phase), (b, a, phase.conjugate())):
                        cols = labels[(states[target] == 0) & (states[source] == 1)]
                        parity = sum((states[j][cols] for j in range(min(a, b)+1, max(a, b))), np.zeros(len(cols), dtype=np.int64)) % 2
                        scatter(cols+powers[target]-powers[source], cols, -z*(1-2*parity))
                else:
                    diagonal = -(states[a] == states[b]).astype(np.float64) if local == 3 else p['exchange']*(1-2*states[a])*(1-2*states[b])
                    scatter(labels, labels, diagonal)
    # Oppositely oriented links can cancel imaginary coefficients exactly on
    # short periodic lattices. A real represented action stays real.
    if vectors.dtype == np.dtype('float64') and np.iscomplexobj(result) and not np.any(result.imag):
        return result.real.copy()
    return result


def rectangular_spectrum(family, shape, periodic, *, seed=0):
    """Complete independent spectra for free particles, diagonal and stabilizer controls.

    Noncommuting controls require an explicit small dense reference instead.
    Stabilizer relations include their Pauli product signs and the complete
    multiplicity; neither the production count nor a selected sector is used.
    """
    p = rectangular_parameters(family, seed)
    lx, ly = shape
    sites = lx*ly
    if 'fermion' in family:
        phase = math.atan2(float(p['phase'][1]), float(p['phase'][0])) if family.endswith('flux') else 0.
        axis = [(-2*np.cos(2*np.pi*np.arange(n, dtype=np.float64)/n+phase) if closed else
                 -2*np.cos(np.pi*np.arange(1, n+1, dtype=np.float64)/(n+1))) for n, closed in zip(shape, periodic)]
        modes = (4+p['mass']+axis[0][:, None]+axis[1][None, :]).ravel()
        values = np.array([0.], dtype=np.float64)
        for mode in modes:
            values = np.concatenate((values, values+mode))
        return np.sort(values)
    if family in ('square_ising_frustrated', 'square_qutrit_ordered'):
        local = 3 if 'qutrit' in family else 2
        return np.sort(rectangular_action(family, shape, periodic, np.ones(local**sites, dtype=np.float64), seed=seed))
    if family != 'square_plaquette':
        raise ValueError('This interacting reference requires a complete small Hermitian diagonalization.')
    originals, basis, expressions = [], {}, []
    for x in range(lx if periodic[0] else lx-1):
        for y in range(ly if periodic[1] else ly-1):
            a, b = x*ly+y, ((x+1) % lx)*ly+y
            c, d = ((x+1) % lx)*ly+(y+1) % ly, x*ly+(y+1) % ly
            xm, zm = (1 << a) | (1 << c), (1 << b) | (1 << d)
            remaining, expression = xm | (zm << sites), 0
            for pivot in sorted(basis, reverse=True):
                if remaining & (1 << pivot):
                    value, tag = basis[pivot]
                    remaining ^= value
                    expression ^= tag
            if remaining:
                tag = 1 << len(originals)
                originals.append((xm, zm))
                basis[remaining.bit_length()-1] = (remaining, expression ^ tag)
                expression = tag
            px = pz = sign = 0
            for i, (u, v) in enumerate(originals):
                if expression & (1 << i):
                    sign ^= (pz & u).bit_count() % 2
                    px ^= u
                    pz ^= v
            if (px, pz) != (xm, zm):
                raise ArithmeticError('Incomplete stabilizer relation reconstruction.')
            expressions.append((expression, sign))
    rank = len(originals)
    characters = np.arange(2**rank, dtype=np.uint64)
    energies = np.zeros(len(characters), dtype=np.float64)
    for expression, sign in expressions:
        parity = np.bitwise_count(characters & expression).astype(np.int64) % 2
        energies -= 1-2*((parity+sign) % 2)
    return np.sort(np.repeat(energies, 2**(sites-rank)))


def rectangular_case(family, shape, periodic, *, seed=0, fault='none', max_dimension=2048):
    """A complete-oracle adaptive control; reference limits are test allocations."""
    document = rectangular_model(family, shape, periodic, seed=seed)
    n = (3 if 'qutrit' in family else 2)**math.prod(shape)
    if n > max_dimension:
        raise ValueError('The declared complete reference matrix allocation is insufficient.')
    if fault not in ('none', 'omit_lowest', 'biased_boundary'):
        raise ValueError('Unknown injected native-solver fault.')
    matrix = rectangular_action(family, shape, periodic, np.eye(n, dtype=np.float64), seed=seed)
    values, basis = np.linalg.eigh(matrix)
    residuals = np.linalg.norm(matrix @ basis-basis*values, axis=0)
    norm = float(np.max(np.sum(np.abs(matrix), axis=1)))
    resolution = max(float(np.max(residuals)), 32*np.finfo(np.float64).eps*max(1., norm))
    analytic = None
    if family not in ('square_ising_ordered', 'square_ising_paramagnet',
                      'square_plaquette_field', 'square_qutrit_chiral'):
        analytic = rectangular_spectrum(family, shape, periodic, seed=seed)
        if not np.allclose(values, analytic, atol=4*resolution, rtol=0):
            raise ArithmeticError('Independent complete spectra disagree.')
    # These controls exercise the partial LOBPCG route directly. Its qualified
    # padded block must fit SciPy's 5*block <= dimension requirement. Ordinary
    # shared studies use the public auto/dense route on these tiny spaces.
    maximum = min(32, n//10)
    separated = [q for q in range(1, maximum-1) if values[q]-values[q-1] > 1e-3*max(1., norm)]
    required = ([q for q in separated if q <= 8] or separated[:1]) if fault == 'none' else []
    ground_count = int(np.sum(values-values[0] <= 4*resolution))
    return {'id': f'{family}-{shape[0]}x{shape[1]}-{int(periodic[0])}{int(periodic[1])}-s{seed}-{fault}',
        'family': family, 'seed': seed, 'shape': list(shape), 'periodic': list(periodic),
        'dimension': n, 'document': document, 'physical_document': True, 'matrix': matrix,
        'matrix_sha256': hashlib.sha256(matrix.tobytes()).hexdigest(), 'fault': fault,
        'parameters': {k: str(v) for k, v in rectangular_parameters(family, seed).items()},
        'oracle_values': values, 'oracle_states': basis, 'oracle_residuals': residuals,
        'oracle_resolution': resolution, 'analytic_spectrum': analytic, 'required_counts': required,
        'reference_ground_count': ground_count,
        'recovery_expectation': {'candidate_counts': required, 'status': 'required' if required else
                                'faulted_or_no_separated_prefix_within_allocation'},
        'count_physical': True, 'precision_policy': 'fixed_double',
        'options': {'initial_count': min(4, maximum), 'minimum_count': min(8, maximum), 'max_count': maximum,
                    'memory_bytes': 2**30, 'max_iterations': 160, 'subspace_max_basis': min(128, n-1),
                    'independent_starts': 2, 'seed': 300000+seed, 'solver': 'adaptive',
                    'count_max_sectors': 65536, 'subspace_tolerance': 1e-5, 'tolerance': 1e-8}}


def translated_chain(family, sites):
    """A fixed-coupling open chain for the public multi-size study consumer.

    Unlike the small full-matrix controls below, sites are translation cells.
    No reference spectrum, target band dimension or phase label enters the
    physical export consumed by the solver.
    """
    if family not in OPEN_CHAIN_FAMILIES or type(sites) is not int or not 2 <= sites <= 20:
        raise ValueError('Declare a named open chain with 2..20 sites.')
    fermionic = family.startswith('fermion_')
    kind = 'F' if fermionic else 'Q'
    if fermionic:
        operators = {'c': [[0, 1], [0, 0]], 'cd': [[0, 0], [1, 0]], 'n': [[0, 0], [0, 1]]}
        terms = [('on', 3 if family == 'fermion_massive' else 2, [('n', 'a')], False),
                 ('bond', -1, [('cd', 'a'), ('c', 'b')], True)]
    else:
        operators = {'X': [[0, 1], [1, 0]], 'Z': [[1, 0], [0, -1]]}
        field = Fraction(1, 2) if family == 'ising_open_ordered' else Fraction(1)
        terms = [('on', -field, [('X', 'a')], False),
                 ('bond', -1, [('Z', 'a'), ('Z', 'b')], False)]
    return {'format': 'lattice-model@v2', 'id': 'translated_open_chain_control',
        'units': {'energy': 'E0', 'length': 'a'},
        'lattice': {'vectors': [[1]], 'basis': [{'id': 's', 'position': [0]}]},
        'local_spaces': {kind: {'basis': {'states': [0, 1]},
            **({'parity': [1, -1]} if fermionic else {}),
            'operators': {name: {'matrix': value} for name, value in operators.items()}}},
        'assignment': {'s': kind},
        'domains': {name: {'members': list(members), 'outside': 'omit',
            'patterns': [{'id': 'r', 'members': {member: {'basis': 's', 'offset': [offset]}
                for member, offset in members.items()}}]}
            for name, members in [('on', {'a': 0}), ('bond', {'a': 0, 'b': 1})]},
        'terms': [{'id': f't{i}', 'domain': domain, 'coefficient': _number(coefficient),
            'operators': [[kind, op, member] for op, member in support],
            **({'hc': True} if hc else {})}
            for i, (domain, coefficient, support, hc) in enumerate(terms)],
        'instance': {'shape': [sites], 'periodic': [False], 'parameters': {}}}


def open_chain_spectrum(family, sites):
    """Complete independent free-mode spectrum; no product-space eigensolve.

    Hopping modes have epsilon_j=mu-2 cos(j pi/(L+1)). For the open Ising
    chain, Jordan-Wigner Majoranas along X give H=i A^T T B, with diagonal
    -h and lower subdiagonal 1. The singular values s of this real auxiliary
    matrix give energies -sum(s)+2 sum(occupied s). Both Majorana parity
    sectors, all particle numbers and every one of 2**L energies are retained.
    SVD acts only on the auxiliary coupling matrix, never on the Hermitian H.
    """
    translated_chain(family, sites)  # Same explicit complete-denominator domain.
    if family.startswith('fermion_'):
        chemical = 3. if family == 'fermion_massive' else 2.
        modes = chemical-2.*np.cos(np.arange(1, sites+1, dtype=np.float64)*np.pi/(sites+1))
        offset = 0.
    else:
        field = .5 if family == 'ising_open_ordered' else 1.
        coupling = -field*np.eye(sites, dtype=np.float64)+np.eye(sites, k=-1, dtype=np.float64)
        singular = np.linalg.svd(coupling, compute_uv=False)
        modes, offset = 2.*singular, -float(np.sum(singular))
    energies = np.array([offset], dtype=np.float64)
    for energy in modes:
        energies = np.concatenate((energies, energies+energy))
    energies.sort()
    return energies


def open_chain_scaling(family, lengths):
    """Declared q=1 asymptotic checks with analytic Taylor remainder bounds.

    The assessment still retains every q; this derivation justifies only q=1.
    The ordered Ising doublet has exponential splitting, so no inverse-power
    ansatz is supplied for it. Finite spectra do not establish these models.
    """
    lengths = tuple(lengths)
    if not lengths:
        raise ValueError('Declare a nonempty size series.')
    for sites in lengths:
        translated_chain(family, sites)
    if family == 'ising_open_ordered':
        return None
    if family.startswith('fermion_'):
        # Gap = mu-2+2(1-cos(pi/ell)); |remainder| <= pi**6/(360 ell**6) < 3/ell**6.
        powers, amplitude, remainder = [2, 4], 3, 6
        coordinates = [{'shape': [l], 'length': l+1} for l in lengths]
    elif family == 'ising_open_critical':
        # Gap = 4 sin(pi/(2 ell)); |remainder| <= pi**5/(960 ell**5) < 1/ell**5.
        powers, amplitude, remainder = [1, 3], 1, 5
        coordinates = [{'shape': [l], 'length': 2*l+1} for l in lengths]
    else:
        raise ValueError('Unknown open-chain scaling control.')
    return {'coordinates': coordinates, 'models': [{'id': 'q1_analytic_remainder',
        'powers': powers, 'remainder_amplitude': amplitude, 'remainder_power': remainder}],
        'drop_smallest': [0, 1], 'minimum_points': 4}


def _number(value):
    value = Fraction(value)
    return {'rational': [value.numerator, value.denominator]}


def _conjugate_basis(matrix, unitary, sites):
    n = len(matrix)
    result = matrix.reshape(*([2]*sites), n)
    for axis in range(sites):
        result = np.moveaxis(np.tensordot(unitary, result, axes=(1, axis)), 0, axis)
    result = result.reshape(n, *([2]*sites))
    for axis in range(1, sites+1):
        result = np.moveaxis(np.tensordot(unitary.conj(), result, axes=(1, axis)), 0, axis)
    return result.reshape(n, n)


def make_case(family, seed, sites, *, fault='none'):
    if (family not in FAMILIES or type(seed) is not int or seed < 0 or
            type(sites) is not int or not 6 <= sites <= 10):
        raise ValueError('Declare a matched family, nonnegative seed and 6..10 sites.')
    if fault not in {'none', 'omit_lowest', 'biased_boundary'}:
        raise ValueError('Unknown explicitly faulted native control.')
    rng = np.random.default_rng(np.random.SeedSequence([0x53495A45, FAMILIES.index(family), seed]))
    fermionic = family.startswith('fermion_')
    kind = 'F' if fermionic else 'Q'
    names = [f's{i:02d}' for i in range(sites)]
    order = list(range(sites)) if seed % 2 == 0 else list(reversed(range(sites)))
    terms = []
    def add(real, imag, support, hc=False):
        real, imag = Fraction(real), Fraction(imag)
        denominator = math.lcm(real.denominator, imag.denominator)
        terms.append((complex(int(real*denominator), int(imag*denominator)), denominator, support, hc))
    parameters = {'boundary': 'open' if fermionic else 'periodic', 'seed': seed,
                  'reference_order_reversed': bool(seed % 2), 'couplings_depend_on_size': False}
    if fermionic:
        space = {'basis': {'states': [0, 1]}, 'parity': [1, -1], 'operators': {
            'c': {'matrix': [[0, 1], [0, 0]]}, 'cd': {'matrix': [[0, 0], [1, 0]]},
            'n': {'matrix': [[0, 0], [0, 1]]}}}
        strength = Fraction(int(rng.integers(2**15, 2**16)), 2**16)
        mass = Fraction(int(rng.integers(2**14, 2**16)), 2**16) if family == 'fermion_massive' else Fraction()
        chemical = Fraction() if family == 'fermion_edge' else 2*strength+mass
        weak = strength*Fraction(int(rng.integers(2**13, 2**15)), 2**16)
        a, b = int(rng.integers(3, 16)), 1
        phase = (Fraction(a*a-b*b, a*a+b*b), Fraction(2*a*b, a*a+b*b)) if seed % 2 else (Fraction(1), Fraction())
        single = np.diag(np.full(sites, float(chemical), dtype=complex))
        for site in range(sites):
            if chemical:
                add(chemical, 0, [(site, 'n')])
            if site+1 < sites:
                hopping = weak if family == 'fermion_edge' and site % 2 == 0 else strength
                add(-hopping*phase[0], -hopping*phase[1], [(site, 'cd'), (site+1, 'c')], True)
                single[site, site+1] = -float(hopping)*complex(*map(float, phase))
                single[site+1, site] = single[site, site+1].conjugate()
        one_body = np.linalg.eigvalsh(single)
        analytic = np.array([0.])
        for value in one_body:
            analytic = np.r_[analytic, analytic+value]
        analytic.sort()
        band = (4 if sites % 2 == 0 else 2) if family == 'fermion_edge' else 1
        parameters.update(chemical_potential=str(chemical), mass=str(mass), strong_hopping=str(strength), weak_hopping=str(weak),
                          hopping_phase=[str(x) for x in phase], all_particle_numbers=True,
                          known_bulk_gap=float(mass) if family != 'fermion_edge' else None,
                          length_coordinate=sites+1)
    else:
        strength = Fraction(int(rng.integers(2**14, 2**16)), 2**16)
        transverse = strength*Fraction(int(rng.integers(2**12, 2**13)), 2**16) if family == 'ising_tunneling' else Fraction()
        sign = 1 if family == 'ising_antiferromagnet' else -1
        for site in range(sites):
            add(sign*strength, 0, [(site, 'Z'), ((site+1) % sites, 'Z')])
            if transverse:
                add(-transverse, 0, [(site, 'X')])
        space = {'basis': {'states': [0, 1]}, 'operators': {
            'X': {'matrix': [[0, 1], [1, 0]]}, 'Z': {'matrix': [[1, 0], [0, -1]]}}}
        band = 2*sites if family == 'ising_antiferromagnet' and sites % 2 else 2
        analytic = None
        parameters.update(exchange=str(sign*strength), transverse_field=str(transverse),
                          local_basis=seed % 3, length_coordinate=sites)
    matrix = occupation_matrix([kind]*sites, terms, order)
    if not fermionic and family != 'ising_tunneling':
        analytic = np.sort(np.diag(matrix).real)
    if not fermionic and seed % 3:
        if seed % 3 == 1:
            u = np.array([[3, 4], [-4, 3]])/5
            x = [[24, -7], [-7, -24]]
            z = [[-7, -24], [-24, 7]]
            space['operators']['X']['matrix'] = [[_number(Fraction(v, 25)) for v in row] for row in x]
            space['operators']['Z']['matrix'] = [[_number(Fraction(v, 25)) for v in row] for row in z]
        else:
            u = np.array([[3, 4j], [4j, 3]])/5
            space['operators']['Z']['matrix'] = [[_number(Fraction(-7, 25)), {'complex': [0, _number(Fraction(-24, 25))]}],
                [{'complex': [0, _number(Fraction(24, 25))]}, _number(Fraction(7, 25))]]
        matrix = _conjugate_basis(matrix, u, sites)
    matrix = (matrix+matrix.conj().T)/2
    if not np.any(matrix.imag):
        matrix = matrix.real.copy()
    document = {'format': 'lattice-model@v2', 'id': 'matched_size_ed_control',
        'units': {'energy': 'E0', 'length': 'a'},
        'lattice': {'vectors': [[1]], 'basis': [{'id': name, 'position': [i]} for i, name in enumerate(names)]},
        'local_spaces': {kind: space}, 'assignment': {name: kind for name in names},
        'reference_order': {'axes': [0], 'basis': [names[i] for i in order]},
        'domains': {'cell': {'members': names, 'patterns': [{'id': 'r', 'members': {
            name: {'basis': name, 'offset': [0]} for name in names}}]}},
        'terms': [{'id': f't{i}', 'domain': 'cell', 'coefficient': {'complex': [
            _number(Fraction(int(a.real), b)), _number(Fraction(int(a.imag), b))]},
            'operators': [[kind, op, names[site]] for site, op in support], **({'hc': True} if hc else {})}
            for i, (a, b, support, hc) in enumerate(terms)],
        'instance': {'shape': [1], 'periodic': [False], 'parameters': {}}}
    values, states = np.linalg.eigh(matrix)
    residuals = np.linalg.norm(matrix @ states-states*values, axis=0)
    norm = float(np.max(np.abs(values)))
    resolution = float(max(np.max(residuals), 16*np.finfo(float).eps*max(1., norm)))
    if analytic is not None and np.max(np.abs(analytic-values)) > 4*resolution:
        raise ValueError('The independent analytic and complete matrix spectra disagree.')
    maximum = min(32, len(matrix)//10)
    required = [band] if band+2 <= maximum and fault == 'none' else []
    parameters['oracle_band_for_recovery_test_only'] = band
    return {'id': f'{family}-l{sites}-s{seed}', 'family': family, 'seed': seed, 'sites': sites,
        'dimension': len(matrix), 'parameters': parameters, 'document': document, 'matrix': matrix,
        'physical_document': True, 'fault': fault, 'count_physical': False, 'precision_policy': 'fixed',
        'oracle_values': values, 'oracle_states': states, 'oracle_residuals': residuals,
        'oracle_resolution': resolution, 'analytic_spectrum': analytic, 'required_counts': required,
        'matrix_sha256': hashlib.sha256(matrix.tobytes()).hexdigest(),
        'recovery_expectation': {'candidate_counts': required, 'status': 'required' if required else
            'explicit_fault_or_band_exceeds_declared_window', 'tolerance': 1e-8},
        'options': {'initial_count': 2, 'minimum_count': min(8, maximum), 'max_count': maximum,
            'memory_bytes': 2**30, 'max_iterations': 160, 'subspace_max_basis': min(128, len(matrix)-1),
            'seed': 100000+seed, 'solver': 'adaptive', 'count_max_sectors': 0,
            'subspace_tolerance': 1e-5, 'tolerance': 1e-8}}
