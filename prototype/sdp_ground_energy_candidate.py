"""Solver-neutral SDP lower-bound evidence for finite Pauli Hamiltonians.

The numerical optimizer is an untrusted proposer.  A lower bound is accepted
only when exact rational Gram matrices are positive semidefinite and reproduce
``H - lower_bound * I`` coefficient by coefficient in the Pauli algebra.

The finite Gram bases are an explicit mathematical relaxation coordinate.  A
larger basis may improve a bound; failure or a loose bound has no negative
scientific meaning.

scientific-ref:Wang_et_al_ground_state_SDP@arxiv_2310_05844v5
"""

from __future__ import annotations

import copy
from fractions import Fraction
from typing import Iterable, Sequence

import canonical_identity as CI
import pauli_hamiltonian_candidate as PH


PROBLEM_SCHEMA = "sdp-ground-energy-problem@v1-candidate"
CERTIFICATE_SCHEMA = "sdp-dual-certificate@v1-candidate"
RECEIPT_SCHEMA = "sdp-lower-bound-receipt@v1-candidate"
UPPER_SCHEMA = "variational-ground-energy-upper@v1-candidate"
BRACKET_SCHEMA = "ground-energy-bracket@v1-candidate"

PROBLEM_PREFIX = "sdp-ground-energy-problem-sha256-"
CERTIFICATE_PREFIX = "sdp-dual-certificate-sha256-"
RECEIPT_PREFIX = "sdp-lower-bound-receipt-sha256-"
UPPER_PREFIX = "variational-ground-energy-upper-sha256-"
BRACKET_PREFIX = "ground-energy-bracket-sha256-"

_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "rv1_authority": False,
    "phase_identification_authority": False,
    "thermodynamic_limit_authority": False,
    "correspondence_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class SDPGroundEnergyRejected(ValueError):
    """The problem, certificate, or evidence join failed closed."""


def _reject(message: str) -> None:
    raise SDPGroundEnergyRejected(message)


def _copy(value):
    return copy.deepcopy(value)


def _identity(document: dict[str, object]) -> str:
    return "I" * len(document["body"]["subject"]["site_labels"])


def _hamiltonian_coefficients(
    hamiltonian: dict[str, object],
) -> dict[str, Fraction]:
    return {
        term["pauli_word"]: PH.parse_rational(term["coefficient"])
        for term in hamiltonian["body"]["subject"]["terms"]
    }


def _basis_blocks(
    hamiltonian: dict[str, object],
    gram_bases: Sequence[Sequence[str]] | None,
) -> tuple[list[list[str]], dict[str, object]]:
    identity = _identity(hamiltonian)
    if gram_bases is None:
        words = [identity]
        words.extend(
            word for word in sorted(_hamiltonian_coefficients(hamiltonian))
            if word != identity
        )
        blocks = [words]
        policy = {
            "kind": "hamiltonian-support-closure",
            "explicit_finite_proposition": True,
            "hidden_truncation_applied": False,
            "basis_word_count": len(words),
        }
    else:
        blocks = [list(block) for block in gram_bases]
        policy = {
            "kind": "caller-explicit-gram-bases",
            "explicit_finite_proposition": True,
            "hidden_truncation_applied": False,
            "basis_word_count": sum(len(block) for block in blocks),
        }
    if not blocks or any(not block for block in blocks):
        _reject("SDP requires at least one nonempty Gram basis")
    site_count = len(identity)
    for block_ordinal, block in enumerate(blocks, start=1):
        if len(set(block)) != len(block):
            _reject("Gram block %d contains duplicate basis words" % block_ordinal)
        for word in block:
            if (
                not isinstance(word, str)
                or len(word) != site_count
                or any(symbol not in "IXYZ" for symbol in word)
            ):
                _reject("Gram block %d contains an invalid Pauli word" % block_ordinal)
    return blocks, policy


