"""ADR 0034 proposal-only vertical slice for complete exact F data.

The slice keeps four scientific layers distinct:

* canonical physical bytes under one registered complete encoding;
* one complete, parent-bound associator matrix presentation;
* exact fusion-category validity replayed by two implementations; and
* semantic category identity, deliberately left unresolved until the
  applicable exact equivalence component is content-bound.

The local validator covers scalar and genuine-multiplicity presentations.  It
does not compute a solution-family exhaustion, a gauge quotient, novelty,
census, admission, migration, or product write.
"""

import functools
import json
import math
import os
import subprocess
import tempfile

import jsonschema

import atlas_n_primary_artifact as N_ARTIFACT
import atlas_subject_artifact_registry_v3 as ARTIFACT_CONTRACT
import canonical_identity as CI
import db_schema as DBS
import identity_domain_registry_artifact_v3 as IDENTITIES


ARTIFACT_PROFILE = "f_coordinates"
BLOB_SCHEMA = "atlas-f-coordinate-blob@v1-candidate"
LOGICAL_SCHEMA = "atlas-f-logical-coordinate-presentation@v1"
DECODING_SCHEMA = "atlas-f-artifact-decoding@v1-candidate"
PROPOSITION_SCHEMA = (
    "atlas-f-fusion-category-validity-proposition@v1-candidate")
REPLAY_SCHEMA = "atlas-f-exact-dual-replay@v1-candidate"

DENSE_ENCODING = "dense-all-admissible-associator-entries@v1"
STRICT_UNIT_ENCODING = (
    "complete-nonunit-plus-strict-unit-reconstruction@v1")
INDEXING_PROFILE = "multiplicity@v2"
FUSION_SPACE_BASIS = "positive-integer-indices-1-through-N_ab_c@v1"
SOURCE_PATH_ORDER = "e-label-then-alpha-then-beta@v1"
TARGET_PATH_ORDER = "f-label-then-gamma-then-delta@v1"
ASSOCIATOR_DIRECTION = (
    "alpha_abc_d:left-associated-to-right-associated@v1")
UNIT_RECONSTRUCTION = (
    "strict-skeletal-leftmost-unit-precedence-a-b-c@v1")
DUALITY_RIGIDITY = "simple-unit-pairing-and-nonzero-F-bubble@v1"
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
GAUGE_ACTION = "F_target=U_left*F_source*inverse(U_right)@v1"
# scientific-ref: ENO_algebraic_number_field_model@arxiv_math_0203060v11
VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
COORDINATE_ORDER = (
    "a-b-c-d-row-e-alpha-beta-column-f-gamma-delta@v1")
