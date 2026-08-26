#!/usr/bin/env julia

"""Mint one proposal-only scalar joint F/R semantic subject.

The driver accepts a complete multiplicity-free ``spec@v3`` presentation,
rechecks braided-fusion validity, reconstructs the exact F and R universes from
N, and computes the existing canonical ``Aut(N) semidirect Gauge`` orbit key.
It identifies one valid presentation's orbit only; it does not enumerate the
braidings or partition an exhaustively supplied solution set.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
include(joinpath(@__DIR__, "src", "ScalarOrbitIdentity.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Spine
using .ScalarOrbitIdentity
using .ScientificExactVerifierProgress

const Verify = Spine.Solve.Verify
const GaugeClasses = Spine.GaugeClasses
const OUTPUT_SCHEMA = "atlas-r-scalar-subject-kernel@v1-candidate"

# Section 4.1 of Davidovich--Hagge--Wang supplies the simultaneous
# F/R gauge and based-ring relabeling action and identifies its orbits with
# equivalence classes.  The multiplicity-free diagonal action is classified
# by the saturated character lattice, extending the Hagge--Titsworth scalar
# construction to the concatenated F/R character matrix.
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1

function main()
    length(ARGS) == 1 ||
        error("usage: atlas_r_scalar_subject_driver.jl SPEC_V3")
    path = only(ARGS)
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing ||
        error(
            "scalar joint F/R subject input failed: " *
            String(input_error[1]))
    loaded.schema == "spec@v3" ||
        error("scalar joint F/R subject requires spec@v3")
    labels, unit, Nd, F, R = loaded.data
    all(value <= 1 for value in values(Nd)) ||
        error("scalar joint F/R subject refuses genuine fusion multiplicity")
    prepared = Verify._certify_scalar_braided_loaded(
        loaded; progress=verifier_progress_callback(
            "atlas_r_scalar_subject",
            "ATLAS_R_SCALAR_SUBJECT_PARENT_REPLAY",
            "braided-parent-replay"))
    prepared.object === nothing &&
        error(
            "scalar joint F/R subject requires a proved braided " *
            "presentation: " * String(prepared.verdict[1]))

    Nrows = Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]

    context = Spine._canonical_orbit_context(
        labels, unit, Nrows)
    orbit = ScalarOrbitIdentity.braided_orbit_fields(
        Spine, labels, unit, Nd, F, R, Nrows, context)
    output = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "released_authority" => false,
        "product_authority" => false,
    )
    merge!(output, orbit)
    write(stdout, Spine.CanonicalIdentity.canonical_bytes(output))
end

main()
