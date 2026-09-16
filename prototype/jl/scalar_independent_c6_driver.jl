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
import Nemo

const AR = AtlasRIndependent
const AF = AtlasRIndependent.AtlasFIndependent
const QQB = AR.QQB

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


function _with_transport(action, document)
    path, handle = mktemp()
    try
        JSON.print(handle, document)
        close(handle)
        action(path)
    finally
        isopen(handle) && close(handle)
        isfile(path) && rm(path)
    end
end


function _verify_braiding_after_proved_f(loaded, path; progress=nothing)
    labels, unit, multiplicities, f_blocks = loaded
    r_blocks = try
        AR._load_r(path, labels, multiplicities)
    catch failure
        return (
            :UNRESOLVED,
            "independent scalar R replay could not reconstruct its transport: " *
            sprint(showerror, failure))
    end
    Nv(a, b, c) = get(multiplicities, (a, b, c), 0)
    zero_value = QQB(0)
    one_value = QQB(1)

    for a in labels, b in labels, c in labels
        Nv(a, b, c) == Nv(b, a, c) ||
            return (
                :DISPROVED,
                "braided commutativity fails for ($a,$b,$c)")
    end

    for ((a, b, _c), raw) in r_blocks
        (a == unit || b == unit) || continue
        for ((row, column), value) in raw
            value == (row == column ? one_value : zero_value) ||
                return (
                    :INPUT_INVALID,
                    "redundant strict-unit R coordinate is contradictory")
        end
    end

    invertibility_total = length(labels)^3
    invertibility_completed = 0
    invertibility_cadence = max(1, cld(invertibility_total, 100))
    AF._notify_progress(
        progress, "BRAIDED_MATRIX_INVERTIBILITY", "STARTED",
        0, invertibility_total, nothing)
    blocks = Dict{NTuple{3,String},Any}()
    inverse_blocks = Dict{NTuple{3,String},Any}()
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        if n > 0
            block = if a == unit || b == unit
                Nemo.identity_matrix(QQB, n)
            else
                raw = get(r_blocks, (a, b, c), nothing)
                raw === nothing &&
                    return (
                        :INPUT_INCOMPLETE,
                        "independent replay found a missing R block")
                for row in 1:n, column in 1:n
                    haskey(raw, (row, column)) ||
                        return (
                            :INPUT_INCOMPLETE,
                            "independent replay found a missing R matrix entry")
                end
                Nemo.matrix(
                    QQB,
                    [raw[(row, column)]
                     for row in 1:n, column in 1:n])
            end
            iszero(Nemo.det(block)) &&
                return (:DISPROVED, "independent replay found a singular R block")
            blocks[(a, b, c)] = block
            inverse_blocks[(a, b, c)] = inv(block)
        end
        invertibility_completed += 1
        if (invertibility_completed < invertibility_total &&
                invertibility_completed % invertibility_cadence == 0)
            AF._notify_progress(
                progress, "BRAIDED_MATRIX_INVERTIBILITY", "OBSERVED",
                invertibility_completed, invertibility_total, (a, b, c))
        end
    end
    AF._notify_progress(
        progress, "BRAIDED_MATRIX_INVERTIBILITY", "RETURNED",
        invertibility_total, invertibility_total, nothing)

    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0
    function Fvalue(a, b, c, d, e, f, alpha, beta, gamma, delta)
        allowed(a, b, c, d, e, f) || return zero_value
        a == unit &&
            return e == b && f == d && beta == gamma ?
                one_value : zero_value
        b == unit &&
            return e == a && f == c && beta == delta ?
                one_value : zero_value
        c == unit &&
            return e == d && f == b && alpha == delta ?
                one_value : zero_value
        block = get(f_blocks, (a, b, c, d, e, f), nothing)
        block === nothing && return zero_value
        get(block, (alpha, beta, gamma, delta), zero_value)
    end
    left_paths(a, b, c, d) = [
        (e, alpha, beta)
        for e in labels
        for alpha in 1:Nv(a, b, e)
        for beta in 1:Nv(e, c, d)]
    right_paths(a, b, c, d) = [
        (f, gamma, delta)
        for f in labels
        for gamma in 1:Nv(b, c, f)
        for delta in 1:Nv(a, f, d)]

    # Evaluate both braiding hexagons entry by entry on the complete path-space
    # domain.  No sampled equation set, support pruning, or resource cutoff is
    # part of this mathematical proposition.
    # scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
    checked = 0
    hexagon_total = length(labels)^4
    hexagon_completed = 0
    hexagon_cadence = max(1, cld(hexagon_total, 100))
    AF._notify_progress(
        progress, "BRAIDED_HEXAGON", "STARTED",
        0, hexagon_total, nothing)
    for a in labels, b in labels, c in labels, d in labels
        initial = left_paths(c, a, b, d)
        if !isempty(initial)
            final = right_paths(a, b, c, d)
            length(initial) == length(final) ||
                return (
                    :DISPROVED,
                    "independent hexagon path-space dimensions disagree")
            for (e, source_ca, outer_eb) in initial,
                (g, target_bc, outer_ag) in final
                lhs = zero_value
                lhs_inverse = zero_value
                for target_ac in 1:Nv(a, c, e),
                    source_cb in 1:Nv(c, b, g)
                    f_entry = Fvalue(
                        a, c, b, d, e, g,
                        target_ac, outer_eb, source_cb, outer_ag)
                    lhs +=
                        blocks[(c, a, e)][source_ca, target_ac] *
                        f_entry *
                        blocks[(c, b, g)][source_cb, target_bc]
                    lhs_inverse +=
                        inverse_blocks[(a, c, e)][source_ca, target_ac] *
                        f_entry *
                        inverse_blocks[(b, c, g)][source_cb, target_bc]
                end

                rhs = zero_value
                rhs_inverse = zero_value
                for f in labels,
                    source_ab in 1:Nv(a, b, f),
                    source_cf in 1:Nv(c, f, d),
                    target_fc in 1:Nv(f, c, d)
                    left_f = Fvalue(
                        c, a, b, d, e, f,
                        source_ca, outer_eb, source_ab, source_cf)
                    right_f = Fvalue(
                        a, b, c, d, f, g,
                        source_ab, target_fc, target_bc, outer_ag)
                    rhs +=
                        left_f *
                        blocks[(c, f, d)][source_cf, target_fc] *
                        right_f
                    rhs_inverse +=
                        left_f *
                        inverse_blocks[(f, c, d)][source_cf, target_fc] *
                        right_f
                end
                lhs == rhs ||
                    return (
                        :DISPROVED,
                        "independent matrix hexR residue is nonzero")
                lhs_inverse == rhs_inverse ||
                    return (
                        :DISPROVED,
                        "independent matrix hexRinv residue is nonzero")
            end
            checked += 1
        end
        hexagon_completed += 1
        if (hexagon_completed < hexagon_total &&
                hexagon_completed % hexagon_cadence == 0)
            AF._notify_progress(
                progress, "BRAIDED_HEXAGON", "OBSERVED",
                hexagon_completed, hexagon_total, (a, b, c, d))
        end
    end
    AF._notify_progress(
        progress, "BRAIDED_HEXAGON", "RETURNED",
        hexagon_total, hexagon_total, nothing)
    (
        :PROVED,
        "every R block is invertible and both exact matrix hexagons hold " *
        "on $checked path-space blocks after one independently proved F parent")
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
            _with_transport(row["transport"]) do path
                result = AF.verify(
                    path; progress=_math_progress(presentation_id))
                parsed = result[1] == :PROVED ? AF._load(path) : nothing
                result, parsed
            end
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
            braided_stage, kernel_executed = _with_transport(
                    row["transport"]) do path
                r_loaded = try
                    AF._load(path)
                catch failure
                    nothing
                end
                if r_loaded === nothing || r_loaded != loaded_by_id[parent_id]
                    (Dict{String,Any}(
                        "outcome" => "INPUT_INVALID",
                        "detail" =>
                            "R transport changed its independently proved N/F parent"),
                     false)
                else
                    (_stage(_verify_braiding_after_proved_f(
                        loaded_by_id[parent_id], path;
                        progress=_math_progress(presentation_id))), true)
                end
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
