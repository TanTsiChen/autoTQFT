#!/usr/bin/env python3
"""Exact SDP replay, common-model, Hermitian-Gram, scope, field, and bracket controls (v2)."""

from __future__ import annotations

import copy
from fractions import Fraction
from pathlib import Path

import jsonschema
import numpy as np

import canonical_identity as CI
import exact_real_field_candidate as RF
import fermion_hamiltonian_candidate as FH
import pauli_hamiltonian_candidate as H
import sdp_ground_energy_candidate as SDP


ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    H.SCHEMA: "exact_pauli_hamiltonian_v2_candidate.schema.json",
    SDP.PROBLEM_SCHEMA: "sdp_ground_energy_problem_v2_candidate.schema.json",
    SDP.CERTIFICATE_SCHEMA: "sdp_dual_certificate_v2_candidate.schema.json",
    SDP.RECEIPT_SCHEMA: "sdp_lower_bound_receipt_v2_candidate.schema.json",
    SDP.UPPER_SCHEMA: "variational_ground_energy_upper_v2_candidate.schema.json",
    SDP.BRACKET_SCHEMA: "ground_energy_bracket_v2_candidate.schema.json",
    SDP.PARTICLE_SOS_PROBLEM_SCHEMA: "sdp_particle_sos_problem_v1_candidate.schema.json",
    SDP.PARTICLE_SOS_CERTIFICATE_SCHEMA: "sdp_particle_sos_certificate_v1_candidate.schema.json",
    SDP.PARTICLE_SOS_RECEIPT_SCHEMA: "sdp_particle_sos_receipt_v1_candidate.schema.json",
    SDP.KRYLOV_PROBLEM_SCHEMA: "sdp_krylov_sos_problem_v1_candidate.schema.json",
    SDP.KRYLOV_CERTIFICATE_SCHEMA: "sdp_krylov_sos_certificate_v1_candidate.schema.json",
    SDP.KRYLOV_RECEIPT_SCHEMA: "sdp_krylov_sos_receipt_v1_candidate.schema.json",
}
F = Fraction
Q = H.RATIONAL_FIELD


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


def _dense(hamiltonian) -> np.ndarray:
    """Floating-point cross-check only; never evidence."""
    field = H.hamiltonian_field(hamiltonian)
    site_count = len(hamiltonian["body"]["subject"]["site_labels"])
    matrix = np.zeros((2 ** site_count, 2 ** site_count), dtype=complex)
    for term in hamiltonian["body"]["subject"]["terms"]:
        operator = np.array([[1]], dtype=complex)
        for symbol in term["pauli_word"]:
            operator = np.kron(operator, _MATRICES[symbol])
        matrix += H.parse_scalar(term["coefficient"], field).to_float() * operator
    assert np.max(np.abs(matrix - matrix.conjugate().T)) < 1e-12
    return matrix


def _exact_diagonalization_ground(hamiltonian) -> float:
    return float(np.linalg.eigvalsh(_dense(hamiltonian))[0])


def _sector_ground(hamiltonian, scope) -> float:
    matrix = _dense(hamiltonian)
    labels = hamiltonian["body"]["subject"]["site_labels"]
    n = len(labels)
    selected = {labels.index(label) for label in scope["number_operator"]["site_labels"]}
    rows = [b for b in range(2 ** n)
            if sum((b >> (n - 1 - k)) & 1 for k in selected) == scope["particle_number"]]
    return float(np.linalg.eigvalsh(matrix[np.ix_(rows, rows)])[0])


def _refresh(document, id_field, prefix) -> None:
    document[id_field] = prefix + CI.iterative_canonical_sha256(document["body"])


def _expect_rejected(callback) -> None:
    try:
        callback()
    except (SDP.SDPGroundEnergyRejected, H.PauliHamiltonianRejected, RF.ExactRealFieldRejected):
        return
    raise AssertionError("invalid SDP evidence was accepted")


def _validate_all(validators, *documents) -> None:
    for document in documents:
        validators[document["schema"]].validate(document)


def _lower(receipt, hamiltonian):
    return H.parse_scalar(receipt["body"]["lower_bound"], H.hamiltonian_field(hamiltonian))


