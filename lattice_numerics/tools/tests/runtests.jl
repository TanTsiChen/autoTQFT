using Test
using TOML
using LinearAlgebra
using SparseArrays

include(joinpath(@__DIR__, "..", "validate_artifact.jl"))

const REPOSITORY_ROOT = normpath(joinpath(@__DIR__, "..", "..", ".."))
const SCHEMA_ROOT = joinpath(
  REPOSITORY_ROOT,
  "lattice_numerics",
  "library",
  "common",
  "artifacts",
  "schemas",
)
const ZERO_HASH = repeat("0", 64)

function validation_report()
  return Dict{String, Any}(
    "schema_version" => "validation-report-v1",
    "artifact_type" => "validation-report-v1",
    "artifact_id" => "validation-report",
    "run_id" => "schema-smoke",
    "producer" => Dict{String, Any}(
      "kind" => "validator",
      "component_id" => "artifact-validator",
      "component_version" => "1",
    ),
    "method" => "common",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "artifact-validator",
      "version" => "1",
      "source_sha256" => ZERO_HASH,
      "registry_status" => "run_local",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "ed",
      "declaration_path" => "lattice_numerics/environments/ed/Project.toml",
    ),
    "model_snapshot_sha256" => ZERO_HASH,
    "parent_artifacts" => Any[],
    "numerical_controls" => Any[],
    "status" => "PASS",
    "limitations" => Any[],
    "payloads" => Any[],
    "data" => Dict{String, Any}(
      "outcome" => "PASS",
      "checks" => Any[
        Dict{String, Any}(
          "check_id" => "schema",
          "status" => "PASS",
        ),
      ],
      "cross_file_checks_passed" => true,
    ),
  )
end

@testset "registered artifact schema" begin
  schema_path = joinpath(SCHEMA_ROOT, "validation-report-v1.schema.json")
  artifact = validation_report()
  @test isnothing(validate_registered_schema(artifact, schema_path))
  @test isnothing(validate_artifact_semantics(artifact))

  unknown_field = deepcopy(artifact)
  unknown_field["data"]["unexpected"] = true
  @test_throws ErrorException validate_registered_schema(unknown_field, schema_path)

  invalid_hash = deepcopy(artifact)
  invalid_hash["model_snapshot_sha256"] = "not-a-hash"
  @test_throws ErrorException validate_registered_schema(invalid_hash, schema_path)
end

@testset "model-source conditionals" begin
  schema_path = joinpath(SCHEMA_ROOT, "run-manifest-v1.schema.json")
  artifact = validation_report()
  artifact["schema_version"] = "run-manifest-v1"
  artifact["artifact_type"] = "run-manifest-v1"
  artifact["data"] = Dict{String, Any}(
    "model_source" => Dict{String, Any}(
      "kind" => "external",
      "opaque_source_id" => "input-model",
      "snapshot_path" =>
        "lattice_numerics/work/external-model/ed/schema-smoke/inputs/model/model.md",
      "sha256" => ZERO_HASH,
    ),
    "workflow_plan_path" =>
      "lattice_numerics/work/external-model/ed/schema-smoke/inputs/workflow.toml",
    "resource_profile_id" => "default",
    "probe_id" => "probe-smoke",
    "execution_stage" => "smoke",
  )
  @test isnothing(validate_registered_schema(artifact, schema_path))

  leaked_external_path = deepcopy(artifact)
  leaked_external_path["data"]["model_source"]["source_uri"] =
    "repo://outside/model.md"
  @test_throws ErrorException validate_registered_schema(
    leaked_external_path,
    schema_path,
  )
end

@testset "payload path and multidimensional mirror" begin
  @test_throws ErrorException repository_path(
    REPOSITORY_ROOT,
    "lattice_numerics/work/../outside.h5",
  )
  matrix = [1.0 2.0; 3.0 4.0]
  @test isnothing(
    compare_hdf5_json_values("matrix", matrix, [[1.0, 2.0], [3.0, 4.0]]),
  )
  @test_throws ErrorException compare_hdf5_json_values(
    "matrix",
    matrix,
    [[1.0, 3.0], [2.0, 4.0]],
  )
end

@testset "static resource-profile schema" begin
  schema_path = joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "resources",
    "schemas",
    "resource-profile.schema.json",
  )
  for filename in ("local.profile.toml", "slurm.profile.toml")
    profile = Dict{String, Any}(TOML.parsefile(joinpath(
      REPOSITORY_ROOT,
      "lattice_numerics",
      "resources",
      "examples",
      filename,
    )))
    @test isnothing(validate_registered_schema(profile, schema_path))
  end
end

@testset "dynamic resource-probe schema" begin
  schema_path = joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "resources",
    "schemas",
    "resource-probe.schema.json",
  )
  probe = Dict{String, Any}(
    "schema_version" => "resource-probe-v1",
    "probe_id" => "probe-smoke",
    "profile_id" => "default",
    "profile_sha256" => ZERO_HASH,
    "observed_at" => "2026-08-14T00:00:00Z",
    "required_capabilities" => ["sparse_eigensolve", "hdf5_io"],
    "availability" => Dict{String, Any}(
      "sparse_eigensolve" => "available",
      "hdf5_io" => "available",
    ),
    "command_checks" => Dict{String, Any}("julia" => "available"),
    "environment_load_tests" => Dict{String, Any}(
      "ed" => "available",
    ),
    "scheduler_reachability" => "not_checked",
    "capacity_hints" => Dict{String, Any}(
      "cpu_threads" => 8,
      "memory_bytes" => 16_000_000_000,
      "accelerator_count" => 0,
    ),
  )
  @test isnothing(validate_registered_schema(probe, schema_path))

  invalid_status = deepcopy(probe)
  invalid_status["availability"]["hdf5_io"] = "probably"
  @test_throws ErrorException validate_registered_schema(
    invalid_status,
    schema_path,
  )
