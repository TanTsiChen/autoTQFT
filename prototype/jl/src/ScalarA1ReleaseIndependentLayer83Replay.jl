"""Independent 80-to-83 replay of candidate assurance coverage.

This additive reader preserves the independently replayed 80-profile release
basis.  It validates the qualification Runtime's selected archived source
surface and independently reconstructs the exact support joins by which every
member of the retained pair and supplied partition scope has a matching
candidate assurance and every retained partition proof has a pair-support
record.

The word ``qualification`` is deliberately scoped.  The archived records say
that no fresh released assurance was consumed and that released qualification
was not established.  This module therefore proves candidate support coverage,
not release freshness, release authority, current-scope closure, a source-
inventory completeness theorem, or any category-algebra result.
"""
module ScalarA1ReleaseIndependentLayer83Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer80Replay.jl"))
using .ScalarA1ReleaseIndependentLayer80Replay

const L80 = ScalarA1ReleaseIndependentLayer80Replay
const L70 = L80.L70
const L66 = L80.L66
const L49 = L80.L49
const L37 = L80.L37
const IR = L80.IR
const CI = L80.CI

export Layer83ReplayRejected, Layer83ReplayResult,
       validate_layer83_registry, replay_terminal_layer83,
       layer83_receipt, validate_layer83_receipt,
       LAYER83_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L80.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L80.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L80.TERMINAL_ROOT_ID
const LAYER80_PROFILE_REGISTRY_ID = L80.LAYER80_PROFILE_REGISTRY_ID
const LAYER83_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "e010c45b75950516bcf3a5fbcb02670f5668c3f6022e8db4b217fb9553844bc8"

const RUNTIME_SCHEMA =
    "atlas-category-release-qualification-runtime@v1-candidate"
const PAIR_QUALIFICATION_SCHEMA =
    "scientific-category-release-pair-assurance-qualification@v1-candidate"
const PARTITION_QUALIFICATION_SCHEMA =
    "scientific-category-release-partition-assurance-qualification@v1-candidate"
const PAIR_QUALIFICATION_BODY_SCHEMA =
    "scientific-category-release-pair-assurance-qualification-body@v1"
const PARTITION_QUALIFICATION_BODY_SCHEMA =
    "scientific-category-release-partition-assurance-qualification-body@v1"
const MEMBERSHIP_SUPPORT_SCHEMA =
    "scientific-category-release-membership-assurance-support@v1"
const PAIR_SUPPORT_SCHEMA =
    "scientific-category-release-partition-pair-support@v1"

const _NEW_SCHEMAS = Set((
    RUNTIME_SCHEMA, PAIR_QUALIFICATION_SCHEMA,
    PARTITION_QUALIFICATION_SCHEMA,
))
const _LAYER83_SCHEMAS = union(copy(L80._LAYER80_SCHEMAS), _NEW_SCHEMAS)

const _SOURCE_SCHEMAS = Set((
    "implementation-source@v1", "json-document-source@v1",
    "json-schema-source@v1", "julia-source@v1", "python-source@v1",
))
const _FALSE_AUTHORITY_FIELDS = (
    L80._FALSE_AUTHORITY_FIELDS..., "scientific_authority",
)
const _RUNTIME_FALSE_AUTHORITY_FIELDS = (
    _FALSE_AUTHORITY_FIELDS..., "admission_authority",
)

const _DOCUMENT_PROFILES = Dict(
    PAIR_QUALIFICATION_SCHEMA => (
        "pair_qualification_id",
        "autotqft.category.release-pair-assurance-qualification@candidate-v1",
        "RPQ", PAIR_QUALIFICATION_BODY_SCHEMA),
    PARTITION_QUALIFICATION_SCHEMA => (
        "partition_qualification_id",
        "autotqft.category.release-partition-assurance-qualification@candidate-v1",
        "RSQ", PARTITION_QUALIFICATION_BODY_SCHEMA),
)

const _RUNTIME_PREFIX = "atlas-category-release-qualification-runtime-sha256-"
const _RUNTIME_TAG = "autotqft-atlas-category-release-qualification-runtime@v1"
const _RUNTIME_ID = _RUNTIME_PREFIX *
    "3dfe19c32d816a0fbccabf6caad9c0a92dce7055335f3b0af8d106d4b62cf310"
const _RUNTIME_AUTHORITY =
    "direct_scalar_a1_typed_join_runtime_candidate_no_scientific_or_release_authority"
const _RUNTIME_CONTRACT_VERSION =
    "autotqft-scalar-a1-direct-qualification-runtime@candidate-3"
const _PROFILE_ALIAS =
    "generated/category-v2-release-qualification-profile-registry.json"
const _BASE_RUNTIME_PATH =
    "prototype/scalar_a1_release_runtime_contract_v1_candidate.json"
const _EFFECTIVE_PATH =
    "prototype/scalar_a1_release_profile_effective_projection_v1_candidate.json"
const _HISTORICAL_IDENTITY_PATH =
    "prototype/identity_domain_registry_artifact_v19_candidate.json"
const _CURRENT_IDENTITY_PATH =
    "prototype/identity_domain_registry_current_candidate.json"
const _BOOTSTRAP_PATH =
    "prototype/solver_verifier_category_v2_release_qualification_direct_runtime.py"
const _HISTORICAL_BOOTSTRAP_SHA256 =
    "08bc793072b4b5bd1527f9365e96486690005cb0d8da6892e1e3f76c1f606352"
const _CURRENT_BOOTSTRAP_SHA256 =
    "73557bdfba1947ea98c7e13e8eea667e825f53fef1a01f69b37b1fd721bf6945"
const _HISTORICAL_IDENTITY_SEMANTIC_SHA256 =
    "c733130d953f1225607cd02cca21a9e49434c8148a0cda5fc5035efc3f98fdb2"
const _CURRENT_IDENTITY_SEMANTIC_SHA256 =
    "8eb43f6f6a8d0e79bdad8c539a4837c2880813d3750974e9e464bd0258798387"
const _EFFECTIVE_ID =
    "scalar-a1-release-profile-effective-sha256-7ba276e2e5738888e6e8f0c13e6274bd1da96619221d7a7e3b1b03197b53a86c"
const _COMPONENT_ID =
    "scalar-a1-release-profile-component-sha256-f99e7c377826a3818097066bc2dca6fb6c2ea82f0e4713978040ef686bdba709"
const _REPOSITORY_PROJECTION_SHA256 =
    "a5c4365d63d524264e6776a4e592c17d1d28eb6faf329b2d7907fba497cbbf7f"
const _BASE_RUNTIME_ID =
    "scalar-a1-release-runtime-sha256-d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638"

# These are explicitly supported exact evidence roots, not a version fallback.
# The first is the frozen historical archive selected by the default argument
# above; the second is the frozen source-aligned G5 milestone; the third is the
# flat-current Runtime.  Every root remains content-addressed, fully
# source-resolved, and checked against its complete binding tuple below.
const _PRE_FLAT_CURRENT_RUNTIME_ID = _RUNTIME_PREFIX *
    "b94324204d3379c03639f474c3ebaad3b9d326f8562d70cb23a93845845ba20a"
const _PRE_FLAT_CURRENT_BASE_RUNTIME_ID =
    "scalar-a1-release-runtime-sha256-e162cf24e352974c9b6885280206990d67bdc3a1990ee81855e6cb69f15c56b8"
const _PRE_FLAT_CURRENT_EFFECTIVE_ID =
    "scalar-a1-release-profile-effective-sha256-617ad657f3720c31c4346299fb4d0ef800dcd493cff93d0feba9e6dd5174956d"
const _PRE_FLAT_CURRENT_COMPONENT_ID =
    "scalar-a1-release-profile-component-sha256-57babb7567b3c5ced0138c4c2b1db0517f34c5eb75fe3493231d9a2deab62cea"
const _PRE_FLAT_CURRENT_REPOSITORY_PROJECTION_SHA256 =
    "834c12178b3a0b20cdf1bbed5be15db03081d05bd2ca778fcb6b29972eb18bc3"
const _CURRENT_RUNTIME_ID = _RUNTIME_PREFIX *
    "0b157209eb79e4b4866b5c582716a0032dd797e0e820a7c39e820bbee63683a4"
const _CURRENT_BASE_RUNTIME_ID =
    "scalar-a1-release-runtime-sha256-4e9082dc709a80fe53c1f9ab0b3f5dea66207740f17d1f08aa07bd715cd20cf0"
const _CURRENT_EFFECTIVE_ID =
    "scalar-a1-release-profile-effective-sha256-ca853e7d730674f91e1243df678fc476d524c141b21e5713466b07b131e92a79"
