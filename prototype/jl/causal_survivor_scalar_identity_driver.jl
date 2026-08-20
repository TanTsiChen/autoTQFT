#!/usr/bin/env julia

"""Compute one scalar braided SP2 identity from an upstream-valid survivor.

The Python caller binds one exact archive-qualified F receipt and its exact
dependent R receipt to the supplied complete ``spec@v3`` bytes.  This kernel
therefore computes only the one-presentation orbit identity.  It deliberately
does not rerun pentagon/hexagon certification, enumerate a solution family,
compare a catalogue, admit a category, or write product state.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
include(joinpath(@__DIR__, "src", "ScalarOrbitIdentity.jl"))
using .Spine
using .ScalarOrbitIdentity

const Verify = Spine.Solve.Verify
const OUTPUT_SCHEMA =
    "causal-survivor-scalar-identity-kernel@v1-candidate"

# The complete multiplicity-free character-lattice invariant and the
# simultaneous F/R gauge action are the mathematical identity route.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

function main()
    length(ARGS) == 1 ||
        error("usage: causal_survivor_scalar_identity_driver.jl SPEC_V3")
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, only(ARGS))
    input_error === nothing ||
        error(
            "causal survivor identity input failed: " *
            String(input_error[1]))
    loaded.schema == "spec@v3" ||
        error("causal survivor identity requires scalar spec@v3")
    labels, unit, Nd, F, R = loaded.data
    Nrows = Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]
    context = Spine._canonical_orbit_context(labels, unit, Nrows)
    orbit = ScalarOrbitIdentity.braided_orbit_fields(
        Spine, labels, unit, Nd, F, R, Nrows, context)
    output = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "upstream_validity_receipts_consumed_by_python" => true,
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
    write(stdout, Spine.CanonicalIdentity.canonical_bytes(output))
end

main()