def _certified(validators, hamiltonian, problem, certificate, *, reference=None):
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    _validate_all(validators, hamiltonian, problem, certificate, receipt)
    assert receipt["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER, receipt["body"]
    assert all(receipt["body"]["checks"].values())
    assert all(value is False for value in receipt["body"]["authorities"].values())
    lower = _lower(receipt, hamiltonian)
    ground = _exact_diagonalization_ground(hamiltonian) if reference is None else reference
    assert lower.to_float() <= ground + 1e-10, (lower.to_float(), ground)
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
    identity2 = [[F(1), F(0)], [F(0), F(1)]]
    assert SDP.exact_hermitian_psd(identity2, [[F(0), F(1)], [F(-1), F(0)]])
    assert not SDP.exact_hermitian_psd(identity2, [[F(0), F(2)], [F(-2), F(0)]])
    assert SDP.exact_hermitian_psd(identity2, [[F(0), F(0)], [F(0), F(0)]])
    assert not SDP.exact_hermitian_psd(identity2, [[F(0), F(1)], [F(1), F(0)]])
    assert not SDP.exact_hermitian_psd(identity2, [[F(0), F(1)]])
    # Sparse (arrow) matrices take the minimum-degree path.
    size = 40
    arrow = [[F(0)] * size for _ in range(size)]
    arrow[0][0] = F(size - 1, 2)
    for j in range(1, size):
        arrow[j][j] = F(1, 2)
        arrow[0][j] = arrow[j][0] = F(1, 2)          # sum of rank-one blocks [[1/2,1/2],[1/2,1/2]]: PSD, singular
    assert SDP.exact_rational_psd(arrow)
    arrow[0][0] = F(size - 1, 2) - F(1, 1000)        # slightly below the Schur threshold: not PSD
    assert not SDP.exact_rational_psd(arrow)
    arrow[0][0] = F(size, 2)                          # strictly above: PSD
    assert SDP.exact_rational_psd(arrow)
    arrow[5][5] = F(-1, 2)
    assert not SDP.exact_rational_psd(arrow)
    # Exact PSD over QQ(sqrt 2): [[1, r], [r, 1]] is PSD iff |r| <= 1.
    K = RF.quadratic_field(2)
    r2 = K.sqrt_of_radicand(1)
    one, zero = K.one(), K.zero()
    assert SDP.exact_rational_psd([[one, r2 / 2], [r2 / 2, one]])
    assert not SDP.exact_rational_psd([[one, r2], [r2, one]])
    assert SDP.exact_rational_psd([[r2, one], [one, r2 / 2]])            # det = 1 - 1 = 0, PSD
    assert not SDP.exact_rational_psd([[r2, one], [one, (r2 - 1) / 2]])  # det < 0
    assert SDP.exact_hermitian_psd([[one, zero], [zero, one]], [[zero, r2 / 2], [-r2 / 2, zero]])
    assert not SDP.exact_hermitian_psd([[one, zero], [zero, one]], [[zero, r2], [-r2, zero]])


def _hermitian_phase_gauge_test() -> None:
    from itertools import product
    # Exact PSD and indefinite controls for every diagonal i-phase assignment,
    # including zero rows and disconnected components.
    for diagonal, expected in ((F(4), True), (F(0), False)):
        base = [[diagonal if r == c else F(1) if (r < 3 and c < 3) else F(0)
                 for c in range(4)] for r in range(4)]
        for parities in product((0, 1), repeat=4):
            real = [[base[r][c] if parities[r] == parities[c] else F(0)
                     for c in range(4)] for r in range(4)]
            imaginary = [[base[r][c] * (1 if parities[c] else -1)
                          if parities[r] != parities[c] else F(0)
                          for c in range(4)] for r in range(4)]
            assert SDP.exact_hermitian_psd(real, imaginary) is expected
    # A mixed real/imaginary entry and an inconsistent imaginary triangle
    # require the complete embedding, not rejection or a dropped component.
    for off_real, off_imaginary in (
        ([[0, 1], [1, 0]], [[0, 1], [-1, 0]]),
        ([[0, 0, 0], [0, 0, 0], [0, 0, 0]], [[0, 1, 1], [-1, 0, 1], [-1, -1, 0]]),
    ):
        n = len(off_real)
        for diagonal, expected in ((F(4), True), (F(1), False)):
            real = [[diagonal if r == c else F(off_real[r][c]) for c in range(n)] for r in range(n)]
            imaginary = [[F(v) for v in row] for row in off_imaginary]
            embedded = [real[r] + [-v for v in imaginary[r]] for r in range(n)]
            embedded += [imaginary[r] + real[r] for r in range(n)]
            assert SDP.exact_rational_psd(embedded) is expected
            assert SDP.exact_hermitian_psd(real, imaginary) is expected


def _interval_psd_test() -> None:
    import random
    rng = random.Random(19071)
    for field in (Q, RF.quadratic_field(2), RF.pentagonal_trigonometric_field()):
        n = 5
        root = field.sqrt_of_radicand(field.depth) if field.depth else field.one()
        a = [[field.embed(rng.randint(-3, 3)) + root * F(rng.randint(-2, 2), 7)
              for _ in range(n)] for _ in range(n)]
        gram = [[sum((a[k][r] * a[k][c] for k in range(n)), field.zero()) +
                 (field.embed(F(1, 2 ** 40)) if r == c else field.zero()) for c in range(n)] for r in range(n)]
        assert SDP.exact_rational_psd(gram) and SDP._interval_psd(gram) is True
        gram[0][1] = gram[1][0] = field.embed(100000)
        assert not SDP.exact_rational_psd(gram) and SDP._interval_psd(gram) is False
    # Qualify the activated size range against the retained fraction-free
    # implementation on the exact same bytes, not floating eigenvalues.
    n = 26
    a = [[F(rng.randint(-3, 3), 7) for _ in range(n)] for _ in range(n)]
    dense = [[sum(a[k][r] * a[k][c] for k in range(n)) + (F(1, 2 ** 40) if r == c else 0)
              for c in range(n)] for r in range(n)]
    singular = [[F(1) for _ in range(n)] for _ in range(n)]
    unresolved_negative = copy.deepcopy(singular)
    unresolved_negative[-1][-1] -= F(1, 2 ** 300)
    indefinite = copy.deepcopy(dense)
    indefinite[0][1] = indefinite[1][0] = F(100000)
    original = SDP._interval_psd
    for matrix in (dense, singular, indefinite, unresolved_negative):
        try:
            SDP._interval_psd = lambda *_: None
            baseline = SDP.exact_rational_psd(matrix)
        finally:
            SDP._interval_psd = original
        assert SDP.exact_rational_psd(matrix) == baseline
        interval = original(matrix)
        assert interval is None or interval == baseline
    # No numerical tolerance can turn an unresolved near-zero pivot into a
    # verdict. Singular PSD and tiny negative Schur complements fall back.
    for epsilon in (F(0), F(-1, 2 ** 300)):
        matrix = [[F(1), F(1)], [F(1), F(1) + epsilon]]
        assert SDP._interval_psd(matrix) is None
        assert SDP.exact_rational_psd(matrix) == (epsilon == 0)
    assert SDP._interval_psd([[F(0), F(1)], [F(1), F(0)]]) is None


def _interval_hermitian_psd_test() -> None:
    import random
    rng = random.Random(41329)
    for field,n in ((Q,13),(RF.quadratic_field(2),5),(RF.pentagonal_trigonometric_field(),4)):
        root = field.sqrt_of_radicand(field.depth) if field.depth else field.one()
        a = [[field.embed(rng.randint(-3,3))+root*F(rng.randint(-2,2),7)
              for _ in range(n)] for _ in range(n)]
        b = [[field.embed(F(rng.randint(-4,4),5)) for _ in range(n)] for _ in range(n)]
        real = [[sum((a[k][r]*a[k][c]+b[k][r]*b[k][c] for k in range(n)),field.zero())+
                 (field.embed(F(1,2**40)) if r==c else field.zero()) for c in range(n)] for r in range(n)]
        imaginary = [[sum((a[k][r]*b[k][c]-b[k][r]*a[k][c] for k in range(n)),field.zero())
                      for c in range(n)] for r in range(n)]
        for negative in (False,True):
            re = copy.deepcopy(real)
            if negative:re[0][1] = re[1][0] = field.embed(100000)
            embedded = [list(re[r])+[-v for v in imaginary[r]] for r in range(n)] + \
                       [list(imaginary[r])+list(re[r]) for r in range(n)]
            # Independent representation and complete fraction-free arithmetic,
            # disabling the old real interval acceleration for qualification.
            old = SDP._interval_psd
            try:
                SDP._interval_psd = lambda *_args,**_kwargs:None
                baseline = SDP.exact_rational_psd(embedded)
            finally:SDP._interval_psd = old
            assert baseline == (not negative)
            assert SDP._interval_hermitian_psd(re,imaginary) == baseline
            assert SDP.exact_hermitian_psd(re,imaginary) == baseline
    # Mixed complex rank-one matrices force a true complete fallback, including
    # a negative Schur complement too small for either interval precision.
    n = 13
    real = [[F((r+1)*(c+1)+(-1)**(r+c)) for c in range(n)] for r in range(n)]
    imaginary = [[F((r+1)*(-1)**c-(-1)**r*(c+1)) for c in range(n)] for r in range(n)]
    for epsilon in (F(0),F(-1,2**300)):
        re = copy.deepcopy(real);re[-1][-1] += epsilon
        assert SDP._interval_hermitian_psd(re,imaginary) is None
        assert SDP._interval_hermitian_psd(re,imaginary,256) is None
        assert SDP.exact_hermitian_psd(re,imaginary) == (epsilon==0)
    re = [[F(2 if r==c else 0) for c in range(2)] for r in range(2)]
    im = [[F(0),F(1)],[-F(1),F(0)]]
    def failed_observer(message): raise OSError("injected complex interval observer failure")
    assert SDP._interval_hermitian_psd(re,im,progress=failed_observer) is True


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
    assert support["body"]["energy_scope"] == SDP.global_scope()
    assert support["body"]["constraint_operators"] == []
    assert all(row["multiplier_coefficients"] == [] for row in support["body"]["coefficient_constraints"])
    assert weight1["body"]["basis_policy"]["pauli_weight_max"] == 1
    assert weight1["body"]["basis_policy"]["basis_word_count"] == 10
    assert weight2["body"]["basis_policy"]["basis_word_count"] == 37
    assert len(explicit["body"]["gram_blocks"]) == 2
    assert len({support["problem_id"], weight1["problem_id"],
                weight2["problem_id"], explicit["problem_id"]}) == 4
    for problem in (support, weight1, weight2, explicit):
        SDP.validate_sdp_problem(problem, hamiltonian)
        represented = {
            row["pauli_word"] for row in problem["body"]["coefficient_constraints"]
            if row["gram_terms"]}
        assert {term["pauli_word"] for term in hamiltonian["body"]["subject"]["terms"]} <= represented
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        H.heisenberg_chain(2), gram_bases=[["II", "XX"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        hamiltonian, gram_bases=[["III"]], pauli_weight_max=1))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, gram_bases=[["III", "XX"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, gram_bases=[["III", "III"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, gram_bases=[[]]))
    relabeled = copy.deepcopy(weight1)
    relabeled["body"]["basis_policy"]["kind"] = SDP.BASIS_POLICY_EXPLICIT
    relabeled["body"]["basis_policy"]["pauli_weight_max"] = None
    _refresh(relabeled, "problem_id", SDP.PROBLEM_PREFIX)
    SDP.validate_sdp_problem(relabeled, hamiltonian)
    validators[SDP.PROBLEM_SCHEMA].validate(relabeled)
    assert relabeled["problem_id"] != weight1["problem_id"]
    _, support_certificate = SDP.build_termwise_certificate(hamiltonian, support)
    assert SDP.verify_sdp_certificate(
        hamiltonian, relabeled, support_certificate)["body"]["status"] == SDP.STATUS_REJECTED
    changed = copy.deepcopy(weight1)
    changed["body"]["basis_policy"]["pauli_weight_max"] = 2
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))
    changed = copy.deepcopy(support)
    changed["body"]["basis_policy"]["kind"] = "hamiltonian-support-closure"
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    assert not validators[SDP.PROBLEM_SCHEMA].is_valid(changed)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))
    _expect_rejected(lambda: SDP.build_termwise_certificate(hamiltonian, weight1))
    # The energy scope is a problem coordinate: a forged scope does not replay.
    changed = copy.deepcopy(support)
    changed["body"]["energy_scope"] = {"kind": "global-ground-energy", "extra": 1}
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    assert not validators[SDP.PROBLEM_SCHEMA].is_valid(changed)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))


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
        assert certificate["body"]["multipliers"] == []
        _certified(validators, hamiltonian, problem, certificate)
    for hamiltonian, expected in ((models["toric"], F(-8)), (models["cluster"], F(-2)),
                                  (H.cluster_chain(4, boundary="periodic"), F(-4))):
        problem, certificate = SDP.build_termwise_certificate(hamiltonian)
        lower = _certified(validators, hamiltonian, problem, certificate)
        assert lower == expected
        assert abs(lower.to_float() - _exact_diagonalization_ground(hamiltonian)) < 1e-9


