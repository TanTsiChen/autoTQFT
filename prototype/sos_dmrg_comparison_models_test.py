#!/usr/bin/env python3
"""Independent reconstruction of the lattice_numerics example operators used by the SOS/DMRG comparison.

The comparison feeds ONE constructed operator to SOS, ED, and DMRG, so their agreement cannot
detect a wrong bond, phase, multiplicity, filling, or fermion sign.  This suite rebuilds every
hu-branch model a second way, directly from the literal ``lattice_numerics`` contract tables
(record rows, GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY, directed coefficients, Fock order) in
the occupation-number basis with no Pauli algebra and no Jordan--Wigner strings, and compares
matrix elements sector by sector with the comparison module's exact Pauli documents.  It also
checks the contract's circumference-two multiplicities, the fillings, the model-binding
emission, the DMRG sector-coverage refusal, and locks the operator identities.  Needs only
numpy and the pinned environment.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
import math
import sys

import numpy as np

import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP
import sdp_numerical_backend_candidate as NB
import sos_dmrg_comparison_candidate as C


# ---------------------------------------------------------------------------
# Contract tables, copied literally from lattice_contract/lattices/*/lattice.md and the model files
# ---------------------------------------------------------------------------

# honeycomb: (source basis, destination basis, di, dj)
HC_NN_AB = (("A", "B", 0, 0), ("A", "B", -1, 0), ("A", "B", 0, -1))
HC_THIRD_AB = (("A", "B", -1, -1), ("A", "B", -1, 1), ("A", "B", 1, -1))
HC_NNN_A_CW = (("A", "A", 1, -1), ("A", "A", -1, 0), ("A", "A", 0, 1))
HC_NNN_B_CCW = (("B", "B", 1, -1), ("B", "B", -1, 0), ("B", "B", 0, 1))
# checkerboard: NN rows with the model's phase sign nu; NNN component classes with the staggered sign; NNNN rows
CB_NN_AB = (("A", "B", 0, 0, -1), ("A", "B", -1, -1, -1), ("A", "B", 0, -1, +1), ("A", "B", -1, 0, +1))
CB_NNN = (("A", "A", 1, 0, +1), ("A", "A", 0, 1, -1), ("B", "B", 1, 0, -1), ("B", "B", 0, 1, +1))
CB_NNNN = (("A", "A", 1, 1), ("A", "A", 1, -1), ("B", "B", 1, 1), ("B", "B", 1, -1))

# Regression locks of the exact operator identities produced on 2026-09-05 (canonical hashes of the subjects).
LOCKED_IDENTITIES = {
    ("honeycomb_hardcore_boson", 2, 2): "exact-pauli-hamiltonian-sha256-0985c0b6c7ff62c1dac9b9d98db7c7393bda89a69aa145d77bb46d84c7e05158",
    ("honeycomb_hardcore_boson", 3, 2): "exact-pauli-hamiltonian-sha256-2c98c6769cccbca8069ef3cca5f292f577ed94bbdebf13a76f74151febcabdaa",
    ("checkerboard_hardcore_boson", 2, 2): "exact-pauli-hamiltonian-sha256-ff9a0a58c24d583d4ffadb33cd5b9b24c1dcbcf655909c3bb8cfb9acdddee8bc",
    ("honeycomb_spinless_fermion", 2, 2): "exact-pauli-hamiltonian-sha256-1d953eeec84f9fe49d9988114eb971eaed55d8c19bdb4237b337253151ab94a9",
    ("honeycomb_spinless_fermion", 3, 2): "exact-pauli-hamiltonian-sha256-39fbc7ce7e131f507a71a0175a4e3ae02f45b3abc30a15e466023f1c0c2908ba",
}


def two_site_index(i, j, alpha, lx, ly):
    """Contract site index ``2*(i + Lx*j) + basis_index(alpha)`` after torus reduction (both lattices)."""
    return 2 * ((i % lx) + lx * (j % ly)) + {"A": 0, "B": 1}[alpha]


def generate_records(rows, lx, ly):
    """GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY: one record per (row, anchor cell); endpoints reduced afterwards.

    Returns ``[(row_index, source, target)]`` in anchor-major order; nothing is deduplicated."""
    return [(r, two_site_index(i, j, row[0], lx, ly), two_site_index(i + row[2], j + row[3], row[1], lx, ly))
            for j in range(ly) for i in range(lx) for r, row in enumerate(rows)]


# ---------------------------------------------------------------------------
# Occupation-basis matrix elements, restricted to one particle-number sector
# ---------------------------------------------------------------------------

def sector_states(n, number):
    return [s for s in range(2 ** n) if bin(s).count("1") == number]


def _occupied(state, n, k):
    return (state >> (n - 1 - k)) & 1        # site k is tensor factor k; occupied <-> bit 1 <-> Z = -1


def many_body_block(n, one_body, densities, states, *, fermionic):
    """``sum h[y,x] a_y^dag a_x + sum V n_x n_y`` on the given states (hard-core bosons, or fermions in Fock order)."""
    index = {s: p for p, s in enumerate(states)}
    block = np.zeros((len(states), len(states)), dtype=complex)
    for s, column in index.items():
        block[column, column] += sum(v for x, y, v in densities if _occupied(s, n, x) and _occupied(s, n, y))
        for x in range(n):
            if not _occupied(s, n, x):
                continue
            for y in range(n):
                amplitude = one_body[y, x]
                if amplitude == 0 or _occupied(s, n, y):
                    continue                        # x == y never occurs here (no on-site terms), y occupied blocks
                sign = 1
                if fermionic:                       # c_x then c_y^dag; Fock order = increasing site index
                    removed = s & ~(1 << (n - 1 - x))
                    sign = (-1) ** (sum(_occupied(s, n, k) for k in range(x)) + sum(_occupied(removed, n, k) for k in range(y)))
                target = (s & ~(1 << (n - 1 - x))) | (1 << (n - 1 - y))
                block[index[target], column] += sign * amplitude
    return block


def pauli_block(hamiltonian, states):
    """The exact Pauli document's matrix elements on the given states.

    Single Pauli words (``XX``) leave a number sector; only their sum returns to it, so
    out-of-sector amplitudes are accumulated over all terms and must cancel exactly."""
    field = PH.hamiltonian_field(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    index = {s: p for p, s in enumerate(states)}
    block = np.zeros((len(states), len(states)), dtype=complex)
    outside = {}
    for term in hamiltonian["body"]["subject"]["terms"]:
        coefficient = PH.parse_scalar(term["coefficient"], field).to_float()
        word = term["pauli_word"]
        for s, column in index.items():
            phase, target = 1.0 + 0j, s
            for k, letter in enumerate(word):
                bit = _occupied(s, n, k)
                if letter == "X":
                    target ^= 1 << (n - 1 - k)
                elif letter == "Y":
                    target ^= 1 << (n - 1 - k)
                    phase *= 1j if bit == 0 else -1j       # Y|0> = i|1>, Y|1> = -i|0>
                elif letter == "Z":
                    phase *= -1.0 if bit else 1.0
            if target not in index:
                outside[(target, column)] = outside.get((target, column), 0j) + coefficient * phase
                continue
            block[index[target], column] += coefficient * phase
    leaked = max((abs(value) for value in outside.values()), default=0.0)
    assert leaked < 1e-12, "the operator leaves the particle-number sector by %g" % leaked
    return block


def compare_all_sectors(hamiltonian, one_body, densities, *, fermionic, label):
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    for number in range(n + 1):
        states = sector_states(n, number)
        expected = many_body_block(n, one_body, densities, states, fermionic=fermionic)
        actual = pauli_block(hamiltonian, states)
        assert np.allclose(actual, expected, atol=1e-11, rtol=0), (label, number, np.abs(actual - expected).max())
        assert np.allclose(expected, expected.conj().T, atol=1e-12), (label, number, "not Hermitian")


# ---------------------------------------------------------------------------
# Honeycomb (boson and fermion share the one-body map)
# ---------------------------------------------------------------------------

def honeycomb_one_body(lx, ly, *, t, tp, tpp, phi):
    n = 2 * lx * ly
    h = np.zeros((n, n), dtype=complex)

    def add(rows, amplitude):
        for _, x, y in generate_records(rows, lx, ly):
            assert x != y
            h[y, x] += amplitude                    # record x -> y with coefficient J denotes J a_y^dag a_x
            h[x, y] += np.conj(amplitude)           # plus its adjoint, once per record
    add(HC_NN_AB, -t)
    add(HC_NNN_A_CW, -tp * np.exp(1j * phi))        # -t' e^{+i phi} on NNN_A_CW
    add(HC_NNN_B_CCW, -tp * np.exp(-1j * phi))      # -t' e^{-i phi} on NNN_B_CCW
    add(HC_THIRD_AB, -tpp)
    return h


def honeycomb_multiplicities(lx, ly):
    """The contract's generated counts and circumference-two multiplicity statements."""
    cells = lx * ly
    for rows in (HC_NN_AB, HC_THIRD_AB, HC_NNN_A_CW, HC_NNN_B_CCW):
        assert len(generate_records(rows, lx, ly)) == 3 * cells
    nn = generate_records(HC_NN_AB, lx, ly)
    assert len({frozenset(r[1:]) for r in nn}) == 3 * cells, "NN_AB has no endpoint collision for Lx, Ly >= 2"
    # THIRD_NEIGHBOR_AB: rows 1 and 3 coincide when Lx = 2, rows 1 and 2 when Ly = 2, all three when both.
    for j in range(ly):
        for i in range(lx):
            reduced = [two_site_index(i + di, j + dj, "B", lx, ly) for _, _, di, dj in HC_THIRD_AB]
            assert (reduced[0] == reduced[2]) == (lx == 2)
            assert (reduced[0] == reduced[1]) == (ly == 2)
            assert (reduced[1] == reduced[2]) == (lx == 2 and ly == 2)
    # NNN classes: the (-1, 0) row is its own quotient reverse iff Lx = 2, (0, 1) iff Ly = 2, (1, -1) iff both.
    for rows in (HC_NNN_A_CW, HC_NNN_B_CCW):
        records = generate_records(rows, lx, ly)
        for r, (_, _, di, dj) in enumerate(rows):
            pairs = {(x, y) for rr, x, y in records if rr == r}
            closed_under_reversal = all((y, x) in pairs for x, y in pairs)
            expected = {(-1, 0): lx == 2, (0, 1): ly == 2, (1, -1): lx == 2 and ly == 2}[(di, dj)]
            assert closed_under_reversal == expected, (rows, (di, dj), lx, ly)


