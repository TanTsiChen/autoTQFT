using Test
using TOML
using LinearAlgebra

isdefined(@__MODULE__, :Feasibility) ||
    include(joinpath(@__DIR__, "..", "..", "src", "campaign", "Feasibility.jl"))
using .Feasibility

function capability_candidate(id; size_id = "target", dimension = 100,
    method = "matrix-free Lanczos", source = :run_local_generated,
    observables = ["lowest_eigenvalues", "minimum_entanglement_states"],
    reconstruction = true, symmetries = String[], available = true,
    full_dimension = 1_000, memory = nothing, work = nothing,
    estimate_source = "vector_storage_formula", environment_id = "numerical-env")
    FeasibilityCandidate(size_id, (2, 3); candidate_id = id,
        particle_count = 1, shape_family = "rectangular", commensurability_class = "integral",
        shortest_noncontractible_cycle = 2, full_hilbert_dimension = full_dimension,
        largest_sector_dimension = dimension, largest_working_dimension = dimension,
        krylov_vector_count = 4, stored_state_count = reconstruction ? 2 : 0,
        krylov_iteration_limit = 20, method_family = method,
        implementation_identity = "implementation-" * replace(method, ' ' => '-'),
        implementation_source = source, environment_id, representation = "finite_basis",
        verified_symmetries_used = symmetries, supports_common_basis_reconstruction = reconstruction,
        supports_requested_observables = observables, implementation_available = available,
        memory_estimate = memory, work_estimate = work, estimate_source)
end

function capability_request(observables = ["lowest_eigenvalues"]; identity = "hamiltonian-a", kwargs...)
    CapabilityRequest(; hamiltonian_identity = identity, hamiltonian_term_count = 2,
        requested_observables = observables, kwargs...)
end

function capability_smoke(candidate; identity = "hamiltonian-a", memory = 100,
    predicted_memory = 100, seconds = 0.1, work = 100, passed = true, size_id = "smoke")
    SmokeMeasurement(; candidate_id = candidate.candidate_id,
        implementation_identity = candidate.implementation_identity,
        environment_id = candidate.environment_id, hamiltonian_identity = identity, size_id,
        smallest_legal_size_verified = true, independent_check_passed = passed,
        functional_test_passed = passed, elapsed_seconds = seconds,
        peak_memory_bytes = BigInt(memory), estimated_memory_bytes = BigInt(predicted_memory),
        estimated_work_units = BigInt(work))
end