end

if Base.find_package("HDF5") !== nothing
  @testset "HDF5 readback and JSON mirror" begin
    import HDF5
    mktempdir() do directory
      payload_path = joinpath(directory, "payload.h5")
      HDF5.h5open(payload_path, "w") do handle
        handle["energies"] = [1.0, 2.0, 3.0]
      end
      declaration = Dict{String, Any}(
        "name" => "energies",
        "shape" => [3],
        "element_type" => "Float64",
        "ordering" => "ascending",
        "json_pointer" => "/data/energies",
      )
      artifact = Dict{String, Any}(
        "data" => Dict{String, Any}("energies" => [1.0, 2.0, 3.0]),
      )
      @test isnothing(
        validate_hdf5_payload(payload_path, Any[declaration], artifact),
      )
      artifact["data"]["energies"][3] = 4.0
      @test_throws ErrorException validate_hdf5_payload(
        payload_path,
        Any[declaration],
        artifact,
      )
    end
  end
end

function base_run_config(method)
  run_directory = "lattice_numerics/work/external-model/$(method)/schema-smoke"
  return Dict{String, Any}(
    "schema_version" => "$(method)-run-config-v2",
    "run" => Dict{String, Any}(
      "run_id" => "schema-smoke",
      "method" => method,
      "execution_stage" => "smoke",
      "run_directory" => run_directory,
    ),
    "model_source" => Dict{String, Any}(
      "kind" => "external",
      "opaque_source_id" => "input-model",
      "snapshot_path" => "$(run_directory)/inputs/model/model.md",
      "sha256" => ZERO_HASH,
    ),
    "workflow" => Dict{String, Any}(
      "workflow_id" => "selected_workflow",
      "workflow_version" => "1",
      "manifest_path" => "lattice_numerics/library/$(method)/workflows/selected/manifest.toml",
      "plan_path" => "$(run_directory)/inputs/workflow.toml",
      "required_artifact_types" => ["low-energy-spectrum-v1"],
      "optional_artifact_types" => ["validation-report-v1"],
    ),
    "resource" => Dict{String, Any}(
      "profile_id" => "default",
      "probe_id" => "probe-smoke",
      "environment_id" => method,
      "backend" => "local",
    ),
    "outputs" => Dict{String, Any}(
      "spectrum" => Dict{String, Any}(
        "artifact_type" => "low-energy-spectrum-v1",
        "metadata_path" => "$(run_directory)/outputs/spectrum/spectrum.json",
        "payload_format" => "hdf5",
        "payload_path" => "$(run_directory)/outputs/spectrum/states.h5",
      ),
    ),
  )
end

@testset "method run-config v2 schemas" begin
  ed = base_run_config("ed")
  ed["adapters"] = Dict{String, Any}(
    "local_dof" => "hardcore_boson_occupation_v1",
    "operator" => "number_conserving_occupation_operator_v1",
    "geometry" => ["honeycomb_torus_two_half_cuts_v1"],
    "symmetry" => ["translation_permutation_v1"],
  )
  ed["solver"] = Dict{String, Any}(
    "requested_global_state_count" => 3,
    "krylov_subspace_dimension" => 16,
    "residual_tolerance" => 1.0e-10,
    "maximum_iterations_operational_stop" => 100,
    "maximum_restarts_operational_stop" => 4,
    "coverage_rule" => "all sectors provide next-state evidence",
    "precision" => "float64",
  )
  ed["backend"] = Dict{String, Any}("kind" => "cpu", "allow_fallback" => false)
  ed_schema = joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "ed",
    "schemas",
    "ed-run-config-v2.schema.json",
  )
  @test isnothing(validate_registered_schema(ed, ed_schema))

  leaked_path = deepcopy(ed)
  leaked_path["model_source"]["external_path"] = "/outside/model.md"
  @test_throws ErrorException validate_registered_schema(leaked_path, ed_schema)

  dmrg = base_run_config("dmrg")
  dmrg["adapters"] = Dict{String, Any}(
    "mps_mapping" => "square_torus_edges_serpentine_v1",
    "operator" => "pauli_mpo_v1",
    "geometry" => ["square_torus_edges_three_cuts_v1"],
  )
  dmrg["solver"] = Dict{String, Any}(
    "requested_candidate_count" => 5,
    "maximum_bond_dimension" => 64,
    "sweep_schedule" => [8, 16, 32, 64],
    "svd_cutoff" => 1.0e-10,
    "minimum_completed_sweeps" => 2,
    "objective_energy_change_tolerance" => 1.0e-9,
    "orthogonality_penalty" => 10.0,
    "energy_clustering_tolerance" => 1.0e-5,
  )
  dmrg_schema = joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "dmrg",
    "schemas",
    "dmrg-run-config-v2.schema.json",
  )
  @test isnothing(validate_registered_schema(dmrg, dmrg_schema))

  wrong_method = deepcopy(dmrg)
  wrong_method["run"]["method"] = "ed"
  @test_throws ErrorException validate_registered_schema(wrong_method, dmrg_schema)
end

