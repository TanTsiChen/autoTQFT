"""Strict exact artifacts for finite abelian `G+|G|` source replay.

The equation-target artifact contains every mechanically derived pairing/a/c
branch but no proposed `b` values. The exact-invariant artifact contains one
complete low-dimensional tuple consumed by `CyclicNearGroupCuntzCategory`.
Neither is an N/F/R presentation or claims a category verdict. The original
cyclic contract reconstructs its pairing from one parameter. The explicit
abelian contract instead supplies cyclic factors and the whole pairing; both
use the same source equations, exact-root codec and complete Cuntz compiler.
The abelian contract makes no converse/classification assertion.

Proposal provenance and source-firewall declarations are content-bound but are
not consumed by invariant validation, Cuntz construction, or F compilation.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupInvariantArtifact

using Nemo
using SHA

using ..CyclicNearGroupCuntzCategory
using ..CyclicNearGroupInvariantTarget
using ..Verify
import ..Verify: CoefficientFields

export SCHEMA,
       ABELIAN_SCHEMA,
       TARGET_SCHEMA,
       encode_exact_invariant_artifact,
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
const ABELIAN_SCHEMA = "abelian-near-group-exact-invariants@v1-candidate"
const _ABELIAN_FAMILY = "finite_abelian_near_group_n_equals_order"
const _ABELIAN_PROFILE = "evans_gannon_finite_abelian_n_equals_order@v1"
const _ABELIAN_AUTHORITY = "untrusted_exact_abelian_near_group_invariants_no_category_verdict"
const _ABELIAN_DOMAIN = Vector{UInt8}(
    codeunits("autoTQFT\0abelian-near-group-exact-invariants@v1\0"))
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
const _ABELIAN_BODY_FIELDS = union(
    setdiff(_BODY_FIELDS, Set(["pairing_parameter"])), Set(["group_orders", "pairing"]))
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

function _canonical_group_orders(value, order)
    value isa Union{Tuple,AbstractVector} && length(value) >= 2 ||
        _reject("explicit abelian sources require noncyclic invariant factors")
    orders = Tuple(_machine_positive_integer(q, "group factor") for q in value)
    all(q -> q >= 2, orders) && prod(BigInt(q) for q in orders) == order &&
        all(orders[i+1] % orders[i] == 0 for i in 1:length(orders)-1) ||
        _reject("group factors are not canonical invariant factors of the declared order")
    orders
end

function _canonical_json_bytes(value)
    Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))
end

function _artifact_id(body)
    abelian = body["family"] == _ABELIAN_FAMILY
    digest = SHA.sha256(vcat(abelian ? _ABELIAN_DOMAIN : _DOMAIN, _canonical_json_bytes(body)))
    (abelian ? "abelian-near-group-exact-invariants-sha256-" : ID_PREFIX) * bytes2hex(digest)
end

function _target_artifact_id(body)
    digest = SHA.sha256(vcat(_TARGET_DOMAIN, _canonical_json_bytes(body)))
    TARGET_ID_PREFIX * bytes2hex(digest)
end

_encode_exact(value) = Verify.Exact.serialize_qqbar(value)

function _decode_exact(value, label)
    decoded = try
        Verify.rebuild_exact(value)
    catch error
        if error isa Verify.SpecificationInputError ||
           error isa Verify.Exact.ExactInputError
            _reject("$label is not a canonical exact algebraic value")
        end
        rethrow(error)
    end
    Verify.Exact.serialize_qqbar(decoded) == value ||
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

function _derived_invariants(body; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    order = _machine_positive_integer(body["order"], "order")
    multiplicity = _machine_positive_integer(
        body["multiplicity"], "multiplicity")
    multiplicity == order ||
        _reject("only multiplicity equal to the cyclic order is supported")
    abelian = body["family"] == _ABELIAN_FAMILY
    group_orders = if abelian
        body["group_orders"] isa AbstractVector || _reject("group orders must be an array")
        _canonical_group_orders(body["group_orders"], order)
    else
        nothing
    end
    a = _decode_exact_vector(body["a"], order, "a")
    b = _decode_exact_vector(body["b"], order, "b")
    c = _decode_exact(body["c"], "c")
    source_branch = _plain_string(
        body["source_branch"], "source branch"; maximum=300)

    qorder = CyclicNearGroupCuntzCategory.Q(order)
    delta = (qorder + sqrt(qorder^2 + 4qorder)) / 2
    pairing = if abelian
        rows = body["pairing"]
        rows isa AbstractVector && length(rows) == order || _reject("pairing row count changed")
        decoded = [_decode_exact_vector(row, order, "pairing row") for row in rows]
        [decoded[x][y] for x in 1:order, y in 1:order]
    else
        parameter = _canonical_pairing_parameter(body["pairing_parameter"], order)
        root = root_of_unity(CyclicNearGroupCuntzCategory.Q, order)
        [root^mod(parameter * x * y, order) for x in 0:(order - 1), y in 0:(order - 1)]
    end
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
    abelian && (invariants = merge(invariants, (group_orders=group_orders,)))
    coefficient_home = nothing
    try
        if coefficient_arithmetic == :qqbar
            CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
                invariants; progress=progress)
        else
            parameters = _source_field_parameters(invariants, progress;
                proposed_coefficient_home=proposed_coefficient_home)
            coefficient_home = parameters.home
            CyclicNearGroupCuntzCategory.visit_cyclic_near_group_b_residuals(
                    order, parameters.delta, parameters.pairing, parameters.a,
                    parameters.b, parameters.c, parameters.sqrt_order,
                    parameters.conjugate_pairing, parameters.conjugate_b;
                    progress=progress, group_orders=group_orders) do equation
                iszero(equation.residual) || _reject("exact invariant equations failed")
            end
        end
    catch error
        if error isa ErrorException && startswith(
                error.msg, "cyclic near-group Cuntz construction:")
            _reject("exact invariant equations failed")
        end
        rethrow(error)
    end
    (invariants=invariants, coefficient_home=coefficient_home)
end

"""Validate one parsed artifact and return its exact compiler input.