def _coefficient_constraints(
    hamiltonian: dict[str, object],
    blocks: Sequence[Sequence[str]],
) -> list[dict[str, object]]:
    """Compile ``sum_b v_b^T G_b v_b + L I = H`` exactly.

    Only the upper triangle of each real symmetric Gram matrix is a solver
    variable.  Off-diagonal entries therefore receive the sum of the two
    ordered Pauli products.
    """
    expressions: dict[str, dict[tuple[int, int, int], Fraction]] = {}
    for block_ordinal, basis in enumerate(blocks):
        for row in range(len(basis)):
            for column in range(row, len(basis)):
                phase_forward, word_forward = PH.multiply_pauli_words(
                    basis[row], basis[column])
                if row == column:
                    contributions = [(phase_forward, word_forward)]
                else:
                    phase_reverse, word_reverse = PH.multiply_pauli_words(
                        basis[column], basis[row])
                    contributions = [
                        (phase_forward, word_forward),
                        (phase_reverse, word_reverse),
                    ]
                for (real, imaginary), word in contributions:
                    if imaginary:
                        key = (block_ordinal, row, column)
                        imaginary_map = expressions.setdefault("imaginary:" + word, {})
                        imaginary_map[key] = imaginary_map.get(key, Fraction()) + imaginary
                    if real:
                        key = (block_ordinal, row, column)
                        real_map = expressions.setdefault(word, {})
                        real_map[key] = real_map.get(key, Fraction()) + real
    imaginary_words = [
        label for label, entries in expressions.items()
        if label.startswith("imaginary:") and any(entries.values())
    ]
    if imaginary_words:
        _reject("real symmetric Pauli Gram compilation left an imaginary coefficient")
    expressions = {
        word: entries
        for word, entries in expressions.items()
        if not word.startswith("imaginary:")
    }
    coefficients = _hamiltonian_coefficients(hamiltonian)
    identity = _identity(hamiltonian)
    words = sorted(set(expressions) | set(coefficients))
    constraints = []
    for word in words:
        entries = [
            {
                "block": block,
                "row": row,
                "column": column,
                "coefficient": PH.rational_json(coefficient),
            }
            for (block, row, column), coefficient in sorted(
                expressions.get(word, {}).items())
            if coefficient
        ]
        constraints.append({
            "pauli_word": word,
            "gram_terms": entries,
            "lower_bound_coefficient": 1 if word == identity else 0,
            "right_hand_side": PH.rational_json(coefficients.get(word, Fraction())),
        })
    return constraints


def compile_sdp_problem(
    hamiltonian: dict[str, object],
    *,
    gram_bases: Sequence[Sequence[str]] | None = None,
) -> dict[str, object]:
    PH.validate_hamiltonian(hamiltonian)
    blocks, policy = _basis_blocks(hamiltonian, gram_bases)
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "energy_scope": _copy(hamiltonian["body"]["subject"]["energy_scope"]),
        "algebra_profile": PH.ALGEBRA_PROFILE,
        "formulation": "real-symmetric-pauli-sos-dual",
        "objective": "maximize-global-ground-energy-lower-bound",
        "basis_policy": policy,
        "gram_blocks": [
            {"block": ordinal, "basis_words": list(basis), "constraint": "positive-semidefinite"}
            for ordinal, basis in enumerate(blocks)
        ],
        "coefficient_constraints": _coefficient_constraints(hamiltonian, blocks),
        "solver_boundary": {
            "numeric_solver_output_trusted": False,
            "optimal_status_is_certificate": False,
            "exact_dual_replay_required": True,
            "solver_dependency_required_for_replay": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": PROBLEM_SCHEMA,
        "problem_id": PROBLEM_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }
    validate_sdp_problem(document, hamiltonian)
    return document


