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
    working_dimension = dimension, common_basis_memory = nothing, overhead = 0,
    estimate_source = "vector_storage_formula", estimate_derivation = "", environment_id = "numerical-env",
    uses_krylov_basis = true)
    FeasibilityCandidate(size_id, (2, 3); candidate_id = id,
        particle_count = 1, shape_family = "rectangular", commensurability_class = "integral",
        shortest_noncontractible_cycle = 2, full_hilbert_dimension = full_dimension,
        largest_sector_dimension = dimension, largest_working_dimension = working_dimension,
        krylov_vector_count = 4, stored_state_count = reconstruction ? 2 : 0,
        krylov_iteration_limit = 20, method_family = method,
        implementation_identity = "implementation-" * replace(method, ' ' => '-'),
        implementation_source = source, environment_id, representation = "finite_basis",
        verified_symmetries_used = symmetries, supports_common_basis_reconstruction = reconstruction,
        supports_requested_observables = observables, implementation_available = available,
        memory_estimate = memory, work_estimate = work, estimate_source, estimate_derivation,
        common_basis_memory_estimate = common_basis_memory, fixed_overhead_bytes = overhead, uses_krylov_basis)
end

function capability_preparation(candidate; status = "AVAILABLE", import_test = "PASS", functional_test = "PASS")
    Dict{String,Any}("environment_id" => candidate.environment_id,
        "declaration_path" => "lattice_numerics/environments/runtime/Project.toml",
        "language" => "julia", "runtime_version" => "1.12.3",
        "package_versions" => Dict("NumericalFixture" => "1.2.3"),
        "lock_file" => "Manifest.toml", "lock_sha256" => repeat("a", 64),
        "required_capabilities" => ["Hermitian full diagonalization and residual evaluation"], "status" => status,
        "import_test" => import_test, "functional_test" => functional_test)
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

@testset "Resource formulas name the dimensions actually used" begin
    candidate = capability_candidate("different-dimensions"; dimension = 200, working_dimension = 50)
    estimate = resource_estimate(candidate)
    @test estimate.largest_sector_dimension == 200
    @test estimate.largest_working_dimension == 50
    @test estimate.state_storage_dimension == 50
    @test estimate.vector_bytes == 50 * 16
    @test estimate.krylov_bytes == 50 * 4 * 16
    @test estimate.state_storage_bytes == 50 * 2 * 16
    @test estimate.work_units == 50 * 20
    @test estimate.formulas.vector_bytes == "largest_working_dimension * bytes_per_amplitude"
    @test estimate.formulas.krylov_bytes == "largest_working_dimension * krylov_vector_count * bytes_per_amplitude"
    @test estimate.formulas.state_storage_bytes == "state_storage_dimension * stored_state_count * bytes_per_amplitude"
    @test estimate.formulas.work_units == "largest_working_dimension * krylov_iteration_limit"
    common = resource_estimate(candidate; requires_common_basis_reconstruction = true)
    @test common.state_storage_dimension == candidate.full_hilbert_dimension
    @test common.state_storage_bytes == 1_000 * 2 * 16
    @test common.reconstruction_workspace_bytes == 1_000 * 16
    @test common.formulas.reconstruction_workspace_bytes == "state_storage_dimension * bytes_per_amplitude"
end