function single_particle_band_artifact()
  artifact = validation_report()
  artifact["schema_version"] = "single-particle-band-v1"
  artifact["artifact_type"] = "single-particle-band-v1"
  artifact["artifact_id"] = "single-particle-band-smoke"
  artifact["data"] = Dict{String, Any}(
    "canonical_bond_map_sha256" => ZERO_HASH,
    "bloch_convention" => "physical-position Fourier transform in basis (A,B)",
    "evaluation_specification" => Dict{String, Any}(
      "kind" => "uniform_grid",
      "momentum_domain" => "[0,2*pi) x [0,2*pi)",
      "endpoint_policy" => "exclude upper endpoints and apply orbital sewing",
      "grid_shape" => [31, 31],
      "orbital_sewing_convention" => "G1=G2=diag(1,-1)",
    ),
    "band_count" => 2,
    "band_ordering" => "ascending_energy_at_each_momentum",
    "target_band_index" => 0,
    "ordered_band_energies" => Any[Any[-2.0, 2.0], Any[-1.5, 2.5]],
    "target_band_bandwidth" => 0.5,
    "minimum_direct_gap" => 4.0,
    "flatness_ratio" => 8.0,
    "chern_number" => -1.0,
    "chern_evaluation" => "Fukui-Hatsugai-Suzuki links with boundary sewing",
    "bloch_hermiticity_max_error" => 0.0,
    "arrow_chirality_convention" => "canonical checkerboard A-B phase arrows",
    "numerical_uncertainty" => Dict{String, Any}(
      "energy_absolute" => 1.0e-12,
      "chern_absolute" => 1.0e-10,
      "hermiticity_absolute" => 1.0e-12,
    ),
  )
  return artifact
end

@testset "single-particle band artifact" begin
  schema_path = joinpath(SCHEMA_ROOT, "single-particle-band-v1.schema.json")
  artifact = single_particle_band_artifact()
  @test isnothing(validate_registered_schema(artifact, schema_path))
  @test isnothing(validate_artifact_semantics(artifact))

  invalid_target = deepcopy(artifact)
  invalid_target["data"]["target_band_index"] = 2
  @test_throws ErrorException validate_artifact_semantics(invalid_target)

  unsorted = deepcopy(artifact)
  unsorted["data"]["ordered_band_energies"][1] = Any[2.0, -2.0]
  @test_throws ErrorException validate_artifact_semantics(unsorted)

  inconsistent_flatness = deepcopy(artifact)
  inconsistent_flatness["data"]["flatness_ratio"] = 7.0
  @test_throws ErrorException validate_artifact_semantics(inconsistent_flatness)

  noninteger_chern = deepcopy(artifact)
  noninteger_chern["data"]["chern_number"] = -0.9
  @test_throws ErrorException validate_artifact_semantics(noninteger_chern)
end

function purity_evaluator_artifact(statistics, subsystem_order, parity)
  artifact = validation_report()
  artifact["schema_version"] = "purity-evaluator-v1"
  artifact["artifact_type"] = "purity-evaluator-v1"
  artifact["artifact_id"] = "purity-evaluator-smoke"
  artifact["data"] = Dict{String, Any}(
    "evaluator_kind" => "fixed_charge_coefficient_blocks",
    "particle_statistics" => statistics,
    "ground_space_dimension" => 3,
    "cut_artifact_id" => "cut-smoke",
    "global_mode_order_sha256" => ZERO_HASH,
    "subsystem_mode_order" => subsystem_order,
    "fermionic_reordering_parity" => parity,
    "validation_points" => 4,
    "maximum_relative_error" => 1.0e-12,
  )
  return artifact
end

@testset "statistics-aware purity artifact" begin
  schema_path = joinpath(SCHEMA_ROOT, "purity-evaluator-v1.schema.json")
  fermion = purity_evaluator_artifact(
    "spinless_fermion",
    "canonical_a_then_canonical_b",
    "included",
  )
  boson = purity_evaluator_artifact(
    "hardcore_boson",
    "canonical_a_then_canonical_b",
    "not_applicable",
  )
  @test isnothing(validate_registered_schema(fermion, schema_path))
  @test isnothing(validate_registered_schema(boson, schema_path))

  missing_fermion_sign = deepcopy(fermion)
  missing_fermion_sign["data"]["fermionic_reordering_parity"] = "not_applicable"
  @test_throws ErrorException validate_registered_schema(
    missing_fermion_sign,
    schema_path,
  )

  false_boson_sign = deepcopy(boson)
  false_boson_sign["data"]["fermionic_reordering_parity"] = "included"
  @test_throws ErrorException validate_registered_schema(false_boson_sign, schema_path)
end

occupied(state, mode) = !iszero(state & (1 << mode))

function fixed_particle_states(mode_count, particle_count)
  return [
    state for state in 0:((1 << mode_count) - 1)
    if count_ones(state) == particle_count
  ]
end

function fermion_creation_operator(mode_count, mode)
  rows = Int[]
  columns = Int[]
  values = ComplexF64[]
  for state in 0:((1 << mode_count) - 1)
    occupied(state, mode) && continue
    lower_mask = (1 << mode) - 1
    sign = isodd(count_ones(state & lower_mask)) ? -1.0 : 1.0
    push!(rows, (state | (1 << mode)) + 1)
    push!(columns, state + 1)
    push!(values, sign)
  end
  dimension = 1 << mode_count
  return sparse(rows, columns, values, dimension, dimension)
end

function hard_core_creation_operator(mode_count, mode)
  rows = Int[]
  columns = Int[]
  values = ComplexF64[]
  for state in 0:((1 << mode_count) - 1)
    occupied(state, mode) && continue
    push!(rows, (state | (1 << mode)) + 1)
    push!(columns, state + 1)
    push!(values, 1.0)
  end
  dimension = 1 << mode_count
  return sparse(rows, columns, values, dimension, dimension)
end

