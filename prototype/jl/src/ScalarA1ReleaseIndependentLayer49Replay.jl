"""Independent 37-to-49 profile replay for the scalar/A1 release graph.

This additive module leaves the historical fixed-30 and layer-37 Julia
replays unchanged.  It recompiles the twelve C6/C6-assurance descriptors,
validates their exact bytes and typed dependency occurrences, reconstructs
the complete N/F/R logical-coordinate universes and deterministic transports,
and replays the resolved primary/C6/assurance joins.

The archived C6 receipts report that a separate independent mathematical
kernel was run.  This module validates those receipts and their complete
evidence graph; it does not rerun pentagon or hexagon mathematics.  It also
does not establish source binding, equivalence, admission, release, database,
external-union, or genesis authority.
"""
module ScalarA1ReleaseIndependentLayer49Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer37Replay.jl"))
using .ScalarA1ReleaseIndependentLayer37Replay

const L37 = ScalarA1ReleaseIndependentLayer37Replay
const IR = L37.IR
const CI = L37.CI

export Layer49ReplayRejected, Layer49ReplayResult,
       validate_layer49_registry, replay_terminal_layer49,
       layer49_receipt, validate_layer49_receipt,
       LAYER49_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L37.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L37.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L37.TERMINAL_ROOT_ID
const LAYER37_PROFILE_REGISTRY_ID = L37.LAYER37_PROFILE_REGISTRY_ID
const LAYER47_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "40ac6e648681512c3ea5d38ea2ae9e6f7f170d66abe532ab898d2be1607109b9"
const LAYER49_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "6ba5f29e7e53b1bd5a1c184fb2c8a4d78bba7803700dbb9b0e356c7f1daec612"

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer49-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer49-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer49-replay-sha256-"

const EXACT_RUNTIME_V2_SCHEMA = "exact-runtime-attestation@v2"
const IMPLEMENTATION_SCHEMA =
    "scientific-cr1-independent-c6-implementation@v1-candidate"
const KERNEL_SCHEMA =
    "scientific-cr1-independent-c6-kernel@v1-candidate"
const N_LOGICAL_SCHEMA = "atlas-n-logical-coordinate-presentation@v2"
const F_LOGICAL_SCHEMA = "atlas-f-logical-coordinate-presentation@v1"
const R_LOGICAL_SCHEMA = "atlas-r-logical-coordinate-presentation@v1"
const F_TRANSPORT_SCHEMA =
    "scientific-cr1-independent-c6-nf-transport@v1-candidate"
const R_TRANSPORT_SCHEMA =
    "scientific-cr1-independent-c6-nfr-transport@v1-candidate"
const C6_RUNTIME_SCHEMA =
    "atlas-independent-c6-runtime-contract@v1-candidate"
const WRAPPER_SCHEMA =
    "scientific-cr1-independent-c6-receipt@v1-candidate"
const ASSURANCE_RUNTIME_SCHEMA =
    "atlas-c6-assurance-runtime-contract@v1-candidate"
const ASSURANCE_SCHEMA =
    "scientific-cr1-c6-assurance-composite@v1-candidate"

const _SOURCE_PROFILES = L37._SOURCE_PROFILES
const _SOURCE_MEDIA = L37._SOURCE_MEDIA
const _PRIMARY_PRESENTATION_SCHEMAS = L37._PRESENTATION_PROFILES
const _PRIMARY_IMPLEMENTATION_SCHEMAS = L37._IMPLEMENTATION_PROFILES
const _NEW_SCHEMAS = Set((
    EXACT_RUNTIME_V2_SCHEMA,
    IMPLEMENTATION_SCHEMA,
    KERNEL_SCHEMA,
    N_LOGICAL_SCHEMA,
    F_LOGICAL_SCHEMA,
    R_LOGICAL_SCHEMA,
    F_TRANSPORT_SCHEMA,
    R_TRANSPORT_SCHEMA,
    C6_RUNTIME_SCHEMA,
    WRAPPER_SCHEMA,
    ASSURANCE_RUNTIME_SCHEMA,
    ASSURANCE_SCHEMA,
))
const _LAYER49_SCHEMAS = union(copy(L37._LAYER37_SCHEMAS), _NEW_SCHEMAS)

const _RECEIPT_OUTCOMES = Set((
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "RESOURCE_STOPPED", "INTERRUPTED",
    "IMPLEMENTATION_FAILURE",
))
const _NO_AUTHORITY_FIELDS = (
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

const _IMPLEMENTATION_AUTHORITY =
    "candidate_independent_c6_no_search_no_admission_no_writer"
const _KERNEL_SCOPE =
    "exact_cr1_receipt_adapter_to_fresh_independent_mathematical_receipt"
const _MATH_SCOPE =
    "one_complete_adapter_bound_presentation_independent_replay_no_solver"
const _C6_RUNTIME_AUTHORITY =
    "source_bound_independent_c6_profile_runtime_no_verdict_no_writer"
const _WRAPPER_AUTHORITY =
    "registered_independent_c6_receipt_evidence_no_assurance_no_admission"
const _WRAPPER_SCOPE =
    "one_adapter_bound_independent_c6_receipt_exact_dependency_closure"
const _ASSURANCE_RUNTIME_AUTHORITY =
    "source_bound_c6_assurance_runtime_no_verdict_no_writer"
const _ASSURANCE_AUTHORITY =
    "primary_and_independent_exact_agreement_no_admission"
const _ASSURANCE_SCOPE =
    "receipt_backed_scalar_a1_primary_claim_and_independent_c6_exact_join"

const _IMPLEMENTATION_PREFIX =
    "cr1-independent-c6-implementation-sha256-"
const _IMPLEMENTATION_TAG =
    "autotqft-cr1-independent-c6-implementation@v1"
const _KERNEL_PREFIX = "cr1-independent-c6-kernel-sha256-"
const _KERNEL_TAG = "autotqft-cr1-independent-c6-kernel@v1"
const _C6_RUNTIME_PREFIX = "atlas-independent-c6-runtime-sha256-"
const _C6_RUNTIME_TAG = "autotqft-atlas-independent-c6-runtime@v1"
const _WRAPPER_PREFIX = "cr1-independent-c6-receipt-sha256-"
const _WRAPPER_TAG = "autotqft-cr1-independent-c6-receipt@v1"
const _ASSURANCE_RUNTIME_PREFIX = "atlas-c6-assurance-runtime-sha256-"
const _ASSURANCE_RUNTIME_TAG = "autotqft-atlas-c6-assurance-runtime@v1"
const _ASSURANCE_PREFIX = "cr1-c6-assurance-sha256-"
const _ASSURANCE_TAG = "autotqft-cr1-c6-assurance@v1"

const _N_DOMAIN =
    "autotqft.atlas.logical-presentation.n@complete-ordered-tensor-v2"
const _F_DOMAIN =
    "autotqft.atlas.logical-presentation.f@complete-associator-matrices-v1"
const _R_DOMAIN =
    "autotqft.atlas.logical-presentation.r@complete-braiding-matrices-v1"

const _N_ARTIFACT_PROFILE = "n_coordinates"
const _N_COORDINATE_ORDER =
    "basis-label-order-a-major-b-middle-c-minor@v1"
const _N_FUSION_CONVENTION =
    "N_ab^c=dim_Hom(c,a_tensor_b)@v1"
const _N_VALUE_LANGUAGE =
    "nonnegative-arbitrary-precision-integers@v1"

const _F_ARTIFACT_PROFILE = "f_coordinates"
const _F_INDEXING_PROFILE = "multiplicity@v2"
const _FUSION_SPACE_BASIS =
    "positive-integer-indices-1-through-N_ab_c@v1"
const _F_SOURCE_PATH_ORDER = "e-label-then-alpha-then-beta@v1"
const _F_TARGET_PATH_ORDER = "f-label-then-gamma-then-delta@v1"
const _F_ASSOCIATOR_DIRECTION =
    "alpha_abc_d:left-associated-to-right-associated@v1"
const _F_UNIT_RECONSTRUCTION =
    "strict-skeletal-leftmost-unit-precedence-a-b-c@v1"
const _F_DUALITY_RIGIDITY =
    "simple-unit-pairing-and-nonzero-F-bubble@v1"
const _F_GAUGE_ACTION =
    "F_target=U_left*F_source*inverse(U_right)@v1"
const _EXACT_VALUE_LANGUAGE =
    "spec@v3-indexed-exact-algebraic-number@v1"
const _F_COORDINATE_ORDER =
    "a-b-c-d-row-e-alpha-beta-column-f-gamma-delta@v1"

const _R_ARTIFACT_PROFILE = "r_coordinates"
const _R_SOURCE_BASIS = "Hom(c,a_tensor_b)-positive-index-order@v1"
const _R_TARGET_BASIS = "Hom(c,b_tensor_a)-positive-index-order@v1"
const _R_BRAIDING_DIRECTION =
    "c_ab:a_tensor_b-to-b_tensor_a-source-row-target-column@v1"
const _R_UNIT_RECONSTRUCTION =
    "strict-skeletal-unit-braiding-identity@v1"
const _R_GAUGE_ACTION = "R_target=U_ab*R_source*inverse(U_ba)@v1"
const _R_COORDINATE_ORDER =
    "a-b-c-source-row-target-column@v1"

const _COMPONENT_FILES = sort([
    "prototype/jl/scientific_cr1_independent_c6_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
])

struct Layer49ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer49ReplayRejected) =
    print(io, error.message)

struct Layer49ReplayResult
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
    complete_terminal_profile_replay::Bool
    c6_mathematical_kernel_recomputed::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer49ReplayRejected(String(message)))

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

function _require_bool(value, expected::Bool, label)
    value === expected || _reject(label * " changed")
    value
end

function _require_nonnegative_integer(value, label)
    value isa Integer && !(value isa Bool) && value >= 0 ||
        _reject(label * " is not a nonnegative integer")
    BigInt(value)
end

function _require_positive_integer(value, label)
    number = _require_nonnegative_integer(value, label)
    number > 0 || _reject(label * " is not positive")
    number
end

function _require_false_fields(body, fields, label)
    for field in fields
        get(body, field, nothing) === false ||
            _reject(label * " crossed " * field)
    end
    nothing
end

_sha256(raw::AbstractVector{UInt8}) = bytes2hex(SHA.sha256(raw))
_copy_exact(value) = IR.parse_exact_json_bytes(IR.canonical_stream_bytes(value))
_document_id(prefix, tag, body) =
    String(prefix) * _sha256(IR.canonical_stream_bytes(Any[String(tag), body]))

function _artifact_reference(artifact_id, artifact_schema, raw;
                             media_type = "application/json")
    Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => String(artifact_id),
        "artifact_schema" => String(artifact_schema),
        "media_type" => String(media_type),
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
    )
end

function _require_reference(reference, expected, label;
                            media_type = "application/json")
    object = try
        IR.validate_artifact_reference(reference)
    catch error
        _reject(label * " is not an exact artifact reference: " *
                sprint(showerror, error))
    end
    allowed = expected isa AbstractString ?
        Set([String(expected)]) : Set(String.(collect(expected)))
    String(object["artifact_schema"]) in allowed ||
        _reject(label * " has the wrong artifact profile")
    object["media_type"] == media_type ||
        _reject(label * " has the wrong media type")
    object
end

function _require_source_reference(reference, label)
    object = _require_dict(reference, label)
    schema = get(object, "artifact_schema", nothing)
    schema isa AbstractString && String(schema) in _SOURCE_PROFILES ||
        _reject(label * " has the wrong source profile")
    object = _require_reference(
        object, _SOURCE_PROFILES, label;
        media_type = _SOURCE_MEDIA[String(schema)])
    object
end

function _identity_reference(reference, expected_schema, label)
    object = _require_keys(
        reference, ("schema", "id", "canonical_identity"), label)
    object["schema"] == IR.IDENTITY_REFERENCE_SCHEMA ||
        _reject(label * " has the wrong identity-reference schema")
    identity = object["canonical_identity"]
    try
        CI.validate_identity(identity)
    catch error
        _reject(label * " contains an invalid canonical identity: " *
                sprint(showerror, error))
    end
    object["id"] == identity["id"] ||
        _reject(label * " address differs from its canonical identity")
    identity["payload"]["schema"] == expected_schema ||
        _reject(label * " has the wrong logical-coordinate profile")
    identity
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _descriptor(schema, identity_profile, rules, extraction_profile)
    Dict{String,Any}(
        "artifact_schema" => String(schema),
        "media_type" => "application/json",
        "byte_validation_profile" => "autotqft-exact-json@v1",
        "identity_validation_profile" => String(identity_profile),
        "dependency_extraction_profile" => String(extraction_profile),
        "dependency_rules" => Any[
            Dict{String,Any}(
                "role" => String(role),
                "target_artifact_schemas" => sort(String.(collect(targets))),
            )
            for (role, targets) in sort(collect(rules); by = first)
        ],
    )
end

