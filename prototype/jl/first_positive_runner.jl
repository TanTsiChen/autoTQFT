#!/usr/bin/env julia
# Candidate-scoped first-positive solver route.
#
# This runner is deliberately separate from ring_runner.jl.  It never emits a
# ring_result, EMPTY/NOCAT result, coverage certificate, equivalence quotient,
# novelty decision, or product record.  A positive appears only after one
# complete exact spec passes the same Verify.jl method named by the requested
# profile.  Every other path is UNRESOLVED.
#
# Scientific limitation recorded in every positive artifact: the current
# Solve.solve_pentagon / solve_hexagon APIs materialize their current exact
# solution lists before returning.  This runner exposes only the first member
# that passes the exact verifier and stops downstream work; it makes no
# solution-family exhaustion claim and does not pretend the underlying solver
# is streaming.

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Solve
using .ExactRuntimeProbe
import JSON
import SHA

const RESULT_SCHEMA = "first-positive-result@v1"
const AUTHORITY =
    "exact_local_positive_solver_result_no_admission_no_writer"
const RESULT_FILE = "first_positive_result.json"
const POSITIVE_SPEC_FILE = "verified_positive_spec.json"
const SOLVER_REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
const SOLVER_BUNDLE_SCHEMA =
    "scientific-solver-proposal-bundle@v1-candidate"
const SOLVER_REQUEST_FILE = "scientific_solver_request.json"
const SOLVER_BUNDLE_FILE = "scientific_solver_proposal_bundle.json"
const SOLVER_PROPOSAL_DIRECTORY = "solver_proposals"
const SOLVER_PROPOSAL_ARTIFACT_SCHEMA =
    "complete-exact-scalar-presentation@v1"
const CLAIM_LIMITS = Dict{String,Any}(
    "negative_or_nonexistence_claim" => "FORBIDDEN",
    "solution_family_exhaustion" => "NOT_CLAIMED",
    "global_equivalence_quotient_exhaustion" => "NOT_CLAIMED",
    "coverage_manifest_exhaustion" => "NOT_CLAIMED",
    "candidate_distinctness_or_novelty" => "NOT_CLAIMED",
    "product_ingest" => "FORBIDDEN",
    "product_writer" => "FORBIDDEN")
const FRESH_REPLAY = Dict{String,Any}(
    "requirement" => "REQUIRED_BEFORE_ADMISSION",
    "required_artifact_schema" => "first-positive-replay@v1",
    "carried_by_this_result" => false)

sha256hex(raw::Vector{UInt8}) = bytes2hex(SHA.sha256(raw))
sha256hex(path::String) = sha256hex(read(path))

function execution_contract_id(schema, prefix, body)
    raw = Vector{UInt8}(codeunits(Solve._cjson(Any[
        "autotqft-scientific-execution-contract@v1",
        schema,
        body])))
    prefix * sha256hex(raw)
end

function validate_solver_request(request)
    request isa AbstractDict ||
        error("scientific solver request is absent")
    Set(keys(request)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "request_id",
        "body"]) || error("scientific solver request fields changed")
    request["schema"] == SOLVER_REQUEST_SCHEMA ||
        error("unsupported scientific solver request")
    request["canonicalizer"] == "autotqft-exact-json@v1" ||
        error("scientific solver request canonicalizer changed")
    request["digest_algorithm"] == "sha256" ||
        error("scientific solver request digest changed")
    body = request["body"]
    request["request_id"] == execution_contract_id(
        SOLVER_REQUEST_SCHEMA, "solver-request-sha256-", body) ||
        error("scientific solver request identity is stale")
    body["authority"] ==
        "untrusted_solver_request_no_verdict_no_identity_no_admission_no_writer" ||
        error("scientific solver request authority changed")
    for field in (
            "verdict_authority", "category_identity_authority",
            "admission_authority", "writer_authority", "product_authority")
        body[field] === false ||
            error("scientific solver request acquired $field")
    end
    body["output_retention"] ==
        "all_materialized_complete_presentations_accounted" ||
        error("scientific solver request weakened output retention")
    body["source_mode"] == "source_blind_discovery" ||
        error("first-positive solver request is not source-blind")
    request
