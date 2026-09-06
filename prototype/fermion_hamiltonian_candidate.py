"""Exact finite spinless-fermion Hamiltonians and their Jordan--Wigner Pauli representation.

This module is authority-free.  It supplies one canonical presentation of a
finite fermionic operator in the CAR algebra and its exact, lossless
Jordan--Wigner image as an ``exact-pauli-hamiltonian@v2-candidate`` subject,
so the SDP/SOHS lane can bound fermionic ground energies without any change to
its Pauli algebra.

Jordan--Wigner convention (``jordan-wigner-z-string@v1``).  Modes are the
ordered ``mode_labels``; mode ``j`` is qubit ``j``.  With ``sigma^- = (X + iY)/2``
(``sigma^- |1> = |0>``) and ``sigma^+ = (X - iY)/2``, where the occupied state
``|1>`` is the ``Z = -1`` eigenstate,

    c_j       = Z_0 ... Z_{j-1} sigma^-_j,
    c_j^dag   = Z_0 ... Z_{j-1} sigma^+_j,
    n_j       = c_j^dag c_j = (I - Z_j) / 2.

Local proof of the canonical anticommutation relations.  ``sigma^+`` and
``sigma^-`` anticommute with ``Z`` on their own site and ``{sigma^-, sigma^+} =
I`` while ``(sigma^-)^2 = 0``.  For ``i < j`` the string of ``c_j`` contains
``Z_i``, which anticommutes with ``sigma^{+/-}_i``, while every other factor
commutes, so ``c_i c_j = -c_j c_i`` and ``c_i c_j^dag = -c_j^dag c_i``; for
``i = j`` the strings cancel and ``{c_j, c_j^dag} = {sigma^-, sigma^+} = I``,
``{c_j, c_j} = 2 (sigma^-)^2 = 0``.  The focused test additionally replays
these relations symbolically for small mode counts and cross-checks against an
independent occupation-number diagonalization with explicit CAR signs.  The
map is a lossless transformation of one finite operator; it introduces no
approximation and no external theorem supplies verifier authority.

The representation is identity-bearing on the mode order: the same fermionic
operator under a different mode order is a different Pauli subject.
"""

from __future__ import annotations

import copy
from fractions import Fraction
from typing import Iterable, Mapping, Sequence

import canonical_identity as CI
import exact_real_field_candidate as RF
import pauli_hamiltonian_candidate as PH


SCHEMA = "exact-fermion-hamiltonian@v1-candidate"
ALGEBRA_PROFILE = "spinless-fermion-car@v1-candidate"
ID_PREFIX = "exact-fermion-hamiltonian-sha256-"
REPRESENTATION_SCHEMA = "jordan-wigner-representation@v1-candidate"
REPRESENTATION_PREFIX = "jordan-wigner-representation-sha256-"
JW_CONVENTION = {
    "kind": "jordan-wigner-z-string@v1",
    "mode_to_qubit": "mode ordinal j is qubit j in the Hamiltonian site order",
    "occupied_z_eigenvalue": -1,
    "annihilation": "c_j = Z_0 ... Z_{j-1} (X_j + i Y_j) / 2",
    "creation": "c_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2",
    "number": "n_j = (I - Z_j) / 2",
}
OPERATOR_KINDS = ("dag", "ann")
CHECKS = {
    "finite_fock_space": True,
    "coefficients_exact_in_declared_real_field": True,
    "monomials_canonical_and_combined": True,
    "hermitian_after_jordan_wigner": True,
}
_FALSE_AUTHORITIES = dict(PH._FALSE_AUTHORITIES)


class FermionHamiltonianRejected(ValueError):
    """The candidate is not an exact finite Hermitian fermionic operator presentation."""


def _reject(message: str) -> None:
    raise FermionHamiltonianRejected(message)


def _field(declaration: object) -> RF.RealQuadraticTower:
    try:
        return PH.coefficient_field(declaration)
    except PH.PauliHamiltonianRejected as exc:
        raise FermionHamiltonianRejected(str(exc)) from exc