def _nontermwise_certificate_test(validators) -> None:
    hamiltonian = H.heisenberg_chain(2)
    problem = SDP.compile_sdp_problem(hamiltonian)
    assert problem["body"]["gram_blocks"][0]["basis_words"] == ["II", "XX", "YY", "ZZ"]
    vector = [F(3), F(1), F(1), F(1)]
    gram = [[left * right / 4 for right in vector] for left in vector]
    tight = SDP.build_gram_certificate(
        hamiltonian, problem, -3, [gram], method="symmetric-projector-square")
    lower = _certified(validators, hamiltonian, problem, tight)
    assert lower == F(-3)
    _, termwise = SDP.build_termwise_certificate(hamiltonian, problem)
    assert H.parse_rational(termwise["body"]["lower_bound"]) == F(-3)
    assert termwise["certificate_id"] != tight["certificate_id"]
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, "-29/10", [gram], method="over-claim"),
        failing_check="pauli_coefficient_identity_exact")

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
    assert lower.to_float() < ground < lower.to_float() + F(1, 100)
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, "-7/5", [gram], method="impossible"),
        failing_check="pauli_coefficient_identity_exact")

    hamiltonian = H.make_hamiltonian(
        ["0", "1"], [(1, "XX"), (1, "ZZ")], family="xx-plus-zz",
        geometry={"kind": "pair"}, boundary="open", parameters={})
    problem = SDP.compile_sdp_problem(hamiltonian, gram_bases=[["II", "XX"], ["II", "ZZ"]])
    half = [[F(1, 2), F(1, 2)], [F(1, 2), F(1, 2)]]
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, -2, [half, half], method="two-block-squares")
    lower = _certified(validators, hamiltonian, problem, certificate)
    assert lower == F(-2)
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -2, [half], method="missing-block"))


def _hermitian_certificate_test(validators) -> None:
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
    conjugate = SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real],
        imaginary_parts=[[[F(0), F(-1, 2)], [F(1, 2), F(0)]]], method="conjugate")
    _rejected(hamiltonian, problem, conjugate, failing_check="pauli_coefficient_identity_exact")
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real], method="real-only"),
        failing_check="pauli_coefficient_identity_exact")
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real],
        imaginary_parts=[[[F(0), F(1)], [F(-1), F(0)]]], method="not-psd"),
        failing_check="gram_matrices_exact_psd")
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real],
        imaginary_parts=[[[F(0), F(1, 2)], [F(1, 2), F(0)]]], method="malformed"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [real], imaginary_parts=[], method="missing"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [[F(1, 2), F(1, 2)]], method="flat-real"))
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -1, [[[0.5, 0], [0, 0.5]]], method="float"))
    broken = copy.deepcopy(certificate)
    broken["body"]["gram_matrices"][0]["imaginary_part"][1][0] = H.rational_json("1/2")
    _refresh(broken, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, broken, failing_check="certificate_bindings_replayed")
    heisenberg = H.heisenberg_chain(2)
    weight1 = SDP.compile_sdp_problem(heisenberg, pauli_weight_max=1)
    imaginary_words = {
        row["pauli_word"] for row in weight1["body"]["coefficient_constraints"]
        if any(term["part"] == "imaginary" for term in row["gram_terms"])}
    assert {"XI", "YI", "ZI", "IX", "IY", "IZ"} <= imaginary_words


def _hard_core_boson_ring(n=4, t="1", V="2"):
    t, V = F(t), F(V)
    terms = []
    for i in range(n):
        j = (i + 1) % n
        terms += [(-t / 2, H.pauli_word(n, {i: "X", j: "X"})), (-t / 2, H.pauli_word(n, {i: "Y", j: "Y"}))]
        terms += [(V / 4, H.pauli_word(n, {})), (-V / 4, H.pauli_word(n, {i: "Z"})),
                  (-V / 4, H.pauli_word(n, {j: "Z"})), (V / 4, H.pauli_word(n, {i: "Z", j: "Z"}))]
    return H.make_hamiltonian([str(i) for i in range(n)], terms, family="hard-core-boson-ring",
                              geometry={"kind": "ring", "sites": n}, boundary="periodic",
                              parameters={"t": t, "V": V})


def _separated_sector(hamiltonian, minimum_gap=0.05):
    """A particle number whose sector minimum lies strictly above the global minimum (half filling first)."""
    global_ground = _exact_diagonalization_ground(hamiltonian)
    site_count = len(hamiltonian["body"]["subject"]["site_labels"])
    for number in [site_count // 2] + [k for k in range(site_count + 1) if k != site_count // 2]:
        scope = SDP.u1_sector_scope(hamiltonian, number)
        if _sector_ground(hamiltonian, scope) > global_ground + minimum_gap:
            return number, scope
    raise AssertionError("no sector of this model is separated from the global minimum")


def _u1_charge_basis_test(validators) -> None:
    hamiltonian = _hard_core_boson_ring(4)
    scope = SDP.u1_sector_scope(hamiltonian, 2)
    ordinary = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=scope, pauli_weight_max=2)
    charged = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=scope, pauli_weight_max=2,
        u1_charge_graded=True)
    _validate_all(validators, ordinary, charged)
    assert ordinary["body"]["basis_policy"]["basis_word_count"] == 67
    assert charged["body"]["basis_policy"] == {
        "kind": SDP.BASIS_POLICY_U1_CHARGE_WEIGHT,
        "explicit_finite_proposition": True,
        "hidden_truncation_applied": False,
        "pauli_weight_max": 2,
        "basis_word_count": 67,
    }
    blocks = charged["body"]["gram_blocks"]
    assert [len(block["basis_words"]) for block in blocks] == [6, 16, 23, 16, 6]
    assert [SDP.u1_charge(block["basis_words"][0]) for block in blocks] == [-2, -1, 0, 1, 2]
    assert all(len({SDP.u1_charge(word) for word in block["basis_words"]}) == 1
               for block in blocks)
    expansion = SDP.uniform_gram_diagonal_expansion(charged, hamiltonian)
    field = H.hamiltonian_field(hamiltonian)
    assert expansion == {"IIII": (field.embed(33), field.zero())}
    # The forward and inverse local changes of basis replay exactly.
    plus = SDP.gram_basis_operator("+III", field, charge_graded=True)
    assert plus == {"XIII": (field.embed(F(1, 2)), field.zero()),
                    "YIII": (field.zero(), field.embed(F(-1, 2)))}
    assert SDP.pauli_word_in_u1_basis("XIII", [0, 1, 2, 3], field) == {
        "+III": (field.one(), field.zero()), "-III": (field.one(), field.zero())}
    # Global grading also requires exact full-site U(1) invariance, but adds
    # no number-sector equation. Number localization remains sector-only.
    global_charged = SDP.compile_sdp_problem(hamiltonian,pauli_weight_max=2,u1_charge_graded=True)
    _validate_all(validators,global_charged)
    assert global_charged["body"]["energy_scope"] == SDP.global_scope()
    assert global_charged["body"]["constraint_operators"] == []
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        hamiltonian,pauli_weight_max=2,u1_charge_graded=True,number_localizing=True))
    nonconserving = H.xy_chain(2, jx=1, jy=2)
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        nonconserving,pauli_weight_max=1,u1_charge_graded=True))
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        nonconserving, energy_scope=SDP.u1_sector_scope(nonconserving, 1),
        pauli_weight_max=1, u1_charge_graded=True))
    subset_hamiltonian = H.make_hamiltonian(
        ["0", "1"], [(1, "ZI"), (1, "IX")], family="subset-u1",
        geometry={"kind": "pair"}, boundary="open", parameters={})
    subset_scope = SDP.u1_sector_scope(subset_hamiltonian, 1, site_labels=["0"])
    subset_problem = SDP.compile_sdp_problem(
        subset_hamiltonian, energy_scope=subset_scope, pauli_weight_max=1,
        u1_charge_graded=True)
    _validate_all(validators, subset_problem)
    assert [len(block["basis_words"]) for block in subset_problem["body"]["gram_blocks"]] == [1, 5, 1]
    assert SDP.uniform_gram_diagonal_expansion(subset_problem, subset_hamiltonian) == {
        "II": (H.hamiltonian_field(subset_hamiltonian).embed(6),
               H.hamiltonian_field(subset_hamiltonian).zero())}
    # Caller-explicit fixed-charge blocks support structured algebras such as
    # Jordan--Wigner images of a degree-one fermionic CAR basis.
    explicit_bases = [
        ["-III", "Z-II", "ZZ-I", "ZZZ-"],
        ["IIII", "IIIZ", "IIZI", "IZII", "ZIII"],
        ["+III", "Z+II", "ZZ+I", "ZZZ+"],
    ]
    fermion = FH.spinless_fermion_chain(
        4, hopping_amplitude=1, density_coupling=F(1, 2))
    fermion_pauli, _ = FH.jordan_wigner_hamiltonian(fermion)
    fermion_scope = SDP.u1_sector_scope(fermion_pauli, 2)
    explicit_problem = SDP.compile_sdp_problem(
        fermion_pauli, energy_scope=fermion_scope, gram_bases=explicit_bases,
        u1_charge_graded=True)
    _validate_all(validators, explicit_problem)
    assert explicit_problem["body"]["basis_policy"] == {
        "kind": SDP.BASIS_POLICY_U1_CHARGE_EXPLICIT,
        "explicit_finite_proposition": True,
        "hidden_truncation_applied": False,
        "pauli_weight_max": None,
        "basis_word_count": 13,
    }
    fermion_field = H.hamiltonian_field(fermion_pauli)
    assert SDP.uniform_gram_diagonal_expansion(explicit_problem, fermion_pauli) == {
        "IIII": (fermion_field.embed(9), fermion_field.zero())}
    _expect_rejected(lambda: SDP.compile_sdp_problem(
        fermion_pauli, energy_scope=fermion_scope,
        gram_bases=[["IIII", "+III"]], u1_charge_graded=True))
    changed = copy.deepcopy(charged)
    changed["body"]["gram_blocks"][0]["basis_words"][0] = "X+II"
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))


