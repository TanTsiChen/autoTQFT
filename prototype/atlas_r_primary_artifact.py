"""ADR 0034 proposal-only vertical slice for complete exact R data.

This module separates canonical physical bytes, one complete F-parent-bound
braiding presentation, and local braided-fusion validity.  The local theorem
checks every R block and both hexagons through ordinary and separately
implemented exact replays.  It computes no joint F/R quotient, semantic
category identity, solution-family exhaustion, novelty, census, admission,
migration, or product write.
"""

import functools
import json
import os
import subprocess
import tempfile

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_subject_artifact_registry_v5 as ARTIFACT_CONTRACT
import canonical_identity as CI
import db_schema as DBS
import identity_domain_registry_artifact_v4 as IDENTITIES


ARTIFACT_PROFILE = "r_coordinates"
BLOB_SCHEMA = "atlas-r-coordinate-blob@v1-candidate"
LOGICAL_SCHEMA = "atlas-r-logical-coordinate-presentation@v1"
DECODING_SCHEMA = "atlas-r-artifact-decoding@v1-candidate"
PROPOSITION_SCHEMA = (
    "atlas-r-braided-fusion-category-validity-proposition@v1-candidate")
REPLAY_SCHEMA = "atlas-r-exact-dual-replay@v1-candidate"

DENSE_ENCODING = "dense-all-admissible-braiding-entries@v1"
STRICT_UNIT_ENCODING = (
    "complete-nonunit-plus-strict-unit-braiding-reconstruction@v1")
INDEXING_PROFILE = "multiplicity@v2"
FUSION_SPACE_BASIS = "positive-integer-indices-1-through-N_ab_c@v1"
SOURCE_BASIS = "Hom(c,a_tensor_b)-positive-index-order@v1"
TARGET_BASIS = "Hom(c,b_tensor_a)-positive-index-order@v1"
BRAIDING_DIRECTION = (
    "c_ab:a_tensor_b-to-b_tensor_a-source-row-target-column@v1")
UNIT_RECONSTRUCTION = "strict-skeletal-unit-braiding-identity@v1"
# scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
GAUGE_ACTION = "R_target=U_ab*R_source*inverse(U_ba)@v1"
VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
COORDINATE_ORDER = "a-b-c-source-row-target-column@v1"
DENSE_OMISSION = "none-all-admissible-coordinates-explicit@v1"
STRICT_UNIT_OMISSION = (
    "only-strict-unit-braiding-coordinates-use-released-reconstruction@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
BLOB_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_r_coordinate_blob_v1_candidate.schema.json")
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_r_primary_artifact_driver.jl")

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "r-coordinate-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_LOGICAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-r-logical-coordinate-presentation@v1",
    "equivalence_ruleset":
        "exact-f-parent-bound-ordered-braiding-presentation-equality@v1",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile":
        "r-braided-fusion-category-validity-proposition-body@v1",
    "equivalence_ruleset": (
        "exact-f-parent-bound-r-presentation-validity-proof-body-"
        "equality@v1"),
}

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITIES.load_registry(
    expected_semantic_sha256=IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ARTIFACT_REGISTRY, _ARTIFACT_REGISTRY_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    identity_document=_IDENTITY_REGISTRY)
# ``load_registry`` has just validated the complete immutable v5 document and
# predecessor chain.  Re-entering ``r_binding(document)`` would repeat that
# same proof before any R mathematics runs.
_R_BINDING = CI.loads_exact_json(CI.canonical_json(
    _ARTIFACT_REGISTRY["additional_replacement_bindings"][0]))
if (
        _R_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
        _R_BINDING["logical_presentation_identity_profile"] !=
            _LOGICAL_PROFILE or
        _R_BINDING["validity_proposition_identity_profile"] !=
            _PROPOSITION_PROFILE or
        _R_BINDING["encoding_profiles"] != [
            STRICT_UNIT_ENCODING, DENSE_ENCODING] or
        _R_BINDING["indexing_profile"] != INDEXING_PROFILE or
        _R_BINDING["fusion_space_basis_profile"] != FUSION_SPACE_BASIS or
        _R_BINDING["source_basis_profile"] != SOURCE_BASIS or
        _R_BINDING["target_basis_profile"] != TARGET_BASIS or
        _R_BINDING["braiding_direction"] != BRAIDING_DIRECTION or
        _R_BINDING["unit_reconstruction"] != UNIT_RECONSTRUCTION or
        _R_BINDING["gauge_action"] != GAUGE_ACTION or
        _R_BINDING["value_language"] != VALUE_LANGUAGE or
        _R_BINDING["coordinate_order"] != COORDINATE_ORDER):
    raise RuntimeError("R implementation differs from its bound artifact contract")