def _complex(value: object, field: RF.RealQuadraticTower, label: str) -> tuple[RF.Scalar, RF.Scalar]:
    """Coerce a complex coefficient: a real exact input or ``{"real": ..., "imaginary": ...}``."""
    try:
        if type(value) is dict and set(value) == {"real", "imaginary"}:
            return (field.coerce(value["real"], label + " real part"),
                    field.coerce(value["imaginary"], label + " imaginary part"))
        if isinstance(value, (tuple, list)) and len(value) == 2 and not (
                type(value) is list and all(isinstance(v, int) for v in value) and False):
            return (field.coerce(value[0], label + " real part"),
                    field.coerce(value[1], label + " imaginary part"))
        return field.coerce(value, label), field.zero()
    except RF.ExactRealFieldRejected as exc:
        raise FermionHamiltonianRejected(str(exc)) from exc


def _complex_json(value: tuple[RF.Scalar, RF.Scalar]) -> dict[str, object]:
    return {"real": value[0].to_json(), "imaginary": value[1].to_json()}


def _parse_complex(value: object, field: RF.RealQuadraticTower, label: str) -> tuple[RF.Scalar, RF.Scalar]:
    if type(value) is not dict or set(value) != {"real", "imaginary"}:
        _reject(label + " must have exactly real and imaginary parts")
    try:
        return field.parse(value["real"], label + " real"), field.parse(value["imaginary"], label + " imaginary")
    except RF.ExactRealFieldRejected as exc:
        raise FermionHamiltonianRejected(str(exc)) from exc


# ---------------------------------------------------------------------------
# Jordan--Wigner images as complex Pauli sums
# ---------------------------------------------------------------------------

def _ladder(mode: int, mode_count: int, field: RF.RealQuadraticTower, *, creation: bool) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    half = field.embed("1/2")
    string = {index: "Z" for index in range(mode)}
    x_word = PH.pauli_word(mode_count, {**string, mode: "X"})
    y_word = PH.pauli_word(mode_count, {**string, mode: "Y"})
    imaginary = -half if creation else half
    return {x_word: (half, field.zero()), y_word: (field.zero(), imaginary)}


