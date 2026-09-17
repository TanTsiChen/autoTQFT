#!/usr/bin/env julia

"""Emit the existing Fibonacci main-slice/empty-strata regression artifacts."""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON

function main()
    length(ARGS) == 1 || error(
        "usage: scientific_scalar_fusion_main_slice_fixture.jl OUTPUT_DIR")
    output = ARGS[1]
    mkpath(output)
    labels = ["1", "t"]
    unit = "1"
    Nd = Dict(
        ("1", "1", "1") => 1,
        ("1", "t", "t") => 1,
        ("t", "1", "t") => 1,
        ("t", "t", "1") => 1,
        ("t", "t", "t") => 1)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    outcome = Solve.solve_pentagon(labels, unit, Nc)
    outcome isa Solve.PentagonSolved ||
        error("Fibonacci fixture did not solve the exact Pentagon system")
    tables = outcome.solutions
    proved = 0
    for (index, table) in enumerate(tables)
        path = joinpath(output, "proposal_$index.json")
        Solve.emit_spec(
            labels, unit, Nd, table, path;
            ring = "FIBONACCI_SV_C8_MAIN", cat = string(index))
        verdict = Solve.Verify.verify_fusion_category(path)
        verdict[1] == :PROVED ||
            error("Fibonacci fixture emitted a non-positive exact proposal")
        proved += 1
    end
    proofdir = joinpath(output, "global")
    mkpath(proofdir)
    slice = Solve.pentagon_completeness(
        labels, unit, Nc, length(tables);
        witness = joinpath(proofdir, "slice_vdim.json"))
    accounting = Dict{String,Any}(
        "total" => length(tables),
        "proved" => proved,
        "disproved" => length(tables) - proved,
        "unresolved" => 0)
    coverage = Solve.certify_positive_coverage(
        labels, unit, Nc, slice, accounting, proofdir)
    get(coverage, "certified", false) &&
        get(coverage, "route", "") ==
            "main_slice_plus_empty_pivot_strata" ||
        error("Fibonacci main-slice coverage fixture did not close: " *
              Solve.canonical_json(coverage))
    open(joinpath(output, "coverage.json"), "w") do handle
        JSON.print(handle, coverage)
    end
end

main()
