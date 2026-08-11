"""Direct no-authority Runtime candidate for the ADR-0043 scalar/A1 unit.

The Runtime binds the standalone one-role component/effective pair, direct
exact 85-profile compiler, descriptor graph, all callback definitions, and
the independently reconstructed conservative repository-byte envelope.  It
does not inherit or initialize Runtime-v10 through Runtime-v12, the matrix
adapter, an ambient component registry, caller callbacks, or automatic
fallback.

This is a bootstrap and package-construction candidate only.  Dynamic runtime
paths, external Python/Julia/package/native bytes, instance artifact
occurrences, fresh scientific replay, trust, and every authority remain false.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import scalar_a1_release_profile_callback_binding as CALLBACKS
import scalar_a1_release_profile_component_projection as COMPONENT
import scalar_a1_release_profile_effective_projection as EFFECTIVE
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_semantic_seed_manifest as SEMANTIC_SEED
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_projection_boundary_audit as BOUNDARY
import scalar_a1_release_repository_byte_envelope as REPOSITORY_ENVELOPE
import solver_verifier_contract as CONTRACT


SCHEMA = "scalar-a1-release-runtime-contract@v1-candidate"
CONTRACT_VERSION = "autotqft-scalar-a1-release-runtime@candidate-1"
RUNTIME_PREFIX = "scalar-a1-release-runtime-sha256-"
AUTHORITY = (
    "direct_scalar_a1_bootstrap_candidate_no_scientific_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_RUNTIME = os.path.join(
    _HERE, "scalar_a1_release_runtime_contract_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_runtime_contract_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = COMPONENT._FALSE_AUTHORITY_FIELDS
_BOOTSTRAP_SOURCE_PATHS = (
    "prototype/scalar_a1_release_projection_boundary_audit.py",
    "prototype/schemas/scalar_a1_release_projection_boundary_audit_v1_candidate.schema.json",
    "prototype/scalar_a1_release_dependency_gap_audit.py",
    "prototype/schemas/scalar_a1_release_dependency_gap_audit_v1_candidate.schema.json",
    "prototype/scalar_a1_release_callback_reachability_audit.py",
    "prototype/schemas/scalar_a1_release_callback_reachability_audit_v1_candidate.schema.json",
    "prototype/scalar_a1_release_python_import_context_audit.py",
    "prototype/schemas/scalar_a1_release_python_import_context_audit_v1_candidate.schema.json",
    "prototype/scalar_a1_release_profile_registry_snapshot.py",
    "prototype/scalar_a1_release_profile_registry_snapshot_independent.py",
    "prototype/scalar_a1_release_semantic_seed_manifest.py",
    "prototype/schemas/scalar_a1_release_semantic_seed_manifest_v1_candidate.schema.json",
    "prototype/scalar_a1_release_direct_profile_registry.py",
    "prototype/scalar_a1_release_profile_callback_binding.py",
    "prototype/scalar_a1_release_profile_callback_binding_independent.py",
    "prototype/schemas/scalar_a1_release_profile_callback_binding_v1_candidate.schema.json",
    "prototype/scalar_a1_release_repository_byte_envelope.py",
    "prototype/scalar_a1_release_repository_byte_envelope_independent.py",
    "prototype/schemas/scalar_a1_release_repository_byte_envelope_v1_candidate.schema.json",
    "prototype/scalar_a1_release_profile_component_projection.py",
    "prototype/schemas/scalar_a1_release_profile_component_projection_v1_candidate.schema.json",
    "prototype/scalar_a1_release_profile_effective_projection.py",
    "prototype/schemas/scalar_a1_release_profile_effective_projection_v1_candidate.schema.json",
    "prototype/scalar_a1_release_runtime_contract.py",
    "prototype/schemas/scalar_a1_release_runtime_contract_v1_candidate.schema.json",
    "prototype/solver_verifier_category_v2_candidate.py",
    "prototype/schemas/scientific_category_v2_candidate.schema.json",
    "prototype/solver_verifier_category_v2_scalar_a1_adapter.py",
    "prototype/solver_verifier_category_v2_release_scalar_a1_direct_adapter.py",
)
_ROOT_INPUT_PATHS = (
    "prototype/identity_domain_registry_artifact_v19_candidate.json",
    "prototype/scalar_a1_release_semantic_seed_manifest_v1_candidate.json",
    "prototype/scalar_a1_release_profile_registry_v1_candidate.json",
    "prototype/scalar_a1_release_profile_callback_binding_v1_candidate.json",
    "prototype/scalar_a1_release_repository_byte_envelope_v1_candidate.json",
    "prototype/scalar_a1_release_profile_component_projection_v1_candidate.json",
    "prototype/scalar_a1_release_profile_effective_projection_v1_candidate.json",
)
_SELF_OUTPUT_PATH = (
    "prototype/scalar_a1_release_runtime_contract_v1_candidate.json")
_IDENTITY_REGISTRY_PATH = (
    "prototype/identity_domain_registry_artifact_v19_candidate.json")
_IDENTITY_REGISTRY_SEMANTIC_SHA256 = (
    "c733130d953f1225607cd02cca21a9e49434c8148a0cda5fc5035efc3f98fdb2")
_IDENTITY_REGISTRY_SCHEMA = "identity-domain-artifact-successor-registry@v18"
_IDENTITY_REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-18-"
    "selected-proposal-origin-support")
_IDENTITY_PROFILE_SET = (
    "autotqft-stage-i-selected-proposal-origin-support-identities@"
    "v19-candidate")
_QUALIFICATION_RUNTIME_PROFILE = (
    "atlas-category-release-qualification-runtime@v1-candidate")
_QUALIFICATION_RUNTIME_DEPENDENTS = (
    "scientific-category-release-pair-assurance-qualification@v1-candidate",
    "scientific-category-release-partition-assurance-qualification@v1-candidate",
    "scientific-category-release-partition-origin-support-qualification@v1-candidate",
)
_DIRECT_ROUTE_ADAPTER_MODULE = (
    "solver_verifier_category_v2_release_scalar_a1_direct_adapter")


class ScalarA1ReleaseRuntimeRejected(ValueError):
    """The direct scalar/A1 Runtime candidate failed closed."""


class ValidatedScalarA1ReleaseRuntime:
    """Nonserializable capability issued only by the direct fixed loader."""

    __slots__ = ("_raw", "_root_rows", "_sealed")

    def __init__(self, *, _factory_token=None):
        if _factory_token is not _RUNTIME_FACTORY_TOKEN:
            raise ScalarA1ReleaseRuntimeRejected(
                "scalar/A1 Runtime lacks its fixed loader")
        document, _raw, data = _load_runtime_snapshot()
        root_rows = _root_role_assignments_from_inputs(document, data)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_root_rows", tuple(
            (role, CI.canonical_bytes(reference), raw)
            for role, (reference, raw) in sorted(root_rows.items())))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("scalar/A1 Runtime capability is immutable")

    def __reduce__(self):
        raise TypeError("scalar/A1 Runtime capability is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("scalar/A1 Runtime capability is process-local")

    def __copy__(self):
        raise TypeError("scalar/A1 Runtime capability cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("scalar/A1 Runtime capability cannot be copied")


_RUNTIME_FACTORY_TOKEN = object()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _runtime_id(body):
    return RUNTIME_PREFIX + _sha256(_canonical_bytes(body))


def _repo_file(repo, relative):
    try:
        return COMPONENT._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime names an invalid repository file") from exc


def _source_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _source_reference(relative, raw):
    schema, media_type = _source_profile(relative)
    artifact_id = (
        "scalar-a1-release-repository-source/" + relative +
        "@sha256-" + _sha256(raw))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _document_reference(document, raw, id_field, schema):
    return CONTRACT.artifact_reference(
        document[id_field], schema, raw, media_type="application/json")


def _load_identity_registry_binding(repo=REPO):
    """Bind exact identity-v19 bytes without initializing its overlay chain."""
    raw = open(_repo_file(repo, _IDENTITY_REGISTRY_PATH), "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRuntimeRejected(
            "identity-v19 binding is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if (
            raw not in {canonical, canonical + b"\n"} or
            _sha256(canonical) != _IDENTITY_REGISTRY_SEMANTIC_SHA256 or
            set(document) != {
                "activation", "additional_entries", "authority",
                "base_registry", "open_requirements", "product_authority",
                "profile_set", "registry_version", "schema"} or
            document.get("schema") != _IDENTITY_REGISTRY_SCHEMA or
            document.get("registry_version") != _IDENTITY_REGISTRY_VERSION or
            document.get("activation") != "release-candidate" or
            document.get("authority") !=
                "identity_resolution_only_no_verdict_no_writer" or
            document.get("product_authority") is not False or
            document.get("profile_set") != _IDENTITY_PROFILE_SET):
        raise ScalarA1ReleaseRuntimeRejected(
            "identity-v19 binding changed fixed bytes or authority")
    return document, raw


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def _inputs(*, repo=REPO):
    identity, identity_raw = _load_identity_registry_binding(repo)
    semantic_seed, semantic_seed_raw = SEMANTIC_SEED.load_manifest(repo=repo)
    snapshot, snapshot_raw = SNAPSHOT.load_registry()
    callbacks, callback_raw = CALLBACKS.load_binding(repo=repo)
    envelope, envelope_raw = REPOSITORY_ENVELOPE.load_envelope_binding()
    component, component_raw = COMPONENT.load_component(repo=repo)
    effective, effective_raw = EFFECTIVE.load_effective(repo=repo)
    graph = SNAPSHOT.authority_acceptance_profile_graph(snapshot)
    if (
            semantic_seed["body"]["accepted_profile_root"] !=
                SNAPSHOT.ROOT_ARTIFACT_SCHEMA or
            semantic_seed["body"]["selected_component"] != {
                "role": COMPONENT.ROLE,
                "scope": COMPONENT.SCOPE,
            } or
            semantic_seed["body"]["direct_runtime_contract_schema"] !=
                SCHEMA or
            component["body"]["repository_byte_envelope"]["envelope_id"] !=
                envelope["envelope_id"] or
            effective["body"]["source_component"]["component_id"] !=
                component["component_id"] or
            graph["reachable_profile_count"] != 85 or
            any("matrix" in schema.lower()
                for schema in graph["reachable_artifact_schemas"])):
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime inputs cross their exact projection")
    bootstrap_sources = []
    for relative in _BOOTSTRAP_SOURCE_PATHS:
        raw = open(_repo_file(repo, relative), "rb").read()
        bootstrap_sources.append({
            "logical_path": relative,
            "artifact": _source_reference(relative, raw),
        })
    return {
        "identity": identity,
        "identity_raw": identity_raw,
        "semantic_seed": semantic_seed,
        "semantic_seed_raw": semantic_seed_raw,
        "snapshot": snapshot,
        "snapshot_raw": snapshot_raw,
        "callbacks": callbacks,
        "callback_raw": callback_raw,
        "envelope": envelope,
        "envelope_raw": envelope_raw,
        "component": component,
        "component_raw": component_raw,
        "effective": effective,
        "effective_raw": effective_raw,
        "profile_graph": graph,
        "bootstrap_sources": bootstrap_sources,
    }


def _known_repository_surface(data, *, repo=REPO):
    """Bind every currently known static module/path without claiming closure."""
    graph = BOUNDARY.derive_execution_influence_graph(
        ("scalar_a1_release_runtime_contract", _DIRECT_ROUTE_ADAPTER_MODULE),
        repo=repo)
    envelope_paths = {
        row["logical_path"] for row in data["envelope"]["body"]["files"]}
    bound_paths = (
        envelope_paths | set(_BOOTSTRAP_SOURCE_PATHS) |
        set(_ROOT_INPUT_PATHS))
    module_paths = {
        row["logical_path"] for row in graph["modules"]}
    mechanical_paths = set(GAP._source_path_references(repo, graph))
    # The Runtime candidate is this computation's output, not an input.  A
    # clean first mint must therefore have the same identity whether or not a
    # stale predecessor output happens to exist on disk.
    mechanical_paths.discard(_SELF_OUTPUT_PATH)
    missing_modules = sorted(module_paths - bound_paths)
    missing_paths = sorted(mechanical_paths - bound_paths)
    if missing_modules or missing_paths:
        raise ScalarA1ReleaseRuntimeRejected(
            "known Runtime repository surface contains unbound bytes")
    return {
        "static_module_count": graph["module_count"],
        "static_import_edge_count": graph["import_edge_count"],
        "data_driven_dynamic_import_site_count": graph[
            "dynamic_import_site_count"],
        "mechanical_existing_path_count": len(mechanical_paths),
        "all_static_module_sources_bound": True,
        "all_mechanical_existing_paths_bound": True,
        "dynamic_execution_influence_closure_complete": False,
    }


def _expected_document_from_inputs(data, *, repo=REPO):
    graph = data["profile_graph"]
    qualification_runtime_dependents = tuple(sorted({
        edge["dependent_artifact_schema"]
        for edge in graph["typed_dependency_edges"]
        if edge["dependency_artifact_schema"] ==
        _QUALIFICATION_RUNTIME_PROFILE
    }))
    qualification_runtime_callbacks = tuple(sorted((
        row["callback_role"], row["module"], row["qualname"])
        for row in data["callbacks"]["body"]["callbacks"]
        if row["artifact_schema"] == _QUALIFICATION_RUNTIME_PROFILE
    ))
    if (
            _QUALIFICATION_RUNTIME_PROFILE not in
                graph["reachable_artifact_schemas"] or
            SCHEMA in graph["reachable_artifact_schemas"] or
            qualification_runtime_dependents !=
                _QUALIFICATION_RUNTIME_DEPENDENTS or
            qualification_runtime_callbacks != (
                ("dependency_extractor",
                 "solver_verifier_category_v2_release_qualification_"
                 "runtime_record", "artifact_occurrences"),
                ("validator",
                 "solver_verifier_category_v2_release_qualification_"
                 "runtime_record", "loads_runtime"))):
        raise ScalarA1ReleaseRuntimeRejected(
            "stable qualification Runtime profile bridge changed")
    known_repository_surface = _known_repository_surface(data, repo=repo)
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "contract_version": CONTRACT_VERSION,
        "identity_registry_root": _source_reference(
            _IDENTITY_REGISTRY_PATH,
            data["identity_raw"]),
        "semantic_seed_manifest_root": _document_reference(
            data["semantic_seed"], data["semantic_seed_raw"],
            "manifest_id", SEMANTIC_SEED.SCHEMA),
        "profile_registry_root": _document_reference(
            data["snapshot"], data["snapshot_raw"], "registry_id",
            SNAPSHOT.SCHEMA),
        "callback_binding_root": _document_reference(
            data["callbacks"], data["callback_raw"], "binding_id",
            CALLBACKS.SCHEMA),
        "repository_byte_envelope_root": _document_reference(
            data["envelope"], data["envelope_raw"], "envelope_id",
            REPOSITORY_ENVELOPE.SCHEMA),
        "component_root": _document_reference(
            data["component"], data["component_raw"], "component_id",
            COMPONENT.SCHEMA),
        "effective_component_root": _document_reference(
            data["effective"], data["effective_raw"], "effective_id",
            EFFECTIVE.SCHEMA),
        "route_component_registry_root": _source_reference(
            "prototype/scalar_a1_release_profile_effective_projection_v1_candidate.json",
            data["effective_raw"]),
        "bootstrap_sources": data["bootstrap_sources"],
        "known_repository_surface": known_repository_surface,
        "selected_stable_profile_graph": {
            "root_artifact_schemas": graph["root_artifact_schemas"],
            "reachable_profile_count": graph["reachable_profile_count"],
            "typed_dependency_edge_count": len(
                graph["typed_dependency_edges"]),
            "all_registered_profiles_reachable": graph[
                "all_registered_profiles_reachable"],
            "selected_component_role": COMPONENT.ROLE,
            "selected_component_scope": COMPONENT.SCOPE,
            "exact_role_count": 1,
            "exact_scope_count": 1,
            "instance_occurrence_closure_established": False,
        },
        "qualification_runtime_profile_bridge": {
            "qualification_runtime_artifact_schema":
                _QUALIFICATION_RUNTIME_PROFILE,
            "direct_bootstrap_contract_artifact_schema": SCHEMA,
            "profile_validator_module": (
                "solver_verifier_category_v2_release_qualification_"
                "runtime_record"),
            "profile_validator_callable": "loads_runtime",
            "profile_dependency_extractor_callable": "artifact_occurrences",
            "dependent_scientific_artifact_schemas": list(
                qualification_runtime_dependents),
            "additive_profile_successor_count_required": 0,
            "stable_profile_reinterpreted_in_place": False,
            "direct_qualification_runtime_record_minted": False,
        },
        "repository_byte_envelope": {
            "file_count": data["envelope"]["body"]["file_count"],
            "total_byte_count": data["envelope"]["body"][
                "total_byte_count"],
            "independent_inventory_reconstruction_scope":
                data["envelope"]["body"][
                    "independent_inventory_reconstruction_scope"],
            "independent_inventory_reconstruction_complete": True,
        },
        "direct_fixed_component_selected": True,
        "broad_runtime_predecessor_selected": False,
        "runtime_v10_v12_capability_selected": False,
        "matrix_capability_selected": False,
        "ambient_registry_mutation": False,
        "caller_selected_callbacks": False,
        "automatic_fallback": False,
        "selected_profile_descriptor_coverage_complete": True,
        "selected_callback_definition_coverage_complete": True,
        "direct_qualification_runtime_record_minted": False,
        "direct_successor_adapter_integration_complete": False,
        "fixed_repository_envelope_inventory_complete": True,
        "complete_execution_influencing_repository_byte_universe_established":
            False,
        "authority_acceptance_graph_complete": False,
        "execution_influence_closure_complete": False,
        "exact_source_byte_closure_complete": False,
        "artifact_typed_occurrence_closure_complete": False,
        "fresh_release_assurance_established": False,
        "portable_package_complete": False,
        "external_trust_record_selected": False,
        "activation_blockers": [
            "mint_direct_qualification_runtime_record_and_successor_adapters",
            "complete_runtime_and_adapter_authority_acceptance_edges",
            "close_or_fail_closed_all_dynamic_execution_influences",
            "bind_exact_external_python_julia_package_and_native_bytes",
            "derive_complete_artifact_and_typed_occurrence_closure",
            "build_and_independently_replay_portable_package",
            "select_out_of_package_trust_record_and_fresh_release_replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "runtime_version": CONTRACT_VERSION,
        "runtime_id": _runtime_id(body),
        "body": body,
    }


def expected_document(*, repo=REPO):
    return _expected_document_from_inputs(_inputs(repo=repo), repo=repo)


def _validate_document_with_inputs(
        document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime has no released authority")
    try:
        schema = _load_schema(repo)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime failed its exact schema") from exc
    data = _inputs(repo=repo)
    if document != _expected_document_from_inputs(data, repo=repo):
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime differs from fixed direct inputs")
    return data


def validate_document(document, *, repo=REPO, require_released=False):
    _validate_document_with_inputs(
        document, repo=repo, require_released=require_released)
    return document


def _load_runtime_snapshot(
        path=DEFAULT_RUNTIME, *, expected_runtime_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime bytes are not canonical")
    data = _validate_document_with_inputs(
        document, repo=repo, require_released=require_released)
    if (
            expected_runtime_id is not None and
            document["runtime_id"] != expected_runtime_id):
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime differs from its binding")
    return document, raw, data


def load_runtime(
        path=DEFAULT_RUNTIME, *, expected_runtime_id=None, repo=REPO,
        require_released=False):
    document, raw, _data = _load_runtime_snapshot(
        path, expected_runtime_id=expected_runtime_id, repo=repo,
        require_released=require_released)
    return document, raw


def _runtime_reference_from_validated_document(document):
    return CONTRACT.artifact_reference(
        document["runtime_id"], SCHEMA, CI.canonical_bytes(document))


def runtime_reference(document=None):
    if document is None:
        document, _raw = load_runtime()
    else:
        validate_document(document)
    return _runtime_reference_from_validated_document(document)


def open_runtime():
    return ValidatedScalarA1ReleaseRuntime(
        _factory_token=_RUNTIME_FACTORY_TOKEN)


def _capability_document(capability):
    if not isinstance(capability, ValidatedScalarA1ReleaseRuntime):
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 operation requires the fixed Runtime capability")
    try:
        document = CI.loads_exact_json(capability._raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime capability bytes changed") from exc
    if (
            CI.canonical_bytes(document) != capability._raw or
            set(document) != {
                "schema", "runtime_version", "runtime_id", "body"} or
            document.get("schema") != SCHEMA or
            document.get("runtime_version") != CONTRACT_VERSION or
            document.get("runtime_id") != _runtime_id(document.get("body"))):
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime capability snapshot changed")
    return document


def resolve_selected_profile_compiler(
        capability, *, role=COMPONENT.ROLE, scope=COMPONENT.SCOPE):
    document = _capability_document(capability)
    if (
            role != document["body"]["selected_stable_profile_graph"][
                "selected_component_role"] or
            scope != document["body"]["selected_stable_profile_graph"][
                "selected_component_scope"]):
        raise ScalarA1ReleaseRuntimeRejected(
            "scalar/A1 Runtime received an unselected role or scope")
    effective, _raw = EFFECTIVE.load_effective(
        expected_effective_id=document["body"]["effective_component_root"][
            "artifact_id"])
    return EFFECTIVE.resolve_component(
        role, scope=scope, document=effective)


def _root_role_assignments_from_inputs(document, data):
    roles = {
        "component_registry_root": (
            document["body"]["route_component_registry_root"],
            data["effective_raw"]),
        "identity_registry_root": (
            document["body"]["identity_registry_root"],
            data["identity_raw"]),
        "semantic_seed_manifest_root": (
            document["body"]["semantic_seed_manifest_root"],
            data["semantic_seed_raw"]),
        "profile_registry_root": (
            document["body"]["profile_registry_root"], data["snapshot_raw"]),
        "callback_binding_root": (
            document["body"]["callback_binding_root"], data["callback_raw"]),
        "repository_byte_envelope_root": (
            document["body"]["repository_byte_envelope_root"],
            data["envelope_raw"]),
        "component_root": (
            document["body"]["component_root"], data["component_raw"]),
        "effective_component_root": (
            document["body"]["effective_component_root"],
            data["effective_raw"]),
        "runtime_contract_semantic_root": (
            _runtime_reference_from_validated_document(document),
            CI.canonical_bytes(document)),
    }
    runtime_raw = CI.canonical_bytes(document)
    roles["runtime_contract_root"] = (
        _source_reference(_SELF_OUTPUT_PATH, runtime_raw), runtime_raw)
    for reference, raw in roles.values():
        if reference != CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]):
            raise ScalarA1ReleaseRuntimeRejected(
                "scalar/A1 Runtime root bytes changed")
    return {
        role: (CI.loads_exact_json(CI.canonical_json(reference)), raw)
        for role, (reference, raw) in roles.items()
    }


def root_role_assignments(capability):
    _capability_document(capability)
    roles = {}
    for role, reference_raw, raw in capability._root_rows:
        try:
            reference = CI.loads_exact_json(reference_raw.decode("utf-8"))
        except (UnicodeDecodeError, TypeError, ValueError) as exc:
            raise ScalarA1ReleaseRuntimeRejected(
                "scalar/A1 Runtime root snapshot changed") from exc
        if (
                CI.canonical_bytes(reference) != reference_raw or
                reference != CONTRACT.artifact_reference(
                    reference["artifact_id"],
                    reference["artifact_schema"], raw,
                    media_type=reference["media_type"])):
            raise ScalarA1ReleaseRuntimeRejected(
                "scalar/A1 Runtime root bytes changed")
        if role in roles:
            raise ScalarA1ReleaseRuntimeRejected(
                "scalar/A1 Runtime root role repeated")
        roles[role] = (reference, raw)
    return roles


def artifact_assignments(document=None, *, repo=REPO):
    """Return every exact repository/bootstrap/root byte named by Runtime."""
    if document is None:
        document, _raw = load_runtime(repo=repo)
    else:
        validate_document(document, repo=repo)
    data = _inputs(repo=repo)
    assignments = {}

    def put(reference, raw):
        prior = assignments.get(reference["artifact_id"])
        if prior is not None and prior != (reference, raw):
            raise ScalarA1ReleaseRuntimeRejected(
                "scalar/A1 Runtime artifact identity collided")
        assignments[reference["artifact_id"]] = (reference, raw)

    for row in data["envelope"]["body"]["files"]:
        raw = open(_repo_file(repo, row["logical_path"]), "rb").read()
        if (
                len(raw) != row["byte_count"] or
                _sha256(raw) != row["sha256"]):
            raise ScalarA1ReleaseRuntimeRejected(
                "repository bytes differ from the selected envelope")
        put(_source_reference(row["logical_path"], raw), raw)
    for row in data["bootstrap_sources"]:
        raw = open(_repo_file(repo, row["logical_path"]), "rb").read()
        if row["artifact"] != _source_reference(row["logical_path"], raw):
            raise ScalarA1ReleaseRuntimeRejected(
                "bootstrap source differs from the Runtime binding")
        put(row["artifact"], raw)
    roots = (
        (document["body"]["identity_registry_root"], data["identity_raw"]),
        (document["body"]["semantic_seed_manifest_root"],
         data["semantic_seed_raw"]),
        (document["body"]["profile_registry_root"], data["snapshot_raw"]),
        (document["body"]["callback_binding_root"], data["callback_raw"]),
        (document["body"]["repository_byte_envelope_root"],
         data["envelope_raw"]),
        (document["body"]["component_root"], data["component_raw"]),
        (document["body"]["effective_component_root"], data["effective_raw"]),
        (document["body"]["route_component_registry_root"],
         data["effective_raw"]),
    )
    for reference, raw in roots:
        put(reference, raw)
    runtime_raw = CI.canonical_bytes(document)
    put(runtime_reference(document), runtime_raw)
    put(_source_reference(_SELF_OUTPUT_PATH, runtime_raw), runtime_raw)
    return tuple(assignments[key] for key in sorted(assignments))


if __name__ == "__main__":
    print(_canonical_bytes(expected_document()).decode("utf-8"))
