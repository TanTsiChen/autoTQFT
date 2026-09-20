#!/usr/bin/env julia

"""Proposal-only scalar category-coordinate solver for F or R children.

Finite-domain modes select main-slice/empty-strata or full-ideal atlas evidence.
Every materialized F table is returned, independently of certificate success.
Neither a payload nor witness files carry C8 authority; actual positive object
receipts and independent coverage replay are still required.
"""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON
using SHA

const OUTPUT_SCHEMA = "scientific-scalar-category-proposal-output@v1-candidate"
const ATLAS_OUTPUT_SCHEMA =
    "scientific-scalar-fusion-atlas-proposal-output@v1-candidate"
const COVERAGE_OUTPUT_SCHEMA =
    "scientific-scalar-fusion-coverage-proposal-output@v1-candidate"

function _spec_document(source, Ftab, Rtab)
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => String(source["ring"]),
        # Solver position is provenance, not a presentation coordinate.  Keep
        # it in origin_id so duplicate coordinate tables can coalesce exactly.
        "cat" => String(source["cat"]),
        "labels" => String.(source["labels"]),
        "unit" => String(source["unit"]),
        "N" => source["N"],
        "F" => Dict(
            join(key, "|") => Solve.Verify.Exact.serialize_qqbar(value)
            for (key, value) in Ftab),
        "R" => Dict(
            join(key, "|") => Solve.Verify.Exact.serialize_qqbar(value)
            for (key, value) in Rtab),
        "unrecognised" => String[],
        "multiplicity_free" => true)
end

function _result(mode, outcome, detail, proposals, raw_count;
                 empty_proof = nothing, coverage = nothing)
    result = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "authority" =>
            "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_no_writer",
        "mode" => mode,
        "execution_outcome" => outcome,
        "detail" => detail,
        "raw_engine_candidates_seen" => raw_count,
        "complete_presentations" => proposals,
        "scientific_verdict" => "NONE",
        "solution_family_exhaustion_authority" => false,
        "empty_locus_authority" => false,
        "exact_equivalence_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    mode == "fusion_empty" && (result["empty_locus_proof"] = empty_proof)
    if mode in ("fusion_atlas", "fusion_main_slice")
        result["schema"] = mode == "fusion_atlas" ? ATLAS_OUTPUT_SCHEMA : COVERAGE_OUTPUT_SCHEMA
        result["authority"] = mode == "fusion_atlas" ?
            "untrusted_full_ideal_atlas_output_no_verdict_no_coverage_no_identity_no_writer" :
            "untrusted_fusion_coverage_output_no_verdict_no_coverage_no_identity_no_writer"
        result["coverage_candidate_payload"] = coverage
    end
    result
end

function _producer_materialization_origins(chart_origins)
    counts = Dict{String,Int}()
    materialization_origins = String[]
    for raw_origin in chart_origins
        leaf_id = String(raw_origin)
        point_ordinal = get(counts, leaf_id, 0) + 1
        counts[leaf_id] = point_ordinal
        push!(materialization_origins,
              leaf_id * "/point-" * lpad(string(point_ordinal), 6, '0'))
    end
    length(materialization_origins) == length(chart_origins) &&
        length(unique(materialization_origins)) ==
            length(materialization_origins) ||
        error("full-ideal producer occurrence origins are not one-to-one")
    materialization_origins
end

