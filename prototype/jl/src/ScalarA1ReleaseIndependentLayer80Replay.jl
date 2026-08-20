"""Independent 70-to-80 replay of the scalar/A1 category release basis.

This additive reader preserves the independently replayed 70-profile C7
predecessor and validates the two archived route-local source closures, their
embedded registries, four canonical ``spec@v3`` transports, the recorded exact
runtime attestation, and the six release-basis proposition profiles.  It
reconstructs every release identity and every resolved join in Julia without
importing the Python release-candidate implementation.

The positive result is deliberately finite and pre-activation: four exact
presentation memberships, their candidate assurance joins, one complete
multiplicity-free R-level pair disposition, and one partition of the supplied
two-member scope.  It does not establish assurance qualification, proposal
origin support, current-scope or domain closure, census completeness, novelty,
global category uniqueness, multiplicity-bearing equivalence, or any release,
writer, product, or scientific authority.
"""
module ScalarA1ReleaseIndependentLayer80Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer70Replay.jl"))
using .ScalarA1ReleaseIndependentLayer70Replay

const L70 = ScalarA1ReleaseIndependentLayer70Replay
const L66 = L70.L66
const L62 = L70.L62
const L58 = L70.L58
const L49 = L70.L49
const L37 = L70.L37
const IR = L70.IR
const CI = L70.CI

export Layer80ReplayRejected, Layer80ReplayResult,
       validate_layer80_registry, replay_terminal_layer80,
       layer80_receipt, validate_layer80_receipt,
       LAYER80_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L70.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L70.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L70.TERMINAL_ROOT_ID
const LAYER70_PROFILE_REGISTRY_ID = L70.LAYER70_PROFILE_REGISTRY_ID
const LAYER80_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "5447e7b259dec77d6876ed04ff37633cb33d5a3650e3ff4d5c1187da51e07b81"

const PROFILE_REGISTRY_SCHEMA =
    "closed-artifact-profile-registry@v1-candidate"
const CLOSURE_MANIFEST_SCHEMA =
    "closed-artifact-closure-manifest@v1-candidate"
const SPEC_SCHEMA = "spec@v3"
const RUNTIME_ATTESTATION_SCHEMA = "exact-runtime-attestation@v3"
const ROUTE_SCHEMA =
    "scientific-category-release-route-manifest@v1-candidate"
const ASSURANCE_SCHEMA =
    "scientific-category-release-assurance@v1-candidate"
const MEMBERSHIP_SCHEMA =
    "scientific-category-release-membership@v2-candidate"
const PAIR_SCHEMA =
    "scientific-category-release-pair-disposition@v2-candidate"
const SCOPE_SCHEMA =
    "scientific-category-release-selected-scope@v2-candidate"
const PARTITION_SCHEMA =
    "scientific-category-release-scope-partition@v2-candidate"

const ROUTE_BODY_SCHEMA =
    "scientific-category-release-route-manifest-body@v1"
const ASSURANCE_BODY_SCHEMA =
    "scientific-category-release-assurance-body@v1"
const MEMBERSHIP_BODY_SCHEMA =
    "scientific-category-release-membership-body@v2"
const PAIR_BODY_SCHEMA =
    "scientific-category-release-pair-disposition-body@v2"
const SCOPE_BODY_SCHEMA =
    "scientific-category-release-selected-scope-body@v2"
const PARTITION_BODY_SCHEMA =
    "scientific-category-release-scope-partition-body@v2"
const MATH_F_BODY_SCHEMA =
    "scientific-fusion-category-mathematical-identity-body@v1"
const MATH_R_BODY_SCHEMA =
    "scientific-braided-category-mathematical-identity-body@v1"
const ROLE_REQUIREMENT_SCHEMA =
    "scientific-category-release-role-requirement@v1"
const ROLE_BINDING_SCHEMA =
    "scientific-category-release-role-binding@v1"
const PAIR_SUBJECT_SCHEMA =
    "scientific-category-release-pair-subject@v2"
const PARTITION_CLASS_SCHEMA =
    "scientific-category-release-partition-class@v2"
const PARTITION_PROOF_SCHEMA =
    "scientific-category-release-partition-proof@v2"

const _NEW_SCHEMAS = Set((
    PROFILE_REGISTRY_SCHEMA, CLOSURE_MANIFEST_SCHEMA, SPEC_SCHEMA,
    RUNTIME_ATTESTATION_SCHEMA, ROUTE_SCHEMA, ASSURANCE_SCHEMA,
    MEMBERSHIP_SCHEMA, PAIR_SCHEMA, SCOPE_SCHEMA, PARTITION_SCHEMA,
))
const _LAYER80_SCHEMAS = union(copy(L70._LAYER70_SCHEMAS), _NEW_SCHEMAS)

const _CATEGORICAL_PROFILES = Dict(
    "F" => "fusion-category@v1",
    "R" => "braided-fusion-category@v1",
)
# The complete multiplicity-free scalar F and joint F/R orbit identities were
# independently established by the immutable layer-70 predecessor.  Layer 80
# consumes those identities and does not replace their mathematical proof.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
const _MATHEMATICAL_RULESETS = Dict(
    "F" => "equivalence@v1",
    "R" => "equivalence@v1-joint-fr-gauge@2",
)
const _LOGICAL_SCHEMAS = Dict(
    "F" => L49.F_LOGICAL_SCHEMA,
    "R" => L49.R_LOGICAL_SCHEMA,
)
const _SUPPORTED_ROUTES = Set(("scalar_category", "a1_symmetry"))
const _FALSE_AUTHORITY_FIELDS = (
    "released_authority", "released_category_identity_authority",
    "released_membership_authority", "released_pair_disposition_authority",
    "selected_scope_uniqueness_authority", "current_scope_authority",
    "domain_coverage_authority", "census_authority", "novelty_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "genesis_authority",
)

const _DOCUMENT_PROFILES = Dict(
    ROUTE_SCHEMA => (
        "route_manifest_id",
        "autotqft.category.release-route-manifest@candidate-v1", "RRM",
        ROUTE_BODY_SCHEMA),
    ASSURANCE_SCHEMA => (
        "assurance_id",
        "autotqft.category.release-assurance@candidate-v1", "RAS",
        ASSURANCE_BODY_SCHEMA),
    MEMBERSHIP_SCHEMA => (
        "membership_id",
        "autotqft.category.release-membership@candidate-v2", "RCM",
        MEMBERSHIP_BODY_SCHEMA),
    PAIR_SCHEMA => (
        "pair_disposition_id",
        "autotqft.category.release-pair@candidate-v2", "RPD",
        PAIR_BODY_SCHEMA),
    SCOPE_SCHEMA => (
        "selected_scope_id",
        "autotqft.category.release-selected-scope@candidate-v2", "RSC",
        SCOPE_BODY_SCHEMA),
    PARTITION_SCHEMA => (
        "partition_id",
        "autotqft.category.release-scope-partition@candidate-v2", "RSP",
        PARTITION_BODY_SCHEMA),
)
const _MATH_PROFILES = Dict(
    "F" => (
        "autotqft.category.mathematical-identity.f@candidate-v1", "CFI",
        MATH_F_BODY_SCHEMA),
    "R" => (
        "autotqft.category.mathematical-identity.r@candidate-v1", "CRI",
        MATH_R_BODY_SCHEMA),
)

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer80-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer80-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer80-replay-sha256-"
const _SPEC_PREFIX = "category-production-spec-v3-sha256-"
const _SUBJECT_PREFIX = "category-release-subject-sha256-"
const _SUBJECT_TAG = "autotqft-category-release-pair-subject@v2"

struct Layer80ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer80ReplayRejected) = print(io, error.message)

struct Layer80ReplayResult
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
    route_source_closures_validated::Bool
    embedded_profile_registries_validated::Bool
    canonical_spec_roundtrips_reconstructed::Bool
    recorded_runtime_attestation_validated::Bool
    release_route_inventories_replayed::Bool
    candidate_assurance_joins_replayed::Bool
    pure_membership_propositions_replayed::Bool
    complete_scalar_pair_disposition_replayed::Bool
    supplied_scope_partition_replayed::Bool
    multiplicity_free_scope_enforced::Bool
    category_algebra_recomputed::Bool
    assurance_qualification_established::Bool
    proposal_origin_support_established::Bool
    current_scope_established::Bool
    category_uniqueness_established::Bool
    complete_terminal_profile_replay::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer80ReplayRejected(String(message)))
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
    L70._artifact_reference(
        artifact_id, artifact_schema, raw; media_type=media_type)
end

function _require_reference(reference, expected, label;
                            media_type="application/json")
    L70._require_reference(
        reference, expected, label; media_type=media_type)
end

function _same_identity(left, right, label)
    try
        CI.validate_identity(left)
        CI.validate_identity(right)
    catch error
        _reject(label * " is not a collision-safe exact identity: " *
                sprint(showerror, error))
    end
    left["id"] == right["id"] && left == right ||
        _reject(label * " changed exact identity")
    left
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _reference_for_document(document, schema)
    id_field = _DOCUMENT_PROFILES[schema][1]
    _artifact_reference(
        document[id_field], schema, IR.canonical_stream_bytes(document))
end

function _descriptor(schema, identity_profile, rules)
    extraction = isempty(rules) ? "no-dependencies@v1" :
        "fixed-scalar-a1-release-occurrences@v1"
    L49._descriptor(schema, identity_profile, rules, extraction)
end

