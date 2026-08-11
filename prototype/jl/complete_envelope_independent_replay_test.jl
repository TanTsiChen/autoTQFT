#!/usr/bin/env julia
"""Lightweight synthetic controls for the independent Julia CR-1 reader."""

include(joinpath(@__DIR__, "src", "CompleteEnvelopeIndependentReplay.jl"))
using .CompleteEnvelopeIndependentReplay
using Test
import SHA

const IR = CompleteEnvelopeIndependentReplay
const CI = CompleteEnvelopeIndependentReplay.CanonicalIdentity

canonical(value) = IR.canonical_stream_bytes(value)
sha256(raw) = bytes2hex(SHA.sha256(raw))
document_digest(tag, schema, body) =
    sha256(canonical(Any[tag, schema, body]))

# The old-A1 evidence executable is intentionally bound to the reviewed reader
# bytes at commit 19a2efe.  Once the successor reader evolves, that historical
# driver remains evidence at its receipt-bound commit and must not have its
# compiled hash silently updated.  Its unit controls run only at the bound
# source version; successor-driver controls belong to the new executable.
const _LEGACY_A1_READER_SHA256 =
    "d9e748c3de84cf154e266d9734bd98332f32a15daa13cbb89104d0fa116e0eca"
const _LEGACY_A1_DRIVER_COMPATIBLE = sha256(read(joinpath(
    @__DIR__, "src", "CompleteEnvelopeIndependentReplay.jl"))) ==
    _LEGACY_A1_READER_SHA256
if _LEGACY_A1_DRIVER_COMPATIBLE
    include(joinpath(@__DIR__, "complete_envelope_a1_independent_replay.jl"))
    const A1R = CompleteEnvelopeA1IndependentReplay
end

include(joinpath(@__DIR__, "cr1_independent_archive_replay.jl"))
const CR1R = CR1IndependentArchiveReplay

function artifact_reference(artifact_id, artifact_schema, raw;
                            media_type = "application/json")
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" => artifact_id,
        "artifact_schema" => artifact_schema,
        "media_type" => media_type,
        "byte_count" => length(raw),
        "sha256" => sha256(raw))
end

