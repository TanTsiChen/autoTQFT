"""Strict exact artifacts for cyclic `Z_n+n` invariant search and replay.

The equation-target artifact contains every mechanically derived pairing/a/c
branch but no proposed `b` values. The exact-invariant artifact contains one
complete low-dimensional tuple consumed by `CyclicNearGroupCuntzCategory`.
Neither is an N/F/R presentation or claims a category verdict. Pairing and
dimension data are reconstructed from canonical cyclic parameters, while
every algebraic value uses the existing `spec@v3` exact-root codec.

Proposal provenance and source-firewall declarations are content-bound but are
not consumed by invariant validation, Cuntz construction, or F compilation.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupInvariantArtifact

using Nemo
using SHA

using ..CyclicNearGroupCuntzCategory
using ..CyclicNearGroupInvariantTarget
using ..Solve

export SCHEMA,
       TARGET_SCHEMA,
       build_exact_invariant_artifact,
       validate_exact_invariant_artifact,
       write_exact_invariant_artifact,
       load_exact_invariant_artifact,
       construct_category_from_exact_invariant_artifact,
       build_equation_target_artifact,
       validate_equation_target_artifact,
       write_equation_target_artifact,
       load_equation_target_artifact

const SCHEMA = "cyclic-near-group-exact-invariants@v1-candidate"
const ID_PREFIX = "cyclic-near-group-exact-invariants-sha256-"
const AUTHORITY =
    "untrusted_exact_cyclic_near_group_invariants_no_category_verdict"
const FAMILY = "cyclic_near_group_n_equals_order"
const PROFILE = "evans_gannon_corollary5_n_equals_order@v1"
const _DOMAIN = Vector{UInt8}(
    codeunits("autoTQFT\0cyclic-near-group-exact-invariants@v1\0"))
const TARGET_SCHEMA = "cyclic-near-group-equation-target@v1-candidate"
const TARGET_ID_PREFIX = "cyclic-near-group-equation-target-sha256-"
const TARGET_AUTHORITY =
    "deterministic_source_blind_equation_target_no_solution_or_category_verdict"
const TARGET_DERIVATION =
    "cyclic-near-group-pairing-quadratic-gauss-branch-enumerator@v1"
const _TARGET_DOMAIN = Vector{UInt8}(
    codeunits("autoTQFT\0cyclic-near-group-equation-target@v1\0"))
const _PRODUCER_KINDS = Set([
    "deterministic_enumerator",
    "deterministic_constructor",
    "exact_solver",
    "main_agent",
    "untrusted_worker",
    "human_proposal",
])
const _FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_existence_authority",
    "category_identity_authority",
    "solution_family_exhaustion_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)
const _TOP_FIELDS = Set(["schema", "artifact_id", "body"])
const _BODY_FIELDS = Set([
    "authority",
    "family",
    "equation_profile",
    "ansatz_key",
    "order",
    "multiplicity",
    "pairing_parameter",
    "a",
    "b",
    "c",
    "source_branch",
    "proposal_origin",
    "source_firewall",
    "compiler_input_complete",
    "category_coordinate_closure_assertion",
    "authorities",
])
const _ORIGIN_FIELDS = Set(["producer_kind", "producer_ruleset"])
const _FIREWALL_FIELDS = Set([
    "exact_literature_solution_values_available_to_proposer",
    "external_database_rows_available_to_proposer",
    "post_freeze_comparison_answers_available_to_proposer",
    "proposal_origin_consumed_by_compiler",
])
const _TARGET_BODY_FIELDS = Set([
    "authority",
    "family",
    "equation_profile",
    "target_role",
    "target_key",
    "derivation_ruleset",
    "order",
    "multiplicity",
    "pairing_parameter_scope",
    "pairing_parameters",
    "pairing_parameter_denominator_complete",
    "delta",
    "pairings",
    "branches",
    "base_branch_count",
    "base_branch_denominator_complete",
    "b_coordinate_count_per_branch",
    "equation_denominator",
    "source_firewall",
    "payload_absence",
    "authorities",
])
const _TARGET_ROLES = Set(["calibration", "blind_discovery"])
const _TARGET_FIREWALL_FIELDS = (
    "exact_literature_solution_values_in_target",
    "known_exact_b_values_in_target",
    "known_complete_category_coordinates_in_target",
    "external_database_rows_in_target",
    "post_freeze_comparison_answers_in_target",
)
const _TARGET_ABSENCE_FIELDS = (
    "b_values_present",
    "f_coordinates_present",
    "r_coordinates_present",
    "category_verdict_present",
    "equivalence_result_present",
    "external_comparison_result_present",
)
const _TARGET_FALSE_AUTHORITIES = (
    _FALSE_AUTHORITIES...,
    "base_branch_identity_authority",
    "equation_solution_existence_authority",
    "candidate_search_completeness_authority",
    "negative_authority",
    "proposal_method_authority",
)

struct InvariantArtifactRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::InvariantArtifactRejected) =
    print(io, "cyclic near-group invariant artifact: ", error.message)

_reject(message) = throw(InvariantArtifactRejected(String(message)))

function _fields(value, expected, label)
    value isa AbstractDict || _reject("$label must be an object")
    all(key isa String for key in keys(value)) ||
        _reject("$label keys must be strings")
    Set(keys(value)) == expected ||
        _reject("$label field set changed")
    nothing
end

function _plain_string(value, label; maximum=200)
    value isa AbstractString && !isempty(value) &&
        ncodeunits(value) <= maximum ||
        _reject("$label must be a bounded nonempty string")
    selected = String(value)
    occursin('\0', selected) && _reject("$label contains a null byte")
    selected
end

function _machine_positive_integer(value, label)
    value isa Integer && !(value isa Bool) ||
        _reject("$label must be an integer, not a boolean")
    1 <= value <= typemax(Int) ||
        _reject("$label is outside the positive addressable range")
    Int(value)
end

function _canonical_pairing_parameter(value, order)
    value isa Integer && !(value isa Bool) ||
        _reject("pairing parameter must be an integer, not a boolean")
    typemin(Int) <= value <= typemax(Int) ||
        _reject("pairing parameter is outside the addressable range")
    parameter = Int(value)
    if order == 1
        parameter == 0 ||
            _reject("the trivial cyclic group requires pairing parameter zero")
    else
        1 <= parameter < order && gcd(parameter, order) == 1 ||
            _reject("pairing parameter is not a canonical unit modulo the order")
    end
    parameter
end

function _canonical_json_bytes(value)
    Vector{UInt8}(codeunits(Solve._cjson(value)))
end

function _artifact_id(body)
    digest = SHA.sha256(vcat(_DOMAIN, _canonical_json_bytes(body)))
    ID_PREFIX * bytes2hex(digest)
end

function _target_artifact_id(body)
    digest = SHA.sha256(vcat(_TARGET_DOMAIN, _canonical_json_bytes(body)))
    TARGET_ID_PREFIX * bytes2hex(digest)
end

_encode_exact(value) = Solve.Verify.Exact.serialize_qqbar(value)

function _decode_exact(value, label)
    decoded = try
        Solve.Verify.rebuild_exact(value)
    catch error
        if error isa Solve.Verify.SpecificationInputError ||
           error isa Solve.Verify.Exact.ExactInputError
            _reject("$label is not a canonical exact algebraic value")
        end
        rethrow(error)
    end
    Solve.Verify.Exact.serialize_qqbar(decoded) == value ||
        _reject("$label does not use the canonical exact algebraic encoding")
    decoded
end

function _decode_exact_vector(value, order, label)
    value isa AbstractVector && length(value) == order ||
        _reject("$label must contain exactly order entries")
    CyclicNearGroupCuntzCategory.Exact[
        _decode_exact(entry, "$label[$index]")
        for (index, entry) in enumerate(value)]
end

function _derived_invariants(body; progress=nothing)
    order = _machine_positive_integer(body["order"], "order")
    multiplicity = _machine_positive_integer(
        body["multiplicity"], "multiplicity")
    multiplicity == order ||
        _reject("only multiplicity equal to the cyclic order is supported")
    pairing_parameter = _canonical_pairing_parameter(
        body["pairing_parameter"], order)
    a = _decode_exact_vector(body["a"], order, "a")
    b = _decode_exact_vector(body["b"], order, "b")
    c = _decode_exact(body["c"], "c")
    source_branch = _plain_string(
        body["source_branch"], "source branch"; maximum=300)

    qorder = CyclicNearGroupCuntzCategory.Q(order)
    delta = (qorder + sqrt(qorder^2 + 4qorder)) / 2
    root = root_of_unity(CyclicNearGroupCuntzCategory.Q, order)
    pairing = [
        root^mod(pairing_parameter * x * y, order)
        for x in 0:(order - 1), y in 0:(order - 1)]
    invariants = (
        order = order,
        multiplicity = multiplicity,
        delta = delta,
        pairing = pairing,
        a = a,
        b = b,
        c = c,
        source_branch = source_branch,
    )
    try
        CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
            invariants; progress=progress)
    catch error
        if error isa ErrorException && startswith(
                error.msg, "cyclic near-group Cuntz construction:")
            _reject("exact invariant equations failed")
        end
        rethrow(error)
    end
    invariants
end

"""Validate one parsed artifact and return its exact compiler input."""
function validate_exact_invariant_artifact(document; progress=nothing)
    _fields(document, _TOP_FIELDS, "artifact")
    document["schema"] == SCHEMA || _reject("schema changed")
    document["artifact_id"] isa String || _reject("artifact ID is not a string")
    body = document["body"]
    _fields(body, _BODY_FIELDS, "artifact body")
    body["authority"] == AUTHORITY || _reject("authority changed")
    body["family"] == FAMILY || _reject("family changed")
    body["equation_profile"] == PROFILE ||
        _reject("equation profile changed")
    _plain_string(body["ansatz_key"], "ansatz key")
    body["compiler_input_complete"] === true ||
        _reject("compiler input is not declared complete")
    body["category_coordinate_closure_assertion"] == "not_claimed" ||
        _reject("invariant artifact claimed category-coordinate closure")

    origin = body["proposal_origin"]
    _fields(origin, _ORIGIN_FIELDS, "proposal origin")
    origin["producer_kind"] in _PRODUCER_KINDS ||
        _reject("producer kind is unsupported")
    _plain_string(origin["producer_ruleset"], "producer ruleset")

    firewall = body["source_firewall"]
    _fields(firewall, _FIREWALL_FIELDS, "source firewall")
    all(firewall[field] === false for field in _FIREWALL_FIELDS) ||
        _reject("source firewall declaration changed")

    authorities = body["authorities"]
    _fields(authorities, Set(_FALSE_AUTHORITIES), "authority boundaries")
    all(authorities[field] === false for field in _FALSE_AUTHORITIES) ||
        _reject("artifact gained authority")
    invariants = _derived_invariants(body; progress=progress)
    document["artifact_id"] == _artifact_id(body) ||
        _reject("artifact ID does not bind the exact body")

    (document = document, invariants = invariants)
end

function _exact_invariant_document(
        invariants;
        pairing_parameter,
        ansatz_key,
        producer_kind,
        producer_ruleset)
    order = invariants.order
    parameter = _canonical_pairing_parameter(pairing_parameter, order)
    root = root_of_unity(CyclicNearGroupCuntzCategory.Q, order)
    expected_pairing = [
        root^mod(parameter * x * y, order)
        for x in 0:(order - 1), y in 0:(order - 1)]
    invariants.pairing == expected_pairing ||
        _reject("pairing parameter does not reconstruct the supplied pairing")
    qorder = CyclicNearGroupCuntzCategory.Q(order)
    expected_delta = (qorder + sqrt(qorder^2 + 4qorder)) / 2
    invariants.delta == expected_delta ||
        _reject("dimension is not the canonical positive n'=n root")
    selected_ansatz = _plain_string(ansatz_key, "ansatz key")
    producer = _plain_string(producer_kind, "producer kind")
    producer in _PRODUCER_KINDS || _reject("producer kind is unsupported")
    ruleset = _plain_string(producer_ruleset, "producer ruleset")

    body = Dict{String,Any}(
        "authority" => AUTHORITY,
        "family" => FAMILY,
        "equation_profile" => PROFILE,
        "ansatz_key" => selected_ansatz,
        "order" => order,
        "multiplicity" => invariants.multiplicity,
        "pairing_parameter" => parameter,
        "a" => [
            Solve.Verify.Exact.serialize_qqbar(value)
            for value in invariants.a],
        "b" => [
            Solve.Verify.Exact.serialize_qqbar(value)
            for value in invariants.b],
        "c" => Solve.Verify.Exact.serialize_qqbar(invariants.c),
        "source_branch" => String(invariants.source_branch),
        "proposal_origin" => Dict{String,Any}(
            "producer_kind" => producer,
            "producer_ruleset" => ruleset,
        ),
        "source_firewall" => Dict{String,Any}(
            field => false for field in _FIREWALL_FIELDS),
        "compiler_input_complete" => true,
        "category_coordinate_closure_assertion" => "not_claimed",
        "authorities" => Dict{String,Any}(
            field => false for field in _FALSE_AUTHORITIES),
    )
    Dict{String,Any}(
        "schema" => SCHEMA,
        "artifact_id" => _artifact_id(body),
        "body" => body,
    )
end

"""Build one authority-free exact invariant artifact from exact values.