function propose(mode, input_path, output_directory = nothing)
    source = Solve.Verify.load_spec_document(input_path)
    get(source, "schema", nothing) == "spec@v3" ||
        throw(Solve.Verify.SpecificationInputError(
            "category proposal input requires spec@v3"))
    loaded = Solve.Verify._load_spec_v3_scalar_envelope(
        input_path; document = source)
    isempty(loaded.unrecognised) ||
        throw(Solve.Verify.SpecificationInputError(
            "category proposal input contains unrecognised coordinates"))
    labels, unit, Nd, Ftab, Rtab = loaded.data
    if mode == "fusion_atlas"
        isempty(Ftab) && isempty(Rtab) ||
            throw(Solve.Verify.SpecificationInputError(
                "fusion-atlas proposal route requires exact N-only input"))
        output_directory isa AbstractString &&
            !isempty(output_directory) ||
            error("fusion-atlas proposal route requires an output directory")
        atlas_Nc = (a, b, c) -> get(Nd, (a, b, c), 0) > 0
        atlas = Solve.enumerate_full_ideal_child_atlas(
            labels, unit, atlas_Nc, String(output_directory);
            progress = (event, details) -> begin
                println(stderr, "fusion_atlas: ", event, " ", details)
                flush(stderr)
            end)
        if atlas isa Solve.FullIdealAtlasSolved
            materialization_origins =
                _producer_materialization_origins(atlas.origins)
            proposals = [
                Dict{String,Any}(
                    "origin_id" =>
                        "full-ideal-atlas/" *
                        materialization_origins[index],
                    "spec" => _spec_document(
                        source, table,
                        Dict{NTuple{3,String},typeof(Solve.QQBAR(1))}()))
                for (index, table) in enumerate(atlas.solutions)]
            # Retain the complete replayed algebraic atlas, but keep the
            # enclosing assertion unproved until every object receipt exists.
            if get(atlas.certificate, "trivial", false)
                coverage = Dict{String,Any}(
                    "scope" => "all_nondegenerate_gauge_orbits",
                    "certified" => true,
                    "route" => "trivial",
                    "reason" =>
                        "untrusted producer candidate for the unique trivial associator")
            else
                certificate = deepcopy(atlas.certificate)
                certificate["solution_origins"] = [
                    Dict{String,Any}(
                        "k" => index,
                        "leaf_id" => atlas.origins[index])
                    for index in eachindex(atlas.origins)]
                coverage = Dict{String,Any}(
                    "scope" => "all_nondegenerate_gauge_orbits",
                    "certified" => true,
                    "route" => "full_ideal_child_chart_atlas",
                    "reason" =>
                        "untrusted producer candidate for a replayed full-ideal chart-tree cover",
                    "atlas" => certificate)
            end
            return _result(
                mode, "COMPLETED",
                "the full-ideal atlas normal-return batch and all algebraic witness references were materialized without object verification or C8 authority",
                proposals, length(atlas.solutions); coverage = coverage)
        end
        atlas isa Solve.FullIdealAtlasUnresolved ||
            error("unknown full-ideal atlas outcome")
        return _result(
            mode, "UNSUPPORTED",
            "the full-ideal atlas did not materialize a closed finite-domain batch: " *
                atlas.reason,
            Any[], 0)
    elseif mode in ("fusion", "fusion_empty", "fusion_main_slice")
        isempty(Ftab) && isempty(Rtab) ||
            throw(Solve.Verify.SpecificationInputError(
                "fusion proposal route requires exact N-only input"))
        fusion_Nc = (a, b, c) -> get(Nd, (a, b, c), 0) > 0
        outcome = Solve.solve_pentagon(labels, unit, fusion_Nc)
        if mode == "fusion_empty"
            output_directory isa AbstractString && !isempty(output_directory) ||
                error("fusion-empty proposal requires a witness directory")
            # This is a separate global-F query, not an inference from zero
            # returned points or a fixed-F hexagon domain. The existing C4
            # kernel retains and replays every required gauge-zero stratum.
            if outcome isa Solve.PentagonEmptyCandidate
                progress = (stage, event; details...) -> begin
                    println(stderr, "nocat: ", stage, " ", event, " ", (; details...))
                    flush(stderr)
                end
                outcome = Solve.certify_no_categorification(
                    labels, unit, fusion_Nc, outcome, String(output_directory);
                    progress = progress)
            end
            if outcome isa Solve.PentagonProvedEmpty
                mkpath(output_directory)
                # Historical proof diagnostics include floating timings. Keep
                # those bytes separate from the exact coordinate return.
                proof_raw = Solve.canonical_json(outcome.proof)
                open(joinpath(output_directory, "empty_proof.json"), "w") do io
                    write(io, proof_raw)
                end
                return _result(mode, "COMPLETED",
                    "the global F-empty candidate and its witnesses were retained without downstream authority",
                    Any[], 0; empty_proof = Dict(
                        "file" => "nocat/empty_proof.json",
                        "sha256" => bytes2hex(sha256(proof_raw))))
            end
        end
        if outcome isa Solve.PentagonSolved
            proposals = [
                Dict{String,Any}(
                    "origin_id" => "scalar-pentagon-batch/f-$(index)",
                    "spec" => _spec_document(
                        source, table,
                        Dict{NTuple{3,String},typeof(Solve.QQBAR(1))}()))
                for (index, table) in enumerate(outcome.solutions)]
            if mode == "fusion_main_slice"
                output_directory isa AbstractString && !isempty(output_directory) ||
                    error("main-slice proposal requires a witness directory")
                mkpath(output_directory)
                progress = (args...; details...) -> begin
                    println(stderr, "fusion_main_slice: ", args, " ", (; details...))
                    flush(stderr)
                end
                slice = Solve.pentagon_completeness(
                    labels, unit, fusion_Nc, length(outcome.solutions);
                    witness = joinpath(output_directory, "slice_vdim.json"),
                    proof_context = outcome.proof_context, progress = progress)
                coverage = Solve.propose_positive_coverage(
                    labels, unit, fusion_Nc, slice, length(outcome.solutions),
                    String(output_directory);
                    proof_context = outcome.proof_context, progress = progress)
                closed = get(coverage, "certified", false)
                return _result(mode, "COMPLETED",
                    closed ? "all main-slice proposals and an untrusted complete coverage candidate were materialized; object verification and C8 remain required" :
                             "all main-slice proposals were retained without a coverage candidate: " * coverage["reason"] * "; a separate full-atlas request remains available",
                    proposals, length(outcome.solutions);
                    coverage = closed ? coverage : nothing)
            end
            return _result(
                mode, "COMPLETED",
                "the normal-return scalar Pentagon batch was fully materialized without object verification",
                proposals, length(outcome.solutions))
        elseif outcome isa Solve.PentagonEmptyCandidate
            return _result(
                mode, "COMPLETED",
                "the solver proposed no F presentation; no empty-locus authority is attached",
                Any[], 0)
        elseif outcome isa Solve.PentagonInvalidRing
            return _result(
                mode, "UNSUPPORTED",
                "the coordinate solver did not accept the supplied based ring",
                Any[], 0)
        else
            return _result(
                mode, "UNSUPPORTED",
                "the scalar Pentagon proposal route did not materialize a closed batch",
                Any[], 0)
        end
    elseif mode == "braiding"
        # A complete rank-one F presentation has an empty non-unit F table.
        # The Python boundary proves the parent role with its scoped receipt;
        # coordinate cardinality must not be used as a proxy for that type.
        isempty(Rtab) ||
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal route requires exact N/F and no R input"))
        solutions = Solve.solve_hexagon(labels, unit, Nd, Ftab)
        solutions isa AbstractVector ||
            return _result(
                mode, "UNSUPPORTED",
                "the scalar hexagon proposal route did not materialize a closed batch",
                Any[], 0)
        proposals = [
            Dict{String,Any}(
                "origin_id" => "scalar-hexagon-batch/r-$(index)",
                "spec" => _spec_document(
                    source, Ftab, table))
            for (index, table) in enumerate(solutions)]
        return _result(
            mode, "COMPLETED",
            isempty(solutions) ?
                "the solver proposed no R presentation; no empty-locus authority is attached" :
                "the normal-return scalar hexagon batch was fully materialized without child verification",
            proposals, length(solutions))
    end
    error("unsupported category proposal mode")
