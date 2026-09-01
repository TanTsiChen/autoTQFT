module ModularSeries

using LinearAlgebra
using SHA

using ..ModularQuality: ReversibleGauge, compare_modular_sizes

export compare_modular_t_sizes, assemble_modular_data_series,
       modular_data_series_envelope

struct _MissingField end
const _MISSING_FIELD = _MissingField()
const _RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"

function _record_value(record, key::Symbol, default = _MISSING_FIELD)
    value = if record isa AbstractDict
        if haskey(record, key)
            record[key]
        elseif haskey(record, String(key))
            record[String(key)]
        else
            _MISSING_FIELD
        end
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

function _identifier(value, label)
    value isa Union{AbstractString,Symbol} ||
        throw(ArgumentError("$(label) must be a string or symbol"))
    identifier = String(value)
    isempty(identifier) && throw(ArgumentError("$(label) must be nonempty"))
    return identifier
end

function _envelope_identifier(value, label)
    identifier = _identifier(value, label)
    occursin(r"^[a-z0-9][a-z0-9._-]*$", identifier) ||
        throw(ArgumentError("$(label) must satisfy the artifact identifier contract"))
    return identifier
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

function _normalize_size_records(records::AbstractVector)
    isempty(records) && throw(ArgumentError("at least one Modular size record is required"))
    normalized = NamedTuple[]
    for (index, record) in enumerate(records)
        size_id = _envelope_identifier(
            _record_value(record, :size_id), "records[$(index)].size_id",
        )
        family = _identifier(
            _record_value(record, :shape_family_id),
            "records[$(index)].shape_family_id",
        )
        metric = _finite_real(
            _record_value(record, :size_metric_value),
            "records[$(index)].size_metric_value";
            positive = true,
        )
        site_count = _record_value(record, :N_sites)
        site_count isa Integer && !(site_count isa Bool) && site_count >= 1 ||
            throw(ArgumentError("records[$(index)].N_sites must be a positive integer"))
        push!(normalized, (
            source = record,
            size_id = size_id,
            shape_family_id = family,
            size_metric_value = metric,
            N_sites = Int(site_count),
        ))
    end
    ids = [record.size_id for record in normalized]
    length(ids) == length(unique(ids)) ||
        throw(ArgumentError("Modular size_id values must be unique"))
    return sort!(normalized; by = _physical_key)
end

_physical_key(record) = (
    record.shape_family_id,
    record.size_metric_value,
    record.N_sites,
    record.size_id,
)

function _phase_record(phase::Complex)
    isfinite(real(phase)) && isfinite(imag(phase)) ||
        throw(ArgumentError("recorded phase must be finite"))
    return Dict{String,Any}(
        "real" => Float64(real(phase)),
        "imag" => Float64(imag(phase)),
    )
end

function _gauge_record(gauge::ReversibleGauge)
    return Dict{String,Any}(
        "row_permutation" => copy(gauge.row_permutation),
        "column_permutation" => copy(gauge.column_permutation),
        "row_phases" => [_phase_record(value) for value in gauge.row_phases],
        "column_phases" => [_phase_record(value) for value in gauge.column_phases],
    )
end

const _S_ROLE_ORDER = Dict(
    "blind_convention_aligned" => 1,
    "raw_overlap" => 2,
    "lowdin_conditioned" => 3,
    "polar_unitary" => 4,
)

