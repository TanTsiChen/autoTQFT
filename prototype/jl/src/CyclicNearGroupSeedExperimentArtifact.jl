"""Frozen two-arm seed-calibration artifacts for the cyclic near-group lane.

The v1 plan is intentionally narrow: the already frozen source-blind `Z5+5`
calibration target, four polar seed slots per branch, zero feedback rounds, and
one common numerical/exact/compiler/verifier route.  Equal slots are only an
experimental control.  They do not set a permanent LLM share, and a stopped or
unsuccessful slot has no negative or completeness meaning.

Seed artifacts contain relative rational weights and phase turns only.  They
cannot contain `b`, F/R coordinates, category verdicts, equivalence results,
external rows, or novelty answers.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupSeedExperimentArtifact

using SHA

using ..CyclicNearGroupInvariantArtifact
using ..CyclicNearGroupInvariantTarget: branch_key
using ..CyclicNearGroupSeedProposal
using ..Verify

export PLAN_SCHEMA,
       PROPOSAL_SCHEMA,
       LLM_RESPONSE_SCHEMA,
       SeedExperimentArtifactRejected,
       build_z5_seed_calibration_plan,
       validate_z5_seed_calibration_plan,
       build_seed_proposal_artifact,
       build_llm_seed_proposal_artifact,
       build_mechanical_seed_proposal_artifact,
       validate_seed_proposal_artifact,
       write_seed_calibration_plan,
       load_seed_calibration_plan,
       write_seed_proposal_artifact,
       load_seed_proposal_artifact

const InvariantArtifact = CyclicNearGroupInvariantArtifact
const SeedProposal = CyclicNearGroupSeedProposal

const PLAN_SCHEMA =
    "cyclic-near-group-seed-calibration-plan@v1-candidate"
const PLAN_ID_PREFIX =
    "cyclic-near-group-seed-calibration-plan-sha256-"
const PROPOSAL_SCHEMA =
    "cyclic-near-group-seed-proposals@v1-candidate"
const LLM_RESPONSE_SCHEMA =
    "cyclic-near-group-seed-llm-response@v1-candidate"
const PROPOSAL_ID_PREFIX =
    "cyclic-near-group-seed-proposals-sha256-"
const _PLAN_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-seed-calibration-plan@v1\0"))
const _PROPOSAL_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-seed-proposals@v1\0"))
const _EXPERIMENT_KEY = "z5-cyclic-near-group-seed-calibration-v1"
const _PLAN_AUTHORITY =
    "bounded_equal_slot_seed_calibration_plan_no_scientific_verdict"
const _PROPOSAL_AUTHORITY =
    "untrusted_polar_seed_proposals_no_solution_or_category_verdict"
const _ARMS = ("mechanical_control", "llm_guided")
const _SLOTS_PER_BRANCH = 4
const _MECHANICAL_RULESET = "cyclic-near-group-polar-control@v1"
const _LLM_IMPORT_RULESET =
    "clean-context-z5-polar-structural-proposal@v1"
const _LLM_PRODUCER_KINDS = Set([
    "main_agent", "untrusted_worker", "human_proposal"])
const _FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_existence_authority",
    "category_identity_authority",
    "solution_family_exhaustion_authority",
    "negative_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "proposal_method_advantage_authority",
    "permanent_proposer_share_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)
const _FIREWALL_FIELDS = (
    "exact_literature_solution_values_available_to_proposer",
    "known_exact_b_values_available_to_proposer",
    "known_complete_category_coordinates_available_to_proposer",
    "external_database_rows_available_to_proposer",
    "post_freeze_comparison_answers_available_to_proposer",
    "solver_or_verifier_feedback_rounds_available_to_proposer",
)
const _PLAN_TOP_FIELDS = Set(["schema", "plan_id", "body"])
const _PROPOSAL_TOP_FIELDS = Set(["schema", "proposal_id", "body"])
const _LLM_RESPONSE_FIELDS = Set(["schema", "branch_seed_sets"])
const _PLAN_BODY_FIELDS = Set([
    "authority", "experiment_key", "target", "arms",
    "equal_seed_slots_per_branch", "total_seed_slots_per_arm",
    "feedback_round_count", "seed_representation", "common_route",
    "measurement_boundary", "interruption_recovery", "source_firewall",
    "authorities",
])
const _TARGET_REF_FIELDS = Set([
    "schema", "artifact_id", "canonical_sha256", "canonical_byte_count",
    "target_role", "target_key", "order", "base_branch_count",
])
const _PROPOSAL_BODY_FIELDS = Set([
    "authority", "experiment_key", "plan_id", "target_artifact_id",
    "arm", "producer", "branch_seed_sets", "proposal_slot_count",
    "source_firewall", "payload_absence", "authorities",
])
const _PRODUCER_FIELDS = Set(["producer_kind", "producer_ruleset"])
const _BRANCH_SET_FIELDS = Set(["branch_key", "seeds"])
const _SEED_FIELDS = Set([
    "slot_ordinal", "seed_key", "weights", "phase_turns"])
const _PAYLOAD_ABSENCE_FIELDS = (
    "b_values_present",
    "f_coordinates_present",
    "r_coordinates_present",
    "category_verdict_present",
    "negative_result_present",
    "equivalence_result_present",
    "external_comparison_result_present",
    "novelty_result_present",
)

struct SeedExperimentArtifactRejected <: Exception
    message::String
end

function Base.showerror(io::IO, error::SeedExperimentArtifactRejected)
    print(io, "cyclic near-group seed experiment artifact: ", error.message)
end

reject(message) =
    throw(SeedExperimentArtifactRejected(String(message)))

function _fields(value, expected, label)
    value isa AbstractDict || reject("$label must be an object")
    all(key isa String for key in keys(value)) ||
        reject("$label keys must be strings")
    Set(keys(value)) == expected || reject("$label field set changed")
    nothing
end

function _plain_string(value, label; maximum=240)
    value isa AbstractString && !isempty(value) &&
        ncodeunits(value) <= maximum ||
        reject("$label must be bounded nonempty text")
    selected = String(value)
    occursin('\0', selected) && reject("$label contains a null byte")
    selected
end

_canonical_bytes(value) =
    Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))

function _content_id(prefix, domain, body)
    prefix * bytes2hex(SHA.sha256(vcat(domain, _canonical_bytes(body))))
end

_false_map(fields) = Dict{String,Any}(field => false for field in fields)

function _target_reference(target)
    validated = InvariantArtifact.validate_equation_target_artifact(target)
    document = validated.document
    body = document["body"]
    body["target_role"] == "calibration" ||
        reject("v1 requires a calibration target")
    body["order"] == 5 || reject("v1 requires the frozen Z5 target")
    body["base_branch_count"] == 12 ||
        reject("v1 requires the twelve-branch Z5 denominator")
    raw = _canonical_bytes(document)
    reference = Dict{String,Any}(
        "schema" => document["schema"],
        "artifact_id" => document["artifact_id"],
        "canonical_sha256" => bytes2hex(SHA.sha256(raw)),
        "canonical_byte_count" => length(raw),
        "target_role" => body["target_role"],
        "target_key" => body["target_key"],
        "order" => body["order"],
        "base_branch_count" => body["base_branch_count"],
    )
    (reference=reference, branches=validated.branches)
end

function _plan_body(target)
    selected = _target_reference(target)
    branch_count = length(selected.branches)
    Dict{String,Any}(
        "authority" => _PLAN_AUTHORITY,
        "experiment_key" => _EXPERIMENT_KEY,
        "target" => selected.reference,
        "arms" => collect(_ARMS),
        "equal_seed_slots_per_branch" => _SLOTS_PER_BRANCH,
        "total_seed_slots_per_arm" => branch_count * _SLOTS_PER_BRANCH,
        "feedback_round_count" => 0,
        "seed_representation" => Dict{String,Any}(
            "profile" => "normalized-polar-direction@v1",
            "proposer_controls" =>
                "relative_nonnegative_weights_and_rational_phase_turns",
            "unknown_coordinate_scope" => "b(1)_through_b(n-1)",
            "b_zero_fixed_by_exact_equation" => true,
            "autocorrelation_x0_energy_normalized_by_common_boundary" => true,
        ),
        "common_route" => Dict{String,Any}(
            "numerical_solver_ruleset" =>
                "deterministic-central-finite-difference-damped-least-squares@v1",
            "initial_damping_decimal" => "1e-6",
            "coarse_precision_bits" => 256,
            "coarse_target_bits" => 72,
            "coarse_maximum_iterations" => 80,
            "coarse_maximum_residual_evaluations" => 1_500,
            "fine_precision_bits" => 1_024,
            "fine_target_bits" => 240,
            "fine_maximum_iterations" => 30,
            "fine_maximum_residual_evaluations" => 1_000,
            "fine_stage_requires_coarse_convergence" => true,
            "recognition_enclosure_radius_power_of_two" => -210,
            "recognition_schedule" => Any[
                [4, 32], [8, 64], [16, 64], [24, 96], [32, 128]],
            "all_exact_b_residuals_must_be_literal_zero" => true,
            "complete_f_compilation_required" => true,
            "general_matrix_pentagon_verification_required" => true,
            "fusion_only_target_requires_r_coordinates" => false,
        ),
        "measurement_boundary" => Dict{String,Any}(
            "complete_terminal_presentation" =>
                "exact_invariants_plus_complete_NF_plus_PROVED_matrix_pentagon",
            "proposal_slots_reported_separately_from_solver_resources" => true,
            "residual_evaluations_reported_per_slot" => true,
            "exact_duplicate_presentations_reported" => true,
            "distinct_category_yield_requires_later_equivalence" => true,
            "stopped_or_unsuccessful_slot_has_negative_meaning" => false,
            "equal_slots_set_permanent_llm_share" => false,
            "clean_context_llm_response_required" => true,
        ),
        "interruption_recovery" => Dict{String,Any}(
            "scope" => "completed_seed_to_exact_slot_only",
            "partial_numerical_state_reused" => false,
            "complete_f_or_verified_category_used_as_resume_input" => false,
            "published_or_database_artifact_used_as_resume_input" => false,
            "exact_plan_target_proposal_code_runtime_binding_required" => true,
            "changed_binding_action" => "reject_resume_and_start_fresh",
            "checkpoint_has_scientific_or_negative_authority" => false,
        ),
        "source_firewall" => _false_map(_FIREWALL_FIELDS),
        "authorities" => _false_map(_FALSE_AUTHORITIES),
    )
end

"""Build the fixed four-plus-four-per-branch Z5 calibration plan."""
function build_z5_seed_calibration_plan(target)
    body = _plan_body(target)
    Dict{String,Any}(
        "schema" => PLAN_SCHEMA,
        "plan_id" => _content_id(
            PLAN_ID_PREFIX, _PLAN_DOMAIN, body),
        "body" => body,
    )
end

"""Re-derive the complete fixed plan from its target."""
function validate_z5_seed_calibration_plan(document, target)
    _fields(document, _PLAN_TOP_FIELDS, "plan")
    document["schema"] == PLAN_SCHEMA || reject("plan schema changed")
    document["plan_id"] isa String || reject("plan ID is not text")
    body = document["body"]
    _fields(body, _PLAN_BODY_FIELDS, "plan body")
    _fields(body["target"], _TARGET_REF_FIELDS, "plan target")
    body == _plan_body(target) ||
        reject("plan differs from the fixed Z5 calibration policy")
    document["plan_id"] == _content_id(
        PLAN_ID_PREFIX, _PLAN_DOMAIN, body) ||
        reject("plan ID does not bind its body")
    document
end

function _bounded_integer(value, label)
    value isa Integer && !(value isa Bool) ||
        reject("$label must be an integer")
    abs(BigInt(value)) <= 1_000_000 ||
        reject("$label exceeds the bounded seed payload")
    Int(value)
end

function _encode_rational(value::Rational{BigInt})
    numerator_value = _bounded_integer(numerator(value), "numerator")
    denominator_value = _bounded_integer(denominator(value), "denominator")
    [numerator_value, denominator_value]
end

function _decode_rational(value, label)
    value isa AbstractVector && length(value) == 2 ||
        reject("$label must be a rational pair")
    numerator_value = _bounded_integer(value[1], "$label numerator")
    denominator_value = _bounded_integer(value[2], "$label denominator")
    denominator_value > 0 || reject("$label denominator must be positive")
    selected = BigInt(numerator_value) // BigInt(denominator_value)
    _encode_rational(selected) == value ||
        reject("$label is not canonically reduced")
    selected
end

function _direction_document(direction, slot_ordinal)
    Dict{String,Any}(
        "slot_ordinal" => slot_ordinal,
        "seed_key" => direction.seed_key,
        "weights" => [_encode_rational(value) for value in direction.weights],
        "phase_turns" =>
            [_encode_rational(value) for value in direction.phase_turns],
    )
end

function _decode_direction(document, branch, slot_ordinal)
    _fields(document, _SEED_FIELDS, "seed direction")
    document["slot_ordinal"] == slot_ordinal ||
        reject("seed slot ordinal changed")
    key = _plain_string(document["seed_key"], "seed key"; maximum=160)
    weights = document["weights"]
    phases = document["phase_turns"]
    weights isa AbstractVector && phases isa AbstractVector ||
        reject("seed weights and phases must be arrays")
    direction = SeedProposal.PolarSeedDirection(
        key,
        Rational{BigInt}[
            _decode_rational(value, "weight") for value in weights],
        Rational{BigInt}[
            _decode_rational(value, "phase turn") for value in phases],
    )
    SeedProposal.validate_polar_seed_direction(branch, direction)
end

function _proposal_body(
        plan, target, arm, producer_kind, producer_ruleset,
        directions_by_branch)
    validated_plan = validate_z5_seed_calibration_plan(plan, target)
    selected_target = _target_reference(target)
    arm in _ARMS || reject("proposal arm is unsupported")
    producer = _plain_string(producer_kind, "producer kind")
    ruleset = _plain_string(producer_ruleset, "producer ruleset")
    if arm == "mechanical_control"
        producer == "deterministic_constructor" ||
            reject("mechanical arm producer changed")
        ruleset == _MECHANICAL_RULESET ||
            reject("mechanical arm ruleset changed")
    else
        producer in _LLM_PRODUCER_KINDS ||
            reject("LLM-guided producer kind is unsupported")
    end
    directions_by_branch isa AbstractDict ||
        reject("branch directions must be a mapping")
    expected_keys = [branch_key(branch) for branch in selected_target.branches]
    all(key isa String for key in keys(directions_by_branch)) ||
        reject("branch direction keys must be strings")
    Set(keys(directions_by_branch)) == Set(expected_keys) ||
        reject("branch direction denominator changed")

    branch_sets = Any[]
    for (branch, key) in zip(selected_target.branches, expected_keys)
        directions = directions_by_branch[key]
        directions isa AbstractVector &&
            length(directions) == _SLOTS_PER_BRANCH ||
            reject("each branch must contain four seed slots")
        checked = SeedProposal.PolarSeedDirection[
            SeedProposal.validate_polar_seed_direction(branch, direction)
            for direction in directions]
        length(unique(direction.seed_key for direction in checked)) ==
            _SLOTS_PER_BRANCH || reject("branch seed keys are not unique")
        length(unique((direction.weights, direction.phase_turns)
                      for direction in checked)) == _SLOTS_PER_BRANCH ||
            reject("branch seed directions are not distinct")
        push!(branch_sets, Dict{String,Any}(
            "branch_key" => key,
            "seeds" => Any[
                _direction_document(direction, ordinal)
                for (ordinal, direction) in enumerate(checked)],
        ))
    end
    Dict{String,Any}(
        "authority" => _PROPOSAL_AUTHORITY,
        "experiment_key" => _EXPERIMENT_KEY,
        "plan_id" => validated_plan["plan_id"],
        "target_artifact_id" => selected_target.reference["artifact_id"],
        "arm" => arm,
        "producer" => Dict{String,Any}(
            "producer_kind" => producer,
            "producer_ruleset" => ruleset,
        ),
        "branch_seed_sets" => branch_sets,
        "proposal_slot_count" =>
            length(branch_sets) * _SLOTS_PER_BRANCH,
        "source_firewall" => _false_map(_FIREWALL_FIELDS),
        "payload_absence" => _false_map(_PAYLOAD_ABSENCE_FIELDS),
        "authorities" => _false_map(_FALSE_AUTHORITIES),
    )
end

function _decode_branch_seed_sets(rows, branches, label)
    rows isa AbstractVector && length(rows) == length(branches) ||
        reject("$label branch denominator changed")
    recovered = Dict{String,Vector{SeedProposal.PolarSeedDirection}}()
    for (row, branch) in zip(rows, branches)
        _fields(row, _BRANCH_SET_FIELDS, "$label branch seed set")
        key = branch_key(branch)
        row["branch_key"] == key || reject("$label branch order changed")
        seeds = row["seeds"]
        seeds isa AbstractVector && length(seeds) == _SLOTS_PER_BRANCH ||
            reject("$label branch seed slot count changed")
        directions = SeedProposal.PolarSeedDirection[
            _decode_direction(seed, branch, ordinal)
            for (ordinal, seed) in enumerate(seeds)]
        length(unique(direction.seed_key for direction in directions)) ==
            _SLOTS_PER_BRANCH || reject("$label seed keys are not unique")
        length(unique((direction.weights, direction.phase_turns)
                      for direction in directions)) == _SLOTS_PER_BRANCH ||
            reject("$label seed directions are not distinct")
        recovered[key] = directions
    end
    recovered
end

"""Build one complete, still-untrusted arm payload."""
function build_seed_proposal_artifact(
        plan, target;
        arm,
        producer_kind,
        producer_ruleset,
        directions_by_branch)
    arm isa AbstractString || reject("proposal arm must be text")
    body = _proposal_body(
        plan, target, String(arm), producer_kind, producer_ruleset,
        directions_by_branch)
    document = Dict{String,Any}(
        "schema" => PROPOSAL_SCHEMA,
        "proposal_id" => _content_id(
            PROPOSAL_ID_PREFIX, _PROPOSAL_DOMAIN, body),
        "body" => body,
    )
    validate_seed_proposal_artifact(document, plan, target).document
end

"""Wrap one untrusted clean-context response in the fixed LLM arm contract.

This checks only exact response bytes and the bounded direction denominator.
Whether the producing context was actually clean is an operational condition,
not an authority inferred by this importer.
"""
function build_llm_seed_proposal_artifact(response, plan, target)
    _fields(response, _LLM_RESPONSE_FIELDS, "LLM response")
    response["schema"] == LLM_RESPONSE_SCHEMA ||
        reject("LLM response schema changed")
    selected_target = _target_reference(target)
    directions = _decode_branch_seed_sets(
        response["branch_seed_sets"], selected_target.branches,
        "LLM response")
    build_seed_proposal_artifact(
        plan, target;
        arm="llm_guided",
        producer_kind="main_agent",
        producer_ruleset=_LLM_IMPORT_RULESET,
        directions_by_branch=directions)
end

"""Build the fixed deterministic control payload."""
function build_mechanical_seed_proposal_artifact(plan, target)
    selected_target = _target_reference(target)
    directions = Dict{String,Any}(
        branch_key(branch) =>
            SeedProposal.mechanical_polar_seed_directions(branch)
        for branch in selected_target.branches)
    build_seed_proposal_artifact(
        plan, target;
        arm="mechanical_control",
        producer_kind="deterministic_constructor",
        producer_ruleset=_MECHANICAL_RULESET,
        directions_by_branch=directions)
end

"""Validate a full arm denominator and recover typed directions."""
function validate_seed_proposal_artifact(document, plan, target)
    _fields(document, _PROPOSAL_TOP_FIELDS, "proposal artifact")
    document["schema"] == PROPOSAL_SCHEMA ||
        reject("proposal schema changed")
    document["proposal_id"] isa String ||
        reject("proposal ID is not text")
    body = document["body"]
    _fields(body, _PROPOSAL_BODY_FIELDS, "proposal body")
    body["authority"] == _PROPOSAL_AUTHORITY ||
        reject("proposal authority changed")
    body["experiment_key"] == _EXPERIMENT_KEY ||
        reject("proposal experiment changed")
    validated_plan = validate_z5_seed_calibration_plan(plan, target)
    body["plan_id"] == validated_plan["plan_id"] ||
        reject("proposal plan binding changed")
    selected_target = _target_reference(target)
    body["target_artifact_id"] ==
        selected_target.reference["artifact_id"] ||
        reject("proposal target binding changed")
    arm = body["arm"]
    arm in _ARMS || reject("proposal arm is unsupported")
    producer = body["producer"]
    _fields(producer, _PRODUCER_FIELDS, "proposal producer")
    producer_kind = _plain_string(
        producer["producer_kind"], "producer kind")
    producer_ruleset = _plain_string(
        producer["producer_ruleset"], "producer ruleset")
    if arm == "mechanical_control"
        producer_kind == "deterministic_constructor" &&
            producer_ruleset == _MECHANICAL_RULESET ||
            reject("mechanical proposal origin changed")
    else
        producer_kind in _LLM_PRODUCER_KINDS ||
            reject("LLM proposal origin changed")
    end
    body["proposal_slot_count"] ==
        length(selected_target.branches) * _SLOTS_PER_BRANCH ||
        reject("proposal slot denominator changed")
    body["source_firewall"] == _false_map(_FIREWALL_FIELDS) ||
        reject("proposal source firewall changed")
    body["payload_absence"] == _false_map(_PAYLOAD_ABSENCE_FIELDS) ||
        reject("proposal gained forbidden payload")
    body["authorities"] == _false_map(_FALSE_AUTHORITIES) ||
        reject("proposal gained authority")

    recovered = _decode_branch_seed_sets(
        body["branch_seed_sets"], selected_target.branches, "proposal")
    if arm == "mechanical_control"
        for branch in selected_target.branches
            key = branch_key(branch)
            expected = SeedProposal.mechanical_polar_seed_directions(branch)
            recovered[key] == expected ||
                reject("mechanical proposal differs from its constructor")
        end
    end
    document["proposal_id"] == _content_id(
        PROPOSAL_ID_PREFIX, _PROPOSAL_DOMAIN, body) ||
        reject("proposal ID does not bind its body")
    (document=document, directions_by_branch=recovered)
end

function write_seed_calibration_plan(path, document, target)
    validated = validate_z5_seed_calibration_plan(document, target)
    InvariantArtifact._write_canonical_document(path, validated)
end

function load_seed_calibration_plan(path, target)
    document = InvariantArtifact._load_canonical_document(path)
    validate_z5_seed_calibration_plan(document, target)
end

function write_seed_proposal_artifact(path, document, plan, target)
    validated = validate_seed_proposal_artifact(
        document, plan, target).document
    InvariantArtifact._write_canonical_document(path, validated)
end

function load_seed_proposal_artifact(path, plan, target)
    document = InvariantArtifact._load_canonical_document(path)
    validate_seed_proposal_artifact(document, plan, target)
end

end
