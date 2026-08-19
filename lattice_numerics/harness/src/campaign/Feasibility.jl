module Feasibility

export ResourceBudget, FeasibilityCandidate, fixed_particle_dimension,
       resource_estimate, evaluate_feasibility, select_feasible_candidates

"""Conservative operational limits read from a sanitized resource probe."""
struct ResourceBudget
    available_memory_bytes::BigInt
    maximum_sector_dimension::Union{Nothing,BigInt}
    maximum_state_storage_bytes::Union{Nothing,BigInt}
    maximum_work_units::Union{Nothing,BigInt}
    probe_id::String

    function ResourceBudget(
        available_memory_bytes::Integer;
        maximum_sector_dimension = nothing,
        maximum_state_storage_bytes = nothing,
        maximum_work_units = nothing,
        probe_id::AbstractString,
    )
        available_memory_bytes >= 0 || throw(ArgumentError("available memory must be nonnegative"))
        isempty(probe_id) && throw(ArgumentError("probe_id must be nonempty"))
        limits = (maximum_sector_dimension, maximum_state_storage_bytes, maximum_work_units)
        all(limit -> limit === nothing || limit >= 0, limits) ||
            throw(ArgumentError("resource limits must be nonnegative when present"))
        new(
            BigInt(available_memory_bytes),
            maximum_sector_dimension === nothing ? nothing : BigInt(maximum_sector_dimension),
            maximum_state_storage_bytes === nothing ? nothing : BigInt(maximum_state_storage_bytes),
            maximum_work_units === nothing ? nothing : BigInt(maximum_work_units),
            String(probe_id),
        )
    end
end

"""One exact-basis candidate plus the controls required to replay its byte estimates."""
struct FeasibilityCandidate
    size_id::String
    lattice_size::Tuple{Int,Int}
    particle_count::Int
    shape_family::String
    commensurability_class::String
    shortest_noncontractible_cycle::Float64
    full_hilbert_dimension::BigInt
    largest_sector_dimension::BigInt
    sector_bound_verified::Bool
    bytes_per_amplitude::Int
    krylov_vector_count::Int
    stored_state_count::Int
    krylov_iteration_limit::Int
    fixed_overhead_bytes::BigInt
    boundary_valid::Bool
    physical_parameters_valid::Bool
    charge_integral::Bool
    hermitian_validated::Bool
    implementation_available::Bool
    resource_probe_available::Bool

    function FeasibilityCandidate(
        size_id::AbstractString,
        lattice_size::Tuple{<:Integer,<:Integer};
        particle_count::Integer,
        shape_family::AbstractString,
        commensurability_class::AbstractString,
        shortest_noncontractible_cycle::Real,
        full_hilbert_dimension::Integer,
        largest_sector_dimension::Integer,
        sector_bound_verified::Bool = true,
        bytes_per_amplitude::Integer = 16,
        krylov_vector_count::Integer,
        stored_state_count::Integer,
        krylov_iteration_limit::Integer,
        fixed_overhead_bytes::Integer = 0,
        boundary_valid::Bool = true,
        physical_parameters_valid::Bool = true,
        charge_integral::Bool = true,
        hermitian_validated::Bool = true,
        implementation_available::Bool = true,
        resource_probe_available::Bool = true,
    )
        isempty(size_id) && throw(ArgumentError("size_id must be nonempty"))
        all(>(0), lattice_size) || throw(ArgumentError("lattice dimensions must be positive"))
        particle_count >= 0 || throw(ArgumentError("particle_count must be nonnegative"))
        isempty(shape_family) && throw(ArgumentError("shape_family must be nonempty"))
        isempty(commensurability_class) && throw(ArgumentError("commensurability_class must be nonempty"))
        isfinite(shortest_noncontractible_cycle) && shortest_noncontractible_cycle > 0 ||
            throw(ArgumentError("shortest_noncontractible_cycle must be finite and positive"))
        full_hilbert_dimension >= 1 || throw(ArgumentError("full_hilbert_dimension must be positive"))
        1 <= largest_sector_dimension <= full_hilbert_dimension ||
            throw(ArgumentError("largest_sector_dimension must lie within the full Hilbert dimension"))
        bytes_per_amplitude >= 1 || throw(ArgumentError("bytes_per_amplitude must be positive"))
        krylov_vector_count >= 1 || throw(ArgumentError("krylov_vector_count must be positive"))
        stored_state_count >= 0 || throw(ArgumentError("stored_state_count must be nonnegative"))
        krylov_iteration_limit >= 1 || throw(ArgumentError("krylov_iteration_limit must be positive"))
        fixed_overhead_bytes >= 0 || throw(ArgumentError("fixed_overhead_bytes must be nonnegative"))
        new(
            String(size_id),
            (Int(lattice_size[1]), Int(lattice_size[2])),
            Int(particle_count),
            String(shape_family),
            String(commensurability_class),
            Float64(shortest_noncontractible_cycle),
            BigInt(full_hilbert_dimension),
            BigInt(largest_sector_dimension),
            sector_bound_verified,
            Int(bytes_per_amplitude),
            Int(krylov_vector_count),
            Int(stored_state_count),
            Int(krylov_iteration_limit),
            BigInt(fixed_overhead_bytes),
            boundary_valid,
            physical_parameters_valid,
            charge_integral,
            hermitian_validated,
            implementation_available,
            resource_probe_available,
        )
    end
