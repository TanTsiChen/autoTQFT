"""Lightweight exact reader for the selected direct scalar/A1 Runtime.

The full :mod:`scalar_a1_release_runtime_contract` loader derives and checks
the selected profile graph, callback bindings, repository envelope, component
projection, and source relationships before it issues a process-local
capability.  Downstream exact-byte joins must not repeat that derivation merely
to recognize the already validated immutable Runtime record.

This module therefore checks only the frozen record language, selected content
identity, exact boundary fields, and artifact-reference shapes.  It imports
only the Python standard library, exposes no component resolver or Runtime
capability, grants no authority, and is not a substitute for the full Runtime
loader before scientific execution.  A later portable package/trust record
must authenticate the selected bytes; a digest is an address, not an equality
oracle, so equal addresses are still compared byte-for-byte.
"""

import hashlib
import json
import os
import re
import unicodedata


SCHEMA = "scalar-a1-release-runtime-contract@v1-candidate"
RUNTIME_VERSION = "autotqft-scalar-a1-release-runtime@candidate-1"
RUNTIME_PREFIX = "scalar-a1-release-runtime-sha256-"
SELECTED_RUNTIME_ID = (
    "scalar-a1-release-runtime-sha256-"
    "1d5e0b9b4011b1c120b6643075584f403519bff98701106927aed3cbc8cb755f")
SELECTED_SEMANTIC_SEED_ID = (
    "scalar-a1-release-semantic-seed-sha256-"
    "781c6482279072b745f20248da19bf0c85a7321a17fb68c9b531f92741e14a25")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RUNTIME = os.path.join(
    _HERE, "scalar_a1_release_runtime_contract_v1_candidate.json")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_BODY_FIELDS = frozenset({
    "activation", "activation_blockers", "admission_authority",
    "ambient_registry_mutation",
    "artifact_typed_occurrence_closure_complete", "authority",
    "authority_acceptance_graph_complete", "automatic_fallback",
    "bootstrap_sources", "broad_runtime_predecessor_selected",
    "callback_binding_root", "caller_selected_callbacks",
    "complete_execution_influencing_repository_byte_universe_established",
    "component_root", "contract_version", "current_view_authority",
    "direct_fixed_component_selected",
    "direct_qualification_runtime_record_minted",
    "direct_successor_adapter_integration_complete",
    "effective_component_root", "exact_source_byte_closure_complete",
    "execution_influence_closure_complete",
    "external_trust_record_selected", "external_union_authority",
    "fixed_repository_envelope_inventory_complete",
    "fresh_release_assurance_established", "genesis_authority",
    "identity_registry_root", "known_repository_surface",
    "matrix_capability_selected", "portable_package_complete",
    "product_authority", "profile_registry_root",
    "qualification_runtime_profile_bridge", "release_authority",
    "repository_byte_envelope", "repository_byte_envelope_root",
    "route_component_registry_root", "runtime_v10_v12_capability_selected",
    "scientific_authority", "selected_callback_definition_coverage_complete",
    "selected_profile_descriptor_coverage_complete",
    "selected_stable_profile_graph", "semantic_seed_manifest_root",
    "writer_authority",
})

_ROOT_SCHEMAS = {
    "identity_registry_root": "json-document-source@v1",
    "semantic_seed_manifest_root": (
        "scalar-a1-release-semantic-seed-manifest@v1-candidate"),
    "profile_registry_root": "closed-artifact-profile-registry@v1-candidate",
    "callback_binding_root": (
        "scalar-a1-release-current-profile-callback-binding@v1-candidate"),
    "repository_byte_envelope_root": (
        "scalar-a1-release-repository-byte-envelope@v1-candidate"),
    "component_root": (
        "scalar-a1-release-profile-component-projection@v1-candidate"),
    "effective_component_root": (
        "scalar-a1-release-profile-effective-projection@v1-candidate"),
    "route_component_registry_root": "json-document-source@v1",
}

_TRUE_FIELDS = (
    "direct_fixed_component_selected",
    "selected_profile_descriptor_coverage_complete",
    "selected_callback_definition_coverage_complete",
    "fixed_repository_envelope_inventory_complete",
)

