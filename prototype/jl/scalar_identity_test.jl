#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "ScalarSpec.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))

using .ScalarSpec
using .ScalarIdentity

function z2_presentation(unit, object)
    labels = [unit, object]
    multiplicities = Dict(
        (unit, unit, unit) => 1,
        (unit, object, object) => 1,
        (object, unit, object) => 1,
        (object, object, unit) => 1,
    )
    fusion = Dict(
        (object, object, object, object, unit, unit) =>
            ScalarSpec.Exact.QQb(-1))
    braiding = Dict(
        (object, object, unit) =>
            ScalarSpec.Exact.qqbar_from_root_index(
                BigInt[1, 0, 1],
                ScalarSpec.Exact.EXACT_ROOT_ORDER,
                1))
    rows = Any[
        Any[a, b, c, value]
        for ((a, b, c), value) in multiplicities]
    labels, multiplicities, fusion, braiding, rows
end

labels, multiplicities, fusion, braiding, rows =
    z2_presentation("1", "2")
events = Any[]
fields = ScalarIdentity.braided_orbit_fields(
    labels, "1", multiplicities, fusion, braiding, rows;
    progress = payload -> push!(events, payload))

@assert fields["fusion_semantic_parent"]["id"] ==
    "SP2-sha256-c087ff2fc94ede8b97d06b31a0cb013e90699b2c84ec010f14f8a672f4739075"
@assert fields["semantic_subject"]["id"] ==
    "SP2-sha256-16367e3faa0f5064aaaad6c1e5860e7653955c866a1716aa34a23a3b415155d6"
@assert fields["scalar_f_coordinate_count"] == 1
@assert fields["scalar_r_coordinate_count"] == 1
@assert fields["f_character_lattice_rank"] == 1
@assert fields["joint_character_lattice_rank"] == 2
@assert [(event.phase, event.state) for event in events] == [
    (phase, state)
    for phase in (
        "SCALAR_COORDINATE_UNIVERSE",
        "CANONICAL_ORBIT_CONTEXT",
        "F_CHARACTER_LATTICE",
        "JOINT_CHARACTER_LATTICE",
        "SP2_ENVELOPE_MINT")
    for state in ("STARTED", "RETURNED")]

renamed_labels, renamed_multiplicities, renamed_fusion,
renamed_braiding, renamed_rows = z2_presentation("unit", "x")
renamed = ScalarIdentity.braided_orbit_fields(
    renamed_labels, "unit", renamed_multiplicities,
    renamed_fusion, renamed_braiding, renamed_rows)
@assert renamed["fusion_semantic_parent"] ==
    fields["fusion_semantic_parent"]
@assert renamed["semantic_subject"] == fields["semantic_subject"]

alternate_braiding = Dict(
    ("2", "2", "1") =>
        ScalarSpec.Exact.qqbar_from_root_index(
            BigInt[1, 0, 1],
            ScalarSpec.Exact.EXACT_ROOT_ORDER,
            2))
alternate = ScalarIdentity.braided_orbit_fields(
    labels, "1", multiplicities, fusion, alternate_braiding, rows)
prepared = ScalarIdentity.prepare_braided_orbit_context(
    labels, "1", multiplicities, rows)
first_events = Any[]
first_reused = ScalarIdentity.braided_orbit_fields(
    labels, "1", multiplicities, fusion, braiding, rows;
    prepared_context = prepared,
    progress = payload -> push!(first_events, payload))
second_events = Any[]
second_reused = ScalarIdentity.braided_orbit_fields(
    labels, "1", multiplicities, fusion, alternate_braiding, rows;
    prepared_context = prepared,
    progress = payload -> push!(second_events, payload))
@assert first_reused == fields
@assert second_reused == alternate
@assert second_reused["fusion_semantic_parent"] ==
    first_reused["fusion_semantic_parent"]
@assert second_reused["semantic_subject"] !=
    first_reused["semantic_subject"]
function returned_event(source, phase)
    only(event for event in source
         if event.phase == phase && event.state == "RETURNED")
end
for phase in ("F_CHARACTER_LATTICE", "JOINT_CHARACTER_LATTICE")
    first_returned = returned_event(first_events, phase)
    second_returned = returned_event(second_events, phase)
    @assert first_returned.lattice_cache_hits == 1
    @assert first_returned.lattice_cache_misses == 1
    @assert first_returned.lattice_cache_entries == 1
    @assert second_returned.lattice_cache_hits == 2
    @assert second_returned.lattice_cache_misses == 0
    @assert second_returned.lattice_cache_entries == 1
end

wrong_context_rejected = Ref(false)
try
    ScalarIdentity.braided_orbit_fields(
        renamed_labels, "unit", renamed_multiplicities,
        renamed_fusion, renamed_braiding, renamed_rows;
        prepared_context = prepared)
catch
    wrong_context_rejected[] = true
end
@assert wrong_context_rejected[]

rejected = Ref(false)
try
    ScalarIdentity.braided_orbit_fields(
        labels, "1", multiplicities, empty(fusion), braiding, rows)
catch
    rejected[] = true
end
@assert rejected[]

println(
    "scalar_identity_test: PASS exact_ids=true relabel=true " *
    "complete_coordinates=true progress=true process_local_reuse=true")
