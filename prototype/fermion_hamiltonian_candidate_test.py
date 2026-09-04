#!/usr/bin/env python3
"""Fermion CAR presentation and exact Jordan--Wigner controls."""

from __future__ import annotations

import copy
from fractions import Fraction as F
from pathlib import Path
import random

import jsonschema
import numpy as np

import canonical_identity as CI
import exact_real_field_candidate as RF
import fermion_hamiltonian_candidate as FH
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


ROOT = Path(__file__).resolve().parents[1]
Q = PH.RATIONAL_FIELD


def _validators():
    result = {}
    for schema_name, filename in {
        FH.SCHEMA: "exact_fermion_hamiltonian_v1_candidate.schema.json",
        FH.REPRESENTATION_SCHEMA: "jordan_wigner_representation_v1_candidate.schema.json",
        PH.SCHEMA: "exact_pauli_hamiltonian_v2_candidate.schema.json",
    }.items():
        schema = CI.loads_exact_json((ROOT / "prototype" / "schemas" / filename).read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        result[schema_name] = jsonschema.Draft202012Validator(schema)
    return result


def _expect_rejected(callback) -> None:
    try:
        callback()
    except (FH.FermionHamiltonianRejected, PH.PauliHamiltonianRejected):
        return
    raise AssertionError("invalid fermion input was accepted")


def _anticommutator(a, b, field):
    forward = PH.pauli_sum_product(a, b, field)
    reverse = PH.pauli_sum_product(b, a, field)
    total = dict(forward)
    for word, (real, imaginary) in reverse.items():
        current_real, current_imaginary = total.get(word, (field.zero(), field.zero()))
        total[word] = (current_real + real, current_imaginary + imaginary)
    return {word: value for word, value in total.items() if value[0] or value[1]}


def _car_relations_test() -> None:
    for n in range(1, 5):
        identity = {"I" * n: (Q.one(), Q.zero())}
        c = [FH.jordan_wigner_operator([("ann", j)], n, Q) for j in range(n)]
        cd = [FH.jordan_wigner_operator([("dag", j)], n, Q) for j in range(n)]
        for i in range(n):
            for j in range(n):
                assert _anticommutator(c[i], cd[j], Q) == (identity if i == j else {}), (n, i, j)
                assert _anticommutator(c[i], c[j], Q) == {}
                assert _anticommutator(cd[i], cd[j], Q) == {}
        for j in range(n):
            number = FH.jordan_wigner_operator([("dag", j), ("ann", j)], n, Q)
            assert number == {"I" * n: (Q.embed("1/2"), Q.zero()),
                              PH.pauli_word(n, {j: "Z"}): (Q.embed("-1/2"), Q.zero())}
            # c_j^dag is the adjoint of c_j: real parts equal, imaginary parts negated.
            assert cd[j] == {word: (real, -imaginary) for word, (real, imaginary) in c[j].items()}


def _dense_pauli(document) -> np.ndarray:
    matrices = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1.0, -1.0])}
    field = PH.hamiltonian_field(document)
    n = len(document["body"]["subject"]["site_labels"])
    result = np.zeros((2 ** n, 2 ** n), dtype=complex)
    for term in document["body"]["subject"]["terms"]:
        operator = np.array([[1.0]], dtype=complex)
        for symbol in term["pauli_word"]:
            operator = np.kron(operator, matrices[symbol])
        result += PH.parse_scalar(term["coefficient"], field).to_float() * operator
    return result


