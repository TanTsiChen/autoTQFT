"""Independent 30-to-37 profile replay for the scalar/A1 release graph.

This additive module leaves `CompleteEnvelopeIndependentReplay.jl` unchanged.
It reuses only that Julia implementation's exact JSON, archive, reference,
and fixed-30 validation primitives.  The seven successor descriptors, local
content identities, and typed dependency occurrences are compiled again here;
no Python validator, compiler, callback, or generated registry is imported.

The current layer validates exact physical bytes and the complete occurrence
surface whose dependent artifact has one of the first 37 profiles.  It also
checks the resolved runtime/adapter/semantic-subject/C7/support/claim joins.
It does not independently recompute the C7 kernel mathematics and does not
validate the remaining 48 terminal profiles.  It therefore has no scientific,
release, admission, current-view, writer, product, external-union, or genesis
authority.
"""
module ScalarA1ReleaseIndependentLayer37Replay

import SHA

include(joinpath(@__DIR__, "CompleteEnvelopeIndependentReplay.jl"))
using .CompleteEnvelopeIndependentReplay

const IR = CompleteEnvelopeIndependentReplay
const CI = CompleteEnvelopeIndependentReplay.CanonicalIdentity

export Layer37ReplayRejected, Layer37ReplayResult,
       validate_layer37_registry, replay_terminal_layer37,
       layer37_receipt, validate_layer37_receipt,
       LAYER37_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID =
    "closed-artifact-closure-manifest-sha256-" *
    "f9952be06b2c7437952c385f0cbab04e9fb0107f92fc2e8d798c5a30489b57e0"
const TERMINAL_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "128fa9e2ad3cbfdb445da27b72a1d46a71806b15cbb7d07ac5926796fceb718f"
const LAYER37_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "2783edee3dd6e9f59b3cf0d8124c40bf8600a2fd934cd2a64f949f5a6dc9d9ed"
const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer37-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer37-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer37-replay-sha256-"
const TERMINAL_ROOT_ID =
    "ROQ2-sha256-" *
    "596b31543d02eca2d26fe4e292c6a047231865ea7a91e313c1eeea1d593d7fc4"

const ADAPTER_SCHEMA =
    "scientific-verification-receipt-adapter-record@v1-candidate"
const BASED_RING_IDENTITY_SCHEMA =
    "atlas-based-ring-semantic-identity@v1-candidate"
const SEMANTIC_SUBJECT_SCHEMA =
    "atlas-compact-category-semantic-subject@v1-candidate"
const C7_RESULT_SCHEMA =
    "scientific-receipt-backed-context-subject-result@v2-candidate"
const SUPPORT_SCHEMA =
    "scientific-receipt-backed-support-record@v3-candidate"
const CLAIM_SCHEMA =
    "scientific-receipt-backed-claim-record@v2-candidate"
const RUNTIME_SCHEMA = "atlas-runtime-contract@v3-candidate"

const CONTEXT_COMPATIBILITY_SCOPE =
    "complete-envelope-atlas-n-context-input@v1-differential"
const CLAIM_COMPATIBILITY_SCOPE =
    "complete-envelope-atlas-claim-key-and-n-parent-input@v1-differential"
const COMPATIBILITY_SCOPES = sort([
    CONTEXT_COMPATIBILITY_SCOPE,
    CLAIM_COMPATIBILITY_SCOPE,
])
const ASSURANCE_STATUS = "PRIMARY_ONLY_NOT_ADMISSIBLE"

const _SOURCE_PROFILES = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)
const _SOURCE_MEDIA = Dict(
    "implementation-source@v1" => "text/plain",
    "json-document-source@v1" => "application/json",
    "json-schema-source@v1" => "application/json",
    "julia-source@v1" => "text/plain",
    "python-source@v1" => "text/plain",
)
const _PRESENTATION_PROFILES = (
    IR.NF_PRESENTATION_SCHEMA,
    IR.NFR_PRESENTATION_SCHEMA,
)
const _RECEIPT_EVIDENCE_PROFILES = (
    IR.NF_PRESENTATION_SCHEMA,
    IR.NFR_PRESENTATION_SCHEMA,
    IR.BRAIDED_KERNEL_SCHEMA,
    IR.CLOSED_KERNEL_SCHEMA,
    IR.VERIFICATION_RECEIPT_SCHEMA,
)
const _IMPLEMENTATION_PROFILES = (
    IR.BRAIDED_IMPLEMENTATION_SCHEMA,
    IR.CLOSED_IMPLEMENTATION_SCHEMA,
)

const _OVERLAY_SCHEMAS = Set((
    ADAPTER_SCHEMA,
    BASED_RING_IDENTITY_SCHEMA,
    SEMANTIC_SUBJECT_SCHEMA,
    C7_RESULT_SCHEMA,
    SUPPORT_SCHEMA,
    CLAIM_SCHEMA,
    RUNTIME_SCHEMA,
))
const _BASE30_SCHEMAS = union(
    copy(IR._BUILTIN_EXACT_JSON_PROFILES),
    Set(first.(IR._SOURCE_PROFILE_ROWS)),
    Set((
        IR.RUNTIME_CONTRACT_SCHEMA,
        IR.IDENTITY_NODE_SCHEMA,
        IR.LOGICAL_ROOT_SCHEMA,
    )))
const _LAYER37_SCHEMAS = union(copy(_BASE30_SCHEMAS), _OVERLAY_SCHEMAS)

const _NO_AUTHORITY_FIELDS = (
    "scientific_authority",
    "admission_authority",
    "current_view_authority",
    "released_authority",
    "writer_authority",
    "product_authority",
)

const _ADAPTER_DOMAIN =
    "autotqft.atlas.support.verification-receipt-adapter@candidate-v1"
const _ADAPTER_NAMESPACE = "VRA"
const _ADAPTER_BODY_SCHEMA =
    "scientific-verification-receipt-adapter-record-body@v1"
const _ADAPTER_AUTHORITY =
    "receipt_bound_presentation_evidence_no_subject_no_admission_no_writer"
const _ADAPTER_TRANSPORT_PROFILE =
    "exact-spec-v3-to-complete-atlas-logical-coordinates@v1"

const _SEMANTIC_PREFIX = "atlas-compact-semantic-subject-sha256-"
const _C7_PREFIX = "receipt-backed-c7-result-sha256-"
const _SUPPORT_PREFIX = "receipt-backed-support-sha256-"
const _CLAIM_PREFIX = "receipt-backed-claim-sha256-"
const _RUNTIME_PREFIX = "atlas-runtime-contract-v3-sha256-"
const _SEMANTIC_TAG = "autotqft-compact-category-semantic-subject@v1"
const _C7_TAG = "autotqft-receipt-backed-c7-result@v2"
const _SUPPORT_TAG = "autotqft-receipt-backed-support@v3"
const _CLAIM_TAG = "autotqft-receipt-backed-claim@v2"
const _RUNTIME_TAG = "autotqft-atlas-runtime-contract@v3"

const _SPINE_DOMAINS = Dict(
    "F" => "autotqft.spine.f@equivalence-v1",
    "R" => "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
)
const _BASED_RING_DOMAIN = "autotqft.based-ring@isomorphism-v1"
const _BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
const _BASED_RING_CANONICALIZATION = "unit-duality-layout-lexmin@v1"
const _SPINE_KEY_SCHEMA = "spine-canonical-key@v3"

struct Layer37ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer37ReplayRejected) =
    print(io, error.message)

struct Layer37ReplayResult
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
    c7_kernel_mathematics_recomputed::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer37ReplayRejected(String(message)))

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

function _sha256(raw::AbstractVector{UInt8})
    bytes2hex(SHA.sha256(raw))
end

function _document_id(prefix, tag, body)
    String(prefix) * _sha256(IR.canonical_stream_bytes(Any[String(tag), body]))
end

function _copy_exact(value)
    IR.parse_exact_json_bytes(IR.canonical_stream_bytes(value))
end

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
                            source_media = false)
    object = try
        IR.validate_artifact_reference(reference)
    catch error
        _reject(label * " is not an exact artifact reference: " *
                sprint(showerror, error))
    end
    allowed = expected isa AbstractString ?
        Set([String(expected)]) : Set(String.(collect(expected)))
    schema = String(object["artifact_schema"])
    schema in allowed || _reject(label * " has the wrong artifact profile")
    expected_media = source_media ? get(_SOURCE_MEDIA, schema, nothing) :
        "application/json"
    object["media_type"] == expected_media ||
        _reject(label * " has the wrong media type")
    object
end

function _require_identity_reference(reference, label)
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
    identity
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _descriptor(schema, identity_profile, rules)
    Dict{String,Any}(
        "artifact_schema" => String(schema),
        "media_type" => "application/json",
        "byte_validation_profile" => "autotqft-exact-json@v1",
        "identity_validation_profile" => String(identity_profile),
        "dependency_extraction_profile" =>
            "fixed-receipt-backed-successor-occurrences@v1",
        "dependency_rules" => Any[
            Dict{String,Any}(
                "role" => String(role),
                "target_artifact_schemas" => sort(String.(collect(targets))),
            )
            for (role, targets) in sort(collect(rules); by = first)
        ],
    )
end

