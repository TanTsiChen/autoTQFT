"""Exact finite qubit-Pauli Hamiltonians for candidate realization evidence.

This module is deliberately authority-free.  It supplies one canonical finite-
Hamiltonian subject shared by variational and SDP calculations; it does not
claim a thermodynamic limit, a phase, a gap, or a theory/model correspondence.

All coefficients are exact elements of one declared ordered real field: ``QQ``
or a real quadratic tower (``exact_real_field_candidate``).  Floating-point
model parameters are rejected instead of being silently promoted to exact
scientific inputs.

Identity semantics (v2).  ``hamiltonian_id`` hashes the exact subject: algebra
profile, coefficient field, the ordered site-label list, and the canonical
combined term list.  Site labels are identity-bearing coordinates: the same
operator on a relabelled or reordered site set is a different subject.  The
energy scope is NOT part of the operator; it is declared by each piece of
evidence (see ``sdp_ground_energy_candidate``).  Model family, geometry,
boundary, parameters, provenance, and the optional ``model_binding`` to a
``lattice_numerics`` model snapshot are annotations outside the identity.

Relation to the structural-analysis Pauli IR.  ``pauli_word`` strings over
``I``, ``X``, ``Y``, ``Z`` and ``x_sites``/``z_sites`` supports are in exact
bijection (``X`` = x only, ``Z`` = z only, ``Y`` = both); a converter is a
lossless transformation once that lane's Hermitian phase convention is bound.
"""

from __future__ import annotations

from fractions import Fraction
import re
from typing import Iterable, Mapping, Sequence

import canonical_identity as CI
import exact_real_field_candidate as RF


SCHEMA = "exact-pauli-hamiltonian@v2-candidate"
ALGEBRA_PROFILE = "qubit-pauli@v1-candidate"
ID_PREFIX = "exact-pauli-hamiltonian-sha256-"

CHECKS = {
    "finite_hilbert_space": True,
    "coefficients_exact_in_declared_real_field": True,
    "terms_canonical_and_combined": True,
    "hamiltonian_hermitian": True,
}
MODEL_BINDING_SOURCE_KINDS = ("builtin", "repository", "external")

_PAULIS = frozenset("IXYZ")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_IDENTIFIER = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
_REPOSITORY_URI = re.compile(
    r"^repo://[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$")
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


class PauliHamiltonianRejected(ValueError):
    """The candidate Hamiltonian is not an exact finite Pauli operator."""


def _reject(message: str) -> None:
    raise PauliHamiltonianRejected(message)


# ---------------------------------------------------------------------------
# Exact scalars
# ---------------------------------------------------------------------------

RATIONAL_FIELD = RF.rational_field()


def coefficient_field(declaration: object) -> RF.RealQuadraticTower:
    """Parse a coefficient-field declaration, converting typed field errors."""
    try:
        return RF.RealQuadraticTower.from_json(declaration)
    except RF.ExactRealFieldRejected as exc:
        raise PauliHamiltonianRejected("coefficient field: " + str(exc)) from exc


def as_scalar(value: object, field: RF.RealQuadraticTower, label: str = "scalar") -> RF.Scalar:
    """Coerce an exact input (element, rational, rational string, or element JSON)."""
    try:
        return field.coerce(value, label)
    except RF.ExactRealFieldRejected as exc:
        raise PauliHamiltonianRejected(str(exc)) from exc


def parse_scalar(value: object, field: RF.RealQuadraticTower, label: str = "scalar") -> RF.Scalar:
    """Parse the canonical JSON of one element at the field's full depth."""
    try:
        return field.parse(value, label)
    except RF.ExactRealFieldRejected as exc:
        raise PauliHamiltonianRejected(str(exc)) from exc


def scalar_json(value: RF.Scalar) -> object:
    return value.to_json()


def as_fraction(value: object, label: str = "rational") -> Fraction:
    """Parse an exact rational without accepting a binary floating-point value."""
    return as_scalar(value, RATIONAL_FIELD, label).as_rational()


def rational_json(value: object) -> dict[str, int]:
    number = as_fraction(value)
    return {"numerator": number.numerator, "denominator": number.denominator}


def parse_rational(value: object, label: str = "rational") -> Fraction:
    return parse_scalar(value, RATIONAL_FIELD, label).as_rational()


def exact_canonical_bytes(document: object, label: str) -> bytes:
    """Canonical exact-JSON bytes, or a typed rejection for inexact content.

    Annotations such as ``geometry`` are outside the identity but still must
    be exact JSON; a floating-point value anywhere in a document is a typed
    contract violation, not an untyped serializer error.
    """
    try:
        return CI.canonical_bytes(document)
    except ValueError as exc:
        raise PauliHamiltonianRejected(
            label + " is not exact canonical JSON: " + str(exc)) from exc