def _dense_car(document) -> np.ndarray:
    """Independent occupation-basis matrix with explicit CAR signs; no Pauli matrices."""
    subject = document["body"]["subject"]
    field = PH.coefficient_field(subject["coefficient_field"])
    n = len(subject["mode_labels"])
    dim = 2 ** n
    occupations = [tuple((b >> (n - 1 - k)) & 1 for k in range(n)) for b in range(dim)]
    index = {o: k for k, o in enumerate(occupations)}
    matrix = np.zeros((dim, dim), dtype=complex)

    def apply(monomial, state):
        sign, occ = 1, list(state)
        for kind, mode in reversed(monomial):          # rightmost operator acts first
            if kind == "ann":
                if occ[mode] == 0:
                    return None
                sign *= (-1) ** sum(occ[:mode]); occ[mode] = 0
            else:
                if occ[mode] == 1:
                    return None
                sign *= (-1) ** sum(occ[:mode]); occ[mode] = 1
        return sign, tuple(occ)

    for term in subject["terms"]:
        coefficient = complex(field.parse(term["coefficient"]["real"]).to_float(),
                              field.parse(term["coefficient"]["imaginary"]).to_float())
        monomial = [(kind, mode) for kind, mode in term["monomial"]]
        for k, state in enumerate(occupations):
            result = apply(monomial, state)
            if result is not None:
                sign, image = result
                matrix[index[image], k] += coefficient * sign
    return matrix


