"""Archive-atomic complete-F compilation for one exact seed survivor.

Each invocation consumes one survivor from a denominator-complete inventory,
replays only that exact invariant under the current checker, and compiles one
complete fusion-only `spec@v3`.  An interrupted invocation leaves an incomplete
fresh output root and is rerun at a new root; no compiler state or complete F
output is a resume input.  The completion receipt is written last and grants no
category-validity, identity, equivalence, negative, novelty, or lifecycle
authority.  A separate fresh general matrix-pentagon verifier remains
mandatory.
"""
module CyclicNearGroupSeedSurvivorCompilation

using SHA

using ..CyclicNearGroupCuntzCategory
using ..CyclicNearGroupInvariantArtifact
using ..CyclicNearGroupSeedEvaluation
using ..CyclicNearGroupSeedSurvivorInventory
using ..Verify

export SCHEMA,
       SeedSurvivorCompilationRejected,
       compile_seed_survivor_to_complete_f,
       validate_seed_survivor_compilation,
       reopen_seed_survivor_compilation,
       replay_exact_invariant_to_complete_f

const Cuntz = CyclicNearGroupCuntzCategory
const InvariantArtifact = CyclicNearGroupInvariantArtifact
const Evaluation = CyclicNearGroupSeedEvaluation
const Inventory = CyclicNearGroupSeedSurvivorInventory

const SCHEMA = "cyclic-near-group-seed-survivor-compilation@v1-candidate"
const ID_PREFIX =
    "cyclic-near-group-seed-survivor-compilation-sha256-"
const _DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-seed-survivor-compilation@v1\0"))
const _AUTHORITY =
    "exact_survivor_complete_f_compilation_no_category_verdict"
const _COMPILER_PROFILE =
    "cyclic-near-group-cuntz-complete-f@v1"
const _SPEC_FILE = "spec.json"
const _RECEIPT_FILE = "compilation.json"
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
const _TOP_FIELDS = Set(["schema", "compilation_id", "body"])
const _BODY_FIELDS = Set([
    "authority", "compiler_profile", "inventory_id", "arm",
    "survivor_ordinal", "exact_invariant_coordinate_key",
    "representative_global_ordinal", "representative_checkpoint_id",
    "representative_exact_invariant_artifact_id", "compiler_code_identity",
    "order", "multiplicity", "source_branch", "categorical_profile",
    "ring", "category", "spec_file", "spec_byte_count", "spec_sha256",
    "fusion_nonzero_row_count", "F_coordinate_count", "R_coordinate_count",
    "maximum_fusion_multiplicity", "stage_denominators", "completion",
    "interruption_recovery", "authorities",
])
const _STAGE_FIELDS = Set([
    "invariant_replay", "endomorphism_replay", "fusion_basis",
    "F_block_compiler",
])
const _COMPLETION_FIELDS = Set([
    "complete_invariant_replay", "complete_endomorphism_replay",
    "complete_fusion_path_construction", "complete_F_coordinate_emission",
    "general_matrix_pentagon_verification_executed",
    "unknown_coordinates_selected", "general_solver_invoked",
    "braiding_constructed",
])
const _RECOVERY_FIELDS = Set([
    "scope", "partial_compiler_state_persisted",
    "complete_f_used_as_resume_input", "interrupted_root_action",
    "receipt_written_last",
])

struct SeedSurvivorCompilationRejected <: Exception
    message::String
end

function Base.showerror(io::IO, error::SeedSurvivorCompilationRejected)
    print(io, "cyclic near-group seed survivor compilation: ", error.message)
end

reject(message) =
    throw(SeedSurvivorCompilationRejected(String(message)))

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

function _digest(value, label)
    selected = _plain_string(value, label; maximum=64)
    occursin(r"^[0-9a-f]{64}$", selected) || reject("$label is malformed")
    selected
end

_canonical_bytes(value) = Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))

function _compilation_id(body)
    ID_PREFIX * bytes2hex(SHA.sha256(vcat(_DOMAIN, _canonical_bytes(body))))
end

_false_authorities() =
    Dict{String,Any}(field => false for field in _FALSE_AUTHORITIES)

