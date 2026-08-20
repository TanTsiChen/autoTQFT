"""Independent 58-to-62 profile replay for the scalar/A1 release graph.

This additive reader leaves the historical layer-58 replay unchanged. It
recompiles the four candidate-admission descriptors, validates every archived
Runtime, assurance, and receipt instance, and reconstructs the exact F/R
parent and native-claim joins. The terminal graph contains no physical
candidate-admission-manifest instance; that absence is explicit rather than
being treated as a vacuous manifest replay.

The layer establishes only exact presentation-level candidate admission. It
does not establish category identity, equivalence, current-view membership,
released admission, release, writer, product, external-union, or genesis
authority, and it runs no new category algebra.
"""
module ScalarA1ReleaseIndependentLayer62Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer58Replay.jl"))
using .ScalarA1ReleaseIndependentLayer58Replay

const L58 = ScalarA1ReleaseIndependentLayer58Replay
const L49 = L58.L49
const L37 = L58.L37
const IR = L58.IR
const CI = L58.CI

export Layer62ReplayRejected, Layer62ReplayResult,
       validate_layer62_registry, replay_terminal_layer62,
       layer62_receipt, validate_layer62_receipt,
       LAYER62_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L58.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L58.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L58.TERMINAL_ROOT_ID
const LAYER58_PROFILE_REGISTRY_ID = L58.LAYER58_PROFILE_REGISTRY_ID
const LAYER62_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "c98e713676c8f9722bc59b2fbe81e50f1b181baa79b8ac0d0d6a04fb0ea7c310"

const ASSURANCE_SCHEMA =
    "scientific-cr1-candidate-admission-assurance@v1-candidate"
const ADMISSION_RECEIPT_SCHEMA =
    "scientific-cr1-candidate-admission-receipt@v1-candidate"
const ADMISSION_MANIFEST_SCHEMA =
    "scientific-cr1-candidate-admission-manifest@v1-candidate"
const RUNTIME_SCHEMA =
    "atlas-native-claim-candidate-admission-runtime@v1-candidate"

const _NEW_SCHEMAS = Set((
    ASSURANCE_SCHEMA, ADMISSION_RECEIPT_SCHEMA,
    ADMISSION_MANIFEST_SCHEMA, RUNTIME_SCHEMA,
))
const _LAYER62_SCHEMAS = union(copy(L58._LAYER58_SCHEMAS), _NEW_SCHEMAS)

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer62-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer62-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer62-replay-sha256-"

const _RUNTIME_PREFIX = "atlas-candidate-admission-runtime-sha256-"
const _RUNTIME_TAG = "autotqft-atlas-candidate-admission-runtime@v1"
const _ASSURANCE_PREFIX = "cr1-candidate-admission-assurance-sha256-"
const _ASSURANCE_TAG = "autotqft-cr1-candidate-admission-assurance@v1"
const _ADMISSION_RECEIPT_PREFIX =
    "cr1-candidate-admission-receipt-sha256-"
const _ADMISSION_RECEIPT_TAG =
    "autotqft-cr1-candidate-admission-receipt@v1"
const _ADMISSION_MANIFEST_PREFIX =
    "cr1-candidate-admission-manifest-sha256-"
const _ADMISSION_MANIFEST_TAG =
    "autotqft-cr1-candidate-admission-manifest@v1"

const _RUNTIME_AUTHORITY =
    "source_bound_candidate_admission_no_release_no_writer"
const _ASSURANCE_AUTHORITY =
    "resolved_native_claim_admission_assurance_no_category_algebra"
const _ADMISSION_RECEIPT_AUTHORITY =
    "presentation_candidate_admission_not_released"
const _ADMISSION_MANIFEST_AUTHORITY =
    "closed_presentation_candidate_admission_not_current_view"

const _NO_AUTHORITY_FIELDS = L58._NO_AUTHORITY_FIELDS
const _SOURCE_PROFILES = L58._SOURCE_PROFILES
const _ASSURANCE_PROFILES = Dict(
    "F" => "fusion-presentation-candidate-admission-assurance@candidate-v1",
    "R" => "braided-presentation-candidate-admission-assurance@candidate-v1",
)
const _ADMISSION_RECEIPT_PROFILES = Dict(
    "F" => "fusion-presentation-candidate-admission@candidate-v1",
    "R" => "braided-presentation-candidate-admission@candidate-v1",
)

struct Layer62ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer62ReplayRejected) =
    print(io, error.message)

struct Layer62ReplayResult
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
    terminal_admission_manifest_instance_count::Int
    presentation_candidate_admission_replayed::Bool
    candidate_admission_manifest_instance_replayed::Bool
    category_algebra_recomputed::Bool
    complete_terminal_profile_replay::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer62ReplayRejected(String(message)))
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
    L58._artifact_reference(
        artifact_id, artifact_schema, raw; media_type=media_type)
end

function _require_reference(reference, expected, label;
                            media_type="application/json")
    L58._require_reference(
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
        "fixed-candidate-admission-occurrences@v1")
end