def check_honeycomb_boson(lx, ly, *, v1):
    honeycomb_multiplicities(lx, ly)
    hamiltonian = C.honeycomb_hardcore_boson(lx, ly, v1=v1)
    phi = 2 * math.pi / 5
    one_body = honeycomb_one_body(lx, ly, t=1.0, tp=0.6, tpp=-0.58, phi=phi)
    densities = [(x, y, float(Fraction(v1))) for _, x, y in generate_records(HC_NN_AB, lx, ly)]
    compare_all_sectors(hamiltonian, one_body, densities, fermionic=False, label=("honeycomb boson", lx, ly, v1))
    return hamiltonian


def check_honeycomb_fermion(lx, ly):
    honeycomb_multiplicities(lx, ly)
    fermion, pauli = C.honeycomb_spinless_fermion(lx, ly)
    one_body = honeycomb_one_body(lx, ly, t=1.0, tp=0.6, tpp=-0.58, phi=2 * math.pi / 5)
    densities = [(x, y, 1.0) for _, x, y in generate_records(HC_NN_AB, lx, ly)]      # V1 = 1 (profile)
    compare_all_sectors(pauli, one_body, densities, fermionic=True, label=("honeycomb fermion", lx, ly))
    assert fermion["body"]["subject"]["mode_labels"] == pauli["body"]["subject"]["site_labels"]
    return pauli