is_identity(value) =
    value isa AbstractDict &&
    get(value, "schema", nothing) == "canonical-identity@v1" &&
    Set(keys(value)) == Set([
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload"])

is_identity_reference(value) =
    value isa AbstractDict &&
    get(value, "schema", nothing) == "canonical-identity-reference@v1" &&
    Set(keys(value)) == Set(["schema", "id", "canonical_identity"])

function pack_wire(value, link!; identity_root = false)
    if is_identity_reference(value)
        identity = value["canonical_identity"]
        value["id"] == identity["id"] || error("bad test identity reference")
        return link!("identity_reference", identity)
    elseif is_identity(value) && !identity_root
        return link!("identity", value)
    elseif value === nothing
        return Dict{String,Any}("wire_type" => "null")
    elseif value isa Bool
        return Dict{String,Any}("wire_type" => "boolean", "value" => value)
    elseif value isa Integer
        return Dict{String,Any}("wire_type" => "integer", "value" => value)
    elseif value isa AbstractString
        return Dict{String,Any}("wire_type" => "string", "value" => value)
    elseif value isa AbstractVector
        return Dict{String,Any}(
            "wire_type" => "array",
            "items" => [pack_wire(item, link!) for item in value])
    elseif value isa AbstractDict
        return Dict{String,Any}(
            "wire_type" => "object",
            "members" => [Dict{String,Any}(
                "key" => String(key),
                "value" => pack_wire(value[key], link!))
                for key in sort(String.(collect(keys(value))))])
    end
    error("test packer received a non-exact value")
end

function mint_identity_node(identity, references)
    links = Dict{String,Any}[]
    function link!(wire_type, child)
        reference = references[child["id"]]
        marker = Dict{String,Any}(
            "wire_type" => wire_type,
            "occurrence" => "identity-" *
                lpad(string(length(links)), 8, '0'),
            "original_identity_id" => child["id"],
            "artifact" => deepcopy(reference))
        push!(links, marker)
        marker
    end
    packed = pack_wire(identity, link!; identity_root = true)
    body = Dict{String,Any}(
        "activation" => "differential-only",
        "authority" =>
            "differential_transport_of_one_complete_identity_no_scientific_authority",
        "original_identity_id" => identity["id"],
        "packed_identity" => packed,
        "identity_dependency_occurrence_count" => length(links),
        "complete_envelope_semantics_preserved" => true,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    schema = "complete-envelope-identity-node@v1-candidate"
    node = Dict{String,Any}(
        "schema" => schema,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "node_id" => "complete-envelope-node-sha256-" *
            document_digest(
                "autotqft-complete-envelope-identity-node@v1",
                schema, body),
        "body" => body)
    raw = canonical(node)
    reference = artifact_reference(node["node_id"], schema, raw)
    node, reference, raw, links
end

function mint_logical_root(document, references)
    links = Dict{String,Any}[]
    function link!(wire_type, child)
        reference = references[child["id"]]
        marker = Dict{String,Any}(
            "wire_type" => wire_type,
            "occurrence" => "identity-" *
                lpad(string(length(links)), 8, '0'),
            "original_identity_id" => child["id"],
            "artifact" => deepcopy(reference))
        push!(links, marker)
        marker
    end
    packed = pack_wire(document, link!)
    expanded = canonical(document)
    body = Dict{String,Any}(
        "activation" => "differential-only",
        "authority" =>
            "differential_transport_of_exact_logical_root_no_scientific_authority",
        "root_profile" => "synthetic-complete-envelope@v1",
        "expanded_root_schema" => document["schema"],
        "expanded_root_byte_count" => length(expanded),
        "expanded_root_sha256" => sha256(expanded),
        "packed_root" => packed,
        "identity_occurrence_count" => length(links),
        "exact_expanded_bytes_required" => true,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    schema = "complete-envelope-logical-root@v1-candidate"
    root = Dict{String,Any}(
        "schema" => schema,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "root_id" => "complete-envelope-root-sha256-" *
            document_digest(
                "autotqft-complete-envelope-logical-root@v1",
                schema, body),
        "body" => body)
    raw = canonical(root)
    reference = artifact_reference(root["root_id"], schema, raw)
    root, reference, raw, links, expanded
end

function mint_registry()
    profiles = Any[
        Dict{String,Any}(
            "artifact_schema" =>
                "complete-envelope-identity-node@v1-candidate",
            "media_type" => "application/json",
            "byte_validation_profile" => "autotqft-exact-json@v1",
            "identity_validation_profile" =>
                "complete-envelope-identity-node-content-address@v1",
            "dependency_extraction_profile" =>
                "complete-envelope-identity-occurrences@v1",
            "dependency_rules" => Any[Dict{String,Any}(
                "role" => "identity_dependency",
                "target_artifact_schemas" => Any[
                    "complete-envelope-identity-node@v1-candidate"])]),
        Dict{String,Any}(
            "artifact_schema" =>
                "complete-envelope-logical-root@v1-candidate",
            "media_type" => "application/json",
            "byte_validation_profile" => "autotqft-exact-json@v1",
            "identity_validation_profile" =>
                "complete-envelope-logical-root-content-address@v1",
            "dependency_extraction_profile" =>
                "complete-envelope-root-identity-occurrences@v1",
            "dependency_rules" => Any[Dict{String,Any}(
                "role" => "root_identity",
                "target_artifact_schemas" => Any[
                    "complete-envelope-identity-node@v1-candidate"])])]
    body = Dict{String,Any}(
        "activation" => "proposal-only",
        "authority" =>
            "compiled_profile_descriptors_no_verdict_no_release_authority",
        "profiles" => profiles,
        "caller_selected_validator_authority" => false,
        "scientific_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    schema = "closed-artifact-profile-registry@v1-candidate"
    registry = Dict{String,Any}(
        "schema" => schema,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "registry_id" => "closed-artifact-profile-registry-sha256-" *
            document_digest(
                "autotqft-closed-artifact-profile-registry@v1",
                schema, body),
        "body" => body)
    raw = canonical(registry)
    reference = artifact_reference(registry["registry_id"], schema, raw)
    registry, reference, raw
end

function mint_manifest(registry_reference, artifact_references,
                       root_ids, edges)
    index = sort(
        [deepcopy(reference) for reference in artifact_references];
        by = reference -> reference["artifact_id"])
    sorted_edges = sort(
        [deepcopy(edge) for edge in edges];
        by = edge -> (
            edge["dependent_artifact_id"], edge["occurrence"],
            edge["role"], edge["dependency_artifact_id"]))
    body = Dict{String,Any}(
        "activation" => "proposal-only",
        "authority" =>
            "exact_byte_closure_no_verdict_no_identity_no_admission_no_writer",
        "reference_schema" => "scientific-artifact-reference@v1",
        "profile_registry" => deepcopy(registry_reference),
        "roots" => sort(String.(root_ids)),
        "artifact_index" => index,
        "dependency_occurrences" => sorted_edges,
        "artifact_count" => length(index),
        "dependency_occurrence_count" => length(sorted_edges),
        "unresolved_behavior" =>
            "missing_or_corrupt_bytes_publish_no_root_and_emit_no_scientific_verdict",
        "collision_policy" =>
            "equal_artifact_id_unequal_exact_bytes_retain_both_quarantine_and_publish_no_root",
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    remint_manifest(body)
end

function remint_manifest(body)
    schema = "closed-artifact-closure-manifest@v1-candidate"
    manifest = Dict{String,Any}(
        "schema" => schema,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "manifest_id" => "closed-artifact-closure-manifest-sha256-" *
            document_digest(
                "autotqft-closed-artifact-closure-manifest@v1",
                schema, body),
        "body" => body)
    manifest, canonical(manifest)
end

function edge(dependent, marker, role)
    Dict{String,Any}(
        "dependent_artifact_id" => dependent,
        "occurrence" => marker["occurrence"],
        "role" => role,
        "dependency_artifact_id" => marker["artifact"]["artifact_id"])
end

function write_archive_file(path, raw)
    mkpath(dirname(path))
    open(path, "w") do io
        write(io, raw)
    end
end

function publish_manifest(archive, manifest, raw)
    name = IR.archive_address_filename(
        "manifest", manifest["manifest_id"], ".json")
    write_archive_file(joinpath(archive, "roots", name), raw)
end

function build_fixture(base)
    leaf = CI.mint_identity(
        "autotqft.test.complete-envelope.leaf@v1", "TST",
        Dict{String,Any}("value" => 7, "truth" => true))
    identity_reference(identity) = Dict{String,Any}(
        "schema" => "canonical-identity-reference@v1",
        "id" => identity["id"],
        "canonical_identity" => identity)
    parent = CI.mint_identity(
        "autotqft.test.complete-envelope.parent@v1", "TST",
        Dict{String,Any}(
            "direct" => leaf,
            "reference" => identity_reference(leaf),
            "label" => "parent"))
    logical = Dict{String,Any}(
        "schema" => "synthetic-complete-envelope@v1",
        "direct" => parent,
        "reference" => identity_reference(parent),
        "items" => Any[nothing, false, 11, "exact"])

    by_identity = Dict{String,Dict{String,Any}}()
    documents = Dict{String,Dict{String,Any}}()
    raw_by_id = Dict{String,Vector{UInt8}}()
    node_edges = Dict{String,Any}[]

    leaf_node, leaf_ref, leaf_raw, leaf_links =
        mint_identity_node(leaf, by_identity)
    isempty(leaf_links) || error("leaf unexpectedly has dependencies")
    by_identity[leaf["id"]] = leaf_ref
    documents[leaf_ref["artifact_id"]] = leaf_node
    raw_by_id[leaf_ref["artifact_id"]] = leaf_raw

    parent_node, parent_ref, parent_raw, parent_links =
        mint_identity_node(parent, by_identity)
    by_identity[parent["id"]] = parent_ref
    documents[parent_ref["artifact_id"]] = parent_node
    raw_by_id[parent_ref["artifact_id"]] = parent_raw
    append!(node_edges, [
        edge(parent_ref["artifact_id"], marker, "identity_dependency")
        for marker in parent_links])

    root, root_ref, root_raw, root_links, expanded =
        mint_logical_root(logical, by_identity)
    documents[root_ref["artifact_id"]] = root
    raw_by_id[root_ref["artifact_id"]] = root_raw
    append!(node_edges, [
        edge(root_ref["artifact_id"], marker, "root_identity")
        for marker in root_links])

    registry, registry_ref, registry_raw = mint_registry()
    documents[registry_ref["artifact_id"]] = registry
    raw_by_id[registry_ref["artifact_id"]] = registry_raw
    references = [
        registry_ref, leaf_ref, parent_ref, root_ref]
    manifest, manifest_raw = mint_manifest(
        registry_ref, references, [root_ref["artifact_id"]], node_edges)

    archive = joinpath(base, "archive")
    mkpath(joinpath(archive, "objects"))
    mkpath(joinpath(archive, "roots"))
    for reference in references
        artifact_id = reference["artifact_id"]
        name = IR.archive_address_filename("artifact", artifact_id, ".bin")
        write_archive_file(
            joinpath(archive, "objects", name), raw_by_id[artifact_id])
    end
    publish_manifest(archive, manifest, manifest_raw)
    oracle = joinpath(base, "oracle.json")
    write_archive_file(oracle, expanded)
    (
        archive = archive,
        manifest = manifest,
        manifest_id = manifest["manifest_id"],
        registry_ref = registry_ref,
        leaf_ref = leaf_ref,
        parent_ref = parent_ref,
        root_ref = root_ref,
        root_id = root_ref["artifact_id"],
        raw_by_id = raw_by_id,
        logical = logical,
        expanded = expanded,
        oracle = oracle,
    )
end

function runtime_component_id(logical_name, digest)
    "cr1-runtime-component-sha256-" * sha256(canonical(Any[
        "autotqft-cr1-runtime-component@v1", logical_name, digest]))
end

function source_profile(logical_name)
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

function source_descriptor(schema, media_type)
    Dict{String,Any}(
        "artifact_schema" => schema,
        "media_type" => media_type,
        "byte_validation_profile" => "exact-opaque-bytes@v1",
        "identity_validation_profile" =>
            "existing-opaque-artifact-identity-" * schema * "@v1",
        "dependency_extraction_profile" => "no-dependencies@v1",
        "dependency_rules" => Any[])
end

function runtime_descriptor()
    Dict{String,Any}(
        "artifact_schema" => "atlas-runtime-contract@v2-candidate",
        "media_type" => "application/json",
        "byte_validation_profile" => "autotqft-exact-json@v1",
        "identity_validation_profile" =>
            "existing-exact-document-identity-" *
            "atlas-runtime-contract@v2-candidate@v1",
        "dependency_extraction_profile" =>
            "exact-compact-reference-occurrences@v1",
        "dependency_rules" => Any[
            Dict{String,Any}(
                "role" => "runtime_base_contract",
                "target_artifact_schemas" => Any[
                    "json-document-source@v1"]),
            Dict{String,Any}(
                "role" => "runtime_component_registry",
                "target_artifact_schemas" => Any[
                    "json-document-source@v1"]),
            Dict{String,Any}(
                "role" => "validator_component",
                "target_artifact_schemas" => Any[
                    "implementation-source@v1",
                    "json-document-source@v1",
                    "json-schema-source@v1",
                    "julia-source@v1",
                    "python-source@v1"]),
        ])
end

function remint_runtime!(document)
    document["runtime_id"] = "atlas-runtime-contract-v2-sha256-" *
        sha256(canonical(Any[
            "autotqft-atlas-runtime-contract@v2", document["body"]]))
    document
end

validate_structural_runtime(document) = IR._validate_runtime_document(
    document; require_fixed_candidate = false)

function remint_component_binding!(body; domain =
        "autotqft.validator-component@atlas-effective-candidate-v14")
    payload = body["profile_component_binding"]["payload"]
    body["profile_component_binding"] = CI.mint_identity(
        domain, "VC", payload)
    body
end

function build_runtime_validator_fixture()
    names = sort(unique(vcat(
        collect(IR._RUNTIME_DEPENDENCY_PATHS),
        collect(IR._RUNTIME_SELECTION_PATHS))))
    raw_by_name = Dict{String,Vector{UInt8}}()
    references = Dict{String,Dict{String,Any}}()
    components = Any[]
    for name in names
        # JSON-labelled source is intentionally opaque here: its bytes need
        # not be a JSON document for this source profile.
        raw = Vector{UInt8}(codeunits("synthetic-source\0" * name))
        schema, media_type = source_profile(name)
        reference = artifact_reference(
            runtime_component_id(name, sha256(raw)), schema, raw;
            media_type = media_type)
        raw_by_name[name] = raw
        references[name] = reference
        push!(components, Dict{String,Any}(
            "logical_name" => name,
            "artifact" => deepcopy(reference)))
    end
    dependency_rows = Any[
        Dict{String,Any}(
            "path" => name,
            "sha256" => references[name]["sha256"])
        for name in IR._RUNTIME_DEPENDENCY_PATHS]
    component = Dict{String,Any}(
        "role" => "atlas_profile_registry_validator",
        "component_profile" =>
            "exact-closed-artifact-scalar-a1-profile-compiler@candidate-1",
        "entrypoint" => Dict{String,Any}(
            "module" => "solver_verifier_cr1_adapter",
            "callable" =>
                "compile_scalar_a1_profile_registry_candidate"),
        "semantic_contract" =>
            "fixed-30-schema-scalar-category-a1-and-complete-envelope-" *
            "differential-profile-role-target-universe-with-exact-byte-" *
            "validation-and-dependency-extraction@v1",
        "call_signature" =>
            "no-input-to-immutable-process-local-profile-registry@v1",
        "supported_scopes" => Any["closed_artifact_scalar_a1"],
        "unsupported_scope_semantics" => "fail_closed",
        "dependency_paths" => collect(IR._RUNTIME_DEPENDENCY_PATHS),
        "dependency_sha256" => sha256(canonical(dependency_rows)),
        "implementation_status" =>
            "fixed_scalar_a1_cr1_profile_component_candidate_not_released")
    source_registry = Dict{String,Any}(
        "schema" =>
            "atlas-validator-component-successor-registry@v14-candidate",
        "registry_version" =>
            "autotqft-atlas-validator-components@candidate-14-cr1-scalar-a1",
        "semantic_sha256" =>
            "4ed5662be779ea5606c60c09f3bd2595192e2f12b43bba9ba2ff9984f44a3cfb")
    implementation_id = sha256(canonical(Dict{String,Any}(
        "source_registry" => source_registry,
        "component" => component)))
    payload = Dict{String,Any}(
        "schema" => "atlas-effective-validator-component-body@v2",
        "effective_registry" => Dict{String,Any}(
            "schema" =>
                "atlas-validator-component-effective-contract@v14-candidate",
            "registry_version" =>
                "autotqft-atlas-validator-components@effective-candidate-14-v1",
            "semantic_sha256" =>
                "5406ec1c0b62b5760426d54165142960f8a1e21aeff5bcba71661f96a54abad2"),
        "source_registry" => source_registry,
        "role" => "atlas_profile_registry_validator",
        "scope" => "closed_artifact_scalar_a1",
        "implementation_id" => implementation_id,
        "component" => component,
        "released_authority" => false,
        "product_authority" => false)
    binding = CI.mint_identity(
        "autotqft.validator-component@atlas-effective-candidate-v14",
        "VC", payload)
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" =>
            "closed_artifact_runtime_binding_no_verdict_no_admission_no_writer",
        "base_runtime_contract" => deepcopy(references[
            "prototype/atlas_runtime_contract_v1_candidate.json"]),
        "effective_component_registry" => deepcopy(references[
            "prototype/atlas_validator_component_effective_v14_candidate.json"]),
        "profile_registry" => Dict{String,Any}(
            "schema" => "closed-artifact-profile-registry@v1-candidate",
            "registry_id" =>
                "closed-artifact-profile-registry-sha256-" *
                "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262"),
        "profile_component_binding" => binding,
        "components" => components,
        "exact_source_bytes_required" => true,
        "caller_selected_callbacks" => false,
        "scientific_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    document = Dict{String,Any}(
        "schema" => "atlas-runtime-contract@v2-candidate",
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "runtime_id" => "pending",
        "body" => body)
    remint_runtime!(document)
    (
        document = document,
        references = references,
        raw_by_name = raw_by_name,
        runtime_raw = canonical(document),
    )
end

function substitute_runtime_source!(document, logical_name, new_raw)
    body = document["body"]
    row = only(filter(
        item -> item["logical_name"] == logical_name,
        body["components"]))
    schema, media_type = source_profile(logical_name)
    reference = artifact_reference(
        runtime_component_id(logical_name, sha256(new_raw)),
        schema, new_raw; media_type = media_type)
    row["artifact"] = deepcopy(reference)
    if logical_name == "prototype/atlas_runtime_contract_v1_candidate.json"
        body["base_runtime_contract"] = deepcopy(reference)
    elseif logical_name ==
            "prototype/atlas_validator_component_effective_v14_candidate.json"
        body["effective_component_registry"] = deepcopy(reference)
    end
    if logical_name in IR._RUNTIME_DEPENDENCY_PATHS
        references = Dict(
            item["logical_name"] => item["artifact"]
            for item in body["components"])
        dependency_rows = Any[
            Dict{String,Any}(
                "path" => name,
                "sha256" => references[name]["sha256"])
            for name in IR._RUNTIME_DEPENDENCY_PATHS]
        payload = body["profile_component_binding"]["payload"]
        payload["component"]["dependency_sha256"] =
            sha256(canonical(dependency_rows))
        payload["implementation_id"] = sha256(canonical(Dict{String,Any}(
            "source_registry" => payload["source_registry"],
            "component" => payload["component"])))
        remint_component_binding!(body)
    end
    remint_runtime!(document)
    reference
end

@testset "streaming canonical emitter and strict parser" begin
    values = Any[
        nothing,
        true,
        -13,
        "controls\b\f\n\r\t\0\x1f/😀",
        Any[1, true, nothing, "é"],
        Dict{String,Any}(
            "😀" => 0, "é" => 1, "a" => Any[2, false])]
    for value in values
        @test canonical(value) == CI.canonical_bytes(value)
    end
    @test IR.parse_exact_json_bytes(canonical(values[end])) == values[end]
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits("{\"x\":1,\"x\":2}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits("{\"x\":0.5}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits("{\"x\":1e0}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits(" {\"x\":1}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits("{\"x\":\"e\u0301\"}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits("{\"x\":\"\\ud800\"}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        Vector{UInt8}(codeunits("{\"x\":\"\\/\"}")))
    @test_throws ReplayRejected IR.parse_exact_json_bytes(
        UInt8[0x22, 0xff, 0x22])
end

@testset "physical layout domain separation" begin
    actual_manifest =
        "closed-artifact-closure-manifest-sha256-" *
        "0c51db2b3620f5eae31b2ee240ba56d952e934e5e3453f93303599def92913e5"
    @test IR.archive_address_filename("manifest", actual_manifest, ".json") ==
        "7ebaf49afaf325624c2071f6590a8ca587d112e5948f31cd4ef293c1e44167e5.json"
    @test basename(IR.archive_address_filename(
        "manifest", actual_manifest, ".json")) != actual_manifest * ".json"
end

@testset "exact compact-reference occurrence extraction" begin
    @test length(IR._FIXED_EXACT_JSON_PROFILE_RULES) == 22
    function compact_reference(token, schema = "complete-exact-n-presentation@v1")
        Dict{String,Any}(
            "schema" => "scientific-artifact-reference@v1",
            "artifact_id" => "test-artifact-" * token,
            "artifact_schema" => schema,
            "media_type" => "application/json",
            "byte_count" => 1,
            "sha256" => repeat(token, 64))
    end

    document = Dict{String,Any}(
        # Object traversal must be key-sorted, independent of insertion order.
        "z_unknown" => compact_reference("a"),
        "body" => Dict{String,Any}(
            "components" => Any[
                Dict{String,Any}("artifact" => compact_reference("b"))],
            "input_artifacts" => Any[
                compact_reference("c"), compact_reference("d")],
            "subject" => compact_reference("e")))
    occurrences = IR._compact_reference_dependencies(document, "parent")
    @test [(row.occurrence, row.role, row.dependency_artifact_id)
           for row in occurrences] == [
        (IR._path_occurrence(("body", "components", 0, "artifact")),
         "validator_component", "test-artifact-b"),
        (IR._path_occurrence(("body", "input_artifacts", 0)),
         "solver_input", "test-artifact-c"),
        (IR._path_occurrence(("body", "input_artifacts", 1)),
         "solver_input", "test-artifact-d"),
        (IR._path_occurrence(("body", "subject")),
         "verified_subject", "test-artifact-e"),
        (IR._path_occurrence(("z_unknown",)),
         "embedded_artifact", "test-artifact-a"),
    ]

    # Once an exact compact reference is recognized it is an atomic leaf;
    # strings inside it must not be reinterpreted as nested references.
    @test length(IR._compact_reference_dependencies(
        compact_reference("f"), "root-parent")) == 1

    malformed = compact_reference("0")
    malformed["sha256"] = "not-a-digest"
    @test_throws ReplayRejected IR._compact_reference_dependencies(
        malformed, "parent")

    descriptor = Dict{String,Any}(
        "artifact_schema" => "complete-exact-n-presentation@v1",
        "media_type" => "application/json",
        "byte_validation_profile" => "autotqft-exact-json@v1",
        "identity_validation_profile" =>
            "existing-exact-document-identity-" *
            "complete-exact-n-presentation@v1@v1",
        "dependency_extraction_profile" =>
            "exact-compact-reference-occurrences@v1",
        "dependency_rules" => Any[])
    @test IR._require_exact_json_descriptor(
        descriptor, "complete-exact-n-presentation@v1") === nothing
    for field in (
            "media_type", "byte_validation_profile",
            "identity_validation_profile", "dependency_extraction_profile")
        substituted = deepcopy(descriptor)
        substituted[field] = "substituted-profile@v1"
        @test_throws ReplayRejected IR._require_exact_json_descriptor(
            substituted, "complete-exact-n-presentation@v1")
    end
    substituted = deepcopy(descriptor)
    push!(substituted["dependency_rules"], Dict{String,Any}(
        "role" => "embedded_artifact",
        "target_artifact_schemas" => Any[
            "complete-exact-n-presentation@v1"]))
    @test_throws ReplayRejected IR._require_exact_json_descriptor(
        substituted, "complete-exact-n-presentation@v1")
end

@testset "fixed Runtime and opaque source profiles" begin
    candidate_path = normpath(joinpath(
        @__DIR__, "..", "atlas_runtime_contract_v2_candidate.json"))
    candidate_raw = read(candidate_path)
    if !isempty(candidate_raw) && candidate_raw[end] == 0x0a
        candidate_raw = candidate_raw[1:end-1]
    end
    candidate = IR.parse_exact_json_bytes(candidate_raw)
    @test candidate["runtime_id"] == IR._CURRENT_FIXED_RUNTIME_ID
    @test IR._validate_runtime_document(candidate) == candidate
    candidate_reference = artifact_reference(
        candidate["runtime_id"], "atlas-runtime-contract@v2-candidate",
        candidate_raw)
    candidate_document, candidate_occurrences = IR._validate_profile_artifact(
        runtime_descriptor(), candidate_reference, candidate_raw,
        Dict{String,ProfileHandler}(), candidate["runtime_id"])
    @test candidate_document == candidate
    @test length(candidate_occurrences) == 62

    crossed_fixed_binding = deepcopy(candidate)
    crossed_payload = crossed_fixed_binding["body"][
        "profile_component_binding"]["payload"]
    crossed_payload["effective_registry"]["semantic_sha256"] =
        IR._EFFECTIVE_COMPONENT_SEMANTIC_SHA256
    crossed_payload["source_registry"]["semantic_sha256"] =
        IR._SOURCE_COMPONENT_SEMANTIC_SHA256
    crossed_payload["implementation_id"] = sha256(canonical(
        Dict{String,Any}(
            "source_registry" => crossed_payload["source_registry"],
            "component" => crossed_payload["component"])))
    remint_component_binding!(crossed_fixed_binding["body"])
    remint_runtime!(crossed_fixed_binding)
    @test_throws ReplayRejected IR._validate_runtime_document(
        crossed_fixed_binding)

    fixture = build_runtime_validator_fixture()
    validated = validate_structural_runtime(fixture.document)
    @test validated == fixture.document
    @test length(validated["body"]["components"]) == 60
    @test length(validated["body"][
        "profile_component_binding"]["payload"]["component"][
            "dependency_paths"]) == 39

    occurrences = IR._runtime_dependencies(
        validated, validated["runtime_id"])
    @test length(occurrences) == 62
    @test count(row -> row.role == "runtime_base_contract", occurrences) == 1
    @test count(
        row -> row.role == "runtime_component_registry", occurrences) == 1
    @test count(row -> row.role == "validator_component", occurrences) == 60

    runtime_reference = artifact_reference(
        fixture.document["runtime_id"],
        "atlas-runtime-contract@v2-candidate", fixture.runtime_raw)
    # The focused fixture qualifies the generic shape but is not the frozen
    # Runtime candidate.  The archive-facing built-in must reject it.
    @test_throws ReplayRejected IR._validate_profile_artifact(
        runtime_descriptor(), runtime_reference, fixture.runtime_raw,
        Dict{String,ProfileHandler}(), fixture.document["runtime_id"])

    # A substitution that recomputes source bytes, the source artifact ID and
    # reference, every affected component digest/binding, the Runtime ID, and
    # the manifest-facing Runtime reference remains a different candidate.
    # Generic structural qualification may describe it, but independent
    # evidence for the frozen candidate fails closed.
    for name in (
            "prototype/complete_envelope_a1_differential.py",
            "prototype/atlas_runtime_contract_v1_candidate.json",
            "prototype/atlas_validator_component_effective_v14_candidate.json",
            "prototype/canonical_identity.py")
        substituted = deepcopy(fixture.document)
        new_raw = Vector{UInt8}(codeunits(
            "self-consistent-substituted-source\0" * name))
        source_reference = substitute_runtime_source!(
            substituted, name, new_raw)
        @test IR._reference_matches_bytes(
            source_reference, new_raw, "self-consistent source") === nothing
        @test validate_structural_runtime(substituted) == substituted
        substituted_raw = canonical(substituted)
        # This exact reference is what a self-consistently reminted closure
        # manifest would carry for the substituted Runtime root.
        substituted_runtime_reference = artifact_reference(
            substituted["runtime_id"],
            "atlas-runtime-contract@v2-candidate", substituted_raw)
        @test IR.validate_artifact_reference(
            substituted_runtime_reference) == substituted_runtime_reference
        @test_throws ReplayRejected IR._validate_profile_artifact(
            runtime_descriptor(), substituted_runtime_reference,
            substituted_raw, Dict{String,ProfileHandler}(),
            substituted["runtime_id"])
    end

    representative_names = Dict(
        "implementation-source@v1" => "requirements.txt",
        "json-document-source@v1" =>
            "prototype/atlas_runtime_contract_v1_candidate.json",
        "json-schema-source@v1" =>
            "prototype/schemas/atlas_runtime_contract_v2_candidate.schema.json",
        "julia-source@v1" => "prototype/jl/src/Exact.jl",
        "python-source@v1" => "prototype/canonical_identity.py")
    for (schema, name) in representative_names
        reference = fixture.references[name]
        raw = fixture.raw_by_name[name]
        parsed, dependencies = IR._validate_profile_artifact(
            source_descriptor(schema, reference["media_type"]),
            reference, raw, Dict{String,ProfileHandler}(),
            reference["artifact_id"])
        @test parsed == raw
        @test isempty(dependencies)
    end

    substituted_descriptor = source_descriptor(
        "python-source@v1", "text/plain")
    substituted_descriptor["identity_validation_profile"] =
        "caller-selected-validator@v1"
    selected = fixture.references["prototype/canonical_identity.py"]
    @test_throws ReplayRejected IR._validate_profile_artifact(
        substituted_descriptor, selected,
        fixture.raw_by_name["prototype/canonical_identity.py"],
        Dict{String,ProfileHandler}(), selected["artifact_id"])

    invalid_n_raw = canonical(Dict{String,Any}(
        "schema" => "complete-exact-n-presentation@v1"))
    invalid_n_reference = artifact_reference(
        "invalid-profile-sha256-" * repeat("a", 64),
        "complete-exact-n-presentation@v1", invalid_n_raw)
    n_descriptor = Dict{String,Any}(
        "artifact_schema" => "complete-exact-n-presentation@v1",
        "media_type" => "application/json",
        "byte_validation_profile" => "autotqft-exact-json@v1",
        "identity_validation_profile" =>
            "existing-exact-document-identity-complete-exact-n-" *
            "presentation@v1@v1",
        "dependency_extraction_profile" =>
            "exact-compact-reference-occurrences@v1",
        "dependency_rules" => Any[])
    @test_throws ReplayRejected IR._validate_profile_artifact(
        n_descriptor, invalid_n_reference,
        invalid_n_raw, Dict{String,ProfileHandler}(),
        invalid_n_reference["artifact_id"])

    valid_n = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => "trivial-fusion-ring",
        "cat" => "trivial-category",
        "labels" => Any["0"],
        "unit" => "0",
        "N" => Any[Any["0", "0", "0", 1]],
        "F" => Dict{String,Any}(),
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
    valid_n_raw = canonical(valid_n)
    valid_n_reference = artifact_reference(
        "valid-n-profile-sha256-" * sha256(valid_n_raw),
        "complete-exact-n-presentation@v1", valid_n_raw)
    parsed_n, n_dependencies = IR._validate_profile_artifact(
        n_descriptor, valid_n_reference, valid_n_raw,
        Dict{String,ProfileHandler}(), valid_n_reference["artifact_id"])
    @test parsed_n == valid_n
    @test isempty(n_dependencies)

    reducible = deepcopy(valid_n)
    reducible["F"]["0|0|0|0|0|0"] = Dict{String,Any}(
        "coeffs" => Any[-1, 0, 1],
        "root_order" => "real_imag_lex_exact@v1",
        "root_index" => 1)
    @test_throws ReplayRejected IR._validate_spec_v3(reducible)

    assigned = Dict(valid_n_reference["artifact_id"] => valid_n_reference)
    embedded = Dict{String,Any}("subject" => deepcopy(valid_n_reference))
    @test IR._validate_embedded_reference_bindings(
        embedded, assigned) === nothing
    embedded["subject"]["sha256"] = repeat("0", 64)
    @test_throws ReplayUnresolved IR._validate_embedded_reference_bindings(
        embedded, assigned)

    bad_source_reference = deepcopy(selected)
    bad_source_reference["sha256"] = repeat("0", 64)
    @test_throws ReplayUnresolved IR._reference_matches_bytes(
        bad_source_reference,
        fixture.raw_by_name["prototype/canonical_identity.py"],
        "mutated source")

    substituted_registry = deepcopy(fixture.document)
    substituted_registry["body"]["profile_registry"]["registry_id"] =
        "closed-artifact-profile-registry-sha256-" * repeat("0", 64)
    remint_runtime!(substituted_registry)
    @test_throws ReplayRejected validate_structural_runtime(
        substituted_registry)

    changed_runtime_reference = deepcopy(fixture.document)
    changed_runtime_reference["body"]["base_runtime_contract"] = deepcopy(
        changed_runtime_reference["body"]["effective_component_registry"])
    remint_runtime!(changed_runtime_reference)
    @test_throws ReplayRejected validate_structural_runtime(
        changed_runtime_reference)

    changed_hash = deepcopy(fixture.document)
    changed_hash["body"]["components"][1]["artifact"]["sha256"] =
        repeat("0", 64)
    remint_runtime!(changed_hash)
    @test_throws ReplayRejected validate_structural_runtime(changed_hash)

    changed_media = deepcopy(fixture.document)
    changed_media["body"]["components"][1]["artifact"]["media_type"] =
        "application/json"
    remint_runtime!(changed_media)
    @test_throws ReplayRejected validate_structural_runtime(changed_media)

    changed_name = deepcopy(fixture.document)
    changed_name["body"]["components"][1]["logical_name"] *= ".copy"
    remint_runtime!(changed_name)
    @test_throws ReplayRejected validate_structural_runtime(changed_name)

    changed_type = deepcopy(fixture.document)
    changed_type["body"]["components"][1]["artifact"]["artifact_schema"] =
        "implementation-source@v1"
    remint_runtime!(changed_type)
    @test_throws ReplayRejected validate_structural_runtime(changed_type)

    changed_dependencies = deepcopy(fixture.document)
    deleteat!(changed_dependencies["body"][
        "profile_component_binding"]["payload"]["component"][
            "dependency_paths"], 1)
    remint_component_binding!(changed_dependencies["body"])
    remint_runtime!(changed_dependencies)
    @test_throws ReplayRejected validate_structural_runtime(
        changed_dependencies)

    changed_domain = deepcopy(fixture.document)
    remint_component_binding!(
        changed_domain["body"];
        domain = "autotqft.validator-component@substituted-v14")
    remint_runtime!(changed_domain)
    @test_throws ReplayRejected validate_structural_runtime(changed_domain)

    changed_scope = deepcopy(fixture.document)
    changed_scope["body"]["profile_component_binding"]["payload"]["scope"] =
        "substituted_scope"
    remint_component_binding!(changed_scope["body"])
    remint_runtime!(changed_scope)
    @test_throws ReplayRejected validate_structural_runtime(changed_scope)

    changed_entrypoint = deepcopy(fixture.document)
    changed_entrypoint["body"]["profile_component_binding"]["payload"][
        "component"]["entrypoint"]["callable"] = "caller_callback"
    remint_component_binding!(changed_entrypoint["body"])
    remint_runtime!(changed_entrypoint)
    @test_throws ReplayRejected validate_structural_runtime(
        changed_entrypoint)

    changed_authority = deepcopy(fixture.document)
    changed_authority["body"]["scientific_authority"] = true
    remint_runtime!(changed_authority)
    @test_throws ReplayRejected validate_structural_runtime(
        changed_authority)
end

@testset "independent archive, bridge, and oracle positive" begin
    mktempdir() do directory
        fixture = build_fixture(directory)
        resolved = IR.verify_archive(fixture.archive, fixture.manifest_id)
        @test resolved.root_ids == [fixture.root_id]
        @test count(
            reference["artifact_schema"] ==
                "complete-envelope-identity-node@v1-candidate"
            for reference in values(resolved.references)) == 2
        measured_count, digest = IR.measure_logical_root(
            resolved, fixture.root_id)
        @test measured_count == length(fixture.expanded)
        @test digest == sha256(fixture.expanded)
        result = IR.compare_logical_root_oracle(
            resolved, fixture.root_id, fixture.oracle)
        @test result.exact_byte_match
        @test result.byte_count == length(fixture.expanded)
        @test !result.category_algebra_recomputed
        @test !result.scientific_authority
        @test !result.admission_authority
        @test !result.writer_authority
        @test !result.product_authority

        node_descriptor = only(filter(
            profile -> profile["artifact_schema"] ==
                "complete-envelope-identity-node@v1-candidate",
            resolved.registry["body"]["profiles"]))
        widened_descriptor = deepcopy(node_descriptor)
        push!(widened_descriptor["dependency_rules"], Dict{String,Any}(
            "role" => "unreviewed_extra_role",
            "target_artifact_schemas" => Any[
                "complete-envelope-identity-node@v1-candidate"]))
        @test_throws ReplayRejected IR._require_exact_bridge_rules(
            widened_descriptor, "identity_dependency")

        externally_handled = IR.ResolvedArchive(
            resolved.archive_directory, resolved.manifest_id,
            resolved.manifest, resolved.registry, resolved.references,
            resolved.artifact_bytes, resolved.documents, resolved.root_ids,
            true)
        @test_throws ReplayUnresolved IR.compare_logical_root_oracle(
            externally_handled, fixture.root_id, fixture.oracle)

        # Parsed dictionaries are caller-visible diagnostics, never a cached
        # verdict.  A later replay reopens the explicit manifest and exact
        # object paths, so mutating the returned copies cannot affect evidence.
        resolved.documents[fixture.parent_ref["artifact_id"]]["body"][
            "authority"] = "caller-mutated-diagnostic"
        resolved.manifest["manifest_id"] = "caller-mutated-diagnostic"
        empty!(resolved.root_ids)
        repeated_count, repeated_digest = IR.measure_logical_root(
            resolved, fixture.root_id)
        @test repeated_count == length(fixture.expanded)
        @test repeated_digest == sha256(fixture.expanded)

        identity = CI.mint_identity(
            "autotqft.test.decode@v1", "TST", Dict("x" => 1))
        reference = artifact_reference(
            "complete-envelope-node-sha256-" * repeat("a", 64),
            "complete-envelope-identity-node@v1-candidate",
            UInt8[0x00])
        direct = Dict{String,Any}(
            "wire_type" => "identity",
            "occurrence" => "identity-00000000",
            "original_identity_id" => identity["id"],
            "artifact" => reference)
        indirect = deepcopy(direct)
        indirect["wire_type"] = "identity_reference"
        @test IR.decode_wire(direct, _marker -> identity) == identity
        decoded_reference = IR.decode_wire(indirect, _marker -> identity)
        @test decoded_reference["schema"] ==
            "canonical-identity-reference@v1"
        @test decoded_reference["canonical_identity"] == identity
        bad_tag = deepcopy(direct)
        bad_tag["wire_type"] = "identity-ish"
        @test_throws ReplayRejected IR.validate_wire(bad_tag)
    end
end

function with_manifest_mutation(mutate!::Function, fixture)
    body = deepcopy(fixture.manifest["body"])
    mutate!(body)
    manifest, raw = remint_manifest(body)
    publish_manifest(fixture.archive, manifest, raw)
    manifest["manifest_id"]
end

@testset "manifest, reference, graph, and file mutations" begin
    mktempdir() do directory
        fixture = build_fixture(directory)
        missing_edge_id = with_manifest_mutation(fixture) do body
            deleteat!(body["dependency_occurrences"], 1)
            body["dependency_occurrence_count"] -= 1
        end
        @test_throws ReplayRejected IR.verify_archive(
            fixture.archive, missing_edge_id)

        repeated_edge_id = with_manifest_mutation(fixture) do body
            push!(body["dependency_occurrences"],
                  deepcopy(body["dependency_occurrences"][1]))
            sort!(body["dependency_occurrences"]; by = edge -> (
                edge["dependent_artifact_id"], edge["occurrence"],
                edge["role"], edge["dependency_artifact_id"]))
            body["dependency_occurrence_count"] += 1
        end
        @test_throws ReplayRejected IR.verify_archive(
            fixture.archive, repeated_edge_id)

        unsorted_edge_id = with_manifest_mutation(fixture) do body
            reverse!(body["dependency_occurrences"])
        end
        @test_throws ReplayRejected IR.verify_archive(
            fixture.archive, unsorted_edge_id)

        wrong_role_id = with_manifest_mutation(fixture) do body
            body["dependency_occurrences"][1]["role"] = "wrong_role"
            sort!(body["dependency_occurrences"]; by = edge -> (
                edge["dependent_artifact_id"], edge["occurrence"],
                edge["role"], edge["dependency_artifact_id"]))
        end
        @test_throws ReplayRejected IR.verify_archive(
            fixture.archive, wrong_role_id)

        cycle_id = with_manifest_mutation(fixture) do body
            push!(body["dependency_occurrences"], Dict{String,Any}(
                "dependent_artifact_id" => fixture.leaf_ref["artifact_id"],
                "occurrence" => "identity-99999999",
                "role" => "identity_dependency",
                "dependency_artifact_id" => fixture.parent_ref["artifact_id"]))
            sort!(body["dependency_occurrences"]; by = edge -> (
                edge["dependent_artifact_id"], edge["occurrence"],
                edge["role"], edge["dependency_artifact_id"]))
            body["dependency_occurrence_count"] += 1
        end
        @test_throws ReplayRejected IR.verify_archive(fixture.archive, cycle_id)

        extra_id = with_manifest_mutation(fixture) do body
            fake = artifact_reference(
                "synthetic-extra-sha256-" * repeat("b", 64),
                "complete-envelope-identity-node@v1-candidate",
                UInt8[0x00])
            push!(body["artifact_index"], fake)
            sort!(body["artifact_index"];
                  by = reference -> reference["artifact_id"])
            body["artifact_count"] += 1
        end
        @test_throws ReplayRejected IR.verify_archive(fixture.archive, extra_id)

        bad_reference_id = with_manifest_mutation(fixture) do body
            selected = only(filter(
                reference -> reference["artifact_id"] == fixture.root_id,
                body["artifact_index"]))
            selected["byte_count"] += 1
        end
        @test_throws ReplayUnresolved IR.verify_archive(
            fixture.archive, bad_reference_id)

        wrong_media_id = with_manifest_mutation(fixture) do body
            selected = only(filter(
                reference -> reference["artifact_id"] == fixture.root_id,
                body["artifact_index"]))
            selected["media_type"] = "application/octet-stream"
        end
        @test_throws ReplayRejected IR.verify_archive(
            fixture.archive, wrong_media_id)

        object_name = IR.archive_address_filename(
            "artifact", fixture.root_id, ".bin")
        object_path = joinpath(fixture.archive, "objects", object_name)
        original = read(object_path)
        corrupt = copy(original)
        corrupt[length(corrupt) ÷ 2] ⊻= 0x01
        write_archive_file(object_path, corrupt)
        @test_throws ReplayUnresolved IR.verify_archive(
            fixture.archive, fixture.manifest_id)
        write_archive_file(object_path, original)

        rm(object_path)
        @test_throws ReplayUnresolved IR.verify_archive(
            fixture.archive, fixture.manifest_id)
        write_archive_file(object_path, original)

        backup = object_path * ".backup"
        write_archive_file(backup, original)
        rm(object_path)
        symlink(backup, object_path)
        @test_throws ReplayRejected IR.verify_archive(
            fixture.archive, fixture.manifest_id)
    end
end

@testset "oracle head, middle, tail, truncation, and trailing bytes" begin
    mktempdir() do directory
        fixture = build_fixture(directory)
        resolved = IR.verify_archive(fixture.archive, fixture.manifest_id)
        function rejected_oracle(name, bytes)
            path = joinpath(directory, name)
            write_archive_file(path, bytes)
            @test_throws ReplayRejected IR.compare_logical_root_oracle(
                resolved, fixture.root_id, path)
        end
        head = copy(fixture.expanded)
        head[1] ⊻= 0x01
        rejected_oracle("head.json", head)
        middle = copy(fixture.expanded)
        middle[length(middle) ÷ 2] ⊻= 0x01
        rejected_oracle("middle.json", middle)
        tail = copy(fixture.expanded)
        tail[end] ⊻= 0x01
        rejected_oracle("tail.json", tail)
        rejected_oracle("truncated.json", fixture.expanded[1:end-1])
        rejected_oracle("trailing.json", vcat(fixture.expanded, UInt8(' ')))
        symlink(fixture.oracle, joinpath(directory, "oracle-link.json"))
        @test_throws ReplayRejected IR.compare_logical_root_oracle(
            resolved, fixture.root_id, joinpath(directory, "oracle-link.json"))
    end
end

if _LEGACY_A1_DRIVER_COMPATIBLE

function a1_synthetic_target(fixture)
    root = A1R.IR.parse_exact_json_bytes(
        fixture.raw_by_id[fixture.root_id])
    closure_identity_dependencies = count(
        edge["role"] in ("root_identity", "identity_dependency")
        for edge in fixture.manifest["body"]["dependency_occurrences"])
    A1R.ExecutionTarget(
        fixture.manifest_id,
        [fixture.root_id],
        fixture.root_id,
        fixture.registry_ref["artifact_id"],
        nothing,
        length(fixture.expanded),
        sha256(fixture.expanded),
        fixture.manifest["body"]["artifact_count"],
        fixture.manifest["body"]["dependency_occurrence_count"],
        2,
        root["body"]["identity_occurrence_count"],
        closure_identity_dependencies)
end

function a1_fixed_result()
    target = A1R.FIXED_TARGET
    Dict{String,Any}(
        "artifact_count" => target.artifact_count,
        "dependency_occurrence_count" =>
            target.dependency_occurrence_count,
        "identity_node_count" => target.identity_node_count,
        "root_direct_identity_occurrence_count" =>
            target.root_direct_identity_occurrence_count,
        "closure_identity_dependency_occurrence_count" =>
            target.closure_identity_dependency_occurrence_count,
        "complete_exact_byte_stream_compared" => true,
        "exact_byte_count" => target.oracle_byte_count,
        "exact_sha256" => target.oracle_sha256,
        "exact_byte_match" => true,
        "external_profile_handlers_used" => false,
        "bindings_stable_through_execution" => true)
end

function mint_a1_test_receipt(implementation, environment)
    previous = A1R._FRESH_EXECUTION_TOKEN[]
    token = Ref{Nothing}()
    A1R._FRESH_EXECUTION_TOKEN[] = token
    try
        A1R._build_receipt(
            implementation, environment, a1_fixed_result(); token=token)
    finally
        A1R._FRESH_EXECUTION_TOKEN[] = previous
    end
end

function remint_a1_test_receipt!(receipt)
    receipt["receipt_id"] = A1R._receipt_id(receipt["body"])
    receipt
end

@testset "A1 independent receipt binds its exact implementation and scope" begin
    bindings = A1R._measure_execution_bindings()
    receipt = mint_a1_test_receipt(
        bindings.implementation, bindings.environment)
    @test A1R._validate_receipt(
        receipt;
        expected_implementation=bindings.implementation,
        expected_environment=bindings.environment) == receipt
    @test receipt["body"]["implementation_binding"][
        "non_driver_compiled_sha256_enforced"]
    @test receipt["body"]["implementation_binding"][
        "reader_loading_model"] ==
        "compiled-sha-verified-private-exact-byte-copy-before-module-evaluation"
    raw = A1R.IR.canonical_stream_bytes(receipt)
    @test A1R.IR.parse_exact_json_bytes(raw) == receipt

    @test_throws A1R.ReplayBoundaryRejected A1R._build_receipt(
        bindings.implementation, bindings.environment, a1_fixed_result();
        token=Ref{Nothing}())

    changed_source = deepcopy(receipt)
    changed_source["body"]["implementation_binding"]["source_files"][1][
        "sha256"] = repeat("0", 64)
    changed_source["body"]["implementation_binding"][
        "source_bundle_sha256"] = A1R._canonical_sha256(
            changed_source["body"]["implementation_binding"]["source_files"])
    remint_a1_test_receipt!(changed_source)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        changed_source;
        expected_implementation=bindings.implementation,
        expected_environment=bindings.environment)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        changed_source)

    duplicate_source = deepcopy(receipt)
    duplicate_source["body"]["implementation_binding"]["source_files"][2] =
        deepcopy(duplicate_source["body"]["implementation_binding"][
            "source_files"][1])
    duplicate_source["body"]["implementation_binding"][
        "source_bundle_sha256"] = A1R._canonical_sha256(
            duplicate_source["body"]["implementation_binding"]["source_files"])
    remint_a1_test_receipt!(duplicate_source)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        duplicate_source)

    changed_environment = deepcopy(receipt)
    changed_environment["body"]["runtime_environment"]["project_toml"][
        "byte_count"] += 1
    remint_a1_test_receipt!(changed_environment)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        changed_environment;
        expected_implementation=bindings.implementation,
        expected_environment=bindings.environment)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        changed_environment)

    changed_target = deepcopy(receipt)
    changed_target["body"]["input_binding"]["oracle_exact_byte_count"] -= 1
    remint_a1_test_receipt!(changed_target)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        changed_target)

    changed_result = deepcopy(receipt)
    changed_result["body"]["result"]["exact_byte_match"] = false
    remint_a1_test_receipt!(changed_result)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        changed_result)

    consumed_verdict = deepcopy(receipt)
    consumed_verdict["body"]["process"]["prior_verdict_consumed"] = true
    remint_a1_test_receipt!(consumed_verdict)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        consumed_verdict)

    crossed_authority = deepcopy(receipt)
    crossed_authority["body"]["scientific_authority"] = true
    remint_a1_test_receipt!(crossed_authority)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        crossed_authority)

    false_independence = deepcopy(receipt)
    false_independence["body"]["independent_evidence"] = false
    remint_a1_test_receipt!(false_independence)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        false_independence)

    wrong_receipt_id = deepcopy(receipt)
    wrong_receipt_id["receipt_id"] = A1R.RECEIPT_PREFIX * repeat("0", 64)
    @test_throws A1R.ReplayBoundaryRejected A1R._validate_receipt(
        wrong_receipt_id)

    mktempdir() do directory
        output = joinpath(directory, "receipt.json")
        A1R._publish_receipt(output, receipt)
        @test read(output) == raw
        existing = read(output)
        @test_throws A1R.ReplayBoundaryRejected A1R._publish_receipt(
            output, receipt)
        @test read(output) == existing

        unrelated = joinpath(directory, "unrelated-existing-output")
        write_archive_file(unrelated, UInt8[0x00, 0xff, 0x01])
        before = read(unrelated)
        @test_throws A1R.ReplayBoundaryRejected A1R._publish_receipt(
            unrelated, receipt)
        @test read(unrelated) == before

        linked_output = joinpath(directory, "linked-output")
        symlink(output, linked_output)
        @test_throws A1R.ReplayBoundaryRejected A1R._ensure_output_absent(
            linked_output)
    end

    mktempdir() do directory
        output = joinpath(directory, "incomplete-receipt.json")
        sync_calls = Ref(0)
        function failed_directory_sync(_path)
            sync_calls[] += 1
            error("synthetic directory fsync failure")
        end
        @test_throws A1R.ReplayBoundaryRejected begin
            A1R._publish_receipt_with_directory_sync(
                output, receipt, failed_directory_sync)
        end
        @test sync_calls[] == 2
        @test !ispath(output)
        @test isempty(readdir(directory))
    end