@testset "Explicit estimates and smoke cannot understate required algorithm storage" begin
    for method in ["matrix-free Lanczos", "block Lanczos", "thick-restart Lanczos",
        "implicitly restarted Lanczos", "block Krylov-Schur", "anonymous numerical method"]
        candidate = capability_candidate("understated"; method, dimension = 200, working_dimension = 50,
            memory = 1, common_basis_memory = 1, overhead = 17,
            estimate_source = "declared storage estimate", uses_krylov_basis = true)
        estimate = resource_estimate(candidate; requires_common_basis_reconstruction = true)
        expected = (50 + 50 * 4 + 1_000 * 2 + 1_000) * 16 + 17
        @test estimate.declared_memory_estimate_bytes == 1
        @test estimate.declared_common_basis_memory_estimate_bytes == 1
        @test estimate.required_state_and_reconstruction_bytes == 48_000
        @test estimate.uses_krylov_basis
        @test estimate.required_krylov_bytes == 50 * 4 * 16
        @test estimate.common_basis_memory_estimate_bytes == 48_000
        @test estimate.storage_lower_bound_bytes == expected
        @test estimate.total_memory_bytes == expected
        @test estimate.explicit_memory_estimate_corrected
        @test estimate.explicit_common_basis_estimate_corrected
        low_smoke = resource_estimate(candidate; requires_common_basis_reconstruction = true,
            smoke = capability_smoke(candidate; memory = 1, predicted_memory = 1_000_000), safety_factor = 1.5)
        @test low_smoke.total_memory_bytes == ceil(BigInt, expected * 1.5)
        @test low_smoke.smoke_estimate_raised_to_storage_lower_bound
        @test low_smoke.pre_storage_bound_calibrated_memory_bytes < low_smoke.total_memory_bytes
        record = evaluate_feasibility(candidate, ResourceBudget(expected - 1; probe_id = "fresh");
            request = capability_request(["minimum_entanglement_states"]),
            smoke = capability_smoke(candidate; memory = 1, predicted_memory = 1_000_000))
        @test record.status == :RESOURCE_UNAVAILABLE
        @test record.physical_conclusion == :not_applicable

        energies = resource_estimate(candidate)
        energy_floor = (50 + 50 * 4 + 50 * 2) * 16 + 17
        @test energies.storage_lower_bound_bytes == energy_floor
        @test energies.total_memory_bytes == energy_floor
        @test resource_estimate(candidate; smoke = capability_smoke(candidate; memory = 1,
            predicted_memory = 1_000_000)).total_memory_bytes == energy_floor
    end
    default_storage = capability_candidate("conservative-default"; method = "unnamed implementation",
        memory = 1, estimate_source = "declared representation storage")
    @test default_storage.uses_krylov_basis
    @test resource_estimate(default_storage).required_krylov_bytes == 100 * 4 * 16
    explicit_common = capability_candidate("extra-reconstruction-workspace"; memory = 1,
        common_basis_memory = 96_000, estimate_source = "separately retained reconstruction buffers")
    result = resource_estimate(explicit_common; requires_common_basis_reconstruction = true)
    @test result.total_memory_bytes == 100 * 16 + 100 * 4 * 16 + 96_000
    @test !result.explicit_common_basis_estimate_corrected
    @test result.explicit_memory_estimate_corrected
    huge_exact_floor = capability_candidate("large-exact-storage"; memory = 1, overhead = big(2)^300 + 1,
        estimate_source = "declared representation storage")
    huge_estimate = resource_estimate(huge_exact_floor)
    @test huge_estimate.total_memory_bytes == huge_estimate.storage_lower_bound_bytes
    @test evaluate_feasibility(huge_exact_floor,
        ResourceBudget(huge_estimate.storage_lower_bound_bytes - 1; probe_id = "exact-large-probe")).status == :RESOURCE_UNAVAILABLE

    # Other algorithms do not inherit an unused Krylov basis, but an arbitrary small
    # estimate cannot erase their declared working vector and retained eigenstates.
    external = capability_candidate("external"; method = "full diagonalization", source = :external_package,
        dimension = 200, working_dimension = 50, memory = 1, work = 125_000,
        uses_krylov_basis = false,
        estimate_source = "package workspace documentation",
        estimate_derivation = "A dense working block and retained eigenvectors require quadratic storage; diagonalization uses cubic work.")
    other_estimate = resource_estimate(external)
    @test other_estimate.required_krylov_bytes == 0
    @test other_estimate.krylov_bytes == 0
    @test !other_estimate.uses_krylov_basis
    @test other_estimate.formulas.krylov_bytes == "0 (uses_krylov_basis = false)"
    @test other_estimate.storage_lower_bound_bytes == (50 + 50 * 2) * 16
    @test other_estimate.total_memory_bytes == other_estimate.storage_lower_bound_bytes
    @test other_estimate.estimate_derivation == external.estimate_derivation
    @test evaluate_feasibility(external, ResourceBudget(2_000; probe_id = "fresh");
        request = capability_request(), smoke = capability_smoke(external)).status == :RESOURCE_UNAVAILABLE
    for method in ("block Lanczos", "renamed dense method")
        renamed = capability_candidate("renamed"; method, dimension = 200, working_dimension = 50,
            memory = 1, work = 125_000, uses_krylov_basis = false,
            estimate_source = external.estimate_source, estimate_derivation = external.estimate_derivation)
        @test resource_estimate(renamed).total_memory_bytes == other_estimate.total_memory_bytes
        @test resource_estimate(renamed; smoke = capability_smoke(renamed; memory = 1,
            predicted_memory = 1_000_000)).total_memory_bytes == other_estimate.storage_lower_bound_bytes
    end
    no_derivation = capability_candidate("undocumented-algorithm"; method = "full diagonalization",
        uses_krylov_basis = false, memory = 1_000_000, work = 1_000_000, estimate_source = "package resource estimate")
    @test evaluate_feasibility(no_derivation, ResourceBudget(2_000_000; probe_id = "fresh");
        request = capability_request(), smoke = capability_smoke(no_derivation)).status == :UNSUPPORTED_CAPABILITY
    @test evaluate_feasibility(no_derivation, ResourceBudget(2_000_000; probe_id = "fresh")).feasible
