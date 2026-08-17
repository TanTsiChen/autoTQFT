"""Independent 83-to-85 replay of selected-proposal origin support.

This additive reader preserves the independently replayed 83-profile
candidate-assurance layer and validates the two remaining terminal profiles.
For each exact release membership/assurance occurrence it reconstructs the
complete proposal-to-origin owner map from the route-local source closure,
selects the exact owner set of the route-selected proposal, and joins that
projection to the membership, assurance, C7, and presentation-evidence chain.
It then derives the partition obligation set from the assurance qualification,
including the exact F parent of every qualified R obligation, and requires a
bijective origin-support cover.

Proposal origin is operational provenance.  It is not a scientific
construction label such as WZW, gauging, condensation, or symmetry
enrichment.  This layer performs no category-algebra solve and grants no
scientific, release, current-view, writer, product, census, novelty, or
genesis authority.
"""
module ScalarA1ReleaseIndependentLayer85Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer83Replay.jl"))
using .ScalarA1ReleaseIndependentLayer83Replay

const L83 = ScalarA1ReleaseIndependentLayer83Replay
const L80 = L83.L80
const L70 = L83.L70
const L66 = L70.L66
const L62 = L66.L62
const L58 = L62.L58
const L49 = L83.L49
const L37 = L83.L37
const IR = L83.IR
const CI = L83.CI

export Layer85ReplayRejected, Layer85ReplayResult,
       validate_layer85_registry, replay_terminal_layer85,
       layer85_receipt, validate_layer85_receipt,
       LAYER85_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L83.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L83.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L83.TERMINAL_ROOT_ID
const LAYER83_PROFILE_REGISTRY_ID = L83.LAYER83_PROFILE_REGISTRY_ID
# Layer 85 is the complete fixed terminal profile projection, so its native
# registry is the terminal registry itself rather than a synthetic subset ID.
const LAYER85_PROFILE_REGISTRY_ID = TERMINAL_PROFILE_REGISTRY_ID

const MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA =
    "scientific-category-release-membership-proposal-origin-support@v1-candidate"
const PARTITION_ORIGIN_SUPPORT_SCHEMA =
    "scientific-category-release-partition-origin-support-qualification@v1-candidate"
const MEMBERSHIP_ORIGIN_SUPPORT_BODY_SCHEMA =
    "scientific-category-release-membership-proposal-origin-support-body@v1"
const PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA =
    "scientific-category-release-partition-origin-support-qualification-body@v1"
const ORIGIN_SUPPORT_ROW_SCHEMA =
    "scientific-category-release-qualified-membership-origin-support@v1"

const _NEW_SCHEMAS = Set((
    MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA, PARTITION_ORIGIN_SUPPORT_SCHEMA,
))
const _LAYER85_SCHEMAS = union(copy(L83._LAYER83_SCHEMAS), _NEW_SCHEMAS)
const _SOURCE_SCHEMAS = Set((
    "implementation-source@v1", "json-document-source@v1",
    "json-schema-source@v1", "julia-source@v1", "python-source@v1",
))
const _NO_AUTHORITY_FIELDS = L83._FALSE_AUTHORITY_FIELDS

const _DOCUMENT_PROFILES = Dict(
    MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA => (
        "origin_support_id",
        "autotqft.category.release-membership-proposal-origin-support@candidate-v1",
        "ROS", MEMBERSHIP_ORIGIN_SUPPORT_BODY_SCHEMA),
    PARTITION_ORIGIN_SUPPORT_SCHEMA => (
        "origin_support_qualification_id",
        "autotqft.category.release-partition-origin-support-qualification@candidate-v1",
        "ROQ", PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA),
)

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer85-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer85-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer85-replay-sha256-"

struct Layer85ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer85ReplayRejected) = print(io, error.message)

struct Layer85ReplayResult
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
    four_membership_origin_support_records_replayed::Bool
    two_route_source_closures_rebound::Bool
    complete_route_bundle_origin_ownership_replayed::Bool
    selected_proposal_owner_projections_exactly_matched::Bool
    membership_assurance_route_joins_replayed::Bool
    presentation_evidence_selected_proposal_joins_replayed::Bool
    qualified_origin_obligations_reconstructed::Bool
    exact_partition_origin_support_cover_replayed::Bool
    independent_projection_replay_established::Bool
    candidate_proposal_origin_support_established::Bool
    operational_provenance_only::Bool
    scientific_construction_claim_established::Bool
    released_origin_support_established::Bool
    complete_terminal_profile_projection_replayed::Bool
    repository_source_inventory_independently_reconstructed::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer85ReplayRejected(String(message)))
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

function _require_true_fields(body, fields, label)
    for field in fields
        get(body, field, nothing) === true ||
            _reject(label * " omitted " * String(field))
    end
    nothing
end

function _require_false_fields(body, fields, label)
    for field in fields
        get(body, field, nothing) === false ||
            _reject(label * " crossed " * String(field))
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
        error isa Layer85ReplayRejected && rethrow()
        _reject(label * " is not the required exact artifact reference: " *
                sprint(showerror, error))
    end
end

function _reference_equal(left, right, label)
    left == right && return left
    if left isa AbstractDict && right isa AbstractDict &&
            get(left, "artifact_id", nothing) ==
                get(right, "artifact_id", nothing)
        _reject(label * " has an artifact-address collision")
    end
    _reject(label * " changed its exact artifact reference")
end

function _same_identity(left, right, label)
    try
        CI.validate_identity(left)
        CI.validate_identity(right)
    catch error
        _reject(label * " is not a collision-safe identity: " *
                sprint(showerror, error))
    end
    left["id"] == right["id"] && left == right ||
        _reject(label * " differs")
    left
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _descriptor(schema, identity_profile, rules)
    L49._descriptor(
        schema, identity_profile, rules,
        "fixed-selected-proposal-origin-support-occurrences@v1")
end

