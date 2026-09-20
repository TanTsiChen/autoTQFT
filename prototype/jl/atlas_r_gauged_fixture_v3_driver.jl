#!/usr/bin/env julia

"""Test-only non-diagonal gauge lift of the exact Rep(A4) F/R fixture."""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
using Nemo
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures: gauge_tables

length(ARGS) == 2 ||
    error("usage: atlas_r_gauged_fixture_v3_driver.jl INPUT_SPEC_V2 OUTPUT_SPEC_V3")

input, output = ARGS
labels, unit, multiplicities, fblocks, rblocks =
    Solve.Verify.load_spec_v2(input)
Q = Nemo.QQBarField()

gauge = Dict(
    key => identity_matrix(Q, multiplicity)
    for (key, multiplicity) in multiplicities
    if multiplicity > 0)
gauge[("3", "3", "3")] =
    matrix(Q, [Q(2) Q(1); Q(0) Q(1)])

gauged_f, gauged_r = gauge_tables(
    labels, unit, multiplicities, fblocks, rblocks, gauge)

gauged_r[("3", "3", "3")][(1, 2)] !=
    gauged_r[("3", "3", "3")][(2, 1)] ||
    error("test gauge did not produce a nonsymmetric R block")

Solve.emit_matrix_spec(
    labels, unit, multiplicities, gauged_f, output;
    rblocks = gauged_r,
    ring = "A4_REP_EXACT_NONDIAGONAL_GAUGE_CONTROL",
    cat = "independent-finite-group-gauge-control")
verdict = Solve.Verify.verify_braided_v2(output)
verdict[1] == :PROVED ||
    error("gauged exact-root matrix fixture failed replay: $(verdict[1])")