end

function artifact_reference(artifact_id, artifact_schema, raw)
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" => artifact_id,
        "artifact_schema" => artifact_schema,
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => sha256hex(raw))
end

function new_materialization_tracker(solver_request)
    Dict{String,Any}(
        "solver_request" => solver_request,
        "invoked" => false,
        "raw_engine_candidates_seen" => 0,
        "complete_presentations_materialized" => 0,
        "proposals" => Dict{String,Any}())
end

function proposal_bundle(tracker, execution_outcome)
    request = tracker["solver_request"]
    request === nothing &&
        error("materialization tracker has no scientific solver request")
    request_raw = Vector{UInt8}(codeunits(Solve._cjson(request)))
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
    materialized = Int(
        tracker["complete_presentations_materialized"])
    distinct = length(proposals)
    body = Dict{String,Any}(
        "authority" =>
            "untrusted_solver_proposals_no_verdict_no_identity_no_admission_no_writer",
        "request_reference" => artifact_reference(
            request["request_id"], request["schema"], request_raw),
        "query_kind" => request["body"]["query_kind"],
        "source_mode" => request["body"]["source_mode"],
        "execution_outcome" => execution_outcome,
        "proposals" => proposals,
        "certificate_candidates" => Any[],
        "resume_frontiers" => Any[],
        "materialization_accounting" => Dict{String,Any}(
            "raw_engine_candidates_seen" => Int(
                tracker["raw_engine_candidates_seen"]),
            "complete_presentations_materialized" => materialized,
            "distinct_complete_presentations" => distinct,
            "byte_duplicate_materializations" =>
                materialized - distinct,
            "emitted_distinct_proposals" => distinct,
            "all_materialized_complete_presentations_accounted" => true,
            # The first-positive adapter accounts every complete table
            # returned at its boundary. It does not claim a disposition of
            # internal CAS points that never became complete presentations.
            "all_raw_candidate_dispositions_accounted" => false),
        "scientific_verdict" => "NONE",
        "search_exhaustion_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" => SOLVER_BUNDLE_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "bundle_id" => execution_contract_id(
            SOLVER_BUNDLE_SCHEMA,
            "solver-proposal-bundle-sha256-", body),
        "body" => body)
end

function write_proposal_bundle!(tracker, outdir, execution_outcome)
    tracker["invoked"] || return
    document = proposal_bundle(tracker, execution_outcome)
    path = joinpath(outdir, SOLVER_BUNDLE_FILE)
    temporary = path * ".tmp"
    open(temporary, "w") do io
        write(io, Solve._cjson(document))
    end
    mv(temporary, path; force = true)
end

function mark_solver_invoked!(tracker, outdir)
    tracker["solver_request"] === nothing &&
        error("solver invocation lacks a scientific solver request")
    tracker["invoked"] = true
    write_proposal_bundle!(tracker, outdir, "RESOURCE_STOPPED")
end

function require_solver_query(tracker, query_kind)
    request = tracker["solver_request"]
    request === nothing && error("solver query is absent")
    request["body"]["query_kind"] == query_kind ||
        error("scientific solver query differs from the executed route")
end

