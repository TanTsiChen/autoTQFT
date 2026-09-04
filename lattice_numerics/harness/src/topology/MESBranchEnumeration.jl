module MESBranchEnumeration

using LinearAlgebra

export MESCandidate, enumerate_mes_bases, pair_cross_cut_branches

struct MESCandidate
    candidate_id::String
    cluster_id::String
    cut_id::String
    objective::Float64
    state::Vector{ComplexF64}
    input_norm::Float64
    normalization_residual::Float64
    converged::Union{Nothing,Bool}
    reproducible::Union{Nothing,Bool}
    reproduction_error::Union{Nothing,Float64}

    function MESCandidate(
        candidate_id::AbstractString,
        cluster_id::AbstractString,
        cut_id::AbstractString,
        objective::Real,
        state::AbstractVector,
        ;
        converged::Union{Nothing,Bool} = nothing,
        reproducible::Union{Nothing,Bool} = nothing,
        reproduction_error::Union{Nothing,Real} = nothing,
    )
        isempty(candidate_id) && throw(ArgumentError("candidate_id must be nonempty"))
        isempty(cluster_id) && throw(ArgumentError("cluster_id must be nonempty"))
        isempty(cut_id) && throw(ArgumentError("cut_id must be nonempty"))
        isfinite(objective) || throw(ArgumentError("objective must be finite"))
        vector = ComplexF64.(state)
        isempty(vector) && throw(ArgumentError("candidate state must be nonempty"))
        all(isfinite, real.(vector)) && all(isfinite, imag.(vector)) ||
            throw(ArgumentError("candidate state must be finite"))
        vector_norm = norm(vector)
        vector_norm > 0 || throw(ArgumentError("candidate state must be nonzero"))
        reproduction_error === nothing ||
            (isfinite(reproduction_error) && reproduction_error >= 0) ||
            throw(ArgumentError("reproduction_error must be finite and nonnegative when supplied"))
        normalized = vector / vector_norm
        new(
            String(candidate_id),
            String(cluster_id),
            String(cut_id),
            Float64(objective),
            normalized,
            Float64(vector_norm),
            abs(norm(normalized) - 1),
            converged,
            reproducible,
            reproduction_error === nothing ? nothing : Float64(reproduction_error),
        )
    end
end

function _combinations(count::Int, choose::Int)
    output = Vector{Vector{Int}}()
    current = Int[]
    function recurse(start::Int)
        if length(current) == choose
            push!(output, copy(current))
            return
        end
        remaining = choose - length(current)
        last_start = count - remaining + 1
        for index in start:last_start
            push!(current, index)
            recurse(index + 1)
            pop!(current)
        end
    end
    choose <= count && recurse(1)
    return output
end

