#!/usr/bin/env python3
"""Exact SDP replay, common-model, Hermitian-Gram, and bracket controls."""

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
F = Fraction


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
    """Floating-point cross-check only; never evidence."""
    site_count = len(hamiltonian["body"]["subject"]["site_labels"])
    matrix = np.zeros((2 ** site_count, 2 ** site_count), dtype=complex)
    for term in hamiltonian["body"]["subject"]["terms"]:
        operator = np.array([[1]], dtype=complex)
        for symbol in term["pauli_word"]:
            operator = np.kron(operator, _MATRICES[symbol])
        matrix += float(H.parse_rational(term["coefficient"])) * operator
    assert np.max(np.abs(matrix - matrix.conjugate().T)) < 1e-12
    return float(np.linalg.eigvalsh(matrix)[0])


def _refresh(document, id_field, prefix) -> None:
    document[id_field] = prefix + CI.iterative_canonical_sha256(document["body"])


def _expect_rejected(callback) -> None:
    try:
        callback()
    except (SDP.SDPGroundEnergyRejected, H.PauliHamiltonianRejected):
        return
    raise AssertionError("invalid SDP evidence was accepted")


def _validate_all(validators, *documents) -> None:
    for document in documents:
        validators[document["schema"]].validate(document)


def _certified(validators, hamiltonian, problem, certificate) -> Fraction:
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    _validate_all(validators, hamiltonian, problem, certificate, receipt)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, receipt["body"]
    assert all(receipt["body"]["checks"].values())
    assert all(value is False for value in receipt["body"]["authorities"].values())
    lower = H.parse_rational(receipt["body"]["lower_bound"])
    assert float(lower) <= _exact_diagonalization_ground(hamiltonian) + 1e-10
    assert SDP.replay_lower_bound_receipt(receipt, hamiltonian, problem, certificate) == lower
    return lower


def _rejected(hamiltonian, problem, certificate, failing_check=None) -> dict:
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    assert receipt["body"]["status"] == SDP.STATUS_REJECTED, receipt["body"]
    assert receipt["body"]["lower_bound"] is None
    assert isinstance(receipt["body"]["rejection_reason"], str)
    if failing_check is not None:
        assert receipt["body"]["checks"][failing_check] is False, receipt["body"]["checks"]
    return receipt


def _psd_test() -> None:
    assert SDP.exact_rational_psd([[F(1), F(-1)], [F(-1), F(1)]])
    assert SDP.exact_rational_psd([[F(0), F(0)], [F(0), F(0)]])
    assert SDP.exact_rational_psd([[F(2), F(1), F(0)], [F(1), F(2), F(1)], [F(0), F(1), F(2)]])
    assert not SDP.exact_rational_psd([[F(0), F(1)], [F(1), F(0)]])
    assert not SDP.exact_rational_psd([[F(1), F(2)], [F(2), F(1)]])
    assert not SDP.exact_rational_psd([[F(1), F(0)], [F(1), F(1)]])
    assert not SDP.exact_rational_psd([[F(1), F(0)]])
    # Hermitian [[1, i], [-i, 1]] has eigenvalues 0 and 2; [[1, 2i], [-2i, 1]] has -1.
    identity2 = [[F(1), F(0)], [F(0), F(1)]]
    assert SDP.exact_hermitian_psd(identity2, [[F(0), F(1)], [F(-1), F(0)]])
    assert not SDP.exact_hermitian_psd(identity2, [[F(0), F(2)], [F(-2), F(0)]])
    assert SDP.exact_hermitian_psd(identity2, [[F(0), F(0)], [F(0), F(0)]])
    assert not SDP.exact_hermitian_psd(identity2, [[F(0), F(1)], [F(1), F(0)]])
    assert not SDP.exact_hermitian_psd(identity2, [[F(0), F(1)]])


