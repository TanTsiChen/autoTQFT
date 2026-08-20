using Test
import SHA

include(joinpath(@__DIR__, "src", "CategoryReleaseOriginProjection.jl"))
using .CategoryReleaseOriginProjection

const PROJECTION = CategoryReleaseOriginProjection
const IR = PROJECTION.IR
const CI = PROJECTION.CI

function artifact_reference(artifact_id, schema, document)
    raw = IR.canonical_stream_bytes(document)
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" => String(artifact_id),
        "artifact_schema" => String(schema),
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => bytes2hex(SHA.sha256(raw)))
end

function placeholder_reference(artifact_id, schema)
    artifact_reference(
        artifact_id, schema,
        Dict{String,Any}("artifact_id" => artifact_id, "schema" => schema))
end

function fixture()
    selected = placeholder_reference(
        "selected-presentation", PROJECTION.BRAIDED_PRESENTATION_SCHEMA)
    unselected = placeholder_reference(
        "unselected-presentation", PROJECTION.BRAIDED_PRESENTATION_SCHEMA)

    origin_documents = Dict{String,Any}()
    origin_references = Any[]
    for (origin_id, proposal) in (
            ("proposal-origin-a", selected),
            ("proposal-origin-b", selected),
            ("proposal-origin-c", unselected))
        origin = Dict{String,Any}(
            "schema" => IR.PROPOSAL_ORIGIN_SCHEMA,
            "origin_id" => origin_id,
            "body" => Dict{String,Any}(
                "proposal_artifact" => proposal))
        reference = artifact_reference(
            origin_id, IR.PROPOSAL_ORIGIN_SCHEMA, origin)
        origin_documents[origin_id] = origin
        push!(origin_references, reference)
    end

    bundle = Dict{String,Any}(
        "schema" => IR.PROPOSAL_BUNDLE_SCHEMA,
        "bundle_id" => "proposal-bundle",
        "body" => Dict{String,Any}(
            "proposals" => Any[
                Dict{String,Any}(
                    "proposal_artifact" => selected,
                    "origin_ids" => Any[
                        "proposal-origin-a", "proposal-origin-b"]),
                Dict{String,Any}(
                    "proposal_artifact" => unselected,
                    "origin_ids" => Any["proposal-origin-c"])]))
    bundle_reference = artifact_reference(
        "proposal-bundle", IR.PROPOSAL_BUNDLE_SCHEMA, bundle)
    root = Dict{String,Any}(
        "schema" => IR.SCALAR_ROOT_SCHEMA,
        "chain_id" => "proposal-route-root",
        "body" => Dict{String,Any}(
            "braiding_bundle" => bundle_reference,
            "braided_proposal" => selected,
            "braiding_origins" => origin_references))
    root_reference = artifact_reference(
        "proposal-route-root", IR.SCALAR_ROOT_SCHEMA, root)
    decoy_root = deepcopy(root)
    decoy_root["chain_id"] = "decoy-proposal-route-root"
    decoy_root_reference = artifact_reference(
        "decoy-proposal-route-root", IR.SCALAR_ROOT_SCHEMA, decoy_root)
    runtime_root = Dict{String,Any}(
        "schema" => IR.SCALAR_RUNTIME_ROOT_SCHEMA,
        "root_id" => "runtime-bound-proposal-route-root",
        "body" => Dict{String,Any}("legacy_root" => root_reference))
    runtime_root_reference = artifact_reference(
        "runtime-bound-proposal-route-root",
        IR.SCALAR_RUNTIME_ROOT_SCHEMA, runtime_root)
    assembly = Dict{String,Any}(
        "schema" => IR.RECEIPT_ASSEMBLY_SCHEMA,
        "assembly_id" => "proposal-receipt-assembly",
        "body" => Dict{String,Any}(
            "receipt_root" => runtime_root_reference))
    assembly_reference = artifact_reference(
        "proposal-receipt-assembly", IR.RECEIPT_ASSEMBLY_SCHEMA, assembly)
    manifest_id = "closed-artifact-closure-manifest-sha256-synthetic"
    manifest = Dict{String,Any}(
        "schema" => IR.CLOSURE_MANIFEST_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "manifest_id" => manifest_id,
        "body" => Dict{String,Any}())

    references = Dict{String,Dict{String,Any}}(
        root_reference["artifact_id"] => root_reference,
        decoy_root_reference["artifact_id"] => decoy_root_reference,
        runtime_root_reference["artifact_id"] => runtime_root_reference,
        assembly_reference["artifact_id"] => assembly_reference,
        bundle_reference["artifact_id"] => bundle_reference)
    documents = Dict{String,Any}(
        root_reference["artifact_id"] => root,
        decoy_root_reference["artifact_id"] => decoy_root,
        runtime_root_reference["artifact_id"] => runtime_root,
        assembly_reference["artifact_id"] => assembly,
        bundle_reference["artifact_id"] => bundle)
    for reference in origin_references
        origin_id = String(reference["artifact_id"])
        references[origin_id] = reference
        documents[origin_id] = origin_documents[origin_id]
    end
    resolved = IR.ResolvedArchive(
        "synthetic-not-an-archive",
        manifest_id, manifest,
        Dict{String,Any}(
            "registry_id" => PROJECTION.EXPECTED_CR1_PROFILE_REGISTRY_ID),
        references, Dict{String,Vector{UInt8}}(), documents,
        String[assembly_reference["artifact_id"]], false)

    selected_origins = origin_references[1:2]
    body = Dict{String,Any}(
        "schema" => PROJECTION.SUPPORT_BODY_SCHEMA,
        "activation" => "release-candidate",
        "authority" =>
            "exact_selected_proposal_origin_projection_no_release",
        "membership_claim" => placeholder_reference(
            "membership-r",
            "scientific-category-release-membership@v2-candidate"),
        "matching_assurance" => placeholder_reference(
            "assurance-r",
            "scientific-category-release-assurance@v1-candidate"),
        "route_manifest" => placeholder_reference(
            "route-r",
            "scientific-category-release-route-manifest@v1-candidate"),
        "source_closure_manifest" => placeholder_reference(
            "source-closure-r", IR.CLOSURE_MANIFEST_SCHEMA),
        "proposal_route_root" => root_reference,
        "candidate_membership_receipt" => placeholder_reference(
            "membership-receipt-r",
            "scientific-cr1-category-membership-receipt@v1-candidate"),
        "independent_c7_replay" => placeholder_reference(
            "independent-c7-r",
            "scientific-cr1-independent-c7-replay@v1-candidate"),
        "presentation_evidence" => placeholder_reference(
            "presentation-evidence-r",
            "scientific-verification-receipt-adapter-record@v1-candidate"),
        "category_level" => "R",
        "categorical_profile" => "braided-fusion-category@v1",
        "mathematical_ruleset" => "equivalence@v1-joint-fr-gauge@2",
        "route" => PROJECTION.SCALAR_ROUTE,
        "proposal_bundle" => bundle_reference,
        "selected_proposal" => selected,
        "selected_proposal_origins" => selected_origins,
        "selected_origin_count" => length(selected_origins),
        "selected_origin_accounting_sha256" => bytes2hex(SHA.sha256(
            IR.canonical_stream_bytes(selected_origins))),
        "exact_selected_proposal_owner_projection_derived" => true,
        "complete_selected_origin_set_bound" => true,
        "operational_provenance_only" => true,
        "scientific_construction_claim_established" => false,
        "independent_projection_replay_established" => false,
        "released_origin_support_established" => false)
    for field in PROJECTION.NO_AUTHORITY_FIELDS
        body[field] = false
    end
    identity = CI.mint_identity(
        PROJECTION.SUPPORT_DOMAIN, PROJECTION.SUPPORT_NAMESPACE, body)
    support = Dict{String,Any}(
        "schema" => PROJECTION.SUPPORT_SCHEMA,
        "origin_support_id" => identity["id"],
        "canonical_identity" => identity)
    (
        resolved = resolved,
        support = support,
        selected = selected,
        unselected = unselected,
        selected_origins = selected_origins,
        unselected_origin = origin_references[3],
        decoy_root = decoy_root_reference)