function _overlay_descriptors()
    Dict(
        BASED_RING_IDENTITY_SCHEMA => _descriptor(
            BASED_RING_IDENTITY_SCHEMA,
            "registered-based-ring-semantic-identity@v1", ()),
        SEMANTIC_SUBJECT_SCHEMA => _descriptor(
            SEMANTIC_SUBJECT_SCHEMA,
            "compact-spine-semantic-subject@v1",
            (("based_ring_semantic_identity",
              (BASED_RING_IDENTITY_SCHEMA,)),)),
        RUNTIME_SCHEMA => _descriptor(
            RUNTIME_SCHEMA,
            "combined-successor-runtime-content-address@v3",
            (
                ("base_atlas_runtime", ("json-document-source@v1",)),
                ("base_cr1_runtime", (IR.RUNTIME_CONTRACT_SCHEMA,)),
                ("effective_component_registry",
                 ("json-document-source@v1",)),
                ("validator_component", _SOURCE_PROFILES),
            )),
        CLAIM_SCHEMA => _descriptor(
            CLAIM_SCHEMA,
            "receipt-backed-claim-content-address@v2",
            (
                ("required_parent_claim",
                 (IR.LOGICAL_ROOT_SCHEMA, CLAIM_SCHEMA)),
                ("semantic_claim_key", (IR.LOGICAL_ROOT_SCHEMA,)),
                ("semantic_subject", (SEMANTIC_SUBJECT_SCHEMA,)),
                ("successor_runtime", (RUNTIME_SCHEMA,)),
                ("support_record", (SUPPORT_SCHEMA,)),
            )),
        C7_RESULT_SCHEMA => _descriptor(
            C7_RESULT_SCHEMA,
            "receipt-backed-context-subject-result-content-address@v2",
            (
                ("atlas_context_compatibility", (IR.LOGICAL_ROOT_SCHEMA,)),
                ("fusion_c7_result", (C7_RESULT_SCHEMA,)),
                ("presentation_evidence", (ADAPTER_SCHEMA,)),
                ("semantic_parent",
                 (BASED_RING_IDENTITY_SCHEMA, SEMANTIC_SUBJECT_SCHEMA)),
                ("semantic_subject", (SEMANTIC_SUBJECT_SCHEMA,)),
                ("successor_runtime", (RUNTIME_SCHEMA,)),
            )),
        SUPPORT_SCHEMA => _descriptor(
            SUPPORT_SCHEMA,
            "receipt-backed-support-content-address@v3",
            (
                ("atlas_context_compatibility", (IR.LOGICAL_ROOT_SCHEMA,)),
                ("direct_c7_result", (C7_RESULT_SCHEMA,)),
                ("fusion_support", (SUPPORT_SCHEMA,)),
                ("presentation_evidence", (ADAPTER_SCHEMA,)),
                ("semantic_parent",
                 (BASED_RING_IDENTITY_SCHEMA, SEMANTIC_SUBJECT_SCHEMA)),
                ("semantic_subject", (SEMANTIC_SUBJECT_SCHEMA,)),
                ("successor_runtime", (RUNTIME_SCHEMA,)),
            )),
        ADAPTER_SCHEMA => _descriptor(
            ADAPTER_SCHEMA,
            "receipt-adapter-complete-envelope-identity@v1",
            (
                ("receipt_predicate_evidence", _RECEIPT_EVIDENCE_PROFILES),
                ("receipt_runtime_contract",
                 (IR.EXACT_RUNTIME_ATTESTATION_SCHEMA,)),
                ("receipt_validator_component", _SOURCE_PROFILES),
                ("receipt_verified_subject", _PRESENTATION_PROFILES),
                ("receipt_verifier_implementation",
                 _IMPLEMENTATION_PROFILES),
                ("source_closure_root", (IR.RECEIPT_ASSEMBLY_SCHEMA,)),
                ("source_cr1_runtime", (IR.RUNTIME_CONTRACT_SCHEMA,)),
                ("source_presentation", _PRESENTATION_PROFILES),
                ("source_receipt", (IR.VERIFICATION_RECEIPT_SCHEMA,)),
                ("source_receipt_root",
                 (IR.A1_RUNTIME_ROOT_SCHEMA, IR.SCALAR_RUNTIME_ROOT_SCHEMA)),
                ("source_receipt_state", (IR.RECEIPT_STATE_SCHEMA,)),
            )),
    )
end

function _validate_base30_descriptor(descriptor)
    schema = String(descriptor["artifact_schema"])
    if schema == IR.IDENTITY_NODE_SCHEMA
        descriptor["media_type"] == "application/json" &&
            descriptor["byte_validation_profile"] ==
                "autotqft-exact-json@v1" &&
            descriptor["identity_validation_profile"] ==
                "complete-envelope-identity-node-content-address@v1" &&
            descriptor["dependency_extraction_profile"] ==
                "complete-envelope-identity-occurrences@v1" ||
            _reject("fixed-30 identity-node descriptor changed")
        IR._require_exact_bridge_rules(descriptor, "identity_dependency")
    elseif schema == IR.LOGICAL_ROOT_SCHEMA
        descriptor["media_type"] == "application/json" &&
            descriptor["byte_validation_profile"] ==
                "autotqft-exact-json@v1" &&
            descriptor["identity_validation_profile"] ==
                "complete-envelope-logical-root-content-address@v1" &&
            descriptor["dependency_extraction_profile"] ==
                "complete-envelope-root-identity-occurrences@v1" ||
            _reject("fixed-30 logical-root descriptor changed")
        IR._require_exact_bridge_rules(descriptor, "root_identity")
    elseif schema == IR.RUNTIME_CONTRACT_SCHEMA
        IR._require_exact_runtime_descriptor(descriptor)
    elseif schema in Set(first.(IR._SOURCE_PROFILE_ROWS))
        media = only(row[2] for row in IR._SOURCE_PROFILE_ROWS
                     if row[1] == schema)
        IR._require_exact_source_descriptor(descriptor, schema, media)
    elseif schema in IR._BUILTIN_EXACT_JSON_PROFILES
        IR._require_exact_json_descriptor(descriptor, schema)
    else
        _reject("profile is outside the fixed-30 predecessor")
    end
    nothing
end

"""Validate the fixed-30 predecessor plus seven exact successor descriptors."""
function validate_layer37_registry(registry;
                                   allow_terminal_superset::Bool = true)
    document = try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(document["registry_id"])
    if registry_id == LAYER37_PROFILE_REGISTRY_ID
        length(document["body"]["profiles"]) == 37 ||
            _reject("native layer-37 registry has the wrong cardinality")
    elseif allow_terminal_superset &&
            registry_id == TERMINAL_PROFILE_REGISTRY_ID
        length(document["body"]["profiles"]) == 85 ||
            _reject("terminal registry has the wrong cardinality")
    else
        _reject("layer-37 replay received an unbound registry")
    end
    descriptors = IR._descriptor_map(document)
    length(_BASE30_SCHEMAS) == 30 ||
        _reject("fixed-30 Julia predecessor inventory changed")
    length(_OVERLAY_SCHEMAS) == 7 && length(_LAYER37_SCHEMAS) == 37 ||
        _reject("independent layer-37 inventory is inconsistent")
    for schema in sort(collect(_BASE30_SCHEMAS))
        descriptor = get(descriptors, schema, nothing)
        descriptor === nothing &&
            _reject("terminal registry omitted a fixed-30 descriptor")
        try
            _validate_base30_descriptor(descriptor)
        catch error
            error isa Layer37ReplayRejected && rethrow()
            _reject("fixed-30 descriptor validation failed: " *
                    sprint(showerror, error))
        end
    end
    expected_overlay = _overlay_descriptors()
    for schema in sort(collect(_OVERLAY_SCHEMAS))
        get(descriptors, schema, nothing) == expected_overlay[schema] ||
            _reject("successor descriptor changed for " * schema)
    end
    if registry_id == LAYER37_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER37_SCHEMAS ||
            _reject("native layer-37 registry has an extra profile")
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

function _exact_permutations(values::Vector{T}) where T
    isempty(values) && return [T[]]
    output = Vector{Vector{T}}()
    for index in eachindex(values)
        rest = T[values[other] for other in eachindex(values)
                 if other != index]
        for tail in _exact_permutations(rest)
            push!(output, vcat(T[values[index]], tail))
        end
    end
    output
end

