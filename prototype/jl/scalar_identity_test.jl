#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))

using .SpecIO
using .ScalarIdentity
include(joinpath(@__DIR__, "scalar_identity_test_layouts.jl"))
const L = ScalarIdentityTestLayouts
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
fields = L.braided_orbit_fields(
    labels, "1", multiplicities, fusion, braiding, rows;
    progress = payload -> push!(events, (payload.phase, payload.state)))

# The internal native boundary still binds every prepared source coordinate.
layout = L.layout(labels, "1", rows)
wrong_source = merge(layout, (canonical_to_source=reverse(layout.canonical_to_source),))
wrong_N = deepcopy(layout)
pop!(wrong_N.payload["N"])
for bad_layout in (wrong_source, wrong_N)
    rejected = false
    try
        ScalarIdentity.braided_orbit_fields(
            labels, "1", multiplicities, fusion, braiding, bad_layout)
    catch err
        rejected = err isa ErrorException
    end
    @assert rejected
end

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
        "GAUGE_CHARACTER_CONTEXT",
        "SCALAR_COORDINATE_UNIVERSE",
        "F_CHARACTER_LATTICE",
        "JOINT_CHARACTER_LATTICE",
        "SP2_ENVELOPE_MINT")
    for state in ("STARTED", "RETURNED")]

# Reuse actual context construction, not just a declared diagnostic count.
# Repeated occurrences and distinct R on the same N are all evaluated.
opposite = Dict(key => conj(value) for (key, value) in braiding)
presentations = [(labels, "1", multiplicities, fusion, R)
    for R in (braiding, opposite, braiding)]
batch_events = Any[]
batch = L.scalar_orbit_batch(presentations;
    progress=payload -> push!(batch_events, payload))
@assert batch[1] == batch[3] == fields
@assert batch[2] == L.braided_orbit_fields(
    labels, "1", multiplicities, fusion, opposite, rows)
@assert batch[1]["semantic_subject"] != batch[2]["semantic_subject"]
@assert count(e -> e.phase == "GAUGE_CHARACTER_CONTEXT" &&
    e.state == "STARTED", batch_events) == 1
@assert count(e -> e.phase == "F_CHARACTER_LATTICE" &&
    e.state == "RETURNED", batch_events) == 3
@assert count(e -> e.phase == "JOINT_CHARACTER_LATTICE" &&
    e.state == "RETURNED", batch_events) == 3
@assert [(e.completed, e.total) for e in batch_events
    if e.phase == "OCCURRENCE" && e.state == "RETURNED"] == [(1,3), (2,3), (3,3)]
@assert L.scalar_orbit_batch(presentations;
    progress=_ -> error("broken batch observer")) == batch
for damage in (:F, :R, :N)
    invalid = copy(presentations)
    invalid[end] = (labels, "1", damage == :N ? empty(multiplicities) : multiplicities,
        damage == :F ? empty(fusion) : fusion, damage == :R ? empty(braiding) : braiding)
    observed = Any[]
    failed = false
    try
        L.scalar_orbit_batch(invalid;
            progress=event -> push!(observed, event))
    catch
        failed = true
    end
    @assert failed
    if damage == :N
        @assert isempty(observed) # Complete N checked before shared work.
    else
        @assert last(observed).phase == "OCCURRENCE" && last(observed).state == "FAILED"
        @assert last(observed).completed == 3
    end
end

renamed_labels, renamed_multiplicities, renamed_fusion,
renamed_braiding, renamed_rows = z2_presentation("unit", "x")
renamed = L.braided_orbit_fields(
    renamed_labels, "unit", renamed_multiplicities,
    renamed_fusion, renamed_braiding, renamed_rows)
@assert renamed["fusion_semantic_parent"] ==
    fields["fusion_semantic_parent"]
@assert renamed["semantic_subject"] == fields["semantic_subject"]

fusion_events = Tuple{String,String}[]
f_only = L.fusion_identity(
    labels, "1", multiplicities, fusion, rows;
    progress=payload -> push!(fusion_events, (payload.phase, payload.state)))
@assert f_only == fields["fusion_semantic_parent"]
dense_N = Dict((a,b,c) => get(multiplicities, (a,b,c), 0)
    for a in labels for b in labels for c in labels)
@assert L.scalar_orbit_batch([
    (labels, "1", multiplicities, fusion, braiding),
    (labels, "1", dense_N, fusion, braiding)]) == [fields, fields]
@assert L.scalar_orbit_batch([
    (labels, "1", multiplicities, fusion, empty(braiding)),
    (labels, "1", dense_N, fusion, empty(braiding))]; fusion_only=true) == [f_only, f_only]
@assert length(dense_N) == length(labels)^3 && length(multiplicities) == 4
f_events = Any[]
f_presentations = [(labels, "1", multiplicities, fusion, empty(braiding)) for _ in 1:3]
@assert L.scalar_orbit_batch(f_presentations; fusion_only=true,
    progress=event -> push!(f_events, event)) == fill(f_only, 3)
@assert count(e -> e.phase == "GAUGE_CHARACTER_CONTEXT" && e.state == "STARTED", f_events) == 1
@assert count(e -> e.phase == "F_CHARACTER_LATTICE" && e.state == "RETURNED", f_events) == 3
@assert !any(e -> e.phase == "JOINT_CHARACTER_LATTICE", f_events)
@assert L.scalar_orbit_batch(f_presentations; fusion_only=true,
    progress=_ -> error("broken F observer")) == fill(f_only, 3)
for damage in (:F, :R, :N)
    invalid = copy(f_presentations)
    invalid[end] = (labels, "1", damage == :N ? empty(multiplicities) : multiplicities,
        damage == :F ? empty(fusion) : fusion, damage == :R ? braiding : empty(braiding))
    failed = false
    try
        L.scalar_orbit_batch(invalid; fusion_only=true)
    catch
        failed = true
    end
    @assert failed
end
@assert fusion_events == [
    (phase, state) for phase in (
        "GAUGE_CHARACTER_CONTEXT", "SCALAR_COORDINATE_UNIVERSE",
        "F_CHARACTER_LATTICE", "SP2_ENVELOPE_MINT")
    for state in ("STARTED", "RETURNED")]
@assert L.fusion_identity(
    renamed_labels, "unit", renamed_multiplicities, renamed_fusion,
    renamed_rows; progress=payload -> error("observer failed")) == f_only
for missing in (empty(fusion),)
    incomplete_rejected = false
    try
        L.fusion_identity(labels, "1", multiplicities, missing, rows)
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
    L.braided_orbit_fields(
        labels, "1", multiplicities, empty(fusion), braiding, rows)
catch
    rejected[] = true
end
@assert rejected[]

println(
    "scalar_identity_test: PASS exact_ids=true relabel=true " *
    "complete_coordinates=true progress=true fusion_only=true observer_inert=true")