function _stage_denominators(order)
    Dict{String,Any}(
        "invariant_replay" => 1,
        "endomorphism_replay" => 9 * order^2 + 2 * order + 1,
        "fusion_basis" => (order + 1)^3,
        "F_block_compiler" => order^3 * (order + 1),
    )
end

function _expected_near_group_fusion(order, multiplicity)
    labels = [object == order ? "rho" : "g$object" for object in 0:order]
    fusion = Dict{NTuple{3,String},Int}()
    for left in 0:(order - 1), right in 0:(order - 1)
        fusion[(labels[left + 1], labels[right + 1],
                labels[mod(left + right, order) + 1])] = 1
    end
    for group_object in 0:(order - 1)
        label = labels[group_object + 1]
        fusion[(label, "rho", "rho")] = 1
        fusion[("rho", label, "rho")] = 1
        fusion[("rho", "rho", label)] = 1
    end
    fusion[("rho", "rho", "rho")] = multiplicity
    fusion
end

function _expected_F_coordinate_count(labels, unit, fusion)
    nonunit = [label for label in labels if label != unit]
    multiplicity(a, b, c) = get(fusion, (a, b, c), 0)
    sum(
        multiplicity(a, b, e) * multiplicity(e, c, d) *
        multiplicity(b, c, f) * multiplicity(a, f, d)
        for a in nonunit, b in nonunit, c in nonunit,
            d in labels, e in labels, f in labels;
        init=0)
end

function _expected_presentation(invariants, survivor)
    order = invariants.order
    key_suffix = last(survivor["exact_invariant_coordinate_key"], 12)
    (
        ring="Z$(order)+$(order)-near-group-ring",
        category="Z$(order)+$(order)-Cuntz-survivor-$key_suffix",
    )
end

_completion() = Dict{String,Any}(
    "complete_invariant_replay" => true,
    "complete_endomorphism_replay" => true,
    "complete_fusion_path_construction" => true,
    "complete_F_coordinate_emission" => true,
    "general_matrix_pentagon_verification_executed" => false,
    "unknown_coordinates_selected" => false,
    "general_solver_invoked" => false,
    "braiding_constructed" => false,
)

_interruption_recovery() = Dict{String,Any}(
    "scope" => "none_fresh_output_root_per_survivor",
    "partial_compiler_state_persisted" => false,
    "complete_f_used_as_resume_input" => false,
    "interrupted_root_action" => "retain_incomplete_and_rerun_at_fresh_root",
    "receipt_written_last" => true,
)

function _receipt_body(
        inventory, survivor, exact_invariant, category, spec_raw,
        code_identity)
    invariants = exact_invariant.invariants
    Dict{String,Any}(
        "authority" => _AUTHORITY,
        "compiler_profile" => _COMPILER_PROFILE,
        "inventory_id" => inventory["inventory_id"],
        "arm" => inventory["body"]["arm"],
        "survivor_ordinal" => survivor["survivor_ordinal"],
        "exact_invariant_coordinate_key" =>
            survivor["exact_invariant_coordinate_key"],
        "representative_global_ordinal" =>
            survivor["representative_global_ordinal"],
        "representative_checkpoint_id" =>
            survivor["representative_checkpoint_id"],
        "representative_exact_invariant_artifact_id" =>
            survivor["representative_exact_invariant_artifact_id"],
        "compiler_code_identity" => code_identity,
        "order" => invariants.order,
        "multiplicity" => invariants.multiplicity,
        "source_branch" => invariants.source_branch,
        "categorical_profile" => category.categorical_profile,
        "ring" => category.ring,
        "category" => category.category,
        "spec_file" => _SPEC_FILE,
        "spec_byte_count" => length(spec_raw),
        "spec_sha256" => bytes2hex(SHA.sha256(spec_raw)),
        "fusion_nonzero_row_count" => length(category.fusion),
        "F_coordinate_count" =>
            sum(length(block) for block in values(category.F); init=0),
        "R_coordinate_count" =>
            sum(length(block) for block in values(category.R); init=0),
        "maximum_fusion_multiplicity" => category.maximum_multiplicity,
        "stage_denominators" => _stage_denominators(invariants.order),
        "completion" => _completion(),
        "interruption_recovery" => _interruption_recovery(),
        "authorities" => _false_authorities(),
    )
