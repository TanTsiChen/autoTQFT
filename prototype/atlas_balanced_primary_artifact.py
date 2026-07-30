"""ADR 0034 proposal-only vertical slice for complete exact balanced data.

The slice separates canonical physical bytes, one complete R-parent-bound
twist presentation, local balanced/ribbon validity, the verifier-derived
Drinfeld lineage, and semantic child identity.  A proved local proposition
contains a derived pivotal artifact and the existing exact pivotal validity
proposition.  It neither enumerates all refinement children nor computes the
parent-stabilizer quotients needed for balanced or pivotal semantic identity.
"""

import functools
import json
import os
import subprocess
import tempfile

import jsonschema

import atlas_pivotal_primary_artifact as PIVOTAL
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_subject_artifact_registry_v9 as ARTIFACT_CONTRACT
import canonical_identity as CI
import identity_domain_registry_artifact_v6 as IDENTITIES


ARTIFACT_PROFILE = "balanced_coordinates"
BLOB_SCHEMA = "atlas-balanced-coordinate-blob@v1-candidate"
LOGICAL_SCHEMA = "atlas-balanced-logical-coordinate-presentation@v1"
DECODING_SCHEMA = "atlas-balanced-artifact-decoding@v1-candidate"
PROPOSITION_SCHEMA = (
    "atlas-balanced-braided-fusion-category-validity-proposition@v1-candidate")
REPLAY_SCHEMA = "atlas-balanced-exact-local-replay@v1-candidate"
REPLAY_INPUT_SCHEMA = "atlas-balanced-replay-input@v1-candidate"

DENSE_ENCODING = "dense-all-simple-twist-scalars@v1"
COORDINATE_CONVENTION = (
    "theta_X:natural-automorphism-of-identity-on-braided-parent@v1")
GAUGE_ACTION = (
    "vertex-basis-gauge-invariant-simple-scalars-label-relabelled@v1")
VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
COORDINATE_ORDER = "r-parent-basis-label-order@v1"
DRINFELD_LINEAGE_CONVENTION = (
    "egno-8.30__bartlett-pairing-fair__source-row-r@v1")
DENSE_OMISSION = "none-every-simple-object-coordinate-explicit@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
BLOB_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_balanced_coordinate_blob_v1_candidate.schema.json")
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_balanced_primary_artifact_driver.jl")

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "balanced-coordinate-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_LOGICAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-balanced-logical-coordinate-presentation@v1",
    "equivalence_ruleset":
        "exact-r-parent-bound-ordered-twist-presentation-equality@v1",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile":
        "balanced-braided-fusion-category-validity-proposition-body@v1",
    "equivalence_ruleset": (
        "exact-r-parent-bound-balanced-drinfeld-lineage-validity-proof-body-"
        "equality@v1"),
}

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITIES.load_registry(
    expected_semantic_sha256=IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ARTIFACT_REGISTRY, _ARTIFACT_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    identity_document=_IDENTITY_REGISTRY)
_BALANCED_BINDING = CI.loads_exact_json(CI.canonical_json(
    _ARTIFACT_REGISTRY["additional_replacement_bindings"][0]))
if (
        _BALANCED_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
        _BALANCED_BINDING["logical_presentation_identity_profile"] !=
            _LOGICAL_PROFILE or
        _BALANCED_BINDING["validity_proposition_identity_profile"] !=
            _PROPOSITION_PROFILE or
        _BALANCED_BINDING["encoding_profiles"] != [DENSE_ENCODING] or
        _BALANCED_BINDING["coordinate_convention"] != COORDINATE_CONVENTION or
        _BALANCED_BINDING["gauge_action"] != GAUGE_ACTION or
        _BALANCED_BINDING["value_language"] != VALUE_LANGUAGE or
        _BALANCED_BINDING["coordinate_order"] != COORDINATE_ORDER or
        _BALANCED_BINDING["drinfeld_lineage_convention"] !=
            DRINFELD_LINEAGE_CONVENTION):
    raise RuntimeError(
        "balanced implementation differs from its bound artifact contract")
# ``load_registry`` immediately above has fully validated the exact registry
# and its predecessor chain.  These three profiles are the complete new-entry
# set in that freshly validated document, so selecting them by exact profile
# key avoids re-running the same immutable registry proof three more times.
_PROFILE_ENTRIES = {
    row["identity_profile"]: _copy
    for row in _IDENTITY_REGISTRY["additional_entries"]
    for _copy in [CI.loads_exact_json(CI.canonical_json(row))]
}
if set(_PROFILE_ENTRIES) != {
        profile["identity_profile"]
        for profile in (_BLOB_PROFILE, _LOGICAL_PROFILE, _PROPOSITION_PROFILE)}:
    raise RuntimeError("balanced artifact identity entry set changed")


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
            "balanced artifact identity differs from its bound profile")
    return identity


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _parent_data(identity):
    R_ARTIFACT.validate_logical_presentation_identity(identity)
    r_payload = identity["payload"]
    f_identity = r_payload["f_logical_presentation"]
    f_payload, n_payload, multiplicities = R_ARTIFACT._parent_data(f_identity)
    return r_payload, f_identity, f_payload, n_payload, multiplicities


