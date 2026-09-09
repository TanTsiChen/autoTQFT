module ModularSeries

using LinearAlgebra
using SHA

using ..ModularQuality: ReversibleGauge, compare_modular_sizes

export compare_modular_t_sizes, assemble_modular_data_series,
       modular_data_series_envelope, assemble_candidate_modular_data_series

struct _MissingField end
const _MISSING_FIELD = _MissingField()
const _RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"
const _S_ROLES = Set([
    "blind_convention_aligned", "raw_overlap", "lowdin_conditioned",
    "polar_unitary",
])
const _CONCISE_S_ROLES = Set(["blind_convention_aligned"])
const _FORBIDDEN_T_GAUGE_FIELDS = (
    :gauge, :reversible_gauge, :row_phases, :column_phases, :row_phase,
    :column_phase, :row_permutation, :column_permutation,
)

function _record_value(record, key::Symbol, default = _MISSING_FIELD)
    value = if record isa AbstractDict
        haskey(record, key) ? record[key] :
        haskey(record, String(key)) ? record[String(key)] : _MISSING_FIELD
    elseif hasproperty(record, key)
        getproperty(record, key)
    else
        _MISSING_FIELD
    end
    if value === _MISSING_FIELD
        default === _MISSING_FIELD && throw(ArgumentError("missing required field: $(key)"))
        return default
    end
    return value
end

_has_record_field(record, key::Symbol) = record isa AbstractDict ?
    (haskey(record, key) || haskey(record, String(key))) : hasproperty(record, key)

function _identifier(value, label)
    value isa Union{AbstractString,Symbol} ||
        throw(ArgumentError("$(label) must be a string or symbol"))
    result = String(value)
    isempty(result) && throw(ArgumentError("$(label) must be nonempty"))
    return result
end

function _envelope_identifier(value, label)
    result = _identifier(value, label)
    occursin(r"^[a-z0-9][a-z0-9._-]*$", result) ||
        throw(ArgumentError("$(label) must satisfy the artifact identifier contract"))
    return result
end

function _finite_real(value, label; positive = false, nonnegative = false)
    value isa Real && !(value isa Bool) || throw(ArgumentError("$(label) must be real"))
    result = Float64(value)
    isfinite(result) || throw(ArgumentError("$(label) must be finite"))
    positive && result <= 0 && throw(ArgumentError("$(label) must be positive"))
    nonnegative && result < 0 && throw(ArgumentError("$(label) must be nonnegative"))
    return result
end

function _finite_matrix(value, label)
    value isa AbstractMatrix || throw(ArgumentError("$(label) must be a matrix"))
    size(value, 1) == size(value, 2) || throw(DimensionMismatch("$(label) must be square"))
    size(value, 1) >= 1 || throw(ArgumentError("$(label) must be nonempty"))
    matrix = ComplexF64.(value)
    all(number -> isfinite(real(number)) && isfinite(imag(number)), matrix) ||
        throw(ArgumentError("$(label) must contain only finite numbers"))
    return matrix
end

function _validate_finite_tree(value, label = "value")
    if value isa Complex
        isfinite(real(value)) && isfinite(imag(value)) ||
            throw(ArgumentError("$(label) contains a non-finite number"))
    elseif value isa Real
        isfinite(value) || throw(ArgumentError("$(label) contains a non-finite number"))
    elseif value isa AbstractDict
        for (key, child) in pairs(value)
            _validate_finite_tree(child, "$(label).$(key)")
        end
    elseif value isa NamedTuple
        for key in keys(value)
            _validate_finite_tree(getproperty(value, key), "$(label).$(key)")
        end
    elseif value isa Tuple || value isa AbstractArray
        for (index, child) in pairs(value)
            _validate_finite_tree(child, "$(label)[$(index)]")
        end
    end
    return value
end

_physical_key(record) = (
    record.shape_family_id, record.size_metric_value, record.N_sites, record.size_id,
)