end

@testset "Preparation retains portable runtime resolution and requires check evidence" begin
    target = capability_candidate("prepared-target"; available = false)
    peer = capability_candidate("prepared-peer"; size_id = "second-target", available = false)
    smoke = capability_candidate("prepared-smoke"; size_id = "smallest-legal", dimension = 10, full_dimension = 10)
    budget = ResourceBudget(20_000; probe_id = "fresh")
    request = capability_request(; allow_local_package_install = true)
    raw = capability_preparation(target)
    raw["local_directory"] = "/machine-local/runtime"
    raw["commands"] = ["private interpreter command"]
    raw["reason"] = "private diagnostic output"
    preparations = String[]
    smoke_calls = String[]
    mktempdir() do parent
        root = realpath(parent)
        relative = "lattice_numerics/work/anonymous/ed/run/inputs/workflow_plan.toml"
        path = joinpath(root, relative)
        mkpath(dirname(path))
        write(path, "workflow_id = \"existing-workflow\"\n")
        result = plan_execution([target, peer], budget, request; smoke_candidates = [smoke],
            prepare_environment = (candidate, _) -> (push!(preparations, candidate.candidate_id); raw),
            run_smoke = (candidate, smallest) -> begin
                push!(smoke_calls, candidate.candidate_id)
                capability_smoke(candidate; size_id = smallest.size_id)
            end,
            repository_root = root, workflow_plan_path = relative)
        @test result.satisfied
        @test preparations == [target.candidate_id]
        @test Set(smoke_calls) == Set([target.candidate_id, peer.candidate_id])
        expected = capability_preparation(target)
        @test result.runtime_resolutions == Dict(target.environment_id => expected)
        @test all(item -> item.environment_preparation == expected, result.selected)
        @test all(item -> item.environment_preparation == expected, result.evaluated)
        # Copy supported fields instead of retaining mutable callback data or local diagnostics.
        raw["package_versions"]["NumericalFixture"] = "9.9.9"
        @test result.runtime_resolutions[target.environment_id]["package_versions"]["NumericalFixture"] == "1.2.3"
        plan = TOML.parsefile(path)
        @test plan["workflow_id"] == "existing-workflow"
        selection = plan["method_selection"]
        @test selection["runtime_resolutions"][target.environment_id] == expected
        @test all(item -> item["environment_preparation"] == expected, selection["candidates"])
        @test all(item -> item["uses_krylov_basis"], selection["candidates"])
        @test !occursin("machine-local", read(path, String))
        @test !occursin("private", read(path, String))
        before = read(path)
        write_workflow_plan!(root, relative, result, request)
        @test read(path) == before
    end

    invalid_results = Any[true,
        merge(capability_preparation(target), Dict("environment_id" => "other-runtime")),
        merge(capability_preparation(target), Dict("functional_test" => "FAIL")),
        merge(capability_preparation(target), Dict("lock_sha256" => "unverified")),
        merge(capability_preparation(target), Dict("package_versions" => Dict("NumericalFixture" => "/invalid/version"))),
        merge(capability_preparation(target), Dict("declaration_path" => "/invalid/Project.toml")),
        merge(capability_preparation(target), Dict("lock_file" => "requirements.lock")),
    ]
    missing_lock = capability_preparation(target)
    delete!(missing_lock, "lock_sha256")
    push!(invalid_results, missing_lock)
    for invalid in invalid_results
        result = plan_execution([target], budget, request; smoke_candidates = [smoke],
            prepare_environment = (_args...) -> invalid,
            run_smoke = (_args...) -> error("invalid preparation must not execute a smoke"))
        @test isempty(result.selected)
        @test only(result.evaluated).status == :FAILED
        @test only(result.evaluated).environment_preparation["status"] == "FAILED"
        @test occursin("result validation failed", result.execution_attempts[target.candidate_id])
    end

    failed = capability_preparation(target; status = "DEPENDENCY_MISSING", import_test = "FAIL", functional_test = "NOT_RUN")
    result = plan_execution([target], budget, request; smoke_candidates = [smoke],
        prepare_environment = (_args...) -> failed,
        run_smoke = (_args...) -> error("failed import must not execute a smoke"))
    @test only(result.evaluated).status == :DEPENDENCY_MISSING
    @test only(result.evaluated).environment_preparation == failed
    @test result.runtime_resolutions[target.environment_id] == failed

    python = merge(capability_preparation(target), Dict("language" => "python", "runtime_version" => "3.13.1",
        "lock_file" => "requirements.lock", "package_versions" => Dict("NumericalFixture" => "1!2.3.4")))
    python_result = plan_execution([target], budget, request; smoke_candidates = [smoke],
        prepare_environment = (_args...) -> python,
        run_smoke = (candidate, smallest) -> capability_smoke(candidate; size_id = smallest.size_id))
    @test python_result.satisfied
    @test only(python_result.selected).environment_preparation == python

    # Matching implementation identity alone cannot reuse smoke from a different storage declaration.
    no_basis_smoke = capability_candidate("different-storage-smoke"; size_id = "smallest-legal",
        dimension = 10, full_dimension = 10, uses_krylov_basis = false, memory = 480, work = 200,
        estimate_source = "retained arrays", estimate_derivation = "One working vector and two retained vectors use 30 amplitudes.")
    mismatch = plan_execution([capability_candidate("target")], budget, request;
        smoke_candidates = [no_basis_smoke], run_smoke = (_args...) -> error("storage mismatch must not run"))
    @test isempty(mismatch.selected)
    @test only(mismatch.evaluated).status == :SMOKE_REQUIRED