def pauli_word(site_count: int, operators: Mapping[int, str]) -> str:
    if type(site_count) is not int or site_count < 1:
        _reject("site_count must be a positive integer")
    word = ["I"] * site_count
    for site, operator in operators.items():
        if type(site) is not int or not 0 <= site < site_count:
            _reject("Pauli operator site is outside the finite Hilbert space")
        if operator not in _PAULIS:
            _reject("Pauli operator must be one of I, X, Y, Z")
        if word[site] != "I" and operator != "I":
            _reject("one Pauli word cannot assign two operators to one site")
        word[site] = operator
    return "".join(word)


_LOCAL_PRODUCTS = {
    ("I", "I"): (1, 0, "I"),
    ("I", "X"): (1, 0, "X"),
    ("I", "Y"): (1, 0, "Y"),
    ("I", "Z"): (1, 0, "Z"),
    ("X", "I"): (1, 0, "X"),
    ("Y", "I"): (1, 0, "Y"),
    ("Z", "I"): (1, 0, "Z"),
    ("X", "X"): (1, 0, "I"),
    ("Y", "Y"): (1, 0, "I"),
    ("Z", "Z"): (1, 0, "I"),
    ("X", "Y"): (0, 1, "Z"),
    ("Y", "X"): (0, -1, "Z"),
    ("Y", "Z"): (0, 1, "X"),
    ("Z", "Y"): (0, -1, "X"),
    ("Z", "X"): (0, 1, "Y"),
    ("X", "Z"): (0, -1, "Y"),
}


def multiply_pauli_words(left: str, right: str) -> tuple[tuple[int, int], str]:
    """Return ``((real, imaginary), word)`` for the exact Pauli product."""
    if (
        not isinstance(left, str)
        or not isinstance(right, str)
        or len(left) != len(right)
        or not left
        or any(symbol not in _PAULIS for symbol in left + right)
    ):
        _reject("Pauli multiplication requires equal-length nonempty Pauli words")
    phase = (1, 0)
    output = []
    for first, second in zip(left, right, strict=True):
        local_real, local_imaginary, symbol = _LOCAL_PRODUCTS[(first, second)]
        real, imaginary = phase
        phase = (
            real * local_real - imaginary * local_imaginary,
            real * local_imaginary + imaginary * local_real,
        )
        output.append(symbol)
    return phase, "".join(output)