function _normalize_s_entries(record)
    source = record.source
    entries = _record_value(source, :s_records, nothing)
    if entries === nothing
        matrix = _record_value(source, :s_matrix, nothing)
        matrix === nothing && return NamedTuple[]
        entries = [(
            matrix = matrix,
            gauge = _record_value(source, :s_gauge),
            matrix_role = _record_value(source, :s_matrix_role),
            record_id = _record_value(source, :s_record_id, record.size_id),
        )]
    else
        entries isa AbstractVector || throw(ArgumentError("s_records must be a vector"))
    end
    result = NamedTuple[]
    for (index, entry) in enumerate(entries)
        role = _identifier(
            _record_value(entry, :matrix_role),
            "s_records[$(index)].matrix_role",
        )
        haskey(_S_ROLE_ORDER, role) ||
            throw(ArgumentError("unsupported S matrix role: $(role)"))
        gauge = _record_value(entry, :gauge)
        gauge isa ReversibleGauge ||
            throw(ArgumentError("S comparisons require a ReversibleGauge"))
        push!(result, (
            size_id = record.size_id,
            shape_family_id = record.shape_family_id,
            matrix_role = role,
            record_id = _identifier(
                _record_value(entry, :record_id, "$(record.size_id).$(role)"),
                "s_records[$(index)].record_id",
            ),
            matrix = _finite_matrix(
                _record_value(entry, :matrix),
                "S matrix for $(record.size_id)",
            ),
            gauge = gauge,
            physical_key = _physical_key(record),
        ))
    end
    record_ids = [entry.record_id for entry in result]
    length(record_ids) == length(unique(record_ids)) || throw(ArgumentError(
        "S record_id values must be unique within size $(record.size_id)",
    ))
    return sort!(result; by = entry -> (
        get(_S_ROLE_ORDER, entry.matrix_role, typemax(Int)), entry.record_id,
    ))
end

function _compare_s_sizes(records)
    entries = reduce(vcat, (_normalize_s_entries(record) for record in records);
                     init = NamedTuple[])
    groups = Dict{Tuple{String,String},Vector{NamedTuple}}()
    for entry in entries
        push!(get!(groups, (entry.shape_family_id, entry.matrix_role), NamedTuple[]), entry)
    end
    comparisons = Dict{String,Any}[]
    for group_key in sort!(collect(keys(groups)); by = key -> (
        key[1], get(_S_ROLE_ORDER, key[2], typemax(Int)), key[2],
    ))
        group = sort!(groups[group_key]; by = entry -> (
            entry.physical_key, entry.record_id,
        ))
        length(group) >= 2 || continue
        dimensions = unique(size(entry.matrix) for entry in group)
        length(dimensions) == 1 || throw(DimensionMismatch(
            "cross-size S matrices differ in size for shape family $(group_key[1]) " *
            "and role $(group_key[2])",
        ))

        size_ids = unique(entry.size_id for entry in group)
        for left_index in 1:(length(size_ids) - 1)
            left_id = size_ids[left_index]
            left_entries = [entry for entry in group if entry.size_id == left_id]
            for right_index in (left_index + 1):length(size_ids)
                right_id = size_ids[right_index]
                right_entries = [entry for entry in group if entry.size_id == right_id]
                for left in left_entries, right in right_entries
                    quality_result = compare_modular_sizes([
                        (size_id = left_id, matrix = left.matrix, gauge = left.gauge),
                        (size_id = right_id, matrix = right.matrix, gauge = right.gauge),
                    ])
                    item = only(quality_result.comparisons)
                    distance = _finite_real(
                        item.normalized_frobenius_distance,
                        "S normalized Frobenius distance";
                        nonnegative = true,
                    )
                    push!(comparisons, Dict{String,Any}(
                        "shape_family_id" => group_key[1],
                        "matrix_role" => group_key[2],
                        "left_size_id" => left_id,
                        "right_size_id" => right_id,
                        "left_record_id" => left.record_id,
                        "right_record_id" => right.record_id,
                        "normalized_frobenius_distance" => distance,
                        "gauge_class" => "reversible_permutations_and_unit_phases",
                        "left_applied_gauge" => _gauge_record(left.gauge),
                        "right_applied_gauge" => _gauge_record(right.gauge),
                        "status" => "COMPARED",
                    ))
                end
            end
        end
    end
    return sort!(comparisons; by = comparison -> (
        String(comparison["shape_family_id"]),
        get(_S_ROLE_ORDER, String(comparison["matrix_role"]), typemax(Int)),
        findfirst(record -> record.size_id == comparison["left_size_id"], records),
        findfirst(record -> record.size_id == comparison["right_size_id"], records),
        String(comparison["left_record_id"]), String(comparison["right_record_id"]),
    ))
