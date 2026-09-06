"""Solver-neutral SDP lower-bound evidence for finite Pauli Hamiltonians (v2 candidate).

The numerical optimizer is an untrusted proposer. In the finite Gram lane,
a lower bound is accepted only when exact Hermitian Gram matrices over the Hamiltonian's declared real
coefficient field are positive semidefinite and reproduce
``H - L I - sum_k mu_k C_k`` coefficient by coefficient in the Pauli algebra.

Energy scope is an evidence coordinate, not an operator property:

* ``global-ground-energy`` -- no constraint operators; ``H - L I`` is a sum of
  Hermitian squares, so every state has energy at least ``L``.
* ``u1-number-sector`` -- one constraint operator ``C = N_hat - N I`` with
  ``N_hat = sum_s (I - Z_s) / 2`` over the declared sites.  ``C`` vanishes on
  every state of the sector, so ``H - L I - mu C = SOHS`` gives ``<H> >= L``
  for every sector state; the problem compiler additionally requires
  ``[H, N_hat] = 0`` exactly so that the sector is an invariant subspace and
  the bound is a statement about the sector ground eigenvalue.

For a U(1) scope, a weight-bounded Pauli basis can optionally be changed exactly
to the charge-eigenoperator alphabet ``{I, Z, +, -}``, where ``+`` and ``-`` are
hard-core creation and annihilation operators.  U(1) twirling then separates the
Gram matrix into fixed-charge PSD blocks without changing the relaxation value.

The finite Gram bases are an explicit mathematical relaxation coordinate.  A
larger basis may improve a bound; failure or a loose bound has no negative
scientific meaning.  Every finite quantity here is either part of the stated
proposition (the bases, ``pauli_weight_max``, the scope) or an exact
transformation; no operational cap enters a verdict.

Optional ground-state optimality adds explicitly typed eigenstate-expectation
commutators and local PSD forms D_rc=Q_r^dag H Q_c-{Q_r^dag Q_c,H}/2. These
are justified by the ground expectation, not by an operator positivity claim.
For a fixed-number scope all PSD probes must preserve that sector exactly.

A separately labelled spectral-algebra lane verifies univariate SOS multipliers
with complete exact Pauli annihilators. It has its own problem/certificate/
receipt schemas; it does not claim convergence of an ordinary low-degree SDP.

scientific-ref:Wang_et_al_ground_state_SDP@arxiv_2310_05844v5
"""

from __future__ import annotations

import copy
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import math
import time
from typing import Mapping, Sequence

import canonical_identity as CI
import exact_real_field_candidate as RF
import pauli_hamiltonian_candidate as PH


PROBLEM_SCHEMA = "sdp-ground-energy-problem@v2-candidate"
CERTIFICATE_SCHEMA = "sdp-dual-certificate@v2-candidate"
RECEIPT_SCHEMA = "sdp-lower-bound-receipt@v2-candidate"
UPPER_SCHEMA = "variational-ground-energy-upper@v2-candidate"
BRACKET_SCHEMA = "ground-energy-bracket@v2-candidate"

PROBLEM_PREFIX = "sdp-ground-energy-problem-sha256-"
CERTIFICATE_PREFIX = "sdp-dual-certificate-sha256-"
RECEIPT_PREFIX = "sdp-lower-bound-receipt-sha256-"
UPPER_PREFIX = "variational-ground-energy-upper-sha256-"
BRACKET_PREFIX = "ground-energy-bracket-sha256-"

FORMULATION = "hermitian-pauli-sohs-dual-with-subspace-multipliers"
OPTIMALITY_FORMULATION = "hermitian-pauli-ground-state-optimality-dual"
OBJECTIVE = "maximize-scoped-ground-energy-lower-bound"

SCOPE_GLOBAL = "global-ground-energy"
SCOPE_U1_SECTOR = "u1-number-sector"
NUMBER_OPERATOR_KIND = "occupation-sum"
OCCUPIED_Z_EIGENVALUE = -1
CONSTRAINT_ROLE = "vanishes-on-scope-subspace"
STATIONARITY_ROLE = "vanishes-in-energy-eigenstate-expectation"
GROUND_STATE_FORM = "ground-state-local-optimality"

# Basis policies are proposition coordinates, never operational limits.
BASIS_POLICY_SUPPORT = "identity-and-hamiltonian-support"
BASIS_POLICY_WEIGHT = "pauli-weight-bounded"
BASIS_POLICY_U1_CHARGE_WEIGHT = "u1-charge-graded-pauli-weight-bounded"
BASIS_POLICY_U1_CHARGE_EXPLICIT = "u1-charge-graded-caller-explicit-gram-bases"
BASIS_POLICY_EXPLICIT = "caller-explicit-gram-bases"
BASIS_POLICY_KINDS = (
    BASIS_POLICY_SUPPORT,
    BASIS_POLICY_WEIGHT,
    BASIS_POLICY_U1_CHARGE_WEIGHT,
    BASIS_POLICY_U1_CHARGE_EXPLICIT,
    BASIS_POLICY_EXPLICIT,
)
BASIS_POLICY_U1_CHARGE_KINDS = (
    BASIS_POLICY_U1_CHARGE_WEIGHT,
    BASIS_POLICY_U1_CHARGE_EXPLICIT,
)

GRAM_PART_REAL = "real"
GRAM_PART_IMAGINARY = "imaginary"

TERMWISE_METHOD = "termwise-pauli-hermitian-squares"
COMPUTATIONAL_BASIS_METHOD = "exact-computational-basis-product-state"

GRADE_ESTIMATE = "VARIATIONAL_UPPER_ESTIMATE"
GRADE_CERTIFIED = "CERTIFIED_VARIATIONAL_UPPER"

STATUS_CERTIFIED_LOWER = "CERTIFIED_LOWER_BOUND"
STATUS_REJECTED = "REJECTED"
STATUS_BRACKET = "CERTIFIED_FINITE_ENERGY_BRACKET"
STATUS_LOWER_WITH_ESTIMATE = "CERTIFIED_LOWER_WITH_UPPER_ESTIMATE"
STATUS_INCONSISTENT = "INCONSISTENT_EVIDENCE"

SOLVER_BOUNDARY = {
    "numeric_solver_output_trusted": False,
    "optimal_status_is_certificate": False,
    "exact_dual_replay_required": True,
    "solver_dependency_required_for_replay": False,
}
RECEIPT_CLAIM_BOUNDARY = {
    "finite_hamiltonian_only": True,
    "scope_is_declared_evidence_coordinate": True,
    "thermodynamic_limit_established": False,
    "spectral_gap_established": False,
    "phase_identified": False,
    "sdp_optimality_established": False,
}
BRACKET_CLAIM_BOUNDARY = {
    "same_finite_hamiltonian": True,
    "same_energy_scope": True,
    "thermodynamic_limit_established": False,
    "spectral_gap_established": False,
    "phase_identified": False,
}
RECEIPT_CHECKS = (
    "hamiltonian_problem_and_scope_replayed",
    "certificate_bindings_replayed",
    "gram_matrices_exact_psd",
    "pauli_coefficient_identity_exact",
)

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
    """The problem, certificate, or evidence join failed closed.

    A rejection carries no negative scientific meaning: it says only that the
    supplied artifact is not accepted as proof of a lower bound.
    """


class SDPGroundEnergyContradiction(RuntimeError):
    """Two exact replays disagree.

    This is an implementation failure that must surface as an error; it is
    never folded into a verdict or an evidence status.
    """


def _reject(message: str) -> None:
    raise SDPGroundEnergyRejected(message)


def _copy(value):
    return copy.deepcopy(value)


def _identity(document: dict[str, object]) -> str:
    return "I" * len(document["body"]["subject"]["site_labels"])


def _field(hamiltonian: dict[str, object]) -> RF.RealQuadraticTower:
    return PH.hamiltonian_field(hamiltonian)


def _hamiltonian_coefficients(hamiltonian: dict[str, object]) -> dict[str, RF.Scalar]:
    field = _field(hamiltonian)
    return {
        term["pauli_word"]: PH.parse_scalar(term["coefficient"], field)
        for term in hamiltonian["body"]["subject"]["terms"]
    }


def _scalar(value: object, field: RF.RealQuadraticTower, label: str) -> RF.Scalar:
    return PH.as_scalar(value, field, label)


def _parse(value: object, field: RF.RealQuadraticTower, label: str) -> RF.Scalar:
    return PH.parse_scalar(value, field, label)


def _json(value: RF.Scalar) -> object:
    return PH.scalar_json(value)


# ---------------------------------------------------------------------------
# Energy scopes and their constraint operators
# ---------------------------------------------------------------------------

def global_scope() -> dict[str, object]:
    return {"kind": SCOPE_GLOBAL}


def u1_sector_scope(
    hamiltonian: dict[str, object],
    particle_number: int,
    site_labels: Sequence[str] | None = None,
) -> dict[str, object]:
    """The fixed-particle-number sector ``N_hat = sum_s (I - Z_s)/2 = particle_number``.

    Occupation ``1`` is the ``Z = -1`` eigenstate.  ``site_labels`` defaults to
    every Hamiltonian site (hard-core bosons or Jordan--Wigner fermion modes).
    """
    labels = list(hamiltonian["body"]["subject"]["site_labels"])
    selected = labels if site_labels is None else list(site_labels)
    scope = {
        "kind": SCOPE_U1_SECTOR,
        "number_operator": {
            "kind": NUMBER_OPERATOR_KIND,
            "occupied_z_eigenvalue": OCCUPIED_Z_EIGENVALUE,
            "site_labels": selected,
        },
        "particle_number": particle_number,
    }
    validate_energy_scope(scope, hamiltonian)
    return scope


def validate_energy_scope(scope: object, hamiltonian: dict[str, object]) -> None:
    if type(scope) is not dict or "kind" not in scope:
        _reject("energy scope must be an object with a kind")
    if scope["kind"] == SCOPE_GLOBAL:
        if scope != global_scope():
            _reject("global energy scope has extra fields")
        return
    if scope["kind"] != SCOPE_U1_SECTOR:
        _reject("energy scope kind is unsupported")
    if set(scope) != {"kind", "number_operator", "particle_number"}:
        _reject("u1 sector scope has an invalid field set")
    operator = scope["number_operator"]
    if type(operator) is not dict or set(operator) != {
        "kind", "occupied_z_eigenvalue", "site_labels"
    }:
        _reject("u1 sector number operator has an invalid field set")
    if operator["kind"] != NUMBER_OPERATOR_KIND or operator["occupied_z_eigenvalue"] != OCCUPIED_Z_EIGENVALUE:
        _reject("u1 sector number operator convention is unsupported")
    labels = hamiltonian["body"]["subject"]["site_labels"]
    selected = operator["site_labels"]
    if (
        type(selected) is not list or not selected
        or any(label not in labels for label in selected)
        or len(set(selected)) != len(selected)
        or selected != [label for label in labels if label in set(selected)]
    ):
        _reject("u1 sector sites must be a nonempty subset of the Hamiltonian sites in "
                "Hamiltonian order")
    number = scope["particle_number"]
    if type(number) is not int or isinstance(number, bool) or not 0 <= number <= len(selected):
        _reject("u1 sector particle number must be an integer between 0 and the site count")


def scope_constraint_operators(
    scope: dict[str, object],
    hamiltonian: dict[str, object],
    *, number_localizing: bool = False, number_hopping_localizing: str | None = None,
    number_neutral_degree: int | None = None,
) -> list[dict[str, RF.Scalar]]:
    """Exact Pauli sums that vanish identically on the scope subspace."""
    validate_energy_scope(scope, hamiltonian)
    if type(number_localizing) is not bool:
        _reject("number_localizing must be Boolean")
    if number_hopping_localizing not in (None, "hard-core-boson", "jordan-wigner-fermion"):
        _reject("unsupported number_hopping_localizing algebra")
    if number_hopping_localizing is not None and not number_localizing:
        _reject("hopping localization requires number_localizing")
    if number_neutral_degree is not None and (
            type(number_neutral_degree) is not int or not 1<=number_neutral_degree<=3
            or number_localizing or number_hopping_localizing is not None):
        _reject("complete neutral number localization requires degree 1, 2 or 3 without legacy localizers")
    if scope["kind"] == SCOPE_GLOBAL:
        if number_localizing or number_neutral_degree is not None:
            _reject("number localization requires a fixed-number scope")
        return []
    field = _field(hamiltonian)
    labels = hamiltonian["body"]["subject"]["site_labels"]
    index = {label: ordinal for ordinal, label in enumerate(labels)}
    selected = scope["number_operator"]["site_labels"]
    site_count = len(labels)
    half = field.embed("1/2")
    operator: dict[str, RF.Scalar] = {}
    constant = half * len(selected) - field.embed(scope["particle_number"])
    if constant:
        operator[_identity(hamiltonian)] = constant
    for label in selected:
        operator[PH.pauli_word(site_count, {index[label]: "Z"})] = -half
    operators = [operator]
    if number_neutral_degree is not None:
        # Every neutral qubit ladder word on counted sites, including all
        # density-dressed hopping quadratures. Hermitian real/imaginary parts
        # form a complete real basis of this explicitly degree-bounded space.
        from itertools import combinations,product
        complex_c={w:(v,field.zero()) for w,v in operator.items()}
        for weight in range(1,min(number_neutral_degree,len(selected))+1):
            for support in combinations(sorted(index[label] for label in selected),weight):
                for letters in product("Z+-",repeat=weight):
                    if letters.count("+")!=letters.count("-"):continue
                    word=["I"]*site_count
                    for site,letter in zip(support,letters):word[site]=letter
                    word="".join(word);adjoint=word.translate(str.maketrans("+-","-+"))
                    if word>adjoint:continue
                    expansion=gram_basis_operator(word,field,charge_graded=True)
                    for part in (0,1):
                        probe={w:(value[part],field.zero()) for w,value in expansion.items() if value[part]}
                        if not probe:continue
                        localized=PH.pauli_sum_product(complex_c,probe,field)
                        if any(im for re,im in localized.values()):
                            _reject("complete neutral number localizer is not Hermitian")
                        result={w:re for w,(re,im) in localized.items() if re}
                        if result:operators.append(result)
        return operators
    if number_localizing:
        # Z_i commutes with C=N-N0, and C Z_i annihilates every sector vector.
        # Together with C these imply C n_i=0 and C^2=0, not just <C>=0.
        for label in selected:
            site = index[label]
            localized = {}
            for word, coefficient in operator.items():
                letters = list(word)
                letters[site] = "I" if letters[site] == "Z" else "Z"
                localized["".join(letters)] = coefficient
            operators.append(localized)
    if number_hopping_localizing is not None:
        # Both endpoints are counted, so each Hermitian hopping B commutes
        # with C. Thus C B annihilates every vector of this sector, including
        # for a number operator on a strict subset of sites. JW strings on
        # intervening sites are retained in the fermionic profile.
        from itertools import combinations
        complex_c = {word: (value, field.zero()) for word, value in operator.items()}
        for first, second in combinations(sorted(index[label] for label in selected), 2):
            middle = ({site: "Z" for site in range(first + 1, second)}
                      if number_hopping_localizing == "jordan-wigner-fermion" else {})
            for letters, signs in ((("XX", "YY"), (1, 1)), (("XY", "YX"), (1, -1))):
                hopping = {PH.pauli_word(site_count, middle | {first: pair[0], second: pair[1]}):
                           (half * sign, field.zero()) for pair, sign in zip(letters, signs)}
                product = PH.pauli_sum_product(complex_c, hopping, field)
                if any(imaginary for _, imaginary in product.values()):
                    _reject("number-hopping localizer is not Hermitian")
                localized = {word: real for word, (real, _) in product.items() if real}
                if localized:        # remove only an exactly zero polynomial
                    operators.append(localized)
    return operators


def scope_invariance_replayed(scope: dict[str, object], hamiltonian: dict[str, object]) -> bool:
    """``[H, C_k] = 0`` exactly for every constraint operator of the scope."""
    field = _field(hamiltonian)
    hamiltonian_sum = PH.hamiltonian_pauli_sum(hamiltonian)
    for operator in scope_constraint_operators(scope, hamiltonian):
        complex_operator = {word: (value, field.zero()) for word, value in operator.items()}
        if PH.pauli_sum_commutator(hamiltonian_sum, complex_operator, field):
            return False
    return True