end

@testset "A1 driver uses one complete traversal after cheap closure checks" begin
    driver_path = joinpath(
        @__DIR__, "complete_envelope_a1_independent_replay.jl")
    driver_source = read(driver_path, String)
    @test length(collect(eachmatch(
        r"IR\.compare_logical_root_oracle\(", driver_source))) == 1
    @test !occursin("IR.measure_logical_root(", driver_source)
    @test occursin("validate_identities = false", driver_source)
    @test occursin("length(arguments) == 3", driver_source)
    @test occursin("options.startupfile == 2", driver_source)
    @test occursin("options.historyfile == 0", driver_source)
    @test occursin("Base.unsafe_load_commands(options.commands)", driver_source)

    candidate_paths = A1R._candidate_paths()
    @test sha256(read(candidate_paths["independent_reader"])) ==
        A1R.EXPECTED_INDEPENDENT_READER_SHA256
    @test sha256(read(candidate_paths["canonical_identity"])) ==
        A1R.EXPECTED_CANONICAL_IDENTITY_SHA256
    @test sha256(read(candidate_paths["receipt_schema"])) ==
        A1R.EXPECTED_RECEIPT_SCHEMA_SHA256
    @test sha256(read(candidate_paths["project_toml"])) ==
        A1R.EXPECTED_PROJECT_TOML_SHA256
    @test sha256(read(candidate_paths["manifest_toml"])) ==
        A1R.EXPECTED_MANIFEST_TOML_SHA256

    mktempdir() do directory
        fixture = build_fixture(directory)
        target = a1_synthetic_target(fixture)
        stale_files = [
            joinpath(directory, "prior-verdict.json"),
            joinpath(directory, "prior-receipt.json"),
            joinpath(directory, "scientific-cache.bin"),
        ]
        for (index, path) in enumerate(stale_files)
            write_archive_file(path, fill(UInt8(index), index + 2))
        end
        first = A1R._execute_target(
            fixture.archive, fixture.oracle, target)
        @test first["complete_exact_byte_stream_compared"]
        @test first["exact_byte_match"]
        @test first["exact_byte_count"] == length(fixture.expanded)
        @test first["exact_sha256"] == sha256(fixture.expanded)
        @test first["root_direct_identity_occurrence_count"] ==
            target.root_direct_identity_occurrence_count
        @test first["closure_identity_dependency_occurrence_count"] ==
            target.closure_identity_dependency_occurrence_count
        @test !first["external_profile_handlers_used"]

        for (index, path) in enumerate(stale_files)
            write_archive_file(path, fill(UInt8(9 - index), index + 7))
        end
        second = A1R._execute_target(
            fixture.archive, fixture.oracle, target)
        @test second == first

        wrong_size = A1R.ExecutionTarget(
            target.manifest_id, target.root_ids, target.logical_root_id,
            target.profile_registry_id, target.runtime_id,
            target.oracle_byte_count + 1, target.oracle_sha256,
            target.artifact_count, target.dependency_occurrence_count,
            target.identity_node_count,
            target.root_direct_identity_occurrence_count,
            target.closure_identity_dependency_occurrence_count)
        @test_throws A1R.ReplayBoundaryRejected A1R._execute_target(
            fixture.archive, fixture.oracle, wrong_size)

        wrong_count = A1R.ExecutionTarget(
            target.manifest_id, target.root_ids, target.logical_root_id,
            target.profile_registry_id, target.runtime_id,
            target.oracle_byte_count, target.oracle_sha256,
            target.artifact_count + 1, target.dependency_occurrence_count,
            target.identity_node_count,
            target.root_direct_identity_occurrence_count,
            target.closure_identity_dependency_occurrence_count)
        @test_throws A1R.ReplayBoundaryRejected A1R._execute_target(
            fixture.archive, fixture.oracle, wrong_count)
    end