def _coordinate_key(entry):
    if not isinstance(entry, dict) or set(entry) != {"label", "value"}:
        raise ValueError("balanced coordinate entry has an invalid shape")
    return entry["label"]


def _entry(label, value):
    return {"label": label, "value": _copy_exact(value)}


def _decode_document(document):
    jsonschema.validate(document, _load_blob_schema())
    parent = document["r_logical_presentation"]
    _r_payload, _f_identity, _f_payload, n_payload, _multiplicities = (
        _parent_data(parent))
    labels = n_payload["basis_labels"]
    supplied = {}
    for row in document["entries"]:
        label = _coordinate_key(row)
        if label in supplied:
            raise ValueError("balanced blob repeats one simple-object coordinate")
        if label not in labels:
            raise ValueError("balanced blob uses a label outside its R parent")
        R_ARTIFACT.F_ARTIFACT._validate_algnum(row["value"])
        supplied[label] = _copy_exact(row["value"])
    if set(supplied) != set(labels):
        raise ValueError(
            "balanced blob does not state every simple-object coordinate")
    return labels, supplied


def _logical_payload(document, labels, values):
    parent = document["r_logical_presentation"]
    _r_payload, _f_identity, _f_payload, n_payload, _multiplicities = (
        _parent_data(parent))
    return {
        "schema": LOGICAL_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "r_logical_presentation": _copy_exact(parent),
        "basis_labels": list(labels),
        "unit_label": n_payload["unit_label"],
        "dual_labels": list(n_payload["dual_labels"]),
        "coordinate_convention": COORDINATE_CONVENTION,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "drinfeld_lineage_convention": DRINFELD_LINEAGE_CONVENTION,
        "coordinate_count": len(labels),
        "coordinates": [_entry(label, values[label]) for label in labels],
    }


def decode_balanced_blob(raw):
    """Decode canonical exact JSON bytes without issuing a balanced verdict."""
    if not isinstance(raw, bytes):
        raise ValueError("balanced physical blob must be exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("balanced physical blob is not UTF-8") from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError(
            "balanced physical blob is not canonical exact JSON bytes")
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
        "drinfeld_lineage_established": False,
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
        "schema", "artifact_profile", "r_logical_presentation",
        "basis_labels", "unit_label", "dual_labels",
        "coordinate_convention", "gauge_action", "value_language",
        "coordinate_order", "drinfeld_lineage_convention",
        "coordinate_count", "coordinates",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != LOGICAL_SCHEMA or
            payload.get("artifact_profile") != ARTIFACT_PROFILE or
            payload.get("coordinate_convention") != COORDINATE_CONVENTION or
            payload.get("gauge_action") != GAUGE_ACTION or
            payload.get("value_language") != VALUE_LANGUAGE or
            payload.get("coordinate_order") != COORDINATE_ORDER or
            payload.get("drinfeld_lineage_convention") !=
                DRINFELD_LINEAGE_CONVENTION):
        raise ValueError("invalid balanced logical-presentation profile")
    parent = payload["r_logical_presentation"]
    _r_payload, _f_identity, _f_payload, n_payload, _multiplicities = (
        _parent_data(parent))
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
            "balanced logical presentation changed its complete R-parent universe")
    for row in coordinates:
        R_ARTIFACT.F_ARTIFACT._validate_algnum(row["value"])
    CI.canonical_bytes(payload)
    return payload


def validate_logical_presentation_identity(identity):
    _validate_identity(_LOGICAL_PROFILE, identity)
    _validate_logical_payload(identity["payload"])
    return identity


def validate_decoding(raw, decoding):
    expected = decode_balanced_blob(raw)
    if decoding != expected:
        raise ValueError("balanced blob-to-logical decoding receipt changed")
    validate_blob_identity(decoding["physical_blob"])
    validate_logical_presentation_identity(decoding["logical_presentation"])
    return decoding


def _replay_transport(logical_identity):
    validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    spec = R_ARTIFACT._transport_spec(payload["r_logical_presentation"])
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


def _validate_exact_label_map(values, labels, label):
    if not isinstance(values, dict) or set(values) != set(labels):
        raise RuntimeError(label + " does not cover every parent label")
    for value in values.values():
        R_ARTIFACT.F_ARTIFACT._validate_algnum(value)
    return values


