#!/usr/bin/env julia

"""Test-only non-diagonal gauge lift of the exact Rep(A4) F/R fixture."""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
using Nemo

length(ARGS) == 2 ||
    error("usage: atlas_r_gauged_fixture_v3_driver.jl INPUT_SPEC_V2 OUTPUT_SPEC_V3")

input, output = ARGS
labels, unit, multiplicities, fblocks, rblocks =
    Solve.Verify.load_spec_v2(input)
Q = Nemo.QQBarField()
Nv(a, b, c) = get(multiplicities, (a, b, c), 0)
nonunit = [label for label in labels if label != unit]

gauge = Dict(
    key => identity_matrix(Q, multiplicity)
    for (key, multiplicity) in multiplicities
    if multiplicity > 0)
gauge[("3", "3", "3")] =
    matrix(Q, [Q(2) Q(1); Q(0) Q(1)])

gauged_f = Dict{
    NTuple{6,String},
    Dict{NTuple{4,Int},Nemo.QQBarFieldElem}}()
for a in nonunit, b in nonunit, c in nonunit, d in labels
    left = [
        (e, alpha, beta)
        for e in labels
        for alpha in 1:Nv(a, b, e)
        for beta in 1:Nv(e, c, d)]
    right = [
        (f, gamma, delta)
        for f in labels
        for gamma in 1:Nv(b, c, f)
        for delta in 1:Nv(a, f, d)]
    isempty(left) && continue
    source = matrix(
        Q,
        [fblocks[(a, b, c, d, row[1], column[1])][
             (row[2], row[3], column[2], column[3])]
         for row in left, column in right])
    left_gauge = zero_matrix(Q, length(left), length(left))
    for row in eachindex(left), column in eachindex(left)
        er, ar, br = left[row]
        ec, ac, bc = left[column]
        er == ec || continue
        left_gauge[row, column] =
            gauge[(a, b, er)][ar, ac] *
            gauge[(er, c, d)][br, bc]
    end
    right_gauge = zero_matrix(Q, length(right), length(right))
    for row in eachindex(right), column in eachindex(right)
        fr, gr, dr = right[row]
        fc, gc, dc = right[column]
        fr == fc || continue
        right_gauge[row, column] =
            gauge[(b, c, fr)][gr, gc] *
            gauge[(a, fr, d)][dr, dc]
    end
    transformed = left_gauge * source * inv(right_gauge)
    for (row, (e, alpha, beta)) in enumerate(left),
        (column, (f, gamma, delta)) in enumerate(right)
        block = get!(
            gauged_f, (a, b, c, d, e, f),
            Dict{NTuple{4,Int},Nemo.QQBarFieldElem}())
        block[(alpha, beta, gamma, delta)] = transformed[row, column]
    end
end

gauged_r = Dict{
    NTuple{3,String},
    Dict{NTuple{2,Int},Nemo.QQBarFieldElem}}()
for a in nonunit, b in nonunit, c in labels
    n = Nv(a, b, c)
    n == 0 && continue
    raw = rblocks[(a, b, c)]
    source = matrix(
        Q,
        [raw[(row, column)] for row in 1:n, column in 1:n])
    transformed =
        gauge[(a, b, c)] * source * inv(gauge[(b, a, c)])
    gauged_r[(a, b, c)] = Dict(
        (row, column) => transformed[row, column]
        for row in 1:n for column in 1:n)
end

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