end

function proposal_request(mode, input_path, output_directory = nothing)
    try
        propose(mode, input_path, output_directory)
    catch error
        if error isa Solve.Verify.SpecificationInputError ||
           error isa Solve.Verify.Exact.ExactInputError
            _result(mode, "UNSUPPORTED",
                "the proposal input failed its exact scalar presentation contract",
                Any[], 0)
        else
            rethrow()
        end
    finally
        # Flush C's unterminated diagnostics before the caller restores stdout.
        # Julia's flush(stderr) alone does not empty native stdio buffers.
        Base.Libc.flush_cstdio()
    end
end

const PROPOSAL_CAMPAIGN_COMMAND_SCHEMA =
    "scientific-scalar-category-proposal-campaign-command@v1-candidate"

function _campaign_path(root, value; must_exist)
    value isa String && !isempty(value) ||
        error("proposal campaign path is absent")
    direct = abspath(value)
    relative = relpath(direct, root)
    (relative == ".." || startswith(relative, "../") ||
     startswith(relative, "..\\")) &&
        error("proposal campaign path escapes its session root")
    if must_exist
        isfile(direct) || error("proposal campaign input is absent")
        realpath(direct) == direct ||
            error("proposal campaign input traverses a symlink")
    else
        ispath(direct) && error("proposal campaign output already exists")
        parent = dirname(direct)
        isdir(parent) || error("proposal campaign output parent is absent")
        realpath(parent) == parent ||
            error("proposal campaign output parent traverses a symlink")
    end
    direct
end

