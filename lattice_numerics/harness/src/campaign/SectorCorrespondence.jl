module SectorCorrespondence

using LinearAlgebra

export ALLOWED_TRANSFORMATIONS, SectorTransform, SectorFingerprint, apply_transform,
       replay_correspondence, select_correspondence

const ALLOWED_TRANSFORMATIONS = (
    :reciprocal_basis,
    :point_group,
    :boundary_convention,
    :affine_momentum_shift,
    :commensurability_map,
)

struct SectorTransform
    kind::Symbol
    matrix::Matrix{Int}
    shift::Vector{Int}
    modulus::Vector{Int}
    derivation::String
    reviewed::Bool

    function SectorTransform(
        kind::Symbol,
        matrix::AbstractMatrix{<:Integer};
        shift = zeros(Int, size(matrix, 1)),
        modulus,
        derivation::AbstractString = "",
        reviewed::Bool = false,
    )
        kind in ALLOWED_TRANSFORMATIONS || throw(ArgumentError("transformation kind is not allowlisted: $kind"))
        size(matrix, 1) == size(matrix, 2) || throw(DimensionMismatch("transformation matrix must be square"))
        d = size(matrix, 1)
        length(shift) == d || throw(DimensionMismatch("shift dimension does not match matrix"))
        length(modulus) == d || throw(DimensionMismatch("modulus dimension does not match matrix"))
        all(>(0), modulus) || throw(ArgumentError("all momentum moduli must be positive"))
        integer_det = round(Int, det(Float64.(matrix)))
        abs(integer_det) == 1 || throw(ArgumentError("transformation matrix must be unimodular"))
        kind == :affine_momentum_shift && isempty(derivation) &&
            throw(ArgumentError("an affine momentum shift requires a derivation receipt"))
        kind == :commensurability_map && !reviewed &&
            throw(ArgumentError("a commensurability map must be reviewed"))
        new(kind, Int.(matrix), Int.(shift), Int.(modulus), String(derivation), reviewed)
    end
end

struct SectorFingerprint
    sector_id::String
    momentum::Vector{Int}
    measured::Vector{Float64}

    function SectorFingerprint(sector_id::AbstractString, momentum, measured)
        isempty(sector_id) && throw(ArgumentError("sector_id must be nonempty"))
        values = Float64.(measured)
        all(isfinite, values) || throw(ArgumentError("measured fingerprints must be finite"))
        new(String(sector_id), Int.(momentum), values)
    end
end

function apply_transform(transform::SectorTransform, momentum::AbstractVector{<:Integer})
    length(momentum) == size(transform.matrix, 2) || throw(DimensionMismatch("momentum dimension mismatch"))
    return mod.(transform.matrix * Int.(momentum) .+ transform.shift, transform.modulus)
end

_transform_key(t::SectorTransform) =
    (string(t.kind), join(vec(t.matrix), ","), join(t.shift, ","), join(t.modulus, ","), t.derivation, t.reviewed)

function _lexicographically_less(left::Vector{Int}, right::Vector{Int})
    isempty(right) && return true
    for index in eachindex(left)
        left[index] < right[index] && return true
        left[index] > right[index] && return false
    end
    return false
end

function _minimum_residual_assignment(source_group, target_group)
    n = length(source_group)
    n <= 10 || throw(ArgumentError("exact fingerprint assignment is limited to multiplicity 10"))
    residuals = [norm(source_group[row].source.measured - target_group[column].measured)
                 for row in 1:n, column in 1:n]
    used = falses(n)
    current = Int[]
    best = Int[]
    best_score = Inf
    function search(row::Int, score::Float64)
        if row > n
            if score < best_score - 32eps(Float64) ||
               (abs(score - best_score) <= 32eps(Float64) && _lexicographically_less(current, best))
                best_score = score
                best = copy(current)
            end
            return
        end
        for column in 1:n
            used[column] && continue
            used[column] = true
            push!(current, column)
            search(row + 1, score + residuals[row, column])
            pop!(current)
            used[column] = false
        end
    end
    search(1, 0.0)
    return (permutation = best, residuals = residuals, total_residual = best_score)
end