function _normalize_size_records(records::AbstractVector)
    isempty(records) && throw(ArgumentError("at least one Modular size record is required"))
    normalized = NamedTuple[]
    for (index, source) in enumerate(records)
        sites = _record_value(source, :N_sites)
        sites isa Integer && !(sites isa Bool) && sites >= 1 ||
            throw(ArgumentError("records[$(index)].N_sites must be a positive integer"))
        push!(normalized, (
            source = source,
            size_id = _envelope_identifier(
                _record_value(source, :size_id), "records[$(index)].size_id",
            ),
            shape_family_id = _identifier(
                _record_value(source, :shape_family_id),
                "records[$(index)].shape_family_id",
            ),
            size_metric_value = _finite_real(
                _record_value(source, :size_metric_value),
                "records[$(index)].size_metric_value"; positive = true,
            ),
            N_sites = Int(sites),
        ))
    end
    candidate_dimensions = [_record_value(record.source,:candidate_manifold_dimension,nothing) for record in normalized]
    if any(!isnothing,candidate_dimensions)
        all(q -> q isa Integer && !(q isa Bool) && q>=2,candidate_dimensions) ||
            throw(ArgumentError("all candidate Modular records require their manifold dimension"))
        length(unique(candidate_dimensions))==1 ||
            throw(ArgumentError("Modular size comparisons cannot mix candidate dimensions"))
        length(unique(record.shape_family_id for record in normalized))==1 ||
            throw(ArgumentError("candidate Modular series must use one shape family"))
        for record in normalized
            _identifier(_record_value(record.source,:candidate_ground_space_artifact_id),"candidate ground ID")
            q=_record_value(record.source,:candidate_manifold_dimension)
            all(entry -> size(entry.matrix,1)==q,_normalize_s_entries(record)) ||
                throw(ArgumentError("S matrix dimension differs from candidate manifold"))
            all(entry -> size(entry.matrix,1)==q,_normalize_t_candidates(record)) ||
                throw(ArgumentError("T matrix dimension differs from candidate manifold"))
        end
    end
    ids = [record.size_id for record in normalized]
    length(ids) == length(unique(ids)) ||
        throw(ArgumentError("Modular size_id values must be unique"))
    return sort!(normalized; by = _physical_key)
end

function _phase_record(value::Complex)
    return Dict{String,Any}(
        "real" => _finite_real(real(value), "phase real part"),
        "imag" => _finite_real(imag(value), "phase imaginary part"),
    )
end

function _normalize_s_entries(record)
    entries = _record_value(record.source, :s_records, nothing)
    if entries === nothing
        matrix = _record_value(record.source, :s_matrix, nothing)
        matrix === nothing && return NamedTuple[]
        entries = [(
            matrix = matrix,
            gauge = _record_value(record.source, :s_gauge),
            matrix_role = _record_value(record.source, :s_matrix_role),
            record_id = _record_value(record.source, :s_record_id, record.size_id),
        )]
    end
    entries isa AbstractVector || throw(ArgumentError("s_records must be a vector"))
    result = NamedTuple[]
    for (index, entry) in enumerate(entries)
        role = _identifier(_record_value(entry, :matrix_role), "s_records[$(index)].matrix_role")
        role in _S_ROLES || throw(ArgumentError("unsupported S matrix role: $(role)"))
        role in _CONCISE_S_ROLES || continue
        gauge = _record_value(entry, :gauge)
        gauge isa ReversibleGauge ||
            throw(ArgumentError("S comparisons require a ReversibleGauge"))
        matrix = _finite_matrix(_record_value(entry, :matrix), "S matrix for $(record.size_id)")
        length(gauge.row_permutation) == size(matrix, 1) || throw(DimensionMismatch(
            "S matrix and reversible gauge dimensions differ for $(record.size_id)",
        ))
        push!(result, (
            record_id = _identifier(
                _record_value(entry, :record_id, "$(record.size_id).$(role)"),
                "s_records[$(index)].record_id",
            ),
            matrix_role = role,
            matrix = matrix,
            gauge = gauge,
        ))
    end
    ids = [entry.record_id for entry in result]
    length(ids) == length(unique(ids)) || throw(ArgumentError(
        "S record_id values must be unique within size $(record.size_id)",
    ))
    return sort!(result; by = entry -> (entry.matrix_role, entry.record_id))
end

function _normalize_permutation(value, dimension, label)
    value isa AbstractVector || throw(ArgumentError("$(label) must be a vector"))
    all(entry -> entry isa Integer && !(entry isa Bool), value) ||
        throw(ArgumentError("$(label) must contain integers"))
    result = Int.(value)
    sort(result) == collect(1:dimension) ||
        throw(ArgumentError("$(label) must be a permutation of 1:$(dimension)"))
    return result
end

function _canonical_label_order(value, dimension, label)
    value === nothing && return nothing
    value isa AbstractVector || throw(ArgumentError("$(label) must be a vector or null"))
    length(value) == dimension || throw(DimensionMismatch(
        "$(label) must have $(dimension) entries",
    ))
    labels = [_identifier(item, label) for item in value]
    length(labels) == length(unique(labels)) ||
        throw(ArgumentError("$(label) must contain unique labels"))
    return labels
end

