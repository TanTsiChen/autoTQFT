"""Independent selected-proposal origin projection for ADR 0042.

This module reuses the independently implemented CR-1 archive readers and
their complete bundle/origin owner-map validation.  It dispatches explicitly
between the frozen 30-profile archive and its reviewed flat-current
33-profile successor by the exact registry identity, then adds only the
missing selected-owner projection.  It performs no category algebra and
grants no release, scientific, admission, current-view, writer, or product
authority.
"""
module CategoryReleaseOriginProjection

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentCurrentCR1Replay.jl"))
using .ScalarA1ReleaseIndependentCurrentCR1Replay

const CURRENT = ScalarA1ReleaseIndependentCurrentCR1Replay
const IR = CURRENT.IR
const CI = CURRENT.CI

export OriginProjectionRejected, verify_archive_projection,
       validate_projection_result, canonical_stream_bytes

const SUPPORT_SCHEMA =
    "scientific-category-release-membership-proposal-origin-support@v1-candidate"
const SUPPORT_BODY_SCHEMA =
    "scientific-category-release-membership-proposal-origin-support-body@v1"
const SUPPORT_DOMAIN =
    "autotqft.category.release-membership-proposal-origin-support@candidate-v1"
const SUPPORT_NAMESPACE = "ROS"
const RESULT_SCHEMA =
    "scientific-category-release-selected-proposal-origin-projection-replay@v1-candidate"
const RESULT_BODY_SCHEMA =
    "scientific-category-release-selected-proposal-origin-projection-replay-body@v1"
const RESULT_PREFIX = "category-release-origin-projection-replay-sha256-"
const RESULT_TAG =
    "autotqft-category-release-selected-proposal-origin-projection-replay@v1"
const EXPECTED_CR1_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262"
const CURRENT_CR1_PROFILE_REGISTRY_ID =
    CURRENT.CURRENT_CR1_PROFILE_REGISTRY_ID
const ACCEPTED_CR1_PROFILE_REGISTRY_IDS = Set((
    EXPECTED_CR1_PROFILE_REGISTRY_ID,
    CURRENT_CR1_PROFILE_REGISTRY_ID,
))

const SCALAR_ROUTE = "scalar_category"
const A1_ROUTE = "a1_symmetry"
const FUSION_PRESENTATION_SCHEMA = "complete-exact-nf-presentation@v1"
const BRAIDED_PRESENTATION_SCHEMA = "complete-exact-nfr-presentation@v1"
const ARTIFACT_REFERENCE_SCHEMA = "scientific-artifact-reference@v1"

const NO_AUTHORITY_FIELDS = (
    "census_authority", "current_scope_authority",
    "current_view_authority", "domain_coverage_authority",
    "genesis_authority", "novelty_authority", "product_authority",
    "released_authority", "released_category_identity_authority",
    "released_membership_authority", "released_pair_disposition_authority",
    "scientific_authority", "selected_scope_uniqueness_authority",
    "writer_authority")

const SUPPORT_BODY_FIELDS = (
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
    "released_origin_support_established", NO_AUTHORITY_FIELDS...)

struct OriginProjectionRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::OriginProjectionRejected) =
    print(io, error.message)

_reject(message) = throw(OriginProjectionRejected(String(message)))

canonical_stream_bytes(value) = IR.canonical_stream_bytes(value)
_sha256(raw::AbstractVector{UInt8}) = bytes2hex(SHA.sha256(raw))
_canonical_sha256(value) = _sha256(canonical_stream_bytes(value))

function _require_dict(value, label)
    value isa AbstractDict || _reject(String(label) * " is not an object")
    all(key -> key isa AbstractString, keys(value)) ||
        _reject(String(label) * " has a non-string key")
    value
end

function _require_keys(value, expected, label)
    object = _require_dict(value, label)
    Set(String.(keys(object))) == Set(String.(expected)) ||
        _reject(String(label) * " has the wrong field set")
    object
end

function _reference(reference, schema, label)
    value = try
        IR.validate_artifact_reference(reference)
    catch error
        _reject(String(label) * " is not an exact artifact reference: " *
                sprint(showerror, error))
    end
    value["artifact_schema"] == schema ||
        _reject(String(label) * " has the wrong artifact schema")
    value
