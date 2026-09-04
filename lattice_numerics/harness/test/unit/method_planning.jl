using Test

isdefined(@__MODULE__, :Feasibility) ||
    include(joinpath(@__DIR__, "..", "..", "src", "campaign", "Feasibility.jl"))
isdefined(@__MODULE__, :MethodPlanning) ||
    include(joinpath(@__DIR__, "..", "..", "src", "campaign", "MethodPlanning.jl"))

function anonymous_method_inputs(; observables = ["lowest_eigenvalues"], reconstruction = true)
    symmetry = Feasibility.SymmetryVerification("translation", "anonymous-hamiltonian", [0.0, 0.0], 1e-12)
    request = Feasibility.CapabilityRequest(; hamiltonian_identity = "anonymous-hamiltonian",
        hamiltonian_term_count = 2, requested_observables = observables, verified_symmetries = [symmetry])
    runtimes = [Dict{String,Any}("method_family" => family,
        "implementation_identity" => "anonymous-" * family, "environment_id" => "fixture-runtime",
        "available" => true, "supported_observables" => ["lowest_eigenvalues", "mes"],
        "supports_common_basis_reconstruction" => reconstruction,
        "implementation_source" => "external_package")
        for family in ("full_diagonalization", "symmetry_resolved_lanczos")]
    capabilities = Dict{String,Any}("local_hilbert_dimension" => 2,
        "particle_statistics" => "hard_core_boson", "conserved_quantities" => ["particle_number"],
        "verified_commuting_symmetries" => [symmetry], "verified_commuting_pauli_terms" => true,
        "verified_stabilizer_structure" => false, "verified_commuting_projector_structure" => true,
        "boundary_topology" => "torus", "hamiltonian_locality" => "finite_range",
        "coefficient_domain" => "complex", "available_runtime_capabilities" => runtimes)
    size = (; size_id = "anonymous-size", lattice_size = (2, 3), particle_count = 2,
        shape_family = "rectangular", commensurability_class = "integral",
        shortest_noncontractible_cycle = 2, full_hilbert_dimension = 15,
        krylov_vector_count = 4, stored_state_count = 3, krylov_iteration_limit = 20)
    return (; capabilities, size, request)
end

@testset "Representation storage stays conservative for real Hamiltonians" begin
    inputs = anonymous_method_inputs()
    capabilities = deepcopy(inputs.capabilities)
    capabilities["coefficient_domain"] = "real"
    build() = MethodPlanning.build_method_candidates(capabilities, inputs.size; request = inputs.request)
    result = build()
    @test all(c.bytes_per_amplitude == 16 for c in result.candidates)
    @test all(r["representation_scalar_domain"] == "complex" for r in result.implementation_requirements)
    runtime = only(filter(r -> r["method_family"] == "symmetry_resolved_lanczos",
        capabilities["available_runtime_capabilities"]))
    runtime["bytes_per_amplitude"] = 8
    @test_throws ArgumentError build()
    runtime["representation_scalar_domain"] = "real"
    @test_throws ArgumentError build()
    runtime["representation_scalar_domain_verified"] = true
    real_candidate = only(filter(c -> c.method_family == "symmetry_resolved_lanczos", build().candidates))
    complex_candidate = only(filter(c -> c.method_family == "symmetry_resolved_lanczos", result.candidates))
    @test real_candidate.bytes_per_amplitude == 8
    @test Feasibility.resource_estimate(complex_candidate).total_memory_bytes ==
        2 * Feasibility.resource_estimate(real_candidate).total_memory_bytes
    runtime["representation_scalar_domain"] = "complex"
    runtime["bytes_per_amplitude"] = 32
    @test only(filter(c -> c.method_family == "symmetry_resolved_lanczos", build().candidates)).bytes_per_amplitude == 32
end