# ---------------------------------------------------------------------------
# Checkerboard
# ---------------------------------------------------------------------------

def checkerboard_one_body_and_densities(lx, ly, *, t, tp, tpp, phi, v1, v2):
    n = 2 * lx * ly
    h = np.zeros((n, n), dtype=complex)
    densities = []
    for r, x, y in generate_records([row[:4] for row in CB_NN_AB], lx, ly):
        nu = CB_NN_AB[r][4]
        amplitude = -t * np.exp(1j * nu * phi)      # -t e^{i nu phi} b_B^dag b_A on the A -> B row
        h[y, x] += amplitude
        h[x, y] += np.conj(amplitude)
        densities.append((x, y, v1))
    for r, x, y in generate_records([row[:4] for row in CB_NNN], lx, ly):
        amplitude = CB_NNN[r][4] * tp               # +t', -t', -t', +t' on A_A1, A_A2, B_A1, B_A2
        h[y, x] += amplitude
        h[x, y] += amplitude
        densities.append((x, y, v2))
    for _, x, y in generate_records(CB_NNNN, lx, ly):
        h[y, x] += -tpp
        h[x, y] += -tpp
    return h, densities


def checkerboard_multiplicities(lx, ly):
    cells = lx * ly
    nn = generate_records([row[:4] for row in CB_NN_AB], lx, ly)
    nnn = generate_records([row[:4] for row in CB_NNN], lx, ly)
    nnnn = generate_records(CB_NNNN, lx, ly)
    assert len(nn) == len(nnn) == len(nnnn) == 4 * cells
    assert len({frozenset(r[1:]) for r in nn}) == 4 * cells, "NN_AB has no endpoint collision"
    if lx == 2 and ly == 2:
        assert set(Counter(frozenset(r[1:]) for r in nnn).values()) == {2}, "NNN supports have multiplicity two on 2x2"
        assert set(Counter(frozenset(r[1:]) for r in nnnn).values()) == {4}, "NNNN supports have multiplicity four on 2x2"
    elif (lx == 2) != (ly == 2):
        assert set(Counter(frozenset(r[1:]) for r in nnnn).values()) == {2}


def check_checkerboard(lx, ly, *, v2):
    checkerboard_multiplicities(lx, ly)
    hamiltonian = C.checkerboard_hardcore_boson(lx, ly, v2=v2)
    r2 = math.sqrt(2)
    one_body, densities = checkerboard_one_body_and_densities(
        lx, ly, t=-1.0, tp=1 / (2 + r2), tpp=-1 / (2 + 2 * r2), phi=math.pi / 4, v1=8.0, v2=float(Fraction(v2)))
    compare_all_sectors(hamiltonian, one_body, densities, fermionic=False, label=("checkerboard", lx, ly, v2))
    return hamiltonian


def check_checkerboard_4x2_two_particle_sector():
    """Independent 120-dimensional check; never form the full 16-site matrix."""
    hamiltonian, scope, _, _ = C.build_case("checkerboard_hardcore_boson", "4x2")
    assert scope["particle_number"] == 2
    r2 = math.sqrt(2)
    one_body, densities = checkerboard_one_body_and_densities(
        4, 2, t=-1.0, tp=1 / (2 + r2), tpp=-1 / (2 + 2 * r2), phi=math.pi / 4, v1=8.0, v2=0.0)
    states = sector_states(16, 2)
    assert len(states) == 120
    expected = many_body_block(16, one_body, densities, states, fermionic=False)
    actual = pauli_block(hamiltonian, states)
    assert np.allclose(actual, expected, atol=1e-12, rtol=0)
    energy = np.linalg.eigvalsh(expected)[0]
    assert abs(energy - np.linalg.eigvalsh(actual)[0]) < 1e-12
    assert abs(energy - (-4.090177876380009)) < 1e-11
    return float(energy)