const _CURRENT_COMPONENT_ID =
    "scalar-a1-release-profile-component-sha256-1d48f64cd50739e1c168d0b0ecbdd0068d964b3831da8848d1bed1bef300e64d"
const _CURRENT_REPOSITORY_PROJECTION_SHA256 =
    "5a17992b0495f6e7555e8bbdd39b84c92eb8be37429c6a478584ae259038a110"
const _HISTORICAL_SOURCE_SCHEMA_COUNTS = Dict(
    "implementation-source@v1" => 3,
    "json-document-source@v1" => 67,
    "json-schema-source@v1" => 116,
    "julia-source@v1" => 43,
    "python-source@v1" => 159,
)
const _CURRENT_SOURCE_SCHEMA_COUNTS = Dict(
    "implementation-source@v1" => 3,
    "json-document-source@v1" => 67,
    "json-schema-source@v1" => 112,
    "julia-source@v1" => 43,
    "python-source@v1" => 158,
)
const _RUNTIME_BINDINGS = Dict(
    _RUNTIME_ID => (
        base_runtime_id=_BASE_RUNTIME_ID,
        effective_id=_EFFECTIVE_ID,
        component_id=_COMPONENT_ID,
        repository_projection_sha256=_REPOSITORY_PROJECTION_SHA256,
        identity_path=_HISTORICAL_IDENTITY_PATH,
        identity_semantic_sha256=_HISTORICAL_IDENTITY_SEMANTIC_SHA256,
        identity_profile=:artifact_v19,
        bootstrap_sha256=_HISTORICAL_BOOTSTRAP_SHA256,
        bootstrap_byte_count=21452,
        component_count=388,
        component_source_count=387,
        source_schema_counts=_HISTORICAL_SOURCE_SCHEMA_COUNTS,
    ),
    _PRE_FLAT_CURRENT_RUNTIME_ID => (
        base_runtime_id=_PRE_FLAT_CURRENT_BASE_RUNTIME_ID,
        effective_id=_PRE_FLAT_CURRENT_EFFECTIVE_ID,
        component_id=_PRE_FLAT_CURRENT_COMPONENT_ID,
        repository_projection_sha256=
            _PRE_FLAT_CURRENT_REPOSITORY_PROJECTION_SHA256,
        identity_path=_HISTORICAL_IDENTITY_PATH,
        identity_semantic_sha256=_HISTORICAL_IDENTITY_SEMANTIC_SHA256,
        identity_profile=:artifact_v19,
        bootstrap_sha256=_HISTORICAL_BOOTSTRAP_SHA256,
        bootstrap_byte_count=21452,
        component_count=388,
        component_source_count=387,
        source_schema_counts=_HISTORICAL_SOURCE_SCHEMA_COUNTS,
    ),
    _CURRENT_RUNTIME_ID => (
        base_runtime_id=_CURRENT_BASE_RUNTIME_ID,
        effective_id=_CURRENT_EFFECTIVE_ID,
        component_id=_CURRENT_COMPONENT_ID,
        repository_projection_sha256=_CURRENT_REPOSITORY_PROJECTION_SHA256,
        identity_path=_CURRENT_IDENTITY_PATH,
        identity_semantic_sha256=_CURRENT_IDENTITY_SEMANTIC_SHA256,
        identity_profile=:flat_current,
        bootstrap_sha256=_CURRENT_BOOTSTRAP_SHA256,
        bootstrap_byte_count=20804,
        component_count=383,
        component_source_count=382,
        source_schema_counts=_CURRENT_SOURCE_SCHEMA_COUNTS,
    ),
)

const _ACTIVATION_BLOCKERS = String[
    "independently_reconstruct_direct_join_repository_source_projection",
    "enforce_closed_import_file_native_and_subprocess_access",
    "close_external_python_julia_native_and_loader_bytes",
    "replay_direct_qualification_and_origin_support_vertical",
    "independently_reconstruct_all_four_adr0043_closures",
    "build_and_relocate_portable_package",
    "select_out_of_package_trust_and_run_fresh_release_replay",
]
const _DEFERRED_REQUIREMENTS = String[
    "general_matrix_category_identity_successor",
    "symmetry_family_coverage_successor",
    "current_view_writer_product_and_genesis_activation",
]
const _OPEN_REQUIREMENTS = vcat(_ACTIVATION_BLOCKERS, _DEFERRED_REQUIREMENTS)

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer83-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer83-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer83-replay-sha256-"

struct Layer83ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer83ReplayRejected) = print(io, error.message)

struct Layer83ReplayResult
    manifest_id::String
    terminal_profile_registry_id::String
    layer_profile_count::Int
    excluded_terminal_profile_count::Int
    physical_artifact_count::Int
    physical_occurrence_count::Int
    layer_artifact_count::Int
    layer_occurrence_count::Int
    layer_profiles::Vector{String}
    excluded_terminal_profiles::Vector{String}
    layer_artifact_ids::Vector{String}
    layer_occurrences::Vector{IR.DependencyOccurrence}
    qualification_runtime_content_replayed::Bool
    selected_archived_source_surface_rebound::Bool
    runtime_root_documents_replayed::Bool
    candidate_pair_assurance_coverage_replayed::Bool
    candidate_partition_assurance_coverage_replayed::Bool
    every_scope_membership_assurance_covered::Bool
    every_partition_pair_proof_covered::Bool
    exact_claim_support_matching_enforced::Bool
    independent_repository_source_inventory::Bool
    fresh_release_assurance_consumed::Bool
    released_assurance_qualification_established::Bool
    proposal_origin_support_established::Bool
    complete_terminal_profile_replay::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer83ReplayRejected(String(message)))
_sha256(raw::AbstractVector{UInt8}) = bytes2hex(SHA.sha256(raw))
_copy_exact(value) = IR.parse_exact_json_bytes(IR.canonical_stream_bytes(value))

function _require_dict(value, label)
    value isa AbstractDict || _reject(label * " is not an exact-JSON object")
    all(key -> key isa AbstractString, keys(value)) ||
        _reject(label * " has a non-string key")
    value
end

function _require_keys(value, expected, label)
    object = _require_dict(value, label)
    Set(String.(keys(object))) == Set(String.(collect(expected))) ||
        _reject(label * " has the wrong exact field set")
    object
end

function _require_false_fields(body, fields, label)
    for field in fields
        get(body, field, nothing) === false ||
            _reject(label * " crossed " * String(field))
    end
    nothing
end


function _require_true_fields(body, fields, label)
    for field in fields
        get(body, field, nothing) === true ||
            _reject(label * " omitted " * String(field))
    end
    nothing
end

function _artifact_reference(artifact_id, artifact_schema, raw;
                             media_type="application/json")
    L80._artifact_reference(
        artifact_id, artifact_schema, raw; media_type=media_type)
end

function _require_reference(reference, expected, label;
                            media_type="application/json")
    try
        L80._require_reference(
            reference, expected, label; media_type=media_type)
    catch error
        error isa Layer83ReplayRejected && rethrow()
        _reject(label * " is not the required exact artifact reference: " *
                sprint(showerror, error))
    end
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _descriptor(schema, identity_profile, rules)
    L49._descriptor(
        schema, identity_profile, rules,
        "fixed-assurance-qualification-occurrences@v1")
end

function _new_descriptors()
    Dict{String,Any}(
        RUNTIME_SCHEMA => _descriptor(
            RUNTIME_SCHEMA,
            "scalar-a1-release-assurance-qualification-runtime-content-address@v1",
            (
                ("base_runtime_source", ("json-document-source@v1",)),
                ("effective_component_registry", ("json-document-source@v1",)),
                ("qualification_identity_registry", ("json-document-source@v1",)),
                ("runtime_source_artifact", Tuple(sort(collect(_SOURCE_SCHEMAS)))),
            )),
        PAIR_QUALIFICATION_SCHEMA => _descriptor(
            PAIR_QUALIFICATION_SCHEMA,
            "scalar-a1-release-pair-assurance-qualification-content-address@v1",
            (
                ("matching_release_assurance", (L80.ASSURANCE_SCHEMA,)),
                ("qualification_runtime_root", (RUNTIME_SCHEMA,)),
                ("qualified_membership", (L80.MEMBERSHIP_SCHEMA,)),
                ("qualified_pair_claim", (L80.PAIR_SCHEMA,)),
            )),
        PARTITION_QUALIFICATION_SCHEMA => _descriptor(
            PARTITION_QUALIFICATION_SCHEMA,
            "scalar-a1-release-partition-assurance-qualification-content-address@v1",
            (
                ("matching_release_assurance", (L80.ASSURANCE_SCHEMA,)),
                ("pair_assurance_qualification", (PAIR_QUALIFICATION_SCHEMA,)),
                ("qualification_runtime_root", (RUNTIME_SCHEMA,)),
                ("qualified_membership", (L80.MEMBERSHIP_SCHEMA,)),
                ("qualified_pair_disposition", (L80.PAIR_SCHEMA,)),
                ("qualified_partition_claim", (L80.PARTITION_SCHEMA,)),
                ("qualified_selected_scope", (L80.SCOPE_SCHEMA,)),
            )),
    )
