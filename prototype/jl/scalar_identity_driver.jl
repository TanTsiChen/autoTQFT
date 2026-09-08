#!/usr/bin/env julia

"""Compute the exact SP2 identity of one upstream-verified scalar spec@v3.

This driver materializes the complete exact presentation and computes only
its scalar ``Aut(N) ⋉ Gauge`` identity.  It does not recheck pentagon or
hexagon equations, solve for symbols, compare a catalogue, or grant any
admission, release, writer, or product authority.
"""

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))

using .SpecIO
using .ScalarIdentity

const OUTPUT_SCHEMA =
    "causal-survivor-scalar-identity-kernel@v2-candidate"
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"

function _emit_progress(payload)
    try
        phase = String(payload.phase)
        state = String(payload.state)
        has_total = hasproperty(payload, :total) &&
            hasproperty(payload, :completed)
        total = has_total ? max(1, Int(payload.total)) : 1
        completed = has_total ? Int(payload.completed) : 1
        ordinal = state == "STARTED" ? 1 :
            min(total, max(1, state == "FAILED" ? completed + 1 : completed))
        event = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "scalar_identity",
            "context" => "ONE_COMPLETE_CATEGORY",
            "phase" => phase,
            "unit_kind" => phase == "EXACT_SPEC_VALUE_RECONSTRUCTION" ?
                "EXACT_VALUE" : "IDENTITY_STAGE",
            "unit_id" => "subject",
            "unit_ordinal" => ordinal,
            "unit_count" => total,
            "state" => state,
            "scientific_authority" => false,
            "execution_authority" => false,
            "resume_authority" => false,
            "standalone_authority" => false,
        )
        for (key, value) in pairs(payload)
            key in (
                :phase, :state, :scientific_authority,
                :execution_authority, :resume_authority,
                :standalone_authority, :unit_kind, :unit_id,
                :unit_ordinal, :unit_count) && continue
            event[String(key)] = value
        end
        write(stderr, PROGRESS_PREFIX)
        write(stderr, ScalarIdentity.encode(event))
        write(stderr, "\n")
        flush(stderr)
    catch
        nothing
    end
end

function _fusion_rows(labels, multiplicities)
    Any[
        Any[a, b, c, get(multiplicities, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(multiplicities, (a, b, c), 0) > 0]
end

function main()
    length(ARGS) in (1, 2) ||
        error("usage: scalar_identity_driver.jl SPEC_V3 [fusion_category|braided_fusion_category]")
    profile = length(ARGS) == 2 ? ARGS[2] : "braided_fusion_category"
    profile in ("fusion_category", "braided_fusion_category") ||
        error("unsupported scalar identity profile")
    loaded = SpecIO.load(first(ARGS); progress = _emit_progress)
    labels, unit, multiplicities, f_table, r_table = loaded.data
    if profile == "fusion_category"
        isempty(r_table) || error("F-only identity requires an explicit empty R table")
        subject = ScalarIdentity.fusion_identity(
            labels, unit, multiplicities, f_table,
            _fusion_rows(labels, multiplicities); progress=_emit_progress)
        write(stdout, ScalarIdentity.encode(subject))
        return
    end
    orbit = ScalarIdentity.braided_orbit_fields(
        labels, unit, multiplicities, f_table, r_table,
        _fusion_rows(labels, multiplicities);
        progress = _emit_progress)
    output = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "gauge_signature_schema" =>
            ScalarIdentity.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "local_category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "reference_catalogue_loaded" => false,
        "pairwise_reference_comparison_computed" => false,
        "admission_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    merge!(output, orbit)
    write(stdout, ScalarIdentity.encode(output))
end

main()
