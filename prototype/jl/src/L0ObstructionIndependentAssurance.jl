"""Independent Julia/Nemo replay of an L0 cheap-obstruction partition.

The primary partition is produced by Python/SymPy.  This module reconstructs
the based-ring tensors directly from the L0 replay, uses the Julia verifier and
Nemo QQBar to recompute Frobenius--Perron dimensions and minimal polynomials,
and independently evaluates commutativity and the exact d-number divisibility
criterion.  The resulting assurance remains unactivated and grants no solver
skip or scientific authority.

Scientific reference: Ostrik's d-number criterion, Lemma 2.7(v).
scientific-ref: Ostrik_FPdim_d_number@arxiv_0810_3242v2
"""
module L0ObstructionIndependentAssurance

import Nemo
import SHA

using ..CanonicalIdentity: canonical_json, canonical_bytes, loads_exact_json
using ..Verify

export build_assurance, validate_assurance, load_canonical_document,
       ASSURANCE_SCHEMA

const ASSURANCE_SCHEMA =
    "category-l0-obstruction-independent-assurance@v1-candidate"
const ASSURANCE_ID_PREFIX =
    "category-l0-obstruction-independent-assurance-sha256-"
const PARTITION_SCHEMA =
    "category-l0-obstruction-partition@v1-candidate"
const REPLAY_SCHEMA = "l0-partial-canonical-replay@v2-candidate"
const REPLAY_RULESET =
    "enum-multfree@v2-candidate-partial-canonical-lex-pruning"
const LEAF_ENCODING = "canonical-exact-json-lines@v1"
const EXACT_NEGATIVE = "EXACT_NEGATIVE_CANDIDATE"
const UNDECIDED = "UNDECIDED_BY_CHEAP_OBSTRUCTIONS"
const UNRESOLVED = "UNRESOLVED"
const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
const ASSURANCE_SOURCE_FILES = [
    (
        "prototype/jl/src/CanonicalIdentity.jl",
        joinpath(@__DIR__, "CanonicalIdentity.jl"),
    ),
    (
        "prototype/jl/src/Exact.jl",
        joinpath(@__DIR__, "Exact.jl"),
    ),
    (
        "prototype/jl/src/Verify.jl",
        joinpath(@__DIR__, "Verify.jl"),
    ),
    (
        "prototype/jl/src/L0ObstructionIndependentAssurance.jl",
        @__FILE__,
    ),
    (
        "prototype/jl/l0_obstruction_independent_assurance.jl",
        normpath(joinpath(
            @__DIR__, "..", "l0_obstruction_independent_assurance.jl")),
    ),
    (
        "prototype/schemas/category_l0_obstruction_independent_assurance_v1_candidate.schema.json",
        normpath(joinpath(
            @__DIR__, "..", "..", "schemas",
            "category_l0_obstruction_independent_assurance_v1_candidate.schema.json")),
    ),
    (
        "prototype/jl/Project.toml",
        normpath(joinpath(@__DIR__, "..", "Project.toml")),
    ),
    (
        "prototype/jl/Manifest.toml",
        normpath(joinpath(@__DIR__, "..", "Manifest.toml")),
    ),
]
const PRIMARY_SOURCE_FILES = [
    (
        "prototype/category_l0_obstruction_partition_candidate.py",
        joinpath(REPO, "prototype", "category_l0_obstruction_partition_candidate.py"),
    ),
    (
        "prototype/schemas/category_l0_obstruction_partition_v1_candidate.schema.json",
        joinpath(REPO, "prototype", "schemas",
                 "category_l0_obstruction_partition_v1_candidate.schema.json"),
    ),
    (
        "prototype/canonical_identity.py",
        joinpath(REPO, "prototype", "canonical_identity.py"),
    ),
    (
        "prototype/spine_origin.py",
        joinpath(REPO, "prototype", "spine_origin.py"),
    ),
    (
        "prototype/obstructions.py",
        joinpath(REPO, "prototype", "obstructions.py"),
    ),
    (
        "prototype/verify_based_ring.py",
        joinpath(REPO, "prototype", "verify_based_ring.py"),
    ),
    (
        "prototype/numberfield.py",
        joinpath(REPO, "prototype", "numberfield.py"),
    ),
    ("requirements.txt", joinpath(REPO, "requirements.txt")),
]
const SOURCE_FILES = vcat(ASSURANCE_SOURCE_FILES, PRIMARY_SOURCE_FILES)
const REPLAY_CHECKS = Dict{String,Any}(
    "deterministic_plan_rebuilt" => true,
    "prefix_cover_exact" => true,
    "all_subtrees_completed" => true,
    "all_subtrees_freshly_replayed" => true,
    "all_counters_reproduced" => true,
    "all_accepted_leaf_digests_reproduced" => true,
    "all_accepted_rings_rung0_proved" => true,
    "accepted_ring_union_disjoint" => true,
    "partial_canonical_rule_replayed" => true,
)
const REPLAY_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exhaustion_authority" => false,
    "release_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)