end

function _layer80_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L80._LAYER80_SCHEMAS]
    projected["registry_id"] = LAYER80_PROFILE_REGISTRY_ID
    try
        L80.validate_layer80_registry(
            projected; allow_terminal_superset=false)
    catch error
        _reject("immutable layer-80 registry projection changed: " *
                sprint(showerror, error))
    end
    projected
end

function validate_layer83_registry(registry;
                                   allow_terminal_superset::Bool=true)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(registry["registry_id"])
    if registry_id == LAYER83_PROFILE_REGISTRY_ID
        nothing
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        nothing
    else
        _reject("layer-83 replay received an unbound registry")
    end
    _layer80_projection(registry)
    descriptors = IR._descriptor_map(registry)
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("assurance-coverage descriptor changed for " * schema)
    end
    if registry_id == LAYER83_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER83_SCHEMAS ||
            _reject("native layer-83 registry has an extra profile")
    end
    registry
end

function _document_identity(document, schema)
    id_field, domain, namespace, body_schema = _DOCUMENT_PROFILES[schema]
    object = _require_keys(
        document, ("schema", id_field, "canonical_identity"), schema)
    object["schema"] == schema || _reject(schema * " envelope changed")
    identity = object["canonical_identity"]
    try
        CI.validate_identity(
            identity; expected_domain=domain, expected_namespace=namespace)
    catch error
        _reject(schema * " canonical identity changed: " *
                sprint(showerror, error))
    end
    get(identity, "payload", nothing) isa AbstractDict &&
        get(identity["payload"], "schema", nothing) == body_schema ||
        _reject(schema * " body profile changed")
    object[id_field] == identity["id"] ||
        _reject(schema * " outer address differs from its identity")
    reminted = CI.mint_identity(domain, namespace, _copy_exact(identity["payload"]))
    identity == reminted ||
        _reject(schema * " identity is not the exact complete-body mint")
    identity
end

function _reference_for_document(document, schema)
    id_field = _DOCUMENT_PROFILES[schema][1]
    _artifact_reference(
        document[id_field], schema, IR.canonical_stream_bytes(document))
end

function _valid_digest(value)
    value isa AbstractString && length(value) == 64 &&
        all(character -> character in '0':'9' || character in 'a':'f', value)
end

function _source_profile(logical_name)
    if endswith(logical_name, ".schema.json") ||
            occursin("/schemas/", logical_name)
        ("json-schema-source@v1", "application/json")
    elseif endswith(logical_name, ".json")
        ("json-document-source@v1", "application/json")
    elseif endswith(logical_name, ".py")
        ("python-source@v1", "text/plain")
    elseif endswith(logical_name, ".jl")
        ("julia-source@v1", "text/plain")
    else
        ("implementation-source@v1", "text/plain")
    end
end

function _validate_logical_name(logical_name)
    logical_name isa AbstractString && !isempty(logical_name) ||
        _reject("Runtime source has an empty logical name")
    startswith(logical_name, "/") &&
        _reject("Runtime source logical name is absolute")
    occursin('\\', logical_name) &&
        _reject("Runtime source logical name is not portable")
    parts = split(String(logical_name), '/')
    all(part -> !isempty(part) && part != "." && part != "..", parts) ||
        _reject("Runtime source logical name is not normalized")
    String(logical_name)
end

function _source_reference(logical_name, raw)
    name = _validate_logical_name(logical_name)
    schema, media_type = _source_profile(name)
    _artifact_reference(
        "scalar-a1-release-repository-source/" * name *
        "@sha256-" * _sha256(raw), schema, raw; media_type=media_type)
end

function _runtime_content_id(body)
    _RUNTIME_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RUNTIME_TAG, body]))
end

const _RUNTIME_BODY_FIELDS = (
    "activation", "authority", "contract_version",
    "base_category_release_runtime", "effective_component_registry",
    "qualification_identity_registry", "identity_registry_semantic_sha256",
    "profile_registry", "profile_component_binding", "components",
    "execution_runtime_schema", "exact_source_bytes_required",
    "caller_selected_callbacks", "scalar_a1_release_adapter_selected",
    "assurance_qualification_candidate_bridge_selected",
    "pair_exact_membership_assurance_coverage_selected",
    "partition_exact_membership_and_pair_coverage_selected",
    "transitive_runtime_source_closure_selected", "released_roots_established",
    "fresh_release_assurance_established",
    "assurance_qualification_candidate_bridge_established",
    "released_assurance_qualified_pair_partition_established",
    "identical_presentation_multiple_origin_qualified",
    "current_scope_closure_established",
    "general_matrix_category_identity_established",
    "normalized_state_assembly_runtime_unified", "activation_blockers",
    "deferred_requirements", "open_requirements",
    _RUNTIME_FALSE_AUTHORITY_FIELDS...,
)

function _validate_component_binding(binding, expected)
    item = _require_keys(binding, (
        "schema", "role", "scope", "effective_id", "component_id",
        "compiler_module", "qualification_compiler_callable",
        "origin_support_compiler_callable",
        "repository_source_projection_sha256",
        "repository_component_source_count", "package_bootstrap_source",
        "bootstrap_source_is_runtime_component",
        "independent_source_reconstruction_complete", "scientific_authority",
        "release_authority",
    ), "qualification Runtime component binding")
    item["schema"] ==
            "scalar-a1-direct-qualification-component-binding@v1" &&
        item["role"] == "atlas_profile_registry_validator" &&
        item["scope"] ==
            "closed_artifact_scalar_a1_release_origin_support_projection" &&
        item["effective_id"] == expected.effective_id &&
        item["component_id"] == expected.component_id &&
        item["compiler_module"] ==
            "scalar_a1_release_direct_profile_subregistries" &&
        item["qualification_compiler_callable"] ==
            "compile_direct_qualification_profile_registry_candidate" &&
        item["origin_support_compiler_callable"] ==
            "compile_direct_origin_support_profile_registry_candidate" &&
        item["repository_source_projection_sha256"] ==
            expected.repository_projection_sha256 &&
        item["repository_component_source_count"] ==
            expected.component_source_count &&
        item["bootstrap_source_is_runtime_component"] === false &&
        item["independent_source_reconstruction_complete"] === false &&
        item["scientific_authority"] === false &&
        item["release_authority"] === false ||
        _reject("qualification Runtime component binding changed")
    _require_reference(
        item["package_bootstrap_source"], "python-source@v1",
        "qualification Runtime bootstrap"; media_type="text/plain")
    bootstrap = item["package_bootstrap_source"]
    bootstrap["artifact_id"] ==
            "scalar-a1-release-repository-source/" * _BOOTSTRAP_PATH *
            "@sha256-" * expected.bootstrap_sha256 &&
        bootstrap["sha256"] == expected.bootstrap_sha256 &&
        bootstrap["byte_count"] == expected.bootstrap_byte_count ||
        _reject("qualification Runtime bootstrap reference changed")
    item
end

