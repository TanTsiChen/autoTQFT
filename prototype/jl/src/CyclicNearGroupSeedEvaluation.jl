"""Read completed historical Z5 seed evaluations and check every exact source.

This owner no longer starts or resumes the closed fixed calibration. Recorded
code identity binds its historical run, never today's engine. All slots,
including numerical misses and duplicate exact occurrences, remain required.
An exact source is not a complete category; later construction and verification
retain their own owners. No historical numerical miss proves nonexistence.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupSeedEvaluation

using SHA

using ..CyclicNearGroupInvariantArtifact
using ..CyclicNearGroupInvariantTarget: branch_key, b_equation_denominator
using ..CyclicNearGroupSeedExperimentArtifact
using ..Verify

export RUN_SCHEMA,
       CHECKPOINT_SCHEMA,
       SeedEvaluationRejected,
       validate_seed_evaluation_run,
       validate_seed_slot_checkpoint,
       reopen_completed_seed_evaluation

const InvariantArtifact = CyclicNearGroupInvariantArtifact
const Experiment = CyclicNearGroupSeedExperimentArtifact

const RUN_SCHEMA = "cyclic-near-group-seed-evaluation-run@v1-candidate"
const RUN_ID_PREFIX = "cyclic-near-group-seed-evaluation-run-sha256-"
const CHECKPOINT_SCHEMA =
    "cyclic-near-group-seed-slot-checkpoint@v1-candidate"
const CHECKPOINT_ID_PREFIX =
    "cyclic-near-group-seed-slot-checkpoint-sha256-"
const COORDINATE_KEY_PREFIX =
    "cyclic-near-group-exact-invariant-coordinates-sha256-"
const _RUN_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-seed-evaluation-run@v1\0"))
const _CHECKPOINT_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-seed-slot-checkpoint@v1\0"))
const _COORDINATE_DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-exact-invariant-coordinates@v1\0"))
const _RUN_AUTHORITY =
    "local_seed_to_exact_work_plan_no_scientific_or_lifecycle_authority"
const _CHECKPOINT_AUTHORITY =
    "local_completed_seed_to_exact_slot_no_category_or_negative_authority"
const _RUN_FILE = "run.json"
const _SLOTS_DIRECTORY = "slots"
const _CODE_IDENTITY_PROFILE =
    "clean-julia-source-closure-runtime@v2"
const _SOURCE_IDENTITY_SCOPE = "prototype/jl/src/*.jl"
const _NUMERICAL_STATUSES = Set([
    "CONVERGED", "STALLED", "ITERATION_LIMIT", "EVALUATION_LIMIT"])
const _TERMINAL_STATES = Set([
    "COARSE_NUMERICAL_MISS",
    "FINE_NUMERICAL_MISS",
    "EXACTIFICATION_REJECTED",
    "EXACT_INVARIANT_RECONSTRUCTED",
])
const _FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_existence_authority",
    "category_identity_authority",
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
const _RUN_TOP_FIELDS = Set(["schema", "run_id", "body"])
const _RUN_BODY_FIELDS = Set([
    "authority", "experiment_key", "target_artifact_id", "plan_id",
    "proposal_id", "arm", "code_identity", "slot_denominator",
    "slot_order", "storage_role", "interruption_recovery", "authorities",
])
const _CODE_FIELDS = Set([
    "profile", "source_scope", "source_file_count",
    "source_closure_sha256", "julia_version", "operating_system",
    "architecture", "project_sha256", "manifest_sha256",
    "clean_repository_required",
])
const _RUN_RECOVERY_FIELDS = Set([
    "scope", "partial_numerical_state_reused",
    "complete_f_or_verified_category_used_as_resume_input",
    "published_or_database_artifact_used_as_resume_input",
    "binding_drift_action", "completed_checkpoint_revalidated_before_reuse",
])
const _CHECKPOINT_TOP_FIELDS = Set([
    "schema", "checkpoint_id", "body"])
const _CHECKPOINT_BODY_FIELDS = Set([
    "authority", "run_id", "target_artifact_id", "plan_id",
    "proposal_id", "arm", "global_ordinal", "branch_key",
    "slot_ordinal", "seed_key", "terminal_state", "coarse_refinement",
    "fine_refinement", "exactification", "total_residual_evaluations",
    "partial_numerical_state_persisted",
    "complete_f_or_verified_category_used_as_resume_input",
    "published_or_database_artifact_used_as_resume_input", "authorities",
])
const _REFINEMENT_FIELDS = Set([
    "status", "precision_bits", "iterations", "residual_evaluations",
    "jacobian_builds", "accepted_steps", "residual_norm_decimal",
    "maximum_residual_decimal", "last_step_norm_decimal",
    "diagnostics_have_scientific_or_negative_authority",
])
const _EXACTIFICATION_FIELDS = Set([
    "status", "recognition_parameters", "exact_residual_count",
    "all_exact_residuals_literal_zero", "exact_invariant_coordinate_key",
    "coordinate_key_is_category_identity", "exact_invariant_artifact",
    "rejection_has_negative_meaning",
])

struct SeedEvaluationRejected <: Exception
    message::String
end

function Base.showerror(io::IO, error::SeedEvaluationRejected)
    print(io, "cyclic near-group seed evaluation: ", error.message)
end

reject(message) = throw(SeedEvaluationRejected(String(message)))

function _fields(value, expected, label)
    value isa AbstractDict || reject("$label must be an object")
    all(key isa String for key in keys(value)) ||
        reject("$label keys must be strings")
    Set(keys(value)) == expected || reject("$label field set changed")
    nothing
end

function _plain_string(value, label; maximum=300)
    value isa AbstractString && !isempty(value) &&
        ncodeunits(value) <= maximum ||
        reject("$label must be bounded nonempty text")
    selected = String(value)
    occursin('\0', selected) && reject("$label contains a null byte")
    selected
end

function _machine_nonnegative(value, label)
    value isa Integer && !(value isa Bool) &&
        0 <= value <= typemax(Int) ||
        reject("$label must be a nonnegative addressable integer")
    Int(value)
end

function _machine_positive(value, label)
    selected = _machine_nonnegative(value, label)
    selected >= 1 || reject("$label must be positive")
    selected
end

_canonical_bytes(value) = Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))

function _content_id(prefix, domain, body)
    prefix * bytes2hex(SHA.sha256(vcat(domain, _canonical_bytes(body))))
end

_false_authorities() =
    Dict{String,Any}(field => false for field in _FALSE_AUTHORITIES)

function _sha256_text(value, label)
    selected = _plain_string(value, label; maximum=64)
    occursin(r"^[0-9a-f]{64}$", selected) ||
        reject("$label is not a SHA-256 digest")
    selected
end

function _validate_code_identity(value)
    _fields(value, _CODE_FIELDS, "code identity")
    value["profile"] == _CODE_IDENTITY_PROFILE ||
        reject("code identity profile changed")
    value["source_scope"] == _SOURCE_IDENTITY_SCOPE ||
        reject("code identity source scope changed")
    _machine_positive(value["source_file_count"], "source file count")
    _sha256_text(value["source_closure_sha256"], "source closure digest")
    _plain_string(value["julia_version"], "Julia version"; maximum=80)
    _plain_string(value["operating_system"], "operating system"; maximum=80)
    _plain_string(value["architecture"], "architecture"; maximum=80)
    _sha256_text(value["project_sha256"], "Project digest")
    _sha256_text(value["manifest_sha256"], "Manifest digest")
    value["clean_repository_required"] === true ||
        reject("seed evaluation requires a clean repository")
    Dict{String,Any}(String(key) => entry for (key, entry) in value)
end

function _validated_inputs(plan, target, proposal)
    validated_target =
        InvariantArtifact.validate_equation_target_artifact(target)
    validated_plan = Experiment.validate_z5_seed_calibration_plan(plan, target)
    validated_proposal = Experiment.validate_seed_proposal_artifact(
        proposal, plan, target)
    (
        target=validated_target.document,
        branches=validated_target.branches,
        plan=validated_plan,
        proposal=validated_proposal.document,
        directions=validated_proposal.directions_by_branch,
    )
end

function _slot_rows(validated)
    rows = NamedTuple[]
    global_ordinal = 0
    for branch in validated.branches
        key = branch_key(branch)
        directions = validated.directions[key]
        for (slot_ordinal, direction) in enumerate(directions)
            global_ordinal += 1
            push!(rows, (
                global_ordinal=global_ordinal,
                branch=branch,
                branch_key=key,
                slot_ordinal=slot_ordinal,
                direction=direction,
                seed_key=direction.seed_key,
            ))
        end
    end
    global_ordinal ==
        validated.plan["body"]["total_seed_slots_per_arm"] ||
        reject("seed slot denominator changed")
    rows
end

_slot_descriptor(row) = Dict{String,Any}(
    "global_ordinal" => row.global_ordinal,
    "branch_key" => row.branch_key,
    "slot_ordinal" => row.slot_ordinal,
    "seed_key" => row.seed_key,
)

function _run_body(validated, code_identity)
    identity = _validate_code_identity(code_identity)
    recovery = validated.plan["body"]["interruption_recovery"]
    rows = _slot_rows(validated)
    recovery["scope"] == "completed_seed_to_exact_slot_only" ||
        reject("plan interruption scope changed")
    Dict{String,Any}(
        "authority" => _RUN_AUTHORITY,
        "experiment_key" => validated.plan["body"]["experiment_key"],
        "target_artifact_id" => validated.target["artifact_id"],
        "plan_id" => validated.plan["plan_id"],
        "proposal_id" => validated.proposal["proposal_id"],
        "arm" => validated.proposal["body"]["arm"],
        "code_identity" => identity,
        "slot_denominator" => length(rows),
        "slot_order" => [_slot_descriptor(row) for row in rows],
        "storage_role" =>
            "ephemeral_operational_work_not_published_artifact_or_database",
        "interruption_recovery" => Dict{String,Any}(
            "scope" => "completed_seed_to_exact_slot_only",
            "partial_numerical_state_reused" => false,
            "complete_f_or_verified_category_used_as_resume_input" => false,
            "published_or_database_artifact_used_as_resume_input" => false,
            "binding_drift_action" => "reject_resume_and_start_fresh",
            "completed_checkpoint_revalidated_before_reuse" => true,
        ),
        "authorities" => _false_authorities(),
    )
end

function _validate_seed_evaluation_run(document, validated, code_identity)
    _fields(document, _RUN_TOP_FIELDS, "seed evaluation run")
    document["schema"] == RUN_SCHEMA || reject("run schema changed")
    document["run_id"] isa String || reject("run ID is not text")
    body = document["body"]
    _fields(body, _RUN_BODY_FIELDS, "seed evaluation run body")
    _fields(body["code_identity"], _CODE_FIELDS, "code identity")
    _fields(
        body["interruption_recovery"], _RUN_RECOVERY_FIELDS,
        "run interruption recovery")
    body["authorities"] == _false_authorities() ||
        reject("run gained authority")
    body == _run_body(validated, code_identity) ||
        reject("run binding drifted; start a fresh work root")
    document["run_id"] ==
        _content_id(RUN_ID_PREFIX, _RUN_DOMAIN, body) ||
        reject("run ID does not bind its body")
    document
end

"""Re-derive a recorded run from its original inputs and supplied identity."""
function validate_seed_evaluation_run(
        document, plan, target, proposal; code_identity)
    validated = _validated_inputs(plan, target, proposal)
    _validate_seed_evaluation_run(document, validated, code_identity)
end

function _validate_refinement(
        document, label; precision_bits, maximum_iterations,
        maximum_residual_evaluations)
    _fields(document, _REFINEMENT_FIELDS, label)
    document["status"] in _NUMERICAL_STATUSES ||
        reject("$label status changed")
    document["precision_bits"] == precision_bits ||
        reject("$label precision changed")
    iterations = _machine_nonnegative(
        document["iterations"], "$label iterations")
    iterations <= maximum_iterations || reject("$label exceeded its iterations")
    evaluations = _machine_positive(
        document["residual_evaluations"], "$label residual evaluations")
    evaluations <= maximum_residual_evaluations ||
        reject("$label exceeded its residual-evaluation budget")
    jacobians = _machine_nonnegative(
        document["jacobian_builds"], "$label Jacobian builds")
    accepted = _machine_nonnegative(
        document["accepted_steps"], "$label accepted steps")
    jacobians <= iterations && accepted <= jacobians ||
        reject("$label solver accounting is inconsistent")
    for field in (
            "residual_norm_decimal", "maximum_residual_decimal",
            "last_step_norm_decimal")
        selected = _plain_string(document[field], "$label $field"; maximum=400)
        occursin(r"^(?:-?Inf|-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?)$", selected) ||
            reject("$label contains a malformed decimal diagnostic")
    end
    document["diagnostics_have_scientific_or_negative_authority"] === false ||
        reject("$label diagnostics gained authority")
    document
end

function _ansatz_key(run, row)
    arm = run["body"]["arm"]
    "z5-seed-calibration:$arm:$(row.branch_key):slot-$(row.slot_ordinal)"
end

function _coordinate_body(artifact)
    body = artifact["body"]
    Dict{String,Any}(
        field => body[field] for field in (
            "family", "equation_profile", "order", "multiplicity",
            "pairing_parameter", "a", "b", "c"))
end

function _coordinate_key(artifact)
    _content_id(
        COORDINATE_KEY_PREFIX, _COORDINATE_DOMAIN,
        _coordinate_body(artifact))
end

function _validate_exactification(
        document, terminal_state, validated, run, row;
        ansatz_key_builder=_ansatz_key)
    _fields(document, _EXACTIFICATION_FIELDS, "slot exactification")
    parameters = document["recognition_parameters"]
    parameters isa AbstractVector ||
        reject("recognition parameters must be an array")
    document["coordinate_key_is_category_identity"] === false ||
        reject("exact coordinate key gained category-identity authority")
    document["rejection_has_negative_meaning"] === false ||
        reject("exactification rejection gained negative meaning")
    schedule = Set(Tuple(entry) for entry in
        validated.plan["body"]["common_route"]["recognition_schedule"])
    if terminal_state == "EXACT_INVARIANT_RECONSTRUCTED"
        document["status"] == "EXACT_INVARIANT_RECONSTRUCTED" ||
            reject("successful slot exactification status changed")
        length(parameters) == row.branch.order - 1 ||
            reject("recognition parameter denominator changed")
        for entry in parameters
            entry isa AbstractVector && length(entry) == 2 ||
                reject("recognition parameter must be a pair")
            degree = _machine_positive(entry[1], "recognition degree")
            bits = _machine_positive(entry[2], "recognition coefficient bits")
            (degree, bits) in schedule ||
                reject("recognition parameters left the frozen schedule")
        end
        _machine_nonnegative(
            document["exact_residual_count"], "exact residual count") ==
            b_equation_denominator(row.branch.order) ||
            reject("exact residual denominator changed")
        document["all_exact_residuals_literal_zero"] === true ||
            reject("successful exactification lacks literal-zero residuals")
        artifact = document["exact_invariant_artifact"]
        validated_artifact =
            InvariantArtifact.validate_exact_invariant_artifact(artifact)
        body = validated_artifact.document["body"]
        body["source_branch"] == row.branch_key ||
            reject("exact invariant source branch changed")
        body["pairing_parameter"] == row.branch.pairing_parameter ||
            reject("exact invariant pairing branch changed")
        body["ansatz_key"] == ansatz_key_builder(run, row) ||
            reject("exact invariant ansatz binding changed")
        body["proposal_origin"] ==
            validated.proposal["body"]["producer"] ||
            reject("exact invariant proposal origin changed")
        document["exact_invariant_coordinate_key"] ==
            _coordinate_key(validated_artifact.document) ||
            reject("exact invariant coordinate key changed")
    else
        # REJECTED remains readable as an unclassified historical nonresult;
        # fresh execution records the precise stage and never checkpoints a
        # backend/input failure. No old checkpoint is reinterpreted.
        expected_statuses = terminal_state == "EXACTIFICATION_REJECTED" ?
            ("REJECTED", "RECOGNITION_MISS", "EXACT_SOURCE_REJECTED") :
            ("NOT_RUN",)
        document["status"] in expected_statuses ||
            reject("non-success exactification status changed")
        isempty(parameters) ||
            reject("non-success slot retained recognition state")
        _machine_nonnegative(
            document["exact_residual_count"], "exact residual count") == 0 ||
            reject("non-success slot claimed exact residual closure")
        document["all_exact_residuals_literal_zero"] === false ||
            reject("non-success slot claimed literal-zero exact residuals")
        document["exact_invariant_coordinate_key"] === nothing ||
            reject("non-success slot retained an exact coordinate key")
        document["exact_invariant_artifact"] === nothing ||
            reject("non-success slot retained an exact invariant artifact")
    end
    document
end

function _validate_seed_slot_checkpoint(
        document, run, validated; ansatz_key_builder=_ansatz_key)
    _fields(document, _CHECKPOINT_TOP_FIELDS, "seed slot checkpoint")
    document["schema"] == CHECKPOINT_SCHEMA ||
        reject("slot checkpoint schema changed")
    document["checkpoint_id"] isa String ||
        reject("slot checkpoint ID is not text")
    body = document["body"]
    _fields(body, _CHECKPOINT_BODY_FIELDS, "seed slot checkpoint body")
    body["authority"] == _CHECKPOINT_AUTHORITY ||
        reject("slot checkpoint authority changed")
    rows = _slot_rows(validated)
    ordinal = _machine_positive(body["global_ordinal"], "global slot ordinal")
    ordinal <= length(rows) || reject("checkpoint slot is outside the plan")
    row = rows[ordinal]
    body["run_id"] == run["run_id"] &&
        body["target_artifact_id"] == validated.target["artifact_id"] &&
        body["plan_id"] == validated.plan["plan_id"] &&
        body["proposal_id"] == validated.proposal["proposal_id"] &&
        body["arm"] == validated.proposal["body"]["arm"] ||
        reject("slot checkpoint run binding changed")
    body["branch_key"] == row.branch_key &&
        body["slot_ordinal"] == row.slot_ordinal &&
        body["seed_key"] == row.seed_key ||
        reject("slot checkpoint identity changed")
    terminal_state = body["terminal_state"]
    terminal_state in _TERMINAL_STATES ||
        reject("slot terminal state changed")
    route = validated.plan["body"]["common_route"]
    coarse = _validate_refinement(
        body["coarse_refinement"], "coarse refinement";
        precision_bits=route["coarse_precision_bits"],
        maximum_iterations=route["coarse_maximum_iterations"],
        maximum_residual_evaluations=
            route["coarse_maximum_residual_evaluations"])
    fine = body["fine_refinement"]
    if terminal_state == "COARSE_NUMERICAL_MISS"
        coarse["status"] != "CONVERGED" ||
            reject("coarse miss checkpoint says converged")
        fine === nothing || reject("coarse miss retained fine state")
    else
        coarse["status"] == "CONVERGED" ||
            reject("later stage lacks coarse convergence")
        fine isa AbstractDict || reject("later stage lacks fine refinement")
        _validate_refinement(
            fine, "fine refinement";
            precision_bits=route["fine_precision_bits"],
            maximum_iterations=route["fine_maximum_iterations"],
            maximum_residual_evaluations=
                route["fine_maximum_residual_evaluations"])
        if terminal_state == "FINE_NUMERICAL_MISS"
            fine["status"] != "CONVERGED" ||
                reject("fine miss checkpoint says converged")
        else
            fine["status"] == "CONVERGED" ||
                reject("exactification lacks fine convergence")
        end
    end
    expected_evaluations = coarse["residual_evaluations"] +
        (fine === nothing ? 0 : fine["residual_evaluations"])
    _machine_positive(
        body["total_residual_evaluations"],
        "slot total residual evaluations") == expected_evaluations ||
        reject("slot residual-evaluation accounting changed")
    _validate_exactification(
        body["exactification"], terminal_state, validated, run, row;
        ansatz_key_builder=ansatz_key_builder)
    body["partial_numerical_state_persisted"] === false &&
        body["complete_f_or_verified_category_used_as_resume_input"] === false &&
        body["published_or_database_artifact_used_as_resume_input"] === false ||
        reject("slot checkpoint crossed its recovery boundary")
    body["authorities"] == _false_authorities() ||
        reject("slot checkpoint gained authority")
    document["checkpoint_id"] == _content_id(
        CHECKPOINT_ID_PREFIX, _CHECKPOINT_DOMAIN, body) ||
        reject("slot checkpoint ID does not bind its body")
    (document=document, row=row)
end

"""Recheck one recorded slot without evaluating or recovering a missing slot."""
function validate_seed_slot_checkpoint(
        document, run, plan, target, proposal; code_identity)
    validated = _validated_inputs(plan, target, proposal)
    _validate_seed_evaluation_run(run, validated, code_identity)
    _validate_seed_slot_checkpoint(document, run, validated)
end

function _checkpoint_name(row)
    "slot-$(lpad(row.global_ordinal, 3, '0'))-" *
        "$(row.branch_key)-$(lpad(row.slot_ordinal, 2, '0')).json"
end

function _load_canonical(path)
    try
        InvariantArtifact._load_canonical_document(path)
    catch error
        error isa InterruptException && rethrow()
        reject("local checkpoint is not canonical exact JSON: " *
            sprint(showerror, error))
    end
end

function _path_contains(parent, child)
    relative = relpath(child, parent)
    relative == "." ||
        (relative != ".." &&
         !startswith(relative, ".." * Base.Filesystem.path_separator))
end

"""Require an external ephemeral work root, disjoint from source."""
function guard_external_work_root(repository_root, output; must_exist)
    root = try
        realpath(abspath(String(repository_root)))
    catch error
        reject("repository root is unavailable: " * sprint(showerror, error))
    end
    direct = abspath(String(output))
    selected = if must_exist
        try
            realpath(direct)
        catch error
            reject("resume work root is unavailable: " * sprint(showerror, error))
        end
    else
        parent = try
            realpath(dirname(direct))
        catch error
            reject("work-root parent is unavailable: " * sprint(showerror, error))
        end
        joinpath(parent, basename(direct))
    end
    direct == selected || reject("work root traverses a symbolic link")
    _path_contains(root, selected) &&
        reject("ephemeral evaluation work cannot enter the source repository")
    _path_contains(selected, root) &&
        reject("ephemeral evaluation work cannot contain the source repository")
    if must_exist
        isdir(selected) && !islink(selected) ||
            reject("resume work root must be a real directory")
    else
        !ispath(selected) || reject("fresh work root already exists")
    end
    selected
end

function _emit_progress(
        progress, phase, state, completed, total, started_ns;
        coordinate=nothing)
    progress === nothing && return nothing
    event = (
        phase=String(phase),
        state=String(state),
        completed=completed,
        total=total,
        coordinate=coordinate,
        orientation=nothing,
        elapsed_nanoseconds=Int(time_ns() - started_ns),
        scientific_authority=false,
        execution_authority=false,
        resume_authority=false,
        standalone_authority=false,
    )
    try
        progress(event)
    catch
        nothing
    end
    nothing
end

function _validate_slot_directory(slots_path, expected_names)
    names = try
        readdir(slots_path)
    catch error
        reject("slot directory is unavailable: " * sprint(showerror, error))
    end
    for name in names
        path = joinpath(slots_path, name)
        if name in expected_names
            isfile(path) && !islink(path) ||
                reject("completed slot path is not a regular file")
        elseif occursin(r"^slot-[a-zA-Z0-9_.-]+\.json\.partial-[0-9]+-[0-9]+$", name)
            isfile(path) && !islink(path) ||
                reject("partial slot path is not a regular file")
        else
            reject("slot directory contains an off-plan entry")
        end
    end
    nothing
end

"""Reopen a complete run for downstream consumption under the current checker.

This is deliberately not interruption recovery.  The historical code identity
is used only to rebind the run that produced the checkpoints; it is never
compared with or substituted for the current engine identity.  Every one of
the frozen slots is required, every checkpoint is reopened, and every embedded
exact invariant is re-executed by the current exact checker before the handoff
returns.  No partial numerical state, complete F presentation, verified
category, published artifact, or database row is accepted here.
"""
function reopen_completed_seed_evaluation(
        output, plan, target, proposal;
        repository_root, progress=nothing)
    selected = guard_external_work_root(
        repository_root, output; must_exist=true)
    names = Set(readdir(selected))
    names == Set([_RUN_FILE, _SLOTS_DIRECTORY]) ||
        reject("completed seed evaluation root topology changed")
    run = _load_canonical(joinpath(selected, _RUN_FILE))
    run isa AbstractDict && get(run, "body", nothing) isa AbstractDict &&
        haskey(run["body"], "code_identity") ||
        reject("completed seed evaluation lacks its historical code identity")
    historical_identity = run["body"]["code_identity"]
    validated = _validated_inputs(plan, target, proposal)
    _validate_seed_evaluation_run(run, validated, historical_identity)
    rows = _slot_rows(validated)
    length(rows) == run["body"]["slot_denominator"] ||
        reject("completed seed evaluation denominator changed")
    slots_path = joinpath(selected, _SLOTS_DIRECTORY)
    isdir(slots_path) && !islink(slots_path) ||
        reject("completed slot directory is unavailable")
    expected_names = Set(_checkpoint_name(row) for row in rows)
    _validate_slot_directory(slots_path, expected_names)

    checkpoints = Dict{String,Any}[]
    started_ns = time_ns()
    phase = "CYCLIC_NEAR_GROUP_COMPLETED_SEED_HANDOFF_REPLAY"
    _emit_progress(progress, phase, "STARTED", 0, length(rows), started_ns)
    for row in rows
        path = joinpath(slots_path, _checkpoint_name(row))
        isfile(path) && !islink(path) ||
            reject("completed seed evaluation is missing a slot checkpoint")
        coordinate = (row.branch_key, row.slot_ordinal)
        _emit_progress(
            progress, phase, "PROGRESS", row.global_ordinal - 1,
            length(rows), started_ns; coordinate=coordinate)
        checkpoint = _load_canonical(path)
        reopened = _validate_seed_slot_checkpoint(
            checkpoint, run, validated)
        reopened.row.global_ordinal == row.global_ordinal ||
            reject("checkpoint filename and slot ordinal disagree")
        push!(checkpoints, reopened.document)
        _emit_progress(
            progress, phase, "OBSERVED", row.global_ordinal,
            length(rows), started_ns; coordinate=coordinate)
    end
    _emit_progress(
        progress, phase, "RETURNED", length(rows), length(rows), started_ns)
    (run=run, checkpoints=checkpoints)
end

end
