module Feasibility

using TOML
using LinearAlgebra

export ResourceBudget, FeasibilityCandidate, fixed_particle_dimension,
       resource_estimate, evaluate_feasibility, select_feasible_candidates,
       CapabilityRequest, SymmetryVerification, verify_commuting_symmetry,
       SmokeMeasurement, plan_execution, write_workflow_plan!

"""Termwise symmetry evidence bound to the current normalized Hamiltonian."""
struct SymmetryVerification
    symmetry_id::String
    hamiltonian_identity::String
    term_residuals::Vector{Float64}
    residual_tolerance::Float64
    term_permutation::Vector{Int}
    function SymmetryVerification(id, identity, residuals, tolerance;
        term_permutation = collect(eachindex(residuals)))
        isempty(id) && throw(ArgumentError("symmetry identity is required"))
        isempty(identity) && throw(ArgumentError("Hamiltonian identity is required"))
        isempty(residuals) && throw(ArgumentError("every Hamiltonian term must be checked"))
        all(x -> isfinite(x) && x >= 0, residuals) || throw(ArgumentError("invalid term residuals"))
        isfinite(tolerance) && tolerance >= 0 || throw(ArgumentError("invalid symmetry tolerance"))
        sort(collect(term_permutation)) == collect(eachindex(residuals)) ||
            throw(ArgumentError("symmetry term mapping must be a complete bijection"))
        new(String(id), String(identity), Float64.(residuals), Float64(tolerance), Int.(term_permutation))
    end
end

