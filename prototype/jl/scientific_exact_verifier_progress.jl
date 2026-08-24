"""Verdict-inert stderr progress for exact verifier equation phases."""

module ScientificExactVerifierProgress

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
using .CanonicalIdentity

export verifier_progress_callback

const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"

function _unit_ordinal(event)
    total = event.total
    total > 0 || return 1
    event.state == "STARTED" && return 1
    event.state == "FAILED" && return min(total, event.completed + 1)
    min(total, max(1, event.completed))
end

function _message(event)
    coordinate = event.coordinate === nothing ?
        "none" : join(string.(event.coordinate), "|")
    orientation = event.orientation === nothing ?
        "none" : string(event.orientation)
    (
        "completed=$(event.completed)/$(event.total) " *
        "coordinate=$coordinate orientation=$orientation " *
        "elapsed_ns=$(event.elapsed_nanoseconds)")
end

function _event_document(lane, context, unit_id, event)
    Dict{String,Any}(
        "schema" => PROGRESS_SCHEMA,
        "lane" => String(lane),
        "context" => String(context),
        "phase" => String(event.phase),
        "unit_kind" => "EQUATION_PREDICATE",
        "unit_id" => String(unit_id),
        "unit_ordinal" => _unit_ordinal(event),
        "unit_count" => event.total,
        "state" => String(event.state),
        "message" => _message(event),
        "scientific_authority" => false,
        "execution_authority" => false,
        "resume_authority" => false,
        "standalone_authority" => false,
    )
end

function _emit(lane, context, unit_id, event)
    try
        document = _event_document(lane, context, unit_id, event)
        write(stderr, PROGRESS_PREFIX)
        write(stderr, CanonicalIdentity.canonical_bytes(document))
        write(stderr, "\n")
        flush(stderr)
    catch
        nothing
    end
    nothing
end

verifier_progress_callback(lane, context, unit_id) =
    event -> _emit(lane, context, unit_id, event)

end