The opt-in source field evaluates every original equation after proving its
embedding faithful and replaying all input coordinates, including conjugates.
Its returned coefficient home is process-local arithmetic, not saved evidence
or a permission to skip validation when the artifact is reopened.
A supplied coefficient home is an untrusted arithmetic proposal, not a cache
of accepted equations. Its embedding, every actual source/conjugate image and
all source equations are checked on every use; no producer identity is trusted.
"""
function validate_exact_invariant_artifact(
        document; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    coefficient_arithmetic in (:qqbar, :relative_field) ||
        error("unsupported invariant coefficient arithmetic")
    proposed_coefficient_home === nothing || (coefficient_arithmetic == :relative_field &&
        proposed_coefficient_home isa CoefficientFields.CoefficientHome) ||
        error("a proposed coefficient home requires relative-field arithmetic")
    _fields(document, _TOP_FIELDS, "artifact")
    document["schema"] in (SCHEMA, ABELIAN_SCHEMA) || _reject("schema changed")
    abelian = document["schema"] == ABELIAN_SCHEMA
    document["artifact_id"] isa String || _reject("artifact ID is not a string")
    body = document["body"]
    _fields(body, abelian ? _ABELIAN_BODY_FIELDS : _BODY_FIELDS, "artifact body")
    body["authority"] == (abelian ? _ABELIAN_AUTHORITY : AUTHORITY) || _reject("authority changed")
    body["family"] == (abelian ? _ABELIAN_FAMILY : FAMILY) || _reject("family changed")
    body["equation_profile"] == (abelian ? _ABELIAN_PROFILE : PROFILE) ||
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
    all(firewall[field] isa Bool for field in _FIREWALL_FIELDS) &&
        firewall["proposal_origin_consumed_by_compiler"] === false &&
        (abelian || all(firewall[field] === false for field in _FIREWALL_FIELDS)) ||
        _reject("source firewall declaration changed")

    authorities = body["authorities"]
    _fields(authorities, Set(_FALSE_AUTHORITIES), "authority boundaries")
    all(authorities[field] === false for field in _FALSE_AUTHORITIES) ||
        _reject("artifact gained authority")
    derived = _derived_invariants(body;
        progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home)
    document["artifact_id"] == _artifact_id(body) ||
        _reject("artifact ID does not bind the exact body")

    result = (document=document, invariants=derived.invariants)
    coefficient_arithmetic == :qqbar ? result :
        merge(result, (coefficient_home=derived.coefficient_home,))
end

"""Encode exact proposal values without proving their source equations.