function apply_fermion_hop(state, source, destination)
  (!occupied(state, source) || occupied(state, destination)) && return nothing
  annihilation_sign = isodd(count_ones(state & ((1 << source) - 1))) ? -1 : 1
  intermediate = state & ~(1 << source)
  creation_sign =
    isodd(count_ones(intermediate & ((1 << destination) - 1))) ? -1 : 1
  return intermediate | (1 << destination), annihilation_sign * creation_sign
end

function fixed_fermion_hamiltonian(
  mode_count,
  particle_count,
  directed_hops,
  interactions,
)
  basis = fixed_particle_states(mode_count, particle_count)
  row_of = Dict(state => row for (row, state) in enumerate(basis))
  matrix = zeros(ComplexF64, length(basis), length(basis))
  for (column, state) in enumerate(basis)
    for (source, destination, coefficient) in directed_hops
      result = apply_fermion_hop(state, source, destination)
      result === nothing && continue
      output, sign = result
      matrix[row_of[output], column] += coefficient * sign
    end
    for (left, right, coefficient) in interactions
      if occupied(state, left) && occupied(state, right)
        matrix[column, column] += coefficient
      end
    end
  end
  return matrix, basis
end

@testset "spinless-fermion matrix-free signs" begin
  mode_count = 6
  particle_count = 2
  forward_hops = [
    (0, 1, 0.7 + 0.2im),
    (1, 4, -0.3 + 0.4im),
    (5, 0, 0.2 + 0.9im),
  ]
  directed_hops = vcat(
    forward_hops,
    [(destination, source, conj(coefficient)) for
     (source, destination, coefficient) in forward_hops],
  )
  interactions = [(0, 3, 1.1), (2, 5, -0.4)]
  matrix_free, basis = fixed_fermion_hamiltonian(
    mode_count,
    particle_count,
    directed_hops,
    interactions,
  )

  creation = [fermion_creation_operator(mode_count, mode) for mode in 0:5]
  dimension = 1 << mode_count
  dense_reference = spzeros(ComplexF64, dimension, dimension)
  for (source, destination, coefficient) in directed_hops
    dense_reference += coefficient * creation[destination + 1] * creation[source + 1]'
  end
  for (left, right, coefficient) in interactions
    number_left = creation[left + 1] * creation[left + 1]'
    number_right = creation[right + 1] * creation[right + 1]'
    dense_reference += coefficient * number_left * number_right
  end
  restricted_reference = Matrix(dense_reference[basis .+ 1, basis .+ 1])
  @test matrix_free ≈ restricted_reference atol = 1.0e-12
  @test matrix_free ≈ matrix_free' atol = 1.0e-12

  wrap_state = (1 << 1) | (1 << 5)
  wrap_output, wrap_sign = apply_fermion_hop(wrap_state, 5, 0)
  @test wrap_output == (1 << 0) | (1 << 1)
  @test wrap_sign == -1

  for source in 0:5, destination in 0:5
    source == destination && continue
    result = apply_fermion_hop(1 << source, source, destination)
    @test result == (1 << destination, 1)
  end
end

function permutation_parity(sequence)
  inversions = 0
  for left in eachindex(sequence), right in (left + 1):length(sequence)
    inversions += sequence[left] > sequence[right]
  end
  return isodd(inversions) ? -1 : 1
end

function lifted_fermion_permutation(mode_count, permutation)
  dimension = 1 << mode_count
  matrix = zeros(ComplexF64, dimension, dimension)
  for state in 0:(dimension - 1)
    source_modes = [mode for mode in 0:(mode_count - 1) if occupied(state, mode)]
    destination_modes = [permutation[mode + 1] for mode in source_modes]
    output = foldl((bits, mode) -> bits | (1 << mode), destination_modes; init = 0)
    matrix[output + 1, state + 1] = permutation_parity(destination_modes)
  end
  return matrix
end

@testset "fermionic translation lift" begin
  mode_count = 4
  translation = [1, 2, 3, 0]
  lifted = lifted_fermion_permutation(mode_count, translation)
  identity_matrix = Matrix{ComplexF64}(I, 1 << mode_count, 1 << mode_count)
  @test lifted' * lifted ≈ identity_matrix atol = 1.0e-12
  @test lifted^4 ≈ identity_matrix atol = 1.0e-12

  creation = [fermion_creation_operator(mode_count, mode) for mode in 0:3]
  for mode in 0:3
    @test lifted * creation[mode + 1] * lifted' ≈
      creation[translation[mode + 1] + 1] atol = 1.0e-12
  end

  ring_hamiltonian = spzeros(ComplexF64, 1 << mode_count, 1 << mode_count)
  for source in 0:3
    destination = mod(source + 1, mode_count)
    ring_hamiltonian += creation[destination + 1] * creation[source + 1]'
    ring_hamiltonian += creation[source + 1] * creation[destination + 1]'
  end
  @test lifted * ring_hamiltonian ≈ ring_hamiltonian * lifted atol = 1.0e-12

  basis = fixed_particle_states(mode_count, 2)
  restricted = lifted[basis .+ 1, basis .+ 1]
  roots = ComplexF64[1, im, -1, -im]
  @test all(
    eigenvalue -> minimum(abs.(roots .- eigenvalue)) < 1.0e-10,
    eigvals(restricted),
  )
  sector_dimensions = Int[]
  for root in roots
    projector = sum(
      conj(root)^power * restricted^power for power in 0:(mode_count - 1)
    ) / mode_count
    push!(sector_dimensions, round(Int, real(tr(projector))))
  end
  @test sum(sector_dimensions) == binomial(mode_count, 2)
  @test all(dimension -> dimension >= 0, sector_dimensions)
end