@testset "Capabilities choose methods for the same anonymous physical system" begin
    terms = [[1.0 0; 0 -1.0], [0.2 0; 0 0.7]]
    evidence = verify_commuting_symmetry("charge", "hamiltonian-a", terms, [1.0 0; 0 -1.0];
        residual_tolerance = 1e-12)
    request = capability_request(; verified_symmetries = [evidence], requested_size_ids = ["target"])
    full = capability_candidate("full"; dimension = 1_000)
    sectors = capability_candidate("sectors"; method = "symmetry-resolved Lanczos", symmetries = ["charge"])
    budget = ResourceBudget(20_000; probe_id = "fresh-probe")
    selected = select_feasible_candidates([full, sectors], budget; request,
        smoke_measurements = Dict("sectors" => capability_smoke(sectors)))
    @test selected.selected_candidate_ids == ["sectors"]
    @test selected.satisfied
    @test only(filter(record -> record.candidate_id == "full", selected.evaluated)).status == :RESOURCE_UNAVAILABLE
    @test all(record -> record.physical_conclusion == :not_applicable, selected.evaluated)
    @test resource_estimate(sectors).full_hilbert_dimension == 1_000
    @test resource_estimate(sectors).largest_working_dimension == 100

    energies = capability_candidate("energies"; reconstruction = false, observables = ["lowest_eigenvalues"])
    states = capability_candidate("states"; source = :external_package)
    both_smokes = Dict(item.candidate_id => capability_smoke(item) for item in [energies, states])
    energy_selection = select_feasible_candidates([states, energies], budget;
        request = capability_request(), smoke_measurements = both_smokes)
    @test energy_selection.selected_candidate_ids == ["energies"]
    mes_selection = select_feasible_candidates([energies, states], ResourceBudget(100_000; probe_id = "fresh");
        request = capability_request(["minimum_entanglement_states"]), smoke_measurements = both_smokes)
    @test mes_selection.selected_candidate_ids == ["states"]
    @test only(filter(record -> record.candidate_id == "energies", mes_selection.evaluated)).status == :UNSUPPORTED_CAPABILITY
    incapable = capability_candidate("no-reconstruction"; reconstruction = false)
    @test evaluate_feasibility(incapable, budget;
        request = capability_request(["minimum_entanglement_states"]),
        smoke = capability_smoke(incapable)).status == :UNSUPPORTED_CAPABILITY
    @test capability_request(["minimum_entanglement_states"];
        requires_common_basis_reconstruction = false).requires_common_basis_reconstruction

    # Changing an opaque source identity cannot change identical capability decisions.
    second_identity = select_feasible_candidates([states, energies], budget;
        request = capability_request(; identity = "hamiltonian-b"),
        smoke_measurements = Dict(item.candidate_id => capability_smoke(item; identity = "hamiltonian-b")
            for item in [states, energies]))
    @test second_identity.selected_candidate_ids == energy_selection.selected_candidate_ids
    @test length(energy_selection.decisions) == 2
    @test :lower_resource_method_selected in only(filter(item -> item.candidate_id == "states",
        energy_selection.decisions)).reasons
    @test evaluate_feasibility(sectors, budget; request = capability_request(),
        smoke = capability_smoke(sectors)).status == :UNSUPPORTED_CAPABILITY
    @test evaluate_feasibility(sectors, budget;
        request = capability_request(; identity = "different-terms", verified_symmetries = [evidence]),
        smoke = capability_smoke(sectors; identity = "different-terms")).status == :UNSUPPORTED_CAPABILITY
    incomplete = SymmetryVerification("charge", "hamiltonian-a", [0.0], 1e-12)
    @test evaluate_feasibility(sectors, budget;
        request = capability_request(; verified_symmetries = [incomplete]),
        smoke = capability_smoke(sectors)).status == :UNSUPPORTED_CAPABILITY
    swapped_terms = [[1.0 0; 0 0.0], [0.0 0; 0 1.0]]
    translation = verify_commuting_symmetry("charge", "hamiltonian-a", swapped_terms, [0.0 1; 1 0];
        residual_tolerance = 1e-12, term_permutation = [2, 1])
    @test translation.term_permutation == [2, 1]
    @test all(iszero, translation.term_residuals)
    @test evaluate_feasibility(sectors, budget;
        request = capability_request(; verified_symmetries = [translation]),
        smoke = capability_smoke(sectors)).feasible
    @test_throws ArgumentError verify_commuting_symmetry("translation", "hamiltonian-a", swapped_terms,
        [0.0 1; 1 0]; residual_tolerance = 1e-12, term_permutation = [1, 1])
    noncommuting = verify_commuting_symmetry("charge", "hamiltonian-a", terms, [0.0 1; 1 0]; residual_tolerance = 1e-12)
    @test evaluate_feasibility(sectors, budget;
        request = capability_request(; verified_symmetries = [noncommuting]),
        smoke = capability_smoke(sectors)).status == :UNSUPPORTED_CAPABILITY
end

