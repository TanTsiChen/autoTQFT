"""Untrusted numerical SDP proposer for the exact SOHS ground-energy lane.

The backend solves the compiled relaxation with an interior-point or
first-order SDP solver, then rounds the numerical dual to exact field elements
and repairs it so that the unchanged exact replayer
(``sdp_ground_energy_candidate.verify_sdp_certificate``) can accept it:

1. every Gram variable, multiplier, and the bound are rationalized with a
   bounded denominator (a search control; it never enters a verdict);
2. each ordinary-Pauli coefficient equation is made exact by distributing its
   residual over its Gram entries with minimum Frobenius norm (or adjusting
   a multiplier when no Gram entry occurs);
3. a U(1)-charge-blocked proposal is changed back to the ordinary Pauli basis
   for step 2 and then exactly twirled back into fixed-charge blocks; and
4. every Gram block is made exactly positive semidefinite by a diagonal shift
   whose operator expansion is replayed and paid for by lowering the bound.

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
    "u1_charge_graded": "physical_scope",
    "real_gram": "lossless_transform",
}


class SDPSolverUnavailable(RuntimeError):
    """The optional numerical solver dependency is not importable.  Operational, not a verdict."""


class SDPCertificateRepairFailed(RuntimeError):
    """The rounded dual could not be repaired within the iteration cap.  Operational, not a verdict."""


def solver_available() -> bool:
    """True only when cvxpy AND at least one supported conic solver (Clarabel or SCS) are installed."""
    try:
        import cvxpy
    except ImportError:
        return False
    return bool(installed_supported_solvers(cvxpy))


def installed_supported_solvers(cvxpy_module=None) -> tuple[str, ...]:
    """The supported solvers cvxpy reports as installed, in ``SUPPORTED_SOLVERS`` order."""
    if cvxpy_module is None:
        cvxpy_module = _import_cvxpy()
    try:
        installed = set(cvxpy_module.installed_solvers())
    except Exception:  # cvxpy probing failure is an operational state, not a solver
        return ()
    return tuple(name for name in SUPPORTED_SOLVERS if name in installed)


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
    real_gram: bool = False,
    solver_progress: bool = False,
) -> dict[str, object]:
    """Solve ``maximize L`` over Hermitian PSD Gram blocks and free multipliers.

    The relaxation is modelled in vectorized form: one sparse linear system over
    the concatenated upper-triangular Gram variables, the bound, and the
    multipliers, plus one PSD variable per block (the real embedding
    ``[[A, -B], [B, A]]``) linked to those variables by a sparse selection
    matrix.  Returns the untrusted numerical proposal: float Gram parts per
    block, multipliers, the objective, and solver diagnostics. ``real_gram``
    requires real H and conjugation-even or conjugation-odd constraints.
    Each basis word is made real by the exact phase i^(Y-count mod 2), then
    conjugation averaging permits an n-dimensional real cone with identical
    optimum and sets odd-constraint multipliers to zero.
    """
    SDP.validate_sdp_problem(problem, hamiltonian)
    if type(real_gram) is not bool:
        raise ValueError("real_gram must be Boolean")
    if type(solver_progress) is not bool:
        raise ValueError("solver_progress must be Boolean")
    if type(solver_tolerance) not in (int, float) or not math.isfinite(solver_tolerance) or solver_tolerance <= 0:
        raise ValueError("solver_tolerance must be finite and positive")
    if type(solver_max_iterations) is not int or solver_max_iterations < 1:
        raise ValueError("solver_max_iterations must be a positive integer")
    odd_constraints = []
    if real_gram:
        # Multiplying each imaginary Pauli basis word by i makes it real.
        # Under conjugation, a purely imaginary Hermitian localizer changes
        # sign, so its real multiplier averages to zero. No equation is dropped.
        words = [term["pauli_word"] for term in hamiltonian["body"]["subject"]["terms"]]
        if any(word.count("Y") % 2 for word in words):
            raise ValueError("real Gram reduction requires real H")
        for k, operator in enumerate(problem["body"]["constraint_operators"]):
            parities = {term["pauli_word"].count("Y") % 2 for term in operator["terms"]}
            if len(parities) != 1:
                raise ValueError("real Gram reduction requires conjugation-definite constraints")
            if 1 in parities:
                odd_constraints.append(k)
    if solver not in SUPPORTED_SOLVERS:
        raise SDPSolverUnavailable("unsupported solver %r; choose one of %s" % (solver, SUPPORTED_SOLVERS))
    cp = _import_cvxpy()
    if solver not in installed_supported_solvers(cp):
        raise SDPSolverUnavailable("solver %r is not installed in this cvxpy environment (installed supported: %s)"
                                   % (solver, ", ".join(installed_supported_solvers(cp)) or "none"))
    import numpy as np
    import scipy.sparse as sparse
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    blocks = body["gram_blocks"]
    parities = [[word.count("Y") % 2 for word in block["basis_words"]] for block in blocks]
    operator_count = len(body["constraint_operators"])
    # Variable layout: per block, A[r][c] for r <= c (real), then B[r][c] for r < c (imaginary).
    variable_index: dict[tuple[int, int, int, str], int] = {}
    block_slices = []
    column = 0
    for ordinal, block in enumerate(blocks):
        n = len(block["basis_words"])
        start_column = column
        for r in range(n):
            for c in range(r, n):
                part = (SDP.GRAM_PART_IMAGINARY if real_gram and parities[ordinal][r] != parities[ordinal][c]
                        else SDP.GRAM_PART_REAL)
                variable_index[(ordinal, r, c, part)] = column
                column += 1
        if not real_gram:
            for r in range(n):
                for c in range(r + 1, n):
                    variable_index[(ordinal, r, c, SDP.GRAM_PART_IMAGINARY)] = column
                    column += 1
        block_slices.append((start_column, column))
    variable_count = column
    rows = body["coefficient_constraints"]
    equation_count = len(rows)
    row_indices, column_indices, values = [], [], []
    bound_coefficients = np.zeros(equation_count)
    multiplier_coefficients = np.zeros((equation_count, max(operator_count, 1)))
    right_hand_side = np.zeros(equation_count)
    for i, row in enumerate(rows):
        for term in row["gram_terms"]:
            key = (term["block"], term["row"], term["column"], term["part"])
            if key not in variable_index:
                continue                  # fixed to zero in the exactly rephased real basis
            row_indices.append(i)
            column_indices.append(variable_index[key])
            values.append(float(Fraction(term["coefficient"]["numerator"], term["coefficient"]["denominator"])))
        bound_coefficients[i] = row["lower_bound_coefficient"]
        for k, value in enumerate(row["multiplier_coefficients"]):
            multiplier_coefficients[i, k] = _scalar_float(value, field)
        right_hand_side[i] = _scalar_float(row["right_hand_side"], field)
    system = sparse.csr_matrix((values, (row_indices, column_indices)), shape=(equation_count, variable_count))
    x = cp.Variable(variable_count)
    lower = cp.Variable()
    multipliers = cp.Variable(operator_count) if operator_count else None
    expression = system @ x + bound_coefficients * lower
    if operator_count:
        expression = expression + sparse.csr_matrix(multiplier_coefficients) @ multipliers
    constraints = [expression == right_hand_side]
    if odd_constraints:
        constraints.append(multipliers[odd_constraints] == 0)
    embeddings = []
    for ordinal, block in enumerate(blocks):
        n = len(block["basis_words"])
        dimension = n if real_gram else 2 * n
        matrix = cp.Variable((dimension, dimension), PSD=True)
        if not real_gram:
            constraints.append(matrix[:n, :n] == matrix[n:, n:])
            constraints.append(matrix[:n, n:] == -matrix[n:, :n])
        # Column-major vec index of entry (row, col) of the 2n x 2n embedding is col * 2n + row.
        start_column, stop_column = block_slices[ordinal]
        local_rows, local_columns, local_values = [], [], []
        for (b, r, c, part), global_column in variable_index.items():
            if b != ordinal:
                continue
            local_rows.append(global_column - start_column)
            local_columns.append(c * dimension + r if real_gram or part == SDP.GRAM_PART_REAL else c * dimension + (n + r))
            local_values.append((-1 if parities[b][r] else 1) if real_gram and part == SDP.GRAM_PART_IMAGINARY else 1)
        selection = sparse.csr_matrix((local_values, (local_rows, local_columns)),
                                      shape=(stop_column - start_column, dimension * dimension))
        constraints.append(selection @ cp.vec(matrix, order="F") == x[start_column:stop_column])
        embeddings.append(matrix)
    program = cp.Problem(cp.Maximize(lower), constraints)
    started = time.time()
    options = {"verbose": False, "solver_verbose": solver_progress}
    if solver == "SCS":
        options.update({"eps": solver_tolerance, "max_iters": solver_max_iterations})
    else:
        options.update({"tol_gap_abs": solver_tolerance, "tol_gap_rel": solver_tolerance,
                        "tol_feas": solver_tolerance, "max_iter": solver_max_iterations})
    import warnings
    from contextlib import redirect_stdout
    import sys
    class SafeObserver:
        def __init__(self, stream):
            self.stream = stream
        def write(self, value):
            try:
                return self.stream.write(value)
            except Exception:
                return len(value)
        def flush(self):
            try:
                self.stream.flush()
            except Exception:
                pass
    with warnings.catch_warnings(), redirect_stdout(SafeObserver(sys.stdout)):
        # The "solution may be inaccurate" warning duplicates program.status, which is
        # recorded in the proposal; the exact replayer decides acceptance regardless.
        warnings.simplefilter("ignore", UserWarning)
        program.solve(solver=getattr(cp, solver), **options)
    wall = time.time() - started
    if program.status not in ("optimal", "optimal_inaccurate"):
        raise SDPCertificateRepairFailed("numerical solver returned status %r" % program.status)
    real_parts, imaginary_parts = [], []
    for ordinal, block in enumerate(blocks):
        n = len(block["basis_words"])
        embedding = np.asarray(embeddings[ordinal].value)
        if real_gram:
            phases = np.array([1j if parity else 1 for parity in parities[ordinal]])
            matrix = phases.conj()[:, None] * embedding * phases[None, :]
            real, imaginary = matrix.real, matrix.imag
        else:
            real = (embedding[:n, :n] + embedding[n:, n:]) / 2
            imaginary = (embedding[n:, :n] - embedding[:n, n:]) / 2
        real_parts.append(((real + real.T) / 2).tolist())
        imaginary_parts.append(((imaginary - imaginary.T) / 2).tolist())
    multiplier_values = [float(v) for v in (np.atleast_1d(multipliers.value) if operator_count else [])]
    for k in odd_constraints:
        multiplier_values[k] = 0.0
    return {
        "solver": solver,
        "solver_status": program.status,
        "objective": float(lower.value),
        "multipliers": multiplier_values,
        "gram_real_parts": real_parts,
        "gram_imaginary_parts": imaginary_parts,
        "wall_seconds": wall,
        "controls": [
            {"name": "solver_tolerance", "semantic_role": CONTROL_ROLES["solver_tolerance"], "value": solver_tolerance},
            {"name": "solver_max_iterations", "semantic_role": CONTROL_ROLES["solver_max_iterations"], "value": solver_max_iterations},
        ] + ([{"name": "real_gram", "semantic_role": CONTROL_ROLES["real_gram"], "value": True}] if real_gram else []),
    }


# ---------------------------------------------------------------------------
# Rationalization and exact repair
# ---------------------------------------------------------------------------

def _rationalize(value: float, field: RF.RealQuadraticTower, limit: int) -> RF.Scalar:
    """Round to the fixed denominator ``limit`` so every rounded entry shares one small denominator."""
    if not math.isfinite(value):
        raise SDPCertificateRepairFailed("numerical proposal contains a non-finite value")
    return field.embed(Fraction(round(value * limit), limit))


def _min_eigenvalue_real_embedding(real, imaginary) -> float:
    import numpy as np
    n = len(real)
    a = np.array([[v.to_float() for v in row] for row in real])
    b = np.array([[v.to_float() for v in row] for row in imaginary])
    embedded = np.block([[a, -b], [b, a]])
    return float(np.linalg.eigvalsh((embedded + embedded.T) / 2)[0])


def _rationalize_and_absorb_pauli(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
    denominator_limit: int,
):
    """Project a numerical ordinary-Pauli proposal onto the exact affine space."""
    if SDP.basis_policy_is_u1_charge_graded(
            problem["body"]["basis_policy"]["kind"]):
        raise SDPCertificateRepairFailed("Pauli residual absorption received a charge-graded problem")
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
    # 2b. A Pauli Gram variable occurs in exactly one coefficient row. Thus
    # these corrections do not disturb other equations. Minimize the sum of
    # squared Frobenius norms: an off-diagonal variable has weight two and a
    # diagonal variable weight one. Delta_j = residual (c_j/w_j)/sum(c_j^2/w_j).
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
        terms = [(term, Fraction(term["coefficient"]["numerator"], term["coefficient"]["denominator"]),
                  1 if term["row"] == term["column"] else 2) for term in row["gram_terms"]]
        norm = sum(coefficient ** 2 / weight for _, coefficient, weight in terms)
        for term, coefficient, weight in terms:
            delta = residual * (coefficient / (weight * norm))
            r, c, block = term["row"], term["column"], term["block"]
            if term["part"] == SDP.GRAM_PART_REAL:
                real_parts[block][r][c] = real_parts[block][r][c] + delta
                if r != c:
                    real_parts[block][c][r] = real_parts[block][c][r] + delta
            else:
                imaginary_parts[block][r][c] = imaginary_parts[block][r][c] + delta
                imaginary_parts[block][c][r] = imaginary_parts[block][c][r] - delta
        absorbed += 1
    return real_parts, imaginary_parts, multipliers, lower, absorbed


def _complex_multiply(left, right):
    left_real, left_imaginary = left
    right_real, right_imaginary = right
    return (
        left_real * right_real - left_imaginary * right_imaginary,
        left_real * right_imaginary + left_imaginary * right_real,
    )


def _complex_add(left, right):
    return left[0] + right[0], left[1] + right[1]


def _charge_site_indices(problem: dict[str, object], hamiltonian: dict[str, object]) -> list[int]:
    scope = problem["body"]["energy_scope"]
    labels = hamiltonian["body"]["subject"]["site_labels"]
    return [labels.index(label) for label in scope["number_operator"]["site_labels"]]


def _charge_projection_groups(problem):
    """Keep independent diagonal local blocks; merge ladder blocks for basis change.

    Overlapping local positive cones are independent, so their repeated I/Z
    words must never be identified as one Gram variable during repair.
    """
    blocks = problem["body"]["gram_blocks"]
    if problem["body"]["basis_policy"]["kind"] == SDP.BASIS_POLICY_U1_CHARGE_WEIGHT:
        return [list(range(len(blocks)))]
    diagonal, ladder = [], []
    for index, block in enumerate(blocks):
        if all(set(word) <= set("IZ") for word in block["basis_words"]):
            diagonal.append([index])
        else:
            ladder.append(index)
    return ([ladder] if ladder else []) + diagonal


def _charge_proposal_in_pauli_basis(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
):
    """Apply ``G_pauli = T^dagger G_charge T`` to an untrusted float proposal."""
    body = problem["body"]
    pauli_bases, real_parts, imaginary_parts = [], [], []
    for group in _charge_projection_groups(problem):
        pauli_words, pauli_gram = _charge_group_in_pauli_basis(
            problem, hamiltonian, proposal, group)
        pauli_bases.append(pauli_words)
        real_parts.append(pauli_gram.real.tolist())
        imaginary_parts.append(pauli_gram.imag.tolist())
    pauli_problem = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=body["energy_scope"], gram_bases=pauli_bases,
        number_localizing=body.get("number_localizing", False),
        number_hopping_localizing=body.get("number_hopping_localizing"))
    converted = dict(proposal)
    converted["gram_real_parts"] = real_parts
    converted["gram_imaginary_parts"] = imaginary_parts
    return pauli_problem, converted


def _charge_group_in_pauli_basis(problem, hamiltonian, proposal, group):
    import numpy as np
    field = PH.hamiltonian_field(hamiltonian)
    body = problem["body"]
    charge_words = [word for index in group for word in body["gram_blocks"][index]["basis_words"]]
    pauli_words = sorted({
        pauli_word
        for word in charge_words
        for pauli_word in SDP.gram_basis_operator(
            word, field, charge_graded=True)
    })
    if len(charge_words) != len(pauli_words):
        raise SDPCertificateRepairFailed(
            "U(1) basis change is not a square dimension-preserving transformation")
    declared_charge_words = set(charge_words)
    selected_sites = _charge_site_indices(problem, hamiltonian)
    reverse_words = {
        charge_word
        for pauli_word in pauli_words
        for charge_word in SDP.pauli_word_in_u1_basis(
            pauli_word, selected_sites, field)
    }
    if reverse_words != declared_charge_words:
        raise SDPCertificateRepairFailed(
            "explicit U(1) Gram bases are not closed under the exact Pauli basis change")
    pauli_index = {word: ordinal for ordinal, word in enumerate(pauli_words)}
    transformation = np.zeros((len(charge_words), len(pauli_words)), dtype=complex)
    row = 0
    full_charge_gram = np.zeros((len(charge_words), len(charge_words)), dtype=complex)
    offset = 0
    for index in group:
        block = body["gram_blocks"][index]
        real = proposal["gram_real_parts"][index]
        imaginary = proposal["gram_imaginary_parts"][index]
        size = len(block["basis_words"])
        block_matrix = np.asarray(real, dtype=float) + 1j * np.asarray(imaginary, dtype=float)
        if block_matrix.shape != (size, size):
            raise SDPCertificateRepairFailed("numerical charge Gram block has the wrong shape")
        full_charge_gram[offset:offset + size, offset:offset + size] = block_matrix
        for word in block["basis_words"]:
            for pauli_word, (real_coefficient, imaginary_coefficient) in SDP.gram_basis_operator(
                    word, field, charge_graded=True).items():
                transformation[row, pauli_index[pauli_word]] = (
                    real_coefficient.to_float() + 1j * imaginary_coefficient.to_float())
            row += 1
        offset += size
    pauli_gram = transformation.conj().T @ full_charge_gram @ transformation
    return pauli_words, pauli_gram


def _pauli_gram_in_charge_blocks(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    pauli_problem: dict[str, object],
    pauli_real,
    pauli_imaginary,
):
    """Exactly twirl the Pauli projection groups into the declared charge blocks.

    If ``v_pauli = S v_charge``, this computes the equal-charge diagonal of
    ``S^dagger G_pauli S``.  Dropping unequal-charge entries is exact U(1)
    averaging.  Because the represented operator is U(1)-invariant, the
    polynomial identity is unchanged.
    """
    field = PH.hamiltonian_field(hamiltonian)
    zero = (field.zero(), field.zero())
    selected_sites = _charge_site_indices(problem, hamiltonian)
    group_of_block = {block: group for group, blocks in enumerate(_charge_projection_groups(problem))
                      for block in blocks}
    group_sources = []
    for pauli_block in pauli_problem["body"]["gram_blocks"]:
        sources = {}
        for index, pauli_word in enumerate(pauli_block["basis_words"]):
            for charge_word, coefficient in SDP.pauli_word_in_u1_basis(
                    pauli_word, selected_sites, field).items():
                sources.setdefault(charge_word, []).append((index, coefficient))
        group_sources.append(sources)
    real_parts, imaginary_parts = [], []
    for ordinal, block in enumerate(problem["body"]["gram_blocks"]):
        group = group_of_block[ordinal]
        sources = group_sources[group]
        words = block["basis_words"]
        size = len(words)
        exact_real = [[field.zero() for _ in range(size)] for _ in range(size)]
        exact_imaginary = [[field.zero() for _ in range(size)] for _ in range(size)]
        for row, left_word in enumerate(words):
            for column, right_word in enumerate(words):
                value = zero
                for left_index, left_coefficient in sources[left_word]:
                    conjugate_left = (left_coefficient[0], -left_coefficient[1])
                    for right_index, right_coefficient in sources[right_word]:
                        gram_entry = (
                            pauli_real[group][left_index][right_index],
                            pauli_imaginary[group][left_index][right_index],
                        )
                        value = _complex_add(
                            value,
                            _complex_multiply(
                                _complex_multiply(conjugate_left, gram_entry),
                                right_coefficient,
                            ),
                        )
                exact_real[row][column], exact_imaginary[row][column] = value
        real_parts.append(exact_real)
        imaginary_parts.append(exact_imaginary)
    return real_parts, imaginary_parts


def _initial_shift(real_parts, imaginary_parts, field, denominator_limit):
    minimum = min(
        _min_eigenvalue_real_embedding(real, imaginary)
        for real, imaginary in zip(real_parts, imaginary_parts, strict=True)
    )
    epsilon = field.embed(Fraction(
        math.ceil((max(-minimum, 0.0) * 1.25 + 1e-15) * denominator_limit * 1000),
        denominator_limit * 1000,
    ))
    return epsilon or field.embed(Fraction(1, denominator_limit))


def _repair_pauli_psd(real_parts, imaginary_parts, lower, field, denominator_limit, cap, progress=None):
    """Repair ordinary unitary-Pauli blocks independently."""
    shift_total = field.zero()
    iterations = 0
    for ordinal, (real, imaginary) in enumerate(zip(real_parts, imaginary_parts, strict=True)):
        n = len(real)
        epsilon = None
        block_iterations = 0                      # the cap is per block: every block may need its own shift
        while not SDP.exact_hermitian_psd(real, imaginary, progress=progress):
            iterations += 1
            block_iterations += 1
            if block_iterations > cap:
                raise SDPCertificateRepairFailed(
                    "Gram block %d could not be made positive semidefinite within the per-block repair cap" % ordinal)
            if epsilon is None:
                epsilon = _initial_shift([real], [imaginary], field, denominator_limit)
            else:
                epsilon = epsilon * 2
            for i in range(n):
                real[i][i] = real[i][i] + epsilon
            shift_total = shift_total + epsilon * n
            lower = lower - epsilon * n
    return real_parts, imaginary_parts, lower, shift_total, iterations


def _repair_charge_psd(problem, hamiltonian, real_parts, imaginary_parts, lower,
                       field, denominator_limit, cap, progress=None):
    """Repair every charge block by one common shift with exact scalar replay."""
    expansion = SDP.uniform_gram_diagonal_expansion(problem, hamiltonian)
    identity = "I" * len(hamiltonian["body"]["subject"]["site_labels"])
    if set(expansion) != {identity} or expansion[identity][1] or expansion[identity][0] <= 0:
        raise SDPCertificateRepairFailed(
            "uniform U(1)-block diagonal shift did not replay as a positive scalar identity")
    scalar = expansion[identity][0]
    shift_total = field.zero()
    iterations = 0
    epsilon = None
    while any(not SDP.exact_hermitian_psd(real, imaginary, progress=progress)
              for real, imaginary in zip(real_parts, imaginary_parts, strict=True)):
        iterations += 1
        if iterations > cap:
            raise SDPCertificateRepairFailed(
                "charge blocks could not be made positive semidefinite within the common-shift repair cap")
        epsilon = (_initial_shift(real_parts, imaginary_parts, field, denominator_limit)
                   if epsilon is None else epsilon * 2)
        for real in real_parts:
            for index in range(len(real)):
                real[index][index] = real[index][index] + epsilon
        paid = epsilon * scalar
        shift_total = shift_total + paid
        lower = lower - paid
    return real_parts, imaginary_parts, lower, shift_total, iterations


def exact_certificate_from_proposal(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
    proposal: dict[str, object],
    *,
    denominator_limit: int = DEFAULT_DENOMINATOR_LIMIT,
    repair_iteration_cap: int = MAX_REPAIR_ITERATIONS,
    progress=None,
) -> tuple[dict[str, object], dict[str, object], dict[str, object]]:
    """Round, project exactly, repair positivity, and return certificate evidence."""
    SDP.validate_sdp_problem(problem, hamiltonian)
    if type(denominator_limit) is not int or denominator_limit < 1:
        raise SDPCertificateRepairFailed("denominator_limit must be a positive integer")
    if type(repair_iteration_cap) is not int or repair_iteration_cap < 1:
        raise SDPCertificateRepairFailed("repair_iteration_cap must be a positive integer")
    field = PH.hamiltonian_field(hamiltonian)
    charge_graded = SDP.basis_policy_is_u1_charge_graded(
        problem["body"]["basis_policy"]["kind"])
    def observe(message):
        if progress is not None:
            try:
                progress(message)
            except Exception:
                pass
    observe("exact projection: charge-to-Pauli transform start")
    projection_problem, projection_proposal = (
        _charge_proposal_in_pauli_basis(problem, hamiltonian, proposal)
        if charge_graded else (problem, proposal)
    )
    observe("exact projection: rationalization and affine correction start")
    pauli_real, pauli_imaginary, multipliers, lower, absorbed = _rationalize_and_absorb_pauli(
        projection_problem, hamiltonian, projection_proposal, denominator_limit)
    if charge_graded:
        observe("exact projection: inverse basis transform and U(1) twirl start")
        real_parts, imaginary_parts = _pauli_gram_in_charge_blocks(
            problem, hamiltonian, projection_problem,
            pauli_real, pauli_imaginary)
        real_parts, imaginary_parts, lower, shift_total, iterations = _repair_charge_psd(
            problem, hamiltonian, real_parts, imaginary_parts, lower,
            field, denominator_limit, repair_iteration_cap, progress=observe)
    else:
        real_parts, imaginary_parts, lower, shift_total, iterations = _repair_pauli_psd(
            pauli_real, pauli_imaginary, lower, field,
            denominator_limit, repair_iteration_cap, progress=observe)
    observe("exact projection and PSD repair done; certificate assembly start")
    certificate = SDP.build_gram_certificate(
        hamiltonian, problem, lower, real_parts, imaginary_parts=imaginary_parts,
        multipliers=multipliers,
        method="%s:%s" % (NUMERICAL_METHOD_PREFIX, proposal["solver"]))
    receipt = SDP.verify_sdp_certificate(hamiltonian, problem, certificate, progress=observe)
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
        "u1_charge_twirling_replayed": charge_graded,
        "solver_output_trusted": False,
    }
    return certificate, receipt, log


def certify_numerically(
    hamiltonian: dict[str, object],
    *,
    energy_scope: dict[str, object] | None = None,
    pauli_weight_max: int | None = None,
    gram_bases: Sequence[Sequence[str]] | None = None,
    u1_charge_graded: bool = False,
    number_localizing: bool = False,
    number_hopping_localizing: str | None = None,
    real_gram: bool = False,
    solver: str = DEFAULT_SOLVER,
    denominator_limit: int = DEFAULT_DENOMINATOR_LIMIT,
    solver_tolerance: float = 1e-9,
) -> dict[str, object]:
    """Compile, solve numerically, round and repair, and replay exactly in one call."""
    problem = SDP.compile_sdp_problem(
        hamiltonian, energy_scope=energy_scope, pauli_weight_max=pauli_weight_max,
        gram_bases=gram_bases, u1_charge_graded=u1_charge_graded,
        number_localizing=number_localizing, number_hopping_localizing=number_hopping_localizing)
    proposal = solve_relaxation(problem, hamiltonian, solver=solver, solver_tolerance=solver_tolerance,
                                real_gram=real_gram)
    certificate, receipt, log = exact_certificate_from_proposal(
        problem, hamiltonian, proposal, denominator_limit=denominator_limit)
    if pauli_weight_max is not None:
        log["controls"].append({"name": "pauli_weight_max", "semantic_role": CONTROL_ROLES["pauli_weight_max"], "value": pauli_weight_max})
    if u1_charge_graded:
        log["controls"].append({"name": "u1_charge_graded", "semantic_role": CONTROL_ROLES["u1_charge_graded"], "value": True})
    return {"problem": problem, "certificate": certificate, "receipt": receipt, "log": log}