def _basis_test(validators) -> None:
    assert SDP.pauli_weight("IXYI") == 2
    assert SDP.weight_bounded_gram_basis(2, 1) == [
        "II", "IX", "IY", "IZ", "XI", "YI", "ZI"]
    assert len(SDP.weight_bounded_gram_basis(3, 2)) == 1 + 9 + 27
    assert len(SDP.weight_bounded_gram_basis(3, 3)) == 64
    _expect_rejected(lambda: SDP.weight_bounded_gram_basis(3, 4))
    _expect_rejected(lambda: SDP.weight_bounded_gram_basis(3, 0))
    _expect_rejected(lambda: SDP.weight_bounded_gram_basis(3, True))

    hamiltonian = H.heisenberg_chain(3)
    support = SDP.compile_sdp_problem(hamiltonian)
    weight1 = SDP.compile_sdp_problem(hamiltonian, pauli_weight_max=1)
    weight2 = SDP.compile_sdp_problem(hamiltonian, pauli_weight_max=2)
    explicit = SDP.compile_sdp_problem(
        hamiltonian, gram_bases=[["III", "XXI", "YYI", "ZZI"], ["III", "IXX", "IYY", "IZZ"]])
    _validate_all(validators, support, weight1, weight2, explicit)
    assert support["body"]["basis_policy"] == {
        "kind": SDP.BASIS_POLICY_SUPPORT, "explicit_finite_proposition": True,
        "hidden_truncation_applied": False, "pauli_weight_max": None, "basis_word_count": 7}
    assert weight1["body"]["basis_policy"]["pauli_weight_max"] == 1
    assert weight1["body"]["basis_policy"]["basis_word_count"] == 10
    assert weight2["body"]["basis_policy"]["basis_word_count"] == 37
    assert len(explicit["body"]["gram_blocks"]) == 2
    assert len({support["problem_id"], weight1["problem_id"],
                weight2["problem_id"], explicit["problem_id"]}) == 4
    # Every Hamiltonian word is representable in each compiled problem.
    for problem in (support, weight1, weight2, explicit):
        SDP.validate_sdp_problem(problem, hamiltonian)
        represented = {
            row["pauli_word"] for row in problem["body"]["coefficient_constraints"]
            if row["gram_terms"]}
        assert {term["pauli_word"] for term in hamiltonian["body"]["subject"]["terms"]} <= represented
    # A basis that cannot express a Hamiltonian term is an infeasible problem.
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        H.heisenberg_chain(2), gram_bases=[["II", "XX"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        hamiltonian, gram_bases=[["III"]], pauli_weight_max=1))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, gram_bases=[["III", "XX"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, gram_bases=[["III", "III"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, gram_bases=[[]]))
    # The policy kind is a declared proposition coordinate: the same words
    # presented as caller-explicit bases are a valid but distinct problem, and
    # a certificate bound to one problem does not verify against the other.
    relabeled = copy.deepcopy(weight1)
    relabeled["body"]["basis_policy"]["kind"] = SDP.BASIS_POLICY_EXPLICIT
    relabeled["body"]["basis_policy"]["pauli_weight_max"] = None
    _refresh(relabeled, "problem_id", SDP.PROBLEM_PREFIX)
    SDP.validate_sdp_problem(relabeled, hamiltonian)
    validators[SDP.PROBLEM_SCHEMA].validate(relabeled)
    assert relabeled["problem_id"] != weight1["problem_id"]
    assert relabeled["body"]["gram_blocks"] == weight1["body"]["gram_blocks"]
    _, support_certificate = SDP.build_termwise_certificate(hamiltonian, support)
    assert SDP.verify_sdp_certificate(
        hamiltonian, relabeled, support_certificate)["body"]["status"] == SDP.STATUS_REJECTED
    # Tampering with the declared weight or kind without matching bases fails.
    changed = copy.deepcopy(weight1)
    changed["body"]["basis_policy"]["pauli_weight_max"] = 2
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))
    changed = copy.deepcopy(support)
    changed["body"]["basis_policy"]["kind"] = "hamiltonian-support-closure"
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    assert not validators[SDP.PROBLEM_SCHEMA].is_valid(changed)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))
    # Termwise certificates need the identity-and-support basis.
    _expect_rejected(lambda: SDP.build_termwise_certificate(hamiltonian, weight1))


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
        assert certificate["body"]["method"] == SDP.TERMWISE_METHOD
        _certified(validators, hamiltonian, problem, certificate)
    # Commuting stabilizer models with a common +1 eigenstate: termwise is tight.
    for hamiltonian, expected in ((models["toric"], F(-8)), (models["cluster"], F(-2)),
                                  (H.cluster_chain(4, boundary="periodic"), F(-4))):
        problem, certificate = SDP.build_termwise_certificate(hamiltonian)
        lower = _certified(validators, hamiltonian, problem, certificate)
        assert lower == expected
        assert abs(float(lower) - _exact_diagonalization_ground(hamiltonian)) < 1e-9
    # A constant-only Hamiltonian certifies its constant exactly.
    constant = H.make_hamiltonian(
        ["0"], [("7/3", "I")], family="constant", geometry={"kind": "single-site"},
        boundary="open", parameters={})
    problem, certificate = SDP.build_termwise_certificate(constant)
    assert _certified(validators, constant, problem, certificate) == F(7, 3)


