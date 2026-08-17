"""Independent 62-to-66 profile replay for the scalar/A1 release graph.

This additive reader preserves the layer-62 predecessor. It recompiles the
four category-membership descriptors; validates every archived Runtime,
assurance, receipt, and manifest instance; reconstructs each admitted
presentation's exact SP2 identity from its semantic subject; and checks every
route-local R-to-F identity and receipt parent.

The layer establishes candidate membership in an already reconstructed exact
identity envelope. It does not rerun F/R category algebra, establish global
category uniqueness, release a membership, select a current view, or grant
scientific, equivalence, admission, release, writer, or product authority.
"""
module ScalarA1ReleaseIndependentLayer66Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer62Replay.jl"))
using .ScalarA1ReleaseIndependentLayer62Replay

const L62 = ScalarA1ReleaseIndependentLayer62Replay
const L58 = L62.L58
const L49 = L62.L49
const L37 = L62.L37
const IR = L62.IR
const CI = L62.CI

export Layer66ReplayRejected, Layer66ReplayResult,
       validate_layer66_registry, replay_terminal_layer66,
       layer66_receipt, validate_layer66_receipt,
       LAYER66_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L62.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L62.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L62.TERMINAL_ROOT_ID
const LAYER62_PROFILE_REGISTRY_ID = L62.LAYER62_PROFILE_REGISTRY_ID
const LAYER66_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "372edc98223307f391f696d6973956d98bd4b3a4ba3eb2141db34664b27db823"

const ASSURANCE_SCHEMA =
    "scientific-cr1-category-membership-assurance@v1-candidate"
const MEMBERSHIP_RECEIPT_SCHEMA =
    "scientific-cr1-category-membership-receipt@v1-candidate"
const MEMBERSHIP_MANIFEST_SCHEMA =
    "scientific-cr1-category-membership-manifest@v1-candidate"
const RUNTIME_SCHEMA = "atlas-cr1-category-membership-runtime@v1-candidate"

const _NEW_SCHEMAS = Set((
    ASSURANCE_SCHEMA, MEMBERSHIP_RECEIPT_SCHEMA,
    MEMBERSHIP_MANIFEST_SCHEMA, RUNTIME_SCHEMA,
))
const _LAYER66_SCHEMAS = union(copy(L62._LAYER62_SCHEMAS), _NEW_SCHEMAS)

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer66-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer66-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer66-replay-sha256-"

const _RUNTIME_PREFIX = "atlas-category-membership-runtime-sha256-"
const _RUNTIME_TAG = "autotqft-atlas-category-membership-runtime@v1"
const _ASSURANCE_PREFIX = "cr1-category-membership-assurance-sha256-"
const _ASSURANCE_TAG = "autotqft-cr1-category-membership-assurance@v1"
const _MEMBERSHIP_RECEIPT_PREFIX =
    "cr1-category-membership-receipt-sha256-"
const _MEMBERSHIP_RECEIPT_TAG =
    "autotqft-cr1-category-membership-receipt@v1"
const _MEMBERSHIP_MANIFEST_PREFIX =
    "cr1-category-membership-manifest-sha256-"
const _MEMBERSHIP_MANIFEST_TAG =
    "autotqft-cr1-category-membership-manifest@v1"

const _RUNTIME_AUTHORITY =
    "source_bound_category_membership_join_no_category_algebra_no_release"
const _ASSURANCE_AUTHORITY =
    "exact_sp2_membership_join_primary_c7_only_not_released"
const _MEMBERSHIP_RECEIPT_AUTHORITY =
    "candidate_category_identity_membership_not_current_view"
const _MEMBERSHIP_MANIFEST_AUTHORITY =
    "closed_candidate_category_memberships_not_released_canon"

const _NO_AUTHORITY_FIELDS = L62._NO_AUTHORITY_FIELDS
const _SOURCE_PROFILES = L62._SOURCE_PROFILES
const _ASSURANCE_PROFILES = Dict(
    "F" => "fusion-category-identity-membership-assurance@candidate-v1",
    "R" => "braided-category-identity-membership-assurance@candidate-v1",
)
const _MEMBERSHIP_RECEIPT_PROFILES = Dict(
    "F" => "fusion-category-identity-membership@candidate-v1",
    "R" => "braided-category-identity-membership@candidate-v1",
)
# Exact scalar skeletal membership uses the complete Aut(N) semidirect gauge
# orbit and stabilizer semantics already bound by the reconstructed SP2 data.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
const _EQUIVALENCE_RULESETS = Dict(
    "F" => "equivalence@v1",
    "R" => "equivalence@v1-joint-fr-gauge@2",
)

struct Layer66ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer66ReplayRejected) =
    print(io, error.message)

struct Layer66ReplayResult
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
    candidate_category_identity_membership_replayed::Bool
    sp2_identity_reconstruction_replayed::Bool
    r_to_f_identity_projection_replayed::Bool
    category_algebra_recomputed::Bool
    category_uniqueness_established::Bool
    complete_terminal_profile_replay::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer66ReplayRejected(String(message)))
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
            _reject(label * " crossed " * field)
    end
    nothing
end

function _document_id(prefix, tag, body)
    String(prefix) * _sha256(IR.canonical_stream_bytes(Any[String(tag), body]))
end

function _artifact_reference(artifact_id, artifact_schema, raw;
                             media_type="application/json")
    L62._artifact_reference(
        artifact_id, artifact_schema, raw; media_type=media_type)
end

function _require_reference(reference, expected, label;
                            media_type="application/json")
    L62._require_reference(
        reference, expected, label; media_type=media_type)
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _reference_for_document(document, id_field, schema)
    raw = IR.canonical_stream_bytes(document)
    _artifact_reference(document[id_field], schema, raw)
end

function _descriptor(schema, identity_profile, rules)
    L49._descriptor(
        schema, identity_profile, rules,
        "fixed-category-membership-occurrences@v1")
end

function _new_descriptors()
    Dict{String,Any}(
        ASSURANCE_SCHEMA => _descriptor(
            ASSURANCE_SCHEMA,
            "category-membership-assurance-content-address@v1", (
                ("candidate_admission_receipt", (
                    L62.ADMISSION_RECEIPT_SCHEMA,)),
                ("fusion_membership_assurance", (ASSURANCE_SCHEMA,)),
                ("membership_runtime", (RUNTIME_SCHEMA,)),
                ("semantic_subject", (L37.SEMANTIC_SUBJECT_SCHEMA,)),
                ("target_validation", (L58.CLAIM_VALIDATION_SCHEMA,)),
            )),
        MEMBERSHIP_RECEIPT_SCHEMA => _descriptor(
            MEMBERSHIP_RECEIPT_SCHEMA,
            "category-membership-receipt-content-address@v1", (
                ("candidate_admission_receipt", (
                    L62.ADMISSION_RECEIPT_SCHEMA,)),
                ("fusion_membership_receipt", (
                    MEMBERSHIP_RECEIPT_SCHEMA,)),
                ("membership_assurance", (ASSURANCE_SCHEMA,)),
                ("membership_runtime", (RUNTIME_SCHEMA,)),
            )),
        MEMBERSHIP_MANIFEST_SCHEMA => _descriptor(
            MEMBERSHIP_MANIFEST_SCHEMA,
            "category-membership-manifest-content-address@v1", (
                ("candidate_admission_receipt", (
                    L62.ADMISSION_RECEIPT_SCHEMA,)),
                ("category_membership_receipt", (
                    MEMBERSHIP_RECEIPT_SCHEMA,)),
                ("membership_runtime", (RUNTIME_SCHEMA,)),
            )),
        RUNTIME_SCHEMA => _descriptor(
            RUNTIME_SCHEMA,
            "category-membership-runtime-content-address@v1", (
                ("base_candidate_admission_runtime", (L62.RUNTIME_SCHEMA,)),
                ("effective_component_registry", ("json-document-source@v1",)),
                ("membership_profile_component", _SOURCE_PROFILES),
            )),
    )