function retain_materialized_batch!(tracker, outdir, rows)
    tracker["invoked"] ||
        error("complete proposal materialized before solver invocation")
    proposal_directory = joinpath(outdir, SOLVER_PROPOSAL_DIRECTORY)
    mkpath(proposal_directory)
    for row in rows
        origin_id = String(row.origin_id)
        raw = read(String(row.path))
        digest = sha256hex(raw)
        artifact_id = "first-positive-proposal-sha256-" * digest
        target = joinpath(proposal_directory, artifact_id * ".json")
        if haskey(tracker["proposals"], artifact_id)
            read(target) == raw ||
                error("proposal digest collision has unequal exact bytes")
            push!(tracker["proposals"][artifact_id]["origin_ids"], origin_id)
        else
            ispath(target) &&
                error("untracked first-positive proposal file already exists")
            cp(String(row.path), target; force = false)
            tracker["proposals"][artifact_id] = Dict{String,Any}(
                "reference" => artifact_reference(
                    artifact_id, SOLVER_PROPOSAL_ARTIFACT_SCHEMA, raw),
                "origin_ids" => Any[origin_id])
        end
    end
    tracker["raw_engine_candidates_seen"] = Int(
        tracker["raw_engine_candidates_seen"]) + length(rows)
    tracker["complete_presentations_materialized"] = Int(
        tracker["complete_presentations_materialized"]) + length(rows)
    write_proposal_bundle!(tracker, outdir, "RESOURCE_STOPPED")
end

function result_id(body)
    raw = Vector{UInt8}(codeunits(
        "autoTQFT\0first-positive-result@v1\0" *
        Solve._cjson(body)))
    "first-positive-result-sha256:" * sha256hex(raw)
end

function verifier_method(presentation, profile)
    presentation == "scalar@v1" &&
        profile == "fusion_category" &&
        return "Verify.verify_fusion_category"
    presentation == "scalar@v1" &&
        profile == "braided_fusion_category" &&
        return "Verify.verify_braided"
    presentation == "multiplicity@v2" &&
        profile == "fusion_category" &&
        return "Verify.verify_fusion_category_v2"
    presentation == "multiplicity@v2" &&
        profile == "braided_fusion_category" &&
        return "Verify.verify_braided_v2"
    nothing
end

function verify_profile(path, presentation, profile)
    presentation == "scalar@v1" &&
        profile == "fusion_category" &&
        return Solve.Verify.verify_fusion_category(path)
    presentation == "scalar@v1" &&
        profile == "braided_fusion_category" &&
        return Solve.Verify.verify_braided(path)
    presentation == "multiplicity@v2" &&
        profile == "fusion_category" &&
        return Solve.Verify.verify_fusion_category_v2(path)
    presentation == "multiplicity@v2" &&
        profile == "braided_fusion_category" &&
        return Solve.Verify.verify_braided_v2(path)
    (:UNSUPPORTED, "no released exact verifier for requested profile")
end

function result_document(prefix, execution, runtime_attestation)
    body = deepcopy(prefix)
    body["runtime_attestation"] = deepcopy(runtime_attestation)
    body["execution"] = execution
    body["claim_limits"] = deepcopy(CLAIM_LIMITS)
    body["fresh_replay"] = deepcopy(FRESH_REPLAY)
    Dict{String,Any}(
        "schema" => RESULT_SCHEMA,
        "result_id" => result_id(body),
        "body" => body)
end

function emit_result(outdir, document)
    path = joinpath(outdir, RESULT_FILE)
    ispath(path) && error("first-positive result already exists")
    open(path, "w") do io
        write(io, Solve._cjson(document))
    end
    document
end

function unresolved(prefix, route, reason, runtime_attestation)
    result_document(prefix, Dict{String,Any}(
        "outcome" => "UNRESOLVED",
        "route" => route,
        "reason" => reason), runtime_attestation)
end

function positive(
        prefix, outdir, source_spec, route, verdict,
        runtime_attestation)
    target = joinpath(outdir, POSITIVE_SPEC_FILE)
    ispath(target) && error("positive output spec already exists")
    cp(source_spec, target; force = false)
    raw = read(target)
    request = prefix["request"]
    presentation = String(request["presentation_profile"])
    profile = String(request["blocking_profile"])
    method = verifier_method(presentation, profile)
    method === nothing && error("positive route lacks an exact verifier")
    result_document(prefix, Dict{String,Any}(
        "outcome" => "VERIFIED_POSITIVE",
        "route" => route,
        "output_spec" => Dict{String,Any}(
            "file" => POSITIVE_SPEC_FILE,
            "schema" => "spec@v3",
            "indexing" => presentation,
            "file_sha256" => sha256hex(raw),
            "byte_length" => length(raw)),
        "verifier" => Dict{String,Any}(
            "implementation" => method,
            "profile" => profile,
            "outcome" => "PROVED",
            "detail" => String(verdict[2])),
        "solver_list_semantics" =>
            "first_exposed_verified_witness_only_no_exhaustion_inference"),
        runtime_attestation)