def _nontermwise_certificate_test(validators) -> None:
    # 2-site Heisenberg: H + 3I = 4 P_sym = (3I + XX + YY + ZZ)^2 / 4, rank one.
    hamiltonian = H.heisenberg_chain(2)
    problem = SDP.compile_sdp_problem(hamiltonian)
    assert problem["body"]["gram_blocks"][0]["basis_words"] == ["II", "XX", "YY", "ZZ"]
    vector = [F(3), F(1), F(1), F(1)]
    gram = [[left * right / 4 for right in vector] for left in vector]
    tight = SDP.build_gram_certificate(
        hamiltonian, problem, -3, [gram], method="symmetric-projector-square")
    lower = _certified(validators, hamiltonian, problem, tight)
    assert lower == F(-3)
    assert abs(float(lower) - _exact_diagonalization_ground(hamiltonian)) < 1e-9
    _, termwise = SDP.build_termwise_certificate(hamiltonian, problem)
    assert H.parse_rational(termwise["body"]["lower_bound"]) == F(-3)
    assert termwise["certificate_id"] != tight["certificate_id"]
    # A claim strictly above the true ground energy cannot pass.
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, "-29/10", [gram], method="over-claim"),
        failing_check="pauli_coefficient_identity_exact")

    # Single qubit X + Z: ground energy -sqrt(2) is irrational.  With s = 3/2,
    # (X + Z + sI)^2 / (2s) certifies -(2 + s^2)/(2s) = -17/12, strictly better
    # than the termwise -2 and strictly below -sqrt(2).
    hamiltonian = H.make_hamiltonian(
        ["0"], [(1, "X"), (1, "Z")], family="x-plus-z",
        geometry={"kind": "single-site"}, boundary="open", parameters={})
    problem = SDP.compile_sdp_problem(hamiltonian)
    assert problem["body"]["gram_blocks"][0]["basis_words"] == ["I", "X", "Z"]
    s = F(3, 2)
    vector = [s, F(1), F(1)]
    gram = [[left * right / (2 * s) for right in vector] for left in vector]
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, -(2 + s * s) / (2 * s), [gram], method="rational-square")
    lower = _certified(validators, hamiltonian, problem, certificate)
    assert lower == F(-17, 12)
    _, termwise = SDP.build_termwise_certificate(hamiltonian, problem)
    assert H.parse_rational(termwise["body"]["lower_bound"]) == F(-2) < lower
    ground = _exact_diagonalization_ground(hamiltonian)
    assert float(lower) < ground < float(lower) + F(1, 100)
    # -7/5 = -1.4 > -sqrt(2): no exact certificate can exist; this Gram fails
    # the coefficient identity.
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, "-7/5", [gram], method="impossible"),
        failing_check="pauli_coefficient_identity_exact")

    # Two independent blocks: XX + ZZ >= -2 (tight; Bell state |Psi->).
    hamiltonian = H.make_hamiltonian(
        ["0", "1"], [(1, "XX"), (1, "ZZ")], family="xx-plus-zz",
        geometry={"kind": "pair"}, boundary="open", parameters={})
    problem = SDP.compile_sdp_problem(hamiltonian, gram_bases=[["II", "XX"], ["II", "ZZ"]])
    half = [[F(1, 2), F(1, 2)], [F(1, 2), F(1, 2)]]
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, -2, [half, half], method="two-block-squares")
    lower = _certified(validators, hamiltonian, problem, certificate)
    assert lower == F(-2)
    assert abs(float(lower) - _exact_diagonalization_ground(hamiltonian)) < 1e-9
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -2, [half], method="missing-block"))


