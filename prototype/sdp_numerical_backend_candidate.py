"""Untrusted numerical SDP proposer for the exact SOHS ground-energy lane.

The backend solves the compiled relaxation with an interior-point or
first-order SDP solver, then rounds the numerical dual to exact field elements
and repairs it so that the unchanged exact replayer
(``sdp_ground_energy_candidate.verify_sdp_certificate``) can accept it:

1. every Gram variable, multiplier, and the bound are rationalized with a
   bounded denominator (a search control; it never enters a verdict);
2. each coefficient equation is made exact by absorbing its residual into one
   Gram variable (or one multiplier) that occurs only in that equation, which
   is always possible because each Gram entry pair produces exactly one Pauli
   word;
3. every Gram block is made exactly positive semidefinite by adding a small
   diagonal shift, which adds a multiple of the identity word and is paid for
   exactly by lowering the certified bound.

The solver's status, objective, and tolerances carry no authority.  A
certificate is evidence only after the exact replay returns
``CERTIFIED_LOWER_BOUND``; an unavailable solver or a failed repair is an
operational state (``SDPSolverUnavailable`` / ``SDPCertificateRepairFailed``),
never a scientific verdict.

scientific-ref:Wang_et_al_ground_state_SDP@arxiv_2310_05844v5
"""

from __future__ import annotations

from fractions import Fraction
import math
import time
from typing import Sequence

import exact_real_field_candidate as RF
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


DEFAULT_SOLVER = "CLARABEL"
SUPPORTED_SOLVERS = ("CLARABEL", "SCS")
DEFAULT_DENOMINATOR_LIMIT = 10 ** 9
MAX_REPAIR_ITERATIONS = 60
NUMERICAL_METHOD_PREFIX = "numerical-sdp-rationalized-and-repaired"

# Numerical controls and their semantic roles in the lattice_numerics vocabulary.
CONTROL_ROLES = {
    "denominator_limit": "search_control",
    "solver_tolerance": "search_control",
    "solver_max_iterations": "operational_stop",
    "repair_iteration_cap": "operational_stop",
    "pauli_weight_max": "physical_scope",
}


class SDPSolverUnavailable(RuntimeError):
    """The optional numerical solver dependency is not importable.  Operational, not a verdict."""


class SDPCertificateRepairFailed(RuntimeError):
    """The rounded dual could not be repaired within the iteration cap.  Operational, not a verdict."""


def solver_available() -> bool:
    try:
        import cvxpy  # noqa: F401
    except ImportError:
        return False
    return True


def _import_cvxpy():
    try:
        import cvxpy
    except ImportError as exc:
        raise SDPSolverUnavailable(
            "cvxpy is not installed; install requirements-sdp-solver.txt into a separate "
            "environment.  The exact replayer does not need it.") from exc
    return cvxpy


def _scalar_float(value: object, field: RF.RealQuadraticTower) -> float:
    return PH.parse_scalar(value, field).to_float()


# ---------------------------------------------------------------------------
# Numerical solve
# ---------------------------------------------------------------------------

def solve_relaxation(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    *,
    solver: str = DEFAULT_SOLVER,
    solver_tolerance: float = 1e-9,
    solver_max_iterations: int = 200_000,
) -> dict[str, object]:
    """Solve ``maximize L`` over Hermitian PSD Gram blocks and free multipliers.

    Returns the untrusted numerical proposal: float Gram parts per block,
    multipliers, the objective, and solver diagnostics.
    """
    SDP.validate_sdp_problem(problem, hamiltonian)
    if solver not in SUPPORTED_SOLVERS:
        raise SDPSolverUnavailable("unsupported solver %r; choose one of %s" % (solver, SUPPORTED_SOLVERS))
    cp = _import_cvxpy()
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    blocks = body["gram_blocks"]
    operator_count = len(body["constraint_operators"])
    embedded, real_parts, imaginary_parts, constraints = [], [], [], []
    for block in blocks:
        n = len(block["basis_words"])
        matrix = cp.Variable((2 * n, 2 * n), symmetric=True)
        constraints.append(matrix >> 0)
        real = matrix[:n, :n]
        upper_right = matrix[:n, n:]
        constraints.append(real == matrix[n:, n:])
        constraints.append(upper_right == -upper_right.T)
        embedded.append(matrix)
        real_parts.append(real)
        imaginary_parts.append(matrix[n:, :n])          # B = lower-left block of [[A, -B], [B, A]]
    lower = cp.Variable()
    multipliers = cp.Variable(operator_count) if operator_count else None
    for row in body["coefficient_constraints"]:
        expression = 0
        for term in row["gram_terms"]:
            coefficient = float(Fraction(term["coefficient"]["numerator"], term["coefficient"]["denominator"]))
            variable = (real_parts if term["part"] == SDP.GRAM_PART_REAL else imaginary_parts)[term["block"]]
            expression = expression + coefficient * variable[term["row"], term["column"]]
        if row["lower_bound_coefficient"]:
            expression = expression + lower
        for ordinal, value in enumerate(row["multiplier_coefficients"]):
            coefficient = _scalar_float(value, field)
            if coefficient:
                expression = expression + coefficient * multipliers[ordinal]
        constraints.append(expression == _scalar_float(row["right_hand_side"], field))
    program = cp.Problem(cp.Maximize(lower), constraints)
    started = time.time()
    options = {"verbose": False}
    if solver == "SCS":
        options.update({"eps": solver_tolerance, "max_iters": solver_max_iterations})
    else:
        options.update({"tol_gap_abs": solver_tolerance, "tol_gap_rel": solver_tolerance,
                        "tol_feas": solver_tolerance, "max_iter": min(solver_max_iterations, 10_000)})
    import warnings
    with warnings.catch_warnings():
        # The "solution may be inaccurate" warning duplicates program.status, which is
        # recorded in the proposal; the exact replayer decides acceptance regardless.
        warnings.simplefilter("ignore", UserWarning)
        program.solve(solver=getattr(cp, solver), **options)
    wall = time.time() - started
    if program.status not in ("optimal", "optimal_inaccurate"):
        raise SDPCertificateRepairFailed("numerical solver returned status %r" % program.status)
    return {
        "solver": solver,
        "solver_status": program.status,
        "objective": float(lower.value),
        "multipliers": [float(v) for v in (multipliers.value if operator_count else [])],
        "gram_real_parts": [part.value.tolist() for part in real_parts],
        "gram_imaginary_parts": [part.value.tolist() for part in imaginary_parts],
        "wall_seconds": wall,
        "controls": [
            {"name": "solver_tolerance", "semantic_role": CONTROL_ROLES["solver_tolerance"], "value": solver_tolerance},
            {"name": "solver_max_iterations", "semantic_role": CONTROL_ROLES["solver_max_iterations"], "value": solver_max_iterations},
        ],
    }


