"""ADR 0034 proposal-only vertical slice for complete exact N data.

The slice keeps four layers separate:

* canonical physical blob bytes under a registered dense or sparse encoding;
* one complete ordered logical fusion-tensor presentation;
* an exact based-ring validity proposition replayed by two implementations;
* the existing canonical based-ring subject, minted only for a proved-valid
  presentation.

No function in this module admits a claim, migrates an old artifact, writes a
KB/product row, or releases a rule.
"""

import json
import os

import jsonschema

import atlas_n_based_ring_independent as INDEPENDENT
import atlas_subject_artifact_current_candidate as ARTIFACT_CONTRACT
import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES
import kb_identity_v2 as K2
import verify_based_ring as ORDINARY


ARTIFACT_PROFILE = "n_coordinates"
BLOB_SCHEMA = "atlas-n-coordinate-blob@v1-candidate"
LOGICAL_SCHEMA = "atlas-n-logical-coordinate-presentation@v2"
DECODING_SCHEMA = "atlas-n-artifact-decoding@v1-candidate"
PROPOSITION_SCHEMA = "atlas-n-based-ring-validity-proposition@v1-candidate"

DENSE_ENCODING = "dense-ordered-n-tensor@v1"
SPARSE_ENCODING = "sparse-positive-n-tensor@v1"
COORDINATE_ORDER = "basis-label-order-a-major-b-middle-c-minor@v1"
FUSION_CONVENTION = "N_ab^c=dim_Hom(c,a_tensor_b)@v1"
VALUE_LANGUAGE = "nonnegative-arbitrary-precision-integers@v1"
SPARSE_OMISSION_SEMANTICS = (
    "all-unlisted-ordered-triples-have-coefficient-zero@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
BLOB_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_n_coordinate_blob_v1_candidate.schema.json")

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "n-coordinate-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_LOGICAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-n-logical-coordinate-presentation@v2",
    "equivalence_ruleset":
        "exact-ordered-coordinate-presentation-equality@v2",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": "n-based-ring-validity-proposition-body@v1",
    "equivalence_ruleset":
        "exact-n-presentation-validity-proof-body-equality@v1",
}
_CURRENT_SUBJECT_VALIDITY_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": "n-based-ring-validity-proposition-body@v2",
    "equivalence_ruleset":
        "exact-n-presentation-validity-replay-body-equality@v2",
}

_IDENTITY_REGISTRY = IDENTITIES.open_default_current_identity_registry()
_ARTIFACT_REGISTRY = (
    ARTIFACT_CONTRACT.open_default_current_subject_artifact_registry())
_N_BINDING = _ARTIFACT_REGISTRY.resolve_artifact_binding("n_coordinates")
if (
        _N_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
        _N_BINDING["logical_presentation_identity_profile"] !=
            _LOGICAL_PROFILE or
        _N_BINDING["validity_proposition_identity_profile"] !=
            _CURRENT_SUBJECT_VALIDITY_PROFILE or
        _N_BINDING["encoding_profiles"] != [DENSE_ENCODING, SPARSE_ENCODING] or
        _N_BINDING["coordinate_order_profile"] != COORDINATE_ORDER or
        _N_BINDING["fusion_convention"] != FUSION_CONVENTION or
        _N_BINDING["value_language"] != VALUE_LANGUAGE or
        _N_BINDING["sparse_omission_semantics"] !=
            SPARSE_OMISSION_SEMANTICS or
        _N_BINDING["validity_profile"] !=
            "ordinary-plus-independent-exact-based-ring-no-subject@v2" or
        _N_BINDING["subject_remint_required"] is not True):
    raise RuntimeError("N implementation differs from its bound artifact contract")
# This module emits the retained local-validity v1 proposition.  The current
# subject contract deliberately requires the distinct v2 no-subject replay
# plus canonicalization before reminting a based-ring subject; that stronger
# validity mathematics remains in the ordinary/independent checkers below;
# canonicalization and native complete-Aut(N) normalization remain separate.
# The retired route/admission prototype is not a current entrypoint.
_PROFILE_ENTRIES = {
    profile["identity_profile"]: _IDENTITY_REGISTRY.resolve_profile(profile)
    for profile in (_BLOB_PROFILE, _LOGICAL_PROFILE, _PROPOSITION_PROFILE)
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _load_blob_schema():
    with open(BLOB_SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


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
        raise ValueError("N artifact identity differs from its bound profile")
    return identity


def _decode_document(document):
    schema = _load_blob_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    labels = document["basis_labels"]
    unit = document["unit_label"]
    dual = document["dual_labels"]
    if unit not in labels:
        raise ValueError("N blob unit is outside the declared object universe")
    if len(dual) != len(labels) or any(label not in labels for label in dual):
        raise ValueError("N blob duality is not a total object-valued map")
    rank = len(labels)
    size = rank ** 3
    encoding = document["encoding_profile"]
    if encoding == DENSE_ENCODING:
        coefficients = document["coefficients"]
        if (
                len(coefficients) != size or
                any(not _is_int(value) or value < 0 for value in coefficients)):
            raise ValueError("dense N blob does not cover every ordered triple")
        return list(coefficients)
    if encoding != SPARSE_ENCODING:
        raise ValueError("N blob uses an unregistered encoding")
    positions = {label: index for index, label in enumerate(labels)}
    coefficients = [0] * size
    seen = set()
    for row in document["fusion_coefficients"]:
        if (
                any(row[key] not in positions for key in ("a", "b", "c")) or
                not _is_int(row["n"]) or row["n"] <= 0):
            raise ValueError("sparse N row is outside its exact universe")
        key = (positions[row["a"]], positions[row["b"]], positions[row["c"]])
        if key in seen:
            raise ValueError("sparse N blob repeats one logical coordinate")
        seen.add(key)
        a, b, c = key
        coefficients[(a * rank + b) * rank + c] = row["n"]
    return coefficients


def _logical_payload(document, coefficients):
    return {
        "schema": LOGICAL_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "basis_labels": list(document["basis_labels"]),
        "unit_label": document["unit_label"],
        "dual_labels": list(document["dual_labels"]),
        "coordinate_order": document["coordinate_order"],
        "fusion_convention": document["fusion_convention"],
        "value_language": document["value_language"],
        "coefficients": list(coefficients),
    }


def decode_n_blob(raw):
    """Decode canonical exact JSON bytes without issuing a category verdict."""
    if not isinstance(raw, bytes):
        raise ValueError("N physical blob must be exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("N physical blob is not UTF-8") from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError("N physical blob is not canonical exact JSON bytes")
    coefficients = _decode_document(document)
    blob_identity = _mint(_BLOB_PROFILE, document)
    logical_identity = _mint(
        _LOGICAL_PROFILE, _logical_payload(document, coefficients))
    return {
        "schema": DECODING_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "encoding_profile": document["encoding_profile"],
        "physical_blob": blob_identity,
        "logical_presentation": logical_identity,
        "profile_validity_established": False,
        "semantic_subject_minted": False,
        "released_authority": False,
        "product_authority": False,
    }


def validate_blob_identity(identity):
    _validate_identity(_BLOB_PROFILE, identity)
    document = identity["payload"]
    _decode_document(document)
    # The accepted physical encodings are canonical exact JSON.  Therefore the
    # payload deterministically reconstructs the exact source bytes.
    CI.canonical_bytes(document)
    return identity


def _validate_logical_payload(payload):
    required = {
        "schema", "artifact_profile", "basis_labels", "unit_label",
        "dual_labels", "coordinate_order", "fusion_convention",
        "value_language", "coefficients",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != LOGICAL_SCHEMA or
            payload.get("artifact_profile") != ARTIFACT_PROFILE or
            payload.get("coordinate_order") != COORDINATE_ORDER or
            payload.get("fusion_convention") != FUSION_CONVENTION or
            payload.get("value_language") != VALUE_LANGUAGE):
        raise ValueError("invalid N logical-presentation profile")
    labels = payload["basis_labels"]
    if (
            not isinstance(labels, list) or not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(set(labels)) != len(labels) or
            payload["unit_label"] not in labels or
            not isinstance(payload["dual_labels"], list) or
            len(payload["dual_labels"]) != len(labels) or
            any(label not in labels for label in payload["dual_labels"]) or
            not isinstance(payload["coefficients"], list) or
            len(payload["coefficients"]) != len(labels) ** 3 or
            any(
                not _is_int(value) or value < 0
                for value in payload["coefficients"])):
        raise ValueError("N logical presentation is not coordinate-complete")
    CI.canonical_bytes(payload)
    return payload


def validate_logical_presentation_identity(identity):
    _validate_identity(_LOGICAL_PROFILE, identity)
    _validate_logical_payload(identity["payload"])
    return identity


def validate_decoding(raw, decoding):
    expected = decode_n_blob(raw)
    if decoding != expected:
        raise ValueError("N blob-to-logical decoding receipt changed")
    validate_blob_identity(decoding["physical_blob"])
    validate_logical_presentation_identity(decoding["logical_presentation"])
    return decoding


def _sparse_rows(payload):
    labels = payload["basis_labels"]
    rank = len(labels)
    rows = []
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = payload["coefficients"][(a * rank + b) * rank + c]
                if value:
                    rows.append([labels[a], labels[b], labels[c], value])
    return rows


def _ordinary_replay(payload):
    labels = payload["basis_labels"]
    tokens = ["o%d" % index for index in range(len(labels))]
    position = {label: index for index, label in enumerate(labels)}
    rows = []
    rank = len(labels)
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = payload["coefficients"][(a * rank + b) * rank + c]
                if value:
                    rows.append({
                        "a": tokens[a], "b": tokens[b], "c": tokens[c],
                        "n": value,
                    })
    spec = {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
        "basis_labels": tokens,
        "unit_label": tokens[position[payload["unit_label"]]],
        "dual": {
            tokens[index]: tokens[position[dual_label]]
            for index, dual_label in enumerate(payload["dual_labels"])
        },
        "fusion_coefficients": rows,
    }
    result = ORDINARY.check(spec)
    if result["outcome"] not in {ORDINARY.PROVED, ORDINARY.DISPROVED}:
        raise RuntimeError(
            "complete N presentation produced a non-scientific checker state")
    return result


def _proposition_payload(logical_identity):
    validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    ordinary = _ordinary_replay(payload)
    independent = INDEPENDENT.replay(payload)
    ordinary_valid = ordinary["outcome"] == ORDINARY.PROVED
    independent_valid = independent["outcome"] == "PROVED"
    if ordinary_valid != independent_valid:
        raise RuntimeError("independent based-ring replays disagree")
    semantic_subject = None
    outcome = "PROVED_INVALID"
    if ordinary_valid:
        semantic_subject = K2.mint_based_ring_identity(
            payload["basis_labels"], payload["unit_label"],
            _sparse_rows(payload))
        K2.validate_based_ring_identity(semantic_subject)
        outcome = "PROVED_VALID"
    return {
        "schema": PROPOSITION_SCHEMA,
        "profile": "BasedRingProfile@v1",
        "logical_presentation": _copy_exact(logical_identity),
        "ordinary_replay": ordinary,
        "independent_replay": independent,
        "outcome": outcome,
        "semantic_subject": semantic_subject,
        "released_authority": False,
        "product_authority": False,
    }


def build_validity_proposition(logical_identity):
    """Replay exact validity and mint a content-bound proposition identity."""
    return _mint(_PROPOSITION_PROFILE, _proposition_payload(logical_identity))


def validate_validity_proposition(identity):
    _validate_identity(_PROPOSITION_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != PROPOSITION_SCHEMA or
            "logical_presentation" not in payload):
        raise ValueError("invalid N validity proposition body")
    expected = build_validity_proposition(payload["logical_presentation"])
    if (
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError("N validity proposition does not replay exactly")
    return identity


def semantic_subject_from_proposition(proposition_identity):
    """Return a based-ring identity only after exact positive replay."""
    validate_validity_proposition(proposition_identity)
    payload = proposition_identity["payload"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["semantic_subject"] is None):
        raise ValueError("invalid N presentation has no semantic subject")
    K2.validate_based_ring_identity(payload["semantic_subject"])
    return _copy_exact(payload["semantic_subject"])