_FALSE_FIELDS = (
    "broad_runtime_predecessor_selected",
    "runtime_v10_v12_capability_selected",
    "matrix_capability_selected",
    "ambient_registry_mutation",
    "caller_selected_callbacks",
    "automatic_fallback",
    "direct_qualification_runtime_record_minted",
    "direct_successor_adapter_integration_complete",
    "complete_execution_influencing_repository_byte_universe_established",
    "authority_acceptance_graph_complete",
    "execution_influence_closure_complete",
    "exact_source_byte_closure_complete",
    "artifact_typed_occurrence_closure_complete",
    "fresh_release_assurance_established",
    "portable_package_complete",
    "external_trust_record_selected",
    "scientific_authority",
    "release_authority",
    "admission_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)

_ACTIVATION_BLOCKERS = [
    "mint_direct_qualification_runtime_record_and_successor_adapters",
    "complete_runtime_and_adapter_authority_acceptance_edges",
    "close_or_fail_closed_all_dynamic_execution_influences",
    "bind_exact_external_python_julia_package_and_native_bytes",
    "derive_complete_artifact_and_typed_occurrence_closure",
    "build_and_independently_replay_portable_package",
    "select_out_of_package_trust_record_and_fresh_release_replay",
]

_KNOWN_REPOSITORY_SURFACE = {
    "static_module_count": 85,
    "static_import_edge_count": 430,
    "data_driven_dynamic_import_site_count": 1,
    "mechanical_existing_path_count": 187,
    "all_static_module_sources_bound": True,
    "all_mechanical_existing_paths_bound": True,
    "dynamic_execution_influence_closure_complete": False,
}

_SELECTED_PROFILE_GRAPH = {
    "root_artifact_schemas": [
        "scientific-category-release-partition-origin-support-"
        "qualification@v1-candidate",
    ],
    "reachable_profile_count": 88,
    "typed_dependency_edge_count": 693,
    "all_registered_profiles_reachable": True,
    "selected_component_role": "atlas_profile_registry_validator",
    "selected_component_scope": (
        "closed_artifact_scalar_a1_release_origin_support_projection"),
    "exact_role_count": 1,
    "exact_scope_count": 1,
    "instance_occurrence_closure_established": False,
}

_QUALIFICATION_RUNTIME_BRIDGE = {
    "qualification_runtime_artifact_schema": (
        "atlas-category-release-qualification-runtime@v1-candidate"),
    "direct_bootstrap_contract_artifact_schema": SCHEMA,
    "profile_validator_module": (
        "solver_verifier_category_v2_release_qualification_runtime_record"),
    "profile_validator_callable": "loads_runtime",
    "profile_dependency_extractor_callable": "artifact_occurrences",
    "dependent_scientific_artifact_schemas": [
        "scientific-category-release-pair-assurance-qualification@"
        "v1-candidate",
        "scientific-category-release-partition-assurance-qualification@"
        "v1-candidate",
        "scientific-category-release-partition-origin-support-qualification@"
        "v1-candidate",
    ],
    "additive_profile_successor_count_required": 0,
    "stable_profile_reinterpreted_in_place": False,
    "direct_qualification_runtime_record_minted": False,
}

_REPOSITORY_ENVELOPE = {
    "file_count": 222,
    "total_byte_count": 5111919,
    "independent_inventory_reconstruction_scope": (
        "fixed_registered_dependency_plus_mechanical_existing_path_"
        "repository_universe_only"),
    "independent_inventory_reconstruction_complete": True,
}


class ScalarA1ReleaseRuntimeRecordRejected(ValueError):
    """The selected lightweight Runtime record failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_string(value):
    if unicodedata.normalize("NFC", value) != value:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record strings must already be NFC")
    out = ['"']
    escapes = {
        '"': '\\"', "\\": "\\\\", "\b": "\\b", "\f": "\\f",
        "\n": "\\n", "\r": "\\r", "\t": "\\t",
    }
    for character in value:
        codepoint = ord(character)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise ScalarA1ReleaseRuntimeRecordRejected(
                "Runtime record strings cannot contain surrogates")
        if character in escapes:
            out.append(escapes[character])
        elif codepoint < 0x20:
            out.append("\\u%04x" % codepoint)
        else:
            out.append(character)
    out.append('"')
    return "".join(out)


def _canonical_json(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return _canonical_string(value)
    if isinstance(value, list):
        return "[" + ",".join(_canonical_json(item) for item in value) + "]"
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise ScalarA1ReleaseRuntimeRecordRejected(
                "Runtime record object keys must be strings")
        return "{" + ",".join(
            _canonical_string(key) + ":" + _canonical_json(value[key])
            for key in sorted(value)) + "}"
    raise ScalarA1ReleaseRuntimeRecordRejected(
        "Runtime record contains a non-exact JSON value")


def canonical_bytes(value):
    """Return the repository's exact-JSON byte representation."""
    return _canonical_json(value).encode("utf-8")


def _loads_exact_json(raw):
    if not isinstance(raw, bytes):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record input is not bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record is not UTF-8") from exc

    def object_pairs(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ScalarA1ReleaseRuntimeRecordRejected(
                    "Runtime record repeats a JSON key")
            out[key] = value
        return out

    def forbidden_float(_value):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record contains floating-point JSON")

    def forbidden_constant(_value):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record contains non-finite JSON")

    try:
        value = json.loads(
            text, object_pairs_hook=object_pairs,
            parse_float=forbidden_float, parse_constant=forbidden_constant)
    except ScalarA1ReleaseRuntimeRecordRejected:
        raise
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record is not exact JSON") from exc
    if canonical_bytes(value) != raw:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record bytes are not canonical")
    return value


def loads_exact_json(raw):
    """Parse any canonical exact-JSON value with duplicate-key rejection."""
    return _loads_exact_json(raw)


def _runtime_id(body):
    # Match the selected Runtime contract exactly.  The selected body is ASCII,
    # while the surrounding document is still checked with exact-JSON above.
    raw = json.dumps(
        body, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")
    return RUNTIME_PREFIX + _sha256(raw)


def _validate_reference(reference, label, expected_schema=None):
    keys = {
        "schema", "artifact_id", "artifact_schema", "sha256",
        "byte_count", "media_type",
    }
    if not isinstance(reference, dict) or set(reference) != keys:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            label + " is not an exact artifact reference")
    if (
            reference["schema"] != "scientific-artifact-reference@v1" or
            not isinstance(reference["artifact_id"], str) or
            not reference["artifact_id"] or
            not isinstance(reference["artifact_schema"], str) or
            not reference["artifact_schema"] or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None or
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] <= 0 or
            not isinstance(reference["media_type"], str) or
            not reference["media_type"]):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            label + " has an invalid artifact-reference value")
    if (
            expected_schema is not None and
            reference["artifact_schema"] != expected_schema):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            label + " has the wrong artifact schema")