end

function validate_request(specpath, requestpath)
    request = JSON.parsefile(requestpath)
    Set(keys(request)) ==
        Set([
            "schema", "body_prefix", "runtime_attestation",
            "solver_request"]) ||
        error("first-positive request fields changed")
    request["schema"] == "first-positive-run-request@v1" ||
        error("unsupported first-positive request")
    prefix = request["body_prefix"]
    runtime_attestation = request["runtime_attestation"]
    runtime_attestation isa AbstractDict ||
        error("first-positive runtime attestation is absent")
    runtime_attestation["schema"] ==
        "exact-runtime-attestation@v1" ||
        error("unsupported first-positive runtime attestation")
    runtime_attestation["observation_context"] ==
        "first_positive_solver_process" ||
        error("first-positive runtime context changed")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        runtime_attestation["body"][key] == observed[key] ||
            error("first-positive runtime observation changed at $key")
    end
    prefix["authority"] == AUTHORITY ||
        error("first-positive request authority changed")
    input = prefix["input_spec"]
    input isa AbstractDict ||
        error("first-positive runner requires an exact spec")
    raw = read(specpath)
    input["schema"] == "spec@v3" ||
        error("first-positive runner requires spec@v3")
    input["file_sha256"] == sha256hex(raw) ||
        error("first-positive input digest is stale")
    Int(input["byte_length"]) == length(raw) ||
        error("first-positive input length is stale")
    prefix["candidate"]["payload_file_sha256"] == sha256hex(raw) ||
        error("candidate payload digest is stale")
    prefix["candidate"]["payload_byte_length"] == length(raw) ||
        error("candidate payload length is stale")
    document = Solve.Verify.load_spec_document(specpath)
    String(document["schema"]) == "spec@v3" ||
        error("first-positive exact input is not spec@v3")
    presentation = String(prefix["request"]["presentation_profile"])
    String(document["indexing"]) == presentation ||
        error("first-positive presentation profile is stale")
    String(input["indexing"]) == presentation ||
        error("first-positive input binding indexing is stale")
    solver_request = request["solver_request"]
    solver_request === nothing || validate_solver_request(solver_request)
    prefix, document, runtime_attestation, solver_request
end