end

function _layer62_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L62._LAYER62_SCHEMAS]
    projected["registry_id"] = LAYER62_PROFILE_REGISTRY_ID
    L62.validate_layer62_registry(projected)
end

function validate_layer66_registry(registry;
                                   allow_terminal_superset::Bool=true)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(registry["registry_id"])
    if registry_id == LAYER66_PROFILE_REGISTRY_ID
        nothing
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        nothing
    else
        _reject("layer-66 replay received an unbound registry")
    end
    _layer62_projection(registry)
    descriptors = IR._descriptor_map(registry)
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("category-membership descriptor changed for " * schema)
    end
    if registry_id == LAYER66_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER66_SCHEMAS ||
            _reject("native layer-66 registry has an extra profile")
    end
    registry
end

function _content_body(document, schema, id_field, prefix, tag, fields,
                       authority)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", id_field, "body"),
        schema)
    object["schema"] == schema &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject(schema * " header changed")
    body = _require_keys(object["body"], fields, schema * " body")
    body["activation"] == "release-candidate" &&
        body["authority"] == authority ||
        _reject(schema * " crossed its fixed activation or authority")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, schema)
    object[id_field] == _document_id(prefix, tag, body) ||
        _reject(schema * " ID does not bind its complete body")
    body
end

function _validate_category_identity(identity, level)
    level in ("F", "R") ||
        _reject("category identity has an unsupported level")
    try
        CI.validate_identity(
            identity;
            expected_domain=L37._SPINE_DOMAINS[level],
            expected_namespace="SP")
    catch error
        _reject("category identity is not an exact SP2 identity: " *
                sprint(showerror, error))
    end
    fields = level == "F" ? (
        "schema", "level", "based_ring_identity",
        "canonical_f_orbit_signature") : (
        "schema", "level", "based_ring_identity",
        "canonical_f_orbit_signature",
        "canonical_joint_fr_orbit_signature")
    payload = _require_keys(
        identity["payload"], fields, "category identity payload")
    payload["schema"] == L37._SPINE_KEY_SCHEMA &&
        payload["level"] == level ||
        _reject("category identity changed its SP2 profile")
    try
        L37._validate_based_ring_identity(payload["based_ring_identity"])
        L37._validate_signature(
            payload["canonical_f_orbit_signature"],
            "category identity F signature")
        if level == "R"
            L37._validate_signature(
                payload["canonical_joint_fr_orbit_signature"],
                "category identity joint F/R signature")
        end
    catch error
        _reject("category identity payload failed exact validation: " *
                sprint(showerror, error))
    end
    identity
end

function _expected_f_parent_identity(identity)
    source = _validate_category_identity(identity, "R")["payload"]
    CI.mint_identity(
        L37._SPINE_DOMAINS["F"], "SP", Dict{String,Any}(
            "schema" => L37._SPINE_KEY_SCHEMA,
            "level" => "F",
            "based_ring_identity" => _copy_exact(
                source["based_ring_identity"]),
            "canonical_f_orbit_signature" => _copy_exact(
                source["canonical_f_orbit_signature"]),
        ))
end

function _same_identity(left, right, label)
    left_level = String(left["payload"]["level"])
    right_level = String(right["payload"]["level"])
    left_level == right_level || _reject(label * " changed level")
    _validate_category_identity(left, left_level)
    _validate_category_identity(right, right_level)
    left == right || _reject(label * " changed exact identity")
    left
end

function _validate_profile_component(identity)
    try
        CI.validate_identity(
            identity;
            expected_domain=
                "autotqft.validator-component@atlas-effective-candidate-v21",
            expected_namespace="VC")
    catch error
        _reject("category-membership component identity is invalid: " *
                sprint(showerror, error))
    end
    payload = _require_keys(identity["payload"], (
        "schema", "effective_registry", "source_registry", "role", "scope",
        "implementation_id", "component", "released_authority",
        "product_authority"), "category-membership component")
    role = "atlas_profile_registry_validator"
    scope = "closed_artifact_scalar_a1_category_identity_membership"
    payload["schema"] == "atlas-effective-validator-component-body@v3" &&
        payload["role"] == role && payload["scope"] == scope &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("category-membership component changed scope or authority")
    implementation = payload["implementation_id"]
    implementation isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(implementation)) ||
        _reject("category-membership implementation ID is invalid")
    component = _require_dict(
        payload["component"], "category-membership component implementation")
    get(component, "role", nothing) == role &&
        get(component, "unsupported_scope_semantics", nothing) ==
            "fail_closed" &&
        scope in get(component, "supported_scopes", Any[]) ||
        _reject("category-membership implementation changed scope")
    identity
end

const _RUNTIME_FIELDS = (
    "activation", "authority", "base_candidate_admission_runtime",
    "effective_component_registry", "profile_registry",
    "profile_component_binding", "components", "exact_source_bytes_required",
    "caller_selected_callbacks", "category_algebra_recomputed",
    "independent_c7_implementation_bound", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_runtime(document)
    body = _content_body(
        document, RUNTIME_SCHEMA, "runtime_id", _RUNTIME_PREFIX, _RUNTIME_TAG,
        _RUNTIME_FIELDS, _RUNTIME_AUTHORITY)
    body["profile_registry"] == Dict{String,Any}(
        "schema" => IR.PROFILE_REGISTRY_SCHEMA,
        "registry_id" => LAYER66_PROFILE_REGISTRY_ID) &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["category_algebra_recomputed"] === false &&
        body["independent_c7_implementation_bound"] === false ||
        _reject("category-membership Runtime crossed its fixed boundary")
    _require_reference(
        body["base_candidate_admission_runtime"], L62.RUNTIME_SCHEMA,
        "category-membership candidate-admission Runtime")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "category-membership effective registry")
    binding = _validate_profile_component(body["profile_component_binding"])
    rows = body["components"]
    rows isa AbstractVector && length(rows) == 290 ||
        _reject("category-membership Runtime changed its source universe")
    names = String[]
    references = Dict{String,Any}()
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "category-membership Runtime component")
        item["logical_name"] isa AbstractString ||
            _reject("category-membership component name is invalid")
        logical_name = String(item["logical_name"])
        push!(names, logical_name)
        schema, media = L49._component_schema(logical_name)
        reference = _require_reference(
            item["artifact"], schema,
            "category-membership Runtime component"; media_type=media)
        expected_id = "cr1-runtime-component-sha256-" * _sha256(
            IR.canonical_stream_bytes(Any[
                "autotqft-cr1-runtime-component@v1", logical_name,
                reference["sha256"],
            ]))
        reference["artifact_id"] == expected_id ||
            _reject("category-membership component address changed")
        references[logical_name] = reference
    end
    names == sort(unique(names)) ||
        _reject("category-membership source list is not canonical and unique")
    effective_name =
        "prototype/atlas_validator_component_effective_v21_candidate.json"
    get(references, effective_name, nothing) ==
        body["effective_component_registry"] ||
        _reject("category-membership effective registry is outside its sources")
    dependencies = binding["payload"]["component"]["dependency_paths"]
    dependencies isa AbstractVector &&
        all(path -> path isa AbstractString &&
                    haskey(references, String(path)), dependencies) ||
        _reject("category-membership Runtime omits a component dependency")
    document