end

const _FORBIDDEN_T_GAUGE_FIELDS = (
    :gauge,
    :reversible_gauge,
    :row_phases,
    :column_phases,
    :row_phase,
    :column_phase,
    :row_permutation,
    :column_permutation,
)

function _has_record_field(record, key::Symbol)
    if record isa AbstractDict
        return haskey(record, key) || haskey(record, String(key))
    end
    return hasproperty(record, key)
end

function _normalize_permutation(value, dimension, label)
    value isa AbstractVector || throw(ArgumentError("$(label) must be a vector"))
    all(entry -> entry isa Integer && !(entry isa Bool), value) ||
        throw(ArgumentError("$(label) must contain integers"))
    permutation = Int.(value)
    sort(permutation) == collect(1:dimension) ||
        throw(ArgumentError("$(label) must be a permutation of 1:$(dimension)"))
    return permutation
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
            _record_value(candidate, :matrix),
            "T candidate matrix for $(record.size_id)",
        )
        mode = uppercase(_identifier(
            _record_value(candidate, :comparison_mode),
            "t_candidates[$(index)].comparison_mode",
        ))
        mode in ("DIRECT", "PROJECTIVE") ||
            throw(ArgumentError("T comparison_mode must be DIRECT or PROJECTIVE"))
        push!(result, (
            size_id = record.size_id,
            candidate_id = _identifier(
                _record_value(candidate, :candidate_id),
                "t_candidates[$(index)].candidate_id",
            ),
            matrix = matrix,
            anyon_permutation = _normalize_permutation(
                _record_value(candidate, :anyon_permutation),
                size(matrix, 1),
                "t_candidates[$(index)].anyon_permutation",
            ),
            comparison_mode = mode,
            alignment_contract = _identifier(
                _record_value(candidate, :alignment_contract),
                "t_candidates[$(index)].alignment_contract",
            ),
            alignment_receipt_id = _identifier(
                _record_value(candidate, :alignment_receipt_id),
                "t_candidates[$(index)].alignment_receipt_id",
            ),
        ))
    end
    all(candidate -> candidate.alignment_contract == "shared_anyon_labeling_v1", result) ||
        throw(ArgumentError(
            "T candidates require the shared_anyon_labeling_v1 alignment contract",
        ))
    ids = [candidate.candidate_id for candidate in result]
    length(ids) == length(unique(ids)) || throw(ArgumentError(
        "T candidate_id values must be unique within size $(record.size_id)",
    ))
    return sort!(result; by = candidate -> (
        candidate.comparison_mode,
        Tuple(candidate.anyon_permutation),
        candidate.candidate_id,
    ))
end

function _normalized_distance(left, right)
    denominator = max(norm(left), norm(right), eps(Float64))
    return norm(left - right) / denominator
end

function _t_candidate_comparison(left, right)
    left.anyon_permutation == right.anyon_permutation || return nothing
    left.comparison_mode == right.comparison_mode || return nothing
    size(left.matrix) == size(right.matrix) || return nothing
    permutation = left.anyon_permutation
    left_matrix = left.matrix[permutation, permutation]
    right_matrix = right.matrix[permutation, permutation]
    if left.comparison_mode == "DIRECT"
        distance = _normalized_distance(left_matrix, right_matrix)
        return (
            comparison_mode = "DIRECT",
            common_phase_treatment = "IDENTIFIED_DIRECT",
            applied_global_phase = 1.0 + 0.0im,
            phase_minimizer_status = "NOT_APPLICABLE",
            normalized_frobenius_distance = distance,
        )
    end

    inner = dot(vec(right_matrix), vec(left_matrix))
    inner_tolerance = eps(Float64) * max(norm(left_matrix) * norm(right_matrix), 1.0)
    unique_phase = abs(inner) > inner_tolerance
    phase = unique_phase ? inner / abs(inner) : 1.0 + 0.0im
    distance = _normalized_distance(left_matrix, phase .* right_matrix)
    return (
        comparison_mode = "PROJECTIVE",
        common_phase_treatment = "ONE_GLOBAL_UNIT_PHASE_REMOVED",
        applied_global_phase = phase,
        phase_minimizer_status = unique_phase ? "UNIQUE" : "NONUNIQUE",
        normalized_frobenius_distance = distance,
    )