function main(specpath, requestpath, outdir)
    mkpath(outdir)
    prefix, document, runtime_attestation, solver_request =
        validate_request(specpath, requestpath)
    tracker = new_materialization_tracker(solver_request)
    function finish(document)
        write_proposal_bundle!(tracker, outdir, "COMPLETED")
        emit_result(outdir, document)
    end
    request = prefix["request"]
    presentation = String(request["presentation_profile"])
    profile = String(request["blocking_profile"])
    verifier_method(presentation, profile) === nothing &&
        return finish(
            unresolved(
                prefix, "not_attempted",
                "BLOCKING_PROFILE_HAS_NO_RELEASED_POSITIVE_ROUTE",
                runtime_attestation))

    # A complete supplied presentation is the cheapest scientifically exact
    # route.  Extra data outside the blocking profile remain byte-bound but do
    # not silently raise that profile.
    direct = try
        verify_profile(specpath, presentation, profile)
    catch
        nothing
    end
    if direct !== nothing && direct[1] == :PROVED
        return finish(
            positive(
                prefix, outdir, specpath,
                "supplied_exact_presentation", direct,
                runtime_attestation))
    end

    # A claimed exact presentation asserts coordinate closure for the selected
    # blocking profile.  It is one proposition: verify these exact bytes.
    # Completing or replacing them would create a different candidate under
    # the original envelope identity.  Only partial_exact_constraints may
    # enter a solver route below.
    payload_kind = String(prefix["candidate"]["payload_kind"])
    if payload_kind == "claimed_exact_presentation"
        return finish(
            unresolved(
                prefix, "not_attempted",
                "CLAIMED_EXACT_PRESENTATION_DID_NOT_VERIFY",
                runtime_attestation))
    end
    payload_kind == "partial_exact_constraints" ||
        error("solver completion requires partial exact constraints")

    # There is a complete local matrix verifier but no general matrix solver.
    # A supplied exact matrix presentation can succeed above; a partial one
    # stays unresolved and gains no negative or quotient meaning.
    if presentation == "multiplicity@v2"
        return finish(
            unresolved(
                prefix, "not_attempted",
                "MATRIX_SOLVER_NOT_IMPLEMENTED_FOR_PARTIAL_PRESENTATION",
                runtime_attestation))
    end

    loaded = try
        Solve.Verify.load_spec(specpath)
    catch
        nothing
    end
    loaded === nothing &&
        return finish(
            unresolved(
                prefix, "not_attempted",
                "NO_EXACT_VERIFIED_POSITIVE",
                runtime_attestation))
    labels, unit, Nd, supplied_f, supplied_r = loaded
    ring = String(document["ring"])

    if profile == "braided_fusion_category" && !isempty(supplied_r)
        # A supplied R table is an exact candidate constraint, never a hint.
        # The failed direct check above means that exact presentation was not
        # proved.  Replacing it with another solver-produced R would change the
        # candidate proposition and is therefore forbidden.
        return finish(
            unresolved(
                prefix, "not_attempted",
                "SUPPLIED_EXACT_CONSTRAINTS_DID_NOT_VERIFY",
                runtime_attestation))
    end

    function braid_candidate(ft, f_index, route, workdir)
        mark_solver_invoked!(tracker, outdir)
        hs = try
            Solve.solve_hexagon(labels, unit, Nd, ft)
        catch
            nothing
        end
        hs isa AbstractVector || return nothing
        candidates = String[]
        materialized = Any[]
        for (r_index, rt) in enumerate(hs)
            candidate = joinpath(
                workdir,
                "braided_$(f_index)_$(r_index).json")
            Solve.emit_spec(
                labels, unit, Nd, ft, candidate;
                rtab = rt, ring = ring,
                cat = "$(f_index)_R$(r_index)")
            push!(candidates, candidate)
            push!(materialized, (
                origin_id =
                    "$(route)-f$(f_index)-r$(r_index)",
                path = candidate))
        end
        retain_materialized_batch!(
            tracker, outdir, materialized)
        for candidate in candidates
            verdict = try
                Solve.Verify.verify_braided(candidate)
            catch
                nothing
            end
            verdict !== nothing && verdict[1] == :PROVED &&
                return positive(
                    prefix, outdir, candidate, route, verdict,
                    runtime_attestation)
        end
        nothing
    end

    # A complete supplied F table with missing R data is a real braided search
    # input.  It becomes positive only after one exact R table passes both
    # hexagons.  Partial or inconsistent F data are not silently discarded.
    if !isempty(supplied_f)
        profile == "braided_fusion_category" ||
            return finish(
                unresolved(
                    prefix, "not_attempted",
                    "PARTIAL_SCALAR_CONSTRAINT_SOLVER_NOT_IMPLEMENTED",
                    runtime_attestation))
        fusion_verdict = try
            Solve.Verify.verify_fusion_category(specpath)
        catch
            nothing
        end
        (fusion_verdict !== nothing && fusion_verdict[1] == :PROVED) ||
            return finish(
                unresolved(
                    prefix, "not_attempted",
                    "PARTIAL_SCALAR_CONSTRAINT_SOLVER_NOT_IMPLEMENTED",
                    runtime_attestation))
        require_solver_query(tracker, "complete_partial_presentation")
        document = mktempdir() do workdir
            braid_candidate(
                supplied_f, 1,
                "scalar_hexagon_first_verified", workdir)
        end
        document === nothing &&
            return finish(
                unresolved(
                    prefix, "scalar_hexagon_first_verified",
                    "NO_EXACT_VERIFIED_POSITIVE",
                    runtime_attestation))
        return finish(document)
    end
    profile == "braided_fusion_category" && !isempty(supplied_r) &&
        return finish(
            unresolved(
                prefix, "not_attempted",
                "PARTIAL_SCALAR_CONSTRAINT_SOLVER_NOT_IMPLEMENTED",
                runtime_attestation))

    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0

    function inspect_tables(tables, atlas_route)
        mktempdir() do workdir
            candidates = String[]
            materialized = Any[]
            for (f_index, ft) in enumerate(tables)
                candidate = joinpath(workdir, "fusion_$(f_index).json")
                Solve.emit_spec(
                    labels, unit, Nd, ft, candidate;
                    rtab = supplied_r,
                    ring = ring,
                    cat = atlas_route ? "atlas_$(f_index)" : "$(f_index)")
                push!(candidates, candidate)
                push!(materialized, (
                    origin_id = atlas_route ?
                        "full-ideal-f$(f_index)" :
                        "main-slice-f$(f_index)",
                    path = candidate))
            end
            retain_materialized_batch!(
                tracker, outdir, materialized)
            for (f_index, ft) in enumerate(tables)
                candidate = candidates[f_index]
                fusion_verdict = try
                    Solve.Verify.verify_fusion_category(candidate)
                catch
                    nothing
                end
                fusion_verdict !== nothing &&
                    fusion_verdict[1] == :PROVED || continue
                if profile == "fusion_category"
                    return positive(
                        prefix, outdir, candidate,
                        atlas_route ?
                            "scalar_full_ideal_first_verified" :
                            "scalar_pentagon_first_verified",
                        fusion_verdict,
                        runtime_attestation)
                end
                braided = braid_candidate(
                    ft, f_index,
                    atlas_route ?
                        "scalar_full_ideal_hexagon_first_verified" :
                        "scalar_hexagon_first_verified",
                    workdir)
                braided === nothing || return braided
            end
            nothing
        end
    end

    # The exact solver may materialize more than one table. Account the whole
    # returned batch before selecting the first exact-verifier positive.
    require_solver_query(tracker, "find_one_presentation")
    mark_solver_invoked!(tracker, outdir)
    outcome = try
        Solve.solve_pentagon(labels, unit, Nc)
    catch
        nothing
    end
    if outcome isa Solve.PentagonSolved
        found = inspect_tables(outcome.solutions, false)
        found === nothing || return finish(found)
    end

    # A main-slice miss is not a negative result.  Use the already-existing
    # complete full-ideal chart machinery as a proposal fallback, but retain
    # none of its leaf counts, cover metadata, or completeness authority in
    # this result.  Only a separately exact-verified presentation may escape.
    atlas = try
        mktempdir() do atlasdir
            Solve.enumerate_full_ideal_child_atlas(
                labels, unit, Nc, atlasdir)
        end
    catch
        nothing
    end
    if atlas isa Solve.FullIdealAtlasSolved
        found = inspect_tables(atlas.solutions, true)
        found === nothing || return finish(found)
    end
    finish(
        unresolved(
            prefix, "scalar_full_ideal_first_verified",
            "NO_EXACT_VERIFIED_POSITIVE",
            runtime_attestation))
end

length(ARGS) == 3 ||
    error(
        "usage: first_positive_runner.jl " *
        "<input-spec.json> <run-request.json> <out-dir>")
main(ARGS[1], ARGS[2], ARGS[3])
