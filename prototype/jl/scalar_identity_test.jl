#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))

using .SpecIO
using .ScalarIdentity
import Nemo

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
            SpecIO.Exact.QQb(-1))
    braiding = Dict(
        (object, object, unit) =>
            SpecIO.Exact.qqbar_from_root_index(
                BigInt[1, 0, 1],
                SpecIO.Exact.EXACT_ROOT_ORDER,
                1))
    rows = Any[
        Any[a, b, c, value]
        for ((a, b, c), value) in multiplicities]
    labels, multiplicities, fusion, braiding, rows
end

labels, multiplicities, fusion, braiding, rows =
    z2_presentation("1", "2")
events = Tuple{String,String}[]
fields = ScalarIdentity.braided_orbit_fields(
    labels, "1", multiplicities, fusion, braiding, rows;
    progress = payload -> push!(events, (payload.phase, payload.state)))

@assert fields["fusion_semantic_parent"]["id"] ==
    "SP2-sha256-c087ff2fc94ede8b97d06b31a0cb013e90699b2c84ec010f14f8a672f4739075"
@assert fields["semantic_subject"]["id"] ==
    "SP2-sha256-16367e3faa0f5064aaaad6c1e5860e7653955c866a1716aa34a23a3b415155d6"
@assert fields["scalar_f_coordinate_count"] == 1
@assert fields["scalar_r_coordinate_count"] == 1
@assert fields["f_character_lattice_rank"] == 1
@assert fields["joint_character_lattice_rank"] == 2
@assert events == [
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

fusion_events = Tuple{String,String}[]
f_only = ScalarIdentity.fusion_identity(
    labels, "1", multiplicities, fusion, rows;
    progress=payload -> push!(fusion_events, (payload.phase, payload.state)))
@assert f_only == fields["fusion_semantic_parent"]
@assert fusion_events == [
    (phase, state) for phase in (
        "SCALAR_COORDINATE_UNIVERSE", "CANONICAL_ORBIT_CONTEXT",
        "F_CHARACTER_LATTICE", "SP2_ENVELOPE_MINT")
    for state in ("STARTED", "RETURNED")]
@assert ScalarIdentity.fusion_identity(
    renamed_labels, "unit", renamed_multiplicities, renamed_fusion,
    renamed_rows; progress=payload -> error("observer failed")) == f_only
for missing in (empty(fusion),)
    incomplete_rejected = false
    try
        ScalarIdentity.fusion_identity(labels, "1", multiplicities, missing, rows)
    catch
        incomplete_rejected = true
    end
    @assert incomplete_rejected
end

# The streaming reducer must agree exactly with the former full-serialization
# definition, both within one support layout and across distinct layouts.
q = ScalarIdentity.QQBAR
full_basis = Nemo.matrix(Nemo.ZZ, 1, 2, [1, 1])
sparse_basis = Nemo.matrix(Nemo.ZZ, 1, 1, [1])
orbit_signatures = [
    (
        support_key = String(UInt8[0x01, 0x01]),
        saturated_kernel_basis = full_basis,
        invariant_vector = [q(2)],
    ),
    (
        support_key = String(UInt8[0x01, 0x01]),
        saturated_kernel_basis = full_basis,
        invariant_vector = [q(1)],
    ),
    (
        support_key = String(UInt8[0x01, 0x00]),
        saturated_kernel_basis = sparse_basis,
        invariant_vector = [q(-1)],
    ),
]
brute_orbit_signature = minimum(
    ScalarIdentity._serialize_signature(signature)
    for signature in orbit_signatures)
streamed_orbit_signature = ScalarIdentity._canonical_orbit_signature(
    first(orbit_signatures),
    (signature for signature in orbit_signatures[2:end]))
@assert streamed_orbit_signature == brute_orbit_signature
@assert ScalarIdentity._signature_document(last(orbit_signatures))[
    "support_pattern"] == [1, 0]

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
    "complete_coordinates=true progress=true fusion_only=true observer_inert=true")