end

@testset "A1 source and environment measurements fail closed" begin
    mktempdir() do directory
        source = joinpath(directory, "source.jl")
        write_archive_file(source, Vector{UInt8}(codeunits("x = 1\n")))
        measurement = A1R._measure_file(
            "synthetic_source", "prototype/jl/synthetic.jl", source)
        captured = A1R._capture_preverified_source(
            source, "prototype/jl/synthetic.jl", measurement.sha256)
        @test captured.raw == Vector{UInt8}(codeunits("x = 1\n"))
        @test_throws A1R.ReplayBoundaryRejected begin
            A1R._capture_preverified_source(
                source, "prototype/jl/synthetic.jl", repeat("0", 64))
        end
        write_archive_file(source, Vector{UInt8}(codeunits("x = 2\n")))
        @test_throws A1R.ReplayBoundaryRejected A1R._assert_measurements_stable(
            [measurement])

        link = joinpath(directory, "source-link.jl")
        symlink(source, link)
        @test_throws A1R.ReplayBoundaryRejected A1R._measure_file(
            "synthetic_source", "prototype/jl/synthetic.jl", link)
    end
end

else

@testset "old-A1 executable remains receipt-bound to its historical reader" begin
    driver_source = read(joinpath(
        @__DIR__, "complete_envelope_a1_independent_replay.jl"), String)
    @test !_LEGACY_A1_DRIVER_COMPATIBLE
    @test occursin(
        "EXPECTED_INDEPENDENT_READER_SHA256 =\n    \"" *
        _LEGACY_A1_READER_SHA256 * "\"", driver_source)