function _new_descriptors()
    all_schemas = sort(collect(_LAYER80_SCHEMAS))
    presentation_schemas = (L49.F_LOGICAL_SCHEMA, L49.R_LOGICAL_SCHEMA)
    Dict{String,Any}(
        PROFILE_REGISTRY_SCHEMA => _descriptor(
            PROFILE_REGISTRY_SCHEMA,
            "embedded-closed-artifact-profile-registry-content-address@v1", ()),
        CLOSURE_MANIFEST_SCHEMA => _descriptor(
            CLOSURE_MANIFEST_SCHEMA,
            "embedded-closed-artifact-manifest-content-address@v1", (
                ("embedded_closure_artifact", Tuple(all_schemas)),
                ("embedded_profile_registry", (PROFILE_REGISTRY_SCHEMA,)),
            )),
        SPEC_SCHEMA => _descriptor(
            SPEC_SCHEMA,
            "canonical-duplicate-rejecting-production-spec-v3@candidate-v1", ()),
        RUNTIME_ATTESTATION_SCHEMA => _descriptor(
            RUNTIME_ATTESTATION_SCHEMA,
            "portable-recorded-runtime-attestation-v3@candidate-v1", ()),
        ROUTE_SCHEMA => _descriptor(
            ROUTE_SCHEMA,
            "scalar-a1-release-route-manifest-content-address@v1", (
                ("additional_release_artifact", Tuple(all_schemas)),
                ("route_role_artifact", Tuple(all_schemas)),
                ("source_closure_artifact", Tuple(all_schemas)),
                ("source_closure_manifest", (CLOSURE_MANIFEST_SCHEMA,)),
                ("source_profile_registry", (PROFILE_REGISTRY_SCHEMA,)),
            )),
        ASSURANCE_SCHEMA => _descriptor(
            ASSURANCE_SCHEMA,
            "scalar-a1-release-assurance-content-address@v1", (
                ("assured_presentation", presentation_schemas),
                ("candidate_membership_receipt",
                 (L66.MEMBERSHIP_RECEIPT_SCHEMA,)),
                ("fusion_parent_assurance", (ASSURANCE_SCHEMA,)),
                ("independent_c7_replay", (L70.REPLAY_SCHEMA,)),
                ("membership_claim", (MEMBERSHIP_SCHEMA,)),
                ("production_spec_v3", (SPEC_SCHEMA,)),
                ("release_route_manifest", (ROUTE_SCHEMA,)),
            )),
        MEMBERSHIP_SCHEMA => _descriptor(
            MEMBERSHIP_SCHEMA,
            "scalar-a1-release-membership-proposition-content-address@v2", (
                ("fusion_parent_membership", (MEMBERSHIP_SCHEMA,)),
                ("membership_presentation", presentation_schemas),
            )),
        PAIR_SCHEMA => _descriptor(
            PAIR_SCHEMA, "scalar-a1-release-pair-content-address@v2", (
                ("pair_subject_membership", (MEMBERSHIP_SCHEMA,)),
                ("pair_subject_presentation", presentation_schemas),
            )),
        SCOPE_SCHEMA => _descriptor(
            SCOPE_SCHEMA,
            "scalar-a1-release-selected-scope-content-address@v2", (
                ("scope_member_membership", (MEMBERSHIP_SCHEMA,)),
                ("scope_member_presentation", presentation_schemas),
            )),
        PARTITION_SCHEMA => _descriptor(
            PARTITION_SCHEMA,
            "scalar-a1-release-scope-partition-content-address@v2", (
                ("pair_disposition", (PAIR_SCHEMA,)),
                ("selected_scope", (SCOPE_SCHEMA,)),
            )),
    )
end

function _layer70_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L70._LAYER70_SCHEMAS]
    projected["registry_id"] = LAYER70_PROFILE_REGISTRY_ID
    try
        L70.validate_layer70_registry(
            projected; allow_terminal_superset=false)
    catch error
        _reject("immutable layer-70 registry projection changed: " *
                sprint(showerror, error))
    end
    projected
end

function validate_layer80_registry(registry;
                                   allow_terminal_superset::Bool=true)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(registry["registry_id"])
    if registry_id == LAYER80_PROFILE_REGISTRY_ID
        nothing
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        nothing
    else
        _reject("layer-80 replay received an unbound registry")
    end
    _layer70_projection(registry)
    descriptors = IR._descriptor_map(registry)
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("release-basis descriptor changed for " * schema)
    end
    if registry_id == LAYER80_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER80_SCHEMAS ||
            _reject("native layer-80 registry has an extra profile")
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
    identity["payload"] isa AbstractDict &&
        get(identity["payload"], "schema", nothing) == body_schema ||
        _reject(schema * " body profile changed")
    object[id_field] == identity["id"] ||
        _reject(schema * " outer address differs from its identity")
    identity
end

function _validate_mathematical_identity(identity; expected_level=nothing)
    body = _require_dict(get(identity, "payload", nothing),
                         "mathematical category identity body")
    level = get(body, "category_level", nothing)
    level in ("F", "R") ||
        _reject("mathematical category identity has an unsupported level")
    expected_level === nothing || level == expected_level ||
        _reject("mathematical category identity changed level")
    domain, namespace, body_schema = _MATH_PROFILES[level]
    try
        CI.validate_identity(
            identity; expected_domain=domain, expected_namespace=namespace)
    catch error
        _reject("mathematical category identity is invalid: " *
                sprint(showerror, error))
    end
    fields = level == "F" ? (
        "schema", "category_level", "categorical_profile",
        "mathematical_ruleset", "complete_scalar_sp2_payload",
    ) : (
        "schema", "category_level", "categorical_profile",
        "mathematical_ruleset", "complete_scalar_sp2_payload",
        "fusion_parent_category_identity",
    )
    body = _require_keys(body, fields, "mathematical category identity body")
    body["schema"] == body_schema &&
        body["categorical_profile"] == _CATEGORICAL_PROFILES[level] &&
        body["mathematical_ruleset"] == _MATHEMATICAL_RULESETS[level] ||
        _reject("mathematical category identity profile changed")

    sp2_payload = _require_dict(
        body["complete_scalar_sp2_payload"], "complete scalar SP2 payload")
    sp2 = CI.mint_identity(
        L37._SPINE_DOMAINS[level], "SP", _copy_exact(sp2_payload))
    try
        L66._validate_category_identity(sp2, level)
    catch error
        _reject("mathematical category identity SP2 payload is invalid: " *
                sprint(showerror, error))
    end
    expected_parent = nothing
    if level == "R"
        parent_payload = Dict{String,Any}(
            "schema" => L37._SPINE_KEY_SCHEMA,
            "level" => "F",
            "based_ring_identity" =>
                _copy_exact(sp2_payload["based_ring_identity"]),
            "canonical_f_orbit_signature" =>
                _copy_exact(sp2_payload["canonical_f_orbit_signature"]),
        )
        parent_sp2 = CI.mint_identity(
            L37._SPINE_DOMAINS["F"], "SP", parent_payload)
        try
            L66._validate_category_identity(parent_sp2, "F")
        catch error
            _reject("R mathematical identity has an invalid F projection: " *
                    sprint(showerror, error))
        end
        parent_body = Dict{String,Any}(
            "schema" => MATH_F_BODY_SCHEMA,
            "category_level" => "F",
            "categorical_profile" => _CATEGORICAL_PROFILES["F"],
            "mathematical_ruleset" => _MATHEMATICAL_RULESETS["F"],
            "complete_scalar_sp2_payload" => _copy_exact(parent_payload),
        )
        expected_parent = CI.mint_identity(
            _MATH_PROFILES["F"][1], _MATH_PROFILES["F"][2], parent_body)
        _validate_mathematical_identity(
            body["fusion_parent_category_identity"];
            expected_level="F")
        _same_identity(
            body["fusion_parent_category_identity"], expected_parent,
            "R mathematical category identity F-parent projection")
    end
    expected_body = Dict{String,Any}(
        "schema" => body_schema,
        "category_level" => level,
        "categorical_profile" => _CATEGORICAL_PROFILES[level],
        "mathematical_ruleset" => _MATHEMATICAL_RULESETS[level],
        "complete_scalar_sp2_payload" => _copy_exact(sp2_payload),
    )
    level == "R" && (expected_body["fusion_parent_category_identity"] =
        _copy_exact(expected_parent))
    expected = CI.mint_identity(domain, namespace, expected_body)
    _same_identity(identity, expected, "mathematical category identity remint")
    identity
end

function _mathematical_identity_from_sp2(sp2)
    level = String(sp2["payload"]["level"])
    try
        L66._validate_category_identity(sp2, level)
    catch error
        _reject("release-basis SP2 source is invalid: " * sprint(showerror, error))
    end
    body = Dict{String,Any}(
        "schema" => _MATH_PROFILES[level][3],
        "category_level" => level,
        "categorical_profile" => _CATEGORICAL_PROFILES[level],
        "mathematical_ruleset" => _MATHEMATICAL_RULESETS[level],
        "complete_scalar_sp2_payload" => _copy_exact(sp2["payload"]),
    )
    if level == "R"
        parent_payload = Dict{String,Any}(
            "schema" => L37._SPINE_KEY_SCHEMA,
            "level" => "F",
            "based_ring_identity" =>
                _copy_exact(sp2["payload"]["based_ring_identity"]),
            "canonical_f_orbit_signature" =>
                _copy_exact(sp2["payload"]["canonical_f_orbit_signature"]),
        )
        parent_sp2 = CI.mint_identity(
            L37._SPINE_DOMAINS["F"], "SP", parent_payload)
        body["fusion_parent_category_identity"] =
            _mathematical_identity_from_sp2(parent_sp2)
    end
    identity = CI.mint_identity(
        _MATH_PROFILES[level][1], _MATH_PROFILES[level][2], body)
    _validate_mathematical_identity(identity; expected_level=level)
end

function _logical_parents(logical, level)
    if level == "F"
        try
            L49._validate_f_logical(logical)
        catch error
            _reject("F logical presentation is invalid: " *
                    sprint(showerror, error))
        end
        f_logical = logical
        r_logical = nothing
    elseif level == "R"
        try
            L49._validate_r_logical(logical)
        catch error
            _reject("R logical presentation is invalid: " *
                    sprint(showerror, error))
        end
        r_logical = logical
        f_logical = logical["payload"]["f_logical_presentation"]
        try
            L49._validate_f_logical(f_logical)
        catch error
            _reject("R logical presentation has an invalid F parent: " *
                    sprint(showerror, error))
        end
    else
        _reject("spec transport requires level F or R")
    end
    n_logical = f_logical["payload"]["n_logical_presentation"]
    try
        L49._validate_n_logical(n_logical)
    catch error
        _reject("logical presentation has an invalid complete N parent: " *
                sprint(showerror, error))
    end
    n_logical, f_logical, r_logical
end

function _insert_unique!(table, key, value, label)
    haskey(table, key) && _reject(label * " generated a duplicate key")
    table[key] = _copy_exact(value)
end