# ---------------------------------------------------------------------------
# Rationalization and exact repair
# ---------------------------------------------------------------------------

def _rationalize(value: float, field: RF.RealQuadraticTower, limit: int) -> RF.Scalar:
    if not math.isfinite(value):
        raise SDPCertificateRepairFailed("numerical proposal contains a non-finite value")
    return field.embed(Fraction(value).limit_denominator(limit))


def _min_eigenvalue_real_embedding(real, imaginary) -> float:
    import numpy as np
    n = len(real)
    a = np.array([[v.to_float() for v in row] for row in real])
    b = np.array([[v.to_float() for v in row] for row in imaginary])
    embedded = np.block([[a, -b], [b, a]])
    return float(np.linalg.eigvalsh((embedded + embedded.T) / 2)[0])


def exact_certificate_from_proposal(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
    *,
    denominator_limit: int = DEFAULT_DENOMINATOR_LIMIT,
    repair_iteration_cap: int = MAX_REPAIR_ITERATIONS,
) -> tuple[dict[str, object], dict[str, object], dict[str, object]]:
    """Round, absorb residuals, repair positivity, and return (certificate, receipt, log)."""
    SDP.validate_sdp_problem(problem, hamiltonian)
    if type(denominator_limit) is not int or denominator_limit < 1:
        raise SDPCertificateRepairFailed("denominator_limit must be a positive integer")
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    blocks = body["gram_blocks"]
    operators = SDP.problem_constraint_operators(problem, hamiltonian)
    # 1. rationalize
    real_parts, imaginary_parts = [], []
    for block, real, imaginary in zip(blocks, proposal["gram_real_parts"], proposal["gram_imaginary_parts"], strict=True):
        n = len(block["basis_words"])
        exact_real = [[field.zero() for _ in range(n)] for _ in range(n)]
        exact_imaginary = [[field.zero() for _ in range(n)] for _ in range(n)]
        for r in range(n):
            for c in range(r, n):
                value = _rationalize((real[r][c] + real[c][r]) / 2, field, denominator_limit)
                exact_real[r][c] = value
                exact_real[c][r] = value
                if c > r:
                    skew = _rationalize((imaginary[r][c] - imaginary[c][r]) / 2, field, denominator_limit)
                    exact_imaginary[r][c] = skew
                    exact_imaginary[c][r] = -skew
        real_parts.append(exact_real)
        imaginary_parts.append(exact_imaginary)
    multipliers = [_rationalize(v, field, denominator_limit) for v in proposal["multipliers"]]
    lower = _rationalize(proposal["objective"], field, denominator_limit)
    coefficients = SDP._hamiltonian_coefficients(hamiltonian)
    identity = SDP._identity(hamiltonian)
    rows = body["coefficient_constraints"]

    def target(word: str) -> RF.Scalar:
        value = coefficients.get(word, field.zero())
        if word == identity:
            value = value - lower
        for multiplier, operator in zip(multipliers, operators, strict=True):
            value = value - multiplier * operator.get(word, field.zero())
        return value

    # 2a. rows without Gram terms are fixed through a multiplier (they constrain only mu).
    for row in rows:
        if row["gram_terms"]:
            continue
        word = row["pauli_word"]
        residual = target(word)          # expansion is zero for such a word
        if not residual:
            continue
        pivot = next((k for k, value in enumerate(row["multiplier_coefficients"])
                      if PH.parse_scalar(value, field)), None)
        if pivot is None:
            raise SDPCertificateRepairFailed("word %s has neither Gram terms nor multiplier terms" % word)
        multipliers[pivot] = multipliers[pivot] + residual / PH.parse_scalar(row["multiplier_coefficients"][pivot], field)
    # 2b. absorb every remaining residual into one Gram variable of its own row.
    absorbed = 0
    expansion = SDP._expand_grams(problem, list(zip(real_parts, imaginary_parts)), field)
    for row in rows:
        if not row["gram_terms"]:
            continue
        word = row["pauli_word"]
        current_real, current_imaginary = expansion.get(word, (field.zero(), field.zero()))
        if current_imaginary:
            raise SDPCertificateRepairFailed("Hermitian expansion produced an imaginary coefficient")
        residual = target(word) - current_real
        if not residual:
            continue
        term = row["gram_terms"][0]
        coefficient = Fraction(term["coefficient"]["numerator"], term["coefficient"]["denominator"])
        delta = residual / coefficient
        r, c, block = term["row"], term["column"], term["block"]
        if term["part"] == SDP.GRAM_PART_REAL:
            real_parts[block][r][c] = real_parts[block][r][c] + delta
            if r != c:
                real_parts[block][c][r] = real_parts[block][c][r] + delta
        else:
            imaginary_parts[block][r][c] = imaginary_parts[block][r][c] + delta
            imaginary_parts[block][c][r] = imaginary_parts[block][c][r] - delta
        absorbed += 1
    # 3. exact positivity by diagonal shift, paid for by the bound.
    shift_total = field.zero()
    iterations = 0
    for ordinal, (real, imaginary) in enumerate(zip(real_parts, imaginary_parts, strict=True)):
        n = len(real)
        epsilon = None
        while not SDP.exact_hermitian_psd(real, imaginary):
            iterations += 1
            if iterations > repair_iteration_cap:
                raise SDPCertificateRepairFailed(
                    "Gram block %d could not be made positive semidefinite within the repair cap" % ordinal)
            if epsilon is None:
                minimum = _min_eigenvalue_real_embedding(real, imaginary)
                epsilon = field.embed(Fraction(max(-minimum, 0.0) * 1.25 + 1e-15).limit_denominator(denominator_limit * 1000))
                if not epsilon:
                    epsilon = field.embed(Fraction(1, denominator_limit))
            else:
                epsilon = epsilon * 2
            for i in range(n):
                real[i][i] = real[i][i] + epsilon
            shift_total = shift_total + epsilon * n
            lower = lower - epsilon * n
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, lower, real_parts, imaginary_parts=imaginary_parts,
        multipliers=multipliers,
        method="%s:%s" % (NUMERICAL_METHOD_PREFIX, proposal["solver"]))
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    log = {
        "solver": proposal["solver"],
        "solver_status": proposal["solver_status"],
        "numerical_objective": proposal["objective"],
        "certified_lower_bound_float": lower.to_float(),
        "residual_absorptions": absorbed,
        "psd_repair_iterations": iterations,
        "psd_diagonal_shift_total": shift_total.to_float(),
        "controls": list(proposal.get("controls", [])) + [
            {"name": "denominator_limit", "semantic_role": CONTROL_ROLES["denominator_limit"], "value": denominator_limit},
            {"name": "repair_iteration_cap", "semantic_role": CONTROL_ROLES["repair_iteration_cap"], "value": repair_iteration_cap},
        ],
        "solver_output_trusted": False,
    }
    return certificate, receipt, log


def certify_numerically(
    hamiltonian: dict[str, object],
    *,
    energy_scope: dict[str, object] | None = None,
    pauli_weight_max: int | None = None,
    gram_bases: Sequence[Sequence[str]] | None = None,
    solver: str = DEFAULT_SOLVER,
    denominator_limit: int = DEFAULT_DENOMINATOR_LIMIT,
    solver_tolerance: float = 1e-9,
) -> dict[str, object]:
    """Compile, solve numerically, round and repair, and replay exactly in one call."""
    problem = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=energy_scope, pauli_weight_max=pauli_weight_max, gram_bases=gram_bases)
    proposal = solve_relaxation(problem, hamiltonian, solver=solver, solver_tolerance=solver_tolerance)
    certificate, receipt, log = exact_certificate_from_proposal(
        problem, hamiltonian, proposal, denominator_limit=denominator_limit)
    if pauli_weight_max is not None:
        log["controls"].append({"name": "pauli_weight_max", "semantic_role": CONTROL_ROLES["pauli_weight_max"], "value": pauli_weight_max})
    return {"problem": problem, "certificate": certificate, "receipt": receipt, "log": log}