DENSE_OMISSION = "none-all-admissible-coordinates-explicit@v1"
STRICT_UNIT_OMISSION = (
    "only-strict-unit-coordinates-use-released-reconstruction@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
BLOB_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_f_coordinate_blob_v1_candidate.schema.json")
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_f_primary_artifact_driver.jl")

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "f-coordinate-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_LOGICAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-f-logical-coordinate-presentation@v1",
    "equivalence_ruleset":
        "exact-parent-bound-ordered-associator-presentation-equality@v1",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": "f-fusion-category-validity-proposition-body@v1",
    "equivalence_ruleset":
        "exact-parent-bound-f-presentation-validity-proof-body-equality@v1",
}

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITIES.load_registry(
    expected_semantic_sha256=IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ARTIFACT_REGISTRY, _ARTIFACT_REGISTRY_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_F_BINDING = ARTIFACT_CONTRACT.f_binding(_ARTIFACT_REGISTRY)
if (
        _F_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
        _F_BINDING["logical_presentation_identity_profile"] !=
            _LOGICAL_PROFILE or
        _F_BINDING["validity_proposition_identity_profile"] !=
            _PROPOSITION_PROFILE or
        _F_BINDING["encoding_profiles"] != [
            STRICT_UNIT_ENCODING, DENSE_ENCODING] or
        _F_BINDING["indexing_profile"] != INDEXING_PROFILE or
        _F_BINDING["fusion_space_basis_profile"] != FUSION_SPACE_BASIS or
        _F_BINDING["source_path_order"] != SOURCE_PATH_ORDER or
        _F_BINDING["target_path_order"] != TARGET_PATH_ORDER or
        _F_BINDING["associator_direction"] != ASSOCIATOR_DIRECTION or
        _F_BINDING["unit_reconstruction"] != UNIT_RECONSTRUCTION or
        _F_BINDING["duality_rigidity_convention"] != DUALITY_RIGIDITY or
        _F_BINDING["gauge_action"] != GAUGE_ACTION or
        _F_BINDING["value_language"] != VALUE_LANGUAGE or
        _F_BINDING["coordinate_order"] != COORDINATE_ORDER):
    raise RuntimeError("F implementation differs from its bound artifact contract")
_PROFILE_ENTRIES = {
    profile["identity_profile"]: IDENTITIES.resolve_profile(
        _IDENTITY_REGISTRY, **profile,
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    for profile in (_BLOB_PROFILE, _LOGICAL_PROFILE, _PROPOSITION_PROFILE)
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


@functools.lru_cache(maxsize=1)
def _load_blob_schema():
    with open(BLOB_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _mint(profile, payload):
    entry = _PROFILE_ENTRIES[profile["identity_profile"]]
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_identity(profile, identity):
    entry = _PROFILE_ENTRIES[profile["identity_profile"]]
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("F artifact identity differs from its bound profile")
    return identity


def _validate_algnum(value):
    if not isinstance(value, dict):
        raise ValueError("F coordinate is not an exact algebraic-value object")
    fields = set(value)
    if fields == {"rat"}:
        pair = value["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(item) for item in pair) or
                pair[1] <= 0 or math.gcd(abs(pair[0]), pair[1]) != 1):
            raise ValueError("F coordinate is not a reduced exact rational")
        return value
    if fields != {"coeffs", "root_order", "root_index"}:
        raise ValueError("F coordinate uses an unsupported exact field set")
    coefficients = value["coeffs"]
    if (
            not isinstance(coefficients, list) or len(coefficients) < 3 or
            not all(_is_int(item) for item in coefficients) or
            coefficients[-1] <= 0 or
            functools.reduce(
                math.gcd, (abs(item) for item in coefficients), 0) != 1 or
            value["root_order"] != "real_imag_lex_exact@v1" or
            not _is_int(value["root_index"]) or
            not 1 <= value["root_index"] <= len(coefficients) - 1 or
            not DBS._is_irreducible_integer_polynomial(tuple(coefficients))):
        raise ValueError("F coordinate is not a canonical indexed exact root")
    return value


def _parent_data(identity):
    N_ARTIFACT.validate_logical_presentation_identity(identity)
    payload = identity["payload"]
    labels = payload["basis_labels"]
    rank = len(labels)
    multiplicities = {}
    for a, label_a in enumerate(labels):
        for b, label_b in enumerate(labels):
            for c, label_c in enumerate(labels):
                value = payload["coefficients"][(a * rank + b) * rank + c]
                multiplicities[(label_a, label_b, label_c)] = value
    return payload, multiplicities


def _nv(multiplicities, a, b, c):
    return multiplicities.get((a, b, c), 0)


def _coordinate_key(entry):
    return (
        entry["a"], entry["b"], entry["c"], entry["d"],
        entry["e"], entry["alpha"], entry["beta"],
        entry["f"], entry["gamma"], entry["delta"],
    )


def _entry_from_key(key, value):
    a, b, c, d, e, alpha, beta, f, gamma, delta = key
    return {
        "a": a, "b": b, "c": c, "d": d,
        "e": e, "f": f,
        "alpha": alpha, "beta": beta,
        "gamma": gamma, "delta": delta,
        "value": _copy_exact(value),
    }


def _coordinate_universe(parent_identity):
    payload, multiplicities = _parent_data(parent_identity)
    labels = payload["basis_labels"]
    universe = []
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    rows = [
                        (e, alpha, beta)
                        for e in labels
                        for alpha in range(
                            1, _nv(multiplicities, a, b, e) + 1)
                        for beta in range(
                            1, _nv(multiplicities, e, c, d) + 1)
                    ]
                    columns = [
                        (f, gamma, delta)
                        for f in labels
                        for gamma in range(
                            1, _nv(multiplicities, b, c, f) + 1)
                        for delta in range(
                            1, _nv(multiplicities, a, f, d) + 1)
                    ]
                    for e, alpha, beta in rows:
                        for f, gamma, delta in columns:
                            universe.append((
                                a, b, c, d, e, alpha, beta,
                                f, gamma, delta))
    return universe


def _strict_unit_value(key, unit):
    a, b, c, d, e, alpha, beta, f, gamma, delta = key
    if a == unit:
        return int(e == b and f == d and beta == gamma)
    if b == unit:
        return int(e == a and f == c and beta == delta)
    if c == unit:
        return int(e == d and f == b and alpha == delta)
    return None


def _fusion_space_bases(parent_identity):
    payload, multiplicities = _parent_data(parent_identity)
    labels = payload["basis_labels"]
    return [
        {
            "a": a,
            "b": b,
            "c": c,
            "dimension": multiplicities[(a, b, c)],
            "basis_indices": list(range(
                1, multiplicities[(a, b, c)] + 1)),
        }
        for a in labels for b in labels for c in labels
        if multiplicities[(a, b, c)] > 0
    ]


def _decode_document(document):
    jsonschema.validate(document, _load_blob_schema())
    parent = document["n_logical_presentation"]
    parent_payload, _multiplicities = _parent_data(parent)
    labels = parent_payload["basis_labels"]
    unit = parent_payload["unit_label"]
    universe = _coordinate_universe(parent)
    expected = set(universe)
    nonunit = {
        key for key in universe
        if unit not in key[:3]
    }

    supplied = {}
    for entry in document["entries"]:
        key = _coordinate_key(entry)
        if key in supplied:
            raise ValueError("F blob repeats one logical matrix coordinate")
        if key not in expected:
            raise ValueError("F blob contains an out-of-universe coordinate")
        _validate_algnum(entry["value"])
        supplied[key] = _copy_exact(entry["value"])

    encoding = document["encoding_profile"]
    if encoding == DENSE_ENCODING:
        if set(supplied) != expected:
            raise ValueError("dense F blob does not cover every admissible entry")
    elif encoding == STRICT_UNIT_ENCODING:
        if set(supplied) != nonunit:
            raise ValueError(
                "strict-unit F blob does not explicitly cover every nonunit entry")
    else:
        raise ValueError("F blob uses an unregistered encoding")

    values = {}
    for key in universe:
        fixed = _strict_unit_value(key, unit)
        if fixed is None:
            values[key] = supplied[key]
            continue
        canonical = {"rat": [fixed, 1]}
        if key in supplied and supplied[key] != canonical:
            raise ValueError(
                "explicit strict-unit F entry contradicts reconstruction")
        values[key] = canonical
    return universe, values


def _logical_payload(document, universe, values):
    parent = document["n_logical_presentation"]
    parent_payload = parent["payload"]
    unit = parent_payload["unit_label"]
    return {
        "schema": LOGICAL_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "n_logical_presentation": _copy_exact(parent),
        "basis_labels": list(parent_payload["basis_labels"]),
        "unit_label": unit,
        "dual_labels": list(parent_payload["dual_labels"]),
        "indexing_profile": INDEXING_PROFILE,
        "fusion_space_basis_profile": FUSION_SPACE_BASIS,
        "fusion_space_bases": _fusion_space_bases(parent),
        "source_path_order": SOURCE_PATH_ORDER,
        "target_path_order": TARGET_PATH_ORDER,
        "associator_direction": ASSOCIATOR_DIRECTION,
        "unit_reconstruction": UNIT_RECONSTRUCTION,
        "duality_rigidity_convention": DUALITY_RIGIDITY,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "independent_nonunit_coordinate_count": sum(
            unit not in key[:3] for key in universe),
        "coordinates": [
            _entry_from_key(key, values[key])
            for key in universe
        ],
    }


def decode_f_blob(raw):
    """Decode canonical exact JSON bytes without issuing an F verdict."""
    if not isinstance(raw, bytes):
        raise ValueError("F physical blob must be exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("F physical blob is not UTF-8") from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError("F physical blob is not canonical exact JSON bytes")
    universe, values = _decode_document(document)
    return {
        "schema": DECODING_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "encoding_profile": document["encoding_profile"],
        "physical_blob": _mint(_BLOB_PROFILE, document),
        "logical_presentation": _mint(
            _LOGICAL_PROFILE,
            _logical_payload(document, universe, values)),
        "profile_validity_established": False,
        "semantic_subject_minted": False,
        "released_authority": False,
        "product_authority": False,
    }


def validate_blob_identity(identity):
    _validate_identity(_BLOB_PROFILE, identity)
    _decode_document(identity["payload"])
    CI.canonical_bytes(identity["payload"])
    return identity


def _validate_logical_payload(payload):
    required = {
        "schema", "artifact_profile", "n_logical_presentation",
        "basis_labels", "unit_label", "dual_labels", "indexing_profile",
        "fusion_space_basis_profile", "fusion_space_bases",
        "source_path_order", "target_path_order", "associator_direction",
        "unit_reconstruction", "duality_rigidity_convention",
        "gauge_action", "value_language", "coordinate_order",
        "independent_nonunit_coordinate_count", "coordinates",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != LOGICAL_SCHEMA or
            payload.get("artifact_profile") != ARTIFACT_PROFILE or
            payload.get("indexing_profile") != INDEXING_PROFILE or
            payload.get("fusion_space_basis_profile") != FUSION_SPACE_BASIS or
            payload.get("source_path_order") != SOURCE_PATH_ORDER or
            payload.get("target_path_order") != TARGET_PATH_ORDER or
            payload.get("associator_direction") != ASSOCIATOR_DIRECTION or
            payload.get("unit_reconstruction") != UNIT_RECONSTRUCTION or
            payload.get("duality_rigidity_convention") != DUALITY_RIGIDITY or
            payload.get("gauge_action") != GAUGE_ACTION or
            payload.get("value_language") != VALUE_LANGUAGE or
            payload.get("coordinate_order") != COORDINATE_ORDER):
        raise ValueError("invalid F logical-presentation profile")
    parent = payload["n_logical_presentation"]
    parent_payload, _multiplicities = _parent_data(parent)
    if (
            payload["basis_labels"] != parent_payload["basis_labels"] or
            payload["unit_label"] != parent_payload["unit_label"] or
            payload["dual_labels"] != parent_payload["dual_labels"] or
            payload["fusion_space_bases"] != _fusion_space_bases(parent)):
        raise ValueError("F logical presentation changed its exact N parent data")
    universe = _coordinate_universe(parent)
    coordinates = payload["coordinates"]
    if (
            not isinstance(coordinates, list) or
            len(coordinates) != len(universe) or
            [_coordinate_key(entry) for entry in coordinates] != universe):
        raise ValueError("F logical presentation is not coordinate-complete")
    for entry in coordinates:
        _validate_algnum(entry["value"])
        fixed = _strict_unit_value(_coordinate_key(entry), payload["unit_label"])
        if fixed is not None and entry["value"] != {"rat": [fixed, 1]}:
            raise ValueError("F logical strict-unit closure changed")
    expected_nonunit = sum(
        payload["unit_label"] not in key[:3] for key in universe)
    if payload["independent_nonunit_coordinate_count"] != expected_nonunit:
        raise ValueError("F independent-coordinate count changed")
    CI.canonical_bytes(payload)
    return payload


def validate_logical_presentation_identity(identity):
    _validate_identity(_LOGICAL_PROFILE, identity)
    _validate_logical_payload(identity["payload"])
    return identity


def validate_decoding(raw, decoding):
    expected = decode_f_blob(raw)
    if decoding != expected:
        raise ValueError("F blob-to-logical decoding receipt changed")
    validate_blob_identity(decoding["physical_blob"])
    validate_logical_presentation_identity(decoding["logical_presentation"])
    return decoding


def _parent_sparse_rows(parent_payload):
    labels = parent_payload["basis_labels"]
    rank = len(labels)
    return [
        [labels[a], labels[b], labels[c], value]
        for a in range(rank) for b in range(rank) for c in range(rank)
        if (value := parent_payload["coefficients"][
            (a * rank + b) * rank + c]) > 0
    ]


def _transport_spec(logical_identity):
    validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    parent = payload["n_logical_presentation"]["payload"]
    source_labels = payload["basis_labels"]
    tokens = ["o%d" % index for index in range(len(source_labels))]
    token = dict(zip(source_labels, tokens))
    table = {}
    for entry in payload["coordinates"]:
        if payload["unit_label"] in (
                entry["a"], entry["b"], entry["c"]):
            continue
        key = "|".join([
            token[entry[field]]
            for field in ("a", "b", "c", "d", "e", "f")
        ] + [
            str(entry[field])
            for field in ("alpha", "beta", "gamma", "delta")
        ])
        table[key] = _copy_exact(entry["value"])
    rows = [
        [token[a], token[b], token[c], value]
        for a, b, c, value in _parent_sparse_rows(parent)
    ]
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "parent-bound-f-artifact",
        "cat": "candidate-presentation",
        "labels": tokens,
        "unit": token[payload["unit_label"]],
        "N": rows,
        "F": table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in rows),
    }


def _run_replays(logical_identity):
    document = DBS.validate_spec_v3(_transport_spec(logical_identity))
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for exact F replay")
    with tempfile.TemporaryDirectory() as temporary:
        path = os.path.join(temporary, "f-presentation.spec.json")
        with open(path, "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                JULIA_DRIVER,
                path,
            ],
            cwd=_REPO,
            text=True,
            capture_output=True,
            check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = ": " + detail[-1] if detail else ""
        raise RuntimeError("exact F replay process failed" + suffix)
    replay = CI.loads_exact_json(completed.stdout)
    if (
            not isinstance(replay, dict) or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("semantic_equivalence_computed") is not False or
            replay.get("released_authority") is not False or
            replay.get("product_authority") is not False or
            set(replay) != {
                "schema", "ordinary", "independent",
                "semantic_equivalence_computed", "released_authority",
                "product_authority"}):
        raise RuntimeError("exact F replay emitted an invalid receipt")
    for key in ("ordinary", "independent"):
        row = replay[key]
        if (
                not isinstance(row, dict) or set(row) != {
                    "checker", "outcome", "detail"} or
                not all(isinstance(row[field], str) for field in row)):
            raise RuntimeError("exact F replay emitted an invalid checker row")
    return replay


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _proposition_payload(logical_identity, n_validity_proposition):
    validate_logical_presentation_identity(logical_identity)
    N_ARTIFACT.validate_validity_proposition(n_validity_proposition)
    n_payload = n_validity_proposition["payload"]
    parent = logical_identity["payload"]["n_logical_presentation"]
    if not _same_identity(n_payload["logical_presentation"], parent):
        raise ValueError("F validity proposition binds a different N presentation")
    if (
            n_payload["outcome"] != "PROVED_VALID" or
            n_payload["semantic_subject"] is None):
        raise ValueError("F validity requires a proved-valid exact N parent")

    replay = _run_replays(logical_identity)
    ordinary = replay["ordinary"]["outcome"]
    independent = replay["independent"]["outcome"]
    if ordinary != independent:
        raise RuntimeError("ordinary and independent exact F replays disagree")
    if ordinary == "PROVED":
        outcome = "PROVED_VALID"
    elif ordinary == "DISPROVED":
        outcome = "PROVED_INVALID"
    else:
        outcome = "UNRESOLVED"

    parent_payload = parent["payload"]
    genuine_multiplicity = any(
        value > 1 for value in parent_payload["coefficients"])
    equivalence_status = (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2"
        if genuine_multiplicity else
        "PENDING_CONTENT_BOUND_SCALAR_EQUIVALENCE_COMPONENT")
    return {
        "schema": PROPOSITION_SCHEMA,
        "profile": "FusionCategoryProfile@v1",
        "logical_presentation": _copy_exact(logical_identity),
        "n_validity_proposition": _copy_exact(n_validity_proposition),
        "based_ring_semantic_parent": _copy_exact(
            n_payload["semantic_subject"]),
        "ordinary_and_independent_replay": replay,
        "outcome": outcome,
        "semantic_identity_resolution": {
            "required": True,
            "computed": False,
            "genuine_multiplicity": genuine_multiplicity,
            "status": equivalence_status,
        },
        "semantic_subject": None,
        "released_authority": False,
        "product_authority": False,
    }


def build_validity_proposition(
        logical_identity, n_validity_proposition):
    """Replay local F validity without pretending to solve equivalence."""
    return _mint(
        _PROPOSITION_PROFILE,
        _proposition_payload(logical_identity, n_validity_proposition))


def validate_validity_proposition(identity):
    _validate_identity(_PROPOSITION_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != PROPOSITION_SCHEMA or
            "logical_presentation" not in payload or
            "n_validity_proposition" not in payload):
        raise ValueError("invalid F validity proposition body")
    expected = build_validity_proposition(
        payload["logical_presentation"],
        payload["n_validity_proposition"])
    if not _same_identity(identity, expected):
        raise ValueError("F validity proposition does not replay exactly")
    return identity


def semantic_subject_from_proposition(_proposition_identity):
    raise ValueError(
        "local F validity does not mint a semantic category subject; "
        "the applicable content-bound exact equivalence component is required")


def blob_document_from_spec_v3(
        spec, n_logical_presentation, *, encoding=STRICT_UNIT_ENCODING):
    """Losslessly adapt an existing exact spec@v3 F table into this blob.

    This adapter is transport-only: it checks exact N-parent equality and
    rewrites keys into delimiter-free coordinate rows.  It issues no validity
    or equivalence claim.
    """
    DBS.validate_spec_v3(spec)
    parent_payload, _multiplicities = _parent_data(n_logical_presentation)
    if (
            spec["labels"] != parent_payload["basis_labels"] or
            spec["unit"] != parent_payload["unit_label"]):
        raise ValueError("spec@v3 F table uses a different N label presentation")
    stated_n = {
        tuple(row[:3]): row[3]
        for row in spec["N"] if row[3] > 0
    }
    parent_n = {
        tuple(row[:3]): row[3]
        for row in _parent_sparse_rows(parent_payload)
    }
    if stated_n != parent_n:
        raise ValueError("spec@v3 F table binds a different fusion tensor")
    if spec["unrecognised"]:
        raise ValueError("unrecognised F coordinates cannot enter an exact blob")

    entries = []
    universe = set(_coordinate_universe(n_logical_presentation))
    unit = parent_payload["unit_label"]
    for raw_key, value in spec["F"].items():
        parts = raw_key.split("|")
        if spec["indexing"] == "scalar@v1":
            labels = parts
            indices = [1, 1, 1, 1]
        else:
            labels = parts[:6]
            indices = [int(item) for item in parts[6:]]
        a, b, c, d, e, f = labels
        alpha, beta, gamma, delta = indices
        coordinate_key = (
            a, b, c, d, e, alpha, beta, f, gamma, delta)
        if unit in (a, b, c):
            if coordinate_key not in universe:
                raise ValueError(
                    "redundant strict-unit spec coordinate is out of universe")
            fixed = _strict_unit_value(coordinate_key, unit)
            if fixed is None or value != {"rat": [fixed, 1]}:
                raise ValueError(
                    "redundant strict-unit spec coordinate contradicts reconstruction")
            continue
        entries.append({
            "a": a, "b": b, "c": c, "d": d,
            "e": e, "f": f,
            "alpha": alpha, "beta": beta,
            "gamma": gamma, "delta": delta,
            "value": _copy_exact(value),
        })
    entries.sort(key=_coordinate_key)
    document = {
        "schema": BLOB_SCHEMA,
        "encoding_profile": STRICT_UNIT_ENCODING,
        "n_logical_presentation": _copy_exact(n_logical_presentation),
        "indexing_profile": INDEXING_PROFILE,
        "fusion_space_basis_profile": FUSION_SPACE_BASIS,
        "source_path_order": SOURCE_PATH_ORDER,
        "target_path_order": TARGET_PATH_ORDER,
        "associator_direction": ASSOCIATOR_DIRECTION,
        "unit_reconstruction": UNIT_RECONSTRUCTION,
        "duality_rigidity_convention": DUALITY_RIGIDITY,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "omitted_coordinate_semantics": STRICT_UNIT_OMISSION,
        "entries": entries,
    }
    compact_universe, compact_values = _decode_document(document)
    if encoding == STRICT_UNIT_ENCODING:
        return document
    if encoding != DENSE_ENCODING:
        raise ValueError("unsupported F blob adapter encoding")
    document["encoding_profile"] = DENSE_ENCODING
    document["omitted_coordinate_semantics"] = DENSE_OMISSION
    document["entries"] = [
        _entry_from_key(key, compact_values[key])
        for key in compact_universe
    ]
    _decode_document(document)
    return document
