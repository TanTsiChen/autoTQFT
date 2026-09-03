module VerlindeBranches

using LinearAlgebra
using SHA

export evaluate_verlinde_branches, build_fusion_rules_artifact, validate_fusion_rules_artifact

function _permutations(values::Vector{Int})
    output = Vector{Vector{Int}}()
    current = Int[]
    used = falses(length(values))
    function search()
        if length(current) == length(values)
            push!(output, copy(current))
            return
        end
        for index in eachindex(values)
            used[index] && continue
            used[index] = true
            push!(current, values[index])
            search()
            pop!(current)
            used[index] = false
        end
    end
    search()
    return output
end

function _fusion_consistency(fusion::Array{Int,3}, vacuum::Int)
    n = size(fusion, 1)
    identity_residual = maximum(
        max(abs(fusion[vacuum, a, c] - (a == c)),
            abs(fusion[a, vacuum, c] - (a == c)))
        for a in 1:n for c in 1:n
    )
    commutativity_residual = maximum(
        abs(fusion[a, b, c] - fusion[b, a, c])
        for a in 1:n for b in 1:n for c in 1:n
    )
    associativity_residual = maximum(
        abs(
            sum(fusion[a, b, e] * fusion[e, c, d] for e in 1:n) -
            sum(fusion[b, c, e] * fusion[a, e, d] for e in 1:n)
        )
        for a in 1:n for b in 1:n for c in 1:n for d in 1:n
    )
    conjugates = Int[]
    conjugation_consistent = true
    for a in 1:n
        candidates = [b for b in 1:n if fusion[a, b, vacuum] == 1]
        if length(candidates) != 1
            push!(conjugates, 0)
            conjugation_consistent = false
        else
            push!(conjugates, only(candidates))
        end
    end
    if conjugation_consistent
        conjugation_consistent = all(conjugates[conjugates[a]] == a for a in 1:n) &&
                                  all(fusion[a, b, vacuum] == (b == conjugates[a])
                                      for a in 1:n for b in 1:n)
    end
    return (
        identity_object = vacuum,
        identity_residual = identity_residual,
        identity_consistent = identity_residual == 0,
        commutativity_residual = commutativity_residual,
        commutative = commutativity_residual == 0,
        associativity_residual = associativity_residual,
        associative = associativity_residual == 0,
        conjugates = conjugates,
        conjugation_consistent = conjugation_consistent,
    )
end

function _fusion_isomorphism_class(fusion::Array{Int,3}, vacuum::Int)
    n = size(fusion, 1)
    # Operational bound on factorial label enumeration only. It never gates
    # the independent algebraic checks or availability of a fusion table.
    n <= 8 || return nothing
    other_objects = [index for index in 1:n if index != vacuum]
    canonical = nothing
    for tail in _permutations(other_objects)
        order = vcat([vacuum], tail)
        representation = join(
            (string(fusion[order[a], order[b], order[c]])
             for a in 1:n for b in 1:n for c in 1:n),
            ",",
        )
        canonical === nothing || representation < canonical ? (canonical = representation) : nothing
    end
    return bytes2hex(sha256(codeunits(canonical)))
end

