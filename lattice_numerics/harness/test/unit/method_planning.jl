using Test
using TOML
using SHA
import JSON3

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

function anonymous_sector_proof(root, size, request, sector_dimensions; memory, work = 0)
    record = Dict{String,Any}("sector_decomposition_id" => "sectors-" * size.size_id,
        "hamiltonian_identity" => request.hamiltonian_identity, "size_id" => size.size_id,
        "implementation_identity" => "anonymous-symmetry_resolved_lanczos",
        "bytes_per_amplitude" => 16, "stored_state_count" => size.stored_state_count,
        "full_hilbert_dimension" => size.full_hilbert_dimension,
        "verified_symmetries_used" => [s.symmetry_id for s in request.verified_symmetries],
        "symmetry_evidence_sha256" => MethodPlanning.symmetry_evidence_sha256(request.verified_symmetries),
        "sector_bound_verified" => true, "sector_dimensions" =>
            Dict("sector-$(index)" => value for (index, value) in enumerate(sector_dimensions)),
        "largest_sector_dimension" => maximum(sector_dimensions),
        "largest_working_dimension" => maximum(sector_dimensions),
        "representation" => "verified symmetry-sector basis",
        "common_basis_reconstruction_cost" => Dict("memory_bytes" => memory, "work_units" => work))
    report = Dict{String,Any}("artifact_type" => "validation-report-v1", "schema_version" => "validation-report-v1",
        "artifact_id" => "verification-" * size.size_id, "run_id" => "anonymous-run", "method" => "ed",
        "status" => "PASS", "producer" => Dict("kind" => "validator", "component_id" => "independent-sector-checker", "component_version" => "1"),
        "implementation" => Dict("implementation_id" => "independent-sector-checker", "version" => "1",
            "source_sha256" => repeat("a", 64), "registry_status" => "run_local"),
        "environment" => Dict("environment_id" => "diagnostics", "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml"),
        "model_snapshot_sha256" => repeat("b", 64), "parent_artifacts" => [], "numerical_controls" => [],
        "payloads" => [], "limitations" => [], "data" => Dict("outcome" => "PASS", "cross_file_checks_passed" => true,
            "checks" => [Dict("check_id" => "complete_symmetry_sector_decomposition_v1", "status" => "PASS",
                "observed" => deepcopy(record), "criterion" => "Independent complete sector-basis replay"),
                Dict("check_id" => "common_basis_reconstruction_cost_v1", "status" => "PASS",
                    "observed" => deepcopy(record["common_basis_reconstruction_cost"]),
                    "criterion" => "Independent reconstruction storage and work replay")]))
    relative = "lattice_numerics/work/anonymous/ed/anonymous-run/outputs/verification-$(size.size_id).json"
    path = joinpath(root, relative)
    mkpath(dirname(path))
    write(path, JSON3.write(report))
    source = Dict("artifact_id" => report["artifact_id"], "artifact_type" => report["artifact_type"],
        "path" => relative, "sha256" => bytes2hex(sha256(read(path))))
    return (; declaration = Dict("record" => record, "verification_source" => source), report, path)
end