function _normalize_t_candidates(record)
    candidates = _record_value(record.source, :t_candidates, Any[])
    candidates isa AbstractVector || throw(ArgumentError("t_candidates must be a vector"))
    result = NamedTuple[]
    for (index, candidate) in enumerate(candidates)
        forbidden = [key for key in _FORBIDDEN_T_GAUGE_FIELDS if _has_record_field(candidate, key)]
        isempty(forbidden) || throw(ArgumentError(
            "T candidate $(index) uses forbidden independent row/column gauge field(s): " *
            join(String.(forbidden), ", "),
        ))
        matrix = _finite_matrix(
            _record_value(candidate, :matrix), "T candidate matrix for $(record.size_id)",
        )
        mode = uppercase(_identifier(
            _record_value(candidate, :comparison_mode),
            "t_candidates[$(index)].comparison_mode",
        ))
        mode in ("DIRECT", "PROJECTIVE") ||
            throw(ArgumentError("T comparison_mode must be DIRECT or PROJECTIVE"))
        contract = _record_value(candidate, :alignment_contract, nothing)
        if contract !== nothing
            _identifier(contract, "t_candidates[$(index)].alignment_contract") ==
                "shared_anyon_labeling_v1" || throw(ArgumentError(
                    "unsupported T alignment contract",
                ))
        end
        labels = if _has_record_field(candidate, :canonical_label_order)
            _canonical_label_order(
                _record_value(candidate, :canonical_label_order), size(matrix, 1),
                "t_candidates[$(index)].canonical_label_order",
            )
        else
            nothing
        end
        push!(result, (
            candidate_id = _identifier(
                _record_value(candidate, :candidate_id),
                "t_candidates[$(index)].candidate_id",
            ),
            matrix = matrix,
            anyon_permutation = _normalize_permutation(
                _record_value(candidate, :anyon_permutation), size(matrix, 1),
                "t_candidates[$(index)].anyon_permutation",
            ),
            canonical_label_order = labels,
            comparison_mode = mode,
        ))
    end
    ids = [candidate.candidate_id for candidate in result]
    length(ids) == length(unique(ids)) || throw(ArgumentError(
        "T candidate_id values must be unique within size $(record.size_id)",
    ))
    return sort!(result; by = candidate -> candidate.candidate_id)
end

function _canonical_fusion_classes(classes)
    classes isa AbstractVector || throw(ArgumentError("fusion_classes must be a vector"))
    classified = sort!(unique(_identifier(item, "fusion class") for item in classes if item !== nothing))
    # Null records incomplete comparison, not an extra or shared class.
    return any(isnothing, classes) ? Any[classified..., nothing] : classified
end

function _fusion_input(record)
    sources = _record_value(record.source, :fusion_sources, nothing)
    if sources === nothing
        # Scalar inputs remain useful for pure comparisons. An artifact must
        # additionally bind them to typed source files before they have authority.
        classes = _canonical_fusion_classes(_record_value(record.source, :fusion_classes, Any[]))
        status = _record_value(record.source, :fusion_status, isempty(classes) ? "INSUFFICIENT_DATA" :
            count(!isnothing, classes) > 1 ? "AMBIGUOUS" : "AVAILABLE")
        ids = sort!(unique(String.(_record_value(record.source, :fusion_source_ids, String[]))))
        return (; classes, status = String(status), source_ids = ids)
    end
    sources isa AbstractVector || throw(ArgumentError("fusion_sources must contain typed source bindings"))
    classes, states, ids = Any[], String[], String[]
    for binding in sources
        artifact = _record_value(binding, :artifact, binding)
        String(artifact["artifact_type"]) == "fusion-rules-v1" || throw(ArgumentError(
            "fusion_sources requires independent fusion-rules-v1; bind legacy sources with fusion_source_ids",
        ))
        String(artifact["status"]) == "COMPLETED" || throw(ArgumentError("Fusion source is not completed"))
        source = artifact["data"]
        String(source["size_id"]) == record.size_id || throw(ArgumentError("Fusion source belongs to a different size"))
        push!(ids, String(artifact["artifact_id"]))
        outcome = String(source["outcome"])
        push!(states, outcome)
        outcome in ("AVAILABLE", "AMBIGUOUS") || continue
        append!(classes, [branch["fusion_ring_isomorphism_class"] for branch in source["branches"]
            if String(branch["status"]) == "PASS"])
    end
    length(ids) == length(unique(ids)) || throw(ArgumentError("Fusion source IDs must be unique"))
    classes = _canonical_fusion_classes(classes)
    status = if "UNRESOLVED" in states
        "UNRESOLVED"
    elseif !isempty(classes)
        count(!isnothing, classes) > 1 ? "AMBIGUOUS" : "AVAILABLE"
    elseif "DIAGNOSTIC_ONLY" in states
        "DIAGNOSTIC_ONLY"
    elseif isempty(states) || "INSUFFICIENT_DATA" in states
        "INSUFFICIENT_DATA"
    elseif "NOT_APPLICABLE" in states
        "NOT_APPLICABLE"
    else
        "UNAVAILABLE"
    end
    status in ("AVAILABLE", "AMBIGUOUS") || (classes = Any[])
    if _has_record_field(record.source, :fusion_classes)
        _canonical_fusion_classes(_record_value(record.source, :fusion_classes)) == classes ||
            throw(ArgumentError("Provided fusion classes differ from their typed sources"))
    end
    return (; classes, status, source_ids = sort!(ids))