end

function _spec_observations(path)
    selected = abspath(String(path))
    isfile(selected) && !islink(selected) ||
        reject("compiled spec must be a regular file")
    raw = read(selected)
    document = try
        Verify.load_spec_document(selected)
    catch error
        error isa InterruptException && rethrow()
        reject("compiled spec is not strict JSON: " * sprint(showerror, error))
    end
    _canonical_bytes(document) == raw ||
        reject("compiled spec is not canonical exact JSON")
    envelope = try
        Verify._load_matrix_spec_envelope(selected)
    catch error
        error isa InterruptException && rethrow()
        reject("compiled spec is not a valid exact matrix envelope: " *
            sprint(showerror, error))
    end
    expected_fields = Set([
        "schema", "indexing", "ring", "cat", "labels", "unit", "N",
        "F", "R", "unrecognised", "multiplicity_free"])
    _fields(document, expected_fields, "compiled spec")
    document["schema"] == "spec@v3" || reject("compiled spec schema changed")
    document["indexing"] == "multiplicity@v2" ||
        reject("compiled spec indexing changed")
    document["N"] isa AbstractVector || reject("compiled N table is absent")
    document["F"] isa AbstractDict || reject("compiled F table is absent")
    document["R"] isa AbstractDict || reject("compiled R table is absent")
    labels, unit, fusion, _, _ = envelope.data
    multiplicities = Int[]
    for row in document["N"]
        row isa AbstractVector && length(row) == 4 ||
            reject("compiled N row is malformed")
        push!(multiplicities, _machine_positive(row[4], "fusion multiplicity"))
    end
    isempty(multiplicities) && reject("compiled N table is empty")
    expected_F_count = _expected_F_coordinate_count(labels, unit, fusion)
    length(document["F"]) == expected_F_count ||
        reject("compiled F table does not cover its exact coordinate denominator")
    (
        raw=raw,
        document=document,
        fusion_count=length(document["N"]),
        F_count=length(document["F"]),
        R_count=length(document["R"]),
        maximum_multiplicity=maximum(multiplicities),
        fusion=fusion,
        expected_F_count=expected_F_count,
    )
end

"""Reconstruct a complete F presentation from one exact source artifact.

This is a narrow scientific bridge, not a new receipt type: it revalidates the
source equations, reconstructs the full Cuntz presentation, and requires its
canonical bytes to equal an already materialized complete spec.  Category
validity and equivalence remain separate verification steps.
"""
function replay_exact_invariant_to_complete_f(
        exact_invariant_document, spec_path; progress=nothing)
    exact_invariant = try
        InvariantArtifact.validate_exact_invariant_artifact(
            exact_invariant_document)
    catch error
        error isa InterruptException && rethrow()
        reject("source-to-F replay received an invalid exact invariant: " *
            sprint(showerror, error))
    end
    observed = _spec_observations(spec_path)
    category = Cuntz.construct_cyclic_near_group_category(
        exact_invariant.invariants;
        ring=observed.document["ring"],
        category=observed.document["cat"],
        progress=progress)
    expected_raw = mktemp() do path, io
        close(io)
        Verify.SpecIO.emit_matrix_spec(
            category.labels, category.unit, category.fusion, category.F,
            path;
            rblocks=category.R,
            ring=category.ring,
            cat=category.category)
        read(path)
    end
    expected_raw == observed.raw ||
        reject("complete F presentation differs from exact source replay")
    (
        exact_invariant_artifact_id=exact_invariant.document["artifact_id"],
        spec_sha256=bytes2hex(SHA.sha256(observed.raw)),
        spec_byte_count=length(observed.raw),
        fusion_nonzero_row_count=observed.fusion_count,
        F_coordinate_count=observed.F_count,
        R_coordinate_count=observed.R_count,
        complete_exact_byte_match=true,
    )
end