function _new_descriptors()
    Dict{String,Any}(
        ASSURANCE_SCHEMA => _descriptor(
            ASSURANCE_SCHEMA,
            "candidate-admission-assurance-content-address@v1", (
                ("admission_runtime", (RUNTIME_SCHEMA,)),
                ("fusion_admission_assurance", (ASSURANCE_SCHEMA,)),
                ("target_validation", (L58.CLAIM_VALIDATION_SCHEMA,)),
            )),
        ADMISSION_RECEIPT_SCHEMA => _descriptor(
            ADMISSION_RECEIPT_SCHEMA,
            "candidate-admission-receipt-content-address@v1", (
                ("admission_assurance", (ASSURANCE_SCHEMA,)),
                ("admission_runtime", (RUNTIME_SCHEMA,)),
                ("fusion_admission_receipt", (ADMISSION_RECEIPT_SCHEMA,)),
                ("target_validation", (L58.CLAIM_VALIDATION_SCHEMA,)),
            )),
        ADMISSION_MANIFEST_SCHEMA => _descriptor(
            ADMISSION_MANIFEST_SCHEMA,
            "candidate-admission-manifest-content-address@v1", (
                ("admission_runtime", (RUNTIME_SCHEMA,)),
                ("candidate_admission_receipt", (
                    ADMISSION_RECEIPT_SCHEMA,)),
                ("candidate_admission_target", (
                    L58.CLAIM_VALIDATION_SCHEMA,)),
            )),
        RUNTIME_SCHEMA => _descriptor(
            RUNTIME_SCHEMA,
            "candidate-admission-runtime-content-address@v1", (
                ("admission_profile_component", _SOURCE_PROFILES),
                ("base_native_runtime", (L58.RUNTIME_SCHEMA,)),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
            )),
    )
end

function _layer58_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L58._LAYER58_SCHEMAS]
    projected["registry_id"] = LAYER58_PROFILE_REGISTRY_ID
    L58.validate_layer58_registry(projected)
end

function validate_layer62_registry(registry;
                                   allow_terminal_superset::Bool=true)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(registry["registry_id"])
    if registry_id == LAYER62_PROFILE_REGISTRY_ID
        nothing
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        nothing
    else
        _reject("layer-62 replay received an unbound registry")
    end
    _layer58_projection(registry)
    descriptors = IR._descriptor_map(registry)
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("candidate-admission descriptor changed for " * schema)
    end
    if registry_id == LAYER62_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER62_SCHEMAS ||
            _reject("native layer-62 registry has an extra profile")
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

function _validate_profile_component(identity)
    try
        CI.validate_identity(
            identity;
            expected_domain=
                "autotqft.validator-component@atlas-effective-candidate-v20",
            expected_namespace="VC")
    catch error
        _reject("candidate-admission component identity is invalid: " *
                sprint(showerror, error))
    end
    payload = _require_keys(identity["payload"], (
        "schema", "effective_registry", "source_registry", "role", "scope",
        "implementation_id", "component", "released_authority",
        "product_authority"), "candidate-admission component")
    role = "atlas_profile_registry_validator"
    scope = "closed_artifact_scalar_a1_candidate_admission"
    payload["schema"] == "atlas-effective-validator-component-body@v3" &&
        payload["role"] == role && payload["scope"] == scope &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("candidate-admission component changed scope or authority")
    implementation = payload["implementation_id"]
    implementation isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(implementation)) ||
        _reject("candidate-admission implementation ID is invalid")
    component = _require_dict(
        payload["component"], "candidate-admission component implementation")
    get(component, "role", nothing) == role &&
        get(component, "unsupported_scope_semantics", nothing) ==
            "fail_closed" &&
        scope in get(component, "supported_scopes", Any[]) ||
        _reject("candidate-admission implementation changed scope")
    identity
end

const _RUNTIME_FIELDS = (
    "activation", "authority", "base_native_runtime_contract",
    "effective_component_registry", "profile_registry",
    "profile_component_binding", "components", "exact_source_bytes_required",
    "caller_selected_callbacks", "category_algebra_recomputed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "current_view_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_runtime(document)
    body = _content_body(
        document, RUNTIME_SCHEMA, "runtime_id", _RUNTIME_PREFIX, _RUNTIME_TAG,
        _RUNTIME_FIELDS, _RUNTIME_AUTHORITY)
    body["profile_registry"] == Dict{String,Any}(
        "schema" => IR.PROFILE_REGISTRY_SCHEMA,
        "registry_id" => LAYER62_PROFILE_REGISTRY_ID) &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["category_algebra_recomputed"] === false ||
        _reject("candidate-admission Runtime crossed its fixed boundary")
    _require_reference(
        body["base_native_runtime_contract"], L58.RUNTIME_SCHEMA,
        "candidate-admission native Runtime")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "candidate-admission effective registry")
    binding = _validate_profile_component(body["profile_component_binding"])
    rows = body["components"]
    rows isa AbstractVector && length(rows) == 281 ||
        _reject("candidate-admission Runtime changed its source universe")
    names = String[]
    references = Dict{String,Any}()
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "candidate-admission Runtime component")
        item["logical_name"] isa AbstractString ||
            _reject("candidate-admission component name is invalid")
        logical_name = String(item["logical_name"])
        push!(names, logical_name)
        schema, media = L49._component_schema(logical_name)
        reference = _require_reference(
            item["artifact"], schema, "candidate-admission Runtime component";
            media_type=media)
        expected_id = "cr1-runtime-component-sha256-" * _sha256(
            IR.canonical_stream_bytes(Any[
                "autotqft-cr1-runtime-component@v1", logical_name,
                reference["sha256"],
            ]))
        reference["artifact_id"] == expected_id ||
            _reject("candidate-admission component address changed")
        references[logical_name] = reference
    end
    names == sort(unique(names)) ||
        _reject("candidate-admission source list is not canonical and unique")
    effective_name =
        "prototype/atlas_validator_component_effective_v20_candidate.json"
    get(references, effective_name, nothing) ==
        body["effective_component_registry"] ||
        _reject("candidate-admission effective registry is outside its sources")
    dependencies = binding["payload"]["component"]["dependency_paths"]
    dependencies isa AbstractVector &&
        all(path -> path isa AbstractString &&
                    haskey(references, String(path)), dependencies) ||
        _reject("candidate-admission Runtime omits a component dependency")
    document