function _campaign_command(line, root)
    command = JSON.parse(line)
    command isa AbstractDict || error("proposal campaign command is not an object")
    Set(keys(command)) == Set([
        "schema", "command", "request_id", "mode", "input_path",
        "output_path"]) ||
        error("proposal campaign command fields changed")
    command["schema"] == PROPOSAL_CAMPAIGN_COMMAND_SCHEMA ||
        error("unsupported proposal campaign command schema")
    command["command"] in ("propose", "close") ||
        error("unsupported proposal campaign command")
    request_id = command["request_id"]
    request_id isa String && occursin(r"^[a-z0-9-]+$", request_id) ||
        error("proposal campaign request identity is invalid")
    if command["command"] == "close"
        command["mode"] === nothing ||
            error("proposal campaign close command supplied a mode")
        command["input_path"] === nothing ||
            error("proposal campaign close command supplied an input")
        command["output_path"] === nothing ||
            error("proposal campaign close command supplied an output")
        return command
    end
    command["mode"] in ("fusion", "braiding") ||
        error("persistent proposal campaign supports direct F/R only")
    command["input_path"] = _campaign_path(
        root, command["input_path"]; must_exist = true)
    command["output_path"] = _campaign_path(
        root, command["output_path"]; must_exist = false)
    command
end

"""Drain request diagnostics before restoring the result-channel descriptor."""
function _with_proposal_diagnostics(f)
    redirect_stdout(stderr) do
        try
            f()
        finally
            # C stdio has its own buffers. Flush while fd 1 still points to
            # stderr, including when the request throws or is interrupted.
            Base.Libc.flush_cstdio()
            flush(stdout)
        end
    end
end

"""Reuse the exact proposer in one process; stdout is control-only."""
function proposal_session(session_root)
    session_root = realpath(session_root)
    isdir(session_root) || error("proposal campaign session root is absent")
    Solve.C4_EXACT_GB_PROGRESS_IO[] = stderr
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    println("AUTOTQFT_PROPOSAL_CAMPAIGN_READY direct-fr")
    flush(stdout)
    for line in eachline(stdin)
        command = _campaign_command(line, session_root)
        request_id = command["request_id"]
        if command["command"] == "close"
            println("AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED " * request_id)
            flush(stdout)
            return
        end
        # Redirect the native descriptor too, not only Julia println calls.
        # A Singular protocol fragment need not end with a newline.
        result = _with_proposal_diagnostics() do
            proposal_request(command["mode"], command["input_path"])
        end
        ispath(command["output_path"]) &&
            error("proposal campaign output appeared before write")
        open(command["output_path"], "w") do handle
            write(handle, Solve.canonical_json(result))
        end
        println("AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT " * request_id)
        flush(stdout)
    end
    error("proposal campaign command stream ended without explicit close")
end

function main()
    # Native C stdio cannot retry a nonblocking diagnostic pipe like Julia's
    # libuv writer can. Drain earlier Julia writes, then keep this worker's
    # pipe blocking for all requests; the parent already drains stderr.
    diagnostics = first(Base.unwrapcontext(stderr))
    if diagnostics isa Base.PipeEndpoint
        flush(diagnostics)
        Base.uv_error("blocking proposal diagnostics", ccall(
            :uv_stream_set_blocking, Cint, (Ptr{Cvoid}, Cint), diagnostics.handle, 1))
    end
    if length(ARGS) == 2 && ARGS[1] == "--session"
        return proposal_session(ARGS[2])
    end
    length(ARGS) in (2, 3) || error(
        "usage: scientific_scalar_category_proposal_driver.jl MODE INPUT [OUTPUT_DIRECTORY]")
    mode, input_path = ARGS[1:2]
    output_directory = length(ARGS) == 3 ? ARGS[3] : nothing
    (mode in ("fusion_atlas", "fusion_main_slice", "fusion_empty")) == (output_directory !== nothing) ||
        error("only finite-domain and fusion-empty modes accept an output directory")
    Solve.C4_EXACT_GB_PROGRESS_IO[] = stderr
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    # Reserve stdout for exactly one canonical science-result document.  Every
    # solver/progress diagnostic produced during the request is operational
    # and therefore belongs on stderr, just as in the persistent session.
    result = _with_proposal_diagnostics() do
        try
            proposal_request(mode, input_path, output_directory)
        catch error
            if error isa InterruptException || error isa OutOfMemoryError
                rethrow()
            else
                if get(ENV, "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                    showerror(stderr, error, catch_backtrace())
                    println(stderr)
                end
                _result(mode, "IMPLEMENTATION_FAILURE",
                    "the scalar category proposal process did not close normally",
                    Any[], 0)
            end
        end
    end
    write(stdout, Solve.canonical_json(result))
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()