end

function _reference_one_of(reference, schemas, label)
    value = try
        IR.validate_artifact_reference(reference)
    catch error
        _reject(String(label) * " is not an exact artifact reference: " *
                sprint(showerror, error))
    end
    String(value["artifact_schema"]) in Set(String.(schemas)) ||
        _reject(String(label) * " has the wrong artifact schema")
    value
end

function _validate_support(document)
    object = _require_keys(
        document, ("schema", "origin_support_id", "canonical_identity"),
        "origin support")
    object["schema"] == SUPPORT_SCHEMA ||
        _reject("origin support has the wrong schema")
    identity = try
        CI.validate_identity(
            object["canonical_identity"];
            expected_domain = SUPPORT_DOMAIN,
            expected_namespace = SUPPORT_NAMESPACE)
    catch error
        _reject("origin support canonical identity failed: " *
                sprint(showerror, error))
    end
    object["origin_support_id"] == identity["id"] ||
        _reject("origin support address differs from its canonical identity")
    body = _require_keys(
        identity["payload"], SUPPORT_BODY_FIELDS, "origin support body")
    body["schema"] == SUPPORT_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_selected_proposal_origin_projection_no_release" ||
        _reject("origin support crossed its candidate contract")
    route = body["route"]
    level = body["category_level"]
    route in (SCALAR_ROUTE, A1_ROUTE) && level in ("F", "R") ||
        _reject("origin support route or level is unsupported")
    expected_category_profile = level == "F" ?
        "fusion-category@v1" : "braided-fusion-category@v1"
    expected_ruleset = level == "F" ?
        "equivalence@v1" : "equivalence@v1-joint-fr-gauge@2"
    body["categorical_profile"] == expected_category_profile &&
        body["mathematical_ruleset"] == expected_ruleset ||
        _reject("origin support category profile or ruleset changed")
    body["exact_selected_proposal_owner_projection_derived"] === true &&
        body["complete_selected_origin_set_bound"] === true &&
        body["operational_provenance_only"] === true ||
        _reject("origin support does not claim its exact operational scope")
    for field in (
            "scientific_construction_claim_established",
            "independent_projection_replay_established",
            "released_origin_support_established", NO_AUTHORITY_FIELDS...)
        body[field] === false ||
            _reject("origin support crossed an authority boundary")
    end

    expected_root_schema = route == SCALAR_ROUTE ?
        IR.SCALAR_ROOT_SCHEMA : IR.A1_ROOT_SCHEMA
    expected_proposal_schema =
        route == SCALAR_ROUTE && level == "F" ?
        FUSION_PRESENTATION_SCHEMA : BRAIDED_PRESENTATION_SCHEMA
    _reference_one_of(
        body["membership_claim"],
        ("scientific-category-release-membership@v2-candidate",),
        "origin-supported membership")
    _reference_one_of(
        body["matching_assurance"],
        ("scientific-category-release-assurance@v1-candidate",),
        "matching assurance")
    _reference_one_of(
        body["route_manifest"],
        ("scientific-category-release-route-manifest@v1-candidate",),
        "route manifest")
    _reference_one_of(
        body["source_closure_manifest"],
        (IR.CLOSURE_MANIFEST_SCHEMA,), "source closure manifest")
    _reference(body["proposal_route_root"], expected_root_schema,
               "proposal route root")
    _reference_one_of(
        body["candidate_membership_receipt"],
        ("scientific-cr1-category-membership-receipt@v1-candidate",),
        "candidate membership receipt")
    _reference_one_of(
        body["independent_c7_replay"],
        ("scientific-cr1-independent-c7-replay@v1-candidate",),
        "independent C7 replay")
    _reference_one_of(
        body["presentation_evidence"],
        ("scientific-verification-receipt-adapter-record@v1-candidate",),
        "presentation evidence")
    _reference(body["proposal_bundle"], IR.PROPOSAL_BUNDLE_SCHEMA,
               "proposal bundle")
    _reference(body["selected_proposal"], expected_proposal_schema,
               "selected proposal")

    origins = body["selected_proposal_origins"]
    origins isa AbstractVector && !isempty(origins) ||
        _reject("origin support has no selected proposal origins")
    for origin in origins
        _reference(origin, IR.PROPOSAL_ORIGIN_SCHEMA,
                   "selected proposal origin")
    end
    origin_ids = String.(origin["artifact_id"] for origin in origins)
    origin_ids == sort(unique(origin_ids)) ||
        _reject("selected proposal origins are not a canonical exact set")
    count = body["selected_origin_count"]
    count isa Integer && !(count isa Bool) && count == length(origins) ||
        _reject("selected proposal origin count changed")
    body["selected_origin_accounting_sha256"] ==
        _canonical_sha256(origins) ||
        _reject("selected proposal origin accounting digest changed")
    object