def _validate_logical_path(relative):
    if (
            not isinstance(relative, str) or not relative or
            relative.startswith("/") or "\\" in relative or
            any(part in {"", ".", ".."} for part in relative.split("/"))):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime bootstrap source has a nonportable logical path")


def _source_profile(relative):
    if relative.endswith(".schema.json") or "/schemas/" in relative:
        return "json-schema-source@v1", "application/json"
    if relative.endswith(".json"):
        return "json-document-source@v1", "application/json"
    if relative.endswith(".py"):
        return "python-source@v1", "text/plain"
    if relative.endswith(".jl"):
        return "julia-source@v1", "text/plain"
    return "implementation-source@v1", "text/plain"


def _validate_body(body):
    if not isinstance(body, dict) or set(body) != _BODY_FIELDS:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record has the wrong body")
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
            "direct_scalar_a1_bootstrap_candidate_no_scientific_or_release_"
            "authority" or
            body["contract_version"] != RUNTIME_VERSION or
            body["activation_blockers"] != _ACTIVATION_BLOCKERS):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record changed its selected candidate boundary")
    if any(body[field] is not True for field in _TRUE_FIELDS):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record lost a proved bootstrap invariant")
    if any(body[field] is not False for field in _FALSE_FIELDS):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record crossed an open closure or authority boundary")

    root_ids = []
    for field, expected_schema in _ROOT_SCHEMAS.items():
        _validate_reference(body[field], field, expected_schema)
        root_ids.append(body[field]["artifact_id"])
    if len(root_ids) != len(set(root_ids)):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record repeats a root identity")
    if body["semantic_seed_manifest_root"]["artifact_id"] != (
            SELECTED_SEMANTIC_SEED_ID):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record selected another semantic seed")
    effective = body["effective_component_root"]
    route_effective = body["route_component_registry_root"]
    if any(effective[field] != route_effective[field]
           for field in ("sha256", "byte_count", "media_type")):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime route root differs from its effective-component bytes")

    bootstrap = body["bootstrap_sources"]
    if not isinstance(bootstrap, list) or len(bootstrap) != 28:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record has the wrong bootstrap-source count")
    paths = []
    artifact_ids = []
    for row in bootstrap:
        if not isinstance(row, dict) or set(row) != {"logical_path", "artifact"}:
            raise ScalarA1ReleaseRuntimeRecordRejected(
                "Runtime bootstrap-source row changed shape")
        relative = row["logical_path"]
        _validate_logical_path(relative)
        expected_schema, media_type = _source_profile(relative)
        reference = row["artifact"]
        _validate_reference(reference, "Runtime bootstrap source", expected_schema)
        if (
                reference["artifact_id"] !=
                "scalar-a1-release-repository-source/" + relative +
                "@sha256-" + reference["sha256"] or
                reference["media_type"] != media_type):
            raise ScalarA1ReleaseRuntimeRecordRejected(
                "Runtime bootstrap source crossed its logical byte binding")
        paths.append(relative)
        artifact_ids.append(reference["artifact_id"])
    if len(paths) != len(set(paths)) or len(artifact_ids) != len(set(artifact_ids)):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime bootstrap source repeats a path or identity")

    exact_values = (
        ("known_repository_surface", _KNOWN_REPOSITORY_SURFACE),
        ("selected_stable_profile_graph", _SELECTED_PROFILE_GRAPH),
        ("qualification_runtime_profile_bridge",
         _QUALIFICATION_RUNTIME_BRIDGE),
        ("repository_byte_envelope", _REPOSITORY_ENVELOPE),
    )
    for field, expected in exact_values:
        if body[field] != expected:
            raise ScalarA1ReleaseRuntimeRecordRejected(
                "Runtime record changed " + field)