All authority flags remain false. Use this after in-process exactification
to avoid repeating its exact check merely for serialization. This encoding
is not acceptance evidence: persisted compiler inputs must still cross the
full `load_exact_invariant_artifact` validation boundary.
"""
function encode_exact_invariant_artifact(
        invariants;
        pairing_parameter=nothing,
        ansatz_key,
        producer_kind,
        producer_ruleset,
        source_firewall=nothing)
    order = invariants.order
    group_orders = CyclicNearGroupCuntzCategory._group_orders(invariants)
    abelian = group_orders !== nothing
    parameter = if abelian
        pairing_parameter === nothing || _reject("explicit abelian sources do not use a cyclic pairing parameter")
        group_orders = _canonical_group_orders(group_orders, order)
        size(invariants.pairing) == (order, order) || _reject("pairing shape changed")
        nothing
    else
        p = _canonical_pairing_parameter(pairing_parameter, order)
        root = root_of_unity(CyclicNearGroupCuntzCategory.Q, order)
        invariants.pairing == [root^mod(p * x * y, order)
            for x in 0:(order - 1), y in 0:(order - 1)] ||
            _reject("pairing parameter does not reconstruct the supplied pairing")
        p
    end
    qorder = CyclicNearGroupCuntzCategory.Q(order)
    expected_delta = (qorder + sqrt(qorder^2 + 4qorder)) / 2
    invariants.delta == expected_delta ||
        _reject("dimension is not the canonical positive n'=n root")
    selected_ansatz = _plain_string(ansatz_key, "ansatz key")
    producer = _plain_string(producer_kind, "producer kind")
    producer in _PRODUCER_KINDS || _reject("producer kind is unsupported")
    ruleset = _plain_string(producer_ruleset, "producer ruleset")

    body = Dict{String,Any}(
        "authority" => abelian ? _ABELIAN_AUTHORITY : AUTHORITY,
        "family" => abelian ? _ABELIAN_FAMILY : FAMILY,
        "equation_profile" => abelian ? _ABELIAN_PROFILE : PROFILE,
        "ansatz_key" => selected_ansatz,
        "order" => order,
        "multiplicity" => invariants.multiplicity,
        "a" => [
            Verify.Exact.serialize_qqbar(value)
            for value in invariants.a],
        "b" => [
            Verify.Exact.serialize_qqbar(value)
            for value in invariants.b],
        "c" => Verify.Exact.serialize_qqbar(invariants.c),
        "source_branch" => String(invariants.source_branch),
        "proposal_origin" => Dict{String,Any}(
            "producer_kind" => producer,
            "producer_ruleset" => ruleset,
        ),
        "source_firewall" => source_firewall === nothing ? Dict{String,Any}(
            field => false for field in _FIREWALL_FIELDS) : deepcopy(source_firewall),
        "compiler_input_complete" => true,
        "category_coordinate_closure_assertion" => "not_claimed",
        "authorities" => Dict{String,Any}(
            field => false for field in _FALSE_AUTHORITIES),
    )
    if abelian
        body["group_orders"] = collect(group_orders)
        body["pairing"] = [[_encode_exact(invariants.pairing[x, y]) for y in 1:order]
                           for x in 1:order]
    else
        body["pairing_parameter"] = parameter
    end
    Dict{String,Any}(
        "schema" => abelian ? ABELIAN_SCHEMA : SCHEMA,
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
        pairing_parameter=nothing,
        ansatz_key,
        producer_kind,
        producer_ruleset,
        progress=nothing,
        source_firewall=nothing)
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
        invariants; progress=progress)
    encode_exact_invariant_artifact(
        invariants;
        pairing_parameter=pairing_parameter,
        ansatz_key=ansatz_key,
        producer_kind=producer_kind,
        producer_ruleset=producer_ruleset,
        source_firewall=source_firewall)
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
        Verify.load_spec_document(path)
    catch error
        error isa Verify.SpecificationInputError || rethrow(error)
        _reject("artifact is not duplicate-free exact JSON")
    end
    raw == _canonical_json_bytes(document) ||
        _reject("artifact is not canonical exact JSON")
    document
end

"""Write one canonical exact-invariant artifact to a fresh path."""
function write_exact_invariant_artifact(
        path, document; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    validated = validate_exact_invariant_artifact(
        document; progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home).document
    _write_canonical_document(path, validated)
end

"""Load canonical exact-invariant bytes with duplicate-key rejection."""
function load_exact_invariant_artifact(
        path; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    validate_exact_invariant_artifact(
        _load_canonical_document(path);
        progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home)
end

function _checked_field_coordinates(home, sources, progress;
        phase="CUNTZ_BASE_COEFFICIENT_REPLAY")
    Cuntz = CyclicNearGroupCuntzCategory
    home.field === nothing && error("cyclic dimension requires a nonrational field")
    base = home.field
    CoefficientFields.is_faithful_embedding(base, home.embedding_root) ||
        error("coefficient embedding is not injective")
    polynomial_ring, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    coordinates = Dict{Cuntz.Exact,Any}()
    Cuntz._run_counted_progress_stage(progress, phase, length(sources)) do advance
        for (ordinal, value) in enumerate(sources)
            coordinates[value] = if haskey(home.val2field, value)
                home.val2field[value]
            else
                polynomial = Nemo.minpoly(polynomial_ring, value)
                Nemo.degree(polynomial) == 1 || error("source coordinate is absent")
                base(-Nemo.coeff(polynomial, 0) / Nemo.coeff(polynomial, 1))
            end
            parent(coordinates[value]) === base || error("source coordinate is in another field")
            CoefficientFields.embedded_value_equals(base, home.embedding_root, coordinates[value], value) ||
                error("base coefficient coordinate failed exact replay")
            advance(("BASE_COEFFICIENT", ordinal))
        end
    end
    coordinates
end

function _source_field_parameters(invariants, progress; proposed_coefficient_home=nothing)
    Cuntz = CyclicNearGroupCuntzCategory
    n = invariants.order
    group_orders = Cuntz._group_orders(invariants)
    Cuntz.validate_cyclic_near_group_base(n, invariants.multiplicity,
        invariants.delta, invariants.pairing, invariants.a, invariants.c;
        group_orders=group_orders)
    length(invariants.b) == n && all(v -> v isa Cuntz.Exact, invariants.b) ||
        _reject("b must contain one exact value per group element")
    sqrt_order = sqrt(Cuntz.Q(n))
    conjugate_pairing, conjugate_b = conj.(invariants.pairing), conj.(invariants.b)
    sources = unique(vcat(vec(invariants.pairing), invariants.a, invariants.b,
        vec(conjugate_pairing), conjugate_b,
        Cuntz.Exact[invariants.delta, sqrt_order, invariants.c]))
    started = time_ns()
    native_progress = (phase, kind, id, ordinal, count, state; message="") ->
        Cuntz._emit_progress(progress, phase, state,
            state == "STARTED" ? ordinal - 1 : ordinal, count, started;
            coordinate=(kind, id, message))
    rational = proposed_coefficient_home === nothing && group_orders === nothing ?
        CyclicNearGroupInvariantTarget.z13_source_field_coordinates(
            invariants; progress=progress) : nothing
    home = if proposed_coefficient_home !== nothing
        proposed_coefficient_home
    elseif rational !== nothing
        field,_ = Nemo.number_field(rational.polynomial,"source";cached=false,check=false)
        # A proposal only. The common checker below must prove injectivity
        # and every actual coordinate before any source equation is used.
        CoefficientFields.CoefficientHome("embedded_primitive@v1",field,rational.root,
            Dict(value=>field(p) for (value,p) in rational.coordinates),nothing)
    else
        supplied = group_orders !== nothing ? nothing : n==15 ?
            CyclicNearGroupInvariantTarget.z15_source_field_coordinates(invariants;progress=progress) :
            CyclicNearGroupInvariantTarget.z14_source_field_coordinates(invariants;progress=progress)
        supplied === nothing ?
            CoefficientFields.relative_coefficient_home(sources; progress=native_progress) :
            CoefficientFields.relative_coefficient_home(supplied.field, supplied.base_root,
                supplied.polynomial, supplied.root, supplied.coordinates;
                progress=native_progress, descriptor=false, keep_relative=n==15)
    end
    coordinates = _checked_field_coordinates(home, sources, progress;
        phase="CYCLIC_SOURCE_FIELD_REPLAY")
    mapped(values) = map(value -> coordinates[value], values)
    (home=home, delta=coordinates[invariants.delta], sqrt_order=coordinates[sqrt_order],
        pairing=mapped(invariants.pairing), a=mapped(invariants.a),
        b=mapped(invariants.b), c=coordinates[invariants.c],
        conjugate_pairing=mapped(conjugate_pairing), conjugate_b=mapped(conjugate_b))
end

function _relative_coefficient_image(invariants, progress; base_home=nothing)
    Cuntz = CyclicNearGroupCuntzCategory
    started = time_ns()
    native_progress = (phase, kind, id, ordinal, count, state; message="") ->
        Cuntz._emit_progress(progress, phase, state,
            state == "STARTED" ? ordinal - 1 : ordinal, count, started;
            coordinate=(kind, id, message))
    sqrt_delta = sqrt(invariants.delta)
    sources = unique(vcat(vec(invariants.pairing), invariants.a, invariants.b,
        Cuntz.Exact[invariants.c, invariants.delta, sqrt(Cuntz.Q(invariants.order))]))
    home = base_home === nothing ?
        CoefficientFields.relative_coefficient_home(sources; progress=native_progress) : base_home
    coordinates = _checked_field_coordinates(home, sources, progress)
    base = home.field
    polynomial_ring, t = Nemo.polynomial_ring(base, "t")
    # The checked base already contains delta. Only its selected square root
    # is needed, not the other conjugate dimension's roots.
    factorization = CoefficientFields.observed_field_factorization(
        base, t^2 - coordinates[invariants.delta]; progress=native_progress,
        unit_id="cuntz-sqrt-delta")
    embedding = (value, precision) -> Nemo.AcbField(precision; cached=false)(
        CoefficientFields.embedded_value(base, home.embedding_root, value))
    factor = CoefficientFields.certified_embedded_factor(
        sqrt_delta, embedding, factorization; progress=native_progress,
        unit_id="cuntz-sqrt-delta")
    field, generator = Cuntz._run_counted_progress_stage(
            progress, "CUNTZ_SQRT_DELTA_EXTENSION", 1) do advance
        if Nemo.degree(factor) == 1
            advance(("RELATIVE_DEGREE", 1))
            return (base, Nemo.divexact(-Nemo.coeff(factor, 0), Nemo.coeff(factor, 1)))
        end
        extension = Nemo.number_field(factor, "sqrt_delta"; cached=false, check=false)
        advance(("RELATIVE_DEGREE", Nemo.degree(first(extension))))
        extension
    end
    for value in sources
        coordinates[value] = field(coordinates[value])
    end
    coordinates[sqrt_delta] = generator
    image_equals = function(value, expected)
        parent(value) === field || error("coefficient image is in another field")
        field === base && return CoefficientFields.embedded_value_equals(
            base, home.embedding_root, value, expected)
        # Source and many derived coordinates lie in the base field. Check
        # their exact image directly instead of constructing a high-degree
        # QQBar value merely to compare it with an already known one.
        if all(power -> iszero(Nemo.coeff(value, power)), 1:(Nemo.degree(field) - 1))
            return CoefficientFields.embedded_value_equals(
                base, home.embedding_root, Nemo.coeff(value, 0), expected)
        end
        # Genuine extension coordinates retain full exact evaluation.
        result = Cuntz.Q(0)
        for power in (Nemo.degree(field) - 1):-1:0
            result = result * sqrt_delta + CoefficientFields.embedded_value(
                base, home.embedding_root, Nemo.coeff(value, power))
        end
        result == expected
    end
    Cuntz._rho_coefficient_image(invariants, coordinates, image_equals; progress=progress)
end

"""Load one strict artifact and compile it without repeating its equations.