end

function remint(mutate, support)
    body = deepcopy(support["canonical_identity"]["payload"])
    mutate(body)
    identity = CI.mint_identity(
        PROJECTION.SUPPORT_DOMAIN, PROJECTION.SUPPORT_NAMESPACE, body)
    Dict{String,Any}(
        "schema" => PROJECTION.SUPPORT_SCHEMA,
        "origin_support_id" => identity["id"],
        "canonical_identity" => identity)
end

@testset "selected-proposal origin projection" begin
    value = fixture()
    projection = PROJECTION._project_resolved(
        value.resolved, value.support)
    @test projection["selected_proposal"] == value.selected
    @test projection["selected_proposal_origins"] == value.selected_origins
    @test !(value.unselected_origin in
            projection["selected_proposal_origins"])
    @test projection["selected_origin_count"] == 2
    @test projection["archive_profile_registry_id"] ==
        PROJECTION.EXPECTED_CR1_PROFILE_REGISTRY_ID

    current_resolved = IR.ResolvedArchive(
        value.resolved.archive_directory, value.resolved.manifest_id,
        value.resolved.manifest,
        Dict{String,Any}(
            "registry_id" => PROJECTION.CURRENT_CR1_PROFILE_REGISTRY_ID),
        value.resolved.references, value.resolved.artifact_bytes,
        value.resolved.documents, value.resolved.root_ids, false)
    current_projection = PROJECTION._project_resolved(
        current_resolved, value.support)
    @test current_projection["archive_profile_registry_id"] ==
        PROJECTION.CURRENT_CR1_PROFILE_REGISTRY_ID

    subset = remint(value.support) do body
        body["selected_proposal_origins"] = body[
            "selected_proposal_origins"][1:1]
        body["selected_origin_count"] = 1
        body["selected_origin_accounting_sha256"] = bytes2hex(SHA.sha256(
            IR.canonical_stream_bytes(body["selected_proposal_origins"])))
    end
    @test_throws PROJECTION.OriginProjectionRejected begin
        PROJECTION._project_resolved(value.resolved, subset)
    end

    superset = remint(value.support) do body
        body["selected_proposal_origins"] = vcat(
            body["selected_proposal_origins"], [value.unselected_origin])
        body["selected_origin_count"] = 3
        body["selected_origin_accounting_sha256"] = bytes2hex(SHA.sha256(
            IR.canonical_stream_bytes(body["selected_proposal_origins"])))
    end
    @test_throws PROJECTION.OriginProjectionRejected begin
        PROJECTION._project_resolved(value.resolved, superset)
    end

    crossed = remint(value.support) do body
        body["selected_proposal"] = value.unselected
    end
    @test_throws PROJECTION.OriginProjectionRejected begin
        PROJECTION._project_resolved(value.resolved, crossed)
    end

    crossed_root = remint(value.support) do body
        body["proposal_route_root"] = value.decoy_root
    end
    @test_throws PROJECTION.OriginProjectionRejected begin
        PROJECTION._project_resolved(value.resolved, crossed_root)
    end

    stale = deepcopy(value.support)
    stale["canonical_identity"]["payload"]["selected_origin_count"] = 1
    @test_throws PROJECTION.OriginProjectionRejected begin
        PROJECTION._project_resolved(value.resolved, stale)
    end

    wrong_registry = IR.ResolvedArchive(
        value.resolved.archive_directory, value.resolved.manifest_id,
        value.resolved.manifest,
        Dict{String,Any}("registry_id" => "substituted-registry"),
        value.resolved.references, value.resolved.artifact_bytes,
        value.resolved.documents, value.resolved.root_ids, false)
    @test_throws PROJECTION.OriginProjectionRejected begin
        PROJECTION._project_resolved(wrong_registry, value.support)
    end
end

println(
    "category_release_origin_projection_test: selected-only exact owner set, " *
    "explicit frozen/current registry dispatch, " *
    "unselected-origin exclusion, subset/superset/crossed-proposal/archive-" *
    "root/stale-identity/substituted-registry rejection, " *
    "and no authority promotion passed")