The source equations are checked once before serialization.  Re-validating the
freshly serialized body here would run the same expensive exact checker a
second time without crossing a persistence or implementation boundary.
"""
function build_exact_invariant_artifact(
        invariants;
        pairing_parameter,
        ansatz_key,
        producer_kind,
        producer_ruleset,
        progress=nothing)
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
        invariants; progress=progress)
    _exact_invariant_document(
        invariants;
        pairing_parameter=pairing_parameter,
        ansatz_key=ansatz_key,
        producer_kind=producer_kind,
        producer_ruleset=producer_ruleset)
end

"""Serialize invariants proved by the immediately preceding exactification.

This private seam exists only so one in-process exact reconstruction is not
proved repeatedly before its first atomic write.  Persisted bytes still cross
`load_exact_invariant_artifact`, which performs a fresh full exact replay.
"""
function _build_exact_invariant_artifact_from_current_validation(
        invariants;
        pairing_parameter,
        ansatz_key,
        producer_kind,
        producer_ruleset)
    _exact_invariant_document(
        invariants;
        pairing_parameter=pairing_parameter,
        ansatz_key=ansatz_key,
        producer_kind=producer_kind,
        producer_ruleset=producer_ruleset)
end

function _encoded_pairing(branch)
    [
        [_encode_exact(branch.pairing[row, column])
         for column in 1:branch.order]
        for row in 1:branch.order
    ]
end


function _equation_target_body(
        order, target_role, target_key; progress=nothing)
    role = _plain_string(target_role, "target role")
    role in _TARGET_ROLES || _reject("target role is unsupported")
    key = _plain_string(target_key, "target key")
    branches =
        CyclicNearGroupInvariantTarget.enumerate_cyclic_near_group_branches(
            order; progress=progress)
    parameters = sort!(unique(
        branch.pairing_parameter for branch in branches))
    pairings = Any[]
    for parameter in parameters
        matching = filter(
            branch -> branch.pairing_parameter == parameter, branches)
        isempty(matching) && _reject("target pairing branch is absent")
        all(branch -> branch.pairing == first(matching).pairing, matching) ||
            _reject("target pairing branches disagree")
        push!(pairings, Dict{String,Any}(
            "pairing_parameter" => parameter,
            "matrix" => _encoded_pairing(first(matching)),
        ))
    end
    branch_rows = [
        Dict{String,Any}(
            "branch_key" =>
                CyclicNearGroupInvariantTarget.branch_key(branch),
            "pairing_parameter" => branch.pairing_parameter,
            "quadratic_exponent" => branch.quadratic_exponent,
            "cubic_root_index" => branch.cubic_root_index,
            "a" => [_encode_exact(value) for value in branch.a],
            "c" => _encode_exact(branch.c),
        )
        for branch in branches
    ]
    residual_count =
        CyclicNearGroupInvariantTarget.b_equation_denominator(order)
    equation_denominator = Dict{String,Any}(
        "profile" => "evans-gannon-b-residuals@v1",
        "families" => Any[
            Dict("equation" => "B_ZERO", "predicate_count" => 1),
            Dict("equation" => "FOURIER", "predicate_count" => order),
            Dict("equation" => "CONJUGATION", "predicate_count" => order),
            Dict("equation" => "AUTOCORRELATION", "predicate_count" => order),
            Dict("equation" => "CUBIC", "predicate_count" => order^2),
        ],
        "per_branch_residual_count" => residual_count,
        "all_branch_residual_slot_count" =>
            length(branches) * residual_count,
        "denominator_is_not_an_independent_equation_rank" => true,
    )
    body = Dict{String,Any}(
        "authority" => TARGET_AUTHORITY,
        "family" => FAMILY,
        "equation_profile" => PROFILE,
        "target_role" => role,
        "target_key" => key,
        "derivation_ruleset" => TARGET_DERIVATION,
        "order" => order,
        "multiplicity" => order,
        "pairing_parameter_scope" =>
            "all_nondegenerate_cyclic_pairings_by_unit_parameter",
        "pairing_parameters" => parameters,
        "pairing_parameter_denominator_complete" => true,
        "delta" => _encode_exact(first(branches).delta),
        "pairings" => pairings,
        "branches" => branch_rows,
        "base_branch_count" => length(branches),
        "base_branch_denominator_complete" => true,
        "b_coordinate_count_per_branch" => order,
        "equation_denominator" => equation_denominator,
        "source_firewall" => Dict{String,Any}(
            field => false for field in _TARGET_FIREWALL_FIELDS),
        "payload_absence" => Dict{String,Any}(
            field => false for field in _TARGET_ABSENCE_FIELDS),
        "authorities" => Dict{String,Any}(
            field => false for field in _TARGET_FALSE_AUTHORITIES),
    )
    (body = body, branches = branches)
end


"""Build one method-neutral, source-blind finite equation target."""
function build_equation_target_artifact(
        order;
        target_role,
        target_key,
        progress=nothing)
    selected_order = _machine_positive_integer(order, "order")
    derived = _equation_target_body(
        selected_order, target_role, target_key; progress=progress)
    Dict{String,Any}(
        "schema" => TARGET_SCHEMA,
        "artifact_id" => _target_artifact_id(derived.body),
        "body" => derived.body,
    )
end


"""Re-derive and validate a finite source-blind equation target."""
function validate_equation_target_artifact(document; progress=nothing)
    _fields(document, _TOP_FIELDS, "equation target artifact")
    document["schema"] == TARGET_SCHEMA ||
        _reject("equation target schema changed")
    document["artifact_id"] isa String ||
        _reject("equation target artifact ID is not a string")
    body = document["body"]
    _fields(body, _TARGET_BODY_FIELDS, "equation target body")
    order = _machine_positive_integer(body["order"], "order")
    role = _plain_string(body["target_role"], "target role")
    key = _plain_string(body["target_key"], "target key")
    derived = _equation_target_body(order, role, key; progress=progress)
    body == derived.body ||
        _reject("equation target differs from exact source-blind derivation")
    document["artifact_id"] == _target_artifact_id(body) ||
        _reject("equation target artifact ID does not bind the exact body")
    (document = document, branches = derived.branches)
end

function _write_canonical_document(path, validated)
    selected = abspath(String(path))
    parent = dirname(selected)
    isdir(parent) && !islink(parent) ||
        _reject("output parent must be a real existing directory")
    ispath(selected) && _reject("output path must be fresh")
    raw = _canonical_json_bytes(validated)
    handle = try
        Base.Filesystem.open(
            selected,
            Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
                Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        _reject("output could not be created exclusively: " *
                sprint(showerror, error))
    end
    completed = false
    try
        isfile(handle) || _reject("output is not a regular file")
        write(handle, raw)
        flush(handle)
        completed = true
    finally
        close(handle)
        completed || rm(selected; force=true)
    end
    raw
end

function _load_canonical_document(path)
    raw = read(path)
    document = try
        Solve.Verify.load_spec_document(path)
    catch error
        error isa Solve.Verify.SpecificationInputError || rethrow(error)
        _reject("artifact is not duplicate-free exact JSON")
    end
    raw == _canonical_json_bytes(document) ||
        _reject("artifact is not canonical exact JSON")
    document
end

"""Write one canonical exact-invariant artifact to a fresh path."""
function write_exact_invariant_artifact(path, document; progress=nothing)
    validated = validate_exact_invariant_artifact(
        document; progress=progress).document
    _write_canonical_document(path, validated)
end

"""Load canonical exact-invariant bytes with duplicate-key rejection."""
function load_exact_invariant_artifact(path; progress=nothing)
    validate_exact_invariant_artifact(
        _load_canonical_document(path); progress=progress)
end

"""Load one strict artifact and compile it without repeating its equations.

