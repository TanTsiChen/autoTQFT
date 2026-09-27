#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalIntegration.jl"))
using .BasedRingCanonicalSAT
using .BasedRingCanonicalIntegration

function expect_rejected(action)
    try
        action()
    catch
        return
    end
    error("invalid canonical integration behavior was accepted")
end

z3_rows = Any[
    ["1", "1", "1", 1],
    ["1", "a", "a", 1],
    ["1", "b", "b", 1],
    ["a", "1", "a", 1],
    ["b", "1", "b", 1],
    ["a", "a", "b", 1],
    ["a", "b", "1", 1],
    ["b", "a", "1", 1],
    ["b", "b", "a", 1],
]
problem = prepare_problem(["1", "a", "b"], "1", z3_rows)
minimizers = [Int[1, 2, 3], Int[1, 3, 2]]
candidate = cell_vector(problem, minimizers[1])
payload = canonical_payload(
    problem, candidate, minimizers[2], minimizers)

context = normalized_context(
    problem, candidate, minimizers;
    canonical_payload = payload)
context["selector"] == "legacy-exhaustive-primary@v1" ||
    error("legacy primary selector changed")
context["canonical_to_source_labels"] == ["1", "a", "b"] ||
    error("legacy primary does not reproduce exhaustive order")
context["canonical_label_image_permutations"] == [
    ["1", "2", "3"], ["1", "3", "2"]] ||
    error("complete canonical automorphism action changed")

# The evidence-local primary may be either minimizer; normalized context is
# independent of that choice because it is reconstructed from the full set.
for primary in minimizers
    canonical_payload(problem, candidate, primary, minimizers) == payload ||
        error("canonical payload depends on evidence-local primary")
end

# The complete list itself must remain canonical, so reordered input is
# rejected rather than allowing producer order to control normalization.
expect_rejected(() -> normalized_context(
    problem, candidate, reverse(minimizers);
    canonical_payload = payload))

expect_rejected(() -> normalized_context(
    problem, candidate, minimizers[1:1];
    canonical_payload = payload))

println("based-ring canonical integration independent Julia tests: PASS")