def _spectrum_cross_check_test(validators) -> None:
    rng = random.Random(4)
    for trial in range(8):
        n = rng.choice([3, 4, 5])
        labels = ["m%d" % k for k in range(n)]
        hoppings, densities, onsite = [], [], {}
        for _ in range(rng.randint(1, 4)):
            i, j = rng.sample(range(n), 2)
            hoppings.append((i, j, (F(rng.randint(-3, 3), rng.randint(1, 3)), F(rng.randint(-3, 3), rng.randint(1, 3)))))
        for _ in range(rng.randint(0, 2)):
            i, j = rng.sample(range(n), 2)
            densities.append((i, j, F(rng.randint(-2, 4), rng.randint(1, 2))))
        for k in range(n):
            if rng.random() < 0.5:
                onsite[k] = F(rng.randint(-2, 2), rng.randint(1, 2))
        if not hoppings and not densities and not onsite:
            continue
        fermion = FH.spinless_fermion_graph(labels, hoppings, densities=densities, onsite_energies=onsite)
        pauli, representation = FH.jordan_wigner_hamiltonian(fermion)
        validators[FH.SCHEMA].validate(fermion)
        validators[FH.REPRESENTATION_SCHEMA].validate(representation)
        validators[PH.SCHEMA].validate(pauli)
        FH.replay_jordan_wigner(representation, fermion, pauli)
        spectrum_pauli = np.linalg.eigvalsh(_dense_pauli(pauli))
        car = _dense_car(fermion)
        assert np.max(np.abs(car - car.conjugate().T)) < 1e-12
        spectrum_car = np.linalg.eigvalsh(car)
        assert np.max(np.abs(spectrum_pauli - spectrum_car)) < 1e-9, trial
        # The Jordan--Wigner image conserves the fermion number: the sector scope compiles.
        scope = SDP.u1_sector_scope(pauli, n // 2)
        assert SDP.scope_invariance_replayed(scope, pauli)


def _chain_and_sector_test(validators) -> None:
    fermion = FH.spinless_fermion_chain(6, hopping_amplitude=1, next_nearest_amplitude="1/2", density_coupling=1)
    pauli, representation = FH.jordan_wigner_hamiltonian(fermion)
    validators[FH.SCHEMA].validate(fermion)
    validators[FH.REPRESENTATION_SCHEMA].validate(representation)
    words = {term["pauli_word"] for term in pauli["body"]["subject"]["terms"]}
    assert "XZXIII" in words and "YZYIII" in words          # next-nearest hopping carries a Z string
    assert pauli["body"]["model_profile"]["family"] == "jordan-wigner:spinless-fermion-chain"
    assert pauli["body"]["model_profile"]["geometry"]["mode_order"] == ["c%d" % k for k in range(6)]
    ground = float(np.linalg.eigvalsh(_dense_car(fermion))[0])
    problem, certificate = SDP.build_termwise_certificate(pauli)
    receipt = SDP.verify_sdp_certificate(pauli, problem, certificate)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    assert PH.parse_rational(receipt["body"]["lower_bound"]) <= ground
    # Fixed fermion number N = 3: every Lagrangian multiplier gives a sound sector bound.
    scope = SDP.u1_sector_scope(pauli, 3)
    car = _dense_car(fermion)
    n = 6
    rows = [b for b in range(2 ** n) if bin(b).count("1") == 3]
    sector_ground = float(np.linalg.eigvalsh(car[np.ix_(rows, rows)])[0])
    sector_problem = SDP.compile_sdp_problem(pauli, energy_scope=scope)
    for mu in (F(-2), F(0), F(1), F(3)):
        sector_problem, sector_certificate = SDP.build_termwise_certificate(pauli, sector_problem, multipliers=[mu])
        sector_receipt = SDP.verify_sdp_certificate(pauli, sector_problem, sector_certificate)
        assert sector_receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
        assert PH.parse_rational(sector_receipt["body"]["lower_bound"]) <= sector_ground + 1e-9
    upper = SDP.certify_computational_basis_upper(pauli, [1, 0, 1, 0, 1, 0], energy_scope=scope)
    bracket = SDP.build_ground_energy_bracket(pauli, sector_problem, sector_certificate, upper)
    assert bracket["body"]["status"] == SDP.STATUS_BRACKET
    assert PH.parse_rational(upper["body"]["upper_value"]) == 0          # alternating occupation, no NN pairs
    # Periodic chain and complex hopping in a real quadratic field.
    periodic = FH.spinless_fermion_chain(5, boundary="periodic", density_coupling="1/3")
    pauli_periodic, _ = FH.jordan_wigner_hamiltonian(periodic)
    assert np.max(np.abs(np.linalg.eigvalsh(_dense_pauli(pauli_periodic)) - np.linalg.eigvalsh(_dense_car(periodic)))) < 1e-9
    K = RF.quadratic_field(2)
    r2 = K.sqrt_of_radicand(1)
    complex_hop = FH.spinless_fermion_graph(["a", "b", "c"], [(0, 1, (r2 / 2, r2 / 2)), (1, 2, (K.one(), K.zero()))],
                                            coefficient_field=K)
    pauli_complex, representation_complex = FH.jordan_wigner_hamiltonian(complex_hop)
    validators[PH.SCHEMA].validate(pauli_complex)
    FH.replay_jordan_wigner(representation_complex, complex_hop, pauli_complex)
    assert np.max(np.abs(np.linalg.eigvalsh(_dense_pauli(pauli_complex)) - np.linalg.eigvalsh(_dense_car(complex_hop)))) < 1e-9


def _presentation_test(validators) -> None:
    first = FH.make_fermion_hamiltonian(
        ["a", "b"], [(1, [("dag", 0), ("ann", 1)]), (1, [("dag", 1), ("ann", 0)]), ("1/2", [("dag", 0), ("ann", 0)]),
                     ("1/2", [("dag", 0), ("ann", 0)])],
        family="pair", geometry={}, boundary="open", parameters={})
    second = FH.make_fermion_hamiltonian(
        ["a", "b"], [(1, [("dag", 1), ("ann", 0)]), (1, [("dag", 0), ("ann", 0)]), (1, [("dag", 0), ("ann", 1)])],
        family="pair-reordered", geometry={"x": 1}, boundary="periodic", parameters={"t": 1})
    validators[FH.SCHEMA].validate(first)
    assert first["hamiltonian_id"] == second["hamiltonian_id"]              # combined and sorted presentation
    assert first["body"]["subject"]["terms"][0]["monomial"] == [["dag", 0], ["ann", 0]]
    relabeled = FH.make_fermion_hamiltonian(
        ["b", "a"], [(1, [("dag", 0), ("ann", 1)]), (1, [("dag", 1), ("ann", 0)]), (1, [("dag", 0), ("ann", 0)])],
        family="pair", geometry={}, boundary="open", parameters={})
    assert relabeled["hamiltonian_id"] != first["hamiltonian_id"]           # mode order is identity-bearing
    # Different presentations of the same operator give the same Pauli image.
    hopping_a, _ = FH.jordan_wigner_hamiltonian(FH.make_fermion_hamiltonian(
        ["a", "b"], [(1, [("dag", 0), ("ann", 0)])], family="n", geometry={}, boundary="open", parameters={}))
    hopping_b, _ = FH.jordan_wigner_hamiltonian(FH.make_fermion_hamiltonian(
        ["a", "b"], [(1, [("dag", 0), ("ann", 0), ("dag", 1), ("ann", 1)]), (1, [("dag", 0), ("ann", 0), ("ann", 1), ("dag", 1)])],
        family="n-times-one", geometry={}, boundary="open", parameters={}))
    assert hopping_a["hamiltonian_id"] == hopping_b["hamiltonian_id"]        # n_0 (n_1 + (1 - n_1)) = n_0
    # Rejections: non-Hermitian, zero operator, bad monomials, floats, wrong field depth.
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a", "b"], [(1, [("dag", 0), ("ann", 1)])], family="x", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a", "b"], [((0, 1), [("dag", 0), ("ann", 0)])], family="x", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a"], [(1, [("ann", 0), ("ann", 0)])], family="zero", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a"], [(1, [("dag", 1), ("ann", 1)])], family="x", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a"], [(1, [("create", 0), ("ann", 0)])], family="x", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a"], [(0.5, [("dag", 0), ("ann", 0)])], family="x", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.make_fermion_hamiltonian(["a"], [(1, [])], family="x", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: FH.hopping(0, 0, 1))
    _expect_rejected(lambda: FH.spinless_fermion_chain(1))
    _expect_rejected(lambda: FH.spinless_fermion_chain(2, boundary="periodic"))
    _expect_rejected(lambda: FH.spinless_fermion_chain(4, next_nearest_amplitude=1, boundary="periodic"))
    # Replay rejects tampering with the representation, the Pauli image, or the source.
    fermion = FH.spinless_fermion_chain(3)
    pauli, representation = FH.jordan_wigner_hamiltonian(fermion)
    FH.replay_jordan_wigner(representation, fermion, pauli)
    tampered = copy.deepcopy(representation)
    tampered["body"]["convention"] = dict(FH.JW_CONVENTION, occupied_z_eigenvalue=1)
    tampered["representation_id"] = FH.REPRESENTATION_PREFIX + CI.iterative_canonical_sha256(tampered["body"])
    _expect_rejected(lambda: FH.replay_jordan_wigner(tampered, fermion, pauli))
    other_pauli, _ = FH.jordan_wigner_hamiltonian(FH.spinless_fermion_chain(3, hopping_amplitude=2))
    _expect_rejected(lambda: FH.replay_jordan_wigner(representation, fermion, other_pauli))
    _expect_rejected(lambda: FH.replay_jordan_wigner(representation, FH.spinless_fermion_chain(3, hopping_amplitude=2), pauli))
    stale = copy.deepcopy(representation)
    stale["body"]["lossless_transform"] = False
    _expect_rejected(lambda: FH.replay_jordan_wigner(stale, fermion, pauli))
    changed = copy.deepcopy(fermion)
    changed["body"]["subject"]["terms"].reverse()
    _expect_rejected(lambda: FH.validate_fermion_hamiltonian(changed))
    changed = copy.deepcopy(fermion)
    changed["body"]["authorities"]["rv1_authority"] = True
    assert not validators[FH.SCHEMA].is_valid(changed)
    _expect_rejected(lambda: FH.validate_fermion_hamiltonian(changed))
    # Model binding passes through to the Pauli image.
    bound = FH.spinless_fermion_graph(["a", "b"], [(0, 1, 1)], model_binding={
        "source_kind": "builtin", "model_id": "honeycomb_spinless_fermion", "source_uri": None,
        "model_snapshot_sha256": "b" * 64, "model_parameters": {"t": 1, "phi_over_pi": "2/5"}})
    pauli_bound, _ = FH.jordan_wigner_hamiltonian(bound)
    assert pauli_bound["body"]["model_binding"]["model_id"] == "honeycomb_spinless_fermion"


def main() -> None:
    validators = _validators()
    _car_relations_test()
    _spectrum_cross_check_test(validators)
    _chain_and_sector_test(validators)
    _presentation_test(validators)
    print("fermion_hamiltonian_candidate_test: PASS car_relations_exact_n<=4=true jordan_wigner_lossless=true "
          "independent_car_spectrum_match=true sector_number_operator=true complex_and_field_hopping=true "
          "non_hermitian_rejected=true mode_order_identity_bearing=true authorities=false")


if __name__ == "__main__":
    main()
