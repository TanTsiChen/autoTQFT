module SizeRoles

export SCIENTIFIC_SIZE_ROLES, SizeCandidate, RoleRequirement, assign_size_roles, role_set

const SCIENTIFIC_SIZE_ROLES = (
    :smoke,
    :spectrum,
    :modular,
    :competing_order,
    :twist,
    :tee,
)

struct SizeCandidate
    size_id::String
    lattice_size::Tuple{Int,Int}
    particles::Int
    shape_family::String
    capabilities::Vector{Symbol}
    cost::Float64
    complete::Bool
    model_is_interacting::Union{Nothing,Bool}
    ground_group_vectors_validated::Union{Nothing,Bool}
    ground_group_dimension::Union{Nothing,Int}
    ground_group_residual::Union{Nothing,Float64}
    stored_vectors::Union{Nothing,Bool}
    cuts_validated::Union{Nothing,Bool}
    complete_ground_space_basis::Union{Nothing,Bool}
    parent_residuals_adequate::Union{Nothing,Bool}
    route_compatible_geometry::Union{Nothing,Bool}
    u1_charge_applicable::Union{Nothing,Bool}
    low_energy_subspace_validated::Union{Nothing,Bool}
    subspace_memory_required_bytes::Union{Nothing,Int}
    subspace_memory_available_bytes::Union{Nothing,Int}

    function SizeCandidate(
        size_id::AbstractString,
        lattice_size::Tuple{<:Integer,<:Integer};
        particles::Integer,
        shape_family::AbstractString,
        capabilities,
        cost::Real,
        complete::Bool = true,
        model_is_interacting::Union{Nothing,Bool} = nothing,
        ground_group_vectors_validated::Union{Nothing,Bool} = nothing,
        ground_group_dimension::Union{Nothing,Integer} = nothing,
        ground_group_residual::Union{Nothing,Real} = nothing,
        stored_vectors::Union{Nothing,Bool} = nothing,
        cuts_validated::Union{Nothing,Bool} = nothing,
        complete_ground_space_basis::Union{Nothing,Bool} = nothing,
        parent_residuals_adequate::Union{Nothing,Bool} = nothing,
        route_compatible_geometry::Union{Nothing,Bool} = nothing,
        u1_charge_applicable::Union{Nothing,Bool} = nothing,
        low_energy_subspace_validated::Union{Nothing,Bool} = nothing,
        subspace_memory_required_bytes::Union{Nothing,Integer} = nothing,
        subspace_memory_available_bytes::Union{Nothing,Integer} = nothing,
    )
        isempty(size_id) && throw(ArgumentError("size_id must be nonempty"))
        all(>(0), lattice_size) || throw(ArgumentError("lattice dimensions must be positive"))
        particles > 0 || throw(ArgumentError("particles must be positive"))
        isfinite(cost) && cost >= 0 || throw(ArgumentError("cost must be finite and nonnegative"))
        ground_group_dimension === nothing || ground_group_dimension > 0 ||
            throw(ArgumentError("ground_group_dimension must be positive when supplied"))
        ground_group_residual === nothing ||
            (isfinite(ground_group_residual) && ground_group_residual >= 0) ||
            throw(ArgumentError("ground_group_residual must be finite and nonnegative when supplied"))
        subspace_memory_required_bytes === nothing || subspace_memory_required_bytes >= 0 ||
            throw(ArgumentError("subspace_memory_required_bytes must be nonnegative when supplied"))
        subspace_memory_available_bytes === nothing || subspace_memory_available_bytes >= 0 ||
            throw(ArgumentError("subspace_memory_available_bytes must be nonnegative when supplied"))
        capability_list = sort!(unique!(Symbol.(collect(capabilities))); by = string)
        new(
            String(size_id),
            (Int(lattice_size[1]), Int(lattice_size[2])),
            Int(particles),
            String(shape_family),
            capability_list,
            Float64(cost),
            complete,
            model_is_interacting,
            ground_group_vectors_validated,
            ground_group_dimension === nothing ? nothing : Int(ground_group_dimension),
            ground_group_residual === nothing ? nothing : Float64(ground_group_residual),
            stored_vectors,
            cuts_validated,
            complete_ground_space_basis,
            parent_residuals_adequate,
            route_compatible_geometry,
            u1_charge_applicable,
            low_energy_subspace_validated,
            subspace_memory_required_bytes === nothing ? nothing : Int(subspace_memory_required_bytes),
            subspace_memory_available_bytes === nothing ? nothing : Int(subspace_memory_available_bytes),
        )
    end