end

end

function build_state_assembly_projection_fixture()
    fusion_id = "scientific-verification-receipt-sha256-" * repeat("1", 64)
    braided_id = "scientific-verification-receipt-sha256-" * repeat("2", 64)
    legacy_id =
        "scalar-category-receipt-chain-sha256-" * repeat("3", 64)
    runtime_id =
        "scalar-category-receipt-chain-v2-sha256-" * repeat("4", 64)
    state_id = "closed-artifact-receipt-state-sha256-" * repeat("5", 64)
    assembly_id =
        "closed-artifact-receipt-assembly-sha256-" * repeat("6", 64)

    fusion = Dict{String,Any}(
        "schema" => IR.VERIFICATION_RECEIPT_SCHEMA,
        "receipt_id" => fusion_id,
        "body" => Dict{String,Any}(
            "outcome" => "PROVED",
            "parent_receipt_ids" => Any[]))
    braided = Dict{String,Any}(
        "schema" => IR.VERIFICATION_RECEIPT_SCHEMA,
        "receipt_id" => braided_id,
        "body" => Dict{String,Any}(
            "outcome" => "PROVED",
            "parent_receipt_ids" => Any[fusion_id]))
    fusion_reference = artifact_reference(
        fusion_id, IR.VERIFICATION_RECEIPT_SCHEMA, canonical(fusion))
    braided_reference = artifact_reference(
        braided_id, IR.VERIFICATION_RECEIPT_SCHEMA, canonical(braided))

    legacy = Dict{String,Any}(
        "schema" => IR.SCALAR_ROOT_SCHEMA,
        "chain_id" => legacy_id,
        "body" => Dict{String,Any}(
            "fusion_receipt" => fusion_reference,
            "braided_receipt" => braided_reference))
    legacy_reference = artifact_reference(
        legacy_id, IR.SCALAR_ROOT_SCHEMA, canonical(legacy))
    runtime = Dict{String,Any}(
        "schema" => IR.SCALAR_RUNTIME_ROOT_SCHEMA,
        "root_id" => runtime_id,
        "body" => Dict{String,Any}("legacy_root" => legacy_reference))
    runtime_reference = artifact_reference(
        runtime_id, IR.SCALAR_RUNTIME_ROOT_SCHEMA, canonical(runtime))

    edge = Dict{String,Any}(
        "dependent_receipt_id" => braided_id,
        "role" => "proved_parent",
        "dependency_receipt_id" => fusion_id)
    state = Dict{String,Any}(
        "schema" => IR.RECEIPT_STATE_SCHEMA,
        "state_id" => state_id,
        "body" => Dict{String,Any}(
            "receipt_root" => runtime_reference,
            "receipts" => Any[
                Dict{String,Any}(
                    "role" => "fusion_parent",
                    "receipt" => fusion_reference,
                    "outcome" => "PROVED",
                    "parent_receipt_ids" => Any[]),
                Dict{String,Any}(
                    "role" => "braided_child",
                    "receipt" => braided_reference,
                    "outcome" => "PROVED",
                    "parent_receipt_ids" => Any[fusion_id]),
            ],
            "dependency_edges" => Any[edge],
            "conflicts" => Any[]))
    state_reference = artifact_reference(
        state_id, IR.RECEIPT_STATE_SCHEMA, canonical(state))
    assembly = Dict{String,Any}(
        "schema" => IR.RECEIPT_ASSEMBLY_SCHEMA,
        "assembly_id" => assembly_id,
        "body" => Dict{String,Any}(
            "receipt_root" => runtime_reference,
            "receipt_state" => state_reference,
            "receipt_count" => 2,
            "dependency_edge_count" => 1,
            "conflict_count" => 0))
    documents = Dict{String,Any}(
        fusion_id => fusion,
        braided_id => braided,
        legacy_id => legacy,
        runtime_id => runtime,
        state_id => state,
        assembly_id => assembly)
    (documents=documents, state=state, assembly=assembly, runtime=runtime,
     legacy=legacy, expected_roles=("fusion_parent", "braided_child"),
     manifest_roots=Any[assembly_id])