end

function _t_pair_record(left_record, right_record, left, right, comparison, tie_count)
    distance = _finite_real(
        comparison.normalized_frobenius_distance,
        "T normalized Frobenius distance";
        nonnegative = true,
    )
    phase = ComplexF64(comparison.applied_global_phase)
    return Dict{String,Any}(
        "shape_family_id" => left_record.shape_family_id,
        "left_size_id" => left_record.size_id,
        "right_size_id" => right_record.size_id,
        "left_candidate_id" => left.candidate_id,
        "right_candidate_id" => right.candidate_id,
        "shared_anyon_permutation" => copy(left.anyon_permutation),
        "alignment_contract" => left.alignment_contract,
        "left_alignment_receipt_id" => left.alignment_receipt_id,
        "right_alignment_receipt_id" => right.alignment_receipt_id,
        "comparison_mode" => comparison.comparison_mode,
        "common_phase_treatment" => comparison.common_phase_treatment,
        "applied_global_phase" => _phase_record(phase),
        "removed_global_phase" => _phase_record(conj(phase)),
        "phase_minimizer_status" => comparison.phase_minimizer_status,
        "normalized_frobenius_distance" => distance,
        "status" => tie_count == 1 ? "UNIQUE" : "TIED",
        "tie_count" => tie_count,
    )
end

function _tie(dist, best, tolerance)
    return abs(dist - best) <= tolerance * max(1.0, abs(dist), abs(best))
end

