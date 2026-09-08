#!/usr/bin/env julia
"""Run or resume only the frozen Z5 seed-to-exact slot stage."""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedProposal.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExperimentArtifact.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedEvaluation.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .CyclicNearGroupSeedEvaluation
using .ScientificExactVerifierProgress
using .Verify

length(ARGS) in (5, 6) || error(
    "usage: cyclic_near_group_seed_evaluation.jl " *
    "start|resume TARGET.json PLAN.json PROPOSAL.json OUTDIR " *
    "[MAXIMUM_NEW_OPERATIONAL_SLOTS]")

mode, target_argument, plan_argument, proposal_argument, output_argument =
    ARGS[1:5]
mode in ("start", "resume") || error("seed evaluation mode is unsupported")
maximum_new_slots = if length(ARGS) == 6
    try
        parse(Int, ARGS[6])
    catch caught
        error("maximum new operational slots is not an integer: " *
            sprint(showerror, caught))
    end
else
    typemax(Int)
end
maximum_new_slots >= 0 ||
    error("maximum new operational slots must be nonnegative")

repository_root = realpath(normpath(joinpath(@__DIR__, "..", "..")))
code_identity = build_repository_code_identity(repository_root, @__DIR__)
target_path = abspath(target_argument)
plan_path = abspath(plan_argument)
proposal_path = abspath(proposal_argument)
all(isfile, (target_path, plan_path, proposal_path)) ||
    error("seed evaluation input is unavailable")
binding_progress = verifier_progress_callback(
    "cyclic_near_group_seed_evaluation",
    mode == "start" ? "FRESH_INPUT_BINDING" : "RESUME_INPUT_REBINDING",
    basename(target_path); unit_kind="PAIRING_PARAMETER")
target = load_equation_target_artifact(
    target_path; progress=binding_progress).document
plan = load_seed_calibration_plan(plan_path, target)
proposal = load_seed_proposal_artifact(
    proposal_path, plan, target).document
arm = proposal["body"]["arm"]
slot_progress = verifier_progress_callback(
    "cyclic_near_group_seed_evaluation",
    mode == "start" ? "FRESH_SEED_TO_EXACT" :
        "LOCAL_COMPLETED_SLOT_RESUME",
    arm * "-z5-calibration"; unit_kind="SEED_SLOT")

result = if mode == "start"
    start_seed_evaluation(
        output_argument, plan, target, proposal;
        repository_root=repository_root,
        code_identity=code_identity,
        maximum_new_slots=maximum_new_slots,
        progress=slot_progress)
else
    resume_seed_evaluation(
        output_argument, plan, target, proposal;
        repository_root=repository_root,
        code_identity=code_identity,
        maximum_new_slots=maximum_new_slots,
        progress=slot_progress)
end
print(stdout, Verify.SpecIO.canonical_json(result.summary), "\n")