function _validate_runtime(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "runtime_id", "body"),
        "qualification Runtime")
    body = _require_keys(
        object["body"], _RUNTIME_BODY_FIELDS, "qualification Runtime body")
    expected = get(_RUNTIME_BINDINGS, String(object["runtime_id"]), nothing)
    expected === nothing &&
        _reject("qualification Runtime is not a selected exact evidence root")
    object["schema"] == RUNTIME_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" &&
        object["runtime_id"] == _runtime_content_id(body) &&
        body["activation"] == "release-candidate" &&
        body["authority"] == _RUNTIME_AUTHORITY &&
        body["contract_version"] == _RUNTIME_CONTRACT_VERSION &&
        body["identity_registry_semantic_sha256"] ==
            expected.identity_semantic_sha256 &&
        body["execution_runtime_schema"] == L80.RUNTIME_ATTESTATION_SCHEMA &&
        body["activation_blockers"] == _ACTIVATION_BLOCKERS &&
        body["deferred_requirements"] == _DEFERRED_REQUIREMENTS &&
        body["open_requirements"] == _OPEN_REQUIREMENTS ||
        _reject("qualification Runtime fixed identity or requirements changed")
    _require_true_fields(body, (
        "exact_source_bytes_required", "scalar_a1_release_adapter_selected",
        "assurance_qualification_candidate_bridge_selected",
        "pair_exact_membership_assurance_coverage_selected",
        "partition_exact_membership_and_pair_coverage_selected",
        "transitive_runtime_source_closure_selected",
        "assurance_qualification_candidate_bridge_established",
    ), "qualification Runtime")
    _require_false_fields(body, (
        "caller_selected_callbacks", "released_roots_established",
        "fresh_release_assurance_established",
        "released_assurance_qualified_pair_partition_established",
        "identical_presentation_multiple_origin_qualified",
        "current_scope_closure_established",
        "general_matrix_category_identity_established",
        "normalized_state_assembly_runtime_unified",
        _RUNTIME_FALSE_AUTHORITY_FIELDS...,
    ), "qualification Runtime")
    _require_reference(
        body["base_category_release_runtime"], "json-document-source@v1",
        "qualification base Runtime")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "qualification effective component")
    _require_reference(
        body["qualification_identity_registry"], "json-document-source@v1",
        "qualification identity registry")
    _require_reference(
        body["profile_registry"], L80.PROFILE_REGISTRY_SCHEMA,
        "qualification profile registry")
    body["profile_registry"]["artifact_id"] == TERMINAL_PROFILE_REGISTRY_ID ||
        _reject("qualification Runtime changed its terminal profile binding")

    components = body["components"]
    components isa AbstractVector &&
        length(components) == expected.component_count ||
        _reject("qualification Runtime component count changed")
    names = String[]
    references = Dict{String,Any}()
    schema_counts = Dict{String,Int}()
    for row in components
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "qualification Runtime source row")
        name = _validate_logical_name(item["logical_name"])
        schema, media_type = _source_profile(name)
        reference = _require_reference(
            item["artifact"], schema, "qualification Runtime source";
            media_type=media_type)
        haskey(references, name) &&
            _reject("qualification Runtime repeats a logical source")
        references[name] = reference
        push!(names, name)
        schema_counts[schema] = get(schema_counts, schema, 0) + 1
    end
    names == sort(names) ||
        _reject("qualification Runtime sources are not canonically ordered")
    schema_counts == expected.source_schema_counts ||
        _reject("qualification Runtime source-profile counts changed")
    for (field, name) in (
            ("base_category_release_runtime", _BASE_RUNTIME_PATH),
            ("effective_component_registry", _EFFECTIVE_PATH),
            ("qualification_identity_registry", expected.identity_path))
        get(references, name, nothing) == body[field] ||
            _reject("qualification Runtime root differs from its source row")
    end
    alias = get(references, _PROFILE_ALIAS, nothing)
    alias !== nothing || _reject("qualification Runtime lacks its profile alias")
    for field in ("sha256", "byte_count", "media_type")
        alias[field] == body["profile_registry"][field] ||
            _reject("qualification profile alias differs from typed binding")
    end
    binding = _validate_component_binding(
        body["profile_component_binding"], expected)
    bootstrap_id = String(binding["package_bootstrap_source"]["artifact_id"])
    all(row -> row["artifact"]["artifact_id"] != bootstrap_id, components) ||
        _reject("qualification Runtime bootstrap entered its own components")
    body
end

function _parse_json_transport(raw, label)
    payload = raw
    if !isempty(payload) && payload[end] == 0x0a
        payload = payload[1:end-1]
        (!isempty(payload) && payload[end] == 0x0a) &&
            _reject(label * " has more than one transport newline")
    end
    document = try
        IR.parse_exact_json_bytes(payload)
    catch error
        _reject(label * " is not canonical JSON transport: " *
                sprint(showerror, error))
    end
    IR.canonical_stream_bytes(document) == payload ||
        _reject(label * " is not canonical JSON transport")
    document
end

function _validate_root_documents(
        body, references, bytes_by_id, runtime_id)
    expected = get(_RUNTIME_BINDINGS, String(runtime_id), nothing)
    expected === nothing &&
        _reject("qualification Runtime root binding is not selected")
    base_ref = body["base_category_release_runtime"]
    effective_ref = body["effective_component_registry"]
    identity_ref = body["qualification_identity_registry"]
    base_raw = bytes_by_id[String(base_ref["artifact_id"])]
    effective_raw = bytes_by_id[String(effective_ref["artifact_id"])]
    identity_raw = bytes_by_id[String(identity_ref["artifact_id"])]
    base = _parse_json_transport(base_raw, "qualification base Runtime source")
    effective = _parse_json_transport(
        effective_raw, "qualification effective source")
    identities = _parse_json_transport(
        identity_raw, "qualification identity source")

    get(base, "schema", nothing) ==
            "scalar-a1-release-runtime-contract@v1-candidate" &&
        get(base, "runtime_id", nothing) == expected.base_runtime_id &&
        get(get(base, "body", Dict()), "scientific_authority", nothing) === false &&
        get(get(base, "body", Dict()), "release_authority", nothing) === false ||
        _reject("qualification base Runtime source changed")
    get(effective, "schema", nothing) ==
            "scalar-a1-release-profile-effective-projection@v1-candidate" &&
        get(effective, "effective_id", nothing) == expected.effective_id ||
        _reject("qualification effective source changed")
    effective_body = _require_dict(
        get(effective, "body", nothing), "qualification effective body")
    get(effective_body, "source_component", nothing) isa AbstractDict &&
        get(effective_body["source_component"], "component_id", nothing) ==
            expected.component_id &&
        get(effective_body, "scientific_authority", nothing) === false &&
        get(effective_body, "release_authority", nothing) === false ||
        _reject("qualification effective component binding changed")
    _sha256(IR.canonical_stream_bytes(identities)) ==
        expected.identity_semantic_sha256 ||
        _reject("qualification identity semantic digest changed")
    if expected.identity_profile == :artifact_v19
        get(identities, "schema", nothing) ==
                "identity-domain-artifact-successor-registry@v18" &&
            get(identities, "profile_set", nothing) ==
                "autotqft-stage-i-selected-proposal-origin-support-identities@v19-candidate" &&
            get(identities, "authority", nothing) ==
                "identity_resolution_only_no_verdict_no_writer" &&
            get(identities, "product_authority", nothing) === false ||
            _reject("historical qualification identity registry changed")
    elseif expected.identity_profile == :flat_current
        _require_keys(
            identities,
            ("schema", "registry_version", "activation", "profile_set",
             "file_encoding", "entries"),
            "flat-current qualification identity registry")
        get(identities, "schema", nothing) ==
                "identity-domain-registry@v1" &&
            get(identities, "registry_version", nothing) ==
                "autotqft-identity-domains@current-candidate-1" &&
            get(identities, "activation", nothing) == "proposal-only" &&
            get(identities, "profile_set", nothing) ==
                "autotqft-theory-successor-identity-surfaces@v1" &&
            get(identities, "file_encoding", nothing) ==
                "autotqft-exact-json-line@v1" &&
            get(identities, "entries", nothing) isa AbstractVector &&
            length(identities["entries"]) == 125 ||
            _reject("flat-current qualification identity registry changed")
    else
        _reject("qualification identity profile is not selected")
    end
    nothing
end

function _validate_runtime_dependencies(
        runtime, predecessor, references, bytes_by_id, terminal_registry)
    body = _validate_runtime(runtime)
    predecessor_ids = Set(String.(predecessor.layer_artifact_ids))
    component_ids = Set{String}()
    for row in body["components"]
        name = String(row["logical_name"])
        reference = row["artifact"]
        artifact_id = String(reference["artifact_id"])
        artifact_id in predecessor_ids ||
            _reject("qualification Runtime source was not in layer 80")
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "qualification Runtime source " * name)
        catch error
            _reject("qualification Runtime source failed exact resolution: " *
                    sprint(showerror, error))
        end
        _source_reference(name, raw) == reference ||
            _reject("qualification Runtime source address differs from bytes")
        artifact_id in component_ids &&
            _reject("qualification Runtime component artifact repeats")
        push!(component_ids, artifact_id)
    end
    # The loader is an explicitly external bootstrap reference, not one of the
    # Runtime's selected archived components and not a terminal-archive
    # artifact.
    # Its bytes therefore remain a package/trust blocker; accepting the pinned
    # reference here must not be reported as source-byte closure.

    alias = only(row["artifact"] for row in body["components"]
                 if row["logical_name"] == _PROFILE_ALIAS)
    alias_raw = L49._resolved_raw(
        references, bytes_by_id, alias, "qualification profile alias")
    registry_ref = body["profile_registry"]
    registry_raw = L49._resolved_raw(
        references, bytes_by_id, registry_ref,
        "qualification typed profile registry")
    alias_raw == registry_raw ||
        _reject("qualification profile alias and typed registry bytes differ")
    parsed_registry = IR.parse_exact_json_bytes(registry_raw)
    parsed_registry == terminal_registry ||
        _reject("qualification Runtime bound another terminal registry")
    validate_layer83_registry(parsed_registry)
    _validate_root_documents(
        body, references, bytes_by_id, runtime["runtime_id"])
    nothing