@testset "Operational limits and independent measured smoke remain explicit" begin
    candidate = capability_candidate("candidate")
    budget = ResourceBudget(20_000; probe_id = "fresh", user_memory_limit_bytes = 10_000)
    stopped = evaluate_feasibility(candidate, budget)
    @test stopped.status == :RESOURCE_UNAVAILABLE
    @test stopped.machine_memory_limit_bytes == 20_000
    @test stopped.user_memory_limit_bytes == 10_000
    measured = resource_estimate(candidate; smoke = capability_smoke(candidate; memory = 200), safety_factor = 1.5)
    @test measured.total_memory_bytes == 33_600
    @test measured.observed_smoke_memory_bytes == 200
    @test measured.safety_factor == 1.5
    @test measured.estimated_time_seconds == 3.0
    @test measured.estimate_source == "measured_smoke_scaled_by_declared_memory_and_work"
    @test evaluate_feasibility(candidate, ResourceBudget(100_000; probe_id = "fresh", maximum_time_seconds = 1);
        request = capability_request(), smoke = capability_smoke(candidate)).status == :RESOURCE_UNAVAILABLE
    @test evaluate_feasibility(candidate, ResourceBudget(100_000; probe_id = "fresh");
        request = capability_request()).status == :SMOKE_REQUIRED
    @test evaluate_feasibility(candidate, ResourceBudget(100_000; probe_id = "fresh");
        request = capability_request(), smoke = capability_smoke(candidate; passed = false)).status == :OUTPUT_INVALID
    @test evaluate_feasibility(candidate, ResourceBudget(100_000; probe_id = "fresh");
        request = capability_request(), smoke = capability_smoke(candidate; memory = 0)).status == :OUTPUT_INVALID
    reconstruction = evaluate_feasibility(candidate, ResourceBudget(20_000; probe_id = "fresh");
        request = capability_request(["minimum_entanglement_states"]), smoke = capability_smoke(candidate))
    @test reconstruction.status == :RESOURCE_UNAVAILABLE
    @test reconstruction.estimate.state_storage_dimension == candidate.full_hilbert_dimension
    @test reconstruction.estimate.reconstruction_workspace_bytes == 16_000
    low_smoke = evaluate_feasibility(candidate, ResourceBudget(20_000; probe_id = "fresh");
        request = capability_request(["minimum_entanglement_states"]),
        smoke = capability_smoke(candidate; memory = 1, predicted_memory = 1_000))
    @test low_smoke.status == :RESOURCE_UNAVAILABLE
    @test low_smoke.estimate.total_memory_bytes >= 48_000
    large = capability_candidate("large-arrays"; memory = big(2)^32, work = 10,
        estimate_source = "declared dense storage formula")
    @test evaluate_feasibility(large, ResourceBudget(big(2)^36; probe_id = "large-machine")).feasible
    unestimated_dense = capability_candidate("unestimated-dense"; method = "full diagonalization")
    @test evaluate_feasibility(unestimated_dense, ResourceBudget(big(2)^36; probe_id = "large-machine");
        request = capability_request(), smoke = capability_smoke(unestimated_dense)).status == :UNSUPPORTED_CAPABILITY
    modular = capability_candidate("modular"; observables = ["modular_t", "fusion_rules"])
    @test evaluate_feasibility(modular, ResourceBudget(100_000; probe_id = "fresh");
        request = capability_request(["modular_t"]), smoke = capability_smoke(modular)).status == :UNSUPPORTED_CAPABILITY
    @test evaluate_feasibility(modular, ResourceBudget(100_000; probe_id = "fresh");
        request = capability_request(["fusion_rules"]), smoke = capability_smoke(modular)).status == :UNSUPPORTED_CAPABILITY
end

