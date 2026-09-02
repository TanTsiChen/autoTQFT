"""Verdict-inert stderr progress for exact verifier equation phases."""

module ScientificExactVerifierProgress

using Printf

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
using .CanonicalIdentity

export verifier_progress_callback

const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"
const _OBSERVED_INITIAL_INTERVAL_NS = UInt64(60_000_000_000)
const _OBSERVED_MAXIMUM_INTERVAL_NS = UInt64(1_800_000_000_000)

function _unit_ordinal(event)
    total = event.total
    total === nothing && return max(1, event.completed)
    total > 0 || return 1
    event.state == "STARTED" && return 1
    event.state == "FAILED" && return min(total, event.completed + 1)
    min(total, max(1, event.completed))
end

_optional(event, field, default) =
    hasproperty(event, field) ? getproperty(event, field) : default

function _display_value(value)
    value isa AbstractFloat && isfinite(value) &&
        return @sprintf("%.8e", value)
    string(value)
end

function _message(event, elapsed_nanoseconds)
    coordinate_value = _optional(event, :coordinate, nothing)
    coordinate = if coordinate_value === nothing
        "none"
    elseif coordinate_value isa Tuple || coordinate_value isa AbstractArray
        join(string.(coordinate_value), "|")
    else
        string(coordinate_value)
    end
    orientation_value = _optional(event, :orientation, nothing)
    orientation = orientation_value === nothing ?
        "none" : string(orientation_value)
    total = event.total === nothing ? "?" : string(event.total)
    message = (
        "completed=$(event.completed)/$total " *
        "coordinate=$coordinate orientation=$orientation " *
        "elapsed_ns=$elapsed_nanoseconds")
    for (field, label) in (
            (:iteration, "iteration"),
            (:residual_evaluations, "residual_evaluations"),
            (:jacobian_builds, "jacobian_builds"),
            (:accepted_steps, "accepted_steps"),
            (:optimizer_variable_count, "optimizer_variable_count"),
            (:finite_difference_bits, "finite_difference_bits"),
            (:maximum_residual, "maximum_residual"),
            (:residual_norm, "residual_norm"),
            (:residual_decrease, "residual_decrease"),
            (:last_step_norm, "last_step_norm"),
            (:damping, "damping"),
            (:unique_values, "unique_values"),
            (:cache_hits, "cache_hits"),
            (:cache_misses, "cache_misses"),
            (:block_dimension, "block_dimension"),
            (:formal_zero_predicates, "formal_zero_predicates"),
            (:exact_residual_evaluations,
             "exact_residual_evaluations"),
            (:exact_residual_cache_hits,
             "exact_residual_cache_hits"),
            (:monomial_evaluations, "monomial_evaluations"),
            (:monomial_cache_hits, "monomial_cache_hits"),
            (:monomial_cache_entries, "monomial_cache_entries"),
            (:monomial_cache_saturated,
             "monomial_cache_saturated"),
            (:residual_cache_entries, "residual_cache_entries"),
            (:residual_cache_saturated,
             "residual_cache_saturated"),
            (:exact_isometry_attempts, "exact_isometry_attempts"),
            (:exact_isometry_certificates,
             "exact_isometry_certificates"),
            (:determinant_evaluations, "determinant_evaluations"),
            (:isometry_formal_zero_predicates,
             "isometry_formal_zero_predicates"),
            (:isometry_exact_residual_evaluations,
             "isometry_exact_residual_evaluations"),
            (:isometry_exact_residual_cache_hits,
             "isometry_exact_residual_cache_hits"),
            (:isometry_monomial_evaluations,
             "isometry_monomial_evaluations"),
            (:isometry_monomial_cache_hits,
             "isometry_monomial_cache_hits"),
            (:isometry_monomial_cache_entries,
             "isometry_monomial_cache_entries"),
            (:isometry_monomial_cache_saturated,
             "isometry_monomial_cache_saturated"),
            (:isometry_residual_cache_entries,
             "isometry_residual_cache_entries"),
            (:isometry_residual_cache_saturated,
             "isometry_residual_cache_saturated"),
            (:subject_role, "subject_role"))
        value = _optional(event, field, nothing)
        value === nothing || (message *= " $label=$(_display_value(value))")
    end
    message
end