end

const _ASSURANCE_FIELDS = (
    "activation", "authority", "route", "level", "assurance_profile",
    "runtime_contract", "target_validation", "primary_claim",
    "semantic_subject", "c6_assurance", "native_n_support",
    "native_equivalence_context", "fusion_admission_assurance",
    "asserted_proposition", "target_validation_freshly_resolved",
    "candidate_admission_prerequisites_complete", "admission_decision_emitted",
    "category_algebra_recomputed", "solution_family_exhaustion_computed",
    "global_quotient_computed", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_assurance(document)
    body = _content_body(
        document, ASSURANCE_SCHEMA, "assurance_id", _ASSURANCE_PREFIX,
        _ASSURANCE_TAG, _ASSURANCE_FIELDS, _ASSURANCE_AUTHORITY)
    level = get(body, "level", nothing)
    level in ("F", "R") ||
        _reject("candidate-admission assurance has an invalid level")
    proposition = level == "F" ?
        "fusion_category" : "braided_fusion_category"
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["assurance_profile"] == _ASSURANCE_PROFILES[level] &&
        body["asserted_proposition"] == proposition &&
        body["target_validation_freshly_resolved"] === true &&
        body["candidate_admission_prerequisites_complete"] === true &&
        body["admission_decision_emitted"] === false &&
        body["category_algebra_recomputed"] === false &&
        body["solution_family_exhaustion_computed"] === false &&
        body["global_quotient_computed"] === false ||
        _reject("candidate-admission assurance crossed its boundary")
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("target_validation", L58.CLAIM_VALIDATION_SCHEMA),
            ("primary_claim", L37.CLAIM_SCHEMA),
            ("semantic_subject", L37.SEMANTIC_SUBJECT_SCHEMA),
            ("c6_assurance", L49.ASSURANCE_SCHEMA),
            ("native_n_support", L58.N_SUPPORT_SCHEMA),
            ("native_equivalence_context", L58.CONTEXT_SUPPORT_SCHEMA))
        _require_reference(body[field], schema,
                           "candidate-admission assurance " * field)
    end
    if level == "F"
        body["fusion_admission_assurance"] === nothing ||
            _reject("F candidate-admission assurance acquired an F parent")
    else
        _require_reference(
            body["fusion_admission_assurance"], ASSURANCE_SCHEMA,
            "R candidate-admission assurance F parent")
    end
    document
end

const _ADMISSION_RECEIPT_FIELDS = (
    "activation", "authority", "route", "level", "receipt_profile",
    "runtime_contract", "target_validation", "admission_assurance",
    "fusion_admission_receipt", "decision",
    "candidate_admission_established", "released_admission_established",
    "presentation_level_only", "category_canon_membership_established",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "current_view_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_admission_receipt(document)
    body = _content_body(
        document, ADMISSION_RECEIPT_SCHEMA, "receipt_id",
        _ADMISSION_RECEIPT_PREFIX, _ADMISSION_RECEIPT_TAG,
        _ADMISSION_RECEIPT_FIELDS, _ADMISSION_RECEIPT_AUTHORITY)
    level = get(body, "level", nothing)
    level in ("F", "R") ||
        _reject("candidate-admission receipt has an invalid level")
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["receipt_profile"] == _ADMISSION_RECEIPT_PROFILES[level] &&
        body["decision"] == "CANDIDATE_VALIDATED_NOT_RELEASED" &&
        body["candidate_admission_established"] === true &&
        body["released_admission_established"] === false &&
        body["presentation_level_only"] === true &&
        body["category_canon_membership_established"] === false ||
        _reject("candidate-admission receipt crossed its boundary")
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("target_validation", L58.CLAIM_VALIDATION_SCHEMA),
            ("admission_assurance", ASSURANCE_SCHEMA))
        _require_reference(body[field], schema,
                           "candidate-admission receipt " * field)
    end
    if level == "F"
        body["fusion_admission_receipt"] === nothing ||
            _reject("F candidate-admission receipt acquired an F parent")
    else
        _require_reference(
            body["fusion_admission_receipt"], ADMISSION_RECEIPT_SCHEMA,
            "R candidate-admission receipt F parent")
    end
    document
end