def _number_localizing_test(validators):
    hamiltonian = _hard_core_boson_ring(4)
    field = H.hamiltonian_field(hamiltonian)
    for selected in (["0", "1", "2", "3"], ["0", "2"]):
        # Test the vanishing polynomials on EVERY computational basis vector
        # for full and subset number operators, at all possible occupations.
        for number in range(len(selected) + 1):
            scope = SDP.u1_sector_scope(hamiltonian, number, site_labels=selected)
            operators = SDP.scope_constraint_operators(scope, hamiltonian, number_localizing=True)
            assert len(operators) == len(selected) + 1
            for state in range(16):
                bits = [(state >> (3 - i)) & 1 for i in range(4)]
                charge = sum(bits[int(label)] for label in selected) - number
                values = [sum(coefficient * (-1) ** sum(bits[i] for i, letter in enumerate(word) if letter == "Z")
                              for word, coefficient in operator.items()) for operator in operators]
                assert values == [field.embed(charge)] + [field.embed(charge * (-1) ** bits[int(label)])
                                                         for label in selected]
    scope = SDP.u1_sector_scope(hamiltonian, 2)
    localized = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope,
                                        pauli_weight_max=1, u1_charge_graded=True, number_localizing=True)
    _validate_all(validators, localized)
    legacy = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope, pauli_weight_max=1, u1_charge_graded=True)
    assert legacy["problem_id"] != localized["problem_id"]
    changed = copy.deepcopy(localized)
    changed["body"]["constraint_operators"][1]["terms"][0]["coefficient"] = H.rational_json(7)
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))
    changed = copy.deepcopy(localized)
    del changed["body"]["number_localizing"]
    _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
    _expect_rejected(lambda: SDP.validate_sdp_problem(changed, hamiltonian))
    _expect_rejected(lambda: SDP.compile_sdp_problem(hamiltonian, number_localizing=True))


def _number_hopping_localizing_test(validators):
    h = _hard_core_boson_ring(4)
    for selected in (["0", "1", "2", "3"], ["0", "2"]):
        for number in range(len(selected) + 1):
            scope = SDP.u1_sector_scope(h, number, site_labels=selected)
            states = [b for b in range(16) if sum((b >> (3 - int(i))) & 1 for i in selected) == number]
            for algebra in ("hard-core-boson", "jordan-wigner-fermion"):
                ops = SDP.scope_constraint_operators(scope, h, number_localizing=True,
                                                      number_hopping_localizing=algebra)
                expected = 1 + len(selected) ** 2
                if len(selected) == 2 and number == 1:
                    expected -= 2       # both hopping localizers are identically zero
                assert len(ops) == expected
                for operator in ops:
                    document = H.make_hamiltonian(["0", "1", "2", "3"],
                        [(coefficient, word) for word, coefficient in operator.items()],
                        family="localizer-control", geometry={}, boundary="open", parameters={})
                    matrix = _dense(document)
                    assert np.array_equal(matrix, matrix.conj().T)
                    assert not np.any(matrix[:, states])   # annihilates vectors, not only diagonal expectations
    scope = SDP.u1_sector_scope(h, 2)
    p = SDP.compile_sdp_problem(h, energy_scope=scope, pauli_weight_max=2,
                               u1_charge_graded=True, number_localizing=True,
                               number_hopping_localizing="hard-core-boson")
    _validate_all(validators, p)
    for mutation in ("algebra", "delete", "flag"):
        changed = copy.deepcopy(p)
        if mutation == "algebra":
            changed["body"]["number_hopping_localizing"] = "jordan-wigner-fermion"
        elif mutation == "delete":
            changed["body"]["constraint_operators"].pop()
        else:
            del changed["body"]["number_hopping_localizing"]
        _refresh(changed, "problem_id", SDP.PROBLEM_PREFIX)
        _expect_rejected(lambda: SDP.validate_sdp_problem(changed, h))
    _expect_rejected(lambda: SDP.compile_sdp_problem(h, energy_scope=scope,
        number_hopping_localizing="hard-core-boson"))
    _expect_rejected(lambda: SDP.compile_sdp_problem(h, energy_scope=scope,
        number_localizing=True, number_hopping_localizing="unsupported"))


def _number_neutral_localizing_test(validators):
    h=_hard_core_boson_ring(4)
    for selected in (["0","1","2","3"],["0","2","3"]):
        for number in range(len(selected)+1):
            scope=SDP.u1_sector_scope(h,number,site_labels=selected)
            states=[b for b in range(16) if sum((b>>(3-int(i)))&1 for i in selected)==number]
            for degree in (1,2,3):
                operators=SDP.scope_constraint_operators(scope,h,number_neutral_degree=degree)
                for op in operators:
                    doc=H.make_hamiltonian(["0","1","2","3"],[(v,w) for w,v in op.items()],
                        family="complete-neutral-localizer",geometry={},boundary="open",parameters={})
                    matrix=_dense(doc)
                    assert np.array_equal(matrix,matrix.conj().T)
                    assert not np.any(matrix[:,states])
                    assert max(SDP.pauli_weight(w) for w in op)<=degree+1
    scope=SDP.u1_sector_scope(h,2)
    p=SDP.compile_sdp_problem(h,energy_scope=scope,pauli_weight_max=2,u1_charge_graded=True,
                              number_neutral_degree=3,sparse_multipliers=True)
    _validate_all(validators,p);SDP.validate_sdp_problem(p,h)
    for mutation in ("delete_operator","degree","legacy_flag"):
        bad=copy.deepcopy(p)
        if mutation=="delete_operator":bad["body"]["constraint_operators"].pop()
        if mutation=="degree":bad["body"]["number_neutral_degree"]=2
        if mutation=="legacy_flag":bad["body"]["number_localizing"]=True
        _refresh(bad,"problem_id",SDP.PROBLEM_PREFIX)
        _expect_rejected(lambda:SDP.validate_sdp_problem(bad,h))
    for degree in (True,0,4,1.5):
        _expect_rejected(lambda:SDP.compile_sdp_problem(h,energy_scope=scope,number_neutral_degree=degree))
    _expect_rejected(lambda:SDP.compile_sdp_problem(h,number_neutral_degree=3))