end

"""Exact fixed-particle basis dimension for fermion/hard-core or boson orbitals."""
function fixed_particle_dimension(
    orbital_count::Integer,
    particle_count::Integer;
    statistics::Symbol = :fermion,
)
    orbital_count >= 1 || throw(ArgumentError("orbital_count must be positive"))
    particle_count >= 0 || throw(ArgumentError("particle_count must be nonnegative"))
    if statistics in (:fermion, :hard_core_boson)
        particle_count <= orbital_count || return BigInt(0)
        return binomial(BigInt(orbital_count), particle_count)
    elseif statistics == :boson
        return binomial(BigInt(orbital_count) + particle_count - 1, particle_count)
    end
    throw(ArgumentError("unsupported particle statistics: $statistics"))
end

"""Replay conservative vector, Krylov, state-storage, total-memory, and work estimates."""
function resource_estimate(candidate::FeasibilityCandidate)
    scalar_bytes = BigInt(candidate.bytes_per_amplitude)
    dimension = candidate.largest_sector_dimension
    vector_bytes = dimension * scalar_bytes
    krylov_bytes = dimension * candidate.krylov_vector_count * scalar_bytes
    state_storage_bytes = dimension * candidate.stored_state_count * scalar_bytes
    total_memory_bytes = vector_bytes + krylov_bytes + state_storage_bytes + candidate.fixed_overhead_bytes
    work_units = dimension * candidate.krylov_iteration_limit
    return (
        size_id = candidate.size_id,
        full_hilbert_dimension = candidate.full_hilbert_dimension,
        largest_sector_dimension = dimension,
        sector_bound = candidate.sector_bound_verified ? :verified : :conservative_upper_bound,
        vector_bytes = vector_bytes,
        krylov_bytes = krylov_bytes,
        state_storage_bytes = state_storage_bytes,
        fixed_overhead_bytes = candidate.fixed_overhead_bytes,
        total_memory_bytes = total_memory_bytes,
        work_units = work_units,
        formulas = (
            vector_bytes = "largest_sector_dimension * bytes_per_amplitude",
            krylov_bytes = "largest_sector_dimension * krylov_vector_count * bytes_per_amplitude",
            state_storage_bytes = "largest_sector_dimension * stored_state_count * bytes_per_amplitude",
            work_units = "largest_sector_dimension * krylov_iteration_limit",
        ),
    )
end

function _check(check_id, category, passed, observed, limit, detail)
    return (
        check_id = check_id,
        category = category,
        status = passed ? :pass : :fail,
        observed = observed,
        limit = limit,
        detail = detail,
    )
end

"""Evaluate one candidate without turning an operational stop into a physical verdict."""
function evaluate_feasibility(candidate::FeasibilityCandidate, budget::ResourceBudget)
    estimate = resource_estimate(candidate)
    checks = NamedTuple[
        _check(:boundary, :physical_scope, candidate.boundary_valid, candidate.boundary_valid, true,
               "boundary conditions validated"),
        _check(:physical_parameters, :physical_scope, candidate.physical_parameters_valid,
               candidate.physical_parameters_valid, true, "physical parameters validated"),
        _check(:charge_integrality, :physical_scope, candidate.charge_integral,
               candidate.charge_integral, true, "charge/filling is integral"),
        _check(:hermiticity, :physical_scope, candidate.hermitian_validated,
               candidate.hermitian_validated, true, "Hamiltonian Hermiticity validated"),
        _check(:implementation, :operational_stop, candidate.implementation_available,
               candidate.implementation_available, true, "implementation dependency available"),
        _check(:resource_probe, :operational_stop, candidate.resource_probe_available,
               candidate.resource_probe_available, true, "sanitized resource probe available"),
        _check(:memory, :operational_stop, estimate.total_memory_bytes <= budget.available_memory_bytes,
               estimate.total_memory_bytes, budget.available_memory_bytes, "conservative total-memory estimate"),
    ]
    if budget.maximum_sector_dimension !== nothing
        push!(checks, _check(
            :sector_dimension, :operational_stop,
            estimate.largest_sector_dimension <= budget.maximum_sector_dimension,
            estimate.largest_sector_dimension, budget.maximum_sector_dimension,
            "largest-sector dimension limit",
        ))
    end
    if budget.maximum_state_storage_bytes !== nothing
        push!(checks, _check(
            :state_storage, :operational_stop,
            estimate.state_storage_bytes <= budget.maximum_state_storage_bytes,
            estimate.state_storage_bytes, budget.maximum_state_storage_bytes,
            "stored eigenvector byte limit",
        ))
    end
    if budget.maximum_work_units !== nothing
        push!(checks, _check(
            :work_units, :search_control,
            estimate.work_units <= budget.maximum_work_units,
            estimate.work_units, budget.maximum_work_units,
            "declared Krylov work-unit limit",
        ))
    end
    push!(checks, (
        check_id = :sector_bound_provenance,
        category = :exact_transform,
        status = candidate.sector_bound_verified ? :pass : :conservative_bound,
        observed = estimate.largest_sector_dimension,
        limit = estimate.full_hilbert_dimension,
        detail = candidate.sector_bound_verified ? "sector bound independently verified" :
                 "unverified symmetry was not assumed; full conservative bound retained",
    ))

    physical_checks = filter(check -> check.category == :physical_scope, checks)
    operational_checks = filter(check -> check.category in (:operational_stop, :search_control), checks)
    status = if !all(check -> check.status == :pass, physical_checks)
        :UNRESOLVED
    elseif !candidate.implementation_available
        :DEPENDENCY_MISSING
    elseif !candidate.resource_probe_available || !all(check -> check.status == :pass, operational_checks)
        :RESOURCE_UNAVAILABLE
    else
        :FEASIBLE
    end
    return (
        size_id = candidate.size_id,
        candidate = candidate,
        probe_id = budget.probe_id,
        estimate = estimate,
        checks = checks,
        status = status,
        feasible = status == :FEASIBLE,
        physical_conclusion = :not_applicable,
    )