"""Evaluate and retain a Verlinde branch for every denominator-safe vacuum row."""
function evaluate_verlinde_branches(
    blind_aligned_s::AbstractMatrix;
    vacuum_candidates = collect(1:size(blind_aligned_s, 1)),
    denominator_tolerance::Real = 1e-10,
    integrality_tolerance::Real = 1e-6,
    imaginary_tolerance::Real = 1e-6,
    negativity_tolerance::Real = 1e-8,
)
    size(blind_aligned_s, 1) == size(blind_aligned_s, 2) || throw(DimensionMismatch("S matrix must be square"))
    n = size(blind_aligned_s, 1)
    n > 0 || throw(ArgumentError("S matrix must be nonempty"))
    denominator_tolerance > 0 || throw(ArgumentError("denominator_tolerance must be positive"))
    integrality_tolerance >= 0 && imaginary_tolerance >= 0 && negativity_tolerance >= 0 ||
        throw(ArgumentError("Verlinde tolerances must be nonnegative"))
    matrix = ComplexF64.(blind_aligned_s)
    all(isfinite, matrix) || throw(ArgumentError("S matrix must be finite"))
    candidates = sort!(unique!(Int.(collect(vacuum_candidates))))
    all(index -> 1 <= index <= n, candidates) || throw(ArgumentError("vacuum candidate index is out of range"))
    branches = NamedTuple[]
    unsafe = NamedTuple[]
    for vacuum in candidates
        denominators = matrix[vacuum, :]
        unsafe_columns = findall(value -> abs(value) <= denominator_tolerance, denominators)
        if !isempty(unsafe_columns)
            push!(unsafe, (
                vacuum_index = vacuum,
                reason = :small_verlinde_denominator,
                unsafe_columns = unsafe_columns,
                minimum_denominator = minimum(abs, denominators),
            ))
            continue
        end
        fusion = Array{ComplexF64}(undef, n, n, n)
        rounded = Array{Int}(undef, n, n, n)
        for a in 1:n, b in 1:n, c in 1:n
            value = sum(
                matrix[a, x] * matrix[b, x] * conj(matrix[c, x]) / denominators[x]
                for x in 1:n
            )
            fusion[a, b, c] = value
            rounded[a, b, c] = round(Int, real(value))
        end
        integrality_residual = maximum(abs(fusion[index] - rounded[index]) for index in eachindex(fusion))
        maximum_imaginary_part = maximum(abs, imag.(fusion))
        minimum_real_coefficient = minimum(real, fusion)
        negative_leakage = maximum(max(0.0, -real(value)) for value in fusion)
        nonnegative = negative_leakage <= negativity_tolerance
        consistency = _fusion_consistency(rounded, vacuum)
        isomorphism_class = _fusion_isomorphism_class(rounded, vacuum)
        passed = integrality_residual <= integrality_tolerance &&
                 maximum_imaginary_part <= imaginary_tolerance && nonnegative &&
                 consistency.identity_consistent && consistency.commutative &&
                 consistency.associative && consistency.conjugation_consistent
        push!(branches, (
            vacuum_index = vacuum,
            minimum_denominator = minimum(abs, denominators),
            fusion_coefficients = fusion,
            rounded_fusion_coefficients = rounded,
            integrality_residual = integrality_residual,
            maximum_imaginary_part = maximum_imaginary_part,
            minimum_real_coefficient = minimum_real_coefficient,
            negative_leakage = negative_leakage,
            nonnegative = nonnegative,
            identity_object = consistency.identity_object,
            identity_residual = consistency.identity_residual,
            identity_consistent = consistency.identity_consistent,
            commutativity_residual = consistency.commutativity_residual,
            commutative = consistency.commutative,
            associativity_residual = consistency.associativity_residual,
            associative = consistency.associative,
            conjugates = consistency.conjugates,
            conjugation_consistent = consistency.conjugation_consistent,
            fusion_ring_isomorphism_class = isomorphism_class,
            status = passed ? :pass : :fail,
        ))
    end
    return (
        candidate_vacua = candidates,
        safe_vacua = [branch.vacuum_index for branch in branches],
        branches = branches,
        unsafe_vacua = unsafe,
        all_safe_branches_retained = length(branches) + length(unsafe) == length(candidates),
    )
end

const FUSION_CONTROL_DEFAULTS = (
    denominator_tolerance = 1e-10,
    integrality_tolerance = 1e-6,
    imaginary_tolerance = 1e-6,
    negativity_tolerance = 1e-8,
)

function _source_matrix(source, locator)
    kind = String(source["artifact_type"])
    kind in ("modular-s-v1", "modular-s-v2") || error("Fusion requires Modular S v1 or v2.")
    data = source["data"]
    if kind == "modular-s-v1"
        locator == "/data/result_matrix" || error("Fusion v1 must use its recorded result matrix.")
        value = data["result_matrix"]
        convention = Dict{String, Any}("gauge_record" => deepcopy(data["gauge_record"]))
        diagnostic = false
    else
        matched = match(r"^/data/matrix_records/(blind_convention_aligned|lowdin_conditioned|polar_unitary)/matrix$", locator)
        matched === nothing && error("Fusion must select a recorded Modular S matrix.")
        role = String(matched.captures[1])
        value = data["matrix_records"][role]["matrix"]
        convention = Dict{String, Any}(
            "matrix_role" => role,
            "blind_alignment_receipt" => deepcopy(data["blind_alignment_receipt"]),
        )
        diagnostic = role != "blind_convention_aligned"
    end
    n = length(value["real"])
    n > 0 && length(value["imag"]) == n || error("Fusion source must be a nonempty square matrix.")
    all(row -> length(row) == n, value["real"]) &&
        all(row -> length(row) == n, value["imag"]) || error("Fusion source matrix is ragged.")
    matrix = ComplexF64[value["real"][i][j] + im * value["imag"][i][j] for i in 1:n, j in 1:n]
    all(isfinite, matrix) || error("Fusion source matrix must be finite.")
    return matrix, convention, diagnostic