def _particle_sos_exact_test(validators):
    from itertools import combinations
    T=RF.pentagonal_trigonometric_field();z=T.zero();o=T.one()
    phase=T.sqrt_of_radicand(2)/4
    h=H.make_hamiltonian(["a","b","c","d"],
        [(o/7,"IIII"),(o/3,"ZIII"),(-o/5,"IIIZ"),(o/2,"ZZII"),
         (o/3,"XIIX"),(o/3,"YIIY"),(phase/4,"XIIY"),(-phase/4,"YIIX"),
         (-o/2,"IXXI"),(-o/2,"IYYI")],
        family="particle-SOS-qualification",geometry={},boundary="custom-finite",parameters={},coefficient_field=T)
    scope=SDP.u1_sector_scope(h,2);p=SDP.compile_particle_sos_problem(h,energy_scope=scope)
    cert=SDP.build_particle_sos_certificate(h,p,F(-10))
    receipt=SDP.verify_particle_sos_certificate(h,p,cert)
    assert receipt["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
    for doc in (p,cert,receipt): validators[doc["schema"]].validate(doc)
    # Every full-sector entry against independent dense tensor products.
    # Site zero is the LEFT tensor factor; asymmetric Z terms pin its order.
    subsets=list(combinations(range(4),2))
    indices=[sum(1<<(3-i) for i in sites) for sites in subsets]
    real,imaginary=SDP.complete_particle_sos_gram(h,energy_scope=scope)
    gram=np.array([[complex(a.to_float(),b.to_float()) for a,b in zip(ar,br)] for ar,br in zip(real,imaginary)])
    assert np.allclose(gram,_dense(h)[np.ix_(indices,indices)],rtol=0,atol=1e-13)
    assert np.max(np.abs(gram-gram.T))>0.1   # catches an otherwise isospectral transpose
    # Independently expand the GLOBAL counting identity in the Pauli algebra.
    # The SOS differs outside N=2; the three binomial factors account for it.
    def scale(op,a): return {w:(a*r,a*i) for w,(r,i) in op.items() if a*r or a*i}
    def add(*ops):
        out={}
        for op in ops:
            for w,(r,i) in op.items():
                a,b=out.get(w,(z,z));out[w]=(a+r,b+i)
        return {w:v for w,v in out.items() if any(v)}
    ident={"IIII":(o,z)}
    number=add(scale(ident,2),*({H.pauli_word(4,{i:"Z"}):(-o/2,z)} for i in range(4)))
    def counting(offset,degree):
        out=ident
        for j in range(degree):
            out=scale(H.pauli_sum_product(out,add(number,scale(ident,-offset-j)),T),o/(j+1))
        return out
    n0=scale(add(ident,{"ZIII":(-o,z)}),o/2)
    n1=scale(add(ident,{"IZII":(-o,z)}),o/2)
    pair=scale(H.pauli_sum_product(n0,n1,T),2)
    constant=o/7+o/3-o/5+o/2
    hsum=H.hamiltonian_pauli_sum(h)
    first=add(hsum,scale(ident,-constant),scale(pair,-o))
    for k in (2,3):
        f0,f1,f2=counting(0,k),counting(1,k-1),counting(2,k-2)
        expected=add(scale(f0,constant+10),H.pauli_sum_product(first,f1,T),H.pauli_sum_product(pair,f2,T))
        real,imaginary=SDP.complete_particle_sos_gram(h,energy_scope=SDP.u1_sector_scope(h,k),lower_bound=-10)
        operators=[SDP.gram_basis_operator(w,T,charge_graded=True) for w in SDP.compile_particle_sos_problem(h,energy_scope=SDP.u1_sector_scope(h,k))["body"]["basis_words"]]
        actual={}
        for r,left in enumerate(operators):
            adjoint={w:(a,-b) for w,(a,b) in left.items()}
            for c,right in enumerate(operators):
                a,b=real[r][c],imaginary[r][c]
                product=H.pauli_sum_product(adjoint,right,T)
                actual=add(actual,{w:(a*x-b*y,a*y+b*x) for w,(x,y) in product.items()})
        assert actual==expected
        assert actual!=add(hsum,scale(ident,10))   # the claimed identity is sector-scoped
    def remint(doc,kind):
        try:return SDP._particle_document(kind,doc["body"])
        except ValueError:return doc   # malformed floats must reach the verifier
    for mutate in (lambda x:x["body"]["basis_words"].pop(),
                   lambda x:x["body"]["number_identities"][0]["polynomial"].pop(),
                   lambda x:x["body"].update(basis_word_count=5),
                   lambda x:x["body"]["number_identities"][0].update(offset=False),
                   lambda x:x["body"]["energy_scope"]["number_operator"].update(occupied_z_eigenvalue=1),
                   lambda x:x["body"].update(basis_word_count=6.0)):
        bad=copy.deepcopy(p);mutate(bad);bad=remint(bad,"problem")
        assert SDP.verify_particle_sos_certificate(h,bad,cert)["body"]["status"]==SDP.STATUS_REJECTED
    for mutate in (lambda x:x["body"]["gram_upper_entries"].pop(),
                   lambda x:x["body"]["gram_upper_entries"].reverse(),
                   lambda x:x["body"]["gram_upper_entries"][0].__setitem__(0,False),
                   lambda x:x["body"]["authorities"].update(scientific_authority=0),
                   lambda x:x["body"].update(lower_bound=0.0),
                   lambda x:x["body"]["authorities"].update(scientific_authority=True)):
        bad=copy.deepcopy(cert);mutate(bad);bad=remint(bad,"certificate")
        assert SDP.verify_particle_sos_certificate(h,p,bad)["body"]["status"]==SDP.STATUS_REJECTED
    transposed=copy.deepcopy(cert)
    for entry in transposed["body"]["gram_upper_entries"]:
        entry[3]=H.scalar_json(-H.parse_scalar(entry[3],T))
    transposed=remint(transposed,"certificate")
    assert SDP.verify_particle_sos_certificate(h,p,transposed)["body"]["status"]==SDP.STATUS_REJECTED
    wrong_id=copy.deepcopy(h);wrong_id["hamiltonian_id"]="exact-pauli-hamiltonian-sha256-"+"0"*64
    assert SDP.verify_particle_sos_certificate(wrong_id,p,cert)["body"]["status"]==SDP.STATUS_REJECTED
    high=SDP.build_particle_sos_certificate(h,p,10)
    assert SDP.verify_particle_sos_certificate(h,p,high)["body"]["status"]==SDP.STATUS_REJECTED
    def fail(_):raise OSError("injected particle SOS observer failure")
    assert SDP.verify_particle_sos_certificate(h,p,cert,progress=fail)==receipt
    original=SDP.exact_hermitian_psd
    try:
        def broken(*a,**kw):raise RuntimeError("injected particle SOS implementation failure")
        SDP.exact_hermitian_psd=broken
        try:SDP.verify_particle_sos_certificate(h,p,cert)
        except RuntimeError:pass
        else:raise AssertionError("implementation failure became a verdict")
    finally:SDP.exact_hermitian_psd=original
    # Pairing, unmatched complex quadratures and higher-support terms refuse.
    for word in ("XXII","XYII","XIZX","XIII"):
        terms=[(H.parse_scalar(t["coefficient"],T),t["pauli_word"]) for t in h["body"]["subject"]["terms"]]
        bad=H.make_hamiltonian(["a","b","c","d"],terms+[(o,word)],family="unsupported-particle-SOS",
             geometry={},boundary="custom-finite",parameters={},coefficient_field=T)
        try:SDP.compile_particle_sos_problem(bad,energy_scope=SDP.u1_sector_scope(bad,2))
        except SDP.SDPGroundEnergyRejected:pass
        else:raise AssertionError("unaccounted Hamiltonian coefficient accepted")
    for bad_scope in (SDP.global_scope(),SDP.u1_sector_scope(h,1),SDP.u1_sector_scope(h,2,site_labels=["a","b","c"])):
        try:SDP.compile_particle_sos_problem(h,energy_scope=bad_scope)
        except SDP.SDPGroundEnergyRejected:pass
        else:raise AssertionError("unsupported particle scope accepted")


def _krylov_sos_exact_test(validators):
    # Q=XX+YY+ZZ satisfies Q^2+2Q-3I=0. Positive beta=4 and
    # alpha=(-1,-1) give this recurrence without any numerical proposal.
    h=H.make_hamiltonian(["0","1"],[(1,w) for w in ("XX","YY","ZZ")],
        family="krylov-exact-pair",geometry={},boundary="open",parameters={})
    scope=SDP.u1_sector_scope(h,1)
    p=SDP.compile_krylov_sos_problem(h,(1,1,2),energy_scope=scope)
    c=SDP.build_krylov_sos_certificate(h,p,1,[F(-1),F(-1)],[F(4)],F(-3000001,1000000))
    r=SDP.verify_krylov_sos_certificate(h,p,c)
    assert r["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
    _validate_all(validators,p,c,r)
    def failed(message):raise OSError("injected Krylov observer failure")
    assert r==SDP.verify_krylov_sos_certificate(h,p,c,progress=failed)
    for mutation in ("above_ground","wrong_annihilator","nonpositive_beta","wrong_scale","incomplete","float"):
        bad=copy.deepcopy(c)
        if mutation=="above_ground":bad["body"]["lower_bound"]=H.rational_json(-2)
        if mutation=="wrong_annihilator":bad["body"]["recurrence_diagonal"][0]=H.rational_json(0)
        if mutation=="nonpositive_beta":bad["body"]["recurrence_lower"][0]=H.rational_json(0)
        if mutation=="wrong_scale":bad["body"]["integer_scale"]=2
        if mutation=="incomplete":bad["body"]["recurrence_lower"].pop()
        if mutation=="float":bad["body"]["lower_bound"]=-3.1
        if mutation!="float":_refresh(bad,"certificate_id",SDP.KRYLOV_CERTIFICATE_PREFIX)
        rejected=SDP.verify_krylov_sos_certificate(h,p,bad)
        assert rejected["body"]["status"]==SDP.STATUS_REJECTED,mutation
        validators[SDP.KRYLOV_RECEIPT_SCHEMA].validate(rejected)
    # A generic tridiagonal exact LDL control exercises the complete rational
    # pivot recurrence independently of the annihilator construction.
    alpha=[F(2),F(3),F(5)];beta=[F(2),F(3)];weights=[F(1),F(1,2),F(1,6)]
    for bound in (F(-1),F(1),F(2),F(6)):
        matrix=[[Q.zero() for _ in alpha] for _ in alpha]
        for i,a in enumerate(alpha):matrix[i][i]=Q.embed(weights[i]*(a-bound))
        for i in range(2):matrix[i][i+1]=matrix[i+1][i]=Q.embed(weights[i])
        assert SDP.krylov_positive_pivots(alpha,beta,bound)==SDP.exact_rational_psd(matrix)
    # Independently expand the SOS identity as univariate coefficient arrays.
    # This checks the last recurrence term and every LDL square, not only roots.
    def add(a,b):
        result=[F(0)]*max(len(a),len(b))
        for i,v in enumerate(a):result[i]+=v
        for i,v in enumerate(b):result[i]+=v
        return result
    def multiply(a,b):return list(np.convolve(np.array(a,dtype=object),np.array(b,dtype=object)))
    polynomials=[[F(1)]]
    for i,value in enumerate(alpha):
        next_poly=multiply([-value,F(1)],polynomials[-1])
        if i:next_poly=add(next_poly,[-beta[i-1]*v for v in polynomials[-2]])
        polynomials.append(next_poly)
    selected=F(-1);rpoly=[F(0)];sos=[F(0)];pivot=None
    for i in range(3):
        rpoly=add(rpoly,[weights[i]*v for v in multiply(polynomials[i],polynomials[i])])
        pivot=alpha[i]-selected-(beta[i-1]/pivot if i else 0)
        q=add(polynomials[i],[v/pivot for v in polynomials[i+1]]) if i<2 else polynomials[i]
        sos=add(sos,[weights[i]*pivot*v for v in multiply(q,q)])
    correction=[weights[-1]*v for v in multiply(polynomials[-2],polynomials[-1])]
    assert multiply([-selected,F(1)],rpoly)==add(sos,correction)
    # Constant shifts and non-unit integer scaling are part of the proof.
    shifted=H.make_hamiltonian(["0","1"],[(F(3,7),"II")]+[(1,w) for w in ("XX","YY","ZZ")],
        family="krylov-shifted-pair",geometry={},boundary="open",parameters={})
    sp=SDP.compile_krylov_sos_problem(shifted,(1,1,2))
    sc=SDP.build_krylov_sos_certificate(shifted,sp,7,[F(-4),F(-4)],[F(196)],F(-18,7)-F(1,10**6))
    sr=SDP.verify_krylov_sos_certificate(shifted,sp,sc)
    assert sr["body"]["status"]==SDP.STATUS_CERTIFIED_LOWER
    _validate_all(validators,sp,sc,sr)
    original=SDP.krylov_pauli_jordan_system
    try:
        def broken(*args,**kwargs):raise RuntimeError("injected Krylov implementation failure")
        SDP.krylov_pauli_jordan_system=broken
        try:SDP.verify_krylov_sos_certificate(h,p,c)
        except RuntimeError:pass
        else:raise AssertionError("Krylov implementation failure became a receipt")
    finally:SDP.krylov_pauli_jordan_system=original


def _sector_witness_bits(site_count, number):
    bits = [0] * site_count
    for k in range(number):
        bits[(2 * k) % site_count if 2 * k < site_count else (2 * k + 1) % site_count] = 1
    assert sum(bits) == number
    return bits


def _sector_scope_test(validators) -> None:
    small = _hard_core_boson_ring(4)
    two = SDP.u1_sector_scope(small, 2)
    assert two == {"kind": "u1-number-sector",
                   "number_operator": {"kind": "occupation-sum", "occupied_z_eigenvalue": -1,
                                       "site_labels": ["0", "1", "2", "3"]},
                   "particle_number": 2}
    assert SDP.scope_invariance_replayed(two, small)
    [operator] = SDP.scope_constraint_operators(two, small)
    # C = N_hat - 2 I = (4/2 - 2) I - sum Z_s / 2 has no identity term here.
    assert set(operator) == {"ZIII", "IZII", "IIZI", "IIIZ"} and all(v == F(-1, 2) for v in operator.values())
    # Six-site ring at half filling: the N = 3 sector minimum is separated from the global minimum.
    hamiltonian = _hard_core_boson_ring(6)
    number, scope = _separated_sector(hamiltonian)
    assert number == 3
    problem = SDP.compile_sdp_problem(hamiltonian, energy_scope=scope)
    _validate_all(validators, problem)
    assert problem["body"]["energy_scope"] == scope
    assert len(problem["body"]["constraint_operators"]) == 1
    z_row = next(row for row in problem["body"]["coefficient_constraints"] if row["pauli_word"] == "ZIIIII")
    assert z_row["multiplier_coefficients"] == [H.rational_json("-1/2")]
    sector_ground = _sector_ground(hamiltonian, scope)
    global_ground = _exact_diagonalization_ground(hamiltonian)
    assert sector_ground > global_ground + 1e-6
    best = None
    for mu in [F(k, 2) for k in range(-8, 9)]:
        problem, certificate = SDP.build_termwise_certificate(hamiltonian, problem, multipliers=[mu])
        assert certificate["body"]["multipliers"] == [H.rational_json(mu)]
        # Soundness: every multiplier gives a valid sector bound.
        lower = _certified(validators, hamiltonian, problem, certificate, reference=sector_ground)
        if best is None or lower > best:
            best = lower
    zero_problem, zero_certificate = SDP.build_termwise_certificate(hamiltonian, problem, multipliers=[0])
    zero_lower = _certified(validators, hamiltonian, zero_problem, zero_certificate, reference=sector_ground)
    assert best > zero_lower                          # a nonzero multiplier improves the termwise sector bound
    # Sector witness and bracket in the same scope.
    bits = _sector_witness_bits(6, number)
    upper = SDP.certify_computational_basis_upper(hamiltonian, bits, energy_scope=scope)
    assert H.parse_rational(upper["body"]["upper_value"]).__float__() >= sector_ground - 1e-9
    problem, certificate = SDP.build_termwise_certificate(hamiltonian, problem, multipliers=[best_mu(hamiltonian, problem)])
    bracket = SDP.build_ground_energy_bracket(hamiltonian, problem, certificate, upper)
    _validate_all(validators, upper, bracket)
    assert bracket["body"]["status"] == SDP.STATUS_BRACKET
    assert bracket["body"]["energy_scope"] == scope
    # A witness outside the sector, a global witness against a sector bound, and a
    # global bound against a sector witness are all rejected.
    outside = [1 - bits[0]] + bits[1:]
    _expect_rejected(lambda: SDP.certify_computational_basis_upper(hamiltonian, outside, energy_scope=scope))
    global_upper = SDP.certify_computational_basis_upper(hamiltonian, bits)
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(hamiltonian, problem, certificate, global_upper))
    global_problem, global_certificate = SDP.build_termwise_certificate(hamiltonian)
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(hamiltonian, global_problem, global_certificate, upper))
    # A certificate's multipliers must match the problem's constraint count and the
    # identity must hold with the declared multipliers.
    _expect_rejected(lambda: SDP.build_gram_certificate(
        hamiltonian, problem, -10, [[[F(1)]] * 1], method="bad-shape", multipliers=[]))
    tampered = copy.deepcopy(certificate)
    tampered["body"]["multipliers"] = [H.rational_json(F(7))]
    _refresh(tampered, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, tampered, failing_check="pauli_coefficient_identity_exact")
    tampered = copy.deepcopy(certificate)
    tampered["body"]["energy_scope"] = SDP.global_scope()
    _refresh(tampered, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, tampered, failing_check="certificate_bindings_replayed")
    # A sector scope on a Hamiltonian that does not conserve N_hat is rejected fail-closed.
    tfim = H.transverse_field_ising_chain(3)
    _expect_rejected(lambda: SDP.compile_sdp_problem(tfim, energy_scope=SDP.u1_sector_scope(tfim, 1)))
    forged_problem = copy.deepcopy(SDP.compile_sdp_problem(tfim))
    forged_problem["body"]["energy_scope"] = SDP.u1_sector_scope(tfim, 1)
    _refresh(forged_problem, "problem_id", SDP.PROBLEM_PREFIX)
    _expect_rejected(lambda: SDP.validate_sdp_problem(forged_problem, tfim))
    # Scope shape controls.
    _expect_rejected(lambda: SDP.u1_sector_scope(hamiltonian, 7))
    _expect_rejected(lambda: SDP.u1_sector_scope(hamiltonian, -1))
    _expect_rejected(lambda: SDP.u1_sector_scope(hamiltonian, 1, site_labels=["9"]))
    _expect_rejected(lambda: SDP.u1_sector_scope(hamiltonian, 1, site_labels=["1", "0"]))
    _expect_rejected(lambda: SDP.validate_energy_scope({"kind": "parity-sector"}, hamiltonian))
    # A sub-lattice number operator: N_hat over sites {0, 2} is conserved by a
    # Hamiltonian that only couples 0-2 and 1-3.
    split = H.make_hamiltonian(["0", "1", "2", "3"], [(-1, "XIXI"), (-1, "YIYI"), (-1, "IXIX"), (-1, "IYIY")],
                               family="two-pairs", geometry={}, boundary="custom-finite", parameters={})
    sub_scope = SDP.u1_sector_scope(split, 1, site_labels=["0", "2"])
    sub_problem = SDP.compile_sdp_problem(split, energy_scope=sub_scope)
    sub_problem, sub_certificate = SDP.build_termwise_certificate(split, sub_problem, multipliers=["1/2"])
    _certified(validators, split, sub_problem, sub_certificate, reference=_sector_ground(split, sub_scope))