function _new_descriptors()
    Dict{String,Any}(
        MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA => _descriptor(
            MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA,
            "scalar-a1-release-selected-proposal-origin-support-content-address@v1",
            (
                ("candidate_membership_receipt",
                 (L66.MEMBERSHIP_RECEIPT_SCHEMA,)),
                ("independent_c7_replay", (L70.REPLAY_SCHEMA,)),
                ("matching_release_assurance", (L80.ASSURANCE_SCHEMA,)),
                ("origin_support_route_manifest", (L80.ROUTE_SCHEMA,)),
                ("origin_support_source_manifest",
                 (L80.CLOSURE_MANIFEST_SCHEMA,)),
                ("origin_supported_membership", (L80.MEMBERSHIP_SCHEMA,)),
                ("presentation_evidence", (L37.ADAPTER_SCHEMA,)),
                ("proposal_bundle", (IR.PROPOSAL_BUNDLE_SCHEMA,)),
                ("proposal_route_root",
                 (IR.A1_ROOT_SCHEMA, IR.SCALAR_ROOT_SCHEMA)),
                ("selected_proposal",
                 (IR.NF_PRESENTATION_SCHEMA, IR.NFR_PRESENTATION_SCHEMA)),
                ("selected_proposal_origin", (IR.PROPOSAL_ORIGIN_SCHEMA,)),
            )),
        PARTITION_ORIGIN_SUPPORT_SCHEMA => _descriptor(
            PARTITION_ORIGIN_SUPPORT_SCHEMA,
            "scalar-a1-release-partition-origin-support-coverage-content-address@v1",
            (
                ("matching_release_assurance", (L80.ASSURANCE_SCHEMA,)),
                ("membership_origin_support",
                 (MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA,)),
                ("origin_support_runtime_root", (L83.RUNTIME_SCHEMA,)),
                ("origin_supported_membership", (L80.MEMBERSHIP_SCHEMA,)),
                ("origin_supported_partition_claim", (L80.PARTITION_SCHEMA,)),
                ("origin_supported_selected_scope", (L80.SCOPE_SCHEMA,)),
                ("partition_assurance_qualification",
                 (L83.PARTITION_QUALIFICATION_SCHEMA,)),
            )),
    )
end

function _layer83_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L83._LAYER83_SCHEMAS]
    projected["registry_id"] = LAYER83_PROFILE_REGISTRY_ID
    try
        L83.validate_layer83_registry(
            projected; allow_terminal_superset=false)
    catch error
        _reject("immutable layer-83 registry projection changed: " *
                sprint(showerror, error))
    end
    projected
end

function validate_layer85_registry(registry)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry["registry_id"] == LAYER85_PROFILE_REGISTRY_ID ||
        _reject("layer-85 replay received another profile registry")
    _layer83_projection(registry)
    descriptors = IR._descriptor_map(registry)
    Set(keys(descriptors)) == _LAYER85_SCHEMAS ||
        _reject("terminal layer-85 registry has a missing or extra profile")
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("origin-support descriptor changed for " * schema)
    end
    registry
end

function _document_identity(document, schema)
    id_field, domain, namespace, body_schema = _DOCUMENT_PROFILES[schema]
    object = _require_keys(
        document, ("schema", id_field, "canonical_identity"), schema)
    object["schema"] == schema || _reject(schema * " envelope changed")
    identity = try
        CI.validate_identity(
            object["canonical_identity"];
            expected_domain=domain, expected_namespace=namespace)
    catch error
        _reject(schema * " canonical identity changed: " *
                sprint(showerror, error))
    end
    get(identity, "payload", nothing) isa AbstractDict &&
        get(identity["payload"], "schema", nothing) == body_schema ||
        _reject(schema * " body profile changed")
    object[id_field] == identity["id"] ||
        _reject(schema * " outer address differs from its identity")
    identity == CI.mint_identity(
        domain, namespace, _copy_exact(identity["payload"])) ||
        _reject(schema * " identity is not the exact complete-body mint")
    identity
end

function _reference_for_document(document, schema)
    id_field = _DOCUMENT_PROFILES[schema][1]
    _artifact_reference(
        document[id_field], schema, IR.canonical_stream_bytes(document))
end

function _expected_root_schema(route)
    route == "scalar_category" && return IR.SCALAR_ROOT_SCHEMA
    route == "a1_symmetry" && return IR.A1_ROOT_SCHEMA
    _reject("origin support has an unsupported route")
end

function _expected_selected_schema(route, level)
    route == "scalar_category" && level == "F" &&
        return IR.NF_PRESENTATION_SCHEMA
    IR.NFR_PRESENTATION_SCHEMA
end

function _validate_origin_references(references)
    references isa AbstractVector && !isempty(references) ||
        _reject("selected proposal has no retained origin references")
    ids = String[]
    for reference in references
        _require_reference(
            reference, IR.PROPOSAL_ORIGIN_SCHEMA,
            "selected proposal origin")
        push!(ids, String(reference["artifact_id"]))
    end
    ids == sort(unique(ids)) ||
        _reject("selected proposal origins are not a canonical exact set")
    references
end

const _MEMBERSHIP_SUPPORT_FIELDS = (
    "schema", "activation", "authority", "membership_claim",
    "matching_assurance", "route_manifest", "source_closure_manifest",
    "proposal_route_root", "candidate_membership_receipt",
    "independent_c7_replay", "presentation_evidence", "category_level",
    "categorical_profile", "mathematical_ruleset", "route",
    "proposal_bundle", "selected_proposal", "selected_proposal_origins",
    "selected_origin_count", "selected_origin_accounting_sha256",
    "exact_selected_proposal_owner_projection_derived",
    "complete_selected_origin_set_bound", "operational_provenance_only",
    "scientific_construction_claim_established",
    "independent_projection_replay_established",
    "released_origin_support_established", _NO_AUTHORITY_FIELDS...,
)