const PRIMARY_CHECKS = Dict{String,Any}(
    "input_replay_exactly_reopened" => true,
    "every_ring_replayed_as_exact_based_ring" => true,
    "every_ring_classified_once" => true,
    "complete_partition_accounting" => true,
    "all_retained_obstruction_results_canonical" => true,
    "all_failed_d_number_certificates_same_implementation_replayed" => true,
)
const PRIMARY_BOUNDARY = Dict{String,Any}(
    "same_implementation_certificate_replay" => true,
    "independent_implementation_replay" => false,
    "solver_skip_qualified" => false,
    "no_obstruction_is_positive_evidence" => false,
    "complete_search_partition_claimed" => false,
    "released_database_consumed" => false,
)
const FALSE_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exact_negative_authority" => false,
    "solver_skip_authority" => false,
    "exhaustion_authority" => false,
    "release_authority" => false,
    "activation_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)

struct IndependentAssuranceError <: Exception
    message::String
end
Base.showerror(io::IO, error::IndependentAssuranceError) =
    print(io, error.message)

reject(message) = throw(IndependentAssuranceError(message))
_sha256(bytes) = SHA.bytes2hex(SHA.sha256(bytes))
_integer(value; minimum=0) =
    value isa Integer && !(value isa Bool) && value >= minimum

function _strict_shape(document, fields, label)
    document isa AbstractDict || reject(label * " must be an object")
    Set(String.(keys(document))) == Set(fields) ||
        reject(label * " has an invalid field set")
end

function load_canonical_document(path::AbstractString)
    raw = try
        read(path)
    catch error
        reject("exact input artifact is unavailable: " * sprint(showerror, error))
    end
    document = try
        loads_exact_json(String(copy(raw)))
    catch error
        reject("exact input artifact is not strict JSON: " * sprint(showerror, error))
    end
    canonical_bytes(document) == raw ||
        reject("exact input artifact is not canonical JSON")
    return document, raw
end

function _binding(label, path)
    bytes = read(path)
    Dict{String,Any}(
        "path" => label,
        "byte_count" => length(bytes),
        "sha256" => _sha256(bytes),
    )
end

_source_bindings() = [
    _binding(label, path) for (label, path) in SOURCE_FILES]
_primary_source_bindings() = [
    _binding(label, path) for (label, path) in PRIMARY_SOURCE_FILES]

function _same_document(left, right)
    try
        canonical_json(left) == canonical_json(right)
    catch
        false
    end
end

function _leaf_digest(rings)
    bytes = Vector{UInt8}()
    for (index, ring) in enumerate(rings)
        index > 1 && push!(bytes, UInt8('\n'))
        append!(bytes, canonical_bytes(ring))
    end
    _sha256(bytes)
end

