#!/usr/bin/env julia
"""Independently replay one fresh-campaign/current-terminal package.

The Python solver, checkpoint writer, package writer, and closure resolver are
not imported.  This process independently validates the fixed 30-profile
five-root campaign and both selected subclosures, independently rechecks all
two returned F presentations, all four returned scalar F/R presentations,
and the A1 F/R presentation, then replays the complete current 85-profile
terminal and its exact selected-root joins.

The receipt proves the complete *returned batch* and selected terminal named
by the package.  For this fixed rank-two pointed ring it also independently
reconstructs the complete scalar gauge-character action on the sole F and R
coordinates, partitions all four returned F/R presentations, and proves that
the selected scalar root is the unique returned presentation equal to A1.
It does not prove C8 solution-family coverage, a global solution quotient,
empty-state genesis, execution-influence/source closure, release, writer,
product, or scientific authority.
"""
module ScalarA1FreshCurrentMilestoneIndependentReplay

import SHA

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer85Replay.jl"))
using .ScalarA1ReleaseIndependentLayer85Replay
include(joinpath(@__DIR__, "src", "AtlasRIndependent.jl"))
using .AtlasRIndependent

const L85 = ScalarA1ReleaseIndependentLayer85Replay
const IR = L85.IR
const AF = AtlasRIndependent.AtlasFIndependent
const AR = AtlasRIndependent

const PACKAGE_SCHEMA =
    "scalar-a1-fresh-current-milestone-package@v1-candidate"
const PACKAGE_TAG =
    "autotqft-scalar-a1-fresh-current-milestone-package@v1"
const PACKAGE_PREFIX =
    "scalar-a1-fresh-current-milestone-package-sha256-"
const PACKAGE_AUTHORITY =
    "self_contained_fresh_campaign_and_current_terminal_archive_index_no_" *
    "scientific_or_release_authority"
const CHECKPOINT_SCHEMA =
    "scalar-a1-fresh-campaign-durable-checkpoint@v1-candidate"
const CHECKPOINT_TAG =
    "autotqft-scalar-a1-fresh-campaign-durable-checkpoint@v1"
const CHECKPOINT_PREFIX = "scalar-a1-fresh-campaign-checkpoint-sha256-"
const CHECKPOINT_AUTHORITY =
    "durable_exact_fresh_campaign_resume_checkpoint_no_scientific_or_" *
    "release_authority"
const ARCHIVE_LAYOUT = "shared-root-last-closed-artifact-archive@v1"
const ARCHIVE_ADDRESS_TAG = "autotqft-closed-artifact-archive-address@v1"
const FIXED30_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262"
const RECEIPT_SCHEMA =
    "scalar-a1-fresh-current-milestone-independent-replay@v1-candidate"
const RECEIPT_TAG =
    "autotqft-scalar-a1-fresh-current-milestone-independent-replay@v1"
const RECEIPT_PREFIX =
    "scalar-a1-fresh-current-milestone-independent-replay-sha256-"
const RECEIPT_AUTHORITY =
    "independent_returned_sibling_validity_and_current_terminal_replay_no_" *
    "scientific_or_release_authority"

const ASSEMBLY_SCHEMA = "closed-artifact-receipt-assembly@v1-candidate"
const SCALAR_RUNTIME_ROOT_SCHEMA =
    "scientific-scalar-category-receipt-chain-root@v2-candidate"
const A1_RUNTIME_ROOT_SCHEMA =
    "scientific-a1-symmetry-receipt-root@v2-candidate"
const SCALAR_ROOT_SCHEMA =
    "scientific-scalar-category-receipt-chain-root@v1-candidate"
const A1_ROOT_SCHEMA = "scientific-a1-symmetry-receipt-root@v1-candidate"
const NF_SCHEMA = "complete-exact-nf-presentation@v1"
const NFR_SCHEMA = "complete-exact-nfr-presentation@v1"
const TERMINAL_ROOT_SCHEMA =
    "scientific-category-release-partition-origin-support-qualification@" *
    "v1-candidate"

const PACKAGE_BODY_FIELDS = (
    "activation", "authority", "archive_layout", "fresh_checkpoint",
    "fresh_campaign_manifest", "selected_scalar_manifest",
    "selected_a1_manifest", "current_terminal_manifest",
    "selected_scalar_assembly", "selected_a1_assembly",
    "current_terminal_root", "fresh_profile_registry_id",
    "current_terminal_profile_registry_id", "fresh_root_count",
    "current_terminal_artifact_count",
    "current_terminal_typed_occurrence_count",
    "complete_returned_sibling_closure_bound",
    "selected_routes_exactly_shared_with_terminal",
    "current_terminal_archive_bound", "single_archive_object_store",
    "category_algebra_recomputed_during_packaging",
    "independent_replay_complete", "complete_execution_influence_closure",
    "exact_source_byte_closure", "empty_state_genesis_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "all_fresh_siblings_downstream_processed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)
const PACKAGE_TRUE_FIELDS = (
    "complete_returned_sibling_closure_bound",
    "selected_routes_exactly_shared_with_terminal",
    "current_terminal_archive_bound", "single_archive_object_store",
)
const PACKAGE_FALSE_FIELDS = (
    "category_algebra_recomputed_during_packaging",
    "independent_replay_complete", "complete_execution_influence_closure",
    "exact_source_byte_closure", "empty_state_genesis_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "all_fresh_siblings_downstream_processed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)