end

function _source_quality(source, locator)
    data = source["data"]
    quality = String(data["quality_status"])
    quality in ("AMBIGUOUS", "UNRESOLVED", "OUTPUT_INVALID") && return "UNRESOLVED"
    source["artifact_type"] == "modular-s-v1" && return quality == "PASS" ? "PRIMARY" : "UNRESOLVED"
    role = split(locator, '/')[4]
    pair = data["branch_pair"]
    alignment = data["blind_alignment_receipt"]
    get(alignment, "benchmark_oracle_opened", false) === true && error("Fusion cannot use benchmark-selected conventions.")
    get(alignment, "theoretical_target_matrix_used", false) === true && error("Fusion cannot use a theoretical target matrix.")
    evaluations = [entry for entry in data["quality_evaluations"] if entry["matrix_role"] == role]
    length(evaluations) == 1 || error("Fusion requires one quality evaluation for its recorded matrix.")
    status = String(only(evaluations)["status"])
    String(pair["pairing_status"]) == "BLIND_VALID" &&
        String(alignment["alignment_replay_status"]) == "PASS" &&
        String(alignment["status"]) == "ALIGNED" &&
        String(data["matrix_records"][role]["transformation_replay_status"]) == "PASS" || return "UNRESOLVED"
    conditioning = String(pair["conditioning"]["status"])
    conditioning in ("ACCEPTABLE", "ILL_CONDITIONED") && status in ("PASS", "DIAGNOSTIC_ONLY") || return "UNRESOLVED"
    return role != "blind_convention_aligned" || conditioning == "ILL_CONDITIONED" ||
        status == "DIAGNOSTIC_ONLY" || quality == "DIAGNOSTIC_ONLY" ? "DIAGNOSTIC_ONLY" : "PRIMARY"
end

