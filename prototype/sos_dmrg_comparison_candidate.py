"""SOS lower bounds versus DMRG on the repository's example lattice models (experiment).

Every case builds ONE exact Hamiltonian document (Pauli, or fermionic CAR compiled
by Jordan--Wigner) faithful to the ``lattice_numerics`` model contracts, then:

* SOS: structural method selection (or explicit levels), with complete exact
  replay of a termwise, finite-Gram, complete-particle or spectral certificate;
* DMRG: TeNPy finite two-site DMRG on the float image of the SAME operator,
  converted word by word into an MPO (fixed particle number through Sz
  conservation where the scope is a U(1) sector);
* ED: a dense diagonalization cross-check for small sizes.

Only the replayed SOS values are certified.  DMRG, ED, and unreplayed SDP
objectives are untrusted numerical evidence and are labelled as such in the
output.  Nothing here carries scientific authority.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from typing import Sequence

import numpy as np

import canonical_identity as CI
import exact_real_field_candidate as RF
import fermion_hamiltonian_candidate as FH
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP
import sdp_numerical_backend_candidate as NB

F = Fraction


class ComparisonDependencyMissing(RuntimeError):
    """TeNPy or the SDP solver is not importable; an operational state."""


def _progress(message: str) -> None:
    """Pre-call and return events for every expensive transition (stderr only; never scientific bytes)."""
    try:
        print("[progress %s] %s" % (time.strftime("%H:%M:%S"), message), file=sys.stderr, flush=True)
    except (OSError, ValueError):
        pass                         # a disconnected observer must not change the calculation


def dmrg_available() -> bool:
    try:
        import tenpy  # noqa: F401
    except ImportError:
        return False
    return True


# ---------------------------------------------------------------------------
# Exact hard-core boson ladder algebra (bosons commute across sites: no strings)
# ---------------------------------------------------------------------------

def _ladder(site: int, count: int, field: RF.RealQuadraticTower, *, creation: bool):
    half = field.embed("1/2")
    return {PH.pauli_word(count, {site: "X"}): (half, field.zero()),
            PH.pauli_word(count, {site: "Y"}): (field.zero(), -half if creation else half)}


def _scale(operator, real, imaginary):
    return {word: (real * a - imaginary * b, real * b + imaginary * a) for word, (a, b) in operator.items()}


def _accumulate(total, operator, field):
    for word, (real, imaginary) in operator.items():
        current = total.get(word, (field.zero(), field.zero()))
        total[word] = (current[0] + real, current[1] + imaginary)


def boson_hopping(total, source, target, amplitude, count, field):
    """``J b_target^dag b_source + conj(J) b_source^dag b_target`` with ``J = amplitude``."""
    real, imaginary = amplitude
    forward = PH.pauli_sum_product(_ladder(target, count, field, creation=True),
                                   _ladder(source, count, field, creation=False), field)
    backward = PH.pauli_sum_product(_ladder(source, count, field, creation=True),
                                    _ladder(target, count, field, creation=False), field)
    _accumulate(total, _scale(forward, real, imaginary), field)
    _accumulate(total, _scale(backward, real, -imaginary), field)


def boson_density_density(total, first, second, strength, count, field):
    number_first = {PH.pauli_word(count, {}): (field.embed("1/2"), field.zero()),
                    PH.pauli_word(count, {first: "Z"}): (field.embed("-1/2"), field.zero())}
    number_second = {PH.pauli_word(count, {}): (field.embed("1/2"), field.zero()),
                     PH.pauli_word(count, {second: "Z"}): (field.embed("-1/2"), field.zero())}
    _accumulate(total, _scale(PH.pauli_sum_product(number_first, number_second, field), strength, field.zero()), field)


def _real_terms(total):
    terms = []
    for word, (real, imaginary) in total.items():
        if imaginary:
            raise RuntimeError("boson Hamiltonian is not Hermitian: imaginary Pauli coefficient")
        if real:
            terms.append((real, word))
    return terms


# ---------------------------------------------------------------------------
# lattice_numerics geometries (contract conventions, GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY)
# ---------------------------------------------------------------------------

def honeycomb_site(i, j, alpha, lx, ly):
    return 2 * ((i % lx) + lx * (j % ly)) + (0 if alpha == "A" else 1)


HONEYCOMB_NN_AB = [(0, 0), (-1, 0), (0, -1)]
HONEYCOMB_THIRD_AB = [(-1, -1), (-1, 1), (1, -1)]
HONEYCOMB_NNN_A_CW = [(1, -1), (-1, 0), (0, 1)]
HONEYCOMB_NNN_B_CCW = [(1, -1), (-1, 0), (0, 1)]


def honeycomb_records(lx, ly):
    """Directed (source, target) records per class after torus reduction, multiplicity kept."""
    records = {"NN_AB": [], "THIRD_NEIGHBOR_AB": [], "NNN_A_CW": [], "NNN_B_CCW": []}
    for j in range(ly):
        for i in range(lx):
            a = honeycomb_site(i, j, "A", lx, ly)
            b = honeycomb_site(i, j, "B", lx, ly)
            for di, dj in HONEYCOMB_NN_AB:
                records["NN_AB"].append((a, honeycomb_site(i + di, j + dj, "B", lx, ly)))
            for di, dj in HONEYCOMB_THIRD_AB:
                records["THIRD_NEIGHBOR_AB"].append((a, honeycomb_site(i + di, j + dj, "B", lx, ly)))
            for di, dj in HONEYCOMB_NNN_A_CW:
                records["NNN_A_CW"].append((a, honeycomb_site(i + di, j + dj, "A", lx, ly)))
            for di, dj in HONEYCOMB_NNN_B_CCW:
                records["NNN_B_CCW"].append((b, honeycomb_site(i + di, j + dj, "B", lx, ly)))
    return records


def pentagonal_phase():
    """``cos(2 pi/5)`` and ``sin(2 pi/5)`` as exact elements of the pentagonal tower."""
    field = RF.pentagonal_trigonometric_field()
    cos = (field.sqrt_of_radicand(1) - 1) / 4
    sin = field.sqrt_of_radicand(2) / 4
    return field, cos, sin


def honeycomb_hardcore_boson(lx, ly, *, t="1", t_prime="3/5", t_double_prime="-29/50", v1="0", model_snapshot=None):
    """lattice_numerics ``honeycomb_hardcore_boson`` at ``phi = 0.4 pi`` (profile parameters by default)."""
    field, cos, sin = pentagonal_phase()
    count = 2 * lx * ly
    t, tp, tpp, v = (field.embed(t), field.embed(t_prime), field.embed(t_double_prime), field.embed(v1))
    records = honeycomb_records(lx, ly)
    total = {}
    for source, target in records["NN_AB"]:
        boson_hopping(total, source, target, (-t, field.zero()), count, field)
        if v:
            boson_density_density(total, source, target, v, count, field)
    for source, target in records["NNN_A_CW"]:                      # -t' e^{+i phi}
        boson_hopping(total, source, target, (-tp * cos, -tp * sin), count, field)
    for source, target in records["NNN_B_CCW"]:                     # -t' e^{-i phi}
        boson_hopping(total, source, target, (-tp * cos, tp * sin), count, field)
    for source, target in records["THIRD_NEIGHBOR_AB"]:
        boson_hopping(total, source, target, (-tpp, field.zero()), count, field)
    labels = ["%s%d,%d" % (alpha, i, j) for j in range(ly) for i in range(lx) for alpha in ("A", "B")]
    binding = None if model_snapshot is None else {
        "source_kind": "builtin", "model_id": "honeycomb_hardcore_boson", "source_uri": None,
        "model_snapshot_sha256": model_snapshot,
        "model_parameters": {"Lx": lx, "Ly": ly, "t": PH.scalar_json(t), "t_prime": PH.scalar_json(tp),
                             "t_double_prime": PH.scalar_json(tpp), "phi_over_pi": "2/5", "V1": PH.scalar_json(v)}}
    return PH.make_hamiltonian(labels, _real_terms(total), family="honeycomb-hardcore-boson-haldane",
                               geometry={"kind": "honeycomb-torus", "Lx": lx, "Ly": ly, "site_order": "2*(i+Lx*j)+basis"},
                               boundary="periodic", parameters={"t": t, "t_prime": tp, "t_double_prime": tpp, "V1": v},
                               coefficient_field=field, model_binding=binding)


def honeycomb_spinless_fermion(lx, ly, *, t="1", t_prime="3/5", t_double_prime="-29/50", v1="1"):
    """lattice_numerics ``honeycomb_spinless_fermion`` at ``phi = 0.4 pi``; returns (fermion doc, Pauli doc)."""
    field, cos, sin = pentagonal_phase()
    t, tp, tpp, v = (field.embed(t), field.embed(t_prime), field.embed(t_double_prime), field.embed(v1))
    records = honeycomb_records(lx, ly)
    hoppings, densities = [], []
    for source, target in records["NN_AB"]:
        hoppings.append((source, target, (-t, field.zero())))
        if v:
            densities.append((source, target, v))
    for source, target in records["NNN_A_CW"]:
        hoppings.append((source, target, (-tp * cos, -tp * sin)))
    for source, target in records["NNN_B_CCW"]:
        hoppings.append((source, target, (-tp * cos, tp * sin)))
    for source, target in records["THIRD_NEIGHBOR_AB"]:
        hoppings.append((source, target, (-tpp, field.zero())))
    labels = ["%s%d,%d" % (alpha, i, j) for j in range(ly) for i in range(lx) for alpha in ("A", "B")]
    fermion = FH.spinless_fermion_graph(labels, hoppings, densities=densities, family="honeycomb-spinless-fermion-haldane",
                                        geometry={"kind": "honeycomb-torus", "Lx": lx, "Ly": ly, "mode_order": "2*(i+Lx*j)+basis"},
                                        boundary="periodic", coefficient_field=field)
    pauli, representation = FH.jordan_wigner_hamiltonian(fermion)
    FH.replay_jordan_wigner(representation, fermion, pauli)
    return fermion, pauli


def checkerboard_site(i, j, alpha, lx, ly):
    return 2 * ((i % lx) + lx * (j % ly)) + (0 if alpha == "A" else 1)


CHECKERBOARD_NN_AB = [((0, 0), -1), ((-1, 0), 1), ((0, -1), 1), ((-1, -1), -1)]   # (di, dj), nu


def checkerboard_hardcore_boson(lx, ly, *, t="-1", v1="8", v2="0"):
    """lattice_numerics ``checkerboard_hardcore_boson`` at ``phi = pi/4`` with ``t' = 1/(2+sqrt2)``, ``t'' = -1/(2+2 sqrt2)``."""
    field = RF.quadratic_field(2)
    r2 = field.sqrt_of_radicand(1)
    cos = sin = r2 / 2
    t = field.embed(t)
    tp = 1 / (2 + r2)
    tpp = -1 / (2 + 2 * r2)
    v_1, v_2 = field.embed(v1), field.embed(v2)
    count = 2 * lx * ly
    total = {}
    for j in range(ly):
        for i in range(lx):
            a = checkerboard_site(i, j, "A", lx, ly)
            b = checkerboard_site(i, j, "B", lx, ly)
            for (di, dj), nu in CHECKERBOARD_NN_AB:                # -t e^{i nu phi} b_B^dag b_A + h.c.
                target = checkerboard_site(i + di, j + dj, "B", lx, ly)
                boson_hopping(total, a, target, (-t * cos, -t * sin * nu), count, field)
                if v_1:
                    boson_density_density(total, a, target, v_1, count, field)
            nnn = [(a, checkerboard_site(i + 1, j, "A", lx, ly), tp),        # NNN_A_A1: +t'
                   (a, checkerboard_site(i, j + 1, "A", lx, ly), -tp),       # NNN_A_A2: -t'
                   (b, checkerboard_site(i + 1, j, "B", lx, ly), -tp),       # NNN_B_A1: -t'
                   (b, checkerboard_site(i, j + 1, "B", lx, ly), tp)]        # NNN_B_A2: +t'
            for source, target, amplitude in nnn:
                boson_hopping(total, source, target, (amplitude, field.zero()), count, field)
                if v_2:
                    boson_density_density(total, source, target, v_2, count, field)
            for source, target in ((a, checkerboard_site(i + 1, j + 1, "A", lx, ly)), (a, checkerboard_site(i + 1, j - 1, "A", lx, ly)),
                                   (b, checkerboard_site(i + 1, j + 1, "B", lx, ly)), (b, checkerboard_site(i + 1, j - 1, "B", lx, ly))):
                boson_hopping(total, source, target, (-tpp, field.zero()), count, field)
    labels = ["%s%d,%d" % (alpha, i, j) for j in range(ly) for i in range(lx) for alpha in ("A", "B")]
    return PH.make_hamiltonian(labels, _real_terms(total), family="checkerboard-hardcore-boson",
                               geometry={"kind": "checkerboard-torus", "Lx": lx, "Ly": ly}, boundary="periodic",
                               parameters={"t": t, "t_prime": tp, "t_double_prime": tpp, "V1": v_1, "V2": v_2},
                               coefficient_field=field)