end

@testset "state/assembly projection is exactly bound to route receipts" begin
    fixture = build_state_assembly_projection_fixture()
    validate(fixture) = IR._validate_state_assembly_projection(
        fixture.documents, fixture.state, fixture.assembly, fixture.runtime,
        fixture.legacy, fixture.expected_roles, fixture.manifest_roots)
    @test validate(fixture) === nothing

    wrong_outcome = deepcopy(fixture)
    wrong_outcome.state["body"]["receipts"][1]["outcome"] = "FAILED"
    @test_throws ReplayRejected validate(wrong_outcome)

    swapped_roles = deepcopy(fixture)
    swapped_roles.state["body"]["receipts"][1]["role"] = "braided_child"
    swapped_roles.state["body"]["receipts"][2]["role"] = "fusion_parent"
    @test_throws ReplayRejected validate(swapped_roles)

    wrong_parent = deepcopy(fixture)
    wrong_parent.state["body"]["receipts"][2]["parent_receipt_ids"] = Any[]
    wrong_parent.state["body"]["dependency_edges"] = Any[]
    @test_throws ReplayRejected validate(wrong_parent)

    wrong_edge = deepcopy(fixture)
    edge = wrong_edge.state["body"]["dependency_edges"][1]
    edge["dependent_receipt_id"], edge["dependency_receipt_id"] =
        edge["dependency_receipt_id"], edge["dependent_receipt_id"]
    @test_throws ReplayRejected validate(wrong_edge)

    substituted_receipt = deepcopy(fixture)
    substitute_id =
        "scientific-verification-receipt-sha256-" * repeat("7", 64)
    substitute = Dict{String,Any}(
        "schema" => IR.VERIFICATION_RECEIPT_SCHEMA,
        "receipt_id" => substitute_id,
        "body" => Dict{String,Any}(
            "outcome" => "PROVED", "parent_receipt_ids" => Any[]))
    substituted_receipt.documents[substitute_id] = substitute
    substituted_receipt.state["body"]["receipts"][1]["receipt"] =
        artifact_reference(
            substitute_id, IR.VERIFICATION_RECEIPT_SCHEMA,
            canonical(substitute))
    @test_throws ReplayRejected validate(substituted_receipt)

    wrong_count = deepcopy(fixture)
    wrong_count.assembly["body"]["receipt_count"] = 3
    @test_throws ReplayRejected validate(wrong_count)

    wrong_root = deepcopy(fixture)
    wrong_root.manifest_roots[1] = "different-root"
    @test_throws ReplayRejected validate(wrong_root)