"""Compare T candidates without the independent row/column phase gauge used for S."""
function compare_modular_t_sizes(records::AbstractVector; tie_tolerance::Real = 1e-12)
    tolerance = _finite_real(tie_tolerance, "tie_tolerance"; nonnegative = true)
    ordered = _normalize_size_records(records)
    candidates = Dict(
        record.size_id => _normalize_t_candidates(record) for record in ordered
    )
    comparisons = Dict{String,Any}[]
    unresolved = Dict{String,Any}[]
    attempted_with_candidates = false

    for left_index in 1:(length(ordered) - 1)
        left_record = ordered[left_index]
        for right_index in (left_index + 1):length(ordered)
            right_record = ordered[right_index]
            left_record.shape_family_id == right_record.shape_family_id || continue
            left_candidates = candidates[left_record.size_id]
            right_candidates = candidates[right_record.size_id]
            if isempty(left_candidates) || isempty(right_candidates)
                missing_ids = String[]
                isempty(left_candidates) && push!(missing_ids, left_record.size_id)
                isempty(right_candidates) && push!(missing_ids, right_record.size_id)
                push!(unresolved, Dict{String,Any}(
                    "shape_family_id" => left_record.shape_family_id,
                    "left_size_id" => left_record.size_id,
                    "right_size_id" => right_record.size_id,
                    "status" => "INSUFFICIENT_DATA",
                    "reason" => "T candidates are unavailable",
                    "omitted_size_ids" => missing_ids,
                ))
                continue
            end
            attempted_with_candidates = true

            compatible = NamedTuple[]
            for left in left_candidates, right in right_candidates
                result = _t_candidate_comparison(left, right)
                result === nothing || push!(compatible, (
                    left = left,
                    right = right,
                    comparison = result,
                ))
            end
            if isempty(compatible)
                push!(unresolved, Dict{String,Any}(
                    "shape_family_id" => left_record.shape_family_id,
                    "left_size_id" => left_record.size_id,
                    "right_size_id" => right_record.size_id,
                    "status" => "UNRESOLVED",
                    "reason" => "no shared anyon permutation and phase treatment",
                    "omitted_size_ids" => String[],
                ))
                continue
            end

            direct = filter(
                item -> item.comparison.comparison_mode == "DIRECT",
                compatible,
            )
            admissible = isempty(direct) ? compatible : direct
            best = minimum(item.comparison.normalized_frobenius_distance for item in admissible)
            tied = filter(
                item -> _tie(
                    item.comparison.normalized_frobenius_distance,
                    best,
                    tolerance,
                ),
                admissible,
            )
            sort!(tied; by = item -> (
                item.comparison.comparison_mode,
                Tuple(item.left.anyon_permutation),
                item.left.candidate_id,
                item.right.candidate_id,
            ))
            for item in tied
                push!(comparisons, _t_pair_record(
                    left_record,
                    right_record,
                    item.left,
                    item.right,
                    item.comparison,
                    length(tied),
                ))
            end
        end
    end

    sort!(unresolved; by = record -> (
        String(record["shape_family_id"]),
        String(record["left_size_id"]),
        String(record["right_size_id"]),
        String(record["status"]),
        String(record["reason"]),
    ))

    outcome = if length(ordered) < 2
        "INSUFFICIENT_DATA"
    elseif isempty(comparisons)
        attempted_with_candidates ? "UNRESOLVED" : "INSUFFICIENT_DATA"
    elseif any(record -> record["status"] == "UNRESOLVED", unresolved)
        "UNRESOLVED"
    elseif any(record -> record["status"] == "INSUFFICIENT_DATA", unresolved)
        "INSUFFICIENT_DATA"
    elseif any(record -> record["status"] == "TIED", comparisons) ||
           any(record -> record["phase_minimizer_status"] == "NONUNIQUE", comparisons)
        "AMBIGUOUS"
    else
        "STABLE"
    end
    result = (
        outcome = outcome,
        comparisons = comparisons,
        unresolved_pairs = unresolved,
        tie_tolerance = tolerance,
    )
    _validate_finite_tree(result, "T comparison result")
    return result
end

function _normalize_fusion_classes(record)
    classes = _record_value(record.source, :fusion_classes, Any[])
    classes isa AbstractVector || throw(ArgumentError("fusion_classes must be a vector"))
    return sort!(unique(_identifier(value, "fusion class") for value in classes))
end

function _compare_fusion_sizes(records)
    result = Dict{String,Any}[]
    families = sort!(unique(record.shape_family_id for record in records))
    for family in families
        family_records = [record for record in records if record.shape_family_id == family]
        per_size = Dict{String,Any}[]
        available_sets = Vector{Set{String}}()
        omitted = Dict{String,Any}[]
        for record in family_records
            classes = _normalize_fusion_classes(record)
            push!(per_size, Dict{String,Any}(
                "size_id" => record.size_id,
                "fusion_ring_isomorphism_classes" => classes,
            ))
            if isempty(classes)
                reason = _identifier(
                    _record_value(
                        record.source,
                        :fusion_omission_reason,
                        "fusion evidence unavailable",
                    ),
                    "fusion_omission_reason",
                )
                push!(omitted, Dict{String,Any}(
                    "size_id" => record.size_id,
                    "reason" => reason,
                ))
            else
                push!(available_sets, Set(classes))
            end
        end
        common = if isempty(available_sets)
            String[]
        else
            sort!(collect(reduce(intersect, available_sets)))
        end
        status = if length(family_records) < 2 || length(available_sets) < 2
            "INSUFFICIENT_DATA"
        elseif isempty(common)
            "INCONSISTENT"
        elseif !isempty(omitted)
            "AMBIGUOUS"
        elseif length(common) == 1 && all(classes -> classes == Set(common), available_sets)
            "STABLE"
        else
            "AMBIGUOUS"
        end
        push!(result, Dict{String,Any}(
            "shape_family_id" => family,
            "per_size_classes" => per_size,
            "common_canonical_classes" => common,
            "omitted_sizes" => omitted,
            "status" => status,
        ))
    end
    return result