end

function _validate_membership_support_row(row)
    item = _require_keys(row, (
        "schema", "subject_key", "membership", "assurance"),
        "membership-assurance support")
    item["schema"] == MEMBERSHIP_SUPPORT_SCHEMA &&
        item["subject_key"] isa AbstractString &&
        !isempty(item["subject_key"]) ||
        _reject("membership-assurance support row changed")
    _require_reference(
        item["membership"], L80.MEMBERSHIP_SCHEMA,
        "qualification membership")
    _require_reference(
        item["assurance"], L80.ASSURANCE_SCHEMA,
        "qualification assurance")
    item
end

function _validate_membership_support_rows(rows)
    rows isa AbstractVector && !isempty(rows) ||
        _reject("qualification has no membership-assurance support")
    for row in rows
        _validate_membership_support_row(row)
    end
    expected = sort(collect(rows); by=row -> (
        String(row["subject_key"]), String(row["assurance"]["artifact_id"])))
    collect(rows) == expected ||
        _reject("membership-assurance support is not canonically ordered")
    triples = Tuple{String,String,String}[]
    membership_by_subject = Dict{String,Any}()
    for row in rows
        key = String(row["subject_key"])
        triple = (key, String(row["membership"]["artifact_id"]),
                  String(row["assurance"]["artifact_id"]))
        triple in triples && _reject("membership-assurance support repeats")
        push!(triples, triple)
        prior = get(membership_by_subject, key, nothing)
        if prior === nothing
            membership_by_subject[key] = row["membership"]
        elseif prior != row["membership"]
            prior["artifact_id"] == row["membership"]["artifact_id"] &&
                _reject("membership support address collision")
            _reject("one subject acquired crossed membership support")
        end
    end
    rows
end

function _validate_pair_qualification(document)
    body = _document_identity(document, PAIR_QUALIFICATION_SCHEMA)["payload"]
    body = _require_keys(body, (
        "schema", "activation", "authority", "pair_claim", "category_level",
        "categorical_profile", "mathematical_ruleset", "runtime_contract_root",
        "membership_assurance_supports", "membership_count", "assurance_count",
        "support_accounting_sha256",
        "every_pair_membership_assurance_covered_candidate",
        "complete_membership_claim_matching_enforced", "exact_runtime_bound",
        "fresh_release_assurance_consumed",
        "released_pair_qualification_established",
        _FALSE_AUTHORITY_FIELDS...,
    ), "pair assurance-coverage body")
    level = get(body, "category_level", nothing)
    body["schema"] == PAIR_QUALIFICATION_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_candidate_pair_assurance_coverage_no_release" &&
        level in ("F", "R") &&
        body["categorical_profile"] == L80._CATEGORICAL_PROFILES[level] &&
        body["mathematical_ruleset"] == L80._MATHEMATICAL_RULESETS[level] ||
        _reject("pair assurance-coverage profile changed")
    _require_true_fields(body, (
        "every_pair_membership_assurance_covered_candidate",
        "complete_membership_claim_matching_enforced", "exact_runtime_bound",
    ), "pair assurance coverage")
    _require_false_fields(body, (
        "fresh_release_assurance_consumed",
        "released_pair_qualification_established",
        _FALSE_AUTHORITY_FIELDS...,
    ), "pair assurance coverage")
    _require_reference(body["pair_claim"], L80.PAIR_SCHEMA,
                       "qualified pair claim")
    _require_reference(body["runtime_contract_root"], RUNTIME_SCHEMA,
                       "qualification Runtime root")
    supports = _validate_membership_support_rows(
        body["membership_assurance_supports"])
    membership_keys = Set(Tuple{String,String}[
        (String(row["subject_key"]),
         String(row["membership"]["artifact_id"])) for row in supports])
    body["membership_count"] == length(membership_keys) &&
        body["assurance_count"] == length(supports) &&
        body["support_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(supports)) ||
        _reject("pair assurance-coverage accounting changed")
    body
end

function _validate_pair_support_row(row)
    item = _require_keys(row, (
        "schema", "left_subject_key", "right_subject_key",
        "pair_disposition", "pair_qualification"),
        "partition pair support")
    item["schema"] == PAIR_SUPPORT_SCHEMA &&
        item["left_subject_key"] isa AbstractString &&
        item["right_subject_key"] isa AbstractString &&
        item["left_subject_key"] < item["right_subject_key"] ||
        _reject("partition pair-support row changed")
    _require_reference(item["pair_disposition"], L80.PAIR_SCHEMA,
                       "partition qualified pair")
    _require_reference(item["pair_qualification"], PAIR_QUALIFICATION_SCHEMA,
                       "partition pair qualification")
    item
end

function _validate_pair_support_rows(rows)
    rows isa AbstractVector || _reject("partition pair support is not an array")
    for row in rows
        _validate_pair_support_row(row)
    end
    expected = sort(collect(rows); by=row -> (
        String(row["left_subject_key"]), String(row["right_subject_key"])))
    keys = Tuple{String,String}[(String(row["left_subject_key"]),
                                String(row["right_subject_key"])) for row in rows]
    collect(rows) == expected && length(keys) == length(unique(keys)) ||
        _reject("partition pair support repeats or is not ordered")
    rows
end

function _validate_partition_qualification(document)
    body = _document_identity(
        document, PARTITION_QUALIFICATION_SCHEMA)["payload"]
    body = _require_keys(body, (
        "schema", "activation", "authority", "partition_claim",
        "selected_scope", "runtime_contract_root",
        "membership_assurance_supports", "pair_qualification_supports",
        "scope_member_count", "assurance_count", "pair_proof_count",
        "membership_support_accounting_sha256",
        "pair_support_accounting_sha256",
        "every_scope_membership_assurance_covered_candidate",
        "every_partition_pair_proof_qualified_candidate",
        "complete_membership_claim_matching_enforced", "exact_runtime_bound",
        "fresh_release_assurance_consumed",
        "released_partition_qualification_established",
        "current_scope_established", "domain_cover_established",
        "census_established", _FALSE_AUTHORITY_FIELDS...,
    ), "partition assurance-coverage body")
    body["schema"] == PARTITION_QUALIFICATION_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_candidate_partition_assurance_coverage_no_release" ||
        _reject("partition assurance-coverage profile changed")
    _require_true_fields(body, (
        "every_scope_membership_assurance_covered_candidate",
        "every_partition_pair_proof_qualified_candidate",
        "complete_membership_claim_matching_enforced", "exact_runtime_bound",
    ), "partition assurance coverage")
    _require_false_fields(body, (
        "fresh_release_assurance_consumed",
        "released_partition_qualification_established",
        "current_scope_established", "domain_cover_established",
        "census_established", _FALSE_AUTHORITY_FIELDS...,
    ), "partition assurance coverage")
    _require_reference(body["partition_claim"], L80.PARTITION_SCHEMA,
                       "qualified partition claim")
    _require_reference(body["selected_scope"], L80.SCOPE_SCHEMA,
                       "qualified selected scope")
    _require_reference(body["runtime_contract_root"], RUNTIME_SCHEMA,
                       "qualification Runtime root")
    membership_supports = _validate_membership_support_rows(
        body["membership_assurance_supports"])
    pair_supports = _validate_pair_support_rows(
        body["pair_qualification_supports"])
    membership_keys = Set(Tuple{String,String}[
        (String(row["subject_key"]),
         String(row["membership"]["artifact_id"]))
        for row in membership_supports])
    body["scope_member_count"] == length(membership_keys) &&
        body["assurance_count"] == length(membership_supports) &&
        body["pair_proof_count"] == length(pair_supports) &&
        body["membership_support_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(membership_supports)) &&
        body["pair_support_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(pair_supports)) ||
        _reject("partition assurance-coverage accounting changed")
    body
end

function _runtime_occurrences(document, artifact_id)
    body = _validate_runtime(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "base_runtime_source", "base-runtime-source",
                    body["base_category_release_runtime"]),
        _occurrence(artifact_id, "effective_component_registry",
                    "effective-component-registry",
                    body["effective_component_registry"]),
        _occurrence(artifact_id, "qualification_identity_registry",
                    "identity-registry", body["qualification_identity_registry"]),
    ]
    for (index, row) in enumerate(body["components"])
        push!(rows, _occurrence(
            artifact_id, "runtime_source_artifact",
            "source-" * lpad(string(index - 1), 8, '0'), row["artifact"]))
    end
    rows
end

function _pair_qualification_occurrences(document, artifact_id)
    body = _validate_pair_qualification(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "qualified_pair_claim", "pair-claim",
                    body["pair_claim"]),
        _occurrence(artifact_id, "qualification_runtime_root",
                    "runtime-contract-root", body["runtime_contract_root"]),
    ]
    for (index, support) in enumerate(body["membership_assurance_supports"])
        suffix = lpad(string(index - 1), 8, '0')
        push!(rows, _occurrence(
            artifact_id, "qualified_membership", "membership-" * suffix,
            support["membership"]))
        push!(rows, _occurrence(
            artifact_id, "matching_release_assurance", "assurance-" * suffix,
            support["assurance"]))
    end
    rows
end

function _partition_qualification_occurrences(document, artifact_id)
    body = _validate_partition_qualification(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "qualified_partition_claim", "partition-claim",
                    body["partition_claim"]),
        _occurrence(artifact_id, "qualified_selected_scope", "selected-scope",
                    body["selected_scope"]),
        _occurrence(artifact_id, "qualification_runtime_root",
                    "runtime-contract-root", body["runtime_contract_root"]),
    ]
    for (index, support) in enumerate(body["membership_assurance_supports"])
        suffix = lpad(string(index - 1), 8, '0')
        push!(rows, _occurrence(
            artifact_id, "qualified_membership", "membership-" * suffix,
            support["membership"]))
        push!(rows, _occurrence(
            artifact_id, "matching_release_assurance", "assurance-" * suffix,
            support["assurance"]))
    end
    for (index, support) in enumerate(body["pair_qualification_supports"])
        suffix = lpad(string(index - 1), 8, '0')
        push!(rows, _occurrence(
            artifact_id, "qualified_pair_disposition", "pair-" * suffix,
            support["pair_disposition"]))
        push!(rows, _occurrence(
            artifact_id, "pair_assurance_qualification",
            "pair-qualification-" * suffix, support["pair_qualification"]))
    end
    rows
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    IR.canonical_stream_bytes(document) == raw ||
        _reject("layer-83 artifact bytes are not canonical exact JSON")
    expected_id, occurrences = if schema == RUNTIME_SCHEMA
        body = _validate_runtime(document)
        (_runtime_content_id(body), _runtime_occurrences(document, artifact_id))
    elseif schema == PAIR_QUALIFICATION_SCHEMA
        _validate_pair_qualification(document)
        (String(document["pair_qualification_id"]),
         _pair_qualification_occurrences(document, artifact_id))
    elseif schema == PARTITION_QUALIFICATION_SCHEMA
        _validate_partition_qualification(document)
        (String(document["partition_qualification_id"]),
         _partition_qualification_occurrences(document, artifact_id))
    else
        _reject("unknown layer-83 artifact schema")
    end
    expected_id == artifact_id ||
        _reject("layer-83 artifact address differs from its exact content")
    document, occurrences