def _hermitian_certificate_test(validators) -> None:
    # Y from the basis {X, Z}: Y = -i X Z needs an imaginary Gram entry.
    # G = [[1/2, i/2], [-i/2, 1/2]] expands to I + Y, so Y >= -I (tight).
    hamiltonian = H.make_hamiltonian(
        ["0"], [(1, "Y")], family="single-y", geometry={"kind": "single-site"},
        boundary="open", parameters={})
    problem = SDP.compile_sdp_problem(hamiltonian, gram_bases=[["X", "Z"]])
    validators[SDP.PROBLEM_SCHEMA].validate(problem)
    y_row = next(row for row in problem["body"]["coefficient_constraints"]
                 if row["pauli_word"] == "Y")
    assert y_row["gram_terms"] == [{
        "block": 0, "row": 0, "column": 1, "part": "imaginary",
        "coefficient": {"numerator": 2, "denominator": 1}}]
    real = [[F(1, 2), F(0)], [F(0), F(1, 2)]]
    imaginary = [[F(0), F(1, 2)], [F(-1, 2), F(0)]]
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real], imaginary_parts=[imaginary],
        method="hermitian-square")
    lower = _certified(validators, hamiltonian, problem, certificate)
    assert lower == F(-1)
    assert abs(float(lower) - _exact_diagonalization_ground(hamiltonian)) < 1e-9
    # The conjugate certificate proves -Y >= -I, not Y >= -I.
    conjugate = SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real],
        imaginary_parts=[[[F(0), F(-1, 2)], [F(1, 2), F(0)]]], method="conjugate")
    _rejected(hamiltonian, problem, conjugate, failing_check="pauli_coefficient_identity_exact")
    # A real-only Gram over {X, Z} cannot produce Y at all.
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real], method="real-only"),
        failing_check="pauli_coefficient_identity_exact")
    # Imaginary entries too large for positivity: [[1/2, i], [-i, 1/2]] has -1/2.
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real],
        imaginary_parts=[[[F(0), F(1)], [F(-1), F(0)]]], method="not-psd"),
        failing_check="gram_matrices_exact_psd")
    # Non-antisymmetric imaginary parts and malformed shapes are typed rejections.
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real],
        imaginary_parts=[[[F(0), F(1, 2)], [F(1, 2), F(0)]]], method="malformed"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real], imaginary_parts=[], method="missing"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real], imaginary_parts=[[F(0), F(1)]], method="flat"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [[F(1, 2), F(1, 2)]], method="flat-real"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, real, method="rows-not-blocks"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [[[0.5, 0], [0, 0.5]]], method="float"))
    broken = copy.deepcopy(certificate)
    broken["body"]["gram_matrices"][0]["imaginary_part"][1][0] = H.rational_json("1/2")
    _refresh(broken, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, broken, failing_check="certificate_bindings_replayed")
    # Weight-one basis for two-site XX + YY + ZZ reaches the same exact -3
    # through an explicit Hermitian Gram over weight-one words, on top of the
    # imaginary variables the compiler exposes for anticommuting pairs.
    heisenberg = H.heisenberg_chain(2)
    weight1 = SDP.compile_sdp_problem(heisenberg, pauli_weight_max=1)
    imaginary_words = {
        row["pauli_word"] for row in weight1["body"]["coefficient_constraints"]
        if any(term["part"] == "imaginary" for term in row["gram_terms"])}
    assert {"XI", "YI", "ZI", "IX", "IY", "IZ"} <= imaginary_words
    assert {"XX", "YY", "ZZ"} <= {
        row["pauli_word"] for row in weight1["body"]["coefficient_constraints"]
        if any(term["part"] == "real" for term in row["gram_terms"])}


