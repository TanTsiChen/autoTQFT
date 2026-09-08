module SolverVerifierContract

"""Candidate-only ADR 0039 proposal accounting for Julia solver adapters.

This module records requests, materialized complete presentations, and
untrusted certificate candidates.  It grants no verifier verdict, category
identity, admission, writer, product, coverage, or emptiness authority.
"""

using ..Solve
import JSON
import SHA

export load_request, new_tracker, mark_invoked!, retain_batch!,
       retain_certificate_candidate!, retain_certificate_document!,
       finish!, request_query

const REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
const BUNDLE_SCHEMA =
    "scientific-solver-proposal-bundle@v1-candidate"
const REQUEST_AUTHORITY =
    "untrusted_solver_request_no_verdict_no_identity_no_admission_no_writer"
const BUNDLE_AUTHORITY =
    "untrusted_solver_proposals_no_verdict_no_identity_no_admission_no_writer"

sha256hex(raw::Vector{UInt8}) = bytes2hex(SHA.sha256(raw))

function contract_id(schema, prefix, body)
    raw = Vector{UInt8}(codeunits(Solve.canonical_json(Any[
        "autotqft-scientific-execution-contract@v1",
        schema,
        body])))
    prefix * sha256hex(raw)
end

function artifact_reference(
        artifact_id, artifact_schema, raw::Vector{UInt8})
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" => artifact_id,
        "artifact_schema" => artifact_schema,
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => sha256hex(raw))
end

"""Load canonical request bytes and enforce the adapter's exact query."""
function load_request(path, expected_query, expected_source_mode)
    raw = read(path)
    # ``String(::Vector{UInt8})`` may take ownership of and empty the vector;
    # preserve the exact request bytes for the canonical-byte comparison.
    request = JSON.parse(String(copy(raw)))
    raw == Vector{UInt8}(codeunits(Solve.canonical_json(request))) ||
        error("scientific solver request bytes are not canonical")
    Set(keys(request)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "request_id",
        "body"]) || error("scientific solver request fields changed")
    request["schema"] == REQUEST_SCHEMA ||
        error("unsupported scientific solver request")
    request["canonicalizer"] == "autotqft-exact-json@v1" ||
        error("scientific solver request canonicalizer changed")
    request["digest_algorithm"] == "sha256" ||
        error("scientific solver request digest changed")
    body = request["body"]
    request["request_id"] == contract_id(
        REQUEST_SCHEMA, "solver-request-sha256-", body) ||
        error("scientific solver request identity is stale")
    body["authority"] == REQUEST_AUTHORITY ||
        error("scientific solver request authority changed")
    body["query_kind"] == expected_query ||
        error("scientific solver query differs from the executed route")
    body["source_mode"] == expected_source_mode ||
        error("scientific solver request source mode changed")
    body["output_retention"] ==
        "all_materialized_complete_presentations_accounted" ||
        error("scientific solver request weakened output retention")
    body["operational_controls"]["scientific_scope_effect"] == "none" ||
        error("operational controls changed the scientific scope")
    for field in (
            "verdict_authority", "category_identity_authority",
            "admission_authority", "writer_authority", "product_authority")
        body[field] === false ||
            error("scientific solver request acquired $field")
    end
    request
end

request_query(tracker) = tracker["request"]["body"]["query_kind"]

function new_tracker(
        request, bundle_path, proposal_directory, certificate_directory,
        proposal_artifact_prefix)
    Dict{String,Any}(
        "request" => request,
        "bundle_path" => bundle_path,
        "proposal_directory" => proposal_directory,
        "certificate_directory" => certificate_directory,
        "proposal_artifact_prefix" => proposal_artifact_prefix,
        "invoked" => false,
        "finished" => false,
        "raw_engine_candidates_seen" => 0,
        "complete_presentations_materialized" => 0,
        "all_raw_candidate_dispositions_accounted" => false,
        "proposals" => Dict{String,Any}(),
        "certificate_candidates" => Dict{String,Any}())
end

function proposal_bundle(tracker, execution_outcome)
    request = tracker["request"]
    request_raw = Vector{UInt8}(codeunits(Solve.canonical_json(request)))
    proposals = Any[]
    for artifact_id in sort!(collect(keys(tracker["proposals"])))
        row = tracker["proposals"][artifact_id]
        push!(proposals, Dict{String,Any}(
            "proposal_artifact" => row["reference"],
            "origin_ids" => sort!(unique(String.(row["origin_ids"]))),
            "coordinate_closure" =>
                "solver_asserted_complete_unverified",
            "verification_state" => "NOT_YET_VERIFIED",
            "source_mode" => request["body"]["source_mode"]))
    end
    certificate_candidates = Any[
        tracker["certificate_candidates"][key]
        for key in sort!(collect(keys(tracker["certificate_candidates"])))
    ]
    materialized = Int(tracker[
        "complete_presentations_materialized"])
    distinct = length(proposals)
    body = Dict{String,Any}(
        "authority" => BUNDLE_AUTHORITY,
        "request_reference" => artifact_reference(
            request["request_id"], request["schema"], request_raw),
        "query_kind" => request["body"]["query_kind"],
        "source_mode" => request["body"]["source_mode"],
        "execution_outcome" => execution_outcome,
        "proposals" => proposals,
        "certificate_candidates" => certificate_candidates,
        "resume_frontiers" => Any[],
        "materialization_accounting" => Dict{String,Any}(
            "raw_engine_candidates_seen" => Int(
                tracker["raw_engine_candidates_seen"]),
            "complete_presentations_materialized" => materialized,
            "distinct_complete_presentations" => distinct,
            "byte_duplicate_materializations" => materialized - distinct,
            "emitted_distinct_proposals" => distinct,
            "all_materialized_complete_presentations_accounted" => true,
            "all_raw_candidate_dispositions_accounted" => Bool(
                tracker["all_raw_candidate_dispositions_accounted"])),
        "scientific_verdict" => "NONE",
        "search_exhaustion_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" => BUNDLE_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "bundle_id" => contract_id(
            BUNDLE_SCHEMA, "solver-proposal-bundle-sha256-", body),
        "body" => body)
