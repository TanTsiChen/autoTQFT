"""ADR 0034 proposal-only vertical slice for complete exact pivotal data.

The slice keeps canonical physical bytes, one complete F-presentation-bound
pivotal coordinate function, local pivotal/spherical validity, and semantic
child identity separate.  The local proposition replays one supplied child on
every pivotal-operator block.  It neither enumerates all children nor computes
the fusion-parent-stabilizer quotient needed for semantic child identity.
"""

import functools
import json
import os
import subprocess
import tempfile

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_subject_artifact_registry_v7 as ARTIFACT_CONTRACT
import canonical_identity as CI
import identity_domain_registry_artifact_v5 as IDENTITIES


ARTIFACT_PROFILE = "pivotal_coordinates"
BLOB_SCHEMA = "atlas-pivotal-coordinate-blob@v1-candidate"
LOGICAL_SCHEMA = "atlas-pivotal-logical-coordinate-presentation@v1"
DECODING_SCHEMA = "atlas-pivotal-artifact-decoding@v1-candidate"
PROPOSITION_SCHEMA = (
    "atlas-pivotal-fusion-category-validity-proposition@v1-candidate")
REPLAY_SCHEMA = "atlas-pivotal-exact-local-replay@v1-candidate"
REPLAY_INPUT_SCHEMA = "atlas-pivotal-replay-input@v1-candidate"

DENSE_ENCODING = "dense-all-simple-pivotal-scalars@v1"
COORDINATE_CONVENTION = (
    "j_X:X-to-X_double_dual-in-parent-duality-convention@v1")
GAUGE_ACTION = (
    "vertex-basis-gauge-invariant-simple-scalars-label-relabelled@v1")
VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
COORDINATE_ORDER = "f-parent-basis-label-order@v1"
DENSE_OMISSION = "none-every-simple-object-coordinate-explicit@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
BLOB_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_pivotal_coordinate_blob_v1_candidate.schema.json")
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_pivotal_primary_artifact_driver.jl")

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "pivotal-coordinate-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_LOGICAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-pivotal-logical-coordinate-presentation@v1",
    "equivalence_ruleset":
        "exact-f-parent-bound-ordered-pivotal-presentation-equality@v1",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile":
        "pivotal-fusion-category-validity-proposition-body@v1",
    "equivalence_ruleset": (
        "exact-f-parent-bound-pivotal-presentation-validity-proof-body-"
        "equality@v1"),
}

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITIES.load_registry(
    expected_semantic_sha256=IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ARTIFACT_REGISTRY, _ARTIFACT_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    identity_document=_IDENTITY_REGISTRY)
# load_registry has already checked the complete immutable v7 document and
# predecessor chain.  Re-entering pivotal_binding(document) would perform the
# identical validation a second time before every verifier process import.
_PIVOTAL_BINDING = CI.loads_exact_json(CI.canonical_json(
    _ARTIFACT_REGISTRY["additional_replacement_bindings"][0]))
if (
        _PIVOTAL_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
        _PIVOTAL_BINDING["logical_presentation_identity_profile"] !=
            _LOGICAL_PROFILE or
        _PIVOTAL_BINDING["validity_proposition_identity_profile"] !=
            _PROPOSITION_PROFILE or
        _PIVOTAL_BINDING["encoding_profiles"] != [DENSE_ENCODING] or
        _PIVOTAL_BINDING["coordinate_convention"] != COORDINATE_CONVENTION or
        _PIVOTAL_BINDING["gauge_action"] != GAUGE_ACTION or
        _PIVOTAL_BINDING["value_language"] != VALUE_LANGUAGE or
        _PIVOTAL_BINDING["coordinate_order"] != COORDINATE_ORDER):
    raise RuntimeError(
        "pivotal implementation differs from its bound artifact contract")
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
    raise RuntimeError("pivotal artifact identity entry set changed")


