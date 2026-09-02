#!/usr/bin/env julia
"""Build or deeply reopen the fixed constrained-phase Z14 survivor.

This is one narrow exact-invariant execution seam. Numerical refinement and
algebraic recognition remain proposal steps; only the unchanged 239-residual
exact checker accepts the invariant. The output is compiler input, not a
category, identity, novelty, census, or release result.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupInvariantTarget
using .CyclicNearGroupSeedExactification
using .ScientificExactVerifierProgress
using .Solve

const Artifact = CyclicNearGroupInvariantArtifact
const Target = CyclicNearGroupInvariantTarget
const Exactification = CyclicNearGroupSeedExactification

const BRANCH_KEY = "z14-plus-14-p1-q27-c1"
const ANSATZ_KEY =
    "z14-constrained-phase:p1-q27-c1:turns-0-through-5-over-13:sign-1"
const PRODUCER_RULESET = "z14-fixed-constrained-phase-survivor@v1"
const PRECISION_BITS = 8_192
const TARGET_BITS = 1_500
const MAXIMUM_ITERATIONS = 40
const MAXIMUM_RESIDUAL_EVALUATIONS = 2_000
const RECOGNITION_SCHEDULE = [
    (8, 64), (16, 96), (32, 128), (48, 128), (64, 128),
    (96, 128), (128, 128), (192, 128), (256, 128),
]

function fixed_branch()
    only(branch for branch in Target.enumerate_cyclic_near_group_branches(14)
         if Target.branch_key(branch) == BRANCH_KEY)
end

function require_fixed_artifact(validated)
    body = validated.document["body"]
    body["order"] == 14 || error("fixed Z14 artifact order changed")
    body["pairing_parameter"] == 1 ||
        error("fixed Z14 artifact pairing changed")
    body["source_branch"] == BRANCH_KEY ||
        error("fixed Z14 artifact branch changed")
    body["ansatz_key"] == ANSATZ_KEY ||
        error("fixed Z14 artifact ansatz changed")
    body["proposal_origin"] == Dict{String,Any}(
        "producer_kind" => "deterministic_constructor",
        "producer_ruleset" => PRODUCER_RULESET,
    ) || error("fixed Z14 artifact producer changed")
    validated
end

function accuracy_bits(value, label)
    isfinite(value) && value > 0 ||
        error("$label must be finite and positive")
    Int(floor(-log2(value)))
end

function summary(validated; refinement=nothing, reconstruction=nothing)
    body = validated.document["body"]
    result = Dict{String,Any}(
        "schema" =>
            "cyclic-near-group-z14-constrained-survivor-summary@v1-candidate",
        "artifact_id" => validated.document["artifact_id"],
        "source_branch" => body["source_branch"],
        "pairing_parameter" => body["pairing_parameter"],
        "ansatz_key" => body["ansatz_key"],
        "exact_residual_count" =>
            Target.b_equation_denominator(validated.invariants.order),
        "all_exact_residuals_literal_zero" => true,
        "deep_artifact_reopen" => true,
        "compiler_input_complete" => true,
        "complete_F_constructed" => false,
        "general_matrix_pentagon_verifier_executed" => false,
        "category_validity_authority" => false,
        "category_identity_authority" => false,
        "novelty_authority" => false,
        "negative_authority" => false,
        "resume_authority" => false,
        "release_authority" => false,
        "scientific_authority" => false,
    )
    if refinement !== nothing
        result["numerical_refinement"] = Dict{String,Any}(
            "status" => String(refinement.status),
            "iterations" => refinement.iterations,
            "residual_evaluations" => refinement.residual_evaluations,
            "maximum_residual_decimal" => string(refinement.maximum_residual),
            "last_step_norm_decimal" => string(refinement.last_step_norm),
            "diagnostics_have_scientific_authority" => false,
        )
    end
    if reconstruction !== nothing
        result["recognition_parameters"] = Any[
            Any[degree, bits]
            for (degree, bits) in reconstruction.recognition_parameters]
        result["recognition_has_scientific_authority"] = false
    end
    result
end

function build_survivor(path, progress)
    branch = fixed_branch()
    turns = [BigInt(index - 1) // BigInt(13) for index in 1:6]
    refinement = Exactification.refine_cyclic_phase_seed(
        branch, turns;
        self_inverse_sign=1,
        precision_bits=PRECISION_BITS,
        target_bits=TARGET_BITS,
        maximum_iterations=MAXIMUM_ITERATIONS,
        maximum_residual_evaluations=MAXIMUM_RESIDUAL_EVALUATIONS,
        progress=progress)
    residual_bits = accuracy_bits(
        refinement.maximum_residual, "maximum residual")
    step_bits = accuracy_bits(refinement.last_step_norm, "last step norm")
    enclosure_bits = max(64, min(residual_bits, step_bits) - 16)
    reconstruction = Exactification.exactify_b_approximation(
        branch, refinement.approximation;
        precision_bits=PRECISION_BITS,
        enclosure_radius=ldexp(big"1.0", -enclosure_bits),
        recognition_schedule=RECOGNITION_SCHEDULE,
        source_branch=BRANCH_KEY,
        progress=progress)

    # exactify_b_approximation has just returned from the complete exact
    # checker. Serialize and write immediately without replaying the same
    # in-memory values. The load below is the independent persistence replay.
    document = Artifact._build_exact_invariant_artifact_from_current_validation(
        reconstruction.invariants;
        pairing_parameter=branch.pairing_parameter,
        ansatz_key=ANSATZ_KEY,
        producer_kind="deterministic_constructor",
        producer_ruleset=PRODUCER_RULESET)
    Artifact._write_canonical_document(path, document)
    reopened = require_fixed_artifact(
        Artifact.load_exact_invariant_artifact(path; progress=progress))
    reopened.document == document ||
        error("fixed Z14 artifact changed across its atomic write")
    summary(
        reopened; refinement=refinement, reconstruction=reconstruction)
end

function reopen_survivor(path, progress)
    summary(require_fixed_artifact(
        Artifact.load_exact_invariant_artifact(path; progress=progress)))
end

length(ARGS) == 2 || error(
    "usage: cyclic_near_group_z14_constrained_survivor.jl " *
    "(build|reopen) ARTIFACT.json")
mode, path_argument = ARGS
path = abspath(path_argument)
progress = verifier_progress_callback(
    "cyclic_near_group_z14_constrained_survivor",
    mode == "build" ? "FIXED_PHASE_RECONSTRUCTION_AND_REOPEN" :
        "CURRENT_EXACT_ARTIFACT_REOPEN",
    BRANCH_KEY;
    unit_kind="EXACT_CONSTRUCTION_CHECK")

result = if mode == "build"
    build_survivor(path, progress)
elseif mode == "reopen"
    isfile(path) && !islink(path) ||
        error("fixed Z14 artifact is unavailable")
    reopen_survivor(path, progress)
else
    error("fixed Z14 survivor mode must be build or reopen")
end
print(stdout, Solve._cjson(result), "\n")