function _new_descriptors()
    independent = "fixed-independent-c6-occurrences@v1"
    assurance = "fixed-c6-assurance-occurrences@v1"
    Dict(
        EXACT_RUNTIME_V2_SCHEMA => _descriptor(
            EXACT_RUNTIME_V2_SCHEMA,
            "exact-runtime-attestation-content-address@v2", (), independent),
        IMPLEMENTATION_SCHEMA => _descriptor(
            IMPLEMENTATION_SCHEMA,
            "independent-c6-mathematical-implementation-content-address@v1",
            (("c6_component", _SOURCE_PROFILES),), independent),
        KERNEL_SCHEMA => _descriptor(
            KERNEL_SCHEMA, "independent-c6-kernel-content-address@v1", (
                ("adapter_record", (L37.ADAPTER_SCHEMA,)),
                ("c6_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("c6_runtime", (EXACT_RUNTIME_V2_SCHEMA,)),
                ("logical_coordinate",
                 (N_LOGICAL_SCHEMA, F_LOGICAL_SCHEMA, R_LOGICAL_SCHEMA)),
                ("matrix_transport", (F_TRANSPORT_SCHEMA, R_TRANSPORT_SCHEMA)),
                ("primary_implementation", _PRIMARY_IMPLEMENTATION_SCHEMAS),
                ("primary_receipt", (IR.VERIFICATION_RECEIPT_SCHEMA,)),
                ("primary_source_presentation",
                 _PRIMARY_PRESENTATION_SCHEMAS),
            ), independent),
        N_LOGICAL_SCHEMA => _descriptor(
            N_LOGICAL_SCHEMA, "complete-n-logical-coordinate-identity@v2",
            (), independent),
        F_LOGICAL_SCHEMA => _descriptor(
            F_LOGICAL_SCHEMA, "complete-f-logical-coordinate-identity@v1",
            (), independent),
        R_LOGICAL_SCHEMA => _descriptor(
            R_LOGICAL_SCHEMA, "complete-r-logical-coordinate-identity@v1",
            (), independent),
        F_TRANSPORT_SCHEMA => _descriptor(
            F_TRANSPORT_SCHEMA,
            "independent-c6-complete-nf-matrix-transport-bytes@v1",
            (), independent),
        R_TRANSPORT_SCHEMA => _descriptor(
            R_TRANSPORT_SCHEMA,
            "independent-c6-complete-nfr-matrix-transport-bytes@v1",
            (), independent),
        C6_RUNTIME_SCHEMA => _descriptor(
            C6_RUNTIME_SCHEMA,
            "independent-c6-profile-runtime-content-address@v1", (
                ("base_successor_runtime", (L37.RUNTIME_SCHEMA,)),
                ("c6_profile_component", _SOURCE_PROFILES),
                ("effective_component_registry",
                 ("json-document-source@v1",)),
            ), independent),
        WRAPPER_SCHEMA => _descriptor(
            WRAPPER_SCHEMA,
            "independent-c6-receipt-wrapper-content-address@v1", (
                ("adapter_record", (L37.ADAPTER_SCHEMA,)),
                ("c6_component", _SOURCE_PROFILES),
                ("c6_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("c6_kernel", (KERNEL_SCHEMA,)),
                ("c6_profile_runtime", (C6_RUNTIME_SCHEMA,)),
                ("c6_runtime", (EXACT_RUNTIME_V2_SCHEMA,)),
                ("fusion_c6_wrapper", (WRAPPER_SCHEMA,)),
                ("logical_coordinate",
                 (N_LOGICAL_SCHEMA, F_LOGICAL_SCHEMA, R_LOGICAL_SCHEMA)),
                ("matrix_transport", (F_TRANSPORT_SCHEMA, R_TRANSPORT_SCHEMA)),
                ("primary_implementation", _PRIMARY_IMPLEMENTATION_SCHEMAS),
                ("primary_receipt", (IR.VERIFICATION_RECEIPT_SCHEMA,)),
                ("primary_source_presentation",
                 _PRIMARY_PRESENTATION_SCHEMAS),
            ), independent),
        ASSURANCE_RUNTIME_SCHEMA => _descriptor(
            ASSURANCE_RUNTIME_SCHEMA,
            "c6-assurance-runtime-content-address@v1", (
                ("assurance_profile_component", _SOURCE_PROFILES),
                ("base_c6_profile_runtime", (C6_RUNTIME_SCHEMA,)),
                ("effective_component_registry",
                 ("json-document-source@v1",)),
            ), assurance),
        ASSURANCE_SCHEMA => _descriptor(
            ASSURANCE_SCHEMA,
            "primary-independent-c6-assurance-content-address@v1", (
                ("assurance_runtime", (ASSURANCE_RUNTIME_SCHEMA,)),
                ("c6_profile_runtime", (C6_RUNTIME_SCHEMA,)),
                ("c6_wrapper", (WRAPPER_SCHEMA,)),
                ("direct_c7_result", (L37.C7_RESULT_SCHEMA,)),
                ("fusion_assurance", (ASSURANCE_SCHEMA,)),
                ("independent_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("logical_coordinate",
                 (N_LOGICAL_SCHEMA, F_LOGICAL_SCHEMA, R_LOGICAL_SCHEMA)),
                ("presentation_evidence", (L37.ADAPTER_SCHEMA,)),
                ("primary_claim", (L37.CLAIM_SCHEMA,)),
                ("primary_implementation", _PRIMARY_IMPLEMENTATION_SCHEMAS),
                ("primary_receipt", (IR.VERIFICATION_RECEIPT_SCHEMA,)),
                ("primary_successor_runtime", (L37.RUNTIME_SCHEMA,)),
                ("primary_support", (L37.SUPPORT_SCHEMA,)),
                ("semantic_subject", (L37.SEMANTIC_SUBJECT_SCHEMA,)),
            ), assurance),
    )
end

"""Validate the fixed predecessor plus twelve exact C6 descriptors."""
function validate_layer49_registry(registry;
                                   allow_terminal_superset::Bool = true)
    document = try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(document["registry_id"])
    expected_count = if registry_id == LAYER49_PROFILE_REGISTRY_ID
        49
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        85
    else
        _reject("layer-49 replay received an unbound registry")
    end
    length(document["body"]["profiles"]) == expected_count ||
        _reject("layer-49 registry has the wrong cardinality")
    descriptors = IR._descriptor_map(document)
    expected37 = L37._overlay_descriptors()
    for schema in sort(collect(L37._BASE30_SCHEMAS))
        descriptor = get(descriptors, schema, nothing)
        descriptor === nothing && _reject("registry omitted fixed-30 profile")
        try
            L37._validate_base30_descriptor(descriptor)
        catch error
            _reject("fixed-30 descriptor changed for " * schema * ": " *
                    sprint(showerror, error))
        end
    end
    for schema in sort(collect(L37._OVERLAY_SCHEMAS))
        get(descriptors, schema, nothing) == expected37[schema] ||
            _reject("layer-37 descriptor changed for " * schema)
    end
    expected_new = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected_new[schema] ||
            _reject("C6 successor descriptor changed for " * schema)
    end
    if registry_id == LAYER49_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER49_SCHEMAS ||
            _reject("native layer-49 registry has an extra profile")
    end
    document
end

function _content_addressed_body(document, schema, id_field, prefix, tag,
                                  body_fields)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", id_field, "body"),
        schema)
    object["schema"] == schema &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject(schema * " exact document header changed")
    body = _require_keys(object["body"], body_fields, schema * " body")
    object[id_field] == _document_id(prefix, tag, body) ||
        _reject(schema * " ID does not bind its complete body")
    body
end

function _validate_exact_runtime_v2(document)
    object = _require_keys(
        document, ("schema", "attestation_id", "observation_context", "body"),
        "exact Runtime v2")
    object["schema"] == EXACT_RUNTIME_V2_SCHEMA &&
        object["observation_context"] ==
            "cr1_successor_independent_c6_process" ||
        _reject("exact Runtime v2 context changed")
    surrogate = Dict{String,Any}(
        "schema" => IR.EXACT_RUNTIME_ATTESTATION_SCHEMA,
        "observation_context" => "first_positive_fresh_replay_process",
        "body" => _copy_exact(object["body"]),
    )
    prefix1 = Vector{UInt8}(codeunits(
        "autoTQFT\0exact-runtime-attestation@v1\0"))
    surrogate["attestation_id"] = "exact-runtime-attestation-sha256:" *
        _sha256(vcat(prefix1, IR.canonical_stream_bytes(Dict{String,Any}(
            "observation_context" => surrogate["observation_context"],
            "body" => surrogate["body"],
        ))))
    try
        IR._validate_exact_runtime_attestation(surrogate)
    catch error
        _reject("exact Runtime v2 body failed the fixed v1 semantics: " *
                sprint(showerror, error))
    end
    prefix2 = Vector{UInt8}(codeunits(
        "autoTQFT\0exact-runtime-attestation@v2\0"))
    payload = Dict{String,Any}(
        "observation_context" => object["observation_context"],
        "body" => object["body"],
    )
    expected = "exact-runtime-attestation-v2-sha256:" *
        _sha256(vcat(prefix2, IR.canonical_stream_bytes(payload)))
    object["attestation_id"] == expected ||
        _reject("exact Runtime v2 ID is stale")
    object
end

function _validate_identity(identity, schema, domain, label)
    try
        CI.validate_identity(
            identity; expected_domain = domain, expected_namespace = "LP")
    catch error
        _reject(label * " identity envelope is invalid: " *
                sprint(showerror, error))
    end
    occursin(r"\ALP2-sha256-[0-9a-f]{64}\z", identity["id"]) ||
        _reject(label * " identity has a non-LP2 address")
    get(identity["payload"], "schema", nothing) == schema ||
        _reject(label * " identity has the wrong payload profile")
    identity
end

function _validate_n_logical(identity)
    _validate_identity(identity, N_LOGICAL_SCHEMA, _N_DOMAIN, "logical N")
    payload = _require_keys(identity["payload"], (
        "schema", "artifact_profile", "basis_labels", "unit_label",
        "dual_labels", "coordinate_order", "fusion_convention",
        "value_language", "coefficients"), "logical N payload")
    payload["artifact_profile"] == _N_ARTIFACT_PROFILE &&
        payload["coordinate_order"] == _N_COORDINATE_ORDER &&
        payload["fusion_convention"] == _N_FUSION_CONVENTION &&
        payload["value_language"] == _N_VALUE_LANGUAGE ||
        _reject("logical N profile changed")
    labels_value = payload["basis_labels"]
    labels_value isa AbstractVector && !isempty(labels_value) &&
        all(label -> label isa AbstractString && !isempty(label), labels_value) ||
        _reject("logical N labels are invalid")
    labels = String.(labels_value)
    length(Set(labels)) == length(labels) &&
        payload["unit_label"] in labels ||
        _reject("logical N label/unit universe is invalid")
    dual = payload["dual_labels"]
    dual isa AbstractVector && length(dual) == length(labels) &&
        all(label -> label isa AbstractString && String(label) in labels, dual) ||
        _reject("logical N duality is not a total object-valued map")
    coefficients = payload["coefficients"]
    coefficients isa AbstractVector &&
        length(coefficients) == length(labels)^3 ||
        _reject("logical N tensor is not coordinate-complete")
    for value in coefficients
        _require_nonnegative_integer(value, "logical N coefficient")
    end
    identity
end

function _n_data(identity)
    _validate_n_logical(identity)
    payload = identity["payload"]
    labels = String.(payload["basis_labels"])
    rank = length(labels)
    multiplicities = Dict{NTuple{3,String},Int}()
    for (a, label_a) in enumerate(labels),
        (b, label_b) in enumerate(labels), (c, label_c) in enumerate(labels)
        value = payload["coefficients"][(a - 1) * rank^2 +
                                        (b - 1) * rank + c]
        value <= typemax(Int) ||
            _reject("logical N multiplicity exceeds addressable memory")
        multiplicities[(label_a, label_b, label_c)] = Int(value)
    end
    payload, multiplicities
end

_nv(multiplicities, a, b, c) = get(multiplicities, (a, b, c), 0)

function _fusion_space_bases(n_identity)
    payload, multiplicities = _n_data(n_identity)
    labels = String.(payload["basis_labels"])
    Any[
        Dict{String,Any}(
            "a" => a, "b" => b, "c" => c,
            "dimension" => multiplicities[(a, b, c)],
            "basis_indices" => collect(1:multiplicities[(a, b, c)]),
        )
        for a in labels for b in labels for c in labels
        if multiplicities[(a, b, c)] > 0
    ]
end

function _f_coordinate_universe(n_identity)
    payload, multiplicities = _n_data(n_identity)
    labels = String.(payload["basis_labels"])
    Tuple{String,String,String,String,String,Int,Int,String,Int,Int}[
        (a, b, c, d, e, alpha, beta, f, gamma, delta)
        for a in labels for b in labels for c in labels for d in labels
        for e in labels
        for alpha in 1:_nv(multiplicities, a, b, e)
        for beta in 1:_nv(multiplicities, e, c, d)
        for f in labels
        for gamma in 1:_nv(multiplicities, b, c, f)
        for delta in 1:_nv(multiplicities, a, f, d)
    ]
end

function _f_coordinate_key(entry)
    object = _require_keys(entry, (
        "a", "b", "c", "d", "e", "f", "alpha", "beta",
        "gamma", "delta", "value"), "logical F coordinate")
    for field in ("a", "b", "c", "d", "e", "f")
        object[field] isa AbstractString ||
            _reject("logical F coordinate label is not exact text")
    end
    indices = Int[]
    for field in ("alpha", "beta", "gamma", "delta")
        value = _require_positive_integer(
            object[field], "logical F " * field)
        value <= typemax(Int) ||
            _reject("logical F multiplicity index exceeds addressable memory")
        push!(indices, Int(value))
    end
    (
        String(object["a"]), String(object["b"]), String(object["c"]),
        String(object["d"]), String(object["e"]), indices[1], indices[2],
        String(object["f"]), indices[3], indices[4],
    )
end

function _f_strict_unit_value(key, unit)
    a, b, c, d, e, alpha, beta, f, gamma, delta = key
    a == unit && return Int(e == b && f == d && beta == gamma)
    b == unit && return Int(e == a && f == c && beta == delta)
    c == unit && return Int(e == d && f == b && alpha == delta)
    nothing
end

function _validate_f_logical(identity)
    _validate_identity(identity, F_LOGICAL_SCHEMA, _F_DOMAIN, "logical F")
    payload = _require_keys(identity["payload"], (
        "schema", "artifact_profile", "n_logical_presentation",
        "basis_labels", "unit_label", "dual_labels", "indexing_profile",
        "fusion_space_basis_profile", "fusion_space_bases",
        "source_path_order", "target_path_order", "associator_direction",
        "unit_reconstruction", "duality_rigidity_convention",
        "gauge_action", "value_language", "coordinate_order",
        "independent_nonunit_coordinate_count", "coordinates"),
        "logical F payload")
    payload["artifact_profile"] == _F_ARTIFACT_PROFILE &&
        payload["indexing_profile"] == _F_INDEXING_PROFILE &&
        payload["fusion_space_basis_profile"] == _FUSION_SPACE_BASIS &&
        payload["source_path_order"] == _F_SOURCE_PATH_ORDER &&
        payload["target_path_order"] == _F_TARGET_PATH_ORDER &&
        payload["associator_direction"] == _F_ASSOCIATOR_DIRECTION &&
        payload["unit_reconstruction"] == _F_UNIT_RECONSTRUCTION &&
        payload["duality_rigidity_convention"] == _F_DUALITY_RIGIDITY &&
        payload["gauge_action"] == _F_GAUGE_ACTION &&
        payload["value_language"] == _EXACT_VALUE_LANGUAGE &&
        payload["coordinate_order"] == _F_COORDINATE_ORDER ||
        _reject("logical F profile changed")
    parent = payload["n_logical_presentation"]
    _validate_n_logical(parent)
    n_payload = parent["payload"]
    payload["basis_labels"] == n_payload["basis_labels"] &&
        payload["unit_label"] == n_payload["unit_label"] &&
        payload["dual_labels"] == n_payload["dual_labels"] &&
        payload["fusion_space_bases"] == _fusion_space_bases(parent) ||
        _reject("logical F changed its exact N-parent data")
    universe = _f_coordinate_universe(parent)
    coordinates = payload["coordinates"]
    coordinates isa AbstractVector && length(coordinates) == length(universe) ||
        _reject("logical F coordinate universe changed cardinality")
    cache = Dict{Tuple,Bool}()
    unit = String(payload["unit_label"])
    nonunit_count = 0
    for (entry, expected_key) in zip(coordinates, universe)
        key = try
            _f_coordinate_key(entry)
        catch error
            _reject("logical F coordinate key is invalid: " *
                    sprint(showerror, error))
        end
        key == expected_key || _reject("logical F coordinate order/completeness changed")
        try
            IR._validate_exact_algnum(entry["value"], "logical F", cache)
        catch error
            _reject("logical F exact value is invalid: " * sprint(showerror, error))
        end
        fixed = _f_strict_unit_value(key, unit)
        if fixed === nothing
            nonunit_count += 1
        else
            entry["value"] == Dict{String,Any}("rat" => Any[fixed, 1]) ||
                _reject("logical F strict-unit closure changed")
        end
    end
    _require_nonnegative_integer(
        payload["independent_nonunit_coordinate_count"],
        "logical F independent-coordinate count") == nonunit_count ||
        _reject("logical F independent-coordinate count changed")
    identity
end

function _r_coordinate_universe(f_identity)
    _validate_f_logical(f_identity)
    n_identity = f_identity["payload"]["n_logical_presentation"]
    n_payload, multiplicities = _n_data(n_identity)
    labels = String.(n_payload["basis_labels"])
    Tuple{String,String,String,Int,Int}[
        (a, b, c, source_row, target_column)
        for a in labels for b in labels for c in labels
        for source_row in 1:_nv(multiplicities, a, b, c)
        for target_column in 1:_nv(multiplicities, b, a, c)
    ]
end

function _r_coordinate_key(entry)
    object = _require_keys(entry, (
        "a", "b", "c", "source_row", "target_column", "value"),
        "logical R coordinate")
    for field in ("a", "b", "c")
        object[field] isa AbstractString ||
            _reject("logical R coordinate label is not exact text")
    end
    source_row = _require_positive_integer(
        object["source_row"], "logical R source row")
    target_column = _require_positive_integer(
        object["target_column"], "logical R target column")
    source_row <= typemax(Int) && target_column <= typemax(Int) ||
        _reject("logical R multiplicity index exceeds addressable memory")
    (
        String(object["a"]), String(object["b"]), String(object["c"]),
        Int(source_row), Int(target_column),
    )
end

function _r_strict_unit_value(key, unit)
    a, b, _c, source_row, target_column = key
    (a == unit || b == unit) && return Int(source_row == target_column)
    nothing
end

function _braiding_blocks(f_identity)
    n_identity = f_identity["payload"]["n_logical_presentation"]
    n_payload, multiplicities = _n_data(n_identity)
    labels = String.(n_payload["basis_labels"])
    Any[
        Dict{String,Any}(
            "a" => a, "b" => b, "c" => c,
            "source_dimension" => _nv(multiplicities, a, b, c),
            "target_dimension" => _nv(multiplicities, b, a, c),
        )
        for a in labels for b in labels for c in labels
        if _nv(multiplicities, a, b, c) > 0 ||
           _nv(multiplicities, b, a, c) > 0
    ]
end

function _validate_r_logical(identity)
    _validate_identity(identity, R_LOGICAL_SCHEMA, _R_DOMAIN, "logical R")
    payload = _require_keys(identity["payload"], (
        "schema", "artifact_profile", "f_logical_presentation",
        "basis_labels", "unit_label", "dual_labels", "indexing_profile",
        "fusion_space_basis_profile", "fusion_space_bases",
        "source_basis_profile", "target_basis_profile",
        "braiding_direction", "unit_reconstruction", "gauge_action",
        "value_language", "coordinate_order", "braiding_blocks",
        "independent_nonunit_coordinate_count", "coordinates"),
        "logical R payload")
    payload["artifact_profile"] == _R_ARTIFACT_PROFILE &&
        payload["indexing_profile"] == _F_INDEXING_PROFILE &&
        payload["fusion_space_basis_profile"] == _FUSION_SPACE_BASIS &&
        payload["source_basis_profile"] == _R_SOURCE_BASIS &&
        payload["target_basis_profile"] == _R_TARGET_BASIS &&
        payload["braiding_direction"] == _R_BRAIDING_DIRECTION &&
        payload["unit_reconstruction"] == _R_UNIT_RECONSTRUCTION &&
        payload["gauge_action"] == _R_GAUGE_ACTION &&
        payload["value_language"] == _EXACT_VALUE_LANGUAGE &&
        payload["coordinate_order"] == _R_COORDINATE_ORDER ||
        _reject("logical R profile changed")
    parent = payload["f_logical_presentation"]
    _validate_f_logical(parent)
    n_parent = parent["payload"]["n_logical_presentation"]
    n_payload = n_parent["payload"]
    payload["basis_labels"] == n_payload["basis_labels"] &&
        payload["unit_label"] == n_payload["unit_label"] &&
        payload["dual_labels"] == n_payload["dual_labels"] &&
        payload["fusion_space_bases"] == _fusion_space_bases(n_parent) &&
        payload["braiding_blocks"] == _braiding_blocks(parent) ||
        _reject("logical R changed its exact F/N-parent data")
    universe = _r_coordinate_universe(parent)
    coordinates = payload["coordinates"]
    coordinates isa AbstractVector && length(coordinates) == length(universe) ||
        _reject("logical R coordinate universe changed cardinality")
    cache = Dict{Tuple,Bool}()
    unit = String(payload["unit_label"])
    nonunit_count = 0
    for (entry, expected_key) in zip(coordinates, universe)
        key = try
            _r_coordinate_key(entry)
        catch error
            _reject("logical R coordinate key is invalid: " *
                    sprint(showerror, error))
        end
        key == expected_key || _reject("logical R coordinate order/completeness changed")
        try
            IR._validate_exact_algnum(entry["value"], "logical R", cache)
        catch error
            _reject("logical R exact value is invalid: " * sprint(showerror, error))
        end
        fixed = _r_strict_unit_value(key, unit)
        if fixed === nothing
            nonunit_count += 1
        else
            entry["value"] == Dict{String,Any}("rat" => Any[fixed, 1]) ||
                _reject("logical R strict-unit closure changed")
        end
    end
    _require_nonnegative_integer(
        payload["independent_nonunit_coordinate_count"],
        "logical R independent-coordinate count") == nonunit_count ||
        _reject("logical R independent-coordinate count changed")
    identity
end

function _positive_n_rows(n_identity, token)
    payload, _multiplicities = _n_data(n_identity)
    labels = String.(payload["basis_labels"])
    rank = length(labels)
    rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = payload["coefficients"][(a - 1) * rank^2 +
                                        (b - 1) * rank + c]
        iszero(value) || push!(rows, Any[
            token[labels[a]], token[labels[b]], token[labels[c]], value])
    end
    rows
end

function _f_transport(logical_f)
    _validate_f_logical(logical_f)
    payload = logical_f["payload"]
    logical_n = payload["n_logical_presentation"]
    labels = String.(payload["basis_labels"])
    tokens = ["o" * string(index - 1) for index in eachindex(labels)]
    token = Dict(label => name for (label, name) in zip(labels, tokens))
    unit = String(payload["unit_label"])
    table = Dict{String,Any}()
    for entry in payload["coordinates"]
        entry["a"] == unit || entry["b"] == unit || entry["c"] == unit || begin
            key = join(vcat(
                [token[String(entry[field])]
                 for field in ("a", "b", "c", "d", "e", "f")],
                [string(entry[field])
                 for field in ("alpha", "beta", "gamma", "delta")]), "|")
            haskey(table, key) &&
                _reject("deterministic F transport repeats a coordinate")
            table[key] = _copy_exact(entry["value"])
        end
    end
    rows = _positive_n_rows(logical_n, token)
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => "cr1-independent-c6-parent-bound-f",
        "cat" => "candidate-independent-presentation",
        "labels" => tokens,
        "unit" => token[unit],
        "N" => rows,
        "F" => table,
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => all(row -> row[4] <= 1, rows),
    )