const CHECKPOINT_BODY_FIELDS = (
    "activation", "authority", "archive_layout",
    "campaign_manifest", "selected_scalar_manifest",
    "selected_a1_manifest", "campaign_profile_registry_id",
    "selected_profile_registry_id", "campaign_roots",
    "selected_scalar_assembly", "selected_a1_assembly",
    "fresh_f_count", "fresh_joint_fr_count",
    "all_returned_siblings_retained",
    "selected_route_subclosures_exact", "category_algebra_recomputed",
    "durable_checkpoint_authority", "independent_replay_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)
const CHECKPOINT_FALSE_FIELDS = (
    "category_algebra_recomputed", "independent_replay_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)

struct FreshCurrentReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::FreshCurrentReplayRejected) =
    print(io, error.message)

_reject(message) = throw(FreshCurrentReplayRejected(String(message)))
_sha256(raw::AbstractVector{UInt8}) = bytes2hex(SHA.sha256(raw))
_id(prefix, tag, body) =
    prefix * _sha256(IR.canonical_stream_bytes(Any[tag, body]))

function _require_dict(value, label)
    value isa AbstractDict || _reject(String(label) * " is not an object")
    all(key -> key isa AbstractString, keys(value)) ||
        _reject(String(label) * " has a non-string key")
    value
end

function _require_keys(value, expected, label)
    object = _require_dict(value, label)
    Set(String.(keys(object))) == Set(String.(collect(expected))) ||
        _reject(String(label) * " has the wrong exact field set")
    object
end

function _reference(value, schema, label)
    reference = try
        IR.validate_artifact_reference(value)
    catch error
        _reject(String(label) * " is not an exact reference: " *
                sprint(showerror, error))
    end
    reference["artifact_schema"] == schema &&
        reference["media_type"] == "application/json" ||
        _reject(String(label) * " has the wrong profile")
    reference
end

function _index_record_filename(kind, address, label)
    kind in ("checkpoint", "milestone-package") ||
        _reject(String(label) * " has an unsupported index-record kind")
    expected_prefix = kind == "checkpoint" ?
        CHECKPOINT_PREFIX : PACKAGE_PREFIX
    address isa AbstractString && startswith(address, expected_prefix) ||
        _reject(String(label) * " has an invalid content address")
    _sha256(IR.canonical_stream_bytes(
        Any[ARCHIVE_ADDRESS_TAG, String(kind), String(address)])) * ".json"
end

function _load_index_record(
        archive_directory, subdirectory, kind, address, label)
    archive = IR._assert_real_directory(archive_directory, "archive directory")
    directory = IR._assert_real_directory(
        joinpath(archive, subdirectory), String(label) * " directory")
    name = _index_record_filename(kind, address, label)
    raw = IR._read_regular_file(joinpath(directory, name), String(label))
    document = try
        IR.parse_exact_json_bytes(raw)
    catch error
        _reject(String(label) * " is not canonical exact JSON: " *
                sprint(showerror, error))
    end
    document, raw
end

function _validate_checkpoint(document)
    object = _require_keys(
        document, ("schema", "checkpoint_id", "body"), "checkpoint")
    object["schema"] == CHECKPOINT_SCHEMA ||
        _reject("checkpoint schema changed")
    body = _require_keys(
        object["body"], CHECKPOINT_BODY_FIELDS, "checkpoint body")
    object["checkpoint_id"] ==
        _id(CHECKPOINT_PREFIX, CHECKPOINT_TAG, body) ||
        _reject("checkpoint content identity changed")
    body["activation"] == "proposal-only" &&
        body["authority"] == CHECKPOINT_AUTHORITY &&
        body["archive_layout"] == ARCHIVE_LAYOUT &&
        body["campaign_profile_registry_id"] == FIXED30_REGISTRY_ID &&
        body["selected_profile_registry_id"] == FIXED30_REGISTRY_ID &&
        body["fresh_f_count"] == 2 &&
        body["fresh_joint_fr_count"] == 4 &&
        body["all_returned_siblings_retained"] === true &&
        body["selected_route_subclosures_exact"] === true &&
        body["durable_checkpoint_authority"] === true ||
        _reject("checkpoint claim boundary changed")
    all(body[field] === false for field in CHECKPOINT_FALSE_FIELDS) ||
        _reject("checkpoint crossed an authority or completeness boundary")
    _reference(
        body["campaign_manifest"], IR.CLOSURE_MANIFEST_SCHEMA,
        "campaign manifest")
    _reference(
        body["selected_scalar_manifest"], IR.CLOSURE_MANIFEST_SCHEMA,
        "selected scalar manifest")
    _reference(
        body["selected_a1_manifest"], IR.CLOSURE_MANIFEST_SCHEMA,
        "selected A1 manifest")
    roots = body["campaign_roots"]
    roots isa AbstractVector && length(roots) == 5 ||
        _reject("checkpoint does not contain five roots")
    for (index, reference) in enumerate(roots)
        _reference(reference, ASSEMBLY_SCHEMA, "campaign root $index")
    end
    root_ids = [String(reference["artifact_id"]) for reference in roots]
    root_ids == sort(unique(root_ids)) ||
        _reject("checkpoint roots are not a canonical exact set")
    scalar = _reference(
        body["selected_scalar_assembly"], ASSEMBLY_SCHEMA,
        "selected scalar assembly")
    a1 = _reference(
        body["selected_a1_assembly"], ASSEMBLY_SCHEMA,
        "selected A1 assembly")
    scalar != a1 && scalar in roots && a1 in roots ||
        _reject("checkpoint selected assemblies are not distinct roots")
    object
end

function _validate_package(document)
    object = _require_keys(
        document, ("schema", "package_id", "body"), "package")
    object["schema"] == PACKAGE_SCHEMA || _reject("package schema changed")
    body = _require_keys(
        object["body"], PACKAGE_BODY_FIELDS, "package body")
    object["package_id"] == _id(PACKAGE_PREFIX, PACKAGE_TAG, body) ||
        _reject("package content identity changed")
    body["activation"] == "scientific-milestone-candidate" &&
        body["authority"] == PACKAGE_AUTHORITY &&
        body["archive_layout"] == ARCHIVE_LAYOUT &&
        body["fresh_profile_registry_id"] == FIXED30_REGISTRY_ID &&
        body["current_terminal_profile_registry_id"] ==
            L85.TERMINAL_PROFILE_REGISTRY_ID &&
        body["fresh_root_count"] == 5 ||
        _reject("package fixed profile/root boundary changed")
    for field in (
            "current_terminal_artifact_count",
            "current_terminal_typed_occurrence_count")
        value = body[field]
        value isa Integer && !(value isa Bool) && value > 0 ||
            _reject("package terminal accounting is invalid")
    end
    all(body[field] === true for field in PACKAGE_TRUE_FIELDS) ||
        _reject("package omitted a required exact archive join")
    all(body[field] === false for field in PACKAGE_FALSE_FIELDS) ||
        _reject("package crossed an authority or completeness boundary")
    _reference(body["fresh_checkpoint"], CHECKPOINT_SCHEMA, "checkpoint")
    for field in (
            "fresh_campaign_manifest", "selected_scalar_manifest",
            "selected_a1_manifest", "current_terminal_manifest")
        _reference(body[field], IR.CLOSURE_MANIFEST_SCHEMA, field)
    end
    scalar = _reference(
        body["selected_scalar_assembly"], ASSEMBLY_SCHEMA,
        "selected scalar assembly")
    a1 = _reference(
        body["selected_a1_assembly"], ASSEMBLY_SCHEMA,
        "selected A1 assembly")
    terminal = _reference(
        body["current_terminal_root"], TERMINAL_ROOT_SCHEMA,
        "current terminal root")
    scalar != a1 && terminal != scalar && terminal != a1 ||
        _reject("package collapsed distinct selected/terminal roots")
    object
end

function _manifest_reference(resolved::IR.ResolvedArchive)
    raw = IR.canonical_stream_bytes(resolved.manifest)
    Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => resolved.manifest_id,
        "artifact_schema" => IR.CLOSURE_MANIFEST_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
    )