@testset "Every alternative is attempted and the existing workflow plan records the choice" begin
    unavailable = capability_candidate("software-needed"; available = false)
    first_method = capability_candidate("first"; method = "matrix-free Lanczos")
    alternative = capability_candidate("alternative"; method = "restarted Lanczos", dimension = 50)
    targets = [first_method, unavailable, alternative]
    smokes = [capability_candidate("smoke-$(item.candidate_id)"; size_id = "smallest-legal",
        method = item.method_family, dimension = 10, full_dimension = 10) for item in targets]
    budget = ResourceBudget(20_000; probe_id = "fresh")
    request = capability_request(; requested_size_ids = ["target"])
    attempts = String[]
    function run_smoke(target, smoke)
        push!(attempts, target.candidate_id)
        capability_smoke(target; size_id = smoke.size_id, memory = target.candidate_id == "first" ? 1_000 : 100)
    end
    mktempdir() do parent
        root = realpath(parent)
        relative = "lattice_numerics/work/anonymous/ed/run/inputs/workflow_plan.toml"
        path = joinpath(root, relative)
        mkpath(dirname(path))
        write(path, "workflow_id = \"existing-workflow\"\n")
        result = plan_execution(targets, budget, request; smoke_candidates = smokes, run_smoke,
            prepare_environment = (_args...) -> error("unauthorized preparation"),
            workflow_plan_path = relative, repository_root = root)
        @test Set(attempts) == Set(["first", "alternative"])
        @test result.selected_candidate_ids == ["alternative"]
        @test length(result.evaluated) == 3
        @test only(filter(record -> record.candidate_id == "first", result.evaluated)).status == :RESOURCE_UNAVAILABLE
        plan = TOML.parsefile(path)
        @test plan["workflow_id"] == "existing-workflow"
        @test plan["method_selection"]["selected_methods"] == ["restarted Lanczos"]
        @test length(plan["method_selection"]["candidates"]) == 3
        selected_record = only(filter(item -> item["candidate_id"] == "alternative", plan["method_selection"]["candidates"]))
        @test selected_record["smoke_test"]["size_id"] == "smallest-legal"
        @test selected_record["smoke_test"]["implementation_identity"] == alternative.implementation_identity
        @test selected_record["smoke_test"]["independent_check_passed"]
        before = read(path)
        write_workflow_plan!(root, relative, result, request)
        @test read(path) == before
        @test_throws ArgumentError write_workflow_plan!(root, "lattice_numerics/work/../outside.toml", result, request)
    end
    authorized = capability_request(; allow_local_package_install = true)
    preparation_calls = String[]
    ready = plan_execution([unavailable], budget, authorized;
        smoke_candidates = smokes, run_smoke,
        prepare_environment = (candidate, request) -> (push!(preparation_calls, candidate.environment_id); true))
    @test ready.selected_candidate_ids == ["software-needed"]
    @test preparation_calls == ["numerical-env"]
    failed_then_passed = plan_execution([first_method, alternative], budget, request;
        smoke_candidates = smokes,
        run_smoke = (target, smoke) -> target.candidate_id == "first" ? error("independent smoke failure") :
            capability_smoke(target; size_id = smoke.size_id))
    @test failed_then_passed.selected_candidate_ids == ["alternative"]
    @test only(filter(record -> record.candidate_id == "first", failed_then_passed.evaluated)).status == :FAILED
    malformed_then_passed = plan_execution([first_method, alternative], budget, request;
        smoke_candidates = smokes,
        run_smoke = (target, smoke) -> capability_smoke(target; size_id = smoke.size_id,
            predicted_memory = target.candidate_id == "first" ? 0 : 100))
    @test malformed_then_passed.selected_candidate_ids == ["alternative"]
    @test only(filter(record -> record.candidate_id == "first", malformed_then_passed.evaluated)).status == :OUTPUT_INVALID
    bad_implementation = SmokeMeasurement(; candidate_id = first_method.candidate_id,
        implementation_identity = "different-source", environment_id = first_method.environment_id,
        hamiltonian_identity = "hamiltonian-a", size_id = "smallest-legal",
        smallest_legal_size_verified = true, independent_check_passed = true, functional_test_passed = true,
        elapsed_seconds = 0.1, peak_memory_bytes = big(100), estimated_memory_bytes = big(100),
        estimated_work_units = big(100))
    @test evaluate_feasibility(first_method, budget; request, smoke = bad_implementation).status == :OUTPUT_INVALID
    missing_target = select_feasible_candidates([alternative], budget;
        request = capability_request(; requested_size_ids = ["absent-target"]),
        smoke_measurements = Dict("alternative" => capability_smoke(alternative)))
    @test !missing_target.satisfied
    @test missing_target.unevaluated_requested_size_ids == ["absent-target"]
end