"""Enumerate every full-rank, one-minimum-per-cluster MES basis for one cut."""
function enumerate_mes_bases(
    candidates::AbstractVector{MESCandidate};
    ground_dimension::Integer,
    rank_tolerance::Real = 1e-10,
    normalization_tolerance::Real = 1e-10,
    orthogonality_tolerance::Real = 1e-8,
    phase_duplicate_tolerance::Real = 1e-10,
    maximum_reproduction_error::Union{Nothing,Real} = nothing,
    allow_unverified_legacy::Bool = false,
    ground_space_artifact_id::Union{Nothing,AbstractString} = nothing,
)
    ground_dimension >= 1 || throw(ArgumentError("ground_dimension must be positive"))
    rank_tolerance > 0 || throw(ArgumentError("rank_tolerance must be positive"))
    normalization_tolerance >= 0 || throw(ArgumentError("normalization_tolerance must be nonnegative"))
    orthogonality_tolerance >= 0 || throw(ArgumentError("orthogonality_tolerance must be nonnegative"))
    0 <= phase_duplicate_tolerance < 1 ||
        throw(ArgumentError("phase_duplicate_tolerance must lie in [0, 1)"))
    maximum_reproduction_error === nothing ||
        (isfinite(maximum_reproduction_error) && maximum_reproduction_error >= 0) ||
        throw(ArgumentError("maximum_reproduction_error must be finite and nonnegative"))
    isempty(candidates) && throw(ArgumentError("at least one MES candidate is required"))
    ids = [candidate.candidate_id for candidate in candidates]
    length(ids) == length(unique(ids)) || throw(ArgumentError("MES candidate identifiers must be unique"))
    cuts = unique(candidate.cut_id for candidate in candidates)
    length(cuts) == 1 || throw(ArgumentError("basis enumeration must be performed one cut at a time"))
    ambient_dimensions = unique(length(candidate.state) for candidate in candidates)
    length(ambient_dimensions) == 1 || throw(DimensionMismatch("candidate state dimensions differ"))
    ordered = sort!(collect(candidates); by = candidate -> candidate.candidate_id)
    combinations = _combinations(length(ordered), Int(ground_dimension))
    branches = NamedTuple[]
    rejected = NamedTuple[]
    combination_receipts = NamedTuple[]
    for indices in combinations
        members = ordered[indices]
        member_ids = [member.candidate_id for member in members]
        cluster_ids = [member.cluster_id for member in members]
        reasons = Symbol[]
        if length(unique(cluster_ids)) != ground_dimension
            push!(reasons, :repeated_minimum_cluster)
        end
        all(member -> member.normalization_residual <= normalization_tolerance, members) ||
            push!(reasons, :normalization_failed)
        convergence_evidence_present = all(member -> member.converged !== nothing, members)
        reproducibility_evidence_present = all(member -> member.reproducible !== nothing, members)
        convergence_evidence_present || allow_unverified_legacy ||
            push!(reasons, :convergence_evidence_missing)
        reproducibility_evidence_present || allow_unverified_legacy ||
            push!(reasons, :reproducibility_evidence_missing)
        all(member -> member.converged !== false, members) || push!(reasons, :candidate_not_converged)
        all(member -> member.reproducible !== false, members) || push!(reasons, :candidate_not_reproducible)
        reproduction_errors = [member.reproduction_error for member in members]
        maximum_reproduction_error !== nothing || allow_unverified_legacy ||
            push!(reasons, :reproduction_error_policy_missing)
        if maximum_reproduction_error !== nothing || !allow_unverified_legacy
            all(error -> error !== nothing, reproduction_errors) ||
                push!(reasons, :reproduction_error_missing)
        end
        if maximum_reproduction_error !== nothing
            all(error -> error === nothing || error <= maximum_reproduction_error, reproduction_errors) ||
                push!(reasons, :reproduction_error_exceeded)
        end
        basis = hcat((member.state for member in members)...)
        singular_values = collect(svdvals(basis))
        full_column_rank = length(singular_values) == ground_dimension &&
            minimum(singular_values) > rank_tolerance
        if !full_column_rank
            push!(reasons, :rank_deficient)
        end
        gram = adjoint(basis) * basis
        identity_q = Matrix{ComplexF64}(I, Int(ground_dimension), Int(ground_dimension))
        orthogonality_residual = norm(gram - identity_q)
        maximum_offdiagonal_overlap = ground_dimension == 1 ? 0.0 :
            maximum(abs(gram[left, right]) for left in 1:ground_dimension for right in 1:ground_dimension if left != right)
        orthogonality_residual <= orthogonality_tolerance || push!(reasons, :non_orthogonal)
        phase_duplicate_pairs = NamedTuple[]
        for left in 1:(length(members) - 1), right in (left + 1):length(members)
            overlap_magnitude = abs(dot(members[left].state, members[right].state))
            if 1 - overlap_magnitude <= phase_duplicate_tolerance
                push!(phase_duplicate_pairs, (
                    left_candidate_id = members[left].candidate_id,
                    right_candidate_id = members[right].candidate_id,
                    overlap_magnitude = overlap_magnitude,
                ))
            end
        end
        isempty(phase_duplicate_pairs) || push!(reasons, :phase_duplicate)
        checks = (
            normalization_residuals = [member.normalization_residual for member in members],
            input_norms = [member.input_norm for member in members],
            convergence_evidence_present = convergence_evidence_present,
            reproducibility_evidence_present = reproducibility_evidence_present,
            all_converged = all(member -> member.converged === true, members),
            all_reproducible = all(member -> member.reproducible === true, members),
            reproduction_errors = reproduction_errors,
            reproduction_error_policy_present = maximum_reproduction_error !== nothing,
            singular_values = singular_values,
            minimum_singular_value = minimum(singular_values),
            independent = full_column_rank,
            orthogonality_residual = orthogonality_residual,
            maximum_offdiagonal_overlap = maximum_offdiagonal_overlap,
            phase_duplicate_pairs = phase_duplicate_pairs,
            no_phase_duplicates = isempty(phase_duplicate_pairs),
        )
        accepted = isempty(reasons)
        legacy_evidence_used = allow_unverified_legacy &&
            (!convergence_evidence_present || !reproducibility_evidence_present ||
             maximum_reproduction_error === nothing || any(error -> error === nothing, reproduction_errors))
        push!(combination_receipts, (
            candidate_ids = member_ids,
            accepted = accepted,
            scientifically_verified = accepted && !legacy_evidence_used,
            legacy_evidence_used = legacy_evidence_used,
            reasons = unique(reasons),
            checks = checks,
        ))
        if !accepted
            push!(rejected, (
                candidate_ids = member_ids,
                reason = first(reasons),
                reasons = unique(reasons),
                minimum_singular_value = minimum(singular_values),
                orthogonality_residual = orthogonality_residual,
                phase_duplicate_pairs = phase_duplicate_pairs,
            ))
            continue
        end
        branch_id = "mes-branch-" * lpad(string(length(branches) + 1), 4, '0')
        branch_record = (
            branch_id = branch_id,
            cut_id = only(cuts),
            candidate_ids = member_ids,
            cluster_ids = cluster_ids,
            objectives = [member.objective for member in members],
            basis = basis,
            singular_values = singular_values,
            minimum_singular_value = minimum(singular_values),
            condition_number = maximum(singular_values) / minimum(singular_values),
            independent = true,
            normalization_residual = maximum(member.normalization_residual for member in members),
            orthogonality_residual = orthogonality_residual,
            maximum_offdiagonal_overlap = maximum_offdiagonal_overlap,
            all_converged = checks.all_converged,
            all_reproducible = checks.all_reproducible,
            no_phase_duplicates = true,
            scientifically_verified = !legacy_evidence_used,
            legacy_evidence_used = legacy_evidence_used,
            validation_receipt = checks,
        )
        ground_space_artifact_id === nothing || (branch_record = merge(branch_record,
            (ground_space_artifact_id = String(ground_space_artifact_id),)))
        push!(branches,branch_record)
    end
    return (
        cut_id = only(cuts),
        ground_dimension = Int(ground_dimension),
        candidate_count = length(ordered),
        candidate_combination_count = length(combinations),
        branches = branches,
        rejected = rejected,
        complete_branch_count = length(branches),
        enumeration_receipt = (
            blind = true,
            target_used = false,
            allow_unverified_legacy = allow_unverified_legacy,
            ordered_candidate_ids = [candidate.candidate_id for candidate in ordered],
            thresholds = (
                normalization_tolerance = Float64(normalization_tolerance),
                rank_tolerance = Float64(rank_tolerance),
                orthogonality_tolerance = Float64(orthogonality_tolerance),
                phase_duplicate_tolerance = Float64(phase_duplicate_tolerance),
                maximum_reproduction_error = maximum_reproduction_error === nothing ? nothing :
                    Float64(maximum_reproduction_error),
            ),
            combination_receipts = combination_receipts,
        ),
    )
