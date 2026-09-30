#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
using .ScalarIdentity
include(joinpath(@__DIR__, "scalar_identity_test_layouts.jl"))
const L = ScalarIdentityTestLayouts
using .BasedRingCanonicalSAT

rank_one_problem = prepare_problem(
    ["vacuum"],
    "vacuum",
    Any[Any["vacuum", "vacuum", "vacuum", 1]],
)
@assert compact_strictly_smaller_num_vars(
    rank_one_problem, BigInt[]) == 2
@assert compact_strictly_smaller_clauses(
    rank_one_problem, BigInt[]) == [[1], [1], [-1, 1], [2], Int[]]
@assert compact_minimizer_completeness_num_vars(
    rank_one_problem, BigInt[]) == 1
@assert compact_minimizer_completeness_clauses(
    rank_one_problem, BigInt[], [[1]]) ==
        [[1], [1], [-1, 1], [-1]]

z3_N = Any[
    Any["1", "1", "1", 1],
    Any["1", "a", "a", 1],
    Any["1", "b", "b", 1],
    Any["a", "1", "a", 1],
    Any["b", "1", "b", 1],
    Any["a", "a", "b", 1],
    Any["a", "b", "1", 1],
    Any["b", "a", "1", 1],
    Any["b", "b", "a", 1],
]

problem = prepare_problem(["1", "a", "b"], "1", z3_N)
layout = L.layout(
    ["1", "a", "b"], "1", z3_N)
candidate = BigInt.(layout.payload["canonical_cell_vector"])
mapping = Int[
    findfirst(==(source), problem.labels)
    for source in layout.canonical_to_source
]
@assert admissible(problem, mapping)
@assert cell_vector(problem, mapping) == candidate

# Both dual-pair orientations realize the same tensor. The independent
# LRAT consumer checks the complete logical claims over these same clauses.
mappings = sort([mapping, [mapping[1], mapping[3], mapping[2]]])
@assert length(Set(Tuple.(mappings))) == 2
@assert all(cell_vector(problem, item) == candidate for item in mappings)
@assert canonical_payload(problem, candidate, mapping, mappings) == layout.payload
compact_completeness = compact_minimizer_completeness_clauses(problem, candidate, mappings)
@assert compact_minimizer_completeness_num_vars(problem, candidate) == 33
@assert length(compact_completeness) == 105
compact_lex_challenge = compact_strictly_smaller_clauses(problem, candidate)
@assert compact_strictly_smaller_num_vars(problem, candidate) == 50
@assert length(compact_lex_challenge) == 133

println("Julia based-ring canonical SAT differential tests: PASS")
