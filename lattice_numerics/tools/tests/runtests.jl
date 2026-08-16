using Test
using TOML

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
