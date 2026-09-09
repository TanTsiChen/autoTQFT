# Included once, inside NumericalSummaryCLITests. Both numerical stages execute
# generated source in a real isolated Julia subprocess; only stdlibs are used.
using TOML

const PLANNED_FEASIBILITY = SummaryReceiptValidatorHarness.LatticeNumericsHarness.Feasibility
const PLANNED_RUNTIME = SummaryReceiptValidatorHarness.LatticeNumericsHarness.RuntimeEnvironment

const ANONYMOUS_NUMERICAL_WORKER = raw"""
using LinearAlgebra, SHA, TOML

function main()
configuration = TOML.parsefile(ARGS[1])
model_text = read(configuration["snapshot_file"], String)
parameters = TOML.parse(only(match(r"```toml\n(.*?)\n```"s, model_text).captures))
shape = Int.(configuration["lattice_size"])
cell_count = prod(shape)
local_dimensions = Int.(parameters["local_dimensions"])
all(==(2), local_dimensions) || error("This generated occupation representation requires binary local spaces.")
coefficient_a, coefficient_b = Float64.(parameters["onsite_coefficients"])
interaction = Float64(parameters["interaction_coefficient"])
dimension = prod(local_dimensions)^cell_count
started = time_ns()
diagonal = zeros(Float64, dimension)
for basis_index in 0:(dimension - 1), cell in 0:(cell_count - 1)
    a = (basis_index >> (2cell)) & 1
    b = (basis_index >> (2cell + 1)) & 1
    diagonal[basis_index + 1] += coefficient_a * a + coefficient_b * b + interaction * a * b
end
representation = configuration["representation"]
if representation == "diagonal_occupation_basis"
    permutation = sortperm(diagonal)
    energies = diagonal[permutation]
    # H and each eigenvector are represented in the complete occupation basis.
    # Compute the eigenvalue residual directly on one basis vector at a time.
    residuals = Float64[]
    vector = zeros(Float64, dimension)
    for (index, state) in enumerate(permutation)
        fill!(vector, 0)
        vector[state] = 1
        push!(residuals, norm(diagonal .* vector - energies[index] .* vector))
    end
elseif representation == "dense_occupation_basis"
    matrix = Matrix(Diagonal(diagonal))
    eigensystem = eigen(Symmetric(matrix))
    energies = eigensystem.values
    residuals = [norm(matrix * eigensystem.vectors[:, i] - energies[i] * eigensystem.vectors[:, i])
        for i in eachindex(energies)]
else
    error("Unsupported generated representation.")
end
all(isfinite, energies) && maximum(residuals) <= configuration["residual_tolerance"] ||
    error("The numerical eigenvalue equation failed its residual test.")
independent_check = false
if configuration["phase"] == "smoke"
    # Independent tensor-product construction, not the occupation-index producer.
    occupation = Diagonal([0.0, 1.0])
    identity_site = Matrix{Float64}(I, 2, 2)
    cell_hamiltonian = coefficient_a * kron(identity_site, occupation) +
        coefficient_b * kron(occupation, identity_site) + interaction * kron(occupation, occupation)
    reference = zeros(Float64, dimension, dimension)
    for cell in 0:(cell_count - 1)
        reference += kron(Matrix{Float64}(I, 4^(cell_count - cell - 1), 4^(cell_count - cell - 1)),
            cell_hamiltonian, Matrix{Float64}(I, 4^cell, 4^cell))
    end
    reference_energies = eigvals(Symmetric(reference))
    norm(reference_energies - energies) <= configuration["residual_tolerance"] ||
        error("The independent small-system Hamiltonian disagrees with the generated implementation.")
    independent_check = true
end
elapsed = (time_ns() - started) / 1e9
result = Dict{String,Any}(
    "phase" => configuration["phase"], "execution_id" => configuration["execution_id"],
    "size_id" => configuration["size_id"], "lattice_size" => shape,
    "cell_count" => cell_count, "hilbert_dimension" => dimension,
    "candidate_id" => configuration["candidate_id"],
    "implementation_identity" => bytes2hex(sha256(read(@__FILE__))),
    "model_snapshot_sha256" => configuration["model_snapshot_sha256"],
    "environment_id" => configuration["environment_id"], "representation" => representation,
    "runtime_version" => string(VERSION),
    "runtime_lock_sha256" => bytes2hex(sha256(read(Base.project_file_manifest_path(Base.active_project())))),
    "method_family" => configuration["method_family"],
    "energies" => energies, "residuals" => residuals,
    "independent_check_passed" => independent_check,
    "elapsed_seconds" => elapsed, "peak_memory_bytes" => Int(Sys.maxrss()),
    "clustering_window" => parameters["clustering_window"],
)
open(ARGS[2], "w") do io
    TOML.print(io, result; sorted = true)
end
end

main()
"""