end

const _ASSURANCE_FIELDS = (
    "activation", "authority", "route", "level", "assurance_profile",
    "runtime_contract", "candidate_admission_receipt", "target_validation",
    "semantic_subject", "category_identity", "identity_profile",
    "equivalence_ruleset", "fusion_membership_assurance", "parent_projection",
    "candidate_admission_freshly_resolved",
    "semantic_identity_freshly_reconstructed",
    "complete_identity_envelope_compared", "category_algebra_recomputed",
    "independent_c7_assurance_established",
    "solution_family_exhaustion_computed", "global_quotient_computed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_assurance(document)
    body = _content_body(
        document, ASSURANCE_SCHEMA, "assurance_id", _ASSURANCE_PREFIX,
        _ASSURANCE_TAG, _ASSURANCE_FIELDS, _ASSURANCE_AUTHORITY)
    level = get(body, "level", nothing)
    level in ("F", "R") ||
        _reject("category-membership assurance has an invalid level")
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["assurance_profile"] == _ASSURANCE_PROFILES[level] &&
        body["equivalence_ruleset"] == _EQUIVALENCE_RULESETS[level] &&
        body["identity_profile"] == L37._SPINE_KEY_SCHEMA &&
        body["candidate_admission_freshly_resolved"] === true &&
        body["semantic_identity_freshly_reconstructed"] === true &&
        body["complete_identity_envelope_compared"] === true &&
        body["category_algebra_recomputed"] === false &&
        body["independent_c7_assurance_established"] === false &&
        body["solution_family_exhaustion_computed"] === false &&
        body["global_quotient_computed"] === false ||
        _reject("category-membership assurance crossed its boundary")
    _validate_category_identity(body["category_identity"], level)
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("candidate_admission_receipt", L62.ADMISSION_RECEIPT_SCHEMA),
            ("target_validation", L58.CLAIM_VALIDATION_SCHEMA),
            ("semantic_subject", L37.SEMANTIC_SUBJECT_SCHEMA))
        _require_reference(body[field], schema,
                           "category-membership assurance " * field)
    end
    if level == "F"
        body["fusion_membership_assurance"] === nothing &&
            body["parent_projection"] == "NOT_APPLICABLE_F" ||
            _reject("F category-membership assurance acquired an F parent")
    else
        _require_reference(
            body["fusion_membership_assurance"], ASSURANCE_SCHEMA,
            "R category-membership assurance F parent")
        body["parent_projection"] == "PROVED_EXACT_F_PARENT" ||
            _reject("R category-membership assurance lacks exact F projection")
        _validate_category_identity(
            _expected_f_parent_identity(body["category_identity"]), "F")
    end
    document
end

const _MEMBERSHIP_RECEIPT_FIELDS = (
    "activation", "authority", "route", "level", "receipt_profile",
    "runtime_contract", "candidate_admission_receipt",
    "membership_assurance", "category_identity", "equivalence_ruleset",
    "fusion_membership_receipt", "decision",
    "presentation_candidate_admission_consumed",
    "candidate_category_identity_membership_established",
    "independent_c7_assurance_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "category_uniqueness_established",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_membership_receipt(document)
    body = _content_body(
        document, MEMBERSHIP_RECEIPT_SCHEMA, "receipt_id",
        _MEMBERSHIP_RECEIPT_PREFIX, _MEMBERSHIP_RECEIPT_TAG,
        _MEMBERSHIP_RECEIPT_FIELDS, _MEMBERSHIP_RECEIPT_AUTHORITY)
    level = get(body, "level", nothing)
    level in ("F", "R") ||
        _reject("category-membership receipt has an invalid level")
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["receipt_profile"] == _MEMBERSHIP_RECEIPT_PROFILES[level] &&
        body["equivalence_ruleset"] == _EQUIVALENCE_RULESETS[level] &&
        body["decision"] ==
            "CANDIDATE_CATEGORY_IDENTITY_MEMBERSHIP_ESTABLISHED_NOT_RELEASED" &&
        body["presentation_candidate_admission_consumed"] === true &&
        body["candidate_category_identity_membership_established"] === true &&
        body["independent_c7_assurance_established"] === false &&
        body["released_category_identity_membership_established"] === false &&
        body["current_canon_membership_established"] === false &&
        body["category_uniqueness_established"] === false ||
        _reject("category-membership receipt crossed its boundary")
    _validate_category_identity(body["category_identity"], level)
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("candidate_admission_receipt", L62.ADMISSION_RECEIPT_SCHEMA),
            ("membership_assurance", ASSURANCE_SCHEMA))
        _require_reference(body[field], schema,
                           "category-membership receipt " * field)
    end
    if level == "F"
        body["fusion_membership_receipt"] === nothing ||
            _reject("F category-membership receipt acquired an F parent")
    else
        _require_reference(
            body["fusion_membership_receipt"], MEMBERSHIP_RECEIPT_SCHEMA,
            "R category-membership receipt F parent")
    end
    document
end