end

struct RoleRequirement
    role::Symbol
    minimum_count::Int
    maximum_count::Int
    required_capabilities::Vector{Symbol}
    accepted_shape_families::Vector{String}
    enforce_structural_prerequisites::Bool
    allow_unverified_legacy::Bool
    minimum_ground_group_dimension::Int
    maximum_ground_group_residual::Union{Nothing,Float64}

    function RoleRequirement(
        role::Symbol;
        minimum_count::Integer,
        maximum_count::Integer = typemax(Int),
        required_capabilities = Symbol[],
        accepted_shape_families = String[],
        enforce_structural_prerequisites::Bool = true,
        allow_unverified_legacy::Bool = false,
        minimum_ground_group_dimension::Integer = 2,
        maximum_ground_group_residual::Union{Nothing,Real} = nothing,
    )
        role in SCIENTIFIC_SIZE_ROLES || throw(ArgumentError("unsupported scientific size role: $role"))
        0 <= minimum_count <= maximum_count || throw(ArgumentError("role count bounds are inconsistent"))
        minimum_ground_group_dimension > 0 ||
            throw(ArgumentError("minimum_ground_group_dimension must be positive"))
        maximum_ground_group_residual === nothing ||
            (isfinite(maximum_ground_group_residual) && maximum_ground_group_residual >= 0) ||
            throw(ArgumentError("maximum_ground_group_residual must be finite and nonnegative"))
        !enforce_structural_prerequisites && !allow_unverified_legacy &&
            throw(ArgumentError("disabling structural prerequisites requires allow_unverified_legacy=true"))
        new(
            role,
            Int(minimum_count),
            Int(maximum_count),
            sort!(unique!(Symbol.(collect(required_capabilities))); by = string),
            sort!(unique!(String.(collect(accepted_shape_families)))),
            enforce_structural_prerequisites,
            allow_unverified_legacy,
            Int(minimum_ground_group_dimension),
            maximum_ground_group_residual === nothing ? nothing : Float64(maximum_ground_group_residual),
        )
    end
end

_candidate_key(candidate::SizeCandidate) = (
    candidate.cost,
    candidate.lattice_size[1] * candidate.lattice_size[2],
    candidate.lattice_size[1],
    candidate.lattice_size[2],
    candidate.size_id,
)

function _check!(checks, reasons, prerequisite, satisfied, observed, required, reason)
    push!(checks, (
        prerequisite = prerequisite,
        satisfied = satisfied,
        observed = observed,
        required = required,
    ))
    satisfied || push!(reasons, reason)
end