function write_planned_toml(path, value)
  mkpath(dirname(path))
  open(path, "w") do io
    TOML.print(io, value; sorted = true)
  end
end

function planned_environment_tree(root)
  environment_root = joinpath(root, "lattice_numerics", "environments")
  return Dict(relpath(joinpath(directory, name), environment_root) => bytes2hex(sha256(read(joinpath(directory, name))))
    for (directory, _, files) in walkdir(environment_root) for name in files)
end

function read_target_execution(path, candidate, model_identity)
  isfile(path) || throw(ArgumentError("The selected target calculation has not produced a result."))
  result = TOML.parsefile(path)
  result["phase"] == "target" || throw(ArgumentError("A smoke result cannot replace a target calculation."))
  result["size_id"] == candidate.size_id || throw(ArgumentError("The target result has the wrong size."))
  Tuple(result["lattice_size"]) == candidate.lattice_size || throw(ArgumentError("Target geometry differs from the selection."))
  result["candidate_id"] == candidate.candidate_id || throw(ArgumentError("The target did not use the selected candidate."))
  result["implementation_identity"] == candidate.implementation_identity ||
    throw(ArgumentError("The target did not execute the independently checked source."))
  result["environment_id"] == candidate.environment_id || throw(ArgumentError("The target environment differs from the selection."))
  result["model_snapshot_sha256"] == model_identity || throw(ArgumentError("The target used a different Hamiltonian."))
  result["representation"] == candidate.representation || throw(ArgumentError("The target representation differs from the selection."))
  result["method_family"] == candidate.method_family || throw(ArgumentError("The target method differs from the selection."))
  result["hilbert_dimension"] == candidate.full_hilbert_dimension || throw(ArgumentError("The target used the wrong Hilbert space."))
  return result
end