def _certificate_mutation_test(validators) -> None:
    hamiltonian = H.transverse_field_ising_chain(3)
    problem, certificate = SDP.build_termwise_certificate(hamiltonian)

    changed = copy.deepcopy(certificate)
    changed["body"]["lower_bound"] = H.rational_json(
        H.parse_rational(changed["body"]["lower_bound"]) + 1)
    _refresh(changed, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, changed, failing_check="pauli_coefficient_identity_exact")

    changed = copy.deepcopy(certificate)
    changed["body"]["gram_matrices"][0]["real_part"][0][0] = H.rational_json(-1)
    _refresh(changed, "certificate_id", SDP.CERTIFICATE_PREFIX)
    receipt = _rejected(hamiltonian, problem, changed, failing_check="gram_matrices_exact_psd")
    validators[SDP.RECEIPT_SCHEMA].validate(receipt)
    assert receipt["body"]["checks"]["certificate_bindings_replayed"] is True

    changed = copy.deepcopy(certificate)
    changed["body"]["optimality_claimed"] = True
    _refresh(changed, "certificate_id", SDP.CERTIFICATE_PREFIX)
    assert not validators[SDP.CERTIFICATE_SCHEMA].is_valid(changed)
    _rejected(hamiltonian, problem, changed, failing_check="certificate_bindings_replayed")

    changed = copy.deepcopy(certificate)
    changed["body"]["authorities"]["scientific_authority"] = True
    _refresh(changed, "certificate_id", SDP.CERTIFICATE_PREFIX)
    assert not validators[SDP.CERTIFICATE_SCHEMA].is_valid(changed)
    _rejected(hamiltonian, problem, changed, failing_check="certificate_bindings_replayed")

    stale = copy.deepcopy(certificate)
    stale["body"]["method"] = "renamed-without-reminting"
    _rejected(hamiltonian, problem, stale, failing_check="certificate_bindings_replayed")

    changed_problem = copy.deepcopy(problem)
    changed_problem["body"]["coefficient_constraints"][0]["right_hand_side"] = H.rational_json(99)
    _refresh(changed_problem, "problem_id", SDP.PROBLEM_PREFIX)
    _rejected(hamiltonian, changed_problem, certificate,
              failing_check="hamiltonian_and_problem_replayed")

    changed_problem = copy.deepcopy(problem)
    changed_problem["body"]["authorities"]["rv1_authority"] = True
    _refresh(changed_problem, "problem_id", SDP.PROBLEM_PREFIX)
    assert not validators[SDP.PROBLEM_SCHEMA].is_valid(changed_problem)
    _rejected(hamiltonian, changed_problem, certificate,
              failing_check="hamiltonian_and_problem_replayed")

    other = H.transverse_field_ising_chain(3, field=2)
    _rejected(other, problem, certificate, failing_check="hamiltonian_and_problem_replayed")
    other_problem, other_certificate = SDP.build_termwise_certificate(other)
    _rejected(hamiltonian, problem, other_certificate,
              failing_check="certificate_bindings_replayed")
    _rejected(hamiltonian, other_problem, certificate,
              failing_check="hamiltonian_and_problem_replayed")

    # Malformed shapes are typed rejections with the failing check recorded.
    for malformed in (None, [], "certificate", {"schema": SDP.CERTIFICATE_SCHEMA},
                      {"schema": SDP.CERTIFICATE_SCHEMA, "certificate_id": 7, "body": []}):
        receipt = _rejected(hamiltonian, problem, malformed,
                            failing_check="certificate_bindings_replayed")
        validators[SDP.RECEIPT_SCHEMA].validate(receipt)
    for malformed in (None, {}, {"schema": SDP.PROBLEM_SCHEMA, "problem_id": None, "body": 1}):
        receipt = _rejected(hamiltonian, malformed, certificate,
                            failing_check="hamiltonian_and_problem_replayed")
        validators[SDP.RECEIPT_SCHEMA].validate(receipt)
    receipt = _rejected("not-a-hamiltonian", problem, certificate)
    assert receipt["body"]["hamiltonian_id"] == "UNAVAILABLE"
    validators[SDP.RECEIPT_SCHEMA].validate(receipt)

    # Implementation failures propagate; they never become a receipt.
    original = SDP.exact_hermitian_psd
    SDP.exact_hermitian_psd = lambda *_args: (_ for _ in ()).throw(RuntimeError("injected"))
    try:
        try:
            SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
        except RuntimeError as exc:
            assert str(exc) == "injected"
        else:
            raise AssertionError("implementation failure was folded into a receipt")
    finally:
        SDP.exact_hermitian_psd = original

    # A receipt is not evidence: a forged receipt does not reproduce under replay.
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    forged = copy.deepcopy(receipt)
    forged["body"]["lower_bound"] = H.rational_json(0)
    _refresh(forged, "receipt_id", SDP.RECEIPT_PREFIX)
    _expect_rejected(lambda: SDP.replay_lower_bound_receipt(
        forged, hamiltonian, problem, certificate))

    upper = SDP.build_variational_upper_candidate(
        hamiltonian, 0, method="control", evidence_binding="control")
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, changed_problem, certificate, upper))