end

function _r_transport(logical_r, logical_f)
    _validate_r_logical(logical_r)
    _validate_f_logical(logical_f)
    payload = logical_r["payload"]
    payload["f_logical_presentation"] == logical_f ||
        _reject("deterministic R transport changed its exact F parent")
    document = _f_transport(logical_f)
    labels = String.(payload["basis_labels"])
    labels == String.(logical_f["payload"]["basis_labels"]) &&
        payload["unit_label"] == logical_f["payload"]["unit_label"] ||
        _reject("deterministic R/F label universes differ")
    token = Dict(label => name for (label, name) in
                 zip(labels, String.(document["labels"])))
    unit = String(payload["unit_label"])
    table = Dict{String,Any}()
    for entry in payload["coordinates"]
        entry["a"] == unit || entry["b"] == unit || begin
            key = join(vcat(
                [token[String(entry[field])] for field in ("a", "b", "c")],
                [string(entry[field])
                 for field in ("source_row", "target_column")]), "|")
            haskey(table, key) &&
                _reject("deterministic R transport repeats a coordinate")
            table[key] = _copy_exact(entry["value"])
        end
    end
    document["ring"] = "cr1-independent-c6-parent-bound-r"
    document["cat"] = "candidate-independent-braiding-presentation"
    document["R"] = table
    document
end

function _validate_transport(document, level, artifact_id, raw)
    try
        IR._validate_spec_v3(document)
    catch error
        _reject(level * " C6 transport is not an exact spec@v3: " *
                sprint(showerror, error))
    end
    expected_ring = "cr1-independent-c6-parent-bound-" * lowercase(level)
    expected_cat = level == "F" ?
        "candidate-independent-presentation" :
        "candidate-independent-braiding-presentation"
    labels = document["labels"]
    labels isa AbstractVector || _reject(level * " transport labels changed")
    expected_labels = ["o" * string(index - 1) for index in eachindex(labels)]
    labels == expected_labels &&
        document["indexing"] == "multiplicity@v2" &&
        document["ring"] == expected_ring &&
        document["cat"] == expected_cat &&
        document["unit"] in labels &&
        document["unrecognised"] == Any[] &&
        document["multiplicity_free"] === true &&
        (level != "F" || isempty(document["R"])) ||
        _reject(level * " C6 transport crossed its historical fixed profile")
    positions = Dict(String(label) => index for (index, label) in enumerate(labels))
    rows = document["N"]
    rows isa AbstractVector || _reject(level * " transport N is not an array")
    keys = Tuple{Int,Int,Int}[]
    for row in rows
        row isa AbstractVector && length(row) == 4 ||
            _reject(level * " transport fusion row is malformed")
        all(label -> label isa AbstractString && haskey(positions, String(label)),
            row[1:3]) || _reject(level * " transport fusion row uses an unknown label")
        _require_positive_integer(row[4], level * " transport multiplicity")
        push!(keys, (positions[String(row[1])], positions[String(row[2])],
                     positions[String(row[3])]))
    end
    keys == sort(keys) && length(keys) == length(unique(keys)) ||
        _reject(level * " transport fusion rows are not canonical")
    prefix = "cr1-independent-c6-" * lowercase(level) * "-transport-sha256-"
    artifact_id == prefix * _sha256(raw) ||
        _reject(level * " transport address differs from its canonical bytes")
    document