function _canonical_based_ring(labels_value, unit_value, rows_value)
    labels_value isa AbstractVector &&
        all(label -> label isa AbstractString, labels_value) &&
        unit_value isa AbstractString ||
        _reject("based-ring labels and unit are not exact strings")
    labels = String.(labels_value)
    unit = String(unit_value)
    !isempty(labels) && length(Set(labels)) == length(labels) &&
        unit in labels || _reject("based-ring labels/unit are invalid")
    coefficients = Dict{Tuple{String,String,String},BigInt}()
    for row in rows_value
        row isa AbstractVector && length(row) == 4 &&
            all(index -> row[index] isa AbstractString, 1:3) &&
            row[4] isa Integer && !(row[4] isa Bool) ||
            _reject("based-ring sparse row is invalid")
        a, b, c = String(row[1]), String(row[2]), String(row[3])
        a in labels && b in labels && c in labels ||
            _reject("based-ring sparse row uses an unknown label")
        value = BigInt(row[4])
        value > 0 || _reject("based-ring sparse row is not positive")
        key = (a, b, c)
        haskey(coefficients, key) &&
            _reject("based-ring sparse row is duplicated")
        coefficients[key] = value
    end
    coefficient(a, b, c) = get(coefficients, (a, b, c), BigInt(0))
    for a in labels, b in labels
        coefficient(unit, a, b) == (a == b ? 1 : 0) &&
            coefficient(a, unit, b) == (a == b ? 1 : 0) ||
            _reject("based-ring unit rows are invalid")
    end
    dual = Dict{String,String}()
    for a in labels
        partners = String[b for b in labels if coefficient(a, b, unit) == 1]
        length(partners) == 1 &&
            all(coefficient(a, b, unit) in (0, 1) for b in labels) ||
            _reject("based-ring unit pairing is not a simple dual")
        dual[a] = only(partners)
    end
    dual[unit] == unit && all(dual[dual[a]] == a for a in labels) ||
        _reject("based-ring dual is not an involution")

    nonunit = String[a for a in labels if a != unit]
    positions = Dict(label => index for (index, label) in enumerate(labels))
    self_dual = String[label for label in nonunit if dual[label] == label]
    dual_pairs = Tuple{String,String}[
        (label, dual[label]) for label in nonunit
        if positions[label] < positions[dual[label]]]
    length(self_dual) + 2length(dual_pairs) == length(nonunit) ||
        _reject("based-ring dual orbit partition is incomplete")

    rank = length(labels)
    target_self = collect(2:(1 + length(self_dual)))
    first_pair = 2 + length(self_dual)
    target_pairs = Tuple{Int,Int}[
        (first_pair + 2index, first_pair + 2index + 1)
        for index in 0:(length(dual_pairs) - 1)]
    best_vector = nothing
    best_inverse = nothing
    automorphism_order = 0
    for self_targets in _exact_permutations(target_self)
        for pair_order in _exact_permutations(collect(1:length(target_pairs)))
            for orientation in 0:(2^length(dual_pairs) - 1)
                source_to_target = Dict{String,Int}(unit => 1)
                for (source, target) in zip(self_dual, self_targets)
                    source_to_target[source] = target
                end
                for (index, (left, right)) in enumerate(dual_pairs)
                    target_left, target_right = target_pairs[pair_order[index]]
                    if ((orientation >> (index - 1)) & 1) == 1
                        target_left, target_right = target_right, target_left
                    end
                    source_to_target[left] = target_left
                    source_to_target[right] = target_right
                end
                length(source_to_target) == rank ||
                    _reject("based-ring relabeling is incomplete")
                inverse = fill("", rank)
                for (source, target) in source_to_target
                    inverse[target] = source
                end
                vector = BigInt[
                    coefficient(inverse[a], inverse[b], inverse[c])
                    for a in 2:rank for b in 2:rank for c in 2:rank]
                if best_vector === nothing || Tuple(vector) < Tuple(best_vector)
                    best_vector = vector
                    best_inverse = inverse
                    automorphism_order = 1
                elseif vector == best_vector
                    automorphism_order += 1
                end
            end
        end
    end
    best_vector === nothing &&
        _reject("based-ring canonicalization found no relabeling")
    inverse = best_inverse::Vector{String}
    source_to_target = Dict(
        source => target for (target, source) in enumerate(inverse))
    canonical_rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = coefficient(inverse[a], inverse[b], inverse[c])
        iszero(value) || push!(canonical_rows, Any[
            string(a), string(b), string(c), value])
    end
    Dict{String,Any}(
        "schema" => _BASED_RING_KEY_SCHEMA,
        "canonicalization" => _BASED_RING_CANONICALIZATION,
        "rank" => rank,
        "labels" => string.(1:rank),
        "unit" => "1",
        "dual_pair_count" => length(dual_pairs),
        "dual" => String[
            string(source_to_target[dual[inverse[target]]])
            for target in 1:rank],
        "canonical_cell_vector" => best_vector,
        "automorphism_order" => automorphism_order,
        "N" => canonical_rows,
    )
end

function _validate_based_ring_identity(document)
    try
        CI.validate_identity(
            document;
            expected_domain = _BASED_RING_DOMAIN,
            expected_namespace = "BR")
    catch error
        _reject("based-ring identity envelope is invalid: " *
                sprint(showerror, error))
    end
    occursin(r"\ABR2-sha256-[0-9a-f]{64}\z", document["id"]) ||
        _reject("based-ring identity has a non-BR2 address")
    payload = _require_keys(
        document["payload"],
        ("schema", "canonicalization", "rank", "labels", "unit",
         "dual_pair_count", "dual", "canonical_cell_vector",
         "automorphism_order", "N"),
        "based-ring identity payload")
    payload["schema"] == _BASED_RING_KEY_SCHEMA &&
        payload["canonicalization"] == _BASED_RING_CANONICALIZATION ||
        _reject("based-ring identity profile changed")
    _canonical_based_ring(
        payload["labels"], payload["unit"], payload["N"]) == payload ||
        _reject("based-ring identity projection is not canonical")
    document
end

function _validate_signature(value, label)
    value isa AbstractString || _reject(label * " is not exact JSON text")
    parsed = try
        CI.loads_exact_json(String(value))
    catch error
        _reject(label * " is not parseable exact JSON: " *
                sprint(showerror, error))
    end
    CI.canonical_json(parsed) == value ||
        _reject(label * " is not canonical exact JSON text")
    String(value)
end