"""Verify a unitary's complete permutation of coefficient-inclusive Hamiltonian terms.

The default identity permutation checks individually commuting terms. Translations
and other spatial symmetries may permute terms; a verified bijection preserves their
complete sum without requiring each local term to commute individually.
"""
function verify_commuting_symmetry(id, identity, terms, unitary;
    residual_tolerance, term_permutation = collect(eachindex(terms)))
    isempty(terms) && throw(ArgumentError("Hamiltonian terms must be supplied"))
    size(unitary, 1) == size(unitary, 2) || throw(ArgumentError("symmetry must be square"))
    isapprox(unitary' * unitary, I; atol = residual_tolerance, rtol = 0) ||
        throw(ArgumentError("symmetry must be unitary"))
    sort(collect(term_permutation)) == collect(eachindex(terms)) ||
        throw(ArgumentError("symmetry term mapping must be a complete bijection"))
    residuals = [norm(unitary * term * unitary' - terms[term_permutation[index]]) / max(norm(term), 1)
        for (index, term) in enumerate(terms)]
    return SymmetryVerification(id, identity, residuals, residual_tolerance; term_permutation)
end

"""Observable requirements and verified physical capabilities, independent of a model name."""
struct CapabilityRequest
    hamiltonian_identity::String
    hamiltonian_term_count::Int
    requested_observables::Vector{String}
    verified_physical_capabilities::Vector{String}
    verified_symmetries::Vector{SymmetryVerification}
    requires_common_basis_reconstruction::Bool
    allow_local_package_install::Bool
    requested_size_ids::Vector{String}
    function CapabilityRequest(;
        hamiltonian_identity,
        hamiltonian_term_count::Integer,
        requested_observables,
        verified_physical_capabilities = String[],
        verified_symmetries = SymmetryVerification[],
        requires_common_basis_reconstruction = any(observable -> String(observable) in
            ("eigenvectors_common_basis", "entanglement_entropy", "minimum_entanglement_states", "mes"),
            requested_observables),
        allow_local_package_install::Bool = false,
        requested_size_ids = String[],
    )
        isempty(hamiltonian_identity) && throw(ArgumentError("Hamiltonian identity is required"))
        hamiltonian_term_count >= 1 || throw(ArgumentError("Hamiltonian term count must be positive"))
        isempty(requested_observables) && throw(ArgumentError("requested observables must be explicit"))
        mandatory_reconstruction = any(observable -> String(observable) in
            ("eigenvectors_common_basis", "entanglement_entropy", "minimum_entanglement_states", "mes"),
            requested_observables)
        new(String(hamiltonian_identity), Int(hamiltonian_term_count), sort!(unique(String.(requested_observables))),
            sort!(unique(String.(verified_physical_capabilities))), collect(verified_symmetries),
            requires_common_basis_reconstruction || mandatory_reconstruction, allow_local_package_install,
            sort!(unique(String.(requested_size_ids))))
    end
end

"""Independent smoke evidence in the same implementation, representation, and environment."""
Base.@kwdef struct SmokeMeasurement
    candidate_id::String
    implementation_identity::String
    environment_id::String
    hamiltonian_identity::String
    size_id::String
    smallest_legal_size_verified::Bool
    independent_check_passed::Bool
    functional_test_passed::Bool
    elapsed_seconds::Float64
    peak_memory_bytes::BigInt
    estimated_memory_bytes::BigInt
    estimated_work_units::BigInt
end

"""Conservative operational limits read from a sanitized resource probe."""
struct ResourceBudget
    available_memory_bytes::BigInt
    maximum_sector_dimension::Union{Nothing,BigInt}
    maximum_state_storage_bytes::Union{Nothing,BigInt}
    maximum_work_units::Union{Nothing,BigInt}
    probe_id::String
    user_memory_limit_bytes::Union{Nothing,BigInt}
    maximum_time_seconds::Union{Nothing,Float64}
    safety_factor::Float64

    function ResourceBudget(
        available_memory_bytes::Integer;
        maximum_sector_dimension = nothing,
        maximum_state_storage_bytes = nothing,
        maximum_work_units = nothing,
        probe_id::AbstractString,
        user_memory_limit_bytes = nothing,
        maximum_time_seconds = nothing,
        safety_factor::Real = 1,
    )
        available_memory_bytes >= 0 || throw(ArgumentError("available memory must be nonnegative"))
        isempty(probe_id) && throw(ArgumentError("probe_id must be nonempty"))
        limits = (maximum_sector_dimension, maximum_state_storage_bytes, maximum_work_units)
        all(limit -> limit === nothing || limit >= 0, limits) ||
            throw(ArgumentError("resource limits must be nonnegative when present"))
        user_memory_limit_bytes === nothing || user_memory_limit_bytes >= 0 ||
            throw(ArgumentError("user memory limit must be nonnegative"))
        maximum_time_seconds === nothing || (isfinite(maximum_time_seconds) && maximum_time_seconds >= 0) ||
            throw(ArgumentError("time limit must be finite and nonnegative"))
        isfinite(safety_factor) && safety_factor >= 1 || throw(ArgumentError("safety factor must be at least one"))
        new(
            BigInt(available_memory_bytes),
            maximum_sector_dimension === nothing ? nothing : BigInt(maximum_sector_dimension),
            maximum_state_storage_bytes === nothing ? nothing : BigInt(maximum_state_storage_bytes),
            maximum_work_units === nothing ? nothing : BigInt(maximum_work_units),
            String(probe_id),
            user_memory_limit_bytes === nothing ? nothing : BigInt(user_memory_limit_bytes),
            maximum_time_seconds === nothing ? nothing : Float64(maximum_time_seconds),
            Float64(safety_factor),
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
    candidate_id::String
    method_family::String
    implementation_source::Symbol
    environment_id::String
    representation::String
    largest_working_dimension::BigInt
    verified_symmetries_used::Vector{String}
    required_physical_capabilities::Vector{String}
    supports_common_basis_reconstruction::Bool
    supports_requested_observables::Vector{String}
    memory_estimate::Union{Nothing,BigInt}
    work_estimate::Union{Nothing,BigInt}
    estimate_source::String
    implementation_identity::String
    common_basis_memory_estimate::Union{Nothing,BigInt}
    resource_strategy::Symbol
    estimate_derivation::String
    uses_krylov_basis::Bool
    executability_state::Symbol
    sector_decomposition_id::Union{Nothing,String}
    sector_decomposition_evidence::Union{Nothing,Dict{String,Any}}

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
        candidate_id::AbstractString = size_id,
        method_family::AbstractString = "matrix-free Lanczos",
        implementation_source::Symbol = :promoted,
        environment_id::AbstractString = "unspecified",
        representation::AbstractString = "finite_basis",
        largest_working_dimension::Integer = largest_sector_dimension,
        verified_symmetries_used = String[],
        required_physical_capabilities = String[],
        supports_common_basis_reconstruction::Bool = true,
        supports_requested_observables = String[],
        memory_estimate = nothing,
        work_estimate = nothing,
        estimate_source::AbstractString = "vector_storage_formula",
        implementation_identity::AbstractString = "",
        common_basis_memory_estimate = nothing,
        resource_strategy::Symbol = :direct,
        estimate_derivation::AbstractString = "",
        uses_krylov_basis::Bool = true,
        executability_state::Symbol = implementation_available ? :EXECUTABLE : :NEEDS_RUNTIME_ENVIRONMENT,
        sector_decomposition_id = nothing,
        sector_decomposition_evidence = nothing,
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
        all(!isempty, (candidate_id, method_family, environment_id, representation, estimate_source)) ||
            throw(ArgumentError("execution candidate metadata must be nonempty"))
        implementation_source in (:promoted, :external_package, :run_local_generated) ||
            throw(ArgumentError("unsupported implementation source"))
        executability_state in (:EXECUTABLE, :NEEDS_RUNTIME_ENVIRONMENT,
            :NEEDS_RUN_LOCAL_IMPLEMENTATION, :ESTIMATE_ONLY, :UNSUPPORTED) ||
            throw(ArgumentError("invalid executability state"))
        executability_state != :EXECUTABLE || implementation_available ||
            throw(ArgumentError("an executable candidate needs an available implementation"))
        sector_decomposition_id === nothing || (sector_decomposition_id isa AbstractString &&
            !isempty(sector_decomposition_id) && sector_bound_verified &&
            sector_decomposition_evidence isa AbstractDict) ||
            throw(ArgumentError("a decomposition identity requires verified bound evidence"))
        sector_decomposition_evidence === nothing || sector_decomposition_evidence isa AbstractDict ||
            throw(ArgumentError("decomposition evidence must be a dictionary"))
        resource_strategy in (:direct, :verified_symmetry_blocks, :matrix_free,
            :on_the_fly_transitions, :restarted_krylov, :sequential_sectors,
            :external_software, :equivalent_representation, :authorized_resource) ||
            throw(ArgumentError("unsupported resource strategy"))
        1 <= largest_working_dimension <= full_hilbert_dimension ||
            throw(ArgumentError("working dimension must lie within the full Hilbert dimension"))
        all(x -> x === nothing || x >= 0, (memory_estimate, work_estimate, common_basis_memory_estimate)) ||
            throw(ArgumentError("explicit resource estimates must be nonnegative"))
        (memory_estimate === nothing && work_estimate === nothing && common_basis_memory_estimate === nothing) ||
            estimate_source != "vector_storage_formula" ||
            throw(ArgumentError("explicit estimates require their own formula or derivation"))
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
            String(candidate_id), String(method_family), implementation_source,
            String(environment_id), String(representation), BigInt(largest_working_dimension),
            sort!(unique(String.(verified_symmetries_used))),
            sort!(unique(String.(required_physical_capabilities))), supports_common_basis_reconstruction,
            sort!(unique(String.(supports_requested_observables))),
            memory_estimate === nothing ? nothing : BigInt(memory_estimate),
            work_estimate === nothing ? nothing : BigInt(work_estimate), String(estimate_source),
            String(implementation_identity),
            common_basis_memory_estimate === nothing ? nothing : BigInt(common_basis_memory_estimate),
            resource_strategy,
            String(estimate_derivation),
            uses_krylov_basis,
            executability_state,
            sector_decomposition_id === nothing ? nothing : String(sector_decomposition_id),
            sector_decomposition_evidence === nothing ? nothing : deepcopy(Dict{String,Any}(sector_decomposition_evidence)),
        )
    end
end

function _memory_with_safety_factor(memory_bytes::Integer, safety_factor::Real)
    factor = Float64(safety_factor)
    isfinite(factor) && factor >= 1 || throw(ArgumentError("invalid safety factor"))
    ratio = Rational{BigInt}(factor)
    return cld(BigInt(memory_bytes) * numerator(ratio), denominator(ratio))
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

"""Replay resource estimates while preserving storage required by the declared representation.

The explicit `uses_krylov_basis` storage declaration defaults conservatively to `true`;
method display names never alter it. Candidates with this storage retain their working,
Krylov, and stored-state arrays. Other algorithms may explicitly declare no Krylov basis
and supply a derived estimate, while retaining their working vector and required states.
Explicit estimates below these
requirements are raised transparently: the returned record retains each original value,
the storage lower bound, and every correction. Measured smoke cannot lower that bound.
"""
function resource_estimate(candidate::FeasibilityCandidate; smoke = nothing, safety_factor::Real = 1,
    requires_common_basis_reconstruction::Bool = false)
    isfinite(safety_factor) && safety_factor >= 1 || throw(ArgumentError("invalid safety factor"))
    scalar_bytes = BigInt(candidate.bytes_per_amplitude)
    dimension = candidate.largest_working_dimension
    vector_bytes = dimension * scalar_bytes
    krylov_bytes = candidate.uses_krylov_basis ? dimension * candidate.krylov_vector_count * scalar_bytes : big(0)
    state_dimension = requires_common_basis_reconstruction ? candidate.full_hilbert_dimension : dimension
    state_storage_bytes = state_dimension * candidate.stored_state_count * scalar_bytes
    reconstruction_workspace_bytes = requires_common_basis_reconstruction ? state_dimension * scalar_bytes : big(0)
    required_state_memory = state_storage_bytes + reconstruction_workspace_bytes
    common_basis_memory = requires_common_basis_reconstruction ? max(
        something(candidate.common_basis_memory_estimate, required_state_memory), required_state_memory) : state_storage_bytes
    required_krylov_bytes = krylov_bytes
    storage_lower_bound = vector_bytes + required_krylov_bytes + common_basis_memory + candidate.fixed_overhead_bytes
    formula_memory = vector_bytes + krylov_bytes + common_basis_memory + candidate.fixed_overhead_bytes
    static_memory = max(something(candidate.memory_estimate, formula_memory), storage_lower_bound)
    common_basis_estimate_corrected = requires_common_basis_reconstruction &&
        candidate.common_basis_memory_estimate !== nothing && candidate.common_basis_memory_estimate < required_state_memory
    memory_estimate_corrected = candidate.memory_estimate !== nothing && candidate.memory_estimate < storage_lower_bound
    work_units = something(candidate.work_estimate, dimension * candidate.krylov_iteration_limit)
    total_memory_bytes = _memory_with_safety_factor(static_memory, safety_factor)
    elapsed_seconds = nothing
    if smoke !== nothing
        smoke.peak_memory_bytes > 0 && smoke.estimated_memory_bytes > 0 && smoke.estimated_work_units > 0 ||
            throw(ArgumentError("smoke memory and work measurements must be valid"))
        isfinite(smoke.elapsed_seconds) && smoke.elapsed_seconds >= 0 ||
            throw(ArgumentError("smoke elapsed time must be finite and nonnegative"))
        total_memory_bytes = ceil(BigInt, BigFloat(smoke.peak_memory_bytes) *
            max(BigFloat(1), BigFloat(static_memory) / smoke.estimated_memory_bytes) * safety_factor)
        elapsed_seconds = Float64(BigFloat(smoke.elapsed_seconds) *
            max(BigFloat(1), BigFloat(work_units) / smoke.estimated_work_units) * safety_factor)
    end
    calibrated_memory_bytes = total_memory_bytes
    total_memory_bytes = max(total_memory_bytes, _memory_with_safety_factor(storage_lower_bound, safety_factor))
    return (
        size_id = candidate.size_id,
        candidate_id = candidate.candidate_id,
        full_hilbert_dimension = candidate.full_hilbert_dimension,
        largest_sector_dimension = candidate.largest_sector_dimension,
        largest_working_dimension = dimension,
        uses_krylov_basis = candidate.uses_krylov_basis,
        sector_bound = candidate.sector_bound_verified ? :verified : :conservative_upper_bound,
        sector_decomposition_id = candidate.sector_decomposition_id,
        sector_decomposition_evidence = deepcopy(candidate.sector_decomposition_evidence),
        vector_bytes = vector_bytes,
        krylov_bytes = krylov_bytes,
        state_storage_bytes = state_storage_bytes,
        state_storage_dimension = state_dimension,
        reconstruction_workspace_bytes = reconstruction_workspace_bytes,
        common_basis_memory_estimate_bytes = common_basis_memory,
        required_state_and_reconstruction_bytes = required_state_memory,
        required_krylov_bytes = required_krylov_bytes,
        storage_lower_bound_bytes = storage_lower_bound,
        declared_memory_estimate_bytes = candidate.memory_estimate,
        declared_common_basis_memory_estimate_bytes = candidate.common_basis_memory_estimate,
        explicit_memory_estimate_corrected = memory_estimate_corrected,
        explicit_common_basis_estimate_corrected = common_basis_estimate_corrected,
        smoke_estimate_raised_to_storage_lower_bound = calibrated_memory_bytes < total_memory_bytes,
        pre_storage_bound_calibrated_memory_bytes = calibrated_memory_bytes,
        storage_correction_basis = "declared working dimension, required vector and state counts, reconstruction, and fixed overhead",
        fixed_overhead_bytes = candidate.fixed_overhead_bytes,
        total_memory_bytes = total_memory_bytes,
        static_memory_estimate_bytes = static_memory,
        observed_smoke_memory_bytes = smoke === nothing ? nothing : smoke.peak_memory_bytes,
        observed_smoke_seconds = smoke === nothing ? nothing : smoke.elapsed_seconds,
        estimated_time_seconds = elapsed_seconds,
        safety_factor = Float64(safety_factor),
        estimate_source = smoke === nothing ? candidate.estimate_source : "measured_smoke_scaled_by_declared_memory_and_work",
        static_estimate_source = candidate.estimate_source,
        estimate_derivation = candidate.estimate_derivation,
        work_units = work_units,
        formulas = (
            vector_bytes = "largest_working_dimension * bytes_per_amplitude",
            krylov_bytes = candidate.uses_krylov_basis ?
                "largest_working_dimension * krylov_vector_count * bytes_per_amplitude" : "0 (uses_krylov_basis = false)",
            state_storage_bytes = "state_storage_dimension * stored_state_count * bytes_per_amplitude",
            reconstruction_workspace_bytes = requires_common_basis_reconstruction ?
                "state_storage_dimension * bytes_per_amplitude" : "0 (common-basis reconstruction not requested)",
            required_state_and_reconstruction_bytes = "state_storage_bytes + reconstruction_workspace_bytes",
            storage_lower_bound_bytes = "vector_bytes + required_krylov_bytes + common_basis_memory_estimate_bytes + fixed_overhead_bytes",
            static_memory_estimate_bytes = candidate.memory_estimate === nothing ?
                "max(vector_bytes + krylov_bytes + common_basis_memory_estimate_bytes + fixed_overhead_bytes, storage_lower_bound_bytes)" :
                "max(declared_memory_estimate_bytes, storage_lower_bound_bytes)",
            work_units = candidate.work_estimate === nothing ? "largest_working_dimension * krylov_iteration_limit" :
                "work_estimate (see estimate_derivation and static_estimate_source)",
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
function evaluate_feasibility(candidate::FeasibilityCandidate, budget::ResourceBudget;
    request::Union{Nothing,CapabilityRequest} = nothing,
    smoke::Union{Nothing,SmokeMeasurement} = nothing,
    require_smoke::Bool = request !== nothing,
    environment_ready::Bool = candidate.implementation_available,
)
    smoke_valid = smoke !== nothing && smoke.candidate_id == candidate.candidate_id &&
        !isempty(candidate.implementation_identity) && smoke.implementation_identity == candidate.implementation_identity &&
        smoke.environment_id == candidate.environment_id &&
        (request === nothing || smoke.hamiltonian_identity == request.hamiltonian_identity) &&
        smoke.peak_memory_bytes > 0 && smoke.estimated_memory_bytes > 0 && smoke.estimated_work_units > 0 &&
        isfinite(smoke.elapsed_seconds) && smoke.elapsed_seconds >= 0
    estimate = resource_estimate(candidate; smoke = smoke_valid ? smoke : nothing,
        safety_factor = budget.safety_factor,
        requires_common_basis_reconstruction = request !== nothing && request.requires_common_basis_reconstruction)
    memory_limit = budget.user_memory_limit_bytes === nothing ? budget.available_memory_bytes :
        min(budget.available_memory_bytes, budget.user_memory_limit_bytes)
    checks = NamedTuple[
        _check(:executability, :capability,
               candidate.executability_state in (:EXECUTABLE, :NEEDS_RUNTIME_ENVIRONMENT),
               candidate.executability_state, "executable implementation or preparable runtime",
               "estimates and unimplemented methods cannot be selected; generate an implementation and independently smoke-test it first"),
        _check(:boundary, :physical_scope, candidate.boundary_valid, candidate.boundary_valid, true,
               "boundary conditions validated"),
        _check(:physical_parameters, :physical_scope, candidate.physical_parameters_valid,
               candidate.physical_parameters_valid, true, "physical parameters validated"),
        _check(:charge_integrality, :physical_scope, candidate.charge_integral,
               candidate.charge_integral, true, "charge/filling is integral"),
        _check(:hermiticity, :physical_scope, candidate.hermitian_validated,
               candidate.hermitian_validated, true, "Hamiltonian Hermiticity validated"),
    ]
    if request !== nothing
        vector_formula_applicable = candidate.uses_krylov_basis
        push!(checks, _check(:method_resource_estimate, :capability,
            vector_formula_applicable || (candidate.memory_estimate !== nothing && candidate.work_estimate !== nothing &&
                !isempty(strip(candidate.estimate_derivation))),
            (source = candidate.estimate_source, derivation = candidate.estimate_derivation,
                uses_krylov_basis = candidate.uses_krylov_basis),
            "method-specific memory and work estimates with an explicit derivation",
            "methods declaring no Krylov basis require derived estimates for their actual representation and algorithm"))
        push!(checks, _check(:implementation_identity, :capability, !isempty(candidate.implementation_identity),
            candidate.implementation_identity, "explicit implementation identity",
            "independent smoke must bind the implementation used for the target"))
        requested = request.requested_observables
        observable_support = all(in(candidate.supports_requested_observables), requested)
        push!(checks, _check(:observables, :capability, observable_support,
            candidate.supports_requested_observables, requested, "method produces every requested observable"))
        physical_support = all(in(request.verified_physical_capabilities), candidate.required_physical_capabilities)
        push!(checks, _check(:physical_capabilities, :capability, physical_support,
            request.verified_physical_capabilities, candidate.required_physical_capabilities,
            "required physical structure verified from the Hamiltonian"))
        symmetries_pass = all(candidate.verified_symmetries_used) do id
            any(request.verified_symmetries) do evidence
                evidence.symmetry_id == id && evidence.hamiltonian_identity == request.hamiltonian_identity &&
                    length(evidence.term_residuals) == request.hamiltonian_term_count &&
                    all(<=(evidence.residual_tolerance), evidence.term_residuals)
            end
        end
        push!(checks, _check(:symmetries, :capability, symmetries_pass,
            candidate.verified_symmetries_used, "termwise verified current Hamiltonian symmetries",
            "every used symmetry is bound to the current Hamiltonian and termwise checked"))
        push!(checks, _check(:sector_dimension_evidence, :capability,
            candidate.sector_bound_verified || candidate.largest_sector_dimension == candidate.full_hilbert_dimension,
            candidate.largest_sector_dimension, candidate.full_hilbert_dimension,
            "an unverified sector bound must retain the full dimension"))
        push!(checks, _check(:state_reconstruction, :capability,
            !request.requires_common_basis_reconstruction || candidate.supports_common_basis_reconstruction,
            candidate.supports_common_basis_reconstruction, request.requires_common_basis_reconstruction,
            "requested entanglement and state calculations require common-basis reconstruction"))
        for (observable, capability) in (("modular_t", "verified_mapping_class_action"),
                                        ("fusion_rules", "s_conventions_and_vacuum_candidates"))
            observable in requested || continue
            push!(checks, _check(Symbol(capability), :capability,
                capability in request.verified_physical_capabilities,
                request.verified_physical_capabilities, capability, "observable-specific physical convention requirement"))
        end
    end
    append!(checks, [
        _check(:implementation, :operational_stop, environment_ready,
               environment_ready, true, "implementation dependency available in the selected environment"),
        _check(:resource_probe, :operational_stop, candidate.resource_probe_available,
               candidate.resource_probe_available, true, "sanitized resource probe available"),
        _check(:memory, :operational_stop, estimate.total_memory_bytes <= memory_limit,
               estimate.total_memory_bytes, memory_limit, "memory estimate against current machine and explicit user limits"),
    ])
    if request !== nothing
        push!(checks, _check(:static_memory, :operational_stop,
            _memory_with_safety_factor(estimate.static_memory_estimate_bytes, budget.safety_factor) <= memory_limit,
            estimate.static_memory_estimate_bytes, memory_limit,
            "static memory admission precedes measured smoke calibration"))
    end
    if require_smoke
        smoke_pass = smoke_valid &&
            smoke.smallest_legal_size_verified && smoke.independent_check_passed && smoke.functional_test_passed
        push!(checks, _check(:independent_smoke, :validation, smoke_pass,
            smoke === nothing ? "not_run" : "recorded", "passed minimum legal independent smoke",
            "smoke must use the selected implementation and environment before production"))
    end
    if budget.maximum_time_seconds !== nothing && estimate.estimated_time_seconds !== nothing
        push!(checks, _check(:elapsed_time, :operational_stop,
            estimate.estimated_time_seconds <= budget.maximum_time_seconds,
            estimate.estimated_time_seconds, budget.maximum_time_seconds, "measured smoke time scaled to target work"))
    end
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
    capability_checks = filter(check -> check.category == :capability, checks)
    validation_checks = filter(check -> check.category == :validation, checks)
    operational_checks = filter(check -> check.category in (:operational_stop, :search_control), checks)
    status = if !all(check -> check.status == :pass, physical_checks)
        :UNRESOLVED
    elseif !all(check -> check.status == :pass, capability_checks)
        :UNSUPPORTED_CAPABILITY
    elseif !environment_ready
        request !== nothing && request.allow_local_package_install ? :PREPARING : :DEPENDENCY_MISSING
    elseif !candidate.resource_probe_available || !all(check -> check.status == :pass, operational_checks)
        :RESOURCE_UNAVAILABLE
    elseif !all(check -> check.status == :pass, validation_checks)
        smoke === nothing ? :SMOKE_REQUIRED : :OUTPUT_INVALID
    else
        :FEASIBLE
    end
    return (
        size_id = candidate.size_id,
        candidate_id = candidate.candidate_id,
        candidate = candidate,
        probe_id = budget.probe_id,
        machine_memory_limit_bytes = budget.available_memory_bytes,
        user_memory_limit_bytes = budget.user_memory_limit_bytes,
        estimate = estimate,
        smoke_measurement = smoke,
        executability_state = candidate.executability_state == :NEEDS_RUNTIME_ENVIRONMENT && environment_ready ?
            :EXECUTABLE : candidate.executability_state,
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
                estimate.total_memory_bytes, estimate.work_units, candidate.size_id, candidate.candidate_id)
    elseif ordering == :smallest_resource_first
        return (family..., estimate.total_memory_bytes,
                estimate.work_units, -candidate.shortest_noncontractible_cycle, candidate.size_id, candidate.candidate_id)
    end
    throw(ArgumentError("unsupported feasibility selection ordering: $ordering"))
end

_requested_production_size(candidate, request) = request === nothing ||
    isempty(request.requested_size_ids) || candidate.size_id in request.requested_size_ids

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
    request::Union{Nothing,CapabilityRequest} = nothing,
    smoke_measurements = Dict{String,SmokeMeasurement}(),
    prepared_environment_ids = String[],
    environment_readiness = Dict{String,Bool}(),
)
    0 <= minimum_selected <= maximum_selected || throw(ArgumentError("selection count bounds are inconsistent"))
    maximum_per_family >= 1 || throw(ArgumentError("maximum_per_family must be positive"))
    ids = [candidate.candidate_id for candidate in candidates]
    length(ids) == length(unique(ids)) || throw(ArgumentError("feasibility candidate identifiers must be unique"))
    shapes = sort!(unique!(String.(collect(accepted_shape_families))))
    classes = sort!(unique!(String.(collect(accepted_commensurability_classes))))
    for size_id in unique(candidate.size_id for candidate in candidates)
        alternatives = filter(candidate -> candidate.size_id == size_id, candidates)
        physical_key(candidate) = (candidate.lattice_size, candidate.particle_count, candidate.shape_family,
            candidate.commensurability_class, candidate.shortest_noncontractible_cycle,
            candidate.full_hilbert_dimension)
        all(candidate -> physical_key(candidate) == physical_key(first(alternatives)), alternatives) ||
            throw(ArgumentError("same-size method candidates must describe the same physical system"))
    end
    evaluated = [evaluate_feasibility(candidate, budget; request,
        smoke = get(smoke_measurements, candidate.candidate_id, nothing),
        environment_ready = get(environment_readiness, candidate.environment_id,
            candidate.implementation_available || candidate.environment_id in prepared_environment_ids),
    ) for candidate in candidates]
    sort!(evaluated; by = record -> _selection_key(record, ordering))

    selected = NamedTuple[]
    decisions = NamedTuple[]
    family_counts = Dict{Tuple{String,String},Int}()
    family_ranks = Dict{Tuple{String,String},Int}()
    for record in evaluated
        candidate = record.candidate
        reasons = Symbol[]
        if _requested_production_size(candidate, request)
            record.feasible || push!(reasons, Symbol(lowercase(string(record.status))))
        else
            push!(reasons, :outside_requested_sizes)
        end
        isempty(shapes) || candidate.shape_family in shapes || push!(reasons, :shape_family_rejected)
        isempty(classes) || candidate.commensurability_class in classes ||
            push!(reasons, :commensurability_class_rejected)
        family = (candidate.shape_family, candidate.commensurability_class)
        family_ranks[family] = get(family_ranks, family, 0) + 1
        family_rank = family_ranks[family]
        if isempty(reasons) && any(record -> record.size_id == candidate.size_id, selected)
            push!(reasons, :lower_resource_method_selected)
        end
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
            candidate_id = candidate.candidate_id,
            method_family = candidate.method_family,
            environment_id = candidate.environment_id,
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
        selected_candidate_ids = [record.candidate_id for record in selected],
        requested_size_ids = request === nothing ? String[] : request.requested_size_ids,
        unevaluated_requested_size_ids = request === nothing ? String[] :
            setdiff(request.requested_size_ids, unique(candidate.size_id for candidate in candidates)),
        satisfied = length(selected) >= minimum_selected && (request === nothing ||
            all(id -> any(record -> record.size_id == id, selected), request.requested_size_ids)),
    )
end

"""Keep portable resolution evidence without persisting callback paths, logs, or commands."""
function _environment_preparation_record(raw, candidate::FeasibilityCandidate)
    raw isa AbstractDict || throw(ArgumentError("environment preparation must return a structured dictionary"))
    record = Dict{String,Any}()
    for key in ("environment_id", "status", "import_test", "functional_test")
        value = get(raw, key, nothing)
        value isa AbstractString || throw(ArgumentError("environment preparation is missing a typed required field"))
        record[key] = String(value)
    end
    record["environment_id"] == candidate.environment_id &&
        occursin(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$", record["environment_id"]) ||
        throw(ArgumentError("environment preparation must bind the candidate's portable runtime identity"))
    record["status"] in ("AVAILABLE", "DEPENDENCY_MISSING", "FAILED", "OUTPUT_INVALID") ||
        throw(ArgumentError("invalid environment preparation status"))
    all(record[key] in ("PASS", "FAIL", "NOT_RUN") for key in ("import_test", "functional_test")) ||
        throw(ArgumentError("invalid environment preparation check status"))
    for (key, pattern) in (
        ("declaration_path", r"^lattice_numerics/environments/[a-z0-9][a-z0-9_-]*/Project\.toml$"),
        ("language", r"^(julia|python)$"),
        ("runtime_version", r"^[0-9][A-Za-z0-9_.+!-]*$"),
        ("lock_file", r"^(Manifest\.toml|requirements\.lock)$"),
        ("lock_sha256", r"^[0-9a-f]{64}$"),
    )
        haskey(raw, key) || continue
        value = raw[key]
        value isa AbstractString && occursin(pattern, value) ||
            throw(ArgumentError("invalid portable environment preparation metadata"))
        record[key] = String(value)
    end
    if haskey(raw, "package_versions")
        versions = raw["package_versions"]
        versions isa AbstractDict || throw(ArgumentError("package versions must be a dictionary"))
        all(name isa AbstractString && version isa AbstractString &&
            occursin(r"^[A-Za-z][A-Za-z0-9_.-]*$", name) && occursin(r"^[0-9][A-Za-z0-9_.+!-]*$", version)
            for (name, version) in versions) || throw(ArgumentError("invalid portable package version"))
        record["package_versions"] = Dict(String(name) => String(version) for (name, version) in versions)
    end
    if haskey(raw, "required_capabilities")
        capabilities = raw["required_capabilities"]
        capabilities isa AbstractVector && all(value -> value isa AbstractString &&
            !isempty(strip(value)) && !occursin(r"[\x00-\x1f\x7f]|(?:^|[\s\"'=])(?:/|~/|[A-Za-z]:[\\/])|(?:https?|file)://", value), capabilities) ||
            throw(ArgumentError("invalid portable environment capability"))
        record["required_capabilities"] = sort!(unique(String.(capabilities)))
    end
    if record["status"] == "AVAILABLE"
        all(record[key] == "PASS" for key in ("import_test", "functional_test")) ||
            throw(ArgumentError("available environments require successful import and functional checks"))
        all(haskey(record, key) for key in ("declaration_path", "language", "runtime_version",
            "package_versions", "lock_file", "lock_sha256", "required_capabilities")) ||
            throw(ArgumentError("available environments require their declaration, version, and lock evidence"))
        record["lock_file"] == (record["language"] == "julia" ? "Manifest.toml" : "requirements.lock") ||
            throw(ArgumentError("environment lock must match the declared runtime language"))
    end
    return record
end

"""Evaluate every provided alternative, prepare authorized environments, then smoke and select.

Candidate generation belongs to the normalized workflow: this function never invents a
size, symmetry, method, or package. `run_smoke(target, smallest_legal)` executes the
independent numerical check and returns `SmokeMeasurement`. Preparation returns a portable
dictionary containing the runtime identity, declaration, versions, lock hash, status, and
import/functional checks. Only an `AVAILABLE` record with both checks passed grants readiness;
Boolean-only results are rejected. The complete validated resolution is retained in the plan.
When a preparation callback is supplied, it also validates reuse of advertised available
environments. The original request, including its unchanged installation authorization,
is passed through; the runtime preparer owns the installation decision. Cached resolution
failures override availability declarations for every candidate using that environment.
Missing callbacks retain explicit unresolved
states. Resource failure of one method never short-circuits another candidate.
When production sizes are explicitly requested, other candidates remain in the decision
record but never trigger preparation, smoke, or selection. The separate smoke candidate
list may contain the smaller legal system required for independent validation.
"""
function plan_execution(candidates::AbstractVector{FeasibilityCandidate}, budget::ResourceBudget,
    request::CapabilityRequest;
    smoke_candidates::AbstractVector{FeasibilityCandidate},
    run_smoke = nothing,
    prepare_environment = nothing,
    workflow_plan_path = nothing,
    repository_root = nothing,
    selection_options...,
)
    prepared = String[]
    measurements = Dict{String,SmokeMeasurement}()
    attempts = Dict{String,String}()
    failed_attempts = Set{String}()
    runtime_resolutions = Dict{String,Dict{String,Any}}()
    preparation_errors = Dict{String,String}()
    failed_preparations = Dict{String,Symbol}()
    strategies = (:direct, :verified_symmetry_blocks, :matrix_free, :on_the_fly_transitions,
        :restarted_krylov, :sequential_sectors, :external_software, :equivalent_representation, :authorized_resource)
    for target in sort(collect(candidates); by = candidate -> findfirst(==(candidate.resource_strategy), strategies),
        alg = Base.Sort.MergeSort)
        if !_requested_production_size(target, request)
            attempts[target.candidate_id] = "outside the explicitly requested production sizes"
            continue
        end
        preliminary = evaluate_feasibility(target, budget; request, require_smoke = false,
            environment_ready = target.implementation_available || target.environment_id in prepared)
        # Physical, capability, and static resource failures never trigger installation.
        all(check -> check.status != :fail || check.check_id == :implementation,
            preliminary.checks) || continue
        if prepare_environment !== nothing
            preparation = get!(runtime_resolutions, target.environment_id) do
                try
                    _environment_preparation_record(prepare_environment(target, request), target)
                catch error
                    preparation_errors[target.environment_id] =
                        "environment preparation or result validation failed ($(nameof(typeof(error))))"
                    Dict{String,Any}("environment_id" => target.environment_id, "status" => "FAILED",
                        "import_test" => "NOT_RUN", "functional_test" => "NOT_RUN")
                end
            end
            if preparation["status"] == "AVAILABLE"
                target.environment_id in prepared || push!(prepared, target.environment_id)
            else
                attempts[target.candidate_id] = get(preparation_errors, target.environment_id,
                    "environment preparation returned $(preparation["status"])")
                failed_preparations[target.candidate_id] = Symbol(preparation["status"])
                push!(failed_attempts, target.candidate_id)
                continue
            end
        elseif !target.implementation_available
            attempts[target.candidate_id] = "required numerical capabilities need an available or prepared environment"
            continue
        end
        method_key(candidate) = (candidate.method_family, candidate.implementation_source,
            candidate.implementation_identity, candidate.environment_id, candidate.representation,
            candidate.uses_krylov_basis, candidate.verified_symmetries_used,
            candidate.shape_family, candidate.commensurability_class)
        legal_smokes = filter(smoke_candidates) do candidate
            method_key(candidate) == method_key(target) &&
                evaluate_feasibility(candidate, budget; request, require_smoke = false,
                    environment_ready = true).feasible
        end
        if isempty(legal_smokes) || run_smoke === nothing
            attempts[target.candidate_id] = isempty(legal_smokes) ?
                "no legal smoke size supplied for this method and geometry" : "independent smoke was not executed"
            continue
        end
        sort!(legal_smokes; by = candidate -> (candidate.full_hilbert_dimension,
            prod(BigInt.(candidate.lattice_size)), candidate.size_id, candidate.candidate_id))
        try
            measurement = run_smoke(target, first(legal_smokes))
            measurement isa SmokeMeasurement || throw(ArgumentError("run_smoke must return SmokeMeasurement"))
            measurement.size_id == first(legal_smokes).size_id ||
                throw(ArgumentError("smoke measurement must bind the selected smallest legal size"))
            measurements[target.candidate_id] = measurement
        catch error
            attempts[target.candidate_id] = "independent smoke execution failed ($(nameof(typeof(error))))"
            push!(failed_attempts, target.candidate_id)
        end
    end
    # Failed attempts cannot consume a selection slot even if they produced a
    # measurement before a later execution check failed.
    foreach(id -> delete!(measurements, id), failed_attempts)
    environment_readiness = Dict(id => resolution["status"] == "AVAILABLE" for (id, resolution) in runtime_resolutions)
    result = select_feasible_candidates(candidates, budget; request,
        smoke_measurements = measurements, prepared_environment_ids = prepared, environment_readiness,
        selection_options...)
    if !isempty(failed_attempts)
        evaluated = [record.candidate_id in failed_attempts ? merge(record, (
            status = get(failed_preparations, record.candidate_id, :FAILED), feasible = false,
            checks = [record.checks; [_check(:execution, :operational_stop, false, "failed", "successful smoke",
                attempts[record.candidate_id])]],
        )) : record for record in result.evaluated]
        selected = [record for record in evaluated if record.feasible && record.candidate_id in result.selected_candidate_ids]
        selection_ranks = Dict(record.candidate_id => index for (index, record) in enumerate(selected))
        decisions = [record.candidate_id in failed_attempts ? merge(record, (
            feasibility_status = get(failed_preparations, record.candidate_id, :FAILED), reasons = [:execution_failed],
            accepted = false, selection_rank = nothing,
        )) : merge(record, (selection_rank = get(selection_ranks, record.candidate_id, nothing),))
            for record in result.decisions]
        result = merge(result, (evaluated = evaluated, decisions = decisions, selected = selected,
            selected_candidate_ids = [record.candidate_id for record in selected],
            selected_size_ids = [record.size_id for record in selected],
            satisfied = length(selected) >= result.minimum_selected &&
                all(id -> any(record -> record.size_id == id, selected), request.requested_size_ids)))
    end
    with_preparation(record) = merge(record, (environment_preparation =
        get(runtime_resolutions, record.candidate.environment_id, nothing),))
    result = merge(result, (execution_attempts = attempts, runtime_resolutions = runtime_resolutions,
        evaluated = with_preparation.(result.evaluated), selected = with_preparation.(result.selected)))
    if workflow_plan_path !== nothing
        repository_root === nothing && throw(ArgumentError("repository_root is required for a workflow plan"))
        write_workflow_plan!(repository_root, workflow_plan_path, result, request)
    end
    return result
end

_plan_value(value::Symbol) = string(value)
_plan_value(value::BigInt) = string(value)
_plan_value(value::Nothing) = "not_available"
_plan_value(value::NamedTuple) = Dict(string(key) => _plan_value(item) for (key, item) in pairs(value))
_plan_value(value::AbstractDict) = Dict(string(key) => _plan_value(item) for (key, item) in value)
_plan_value(value::AbstractVector) = [_plan_value(item) for item in value]
_plan_value(value::Tuple) = [_plan_value(item) for item in value]
_plan_value(value::Union{SmokeMeasurement,SymmetryVerification}) =
    Dict(string(key) => _plan_value(getfield(value, key)) for key in fieldnames(typeof(value)))
_plan_value(value) = value

"""Update the existing run-manifest workflow_plan_path; no new artifact family is used."""
function write_workflow_plan!(repository_root, workflow_plan_path, result, request::CapabilityRequest)
    relative = String(workflow_plan_path)
    isabspath(relative) && throw(ArgumentError("workflow plan path must be repository-relative"))
    '\\' in relative && throw(ArgumentError("workflow plan path must use POSIX separators"))
    parts = split(relative, '/')
    any(in(("..", ".", "")), parts) && throw(ArgumentError("invalid workflow plan path"))
    length(parts) > 3 && parts[1:2] == ["lattice_numerics", "work"] ||
        throw(ArgumentError("workflow plan must be inside the current run workspace"))
    endswith(relative, ".toml") || throw(ArgumentError("workflow plan must be TOML"))
    root = realpath(repository_root)
    path = root
    for component in parts
        path = joinpath(path, component)
        islink(path) && throw(ArgumentError("workflow plan path must not contain symbolic links"))
    end
    isdir(dirname(path)) || throw(ArgumentError("run workspace must already exist"))
    plan = isfile(path) ? TOML.parsefile(path) : Dict{String,Any}()
    records = Any[]
    for record in result.evaluated
        candidate = record.candidate
        decision = only(filter(item -> item.candidate_id == candidate.candidate_id, result.decisions))
        push!(records, Dict(
            "candidate_id" => candidate.candidate_id, "size_id" => candidate.size_id,
            "method_family" => candidate.method_family,
            "executability_state" => string(record.executability_state),
            "declared_executability_state" => string(candidate.executability_state),
            "sector_decomposition_id" => _plan_value(candidate.sector_decomposition_id),
            "sector_decomposition_evidence" => _plan_value(candidate.sector_decomposition_evidence),
            "uses_krylov_basis" => candidate.uses_krylov_basis,
            "implementation_source" => string(candidate.implementation_source),
            "implementation_identity" => candidate.implementation_identity,
            "resource_strategy" => string(candidate.resource_strategy),
            "environment_id" => candidate.environment_id, "representation" => candidate.representation,
            "verified_symmetries_used" => candidate.verified_symmetries_used,
            "supports_requested_observables" => candidate.supports_requested_observables,
            "supports_common_basis_reconstruction" => candidate.supports_common_basis_reconstruction,
            "resource_estimate" => _plan_value(record.estimate),
            "smoke_test" => _plan_value(record.smoke_measurement),
            "environment_preparation" => _plan_value(get(record, :environment_preparation, nothing)),
            "machine_memory_limit_bytes" => string(record.machine_memory_limit_bytes),
            "user_memory_limit_bytes" => _plan_value(record.user_memory_limit_bytes),
            "checks" => _plan_value(record.checks), "status" => string(record.status),
            "selected" => decision.accepted, "rejection_reasons" => string.(decision.reasons),
        ))
    end
    plan["method_selection"] = Dict(
        "requested_observables" => request.requested_observables,
        "verified_physical_capabilities" => request.verified_physical_capabilities,
        "verified_symmetries" => _plan_value(request.verified_symmetries),
        "required_state_reconstruction" => request.requires_common_basis_reconstruction,
        "candidate_method_families" => sort!(unique([item.candidate.method_family for item in result.evaluated])),
        "candidate_environments" => sort!(unique([item.candidate.environment_id for item in result.evaluated])),
        "selected_candidate_ids" => result.selected_candidate_ids,
        "selected_methods" => [item.candidate.method_family for item in result.selected],
        "selected_environments" => [item.candidate.environment_id for item in result.selected],
        "selection_reason" => "lowest estimated memory, then work, among passing methods for each selected size",
        "requested_size_ids" => request.requested_size_ids,
        "unevaluated_requested_size_ids" => result.unevaluated_requested_size_ids,
        "candidates" => records,
    )
    hasproperty(result, :execution_attempts) &&
        (plan["method_selection"]["execution_attempts"] = result.execution_attempts)
    hasproperty(result, :runtime_resolutions) &&
        (plan["method_selection"]["runtime_resolutions"] = _plan_value(result.runtime_resolutions))
    temporary, io = mktemp(dirname(path))
    try
        TOML.print(io, plan; sorted = true)
        close(io)
        TOML.parsefile(temporary) == plan || error("workflow plan readback mismatch")
        mv(temporary, path; force = true)
    finally
        isopen(io) && close(io)
        isfile(temporary) && rm(temporary)
    end
    return relative
end

end # module