function _runtime_profile()
    executable = realpath(joinpath(Sys.BINDIR, Base.julia_exename()))
    Dict{String,Any}(
        "implementation" => "Julia",
        "version" => string(VERSION),
        "executable_sha256" => _sha256(read(executable)),
        "kernel" => string(Sys.KERNEL),
        "architecture" => string(Sys.ARCH),
        "word_size_bits" => Sys.WORD_SIZE,
        "julia_threads" => Threads.nthreads(),
        "nemo_version" => string(Base.pkgversion(Nemo)),
        "json_version" => string(Base.pkgversion(Verify.JSON)),
        "project_identity" => "prototype/jl/Project.toml+Manifest.toml",
    )
end

function _leaf_spec_and_tensor(leaf, rank)
    _strict_shape(
        leaf,
        [
            "schema", "rank", "dual", "aut_order", "pair_count",
            "canonical_cellvec", "N",
        ],
        "L0 accepted ring")
    leaf["schema"] == "l0-accepted-ring@v1" &&
        _integer(leaf["rank"]; minimum=1) && leaf["rank"] == rank ||
        reject("L0 accepted ring rank or schema differs")
    labels = string.(1:rank)
    dual_values = leaf["dual"]
    cell_vector = leaf["canonical_cellvec"]
    _integer(leaf["aut_order"]; minimum=1) &&
        _integer(leaf["pair_count"]) &&
        cell_vector isa AbstractVector &&
        length(cell_vector) == (rank - 1)^3 &&
        all(value -> _integer(value) && value in (0, 1), cell_vector) ||
        reject("L0 accepted ring canonical metadata is invalid")
    dual_values isa AbstractVector && length(dual_values) == rank &&
        all(value -> _integer(value; minimum=1) && value <= rank, dual_values) ||
        reject("L0 accepted ring duality is invalid")
    tensor = Dict{Tuple{String,String,String},BigInt}()
    rows = leaf["N"]
    rows isa AbstractVector || reject("L0 accepted ring N is not an array")
    for row in rows
        row isa AbstractVector && length(row) == 4 ||
            reject("L0 accepted ring has a malformed fusion row")
        a, b, c = String(row[1]), String(row[2]), String(row[3])
        a in labels && b in labels && c in labels && row[4] == 1 &&
            !(row[4] isa Bool) ||
            reject("L0 accepted ring has an invalid fusion row")
        key = (a, b, c)
        haskey(tensor, key) && reject("L0 accepted ring repeats a fusion row")
        tensor[key] = BigInt(1)
    end
    Verify.verify_based_ring(labels, "1", tensor)[1] == :PROVED ||
        reject("independent Julia based-ring replay did not prove the leaf")
    spec = Dict{String,Any}(
        "schema_version" => "BasedRingPresentationSpec@v1",
        "convention_version" =>
            "autotqft-basedring-conventions@v0-draft",
        "basis_labels" => labels,
        "unit_label" => "1",
        "dual" => Dict(
            label => string(dual_values[index])
            for (index, label) in enumerate(labels)),
        "fusion_coefficients" => [
            Dict{String,Any}(
                "a" => String(row[1]),
                "b" => String(row[2]),
                "c" => String(row[3]),
                "n" => Int(row[4]),
            )
            for row in rows
        ],
    )
    return labels, tensor, spec
end

function _d_number_decision(fp_dimension)
    Zx, _ = Nemo.polynomial_ring(Nemo.ZZ, "_l0_fp")
    polynomial = Nemo.minpoly(Zx, fp_dimension)
    Nemo.leading_coefficient(polynomial) == 1 ||
        reject("independent FP minimal polynomial is not monic")
    degree = Int(Nemo.degree(polynomial))
    degree >= 1 || reject("independent FP minimal polynomial is constant")
    coefficients = [
        BigInt(Nemo.coeff(polynomial, exponent))
        for exponent in degree:-1:0
    ]
    constant = coefficients[end]
    iszero(constant) && reject("independent FP minimal polynomial has zero constant")
    checks = Any[]
    for (index, coefficient) in enumerate(coefficients[2:end])
        coefficient_power = coefficient^degree
        constant_power = abs(constant^index)
        push!(checks, Dict{String,Any}(
            "index" => index,
            "coefficient" => coefficient,
            "coefficient_power" => coefficient_power,
            "constant_power" => constant_power,
            "divisible" => mod(coefficient_power, constant_power) == 0,
        ))
    end
    return (
        decision = all(check -> check["divisible"], checks),
        degree = degree,
        coefficients = coefficients,
        checks = checks,
    )