const _ADAPTER_BODY_FIELDS = (
    "schema", "activation", "authority", "adapter_profile", "route",
    "record_level", "closure_manifest_id", "closure_root", "receipt_state",
    "receipt_root", "runtime_contract", "source_role",
    "source_receipt_reference", "source_receipt",
    "source_parent_receipt_ids", "source_presentation",
    "predicate_projection", "transport_profile", "logical_coordinates",
    "primary_artifact", "parent_adapter_records", "outcome",
    "complete_source_receipt_binding", "complete_coordinate_projection",
    "complete_parent_accounting", "category_algebra_recomputed",
    "claim_scope", "record_is_scientific_claim",
    "independent_evidence_claimed", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

const _SCOPE_BOUNDARY_FIELDS = (
    "schema", "one_closed_presentation_validity_only",
    "based_ring_canonicalization_computed", "semantic_subject_computed",
    "equivalence_computed", "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed",
    "category_census_completeness_computed",
)

function _validate_scope_boundary(value)
    scope = _require_keys(value, _SCOPE_BOUNDARY_FIELDS, "adapter claim scope")
    scope["schema"] == "scientific-receipt-adapter-scope-boundary@v1" &&
        scope["one_closed_presentation_validity_only"] === true ||
        _reject("adapter claim scope changed")
    for field in _SCOPE_BOUNDARY_FIELDS[3:end]
        scope[field] === false ||
            _reject("adapter claim scope crossed " * field)
    end
    scope
end

function _validate_adapter(document)
    object = _require_keys(
        document, ("schema", "adapter_record_id", "canonical_identity"),
        "receipt adapter")
    object["schema"] == ADAPTER_SCHEMA ||
        _reject("receipt adapter schema changed")
    identity = object["canonical_identity"]
    try
        CI.validate_identity(
            identity;
            expected_domain = _ADAPTER_DOMAIN,
            expected_namespace = _ADAPTER_NAMESPACE)
    catch error
        _reject("receipt adapter identity is invalid: " *
                sprint(showerror, error))
    end
    object["adapter_record_id"] == identity["id"] ||
        _reject("receipt adapter outer address changed")
    body = _require_keys(
        identity["payload"], _ADAPTER_BODY_FIELDS, "receipt adapter body")
    level = body["record_level"]
    level in ("F", "R") || _reject("receipt adapter level is unsupported")
    expected_adapter_profile = level == "F" ?
        "cr1-fusion-presentation-validity-evidence@candidate-v1" :
        "cr1-braided-presentation-validity-evidence@candidate-v1"
    expected_proposition = level == "F" ?
        "fusion-category-validity@v1" :
        "braided-fusion-category-validity@v1"
    expected_predicate = level == "F" ?
        "fusion_coherence" : "braided_coherence"
    expected_cost = level == "F" ? "C4_global_coherence" :
        "C5_child_profile"
    expected_primary_profile = level == "F" ?
        "f_coordinates" : "r_coordinates"
    body["schema"] == _ADAPTER_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] == _ADAPTER_AUTHORITY &&
        body["adapter_profile"] == expected_adapter_profile &&
        body["route"] in ("scalar_category", "a1_symmetry") &&
        body["source_role"] in
            ("fusion_parent", "braided_child", "symmetry_braided") &&
        body["transport_profile"] == _ADAPTER_TRANSPORT_PROFILE &&
        body["outcome"] == "PROVED_PRESENTATION_VALIDITY" &&
        body["complete_source_receipt_binding"] === true &&
        body["complete_coordinate_projection"] === true &&
        body["complete_parent_accounting"] === true &&
        body["category_algebra_recomputed"] === false &&
        body["record_is_scientific_claim"] === false &&
        body["independent_evidence_claimed"] === false ||
        _reject("receipt adapter crossed its fixed evidence boundary")
    occursin(
        r"\Aclosed-artifact-closure-manifest-sha256-[0-9a-f]{64}\z",
        body["closure_manifest_id"]) ||
        _reject("receipt adapter closure manifest ID is invalid")
    _require_false_fields(body, (
        "scientific_authority", "category_identity_authority",
        "equivalence_authority", "admission_authority",
        "current_view_authority", "released_authority",
        "writer_authority", "product_authority"), "receipt adapter")
    _validate_scope_boundary(body["claim_scope"])

    _require_reference(
        body["closure_root"], IR.RECEIPT_ASSEMBLY_SCHEMA,
        "adapter closure root")
    _require_reference(
        body["receipt_state"], IR.RECEIPT_STATE_SCHEMA,
        "adapter receipt state")
    _require_reference(
        body["receipt_root"],
        (IR.SCALAR_RUNTIME_ROOT_SCHEMA, IR.A1_RUNTIME_ROOT_SCHEMA),
        "adapter receipt root")
    _require_reference(
        body["runtime_contract"], IR.RUNTIME_CONTRACT_SCHEMA,
        "adapter CR-1 runtime")
    _require_reference(
        body["source_receipt_reference"], IR.VERIFICATION_RECEIPT_SCHEMA,
        "adapter source receipt")
    _require_reference(
        body["source_presentation"], _PRESENTATION_PROFILES,
        "adapter source presentation")

    receipt = try
        IR._validate_fixed_exact_json_artifact(
            IR.VERIFICATION_RECEIPT_SCHEMA, body["source_receipt"])
    catch error
        _reject("adapter embedded receipt is invalid: " *
                sprint(showerror, error))
    end
    receipt_raw = IR.canonical_stream_bytes(receipt)
    body["source_receipt_reference"] == _artifact_reference(
        receipt["receipt_id"], IR.VERIFICATION_RECEIPT_SCHEMA, receipt_raw) ||
        _reject("adapter embedded receipt differs from its reference")
    receipt["body"]["subject"] == body["source_presentation"] ||
        _reject("adapter source presentation differs from its receipt")
    parent_receipt_ids = body["source_parent_receipt_ids"]
    parent_receipt_ids isa AbstractVector &&
        length(parent_receipt_ids) == length(unique(parent_receipt_ids)) &&
        all(value -> value isa AbstractString && occursin(
            r"\Averification-receipt-sha256-[0-9a-f]{64}\z", value),
            parent_receipt_ids) ||
        _reject("adapter source parent-receipt IDs are invalid")
    receipt["body"]["parent_receipt_ids"] == parent_receipt_ids ||
        _reject("adapter parent-receipt accounting differs from its receipt")

    route = String(body["route"])
    role = String(body["source_role"])
    expected_receipt = if route == "scalar_category" &&
            role == "fusion_parent"
        level == "F" || _reject(
            "scalar fusion-parent adapter has a non-F record level")
        (
            verifier_role = "primary_exact",
            proposition = "fusion-category-validity@v1",
            verification_route = "exact-scalar-closed-object@v1",
            subject_schema = IR.NF_PRESENTATION_SCHEMA,
            parent_count = 0,
            plan = [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
            ],
        )
    elseif route == "scalar_category" && role == "braided_child"
        level == "R" || _reject(
            "scalar braided-child adapter has a non-R record level")
        (
            verifier_role = "dependent_exact",
            proposition = "braided-fusion-category-validity@v1",
            verification_route =
                "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1",
            subject_schema = IR.NFR_PRESENTATION_SCHEMA,
            parent_count = 1,
            plan = [
                ("parent_receipt_contract", "C0_contract_bytes"),
                ("parent_nf_binding", "C0_contract_bytes"),
                ("braided_coherence", "C5_child_profile"),
            ],
        )
    elseif route == "a1_symmetry" && role == "symmetry_braided"
        (
            verifier_role = "primary_exact",
            proposition = "braided-fusion-category-validity@v1",
            verification_route = "exact-scalar-closed-object@v1",
            subject_schema = IR.NFR_PRESENTATION_SCHEMA,
            parent_count = 0,
            plan = [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
                ("braided_coherence", "C5_child_profile"),
            ],
        )
    else
        _reject("receipt adapter selected an unsupported route/role pair")
    end
    receipt_body = receipt["body"]
    actual_plan = [
        (String(row["predicate_id"]), String(row["cost_class"]))
        for row in receipt_body["predicate_plan"]]
    receipt_body["outcome"] == "PROVED" &&
        receipt_body["verification_scope"] == "one_closed_presentation" &&
        receipt_body["verifier_role"] == expected_receipt.verifier_role &&
        receipt_body["proposition_profile"] == expected_receipt.proposition &&
        receipt_body["verification_route_profile"] ==
            expected_receipt.verification_route &&
        receipt_body["subject"]["artifact_schema"] ==
            expected_receipt.subject_schema &&
        length(receipt_body["parent_receipt_ids"]) ==
            expected_receipt.parent_count &&
        actual_plan == expected_receipt.plan ||
        _reject("adapter source receipt differs from its fixed route profile")

    predicate = _require_keys(
        body["predicate_projection"],
        ("schema", "proposition_profile", "predicate_plan_rows",
         "execution_trace_rows", "projection_outcome"),
        "adapter predicate projection")
    plan = predicate["predicate_plan_rows"]
    trace = predicate["execution_trace_rows"]
    predicate["schema"] ==
        "scientific-verification-receipt-predicate-projection@v1" &&
        predicate["proposition_profile"] == expected_proposition &&
        predicate["projection_outcome"] == "PROVED" &&
        plan isa AbstractVector && length(plan) == 1 &&
        trace isa AbstractVector && length(trace) == 1 &&
        plan[1] isa AbstractDict && trace[1] isa AbstractDict &&
        get(plan[1], "predicate_id", nothing) == expected_predicate &&
        get(plan[1], "cost_class", nothing) == expected_cost &&
        get(trace[1], "predicate_id", nothing) == expected_predicate &&
        get(trace[1], "outcome", nothing) == "PROVED" ||
        _reject("adapter predicate projection changed")
    selected_plan = [
        row for row in receipt_body["predicate_plan"]
        if row["predicate_id"] == expected_predicate]
    selected_trace = [
        row for row in receipt_body["execution_trace"]
        if row["predicate_id"] == expected_predicate]
    plan == selected_plan && trace == selected_trace ||
        _reject("adapter predicate projection differs from its source receipt")

    coordinates = _require_keys(
        body["logical_coordinates"],
        ("schema", "n_logical_presentation", "f_logical_presentation",
         "r_logical_presentation"), "adapter logical coordinates")
    coordinates["schema"] ==
        "scientific-verification-logical-coordinate-closure@v1" ||
        _reject("adapter logical-coordinate schema changed")
    _require_identity_reference(
        coordinates["n_logical_presentation"], "adapter logical N")
    logical_f = _require_identity_reference(
        coordinates["f_logical_presentation"], "adapter logical F")
    logical_r = coordinates["r_logical_presentation"] === nothing ? nothing :
        _require_identity_reference(
            coordinates["r_logical_presentation"], "adapter logical R")
    level == "F" && logical_r !== nothing &&
        _reject("F adapter acquired logical R coordinates")
    level == "R" && logical_r === nothing &&
        _reject("R adapter omitted logical R coordinates")

    primary = _require_keys(
        body["primary_artifact"], ("role", "artifact_profile", "artifact"),
        "adapter primary artifact")
    primary["role"] == "subject_coordinates" &&
        primary["artifact_profile"] == expected_primary_profile ||
        _reject("adapter primary-artifact role/profile changed")
    primary_identity = _require_identity_reference(
        primary["artifact"], "adapter primary artifact")
    primary_identity == (level == "F" ? logical_f : logical_r) ||
        _reject("adapter primary artifact differs from logical coordinates")
    parent_adapters = body["parent_adapter_records"]
    parent_adapters isa AbstractVector &&
        length(parent_adapters) == (level == "F" ? 0 : 1) ||
        _reject("adapter parent-adapter accounting changed")
    for (index, reference) in enumerate(parent_adapters)
        _require_identity_reference(
            reference, "adapter parent record " * string(index))
    end
    object
end

function _adapter_occurrences(document, artifact_id)
    object = _validate_adapter(document)
    body = object["canonical_identity"]["payload"]
    rows = Any[
        ("source_closure_root", "adapter-source-closure-root",
         body["closure_root"]),
        ("source_receipt_state", "adapter-source-receipt-state",
         body["receipt_state"]),
        ("source_receipt_root", "adapter-source-receipt-root",
         body["receipt_root"]),
        ("source_cr1_runtime", "adapter-source-cr1-runtime",
         body["runtime_contract"]),
        ("source_receipt", "adapter-source-receipt",
         body["source_receipt_reference"]),
        ("source_presentation", "adapter-source-presentation",
         body["source_presentation"]),
    ]
    receipt = body["source_receipt"]["body"]
    append!(rows, Any[
        ("receipt_verified_subject", "receipt-verified-subject",
         receipt["subject"]),
        ("receipt_runtime_contract", "receipt-runtime-contract",
         receipt["runtime_contract"]),
        ("receipt_verifier_implementation", "receipt-implementation",
         receipt["implementation"]),
    ])
    for (index, reference) in enumerate(receipt["component_closure"])
        push!(rows, (
            "receipt_validator_component",
            "receipt-component-" * lpad(string(index - 1), 8, '0'),
            reference))
    end
    for (trace_index, trace) in enumerate(receipt["execution_trace"])
        for (evidence_index, reference) in
                enumerate(trace["evidence_artifacts"])
            push!(rows, (
                "receipt_predicate_evidence",
                "receipt-trace-" * lpad(string(trace_index - 1), 8, '0') *
                "-evidence-" * lpad(string(evidence_index - 1), 8, '0'),
                reference))
        end
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

const _SEMANTIC_BODY_FIELDS = (
    "activation", "authority", "compatibility_scope", "level",
    "original_identity_id", "based_ring_identity",
    "canonical_f_orbit_signature", "canonical_joint_fr_orbit_signature",
    "category_identity_authority", "scientific_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_semantic_subject(document)
    body = _content_addressed_body(
        document, SEMANTIC_SUBJECT_SCHEMA, "semantic_subject_id",
        _SEMANTIC_PREFIX, _SEMANTIC_TAG, _SEMANTIC_BODY_FIELDS)
    level = body["level"]
    level in ("F", "R") || _reject("compact semantic level is unsupported")
    body["activation"] == "release-candidate" &&
        body["authority"] ==
            "compact_exact_semantic_subject_no_claim_no_admission" &&
        body["compatibility_scope"] == CONTEXT_COMPATIBILITY_SCOPE &&
        body["category_identity_authority"] === false &&
        body["original_identity_id"] isa AbstractString &&
        occursin(r"\ASP2-sha256-[0-9a-f]{64}\z",
                 body["original_identity_id"]) ||
        _reject("compact semantic subject crossed its fixed profile")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "semantic subject")
    _require_reference(
        body["based_ring_identity"], BASED_RING_IDENTITY_SCHEMA,
        "semantic subject based ring")
    _validate_signature(
        body["canonical_f_orbit_signature"], "semantic F signature")
    if level == "F"
        body["canonical_joint_fr_orbit_signature"] === nothing ||
            _reject("F semantic subject acquired a joint signature")
    else
        _validate_signature(
            body["canonical_joint_fr_orbit_signature"],
            "semantic joint F/R signature")
    end
    document