def tfim_rectangle(lx, ly, *, j="1", h="1"):
    """hu-branch DMRG example: ``-J sum Sz Sz - h sum Sx`` on an open rectangle, spin one-half."""
    j, h = F(j), F(h)
    n = lx * ly
    site = lambda x, y: x + lx * y
    terms = []
    for y in range(ly):
        for x in range(lx):
            if x + 1 < lx:
                terms.append((-j / 4, PH.pauli_word(n, {site(x, y): "Z", site(x + 1, y): "Z"})))
            if y + 1 < ly:
                terms.append((-j / 4, PH.pauli_word(n, {site(x, y): "Z", site(x, y + 1): "Z"})))
            terms.append((-h / 2, PH.pauli_word(n, {site(x, y): "X"})))
    return PH.make_hamiltonian(["%d,%d" % (x, y) for y in range(ly) for x in range(lx)], terms,
                               family="transverse-field-ising-rectangle-spin-half",
                               geometry={"kind": "open-rectangle", "Lx": lx, "Ly": ly}, boundary="open",
                               parameters={"J": j, "h": h})


def heisenberg_square(lx, ly, *, j1="1", j2="2/3", boundary="periodic"):
    """hu spec example: spin one-half Heisenberg with ``J1`` on (1,0) bonds and ``J2 != J1`` on (0,1) bonds."""
    j1, j2 = F(j1), F(j2)
    n = lx * ly
    site = lambda x, y: (x % lx) + lx * (y % ly)
    terms = []
    seen = set()
    for y in range(ly):
        for x in range(lx):
            for (dx, dy), coupling in (((1, 0), j1), ((0, 1), j2)):
                if boundary == "open" and (x + dx >= lx or y + dy >= ly):
                    continue
                a, b = site(x, y), site(x + dx, y + dy)
                if a == b or (min(a, b), max(a, b), (dx, dy)) in seen:
                    continue                     # circumference-two double bonds are excluded (spec: L >= 3)
                seen.add((min(a, b), max(a, b), (dx, dy)))
                for symbol in "XYZ":
                    terms.append((coupling / 4, PH.pauli_word(n, {a: symbol, b: symbol})))
    return PH.make_hamiltonian(["%d,%d" % (x, y) for y in range(ly) for x in range(lx)], terms,
                               family="heisenberg-square-anisotropic-spin-half",
                               geometry={"kind": "square", "Lx": lx, "Ly": ly}, boundary=boundary,
                               parameters={"J1": j1, "J2": j2})


# ---------------------------------------------------------------------------
# Untrusted numerical sides: dense ED and TeNPy DMRG on the float image
# ---------------------------------------------------------------------------

_PAULI = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1.0, -1.0])}


def dense_ground(hamiltonian, scope=None) -> float:
    field = PH.hamiltonian_field(hamiltonian)
    labels = hamiltonian["body"]["subject"]["site_labels"]
    n = len(labels)
    if n > 14:
        raise ComparisonDependencyMissing("dense diagonalization skipped above 14 qubits")
    started = time.time()
    _progress("ed qubits=%d terms=%d start" % (n, len(hamiltonian["body"]["subject"]["terms"])))
    matrix = np.zeros((2 ** n, 2 ** n), dtype=complex)
    for term in hamiltonian["body"]["subject"]["terms"]:
        operator = np.array([[1.0]], dtype=complex)
        for symbol in term["pauli_word"]:
            operator = np.kron(operator, _PAULI[symbol])
        matrix += PH.parse_scalar(term["coefficient"], field).to_float() * operator
    if scope is not None and scope["kind"] == SDP.SCOPE_U1_SECTOR:
        selected = {labels.index(label) for label in scope["number_operator"]["site_labels"]}
        rows = [b for b in range(2 ** n) if sum((b >> (n - 1 - k)) & 1 for k in selected) == scope["particle_number"]]
        matrix = matrix[np.ix_(rows, rows)]
    try:
        ground = float(np.linalg.eigvalsh(matrix)[0])
    except Exception as exc:
        _progress("ed dimension=%d failed type=%s elapsed=%.1fs" % (
            matrix.shape[0], type(exc).__name__, time.time() - started))
        raise
    _progress("ed dimension=%d done energy=%.12g elapsed=%.1fs" % (matrix.shape[0], ground, time.time() - started))
    return ground


_LADDER_EXPANSION = {"I": [(1.0, "Id")], "X": [(1.0, "Sp"), (1.0, "Sm")], "Y": [(-1j, "Sp"), (1j, "Sm")], "Z": [(2.0, "Sz")]}


def pauli_sum_to_ladder_monomials(hamiltonian, *, conserve_number: bool):
    """Expand ``sum_w c_w P_w`` into ``{(sites, ops): coefficient}`` over ``Sp, Sm, Sz`` (Z = 2 Sz)."""
    field = PH.hamiltonian_field(hamiltonian)
    monomials = {}
    for term in hamiltonian["body"]["subject"]["terms"]:
        coefficient = PH.parse_scalar(term["coefficient"], field).to_float()
        word = term["pauli_word"]
        expansions = [(1.0, (), ())]
        for site, symbol in enumerate(word):
            if symbol == "I":
                continue
            expansions = [(c * factor, sites + (site,), ops + (op,))
                          for c, sites, ops in expansions for factor, op in _LADDER_EXPANSION[symbol]]
        for c, sites, ops in expansions:
            key = (sites, ops)
            monomials[key] = monomials.get(key, 0.0) + coefficient * c
    monomials = {key: value for key, value in monomials.items() if abs(value) > 1e-13}
    if conserve_number:
        for (sites, ops), value in monomials.items():
            if ops.count("Sp") != ops.count("Sm"):
                raise RuntimeError("operator does not conserve the particle number: %r" % (ops,))
    return monomials


def run_dmrg(hamiltonian, *, scope=None, chi_values: Sequence[int] = (16, 32, 64), max_sweeps: int = 40):
    """TeNPy finite DMRG on the float image; returns ``[(chi, energy, sweeps, wall_seconds)]`` (untrusted).

    A U(1) sector is realized through ``Sz`` conservation, which fixes the number over ALL
    sites; a sector declared on a strict subset of sites is refused rather than approximated."""
    labels = hamiltonian["body"]["subject"]["site_labels"]
    sector = scope is not None and scope["kind"] == SDP.SCOPE_U1_SECTOR
    if sector and set(scope["number_operator"]["site_labels"]) != set(labels):
        raise RuntimeError("the DMRG side conserves the total number over all %d sites; a sector on %d sites "
                           "is not representable and is refused" % (len(labels), len(scope["number_operator"]["site_labels"])))
    try:
        from tenpy.models.model import CouplingMPOModel
        from tenpy.models.lattice import Chain
        from tenpy.networks.site import SpinHalfSite
        from tenpy.networks.mps import MPS
        from tenpy.algorithms import dmrg
        import tenpy
    except ImportError as exc:
        raise ComparisonDependencyMissing("TeNPy is not installed (pip install physics-tenpy)") from exc
    try:
        tenpy.tools.misc.setup_logging(to_stdout=None)
    except Exception:
        pass
    n = len(labels)
    monomials = pauli_sum_to_ladder_monomials(hamiltonian, conserve_number=sector)
    # The identity word is a constant energy offset; an MPO coupling needs sites, so it is
    # removed here and added back to every reported energy exactly.
    constant = monomials.pop(((), ()), 0.0)
    if abs(complex(constant).imag) > 1e-13:
        raise RuntimeError("identity coefficient is not real")
    constant = float(complex(constant).real)
    is_complex = any(abs(value.imag) > 1e-13 for value in monomials.values())

    class PauliSumModel(CouplingMPOModel):
        def init_sites(self, model_params):
            return SpinHalfSite(conserve="Sz" if sector else None)

        def init_lattice(self, model_params):
            return Chain(n, self.init_sites(model_params), bc="open", bc_MPS="finite")

        def init_terms(self, model_params):
            for (sites, ops), value in monomials.items():
                strength = value if is_complex else value.real
                if len(sites) == 1:
                    self.add_onsite_term(strength, sites[0], ops[0])
                else:
                    self.add_multi_coupling_term(strength, list(sites), list(ops), "Id")

    model = PauliSumModel({"L": n, "explicit_plus_hc": False, "sort_mpo_legs": False})
    if sector:
        number = scope["particle_number"]
        selected = [labels.index(label) for label in scope["number_operator"]["site_labels"]]
        occupied = set(selected[::2][:number]) if 2 * number <= len(selected) else set(selected[:number])
        if len(occupied) < number:
            occupied |= set(selected[1::2][:number - len(occupied)])
        state = ["down" if k in occupied else "up" for k in range(n)]      # occupied = Z eigenvalue -1 = down
    else:
        state = ["up"] * n
    psi = MPS.from_product_state(model.lat.mps_sites(), state, bc="finite", dtype=complex if is_complex else float)
    results = []
    for chi in chi_values:
        options = {"mixer": True, "max_E_err": 1e-10, "max_sweeps": max_sweeps, "min_sweeps": 4,
                   "trunc_params": {"chi_max": int(chi), "svd_min": 1e-12}, "combine": True}
        started = time.time()
        _progress("dmrg qubits=%d chi_max=%d start (%d/%d)" % (n, chi, len(results) + 1, len(chi_values)))
        engine = dmrg.TwoSiteDMRGEngine(psi, model, options)
        try:
            energy, psi = engine.run()
        except Exception as exc:
            _progress("dmrg chi_max=%d failed type=%s elapsed=%.1fs" % (
                chi, type(exc).__name__, time.time() - started))
            raise
        results.append({"chi_max": int(chi), "energy": float(energy) + constant, "sweeps": int(engine.sweeps),
                        "wall_seconds": time.time() - started, "trusted": False})
        _progress("dmrg chi_max=%d done energy=%.12g sweeps=%d elapsed=%.1fs" % (
            chi, results[-1]["energy"], engine.sweeps, results[-1]["wall_seconds"]))
    return results


# ---------------------------------------------------------------------------
# SOS side
# ---------------------------------------------------------------------------

def local_support_blocks(hamiltonian, max_support=2):
    """One Gram block per distinct term support of size <= max_support: all Pauli words on that support."""
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    supports = set()
    for term in hamiltonian["body"]["subject"]["terms"]:
        support = tuple(k for k, symbol in enumerate(term["pauli_word"]) if symbol != "I")
        if 0 < len(support) <= max_support:
            supports.add(support)
    blocks = []
    for support in sorted(supports):
        words = [PH.pauli_word(n, {})]
        from itertools import product
        for letters in product("IXYZ", repeat=len(support)):
            if all(letter == "I" for letter in letters):
                continue
            words.append(PH.pauli_word(n, {site: letter for site, letter in zip(support, letters) if letter != "I"}))
        blocks.append(words)
    return blocks


def x_parity_graded_gram_bases(site_count: int, pauli_weight_max: int) -> list[list[str]]:
    """Split a Pauli-weight basis by conjugation under global ``X`` parity.

    A word is even when it contains an even number of ``Y`` or ``Z`` letters.
    The two blocks are the exact character spaces of ``P = prod_i X_i``.
    """
    words = SDP.weight_bounded_gram_basis(site_count, pauli_weight_max)
    return [[word for word in words if sum(letter in "YZ" for letter in word) % 2 == parity]
            for parity in (0, 1)]


def require_x_parity_invariance(hamiltonian) -> None:
    """Refuse the Z2 reduction unless every nonzero Pauli term commutes with global X parity."""
    for term in hamiltonian["body"]["subject"]["terms"]:
        if sum(letter in "YZ" for letter in term["pauli_word"]) % 2:
            raise ValueError("Hamiltonian is not invariant under global X parity")