end

function _primary_summary(row, target)
    _strict_shape(
        row,
        [
            "ring_ordinal", "ring_sha256", "spec_sha256",
            "partition_class", "obstruction_outcome", "failed_conditions",
            "d_number_certificate_replayed", "obstruction_result_json",
            "obstruction_result_byte_count", "obstruction_result_sha256",
        ],
        "primary obstruction row")
    _integer(row["ring_ordinal"]; minimum=1) &&
        row["partition_class"] in (EXACT_NEGATIVE, UNDECIDED, UNRESOLVED) &&
        row["obstruction_outcome"] in
            ("OBSTRUCTED", "NO_CHEAP_OBSTRUCTION", "UNRESOLVED") &&
        row["failed_conditions"] isa AbstractVector &&
        row["d_number_certificate_replayed"] isa Bool &&
        row["obstruction_result_json"] isa AbstractString &&
        _integer(row["obstruction_result_byte_count"]; minimum=2) ||
        reject("primary obstruction row values are invalid")
    raw = Vector{UInt8}(codeunits(String(row["obstruction_result_json"])))
    length(raw) == row["obstruction_result_byte_count"] &&
        _sha256(raw) == row["obstruction_result_sha256"] ||
        reject("primary obstruction result byte binding differs")
    result = try
        loads_exact_json(String(copy(raw)))
    catch error
        reject("primary obstruction result is not strict JSON: " *
               sprint(showerror, error))
    end
    canonical_bytes(result) == raw ||
        reject("primary obstruction result is not canonical JSON")
    _strict_shape(
        result,
        ["outcome", "profile", "detail", "conditions", "target"],
        "primary obstruction result")
    result["profile"] == "CheapObstructions@v0-draft" ||
        reject("primary obstruction profile differs")
    result["target"] == target || reject("primary obstruction target differs")
    conditions = result["conditions"]
    conditions isa AbstractVector && length(conditions) == 2 ||
        reject("primary obstruction condition set is incomplete")
    all(condition -> condition isa AbstractDict &&
            haskey(condition, "name") &&
            condition["name"] isa AbstractString &&
            haskey(condition, "passed") &&
            (condition["passed"] isa Bool ||
             condition["passed"] === nothing), conditions) ||
        reject("primary obstruction condition is malformed")
    names = [String(condition["name"]) for condition in conditions]
    names == ["commutative_fusion", "fpdim_is_d_number"] ||
        reject("primary obstruction condition order differs")
    failed = [
        String(condition["name"])
        for condition in conditions if condition["passed"] === false &&
            (target != "fusion" || condition["name"] != "commutative_fusion")
    ]
    failed == String.(row["failed_conditions"]) ||
        reject("primary obstruction failed-condition projection differs")
    row["d_number_certificate_replayed"] ===
        ("fpdim_is_d_number" in failed) ||
        reject("primary d-number certificate replay flag differs")
    return result, conditions
end