def best_mu(hamiltonian, problem):
    best = None
    for mu in [F(k, 2) for k in range(-8, 9)]:
        _, certificate = SDP.build_termwise_certificate(hamiltonian, problem, multipliers=[mu])
        lower = H.parse_rational(certificate["body"]["lower_bound"])
        if best is None or lower > best[1]:
            best = (mu, lower)
    return best[0]


def _field_certificate_test(validators) -> None:
    K = RF.quadratic_field(2)
    r2 = K.sqrt_of_radicand(1)
    # H = (X + Z)/sqrt 2 has eigenvalues +-1 exactly; H + I = (H + I)^2 / 2 is a
    # Hermitian square with irrational Gram entries, so -1 is certified exactly.
    hamiltonian = H.make_hamiltonian(
        ["0"], [(r2 / 2, "X"), (r2 / 2, "Z")], family="x-plus-z-over-sqrt2",
        geometry={"kind": "single-site"}, boundary="open", parameters={}, coefficient_field=K)
    problem = SDP.compile_sdp_problem(hamiltonian)
    _validate_all(validators, hamiltonian, problem)
    assert problem["body"]["coefficient_field"] == K.to_json()
    vector = [K.one(), r2 / 2, r2 / 2]                 # coefficients of H + I
    gram = [[left * right / 2 for right in vector] for left in vector]
    certificate = SDP.build_gram_certificate(hamiltonian, problem, -1, [gram], method="field-square")
    lower = _certified(validators, hamiltonian, problem, certificate)
    assert lower == -1 and abs(_exact_diagonalization_ground(hamiltonian) + 1) < 1e-12
    _, termwise = SDP.build_termwise_certificate(hamiltonian, problem)
    termwise_lower = _certified(validators, hamiltonian, problem, termwise)
    assert termwise_lower == -r2 and termwise_lower < lower
    # Over-claim in the field is rejected by the exact identity, and a rational
    # certificate against a field problem fails its field binding.
    _rejected(hamiltonian, problem, SDP.build_gram_certificate(
        hamiltonian, problem, -r2 / 2, [gram], method="over-claim"),
        failing_check="pauli_coefficient_identity_exact")
    rational_twin = H.make_hamiltonian(
        ["0"], [(1, "X"), (1, "Z")], family="x-plus-z", geometry={"kind": "single-site"},
        boundary="open", parameters={})
    rational_problem, rational_certificate = SDP.build_termwise_certificate(rational_twin)
    _rejected(hamiltonian, rational_problem, rational_certificate,
              failing_check="hamiltonian_problem_and_scope_replayed")
    mixed = copy.deepcopy(certificate)
    mixed["body"]["coefficient_field"] = {"kind": "QQ"}
    _refresh(mixed, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, mixed, failing_check="certificate_bindings_replayed")
    # Field elements written at the wrong depth are typed rejections.
    shallow = copy.deepcopy(certificate)
    shallow["body"]["lower_bound"] = {"numerator": -1, "denominator": 1}
    _refresh(shallow, "certificate_id", SDP.CERTIFICATE_PREFIX)
    _rejected(hamiltonian, problem, shallow, failing_check="certificate_bindings_replayed")
    # Golden-ratio field: a two-qubit model with Fibonacci-scale couplings.
    G = RF.golden_ratio_field()
    phi = (1 + G.sqrt_of_radicand(1)) / 2
    fib = H.make_hamiltonian(["0", "1"], [(-1 / phi, "ZZ"), (-1 / (phi * phi), "XX")],
                             family="fib-scale-pair", geometry={"kind": "pair"}, boundary="open",
                             parameters={"phi": phi}, coefficient_field=G)
    fib_problem, fib_certificate = SDP.build_termwise_certificate(fib)
    fib_lower = _certified(validators, fib, fib_problem, fib_certificate)
    assert fib_lower == -(1 / phi + 1 / (phi * phi)) == -1        # 1/phi + 1/phi^2 = 1 exactly
    upper = SDP.certify_computational_basis_upper(fib, [0, 0])
    bracket = SDP.build_ground_energy_bracket(fib, fib_problem, fib_certificate, upper)
    _validate_all(validators, upper, bracket)
    assert bracket["body"]["status"] == SDP.STATUS_BRACKET
    assert G.parse(bracket["body"]["width"]) == 1 / (phi * phi)
    # Pentagonal field: the phi = 0.4 pi hopping pair is a valid field Hamiltonian.
    T = RF.pentagonal_trigonometric_field()
    sin72 = T.sqrt_of_radicand(2) / 4
    cos72 = (T.sqrt_of_radicand(1) - 1) / 4
    hop = H.make_hamiltonian(
        ["0", "1"], [(-cos72 / 2, "XX"), (-cos72 / 2, "YY"), (-sin72 / 2, "XY"), (sin72 / 2, "YX")],
        family="phase-hopping", geometry={}, boundary="open", parameters={}, coefficient_field=T)
    hop_problem, hop_certificate = SDP.build_termwise_certificate(hop)
    hop_lower = _certified(validators, hop, hop_problem, hop_certificate)
    assert hop_lower == -(cos72 + sin72)
    assert abs(_exact_diagonalization_ground(hop) + 1) < 1e-12        # |e^{i phi}| = 1: ground energy -1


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
              failing_check="hamiltonian_problem_and_scope_replayed")

    changed_problem = copy.deepcopy(problem)
    changed_problem["body"]["authorities"]["rv1_authority"] = True
    _refresh(changed_problem, "problem_id", SDP.PROBLEM_PREFIX)
    assert not validators[SDP.PROBLEM_SCHEMA].is_valid(changed_problem)
    _rejected(hamiltonian, changed_problem, certificate,
              failing_check="hamiltonian_problem_and_scope_replayed")

    other = H.transverse_field_ising_chain(3, field=2)
    _rejected(other, problem, certificate, failing_check="hamiltonian_problem_and_scope_replayed")
    other_problem, other_certificate = SDP.build_termwise_certificate(other)
    _rejected(hamiltonian, problem, other_certificate,
              failing_check="certificate_bindings_replayed")
    _rejected(hamiltonian, other_problem, certificate,
              failing_check="hamiltonian_problem_and_scope_replayed")

    for malformed in (None, [], "certificate", {"schema": SDP.CERTIFICATE_SCHEMA},
                      {"schema": SDP.CERTIFICATE_SCHEMA, "certificate_id": 7, "body": []}):
        receipt = _rejected(hamiltonian, problem, malformed,
                            failing_check="certificate_bindings_replayed")
        validators[SDP.RECEIPT_SCHEMA].validate(receipt)
    for malformed in (None, {}, {"schema": SDP.PROBLEM_SCHEMA, "problem_id": None, "body": 1}):
        receipt = _rejected(hamiltonian, malformed, certificate,
                            failing_check="hamiltonian_problem_and_scope_replayed")
        validators[SDP.RECEIPT_SCHEMA].validate(receipt)
    receipt = _rejected("not-a-hamiltonian", problem, certificate)
    assert receipt["body"]["hamiltonian_id"] == "UNAVAILABLE"
    validators[SDP.RECEIPT_SCHEMA].validate(receipt)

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
    assert bracket["body"]["energy_scope"] == SDP.global_scope()
    assert all(value is False for value in bracket["body"]["authorities"].values())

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
    # Scope-bound estimates: a sector estimate never joins a global bound.
    ring = _hard_core_boson_ring(4)
    ring_problem, ring_certificate = SDP.build_termwise_certificate(ring)
    sector_estimate = SDP.build_variational_upper_candidate(
        ring, "-1/2", method="DMRG-sector", evidence_binding="x",
        energy_scope=SDP.u1_sector_scope(ring, 2))
    _validate_all(validators, sector_estimate)
    _expect_rejected(lambda: SDP.build_ground_energy_bracket(ring, ring_problem, ring_certificate, sector_estimate))