function _structural_checks(candidate::SizeCandidate, requirement::RoleRequirement)
    checks = NamedTuple[]
    reasons = Symbol[]
    role = requirement.role
    if role == :competing_order
        interacting_known = candidate.model_is_interacting !== nothing
        _check!(
            checks, reasons, :interaction_model_status, interacting_known,
            candidate.model_is_interacting, :declared_boolean, :interaction_status_unknown,
        )
        particle_ok = interacting_known &&
            (!candidate.model_is_interacting || candidate.particles >= 2)
        _check!(
            checks, reasons, :interacting_particle_count, particle_ok,
            candidate.particles, candidate.model_is_interacting === true ? 2 : 1,
            :interacting_particle_count_inadequate,
        )
        _check!(
            checks, reasons, :ground_group_vectors_validated,
            candidate.ground_group_vectors_validated === true,
            candidate.ground_group_vectors_validated, true, :ground_group_vectors_not_validated,
        )
        dimension_ok = candidate.ground_group_dimension !== nothing &&
            candidate.ground_group_dimension >= requirement.minimum_ground_group_dimension
        _check!(
            checks, reasons, :ground_group_dimension, dimension_ok,
            candidate.ground_group_dimension, requirement.minimum_ground_group_dimension,
            :ground_group_dimension_inadequate,
        )
        residual_policy_present = requirement.maximum_ground_group_residual !== nothing
        _check!(
            checks, reasons, :ground_group_residual_policy, residual_policy_present,
            requirement.maximum_ground_group_residual, :finite_nonnegative_threshold,
            :missing_ground_group_residual_policy,
        )
        residual_ok = residual_policy_present && candidate.ground_group_residual !== nothing &&
            candidate.ground_group_residual <= requirement.maximum_ground_group_residual
        _check!(
            checks, reasons, :ground_group_residual, residual_ok,
            candidate.ground_group_residual, requirement.maximum_ground_group_residual,
            :ground_group_residual_inadequate,
        )
    elseif role == :modular
        for (prerequisite, observed, reason) in (
            (:stored_vectors, candidate.stored_vectors, :stored_vectors_missing),
            (:validated_cuts, candidate.cuts_validated, :cuts_not_validated),
            (:complete_ground_space_basis, candidate.complete_ground_space_basis,
             :ground_space_basis_incomplete),
            (:adequate_parent_residuals, candidate.parent_residuals_adequate,
             :parent_residuals_inadequate),
            (:route_compatible_geometry, candidate.route_compatible_geometry,
             :route_incompatible_geometry),
        )
            _check!(checks, reasons, prerequisite, observed === true, observed, true, reason)
        end
    elseif role == :twist
        _check!(
            checks, reasons, :applicable_u1_charge, candidate.u1_charge_applicable === true,
            candidate.u1_charge_applicable, true, :u1_charge_not_applicable,
        )
        _check!(
            checks, reasons, :validated_low_energy_subspace,
            candidate.low_energy_subspace_validated === true,
            candidate.low_energy_subspace_validated, true, :low_energy_subspace_not_validated,
        )
        memory_known = candidate.subspace_memory_required_bytes !== nothing &&
            candidate.subspace_memory_available_bytes !== nothing
        _check!(
            checks, reasons, :subspace_memory_evidence, memory_known,
            (
                required_bytes = candidate.subspace_memory_required_bytes,
                available_bytes = candidate.subspace_memory_available_bytes,
            ),
            :both_required_and_available_bytes,
            :subspace_memory_evidence_missing,
        )
        memory_ok = memory_known &&
            candidate.subspace_memory_available_bytes >= candidate.subspace_memory_required_bytes
        _check!(
            checks, reasons, :subspace_memory_capacity, memory_ok,
            candidate.subspace_memory_available_bytes,
            candidate.subspace_memory_required_bytes,
            :subspace_memory_inadequate,
        )
    end
    return (checks = checks, reasons = unique(reasons))
end

function _reasons(candidate::SizeCandidate, requirement::RoleRequirement)
    reasons = Symbol[]
    candidate.complete || push!(reasons, :incomplete)
    all(capability -> capability in candidate.capabilities, requirement.required_capabilities) ||
        push!(reasons, :missing_capability)
    isempty(requirement.accepted_shape_families) ||
        candidate.shape_family in requirement.accepted_shape_families ||
        push!(reasons, :shape_family_rejected)
    structural_role = requirement.role in (:competing_order, :modular, :twist)
    legacy_mode = structural_role && !requirement.enforce_structural_prerequisites
    structural = if structural_role && requirement.enforce_structural_prerequisites
        _structural_checks(candidate, requirement)
    else
        (checks = NamedTuple[], reasons = Symbol[])
    end
    append!(reasons, structural.reasons)
    return (
        reasons = unique(reasons),
        structural_checks = structural.checks,
        structural_validation_mode = legacy_mode ? :legacy_unverified :
            (structural_role ? :fail_closed : :not_required),
        scientifically_verified = !legacy_mode,
    )