end

@testset "Existing runtime reuse and cached failures override advertised availability" begin
    budget = ResourceBudget(20_000; probe_id = "fresh")
    request = capability_request(; requested_size_ids = ["target"], allow_local_package_install = false)
    smoke = capability_candidate("reuse-smoke"; size_id = "smallest-legal", dimension = 10, full_dimension = 10)
    for advertised_available in (false, true)
        target = capability_candidate("reuse-target"; available = advertised_available)
        authorizations = Bool[]
        result = plan_execution([target], budget, request; smoke_candidates = [smoke],
            prepare_environment = (candidate, original_request) -> begin
                @test original_request === request
                push!(authorizations, original_request.allow_local_package_install)
                # A real RuntimeEnvironment reuse result has these fields, even
                # when no installation is authorized or performed.
                capability_preparation(candidate)
            end,
            run_smoke = (candidate, smallest) -> capability_smoke(candidate; size_id = smallest.size_id))
        @test authorizations == [false]
        @test result.satisfied
        @test result.selected_candidate_ids == [target.candidate_id]
        @test only(result.selected).environment_preparation == capability_preparation(target)
        @test result.runtime_resolutions[target.environment_id] == capability_preparation(target)
    end

    failed_first = capability_candidate("failed-first"; available = false, dimension = 50)
    advertised = capability_candidate("advertised-available"; available = true, dimension = 10)
    fallback = capability_candidate("valid-fallback"; available = true, environment_id = "fallback-runtime")
    fallback_smoke = capability_candidate("fallback-smoke"; size_id = "smallest-legal",
        dimension = 10, full_dimension = 10, environment_id = fallback.environment_id)
    preparation_calls = String[]
    smoke_calls = String[]
    function resolve_environment(candidate, original_request)
        @test !original_request.allow_local_package_install
        push!(preparation_calls, candidate.candidate_id)
        candidate.environment_id == failed_first.environment_id ?
            capability_preparation(candidate; status = "FAILED", import_test = "FAIL", functional_test = "NOT_RUN") :
            capability_preparation(candidate)
    end
    result = plan_execution([failed_first, advertised, fallback], budget, request;
        smoke_candidates = [smoke, fallback_smoke], maximum_selected = 1,
        prepare_environment = resolve_environment,
        run_smoke = (candidate, smallest) -> begin
            push!(smoke_calls, candidate.candidate_id)
            capability_smoke(candidate; size_id = smallest.size_id)
        end)
    @test preparation_calls == [failed_first.candidate_id, fallback.candidate_id]
    @test smoke_calls == [fallback.candidate_id]
    @test result.satisfied
    @test result.selected_candidate_ids == [fallback.candidate_id]
    @test result.selected_size_ids == ["target"]
    @test only(result.selected).environment_preparation["status"] == "AVAILABLE"
    for id in (failed_first.candidate_id, advertised.candidate_id)
        record = only(filter(item -> item.candidate_id == id, result.evaluated))
        decision = only(filter(item -> item.candidate_id == id, result.decisions))
        @test record.status == :FAILED
        @test !record.feasible
        @test record.environment_preparation["status"] == "FAILED"
        @test only(filter(check -> check.check_id == :implementation, record.checks)).status == :fail
        @test !decision.accepted
        @test decision.selection_rank === nothing
        @test decision.reasons == [:execution_failed]
    end
    @test only(filter(item -> item.accepted, result.decisions)).selection_rank == 1

    all_failed = plan_execution([failed_first, advertised], budget, request;
        smoke_candidates = [smoke], prepare_environment = resolve_environment,
        run_smoke = (_args...) -> error("a failed environment must never run"))
    @test !all_failed.satisfied
    @test isempty(all_failed.selected)
    @test isempty(all_failed.selected_candidate_ids)
    @test isempty(all_failed.selected_size_ids)
    @test all(item -> !item.accepted && item.selection_rank === nothing, all_failed.decisions)

    # An authoritative negative resolution also overrides both legacy readiness hints.
    direct = select_feasible_candidates([advertised], budget; request,
        smoke_measurements = Dict(advertised.candidate_id => capability_smoke(advertised)),
        prepared_environment_ids = [advertised.environment_id],
        environment_readiness = Dict(advertised.environment_id => false))
    @test isempty(direct.selected)
    @test only(direct.evaluated).status == :DEPENDENCY_MISSING