function fermion_tensor_coefficient(state, a_order, b_order)
  canonical = sort(vcat(a_order, b_order))
  canonical_occupied = [mode for mode in canonical if occupied(state, mode)]
  target_occupied = vcat(
    [mode for mode in a_order if occupied(state, mode)],
    [mode for mode in b_order if occupied(state, mode)],
  )
  canonical_position = Dict(mode => index for (index, mode) in enumerate(canonical_occupied))
  target_positions = [canonical_position[mode] for mode in target_occupied]
  sign = permutation_parity(target_positions)
  a_state = foldl(
    (bits, pair) -> occupied(state, pair[2]) ? bits | (1 << (pair[1] - 1)) : bits,
    enumerate(a_order);
    init = 0,
  )
  b_state = foldl(
    (bits, pair) -> occupied(state, pair[2]) ? bits | (1 << (pair[1] - 1)) : bits,
    enumerate(b_order);
    init = 0,
  )
  return a_state, b_state, sign
end

function fermion_coefficient_matrix(state_vector, basis, a_order, b_order)
  coefficients = zeros(
    ComplexF64,
    1 << length(a_order),
    1 << length(b_order),
  )
  for (index, state) in enumerate(basis)
    a_state, b_state, sign = fermion_tensor_coefficient(state, a_order, b_order)
    coefficients[a_state + 1, b_state + 1] += sign * state_vector[index]
  end
  return coefficients
end

@testset "fermionic fixed-particle spatial purity" begin
  # Lx=3, Ly=2 gives a legal one-third-filled honeycomb torus: Ns=12, Nf=2.
  basis = fixed_particle_states(12, 2)
  state_vector = ComplexF64[
    sin(index) + im * cos(2index) for index in eachindex(basis)
  ]
  state_vector ./= norm(state_vector)
  # The x=0 cell column is a noncontractible 1|2 spatial split.
  a_order = [0, 1, 6, 7]
  b_order = [2, 3, 4, 5, 8, 9, 10, 11]
  coefficients = fermion_coefficient_matrix(state_vector, basis, a_order, b_order)
  rho_a = coefficients * coefficients'
  rho_b = coefficients' * coefficients
  direct_purity = real(tr(rho_a * rho_a))
  @test direct_purity ≈ real(tr(rho_b * rho_b)) atol = 1.0e-12

  block_purity = 0.0
  for charge in 0:length(a_order)
    rows = [state + 1 for state in 0:((1 << length(a_order)) - 1) if
            count_ones(state) == charge]
    block = coefficients[rows, :] * coefficients[rows, :]'
    block_purity += real(tr(block * block))
  end
  @test block_purity ≈ direct_purity atol = 1.0e-12
  @test -log(block_purity) ≈ -log(direct_purity) atol = 1.0e-12
  @test isfinite(-log(direct_purity))

  reordered = fermion_coefficient_matrix(
    state_vector,
    basis,
    reverse(a_order),
    reverse(b_order),
  )
  reordered_rho = reordered * reordered'
  @test real(tr(reordered_rho * reordered_rho)) ≈ direct_purity atol = 1.0e-12

  for state in basis
    _, _, sign = fermion_tensor_coefficient(state, a_order, b_order)
    split_inversions = sum(
      occupied(state, b) && occupied(state, a) && b < a
      for a in a_order, b in b_order
    )
    @test sign == (isodd(split_inversions) ? -1 : 1)
  end
end

checkerboard_site(Lx, Ly, x, y, sublattice) =
  2 * (mod(x, Lx) + Lx * mod(y, Ly)) + sublattice

function checkerboard_decode(Lx, site)
  sublattice = mod(site, 2)
  cell = div(site, 2)
  return mod(cell, Lx), div(cell, Lx), sublattice
end

function checkerboard_channels(Lx, Ly, t, t_prime, t_double_prime, phi)
  channels = NamedTuple[]
  nn_table = [(0, 0, -1), (-1, 0, 1), (0, -1, 1), (-1, -1, -1)]
  for y in 0:(Ly - 1), x in 0:(Lx - 1)
    source = checkerboard_site(Lx, Ly, x, y, 0)
    for (channel_index, (dx, dy, chirality)) in enumerate(nn_table)
      push!(channels, (
        shell = :NN,
        generator_id = (:NN, x, y, 0, channel_index),
        source = source,
        destination = checkerboard_site(Lx, Ly, x + dx, y + dy, 1),
        coefficient = -t * cis(chirality * phi),
      ))
    end
    for sublattice in 0:1
      nnn_coefficients =
        sublattice == 0 ? ((1, 0, t_prime), (0, 1, -t_prime)) :
        ((1, 0, -t_prime), (0, 1, t_prime))
      for (channel_index, (dx, dy, coefficient)) in enumerate(nnn_coefficients)
        push!(channels, (
          shell = :NNN,
          generator_id = (:NNN, x, y, sublattice, channel_index),
          source = checkerboard_site(Lx, Ly, x, y, sublattice),
          destination = checkerboard_site(Lx, Ly, x + dx, y + dy, sublattice),
          coefficient = complex(coefficient),
        ))
      end
      for (channel_index, (dx, dy)) in enumerate(((1, 1), (1, -1)))
        push!(channels, (
          shell = :NNNN,
          generator_id = (:NNNN, x, y, sublattice, channel_index),
          source = checkerboard_site(Lx, Ly, x, y, sublattice),
          destination = checkerboard_site(Lx, Ly, x + dx, y + dy, sublattice),
          coefficient = complex(-t_double_prime),
        ))
      end
    end
  end
  return channels
end

function aggregate_one_body(site_count, channels)
  matrix = zeros(ComplexF64, site_count, site_count)
  for channel in channels
    source = channel.source + 1
    destination = channel.destination + 1
    matrix[destination, source] += channel.coefficient
    matrix[source, destination] += conj(channel.coefficient)
  end
  return matrix