end

function _validate_embedded_bindings(document, schema, references)
    if schema != RUNTIME_SCHEMA
        try
            IR._validate_embedded_reference_bindings(document, references)
        catch error
            _reject("assurance-coverage embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        return nothing
    end
    body = _validate_runtime(document)
    bootstrap = body["profile_component_binding"]["package_bootstrap_source"]
    bootstrap_id = String(bootstrap["artifact_id"])
    haskey(references, bootstrap_id) &&
        _reject("external Runtime bootstrap unexpectedly entered the archive")
    # The record language intentionally carries this one package-bootstrap
    # reference outside its self-addressed component closure.  Extend only the
    # reference index (never the byte assignment) so the generic visitor can
    # still prove that every other embedded reference resolves exactly.  The
    # missing bootstrap bytes remain explicit in the receipt's false gates.
    reference_index = copy(references)
    reference_index[bootstrap_id] = Dict{String,Any}(bootstrap)
    try
        IR._validate_embedded_reference_bindings(document, reference_index)
    catch error
        _reject("qualification Runtime embedded reference binding failed: " *
                sprint(showerror, error))
    end
    nothing
end

function _resolved_document(references, bytes_by_id, documents, reference,
                            expected_schema, label)
    _require_reference(reference, expected_schema, label)
    artifact_id = String(reference["artifact_id"])
    raw = try
        L49._resolved_raw(references, bytes_by_id, reference, label)
    catch error
        _reject(label * " failed exact resolution: " * sprint(showerror, error))
    end
    document = get!(documents, artifact_id) do
        try
            IR.parse_exact_json_bytes(raw)
        catch error
            _reject(label * " is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
    end
    schema = String(reference["artifact_schema"])
    if schema in _NEW_SCHEMAS
        _validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L80._LAYER80_SCHEMAS
        try
            L80._resolved_document(
                references, bytes_by_id, documents, reference,
                expected_schema, label)
        catch error
            _reject(label * " failed layer-80 validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _reference_collision_safe_equal(left, right, label)
    if left == right
        return left
    end
    if left isa AbstractDict && right isa AbstractDict &&
            get(left, "artifact_id", nothing) == get(right, "artifact_id", nothing)
        _reject(label * " has an artifact-address collision")
    end
    _reject(label * " changed its exact artifact reference")
end

function _validate_assurance_supports(
        subjects, supports, references, bytes_by_id, documents)
    targets = Dict{String,Any}()
    for subject in subjects
        L80._validate_subject(subject)
        key = String(subject["subject_key"])
        haskey(targets, key) && _reject("qualification target subject repeats")
        targets[key] = subject
    end
    covered = Set{String}()
    support_keys = Set{Tuple{String,String,String}}()
    for support in supports
        _validate_membership_support_row(support)
        key = String(support["subject_key"])
        subject = get(targets, key, nothing)
        subject === nothing &&
            _reject("qualification assurance supports an unrelated subject")
        _reference_collision_safe_equal(
            support["membership"], subject["membership"],
            "qualification target membership")
        membership = _resolved_document(
            references, bytes_by_id, documents, support["membership"],
            L80.MEMBERSHIP_SCHEMA, "qualification membership")
        L80._subject_from_membership(membership) == subject ||
            _reject("qualification subject differs from exact membership")
        assurance = _resolved_document(
            references, bytes_by_id, documents, support["assurance"],
            L80.ASSURANCE_SCHEMA, "qualification assurance")
        assurance_body = L80._validate_assurance(assurance)
        _reference_collision_safe_equal(
            assurance_body["membership_claim"], support["membership"],
            "qualification assurance membership claim")
        support["assurance"] ==
            L80._reference_for_document(assurance, L80.ASSURANCE_SCHEMA) ||
            _reject("qualification assurance reference changed exact bytes")
        triple = (key, String(support["membership"]["artifact_id"]),
                  String(support["assurance"]["artifact_id"]))
        triple in support_keys && _reject("qualification support triple repeats")
        push!(support_keys, triple)
        push!(covered, key)
    end
    covered == Set(keys(targets)) ||
        _reject("qualification does not cover every exact target membership")
    support_keys
end

function _validate_pair_join(
        qualification, runtime_reference, references, bytes_by_id, documents)
    body = _validate_pair_qualification(qualification)
    _reference_collision_safe_equal(
        body["runtime_contract_root"], runtime_reference,
        "pair qualification Runtime")
    pair = _resolved_document(
        references, bytes_by_id, documents, body["pair_claim"],
        L80.PAIR_SCHEMA, "qualified pair")
    pair_body = L80._validate_pair(pair)
    body["pair_claim"] == L80._reference_for_document(pair, L80.PAIR_SCHEMA) ||
        _reject("pair qualification changed pair bytes")
    body["category_level"] == pair_body["category_level"] &&
        body["categorical_profile"] == pair_body["categorical_profile"] &&
        body["mathematical_ruleset"] == pair_body["mathematical_ruleset"] ||
        _reject("pair qualification differs from pair profile")
    support_keys = _validate_assurance_supports(
        pair_body["subjects"], body["membership_assurance_supports"],
        references, bytes_by_id, documents)
    body["membership_count"] == length(pair_body["subjects"]) ||
        _reject("pair qualification membership count differs from pair")
    (pair=pair, body=body, pair_body=pair_body, support_keys=support_keys)
end

function _validate_partition_join(
        qualification, runtime_reference, references, bytes_by_id, documents)
    body = _validate_partition_qualification(qualification)
    _reference_collision_safe_equal(
        body["runtime_contract_root"], runtime_reference,
        "partition qualification Runtime")
    partition = _resolved_document(
        references, bytes_by_id, documents, body["partition_claim"],
        L80.PARTITION_SCHEMA, "qualified partition")
    scope = _resolved_document(
        references, bytes_by_id, documents, body["selected_scope"],
        L80.SCOPE_SCHEMA, "qualified selected scope")
    partition_body = L80._validate_partition(partition)
    scope_body = L80._validate_scope(scope)
    body["partition_claim"] ==
            L80._reference_for_document(partition, L80.PARTITION_SCHEMA) &&
        body["selected_scope"] ==
            L80._reference_for_document(scope, L80.SCOPE_SCHEMA) &&
        partition_body["selected_scope"] == body["selected_scope"] ||
        _reject("partition qualification changed partition or scope bytes")
    membership_support_keys = _validate_assurance_supports(
        scope_body["members"], body["membership_assurance_supports"],
        references, bytes_by_id, documents)
    body["scope_member_count"] == length(scope_body["members"]) ||
        _reject("partition qualification scope count differs from scope")

    proofs = Dict{String,Any}()
    for proof in partition_body["proofs"]
        pair_id = String(proof["pair_disposition"]["artifact_id"])
        haskey(proofs, pair_id) && _reject("partition pair proof repeats")
        proofs[pair_id] = proof
    end
    seen = Set{String}()
    for support in body["pair_qualification_supports"]
        pair_id = String(support["pair_disposition"]["artifact_id"])
        proof = get(proofs, pair_id, nothing)
        proof === nothing &&
            _reject("partition qualification includes an unrelated pair")
        _reference_collision_safe_equal(
            support["pair_disposition"], proof["pair_disposition"],
            "partition qualified pair proof")
        keys = sort(String[
            proof["left_subject_key"], proof["right_subject_key"]])
        support["left_subject_key"] == keys[1] &&
            support["right_subject_key"] == keys[2] ||
            _reject("partition pair-support subject keys changed")
        pair_qualification = _resolved_document(
            references, bytes_by_id, documents, support["pair_qualification"],
            PAIR_QUALIFICATION_SCHEMA, "partition pair qualification")
        support["pair_qualification"] ==
            _reference_for_document(
                pair_qualification, PAIR_QUALIFICATION_SCHEMA) ||
            _reject("partition pair-qualification reference changed bytes")
        joined = _validate_pair_join(
            pair_qualification, runtime_reference,
            references, bytes_by_id, documents)
        _reference_collision_safe_equal(
            joined.body["pair_claim"], support["pair_disposition"],
            "partition pair qualification claim")
        issubset(joined.support_keys, membership_support_keys) ||
            _reject("pair support is absent from partition membership support")
        pair_id in seen &&
            _reject("partition pair qualification repeats")
        push!(seen, pair_id)
    end
    seen == Set(keys(proofs)) ||
        _reject("partition does not qualify every retained pair proof")
    body["pair_proof_count"] == length(partition_body["proofs"]) ||
        _reject("partition qualification pair count differs from partition")
    (partition=partition, scope=scope, body=body,
     membership_support_keys=membership_support_keys)
end

function _validate_qualification_joins(
        predecessor, references, bytes_by_id, documents, terminal_registry)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in _NEW_SCHEMAS]
    runtimes = [row for row in new_documents if row["schema"] == RUNTIME_SCHEMA]
    pair_qualifications = [row for row in new_documents
                           if row["schema"] == PAIR_QUALIFICATION_SCHEMA]
    partition_qualifications = [row for row in new_documents
                                if row["schema"] == PARTITION_QUALIFICATION_SCHEMA]
    (length(runtimes), length(pair_qualifications),
     length(partition_qualifications)) == (1, 1, 1) ||
        _reject("layer-83 artifact cardinalities changed")
    runtime = only(runtimes)
    runtime_reference = _artifact_reference(
        runtime["runtime_id"], RUNTIME_SCHEMA,
        IR.canonical_stream_bytes(runtime))
    _validate_runtime_dependencies(
        runtime, predecessor, references, bytes_by_id, terminal_registry)
    pair_join = _validate_pair_join(
        only(pair_qualifications), runtime_reference,
        references, bytes_by_id, documents)
    partition_join = _validate_partition_join(
        only(partition_qualifications), runtime_reference,
        references, bytes_by_id, documents)
    pair_join.body["membership_assurance_supports"] ==
        partition_join.body["membership_assurance_supports"] ||
        _reject("fixed pair and partition support universes differ")
    pair_join.body["membership_count"] == 2 &&
        pair_join.body["assurance_count"] == 2 &&
        partition_join.body["scope_member_count"] == 2 &&
        partition_join.body["assurance_count"] == 2 &&
        partition_join.body["pair_proof_count"] == 1 ||
        _reject("fixed scalar/A1 assurance-coverage cardinalities changed")
    pair_join.pair_body["category_level"] == "R" &&
        pair_join.pair_body["disposition"] == "EQUIVALENT" ||
        _reject("fixed qualified pair changed mathematical disposition")
    nothing
end

function _occurrence_from_row(row)
    IR.DependencyOccurrence(
        String(row["dependent_artifact_id"]), String(row["occurrence"]),
        String(row["role"]), String(row["dependency_artifact_id"]))
end

function _edge_key(occurrence::IR.DependencyOccurrence)
    (occurrence.dependent_artifact_id, occurrence.occurrence,
     occurrence.role, occurrence.dependency_artifact_id)
end

function _occurrence_document(occurrence::IR.DependencyOccurrence)
    Dict{String,Any}(
        "dependent_artifact_id" => occurrence.dependent_artifact_id,
        "occurrence" => occurrence.occurrence,
        "role" => occurrence.role,
        "dependency_artifact_id" => occurrence.dependency_artifact_id,
    )
end

const _RECEIPT_BODY_FIELDS = (
    "activation", "authority", "terminal_manifest", "terminal_root",
    "terminal_profile_registry", "layer83_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles", "excluded_terminal_profiles",
    "layer_artifact_ids", "layer_dependency_occurrences",
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed80_replay_consumed", "layer83_3_profiles_validated",
    "layer83_3_artifacts_validated", "layer83_406_typed_occurrences_replayed",
    "native_layer83_registry_recompiled",
    "qualification_runtime_content_address_replayed",
    "qualification_runtime_388_selected_sources_rebound",
    "qualification_runtime_root_documents_replayed",
    "candidate_pair_assurance_coverage_replayed",
    "candidate_partition_assurance_coverage_replayed",
    "every_pair_and_scope_membership_assurance_covered",
    "every_partition_pair_proof_qualification_covered",
    "complete_membership_claim_matching_enforced",
    "pure_layer80_claim_identities_unchanged",
    "independent_layer83_implementation", "independent_layer83_execution_observed",
    "repository_source_inventory_independently_reconstructed",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "fresh_release_assurance_consumed",
    "released_assurance_qualification_established",
    "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "proposal_origin_support_established", "current_scope_established",
    "domain_cover_established", "census_established", "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "complete_terminal_profile_replay",
    "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "release_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)

const _RECEIPT_TRUE_FIELDS = (
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed80_replay_consumed", "layer83_3_profiles_validated",
    "layer83_3_artifacts_validated", "layer83_406_typed_occurrences_replayed",
    "native_layer83_registry_recompiled",
    "qualification_runtime_content_address_replayed",
    "qualification_runtime_388_selected_sources_rebound",
    "qualification_runtime_root_documents_replayed",
    "candidate_pair_assurance_coverage_replayed",
    "candidate_partition_assurance_coverage_replayed",
    "every_pair_and_scope_membership_assurance_covered",
    "every_partition_pair_proof_qualification_covered",
    "complete_membership_claim_matching_enforced",
    "pure_layer80_claim_identities_unchanged",
    "independent_layer83_implementation", "independent_layer83_execution_observed",
)

const _RECEIPT_FALSE_FIELDS = (
    "repository_source_inventory_independently_reconstructed",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "fresh_release_assurance_consumed",
    "released_assurance_qualification_established",
    "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "proposal_origin_support_established", "current_scope_established",
    "domain_cover_established", "census_established", "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "complete_terminal_profile_replay",
    "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "release_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)

function layer83_receipt(result::Layer83ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_83_profile_candidate_assurance_coverage_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer83_profile_registry_id" => LAYER83_PROFILE_REGISTRY_ID,
        "terminal_profile_count" => 85,
        "layer_profile_count" => result.layer_profile_count,
        "excluded_terminal_profile_count" =>
            result.excluded_terminal_profile_count,
        "physical_artifact_count" => result.physical_artifact_count,
        "physical_occurrence_count" => result.physical_occurrence_count,
        "layer_artifact_count" => result.layer_artifact_count,
        "layer_occurrence_count" => result.layer_occurrence_count,
        "layer_profiles" => copy(result.layer_profiles),
        "excluded_terminal_profiles" =>
            copy(result.excluded_terminal_profiles),
        "layer_artifact_ids" => copy(result.layer_artifact_ids),
        "layer_dependency_occurrences" =>
            [_occurrence_document(row) for row in result.layer_occurrences],
        "all_terminal_bytes_hash_checked" => true,
        "generic_terminal_graph_validated" => true,
        "fixed80_replay_consumed" => true,
        "layer83_3_profiles_validated" => true,
        "layer83_3_artifacts_validated" => true,
        "layer83_406_typed_occurrences_replayed" => true,
        "native_layer83_registry_recompiled" => true,
        "qualification_runtime_content_address_replayed" =>
            result.qualification_runtime_content_replayed,
        "qualification_runtime_388_selected_sources_rebound" =>
            result.selected_archived_source_surface_rebound,
        "qualification_runtime_root_documents_replayed" =>
            result.runtime_root_documents_replayed,
        "candidate_pair_assurance_coverage_replayed" =>
            result.candidate_pair_assurance_coverage_replayed,
        "candidate_partition_assurance_coverage_replayed" =>
            result.candidate_partition_assurance_coverage_replayed,
        "every_pair_and_scope_membership_assurance_covered" =>
            result.every_scope_membership_assurance_covered,
        "every_partition_pair_proof_qualification_covered" =>
            result.every_partition_pair_proof_covered,
        "complete_membership_claim_matching_enforced" =>
            result.exact_claim_support_matching_enforced,
        "pure_layer80_claim_identities_unchanged" => true,
        "independent_layer83_implementation" => true,
        "independent_layer83_execution_observed" => true,
        "repository_source_inventory_independently_reconstructed" =>
            result.independent_repository_source_inventory,
        "complete_execution_influence_closure" => false,
        "exact_source_byte_closure" => false,
        "fresh_release_assurance_consumed" =>
            result.fresh_release_assurance_consumed,
        "released_assurance_qualification_established" =>
            result.released_assurance_qualification_established,
        "category_algebra_recomputed" => false,
        "multiplicity_bearing_equivalence_v2_established" => false,
        "proposal_origin_support_established" =>
            result.proposal_origin_support_established,
        "current_scope_established" => false,
        "domain_cover_established" => false,
        "census_established" => false,
        "novelty_established" => false,
        "category_uniqueness_established" => false,
        "released_category_identity_membership_established" => false,
        "current_canon_membership_established" => false,
        "complete_terminal_profile_replay" =>
            result.complete_terminal_profile_replay,
        "independent_full_release_closure" => false,
        "complete_authority_acceptance_closure" => false,
        "complete_artifact_occurrence_release_closure" => false,
        "portable_package_complete" => false,
        "out_of_package_trust_selected" => false,
        "fresh_release_replay_complete" => false,
        "scientific_authority" => result.scientific_authority,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "release_authority" => result.release_authority,
        "writer_authority" => false,
        "product_authority" => false,
        "external_union_authority" => false,
        "genesis_authority" => false,
    )
    document = Dict{String,Any}(
        "schema" => RECEIPT_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "receipt_id" => _RECEIPT_PREFIX * _sha256(
            IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])),
        "body" => body,
    )
    validate_layer83_receipt(document)