function _classify(leaf, row, rank, target)
    labels, tensor, spec = _leaf_spec_and_tensor(leaf, rank)
    row["ring_sha256"] == _sha256(canonical_bytes(leaf)) &&
        row["spec_sha256"] == _sha256(canonical_bytes(spec)) ||
        reject("primary partition ring/spec join differs")
    result, conditions = _primary_summary(row, target)

    commutative = all(
        get(tensor, (a, b, c), 0) == get(tensor, (b, a, c), 0)
        for a in labels for b in labels for c in labels)
    dimensions = Verify.perron_dims(labels, "1", tensor)
    d_number = nothing
    degree = nothing
    coefficients = nothing
    checks = Any[]
    if dimensions !== nothing
        replay = _d_number_decision(sum(dimensions[label]^2 for label in labels))
        d_number = replay.decision
        degree = replay.degree
        coefficients = replay.coefficients
        checks = replay.checks
    end
    independent_failed = String[]
    (commutative || target == "fusion") ||
        push!(independent_failed, "commutative_fusion")
    d_number === false && push!(independent_failed, "fpdim_is_d_number")
    independent_class = !isempty(independent_failed) ? EXACT_NEGATIVE :
        d_number === nothing ? UNRESOLVED : UNDECIDED

    primary_passes = [condition["passed"] for condition in conditions]
    primary_passes[1] === commutative ||
        reject("independent commutativity result differs from primary")
    primary_passes[2] === d_number ||
        reject("independent d-number result differs from primary")
    if d_number !== nothing
        certificate = conditions[2]["certificate"]
        expected_certificate = Dict{String,Any}(
            "criterion" =>
                "Ostrik-arXiv-0810.3242v2-Lemma-2.7(v)",
            "degree" => degree,
            "minimal_polynomial_coefficients" => coefficients,
            "coefficient_divisibility_checks" => checks,
        )
        canonical_json(certificate) == canonical_json(expected_certificate) ||
            reject("independent d-number certificate differs from primary")
    end
    independent_failed == String.(row["failed_conditions"]) &&
        independent_class == row["partition_class"] ||
        reject("independent obstruction partition differs from primary")
    expected_outcome = independent_class == EXACT_NEGATIVE ? "OBSTRUCTED" :
        independent_class == UNRESOLVED ? "UNRESOLVED" :
        "NO_CHEAP_OBSTRUCTION"
    result["outcome"] == expected_outcome &&
        row["obstruction_outcome"] == expected_outcome ||
        reject("primary obstruction outcome differs from independent replay")
    return Dict{String,Any}(
        "ring_ordinal" => row["ring_ordinal"],
        "ring_sha256" => row["ring_sha256"],
        "primary_partition_class" => row["partition_class"],
        "independent_partition_class" => independent_class,
        "failed_conditions" => independent_failed,
        "commutative_fusion" => commutative,
        "d_number_decision" => d_number,
        "fp_minimal_polynomial_degree" => degree,
        "fp_minimal_polynomial_coefficients" => coefficients,
        "coefficient_divisibility_checks" => checks,
        "primary_independent_class_equal" => true,
        "primary_independent_conditions_equal" => true,
    )
end