function _fusion_data(source, size_id, locator, candidates, applicable, evaluated, tolerances;
    legacy_classification_gate = false, include_request_state = true)
    data = Dict{String, Any}(
        "size_id" => String(size_id),
        "source_s_artifact_id" => source === nothing ? nothing : String(source["artifact_id"]),
        "source_s_matrix_locator" => source === nothing ? nothing : locator,
        "source_matrix_convention" => nothing,
        "candidate_vacua" => Int[], "branches" => Any[],
        "outcome" => !applicable ? "NOT_APPLICABLE" : source === nothing ? "INSUFFICIENT_DATA" : "UNRESOLVED",
    )
    include_request_state && (data["request_state"] = Dict("applicable" => applicable, "evaluated" => evaluated))
    source === nothing && return data
    String(source["status"]) in ("COMPLETED", "PASS", "AMBIGUOUS", "UNRESOLVED") ||
        error("Fusion requires a validated terminal Modular S result.")
    matrix, convention, diagnostic = _source_matrix(source, locator)
    data["source_matrix_convention"] = convention
    candidates = candidates === nothing ? collect(1:size(matrix, 1)) : sort!(unique(Int.(candidates)))
    all(vacuum -> 1 <= vacuum <= size(matrix, 1), candidates) || error("Fusion vacuum index is out of range.")
    data["candidate_vacua"] = candidates .- 1
    (!applicable || !evaluated) && return data
    result = evaluate_verlinde_branches(matrix; vacuum_candidates = candidates, tolerances...)
    for branch in result.branches
        passed = branch.status == :pass &&
            (!legacy_classification_gate || branch.fusion_ring_isomorphism_class !== nothing)
        record = Dict{String, Any}(
            "branch_id" => "$(source["artifact_id"]).vacuum-$(branch.vacuum_index - 1)",
            "vacuum_index" => branch.vacuum_index - 1,
            "status" => passed ? "PASS" : branch.status == :fail ? "FAIL" : "UNRESOLVED",
            "minimum_denominator" => branch.minimum_denominator,
            "integrality_error" => branch.integrality_residual,
            "imaginary_residual" => branch.maximum_imaginary_part,
            "negative_leakage" => branch.negative_leakage,
            "identity_status" => branch.identity_consistent ? "PASS" : "FAIL",
            "commutativity_status" => branch.commutative ? "PASS" : "FAIL",
            "associativity_status" => branch.associative ? "PASS" : "FAIL",
            "conjugation_status" => branch.conjugation_consistent ? "PASS" : "FAIL",
        )
        if passed
            table = branch.rounded_fusion_coefficients
            n = size(table, 1)
            record["rounded_fusion_table"] = [[[table[a,b,c] for c in 1:n] for b in 1:n] for a in 1:n]
            record["fusion_ring_isomorphism_class"] = branch.fusion_ring_isomorphism_class
        end
        push!(data["branches"], record)
    end
    for unsafe in result.unsafe_vacua
        push!(data["branches"], Dict{String, Any}(
            "branch_id" => "$(source["artifact_id"]).vacuum-$(unsafe.vacuum_index - 1)",
            "vacuum_index" => unsafe.vacuum_index - 1, "status" => "UNSAFE",
            "minimum_denominator" => unsafe.minimum_denominator,
            "integrality_error" => nothing, "imaginary_residual" => nothing, "negative_leakage" => nothing,
            "identity_status" => "NOT_EVALUATED", "commutativity_status" => "NOT_EVALUATED",
            "associativity_status" => "NOT_EVALUATED", "conjugation_status" => "NOT_EVALUATED",
        ))
    end
    sort!(data["branches"]; by = branch -> branch["vacuum_index"])
    passing = [branch for branch in data["branches"] if branch["status"] == "PASS"]
    classes = unique(branch["fusion_ring_isomorphism_class"] for branch in passing
        if branch["fusion_ring_isomorphism_class"] !== nothing)
    quality = _source_quality(source, locator)
    data["outcome"] = if quality == "UNRESOLVED" || isempty(candidates) ||
                            any(branch -> branch["status"] == "UNRESOLVED", data["branches"])
        "UNRESOLVED"
    elseif isempty(passing)
        "UNAVAILABLE"
    elseif diagnostic || quality == "DIAGNOSTIC_ONLY"
        "DIAGNOSTIC_ONLY"
    else
        length(classes) > 1 ? "AMBIGUOUS" : "AVAILABLE"
    end
    return data
end

"""Build a version-independent fusion result from a validated S binding.

Vacuum candidates use Julia's one-based indexing at this API boundary; the
persisted convention, branch indices and tables use zero-based object labels.
No benchmark, target matrix or inferred vacuum is consulted.
"""
function build_fusion_rules_artifact(
    source_binding = nothing;
    metadata, size_id,
    source_s_matrix_locator = nothing,
    vacuum_candidates = nothing,
    applicable::Bool = true,
    evaluated::Bool = true,
    denominator_tolerance::Real = FUSION_CONTROL_DEFAULTS.denominator_tolerance,
    integrality_tolerance::Real = FUSION_CONTROL_DEFAULTS.integrality_tolerance,
    imaginary_tolerance::Real = FUSION_CONTROL_DEFAULTS.imaginary_tolerance,
    negativity_tolerance::Real = FUSION_CONTROL_DEFAULTS.negativity_tolerance,
)
    source = source_binding === nothing ? nothing : source_binding["artifact"]
    locator = source === nothing ? nothing : source_s_matrix_locator === nothing ?
        (source["artifact_type"] == "modular-s-v1" ? "/data/result_matrix" :
         "/data/matrix_records/blind_convention_aligned/matrix") : String(source_s_matrix_locator)
    tolerances = (; denominator_tolerance, integrality_tolerance, imaginary_tolerance, negativity_tolerance)
    all(value -> isfinite(value) && value >= 0, values(tolerances)) && denominator_tolerance > 0 ||
        error("Fusion tolerances must be finite, nonnegative and denominator-positive.")
    snapshot = String(metadata["model_snapshot_sha256"])
    source === nothing || String(source["model_snapshot_sha256"]) == snapshot || error("Fusion source model identity differs.")
    controls = Any[Dict{String, Any}("name" => "fusion_$(key)", "semantic_role" => "search_control", "value" => value)
        for (key, value) in pairs(tolerances)]
    parents = source === nothing ? Any[] : Any[Dict{String, Any}(
        "artifact_type" => source["artifact_type"], "artifact_id" => source["artifact_id"],
        "path" => source_binding["path"], "sha256" => source_binding["sha256"],
    )]
    return Dict{String, Any}(
        "schema_version" => "fusion-rules-v1", "artifact_type" => "fusion-rules-v1",
        "artifact_id" => String(metadata["artifact_id"]), "run_id" => String(metadata["run_id"]),
        "producer" => Dict("kind" => "stage", "component_id" => "verlinde_branch_evaluator", "component_version" => "1"),
        "method" => String(get(metadata, "method", source === nothing ? "common" : source["method"])),
        "implementation" => get(metadata, "implementation", Dict{String, Any}(
            "implementation_id" => "verlinde_branch_evaluator", "version" => "1",
            "source_sha256" => bytes2hex(sha256(read(@__FILE__))), "registry_status" => "experimental")),
        "environment" => get(metadata, "environment", Dict{String, Any}("environment_id" => "diagnostics",
            "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml")),
        "model_snapshot_sha256" => snapshot, "parent_artifacts" => parents,
        "numerical_controls" => controls, "status" => "COMPLETED",
        "limitations" => String.(get(metadata, "limitations", String[])), "payloads" => Any[],
        "data" => _fusion_data(source, size_id, locator, vacuum_candidates, applicable, evaluated, tolerances),
    )