end

_normalize_fusion_classes(record) = _fusion_input(record).classes

_normalized_distance(left, right) =
    norm(left - right) / max(norm(left), norm(right), eps(Float64))

function _compare_unique_s(size_entries, reference_entries, size_id, reference_size_id)
    if isempty(size_entries) || isempty(reference_entries)
        return (status = "INSUFFICIENT_DATA", distance = nothing)
    elseif length(size_entries) != 1 || length(reference_entries) != 1
        return (status = "AMBIGUOUS", distance = nothing)
    end
    left, right = only(size_entries), only(reference_entries)
    left.matrix_role == right.matrix_role ||
        return (status = "UNRESOLVED", distance = nothing)
    size(left.matrix) == size(right.matrix) ||
        return (status = "UNRESOLVED", distance = nothing)
    comparison = only(compare_modular_sizes([
        (size_id = size_id, matrix = left.matrix, gauge = left.gauge),
        (size_id = reference_size_id, matrix = right.matrix, gauge = right.gauge),
    ]).comparisons)
    return (
        status = "COMPARED",
        distance = _finite_real(
            comparison.normalized_frobenius_distance,
            "S normalized Frobenius distance"; nonnegative = true,
        ),
    )
end

function _t_comparison(size_candidate, reference_candidate)
    size(size_candidate.matrix) == size(reference_candidate.matrix) || return nothing
    size_candidate.comparison_mode == reference_candidate.comparison_mode || return nothing
    labels = size_candidate.canonical_label_order
    labels === nothing && return nothing
    labels == reference_candidate.canonical_label_order || return nothing
    size_matrix = size_candidate.matrix[
        size_candidate.anyon_permutation, size_candidate.anyon_permutation,
    ]
    reference_matrix = reference_candidate.matrix[
        reference_candidate.anyon_permutation, reference_candidate.anyon_permutation,
    ]
    if size_candidate.comparison_mode == "DIRECT"
        return (
            distance = _normalized_distance(size_matrix, reference_matrix),
            common_phase_treatment = "IDENTIFIED_DIRECT",
            applied_global_phase = 1.0 + 0.0im,
            phase_minimizer_status = "NOT_APPLICABLE",
        )
    end
    inner = dot(vec(reference_matrix), vec(size_matrix))
    inner_tolerance = eps(Float64) * max(norm(size_matrix) * norm(reference_matrix), 1.0)
    abs(inner) > inner_tolerance || return (
        distance = nothing,
        common_phase_treatment = "ONE_GLOBAL_UNIT_PHASE_REMOVED",
        applied_global_phase = 1.0 + 0.0im,
        phase_minimizer_status = "NONUNIQUE",
    )
    phase = inner / abs(inner)
    return (
        distance = _normalized_distance(size_matrix, phase .* reference_matrix),
        common_phase_treatment = "ONE_GLOBAL_UNIT_PHASE_REMOVED",
        applied_global_phase = phase,
        phase_minimizer_status = "UNIQUE",
    )
end

function _compare_unique_t(
    size_candidates, reference_candidates, family, size_id, reference_size_id,
)
    if isempty(size_candidates) || isempty(reference_candidates)
        return nothing, Dict{String,Any}(
            "shape_family_id" => family,
            "reference_size_id" => reference_size_id,
            "size_id" => size_id,
            "status" => "INSUFFICIENT_DATA",
            "reason" => "T candidates are unavailable",
            "candidate_ids" => [item.candidate_id for item in size_candidates],
            "reference_candidate_ids" => [item.candidate_id for item in reference_candidates],
        )
    elseif length(size_candidates) != 1 || length(reference_candidates) != 1
        return nothing, Dict{String,Any}(
            "shape_family_id" => family,
            "reference_size_id" => reference_size_id,
            "size_id" => size_id,
            "status" => "AMBIGUOUS",
            "reason" => "multiple surviving T candidates are retained without selection",
            "candidate_ids" => [item.candidate_id for item in size_candidates],
            "reference_candidate_ids" => [item.candidate_id for item in reference_candidates],
        )
    end
    size_candidate, reference_candidate = only(size_candidates), only(reference_candidates)
    comparison = _t_comparison(size_candidate, reference_candidate)
    if comparison === nothing || comparison.distance === nothing
        return nothing, Dict{String,Any}(
            "shape_family_id" => family,
            "reference_size_id" => reference_size_id,
            "size_id" => size_id,
            "status" => "UNRESOLVED",
            "reason" => comparison === nothing ?
                "no validated common canonical anyon labeling and comparison mode" :
                "the projective global-phase minimizer is nonunique",
            "candidate_ids" => [size_candidate.candidate_id],
            "reference_candidate_ids" => [reference_candidate.candidate_id],
        )
    end
    distance = _finite_real(
        comparison.distance, "T normalized Frobenius distance"; nonnegative = true,
    )
    return Dict{String,Any}(
        "shape_family_id" => family,
        "reference_size_id" => reference_size_id,
        "size_id" => size_id,
        "size_candidate_id" => size_candidate.candidate_id,
        "reference_candidate_id" => reference_candidate.candidate_id,
        "size_permutation" => copy(size_candidate.anyon_permutation),
        "reference_permutation" => copy(reference_candidate.anyon_permutation),
        "canonical_label_order" => copy(size_candidate.canonical_label_order),
        "comparison_mode" => size_candidate.comparison_mode,
        "common_phase_treatment" => comparison.common_phase_treatment,
        "applied_global_phase" => _phase_record(comparison.applied_global_phase),
        "phase_minimizer_status" => comparison.phase_minimizer_status,
        "normalized_frobenius_distance" => distance,
        "status" => "COMPARED",
    ), nothing