end

function mint_cr1_test_receipt(target, implementation, environment)
    previous = CR1R._FRESH_EXECUTION_TOKEN[]
    token = Ref{Nothing}()
    CR1R._FRESH_EXECUTION_TOKEN[] = token
    try
        CR1R._build_receipt(
            target, implementation, environment,
            CR1R._expected_result(target); token=token)
    finally
        CR1R._FRESH_EXECUTION_TOKEN[] = previous
    end
end

function remint_cr1_test_receipt!(receipt)
    receipt["receipt_id"] = CR1R._receipt_id(receipt["body"])
    receipt
end

@testset "successor CR-1 driver binds fixed targets and no-authority receipts" begin
    bindings = CR1R._measure_execution_bindings()
    @test sort(collect(keys(CR1R.TARGETS))) == [
        "current_a1_runtime_archive",
        "representative_scalar_runtime_archive",
    ]
    @test sum(values(CR1R.CURRENT_A1_TARGET.profile_counts)) ==
        CR1R.CURRENT_A1_TARGET.artifact_count
    @test sum(values(CR1R.REPRESENTATIVE_SCALAR_TARGET.profile_counts)) ==
        CR1R.REPRESENTATIVE_SCALAR_TARGET.artifact_count
    observed_registered_profiles = union(
        Set(keys(CR1R.CURRENT_A1_TARGET.profile_counts)),
        Set(keys(CR1R.REPRESENTATIVE_SCALAR_TARGET.profile_counts)))
    delete!(observed_registered_profiles, IR.PROFILE_REGISTRY_SCHEMA)
    union!(observed_registered_profiles, Set((
        IR.IDENTITY_NODE_SCHEMA,
        IR.LOGICAL_ROOT_SCHEMA,
    )))
    fixed_registered_profiles = union(
        IR._BUILTIN_EXACT_JSON_PROFILES,
        Set(first.(IR._SOURCE_PROFILE_ROWS)),
        Set((
            IR.RUNTIME_CONTRACT_SCHEMA,
            IR.IDENTITY_NODE_SCHEMA,
            IR.LOGICAL_ROOT_SCHEMA,
        )))
    @test length(fixed_registered_profiles) == 30
    @test observed_registered_profiles == fixed_registered_profiles

    substituted_tree_spec = merge(
        first(CR1R.PACKAGE_SOURCE_SPECS), (sha256=repeat("0", 64),))
    @test_throws CR1R.ReplayBoundaryRejected begin
        CR1R._measure_package_source_tree(substituted_tree_spec)
    end

    for target in (
            CR1R.CURRENT_A1_TARGET,
            CR1R.REPRESENTATIVE_SCALAR_TARGET)
        receipt = mint_cr1_test_receipt(
            target, bindings.implementation, bindings.environment)
        @test CR1R._validate_receipt(
            receipt, target;
            expected_implementation=bindings.implementation,
            expected_environment=bindings.environment) == receipt
        @test CR1R.IR.parse_exact_json_bytes(
            CR1R.IR.canonical_stream_bytes(receipt)) == receipt
        @test receipt["body"]["result"][
            "route_cross_document_semantics_replayed"]
        @test receipt["body"]["result"][
            "embedded_references_exactly_bound"]
        @test !receipt["body"]["result"]["category_algebra_recomputed"]
        environment = receipt["body"]["runtime_environment"]
        @test environment["compiled_modules"] === false
        @test environment["package_images"] === false
        @test length(environment["package_source_trees"]) == 9
        @test length(environment["native_libraries"]) == 6
        @test environment["package_source_bundle_sha256"] ==
            CR1R._canonical_sha256(environment["package_source_trees"])
        @test all(!receipt["body"][flag] for flag in (
            "released_authority", "scientific_authority",
            "category_identity_authority", "equivalence_authority",
            "admission_authority", "writer_authority", "product_authority"))

        @test_throws CR1R.ReplayBoundaryRejected CR1R._build_receipt(
            target, bindings.implementation, bindings.environment,
            CR1R._expected_result(target); token=Ref{Nothing}())

        changed_target = deepcopy(receipt)
        changed_target["body"]["target"] =
            target === CR1R.CURRENT_A1_TARGET ?
            CR1R.REPRESENTATIVE_SCALAR_TARGET.name :
            CR1R.CURRENT_A1_TARGET.name
        remint_cr1_test_receipt!(changed_target)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_target, target)

        changed_profile = deepcopy(receipt)
        changed_profile["body"]["result"][
            "observed_artifact_profiles"][1]["count"] += 1
        remint_cr1_test_receipt!(changed_profile)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_profile, target)

        changed_source = deepcopy(receipt)
        changed_source["body"]["implementation_binding"][
            "source_files"][1]["sha256"] = repeat("0", 64)
        changed_source["body"]["implementation_binding"][
            "source_bundle_sha256"] = CR1R._canonical_sha256(
                changed_source["body"]["implementation_binding"][
                    "source_files"])
        remint_cr1_test_receipt!(changed_source)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_source, target;
            expected_implementation=bindings.implementation)

        changed_authority = deepcopy(receipt)
        changed_authority["body"]["scientific_authority"] = true
        remint_cr1_test_receipt!(changed_authority)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_authority, target)

        changed_package_tree = deepcopy(receipt)
        changed_package_tree["body"]["runtime_environment"][
            "package_source_trees"][1]["sha256"] = repeat("0", 64)
        changed_package_tree["body"]["runtime_environment"][
            "package_source_bundle_sha256"] = CR1R._canonical_sha256(
                changed_package_tree["body"]["runtime_environment"][
                    "package_source_trees"])
        remint_cr1_test_receipt!(changed_package_tree)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_package_tree, target)

        changed_native_library = deepcopy(receipt)
        changed_native_library["body"]["runtime_environment"][
            "native_libraries"][1]["sha256"] = repeat("0", 64)
        remint_cr1_test_receipt!(changed_native_library)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_native_library, target;
            expected_environment=bindings.environment)

        changed_package_cache = deepcopy(receipt)
        changed_package_cache["body"]["runtime_environment"][
            "compiled_modules"] = true
        remint_cr1_test_receipt!(changed_package_cache)
        @test_throws CR1R.ReplayBoundaryRejected CR1R._validate_receipt(
            changed_package_cache, target)
    end

    driver_source = read(joinpath(
        @__DIR__, "cr1_independent_archive_replay.jl"), String)
    @test occursin("validate_identities = true", driver_source)
    @test !occursin("profile_handlers =", driver_source)
    @test occursin("length(arguments) == 3", driver_source)
    @test occursin("options.startupfile == 2", driver_source)
    @test occursin("options.historyfile == 0", driver_source)
    @test occursin("options.use_compiled_modules == 0", driver_source)
    @test occursin("options.use_pkgimages == 0", driver_source)
    @test occursin("Base.unsafe_load_commands(options.commands)", driver_source)

    paths = CR1R._candidate_paths()
    @test sha256(read(paths["independent_reader"])) ==
        CR1R.EXPECTED_INDEPENDENT_READER_SHA256
    @test sha256(read(paths["canonical_identity"])) ==
        CR1R.EXPECTED_CANONICAL_IDENTITY_SHA256
    @test sha256(read(paths["receipt_schema"])) ==
        CR1R.EXPECTED_RECEIPT_SCHEMA_SHA256
    @test sha256(read(paths["project_toml"])) ==
        CR1R.EXPECTED_PROJECT_TOML_SHA256
    @test sha256(read(paths["manifest_toml"])) ==
        CR1R.EXPECTED_MANIFEST_TOML_SHA256
end

println(
    "complete_envelope_independent_replay_test.jl: independent exact parser, " *
    "streaming emitter, fixed exact-JSON/source profiles, archive closure, " *
    "route semantics, bridge identity, historical A1 source binding, " *
    "successor receipt binding, and byte-for-byte oracle controls pass")