def require_su2_invariance(hamiltonian) -> None:
    """Check all three total-spin commutators, without assuming a ground spin."""
    field = PH.hamiltonian_field(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    operator = PH.hamiltonian_pauli_sum(hamiltonian)
    for symbol in "XYZ":
        generator = {PH.pauli_word(n, {i: symbol}): (field.one(), field.zero()) for i in range(n)}
        if PH.pauli_sum_commutator(operator, generator, field):
            raise ValueError("Hamiltonian does not have the required exact SU(2) invariance")


def fermion_linear_u1_gram_bases(site_count: int) -> list[list[str]]:
    """Degree-one CAR basis in Jordan--Wigner form, split by U(1) charge.

    The charged words are ``Z_0 ... Z_{j-1} c_j`` and their adjoints; the
    neutral block contains identity and every ``Z_j``.  Their Gram products
    span arbitrary quadratic hoppings and density-density terms without
    replacing the fermionic algebra by a local hard-core-boson algebra.
    """
    if type(site_count) is not int or site_count < 1:
        raise ValueError("fermion CAR basis requires a positive site count")
    identity = "I" * site_count
    minus, plus = [], []
    neutral = [identity]
    for site in range(site_count):
        prefix = "Z" * site
        suffix = "I" * (site_count - site - 1)
        minus.append(prefix + "-" + suffix)
        plus.append(prefix + "+" + suffix)
        neutral.append(PH.pauli_word(site_count, {site: "Z"}))
    return [sorted(minus), sorted(neutral), sorted(plus)]


def particle_quadratic_u1_gram_bases(site_count: int, *, fermionic: bool = False) -> list[list[str]]:
    """Fixed degree <= 2 particle SOS (D/Q/G), never a full-sector basis.

    Include I, all a_i and a_i^dagger, all n_i, and all distinct-mode
    quadratic products. The charges are -2,-1,0,1,2; the neutral block
    includes all hopping coherences, not just occupations. There are
    2 n^2+n+1 words independently of the selected particle number. For
    fermions, multiplying CAR operators leaves a JW Z string BETWEEN the
    two endpoints (an individual word's overall sign does not change its
    Gram span). Same-mode products lie in span{I,Z_i}.
    """
    from itertools import combinations, product
    if type(site_count) is not int or site_count < 1 or type(fermionic) is not bool:
        raise ValueError("particle quadratic basis requires a positive site count and Boolean algebra selector")
    words = {word for block in (fermion_linear_u1_gram_bases(site_count) if fermionic else
             SDP.u1_charge_graded_gram_bases(site_count, 1, tuple(range(site_count)))) for word in block}
    for first, second in combinations(range(site_count), 2):
        for left, right in product("+-", repeat=2):
            letters = ["I"] * site_count
            letters[first], letters[second] = left, right
            if fermionic:
                letters[first + 1:second] = ["Z"] * (second - first - 1)
            words.add("".join(letters))
    groups = {}
    for word in sorted(words):
        groups.setdefault(SDP.u1_charge(word), []).append(word)
    return [groups[charge] for charge in sorted(groups)]


def occupation_pair_gram_bases(site_count: int) -> list[list[str]]:
    """All two-site occupation projectors via independent neutral 4-word blocks.

    The span {I,Z_i,Z_j,Z_i Z_j} contains n_i n_j, n_i(1-n_j),
    (1-n_i)n_j and (1-n_i)(1-n_j). Since each is a projector,
    its positivity is an SOS consequence in these blocks. All pairs are
    included, including pairs with no Hamiltonian bond.
    """
    from itertools import combinations
    return [[PH.pauli_word(site_count, letters) for letters in
             ({}, {i: "Z"}, {j: "Z"}, {i: "Z", j: "Z"})]
            for i, j in combinations(range(site_count), 2)]


def particle_hopping_edges(hamiltonian, *, fermionic=False):
    """All nonzero physical hopping supports of a hopping/density Hamiltonian.

    The Pauli subject, not geometry annotations, decides the graph. For CAR,
    the exact JW string must fill the interval between the two X/Y endpoints;
    it is not interpreted as additional physical sites. Unsupported higher
    body terms fail closed. Torus multiplicities remain in H; duplicate
    supports describe one local Gram constraint, not a change to H.
    """
    PH.validate_hamiltonian(hamiltonian)
    if type(fermionic) is not bool:
        raise ValueError("hopping graph requires a Boolean algebra selector")
    edges = set()
    for term in hamiltonian["body"]["subject"]["terms"]:
        word = term["pauli_word"]
        endpoints = tuple(i for i, letter in enumerate(word) if letter in "XY")
        if not endpoints and word.count("Z") <= 2:
            continue
        if len(endpoints) != 2:
            raise ValueError("local particle levels require only hopping, density, and density-pair terms")
        i, j = endpoints
        if any(letter != ("Z" if fermionic and i < k < j else "I")
               for k, letter in enumerate(word) if k not in endpoints):
            raise ValueError("hopping term does not have the declared qubit/CAR string structure")
        edges.add(endpoints)
    return sorted(edges)


def bond_coherence_gram_bases(site_count, edges, *, fermionic=False):
    """Two independent four-word charge cones on every selected physical bond.

    Charge -1 uses {a_i, Z_j a_i, a_j, Z_i a_j}. It contains
    q_i=a_i(1-n_j), q_j=a_j(1-n_i), whose moment positivity couples hopping
    coherence to the probabilities P10 and P01. The adjoint charge +1 block
    is retained too: the sum of all eight diagonal squares is exactly 4 I
    per bond, so common-shift exact certificate repair remains applicable.
    No cross-products between different bonds are added.
    """
    if type(site_count) is not int or site_count < 1 or type(fermionic) is not bool:
        raise ValueError("bond coherence requires a positive site count and Boolean algebra selector")
    selected = set()
    for edge in edges:
        if (type(edge) not in (list, tuple) or len(edge) != 2
                or any(type(i) is not int or not 0 <= i < site_count for i in edge)
                or edge[0] == edge[1]):
            raise ValueError("bond coherence requires pairs of distinct valid sites")
        selected.add(tuple(sorted(edge)))
    blocks = []
    for first, second in sorted(selected):
        for charge in "-+":
            words = []
            for site, spectator in ((first, second), (second, first)):
                word = list(("Z" * site if fermionic else "I" * site)
                            + charge + "I" * (site_count-site-1))
                words.append("".join(word))
                # The spectator is distinct from the endpoint: Z either
                # adds to the JW prefix or cancels one of its Z factors.
                word[spectator] = "I" if word[spectator] == "Z" else "Z"
                words.append("".join(word))
            blocks.append(sorted(words))
    return blocks


def particle_coherence_edges(hamiltonian, *, fermionic=False, distance=1):
    """Every unordered pair at hopping-graph distance <= 1 or <= 2.

    Distance is an explicit finite hierarchy coordinate, not a sampled
    support cutoff. For fixed hopping degree this adds O(n) local cones as
    n grows, even when a small test torus happens to have diameter two.
    """
    if type(distance) is not int or distance not in (1, 2):
        raise ValueError("local coherence distance must be the declared level 1 or 2")
    edges = set(particle_hopping_edges(hamiltonian, fermionic=fermionic))
    if distance == 2:
        from itertools import combinations
        neighbors = [set() for _ in hamiltonian["body"]["subject"]["site_labels"]]
        for i,j in edges:
            neighbors[i].add(j)
            neighbors[j].add(i)
        edges |= {pair for adjacent in neighbors for pair in combinations(sorted(adjacent), 2)}
    return sorted(edges)


def star_coherence_gram_bases(hamiltonian, *, fermionic=False):
    """Couple ALL incident hopping bonds in one charge cone per center.

    At center j of degree d >= 2 the minus basis is
    {a_j} union {a_i, Z_j a_i, Z_i a_j : i adjacent to j}, of size 1+3d.
    Its adjoint is a separate plus block. Cross-products correlate different
    incident bonds and three physical sites, including with exact CAR signs.
    The two blocks' diagonal squares sum to (1+3d) I. Degree-zero centers add
    nothing; degree-one stars equal an already retained bond cone and are
    omitted as exact duplicates, not as a selected subset of correlations.
    At fixed hopping degree the new cone sizes are bounded and count is O(n).
    """
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    neighbors = [set() for _ in range(n)]
    for i, j in particle_hopping_edges(hamiltonian, fermionic=fermionic):
        neighbors[i].add(j)
        neighbors[j].add(i)
    blocks = []
    for center, adjacent in enumerate(neighbors):
        if len(adjacent) < 2:
            continue
        incident = bond_coherence_gram_bases(n, [(center,i) for i in sorted(adjacent)],
                                            fermionic=fermionic)
        blocks.extend(sorted({word for block in incident[charge::2] for word in block})
                      for charge in (0,1))
    return blocks


def shared_particle_gram_bases(hamiltonian, *, fermionic=False, density_degree=2):
    """Join quadratic, occupation and distance-two coherence spans by charge.

    Every old independent block embeds by a coordinate injection; summing
    its injected PSD Gram matrices proves inclusion, even for overlapping
    words. New cross-entries correlate different physical bonds. The basis
    depends on the hopping graph, not particle number or an ED state, and
    has O(n^2) words at fixed graph degree. CAR strings remain exact.
    At density_degree=2 on a diameter-two hard-core graph this equals
    Pauli weight <= 2. Higher declared density degrees additionally include
    EVERY Z product on supports up to that size in the shared neutral cone.
    These levels are nested and independent of particle number. They do not
    add all off-diagonal words of that degree or enumerate sector states.
    """
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    if type(density_degree) is not int or density_degree not in (2, 3, 4):
        raise ValueError("density_degree must be the declared hierarchy level 2, 3, or 4")
    bases = particle_quadratic_u1_gram_bases(n, fermionic=fermionic)
    bases += occupation_pair_gram_bases(n)
    bases += bond_coherence_gram_bases(n,
        particle_coherence_edges(hamiltonian, fermionic=fermionic, distance=2), fermionic=fermionic)
    if density_degree > 2:
        from itertools import combinations
        bases.append(["".join("Z" if i in support else "I" for i in range(n))
                      for degree in range(3, min(density_degree, n) + 1)
                      for support in combinations(range(n), degree)])
    groups = {}
    for word in sorted({w for block in bases for w in block}):
        groups.setdefault(SDP.u1_charge(word), []).append(word)
    return [groups[q] for q in sorted(groups)]


def connected_heisenberg_gram_bases(hamiltonian, *, plaquettes=False):
    """Shared weight-two span plus EVERY connected triple, optionally 4-cycles.

    Includes complete XYZ (equivalently Z/+/-) words on the selected supports.
    All equal-charge cross-products remain in one Gram cone, unlike the
    independent corner cones. A plaquette is any four-vertex support with a
    graph cycle through all four vertices, derived from exact nonzero H.
    Fixed support sizes 3/4, no complete-system algebra or spin assumption.
    """
    from itertools import combinations, product
    if type(plaquettes) is not bool:
        raise ValueError("plaquettes must be Boolean")
    require_su2_invariance(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    neighbors = [set() for _ in range(n)]
    for i, j in particle_hopping_edges(hamiltonian):
        neighbors[i].add(j)
        neighbors[j].add(i)
    supports = {tuple(sorted((j, i, k))) for j, adjacent in enumerate(neighbors)
                for i, k in combinations(sorted(adjacent), 2)}
    if plaquettes:
        # Each pair of opposite vertices and two common neighbors defines
        # a four-cycle. Set semantics remove repetitions, never select a subset.
        for i, j in combinations(range(n), 2):
            supports.update(tuple(sorted((i, j, a, b)))
                            for a, b in combinations(sorted(neighbors[i] & neighbors[j]), 2))
    words = {w for block in SDP.u1_charge_graded_gram_bases(n, min(2, n), tuple(range(n))) for w in block}
    for support in sorted(supports):
        for letters in product("Z+-", repeat=len(support)):
            word = ["I"] * n
            for site, letter in zip(support, letters):
                word[site] = letter
            words.add("".join(word))
    groups = {}
    for word in sorted(words):
        groups.setdefault(SDP.u1_charge(word), []).append(word)
    return [groups[q] for q in sorted(groups)]


def heisenberg_corner_gram_bases(hamiltonian):
    """Full local three-spin cones on every open two-bond wedge, not globally.

    Triangles are excluded because the triangle-augmented global basis
    already contains their full local operator span. Every other connected
    triple with exactly two hopping edges is included, without sampling.
    Fixed three-site cones preserve spin/translation structure without
    imposing SU(2)-averaged expectations on a fixed-Sz state.
    """
    from itertools import combinations, product
    require_su2_invariance(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    edges = set(particle_hopping_edges(hamiltonian))
    neighbors = [set() for _ in range(n)]
    for i, j in edges:
        neighbors[i].add(j)
        neighbors[j].add(i)
    supports = {tuple(sorted((center, first, second)))
                for center in range(n) for first, second in combinations(sorted(neighbors[center]), 2)
                if (first, second) not in edges}
    blocks = []
    for support in sorted(supports):
        groups = {}
        for letters in product("IZ+-", repeat=3):
            word = ["I"] * n
            for site, letter in zip(support, letters):
                word[site] = letter
            label = "".join(word)
            groups.setdefault(SDP.u1_charge(label), []).append(label)
        blocks.extend(sorted(groups[charge]) for charge in sorted(groups))
    return blocks


def heisenberg_optimality_probes(hamiltonian, *, number_sector=False):
    """All connected-triple scalar chiralities and nonidentity two-site bond probes.

    Chirality is spin-rotation invariant and odd under complex conjugation,
    so i[H,chirality] is a real scalar constraint not already forced to zero
    by conjugation averaging. Bond PSD probes have fixed local support two;
    their commutators depend only on incident interactions, not all sites.
    """
    from itertools import combinations, permutations, product
    require_su2_invariance(hamiltonian)
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    edges = particle_hopping_edges(hamiltonian)
    neighbors = [set() for _ in range(n)]
    for i, j in edges:
        neighbors[i].add(j); neighbors[j].add(i)
    triples = {tuple(sorted((j, i, k))) for j, adjacent in enumerate(neighbors)
               for i, k in combinations(sorted(adjacent), 2)}
    probes = []
    for support in sorted(triples):
        probe = {}
        for perm in permutations(range(3)):
            sign = (-1)**sum(perm[a] > perm[b] for a in range(3) for b in range(a+1, 3))
            probe[PH.pauli_word(n, dict(zip(support, ("XYZ"[a] for a in perm))))] = F(sign)
        probes.append(probe)
    # Identity gives an identically zero ground-expectation diagonal and is
    # not part of this PSD probe profile. The retained 15-dimensional span is
    # SU(2)-closed; stationarity is declared independently above.
    psd_bases = [sorted(PH.pauli_word(n, dict(zip((i, j), letters)))
                        for letters in product("IXYZ", repeat=2) if letters != ("I", "I")) for i, j in edges]
    if number_sector:
        psd_bases = []
        for i, j in edges:
            basis = []
            for a, b in (("I", "Z"), ("Z", "I"), ("Z", "Z"), ("+", "-"), ("-", "+")):
                word = ["I"]*n
                word[i], word[j] = a, b
                basis.append("".join(word))
            psd_bases.append(sorted(basis))
    return probes, psd_bases


def heisenberg_scalar_pair_ground_basis(site_count):
    """Ambient neutral words for every scalar spin-pair proposal probe.

    Numerical columns select ZZ+2(+-)+2(-+) for every unordered pair.
    The ordinary exact verifier retains all ambient coefficient equations.
    """
    from itertools import combinations
    words=[]
    for i,j in combinations(range(site_count),2):
        for a,b in (("Z","Z"),("+","-"),("-","+")):
            word=["I"]*site_count;word[i]=a;word[j]=b;words.append("".join(word))
    return sorted(words)


def heisenberg_scalar_pair_stationarity_probes(hamiltonian):
    """Expose every cross term of the complete conserved scalar-pair D face.

    For every scalar pair combination K commuting with H and every pair Q,
    A=i[K,Q] and B={K,Q} are Hermitian scalar probes. Their i[H,A/B] span
    both parts of D(K,Q). The complete commutant is found over exact QQ.
    Every nonzero probe is retained; these are exact eigenstate equalities.
    """
    from itertools import combinations
    import sdp_su2_reduction_candidate as SU2
    require_su2_invariance(hamiltonian)
    field=PH.hamiltonian_field(hamiltonian)
    n=len(hamiltonian["body"]["subject"]["site_labels"])
    probes=[]
    for k in SU2.scalar_pair_commutant(hamiltonian):
        for i,j in combinations(range(n),2):
            q={PH.pauli_word(n,{i:a,j:a}):(field.one(),field.zero()) for a in "XYZ"}
            kq=PH.pauli_sum_product(k,q,field)
            for probe in ({w:-2*im for w,(_,im) in kq.items() if im},
                          {w:2*re for w,(re,_) in kq.items() if re}):
                if probe:probes.append(probe)
    return probes


def heisenberg_scalar_plaquette_ground_bases(hamiltonian):
    """Full neutral ambient spans on EVERY four-cycle of the exact bond graph.

    The numerical proposal selects the complete 13 nonidentity SU(2) scalars
    in each 69-word ambient block. All ambient D equations remain in replay.
    """
    from itertools import combinations,product
    require_su2_invariance(hamiltonian)
    n=len(hamiltonian["body"]["subject"]["site_labels"])
    neighbors=[set() for _ in range(n)]
    for i,j in particle_hopping_edges(hamiltonian):
        neighbors[i].add(j);neighbors[j].add(i)
    supports={tuple(sorted((i,j,a,b))) for i,j in combinations(range(n),2)
              for a,b in combinations(sorted(neighbors[i]&neighbors[j]),2)}
    if not supports:
        raise ValueError("scalar-plaquette optimality requires a four-cycle")
    bases=[]
    for support in sorted(supports):
        words=[]
        for letters in product("IZ+-",repeat=4):
            if letters==("I",)*4 or letters.count("+")!=letters.count("-"):continue
            word=["I"]*n
            for i,a in zip(support,letters):word[i]=a
            words.append("".join(word))
        bases.append(sorted(words))
    return bases


def particle_optimality_probes(hamiltonian, *, fermionic=False, shared_density=False, local_hopping=False,
                              dressed_hopping=True):
    """Number-preserving density/hopping stationarity and bond-density PSD.

    Both Hermitian hopping quadratures retain the full JW string for CAR.
    The PSD probes are {Z_i,Z_j} on every actual hopping bond, or a single
    shared {Z_i: all i} span. Every bond matrix is a principal submatrix of
    the latter, whose cross-bond entries are retained. No charged probe or
    full occupation-sector basis is used for sector-ground optimality.
    Local hopping additionally includes the complete 19-word neutral span
    on every connected hopping triple for two-local hard-core Hamiltonians.
    """
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    if type(local_hopping) is not bool or type(dressed_hopping) is not bool:
        raise ValueError("local_hopping and dressed_hopping must be Boolean")
    if local_hopping and (fermionic or any(SDP.pauli_weight(t["pauli_word"])>2
                                          for t in hamiltonian["body"]["subject"]["terms"])):
        raise ValueError("local hopping D requires a two-local hard-core qubit Hamiltonian")
    probes = [{PH.pauli_word(n, {i: "Z"}): F(1)} for i in range(n)]
    bases = []
    for i, j in particle_hopping_edges(hamiltonian, fermionic=fermionic):
        middle = {k: "Z" for k in range(i+1, j)} if fermionic else {}
        probes.extend(({PH.pauli_word(n, middle | {i: "X", j: "X"}): F(1),
                        PH.pauli_word(n, middle | {i: "Y", j: "Y"}): F(1)},
                       {PH.pauli_word(n, middle | {i: "X", j: "Y"}): F(1),
                        PH.pauli_word(n, middle | {i: "Y", j: "X"}): F(-1)}))
        bases.append(sorted(PH.pauli_word(n, {site: "Z"}) for site in (i, j)))
    if shared_density or local_hopping:
        bases = [sorted(PH.pauli_word(n, {i: "Z"}) for i in range(n))]
    if local_hopping:
        # Complete neutral three-site spans, on EVERY connected hopping
        # triple. A nonzero commutator with two-local H adds at most one
        # external site, so every D entry has support at most four. This is
        # inside the full weight-two ordinary Gram-product span; a global
        # hopping D block would instead introduce unsupported degree five.
        from itertools import combinations,product
        edges=set(particle_hopping_edges(hamiltonian))
        triples=[s for s in combinations(range(n),3)
                 if sum(pair in edges for pair in combinations(s,2))>=2]
        for sites in triples:
            words=[]
            for letters in product("IZ+-",repeat=3):
                if letters==("I","I","I") or letters.count("+")!=letters.count("-"):continue
                if not dressed_hopping and not (
                        (letters.count("Z")==1 and letters.count("+")==0) or
                        (letters.count("Z")==0 and letters.count("+")==1)):
                    continue
                word=["I"]*n
                for site,letter in zip(sites,letters):word[site]=letter
                words.append("".join(word))
            bases.append(sorted(words))
    return probes, bases


INTERIOR_POINT_MAX_WORDS = 70          # Clarabel above this largest-block size is too slow; SCS takes over
INTERIOR_POINT_MAX_CONE_ENTRIES = 20_000   # ... or above this total embedded cone size (sum over blocks of (2n)^2)


def triangle_augmented_u1_gram_bases(hamiltonian):
    """All weight <= 2 words, plus all weight-three words on every bond triangle.

    Triangle selection uses the exact two-site term support graph, not model
    annotations, ED or a chosen subset of triangles. The span is charge-closed
    and includes the old weight-two span. Cross-products are NOT dropped.
    """
    from itertools import combinations, product
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    edges = {tuple(i for i, letter in enumerate(term["pauli_word"]) if letter != "I")
             for term in hamiltonian["body"]["subject"]["terms"]}
    triangles = [sites for sites in combinations(range(n), 3)
                 if all(pair in edges for pair in combinations(sites, 2))]
    words = {word for block in SDP.u1_charge_graded_gram_bases(n, min(2, n), tuple(range(n))) for word in block}
    for sites in triangles:
        for letters in product("Z+-", repeat=3):
            word = ["I"] * n
            for site, letter in zip(sites, letters):
                word[site] = letter
            words.add("".join(word))
    groups = {}
    for word in sorted(words):
        groups.setdefault(SDP.u1_charge(word), []).append(word)
    return [groups[charge] for charge in sorted(groups)]


def adjacent_support_union_blocks(hamiltonian):
    """One Gram block per pair of two-site term supports sharing a site: all Pauli words on the union.

    These three-site blocks are the smallest ones that can express that two bonds compete for
    one site (the Anderson-cluster level of the relaxation); two-site blocks cannot.
    """
    from itertools import product
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    supports = set()
    for term in hamiltonian["body"]["subject"]["terms"]:
        support = tuple(k for k, symbol in enumerate(term["pauli_word"]) if symbol != "I")
        if len(support) == 2:
            supports.add(support)
    unions = set()
    supports = sorted(supports)
    for first in supports:
        for second in supports:
            if first < second and set(first) & set(second):
                unions.add(tuple(sorted(set(first) | set(second))))
    blocks = []
    for union in sorted(unions):
        words = [PH.pauli_word(n, {})]
        for letters in product("IXYZ", repeat=len(union)):
            if all(letter == "I" for letter in letters):
                continue
            words.append(PH.pauli_word(n, {site: letter for site, letter in zip(union, letters) if letter != "I"}))
        blocks.append(words)
    return blocks


_NUMERICAL_PROPOSAL_KEYS = ("objective", "gram_real_parts", "gram_imaginary_parts", "multipliers",
    "solver", "solver_status", "solver_iterations", "native_residuals", "controls")


def _check_complete_numerical_proposal(problem, proposal):
    def finite(value):
        return type(value) in (int,float) and math.isfinite(value)
    if not finite(proposal["objective"]):
        raise ValueError("numerical candidate objective must be finite")
    blocks=problem["body"]["gram_blocks"]
    for key in ("gram_real_parts","gram_imaginary_parts"):
        matrices=proposal[key]
        if type(matrices) is not list or len(matrices)!=len(blocks):
            raise ValueError("numerical candidate must contain every Gram block")
        for matrix,block in zip(matrices,blocks):
            n=len(block["basis_words"])
            if type(matrix) is not list or len(matrix)!=n or any(
                    type(row) is not list or len(row)!=n or not all(map(finite,row)) for row in matrix):
                raise ValueError("numerical candidate must contain every finite Gram coordinate")
    multipliers=proposal["multipliers"]
    if (type(multipliers) is not list or len(multipliers)!=len(problem["body"]["constraint_operators"])
            or not all(map(finite,multipliers))):
        raise ValueError("numerical candidate must contain every finite multiplier")


def retain_numerical_candidate(hamiltonian, problem, proposal, requested_scope, directory):
    """Retain a complete solver return before repair; this is untrusted input."""
    _check_complete_numerical_proposal(problem,proposal)
    SDP.validate_energy_scope(requested_scope,hamiltonian)
    document={"hamiltonian":hamiltonian,"problem":problem,"requested_scope":requested_scope,
              "proposal":{key:proposal[key] for key in _NUMERICAL_PROPOSAL_KEYS}}
    data=json.dumps(document,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    path=directory/"numerical_candidate.json"
    if path.exists():raise FileExistsError("a complete numerical candidate is immutable")
    temporary=path.with_suffix(".json.tmp")
    with temporary.open("xb") as stream:
        stream.write(data)
    if temporary.read_bytes()!=data:
        raise RuntimeError("numerical candidate byte readback mismatch")
    path.hardlink_to(temporary)
    temporary.unlink()
    return {"path":path.name,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
            "problem_id":problem["problem_id"],"semantic_role":"untrusted-complete-numerical-proposal"}


def load_numerical_candidate(path, *, progress=None):
    """Reopen complete input and revalidate its full original problem from scratch.

    The returned floating Gram and multiplier values have no certificate
    authority. A consumer must repeat all exact rounding, repair and replay.
    No solver iteration, partial Gram, or verifier state is a resume input.
    """
    document=json.loads(Path(path).read_bytes())
    if (type(document) is not dict or set(document)!={"hamiltonian","problem","requested_scope","proposal"}
            or type(document["proposal"]) is not dict or set(document["proposal"])!=set(_NUMERICAL_PROPOSAL_KEYS)):
        raise ValueError("invalid complete numerical candidate fields")
    h,p,q=document["hamiltonian"],document["problem"],document["proposal"]
    SDP.validate_sdp_problem(p,h,progress=progress)
    SDP.validate_energy_scope(document["requested_scope"],h)
    if not SDP.scope_invariance_replayed(document["requested_scope"],h):
        raise ValueError("requested numerical candidate scope is not invariant")
    _check_complete_numerical_proposal(p,q)
    return document


def lift_global_proposal_scope(hamiltonian, problem, proposal, scope, *, sparse_multipliers=False, progress=None):
    """Inject a complete global proposal and retain every stationarity multiplier."""
    if problem["body"]["energy_scope"]!=SDP.global_scope():
        raise ValueError("original-sector injection requires a global proposal")
    global_constraints=problem["body"]["constraint_operators"]
    if any(row["role"]!=SDP.STATIONARITY_ROLE for row in global_constraints):
        raise ValueError("global proposal lift supports only explicitly retained stationarity multipliers")
    ordinary_count=SDP.ordinary_gram_block_count(problem)
    all_blocks=problem["body"]["gram_blocks"]
    lifted=SDP.compile_sdp_problem(hamiltonian,energy_scope=scope,
        gram_bases=[b["basis_words"] for b in all_blocks[:ordinary_count]],
        ground_state_psd_bases=[b["basis_words"] for b in all_blocks[ordinary_count:]],
        stationarity_probes=SDP.problem_stationarity_probes(problem),
        u1_charge_graded=True,sparse_multipliers=sparse_multipliers,progress=progress)
    sector_count=len(SDP.scope_constraint_operators(scope,hamiltonian))
    if lifted["body"]["constraint_operators"][sector_count:]!=global_constraints:
        raise RuntimeError("original-sector lift changed a retained stationarity operator")
    return lifted,dict(proposal,multipliers=[0.]*sector_count+proposal["multipliers"])


def select_sos_method(hamiltonian, *, scope=None, operator_algebra="auto", translation_shape=None,
                      max_particle_dimension=256, max_pauli_words=4 ** 9, max_basis_words=512):
    """Choose a measured structural route before allocating its complete basis.

    Limits choose a method; they never truncate its mathematical denominator.
    Model names, reference energies, and candidate phases are not consulted.
    """
    PH.validate_hamiltonian(hamiltonian)
    scope = SDP.global_scope() if scope is None else scope
    SDP.validate_energy_scope(scope, hamiltonian)
    if not SDP.scope_invariance_replayed(scope, hamiltonian):
        raise ValueError("requested energy scope is not invariant")
    if operator_algebra == "auto":
        operator_algebra = ("fermion" if hamiltonian["body"]["model_profile"]["geometry"].get("kind") == "jordan-wigner-image" else "qubit")
    if operator_algebra not in ("qubit", "fermion"):
        raise ValueError("operator_algebra must be qubit or fermion")
    limits = dict(max_particle_dimension=max_particle_dimension,
                  max_pauli_words=max_pauli_words, max_basis_words=max_basis_words)
    if any(type(v) is not int or v < 1 for v in limits.values()):
        raise ValueError("method-selection resource limits must be positive integers")
    n = len(hamiltonian["body"]["subject"]["site_labels"])
    labels = hamiltonian["body"]["subject"]["site_labels"]
    field = PH.hamiltonian_field(hamiltonian)
    all_number = scope["kind"] == SDP.SCOPE_U1_SECTOR and scope["number_operator"]["site_labels"] == labels
    dimension = math.comb(n, scope["particle_number"]) if all_number else None
    words = [t["pauli_word"] for t in hamiltonian["body"]["subject"]["terms"]]
    geometry = hamiltonian["body"]["model_profile"]["geometry"]
    if operator_algebra == "fermion":
        geometry = geometry.get("source_geometry", geometry)
    explicit_translation = translation_shape is not None
    rejected = []
    if translation_shape is None and hamiltonian["body"]["model_profile"]["boundary"] == "periodic":
        lx, ly = geometry.get("Lx"), geometry.get("Ly")
        if type(lx) is int and type(ly) is int and lx > 0 and ly > 0 and n % (lx * ly) == 0:
            translation_shape = (lx, ly, n // (lx * ly))
    if translation_shape is not None:
        if (type(translation_shape) not in (tuple, list) or len(translation_shape) not in (2, 3)
                or any(type(v) is not int or v < 1 for v in translation_shape)
                or math.prod(translation_shape) != n):
            raise ValueError("translation shape must match every site")
        lx, ly = translation_shape[:2]
        cell = translation_shape[2] if len(translation_shape) == 3 else 1
        coefficients = {t["pauli_word"]: PH.parse_scalar(t["coefficient"], field)
                        for t in hamiltonian["body"]["subject"]["terms"]}
        counted = ({labels.index(label) for label in scope["number_operator"]["site_labels"]}
                   if scope["kind"] == SDP.SCOPE_U1_SECTOR else set())
        for dx, dy in ((1 % lx, 0), (0, 1 % ly)):
            permutation = [cell * ((x + dx) % lx + lx * ((y + dy) % ly)) + a
                           for y in range(ly) for x in range(lx) for a in range(cell)]
            transformed = {image: sign * value for word, value in coefficients.items()
                           for sign, image in [NB.lattice_word_permutation(word, permutation,
                                                   fermionic=operator_algebra == "fermion")]}
            if transformed != coefficients or {permutation[i] for i in counted} != counted:
                if explicit_translation:
                    raise ValueError("explicit translations do not preserve the exact Hamiltonian and scope")
                rejected.append({"route": "inferred-translation", "reason": "geometry translations do not preserve exact terms and scope"})
                translation_shape = None
                break
    # An absent lattice action means identity translation, never an assumed symmetry.
    shape = tuple(translation_shape) if translation_shape is not None else (1, 1, n)
    def selected(level, reason, controls=None):
        return {"policy": "structural-sos-selection-v1", "level": level, "reason": reason,
                "site_count": n, "operator_algebra": operator_algebra, "complete_particle_dimension": dimension,
                "complete_pauli_word_count": 4 ** n, "limits": limits,
                "declined_routes": rejected, "controls": controls or {}}
    if operator_algebra == "qubit" and 4 ** n <= max_pauli_words and not field.depth and all(w.count("Y") % 2 == 0 for w in words):
        try:
            require_su2_invariance(hamiltonian)
            # The complete verifier checks every signed-axis map and translation.
            # Open graphs use identity translations unless an action is explicit.
            if hamiltonian["body"]["model_profile"]["boundary"] != "periodic" and translation_shape is None:
                shape = (1, 1, n)
            SDP.compile_krylov_sos_problem(hamiltonian, shape, energy_scope=scope)
        except (ValueError, SDP.SDPGroundEnergyRejected) as exc:
            rejected.append({"route": "krylov", "reason": str(exc)})
        else:
            return selected("sdp-krylov-sos-multiplier", "small rational spin-invariant complete spectral algebra",
                            {"translation_shape": shape, "solver_tolerance": 1e-6})
    if operator_algebra == "qubit" and all_number and 2 <= scope["particle_number"] < n and dimension <= max_particle_dimension:
        try:
            SDP.compile_particle_sos_problem(hamiltonian, energy_scope=scope)
        except SDP.SDPGroundEnergyRejected as exc:
            rejected.append({"route": "complete-particle", "reason": str(exc)})
        else:
            return selected("sdp-complete-particle-sos", "complete fixed-number Gram fits the resource budget",
                            {"solver_tolerance": 1e-6})
    if all(PH.multiply_pauli_words(a, b)[0][1] == 0 for i, a in enumerate(words) for b in words[i+1:]):
        return selected("termwise", "commuting terms; lower-bound tightness still requires comparison")
    if operator_algebra == "fermion" and all_number:
        quadratic_words = 2 * n * n + n + 1
        degree = 2 if quadratic_words <= max_basis_words else 1
        if 3 * n + 1 + math.comb(n, 2) > max_basis_words:
            return selected("termwise", "linear CAR basis exceeds resource budget; explicit termwise lower bound")
        controls = {"translation_algebra": "fermion", "solver_tolerance": 1e-8,
                    "denominator_limit": 10 ** 9, "solver_max_iterations": 30000}
        if translation_shape is not None:
            controls["translation_shape"] = tuple(translation_shape)
        if degree == 2:
            controls["sparse_multipliers"] = True
            if n > 8:
                controls["solver"] = "SCS"
        return selected("sdp-u1-car-degree-2" if degree == 2 else "sdp-u1-car-occupation-pairs",
                        "CAR-informed fixed-degree hierarchy within the declared basis budget", controls)
    weight = min(n, 2 if 1 + 3 * n + 9 * math.comb(n, 2) <= max_basis_words else 1)
    if 1 + 3 * n > max_basis_words:
        return selected("termwise", "weight-one global basis exceeds resource budget; explicit termwise lower bound")
    controls = {"solver_tolerance": 1e-8, "denominator_limit": 10 ** 9}
    if all_number:
        return selected("sdp-u1-localized-weight-%d" % weight, "number-localized Pauli hierarchy within basis budget", controls)
    try:
        require_x_parity_invariance(hamiltonian)
    except ValueError:
        level = "sdp-weight-%d" % weight
    else:
        level = "sdp-z2-x-parity-weight-%d" % weight
    return selected(level, "Pauli hierarchy with verified parity where applicable", controls)


def run_sos(hamiltonian, *, scope=None, levels: Sequence[str] = ("auto",), denominator_limit=None,
            solver=None, real_gram=None, solver_tolerance=None, solver_max_iterations=50_000, solver_progress=False,
            translation_shape=None, translation_algebra="auto", sparse_multipliers=False, real_momentum_irreps=False,
            sector_diagonal_repair=False, proposal_directory: Path | None = None, method_budget=None, solver_threads=None):
    """Exact certified bounds per requested level; unreplayed SDP objectives are reported separately.

    Every entry retains the exact problem, certificate, and receipt under ``exact`` (the
    reopenable evidence; the floats are summaries).  ``solver=None`` selects Clarabel for small
    bases and SCS for larger ones; the choice is an operational control and never affects what
    the exact replayer accepts."""
    if tuple(levels) == ("auto",):
        selection = select_sos_method(hamiltonian, scope=scope, operator_algebra=translation_algebra,
                                     translation_shape=translation_shape, **(method_budget or {}))
        controls = dict(selection["controls"])
        if solver_threads is not None:
            controls["solver_threads"] = solver_threads
        for key, value in (("denominator_limit", denominator_limit), ("solver", solver),
                           ("real_gram", real_gram), ("solver_tolerance", solver_tolerance)):
            if value is not None:
                controls[key] = value
        if solver_max_iterations != 50_000:
            controls["solver_max_iterations"] = solver_max_iterations
        for key, value in (("sparse_multipliers", sparse_multipliers),
                           ("real_momentum_irreps", real_momentum_irreps),
                           ("sector_diagonal_repair", sector_diagonal_repair)):
            if value:
                controls[key] = value
        entries = run_sos(hamiltonian, scope=scope, levels=[selection["level"]],
                          solver_progress=solver_progress, proposal_directory=proposal_directory, **controls)
        for entry in entries:
            entry["selection"] = selection
        return entries
    if "auto" in levels:
        raise ValueError("auto must be the sole requested level")
    if translation_algebra == "auto":
        translation_algebra = "qubit"
    denominator_limit = 10 ** 6 if denominator_limit is None else denominator_limit
    out = []
    scalar_levels=("sdp-su2-weight-3-scalar-optimality","sdp-su2-weight-3-plaquette-optimality",
                   "sdp-su2-weight-3-stationary-optimality")
    for level in levels:
        number_kernel_level=level=="sdp-u1-shared-hopping-number-kernel-optimality"
        if sparse_multipliers and level not in (
                "sdp-u1-shared-particle", "sdp-u1-car-shared-particle",
                "sdp-u1-shared-particle-density-3", "sdp-u1-shared-particle-density-4",
                "sdp-u1-car-shared-particle-density-3", "sdp-u1-car-shared-particle-density-4",
                "sdp-u1-shared-particle-optimality", "sdp-u1-car-shared-particle-optimality",
                "sdp-u1-shared-hopping-optimality", "sdp-u1-shared-bare-hopping-optimality", "sdp-u1-shared-hopping-number-kernel-optimality",
                "sdp-u1-connected-triples", "sdp-u1-connected-plaquettes",
                "sdp-su2-connected-triples", "sdp-su2-connected-plaquettes", "sdp-su2-weight-3", "sdp-su2-weight-3-scalar-optimality", "sdp-su2-weight-3-plaquette-optimality",
                "sdp-su2-weight-3-stationary-optimality",
                "sdp-u1-particle-degree-2", "sdp-u1-car-degree-2"):
            raise ValueError("sparse multiplier encoding is exposed for shared/connected and quadratic levels")
        su2_level = level.startswith("sdp-su2-")
        joint_su2 = level in scalar_levels or level in ("sdp-su2-connected-triples", "sdp-su2-connected-plaquettes", "sdp-su2-weight-3")
        # The triangle level has real ladder words and Z-only localizers.
        # Auto-reduce only if H is real too; the backend checks all three.
        use_real_gram = (level in ("sdp-u1-triangle-weight-3", "sdp-u1-triangle-corners", "sdp-u1-triangle-optimality",
                                  "sdp-u1-connected-triples", "sdp-u1-connected-plaquettes") and
                         all(term["pauli_word"].count("Y") % 2 == 0
                             for term in hamiltonian["body"]["subject"]["terms"])) if real_gram is None else real_gram
        if su2_level:
            use_real_gram = False
        started = time.time()
        entry = {"level": level, "certified": False, "lower_bound": None, "numerical_objective": None,
                 "basis_word_count": None, "wall_seconds": None, "note": None, "exact": None}
        try:
            if su2_level and real_gram:
                raise ValueError("SU(2) levels do not yet combine with the separate real-Gram reduction")
            if level=="sdp-krylov-sos-multiplier":
                if solver is not None or real_gram or real_momentum_irreps or sector_diagonal_repair or translation_algebra!="qubit":
                    raise ValueError("Krylov SOS uses its exact spectral-algebra controls, without numerical Gram controls")
                problem=SDP.compile_krylov_sos_problem(hamiltonian,translation_shape,energy_scope=scope)
                system=SDP.krylov_pauli_jordan_system(hamiltonian,translation_shape,progress=_progress)
                diagonal,lower,bound,diagnostics=NB.krylov_sos_multiplier_proposal(system,
                    target_width=F(str(solver_tolerance)) if solver_tolerance is not None else F(1,10**6),progress=_progress)
                certificate=SDP.build_krylov_sos_certificate(hamiltonian,problem,system["scale"],diagonal,lower,bound)
                del system
                _progress("Krylov SOS candidate complete; fresh complete replay start")
                receipt=SDP.verify_krylov_sos_certificate(hamiltonian,problem,certificate,progress=_progress)
                entry["method_kind"]="exact-spectral-algebra-with-positive-SOS-multiplier"
                entry["krylov_diagnostics"]=diagnostics
                entry["exact"]={"problem":problem,"certificate":certificate,"receipt":receipt}
                entry["basis_word_count"]=diagnostics["retained_operator_dimension"]
                if receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER:
                    entry.update(certified=True,lower_bound=float(bound))
                else:entry["note"]="exact Krylov SOS replay rejected: "+str(receipt["body"]["rejection_reason"])
                _progress("Krylov SOS full replay done status=%s" % receipt["body"]["status"])
            elif level=="sdp-complete-particle-sos":
                if solver is not None or real_gram or real_momentum_irreps or sector_diagonal_repair or translation_algebra!="qubit" or translation_shape is not None:
                    raise ValueError("complete particle SOS uses its full fixed-number Gram, without numerical SDP or symmetry controls")
                problem=SDP.compile_particle_sos_problem(hamiltonian,energy_scope=scope)
                bound,diagnostics=NB.complete_particle_sos_proposal(hamiltonian,energy_scope=scope,
                    target_width=F(str(solver_tolerance)) if solver_tolerance is not None else F(1,10**6),progress=_progress)
                certificate=SDP.build_particle_sos_certificate(hamiltonian,problem,bound,progress=_progress)
                _progress("complete particle SOS candidate assembled; fresh exact replay start")
                receipt=SDP.verify_particle_sos_certificate(hamiltonian,problem,certificate,progress=_progress)
                entry["method_kind"]="complete-fixed-particle-SOS-equivalent-to-full-sector"
                entry["particle_sos_diagnostics"]=diagnostics
                entry["basis_word_count"]=diagnostics["basis_word_count"]
                entry["exact"]={"problem":problem,"certificate":certificate,"receipt":receipt}
                if receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER:
                    entry.update(certified=True,lower_bound=float(bound))
                else:entry["note"]="complete particle SOS replay rejected: "+str(receipt["body"]["rejection_reason"])
                _progress("complete particle SOS full replay done status=%s" % receipt["body"]["status"])
            elif level == "termwise":
                problem = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope)
                best = None
                multipliers_grid = ([[F(v)] for v in ("-4", "-2", "-1", "-1/2", "0", "1/2", "1", "2", "4")]
                                    if problem["body"]["constraint_operators"] else [[]])
                _progress("sos level=termwise multipliers=%d start" % len(multipliers_grid))
                for ordinal, multipliers in enumerate(multipliers_grid, 1):
                    _, certificate = SDP.build_termwise_certificate(hamiltonian, problem, multipliers=multipliers)
                    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
                    if receipt["body"]["status"] != SDP.STATUS_CERTIFIED_LOWER:
                        raise RuntimeError(receipt["body"]["rejection_reason"])
                    value = PH.parse_scalar(receipt["body"]["lower_bound"], PH.hamiltonian_field(hamiltonian))
                    if best is None or value > best:
                        best = value
                        entry["exact"] = {"problem": problem, "certificate": certificate, "receipt": receipt}
                    _progress("sos level=termwise multiplier %d/%d replayed bound=%.12g" % (ordinal, len(multipliers_grid), value.to_float()))
                entry.update(certified=True, lower_bound=best.to_float(),
                             basis_word_count=problem["body"]["basis_policy"]["basis_word_count"])
            else:
                if not NB.solver_available():
                    raise ComparisonDependencyMissing("cvxpy with Clarabel or SCS is not installed (requirements-sdp-solver.txt)")
                compile_started = time.time()
                _progress("sos level=%s compile start" % level)
                if level in ("sdp-u1-bond-coherence", "sdp-u1-car-bond-coherence",
                             "sdp-u1-path-coherence", "sdp-u1-car-path-coherence",
                             "sdp-u1-star-coherence", "sdp-u1-car-star-coherence", "sdp-u1-triangle-corners",
                             "sdp-u1-star-optimality", "sdp-u1-car-star-optimality", "sdp-u1-triangle-optimality",
                             "sdp-u1-connected-triples", "sdp-u1-connected-plaquettes",
                             "sdp-u1-shared-particle", "sdp-u1-car-shared-particle",
                             "sdp-u1-shared-particle-density-3", "sdp-u1-shared-particle-density-4",
                             "sdp-u1-car-shared-particle-density-3", "sdp-u1-car-shared-particle-density-4",
                             "sdp-u1-shared-particle-optimality", "sdp-u1-car-shared-particle-optimality",
                             "sdp-u1-shared-hopping-optimality", "sdp-u1-shared-bare-hopping-optimality", "sdp-u1-shared-hopping-number-kernel-optimality"):
                    checked_scope = scope if scope is not None else SDP.global_scope()
                    SDP.validate_energy_scope(checked_scope, hamiltonian)
                    if (checked_scope["kind"] != SDP.SCOPE_U1_SECTOR or
                            checked_scope["number_operator"]["site_labels"] !=
                            hamiltonian["body"]["subject"]["site_labels"]):
                        raise ValueError("local charge-enrichment levels require the full counted-site U(1) scope")
                if joint_su2:
                    require_su2_invariance(hamiltonian)
                    n=len(hamiltonian["body"]["subject"]["site_labels"])
                    if level in scalar_levels and any(
                            SDP.pauli_weight(t["pauli_word"])>2 for t in hamiltonian["body"]["subject"]["terms"]):
                        raise ValueError("scalar-pair optimality profile requires two-local H")
                    bases=(SDP.u1_charge_graded_gram_bases(n,3,tuple(range(n))) if level in scalar_levels or level=="sdp-su2-weight-3" else
                           connected_heisenberg_gram_bases(hamiltonian,plaquettes=level.endswith("plaquettes")))
                    problem=SDP.compile_sdp_problem(hamiltonian,energy_scope=SDP.global_scope(),
                        gram_bases=bases,u1_charge_graded=True,sparse_multipliers=sparse_multipliers,
                        stationarity_probes=(heisenberg_scalar_pair_stationarity_probes(hamiltonian)
                            if level=="sdp-su2-weight-3-stationary-optimality" else ()),
                        ground_state_psd_bases=([heisenberg_scalar_pair_ground_basis(n)]+
                            (heisenberg_scalar_plaquette_ground_bases(hamiltonian) if level in (
                                "sdp-su2-weight-3-plaquette-optimality","sdp-su2-weight-3-stationary-optimality") else [])
                            if level in scalar_levels else ()),progress=_progress)
                elif level in ("sdp-su2-triangle", "sdp-su2-triangle-stationary", "sdp-su2-triangle-optimality"):
                    require_su2_invariance(hamiltonian)
                    words = sorted({p for block in triangle_augmented_u1_gram_bases(hamiltonian) for w in block
                                    for p in SDP.gram_basis_operator(w, PH.RATIONAL_FIELD, charge_graded=True)})
                    probes, psd_bases = heisenberg_optimality_probes(hamiltonian)
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=SDP.global_scope(), gram_bases=[words],
                        stationarity_probes=probes if level != "sdp-su2-triangle" else (),
                        ground_state_psd_bases=psd_bases if level.endswith("optimality") else (), progress=_progress)
                elif level in ("sdp-u1-shared-particle", "sdp-u1-car-shared-particle",
                               "sdp-u1-shared-particle-density-3", "sdp-u1-shared-particle-density-4",
                               "sdp-u1-car-shared-particle-density-3", "sdp-u1-car-shared-particle-density-4",
                               "sdp-u1-shared-particle-optimality", "sdp-u1-car-shared-particle-optimality",
                               "sdp-u1-shared-hopping-optimality", "sdp-u1-shared-bare-hopping-optimality", "sdp-u1-shared-hopping-number-kernel-optimality"):
                    fermionic = "car" in level
                    density_degree = int(level.rsplit("-", 1)[1]) if "-density-" in level else 2
                    if level in ("sdp-u1-shared-hopping-optimality", "sdp-u1-shared-bare-hopping-optimality", "sdp-u1-shared-hopping-number-kernel-optimality"):
                        n=len(hamiltonian["body"]["subject"]["site_labels"])
                        bases=SDP.u1_charge_graded_gram_bases(n,min(2,n),tuple(range(n)))
                    else:
                        bases = shared_particle_gram_bases(hamiltonian, fermionic=fermionic,
                                                           density_degree=density_degree)
                    _progress("shared particle correlations: charge_blocks=%d words=%d" % (len(bases),sum(map(len,bases))))
                    probes, psd_bases = (particle_optimality_probes(hamiltonian,fermionic=fermionic,shared_density=True,
                                          local_hopping=level in ("sdp-u1-shared-hopping-optimality", "sdp-u1-shared-bare-hopping-optimality", "sdp-u1-shared-hopping-number-kernel-optimality"),
                                          dressed_hopping=level!="sdp-u1-shared-bare-hopping-optimality")
                                        if level.endswith("optimality") else ((),()))
                    if psd_bases:
                        _progress("shared density optimality: blocks=%d number_preserving_probes=%d stationarity_probes=%d" %
                                  (len(psd_bases),sum(map(len,psd_bases)),len(probes)))
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope, gram_bases=bases,
                        u1_charge_graded=True, number_localizing=not number_kernel_level,
                        number_hopping_localizing=(None if number_kernel_level else
                            "jordan-wigner-fermion" if fermionic else "hard-core-boson"),
                        number_neutral_degree=min(3,n) if number_kernel_level else None,
                        stationarity_probes=probes,ground_state_psd_bases=psd_bases,
                        sparse_multipliers=sparse_multipliers, progress=_progress)
                elif level in ("sdp-u1-connected-triples", "sdp-u1-connected-plaquettes"):
                    bases = connected_heisenberg_gram_bases(hamiltonian, plaquettes=level.endswith("plaquettes"))
                    _progress("shared spin correlations: charge_blocks=%d words=%d" % (len(bases),sum(map(len,bases))))
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope, gram_bases=bases,
                        u1_charge_graded=True, number_localizing=True,
                        sparse_multipliers=sparse_multipliers, progress=_progress)
                elif level in ("sdp-u1-particle-degree-2", "sdp-u1-car-degree-2"):
                    n = len(hamiltonian["body"]["subject"]["site_labels"])
                    fermionic = level == "sdp-u1-car-degree-2"
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        gram_bases=particle_quadratic_u1_gram_bases(n, fermionic=fermionic),
                        u1_charge_graded=True, number_localizing=True,
                        number_hopping_localizing="jordan-wigner-fermion" if fermionic else "hard-core-boson",
                        sparse_multipliers=sparse_multipliers, progress=_progress)
                elif level in ("sdp-u1-triangle-weight-3", "sdp-u1-triangle-corners", "sdp-u1-triangle-optimality"):
                    bases = triangle_augmented_u1_gram_bases(hamiltonian)
                    if level == "sdp-u1-triangle-corners":
                        local = heisenberg_corner_gram_bases(hamiltonian)
                        _progress("local enrichment: corner triples=%d charge_blocks=%d largest_local_block=%d" %
                                  (len(local)//7, len(local), max(map(len, local), default=0)))
                        bases += local
                    probes, psd_bases = (heisenberg_optimality_probes(hamiltonian,number_sector=True)
                                         if level.endswith("optimality") else ((), ()))
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        gram_bases=bases,
                        u1_charge_graded=True, number_localizing=True,
                        stationarity_probes=probes, ground_state_psd_bases=psd_bases, progress=_progress)
                elif level in ("sdp-u1-occupation-pairs", "sdp-u1-car-occupation-pairs",
                               "sdp-u1-bond-coherence", "sdp-u1-car-bond-coherence",
                               "sdp-u1-path-coherence", "sdp-u1-car-path-coherence",
                               "sdp-u1-star-coherence", "sdp-u1-car-star-coherence",
                               "sdp-u1-star-optimality", "sdp-u1-car-star-optimality"):
                    n = len(hamiltonian["body"]["subject"]["site_labels"])
                    fermionic = "car" in level
                    bases = (fermion_linear_u1_gram_bases(n) if fermionic else
                             SDP.u1_charge_graded_gram_bases(n, 1, tuple(range(n))))
                    bases += occupation_pair_gram_bases(n)
                    if level.endswith(("coherence", "optimality")):
                        distance = 1 if level.endswith("bond-coherence") else 2
                        edges = particle_coherence_edges(hamiltonian, fermionic=fermionic, distance=distance)
                        local = bond_coherence_gram_bases(n, edges, fermionic=fermionic)
                        _progress("local enrichment: hopping_distance=%d pairs=%d charge_blocks=%d largest_local_block=4" %
                                  (distance, len(edges), len(local)))
                        bases += local
                    if level.endswith(("star-coherence", "star-optimality")):
                        local = star_coherence_gram_bases(hamiltonian, fermionic=fermionic)
                        _progress("local enrichment: hopping_stars=%d charge_blocks=%d largest_local_block=%d" %
                                  (len(local)//2, len(local), max(map(len, local), default=0)))
                        bases += local
                    probes, psd_bases = (particle_optimality_probes(hamiltonian, fermionic=fermionic)
                                         if level.endswith("optimality") else ((), ()))
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        gram_bases=bases,
                        u1_charge_graded=True, number_localizing=True,
                        stationarity_probes=probes, ground_state_psd_bases=psd_bases, progress=_progress)
                elif level.startswith("sdp-u1-localized-weight-"):
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        pauli_weight_max=int(level.split("-")[-1]),
                        u1_charge_graded=True, number_localizing=True)
                elif level == "sdp-support":
                    problem = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope)
                elif level.startswith("sdp-u1-charge-weight-"):
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        pauli_weight_max=int(level.split("-")[-1]),
                        u1_charge_graded=True)
                elif level.startswith("sdp-z2-x-parity-weight-"):
                    require_x_parity_invariance(hamiltonian)
                    weight = int(level.split("-")[-1])
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        gram_bases=x_parity_graded_gram_bases(
                            len(hamiltonian["body"]["subject"]["site_labels"]), weight))
                elif level == "sdp-u1-charge-fermion-degree-1":
                    problem = SDP.compile_sdp_problem(
                        hamiltonian, energy_scope=scope,
                        gram_bases=fermion_linear_u1_gram_bases(
                            len(hamiltonian["body"]["subject"]["site_labels"])),
                        u1_charge_graded=True)
                elif level.startswith("sdp-weight-"):
                    problem = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope, pauli_weight_max=int(level.split("-")[-1]))
                elif level == "sdp-local-blocks":
                    problem = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope, gram_bases=local_support_blocks(hamiltonian))
                elif level == "sdp-bond-pair-blocks":
                    problem = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope, gram_bases=adjacent_support_union_blocks(hamiltonian))
                else:
                    raise ValueError("unknown SOS level %r" % level)
                entry["basis_word_count"] = problem["body"]["basis_policy"]["basis_word_count"]
                entry["energy_scope"] = problem["body"]["energy_scope"]
                block_sizes = [len(block["basis_words"]) for block in problem["body"]["gram_blocks"]]
                cone_entries = sum(((1 if use_real_gram else 2) * size) ** 2 for size in block_sizes)
                _progress("sos level=%s compile done equations=%d elapsed=%.1fs" % (
                    level, len(problem["body"]["coefficient_constraints"]), time.time() - compile_started))
                chosen = solver or ("CLARABEL" if max(block_sizes) <= INTERIOR_POINT_MAX_WORDS
                                    and cone_entries <= INTERIOR_POINT_MAX_CONE_ENTRIES else "SCS")
                tolerance = solver_tolerance if solver_tolerance is not None else (1e-8 if chosen == "CLARABEL" else 1e-6)
                entry["solver"] = chosen
                _progress("sos level=%s blocks=%d largest_block=%d words=%d cone_entries=%d real_gram=%s solver=%s solve start" % (
                    level, len(block_sizes), max(block_sizes), entry["basis_word_count"], cone_entries, use_real_gram, chosen))
                solve_started = time.time()
                proposal = NB.solve_relaxation(problem, hamiltonian, solver=chosen, solver_tolerance=tolerance,
                                               solver_max_iterations=solver_max_iterations, real_gram=use_real_gram, solver_threads=solver_threads,
                                               solver_progress=solver_progress,
                                               translation_shape=translation_shape,
                                               translation_algebra=translation_algebra, su2_graded=su2_level,
                                               scalar_ground_probes=level in scalar_levels,
                                               scalar_ground_kernel=level=="sdp-su2-weight-3-stationary-optimality",
                                               number_kernel=number_kernel_level,
                                               real_momentum_irreps=real_momentum_irreps,
                                               progress=_progress)
                if proposal_directory is not None:
                    _progress("complete numerical candidate retention start")
                    entry["numerical_candidate"]=retain_numerical_candidate(hamiltonian,problem,proposal,
                        scope or SDP.global_scope(),proposal_directory/level)
                    _progress("complete numerical candidate retained bytes=%d sha256=%s" % (
                        entry["numerical_candidate"]["bytes"],entry["numerical_candidate"]["sha256"]))
                entry["cone_dimensions"] = proposal["cone_dimensions"]
                entry["real_momentum_irrep_pairs"] = proposal["real_momentum_irrep_pairs"]
                entry["solver_status"] = proposal["solver_status"]
                entry["solver_iterations"] = proposal["solver_iterations"]
                entry["native_residuals"] = proposal["native_residuals"]
                entry["su2_multiplicity_blocks"] = proposal["su2_multiplicity_blocks"]
                entry["equation_orbits"] = proposal["equation_orbits"]
                entry["scalar_ground_probes"] = proposal["scalar_ground_probes"]
                entry["scalar_ground_kernel"] = proposal["scalar_ground_kernel"]
                entry["number_kernel"] = proposal["number_kernel"]
                entry["solver_wall_seconds"] = proposal["wall_seconds"]
                entry["solver_preparation_wall_seconds"] = proposal["preparation_wall_seconds"]
                entry["numerical_objective"] = proposal["objective"]
                _progress("sos level=%s solve done objective=%.12g elapsed=%.1fs; exact rounding+replay start" % (
                    level, proposal["objective"], time.time() - solve_started))
                replay_started = time.time()
                if joint_su2 and scope is not None and scope != SDP.global_scope():
                    # A global SOS identity is also valid on the declared sector.
                    # Inject the untrusted proposal with zero sector multipliers;
                    # ordinary affine correction and full replay certify THAT scope.
                    entry["optimization_scope"]=problem["body"]["energy_scope"]
                    _progress("global SU(2) proposal: original-sector certificate compilation start")
                    problem,proposal=lift_global_proposal_scope(hamiltonian,problem,proposal,scope,
                        sparse_multipliers=sparse_multipliers,progress=_progress)
                    entry["energy_scope"]=scope
                    _progress("global SU(2) proposal: original-sector certificate compilation done")
                certificate, receipt, log = NB.exact_certificate_from_proposal(
                    problem, hamiltonian, proposal, denominator_limit=denominator_limit,
                    sector_diagonal_repair=sector_diagonal_repair, progress=_progress)
                entry["certificate_repair"] = log
                entry["exact"] = {"problem": problem, "certificate": certificate, "receipt": receipt}
                _progress("sos level=%s exact replay done status=%s elapsed=%.1fs" % (
                    level, receipt["body"]["status"], time.time() - replay_started))
                if receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER:
                    entry.update(certified=True, lower_bound=PH.parse_scalar(
                        receipt["body"]["lower_bound"], PH.hamiltonian_field(hamiltonian)).to_float())
                else:
                    entry["note"] = "exact replay rejected the repaired dual: " + str(receipt["body"]["rejection_reason"])
        except (ComparisonDependencyMissing, NB.SDPSolverUnavailable, NB.SDPCertificateRepairFailed, SDP.SDPGroundEnergyRejected) as exc:
            _progress("sos level=%s failed type=%s elapsed=%.1fs" % (
                level, type(exc).__name__, time.time() - started))
            entry["note"] = "%s: %s" % (type(exc).__name__, exc)
        except Exception as exc:
            _progress("sos level=%s failed type=%s elapsed=%.1fs" % (
                level, type(exc).__name__, time.time() - started))
            raise                         # observation does not turn a bug into a verdict
        entry["wall_seconds"] = time.time() - started
        out.append(entry)
    return out


