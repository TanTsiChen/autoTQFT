#!/usr/bin/env julia

# Exactness of the deduplicated orbit-signature minimum.
#
# `_f_orbit_signature` / `_joint_orbit_signature` must return the same
# minimum serialized signature string (and its exact lattice rank) as the reference implementations
# that serialize one document per automorphism, and the minted
# `fusion_semantic_parent` / `semantic_subject` envelopes must agree.
#
# Inline fixtures always run.  Additional complete `spec@v3` files can be
# supplied through `AUTOTQFT_SCALAR_IDENTITY_SPECS` (colon-separated
# paths); the reference is computed when the automorphism group is small
# enough, and a sibling `IDENTITY_KERNEL.json` (a retained kernel) is
# compared when present.

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))

using .SpecIO
using .ScalarIdentity

const REFERENCE_AUTOMORPHISM_LIMIT = 64

function fusion_rows(labels, multiplicities)
    Any[
        Any[a, b, c, get(multiplicities, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(multiplicities, (a, b, c), 0) > 0]
end

function z2_presentation(f_value, r_value)
    unit, object = "1", "2"
    labels = [unit, object]
    multiplicities = Dict(
        (unit, unit, unit) => 1,
        (unit, object, object) => 1,
        (object, unit, object) => 1,
        (object, object, unit) => 1,
    )
    fusion = Dict(
        (object, object, object, object, unit, unit) => f_value)
    braiding = Dict((object, object, unit) => r_value)
    labels, unit, multiplicities, fusion, braiding
end

function timed_phases(progress_events)
    started = Dict{String,Float64}()
    durations = Dict{String,Float64}()
    function observe(payload)
        phase = String(payload.phase)
        state = String(payload.state)
        now = time()
        if state == "STARTED"
            started[phase] = now
        elseif state == "RETURNED"
            durations[phase] = now - get(started, phase, now)
        end
        push!(progress_events, (phase, state))
    end
    observe, durations
end

function reference_envelopes(labels, unit, multiplicities, F, R, rows)
    context = ScalarIdentity._orbit_context(labels, unit, rows)
    f_signature = ScalarIdentity._f_orbit_signature_reference(F, context)
    joint_signature =
        ScalarIdentity._joint_orbit_signature_reference(F, R, context)
    (
        context = context,
        f_signature = f_signature,
        joint_signature = joint_signature,
        fusion_semantic_parent = ScalarIdentity._mint_spine_identity(
            "F", ScalarIdentity._mint_based_ring_identity(labels, unit, rows);
            f_signature = f_signature),
        semantic_subject = ScalarIdentity._mint_spine_identity(
            "R", ScalarIdentity._mint_based_ring_identity(labels, unit, rows);
            f_signature = f_signature,
            joint_signature = joint_signature),
    )
end

function check_presentation(name, labels, unit, multiplicities, F, R;
        reference = true, retained = nothing)
    rows = fusion_rows(labels, multiplicities)
    events = Tuple{String,String}[]
    observe, durations = timed_phases(events)
    elapsed = @elapsed fields = ScalarIdentity.braided_orbit_fields(
        labels, unit, multiplicities, F, R, rows; progress = observe)
    phase_report = join(
        ("$(phase)=$(round(get(durations, phase, NaN); digits = 3))s"
         for phase in (
            "SCALAR_COORDINATE_UNIVERSE", "CANONICAL_ORBIT_CONTEXT",
            "F_CHARACTER_LATTICE", "JOINT_CHARACTER_LATTICE",
            "SP2_ENVELOPE_MINT")),
        " ")
    println(
        "  $(name): rank=$(length(labels)) f=$(length(F)) r=$(length(R)) " *
        "aut=$(fields["based_ring_automorphism_order"]) " *
        "total=$(round(elapsed; digits = 3))s $(phase_report)")
    context = ScalarIdentity._orbit_context(labels, unit, rows)
    f_orbit = ScalarIdentity._f_orbit_signature(F, context)
    joint_orbit = ScalarIdentity._joint_orbit_signature(F, R, context)
    f_signature, joint_signature = f_orbit.serialized, joint_orbit.serialized
    for (orbit, rank_key) in ((f_orbit, "f_character_lattice_rank"),
                              (joint_orbit, "joint_character_lattice_rank"))
        document = ScalarIdentity.CanonicalIdentity.loads_exact_json(orbit.serialized)
        orbit.lattice_rank == length(document["saturated_kernel_basis"]) == fields[rank_key] ||
            error("$(name): carried rank differs from the complete serialized winning basis")
    end
    f_signature == fields["fusion_semantic_parent"]["payload"][
        "canonical_f_orbit_signature"] ||
        error("$(name): F signature differs from the minted envelope")
    joint_signature == fields["semantic_subject"]["payload"][
        "canonical_joint_fr_orbit_signature"] ||
        error("$(name): joint signature differs from the minted envelope")
    if reference
        reference_elapsed = @elapsed old = reference_envelopes(
            labels, unit, multiplicities, F, R, rows)
        old.f_signature == f_signature ||
            error("$(name): F orbit signature differs from the reference")
        old.joint_signature == joint_signature ||
            error("$(name): joint orbit signature differs from the reference")
        old.fusion_semantic_parent == fields["fusion_semantic_parent"] ||
            error("$(name): fusion_semantic_parent differs from the reference")
        old.semantic_subject == fields["semantic_subject"] ||
            error("$(name): semantic_subject differs from the reference")
        println(
            "    reference: identical signatures and envelopes " *
            "(reference $(round(reference_elapsed; digits = 3))s)")
    else
        # Necessary conditions only: the minimum is at most every
        # reference document of a sample of relabelings.
        sample = vcat(
            [Dict(label => label for label in context.labels)],
            context.automorphisms[1:min(8, end)])
        cache = Dict{String,Any}()
        canonical_f = ScalarIdentity._pull_f_to_canonical(F, context)
        for automorphism in sample
            relabeled = ScalarIdentity._relabel_f(
                canonical_f, context.fkeys, automorphism)
            document = ScalarIdentity._serialize_signature(
                ScalarIdentity._canonical_lattice_signature(
                    ScalarIdentity.Nemo.QQBarFieldElem[
                        get(relabeled, key, ScalarIdentity.QQBAR(0))
                        for key in context.fkeys],
                    context.fmatrix, cache))
            f_signature <= document ||
                error("$(name): F signature exceeds a reference document")
        end
        println(
            "    reference skipped (automorphism group above " *
            "$(REFERENCE_AUTOMORPHISM_LIMIT)); sampled bound holds")
    end
    if retained !== nothing
        for field in ("fusion_semantic_parent", "semantic_subject")
            fields[field] == retained[field] || error(
                "$(name): $(field) differs from the retained kernel")
        end
        println("    retained kernel: identical envelopes")
    end
    fields
end

println("orbit signatures: deduplicated versus reference")
labels, unit, multiplicities, fusion, braiding = z2_presentation(
    SpecIO.Exact.QQb(-1),
    SpecIO.Exact.qqbar_from_root_index(
        BigInt[1, 0, 1], SpecIO.Exact.EXACT_ROOT_ORDER, 1))
fields = check_presentation(
    "Z2 (F=-1, R=i)", labels, unit, multiplicities, fusion, braiding)
@assert fields["fusion_semantic_parent"]["id"] ==
    "SP2-sha256-c087ff2fc94ede8b97d06b31a0cb013e90699b2c84ec010f14f8a672f4739075"
@assert fields["semantic_subject"]["id"] ==
    "SP2-sha256-16367e3faa0f5064aaaad6c1e5860e7653955c866a1716aa34a23a3b415155d6"
labels, unit, multiplicities, fusion, braiding = z2_presentation(
    SpecIO.Exact.QQb(1),
    SpecIO.Exact.qqbar_from_root_index(
        BigInt[1, 0, 1], SpecIO.Exact.EXACT_ROOT_ORDER, 2))
check_presentation(
    "Z2 (F=1, R=-i)", labels, unit, multiplicities, fusion, braiding)
labels, unit, multiplicities, fusion, braiding = z2_presentation(
    SpecIO.Exact.QQb(-1), SpecIO.Exact.QQb(1))
check_presentation(
    "Z2 (F=-1, R=1)", labels, unit, multiplicities, fusion, braiding)

# Orbit identity is defined on supplied coordinates even when the ordinary
# category verifier would reject zero F/R. Rank must follow the winning support,
# not a full-support formula inferred from the ring or coordinate count.
for (f, r) in ((0, 0), (0, 1), (1, 0))
    input = z2_presentation(SpecIO.Exact.QQb(f), SpecIO.Exact.QQb(r))
    check_presentation("Z2 zero-support F=$(f), R=$(r)", input...)
end

spec_paths = String[
    path for path in split(
        get(ENV, "AUTOTQFT_SCALAR_IDENTITY_SPECS", ""), ":")
    if !isempty(path)]
function check_spec(path)
    loaded = SpecIO.load(path)
    spec_labels, spec_unit, spec_multiplicities, F, R = loaded.data
    layout = ScalarIdentity._canonical_based_ring_layout(
        spec_labels, spec_unit, fusion_rows(spec_labels, spec_multiplicities))
    retained_path = joinpath(dirname(path), "IDENTITY_KERNEL.json")
    retained = isfile(retained_path) ?
        ScalarIdentity.CanonicalIdentity.load_exact_json(retained_path) :
        nothing
    check_presentation(
        basename(dirname(path)) * "/" * basename(path),
        spec_labels, spec_unit, spec_multiplicities, F, R;
        reference = layout.payload["automorphism_order"] <= REFERENCE_AUTOMORPHISM_LIMIT,
        retained = retained)
end

for path in spec_paths
    check_spec(path)
end

# One complete same-N context serves different F/R occurrences, without
# changing their independent returned documents or replacing any invariant.
batch_inputs = [z2_presentation(SpecIO.Exact.QQb(1), SpecIO.Exact.QQb(sign))
                for sign in (1, -1, 1)]
events = []
batched = ScalarIdentity.braided_orbit_batch(batch_inputs;
    progress=event -> push!(events, event))
count(e -> e.phase == "CANONICAL_ORBIT_CONTEXT" && e.state == "STARTED", events) == 1 ||
    error("same-N batch repeated its complete group context")
for (input, fields) in zip(batch_inputs, batched)
    labels, unit, Nd, F, R = input
    rows = fusion_rows(labels, Nd)
    fields == ScalarIdentity.braided_orbit_fields(labels, unit, Nd, F, R, rows) ||
        error("batch changed full singleton identity fields")
    fields["fusion_semantic_parent"] ==
        ScalarIdentity.fusion_identity(labels, unit, Nd, F, rows) ||
        error("batch changed its complete F-only identity")
end
original = deepcopy(batched)
batched[1]["fusion_semantic_parent"]["payload"]["based_ring_identity"]["payload"]["N"][1][4] = 999
batched[1]["semantic_subject"] == original[1]["semantic_subject"] ||
    error("F parent mutation leaked into R identity")
batched[2:end] == original[2:end] || error("occurrence mutation leaked across batch")
println("scalar_identity_signature_test: complete group context reuse and document isolation PASS")

# Same support does not mean the same invariant: every new coordinate value
# is evaluated, including zero strata and changes to only F or only R. The
# sole reused value is the exact saturated kernel of the fixed character map.
let
    labels, unit, Nd, _, _ = first(batch_inputs)
    rows = fusion_rows(labels, Nd)
    context = ScalarIdentity._orbit_context(labels, unit, rows)
    @assert isempty(context.f_bases) && isempty(context.joint_bases)
    for (f, r) in Iterators.product((0, 1, -1, 2), (0, 1, -1, 2))
        _, _, _, F, R = z2_presentation(SpecIO.Exact.QQb(f), SpecIO.Exact.QQb(r))
        f_orbit = ScalarIdentity._f_orbit_signature(F, context)
        joint_orbit = ScalarIdentity._joint_orbit_signature(F, R, context)
        @assert f_orbit.serialized == ScalarIdentity._f_orbit_signature_reference(F, context)
        @assert joint_orbit.serialized == ScalarIdentity._joint_orbit_signature_reference(F, R, context)
    end
    @assert length(context.f_bases) == 2
    @assert length(context.joint_bases) == 4
    before_f, before_joint = copy(context.f_bases), copy(context.joint_bases)
    for (_, _, _, F, R) in batch_inputs
        ScalarIdentity._f_orbit_signature(F, context)
        ScalarIdentity._joint_orbit_signature(F, R, context)
    end
    @assert all(context.f_bases[key] === value for (key, value) in before_f)
    @assert all(context.joint_bases[key] === value for (key, value) in before_joint)
    fresh = ScalarIdentity._orbit_context(labels, unit, rows)
    @assert isempty(fresh.f_bases) && isempty(fresh.joint_bases)
    @assert fresh.f_bases !== context.f_bases && fresh.joint_bases !== context.joint_bases
end
println("scalar_identity_signature_test: full support/value grid and operation-local kernel reuse PASS")

println(
    "scalar_identity_signature_test: PASS inline=6 " *
    "specs=$(length(spec_paths)) reference_identical=true")