def _run_replay(logical_identity):
    spec, coordinates = _replay_transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for exact "
            "balanced replay")
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "r-parent.spec.json")
        child_path = os.path.join(temporary, "balanced-child.json")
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
        raise RuntimeError("exact balanced replay process failed" + suffix)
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
        raise RuntimeError("exact balanced replay emitted an invalid receipt")
    row = replay["ordinary"]
    row_required = {
        "checker", "outcome", "detail",
        "complete_balancing_channel_count", "lineage_evidence",
    }
    if (
            not isinstance(row, dict) or set(row) != row_required or
            not all(isinstance(row[field], str)
                    for field in ("checker", "outcome", "detail")) or
            not isinstance(row["complete_balancing_channel_count"], int) or
            isinstance(row["complete_balancing_channel_count"], bool) or
            row["complete_balancing_channel_count"] < 1):
        raise RuntimeError("exact balanced replay emitted an invalid checker row")
    evidence = row["lineage_evidence"]
    if row["outcome"] != "PROVED":
        if evidence is not None:
            raise RuntimeError(
                "non-proved balanced replay carried positive lineage evidence")
        return replay

    labels = logical_identity["payload"]["basis_labels"]
    transported_labels = spec["labels"]
    if len(transported_labels) != len(labels):
        raise RuntimeError("balanced replay transport changed the label count")
    pullback = dict(zip(transported_labels, labels))
    exact_map_fields = (
        "fair_unit_channel_braidings", "drinfeld_duality_factors",
        "drinfeld_scalars", "induced_pivotal_coordinates",
        "induced_pivotal_quantum_dimensions")
    for field in exact_map_fields:
        values = evidence.get(field)
        if not isinstance(values, dict) or set(values) != set(transported_labels):
            raise RuntimeError(
                field + " does not cover every transported parent label")
        evidence[field] = {
            pullback[label]: values[label] for label in transported_labels}
    failures = evidence.get("ribbon_failure_labels")
    if (
            not isinstance(failures, list) or
            any(label not in pullback for label in failures)):
        raise RuntimeError(
            "balanced replay ribbon failures use an unknown transported label")
    evidence["ribbon_failure_labels"] = [
        pullback[label] for label in failures]

    evidence_required = {
        "reconstructed_balancing_block_count", "balanced", "ribbon",
        "ribbon_failure_labels", "drinfeld_lineage_convention",
        "fair_unit_channel_braidings", "drinfeld_duality_factors",
        "drinfeld_scalars", "induced_pivotal_coordinates",
        "induced_pivotal_quantum_dimensions", "induced_pivotal_spherical",
        "ribbon_spherical_agreement",
    }
    if (
            not isinstance(evidence, dict) or set(evidence) != evidence_required or
            evidence["reconstructed_balancing_block_count"] !=
                row["complete_balancing_channel_count"] or
            evidence["balanced"] is not True or
            not isinstance(evidence["ribbon"], bool) or
            not isinstance(evidence["induced_pivotal_spherical"], bool) or
            evidence["ribbon_spherical_agreement"] is not True or
            evidence["ribbon"] != evidence["induced_pivotal_spherical"] or
            evidence["drinfeld_lineage_convention"] !=
                DRINFELD_LINEAGE_CONVENTION or
            not isinstance(evidence["ribbon_failure_labels"], list) or
            len(evidence["ribbon_failure_labels"]) !=
                len(set(evidence["ribbon_failure_labels"])) or
            any(label not in labels
                for label in evidence["ribbon_failure_labels"])):
        raise RuntimeError("proved balanced replay has invalid lineage evidence")
    for field in exact_map_fields:
        _validate_exact_label_map(evidence[field], labels, field)
    return replay


def _derived_pivotal_bundle(
        balanced_logical_identity, r_validity_proposition, replay):
    balanced_payload = balanced_logical_identity["payload"]
    r_parent = balanced_payload["r_logical_presentation"]
    f_parent = r_parent["payload"]["f_logical_presentation"]
    f_validity = r_validity_proposition["payload"]["f_validity_proposition"]
    coordinates = replay["ordinary"]["lineage_evidence"][
        "induced_pivotal_coordinates"]
    document = PIVOTAL.blob_document_from_coordinates(f_parent, coordinates)
    raw = CI.canonical_bytes(document)
    decoding = PIVOTAL.decode_pivotal_blob(raw)
    PIVOTAL.validate_decoding(raw, decoding)
    proposition = PIVOTAL.build_validity_proposition(
        decoding["logical_presentation"], f_validity)
    payload = proposition["payload"]
    evidence = replay["ordinary"]["lineage_evidence"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["classification"] != {
                "pivotal": True,
                "spherical": evidence["induced_pivotal_spherical"],
            }):
        raise RuntimeError(
            "Drinfeld-derived pivotal artifact disagrees with pivotal replay")
    return {
        "derivation": (
            "verifier-derived-from-exact-f-r-theta-no-producer-premise@v1"),
        "decoding": _copy_exact(decoding),
        "validity_proposition": _copy_exact(proposition),
        "semantic_subject": None,
    }