# ---------------------------------------------------------------------------
# Cases
# ---------------------------------------------------------------------------

def build_case(name: str, size: str):
    """Return one exact case and scope; current structural selection owns defaults."""
    if name == "toric_code":
        length = int(size)
        return PH.toric_code(length, length), None, ["auto"], (16, 32, 64)
    lx, ly = map(int, size.split("x"))
    if name == "tfim_rectangle":
        return tfim_rectangle(lx, ly), None, ["auto"], (16, 32, 64)
    if name == "heisenberg_square":
        boundary = "periodic" if min(lx, ly) >= 3 else "open"
        h = heisenberg_square(lx, ly, boundary=boundary)
        # SU(2) implies that minimal |Sz| contains a global ground representative.
        return h, SDP.u1_sector_scope(h, lx * ly // 2), ["auto"], (16, 32, 64)
    cells = lx * ly
    if name == "honeycomb_hardcore_boson":
        if cells % 2:
            raise ValueError("filling one half needs an even cell count")
        h, number = honeycomb_hardcore_boson(lx, ly), cells // 2
    elif name == "checkerboard_hardcore_boson":
        if cells % 4:
            raise ValueError("filling one quarter needs a cell count divisible by four")
        h, number = checkerboard_hardcore_boson(lx, ly), cells // 4
    elif name == "honeycomb_spinless_fermion":
        if cells % 3:
            raise ValueError("filling one third needs a cell count divisible by three")
        _, h = honeycomb_spinless_fermion(lx, ly)
        number = cells // 3
    else:
        raise ValueError("unknown case %r" % name)
    return h, SDP.u1_sector_scope(h, number), ["auto"], (32, 64, 128)


DEFAULT_SIZES = {
    "toric_code": ["2", "3"],
    "tfim_rectangle": ["2x2", "2x3", "3x3"],
    "heisenberg_square": ["2x2", "2x3", "3x3"],
    "honeycomb_hardcore_boson": ["2x2", "3x2"],
    "checkerboard_hardcore_boson": ["2x2", "4x2"],
    "honeycomb_spinless_fermion": ["3x2"],
}
CASE_TITLES = {
    "toric_code": "toric code (hu built-in / xiao DMRG), torus L x L",
    "tfim_rectangle": "transverse-field Ising (hu DMRG example), open rectangle",
    "heisenberg_square": "Heisenberg J1=1, J2=2/3 (hu spec example)",
    "honeycomb_hardcore_boson": "honeycomb hard-core boson Haldane, phi=0.4pi, nu=1/2 sector",
    "checkerboard_hardcore_boson": "checkerboard hard-core boson, phi=pi/4, nu=1/4 sector",
    "honeycomb_spinless_fermion": "honeycomb spinless fermion (Jordan-Wigner), phi=0.4pi, nu=1/3 sector",
}


def retain_exact_documents(entries: list, directory: Path, root: Path) -> None:
    """Write each level's exact problem/certificate/receipt as canonical JSON under ``directory``.

    The in-memory documents are replaced by ``retained`` records (path relative to ``root``,
    sha256, document id); the retained files are the reopenable evidence of the row."""
    for entry in entries:
        exact = entry.pop("exact", None)
        if exact is None:
            continue
        target = directory / entry["level"]
        target.mkdir(parents=True, exist_ok=True)
        retained = []
        for document_name in ("problem", "certificate", "receipt"):
            data = CI.canonical_bytes(exact[document_name])
            path = target / ("sdp_%s.json" % document_name)
            temporary = path.with_suffix(".json.tmp")
            temporary.write_bytes(data)
            if temporary.read_bytes() != data:
                raise RuntimeError("retained document readback mismatch for " + str(path))
            temporary.replace(path)
            retained.append({"document": document_name, "path": str(path.relative_to(root)), "sha256": hashlib.sha256(data).hexdigest(),
                             "id": exact[document_name].get("problem_id") or exact[document_name].get("certificate_id")
                             or exact[document_name].get("receipt_id")})
        entry["retained"] = retained


def run_case(name: str, sizes: Sequence[str] | None = None, *, chi_values=None, quick=False,
             sos_only=False, levels_override=None, denominator_limit=None, real_gram=None,
             solver=None, solver_tolerance=None, solver_max_iterations=50_000,
             solver_progress=False, translation_shape=None, translation_algebra="qubit", sparse_multipliers=False,
             real_momentum_irreps=False, sector_diagonal_repair=False,
             checkpoint: Path | None = None, partial: list | None = None, retain_dir: Path | None = None) -> dict:
    rows = []
    for size in (sizes or DEFAULT_SIZES[name]):
        started_case = time.time()
        hamiltonian, scope, levels, default_chi = build_case(name, size)
        if levels_override is not None:
            levels = list(levels_override)
        n = len(hamiltonian["body"]["subject"]["site_labels"])
        if quick:
            levels = [level for level in levels if level != "sdp-bond-pair-blocks"]
        row = {"size": size, "qubits": n, "terms": len(hamiltonian["body"]["subject"]["terms"]),
               "hamiltonian_id": hamiltonian["hamiltonian_id"], "scope": scope or SDP.global_scope(),
               "coefficient_field": hamiltonian["body"]["subject"]["coefficient_field"]}
        try:
            row["exact_diagonalization"] = None if sos_only else dense_ground(hamiltonian, scope)
        except ComparisonDependencyMissing as exc:
            row["exact_diagonalization"] = None
            row["exact_diagonalization_note"] = str(exc)
        if levels == ["auto"] and name == "honeycomb_spinless_fermion":
            translation_algebra = "fermion"
        row["sos"] = run_sos(hamiltonian, scope=scope, levels=levels,
                             denominator_limit=denominator_limit, real_gram=real_gram, solver=solver,
                             solver_tolerance=solver_tolerance, solver_max_iterations=solver_max_iterations,
                             solver_progress=solver_progress, translation_shape=translation_shape,
                             translation_algebra=translation_algebra, sparse_multipliers=sparse_multipliers,
                             real_momentum_irreps=real_momentum_irreps, sector_diagonal_repair=sector_diagonal_repair,
                             proposal_directory=(retain_dir.parent/"proposals"/name/size if retain_dir is not None else None))
        if retain_dir is not None:
            retain_exact_documents(row["sos"], retain_dir / name / size, retain_dir)
        if sos_only:
            row["dmrg"] = []
            row["dmrg_note"] = "skipped by --sos-only; compare against the retained prior ED/DMRG run"
        else:
            try:
                row["dmrg"] = run_dmrg(hamiltonian, scope=scope, chi_values=chi_values or default_chi)
            except ComparisonDependencyMissing as exc:
                row["dmrg"] = []
                row["dmrg_note"] = str(exc)
        row["wall_seconds"] = time.time() - started_case
        rows.append(row)
        print("[%s %s] qubits=%d ED=%s SOS=%s DMRG=%s (%.0fs)" % (
            name, size, n, row["exact_diagonalization"],
            [(e["level"], e["lower_bound"], e["numerical_objective"]) for e in row["sos"]],
            [(d["chi_max"], round(d["energy"], 9)) for d in row["dmrg"]], row["wall_seconds"]), flush=True)
        if checkpoint is not None and partial is not None:
            checkpoint.write_text(json.dumps(partial + [{"case": name, "title": CASE_TITLES[name], "rows": rows}], indent=1))
    return {"case": name, "title": CASE_TITLES[name], "rows": rows}


def plot_results(results: Sequence[dict], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    count = len(results)
    columns = 3 if count > 4 else 2
    lines = math.ceil(count / columns)
    figure, axes = plt.subplots(lines, columns, figsize=(6.2 * columns, 4.4 * lines), squeeze=False)
    level_style = {"termwise": ("tab:red", "termwise SOS (certified)"),
                   "sdp-local-blocks": ("tab:orange", "local-block SDP (certified)"),
                   "sdp-bond-pair-blocks": ("tab:purple", "bond-pair-block SDP (certified)"),
                   "sdp-weight-2": ("tab:green", "weight-2 SDP (certified)"),
                   "sdp-u1-charge-weight-2": ("tab:olive", "U(1)-blocked weight-2 SDP (certified)"),
                   "sdp-z2-x-parity-weight-1": ("tab:cyan", "Z2-blocked weight-1 SDP (certified)"),
                   "sdp-z2-x-parity-weight-2": ("tab:cyan", "Z2-blocked weight-2 SDP (certified)"),
                   "sdp-u1-charge-fermion-degree-1": ("tab:brown", "U(1)-blocked CAR degree-1 SDP (certified)"),
                   "sdp-u1-occupation-pairs": ("tab:green", "U(1) occupation pairs (certified)"),
                   "sdp-u1-car-occupation-pairs": ("tab:brown", "U(1) CAR occupation pairs (certified)"),
                   "sdp-u1-localized-weight-2": ("tab:olive", "U(1) localized weight-2 (certified)"),
                   "sdp-u1-triangle-weight-3": ("tab:purple", "U(1) triangle-augmented weight-2 (certified)"),
                   "sdp-support": ("tab:olive", "support SDP (certified)")}
    for axis, result in zip(axes.flat, results):
        rows = result["rows"]
        positions = list(range(len(rows)))
        for x, row in zip(positions, rows):
            for entry in row["sos"]:
                color, label = level_style.get(entry["level"], ("gray", entry["level"]))
                if entry["lower_bound"] is not None:
                    axis.hlines(entry["lower_bound"], x - 0.35, x + 0.35, colors=color, linewidth=2.2, label=label)
                if entry["numerical_objective"] is not None and not entry["certified"]:
                    axis.scatter([x], [entry["numerical_objective"]], facecolors="none", edgecolors=color, s=70,
                                 label=label.replace("(certified)", "(numerical, uncertified)"))
            dmrg = row["dmrg"]
            if dmrg:
                offsets = np.linspace(-0.2, 0.2, len(dmrg))
                for offset, entry in zip(offsets, dmrg):
                    axis.scatter([x + offset], [entry["energy"]], marker="o", color="tab:blue", s=36 + 6 * math.log2(entry["chi_max"]),
                                 alpha=0.85, label="DMRG (TeNPy, untrusted) chi=%d" % entry["chi_max"])
            if row.get("exact_diagonalization") is not None:
                axis.scatter([x], [row["exact_diagonalization"]], marker="x", color="black", s=80, zorder=5, label="exact diagonalization (check)")
        axis.set_xticks(positions)
        axis.set_xticklabels(["%s\n(%d qubits)" % (row["size"], row["qubits"]) for row in rows])
        axis.set_title(result["title"], fontsize=9.5)
        axis.set_ylabel("energy")
        axis.grid(alpha=0.3)
        handles, labels = axis.get_legend_handles_labels()
        unique = dict(zip(labels, handles))
        axis.legend(unique.values(), unique.keys(), fontsize=7, loc="best")
    for axis in axes.flat[count:]:
        axis.set_visible(False)
    figure.suptitle("SOS certified lower bounds vs DMRG on the repository's example lattice models "
                    "(same exact operator; DMRG/ED are untrusted numerical evidence)", fontsize=11)
    figure.tight_layout(rect=(0, 0, 1, 0.96))
    figure.savefig(path, dpi=140)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="output directory for results JSON and plot")
    parser.add_argument("--cases", default=",".join(DEFAULT_SIZES), help="comma-separated case names")
    parser.add_argument("--sizes", help="comma-separated sizes for a single selected case")
    parser.add_argument("--quick", action="store_true", help="skip the heavier SDP levels")
    parser.add_argument("--sos-only", action="store_true", help="run SOS only and skip repeated ED/DMRG cross-checks")
    parser.add_argument("--real-gram", action="store_true", default=None,
                        help="exact conjugation reduction; automatic for a real-H triangle level; otherwise opt-in")
    parser.add_argument("--levels", help="explicit comma-separated SOS levels; included in the retained result")
    parser.add_argument("--solver", choices=NB.SUPPORTED_SOLVERS, help="override the size-based solver selection")
    parser.add_argument("--solver-tolerance", type=float, help="numerical search tolerance, not a certification guarantee")
    parser.add_argument("--solver-max-iterations", type=int, default=50_000, help="explicit operational iteration stop")
    parser.add_argument("--solver-progress", action="store_true", help="print native solver iterations to the run log")
    parser.add_argument("--sparse-multipliers", action="store_true",
                        help="exact sparse coefficient encoding for shared/connected and quadratic levels; same SDP")
    parser.add_argument("--real-momentum-irreps", action="store_true",
                        help="Hermitian multiplicities for real paired momenta; requires real Gram and translations")
    parser.add_argument("--sector-diagonal-repair", action="store_true",
                        help="repair each charge block using its exactly proved fixed-number diagonal cost")
    parser.add_argument("--translation-shape", help="LxxLy or LxxLyx(cell sites); exact translation checks, momentum blocks and shared local cones")
    parser.add_argument("--translation-algebra", choices=("qubit", "fermion"), default="qubit",
                        help="translation acts on qubits or CAR modes (including Jordan-Wigner signs)")
    parser.add_argument("--denominator-limit", type=int,
                        help="rational certificate rounding denominator (search control)")
    args = parser.parse_args(argv)
    selected_cases = args.cases.split(",")
    if args.sizes and len(selected_cases) != 1:
        parser.error("--sizes requires exactly one --cases entry")
    selected_sizes = args.sizes.split(",") if args.sizes else None
    if not dmrg_available():
        print("sos_dmrg_comparison: DEPENDENCY_MISSING TeNPy; DMRG columns will be empty", flush=True)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    failures = []
    checkpoint = out / "sos_dmrg_comparison_results.json"
    for name in selected_cases:
        try:
            results.append(run_case(name, sizes=selected_sizes, quick=args.quick, sos_only=args.sos_only,
                                    levels_override=args.levels.split(",") if args.levels else None,
                                    denominator_limit=args.denominator_limit,
                                    real_gram=args.real_gram,
                                    solver=args.solver, solver_tolerance=args.solver_tolerance,
                                    solver_max_iterations=args.solver_max_iterations,
                                    solver_progress=args.solver_progress,
                                    translation_shape=tuple(map(int, args.translation_shape.split("x")))
                                    if args.translation_shape else None,
                                    translation_algebra=args.translation_algebra,
                                    sparse_multipliers=args.sparse_multipliers,
                                    real_momentum_irreps=args.real_momentum_irreps,
                                    sector_diagonal_repair=args.sector_diagonal_repair,
                                    checkpoint=checkpoint,
                                    partial=results, retain_dir=out / "exact"))
            if any(not entry["certified"] for row in results[-1]["rows"] for entry in row["sos"]):
                failures.append(name)
        except Exception as exc:  # a failed case is recorded, never silently dropped, and fails the run
            print("[%s] FAILED: %s: %s" % (name, type(exc).__name__, exc), flush=True)
            failures.append(name)
            results.append({"case": name, "title": CASE_TITLES.get(name, name), "rows": [], "error": "%s: %s" % (type(exc).__name__, exc)})
        checkpoint.write_text(json.dumps(results, indent=1))
    plot_results(results, out / "sos_dmrg_comparison.png")
    print("wrote", out / "sos_dmrg_comparison.png", "(exact documents under %s)" % (out / "exact"))
    if failures:
        print("sos_dmrg_comparison: FAILED cases=%s" % ",".join(failures), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