def _bracket_test(validators) -> None:
    hamiltonian = H.make_hamiltonian(
        ["0"], [(-1, "Z")], family="one-qubit-z",
        geometry={"kind": "single-site"}, boundary="open", parameters={"h": 1})
    problem, certificate = SDP.build_termwise_certificate(hamiltonian)
    upper = SDP.certify_computational_basis_upper(hamiltonian, [0])
    bracket = SDP.build_ground_energy_bracket(hamiltonian, problem, certificate, upper)
    _validate_all(validators, upper, bracket)
    assert bracket["body"]["status"] == SDP.STATUS_BRACKET
    assert H.parse_rational(bracket["body"]["width"]) == 0
    assert all(value is False for value in bracket["body"]["authorities"].values())

    # Exact product-state expectations on a two-site TFIM.
    tfim = H.transverse_field_ising_chain(2, interaction=1, field="1/3")
    assert H.parse_rational(SDP.certify_computational_basis_upper(
        tfim, [0, 0])["body"]["upper_value"]) == F(-1)
    assert H.parse_rational(SDP.certify_computational_basis_upper(
        tfim, [0, 1])["body"]["upper_value"]) == F(1)
    _expect_rejected(lambda: SDP.certify_computational_basis_upper(tfim, [0]))
    _expect_rejected(lambda: SDP.certify_computational_basis_upper(tfim, [0, 2]))
    _expect_rejected(lambda: SDP.certify_computational_basis_upper(tfim, [0, True]))

    forged_upper = copy.deepcopy(upper)
    forged_upper["body"]["upper_value"] = H.rational_json(0)
    _refresh(forged_upper, "upper_evidence_id", SDP.UPPER_PREFIX)
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, forged_upper))

    relabeled = copy.deepcopy(upper)
    relabeled["body"]["grade"] = SDP.GRADE_ESTIMATE
    _refresh(relabeled, "upper_evidence_id", SDP.UPPER_PREFIX)
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, relabeled))

    estimate = SDP.build_variational_upper_candidate(
        hamiltonian, "-999/1000", method="DMRG-ITensor-untrusted",
        evidence_binding="run-sha256:" + "1" * 64)
    estimate_bracket = SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, estimate)
    _validate_all(validators, estimate, estimate_bracket)
    assert estimate_bracket["body"]["status"] == SDP.STATUS_LOWER_WITH_ESTIMATE

    promoted = copy.deepcopy(estimate)
    promoted["body"]["grade"] = SDP.GRADE_CERTIFIED
    promoted["body"]["normalization_and_expectation_enclosure_replayed"] = True
    _refresh(promoted, "upper_evidence_id", SDP.UPPER_PREFIX)
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, promoted))
    promoted["body"]["authorities"]["rv1_authority"] = True
    assert not validators[SDP.UPPER_SCHEMA].is_valid(promoted)

    inconsistent = SDP.build_variational_upper_candidate(
        hamiltonian, -2, method="mutated-DMRG", evidence_binding="mutation")
    inconsistent_bracket = SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, inconsistent)
    validators[SDP.BRACKET_SCHEMA].validate(inconsistent_bracket)
    assert inconsistent_bracket["body"]["status"] == SDP.STATUS_INCONSISTENT
    assert H.parse_rational(inconsistent_bracket["body"]["width"]) == F(-1)

    # Two certified endpoints can never cross; that is an implementation error.
    assert SDP.bracket_status(F(-1), F(-1), SDP.GRADE_CERTIFIED) == SDP.STATUS_BRACKET
    assert SDP.bracket_status(F(-1), F(0), SDP.GRADE_ESTIMATE) == SDP.STATUS_LOWER_WITH_ESTIMATE
    try:
        SDP.bracket_status(F(-1), F(-2), SDP.GRADE_CERTIFIED)
    except SDP.SDPGroundEnergyContradiction:
        pass
    else:
        raise AssertionError("certified contradiction was reported as a status")
    _expect_rejected(lambda: SDP.bracket_status(F(-1), F(0), "UNKNOWN_GRADE"))

    other = H.make_hamiltonian(
        ["0"], [(-2, "Z")], family="other", geometry={"kind": "single-site"},
        boundary="open", parameters={"h": 2})
    mismatched = SDP.build_variational_upper_candidate(
        other, -2, method="other", evidence_binding="other")
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(
        hamiltonian, problem, certificate, mismatched))
    _expect_rejected(lambda: SDP.build_variational_upper_candidate(
        hamiltonian, -1.0, method="float", evidence_binding="float"))
    _expect_rejected(lambda: SDP.build_variational_upper_candidate(
        hamiltonian, -1, method="", evidence_binding="x"))


def main() -> None:
    validators = _validators()
    _psd_test()
    _basis_test(validators)
    _common_model_certificate_test(validators)
    _nontermwise_certificate_test(validators)
    _hermitian_certificate_test(validators)
    _certificate_mutation_test(validators)
    _bracket_test(validators)
    print(
        "sdp_ground_energy_candidate_test: PASS models=10 exact_hermitian_psd=true "
        "coefficient_replay=true tight_and_nontermwise_controls=true "
        "dmrg_estimate_not_certified=true implementation_failures_propagate=true "
        "authorities=false")


if __name__ == "__main__":
    main()