# ---------------------------------------------------------------------------
# Fillings, binding, sector-coverage refusal, identity locks
# ---------------------------------------------------------------------------

def check_fillings():
    expectations = {("honeycomb_hardcore_boson", "2x2"): 2, ("honeycomb_hardcore_boson", "3x2"): 3,      # N_b = N_c / 2
                    ("checkerboard_hardcore_boson", "2x2"): 1, ("checkerboard_hardcore_boson", "4x2"): 2,  # N_b = N_c / 4
                    ("honeycomb_spinless_fermion", "3x2"): 2}                                              # N_f = N_c / 3
    for (name, size), number in expectations.items():
        hamiltonian, scope, _, _ = C.build_case(name, size)
        assert scope["kind"] == SDP.SCOPE_U1_SECTOR and scope["particle_number"] == number, (name, size, scope)
        assert scope["number_operator"]["site_labels"] == hamiltonian["body"]["subject"]["site_labels"], "sector covers every site"
        assert SDP.scope_invariance_replayed(scope, hamiltonian)


def check_partial_sector_refused():
    """A sector on a strict subset of sites is exact in the SOS lane but not representable by the DMRG side."""
    half = Fraction(1, 2)
    hopping = PH.make_hamiltonian(["0", "1", "2", "3"],
                                  [(half, "XXII"), (half, "YYII"), (half, "IIXX"), (half, "IIYY")],
                                  family="two-decoupled-hoppings", geometry={"kind": "test"}, boundary="open", parameters={})
    scope = SDP.u1_sector_scope(hopping, 1, site_labels=["0", "1"])
    assert isinstance(C.dense_ground(hopping, scope), float)
    try:
        C.run_dmrg(hopping, scope=scope, chi_values=(4,))
    except RuntimeError as exc:
        assert "not representable" in str(exc), exc
    else:
        raise AssertionError("DMRG accepted a sector on a strict subset of sites")


def check_heisenberg_minimal_sz_contains_global_ground():
    """Check the SU(2) premise used to replace the global scope by minimal |Sz|."""
    for size in ("2x2", "2x3", "3x3"):
        hamiltonian, scope, levels, _ = C.build_case("heisenberg_square", size)
        field = PH.hamiltonian_field(hamiltonian)
        by_support = {}
        for term in hamiltonian["body"]["subject"]["terms"]:
            word = term["pauli_word"]
            support = tuple(index for index, symbol in enumerate(word) if symbol != "I")
            symbols = "".join(word[index] for index in support)
            assert len(support) == 2 and symbols in ("XX", "YY", "ZZ"), (size, word)
            by_support.setdefault(support, {})[symbols] = PH.parse_scalar(
                term["coefficient"], field)
        assert by_support
        assert all(set(components) == {"XX", "YY", "ZZ"} and
                   components["XX"] == components["YY"] == components["ZZ"]
                   for components in by_support.values()), size
        assert levels == (["sdp-u1-triangle-weight-3"] if size == "3x3" else ["sdp-u1-localized-weight-2"])
        global_ground = C.dense_ground(hamiltonian)
        sector_ground = C.dense_ground(hamiltonian, scope)
        assert abs(global_ground - sector_ground) < 1e-11, (size, global_ground, sector_ground)


def check_triangle_augmented_basis():
    from itertools import product
    h, _, _, _ = C.build_case("heisenberg_square", "3x3")
    blocks = C.triangle_augmented_u1_gram_bases(h)
    assert [len(block) for block in blocks] == [6, 54, 117, 160, 117, 54, 6]
    words = {word for block in blocks for word in block}
    original = {word for block in SDP.u1_charge_graded_gram_bases(9, 2, tuple(range(9))) for word in block}
    assert original <= words and len(words - original) == 162
    triangles = {(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8)}
    expected = set()
    for sites in triangles:
        for letters in product("Z+-", repeat=3):
            word = ["I"] * 9
            for site, letter in zip(sites, letters):
                word[site] = letter
            expected.add("".join(word))
    assert words - original == expected
    assert all(len({SDP.u1_charge(word) for word in block}) == 1 for block in blocks)
    # Exact invertible Pauli span and full lattice translation/reflection orbits.
    field = PH.hamiltonian_field(h)
    paulis = {p for w in words for p in SDP.gram_basis_operator(w, field, charge_graded=True)}
    assert len(paulis) == len(words)
    assert {q for p in paulis for q in SDP.pauli_word_in_u1_basis(p, tuple(range(9)), field)} == words
    for dx, dy, reflect in product(range(3), range(3), (False, True)):
        permutation = [(((-x if reflect else x) + dx) % 3) + 3 * ((y + dy) % 3)
                       for y in range(3) for x in range(3)]
        for word in words:
            translated = ["I"] * 9
            for i, j in enumerate(permutation):
                translated[j] = word[i]
            assert "".join(translated) in words
    square = C.heisenberg_square(2, 2, boundary="open")
    assert C.triangle_augmented_u1_gram_bases(square) == SDP.u1_charge_graded_gram_bases(4, 2, tuple(range(4)))