function _validate_membership_origin_support(document)
    body = _document_identity(
        document, MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA)["payload"]
    body = _require_keys(
        body, _MEMBERSHIP_SUPPORT_FIELDS, "membership origin support body")
    route = get(body, "route", nothing)
    level = get(body, "category_level", nothing)
    body["schema"] == MEMBERSHIP_ORIGIN_SUPPORT_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_selected_proposal_origin_projection_no_release" &&
        route in L80._SUPPORTED_ROUTES && level in ("F", "R") &&
        body["categorical_profile"] == L80._CATEGORICAL_PROFILES[level] &&
        body["mathematical_ruleset"] == L80._MATHEMATICAL_RULESETS[level] ||
        _reject("membership origin support crossed its candidate contract")
    _require_true_fields(body, (
        "exact_selected_proposal_owner_projection_derived",
        "complete_selected_origin_set_bound", "operational_provenance_only",
    ), "membership origin support")
    _require_false_fields(body, (
        "scientific_construction_claim_established",
        "independent_projection_replay_established",
        "released_origin_support_established", _NO_AUTHORITY_FIELDS...,
    ), "membership origin support")
    for (field, schema, label) in (
            ("membership_claim", L80.MEMBERSHIP_SCHEMA,
             "origin-supported membership"),
            ("matching_assurance", L80.ASSURANCE_SCHEMA,
             "matching release assurance"),
            ("route_manifest", L80.ROUTE_SCHEMA,
             "origin-support route manifest"),
            ("source_closure_manifest", L80.CLOSURE_MANIFEST_SCHEMA,
             "origin-support source closure"),
            ("proposal_route_root", _expected_root_schema(String(route)),
             "origin-support proposal route root"),
            ("candidate_membership_receipt", L66.MEMBERSHIP_RECEIPT_SCHEMA,
             "origin-support membership receipt"),
            ("independent_c7_replay", L70.REPLAY_SCHEMA,
             "origin-support independent C7 replay"),
            ("presentation_evidence", L37.ADAPTER_SCHEMA,
             "origin-support presentation evidence"),
            ("proposal_bundle", IR.PROPOSAL_BUNDLE_SCHEMA,
             "origin-support proposal bundle"),
            ("selected_proposal",
             _expected_selected_schema(String(route), String(level)),
             "origin-support selected proposal"))
        _require_reference(body[field], schema, label)
    end
    origins = _validate_origin_references(body["selected_proposal_origins"])
    body["selected_origin_count"] isa Integer &&
        !(body["selected_origin_count"] isa Bool) &&
        body["selected_origin_count"] == length(origins) &&
        body["selected_origin_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(origins)) ||
        _reject("selected-proposal origin accounting changed")
    body
end

function _validate_origin_support_row(row)
    item = _require_keys(row, (
        "schema", "subject_key", "membership", "assurance",
        "origin_support"), "partition origin-support row")
    item["schema"] == ORIGIN_SUPPORT_ROW_SCHEMA &&
        item["subject_key"] isa AbstractString &&
        !isempty(item["subject_key"]) ||
        _reject("partition origin-support row changed")
    _require_reference(
        item["membership"], L80.MEMBERSHIP_SCHEMA,
        "partition origin-supported membership")
    _require_reference(
        item["assurance"], L80.ASSURANCE_SCHEMA,
        "partition matching assurance")
    _require_reference(
        item["origin_support"], MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA,
        "partition membership origin support")
    item
end

function _validate_origin_support_rows(rows)
    rows isa AbstractVector && !isempty(rows) ||
        _reject("partition has no selected-proposal origin support")
    for row in rows
        _validate_origin_support_row(row)
    end
    expected = sort(collect(rows); by=row -> (
        String(row["subject_key"]), String(row["membership"]["artifact_id"]),
        String(row["assurance"]["artifact_id"])))
    keys = Tuple{String,String}[
        (String(row["membership"]["artifact_id"]),
         String(row["assurance"]["artifact_id"])) for row in rows]
    collect(rows) == expected && length(keys) == length(unique(keys)) ||
        _reject("partition origin support repeats or is not ordered")
    rows
end

const _PARTITION_SUPPORT_FIELDS = (
    "schema", "activation", "authority", "partition_qualification",
    "partition_claim", "selected_scope", "runtime_contract_root",
    "origin_support_rows", "membership_count", "assurance_count",
    "support_count", "support_accounting_sha256",
    "every_qualified_membership_assurance_origin_supported_candidate",
    "exact_qualification_support_set_bound",
    "selected_proposal_projection_complete_candidate",
    "operational_provenance_only", "scientific_construction_edges_inferred",
    "independent_projection_replay_established",
    "released_partition_origin_support_established", _NO_AUTHORITY_FIELDS...,
)

function _validate_partition_origin_support(document)
    body = _document_identity(
        document, PARTITION_ORIGIN_SUPPORT_SCHEMA)["payload"]
    body = _require_keys(
        body, _PARTITION_SUPPORT_FIELDS, "partition origin-support body")
    body["schema"] == PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_partition_origin_support_coverage_no_release" ||
        _reject("partition origin support crossed its candidate contract")
    _require_true_fields(body, (
        "every_qualified_membership_assurance_origin_supported_candidate",
        "exact_qualification_support_set_bound",
        "selected_proposal_projection_complete_candidate",
        "operational_provenance_only",
    ), "partition origin support")
    _require_false_fields(body, (
        "scientific_construction_edges_inferred",
        "independent_projection_replay_established",
        "released_partition_origin_support_established",
        _NO_AUTHORITY_FIELDS...,
    ), "partition origin support")
    for (field, schema, label) in (
            ("partition_qualification", L83.PARTITION_QUALIFICATION_SCHEMA,
             "partition assurance qualification"),
            ("partition_claim", L80.PARTITION_SCHEMA,
             "origin-supported partition"),
            ("selected_scope", L80.SCOPE_SCHEMA,
             "origin-supported selected scope"),
            ("runtime_contract_root", L83.RUNTIME_SCHEMA,
             "origin-support Runtime root"))
        _require_reference(body[field], schema, label)
    end
    rows = _validate_origin_support_rows(body["origin_support_rows"])
    membership_ids = Set(String(row["membership"]["artifact_id"])
                         for row in rows)
    assurance_ids = Set(String(row["assurance"]["artifact_id"])
                        for row in rows)
    body["membership_count"] == length(membership_ids) &&
        body["assurance_count"] == length(assurance_ids) &&
        body["support_count"] == length(rows) &&
        body["support_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(rows)) ||
        _reject("partition origin-support accounting changed")
    body
end

function _membership_occurrences(document, artifact_id)
    body = _validate_membership_origin_support(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "origin_supported_membership", "membership",
                    body["membership_claim"]),
        _occurrence(artifact_id, "matching_release_assurance", "assurance",
                    body["matching_assurance"]),
        _occurrence(artifact_id, "origin_support_route_manifest",
                    "route-manifest", body["route_manifest"]),
        _occurrence(artifact_id, "origin_support_source_manifest",
                    "source-closure-manifest", body["source_closure_manifest"]),
        _occurrence(artifact_id, "proposal_route_root", "proposal-route-root",
                    body["proposal_route_root"]),
        _occurrence(artifact_id, "candidate_membership_receipt",
                    "candidate-membership-receipt",
                    body["candidate_membership_receipt"]),
        _occurrence(artifact_id, "independent_c7_replay",
                    "independent-c7-replay", body["independent_c7_replay"]),
        _occurrence(artifact_id, "presentation_evidence",
                    "presentation-evidence", body["presentation_evidence"]),
        _occurrence(artifact_id, "proposal_bundle", "proposal-bundle",
                    body["proposal_bundle"]),
        _occurrence(artifact_id, "selected_proposal", "selected-proposal",
                    body["selected_proposal"]),
    ]
    for (index, reference) in enumerate(body["selected_proposal_origins"])
        push!(rows, _occurrence(
            artifact_id, "selected_proposal_origin",
            "origin-" * lpad(string(index - 1), 8, '0'), reference))
    end
    rows
end

function _partition_occurrences(document, artifact_id)
    body = _validate_partition_origin_support(document)
    rows = IR.DependencyOccurrence[
        _occurrence(artifact_id, "partition_assurance_qualification",
                    "partition-qualification", body["partition_qualification"]),
        _occurrence(artifact_id, "origin_supported_partition_claim",
                    "partition-claim", body["partition_claim"]),
        _occurrence(artifact_id, "origin_supported_selected_scope",
                    "selected-scope", body["selected_scope"]),
        _occurrence(artifact_id, "origin_support_runtime_root",
                    "runtime-contract-root", body["runtime_contract_root"]),
    ]
    for (index, row) in enumerate(body["origin_support_rows"])
        suffix = lpad(string(index - 1), 8, '0')
        push!(rows, _occurrence(
            artifact_id, "origin_supported_membership",
            "membership-" * suffix, row["membership"]))
        push!(rows, _occurrence(
            artifact_id, "matching_release_assurance",
            "assurance-" * suffix, row["assurance"]))
        push!(rows, _occurrence(
            artifact_id, "membership_origin_support",
            "support-" * suffix, row["origin_support"]))
    end
    rows
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    IR.canonical_stream_bytes(document) == raw ||
        _reject("layer-85 artifact bytes are not canonical exact JSON")
    expected_id, occurrences = if schema == MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA
        _validate_membership_origin_support(document)
        (String(document["origin_support_id"]),
         _membership_occurrences(document, artifact_id))
    elseif schema == PARTITION_ORIGIN_SUPPORT_SCHEMA
        _validate_partition_origin_support(document)
        (String(document["origin_support_qualification_id"]),
         _partition_occurrences(document, artifact_id))
    else
        _reject("unknown layer-85 artifact schema")
    end
    expected_id == artifact_id ||
        _reject("layer-85 artifact address differs from its exact content")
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
    elseif schema in L83._LAYER83_SCHEMAS
        try
            L83._resolved_document(
                references, bytes_by_id, documents, reference,
                expected_schema, label)
        catch error
            _reject(label * " failed layer-83 validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _populate_source_documents!(
        source_manifest, references, bytes_by_id, documents)
    for reference in source_manifest["body"]["artifact_index"]
        schema = String(reference["artifact_schema"])
        schema in _SOURCE_SCHEMAS && continue
        reference["media_type"] == "application/json" || continue
        _resolved_document(
            references, bytes_by_id, documents, reference, schema,
            "route source artifact")
    end
    documents
end

function _validate_proposal_root!(
        root, route, source_manifest, references, bytes_by_id, documents,
        validated_roots)
    root_id = route == "scalar_category" ?
        String(root["chain_id"]) : String(root["root_id"])
    root_id in validated_roots && return root
    _populate_source_documents!(
        source_manifest, references, bytes_by_id, documents)
    try
        IR._validate_legacy_receipt_root(root, route == "a1_symmetry")
        if route == "scalar_category"
            IR._validate_scalar_route(documents, root)
        else
            IR._validate_symmetry_route(documents, root)
        end
    catch error
        _reject("full independent proposal-root replay failed: " *
                sprint(showerror, error))
    end
    push!(validated_roots, root_id)
    root
end

function _presentation_chain(
        route_join, selected_proposal, references, bytes_by_id, documents)
    route = route_join.route
    route_body = route_join.body
    route_name = String(route_body["route"])
    level = String(route_body["category_level"])
    membership_reference = L80._role_artifact(
        route, "candidate_membership_receipt")
    replay_reference = L80._role_artifact(route, "independent_c7_replay")
    replay = _resolved_document(
        references, bytes_by_id, documents, replay_reference,
        L70.REPLAY_SCHEMA, "route independent C7 replay")
    replay_body = L70._validate_replay(replay)["body"]
    logical_reference = L80._role_artifact(
        route, level == "F" ? "logical_f_presentation" :
                              "logical_r_presentation")
    replay_body["route"] == route_name && replay_body["level"] == level &&
        replay_body["candidate_membership_receipt"] == membership_reference &&
        replay_body["logical_presentation"] == logical_reference ||
        _reject("release route roles differ from independent C7 replay")

    membership_receipt = _resolved_document(
        references, bytes_by_id, documents, membership_reference,
        L66.MEMBERSHIP_RECEIPT_SCHEMA, "route membership receipt")
    L66._validate_membership_receipt(membership_receipt)
    membership_body = membership_receipt["body"]
    membership_assurance = _resolved_document(
        references, bytes_by_id, documents,
        membership_body["membership_assurance"], L66.ASSURANCE_SCHEMA,
        "route membership assurance")
    L66._validate_assurance(membership_assurance)
    admission = _resolved_document(
        references, bytes_by_id, documents,
        membership_body["candidate_admission_receipt"],
        L62.ADMISSION_RECEIPT_SCHEMA, "route admission receipt")
    L62._validate_admission_receipt(admission)
    validation = _resolved_document(
        references, bytes_by_id, documents,
        admission["body"]["target_validation"],
        L58.CLAIM_VALIDATION_SCHEMA, "route claim validation")
    L58._validate_claim_validation(validation)
    claim = _resolved_document(
        references, bytes_by_id, documents,
        validation["body"]["primary_claim"], L37.CLAIM_SCHEMA,
        "route receipt-backed claim")
    L37._validate_claim(claim)
    support = _resolved_document(
        references, bytes_by_id, documents, claim["body"]["support_record"],
        L37.SUPPORT_SCHEMA, "route receipt-backed support")
    L37._validate_support(support)
    evidence_reference = support["body"]["presentation_evidence"]
    evidence = _resolved_document(
        references, bytes_by_id, documents, evidence_reference,
        L37.ADAPTER_SCHEMA, "route presentation evidence")
    L37._validate_adapter(evidence)
    evidence_body = evidence["canonical_identity"]["payload"]

    _same_identity(
        membership_assurance["body"]["category_identity"],
        membership_body["category_identity"],
        "membership receipt/assurance category identity")
    _same_identity(
        replay_body["primary_category_identity"],
        membership_body["category_identity"],
        "independent C7 primary membership identity")
    _same_identity(
        replay_body["independent_category_identity"],
        membership_body["category_identity"],
        "independent C7 reconstructed membership identity")
    membership_body["route"] == route_name &&
        membership_body["level"] == level &&
        admission["body"]["route"] == route_name &&
        admission["body"]["level"] == level &&
        validation["body"]["route"] == route_name &&
        validation["body"]["level"] == level &&
        claim["body"]["level"] == level &&
        support["body"]["level"] == level &&
        evidence_body["route"] == route_name &&
        evidence_body["record_level"] == level &&
        evidence_body["source_presentation"] == selected_proposal ||
        _reject("membership/claim/presentation chain selects another proposal")
    (
        membership_reference=membership_reference,
        replay_reference=replay_reference,
        evidence_reference=evidence_reference,
        source_sp2_identity=membership_body["category_identity"],
    )
end

function _selected_owner_projection(
        route_join, support_body, references, bytes_by_id, documents,
        validated_roots)
    route_body = route_join.body
    route_name = String(route_body["route"])
    level = String(route_body["category_level"])
    _reference_equal(
        support_body["source_closure_manifest"],
        route_body["source_closure_manifest"],
        "origin-support route source closure")
    source_manifest = route_join.source_manifest
    expected_root_schema = _expected_root_schema(route_name)
    root_references = [
        reference for reference in source_manifest["body"]["artifact_index"]
        if reference["artifact_schema"] == expected_root_schema]
    length(root_references) == 1 ||
        _reject("route source closure does not select one proposal root")
    root_reference = only(root_references)
    _reference_equal(
        support_body["proposal_route_root"], root_reference,
        "origin-support proposal route root")
    root = _resolved_document(
        references, bytes_by_id, documents, root_reference,
        expected_root_schema, "proposal route root")
    _validate_proposal_root!(
        root, route_name, source_manifest, references, bytes_by_id,
        documents, validated_roots)
    root_body = root["body"]
    if route_name == "scalar_category"
        if level == "F"
            bundle_reference = root_body["fusion_bundle"]
            selected_proposal = root_body["fusion_proposal"]
            origin_references = root_body["fusion_origins"]
        else
            bundle_reference = root_body["braiding_bundle"]
            selected_proposal = root_body["braided_proposal"]
            origin_references = root_body["braiding_origins"]
        end
    else
        bundle_reference = root_body["symmetry_bundle"]
        selected_proposal = root_body["symmetry_proposal"]
        origin_references = root_body["symmetry_origins"]
    end
    bundle = _resolved_document(
        references, bytes_by_id, documents, bundle_reference,
        IR.PROPOSAL_BUNDLE_SCHEMA, "selected proposal bundle")
    try
        IR._validate_proposal_bundle(bundle)
    catch error
        _reject("proposal bundle failed independent validation: " *
                sprint(showerror, error))
    end
    selected_rows = [
        row for row in bundle["body"]["proposals"]
        if row["proposal_artifact"] == selected_proposal]
    length(selected_rows) == 1 ||
        _reject("route-selected proposal does not occur exactly once")
    owner_ids = String.(selected_rows[1]["origin_ids"])
    !isempty(owner_ids) ||
        _reject("route-selected proposal has an empty owner set")
    origin_index = Dict{String,Any}()
    for reference in origin_references
        origin_id = String(reference["artifact_id"])
        haskey(origin_index, origin_id) &&
            _reject("proposal route root repeats an origin reference")
        origin_index[origin_id] = reference
    end
    all_owner_ids = String[
        String(origin_id) for row in bundle["body"]["proposals"]
        for origin_id in row["origin_ids"]]
    length(all_owner_ids) == length(unique(all_owner_ids)) &&
        Set(all_owner_ids) == Set(keys(origin_index)) ||
        _reject("proposal bundle and route-root origin ownership differ")
    all(id -> haskey(origin_index, id), owner_ids) ||
        _reject("selected proposal names an unretained origin")
    selected_origins = Any[_copy_exact(origin_index[id]) for id in owner_ids]
    _validate_origin_references(selected_origins)
    for reference in selected_origins
        origin = _resolved_document(
            references, bytes_by_id, documents, reference,
            IR.PROPOSAL_ORIGIN_SCHEMA, "selected proposal origin")
        try
            IR._validate_proposal_origin(origin)
        catch error
            _reject("selected proposal origin failed independent validation: " *
                    sprint(showerror, error))
        end
        origin["body"]["proposal_artifact"] == selected_proposal ||
            _reject("selected origin owns another proposal")
    end
    chain = _presentation_chain(
        route_join, selected_proposal, references, bytes_by_id, documents)
    (
        source_manifest=route_body["source_closure_manifest"],
        root_reference=root_reference,
        bundle_reference=bundle_reference,
        selected_proposal=selected_proposal,
        selected_origins=selected_origins,
        chain=chain,
    )
end

function _layer70_predecessor(predecessor, references)
    ids = sort(String[
        artifact_id for artifact_id in predecessor.layer_artifact_ids
        if references[String(artifact_id)]["artifact_schema"] in
            L70._LAYER70_SCHEMAS])
    expected_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if reference["artifact_schema"] in L70._LAYER70_SCHEMAS])
    ids == expected_ids ||
        _reject("layer-83 predecessor omitted part of the exact layer-70 projection")
    id_set = Set(ids)
    occurrences = IR.DependencyOccurrence[
        row for row in predecessor.layer_occurrences
        if row.dependent_artifact_id in id_set]
    sort!(occurrences; by=_edge_key)
    all(row -> row.dependency_artifact_id in id_set, occurrences) ||
        _reject("layer-70 predecessor occurrence escapes the projected artifact set")
    (layer_artifact_ids=ids, layer_occurrences=occurrences)