_VALIDATION_CONTEXT_ISSUER = object()
_F_PARENT_VALIDITY_CONTEXT = "f-parent-validity-proposition@v1"
_PIVOTAL_VALIDITY_CONTEXT = "pivotal-validity-proposition@v1"


class _ExactValidationContext:
    """Nonpersistent proof-execution context for one exact identity.

    This object is intentionally not a scientific artifact.  It can only be
    produced below after the current process has freshly built or fully
    validated the bound proposition, and it binds the complete canonical
    identity bytes rather than a digest alone.  It is neither serializable nor
    accepted by any content-bound component entrypoint.
    """

    __slots__ = ("_kind", "_canonical_identity_bytes")

    def __init__(self, kind, identity, *, issuer):
        if issuer is not _VALIDATION_CONTEXT_ISSUER:
            raise TypeError("validation contexts are issued internally")
        object.__setattr__(self, "_kind", kind)
        object.__setattr__(
            self, "_canonical_identity_bytes", CI.canonical_bytes(identity))

    def __setattr__(self, _name, _value):
        raise AttributeError("validation contexts are immutable")

    def __reduce__(self):
        raise TypeError("validation contexts are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("validation contexts are process-local")


def _seal_validation_context(kind, identity):
    return _ExactValidationContext(
        kind, identity, issuer=_VALIDATION_CONTEXT_ISSUER)


def _require_validation_context(kind, identity, context):
    if (
            type(context) is not _ExactValidationContext or
            context._kind != kind or
            context._canonical_identity_bytes != CI.canonical_bytes(identity)):
        raise ValueError(
            "validation context does not bind the complete exact identity")
    return identity


def _build_f_parent_validity_proposition_with_context(
        logical_identity, n_validity_proposition):
    """Freshly build one F proposition and an execution-local exact context.

    The proposition is exactly the ordinary F-artifact output.  The companion
    context only records that this same process just executed that complete
    builder; it carries no persistent, released, or cross-process authority.
    """
    identity = F_ARTIFACT.build_validity_proposition(
        logical_identity, n_validity_proposition)
    return identity, _seal_validation_context(
        _F_PARENT_VALIDITY_CONTEXT, identity)


def _require_f_parent_validity_context(identity, context):
    return _require_validation_context(
        _F_PARENT_VALIDITY_CONTEXT, identity, context)


def _require_pivotal_validity_context(identity, context):
    return _require_validation_context(
        _PIVOTAL_VALIDITY_CONTEXT, identity, context)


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
        raise ValueError(
            "pivotal artifact identity differs from its bound profile")
    return identity


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _parent_data(identity):
    F_ARTIFACT.validate_logical_presentation_identity(identity)
    f_payload = identity["payload"]
    n_payload = f_payload["n_logical_presentation"]["payload"]
    return f_payload, n_payload


def _coordinate_key(entry):
    if not isinstance(entry, dict) or set(entry) != {"label", "value"}:
        raise ValueError("pivotal coordinate entry has an invalid shape")
    return entry["label"]


def _entry(label, value):
    return {"label": label, "value": _copy_exact(value)}


def _decode_document(document):
    jsonschema.validate(document, _load_blob_schema())
    parent = document["f_logical_presentation"]
    _f_payload, n_payload = _parent_data(parent)
    labels = n_payload["basis_labels"]
    supplied = {}
    for row in document["entries"]:
        label = _coordinate_key(row)
        if label in supplied:
            raise ValueError("pivotal blob repeats one simple-object coordinate")
        if label not in labels:
            raise ValueError("pivotal blob uses a label outside its F parent")
        F_ARTIFACT._validate_algnum(row["value"])
        supplied[label] = _copy_exact(row["value"])
    if set(supplied) != set(labels):
        raise ValueError(
            "pivotal blob does not state every simple-object coordinate")
    return labels, supplied


def _logical_payload(document, labels, values):
    parent = document["f_logical_presentation"]
    _f_payload, n_payload = _parent_data(parent)
    return {
        "schema": LOGICAL_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "f_logical_presentation": _copy_exact(parent),
        "basis_labels": list(labels),
        "unit_label": n_payload["unit_label"],
        "dual_labels": list(n_payload["dual_labels"]),
        "coordinate_convention": COORDINATE_CONVENTION,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "coordinate_count": len(labels),
        "coordinates": [_entry(label, values[label]) for label in labels],
    }


def decode_pivotal_blob(raw):
    """Decode canonical exact JSON bytes without issuing a pivotal verdict."""
    if not isinstance(raw, bytes):
        raise ValueError("pivotal physical blob must be exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("pivotal physical blob is not UTF-8") from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError(
            "pivotal physical blob is not canonical exact JSON bytes")
    labels, values = _decode_document(document)
    return {
        "schema": DECODING_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "encoding_profile": document["encoding_profile"],
        "physical_blob": _mint(_BLOB_PROFILE, document),
        "logical_presentation": _mint(
            _LOGICAL_PROFILE,
            _logical_payload(document, labels, values)),
        "profile_validity_established": False,
        "semantic_subject_minted": False,
        "global_refinement_enumeration_computed": False,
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
        "basis_labels", "unit_label", "dual_labels",
        "coordinate_convention", "gauge_action", "value_language",
        "coordinate_order", "coordinate_count", "coordinates",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != LOGICAL_SCHEMA or
            payload.get("artifact_profile") != ARTIFACT_PROFILE or
            payload.get("coordinate_convention") != COORDINATE_CONVENTION or
            payload.get("gauge_action") != GAUGE_ACTION or
            payload.get("value_language") != VALUE_LANGUAGE or
            payload.get("coordinate_order") != COORDINATE_ORDER):
        raise ValueError("invalid pivotal logical-presentation profile")
    parent = payload["f_logical_presentation"]
    _f_payload, n_payload = _parent_data(parent)
    labels = n_payload["basis_labels"]
    coordinates = payload["coordinates"]
    if (
            payload["basis_labels"] != labels or
            payload["unit_label"] != n_payload["unit_label"] or
            payload["dual_labels"] != n_payload["dual_labels"] or
            payload["coordinate_count"] != len(labels) or
            not isinstance(coordinates, list) or
            len(coordinates) != len(labels) or
            [_coordinate_key(row) for row in coordinates] != labels):
        raise ValueError(
            "pivotal logical presentation changed its complete F-parent universe")
    for row in coordinates:
        F_ARTIFACT._validate_algnum(row["value"])
    CI.canonical_bytes(payload)
    return payload


def validate_logical_presentation_identity(identity):
    _validate_identity(_LOGICAL_PROFILE, identity)
    _validate_logical_payload(identity["payload"])
    return identity


def validate_decoding(raw, decoding):
    expected = decode_pivotal_blob(raw)
    if decoding != expected:
        raise ValueError("pivotal blob-to-logical decoding receipt changed")
    validate_blob_identity(decoding["physical_blob"])
    validate_logical_presentation_identity(decoding["logical_presentation"])
    return decoding


def _replay_transport(logical_identity):
    validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    spec = F_ARTIFACT._transport_spec(payload["f_logical_presentation"])
    source_labels = payload["basis_labels"]
    token = dict(zip(source_labels, spec["labels"]))
    coordinates = {
        token[row["label"]]: _copy_exact(row["value"])
        for row in payload["coordinates"]
    }
    return spec, {
        "schema": REPLAY_INPUT_SCHEMA,
        "coordinates": coordinates,
    }


def _run_replay(logical_identity):
    spec, coordinates = _replay_transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for exact "
            "pivotal replay")
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "f-parent.spec.json")
        child_path = os.path.join(temporary, "pivotal-child.json")
        with open(spec_path, "wb") as handle:
            handle.write(CI.canonical_bytes(spec))
        with open(child_path, "wb") as handle:
            handle.write(CI.canonical_bytes(coordinates))
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                JULIA_DRIVER,
                spec_path,
                child_path,
            ],
            cwd=_REPO,
            text=True,
            capture_output=True,
            check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = ": " + detail[-1] if detail else ""
        raise RuntimeError("exact pivotal replay process failed" + suffix)
    replay = CI.loads_exact_json(completed.stdout)
    required = {
        "schema", "ordinary", "semantic_equivalence_computed",
        "global_refinement_enumeration_computed",
        "independent_mathematical_replay", "released_authority",
        "product_authority",
    }
    if (
            not isinstance(replay, dict) or set(replay) != required or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("semantic_equivalence_computed") is not False or
            replay.get("global_refinement_enumeration_computed") is not False or
            replay.get("independent_mathematical_replay") is not False or
            replay.get("released_authority") is not False or
            replay.get("product_authority") is not False):
        raise RuntimeError("exact pivotal replay emitted an invalid receipt")
    row = replay["ordinary"]
    row_required = {
        "checker", "outcome", "detail", "complete_channel_count",
        "reconstructed_operator_scalar_count", "spherical",
    }
    if (
            not isinstance(row, dict) or set(row) != row_required or
            not all(isinstance(row[field], str)
                    for field in ("checker", "outcome", "detail")) or
            not isinstance(row["complete_channel_count"], int) or
            isinstance(row["complete_channel_count"], bool) or
            row["complete_channel_count"] < 1):
        raise RuntimeError("exact pivotal replay emitted an invalid checker row")
    if row["outcome"] == "PROVED":
        if (
                row["reconstructed_operator_scalar_count"] !=
                    row["complete_channel_count"] or
                not isinstance(row["spherical"], bool)):
            raise RuntimeError(
                "proved pivotal replay lacks complete block classification")
    elif (
            row["reconstructed_operator_scalar_count"] is not None or
            row["spherical"] is not None):
        raise RuntimeError(
            "non-proved pivotal replay carried a positive classification")
    return replay