function _validate_inputs(replay, replay_raw, partition, partition_raw)
    _strict_shape(
        replay,
        [
            "schema", "plan_id", "plan_sha256", "code_snapshot",
            "enumerator_ruleset", "rank",
            "fusion_multiplicity_window_max", "replayed_subtrees",
            "accepted_ring_count", "accepted_ring_encoding",
            "accepted_ring_list_sha256", "checks",
            "candidate_replay_complete", "claim_grade", "authorities",
            "rings",
        ],
        "L0 replay")
    replay["schema"] == REPLAY_SCHEMA &&
        replay["plan_id"] isa AbstractString &&
        occursin(r"\AL0PC2P-sha256-[0-9a-f]{64}\z", replay["plan_id"]) &&
        replay["plan_sha256"] isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", replay["plan_sha256"]) &&
        replay["code_snapshot"] isa AbstractString &&
        occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z",
                 replay["code_snapshot"]) &&
        replay["enumerator_ruleset"] == REPLAY_RULESET &&
        _integer(replay["rank"]; minimum=1) &&
        replay["candidate_replay_complete"] === true &&
        _integer(replay["fusion_multiplicity_window_max"]; minimum=1) &&
        replay["fusion_multiplicity_window_max"] == 1 &&
        _integer(replay["replayed_subtrees"]; minimum=1) &&
        replay["accepted_ring_encoding"] == LEAF_ENCODING &&
        _same_document(replay["checks"], REPLAY_CHECKS) &&
        replay["claim_grade"] == "NONAUTHORITATIVE_CANDIDATE_REPLAY" &&
        _same_document(replay["authorities"], REPLAY_AUTHORITIES) &&
        replay["rings"] isa AbstractVector &&
        _integer(replay["accepted_ring_count"]) &&
        replay["accepted_ring_count"] == length(replay["rings"]) ||
        reject("L0 replay is not one complete candidate replay")
    replay["accepted_ring_list_sha256"] == _leaf_digest(replay["rings"]) ||
        reject("L0 replay accepted-ring digest differs")
    sort_key(leaf) =
        (leaf["pair_count"], Tuple(leaf["canonical_cellvec"]))
    replay["rings"] == sort(replay["rings"]; by=sort_key) ||
        reject("L0 replay accepted-ring order differs")
    _strict_shape(partition, ["schema", "partition_id", "body"], "partition")
    partition["schema"] == PARTITION_SCHEMA ||
        reject("primary partition schema differs")
    body = partition["body"]
    _strict_shape(
        body,
        [
            "code_snapshot", "input_replay", "source_bindings",
            "runtime_profile", "rows", "totals", "checks", "boundary",
            "authorities", "target",
        ],
        "primary partition body")
    body["target"] in ("fusion", "braided", "modular") ||
        reject("primary partition target is unsupported")
    partition["partition_id"] ==
        "category-l0-obstruction-partition-sha256-" *
        _sha256(canonical_bytes(body)) ||
        reject("primary partition identity differs")
    input = body["input_replay"]
    _strict_shape(
        input,
        [
            "schema", "sha256", "byte_count", "plan_id", "plan_sha256",
            "code_snapshot", "rank", "accepted_ring_count",
            "accepted_ring_list_sha256",
        ],
        "primary partition replay binding")
    input["schema"] == replay["schema"] &&
        input["sha256"] == _sha256(replay_raw) &&
        input["byte_count"] == length(replay_raw) &&
        input["plan_id"] == replay["plan_id"] &&
        input["plan_sha256"] == replay["plan_sha256"] &&
        input["code_snapshot"] == replay["code_snapshot"] &&
        input["rank"] == replay["rank"] &&
        input["accepted_ring_count"] == replay["accepted_ring_count"] &&
        input["accepted_ring_list_sha256"] ==
            replay["accepted_ring_list_sha256"] ||
        reject("primary partition input replay binding differs")
    _same_document(body["source_bindings"], _primary_source_bindings()) &&
        _same_document(body["checks"], PRIMARY_CHECKS) &&
        _same_document(body["boundary"], PRIMARY_BOUNDARY) &&
        _same_document(body["authorities"], FALSE_AUTHORITIES) ||
        reject("primary partition crossed its authority boundary")
    rows = body["rows"]
    rows isa AbstractVector && length(rows) == length(replay["rings"]) ||
        reject("primary partition row set is incomplete")
    totals = body["totals"]
    _strict_shape(
        totals,
        [
            "ring_count", "exact_negative_candidate_count",
            "undecided_by_cheap_obstructions_count", "unresolved_count",
            "d_number_certificate_replay_count",
        ],
        "primary partition totals")
    all(key -> _integer(totals[key]), keys(totals)) &&
        totals["ring_count"] == length(rows) &&
        totals["exact_negative_candidate_count"] ==
            count(row -> row["partition_class"] == EXACT_NEGATIVE, rows) &&
        totals["undecided_by_cheap_obstructions_count"] ==
            count(row -> row["partition_class"] == UNDECIDED, rows) &&
        totals["unresolved_count"] ==
            count(row -> row["partition_class"] == UNRESOLVED, rows) &&
        totals["d_number_certificate_replay_count"] ==
            count(row -> row["d_number_certificate_replayed"] === true, rows) ||
        reject("primary partition totals differ")
    canonical_bytes(replay) == replay_raw &&
        canonical_bytes(partition) == partition_raw ||
        reject("input document differs from its exact bytes")
    return body, rows