const _MEMBERSHIP_MANIFEST_FIELDS = (
    "activation", "authority", "route", "membership_scope",
    "runtime_contract", "memberships", "root_receipt", "membership_count",
    "membership_edge_index", "membership_accounting_sha256",
    "dependency_accounting_sha256",
    "candidate_category_identity_membership_complete",
    "independent_c7_assurance_established",
    "solution_family_exhaustion_computed", "global_quotient_computed",
    "released_category_canon_established", "current_view_established",
    "category_uniqueness_established", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_membership_manifest(document)
    body = _content_body(
        document, MEMBERSHIP_MANIFEST_SCHEMA, "manifest_id",
        _MEMBERSHIP_MANIFEST_PREFIX, _MEMBERSHIP_MANIFEST_TAG,
        _MEMBERSHIP_MANIFEST_FIELDS, _MEMBERSHIP_MANIFEST_AUTHORITY)
    memberships = body["memberships"]
    memberships isa AbstractVector && length(memberships) in (1, 2) ||
        _reject("category-membership manifest has invalid cardinality")
    levels = String[]
    for row in memberships
        item = _require_keys(row, (
            "level", "receipt", "candidate_admission_receipt",
            "category_identity"), "category-membership manifest row")
        level = String(item["level"])
        level in ("F", "R") ||
            _reject("category-membership manifest row has invalid level")
        push!(levels, level)
        _require_reference(
            item["receipt"], MEMBERSHIP_RECEIPT_SCHEMA,
            "category-membership manifest receipt")
        _require_reference(
            item["candidate_admission_receipt"],
            L62.ADMISSION_RECEIPT_SCHEMA,
            "category-membership manifest admission")
        _validate_category_identity(item["category_identity"], level)
    end
    levels == (length(memberships) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("category-membership manifest changed F/R ordering")
    edges = length(memberships) == 1 ? Any[] : Any[Dict{String,Any}(
        "schema" => "scientific-cr1-category-membership-edge@v1",
        "role" => "fusion-category-membership-parent",
        "dependency_receipt" => _copy_exact(memberships[1]["receipt"]),
        "dependent_receipt" => _copy_exact(memberships[2]["receipt"]),
    )]
    scope = length(memberships) == 1 ?
        "fusion-category-identity-membership" :
        "braided-category-identity-membership-with-fusion-parent"
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["membership_scope"] == scope &&
        body["root_receipt"] == memberships[end]["receipt"] &&
        body["membership_count"] == length(memberships) &&
        body["membership_edge_index"] == edges &&
        body["membership_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(memberships)) &&
        body["dependency_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(edges)) &&
        body["candidate_category_identity_membership_complete"] === true &&
        body["independent_c7_assurance_established"] === false &&
        body["solution_family_exhaustion_computed"] === false &&
        body["global_quotient_computed"] === false &&
        body["released_category_canon_established"] === false &&
        body["current_view_established"] === false &&
        body["category_uniqueness_established"] === false ||
        _reject("category-membership manifest accounting changed")
    _require_reference(
        body["runtime_contract"], RUNTIME_SCHEMA,
        "category-membership manifest Runtime")
    _require_reference(
        body["root_receipt"], MEMBERSHIP_RECEIPT_SCHEMA,
        "category-membership manifest root")
    if length(memberships) == 2
        _same_identity(
            _expected_f_parent_identity(memberships[2]["category_identity"]),
            memberships[1]["category_identity"],
            "category-membership manifest R-to-F projection")
    end
    document
end

function _runtime_occurrences(document, artifact_id)
    body = _validate_runtime(document)["body"]
    rows = Any[
        ("base_candidate_admission_runtime", "base-admission-runtime",
         body["base_candidate_admission_runtime"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    for (index, row) in enumerate(body["components"])
        push!(rows, (
            "membership_profile_component",
            "component-" * lpad(string(index - 1), 8, '0'),
            row["artifact"]))
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _assurance_occurrences(document, artifact_id)
    body = _validate_assurance(document)["body"]
    rows = Any[
        ("membership_runtime", "membership-runtime", body["runtime_contract"]),
        ("candidate_admission_receipt", "candidate-admission",
         body["candidate_admission_receipt"]),
        ("target_validation", "target-validation", body["target_validation"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
    ]
    body["fusion_membership_assurance"] === nothing || push!(rows, (
        "fusion_membership_assurance", "fusion-membership-assurance",
        body["fusion_membership_assurance"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _membership_receipt_occurrences(document, artifact_id)
    body = _validate_membership_receipt(document)["body"]
    rows = Any[
        ("membership_runtime", "membership-runtime", body["runtime_contract"]),
        ("candidate_admission_receipt", "candidate-admission",
         body["candidate_admission_receipt"]),
        ("membership_assurance", "membership-assurance",
         body["membership_assurance"]),
    ]
    body["fusion_membership_receipt"] === nothing || push!(rows, (
        "fusion_membership_receipt", "fusion-membership-receipt",
        body["fusion_membership_receipt"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _membership_manifest_occurrences(document, artifact_id)
    body = _validate_membership_manifest(document)["body"]
    rows = Any[(
        "membership_runtime", "membership-runtime", body["runtime_contract"])]
    for row in body["memberships"]
        level = lowercase(String(row["level"]))
        push!(rows, (
            "category_membership_receipt",
            "category-membership-receipt-" * level, row["receipt"]))
    end
    for row in body["memberships"]
        level = lowercase(String(row["level"]))
        push!(rows, (
            "candidate_admission_receipt",
            "candidate-admission-receipt-" * level,
            row["candidate_admission_receipt"]))
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    occurrences = if schema == RUNTIME_SCHEMA
        _validate_runtime(document)
        document["runtime_id"] == artifact_id ||
            _reject("category-membership Runtime address changed")
        _runtime_occurrences(document, artifact_id)
    elseif schema == ASSURANCE_SCHEMA
        _validate_assurance(document)
        document["assurance_id"] == artifact_id ||
            _reject("category-membership assurance address changed")
        _assurance_occurrences(document, artifact_id)
    elseif schema == MEMBERSHIP_RECEIPT_SCHEMA
        _validate_membership_receipt(document)
        document["receipt_id"] == artifact_id ||
            _reject("category-membership receipt address changed")
        _membership_receipt_occurrences(document, artifact_id)
    elseif schema == MEMBERSHIP_MANIFEST_SCHEMA
        _validate_membership_manifest(document)
        document["manifest_id"] == artifact_id ||
            _reject("category-membership manifest address changed")
        _membership_manifest_occurrences(document, artifact_id)
    else
        _reject("artifact is outside the four category-membership profiles")
    end
    IR.canonical_stream_bytes(document) == raw ||
        _reject("category-membership parsed document changed exact bytes")
    document, occurrences
end

function _resolved_document(references, bytes_by_id, documents,
                            reference, expected_schema, label)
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
    elseif schema in L62._LAYER62_SCHEMAS
        try
            L62._resolved_document(
                references, bytes_by_id, documents, reference,
                expected_schema, label)
        catch error
            _reject(label * " failed predecessor validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _validate_resolved_runtime(document, references, bytes_by_id,
                                    documents,
                                    validated=Set{String}())
    _validate_runtime(document)
    runtime_id = String(document["runtime_id"])
    runtime_id in validated && return document
    body = document["body"]
    base = _resolved_document(
        references, bytes_by_id, documents,
        body["base_candidate_admission_runtime"], L62.RUNTIME_SCHEMA,
        "category-membership candidate-admission Runtime")
    L62._validate_resolved_runtime(base, references, bytes_by_id, documents)

    source_by_name = Dict{String,Tuple{Any,Vector{UInt8}}}()
    for row in body["components"]
        reference = row["artifact"]
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "category-membership source " * String(row["logical_name"]))
        catch error
            _reject("category-membership source failed exact resolution: " *
                    sprint(showerror, error))
        end
        source_by_name[String(row["logical_name"])] =
            (_copy_exact(reference), raw)
    end
    effective_name =
        "prototype/atlas_validator_component_effective_v21_candidate.json"
    effective_reference, effective_raw = source_by_name[effective_name]
    effective_reference == body["effective_component_registry"] ||
        _reject("category-membership effective reference changed")
    effective = L58._parse_source_json(
        effective_raw, "category-membership effective v21 registry")
    binding_payload = body["profile_component_binding"]["payload"]
    effective_binding = binding_payload["effective_registry"]
    get(effective, "schema", nothing) == effective_binding["schema"] &&
        get(effective, "registry_version", nothing) ==
            effective_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(effective)) ==
            effective_binding["semantic_sha256"] ||
        _reject("category-membership effective semantic binding changed")
    rows = get(effective, "scoped_component_implementations", nothing)
    rows isa AbstractVector ||
        _reject("effective v21 registry lacks scoped implementations")
    matches = [row for row in rows
               if get(row, "implementation_id", nothing) ==
                    binding_payload["implementation_id"]]
    length(matches) == 1 ||
        _reject("effective v21 does not select one membership component")
    implementation = only(matches)
    component = implementation["component"]
    implementation["component"] == binding_payload["component"] &&
        implementation["source_registry"] ==
            binding_payload["source_registry"] &&
        component["role"] == binding_payload["role"] &&
        binding_payload["scope"] in component["supported_scopes"] ||
        _reject("effective v21 membership component changed")
    source_binding = binding_payload["source_registry"]
    candidates = [raw for (name, (_reference, raw)) in source_by_name
                  if endswith(
                      name,
                      "atlas_validator_component_registry_v21_candidate.json")]
    length(candidates) == 1 ||
        _reject("category-membership source registry is absent or repeated")
    source = L58._parse_source_json(
        only(candidates), "category-membership v21 source registry")
    get(source, "schema", nothing) == source_binding["schema"] &&
        get(source, "registry_version", nothing) ==
            source_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(source)) ==
            source_binding["semantic_sha256"] ||
        _reject("category-membership source registry binding changed")
    push!(validated, runtime_id)
    document
end

function _validate_predecessor_admission(
        admission, references, bytes_by_id, documents,
        admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    admission_id = String(admission["receipt_id"])
    admission_id in admission_validated && return admission
    try
        L62._validate_resolved_admission_receipt(
            admission, references, bytes_by_id, documents,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
    catch error
        _reject("category-membership predecessor admission failed: " *
                sprint(showerror, error))
    end
    admission
end

function _membership_inputs(
        admission, references, bytes_by_id, documents,
        admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    _validate_predecessor_admission(
        admission, references, bytes_by_id, documents,
        admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    admission_body = admission["body"]
    target = _resolved_document(
        references, bytes_by_id, documents,
        admission_body["target_validation"], L58.CLAIM_VALIDATION_SCHEMA,
        "category-membership target validation")
    target_body = target["body"]
    target_body["level"] == admission_body["level"] &&
        target_body["route"] == admission_body["route"] ||
        _reject("category membership admission changed its native target")
    semantic = _resolved_document(
        references, bytes_by_id, documents, target_body["semantic_subject"],
        L37.SEMANTIC_SUBJECT_SCHEMA,
        "category-membership semantic subject")
    semantic_body = try
        L37._validate_semantic_subject(semantic)["body"]
    catch error
        _reject("category-membership semantic subject failed: " *
                sprint(showerror, error))
    end
    _resolved_document(
        references, bytes_by_id, documents,
        semantic_body["based_ring_identity"], L37.BASED_RING_IDENTITY_SCHEMA,
        "category-membership semantic based ring")
    identity = try
        L37._reconstruct_semantic_subject(semantic, documents)
    catch error
        _reject("category-membership SP2 reconstruction failed: " *
                sprint(showerror, error))
    end
    _validate_category_identity(identity, String(target_body["level"]))
    target, semantic, identity
end

function _expected_assurance_body(runtime, admission, target, semantic,
                                  identity, fusion)
    target_body = target["body"]
    admission_body = admission["body"]
    level = String(target_body["level"])
    _validate_category_identity(identity, level)
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    runtime["body"]["base_candidate_admission_runtime"] ==
        admission_body["runtime_contract"] ||
        _reject("membership Runtime differs from admission Runtime")
    admission_body["target_validation"] == _reference_for_document(
        target, "claim_validation_id", L58.CLAIM_VALIDATION_SCHEMA) &&
        target_body["semantic_subject"] == _reference_for_document(
            semantic, "semantic_subject_id", L37.SEMANTIC_SUBJECT_SCHEMA) ||
        _reject("membership assurance changed target or semantic subject")
    parent_reference = nothing
    parent_projection = "NOT_APPLICABLE_F"
    if level == "F"
        fusion === nothing ||
            _reject("F membership assurance received an F parent")
    else
        fusion === nothing &&
            _reject("R membership assurance lacks its F parent")
        fusion_body = _validate_assurance(fusion)["body"]
        fusion_body["level"] == "F" &&
            fusion_body["route"] == target_body["route"] &&
            fusion_body["target_validation"] ==
                target_body["fusion_claim_validation"] &&
            admission_body["fusion_admission_receipt"] ==
                fusion_body["candidate_admission_receipt"] &&
            fusion_body["runtime_contract"] == runtime_reference ||
            _reject("R membership assurance changed its F evidence parent")
        _same_identity(
            _expected_f_parent_identity(identity),
            fusion_body["category_identity"],
            "R membership assurance projected F parent")
        parent_reference = _reference_for_document(
            fusion, "assurance_id", ASSURANCE_SCHEMA)
        parent_projection = "PROVED_EXACT_F_PARENT"
    end
    Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _ASSURANCE_AUTHORITY,
        "route" => target_body["route"],
        "level" => level,
        "assurance_profile" => _ASSURANCE_PROFILES[level],
        "runtime_contract" => runtime_reference,
        "candidate_admission_receipt" => _reference_for_document(
            admission, "receipt_id", L62.ADMISSION_RECEIPT_SCHEMA),
        "target_validation" => _reference_for_document(
            target, "claim_validation_id", L58.CLAIM_VALIDATION_SCHEMA),
        "semantic_subject" => _reference_for_document(
            semantic, "semantic_subject_id", L37.SEMANTIC_SUBJECT_SCHEMA),
        "category_identity" => _copy_exact(identity),
        "identity_profile" => L37._SPINE_KEY_SCHEMA,
        "equivalence_ruleset" => _EQUIVALENCE_RULESETS[level],
        "fusion_membership_assurance" => parent_reference,
        "parent_projection" => parent_projection,
        "candidate_admission_freshly_resolved" => true,
        "semantic_identity_freshly_reconstructed" => true,
        "complete_identity_envelope_compared" => true,
        "category_algebra_recomputed" => false,
        "independent_c7_assurance_established" => false,
        "solution_family_exhaustion_computed" => false,
        "global_quotient_computed" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
end

function _validate_resolved_assurance(
        document, references, bytes_by_id, documents,
        active=Set{String}(), validated=Set{String}(),
        runtime_validated=Set{String}(),
        admission_active=Set{String}(), admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    _validate_assurance(document)
    assurance_id = String(document["assurance_id"])
    assurance_id in validated && return document
    assurance_id in active &&
        _reject("category-membership assurance graph contains a cycle")
    push!(active, assurance_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            RUNTIME_SCHEMA, "category-membership assurance Runtime")
        _validate_resolved_runtime(
            runtime, references, bytes_by_id, documents, runtime_validated)
        admission = _resolved_document(
            references, bytes_by_id, documents,
            body["candidate_admission_receipt"],
            L62.ADMISSION_RECEIPT_SCHEMA,
            "category-membership candidate admission")
        target, semantic, identity = _membership_inputs(
            admission, references, bytes_by_id, documents,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
        fusion = nothing
        if body["fusion_membership_assurance"] !== nothing
            fusion = _resolved_document(
                references, bytes_by_id, documents,
                body["fusion_membership_assurance"], ASSURANCE_SCHEMA,
                "category-membership F assurance")
            _validate_resolved_assurance(
                fusion, references, bytes_by_id, documents,
                active, validated, runtime_validated,
                admission_active, admission_validated,
                admission_assurance_active, admission_assurance_validated,
                native_active, native_validated)
        end
        _copy_exact(body) == _expected_assurance_body(
            runtime, admission, target, semantic, identity, fusion) ||
            _reject("category-membership assurance differs from exact joins")
        push!(validated, assurance_id)
    finally
        delete!(active, assurance_id)
    end
    document
end

function _expected_membership_receipt_body(
        runtime, admission, assurance, fusion)
    assurance_body = _validate_assurance(assurance)["body"]
    admission_body = L62._validate_admission_receipt(admission)["body"]
    level = String(assurance_body["level"])
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    assurance_body["runtime_contract"] == runtime_reference &&
        assurance_body["candidate_admission_receipt"] ==
            _reference_for_document(
                admission, "receipt_id", L62.ADMISSION_RECEIPT_SCHEMA) ||
        _reject("membership receipt changed its assurance target")
    parent_reference = nothing
    if level == "F"
        fusion === nothing ||
            _reject("F membership receipt received an F parent")
    else
        fusion === nothing && _reject("R membership receipt lacks its F parent")
        fusion_body = _validate_membership_receipt(fusion)["body"]
        fusion_body["level"] == "F" &&
            fusion_body["route"] == assurance_body["route"] &&
            fusion_body["candidate_admission_receipt"] ==
                admission_body["fusion_admission_receipt"] &&
            fusion_body["membership_assurance"] ==
                assurance_body["fusion_membership_assurance"] &&
            fusion_body["runtime_contract"] == runtime_reference ||
            _reject("R membership receipt changed its F parent")
        _same_identity(
            _expected_f_parent_identity(
                assurance_body["category_identity"]),
            fusion_body["category_identity"],
            "R membership receipt projected F parent")
        parent_reference = _reference_for_document(
            fusion, "receipt_id", MEMBERSHIP_RECEIPT_SCHEMA)
    end
    Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _MEMBERSHIP_RECEIPT_AUTHORITY,
        "route" => assurance_body["route"],
        "level" => level,
        "receipt_profile" => _MEMBERSHIP_RECEIPT_PROFILES[level],
        "runtime_contract" => runtime_reference,
        "candidate_admission_receipt" => _reference_for_document(
            admission, "receipt_id", L62.ADMISSION_RECEIPT_SCHEMA),
        "membership_assurance" => _reference_for_document(
            assurance, "assurance_id", ASSURANCE_SCHEMA),
        "category_identity" =>
            _copy_exact(assurance_body["category_identity"]),
        "equivalence_ruleset" => _EQUIVALENCE_RULESETS[level],
        "fusion_membership_receipt" => parent_reference,
        "decision" =>
            "CANDIDATE_CATEGORY_IDENTITY_MEMBERSHIP_ESTABLISHED_NOT_RELEASED",
        "presentation_candidate_admission_consumed" => true,
        "candidate_category_identity_membership_established" => true,
        "independent_c7_assurance_established" => false,
        "released_category_identity_membership_established" => false,
        "current_canon_membership_established" => false,
        "category_uniqueness_established" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
end

function _validate_resolved_membership_receipt(
        document, references, bytes_by_id, documents,
        active=Set{String}(), validated=Set{String}(),
        assurance_active=Set{String}(), assurance_validated=Set{String}(),
        runtime_validated=Set{String}(),
        admission_active=Set{String}(), admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    _validate_membership_receipt(document)
    receipt_id = String(document["receipt_id"])
    receipt_id in validated && return document
    receipt_id in active &&
        _reject("category-membership receipt graph contains a cycle")
    push!(active, receipt_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            RUNTIME_SCHEMA, "category-membership receipt Runtime")
        _validate_resolved_runtime(
            runtime, references, bytes_by_id, documents, runtime_validated)
        admission = _resolved_document(
            references, bytes_by_id, documents,
            body["candidate_admission_receipt"],
            L62.ADMISSION_RECEIPT_SCHEMA,
            "category-membership receipt admission")
        assurance = _resolved_document(
            references, bytes_by_id, documents, body["membership_assurance"],
            ASSURANCE_SCHEMA, "category-membership receipt assurance")
        fusion = nothing
        if body["fusion_membership_receipt"] !== nothing
            fusion = _resolved_document(
                references, bytes_by_id, documents,
                body["fusion_membership_receipt"], MEMBERSHIP_RECEIPT_SCHEMA,
                "category-membership F receipt")
            _validate_resolved_membership_receipt(
                fusion, references, bytes_by_id, documents,
                active, validated, assurance_active, assurance_validated,
                runtime_validated, admission_active, admission_validated,
                admission_assurance_active, admission_assurance_validated,
                native_active, native_validated)
        end
        _copy_exact(body) == _expected_membership_receipt_body(
            runtime, admission, assurance, fusion) ||
            _reject("category-membership receipt differs from exact joins")
        _validate_resolved_assurance(
            assurance, references, bytes_by_id, documents,
            assurance_active, assurance_validated, runtime_validated,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
        push!(validated, receipt_id)
    finally
        delete!(active, receipt_id)
    end
    document
end

function _membership_manifest_document(runtime, receipts)
    _validate_runtime(runtime)
    receipts isa AbstractVector && length(receipts) in (1, 2) ||
        _reject("category membership requires F or exact F/R receipts")
    for receipt in receipts
        _validate_membership_receipt(receipt)
    end
    levels = String[receipt["body"]["level"] for receipt in receipts]
    levels == (length(receipts) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("category-membership receipt levels are not F or F/R")
    route = String(receipts[1]["body"]["route"])
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    all(receipt -> receipt["body"]["route"] == route &&
                   receipt["body"]["runtime_contract"] == runtime_reference,
        receipts) ||
        _reject("category-membership manifest crossed route/runtime")
    if length(receipts) == 2
        receipts[2]["body"]["fusion_membership_receipt"] ==
            _reference_for_document(
                receipts[1], "receipt_id", MEMBERSHIP_RECEIPT_SCHEMA) ||
            _reject("category-membership manifest changed the F-to-R edge")
        _same_identity(
            _expected_f_parent_identity(
                receipts[2]["body"]["category_identity"]),
            receipts[1]["body"]["category_identity"],
            "category-membership manifest projected F parent")
    end
    memberships = Any[Dict{String,Any}(
        "level" => receipt["body"]["level"],
        "receipt" => _reference_for_document(
            receipt, "receipt_id", MEMBERSHIP_RECEIPT_SCHEMA),
        "candidate_admission_receipt" =>
            _copy_exact(receipt["body"]["candidate_admission_receipt"]),
        "category_identity" =>
            _copy_exact(receipt["body"]["category_identity"]),
    ) for receipt in receipts]
    edges = length(receipts) == 1 ? Any[] : Any[Dict{String,Any}(
        "schema" => "scientific-cr1-category-membership-edge@v1",
        "role" => "fusion-category-membership-parent",
        "dependency_receipt" => _copy_exact(memberships[1]["receipt"]),
        "dependent_receipt" => _copy_exact(memberships[2]["receipt"]),
    )]
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _MEMBERSHIP_MANIFEST_AUTHORITY,
        "route" => route,
        "membership_scope" => length(receipts) == 1 ?
            "fusion-category-identity-membership" :
            "braided-category-identity-membership-with-fusion-parent",
        "runtime_contract" => runtime_reference,
        "memberships" => memberships,
        "root_receipt" => _copy_exact(memberships[end]["receipt"]),
        "membership_count" => length(memberships),
        "membership_edge_index" => edges,
        "membership_accounting_sha256" =>
            _sha256(IR.canonical_stream_bytes(memberships)),
        "dependency_accounting_sha256" =>
            _sha256(IR.canonical_stream_bytes(edges)),
        "candidate_category_identity_membership_complete" => true,
        "independent_c7_assurance_established" => false,
        "solution_family_exhaustion_computed" => false,
        "global_quotient_computed" => false,
        "released_category_canon_established" => false,
        "current_view_established" => false,
        "category_uniqueness_established" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    document = Dict{String,Any}(
        "schema" => MEMBERSHIP_MANIFEST_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "manifest_id" => _document_id(
            _MEMBERSHIP_MANIFEST_PREFIX, _MEMBERSHIP_MANIFEST_TAG, body),
        "body" => body,
    )
    _validate_membership_manifest(document)
end

function _validate_resolved_membership_manifest(
        document, references, bytes_by_id, documents,
        receipt_active=Set{String}(), receipt_validated=Set{String}(),
        assurance_active=Set{String}(), assurance_validated=Set{String}(),
        runtime_validated=Set{String}(),
        admission_active=Set{String}(), admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    _validate_membership_manifest(document)
    body = document["body"]
    runtime = _resolved_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        RUNTIME_SCHEMA, "category-membership manifest Runtime")
    _validate_resolved_runtime(
        runtime, references, bytes_by_id, documents, runtime_validated)
    receipts = Any[_resolved_document(
        references, bytes_by_id, documents, row["receipt"],
        MEMBERSHIP_RECEIPT_SCHEMA,
        "category-membership manifest " * String(row["level"]) * " receipt")
        for row in body["memberships"]]
    _copy_exact(document) == _membership_manifest_document(runtime, receipts) ||
        _reject("category-membership manifest differs from exact joins")
    _validate_resolved_membership_receipt(
        receipts[end], references, bytes_by_id, documents,
        receipt_active, receipt_validated,
        assurance_active, assurance_validated, runtime_validated,
        admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    document
end

function _validate_new_joins(references, bytes_by_id, documents)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in _NEW_SCHEMAS]
    runtimes = [document for document in new_documents
                if document["schema"] == RUNTIME_SCHEMA]
    assurances = [document for document in new_documents
                  if document["schema"] == ASSURANCE_SCHEMA]
    receipts = [document for document in new_documents
                if document["schema"] == MEMBERSHIP_RECEIPT_SCHEMA]
    manifests = [document for document in new_documents
                 if document["schema"] == MEMBERSHIP_MANIFEST_SCHEMA]
    length(runtimes) == 1 && length(assurances) == 4 &&
        length(receipts) == 4 && length(manifests) == 4 ||
        _reject("layer-66 changed its Runtime/assurance/receipt/manifest surface")
    runtime = only(runtimes)
    runtime_validated = Set{String}()
    _validate_resolved_runtime(
        runtime, references, bytes_by_id, documents, runtime_validated)
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)

    assurance_by_key = Dict{Tuple{String,String},Any}()
    receipt_by_key = Dict{Tuple{String,String},Any}()
    manifest_by_key = Dict{Tuple{String,Int},Any}()
    for assurance in assurances
        body = assurance["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(assurance_by_key, key) &&
            _reject("layer-66 repeats a category-membership assurance")
        assurance_by_key[key] = assurance
    end
    for receipt in receipts
        body = receipt["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(receipt_by_key, key) &&
            _reject("layer-66 repeats a category-membership receipt")
        receipt_by_key[key] = receipt
    end
    for manifest in manifests
        body = manifest["body"]
        key = (String(body["route"]), Int(body["membership_count"]))
        haskey(manifest_by_key, key) &&
            _reject("layer-66 repeats a category-membership manifest scope")
        manifest_by_key[key] = manifest
    end
    expected_route_levels = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    expected_manifests = Set((
        ("scalar_category", 1), ("scalar_category", 2),
        ("a1_symmetry", 1), ("a1_symmetry", 2)))
    Set(keys(assurance_by_key)) == expected_route_levels &&
        Set(keys(receipt_by_key)) == expected_route_levels &&
        Set(keys(manifest_by_key)) == expected_manifests ||
        _reject("layer-66 changed its complete route/level membership surface")

    receipt_active = Set{String}()
    receipt_validated = Set{String}()
    assurance_active = Set{String}()
    assurance_validated = Set{String}()
    admission_active = Set{String}()
    admission_validated = Set{String}()
    admission_assurance_active = Set{String}()
    admission_assurance_validated = Set{String}()
    native_active = Set{String}()
    native_validated = Set{String}()
    for route in ("scalar_category", "a1_symmetry")
        fusion_assurance = assurance_by_key[(route, "F")]
        braided_assurance = assurance_by_key[(route, "R")]
        fusion_receipt = receipt_by_key[(route, "F")]
        braided_receipt = receipt_by_key[(route, "R")]
        for (assurance, receipt) in (
                (fusion_assurance, fusion_receipt),
                (braided_assurance, braided_receipt))
            receipt["body"]["runtime_contract"] == runtime_reference &&
                receipt["body"]["membership_assurance"] ==
                    _reference_for_document(
                        assurance, "assurance_id", ASSURANCE_SCHEMA) ||
                _reject("membership receipt selected another Runtime/assurance")
        end
        braided_assurance["body"]["fusion_membership_assurance"] ==
            _reference_for_document(
                fusion_assurance, "assurance_id", ASSURANCE_SCHEMA) &&
            braided_receipt["body"]["fusion_membership_receipt"] ==
                _reference_for_document(
                    fusion_receipt, "receipt_id", MEMBERSHIP_RECEIPT_SCHEMA) ||
            _reject("layer-66 changed an F-to-R membership edge")
        _same_identity(
            _expected_f_parent_identity(
                braided_receipt["body"]["category_identity"]),
            fusion_receipt["body"]["category_identity"],
            "layer-66 route R-to-F identity projection")
        _validate_resolved_membership_manifest(
            manifest_by_key[(route, 1)], references, bytes_by_id, documents,
            receipt_active, receipt_validated,
            assurance_active, assurance_validated, runtime_validated,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
        _validate_resolved_membership_manifest(
            manifest_by_key[(route, 2)], references, bytes_by_id, documents,
            receipt_active, receipt_validated,
            assurance_active, assurance_validated, runtime_validated,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
    end
    length(receipt_validated) == 4 && length(assurance_validated) == 4 &&
        length(admission_validated) == 4 ||
        _reject("layer-66 failed complete receipt/assurance/admission consumption")
    nothing
end

function _edge_key(occurrence::IR.DependencyOccurrence)
    (
        occurrence.dependent_artifact_id,
        occurrence.occurrence,
        occurrence.role,
        occurrence.dependency_artifact_id,
    )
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
    "terminal_profile_registry", "layer66_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles",
    "excluded_terminal_profiles", "layer_artifact_ids",
    "layer_dependency_occurrences", "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated", "fixed62_replay_consumed",
    "membership4_identity_validation_replayed",
    "membership4_typed_occurrence_extraction_replayed",
    "membership_runtime_source_bindings_replayed",
    "membership_assurance_joins_replayed",
    "membership_receipt_joins_replayed",
    "membership_manifest_joins_replayed",
    "candidate_admission_receipts_consumed",
    "candidate_category_identity_membership_replayed",
    "sp2_identity_reconstruction_replayed",
    "r_to_f_identity_projection_replayed",
    "independent_layer66_implementation",
    "independent_layer66_execution_observed", "category_algebra_recomputed",
    "independent_c7_assurance_established",
    "solution_family_exhaustion_computed", "global_quotient_computed",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established",
    "complete_terminal_profile_replay", "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "release_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)

"""Build a content-addressed, no-authority receipt for one layer-66 replay."""
function layer66_receipt(result::Layer66ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_66_profile_subset_replay_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer66_profile_registry_id" => LAYER66_PROFILE_REGISTRY_ID,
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
        "fixed62_replay_consumed" => true,
        "membership4_identity_validation_replayed" => true,
        "membership4_typed_occurrence_extraction_replayed" => true,
        "membership_runtime_source_bindings_replayed" => true,
        "membership_assurance_joins_replayed" => true,
        "membership_receipt_joins_replayed" => true,
        "membership_manifest_joins_replayed" => true,
        "candidate_admission_receipts_consumed" => true,
        "candidate_category_identity_membership_replayed" =>
            result.candidate_category_identity_membership_replayed,
        "sp2_identity_reconstruction_replayed" =>
            result.sp2_identity_reconstruction_replayed,
        "r_to_f_identity_projection_replayed" =>
            result.r_to_f_identity_projection_replayed,
        "independent_layer66_implementation" => true,
        "independent_layer66_execution_observed" => true,
        "category_algebra_recomputed" => result.category_algebra_recomputed,
        "independent_c7_assurance_established" => false,
        "solution_family_exhaustion_computed" => false,
        "global_quotient_computed" => false,
        "category_uniqueness_established" =>
            result.category_uniqueness_established,
        "released_category_identity_membership_established" => false,
        "current_canon_membership_established" => false,
        "complete_terminal_profile_replay" =>
            result.complete_terminal_profile_replay,
        "independent_full_release_closure" =>
            result.independent_full_release_closure,
        "complete_authority_acceptance_closure" => false,
        "complete_execution_influence_closure" => false,
        "exact_source_byte_closure" => false,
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
    validate_layer66_receipt(document)
end

function validate_layer66_receipt(document)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-66 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-66 receipt header changed")
    body = _require_keys(
        object["body"], _RECEIPT_BODY_FIELDS, "layer-66 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-66 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_66_profile_subset_replay_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer66_profile_registry_id"] == LAYER66_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 66 &&
        body["excluded_terminal_profile_count"] == 19 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 973 &&
        body["layer_occurrence_count"] == 2552 ||
        _reject("layer-66 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER66_SCHEMAS)) ||
        _reject("layer-66 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 19 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER66_SCHEMAS)) ||
        _reject("layer-66 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 973 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-66 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 2552 ||
        _reject("layer-66 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-66 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-66 receipt occurrences are not a canonical set")
    for field in (
            "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
            "fixed62_replay_consumed",
            "membership4_identity_validation_replayed",
            "membership4_typed_occurrence_extraction_replayed",
            "membership_runtime_source_bindings_replayed",
            "membership_assurance_joins_replayed",
            "membership_receipt_joins_replayed",
            "membership_manifest_joins_replayed",
            "candidate_admission_receipts_consumed",
            "candidate_category_identity_membership_replayed",
            "sp2_identity_reconstruction_replayed",
            "r_to_f_identity_projection_replayed",
            "independent_layer66_implementation",
            "independent_layer66_execution_observed")
        body[field] === true ||
            _reject("layer-66 receipt omitted positive scoped evidence")
    end
    for field in (
            "category_algebra_recomputed",
            "independent_c7_assurance_established",
            "solution_family_exhaustion_computed", "global_quotient_computed",
            "category_uniqueness_established",
            "released_category_identity_membership_established",
            "current_canon_membership_established",
            "complete_terminal_profile_replay", "independent_full_release_closure",
            "complete_authority_acceptance_closure",
            "complete_execution_influence_closure", "exact_source_byte_closure",
            "complete_artifact_occurrence_release_closure",
            "portable_package_complete", "out_of_package_trust_selected",
            "fresh_release_replay_complete", "scientific_authority",
            "category_identity_authority", "equivalence_authority",
            "admission_authority", "current_view_authority",
            "released_authority", "release_authority", "writer_authority",
            "product_authority", "external_union_authority",
            "genesis_authority")
        body[field] === false ||
            _reject("layer-66 receipt crossed its scientific or authority boundary")
    end
    object
end

"""Replay the first 66 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer66(
        archive_directory::AbstractString,
        manifest_id::AbstractString=TERMINAL_MANIFEST_ID)
    predecessor = try
        L62.replay_terminal_layer62(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-62 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 62 ||
        _reject("layer-62 predecessor profile scope changed")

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
        _reject("layer-62 predecessor selected another terminal root")
    registry = validate_layer66_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(registry)
    layer_profiles = sort(collect(_LAYER66_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER66_SCHEMAS)))

    documents = Dict{String,Any}()
    extracted_new = IR.DependencyOccurrence[]
    new_artifact_ids = String[]
    for artifact_id in sort(collect(keys(references)))
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        schema in _NEW_SCHEMAS || continue
        push!(new_artifact_ids, artifact_id)
        raw = bytes_by_id[artifact_id]
        document = try
            IR.parse_exact_json_bytes(raw)
        catch error
            _reject("category-membership artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated_document, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        try
            IR._validate_embedded_reference_bindings(
                validated_document, references)
        catch error
            _reject("category-membership embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated_document
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("membership profile emitted an occurrence for another artifact")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("membership profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("membership profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("membership profile emitted an unregistered dependency role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("membership occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("membership occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_new_joins(references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-66 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER66_SCHEMAS || continue
        push!(declared, IR.DependencyOccurrence(
            dependent, String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"])))
    end
    extracted == declared ||
        _reject("terminal manifest differs from layer-66 extracted occurrences")
    length(new_artifact_ids) == 13 && length(extracted_new) == 340 ||
        _reject("four membership profiles changed their artifact/occurrence surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER66_SCHEMAS])
    length(layer_profiles) == 66 && length(excluded_profiles) == 19 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-66 terminal profile/artifact projection changed")

    Layer66ReplayResult(
        manifest_id, registry_id, 66, length(registry["body"]["profiles"]) - 66,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        true, true, true, false, false, false, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer66Replay