end

function _resolved_document(resolved::IR.ResolvedArchive, reference, label)
    artifact_id = String(IR.validate_artifact_reference(reference)["artifact_id"])
    get(resolved.references, artifact_id, nothing) == reference ||
        _reject(String(label) * " reference differs from the verified archive")
    document = get(resolved.documents, artifact_id, nothing)
    document isa AbstractDict ||
        _reject(String(label) * " is absent from the verified archive")
    document
end

function _archive_legacy_root_reference(
        resolved::IR.ResolvedArchive, expected_schema::AbstractString)
    length(resolved.root_ids) == 1 ||
        _reject("origin projection archive does not have one assembly root")
    assembly_id = resolved.root_ids[1]
    assembly_reference = get(resolved.references, assembly_id, nothing)
    assembly_reference === nothing &&
        _reject("origin projection archive assembly root is unresolved")
    _reference(
        assembly_reference, IR.RECEIPT_ASSEMBLY_SCHEMA,
        "origin projection archive assembly root")
    assembly = _resolved_document(
        resolved, assembly_reference, "origin projection archive assembly")
    runtime_reference = _reference_one_of(
        assembly["body"]["receipt_root"],
        (IR.SCALAR_RUNTIME_ROOT_SCHEMA, IR.A1_RUNTIME_ROOT_SCHEMA),
        "origin projection archive runtime root")
    runtime_root = _resolved_document(
        resolved, runtime_reference, "origin projection archive runtime root")
    _reference(
        runtime_root["body"]["legacy_root"], expected_schema,
        "origin projection archive selected legacy root")
end

