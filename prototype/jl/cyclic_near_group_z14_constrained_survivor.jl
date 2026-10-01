#!/usr/bin/env julia
"""Complete one exact Z14 source branch through the shared target/writer.

Both sign strata and every source residual remain checked. This emits compiler
inputs, not categories, equivalence, novelty or a resumable partial state.
The obsolete fixed numerical-survivor producer is retained only in Git history;
the general refinement/exactification kernels and strict source reader remain.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "CoefficientFields.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupInvariantTarget
using .ScientificExactVerifierProgress
using .SpecIO

const Artifact = CyclicNearGroupInvariantArtifact
const Target = CyclicNearGroupInvariantTarget

const BRANCH_KEY = "z14-plus-14-p1-q27-c1"
function fixed_branch()
    only(branch for branch in Target.enumerate_cyclic_near_group_branches(14)
         if Target.branch_key(branch) == BRANCH_KEY)
end

function complete_branch(directory, progress; branch=fixed_branch())
    ispath(directory) && error("source output directory must be fresh")
    key = Target.branch_key(branch)
    fixed = key == BRANCH_KEY
    solutions = Target.complete_z14_branch(branch; progress=progress)
    mkdir(directory)
    artifacts = Dict{String,Any}[]
    for (ordinal, b) in enumerate(solutions)
        invariants = (order=branch.order, multiplicity=branch.multiplicity,
            delta=branch.delta, pairing=branch.pairing, a=branch.a, b=b,
            c=branch.c, source_branch=key)
        document = Artifact.encode_exact_invariant_artifact(invariants;
            pairing_parameter=branch.pairing_parameter,
            ansatz_key=fixed ? "fixed-source-quadratic-root-$ordinal" :
                "source-quadratic-root-$ordinal",
            producer_kind="exact_solver",
            producer_ruleset=fixed ? "cyclic-near-group-fixed-z14-source-completion@v1" :
                "cyclic-near-group-z14-source-completion@v1")
        file = "root-$ordinal.json"
        Artifact.write_exact_invariant_artifact(joinpath(directory, file), document;
            progress=progress, coefficient_arithmetic=:relative_field)
        push!(artifacts, Dict("file" => file, "artifact_id" => document["artifact_id"]))
    end
    Dict("source_branch" => key, "artifacts" => artifacts,
        "source_solution_count" => length(solutions), "sign_strata_checked" => [0, 1],
        "source_equations_per_solution" => Target.b_equation_denominator(branch.order),
        "complete_category_emitted" => false, "category_validity_authority" => false)
end

length(ARGS) in (2, 3) && first(ARGS) == "complete" || error(
    "usage: cyclic_near_group_z14_constrained_survivor.jl " *
    "complete FRESH_DIRECTORY [BRANCH_KEY]")
path_argument = ARGS[2]
branch = length(ARGS) == 3 ? only(row for row in
    Target.enumerate_cyclic_near_group_branches(14) if Target.branch_key(row) == ARGS[3]) :
    fixed_branch()
path = abspath(path_argument)
progress = verifier_progress_callback(
    "cyclic_near_group_z14_constrained_survivor",
    "EXACT_SOURCE_COMPLETION",
    Target.branch_key(branch);
    unit_kind="EXACT_CONSTRUCTION_CHECK")
result = complete_branch(path, progress; branch=branch)
print(stdout, SpecIO.canonical_json(result), "\n")