end

function _per_size_record(record)
    s_entries = _normalize_s_entries(record)
    t_candidates = _normalize_t_candidates(record)
    fusion_classes = _normalize_fusion_classes(record)
    role_counts = Dict{String,Int}()
    for entry in s_entries
        role_counts[entry.matrix_role] = get(role_counts, entry.matrix_role, 0) + 1
    end
    return Dict{String,Any}(
        "size_id" => record.size_id,
        "shape_family_id" => record.shape_family_id,
        "size_metric_value" => record.size_metric_value,
        "N_sites" => record.N_sites,
        "s_status" => isempty(s_entries) ? "INSUFFICIENT_DATA" :
                      any(>(1), values(role_counts)) ? "AMBIGUOUS" : "AVAILABLE",
        "s_matrix_roles" => [entry.matrix_role for entry in s_entries],
        "s_record_ids" => [entry.record_id for entry in s_entries],
        "t_status" => isempty(t_candidates) ? "INSUFFICIENT_DATA" :
                      length(t_candidates) == 1 ? "AVAILABLE" : "AMBIGUOUS",
        "t_candidate_ids" => [candidate.candidate_id for candidate in t_candidates],
        "t_candidate_records" => [Dict{String,Any}(
            "candidate_id" => candidate.candidate_id,
            "shared_anyon_permutation" => copy(candidate.anyon_permutation),
            "comparison_mode" => candidate.comparison_mode,
            "alignment_contract" => candidate.alignment_contract,
            "alignment_receipt_id" => candidate.alignment_receipt_id,
        ) for candidate in t_candidates],
        "fusion_status" => isempty(fusion_classes) ? "INSUFFICIENT_DATA" :
                           length(fusion_classes) == 1 ? "AVAILABLE" : "AMBIGUOUS",
        "fusion_ring_isomorphism_classes" => fusion_classes,
    )
end

function _series_limitations(records, s_comparisons, t_result, fusion_comparisons)
    limitations = String[]
    length(records) < 2 && push!(limitations, "cross-size comparison requires at least two sizes")
    length(unique(record.shape_family_id for record in records)) > 1 && push!(
        limitations,
        "shape families are compared separately",
    )
    isempty(s_comparisons) && push!(limitations, "no compatible cross-size S comparison is available")
    isempty(t_result.comparisons) && push!(limitations, "no compatible cross-size T comparison is available")
    !isempty(t_result.unresolved_pairs) && push!(
        limitations,
        "one or more cross-size T pairs are unresolved or lack candidate data",
    )
    all(record -> record["status"] == "INSUFFICIENT_DATA", fusion_comparisons) && push!(
        limitations,
        "fusion comparison requires class evidence at two or more compatible sizes",
    )
    append!(limitations, [
        "T comparison never uses independent row or column phases",
        "matrix entries are not extrapolated to the thermodynamic limit",
        "fusion data are compared only by canonical ring isomorphism class",
    ])
    return sort!(unique(limitations))
end

function _series_outcome(records, s_comparisons, t_result, fusion_comparisons)
    length(records) < 2 && return "INSUFFICIENT_DATA"
    any(record -> record["status"] == "INCONSISTENT", fusion_comparisons) &&
        return "INCONSISTENT"
    t_result.outcome == "UNRESOLVED" && return "UNRESOLVED"
    any(record -> record["status"] == "AMBIGUOUS", fusion_comparisons) &&
        return "AMBIGUOUS"
    t_result.outcome == "AMBIGUOUS" && return "AMBIGUOUS"
    !isempty(t_result.unresolved_pairs) && return "INSUFFICIENT_DATA"
    !isempty(s_comparisons) && return "STABLE"
    t_result.outcome == "STABLE" && return "STABLE"
    any(record -> record["status"] == "STABLE", fusion_comparisons) && return "STABLE"
    return "INSUFFICIENT_DATA"