end

function write_bundle!(tracker, execution_outcome)
    tracker["invoked"] || return
    document = proposal_bundle(tracker, execution_outcome)
    path = String(tracker["bundle_path"])
    temporary = path * ".tmp"
    open(temporary, "w") do io
        write(io, Solve.canonical_json(document))
    end
    mv(temporary, path; force = true)
end

"""Create a durable non-verdict bundle before entering solver work."""
function mark_invoked!(tracker)
    tracker["invoked"] &&
        error("scientific solver tracker was invoked twice")
    tracker["invoked"] = true
    write_bundle!(tracker, "RESOURCE_STOPPED")
end

"""Account an entire complete-presentation batch before any sibling check."""
function retain_batch!(tracker, rows; artifact_schema)
    tracker["invoked"] ||
        error("complete proposal materialized before solver invocation")
    tracker["finished"] &&
        error("complete proposal materialized after solver completion")
    proposal_directory = String(tracker["proposal_directory"])
    mkpath(proposal_directory)
    for row in rows
        origin_id = String(row.origin_id)
        raw = read(String(row.path))
        digest = sha256hex(raw)
        artifact_id = String(tracker["proposal_artifact_prefix"]) * digest
        target = joinpath(proposal_directory, artifact_id * ".json")
        if haskey(tracker["proposals"], artifact_id)
            read(target) == raw ||
                error("proposal digest collision has unequal exact bytes")
            push!(tracker["proposals"][artifact_id]["origin_ids"], origin_id)
        else
            ispath(target) &&
                error("untracked solver proposal file already exists")
            cp(String(row.path), target; force = false)
            tracker["proposals"][artifact_id] = Dict{String,Any}(
                "reference" => artifact_reference(
                    artifact_id, artifact_schema, raw),
                "origin_ids" => Any[origin_id])
        end
    end
    tracker["raw_engine_candidates_seen"] = Int(
        tracker["raw_engine_candidates_seen"]) + length(rows)
    tracker["complete_presentations_materialized"] = Int(
        tracker["complete_presentations_materialized"]) + length(rows)
    write_bundle!(tracker, "RESOURCE_STOPPED")
end

"""Retain an untrusted proof candidate; this never creates a verdict."""
function retain_certificate_candidate!(
        tracker, source_path; certificate_kind, artifact_schema,
        artifact_prefix, all_raw_candidate_dispositions_accounted = false)
    tracker["invoked"] ||
        error("certificate candidate materialized before solver invocation")
    tracker["finished"] &&
        error("certificate candidate materialized after solver completion")
    raw = read(source_path)
    digest = sha256hex(raw)
    artifact_id = artifact_prefix * digest
    directory = String(tracker["certificate_directory"])
    mkpath(directory)
    target = joinpath(directory, artifact_id * ".json")
    if ispath(target)
        read(target) == raw ||
            error("certificate digest collision has unequal exact bytes")
    else
        cp(source_path, target; force = false)
    end
    key = certificate_kind * "/" * artifact_id
    haskey(tracker["certificate_candidates"], key) &&
        error("certificate candidate was assigned twice")
    tracker["certificate_candidates"][key] = Dict{String,Any}(
        "certificate_kind" => certificate_kind,
        "artifact" => artifact_reference(
            artifact_id, artifact_schema, raw),
        "scientific_authority" => false)
    tracker["all_raw_candidate_dispositions_accounted"] = Bool(
        all_raw_candidate_dispositions_accounted)
    write_bundle!(tracker, "RESOURCE_STOPPED")
end

"""Canonicalize and retain an in-memory untrusted certificate document."""
function retain_certificate_document!(
        tracker, document; certificate_kind, artifact_schema,
        artifact_prefix, all_raw_candidate_dispositions_accounted = false)
    tracker["invoked"] ||
        error("certificate candidate materialized before solver invocation")
    tracker["finished"] &&
        error("certificate candidate materialized after solver completion")
    raw = Vector{UInt8}(codeunits(Solve.canonical_json(document)))
    digest = sha256hex(raw)
    artifact_id = artifact_prefix * digest
    directory = String(tracker["certificate_directory"])
    mkpath(directory)
    target = joinpath(directory, artifact_id * ".json")
    if ispath(target)
        read(target) == raw ||
            error("certificate digest collision has unequal exact bytes")
    else
        open(target, "w") do io
            write(io, raw)
        end
    end
    key = certificate_kind * "/" * artifact_id
    haskey(tracker["certificate_candidates"], key) &&
        error("certificate candidate was assigned twice")
    tracker["certificate_candidates"][key] = Dict{String,Any}(
        "certificate_kind" => certificate_kind,
        "artifact" => artifact_reference(
            artifact_id, artifact_schema, raw),
        "scientific_authority" => false)
    tracker["all_raw_candidate_dispositions_accounted"] = Bool(
        all_raw_candidate_dispositions_accounted)
    write_bundle!(tracker, "RESOURCE_STOPPED")
end

function finish!(tracker; execution_outcome = "COMPLETED")
    tracker["invoked"] || return
    tracker["finished"] && return
    write_bundle!(tracker, execution_outcome)
    tracker["finished"] = true
end

end