# The freshly validated identity document adds exactly these three profiles.
# Select their complete rows once instead of recursively validating the same
# immutable registry once per profile.
_PROFILE_ENTRIES = {
    row["identity_profile"]: CI.loads_exact_json(CI.canonical_json(row))
    for row in _IDENTITY_REGISTRY["additional_entries"]
}
if set(_PROFILE_ENTRIES) != {
        profile["identity_profile"]
        for profile in (_BLOB_PROFILE, _LOGICAL_PROFILE, _PROPOSITION_PROFILE)}:
    raise RuntimeError("R artifact identity entry set changed")


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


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
        raise ValueError("R artifact identity differs from its bound profile")
    return identity


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _parent_data(f_identity):
    F_ARTIFACT.validate_logical_presentation_identity(f_identity)
    f_payload = f_identity["payload"]
    n_identity = f_payload["n_logical_presentation"]
    n_payload = n_identity["payload"]
    labels = n_payload["basis_labels"]
    rank = len(labels)
    multiplicities = {}
    for a, label_a in enumerate(labels):
        for b, label_b in enumerate(labels):
            for c, label_c in enumerate(labels):
                multiplicities[(label_a, label_b, label_c)] = (
                    n_payload["coefficients"][(a * rank + b) * rank + c])
    return f_payload, n_payload, multiplicities


def _nv(multiplicities, a, b, c):
    return multiplicities.get((a, b, c), 0)


def _coordinate_key(entry):
    return (
        entry["a"], entry["b"], entry["c"],
        entry["source_row"], entry["target_column"])


def _entry_from_key(key, value):
    a, b, c, source_row, target_column = key
    return {
        "a": a,
        "b": b,
        "c": c,
        "source_row": source_row,
        "target_column": target_column,
        "value": _copy_exact(value),
    }


def _coordinate_universe(f_identity):
    _f_payload, n_payload, multiplicities = _parent_data(f_identity)
    labels = n_payload["basis_labels"]
    return [
        (a, b, c, source_row, target_column)
        for a in labels for b in labels for c in labels
        for source_row in range(1, _nv(multiplicities, a, b, c) + 1)
        for target_column in range(1, _nv(multiplicities, b, a, c) + 1)
    ]


def _strict_unit_value(key, unit):
    a, b, _c, source_row, target_column = key
    if a == unit or b == unit:
        return int(source_row == target_column)
    return None


def _fusion_space_bases(f_identity):
    _f_payload, n_payload, multiplicities = _parent_data(f_identity)
    labels = n_payload["basis_labels"]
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


def _braiding_blocks(f_identity):
    _f_payload, n_payload, multiplicities = _parent_data(f_identity)
    labels = n_payload["basis_labels"]
    return [
        {
            "a": a,
            "b": b,
            "c": c,
            "source_dimension": _nv(multiplicities, a, b, c),
            "target_dimension": _nv(multiplicities, b, a, c),
        }
        for a in labels for b in labels for c in labels
        if (_nv(multiplicities, a, b, c) > 0 or
            _nv(multiplicities, b, a, c) > 0)
    ]


def _decode_document(document):
    jsonschema.validate(document, _load_blob_schema())
    parent = document["f_logical_presentation"]
    _f_payload, n_payload, _multiplicities = _parent_data(parent)
    unit = n_payload["unit_label"]
    universe = _coordinate_universe(parent)
    expected = set(universe)
    nonunit = {
        key for key in universe
        if key[0] != unit and key[1] != unit
    }

    supplied = {}
    for entry in document["entries"]:
        key = _coordinate_key(entry)
        if key in supplied:
            raise ValueError("R blob repeats one logical matrix coordinate")
        if key not in expected:
            raise ValueError("R blob contains an out-of-universe coordinate")
        F_ARTIFACT._validate_algnum(entry["value"])
        supplied[key] = _copy_exact(entry["value"])

    encoding = document["encoding_profile"]
    if encoding == DENSE_ENCODING:
        if set(supplied) != expected:
            raise ValueError("dense R blob does not cover every admissible entry")
    elif encoding == STRICT_UNIT_ENCODING:
        if set(supplied) != nonunit:
            raise ValueError(
                "strict-unit R blob does not cover every nonunit entry")
    else:
        raise ValueError("R blob uses an unregistered encoding")

    values = {}
    for key in universe:
        fixed = _strict_unit_value(key, unit)
        if fixed is None:
            values[key] = supplied[key]
            continue
        canonical = {"rat": [fixed, 1]}
        if key in supplied and supplied[key] != canonical:
            raise ValueError(
                "explicit strict-unit R entry contradicts reconstruction")
        values[key] = canonical
    return universe, values