def _proposition_payload(logical_identity, r_validity_proposition):
    validate_logical_presentation_identity(logical_identity)
    R_ARTIFACT.validate_validity_proposition(r_validity_proposition)
    r_payload = r_validity_proposition["payload"]
    parent = logical_identity["payload"]["r_logical_presentation"]
    if not _same_identity(r_payload["logical_presentation"], parent):
        raise ValueError(
            "balanced validity proposition binds a different R presentation")
    if r_payload["outcome"] != "PROVED_VALID":
        raise ValueError(
            "balanced validity requires a proved-valid exact R parent")

    replay = _run_replay(logical_identity)
    ordinary = replay["ordinary"]
    if ordinary["outcome"] == "PROVED":
        outcome = "PROVED_VALID"
        evidence = ordinary["lineage_evidence"]
        classification = {
            "balanced": True,
            "ribbon": evidence["ribbon"],
        }
        derived_pivotal = _derived_pivotal_bundle(
            logical_identity, r_validity_proposition, replay)
    elif ordinary["outcome"] == "DISPROVED":
        outcome = "PROVED_INVALID"
        classification = None
        derived_pivotal = None
    else:
        outcome = "UNRESOLVED"
        classification = None
        derived_pivotal = None

    f_parent = parent["payload"]["f_logical_presentation"]
    n_payload = f_parent["payload"]["n_logical_presentation"]["payload"]
    genuine_multiplicity = any(
        value > 1 for value in n_payload["coefficients"])
    equivalence_status = (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2"
        if genuine_multiplicity else
        "PENDING_CONTENT_BOUND_BALANCED_AND_INDUCED_PIVOTAL_PARENT_"
        "STABILIZER_COMPONENT")
    return {
        "schema": PROPOSITION_SCHEMA,
        "profile": "BalancedBraidedFusionCategoryProfile@v1",
        "logical_presentation": _copy_exact(logical_identity),
        "r_validity_proposition": _copy_exact(r_validity_proposition),
        "braided_parent_presentation": _copy_exact(parent),
        "fusion_parent_presentation": _copy_exact(f_parent),
        "exact_local_replay": replay,
        "outcome": outcome,
        "classification": classification,
        "derived_pivotal": derived_pivotal,
        "semantic_identity_resolution": {
            "required": True,
            "computed": False,
            "genuine_multiplicity": genuine_multiplicity,
            "status": equivalence_status,
        },
        "semantic_subject": None,
        "ribbon_subject": None,
        "global_refinement_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    }


def build_validity_proposition(logical_identity, r_validity_proposition):
    """Replay one balanced child without solving child-set equivalence."""
    return _mint(
        _PROPOSITION_PROFILE,
        _proposition_payload(logical_identity, r_validity_proposition))


def validate_validity_proposition(identity):
    _validate_identity(_PROPOSITION_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != PROPOSITION_SCHEMA or
            "logical_presentation" not in payload or
            "r_validity_proposition" not in payload):
        raise ValueError("invalid balanced validity proposition body")
    expected = build_validity_proposition(
        payload["logical_presentation"],
        payload["r_validity_proposition"])
    if not _same_identity(identity, expected):
        raise ValueError(
            "balanced validity proposition does not replay exactly")
    return identity


def semantic_subject_from_proposition(_proposition_identity):
    raise ValueError(
        "local balanced validity does not mint a balanced or ribbon child; "
        "the applicable content-bound parent-stabilizer and induced-pivotal "
        "subject component is required")


def blob_document_from_coordinates(r_logical_presentation, coordinates):
    """Build dense transport bytes from one complete label-to-twist mapping."""
    _r_payload, _f_identity, _f_payload, n_payload, _multiplicities = (
        _parent_data(r_logical_presentation))
    labels = n_payload["basis_labels"]
    if not isinstance(coordinates, dict) or set(coordinates) != set(labels):
        raise ValueError(
            "balanced coordinate mapping must contain exactly the R-parent labels")
    for value in coordinates.values():
        R_ARTIFACT.F_ARTIFACT._validate_algnum(value)
    return {
        "schema": BLOB_SCHEMA,
        "encoding_profile": DENSE_ENCODING,
        "r_logical_presentation": _copy_exact(r_logical_presentation),
        "coordinate_convention": COORDINATE_CONVENTION,
        "gauge_action": GAUGE_ACTION,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "drinfeld_lineage_convention": DRINFELD_LINEAGE_CONVENTION,
        "omitted_coordinate_semantics": DENSE_OMISSION,
        "entries": [_entry(label, coordinates[label]) for label in labels],
    }