end

function _route_joins(
        supports, predecessor, references, bytes_by_id, documents)
    predecessor70 = _layer70_predecessor(predecessor, references)
    route_documents = Dict{String,Any}()
    for support in supports
        body = _validate_membership_origin_support(support)
        route = _resolved_document(
            references, bytes_by_id, documents, body["route_manifest"],
            L80.ROUTE_SCHEMA, "origin-support route manifest")
        route_documents[String(route["route_manifest_id"])] = route
    end
    length(route_documents) == 4 ||
        _reject("four origin supports do not select four release routes")
    joins = Dict{String,Any}()
    validated_manifests = Set{String}()
    for route_id in sort(collect(keys(route_documents)))
        join = try
            L80._validate_route_join(
                route_documents[route_id], predecessor70, references,
                bytes_by_id, documents, validated_manifests)
        catch error
            _reject("release route replay failed during origin projection: " *
                    sprint(showerror, error))
        end
        joins[route_id] = join
    end
    length(validated_manifests) == 2 ||
        _reject("origin support did not cover both route source closures")
    joins
end

function _validate_membership_support_join(
        support, route_joins, references, bytes_by_id, documents,
        validated_roots)
    body = _validate_membership_origin_support(support)
    membership = _resolved_document(
        references, bytes_by_id, documents, body["membership_claim"],
        L80.MEMBERSHIP_SCHEMA, "origin-supported release membership")
    assurance = _resolved_document(
        references, bytes_by_id, documents, body["matching_assurance"],
        L80.ASSURANCE_SCHEMA, "origin-support release assurance")
    route_id = String(body["route_manifest"]["artifact_id"])
    route_join = get(route_joins, route_id, nothing)
    route_join === nothing &&
        _reject("origin support names an unknown release route")
    assurance_join = try
        L80._validate_assurance_join(
            assurance, route_joins, references, bytes_by_id, documents)
    catch error
        _reject("origin-support membership/assurance join failed: " *
                sprint(showerror, error))
    end
    _reference_equal(
        body["membership_claim"],
        L80._reference_for_document(membership, L80.MEMBERSHIP_SCHEMA),
        "origin-supported membership")
    _reference_equal(
        body["matching_assurance"],
        L80._reference_for_document(assurance, L80.ASSURANCE_SCHEMA),
        "origin-support assurance")
    assurance_join.membership == membership ||
        _reject("origin-support assurance selects another membership")
    membership_body = L80._validate_membership(membership)
    assurance_body = L80._validate_assurance(assurance)
    route_body = route_join.body
    membership_body["category_level"] == body["category_level"] &&
        membership_body["categorical_profile"] == body["categorical_profile"] &&
        membership_body["mathematical_ruleset"] == body["mathematical_ruleset"] &&
        assurance_body["category_level"] == body["category_level"] &&
        route_body["category_level"] == body["category_level"] &&
        route_body["route"] == body["route"] ||
        _reject("origin support changed its membership/route profile")
    _same_identity(
        membership_body["mathematical_category_identity"],
        route_join.mathematical_identity,
        "release membership versus source C7 identity")

    projection = _selected_owner_projection(
        route_join, body, references, bytes_by_id, documents,
        validated_roots)
    _reference_equal(
        body["candidate_membership_receipt"],
        projection.chain.membership_reference,
        "origin-support candidate membership receipt")
    _reference_equal(
        body["independent_c7_replay"], projection.chain.replay_reference,
        "origin-support independent C7 replay")
    _reference_equal(
        body["presentation_evidence"], projection.chain.evidence_reference,
        "origin-support presentation evidence")
    _same_identity(
        projection.chain.source_sp2_identity,
        route_join.c7["body"]["primary_category_identity"],
        "origin projection source SP2")
    _reference_equal(
        body["proposal_bundle"], projection.bundle_reference,
        "origin-support proposal bundle")
    _reference_equal(
        body["selected_proposal"], projection.selected_proposal,
        "origin-support selected proposal")
    body["selected_proposal_origins"] == projection.selected_origins ||
        _reject("origin support differs from the complete selected owner set")
    body["selected_origin_count"] == length(projection.selected_origins) &&
        body["selected_origin_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(projection.selected_origins)) ||
        _reject("origin support selected-owner accounting changed")
    (
        support=support, body=body, membership=membership,
        assurance=assurance, route_join=route_join, projection=projection,
    )
end

function _add_obligation!(obligations, membership, assurance,
                          expected_subject_key)
    membership_reference = L80._reference_for_document(
        membership, L80.MEMBERSHIP_SCHEMA)
    assurance_reference = L80._reference_for_document(
        assurance, L80.ASSURANCE_SCHEMA)
    subject_key = String(L80._subject_from_membership(membership)["subject_key"])
    subject_key == expected_subject_key ||
        _reject("origin-support obligation subject differs from membership")
    key = (String(membership_reference["artifact_id"]),
           String(assurance_reference["artifact_id"]))
    row = (
        subject_key=subject_key, membership=membership,
        assurance=assurance, membership_reference=membership_reference,
        assurance_reference=assurance_reference,
    )
    prior = get(obligations, key, nothing)
    if prior !== nothing
        prior == row || _reject("coalesced origin-support obligation collided")
        return nothing
    end
    obligations[key] = row
    nothing
end

function _qualification_obligations(
        qualification, runtime_reference, references, bytes_by_id, documents)
    join = try
        L83._validate_partition_join(
            qualification, runtime_reference, references, bytes_by_id,
            documents)
    catch error
        _reject("partition assurance qualification replay failed: " *
                sprint(showerror, error))
    end
    q_body = join.body
    obligations = Dict{Tuple{String,String},Any}()
    for row in q_body["membership_assurance_supports"]
        membership = _resolved_document(
            references, bytes_by_id, documents, row["membership"],
            L80.MEMBERSHIP_SCHEMA, "qualified origin-supported membership")
        assurance = _resolved_document(
            references, bytes_by_id, documents, row["assurance"],
            L80.ASSURANCE_SCHEMA, "qualified matching assurance")
        _add_obligation!(
            obligations, membership, assurance, String(row["subject_key"]))
        membership_body = L80._validate_membership(membership)
        assurance_body = L80._validate_assurance(assurance)
        if membership_body["category_level"] == "R"
            parent_membership_reference =
                membership_body["fusion_parent_membership"]
            parent_assurance_reference = assurance_body["fusion_parent_assurance"]
            parent_membership_reference !== nothing &&
                parent_assurance_reference !== nothing ||
                _reject("qualified R origin support lacks its exact F parent")
            parent_membership = _resolved_document(
                references, bytes_by_id, documents,
                parent_membership_reference, L80.MEMBERSHIP_SCHEMA,
                "qualified origin-supported F parent membership")
            parent_assurance = _resolved_document(
                references, bytes_by_id, documents,
                parent_assurance_reference, L80.ASSURANCE_SCHEMA,
                "qualified origin-supported F parent assurance")
            parent_subject_key = String(
                L80._subject_from_membership(parent_membership)["subject_key"])
            _add_obligation!(
                obligations, parent_membership, parent_assurance,
                parent_subject_key)
        end
    end
    ordered = sort(collect(values(obligations)); by=row -> (
        row.subject_key,
        String(row.membership_reference["artifact_id"]),
        String(row.assurance_reference["artifact_id"])))
    length(ordered) == 4 ||
        _reject("fixed qualification no longer yields four F/R obligations")
    q_body, ordered
end

function _validate_origin_joins(
        predecessor, references, bytes_by_id, documents)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in _NEW_SCHEMAS]
    supports = [document for document in new_documents
                if document["schema"] == MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA]
    partitions = [document for document in new_documents
                  if document["schema"] == PARTITION_ORIGIN_SUPPORT_SCHEMA]
    length(supports) == 4 && length(partitions) == 1 ||
        _reject("layer-85 origin-support artifact cardinalities changed")
    route_joins = _route_joins(
        supports, predecessor, references, bytes_by_id, documents)
    validated_roots = Set{String}()
    joined_supports = Any[
        _validate_membership_support_join(
            support, route_joins, references, bytes_by_id, documents,
            validated_roots)
        for support in supports]
    length(validated_roots) == 2 ||
        _reject("origin projection did not replay both proposal roots")

    partition = only(partitions)
    partition_body = _validate_partition_origin_support(partition)
    qualification = _resolved_document(
        references, bytes_by_id, documents,
        partition_body["partition_qualification"],
        L83.PARTITION_QUALIFICATION_SCHEMA,
        "origin-support partition qualification")
    q_body = L83._validate_partition_qualification(qualification)
    runtime = _resolved_document(
        references, bytes_by_id, documents, q_body["runtime_contract_root"],
        L83.RUNTIME_SCHEMA, "origin-support qualification Runtime")
    L83._validate_runtime(runtime)
    runtime_reference = L83._artifact_reference(
        runtime["runtime_id"], L83.RUNTIME_SCHEMA,
        IR.canonical_stream_bytes(runtime))
    q_body, obligations = _qualification_obligations(
        qualification, runtime_reference, references, bytes_by_id, documents)

    _reference_equal(
        partition_body["partition_qualification"],
        L83._reference_for_document(
            qualification, L83.PARTITION_QUALIFICATION_SCHEMA),
        "partition origin-support qualification")
    _reference_equal(
        partition_body["partition_claim"], q_body["partition_claim"],
        "partition origin-supported claim")
    _reference_equal(
        partition_body["selected_scope"], q_body["selected_scope"],
        "partition origin-supported scope")
    _reference_equal(
        partition_body["runtime_contract_root"], runtime_reference,
        "partition origin-support Runtime")

    support_by_key = Dict{Tuple{String,String},Any}()
    for joined in joined_supports
        key = (String(joined.body["membership_claim"]["artifact_id"]),
               String(joined.body["matching_assurance"]["artifact_id"]))
        haskey(support_by_key, key) &&
            _reject("partition membership origin support repeats")
        support_by_key[key] = joined
    end
    expected_rows = Any[]
    for obligation in obligations
        key = (String(obligation.membership_reference["artifact_id"]),
               String(obligation.assurance_reference["artifact_id"]))
        joined = get(support_by_key, key, nothing)
        joined === nothing &&
            _reject("qualified membership-assurance pair lacks origin support")
        _reference_equal(
            joined.body["membership_claim"], obligation.membership_reference,
            "origin-support obligation membership")
        _reference_equal(
            joined.body["matching_assurance"], obligation.assurance_reference,
            "origin-support obligation assurance")
        push!(expected_rows, Dict{String,Any}(
            "schema" => ORIGIN_SUPPORT_ROW_SCHEMA,
            "subject_key" => obligation.subject_key,
            "membership" => _copy_exact(obligation.membership_reference),
            "assurance" => _copy_exact(obligation.assurance_reference),
            "origin_support" => _reference_for_document(
                joined.support, MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA),
        ))
    end
    length(support_by_key) == length(obligations) ||
        _reject("partition received unrelated membership origin support")
    sort!(expected_rows; by=row -> (
        String(row["subject_key"]), String(row["membership"]["artifact_id"]),
        String(row["assurance"]["artifact_id"])))
    _validate_origin_support_rows(expected_rows)
    partition_body["origin_support_rows"] == expected_rows ||
        _reject("partition origin support differs from exact qualification cover")
    partition_body["membership_count"] == 4 &&
        partition_body["assurance_count"] == 4 &&
        partition_body["support_count"] == 4 &&
        partition_body["support_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(expected_rows)) ||
        _reject("fixed partition origin-support cover changed")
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
    "terminal_profile_registry", "layer85_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles", "excluded_terminal_profiles",
    "layer_artifact_ids", "layer_dependency_occurrences",
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed83_replay_consumed", "layer85_2_profiles_validated",
    "layer85_5_artifacts_validated", "layer85_60_typed_occurrences_replayed",
    "native_terminal_registry_validated",
    "four_membership_origin_support_records_replayed",
    "two_route_source_closures_rebound",
    "complete_route_bundle_origin_ownership_replayed",
    "selected_proposal_owner_projections_exactly_matched",
    "membership_assurance_route_joins_replayed",
    "presentation_evidence_selected_proposal_joins_replayed",
    "qualified_origin_obligations_reconstructed",
    "exact_partition_origin_support_cover_replayed",
    "independent_projection_replay_established",
    "candidate_proposal_origin_support_established",
    "operational_provenance_only", "scientific_construction_claim_established",
    "released_origin_support_established",
    "complete_terminal_profile_projection_replayed",
    "complete_terminal_profile_replay", "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "repository_source_inventory_independently_reconstructed",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "independent_full_release_closure", "complete_authority_acceptance_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "current_scope_established",
    "domain_cover_established", "census_established", "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "release_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)