end

"""Assemble deterministic Modular S, T, and fusion size-dependence data."""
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
    ordered = _normalize_size_records(records)
    s_comparisons = _compare_s_sizes(ordered)
    t_result = compare_modular_t_sizes(records; tie_tolerance = t_tie_tolerance)
    fusion_comparisons = _compare_fusion_sizes(ordered)
    per_size = [_per_size_record(record) for record in ordered]
    limitations = _series_limitations(
        ordered, s_comparisons, t_result, fusion_comparisons,
    )
    data = Dict{String,Any}(
        "per_size_records" => per_size,
        "s_comparisons" => s_comparisons,
        "t_comparisons" => t_result.comparisons,
        "t_unresolved_pairs" => t_result.unresolved_pairs,
        "t_tie_tolerance" => t_result.tie_tolerance,
        "fusion_comparisons" => fusion_comparisons,
        "size_metric" => metric,
        "shape_family_handling" => handling,
        "outcome" => _series_outcome(
            ordered, s_comparisons, t_result, fusion_comparisons,
        ),
        "limitations" => limitations,
    )
    _validate_finite_tree(data, "Modular series data")
    return data
end

function _string_dict(value)
    value isa AbstractDict || throw(ArgumentError("envelope metadata objects must be dictionaries"))
    return Dict{String,Any}(String(key) => child for (key, child) in pairs(value))
end

function _validate_typed_evidence_parents(data, parents)
    parent_types = String[String(parent["artifact_type"]) for parent in parents]
    allowed = Set([
        "ground-space-series-v1", "modular-s-v1", "modular-s-v2", "modular-t-v1",
        "validation-report-v1",
    ])
    all(parent_type -> parent_type in allowed, parent_types) || throw(ArgumentError(
        "modular series has an unrelated direct parent type",
    ))
    records = data["per_size_records"]
    has_s_evidence = any(record ->
        !isempty(record["s_record_ids"]) ||
        !isempty(record["fusion_ring_isomorphism_classes"]),
        records,
    )
    has_t_evidence = any(record -> !isempty(record["t_candidate_ids"]), records)
    has_s_parents = any(parent_type ->
        parent_type in ("modular-s-v1", "modular-s-v2"), parent_types,
    )
    has_t_parents = "modular-t-v1" in parent_types
    has_s_evidence == has_s_parents || throw(ArgumentError(
        "modular series S/fusion evidence does not match its typed S parents",
    ))
    has_t_evidence == has_t_parents || throw(ArgumentError(
        "modular series T evidence does not match its typed T parents",
    ))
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
    occursin(r"^[0-9a-f]{64}$", snapshot) ||
        throw(ArgumentError("model_snapshot_sha256 must be a lowercase SHA-256 digest"))
    source_hash = bytes2hex(sha256(read(@__FILE__)))
    method = _identifier(
        _record_value(metadata, :method, "common"), "metadata.method",
    )
    method in ("common", "ed", "dmrg") ||
        throw(ArgumentError("metadata.method must be common, ed, or dmrg"))
    parents = collect(parent_artifacts)
    parent_ids = String[String(parent["artifact_id"]) for parent in parents]
    length(parent_ids) == length(unique(parent_ids)) || throw(ArgumentError(
        "parent_artifacts must have unique artifact IDs",
    ))
    numerical_controls = collect(_record_value(metadata, :numerical_controls, Any[]))
    control_names = String[
        String(control["name"]) for control in numerical_controls
        if control isa AbstractDict && haskey(control, "name")
    ]
    length(control_names) == length(unique(control_names)) || throw(ArgumentError(
        "numerical_controls must have unique names",
    ))
    payloads = collect(_record_value(metadata, :payloads, Any[]))
    payload_roles = String[String(payload["role"]) for payload in payloads]
    length(payload_roles) == length(unique(payload_roles)) || throw(ArgumentError(
        "payloads must have unique roles",
    ))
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

end # module