const _ADMISSION_MANIFEST_FIELDS = (
    "activation", "authority", "route", "candidate_scope",
    "runtime_contract", "admissions", "root_receipt", "receipt_count",
    "admission_edge_index", "receipt_accounting_sha256",
    "dependency_accounting_sha256", "candidate_admission_complete",
    "released_admission_established", "current_view_established",
    "category_canon_membership_established", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_admission_manifest(document)
    body = _content_body(
        document, ADMISSION_MANIFEST_SCHEMA, "manifest_id",
        _ADMISSION_MANIFEST_PREFIX, _ADMISSION_MANIFEST_TAG,
        _ADMISSION_MANIFEST_FIELDS, _ADMISSION_MANIFEST_AUTHORITY)
    admissions = body["admissions"]
    admissions isa AbstractVector && length(admissions) in (1, 2) ||
        _reject("candidate-admission manifest has invalid cardinality")
    levels = String[]
    for row in admissions
        item = _require_keys(
            row, ("level", "receipt", "target_validation"),
            "candidate-admission manifest row")
        level = String(item["level"])
        level in ("F", "R") ||
            _reject("candidate-admission manifest row has invalid level")
        push!(levels, level)
        _require_reference(
            item["receipt"], ADMISSION_RECEIPT_SCHEMA,
            "candidate-admission manifest receipt")
        _require_reference(
            item["target_validation"], L58.CLAIM_VALIDATION_SCHEMA,
            "candidate-admission manifest target")
    end
    levels == (length(admissions) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("candidate-admission manifest changed F/R ordering")
    scope = length(admissions) == 1 ?
        "fusion-presentation" : "braided-presentation-with-fusion-parent"
    edges = length(admissions) == 1 ? Any[] : Any[Dict{String,Any}(
        "schema" => "scientific-cr1-candidate-admission-edge@v1",
        "role" => "fusion-admission-parent",
        "dependency_receipt" => _copy_exact(admissions[1]["receipt"]),
        "dependent_receipt" => _copy_exact(admissions[2]["receipt"]),
    )]
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["candidate_scope"] == scope &&
        body["root_receipt"] == admissions[end]["receipt"] &&
        body["receipt_count"] == length(admissions) &&
        body["admission_edge_index"] == edges &&
        body["receipt_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(admissions)) &&
        body["dependency_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(edges)) &&
        body["candidate_admission_complete"] === true &&
        body["released_admission_established"] === false &&
        body["current_view_established"] === false &&
        body["category_canon_membership_established"] === false ||
        _reject("candidate-admission manifest accounting changed")
    _require_reference(
        body["runtime_contract"], RUNTIME_SCHEMA,
        "candidate-admission manifest Runtime")
    _require_reference(
        body["root_receipt"], ADMISSION_RECEIPT_SCHEMA,
        "candidate-admission manifest root")
    document
end

function _runtime_occurrences(document, artifact_id)
    body = _validate_runtime(document)["body"]
    rows = Any[
        ("base_native_runtime", "base-native-runtime",
         body["base_native_runtime_contract"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    for (index, row) in enumerate(body["components"])
        push!(rows, (
            "admission_profile_component",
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
        ("admission_runtime", "admission-runtime", body["runtime_contract"]),
        ("target_validation", "target-validation", body["target_validation"]),
    ]
    body["fusion_admission_assurance"] === nothing || push!(rows, (
        "fusion_admission_assurance", "fusion-admission-assurance",
        body["fusion_admission_assurance"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _admission_receipt_occurrences(document, artifact_id)
    body = _validate_admission_receipt(document)["body"]
    rows = Any[
        ("admission_runtime", "admission-runtime", body["runtime_contract"]),
        ("target_validation", "target-validation", body["target_validation"]),
        ("admission_assurance", "admission-assurance",
         body["admission_assurance"]),
    ]
    body["fusion_admission_receipt"] === nothing || push!(rows, (
        "fusion_admission_receipt", "fusion-admission-receipt",
        body["fusion_admission_receipt"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _admission_manifest_occurrences(document, artifact_id)
    body = _validate_admission_manifest(document)["body"]
    rows = Any[(
        "admission_runtime", "admission-runtime", body["runtime_contract"])]
    for row in body["admissions"]
        level = lowercase(String(row["level"]))
        push!(rows, (
            "candidate_admission_receipt",
            "candidate-admission-receipt-" * level, row["receipt"]))
        push!(rows, (
            "candidate_admission_target",
            "candidate-admission-target-" * level,
            row["target_validation"]))
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    occurrences = if schema == RUNTIME_SCHEMA
        _validate_runtime(document)
        document["runtime_id"] == artifact_id ||
            _reject("candidate-admission Runtime address changed")
        _runtime_occurrences(document, artifact_id)
    elseif schema == ASSURANCE_SCHEMA
        _validate_assurance(document)
        document["assurance_id"] == artifact_id ||
            _reject("candidate-admission assurance address changed")
        _assurance_occurrences(document, artifact_id)
    elseif schema == ADMISSION_RECEIPT_SCHEMA
        _validate_admission_receipt(document)
        document["receipt_id"] == artifact_id ||
            _reject("candidate-admission receipt address changed")
        _admission_receipt_occurrences(document, artifact_id)
    elseif schema == ADMISSION_MANIFEST_SCHEMA
        _validate_admission_manifest(document)
        document["manifest_id"] == artifact_id ||
            _reject("candidate-admission manifest address changed")
        _admission_manifest_occurrences(document, artifact_id)
    else
        _reject("artifact is outside the four candidate-admission profiles")
    end
    IR.canonical_stream_bytes(document) == raw ||
        _reject("candidate-admission parsed document changed exact bytes")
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
    elseif schema in L58._LAYER58_SCHEMAS
        try
            L58._resolved_document(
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
                                    documents)
    _validate_runtime(document)
    body = document["body"]
    base = _resolved_document(
        references, bytes_by_id, documents,
        body["base_native_runtime_contract"], L58.RUNTIME_SCHEMA,
        "candidate-admission native Runtime")
    L58._validate_resolved_runtime(base, references, bytes_by_id, documents)

    source_by_name = Dict{String,Tuple{Any,Vector{UInt8}}}()
    for row in body["components"]
        reference = row["artifact"]
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "candidate-admission source " * String(row["logical_name"]))
        catch error
            _reject("candidate-admission source failed exact resolution: " *
                    sprint(showerror, error))
        end
        source_by_name[String(row["logical_name"])] =
            (_copy_exact(reference), raw)
    end
    effective_name =
        "prototype/atlas_validator_component_effective_v20_candidate.json"
    effective_reference, effective_raw = source_by_name[effective_name]
    effective_reference == body["effective_component_registry"] ||
        _reject("candidate-admission effective reference changed")
    effective = L58._parse_source_json(
        effective_raw, "candidate-admission effective v20 registry")
    binding_payload = body["profile_component_binding"]["payload"]
    effective_binding = binding_payload["effective_registry"]
    get(effective, "schema", nothing) == effective_binding["schema"] &&
        get(effective, "registry_version", nothing) ==
            effective_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(effective)) ==
            effective_binding["semantic_sha256"] ||
        _reject("candidate-admission effective semantic binding changed")
    rows = get(effective, "scoped_component_implementations", nothing)
    rows isa AbstractVector ||
        _reject("effective v20 registry lacks scoped implementations")
    matches = [row for row in rows
               if get(row, "implementation_id", nothing) ==
                    binding_payload["implementation_id"]]
    length(matches) == 1 ||
        _reject("effective v20 does not select one admission component")
    implementation = only(matches)
    component = implementation["component"]
    implementation["component"] == binding_payload["component"] &&
        implementation["source_registry"] ==
            binding_payload["source_registry"] &&
        component["role"] == binding_payload["role"] &&
        binding_payload["scope"] in component["supported_scopes"] ||
        _reject("effective v20 admission component changed")
    source_binding = binding_payload["source_registry"]
    candidates = [raw for (name, (_reference, raw)) in source_by_name
                  if endswith(
                      name,
                      "atlas_validator_component_registry_v20_candidate.json")]
    length(candidates) == 1 ||
        _reject("candidate-admission source registry is absent or repeated")
    source = L58._parse_source_json(
        only(candidates), "candidate-admission v20 source registry")
    get(source, "schema", nothing) == source_binding["schema"] &&
        get(source, "registry_version", nothing) ==
            source_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(source)) ==
            source_binding["semantic_sha256"] ||
        _reject("candidate-admission source registry binding changed")
    document
end

function _expected_assurance_body(runtime, target, fusion)
    target_body = target["body"]
    level = String(target_body["level"])
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    runtime["body"]["base_native_runtime_contract"] ==
        target_body["runtime_contract"] ||
        _reject("admission Runtime differs from target native Runtime")
    parent_reference = nothing
    if level == "F"
        fusion === nothing ||
            _reject("F admission assurance received an F parent")
    else
        fusion === nothing &&
            _reject("R admission assurance lacks its F parent")
        fusion_body = _validate_assurance(fusion)["body"]
        fusion_body["level"] == "F" &&
            fusion_body["route"] == target_body["route"] &&
            fusion_body["target_validation"] ==
                target_body["fusion_claim_validation"] &&
            fusion_body["runtime_contract"] == runtime_reference ||
            _reject("R admission assurance changed its F parent")
        parent_reference = _reference_for_document(
            fusion, "assurance_id", ASSURANCE_SCHEMA)
    end
    Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _ASSURANCE_AUTHORITY,
        "route" => target_body["route"],
        "level" => level,
        "assurance_profile" => _ASSURANCE_PROFILES[level],
        "runtime_contract" => runtime_reference,
        "target_validation" => _reference_for_document(
            target, "claim_validation_id", L58.CLAIM_VALIDATION_SCHEMA),
        "primary_claim" => _copy_exact(target_body["primary_claim"]),
        "semantic_subject" => _copy_exact(target_body["semantic_subject"]),
        "c6_assurance" => _copy_exact(target_body["c6_assurance"]),
        "native_n_support" => _copy_exact(target_body["native_n_support"]),
        "native_equivalence_context" =>
            _copy_exact(target_body["native_equivalence_context"]),
        "fusion_admission_assurance" => parent_reference,
        "asserted_proposition" => target_body["asserted_proposition"],
        "target_validation_freshly_resolved" => true,
        "candidate_admission_prerequisites_complete" => true,
        "admission_decision_emitted" => false,
        "category_algebra_recomputed" => false,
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
        native_active=Set{String}(), native_validated=Set{String}())
    _validate_assurance(document)
    assurance_id = String(document["assurance_id"])
    assurance_id in validated && return document
    assurance_id in active &&
        _reject("candidate-admission assurance graph contains a cycle")
    push!(active, assurance_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            RUNTIME_SCHEMA, "candidate-admission assurance Runtime")
        _validate_resolved_runtime(runtime, references, bytes_by_id, documents)
        target = _resolved_document(
            references, bytes_by_id, documents, body["target_validation"],
            L58.CLAIM_VALIDATION_SCHEMA,
            "candidate-admission assurance target")
        L58._validate_resolved_claim_validation(
            target, references, bytes_by_id, documents,
            native_active, native_validated)
        fusion = nothing
        if body["fusion_admission_assurance"] !== nothing
            fusion = _resolved_document(
                references, bytes_by_id, documents,
                body["fusion_admission_assurance"], ASSURANCE_SCHEMA,
                "candidate-admission F assurance")
            _validate_resolved_assurance(
                fusion, references, bytes_by_id, documents,
                active, validated, native_active, native_validated)
        end
        _copy_exact(body) == _expected_assurance_body(runtime, target, fusion) ||
            _reject("candidate-admission assurance differs from exact joins")
        push!(validated, assurance_id)
    finally
        delete!(active, assurance_id)
    end
    document
end

function _expected_admission_receipt_body(runtime, target, assurance, fusion)
    target_body = target["body"]
    assurance_body = _validate_assurance(assurance)["body"]
    level = String(target_body["level"])
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    assurance_body["target_validation"] == _reference_for_document(
        target, "claim_validation_id", L58.CLAIM_VALIDATION_SCHEMA) &&
        assurance_body["runtime_contract"] == runtime_reference ||
        _reject("candidate receipt changed its assurance target")
    parent_reference = nothing
    if level == "F"
        fusion === nothing || _reject("F admission receipt received an F parent")
    else
        fusion === nothing && _reject("R admission receipt lacks its F parent")
        fusion_body = _validate_admission_receipt(fusion)["body"]
        fusion_body["level"] == "F" &&
            fusion_body["route"] == target_body["route"] &&
            fusion_body["target_validation"] ==
                target_body["fusion_claim_validation"] &&
            fusion_body["admission_assurance"] ==
                assurance_body["fusion_admission_assurance"] &&
            fusion_body["runtime_contract"] == runtime_reference ||
            _reject("R admission receipt changed its F parent")
        parent_reference = _reference_for_document(
            fusion, "receipt_id", ADMISSION_RECEIPT_SCHEMA)
    end
    Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _ADMISSION_RECEIPT_AUTHORITY,
        "route" => target_body["route"],
        "level" => level,
        "receipt_profile" => _ADMISSION_RECEIPT_PROFILES[level],
        "runtime_contract" => runtime_reference,
        "target_validation" => _reference_for_document(
            target, "claim_validation_id", L58.CLAIM_VALIDATION_SCHEMA),
        "admission_assurance" => _reference_for_document(
            assurance, "assurance_id", ASSURANCE_SCHEMA),
        "fusion_admission_receipt" => parent_reference,
        "decision" => "CANDIDATE_VALIDATED_NOT_RELEASED",
        "candidate_admission_established" => true,
        "released_admission_established" => false,
        "presentation_level_only" => true,
        "category_canon_membership_established" => false,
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

function _validate_resolved_admission_receipt(
        document, references, bytes_by_id, documents,
        active=Set{String}(), validated=Set{String}(),
        assurance_active=Set{String}(), assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    _validate_admission_receipt(document)
    receipt_id = String(document["receipt_id"])
    receipt_id in validated && return document
    receipt_id in active &&
        _reject("candidate-admission receipt graph contains a cycle")
    push!(active, receipt_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            RUNTIME_SCHEMA, "candidate-admission receipt Runtime")
        target = _resolved_document(
            references, bytes_by_id, documents, body["target_validation"],
            L58.CLAIM_VALIDATION_SCHEMA,
            "candidate-admission receipt target")
        assurance = _resolved_document(
            references, bytes_by_id, documents, body["admission_assurance"],
            ASSURANCE_SCHEMA, "candidate-admission receipt assurance")
        fusion = nothing
        if body["fusion_admission_receipt"] !== nothing
            fusion = _resolved_document(
                references, bytes_by_id, documents,
                body["fusion_admission_receipt"], ADMISSION_RECEIPT_SCHEMA,
                "candidate-admission F receipt")
        end
        _copy_exact(body) == _expected_admission_receipt_body(
            runtime, target, assurance, fusion) ||
            _reject("candidate-admission receipt differs from exact joins")
        _validate_resolved_assurance(
            assurance, references, bytes_by_id, documents,
            assurance_active, assurance_validated,
            native_active, native_validated)
        if fusion !== nothing
            _validate_resolved_admission_receipt(
                fusion, references, bytes_by_id, documents,
                active, validated, assurance_active, assurance_validated,
                native_active, native_validated)
        end
        push!(validated, receipt_id)
    finally
        delete!(active, receipt_id)
    end
    document
end

function _manifest_document(runtime, receipts)
    _validate_runtime(runtime)
    receipts isa AbstractVector && length(receipts) in (1, 2) ||
        _reject("candidate-admission manifest requires F or exact F/R receipts")
    for receipt in receipts
        _validate_admission_receipt(receipt)
    end
    levels = String[receipt["body"]["level"] for receipt in receipts]
    levels == (length(receipts) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("candidate-admission receipt levels are not F or F/R")
    route = String(receipts[1]["body"]["route"])
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    all(receipt -> receipt["body"]["route"] == route &&
                   receipt["body"]["runtime_contract"] == runtime_reference,
        receipts) || _reject("candidate-admission manifest crossed route/runtime")
    if length(receipts) == 2
        receipts[2]["body"]["fusion_admission_receipt"] ==
            _reference_for_document(
                receipts[1], "receipt_id", ADMISSION_RECEIPT_SCHEMA) ||
            _reject("candidate-admission manifest changed the F-to-R edge")
    end
    admissions = Any[Dict{String,Any}(
        "level" => receipt["body"]["level"],
        "receipt" => _reference_for_document(
            receipt, "receipt_id", ADMISSION_RECEIPT_SCHEMA),
        "target_validation" =>
            _copy_exact(receipt["body"]["target_validation"]),
    ) for receipt in receipts]
    edges = length(receipts) == 1 ? Any[] : Any[Dict{String,Any}(
        "schema" => "scientific-cr1-candidate-admission-edge@v1",
        "role" => "fusion-admission-parent",
        "dependency_receipt" => _copy_exact(admissions[1]["receipt"]),
        "dependent_receipt" => _copy_exact(admissions[2]["receipt"]),
    )]
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _ADMISSION_MANIFEST_AUTHORITY,
        "route" => route,
        "candidate_scope" => length(receipts) == 1 ?
            "fusion-presentation" : "braided-presentation-with-fusion-parent",
        "runtime_contract" => runtime_reference,
        "admissions" => admissions,
        "root_receipt" => _copy_exact(admissions[end]["receipt"]),
        "receipt_count" => length(admissions),
        "admission_edge_index" => edges,
        "receipt_accounting_sha256" =>
            _sha256(IR.canonical_stream_bytes(admissions)),
        "dependency_accounting_sha256" =>
            _sha256(IR.canonical_stream_bytes(edges)),
        "candidate_admission_complete" => true,
        "released_admission_established" => false,
        "current_view_established" => false,
        "category_canon_membership_established" => false,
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
        "schema" => ADMISSION_MANIFEST_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "manifest_id" => _document_id(
            _ADMISSION_MANIFEST_PREFIX, _ADMISSION_MANIFEST_TAG, body),
        "body" => body,
    )
    _validate_admission_manifest(document)
end

function _validate_resolved_manifest(
        document, references, bytes_by_id, documents)
    _validate_admission_manifest(document)
    body = document["body"]
    runtime = _resolved_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        RUNTIME_SCHEMA, "candidate-admission manifest Runtime")
    receipts = Any[_resolved_document(
        references, bytes_by_id, documents, row["receipt"],
        ADMISSION_RECEIPT_SCHEMA,
        "candidate-admission manifest " * String(row["level"]) * " receipt")
        for row in body["admissions"]]
    _copy_exact(document) == _manifest_document(runtime, receipts) ||
        _reject("candidate-admission manifest differs from exact joins")
    _validate_resolved_admission_receipt(
        receipts[end], references, bytes_by_id, documents)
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
                if document["schema"] == ADMISSION_RECEIPT_SCHEMA]
    manifests = [document for document in new_documents
                 if document["schema"] == ADMISSION_MANIFEST_SCHEMA]
    length(runtimes) == 1 && length(assurances) == 4 &&
        length(receipts) == 4 && isempty(manifests) ||
        _reject("layer-62 changed its Runtime/assurance/receipt/manifest surface")
    runtime = only(runtimes)
    _validate_resolved_runtime(runtime, references, bytes_by_id, documents)
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)

    assurance_by_key = Dict{Tuple{String,String},Any}()
    receipt_by_key = Dict{Tuple{String,String},Any}()
    for assurance in assurances
        body = assurance["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(assurance_by_key, key) &&
            _reject("layer-62 repeats an admission assurance")
        assurance_by_key[key] = assurance
    end
    receipt_active = Set{String}()
    receipt_validated = Set{String}()
    assurance_active = Set{String}()
    assurance_validated = Set{String}()
    native_active = Set{String}()
    native_validated = Set{String}()
    for receipt in receipts
        body = receipt["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(receipt_by_key, key) &&
            _reject("layer-62 repeats an admission receipt")
        receipt_by_key[key] = receipt
        body["runtime_contract"] == runtime_reference ||
            _reject("candidate-admission receipt selected another Runtime")
        assurance = assurance_by_key[key]
        body["admission_assurance"] == _reference_for_document(
            assurance, "assurance_id", ASSURANCE_SCHEMA) ||
            _reject("candidate-admission receipt selected another assurance")
        _validate_resolved_admission_receipt(
            receipt, references, bytes_by_id, documents,
            receipt_active, receipt_validated,
            assurance_active, assurance_validated,
            native_active, native_validated)
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(assurance_by_key)) == expected_keys &&
        Set(keys(receipt_by_key)) == expected_keys ||
        _reject("layer-62 changed its complete route/level admission surface")
    for route in ("scalar_category", "a1_symmetry")
        fusion_assurance = assurance_by_key[(route, "F")]
        braided_assurance = assurance_by_key[(route, "R")]
        fusion_receipt = receipt_by_key[(route, "F")]
        braided_receipt = receipt_by_key[(route, "R")]
        braided_assurance["body"]["fusion_admission_assurance"] ==
            _reference_for_document(
                fusion_assurance, "assurance_id", ASSURANCE_SCHEMA) &&
            braided_receipt["body"]["fusion_admission_receipt"] ==
                _reference_for_document(
                    fusion_receipt, "receipt_id", ADMISSION_RECEIPT_SCHEMA) ||
            _reject("layer-62 changed an F-to-R admission edge")
    end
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
    "terminal_profile_registry", "layer62_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "terminal_admission_manifest_instance_count",
    "layer_profiles", "excluded_terminal_profiles", "layer_artifact_ids",
    "layer_dependency_occurrences", "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated", "fixed58_replay_consumed",
    "admission4_identity_validation_replayed",
    "admission4_typed_occurrence_extraction_replayed",
    "admission_runtime_source_bindings_replayed",
    "admission_assurance_joins_replayed",
    "admission_receipt_joins_replayed", "exact_f_r_parent_chains_replayed",
    "presentation_candidate_admission_replayed",
    "independent_layer62_implementation",
    "independent_layer62_execution_observed",
    "candidate_admission_manifest_instance_replayed",
    "category_algebra_recomputed", "category_identity_established",
    "category_equivalence_established", "current_view_membership_established",
    "released_admission_established", "complete_terminal_profile_replay",
    "independent_full_release_closure",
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

"""Build a content-addressed, no-authority receipt for one layer-62 replay."""
function layer62_receipt(result::Layer62ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_62_profile_subset_replay_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer62_profile_registry_id" => LAYER62_PROFILE_REGISTRY_ID,
        "terminal_profile_count" => 85,
        "layer_profile_count" => result.layer_profile_count,
        "excluded_terminal_profile_count" =>
            result.excluded_terminal_profile_count,
        "physical_artifact_count" => result.physical_artifact_count,
        "physical_occurrence_count" => result.physical_occurrence_count,
        "layer_artifact_count" => result.layer_artifact_count,
        "layer_occurrence_count" => result.layer_occurrence_count,
        "terminal_admission_manifest_instance_count" =>
            result.terminal_admission_manifest_instance_count,
        "layer_profiles" => copy(result.layer_profiles),
        "excluded_terminal_profiles" =>
            copy(result.excluded_terminal_profiles),
        "layer_artifact_ids" => copy(result.layer_artifact_ids),
        "layer_dependency_occurrences" =>
            [_occurrence_document(row) for row in result.layer_occurrences],
        "all_terminal_bytes_hash_checked" => true,
        "generic_terminal_graph_validated" => true,
        "fixed58_replay_consumed" => true,
        "admission4_identity_validation_replayed" => true,
        "admission4_typed_occurrence_extraction_replayed" => true,
        "admission_runtime_source_bindings_replayed" => true,
        "admission_assurance_joins_replayed" => true,
        "admission_receipt_joins_replayed" => true,
        "exact_f_r_parent_chains_replayed" => true,
        "presentation_candidate_admission_replayed" =>
            result.presentation_candidate_admission_replayed,
        "independent_layer62_implementation" => true,
        "independent_layer62_execution_observed" => true,
        "candidate_admission_manifest_instance_replayed" =>
            result.candidate_admission_manifest_instance_replayed,
        "category_algebra_recomputed" => result.category_algebra_recomputed,
        "category_identity_established" => false,
        "category_equivalence_established" => false,
        "current_view_membership_established" => false,
        "released_admission_established" => false,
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
    validate_layer62_receipt(document)
end

"""Validate the exact scope and all no-authority claims of a layer-62 receipt."""
function validate_layer62_receipt(document)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-62 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-62 receipt header changed")
    body = _require_keys(
        object["body"], _RECEIPT_BODY_FIELDS, "layer-62 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-62 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_62_profile_subset_replay_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer62_profile_registry_id"] == LAYER62_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 62 &&
        body["excluded_terminal_profile_count"] == 23 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 960 &&
        body["layer_occurrence_count"] == 2212 &&
        body["terminal_admission_manifest_instance_count"] == 0 ||
        _reject("layer-62 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER62_SCHEMAS)) ||
        _reject("layer-62 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 23 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER62_SCHEMAS)) ||
        _reject("layer-62 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 960 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-62 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 2212 ||
        _reject("layer-62 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-62 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-62 receipt occurrences are not a canonical set")
    for field in (
            "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
            "fixed58_replay_consumed",
            "admission4_identity_validation_replayed",
            "admission4_typed_occurrence_extraction_replayed",
            "admission_runtime_source_bindings_replayed",
            "admission_assurance_joins_replayed",
            "admission_receipt_joins_replayed",
            "exact_f_r_parent_chains_replayed",
            "presentation_candidate_admission_replayed",
            "independent_layer62_implementation",
            "independent_layer62_execution_observed")
        body[field] === true ||
            _reject("layer-62 receipt omitted positive scoped evidence")
    end
    for field in (
            "candidate_admission_manifest_instance_replayed",
            "category_algebra_recomputed", "category_identity_established",
            "category_equivalence_established",
            "current_view_membership_established",
            "released_admission_established", "complete_terminal_profile_replay",
            "independent_full_release_closure",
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
            _reject("layer-62 receipt crossed its scientific or authority boundary")
    end
    object
end

"""Replay the first 62 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer62(
        archive_directory::AbstractString,
        manifest_id::AbstractString=TERMINAL_MANIFEST_ID)
    predecessor = try
        L58.replay_terminal_layer58(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-58 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 58 ||
        _reject("layer-58 predecessor profile scope changed")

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
        _reject("layer-58 predecessor selected another terminal root")
    registry = validate_layer62_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(registry)
    layer_profiles = sort(collect(_LAYER62_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER62_SCHEMAS)))

    documents = Dict{String,Any}()
    extracted_new = IR.DependencyOccurrence[]
    new_artifact_ids = String[]
    manifest_instance_count = 0
    for artifact_id in sort(collect(keys(references)))
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        schema in _NEW_SCHEMAS || continue
        push!(new_artifact_ids, artifact_id)
        schema == ADMISSION_MANIFEST_SCHEMA && (manifest_instance_count += 1)
        raw = bytes_by_id[artifact_id]
        document = try
            IR.parse_exact_json_bytes(raw)
        catch error
            _reject("candidate-admission artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated_document, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        try
            IR._validate_embedded_reference_bindings(
                validated_document, references)
        catch error
            _reject("candidate-admission embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated_document
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("admission profile emitted an occurrence for another artifact")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("admission profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("admission profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("admission profile emitted an unregistered dependency role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("admission occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("admission occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_new_joins(references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-62 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER62_SCHEMAS || continue
        push!(declared, IR.DependencyOccurrence(
            dependent, String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"])))
    end
    extracted == declared ||
        _reject("terminal manifest differs from layer-62 extracted occurrences")
    length(new_artifact_ids) == 9 && length(extracted_new) == 307 &&
        manifest_instance_count == 0 ||
        _reject("four admission profiles changed their terminal instance surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER62_SCHEMAS])
    length(layer_profiles) == 62 && length(excluded_profiles) == 23 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-62 terminal profile/artifact projection changed")

    Layer62ReplayResult(
        manifest_id, registry_id, 62, length(registry["body"]["profiles"]) - 62,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        manifest_instance_count, true, false, false, false, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer62Replay