function _project_resolved(resolved::IR.ResolvedArchive, support)
    resolved.registry["registry_id"] in ACCEPTED_CR1_PROFILE_REGISTRY_IDS ||
        _reject("origin projection requires an exact reviewed CR-1 archive")
    resolved.external_profile_handlers_used === false ||
        _reject("origin projection archive used caller-selected profile handlers")
    document = _validate_support(support)
    body = document["canonical_identity"]["payload"]
    root_reference = body["proposal_route_root"]
    expected_root_schema = body["route"] == SCALAR_ROUTE ?
        IR.SCALAR_ROOT_SCHEMA : IR.A1_ROOT_SCHEMA
    root_reference == _archive_legacy_root_reference(
            resolved, expected_root_schema) ||
        _reject("origin support names another archive proposal route root")
    root = _resolved_document(resolved, root_reference, "proposal route root")
    root_body = root["body"]

    if body["route"] == SCALAR_ROUTE
        if body["category_level"] == "F"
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
        resolved, bundle_reference, "selected proposal bundle")
    selected_rows = [
        row for row in bundle["body"]["proposals"]
        if row["proposal_artifact"] == selected_proposal]
    length(selected_rows) == 1 ||
        _reject("selected proposal does not occur exactly once in its bundle")
    owner_ids = String.(selected_rows[1]["origin_ids"])
    !isempty(owner_ids) || _reject("selected proposal has no owner origins")

    origin_index = Dict{String,Any}()
    for reference in origin_references
        origin_id = String(reference["artifact_id"])
        haskey(origin_index, origin_id) &&
            _reject("proposal route root repeats an origin reference")
        origin_index[origin_id] = reference
    end
    all_owner_ids = String[
        String(origin_id)
        for row in bundle["body"]["proposals"]
        for origin_id in row["origin_ids"]]
    length(all_owner_ids) == length(unique(all_owner_ids)) &&
        Set(all_owner_ids) == Set(keys(origin_index)) ||
        _reject("proposal bundle and route-root origin ownership differ")
    all(origin_id -> haskey(origin_index, origin_id), owner_ids) ||
        _reject("selected proposal names an unretained origin")
    selected_origins = Any[origin_index[origin_id] for origin_id in owner_ids]
    for reference in selected_origins
        origin = _resolved_document(
            resolved, reference, "selected proposal origin")
        origin["body"]["proposal_artifact"] == selected_proposal ||
            _reject("selected origin owns another proposal")
    end

    body["proposal_bundle"] == bundle_reference ||
        _reject("origin support names another proposal bundle")
    body["selected_proposal"] == selected_proposal ||
        _reject("origin support names another selected proposal")
    body["selected_proposal_origins"] == selected_origins ||
        _reject("origin support differs from the complete selected owner set")
    body["selected_origin_count"] == length(selected_origins) &&
        body["selected_origin_accounting_sha256"] ==
            _canonical_sha256(selected_origins) ||
        _reject("origin support selected-owner accounting changed")

    Dict{String,Any}(
        "support" => Dict{String,Any}(
            "artifact_id" => document["origin_support_id"],
            "artifact_schema" => SUPPORT_SCHEMA),
        "archive_manifest_id" => resolved.manifest_id,
        "archive_profile_registry_id" =>
            resolved.registry["registry_id"],
        "proposal_route_root" => root_reference,
        "route" => body["route"],
        "category_level" => body["category_level"],
        "proposal_bundle" => bundle_reference,
        "selected_proposal" => selected_proposal,
        "selected_proposal_origins" => selected_origins,
        "selected_origin_count" => length(selected_origins),
        "selected_origin_accounting_sha256" =>
            _canonical_sha256(selected_origins))
end

function _result_document(projection)
    body = Dict{String,Any}(
        "schema" => RESULT_BODY_SCHEMA,
        "authority" =>
            "independent_archive_origin_projection_observation_no_release",
        "projection" => projection,
        "archive_exact_bytes_verified" => true,
        "complete_bundle_origin_ownership_replayed" => true,
        "selected_proposal_projection_replayed" => true,
        "support_projection_exactly_matched" => true,
        "fresh_process" => true,
        "category_algebra_recomputed" => false,
        "scientific_verdict_emitted" => false,
        "immutable_activation_established" => false,
        "released_authority" => false,
        "scientific_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    document = Dict{String,Any}(
        "schema" => RESULT_SCHEMA,
        "replay_id" => RESULT_PREFIX *
            _canonical_sha256(Any[RESULT_TAG, body]),
        "body" => body)
    validate_projection_result(document)
end

function validate_projection_result(document)
    object = _require_keys(
        document, ("schema", "replay_id", "body"),
        "origin projection replay result")
    object["schema"] == RESULT_SCHEMA ||
        _reject("origin projection replay result has the wrong schema")
    body = _require_keys(object["body"], (
        "schema", "authority", "projection",
        "archive_exact_bytes_verified",
        "complete_bundle_origin_ownership_replayed",
        "selected_proposal_projection_replayed",
        "support_projection_exactly_matched", "fresh_process",
        "category_algebra_recomputed", "scientific_verdict_emitted",
        "immutable_activation_established", "released_authority",
        "scientific_authority", "admission_authority",
        "current_view_authority", "writer_authority", "product_authority"),
        "origin projection replay result body")
    body["schema"] == RESULT_BODY_SCHEMA &&
        body["authority"] ==
            "independent_archive_origin_projection_observation_no_release" ||
        _reject("origin projection replay result crossed its contract")
    for field in (
            "archive_exact_bytes_verified",
            "complete_bundle_origin_ownership_replayed",
            "selected_proposal_projection_replayed",
            "support_projection_exactly_matched", "fresh_process")
        body[field] === true ||
            _reject("origin projection replay result lacks required evidence")
    end
    for field in (
            "category_algebra_recomputed", "scientific_verdict_emitted",
            "immutable_activation_established", "released_authority",
            "scientific_authority", "admission_authority",
            "current_view_authority", "writer_authority",
            "product_authority")
        body[field] === false ||
            _reject("origin projection replay result crossed authority")
    end
    projection = _require_keys(body["projection"], (
        "support", "archive_manifest_id", "archive_profile_registry_id",
        "proposal_route_root", "route", "category_level",
        "proposal_bundle", "selected_proposal", "selected_proposal_origins",
        "selected_origin_count", "selected_origin_accounting_sha256"),
        "origin projection replay projection")
    projection["archive_profile_registry_id"] in
        ACCEPTED_CR1_PROFILE_REGISTRY_IDS ||
        _reject("origin projection result names an unreviewed CR-1 registry")
    projection["selected_origin_count"] isa Integer &&
        !(projection["selected_origin_count"] isa Bool) &&
        projection["selected_origin_count"] ==
            length(projection["selected_proposal_origins"]) &&
        projection["selected_origin_accounting_sha256"] ==
            _canonical_sha256(projection["selected_proposal_origins"]) ||
        _reject("origin projection result accounting changed")
    expected_id = RESULT_PREFIX * _canonical_sha256(Any[RESULT_TAG, body])
    object["replay_id"] == expected_id ||
        _reject("origin projection replay result identity is stale")
    object
