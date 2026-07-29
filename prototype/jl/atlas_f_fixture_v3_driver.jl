#!/usr/bin/env julia

"""Test-only exact-root lift of a legacy matrix fixture.

The legacy finite-decimal selectors identify their roots only at this input
boundary.  Every emitted value is immediately reserialized under spec@v3's
exact irreducible-polynomial/root-index contract and rechecked exactly.
"""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve

length(ARGS) == 2 ||
    error("usage: atlas_f_fixture_v3_driver.jl INPUT_SPEC_V2 OUTPUT_SPEC_V3")

input, output = ARGS
labels, unit, multiplicities, fblocks, rblocks =
    Solve.Verify.load_spec_v2(input)
Solve.emit_matrix_spec(
    labels, unit, multiplicities, fblocks, output;
    rblocks = rblocks,
    ring = "A4_REP_EXACT_ROOT_CONTROL",
    cat = "independent-finite-group-control")
verdict = Solve.Verify.verify_fusion_category_v2(output)
verdict[1] == :PROVED ||
    error("exact-root matrix fixture failed F replay: $(verdict[1])")
