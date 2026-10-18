#!/usr/bin/env julia

"""One-process independent C6 replay for complete scalar presentations.

Every distinct complete N/F transport receives the independent associator
replay once within this batch; every original presentation keeps its result.
An R presentation is checked only after its exact N/F transport equals a
parent whose independent F outcome is ``PROVED``; the parent proof is then
reused while both exact matrix hexagons are evaluated for that R child.  The
driver imports no primary ``Verify.jl`` code and computes no solver, quotient,
identity, admission, release, current-view, or writer proposition.
"""

include(joinpath(@__DIR__, "src", "AtlasRIndependent.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
using .AtlasRIndependent
using .ExactRuntimeProbe
using .CanonicalIdentity
import JSON

const AR = AtlasRIndependent
const AF = AtlasRIndependent.AtlasFIndependent

const INPUT_SCHEMA = "scientific-independent-scalar-c6-input@v1-candidate"
const OUTPUT_SCHEMA = "scientific-independent-scalar-c6-kernel@v1-candidate"
const RUNTIME_CONTEXT = "single_closed_presentation_independent_c6_process"
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"

_stage(verdict) = Dict{String,Any}(
    "outcome" => String(verdict[1]),
    "detail" => String(verdict[2]))


function _emit_progress(
        phase, unit_kind, unit_id, unit_ordinal, unit_count, state,
        completed, total, coordinate)
    try
        coordinate_text = coordinate === nothing ?
            "none" : join(string.(coordinate), "|")
        document = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "independent_scalar_c6",
            "context" => "KERNEL",
            "phase" => String(phase),
            "unit_kind" => String(unit_kind),
            "unit_id" => String(unit_id),
            "unit_ordinal" => Int(unit_ordinal),
            "unit_count" => Int(unit_count),
            "state" => String(state),
            "message" =>
                "completed=$(Int(completed))/$(Int(total)) " *
                "coordinate=$coordinate_text",
            "scientific_authority" => false,
            "execution_authority" => false,
            "resume_authority" => false,
            "standalone_authority" => false,
        )
        write(stderr, PROGRESS_PREFIX)
        write(stderr, CanonicalIdentity.canonical_bytes(document))
        write(stderr, "\n")
        flush(stderr)
    catch
        nothing
    end
    nothing
end


function _math_progress(presentation_id)
    event -> _emit_progress(
        event.phase,
        "PRESENTATION_OUTER_COORDINATE",
        presentation_id * ":" * event.phase,
        event.state == "STARTED" ? 1 : max(1, event.completed),
        event.total,
        event.state,
        event.completed,
        event.total,
        event.coordinate)
end


function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("independent scalar C6 runtime fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("independent scalar C6 requires exact-runtime v1")
    runtime["observation_context"] == RUNTIME_CONTEXT ||
        error("independent scalar C6 runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("independent scalar C6 runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("independent scalar C6 scientific runtime changed at $key")
    end
    runtime
end


function _verify_braiding_after_proved_f(loaded, document; progress=nothing,
        decoder=AF.SpecIO.ExactValueDecoder(get(document, "coefficient_field", nothing)))
    labels, _unit, multiplicities, _f_blocks = loaded
    r_blocks = try
        AR._load_r(document, labels, multiplicities; decoder=decoder)
    catch failure
        return (
            :UNRESOLVED,
            "independent scalar R replay could not reconstruct its transport: " *
            sprint(showerror, failure))
    end
    verdict = AR._verify_braiding_after_proved_f(loaded, r_blocks; progress=progress)
    verdict[1] == :PROVED ?
        (verdict[1], verdict[2] * " after one independently proved F parent") : verdict
end


function _validate_input(document)
    Set(keys(document)) == Set([
        "schema", "source_id", "fusion_presentations",
        "braided_presentations"]) ||
        error("independent scalar C6 input fields changed")
    document["schema"] == INPUT_SCHEMA ||
        error("independent scalar C6 input schema changed")
    document["source_id"] isa AbstractString ||
        error("independent scalar C6 source identity is absent")
    fusion = document["fusion_presentations"]
    braided = document["braided_presentations"]
    fusion isa AbstractVector && !isempty(fusion) ||
        error("independent scalar C6 requires a nonempty F batch")
    braided isa AbstractVector ||
        error("independent scalar C6 R batch is malformed")
    [String(row["presentation_id"]) for row in fusion] == sort(
        [String(row["presentation_id"]) for row in fusion]) ||
        error("independent scalar C6 F rows are not canonical")
    [String(row["presentation_id"]) for row in braided] == sort(
        [String(row["presentation_id"]) for row in braided]) ||
        error("independent scalar C6 R rows are not canonical")
    length(Set(String(row["presentation_id"]) for row in fusion)) ==
        length(fusion) || error("independent scalar C6 repeats an F row")
    length(Set(String(row["presentation_id"]) for row in braided)) ==
        length(braided) || error("independent scalar C6 repeats an R row")
    for row in fusion
        Set(keys(row)) == Set(["presentation_id", "transport"]) ||
            error("independent scalar C6 F row fields changed")
    end
    fids = Set(String(row["presentation_id"]) for row in fusion)
    for row in braided
        Set(keys(row)) == Set([
            "presentation_id", "parent_fusion_presentation_id",
            "transport"]) ||
            error("independent scalar C6 R row fields changed")
        String(row["parent_fusion_presentation_id"]) in fids ||
            error("independent scalar C6 R row names an absent F parent")
    end
    fusion, braided
end


function replay_presentations(document)
    fusion, braided = _validate_input(document)
    fusion_results = Any[]
    loaded_by_id = Dict{String,Any}()
    stage_by_id = Dict{String,Any}()
    exact_parents = Dict{String,Any}()

    presentation_count = length(fusion) + length(braided)
    for (ordinal, row) in enumerate(fusion)
        presentation_id = String(row["presentation_id"])
        _emit_progress(
            "FUSION_PRESENTATION", "PRESENTATION", presentation_id,
            ordinal, presentation_count, "STARTED", 0, 1, nothing)
        # Equality of the entire exact transport, not a family name, rounded
        # coefficient or gauge-equivalence guess. No state survives this call.
        key = CanonicalIdentity.canonical_json(row["transport"])
        reused = haskey(exact_parents, key)
        verdict, loaded = get!(exact_parents, key) do
            parsed = try
                AF._load(row["transport"])
            catch failure
                return ((:UNRESOLVED,
                    "independent exact replay could not reconstruct its transport: " *
                    sprint(showerror, failure)), nothing)
            end
            result = AF._verify_loaded(parsed; progress=_math_progress(presentation_id))
            result, result[1] == :PROVED ? parsed : nothing
        end
        _emit_progress(
            "FUSION_PRESENTATION", "PRESENTATION", presentation_id,
            ordinal, presentation_count, "RETURNED", 1, 1,
            (String(verdict[1]), reused ? "same_complete_nf" : "new_complete_nf"))
        stage = _stage(verdict)
        push!(fusion_results, Dict{String,Any}(
            "presentation_id" => presentation_id,
            "fusion" => stage))
        stage_by_id[presentation_id] = stage
        loaded === nothing || (loaded_by_id[presentation_id] = loaded)
    end

    braided_results = Any[]
    braided_attempt_count = 0
    braided_kernel_execution_count = 0
    for (braided_ordinal, row) in enumerate(braided)
        presentation_id = String(row["presentation_id"])
        parent_id = String(row["parent_fusion_presentation_id"])
        ordinal = length(fusion) + braided_ordinal
        _emit_progress(
            "BRAIDED_PRESENTATION", "PRESENTATION", presentation_id,
            ordinal, presentation_count, "STARTED", 0, 1, nothing)
        fusion_parent = stage_by_id[parent_id]
        if fusion_parent["outcome"] != "PROVED"
            braided_stage = nothing
            kernel_executed = false
        else
            braided_attempt_count += 1
            decoder = nothing
            preparation_failure = nothing
            r_loaded = try
                decoder = AF.SpecIO.ExactValueDecoder(get(row["transport"], "coefficient_field", nothing))
                AF._load(row["transport"]; decoder=decoder)
            catch failure
                preparation_failure = sprint(showerror, failure)
                nothing
            end
            if r_loaded === nothing
                braided_stage = _stage((:UNRESOLVED,
                    "independent R parent reconstruction unavailable: " * preparation_failure))
                kernel_executed = false
            elseif r_loaded != loaded_by_id[parent_id]
                braided_stage = Dict{String,Any}(
                    "outcome" => "INPUT_INVALID",
                    "detail" => "R transport changed its independently proved N/F parent")
                kernel_executed = false
            else
                braided_stage = _stage(_verify_braiding_after_proved_f(
                    loaded_by_id[parent_id], row["transport"];
                    progress=_math_progress(presentation_id), decoder=decoder))
                kernel_executed = true
            end
            kernel_executed && (braided_kernel_execution_count += 1)
        end
        push!(braided_results, Dict{String,Any}(
            "presentation_id" => presentation_id,
            "parent_fusion_presentation_id" => parent_id,
            "fusion_parent" => fusion_parent,
            "braided_kernel_executed" => kernel_executed,
            "braided" => braided_stage))
        _emit_progress(
            "BRAIDED_PRESENTATION", "PRESENTATION", presentation_id,
            ordinal, presentation_count, "RETURNED", 1, 1,
            braided_stage === nothing ?
                ("SKIPPED",) : (String(braided_stage["outcome"]),))
    end

    Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "source_id" => String(document["source_id"]),
        "fusion_results" => fusion_results,
        "braided_results" => braided_results,
        "fusion_execution_count" => length(exact_parents),
        "braided_presentation_count" => length(braided_results),
        "braided_attempt_count" => braided_attempt_count,
        "braided_kernel_execution_count" => braided_kernel_execution_count,
        "one_fresh_process" => true,
        "each_fusion_proof_computed_once" => true,
        "braided_children_reused_independently_proved_f" => true,
        "complete_matrix_coordinate_domain_algorithm_used" => true,
        "primary_verifier_imported" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "category_identity_computed" => false,
        "admission_computed" => false,
        "release_authority" => false,
        "current_view_authority" => false,
        "writer_invoked" => false,
        "product_authority" => false)
end


function main()
    length(ARGS) == 3 || error(
        "usage: scalar_independent_c6_driver.jl " *
        "INPUT RUNTIME_ATTESTATION OUTPUT")
    input_path, runtime_path, output_path = ARGS
    _validate_runtime_request(runtime_path)
    result = replay_presentations(JSON.parsefile(input_path))
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