def _logical_payload(document, universe, values):
    parent = document["f_logical_presentation"]
    _f_payload, n_payload, _multiplicities = _parent_data(parent)
    unit = n_payload["unit_label"]
    return {
        "schema": LOGICAL_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "f_logical_presentation": _copy_exact(parent),
        "basis_labels": list(n_payload["basis_labels"]),
        "unit_label": unit,
        "dual_labels": list(n_payload["dual_labels"]),
        "indexing_profile": INDEXING_PROFILE,
        "fusion_space_basis_profile": FUSION_SPACE_BASIS,
        "fusion_space_bases": _fusion_space_bases(parent),
        "source_basis_profile": SOURCE_BASIS,
        "target_basis_profile": TARGET_BASIS,
        "braiding_direction": BRAIDING_DIRECTION,
        "unit_reconstruction": UNIT_RECONSTRUCTION,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "braiding_blocks": _braiding_blocks(parent),
        "independent_nonunit_coordinate_count": sum(
            key[0] != unit and key[1] != unit for key in universe),
        "coordinates": [
            _entry_from_key(key, values[key])
            for key in universe
        ],
    }


def decode_r_blob(raw):
    """Decode canonical exact JSON bytes without issuing an R verdict."""
    if not isinstance(raw, bytes):
        raise ValueError("R physical blob must be exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("R physical blob is not UTF-8") from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError("R physical blob is not canonical exact JSON bytes")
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
        "schema", "artifact_profile", "f_logical_presentation",
        "basis_labels", "unit_label", "dual_labels", "indexing_profile",
        "fusion_space_basis_profile", "fusion_space_bases",
        "source_basis_profile", "target_basis_profile",
        "braiding_direction", "unit_reconstruction", "gauge_action",
        "value_language", "coordinate_order", "braiding_blocks",
        "independent_nonunit_coordinate_count", "coordinates",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != LOGICAL_SCHEMA or
            payload.get("artifact_profile") != ARTIFACT_PROFILE or
            payload.get("indexing_profile") != INDEXING_PROFILE or
            payload.get("fusion_space_basis_profile") != FUSION_SPACE_BASIS or
            payload.get("source_basis_profile") != SOURCE_BASIS or
            payload.get("target_basis_profile") != TARGET_BASIS or
            payload.get("braiding_direction") != BRAIDING_DIRECTION or
            payload.get("unit_reconstruction") != UNIT_RECONSTRUCTION or
            payload.get("gauge_action") != GAUGE_ACTION or
            payload.get("value_language") != VALUE_LANGUAGE or
            payload.get("coordinate_order") != COORDINATE_ORDER):
        raise ValueError("invalid R logical-presentation profile")
    parent = payload["f_logical_presentation"]
    _f_payload, n_payload, _multiplicities = _parent_data(parent)
    if (
            payload["basis_labels"] != n_payload["basis_labels"] or
            payload["unit_label"] != n_payload["unit_label"] or
            payload["dual_labels"] != n_payload["dual_labels"] or
            payload["fusion_space_bases"] != _fusion_space_bases(parent) or
            payload["braiding_blocks"] != _braiding_blocks(parent)):
        raise ValueError("R logical presentation changed its exact F/N parent data")
    universe = _coordinate_universe(parent)
    coordinates = payload["coordinates"]
    if (
            not isinstance(coordinates, list) or
            len(coordinates) != len(universe) or
            [_coordinate_key(entry) for entry in coordinates] != universe):
        raise ValueError("R logical presentation is not coordinate-complete")
    for entry in coordinates:
        F_ARTIFACT._validate_algnum(entry["value"])
        fixed = _strict_unit_value(_coordinate_key(entry), payload["unit_label"])
        if fixed is not None and entry["value"] != {"rat": [fixed, 1]}:
            raise ValueError("R logical strict-unit closure changed")
    expected_nonunit = sum(
        key[0] != payload["unit_label"] and
        key[1] != payload["unit_label"]
        for key in universe)
    if payload["independent_nonunit_coordinate_count"] != expected_nonunit:
        raise ValueError("R independent-coordinate count changed")
    CI.canonical_bytes(payload)
    return payload