The persisted bytes cross the complete exact invariant checker exactly once
in this process.  Construction then uses only the immediately returned exact
tuple; it does not turn the artifact or this bridge into a category verdict.
The independent general matrix-pentagon verifier remains mandatory.
The opt-in `:relative_field` arithmetic checks all source equations and reuses
that same process-local field in the compiler, with exact source/derived
coordinate replay; `:qqbar` remains the default. Neither route skips source
equations or resumes partial context.
"""
function construct_category_from_exact_invariant_artifact(
        path; ring=nothing, category=nothing, progress=nothing,
        coefficient_arithmetic=:qqbar, proposed_coefficient_home=nothing)
    coefficient_arithmetic in (:qqbar, :relative_field) ||
        error("unsupported Cuntz coefficient arithmetic")
    validated = CyclicNearGroupCuntzCategory._run_progress_stage(
            progress, "CUNTZ_INVARIANT_REPLAY", 1) do
        load_exact_invariant_artifact(path;
            progress=progress, coefficient_arithmetic=coefficient_arithmetic,
            proposed_coefficient_home=proposed_coefficient_home)
    end
    coefficient_image = coefficient_arithmetic == :relative_field ?
        CyclicNearGroupCuntzCategory._run_progress_stage(
            () -> _relative_coefficient_image(validated.invariants, progress;
                base_home=validated.coefficient_home),
            progress, "CUNTZ_COEFFICIENT_HOME", 1) : nothing
    compiled = CyclicNearGroupCuntzCategory.
        _construct_validated_cyclic_near_group_category(
            validated.invariants;
            ring=ring, category=category, progress=progress,
            coefficient_image=coefficient_image)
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