def _proposition_payload(
        logical_identity, f_validity_proposition,
        *, f_validation_context=None):
    validate_logical_presentation_identity(logical_identity)
    if f_validation_context is None:
        F_ARTIFACT.validate_validity_proposition(f_validity_proposition)
    else:
        _require_f_parent_validity_context(
            f_validity_proposition, f_validation_context)
    f_payload = f_validity_proposition["payload"]
    parent = logical_identity["payload"]["f_logical_presentation"]
    if not _same_identity(f_payload["logical_presentation"], parent):
        raise ValueError(
            "pivotal validity proposition binds a different F presentation")
    if f_payload["outcome"] != "PROVED_VALID":
        raise ValueError(
            "pivotal validity requires a proved-valid exact F parent")

    replay = _run_replay(logical_identity)
    ordinary = replay["ordinary"]
    if ordinary["outcome"] == "PROVED":
        outcome = "PROVED_VALID"
        classification = {
            "pivotal": True,
            "spherical": ordinary["spherical"],
        }
    elif ordinary["outcome"] == "DISPROVED":
        outcome = "PROVED_INVALID"
        classification = None
    else:
        outcome = "UNRESOLVED"
        classification = None

    n_payload = parent["payload"]["n_logical_presentation"]["payload"]
    genuine_multiplicity = any(
        value > 1 for value in n_payload["coefficients"])
    equivalence_status = (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2"
        if genuine_multiplicity else
        "PENDING_CONTENT_BOUND_PIVOTAL_PARENT_STABILIZER_EQUIVALENCE_COMPONENT")
    return {
        "schema": PROPOSITION_SCHEMA,
        "profile": "PivotalFusionCategoryProfile@v1",
        "logical_presentation": _copy_exact(logical_identity),
        "f_validity_proposition": _copy_exact(f_validity_proposition),
        "fusion_parent_presentation": _copy_exact(parent),
        "exact_local_replay": replay,
        "outcome": outcome,
        "classification": classification,
        "semantic_identity_resolution": {
            "required": True,
            "computed": False,
            "genuine_multiplicity": genuine_multiplicity,
            "status": equivalence_status,
        },
        "semantic_subject": None,
        "spherical_subject": None,
        "global_refinement_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    }


def build_validity_proposition(logical_identity, f_validity_proposition):
    """Replay one local pivotal child without solving child-set equivalence."""
    return _build_validity_proposition_identity(
        logical_identity, f_validity_proposition)


def _build_validity_proposition_identity(
        logical_identity, f_validity_proposition,
        *, f_validation_context=None):
    return _mint(
        _PROPOSITION_PROFILE,
        _proposition_payload(
            logical_identity, f_validity_proposition,
            f_validation_context=f_validation_context))


def _build_validity_proposition_with_context(
        logical_identity, f_validity_proposition,
        *, f_validation_context=None):
    """Build one pivotal proposition and seal its exact in-process result.

    A supplied F context may skip only a duplicate execution of the same exact
    F proposition.  Local pivotal mathematics is always executed for this
    child before its context is issued.  This private composition path is not
    a registered component entrypoint.
    """
    identity = _build_validity_proposition_identity(
        logical_identity, f_validity_proposition,
        f_validation_context=f_validation_context)
    return identity, _seal_validation_context(
        _PIVOTAL_VALIDITY_CONTEXT, identity)


def validate_validity_proposition(identity):
    return _validate_validity_proposition_identity(identity)


def _validate_validity_proposition_identity(
        identity, *, f_validation_context=None):
    _validate_identity(_PROPOSITION_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != PROPOSITION_SCHEMA or
            "logical_presentation" not in payload or
            "f_validity_proposition" not in payload):
        raise ValueError("invalid pivotal validity proposition body")
    expected = _build_validity_proposition_identity(
        payload["logical_presentation"],
        payload["f_validity_proposition"],
        f_validation_context=f_validation_context)
    if not _same_identity(identity, expected):
        raise ValueError(
            "pivotal validity proposition does not replay exactly")
    return identity


def _validate_validity_proposition_with_context(
        identity, *, f_validation_context=None):
    """Fully replay one pivotal proposition and seal the exact result.

    The optional parent context can remove only repeated F-parent execution;
    the complete child-local pivotal replay and exact identity comparison are
    unchanged.  This private composition path is not a registered component
    entrypoint.
    """
    identity = _validate_validity_proposition_identity(
        identity, f_validation_context=f_validation_context)
    return identity, _seal_validation_context(
        _PIVOTAL_VALIDITY_CONTEXT, identity)


def semantic_subject_from_proposition(_proposition_identity):
    raise ValueError(
        "local pivotal validity does not mint a semantic pivotal child; "
        "the applicable parent-stabilizer equivalence component is required")


def blob_document_from_coordinates(f_logical_presentation, coordinates):
    """Build dense transport bytes from one complete label-to-value mapping."""
    _f_payload, n_payload = _parent_data(f_logical_presentation)
    labels = n_payload["basis_labels"]
    if not isinstance(coordinates, dict) or set(coordinates) != set(labels):
        raise ValueError(
            "pivotal coordinate mapping must contain exactly the F-parent labels")
    for value in coordinates.values():
        F_ARTIFACT._validate_algnum(value)
    return {
        "schema": BLOB_SCHEMA,
        "encoding_profile": DENSE_ENCODING,
        "f_logical_presentation": _copy_exact(f_logical_presentation),
        "coordinate_convention": COORDINATE_CONVENTION,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "omitted_coordinate_semantics": DENSE_OMISSION,
        "entries": [_entry(label, coordinates[label]) for label in labels],
    }