"""Replay an allowlisted transform and match only exactly transformed momenta."""
function replay_correspondence(
    source::AbstractVector{SectorFingerprint},
    target::AbstractVector{SectorFingerprint},
    transform::SectorTransform,
)
    isempty(source) && throw(ArgumentError("source fingerprints must be nonempty"))
    length(unique(x.sector_id for x in source)) == length(source) ||
        throw(ArgumentError("source sector identifiers must be unique"))
    length(unique(x.sector_id for x in target)) == length(target) ||
        throw(ArgumentError("target sector identifiers must be unique"))
    ordered_source = sort!(collect(source); by = x -> x.sector_id)
    ordered_target = sort!(collect(target); by = x -> x.sector_id)
    all(record -> length(record.momentum) == size(transform.matrix, 1), vcat(ordered_source, ordered_target)) ||
        throw(DimensionMismatch("sector momentum dimension does not match transformation"))
    fingerprint_dimensions = unique(length(record.measured) for record in vcat(ordered_source, ordered_target))
    length(fingerprint_dimensions) == 1 || throw(DimensionMismatch("measured fingerprint dimensions differ"))

    transformed_source = [(
        source = src,
        transformed_momentum = apply_transform(transform, src.momentum),
    ) for src in ordered_source]
    momentum_key(momentum) = join(momentum, ",")
    source_groups = Dict{String,Vector{NamedTuple}}()
    target_groups = Dict{String,Vector{SectorFingerprint}}()
    for record in transformed_source
        push!(get!(source_groups, momentum_key(record.transformed_momentum), NamedTuple[]), record)
    end
    for record in ordered_target
        push!(get!(target_groups, momentum_key(record.momentum), SectorFingerprint[]), record)
    end

    mappings = NamedTuple[]
    unresolved = NamedTuple[]
    group_keys = sort!(unique!(vcat(collect(keys(source_groups)), collect(keys(target_groups)))))
    for key in group_keys
        source_group = sort!(get(source_groups, key, NamedTuple[]); by = record -> record.source.sector_id)
        target_group = sort!(get(target_groups, key, SectorFingerprint[]); by = record -> record.sector_id)
        if length(source_group) != length(target_group)
            for record in source_group
                push!(unresolved, (
                    source_id = record.source.sector_id,
                    transformed_momentum = record.transformed_momentum,
                    reason = isempty(target_group) ? :no_target : :momentum_multiplicity_mismatch,
                    candidate_ids = [candidate.sector_id for candidate in target_group],
                ))
            end
            isempty(source_group) && push!(unresolved, (
                source_id = nothing,
                transformed_momentum = copy(first(target_group).momentum),
                reason = :unmatched_target,
                candidate_ids = [candidate.sector_id for candidate in target_group],
            ))
            continue
        end
        isempty(source_group) && continue
        assignment = _minimum_residual_assignment(source_group, target_group)
        for row in eachindex(source_group)
            src = source_group[row].source
            transformed = source_group[row].transformed_momentum
            dst = target_group[assignment.permutation[row]]
            push!(mappings, (
                source_id = src.sector_id,
                target_id = dst.sector_id,
                source_momentum = copy(src.momentum),
                transformed_momentum = transformed,
                target_momentum = copy(dst.momentum),
                residual = norm(src.measured - dst.measured),
            ))
        end
    end
    sort!(mappings; by = mapping -> mapping.source_id)
    sort!(unresolved; by = record -> (string(record.source_id), string(record.reason)))
    residuals = [mapping.residual for mapping in mappings]
    complete = isempty(unresolved) && length(mappings) == length(source) == length(target)
    return (
        transformation = (
            kind = transform.kind,
            matrix = copy(transform.matrix),
            shift = copy(transform.shift),
            modulus = copy(transform.modulus),
            derivation = transform.derivation,
            reviewed = transform.reviewed,
        ),
        mappings = mappings,
        unresolved = unresolved,
        complete = complete,
        maximum_residual = isempty(residuals) ? nothing : maximum(residuals),
        rms_residual = isempty(residuals) ? nothing : sqrt(sum(abs2, residuals) / length(residuals)),
    )
end

"""Select the complete replay with the smallest measured residual, with a stable tie-break."""
function select_correspondence(source, target, transforms::AbstractVector{SectorTransform})
    isempty(transforms) && throw(ArgumentError("at least one replayable transformation is required"))
    attempts = [(transform = transform, result = replay_correspondence(source, target, transform))
                for transform in transforms]
    complete = [attempt for attempt in attempts if attempt.result.complete]
    isempty(complete) && return (selected = nothing, attempts = [attempt.result for attempt in attempts], status = :unresolved)
    sort!(complete; by = attempt -> (attempt.result.maximum_residual, _transform_key(attempt.transform)))
    return (
        selected = first(complete).result,
        attempts = [attempt.result for attempt in attempts],
        status = :resolved,
    )
end

end # module