def check_particle_quadratic_basis():
    from itertools import combinations, product
    field = PH.RATIONAL_FIELD
    for fermionic in (False, True):
        for n in (2, 4, 12, 16, 32):
            bases = C.particle_quadratic_u1_gram_bases(n, fermionic=fermionic)
            assert sum(map(len, bases)) == 2 * n * n + n + 1
            assert [len(block) for block in bases] == [n * (n - 1) // 2, n, n * n + 1, n, n * (n - 1) // 2]
            assert [SDP.u1_charge(block[0]) for block in bases] == [-2, -1, 0, 1, 2]
        n = 4
        bases = C.particle_quadratic_u1_gram_bases(n, fermionic=fermionic)
        words = {word for block in bases for word in block}
        # Check actual products of degree-one CAR/hard-core operators, up to
        # an irrelevant individual basis sign. Fermionic strings cannot be
        # silently replaced by a hard-core-boson endpoint operator.
        for i, j in combinations(range(n), 2):
            for a, b in product("+-", repeat=2):
                left = ("Z" if fermionic else "I") * i + a + "I" * (n - i - 1)
                right = ("Z" if fermionic else "I") * j + b + "I" * (n - j - 1)
                actual = PH.pauli_sum_product(SDP.gram_basis_operator(left, field, charge_graded=True),
                    SDP.gram_basis_operator(right, field, charge_graded=True), field)
                word = "I" * i + a + ("Z" if fermionic else "I") * (j - i - 1) + b + "I" * (n - j - 1)
                assert word in words
                expected = SDP.gram_basis_operator(word, field, charge_graded=True)
                assert actual == expected or actual == {w: (-r, -s) for w, (r, s) in expected.items()}
        pauli_words = {p for word in words for p in SDP.gram_basis_operator(word, field, charge_graded=True)}
        reverse = {word for p in pauli_words for word in SDP.pauli_word_in_u1_basis(p, tuple(range(n)), field)}
        assert len(pauli_words) == len(words) and reverse == words


def check_shared_correlation_bases():
    from itertools import combinations, product
    h = C.heisenberg_square(3,3)
    triples = C.connected_heisenberg_gram_bases(h)
    plaquettes = C.connected_heisenberg_gram_bases(h,plaquettes=True)
    flatten = lambda groups: {w for b in groups for w in b}
    words = flatten(triples)
    assert len(words) == 352 + 42*27
    assert len(flatten(plaquettes)) == len(words)+9*81
    assert flatten(C.triangle_augmented_u1_gram_bases(h)+C.heisenberg_corner_gram_bases(h)) == words
    for groups in (triples,plaquettes):
        all_words = flatten(groups)
        assert len(all_words) == sum(map(len,groups))
        assert all(len({SDP.u1_charge(w) for w in b}) == 1 for b in groups)
        for dx,dy in product(range(3),repeat=2):
            permutation = [(x+dx)%3+3*((y+dy)%3) for y in range(3) for x in range(3)]
            assert {NB.lattice_word_permutation(w,permutation)[1] for w in all_words} == all_words
    # No hidden complete weight-three expansion: a well separated triple
    # on a larger rectangle is absent; every connected triple is present.
    larger = C.connected_heisenberg_gram_bases(C.heisenberg_square(4,4))
    supports = {tuple(i for i,a in enumerate(w) if a != "I") for w in flatten(larger)}
    assert (0,1,2) in supports and (0,5,10) not in supports
    for car in (False,True):
        name = "honeycomb_spinless_fermion" if car else "honeycomb_hardcore_boson"
        particle,_,_,_ = C.build_case(name,"3x2")
        groups = C.shared_particle_gram_bases(particle,fermionic=car)
        shared = flatten(groups)
        old = (C.particle_quadratic_u1_gram_bases(12,fermionic=car)+C.occupation_pair_gram_bases(12)
               +C.bond_coherence_gram_bases(12,C.particle_coherence_edges(particle,fermionic=car,distance=2),fermionic=car)
               +C.star_coherence_gram_bases(particle,fermionic=car))
        assert flatten(old) == shared and sum(map(len,groups)) == len(shared)
        assert [SDP.u1_charge(b[0]) for b in groups] == [-2,-1,0,1,2]
        for dx,dy in product(range(3),range(2)):
            permutation = [2*((x+dx)%3+3*((y+dy)%2))+a for y in range(2) for x in range(3) for a in range(2)]
            assert {NB.lattice_word_permutation(w,permutation,fermionic=car)[1] for w in shared} == shared
        if not car:
            assert shared == flatten(SDP.u1_charge_graded_gram_bases(12,2,tuple(range(12))))
    # All cycle supports are selected independently of geometry annotations.
    square = C.heisenberg_square(2,2,boundary="open")
    assert len(flatten(C.connected_heisenberg_gram_bases(square,plaquettes=True))) == 4**4
    assert len(flatten(C.connected_heisenberg_gram_bases(square))) < 4**4


def check_density_hierarchy():
    from itertools import combinations, product
    for car in (False, True):
        name = "honeycomb_spinless_fermion" if car else "honeycomb_hardcore_boson"
        h, _, _, _ = C.build_case(name, "3x2")
        previous = {w for b in C.shared_particle_gram_bases(h, fermionic=car) for w in b}
        for degree in (3, 4):
            groups = C.shared_particle_gram_bases(h, fermionic=car, density_degree=degree)
            words = {w for b in groups for w in b}
            added = {PH.pauli_word(12, dict.fromkeys(s, "Z"))
                     for s in combinations(range(12), degree)}
            assert words == previous | added
            assert len(words) == sum(map(len, groups))
            assert all(len({SDP.u1_charge(w) for w in b}) == 1 for b in groups)
            for dx, dy in product(range(3), range(2)):
                permutation = [2*((x+dx)%3+3*((y+dy)%2))+a
                               for y in range(2) for x in range(3) for a in range(2)]
                assert {NB.lattice_word_permutation(w, permutation, fermionic=car)[1]
                        for w in words} == words
            if not car:
                assert len(words) == (851 if degree == 3 else 1346)
            previous = words
        for invalid in (True, 1, 5, 3.0, "3"):
            try:
                C.shared_particle_gram_bases(h, density_degree=invalid)
            except ValueError:
                pass
            else:
                raise AssertionError("undeclared density hierarchy accepted")


def check_remaining_model_symmetries():
    """Exact checks on the ACTUAL small-torus Hamiltonians, without a solve.

    These test named actions, not a complete point-group classification.
    In particular y -> -y is the identity at circumference two, not an
    additional reflection reduction. CAR translations use mode signs.
    """
    profiles = [("heisenberg", 3, 3, C.heisenberg_square(3, 3), False),
                ("honeycomb_boson", 3, 2, C.honeycomb_hardcore_boson(3, 2), False),
                ("checkerboard", 4, 2, C.checkerboard_hardcore_boson(4, 2), False),
                ("honeycomb_fermion", 3, 2, C.honeycomb_spinless_fermion(3, 2)[1], True)]
    for name, lx, ly, h, fermionic in profiles:
        n = len(h["body"]["subject"]["site_labels"])
        cell_sites = n // (lx * ly)
        field = PH.hamiltonian_field(h)
        terms = {t["pauli_word"]: PH.parse_scalar(t["coefficient"], field)
                 for t in h["body"]["subject"]["terms"]}
        def invariant(permutation, conjugate=False):
            transformed = {image: value * sign * ((-1) ** word.count("Y") if conjugate else 1)
                           for word, value in terms.items()
                           for sign, image in [NB.lattice_word_permutation(word, permutation, fermionic=fermionic)]}
            return terms == transformed
        def spatial(sx=1, sy=1, dx=0, dy=0, swap=0):
            return [cell_sites * ((sx*x+dx) % lx + lx*((sy*y+dy) % ly)) + (a ^ swap)
                    for y in range(ly) for x in range(lx) for a in range(cell_sites)]
        # Every member of the finite translation group, not two sampled generators.
        assert all(invariant(spatial(dx=x, dy=y)) for y in range(ly) for x in range(lx))
        assert invariant(list(range(n)), conjugate=True) == (name == "heisenberg")
        assert invariant(spatial(sx=-1)) == (name == "heisenberg")
        if name == "heisenberg":
            C.require_su2_invariance(h)
            assert invariant(spatial(sy=-1))
            exchange_axes = [y + lx*x for y in range(ly) for x in range(lx)]
            assert not invariant(exchange_axes), "Jx != Jy forbids exchanging axes"
        else:
            assert spatial(sy=-1) == list(range(n))
            assert invariant(spatial(sx=-1, sy=-1, swap=1)) == name.startswith("honeycomb")
        print("model symmetry audit:", name, "translations", lx*ly, "CAR", fermionic,
              "conjugation", invariant(list(range(n)), conjugate=True))


def check_structural_constraint_scope():
    # Spin-1/2 has no three-site antisymmetric subspace. This is an operator
    # identity, unlike isotropic-state expectations which cannot be imposed
    # in an arbitrary fixed-Sz state. It motivates an exchange-operator basis;
    # it is already enforced by exact Pauli multiplication, not a new bound.
    field = PH.RATIONAL_FIELD
    identity = {"III": (field.one(), field.zero())}
    exchanges = []
    for i, j in ((0, 1), (1, 2), (0, 2)):
        exchanges.append({word: (field.embed("1/2"), field.zero()) for word in
                          ["III"] + [PH.pauli_word(3, {i: a, j: a}) for a in "XYZ"]})
    residual = dict(identity)
    for operator, sign in [(p, -1) for p in exchanges] + [
            (PH.pauli_sum_product(exchanges[0], exchanges[1], field), 1),
            (PH.pauli_sum_product(exchanges[1], exchanges[0], field), 1)]:
        for word, (a, b) in operator.items():
            r, s = residual.get(word, (field.zero(), field.zero()))
            residual[word] = (r + sign*a, s + sign*b)
    assert not any(a or b for a, b in residual.values())
    # A ground-state positivity condition must respect the scope. For H=N
    # in the N=1 sector, c|1> leaves the sector and <c^dag[H,c]> = -1.
    # Thus a global-ground-state localizer cannot be copied to charged sector
    # probes. Stationarity alone is valid for every eigenstate.
    number = np.diag([0., 1.])
    c = np.array([[0., 1.], [0., 0.]])
    assert (c.T @ (number @ c - c @ number))[1, 1] == -1
    assert (number @ c - c @ number)[1, 1] == 0
    # A bounded two-mode coherence constraint is stronger than checking
    # occupation probabilities and one-body positivity separately. This is
    # a local algebra control, NOT a claimed feasible point of the complete
    # old fixed-N relaxation or an implemented new SOS level.
    identity = np.eye(4, dtype=int)
    annihilation = np.array([[0, 1], [0, 0]])
    for fermionic in (False, True):
        first = np.kron(annihilation, np.eye(2, dtype=int))
        second = np.kron(np.diag([1, -1]) if fermionic else np.eye(2, dtype=int), annihilation)
        n_first, n_second = first.T @ first, second.T @ second
        q_first, q_second = first @ (identity-n_second), second @ (identity-n_first)
        assert np.array_equal(q_first.T @ q_first, n_first @ (identity-n_second))
        assert np.array_equal(q_second.T @ q_second, n_second @ (identity-n_first))
        assert np.array_equal(q_first.T @ q_second, first.T @ second)
        assert np.array_equal(2*q_first, first + (identity-2*n_second) @ first)
        assert np.array_equal(2*q_second, second + (identity-2*n_first) @ second)
        # Unnormalized trace-10 functional: all entries and checks below are
        # integers. Its diagonal probabilities are nonnegative, and particle
        # and hole one-body matrices are PSD, but its local coherence is not.
        rho = np.diag([4, 1, 1, 4])
        rho[1, 2] = rho[2, 1] = 2
        ops = (first, second)
        particles = np.array([[np.trace(rho @ a.T @ b) for b in ops] for a in ops])
        holes = np.array([[np.trace(rho @ a @ b.T) for b in ops] for a in ops])
        for gram in (particles, holes):
            assert gram[0, 0] == gram[1, 1] == 5
            assert gram[0, 0]*gram[1, 1] - gram[0, 1]*gram[1, 0] == 21
        p10 = np.trace(rho @ n_first @ (identity-n_second))
        p01 = np.trace(rho @ n_second @ (identity-n_first))
        coherence = np.trace(rho @ first.T @ second)
        assert p10 == p01 == 1 and coherence**2 == 4 > p10*p01


def check_local_enrichment_bases():
    from itertools import combinations
    # The physical endpoints are recovered from exact H, including the CAR
    # hopping whose JW string wraps across the chosen ordering.
    for name in ("honeycomb_hardcore_boson", "checkerboard_hardcore_boson", "honeycomb_spinless_fermion"):
        lx, ly = (4, 2) if name.startswith("checkerboard") else (3, 2)
        h, scope, _, _ = C.build_case(name, "%dx%d" % (lx, ly))
        n = 2*lx*ly
        car = name.endswith("fermion")
        edges = C.particle_hopping_edges(h, fermionic=car)
        if name.startswith("checkerboard"):
            expected = {tuple(sorted((i,j))) for records in (CB_NN_AB, CB_NNN, CB_NNNN)
                        for _,i,j in generate_records([r[:4] for r in records], lx, ly) if i != j}
        else:
            expected = {tuple(sorted((i,j))) for records in (HC_NN_AB, HC_THIRD_AB, HC_NNN_A_CW, HC_NNN_B_CCW)
                        for _,i,j in generate_records(records, lx, ly) if i != j}
        assert set(edges) == expected
        local = C.bond_coherence_gram_bases(n, edges, fermionic=car)
        assert len(local) == 2*len(edges) and all(len(b) == 4 for b in local)
        spans = {tuple(sorted(block)) for block in local}
        assert len(spans) == len(local)
        for dx in range(lx):
            for dy in range(ly):
                permutation = [2*((x+dx)%lx+lx*((y+dy)%ly))+a
                               for y in range(ly) for x in range(lx) for a in range(2)]
                for block in local:
                    assert tuple(sorted(NB.lattice_word_permutation(word, permutation, fermionic=car)[1]
                                        for word in block)) in spans
        assert all({SDP.u1_charge(w) for w in block} == {(-1 if i%2 == 0 else 1)}
                   for i,block in enumerate(local))
        path_edges = set(C.particle_coherence_edges(h, fermionic=car, distance=2))
        expected_paths = set(edges) | {tuple(sorted((i,j))) for i,j in combinations(range(n),2)
                                      if any(tuple(sorted((i,k))) in expected and tuple(sorted((j,k))) in expected
                                             for k in range(n) if k not in (i,j))}
        assert path_edges == expected_paths
        stars = C.star_coherence_gram_bases(h, fermionic=car)
        assert len(stars) == 2*n
        star_spans = {tuple(block) for block in stars}
        assert len(star_spans) == 2*n
        for center in range(n):
            incident = [edge for edge in edges if center in edge]
            bond_blocks = C.bond_coherence_gram_bases(n, incident, fermionic=car)
            for q in (0,1):
                block = stars[2*center+q]
                assert len(block) == 1+3*len(incident)
                assert set(block) == {w for pair in bond_blocks[q::2] for w in pair}
                assert {SDP.u1_charge(w) for w in block} == {(-1 if q == 0 else 1)}
        for dx in range(lx):
            for dy in range(ly):
                permutation = [2*((x+dx)%lx+lx*((y+dy)%ly))+a
                               for y in range(ly) for x in range(lx) for a in range(2)]
                assert all(tuple(sorted(NB.lattice_word_permutation(w,permutation,fermionic=car)[1]
                                        for w in block)) in star_spans for block in stars)
    # Fixed graph distance must not become all pairs on larger samples.
    ring = PH.make_hamiltonian([str(i) for i in range(8)],
        [(1, PH.pauli_word(8,{i:letter,(i+1)%8:letter})) for i in range(8) for letter in "XY"],
        family="coherence-distance-control",geometry={},boundary="periodic",parameters={})
    assert len(C.particle_coherence_edges(ring,distance=1)) == 8
    assert len(C.particle_coherence_edges(ring,distance=2)) == 16 < 28
    stars = C.star_coherence_gram_bases(ring)
    assert len(stars) == 16 and all(len(block) == 7 for block in stars)
    # A disconnected edge and isolated site need no new star cone: these
    # exact duplicate bond constraints remain present in the path baseline.
    edge = PH.make_hamiltonian(["0","1","2"], [(1,"XXI"),(1,"YYI")],
        family="coherence-star-duplicate-control",geometry={},boundary="open",parameters={})
    assert C.star_coherence_gram_bases(edge) == []
    h = C.heisenberg_square(3,3)
    local = C.heisenberg_corner_gram_bases(h)
    assert len(local) == 36*7 and sum(map(len,local)) == 36*64 and max(map(len,local)) == 20
    edges = set(C.particle_hopping_edges(h))
    supports = {tuple(sorted({i for w in group for i,s in enumerate(w) if s != "I"}))
                for group in local}
    assert len(supports) == 36
    assert all(len(s) == 3 and sum(pair in edges for pair in combinations(s,2)) == 2 for s in supports)
    assert C.heisenberg_corner_gram_bases(C.heisenberg_square(3,1)) == []
    for kwargs in ({"site_count":0,"edges":[]}, {"site_count":3,"edges":[(0,0)]},
                   {"site_count":3,"edges":[(0,3)]}, {"site_count":3,"edges":[(True,2)]}):
        try:
            C.bond_coherence_gram_bases(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid local coherence support accepted")
    unsupported = PH.make_hamiltonian(["0","1","2"], [(1,"ZZZ")], family="unsupported-local-control",
                                      geometry={}, boundary="open", parameters={})
    try:
        C.particle_hopping_edges(unsupported)
    except ValueError:
        pass
    else:
        raise AssertionError("higher-body term silently used as a two-body hopping graph")


def main() -> int:
    check_density_hierarchy()
    check_shared_correlation_bases()
    check_remaining_model_symmetries()
    check_structural_constraint_scope()
    check_local_enrichment_bases()
    check_particle_quadratic_basis()
    check_triangle_augmented_basis()
    honeycomb_2x2 = check_honeycomb_boson(2, 2, v1="0")          # comparison parameters (V1 = 0 profile)
    check_honeycomb_boson(2, 2, v1="1/2")                        # exercises the density path
    honeycomb_3x2 = check_honeycomb_boson(3, 2, v1="0")
    fermion_2x2 = check_honeycomb_fermion(2, 2)
    fermion_3x2 = check_honeycomb_fermion(3, 2)
    checkerboard_2x2 = check_checkerboard(2, 2, v2="0")
    check_checkerboard(2, 2, v2="1/3")
    checkerboard_multiplicities(4, 2)
    check_checkerboard_4x2_two_particle_sector()
    honeycomb_multiplicities(3, 3)
    check_fillings()
    check_heisenberg_minimal_sz_contains_global_ground()
    check_partial_sector_refused()
    # The source-bound constructor validates: model parameters are canonical field-element JSON.
    bound = C.honeycomb_hardcore_boson(2, 2, model_snapshot="a" * 64)
    binding = bound["body"]["model_binding"]
    assert binding["model_id"] == "honeycomb_hardcore_boson" and binding["model_parameters"]["phi_over_pi"] == "2/5"
    assert PH.parse_scalar(binding["model_parameters"]["t_prime"], PH.hamiltonian_field(bound)).to_float() == 0.6
    assert bound["hamiltonian_id"] == honeycomb_2x2["hamiltonian_id"], "the binding is provenance outside the identity"
    produced = {("honeycomb_hardcore_boson", 2, 2): honeycomb_2x2, ("honeycomb_hardcore_boson", 3, 2): honeycomb_3x2,
                ("checkerboard_hardcore_boson", 2, 2): checkerboard_2x2, ("honeycomb_spinless_fermion", 2, 2): fermion_2x2,
                ("honeycomb_spinless_fermion", 3, 2): fermion_3x2}
    for key, document in produced.items():
        assert document["hamiltonian_id"] == LOCKED_IDENTITIES[key], (key, document["hamiltonian_id"])
    print("sos_dmrg_comparison_models_test: PASS reconstruction=occupation_basis_from_contract_tables "
          "models=honeycomb_boson(2x2,3x2),honeycomb_fermion(2x2,3x2),checkerboard(2x2) all_sectors=true "
          "checkerboard_4x2_N2_dimension=120 multiplicities=contract fillings=N_c/2,N_c/4,N_c/3 heisenberg_su2_minimal_sz_matches_global=true "
          "binding_json=true partial_sector_dmrg=refused identities=locked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