end

function _component_schema(logical_name)
    if endswith(logical_name, ".jl")
        return "julia-source@v1", "text/plain"
    elseif endswith(logical_name, ".json") &&
            (occursin("/schemas/", logical_name) ||
             endswith(logical_name, ".schema.json"))
        return "json-schema-source@v1", "application/json"
    elseif endswith(logical_name, ".json")
        return "json-document-source@v1", "application/json"
    elseif endswith(logical_name, ".py")
        return "python-source@v1", "text/plain"
    end
    "implementation-source@v1", "text/plain"
end

const _IMPLEMENTATION_BODY_FIELDS = (
    "authority", "implementation_profile", "components",
    "primary_verify_jl_imported", "shared_exact_number_substrate_only",
    "route_binder_is_a_separate_component",
    "complete_f_coordinate_universe_checked",
    "complete_r_coordinate_universe_checked_when_requested",
    "unknown_coordinates_selected", "solver_invoked",
    "solution_family_exhaustion_authority", "equivalence_authority",
    "global_quotient_authority", "category_identity_authority",
    "admission_authority", "writer_authority", "product_authority",
)

function _validate_implementation(document)
    body = _content_addressed_body(
        document, IMPLEMENTATION_SCHEMA, "implementation_id",
        _IMPLEMENTATION_PREFIX, _IMPLEMENTATION_TAG,
        _IMPLEMENTATION_BODY_FIELDS)
    body["authority"] == _IMPLEMENTATION_AUTHORITY &&
        body["implementation_profile"] ==
            "exact-adapter-bound-matrix-f-or-full-fr-independent@v1" &&
        body["primary_verify_jl_imported"] === false &&
        body["shared_exact_number_substrate_only"] === true &&
        body["route_binder_is_a_separate_component"] === true &&
        body["complete_f_coordinate_universe_checked"] === true &&
        body["complete_r_coordinate_universe_checked_when_requested"] === true ||
        _reject("C6 implementation mathematical boundary changed")
    _require_false_fields(body, (
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_authority", "equivalence_authority",
        "global_quotient_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority"),
        "C6 implementation")
    rows = body["components"]
    rows isa AbstractVector && length(rows) == length(_COMPONENT_FILES) ||
        _reject("C6 implementation component universe changed")
    names = String[]
    for row in rows
        item = _require_keys(row, ("logical_name", "artifact"),
                             "C6 implementation component")
        item["logical_name"] isa AbstractString ||
            _reject("C6 implementation logical name is invalid")
        logical_name = String(item["logical_name"])
        push!(names, logical_name)
        schema, media = _component_schema(logical_name)
        reference = _require_reference(
            item["artifact"], schema, "C6 implementation component";
            media_type = media)
        expected_id = "cr1-independent-c6-component-sha256-" * _sha256(
            IR.canonical_stream_bytes(Any[
                "autotqft-cr1-independent-c6-component@v1",
                logical_name, reference["sha256"],
            ]))
        reference["artifact_id"] == expected_id ||
            _reject("C6 implementation component identity changed")
    end
    names == _COMPONENT_FILES ||
        _reject("C6 implementation component names/order changed")
    document
end

function _implementation_occurrences(document, artifact_id)
    _validate_implementation(document)
    IR.DependencyOccurrence[
        _occurrence(
            artifact_id, "c6_component",
            "component-" * lpad(string(index - 1), 8, '0'),
            row["artifact"])
        for (index, row) in enumerate(document["body"]["components"])
    ]
end

function _validate_runtime_common(document, schema, id_field, prefix, tag,
                                  authority, registry_id, base_field,
                                  base_schema, component_role;
                                  execution_runtime_schema = nothing)
    fields = String[
        "activation", "authority", base_field,
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "category_algebra_recomputed", "scientific_authority",
        "category_identity_authority", "equivalence_authority",
        "admission_authority", "current_view_authority",
        "released_authority", "writer_authority", "product_authority",
    ]
    execution_runtime_schema === nothing ||
        push!(fields, "execution_runtime_schema")
    body = _content_addressed_body(
        document, schema, id_field, prefix, tag, Tuple(fields))
    body["activation"] == "release-candidate" &&
        body["authority"] == authority &&
        body["profile_registry"] == Dict{String,Any}(
            "schema" => IR.PROFILE_REGISTRY_SCHEMA,
            "registry_id" => registry_id) &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["category_algebra_recomputed"] === false ||
        _reject(schema * " crossed its fixed runtime boundary")
    execution_runtime_schema === nothing ||
        body["execution_runtime_schema"] == execution_runtime_schema ||
        _reject(schema * " execution-runtime schema changed")
    _require_reference(body[base_field], base_schema, schema * " base")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        schema * " effective component registry")
    try
        CI.validate_identity(
            body["profile_component_binding"];
            expected_namespace = "VC")
    catch error
        _reject(schema * " profile-component binding is invalid: " *
                sprint(showerror, error))
    end
    rows = body["components"]
    rows isa AbstractVector || _reject(schema * " component list is invalid")
    names = String[]
    for row in rows
        item = _require_keys(row, ("logical_name", "artifact"),
                             schema * " component")
        item["logical_name"] isa AbstractString ||
            _reject(schema * " component name is invalid")
        push!(names, String(item["logical_name"]))
        _require_source_reference(item["artifact"], schema * " component")
    end
    names == sort(unique(names)) ||
        _reject(schema * " source list is not canonical")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, schema)
    body, component_role
end

function _validate_c6_runtime(document)
    _validate_runtime_common(
        document, C6_RUNTIME_SCHEMA, "runtime_id", _C6_RUNTIME_PREFIX,
        _C6_RUNTIME_TAG, _C6_RUNTIME_AUTHORITY, LAYER47_PROFILE_REGISTRY_ID,
        "base_successor_runtime_contract", L37.RUNTIME_SCHEMA,
        "c6_profile_component";
        execution_runtime_schema = EXACT_RUNTIME_V2_SCHEMA)
    document
end

function _validate_assurance_runtime(document)
    _validate_runtime_common(
        document, ASSURANCE_RUNTIME_SCHEMA, "runtime_id",
        _ASSURANCE_RUNTIME_PREFIX, _ASSURANCE_RUNTIME_TAG,
        _ASSURANCE_RUNTIME_AUTHORITY, LAYER49_PROFILE_REGISTRY_ID,
        "base_c6_profile_runtime_contract", C6_RUNTIME_SCHEMA,
        "assurance_profile_component")
    document
end

function _runtime_occurrences(document, artifact_id, assurance::Bool)
    if assurance
        _validate_assurance_runtime(document)
        body = document["body"]
        rows = Any[
            ("base_c6_profile_runtime", "base-c6-profile-runtime",
             body["base_c6_profile_runtime_contract"]),
            ("effective_component_registry", "effective-component-registry",
             body["effective_component_registry"]),
        ]
        append!(rows, Any[
            ("assurance_profile_component",
             "component-" * lpad(string(index - 1), 8, '0'),
             row["artifact"])
            for (index, row) in enumerate(body["components"])])
    else
        _validate_c6_runtime(document)
        body = document["body"]
        rows = Any[
            ("base_successor_runtime", "base-successor-runtime",
             body["base_successor_runtime_contract"]),
            ("effective_component_registry", "effective-component-registry",
             body["effective_component_registry"]),
        ]
        append!(rows, Any[
            ("c6_profile_component",
             "component-" * lpad(string(index - 1), 8, '0'),
             row["artifact"])
            for (index, row) in enumerate(body["components"])])
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _levels_for_kernel(route, level)
    route == "a1_symmetry" || level == "R" ?
        (("F", "R"), ("N", "F", "R"), ("F", "R")) :
        (("F",), ("N", "F"), ("F",))
end

function _validate_level_rows(rows, expected_levels, value_field, label)
    rows isa AbstractVector || _reject(label * " rows are not an array")
    levels = String[]
    for row in rows
        item = _require_keys(row, ("level", value_field), label * " row")
        item["level"] isa AbstractString || _reject(label * " level is invalid")
        push!(levels, String(item["level"]))
    end
    Tuple(levels) == Tuple(expected_levels) || _reject(label * " rows changed")
    rows
end

function _validate_math_stage(stage, label)
    object = _require_keys(stage, ("outcome", "detail"), label)
    object["outcome"] in _RECEIPT_OUTCOMES &&
        object["detail"] isa AbstractString && !isempty(object["detail"]) ||
        _reject(label * " is malformed")
    object
end

function _validate_math_result(result, profile)
    object = _require_keys(result, (
        "schema", "scope", "categorical_profile", "indexing", "contract",
        "fusion", "braided", "outcome", "detail",
        "primary_verifier_imported", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "solution_family_exhaustion_computed", "equivalence_computed",
        "global_quotient_computed", "category_identity_computed",
        "admission_computed", "writer_invoked"), "C6 math result")
    object["schema"] ==
            "scientific-cr1-independent-c6-math-result@v1-candidate" &&
        object["scope"] == _MATH_SCOPE &&
        object["categorical_profile"] == profile &&
        object["indexing"] in ("multiplicity@v2", "UNKNOWN") &&
        object["outcome"] in _RECEIPT_OUTCOMES &&
        object["detail"] isa AbstractString && !isempty(object["detail"]) ||
        _reject("C6 math-result contract changed")
    _require_false_fields(object, (
        "primary_verifier_imported", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "solution_family_exhaustion_computed", "equivalence_computed",
        "global_quotient_computed", "category_identity_computed",
        "admission_computed", "writer_invoked"), "C6 math result")
    contract = _validate_math_stage(object["contract"], "C6 contract stage")
    if contract["outcome"] != "PROVED"
        object["fusion"] === nothing && object["braided"] === nothing &&
            object["outcome"] == contract["outcome"] ||
            _reject("C6 math continued after contract failure")
        return object
    end
    object["indexing"] == "multiplicity@v2" && object["fusion"] !== nothing ||
        _reject("C6 math omitted its fusion stage")
    fusion = _validate_math_stage(object["fusion"], "C6 fusion stage")
    if fusion["outcome"] != "PROVED"
        object["braided"] === nothing &&
            object["outcome"] == fusion["outcome"] ||
            _reject("C6 math continued after fusion failure")
        return object
    end
    if profile == "fusion_category"
        object["braided"] === nothing && object["outcome"] == "PROVED" ||
            _reject("fusion C6 math crossed into braiding")
    else
        object["braided"] !== nothing ||
            _reject("braided C6 math omitted its braided stage")
        braided = _validate_math_stage(object["braided"], "C6 braided stage")
        object["outcome"] == braided["outcome"] ||
            _reject("C6 math outcome differs from its braided stage")
    end
    object
end