end

"""Replay the fusion gates and complete branch accounting against its bound S."""
function validate_fusion_rules_artifact(artifact, source = nothing)
    String(artifact["artifact_type"]) == String(artifact["schema_version"]) == "fusion-rules-v1" || error("Expected fusion-rules-v1.")
    String(artifact["status"]) == "COMPLETED" || error("Fusion evaluation record must be completed.")
    data = artifact["data"]
    controls = Dict(String(control["name"]) => control["value"] for control in artifact["numerical_controls"])
    length(controls) == length(artifact["numerical_controls"]) || error("Fusion controls must be unique.")
    tolerances = (; (key => controls["fusion_$(key)"] for key in keys(FUSION_CONTROL_DEFAULTS))...)
    all(value -> value isa Real && !(value isa Bool) && isfinite(value) && value >= 0, values(tolerances)) &&
        tolerances.denominator_tolerance > 0 || error("Fusion tolerances are invalid.")
    legacy = !haskey(data, "request_state")
    expected_names = Set("fusion_$(key)" for key in keys(FUSION_CONTROL_DEFAULTS))
    legacy && union!(expected_names, ["fusion_applicable", "fusion_evaluated"])
    Set(keys(controls)) == expected_names || error("Fusion controls must not duplicate or replace request state.")
    all(control["semantic_role"] == (legacy ? "physical_scope" : "search_control")
        for control in artifact["numerical_controls"]) || error("Fusion tolerance semantic roles differ from the declared format.")
    request = legacy ? Dict("applicable" => controls["fusion_applicable"], "evaluated" => controls["fusion_evaluated"]) : data["request_state"]
    request isa AbstractDict && Set(String.(keys(request))) == Set(["applicable", "evaluated"]) ||
        error("Fusion request state must contain applicable and evaluated.")
    applicable, evaluated = request["applicable"], request["evaluated"]
    applicable isa Bool && evaluated isa Bool || error("Fusion request state must be Boolean.")
    if source === nothing
        isempty(artifact["parent_artifacts"]) && data["source_s_artifact_id"] === nothing ||
            error("Fusion lacks its required S parent.")
    else
        length(artifact["parent_artifacts"]) == 1 || error("Fusion requires exactly one S parent.")
        parent = only(artifact["parent_artifacts"])
        source["artifact_id"] == parent["artifact_id"] == data["source_s_artifact_id"] || error("Fusion S parent differs.")
        source["artifact_type"] == parent["artifact_type"] || error("Fusion S parent type differs.")
        source["model_snapshot_sha256"] == artifact["model_snapshot_sha256"] || error("Fusion model identity differs.")
    end
    expected = _fusion_data(source, data["size_id"], data["source_s_matrix_locator"],
        Int.(data["candidate_vacua"]) .+ 1, applicable, evaluated, tolerances;
        legacy_classification_gate = legacy, include_request_state = !legacy)
    expected == data || error("Fusion result differs from complete numerical branch replay.")
    return true
end

end # module