def validate_logical_presentation_identity(identity):
    _validate_identity(_LOGICAL_PROFILE, identity)
    _validate_logical_payload(identity["payload"])
    return identity


def validate_decoding(raw, decoding):
    expected = decode_r_blob(raw)
    if decoding != expected:
        raise ValueError("R blob-to-logical decoding receipt changed")
    validate_blob_identity(decoding["physical_blob"])
    validate_logical_presentation_identity(decoding["logical_presentation"])
    return decoding


def _transport_spec(logical_identity):
    validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    f_parent = payload["f_logical_presentation"]
    document = F_ARTIFACT._transport_spec(f_parent)
    labels = payload["basis_labels"]
    token = dict(zip(labels, document["labels"]))
    unit = payload["unit_label"]
    document["ring"] = "parent-bound-r-artifact"
    document["cat"] = "candidate-braiding-presentation"
    document["R"] = {
        "|".join([
            token[entry["a"]], token[entry["b"]], token[entry["c"]],
            str(entry["source_row"]), str(entry["target_column"]),
        ]): _copy_exact(entry["value"])
        for entry in payload["coordinates"]
        if entry["a"] != unit and entry["b"] != unit
    }
    return DBS.validate_spec_v3(document)


def _run_replays(logical_identity):
    document = _transport_spec(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for exact R replay")
    with tempfile.TemporaryDirectory() as temporary:
        path = os.path.join(temporary, "r-presentation.spec.json")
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
        raise RuntimeError("exact R replay process failed" + suffix)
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
        raise RuntimeError("exact R replay emitted an invalid receipt")
    for key in ("ordinary", "independent"):
        row = replay[key]
        if (
                not isinstance(row, dict) or set(row) != {
                    "checker", "outcome", "detail"} or
                not all(isinstance(row[field], str) for field in row)):
            raise RuntimeError("exact R replay emitted an invalid checker row")
    return replay


def _proposition_payload(logical_identity, f_validity_proposition):
    validate_logical_presentation_identity(logical_identity)
    F_ARTIFACT.validate_validity_proposition(f_validity_proposition)
    f_payload = f_validity_proposition["payload"]
    parent = logical_identity["payload"]["f_logical_presentation"]
    if not _same_identity(f_payload["logical_presentation"], parent):
        raise ValueError("R validity proposition binds a different F presentation")
    if f_payload["outcome"] != "PROVED_VALID":
        raise ValueError("R validity requires a proved-valid exact F parent")

    replay = _run_replays(logical_identity)
    ordinary = replay["ordinary"]["outcome"]
    independent = replay["independent"]["outcome"]
    if ordinary != independent:
        raise RuntimeError("ordinary and independent exact R replays disagree")
    if ordinary == "PROVED":
        outcome = "PROVED_VALID"
    elif ordinary == "DISPROVED":
        outcome = "PROVED_INVALID"
    else:
        outcome = "UNRESOLVED"

    n_payload = parent["payload"]["n_logical_presentation"]["payload"]
    genuine_multiplicity = any(
        value > 1 for value in n_payload["coefficients"])
    equivalence_status = (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2"
        if genuine_multiplicity else
        "PENDING_CONTENT_BOUND_JOINT_FR_EQUIVALENCE_COMPONENT")
    return {
        "schema": PROPOSITION_SCHEMA,
        "profile": "BraidedFusionCategoryProfile@v1",
        "logical_presentation": _copy_exact(logical_identity),
        "f_validity_proposition": _copy_exact(f_validity_proposition),
        "fusion_category_parent": _copy_exact(parent),
        "ordinary_and_independent_replay": replay,
        "outcome": outcome,
        "semantic_identity_resolution": {
            "required": True,
            "computed": False,
            "genuine_multiplicity": genuine_multiplicity,
            "status": equivalence_status,
        },
        "semantic_subject": None,
        "modularity_computed": False,
        "ribbon_refinement_computed": False,
        "released_authority": False,
        "product_authority": False,
    }


def build_validity_proposition(logical_identity, f_validity_proposition):
    """Replay local R validity without pretending to solve equivalence."""
    return _mint(
        _PROPOSITION_PROFILE,
        _proposition_payload(logical_identity, f_validity_proposition))


def validate_validity_proposition(identity):
    _validate_identity(_PROPOSITION_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != PROPOSITION_SCHEMA or
            "logical_presentation" not in payload or
            "f_validity_proposition" not in payload):
        raise ValueError("invalid R validity proposition body")
    expected = build_validity_proposition(
        payload["logical_presentation"],
        payload["f_validity_proposition"])
    if not _same_identity(identity, expected):
        raise ValueError("R validity proposition does not replay exactly")
    return identity


def semantic_subject_from_proposition(_proposition_identity):
    raise ValueError(
        "local R validity does not mint a semantic braided category subject; "
        "the applicable content-bound exact joint F/R equivalence component "
        "is required")


def blob_document_from_spec_v3(
        spec, f_logical_presentation, *, encoding=STRICT_UNIT_ENCODING):
    """Losslessly adapt one exact spec@v3 R table into this blob.

    The adapter freshly rederives the exact F logical parent before accepting
    any R coordinate.  It is transport-only and issues no braided
    validity or equivalence claim.
    """
    DBS.validate_spec_v3(spec)
    F_ARTIFACT.validate_logical_presentation_identity(f_logical_presentation)
    n_parent = f_logical_presentation["payload"]["n_logical_presentation"]
    derived_f_document = F_ARTIFACT.blob_document_from_spec_v3(
        spec, n_parent)
    derived_f = F_ARTIFACT.decode_f_blob(
        CI.canonical_bytes(derived_f_document))["logical_presentation"]
    if not _same_identity(derived_f, f_logical_presentation):
        raise ValueError("spec@v3 R table binds a different exact F parent")

    _f_payload, n_payload, _multiplicities = _parent_data(
        f_logical_presentation)
    unit = n_payload["unit_label"]
    universe = set(_coordinate_universe(f_logical_presentation))
    entries = []
    for raw_key, value in spec["R"].items():
        parts = raw_key.split("|")
        if spec["indexing"] == "scalar@v1":
            if len(parts) != 3:
                raise ValueError("scalar R key does not have three segments")
            a, b, c = parts
            source_row, target_column = 1, 1
        else:
            if len(parts) != 5:
                raise ValueError("matrix R key does not have five segments")
            a, b, c = parts[:3]
            try:
                source_row, target_column = map(int, parts[3:])
            except ValueError as exc:
                raise ValueError("matrix R key indices are not integers") from exc
        key = (a, b, c, source_row, target_column)
        if a == unit or b == unit:
            if key not in universe:
                raise ValueError(
                    "redundant strict-unit R coordinate is out of universe")
            fixed = _strict_unit_value(key, unit)
            if fixed is None or value != {"rat": [fixed, 1]}:
                raise ValueError(
                    "redundant strict-unit R coordinate contradicts reconstruction")
            continue
        entries.append(_entry_from_key(key, value))
    entries.sort(key=_coordinate_key)
    document = {
        "schema": BLOB_SCHEMA,
        "encoding_profile": STRICT_UNIT_ENCODING,
        "f_logical_presentation": _copy_exact(f_logical_presentation),
        "indexing_profile": INDEXING_PROFILE,
        "fusion_space_basis_profile": FUSION_SPACE_BASIS,
        "source_basis_profile": SOURCE_BASIS,
        "target_basis_profile": TARGET_BASIS,
        "braiding_direction": BRAIDING_DIRECTION,
        "unit_reconstruction": UNIT_RECONSTRUCTION,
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
        raise ValueError("unsupported R blob adapter encoding")
    document["encoding_profile"] = DENSE_ENCODING
    document["omitted_coordinate_semantics"] = DENSE_OMISSION
    document["entries"] = [
        _entry_from_key(key, compact_values[key])
        for key in compact_universe
    ]
    _decode_document(document)
    return document