const _KERNEL_BODY_FIELDS = (
    "scope", "route", "requested_level", "adapter_records",
    "primary_evidence", "logical_coordinates", "transports",
    "runtime_contract", "implementation", "math_result",
    "shared_route_execution", "fresh_process",
    "primary_receipts_consumed", "complete_coordinate_projection_consumed",
    "primary_verifier_imported", "unknown_coordinates_selected",
    "solver_invoked", "solution_family_exhaustion_computed",
    "equivalence_computed", "category_identity_computed",
    "admission_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_kernel(document)
    body = _content_addressed_body(
        document, KERNEL_SCHEMA, "kernel_id", _KERNEL_PREFIX, _KERNEL_TAG,
        _KERNEL_BODY_FIELDS)
    route = body["route"]
    level = body["requested_level"]
    body["scope"] == _KERNEL_SCOPE &&
        route in ("scalar_category", "a1_symmetry") &&
        level in ("F", "R") || _reject("C6 kernel route contract changed")
    adapter_levels, logical_levels, transport_levels =
        _levels_for_kernel(route, level)
    adapters = _validate_level_rows(
        body["adapter_records"], adapter_levels, "record", "C6 adapter")
    primary = body["primary_evidence"]
    primary isa AbstractVector || _reject("C6 primary rows are not an array")
    primary_levels = String[]
    for row in primary
        item = _require_keys(row, (
            "level", "receipt", "source_presentation", "implementation"),
            "C6 primary evidence")
        item["level"] isa AbstractString ||
            _reject("C6 primary evidence level is invalid")
        push!(primary_levels, String(item["level"]))
        _require_reference(item["receipt"], IR.VERIFICATION_RECEIPT_SCHEMA,
                           "C6 primary receipt")
        _require_reference(item["source_presentation"],
                           _PRIMARY_PRESENTATION_SCHEMAS,
                           "C6 primary presentation")
        _require_reference(item["implementation"],
                           _PRIMARY_IMPLEMENTATION_SCHEMAS,
                           "C6 primary implementation")
    end
    Tuple(primary_levels) == Tuple(adapter_levels) ||
        _reject("C6 primary evidence levels changed")
    logical = _validate_level_rows(
        body["logical_coordinates"], logical_levels, "presentation",
        "C6 logical coordinate")
    transports = _validate_level_rows(
        body["transports"], transport_levels, "transport", "C6 transport")
    for row in adapters
        _require_reference(row["record"], L37.ADAPTER_SCHEMA,
                           "C6 adapter record")
    end
    logical_schemas = Dict(
        "N" => N_LOGICAL_SCHEMA, "F" => F_LOGICAL_SCHEMA,
        "R" => R_LOGICAL_SCHEMA)
    for row in logical
        _require_reference(row["presentation"], logical_schemas[row["level"]],
                           "C6 logical coordinate")
    end
    for row in transports
        _require_reference(row["transport"],
                           row["level"] == "F" ? F_TRANSPORT_SCHEMA :
                           R_TRANSPORT_SCHEMA, "C6 transport")
    end
    _require_reference(body["runtime_contract"], EXACT_RUNTIME_V2_SCHEMA,
                       "C6 exact Runtime")
    _require_reference(body["implementation"], IMPLEMENTATION_SCHEMA,
                       "C6 implementation")
    _validate_math_result(
        body["math_result"],
        level == "F" ? "fusion_category" : "braided_fusion_category")
    body["shared_route_execution"] === (route == "a1_symmetry") &&
        body["fresh_process"] === true &&
        body["primary_receipts_consumed"] === true &&
        body["complete_coordinate_projection_consumed"] === true ||
        _reject("C6 kernel execution evidence changed")
    _require_false_fields(body, (
        "primary_verifier_imported", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_computed",
        "equivalence_computed", "category_identity_computed",
        "admission_authority", "released_authority", "writer_authority",
        "product_authority"), "C6 kernel")
    document
end

function _kernel_reference_rows(body)
    rows = Any[
        ("c6_runtime", "runtime", body["runtime_contract"]),
        ("c6_implementation", "implementation", body["implementation"]),
    ]
    append!(rows, Any[
        ("adapter_record", "adapter-" * lpad(string(index - 1), 8, '0'),
         row["record"])
        for (index, row) in enumerate(body["adapter_records"])])
    append!(rows, Any[
        ("primary_receipt",
         "primary-" * lpad(string(index - 1), 8, '0') * "-receipt",
         row["receipt"])
        for (index, row) in enumerate(body["primary_evidence"])])
    append!(rows, Any[
        ("primary_source_presentation",
         "primary-" * lpad(string(index - 1), 8, '0') * "-source",
         row["source_presentation"])
        for (index, row) in enumerate(body["primary_evidence"])])
    append!(rows, Any[
        ("primary_implementation",
         "primary-" * lpad(string(index - 1), 8, '0') * "-implementation",
         row["implementation"])
        for (index, row) in enumerate(body["primary_evidence"])])
    append!(rows, Any[
        ("logical_coordinate", "logical-" * lpad(string(index - 1), 8, '0'),
         row["presentation"])
        for (index, row) in enumerate(body["logical_coordinates"])])
    append!(rows, Any[
        ("matrix_transport", "transport-" * lpad(string(index - 1), 8, '0'),
         row["transport"])
        for (index, row) in enumerate(body["transports"])])
    rows
end

function _kernel_occurrences(document, artifact_id)
    _validate_kernel(document)
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in
            _kernel_reference_rows(document["body"])]
end

const _WRAPPER_BODY_FIELDS = (
    "activation", "authority", "scope", "route", "level",
    "embedded_receipt", "embedded_receipt_reference", "kernel",
    "adapter_records", "primary_evidence", "logical_coordinates",
    "transports", "runtime_contract", "implementation",
    "closure_runtime_contract", "component_closure",
    "fusion_independent_receipt", "receipt_outcome",
    "embedded_receipt_is_separate_closure_artifact",
    "independent_mathematical_replay_consumed",
    "assurance_composite_computed", "category_algebra_recomputed",
    "solution_family_exhaustion_computed", "equivalence_computed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_c6_embedded_receipt(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "C6 embedded verification receipt")
    object["schema"] == IR.VERIFICATION_RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("C6 embedded verification-receipt header changed")
    body = _require_keys(object["body"], (
        "authority", "verifier_role", "verification_scope", "subject",
        "proposition_profile", "verification_route_profile",
        "runtime_contract", "implementation", "component_closure",
        "parent_receipt_ids", "parent_implementation_ids", "predicate_plan",
        "execution_trace", "outcome", "reuse_key", "fresh_process",
        "reuse_collision_policy", "independent_from_parent",
        "repeated_same_implementation_counts_as_independent",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "search_authority", "admission_authority",
        "writer_authority", "product_authority"),
        "C6 embedded verification receipt body")
    body["authority"] ==
        "scoped_exact_candidate_receipt_no_admission_no_writer_no_product" ||
        _reject("C6 embedded receipt authority changed")
    role = body["verifier_role"]
    scope = body["verification_scope"]
    role isa AbstractString && scope isa AbstractString &&
        haskey(IR._ROLE_SCOPES, String(role)) &&
        String(scope) in IR._ROLE_SCOPES[String(role)] ||
        _reject("C6 embedded verifier role/scope differ")
    role = String(role)
    scope = String(scope)
    body["outcome"] isa AbstractString &&
        String(body["outcome"]) in IR._RECEIPT_OUTCOMES ||
        _reject("C6 embedded receipt outcome is unknown")
    outcome = String(body["outcome"])
    try
        IR._require_profile(
            body["proposition_profile"], "C6 receipt proposition")
        IR._require_profile(
            body["verification_route_profile"], "C6 receipt route")
    catch error
        _reject("C6 embedded receipt profile is invalid: " *
                sprint(showerror, error))
    end
    IR.validate_artifact_reference(body["subject"])
    _require_reference(body["runtime_contract"], EXACT_RUNTIME_V2_SCHEMA,
                       "C6 embedded receipt Runtime")
    implementation = _require_reference(
        body["implementation"], IMPLEMENTATION_SCHEMA,
        "C6 embedded receipt implementation")
    components = body["component_closure"]
    components isa AbstractVector && !isempty(components) ||
        _reject("C6 embedded receipt component closure is empty")
    component_ids = String[]
    for reference in components
        _require_source_reference(reference, "C6 embedded receipt component")
        push!(component_ids, String(reference["artifact_id"]))
    end
    component_ids == sort(unique(component_ids)) ||
        _reject("C6 embedded component closure is not canonical")
    parents = body["parent_receipt_ids"]
    parents isa AbstractVector && all(value ->
        value isa AbstractString && occursin(IR._RECEIPT_ID_RE, String(value)),
        parents) || _reject("C6 embedded parent receipt IDs are invalid")
    parent_ids = String.(parents)
    parent_ids == sort(unique(parent_ids)) ||
        _reject("C6 embedded parent receipt IDs are not canonical")
    parent_implementations = body["parent_implementation_ids"]
    parent_implementations isa AbstractVector && all(value ->
        value isa AbstractString && occursin(IR._ARTIFACT_ID_RE, String(value)),
        parent_implementations) ||
        _reject("C6 embedded parent implementation IDs are invalid")
    parent_implementation_ids = String.(parent_implementations)
    parent_implementation_ids == sort(unique(parent_implementation_ids)) ||
        _reject("C6 embedded parent implementation IDs are not canonical")
    body["fresh_process"] isa Bool &&
        body["independent_from_parent"] isa Bool ||
        _reject("C6 embedded process-independence flags are invalid")
    body["reuse_collision_policy"] ==
        "sha256_address_hit_requires_exact_artifact_byte_comparison" ||
        _reject("C6 embedded receipt collision policy changed")
    _require_false_fields(body, (
        "repeated_same_implementation_counts_as_independent",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "search_authority", "admission_authority",
        "writer_authority", "product_authority"), "C6 embedded receipt")
    if role == "independent_exact_replay"
        length(parent_ids) == 1 &&
            length(parent_implementation_ids) == length(parent_ids) &&
            body["independent_from_parent"] === true &&
            body["fresh_process"] === true ||
            _reject("C6 embedded independent replay lacks parent accounting")
        implementation["artifact_id"] in parent_implementation_ids &&
            _reject("C6 embedded receipt repeated its parent implementation")
    else
        body["independent_from_parent"] === false ||
            _reject("C6 embedded non-independent receipt asserted independence")
        role != "assurance_composite_exact_replay" &&
            !isempty(parent_implementation_ids) &&
            _reject("C6 embedded non-independent receipt retained comparison")
    end
    role == "assurance_composite_exact_replay" &&
        (length(parent_ids) < 2 ||
         length(parent_implementation_ids) != length(parent_ids)) &&
        _reject("C6 embedded assurance lacks complete evidence paths")
    role == "primary_exact" && !isempty(parent_ids) &&
        _reject("C6 embedded primary receipt acquired a parent")
    role == "dependent_exact" && isempty(parent_ids) &&
        _reject("C6 embedded dependent receipt lacks a parent")
    scope == "exact_presentation_pair" && length(parent_ids) != 2 &&
        _reject("C6 embedded presentation pair does not bind two parents")
    scope in ("declared_solution_family", "global_presentation_quotient") &&
        isempty(parent_ids) &&
        _reject("C6 embedded family receipt lacks presentation parents")
    scope == "state_release_accounting" && isempty(parent_ids) &&
        _reject("C6 embedded state receipt lacks input receipts")
    plan = try
        IR._validate_predicate_plan(body["predicate_plan"], scope)
    catch error
        _reject("C6 embedded predicate plan is invalid: " *
                sprint(showerror, error))
    end
    try
        IR._validate_execution_trace(body["execution_trace"], plan, outcome)
    catch error
        _reject("C6 embedded execution trace is invalid: " *
                sprint(showerror, error))
    end
    body["reuse_key"] == IR._verification_reuse_key(body) ||
        _reject("C6 embedded reuse key omits a complete binding")
    object["receipt_id"] == IR._execution_contract_id(
        IR.VERIFICATION_RECEIPT_SCHEMA, body) ||
        _reject("C6 embedded receipt content identifier is stale")
    object
end

function _validate_wrapper(document)
    body = _content_addressed_body(
        document, WRAPPER_SCHEMA, "c6_receipt_id", _WRAPPER_PREFIX,
        _WRAPPER_TAG, _WRAPPER_BODY_FIELDS)
    route = body["route"]
    level = body["level"]
    body["activation"] == "proposal-only" &&
        body["authority"] == _WRAPPER_AUTHORITY &&
        body["scope"] == _WRAPPER_SCOPE &&
        route in ("scalar_category", "a1_symmetry") &&
        level in ("F", "R") ||
        _reject("C6 wrapper route contract changed")
    receipt = try
        _validate_c6_embedded_receipt(body["embedded_receipt"])
    catch error
        _reject("C6 wrapper embedded receipt is invalid: " *
                sprint(showerror, error))
    end
    receipt_raw = IR.canonical_stream_bytes(receipt)
    receipt_reference = _artifact_reference(
        receipt["receipt_id"], IR.VERIFICATION_RECEIPT_SCHEMA, receipt_raw)
    body["embedded_receipt_reference"] == receipt_reference &&
        receipt["body"]["verifier_role"] == "independent_exact_replay" &&
        receipt["body"]["outcome"] == body["receipt_outcome"] ||
        _reject("C6 wrapper changed its embedded receipt")
    _require_reference(body["kernel"], KERNEL_SCHEMA, "C6 wrapper kernel")
    adapter_levels, logical_levels, transport_levels =
        _levels_for_kernel(route, level)
    adapters = _validate_level_rows(
        body["adapter_records"], adapter_levels, "record",
        "C6 wrapper adapter")
    primary = body["primary_evidence"]
    primary isa AbstractVector || _reject("C6 wrapper primary rows changed")
    primary_levels = String[]
    for row in primary
        item = _require_keys(row, (
            "level", "receipt", "source_presentation", "implementation"),
            "C6 wrapper primary evidence")
        item["level"] isa AbstractString ||
            _reject("C6 wrapper primary level is invalid")
        push!(primary_levels, String(item["level"]))
    end
    Tuple(primary_levels) == Tuple(adapter_levels) ||
        _reject("C6 wrapper primary levels changed")
    _validate_level_rows(
        body["logical_coordinates"], logical_levels, "presentation",
        "C6 wrapper logical coordinate")
    _validate_level_rows(
        body["transports"], transport_levels, "transport",
        "C6 wrapper transport")
    for (_role, _occurrence_name, reference) in _kernel_reference_rows(body)
        IR.validate_artifact_reference(reference)
    end
    _require_reference(body["runtime_contract"], EXACT_RUNTIME_V2_SCHEMA,
                       "C6 wrapper exact Runtime")
    _require_reference(body["implementation"], IMPLEMENTATION_SCHEMA,
                       "C6 wrapper implementation")
    _require_reference(body["closure_runtime_contract"], C6_RUNTIME_SCHEMA,
                       "C6 wrapper profile Runtime")
    components = body["component_closure"]
    components isa AbstractVector ||
        _reject("C6 wrapper component closure is invalid")
    component_ids = String[]
    for reference in components
        _require_source_reference(reference, "C6 wrapper component")
        push!(component_ids, String(reference["artifact_id"]))
    end
    component_ids == sort(unique(component_ids)) ||
        _reject("C6 wrapper component closure is not canonical")
    if level == "F"
        body["fusion_independent_receipt"] === nothing ||
            _reject("F C6 wrapper acquired an F parent")
    else
        _require_reference(
            body["fusion_independent_receipt"], WRAPPER_SCHEMA,
            "R C6 wrapper F parent")
    end
    receipt_body = receipt["body"]
    proposition = level == "F" ?
        "fusion-category-validity@v1" :
        "braided-fusion-category-validity@v1"
    verification_route = level == "F" ?
        "cr1-adapter-bound-independent-matrix-fusion@v1" :
        "cr1-adapter-bound-independent-matrix-braided@v1"
    current_primary = only(row for row in primary if row["level"] == level)
    evidence = Any[
        reference for trace in receipt_body["execution_trace"]
        for reference in trace["evidence_artifacts"]]
    receipt_body["proposition_profile"] == proposition &&
        receipt_body["verification_route_profile"] == verification_route &&
        receipt_body["subject"] == current_primary["source_presentation"] &&
        receipt_body["runtime_contract"] == body["runtime_contract"] &&
        receipt_body["implementation"] == body["implementation"] &&
        receipt_body["component_closure"] == components &&
        receipt_body["parent_receipt_ids"] ==
            Any[current_primary["receipt"]["artifact_id"]] &&
        receipt_body["parent_implementation_ids"] ==
            Any[current_primary["implementation"]["artifact_id"]] &&
        !isempty(evidence) && all(reference -> reference == body["kernel"], evidence) ||
        _reject("C6 wrapper receipt-to-dependency join changed")
    body["embedded_receipt_is_separate_closure_artifact"] === false &&
        body["independent_mathematical_replay_consumed"] === true &&
        body["assurance_composite_computed"] === false &&
        body["category_algebra_recomputed"] === false &&
        body["solution_family_exhaustion_computed"] === false &&
        body["equivalence_computed"] === false ||
        _reject("C6 wrapper crossed its evidence-only boundary")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "C6 wrapper")
    document