end

function _body(replay, replay_raw, partition, partition_raw, code_snapshot)
    primary_body, rows =
        _validate_inputs(replay, replay_raw, partition, partition_raw)
    target = primary_body["target"]
    rank = Int(replay["rank"])
    independent_rows = Any[]
    for (ordinal, (leaf, row)) in enumerate(zip(replay["rings"], rows))
        row["ring_ordinal"] == ordinal ||
            reject("primary partition ring ordinal differs")
        push!(independent_rows, _classify(leaf, row, rank, target))
    end
    exact_negative_count = count(
        row -> row["independent_partition_class"] == EXACT_NEGATIVE,
        independent_rows)
    undecided_count = count(
        row -> row["independent_partition_class"] == UNDECIDED,
        independent_rows)
    unresolved_count = count(
        row -> row["independent_partition_class"] == UNRESOLVED,
        independent_rows)
    return Dict{String,Any}(
        "code_snapshot" => String(code_snapshot),
        "target" => target,
        "input_replay_sha256" => _sha256(replay_raw),
        "input_partition_sha256" => _sha256(partition_raw),
        "input_partition_id" => partition["partition_id"],
        "rank" => rank,
        "ring_count" => length(independent_rows),
        "source_bindings" => _source_bindings(),
        "runtime_profile" => _runtime_profile(),
        "rows" => independent_rows,
        "totals" => Dict{String,Any}(
            "exact_negative_candidate_count" => exact_negative_count,
            "undecided_by_cheap_obstructions_count" => undecided_count,
            "unresolved_count" => unresolved_count,
            "d_number_decision_count" => count(
                row -> row["d_number_decision"] !== nothing,
                independent_rows),
        ),
        "checks" => Dict{String,Any}(
            "all_rings_independently_based_ring_proved" => true,
            "all_commutativity_conditions_independently_recomputed" => true,
            "all_fp_dimensions_independently_recomputed_with_nemo" => true,
            "all_d_number_certificates_independently_recomputed" => true,
            "primary_independent_partition_exact_equal" => true,
            "complete_ring_accounting" => true,
        ),
        "boundary" => Dict{String,Any}(
            "independent_implementation" => true,
            "independent_language" => "Julia",
            "independent_exact_algebra_engine" => "Nemo-QQBar",
            "candidate_activated" => false,
            "solver_skip_qualified" => false,
            "complete_search_partition_claimed" => false,
        ),
        "authorities" => deepcopy(FALSE_AUTHORITIES),
    )
end

function build_assurance(
        replay, replay_raw, partition, partition_raw;
        code_snapshot::AbstractString)
    snapshot = String(code_snapshot)
    occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", snapshot) ||
        reject("independent assurance requires a full code snapshot digest")
    body = _body(replay, replay_raw, partition, partition_raw, snapshot)
    digest = _sha256(canonical_bytes(body))
    Dict{String,Any}(
        "schema" => ASSURANCE_SCHEMA,
        "assurance_id" => ASSURANCE_ID_PREFIX * digest,
        "body" => body,
    )
end

function validate_assurance(
        document, replay, replay_raw, partition, partition_raw)
    _strict_shape(document, ["schema", "assurance_id", "body"], "assurance")
    document["schema"] == ASSURANCE_SCHEMA ||
        reject("independent assurance schema differs")
    body = document["body"]
    document["assurance_id"] ==
        ASSURANCE_ID_PREFIX * _sha256(canonical_bytes(body)) ||
        reject("independent assurance identity differs")
    rebuilt = build_assurance(
        replay, replay_raw, partition, partition_raw;
        code_snapshot=String(body["code_snapshot"]))
    canonical_json(rebuilt) == canonical_json(document) ||
        reject("independent assurance differs from exact current replay")
    document
end

end
