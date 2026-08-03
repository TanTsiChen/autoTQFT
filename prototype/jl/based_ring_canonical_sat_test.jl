#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "Spine.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
using .Spine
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
layout = Spine._canonical_based_ring_layout(
    ["1", "a", "b"], "1", z3_N)
candidate = BigInt.(layout.payload["canonical_cell_vector"])
mapping = Int[
    findfirst(==(source), problem.labels)
    for source in layout.canonical_to_source
]
@assert admissible(problem, mapping)
@assert cell_vector(problem, mapping) == candidate

# Both dual-pair orientations realize the same Z3 tensor.  The proof below was
# emitted by the Python/Glucose proposal path; this independent Julia
# implementation reconstructs the complete CNF before replaying it.
mappings = sort([mapping, [mapping[1], mapping[3], mapping[2]]])
@assert length(Set(Tuple.(mappings))) == 2
@assert all(cell_vector(problem, item) == candidate for item in mappings)
completeness = minimizer_completeness_clauses(
    problem, candidate, mappings)
@assert length(completeness) == 21
completeness_proof = [
    "-5 -9 0",
    "d -1 -5 -9 0",
    "-6 -8 0",
    "d -1 -6 -8 0",
    "9 0",
    "0",
]
@assert check_drup_naive(completeness, completeness_proof)
@assert check_drup(completeness, completeness_proof)

# The lexicographic challenge and its variable numbering are reconstructed
# independently from the Python proposer.  This exact count is a compact drift
# tripwire; cross-language proof bytes are exercised by the Python harness.
lex_challenge = strictly_smaller_clauses(problem, candidate)
@assert length(lex_challenge) == 69
lex_proof = [
    "-5 11 0",
    "d -5 -10 11 0",
    "-6 11 0",
    "d -6 -10 11 0",
    "-19 0",
    "5 0",
    "0",
]
@assert check_drup_naive(lex_challenge, lex_proof)
@assert check_drup(lex_challenge, lex_proof)

# The shared-circuit proposition is logically identical but reuses each
# relabeled tensor stage.  These Python/Glucose traces are replayed only after
# Julia has independently rebuilt the compact clauses and variable numbering.
compact_completeness = compact_minimizer_completeness_clauses(
    problem, candidate, mappings)
@assert compact_minimizer_completeness_num_vars(
    problem, candidate) == 33
@assert length(compact_completeness) == 105
compact_completeness_proof = [
    "-5 -18 0",
    "d -5 10 -18 0",
    "-6 -19 0",
    "d -6 13 -19 0",
    "-8 -20 0",
    "d -8 10 -20 0",
    "-9 -21 0",
    "d -9 13 -21 0",
    "-5 -22 0",
    "d -5 14 -22 0",
    "-6 -23 0",
    "d -6 17 -23 0",
    "-8 -24 0",
    "d -8 14 -24 0",
    "-9 -25 0",
    "d -9 17 -25 0",
    "-5 -9 0",
    "d -1 -5 -9 0",
    "-6 -8 0",
    "d -1 -6 -8 0",
    "d -5 18 -26 0",
    "d -6 19 -26 0",
    "d -8 -18 27 0",
    "d -9 -19 27 0",
    "d -5 20 -28 0",
    "d -6 21 -28 0",
    "d -8 20 -29 0",
    "d -9 21 -29 0",
    "d -5 22 -30 0",
    "d -6 23 -30 0",
    "d -8 22 -31 0",
    "d -9 23 -31 0",
    "d -5 -24 32 0",
    "d -6 -25 32 0",
    "d -8 24 -33 0",
    "d -9 25 -33 0",
    "6 0",
    "0",
]
@assert check_drup_naive(
    compact_completeness, compact_completeness_proof)
@assert check_drup(compact_completeness, compact_completeness_proof)

compact_lex_challenge = compact_strictly_smaller_clauses(
    problem, candidate)
@assert compact_strictly_smaller_num_vars(problem, candidate) == 50
@assert length(compact_lex_challenge) == 133
compact_lex_proof = [
    "-5 -18 0",
    "d -5 10 -18 0",
    "-6 -19 0",
    "d -6 13 -19 0",
    "-8 -20 0",
    "d -8 10 -20 0",
    "-9 -21 0",
    "d -9 13 -21 0",
    "-5 -22 0",
    "d -5 14 -22 0",
    "-6 -23 0",
    "d -6 17 -23 0",
    "-8 -24 0",
    "d -8 14 -24 0",
    "-9 -25 0",
    "d -9 17 -25 0",
    "26 35 0",
    "d 26 -34 35 0",
    "44 49 0",
    "d 43 44 45 46 47 48 49 50 0",
    "-8 25 0",
    "8 27 0",
    "27 0",
    "-8 0",
    "0",
]
@assert check_drup_naive(compact_lex_challenge, compact_lex_proof)
@assert check_drup(compact_lex_challenge, compact_lex_proof)

bad_candidate = copy(candidate)
bad_candidate[end] += 1
bad_challenge = strictly_smaller_clauses(problem, bad_candidate)
try
    check_drup_naive(bad_challenge, ["0"])
    error("nonminimal Z3 candidate received a one-line proof")
catch exception
    occursin("not RUP", sprint(showerror, exception)) || rethrow()
end
try
    check_drup(bad_challenge, ["0"])
    error("watched checker accepted a nonminimal Z3 candidate")
catch exception
    occursin("not RUP", sprint(showerror, exception)) || rethrow()
end
for malformed in (
        String[],
        ["1 1 0", "0"],
        ["1 -1 0", "0"],
        ["999999 0", "0"],
        ["0", "d 1 0"])
    for checker in (check_drup_naive, check_drup)
        try
            checker(lex_challenge, malformed)
            error("malformed or out-of-scope DRUP trace was accepted")
        catch exception
            message = sprint(showerror, exception)
            any(occursin(expected, message) for expected in
                ("empty", "duplicate", "tautological", "outside",
                 "does not end")) || rethrow()
        end
    end
end

println("Julia based-ring canonical SAT differential tests: PASS")
