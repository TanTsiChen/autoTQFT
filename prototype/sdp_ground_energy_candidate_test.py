#!/usr/bin/env python3
"""Exact SDP replay, common-model, and variational-bracket controls."""

from __future__ import annotations

import copy
from fractions import Fraction
from pathlib import Path

import jsonschema
import numpy as np

import canonical_identity as CI
import pauli_hamiltonian_candidate as H
import sdp_ground_energy_candidate as SDP


ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    H.SCHEMA: "exact_pauli_hamiltonian_v1_candidate.schema.json",
    SDP.PROBLEM_SCHEMA: "sdp_ground_energy_problem_v1_candidate.schema.json",
    SDP.CERTIFICATE_SCHEMA: "sdp_dual_certificate_v1_candidate.schema.json",
    SDP.RECEIPT_SCHEMA: "sdp_lower_bound_receipt_v1_candidate.schema.json",
    SDP.UPPER_SCHEMA: "variational_ground_energy_upper_v1_candidate.schema.json",
    SDP.BRACKET_SCHEMA: "ground_energy_bracket_v1_candidate.schema.json",
}


def _validators():
    result = {}
    for schema_name, filename in SCHEMAS.items():
        schema = CI.loads_exact_json((
            ROOT / "prototype" / "schemas" / filename).read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        result[schema_name] = jsonschema.Draft202012Validator(schema)
    return result


_MATRICES = {
    "I": np.array([[1, 0], [0, 1]], dtype=complex),
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}


def _exact_diagonalization_ground(hamiltonian) -> float:
    site_count = len(hamiltonian["body"]["subject"]["site_labels"])
    matrix = np.zeros((2 ** site_count, 2 ** site_count), dtype=complex)
    for term in hamiltonian["body"]["subject"]["terms"]:
        operator = np.array([[1]], dtype=complex)
        for symbol in term["pauli_word"]:
            operator = np.kron(operator, _MATRICES[symbol])
        coefficient = H.parse_rational(term["coefficient"])
        matrix += float(coefficient) * operator
    assert np.max(np.abs(matrix - matrix.conjugate().T)) < 1e-12
    return float(np.linalg.eigvalsh(matrix)[0])


def _refresh_certificate_id(certificate) -> None:
    certificate["certificate_id"] = (
        SDP.CERTIFICATE_PREFIX + CI.iterative_canonical_sha256(certificate["body"]))


def _expect_sdp_rejected(callback) -> None:
    try:
        callback()
    except (SDP.SDPGroundEnergyRejected, H.PauliHamiltonianRejected):
        return
    raise AssertionError("invalid SDP evidence join was accepted")


def _psd_test() -> None:
    assert SDP.exact_rational_psd([[Fraction(1), Fraction(-1)], [Fraction(-1), Fraction(1)]])
    assert SDP.exact_rational_psd([[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]])
    assert not SDP.exact_rational_psd([[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]])
    assert not SDP.exact_rational_psd([[Fraction(1), Fraction(2)], [Fraction(2), Fraction(1)]])


def _common_model_certificate_test(validators) -> None:
    models = {
        "heisenberg": H.heisenberg_chain(3),
        "heisenberg-square": H.heisenberg_square(2, 2),
        "j1-j2": H.j1_j2_chain(4),
        "j1-j2-square": H.j1_j2_square(2, 2),
        "tfim": H.transverse_field_ising_chain(3),
        "xy": H.xy_chain(3, jx="2/3", jy="4/5"),
        "xxz": H.xxz_chain(3, jz="3/2"),
        "kitaev": H.kitaev_honeycomb(2, 1, boundary="open"),
        "toric": H.toric_code(2, 2),
        "cluster": H.cluster_chain(4),
    }
    for name, hamiltonian in models.items():
        problem, certificate = SDP.build_termwise_certificate(hamiltonian)
        receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
        for document in (hamiltonian, problem, certificate, receipt):
            validators[document["schema"]].validate(document)
        assert receipt["body"]["status"] == "CERTIFIED_LOWER_BOUND", name
        assert all(receipt["body"]["checks"].values()), name
        lower = H.parse_rational(receipt["body"]["lower_bound"])
        ground = _exact_diagonalization_ground(hamiltonian)
        assert float(lower) <= ground + 1e-10, (name, lower, ground)
        assert all(value is False for value in receipt["body"]["authorities"].values())


def _certificate_mutation_test(validators) -> None:
    hamiltonian = H.transverse_field_ising_chain(3)
    problem, certificate = SDP.build_termwise_certificate(hamiltonian)

    changed = copy.deepcopy(certificate)
    changed["body"]["lower_bound"] = H.rational_json(
        H.parse_rational(changed["body"]["lower_bound"]) + 1)
    _refresh_certificate_id(changed)
    assert SDP.verify_sdp_certificate(
        hamiltonian, problem, changed)["body"]["status"] == "REJECTED"

    changed = copy.deepcopy(certificate)
    changed["body"]["gram_matrices"][0]["matrix"][0][0] = H.rational_json(-1)
    _refresh_certificate_id(changed)
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, changed)
    validators[SDP.RECEIPT_SCHEMA].validate(receipt)
    assert receipt["body"]["status"] == "REJECTED"
    assert receipt["body"]["checks"]["gram_matrices_exact_psd"] is False

    changed = copy.deepcopy(certificate)
    changed["body"]["optimality_claimed"] = True
    _refresh_certificate_id(changed)
    assert SDP.verify_sdp_certificate(
        hamiltonian, problem, changed)["body"]["status"] == "REJECTED"

    changed_problem = copy.deepcopy(problem)
    changed_problem["body"]["coefficient_constraints"][0]["right_hand_side"] = H.rational_json(99)
    changed_problem["problem_id"] = (
        SDP.PROBLEM_PREFIX + CI.iterative_canonical_sha256(changed_problem["body"]))
    assert SDP.verify_sdp_certificate(
        hamiltonian, changed_problem, certificate)["body"]["status"] == "REJECTED"

    other = H.transverse_field_ising_chain(3, field=2)
    assert SDP.verify_sdp_certificate(other, problem, certificate)["body"]["status"] == "REJECTED"

    upper = SDP.build_variational_upper_candidate(
        hamiltonian, 0, method="control", evidence_binding="control")
    _expect_sdp_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, changed_problem, certificate, upper))