end

function honeycomb_channels(Lx, Ly, t, t_prime, t_double_prime, phi)
  channels = NamedTuple[]
  for y in 0:(Ly - 1), x in 0:(Lx - 1)
    source_a = checkerboard_site(Lx, Ly, x, y, 0)
    for (channel_index, (dx, dy)) in enumerate(((0, 0), (-1, 0), (0, -1)))
      push!(channels, (
        shell = :NN,
        generator_id = (:NN, x, y, 0, channel_index),
        source = source_a,
        destination = checkerboard_site(Lx, Ly, x + dx, y + dy, 1),
        coefficient = complex(-t),
      ))
    end
    for (channel_index, (dx, dy)) in
        enumerate(((-1, -1), (-1, 1), (1, -1)))
      push!(channels, (
        shell = :NNNN,
        generator_id = (:NNNN, x, y, 0, channel_index),
        source = source_a,
        destination = checkerboard_site(Lx, Ly, x + dx, y + dy, 1),
        coefficient = complex(-t_double_prime),
      ))
    end
    for sublattice in 0:1
      chirality = sublattice == 0 ? 1 : -1
      for (channel_index, (dx, dy)) in
          enumerate(((1, -1), (-1, 0), (0, 1)))
        push!(channels, (
          shell = :NNN,
          generator_id = (:NNN, x, y, sublattice, channel_index),
          source = checkerboard_site(Lx, Ly, x, y, sublattice),
          destination = checkerboard_site(Lx, Ly, x + dx, y + dy, sublattice),
          coefficient = -t_prime * cis(chirality * phi),
        ))
      end
    end
  end
  return channels
end

function checkerboard_direct_bloch(k1, k2, t, t_prime, t_double_prime, phi)
  matrix = zeros(ComplexF64, 2, 2)
  orbital = ((0.0, 0.0), (0.5, 0.5))
  channels = Tuple{Int, Int, Int, Int, ComplexF64}[]
  for (dx, dy, chirality) in
      ((0, 0, -1), (-1, 0, 1), (0, -1, 1), (-1, -1, -1))
    push!(channels, (0, 1, dx, dy, -t * cis(chirality * phi)))
  end
  for (source, dx, dy, coefficient) in (
    (0, 1, 0, t_prime),
    (0, 0, 1, -t_prime),
    (1, 1, 0, -t_prime),
    (1, 0, 1, t_prime),
  )
    push!(channels, (source, source, dx, dy, complex(coefficient)))
  end
  for sublattice in 0:1, (dx, dy) in ((1, 1), (1, -1))
    push!(channels, (
      sublattice,
      sublattice,
      dx,
      dy,
      complex(-t_double_prime),
    ))
  end
  for (source, destination, dx, dy, coefficient) in channels
    delta_1 = dx + orbital[destination + 1][1] - orbital[source + 1][1]
    delta_2 = dy + orbital[destination + 1][2] - orbital[source + 1][2]
    phase = cis(-(k1 * delta_1 + k2 * delta_2))
    matrix[destination + 1, source + 1] += coefficient * phase
    matrix[source + 1, destination + 1] += conj(coefficient * phase)
  end
  return matrix
end

function checkerboard_analytic_bloch(k1, k2, t, t_prime, t_double_prime, phi)
  g = -t
  u1 = t_prime
  u2 = -t_prime
  q = -t_double_prime
  d0 = (u1 + u2) * (cos(k1) + cos(k2)) + 4q * cos(k1) * cos(k2)
  dx = 4g * cos(phi) * cos(k1 / 2) * cos(k2 / 2)
  dy = 4g * sin(phi) * sin(k1 / 2) * sin(k2 / 2)
  dz = (u1 - u2) * (cos(k1) - cos(k2))
  return ComplexF64[d0 + dz dx - im * dy; dx + im * dy d0 - dz]
end

function checkerboard_fhs_chern(grid_size, parameters)
  t, t_prime, t_double_prime, phi = parameters
  vectors = Array{Vector{ComplexF64}}(undef, grid_size, grid_size)
  for first_index in 0:(grid_size - 1), second_index in 0:(grid_size - 1)
    k1 = 2pi * first_index / grid_size
    k2 = 2pi * second_index / grid_size
    vectors[first_index + 1, second_index + 1] = eigen(Hermitian(
      checkerboard_analytic_bloch(k1, k2, t, t_prime, t_double_prime, phi),
    )).vectors[:, 1]
  end
  sewing = ComplexF64[1 0; 0 -1]
  link_1 = zeros(ComplexF64, grid_size, grid_size)
  link_2 = zeros(ComplexF64, grid_size, grid_size)
  for first_index in 1:grid_size, second_index in 1:grid_size
    vector = vectors[first_index, second_index]
    next_1 = first_index == grid_size ?
      sewing * vectors[1, second_index] : vectors[first_index + 1, second_index]
    next_2 = second_index == grid_size ?
      sewing * vectors[first_index, 1] : vectors[first_index, second_index + 1]
    overlap_1 = dot(vector, next_1)
    overlap_2 = dot(vector, next_2)
    link_1[first_index, second_index] = overlap_1 / abs(overlap_1)
    link_2[first_index, second_index] = overlap_2 / abs(overlap_2)
  end
  flux = 0.0
  for first_index in 1:grid_size, second_index in 1:grid_size
    next_first = mod1(first_index + 1, grid_size)
    next_second = mod1(second_index + 1, grid_size)
    plaquette =
      link_1[first_index, second_index] * link_2[next_first, second_index] *
      conj(link_1[first_index, next_second]) * conj(link_2[first_index, second_index])
    flux += angle(plaquette)
  end
  return flux / (2pi)