end

function _checkpoint_reference(document)
    raw = IR.canonical_stream_bytes(document)
    Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => document["checkpoint_id"],
        "artifact_schema" => CHECKPOINT_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
    )
end

function _exact_subclosure(campaign, selected, label)
    length(selected.root_ids) == 1 ||
        _reject(String(label) * " does not have one root")
    selected.root_ids[1] in campaign.root_ids ||
        _reject(String(label) * " root is absent from the campaign")
    for artifact_id in keys(selected.references)
        get(campaign.references, artifact_id, nothing) ==
                selected.references[artifact_id] ||
            _reject(String(label) * " reference differs from the campaign")
        get(campaign.artifact_bytes, artifact_id, nothing) ==
                selected.artifact_bytes[artifact_id] ||
            _reject(String(label) * " bytes differ from the campaign")
    end
    nothing
end

function _root_dependency_closure(manifest, root_id)
    adjacency = Dict{String,Vector{String}}()
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        dependency = String(edge["dependency_artifact_id"])
        push!(get!(adjacency, dependent, String[]), dependency)
    end
    visited = Set{String}()
    pending = String[String(root_id)]
    while !isempty(pending)
        artifact_id = pop!(pending)
        artifact_id in visited && continue
        push!(visited, artifact_id)
        append!(pending, get(adjacency, artifact_id, String[]))
    end
    visited
end

function _validate_multi_root_route_partition(
        manifest, documents, references, registry_id)
    root_ids = String.(manifest["body"]["roots"])
    length(root_ids) == 5 && length(unique(root_ids)) == 5 ||
        _reject("fresh campaign archive does not have five exact roots")
    all(
        get(references, root_id, nothing) !== nothing &&
        references[root_id]["artifact_schema"] == ASSEMBLY_SCHEMA
        for root_id in root_ids) ||
        _reject("fresh campaign manifest root is not a receipt assembly")

    covered = Set{String}([String(registry_id)])
    root_set = Set(root_ids)
    for root_id in root_ids
        closure = _root_dependency_closure(manifest, root_id)
        root_set ∩ closure == Set([root_id]) ||
            _reject("fresh campaign route closure contains another root")
        all(haskey(references, artifact_id) for artifact_id in closure) ||
            _reject("fresh campaign route closure has no exact bytes")
        route_documents = Dict{String,Any}(
            artifact_id => documents[artifact_id]
            for artifact_id in closure if haskey(documents, artifact_id))
        route_references = Dict{String,Dict{String,Any}}(
            artifact_id => references[artifact_id]
            for artifact_id in closure)
        # Reuse the unchanged strict one-root validator independently for
        # every assembly.  It still requires exactly one legacy root, runtime
        # root, state, and assembly and therefore does not weaken the existing
        # fixed two-route verifier's behavior.
        IR._validate_cross_document_bindings(
            route_documents, route_references, Any[root_id])
        union!(covered, closure)
    end
    covered == Set(keys(references)) ||
        _reject("fresh campaign archive contains an unowned extra artifact")
    nothing
end