function _event_document(
        lane, context, unit_id, unit_kind, event,
        fallback_elapsed_nanoseconds)
    effective_unit_kind = event.phase ==
        "EXACT_SPEC_VALUE_RECONSTRUCTION" ?
        "EXACT_VALUE" : String(unit_kind)
    # The common protocol uses positive ordinals.  An exactly empty phase is
    # represented by one envelope sentinel while its message retains the
    # scientific 0/0 work count.
    effective_unit_count = event.total === nothing ?
        nothing : max(1, Int(event.total))
    elapsed_nanoseconds = _optional(
        event, :elapsed_nanoseconds, fallback_elapsed_nanoseconds)
    elapsed_nanoseconds isa Integer &&
        !(elapsed_nanoseconds isa Bool) &&
        0 <= elapsed_nanoseconds <= typemax(Int) ||
        error("progress elapsed time must be an addressable nonnegative integer")
    elapsed_nanoseconds = Int(elapsed_nanoseconds)
    Dict{String,Any}(
        "schema" => PROGRESS_SCHEMA,
        "lane" => String(lane),
        "context" => String(context),
        "phase" => String(event.phase),
        "unit_kind" => effective_unit_kind,
        "unit_id" => String(unit_id),
        "unit_ordinal" => _unit_ordinal(event),
        "unit_count" => effective_unit_count,
        "state" => String(event.state),
        "elapsed_nanoseconds" => elapsed_nanoseconds,
        "message" => _message(event, elapsed_nanoseconds),
        "scientific_authority" => false,
        "execution_authority" => false,
        "resume_authority" => false,
        "standalone_authority" => false,
    )
end

function _emit(lane, context, unit_id, unit_kind, event, started_ns)
    try
        elapsed_nanoseconds = Int(time_ns() - started_ns)
        document = _event_document(
            lane, context, unit_id, unit_kind, event,
            elapsed_nanoseconds)
        payload = UInt8[]
        append!(payload, codeunits(PROGRESS_PREFIX))
        append!(
            payload,
            CanonicalIdentity.canonical_bytes(document))
        push!(payload, UInt8('\n'))
        # Preserve one complete protocol line across a single write so a
        # native exact kernel cannot splice text into its JSON document.
        write(stderr, payload)
        flush(stderr)
    catch
        nothing
    end
    nothing
end

function _verifier_progress_callback(
        lane, context, unit_id; unit_kind="EQUATION_PREDICATE",
        clock=time_ns,
        observed_initial_interval_ns=_OBSERVED_INITIAL_INTERVAL_NS,
        observed_maximum_interval_ns=_OBSERVED_MAXIMUM_INTERVAL_NS)
    observed_initial_interval_ns isa UInt64 &&
        observed_initial_interval_ns > 0 ||
        error("progress initial interval must be a positive UInt64")
    observed_maximum_interval_ns isa UInt64 &&
        observed_maximum_interval_ns >= observed_initial_interval_ns ||
        error("progress maximum interval must cover the initial interval")
    started_ns = clock()
    phase_state = Dict{String,Tuple{UInt64,UInt64}}()
    event -> begin
        phase = String(event.phase)
        state = String(event.state)
        now = clock()
        emit = true
        if state == "STARTED"
            phase_state[phase] = (now, observed_initial_interval_ns)
        elseif state == "OBSERVED"
            prior = get(phase_state, phase, nothing)
            if prior === nothing
                phase_state[phase] = (now, observed_initial_interval_ns)
            else
                last_report_ns, interval_ns = prior
                emit = now >= last_report_ns &&
                    now - last_report_ns >= interval_ns
                if emit
                    next_interval_ns = min(
                        observed_maximum_interval_ns,
                        interval_ns > observed_maximum_interval_ns ÷ 2 ?
                            observed_maximum_interval_ns : 2 * interval_ns)
                    phase_state[phase] = (now, next_interval_ns)
                end
            end
        elseif state == "RETURNED" || state == "FAILED"
            delete!(phase_state, phase)
        end
        emit && _emit(lane, context, unit_id, unit_kind, event, started_ns)
        nothing
    end
end

function verifier_progress_callback(
        lane, context, unit_id; unit_kind="EQUATION_PREDICATE")
    _verifier_progress_callback(
        lane, context, unit_id; unit_kind=unit_kind)
end

end