def jordan_wigner_operator(
    monomial: Sequence[tuple[str, int]],
    mode_count: int,
    field: RF.RealQuadraticTower,
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """Exact Pauli sum of a product of ladder operators (left to right)."""
    result = {PH.pauli_word(mode_count, {}): (field.one(), field.zero())}
    for kind, mode in monomial:
        factor = _ladder(mode, mode_count, field, creation=(kind == "dag"))
        result = PH.pauli_sum_product(result, factor, field)
    return result


def _validate_monomial(monomial: object, mode_count: int, label: str) -> list[list[object]]:
    if type(monomial) is not list or not monomial:
        _reject(label + " monomial must be a nonempty list of [kind, mode] factors")
    canonical = []
    for factor in monomial:
        if type(factor) is not list or len(factor) != 2:
            _reject(label + " factor must be [kind, mode]")
        kind, mode = factor
        if kind not in OPERATOR_KINDS:
            _reject(label + " factor kind must be dag or ann")
        if type(mode) is not int or isinstance(mode, bool) or not 0 <= mode < mode_count:
            _reject(label + " factor mode is outside the finite mode set")
        canonical.append([kind, mode])
    return canonical


def _monomial_key(monomial: Sequence[Sequence[object]]) -> tuple:
    return tuple((kind, mode) for kind, mode in monomial)


def _normalize_terms(
    mode_count: int,
    terms: Iterable[tuple[object, Sequence[tuple[str, int]]]],
    field: RF.RealQuadraticTower,
) -> list[dict[str, object]]:
    combined: dict[tuple, tuple[RF.Scalar, RF.Scalar]] = {}
    for ordinal, row in enumerate(terms, start=1):
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            _reject("term %d must be [coefficient, monomial]" % ordinal)
        coefficient = _complex(row[0], field, "term %d coefficient" % ordinal)
        monomial = _validate_monomial(
            [list(factor) for factor in row[1]] if isinstance(row[1], (list, tuple)) else row[1],
            mode_count, "term %d" % ordinal)
        key = _monomial_key(monomial)
        real, imaginary = combined.get(key, (field.zero(), field.zero()))
        combined[key] = (real + coefficient[0], imaginary + coefficient[1])
    normalized = [
        {"coefficient": _complex_json(value), "monomial": [[kind, mode] for kind, mode in key]}
        for key, value in sorted(combined.items(), key=lambda item: (len(item[0]), item[0]))
        if value[0] or value[1]
    ]
    if not normalized:
        _reject("fermion Hamiltonian must contain at least one nonzero term")
    return normalized


# ---------------------------------------------------------------------------
# Term helpers
# ---------------------------------------------------------------------------

def hopping(source: int, target: int, amplitude: object) -> list[tuple[object, list[tuple[str, int]]]]:
    """``amplitude c_target^dag c_source + conj(amplitude) c_source^dag c_target``."""
    if source == target:
        _reject("hopping requires two distinct modes; use onsite for a density term")
    real, imaginary = amplitude if isinstance(amplitude, (tuple, list)) and len(amplitude) == 2 and not isinstance(amplitude, str) else (amplitude, 0)
    return [
        ((real, imaginary), [("dag", target), ("ann", source)]),
        ((real, _negate(imaginary)), [("dag", source), ("ann", target)]),
    ]


def _negate(value: object) -> object:
    if isinstance(value, RF.Scalar):
        return -value
    if isinstance(value, (int, Fraction)) and not isinstance(value, bool):
        return -value
    if isinstance(value, str):
        return "-" + value if not value.startswith("-") else value[1:]
    _reject("cannot negate an inexact amplitude component")


def onsite(mode: int, energy: object) -> list[tuple[object, list[tuple[str, int]]]]:
    """``energy n_mode``."""
    return [(energy, [("dag", mode), ("ann", mode)])]


def density_density(first: int, second: int, strength: object) -> list[tuple[object, list[tuple[str, int]]]]:
    """``strength n_first n_second``."""
    if first == second:
        _reject("density-density coupling requires two distinct modes")
    return [(strength, [("dag", first), ("ann", first), ("dag", second), ("ann", second)])]


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------

def make_fermion_hamiltonian(
    mode_labels: Sequence[str],
    terms: Iterable[tuple[object, Sequence[tuple[str, int]]]],
    *,
    family: str,
    geometry: Mapping[str, object],
    boundary: str,
    parameters: Mapping[str, object],
    provenance: str = "committed fermion constructor",
    coefficient_field: object = None,
    model_binding: object = None,
) -> dict[str, object]:
    labels = list(mode_labels)
    if (
        not labels
        or any(not isinstance(label, str) or not label for label in labels)
        or len(set(labels)) != len(labels)
    ):
        _reject("mode_labels must be nonempty, unique, nonempty strings")
    if not isinstance(family, str) or not family:
        _reject("model family must be a nonempty string")
    if boundary not in {"open", "periodic", "custom-finite"}:
        _reject("boundary must be open, periodic, or custom-finite")
    if type(geometry) is not dict:
        _reject("geometry must be an exact JSON object")
    if not isinstance(provenance, str) or not provenance:
        _reject("provenance must be a nonempty string")
    if coefficient_field is None:
        field = PH.RATIONAL_FIELD
    elif isinstance(coefficient_field, RF.RealQuadraticTower):
        field = coefficient_field
    else:
        field = _field(coefficient_field)
    try:
        normalized_parameters = {
            name: field.coerce(value, "parameter " + str(name)).to_json()
            for name, value in sorted(parameters.items())
        }
        PH.validate_model_binding(model_binding)
    except (RF.ExactRealFieldRejected, PH.PauliHamiltonianRejected) as exc:
        raise FermionHamiltonianRejected(str(exc)) from exc
    subject = {
        "algebra_profile": ALGEBRA_PROFILE,
        "coefficient_field": field.to_json(),
        "mode_labels": labels,
        "terms": _normalize_terms(len(labels), terms, field),
    }
    document = {
        "schema": SCHEMA,
        "hamiltonian_id": ID_PREFIX + CI.iterative_canonical_sha256(subject),
        "body": {
            "subject": subject,
            "model_profile": {
                "family": family,
                "operator_normalization": "car-ladder-operators",
                "geometry": dict(geometry),
                "boundary": boundary,
                "parameters": normalized_parameters,
            },
            "model_binding": None if model_binding is None else dict(model_binding),
            "provenance": provenance,
            "checks": dict(CHECKS),
            "authorities": dict(_FALSE_AUTHORITIES),
        },
    }
    validate_fermion_hamiltonian(document)
    return document


def fermion_pauli_sum(document: dict[str, object]) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """The exact Jordan--Wigner image of the presented operator as a complex Pauli sum."""
    subject = document["body"]["subject"]
    field = _field(subject["coefficient_field"])
    mode_count = len(subject["mode_labels"])
    total: dict[str, tuple[RF.Scalar, RF.Scalar]] = {}
    for term in subject["terms"]:
        coefficient = _parse_complex(term["coefficient"], field, "term coefficient")
        image = jordan_wigner_operator(
            [(kind, mode) for kind, mode in term["monomial"]], mode_count, field)
        scaled = {word: (coefficient[0] * real - coefficient[1] * imaginary,
                         coefficient[0] * imaginary + coefficient[1] * real)
                  for word, (real, imaginary) in image.items()}
        for word, (real, imaginary) in scaled.items():
            current_real, current_imaginary = total.get(word, (field.zero(), field.zero()))
            total[word] = (current_real + real, current_imaginary + imaginary)
    return {word: value for word, value in total.items() if value[0] or value[1]}


def validate_fermion_hamiltonian(document: object) -> None:
    if type(document) is not dict or set(document) != {"schema", "hamiltonian_id", "body"}:
        _reject("fermion Hamiltonian document has an invalid top-level field set")
    if document["schema"] != SCHEMA:
        _reject("fermion Hamiltonian document has the wrong schema")
    body = document["body"]
    if type(body) is not dict or set(body) != {
        "subject", "model_profile", "model_binding", "provenance", "checks", "authorities"
    }:
        _reject("fermion Hamiltonian body has an invalid field set")
    subject = body["subject"]
    if type(subject) is not dict or set(subject) != {
        "algebra_profile", "coefficient_field", "mode_labels", "terms"
    }:
        _reject("fermion Hamiltonian subject has an invalid field set")
    if subject["algebra_profile"] != ALGEBRA_PROFILE:
        _reject("fermion algebra profile is unsupported")
    field = _field(subject["coefficient_field"])
    if subject["coefficient_field"] != field.to_json():
        _reject("fermion coefficient field declaration is not canonical")
    labels = subject["mode_labels"]
    if (
        type(labels) is not list or not labels
        or any(not isinstance(label, str) or not label for label in labels)
        or len(set(labels)) != len(labels)
    ):
        _reject("fermion mode labels are invalid")
    terms = subject["terms"]
    if type(terms) is not list or not terms:
        _reject("fermion Hamiltonian terms must be a nonempty list")
    previous = None
    for ordinal, term in enumerate(terms, start=1):
        if type(term) is not dict or set(term) != {"coefficient", "monomial"}:
            _reject("fermion term %d has an invalid field set" % ordinal)
        coefficient = _parse_complex(term["coefficient"], field, "fermion term coefficient")
        if not coefficient[0] and not coefficient[1]:
            _reject("fermion terms cannot contain zero coefficients")
        if _complex_json(coefficient) != term["coefficient"]:
            _reject("fermion term %d coefficient is not canonical" % ordinal)
        monomial = _validate_monomial(term["monomial"], len(labels), "fermion term %d" % ordinal)
        key = (len(monomial), _monomial_key(monomial))
        if previous is not None and key <= previous:
            _reject("fermion terms must be strictly sorted and unique")
        previous = key
    expected_id = ID_PREFIX + CI.iterative_canonical_sha256(subject)
    if document["hamiltonian_id"] != expected_id:
        _reject("fermion Hamiltonian identity does not match its exact subject")
    if body["checks"] != CHECKS:
        _reject("fermion Hamiltonian checks are not the candidate-v1 closed set")
    model_profile = body["model_profile"]
    if type(model_profile) is not dict or set(model_profile) != {
        "family", "operator_normalization", "geometry", "boundary", "parameters"
    }:
        _reject("fermion model profile has an invalid field set")
    if not isinstance(model_profile["family"], str) or not model_profile["family"]:
        _reject("fermion model family must be named")
    if model_profile["operator_normalization"] != "car-ladder-operators":
        _reject("fermion operator normalization is unsupported")
    if type(model_profile["geometry"]) is not dict:
        _reject("fermion geometry must be an exact JSON object")
    if model_profile["boundary"] not in {"open", "periodic", "custom-finite"}:
        _reject("fermion boundary is unsupported")
    if type(model_profile["parameters"]) is not dict:
        _reject("fermion parameters must be an object")
    try:
        for name, value in model_profile["parameters"].items():
            if not isinstance(name, str) or not name:
                _reject("fermion parameter names must be nonempty strings")
            field.parse(value, "fermion parameter " + name)
        PH.validate_model_binding(body["model_binding"])
    except (RF.ExactRealFieldRejected, PH.PauliHamiltonianRejected) as exc:
        raise FermionHamiltonianRejected(str(exc)) from exc
    if not isinstance(body["provenance"], str) or not body["provenance"]:
        _reject("fermion provenance must be nonempty")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("fermion Hamiltonian candidate cannot carry authority")
    # Hermiticity is decided on the exact Jordan--Wigner image: every Pauli coefficient real.
    image = fermion_pauli_sum(document)
    if not image:
        _reject("fermion Hamiltonian is the zero operator after Jordan--Wigner")
    if any(imaginary for _, (_, imaginary) in image.items()):
        _reject("fermion Hamiltonian is not Hermitian: its Pauli image has imaginary coefficients")
    try:
        CI.canonical_bytes(document)
    except ValueError as exc:
        raise FermionHamiltonianRejected("fermion document is not exact canonical JSON: " + str(exc)) from exc


def jordan_wigner_hamiltonian(document: dict[str, object]) -> tuple[dict[str, object], dict[str, object]]:
    """Compile the exact Pauli Hamiltonian and its binding representation record.

    The Pauli subject reuses the mode labels as site labels in mode order, so
    the ``u1-number-sector`` scope of the SDP lane, ``N_hat = sum_j (I - Z_j)/2``,
    is exactly the fermion number ``sum_j c_j^dag c_j`` under this convention.
    """
    validate_fermion_hamiltonian(document)
    subject = document["body"]["subject"]
    field = _field(subject["coefficient_field"])
    image = fermion_pauli_sum(document)
    terms = [(real, word) for word, (real, _) in image.items()]
    profile = document["body"]["model_profile"]
    try:
        pauli = PH.make_hamiltonian(
            list(subject["mode_labels"]), terms,
            family="jordan-wigner:" + profile["family"],
            geometry={"kind": "jordan-wigner-image", "source_geometry": copy.deepcopy(profile["geometry"]),
                      "mode_order": list(subject["mode_labels"])},
            boundary=profile["boundary"],
            parameters={name: field.parse(value) for name, value in profile["parameters"].items()},
            provenance="exact Jordan--Wigner image of " + document["hamiltonian_id"],
            coefficient_field=field,
            model_binding=copy.deepcopy(document["body"]["model_binding"]),
        )
    except PH.PauliHamiltonianRejected as exc:
        raise FermionHamiltonianRejected("Jordan--Wigner image rejected: " + str(exc)) from exc
    body = {
        "fermion_hamiltonian_id": document["hamiltonian_id"],
        "pauli_hamiltonian_id": pauli["hamiltonian_id"],
        "coefficient_field": copy.deepcopy(subject["coefficient_field"]),
        "mode_labels": list(subject["mode_labels"]),
        "convention": dict(JW_CONVENTION),
        "lossless_transform": True,
        "number_operator_is_sector_number_operator": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    representation = {
        "schema": REPRESENTATION_SCHEMA,
        "representation_id": REPRESENTATION_PREFIX + CI.iterative_canonical_sha256(body),
        "body": body,
    }
    return pauli, representation


def replay_jordan_wigner(
    representation: object,
    fermion_document: dict[str, object],
    pauli_document: dict[str, object],
) -> None:
    """Independently recompile the Jordan--Wigner image and require exact identity agreement."""
    if type(representation) is not dict or set(representation) != {"schema", "representation_id", "body"}:
        _reject("Jordan--Wigner representation has an invalid top-level field set")
    if representation["schema"] != REPRESENTATION_SCHEMA:
        _reject("Jordan--Wigner representation has the wrong schema")
    body = representation["body"]
    expected = {"fermion_hamiltonian_id", "pauli_hamiltonian_id", "coefficient_field", "mode_labels",
                "convention", "lossless_transform", "number_operator_is_sector_number_operator", "authorities"}
    if type(body) is not dict or set(body) != expected:
        _reject("Jordan--Wigner representation body has an invalid field set")
    if body["convention"] != JW_CONVENTION:
        _reject("Jordan--Wigner convention is not the declared z-string convention")
    if body["lossless_transform"] is not True or body["number_operator_is_sector_number_operator"] is not True:
        _reject("Jordan--Wigner representation flags are invalid")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("Jordan--Wigner representation cannot carry authority")
    if representation["representation_id"] != REPRESENTATION_PREFIX + CI.iterative_canonical_sha256(body):
        _reject("Jordan--Wigner representation identity does not match its body")
    fresh_pauli, fresh_representation = jordan_wigner_hamiltonian(fermion_document)
    if fresh_representation["representation_id"] != representation["representation_id"]:
        _reject("Jordan--Wigner representation does not replay from the fermion Hamiltonian")
    try:
        PH.validate_hamiltonian(pauli_document)
    except PH.PauliHamiltonianRejected as exc:
        raise FermionHamiltonianRejected(str(exc)) from exc
    if pauli_document["hamiltonian_id"] != fresh_pauli["hamiltonian_id"] or pauli_document["body"]["subject"] != fresh_pauli["body"]["subject"]:
        _reject("Pauli Hamiltonian is not the Jordan--Wigner image of the fermion Hamiltonian")
    if body["fermion_hamiltonian_id"] != fermion_document["hamiltonian_id"]:
        _reject("Jordan--Wigner representation is bound to a different fermion Hamiltonian")


# ---------------------------------------------------------------------------
# Common constructors
# ---------------------------------------------------------------------------

def spinless_fermion_chain(
    mode_count: int,
    *,
    hopping_amplitude: object = 1,
    next_nearest_amplitude: object = 0,
    density_coupling: object = 0,
    onsite_energy: object = 0,
    boundary: str = "open",
    coefficient_field: object = None,
) -> dict[str, object]:
    """``-t sum (c_i^dag c_{i+1} + h.c.) - t' sum (c_i^dag c_{i+2} + h.c.) + V sum n_i n_{i+1} + eps sum n_i``."""
    if type(mode_count) is not int or mode_count < 2:
        _reject("fermion chain requires at least two modes")
    if boundary not in {"open", "periodic"}:
        _reject("fermion chain boundary must be open or periodic")
    if boundary == "periodic" and mode_count < 3:
        _reject("periodic fermion chain requires at least three modes so each bond occurs once")
    field = PH.RATIONAL_FIELD if coefficient_field is None else (
        coefficient_field if isinstance(coefficient_field, RF.RealQuadraticTower) else _field(coefficient_field))
    t = field.coerce(hopping_amplitude, "hopping amplitude")
    t2 = field.coerce(next_nearest_amplitude, "next-nearest amplitude")
    v = field.coerce(density_coupling, "density coupling")
    eps = field.coerce(onsite_energy, "onsite energy")
    terms = []
    pairs = range(mode_count - 1) if boundary == "open" else range(mode_count)
    for i in pairs:
        j = (i + 1) % mode_count
        if t:
            terms += hopping(i, j, -t)
        if v:
            terms += density_density(i, j, v)
    if t2:
        pairs2 = range(mode_count - 2) if boundary == "open" else (range(mode_count) if mode_count > 4 else [])
        if boundary == "periodic" and mode_count <= 4:
            _reject("periodic next-nearest hopping needs more than four modes so each pair occurs once")
        for i in pairs2:
            terms += hopping(i, (i + 2) % mode_count, -t2)
    if eps:
        for i in range(mode_count):
            terms += onsite(i, eps)
    if not terms:
        _reject("fermion chain has no nonzero terms")
    return make_fermion_hamiltonian(
        ["c%d" % i for i in range(mode_count)], terms, family="spinless-fermion-chain",
        geometry={"kind": "chain", "modes": mode_count}, boundary=boundary,
        parameters={"t": t, "t_next_nearest": t2, "V": v, "onsite_energy": eps},
        coefficient_field=field)


def spinless_fermion_graph(
    mode_labels: Sequence[str],
    hoppings: Sequence[tuple[int, int, object]],
    *,
    densities: Sequence[tuple[int, int, object]] = (),
    onsite_energies: Mapping[int, object] | None = None,
    family: str = "spinless-fermion-graph",
    geometry: Mapping[str, object] | None = None,
    boundary: str = "custom-finite",
    coefficient_field: object = None,
    model_binding: object = None,
) -> dict[str, object]:
    """Arbitrary finite hopping graph with complex amplitudes ``(real, imaginary)`` and densities."""
    terms = []
    for source, target, amplitude in hoppings:
        terms += hopping(source, target, amplitude)
    for first, second, strength in densities:
        terms += density_density(first, second, strength)
    for mode, energy in (onsite_energies or {}).items():
        terms += onsite(mode, energy)
    return make_fermion_hamiltonian(
        mode_labels, terms, family=family,
        geometry=dict(geometry or {"kind": "explicit-graph"}), boundary=boundary,
        parameters={}, coefficient_field=coefficient_field, model_binding=model_binding)