"""Independently replay the fixed five-root campaign archive.

The generic CR-1 reader intentionally rejects more than one scalar or A1
assembly.  This campaign-specific reader retains all of its byte, profile,
identity, embedded-reference, typed-occurrence, and physical archive checks,
then applies that unchanged strict validator separately to each dependency-
closed manifest root and requires the five closures to cover the whole graph.
"""
function _verify_campaign_archive(
        archive_directory::AbstractString, manifest_id::AbstractString)
    archive = IR._assert_real_directory(archive_directory, "archive directory")
    objects_directory = IR._assert_real_directory(
        joinpath(archive, "objects"), "archive objects directory")
    roots_directory = IR._assert_real_directory(
        joinpath(archive, "roots"), "archive roots directory")
    manifest_name = IR.archive_address_filename(
        "manifest", manifest_id, ".json")
    manifest_raw = IR._read_regular_file(
        joinpath(roots_directory, manifest_name), "campaign manifest root")
    manifest = IR.validate_closure_manifest(
        IR.parse_exact_json_bytes(manifest_raw))
    manifest["manifest_id"] == manifest_id ||
        _reject("campaign root path and manifest ID differ")

    references = Dict(
        String(reference["artifact_id"]) => Dict{String,Any}(reference)
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        object_name = IR.archive_address_filename(
            "artifact", artifact_id, ".bin")
        raw = IR._read_regular_file(
            joinpath(objects_directory, object_name),
            "archived campaign artifact")
        IR._reference_matches_bytes(
            reference, raw, "archived campaign artifact")
        bytes_by_id[artifact_id] = raw
    end

    registry_reference = manifest["body"]["profile_registry"]
    registry_id = String(registry_reference["artifact_id"])
    registry = IR.validate_profile_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("campaign registry reference differs from its internal ID")
    descriptors = IR._descriptor_map(registry)
    handlers = Dict{String,IR.ProfileHandler}()
    documents = Dict{String,Any}()
    extracted = IR.DependencyOccurrence[]
    for artifact_id in sort(collect(keys(references)))
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        descriptor = get(descriptors, schema, nothing)
        descriptor === nothing &&
            _reject("campaign artifact profile is absent from the registry")
        document, occurrences = IR._validate_profile_artifact(
            descriptor, reference, bytes_by_id[artifact_id], handlers,
            artifact_id)
        document isa AbstractDict &&
            IR._validate_embedded_reference_bindings(document, references)
        if schema == IR.RUNTIME_CONTRACT_SCHEMA
            registry_id == IR._FIXED_PROFILE_REGISTRY_ID ||
                _reject("campaign Runtime used a substituted registry")
            document["body"]["profile_registry"]["registry_id"] ==
                    registry_id ||
                _reject("campaign Runtime and profile registry differ")
        end
        documents[artifact_id] = document
        rules = IR._profile_rules(descriptor)
        seen = Set{String}()
        for occurrence in occurrences
            occurrence isa IR.DependencyOccurrence ||
                _reject("campaign profile emitted an untyped occurrence")
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("campaign profile emitted another artifact dependency")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("campaign profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("campaign profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("campaign profile emitted an unregistered role")
            target = get(
                references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("campaign occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("campaign occurrence target has the wrong profile")
            push!(extracted, occurrence)
        end
    end
    _validate_multi_root_route_partition(
        manifest, documents, references, registry_id)
    sort!(extracted; by=occurrence -> (
        occurrence.dependent_artifact_id, occurrence.occurrence,
        occurrence.role, occurrence.dependency_artifact_id))
    declared = IR.DependencyOccurrence[
        IR.DependencyOccurrence(
            String(edge["dependent_artifact_id"]),
            String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"]))
        for edge in manifest["body"]["dependency_occurrences"]]
    extracted == declared ||
        _reject("campaign manifest differs from independently extracted dependencies")

    resolved = IR.ResolvedArchive(
        archive, String(manifest_id), Dict{String,Any}(manifest),
        Dict{String,Any}(registry), references, bytes_by_id, documents,
        String.(manifest["body"]["roots"]), false)
    IR._validate_bridge_identities_state!(resolved)
    resolved
end

function _route_presentations(campaign)
    scalar = Any[]
    a1 = Any[]
    for root_id in campaign.root_ids
        assembly = campaign.documents[root_id]
        runtime_reference = assembly["body"]["receipt_root"]
        runtime_root = campaign.documents[String(runtime_reference["artifact_id"])]
        legacy_reference = runtime_root["body"]["legacy_root"]
        legacy = campaign.documents[String(legacy_reference["artifact_id"])]
        if runtime_reference["artifact_schema"] == SCALAR_RUNTIME_ROOT_SCHEMA
            legacy_reference["artifact_schema"] == SCALAR_ROOT_SCHEMA ||
                _reject("scalar runtime root selected another legacy profile")
            push!(scalar, Dict{String,Any}(
                "assembly" => campaign.references[root_id],
                "fusion_bundle" => legacy["body"]["fusion_bundle"],
                "fusion" => legacy["body"]["fusion_proposal"],
                "braiding_bundle" => legacy["body"]["braiding_bundle"],
                "braided" => legacy["body"]["braided_proposal"],
            ))
        elseif runtime_reference["artifact_schema"] == A1_RUNTIME_ROOT_SCHEMA
            legacy_reference["artifact_schema"] == A1_ROOT_SCHEMA ||
                _reject("A1 runtime root selected another legacy profile")
            push!(a1, Dict{String,Any}(
                "assembly" => campaign.references[root_id],
                "bundle" => legacy["body"]["symmetry_bundle"],
                "braided" => legacy["body"]["symmetry_proposal"],
            ))
        else
            _reject("campaign assembly selected an unsupported route")
        end
    end
    length(scalar) == 4 && length(a1) == 1 ||
        _reject("campaign changed its four-scalar/one-A1 route partition")
    fusion_ids = unique([
        String(row["fusion"]["artifact_id"]) for row in scalar])
    braided_ids = unique([
        String(row["braided"]["artifact_id"]) for row in scalar])
    length(fusion_ids) == 2 && length(braided_ids) == 4 ||
        _reject("campaign changed its two-F/four-joint-FR returned set")
    a1_id = String(only(a1)["braided"]["artifact_id"])
    a1_id in braided_ids &&
        _reject("distinct scalar and A1 presentation bytes collapsed")

    fusion_bundle_ids = unique([
        String(row["fusion_bundle"]["artifact_id"]) for row in scalar])
    length(fusion_bundle_ids) == 1 ||
        _reject("scalar roots do not share one complete F return batch")
    fusion_bundle = campaign.documents[only(fusion_bundle_ids)]
    fusion_bundle_proposals = [
        String(row["proposal_artifact"]["artifact_id"])
        for row in fusion_bundle["body"]["proposals"]]
    sort(fusion_bundle_proposals) == sort(fusion_ids) &&
        length(fusion_bundle_proposals) == 2 ||
        _reject("complete F bundle differs from the two routed F siblings")

    braiding_bundle_ids = unique([
        String(row["braiding_bundle"]["artifact_id"]) for row in scalar])
    length(braiding_bundle_ids) == 2 ||
        _reject("scalar roots do not retain two parent-specific R batches")
    bundled_braided_ids = String[]
    for bundle_id in braiding_bundle_ids
        bundle = campaign.documents[bundle_id]
        proposal_ids = [
            String(row["proposal_artifact"]["artifact_id"])
            for row in bundle["body"]["proposals"]]
        length(proposal_ids) == 2 && length(unique(proposal_ids)) == 2 ||
            _reject("one parent-specific R bundle is not a complete pair")
        append!(bundled_braided_ids, proposal_ids)
    end
    sort(bundled_braided_ids) == sort(braided_ids) &&
        length(unique(bundled_braided_ids)) == 4 ||
        _reject("complete R bundles differ from the four routed siblings")

    a1_bundle_id = String(only(a1)["bundle"]["artifact_id"])
    a1_bundle = campaign.documents[a1_bundle_id]
    a1_proposals = [
        String(row["proposal_artifact"]["artifact_id"])
        for row in a1_bundle["body"]["proposals"]]
    a1_proposals == [a1_id] ||
        _reject("A1 route does not retain its complete one-proposal batch")
    scalar, a1, sort(fusion_ids), sort(braided_ids), a1_id
end

function _matrix_transport(spec)
    object = _require_keys(spec, (
        "schema", "indexing", "ring", "cat", "labels", "unit", "N",
        "F", "R", "unrecognised", "multiplicity_free",
    ), "scalar presentation")
    object["schema"] == "spec@v3" &&
        object["indexing"] == "scalar@v1" &&
        object["multiplicity_free"] === true &&
        object["unrecognised"] == Any[] ||
        _reject("independent matrix transport requires complete scalar spec@v3")
    raw_labels = object["labels"]
    raw_labels isa AbstractVector && !isempty(raw_labels) &&
        all(label -> label isa AbstractString, raw_labels) ||
        _reject("scalar presentation label universe is invalid")
    labels = String.(raw_labels)
    length(labels) == length(unique(labels)) &&
        object["unit"] isa AbstractString &&
        String(object["unit"]) in labels ||
        _reject("scalar presentation label universe is invalid")
    rows = object["N"]
    rows isa AbstractVector || _reject("scalar fusion table is not an array")
    seen_n = Set{NTuple{3,String}}()
    for row in rows
        row isa AbstractVector && length(row) == 4 &&
            all(label -> label isa AbstractString &&
                    String(label) in labels, row[1:3]) &&
            row[4] isa Integer && !(row[4] isa Bool) && row[4] == 1 ||
            _reject("scalar presentation left the multiplicity-free profile")
        key = NTuple{3,String}(String.(row[1:3]))
        key in seen_n && _reject("scalar presentation repeated an N coordinate")
        push!(seen_n, key)
    end
    function lift(table, source_arity, suffix)
        table isa AbstractDict || _reject("scalar coefficient table is not an object")
        all(key -> key isa AbstractString, keys(table)) ||
            _reject("scalar coefficient table has a non-string key")
        lifted = Dict{String,Any}()
        for key in sort(String.(collect(keys(table))))
            parts = split(key, "|")
            length(parts) == source_arity ||
                _reject("scalar coefficient key has the wrong arity")
            target = join(vcat(parts, suffix), "|")
            haskey(lifted, target) &&
                _reject("matrix transport repeated a coefficient")
            lifted[target] = table[key]
        end
        lifted
    end
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => "fresh-milestone-independent-matrix-transport",
        "cat" => "candidate-independent-replay",
        "labels" => labels,
        "unit" => String(object["unit"]),
        "N" => rows,
        "F" => lift(object["F"], 6, ["1", "1", "1", "1"]),
        "R" => lift(object["R"], 3, ["1", "1"]),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
end

function _exact_unique(values)
    representatives = Any[]
    for value in values
        any(existing -> existing == value, representatives) ||
            push!(representatives, value)
    end
    representatives
end

function _rank2_pointed_coordinates(spec)
    # Reuse only the strict input-shape check above.  The equivalence argument
    # below reconstructs its own complete N-derived coordinate universe and
    # gauge-character rows rather than importing the primary Spine/GaugeClasses
    # implementation.
    _matrix_transport(spec)
    labels = String.(spec["labels"])
    unit = String(spec["unit"])
    length(labels) == 2 ||
        _reject("returned-batch equivalence replay requires the fixed rank-two ring")
    nonunit = only(String[label for label in labels if label != unit])
    tensor = Dict{NTuple{3,String},Int}(
        (String(row[1]), String(row[2]), String(row[3])) => Int(row[4])
        for row in spec["N"])
    expected_n = Set((
        (unit, unit, unit), (unit, nonunit, nonunit),
        (nonunit, unit, nonunit), (nonunit, nonunit, unit),
    ))
    Set(keys(tensor)) == expected_n &&
        all(value == 1 for value in values(tensor)) ||
        _reject("returned-batch ring is not the exact pointed rank-two tensor")
    nv(a, b, c) = get(tensor, (a, b, c), 0)
    non = String[nonunit]
    fkeys = NTuple{6,String}[
        (a, b, c, d, e, f)
        for a in non for b in non for c in non
        for d in labels for e in labels for f in labels
        if nv(a, b, e) > 0 && nv(e, c, d) > 0 &&
           nv(b, c, f) > 0 && nv(a, f, d) > 0]
    rkeys = NTuple{3,String}[
        (a, b, c) for a in non for b in non for c in labels
        if nv(a, b, c) > 0]
    length(fkeys) == 1 && length(rkeys) == 1 ||
        _reject("rank-two returned-batch coordinate universe changed")

    # Complete multiplicity-free scalar gauge character action.  Vertices
    # with a strict-unit input are fixed and absent.  For this ring the +1/-1
    # contributions cancel on both the sole F row and the sole R row.
    vertices = NTuple{3,String}[
        (a, b, c) for a in non for b in non for c in labels
        if nv(a, b, c) > 0]
    length(vertices) == 1 ||
        _reject("rank-two scalar gauge vertex universe changed")
    vertex_index = Dict(vertex => index
                        for (index, vertex) in enumerate(vertices))
    frow = zeros(Int, length(vertices))
    a, b, c, d, e, f = only(fkeys)
    for (vertex, sign) in (
            ((a, b, e), 1), ((e, c, d), 1),
            ((b, c, f), -1), ((a, f, d), -1))
        if vertex[1] != unit && vertex[2] != unit &&
                haskey(vertex_index, vertex)
            frow[vertex_index[vertex]] += sign
        end
    end
    rrow = zeros(Int, length(vertices))
    a, b, c = only(rkeys)
    haskey(vertex_index, (a, b, c)) &&
        (rrow[vertex_index[(a, b, c)]] += 1)
    haskey(vertex_index, (b, a, c)) &&
        (rrow[vertex_index[(b, a, c)]] -= 1)
    all(iszero, frow) && all(iszero, rrow) ||
        _reject("rank-two F/R gauge-character action is not trivial")

    fkey = join(only(fkeys), "|")
    rkey = join(only(rkeys), "|")
    Set(String.(keys(spec["F"]))) == Set([fkey]) &&
        Set(String.(keys(spec["R"]))) == Set([rkey]) ||
        _reject("rank-two presentation is not complete on its exact coordinates")
    fvalue = try
        AF._algnum(spec["F"][fkey])
    catch error
        _reject("rank-two F value is not exact algebraic data: " *
                sprint(showerror, error))
    end
    rvalue = try
        AF._algnum(spec["R"][rkey])
    catch error
        _reject("rank-two R value is not exact algebraic data: " *
                sprint(showerror, error))
    end
    !iszero(fvalue) && !iszero(rvalue) ||
        _reject("rank-two presentation has a zero required coordinate")
    (labels=labels, unit=unit, tensor=tensor,
     fvalue=fvalue, rvalue=rvalue)
end

function _returned_rank2_equivalence_partition(
        campaign, braided_ids, a1_id)
    length(braided_ids) == 4 && length(unique(braided_ids)) == 4 &&
        !(a1_id in braided_ids) ||
        _reject("returned rank-two equivalence input changed its finite set")
    scalar = [
        _rank2_pointed_coordinates(campaign.documents[artifact_id])
        for artifact_id in braided_ids]
    a1 = _rank2_pointed_coordinates(campaign.documents[a1_id])

    # Each row above independently has the exact pointed rank-two tensor.  Its
    # unit-preserving relabeling to any other such row is unique, and its
    # complete based-ring automorphism group contains only the identity.
    # Together with the reconstructed zero gauge-character rows, exact (F,R)
    # values therefore classify this finite returned batch completely even
    # when the scalar and A1 lanes use different literal label names.
    pairs = Any[(row.fvalue, row.rvalue) for row in scalar]
    length(_exact_unique([row.fvalue for row in scalar])) == 2 &&
        length(_exact_unique(pairs)) == 4 ||
        _reject("returned rank-two batch changed its two-F/four-FR partition")
    matches = findall(
        row -> row.fvalue == a1.fvalue && row.rvalue == a1.rvalue,
        scalar)
    length(matches) == 1 ||
        _reject("returned rank-two batch lacks one unique A1 intersection")
    braided_ids[only(matches)]
end

function _verify_presentations(
        campaign, fusion_ids, braided_ids, a1_id)
    mktempdir(prefix="autotqft-fresh-milestone-independent-") do directory
        function write_transport(artifact_id)
            spec = get(campaign.documents, artifact_id, nothing)
            spec isa AbstractDict ||
                _reject("campaign presentation is absent from the archive")
            transported = _matrix_transport(spec)
            path = joinpath(directory, _sha256(codeunits(artifact_id)) * ".json")
            open(path, "w") do io
                IR.write_canonical_json(io, transported)
                flush(io)
            end
            path
        end
        for artifact_id in fusion_ids
            result = AF.verify(write_transport(artifact_id))
            result[1] == :PROVED ||
                _reject("independent F replay failed: " * String(result[2]))
        end
        for artifact_id in vcat(braided_ids, [a1_id])
            result = AR.verify(write_transport(artifact_id))
            result[1] == :PROVED ||
                _reject("independent F/R replay failed: " * String(result[2]))
        end
    end
    nothing
end

function replay(archive_directory::AbstractString, package_id::AbstractString)
    package, package_raw = _load_index_record(
        archive_directory, "packages", "milestone-package", package_id,
        "milestone package")
    _validate_package(package)
    package["package_id"] == package_id ||
        _reject("package path and content address differ")
    body = package["body"]
    checkpoint_id = String(body["fresh_checkpoint"]["artifact_id"])
    checkpoint, checkpoint_raw = _load_index_record(
        archive_directory, "checkpoints", "checkpoint", checkpoint_id,
        "fresh checkpoint")
    _validate_checkpoint(checkpoint)
    checkpoint["checkpoint_id"] == checkpoint_id ||
        _reject("checkpoint path and content address differ")
    IR._reference_matches_bytes(
        body["fresh_checkpoint"], checkpoint_raw, "checkpoint reference")
    checkpoint_body = checkpoint["body"]

    campaign = _verify_campaign_archive(
        archive_directory,
        String(checkpoint_body["campaign_manifest"]["artifact_id"]))
    selected_scalar = IR.verify_archive(
        archive_directory,
        String(checkpoint_body["selected_scalar_manifest"]["artifact_id"]);
        validate_identities=true)
    selected_a1 = IR.verify_archive(
        archive_directory,
        String(checkpoint_body["selected_a1_manifest"]["artifact_id"]);
        validate_identities=true)
    campaign.registry["registry_id"] == FIXED30_REGISTRY_ID &&
        selected_scalar.registry["registry_id"] == FIXED30_REGISTRY_ID &&
        selected_a1.registry["registry_id"] == FIXED30_REGISTRY_ID ||
        _reject("fresh checkpoint selected another profile registry")
    checkpoint_body["campaign_manifest"] == _manifest_reference(campaign) &&
        checkpoint_body["selected_scalar_manifest"] ==
            _manifest_reference(selected_scalar) &&
        checkpoint_body["selected_a1_manifest"] ==
            _manifest_reference(selected_a1) ||
        _reject("checkpoint manifest references differ from archive roots")
    _exact_subclosure(campaign, selected_scalar, "selected scalar")
    _exact_subclosure(campaign, selected_a1, "selected A1")
    roots = Any[campaign.references[root_id] for root_id in campaign.root_ids]
    sort!(roots; by=row -> String(row["artifact_id"]))
    checkpoint_body["campaign_roots"] == roots &&
        checkpoint_body["selected_scalar_assembly"] ==
            selected_scalar.references[only(selected_scalar.root_ids)] &&
        checkpoint_body["selected_a1_assembly"] ==
            selected_a1.references[only(selected_a1.root_ids)] ||
        _reject("checkpoint root accounting differs from fresh archives")

    scalar_rows, a1_rows, fusion_ids, braided_ids, a1_id =
        _route_presentations(campaign)
    checkpoint_body["selected_scalar_assembly"] in
            Any[row["assembly"] for row in scalar_rows] &&
        checkpoint_body["selected_a1_assembly"] == only(a1_rows)["assembly"] ||
        _reject("checkpoint selected route roles changed")
    body["selected_scalar_assembly"] ==
            checkpoint_body["selected_scalar_assembly"] &&
        body["selected_a1_assembly"] ==
            checkpoint_body["selected_a1_assembly"] ||
        _reject("package selected routes differ from its checkpoint")
    matching_scalar_id = _returned_rank2_equivalence_partition(
        campaign, braided_ids, a1_id)
    selected_scalar_rows = Any[
        row for row in scalar_rows
        if row["assembly"] == checkpoint_body["selected_scalar_assembly"]]
    length(selected_scalar_rows) == 1 &&
        String(only(selected_scalar_rows)["braided"]["artifact_id"]) ==
            matching_scalar_id ||
        _reject("checkpoint selected another scalar/A1 intersection")
    _verify_presentations(campaign, fusion_ids, braided_ids, a1_id)

    terminal_manifest_id =
        String(body["current_terminal_manifest"]["artifact_id"])
    terminal_result = try
        L85.replay_terminal_layer85(archive_directory, terminal_manifest_id)
    catch error
        _reject("current terminal replay failed: " * sprint(showerror, error))
    end
    terminal_result.layer_profile_count == 85 &&
        terminal_result.excluded_terminal_profile_count == 0 &&
        terminal_result.complete_terminal_profile_projection_replayed === true ||
        _reject("current terminal did not replay its complete 85 profiles")
    terminal_manifest_name = IR.archive_address_filename(
        "manifest", terminal_manifest_id, ".json")
    roots_directory = IR._assert_real_directory(
        joinpath(archive_directory, "roots"), "archive roots directory")
    terminal_raw = IR._read_regular_file(
        joinpath(roots_directory, terminal_manifest_name),
        "current terminal manifest")
    terminal_manifest = IR.validate_closure_manifest(
        IR.parse_exact_json_bytes(terminal_raw))
    terminal_reference = Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => terminal_manifest_id,
        "artifact_schema" => IR.CLOSURE_MANIFEST_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => length(terminal_raw),
        "sha256" => _sha256(terminal_raw),
    )
    body["current_terminal_manifest"] == terminal_reference ||
        _reject("package terminal reference differs from archive root")
    terminal_references = Dict(
        String(reference["artifact_id"]) => reference
        for reference in terminal_manifest["body"]["artifact_index"])
    for field in ("selected_scalar_assembly", "selected_a1_assembly")
        reference = body[field]
        get(terminal_references, String(reference["artifact_id"]), nothing) ==
                reference ||
            _reject("terminal archive omitted the exact " * field)
    end
    length(terminal_manifest["body"]["roots"]) == 1 ||
        _reject("current terminal archive changed its one-root boundary")
    terminal_root_id = only(terminal_manifest["body"]["roots"])
    body["current_terminal_root"] == terminal_references[terminal_root_id] ||
        _reject("package names another current terminal root")
    body["fresh_checkpoint"] == _checkpoint_reference(checkpoint) &&
        body["fresh_campaign_manifest"] == _manifest_reference(campaign) &&
        body["selected_scalar_manifest"] ==
            _manifest_reference(selected_scalar) &&
        body["selected_a1_manifest"] == _manifest_reference(selected_a1) &&
        body["current_terminal_artifact_count"] ==
            terminal_result.layer_artifact_count &&
        body["current_terminal_typed_occurrence_count"] ==
            terminal_result.layer_occurrence_count ||
        _reject("package accounting differs from independently replayed roots")

    receipt_body = Dict{String,Any}(
        "activation" => "scientific-milestone-candidate",
        "authority" => RECEIPT_AUTHORITY,
        "package_id" => String(package_id),
        "checkpoint_id" => checkpoint_id,
        "fresh_campaign_manifest_id" => campaign.manifest_id,
        "current_terminal_manifest_id" => terminal_manifest_id,
        "fresh_profile_count" => length(campaign.registry["body"]["profiles"]),
        "current_terminal_profile_count" => terminal_result.layer_profile_count,
        "fresh_root_count" => length(campaign.root_ids),
        "fresh_artifact_count" => length(campaign.references),
        "fresh_typed_occurrence_count" =>
            length(campaign.manifest["body"]["dependency_occurrences"]),
        "current_terminal_artifact_count" =>
            terminal_result.layer_artifact_count,
        "current_terminal_typed_occurrence_count" =>
            terminal_result.layer_occurrence_count,
        "returned_f_presentation_count" => length(fusion_ids),
        "returned_scalar_fr_presentation_count" => length(braided_ids),
        "a1_presentation_count" => 1,
        "fixed30_campaign_archive_independently_replayed" => true,
        "selected_subclosures_independently_replayed" => true,
        "all_two_returned_f_presentations_independently_verified" => true,
        "all_four_returned_scalar_fr_presentations_independently_verified" => true,
        "a1_presentation_independently_verified" => true,
        "complete_returned_sibling_closure_replayed" => true,
        "selected_routes_exactly_joined_to_current_terminal" => true,
        "complete_current_85_profile_terminal_replayed" => true,
        "category_algebra_recomputed_for_every_returned_presentation" => true,
        "rank2_complete_gauge_character_action_independently_reconstructed" => true,
        "returned_batch_equivalence_partition_independently_established" => true,
        "package_independent_replay_complete" => true,
        "unique_scalar_a1_intersection_independently_established" => true,
        "historical_transport_set_equality_independently_replayed" => false,
        "c8_solution_family_coverage" => false,
        "global_joint_fr_quotient" => false,
        "all_fresh_siblings_downstream_processed" => false,
        "complete_execution_influence_closure" => false,
        "exact_source_byte_closure" => false,
        "empty_state_genesis_complete" => false,
        "fresh_end_to_end_milestone_complete" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "release_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "external_union_authority" => false,
        "genesis_authority" => false,
    )
    Dict{String,Any}(
        "schema" => RECEIPT_SCHEMA,
        "receipt_id" => _id(RECEIPT_PREFIX, RECEIPT_TAG, receipt_body),
        "body" => receipt_body,
    )
end

"""Publish one exact replay receipt without following or replacing a path."""
function _write_receipt_exclusive(path::AbstractString, raw::Vector{UInt8})
    isempty(path) && _reject("receipt output path is empty")
    absolute = abspath(path)
    directory = IR._assert_real_directory(
        dirname(absolute), "receipt output directory")
    output = joinpath(directory, basename(absolute))
    output == absolute || _reject("receipt output path is not normalized")
    io = try
        Base.Filesystem.open(
            output,
            Base.JL_O_CREAT | Base.JL_O_EXCL | Base.JL_O_WRONLY |
                Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        _reject(
            "receipt output could not be created exclusively: " *
            sprint(showerror, error))
    end
    try
        isfile(io) || _reject("receipt output is not a regular file")
        write(io, raw) == length(raw) ||
            _reject("receipt output write was incomplete")
        flush(io)
    finally
        close(io)
    end
    IR._read_regular_file(output, "published replay receipt") == raw ||
        _reject("published replay receipt changed exact bytes")
    output
end

function main(arguments=ARGS)
    length(arguments) == 3 || _reject(
        "usage: scalar_a1_fresh_current_milestone_independent_replay.jl " *
        "ARCHIVE_DIRECTORY PACKAGE_ID OUTPUT")
    receipt = replay(arguments[1], arguments[2])
    raw = IR.canonical_stream_bytes(receipt)
    _write_receipt_exclusive(arguments[3], raw)
    body = receipt["body"]
    println(
        "scalar_a1_fresh_current_milestone_independent_replay: " *
        receipt["receipt_id"] * " fresh_artifacts=" *
        string(body["fresh_artifact_count"]) * " terminal_artifacts=" *
        string(body["current_terminal_artifact_count"]))
    receipt
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end

end # module ScalarA1FreshCurrentMilestoneIndependentReplay