end

function _require_fresh_process()
    options = Base.JLOptions()
    options.startupfile == 2 ||
        _reject("independent origin projection requires --startup-file=no")
    options.historyfile == 0 ||
        _reject("independent origin projection requires --history-file=no")
    options.use_compiled_modules == 0 ||
        _reject("independent origin projection requires --compiled-modules=no")
    options.use_pkgimages == 0 ||
        _reject("independent origin projection requires --pkgimages=no")
    options.isinteractive == 0 ||
        _reject("independent origin projection cannot run interactively")
    isempty(Base.unsafe_load_commands(options.commands)) ||
        _reject("independent origin projection forbids -L/-e load commands")
    nothing
end

function _read_support(path::AbstractString)
    selected = abspath(String(path))
    ispath(selected) && !islink(selected) && isfile(selected) ||
        _reject("origin support input is not a regular non-symlink file")
    raw = read(selected)
    document = try
        IR.parse_exact_json_bytes(raw)
    catch error
        _reject("origin support input is not canonical exact JSON: " *
                sprint(showerror, error))
    end
    _validate_support(document)
end

"""Verify one fixed CR-1 archive and independently compare one support."""
function verify_archive_projection(
        archive_directory::AbstractString, manifest_id::AbstractString,
        support_path::AbstractString)
    _require_fresh_process()
    registry_id = try
        archive = IR._assert_real_directory(
            archive_directory, "origin projection archive directory")
        roots = IR._assert_real_directory(
            joinpath(archive, "roots"), "origin projection roots directory")
        name = IR.archive_address_filename("manifest", manifest_id, ".json")
        raw = IR._read_regular_file(
            joinpath(roots, name), "origin projection manifest")
        manifest = IR.validate_closure_manifest(IR.parse_exact_json_bytes(raw))
        manifest["manifest_id"] == manifest_id ||
            _reject("origin projection root path and manifest differ")
        String(manifest["body"]["profile_registry"]["artifact_id"])
    catch error
        error isa OriginProjectionRejected && rethrow()
        _reject("independent CR-1 archive dispatch failed: " *
                sprint(showerror, error))
    end
    resolved = try
        if registry_id == EXPECTED_CR1_PROFILE_REGISTRY_ID
            IR.verify_archive(
                archive_directory, manifest_id;
                validate_identities = true)
        elseif registry_id == CURRENT_CR1_PROFILE_REGISTRY_ID
            CURRENT.replay_current_cr1_archive(
                archive_directory, manifest_id)
        else
            _reject("origin projection selected an unreviewed CR-1 registry")
        end
    catch error
        error isa OriginProjectionRejected && rethrow()
        _reject("independent CR-1 archive replay failed: " *
                sprint(showerror, error))
    end
    support = _read_support(support_path)
    _result_document(_project_resolved(resolved, support))
end

end