function _validate_receipt(
        document, inventory, survivor, exact_invariant, spec_path;
        observations=nothing)
    _fields(document, _TOP_FIELDS, "compilation receipt")
    document["schema"] == SCHEMA || reject("compilation schema changed")
    document["compilation_id"] isa String ||
        reject("compilation ID is not text")
    body = document["body"]
    _fields(body, _BODY_FIELDS, "compilation receipt body")
    body["authority"] == _AUTHORITY || reject("compilation authority changed")
    body["compiler_profile"] == _COMPILER_PROFILE ||
        reject("compiler profile changed")
    body["inventory_id"] == inventory["inventory_id"] &&
        body["arm"] == inventory["body"]["arm"] ||
        reject("compilation inventory binding changed")
    for field in (
            "survivor_ordinal", "exact_invariant_coordinate_key",
            "representative_global_ordinal", "representative_checkpoint_id",
            "representative_exact_invariant_artifact_id")
        body[field] == survivor[field] ||
            reject("compilation survivor binding changed at $field")
    end
    try
        Evaluation._validate_code_identity(body["compiler_code_identity"])
    catch error
        error isa InterruptException && rethrow()
        reject("compiler code identity is invalid: " * sprint(showerror, error))
    end
    invariants = exact_invariant.invariants
    body["order"] == invariants.order &&
        body["multiplicity"] == invariants.multiplicity &&
        body["source_branch"] == invariants.source_branch ||
        reject("compilation exact invariant binding changed")
    body["categorical_profile"] == "fusion_category" ||
        reject("compilation category profile changed")
    presentation = _expected_presentation(invariants, survivor)
    body["ring"] == presentation.ring &&
        body["category"] == presentation.category ||
        reject("compilation presentation binding changed")
    body["spec_file"] == _SPEC_FILE || reject("compiled spec filename changed")
    basename(spec_path) == _SPEC_FILE || reject("compiled spec path changed")
    observations = observations === nothing ?
        _spec_observations(spec_path) : observations
    _machine_positive(body["spec_byte_count"], "spec byte count") ==
        length(observations.raw) || reject("compiled spec byte count changed")
    _digest(body["spec_sha256"], "compiled spec digest") ==
        bytes2hex(SHA.sha256(observations.raw)) ||
        reject("compiled spec digest changed")
    body["ring"] == observations.document["ring"] &&
        body["category"] == observations.document["cat"] ||
        reject("compiled spec labels changed")
    expected_labels = [
        object == invariants.order ? "rho" : "g$object"
        for object in 0:invariants.order]
    observations.document["labels"] == expected_labels &&
        observations.document["unit"] == "g0" ||
        reject("compiled object basis changed")
    observations.document["unrecognised"] == Any[] ||
        reject("compiled spec retained unrecognised coordinates")
    observations.document["multiplicity_free"] === false ||
        reject("Z5 compilation lost genuine multiplicity")
    observations.fusion == _expected_near_group_fusion(
        invariants.order, invariants.multiplicity) ||
        reject("compiled fusion table is not the complete cyclic near-group ring")
    observations.F_count == observations.expected_F_count ||
        reject("compiled F-coordinate denominator changed")
    for (field, observed) in (
            ("fusion_nonzero_row_count", observations.fusion_count),
            ("F_coordinate_count", observations.F_count),
            ("R_coordinate_count", observations.R_count),
            ("maximum_fusion_multiplicity",
             observations.maximum_multiplicity))
        _machine_nonnegative(body[field], field) == observed ||
            reject("compiled spec accounting changed at $field")
    end
    body["R_coordinate_count"] == 0 ||
        reject("fusion-only compilation unexpectedly gained R coordinates")
    body["maximum_fusion_multiplicity"] == invariants.multiplicity ||
        reject("maximum fusion multiplicity changed")
    _fields(body["stage_denominators"], _STAGE_FIELDS, "stage denominators")
    body["stage_denominators"] == _stage_denominators(invariants.order) ||
        reject("compiler stage denominators changed")
    _fields(body["completion"], _COMPLETION_FIELDS, "completion flags")
    body["completion"] == _completion() ||
        reject("compilation completion flags changed")
    _fields(
        body["interruption_recovery"], _RECOVERY_FIELDS,
        "interruption recovery")
    body["interruption_recovery"] == _interruption_recovery() ||
        reject("compiler interruption boundary changed")
    body["authorities"] == _false_authorities() ||
        reject("compilation gained authority")
    document["compilation_id"] == _compilation_id(body) ||
        reject("compilation ID does not bind its body")
    document
end