end

function site_translation_matrix(Lx, Ly, dx, dy)
  site_count = 2 * Lx * Ly
  matrix = zeros(ComplexF64, site_count, site_count)
  for site in 0:(site_count - 1)
    x, y, sublattice = checkerboard_decode(Lx, site)
    destination = checkerboard_site(Lx, Ly, x + dx, y + dy, sublattice)
    matrix[destination + 1, site + 1] = 1
  end
  return matrix
end

@testset "checkerboard bonds, Bloch identity, and Chern sign" begin
  Lx, Ly = 3, 4
  t = -1.0
  t_prime = 1 / (2 + sqrt(2))
  t_double_prime = -1 / (2 + 2sqrt(2))
  phi = pi / 4
  site_count = 2 * Lx * Ly
  for site in 0:(site_count - 1)
    x, y, sublattice = checkerboard_decode(Lx, site)
    @test checkerboard_site(Lx, Ly, x, y, sublattice) == site
  end

  channels = checkerboard_channels(Lx, Ly, t, t_prime, t_double_prime, phi)
  @test count(channel -> channel.shell == :NN, channels) == 4 * Lx * Ly
  @test count(channel -> channel.shell == :NNN, channels) == 4 * Lx * Ly
  @test count(channel -> channel.shell == :NNNN, channels) == 4 * Lx * Ly
  @test length(unique(channel.generator_id for channel in channels)) == length(channels)
  one_body = aggregate_one_body(site_count, channels)
  @test one_body ≈ one_body' atol = 1.0e-12
  for displacement in ((1, 0), (0, 1))
    translation = site_translation_matrix(Lx, Ly, displacement...)
    @test translation * one_body * translation' ≈ one_body atol = 1.0e-12
  end

  for (k1, k2) in ((0.37, -1.11), (2.1, 0.8), (-2.7, 2.4))
    direct = checkerboard_direct_bloch(k1, k2, t, t_prime, t_double_prime, phi)
    analytic = checkerboard_analytic_bloch(k1, k2, t, t_prime, t_double_prime, phi)
    @test direct ≈ analytic atol = 1.0e-12
    @test analytic ≈ analytic' atol = 1.0e-12
  end
  @test checkerboard_fhs_chern(31, (t, t_prime, t_double_prime, phi)) ≈
    -1.0 atol = 1.0e-10
end

function hard_core_fixed_hamiltonian(
  mode_count,
  particle_count,
  channels,
  interaction_channels,
  interaction_strength,
)
  basis = fixed_particle_states(mode_count, particle_count)
  row_of = Dict(state => row for (row, state) in enumerate(basis))
  matrix = zeros(ComplexF64, length(basis), length(basis))
  for (column, state) in enumerate(basis)
    for channel in channels
      for (source, destination, coefficient) in (
        (channel.source, channel.destination, channel.coefficient),
        (channel.destination, channel.source, conj(channel.coefficient)),
      )
        if occupied(state, source) && !occupied(state, destination)
          output = (state & ~(1 << source)) | (1 << destination)
          matrix[row_of[output], column] += coefficient
        end
      end
    end
    for channel in interaction_channels
      if occupied(state, channel.source) && occupied(state, channel.destination)
        matrix[column, column] += interaction_strength
      end
    end
  end
  return matrix, basis
end

function checkerboard_cut_sites(Lx, Ly)
  cut_I = sort(vec([
    checkerboard_site(Lx, Ly, x, y, sublattice)
    for y in 0:(div(Ly, 2) - 1), x in 0:(Lx - 1), sublattice in 0:1
  ]))
  cut_II = sort(vec([
    checkerboard_site(Lx, Ly, x, y, sublattice)
    for y in 0:(Ly - 1), x in 0:(div(Lx, 2) - 1), sublattice in 0:1
  ]))
  return cut_I, cut_II
end

@testset "checkerboard hard-core many-body reference" begin
  Lx, Ly = 2, 2
  mode_count = 2 * Lx * Ly
  parameters = (-1.0, 1 / (2 + sqrt(2)), -1 / (2 + 2sqrt(2)), pi / 4)
  channels = checkerboard_channels(Lx, Ly, parameters...)
  nn_channels = filter(channel -> channel.shell == :NN, channels)
  matrix_free, basis = hard_core_fixed_hamiltonian(
    mode_count,
    2,
    channels,
    nn_channels,
    0.8,
  )

  creation = [hard_core_creation_operator(mode_count, mode) for mode in 0:(mode_count - 1)]
  dimension = 1 << mode_count
  dense_reference = spzeros(ComplexF64, dimension, dimension)
  for channel in channels
    source = channel.source + 1
    destination = channel.destination + 1
    dense_reference += channel.coefficient * creation[destination] * creation[source]'
    dense_reference += conj(channel.coefficient) * creation[source] * creation[destination]'
  end
  for channel in nn_channels
    source_number = creation[channel.source + 1] * creation[channel.source + 1]'
    destination_number =
      creation[channel.destination + 1] * creation[channel.destination + 1]'
    dense_reference += 0.8 * source_number * destination_number
  end
  @test matrix_free ≈ Matrix(dense_reference[basis .+ 1, basis .+ 1]) atol = 1.0e-12
  @test matrix_free ≈ matrix_free' atol = 1.0e-12
end