function execute_anonymous_plan(; repository_root, run_root, snapshot, model_identity)
  input_root = joinpath(repository_root, split(run_root, '/')..., "inputs")
  generated_root = joinpath(repository_root, split(run_root, '/')..., "generated")
  mkpath(generated_root)
  worker_path = joinpath(generated_root, "diagonalization.jl")
  write(worker_path, ANONYMOUS_NUMERICAL_WORKER)
  implementation_identity = bytes2hex(sha256(read(worker_path)))
  snapshot_file = joinpath(repository_root, split(snapshot["artifact"]["data"]["snapshot_path"], '/')...)
  model_text = read(snapshot_file, String)
  parameters = TOML.parse(only(match(r"```toml\n(.*?)\n```"s, model_text).captures))
  # The run request fixes production geometry. Minimum legal geometry comes
  # from the normalized physical input, never a model-name dispatch table.
  workflow_request_path = joinpath(input_root, "numerical_request.toml")
  write_planned_toml(workflow_request_path, Dict(
    "target_lattice_size" => [2, 2], "target_size_id" => "size.anonymous",
    "unrequested_lattice_size" => [3, 3], "unrequested_size_id" => "size.unrequested",
    "requested_observables" => ["lowest_eigenvalues"], "residual_tolerance" => 1e-12,
  ))
  configuration = TOML.parsefile(workflow_request_path)
  minimum_shape = Tuple(Int.(parameters["minimum_lattice_size"]))
  target_shape = Tuple(Int.(configuration["target_lattice_size"]))
  local_dimension = prod(Int.(parameters["local_dimensions"]))
  onsite_diagonal = all(==(2), parameters["local_dimensions"]) &&
    length(parameters["onsite_coefficients"]) == length(parameters["local_dimensions"])
  @test onsite_diagonal
  target_dimension = local_dimension^prod(target_shape)
  # A fresh stdlib process observation includes interpreter/library
  # memory. The explicit user test budget separates the two array costs while
  # leaving wide headroom above the independently measured child RSS.
  probe_root = joinpath(repository_root, "lattice_numerics", "resources", "local", "integration", "probe")
  mkpath(probe_root)
  probe_code = "using LinearAlgebra, TOML; eigvals(Symmetric([2.0 1.0; 1.0 2.0])); TOML.print(stdout, Dict(\"peak_memory_bytes\" => Int(Sys.maxrss())); sorted=true)"
  probe_command = `$(Base.julia_cmd()) --startup-file=no --history-file=no -e $probe_code`
  probe_environment = Dict("JULIA_LOAD_PATH" => "@stdlib", "JULIA_DEPOT_PATH" => joinpath(probe_root, "depot"))
  probe = TOML.parse(read(addenv(probe_command, probe_environment), String))
  runtime_memory = BigInt(probe["peak_memory_bytes"]) * 2
  dense_arrays = BigInt(8) * (2big(target_dimension)^2 + 8target_dimension)
  user_test_budget = runtime_memory + dense_arrays ÷ 2
  # Match the repository resource probe's machine-capacity semantics. The
  # separate explicit user limit remains the tighter admission constraint.
  machine_memory = BigInt(Sys.total_memory())
  write_planned_toml(joinpath(probe_root, "resource_probe.toml"), merge(probe, Dict(
    "runtime_overhead_factor" => 2, "runtime_overhead_bytes" => string(runtime_memory),
    "machine_capacity_bytes" => string(machine_memory),
    "user_test_budget_bytes" => string(user_test_budget),
    "user_test_budget_derivation" => "Twice the independent stdlib process RSS plus half the dense target array estimate.",
  )))
  request = PLANNED_FEASIBILITY.CapabilityRequest(
    hamiltonian_identity = model_identity, hamiltonian_term_count = 3prod(target_shape),
    requested_observables = configuration["requested_observables"],
    verified_physical_capabilities = onsite_diagonal ? ["diagonal_occupation_terms"] : String[],
    requested_size_ids = [configuration["target_size_id"]], allow_local_package_install = true,
  )
  budget = PLANNED_FEASIBILITY.ResourceBudget(machine_memory;
    probe_id = "integration-memory-probe", user_memory_limit_bytes = user_test_budget)
  function candidate(size_id, shape, representation)
    dimension = BigInt(local_dimension)^prod(shape)
    dense = representation == "dense_occupation_basis"
    arrays = dense ? 8 * (2dimension^2 + 8dimension) : 8 * (8dimension)
    work = dense ? dimension^3 : dimension^2 + dimension * (prod(shape) + ndigits(dimension; base = 2))
    PLANNED_FEASIBILITY.FeasibilityCandidate(size_id, shape;
      candidate_id = "$(size_id).$(dense ? "dense" : "diagonal")", particle_count = 0,
      shape_family = "anonymous-square", commensurability_class = "onsite",
      shortest_noncontractible_cycle = minimum(shape), full_hilbert_dimension = dimension,
      largest_sector_dimension = dimension, largest_working_dimension = dimension,
      krylov_vector_count = 1, stored_state_count = 0, krylov_iteration_limit = 1,
      uses_krylov_basis = false,
      bytes_per_amplitude = 8, fixed_overhead_bytes = runtime_memory,
      method_family = "full diagonalization", implementation_source = :run_local_generated,
      implementation_identity, environment_id = "anonymous-stdlib", representation,
      resource_strategy = dense ? :direct : :equivalent_representation,
      implementation_available = false,
      supports_common_basis_reconstruction = true,
      supports_requested_observables = configuration["requested_observables"],
      required_physical_capabilities = dense ? String[] : ["diagonal_occupation_terms"],
      memory_estimate = runtime_memory + arrays, work_estimate = work,
      estimate_source = "derived_complete_algorithm_arrays_and_observed_runtime",
      estimate_derivation = dense ?
        "Twice the independently observed runtime memory plus two D by D Float64 matrices and eight D-element work arrays; dense diagonalization work D cubed." :
        "Twice the independently observed runtime memory plus eight D-element Float64/integer work arrays for occupation energies, sorting, and sequential residual vectors; work D squared for all residuals plus D times (cell count plus log2(D)).",
    )
  end
  candidates = [candidate(configuration["target_size_id"], target_shape, representation)
    for representation in ["dense_occupation_basis", "diagonal_occupation_basis"]]
  push!(candidates, candidate(configuration["unrequested_size_id"],
    Tuple(configuration["unrequested_lattice_size"]), "diagonal_occupation_basis"))
  smokes = [candidate("size.smoke", minimum_shape, representation)
    for representation in ["dense_occupation_basis", "diagonal_occupation_basis"]]
  environment_specification = PLANNED_RUNTIME.RuntimeEnvironmentSpec(
    profile_id = "integration", environment_id = "anonymous-stdlib", language = :julia,
    required_capabilities = ["Hermitian full diagonalization and residual evaluation"],
    packages = Dict{String,String}(), import_test = "using LinearAlgebra, SHA, TOML",
    functional_test = "using LinearAlgebra; A = [2.0 1.0; 1.0 2.0]; F = eigen(Symmetric(A)); @assert F.values ≈ [1.0, 3.0]; @assert norm(A * F.vectors - F.vectors * Diagonal(F.values)) < 1e-12",
  )
  runtime_path = PLANNED_RUNTIME.runtime_environment_path(repository_root, environment_specification)
  phases = String[]
  prepared = Ref{Any}(nothing)
  function prepare_environment(target, physical_request)
    push!(phases, "prepare:$(target.candidate_id)")
    # This workflow needs only Julia's shipped stdlibs. Declare their empty
    # isolated environment directly; no package-manager installation is needed
    # or authorized here. Reuse still requires real import and functional tests.
    physical_request.allow_local_package_install || error("Local environment declaration was not authorized.")
    write_planned_toml(joinpath(runtime_path, "Project.toml"), Dict("deps" => Dict{String,String}()))
    write_planned_toml(joinpath(runtime_path, "environment_request.toml"), Dict(
      "language" => "julia", "packages" => Dict{String,String}(),
      "required_capabilities" => environment_specification.required_capabilities,
    ))
    prepared[] = PLANNED_RUNTIME.prepare_runtime_environment(environment_specification;
      repository_root, allow_local_package_install = false)
    prepared[]["status"] == "AVAILABLE" || error("Stdlib environment preparation failed: $(prepared[])")
    return prepared[]
  end
  result_root = joinpath(repository_root, split(run_root, '/')..., "scratch", "executions")
  function execute_numerical(target, shape_candidate, phase)
    push!(phases, "$(phase):$(target.candidate_id)")
    result_path = joinpath(result_root, "$(phase).toml")
    command_request = Dict{String,Any}(
      "phase" => phase, "execution_id" => "$(phase).$(shape_candidate.size_id)",
      "size_id" => shape_candidate.size_id, "lattice_size" => collect(shape_candidate.lattice_size),
      "candidate_id" => target.candidate_id, "snapshot_file" => snapshot_file,
      "model_snapshot_sha256" => model_identity, "environment_id" => target.environment_id,
      "representation" => target.representation, "method_family" => target.method_family,
      "residual_tolerance" => configuration["residual_tolerance"],
    )
    request_path = joinpath(result_root, "$(phase)-request.toml")
    write_planned_toml(request_path, command_request)
    command = `$(Base.julia_cmd()) --startup-file=no --history-file=no --project=$runtime_path $worker_path $request_path $result_path`
    environment = Dict("JULIA_DEPOT_PATH" => joinpath(runtime_path, "depot"),
      "JULIA_LOAD_PATH" => "@:@stdlib", "JULIA_PKG_OFFLINE" => "true",
      "TMPDIR" => joinpath(runtime_path, "tmp"))
    log_path = joinpath(result_root, "$(phase).log")
    process = open(log_path, "w") do io
      run(pipeline(ignorestatus(addenv(command, environment)); stdout = io, stderr = io))
    end
    success(process) || error("Numerical $(phase) subprocess failed: $(read(log_path, String))")
    return TOML.parsefile(result_path)
  end
  function run_smoke(target, smallest)
    result = execute_numerical(target, smallest, "smoke")
    estimate = PLANNED_FEASIBILITY.resource_estimate(smallest)
    PLANNED_FEASIBILITY.SmokeMeasurement(
      candidate_id = target.candidate_id, implementation_identity = result["implementation_identity"],
      environment_id = result["environment_id"], hamiltonian_identity = result["model_snapshot_sha256"],
      size_id = result["size_id"], smallest_legal_size_verified = smallest.lattice_size == minimum_shape,
      independent_check_passed = result["independent_check_passed"],
      functional_test_passed = maximum(result["residuals"]) <= configuration["residual_tolerance"],
      elapsed_seconds = result["elapsed_seconds"], peak_memory_bytes = BigInt(result["peak_memory_bytes"]),
      estimated_memory_bytes = estimate.total_memory_bytes, estimated_work_units = estimate.work_units,
    )
  end
  workflow_plan_path = "$(run_root)/inputs/workflow_plan.toml"
  selection = PLANNED_FEASIBILITY.plan_execution(candidates, budget, request;
    smoke_candidates = smokes, run_smoke, prepare_environment, workflow_plan_path, repository_root)
  if !selection.satisfied
    smoke_log_path = joinpath(result_root, "smoke.log")
    smoke_log = isfile(smoke_log_path) ? read(smoke_log_path, String) : "No numerical subprocess started."
    error("The requested target could not be selected: $(selection.decisions). Execution details: $(selection.execution_attempts). Numerical log: $(smoke_log)")
  end
  selected = only(selection.selected)
  target = selected.candidate
  target_result_path = joinpath(result_root, "target.toml")
  @test_throws ArgumentError read_target_execution(target_result_path, target, model_identity)
  @test_throws ArgumentError read_target_execution(joinpath(result_root, "smoke.toml"), target, model_identity)
  execute_numerical(target, target, "target")
  result = read_target_execution(target_result_path, target, model_identity)
  return (
    energies = result["energies"], residuals = result["residuals"],
    lattice_size = Tuple(result["lattice_size"]), implementation_id = "anonymous-diagonalization",
    implementation_hash = result["implementation_identity"], environment_id = result["environment_id"],
    environment_declaration_path = selected.environment_preparation["declaration_path"],
    method_family = result["method_family"], clustering_window = result["clustering_window"],
    estimate = selected.estimate, selection, phases, workflow_plan_path, runtime_path,
    preparation = prepared[], target_result_path, result_root, configuration,
  )