end

function _wrapper_occurrences(document, artifact_id)
    _validate_wrapper(document)
    body = document["body"]
    rows = Any[
        ("c6_kernel", "kernel", body["kernel"]),
        ("c6_runtime", "runtime", body["runtime_contract"]),
        ("c6_implementation", "implementation", body["implementation"]),
        ("c6_profile_runtime", "profile-runtime",
         body["closure_runtime_contract"]),
    ]
    append!(rows, Any[
        ("c6_component", "component-" * lpad(string(index - 1), 8, '0'),
         reference)
        for (index, reference) in enumerate(body["component_closure"])])
    append!(rows, _kernel_reference_rows(body)[3:end])
    if body["fusion_independent_receipt"] !== nothing
        push!(rows, (
            "fusion_c6_wrapper", "fusion-independent-receipt",
            body["fusion_independent_receipt"]))
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

const _ASSURANCE_PROFILES = Dict(
    "F" => "fusion-category-primary-and-independent-exact-agreement@v1",
    "R" => "braided-fusion-category-primary-and-independent-exact-agreement@v1",
)
const _ASSURANCE_PROPOSITIONS = Dict(
    "F" => "fusion_category", "R" => "braided_fusion_category")

const _ASSURANCE_BODY_FIELDS = (
    "activation", "authority", "scope", "route", "level",
    "assurance_profile", "assurance_runtime", "primary_successor_runtime",
    "c6_profile_runtime", "primary_claim", "primary_support",
    "direct_c7_result", "semantic_subject", "presentation_evidence",
    "primary_receipt", "primary_implementation", "c6_wrapper",
    "independent_implementation", "independent_receipt_id",
    "logical_coordinates", "fusion_assurance", "asserted_proposition",
    "primary_outcome", "independent_outcome",
    "primary_claim_resolved_validation_performed",
    "independent_wrapper_resolved_validation_performed",
    "exact_cross_lane_agreement", "independent_mathematical_replay_consumed",
    "native_compact_n_context_consumed", "admission_eligible",
    "assurance_fold_recomputed_c7", "category_algebra_recomputed",
    "solution_family_exhaustion_computed", "global_quotient_computed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_assurance(document)
    body = _content_addressed_body(
        document, ASSURANCE_SCHEMA, "assurance_id", _ASSURANCE_PREFIX,
        _ASSURANCE_TAG, _ASSURANCE_BODY_FIELDS)
    route = body["route"]
    level = body["level"]
    body["activation"] == "proposal-only" &&
        body["authority"] == _ASSURANCE_AUTHORITY &&
        body["scope"] == _ASSURANCE_SCOPE &&
        route in ("scalar_category", "a1_symmetry") &&
        level in ("F", "R") &&
        body["assurance_profile"] == _ASSURANCE_PROFILES[level] &&
        body["asserted_proposition"] == _ASSURANCE_PROPOSITIONS[level] &&
        body["primary_outcome"] == "PROVED" &&
        body["independent_outcome"] == "PROVED" ||
        _reject("C6 assurance route/proposition changed")
    fields = (
        ("assurance_runtime", ASSURANCE_RUNTIME_SCHEMA),
        ("primary_successor_runtime", L37.RUNTIME_SCHEMA),
        ("c6_profile_runtime", C6_RUNTIME_SCHEMA),
        ("primary_claim", L37.CLAIM_SCHEMA),
        ("primary_support", L37.SUPPORT_SCHEMA),
        ("direct_c7_result", L37.C7_RESULT_SCHEMA),
        ("semantic_subject", L37.SEMANTIC_SUBJECT_SCHEMA),
        ("presentation_evidence", L37.ADAPTER_SCHEMA),
        ("primary_receipt", IR.VERIFICATION_RECEIPT_SCHEMA),
        ("primary_implementation", _PRIMARY_IMPLEMENTATION_SCHEMAS),
        ("c6_wrapper", WRAPPER_SCHEMA),
        ("independent_implementation", IMPLEMENTATION_SCHEMA),
    )
    for (field, schemas) in fields
        _require_reference(body[field], schemas, "C6 assurance " * field)
    end
    expected_levels = route == "a1_symmetry" || level == "R" ?
        ("N", "F", "R") : ("N", "F")
    logical = _validate_level_rows(
        body["logical_coordinates"], expected_levels, "presentation",
        "C6 assurance logical coordinate")
    logical_schemas = Dict(
        "N" => N_LOGICAL_SCHEMA, "F" => F_LOGICAL_SCHEMA,
        "R" => R_LOGICAL_SCHEMA)
    for row in logical
        _require_reference(row["presentation"], logical_schemas[row["level"]],
                           "C6 assurance logical coordinate")
    end
    if level == "F"
        body["fusion_assurance"] === nothing ||
            _reject("F assurance acquired an F parent")
    else
        _require_reference(body["fusion_assurance"], ASSURANCE_SCHEMA,
                           "R assurance F parent")
    end
    body["independent_receipt_id"] isa AbstractString &&
        !isempty(body["independent_receipt_id"]) ||
        _reject("C6 assurance independent receipt ID is absent")
    for field in (
            "primary_claim_resolved_validation_performed",
            "independent_wrapper_resolved_validation_performed",
            "exact_cross_lane_agreement",
            "independent_mathematical_replay_consumed")
        body[field] === true || _reject("C6 assurance omitted " * field)
    end
    for field in (
            "native_compact_n_context_consumed", "admission_eligible",
            "assurance_fold_recomputed_c7", "category_algebra_recomputed",
            "solution_family_exhaustion_computed", "global_quotient_computed")
        body[field] === false || _reject("C6 assurance crossed " * field)
    end
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "C6 assurance")
    document
end