@testset "Capability-driven anonymous method generation" begin
    inputs = anonymous_method_inputs(; observables = ["lowest_eigenvalues", "mes"])
    build(capabilities = inputs.capabilities) = MethodPlanning.build_method_candidates(capabilities,
        inputs.size; request = inputs.request)
    result = build()
    @test result.candidates isa Vector{Feasibility.FeasibilityCandidate}
    @test any(c -> c.method_family == "stabilizer_formalism", result.candidates)
    symmetric = only(filter(c -> c.method_family == "symmetry_resolved_lanczos", result.candidates))
    @test symmetric.supports_common_basis_reconstruction
    @test symmetric.verified_symmetries_used == ["translation"]
    @test symmetric.executability_state == :EXECUTABLE
    @test any(c -> c.implementation_source == :external_package, result.candidates)
    @test any(c -> c.implementation_source == :run_local_generated &&
        c.executability_state == :NEEDS_RUN_LOCAL_IMPLEMENTATION, result.candidates)
    signatures(candidates) = [(c.candidate_id, c.method_family, c.executability_state,
        c.verified_symmetries_used, c.supports_common_basis_reconstruction) for c in candidates]
    first_name = merge(inputs.capabilities, Dict("model_id" => "anonymous-one"))
    other_name = merge(inputs.capabilities, Dict("model_id" => "anonymous-two"))
    @test signatures(build(first_name).candidates) == signatures(build(other_name).candidates)
    @test build(first_name).implementation_requirements == build(other_name).implementation_requirements

    no_states = anonymous_method_inputs(; reconstruction = false)
    energy_only = MethodPlanning.build_method_candidates(no_states.capabilities, no_states.size; request = no_states.request)
    mes_request = Feasibility.CapabilityRequest(; hamiltonian_identity = "anonymous-hamiltonian",
        hamiltonian_term_count = 2, requested_observables = ["mes"],
        verified_symmetries = no_states.request.verified_symmetries)
    mes = MethodPlanning.build_method_candidates(no_states.capabilities, no_states.size; request = mes_request)
    @test any(c -> c.executability_state == :EXECUTABLE, energy_only.candidates)
    @test !any(c -> c.executability_state == :EXECUTABLE, mes.candidates)
    budget = Feasibility.ResourceBudget(10^8; probe_id = "anonymous-probe")
    @test !Feasibility.evaluate_feasibility(only(filter(c -> c.method_family ==
        "symmetry_resolved_lanczos", mes.candidates)), budget; request = mes_request).feasible

    # No algorithmic applicability follows from commuting projectors alone.
    projectors = merge(inputs.capabilities, Dict("verified_commuting_pauli_terms" => false))
    @test !any(c -> c.method_family == "stabilizer_formalism", build(projectors).candidates)
    invalid = merge(inputs.capabilities, Dict("verified_commuting_symmetries" =>
        [Feasibility.SymmetryVerification("translation", "another-H", [0.0, 0.0], 1e-12)]))
    @test_throws ArgumentError build(invalid)

    tested = String[]
    selected = Feasibility.plan_execution(result.candidates, budget, inputs.request;
        smoke_candidates = result.candidates,
        run_smoke = (target, small) -> begin
            push!(tested, target.candidate_id)
            estimate = Feasibility.resource_estimate(small;
                requires_common_basis_reconstruction = inputs.request.requires_common_basis_reconstruction)
            Feasibility.SmokeMeasurement(; candidate_id = target.candidate_id,
                implementation_identity = target.implementation_identity, environment_id = target.environment_id,
                hamiltonian_identity = inputs.request.hamiltonian_identity, size_id = small.size_id,
                smallest_legal_size_verified = true, independent_check_passed = true,
                functional_test_passed = true, elapsed_seconds = 0.01,
                peak_memory_bytes = estimate.total_memory_bytes,
                estimated_memory_bytes = estimate.total_memory_bytes,
                estimated_work_units = estimate.work_units)
        end)
    @test length(tested) == 2
    @test length(unique(tested)) == 2
    @test selected.satisfied
    @test all(c.candidate.executability_state == :EXECUTABLE for c in selected.selected)

    estimate_inputs = deepcopy(inputs.capabilities)
    push!(estimate_inputs["available_runtime_capabilities"], Dict{String,Any}(
        "method_family" => "dmrg", "implementation_identity" => "tensor-method",
        "environment_id" => "tensor-runtime", "available" => true,
        "supported_observables" => inputs.request.requested_observables,
        "supports_common_basis_reconstruction" => true))
    estimate = only(filter(c -> c.method_family == "dmrg", build(estimate_inputs).candidates))
    @test estimate.executability_state == :ESTIMATE_ONLY
    @test !Feasibility.evaluate_feasibility(estimate, budget;
        request = inputs.request, require_smoke = false, environment_ready = true).feasible
    @test isempty(Feasibility.select_feasible_candidates([estimate], budget;
        request = inputs.request).selected)
end