end

function _aggregate_status(statuses)
    isempty(statuses) && return "INSUFFICIENT_DATA"
    "INCONSISTENT" in statuses && return "INCONSISTENT"
    "AMBIGUOUS" in statuses && return "AMBIGUOUS"
    all(==("COMPARED"), statuses) && return "COMPARED"
    all(==("INSUFFICIENT_DATA"), statuses) && return "INSUFFICIENT_DATA"
    "PARTIAL" in statuses && return "PARTIAL"
    "COMPARED" in statuses && return "PARTIAL"
    "UNRESOLVED" in statuses && return "UNRESOLVED"
    return "INSUFFICIENT_DATA"
end

"""Compare unique T results only to the largest physical size in each shape family."""
function compare_modular_t_sizes(records::AbstractVector; tie_tolerance::Real = 1e-12)
    tolerance = _finite_real(tie_tolerance, "tie_tolerance"; nonnegative = true)
    ordered = _normalize_size_records(records)
    candidates = Dict(
        record.size_id => _normalize_t_candidates(record) for record in ordered
    )
    comparisons = Dict{String,Any}[]
    unresolved = Dict{String,Any}[]
    for family in sort!(unique(record.shape_family_id for record in ordered))
        family_records = [record for record in ordered if record.shape_family_id == family]
        length(family_records) >= 2 || continue
        reference = last(family_records)
        reference_candidates = candidates[reference.size_id]
        for record in family_records[1:(length(family_records) - 1)]
            comparison, issue = _compare_unique_t(
                candidates[record.size_id], reference_candidates, family,
                record.size_id, reference.size_id,
            )
            comparison === nothing || push!(comparisons, comparison)
            issue === nothing || push!(unresolved, issue)
        end
    end
    statuses = vcat(
        fill("COMPARED", length(comparisons)),
        [String(item["status"]) for item in unresolved],
    )
    result = (
        outcome = _aggregate_status(statuses),
        comparisons = comparisons,
        unresolved_pairs = unresolved,
        tie_tolerance = tolerance,
    )
    _validate_finite_tree(result, "T comparison result")
    return result
end

function _per_size_record(record)
    s_entries = _normalize_s_entries(record)
    t_candidates = _normalize_t_candidates(record)
    fusion = _fusion_input(record)
    return Dict{String,Any}(
        "size_id" => record.size_id,
        "shape_family_id" => record.shape_family_id,
        "size_metric_value" => record.size_metric_value,
        "N_sites" => record.N_sites,
        "s_status" => isempty(s_entries) ? "INSUFFICIENT_DATA" :
                      length(s_entries) == 1 ? "AVAILABLE" : "AMBIGUOUS",
        "s_matrix_roles" => [entry.matrix_role for entry in s_entries],
        "s_record_ids" => [entry.record_id for entry in s_entries],
        "t_status" => isempty(t_candidates) ? "INSUFFICIENT_DATA" :
                      length(t_candidates) == 1 ? "AVAILABLE" : "AMBIGUOUS",
        "t_candidate_ids" => [candidate.candidate_id for candidate in t_candidates],
        "t_candidate_records" => [Dict{String,Any}(
            "candidate_id" => candidate.candidate_id,
            "anyon_permutation" => copy(candidate.anyon_permutation),
            "canonical_label_order" => candidate.canonical_label_order === nothing ?
                nothing : copy(candidate.canonical_label_order),
            "comparison_mode" => candidate.comparison_mode,
        ) for candidate in t_candidates],
        "fusion_status" => fusion.status,
        "fusion_ring_isomorphism_classes" => fusion.classes,
        "fusion_source_ids" => fusion.source_ids,
    )