def _constraint_operator_rows(
    operators: Sequence[Mapping[str, RF.Scalar]],
    *, role: str = CONSTRAINT_ROLE,
) -> list[dict[str, object]]:
    return [
        {
            "role": role,
            "terms": [
                {"coefficient": _json(value), "pauli_word": word}
                for word, value in sorted(operator.items())
            ],
        }
        for operator in operators
    ]


def stationarity_constraints(hamiltonian, probes):
    """Canonical Hermitian probes A and the nonzero Hermitian sums i[H,A].

    These vanish in eigenstate EXPECTATION, not as subspace operators. Probes
    are explicit real Pauli sums; no approximate commutator is admitted.
    """
    if type(probes) not in (list, tuple):
        _reject("stationarity probes must be an explicit list of Hermitian Pauli sums")
    field = _field(hamiltonian)
    n = len(_identity(hamiltonian))
    canonical, operators = [], []
    for probe in probes:
        if not isinstance(probe, Mapping) or not probe:
            _reject("each stationarity probe must be a nonempty Pauli coefficient map")
        parsed = {}
        for word, value in probe.items():
            if not isinstance(word, str) or len(word) != n or any(s not in "IXYZ" for s in word):
                _reject("invalid stationarity probe word")
            coefficient = PH.as_scalar(value, field)
            if coefficient:
                parsed[word] = coefficient
        if not parsed:
            _reject("zero stationarity probe")
        canonical.append([{ "pauli_word": w, "coefficient": _json(v)} for w, v in sorted(parsed.items())])
        commutator = PH.pauli_sum_commutator(
            PH.hamiltonian_pauli_sum(hamiltonian),
            {w: (v, field.zero()) for w, v in parsed.items()}, field)
        if any(real for real, _ in commutator.values()):
            raise SDPGroundEnergyContradiction("Hermitian stationarity probe has a non-anti-Hermitian commutator")
        operator = {w: -imaginary for w, (_, imaginary) in commutator.items() if imaginary}
        if operator:
            operators.append(operator)
    return canonical, operators


def problem_stationarity_probes(problem):
    """Exact inputs, suitable for recompilation without changing H or scope."""
    return [{t["pauli_word"]: t["coefficient"] for t in probe}
            for probe in problem["body"].get("ground_state_optimality", {}).get("stationarity_probes", [])]


def ordinary_gram_block_count(problem):
    return problem["body"].get("ground_state_optimality", {}).get(
        "psd_block_start", len(problem["body"]["gram_blocks"]))


def _validate_ground_state_bases(hamiltonian, scope, bases, *, charge_graded):
    if type(bases) not in (list, tuple):
        _reject("ground-state PSD bases must be an explicit list")
    if bases:
        _validate_block_words(bases, len(_identity(hamiltonian)), charge_graded=charge_graded)
    field = _field(hamiltonian)
    constraints = scope_constraint_operators(scope, hamiltonian)
    if constraints:
        number = {w: (v, field.zero()) for w, v in constraints[0].items()}
        for basis in bases:
            for word in basis:
                operator = gram_basis_operator(word, field, charge_graded=charge_graded)
                if PH.pauli_sum_commutator(number, operator, field):
                    _reject("ground-state PSD probes must preserve the declared number sector")


def _validate_stationarity_grading(hamiltonian, scope, operators, *, charge_graded):
    if not charge_graded or not operators:
        return
    field = _field(hamiltonian)
    counted_scope = scope if scope["kind"] == SCOPE_U1_SECTOR else u1_sector_scope(hamiltonian,0)
    number = {w: (v, field.zero()) for w, v in scope_constraint_operators(counted_scope, hamiltonian)[0].items()}
    for operator in operators:
        if PH.pauli_sum_commutator(number, {w: (v, field.zero()) for w, v in operator.items()}, field):
            _reject("U(1)-graded stationarity requires number-neutral constraint operators")


def gram_quadratic_entry(left, right, field, *, hamiltonian_sum=None):
    """Q_left^dag Q_right, or the Hermitian-matrix local optimality entry.

    D_rc = (Q_r^dag[H,Q_c] + [Q_r^dag,H]Q_c)/2. In a ground state,
    <D_rc> = <Q_r^dag(H-E0)Q_c>. This matrix is PSD globally, or for
    sector-preserving probes in a sector ground state. D itself is NOT an
    operator-valued PSD matrix. The symmetric expression needs no unknown E0.
    """
    adjoint = _operator_adjoint(left)
    if hamiltonian_sum is None:
        return PH.pauli_sum_product(adjoint, right, field)
    return _ground_entry_from_commutators(adjoint,right,
        PH.pauli_sum_commutator(hamiltonian_sum,right,field),
        PH.pauli_sum_commutator(adjoint,hamiltonian_sum,field),field)


def _ground_entry_from_commutators(adjoint, right, right_commutator, adjoint_commutator, field):
    """Complete D entry with already computed exact one-probe commutators."""
    first = PH.pauli_sum_product(adjoint, right_commutator, field)
    second = PH.pauli_sum_product(adjoint_commutator, right, field)
    zero = field.zero()
    result = {}
    for word in set(first) | set(second):
        a, b = first.get(word, (zero, zero))
        c, d = second.get(word, (zero, zero))
        if a + c or b + d:
            result[word] = ((a + c) / 2, (b + d) / 2)
    return result


# ---------------------------------------------------------------------------
# Gram bases
# ---------------------------------------------------------------------------

def pauli_weight(word: str) -> int:
    if not isinstance(word, str) or not word or any(symbol not in PH._PAULIS for symbol in word):
        _reject("Pauli weight requires a nonempty Pauli word")
    return sum(symbol != "I" for symbol in word)


def weight_bounded_gram_basis(site_count: int, pauli_weight_max: int) -> list[str]:
    """All Pauli words of weight at most ``pauli_weight_max``: the SOHS level.

    The bound is part of the stated relaxation proposition, never an
    operational cap.  The basis is closed under the identity and sorted so the
    problem is canonical.
    """
    if type(site_count) is not int or site_count < 1:
        _reject("site_count must be a positive integer")
    if type(pauli_weight_max) is not int or not 1 <= pauli_weight_max <= site_count:
        _reject("pauli_weight_max must be an integer between 1 and the site count")
    words = {"I" * site_count}
    for weight in range(1, pauli_weight_max + 1):
        for sites in combinations(range(site_count), weight):
            for letters in product("XYZ", repeat=weight):
                words.add(PH.pauli_word(site_count, dict(zip(sites, letters))))
    return sorted(words)


def u1_charge(word: str) -> int:
    """Adjoint U(1) charge of one charge-eigenoperator word.

    ``X`` and ``Y`` occur only on sites outside the selected number operator in
    the canonical basis generator; they commute with that U(1) and carry zero
    charge.
    """
    if not isinstance(word, str) or not word or any(symbol not in "IXYZ+-" for symbol in word):
        _reject("U(1) charge requires a nonempty I/X/Y/Z/+/- operator word")
    return word.count("+") - word.count("-")


def basis_policy_is_u1_charge_graded(kind: object) -> bool:
    """Whether a declared basis policy uses the exact ``I/Z/+/-`` U(1) alphabet."""
    return kind in BASIS_POLICY_U1_CHARGE_KINDS


def u1_charge_graded_gram_bases(
    site_count: int,
    pauli_weight_max: int,
    selected_sites: Sequence[int],
) -> list[list[str]]:
    """The weight-bounded operator basis split into exact adjoint-U(1) charges.

    On a site counted by ``N_hat``, ``+ = (X-iY)/2`` creates an occupied state
    and has charge ``+1`` while ``- = (X+iY)/2`` has charge ``-1``.  ``I`` and
    ``Z`` have charge zero.  Sites outside a subset number operator retain the
    ordinary ``I/X/Y/Z`` alphabet and therefore charge zero.  This is an
    invertible rational-complex change of basis from all Pauli words of weight
    at most ``pauli_weight_max``; grouping equal charges loses no words.
    """
    if type(site_count) is not int or site_count < 1:
        _reject("site_count must be a positive integer")
    if type(pauli_weight_max) is not int or not 1 <= pauli_weight_max <= site_count:
        _reject("pauli_weight_max must be an integer between 1 and the site count")
    selected = set(selected_sites)
    if (
        any(type(site) is not int or isinstance(site, bool) or not 0 <= site < site_count for site in selected_sites)
        or len(selected) != len(selected_sites)
    ):
        _reject("U(1) charge sites must be distinct valid site indices")
    groups: dict[int, set[str]] = {0: {"I" * site_count}}
    for weight in range(1, pauli_weight_max + 1):
        for sites in combinations(range(site_count), weight):
            alphabets = [("Z", "+", "-") if site in selected else ("X", "Y", "Z") for site in sites]
            for letters in product(*alphabets):
                word = ["I"] * site_count
                for site, letter in zip(sites, letters, strict=True):
                    word[site] = letter
                label = "".join(word)
                charge = sum((letter == "+") - (letter == "-") for letter in letters)
                groups.setdefault(charge, set()).add(label)
    return [sorted(groups[charge]) for charge in sorted(groups)]