"""Reconstruct canonical spec@v3 from one already validated logical row."""
function _spec_from_logical(logical, level)
    n_logical, f_logical, r_logical = _logical_parents(logical, level)
    n_payload = n_logical["payload"]
    labels = String.(n_payload["basis_labels"])
    length(labels) == length(unique(labels)) ||
        _reject("logical N basis labels are duplicated")
    rank = length(labels)
    coefficients = n_payload["coefficients"]
    length(coefficients) == rank^3 ||
        _reject("logical N tensor is not coordinate-complete")
    all(value -> value isa Integer && !(value isa Bool) && value in (0, 1),
        coefficients) ||
        _reject("layer-80 spec transport is multiplicity-free only")
    n_rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = coefficients[(a - 1) * rank^2 + (b - 1) * rank + c]
        value == 0 || push!(n_rows, Any[labels[a], labels[b], labels[c], value])
    end
    unit = String(n_payload["unit_label"])
    unit in labels || _reject("logical N unit is absent from its labels")
    f_table = Dict{String,Any}()
    for entry in f_logical["payload"]["coordinates"]
        unit in (entry["a"], entry["b"], entry["c"]) && continue
        key = join(vcat(
            String[entry[field] for field in ("a", "b", "c", "d", "e", "f")],
            string.([entry[field] for field in
                     ("alpha", "beta", "gamma", "delta")])), "|")
        _insert_unique!(f_table, key, entry["value"], "F spec transport")
    end
    r_table = Dict{String,Any}()
    if r_logical !== nothing
        for entry in r_logical["payload"]["coordinates"]
            (entry["a"] == unit || entry["b"] == unit) && continue
            key = join(vcat(
                String[entry[field] for field in ("a", "b", "c")],
                string.([entry["source_row"], entry["target_column"]])), "|")
            _insert_unique!(r_table, key, entry["value"], "R spec transport")
        end
    end
    Dict{String,Any}(
        "schema" => SPEC_SCHEMA,
        "indexing" => "multiplicity@v2",
        "ring" => "complete-logical-presentation",
        "cat" => "scalar-a1-release-remint",
        "labels" => labels,
        "unit" => unit,
        "N" => n_rows,
        "F" => f_table,
        "R" => r_table,
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
end

function _validate_spec_shape(document)
    spec = _require_keys(document, (
        "schema", "indexing", "ring", "cat", "labels", "unit", "N",
        "F", "R", "unrecognised", "multiplicity_free"), "spec@v3")
    spec["schema"] == SPEC_SCHEMA &&
        spec["indexing"] == "multiplicity@v2" &&
        spec["ring"] == "complete-logical-presentation" &&
        spec["cat"] == "scalar-a1-release-remint" &&
        spec["multiplicity_free"] === true &&
        spec["unrecognised"] == Any[] ||
        _reject("release-basis spec@v3 profile changed")
    labels = spec["labels"]
    labels isa AbstractVector && !isempty(labels) &&
        all(value -> value isa AbstractString, labels) &&
        length(labels) == length(unique(labels)) ||
        _reject("spec@v3 labels are invalid or duplicated")
    spec["unit"] isa AbstractString && spec["unit"] in labels ||
        _reject("spec@v3 unit is absent from its labels")
    spec["N"] isa AbstractVector || _reject("spec@v3 N is not an array")
    seen_n = Set{NTuple{3,String}}()
    for row in spec["N"]
        row isa AbstractVector && length(row) == 4 ||
            _reject("spec@v3 N row has the wrong shape")
        all(value -> value isa AbstractString && value in labels, row[1:3]) ||
            _reject("spec@v3 N row has an unknown label")
        row[4] isa Integer && !(row[4] isa Bool) && row[4] in (0, 1) ||
            _reject("spec@v3 N is outside the multiplicity-free profile")
        key = (String(row[1]), String(row[2]), String(row[3]))
        key in seen_n && _reject("spec@v3 repeats an N coordinate")
        push!(seen_n, key)
    end
    spec["F"] isa AbstractDict && spec["R"] isa AbstractDict ||
        _reject("spec@v3 F or R table is not an exact object")
    spec
end

function _validate_spec_against_logical(document, logical, level)
    _validate_spec_shape(document)
    expected = _spec_from_logical(logical, level)
    document == expected ||
        _reject("spec@v3 differs from the complete logical presentation")
    document
end

function _role_requirements(level)
    schemas = Dict{String,Tuple}(
        "candidate_admission_receipt" => (L62.ADMISSION_RECEIPT_SCHEMA,),
        "candidate_closure_manifest" => (CLOSURE_MANIFEST_SCHEMA,),
        "candidate_membership_receipt" => (L66.MEMBERSHIP_RECEIPT_SCHEMA,),
        "component_registry_root" => ("json-document-source@v1",),
        "identity_registry_root" => ("json-document-source@v1",),
        "independent_c6_assurance" => (L49.ASSURANCE_SCHEMA,),
        "independent_c7_replay" => (L70.REPLAY_SCHEMA,),
        "logical_f_presentation" => (L49.F_LOGICAL_SCHEMA,),
        "logical_n_presentation" => (L49.N_LOGICAL_SCHEMA,),
        "native_equivalence_context" => (L58.CONTEXT_SUPPORT_SCHEMA,),
        "native_n_support" => (L58.N_SUPPORT_SCHEMA,),
        "portable_environment_attestation" => (RUNTIME_ATTESTATION_SCHEMA,),
        "primary_local_validity" => (L58.CLAIM_VALIDATION_SCHEMA,),
        "production_spec_v3" => (SPEC_SCHEMA,),
        "runtime_contract_root" => ("json-document-source@v1",),
    )
    level == "R" &&
        (schemas["logical_r_presentation"] = (L49.R_LOGICAL_SCHEMA,))
    Any[
        Dict{String,Any}(
            "schema" => ROLE_REQUIREMENT_SCHEMA,
            "role" => role,
            "cardinality" => 1,
            "artifact_schemas" => sort(String.(collect(schemas[role]))),
        )
        for role in sort(collect(keys(schemas)))
    ]
end

function _validate_reference_index(rows, label)
    rows isa AbstractVector || _reject(label * " is not an array")
    ids = String[]
    index = Dict{String,Any}()
    for row in rows
        reference = try
            IR.validate_artifact_reference(row)
        catch error
            _reject(label * " row is not an exact artifact reference: " *
                    sprint(showerror, error))
        end
        String(reference["artifact_schema"]) in _LAYER80_SCHEMAS ||
            _reject(label * " row has an unregistered artifact profile")
        artifact_id = String(reference["artifact_id"])
        haskey(index, artifact_id) && _reject(label * " repeats an artifact")
        index[artifact_id] = reference
        push!(ids, artifact_id)
    end
    ids == sort(ids) || _reject(label * " is not canonically ordered")
    index
end

function _validate_route(document)
    body = _document_identity(document, ROUTE_SCHEMA)["payload"]
    fields = (
        "schema", "activation", "authority", "route", "category_level",
        "source_closure_manifest", "source_profile_registry", "source_roots",
        "source_artifact_index", "additional_artifact_index",
        "role_requirements", "role_bindings", "role_count",
        "source_artifact_count", "additional_artifact_count",
        "source_artifact_accounting_sha256",
        "additional_artifact_accounting_sha256",
        "role_requirement_accounting_sha256",
        "role_binding_accounting_sha256", "candidate_closure_exactly_bound",
        "route_role_inventory_complete", "claim_scope_limited_to_one_membership",
        "released_roots_established", "fresh_release_assurance_established",
        _FALSE_AUTHORITY_FIELDS...,
    )
    body = _require_keys(body, fields, "release route body")
    level = get(body, "category_level", nothing)
    body["schema"] == ROUTE_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_scalar_a1_route_role_accounting_no_release" &&
        body["route"] in _SUPPORTED_ROUTES && level in ("F", "R") &&
        body["candidate_closure_exactly_bound"] === true &&
        body["route_role_inventory_complete"] === true &&
        body["claim_scope_limited_to_one_membership"] === true &&
        body["released_roots_established"] === false &&
        body["fresh_release_assurance_established"] === false ||
        _reject("release route crossed its candidate boundary")
    _require_false_fields(body, _FALSE_AUTHORITY_FIELDS, "release route")
    _require_reference(
        body["source_closure_manifest"], CLOSURE_MANIFEST_SCHEMA,
        "release route source closure")
    _require_reference(
        body["source_profile_registry"], PROFILE_REGISTRY_SCHEMA,
        "release route source registry")
    source_index = _validate_reference_index(
        body["source_artifact_index"], "release route source inventory")
    additional_index = _validate_reference_index(
        body["additional_artifact_index"],
        "release route additional inventory")
    isempty(intersect(Set(keys(source_index)), Set(keys(additional_index)))) ||
        _reject("release route source and additional inventories overlap")
    body["source_profile_registry"]["artifact_id"] in keys(source_index) ||
        _reject("release route source registry is outside its source closure")
    roots = body["source_roots"]
    roots isa AbstractVector && length(roots) == length(unique(roots)) &&
        roots == sort(String.(roots)) &&
        all(root -> root in keys(source_index), roots) ||
        _reject("release route source roots are not an exact source subset")

    requirements = _role_requirements(level)
    body["role_requirements"] == requirements ||
        _reject("release route role requirements changed")
    bindings = body["role_bindings"]
    bindings isa AbstractVector || _reject("release route bindings are not an array")
    expected_roles = String[row["role"] for row in requirements]
    actual_roles = String[]
    inventory = merge(copy(source_index), additional_index)
    requirement_index = Dict(String(row["role"]) => row for row in requirements)
    for row in bindings
        item = _require_keys(
            row, ("schema", "role", "occurrence", "artifact"),
            "release route role binding")
        role = String(item["role"])
        item["schema"] == ROLE_BINDING_SCHEMA &&
            item["occurrence"] == replace(role, "_" => "-") &&
            haskey(requirement_index, role) ||
            _reject("release route role binding changed")
        reference = _require_reference(
            item["artifact"], requirement_index[role]["artifact_schemas"],
            "release route role " * role)
        get(inventory, String(reference["artifact_id"]), nothing) == reference ||
            _reject("release route role is outside its exact inventory")
        push!(actual_roles, role)
    end
    actual_roles == expected_roles &&
        length(actual_roles) == length(unique(actual_roles)) ||
        _reject("release route roles are missing, repeated, or unordered")
    body["role_count"] == length(bindings) &&
        body["source_artifact_count"] == length(source_index) &&
        body["additional_artifact_count"] == length(additional_index) &&
        body["source_artifact_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(body["source_artifact_index"])) &&
        body["additional_artifact_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(body["additional_artifact_index"])) &&
        body["role_requirement_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(requirements)) &&
        body["role_binding_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(bindings)) ||
        _reject("release route exact accounting changed")
    body
end

function _role_artifact(route, role)
    body = _validate_route(route)
    matches = Any[row["artifact"] for row in body["role_bindings"]
                  if row["role"] == role]
    length(matches) == 1 || _reject("release route role does not resolve once")
    only(matches)
end

function _validate_assurance(document)
    body = _document_identity(document, ASSURANCE_SCHEMA)["payload"]
    fields = (
        "schema", "activation", "authority", "category_level",
        "categorical_profile", "mathematical_ruleset", "route_manifest",
        "presentation", "production_spec_v3", "mathematical_category_identity",
        "membership_claim", "candidate_membership_receipt",
        "independent_c7_replay", "fusion_parent_assurance",
        "complete_spec_logical_roundtrip",
        "complete_n_multiplicity_free_eligibility",
        "complete_candidate_validity_chain_bound",
        "complete_candidate_identity_chain_bound",
        "route_role_inventory_complete", "candidate_release_basis_joined",
        "released_roots_established", "fresh_process_execution_completed",
        "fresh_release_assurance_established", _FALSE_AUTHORITY_FIELDS...,
    )
    body = _require_keys(body, fields, "release assurance body")
    level = get(body, "category_level", nothing)
    body["schema"] == ASSURANCE_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "complete_candidate_release_basis_join_no_release" &&
        level in ("F", "R") &&
        body["categorical_profile"] == _CATEGORICAL_PROFILES[level] &&
        body["mathematical_ruleset"] == _MATHEMATICAL_RULESETS[level] ||
        _reject("release assurance profile changed")
    _require_true_fields(body, (
        "complete_spec_logical_roundtrip",
        "complete_n_multiplicity_free_eligibility",
        "complete_candidate_validity_chain_bound",
        "complete_candidate_identity_chain_bound",
        "route_role_inventory_complete", "candidate_release_basis_joined",
    ), "release assurance")
    _require_false_fields(body, (
        "released_roots_established", "fresh_process_execution_completed",
        "fresh_release_assurance_established", _FALSE_AUTHORITY_FIELDS...,
    ), "release assurance")
    _require_reference(body["route_manifest"], ROUTE_SCHEMA,
                       "assurance route")
    _require_reference(body["presentation"], _LOGICAL_SCHEMAS[level],
                       "assurance presentation")
    _require_reference(body["production_spec_v3"], SPEC_SCHEMA,
                       "assurance spec")
    _require_reference(body["membership_claim"], MEMBERSHIP_SCHEMA,
                       "assurance membership")
    _require_reference(body["candidate_membership_receipt"],
                       L66.MEMBERSHIP_RECEIPT_SCHEMA,
                       "assurance candidate membership receipt")
    _require_reference(body["independent_c7_replay"], L70.REPLAY_SCHEMA,
                       "assurance independent C7 replay")
    _validate_mathematical_identity(
        body["mathematical_category_identity"]; expected_level=level)
    if level == "F"
        body["fusion_parent_assurance"] === nothing ||
            _reject("F assurance acquired an F parent")
    else
        _require_reference(body["fusion_parent_assurance"], ASSURANCE_SCHEMA,
                           "R assurance F parent")
    end
    body
end

function _validate_membership(document)
    body = _document_identity(document, MEMBERSHIP_SCHEMA)["payload"]
    body = _require_keys(body, (
        "schema", "category_level", "categorical_profile",
        "mathematical_ruleset", "presentation",
        "mathematical_category_identity", "fusion_parent_membership",
    ), "release membership body")
    level = get(body, "category_level", nothing)
    body["schema"] == MEMBERSHIP_BODY_SCHEMA && level in ("F", "R") &&
        body["categorical_profile"] == _CATEGORICAL_PROFILES[level] &&
        body["mathematical_ruleset"] == _MATHEMATICAL_RULESETS[level] ||
        _reject("release membership proposition changed")
    _require_reference(body["presentation"], _LOGICAL_SCHEMAS[level],
                       "membership presentation")
    _validate_mathematical_identity(
        body["mathematical_category_identity"]; expected_level=level)
    if level == "F"
        body["fusion_parent_membership"] === nothing ||
            _reject("F membership acquired an F parent")
    else
        _require_reference(body["fusion_parent_membership"], MEMBERSHIP_SCHEMA,
                           "R membership F parent")
    end
    body
end

function _subject_key(keyless)
    _SUBJECT_PREFIX * _sha256(IR.canonical_stream_bytes(
        Any[_SUBJECT_TAG, keyless]))
end

function _validate_subject(subject)
    item = _require_keys(subject, (
        "schema", "subject_key", "category_level", "categorical_profile",
        "mathematical_ruleset", "presentation", "membership",
        "mathematical_category_identity"), "release pair subject")
    level = get(item, "category_level", nothing)
    item["schema"] == PAIR_SUBJECT_SCHEMA && level in ("F", "R") &&
        item["categorical_profile"] == _CATEGORICAL_PROFILES[level] &&
        item["mathematical_ruleset"] == _MATHEMATICAL_RULESETS[level] ||
        _reject("release pair subject profile changed")
    _require_reference(item["presentation"], _LOGICAL_SCHEMAS[level],
                       "release pair presentation")
    _require_reference(item["membership"], MEMBERSHIP_SCHEMA,
                       "release pair membership")
    _validate_mathematical_identity(
        item["mathematical_category_identity"]; expected_level=level)
    keyless = _copy_exact(item)
    key = pop!(keyless, "subject_key")
    key == _subject_key(keyless) || _reject("release pair subject key changed")
    item
end

function _subject_from_membership(membership)
    body = _validate_membership(membership)
    keyless = Dict{String,Any}(
        "schema" => PAIR_SUBJECT_SCHEMA,
        "category_level" => body["category_level"],
        "categorical_profile" => body["categorical_profile"],
        "mathematical_ruleset" => body["mathematical_ruleset"],
        "presentation" => _copy_exact(body["presentation"]),
        "membership" => _reference_for_document(membership, MEMBERSHIP_SCHEMA),
        "mathematical_category_identity" =>
            _copy_exact(body["mathematical_category_identity"]),
    )
    subject = merge(keyless, Dict("subject_key" => _subject_key(keyless)))
    _validate_subject(subject)
end

function _validate_subject_pair(subjects)
    subjects isa AbstractVector && length(subjects) == 2 ||
        _reject("release pair requires exactly two subjects")
    values = Any[_validate_subject(subject) for subject in subjects]
    keys = String[row["subject_key"] for row in values]
    keys == sort(keys) && length(keys) == length(unique(keys)) ||
        _reject("release pair subjects are repeated or unordered")
    first = values[1]
    all(row -> all(row[field] == first[field] for field in (
            "category_level", "categorical_profile", "mathematical_ruleset")),
        values[2:end]) ||
        _reject("release pair crosses mathematical profiles")
    values
end

function _validate_pair(document)
    body = _document_identity(document, PAIR_SCHEMA)["payload"]
    fields = (
        "schema", "activation", "authority", "subjects", "category_level",
        "categorical_profile", "mathematical_ruleset", "disposition",
        "decision_basis", "assurance_profile",
        "complete_scalar_identity_invariant_consumed",
        "membership_or_evidence_inequality_used_as_obstruction",
        "candidate_terminal_disposition_established",
        _FALSE_AUTHORITY_FIELDS...,
    )
    body = _require_keys(body, fields, "release pair disposition body")
    body["schema"] == PAIR_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "complete_proposed_scalar_identity_pair_no_release" &&
        body["assurance_profile"] ==
            "complete-scalar-category-identity@proposed-release-v1" &&
        body["complete_scalar_identity_invariant_consumed"] === true &&
        body["membership_or_evidence_inequality_used_as_obstruction"] === false &&
        body["candidate_terminal_disposition_established"] === true ||
        _reject("release pair crossed its candidate boundary")
    _require_false_fields(body, _FALSE_AUTHORITY_FIELDS, "release pair")
    subjects = _validate_subject_pair(body["subjects"])
    left, right = subjects
    body["category_level"] == left["category_level"] &&
        body["categorical_profile"] == left["categorical_profile"] &&
        body["mathematical_ruleset"] == left["mathematical_ruleset"] ||
        _reject("release pair summary profile changed")
    left_identity = left["mathematical_category_identity"]
    right_identity = right["mathematical_category_identity"]
    equal = left_identity["id"] == right_identity["id"]
    equal && _same_identity(
        left_identity, right_identity,
        "release pair complete mathematical identity")
    expected_disposition = equal ? "EQUIVALENT" : "DISTINCT"
    expected_basis = equal ?
        "equal_complete_mathematical_category_identity" :
        "unequal_complete_scalar_mathematical_category_identity"
    body["disposition"] == expected_disposition &&
        body["decision_basis"] == expected_basis ||
        _reject("release pair disposition does not follow its complete identity")
    body
end

function _validate_scope_members(members)
    members isa AbstractVector && !isempty(members) ||
        _reject("selected release scope is empty")
    values = Any[_validate_subject(member) for member in members]
    keys = String[row["subject_key"] for row in values]
    keys == sort(keys) && length(keys) == length(unique(keys)) ||
        _reject("selected release scope repeats or misorders a member")
    first = values[1]
    all(row -> all(row[field] == first[field] for field in (
            "category_level", "categorical_profile", "mathematical_ruleset")),
        values[2:end]) ||
        _reject("selected release scope crosses mathematical profiles")
    values
end

function _validate_scope(document)
    body = _document_identity(document, SCOPE_SCHEMA)["payload"]
    fields = (
        "schema", "activation", "authority", "category_level",
        "categorical_profile", "mathematical_ruleset", "members",
        "member_count", "member_accounting_sha256",
        "selected_scope_exactly_frozen", "current_scope_established",
        "domain_cover_established", _FALSE_AUTHORITY_FIELDS...,
    )
    body = _require_keys(body, fields, "selected release scope body")
    body["schema"] == SCOPE_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] == "exact_selected_membership_scope_no_release" &&
        body["selected_scope_exactly_frozen"] === true &&
        body["current_scope_established"] === false &&
        body["domain_cover_established"] === false ||
        _reject("selected release scope crossed its finite boundary")
    _require_false_fields(body, _FALSE_AUTHORITY_FIELDS, "selected scope")
    members = _validate_scope_members(body["members"])
    first = members[1]
    body["category_level"] == first["category_level"] &&
        body["categorical_profile"] == first["categorical_profile"] &&
        body["mathematical_ruleset"] == first["mathematical_ruleset"] &&
        body["member_count"] == length(members) &&
        body["member_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(members)) ||
        _reject("selected release scope accounting changed")
    body
end

function _identity_classes(members)
    by_id = Dict{String,Vector{Any}}()
    identities = Dict{String,Any}()
    for member in members
        identity = member["mathematical_category_identity"]
        identity_id = String(identity["id"])
        if haskey(identities, identity_id)
            _same_identity(identity, identities[identity_id],
                           "selected-scope class identity")
        else
            identities[identity_id] = identity
            by_id[identity_id] = Any[]
        end
        push!(by_id[identity_id], member)
    end
    classes = collect(values(by_id))
    foreach(row -> sort!(row; by=item -> String(item["subject_key"])), classes)
    sort!(classes; by=row -> String(first(row)["subject_key"]))
    classes
end

function _validate_partition(document)
    body = _document_identity(document, PARTITION_SCHEMA)["payload"]
    fields = (
        "schema", "activation", "authority", "selected_scope", "classes",
        "proofs", "scope_member_count", "class_count", "proof_count",
        "class_accounting_sha256", "proof_accounting_sha256",
        "selected_scope_partition_established_candidate",
        "current_scope_established", "domain_cover_established",
        "census_established", _FALSE_AUTHORITY_FIELDS...,
    )
    body = _require_keys(body, fields, "selected-scope partition body")
    body["schema"] == PARTITION_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] == "spanning_selected_scope_partition_no_release" &&
        body["selected_scope_partition_established_candidate"] === true &&
        body["current_scope_established"] === false &&
        body["domain_cover_established"] === false &&
        body["census_established"] === false ||
        _reject("selected-scope partition crossed its candidate boundary")
    _require_false_fields(body, _FALSE_AUTHORITY_FIELDS, "scope partition")
    _require_reference(body["selected_scope"], SCOPE_SCHEMA,
                       "partition selected scope")
    classes = body["classes"]
    proofs = body["proofs"]
    classes isa AbstractVector && !isempty(classes) &&
        proofs isa AbstractVector ||
        _reject("partition classes or proofs are invalid")
    class_members = String[]
    anchors = String[]
    for row in classes
        item = _require_keys(row, (
            "schema", "class_anchor", "member_subject_keys"),
            "partition class")
        members = item["member_subject_keys"]
        item["schema"] == PARTITION_CLASS_SCHEMA &&
            members isa AbstractVector && !isempty(members) &&
            members == sort(String.(members)) &&
            length(members) == length(unique(members)) &&
            item["class_anchor"] == first(members) ||
            _reject("partition class changed")
        append!(class_members, String.(members))
        push!(anchors, String(item["class_anchor"]))
    end
    anchors == sort(anchors) && length(anchors) == length(unique(anchors)) ||
        _reject("partition classes repeat or are unordered")
    proof_keys = Tuple{String,String}[]
    for row in proofs
        item = _require_keys(row, (
            "schema", "left_subject_key", "right_subject_key",
            "required_disposition", "pair_disposition"), "partition proof")
        left = String(item["left_subject_key"])
        right = String(item["right_subject_key"])
        item["schema"] == PARTITION_PROOF_SCHEMA && left < right &&
            item["required_disposition"] in ("EQUIVALENT", "DISTINCT") ||
            _reject("partition proof changed")
        _require_reference(item["pair_disposition"], PAIR_SCHEMA,
                           "partition pair proof")
        push!(proof_keys, (left, right))
    end
    proof_keys == sort(proof_keys) &&
        length(proof_keys) == length(unique(proof_keys)) ||
        _reject("partition proofs repeat or are unordered")
    body["scope_member_count"] == length(class_members) &&
        length(class_members) == length(unique(class_members)) &&
        body["class_count"] == length(classes) &&
        body["proof_count"] == length(proofs) &&
        body["class_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(classes)) &&
        body["proof_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(proofs)) ||
        _reject("partition exact accounting changed")
    body
end

function _manifest_occurrences(document, artifact_id)
    manifest = try
        IR.validate_closure_manifest(document)
    catch error
        _reject("embedded closure manifest is invalid: " * sprint(showerror, error))
    end
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "embedded_profile_registry",
                    "profile-registry", manifest["body"]["profile_registry"]),
    ]
    for (index, reference) in enumerate(manifest["body"]["artifact_index"])
        push!(rows, _occurrence(
            artifact_id, "embedded_closure_artifact",
            "artifact-" * lpad(string(index - 1), 8, '0'), reference))
    end
    rows
end

function _route_occurrences(document, artifact_id)
    body = _validate_route(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "source_closure_manifest",
                    "source-closure-manifest", body["source_closure_manifest"]),
        _occurrence(artifact_id, "source_profile_registry",
                    "source-profile-registry", body["source_profile_registry"]),
    ]
    for (index, reference) in enumerate(body["source_artifact_index"])
        push!(rows, _occurrence(
            artifact_id, "source_closure_artifact",
            "source-artifact-" * lpad(string(index - 1), 8, '0'), reference))
    end
    for (index, reference) in enumerate(body["additional_artifact_index"])
        push!(rows, _occurrence(
            artifact_id, "additional_release_artifact",
            "additional-artifact-" * lpad(string(index - 1), 8, '0'),
            reference))
    end
    for (index, binding) in enumerate(body["role_bindings"])
        push!(rows, _occurrence(
            artifact_id, "route_role_artifact",
            "role-" * lpad(string(index - 1), 8, '0') * "-" *
                String(binding["role"]), binding["artifact"]))
    end
    rows
end

function _assurance_occurrences(document, artifact_id)
    body = _validate_assurance(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "release_route_manifest",
                    "release-route-manifest", body["route_manifest"]),
        _occurrence(artifact_id, "assured_presentation",
                    "assured-presentation", body["presentation"]),
        _occurrence(artifact_id, "production_spec_v3",
                    "production-spec-v3", body["production_spec_v3"]),
        _occurrence(artifact_id, "membership_claim",
                    "membership-claim", body["membership_claim"]),
        _occurrence(artifact_id, "candidate_membership_receipt",
                    "candidate-membership-receipt",
                    body["candidate_membership_receipt"]),
        _occurrence(artifact_id, "independent_c7_replay",
                    "independent-c7-replay", body["independent_c7_replay"]),
    ]
    body["fusion_parent_assurance"] === nothing || push!(rows, _occurrence(
        artifact_id, "fusion_parent_assurance", "fusion-parent-assurance",
        body["fusion_parent_assurance"]))
    rows
end

function _membership_occurrences(document, artifact_id)
    body = _validate_membership(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "membership_presentation",
                    "membership-presentation", body["presentation"]),
    ]
    body["fusion_parent_membership"] === nothing || push!(rows, _occurrence(
        artifact_id, "fusion_parent_membership", "fusion-parent-membership",
        body["fusion_parent_membership"]))
    rows
end

function _subject_occurrences(subjects, artifact_id, prefix, presentation_role,
                              membership_role)
    rows = IR.DependencyOccurrence[]
    for (index, subject) in enumerate(subjects)
        stem = prefix * "-" * lpad(string(index - 1), 8, '0')
        push!(rows, _occurrence(
            artifact_id, presentation_role, stem * "-presentation",
            subject["presentation"]))
        push!(rows, _occurrence(
            artifact_id, membership_role, stem * "-membership",
            subject["membership"]))
    end
    rows
end

function _pair_occurrences(document, artifact_id)
    body = _validate_pair(document)
    _subject_occurrences(body["subjects"], artifact_id, "subject",
                         "pair_subject_presentation",
                         "pair_subject_membership")
end

function _scope_occurrences(document, artifact_id)
    body = _validate_scope(document)
    _subject_occurrences(body["members"], artifact_id, "member",
                         "scope_member_presentation",
                         "scope_member_membership")
end

function _partition_occurrences(document, artifact_id)
    body = _validate_partition(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "selected_scope", "selected-scope",
                    body["selected_scope"]),
    ]
    for (index, proof) in enumerate(body["proofs"])
        push!(rows, _occurrence(
            artifact_id, "pair_disposition",
            "pair-" * lpad(string(index - 1), 8, '0'),
            proof["pair_disposition"]))
    end
    rows
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    IR.canonical_stream_bytes(document) == raw ||
        _reject("layer-80 artifact bytes are not canonical exact JSON")
    occurrences = IR.DependencyOccurrence[]
    expected_id = nothing
    if schema == PROFILE_REGISTRY_SCHEMA
        registry_id = String(get(document, "registry_id", ""))
        if registry_id == LAYER70_PROFILE_REGISTRY_ID
            try
                L70.validate_layer70_registry(
                    document; allow_terminal_superset=false)
            catch error
                _reject("embedded layer-70 profile registry changed: " *
                        sprint(showerror, error))
            end
        elseif registry_id == TERMINAL_PROFILE_REGISTRY_ID
            validate_layer80_registry(document)
        else
            _reject("archived profile-registry artifact is not a bound registry")
        end
        expected_id = registry_id
    elseif schema == CLOSURE_MANIFEST_SCHEMA
        try
            IR.validate_closure_manifest(document)
        catch error
            _reject("embedded source closure manifest is invalid: " *
                    sprint(showerror, error))
        end
        expected_id = String(document["manifest_id"])
        occurrences = _manifest_occurrences(document, artifact_id)
    elseif schema == SPEC_SCHEMA
        _validate_spec_shape(document)
        expected_id = _SPEC_PREFIX * _sha256(raw)
    elseif schema == RUNTIME_ATTESTATION_SCHEMA
        try
            L70._validate_recorded_runtime_attestation(document)
        catch error
            _reject("recorded release-basis Runtime attestation changed: " *
                    sprint(showerror, error))
        end
        expected_id = String(document["attestation_id"])
    elseif schema == ROUTE_SCHEMA
        _validate_route(document)
        expected_id = String(document["route_manifest_id"])
        occurrences = _route_occurrences(document, artifact_id)
    elseif schema == ASSURANCE_SCHEMA
        _validate_assurance(document)
        expected_id = String(document["assurance_id"])
        occurrences = _assurance_occurrences(document, artifact_id)
    elseif schema == MEMBERSHIP_SCHEMA
        _validate_membership(document)
        expected_id = String(document["membership_id"])
        occurrences = _membership_occurrences(document, artifact_id)
    elseif schema == PAIR_SCHEMA
        _validate_pair(document)
        expected_id = String(document["pair_disposition_id"])
        occurrences = _pair_occurrences(document, artifact_id)
    elseif schema == SCOPE_SCHEMA
        _validate_scope(document)
        expected_id = String(document["selected_scope_id"])
        occurrences = _scope_occurrences(document, artifact_id)
    elseif schema == PARTITION_SCHEMA
        _validate_partition(document)
        expected_id = String(document["partition_id"])
        occurrences = _partition_occurrences(document, artifact_id)
    else
        _reject("unknown layer-80 artifact schema")
    end
    expected_id == artifact_id ||
        _reject("layer-80 artifact address differs from its exact content")
    document, occurrences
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
    elseif schema in L70._LAYER70_SCHEMAS
        try
            L70._resolved_document(
                references, bytes_by_id, documents, reference,
                expected_schema, label)
        catch error
            _reject(label * " failed predecessor validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _reference_index_from_terminal(references, rows, label)
    result = Dict{String,Any}()
    for row in rows
        artifact_id = String(row["artifact_id"])
        get(references, artifact_id, nothing) == row ||
            _reject(label * " differs from the terminal exact reference")
        result[artifact_id] = row
    end
    result
end

function _occurrence_from_row(row)
    IR.DependencyOccurrence(
        String(row["dependent_artifact_id"]), String(row["occurrence"]),
        String(row["role"]), String(row["dependency_artifact_id"]))
end

function _edge_key(occurrence::IR.DependencyOccurrence)
    (
        occurrence.dependent_artifact_id,
        occurrence.occurrence,
        occurrence.role,
        occurrence.dependency_artifact_id,
    )
end

function _validate_source_closure(
        manifest, predecessor, references, bytes_by_id, documents)
    try
        IR.validate_closure_manifest(manifest)
    catch error
        _reject("route source closure failed exact validation: " *
                sprint(showerror, error))
    end
    body = manifest["body"]
    body["profile_registry"]["artifact_id"] == LAYER70_PROFILE_REGISTRY_ID ||
        _reject("route source closure changed its immutable 70-profile registry")
    registry = _resolved_document(
        references, bytes_by_id, documents, body["profile_registry"],
        PROFILE_REGISTRY_SCHEMA, "route source profile registry")
    try
        L70.validate_layer70_registry(registry; allow_terminal_superset=false)
    catch error
        _reject("route source registry differs from layer 70: " *
                sprint(showerror, error))
    end
    source_index = _reference_index_from_terminal(
        references, body["artifact_index"], "route source closure inventory")
    source_ids = Set(keys(source_index))
    LAYER70_PROFILE_REGISTRY_ID in source_ids ||
        _reject("route source closure omitted its profile registry artifact")
    all(root -> root in source_ids, body["roots"]) ||
        _reject("route source closure root is outside its inventory")
    predecessor_ids = Set(predecessor.layer_artifact_ids)
    setdiff(source_ids, Set((LAYER70_PROFILE_REGISTRY_ID,))) <= predecessor_ids ||
        _reject("route source closure contains a non-layer-70 artifact")

    expected = IR.DependencyOccurrence[
        occurrence for occurrence in predecessor.layer_occurrences
        if occurrence.dependent_artifact_id in source_ids]
    sort!(expected; by=_edge_key)
    declared = IR.DependencyOccurrence[
        _occurrence_from_row(row) for row in body["dependency_occurrences"]]
    sort!(declared; by=_edge_key)
    expected == declared ||
        _reject("route source closure differs from independently extracted layer-70 edges")
    all(row -> row.dependency_artifact_id in source_ids, declared) ||
        _reject("route source closure has an edge outside its exact inventory")
    length(body["roots"]) == 2 ||
        _reject("route source closure changed its exact two-root scope")
    manifest
end

function _validate_embedded_registries(registries)
    length(registries) == 2 ||
        _reject("layer-80 archive changed embedded registry cardinality")
    by_id = Dict(String(row["registry_id"]) => row for row in registries)
    Set(keys(by_id)) == Set((
        LAYER70_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID)) ||
        _reject("layer-80 archive changed embedded registry identities")
    try
        L70.validate_layer70_registry(
            by_id[LAYER70_PROFILE_REGISTRY_ID]; allow_terminal_superset=false)
    catch error
        _reject("embedded immutable layer-70 registry changed: " *
                sprint(showerror, error))
    end
    terminal = validate_layer80_registry(by_id[TERMINAL_PROFILE_REGISTRY_ID])
    native = _copy_exact(terminal)
    native["body"]["profiles"] = [
        row for row in native["body"]["profiles"]
        if row["artifact_schema"] in _LAYER80_SCHEMAS]
    native["registry_id"] = LAYER80_PROFILE_REGISTRY_ID
    validate_layer80_registry(native; allow_terminal_superset=false)
    native
end

function _validate_route_join(
        route, predecessor, references, bytes_by_id, documents,
        validated_source_manifests)
    body = _validate_route(route)
    source_manifest = _resolved_document(
        references, bytes_by_id, documents, body["source_closure_manifest"],
        CLOSURE_MANIFEST_SCHEMA, "release route source closure")
    manifest_id = String(source_manifest["manifest_id"])
    if !(manifest_id in validated_source_manifests)
        _validate_source_closure(
            source_manifest, predecessor, references, bytes_by_id, documents)
        push!(validated_source_manifests, manifest_id)
    end
    source_body = source_manifest["body"]
    body["source_profile_registry"] == source_body["profile_registry"] &&
        body["source_roots"] == source_body["roots"] &&
        body["source_artifact_index"] == source_body["artifact_index"] ||
        _reject("release route differs from its resolved source closure")
    body["source_closure_manifest"] ==
        _artifact_reference(
            source_manifest["manifest_id"], CLOSURE_MANIFEST_SCHEMA,
            bytes_by_id[manifest_id]) ||
        _reject("release route source-manifest reference changed")
    for reference in body["source_artifact_index"]
        get(references, String(reference["artifact_id"]), nothing) == reference ||
            _reject("release route inventory changed a terminal exact reference")
        haskey(bytes_by_id, String(reference["artifact_id"])) ||
            _reject("release route source artifact has no exact archived bytes")
    end
    for reference in body["additional_artifact_index"]
        get(references, String(reference["artifact_id"]), nothing) == reference ||
            _reject("release route inventory changed a terminal exact reference")
        if reference["artifact_schema"] in _NEW_SCHEMAS
            _resolved_document(
                references, bytes_by_id, documents, reference,
                reference["artifact_schema"], "release route inventory artifact")
        else
            String(reference["artifact_id"]) in predecessor.layer_artifact_ids ||
                _reject("release route additional source was not in layer 70")
            haskey(bytes_by_id, String(reference["artifact_id"])) ||
                _reject("release route additional source lacks exact bytes")
        end
    end
    _role_artifact(route, "candidate_closure_manifest") ==
        body["source_closure_manifest"] ||
        _reject("release route candidate-closure role names another manifest")

    level = String(body["category_level"])
    logical_f = _resolved_document(
        references, bytes_by_id, documents,
        _role_artifact(route, "logical_f_presentation"),
        L49.F_LOGICAL_SCHEMA, "release route logical F")
    logical_n = _resolved_document(
        references, bytes_by_id, documents,
        _role_artifact(route, "logical_n_presentation"),
        L49.N_LOGICAL_SCHEMA, "release route logical N")
    logical_f["payload"]["n_logical_presentation"] == logical_n ||
        _reject("release route logical F changed its exact N parent")
    logical = if level == "F"
        logical_f
    else
        logical_r = _resolved_document(
            references, bytes_by_id, documents,
            _role_artifact(route, "logical_r_presentation"),
            L49.R_LOGICAL_SCHEMA, "release route logical R")
        logical_r["payload"]["f_logical_presentation"] == logical_f ||
            _reject("release route logical R changed its exact F parent")
        logical_r
    end
    spec_ref = _role_artifact(route, "production_spec_v3")
    spec = _resolved_document(
        references, bytes_by_id, documents, spec_ref, SPEC_SCHEMA,
        "release route production spec")
    _validate_spec_against_logical(spec, logical, level)
    spec_ref == _artifact_reference(
        _SPEC_PREFIX * _sha256(bytes_by_id[String(spec_ref["artifact_id"])]),
        SPEC_SCHEMA, bytes_by_id[String(spec_ref["artifact_id"])]) ||
        _reject("release route spec reference is not its canonical byte address")

    runtime = _resolved_document(
        references, bytes_by_id, documents,
        _role_artifact(route, "portable_environment_attestation"),
        RUNTIME_ATTESTATION_SCHEMA, "release route Runtime attestation")
    L70._validate_recorded_runtime_attestation(runtime)
    c7 = _resolved_document(
        references, bytes_by_id, documents,
        _role_artifact(route, "independent_c7_replay"), L70.REPLAY_SCHEMA,
        "release route independent C7 replay")
    c7_body = c7["body"]
    c7_body["route"] == body["route"] && c7_body["level"] == level &&
        c7_body["logical_presentation"] ==
            _role_artifact(
                route, level == "F" ? "logical_f_presentation" :
                "logical_r_presentation") &&
        c7_body["candidate_admission_receipt"] ==
            _role_artifact(route, "candidate_admission_receipt") &&
        c7_body["candidate_membership_receipt"] ==
            _role_artifact(route, "candidate_membership_receipt") &&
        c7_body["c6_assurance"] ==
            _role_artifact(route, "independent_c6_assurance") ||
        _reject("release route changed an independently replayed C7 role")
    expected_math = _mathematical_identity_from_sp2(
        c7_body["primary_category_identity"])
    (
        route=route, body=body, source_manifest=source_manifest,
        logical=logical, spec=spec, runtime=runtime, c7=c7,
        mathematical_identity=expected_math,
    )
end

function _validate_membership_parent(
        membership, references, bytes_by_id, documents)
    body = _validate_membership(membership)
    level = String(body["category_level"])
    if level == "F"
        return nothing
    end
    parent = _resolved_document(
        references, bytes_by_id, documents, body["fusion_parent_membership"],
        MEMBERSHIP_SCHEMA, "R release membership F parent")
    parent_body = _validate_membership(parent)
    parent_body["category_level"] == "F" ||
        _reject("R membership parent is not an F membership")
    _same_identity(
        body["mathematical_category_identity"]["payload"][
            "fusion_parent_category_identity"],
        parent_body["mathematical_category_identity"],
        "R release membership mathematical F parent")
    parent
end

function _validate_assurance_join(
        assurance, route_joins, references, bytes_by_id, documents)
    body = _validate_assurance(assurance)
    route_id = String(body["route_manifest"]["artifact_id"])
    route_join = get(route_joins, route_id, nothing)
    route_join === nothing && _reject("assurance names an unknown release route")
    route = route_join.route
    route_body = route_join.body
    level = String(body["category_level"])
    level == route_body["category_level"] ||
        _reject("assurance level differs from its route")
    body["route_manifest"] == _reference_for_document(route, ROUTE_SCHEMA) ||
        _reject("assurance route reference changed")
    expected_presentation = _role_artifact(
        route, level == "F" ? "logical_f_presentation" :
        "logical_r_presentation")
    body["presentation"] == expected_presentation &&
        body["production_spec_v3"] ==
            _role_artifact(route, "production_spec_v3") &&
        body["candidate_membership_receipt"] ==
            _role_artifact(route, "candidate_membership_receipt") &&
        body["independent_c7_replay"] ==
            _role_artifact(route, "independent_c7_replay") ||
        _reject("assurance changed an exact route role")
    _same_identity(
        body["mathematical_category_identity"],
        route_join.mathematical_identity,
        "assurance independently reconstructed mathematical identity")

    membership = _resolved_document(
        references, bytes_by_id, documents, body["membership_claim"],
        MEMBERSHIP_SCHEMA, "assurance membership proposition")
    membership_body = _validate_membership(membership)
    membership_body["category_level"] == level &&
        membership_body["categorical_profile"] == body["categorical_profile"] &&
        membership_body["mathematical_ruleset"] == body["mathematical_ruleset"] &&
        membership_body["presentation"] == body["presentation"] ||
        _reject("assurance differs from its pure membership proposition")
    _same_identity(
        membership_body["mathematical_category_identity"],
        body["mathematical_category_identity"],
        "assurance versus membership mathematical identity")
    parent_membership = _validate_membership_parent(
        membership, references, bytes_by_id, documents)

    parent_assurance = nothing
    if level == "F"
        body["fusion_parent_assurance"] === nothing ||
            _reject("F assurance has a parent reference")
    else
        parent_assurance = _resolved_document(
            references, bytes_by_id, documents,
            body["fusion_parent_assurance"], ASSURANCE_SCHEMA,
            "R assurance F parent")
        parent_body = _validate_assurance(parent_assurance)
        parent_route_id = String(parent_body["route_manifest"]["artifact_id"])
        parent_route_join = get(route_joins, parent_route_id, nothing)
        parent_route_join === nothing &&
            _reject("R assurance F parent names an unknown route")
        parent_body["category_level"] == "F" &&
            parent_route_join.body["route"] == route_body["route"] &&
            membership_body["fusion_parent_membership"] ==
                parent_body["membership_claim"] ||
            _reject("R assurance changed its exact same-route F parent")
        _same_identity(
            body["mathematical_category_identity"]["payload"][
                "fusion_parent_category_identity"],
            parent_body["mathematical_category_identity"],
            "R assurance mathematical F parent")
        parent_membership !== nothing &&
            _reference_for_document(parent_membership, MEMBERSHIP_SCHEMA) ==
                membership_body["fusion_parent_membership"] ||
            _reject("R assurance and membership disagree on their F parent")
    end
    (
        assurance=assurance, body=body, route_join=route_join,
        membership=membership, membership_body=membership_body,
        parent_assurance=parent_assurance,
        parent_membership=parent_membership,
    )
end

function _validate_pair_join(pair, memberships_by_id)
    body = _validate_pair(pair)
    expected_subjects = Any[]
    for subject in body["subjects"]
        membership_id = String(subject["membership"]["artifact_id"])
        membership = get(memberships_by_id, membership_id, nothing)
        membership === nothing &&
            _reject("release pair names an unknown membership")
        expected = _subject_from_membership(membership)
        expected == subject ||
            _reject("release pair subject differs from its membership")
        push!(expected_subjects, expected)
    end
    sort!(expected_subjects; by=row -> String(row["subject_key"]))
    body["subjects"] == expected_subjects ||
        _reject("release pair differs from exact membership dependencies")
    body["category_level"] == "R" && body["disposition"] == "EQUIVALENT" ||
        _reject("fixed scalar/A1 release pair changed its exact result")
    pair
end

function _validate_scope_join(scope, memberships_by_id)
    body = _validate_scope(scope)
    expected = Any[]
    for subject in body["members"]
        membership_id = String(subject["membership"]["artifact_id"])
        membership = get(memberships_by_id, membership_id, nothing)
        membership === nothing &&
            _reject("selected scope names an unknown membership")
        push!(expected, _subject_from_membership(membership))
    end
    sort!(expected; by=row -> String(row["subject_key"]))
    body["members"] == expected ||
        _reject("selected scope differs from its exact memberships")
    body["category_level"] == "R" && length(expected) == 2 ||
        _reject("fixed selected R scope changed cardinality")
    scope
end

function _validate_partition_join(partition, scope, pairs_by_id)
    body = _validate_partition(partition)
    scope_body = _validate_scope(scope)
    body["selected_scope"] == _reference_for_document(scope, SCOPE_SCHEMA) ||
        _reject("partition changed its selected finite scope")
    members = scope_body["members"]
    classes = _identity_classes(members)
    expected_classes = Any[
        Dict{String,Any}(
            "schema" => PARTITION_CLASS_SCHEMA,
            "class_anchor" => String(first(row)["subject_key"]),
            "member_subject_keys" =>
                String[member["subject_key"] for member in row],
        )
        for row in classes
    ]
    body["classes"] == expected_classes &&
        body["scope_member_count"] == length(members) ||
        _reject("partition classes differ from exact identity grouping")

    required_pairs = Tuple{Any,Any}[]
    for row in classes
        anchor = first(row)
        for member in row[2:end]
            push!(required_pairs, (anchor, member))
        end
    end
    for left_index in 1:length(classes)
        for right_index in (left_index + 1):length(classes)
            left_index < right_index || continue
            push!(required_pairs,
                  (first(classes[left_index]), first(classes[right_index])))
        end
    end
    expected_proofs = Any[]
    used_pairs = Set{String}()
    for (left, right) in required_pairs
        keys = sort(String[left["subject_key"], right["subject_key"]])
        matches = Any[proof for proof in body["proofs"]
                      if proof["left_subject_key"] == keys[1] &&
                         proof["right_subject_key"] == keys[2]]
        length(matches) == 1 ||
            _reject("partition lacks exactly one spanning pair proof")
        proof = only(matches)
        pair_id = String(proof["pair_disposition"]["artifact_id"])
        pair = get(pairs_by_id, pair_id, nothing)
        pair === nothing && _reject("partition proof names an unknown pair")
        pair_body = _validate_pair(pair)
        pair_body["subjects"] == sort(
            Any[_copy_exact(left), _copy_exact(right)];
            by=row -> String(row["subject_key"])) ||
            _reject("partition proof pair has different subjects")
        left_identity = left["mathematical_category_identity"]
        right_identity = right["mathematical_category_identity"]
        equal = left_identity["id"] == right_identity["id"]
        equal && _same_identity(
            left_identity, right_identity,
            "partition complete mathematical class identity")
        disposition = equal ? "EQUIVALENT" : "DISTINCT"
        proof["required_disposition"] == disposition &&
            pair_body["disposition"] == disposition &&
            proof["pair_disposition"] ==
                _reference_for_document(pair, PAIR_SCHEMA) ||
            _reject("partition spanning proof has the wrong disposition")
        push!(expected_proofs, proof)
        push!(used_pairs, pair_id)
    end
    sort!(expected_proofs; by=row -> (
        String(row["left_subject_key"]), String(row["right_subject_key"])))
    body["proofs"] == expected_proofs &&
        Set(keys(pairs_by_id)) == used_pairs ||
        _reject("partition retained a missing or unnecessary pair proof")
    partition
end

function _validate_release_joins(
        predecessor, references, bytes_by_id, documents)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in _NEW_SCHEMAS]
    registries = [row for row in new_documents
                  if row["schema"] == PROFILE_REGISTRY_SCHEMA]
    manifests = [row for row in new_documents
                 if row["schema"] == CLOSURE_MANIFEST_SCHEMA]
    specs = [row for row in new_documents if row["schema"] == SPEC_SCHEMA]
    runtimes = [row for row in new_documents
                if row["schema"] == RUNTIME_ATTESTATION_SCHEMA]
    routes = [row for row in new_documents if row["schema"] == ROUTE_SCHEMA]
    assurances = [row for row in new_documents
                  if row["schema"] == ASSURANCE_SCHEMA]
    memberships = [row for row in new_documents
                   if row["schema"] == MEMBERSHIP_SCHEMA]
    pairs = [row for row in new_documents if row["schema"] == PAIR_SCHEMA]
    scopes = [row for row in new_documents if row["schema"] == SCOPE_SCHEMA]
    partitions = [row for row in new_documents
                  if row["schema"] == PARTITION_SCHEMA]
    (length(registries), length(manifests), length(specs), length(runtimes),
     length(routes), length(assurances), length(memberships), length(pairs),
     length(scopes), length(partitions)) ==
        (2, 2, 4, 1, 4, 4, 4, 1, 1, 1) ||
        _reject("layer-80 release-basis artifact cardinalities changed")
    _validate_embedded_registries(registries)
    L70._validate_recorded_runtime_attestation(only(runtimes))

    route_joins = Dict{String,Any}()
    route_keys = Set{Tuple{String,String}}()
    validated_source_manifests = Set{String}()
    for route in routes
        join = _validate_route_join(
            route, predecessor, references, bytes_by_id, documents,
            validated_source_manifests)
        route_id = String(route["route_manifest_id"])
        haskey(route_joins, route_id) && _reject("release route ID is duplicated")
        route_joins[route_id] = join
        key = (String(join.body["route"]), String(join.body["category_level"]))
        key in route_keys && _reject("release route/level is duplicated")
        push!(route_keys, key)
    end
    route_keys == Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R"))) ||
        _reject("release route/level universe changed")
    length(validated_source_manifests) == 2 ||
        _reject("not every route source closure was independently validated")

    assurance_joins = Any[]
    for assurance in assurances
        push!(assurance_joins, _validate_assurance_join(
            assurance, route_joins, references, bytes_by_id, documents))
    end
    membership_ids = String[join.membership["membership_id"]
                            for join in assurance_joins]
    length(membership_ids) == length(unique(membership_ids)) == 4 ||
        _reject("release assurances do not cover four memberships bijectively")
    Set(membership_ids) == Set(String[row["membership_id"]
                                    for row in memberships]) ||
        _reject("release assurance/membership universe differs")
    route_ids = String[join.route_join.route["route_manifest_id"]
                       for join in assurance_joins]
    length(route_ids) == length(unique(route_ids)) == 4 ||
        _reject("release assurances do not cover four routes bijectively")

    memberships_by_id = Dict(
        String(row["membership_id"]) => row for row in memberships)
    f_memberships = [row for row in memberships
                     if _validate_membership(row)["category_level"] == "F"]
    r_memberships = [row for row in memberships
                     if _validate_membership(row)["category_level"] == "R"]
    length(f_memberships) == 2 && length(r_memberships) == 2 ||
        _reject("release membership level cardinalities changed")
    length(unique(String[_validate_membership(row)["presentation"]["artifact_id"]
                         for row in f_memberships])) == 2 &&
        length(unique(String[_validate_membership(row)["presentation"]["artifact_id"]
                             for row in r_memberships])) == 2 ||
        _reject("route-distinct release presentations collapsed")
    _same_identity(
        _validate_membership(f_memberships[1])["mathematical_category_identity"],
        _validate_membership(f_memberships[2])["mathematical_category_identity"],
        "two-route F mathematical category identity")
    _same_identity(
        _validate_membership(r_memberships[1])["mathematical_category_identity"],
        _validate_membership(r_memberships[2])["mathematical_category_identity"],
        "two-route R mathematical category identity")

    pair = only(pairs)
    _validate_pair_join(pair, memberships_by_id)
    pair_subject_memberships = Set(String[
        row["membership"]["artifact_id"]
        for row in _validate_pair(pair)["subjects"]])
    pair_subject_memberships == Set(String[row["membership_id"]
                                           for row in r_memberships]) ||
        _reject("release pair is not exactly the two route-distinct R memberships")
    scope = only(scopes)
    _validate_scope_join(scope, memberships_by_id)
    _validate_scope(scope)["members"] == _validate_pair(pair)["subjects"] ||
        _reject("selected scope differs from the exact pair subjects")
    partition = only(partitions)
    pairs_by_id = Dict(String(pair["pair_disposition_id"]) => pair)
    _validate_partition_join(partition, scope, pairs_by_id)
    nothing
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
    "terminal_profile_registry", "layer80_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles", "excluded_terminal_profiles",
    "layer_artifact_ids", "layer_dependency_occurrences",
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed70_replay_consumed", "layer80_10_profiles_validated",
    "layer80_24_artifacts_validated",
    "layer80_3207_typed_occurrences_replayed",
    "embedded_layer70_and_terminal_registries_validated",
    "native_layer80_registry_recompiled",
    "two_route_source_closures_validated",
    "four_spec_v3_logical_roundtrips_reconstructed",
    "recorded_runtime_attestation_validated",
    "four_route_role_inventories_replayed",
    "four_candidate_assurance_joins_replayed",
    "four_pure_membership_propositions_replayed",
    "route_distinct_presentations_retained",
    "complete_scalar_r_pair_disposition_replayed",
    "supplied_two_member_scope_exactly_frozen",
    "supplied_scope_partition_replayed", "multiplicity_free_scope_enforced",
    "independent_layer80_implementation",
    "independent_layer80_execution_observed", "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "assurance_qualification_established", "proposal_origin_support_established",
    "current_scope_established", "domain_cover_established",
    "census_established", "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "complete_terminal_profile_replay",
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