def validate_sdp_problem(
    problem: object,
    hamiltonian: dict[str, object],
) -> None:
    PH.validate_hamiltonian(hamiltonian)
    if type(problem) is not dict or set(problem) != {"schema", "problem_id", "body"}:
        _reject("SDP problem has an invalid top-level field set")
    if problem["schema"] != PROBLEM_SCHEMA:
        _reject("SDP problem has the wrong schema")
    body = problem["body"]
    expected_fields = {
        "hamiltonian_id", "energy_scope", "algebra_profile", "formulation",
        "objective", "basis_policy", "gram_blocks", "coefficient_constraints",
        "solver_boundary", "authorities",
    }
    if type(body) is not dict or set(body) != expected_fields:
        _reject("SDP problem body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("SDP problem is bound to a different Hamiltonian")
    if body["energy_scope"] != hamiltonian["body"]["subject"]["energy_scope"]:
        _reject("SDP problem energy scope does not match the Hamiltonian")
    if (
        body["algebra_profile"] != PH.ALGEBRA_PROFILE
        or body["formulation"] != "real-symmetric-pauli-sos-dual"
        or body["objective"] != "maximize-global-ground-energy-lower-bound"
    ):
        _reject("SDP problem formulation is unsupported")
    gram_blocks = body["gram_blocks"]
    if type(gram_blocks) is not list or not gram_blocks:
        _reject("SDP problem has no Gram blocks")
    bases = []
    for ordinal, block in enumerate(gram_blocks):
        if (
            type(block) is not dict
            or set(block) != {"block", "basis_words", "constraint"}
            or block["block"] != ordinal
            or block["constraint"] != "positive-semidefinite"
        ):
            _reject("SDP Gram block metadata is not canonical")
        bases.append(block["basis_words"])
    if type(body["basis_policy"]) is not dict:
        _reject("SDP basis policy must be an object")
    checked_bases, expected_policy = _basis_blocks(
        hamiltonian,
        bases if body["basis_policy"].get("kind") == "caller-explicit-gram-bases" else None,
    )
    if checked_bases != bases:
        _reject("SDP Gram bases are not canonical")
    if body["basis_policy"] != expected_policy:
        _reject("SDP basis policy does not match the explicit bases")
    if body["coefficient_constraints"] != _coefficient_constraints(hamiltonian, bases):
        _reject("SDP coefficient constraints do not replay from the Pauli algebra")
    if body["solver_boundary"] != {
        "numeric_solver_output_trusted": False,
        "optimal_status_is_certificate": False,
        "exact_dual_replay_required": True,
        "solver_dependency_required_for_replay": False,
    }:
        _reject("SDP solver boundary is not fail-closed")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("SDP problem candidate cannot carry authority")
    if problem["problem_id"] != PROBLEM_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("SDP problem identity does not match its body")
    CI.canonical_bytes(problem)


def _zero_matrix(size: int) -> list[list[Fraction]]:
    return [[Fraction() for _ in range(size)] for _ in range(size)]


def _matrix_json(matrix: Sequence[Sequence[Fraction]]) -> list[list[dict[str, int]]]:
    return [[PH.rational_json(value) for value in row] for row in matrix]


def _parse_matrix(
    value: object,
    size: int,
    label: str,
) -> list[list[Fraction]]:
    if type(value) is not list or len(value) != size:
        _reject(label + " has the wrong row count")
    matrix = []
    for row in value:
        if type(row) is not list or len(row) != size:
            _reject(label + " has the wrong column count")
        matrix.append([PH.parse_rational(entry, label + " entry") for entry in row])
    if any(matrix[row][column] != matrix[column][row]
           for row in range(size) for column in range(size)):
        _reject(label + " must be exactly symmetric")
    return matrix


def exact_rational_psd(matrix: Sequence[Sequence[Fraction]]) -> bool:
    """Decide PSD over the rationals using exact Schur complements.

    A PSD matrix with a zero diagonal has a zero row/column at that index.
    Hence a positive diagonal pivot can be chosen until the remaining matrix
    is exactly zero; a negative diagonal or a nonzero all-zero-diagonal
    remainder is a certificate of non-PSD.
    """
    current = [list(row) for row in matrix]
    if any(len(row) != len(current) for row in current):
        return False
    if any(current[row][column] != current[column][row]
           for row in range(len(current)) for column in range(len(current))):
        return False
    while current:
        if any(current[index][index] < 0 for index in range(len(current))):
            return False
        pivot = next(
            (index for index in range(len(current)) if current[index][index] > 0),
            None,
        )
        if pivot is None:
            return all(value == 0 for row in current for value in row)
        if pivot:
            order = [pivot] + [index for index in range(len(current)) if index != pivot]
            current = [[current[row][column] for column in order] for row in order]
        diagonal = current[0][0]
        column = [current[index][0] for index in range(1, len(current))]
        current = [
            [
                current[row + 1][column_index + 1]
                - column[row] * column[column_index] / diagonal
                for column_index in range(len(column))
            ]
            for row in range(len(column))
        ]
    return True


def build_termwise_certificate(
    hamiltonian: dict[str, object],
    problem: dict[str, object] | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    """Build a universal exact Pauli SOHS lower bound.

    For ``H = c_I I + sum_P c_P P``, every Hermitian Pauli word satisfies
    ``P^2 = I``.  Thus ``|c_P| I + c_P P`` is a Hermitian square and
    ``c_I - sum_P |c_P|`` is a rigorous, if often loose, lower bound.
    """
    PH.validate_hamiltonian(hamiltonian)
    selected_problem = problem or compile_sdp_problem(hamiltonian)
    validate_sdp_problem(selected_problem, hamiltonian)
    blocks = selected_problem["body"]["gram_blocks"]
    if len(blocks) != 1:
        _reject("termwise certificate builder requires the support-closure single block")
    basis = blocks[0]["basis_words"]
    identity = _identity(hamiltonian)
    coefficients = _hamiltonian_coefficients(hamiltonian)
    expected_basis = [identity] + [word for word in sorted(coefficients) if word != identity]
    if basis != expected_basis:
        _reject("termwise certificate builder requires the canonical support basis")
    gram = _zero_matrix(len(basis))
    constant = coefficients.get(identity, Fraction())
    absolute_sum = Fraction()
    for index, word in enumerate(basis[1:], start=1):
        coefficient = coefficients[word]
        magnitude = abs(coefficient)
        absolute_sum += magnitude
        gram[0][0] += magnitude / 2
        gram[0][index] += coefficient / 2
        gram[index][0] += coefficient / 2
        gram[index][index] += magnitude / 2
    lower_bound = constant - absolute_sum
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "problem_id": selected_problem["problem_id"],
        "energy_scope": _copy(hamiltonian["body"]["subject"]["energy_scope"]),
        "method": "termwise-pauli-hermitian-squares",
        "optimality_claimed": False,
        "lower_bound": PH.rational_json(lower_bound),
        "gram_matrices": [
            {"block": 0, "matrix": _matrix_json(gram)},
        ],
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    certificate = {
        "schema": CERTIFICATE_SCHEMA,
        "certificate_id": CERTIFICATE_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }
    return selected_problem, certificate


def _certificate_matrices(
    certificate: object,
    problem: dict[str, object],
    hamiltonian: dict[str, object],
) -> tuple[Fraction, list[list[list[Fraction]]]]:
    if type(certificate) is not dict or set(certificate) != {
        "schema", "certificate_id", "body"
    }:
        _reject("SDP certificate has an invalid top-level field set")
    if certificate["schema"] != CERTIFICATE_SCHEMA:
        _reject("SDP certificate has the wrong schema")
    body = certificate["body"]
    expected_fields = {
        "hamiltonian_id", "problem_id", "energy_scope", "method",
        "optimality_claimed", "lower_bound", "gram_matrices", "authorities",
    }
    if type(body) is not dict or set(body) != expected_fields:
        _reject("SDP certificate body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("SDP certificate is bound to a different Hamiltonian")
    if body["problem_id"] != problem["problem_id"]:
        _reject("SDP certificate is bound to a different problem")
    if body["energy_scope"] != hamiltonian["body"]["subject"]["energy_scope"]:
        _reject("SDP certificate energy scope does not match")
    if not isinstance(body["method"], str) or not body["method"]:
        _reject("SDP certificate method must be named")
    if type(body["optimality_claimed"]) is not bool:
        _reject("SDP certificate optimality flag must be Boolean")
    if body["optimality_claimed"]:
        _reject("candidate v1 certifies feasibility, not SDP optimality")
    lower_bound = PH.parse_rational(body["lower_bound"], "SDP lower bound")
    rows = body["gram_matrices"]
    blocks = problem["body"]["gram_blocks"]
    if type(rows) is not list or len(rows) != len(blocks):
        _reject("SDP certificate Gram-block count does not match the problem")
    matrices = []
    for ordinal, (row, block) in enumerate(zip(rows, blocks, strict=True)):
        if (
            type(row) is not dict
            or set(row) != {"block", "matrix"}
            or row["block"] != ordinal
        ):
            _reject("SDP certificate Gram block is not canonical")
        matrices.append(_parse_matrix(
            row["matrix"], len(block["basis_words"]),
            "SDP certificate Gram block %d" % ordinal))
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("SDP certificate candidate cannot carry authority")
    if certificate["certificate_id"] != (
        CERTIFICATE_PREFIX + CI.iterative_canonical_sha256(body)
    ):
        _reject("SDP certificate identity does not match its body")
    return lower_bound, matrices


def _expand_grams(
    problem: dict[str, object],
    matrices: Sequence[Sequence[Sequence[Fraction]]],
) -> dict[str, tuple[Fraction, Fraction]]:
    coefficients: dict[str, tuple[Fraction, Fraction]] = {}
    for block, matrix in zip(problem["body"]["gram_blocks"], matrices, strict=True):
        basis = block["basis_words"]
        for row, left in enumerate(basis):
            for column, right in enumerate(basis):
                value = matrix[row][column]
                if not value:
                    continue
                (phase_real, phase_imaginary), word = PH.multiply_pauli_words(left, right)
                real, imaginary = coefficients.get(word, (Fraction(), Fraction()))
                coefficients[word] = (
                    real + value * phase_real,
                    imaginary + value * phase_imaginary,
                )
    return {word: value for word, value in coefficients.items() if value != (0, 0)}


def _receipt(
    hamiltonian_id: str,
    problem_id: str | None,
    certificate_id: str | None,
    *,
    status: str,
    lower_bound: Fraction | None,
    checks: dict[str, bool],
    rejection_reason: str | None,
) -> dict[str, object]:
    body = {
        "hamiltonian_id": hamiltonian_id,
        "problem_id": problem_id,
        "certificate_id": certificate_id,
        "status": status,
        "lower_bound": None if lower_bound is None else PH.rational_json(lower_bound),
        "checks": checks,
        "rejection_reason": rejection_reason,
        "claim_boundary": {
            "finite_hamiltonian_only": True,
            "thermodynamic_limit_established": False,
            "spectral_gap_established": False,
            "phase_identified": False,
            "sdp_optimality_established": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": RECEIPT_SCHEMA,
        "receipt_id": RECEIPT_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }


def verify_sdp_certificate(
    hamiltonian: dict[str, object],
    problem: object,
    certificate: object,
) -> dict[str, object]:
    """Independently replay an exact dual certificate and fail closed."""
    hamiltonian_id = (
        hamiltonian.get("hamiltonian_id", "UNAVAILABLE")
        if isinstance(hamiltonian, dict) else "UNAVAILABLE"
    )
    problem_id = problem.get("problem_id") if isinstance(problem, dict) else None
    certificate_id = (
        certificate.get("certificate_id") if isinstance(certificate, dict) else None
    )
    checks = {
        "hamiltonian_and_problem_replayed": False,
        "certificate_bindings_replayed": False,
        "gram_matrices_exact_psd": False,
        "pauli_coefficient_identity_exact": False,
    }
    try:
        PH.validate_hamiltonian(hamiltonian)
        validate_sdp_problem(problem, hamiltonian)
        checks["hamiltonian_and_problem_replayed"] = True
        lower_bound, matrices = _certificate_matrices(
            certificate, problem, hamiltonian)
        checks["certificate_bindings_replayed"] = True
        if not all(exact_rational_psd(matrix) for matrix in matrices):
            _reject("one or more exact Gram matrices are not positive semidefinite")
        checks["gram_matrices_exact_psd"] = True
        expanded = _expand_grams(problem, matrices)
        target = {
            word: (coefficient, Fraction())
            for word, coefficient in _hamiltonian_coefficients(hamiltonian).items()
        }
        identity = _identity(hamiltonian)
        target_real, target_imaginary = target.get(identity, (Fraction(), Fraction()))
        target[identity] = (target_real - lower_bound, target_imaginary)
        target = {word: value for word, value in target.items() if value != (0, 0)}
        if expanded != target:
            _reject("Gram expansion does not equal H minus the claimed lower bound")
        checks["pauli_coefficient_identity_exact"] = True
        return _receipt(
            hamiltonian["hamiltonian_id"], problem["problem_id"],
            certificate["certificate_id"], status="CERTIFIED_LOWER_BOUND",
            lower_bound=lower_bound, checks=checks, rejection_reason=None)
    except (KeyError, TypeError, ValueError, PH.PauliHamiltonianRejected) as exc:
        return _receipt(
            hamiltonian_id, problem_id, certificate_id,
            status="REJECTED", lower_bound=None, checks=checks,
            rejection_reason=str(exc) or type(exc).__name__)


def build_variational_upper_candidate(
    hamiltonian: dict[str, object],
    value: object,
    *,
    method: str,
    evidence_binding: str,
) -> dict[str, object]:
    """Record an unverified DMRG/PEPS/other variational energy estimate."""
    PH.validate_hamiltonian(hamiltonian)
    if not isinstance(method, str) or not method:
        _reject("variational method must be named")
    if not isinstance(evidence_binding, str) or not evidence_binding:
        _reject("variational evidence binding must be nonempty")
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "energy_scope": _copy(hamiltonian["body"]["subject"]["energy_scope"]),
        "method": method,
        "grade": "VARIATIONAL_UPPER_ESTIMATE",
        "upper_value": PH.rational_json(value),
        "evidence_binding": evidence_binding,
        "witness": None,
        "normalization_and_expectation_enclosure_replayed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": UPPER_SCHEMA,
        "upper_evidence_id": UPPER_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }


def certify_computational_basis_upper(
    hamiltonian: dict[str, object],
    bits: Sequence[int],
) -> dict[str, object]:
    """Certify the exact expectation of a normalized computational-basis state."""
    PH.validate_hamiltonian(hamiltonian)
    selected_bits = list(bits)
    site_count = len(hamiltonian["body"]["subject"]["site_labels"])
    if (
        len(selected_bits) != site_count
        or any(type(bit) is not int or bit not in (0, 1) for bit in selected_bits)
    ):
        _reject("computational-basis witness must contain one 0/1 bit per site")
    expectation = Fraction()
    for word, coefficient in _hamiltonian_coefficients(hamiltonian).items():
        if any(symbol in "XY" for symbol in word):
            continue
        eigenvalue = 1
        for bit, symbol in zip(selected_bits, word, strict=True):
            if symbol == "Z" and bit:
                eigenvalue *= -1
        expectation += coefficient * eigenvalue
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "energy_scope": _copy(hamiltonian["body"]["subject"]["energy_scope"]),
        "method": "exact-computational-basis-product-state",
        "grade": "CERTIFIED_VARIATIONAL_UPPER",
        "upper_value": PH.rational_json(expectation),
        "evidence_binding": "bits:" + "".join(str(bit) for bit in selected_bits),
        "witness": {
            "kind": "computational-basis-product-state",
            "bits": selected_bits,
        },
        "normalization_and_expectation_enclosure_replayed": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": UPPER_SCHEMA,
        "upper_evidence_id": UPPER_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }


def _validate_upper(
    upper: object,
    hamiltonian: dict[str, object],
) -> tuple[Fraction, str]:
    if type(upper) is not dict or set(upper) != {"schema", "upper_evidence_id", "body"}:
        _reject("variational upper evidence has an invalid top-level field set")
    if upper["schema"] != UPPER_SCHEMA:
        _reject("variational upper evidence has the wrong schema")
    body = upper["body"]
    expected = {
        "hamiltonian_id", "energy_scope", "method", "grade", "upper_value",
        "evidence_binding", "witness", "normalization_and_expectation_enclosure_replayed",
        "authorities",
    }
    if type(body) is not dict or set(body) != expected:
        _reject("variational upper evidence body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("variational upper evidence is bound to a different Hamiltonian")
    if body["energy_scope"] != hamiltonian["body"]["subject"]["energy_scope"]:
        _reject("variational upper evidence energy scope does not match")
    if body["grade"] not in {
        "VARIATIONAL_UPPER_ESTIMATE", "CERTIFIED_VARIATIONAL_UPPER"
    }:
        _reject("variational upper evidence has an unknown grade")
    if not isinstance(body["method"], str) or not body["method"]:
        _reject("variational upper method must be named")
    if not isinstance(body["evidence_binding"], str) or not body["evidence_binding"]:
        _reject("variational upper evidence binding must be nonempty")
    replayed = body["normalization_and_expectation_enclosure_replayed"]
    if type(replayed) is not bool:
        _reject("variational replay flag must be Boolean")
    if body["grade"] == "CERTIFIED_VARIATIONAL_UPPER" and not replayed:
        _reject("certified variational upper evidence lacks exact replay")
    if body["grade"] == "VARIATIONAL_UPPER_ESTIMATE" and replayed:
        _reject("estimate cannot claim exact replay")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("variational upper candidate cannot carry authority")
    value = PH.parse_rational(body["upper_value"], "variational upper value")
    witness = body["witness"]
    if body["grade"] == "VARIATIONAL_UPPER_ESTIMATE":
        if witness is not None:
            _reject("variational estimate cannot carry a certified witness")
    else:
        if (
            type(witness) is not dict
            or set(witness) != {"kind", "bits"}
            or witness["kind"] != "computational-basis-product-state"
        ):
            _reject("candidate v1 recognizes only exact computational-basis upper witnesses")
        replayed_upper = certify_computational_basis_upper(hamiltonian, witness["bits"])
        if replayed_upper["body"]["upper_value"] != body["upper_value"]:
            _reject("certified variational upper value does not replay from its witness")
        if (
            body["method"] != "exact-computational-basis-product-state"
            or body["evidence_binding"] != replayed_upper["body"]["evidence_binding"]
        ):
            _reject("certified variational upper provenance does not match its witness")
    if upper["upper_evidence_id"] != UPPER_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("variational upper identity does not match its body")
    return value, body["grade"]


def _validate_certified_lower_receipt(
    receipt: object,
    hamiltonian: dict[str, object],
) -> Fraction:
    if type(receipt) is not dict or set(receipt) != {"schema", "receipt_id", "body"}:
        _reject("lower-bound receipt has an invalid top-level field set")
    if receipt["schema"] != RECEIPT_SCHEMA:
        _reject("lower-bound receipt has the wrong schema")
    body = receipt["body"]
    expected = {
        "hamiltonian_id", "problem_id", "certificate_id", "status", "lower_bound",
        "checks", "rejection_reason", "claim_boundary", "authorities",
    }
    if type(body) is not dict or set(body) != expected:
        _reject("lower-bound receipt body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("lower-bound receipt is bound to a different Hamiltonian")
    if (
        body["status"] != "CERTIFIED_LOWER_BOUND"
        or body["lower_bound"] is None
        or body["rejection_reason"] is not None
        or type(body["checks"]) is not dict
        or set(body["checks"]) != {
            "hamiltonian_and_problem_replayed", "certificate_bindings_replayed",
            "gram_matrices_exact_psd", "pauli_coefficient_identity_exact",
        }
        or not all(value is True for value in body["checks"].values())
    ):
        _reject("ground-energy bracket requires a fully replayed certified lower bound")
    if body["claim_boundary"] != {
        "finite_hamiltonian_only": True,
        "thermodynamic_limit_established": False,
        "spectral_gap_established": False,
        "phase_identified": False,
        "sdp_optimality_established": False,
    }:
        _reject("lower-bound receipt claim boundary is invalid")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("lower-bound receipt cannot carry authority")
    if receipt["receipt_id"] != RECEIPT_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("lower-bound receipt identity does not match its body")
    return PH.parse_rational(body["lower_bound"], "bracket lower bound")


def build_ground_energy_bracket(
    hamiltonian: dict[str, object],
    problem: object,
    certificate: object,
    upper_evidence: object,
) -> dict[str, object]:
    PH.validate_hamiltonian(hamiltonian)
    lower_receipt = verify_sdp_certificate(hamiltonian, problem, certificate)
    lower = _validate_certified_lower_receipt(lower_receipt, hamiltonian)
    upper, upper_grade = _validate_upper(upper_evidence, hamiltonian)
    if upper < lower:
        status = "INCONSISTENT_EVIDENCE"
    elif upper_grade == "CERTIFIED_VARIATIONAL_UPPER":
        status = "CERTIFIED_FINITE_ENERGY_BRACKET"
    else:
        status = "CERTIFIED_LOWER_WITH_UPPER_ESTIMATE"
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "energy_scope": _copy(hamiltonian["body"]["subject"]["energy_scope"]),
        "lower_receipt_id": lower_receipt["receipt_id"],
        "upper_evidence_id": upper_evidence["upper_evidence_id"],
        "status": status,
        "lower_bound": PH.rational_json(lower),
        "upper_value": PH.rational_json(upper),
        "width": PH.rational_json(upper - lower),
        "upper_grade": upper_grade,
        "claim_boundary": {
            "same_finite_hamiltonian": True,
            "same_energy_scope": True,
            "thermodynamic_limit_established": False,
            "spectral_gap_established": False,
            "phase_identified": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": BRACKET_SCHEMA,
        "bracket_id": BRACKET_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }
