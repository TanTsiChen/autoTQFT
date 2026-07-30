"""Content-bound scalar compatible-unitarity witness for ADR 0034.

The artifact binds one complete exact scalar fusion-space Gram family to one
proved ribbon child.  Its proposition replays the braided parent, the balanced
and Drinfeld lineage, the supplied parent metric, and the Galindo same-child
identification.  It does not search over metrics or claim matrix, census,
release, writer, or product authority.
"""

import functools
import hashlib
import json
import os
import subprocess
import tempfile

import jsonschema

import atlas_balanced_primary_artifact as BALANCED
import atlas_balanced_scalar_subject as BALANCED_SUBJECT
import atlas_subject_artifact_registry_v11 as ARTIFACT_CONTRACT
import canonical_identity as CI
import identity_domain_registry_artifact_v7 as ARTIFACT_IDENTITIES
import identity_domain_registry_successor as ATLAS_IDENTITIES
import kb_identity_v2 as K2
import scalar_refinement_artifact as REFINEMENT


ARTIFACT_PROFILE = "compatible_unitary_metric"
BLOB_SCHEMA = "atlas-compatible-unitary-metric-blob@v1-candidate"
LOGICAL_SCHEMA = "atlas-compatible-unitary-metric-witness@v1"
DECODING_SCHEMA = (
    "atlas-compatible-unitary-metric-artifact-decoding@v1-candidate")
PROPOSITION_SCHEMA = (
    "atlas-compatible-unitary-ribbon-category-validity-proposition@"
    "v1-candidate")
REPLAY_SCHEMA = "atlas-compatible-unitary-exact-replay@v1-candidate"
REPLAY_INPUT_SCHEMA = (
    "atlas-compatible-unitary-replay-input@v1-candidate")

DENSE_ENCODING = "dense-all-scalar-fusion-space-gram-values@v1"
METRIC_MODEL = "fusion_space_gram@v1"
METRIC_CONVENTION = (
    "hermitian-gram-on-hom-c-to-a-tensor-b-source-basis@v1")
GAUGE_ACTION = "G-prime=U-inverse-dagger-G-U-inverse@v1"
CONJUGATION_EMBEDDING = "qqbar_standard_complex_conjugation@v1"
VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
COORDINATE_ORDER = "r-parent-n-support-basis-label-lexicographic@v1"
DENSE_OMISSION = "none-every-nonzero-scalar-fusion-channel-explicit@v1"
IDENTIFICATION_PROFILE = (
    "galindo-3.2-3.4-3.5__positive-dimension-child-identification@v1")
CHILD_CHECKER = (
    "Verify.verify_balanced_pivotal_lineage_v2+Verify._classify_"
    "unitary_ribbon_child@reuse-exact-parent-v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
BLOB_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_compatible_unitary_metric_blob_v1_candidate.schema.json")
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_compatible_unitary_primary_artifact_driver.jl")

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "compatible-unitary-metric-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_WITNESS_PROFILE = {
    "object_kind": "atlas_profile_witness_artifact",
    "identity_profile": "complete-positive-dagger-metric-witness-body@v1",
    "equivalence_ruleset": "exact-positive-dagger-metric-witness-equality@v1",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": (
        "compatible-unitary-ribbon-category-validity-proposition-body@v1"),
    "equivalence_ruleset": (
        "exact-balanced-parent-metric-ribbon-child-theorem-proof-body-"
        "equality@v1"),
}
_RIBBON_PROFILE = {
    "object_kind": "ribbon_refinement_child",
    "identity_profile": "ribbon-refinement-child-key@v2",
    "equivalence_ruleset": (
        "restricted-balanced-and-induced-spherical-child-equivalence@v2"),
}
_BALANCED_CHILD_PROFILE = BALANCED_SUBJECT.BALANCED_CHILD_PROFILE
_SPHERICAL_PROFILE = BALANCED_SUBJECT.SPHERICAL_PROFILE
_PIVOTAL_CHILD_PROFILE = BALANCED_SUBJECT.PIVOTAL_CHILD_PROFILE

_ARTIFACT_ID_REGISTRY, _ARTIFACT_ID_RAW = (
    ARTIFACT_IDENTITIES.load_registry(
        expected_semantic_sha256=
            ARTIFACT_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
        base_document=BALANCED._IDENTITY_REGISTRY))
_ATLAS_ID_REGISTRY = BALANCED_SUBJECT._WRAPPER_REGISTRY
_ATLAS_ID_RAW = None
if (
        hashlib.sha256(
            CI.canonical_bytes(_ATLAS_ID_REGISTRY)).hexdigest() !=
            ATLAS_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256 or
        _ATLAS_ID_REGISTRY.get("schema") != ATLAS_IDENTITIES.SCHEMA):
    raise RuntimeError(
        "prevalidated Atlas identity registry differs from its exact binding")
_ARTIFACT_REGISTRY, _ARTIFACT_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    base_document=BALANCED_SUBJECT._ARTIFACT_REGISTRY,
    artifact_identity_document=_ARTIFACT_ID_REGISTRY,
    atlas_identity_document=_ATLAS_ID_REGISTRY)
_BINDING = CI.loads_exact_json(CI.canonical_json(
    _ARTIFACT_REGISTRY["replacement_bindings"][0]))
_SCALAR_PROFILE = _BINDING["scalar_witness_profile"]
if (
        _BINDING["id"] != ARTIFACT_PROFILE or
        _BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
        _BINDING["logical_witness_identity_profile"] != _WITNESS_PROFILE or
        _BINDING["validity_proposition_identity_profile"] !=
            _PROPOSITION_PROFILE or
        _BINDING["semantic_subject_identity_profile"] != _RIBBON_PROFILE or
        _SCALAR_PROFILE["encoding_profile"] != DENSE_ENCODING or
        _SCALAR_PROFILE["metric_model"] != METRIC_MODEL or
        _SCALAR_PROFILE["metric_convention"] != METRIC_CONVENTION or
        _SCALAR_PROFILE["gauge_action"] != GAUGE_ACTION or
        _SCALAR_PROFILE["conjugation_embedding"] != CONJUGATION_EMBEDDING):
    raise RuntimeError(
        "compatible-unitarity implementation differs from its artifact "
        "contract")

def _identity_profile_key(profile):
    return (
        profile["object_kind"], profile["identity_profile"],
        profile["equivalence_ruleset"])


_REQUIRED_IDENTITY_PROFILES = (
    _BLOB_PROFILE, _WITNESS_PROFILE, _PROPOSITION_PROFILE, _RIBBON_PROFILE,
    _BALANCED_CHILD_PROFILE, _SPHERICAL_PROFILE, _PIVOTAL_CHILD_PROFILE,
)
# Resolve against the complete base-plus-successor registry, not merely the
# overlay's ``additional_entries``.  The public resolver validates the entire
# effective profile set and requires every requested full profile key to occur
# exactly once before any artifact can be decoded or minted.
_RESOLVED_IDENTITY_PROFILES = ARTIFACT_IDENTITIES.resolve_profiles(
    _ARTIFACT_ID_REGISTRY, _REQUIRED_IDENTITY_PROFILES,
    expected_registry_semantic_sha256=
        ARTIFACT_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_PROFILE_ENTRIES = {
    _identity_profile_key(profile):
        _RESOLVED_IDENTITY_PROFILES[profile["identity_profile"]]
    for profile in _REQUIRED_IDENTITY_PROFILES
}
if len(_PROFILE_ENTRIES) != len(_REQUIRED_IDENTITY_PROFILES):
    raise RuntimeError(
        "compatible-unitarity identity profile request is not unique")


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _load_blob_schema():
    with open(BLOB_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _entry_for(profile):
    return _PROFILE_ENTRIES[_identity_profile_key(profile)]


def _mint(profile, payload):
    entry = _entry_for(profile)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_identity(profile, identity):
    entry = _entry_for(profile)
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError(
            "compatible-unitarity identity differs from its bound profile")
    return identity


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _parent_data(balanced_identity):
    BALANCED.validate_logical_presentation_identity(balanced_identity)
    balanced_payload = balanced_identity["payload"]
    r_parent = balanced_payload["r_logical_presentation"]
    _r_payload, f_parent, _f_payload, n_payload, multiplicities = (
        BALANCED._parent_data(r_parent))
    return balanced_payload, r_parent, f_parent, n_payload, multiplicities


def _metric_universe(balanced_identity):
    _balanced, _r, _f, n_payload, multiplicities = _parent_data(
        balanced_identity)
    if any(value > 1 for value in multiplicities.values()):
        raise ValueError(
            "scalar compatible-unitarity artifact refuses genuine "
            "multiplicity; the matrix checker remains a separate capability")
    labels = n_payload["basis_labels"]
    return [
        (a, b, c)
        for a in labels for b in labels for c in labels
        if multiplicities[(a, b, c)] > 0]


def _coordinate_key(row):
    if not isinstance(row, dict) or set(row) != {"a", "b", "c", "value"}:
        raise ValueError(
            "compatible-unitarity Gram coordinate has an invalid shape")
    return row["a"], row["b"], row["c"]


def _coordinate_row(key, value):
    a, b, c = key
    return {"a": a, "b": b, "c": c, "value": _copy_exact(value)}


def _validate_refinement_child(identity, profile, *, kind, parent_level):
    """Validate one complete child body and its exact typed parent."""
    _validate_identity(profile, identity)
    payload = identity["payload"]
    if not isinstance(payload, dict) or "parent" not in payload:
        raise ValueError(
            "compatible-unitarity artifact has a malformed refinement child")
    K2.validate_identity_reference(payload["parent"])
    parent = payload["parent"]["canonical_identity"]
    K2.validate_spine_identity(parent, expected_level=parent_level)
    based_ring = parent["payload"]["based_ring_identity"]["payload"]
    rank = based_ring["rank"]
    REFINEMENT._validate_child_identity(
        identity, kind=kind, rank=rank, parent_identity=parent)
    if payload["canonical_labels"] != based_ring["labels"]:
        raise ValueError(
            "compatible-unitarity refinement child changed its canonical "
            "parent labels")
    return parent


def _validate_ribbon_subject(identity):
    _validate_identity(_RIBBON_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != "ribbon-refinement-child-key@v2" or
            set(payload) != {
                "schema", "balanced_child", "induced_spherical_child"}):
        raise ValueError(
            "compatible-unitarity artifact has a malformed ribbon subject")
    for field in ("balanced_child", "induced_spherical_child"):
        K2.validate_identity_reference(payload[field])

    balanced = payload["balanced_child"]["canonical_identity"]
    balanced_parent = _validate_refinement_child(
        balanced, _BALANCED_CHILD_PROFILE,
        kind="balanced", parent_level="R")

    spherical = payload["induced_spherical_child"]["canonical_identity"]
    _validate_identity(_SPHERICAL_PROFILE, spherical)
    spherical_payload = spherical["payload"]
    if (
            not isinstance(spherical_payload, dict) or
            set(spherical_payload) != {"schema", "pivotal_child"} or
            spherical_payload.get("schema") !=
                BALANCED_SUBJECT.SPHERICAL_KEY_SCHEMA):
        raise ValueError(
            "compatible-unitarity artifact has a malformed spherical child")
    K2.validate_identity_reference(spherical_payload["pivotal_child"])
    pivotal_parent = _validate_refinement_child(
        spherical_payload["pivotal_child"]["canonical_identity"],
        _PIVOTAL_CHILD_PROFILE, kind="pivotal", parent_level="F")
    if not _same_identity(
            pivotal_parent, K2.expected_f_parent_identity(balanced_parent)):
        raise ValueError(
            "compatible-unitarity ribbon wrapper changed the exact "
            "braided-to-fusion parent relation")
    return identity


def _decode_document(document):
    jsonschema.validate(document, _load_blob_schema())
    balanced = document["balanced_logical_presentation"]
    universe = _metric_universe(balanced)
    _validate_ribbon_subject(document["ribbon_subject"])
    rows = document["entries"]
    if [_coordinate_key(row) for row in rows] != universe:
        raise ValueError(
            "compatible-unitarity blob is not the complete canonical scalar "
            "Gram universe")
    values = {}
    for row in rows:
        key = _coordinate_key(row)
        if key in values:
            raise ValueError(
                "compatible-unitarity blob repeats one Gram coordinate")
        BALANCED.R_ARTIFACT.F_ARTIFACT._validate_algnum(row["value"])
        values[key] = _copy_exact(row["value"])
    return universe, values


def _logical_payload(document, universe, values):
    balanced = document["balanced_logical_presentation"]
    _balanced, _r, _f, n_payload, _multiplicities = _parent_data(balanced)
    return {
        "schema": LOGICAL_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "balanced_logical_presentation": _copy_exact(balanced),
        "ribbon_subject": _copy_exact(document["ribbon_subject"]),
        "basis_labels": list(n_payload["basis_labels"]),
        "unit_label": n_payload["unit_label"],
        "metric_model": METRIC_MODEL,
        "metric_convention": METRIC_CONVENTION,
        "gauge_action": GAUGE_ACTION,
        "conjugation_embedding": CONJUGATION_EMBEDDING,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "metric_coordinate_count": len(universe),
        "gram_coordinates": [
            _coordinate_row(key, values[key]) for key in universe],
        "metric_existence_claimed": False,
        "metric_orbit_quotient_claimed": False,
    }


def decode_compatible_unitary_blob(raw):
    """Decode canonical bytes without issuing a unitarity verdict."""
    if not isinstance(raw, bytes):
        raise ValueError(
            "compatible-unitarity physical blob must be exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "compatible-unitarity physical blob is not UTF-8") from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError(
            "compatible-unitarity physical blob is not canonical exact JSON")
    universe, values = _decode_document(document)
    return {
        "schema": DECODING_SCHEMA,
        "artifact_profile": ARTIFACT_PROFILE,
        "encoding_profile": document["encoding_profile"],
        "physical_blob": _mint(_BLOB_PROFILE, document),
        "logical_witness": _mint(
            _WITNESS_PROFILE,
            _logical_payload(document, universe, values)),
        "profile_validity_established": False,
        "parent_unitarizability_established": False,
        "child_compatible_unitarity_established": False,
        "metric_existence_search_computed": False,
        "metric_orbit_quotient_computed": False,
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
        "schema", "artifact_profile", "balanced_logical_presentation",
        "ribbon_subject", "basis_labels", "unit_label", "metric_model",
        "metric_convention", "gauge_action", "conjugation_embedding",
        "value_language", "coordinate_order", "metric_coordinate_count",
        "gram_coordinates", "metric_existence_claimed",
        "metric_orbit_quotient_claimed",
    }
    if (
            not isinstance(payload, dict) or set(payload) != required or
            payload.get("schema") != LOGICAL_SCHEMA or
            payload.get("artifact_profile") != ARTIFACT_PROFILE or
            payload.get("metric_model") != METRIC_MODEL or
            payload.get("metric_convention") != METRIC_CONVENTION or
            payload.get("gauge_action") != GAUGE_ACTION or
            payload.get("conjugation_embedding") != CONJUGATION_EMBEDDING or
            payload.get("value_language") != VALUE_LANGUAGE or
            payload.get("coordinate_order") != COORDINATE_ORDER or
            payload.get("metric_existence_claimed") is not False or
            payload.get("metric_orbit_quotient_claimed") is not False):
        raise ValueError(
            "invalid compatible-unitarity logical-witness profile")
    balanced = payload["balanced_logical_presentation"]
    universe = _metric_universe(balanced)
    _balanced, _r, _f, n_payload, _multiplicities = _parent_data(balanced)
    _validate_ribbon_subject(payload["ribbon_subject"])
    rows = payload["gram_coordinates"]
    if (
            payload["basis_labels"] != n_payload["basis_labels"] or
            payload["unit_label"] != n_payload["unit_label"] or
            payload["metric_coordinate_count"] != len(universe) or
            not isinstance(rows, list) or
            [_coordinate_key(row) for row in rows] != universe):
        raise ValueError(
            "compatible-unitarity logical witness changed its complete "
            "parent universe")
    for row in rows:
        BALANCED.R_ARTIFACT.F_ARTIFACT._validate_algnum(row["value"])
    CI.canonical_bytes(payload)
    return payload


def validate_logical_witness_identity(identity):
    _validate_identity(_WITNESS_PROFILE, identity)
    _validate_logical_payload(identity["payload"])
    return identity


def validate_decoding(raw, decoding):
    expected = decode_compatible_unitary_blob(raw)
    if decoding != expected:
        raise ValueError(
            "compatible-unitarity blob-to-witness decoding changed")
    validate_blob_identity(decoding["physical_blob"])
    validate_logical_witness_identity(decoding["logical_witness"])
    return decoding


def _replay_transport(logical_identity):
    validate_logical_witness_identity(logical_identity)
    payload = logical_identity["payload"]
    balanced = payload["balanced_logical_presentation"]
    spec, theta_input = BALANCED._replay_transport(balanced)
    source_labels = payload["basis_labels"]
    tokens = spec["labels"]
    if len(source_labels) != len(tokens):
        raise RuntimeError(
            "compatible-unitarity transport changed the parent rank")
    token = dict(zip(source_labels, tokens))
    rows = [
        {
            "a": token[row["a"]],
            "b": token[row["b"]],
            "c": token[row["c"]],
            "value": _copy_exact(row["value"]),
        }
        for row in payload["gram_coordinates"]]
    return spec, {
        "schema": REPLAY_INPUT_SCHEMA,
        "theta": _copy_exact(theta_input["coordinates"]),
        "gram_entries": rows,
    }, source_labels, tokens


def _pullback_exact_map(values, source_labels, tokens, label):
    if not isinstance(values, dict) or set(values) != set(tokens):
        raise RuntimeError(label + " does not cover every transported label")
    pullback = dict(zip(tokens, source_labels))
    result = {}
    for token in tokens:
        value = values[token]
        BALANCED.R_ARTIFACT.F_ARTIFACT._validate_algnum(value)
        result[pullback[token]] = value
    return result


def _validate_checker_row(row, checker):
    if (
            not isinstance(row, dict) or set(row) != {
                "checker", "outcome", "detail", "evidence"} or
            row.get("checker") != checker or
            not isinstance(row.get("outcome"), str) or
            not isinstance(row.get("detail"), str)):
        raise RuntimeError(
            "compatible-unitarity replay emitted a malformed checker row")
    return row


def _run_replay(logical_identity):
    spec, witness, source_labels, tokens = _replay_transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for exact "
            "compatible-unitarity replay")
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "scalar-fr-parent.spec.json")
        witness_path = os.path.join(temporary, "metric-witness.json")
        with open(spec_path, "wb") as handle:
            handle.write(CI.canonical_bytes(spec))
        with open(witness_path, "wb") as handle:
            handle.write(CI.canonical_bytes(witness))
        completed = subprocess.run(
            [
                julia, "--startup-file=no", "--history-file=no",
                "--project=" + project, JULIA_DRIVER, spec_path, witness_path,
            ],
            cwd=_REPO, text=True, capture_output=True, check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = "\n" + "\n".join(detail[-12:]) if detail else ""
        raise RuntimeError(
            "exact compatible-unitarity replay failed" + suffix)
    replay = CI.loads_exact_json(completed.stdout)
    required = {
        "schema", "braided_parent_replayed",
        "complete_scalar_metric_coordinate_universe",
        "metric_coordinate_count", "parent_metric_witness",
        "unitary_ribbon_child", "metric_existence_search_computed",
        "metric_orbit_quotient_computed",
        "global_refinement_enumeration_computed",
        "independent_mathematical_replay", "released_authority",
        "product_authority",
    }
    expected_count = len(logical_identity["payload"]["gram_coordinates"])
    if (
            not isinstance(replay, dict) or set(replay) != required or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("braided_parent_replayed") is not True or
            replay.get("complete_scalar_metric_coordinate_universe") is not
                True or
            replay.get("metric_coordinate_count") != expected_count or
            replay.get("metric_existence_search_computed") is not False or
            replay.get("metric_orbit_quotient_computed") is not False or
            replay.get("global_refinement_enumeration_computed") is not False or
            replay.get("independent_mathematical_replay") is not False or
            replay.get("released_authority") is not False or
            replay.get("product_authority") is not False):
        raise RuntimeError(
            "exact compatible-unitarity replay emitted an invalid receipt")
    parent = _validate_checker_row(
        replay["parent_metric_witness"],
        "Verify.verify_compatible_unitary_witness_v2")
    child = _validate_checker_row(
        replay["unitary_ribbon_child"],
        CHILD_CHECKER)
    if parent["outcome"] == "PROVED":
        evidence = parent["evidence"]
        if (
                not isinstance(evidence, dict) or
                evidence.get("compatible_unitarity") is not True or
                evidence.get("metric_model") != METRIC_MODEL or
                evidence.get("conjugation") != CONJUGATION_EMBEDDING or
                evidence.get("braiding_isometry_checked") is not True or
                evidence.get("negative_scope") != "candidate_witness_only"):
            raise RuntimeError(
                "proved compatible-unitarity parent evidence is malformed")
    elif parent["evidence"] is not None:
        raise RuntimeError(
            "non-proved parent metric row carried positive evidence")

    evidence = child["evidence"]
    if child["outcome"] == "PROVED":
        if (
                not isinstance(evidence, dict) or
                evidence.get("parent_unitarizability") != "PROVED" or
                evidence.get("child_compatible_unitarity") != "PROVED" or
                evidence.get("unitary_ribbon_compatibility") is not True or
                evidence.get("product_authority") is not False or
                evidence.get("identification_profile") !=
                    IDENTIFICATION_PROFILE or
                evidence.get("drinfeld_lineage_convention") !=
                    BALANCED.DRINFELD_LINEAGE_CONVENTION or
                parent["outcome"] != "PROVED"):
            raise RuntimeError(
                "proved compatible-unitarity child evidence is malformed")
    elif child["outcome"] == "DISPROVED":
        if (
                not isinstance(evidence, dict) or
                evidence.get("child_compatible_unitarity") != "DISPROVED" or
                evidence.get("obstruction") not in {
                    "exact_nonpositive_ribbon_quantum_dimension",
                    "exact_nonreal_ribbon_quantum_dimension",
                } or
                evidence.get("identification_profile") !=
                    IDENTIFICATION_PROFILE or
                evidence.get("product_authority") is not False):
            raise RuntimeError(
                "compatible-unitarity child obstruction is not exact")
    elif child["outcome"] == "UNRESOLVED":
        if (
                not isinstance(evidence, dict) or
                evidence.get("child_compatible_unitarity") != "UNRESOLVED" or
                evidence.get("negative_scope") !=
                    "rejected_candidate_metric_only" or
                evidence.get("product_authority") is not False or
                parent["outcome"] == "PROVED"):
            raise RuntimeError(
                "compatible-unitarity unresolved semantics changed")
    else:
        raise RuntimeError(
            "content-bound compatible-unitarity checker returned an "
            "unsupported outcome")

    if isinstance(evidence, dict):
        for field in ("induced_pivotal_coordinates", "quantum_dimensions"):
            if field in evidence:
                evidence[field] = _pullback_exact_map(
                    evidence[field], source_labels, tokens, field)
        labels = set(source_labels)
        for field in (
                "nonpositive_dimension_labels", "nonreal_dimension_labels"):
            if field in evidence:
                values = evidence[field]
                pullback = dict(zip(tokens, source_labels))
                if (
                        not isinstance(values, list) or
                        any(value not in pullback for value in values)):
                    raise RuntimeError(
                        "compatible-unitarity obstruction used an unknown "
                        "label")
                evidence[field] = [pullback[value] for value in values]
                if len(evidence[field]) != len(set(evidence[field])) or any(
                        value not in labels for value in evidence[field]):
                    raise RuntimeError(
                        "compatible-unitarity obstruction labels repeat")
    return replay


def _proposition_payload(logical_identity, balanced_validity_proposition):
    validate_logical_witness_identity(logical_identity)
    # The content-bound subject resolver performs the complete balanced
    # proposition replay before returning any identity.  Resolve first and
    # reuse that validation in this call instead of replaying the identical
    # proposition twice through nested public entry points.
    balanced_resolution = BALANCED_SUBJECT.resolve_scalar_subject(
        balanced_validity_proposition)
    balanced_payload = balanced_validity_proposition["payload"]
    logical_payload = logical_identity["payload"]
    if not _same_identity(
            logical_payload["balanced_logical_presentation"],
            balanced_payload["logical_presentation"]):
        raise ValueError(
            "compatible-unitarity witness binds a different balanced "
            "presentation")
    if balanced_payload["outcome"] != "PROVED_VALID":
        raise ValueError(
            "compatible-unitarity requires a proved-valid balanced child")
    if balanced_payload["classification"]["ribbon"] is not True:
        raise ValueError(
            "a balanced non-ribbon child is outside the compatible-unitary "
            "ribbon profile")

    ribbon_subject = balanced_resolution["ribbon_subject"]
    if ribbon_subject is None or not _same_identity(
            logical_payload["ribbon_subject"], ribbon_subject):
        raise ValueError(
            "compatible-unitarity witness changed the exact ribbon child")

    replay = _run_replay(logical_identity)
    parent = replay["parent_metric_witness"]
    child = replay["unitary_ribbon_child"]
    child_evidence = child["evidence"]
    lineage_evidence = balanced_payload["exact_local_replay"]["ordinary"][
        "lineage_evidence"]
    if child["outcome"] == "PROVED":
        if (
                child_evidence["induced_pivotal_coordinates"] !=
                    lineage_evidence["induced_pivotal_coordinates"] or
                child_evidence["quantum_dimensions"] !=
                    lineage_evidence["induced_pivotal_quantum_dimensions"]):
            raise RuntimeError(
                "compatible-unitarity replay changed the bound Drinfeld "
                "lineage")
        outcome = "PROVED_VALID"
    elif child["outcome"] == "DISPROVED":
        if child_evidence["quantum_dimensions"] != lineage_evidence[
                "induced_pivotal_quantum_dimensions"]:
            raise RuntimeError(
                "compatible-unitarity obstruction changed ribbon dimensions")
        outcome = "PROVED_INVALID"
    else:
        outcome = "UNRESOLVED"

    parent_status = (
        "PROVED" if parent["outcome"] == "PROVED" else "UNRESOLVED")
    child_status = {
        "PROVED": "PROVED",
        "DISPROVED": "DISPROVED",
        "UNRESOLVED": "UNRESOLVED",
    }[child["outcome"]]
    return {
        "schema": PROPOSITION_SCHEMA,
        "profile": "CompatibleUnitaryRibbonCategoryProfile@v1",
        "logical_witness": _copy_exact(logical_identity),
        "balanced_validity_proposition": _copy_exact(
            balanced_validity_proposition),
        "balanced_semantic_subject": _copy_exact(
            balanced_resolution["semantic_subject"]),
        "induced_pivotal_subject": _copy_exact(
            balanced_resolution["induced_pivotal_subject"]),
        "drinfeld_lineage_identity": _copy_exact(
            balanced_resolution["lineage_identity"]),
        "spherical_subject": _copy_exact(
            balanced_resolution["spherical_subject"]),
        "ribbon_subject": _copy_exact(ribbon_subject),
        "exact_local_replay": replay,
        "outcome": outcome,
        "classification": {
            "parent_unitarizability": parent_status,
            "child_compatible_unitarity": child_status,
            "unitary_ribbon_compatibility": child_status == "PROVED",
        },
        "semantic_subject": _copy_exact(ribbon_subject),
        "metric_existence_search_computed": False,
        "metric_orbit_quotient_computed": False,
        "global_refinement_enumeration_computed": False,
        "independent_mathematical_replay": False,
        "released_authority": False,
        "product_authority": False,
    }


def build_validity_proposition(
        logical_identity, balanced_validity_proposition):
    """Replay one supplied metric and its exact ribbon-child theorem path."""
    return _mint(
        _PROPOSITION_PROFILE,
        _proposition_payload(logical_identity, balanced_validity_proposition))


def validate_validity_proposition(identity):
    _validate_identity(_PROPOSITION_PROFILE, identity)
    payload = identity["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("schema") != PROPOSITION_SCHEMA or
            "logical_witness" not in payload or
            "balanced_validity_proposition" not in payload):
        raise ValueError(
            "invalid compatible-unitarity validity proposition body")
    expected = build_validity_proposition(
        payload["logical_witness"],
        payload["balanced_validity_proposition"])
    if not _same_identity(identity, expected):
        raise ValueError(
            "compatible-unitarity proposition does not replay exactly")
    return identity


def semantic_subject_from_proposition(proposition_identity):
    """Return the exact ribbon target; truth remains in the proposition."""
    validate_validity_proposition(proposition_identity)
    subject = proposition_identity["payload"]["semantic_subject"]
    _validate_ribbon_subject(subject)
    return _copy_exact(subject)


def validate_subject_from_proposition(
        proposition_identity, semantic_subject):
    expected = semantic_subject_from_proposition(proposition_identity)
    if not _same_identity(semantic_subject, expected):
        raise ValueError(
            "compatible-unitarity proposition changed its exact ribbon "
            "subject")
    return semantic_subject


def blob_document_from_metric(
        balanced_logical_presentation, ribbon_subject, gram_values):
    """Build canonical dense scalar Gram bytes for one exact ribbon child."""
    universe = _metric_universe(balanced_logical_presentation)
    _validate_ribbon_subject(ribbon_subject)
    if not isinstance(gram_values, dict) or set(gram_values) != set(universe):
        raise ValueError(
            "compatible-unitarity Gram mapping must contain every and only "
            "the nonzero parent channels")
    for value in gram_values.values():
        BALANCED.R_ARTIFACT.F_ARTIFACT._validate_algnum(value)
    return {
        "schema": BLOB_SCHEMA,
        "encoding_profile": DENSE_ENCODING,
        "balanced_logical_presentation": _copy_exact(
            balanced_logical_presentation),
        "ribbon_subject": _copy_exact(ribbon_subject),
        "metric_model": METRIC_MODEL,
        "metric_convention": METRIC_CONVENTION,
        "gauge_action": GAUGE_ACTION,
        "conjugation_embedding": CONJUGATION_EMBEDDING,
        "value_language": VALUE_LANGUAGE,
        "coordinate_order": COORDINATE_ORDER,
        "omitted_coordinate_semantics": DENSE_OMISSION,
        "entries": [
            _coordinate_row(key, gram_values[key]) for key in universe],
    }