The persisted bytes cross the complete exact invariant checker exactly once
in this process.  Construction then uses only the immediately returned exact
tuple; it does not turn the artifact or this bridge into a category verdict.
The independent general matrix-pentagon verifier remains mandatory.
"""
function construct_category_from_exact_invariant_artifact(
        path; ring=nothing, category=nothing, progress=nothing)
    validated = CyclicNearGroupCuntzCategory._run_progress_stage(
            progress, "CUNTZ_INVARIANT_REPLAY", 1) do
        load_exact_invariant_artifact(path; progress=progress)
    end
    compiled = CyclicNearGroupCuntzCategory.
        _construct_validated_cyclic_near_group_category(
            validated.invariants;
            ring=ring, category=category, progress=progress)
    (
        document=validated.document,
        invariants=validated.invariants,
        category=compiled,
    )
end

"""Write one canonical equation-target artifact to a fresh path."""
function write_equation_target_artifact(path, document; progress=nothing)
    validated = validate_equation_target_artifact(
        document; progress=progress).document
    _write_canonical_document(path, validated)
end

"""Load and exactly re-derive one canonical equation-target artifact."""
function load_equation_target_artifact(path; progress=nothing)
    validate_equation_target_artifact(
        _load_canonical_document(path); progress=progress)
end

end