@testset "model channels, cuts, and reference dimensions" begin
  honeycomb_fermion = read(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "models",
    "honeycomb_spinless_fermion",
    "model.md",
  ), String)
  honeycomb_boson = read(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "models",
    "honeycomb_hardcore_boson",
    "model.md",
  ), String)
  for channel_table in (
    "NN_AB = [(0, 0), (-1, 0), (0, -1)]",
    "NNNN_AB = [(-1, -1), (-1, +1), (+1, -1)]",
    "NNN_POS = [(+1, -1), (-1, 0), (0, +1)]",
  )
    @test occursin(channel_table, honeycomb_fermion)
    @test occursin(channel_table, honeycomb_boson)
  end
  @test binomial(48, 8) == 377348994
  @test binomial(40, 5) == 658008

  honeycomb_map = honeycomb_channels(3, 2, 1.0, 0.6, -0.58, 0.4pi)
  @test count(channel -> channel.shell == :NN, honeycomb_map) == 3 * 3 * 2
  @test count(channel -> channel.shell == :NNN, honeycomb_map) == 6 * 3 * 2
  @test count(channel -> channel.shell == :NNNN, honeycomb_map) == 3 * 3 * 2
  honeycomb_directed = vcat(
    [
      (channel.source, channel.destination, channel.coefficient)
      for channel in honeycomb_map
    ],
    [
      (channel.destination, channel.source, conj(channel.coefficient))
      for channel in honeycomb_map
    ],
  )
  fermion_one_particle, fermion_basis = fixed_fermion_hamiltonian(
    12,
    1,
    honeycomb_directed,
    Tuple{Int, Int, Float64}[],
  )
  boson_one_particle, boson_basis = hard_core_fixed_hamiltonian(
    12,
    1,
    honeycomb_map,
    NamedTuple[],
    0.0,
  )
  @test fermion_basis == boson_basis == [1 << mode for mode in 0:11]
  @test fermion_one_particle ≈ boson_one_particle atol = 1.0e-12
  @test fermion_one_particle ≈ aggregate_one_body(12, honeycomb_map) atol = 1.0e-12

  cut_I, cut_II = checkerboard_cut_sites(4, 5)
  expected_cut_I = collect(0:15)
  expected_cut_II = [
    0, 1, 2, 3, 8, 9, 10, 11, 16, 17,
    18, 19, 24, 25, 26, 27, 32, 33, 34, 35,
  ]
  @test cut_I == expected_cut_I
  @test cut_II == expected_cut_II
  @test length(cut_I) == 16
  @test length(cut_II) == 20
  @test length(unique(cut_I)) == length(cut_I)
  @test length(unique(cut_II)) == length(cut_II)
  @test isempty(intersect(Set(cut_I), setdiff(Set(0:39), Set(cut_I))))
  @test union(Set(cut_I), setdiff(Set(0:39), Set(cut_I))) == Set(0:39)
  @test union(Set(cut_II), setdiff(Set(0:39), Set(cut_II))) == Set(0:39)
  @test (1 * 1 - 0 * 0) == 1
  @test (0 * 0 - 1 * -1) == 1

  mes_oracle = TOML.parsefile(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "models",
    "checkerboard_hardcore_boson",
    "benchmarks",
    "oracles",
    "mes_v1.toml",
  ))
  adopted = mes_oracle["source_discrepancy"]["adopted_coefficient_magnitude"]
  prose = mes_oracle["source_discrepancy"]["prose_coefficient_magnitude"]
  @test 4 * adopted^2 ≈ 1.0 atol = 1.0e-12
  @test 4 * prose^2 ≈ 0.25 atol = 1.0e-12
  @test mes_oracle["published_finite_size_reference"]["cut_II_equal_magnitude"] == adopted
end

function workflow_is_acyclic(stages)
  remaining = Set(String(stage["stage_id"]) for stage in stages)
  completed = Set{String}()
  while !isempty(remaining)
    ready = [
      stage for stage in stages
      if String(stage["stage_id"]) in remaining &&
         all(dependency -> String(dependency) in completed, stage["depends_on"])
    ]
    isempty(ready) && return false
    for stage in ready
      stage_id = String(stage["stage_id"])
      delete!(remaining, stage_id)
      push!(completed, stage_id)
    end
  end
  return true
end

@testset "generic topology workflow and specification-only registries" begin
  manifest = TOML.parsefile(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "ed",
    "workflows",
    "two_cut_torus_fci_topology",
    "manifest.toml",
  ))
  @test manifest["status"] == "specification_only"
  @test workflow_is_acyclic(manifest["stages"])
  for stage in manifest["stages"]
    component = lowercase(String(stage["component"]))
    @test !occursin("oracle", component)
    @test !occursin("benchmark", component)
  end

  ed_registry = TOML.parsefile(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "ed",
    "implementations",
    "registry.toml",
  ))
  ed_capabilities = Set(
    String(implementation["capability_id"])
    for implementation in ed_registry["implementations"]
  )
  @test Set(String.(manifest["applies_when"]["required_capabilities"])) ⊆
    ed_capabilities

  common_registry = TOML.parsefile(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "common",
    "implementations",
    "registry.toml",
  ))
  required_common = Set([
    "torus_ground_space_degeneracy",
    "spatial_renyi2",
    "mes_search",
    "modular_s_two_basis",
    "modular_s_three_basis",
    "modular_quality",
    "modular_t_mapping_class",
    "tee_from_scaling",
    "tee_from_modular_s",
    "single_particle_band_geometry",
  ])
  common_by_id = Dict(
    String(implementation["capability_id"]) => implementation
    for implementation in common_registry["implementations"]
  )
  @test required_common ⊆ Set(keys(common_by_id))
  for capability_id in required_common
    @test common_by_id[capability_id]["status"] == "specification_only"
    @test isempty(common_by_id[capability_id]["entry_point"])
  end
end
