#!/usr/bin/env julia

"""Emit the exact non-braided Vec(S3) parent and its hexagon-empty witness."""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve

length(ARGS) == 1 || error(
    "usage: scientific_scalar_braiding_empty_fixture.jl OUTPUT_DIR")
output_dir = abspath(only(ARGS))
mkpath(output_dir)

# scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
# This fixture uses the strict pointed category Vec(S3).  The receipt does not
# trust the familiar noncommutative-ring shortcut: replay_hexagon reconstructs
# both complete repository-convention hexagon systems and checks the exact
# Laurent-character contradiction against the stored trivial associator.
permutations = [
    (1, 2, 3), (2, 1, 3), (1, 3, 2),
    (3, 2, 1), (2, 3, 1), (3, 1, 2)]
labels = ["g$i" for i in 1:length(permutations)]
unit = "g1"
positions = Dict(
    permutation => index
    for (index, permutation) in enumerate(permutations))
multiply(p, q) = ntuple(index -> p[q[index]], 3)
fusion = Dict{Tuple{String,String,String},Int}()
for (left_index, left) in enumerate(permutations),
    (right_index, right) in enumerate(permutations)
    product = multiply(left, right)
    fusion[(
        labels[left_index], labels[right_index],
        labels[positions[product]])] = 1
end
nonzero(a, b, c) = get(fusion, (a, b, c), 0) > 0
associator = Dict(
    key => Solve.QQBAR(1)
    for key in Solve.pentagon_keys(labels, unit, nonzero))

parent_path = joinpath(output_dir, "vec-s3-parent.spec.json")
witness_path = joinpath(output_dir, "vec-s3-hexagon-empty-witness.json")
coverage_path = joinpath(output_dir, "vec-s3-hexagon-empty-coverage.json")
Solve.emit_spec(
    labels, unit, fusion, associator, parent_path;
    ring = "VEC_S3_NONBRAIDED_CONTROL", cat = "trivial-associator")
coverage = Solve.hexagon_completeness(
    labels, unit, fusion, associator, 0; witness = witness_path)
get(coverage, "certified", false) === true ||
    error("Vec(S3) empty hexagon locus did not certify")
get(coverage, "trust", "") == "witnessed" ||
    error("Vec(S3) empty hexagon locus lacks a replayed witness")
get(get(coverage, "replay", Dict()), "replayed", false) === true ||
    error("Vec(S3) empty hexagon witness did not replay")
open(coverage_path, "w") do io
    write(io, Solve.canonical_json(coverage))
end