end

"""Pair every cross-cut branch and emit one raw overlap child for each blind-valid pair."""
function pair_cross_cut_branches(
    left_branches::AbstractVector,
    right_branches::AbstractVector;
    minimum_overlap_singular_value::Real = 1e-10,
    allow_unverified_legacy::Bool = false,
)
    isfinite(minimum_overlap_singular_value) && minimum_overlap_singular_value >= 0 ||
        throw(ArgumentError("minimum overlap singular value must be finite and nonnegative"))
    ordered_left = sort!(collect(left_branches); by = branch -> branch.branch_id)
    ordered_right = sort!(collect(right_branches); by = branch -> branch.branch_id)
    pairs = NamedTuple[]
    raw_children = NamedTuple[]
    for left in ordered_left, right in ordered_right
        left.cut_id != right.cut_id || throw(ArgumentError("cross-cut pairing requires distinct cut identifiers"))
        reasons = Symbol[]
        left_ground = hasproperty(left,:ground_space_artifact_id) ? left.ground_space_artifact_id : nothing
        right_ground = hasproperty(right,:ground_space_artifact_id) ? right.ground_space_artifact_id : nothing
        if left_ground !== nothing || right_ground !== nothing
            left_ground == right_ground ||
                throw(ArgumentError("cross-cut MES bases must use the same candidate ground space"))
        end
        left_verified = hasproperty(left, :scientifically_verified) && left.scientifically_verified
        right_verified = hasproperty(right, :scientifically_verified) && right.scientifically_verified
        left_verified || allow_unverified_legacy || push!(reasons, :left_branch_not_scientifically_verified)
        right_verified || allow_unverified_legacy || push!(reasons, :right_branch_not_scientifically_verified)
        legacy_evidence_used = allow_unverified_legacy && (!left_verified || !right_verified)
        size(left.basis, 1) == size(right.basis, 1) || push!(reasons, :ambient_dimension_mismatch)
        size(left.basis, 2) == size(right.basis, 2) || push!(reasons, :ground_dimension_mismatch)
        raw_overlap = isempty(reasons) ? adjoint(left.basis) * right.basis : nothing
        singular_values = raw_overlap === nothing ? Float64[] : collect(svdvals(raw_overlap))
        isempty(singular_values) || minimum(singular_values) >= minimum_overlap_singular_value ||
            push!(reasons, :singular_cross_cut_overlap)
        valid = isempty(reasons)
        pair_id = "mes-pair-" * lpad(string(length(pairs) + 1), 4, '0')
        record = (
            pair_id = pair_id,
            left_branch_id = left.branch_id,
            right_branch_id = right.branch_id,
            left_cut_id = left.cut_id,
            right_cut_id = right.cut_id,
            blind_valid = valid,
            scientifically_verified = valid && !legacy_evidence_used,
            legacy_evidence_used = legacy_evidence_used,
            reasons = reasons,
            singular_values = singular_values,
            minimum_singular_value = isempty(singular_values) ? nothing : minimum(singular_values),
            raw_overlap = raw_overlap,
        )
        push!(pairs, record)
        if valid
            child = (
                modular_child_id = "raw-modular-" * lpad(string(length(raw_children) + 1), 4, '0'),
                parent_pair_id = pair_id,
                left_branch_id = left.branch_id,
                right_branch_id = right.branch_id,
                raw_overlap = copy(raw_overlap),
                scientifically_verified = !legacy_evidence_used,
                legacy_evidence_used = legacy_evidence_used,
            )
            left_ground === nothing || (child=merge(child,(ground_space_artifact_id=left_ground,)))
            push!(raw_children,child)
        end
    end
    return (
        pairs = pairs,
        valid_pairs = [pair for pair in pairs if pair.blind_valid],
        raw_modular_children = raw_children,
        pairing_receipt = (
            blind = true,
            target_used = false,
            allow_unverified_legacy = allow_unverified_legacy,
            pair_count = length(pairs),
            valid_pair_count = count(pair -> pair.blind_valid, pairs),
        ),
    )
end

end # module