end

function _semantic_occurrences(document, artifact_id)
    body = _validate_semantic_subject(document)["body"]
    IR.DependencyOccurrence[_occurrence(
        artifact_id, "based_ring_semantic_identity",
        "based-ring-semantic-identity", body["based_ring_identity"])]
end

const _COMMON_KERNEL_FIELDS = Set((
    "schema", "level", "profile_outcome", "context_profile",
    "source_context_semantic_sha256", "transported_context_semantic_sha256",
    "context_reconstruction_completed",
    "complete_automorphism_action_consumed",
    "exhaustive_based_ring_reenumeration_performed",
    "based_ring_automorphism_order", "gauge_signature_schema",
    "receipt_validation_performed_in_kernel",
    "local_category_algebra_recomputed", "unknown_coordinates_selected",
    "solver_invoked", "semantic_orbit_identity_computed",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "released_authority",
    "product_authority",
))
const _F_KERNEL_FIELDS = union(copy(_COMMON_KERNEL_FIELDS), Set((
    "equivalence_ruleset", "canonicalization",
    "complete_coordinate_universe", "scalar_coordinate_count",
    "semantic_subject",
)))
const _R_KERNEL_FIELDS = union(copy(_COMMON_KERNEL_FIELDS), Set((
    "equivalence_ruleset", "fusion_parent_equivalence_ruleset",
    "canonicalization", "complete_f_coordinate_universe",
    "complete_r_coordinate_universe", "complete_joint_coordinate_universe",
    "scalar_f_coordinate_count", "scalar_r_coordinate_count",
    "joint_coordinate_count", "scalar_gauge_vertex_count",
    "f_character_lattice_rank", "joint_character_lattice_rank",
    "fusion_semantic_parent", "semantic_subject",
)))

const _C7_BODY_FIELDS = (
    "activation", "authority", "level", "original_result_identity_id",
    "resolution_profile", "scope", "compatibility_scope",
    "runtime_contract", "presentation_evidence",
    "context_compatibility_root", "semantic_parent",
    "fusion_receipt_backed_result", "semantic_subject", "kernel_receipt",
    "primary_receipt_evidence_consumed", "context_consumed",
    "complete_automorphism_action_consumed",
    "semantic_orbit_identity_computed", "category_algebra_recomputed",
    "independent_mathematical_replay_consumed", "assurance_status",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "scientific_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_c7(document)
    body = _content_addressed_body(
        document, C7_RESULT_SCHEMA, "result_id", _C7_PREFIX, _C7_TAG,
        _C7_BODY_FIELDS)
    level = body["level"]
    level in ("F", "R") || _reject("compact C7 level is unsupported")
    expected_profile = level == "F" ?
        "one-complete-scalar-f-orbit-from-cr1-receipt-and-admitted-context@candidate-v1" :
        "one-complete-scalar-joint-fr-orbit-from-cr1-receipt-and-admitted-context@candidate-v1"
    expected_scope = level == "F" ?
        "fusion_category_scalar_from_cr1_receipt_with_based_ring_context" :
        "braided_fusion_category_scalar_from_cr1_receipt_with_based_ring_context"
    body["activation"] == "release-candidate" &&
        body["authority"] ==
            "receipt_backed_context_bound_c7_primary_only_no_admission" &&
        body["original_result_identity_id"] isa AbstractString &&
        occursin(r"\AXR2-sha256-[0-9a-f]{64}\z",
                 body["original_result_identity_id"]) &&
        body["resolution_profile"] == expected_profile &&
        body["scope"] == expected_scope &&
        body["compatibility_scope"] == CONTEXT_COMPATIBILITY_SCOPE &&
        body["assurance_status"] == ASSURANCE_STATUS &&
        body["primary_receipt_evidence_consumed"] === true &&
        body["context_consumed"] === true &&
        body["complete_automorphism_action_consumed"] === true &&
        body["semantic_orbit_identity_computed"] === true &&
        body["category_algebra_recomputed"] === false &&
        body["independent_mathematical_replay_consumed"] === false &&
        body["solution_family_exhaustion_computed"] === false &&
        body["solution_set_orbit_partition_computed"] === false &&
        body["global_braiding_enumeration_computed"] === false ||
        _reject("compact C7 result crossed its boundary")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "compact C7")
    _require_reference(body["runtime_contract"], RUNTIME_SCHEMA, "C7 runtime")
    _require_reference(
        body["presentation_evidence"], ADAPTER_SCHEMA,
        "C7 presentation evidence")
    _require_reference(
        body["context_compatibility_root"], IR.LOGICAL_ROOT_SCHEMA,
        "C7 context compatibility")
    _require_reference(
        body["semantic_parent"],
        level == "F" ? BASED_RING_IDENTITY_SCHEMA : SEMANTIC_SUBJECT_SCHEMA,
        "C7 semantic parent")
    _require_reference(
        body["semantic_subject"], SEMANTIC_SUBJECT_SCHEMA,
        "C7 semantic subject")
    if level == "F"
        body["fusion_receipt_backed_result"] === nothing ||
            _reject("F C7 result acquired a fusion-result parent")
    else
        _require_reference(
            body["fusion_receipt_backed_result"], C7_RESULT_SCHEMA,
            "R C7 fusion-result parent")
    end
    kernel = _require_dict(body["kernel_receipt"], "compact C7 kernel")
    Set(String.(keys(kernel))) ==
        (level == "F" ? _F_KERNEL_FIELDS : _R_KERNEL_FIELDS) ||
        _reject("compact C7 kernel has the wrong exact field set")
    kernel["schema"] == "atlas-receipt-backed-fr-subject-kernel@v1-candidate" &&
        kernel["level"] == level && kernel["profile_outcome"] == "PROVED" &&
        kernel["context_profile"] ==
            "admitted-based-ring-equivalence-context@candidate-v1" &&
        kernel["context_reconstruction_completed"] === true &&
        kernel["complete_automorphism_action_consumed"] === true &&
        kernel["exhaustive_based_ring_reenumeration_performed"] === false &&
        kernel["receipt_validation_performed_in_kernel"] === false &&
        kernel["local_category_algebra_recomputed"] === false &&
        kernel["unknown_coordinates_selected"] === false &&
        kernel["solver_invoked"] === false &&
        kernel["semantic_orbit_identity_computed"] === true &&
        kernel["solution_family_exhaustion_computed"] === false &&
        kernel["solution_set_orbit_partition_computed"] === false &&
        kernel["global_braiding_enumeration_computed"] === false &&
        kernel["released_authority"] === false &&
        kernel["product_authority"] === false ||
        _reject("compact C7 kernel crossed its boundary")
    document
end