def validate_document(document, *, require_released=False):
    """Validate the frozen selected record without opening Runtime code."""
    if require_released:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "selected Runtime record has no released authority")
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "runtime_version", "runtime_id", "body"}):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record has the wrong envelope")
    _validate_body(document["body"])
    if (
            document["schema"] != SCHEMA or
            document["runtime_version"] != RUNTIME_VERSION or
            document["runtime_id"] != _runtime_id(document["body"]) or
            document["runtime_id"] != SELECTED_RUNTIME_ID):
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record differs from the selected exact identity")
    canonical_bytes(document)
    return document


def loads_runtime(raw, *, require_released=False):
    """Parse canonical record bytes; a transport newline is not accepted."""
    document = _loads_exact_json(raw)
    return validate_document(document, require_released=require_released)


def load_runtime(
        path=DEFAULT_RUNTIME, *, require_released=False):
    """Load the repository file, permitting its one conventional final LF.

    The returned bytes are always the canonical document bytes without the
    transport newline.  Authority-bearing consumers should call
    :func:`loads_runtime` on bytes obtained from their closed artifact graph.
    """
    with open(path, "rb") as handle:
        file_raw = handle.read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    document = loads_runtime(raw, require_released=require_released)
    if file_raw not in {raw, raw + b"\n"}:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "Runtime record file has a noncanonical transport envelope")
    return document, raw


def runtime_reference(document):
    """Return the exact no-authority artifact reference for one record."""
    validate_document(document)
    raw = canonical_bytes(document)
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": document["runtime_id"],
        "artifact_schema": SCHEMA,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "media_type": "application/json",
    }


def compare_same_identity_bytes(existing_raw, incoming_raw):
    """Collision-check two selected records after exact parsing."""
    existing = loads_runtime(existing_raw)
    incoming = loads_runtime(incoming_raw)
    if existing["runtime_id"] != incoming["runtime_id"]:
        return False
    if existing_raw != incoming_raw:
        raise ScalarA1ReleaseRuntimeRecordRejected(
            "equal Runtime identity has unequal canonical bytes")
    return True