end

function validate_layer83_receipt(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-83 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-83 receipt header changed")
    body = _require_keys(object["body"], _RECEIPT_BODY_FIELDS,
                         "layer-83 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-83 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_83_profile_candidate_assurance_coverage_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer83_profile_registry_id"] == LAYER83_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 83 &&
        body["excluded_terminal_profile_count"] == 2 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 1010 &&
        body["layer_occurrence_count"] == 6579 ||
        _reject("layer-83 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER83_SCHEMAS)) ||
        _reject("layer-83 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 2 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER83_SCHEMAS)) ||
        _reject("layer-83 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 1010 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-83 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 6579 ||
        _reject("layer-83 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-83 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-83 receipt occurrences are not a canonical set")
    _require_true_fields(body, _RECEIPT_TRUE_FIELDS, "layer-83 receipt")
    _require_false_fields(body, _RECEIPT_FALSE_FIELDS, "layer-83 receipt")
    object
end

"""Replay the first 83 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer83(
        archive_directory::AbstractString,
        manifest_id::AbstractString=TERMINAL_MANIFEST_ID)
    predecessor = try
        L80.replay_terminal_layer80(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-80 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 80 ||
        _reject("layer-80 predecessor profile scope changed")

    archive = try
        IR._assert_real_directory(archive_directory, "archive directory")
    catch error
        _reject("archive directory is unavailable: " * sprint(showerror, error))
    end
    objects_directory = IR._assert_real_directory(
        joinpath(archive, "objects"), "archive objects directory")
    roots_directory = IR._assert_real_directory(
        joinpath(archive, "roots"), "archive roots directory")
    manifest_name = IR.archive_address_filename(
        "manifest", manifest_id, ".json")
    manifest_raw = IR._read_regular_file(
        joinpath(roots_directory, manifest_name), "archive manifest root")
    manifest = try
        IR.validate_closure_manifest(IR.parse_exact_json_bytes(manifest_raw))
    catch error
        _reject("terminal manifest failed exact validation: " *
                sprint(showerror, error))
    end
    manifest["manifest_id"] == manifest_id ||
        _reject("archive root path and terminal manifest differ")
    references = Dict(
        String(reference["artifact_id"]) => Dict{String,Any}(reference)
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        name = IR.archive_address_filename("artifact", artifact_id, ".bin")
        raw = IR._read_regular_file(
            joinpath(objects_directory, name), "archived artifact")
        try
            IR._reference_matches_bytes(reference, raw, "archived artifact")
        catch error
            _reject("archived artifact bytes differ from their reference: " *
                    sprint(showerror, error))
        end
        bytes_by_id[artifact_id] = raw
    end

    registry_reference = manifest["body"]["profile_registry"]
    registry_id = String(registry_reference["artifact_id"])
    registry_id == TERMINAL_PROFILE_REGISTRY_ID ||
        _reject("terminal manifest selected another profile registry")
    predecessor.manifest_id == manifest_id &&
        predecessor.terminal_profile_registry_id == registry_id &&
        predecessor.physical_artifact_count == length(references) &&
        predecessor.physical_occurrence_count ==
            length(manifest["body"]["dependency_occurrences"]) ||
        _reject("layer-80 predecessor selected another terminal root")
    terminal_registry = validate_layer83_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    descriptors = IR._descriptor_map(terminal_registry)
    layer_profiles = sort(collect(_LAYER83_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER83_SCHEMAS)))
    native = _copy_exact(terminal_registry)
    native["body"]["profiles"] = [
        row for row in native["body"]["profiles"]
        if row["artifact_schema"] in _LAYER83_SCHEMAS]
    native["registry_id"] = LAYER83_PROFILE_REGISTRY_ID
    validate_layer83_registry(native; allow_terminal_superset=false)

    documents = Dict{String,Any}()
    extracted_new = IR.DependencyOccurrence[]
    new_artifact_ids = String[]
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        schema in _NEW_SCHEMAS || continue
        push!(new_artifact_ids, artifact_id)
        raw = bytes_by_id[artifact_id]
        document = try
            IR.parse_exact_json_bytes(raw)
        catch error
            _reject("assurance-coverage artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        _validate_embedded_bindings(validated, schema, references)
        documents[artifact_id] = validated
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("layer-83 profile emitted another artifact ID")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("layer-83 profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("layer-83 profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("layer-83 profile emitted an unregistered role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("layer-83 occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("layer-83 occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_qualification_joins(
        predecessor, references, bytes_by_id, documents, terminal_registry)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-83 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER83_SCHEMAS || continue
        push!(declared, _occurrence_from_row(edge))
    end
    sort!(declared; by=_edge_key)
    extracted == declared ||
        _reject("terminal manifest differs from layer-83 extracted occurrences")
    length(new_artifact_ids) == 3 && length(extracted_new) == 406 ||
        _reject("three assurance-coverage profiles changed surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER83_SCHEMAS])
    length(layer_profiles) == 83 && length(excluded_profiles) == 2 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-83 terminal profile/artifact projection changed")

    Layer83ReplayResult(
        String(manifest_id), registry_id, 83,
        length(terminal_registry["body"]["profiles"]) - 83,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        true, true, true, true, true, true, true, true,
        false, false, false, false, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer83Replay