function _assurance_occurrences(document, artifact_id)
    _validate_assurance(document)
    body = document["body"]
    rows = Any[
        ("assurance_runtime", "assurance-runtime", body["assurance_runtime"]),
        ("primary_successor_runtime", "primary-successor-runtime",
         body["primary_successor_runtime"]),
        ("c6_profile_runtime", "c6-profile-runtime",
         body["c6_profile_runtime"]),
        ("primary_claim", "primary-claim", body["primary_claim"]),
        ("primary_support", "primary-support", body["primary_support"]),
        ("direct_c7_result", "direct-c7-result", body["direct_c7_result"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
        ("presentation_evidence", "presentation-evidence",
         body["presentation_evidence"]),
        ("primary_receipt", "primary-receipt", body["primary_receipt"]),
        ("primary_implementation", "primary-implementation",
         body["primary_implementation"]),
        ("c6_wrapper", "c6-wrapper", body["c6_wrapper"]),
        ("independent_implementation", "independent-implementation",
         body["independent_implementation"]),
    ]
    append!(rows, Any[
        ("logical_coordinate", "logical-" * lowercase(String(row["level"])),
         row["presentation"])
        for row in body["logical_coordinates"]])
    if body["fusion_assurance"] !== nothing
        push!(rows, (
            "fusion_assurance", "fusion-assurance", body["fusion_assurance"]))
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _reference_for_document(document, id_field, schema)
    raw = IR.canonical_stream_bytes(document)
    _artifact_reference(document[id_field], schema, raw)
end

function _resolved_raw(references, bytes_by_id, reference, label)
    object = _require_reference(
        reference, reference["artifact_schema"], label;
        media_type = String(reference["media_type"]))
    artifact_id = String(object["artifact_id"])
    get(references, artifact_id, nothing) == object ||
        _reject(label * " reference differs from the resolved closure")
    raw = get(bytes_by_id, artifact_id, nothing)
    raw === nothing && _reject(label * " has no resolved exact bytes")
    try
        IR._reference_matches_bytes(object, raw, label)
    catch error
        _reject(label * " differs from its exact bytes: " *
                sprint(showerror, error))
    end
    raw
end

function _validate_layer37_document(schema, document, artifact_id)
    if schema in L37._OVERLAY_SCHEMAS
        L37._validate_overlay_artifact(schema, document, artifact_id)
    elseif schema in IR._BUILTIN_EXACT_JSON_PROFILES
        IR._validate_fixed_exact_json_artifact(schema, document)
    end
    document
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    occurrences = IR.DependencyOccurrence[]
    if schema == EXACT_RUNTIME_V2_SCHEMA
        _validate_exact_runtime_v2(document)
        document["attestation_id"] == artifact_id ||
            _reject("exact Runtime v2 outer address changed")
    elseif schema == IMPLEMENTATION_SCHEMA
        _validate_implementation(document)
        document["implementation_id"] == artifact_id ||
            _reject("C6 implementation outer address changed")
        occurrences = _implementation_occurrences(document, artifact_id)
    elseif schema == KERNEL_SCHEMA
        _validate_kernel(document)
        document["kernel_id"] == artifact_id ||
            _reject("C6 kernel outer address changed")
        occurrences = _kernel_occurrences(document, artifact_id)
    elseif schema == N_LOGICAL_SCHEMA
        _validate_n_logical(document)
        document["id"] == artifact_id || _reject("logical N outer address changed")
    elseif schema == F_LOGICAL_SCHEMA
        _validate_f_logical(document)
        document["id"] == artifact_id || _reject("logical F outer address changed")
    elseif schema == R_LOGICAL_SCHEMA
        _validate_r_logical(document)
        document["id"] == artifact_id || _reject("logical R outer address changed")
    elseif schema == F_TRANSPORT_SCHEMA
        _validate_transport(document, "F", artifact_id, raw)
    elseif schema == R_TRANSPORT_SCHEMA
        _validate_transport(document, "R", artifact_id, raw)
    elseif schema == C6_RUNTIME_SCHEMA
        _validate_c6_runtime(document)
        document["runtime_id"] == artifact_id ||
            _reject("C6 profile Runtime outer address changed")
        occurrences = _runtime_occurrences(document, artifact_id, false)
    elseif schema == WRAPPER_SCHEMA
        _validate_wrapper(document)
        document["c6_receipt_id"] == artifact_id ||
            _reject("C6 wrapper outer address changed")
        occurrences = _wrapper_occurrences(document, artifact_id)
    elseif schema == ASSURANCE_RUNTIME_SCHEMA
        _validate_assurance_runtime(document)
        document["runtime_id"] == artifact_id ||
            _reject("C6 assurance Runtime outer address changed")
        occurrences = _runtime_occurrences(document, artifact_id, true)
    elseif schema == ASSURANCE_SCHEMA
        _validate_assurance(document)
        document["assurance_id"] == artifact_id ||
            _reject("C6 assurance outer address changed")
        occurrences = _assurance_occurrences(document, artifact_id)
    else
        _reject("artifact is outside the twelve C6 successor profiles")
    end
    document, occurrences
end

function _resolved_document(references, bytes_by_id, documents,
                            reference, expected_schema, label)
    _require_reference(reference, expected_schema, label)
    artifact_id = String(reference["artifact_id"])
    raw = _resolved_raw(references, bytes_by_id, reference, label)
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
    elseif schema in L37._LAYER37_SCHEMAS
        try
            _validate_layer37_document(schema, document, artifact_id)
        catch error
            _reject(label * " failed its predecessor validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _logical_identity_from_adapter(adapter, level)
    body = adapter["canonical_identity"]["payload"]
    field = Dict(
        "N" => "n_logical_presentation",
        "F" => "f_logical_presentation",
        "R" => "r_logical_presentation")[level]
    reference = body["logical_coordinates"][field]
    reference === nothing &&
        _reject("C6 adapter lacks required logical " * level)
    _identity_reference(reference, Dict(
        "N" => N_LOGICAL_SCHEMA,
        "F" => F_LOGICAL_SCHEMA,
        "R" => R_LOGICAL_SCHEMA)[level],
        "C6 adapter logical " * level)
end

function _row_for_level(rows, level, value_field, label)
    matches = [row for row in rows if row["level"] == level]
    length(matches) == 1 ||
        _reject(label * " did not resolve exactly once")
    only(matches)[value_field]
end

function _validate_resolved_wrapper(document, references, bytes_by_id,
                                    documents, active = Set{String}())
    _validate_wrapper(document)
    wrapper_id = String(document["c6_receipt_id"])
    wrapper_reference = _reference_for_document(
        document, "c6_receipt_id", WRAPPER_SCHEMA)
    _resolved_raw(
        references, bytes_by_id, wrapper_reference, "resolved C6 wrapper")
    wrapper_id in active && _reject("C6 wrapper parent cycle detected")
    push!(active, wrapper_id)
    try
        body = document["body"]
        kernel = _resolved_document(
            references, bytes_by_id, documents, body["kernel"], KERNEL_SCHEMA,
            "C6 kernel")
        kernel["kernel_id"] == body["kernel"]["artifact_id"] ||
            _reject("C6 kernel outer address differs from content identity")
        kernel_body = kernel["body"]
        for field in (
                "adapter_records", "primary_evidence", "logical_coordinates",
                "transports", "runtime_contract", "implementation")
            body[field] == kernel_body[field] ||
                _reject("C6 wrapper differs from kernel field " * field)
        end

        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            EXACT_RUNTIME_V2_SCHEMA, "C6 exact Runtime")
        runtime["attestation_id"] == body["runtime_contract"]["artifact_id"] ||
            _reject("C6 exact Runtime outer address changed")
        c6_runtime = _resolved_document(
            references, bytes_by_id, documents,
            body["closure_runtime_contract"], C6_RUNTIME_SCHEMA,
            "C6 profile Runtime")
        c6_runtime["runtime_id"] ==
            body["closure_runtime_contract"]["artifact_id"] ||
            _reject("C6 profile Runtime outer address changed")
        implementation = _resolved_document(
            references, bytes_by_id, documents, body["implementation"],
            IMPLEMENTATION_SCHEMA, "C6 implementation")
        implementation["implementation_id"] ==
            body["implementation"]["artifact_id"] ||
            _reject("C6 implementation outer address changed")
        implementation_components = sort(
            [row["artifact"] for row in implementation["body"]["components"]];
            by = reference -> String(reference["artifact_id"]))
        body["component_closure"] == implementation_components ||
            _reject("C6 wrapper component closure differs from implementation")
        for row in implementation["body"]["components"]
            reference = row["artifact"]
            raw = _resolved_raw(
                references, bytes_by_id, reference,
                "C6 implementation component")
            expected_id = "cr1-independent-c6-component-sha256-" * _sha256(
                IR.canonical_stream_bytes(Any[
                    "autotqft-cr1-independent-c6-component@v1",
                    row["logical_name"], _sha256(raw),
                ]))
            reference["artifact_id"] == expected_id ||
                _reject("C6 implementation component bytes changed")
        end

        logical = Dict{String,Any}()
        logical_schemas = Dict(
            "N" => N_LOGICAL_SCHEMA, "F" => F_LOGICAL_SCHEMA,
            "R" => R_LOGICAL_SCHEMA)
        for row in body["logical_coordinates"]
            level = String(row["level"])
            identity = _resolved_document(
                references, bytes_by_id, documents, row["presentation"],
                logical_schemas[level], "C6 logical " * level)
            identity["id"] == row["presentation"]["artifact_id"] ||
                _reject("C6 logical coordinate outer address changed")
            logical[level] = identity
        end

        adapters = Dict{String,Any}()
        for row in body["adapter_records"]
            level = String(row["level"])
            adapter = _resolved_document(
                references, bytes_by_id, documents, row["record"],
                L37.ADAPTER_SCHEMA, "C6 adapter " * level)
            adapter["adapter_record_id"] == row["record"]["artifact_id"] ||
                _reject("C6 adapter outer address changed")
            adapters[level] = adapter
        end
        for adapter in values(adapters), level in keys(logical)
            field = Dict(
                "N" => "n_logical_presentation",
                "F" => "f_logical_presentation",
                "R" => "r_logical_presentation")[level]
            adapter["canonical_identity"]["payload"]["logical_coordinates"][field] ===
                nothing && continue
            _logical_identity_from_adapter(adapter, level) == logical[level] ||
                _reject("C6 logical coordinate differs across exact adapters")
        end
        logical["F"]["payload"]["n_logical_presentation"] == logical["N"] ||
            _reject("C6 logical F changed its exact N parent")
        if haskey(logical, "R")
            logical["R"]["payload"]["f_logical_presentation"] == logical["F"] ||
                _reject("C6 logical R changed its exact F parent")
        end

        primary = Dict(String(row["level"]) => row
                       for row in body["primary_evidence"])
        for (level, row) in primary
            receipt = _resolved_document(
                references, bytes_by_id, documents, row["receipt"],
                IR.VERIFICATION_RECEIPT_SCHEMA,
                "C6 primary receipt " * level)
            receipt["receipt_id"] == row["receipt"]["artifact_id"] ||
                _reject("C6 primary receipt outer address changed")
            _resolved_raw(references, bytes_by_id, row["source_presentation"],
                          "C6 primary source presentation")
            _resolved_raw(references, bytes_by_id, row["implementation"],
                          "C6 primary implementation")
            adapter_body = adapters[level]["canonical_identity"]["payload"]
            adapter_body["source_receipt_reference"] == row["receipt"] &&
                adapter_body["source_presentation"] ==
                    row["source_presentation"] &&
                adapter_body["source_receipt"]["body"]["implementation"] ==
                    row["implementation"] ||
                _reject("C6 primary evidence differs from its adapter")
        end

        for row in body["transports"]
            level = String(row["level"])
            transport = _resolved_document(
                references, bytes_by_id, documents, row["transport"],
                level == "F" ? F_TRANSPORT_SCHEMA : R_TRANSPORT_SCHEMA,
                "C6 deterministic " * level * " transport")
            expected = level == "F" ? _f_transport(logical["F"]) :
                _r_transport(logical["R"], logical["F"])
            expected_raw = IR.canonical_stream_bytes(expected)
            expected_id = "cr1-independent-c6-" * lowercase(level) *
                "-transport-sha256-" * _sha256(expected_raw)
            expected_reference = _artifact_reference(
                expected_id,
                level == "F" ? F_TRANSPORT_SCHEMA : R_TRANSPORT_SCHEMA,
                expected_raw)
            transport == expected && row["transport"] == expected_reference &&
                _resolved_raw(references, bytes_by_id, row["transport"],
                              "C6 deterministic transport") == expected_raw ||
                _reject("C6 transport differs from complete logical coordinates")
        end

        embedded = body["embedded_receipt"]
        embedded["body"]["runtime_contract"] ==
            kernel_body["runtime_contract"] &&
            embedded["body"]["implementation"] ==
                kernel_body["implementation"] ||
            _reject("C6 embedded receipt differs from resolved kernel")

        parent_reference = body["fusion_independent_receipt"]
        if parent_reference !== nothing
            parent = _resolved_document(
                references, bytes_by_id, documents, parent_reference,
                WRAPPER_SCHEMA, "C6 F wrapper parent")
            parent["c6_receipt_id"] == parent_reference["artifact_id"] ||
                _reject("C6 F wrapper parent outer address changed")
            _validate_resolved_wrapper(
                parent, references, bytes_by_id, documents, active)
            parent_body = parent["body"]
            parent_body["level"] == "F" &&
                parent_body["route"] == body["route"] ||
                _reject("R C6 wrapper changed its F evidence parent")
            adapter_levels, logical_levels, transport_levels =
                _levels_for_kernel(body["route"], "F")
            expected_rows = Dict(
                "adapter_records" => [row for row in body["adapter_records"]
                                      if row["level"] in adapter_levels],
                "primary_evidence" => [row for row in body["primary_evidence"]
                                       if row["level"] in adapter_levels],
                "logical_coordinates" =>
                    [row for row in body["logical_coordinates"]
                     if row["level"] in logical_levels],
                "transports" => [row for row in body["transports"]
                                  if row["level"] in transport_levels],
            )
            for (field, expected) in expected_rows
                parent_body[field] == expected ||
                    _reject("R/F C6 wrapper evidence is discontinuous")
            end
            for field in (
                    "runtime_contract", "implementation",
                    "closure_runtime_contract", "component_closure")
                parent_body[field] == body[field] ||
                    _reject("R/F C6 wrapper changed shared " * field)
            end
        end
    finally
        delete!(active, wrapper_id)
    end
    document
end

function _validate_resolved_assurance(document, references, bytes_by_id,
                                      documents, active = Set{String}())
    _validate_assurance(document)
    assurance_id = String(document["assurance_id"])
    assurance_reference = _reference_for_document(
        document, "assurance_id", ASSURANCE_SCHEMA)
    _resolved_raw(
        references, bytes_by_id, assurance_reference,
        "resolved C6 assurance")
    assurance_id in active && _reject("C6 assurance parent cycle detected")
    push!(active, assurance_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["assurance_runtime"],
            ASSURANCE_RUNTIME_SCHEMA, "C6 assurance Runtime")
        claim = _resolved_document(
            references, bytes_by_id, documents, body["primary_claim"],
            L37.CLAIM_SCHEMA, "C6 assurance primary claim")
        wrapper = _resolved_document(
            references, bytes_by_id, documents, body["c6_wrapper"],
            WRAPPER_SCHEMA, "C6 assurance wrapper")
        _validate_resolved_wrapper(
            wrapper, references, bytes_by_id, documents)

        level = String(claim["body"]["level"])
        wrapper["body"]["level"] == level ||
            _reject("C6 assurance claim/wrapper levels differ")
        claim_body = claim["body"]
        support = _resolved_document(
            references, bytes_by_id, documents, claim_body["support_record"],
            L37.SUPPORT_SCHEMA, "C6 assurance primary support")
        support_body = support["body"]
        c7 = _resolved_document(
            references, bytes_by_id, documents,
            support_body["direct_c7_result"], L37.C7_RESULT_SCHEMA,
            "C6 assurance direct C7 result")
        c7_body = c7["body"]
        subject = _resolved_document(
            references, bytes_by_id, documents, claim_body["semantic_subject"],
            L37.SEMANTIC_SUBJECT_SCHEMA, "C6 assurance semantic subject")
        adapter = _resolved_document(
            references, bytes_by_id, documents,
            c7_body["presentation_evidence"], L37.ADAPTER_SCHEMA,
            "C6 assurance presentation evidence")
        adapter_body = adapter["canonical_identity"]["payload"]

        wrapper_body = wrapper["body"]
        current_adapter = _row_for_level(
            wrapper_body["adapter_records"], level, "record",
            "C6 assurance wrapper adapter")
        primary_row = only(row for row in wrapper_body["primary_evidence"]
                           if row["level"] == level)
        primary_receipt = _resolved_document(
            references, bytes_by_id, documents, primary_row["receipt"],
            IR.VERIFICATION_RECEIPT_SCHEMA, "C6 assurance primary receipt")
        _resolved_raw(references, bytes_by_id, primary_row["implementation"],
                      "C6 assurance primary implementation")
        implementation = _resolved_document(
            references, bytes_by_id, documents,
            wrapper_body["implementation"], IMPLEMENTATION_SCHEMA,
            "C6 assurance independent implementation")
        c6_runtime = _resolved_document(
            references, bytes_by_id, documents,
            wrapper_body["closure_runtime_contract"], C6_RUNTIME_SCHEMA,
            "C6 assurance C6 profile Runtime")
        _resolved_document(
            references, bytes_by_id, documents, claim_body["runtime_contract"],
            L37.RUNTIME_SCHEMA, "C6 assurance successor Runtime")

        route = String(wrapper_body["route"])
        proposition = _ASSURANCE_PROPOSITIONS[level]
        receipt_profile = level == "F" ?
            "fusion-category-validity@v1" :
            "braided-fusion-category-validity@v1"
        independent_receipt = wrapper_body["embedded_receipt"]
        support_body["level"] == level && c7_body["level"] == level &&
            adapter_body["record_level"] == level &&
            adapter_body["route"] == route &&
            claim_body["asserted_proposition"] == proposition &&
            claim_body["asserted_value"] == "PROVED" &&
            independent_receipt["body"]["proposition_profile"] ==
                receipt_profile &&
            independent_receipt["body"]["outcome"] == "PROVED" &&
            wrapper_body["receipt_outcome"] == "PROVED" ||
            _reject("C6 assurance proposition/outcome differs")
        pairs = (
            (claim_body["support_record"],
             _reference_for_document(support, "support_id", L37.SUPPORT_SCHEMA)),
            (claim_body["runtime_contract"], support_body["runtime_contract"]),
            (claim_body["semantic_subject"], support_body["semantic_subject"]),
            (support_body["direct_c7_result"],
             _reference_for_document(c7, "result_id", L37.C7_RESULT_SCHEMA)),
            (support_body["runtime_contract"], c7_body["runtime_contract"]),
            (support_body["semantic_subject"], c7_body["semantic_subject"]),
            (claim_body["semantic_subject"],
             _reference_for_document(
                 subject, "semantic_subject_id", L37.SEMANTIC_SUBJECT_SCHEMA)),
            (c7_body["presentation_evidence"], current_adapter),
            (adapter_body["source_receipt_reference"], primary_row["receipt"]),
            (adapter_body["source_receipt"]["body"]["implementation"],
             primary_row["implementation"]),
            (wrapper_body["closure_runtime_contract"],
             runtime["body"]["base_c6_profile_runtime_contract"]),
            (c6_runtime["body"]["base_successor_runtime_contract"],
             claim_body["runtime_contract"]),
        )
        all(pair -> pair[1] == pair[2], pairs) ||
            _reject("C6 assurance exact cross-lane join changed")
        current_adapter == c7_body["presentation_evidence"] ||
            _reject("C6 assurance adapter bytes differ across lanes")
        primary_row["implementation"] != wrapper_body["implementation"] ||
            _reject("C6 assurance repeated the primary implementation")
        primary_receipt["body"]["outcome"] == "PROVED" ||
            _reject("C6 assurance primary receipt is not proved")

        fusion = nothing
        fusion_reference = nothing
        if level == "R"
            body["fusion_assurance"] === nothing &&
                _reject("R assurance lacks its F assurance")
            fusion = _resolved_document(
                references, bytes_by_id, documents, body["fusion_assurance"],
                ASSURANCE_SCHEMA, "R assurance F parent")
            _validate_resolved_assurance(
                fusion, references, bytes_by_id, documents, active)
            fusion_claim = _resolved_document(
                references, bytes_by_id, documents,
                claim_body["required_parent_claim"], L37.CLAIM_SCHEMA,
                "R assurance F claim")
            fusion_wrapper = _resolved_document(
                references, bytes_by_id, documents,
                wrapper_body["fusion_independent_receipt"], WRAPPER_SCHEMA,
                "R assurance F wrapper")
            fusion_body = fusion["body"]
            fusion_body["level"] == "F" && fusion_body["route"] == route &&
                fusion_body["primary_claim"] == _reference_for_document(
                    fusion_claim, "claim_id", L37.CLAIM_SCHEMA) &&
                fusion_body["c6_wrapper"] == _reference_for_document(
                    fusion_wrapper, "c6_receipt_id", WRAPPER_SCHEMA) &&
                fusion_body["assurance_runtime"] == _reference_for_document(
                    runtime, "runtime_id", ASSURANCE_RUNTIME_SCHEMA) ||
                _reject("R assurance changed its exact F assurance chain")
            fusion_reference = _reference_for_document(
                fusion, "assurance_id", ASSURANCE_SCHEMA)
        else
            body["fusion_assurance"] === nothing ||
                _reject("F assurance acquired an F parent")
        end

        expected_body = Dict{String,Any}(
            "activation" => "proposal-only",
            "authority" => _ASSURANCE_AUTHORITY,
            "scope" => _ASSURANCE_SCOPE,
            "route" => route,
            "level" => level,
            "assurance_profile" => _ASSURANCE_PROFILES[level],
            "assurance_runtime" => _reference_for_document(
                runtime, "runtime_id", ASSURANCE_RUNTIME_SCHEMA),
            "primary_successor_runtime" =>
                _copy_exact(claim_body["runtime_contract"]),
            "c6_profile_runtime" =>
                _copy_exact(wrapper_body["closure_runtime_contract"]),
            "primary_claim" => _reference_for_document(
                claim, "claim_id", L37.CLAIM_SCHEMA),
            "primary_support" => _reference_for_document(
                support, "support_id", L37.SUPPORT_SCHEMA),
            "direct_c7_result" => _reference_for_document(
                c7, "result_id", L37.C7_RESULT_SCHEMA),
            "semantic_subject" => _copy_exact(claim_body["semantic_subject"]),
            "presentation_evidence" =>
                _copy_exact(c7_body["presentation_evidence"]),
            "primary_receipt" => _copy_exact(primary_row["receipt"]),
            "primary_implementation" =>
                _copy_exact(primary_row["implementation"]),
            "c6_wrapper" => _reference_for_document(
                wrapper, "c6_receipt_id", WRAPPER_SCHEMA),
            "independent_implementation" =>
                _reference_for_document(
                    implementation, "implementation_id", IMPLEMENTATION_SCHEMA),
            "independent_receipt_id" => independent_receipt["receipt_id"],
            "logical_coordinates" =>
                _copy_exact(wrapper_body["logical_coordinates"]),
            "fusion_assurance" => fusion_reference,
            "asserted_proposition" => proposition,
            "primary_outcome" => "PROVED",
            "independent_outcome" => "PROVED",
            "primary_claim_resolved_validation_performed" => true,
            "independent_wrapper_resolved_validation_performed" => true,
            "exact_cross_lane_agreement" => true,
            "independent_mathematical_replay_consumed" => true,
            "native_compact_n_context_consumed" => false,
            "admission_eligible" => false,
            "assurance_fold_recomputed_c7" => false,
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
        body == expected_body ||
            _reject("resolved C6 assurance differs from its exact joins")
    finally
        delete!(active, assurance_id)
    end
    document
end

function _validate_new_joins(references, bytes_by_id, documents)
    new_documents = collect(values(documents))
    runtimes = [document for document in new_documents
                if document isa AbstractDict &&
                   get(document, "schema", nothing) == C6_RUNTIME_SCHEMA]
    assurances_runtime = [document for document in new_documents
                          if document isa AbstractDict &&
                             get(document, "schema", nothing) ==
                                ASSURANCE_RUNTIME_SCHEMA]
    length(runtimes) == 1 ||
        _reject("layer-49 graph does not contain exactly one C6 Runtime")
    length(assurances_runtime) == 1 ||
        _reject("layer-49 graph does not contain exactly one assurance Runtime")
    only(assurances_runtime)["body"]["base_c6_profile_runtime_contract"] ==
        _reference_for_document(only(runtimes), "runtime_id", C6_RUNTIME_SCHEMA) ||
        _reject("assurance Runtime changed its exact C6 Runtime parent")

    wrappers = Dict{Tuple{String,String},Any}()
    assurances = Dict{Tuple{String,String},Any}()
    for document in new_documents
        document isa AbstractDict || continue
        schema = get(document, "schema", nothing)
        if schema == WRAPPER_SCHEMA
            body = document["body"]
            key = (String(body["route"]), String(body["level"]))
            haskey(wrappers, key) && _reject("layer-49 repeats a C6 wrapper")
            wrappers[key] = document
            _validate_resolved_wrapper(
                document, references, bytes_by_id, documents)
        elseif schema == ASSURANCE_SCHEMA
            body = document["body"]
            key = (String(body["route"]), String(body["level"]))
            haskey(assurances, key) && _reject("layer-49 repeats an assurance")
            assurances[key] = document
        end
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(wrappers)) == expected_keys ||
        _reject("layer-49 changed its complete C6 wrapper surface")
    Set(keys(assurances)) == expected_keys ||
        _reject("layer-49 changed its complete assurance surface")
    for document in values(assurances)
        _validate_resolved_assurance(
            document, references, bytes_by_id, documents)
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
    "terminal_profile_registry", "layer49_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles",
    "excluded_terminal_profiles", "layer_artifact_ids",
    "layer_dependency_occurrences", "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated", "fixed37_replay_consumed",
    "successor12_identity_validation_replayed",
    "successor12_typed_occurrence_extraction_replayed",
    "logical_coordinate_completeness_replayed",
    "deterministic_transport_reconstruction_replayed",
    "c6_resolved_dependency_joins_replayed",
    "assurance_cross_lane_joins_replayed",
    "historical_c6_mathematical_receipt_evidence_validated",
    "historical_c6_transport_requires_multiplicity_free",
    "independent_layer49_implementation",
    "independent_layer49_execution_observed",
    "implementation_source_binding_complete",
    "c7_kernel_mathematics_recomputed",
    "c6_mathematical_kernel_recomputed",
    "general_multiplicity_c6_profile_validated",
    "complete_terminal_profile_replay", "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "scientific_authority",
    "release_authority", "admission_authority", "current_view_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)

"""Create an explicit no-authority receipt for one exact layer-49 replay."""
function layer49_receipt(result::Layer49ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_49_profile_subset_replay_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer49_profile_registry_id" => LAYER49_PROFILE_REGISTRY_ID,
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
        "fixed37_replay_consumed" => true,
        "successor12_identity_validation_replayed" => true,
        "successor12_typed_occurrence_extraction_replayed" => true,
        "logical_coordinate_completeness_replayed" => true,
        "deterministic_transport_reconstruction_replayed" => true,
        "c6_resolved_dependency_joins_replayed" => true,
        "assurance_cross_lane_joins_replayed" => true,
        "historical_c6_mathematical_receipt_evidence_validated" => true,
        "historical_c6_transport_requires_multiplicity_free" => true,
        "independent_layer49_implementation" => true,
        "independent_layer49_execution_observed" => true,
        "implementation_source_binding_complete" => false,
        "c7_kernel_mathematics_recomputed" => false,
        "c6_mathematical_kernel_recomputed" =>
            result.c6_mathematical_kernel_recomputed,
        "general_multiplicity_c6_profile_validated" => false,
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
        "release_authority" => result.release_authority,
        "admission_authority" => false,
        "current_view_authority" => false,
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
    validate_layer49_receipt(document)
end

function validate_layer49_receipt(document)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-49 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-49 receipt header changed")
    body = _require_keys(object["body"], _RECEIPT_BODY_FIELDS,
                         "layer-49 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-49 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_49_profile_subset_replay_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] == L37._terminal_registry_reference() &&
        body["layer49_profile_registry_id"] == LAYER49_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 49 &&
        body["excluded_terminal_profile_count"] == 36 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 928 &&
        body["layer_occurrence_count"] == 1557 ||
        _reject("layer-49 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER49_SCHEMAS)) ||
        _reject("layer-49 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 36 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER49_SCHEMAS)) ||
        _reject("layer-49 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 928 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-49 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 1557 ||
        _reject("layer-49 receipt occurrence set changed cardinality")
    occurrence_keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-49 receipt occurrence")
        push!(occurrence_keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    occurrence_keys == sort(unique(occurrence_keys)) ||
        _reject("layer-49 receipt occurrences are not a canonical set")
    for field in (
            "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
            "fixed37_replay_consumed",
            "successor12_identity_validation_replayed",
            "successor12_typed_occurrence_extraction_replayed",
            "logical_coordinate_completeness_replayed",
            "deterministic_transport_reconstruction_replayed",
            "c6_resolved_dependency_joins_replayed",
            "assurance_cross_lane_joins_replayed",
            "historical_c6_mathematical_receipt_evidence_validated",
            "historical_c6_transport_requires_multiplicity_free",
            "independent_layer49_implementation",
            "independent_layer49_execution_observed")
        body[field] === true ||
            _reject("layer-49 receipt omitted positive scoped evidence")
    end
    for field in (
            "implementation_source_binding_complete",
            "c7_kernel_mathematics_recomputed",
            "c6_mathematical_kernel_recomputed",
            "general_multiplicity_c6_profile_validated",
            "complete_terminal_profile_replay", "independent_full_release_closure",
            "complete_authority_acceptance_closure",
            "complete_execution_influence_closure", "exact_source_byte_closure",
            "complete_artifact_occurrence_release_closure",
            "portable_package_complete", "out_of_package_trust_selected",
            "fresh_release_replay_complete", "scientific_authority",
            "release_authority", "admission_authority",
            "current_view_authority", "writer_authority", "product_authority",
            "external_union_authority", "genesis_authority")
        body[field] === false ||
            _reject("layer-49 receipt crossed its explicit no-authority boundary")
    end
    object
end

"""Replay the first 49 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer49(
        archive_directory::AbstractString,
        manifest_id::AbstractString = TERMINAL_MANIFEST_ID)
    predecessor = try
        L37.replay_terminal_layer37(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-37 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 37 ||
        _reject("layer-37 predecessor profile scope changed")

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
        _reject("layer-37 predecessor selected another terminal root")
    registry = validate_layer49_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(registry)
    layer_profiles = sort(collect(_LAYER49_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER49_SCHEMAS)))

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
            _reject("C6 successor artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        # The wrapper intentionally embeds the generic independent receipt
        # instead of assigning it as a second physical closure artifact.  Its
        # exact reference is checked against those embedded bytes above; all
        # other nested references must still resolve physically.
        binding_document = if schema == WRAPPER_SCHEMA
            projected = _copy_exact(validated)
            delete!(projected["body"], "embedded_receipt_reference")
            projected
        else
            validated
        end
        try
            IR._validate_embedded_reference_bindings(
                binding_document, references)
        catch error
            _reject("C6 successor embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("C6 successor emitted an occurrence for another artifact")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("C6 successor emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("C6 successor repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("C6 successor emitted an unregistered dependency role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("C6 successor occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("C6 successor occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_new_joins(references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-49 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by = _edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER49_SCHEMAS || continue
        push!(declared, IR.DependencyOccurrence(
            dependent, String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"])))
    end
    extracted == declared ||
        _reject("terminal manifest differs from layer-49 extracted occurrences")
    length(new_artifact_ids) == 24 && length(extracted_new) == 735 ||
        _reject("twelve C6 profiles changed their artifact/occurrence surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER49_SCHEMAS])
    length(layer_profiles) == 49 && length(excluded_profiles) == 36 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-49 terminal profile/artifact projection changed")

    Layer49ReplayResult(
        manifest_id,
        registry_id,
        49,
        length(registry["body"]["profiles"]) - 49,
        length(references),
        length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids),
        length(extracted),
        layer_profiles,
        excluded_profiles,
        layer_artifact_ids,
        extracted,
        false,
        false,
        false,
        false,
        false,
    )
end

end # module ScalarA1ReleaseIndependentLayer49Replay