function _build_receipt(
        inventory, survivor, exact_invariant, category, spec_path,
        code_identity; observations=nothing)
    observations = observations === nothing ?
        _spec_observations(spec_path) : observations
    body = _receipt_body(
        inventory, survivor, exact_invariant, category,
        observations.raw, code_identity)
    document = Dict{String,Any}(
        "schema" => SCHEMA,
        "compilation_id" => _compilation_id(body),
        "body" => body,
    )
    _validate_receipt(
        document, inventory, survivor, exact_invariant, spec_path;
        observations=observations)
end

"""Compile one selected survivor into a fresh, non-resumable output root."""
function compile_seed_survivor_to_complete_f(
        inventory_path, survivor_ordinal, output_root;
        repository_root, code_identity, progress=nothing)
    root = Evaluation.guard_external_work_root(
        repository_root, output_root; must_exist=false)
    identity = try
        Evaluation._validate_code_identity(code_identity)
    catch error
        error isa InterruptException && rethrow()
        reject("compiler code identity is invalid: " * sprint(showerror, error))
    end
    selected = Inventory.load_seed_survivor_for_compilation(
        inventory_path, survivor_ordinal; progress=progress)
    try
        mkdir(root)
    catch error
        reject("fresh compiler output root could not be created: " *
            sprint(showerror, error))
    end
    survivor = selected.survivor
    presentation = _expected_presentation(
        selected.exact_invariant.invariants, survivor)
    category = Cuntz.construct_cyclic_near_group_category(
        selected.exact_invariant.invariants;
        ring=presentation.ring,
        category=presentation.category,
        progress=progress)
    spec_path = joinpath(root, _SPEC_FILE)
    partial_path = spec_path * ".partial-$(getpid())-$(time_ns())"
    serialization_units =
        sum(length(block) for block in values(category.F); init=0) +
        sum(length(block) for block in values(category.R); init=0) + 1
    Cuntz._run_counted_progress_stage(
            progress, "CUNTZ_SPEC_COORDINATE_SERIALIZATION",
            serialization_units) do advance
        Verify.SpecIO.emit_matrix_spec(
            category.labels, category.unit, category.fusion, category.F,
            partial_path;
            rblocks=category.R, ring=category.ring, cat=category.category,
            coordinate_advance=advance)
    end
    receipt = Cuntz._run_progress_stage(
            progress, "CUNTZ_COMPILATION_RECEIPT", 1) do
        observations = _spec_observations(partial_path)
        mv(partial_path, spec_path; force=false)
        read(spec_path) == observations.raw ||
            reject("compiled spec changed across its completion rename")
        completed = _build_receipt(
            selected.inventory, survivor, selected.exact_invariant,
            category, spec_path, identity; observations=observations)
        receipt_path = joinpath(root, _RECEIPT_FILE)
        partial_receipt =
            receipt_path * ".partial-$(getpid())-$(time_ns())"
        InvariantArtifact._write_canonical_document(
            partial_receipt, completed)
        mv(partial_receipt, receipt_path; force=false)
        completed
    end
    receipt
end

"""Validate one completed compilation against its selected inventory source."""
function validate_seed_survivor_compilation(
        document, inventory, survivor_ordinal, spec_path;
        progress=nothing)
    selected = Inventory.select_seed_survivor_for_compilation(
        inventory, survivor_ordinal; progress=progress)
    _validate_receipt(
        document, selected.inventory, selected.survivor,
        selected.exact_invariant, spec_path)
end

"""Reopen only roots whose spec and receipt both closed normally."""
function reopen_seed_survivor_compilation(
        output_root, inventory_path, survivor_ordinal;
        repository_root, progress=nothing)
    root = Evaluation.guard_external_work_root(
        repository_root, output_root; must_exist=true)
    Set(readdir(root)) == Set([_SPEC_FILE, _RECEIPT_FILE]) ||
        reject("compiler output root is incomplete or contains extra files")
    inventory = InvariantArtifact._load_canonical_document(inventory_path)
    receipt = InvariantArtifact._load_canonical_document(
        joinpath(root, _RECEIPT_FILE))
    validate_seed_survivor_compilation(
        receipt, inventory, survivor_ordinal, joinpath(root, _SPEC_FILE);
        progress=progress)
end

end