end

"""Assign explicit role sets with fail-closed, role-specific structural evidence receipts."""
function assign_size_roles(
    candidates::AbstractVector{SizeCandidate},
    requirements::AbstractVector{RoleRequirement},
)
    ids = [candidate.size_id for candidate in candidates]
    length(ids) == length(unique(ids)) || throw(ArgumentError("size candidate identifiers must be unique"))
    roles = [requirement.role for requirement in requirements]
    length(roles) == length(unique(roles)) || throw(ArgumentError("each role may have only one requirement"))
    ordered_candidates = sort!(collect(candidates); by = _candidate_key)
    role_order(role) = something(findfirst(==(role), SCIENTIFIC_SIZE_ROLES), typemax(Int))
    ordered_requirements = sort!(collect(requirements); by = requirement -> role_order(requirement.role))
    assignments = NamedTuple[]
    for requirement in ordered_requirements
        decisions = NamedTuple[]
        eligible = SizeCandidate[]
        for candidate in ordered_candidates
            decision = _reasons(candidate, requirement)
            isempty(decision.reasons) && push!(eligible, candidate)
            push!(decisions, (
                size_id = candidate.size_id,
                eligible = isempty(decision.reasons),
                reasons = decision.reasons,
                structural_checks = decision.structural_checks,
                structural_validation_mode = decision.structural_validation_mode,
                scientifically_verified = decision.scientifically_verified,
            ))
        end
        selected = eligible[1:min(length(eligible), requirement.maximum_count)]
        selected_ids = Set(candidate.size_id for candidate in selected)
        decisions = [decision.eligible && !(decision.size_id in selected_ids) ?
            merge(decision, (reasons = [:selection_capacity],)) : decision
            for decision in decisions]
        structural_role = requirement.role in (:competing_order, :modular, :twist)
        legacy_mode = structural_role && !requirement.enforce_structural_prerequisites
        count_satisfied = length(selected) >= requirement.minimum_count
        push!(assignments, (
            role = requirement.role,
            selected = selected,
            selected_ids = [candidate.size_id for candidate in selected],
            minimum_count = requirement.minimum_count,
            maximum_count = requirement.maximum_count,
            required_capabilities = copy(requirement.required_capabilities),
            accepted_shape_families = copy(requirement.accepted_shape_families),
            enforce_structural_prerequisites = requirement.enforce_structural_prerequisites,
            structural_validation_mode = legacy_mode ? :legacy_unverified :
                (structural_role ? :fail_closed : :not_required),
            selection_count_satisfied = count_satisfied,
            scientifically_verified = !legacy_mode,
            satisfied = count_satisfied && !legacy_mode,
            decisions = decisions,
            selection_receipt = (
                role = requirement.role,
                ordered_candidate_ids = [candidate.size_id for candidate in ordered_candidates],
                selected_ids = [candidate.size_id for candidate in selected],
                structural_validation_mode = legacy_mode ? :legacy_unverified :
                    (structural_role ? :fail_closed : :not_required),
                unverified_legacy_selection = legacy_mode,
            ),
        ))
    end
    return (
        assignments = assignments,
        all_requirements_satisfied = all(assignment.satisfied for assignment in assignments),
    )
end

function role_set(result, role::Symbol)
    matches = [assignment for assignment in result.assignments if assignment.role == role]
    isempty(matches) && return SizeCandidate[]
    return copy(only(matches).selected)
end

end # module