const _RECEIPT_TRUE_FIELDS = (
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed83_replay_consumed", "layer85_2_profiles_validated",
    "layer85_5_artifacts_validated", "layer85_60_typed_occurrences_replayed",
    "native_terminal_registry_validated",
    "four_membership_origin_support_records_replayed",
    "two_route_source_closures_rebound",
    "complete_route_bundle_origin_ownership_replayed",
    "selected_proposal_owner_projections_exactly_matched",
    "membership_assurance_route_joins_replayed",
    "presentation_evidence_selected_proposal_joins_replayed",
    "qualified_origin_obligations_reconstructed",
    "exact_partition_origin_support_cover_replayed",
    "independent_projection_replay_established",
    "candidate_proposal_origin_support_established",
    "operational_provenance_only",
    "complete_terminal_profile_projection_replayed",
    "complete_terminal_profile_replay",
)

const _RECEIPT_FALSE_FIELDS = (
    "scientific_construction_claim_established",
    "released_origin_support_established", "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "repository_source_inventory_independently_reconstructed",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "independent_full_release_closure", "complete_authority_acceptance_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "current_scope_established",
    "domain_cover_established", "census_established", "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "release_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)

function layer85_receipt(result::Layer85ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_85_profile_operational_origin_projection_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer85_profile_registry_id" => LAYER85_PROFILE_REGISTRY_ID,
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
        "fixed83_replay_consumed" => true,
        "layer85_2_profiles_validated" => true,
        "layer85_5_artifacts_validated" => true,
        "layer85_60_typed_occurrences_replayed" => true,
        "native_terminal_registry_validated" => true,
        "four_membership_origin_support_records_replayed" =>
            result.four_membership_origin_support_records_replayed,
        "two_route_source_closures_rebound" =>
            result.two_route_source_closures_rebound,
        "complete_route_bundle_origin_ownership_replayed" =>
            result.complete_route_bundle_origin_ownership_replayed,
        "selected_proposal_owner_projections_exactly_matched" =>
            result.selected_proposal_owner_projections_exactly_matched,
        "membership_assurance_route_joins_replayed" =>
            result.membership_assurance_route_joins_replayed,
        "presentation_evidence_selected_proposal_joins_replayed" =>
            result.presentation_evidence_selected_proposal_joins_replayed,
        "qualified_origin_obligations_reconstructed" =>
            result.qualified_origin_obligations_reconstructed,
        "exact_partition_origin_support_cover_replayed" =>
            result.exact_partition_origin_support_cover_replayed,
        "independent_projection_replay_established" =>
            result.independent_projection_replay_established,
        "candidate_proposal_origin_support_established" =>
            result.candidate_proposal_origin_support_established,
        "operational_provenance_only" => result.operational_provenance_only,
        "scientific_construction_claim_established" =>
            result.scientific_construction_claim_established,
        "released_origin_support_established" =>
            result.released_origin_support_established,
        "complete_terminal_profile_projection_replayed" =>
            result.complete_terminal_profile_projection_replayed,
        "complete_terminal_profile_replay" => true,
        "category_algebra_recomputed" => false,
        "multiplicity_bearing_equivalence_v2_established" => false,
        "repository_source_inventory_independently_reconstructed" =>
            result.repository_source_inventory_independently_reconstructed,
        "complete_execution_influence_closure" => false,
        "exact_source_byte_closure" => false,
        "complete_artifact_occurrence_release_closure" => false,
        "independent_full_release_closure" => false,
        "complete_authority_acceptance_closure" => false,
        "portable_package_complete" => false,
        "out_of_package_trust_selected" => false,
        "fresh_release_replay_complete" => false,
        "current_scope_established" => false,
        "domain_cover_established" => false,
        "census_established" => false,
        "novelty_established" => false,
        "category_uniqueness_established" => false,
        "released_category_identity_membership_established" => false,
        "current_canon_membership_established" => false,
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
    validate_layer85_receipt(document)
end

function validate_layer85_receipt(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-85 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-85 receipt header changed")
    body = _require_keys(
        object["body"], _RECEIPT_BODY_FIELDS, "layer-85 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-85 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_85_profile_operational_origin_projection_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer85_profile_registry_id"] == LAYER85_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 85 &&
        body["excluded_terminal_profile_count"] == 0 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 1015 &&
        body["layer_occurrence_count"] == 6639 ||
        _reject("layer-85 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER85_SCHEMAS)) &&
        body["excluded_terminal_profiles"] == Any[] ||
        _reject("layer-85 receipt changed its complete profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 1015 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-85 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 6639 ||
        _reject("layer-85 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-85 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-85 receipt occurrences are not a canonical set")
    _require_true_fields(body, _RECEIPT_TRUE_FIELDS, "layer-85 receipt")
    _require_false_fields(body, _RECEIPT_FALSE_FIELDS, "layer-85 receipt")
    object
end

"""Replay all 85 profiles inside the fixed terminal archive."""
function replay_terminal_layer85(
        archive_directory::AbstractString,
        manifest_id::AbstractString=TERMINAL_MANIFEST_ID)
    predecessor = try
        L83.replay_terminal_layer83(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-83 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 83 ||
        _reject("layer-83 predecessor profile scope changed")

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
        _reject("layer-83 predecessor selected another terminal root")
    terminal_registry = validate_layer85_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    descriptors = IR._descriptor_map(terminal_registry)
    layer_profiles = sort(collect(_LAYER85_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER85_SCHEMAS)))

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
            _reject("origin-support artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        try
            IR._validate_embedded_reference_bindings(validated, references)
        catch error
            _reject("origin-support embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("layer-85 profile emitted another artifact ID")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("layer-85 profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("layer-85 profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("layer-85 profile emitted an unregistered role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("layer-85 occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("layer-85 occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_origin_joins(
        predecessor, references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-85 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER85_SCHEMAS || continue
        push!(declared, _occurrence_from_row(edge))
    end
    sort!(declared; by=_edge_key)
    extracted == declared ||
        _reject("terminal manifest differs from layer-85 extracted occurrences")
    length(new_artifact_ids) == 5 && length(extracted_new) == 60 ||
        _reject("two origin-support profiles changed artifact surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER85_SCHEMAS])
    length(layer_profiles) == 85 && isempty(excluded_profiles) &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-85 terminal profile/artifact projection changed")

    Layer85ReplayResult(
        String(manifest_id), registry_id, 85, 0,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        true, true, true, true, true, true, true, true, true, true, true,
        false, false, true, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer85Replay