def _ground_state_optimality_test(validators):
    # Exact direct-sum PSD acceleration must visit a late negative component.
    assert SDP.exact_hermitian_psd([[2,0,1],[0,3,0],[1,0,2]], [[0]*3 for _ in range(3)])
    assert not SDP.exact_hermitian_psd([[2,0,1],[0,-1,0],[1,0,2]], [[0]*3 for _ in range(3)])
    h = H.make_hamiltonian(["0"], [(1, "Z")], family="optimality-control",
                           geometry={}, boundary="open", parameters={})
    problem = SDP.compile_sdp_problem(h, pauli_weight_max=1,
        stationarity_probes=[{"X": 1}, {"Z": 1}], ground_state_psd_bases=[["X", "Y"]])
    _validate_all(validators, problem)
    # i[Z,X]=-2Y, while [Z,Z]=0 is omitted exactly, not by a tolerance.
    assert SDP.problem_constraint_operators(problem, h) == [{"Y": Q.embed(-2)}]
    assert problem["body"]["constraint_operators"][0]["role"] == SDP.STATIONARITY_ROLE
    assert len(problem["body"]["ground_state_optimality"]["stationarity_probes"]) == 2
    x = SDP.gram_basis_operator("X", Q, charge_graded=False)
    d = SDP.gram_quadratic_entry(x, x, Q, hamiltonian_sum=H.hamiltonian_pauli_sum(h))
    assert d == {"Z": (Q.embed(-2), Q.zero())}
    # D has ground expectation +2 but excited expectation -2. It must NOT
    # be interpreted as an ordinary PSD operator or a scope identity.
    assert np.vdot(np.array([0, 1]), -2*_MATRICES["Z"]@np.array([0, 1])) == 2
    assert np.vdot(np.array([1, 0]), -2*_MATRICES["Z"]@np.array([1, 0])) == -2
    scope = SDP.u1_sector_scope(h, 0)  # sector ground is the global excited state
    _expect_rejected(lambda: SDP.compile_sdp_problem(h, energy_scope=scope,
        pauli_weight_max=1, ground_state_psd_bases=[["X"]]))
    _expect_rejected(lambda: SDP.compile_sdp_problem(h, energy_scope=scope,
        pauli_weight_max=1, u1_charge_graded=True, ground_state_psd_bases=[["+"]]))
    neutral = SDP.compile_sdp_problem(h, energy_scope=scope,
        pauli_weight_max=1, u1_charge_graded=True, ground_state_psd_bases=[["Z"]])
    _validate_all(validators, neutral)
    _expect_rejected(lambda: SDP.compile_sdp_problem(h, energy_scope=scope,
        pauli_weight_max=1, u1_charge_graded=True, stationarity_probes=[{"X": 1}]))
    for mutation in ("role", "coefficient", "boundary", "form"):
        bad = copy.deepcopy(problem)
        if mutation == "role":
            bad["body"]["constraint_operators"][0]["role"] = SDP.CONSTRAINT_ROLE
        elif mutation == "coefficient":
            bad["body"]["constraint_operators"][0]["terms"][0]["coefficient"] = H.rational_json(-3)
        elif mutation == "boundary":
            bad["body"]["ground_state_optimality"]["psd_block_start"] = 2
        else:
            del bad["body"]["gram_blocks"][-1]["quadratic_form"]
        _refresh(bad, "problem_id", SDP.PROBLEM_PREFIX)
        _expect_rejected(lambda: SDP.validate_sdp_problem(bad, h))
    # Optimality coefficients inherit H's exact field, unlike ordinary Q†Q.
    field = RF.quadratic_field(2)
    algebraic = H.make_hamiltonian(["0"], [(field.sqrt_of_radicand(1), "Z")],
        family="optimality-field", geometry={}, boundary="open", parameters={}, coefficient_field=field)
    ap = SDP.compile_sdp_problem(algebraic, pauli_weight_max=1, ground_state_psd_bases=[["X"]])
    _validate_all(validators, ap)
    terms = [t for row in ap["body"]["coefficient_constraints"] for t in row["gram_terms"] if t["block"] == 1]
    assert len(terms) == 1
    assert H.parse_scalar(terms[0]["coefficient"], field) == -2*field.sqrt_of_radicand(1)