end

function _selection_key(record, ordering)
    candidate = record.candidate
    estimate = record.estimate
    family = (candidate.shape_family, candidate.commensurability_class)
    if ordering == :largest_cycle_first
        return (family..., -candidate.shortest_noncontractible_cycle,
                estimate.total_memory_bytes, candidate.size_id)
    elseif ordering == :smallest_resource_first
        return (family..., estimate.total_memory_bytes,
                -candidate.shortest_noncontractible_cycle, candidate.size_id)
    end
    throw(ArgumentError("unsupported feasibility selection ordering: $ordering"))
end

"""Select feasible sizes deterministically and retain every exclusion/capacity decision."""
function select_feasible_candidates(
    candidates::AbstractVector{FeasibilityCandidate},
    budget::ResourceBudget;
    minimum_selected::Integer = 1,
    maximum_selected::Integer = typemax(Int),
    maximum_per_family::Integer = typemax(Int),
    accepted_shape_families = String[],
    accepted_commensurability_classes = String[],
    ordering::Symbol = :largest_cycle_first,
)
    0 <= minimum_selected <= maximum_selected || throw(ArgumentError("selection count bounds are inconsistent"))
    maximum_per_family >= 1 || throw(ArgumentError("maximum_per_family must be positive"))
    ids = [candidate.size_id for candidate in candidates]
    length(ids) == length(unique(ids)) || throw(ArgumentError("feasibility candidate identifiers must be unique"))
    shapes = sort!(unique!(String.(collect(accepted_shape_families))))
    classes = sort!(unique!(String.(collect(accepted_commensurability_classes))))
    evaluated = [evaluate_feasibility(candidate, budget) for candidate in candidates]
    sort!(evaluated; by = record -> _selection_key(record, ordering))

    selected = NamedTuple[]
    decisions = NamedTuple[]
    family_counts = Dict{Tuple{String,String},Int}()
    family_ranks = Dict{Tuple{String,String},Int}()
    for record in evaluated
        candidate = record.candidate
        reasons = Symbol[]
        record.feasible || push!(reasons, Symbol(lowercase(string(record.status))))
        isempty(shapes) || candidate.shape_family in shapes || push!(reasons, :shape_family_rejected)
        isempty(classes) || candidate.commensurability_class in classes ||
            push!(reasons, :commensurability_class_rejected)
        family = (candidate.shape_family, candidate.commensurability_class)
        family_ranks[family] = get(family_ranks, family, 0) + 1
        family_rank = family_ranks[family]
        if isempty(reasons) && get(family_counts, family, 0) >= maximum_per_family
            push!(reasons, :family_selection_capacity)
        end
        if isempty(reasons) && length(selected) >= maximum_selected
            push!(reasons, :global_selection_capacity)
        end
        accepted = isempty(reasons)
        if accepted
            push!(selected, record)
            family_counts[family] = get(family_counts, family, 0) + 1
        end
        push!(decisions, (
            size_id = candidate.size_id,
            shape_family = candidate.shape_family,
            commensurability_class = candidate.commensurability_class,
            shortest_noncontractible_cycle = candidate.shortest_noncontractible_cycle,
            family_rank = family_rank,
            selection_rank = accepted ? length(selected) : nothing,
            feasibility_status = record.status,
            accepted = accepted,
            reasons = reasons,
        ))
    end
    return (
        probe_id = budget.probe_id,
        ordering = ordering,
        ranking_metric = :shortest_noncontractible_cycle_within_shape_and_commensurability_family,
        evaluated = evaluated,
        selected = selected,
        selected_size_ids = [record.size_id for record in selected],
        decisions = decisions,
        minimum_selected = Int(minimum_selected),
        maximum_selected = Int(maximum_selected),
        satisfied = length(selected) >= minimum_selected,
    )
end

end # module