@testset "Verified symmetry dimensions drive automatic method selection" begin
    inputs = anonymous_method_inputs(; observables = ["lowest_eigenvalues", "mes"])
    capabilities = deepcopy(inputs.capabilities)
    plain_runtime = deepcopy(first(capabilities["available_runtime_capabilities"]))
    plain_runtime["method_family"] = "lanczos"
    plain_runtime["implementation_identity"] = "anonymous-lanczos"
    push!(capabilities["available_runtime_capabilities"], plain_runtime)
    target_size = merge(inputs.size, (; full_hilbert_dimension = 10_000_000))
    small_size = merge(inputs.size, (; size_id = "anonymous-smoke", full_hilbert_dimension = 100))
    mktempdir() do temporary
        root = realpath(temporary)
        proof = anonymous_sector_proof(root, target_size, inputs.request, [fill(650_000, 15); 250_000];
            memory = 700_000_000, work = 2_000_000)
        smoke_proof = anonymous_sector_proof(root, small_size, inputs.request, [fill(7, 14); 2]; memory = 7_000, work = 20)
        size = merge(target_size, (; symmetry_decomposition = proof.declaration))
        small = merge(small_size, (; symmetry_decomposition = smoke_proof.declaration))
        build(input = size; request = inputs.request, records = capabilities) =
            MethodPlanning.build_method_candidates(records, input; request, repository_root = root)
        candidates = build().candidates
        full = only(filter(c -> c.method_family == "lanczos", candidates))
        sector = only(filter(c -> c.method_family == "symmetry_resolved_lanczos", candidates))
        @test full.largest_sector_dimension == full.largest_working_dimension == 10_000_000
        @test sector.largest_sector_dimension == sector.largest_working_dimension == 650_000
        @test sector.sector_bound_verified
        @test sector.sector_decomposition_id == proof.declaration["record"]["sector_decomposition_id"]
        @test sector.common_basis_memory_estimate == 700_000_000
        estimate = Feasibility.resource_estimate(sector; requires_common_basis_reconstruction = true)
        @test estimate.state_storage_dimension == 10_000_000
        @test estimate.common_basis_memory_estimate_bytes == 700_000_000
        @test estimate.work_units == 10_000_000 * target_size.krylov_iteration_limit + 2_000_000
        @test estimate.total_memory_bytes == 752_000_000
        @test Feasibility.resource_estimate(full; requires_common_basis_reconstruction = true).total_memory_bytes == 1_440_000_000
        budget = Feasibility.ResourceBudget(1_000_000_000; probe_id = "anonymous-probe")
        smokes = build(small).candidates
        calls = String[]
        selected = Feasibility.plan_execution(candidates, budget, inputs.request; smoke_candidates = smokes,
            run_smoke = (target, legal) -> begin
                push!(calls, target.candidate_id)
                prediction = Feasibility.resource_estimate(legal; requires_common_basis_reconstruction = true)
                Feasibility.SmokeMeasurement(; candidate_id = target.candidate_id,
                    implementation_identity = target.implementation_identity, environment_id = target.environment_id,
                    hamiltonian_identity = inputs.request.hamiltonian_identity, size_id = legal.size_id,
                    smallest_legal_size_verified = true, independent_check_passed = true, functional_test_passed = true,
                    elapsed_seconds = 0.01, peak_memory_bytes = prediction.total_memory_bytes,
                    estimated_memory_bytes = prediction.total_memory_bytes, estimated_work_units = prediction.work_units)
            end)
        @test calls == [sector.candidate_id]
        @test selected.selected_candidate_ids == [sector.candidate_id]
        @test selected.satisfied
        @test only(selected.selected).candidate.executability_state == :EXECUTABLE
        @test !Feasibility.evaluate_feasibility(sector, budget; request = inputs.request).feasible
        plan_relative = "lattice_numerics/work/anonymous/ed/anonymous-run/inputs/workflow_plan.toml"
        mkpath(dirname(joinpath(root, plan_relative)))
        Feasibility.write_workflow_plan!(root, plan_relative, selected, inputs.request)
        saved = only(filter(c -> c["candidate_id"] == sector.candidate_id,
            TOML.parsefile(joinpath(root, plan_relative))["method_selection"]["candidates"]))
        @test saved["sector_decomposition_id"] == sector.sector_decomposition_id
        @test saved["sector_decomposition_evidence"]["verification_source"] == proof.declaration["verification_source"]

        fallback(candidate_input = size; kwargs...) = only(filter(c -> c.method_family == "symmetry_resolved_lanczos",
            build(candidate_input; kwargs...).candidates))
        absent = fallback(target_size)
        @test absent.largest_working_dimension == 10_000_000 && !absent.sector_bound_verified
        @test !Feasibility.evaluate_feasibility(absent, budget; request = inputs.request).feasible
        @test fallback(merge(size, (; stored_state_count = 4))).largest_working_dimension == 10_000_000
        wider_runtime = deepcopy(capabilities)
        only(filter(r -> r["method_family"] == "symmetry_resolved_lanczos",
            wider_runtime["available_runtime_capabilities"]))["bytes_per_amplitude"] = 32
        @test fallback(; records = wider_runtime).largest_working_dimension == 10_000_000
        for mutate in (record -> record["largest_sector_dimension"] = 1,
            record -> record["largest_working_dimension"] = 1,
            record -> record["hamiltonian_identity"] = "another-H",
            record -> record["symmetry_evidence_sha256"] = repeat("0", 64),
            record -> record["common_basis_reconstruction_cost"]["memory_bytes"] = 0,
            record -> record["sector_bound_verified"] = false)
            changed = deepcopy(proof.declaration)
            mutate(changed["record"])
            conservative = fallback(merge(target_size, (; symmetry_decomposition = changed)))
            @test conservative.largest_working_dimension == conservative.largest_sector_dimension == 10_000_000
            @test !conservative.sector_bound_verified
        end
        # Mutating even the verified file cannot retain the original proof reference.
        bytes = read(proof.path)
        write(proof.path, String(bytes) * "\n")
        @test fallback().sector_decomposition_evidence["status"] == "DECOMPOSITION_PROOF_HASH_MISMATCH"
        write(proof.path, bytes)
        # Even a newly hashed receipt must satisfy the direct integer identities.
        for mutate in (record -> record["sector_dimensions"]["sector-1"] -= 1,
            record -> record["largest_working_dimension"] = 1)
            changed = deepcopy(proof.declaration)
            mutate(changed["record"])
            rewritten = deepcopy(proof.report)
            rewritten["data"]["checks"][1]["observed"] = deepcopy(changed["record"])
            write(proof.path, JSON3.write(rewritten))
            changed["verification_source"]["sha256"] = bytes2hex(sha256(read(proof.path)))
            @test fallback(merge(target_size, (; symmetry_decomposition = changed))).sector_decomposition_evidence["status"] ==
                "DECOMPOSITION_DIMENSIONS_INVALID"
        end
        write(proof.path, bytes)
        changed_report = deepcopy(proof.report)
        changed_report["implementation"]["implementation_id"] = sector.implementation_identity
        write(proof.path, JSON3.write(changed_report))
        same_checker = deepcopy(proof.declaration)
        same_checker["verification_source"]["sha256"] = bytes2hex(sha256(read(proof.path)))
        @test fallback(merge(target_size, (; symmetry_decomposition = same_checker))).sector_decomposition_evidence["status"] ==
            "DECOMPOSITION_NOT_INDEPENDENT"
        write(proof.path, bytes)
        rm(proof.path)
        @test fallback().largest_working_dimension == 10_000_000
    end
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