const _RECEIPT_TRUE_FIELDS = (
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed70_replay_consumed", "layer80_10_profiles_validated",
    "layer80_24_artifacts_validated",
    "layer80_3207_typed_occurrences_replayed",
    "embedded_layer70_and_terminal_registries_validated",
    "native_layer80_registry_recompiled",
    "two_route_source_closures_validated",
    "four_spec_v3_logical_roundtrips_reconstructed",
    "recorded_runtime_attestation_validated",
    "four_route_role_inventories_replayed",
    "four_candidate_assurance_joins_replayed",
    "four_pure_membership_propositions_replayed",
    "route_distinct_presentations_retained",
    "complete_scalar_r_pair_disposition_replayed",
    "supplied_two_member_scope_exactly_frozen",
    "supplied_scope_partition_replayed", "multiplicity_free_scope_enforced",
    "independent_layer80_implementation",
    "independent_layer80_execution_observed",
)

const _RECEIPT_FALSE_FIELDS = (
    "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "assurance_qualification_established", "proposal_origin_support_established",
    "current_scope_established", "domain_cover_established",
    "census_established", "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "complete_terminal_profile_replay",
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

function layer80_receipt(result::Layer80ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_80_profile_release_basis_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer80_profile_registry_id" => LAYER80_PROFILE_REGISTRY_ID,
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
        "fixed70_replay_consumed" => true,
        "layer80_10_profiles_validated" => true,
        "layer80_24_artifacts_validated" => true,
        "layer80_3207_typed_occurrences_replayed" => true,
        "embedded_layer70_and_terminal_registries_validated" =>
            result.embedded_profile_registries_validated,
        "native_layer80_registry_recompiled" => true,
        "two_route_source_closures_validated" =>
            result.route_source_closures_validated,
        "four_spec_v3_logical_roundtrips_reconstructed" =>
            result.canonical_spec_roundtrips_reconstructed,
        "recorded_runtime_attestation_validated" =>
            result.recorded_runtime_attestation_validated,
        "four_route_role_inventories_replayed" =>
            result.release_route_inventories_replayed,
        "four_candidate_assurance_joins_replayed" =>
            result.candidate_assurance_joins_replayed,
        "four_pure_membership_propositions_replayed" =>
            result.pure_membership_propositions_replayed,
        "route_distinct_presentations_retained" => true,
        "complete_scalar_r_pair_disposition_replayed" =>
            result.complete_scalar_pair_disposition_replayed,
        "supplied_two_member_scope_exactly_frozen" => true,
        "supplied_scope_partition_replayed" =>
            result.supplied_scope_partition_replayed,
        "multiplicity_free_scope_enforced" =>
            result.multiplicity_free_scope_enforced,
        "independent_layer80_implementation" => true,
        "independent_layer80_execution_observed" => true,
        "category_algebra_recomputed" => result.category_algebra_recomputed,
        "multiplicity_bearing_equivalence_v2_established" => false,
        "assurance_qualification_established" =>
            result.assurance_qualification_established,
        "proposal_origin_support_established" =>
            result.proposal_origin_support_established,
        "current_scope_established" => result.current_scope_established,
        "domain_cover_established" => false,
        "census_established" => false,
        "novelty_established" => false,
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
    validate_layer80_receipt(document)
end

function validate_layer80_receipt(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-80 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-80 receipt header changed")
    body = _require_keys(object["body"], _RECEIPT_BODY_FIELDS,
                         "layer-80 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-80 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_80_profile_release_basis_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer80_profile_registry_id"] == LAYER80_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 80 &&
        body["excluded_terminal_profile_count"] == 5 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 1007 &&
        body["layer_occurrence_count"] == 6173 ||
        _reject("layer-80 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER80_SCHEMAS)) ||
        _reject("layer-80 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 5 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER80_SCHEMAS)) ||
        _reject("layer-80 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 1007 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-80 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 6173 ||
        _reject("layer-80 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-80 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-80 receipt occurrences are not a canonical set")
    _require_true_fields(body, _RECEIPT_TRUE_FIELDS, "layer-80 receipt")
    _require_false_fields(body, _RECEIPT_FALSE_FIELDS, "layer-80 receipt")
    object
end

"""Replay the first 80 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer80(
        archive_directory::AbstractString,
        manifest_id::AbstractString=TERMINAL_MANIFEST_ID)
    predecessor = try
        L70.replay_terminal_layer70(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-70 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 70 ||
        _reject("layer-70 predecessor profile scope changed")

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
        _reject("layer-70 predecessor selected another terminal root")
    terminal_registry = validate_layer80_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    terminal_registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(terminal_registry)
    layer_profiles = sort(collect(_LAYER80_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER80_SCHEMAS)))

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
            _reject("release-basis artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated_document, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        try
            IR._validate_embedded_reference_bindings(
                validated_document, references)
        catch error
            _reject("release-basis embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated_document
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("release-basis profile emitted another artifact ID")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("release-basis profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("release-basis profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("release-basis profile emitted an unregistered role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("release-basis occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("release-basis occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_release_joins(
        predecessor, references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-80 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER80_SCHEMAS || continue
        push!(declared, _occurrence_from_row(edge))
    end
    sort!(declared; by=_edge_key)
    extracted == declared ||
        _reject("terminal manifest differs from layer-80 extracted occurrences")
    length(new_artifact_ids) == 24 ||
        _reject("ten release-basis profiles changed exact artifact surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER80_SCHEMAS])
    length(layer_profiles) == 80 && length(excluded_profiles) == 5 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-80 terminal profile/artifact projection changed")

    Layer80ReplayResult(
        String(manifest_id), registry_id, 80,
        length(terminal_registry["body"]["profiles"]) - 80,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        true, true, true, true, true, true, true, true, true, true,
        false, false, false, false, false, false, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer80Replay