function _c7_occurrences(document, artifact_id)
    body = _validate_c7(document)["body"]
    rows = Any[
        ("successor_runtime", "successor-runtime", body["runtime_contract"]),
        ("presentation_evidence", "presentation-evidence",
         body["presentation_evidence"]),
        ("atlas_context_compatibility", "atlas-context-compatibility",
         body["context_compatibility_root"]),
        ("semantic_parent", "semantic-parent", body["semantic_parent"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
    ]
    body["fusion_receipt_backed_result"] === nothing || push!(rows, (
        "fusion_c7_result", "fusion-c7-result",
        body["fusion_receipt_backed_result"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

const _SUPPORT_BODY_FIELDS = (
    "activation", "authority", "level", "support_profile",
    "compatibility_scope", "runtime_contract", "presentation_evidence",
    "direct_c7_result", "context_compatibility_root", "semantic_parent",
    "fusion_support", "semantic_subject", "assurance_status",
    "complete_support_accounting", "category_algebra_recomputed",
    "independent_mathematical_replay_consumed", "scientific_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_support(document)
    body = _content_addressed_body(
        document, SUPPORT_SCHEMA, "support_id", _SUPPORT_PREFIX, _SUPPORT_TAG,
        _SUPPORT_BODY_FIELDS)
    level = body["level"]
    level in ("F", "R") || _reject("support level is unsupported")
    expected_profile = level == "F" ?
        "fusion-category-from-complete-scalar-presentation-validity-and-admitted-based-ring-context@candidate-v3" :
        "braided-fusion-category-from-complete-scalar-presentation-validity-fusion-parent-and-admitted-based-ring-context@candidate-v3"
    body["activation"] == "release-candidate" &&
        body["authority"] ==
            "receipt_backed_primary_only_support_no_admission" &&
        body["support_profile"] == expected_profile &&
        body["compatibility_scope"] == CONTEXT_COMPATIBILITY_SCOPE &&
        body["assurance_status"] == ASSURANCE_STATUS &&
        body["complete_support_accounting"] === true &&
        body["category_algebra_recomputed"] === false &&
        body["independent_mathematical_replay_consumed"] === false ||
        _reject("receipt-backed support crossed its boundary")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "support")
    _require_reference(
        body["runtime_contract"], RUNTIME_SCHEMA, "support runtime")
    _require_reference(
        body["presentation_evidence"], ADAPTER_SCHEMA,
        "support presentation evidence")
    _require_reference(
        body["direct_c7_result"], C7_RESULT_SCHEMA,
        "support direct C7 result")
    _require_reference(
        body["context_compatibility_root"], IR.LOGICAL_ROOT_SCHEMA,
        "support context compatibility")
    _require_reference(
        body["semantic_parent"],
        level == "F" ? BASED_RING_IDENTITY_SCHEMA : SEMANTIC_SUBJECT_SCHEMA,
        "support semantic parent")
    _require_reference(
        body["semantic_subject"], SEMANTIC_SUBJECT_SCHEMA,
        "support semantic subject")
    if level == "F"
        body["fusion_support"] === nothing ||
            _reject("F support acquired a fusion-support parent")
    else
        _require_reference(
            body["fusion_support"], SUPPORT_SCHEMA,
            "R support fusion parent")
    end
    document
end

function _support_occurrences(document, artifact_id)
    body = _validate_support(document)["body"]
    rows = Any[
        ("successor_runtime", "successor-runtime", body["runtime_contract"]),
        ("presentation_evidence", "presentation-evidence",
         body["presentation_evidence"]),
        ("direct_c7_result", "direct-c7-result", body["direct_c7_result"]),
        ("atlas_context_compatibility", "atlas-context-compatibility",
         body["context_compatibility_root"]),
        ("semantic_parent", "semantic-parent", body["semantic_parent"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
    ]
    body["fusion_support"] === nothing || push!(rows, (
        "fusion_support", "fusion-support", body["fusion_support"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

const _CLAIM_BODY_FIELDS = (
    "activation", "authority", "claim_contract", "level", "subject_kind",
    "asserted_proposition", "asserted_value", "equivalence_profile",
    "compatibility_scope", "runtime_contract", "support_record",
    "semantic_subject", "semantic_claim_key_compatibility_root",
    "required_parent_claim", "assurance_status", "record_is_scientific_claim",
    "independent_mathematical_replay_consumed",
    "complete_claim_support_accounting", "scientific_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_claim(document)
    body = _content_addressed_body(
        document, CLAIM_SCHEMA, "claim_id", _CLAIM_PREFIX, _CLAIM_TAG,
        _CLAIM_BODY_FIELDS)
    level = body["level"]
    level in ("F", "R") || _reject("claim level is unsupported")
    expected_kind = level == "F" ? "fusion_parent" : "braided_parent"
    expected_proposition = level == "F" ?
        "fusion_category" : "braided_fusion_category"
    expected_equivalence = level == "F" ?
        "equivalence@v1" : "equivalence@v1-joint-fr-gauge@2"
    body["activation"] == "release-candidate" &&
        body["authority"] ==
            "primary_receipt_backed_candidate_claim_no_admission" &&
        body["claim_contract"] ==
            "successor-nfr-predicate-claims@candidate-v1" &&
        body["subject_kind"] == expected_kind &&
        body["asserted_proposition"] == expected_proposition &&
        body["asserted_value"] == "PROVED" &&
        body["equivalence_profile"] == expected_equivalence &&
        body["compatibility_scope"] == CLAIM_COMPATIBILITY_SCOPE &&
        body["assurance_status"] == ASSURANCE_STATUS &&
        body["record_is_scientific_claim"] === true &&
        body["independent_mathematical_replay_consumed"] === false &&
        body["complete_claim_support_accounting"] === true ||
        _reject("receipt-backed claim crossed its primary-only boundary")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "claim")
    _require_reference(
        body["runtime_contract"], RUNTIME_SCHEMA, "claim runtime")
    _require_reference(
        body["support_record"], SUPPORT_SCHEMA, "claim support")
    _require_reference(
        body["semantic_subject"], SEMANTIC_SUBJECT_SCHEMA,
        "claim semantic subject")
    _require_reference(
        body["semantic_claim_key_compatibility_root"], IR.LOGICAL_ROOT_SCHEMA,
        "claim semantic-key compatibility root")
    _require_reference(
        body["required_parent_claim"],
        level == "F" ? IR.LOGICAL_ROOT_SCHEMA : CLAIM_SCHEMA,
        "claim required parent")
    document
end

function _claim_occurrences(document, artifact_id)
    body = _validate_claim(document)["body"]
    rows = (
        ("successor_runtime", "successor-runtime", body["runtime_contract"]),
        ("support_record", "support-record", body["support_record"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
        ("semantic_claim_key", "semantic-claim-key",
         body["semantic_claim_key_compatibility_root"]),
        ("required_parent_claim", "required-parent-claim",
         body["required_parent_claim"]),
    )
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

const _RUNTIME_BODY_FIELDS = (
    "activation", "authority", "base_cr1_runtime_contract",
    "base_atlas_runtime_contract", "profile_registry",
    "effective_component_registry", "profile_component_binding",
    "receipt_backed_c7_component_bindings", "compatibility_scopes",
    "components", "exact_source_bytes_required",
    "caller_selected_callbacks",
    "matrix_or_additional_family_completion_claimed",
    "scientific_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_runtime(document)
    body = _content_addressed_body(
        document, RUNTIME_SCHEMA, "runtime_id", _RUNTIME_PREFIX, _RUNTIME_TAG,
        _RUNTIME_BODY_FIELDS)
    body["activation"] == "release-candidate" &&
        body["authority"] ==
            "combined_exact_byte_runtime_no_verdict_no_writer" &&
        body["profile_registry"] == Dict{String,Any}(
            "schema" => IR.PROFILE_REGISTRY_SCHEMA,
            "registry_id" => LAYER37_PROFILE_REGISTRY_ID) &&
        body["compatibility_scopes"] == COMPATIBILITY_SCOPES &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["matrix_or_additional_family_completion_claimed"] === false ||
        _reject("combined successor Runtime crossed its boundary")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, "successor Runtime")
    _require_reference(
        body["base_cr1_runtime_contract"], IR.RUNTIME_CONTRACT_SCHEMA,
        "successor Runtime CR-1 base")
    _require_reference(
        body["base_atlas_runtime_contract"], "json-document-source@v1",
        "successor Runtime Atlas base")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "successor Runtime effective component")
    try
        CI.validate_identity(
            body["profile_component_binding"]; expected_namespace = "VC")
    catch error
        _reject("successor Runtime profile-component binding is invalid: " *
                sprint(showerror, error))
    end
    bindings = body["receipt_backed_c7_component_bindings"]
    bindings isa AbstractVector && length(bindings) == 2 &&
        [row["level"] for row in bindings] == ["F", "R"] ||
        _reject("successor Runtime C7 component bindings changed")
    for row in bindings
        _require_keys(row, ("level", "component"), "Runtime C7 binding")
        try
            CI.validate_identity(row["component"]; expected_namespace = "VC")
        catch error
            _reject("Runtime C7 component identity is invalid: " *
                    sprint(showerror, error))
        end
    end
    components = body["components"]
    components isa AbstractVector ||
        _reject("successor Runtime components are not an array")
    names = String[]
    for row in components
        item = _require_keys(
            row, ("logical_name", "artifact"), "Runtime source component")
        item["logical_name"] isa AbstractString &&
            !isempty(item["logical_name"]) ||
            _reject("Runtime source logical name is invalid")
        push!(names, String(item["logical_name"]))
        _require_reference(
            item["artifact"], _SOURCE_PROFILES,
            "Runtime source component"; source_media = true)
    end
    names == sort(unique(names)) ||
        _reject("successor Runtime source list is not canonical")
    document
end

function _runtime_occurrences(document, artifact_id)
    body = _validate_runtime(document)["body"]
    rows = Any[
        ("base_cr1_runtime", "base-cr1-runtime",
         body["base_cr1_runtime_contract"]),
        ("base_atlas_runtime", "base-atlas-runtime",
         body["base_atlas_runtime_contract"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    for (index, row) in enumerate(body["components"])
        push!(rows, (
            "validator_component",
            "component-source-" * lpad(string(index - 1), 8, '0'),
            row["artifact"]))
    end
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _validate_overlay_artifact(schema, document, artifact_id)
    if schema == ADAPTER_SCHEMA
        validated = _validate_adapter(document)
        return validated, _adapter_occurrences(validated, artifact_id)
    elseif schema == BASED_RING_IDENTITY_SCHEMA
        validated = _validate_based_ring_identity(document)
        validated["id"] == artifact_id ||
            _reject("based-ring artifact address differs from BR2 identity")
        return validated, IR.DependencyOccurrence[]
    elseif schema == SEMANTIC_SUBJECT_SCHEMA
        validated = _validate_semantic_subject(document)
        validated["semantic_subject_id"] == artifact_id ||
            _reject("semantic-subject artifact address changed")
        return validated, _semantic_occurrences(validated, artifact_id)
    elseif schema == C7_RESULT_SCHEMA
        validated = _validate_c7(document)
        validated["result_id"] == artifact_id ||
            _reject("C7 artifact address changed")
        return validated, _c7_occurrences(validated, artifact_id)
    elseif schema == SUPPORT_SCHEMA
        validated = _validate_support(document)
        validated["support_id"] == artifact_id ||
            _reject("support artifact address changed")
        return validated, _support_occurrences(validated, artifact_id)
    elseif schema == CLAIM_SCHEMA
        validated = _validate_claim(document)
        validated["claim_id"] == artifact_id ||
            _reject("claim artifact address changed")
        return validated, _claim_occurrences(validated, artifact_id)
    elseif schema == RUNTIME_SCHEMA
        validated = _validate_runtime(document)
        validated["runtime_id"] == artifact_id ||
            _reject("successor Runtime artifact address changed")
        return validated, _runtime_occurrences(validated, artifact_id)
    end
    _reject("unknown layer-37 successor profile")
end

function _resolved_document(documents, reference, expected_schema, label)
    _require_reference(reference, expected_schema, label)
    artifact_id = String(reference["artifact_id"])
    document = get(documents, artifact_id, nothing)
    document isa AbstractDict ||
        _reject(label * " has no independently validated exact document")
    document
end

function _reconstruct_semantic_subject(document, documents)
    body = _validate_semantic_subject(document)["body"]
    based_ring = _resolved_document(
        documents, body["based_ring_identity"], BASED_RING_IDENTITY_SCHEMA,
        "semantic subject based ring")
    _validate_based_ring_identity(based_ring)
    based_ring["id"] == body["based_ring_identity"]["artifact_id"] ||
        _reject("semantic subject based-ring outer address changed")
    payload = Dict{String,Any}(
        "schema" => _SPINE_KEY_SCHEMA,
        "level" => body["level"],
        "based_ring_identity" => based_ring,
        "canonical_f_orbit_signature" =>
            body["canonical_f_orbit_signature"],
    )
    if body["level"] == "R"
        payload["canonical_joint_fr_orbit_signature"] =
            body["canonical_joint_fr_orbit_signature"]
    end
    expected = CI.mint_identity(
        _SPINE_DOMAINS[body["level"]], "SP", payload)
    expected["id"] == body["original_identity_id"] ||
        _reject("compact semantic subject does not reconstruct its SP2 identity")
    expected
end

function _validate_adapter_source_closure(body, documents)
    route = String(body["route"])
    role = String(body["source_role"])
    expected_root_schema = route == "scalar_category" ?
        IR.SCALAR_RUNTIME_ROOT_SCHEMA : IR.A1_RUNTIME_ROOT_SCHEMA
    expected_legacy_schema = route == "scalar_category" ?
        IR.SCALAR_ROOT_SCHEMA : IR.A1_ROOT_SCHEMA
    expected_roles = route == "scalar_category" ?
        Set(("fusion_parent", "braided_child")) :
        Set(("symmetry_braided",))

    assembly = _resolved_document(
        documents, body["closure_root"], IR.RECEIPT_ASSEMBLY_SCHEMA,
        "adapter source receipt assembly")
    state = _resolved_document(
        documents, body["receipt_state"], IR.RECEIPT_STATE_SCHEMA,
        "adapter source receipt state")
    runtime_root = _resolved_document(
        documents, body["receipt_root"], expected_root_schema,
        "adapter source runtime root")
    assembly_body = assembly["body"]
    state_body = state["body"]
    runtime_body = runtime_root["body"]
    assembly_body["receipt_state"] == body["receipt_state"] &&
        assembly_body["receipt_root"] == body["receipt_root"] &&
        state_body["receipt_root"] == body["receipt_root"] &&
        runtime_body["closure_runtime_contract"] == body["runtime_contract"] ||
        _reject("adapter source assembly/state/runtime binding changed")
    assembly_body["receipt_count"] == length(state_body["receipts"]) &&
        assembly_body["dependency_edge_count"] ==
            length(state_body["dependency_edges"]) &&
        assembly_body["conflict_count"] == length(state_body["conflicts"]) ||
        _reject("adapter source assembly accounting changed")

    roles = String[String(row["role"]) for row in state_body["receipts"]]
    Set(roles) == expected_roles && length(roles) == length(expected_roles) ||
        _reject("adapter source state changed its complete route-role set")
    selected = [
        row for row in state_body["receipts"] if row["role"] == role]
    length(selected) == 1 ||
        _reject("adapter source role is absent or repeated in receipt state")
    row = only(selected)
    receipt = body["source_receipt"]
    row["receipt"] == body["source_receipt_reference"] &&
        row["outcome"] == receipt["body"]["outcome"] &&
        row["parent_receipt_ids"] == receipt["body"]["parent_receipt_ids"] ||
        _reject("adapter source state differs from its exact receipt")

    legacy = _resolved_document(
        documents, runtime_body["legacy_root"], expected_legacy_schema,
        "adapter source legacy route root")
    legacy_body = legacy["body"]
    if route == "scalar_category" && role == "fusion_parent"
        legacy_body["fusion_receipt"] == body["source_receipt_reference"] &&
            legacy_body["fusion_proposal"] == body["source_presentation"] ||
            _reject("scalar F adapter differs from its legacy route root")
    elseif route == "scalar_category" && role == "braided_child"
        legacy_body["braided_receipt"] == body["source_receipt_reference"] &&
            legacy_body["braided_proposal"] == body["source_presentation"] ||
            _reject("scalar R adapter differs from its legacy route root")
    else
        legacy_body["symmetry_receipt"] == body["source_receipt_reference"] &&
            legacy_body["symmetry_proposal"] == body["source_presentation"] ||
            _reject("symmetry adapter differs from its legacy route root")
    end
    nothing
end

function _validate_overlay_joins(documents)
    runtime_documents = [document for document in values(documents)
                         if document isa AbstractDict &&
                         get(document, "schema", nothing) == RUNTIME_SCHEMA]
    length(runtime_documents) == 1 ||
        _reject("layer-37 graph does not contain exactly one successor Runtime")
    runtime = only(runtime_documents)
    runtime_id = runtime["runtime_id"]

    adapters = Dict{Tuple{String,String},Any}()
    for document in values(documents)
        document isa AbstractDict &&
            get(document, "schema", nothing) == ADAPTER_SCHEMA || continue
        body = document["canonical_identity"]["payload"]
        key = (String(body["route"]), String(body["record_level"]))
        haskey(adapters, key) &&
            _reject("layer-37 graph repeats one adapter route/level")
        adapters[key] = document
    end
    Set(keys(adapters)) == Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R"))) ||
        _reject("layer-37 graph changed its complete adapter route/level set")
    for route in ("scalar_category", "a1_symmetry")
        fusion = adapters[(route, "F")]
        braided = adapters[(route, "R")]
        fusion_body = fusion["canonical_identity"]["payload"]
        braided_body = braided["canonical_identity"]["payload"]
        for field in (
                "closure_manifest_id", "closure_root", "receipt_state",
                "receipt_root", "runtime_contract")
            fusion_body[field] == braided_body[field] ||
                _reject("F/R adapters changed their shared " * field)
        end
        parent = only(braided_body["parent_adapter_records"])
        parent["canonical_identity"] == fusion["canonical_identity"] &&
            parent["id"] == fusion["adapter_record_id"] ||
            _reject("R adapter changed its exact F adapter parent")
    end

    for document in values(documents)
        document isa AbstractDict || continue
        schema = get(document, "schema", nothing)
        if schema == ADAPTER_SCHEMA
            body = document["canonical_identity"]["payload"]
            receipt = _resolved_document(
                documents, body["source_receipt_reference"],
                IR.VERIFICATION_RECEIPT_SCHEMA, "adapter source receipt")
            receipt == body["source_receipt"] ||
                _reject("adapter embedded receipt differs from resolved bytes")
            _validate_adapter_source_closure(body, documents)
        elseif schema == SEMANTIC_SUBJECT_SCHEMA
            _reconstruct_semantic_subject(document, documents)
        elseif schema == C7_RESULT_SCHEMA
            body = document["body"]
            body["runtime_contract"]["artifact_id"] == runtime_id ||
                _reject("C7 result selected another successor Runtime")
            adapter = _resolved_document(
                documents, body["presentation_evidence"], ADAPTER_SCHEMA,
                "C7 adapter")
            adapter["canonical_identity"]["payload"]["record_level"] ==
                body["level"] || _reject("C7 result and adapter levels differ")
            subject = _resolved_document(
                documents, body["semantic_subject"], SEMANTIC_SUBJECT_SCHEMA,
                "C7 semantic subject")
            subject["body"]["level"] == body["level"] ||
                _reject("C7 result and semantic-subject levels differ")
            _reconstruct_semantic_subject(subject, documents)
            if body["level"] == "F"
                parent = _resolved_document(
                    documents, body["semantic_parent"],
                    BASED_RING_IDENTITY_SCHEMA, "F C7 based-ring parent")
                parent == _resolved_document(
                    documents, subject["body"]["based_ring_identity"],
                    BASED_RING_IDENTITY_SCHEMA, "F C7 subject based ring") ||
                    _reject("F C7 parent differs from its subject based ring")
            else
                parent = _resolved_document(
                    documents, body["semantic_parent"],
                    SEMANTIC_SUBJECT_SCHEMA, "R C7 F semantic parent")
                parent["body"]["level"] == "F" ||
                    _reject("R C7 semantic parent is not F")
                fusion = _resolved_document(
                    documents, body["fusion_receipt_backed_result"],
                    C7_RESULT_SCHEMA, "R C7 F result")
                fusion["body"]["level"] == "F" &&
                    fusion["body"]["runtime_contract"] ==
                        body["runtime_contract"] &&
                    fusion["body"]["context_compatibility_root"] ==
                        body["context_compatibility_root"] &&
                    fusion["body"]["semantic_subject"] ==
                        body["semantic_parent"] ||
                    _reject("R C7 result changed its exact F-result join")
            end
        elseif schema == SUPPORT_SCHEMA
            body = document["body"]
            body["runtime_contract"]["artifact_id"] == runtime_id ||
                _reject("support selected another successor Runtime")
            c7 = _resolved_document(
                documents, body["direct_c7_result"], C7_RESULT_SCHEMA,
                "support C7 result")
            for field in (
                    "level", "runtime_contract", "presentation_evidence",
                    "context_compatibility_root", "semantic_parent",
                    "semantic_subject")
                c7["body"][field] == body[field] ||
                    _reject("support/C7 join changed " * field)
            end
            if body["level"] == "R"
                fusion_support = _resolved_document(
                    documents, body["fusion_support"], SUPPORT_SCHEMA,
                    "R support F parent")
                fusion_c7 = _resolved_document(
                    documents, c7["body"]["fusion_receipt_backed_result"],
                    C7_RESULT_SCHEMA, "R support F C7 parent")
                fusion_support["body"]["level"] == "F" &&
                    fusion_support["body"]["direct_c7_result"]["artifact_id"] ==
                        fusion_c7["result_id"] ||
                    _reject("R support changed its F support/C7 join")
            end
        elseif schema == CLAIM_SCHEMA
            body = document["body"]
            body["runtime_contract"]["artifact_id"] == runtime_id ||
                _reject("claim selected another successor Runtime")
            support = _resolved_document(
                documents, body["support_record"], SUPPORT_SCHEMA,
                "claim support")
            support["body"]["level"] == body["level"] &&
                support["body"]["runtime_contract"] ==
                    body["runtime_contract"] &&
                support["body"]["semantic_subject"] ==
                    body["semantic_subject"] ||
                _reject("claim/support exact join changed")
            if body["level"] == "R"
                parent = _resolved_document(
                    documents, body["required_parent_claim"], CLAIM_SCHEMA,
                    "R claim F parent")
                parent["body"]["level"] == "F" &&
                    support["body"]["fusion_support"]["artifact_id"] ==
                        parent["body"]["support_record"]["artifact_id"] ||
                    _reject("R claim changed its F claim/support parent")
            end
        end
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

function _terminal_manifest_reference()
    Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => TERMINAL_MANIFEST_ID,
        "artifact_schema" => IR.CLOSURE_MANIFEST_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => 2472089,
        "sha256" =>
            "4a11953479f73cacd2873e810d25036a7499bcaa44d7abf573905274c7ebc3e1",
    )
end

function _terminal_registry_reference()
    Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => TERMINAL_PROFILE_REGISTRY_ID,
        "artifact_schema" => IR.PROFILE_REGISTRY_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => 74921,
        "sha256" =>
            "003b1008ad8e5e3748da1119c1c0b9e0c274967af455c26aa5e4ed5556cdbfe9",
    )
end

function _terminal_root_reference()
    Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => TERMINAL_ROOT_ID,
        "artifact_schema" =>
            "scientific-category-release-partition-origin-support-qualification@v1-candidate",
        "media_type" => "application/json",
        "byte_count" => 8370,
        "sha256" =>
            "f63d1bdd3b68a72ce0c2a9c37d8d67efacd0d9db535f9ad01e537f1b79ca2746",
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
    "terminal_profile_registry", "layer37_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles",
    "excluded_terminal_profiles", "layer_artifact_ids",
    "layer_dependency_occurrences", "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed30_local_artifact_validation_replayed",
    "successor7_identity_validation_replayed",
    "successor7_typed_occurrence_extraction_replayed",
    "successor7_resolved_join_validation_replayed",
    "independent_layer37_implementation",
    "independent_layer37_execution_observed",
    "implementation_source_binding_complete",
    "c7_kernel_mathematics_recomputed",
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

"""Create an explicit no-authority receipt for one exact layer-37 replay."""
function layer37_receipt(result::Layer37ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_37_profile_subset_replay_no_scientific_or_release_authority",
        "terminal_manifest" => _terminal_manifest_reference(),
        "terminal_root" => _terminal_root_reference(),
        "terminal_profile_registry" => _terminal_registry_reference(),
        "layer37_profile_registry_id" => LAYER37_PROFILE_REGISTRY_ID,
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
        "fixed30_local_artifact_validation_replayed" => true,
        "successor7_identity_validation_replayed" => true,
        "successor7_typed_occurrence_extraction_replayed" => true,
        "successor7_resolved_join_validation_replayed" => true,
        "independent_layer37_implementation" => true,
        "independent_layer37_execution_observed" => true,
        "implementation_source_binding_complete" => false,
        "c7_kernel_mathematics_recomputed" =>
            result.c7_kernel_mathematics_recomputed,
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
    validate_layer37_receipt(document)
end

function validate_layer37_receipt(document)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-37 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-37 receipt header changed")
    body = _require_keys(
        object["body"], _RECEIPT_BODY_FIELDS, "layer-37 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-37 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_37_profile_subset_replay_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == _terminal_manifest_reference() &&
        body["terminal_root"] == _terminal_root_reference() &&
        body["terminal_profile_registry"] == _terminal_registry_reference() &&
        body["layer37_profile_registry_id"] == LAYER37_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 37 &&
        body["excluded_terminal_profile_count"] == 48 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 904 &&
        body["layer_occurrence_count"] == 822 ||
        _reject("layer-37 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER37_SCHEMAS)) ||
        _reject("layer-37 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 48 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER37_SCHEMAS)) ||
        _reject("layer-37 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 904 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-37 receipt artifact set is not canonical and complete")
    occurrence_rows = body["layer_dependency_occurrences"]
    occurrence_rows isa AbstractVector && length(occurrence_rows) == 822 ||
        _reject("layer-37 receipt occurrence set changed cardinality")
    occurrence_keys = Tuple{String,String,String,String}[]
    for row in occurrence_rows
        item = _require_keys(
            row,
            ("dependent_artifact_id", "occurrence", "role",
             "dependency_artifact_id"), "layer-37 receipt occurrence")
        push!(occurrence_keys, (
            String(item["dependent_artifact_id"]),
            String(item["occurrence"]), String(item["role"]),
            String(item["dependency_artifact_id"])))
    end
    occurrence_keys == sort(unique(occurrence_keys)) ||
        _reject("layer-37 receipt occurrences are not a canonical set")
    for field in (
            "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
            "fixed30_local_artifact_validation_replayed",
            "successor7_identity_validation_replayed",
            "successor7_typed_occurrence_extraction_replayed",
            "successor7_resolved_join_validation_replayed",
            "independent_layer37_implementation",
            "independent_layer37_execution_observed")
        body[field] === true ||
            _reject("layer-37 receipt omitted positive scoped evidence")
    end
    for field in (
            "implementation_source_binding_complete",
            "c7_kernel_mathematics_recomputed", "complete_terminal_profile_replay",
            "independent_full_release_closure",
            "complete_authority_acceptance_closure",
            "complete_execution_influence_closure", "exact_source_byte_closure",
            "complete_artifact_occurrence_release_closure",
            "portable_package_complete", "out_of_package_trust_selected",
            "fresh_release_replay_complete", "scientific_authority",
            "release_authority", "admission_authority",
            "current_view_authority", "writer_authority", "product_authority",
            "external_union_authority", "genesis_authority")
        body[field] === false ||
            _reject("layer-37 receipt crossed its explicit no-authority boundary")
    end
    object
end

"""Replay the first 37 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer37(
        archive_directory::AbstractString,
        manifest_id::AbstractString = TERMINAL_MANIFEST_ID)
    # The caller selects one exact content-addressed root.  Current and frozen
    # archives are distinguished by that root's bytes, not by treating one
    # pre-release snapshot SHA as part of the scientific profile semantics.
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
    registry = validate_layer37_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(registry)
    layer_profiles = sort(collect(_LAYER37_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER37_SCHEMAS)))

    documents = Dict{String,Any}()
    extracted = IR.DependencyOccurrence[]
    layer_artifact_ids = String[]
    for artifact_id in sort(collect(keys(references)))
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        schema in _LAYER37_SCHEMAS || continue
        push!(layer_artifact_ids, artifact_id)
        descriptor = descriptors[schema]
        document, occurrences = if schema in _OVERLAY_SCHEMAS
            parsed = IR.parse_exact_json_bytes(bytes_by_id[artifact_id])
            _validate_overlay_artifact(schema, parsed, artifact_id)
        else
            try
                IR._validate_profile_artifact(
                    descriptor, reference, bytes_by_id[artifact_id],
                    Dict{String,IR.ProfileHandler}(), artifact_id)
            catch error
                _reject("fixed-30 artifact validation failed for " * schema *
                        ": " * sprint(showerror, error))
            end
        end
        if document isa AbstractDict
            try
                IR._validate_embedded_reference_bindings(document, references)
            catch error
                _reject("layer-37 embedded reference binding failed: " *
                        sprint(showerror, error))
            end
        end
        documents[artifact_id] = document
        rules = IR._profile_rules(descriptor)
        seen = Set{String}()
        for occurrence in occurrences
            occurrence isa IR.DependencyOccurrence ||
                _reject("layer-37 profile emitted an untyped occurrence")
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("layer-37 profile emitted an occurrence for another artifact")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("layer-37 profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("layer-37 profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("layer-37 profile emitted an unregistered role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("layer-37 occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("layer-37 occurrence target has the wrong profile")
            push!(extracted, occurrence)
        end
    end
    _validate_overlay_joins(documents)
    sort!(extracted; by = _edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER37_SCHEMAS || continue
        push!(declared, IR.DependencyOccurrence(
            dependent, String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"])))
    end
    extracted == declared ||
        _reject("terminal manifest differs from layer-37 extracted occurrences")

    Layer37ReplayResult(
        manifest_id,
        registry_id,
        37,
        length(registry["body"]["profiles"]) - 37,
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

end # module ScalarA1ReleaseIndependentLayer37Replay