end

function _fusion_comparison(classes, reference_classes)
    if isempty(classes) || isempty(reference_classes)
        return (status = "INSUFFICIENT_DATA", common = String[])
    end
    common = sort!(collect(intersect(Set(filter(!isnothing, classes)), Set(filter(!isnothing, reference_classes)))))
    status = if any(isnothing, classes) || any(isnothing, reference_classes)
        "UNRESOLVED"
    elseif isempty(common)
        "INCONSISTENT"
    elseif length(classes) == length(reference_classes) == length(common) == 1
        "STABLE"
    else
        "AMBIGUOUS"
    end
    return (status = status, common = common)
end

function _row_status(s_status, t_status, fusion_status)
    statuses = [s_status, t_status, fusion_status]
    "INCONSISTENT" in statuses && return "INCONSISTENT"
    "AMBIGUOUS" in statuses && return "AMBIGUOUS"
    all(status -> status in ("COMPARED", "STABLE"), statuses) && return "COMPARED"
    all(==("INSUFFICIENT_DATA"), statuses) && return "INSUFFICIENT_DATA"
    any(status -> status in ("COMPARED", "STABLE"), statuses) && return "PARTIAL"
    "UNRESOLVED" in statuses && return "UNRESOLVED"
    return "INSUFFICIENT_DATA"
end

function _size_dependence(ordered)
    result = Dict{String,Any}[]
    for family in sort!(unique(record.shape_family_id for record in ordered))
        records = [record for record in ordered if record.shape_family_id == family]
        reference = last(records)
        reference_s = _normalize_s_entries(reference)
        reference_t = _normalize_t_candidates(reference)
        reference_fusion = _normalize_fusion_classes(reference)
        rows = Dict{String,Any}[]
        for record in records[1:(length(records) - 1)]
            s = _compare_unique_s(
                _normalize_s_entries(record), reference_s,
                record.size_id, reference.size_id,
            )
            t_comparison, t_issue = _compare_unique_t(
                _normalize_t_candidates(record), reference_t, family,
                record.size_id, reference.size_id,
            )
            t_status = t_comparison === nothing ? String(t_issue["status"]) : "COMPARED"
            fusion = _fusion_comparison(_normalize_fusion_classes(record), reference_fusion)
            push!(rows, Dict{String,Any}(
                "size_id" => record.size_id,
                "s_status" => s.status,
                "s_distance" => s.distance,
                "t_status" => t_status,
                "t_distance" => t_comparison === nothing ? nothing :
                    t_comparison["normalized_frobenius_distance"],
                "t_alignment" => t_comparison,
                "fusion_class_status" => fusion.status,
                "common_fusion_classes" => fusion.common,
                "status" => _row_status(s.status, t_status, fusion.status),
            ))
        end
        push!(result, Dict{String,Any}(
            "shape_family_id" => family,
            "reference_size_id" => reference.size_id,
            "rows" => rows,
            "status" => _aggregate_status([String(row["status"]) for row in rows]),
        ))
    end
    return result
end

function _series_limitations(records, per_size, dependence)
    limitations = String[]
    all(family -> length([record for record in records if record.shape_family_id == family]) < 2,
        unique(record.shape_family_id for record in records)) && push!(
        limitations, "cross-size comparison requires at least two sizes in one shape family",
    )
    length(unique(record.shape_family_id for record in records)) > 1 &&
        push!(limitations, "shape families are compared separately")
    any(record -> record["s_status"] == "AMBIGUOUS", per_size) &&
        push!(limitations, "multiple surviving S branches are retained without selection")
    any(record -> record["t_status"] == "AMBIGUOUS", per_size) &&
        push!(limitations, "multiple surviving T candidates are retained without selection")
    any(row -> row["t_status"] == "UNRESOLVED",
        Iterators.flatten(item["rows"] for item in dependence)) && push!(
        limitations, "a cross-size T comparison lacks a common canonical anyon labeling",
    )
    any(row -> row["fusion_class_status"] == "UNRESOLVED",
        Iterators.flatten(item["rows"] for item in dependence)) && push!(
        limitations, "valid fusion tables are available but their equivalence under relabeling is unresolved",
    )
    return sort!(unique(limitations))
end