def _bracket_test(validators) -> None:
    hamiltonian = H.make_hamiltonian(
        ["0"], [(-1, "Z")], family="one-qubit-z",
        geometry={"kind": "single-site"}, boundary="open", parameters={"h": 1})
    problem, certificate = SDP.build_termwise_certificate(hamiltonian)
    lower = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    upper = SDP.certify_computational_basis_upper(hamiltonian, [0])
    bracket = SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, upper)
    for document in (upper, bracket):
        validators[document["schema"]].validate(document)
    assert bracket["body"]["status"] == "CERTIFIED_FINITE_ENERGY_BRACKET"
    assert H.parse_rational(bracket["body"]["width"]) == 0

    forged_upper = copy.deepcopy(upper)
    forged_upper["body"]["upper_value"] = H.rational_json(0)
    forged_upper["upper_evidence_id"] = (
        SDP.UPPER_PREFIX + CI.iterative_canonical_sha256(forged_upper["body"]))
    _expect_sdp_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, forged_upper))

    estimate = SDP.build_variational_upper_candidate(
        hamiltonian, "-999/1000", method="DMRG-ITensor-untrusted",
        evidence_binding="run-sha256:" + "1" * 64)
    estimate_bracket = SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, estimate)
    validators[SDP.UPPER_SCHEMA].validate(estimate)
    validators[SDP.BRACKET_SCHEMA].validate(estimate_bracket)
    assert estimate_bracket["body"]["status"] == "CERTIFIED_LOWER_WITH_UPPER_ESTIMATE"

    inconsistent = SDP.build_variational_upper_candidate(
        hamiltonian, -2, method="mutated-DMRG", evidence_binding="mutation")
    assert SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate,
        inconsistent)["body"]["status"] == "INCONSISTENT_EVIDENCE"

    other = H.make_hamiltonian(
        ["0"], [(-2, "Z")], family="other", geometry={"kind": "single-site"},
        boundary="open", parameters={"h": 2})
    mismatched = SDP.build_variational_upper_candidate(
        other, -2, method="other", evidence_binding="other")
    _expect_sdp_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, mismatched))
    _expect_sdp_rejected(lambda: SDP.build_variational_upper_candidate(
        hamiltonian, -1.0, method="float", evidence_binding="float"))


def main() -> None:
    validators = _validators()
    _psd_test()
    _common_model_certificate_test(validators)
    _certificate_mutation_test(validators)
    _bracket_test(validators)
    print(
        "sdp_ground_energy_candidate_test: PASS models=10 exact_psd=true "
        "coefficient_replay=true dmrg_estimate_not_certified=true authorities=false")


if __name__ == "__main__":
    main()