def _sparse_multiplier_test(validators):
    for field in (Q, RF.quadratic_field(2)):
        coupling = field.one() if field == Q else field.embed(2).square_root()
        h = H.make_hamiltonian(["0","1","2"],[(coupling,"XXI"),(coupling,"YYI"),
            (field.embed(1),"IZZ")],family="sparse-coefficient-control",geometry={},boundary="open",
            parameters={},coefficient_field=field)
        common = dict(energy_scope=SDP.u1_sector_scope(h,1),pauli_weight_max=2,u1_charge_graded=True,
                      number_localizing=True,number_hopping_localizing="hard-core-boson")
        dense = SDP.compile_sdp_problem(h,**common)
        sparse = SDP.compile_sdp_problem(h,**common,sparse_multipliers=True)
        validators[SDP.PROBLEM_SCHEMA].validate(sparse)
        restored = copy.deepcopy(sparse["body"])
        restored.pop("sparse_multipliers")
        for row in restored["coefficient_constraints"]:
            values = [field.zero().to_json() for _ in restored["constraint_operators"]]
            for k,v in SDP.coefficient_multiplier_items(row):
                values[k] = v
            row.pop("multiplier_terms")
            row["multiplier_coefficients"] = values
        assert restored == dense["body"]
        assert CI.iterative_canonical_sha256(restored) == dense["problem_id"].removeprefix(SDP.PROBLEM_PREFIX)
        index = next(i for i,row in enumerate(sparse["body"]["coefficient_constraints"]) if row["multiplier_terms"])
        for mutation in ("omit","zero","duplicate","index","bool-index","false-flag","dense-too"):
            changed = copy.deepcopy(sparse)
            row = changed["body"]["coefficient_constraints"][index]
            if mutation == "omit": row["multiplier_terms"].pop()
            elif mutation == "zero": row["multiplier_terms"][0]["coefficient"] = field.zero().to_json()
            elif mutation == "duplicate": row["multiplier_terms"].append(copy.deepcopy(row["multiplier_terms"][0]))
            elif mutation == "index": row["multiplier_terms"][0]["operator"] = len(restored["constraint_operators"])
            elif mutation == "bool-index": row["multiplier_terms"][0]["operator"] = False
            elif mutation == "false-flag": changed["body"]["sparse_multipliers"] = False
            else: row["multiplier_coefficients"] = []
            changed["problem_id"] = SDP.PROBLEM_PREFIX+CI.iterative_canonical_sha256(changed["body"])
            try:
                SDP.validate_sdp_problem(changed,h)
            except SDP.SDPGroundEnergyRejected:
                pass
            else:
                raise AssertionError("sparse mutation accepted: "+mutation)


def _charge_product_table_test():
    from itertools import product
    def reference(left, right, *, diagonal):
        forward = SDP.gram_quadratic_entry(
            SDP.gram_basis_operator(left, Q, charge_graded=True),
            SDP.gram_basis_operator(right, Q, charge_graded=True), Q)
        for word, (real, imaginary) in forward.items():
            if diagonal:
                assert not imaginary
                if real:
                    yield word, SDP.GRAM_PART_REAL, real
            else:
                if real:
                    yield word, SDP.GRAM_PART_REAL, 2*real
                if imaginary:
                    yield word, SDP.GRAM_PART_IMAGINARY, -2*imaginary
    # Exhaustive two-site alphabet, including X/Y on uncounted sites, and
    # every three-site charged word pair. This compares multiplication AFTER
    # full Pauli expansion with the new multiplication BEFORE expansion.
    for alphabet, n in (("IXYZ+-", 2), ("IZ+-", 3)):
        words = ["".join(w) for w in product(alphabet, repeat=n)]
        for left, right in product(words, repeat=2):
            actual = list(SDP._charge_word_gram_terms(left, right, diagonal=left == right))
            expected = list(reference(left, right, diagonal=left == right))
            assert sorted(actual) == sorted(expected), (left, right)
            assert len(actual) == len({(w, part) for w, part, _ in actual})
    h = H.heisenberg_chain(4)
    options = dict(energy_scope=SDP.u1_sector_scope(h, 2), pauli_weight_max=2,
                   u1_charge_graded=True, number_localizing=True, sparse_multipliers=True)
    fast = SDP.compile_sdp_problem(h, **options)
    original = SDP._charge_word_gram_terms
    try:
        SDP._charge_word_gram_terms = reference
        slow = SDP.compile_sdp_problem(h, **options)
    finally:
        SDP._charge_word_gram_terms = original
    assert CI.canonical_bytes(fast) == CI.canonical_bytes(slow)
    # Independently sum every matrix entry after full Pauli expansion,
    # including a non-Hermitian input that must retain the general fallback.
    bases = SDP.u1_charge_graded_gram_bases(3, 2, tuple(range(3)))
    problem = {"body": {"basis_policy": {"kind": SDP.BASIS_POLICY_U1_CHARGE_EXPLICIT},
                        "gram_blocks": [{"basis_words": b} for b in bases]}}
    for field in (Q, RF.quadratic_field(2)):
        scalar = field.one() if field == Q else field.embed(2).square_root()
        matrices = [([[scalar*F(r+c+1, 13) for c in range(len(b))] for r in range(len(b))],
                     [[scalar*F(r-c, 17) for c in range(len(b))] for r in range(len(b))]) for b in bases]
        for mutate in (False, True):
            if mutate:
                index = next(i for i, b in enumerate(bases) if len(b) > 1)
                matrices[index][0][0][1] += scalar
            expected = {}
            for basis, (real, imaginary) in zip(bases, matrices):
                operators = [SDP.gram_basis_operator(w, field, charge_graded=True) for w in basis]
                for r in range(len(basis)):
                    for c in range(len(basis)):
                        entry = SDP.gram_quadratic_entry(operators[r], operators[c], field)
                        for w, (a, b) in entry.items():
                            x, y = expected.get(w, (field.zero(), field.zero()))
                            expected[w] = (x+real[r][c]*a-imaginary[r][c]*b,
                                           y+real[r][c]*b+imaginary[r][c]*a)
            expected = {w: pair for w, pair in expected.items() if any(pair)}
            assert SDP._expand_grams(problem, matrices, field) == expected


def main() -> None:
    _charge_product_table_test()
    validators = _validators()
    _sparse_multiplier_test(validators)
    _psd_test()
    _hermitian_phase_gauge_test()
    _interval_psd_test()
    _interval_hermitian_psd_test()
    _basis_test(validators)
    _u1_charge_basis_test(validators)
    _number_localizing_test(validators)
    _number_hopping_localizing_test(validators)
    _number_neutral_localizing_test(validators)
    _krylov_sos_exact_test(validators)
    _particle_sos_exact_test(validators)
    _common_model_certificate_test(validators)
    _nontermwise_certificate_test(validators)
    _hermitian_certificate_test(validators)
    _sector_scope_test(validators)
    _field_certificate_test(validators)
    _certificate_mutation_test(validators)
    _bracket_test(validators)
    _ground_state_optimality_test(validators)
    print(
        "sdp_ground_energy_candidate_test: PASS models=10 exact_hermitian_psd=true "
        "coefficient_replay=true u1_charge_blocks=true tight_and_nontermwise_controls=true u1_sector_multipliers=true "
        "sector_invariance_required=true real_field_certificates=true "
        "dmrg_estimate_not_certified=true implementation_failures_propagate=true "
        "authorities=false")


if __name__ == "__main__":
    main()