"""Assemble compact reference-size Modular S, T, and fusion dependence data."""
function assemble_modular_data_series(
    records::AbstractVector;
    size_metric::Union{AbstractString,Symbol} = "shortest_noncontractible_cycle",
    shape_family_handling::Union{AbstractString,Symbol} = "SEPARATE_COMPARISONS",
    t_tie_tolerance::Real = 1e-12,
)
    metric = _identifier(size_metric, "size_metric")
    handling = uppercase(_identifier(shape_family_handling, "shape_family_handling"))
    handling == "SEPARATE_COMPARISONS" || throw(ArgumentError(
        "Modular series require SEPARATE_COMPARISONS shape-family handling",
    ))
    _finite_real(t_tie_tolerance, "t_tie_tolerance"; nonnegative = true)
    ordered = _normalize_size_records(records)
    per_size = [_per_size_record(record) for record in ordered]
    dependence = _size_dependence(ordered)
    data = Dict{String,Any}(
        "per_size_records" => per_size,
        "size_dependence" => dependence,
        "size_metric" => metric,
        "shape_family_handling" => handling,
        "outcome" => _aggregate_status([
            String(item["status"]) for item in dependence
        ]),
        "limitations" => _series_limitations(ordered, per_size, dependence),
    )
    q=_record_value(first(ordered).source,:candidate_manifold_dimension,nothing)
    if q !== nothing
        data["candidate_manifold_dimension"]=q
        data["candidate_ground_space_artifact_ids"]=[String(_record_value(r.source,:candidate_ground_space_artifact_id)) for r in ordered]
    end
    _validate_finite_tree(data, "Modular series data")
    return data
end

function _string_dict(value)
    value isa AbstractDict ||
        throw(ArgumentError("envelope metadata objects must be dictionaries"))
    return Dict{String,Any}(String(key) => child for (key, child) in pairs(value))
end

function _validate_typed_evidence_parents(data, parents)
    parent_types = String[String(parent["artifact_type"]) for parent in parents]
    allowed = Set([
        "ground-space-series-v1", "modular-s-v1", "modular-s-v2", "modular-t-v1",
        "validation-report-v1", "fusion-rules-v1",
    ])
    all(parent_type -> parent_type in allowed, parent_types) ||
        throw(ArgumentError("modular series has an unrelated direct parent type"))
    records = data["per_size_records"]
    has_s_evidence = any(record -> !isempty(record["s_record_ids"]), records)
    has_t_evidence = any(record -> !isempty(record["t_candidate_ids"]), records)
    has_s_parents = any(parent_type ->
        parent_type in ("modular-s-v1", "modular-s-v2"), parent_types)
    has_t_parents = "modular-t-v1" in parent_types
    (!has_s_evidence || has_s_parents) || throw(ArgumentError(
        "modular series S evidence lacks typed S parents",
    ))
    has_t_evidence == has_t_parents || throw(ArgumentError(
        "modular series T evidence does not match its typed T parents",
    ))
    by_id = Dict(String(parent["artifact_id"]) => String(parent["artifact_type"]) for parent in parents)
    for record in records
        ids = get(record, "fusion_source_ids", nothing)
        if ids === nothing
            # Historical records can be replayed only against actual embedded
            # Verlinde data, never an arbitrary Modular S v1 parent.
            isempty(record["fusion_ring_isomorphism_classes"]) || "modular-s-v2" in parent_types ||
                throw(ArgumentError("Fusion classes lack their typed source"))
            continue
        end
        all(id -> get(by_id, String(id), "") in ("fusion-rules-v1", "modular-s-v2"), ids) ||
            throw(ArgumentError("Fusion source IDs must name direct fusion or legacy S parents"))
        (!isempty(record["fusion_ring_isomorphism_classes"]) || record["fusion_status"] != "INSUFFICIENT_DATA") &&
            isempty(ids) && throw(ArgumentError("Fusion evidence cannot be published without bound source IDs"))
    end
    return nothing
end

function _validate_envelope_entries(parents, controls, payloads, limitations)
    for parent in parents
        parent isa AbstractDict || throw(ArgumentError("parent artifact must be an object"))
        all(key -> haskey(parent, key), ("artifact_type", "artifact_id", "path", "sha256")) ||
            throw(ArgumentError("parent artifact lacks required fields"))
        occursin(_RUN_PAYLOAD_PATTERN, String(parent["path"])) ||
            throw(ArgumentError("parent artifact path is not a canonical run payload path"))
        occursin(r"^[0-9a-f]{64}$", String(parent["sha256"])) ||
            throw(ArgumentError("parent artifact SHA-256 is invalid"))
    end
    for control in controls
        control isa AbstractDict || throw(ArgumentError("numerical control must be an object"))
        all(key -> haskey(control, key), ("name", "semantic_role", "value")) ||
            throw(ArgumentError("numerical control lacks required fields"))
        String(control["semantic_role"]) in (
            "physical_scope", "lossless_transform", "search_control", "operational_stop",
        ) || throw(ArgumentError("numerical control has an invalid semantic role"))
    end
    for payload in payloads
        payload isa AbstractDict || throw(ArgumentError("payload must be an object"))
        all(key -> haskey(payload, key), ("role", "path", "media_type", "sha256")) ||
            throw(ArgumentError("payload lacks required fields"))
        occursin(_RUN_PAYLOAD_PATTERN, String(payload["path"])) ||
            throw(ArgumentError("payload path is not a canonical run payload path"))
        occursin(r"^[0-9a-f]{64}$", String(payload["sha256"])) ||
            throw(ArgumentError("payload SHA-256 is invalid"))
    end
    any(isempty, limitations) &&
        throw(ArgumentError("limitations must contain only nonempty strings"))
    return nothing