def gram_basis_operator(
    word: str,
    field: RF.RealQuadraticTower,
    *,
    charge_graded: bool,
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """Expand one declared Gram-basis operator exactly in the Pauli algebra."""
    zero, one = field.zero(), field.one()
    if not charge_graded:
        return {word: (one, zero)}
    half = field.embed(Fraction(1, 2))
    terms: dict[str, tuple[RF.Scalar, RF.Scalar]] = {"": (one, zero)}
    for symbol in word:
        if symbol in "IZXY":
            local = ((symbol, one, zero),)
        elif symbol == "+":
            local = (("X", half, zero), ("Y", zero, -half))
        elif symbol == "-":
            local = (("X", half, zero), ("Y", zero, half))
        else:
            _reject("charge-graded Gram word contains an invalid local operator")
        expanded = {}
        for prefix, (prefix_real, prefix_imaginary) in terms.items():
            for pauli, local_real, local_imaginary in local:
                expanded[prefix + pauli] = (
                    prefix_real * local_real - prefix_imaginary * local_imaginary,
                    prefix_real * local_imaginary + prefix_imaginary * local_real,
                )
        terms = expanded
    return terms


def _operator_adjoint(
    operator: Mapping[str, tuple[RF.Scalar, RF.Scalar]],
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    return {word: (real, -imaginary) for word, (real, imaginary) in operator.items()}


def pauli_word_in_u1_basis(
    word: str,
    selected_sites: Sequence[int],
    field: RF.RealQuadraticTower,
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """Inverse exact basis change from a Pauli word to ``I/Z/+/-`` operators."""
    if not isinstance(word, str) or not word or any(symbol not in PH._PAULIS for symbol in word):
        _reject("inverse U(1) basis change requires a Pauli word")
    selected = set(selected_sites)
    if (
        any(type(site) is not int or not 0 <= site < len(word) for site in selected_sites)
        or len(selected) != len(selected_sites)
    ):
        _reject("inverse U(1) basis change requires distinct valid selected sites")
    zero, one = field.zero(), field.one()
    terms: dict[str, tuple[RF.Scalar, RF.Scalar]] = {"": (one, zero)}
    for site, symbol in enumerate(word):
        if site not in selected or symbol in "IZ":
            local = ((symbol, one, zero),)
        elif symbol == "X":
            local = (("+", one, zero), ("-", one, zero))
        else:  # Y = i(+) - i(-)
            local = (("+", zero, one), ("-", zero, -one))
        expanded = {}
        for prefix, (prefix_real, prefix_imaginary) in terms.items():
            for local_word, local_real, local_imaginary in local:
                expanded[prefix + local_word] = (
                    prefix_real * local_real - prefix_imaginary * local_imaginary,
                    prefix_real * local_imaginary + prefix_imaginary * local_real,
                )
        terms = expanded
    return terms


def _validate_block_words(
    blocks: Sequence[Sequence[str]],
    site_count: int,
    *,
    charge_graded: bool = False,
) -> None:
    if not blocks:
        _reject("SDP problem requires at least one Gram block")
    for block in blocks:
        if not block:
            _reject("Gram block must contain at least one Pauli word")
        if len(set(block)) != len(block):
            _reject("Gram block words must be distinct")
        block_charge = None
        for word in block:
            if (
                not isinstance(word, str)
                or len(word) != site_count
                or any(symbol not in ("IXYZ+-" if charge_graded else PH._PAULIS) for symbol in word)
            ):
                _reject("Gram block contains an invalid operator word")
            if charge_graded:
                charge = u1_charge(word)
                if block_charge is None:
                    block_charge = charge
                elif charge != block_charge:
                    _reject("a U(1)-graded Gram block must have one adjoint charge")


def _basis_blocks(
    hamiltonian: dict[str, object],
    constraint_operators: Sequence[Mapping[str, RF.Scalar]],
    *,
    energy_scope: Mapping[str, object],
    gram_bases: object = None,
    pauli_weight_max: object = None,
    u1_charge_graded: bool = False,
) -> tuple[list[list[str]], dict[str, object]]:
    if type(u1_charge_graded) is not bool:
        _reject("u1_charge_graded must be Boolean")
    if gram_bases is not None and pauli_weight_max is not None:
        _reject("choose either explicit Gram bases or a Pauli weight bound, not both")
    if u1_charge_graded and gram_bases is None and pauli_weight_max is None:
        _reject("U(1)-charge grading requires a Pauli weight bound or explicit Gram bases")
    if (u1_charge_graded and energy_scope["kind"] == SCOPE_GLOBAL
            and not scope_invariance_replayed(u1_sector_scope(hamiltonian, 0), hamiltonian)):
        _reject("global U(1)-charge grading requires exact full-site number conservation")
    identity = _identity(hamiltonian)
    site_count = len(identity)
    if gram_bases is not None:
        if type(gram_bases) not in (list, tuple):
            _reject("explicit Gram bases must be a list of word lists")
        blocks = []
        for block in gram_bases:
            if type(block) not in (list, tuple):
                _reject("each explicit Gram basis must be a list of Pauli words")
            blocks.append(list(block))
        kind = BASIS_POLICY_U1_CHARGE_EXPLICIT if u1_charge_graded else BASIS_POLICY_EXPLICIT
        weight = None
    elif pauli_weight_max is not None:
        if u1_charge_graded:
            labels = hamiltonian["body"]["subject"]["site_labels"]
            selected_labels = (energy_scope["number_operator"]["site_labels"]
                               if energy_scope["kind"] == SCOPE_U1_SECTOR else labels)
            selected_sites = [labels.index(label) for label in selected_labels]
            blocks = u1_charge_graded_gram_bases(site_count, pauli_weight_max, selected_sites)
            kind = BASIS_POLICY_U1_CHARGE_WEIGHT
        else:
            blocks = [weight_bounded_gram_basis(site_count, pauli_weight_max)]
            kind = BASIS_POLICY_WEIGHT
        weight = pauli_weight_max
    else:
        support = set(_hamiltonian_coefficients(hamiltonian))
        for operator in constraint_operators:
            support |= set(operator)
        support.discard(identity)
        blocks = [[identity] + sorted(support)]
        kind = BASIS_POLICY_SUPPORT
        weight = None
    _validate_block_words(blocks, site_count, charge_graded=u1_charge_graded)
    if (u1_charge_graded and energy_scope["kind"] == SCOPE_GLOBAL
            and any(set(word) & set("XY") for block in blocks for word in block)):
        _reject("global charge blocks use I/Z/+/- on every counted site")
    policy = {
        "kind": kind,
        "explicit_finite_proposition": True,
        "hidden_truncation_applied": False,
        "pauli_weight_max": weight,
        "basis_word_count": sum(len(block) for block in blocks),
    }
    return blocks, policy


# ---------------------------------------------------------------------------
# Problem compilation
# ---------------------------------------------------------------------------

@lru_cache(maxsize=36)
def _local_gram_product(left, right):
    """Exact one-site Q_left^dag Q_right table, including X/Y on uncounted sites."""
    field = PH.RATIONAL_FIELD
    result = gram_quadratic_entry(
        gram_basis_operator(left, field, charge_graded=True),
        gram_basis_operator(right, field, charge_graded=True), field)
    table = []
    for word, (real, imaginary) in sorted(result.items()):
        if real and imaginary:
            raise SDPGroundEnergyContradiction("local Gram coefficient is not a pure dyadic phase")
        value = (real or imaginary).as_rational()
        denominator = value.denominator
        if abs(value.numerator) != 1 or denominator & (denominator - 1):
            raise SDPGroundEnergyContradiction("local Gram coefficient is not a unit dyadic phase")
        phase = (0 if real else 1) + (2 if value < 0 else 0)
        table.append((word, phase, denominator.bit_length() - 1))
    return tuple(table)


@lru_cache(maxsize=128)
def _gram_dyadic(sign, bits):
    return PH.RATIONAL_FIELD.embed(
        Fraction(sign, 1 << bits) if bits >= 0 else Fraction(sign * (1 << -bits)))


def _charge_word_gram_terms(left, right, *, diagonal):
    """Tensor the local products before expansion; yield all original Pauli terms.

    Distinct local Pauli choices yield distinct tensor words. Coefficients
    are exact powers of two with phases in {1,i,-1,-i}. Off-diagonal Gram
    coordinates contribute 2 Re(Q_left^dag Q_right) and -2 Im(...).
    """
    terms = [("", 0, 0)]
    for a, b in zip(left, right, strict=True):
        local = _local_gram_product(a, b)
        if not local:
            return
        terms = [(prefix + word, (phase + local_phase) % 4, bits + local_bits)
                 for prefix, phase, bits in terms
                 for word, local_phase, local_bits in local]
    for word, phase, bits in terms:
        if diagonal and phase % 2:
            raise SDPGroundEnergyContradiction("diagonal Gram product has an imaginary coefficient")
        part = GRAM_PART_REAL if phase % 2 == 0 else GRAM_PART_IMAGINARY
        sign = 1 if phase in (0, 3) else -1
        yield word, part, _gram_dyadic(sign, bits - (0 if diagonal else 1))


def _coefficient_constraints(
    hamiltonian: dict[str, object],
    blocks: Sequence[Sequence[str]],
    constraint_operators: Sequence[Mapping[str, RF.Scalar]],
    *,
    charge_graded: bool = False,
    psd_block_start: int | None = None,
    sparse_multipliers: bool = False,
    progress=None,
) -> list[dict[str, object]]:
    """Compile ``sum_b v_b^dagger G_b v_b + L I + sum_k mu_k C_k = H`` exactly.

    Each Hermitian Gram matrix is ``G = A + iB`` with ``A`` real symmetric and
    ``B`` real antisymmetric.  The solver variables are ``A[r][c]`` for
    ``r <= c`` (part ``real``) and ``B[r][c]`` for ``r < c`` (part
    ``imaginary``).  An ordinary entry is one Hermitian Pauli word.  A
    charge-graded entry is a fixed exact Pauli sum such as
    ``+ = (X-iY)/2``.  Writing either kind as ``Q_r``, ``A[r,c]`` contributes
    ``Q_r^dag Q_c + Q_c^dag Q_r`` and ``B[r,c]`` contributes
    ``i(Q_r^dag Q_c - Q_c^dag Q_r)``.  The multipliers are free real variables.
    """
    field = _field(hamiltonian)
    expressions = {}
    # Ordinary Gram-basis products have rational coefficients independently of H's
    # coefficient field. Keep this kernel in QQ, including for algebraic
    # hopping phases. Optimality forms additionally contain H's coefficients.
    gram_field = PH.RATIONAL_FIELD

    def add(word: str, key: tuple[int, int, int, str], real: RF.Scalar, imaginary: RF.Scalar) -> None:
        if imaginary:
            raise SDPGroundEnergyContradiction(
                "Hermitian Pauli Gram compilation produced an imaginary coefficient")
        if real:
            entries = expressions.setdefault(word, {})
            entries[key] = entries.get(key, real.field.zero()) + real

    ground_operators,ground_adjoints,ground_commutators,ground_adjoint_commutators={},{},{},{}
    for block_ordinal, basis in enumerate(blocks):
        optimality = psd_block_start is not None and block_ordinal >= psd_block_start
        gram_field = field if optimality else PH.RATIONAL_FIELD
        h_sum = PH.hamiltonian_pauli_sum(hamiltonian) if optimality else None
        direct_charge = charge_graded and not optimality
        basis_operators = (None if direct_charge else
                           [gram_basis_operator(word, gram_field, charge_graded=charge_graded) for word in basis])
        if optimality:
            for word,operator in zip(basis,basis_operators):
                if word not in ground_operators:
                    ground_operators[word]=operator
                    ground_adjoints[word]=_operator_adjoint(operator)
                    ground_commutators[word]=PH.pauli_sum_commutator(h_sum,operator,field)
                    ground_adjoint_commutators[word]=_operator_adjoint(ground_commutators[word])
        for row in range(len(basis)):
            if row % 32 == 0:
                _observe(progress, "Gram coefficient block=%d/%d completed_pairs=%d/%d" % (
                    block_ordinal+1, len(blocks), row*len(basis)-row*(row-1)//2,
                    len(basis)*(len(basis)+1)//2))
            for column in range(row, len(basis)):
                if direct_charge:
                    for word, part, coefficient in _charge_word_gram_terms(
                            basis[row], basis[column], diagonal=row == column):
                        # A tensor word occurs once for this pair/coordinate;
                        # no field arithmetic or cancellation is being skipped.
                        expressions.setdefault(word, {})[
                            (block_ordinal, row, column, part)] = coefficient
                    continue
                forward = (_ground_entry_from_commutators(ground_adjoints[basis[row]],
                           ground_operators[basis[column]],ground_commutators[basis[column]],
                           ground_adjoint_commutators[basis[row]],field) if optimality else
                           gram_quadratic_entry(basis_operators[row],basis_operators[column],gram_field))
                if row == column:
                    for word, (forward_real, forward_imaginary) in forward.items():
                        add(word, (block_ordinal, row, column, GRAM_PART_REAL),
                            forward_real, forward_imaginary)
                    continue
                reverse = _operator_adjoint(forward)
                zero = gram_field.zero()
                for word in set(forward) | set(reverse):
                    forward_real, forward_imaginary = forward.get(word, (zero, zero))
                    reverse_real, reverse_imaginary = reverse.get(word, (zero, zero))
                    add(word, (block_ordinal, row, column, GRAM_PART_REAL),
                        forward_real + reverse_real, forward_imaginary + reverse_imaginary)
                    add(word, (block_ordinal, row, column, GRAM_PART_IMAGINARY),
                        reverse_imaginary - forward_imaginary, forward_real - reverse_real)
        pairs = len(basis)*(len(basis)+1)//2
        _observe(progress, "Gram coefficient block=%d/%d completed_pairs=%d/%d done" % (
            block_ordinal+1, len(blocks), pairs, pairs))
    coefficients = _hamiltonian_coefficients(hamiltonian)
    identity = _identity(hamiltonian)
    words = set(expressions) | set(coefficients)
    for operator in constraint_operators:
        words |= set(operator)
    multiplier_rows = {}
    for k, operator in enumerate(constraint_operators):
        for word, value in operator.items():
            if value:
                multiplier_rows.setdefault(word, []).append((k, value))
    constraints = []
    for word in sorted(words):
        entries = [
            {
                "block": block,
                "row": row,
                "column": column,
                "part": part,
                "coefficient": _json(coefficient),
            }
            for (block, row, column, part), coefficient in sorted(
                expressions.get(word, {}).items())
            if coefficient
        ]
        multiplier_terms = multiplier_rows.get(word, [])
        if (
            not entries and word != identity
            and not multiplier_terms
        ):
            _reject(
                "Gram bases cannot represent Hamiltonian term %s; the SDP is "
                "infeasible and no certificate can exist for this problem" % word)
        constraints.append({
            "pauli_word": word,
            "gram_terms": entries,
            "lower_bound_coefficient": 1 if word == identity else 0,
            **({"multiplier_terms": [{"operator": k, "coefficient": _json(value)} for k,value in multiplier_terms]}
               if sparse_multipliers else
               {"multiplier_coefficients": [_json(operator.get(word, field.zero())) for operator in constraint_operators]}),
            "right_hand_side": _json(coefficients.get(word, field.zero())),
        })
    return constraints


def coefficient_multiplier_items(row):
    """Iterate exact (operator index, coefficient JSON) pairs of a validated row.

    Sparse encoding omits exactly zero coefficients, never an equation or a
    multiplier variable. Full regeneration in validate_sdp_problem determines
    the canonical index order and every nonzero value.
    """
    if "multiplier_terms" in row:
        return ((term["operator"],term["coefficient"]) for term in row["multiplier_terms"])
    return enumerate(row["multiplier_coefficients"])


def compile_sdp_problem(
    hamiltonian: dict[str, object],
    *,
    energy_scope: dict[str, object] | None = None,
    gram_bases: Sequence[Sequence[str]] | None = None,
    pauli_weight_max: int | None = None,
    u1_charge_graded: bool = False,
    number_localizing: bool = False,
    number_hopping_localizing: str | None = None,
    number_neutral_degree: int | None = None,
    stationarity_probes: Sequence[Mapping] = (),
    ground_state_psd_bases: Sequence[Sequence[str]] = (),
    sparse_multipliers: bool = False,
    progress=None,
) -> dict[str, object]:
    """Compile one explicit finite SOHS relaxation for ``hamiltonian`` in a scope.

    The default basis is the identity plus the Hamiltonian and constraint
    supports.  A ``pauli_weight_max`` selects the single block of all Pauli
    words of that weight or less; ``gram_bases`` supplies explicit blocks.  With
    a U(1) sector and ``u1_charge_graded=True``, a weight-bounded or explicit
    vector space is expressed in creation/annihilation eigenoperators and split
    into fixed-charge Gram blocks.  The problem document carries the complete
    coefficient-matching equations and is solver-neutral.  A sector scope
    requires exact invariance ``[H, C] = 0``.
    """
    PH.validate_hamiltonian(hamiltonian)
    if type(sparse_multipliers) is not bool:
        _reject("sparse_multipliers must be Boolean")
    scope = global_scope() if energy_scope is None else _copy(energy_scope)
    validate_energy_scope(scope, hamiltonian)
    if not scope_invariance_replayed(scope, hamiltonian):
        _reject("Hamiltonian does not commute with the scope number operator; the "
                "declared sector is not an invariant subspace")
    operators = scope_constraint_operators(scope, hamiltonian, number_localizing=number_localizing,
                                          number_hopping_localizing=number_hopping_localizing,number_neutral_degree=number_neutral_degree)
    constraint_rows = _constraint_operator_rows(operators)
    canonical_probes, stationary = stationarity_constraints(hamiltonian, stationarity_probes)
    operators += stationary
    constraint_rows += _constraint_operator_rows(stationary, role=STATIONARITY_ROLE)
    blocks, policy = _basis_blocks(
        hamiltonian, operators, energy_scope=scope, gram_bases=gram_bases,
        pauli_weight_max=pauli_weight_max, u1_charge_graded=u1_charge_graded)
    charge_graded = basis_policy_is_u1_charge_graded(policy["kind"])
    _validate_stationarity_grading(hamiltonian, scope, stationary, charge_graded=charge_graded)
    _validate_ground_state_bases(hamiltonian, scope, ground_state_psd_bases, charge_graded=charge_graded)
    psd_block_start = len(blocks)
    blocks += [list(basis) for basis in ground_state_psd_bases]
    policy["basis_word_count"] = sum(map(len, blocks))
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "coefficient_field": _copy(hamiltonian["body"]["subject"]["coefficient_field"]),
        "energy_scope": scope,
        "scope_invariance_replayed": True,
        "constraint_operators": constraint_rows,
        "algebra_profile": PH.ALGEBRA_PROFILE,
        "formulation": FORMULATION,
        "objective": OBJECTIVE,
        "basis_policy": policy,
        "gram_blocks": [
            {"block": ordinal, "basis_words": list(basis), "constraint": "positive-semidefinite",
             **({"quadratic_form": GROUND_STATE_FORM} if ordinal >= psd_block_start else {})}
            for ordinal, basis in enumerate(blocks)
        ],
        "coefficient_constraints": _coefficient_constraints(
            hamiltonian, blocks, operators, charge_graded=charge_graded,
            psd_block_start=psd_block_start, sparse_multipliers=sparse_multipliers, progress=progress),
        "solver_boundary": dict(SOLVER_BOUNDARY),
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    if number_localizing:
        body["number_localizing"] = True
    if sparse_multipliers:
        body["sparse_multipliers"] = True
    if number_hopping_localizing is not None:
        body["number_hopping_localizing"] = number_hopping_localizing
    if number_neutral_degree is not None:
        body["number_neutral_degree"] = number_neutral_degree
    if canonical_probes or ground_state_psd_bases:
        body["formulation"] = OPTIMALITY_FORMULATION
        body["ground_state_optimality"] = {"stationarity_probes": canonical_probes,
                                            "psd_block_start": psd_block_start}
    document = {
        "schema": PROBLEM_SCHEMA,
        "problem_id": PROBLEM_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }
    # Inputs and basis domains were checked above. This factory has just
    # constructed the complete coefficient table; rebuilding it immediately
    # with the same implementation adds no independent verification. Public
    # validation and every ordinary certificate replay still rebuild it fully.
    return document


def problem_constraint_operators(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
) -> list[dict[str, RF.Scalar]]:
    field = _field(hamiltonian)
    operators = []
    for row in problem["body"]["constraint_operators"]:
        operators.append({
            term["pauli_word"]: _parse(term["coefficient"], field, "constraint operator coefficient")
            for term in row["terms"]
        })
    return operators


def validate_sdp_problem(
    problem: object,
    hamiltonian: dict[str, object],
    *, progress=None,
) -> None:
    PH.validate_hamiltonian(hamiltonian)
    if type(problem) is not dict or set(problem) != {"schema", "problem_id", "body"}:
        _reject("SDP problem has an invalid top-level field set")
    if problem["schema"] != PROBLEM_SCHEMA:
        _reject("SDP problem has the wrong schema")
    body = problem["body"]
    expected_fields = {
        "hamiltonian_id", "coefficient_field", "energy_scope", "scope_invariance_replayed",
        "constraint_operators", "algebra_profile", "formulation", "objective",
        "basis_policy", "gram_blocks", "coefficient_constraints", "solver_boundary",
        "authorities",
    }
    if type(body) is dict and "number_localizing" in body:
        if body["number_localizing"] is not True:
            _reject("number_localizing is absent or exactly true")
        expected_fields.add("number_localizing")
    if type(body) is dict and "sparse_multipliers" in body:
        if body["sparse_multipliers"] is not True:
            _reject("sparse_multipliers is absent or exactly true")
        expected_fields.add("sparse_multipliers")
    if type(body) is dict and "number_hopping_localizing" in body:
        if body["number_hopping_localizing"] not in ("hard-core-boson", "jordan-wigner-fermion"):
            _reject("number_hopping_localizing must declare its supported algebra")
        expected_fields.add("number_hopping_localizing")
    if type(body) is dict and "number_neutral_degree" in body:
        if type(body["number_neutral_degree"]) is not int or not 1<=body["number_neutral_degree"]<=3:
            _reject("unsupported complete neutral number-localizer degree")
        expected_fields.add("number_neutral_degree")
    if type(body) is dict and "ground_state_optimality" in body:
        optimality = body["ground_state_optimality"]
        if (type(optimality) is not dict or set(optimality) != {"stationarity_probes", "psd_block_start"}
                or type(optimality["stationarity_probes"]) is not list
                or type(optimality["psd_block_start"]) is not int
                or optimality["psd_block_start"] < 1):
            _reject("ground-state optimality metadata is not canonical")
        for probe in optimality["stationarity_probes"]:
            if (type(probe) is not list or not probe or any(type(t) is not dict or
                    set(t) != {"pauli_word", "coefficient"} for t in probe)):
                _reject("stationarity probe metadata is not canonical")
        expected_fields.add("ground_state_optimality")
    if type(body) is not dict or set(body) != expected_fields:
        _reject("SDP problem body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("SDP problem is bound to a different Hamiltonian")
    if body["coefficient_field"] != hamiltonian["body"]["subject"]["coefficient_field"]:
        _reject("SDP problem coefficient field does not match the Hamiltonian")
    scope = body["energy_scope"]
    validate_energy_scope(scope, hamiltonian)
    if body["scope_invariance_replayed"] is not True or not scope_invariance_replayed(scope, hamiltonian):
        _reject("SDP problem scope invariance does not replay")
    operators = scope_constraint_operators(scope, hamiltonian,
                                          number_localizing=body.get("number_localizing", False),
                                          number_hopping_localizing=body.get("number_hopping_localizing"),
                                          number_neutral_degree=body.get("number_neutral_degree"))
    constraint_rows = _constraint_operator_rows(operators)
    canonical_probes, stationary = stationarity_constraints(hamiltonian, problem_stationarity_probes(problem))
    if "ground_state_optimality" in body and canonical_probes != body["ground_state_optimality"]["stationarity_probes"]:
        _reject("stationarity probes are not canonical")
    operators += stationary
    constraint_rows += _constraint_operator_rows(stationary, role=STATIONARITY_ROLE)
    if body["constraint_operators"] != constraint_rows:
        _reject("SDP problem constraint operators do not replay from the scope and exact commutators")
    if (
        body["algebra_profile"] != PH.ALGEBRA_PROFILE
        or body["formulation"] != (OPTIMALITY_FORMULATION if "ground_state_optimality" in body else FORMULATION)
        or body["objective"] != OBJECTIVE
    ):
        _reject("SDP problem formulation is unsupported")
    policy = body["basis_policy"]
    if type(policy) is not dict or set(policy) != {
        "kind", "explicit_finite_proposition", "hidden_truncation_applied",
        "pauli_weight_max", "basis_word_count",
    }:
        _reject("SDP basis policy has an invalid field set")
    kind = policy["kind"]
    charge_graded = basis_policy_is_u1_charge_graded(kind)
    _validate_stationarity_grading(hamiltonian, scope, stationary, charge_graded=charge_graded)
    gram_blocks = body["gram_blocks"]
    if type(gram_blocks) is not list or not gram_blocks:
        _reject("SDP problem has no Gram blocks")
    psd_block_start = ordinary_gram_block_count(problem)
    if psd_block_start > len(gram_blocks):
        _reject("ground-state PSD block boundary exceeds the block count")
    if "ground_state_optimality" in body and not canonical_probes and psd_block_start == len(gram_blocks):
        _reject("empty ground-state optimality metadata must be omitted")
    bases = []
    for ordinal, block in enumerate(gram_blocks):
        if (
            type(block) is not dict
            or set(block) != ({"block", "basis_words", "constraint"} |
                             ({"quadratic_form"} if ordinal >= psd_block_start else set()))
            or block["block"] != ordinal
            or block["constraint"] != "positive-semidefinite"
        ):
            _reject("SDP Gram block metadata is not canonical")
        if ordinal >= psd_block_start and block["quadratic_form"] != GROUND_STATE_FORM:
            _reject("unsupported ground-state quadratic form")
        bases.append(block["basis_words"])
    optimality_bases = bases[psd_block_start:]
    _validate_ground_state_bases(hamiltonian, scope, optimality_bases, charge_graded=charge_graded)
    bases = bases[:psd_block_start]
    if kind == BASIS_POLICY_EXPLICIT:
        checked_bases, expected_policy = _basis_blocks(
            hamiltonian, operators, energy_scope=scope, gram_bases=bases)
    elif kind == BASIS_POLICY_U1_CHARGE_EXPLICIT:
        checked_bases, expected_policy = _basis_blocks(
            hamiltonian, operators, energy_scope=scope, gram_bases=bases,
            u1_charge_graded=True)
    elif kind == BASIS_POLICY_WEIGHT:
        checked_bases, expected_policy = _basis_blocks(
            hamiltonian, operators, energy_scope=scope,
            pauli_weight_max=policy["pauli_weight_max"])
    elif kind == BASIS_POLICY_U1_CHARGE_WEIGHT:
        checked_bases, expected_policy = _basis_blocks(
            hamiltonian, operators, energy_scope=scope,
            pauli_weight_max=policy["pauli_weight_max"], u1_charge_graded=True)
    elif kind == BASIS_POLICY_SUPPORT:
        checked_bases, expected_policy = _basis_blocks(
            hamiltonian, operators, energy_scope=scope)
    else:
        _reject("SDP basis policy kind is unknown")
    if checked_bases != bases:
        _reject("SDP Gram bases are not canonical for their declared policy")
    expected_policy["basis_word_count"] += sum(map(len, optimality_bases))
    if policy != expected_policy:
        _reject("SDP basis policy does not match the explicit bases")
    if body.get("sparse_multipliers",False):
        for row in body["coefficient_constraints"]:
            if type(row) is not dict or type(row.get("multiplier_terms")) is not list:
                _reject("sparse coefficient rows require explicit multiplier_terms")
            indices = []
            for term in row["multiplier_terms"]:
                if (type(term) is not dict or set(term) != {"operator","coefficient"}
                        or type(term["operator"]) is not int or not 0 <= term["operator"] < len(operators)):
                    _reject("sparse multiplier index is invalid")
                if not _parse(term["coefficient"],_field(hamiltonian),"sparse multiplier"):
                    _reject("sparse multiplier rows omit exactly zero entries")
                indices.append(term["operator"])
            if indices != sorted(set(indices)):
                _reject("sparse multiplier indices must be sorted and unique")
    if body["coefficient_constraints"] != _coefficient_constraints(
            hamiltonian, bases + optimality_bases, operators, charge_graded=charge_graded,
            psd_block_start=psd_block_start, sparse_multipliers=body.get("sparse_multipliers",False), progress=progress):
        _reject("SDP coefficient constraints do not replay from the Pauli algebra")
    if body["solver_boundary"] != SOLVER_BOUNDARY:
        _reject("SDP solver boundary is not fail-closed")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("SDP problem candidate cannot carry authority")
    if problem["problem_id"] != PROBLEM_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("SDP problem identity does not match its body")
    PH.exact_canonical_bytes(problem, "SDP problem document")


# ---------------------------------------------------------------------------
# Exact positive semidefiniteness over the declared ordered field
# ---------------------------------------------------------------------------

def _zero_matrix(size: int, field: RF.RealQuadraticTower) -> list[list[RF.Scalar]]:
    return [[field.zero() for _ in range(size)] for _ in range(size)]


def _matrix_json(matrix: object, field: RF.RealQuadraticTower, label: str) -> list[list[object]]:
    if type(matrix) not in (list, tuple) or any(
            type(row) not in (list, tuple) for row in matrix):
        _reject(label + " must be a sequence of rows of exact field elements")
    return [[_json(_scalar(value, field, label + " entry")) for value in row] for row in matrix]


def _parse_square(value: object, size: int, field: RF.RealQuadraticTower, label: str) -> list[list[RF.Scalar]]:
    if type(value) is not list or len(value) != size:
        _reject(label + " has the wrong row count")
    matrix = []
    for row in value:
        if type(row) is not list or len(row) != size:
            _reject(label + " has the wrong column count")
        matrix.append([_parse(entry, field, label + " entry") for entry in row])
    return matrix


def _parse_hermitian_block(
    value: object,
    size: int,
    field: RF.RealQuadraticTower,
    label: str,
) -> tuple[list[list[RF.Scalar]], list[list[RF.Scalar]]]:
    """Parse ``G = A + iB`` with ``A`` symmetric and ``B`` antisymmetric."""
    if type(value) is not dict or set(value) != {"block", "real_part", "imaginary_part"}:
        _reject(label + " must contain exactly block, real_part, and imaginary_part")
    real = _parse_square(value["real_part"], size, field, label + " real part")
    imaginary = _parse_square(value["imaginary_part"], size, field, label + " imaginary part")
    for row in range(size):
        for column in range(size):
            if real[row][column] != real[column][row]:
                _reject(label + " real part must be exactly symmetric")
            if imaginary[row][column] != -imaginary[column][row]:
                _reject(label + " imaginary part must be exactly antisymmetric")
    return real, imaginary


def _denominator_lcm(value: object) -> int:
    if isinstance(value, RF.Scalar):
        return value.denominator_lcm()
    if isinstance(value, Fraction):
        return value.denominator
    if isinstance(value, int) and not isinstance(value, bool):
        return 1
    raise TypeError("exact PSD test needs Fraction, int, or field Scalar entries")


def _observe(progress, message):
    if progress is not None:
        try:
            progress(message)
        except Exception:
            pass        # observation has no authority over mathematical bytes


def _interval_psd(matrix: Sequence[Sequence[object]], bits: int = 128, *, progress=None) -> bool | None:
    """Rigorous integer-interval Schur elimination, or None when inconclusive.

    All endpoints enclose the EXACT matrix/Schur complement in units 2^-bits.
    A pivot with positive lower endpoint justifies the next Schur complement.
    All positive pivots prove PD; a negative upper diagonal after positive
    pivots refutes PSD. A zero-containing pivot is UNKNOWN, never rejection.
    This is an acceleration only: the caller retains complete exact elimination
    for singular or insufficiently resolved cases. No floating-point eigenvalue
    enters either outcome.
    """
    n = len(matrix)
    scale = 1 << bits
    lower, upper = [], []
    for row in matrix:
        intervals = []
        for value in row:
            if isinstance(value, RF.Scalar):
                intervals.append(value.dyadic_enclosure(bits))
            elif isinstance(value, (int, Fraction)) and not isinstance(value, bool):
                rational = Fraction(value)
                numerator = rational.numerator * scale
                intervals.append((numerator // rational.denominator, -((-numerator) // rational.denominator)))
            else:
                raise TypeError("interval PSD needs exact field or rational entries")
        lower.append([v[0] for v in intervals])
        upper.append([v[1] for v in intervals])
    for step in range(n):
        if step % 32 == 0:
            _observe(progress, "interval PSD bits=%d completed_pivots=%d/%d" % (bits, step, n))
        if any(upper[i][i] < 0 for i in range(step, n)):
            return False
        pivot = max(range(step, n), key=lambda i: lower[i][i])
        if lower[pivot][pivot] <= 0:
            return None
        if pivot != step:
            for matrix_part in (lower, upper):
                matrix_part[step], matrix_part[pivot] = matrix_part[pivot], matrix_part[step]
                for row in matrix_part:
                    row[step], row[pivot] = row[pivot], row[step]
        plo, phi = lower[step][step], upper[step][step]
        for r in range(step + 1, n):
            alo, ahi = lower[r][step], upper[r][step]
            for c in range(r, n):
                blo, bhi = lower[c][step], upper[c][step]
                products = (alo * blo, alo * bhi, ahi * blo, ahi * bhi)
                lo, hi = min(products), max(products)
                if r == c and alo <= 0 <= ahi:
                    lo = 0       # tighter interval for the square of one entry
                qlo = lo // (phi if lo >= 0 else plo)
                qhi = -((-hi) // (plo if hi >= 0 else phi))
                lower[r][c] -= qhi
                upper[r][c] -= qlo
                lower[c][r], upper[c][r] = lower[r][c], upper[r][c]
    return True


def exact_rational_psd(matrix: Sequence[Sequence[object]], *, progress=None) -> bool:
    """Decide PSD over an exact ordered field, with rigorous interval acceleration.

    Dense matrices first try bounded-precision integer-interval elimination.
    An inconclusive result always falls through to the complete algorithm below.

    The matrix is first multiplied by the least common multiple of all rational
    component denominators, which does not change positive semidefiniteness and
    keeps every later entry an exact integer (or integral field element).  Each
    elimination step uses a positive diagonal pivot ``p`` and the update
    ``M_ij <- (p M_ij - M_ik M_kj) / q`` with ``q`` the previous pivot; the
    quotient is exact and the trailing block equals a positive multiple of the
    Schur complement, so its signs decide PSD.  A PSD matrix with a zero
    diagonal entry has a zero row and column there, so when no positive pivot
    remains the remainder must be exactly zero.  A negative diagonal entry, or a
    nonzero remainder with an all-zero diagonal, refutes PSD.  Non-square or
    non-symmetric input is not PSD.
    """
    current = [list(row) for row in matrix]
    size = len(current)
    if any(len(row) != size for row in current):
        return False
    if any(current[row][column] != current[column][row]
           for row in range(size) for column in range(size)):
        return False
    if size == 0:
        return True
    nonzero_total = sum(1 for row in current for value in row if value)
    if nonzero_total <= 4 * size:
        return _sparse_exact_psd(current, size)
    if size >= 24:
        for bits in (128, 256):
            decision = (_interval_psd(current, bits) if progress is None else
                        _interval_psd(current, bits, progress=progress))
            if decision is not None:
                return decision
        _observe(progress, "interval PSD inconclusive; complete fraction-free elimination start")
    scale = 1
    for row in current:
        for value in row:
            scale = math.lcm(scale, _denominator_lcm(value))
    if scale != 1:
        current = [[value * scale for value in row] for row in current]
    previous = 1
    for step in range(size):
        if step % 16 == 0:
            _observe(progress, "fraction-free PSD completed_pivots=%d/%d" % (step, size))
        if any(current[index][index] < 0 for index in range(step, size)):
            return False
        pivot_index = next(
            (index for index in range(step, size) if current[index][index] > 0), None)
        if pivot_index is None:
            return all(current[row][column] == 0
                       for row in range(step, size) for column in range(step, size))
        if pivot_index != step:
            current[step], current[pivot_index] = current[pivot_index], current[step]
            for row in current:
                row[step], row[pivot_index] = row[pivot_index], row[step]
        pivot = current[step][step]
        column_entries = [current[row][step] for row in range(size)]
        for row in range(step + 1, size):
            left = column_entries[row]
            current_row = current[row]
            pivot_row = current[step]
            for column in range(step + 1, size):
                current_row[column] = (pivot * current_row[column] - left * pivot_row[column]) / previous
        previous = pivot
    return True


def _sparse_exact_psd(current: list[list[object]], size: int) -> bool:
    """Exact symmetric elimination with minimum-degree pivoting for sparse Gram matrices.

    Chosen when the matrix has at most ``4 n`` nonzero entries (the termwise
    certificate is an arrow matrix with ``3 n - 2``).  Each step removes a
    positive diagonal pivot whose row has the fewest active nonzeros and updates
    only the rows coupled to it: ``M_ij <- M_ij - M_ik M_kj / M_kk``.  The same
    Schur-complement argument as the dense path decides PSD exactly; the pivot
    order only bounds fill-in and denominator growth.
    """
    active = set(range(size))
    nonzeros = [sum(1 for value in row if value) for row in current]
    while active:
        if any(current[index][index] < 0 for index in active):
            return False
        candidates = [index for index in active if current[index][index] > 0]
        if not candidates:
            return all(not current[row][column] for row in active for column in active)
        pivot_index = min(candidates, key=lambda index: (nonzeros[index], index))
        active.remove(pivot_index)
        pivot = current[pivot_index][pivot_index]
        coupled = [row for row in active if current[row][pivot_index]]
        factors = {row: current[row][pivot_index] / pivot for row in coupled}
        pivot_row = current[pivot_index]
        for row in coupled:
            current_row = current[row]
            factor = factors[row]
            for column in coupled:
                current_row[column] = current_row[column] - factor * pivot_row[column]
        for row in coupled:
            nonzeros[row] = sum(1 for column in active if current[row][column])
    return True


def _interval_hermitian_psd(real, imaginary, bits=128, *, progress=None):
    """Rigorous complex Schur complements without doubling the dimension.

    Input Hermiticity is checked by the caller. Real pivots and both parts of
    z_r conjugate(z_c)/p are enclosed with outward integer rounding. True
    proves PD, False refutes PSD, and None delegates to complete elimination.
    """
    n = len(real)
    started = time.monotonic()
    _observe(progress,"interval Hermitian PSD start bits=%d dimension=%d input_entries=%d" % (bits,n,2*n*n))
    def returned(value, completed):
        _observe(progress,"interval Hermitian PSD return bits=%d decision=%s completed_pivots=%d/%d elapsed=%.3fs" %
                 (bits,{True:"PD",False:"NOT_PSD",None:"INCONCLUSIVE"}[value],completed,n,time.monotonic()-started))
        return value
    scale = 1 << bits
    def enclosure(value):
        if isinstance(value, RF.Scalar):
            return value.dyadic_enclosure(bits)
        if not isinstance(value,(int,Fraction)) or isinstance(value,bool):
            raise TypeError("interval Hermitian PSD needs exact field or rational entries")
        value = Fraction(value)
        numerator = value.numerator*scale
        return numerator//value.denominator, -((-numerator)//value.denominator)
    bounds = []
    for part in (real,imaginary):
        intervals = [[enclosure(v) for v in row] for row in part]
        bounds.extend(([[v[0] for v in row] for row in intervals],
                       [[v[1] for v in row] for row in intervals]))
    real_lo, real_hi, imag_lo, imag_hi = bounds
    for step in range(n):
        if step % 32 == 0:
            _observe(progress,"interval Hermitian PSD bits=%d completed_pivots=%d/%d" % (bits,step,n))
        if any(real_hi[i][i] < 0 for i in range(step,n)):
            return returned(False,step)
        pivot = max(range(step,n),key=lambda i:real_lo[i][i])
        if real_lo[pivot][pivot] <= 0:
            return returned(None,step)
        if pivot != step:
            for part in bounds:
                part[step],part[pivot] = part[pivot],part[step]
                for row in part:
                    row[step],row[pivot] = row[pivot],row[step]
        plo,phi = real_lo[step][step],real_hi[step][step]
        for r in range(step+1,n):
            xlo,xhi,ylo,yhi = real_lo[r][step],real_hi[r][step],imag_lo[r][step],imag_hi[r][step]
            for c in range(r,n):
                ulo,uhi,vlo,vhi = real_lo[c][step],real_hi[c][step],imag_lo[c][step],imag_hi[c][step]
                xx = (xlo*ulo,xlo*uhi,xhi*ulo,xhi*uhi)
                yy = (ylo*vlo,ylo*vhi,yhi*vlo,yhi*vhi)
                lo = (0 if r==c and xlo<=0<=xhi else min(xx)) + (0 if r==c and ylo<=0<=yhi else min(yy))
                hi = max(xx)+max(yy)
                qlo = lo//(phi if lo>=0 else plo)
                qhi = -((-hi)//(plo if hi>=0 else phi))
                real_lo[r][c] -= qhi
                real_hi[r][c] -= qlo
                real_lo[c][r],real_hi[c][r] = real_lo[r][c],real_hi[r][c]
                if r==c:
                    continue             # Hermitian diagonal is exactly real
                yx = (ylo*ulo,ylo*uhi,yhi*ulo,yhi*uhi)
                xy = (xlo*vlo,xlo*vhi,xhi*vlo,xhi*vhi)
                lo,hi = min(yx)-max(xy),max(yx)-min(xy)
                qlo = lo//(phi if lo>=0 else plo)
                qhi = -((-hi)//(plo if hi>=0 else phi))
                imag_lo[r][c] -= qhi
                imag_hi[r][c] -= qlo
                imag_lo[c][r],imag_hi[c][r] = -imag_hi[r][c],-imag_lo[r][c]
    return returned(True,n)


def exact_hermitian_psd(
    real_part: Sequence[Sequence[object]],
    imaginary_part: Sequence[Sequence[object]],
    *, progress=None,
) -> bool:
    """Decide PSD of ``A + iB`` by complex intervals and exact real embedding.

    For ``z = x + iy``, ``z^dagger (A + iB) z = (x, y)^T [[A, -B], [B, A]]
    (x, y)`` whenever ``A`` is symmetric and ``B`` antisymmetric, so the
    Hermitian matrix is PSD exactly when the real embedding is.  A zero
    imaginary part reduces to the real test, which is the same proposition.
    """
    size = len(real_part)
    if (
        len(imaginary_part) != size
        or any(len(row) != size for row in real_part)
        or any(len(row) != size for row in imaginary_part)
    ):
        return False
    for row in range(size):
        for column in range(size):
            if real_part[row][column] != real_part[column][row]:
                return False
            if imaginary_part[row][column] != -imaginary_part[column][row]:
                return False
    # Reordered exact direct sums are PSD iff EVERY component is PSD. This
    # exploits, e.g., the discrete spin-rotation zeros of a reconstructed
    # SU(2) Gram without trusting a numerical symmetry label or threshold.
    unseen, components = set(range(size)), []
    while unseen:
        root = min(unseen)
        unseen.remove(root)
        component, pending = [root], [root]
        while pending:
            row = pending.pop()
            adjacent = [c for c in unseen if real_part[row][c] or imaginary_part[row][c]]
            unseen.difference_update(adjacent)
            component.extend(adjacent)
            pending.extend(adjacent)
        components.append(sorted(component))
    if len(components) > 1:
        _observe(progress, "exact Hermitian PSD direct-sum dimensions=" + str([len(c) for c in components]))
        return all(exact_hermitian_psd([[real_part[r][c] for c in component] for r in component],
                                      [[imaginary_part[r][c] for c in component] for r in component],
                                      progress=progress) for component in components)
    if all(value == 0 for row in imaginary_part for value in row):
        return exact_rational_psd(real_part, progress=progress)
    # Exact diagonal-unitary gauge: if every nonzero entry is purely real or
    # imaginary and its parity graph is consistent, i^p A (-i)^p is real.
    # This avoids doubling e.g. a rephased Pauli Gram matrix. A mixed entry or
    # inconsistent cycle merely selects the complete real-embedding path.
    parity = [None] * size
    gaugeable = True
    for root in range(size):
        if parity[root] is not None:
            continue
        parity[root] = 0
        queue = [root]
        while queue and gaugeable:
            row = queue.pop()
            for column in range(size):
                real, imaginary = real_part[row][column], imaginary_part[row][column]
                if real and imaginary:
                    gaugeable = False
                    break
                if not real and not imaginary:
                    continue
                wanted = parity[row] ^ bool(imaginary)
                if parity[column] is None:
                    parity[column] = wanted
                    queue.append(column)
                elif parity[column] != wanted:
                    gaugeable = False
                    break
    if gaugeable:
        real_matrix = [[real_part[r][c] if parity[r] == parity[c] else
                        imaginary_part[r][c] * (-1 if parity[r] else 1)
                        for c in range(size)] for r in range(size)]
        return exact_rational_psd(real_matrix, progress=progress)
    if size >= 12:
        for bits in (128,256):
            decision = _interval_hermitian_psd(real_part,imaginary_part,bits,progress=progress)
            if decision is not None:
                return decision
        _observe(progress,"interval Hermitian PSD inconclusive; complete real embedding start")
    embedded = []
    for row in range(size):
        embedded.append(list(real_part[row]) + [-value for value in imaginary_part[row]])
    for row in range(size):
        embedded.append(list(imaginary_part[row]) + list(real_part[row]))
    return exact_rational_psd(embedded, progress=progress)


# ---------------------------------------------------------------------------
# Exact spectral-algebra SOS multipliers (separate from finite Gram levels)
# ---------------------------------------------------------------------------

def krylov_pauli_jordan_system(hamiltonian, translation_shape, *, progress=None):
    """Integer multiplication by H on a complete invariant Pauli operator span.

    Signed axis permutations are unitary or antiunitary spin actions and
    preserve the Hermitian Jordan product. Every such action and translation
    must preserve H. All 4**n Pauli words enter exact signed orbit accounting;
    this is an operator-algebra reduction, not a Hilbert-state or RDM basis.
    """
    from itertools import permutations,product
    from math import lcm
    PH.validate_hamiltonian(hamiltonian)
    field=_field(hamiltonian)
    if field.depth:_reject("Krylov spectral-algebra kernel currently requires rational H")
    n=len(_identity(hamiltonian))
    if (type(translation_shape) not in (list,tuple) or len(translation_shape) not in (2,3)
            or any(type(v) is not int or v<1 for v in translation_shape)):
        _reject("Krylov translation shape must be explicit positive integers")
    lx,ly=translation_shape[:2];cells=translation_shape[2] if len(translation_shape)==3 else 1
    if lx*ly*cells!=n:_reject("Krylov translation shape does not match the Hamiltonian")
    h={t["pauli_word"]:PH.parse_scalar(t["coefficient"],field).as_rational()
       for t in hamiltonian["body"]["subject"]["terms"]}
    scale=lcm(*(v.denominator for v in h.values()))
    integer_h={w:int(v*scale) for w,v in h.items()}
    translations=[[cells*((x+dx)%lx+lx*((y+dy)%ly))+a
        for y in range(ly) for x in range(lx) for a in range(cells)]
        for dy in range(ly) for dx in range(lx)]
    def translated(word,action):
        result=["I"]*n
        for i,a in enumerate(word):result[action[i]]=a
        return "".join(result)
    rotations=[(str.maketrans(dict(zip("XYZ",axes))),signs)
               for axes in permutations("XYZ") for signs in product((-1,1),repeat=3)]
    def sign_of(word,signs):return (-1)**sum(word.count(a) for a,s in zip("XYZ",signs) if s<0)
    for axes,signs in rotations:
        if {w.translate(axes):sign_of(w,signs)*v for w,v in integer_h.items()}!=integer_h:
            _reject("H is not invariant under the declared signed spin-axis group")
    if any({translated(w,t):v for w,v in integer_h.items()}!=integer_h for t in translations):
        _reject("H is not invariant under the declared translations")
    total=4**n;membership={};representatives=[];sizes=[];zero_count=0;last_report=0
    _observe(progress,"Krylov exact Pauli orbits completed_words=0/%d" % total)
    for letters in product("IXYZ",repeat=n):
        word="".join(letters)
        if word in membership:continue
        orbit={};zero=False
        for axes,signs in rotations:
            rotated=word.translate(axes);sign=sign_of(word,signs)
            for action in translations:
                target=translated(rotated,action)
                if target in orbit and orbit[target]!=sign:zero=True
                orbit[target]=sign
        index=-1 if zero else len(representatives)
        if not zero:representatives.append(word);sizes.append(len(orbit))
        else:zero_count+=len(orbit)
        for target,sign in orbit.items():
            if target in membership:raise SDPGroundEnergyContradiction("overlapping complete Pauli orbits")
            membership[target]=(index,0 if zero else sign)
        if len(membership)-last_report>=16384:
            last_report=len(membership)
            _observe(progress,"Krylov exact Pauli orbits completed_words=%d/%d retained=%d" % (
                last_report,total,len(representatives)))
    if len(membership)!=total:raise SDPGroundEnergyContradiction("incomplete Pauli orbit denominator")
    rows=[]
    _observe(progress,"Krylov exact Jordan rows completed=0/%d" % len(representatives))
    for ordinal,word in enumerate(representatives):
        row={}
        for term,coefficient in integer_h.items():
            (real,imaginary),image=PH.multiply_pauli_words(term,word)
            if imaginary:continue  # the Hermitian Jordan product cancels anticommuting terms exactly
            target,sign=membership[image]
            if target>=0:row[target]=row.get(target,0)+coefficient*real*sign
        rows.append(tuple(sorted((j,v) for j,v in row.items() if v)))
        if (ordinal+1)%256==0:
            _observe(progress,"Krylov exact Jordan rows completed=%d/%d" % (ordinal+1,len(representatives)))
    # Each row was computed directly as an output Pauli coefficient. The
    # invariant orbit sums have HS norm squared 2**n times their sizes.
    lookup=[dict(row) for row in rows]
    if any(sizes[i]*v!=sizes[j]*lookup[j].get(i,0) for i,row in enumerate(rows) for j,v in row):
        raise SDPGroundEnergyContradiction("Krylov Jordan matrix lost weighted exact self-adjointness")
    identity=membership["I"*n]
    if identity[0]<0 or identity[1]!=1:raise SDPGroundEnergyContradiction("identity orbit was lost")
    _observe(progress,"Krylov exact Jordan complete pauli_words=%d retained=%d proved_zero=%d nnz=%d" % (
        total,len(rows),zero_count,sum(map(len,rows))))
    return {"scale":scale,"rows":tuple(rows),"identity":identity[0],
            "representatives":tuple(representatives),"sizes":tuple(sizes),
            "pauli_words":total,"zero_words":zero_count,"coefficient_norm":sum(map(abs,integer_h.values())),
            "membership":membership}


def krylov_annihilator_replays(system, polynomial, *, progress=None):
    """Exact integer Horner; a zero result accounts for every original Pauli word."""
    if type(polynomial) not in (list,tuple) or not polynomial or any(type(v) is not int for v in polynomial):
        _reject("Krylov annihilator must have exact integer coefficients in ascending order")
    if polynomial[-1]!=1:_reject("Krylov annihilator must be monic")
    rows=system["rows"];identity=system["identity"];vector=[0]*len(rows)
    for ordinal,coefficient in enumerate(reversed(polynomial),1):
        vector=[sum(value*vector[j] for j,value in row) for row in rows]
        vector[identity]+=coefficient
        if ordinal==1 or ordinal%8==0 or ordinal==len(polynomial):
            _observe(progress,"Krylov exact annihilator Horner completed=%d/%d nonzero_coefficients=%d" % (
                ordinal,len(polynomial),sum(bool(v) for v in vector)))
    return not any(vector)


def krylov_recurrence_polynomial(diagonal, lower):
    """P0=1, P_{k+1}=(x-alpha_k)P_k-beta_k P_{k-1}, exactly over QQ."""
    if not diagonal or len(lower)!=len(diagonal)-1:_reject("Krylov recurrence dimensions disagree")
    diagonal=list(map(Fraction,diagonal));lower=list(map(Fraction,lower))
    if any(v<=0 for v in lower):_reject("Krylov recurrence lower coefficients must be strictly positive")
    previous=[];current=[Fraction(1)]
    for k,alpha in enumerate(diagonal):
        result=[Fraction(0)]+current
        for j,v in enumerate(current):result[j]-=alpha*v
        if k:
            for j,v in enumerate(previous):result[j]-=lower[k-1]*v
        previous,current=current,result
    return current


def krylov_positive_pivots(diagonal, lower, bound):
    """Exact positive scaled LDL pivots of the rational symmetrized Jacobi matrix."""
    if not diagonal or len(lower)!=len(diagonal)-1:_reject("Krylov pivot dimensions disagree")
    if any(v<=0 for v in lower):_reject("Krylov pivot lower coefficients must be positive")
    diagonal=list(map(Fraction,diagonal));lower=list(map(Fraction,lower));bound=Fraction(bound)
    pivot=diagonal[0]-bound
    if pivot<=0:return False
    for alpha,beta in zip(diagonal[1:],lower):
        pivot=alpha-bound-beta/pivot
        if pivot<=0:return False
    return True


PARTICLE_SOS_FORM = "complete-fixed-particle-hard-core-SOS"
PARTICLE_SOS_PROBLEM_SCHEMA = "sdp-particle-sos-problem@v1-candidate"
PARTICLE_SOS_CERTIFICATE_SCHEMA = "sdp-particle-sos-certificate@v1-candidate"
PARTICLE_SOS_RECEIPT_SCHEMA = "sdp-particle-sos-receipt@v1-candidate"


def _particle_document(kind, body):
    return {"schema": "sdp-particle-sos-%s@v1-candidate" % kind,
            kind+"_id": "sdp-particle-sos-%s-sha256-" % kind + CI.iterative_canonical_sha256(body),
            "body": body}


def _particle_hamiltonian(hamiltonian, scope):
    """Reconstruct EVERY Pauli coefficient as hard-core density/hopping terms."""
    PH.validate_hamiltonian(hamiltonian)
    validate_energy_scope(scope, hamiltonian)
    labels = hamiltonian["body"]["subject"]["site_labels"]
    n = len(labels)
    if (scope["kind"] != SCOPE_U1_SECTOR or
            scope["number_operator"]["site_labels"] != labels or
            not 2 <= scope["particle_number"] < n):
        _reject("complete particle SOS requires all-site hard-core scope with 2 <= N < n")
    field = _field(hamiltonian); zero = field.zero()
    coefficients = _hamiltonian_coefficients(hamiltonian)
    c = coefficients.get("I"*n, zero)
    density = [zero]*n; pairs = {}; hopping = {}; replay = {}
    def add(support, value):
        if value:
            word = PH.pauli_word(n, support)
            replay[word] = replay.get(word, zero)+value
    # Diagonal Pauli terms are exactly a quadratic polynomial in n_i.
    for word, value in coefficients.items():
        sites = [i for i,a in enumerate(word) if a != "I"]
        if not sites: continue
        if all(word[i] == "Z" for i in sites) and len(sites) <= 2:
            c += value
            for i in sites: density[i] -= 2*value
            if len(sites) == 2: pairs[tuple(sites)] = 4*value
    add({}, c)
    for i, value in enumerate(density):
        add({}, value/2); add({i:"Z"}, -value/2)
    for (i,j), value in pairs.items():
        for support,sign in (({},1),({i:"Z"},-1),({j:"Z"},-1),({i:"Z",j:"Z"},1)):
            add(support, sign*value/4)
    for i in range(n):
        for j in range(i+1,n):
            a = 2*coefficients.get(PH.pauli_word(n,{i:"X",j:"X"}),zero)
            b = -2*coefficients.get(PH.pauli_word(n,{i:"X",j:"Y"}),zero)
            if a or b:
                hopping[i,j] = a,b; hopping[j,i] = a,-b
                add({i:"X",j:"X"},a/2); add({i:"Y",j:"Y"},a/2)
                add({i:"X",j:"Y"},-b/2); add({i:"Y",j:"X"},b/2)
    replay = {w:v for w,v in replay.items() if v}
    if replay != coefficients:
        _reject("Hamiltonian is not a completely reconstructed two-local hard-core hopping/density polynomial")
    return field, c, density, pairs, hopping


def _particle_number_identity(k):
    # Rational polynomial certificates for the three counting factors.
    # Their exact quotient by x-k makes the sector-ideal step explicit.
    identities = []
    for offset, degree in ((0,k),(1,k-1),(2,k-2)):
        p = [Fraction(1)]
        for j in range(degree):
            q = [Fraction(0)]*(len(p)+1)
            for i,a in enumerate(p): q[i] -= (offset+j)*a; q[i+1] += a
            p = [a/Fraction(j+1) for a in q]
        residual = p[:]; residual[0] -= 1
        quotient = [Fraction(0)]*degree
        for i in range(degree,0,-1):
            quotient[i-1] = residual[i]
            residual[i-1] += k*residual[i]; residual[i] = 0
        if any(residual):
            raise SDPGroundEnergyContradiction("particle counting polynomial does not equal one in its sector")
        identities.append({"offset":offset,"degree":degree,
                           "polynomial":[PH.rational_json(a) for a in p],
                           "number_ideal_quotient":[PH.rational_json(a) for a in quotient]})
    return identities


def compile_particle_sos_problem(hamiltonian, *, energy_scope):
    """Complete N-annihilator hierarchy, explicitly equivalent to the full sector."""
    from itertools import combinations
    _particle_hamiltonian(hamiltonian, energy_scope)
    n = len(_identity(hamiltonian)); k = energy_scope["particle_number"]
    basis = ["".join("-" if i in sites else "I" for i in range(n))
             for sites in combinations(range(n),k)]
    body = {"hamiltonian_id":hamiltonian["hamiltonian_id"], "energy_scope":_copy(energy_scope),
            "formulation":PARTICLE_SOS_FORM,"representation":"equivalent-to-complete-fixed-number-space",
            "basis_words":basis,"basis_word_count":math.comb(n,k),
            "number_identities":_particle_number_identity(k),"authorities":dict(_FALSE_AUTHORITIES)}
    return _particle_document("problem",body)


def complete_particle_sos_gram(hamiltonian, *, energy_scope, lower_bound=0, progress=None):
    """Construct the complete Hermitian Gram of N-fold annihilation monomials.

    This is a full fixed-number representation, with binomial(n,N) indices.
    No local-RDM or low-degree-relaxation interpretation is claimed.
    """
    from itertools import combinations
    field,c,density,pairs,hopping = _particle_hamiltonian(hamiltonian,energy_scope)
    n=len(density); k=energy_scope["particle_number"]
    subsets=list(combinations(range(n),k)); ids={s:i for i,s in enumerate(subsets)}
    d=len(subsets); zero=field.zero(); bound=PH.as_scalar(lower_bound,field)
    real=[[zero]*d for _ in range(d)]; imaginary=[[zero]*d for _ in range(d)]
    _observe(progress,"complete particle SOS Gram rows=0/%d dimension=%d" % (d,d))
    for row,sites in enumerate(subsets):
        real[row][row] = c-bound+sum((density[i] for i in sites),zero)+sum(
            (pairs.get(pair,zero) for pair in combinations(sites,2)),zero)
        for i in sites:
            for j in range(n):
                if j in sites or (i,j) not in hopping: continue
                target=tuple(sorted((set(sites)-{i})|{j}))
                real[row][ids[target]],imaginary[row][ids[target]]=hopping[i,j]
        if (row+1)%32==0 or row+1==d:
            _observe(progress,"complete particle SOS Gram rows=%d/%d" % (row+1,d))
    return real,imaginary


def _particle_sparse_gram(real, imaginary):
    return [[r,c,_json(real[r][c]),_json(imaginary[r][c])]
            for r in range(len(real)) for c in range(r,len(real))
            if real[r][c] or imaginary[r][c]]


def build_particle_sos_certificate(hamiltonian, problem, lower_bound, *, progress=None):
    field=_field(hamiltonian); bound=PH.as_scalar(lower_bound,field)
    real,imaginary=complete_particle_sos_gram(hamiltonian,
        energy_scope=problem["body"]["energy_scope"],lower_bound=bound,progress=progress)
    body={"hamiltonian_id":hamiltonian["hamiltonian_id"],"problem_id":problem["problem_id"],
          "formulation":PARTICLE_SOS_FORM,"lower_bound":_json(bound),
          "gram_upper_entries":_particle_sparse_gram(real,imaginary),"authorities":dict(_FALSE_AUTHORITIES)}
    return _particle_document("certificate",body)


def verify_particle_sos_certificate(hamiltonian, problem, certificate, *, progress=None):
    """Replay the complete counting identity and exact Hermitian Gram PSD."""
    checks={k:False for k in ("hamiltonian_scope_and_bindings","complete_particle_basis",
                             "number_ideal_sos_identity","exact_hermitian_psd")}
    reason=None; scope=None; bound=None; dimension=None
    try:
        PH.validate_hamiltonian(hamiltonian)
        if type(problem) is not dict or set(problem)!={"schema","problem_id","body"} or type(problem["body"]) is not dict:
            _reject("invalid complete particle SOS problem fields")
        problem_bytes=PH.exact_canonical_bytes(problem,"particle SOS problem")
        b=problem["body"]
        if set(b)!={"hamiltonian_id","energy_scope","formulation","representation","basis_words",
                    "basis_word_count","number_identities","authorities"}:
            _reject("invalid complete particle SOS problem body")
        expected_problem=compile_particle_sos_problem(hamiltonian,energy_scope=b["energy_scope"])
        if problem_bytes != PH.exact_canonical_bytes(expected_problem,"reconstructed particle SOS problem"):
            _reject("complete particle SOS problem does not replay")
        scope=b["energy_scope"]; dimension=b["basis_word_count"]
        checks["complete_particle_basis"]=True
        if (type(certificate) is not dict or set(certificate)!={"schema","certificate_id","body"}
                or type(certificate["body"]) is not dict):
            _reject("invalid complete particle SOS certificate fields")
        certificate_bytes=PH.exact_canonical_bytes(certificate,"particle SOS certificate")
        c=certificate["body"]
        if set(c)!={"hamiltonian_id","problem_id","formulation","lower_bound","gram_upper_entries","authorities"}:
            _reject("invalid complete particle SOS certificate body")
        if (certificate!=_particle_document("certificate",c) or c["hamiltonian_id"]!=hamiltonian["hamiltonian_id"]
                or c["problem_id"]!=problem["problem_id"] or c["formulation"]!=PARTICLE_SOS_FORM
                or c["authorities"]!=_FALSE_AUTHORITIES):
            _reject("complete particle SOS certificate bindings do not replay")
        proposed=PH.parse_scalar(c["lower_bound"],_field(hamiltonian))
        checks["hamiltonian_scope_and_bindings"]=True
        real,imaginary=complete_particle_sos_gram(hamiltonian,energy_scope=scope,lower_bound=proposed,progress=progress)
        expected_body={"hamiltonian_id":hamiltonian["hamiltonian_id"],"problem_id":problem["problem_id"],
                       "formulation":PARTICLE_SOS_FORM,"lower_bound":_json(proposed),
                       "gram_upper_entries":_particle_sparse_gram(real,imaginary),"authorities":dict(_FALSE_AUTHORITIES)}
        expected_certificate=_particle_document("certificate",expected_body)
        if certificate_bytes != PH.exact_canonical_bytes(expected_certificate,"reconstructed particle SOS certificate"):
            _reject("complete particle SOS Gram coefficient accounting does not replay")
        checks["number_ideal_sos_identity"]=True
        _observe(progress,"complete particle SOS exact Hermitian PSD start dimension=%d" % dimension)
        if not exact_hermitian_psd(real,imaginary,progress=progress):
            _reject("complete particle SOS Gram is not positive semidefinite")
        checks["exact_hermitian_psd"]=True;bound=c["lower_bound"]
    except (SDPGroundEnergyRejected,PH.PauliHamiltonianRejected,RF.ExactRealFieldRejected) as exc:
        reason=str(exc)
    body={"hamiltonian_id":_document_id(hamiltonian,"hamiltonian_id") or "UNAVAILABLE",
          "problem_id":_document_id(problem,"problem_id"),"certificate_id":_document_id(certificate,"certificate_id"),
          "energy_scope":scope,"formulation":PARTICLE_SOS_FORM,"basis_word_count":dimension,
          "lower_bound":bound,"status":STATUS_CERTIFIED_LOWER if reason is None else STATUS_REJECTED,
          "rejection_reason":reason,"checks":checks,"authorities":dict(_FALSE_AUTHORITIES)}
    return _particle_document("receipt",body)


KRYLOV_PROBLEM_SCHEMA="sdp-krylov-sos-problem@v1-candidate"
KRYLOV_CERTIFICATE_SCHEMA="sdp-krylov-sos-certificate@v1-candidate"
KRYLOV_RECEIPT_SCHEMA="sdp-krylov-sos-receipt@v1-candidate"
KRYLOV_PROBLEM_PREFIX="sdp-krylov-sos-problem-sha256-"
KRYLOV_CERTIFICATE_PREFIX="sdp-krylov-sos-certificate-sha256-"
KRYLOV_RECEIPT_PREFIX="sdp-krylov-sos-receipt-sha256-"
KRYLOV_FORM="positive-univariate-SOS-multiplier-with-complete-Pauli-annihilator"


def compile_krylov_sos_problem(hamiltonian, translation_shape, *, energy_scope=None):
    """Declare the full finite spectral-algebra proposition, separate from Gram levels."""
    PH.validate_hamiltonian(hamiltonian)
    if _field(hamiltonian).depth:_reject("Krylov SOS currently requires rational H")
    scope=global_scope() if energy_scope is None else _copy(energy_scope)
    validate_energy_scope(scope,hamiltonian)
    if not scope_invariance_replayed(scope,hamiltonian):_reject("Krylov scope is not invariant")
    n=len(_identity(hamiltonian))
    if (type(translation_shape) not in (list,tuple) or len(translation_shape) not in (2,3)
            or any(type(v) is not int or v<1 for v in translation_shape)
            or math.prod(translation_shape)!=n):
        _reject("Krylov SOS requires a complete matching translation shape")
    body={"hamiltonian_id":hamiltonian["hamiltonian_id"],"energy_scope":scope,
          "translation_shape":list(translation_shape),"original_pauli_word_count":4**n,
          "formulation":KRYLOV_FORM,"proof_scope":global_scope(),
          "symmetry_group":"global-signed-spin-axis-permutations-and-lattice-translations",
          "authorities":dict(_FALSE_AUTHORITIES)}
    return {"schema":KRYLOV_PROBLEM_SCHEMA,"problem_id":KRYLOV_PROBLEM_PREFIX+CI.iterative_canonical_sha256(body),"body":body}


def build_krylov_sos_certificate(hamiltonian, problem, integer_scale, diagonal, lower, lower_bound):
    """Assemble an untrusted rational recurrence witness; verification is separate."""
    field=_field(hamiltonian)
    body={"hamiltonian_id":hamiltonian["hamiltonian_id"],"problem_id":problem["problem_id"],
          "integer_scale":integer_scale,"recurrence_diagonal":[PH.rational_json(v) for v in diagonal],
          "recurrence_lower":[PH.rational_json(v) for v in lower],
          "lower_bound":_json(PH.as_scalar(lower_bound,field)),"formulation":KRYLOV_FORM,
          "authorities":dict(_FALSE_AUTHORITIES)}
    return {"schema":KRYLOV_CERTIFICATE_SCHEMA,
            "certificate_id":KRYLOV_CERTIFICATE_PREFIX+CI.iterative_canonical_sha256(body),"body":body}


def verify_krylov_sos_certificate(hamiltonian, problem, certificate, *, progress=None):
    """Verify an annihilator and positive rational SOS multiplier from scratch.

    For the verified recurrence, w0=1 and w_i=w_{i-1}/beta_i>0.
    R=sum w_i P_i^2 >= I. With B=W(M-L), exact positive LDL pivots prove
    v^T B v is SOS, and the recurrence gives
    (A-L)R(A)=v(A)^T B v(A)+w_last P_last(A)P_d(A).
    Complete Pauli replay proves P_d(A)=0. Since R(A)>0 commutes with A,
    A-L>=0 globally, hence on the requested invariant scope as well.
    """
    checks={k:False for k in ("hamiltonian_scope_and_bindings","positive_sos_multiplier",
                              "positive_jacobi_gram","annihilator_pauli_identity")}
    bound=None;scope=None;dimension=None;degree=None;pauli_count=None;reason=None
    try:
        PH.validate_hamiltonian(hamiltonian)
        if type(problem) is not dict or set(problem)!={"schema","problem_id","body"} or type(problem["body"]) is not dict:
            _reject("invalid Krylov problem fields")
        body=problem["body"]
        if set(body)!={"hamiltonian_id","energy_scope","translation_shape","original_pauli_word_count","formulation","proof_scope","symmetry_group","authorities"}:
            _reject("invalid Krylov problem body")
        PH.exact_canonical_bytes(problem,"Krylov problem")
        if problem!=compile_krylov_sos_problem(hamiltonian,body["translation_shape"],energy_scope=body["energy_scope"]):
            _reject("Krylov problem does not replay from its exact subject and scope")
        scope=body["energy_scope"];pauli_count=body["original_pauli_word_count"]
        if (type(certificate) is not dict or set(certificate)!={"schema","certificate_id","body"}
                or certificate["schema"]!=KRYLOV_CERTIFICATE_SCHEMA or type(certificate["body"]) is not dict):
            _reject("invalid Krylov certificate fields")
        PH.exact_canonical_bytes(certificate,"Krylov certificate")
        c=certificate["body"]
        if set(c)!={"hamiltonian_id","problem_id","integer_scale","recurrence_diagonal","recurrence_lower","lower_bound","formulation","authorities"}:
            _reject("invalid Krylov certificate body")
        if (c["hamiltonian_id"]!=hamiltonian["hamiltonian_id"] or c["problem_id"]!=problem["problem_id"] or
                c["formulation"]!=KRYLOV_FORM or c["authorities"]!=_FALSE_AUTHORITIES or
                certificate["certificate_id"]!=KRYLOV_CERTIFICATE_PREFIX+CI.iterative_canonical_sha256(c)):
            _reject("Krylov certificate bindings or authorities do not replay")
        if type(c["integer_scale"]) is not int or c["integer_scale"]<1:_reject("invalid Krylov integer scale")
        if type(c["recurrence_diagonal"]) is not list or type(c["recurrence_lower"]) is not list:
            _reject("Krylov recurrence must contain complete exact arrays")
        field=_field(hamiltonian)
        diagonal=[PH.parse_scalar(v,field).as_rational() for v in c["recurrence_diagonal"]]
        lower=[PH.parse_scalar(v,field).as_rational() for v in c["recurrence_lower"]]
        proposed=PH.parse_scalar(c["lower_bound"],field).as_rational()
        checks["hamiltonian_scope_and_bindings"]=True
        polynomial=krylov_recurrence_polynomial(diagonal,lower);degree=len(diagonal)
        weights=[Fraction(1)]
        for beta in lower:weights.append(weights[-1]/beta)
        if (weights[0]!=1 or any(w<=0 for w in weights) or
                any(weights[i]*lower[i-1]!=weights[i-1] for i in range(1,len(weights)))):
            _reject("Krylov positive SOS multiplier weights do not replay")
        checks["positive_sos_multiplier"]=True
        if not krylov_positive_pivots(diagonal,lower,proposed*c["integer_scale"]):
            _reject("Krylov SOS Jacobi Gram has a nonpositive exact pivot")
        checks["positive_jacobi_gram"]=True
        if any(v.denominator!=1 for v in polynomial):_reject("Krylov recurrence must yield a monic integer annihilator")
        system=krylov_pauli_jordan_system(hamiltonian,body["translation_shape"],progress=progress)
        dimension=len(system["rows"])
        if system["scale"]!=c["integer_scale"]:_reject("Krylov Hamiltonian integer scale does not replay")
        if not krylov_annihilator_replays(system,[int(v) for v in polynomial],progress=progress):
            _reject("Krylov annihilator does not vanish in the complete Pauli algebra")
        checks["annihilator_pauli_identity"]=True;bound=c["lower_bound"]
    except (SDPGroundEnergyRejected,PH.PauliHamiltonianRejected,RF.ExactRealFieldRejected) as exc:
        reason=str(exc)
    body={"hamiltonian_id":_document_id(hamiltonian,"hamiltonian_id") or "UNAVAILABLE",
          "problem_id":_document_id(problem,"problem_id"),"certificate_id":_document_id(certificate,"certificate_id"),
          "energy_scope":scope,"proof_scope":global_scope(),"lower_bound":bound,"status":STATUS_CERTIFIED_LOWER if reason is None else STATUS_REJECTED,
          "rejection_reason":reason,"checks":checks,"original_pauli_word_count":pauli_count,
          "retained_operator_dimension":dimension,"annihilator_degree":degree,"authorities":dict(_FALSE_AUTHORITIES)}
    return {"schema":KRYLOV_RECEIPT_SCHEMA,"receipt_id":KRYLOV_RECEIPT_PREFIX+CI.iterative_canonical_sha256(body),"body":body}


# ---------------------------------------------------------------------------
# Certificates
# ---------------------------------------------------------------------------

def build_gram_certificate(
    hamiltonian: dict[str, object],
    problem: dict[str, object],
    lower_bound: object,
    real_parts: Sequence[Sequence[Sequence[object]]],
    *,
    method: str,
    imaginary_parts: Sequence[Sequence[Sequence[object]]] | None = None,
    multipliers: Sequence[object] | None = None,
) -> dict[str, object]:
    """Assemble, without verifying, a certificate document from exact matrices.

    ``real_parts`` holds one real symmetric square matrix per problem block;
    ``imaginary_parts`` optionally holds the matching antisymmetric imaginary
    parts (all zero when omitted).  ``multipliers`` holds one exact multiplier
    per constraint operator of the problem (all zero when omitted).
    Verification is a separate step: ``verify_sdp_certificate`` replays the
    result independently.
    """
    PH.validate_hamiltonian(hamiltonian)
    validate_sdp_problem(problem, hamiltonian)
    field = _field(hamiltonian)
    blocks = problem["body"]["gram_blocks"]
    if type(real_parts) not in (list, tuple) or len(real_parts) != len(blocks):
        _reject("certificate needs exactly one real Gram part per problem block")
    if imaginary_parts is None:
        imaginary_parts = [_zero_matrix(len(block["basis_words"]), field) for block in blocks]
    if type(imaginary_parts) not in (list, tuple) or len(imaginary_parts) != len(blocks):
        _reject("certificate needs exactly one imaginary Gram part per problem block")
    operator_count = len(problem["body"]["constraint_operators"])
    if multipliers is None:
        multipliers = [field.zero()] * operator_count
    if type(multipliers) not in (list, tuple) or len(multipliers) != operator_count:
        _reject("certificate needs exactly one multiplier per constraint operator")
    if not isinstance(method, str) or not method:
        _reject("certificate method must be named")
    rows = []
    for ordinal, (block, real, imaginary) in enumerate(
            zip(blocks, real_parts, imaginary_parts, strict=True)):
        label = "certificate Gram block %d" % ordinal
        document = {
            "block": ordinal,
            "real_part": _matrix_json(real, field, label + " real part"),
            "imaginary_part": _matrix_json(imaginary, field, label + " imaginary part"),
        }
        _parse_hermitian_block(document, len(block["basis_words"]), field, label)
        rows.append(document)
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "problem_id": problem["problem_id"],
        "coefficient_field": _copy(problem["body"]["coefficient_field"]),
        "energy_scope": _copy(problem["body"]["energy_scope"]),
        "method": method,
        "optimality_claimed": False,
        "lower_bound": _json(_scalar(lower_bound, field, "lower bound")),
        "multipliers": [_json(_scalar(value, field, "multiplier")) for value in multipliers],
        "gram_matrices": rows,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": CERTIFICATE_SCHEMA,
        "certificate_id": CERTIFICATE_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }


def build_termwise_certificate(
    hamiltonian: dict[str, object],
    problem: dict[str, object] | None = None,
    *,
    multipliers: Sequence[object] | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    """Build the universal exact Pauli SOHS lower bound.

    For ``H' = H - sum_k mu_k C_k = c_I I + sum_P c_P P``, every Hermitian Pauli
    word satisfies ``P^2 = I``.  Thus ``|c_P| I + c_P P = 2 |c_P| ((I + s P)/2)^2``
    with ``s = sign(c_P)`` is a Hermitian square and ``c_I - sum_P |c_P|`` is a
    rigorous, if often loose, lower bound.  It is tight exactly when the terms
    share a common eigenvector with all signs favourable, for example for
    consistent commuting stabilizer models.  With multipliers the bound holds
    on the scope subspace; with none it is a global bound (valid in any scope).
    """
    PH.validate_hamiltonian(hamiltonian)
    selected_problem = problem or compile_sdp_problem(hamiltonian)
    validate_sdp_problem(selected_problem, hamiltonian)
    if selected_problem["body"]["basis_policy"]["kind"] != BASIS_POLICY_SUPPORT:
        _reject("termwise certificate builder requires the identity-and-support basis")
    field = _field(hamiltonian)
    operators = problem_constraint_operators(selected_problem, hamiltonian)
    if multipliers is None:
        multipliers = [field.zero()] * len(operators)
    if len(multipliers) != len(operators):
        _reject("termwise certificate needs one multiplier per constraint operator")
    exact_multipliers = [_scalar(value, field, "multiplier") for value in multipliers]
    basis = selected_problem["body"]["gram_blocks"][0]["basis_words"]
    identity = _identity(hamiltonian)
    coefficients = dict(_hamiltonian_coefficients(hamiltonian))
    for multiplier, operator in zip(exact_multipliers, operators, strict=True):
        for word, value in operator.items():
            coefficients[word] = coefficients.get(word, field.zero()) - multiplier * value
    gram = _zero_matrix(len(basis), field)
    constant = coefficients.get(identity, field.zero())
    absolute_sum = field.zero()
    for index, word in enumerate(basis[1:], start=1):
        coefficient = coefficients.get(word, field.zero())
        magnitude = abs(coefficient)
        absolute_sum += magnitude
        gram[0][0] += magnitude / 2
        gram[0][index] += coefficient / 2
        gram[index][0] += coefficient / 2
        gram[index][index] += magnitude / 2
    certificate = build_gram_certificate(
        hamiltonian, selected_problem, constant - absolute_sum, [gram],
        method=TERMWISE_METHOD, multipliers=exact_multipliers)
    return selected_problem, certificate


def _certificate_matrices(
    certificate: object,
    problem: dict[str, object],
    hamiltonian: dict[str, object],
) -> tuple[RF.Scalar, list[RF.Scalar], list[tuple[list[list[RF.Scalar]], list[list[RF.Scalar]]]]]:
    if type(certificate) is not dict or set(certificate) != {
        "schema", "certificate_id", "body"
    }:
        _reject("SDP certificate has an invalid top-level field set")
    if certificate["schema"] != CERTIFICATE_SCHEMA:
        _reject("SDP certificate has the wrong schema")
    body = certificate["body"]
    expected_fields = {
        "hamiltonian_id", "problem_id", "coefficient_field", "energy_scope", "method",
        "optimality_claimed", "lower_bound", "multipliers", "gram_matrices", "authorities",
    }
    if type(body) is not dict or set(body) != expected_fields:
        _reject("SDP certificate body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("SDP certificate is bound to a different Hamiltonian")
    if body["problem_id"] != problem["problem_id"]:
        _reject("SDP certificate is bound to a different problem")
    if body["coefficient_field"] != problem["body"]["coefficient_field"]:
        _reject("SDP certificate coefficient field does not match")
    if body["energy_scope"] != problem["body"]["energy_scope"]:
        _reject("SDP certificate energy scope does not match the problem")
    if not isinstance(body["method"], str) or not body["method"]:
        _reject("SDP certificate method must be named")
    if type(body["optimality_claimed"]) is not bool:
        _reject("SDP certificate optimality flag must be Boolean")
    if body["optimality_claimed"]:
        _reject("candidate v2 certifies feasibility, not SDP optimality")
    field = _field(hamiltonian)
    lower_bound = _parse(body["lower_bound"], field, "SDP lower bound")
    operator_count = len(problem["body"]["constraint_operators"])
    if type(body["multipliers"]) is not list or len(body["multipliers"]) != operator_count:
        _reject("SDP certificate multiplier count does not match the problem")
    multipliers = [_parse(value, field, "SDP multiplier") for value in body["multipliers"]]
    rows = body["gram_matrices"]
    blocks = problem["body"]["gram_blocks"]
    if type(rows) is not list or len(rows) != len(blocks):
        _reject("SDP certificate Gram-block count does not match the problem")
    matrices = []
    for ordinal, (row, block) in enumerate(zip(rows, blocks, strict=True)):
        label = "SDP certificate Gram block %d" % ordinal
        if type(row) is not dict or row.get("block") != ordinal:
            _reject(label + " is not canonical")
        matrices.append(_parse_hermitian_block(row, len(block["basis_words"]), field, label))
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("SDP certificate candidate cannot carry authority")
    if certificate["certificate_id"] != (
        CERTIFICATE_PREFIX + CI.iterative_canonical_sha256(body)
    ):
        _reject("SDP certificate identity does not match its body")
    return lower_bound, multipliers, matrices


def _expand_grams(
    problem: dict[str, object],
    matrices: Sequence[tuple[Sequence[Sequence[RF.Scalar]], Sequence[Sequence[RF.Scalar]]]],
    field: RF.RealQuadraticTower,
    *, hamiltonian: dict[str, object] | None = None, progress=None,
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """Expand ``sum_b v_b^dagger G_b v_b`` over the exact Pauli algebra.

    Ordinary Hermitian charge blocks use the exact local product table;
    other inputs retain the general expansion. This replay uses only the
    certificate matrices and declared basis operators; it does not consult
    the compiled coefficient table.
    """
    coefficients: dict[str, tuple[RF.Scalar, RF.Scalar]] = {}
    ground_commutators={}
    charge_graded = basis_policy_is_u1_charge_graded(
        problem["body"]["basis_policy"]["kind"])
    blocks = problem["body"]["gram_blocks"]
    for ordinal, (block, (real_part, imaginary_part)) in enumerate(zip(blocks, matrices, strict=True)):
        basis = block["basis_words"]
        optimality = block.get("quadratic_form") == GROUND_STATE_FORM
        if optimality and hamiltonian is None:
            _reject("ground-state quadratic-form expansion requires the original Hamiltonian")
        size = len(basis)
        direct_charge = charge_graded and not optimality and all(
            real_part[r][c] == real_part[c][r] and imaginary_part[r][c] == -imaginary_part[c][r]
            for r in range(size) for c in range(r, size))
        if direct_charge:
            total = size*(size+1)//2
            for row in range(size):
                if row % 32 == 0:
                    _observe(progress, "Gram identity block=%d/%d completed_pairs=%d/%d" % (
                        ordinal+1, len(blocks), row*size-row*(row-1)//2, total))
                for column in range(row, size):
                    if not real_part[row][column] and not imaginary_part[row][column]:
                        continue
                    for word, part, factor in _charge_word_gram_terms(
                            basis[row], basis[column], diagonal=row == column):
                        value = (real_part[row][column] if part == GRAM_PART_REAL
                                 else imaginary_part[row][column])
                        if value:
                            real, imaginary = coefficients.get(word, (field.zero(), field.zero()))
                            coefficients[word] = (real + value*factor.as_rational(), imaginary)
            _observe(progress, "Gram identity block=%d/%d completed_pairs=%d/%d done" % (
                ordinal+1, len(blocks), total, total))
            continue
        h_sum = PH.hamiltonian_pauli_sum(hamiltonian) if optimality else None
        operators = [gram_basis_operator(word, field, charge_graded=charge_graded) for word in basis]
        if optimality:
            for word,operator in zip(basis,operators):
                if word not in ground_commutators:
                    ground_commutators[word]=PH.pauli_sum_commutator(h_sum,operator,field)
            adjoints=[_operator_adjoint(op) for op in operators]
            adjoint_commutators=[_operator_adjoint(ground_commutators[w]) for w in basis]
        for row in range(len(basis)):
            for column in range(len(basis)):
                gram_real = real_part[row][column]
                gram_imaginary = imaginary_part[row][column]
                if not gram_real and not gram_imaginary:
                    continue
                operator_product = (_ground_entry_from_commutators(adjoints[row],operators[column],
                                    ground_commutators[basis[column]],adjoint_commutators[row],field) if optimality else
                                    gram_quadratic_entry(operators[row],operators[column],field))
                for word, (phase_real, phase_imaginary) in operator_product.items():
                    real, imaginary = coefficients.get(word, (field.zero(), field.zero()))
                    coefficients[word] = (
                        real + gram_real * phase_real - gram_imaginary * phase_imaginary,
                        imaginary + gram_real * phase_imaginary + gram_imaginary * phase_real,
                    )
    return {word: value for word, value in coefficients.items() if value[0] or value[1]}


def uniform_gram_diagonal_expansion(
    problem: dict[str, object],
    hamiltonian: dict[str, object],
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """Exact operator added by shifting every declared Gram block by one identity.

    For an ordinary Pauli basis this is ``basis_word_count * I``.  For the
    complete charge-graded change of basis it is also a positive scalar times
    ``I`` when all charge blocks are shifted together.  Numerical repair uses
    this replayed fact rather than assuming each charged ladder monomial is
    unitary.
    """
    validate_sdp_problem(problem, hamiltonian)
    field = _field(hamiltonian)
    matrices = []
    for block in problem["body"]["gram_blocks"]:
        size = len(block["basis_words"])
        matrices.append((
            [[field.one() if row == column else field.zero() for column in range(size)]
             for row in range(size)],
            _zero_matrix(size, field),
        ))
    return _expand_grams(problem, matrices, field, hamiltonian=hamiltonian)


def _receipt(
    hamiltonian_id: str,
    problem_id: str | None,
    certificate_id: str | None,
    *,
    coefficient_field: object,
    energy_scope: object,
    status: str,
    lower_bound: RF.Scalar | None,
    checks: dict[str, bool],
    rejection_reason: str | None,
) -> dict[str, object]:
    body = {
        "hamiltonian_id": hamiltonian_id,
        "problem_id": problem_id,
        "certificate_id": certificate_id,
        "coefficient_field": _copy(coefficient_field),
        "energy_scope": _copy(energy_scope),
        "status": status,
        "lower_bound": None if lower_bound is None else _json(lower_bound),
        "checks": checks,
        "rejection_reason": rejection_reason,
        "claim_boundary": dict(RECEIPT_CLAIM_BOUNDARY),
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": RECEIPT_SCHEMA,
        "receipt_id": RECEIPT_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }


def _document_id(document: object, field: str) -> str | None:
    value = document.get(field) if isinstance(document, dict) else None
    return value if isinstance(value, str) and value else None


def _document_body_field(document: object, field: str) -> object:
    body = document.get("body") if isinstance(document, dict) else None
    return body.get(field) if isinstance(body, dict) else None


def verify_sdp_certificate(
    hamiltonian: object,
    problem: object,
    certificate: object,
    *, progress=None,
) -> dict[str, object]:
    """Independently replay an exact dual certificate and fail closed.

    Only typed contract rejections become a ``REJECTED`` receipt.  Any other
    exception is an implementation failure and propagates; it never becomes
    a receipt of either status.
    """
    hamiltonian_id = _document_id(hamiltonian, "hamiltonian_id") or "UNAVAILABLE"
    problem_id = _document_id(problem, "problem_id")
    certificate_id = _document_id(certificate, "certificate_id")
    declared_field = _document_body_field(problem, "coefficient_field")
    declared_scope = _document_body_field(problem, "energy_scope")
    checks = {name: False for name in RECEIPT_CHECKS}
    try:
        PH.validate_hamiltonian(hamiltonian)
        validate_sdp_problem(problem, hamiltonian)
        checks["hamiltonian_problem_and_scope_replayed"] = True
        field = _field(hamiltonian)
        lower_bound, multipliers, matrices = _certificate_matrices(
            certificate, problem, hamiltonian)
        checks["certificate_bindings_replayed"] = True
        for index, (real, imaginary) in enumerate(matrices):
            _observe(progress, "verify PSD block=%d/%d dimension=%d start" % (index + 1, len(matrices), len(real)))
            positive = (exact_hermitian_psd(real, imaginary) if progress is None else
                        exact_hermitian_psd(real, imaginary, progress=progress))
            if not positive:
                _reject("one or more exact Gram matrices are not positive semidefinite")
            _observe(progress, "verify PSD block=%d/%d done" % (index + 1, len(matrices)))
        checks["gram_matrices_exact_psd"] = True
        _observe(progress, "verify full operator identity start")
        expanded = _expand_grams(problem, matrices, field, hamiltonian=hamiltonian, progress=progress)
        target = {
            word: (coefficient, field.zero())
            for word, coefficient in _hamiltonian_coefficients(hamiltonian).items()
        }
        identity = _identity(hamiltonian)
        target_real, target_imaginary = target.get(identity, (field.zero(), field.zero()))
        target[identity] = (target_real - lower_bound, target_imaginary)
        operators = problem_constraint_operators(problem, hamiltonian)
        for multiplier, operator in zip(multipliers, operators, strict=True):
            for word, value in operator.items():
                real, imaginary = target.get(word, (field.zero(), field.zero()))
                target[word] = (real - multiplier * value, imaginary)
        target = {word: value for word, value in target.items() if value[0] or value[1]}
        if expanded != target:
            _reject("Gram expansion does not equal H minus the claimed lower bound and "
                    "multiplier terms")
        checks["pauli_coefficient_identity_exact"] = True
        _observe(progress, "verify full operator identity done terms=%d" % len(expanded))
        return _receipt(
            hamiltonian["hamiltonian_id"], problem["problem_id"],
            certificate["certificate_id"],
            coefficient_field=problem["body"]["coefficient_field"],
            energy_scope=problem["body"]["energy_scope"],
            status=STATUS_CERTIFIED_LOWER,
            lower_bound=lower_bound, checks=checks, rejection_reason=None)
    except (SDPGroundEnergyRejected, PH.PauliHamiltonianRejected, RF.ExactRealFieldRejected) as exc:
        return _receipt(
            hamiltonian_id, problem_id, certificate_id,
            coefficient_field=declared_field, energy_scope=declared_scope,
            status=STATUS_REJECTED, lower_bound=None, checks=checks,
            rejection_reason=str(exc))


def verify_energy_lower_bound(hamiltonian, problem, certificate, *, progress=None):
    """Dispatch a complete replay by the declared proof schema, never by a model name.

    Each verifier retains its own domain, receipt, and exact accounting. This
    entry point neither converts proof types nor accepts a supplied receipt.
    """
    schema = problem.get("schema") if type(problem) is dict else None
    verifier = {PROBLEM_SCHEMA: verify_sdp_certificate,
                PARTICLE_SOS_PROBLEM_SCHEMA: verify_particle_sos_certificate,
                KRYLOV_PROBLEM_SCHEMA: verify_krylov_sos_certificate}.get(schema)
    if verifier is None:
        _reject("unsupported energy lower-bound problem schema")
    return verifier(hamiltonian, problem, certificate, progress=progress)


def replay_lower_bound_receipt(
    receipt: object,
    hamiltonian: dict[str, object],
    problem: object,
    certificate: object,
) -> RF.Scalar:
    """Re-verify the certificate and require the supplied receipt to match.

    A receipt whose content hash is internally consistent is not evidence by
    itself; only a fresh replay that reproduces it byte for byte is.
    """
    fresh = verify_energy_lower_bound(hamiltonian, problem, certificate)
    if CI.canonical_bytes(fresh) != PH.exact_canonical_bytes(receipt, "lower-bound receipt"):
        _reject("lower-bound receipt does not reproduce under fresh replay")
    if fresh["body"]["status"] != STATUS_CERTIFIED_LOWER:
        _reject("lower-bound receipt does not certify a bound")
    return PH.parse_scalar(fresh["body"]["lower_bound"], _field(hamiltonian))


# ---------------------------------------------------------------------------
# Upper evidence and the bracket join
# ---------------------------------------------------------------------------

def build_variational_upper_candidate(
    hamiltonian: dict[str, object],
    value: object,
    *,
    method: str,
    evidence_binding: str,
    energy_scope: dict[str, object] | None = None,
) -> dict[str, object]:
    """Record an unverified DMRG/PEPS/other variational energy estimate.

    ``value`` must be an exact element of the coefficient field the caller
    states explicitly (for example a decimal string); binary floating-point
    values are rejected rather than silently promoted.
    """
    PH.validate_hamiltonian(hamiltonian)
    scope = global_scope() if energy_scope is None else _copy(energy_scope)
    validate_energy_scope(scope, hamiltonian)
    field = _field(hamiltonian)
    if not isinstance(method, str) or not method:
        _reject("variational method must be named")
    if not isinstance(evidence_binding, str) or not evidence_binding:
        _reject("variational evidence binding must be nonempty")
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "coefficient_field": _copy(hamiltonian["body"]["subject"]["coefficient_field"]),
        "energy_scope": scope,
        "method": method,
        "grade": GRADE_ESTIMATE,
        "upper_value": _json(_scalar(value, field, "variational upper value")),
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


def _witness_in_scope(scope: dict[str, object], hamiltonian: dict[str, object], bits: Sequence[int]) -> bool:
    if scope["kind"] == SCOPE_GLOBAL:
        return True
    labels = hamiltonian["body"]["subject"]["site_labels"]
    index = {label: ordinal for ordinal, label in enumerate(labels)}
    occupied = sum(bits[index[label]] for label in scope["number_operator"]["site_labels"])
    return occupied == scope["particle_number"]


def certify_computational_basis_upper(
    hamiltonian: dict[str, object],
    bits: Sequence[int],
    *,
    energy_scope: dict[str, object] | None = None,
) -> dict[str, object]:
    """Certify the exact expectation of a normalized computational-basis state.

    The state ``|b_1 ... b_n>`` is exactly normalized; a Pauli word containing
    ``X`` or ``Y`` has zero expectation and a ``Z``-only word has eigenvalue
    ``(-1)^(number of set bits under Z)``.  Bit ``1`` is the ``Z = -1``
    (occupied) eigenstate, so a sector scope requires exactly
    ``particle_number`` set bits on its sites.
    """
    PH.validate_hamiltonian(hamiltonian)
    scope = global_scope() if energy_scope is None else _copy(energy_scope)
    validate_energy_scope(scope, hamiltonian)
    field = _field(hamiltonian)
    selected_bits = list(bits)
    site_count = len(hamiltonian["body"]["subject"]["site_labels"])
    if (
        len(selected_bits) != site_count
        or any(type(bit) is not int or bit not in (0, 1) for bit in selected_bits)
    ):
        _reject("computational-basis witness must contain one 0/1 bit per site")
    if not _witness_in_scope(scope, hamiltonian, selected_bits):
        _reject("computational-basis witness lies outside the declared sector")
    expectation = field.zero()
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
        "coefficient_field": _copy(hamiltonian["body"]["subject"]["coefficient_field"]),
        "energy_scope": scope,
        "method": COMPUTATIONAL_BASIS_METHOD,
        "grade": GRADE_CERTIFIED,
        "upper_value": _json(expectation),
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
) -> tuple[RF.Scalar, str, dict[str, object]]:
    if type(upper) is not dict or set(upper) != {"schema", "upper_evidence_id", "body"}:
        _reject("variational upper evidence has an invalid top-level field set")
    if upper["schema"] != UPPER_SCHEMA:
        _reject("variational upper evidence has the wrong schema")
    body = upper["body"]
    expected = {
        "hamiltonian_id", "coefficient_field", "energy_scope", "method", "grade", "upper_value",
        "evidence_binding", "witness", "normalization_and_expectation_enclosure_replayed",
        "authorities",
    }
    if type(body) is not dict or set(body) != expected:
        _reject("variational upper evidence body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("variational upper evidence is bound to a different Hamiltonian")
    if body["coefficient_field"] != hamiltonian["body"]["subject"]["coefficient_field"]:
        _reject("variational upper evidence coefficient field does not match")
    validate_energy_scope(body["energy_scope"], hamiltonian)
    if body["grade"] not in {GRADE_ESTIMATE, GRADE_CERTIFIED}:
        _reject("variational upper evidence has an unknown grade")
    if not isinstance(body["method"], str) or not body["method"]:
        _reject("variational upper method must be named")
    if not isinstance(body["evidence_binding"], str) or not body["evidence_binding"]:
        _reject("variational upper evidence binding must be nonempty")
    replayed = body["normalization_and_expectation_enclosure_replayed"]
    if type(replayed) is not bool:
        _reject("variational replay flag must be Boolean")
    if body["grade"] == GRADE_CERTIFIED and not replayed:
        _reject("certified variational upper evidence lacks exact replay")
    if body["grade"] == GRADE_ESTIMATE and replayed:
        _reject("estimate cannot claim exact replay")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("variational upper candidate cannot carry authority")
    field = _field(hamiltonian)
    value = _parse(body["upper_value"], field, "variational upper value")
    witness = body["witness"]
    if body["grade"] == GRADE_ESTIMATE:
        if witness is not None:
            _reject("variational estimate cannot carry a certified witness")
    else:
        if (
            type(witness) is not dict
            or set(witness) != {"kind", "bits"}
            or witness["kind"] != "computational-basis-product-state"
        ):
            _reject("candidate v2 recognizes only exact computational-basis upper witnesses")
        replayed_upper = certify_computational_basis_upper(
            hamiltonian, witness["bits"], energy_scope=body["energy_scope"])
        if replayed_upper["body"]["upper_value"] != body["upper_value"]:
            _reject("certified variational upper value does not replay from its witness")
        if (
            body["method"] != COMPUTATIONAL_BASIS_METHOD
            or body["evidence_binding"] != replayed_upper["body"]["evidence_binding"]
        ):
            _reject("certified variational upper provenance does not match its witness")
    if upper["upper_evidence_id"] != UPPER_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("variational upper identity does not match its body")
    return value, body["grade"], body["energy_scope"]


def _validate_certified_lower_receipt(
    receipt: object,
    hamiltonian: dict[str, object],
) -> RF.Scalar:
    if type(receipt) is not dict or set(receipt) != {"schema", "receipt_id", "body"}:
        _reject("lower-bound receipt has an invalid top-level field set")
    if receipt["schema"] != RECEIPT_SCHEMA:
        _reject("lower-bound receipt has the wrong schema")
    body = receipt["body"]
    expected = {
        "hamiltonian_id", "problem_id", "certificate_id", "coefficient_field", "energy_scope",
        "status", "lower_bound", "checks", "rejection_reason", "claim_boundary", "authorities",
    }
    if type(body) is not dict or set(body) != expected:
        _reject("lower-bound receipt body has an invalid field set")
    if body["hamiltonian_id"] != hamiltonian["hamiltonian_id"]:
        _reject("lower-bound receipt is bound to a different Hamiltonian")
    if body["coefficient_field"] != hamiltonian["body"]["subject"]["coefficient_field"]:
        _reject("lower-bound receipt coefficient field does not match")
    validate_energy_scope(body["energy_scope"], hamiltonian)
    if (
        body["status"] != STATUS_CERTIFIED_LOWER
        or body["lower_bound"] is None
        or body["rejection_reason"] is not None
        or type(body["checks"]) is not dict
        or set(body["checks"]) != set(RECEIPT_CHECKS)
        or not all(value is True for value in body["checks"].values())
    ):
        _reject("ground-energy bracket requires a fully replayed certified lower bound")
    if body["claim_boundary"] != RECEIPT_CLAIM_BOUNDARY:
        _reject("lower-bound receipt claim boundary is invalid")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("lower-bound receipt cannot carry authority")
    if receipt["receipt_id"] != RECEIPT_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("lower-bound receipt identity does not match its body")
    return _parse(body["lower_bound"], _field(hamiltonian), "bracket lower bound")


def bracket_status(lower: object, upper: object, upper_grade: str) -> str:
    """Decide the bracket status from two exact values and the upper grade.

    A certified upper value below a certified lower bound is mathematically
    impossible; it is an implementation contradiction and raises.  An
    estimate below the certified lower bound is ``INCONSISTENT_EVIDENCE``: the
    estimate, not the bound, is refuted.
    """
    if upper_grade == GRADE_CERTIFIED:
        if upper < lower:
            raise SDPGroundEnergyContradiction(
                "certified upper value %s lies below certified lower bound %s"
                % (upper, lower))
        return STATUS_BRACKET
    if upper_grade != GRADE_ESTIMATE:
        _reject("unknown variational upper grade")
    if upper < lower:
        return STATUS_INCONSISTENT
    return STATUS_LOWER_WITH_ESTIMATE


def build_ground_energy_bracket(
    hamiltonian: dict[str, object],
    problem: object,
    certificate: object,
    upper_evidence: object,
) -> dict[str, object]:
    """Join a freshly replayed lower bound with graded upper evidence in one scope."""
    PH.validate_hamiltonian(hamiltonian)
    lower_receipt = verify_energy_lower_bound(hamiltonian, problem, certificate)
    if lower_receipt["body"]["status"] != STATUS_CERTIFIED_LOWER:
        _reject("ground-energy bracket lower bound was rejected: "
                + str(lower_receipt["body"]["rejection_reason"]))
    lower = PH.parse_scalar(lower_receipt["body"]["lower_bound"], _field(hamiltonian))
    upper, upper_grade, upper_scope = _validate_upper(upper_evidence, hamiltonian)
    if upper_scope != lower_receipt["body"]["energy_scope"]:
        _reject("ground-energy bracket requires lower and upper evidence in the same scope")
    status = bracket_status(lower, upper, upper_grade)
    body = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "coefficient_field": _copy(hamiltonian["body"]["subject"]["coefficient_field"]),
        "energy_scope": _copy(lower_receipt["body"]["energy_scope"]),
        "lower_receipt_id": lower_receipt["receipt_id"],
        "upper_evidence_id": upper_evidence["upper_evidence_id"],
        "status": status,
        "lower_bound": _json(lower),
        "upper_value": _json(upper),
        "width": _json(upper - lower),
        "upper_grade": upper_grade,
        "claim_boundary": dict(BRACKET_CLAIM_BOUNDARY),
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": BRACKET_SCHEMA,
        "bracket_id": BRACKET_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }
