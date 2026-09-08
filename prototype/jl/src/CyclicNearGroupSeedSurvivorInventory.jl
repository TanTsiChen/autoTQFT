"""Occurrence-preserving handoff from complete seed runs to F compilation.

The inventory requires the entire frozen seed-slot denominator and reopens it
through the current exact checker.  Equal exact invariant coordinates may
share one later complete-F compilation, but every originating slot occurrence
is retained.  This equality key is not a category identity, equivalence,
negative, novelty, admission, or lifecycle result.

This module consumes completed seed work; it is not interruption recovery and
does not extend the local resume boundary beyond one returned seed-to-exact
slot.
"""
module CyclicNearGroupSeedSurvivorInventory

using SHA

using ..CyclicNearGroupInvariantArtifact
using ..CyclicNearGroupSeedEvaluation
using ..Verify

export SCHEMA,
       SeedSurvivorInventoryRejected,
       build_seed_survivor_inventory,
       validate_seed_survivor_inventory,
       select_seed_survivor_for_compilation,
       replay_seed_survivor_inventory,
       write_seed_survivor_inventory,
       load_seed_survivor_inventory,
       load_seed_survivor_for_compilation

const InvariantArtifact = CyclicNearGroupInvariantArtifact
const Evaluation = CyclicNearGroupSeedEvaluation

const SCHEMA = "cyclic-near-group-seed-survivor-inventory@v1-candidate"
const ID_PREFIX =
    "cyclic-near-group-seed-survivor-inventory-sha256-"
const _DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-seed-survivor-inventory@v1\0"))
const _AUTHORITY =
    "complete_seed_denominator_exact_input_handoff_no_category_or_identity_authority"
const _INVENTORY_ROLE =
    "current_exact_replay_and_occurrence_preserving_compiler_input_coalescing"
const _TERMINAL_STATES = (
    "COARSE_NUMERICAL_MISS",
    "FINE_NUMERICAL_MISS",
    "EXACTIFICATION_REJECTED",
    "EXACT_INVARIANT_RECONSTRUCTED",
)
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
const _TOP_FIELDS = Set(["schema", "inventory_id", "body"])
const _BODY_FIELDS = Set([
    "authority", "inventory_role", "experiment_key",
    "target_artifact_id", "plan_id", "proposal_id", "arm",
    "source_run_id", "source_code_identity", "slot_denominator",
    "completed_slot_count", "complete_seed_to_exact_slot_denominator",
    "terminal_state_counts", "total_residual_evaluations",
    "exact_invariant_occurrence_count",
    "distinct_exact_invariant_coordinate_key_count", "occurrences",
    "survivors", "grouping", "downstream_status", "authorities",
])
const _OCCURRENCE_FIELDS = Set([
    "global_ordinal", "branch_key", "slot_ordinal", "seed_key",
    "checkpoint_id", "exact_invariant_coordinate_key",
    "exact_invariant_artifact_id",
])
const _SURVIVOR_FIELDS = Set([
    "survivor_ordinal", "exact_invariant_coordinate_key",
    "representative_global_ordinal", "representative_checkpoint_id",
    "representative_exact_invariant_artifact_id", "occurrence_count",
    "occurrence_global_ordinals", "exact_invariant_artifact",
])
const _GROUPING_FIELDS = Set([
    "key_semantics", "coordinate_keys_are_category_identities",
    "every_exact_occurrence_preserved", "representative_selection_rule",
    "complete_f_compilation_coalescing_scope",
    "representative_compilation_is_category_deduplication",
])
const _DOWNSTREAM_FIELDS = Set([
    "complete_f_compilation_executed",
    "general_matrix_pentagon_verification_executed",
    "category_validity_established", "category_identity_established",
    "equivalence_executed", "external_comparison_executed",
    "novelty_established",
])

struct SeedSurvivorInventoryRejected <: Exception
    message::String
end

function Base.showerror(io::IO, error::SeedSurvivorInventoryRejected)
    print(io, "cyclic near-group seed survivor inventory: ", error.message)
end

reject(message) =
    throw(SeedSurvivorInventoryRejected(String(message)))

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

function _identifier(value, prefix, label)
    selected = _plain_string(value, label; maximum=ncodeunits(prefix) + 64)
    occursin(Regex("^" * prefix * "[0-9a-f]{64}\$"), selected) ||
        reject("$label is malformed")
    selected
end

_canonical_bytes(value) = Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))

function _inventory_id(body)
    ID_PREFIX * bytes2hex(SHA.sha256(vcat(_DOMAIN, _canonical_bytes(body))))
end

_false_authorities() =
    Dict{String,Any}(field => false for field in _FALSE_AUTHORITIES)

_false_downstream_status() =
    Dict{String,Any}(field => false for field in _DOWNSTREAM_FIELDS)

function _inventory_body(run, checkpoints)
    length(checkpoints) == run["body"]["slot_denominator"] ||
        reject("complete checkpoint denominator is required")
    states = Dict{String,Any}(state => 0 for state in _TERMINAL_STATES)
    occurrences = Any[]
    grouped = Dict{String,Vector{Dict{String,Any}}}()
    representative_artifacts = Dict{String,Any}()
    total_residual_evaluations = 0

    for checkpoint in checkpoints
        body = checkpoint["body"]
        state = body["terminal_state"]
        haskey(states, state) || reject("slot terminal state changed")
        states[state] += 1
        total_residual_evaluations += body["total_residual_evaluations"]
        state == "EXACT_INVARIANT_RECONSTRUCTED" || continue
        exactification = body["exactification"]
        artifact = exactification["exact_invariant_artifact"]
        key = exactification["exact_invariant_coordinate_key"]
        occurrence = Dict{String,Any}(
            "global_ordinal" => body["global_ordinal"],
            "branch_key" => body["branch_key"],
            "slot_ordinal" => body["slot_ordinal"],
            "seed_key" => body["seed_key"],
            "checkpoint_id" => checkpoint["checkpoint_id"],
            "exact_invariant_coordinate_key" => key,
            "exact_invariant_artifact_id" => artifact["artifact_id"],
        )
        push!(occurrences, occurrence)
        if !haskey(grouped, key)
            grouped[key] = Dict{String,Any}[]
            representative_artifacts[key] = artifact
        end
        push!(grouped[key], occurrence)
    end

    sort!(occurrences; by=row -> row["global_ordinal"])
    keys_by_representative = sort!(collect(keys(grouped)); by=key ->
        minimum(row["global_ordinal"] for row in grouped[key]))
    survivors = Any[]
    for (survivor_ordinal, key) in enumerate(keys_by_representative)
        members = sort!(grouped[key]; by=row -> row["global_ordinal"])
        representative = first(members)
        artifact = representative_artifacts[key]
        push!(survivors, Dict{String,Any}(
            "survivor_ordinal" => survivor_ordinal,
            "exact_invariant_coordinate_key" => key,
            "representative_global_ordinal" =>
                representative["global_ordinal"],
            "representative_checkpoint_id" =>
                representative["checkpoint_id"],
            "representative_exact_invariant_artifact_id" =>
                representative["exact_invariant_artifact_id"],
            "occurrence_count" => length(members),
            "occurrence_global_ordinals" =>
                [row["global_ordinal"] for row in members],
            "exact_invariant_artifact" => artifact,
        ))
    end

    Dict{String,Any}(
        "authority" => _AUTHORITY,
        "inventory_role" => _INVENTORY_ROLE,
        "experiment_key" => run["body"]["experiment_key"],
        "target_artifact_id" => run["body"]["target_artifact_id"],
        "plan_id" => run["body"]["plan_id"],
        "proposal_id" => run["body"]["proposal_id"],
        "arm" => run["body"]["arm"],
        "source_run_id" => run["run_id"],
        "source_code_identity" => run["body"]["code_identity"],
        "slot_denominator" => run["body"]["slot_denominator"],
        "completed_slot_count" => length(checkpoints),
        "complete_seed_to_exact_slot_denominator" => true,
        "terminal_state_counts" => states,
        "total_residual_evaluations" => total_residual_evaluations,
        "exact_invariant_occurrence_count" => length(occurrences),
        "distinct_exact_invariant_coordinate_key_count" => length(survivors),
        "occurrences" => occurrences,
        "survivors" => survivors,
        "grouping" => Dict{String,Any}(
            "key_semantics" => "complete_exact_invariant_coordinate_equality_only",
            "coordinate_keys_are_category_identities" => false,
            "every_exact_occurrence_preserved" => true,
            "representative_selection_rule" => "lowest_global_slot_ordinal",
            "complete_f_compilation_coalescing_scope" =>
                "one_compilation_per_exact_invariant_coordinate_key",
            "representative_compilation_is_category_deduplication" => false,
        ),
        "downstream_status" => _false_downstream_status(),
        "authorities" => _false_authorities(),
    )
end

"""Build an inventory only after current-code replay of all completed slots."""
function build_seed_survivor_inventory(
        evaluation_root, plan, target, proposal;
        repository_root, progress=nothing)
    handoff = Evaluation.reopen_completed_seed_evaluation(
        evaluation_root, plan, target, proposal;
        repository_root=repository_root, progress=progress)
    body = _inventory_body(handoff.run, handoff.checkpoints)
    Dict{String,Any}(
        "schema" => SCHEMA,
        "inventory_id" => _inventory_id(body),
        "body" => body,
    )
end

function _validate_occurrences(value, expected_count, denominator)
    value isa AbstractVector && length(value) == expected_count ||
        reject("exact occurrence denominator changed")
    occurrences = Dict{Int,Any}()
    previous = 0
    for row in value
        _fields(row, _OCCURRENCE_FIELDS, "exact occurrence")
        ordinal = _machine_positive(row["global_ordinal"], "global ordinal")
        ordinal <= denominator || reject("exact occurrence is outside the run")
        ordinal > previous || reject("exact occurrences are not strictly ordered")
        previous = ordinal
        _plain_string(row["branch_key"], "branch key")
        slot = _machine_positive(row["slot_ordinal"], "slot ordinal")
        slot <= 4 || reject("slot ordinal left the frozen calibration")
        _plain_string(row["seed_key"], "seed key"; maximum=160)
        _identifier(
            row["checkpoint_id"],
            "cyclic-near-group-seed-slot-checkpoint-sha256-",
            "checkpoint ID")
        _identifier(
            row["exact_invariant_coordinate_key"],
            "cyclic-near-group-exact-invariant-coordinates-sha256-",
            "exact invariant coordinate key")
        _identifier(
            row["exact_invariant_artifact_id"],
            "cyclic-near-group-exact-invariants-sha256-",
            "exact invariant artifact ID")
        occurrences[ordinal] = row
    end
    occurrences
end

function _validate_survivor_structure(
        value, expected_count, occurrences, arm)
    value isa AbstractVector && length(value) == expected_count ||
        reject("distinct exact survivor denominator changed")
    seen_keys = Set{String}()
    covered_ordinals = Int[]
    previous_representative = 0
    for (expected_ordinal, row) in enumerate(value)
        _fields(row, _SURVIVOR_FIELDS, "exact survivor")
        row["survivor_ordinal"] == expected_ordinal ||
            reject("survivor order changed")
        key = _identifier(
            row["exact_invariant_coordinate_key"],
            "cyclic-near-group-exact-invariant-coordinates-sha256-",
            "survivor coordinate key")
        key in seen_keys && reject("survivor coordinate key is duplicated")
        push!(seen_keys, key)
        member_ordinals = row["occurrence_global_ordinals"]
        member_ordinals isa AbstractVector ||
            reject("survivor occurrence ordinals must be an array")
        count = _machine_positive(row["occurrence_count"], "occurrence count")
        length(member_ordinals) == count ||
            reject("survivor occurrence count changed")
        selected_ordinals = Int[]
        last = 0
        for value_ordinal in member_ordinals
            ordinal = _machine_positive(value_ordinal, "occurrence ordinal")
            ordinal > last || reject("survivor occurrence order changed")
            haskey(occurrences, ordinal) ||
                reject("survivor references an absent occurrence")
            occurrences[ordinal]["exact_invariant_coordinate_key"] == key ||
                reject("survivor grouped unequal exact coordinates")
            push!(selected_ordinals, ordinal)
            last = ordinal
        end
        representative = first(selected_ordinals)
        row["representative_global_ordinal"] == representative ||
            reject("survivor representative is not the lowest occurrence")
        representative > previous_representative ||
            reject("survivors are not ordered by representative")
        previous_representative = representative
        occurrence = occurrences[representative]
        row["representative_checkpoint_id"] == occurrence["checkpoint_id"] ||
            reject("survivor representative checkpoint changed")
        row["representative_exact_invariant_artifact_id"] ==
            occurrence["exact_invariant_artifact_id"] ||
            reject("survivor representative artifact reference changed")
        artifact = row["exact_invariant_artifact"]
        try
            artifact isa AbstractDict ||
                reject("embedded representative artifact must be an object")
            Set(keys(artifact)) == Set(["schema", "artifact_id", "body"]) ||
                reject("embedded representative artifact field set changed")
            artifact["schema"] == InvariantArtifact.SCHEMA ||
                reject("embedded representative artifact schema changed")
            artifact["body"] isa AbstractDict ||
                reject("embedded representative artifact body is absent")
            artifact["artifact_id"] == InvariantArtifact._artifact_id(
                artifact["body"]) ||
                reject("embedded representative artifact ID does not bind its body")
        catch error
            error isa InterruptException && rethrow()
            error isa SeedSurvivorInventoryRejected && rethrow(error)
            reject("embedded representative artifact structure is invalid: " *
                sprint(showerror, error))
        end
        artifact["artifact_id"] ==
            row["representative_exact_invariant_artifact_id"] ||
            reject("embedded representative artifact ID changed")
        try
            Evaluation._coordinate_key(artifact) == key ||
                reject("embedded representative coordinate key changed")
            artifact["body"]["source_branch"] == occurrence["branch_key"] ||
                reject("representative source branch changed")
            artifact["body"]["ansatz_key"] ==
                "z5-seed-calibration:$arm:$(occurrence["branch_key"]):" *
                "slot-$(occurrence["slot_ordinal"])" ||
                reject("representative ansatz binding changed")
        catch error
            error isa InterruptException && rethrow()
            error isa SeedSurvivorInventoryRejected && rethrow(error)
            reject("embedded representative coordinate structure is invalid: " *
                sprint(showerror, error))
        end
        append!(covered_ordinals, selected_ordinals)
    end
    sort!(covered_ordinals) == sort!(collect(keys(occurrences))) ||
        reject("survivor groups do not preserve every exact occurrence once")
    nothing
end

function _replay_survivor_rows(rows, ordinals; progress=nothing)
    selected = collect(Int, ordinals)
    total = length(selected)
    started_ns = time_ns()
    phase = "CYCLIC_NEAR_GROUP_SEED_SURVIVOR_CURRENT_EXACT_REPLAY"
    Evaluation._emit_progress(
        progress, phase, "STARTED", 0, total, started_ns)
    replayed = Dict{Int,Any}()
    for (completed, ordinal) in enumerate(selected)
        row = rows[ordinal]
        coordinate = (
            row["exact_invariant_coordinate_key"],
            row["representative_global_ordinal"])
        Evaluation._emit_progress(
            progress, phase, "PROGRESS", completed - 1, total,
            started_ns; coordinate=coordinate)
        artifact = try
            InvariantArtifact.validate_exact_invariant_artifact(
                row["exact_invariant_artifact"])
        catch error
            error isa InterruptException && rethrow()
            Evaluation._emit_progress(
                progress, phase, "FAILED", completed - 1, total,
                started_ns; coordinate=coordinate)
            reject("representative exact invariant failed current replay: " *
                sprint(showerror, error))
        end
        replayed[ordinal] = artifact
        Evaluation._emit_progress(
            progress, phase, "OBSERVED", completed, total,
            started_ns; coordinate=coordinate)
    end
    Evaluation._emit_progress(
        progress, phase, "RETURNED", total, total, started_ns)
    replayed
end

function _validate_seed_survivor_inventory_structure(document)
    _fields(document, _TOP_FIELDS, "seed survivor inventory")
    document["schema"] == SCHEMA || reject("inventory schema changed")
    _identifier(document["inventory_id"], ID_PREFIX, "inventory ID")
    body = document["body"]
    _fields(body, _BODY_FIELDS, "seed survivor inventory body")
    body["authority"] == _AUTHORITY || reject("inventory authority changed")
    body["inventory_role"] == _INVENTORY_ROLE ||
        reject("inventory role changed")
    body["experiment_key"] == "z5-cyclic-near-group-seed-calibration-v1" ||
        reject("inventory experiment changed")
    _identifier(
        body["target_artifact_id"],
        "cyclic-near-group-equation-target-sha256-", "target artifact ID")
    _identifier(
        body["plan_id"],
        "cyclic-near-group-seed-calibration-plan-sha256-", "plan ID")
    _identifier(
        body["proposal_id"],
        "cyclic-near-group-seed-proposals-sha256-", "proposal ID")
    arm = _plain_string(body["arm"], "arm")
    arm in ("mechanical_control", "llm_guided") ||
        reject("inventory arm is unsupported")
    _identifier(
        body["source_run_id"],
        "cyclic-near-group-seed-evaluation-run-sha256-", "source run ID")
    try
        Evaluation._validate_code_identity(body["source_code_identity"])
    catch error
        error isa InterruptException && rethrow()
        reject("source code identity is invalid: " * sprint(showerror, error))
    end
    denominator = _machine_positive(body["slot_denominator"], "slot denominator")
    denominator == 48 || reject("inventory left the frozen 48-slot denominator")
    completed = _machine_positive(
        body["completed_slot_count"], "completed slot count")
    completed == denominator || reject("inventory is not denominator-complete")
    body["complete_seed_to_exact_slot_denominator"] === true ||
        reject("inventory lacks complete seed denominator")
    states = body["terminal_state_counts"]
    _fields(states, Set(_TERMINAL_STATES), "terminal state counts")
    state_counts = Dict(
        state => _machine_nonnegative(states[state], "$state count")
        for state in _TERMINAL_STATES)
    sum(values(state_counts)) == denominator ||
        reject("terminal state counts do not close the denominator")
    _machine_positive(
        body["total_residual_evaluations"],
        "total residual evaluations")
    occurrence_count = _machine_nonnegative(
        body["exact_invariant_occurrence_count"],
        "exact invariant occurrence count")
    occurrence_count == state_counts["EXACT_INVARIANT_RECONSTRUCTED"] ||
        reject("exact occurrence count disagrees with terminal states")
    distinct_count = _machine_nonnegative(
        body["distinct_exact_invariant_coordinate_key_count"],
        "distinct exact coordinate count")
    distinct_count <= occurrence_count ||
        reject("distinct survivor count exceeds occurrences")
    grouping = body["grouping"]
    _fields(grouping, _GROUPING_FIELDS, "survivor grouping")
    grouping == Dict{String,Any}(
        "key_semantics" => "complete_exact_invariant_coordinate_equality_only",
        "coordinate_keys_are_category_identities" => false,
        "every_exact_occurrence_preserved" => true,
        "representative_selection_rule" => "lowest_global_slot_ordinal",
        "complete_f_compilation_coalescing_scope" =>
            "one_compilation_per_exact_invariant_coordinate_key",
        "representative_compilation_is_category_deduplication" => false,
    ) || reject("survivor grouping semantics changed")
    body["downstream_status"] == _false_downstream_status() ||
        reject("inventory claimed an unexecuted downstream result")
    body["authorities"] == _false_authorities() ||
        reject("inventory gained authority")
    document["inventory_id"] == _inventory_id(body) ||
        reject("inventory ID does not bind its body")
    occurrences = _validate_occurrences(
        body["occurrences"], occurrence_count, denominator)
    _validate_survivor_structure(
        body["survivors"], distinct_count, occurrences, arm)
    (document=document, occurrences=occurrences)
end

"""Validate a standalone compiler-input inventory and all embedded survivors."""
function validate_seed_survivor_inventory(document; progress=nothing)
    validated = _validate_seed_survivor_inventory_structure(document)
    rows = validated.document["body"]["survivors"]
    _replay_survivor_rows(
        rows, eachindex(rows); progress=progress)
    validated.document
end

"""Validate the whole inventory structure and replay one consumed survivor."""
function select_seed_survivor_for_compilation(
        document, survivor_ordinal; progress=nothing)
    validated = _validate_seed_survivor_inventory_structure(document)
    rows = validated.document["body"]["survivors"]
    ordinal = _machine_positive(survivor_ordinal, "survivor ordinal")
    ordinal <= length(rows) || reject("survivor ordinal is outside the inventory")
    replayed = _replay_survivor_rows(
        rows, (ordinal,); progress=progress)
    (
        inventory=validated.document,
        survivor=rows[ordinal],
        exact_invariant=replayed[ordinal],
    )
end

"""Rebuild the inventory from its complete source run and compare exact bytes."""
function replay_seed_survivor_inventory(
        document, evaluation_root, plan, target, proposal;
        repository_root, progress=nothing)
    validated = validate_seed_survivor_inventory(
        document; progress=progress)
    expected = build_seed_survivor_inventory(
        evaluation_root, plan, target, proposal;
        repository_root=repository_root, progress=progress)
    validated == expected ||
        reject("inventory differs from the complete current-code source replay")
    validated
end

function write_seed_survivor_inventory(path, document; progress=nothing)
    validated = validate_seed_survivor_inventory(
        document; progress=progress)
    InvariantArtifact._write_canonical_document(path, validated)
end

function load_seed_survivor_inventory(path; progress=nothing)
    document = InvariantArtifact._load_canonical_document(path)
    validate_seed_survivor_inventory(document; progress=progress)
end

function load_seed_survivor_for_compilation(
        path, survivor_ordinal; progress=nothing)
    document = InvariantArtifact._load_canonical_document(path)
    select_seed_survivor_for_compilation(
        document, survivor_ordinal; progress=progress)
end

end