end

@testset "Explicit production sizes constrain preparation and selection while smoke remains independent" begin
    requested = capability_candidate("requested-method"; size_id = "requested-size", available = false)
    extra = capability_candidate("unrequested-method"; size_id = "extra-size", available = false,
        dimension = 50, environment_id = "extra-environment")
    small_smoke = capability_candidate("smoke-method"; size_id = "smoke-only", dimension = 10, full_dimension = 10)
    budget = ResourceBudget(20_000; probe_id = "fresh")
    request = capability_request(; requested_size_ids = ["requested-size"], allow_local_package_install = true)
    prepared = String[]
    smoke_calls = Tuple{String,String}[]
    result = plan_execution([extra, requested], budget, request;
        smoke_candidates = [small_smoke],
        prepare_environment = (candidate, request) -> (push!(prepared, candidate.candidate_id); capability_preparation(candidate)),
        run_smoke = (target, smoke) -> begin
            push!(smoke_calls, (target.size_id, smoke.size_id))
            capability_smoke(target; size_id = smoke.size_id)
        end)
    @test result.satisfied
    @test prepared == ["requested-method"]
    @test smoke_calls == [("requested-size", "smoke-only")]
    @test result.selected_size_ids == ["requested-size"]
    @test "smoke-only" ∉ result.selected_size_ids
    @test only(filter(item -> item.candidate_id == "unrequested-method", result.decisions)).reasons ==
        [:outside_requested_sizes]
    @test haskey(result.execution_attempts, "unrequested-method")
    @test length(result.evaluated) == 2

    measurements = Dict(candidate.candidate_id => capability_smoke(candidate) for candidate in [extra, requested])
    direct = select_feasible_candidates([extra, requested], budget; request,
        smoke_measurements = measurements, prepared_environment_ids = ["numerical-env", "extra-environment"],
        maximum_selected = 1, ordering = :smallest_resource_first)
    @test direct.selected_size_ids == ["requested-size"]
    missing = plan_execution([extra], budget, request; smoke_candidates = [small_smoke],
        prepare_environment = (_args...) -> error("an unrequested environment must not be prepared"),
        run_smoke = (_args...) -> error("an unrequested target must not be executed"))
    @test !missing.satisfied
    @test isempty(missing.selected)
    @test missing.unevaluated_requested_size_ids == ["requested-size"]

    adaptive = select_feasible_candidates([extra, requested], budget; request = capability_request(),
        smoke_measurements = measurements, prepared_environment_ids = ["numerical-env", "extra-environment"])
    @test Set(adaptive.selected_size_ids) == Set(["requested-size", "extra-size"])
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
    unestimated_dense = capability_candidate("unestimated-dense"; method = "full diagonalization", uses_krylov_basis = false)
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
    alternative = capability_candidate("alternative"; method = "restarted Lanczos", dimension = 50,
        memory = 1, estimate_source = "working vector and retained state storage")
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
        @test selected_record["resource_estimate"]["declared_memory_estimate_bytes"] == "1"
        @test selected_record["resource_estimate"]["storage_lower_bound_bytes"] == "5600"
        @test selected_record["resource_estimate"]["explicit_memory_estimate_corrected"]
        before = read(path)
        write_workflow_plan!(root, relative, result, request)
        @test read(path) == before
        @test_throws ArgumentError write_workflow_plan!(root, "lattice_numerics/work/../outside.toml", result, request)
    end
    authorized = capability_request(; allow_local_package_install = true)
    preparation_calls = String[]
    ready = plan_execution([unavailable], budget, authorized;
        smoke_candidates = smokes, run_smoke,
        prepare_environment = (candidate, request) -> (push!(preparation_calls, candidate.environment_id); capability_preparation(candidate)))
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
