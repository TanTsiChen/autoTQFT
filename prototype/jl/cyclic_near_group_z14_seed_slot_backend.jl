#!/usr/bin/env julia
"""One exact Z14 seed slot behind the Python-owned process boundary."""

using SHA

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupSeedProposal.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExperimentArtifact.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupSeedEvaluation.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupInvariantTarget
using .CyclicNearGroupSeedEvaluation
using .CyclicNearGroupSeedProposal
using .ScientificExactVerifierProgress
using .Verify

const Evaluation = CyclicNearGroupSeedEvaluation
const REQUEST_SCHEMA =
    "cyclic-near-group-z14-seed-slot-request@v1-candidate"
const REQUEST_PREFIX =
    "cyclic-near-group-z14-seed-slot-request-sha256-"
const REQUEST_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-z14-seed-slot-request@v1\0"))
const OUTCOME_SCHEMA =
    "cyclic-near-group-z14-seed-slot-outcome@v1-candidate"
const OUTCOME_PREFIX =
    "cyclic-near-group-z14-seed-slot-outcome-sha256-"
const OUTCOME_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-z14-seed-slot-outcome@v1\0"))
const RECEIPT_SCHEMA =
    "cyclic-near-group-z14-seed-slot-reopen-receipt@v1-candidate"
const TARGET_ID =
    "cyclic-near-group-equation-target-sha256-" *
    "4a53ae33fa979b62cdc425f84df8ca9173c92a63460fabd51a8ce4c13883763e"
const PLAN_ID =
    "cyclic-near-group-z14-seed-trial-plan-sha256-" *
    "f6c3cbb4c4bc34d0a4c5b99601a4c3e4e4eef5b9b7ba01768e4b47ddf0cebcd4"
const PROPOSAL_ID =
    "cyclic-near-group-z14-seed-proposals-sha256-" *
    "e6e5aa56bcc870113b29cc4787749cfc15c6903b015864e507ca0a76648bf2b3"

canonical_bytes(value) = Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))
reject(message) = error("Z14 seed-slot backend: " * String(message))
content_id(prefix, domain, body) = prefix * bytes2hex(
    SHA.sha256(vcat(domain, canonical_bytes(body))))

function load_canonical(path, label)
    selected = abspath(String(path))
    isfile(selected) && !islink(selected) ||
        reject("$label must be a direct file")
    raw = read(selected)
    document = Verify.load_spec_document(selected)
    raw == canonical_bytes(document) || reject("$label is not canonical")
    document, raw
end

function validate_reference(reference, raw, expected_id, label)
    Set(keys(reference)) ==
        Set(["artifact_id", "canonical_sha256", "canonical_byte_count"]) ||
        reject("$label reference fields changed")
    reference["artifact_id"] == expected_id || reject("$label identity changed")
    length(raw) == reference["canonical_byte_count"] &&
        bytes2hex(SHA.sha256(raw)) == reference["canonical_sha256"] ||
        reject("$label bytes changed")
end

function validate_request(path, target_path, plan_path, proposal_path)
    request, _ = load_canonical(path, "request")
    Set(keys(request)) == Set(["schema", "request_id", "body"]) ||
        reject("request fields changed")
    request["schema"] == REQUEST_SCHEMA || reject("request schema changed")
    body = request["body"]
    Set(keys(body)) == Set([
        "authority", "target", "plan", "proposal", "global_ordinal",
        "backend_binding", "interruption_recovery", "authorities"]) ||
        reject("request body fields changed")
    body["authority"] ==
        "python_owned_single_z14_seed_slot_no_scientific_verdict" ||
        reject("request authority changed")
    ordinal = body["global_ordinal"]
    ordinal isa Integer && !(ordinal isa Bool) && 1 <= ordinal <= 144 ||
        reject("request slot ordinal changed")
    body["authorities"] == seed_evaluation_false_authorities() ||
        reject("request gained authority")
    backend = body["backend_binding"]
    backend isa AbstractDict &&
        get(backend, "profile", nothing) ==
            "julia-z14-seed-exact-kernel-process@v1" ||
        reject("request backend binding changed")
    recovery = body["interruption_recovery"]
    recovery == Dict{String,Any}(
        "scope" => "same_complete_seed_to_exact_slot_only",
        "partial_numerical_state_reused" => false,
        "complete_f_or_verified_category_used_as_resume_input" => false,
        "published_or_database_artifact_used_as_resume_input" => false,
        "changed_binding_action" => "reject_resume_and_start_fresh") ||
        reject("request recovery boundary changed")
    request["request_id"] ==
        content_id(REQUEST_PREFIX, REQUEST_DOMAIN, body) ||
        reject("request ID changed")
    target, target_raw = load_canonical(target_path, "target")
    plan, plan_raw = load_canonical(plan_path, "plan")
    proposal, proposal_raw = load_canonical(proposal_path, "proposal")
    validate_reference(body["target"], target_raw, TARGET_ID, "target")
    validate_reference(body["plan"], plan_raw, PLAN_ID, "plan")
    validate_reference(
        body["proposal"], proposal_raw, PROPOSAL_ID, "proposal")
    target["artifact_id"] == TARGET_ID && plan["plan_id"] == PLAN_ID &&
        proposal["proposal_id"] == PROPOSAL_ID ||
        reject("selected input identity changed")
    request, target, plan, proposal, Int(ordinal)
end

decode(values) = Rational{BigInt}[
    BigInt(value[1]) // BigInt(value[2]) for value in values]

function validated_inputs(target, plan, proposal)
    target_result = validate_equation_target_artifact(target)
    branches = target_result.branches
    length(branches) == 36 || reject("target branch denominator changed")
    directions = Dict{String,Any}()
    sets = proposal["body"]["branch_seed_sets"]
    length(sets) == 36 || reject("proposal branch denominator changed")
    for (branch, encoded) in zip(branches, sets)
        key = branch_key(branch)
        encoded["branch_key"] == key || reject("proposal branch order changed")
        expected = mechanical_polar_seed_directions(branch)
        length(encoded["seeds"]) == 4 ||
            reject("proposal seed denominator changed")
        for (index, row) in enumerate(encoded["seeds"])
            direction = PolarSeedDirection(
                row["seed_key"], decode(row["weights"]),
                decode(row["phase_turns"]))
            row["slot_ordinal"] == index &&
                validate_polar_seed_direction(branch, direction) ==
                    expected[index] ||
                reject("proposal direction changed")
        end
        directions[key] = expected
    end
    (
        target=target_result.document,
        branches=branches,
        plan=plan,
        proposal=proposal,
        directions=directions,
    )
end

function request_run(request)
    Dict{String,Any}(
        "run_id" => request["request_id"],
        "body" => Dict{String,Any}("arm" => "mechanical_control"))
end

z14_ansatz_key(_run, row) =
    "z14-mechanical-trial:$(row.branch_key):slot-$(row.slot_ordinal)"

function outcome_from_checkpoint(checkpoint, request_id)
    body = deepcopy(checkpoint["body"])
    pop!(body, "run_id") == request_id || reject("checkpoint request changed")
    body["request_id"] = request_id
    Dict{String,Any}(
        "schema" => OUTCOME_SCHEMA,
        "outcome_id" => content_id(OUTCOME_PREFIX, OUTCOME_DOMAIN, body),
        "body" => body)
end

function validate_outcome(outcome, request, validated)
    Set(keys(outcome)) == Set(["schema", "outcome_id", "body"]) ||
        reject("outcome fields changed")
    outcome["schema"] == OUTCOME_SCHEMA || reject("outcome schema changed")
    body = deepcopy(outcome["body"])
    pop!(body, "request_id") == request["request_id"] ||
        reject("outcome request changed")
    body["run_id"] = request["request_id"]
    validate_validated_seed_slot_body(
        body, request_run(request), validated;
        ansatz_key_builder=z14_ansatz_key)
    outcome["outcome_id"] ==
        content_id(OUTCOME_PREFIX, OUTCOME_DOMAIN, outcome["body"]) ||
        reject("outcome ID changed")
    outcome
end

function write_new(path, document)
    CyclicNearGroupInvariantArtifact._write_canonical_document(
        abspath(String(path)), document)
end

function progress_callback(request)
    ScientificExactVerifierProgress._verifier_progress_callback(
        "cyclic_near_group_z14_seed_slot", request["request_id"],
        "slot-" * string(request["body"]["global_ordinal"]);
        unit_kind="SEED_SLOT",
        observed_initial_interval_ns=UInt64(300_000_000_000),
        observed_maximum_interval_ns=UInt64(1_800_000_000_000))
end

function evaluate(paths, output_path)
    request, target, plan, proposal, ordinal = validate_request(paths...)
    validated = validated_inputs(target, plan, proposal)
    progress = progress_callback(request)
    checkpoint = evaluate_validated_seed_slot_checkpoint(
        request_run(request), validated, ordinal;
        progress=progress, ansatz_key_builder=z14_ansatz_key)
    outcome = outcome_from_checkpoint(checkpoint, request["request_id"])
    validate_outcome(outcome, request, validated)
    write_new(output_path, outcome)
end

function validate_reopen(paths, outcome_path, receipt_path)
    request, target, plan, proposal, _ = validate_request(paths...)
    validated = validated_inputs(target, plan, proposal)
    outcome, _ = load_canonical(outcome_path, "outcome")
    validate_outcome(outcome, request, validated)
    write_new(receipt_path, Dict{String,Any}(
        "schema" => RECEIPT_SCHEMA,
        "request_id" => request["request_id"],
        "outcome_id" => outcome["outcome_id"],
        "deep_reopen_passed" => true,
        "scientific_authority" => false,
        "execution_authority" => false,
        "resume_authority" => false,
        "standalone_authority" => false))
end

if length(ARGS) == 6 && ARGS[1] == "evaluate"
    evaluate(Tuple(ARGS[2:5]), ARGS[6])
elseif length(ARGS) == 7 && ARGS[1] == "validate"
    validate_reopen(Tuple(ARGS[2:5]), ARGS[6], ARGS[7])
else
    error(
        "usage: cyclic_near_group_z14_seed_slot_backend.jl " *
        "evaluate|validate REQUEST TARGET PLAN PROPOSAL OUTCOME [RECEIPT]")
end