end

"""Wrap assembled data in the standard modular-data-series-v1 artifact envelope."""
function modular_data_series_envelope(data; metadata, parent_artifacts)
    metadata isa AbstractDict || throw(ArgumentError("metadata must be a dictionary"))
    artifact_id = _envelope_identifier(
        _record_value(metadata, :artifact_id), "metadata.artifact_id",
    )
    run_id = _envelope_identifier(_record_value(metadata, :run_id), "metadata.run_id")
    snapshot = lowercase(_identifier(
        _record_value(metadata, :model_snapshot_sha256),
        "metadata.model_snapshot_sha256",
    ))
    occursin(r"^[0-9a-f]{64}$", snapshot) || throw(ArgumentError(
        "model_snapshot_sha256 must be a lowercase SHA-256 digest",
    ))
    source_hash = bytes2hex(sha256(read(@__FILE__)))
    method = _identifier(_record_value(metadata, :method, "common"), "metadata.method")
    method in ("common", "ed", "dmrg") ||
        throw(ArgumentError("metadata.method must be common, ed, or dmrg"))
    parents = collect(parent_artifacts)
    parent_ids = String[String(parent["artifact_id"]) for parent in parents]
    length(parent_ids) == length(unique(parent_ids)) ||
        throw(ArgumentError("parent_artifacts must have unique artifact IDs"))
    numerical_controls = collect(_record_value(metadata, :numerical_controls, Any[]))
    control_names = String[
        String(control["name"]) for control in numerical_controls
        if control isa AbstractDict && haskey(control, "name")
    ]
    length(control_names) == length(unique(control_names)) ||
        throw(ArgumentError("numerical_controls must have unique names"))
    payloads = collect(_record_value(metadata, :payloads, Any[]))
    payload_roles = String[String(payload["role"]) for payload in payloads]
    length(payload_roles) == length(unique(payload_roles)) ||
        throw(ArgumentError("payloads must have unique roles"))
    limitations = sort!(unique(String.(get(data, "limitations", Any[]))))
    _validate_envelope_entries(parents, numerical_controls, payloads, limitations)
    implementation = _record_value(metadata, :implementation, Dict{String,Any}(
        "implementation_id" => "modular_data_series",
        "version" => "1",
        "source_sha256" => source_hash,
        "registry_status" => "experimental",
    ))
    producer = _record_value(metadata, :producer, Dict{String,Any}(
        "kind" => "workflow",
        "component_id" => "modular_data_series",
        "component_version" => "1",
    ))
    environment = _record_value(metadata, :environment, Dict{String,Any}(
        "environment_id" => "diagnostics",
        "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ))
    envelope = Dict{String,Any}(
        "schema_version" => "modular-data-series-v1",
        "artifact_type" => "modular-data-series-v1",
        "artifact_id" => artifact_id,
        "run_id" => run_id,
        "producer" => _string_dict(producer),
        "method" => method,
        "implementation" => _string_dict(implementation),
        "environment" => _string_dict(environment),
        "model_snapshot_sha256" => snapshot,
        "parent_artifacts" => parents,
        "numerical_controls" => numerical_controls,
        "status" => "COMPLETED",
        "limitations" => limitations,
        "payloads" => payloads,
        "data" => data,
    )
    _validate_finite_tree(envelope, "Modular series envelope")
    _validate_typed_evidence_parents(data, parents)
    return envelope
end

"""Partition candidate records by dimension and shape without cross-product matching."""
function assemble_candidate_modular_data_series(records::AbstractVector;kwargs...)
    groups=Dict{Tuple{String,Int},Vector{Any}}()
    for record in records
        q=_record_value(record,:candidate_manifold_dimension)
        q isa Integer && q>=2 || throw(ArgumentError("candidate Modular dimension must be at least two"))
        family=String(_record_value(record,:shape_family_id))
        push!(get!(groups,(family,q),Any[]),record)
    end
    return [assemble_modular_data_series(groups[key];kwargs...) for key in sort!(collect(keys(groups)))]
end

end # module