def pauli_sum_product(
    left: Mapping[str, tuple[RF.Scalar, RF.Scalar]],
    right: Mapping[str, tuple[RF.Scalar, RF.Scalar]],
    field: RF.RealQuadraticTower,
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """Exact product of two Pauli sums with complex coefficients ``(real, imaginary)``."""
    return _pauli_sum_multiply(left, right, field, commutator=False)


def _pauli_sum_multiply(left, right, field, *, commutator):
    # Check every coefficient field before exploiting zero quadratures. A
    # vanishing component must not conceal an incompatible input field.
    left = [(word, field.embed(real), field.embed(imaginary))
            for word, (real, imaginary) in left.items()]
    right = [(word, field.embed(real), field.embed(imaginary))
             for word, (real, imaginary) in right.items()]
    zero = field.zero()
    result: dict[str, tuple[RF.Scalar, RF.Scalar]] = {}
    for left_word, left_real, left_imaginary in left:
        for right_word, right_real, right_imaginary in right:
            (phase_real, phase_imaginary), word = multiply_pauli_words(left_word, right_word)
            # For Pauli words the reverse product differs only by the sign
            # of its imaginary phase. Commuting pairs cancel exactly before
            # any algebraic coefficient multiplication.
            if commutator and not phase_imaginary:
                continue
            real = left_real * right_real if left_real and right_real else zero
            if left_imaginary and right_imaginary:
                real = real - left_imaginary * right_imaginary
            imaginary = left_real * right_imaginary if left_real and right_imaginary else zero
            if left_imaginary and right_real:
                imaginary = imaginary + left_imaginary * right_real
            if phase_imaginary:
                real, imaginary = (-imaginary, real) if phase_imaginary == 1 else (imaginary, -real)
            elif phase_real == -1:
                real, imaginary = -real, -imaginary
            if commutator:
                real, imaginary = real * 2, imaginary * 2
            current = result.get(word)
            result[word] = ((current[0] + real, current[1] + imaginary)
                            if current is not None else (real, imaginary))
    return {word: value for word, value in result.items() if value[0] or value[1]}


def pauli_sum_commutator(
    left: Mapping[str, tuple[RF.Scalar, RF.Scalar]],
    right: Mapping[str, tuple[RF.Scalar, RF.Scalar]],
    field: RF.RealQuadraticTower,
) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    return _pauli_sum_multiply(left, right, field, commutator=True)


def hamiltonian_pauli_sum(document: dict[str, object]) -> dict[str, tuple[RF.Scalar, RF.Scalar]]:
    """The Hamiltonian as a complex-coefficient Pauli sum (imaginary parts zero)."""
    field = hamiltonian_field(document)
    return {
        term["pauli_word"]: (parse_scalar(term["coefficient"], field), field.zero())
        for term in document["body"]["subject"]["terms"]
    }


def _normalize_terms(
    site_count: int,
    terms: Iterable[tuple[object, str]],
    field: RF.RealQuadraticTower,
) -> list[dict[str, object]]:
    combined: dict[str, RF.Scalar] = {}
    for ordinal, row in enumerate(terms, start=1):
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            _reject("term %d must be [coefficient, Pauli word]" % ordinal)
        coefficient = as_scalar(row[0], field, "term %d coefficient" % ordinal)
        word = row[1]
        if (
            not isinstance(word, str)
            or len(word) != site_count
            or any(symbol not in _PAULIS for symbol in word)
        ):
            _reject("term %d has an invalid Pauli word" % ordinal)
        combined[word] = combined.get(word, field.zero()) + coefficient
    normalized = [
        {"coefficient": scalar_json(coefficient), "pauli_word": word}
        for word, coefficient in sorted(combined.items())
        if coefficient
    ]
    if not normalized:
        _reject("Hamiltonian must contain at least one nonzero term")
    return normalized


def validate_model_binding(binding: object) -> None:
    """Validate the optional annotation binding a Hamiltonian to a lattice_numerics model.

    The binding mirrors the ``model_source`` block of the ``lattice_numerics`` run
    configuration: source kind, stable model identifier or repository URI, the
    exact model snapshot bundle hash, and the exact model parameters used to
    resolve the terms.  It is provenance outside the operator identity and
    never records an absolute path, user, or host.
    """
    if binding is None:
        return
    expected = {"source_kind", "model_id", "source_uri", "model_snapshot_sha256", "model_parameters"}
    if type(binding) is not dict or set(binding) != expected:
        _reject("model binding has an invalid field set")
    kind = binding["source_kind"]
    if kind not in MODEL_BINDING_SOURCE_KINDS:
        _reject("model binding source kind is unsupported")
    model_id, uri, digest = binding["model_id"], binding["source_uri"], binding["model_snapshot_sha256"]
    if model_id is not None and (not isinstance(model_id, str) or not _IDENTIFIER.fullmatch(model_id)):
        _reject("model binding model_id must be a lattice_numerics identifier")
    if uri is not None and (not isinstance(uri, str) or not _REPOSITORY_URI.fullmatch(uri)):
        _reject("model binding source_uri must be a normalized repo:// URI")
    if kind == "builtin" and (model_id is None or uri is not None):
        _reject("a builtin model binding names a model_id and no source_uri")
    if kind == "repository" and uri is None:
        _reject("a repository model binding names a source_uri")
    if kind == "external" and uri is not None:
        _reject("an external model binding never records a source URI or path")
    if digest is not None and (not isinstance(digest, str) or not _SHA256.fullmatch(digest)):
        _reject("model binding snapshot hash must be 64 lowercase hex characters")
    parameters = binding["model_parameters"]
    if type(parameters) is not dict:
        _reject("model binding parameters must be an object")
    for name, value in parameters.items():
        if not isinstance(name, str) or not name:
            _reject("model binding parameter names must be nonempty strings")
        _validate_binding_parameter(value, "model binding parameter " + name)


def _validate_binding_parameter(value: object, label: str) -> None:
    """One exact JSON parameter: an integer, a string, or a canonical field element JSON."""
    if isinstance(value, (bool, float)):
        _reject(label + " must be exact")
    if isinstance(value, (int, str)):
        return
    _binding_element_depth(value, label)


def _binding_element_depth(value: object, label: str) -> int:
    """Depth of a canonical element JSON (rational, or nested ``{a, b}`` of equal depth); rejects anything else."""
    if type(value) is dict and set(value) == {"numerator", "denominator"}:
        parse_rational(value, label)
        return 0
    if type(value) is dict and set(value) == {"a", "b"}:
        depth_a = _binding_element_depth(value["a"], label + ".a")
        depth_b = _binding_element_depth(value["b"], label + ".b")
        if depth_a != depth_b:
            _reject(label + " has tower parts of unequal depth")
        return depth_a + 1
    _reject(label + " must be an exact scalar or string")


def make_hamiltonian(
    site_labels: Sequence[str],
    terms: Iterable[tuple[object, str]],
    *,
    family: str,
    geometry: Mapping[str, object],
    boundary: str,
    parameters: Mapping[str, object],
    provenance: str = "committed common-model constructor",
    coefficient_field: object = None,
    model_binding: object = None,
) -> dict[str, object]:
    labels = list(site_labels)
    if (
        not labels
        or any(not isinstance(label, str) or not label for label in labels)
        or len(set(labels)) != len(labels)
    ):
        _reject("site_labels must be nonempty, unique, nonempty strings")
    if not isinstance(family, str) or not family:
        _reject("model family must be a nonempty string")
    if boundary not in {"open", "periodic", "custom-finite"}:
        _reject("boundary must be open, periodic, or custom-finite")
    if type(geometry) is not dict:
        _reject("geometry must be an exact JSON object")
    if not isinstance(provenance, str) or not provenance:
        _reject("provenance must be a nonempty string")
    if coefficient_field is None:
        field = RATIONAL_FIELD
    elif isinstance(coefficient_field, RF.RealQuadraticTower):
        field = coefficient_field
    else:
        field = globals()["coefficient_field"](coefficient_field)
    normalized_parameters = {
        name: scalar_json(as_scalar(value, field, "parameter " + str(name)))
        for name, value in sorted(parameters.items())
    }
    validate_model_binding(model_binding)
    subject = {
        "algebra_profile": ALGEBRA_PROFILE,
        "coefficient_field": field.to_json(),
        "site_labels": labels,
        "terms": _normalize_terms(len(labels), terms, field),
    }
    document = {
        "schema": SCHEMA,
        "hamiltonian_id": ID_PREFIX + CI.iterative_canonical_sha256(subject),
        "body": {
            "subject": subject,
            "model_profile": {
                "family": family,
                "operator_normalization": "pauli-not-spin",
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
    validate_hamiltonian(document)
    return document


def hamiltonian_field(document: dict[str, object]) -> RF.RealQuadraticTower:
    try:
        return coefficient_field(document["body"]["subject"]["coefficient_field"])
    except (KeyError, TypeError):
        _reject("Hamiltonian document lacks a coefficient field declaration")


def validate_hamiltonian(document: object) -> None:
    if type(document) is not dict or set(document) != {"schema", "hamiltonian_id", "body"}:
        _reject("Hamiltonian document has an invalid top-level field set")
    if document["schema"] != SCHEMA:
        _reject("Hamiltonian document has the wrong schema")
    body = document["body"]
    if type(body) is not dict or set(body) != {
        "subject", "model_profile", "model_binding", "provenance", "checks", "authorities"
    }:
        _reject("Hamiltonian body has an invalid field set")
    subject = body["subject"]
    if type(subject) is not dict or set(subject) != {
        "algebra_profile", "coefficient_field", "site_labels", "terms"
    }:
        _reject("Hamiltonian subject has an invalid field set")
    if subject["algebra_profile"] != ALGEBRA_PROFILE:
        _reject("Hamiltonian algebra profile is unsupported")
    field = coefficient_field(subject["coefficient_field"])
    if subject["coefficient_field"] != field.to_json():
        _reject("Hamiltonian coefficient field declaration is not canonical")
    labels = subject["site_labels"]
    if (
        type(labels) is not list
        or not labels
        or any(not isinstance(label, str) or not label for label in labels)
        or len(set(labels)) != len(labels)
    ):
        _reject("Hamiltonian site labels are invalid")
    terms = subject["terms"]
    if type(terms) is not list or not terms:
        _reject("Hamiltonian terms must be a nonempty list")
    previous = None
    for ordinal, term in enumerate(terms, start=1):
        if type(term) is not dict or set(term) != {"coefficient", "pauli_word"}:
            _reject("Hamiltonian term %d has an invalid field set" % ordinal)
        coefficient = parse_scalar(term["coefficient"], field, "Hamiltonian term coefficient")
        if not coefficient:
            _reject("Hamiltonian terms cannot contain zero coefficients")
        if scalar_json(coefficient) != term["coefficient"]:
            _reject("Hamiltonian term %d coefficient is not canonical" % ordinal)
        word = term["pauli_word"]
        if (
            not isinstance(word, str)
            or len(word) != len(labels)
            or any(symbol not in _PAULIS for symbol in word)
        ):
            _reject("Hamiltonian term %d has an invalid Pauli word" % ordinal)
        if previous is not None and word <= previous:
            _reject("Hamiltonian terms must be strictly sorted and unique")
        previous = word
    expected_id = ID_PREFIX + CI.iterative_canonical_sha256(subject)
    if document["hamiltonian_id"] != expected_id:
        _reject("Hamiltonian identity does not match its exact subject")
    if body["checks"] != CHECKS:
        _reject("Hamiltonian checks are not the candidate-v2 closed set")
    model_profile = body["model_profile"]
    if type(model_profile) is not dict or set(model_profile) != {
        "family", "operator_normalization", "geometry", "boundary", "parameters"
    }:
        _reject("Hamiltonian model profile has an invalid field set")
    if not isinstance(model_profile["family"], str) or not model_profile["family"]:
        _reject("Hamiltonian model family must be named")
    if model_profile["operator_normalization"] != "pauli-not-spin":
        _reject("Hamiltonian operator normalization is unsupported")
    if type(model_profile["geometry"]) is not dict:
        _reject("Hamiltonian geometry must be an exact JSON object")
    if model_profile["boundary"] not in {"open", "periodic", "custom-finite"}:
        _reject("Hamiltonian boundary is unsupported")
    if type(model_profile["parameters"]) is not dict:
        _reject("Hamiltonian parameters must be an object")
    for name, value in model_profile["parameters"].items():
        if not isinstance(name, str) or not name:
            _reject("Hamiltonian parameter names must be nonempty strings")
        parse_scalar(value, field, "Hamiltonian parameter " + name)
    validate_model_binding(body["model_binding"])
    if not isinstance(body["provenance"], str) or not body["provenance"]:
        _reject("Hamiltonian provenance must be nonempty")
    if body["authorities"] != _FALSE_AUTHORITIES:
        _reject("Hamiltonian candidate cannot carry authority")
    exact_canonical_bytes(document, "Hamiltonian document")


def profile_support(profile: str) -> dict[str, object]:
    if profile == ALGEBRA_PROFILE:
        return {
            "profile": profile,
            "status": "SUPPORTED",
            "reason": "exact finite qubit Pauli algebra",
        }
    reasons = {
        "qudit@v2": "qudit generator and projector algebra is not implemented",
        "fermion@v1": "CAR algebra and fermionic sectors are not implemented",
        "orbital@v1": "orbital/FQH pseudopotential algebra is not implemented",
    }
    return {
        "profile": profile,
        "status": "UNSUPPORTED_PROFILE",
        "reason": reasons.get(profile, "no registered SDP algebra adapter"),
    }


def _chain_edges(site_count: int, boundary: str, distance: int = 1) -> list[tuple[int, int]]:
    if type(site_count) is not int or site_count < distance + 1:
        _reject("chain is too short for the requested interaction distance")
    if boundary == "open":
        return [(site, site + distance) for site in range(site_count - distance)]
    if boundary != "periodic":
        _reject("chain boundary must be open or periodic")
    if site_count <= 2 * distance:
        _reject("periodic chain is too short to define each undirected bond once")
    seen = set()
    edges = []
    for site in range(site_count):
        edge = tuple(sorted((site, (site + distance) % site_count)))
        if edge not in seen:
            seen.add(edge)
            edges.append(edge)
    return edges


def _chain_geometry(site_count: int) -> dict[str, object]:
    return {"kind": "chain", "site_count": site_count}


def heisenberg_chain(
    site_count: int,
    *,
    coupling: object = 1,
    boundary: str = "open",
) -> dict[str, object]:
    edges = _chain_edges(site_count, boundary)
    terms = []
    for left, right in edges:
        for operator in "XYZ":
            terms.append((coupling, pauli_word(site_count, {left: operator, right: operator})))
    return make_hamiltonian(
        [str(site) for site in range(site_count)], terms,
        family="heisenberg-chain", geometry=_chain_geometry(site_count),
        boundary=boundary, parameters={"J": coupling})


def j1_j2_chain(
    site_count: int,
    *,
    j1: object = 1,
    j2: object = "1/2",
    boundary: str = "open",
) -> dict[str, object]:
    nearest = _chain_edges(site_count, boundary, 1)
    next_nearest = _chain_edges(site_count, boundary, 2)
    terms = []
    for coupling, edges in ((j1, nearest), (j2, next_nearest)):
        for left, right in edges:
            for operator in "XYZ":
                terms.append((coupling, pauli_word(site_count, {left: operator, right: operator})))
    return make_hamiltonian(
        [str(site) for site in range(site_count)], terms,
        family="j1-j2-heisenberg-chain", geometry=_chain_geometry(site_count),
        boundary=boundary, parameters={"J1": j1, "J2": j2})


def transverse_field_ising_chain(
    site_count: int,
    *,
    interaction: object = 1,
    field: object = 1,
    boundary: str = "open",
) -> dict[str, object]:
    terms = [
        (-as_fraction(interaction), pauli_word(site_count, {left: "Z", right: "Z"}))
        for left, right in _chain_edges(site_count, boundary)
    ]
    terms.extend(
        (-as_fraction(field), pauli_word(site_count, {site: "X"}))
        for site in range(site_count)
    )
    return make_hamiltonian(
        [str(site) for site in range(site_count)], terms,
        family="transverse-field-ising-chain", geometry=_chain_geometry(site_count),
        boundary=boundary, parameters={"J": interaction, "h": field})


def xy_chain(
    site_count: int,
    *,
    jx: object = 1,
    jy: object = 1,
    boundary: str = "open",
) -> dict[str, object]:
    terms = []
    for left, right in _chain_edges(site_count, boundary):
        terms.extend((
            (jx, pauli_word(site_count, {left: "X", right: "X"})),
            (jy, pauli_word(site_count, {left: "Y", right: "Y"})),
        ))
    return make_hamiltonian(
        [str(site) for site in range(site_count)], terms,
        family="xy-chain", geometry=_chain_geometry(site_count), boundary=boundary,
        parameters={"Jx": jx, "Jy": jy})


def xxz_chain(
    site_count: int,
    *,
    jxy: object = 1,
    jz: object = 1,
    boundary: str = "open",
) -> dict[str, object]:
    terms = []
    for left, right in _chain_edges(site_count, boundary):
        terms.extend((
            (jxy, pauli_word(site_count, {left: "X", right: "X"})),
            (jxy, pauli_word(site_count, {left: "Y", right: "Y"})),
            (jz, pauli_word(site_count, {left: "Z", right: "Z"})),
        ))
    return make_hamiltonian(
        [str(site) for site in range(site_count)], terms,
        family="xxz-chain", geometry=_chain_geometry(site_count), boundary=boundary,
        parameters={"Jxy": jxy, "Jz": jz})


def exchange_graph(
    site_labels: Sequence[str],
    edges: Sequence[Sequence[int]],
    *,
    jx: object,
    jy: object,
    jz: object,
    family: str = "anisotropic-exchange-graph",
    geometry: Mapping[str, object] | None = None,
    boundary: str = "custom-finite",
) -> dict[str, object]:
    """Construct an XX/YY/ZZ exchange model on any explicit finite graph."""
    labels = list(site_labels)
    normalized_edges = []
    for ordinal, edge in enumerate(edges, start=1):
        if (
            not isinstance(edge, (list, tuple))
            or len(edge) != 2
            or any(type(site) is not int for site in edge)
        ):
            _reject("exchange edge %d must contain two integer site indices" % ordinal)
        left, right = edge
        if left == right or not (0 <= left < len(labels) and 0 <= right < len(labels)):
            _reject("exchange edge %d is outside the finite graph" % ordinal)
        normalized_edges.append(tuple(sorted((left, right))))
    if not normalized_edges or len(set(normalized_edges)) != len(normalized_edges):
        _reject("exchange graph edges must be nonempty and unique")
    terms = []
    for left, right in sorted(normalized_edges):
        for operator, coupling in (("X", jx), ("Y", jy), ("Z", jz)):
            if as_fraction(coupling):
                terms.append((coupling, pauli_word(
                    len(labels), {left: operator, right: operator})))
    return make_hamiltonian(
        labels, terms, family=family,
        geometry=dict(geometry or {
            "kind": "explicit-finite-graph",
            "edge_count": len(normalized_edges),
        }),
        boundary=boundary, parameters={"Jx": jx, "Jy": jy, "Jz": jz})


def _square_edges(
    cells_x: int,
    cells_y: int,
    boundary: str,
) -> tuple[list[str], list[tuple[int, int]], list[tuple[int, int]]]:
    if (
        type(cells_x) is not int
        or type(cells_y) is not int
        or cells_x < 2
        or cells_y < 2
    ):
        _reject("square lattice dimensions must be integers at least two")
    if boundary not in {"open", "periodic"}:
        _reject("square lattice boundary must be open or periodic")
    if boundary == "periodic" and (cells_x < 3 or cells_y < 3):
        _reject("periodic square lattice needs at least 3 by 3 sites for unique bonds")
    labels = ["%d:%d" % (x, y) for y in range(cells_y) for x in range(cells_x)]
    index = {(x, y): y * cells_x + x for y in range(cells_y) for x in range(cells_x)}
    nearest = set()
    diagonal = set()
    for y in range(cells_y):
        for x in range(cells_x):
            for dx, dy, destination in (
                (1, 0, nearest), (0, 1, nearest),
                (1, 1, diagonal), (1, -1, diagonal),
            ):
                target_x, target_y = x + dx, y + dy
                if boundary == "periodic":
                    target_x %= cells_x
                    target_y %= cells_y
                elif not (0 <= target_x < cells_x and 0 <= target_y < cells_y):
                    continue
                destination.add(tuple(sorted((index[(x, y)], index[(target_x, target_y)]))))
    return labels, sorted(nearest), sorted(diagonal)


def heisenberg_square(
    cells_x: int,
    cells_y: int,
    *,
    coupling: object = 1,
    boundary: str = "open",
) -> dict[str, object]:
    labels, nearest, _ = _square_edges(cells_x, cells_y, boundary)
    return exchange_graph(
        labels, nearest, jx=coupling, jy=coupling, jz=coupling,
        family="heisenberg-square",
        geometry={"kind": "square-sites", "cells_x": cells_x, "cells_y": cells_y},
        boundary=boundary)


def j1_j2_square(
    cells_x: int,
    cells_y: int,
    *,
    j1: object = 1,
    j2: object = "1/2",
    boundary: str = "open",
) -> dict[str, object]:
    labels, nearest, diagonal = _square_edges(cells_x, cells_y, boundary)
    terms = []
    for coupling, edges in ((j1, nearest), (j2, diagonal)):
        for left, right in edges:
            for operator in "XYZ":
                terms.append((coupling, pauli_word(
                    len(labels), {left: operator, right: operator})))
    return make_hamiltonian(
        labels, terms, family="j1-j2-heisenberg-square",
        geometry={"kind": "square-sites", "cells_x": cells_x, "cells_y": cells_y},
        boundary=boundary, parameters={"J1": j1, "J2": j2})


def kitaev_honeycomb(
    cells_x: int,
    cells_y: int,
    *,
    jx: object = 1,
    jy: object = 1,
    jz: object = 1,
    boundary: str = "periodic",
) -> dict[str, object]:
    if (
        type(cells_x) is not int
        or type(cells_y) is not int
        or cells_x < 1
        or cells_y < 1
    ):
        _reject("honeycomb cell dimensions must be positive integers")
    if boundary not in {"open", "periodic"}:
        _reject("honeycomb boundary must be open or periodic")
    if boundary == "periodic" and (cells_x < 2 or cells_y < 2):
        _reject(
            "periodic honeycomb needs at least 2 by 2 cells; a single periodic "
            "cell row or column wraps x or y bonds onto z-bond pairs")
    labels = [
        "%s:%d:%d" % (sublattice, x, y)
        for y in range(cells_y)
        for x in range(cells_x)
        for sublattice in ("A", "B")
    ]
    index = {label: ordinal for ordinal, label in enumerate(labels)}

    def neighbour(x: int, y: int, dx: int, dy: int):
        target_x, target_y = x + dx, y + dy
        if boundary == "periodic":
            return target_x % cells_x, target_y % cells_y
        if 0 <= target_x < cells_x and 0 <= target_y < cells_y:
            return target_x, target_y
        return None

    terms = []
    bond_counts = {"x": 0, "y": 0, "z": 0}
    for y in range(cells_y):
        for x in range(cells_x):
            a = index["A:%d:%d" % (x, y)]
            z_target = index["B:%d:%d" % (x, y)]
            terms.append((-as_fraction(jz), pauli_word(len(labels), {a: "Z", z_target: "Z"})))
            bond_counts["z"] += 1
            for bond, operator, coupling, delta in (
                ("x", "X", jx, (-1, 0)),
                ("y", "Y", jy, (0, -1)),
            ):
                target_cell = neighbour(x, y, *delta)
                if target_cell is None:
                    continue
                target = index["B:%d:%d" % target_cell]
                terms.append((-as_fraction(coupling), pauli_word(
                    len(labels), {a: operator, target: operator})))
                bond_counts[bond] += 1
    return make_hamiltonian(
        labels, terms, family="kitaev-honeycomb",
        geometry={
            "kind": "honeycomb-brick-wall",
            "cells_x": cells_x,
            "cells_y": cells_y,
            "bond_counts": bond_counts,
        },
        boundary=boundary, parameters={"Jx": jx, "Jy": jy, "Jz": jz})


def toric_code(
    cells_x: int,
    cells_y: int,
    *,
    star_coupling: object = 1,
    plaquette_coupling: object = 1,
) -> dict[str, object]:
    if (
        type(cells_x) is not int
        or type(cells_y) is not int
        or cells_x < 2
        or cells_y < 2
    ):
        _reject("periodic toric code requires at least 2 by 2 cells")
    labels = [
        "%s:%d:%d" % (direction, x, y)
        for y in range(cells_y)
        for x in range(cells_x)
        for direction in ("h", "v")
    ]
    index = {label: ordinal for ordinal, label in enumerate(labels)}
    terms = []
    for y in range(cells_y):
        for x in range(cells_x):
            star_sites = (
                index["h:%d:%d" % (x, y)],
                index["h:%d:%d" % ((x - 1) % cells_x, y)],
                index["v:%d:%d" % (x, y)],
                index["v:%d:%d" % (x, (y - 1) % cells_y)],
            )
            plaquette_sites = (
                index["h:%d:%d" % (x, y)],
                index["h:%d:%d" % (x, (y + 1) % cells_y)],
                index["v:%d:%d" % (x, y)],
                index["v:%d:%d" % ((x + 1) % cells_x, y)],
            )
            terms.append((-as_fraction(star_coupling), pauli_word(
                len(labels), {site: "X" for site in star_sites})))
            terms.append((-as_fraction(plaquette_coupling), pauli_word(
                len(labels), {site: "Z" for site in plaquette_sites})))
    return make_hamiltonian(
        labels, terms, family="toric-code",
        geometry={"kind": "square-edge-qubits", "cells_x": cells_x, "cells_y": cells_y},
        boundary="periodic",
        parameters={"J_star": star_coupling, "J_plaquette": plaquette_coupling})


def cluster_chain(
    site_count: int,
    *,
    stabilizer_coupling: object = 1,
    transverse_field: object = 0,
    boundary: str = "open",
) -> dict[str, object]:
    if type(site_count) is not int or site_count < 3:
        _reject("cluster chain requires at least three sites")
    if boundary not in {"open", "periodic"}:
        _reject("cluster chain boundary must be open or periodic")
    centers = range(1, site_count - 1) if boundary == "open" else range(site_count)
    terms = []
    for center in centers:
        left = (center - 1) % site_count
        right = (center + 1) % site_count
        terms.append((-as_fraction(stabilizer_coupling), pauli_word(
            site_count, {left: "Z", center: "X", right: "Z"})))
    field = as_fraction(transverse_field)
    if field:
        terms.extend(
            (-field, pauli_word(site_count, {site: "X"}))
            for site in range(site_count)
        )
    return make_hamiltonian(
        [str(site) for site in range(site_count)], terms,
        family="cluster-chain", geometry=_chain_geometry(site_count),
        boundary=boundary,
        parameters={"J_cluster": stabilizer_coupling, "h": transverse_field})


def stabilizer_hamiltonian(
    site_labels: Sequence[str],
    generators: Sequence[str],
    *,
    weights: Sequence[object] | None = None,
    family: str = "commuting-stabilizer",
) -> dict[str, object]:
    labels = list(site_labels)
    if not generators:
        _reject("stabilizer Hamiltonian requires at least one generator")
    selected_weights = list(weights) if weights is not None else [1] * len(generators)
    if len(selected_weights) != len(generators):
        _reject("stabilizer weights and generators must have equal length")
    if len(set(generators)) != len(generators):
        _reject("stabilizer generators must be distinct; repeated generators would "
                "silently merge their weights")
    if any(set(generator) <= {"I"} for generator in generators):
        _reject("the identity word is not a stabilizer generator")
    for first in range(len(generators)):
        for second in range(first + 1, len(generators)):
            phase_ab, word_ab = multiply_pauli_words(generators[first], generators[second])
            phase_ba, word_ba = multiply_pauli_words(generators[second], generators[first])
            if word_ab != word_ba or phase_ab != phase_ba:
                _reject("stabilizer generators must commute pairwise")
    terms = [
        (-as_fraction(weight), generator)
        for weight, generator in zip(selected_weights, generators, strict=True)
    ]
    return make_hamiltonian(
        labels, terms, family=family,
        geometry={"kind": "explicit-stabilizer-support", "generator_count": len(generators)},
        boundary="custom-finite",
        parameters={
            "weight_%d" % ordinal: weight
            for ordinal, weight in enumerate(selected_weights)
        })


COMMON_MODEL_CONSTRUCTORS = {
    "heisenberg-chain": heisenberg_chain,
    "heisenberg-square": heisenberg_square,
    "j1-j2-chain": j1_j2_chain,
    "j1-j2-square": j1_j2_square,
    "transverse-field-ising": transverse_field_ising_chain,
    "xy": xy_chain,
    "xxz": xxz_chain,
    "kitaev-honeycomb": kitaev_honeycomb,
    "toric-code": toric_code,
    "cluster-stabilizer": cluster_chain,
}