end

@testset "anonymous planning prepares software, validates smoke, executes target, and reports" begin
  mktempdir() do root
    prepare_identity_test_repository(root)
    environment_tree_before = planned_environment_tree(root)
    chain = complete_summary_chain(root; execution_driver = execute_anonymous_plan)
    execution = chain.execution
    selection = execution.selection
    @test selection.selected_size_ids == [execution.configuration["target_size_id"]]
    @test selection.selected_candidate_ids == ["size.anonymous.diagonal"]
    dense = only(filter(record -> record.candidate_id == "size.anonymous.dense", selection.evaluated))
    @test !dense.feasible
    @test any(check -> check.check_id == :memory && check.status == :fail, dense.checks)
    @test :outside_requested_sizes in only(filter(record -> record.size_id == "size.unrequested", selection.decisions)).reasons
    @test execution.phases == ["prepare:size.anonymous.diagonal", "smoke:size.anonymous.diagonal", "target:size.anonymous.diagonal"]
    @test execution.preparation["import_test"] == execution.preparation["functional_test"] == "PASS"
    @test isempty(execution.preparation["package_versions"])
    @test occursin(joinpath("resources", "local", "integration", "runtime_envs"), execution.runtime_path)
    @test !isabspath(execution.environment_declaration_path)
    @test execution.environment_declaration_path == "lattice_numerics/environments/runtime/Project.toml"
    declaration_file = joinpath(root, split(execution.environment_declaration_path, '/')...)
    runtime_project = joinpath(execution.runtime_path, "Project.toml")
    @test declaration_file != runtime_project
    @test read(declaration_file) == read(joinpath(REPOSITORY_ROOT, split(execution.environment_declaration_path, '/')...))
    @test TOML.parsefile(runtime_project) == Dict("deps" => Dict{String,String}())
    @test planned_environment_tree(root) == environment_tree_before
    @test !ispath(joinpath(root, "lattice_numerics", "environments", execution.environment_id))
    @test execution.preparation["environment_id"] == only(selection.selected).candidate.environment_id
    for binding in values(chain.bindings)
      binding["artifact"]["artifact_type"] == "model-snapshot-v1" && continue
      @test binding["artifact"]["environment"] == Dict(
        "environment_id" => execution.environment_id,
        "declaration_path" => execution.environment_declaration_path,
      )
    end
    preparation_log = TOML.parsefile(joinpath(execution.runtime_path, "preparation.toml"))
    @test [command["stage"] for command in only(preparation_log["attempts"])["commands"]] ==
      ["import_test", "functional_smoke", "runtime_version", "package_versions", "lock_verification"]
    @test all(command["exit_code"] == 0 for command in only(preparation_log["attempts"])["commands"])
    @test !any(occursin("Pkg.add", join(command["command"], " ")) for command in only(preparation_log["attempts"])["commands"])
    plan = TOML.parsefile(joinpath(root, split(execution.workflow_plan_path, '/')...))["method_selection"]
    @test plan["selected_candidate_ids"] == selection.selected_candidate_ids
    chosen_record = only(filter(record -> record["selected"], plan["candidates"]))
    resolution = plan["runtime_resolutions"][execution.environment_id]
    @test resolution == execution.preparation == chosen_record["environment_preparation"]
    @test resolution == only(selection.selected).environment_preparation
    @test resolution["runtime_version"] == string(VERSION)
    @test resolution["package_versions"] == execution.preparation["package_versions"]
    @test resolution["lock_file"] == "Manifest.toml"
    @test resolution["lock_sha256"] == bytes2hex(sha256(read(joinpath(execution.runtime_path, "Manifest.toml"))))
    @test resolution["import_test"] == resolution["functional_test"] == "PASS"
    @test !occursin(root, sprint(TOML.print, resolution))
    @test chosen_record["smoke_test"]["size_id"] == "size.smoke"
    @test chosen_record["smoke_test"]["independent_check_passed"]
    @test chosen_record["smoke_test"]["implementation_identity"] == execution.implementation_hash
    @test parse(BigInt, chosen_record["smoke_test"]["peak_memory_bytes"]) > 0
    @test chosen_record["smoke_test"]["elapsed_seconds"] > 0
    target_data = TOML.parsefile(execution.target_result_path)
    smoke_data = TOML.parsefile(joinpath(execution.result_root, "smoke.toml"))
    @test target_data["execution_id"] != smoke_data["execution_id"]
    @test target_data["runtime_version"] == smoke_data["runtime_version"] == resolution["runtime_version"]
    @test target_data["runtime_lock_sha256"] == smoke_data["runtime_lock_sha256"] == resolution["lock_sha256"]
    @test target_data["hilbert_dimension"] > smoke_data["hilbert_dimension"]
    @test length(chain.bindings["spectrum.anonymous"]["artifact"]["data"]["energies"]) == target_data["hilbert_dimension"]
    @test chain.bindings["spectrum.anonymous"]["artifact"]["data"]["energies"] == target_data["energies"]
    @test chain.bindings["spectrum.anonymous"]["artifact"]["implementation"]["source_sha256"] ==
      only(selection.selected).candidate.implementation_identity
    @test chain.bindings["spectrum.anonymous"]["artifact"]["environment"]["environment_id"] ==
      only(selection.selected).candidate.environment_id
    @test chain.q == 11
    @test chain.width / chain.gap == 2.0
    @test chain.model_identity != chain.bindings["model.anonymous"]["sha256"]
    summary_relative = "$(chain.run_root)/outputs/summary/numerical_validation_summary.json"
    markdown_relative = "$(chain.run_root)/outputs/summary/numerical_validation_summary.md"
    summary_path = joinpath(root, split(summary_relative, '/')...)
    markdown_path = joinpath(root, split(markdown_relative, '/')...)
    request_path = joinpath(root, "planned-summary-request.json")
    write_json_fixture(request_path, chain.request)
    run_test_cli(SUMMARY_ASSEMBLER_CLI, [request_path, summary_path])
    SummaryReceiptValidatorHarness.run_validator(summary_path; repository_root = root)
    summary = JSON3.read(read(summary_path, String), Dict{String,Any})
    record = only(summary["data"]["ground_state_degeneracy"]["per_size"])
    @test record["degeneracy"] == chain.q
    @test record["splitting_to_gap_ratio"] == chain.width / chain.gap
    render_request = Dict{String,Any}(
      "summary" => summary, "source_summary_file" => summary_path,
      "source_summary_path" => summary_relative, "source_summary_sha256" => bytes2hex(sha256(read(summary_path))),
      "output_markdown_path" => markdown_relative,
    )
    renderer_request_path = joinpath(root, "planned-render-request.json")
    write_json_fixture(renderer_request_path, render_request)
    run_test_cli(SUMMARY_RENDERER_CLI, [renderer_request_path, markdown_path])
    markdown = read(markdown_path, String)
    @test occursin("Numerical method: Full diagonalization", markdown)
    @test occursin("| 2 × 2 | 11 | 2", markdown)
    @test occursin("δ/Δ", markdown)
    @test !occursin("specific algorithm was not recorded", markdown)
    @test !occursin("No ground-state result was available", markdown)
    @test planned_environment_tree(root) == environment_tree_before
  end
end
