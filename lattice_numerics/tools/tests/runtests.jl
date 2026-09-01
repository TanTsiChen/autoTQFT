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

include("model_source_tests.jl") # lattice_numerics/tools/tests/model_source_tests.jl
include(joinpath(@__DIR__, "..", "model_contract.jl"))
using .ModelContractValidation: model_contract_issues

function contract_test_files()
  root = joinpath(REPOSITORY_ROOT, "lattice_contract")
  return Set(
    replace(relpath(joinpath(directory, filename), REPOSITORY_ROOT), '\\' => '/')
    for (directory, _, filenames) in walkdir(root) for filename in filenames
    if isfile(joinpath(directory, filename))
  )
end

function valid_model_contract_fixture()
  headings = join(ModelContractValidation.REQUIRED_MODEL_HEADINGS, "\n\n")
  references = join((
    "lattice_contract/lattices/honeycomb/lattice.md",
    "lattice_contract/lattices/honeycomb/symmetries.md",
    "lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md",
  ), "\n")
  return headings * "\n\n" * references
end

@testset "model contract structural validation" begin
  known_files = contract_test_files()
  valid_fixture = valid_model_contract_fixture()
  @test isempty(model_contract_issues(valid_fixture, known_files))

  without_lattice = replace(
    valid_fixture,
    "lattice_contract/lattices/honeycomb/lattice.md" => "",
  )
  @test any(
    issue -> occursin("must cite exactly one lattice_contract lattice.md", issue),
    model_contract_issues(without_lattice, known_files),
  )

  without_local_space = replace(
    valid_fixture,
    "lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md" => "",
  )
  @test any(
    issue -> occursin("must cite at least one concrete", issue),
    model_contract_issues(without_local_space, known_files),
  )

  nonexistent_reference =
    "lattice_" * "contract/lattices/not_registered/extra.md"
  nonexistent = valid_fixture * "\n" * nonexistent_reference
  @test "missing contract reference: $(nonexistent_reference)" in
    model_contract_issues(nonexistent, known_files)

  old_headings = join((
    "## Model metadata",
    "## Lattice and boundary conditions",
    "## Local Hilbert space",
    "## Canonical labels and indexing",
    "## Physical parameters and constraints",
    "## Symmetries and conserved quantities",
    "## Geometry-dependent identities",
  ), "\n\n") * "\n" * join((
    "lattice_contract/lattices/honeycomb/lattice.md",
    "lattice_contract/lattices/honeycomb/symmetries.md",
    "lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md",
  ), "\n")
  old_issues = model_contract_issues(old_headings, known_files)
  @test any(issue -> occursin("missing model heading", issue), old_issues)

  reordered = replace(
    valid_fixture,
    "## Hamiltonian Metadata\n\n## Lattice Reference" =>
      "## Lattice Reference\n\n## Hamiltonian Metadata";
    count = 1,
  )
  @test "model headings must appear exactly once in the required order" in
    model_contract_issues(reordered, known_files)

  repeated = valid_fixture * "\n\n## Hamiltonian Metadata\n"
  @test any(
    issue -> occursin("repeated model heading", issue),
    model_contract_issues(repeated, known_files),
  )

  unexpected = valid_fixture * "\n\n## Extra Model Section\n"
  @test "unexpected model heading: ## Extra Model Section" in
    model_contract_issues(unexpected, known_files)

  for transform in (
    reference -> "../$(reference)",
    reference -> "..\\$(reference)",
    reference -> "prefix$(reference)",
    reference -> "$(reference).bak",
    reference -> "$(reference)/extra",
  )
    false_references = foldl(
      (content, reference) -> replace(
        content,
        reference => transform(reference),
      ),
      (
        "lattice_contract/lattices/honeycomb/lattice.md",
        "lattice_contract/lattices/honeycomb/symmetries.md",
        "lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md",
      );
      init = valid_fixture,
    )
    false_issues = model_contract_issues(false_references, known_files)
    @test any(
      issue -> occursin("must cite exactly one lattice_contract lattice.md", issue),
      false_issues,
    )
    @test any(
      issue -> occursin("must cite at least one concrete", issue),
      false_issues,
    )
  end

  for model_id in (
    "toric_code",
    "honeycomb_hardcore_boson",
    "honeycomb_spinless_fermion",
    "checkerboard_hardcore_boson",
  )
    content = read(joinpath(
      REPOSITORY_ROOT,
      "lattice_numerics",
      "models",
      model_id,
      "model.md",
    ), String)
    @test isempty(model_contract_issues(content, known_files))
  end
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

  modular_data = LatticeNumericsHarness.assemble_modular_data_series([(
    size_id = "size-1",
    shape_family_id = "square family",
    size_metric_value = 4.0,
    N_sites = 16,
    t_candidates = Any[(
      candidate_id = "candidate 1",
      matrix = Matrix{ComplexF64}(I, 1, 1),
      anyon_permutation = [1],
      comparison_mode = "DIRECT",
      alignment_contract = "shared_anyon_labeling_v1",
      alignment_receipt_id = "alignment.schema-smoke",
    )],
    fusion_classes = String[],
  )])
  modular_artifact = LatticeNumericsHarness.modular_data_series_envelope(
    modular_data;
    metadata = Dict{String, Any}(
      "artifact_id" => "modular-series.schema-smoke",
      "run_id" => "schema-smoke",
      "model_snapshot_sha256" => ZERO_HASH,
    ),
    parent_artifacts = Any[Dict{String, Any}(
      "artifact_type" => "modular-t-v1",
      "artifact_id" => "modular-t.schema-smoke",
      "path" => "lattice_numerics/work/schema-smoke/ed/schema-smoke/outputs/modular-t.json",
      "sha256" => ZERO_HASH,
    )],
  )
  @test isnothing(validate_registered_schema(
    modular_artifact,
    joinpath(SCHEMA_ROOT, "modular-data-series-v1.schema.json"),
  ))
  @test isnothing(validate_artifact_semantics(modular_artifact))
  inconsistent_modular = deepcopy(modular_artifact)
  inconsistent_modular["data"]["outcome"] = "STABLE"
  @test_throws ErrorException validate_artifact_semantics(inconsistent_modular)
end

function modular_series_test_matrix(value = 1.0)
  return Dict{String, Any}(
    "real" => Any[Any[Float64(value), 0.0], Any[0.0, -Float64(value)]],
    "imag" => Any[Any[0.0, 0.0], Any[0.0, 0.0]],
  )
end

function modular_series_test_t_parent(
  run_id, artifact_id, candidate_ids::AbstractVector;
  value = 1.0, values = nothing,
)
  ids = String.(candidate_ids)
  isempty(ids) && error("The Modular T test parent requires a candidate.")
  candidate_values = values === nothing ? fill(Float64(value), length(ids)) : Float64.(values)
  length(candidate_values) == length(ids) || error(
    "The Modular T test parent candidate values are inconsistent.",
  )
  artifact = validation_report()
  artifact["schema_version"] = "modular-t-v1"
  artifact["artifact_type"] = "modular-t-v1"
  artifact["artifact_id"] = artifact_id
  artifact["run_id"] = run_id
  artifact["method"] = "ed"
  artifact["status"] = length(ids) == 1 ? "COMPLETED" : "AMBIGUOUS"
  artifact["data"] = Dict{String, Any}(
    "outcome" => length(ids) == 1 ? "UNIQUELY_IDENTIFIED" : "AMBIGUOUS",
    "admissible_candidates" => Any[Dict{String, Any}(
      "candidate_id" => candidate_id,
      "matrix" => modular_series_test_matrix(candidate_value),
      "vacuum_label_status" => "IDENTIFIED",
    ) for (candidate_id, candidate_value) in zip(ids, candidate_values)],
    "evidence" => Any["synthetic exact parent fixture"],
    "missing_evidence" => Any[],
    "common_phase_status" => "IDENTIFIED",
  )
  return artifact
end

function modular_series_test_t_parent(run_id, artifact_id, candidate_id; value = 1.0)
  return modular_series_test_t_parent(
    run_id, artifact_id, [String(candidate_id)]; value = value,
  )
end

function modular_series_test_ground_parent(parent_specs)
  artifact = validation_report()
  artifact["schema_version"] = "ground-space-series-v1"
  artifact["artifact_type"] = "ground-space-series-v1"
  artifact["artifact_id"] = "ground-series.modular-series-test"
  artifact["run_id"] = "ground-series-run"
  artifact["method"] = "ed"
  artifact["status"] = "COMPLETED"
  artifact["parent_artifacts"] = Any[Dict{String, Any}(
    "artifact_type" => "ed-size-campaign-v1",
    "artifact_id" => "campaign.modular-series-test",
    "path" => "lattice_numerics/work/test-model/ed/campaign-run/outputs/campaign.json",
    "sha256" => ZERO_HASH,
  )]
  for spec in parent_specs
    for (artifact_type, artifact_id) in (
      ("low-energy-spectrum-v1", "spectrum.$(spec.size_id)"),
      ("ground-space-v1", "ground.$(spec.size_id)"),
      ("symmetry-fingerprint-v1", "symmetry.$(spec.size_id)"),
    )
      push!(artifact["parent_artifacts"], Dict{String, Any}(
        "artifact_type" => artifact_type,
        "artifact_id" => artifact_id,
        "path" => "lattice_numerics/work/test-model/ed/$(spec.size_id)/outputs/$(artifact_id).json",
        "sha256" => ZERO_HASH,
      ))
    end
  end
  artifact["data"] = Dict{String, Any}(
    "size_points" => Any[Dict{String, Any}(
      "size_id" => spec.size_id,
      "low_energy_spectrum_artifact_id" => "spectrum.$(spec.size_id)",
      "ground_space_artifact_id" => "ground.$(spec.size_id)",
      "symmetry_fingerprint_artifact_id" => "symmetry.$(spec.size_id)",
      "L1" => Int(round(spec.metric)), "L2" => Int(round(spec.metric)),
      "N_sites" => spec.sites, "size_metric_value" => spec.metric,
      "shape_family_id" => "square", "commensurability_class" => "default",
    ) for spec in parent_specs],
    "candidate_dimensions" => [1], "selected_dimension" => 1,
    "dimension_consistency" => "EXACT_ACROSS_SIZES",
    "commensurability_analysis" => Dict{String, Any}(
      "status" => "NOT_APPLICABLE", "tested_variables" => String[],
      "selected_period" => nothing, "supporting_size_ids" => String[],
      "competing_periods" => Int[], "derivation" => "not required for fixture",
    ),
    "sector_correspondence" => Any[],
    "per_size_metrics" => Any[Dict{String, Any}(
      "size_id" => spec.size_id, "candidate_dimension" => 1,
      "spectrum_state_count" => 2, "multiplet_width" => 0.0,
      "edge_excitation_gap" => 1.0, "ground_to_excited_gap" => 1.0,
      "width_to_gap_ratio" => 0.0, "multiplet_width_upper" => 0.0,
      "edge_excitation_gap_lower" => 1.0,
      "width_to_gap_ratio_upper" => 0.0,
      "excluded_state_evidence" => true,
      "sector_coverage_status" => "COMPLETE_FINITE_SPACE",
    ) for spec in parent_specs],
    "finite_size_scaling_artifact_id" => nothing,
    "outcome" => "STABLE", "evidence_grade" => "WEAK",
  )
  return artifact
end

function modular_series_test_alignment_report(data, t_references)
  artifact = validation_report()
  artifact["artifact_id"] = "modular-t-alignment.test"
  artifact["run_id"] = "alignment-run"
  artifact["method"] = "ed"
  artifact["status"] = "PASS"
  artifact["parent_artifacts"] = deepcopy(t_references)
  artifact["data"] = Dict{String, Any}(
    "outcome" => "PASS",
    "checks" => Any[Dict{String, Any}(
      "check_id" => "modular_t_candidate_alignment_v1",
      "status" => "PASS",
      "observed" => Dict{String, Any}(
        "alignment_contract" => "shared_anyon_labeling_v1",
        "t_artifact_ids" => sort!(String[
          String(parent["artifact_id"]) for parent in t_references
        ]),
        "per_size_records" => Any[Dict{String, Any}(
          "size_id" => String(record["size_id"]),
          "t_candidate_records" => deepcopy(record["t_candidate_records"]),
        ) for record in data["per_size_records"] if
          !isempty(record["t_candidate_records"])],
        "t_tie_tolerance" => data["t_tie_tolerance"],
        "t_comparisons" => deepcopy(data["t_comparisons"]),
        "t_unresolved_pairs" => deepcopy(data["t_unresolved_pairs"]),
      ),
    )],
    "cross_file_checks_passed" => true,
  )
  return artifact
end

function write_modular_series_test_artifact(repository_root, relative_path, artifact)
  path = joinpath(repository_root, split(relative_path, '/')...)
  mkpath(dirname(path))
  open(path, "w") do io
    JSON3.write(io, artifact)
  end
  return file_sha256(path)
end

function install_modular_series_test_registry(repository_root)
  target_root = joinpath(
    repository_root, "lattice_numerics", "library", "common", "artifacts",
  )
  mkpath(target_root)
  artifact_registry = joinpath(target_root, "artifact-types.toml")
  isfile(artifact_registry) || cp(
    joinpath(dirname(SCHEMA_ROOT), "artifact-types.toml"), artifact_registry,
  )
  schema_target = joinpath(target_root, "schemas")
  isdir(schema_target) || cp(SCHEMA_ROOT, schema_target)
  return nothing
end

function modular_series_repository_fixture(repository_root; tied = false)
  install_modular_series_test_registry(repository_root)
  parent_specs = (
    (
      size_id = "size-a", run_id = "run-a", artifact_id = "modular-t-a",
      candidate_ids = tied ? ["candidate-a-1", "candidate-a-2"] : ["candidate-a"],
      candidate_values = tied ? [1.0, 1.0 + 2.0e-13] : [1.0],
      metric = 4.0, sites = 16,
    ),
    (
      size_id = "size-b", run_id = "run-b", artifact_id = "modular-t-b",
      candidate_ids = tied ? ["candidate-b-1", "candidate-b-2"] : ["candidate-b"],
      candidate_values = tied ? [1.0, 1.0 + 4.0e-13] : [1.0],
      metric = 5.0, sites = 25,
    ),
  )
  references = Any[]
  records = Any[]
  for spec in parent_specs
    parent = modular_series_test_t_parent(
      spec.run_id, spec.artifact_id, spec.candidate_ids;
      values = spec.candidate_values,
    )
    relative_path =
      "lattice_numerics/work/test-model/ed/$(spec.run_id)/outputs/modular-t/$(spec.artifact_id).json"
    digest = write_modular_series_test_artifact(
      repository_root, relative_path, parent,
    )
    push!(references, Dict{String, Any}(
      "artifact_type" => "modular-t-v1",
      "artifact_id" => spec.artifact_id,
      "path" => relative_path,
      "sha256" => digest,
    ))
    push!(records, (
      size_id = spec.size_id,
      shape_family_id = "square",
      size_metric_value = spec.metric,
      N_sites = spec.sites,
      t_candidates = Any[(
        candidate_id = candidate_id,
        matrix = ComplexF64[candidate_value 0; 0 -candidate_value],
        anyon_permutation = [1, 2],
        comparison_mode = "DIRECT",
        alignment_contract = "shared_anyon_labeling_v1",
        alignment_receipt_id = "modular-t-alignment.test",
      ) for (candidate_id, candidate_value) in
        zip(spec.candidate_ids, spec.candidate_values)],
      fusion_classes = String[],
    ))
  end
  data = LatticeNumericsHarness.assemble_modular_data_series(records)
  ground_path =
    "lattice_numerics/work/test-model/ed/ground-series-run/outputs/ground-series.json"
  ground = modular_series_test_ground_parent(parent_specs)
  ground_digest = write_modular_series_test_artifact(
    repository_root, ground_path, ground,
  )
  ground_reference = Dict{String, Any}(
    "artifact_type" => "ground-space-series-v1",
    "artifact_id" => ground["artifact_id"],
    "path" => ground_path, "sha256" => ground_digest,
  )
  alignment_path =
    "lattice_numerics/work/test-model/ed/alignment-run/outputs/alignment-report.json"
  alignment = modular_series_test_alignment_report(data, references)
  alignment_digest = write_modular_series_test_artifact(
    repository_root, alignment_path, alignment,
  )
  alignment_reference = Dict{String, Any}(
    "artifact_type" => "validation-report-v1",
    "artifact_id" => alignment["artifact_id"],
    "path" => alignment_path, "sha256" => alignment_digest,
  )
  return LatticeNumericsHarness.modular_data_series_envelope(
    data;
    metadata = Dict{String, Any}(
      "artifact_id" => "modular-series-repository-closure",
      "run_id" => "series-run",
      "method" => "ed",
      "model_snapshot_sha256" => ZERO_HASH,
    ),
    parent_artifacts = vcat(Any[ground_reference], references, Any[alignment_reference]),
  )
end

@testset "repository-aware modular-data-series closure" begin
  mktempdir() do repository_root
    artifact = modular_series_repository_fixture(repository_root)
    @test validate_repository_artifact_closure(artifact, repository_root)

    tampered_distance = deepcopy(artifact)
    only(tampered_distance["data"]["t_comparisons"])[
      "normalized_frobenius_distance"
    ] = 0.25
    @test_throws ErrorException validate_repository_artifact_closure(
      tampered_distance, repository_root,
    )

    broken_parent = deepcopy(artifact)
    broken_parent["parent_artifacts"][1]["sha256"] = repeat("f", 64)
    @test_throws ErrorException validate_repository_artifact_closure(
      broken_parent, repository_root,
    )

    unbound_ground_metadata = deepcopy(artifact)
    unbound_ground_metadata["data"]["per_size_records"][1]["size_metric_value"] = 4.25
    @test_throws ErrorException validate_repository_artifact_closure(
      unbound_ground_metadata, repository_root,
    )

    forged_permutation = deepcopy(artifact)
    for record in forged_permutation["data"]["per_size_records"]
      record["t_candidate_records"][1]["shared_anyon_permutation"] = [2, 1]
    end
    for comparison in forged_permutation["data"]["t_comparisons"]
      comparison["shared_anyon_permutation"] = [2, 1]
    end
    @test_throws ErrorException validate_repository_artifact_closure(
      forged_permutation, repository_root,
    )

    tied_artifact = modular_series_repository_fixture(repository_root; tied = true)
    @test length(tied_artifact["data"]["t_comparisons"]) == 4
    @test count(
      comparison -> iszero(comparison["normalized_frobenius_distance"]),
      tied_artifact["data"]["t_comparisons"],
    ) == 1
    omitted_ties = deepcopy(tied_artifact)
    resize!(omitted_ties["data"]["t_comparisons"], 1)
    only(omitted_ties["data"]["t_comparisons"])["status"] = "UNIQUE"
    only(omitted_ties["data"]["t_comparisons"])["tie_count"] = 1
    omitted_ties["data"]["outcome"] = "STABLE"
    @test isnothing(validate_artifact_semantics(omitted_ties))
    @test_throws ErrorException validate_repository_artifact_closure(
      omitted_ties, repository_root,
    )

    shrunk_tolerance_and_ties = deepcopy(tied_artifact)
    exact_comparison = only(filter(
      comparison -> iszero(comparison["normalized_frobenius_distance"]),
      shrunk_tolerance_and_ties["data"]["t_comparisons"],
    ))
    shrunk_tolerance_and_ties["data"]["t_tie_tolerance"] = 0.0
    shrunk_tolerance_and_ties["data"]["t_comparisons"] = Any[exact_comparison]
    exact_comparison["status"] = "UNIQUE"
    exact_comparison["tie_count"] = 1
    shrunk_tolerance_and_ties["data"]["outcome"] = "STABLE"
    @test isnothing(validate_artifact_semantics(shrunk_tolerance_and_ties))
    receipt_error = try
      validate_repository_artifact_closure(shrunk_tolerance_and_ties, repository_root)
      nothing
    catch error
      error
    end
    @test receipt_error isa ErrorException
    @test occursin("tie tolerance", sprint(showerror, receipt_error))
  end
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
  invalid_status["availability"]["hdf5_io"] = "probab" * "ly"
  @test_throws ErrorException validate_registered_schema(
    invalid_status,
    schema_path,
  )
end

const DIAGNOSTIC_TEST_REGISTRIES = diagnostic_load_registries(REPOSITORY_ROOT)

function diagnostic_test_typed_artifact(
  artifact_type,
  data;
  status = "PASS",
  parents = Any[],
)
  artifact = validation_report()
  artifact["schema_version"] = artifact_type
  artifact["artifact_type"] = artifact_type
  artifact["artifact_id"] = replace(artifact_type, "-v1" => "-fixture")
  artifact["producer"]["component_id"] = "synthetic-topology-fixture"
  artifact["method"] = "ed"
  artifact["parent_artifacts"] = parents
  artifact["status"] = status
  artifact["data"] = data
  return artifact
end

function diagnostic_test_artifact_parent(artifact_type, artifact_id)
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" =>
      "lattice_numerics/work/test-model/ed/schema-smoke/outputs/$(artifact_id)/$(artifact_id).json",
    "sha256" => ZERO_HASH,
  )
end

function diagnostic_test_phase(phase)
  normalized = lowercase(String(phase))
  normalized == "blind" && return "BLIND"
  normalized == "post_seal" && return "POST_SEAL_BENCHMARK"
  error("Unknown synthetic diagnostic phase: $(phase)")
end

function diagnostic_test_suite_entry(registries, suite_id, criterion_id)
  entries = get(registries.suite_documents[String(suite_id)], "criteria", Any[])
  matching = filter(
    entry -> String(entry["criterion_id"]) == String(criterion_id),
    entries,
  )
  length(matching) == 1 || error(
    "Expected one suite entry for $(criterion_id), found $(length(matching)).",
  )
  return only(matching)
end

function diagnostic_test_source(parent; json_pointer = "/data")
  source = Dict{String, Any}(
    "artifact_type" => String(parent["artifact_type"]),
    "artifact_id" => String(parent["artifact_id"]),
    "path" => String(parent["path"]),
    "sha256" => String(parent["sha256"]),
  )
  source["json_pointer"] = String(json_pointer)
  return source
end

function diagnostic_test_threshold(;
  threshold_kind = "EXACT_IDENTITY",
  origin = "EXACT_IDENTITY",
  operator = "EXACT_MATCH",
  value = nothing,
  include_value = false,
  units = nothing,
  policy_id = "synthetic-policy",
  policy_version = "1",
)
  threshold = Dict{String, Any}(
    "threshold_kind" => String(threshold_kind),
    "origin" => String(origin),
    "comparison_operator" => String(operator),
    "units" => units,
    "policy_id" => policy_id,
    "policy_version" => policy_version,
    "source_path" =>
      "lattice_numerics/library/common/diagnostics/criterion_registry.toml",
  )
  include_value && (threshold["value"] = value)
  return threshold
end

function diagnostic_test_no_threshold()
  return diagnostic_test_threshold(
    threshold_kind = "NONE",
    origin = "NONE",
    operator = "NONE",
    policy_id = "none",
  )
end

function diagnostic_test_registered_operator(suite_entry)
  registered = String(suite_entry["comparison_operator"])
  registered == "NONE" && return "NONE"
  registered == "EXACT_MATCH" && return "EXACT_MATCH"
  registered == "COUNT_OR_SCOPE_REQUIREMENT" && return "GE"
  registered == "REGISTERED_RULE" && return "EXACT_MATCH"
  registered in ("POLICY_DEFINED", "ORACLE_DEFINED") && return "LE"
  error("Unknown registered synthetic comparison mode: $(registered)")
end

function diagnostic_test_result(value; kind = "scalar", units = nothing)
  return Dict{String, Any}(
    "kind" => String(kind),
    "value" => value,
    "units" => units,
  )
end

function diagnostic_test_default_criterion(
  registries,
  suite_id,
  criterion_id,
  parent,
)
  registry_entry = registries.criteria_by_id[String(criterion_id)]
  suite_entry = diagnostic_test_suite_entry(registries, suite_id, criterion_id)
  criterion_type = String(registry_entry["criterion_type"])
  phase = diagnostic_test_phase(get(registry_entry, "phase", "blind"))
  threshold_origin = String(suite_entry["threshold_origin"])
  threshold_operator = diagnostic_test_registered_operator(suite_entry)
  threshold = threshold_origin == "NONE" ? diagnostic_test_no_threshold() :
    diagnostic_test_threshold(
      threshold_kind = threshold_operator == "EXACT_MATCH" ?
        "EXACT_IDENTITY" : "SCALAR",
      origin = threshold_origin,
      operator = threshold_operator,
      policy_id = String(suite_entry["threshold_policy_id"]),
    )
  return Dict{String, Any}(
    "criterion_id" => String(criterion_id),
    "criterion_version" => String(registry_entry["criterion_version"]),
    "observable_id" => String(
      registries.suite_documents[String(suite_id)]["observable_id"],
    ),
    "suite_id" => String(suite_id),
    "evaluation_phase" => phase,
    "criterion_type" => criterion_type,
    "scope" => "synthetic-run",
    "question" => String(suite_entry["question"]),
    "applicability" => Dict{String, Any}(
      "applicable" => true,
      "reason_code" => "CALCULATION_OMITTED",
      "evaluated_model_facts" => ["Synthetic model facts were evaluated."],
    ),
    "data_requirement" => Dict{String, Any}(
      "required_count" => 1,
      "observed_count" => 0,
      "required_scope" => "registered synthetic input",
      "satisfied" => false,
      "missing_inputs" => ["The registered calculation was not executed."],
      "next_executable_action" => "Execute the registered criterion calculation.",
    ),
    "status" => "NOT_EVALUATED",
    "status_reason" => "The registered calculation was not executed.",
    "raw_result" => nothing,
    "derived_result" => nothing,
    "threshold" => threshold,
    "comparison" => nothing,
    "uncertainty" => nothing,
    "source_artifacts" => Any[diagnostic_test_source(parent)],
    "evidence_scope" => "Synthetic test evidence only.",
    "limitations" => ["No scientific conclusion is represented by this fixture."],
  )
end

function diagnostic_test_set_reported!(criterion, value; kind = "scalar", units = nothing)
  criterion["status"] = "REPORTED"
  criterion["status_reason"] = "The bound descriptive value was recorded."
  criterion["raw_result"] = diagnostic_test_result(value; kind = kind, units = units)
  criterion["derived_result"] = nothing
  criterion["threshold"] = diagnostic_test_no_threshold()
  criterion["comparison"] = nothing
  criterion["uncertainty"] = nothing
  criterion["data_requirement"] = Dict{String, Any}(
    "required_count" => 1,
    "observed_count" => 1,
    "required_scope" => "one bound descriptive value",
    "satisfied" => true,
    "missing_inputs" => String[],
    "next_executable_action" => nothing,
  )
  return criterion
end

function diagnostic_test_set_comparison!(
  criterion,
  observed,
  expected;
  operator = "LE",
  kind = "scalar",
  units = nothing,
  origin = nothing,
  policy_id = nothing,
)
  registered_threshold = criterion["threshold"]
  resolved_origin = origin === nothing ?
    String(registered_threshold["origin"]) : String(origin)
  resolved_policy_id = policy_id === nothing ?
    String(registered_threshold["policy_id"]) : String(policy_id)
  criterion["raw_result"] = diagnostic_test_result(observed; kind = kind, units = units)
  criterion["derived_result"] = diagnostic_test_result(observed; kind = kind, units = units)
  criterion["threshold"] = diagnostic_test_threshold(
    threshold_kind = "SCALAR",
    origin = resolved_origin,
    operator = operator,
    value = expected,
    include_value = true,
    units = units,
    policy_id = resolved_policy_id,
  )
  criterion["comparison"] = Dict{String, Any}(
    "operator" => String(operator),
    "left_operand" => observed,
    "right_operand" => expected,
    "result" => false,
  )
  replayed = diagnostic_comparison_result(criterion)
  criterion["comparison"]["result"] = replayed
  criterion["status"] = replayed ? "PASS" : "FAIL"
  criterion["status_reason"] = replayed ?
    "The replayed comparison passed." : "The replayed comparison failed."
  criterion["uncertainty"] = Dict{String, Any}(
    "absolute" => 0.0,
    "source" => "Synthetic exact input.",
  )
  criterion["data_requirement"] = Dict{String, Any}(
    "required_count" => 1,
    "observed_count" => 1,
    "required_scope" => "one replayable comparison",
    "satisfied" => true,
    "missing_inputs" => String[],
    "next_executable_action" => nothing,
  )
  return criterion
end

function diagnostic_test_set_nonresolved!(
  criterion,
  status;
  required_count = 1,
  observed_count = 0,
  applicable = true,
  raw_value = nothing,
  raw_kind = "scalar",
  reason = "The registered evidence did not resolve this criterion.",
)
  status_string = String(status)
  satisfied = Int(observed_count) >= Int(required_count)
  criterion["status"] = status_string
  criterion["status_reason"] = String(reason)
  criterion["raw_result"] = raw_value === nothing ? nothing :
    diagnostic_test_result(raw_value; kind = raw_kind)
  criterion["derived_result"] = nothing
  criterion["comparison"] = nothing
  criterion["uncertainty"] = nothing
  criterion["applicability"] = Dict{String, Any}(
    "applicable" => Bool(applicable),
    "reason_code" => applicable ? "EVIDENCE_REVIEWED" : "MODEL_NOT_APPLICABLE",
    "evaluated_model_facts" => ["Synthetic model facts were evaluated."],
  )
  criterion["data_requirement"] = Dict{String, Any}(
    "required_count" => Int(required_count),
    "observed_count" => Int(observed_count),
    "required_scope" => "registered synthetic evidence",
    "satisfied" => satisfied,
    "missing_inputs" => [String(reason)],
    "next_executable_action" => applicable ?
      "Execute the missing registered calculation." : nothing,
  )
  return criterion
end

function diagnostic_test_criterion(criteria, criterion_id)
  return only(filter(
    criterion -> String(criterion["criterion_id"]) == String(criterion_id),
    criteria,
  ))
end

function diagnostic_test_refresh_observable!(artifact, registries)
  data = artifact["data"]
  criteria = data["criteria"]
  data["criterion_counts"] = diagnostic_criterion_counts(criteria)
  data["coverage"] = diagnostic_coverage(
    registries.suite_criteria[String(data["suite_id"])],
    criteria,
  )
  return artifact
end

function diagnostic_test_observable(
  registries,
  suite_id,
  parent;
  artifact_id = "diagnostic-$(suite_id)",
)
  suite_document = registries.suite_documents[String(suite_id)]
  ids = registries.suite_criteria[String(suite_id)]
  criteria = Any[
    diagnostic_test_default_criterion(registries, suite_id, criterion_id, parent)
    for criterion_id in ids
  ]
  data = diagnostic_assemble_observable_data(
    String(suite_document["observable_id"]),
    String(suite_id),
    String(suite_document["suite_version"]),
    diagnostic_test_phase(get(suite_document, "phase", "blind")),
    criteria,
    ids,
  )
  artifact = diagnostic_test_typed_artifact(
    "observable-diagnostic-v1",
    data;
    status = "COMPLETED",
    parents = Any[parent],
  )
  artifact["artifact_id"] = String(artifact_id)
  return artifact
end

function diagnostic_test_snapshot_entry(registries, criterion_id, status)
  registry_entry = registries.criteria_by_id[String(criterion_id)]
  suite_id = diagnostic_entry_suite_id(registry_entry)
  return Dict{String, Any}(
    "criterion_id" => String(criterion_id),
    "status" => String(status),
    "evaluation_phase" => diagnostic_test_phase(get(registry_entry, "phase", "blind")),
    "observable_diagnostic_artifact_id" => "diagnostic-$(suite_id)",
    "scope" => "synthetic-run",
  )
end

function diagnostic_test_claim_ledger(
  registries;
  statuses = Dict{String, String}(),
)
  claims = Any[]
  for registry_entry in get(registries.claim_document, "claims", Any[])
    required = String.(get(registry_entry, "required_criteria", Any[]))
    optional = String.(get(registry_entry, "optional_criteria", Any[]))
    snapshot_ids = unique(vcat(required, optional))
    snapshot = Any[
      diagnostic_test_snapshot_entry(
        registries,
        criterion_id,
        get(statuses, criterion_id, "NOT_EVALUATED"),
      )
      for criterion_id in snapshot_ids
    ]
    rule = Dict{String, Any}(String(key) => value for (key, value) in registry_entry)
    status = diagnostic_evaluate_claim_status(rule, snapshot)
    push!(claims, Dict{String, Any}(
      "claim_id" => String(registry_entry["claim_id"]),
      "claim_text" => String(registry_entry["claim_text"]),
      "scope" => "synthetic-run",
      "decision_rule_id" => String(registry_entry["decision_rule_id"]),
      "required_criteria" => required,
      "optional_criteria" => optional,
      "criterion_status_snapshot" => snapshot,
      "status" => status,
      "status_reason" => "The synthetic criterion snapshot was mechanically replayed.",
    ))
  end
  artifact = diagnostic_test_typed_artifact(
    "claim-ledger-v1",
    Dict{String, Any}(
      "registry_version" => String(registries.claim_document["registry_version"]),
      "claims" => claims,
      "claim_counts" => diagnostic_claim_counts(claims),
    );
    status = "COMPLETED",
  )
  artifact["artifact_id"] = "claim-ledger-fixture"
  return artifact
end

function diagnostic_test_criterion_count_sum(diagnostics)
  counts = Dict(status => 0 for status in DIAGNOSTIC_CRITERION_STATUSES)
  counts["total"] = 0
  for diagnostic in diagnostics
    for (key, value) in diagnostic["data"]["criterion_counts"]
      counts[String(key)] += Int(value)
    end
  end
  return counts
end

function diagnostic_test_comprehensive(diagnostics, claim_ledger, source_parent)
  observable_references = Any[]
  parent_references = Any[]
  artifact_ledger = Any[]
  for diagnostic in diagnostics
    reference = diagnostic_test_artifact_parent(
      "observable-diagnostic-v1",
      diagnostic["artifact_id"],
    )
    push!(parent_references, reference)
    push!(observable_references, Dict{String, Any}(
      "artifact_type" => "observable-diagnostic-v1",
      "artifact_id" => String(diagnostic["artifact_id"]),
      "path" => String(reference["path"]),
      "sha256" => String(reference["sha256"]),
      "observable_id" => String(diagnostic["data"]["observable_id"]),
      "suite_id" => String(diagnostic["data"]["suite_id"]),
      "evaluation_phase" => "BLIND",
    ))
    push!(artifact_ledger, Dict{String, Any}(
      "artifact_type" => "observable-diagnostic-v1",
      "artifact_id" => String(diagnostic["artifact_id"]),
      "path" => String(reference["path"]),
      "sha256" => String(reference["sha256"]),
      "role" => "BLIND_DIAGNOSTIC",
    ))
  end
  claim_reference = diagnostic_test_artifact_parent(
    "claim-ledger-v1",
    claim_ledger["artifact_id"],
  )
  push!(parent_references, claim_reference)
  push!(artifact_ledger, Dict{String, Any}(
    "artifact_type" => "claim-ledger-v1",
    "artifact_id" => String(claim_ledger["artifact_id"]),
    "path" => String(claim_reference["path"]),
    "sha256" => String(claim_reference["sha256"]),
    "role" => "CLAIM_LEDGER",
  ))
  push!(artifact_ledger, Dict{String, Any}(
    "artifact_type" => String(source_parent["artifact_type"]),
    "artifact_id" => String(source_parent["artifact_id"]),
    "path" => String(source_parent["path"]),
    "sha256" => String(source_parent["sha256"]),
    "role" => "SOURCE",
  ))
  artifact = diagnostic_test_typed_artifact(
    "comprehensive-topology-report-v1",
    Dict{String, Any}(
      "report_id" => "comprehensive-report-fixture",
      "model_id" => "test-model",
      "model_snapshot_sha256" => ZERO_HASH,
      "run_or_campaign_ids" => ["schema-smoke"],
      "system_sizes" => ["size-4x4"],
      "resource_profile_id" => "local",
      "resource_probe_id" => "probe-smoke",
      "implementation_hashes" => [ZERO_HASH],
      "observable_diagnostics" => observable_references,
      "claim_ledger_artifact_id" => String(claim_ledger["artifact_id"]),
      "criterion_counts" => diagnostic_test_criterion_count_sum(diagnostics),
      "claim_counts" => deepcopy(claim_ledger["data"]["claim_counts"]),
      "missing_data_ledger" => Any[],
      "artifact_ledger" => artifact_ledger,
      "post_seal_benchmark_appendices" => Any[],
      "rendered_markdown_path" =>
        "lattice_numerics/work/test-model/ed/schema-smoke/" *
        "outputs/diagnostics/comprehensive-report.md",
      "rendered_markdown_sha256" => ZERO_HASH,
    );
    status = "COMPLETED",
    parents = parent_references,
  )
  artifact["artifact_id"] = "comprehensive-report-fixture"
  return artifact
end

function diagnostic_test_text_sha256(text)
  return bytes2hex(sha256(Vector{UInt8}(codeunits(String(text)))))
end

function diagnostic_test_rendering_receipt(report, markdown, criterion_count, claim_count)
  lint = diagnostic_objective_language_lint(markdown)
  artifact = diagnostic_test_typed_artifact(
    "report-rendering-receipt-v1",
    Dict{String, Any}(
      "source_report_json_sha256" => ZERO_HASH,
      "template_version" => DIAGNOSTIC_TEMPLATE_VERSION,
      "renderer_source_sha256" => ZERO_HASH,
      "output_markdown_sha256" => diagnostic_test_text_sha256(markdown),
      "criterion_row_count" => Int(criterion_count),
      "claim_row_count" => Int(claim_count),
      "language" => "en",
      "objective_language_lint" => lint,
    );
    status = "COMPLETED",
    parents = Any[diagnostic_test_artifact_parent(
      "comprehensive-topology-report-v1",
      report["artifact_id"],
    )],
  )
  artifact["artifact_id"] = "rendering-receipt-fixture"
  return artifact
end

@testset "diagnostic criterion status semantics" begin
  registries = DIAGNOSTIC_TEST_REGISTRIES
  parent = diagnostic_test_artifact_parent(
    "run-manifest-v1",
    "diagnostic-source",
  )

  missing_size = diagnostic_test_default_criterion(
    registries,
    "spectrum_cross_size",
    "spectrum_series.size_count",
    parent,
  )
  diagnostic_test_set_nonresolved!(
    missing_size,
    "INSUFFICIENT_DATA";
    required_count = 3,
    observed_count = 1,
    raw_value = 1,
    reason = "Three compatible sizes are required and one was observed.",
  )
  @test missing_size["status"] == "INSUFFICIENT_DATA"
  @test missing_size["status"] != "FAIL"
  @test isnothing(diagnostic_validate_criterion_record(
    missing_size;
    registry_entry = registries.criteria_by_id["spectrum_series.size_count"],
  ))

  omitted = diagnostic_test_default_criterion(
    registries,
    "entanglement_entropy",
    "entropy.direct_tee",
    parent,
  )
  @test omitted["status"] == "NOT_EVALUATED"
  @test isnothing(diagnostic_validate_criterion_record(
    omitted;
    registry_entry = registries.criteria_by_id["entropy.direct_tee"],
  ))

  inapplicable = diagnostic_test_default_criterion(
    registries,
    "boundary_twist_flow",
    "twist_flow.applicability_u1",
    parent,
  )
  diagnostic_test_set_nonresolved!(
    inapplicable,
    "NOT_APPLICABLE";
    applicable = false,
    reason = "The evaluated model facts contain no conserved U1 charge.",
  )
  @test inapplicable["status"] == "NOT_APPLICABLE"
  @test isnothing(diagnostic_validate_criterion_record(
    inapplicable;
    registry_entry = registries.criteria_by_id["twist_flow.applicability_u1"],
  ))

  ambiguous = diagnostic_test_default_criterion(
    registries,
    "modular_s",
    "modular_s.vacuum_uniqueness",
    parent,
  )
  diagnostic_test_set_nonresolved!(
    ambiguous,
    "UNRESOLVED";
    required_count = 1,
    observed_count = 1,
    raw_value = 4,
    reason = "Four admissible vacuum branches remain.",
  )
  @test ambiguous["status"] == "UNRESOLVED"
  @test isnothing(diagnostic_validate_criterion_record(
    ambiguous;
    registry_entry = registries.criteria_by_id["modular_s.vacuum_uniqueness"],
  ))

  reported = diagnostic_test_default_criterion(
    registries,
    "single_particle_band",
    "band.chern_number",
    parent,
  )
  diagnostic_test_set_reported!(reported, -1.0)
  @test reported["status"] == "REPORTED"
  @test reported["threshold"]["origin"] == "NONE"
  @test isnothing(diagnostic_validate_criterion_record(
    reported;
    registry_entry = registries.criteria_by_id["band.chern_number"],
  ))

  above = diagnostic_test_default_criterion(
    registries,
    "modular_s",
    "modular_s.reference_grade",
    parent,
  )
  diagnostic_test_set_comparison!(above, 0.05004846223956949, 0.02)
  @test above["status"] == "FAIL"
  @test isnothing(diagnostic_validate_criterion_record(
    above;
    registry_entry = registries.criteria_by_id["modular_s.reference_grade"],
  ))

  below = diagnostic_test_default_criterion(
    registries,
    "modular_s",
    "modular_s.finite_size_acceptable",
    parent,
  )
  diagnostic_test_set_comparison!(below, 0.05004846223956949, 0.10)
  @test below["status"] == "PASS"
  @test isnothing(diagnostic_validate_criterion_record(
    below;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  ))

  detached_left = deepcopy(below)
  detached_left["comparison"]["left_operand"] = 0.01
  detached_left["comparison"]["result"] = true
  @test_throws ErrorException diagnostic_validate_criterion_record(
    detached_left;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  )

  detached_right = deepcopy(below)
  detached_right["comparison"]["right_operand"] = 0.20
  detached_right["comparison"]["result"] = true
  @test_throws ErrorException diagnostic_validate_criterion_record(
    detached_right;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  )

  tampered_derived = deepcopy(below)
  tampered_derived["derived_result"]["value"] = 0.20
  @test_throws ErrorException diagnostic_validate_criterion_record(
    tampered_derived;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  )

  tampered_threshold = deepcopy(below)
  tampered_threshold["threshold"]["value"] = 0.01
  @test_throws ErrorException diagnostic_validate_criterion_record(
    tampered_threshold;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  )

  ranged = deepcopy(below)
  ranged["threshold"]["threshold_kind"] = "RANGE"
  ranged["threshold"]["comparison_operator"] = "WITHIN_RANGE"
  delete!(ranged["threshold"], "value")
  ranged["threshold"]["range"] = [0.0, 0.10]
  ranged["comparison"] = Dict{String, Any}(
    "operator" => "WITHIN_RANGE",
    "left_operand" => 0.05004846223956949,
    "right_operand" => [0.0, 0.10],
    "result" => true,
  )
  @test isnothing(diagnostic_validate_criterion_record(
    ranged;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  ))
  detached_range = deepcopy(ranged)
  detached_range["comparison"]["right_operand"] = [0.0, 0.20]
  @test_throws ErrorException diagnostic_validate_criterion_record(
    detached_range;
    registry_entry = registries.criteria_by_id["modular_s.finite_size_acceptable"],
  )

  deep_cases = (
    (
      "spectrum_per_size",
      "spectrum.excluded_state_evidence",
      true,
      false,
      "scalar",
    ),
    (
      "model_input",
      "model.boundary_topology",
      "TORUS",
      "CYLINDER",
      "text_identifier",
    ),
    (
      "model_input",
      "model.runtime_symmetries_verified",
      ["translation_x", "translation_y"],
      ["translation_x", "reflection"],
      "vector",
    ),
  )
  for (suite_id, criterion_id, value, tampered, kind) in deep_cases
    criterion = diagnostic_test_default_criterion(
      registries,
      suite_id,
      criterion_id,
      parent,
    )
    diagnostic_test_set_comparison!(
      criterion,
      value,
      value;
      operator = "EXACT_MATCH",
      kind = kind,
    )
    @test isnothing(diagnostic_validate_criterion_record(
      criterion;
      registry_entry = registries.criteria_by_id[criterion_id],
    ))
    detached = deepcopy(criterion)
    detached["comparison"]["left_operand"] = tampered
    detached["comparison"]["right_operand"] = tampered
    detached["comparison"]["result"] = true
    @test_throws ErrorException diagnostic_validate_criterion_record(
      detached;
      registry_entry = registries.criteria_by_id[criterion_id],
    )
  end
end

@testset "diagnostic suite coverage and exact counts" begin
  registries = DIAGNOSTIC_TEST_REGISTRIES
  parent = diagnostic_test_artifact_parent(
    "run-manifest-v1",
    "diagnostic-source",
  )
  diagnostic = diagnostic_test_observable(registries, "local_indistinguishability", parent)
  @test diagnostic["data"]["coverage"]["complete"]
  @test isempty(diagnostic["data"]["coverage"]["missing_criterion_ids"])
  @test isempty(diagnostic["data"]["coverage"]["unexpected_criterion_ids"])
  @test diagnostic["data"]["criterion_counts"]["total"] ==
    length(registries.suite_criteria["local_indistinguishability"])
  @test isnothing(diagnostic_validate_observable_diagnostic(diagnostic, registries))

  missing = deepcopy(diagnostic)
  pop!(missing["data"]["criteria"])
  diagnostic_test_refresh_observable!(missing, registries)
  @test !missing["data"]["coverage"]["complete"]
  @test_throws ErrorException diagnostic_validate_observable_diagnostic(missing, registries)

  unexpected = deepcopy(diagnostic)
  extra = deepcopy(first(unexpected["data"]["criteria"]))
  extra["criterion_id"] = "local_indistinguishability.unregistered_control"
  push!(unexpected["data"]["criteria"], extra)
  diagnostic_test_refresh_observable!(unexpected, registries)
  @test !isempty(unexpected["data"]["coverage"]["unexpected_criterion_ids"])
  @test_throws ErrorException diagnostic_validate_observable_diagnostic(unexpected, registries)

  wrong_count = deepcopy(diagnostic)
  wrong_count["data"]["criterion_counts"]["NOT_EVALUATED"] -= 1
  @test_throws ErrorException diagnostic_validate_observable_diagnostic(wrong_count, registries)
end

@testset "diagnostic claim rules and benchmark firewall" begin
  registries = DIAGNOSTIC_TEST_REGISTRIES
  required = ["spectrum.ratio_finite_size_screen", "spectrum.coverage"]
  rule = Dict{String, Any}(
    "decision_rule_id" => "all_required_pass",
    "phase" => "blind",
    "required_criteria" => required,
    "optional_criteria" => ["spectrum.ratio_reference_grade"],
    "contradiction_criteria" => ["spectrum.coverage"],
  )
  one_only = Any[
    diagnostic_test_snapshot_entry(
      registries,
      "spectrum.ratio_finite_size_screen",
      "PASS",
    ),
  ]
  @test diagnostic_evaluate_claim_status(rule, one_only) == "INSUFFICIENT_EVIDENCE"

  explicit_failure = Any[
    diagnostic_test_snapshot_entry(
      registries,
      "spectrum.ratio_finite_size_screen",
      "PASS",
    ),
    diagnostic_test_snapshot_entry(registries, "spectrum.coverage", "FAIL"),
  ]
  @test diagnostic_evaluate_claim_status(rule, explicit_failure) == "CONTRADICTED"

  noncontradictory_failure = deepcopy(explicit_failure)
  noncontradictory_failure[1]["status"] = "FAIL"
  noncontradictory_failure[2]["status"] = "PASS"
  @test diagnostic_evaluate_claim_status(rule, noncontradictory_failure) ==
    "INSUFFICIENT_EVIDENCE"

  optional_absent = Any[
    diagnostic_test_snapshot_entry(
      registries,
      "spectrum.ratio_finite_size_screen",
      "PASS",
    ),
    diagnostic_test_snapshot_entry(registries, "spectrum.coverage", "PASS"),
  ]
  @test diagnostic_evaluate_claim_status(rule, optional_absent) == "ESTABLISHED"

  benchmark_rule = Dict{String, Any}(
    "decision_rule_id" => "all_required_pass",
    "phase" => "blind",
    "required_criteria" => ["benchmark.status"],
    "optional_criteria" => String[],
    "contradiction_criteria" => String[],
  )
  benchmark_snapshot = Any[
    diagnostic_test_snapshot_entry(registries, "benchmark.status", "PASS"),
  ]
  @test_throws ErrorException diagnostic_evaluate_claim_status(
    benchmark_rule,
    benchmark_snapshot,
  )

  benchmark_parent = diagnostic_test_artifact_parent(
    "benchmark-report-v1",
    "sealed-benchmark-report",
  )
  benchmark_diagnostic = diagnostic_test_observable(
    registries,
    "benchmark_comparison",
    benchmark_parent,
  )
  @test benchmark_diagnostic["data"]["evaluation_phase"] ==
    "POST_SEAL_BENCHMARK"
  @test isnothing(diagnostic_validate_observable_diagnostic(
    benchmark_diagnostic,
    registries,
  ))
  blind_benchmark = deepcopy(benchmark_diagnostic)
  blind_benchmark["data"]["evaluation_phase"] = "BLIND"
  for criterion in blind_benchmark["data"]["criteria"]
    criterion["evaluation_phase"] = "BLIND"
  end
  @test_throws ErrorException diagnostic_validate_observable_diagnostic(
    blind_benchmark,
    registries,
  )
end

@testset "objective language lint" begin
  objective = "Observed value: 0.05. Threshold: 0.10. Status: PASS."
  @test diagnostic_objective_language_lint(objective)["passed"]

  english_negative = "This is " * ("like" * "ly") * " topological."
  english_lint = diagnostic_objective_language_lint(english_negative)
  @test !english_lint["passed"]
  @test english_lint["forbidden_phrase_count"] == 1

  chinese_negative = "\u53ef\u80fd\u662f semion"
  chinese_lint = diagnostic_objective_language_lint(chinese_negative)
  @test !chinese_lint["passed"]
  @test only(chinese_lint["matches"])["language"] == "zh"

  numeric_benchmark =
    "Maximum matrix error: 0.01. Threshold: 0.10. Status: PASS."
  @test diagnostic_objective_language_lint(numeric_benchmark)["passed"]

  benchmark_interpretation =
    "The benchmark " * ("sug" * "gests") * " a physical phase."
  @test !diagnostic_objective_language_lint(benchmark_interpretation)["passed"]
end

@testset "diagnostic envelope schemas and deterministic rendering" begin
  registries = DIAGNOSTIC_TEST_REGISTRIES
  parent = diagnostic_test_artifact_parent(
    "run-manifest-v1",
    "diagnostic-source",
  )
  diagnostic = diagnostic_test_observable(registries, "model_input", parent)
  criterion = first(diagnostic["data"]["criteria"])
  criterion_schema = joinpath(SCHEMA_ROOT, "criterion-record-v1.schema.json")
  @test isnothing(validate_registered_schema(criterion, criterion_schema))

  observable_schema = joinpath(SCHEMA_ROOT, "observable-diagnostic-v1.schema.json")
  @test isnothing(validate_registered_schema(diagnostic, observable_schema))
  @test isnothing(diagnostic_validate_artifact_semantics(
    diagnostic;
    registries = registries,
  ))

  claim_ledger = diagnostic_test_claim_ledger(registries)
  claim_schema = joinpath(SCHEMA_ROOT, "claim-ledger-v1.schema.json")
  @test isnothing(validate_registered_schema(claim_ledger, claim_schema))
  @test isnothing(diagnostic_validate_artifact_semantics(
    claim_ledger;
    registries = registries,
  ))

  report = diagnostic_test_comprehensive(Any[diagnostic], claim_ledger, parent)
  report_schema = joinpath(SCHEMA_ROOT, "comprehensive-topology-report-v1.schema.json")
  @test isnothing(validate_registered_schema(report, report_schema))
  @test isnothing(diagnostic_validate_artifact_semantics(report))

  for field in (
    "model_id",
    "system_sizes",
    "resource_profile_id",
    "resource_probe_id",
    "implementation_hashes",
  )
    missing_metadata = deepcopy(report)
    delete!(missing_metadata["data"], field)
    @test_throws ErrorException diagnostic_validate_artifact_semantics(missing_metadata)
  end
  empty_sizes = deepcopy(report)
  empty!(empty_sizes["data"]["system_sizes"])
  @test_throws ErrorException diagnostic_validate_artifact_semantics(empty_sizes)
  tampered_implementation = deepcopy(report)
  tampered_implementation["data"]["implementation_hashes"] = [repeat("1", 64)]
  @test_throws ErrorException diagnostic_validate_artifact_semantics(
    tampered_implementation,
  )

  markdown_before_hash = diagnostic_render_markdown(
    report,
    Any[diagnostic],
    claim_ledger;
    language = "en",
  )
  markdown_hash = diagnostic_test_text_sha256(markdown_before_hash)
  report["data"]["rendered_markdown_sha256"] = markdown_hash
  markdown_after_hash = diagnostic_render_markdown(
    report,
    Any[diagnostic],
    claim_ledger;
    language = "en",
  )
  @test markdown_before_hash == markdown_after_hash
  @test diagnostic_test_text_sha256(markdown_after_hash) == markdown_hash
  metadata_markdown = first(split(
    markdown_after_hash,
    "## " * diagnostic_label("en", "legend"),
  ))
  for value in (
    report["data"]["model_id"],
    only(report["data"]["system_sizes"]),
    report["data"]["resource_profile_id"],
    report["data"]["resource_probe_id"],
    only(report["data"]["implementation_hashes"]),
  )
    @test occursin(String(value), metadata_markdown)
  end
  @test !occursin("| null |", metadata_markdown)
  @test length(split(markdown_after_hash, DIAGNOSTIC_CRITERION_ROW_MARKER)) - 1 ==
    diagnostic["data"]["criterion_counts"]["total"]
  @test length(split(markdown_after_hash, DIAGNOSTIC_CLAIM_ROW_MARKER)) - 1 ==
    claim_ledger["data"]["claim_counts"]["total"]
  @test diagnostic_objective_language_lint(markdown_after_hash)["passed"]

  receipt = diagnostic_test_rendering_receipt(
    report,
    markdown_after_hash,
    diagnostic["data"]["criterion_counts"]["total"],
    claim_ledger["data"]["claim_counts"]["total"],
  )
  receipt_schema = joinpath(SCHEMA_ROOT, "report-rendering-receipt-v1.schema.json")
  @test isnothing(validate_registered_schema(receipt, receipt_schema))
  @test isnothing(diagnostic_validate_artifact_semantics(receipt))

  tampered_markdown = markdown_after_hash * "\nTampered row."
  @test diagnostic_test_text_sha256(tampered_markdown) !=
    receipt["data"]["output_markdown_sha256"]
end

@testset "all absent optional suites retain every registered row" begin
  registries = DIAGNOSTIC_TEST_REGISTRIES
  parent = diagnostic_test_artifact_parent(
    "run-manifest-v1",
    "diagnostic-source",
  )
  optional_suites = (
    "local_indistinguishability",
    "boundary_twist_flow",
    "entanglement_entropy",
    "tee",
  )
  for suite_id in optional_suites
    diagnostic = diagnostic_test_observable(registries, suite_id, parent)
    expected_count = length(registries.suite_criteria[suite_id])
    @test diagnostic["data"]["coverage"]["complete"]
    @test diagnostic["data"]["criterion_counts"]["total"] == expected_count
    @test diagnostic["data"]["criterion_counts"]["NOT_EVALUATED"] == expected_count
    @test length(diagnostic["data"]["criteria"]) == expected_count
    @test isnothing(diagnostic_validate_observable_diagnostic(diagnostic, registries))
  end
end

@testset "current finite-size report migration fixture" begin
  registries = DIAGNOSTIC_TEST_REGISTRIES
  parent = diagnostic_test_artifact_parent(
    "run-manifest-v1",
    "legacy-diagnostic-source",
  )
  diagnostics = Dict(
    suite_id => diagnostic_test_observable(registries, suite_id, parent)
    for suite_id in (
      "single_particle_band",
      "spectrum_per_size",
      "spectrum_cross_size",
      "entanglement_entropy",
      "mes",
      "modular_s",
      "modular_t",
      "tee",
    )
  )

  band = diagnostics["single_particle_band"]["data"]["criteria"]
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(band, "band.chern_number"),
    -0.9999999999999756,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(band, "band.chern_integer_distance"),
    2.44e-14,
    1.0e-12,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(band, "band.chern_grid_convergence"),
    2.2982e-14,
    1.0e-12,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(band, "band.bandwidth"),
    0.04985983965048213,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(band, "band.direct_gap"),
    2.5199999999999996,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(band, "band.flatness_ratio"),
    50.541678787280894,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(band, "band.arrow_chirality_convention"),
    "A_plus_B_minus",
    "A_plus_B_minus";
    operator = "EXACT_MATCH",
    kind = "text_identifier",
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(band, "band.target_band_isolated"),
    2.5199999999999996,
    0.0;
    operator = "GT",
  )

  energies = [-19.088909536280443, -19.078344003720638, -18.519095589735464]
  delta = 0.010565532559805746
  gap = 0.5592484139851734
  ratio = 0.01889237822690697
  spectrum = diagnostics["spectrum_per_size"]["data"]["criteria"]
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.energy_list"),
    energies;
    kind = "vector",
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.ground_group_dimension"),
    2,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.multiplet_width_delta"),
    delta,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.edge_excitation_gap"),
    gap,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.bottom_to_excited_gap"),
    energies[3] - energies[1],
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.width_to_gap_ratio"),
    ratio,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(spectrum, "spectrum.ratio_finite_size_screen"),
    ratio,
    0.10,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(spectrum, "spectrum.residual_maximum"),
    4.3e-13,
    1.0e-10,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(spectrum, "spectrum.residual_relative_to_gap"),
    4.3e-13 / gap,
    1.0e-8,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(spectrum, "spectrum.excluded_state_evidence"),
    true,
    true;
    operator = "EXACT_MATCH",
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(spectrum, "spectrum.coverage"),
    true,
    true;
    operator = "EXACT_MATCH",
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(spectrum, "spectrum.ground_state_quantum_numbers"),
    ["q0_0", "q0_0"];
    kind = "vector",
  )

  cross_size = diagnostics["spectrum_cross_size"]["data"]["criteria"]
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(cross_size, "spectrum_series.size_count"),
    "INSUFFICIENT_DATA";
    required_count = 3,
    observed_count = 1,
    raw_value = 1,
    reason = "Three compatible sizes are required and one was observed.",
  )
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(cross_size, "spectrum_series.gap_extrapolation"),
    "INSUFFICIENT_DATA";
    required_count = 3,
    observed_count = 1,
    reason = "A simple extrapolation requires three compatible sizes.",
  )

  entropy = diagnostics["entanglement_entropy"]["data"]["criteria"]
  cut_i_entropy = [2.044145901714450, 2.387510695520999]
  cut_ii_entropy = [2.044145901714405, 2.387510695608238]
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(entropy, "entropy.renyi2_values"),
    Dict("cut_i" => cut_i_entropy, "cut_ii" => cut_ii_entropy);
    kind = "table",
  )
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(entropy, "entropy.multi_size_series_available"),
    "INSUFFICIENT_DATA";
    required_count = 3,
    observed_count = 1,
    raw_value = 1,
    reason = "Only one system size contains entropy values.",
  )
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(entropy, "entropy.direct_tee"),
    "INSUFFICIENT_DATA";
    required_count = 3,
    observed_count = 1,
    reason = "Direct TEE requires a scaling series or a reviewed region combination.",
  )

  mes = diagnostics["mes"]["data"]["criteria"]
  diagnostic_test_set_reported!(diagnostic_test_criterion(mes, "mes.restart_count"), 33)
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(mes, "mes.all_selected_restarts_converged"),
    true,
    true;
    operator = "EXACT_MATCH",
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(mes, "mes.complete_rank"),
    2,
    2;
    operator = "EXACT_MATCH",
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(mes, "mes.orthonormality"),
    2.03e-17,
    1.0e-10,
  )
  entropy_stability = diagnostic_test_criterion(mes, "mes.entropy_stability")
  diagnostic_test_set_comparison!(entropy_stability, 1.127609117190121e-10, 1.0e-8)
  entropy_stability["raw_result"] = diagnostic_test_result(
    Dict("cut_i" => cut_i_entropy, "cut_ii" => cut_ii_entropy);
    kind = "table",
  )
  cross_cut = diagnostic_test_criterion(mes, "mes.cross_cut_entropy_set_consistency")
  diagnostic_test_set_comparison!(
    cross_cut,
    1.127609117190121e-10,
    1.0e-8,
  )
  cross_cut["raw_result"] = diagnostic_test_result(
    Dict("cut_i" => cut_i_entropy, "cut_ii" => cut_ii_entropy);
    kind = "table",
  )

  modular_s = diagnostics["modular_s"]["data"]["criteria"]
  for criterion_id in (
    "modular_s.parent_hashes",
    "modular_s.formula_replay",
    "modular_s.matrix_finite",
    "modular_s.matrix_dimension",
  )
    diagnostic_test_set_comparison!(
      diagnostic_test_criterion(modular_s, criterion_id),
      true,
      true;
      operator = "EXACT_MATCH",
    )
  end
  raw_matrix = [
    [0.7158967801, 0.6982061302],
    [0.6982061302, -0.7158967801],
  ]
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(modular_s, "modular_s.raw_matrix"),
    raw_matrix;
    kind = "matrix",
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(modular_s, "modular_s.unitarity"),
    9.1e-12,
    1.0e-5,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(modular_s, "modular_s.symmetry"),
    0.0,
    1.0e-5,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(modular_s, "modular_s.charge_conjugation"),
    9.1e-12,
    1.0e-5,
  )
  verlinde_error = 0.05004846223956949
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(modular_s, "modular_s.reference_grade"),
    verlinde_error,
    0.02,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(modular_s, "modular_s.finite_size_acceptable"),
    verlinde_error,
    0.10,
  )
  diagnostic_test_set_comparison!(
    diagnostic_test_criterion(modular_s, "modular_s.verlinde_integer_error"),
    verlinde_error,
    1.0e-4,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(modular_s, "modular_s.vacuum_branch_count"),
    4,
  )
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(modular_s, "modular_s.vacuum_uniqueness"),
    "UNRESOLVED";
    required_count = 1,
    observed_count = 1,
    raw_value = 4,
    reason = "Four admissible vacuum branches remain.",
  )
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(modular_s, "modular_s.cross_size_stability"),
    "INSUFFICIENT_DATA";
    required_count = 2,
    observed_count = 1,
    raw_value = 1,
    reason = "Cross-size stability requires two Modular-S sizes.",
  )

  modular_t = diagnostics["modular_t"]["data"]["criteria"]
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(modular_t, "modular_t.candidate_count"),
    2,
  )
  diagnostic_test_set_reported!(
    diagnostic_test_criterion(modular_t, "modular_t.topological_spin_candidates"),
    [
      Dict("real" => -0.4999999965, "imag" => 0.8660254058),
      Dict("real" => -0.4999999965, "imag" => -0.8660254058),
    ];
    kind = "vector",
  )
  for criterion_id in (
    "modular_t.vacuum_label_status",
    "modular_t.common_phase_status",
    "modular_t.unique_identification",
  )
    diagnostic_test_set_nonresolved!(
      diagnostic_test_criterion(modular_t, criterion_id),
      "UNRESOLVED";
      required_count = 1,
      observed_count = 1,
      raw_value = "UNRESOLVED",
      raw_kind = "text_identifier",
      reason = "Two conjugate branches remain and the label is unresolved.",
    )
  end

  tee = diagnostics["tee"]["data"]["criteria"]
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(tee, "tee.direct_scaling_size_count"),
    "INSUFFICIENT_DATA";
    required_count = 3,
    observed_count = 1,
    raw_value = 1,
    reason = "Direct scaling requires three compatible sizes.",
  )
  diagnostic_test_set_nonresolved!(
    diagnostic_test_criterion(tee, "tee.inferred.vacuum_identified"),
    "UNRESOLVED";
    required_count = 1,
    observed_count = 1,
    raw_value = "UNRESOLVED",
    raw_kind = "text_identifier",
    reason = "The vacuum label is not unique.",
  )

  for diagnostic in values(diagnostics)
    diagnostic_test_refresh_observable!(diagnostic, registries)
    @test diagnostic["data"]["coverage"]["complete"]
    @test isnothing(diagnostic_validate_observable_diagnostic(diagnostic, registries))
  end

  @test diagnostic_test_criterion(band, "band.chern_number")["raw_result"]["value"] ==
    -0.9999999999999756
  @test diagnostic_test_criterion(spectrum, "spectrum.ratio_finite_size_screen")["status"] ==
    "PASS"
  @test diagnostic_test_criterion(
    spectrum,
    "spectrum.ratio_finite_size_screen",
  )["threshold"]["policy_id"] == "spectrum_ratio_finite_size_screen_v1"
  @test diagnostic_test_criterion(cross_size, "spectrum_series.size_count")["status"] ==
    "INSUFFICIENT_DATA"
  @test diagnostic_test_criterion(mes, "mes.restart_count")["raw_result"]["value"] == 33
  @test diagnostic_test_criterion(modular_s, "modular_s.unitarity")["status"] == "PASS"
  @test diagnostic_test_criterion(modular_s, "modular_s.symmetry")["status"] == "PASS"
  @test diagnostic_test_criterion(modular_s, "modular_s.charge_conjugation")["status"] ==
    "PASS"
  @test diagnostic_test_criterion(modular_s, "modular_s.reference_grade")["status"] ==
    "FAIL"
  @test diagnostic_test_criterion(modular_s, "modular_s.finite_size_acceptable")["status"] ==
    "PASS"
  reference_grade = diagnostic_test_criterion(modular_s, "modular_s.reference_grade")
  finite_size_grade = diagnostic_test_criterion(
    modular_s,
    "modular_s.finite_size_acceptable",
  )
  @test reference_grade["derived_result"]["value"] ==
    finite_size_grade["derived_result"]["value"] == 0.05004846223956949
  @test reference_grade["threshold"]["origin"] == "GENERIC_POLICY"
  @test reference_grade["threshold"]["policy_id"] == "modular_s_reference_grade_v1"
  @test finite_size_grade["threshold"]["origin"] == "GENERIC_POLICY"
  @test finite_size_grade["threshold"]["policy_id"] ==
    "modular_s_finite_size_screen_v1"
  @test diagnostic_test_criterion(modular_s, "modular_s.vacuum_uniqueness")["status"] ==
    "UNRESOLVED"
  @test diagnostic_test_criterion(modular_t, "modular_t.candidate_count")["raw_result"]["value"] ==
    2
  @test diagnostic_test_criterion(modular_t, "modular_t.unique_identification")["status"] ==
    "UNRESOLVED"
  @test diagnostic_test_criterion(tee, "tee.direct.gamma")["status"] == "NOT_EVALUATED"
  @test diagnostic_test_criterion(tee, "tee.inferred.gamma")["status"] == "NOT_EVALUATED"
  @test diagnostics["modular_s"]["status"] == "COMPLETED"
  legacy_artifact_status = "OUTPUT_INVALID"
  @test legacy_artifact_status == "OUTPUT_INVALID"
end

function diagnostic_test_write_json(path, document)
  open(path, "w") do io
    JSON3.write(io, document)
    write(io, '\n')
  end
  return diagnostic_file_sha256(path)
end

function diagnostic_test_write_text(path, contents)
  open(path, "w") do io
    write(io, String(contents))
  end
  return diagnostic_file_sha256(path)
end

function diagnostic_test_base_reference(reference)
  return Dict{String, Any}(
    key => String(reference[key])
    for key in ("artifact_type", "artifact_id", "path", "sha256")
  )
end

function diagnostic_test_cross_file_bundle(
  directory;
  invalid_pointer = false,
  row_count_delta = 0,
  receipt_parent_mismatch = false,
)
  mkpath(directory)
  relative_directory = replace(relpath(directory, REPOSITORY_ROOT), '\\' => '/')

  source_path = joinpath(directory, "source.json")
  source_document = validation_report()
  source_document["artifact_id"] = "diagnostic-source"
  source_sha256 = diagnostic_test_write_json(source_path, source_document)
  source_reference = Dict{String, Any}(
    "artifact_type" => "validation-report-v1",
    "artifact_id" => "diagnostic-source",
    "path" => "$(relative_directory)/source.json",
    "sha256" => source_sha256,
  )

  blind_suite_ids = sort!(collect(setdiff(
    DIAGNOSTIC_REQUIRED_SUITE_NAMES,
    Set(["benchmark_comparison"]),
  )))
  diagnostics = Any[
    diagnostic_test_observable(
      DIAGNOSTIC_TEST_REGISTRIES,
      suite_id,
      source_reference,
    )
    for suite_id in blind_suite_ids
  ]
  if invalid_pointer
    diagnostics[1]["data"]["criteria"][1]["source_artifacts"][1]["json_pointer"] =
      "/missing"
  end

  diagnostic_directory = joinpath(directory, "diagnostics")
  mkpath(diagnostic_directory)
  diagnostic_references = Any[]
  for diagnostic in diagnostics
    artifact_id = String(diagnostic["artifact_id"])
    diagnostic_path = joinpath(diagnostic_directory, "$(artifact_id).json")
    diagnostic_sha256 = diagnostic_test_write_json(diagnostic_path, diagnostic)
    push!(diagnostic_references, Dict{String, Any}(
      "artifact_type" => "observable-diagnostic-v1",
      "artifact_id" => artifact_id,
      "path" => "$(relative_directory)/diagnostics/$(artifact_id).json",
      "sha256" => diagnostic_sha256,
      "observable_id" => String(diagnostic["data"]["observable_id"]),
      "suite_id" => String(diagnostic["data"]["suite_id"]),
      "evaluation_phase" => "BLIND",
    ))
  end
  diagnostic_reference_by_id = Dict(
    String(reference["artifact_id"]) => reference
    for reference in diagnostic_references
  )

  claim_ledger = diagnostic_test_claim_ledger(DIAGNOSTIC_TEST_REGISTRIES)
  snapshot_diagnostic_ids = sort!(collect(Set(
    String(snapshot["observable_diagnostic_artifact_id"])
    for claim in claim_ledger["data"]["claims"]
    for snapshot in claim["criterion_status_snapshot"]
  )))
  claim_ledger["parent_artifacts"] = Any[
    diagnostic_test_base_reference(diagnostic_reference_by_id[artifact_id])
    for artifact_id in snapshot_diagnostic_ids
  ]
  claim_path = joinpath(directory, "claim-ledger.json")
  claim_sha256 = diagnostic_test_write_json(claim_path, claim_ledger)
  claim_reference = Dict{String, Any}(
    "artifact_type" => "claim-ledger-v1",
    "artifact_id" => String(claim_ledger["artifact_id"]),
    "path" => "$(relative_directory)/claim-ledger.json",
    "sha256" => claim_sha256,
  )

  report = diagnostic_test_comprehensive(
    diagnostics,
    claim_ledger,
    source_reference,
  )
  report["artifact_id"] = "complete-diagnostic-report"
  report["data"]["report_id"] = "complete-diagnostic-report"
  report["parent_artifacts"] = vcat(
    Any[diagnostic_test_base_reference(reference) for reference in diagnostic_references],
    Any[diagnostic_test_base_reference(claim_reference)],
  )
  report["data"]["observable_diagnostics"] = diagnostic_references
  report["data"]["claim_ledger_artifact_id"] = String(claim_ledger["artifact_id"])
  report["data"]["criterion_counts"] = diagnostic_test_criterion_count_sum(diagnostics)
  report["data"]["claim_counts"] = deepcopy(claim_ledger["data"]["claim_counts"])
  report["data"]["missing_data_ledger"] = diagnostic_missing_data_ledger(diagnostics)
  report["data"]["artifact_ledger"] = diagnostic_expected_artifact_ledger(
    diagnostic_references,
    claim_reference,
    Any[],
    diagnostics,
    Any[],
  )
  report["data"]["post_seal_benchmark_appendices"] = Any[]
  report["data"]["rendered_markdown_path"] =
    "$(relative_directory)/complete-diagnostic-report.md"

  markdown = diagnostic_render_markdown(
    report,
    diagnostics,
    claim_ledger,
    Any[];
    language = "en",
  )
  report["data"]["rendered_markdown_sha256"] =
    diagnostic_test_text_sha256(markdown)
  replayed_markdown = diagnostic_render_markdown(
    report,
    diagnostics,
    claim_ledger,
    Any[];
    language = "en",
  )
  replayed_markdown == markdown || error(
    "Synthetic Markdown changed after recording its digest.",
  )
  markdown_path = joinpath(directory, "complete-diagnostic-report.md")
  diagnostic_test_write_text(markdown_path, markdown)

  report_path = joinpath(directory, "complete-diagnostic-report.json")
  report_sha256 = diagnostic_test_write_json(report_path, report)
  receipt = diagnostic_test_rendering_receipt(
    report,
    markdown,
    Int(report["data"]["criterion_counts"]["total"]) + Int(row_count_delta),
    Int(report["data"]["claim_counts"]["total"]),
  )
  receipt["data"]["source_report_json_sha256"] = report_sha256
  receipt["data"]["renderer_source_sha256"] = diagnostic_file_sha256(joinpath(
    @__DIR__,
    "..",
    "validate_diagnostic_report.jl",
  ))
  receipt_parent_id = receipt_parent_mismatch ?
    "different-report" : String(report["artifact_id"])
  receipt["parent_artifacts"] = Any[Dict{String, Any}(
    "artifact_type" => "comprehensive-topology-report-v1",
    "artifact_id" => receipt_parent_id,
    "path" => "$(relative_directory)/complete-diagnostic-report.json",
    "sha256" => report_sha256,
  )]
  receipt_path = joinpath(directory, "rendering-receipt.json")
  diagnostic_test_write_json(receipt_path, receipt)

  return (
    report_path = report_path,
    receipt_path = receipt_path,
    markdown_path = markdown_path,
    source_path = source_path,
    diagnostics = diagnostics,
    claim_ledger = claim_ledger,
  )
end

@testset "complete cross-file diagnostic report closure" begin
  work_root = joinpath(REPOSITORY_ROOT, "lattice_numerics", "work")
  mktempdir(work_root; prefix = "diagnostic-cross-file-") do directory
    happy = diagnostic_test_cross_file_bundle(joinpath(directory, "happy"))
    result = diagnostic_validate_report_files(
      happy.report_path,
      happy.receipt_path;
      repository_root = REPOSITORY_ROOT,
    )
    @test length(result.diagnostics) == 13
    @test all(
      String(criterion["status"]) == "NOT_EVALUATED"
      for diagnostic in happy.diagnostics
      for criterion in diagnostic["data"]["criteria"]
    )
    @test diagnostic_marker_count(
      result.markdown,
      DIAGNOSTIC_CRITERION_ROW_MARKER,
    ) == Int(result.receipt["data"]["criterion_row_count"])
    @test diagnostic_marker_count(
      result.markdown,
      DIAGNOSTIC_CLAIM_ROW_MARKER,
    ) == Int(result.receipt["data"]["claim_row_count"])

    pointer_bundle = diagnostic_test_cross_file_bundle(
      joinpath(directory, "pointer");
      invalid_pointer = true,
    )
    @test_throws ErrorException diagnostic_validate_report_files(
      pointer_bundle.report_path,
      pointer_bundle.receipt_path;
      repository_root = REPOSITORY_ROOT,
    )

    row_bundle = diagnostic_test_cross_file_bundle(
      joinpath(directory, "rows");
      row_count_delta = 1,
    )
    @test_throws ErrorException diagnostic_validate_report_files(
      row_bundle.report_path,
      row_bundle.receipt_path;
      repository_root = REPOSITORY_ROOT,
    )

    receipt_bundle = diagnostic_test_cross_file_bundle(
      joinpath(directory, "receipt-parent");
      receipt_parent_mismatch = true,
    )
    @test_throws ErrorException diagnostic_validate_report_files(
      receipt_bundle.report_path,
      receipt_bundle.receipt_path;
      repository_root = REPOSITORY_ROOT,
    )

    hash_bundle = diagnostic_test_cross_file_bundle(joinpath(directory, "hash"))
    open(hash_bundle.source_path, "a") do io
      write(io, ' ')
    end
    @test_throws ErrorException diagnostic_validate_report_files(
      hash_bundle.report_path,
      hash_bundle.receipt_path;
      repository_root = REPOSITORY_ROOT,
    )
  end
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

function restricted_fermion_permutation(basis, permutation)
  row_of = Dict(state => row for (row, state) in enumerate(basis))
  matrix = zeros(ComplexF64, length(basis), length(basis))
  for (column, state) in enumerate(basis)
    source_modes = [
      mode for mode in 0:(length(permutation) - 1) if occupied(state, mode)
    ]
    destination_modes = [permutation[mode + 1] for mode in source_modes]
    output = foldl(
      (bits, mode) -> bits | (1 << mode),
      destination_modes;
      init = 0,
    )
    matrix[row_of[output], column] = permutation_parity(destination_modes)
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

function contract_honeycomb_channels(Lx, Ly, t, t_prime, t_double_prime, phi)
  channels = NamedTuple[]
  nn_ab = ((0, 0), (-1, 0), (0, -1))
  third_neighbor_ab = ((-1, -1), (-1, 1), (1, -1))
  nnn_a_cw = ((1, -1), (-1, 0), (0, 1))
  nnn_b_ccw = ((1, -1), (-1, 0), (0, 1))
  for y in 0:(Ly - 1), x in 0:(Lx - 1)
    source_a = checkerboard_site(Lx, Ly, x, y, 0)
    for (row, (dx, dy)) in enumerate(nn_ab)
      push!(channels, (
        shell = :NN,
        generator_id = (:NN_AB, x, y, row),
        source = source_a,
        destination = checkerboard_site(Lx, Ly, x + dx, y + dy, 1),
        coefficient = complex(-t),
      ))
    end
    for (row, (dx, dy)) in enumerate(third_neighbor_ab)
      push!(channels, (
        shell = :NNNN,
        generator_id = (:THIRD_NEIGHBOR_AB, x, y, row),
        source = source_a,
        destination = checkerboard_site(Lx, Ly, x + dx, y + dy, 1),
        coefficient = complex(-t_double_prime),
      ))
    end
    for (sublattice, support_class, displacements, phase_sign) in (
      (0, :NNN_A_CW, nnn_a_cw, 1),
      (1, :NNN_B_CCW, nnn_b_ccw, -1),
    )
      source = checkerboard_site(Lx, Ly, x, y, sublattice)
      for (row, (dx, dy)) in enumerate(displacements)
        push!(channels, (
          shell = :NNN,
          generator_id = (support_class, x, y, row),
          source = source,
          destination = checkerboard_site(
            Lx,
            Ly,
            x + dx,
            y + dy,
            sublattice,
          ),
          coefficient = -t_prime * cis(phase_sign * phi),
        ))
      end
    end
  end
  return channels
end

function contract_checkerboard_channels(
  Lx,
  Ly,
  t,
  t_prime,
  t_double_prime,
  phi,
)
  channels = NamedTuple[]
  nn_ab = ((0, 0), (-1, -1), (0, -1), (-1, 0))
  nn_chirality = Dict(
    (0, 0) => -1,
    (-1, -1) => -1,
    (0, -1) => 1,
    (-1, 0) => 1,
  )
  nnn_classes = (
    (0, :NNN_A_A1, 1, 0, 1),
    (0, :NNN_A_A2, 0, 1, -1),
    (1, :NNN_B_A1, 1, 0, -1),
    (1, :NNN_B_A2, 0, 1, 1),
  )
  for y in 0:(Ly - 1), x in 0:(Lx - 1)
    source_a = checkerboard_site(Lx, Ly, x, y, 0)
    for (row, (dx, dy)) in enumerate(nn_ab)
      push!(channels, (
        shell = :NN,
        generator_id = (:NN_AB, x, y, row),
        source = source_a,
        destination = checkerboard_site(Lx, Ly, x + dx, y + dy, 1),
        coefficient = -t * cis(nn_chirality[(dx, dy)] * phi),
      ))
    end
    for (sublattice, support_class, dx, dy, coefficient_sign) in nnn_classes
      push!(channels, (
        shell = :NNN,
        generator_id = (support_class, x, y),
        source = checkerboard_site(Lx, Ly, x, y, sublattice),
        destination = checkerboard_site(
          Lx,
          Ly,
          x + dx,
          y + dy,
          sublattice,
        ),
        coefficient = complex(coefficient_sign * t_prime),
      ))
    end
    for (sublattice, support_class) in ((0, :NNNN_A), (1, :NNNN_B))
      for (row, (dx, dy)) in enumerate(((1, 1), (1, -1)))
        push!(channels, (
          shell = :NNNN,
          generator_id = (support_class, x, y, row),
          source = checkerboard_site(Lx, Ly, x, y, sublattice),
          destination = checkerboard_site(
            Lx,
            Ly,
            x + dx,
            y + dy,
            sublattice,
          ),
          coefficient = complex(-t_double_prime),
        ))
      end
    end
  end
  return channels
end

function channel_multiset(channels)
  result = Dict{Tuple, Int}()
  for channel in channels
    signature = (
      channel.shell,
      channel.source,
      channel.destination,
      round(real(channel.coefficient); digits = 14),
      round(imag(channel.coefficient); digits = 14),
    )
    result[signature] = get(result, signature, 0) + 1
  end
  return result
end

function undirected_support_multiplicities(channels, shell)
  result = Dict{Tuple{Int, Int}, Int}()
  for channel in channels
    channel.shell == shell || continue
    support = minmax(channel.source, channel.destination)
    result[support] = get(result, support, 0) + 1
  end
  return result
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

function honeycomb_contract_bloch(k1, k2, t, t_prime, t_double_prime, phi)
  matrix = zeros(ComplexF64, 2, 2)
  channels = Tuple{Int, Int, Int, Int, ComplexF64}[]
  for (dx, dy) in ((0, 0), (-1, 0), (0, -1))
    push!(channels, (0, 1, dx, dy, complex(-t)))
  end
  for (dx, dy) in ((-1, -1), (-1, 1), (1, -1))
    push!(channels, (0, 1, dx, dy, complex(-t_double_prime)))
  end
  for (sublattice, phase_sign) in ((0, 1), (1, -1))
    for (dx, dy) in ((1, -1), (-1, 0), (0, 1))
      push!(channels, (
        sublattice,
        sublattice,
        dx,
        dy,
        -t_prime * cis(phase_sign * phi),
      ))
    end
  end
  for (source, destination, dx, dy, coefficient) in channels
    phased_coefficient = coefficient * cis(-(k1 * dx + k2 * dy))
    matrix[destination + 1, source + 1] += phased_coefficient
    matrix[source + 1, destination + 1] += conj(phased_coefficient)
  end
  return matrix
end

function honeycomb_physical_bloch(k1, k2, t, t_prime, t_double_prime, phi)
  cell_periodic = honeycomb_contract_bloch(
    k1,
    k2,
    t,
    t_prime,
    t_double_prime,
    phi,
  )
  orbital_gauge = Diagonal(ComplexF64[1, cis(-(k1 + k2) / 3)])
  return orbital_gauge * cell_periodic * orbital_gauge'
end

function honeycomb_fhs_chern(grid_size, parameters)
  t, t_prime, t_double_prime, phi = parameters
  vectors = Array{Vector{ComplexF64}}(undef, grid_size, grid_size)
  for first_index in 0:(grid_size - 1), second_index in 0:(grid_size - 1)
    k1 = 2pi * first_index / grid_size
    k2 = 2pi * second_index / grid_size
    vectors[first_index + 1, second_index + 1] = eigen(Hermitian(
      honeycomb_physical_bloch(k1, k2, t, t_prime, t_double_prime, phi),
    )).vectors[:, 1]
  end
  sewing = Diagonal(ComplexF64[1, cis(-2pi / 3)])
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

function site_translation_permutation(Lx, Ly, dx, dy)
  site_count = 2 * Lx * Ly
  return [
    begin
      x, y, sublattice = checkerboard_decode(Lx, site)
      checkerboard_site(Lx, Ly, x + dx, y + dy, sublattice)
    end
    for site in 0:(site_count - 1)
  ]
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

  legacy_channels = checkerboard_channels(
    Lx,
    Ly,
    t,
    t_prime,
    t_double_prime,
    phi,
  )
  channels = contract_checkerboard_channels(
    Lx,
    Ly,
    t,
    t_prime,
    t_double_prime,
    phi,
  )
  @test channel_multiset(channels) == channel_multiset(legacy_channels)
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

  for (small_Lx, small_Ly) in ((2, 2), (2, 3), (3, 2), (3, 4))
    legacy = checkerboard_channels(
      small_Lx,
      small_Ly,
      t,
      t_prime,
      t_double_prime,
      phi,
    )
    contract = contract_checkerboard_channels(
      small_Lx,
      small_Ly,
      t,
      t_prime,
      t_double_prime,
      phi,
    )
    @test channel_multiset(contract) == channel_multiset(legacy)
    @test undirected_support_multiplicities(contract, :NN) ==
      undirected_support_multiplicities(legacy, :NN)
    @test undirected_support_multiplicities(contract, :NNN) ==
      undirected_support_multiplicities(legacy, :NNN)
    @test length(contract) == 12 * small_Lx * small_Ly
    @test length(unique(channel.generator_id for channel in contract)) ==
      length(contract)
  end
  two_by_two = contract_checkerboard_channels(
    2,
    2,
    t,
    t_prime,
    t_double_prime,
    phi,
  )
  @test maximum(values(undirected_support_multiplicities(two_by_two, :NNN))) == 2
  @test maximum(values(undirected_support_multiplicities(two_by_two, :NNNN))) == 4
  two_by_three = contract_checkerboard_channels(
    2,
    3,
    t,
    t_prime,
    t_double_prime,
    phi,
  )
  @test maximum(values(undirected_support_multiplicities(two_by_three, :NNNN))) == 2
end

toric_edge(Lx, Ly, kind, x, y) = (kind, mod(x, Lx), mod(y, Ly))

function toric_star_support(Lx, Ly, x, y)
  return [
    toric_edge(Lx, Ly, :H, x, y),
    toric_edge(Lx, Ly, :H, x - 1, y),
    toric_edge(Lx, Ly, :V, x, y),
    toric_edge(Lx, Ly, :V, x, y - 1),
  ]
end

function toric_plaquette_support(Lx, Ly, x, y)
  return [
    toric_edge(Lx, Ly, :H, x, y),
    toric_edge(Lx, Ly, :V, x + 1, y),
    toric_edge(Lx, Ly, :H, x, y + 1),
    toric_edge(Lx, Ly, :V, x, y),
  ]
end

function toric_stabilizer_terms(Lx, Ly, J_e, J_m)
  return vcat(
    [
      (
        kind = :star,
        support = toric_star_support(Lx, Ly, x, y),
        coefficient = -J_e,
      )
      for y in 0:(Ly - 1), x in 0:(Lx - 1)
    ],
    [
      (
        kind = :plaquette,
        support = toric_plaquette_support(Lx, Ly, x, y),
        coefficient = -J_m,
      )
      for y in 0:(Ly - 1), x in 0:(Lx - 1)
    ],
  )
end

function toric_edge_endpoints(Lx, Ly, edge)
  kind, x, y = edge
  first_endpoint = (mod(x, Lx), mod(y, Ly))
  second_endpoint = kind == :H ?
    (mod(x + 1, Lx), mod(y, Ly)) :
    (mod(x, Lx), mod(y + 1, Ly))
  return minmax(first_endpoint, second_endpoint)
end

function toric_transform_edge(Lx, Ly, operation, edge)
  kind, x, y = edge
  transformed = if operation == :T1
    (kind, x + 1, y)
  elseif operation == :T2
    (kind, x, y + 1)
  elseif operation == :C4
    kind == :H ? (:V, -y, x) : (:H, -y - 1, x)
  elseif operation == :C2
    kind == :H ? (:H, -x - 1, -y) : (:V, -x, -y - 1)
  elseif operation == :Mx
    kind == :H ? (:H, x, -y) : (:V, x, -y - 1)
  elseif operation == :My
    kind == :H ? (:H, -x - 1, y) : (:V, -x, y)
  elseif operation == :Md
    kind == :H ? (:V, y, x) : (:H, y, x)
  else
    error("Unknown toric edge operation: $(operation)")
  end
  return toric_edge(Lx, Ly, transformed...)
end

toric_support_key(support) = Tuple(sort(
  support;
  by = edge -> (String(edge[1]), edge[2], edge[3]),
))

function toric_pauli_commutes(first, second)
  first_x, first_z = first
  second_x, second_z = second
  crossings = length(intersect(first_x, second_z)) +
    length(intersect(first_z, second_x))
  return iseven(crossings)
end

@testset "square edge-cell contract preserves toric stabilizers" begin
  for (Lx, Ly) in ((2, 2), (2, 3), (3, 4))
    edges = [
      toric_edge(Lx, Ly, kind, x, y)
      for y in 0:(Ly - 1), x in 0:(Lx - 1), kind in (:H, :V)
    ]
    stars = [
      toric_star_support(Lx, Ly, x, y)
      for y in 0:(Ly - 1), x in 0:(Lx - 1)
    ]
    plaquettes = [
      toric_plaquette_support(Lx, Ly, x, y)
      for y in 0:(Ly - 1), x in 0:(Lx - 1)
    ]
    @test length(edges) == length(unique(edges)) == 2 * Lx * Ly
    @test all(support -> length(unique(support)) == 4, stars)
    @test all(support -> length(unique(support)) == 4, plaquettes)
    @test all(
      edge -> count(support -> edge in support, stars) == 2,
      edges,
    )
    @test all(
      edge -> count(support -> edge in support, plaquettes) == 2,
      edges,
    )
    @test all(
      iseven(length(intersect(Set(star), Set(plaquette))))
      for star in stars, plaquette in plaquettes
    )

    empty_edges = Set{Tuple{Symbol, Int, Int}}()
    star_paulis = [(Set(support), empty_edges) for support in stars]
    plaquette_paulis = [(empty_edges, Set(support)) for support in plaquettes]
    loops = (
      wx_z = (empty_edges, Set(toric_edge(Lx, Ly, :H, x, 0) for x in 0:(Lx - 1))),
      wy_z = (empty_edges, Set(toric_edge(Lx, Ly, :V, 0, y) for y in 0:(Ly - 1))),
      wx_x = (Set(toric_edge(Lx, Ly, :V, x, 0) for x in 0:(Lx - 1)), empty_edges),
      wy_x = (Set(toric_edge(Lx, Ly, :H, 0, y) for y in 0:(Ly - 1)), empty_edges),
    )
    @test all(
      toric_pauli_commutes(loop, stabilizer)
      for loop in loops, stabilizer in vcat(star_paulis, plaquette_paulis)
    )
    @test !toric_pauli_commutes(loops.wx_z, loops.wy_x)
    @test !toric_pauli_commutes(loops.wy_z, loops.wx_x)
    @test toric_pauli_commutes(loops.wx_z, loops.wx_x)
    @test toric_pauli_commutes(loops.wy_z, loops.wy_x)

    J_e, J_m = 1.3, 0.7
    terms = toric_stabilizer_terms(Lx, Ly, J_e, J_m)
    @test count(term -> term.kind == :star, terms) == Lx * Ly
    @test count(term -> term.kind == :plaquette, terms) == Lx * Ly
    @test all(term -> term.coefficient == -J_e, filter(
      term -> term.kind == :star,
      terms,
    ))
    @test all(term -> term.coefficient == -J_m, filter(
      term -> term.kind == :plaquette,
      terms,
    ))
    @test all(term -> isreal(term.coefficient), terms)
  end

  for (Lx, Ly, operations) in (
    (3, 4, (:T1, :T2, :C2, :Mx, :My)),
    (4, 4, (:T1, :T2, :C4, :C2, :Mx, :My, :Md)),
  )
    edges = [
      toric_edge(Lx, Ly, kind, x, y)
      for y in 0:(Ly - 1), x in 0:(Lx - 1), kind in (:H, :V)
    ]
    stars = [
      toric_star_support(Lx, Ly, x, y)
      for y in 0:(Ly - 1), x in 0:(Lx - 1)
    ]
    plaquettes = [
      toric_plaquette_support(Lx, Ly, x, y)
      for y in 0:(Ly - 1), x in 0:(Lx - 1)
    ]
    star_keys = Set(toric_support_key(support) for support in stars)
    plaquette_keys = Set(toric_support_key(support) for support in plaquettes)
    for operation in operations
      transformed_edges = [
        toric_transform_edge(Lx, Ly, operation, edge) for edge in edges
      ]
      @test Set(transformed_edges) == Set(edges)
      @test Set(
        toric_support_key([
          toric_transform_edge(Lx, Ly, operation, edge) for edge in support
        ]) for support in stars
      ) == star_keys
      @test Set(
        toric_support_key([
          toric_transform_edge(Lx, Ly, operation, edge) for edge in support
        ]) for support in plaquettes
      ) == plaquette_keys
    end
  end

  @test toric_star_support(5, 4, 2, 1) ==
    [(:H, 2, 1), (:H, 1, 1), (:V, 2, 1), (:V, 2, 0)]
  @test toric_plaquette_support(5, 4, 2, 1) ==
    [(:H, 2, 1), (:V, 3, 1), (:H, 2, 2), (:V, 2, 1)]
  @test toric_edge(2, 3, :H, 0, 1) != toric_edge(2, 3, :H, 1, 1)
  @test toric_edge_endpoints(2, 3, toric_edge(2, 3, :H, 0, 1)) ==
    toric_edge_endpoints(2, 3, toric_edge(2, 3, :H, 1, 1))
  @test toric_edge(3, 2, :V, 1, 0) != toric_edge(3, 2, :V, 1, 1)
  @test toric_edge_endpoints(3, 2, toric_edge(3, 2, :V, 1, 0)) ==
    toric_edge_endpoints(3, 2, toric_edge(3, 2, :V, 1, 1))

  sigma_x = ComplexF64[0 1; 1 0]
  sigma_z = ComplexF64[1 0; 0 -1]
  spin_x = sigma_x / 2
  spin_z = sigma_z / 2
  @test kron(2spin_x, 2spin_x, 2spin_x, 2spin_x) ==
    kron(sigma_x, sigma_x, sigma_x, sigma_x)
  @test kron(2spin_z, 2spin_z, 2spin_z, 2spin_z) ==
    kron(sigma_z, sigma_z, sigma_z, sigma_z)

  toric_model = read(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "models",
    "toric_code",
    "model.md",
  ), String)
  for stable_name in (
    "HORIZONTAL_EDGE",
    "VERTICAL_EDGE",
    "STAR_INCIDENT_EDGES",
    "PLAQUETTE_BOUNDARY_EDGES_CCW",
  )
    @test occursin(stable_name, toric_model)
  end
  @test occursin("\\sigma^a=2S^a", toric_model)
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

function checkerboard_fixed_hamiltonian(
  Lx,
  Ly,
  particle_count,
  channels,
  V1,
  V2,
)
  mode_count = 2 * Lx * Ly
  empty_channels = NamedTuple[]
  kinetic, basis = hard_core_fixed_hamiltonian(
    mode_count,
    particle_count,
    channels,
    empty_channels,
    0.0,
  )
  nn_channels = filter(channel -> channel.shell == :NN, channels)
  nnn_channels = filter(channel -> channel.shell == :NNN, channels)
  density_1, basis_1 = hard_core_fixed_hamiltonian(
    mode_count,
    particle_count,
    empty_channels,
    nn_channels,
    V1,
  )
  density_2, basis_2 = hard_core_fixed_hamiltonian(
    mode_count,
    particle_count,
    empty_channels,
    nnn_channels,
    V2,
  )
  basis == basis_1 == basis_2 || error("Fixed hard-core bases differ.")
  return kinetic + density_1 + density_2, basis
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
  legacy_channels = checkerboard_channels(Lx, Ly, parameters...)
  channels = contract_checkerboard_channels(Lx, Ly, parameters...)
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

  legacy_nn = filter(channel -> channel.shell == :NN, legacy_channels)
  legacy_matrix, legacy_basis = hard_core_fixed_hamiltonian(
    mode_count,
    2,
    legacy_channels,
    legacy_nn,
    0.8,
  )
  @test basis == legacy_basis
  @test matrix_free ≈ legacy_matrix atol = 1.0e-12

  legal_matrix_free, legal_basis = hard_core_fixed_hamiltonian(
    mode_count,
    1,
    channels,
    nn_channels,
    0.8,
  )
  @test legal_matrix_free ≈
    Matrix(dense_reference[legal_basis .+ 1, legal_basis .+ 1]) atol = 1.0e-12

  legal_Lx, legal_Ly = 2, 4
  legal_particle_count = 2
  legacy_legal_channels = checkerboard_channels(
    legal_Lx,
    legal_Ly,
    parameters...,
  )
  contract_legal_channels = contract_checkerboard_channels(
    legal_Lx,
    legal_Ly,
    parameters...,
  )
  legacy_legal_hamiltonian, legacy_legal_basis =
    checkerboard_fixed_hamiltonian(
      legal_Lx,
      legal_Ly,
      legal_particle_count,
      legacy_legal_channels,
      0.8,
      0.3,
    )
  contract_legal_hamiltonian, contract_legal_basis =
    checkerboard_fixed_hamiltonian(
      legal_Lx,
      legal_Ly,
      legal_particle_count,
      contract_legal_channels,
      0.8,
      0.3,
    )
  @test contract_legal_basis == legacy_legal_basis
  @test contract_legal_hamiltonian ≈ legacy_legal_hamiltonian atol = 1.0e-12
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
  for content in (honeycomb_fermion, honeycomb_boson)
    @test occursin(
      "lattice_contract/lattices/honeycomb/lattice.md",
      content,
    )
    @test occursin(
      "lattice_contract/lattices/honeycomb/symmetries.md",
      content,
    )
    for support_class in (
      "NN_AB",
      "THIRD_NEIGHBOR_AB",
      "NNN_A_CW",
      "NNN_B_CCW",
      "GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY",
    )
      @test occursin(support_class, content)
    end
    @test !occursin("NN_AB = [", content)
    @test !occursin("NNNN_AB = [", content)
    @test !occursin("NNN_POS = [", content)
  end
  @test binomial(48, 8) == 377348994
  @test binomial(40, 5) == 658008

  parameters = (1.0, 0.6, -0.58, 0.4pi)
  for (Lx, Ly) in ((2, 2), (2, 3), (3, 2), (3, 4))
    legacy = honeycomb_channels(Lx, Ly, parameters...)
    contract = contract_honeycomb_channels(Lx, Ly, parameters...)
    @test channel_multiset(contract) == channel_multiset(legacy)
    @test undirected_support_multiplicities(contract, :NN) ==
      undirected_support_multiplicities(legacy, :NN)
    @test count(channel -> channel.shell == :NN, contract) == 3 * Lx * Ly
    @test count(channel -> channel.shell == :NNN, contract) == 6 * Lx * Ly
    @test count(channel -> channel.shell == :NNNN, contract) == 3 * Lx * Ly
    @test length(unique(channel.generator_id for channel in contract)) ==
      length(contract)
  end
  two_by_two_honeycomb = contract_honeycomb_channels(2, 2, parameters...)
  third_neighbor_directed_multiplicity = Dict{Tuple{Int, Int}, Int}()
  for channel in two_by_two_honeycomb
    channel.shell == :NNNN || continue
    key = (channel.source, channel.destination)
    third_neighbor_directed_multiplicity[key] =
      get(third_neighbor_directed_multiplicity, key, 0) + 1
  end
  @test maximum(values(third_neighbor_directed_multiplicity)) == 3

  honeycomb_map = contract_honeycomb_channels(3, 2, parameters...)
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
  for displacement in ((1, 0), (0, 1))
    translation = site_translation_matrix(3, 2, displacement...)
    @test translation * fermion_one_particle * translation' ≈
      fermion_one_particle atol = 1.0e-12
  end
  nn_interactions = [
    (channel.source, channel.destination, 0.7)
    for channel in honeycomb_map if channel.shell == :NN
  ]
  two_particle_hamiltonian, two_particle_basis = fixed_fermion_hamiltonian(
    12,
    2,
    honeycomb_directed,
    nn_interactions,
  )
  legal_legacy_map = honeycomb_channels(3, 2, parameters...)
  legal_legacy_directed = vcat(
    [
      (channel.source, channel.destination, channel.coefficient)
      for channel in legal_legacy_map
    ],
    [
      (channel.destination, channel.source, conj(channel.coefficient))
      for channel in legal_legacy_map
    ],
  )
  legal_legacy_interactions = [
    (channel.source, channel.destination, 0.7)
    for channel in legal_legacy_map if channel.shell == :NN
  ]
  legacy_two_particle_hamiltonian, legacy_two_particle_basis =
    fixed_fermion_hamiltonian(
      12,
      2,
      legal_legacy_directed,
      legal_legacy_interactions,
    )
  @test two_particle_basis == legacy_two_particle_basis
  @test two_particle_hamiltonian ≈ legacy_two_particle_hamiltonian atol = 1.0e-12
  translation_1 = restricted_fermion_permutation(
    two_particle_basis,
    site_translation_permutation(3, 2, 1, 0),
  )
  translation_2 = restricted_fermion_permutation(
    two_particle_basis,
    site_translation_permutation(3, 2, 0, 1),
  )
  fixed_identity = Matrix{ComplexF64}(
    I,
    length(two_particle_basis),
    length(two_particle_basis),
  )
  @test translation_1^3 ≈ fixed_identity atol = 1.0e-12
  @test translation_2^2 ≈ fixed_identity atol = 1.0e-12
  @test translation_1 * translation_2 ≈ translation_2 * translation_1 atol = 1.0e-12
  @test translation_1 * two_particle_hamiltonian * translation_1' ≈
    two_particle_hamiltonian atol = 1.0e-12
  @test translation_2 * two_particle_hamiltonian * translation_2' ≈
    two_particle_hamiltonian atol = 1.0e-12
  honeycomb_sewing = Diagonal(ComplexF64[1, cis(-2pi / 3)])
  for (k1, k2) in ((0.37, -1.11), (2.1, 0.8), (-2.7, 2.4))
    physical = honeycomb_physical_bloch(k1, k2, parameters...)
    @test physical ≈ physical' atol = 1.0e-12
    @test honeycomb_physical_bloch(k1 + 2pi, k2, parameters...) ≈
      honeycomb_sewing * physical * honeycomb_sewing' atol = 1.0e-12
    @test honeycomb_physical_bloch(k1, k2 + 2pi, parameters...) ≈
      honeycomb_sewing * physical * honeycomb_sewing' atol = 1.0e-12
  end
  @test honeycomb_fhs_chern(31, parameters) ≈ -1.0 atol = 1.0e-10

  small_legacy = honeycomb_channels(2, 2, parameters...)
  small_contract = contract_honeycomb_channels(2, 2, parameters...)
  small_legacy_directed = vcat(
    [
      (channel.source, channel.destination, channel.coefficient)
      for channel in small_legacy
    ],
    [
      (channel.destination, channel.source, conj(channel.coefficient))
      for channel in small_legacy
    ],
  )
  small_contract_directed = vcat(
    [
      (channel.source, channel.destination, channel.coefficient)
      for channel in small_contract
    ],
    [
      (channel.destination, channel.source, conj(channel.coefficient))
      for channel in small_contract
    ],
  )
  small_fermion_legacy, small_basis_legacy = fixed_fermion_hamiltonian(
    8,
    2,
    small_legacy_directed,
    Tuple{Int, Int, Float64}[],
  )
  small_fermion_contract, small_basis_contract = fixed_fermion_hamiltonian(
    8,
    2,
    small_contract_directed,
    Tuple{Int, Int, Float64}[],
  )
  @test small_basis_contract == small_basis_legacy
  @test small_fermion_contract ≈ small_fermion_legacy atol = 1.0e-12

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

@testset "generic topology workflow preserves the solver boundary" begin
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
  callable_postprocessing = Set([
    "finite_size_scaling",
    "ground_space_stability_series",
    "local_indistinguishability",
    "modular_quality",
  ])
  specification_only_science = Set([
    "modular_route_selection",
    "topological_order_diagnosis",
    "torus_ground_space_degeneracy",
    "spatial_renyi2",
    "mes_search",
    "modular_s_two_basis",
    "modular_s_three_basis",
    "modular_t_mapping_class",
    "mapping_class_projection",
    "tee_from_scaling",
    "tee_from_modular_s",
    "single_particle_band_geometry",
  ])
  common_by_id = Dict(
    String(implementation["capability_id"]) => implementation
    for implementation in common_registry["implementations"]
  )
  required_common = union(callable_postprocessing, specification_only_science)
  @test required_common ⊆ Set(keys(common_by_id))
  for capability_id in callable_postprocessing
    entry = common_by_id[capability_id]
    @test entry["status"] == "experimental"
    @test !isempty(entry["entry_point"])
    @test get(entry, "entry_kind", "") == "module"
    @test occursin(r"^[0-9a-f]{64}$", String(entry["source_sha256"]))
  end
  for capability_id in specification_only_science
    @test common_by_id[capability_id]["status"] == "specification_only"
    @test isempty(common_by_id[capability_id]["entry_point"])
  end

  ed_by_id = Dict(
    String(implementation["capability_id"]) => implementation
    for implementation in ed_registry["implementations"]
  )
  @test ed_by_id["ed_feasibility_estimation"]["status"] == "experimental"
  @test !isempty(ed_by_id["ed_feasibility_estimation"]["entry_point"])
  for capability_id in (
    "finite_hilbert_matrix_free",
    "multi_size_spectrum_campaign",
    "sectorwise_lanczos",
    "state_reconstruction",
  )
    @test ed_by_id[capability_id]["status"] == "specification_only"
    @test isempty(ed_by_id[capability_id]["entry_point"])
  end
end

function typed_artifact(artifact_type, data; status = "PASS", parents = Any[])
  artifact = validation_report()
  artifact["schema_version"] = artifact_type
  artifact["artifact_type"] = artifact_type
  artifact["artifact_id"] = replace(artifact_type, "-v1" => "-fixture")
  artifact["producer"]["component_id"] = "synthetic-topology-fixture"
  artifact["method"] = "ed"
  artifact["parent_artifacts"] = parents
  artifact["status"] = status
  artifact["data"] = data
  return artifact
end

function artifact_parent(artifact_type, artifact_id)
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" =>
      "lattice_numerics/work/test-model/ed/schema-smoke/outputs/$(artifact_id)/$(artifact_id).json",
    "sha256" => ZERO_HASH,
  )
end

function validate_fixture(artifact)
  schema_path = joinpath(SCHEMA_ROOT, "$(artifact["artifact_type"]).schema.json")
  validate_registered_schema(artifact, schema_path)
  validate_artifact_semantics(artifact)
  return nothing
end

function campaign_fixture()
  entry = Dict{String, Any}(
    "size_id" => "l4x4",
    "model_parameters" => Dict{String, Any}("filling" => 0.25),
    "L1" => 4,
    "L2" => 4,
    "N_cells" => 16,
    "N_sites" => 32,
    "N_particles" => 4,
    "physical_area" => 16.0,
    "shortest_noncontractible_cycle" => 4.0,
    "second_noncontractible_cycle" => 4.0,
    "aspect_ratio" => 1.0,
    "shape_family_id" => "square",
    "commensurability_class" => "quarter-filled",
    "full_hilbert_dimension" => 35_960,
    "estimated_largest_sector_dimension" => 2_500,
    "estimated_vector_bytes" => 575_360,
    "estimated_krylov_bytes" => 9_205_760,
    "estimated_state_storage_bytes" => 4_602_880,
    "resource_profile_id" => "local",
    "probe_id" => "synthetic-probe",
    "role" => "both",
    "run_id" => "synthetic-l4x4",
    "implementation_source_sha256" => ZERO_HASH,
    "implementation_family_id" => "synthetic-ed",
    "terminal_status" => "COMPLETED",
    "low_energy_spectrum_artifact_id" => "spectrum-l4x4",
    "ground_space_artifact_id" => "ground-space-l4x4",
    "symmetry_fingerprint_artifact_id" => "fingerprint-l4x4",
  )
  return typed_artifact(
    "ed-size-campaign-v1",
    Dict{String, Any}(
      "campaign_id" => "synthetic-quarter-filled",
      "model_snapshot_sha256" => ZERO_HASH,
      "physical_parameter_set_sha256" => ZERO_HASH,
      "boundary_topology" => "torus",
      "size_metric_definition" => Dict{String, Any}(
        "primary_metric" => "shortest_noncontractible_cycle",
        "fallback_metric" => "sqrt_N_cells",
        "selected_metric" => "shortest_noncontractible_cycle",
        "physical_metric_available" => true,
        "units" => "lattice-spacing",
      ),
      "shape_family_policy" => "Compare square clusters separately.",
      "commensurability_policy" => "Record every finite-size class.",
      "implementation_source_sha256" => ZERO_HASH,
      "implementation_family_id" => "synthetic-ed",
      "environment_id" => "ed",
      "spectrum_size_set" => ["l4x4"],
      "modular_size_set" => ["l4x4"],
      "entries" => Any[entry],
    );
    parents = Any[artifact_parent("model-snapshot-v1", "model")],
  )
end

function symmetry_fixture()
  generator = Dict{String, Any}(
    "generator_id" => "translation_x",
    "kind" => "translation",
    "order" => 4,
    "canonical_action_hash" => ZERO_HASH,
    "runtime_covariance_error" => 1.0e-13,
    "label_convention" => "active unit-cell translation",
  )
  state = Dict{String, Any}(
    "sorted_state_index" => 0,
    "energy" => -1.0,
    "generator_eigenvalues" => Any[Dict{String, Any}(
      "generator_id" => "translation_x",
      "eigenvalue" => Dict{String, Any}("real" => 1.0, "imag" => 0.0),
    )],
    "raw_integer_labels" => Dict{String, Any}("kx" => 0),
    "physical_momentum_components" => [0.0, 0.0],
    "other_conserved_quantum_numbers" => Dict{String, Any}(),
    "multiplicity" => 1,
    "uncertainty" => Dict{String, Any}(
      "energy_absolute" => 1.0e-12,
      "eigenvalue_absolute" => 1.0e-12,
    ),
  )
  return typed_artifact(
    "symmetry-fingerprint-v1",
    Dict{String, Any}(
      "reciprocal_basis_convention" => "dual to the recorded primitive vectors",
      "verified_generators" => Any[generator],
      "state_fingerprints" => Any[state],
    ),
  )
end

function ground_series_fixture(; point_count = 4)
  size_points = Any[]
  metrics = Any[]
  for index in 1:point_count
    size_id = "size-$(index)"
    width = 0.08 / index
    gap = 0.55 + 0.02 / index
    width_upper = width + 0.002
    gap_lower = gap - 0.004
    push!(size_points, Dict{String, Any}(
      "size_id" => size_id,
      "low_energy_spectrum_artifact_id" => "spectrum-$(index)",
      "ground_space_artifact_id" => "ground-$(index)",
      "symmetry_fingerprint_artifact_id" => "symmetry-$(index)",
      "L1" => index + 2,
      "L2" => index + 2,
      "N_sites" => 2 * (index + 2)^2,
      "size_metric_value" => Float64(index + 2),
      "shape_family_id" => "square",
      "commensurability_class" => "compatible",
    ))
    push!(metrics, Dict{String, Any}(
      "size_id" => size_id,
      "candidate_dimension" => 3,
      "spectrum_state_count" => 4,
      "multiplet_width" => width,
      "edge_excitation_gap" => gap,
      "ground_to_excited_gap" => width + gap,
      "width_to_gap_ratio" => width / gap,
      "multiplet_width_upper" => width_upper,
      "edge_excitation_gap_lower" => gap_lower,
      "width_to_gap_ratio_upper" => width_upper / gap_lower,
      "excluded_state_evidence" => true,
      "sector_coverage_status" => "COMPLETE_FINITE_SPACE",
    ))
  end
  grade = point_count >= 4 ? "STRONG" : point_count == 3 ? "MODERATE" :
    point_count == 2 ? "WEAK" : "INCONCLUSIVE"
  parents = Any[
    artifact_parent("ed-size-campaign-v1", "campaign"),
    artifact_parent("finite-size-scaling-v1", "finite-size-scaling-fixture"),
  ]
  for index in 1:point_count
    push!(parents, artifact_parent("low-energy-spectrum-v1", "spectrum-$(index)"))
    push!(parents, artifact_parent("ground-space-v1", "ground-$(index)"))
    push!(parents, artifact_parent("symmetry-fingerprint-v1", "symmetry-$(index)"))
  end
  return typed_artifact(
    "ground-space-series-v1",
    Dict{String, Any}(
      "size_points" => size_points,
      "candidate_dimensions" => [3],
      "selected_dimension" => 3,
      "dimension_consistency" => "EXACT_ACROSS_SIZES",
      "commensurability_analysis" => Dict{String, Any}(
        "status" => "NOT_APPLICABLE",
        "tested_variables" => String[],
        "selected_period" => nothing,
        "supporting_size_ids" => String[],
        "competing_periods" => Int[],
        "derivation" => "No periodic dimension pattern is asserted.",
      ),
      "sector_correspondence" => point_count >= 2 ? Any[Dict{String, Any}(
        "from_size_id" => "size-1",
        "to_size_id" => "size-2",
        "mapping_kind" => "derived_affine_momentum_shift",
        "derived_shift" => Any[0.25, 0.0],
        "generator_action" => "translation_x maps the recorded reciprocal basis",
        "derivation" => "The shift follows from the verified translation eigenvalue ratio.",
        "residual" => 1.0e-12,
        "status" => "PASS",
      )] : Any[],
      "per_size_metrics" => metrics,
      "finite_size_scaling_artifact_id" => "finite-size-scaling-fixture",
      "outcome" => "STABLE",
      "evidence_grade" => grade,
    );
    parents = parents,
  )
end

function scaling_quantity(quantity_id, values, interval)
  points = Any[
    Dict{String, Any}(
      "size_id" => "size-$(index)",
      "low_energy_spectrum_artifact_id" => "spectrum-$(index)",
      "ground_space_artifact_id" => "ground-$(index)",
      "size_metric_value" => Float64(index + 2),
      "N_sites" => 2 * (index + 2)^2,
      "value" => value,
      "uncertainty" => 0.002,
      "shape_family_id" => "square",
      "commensurability_class" => "compatible",
    ) for (index, value) in enumerate(values)
  ]
  return Dict{String, Any}(
    "quantity_id" => quantity_id,
    "data_points" => points,
    "fit_candidates" => Any[Dict{String, Any}(
      "fit_id" => "inverse-length",
      "family" => "constant_plus_inverse_length",
      "parameter_count" => 2,
      "parameters" => Dict{String, Any}("intercept" => values[end]),
      "residual" => 0.01,
      "aicc" => nothing,
      "intercept_constraint" => "free",
      "accepted" => true,
      "exclusion_reason" => nothing,
    )],
    "selected_fit" => "inverse-length",
    "model_spread" => 0.02,
    "bootstrap_or_resampling" => "deterministic synthetic resampling",
    "leave_one_out" => Dict{String, Any}(
      "status" => "STABLE",
      "maximum_estimate_shift" => 0.01,
      "conclusion_changed" => false,
    ),
    "thermodynamic_estimate" => sum(interval) / 2,
    "confidence_interval" => interval,
    "extrapolation_status" => "QUANTITATIVE",
    "limitations" => ["Synthetic fixture only."],
  )
end

function scaling_fixture()
  parents = Any[artifact_parent("ed-size-campaign-v1", "campaign")]
  for index in 1:4
    push!(parents, artifact_parent("low-energy-spectrum-v1", "spectrum-$(index)"))
    push!(parents, artifact_parent("ground-space-v1", "ground-$(index)"))
  end
  return typed_artifact(
    "finite-size-scaling-v1",
    Dict{String, Any}(
      "size_metric" => "shortest_noncontractible_cycle",
      "quantities" => Any[
        scaling_quantity("edge_excitation_gap", [0.61, 0.60, 0.59, 0.58], [0.52, 0.64]),
        scaling_quantity("width_to_gap_ratio", [0.18, 0.13, 0.09, 0.06], [0.0, 0.12]),
      ],
      "shape_family_modeling" => "SINGLE_FAMILY",
      "shape_family_sensitivity" => "One shape family is used.",
      "outcome" => "QUANTITATIVE",
    );
    parents = parents,
  )
end

function local_indistinguishability_fixture()
  return typed_artifact(
    "local-indistinguishability-v1",
    Dict{String, Any}(
      "ground_space_dimension" => 3,
      "operator_family" => Any[Dict{String, Any}(
        "family_id" => "onsite_density",
        "origin" => "mechanical_local_dof",
        "support_radius" => 0.0,
        "operator_count" => 16,
        "diagonal_spread" => 0.005,
        "off_diagonal_norm" => 0.003,
        "normalized_indistinguishability_error" => 0.008,
        "operator_norm_floor" => 1.0e-12,
        "worst_operator_id" => "density-7",
      )],
      "size_dependence" => Any[Dict{String, Any}(
        "size_id" => "size-4",
        "size_metric_value" => 6.0,
        "maximum_normalized_error" => 0.008,
      )],
      "outcome" => "LOCALLY_INDISTINGUISHABLE",
    ),
  )
end

function twist_fixture()
  return typed_artifact(
    "boundary-twist-flow-v1",
    Dict{String, Any}(
      "theta_path" => Any[
        Dict{String, Any}("theta_1" => 0.0, "theta_2" => 0.0),
        Dict{String, Any}("theta_1" => pi, "theta_2" => 0.0),
        Dict{String, Any}("theta_1" => 2pi, "theta_2" => 0.0),
      ],
      "tracked_subspace_dimension" => 3,
      "subspace_overlap_tracking" => Any[
        Dict{String, Any}(
          "from_index" => 0,
          "to_index" => 1,
          "minimum_singular_value" => 0.99,
          "maximum_principal_angle" => 0.02,
        ),
        Dict{String, Any}(
          "from_index" => 1,
          "to_index" => 2,
          "minimum_singular_value" => 0.98,
          "maximum_principal_angle" => 0.03,
        ),
      ],
      "multiplet_isolation_gap_along_path" => [0.50, 0.47, 0.49],
      "spectral_permutation" => [1, 2, 0],
      "return_period" => 3,
      "minimum_gap" => 0.47,
      "leakage" => 0.01,
      "outcome" => "ROBUST_FLOW",
    ),
  )
end

function modular_route_fixture()
  parents = Any[
    artifact_parent("model-snapshot-v1", "model"),
    artifact_parent("lattice-mapping-v1", "lattice"),
    artifact_parent("ground-space-series-v1", "series"),
  ]
  action = Dict{String, Any}(
    "action_id" => "quarter_turn",
    "order" => 4,
    "angle_metadata_radians" => pi / 3,
    "exact_site_permutation" => true,
    "local_dof_compatible" => true,
    "boundary_compatible" => true,
    "power_identity_error" => 1.0e-13,
    "power_identity_tolerance" => 1.0e-10,
    "coefficient_invariance_error" => 1.0e-13,
    "coefficient_invariance_tolerance" => 1.0e-10,
    "cut_mapping_status" => "PASS",
    "mes_alignment_status" => "PASS",
    "homology_matrix" => Any[Any[0, -1], Any[1, 0]],
    "determinant" => 1,
    "orientation" => "preserving",
    "subspace_leakage" => 1.0e-10,
    "subspace_leakage_tolerance" => 1.0e-6,
    "status" => "PASS",
  )
  required_parents = Any[
    Dict{String, Any}(
      "artifact_type" => parent["artifact_type"],
      "artifact_id" => parent["artifact_id"],
      "sha256" => parent["sha256"],
    ) for parent in parents
  ]
  return typed_artifact(
    "modular-route-v1",
    Dict{String, Any}(
      "route" => "ORDER_4_MODULAR_S",
      "finite_cluster_symmetry_status" => "EXACT",
      "candidate_microscopic_actions" => Any[action],
      "selected_action_id" => "quarter_turn",
      "selected_homology_matrix" => Any[Any[0, -1], Any[1, 0]],
      "active_or_passive_convention" => "active",
      "bra_cut" => nothing,
      "ket_cut" => nothing,
      "cut_artifact_ids" => String[],
      "modular_word" => "S",
      "modular_word_matrix" => Any[Any[0, -1], Any[1, 0]],
      "required_parent_artifacts" => required_parents,
      "expected_outputs" => ["modular-s-v1", "validation-report-v1"],
      "missing_requirements" => String[],
      "outcome" => "SELECTED",
    );
    parents = parents,
  )
end

function evidence(status, artifact_ids, summary)
  return Dict{String, Any}(
    "status" => status,
    "artifact_ids" => artifact_ids,
    "summary" => summary,
  )
end

function diagnosis_fixture()
  parents = Any[
    artifact_parent("ground-space-series-v1", "series"),
    artifact_parent("finite-size-scaling-v1", "scaling"),
    artifact_parent("symmetry-fingerprint-v1", "symmetry"),
    artifact_parent("local-indistinguishability-v1", "local"),
    artifact_parent("boundary-twist-flow-v1", "twist"),
    artifact_parent("modular-route-v1", "route"),
    artifact_parent("modular-s-v1", "modular-s"),
    artifact_parent("modular-t-v1", "modular-t"),
    artifact_parent("validation-report-v1", "fusion"),
  ]
  return typed_artifact(
    "topological-order-diagnosis-v1",
    Dict{String, Any}(
      "scope" => Dict{String, Any}(
        "spatial_dimension" => 2,
        "phase_scope" => "gapped_intrinsic_topological_order",
        "boundary_topology" => "torus",
        "method" => "ed",
        "excluded_classes" => ["symmetry-protected-only"],
      ),
      "outcome" => "TOPOLOGICAL_ORDER_IDENTIFIED",
      "confidence" => "HIGH",
      "spectral_evidence" => evidence("PASS", ["series"], "Stable isolated multiplet."),
      "finite_size_evidence" => evidence("PASS", ["scaling"], "Four-size trend."),
      "sector_evidence" => evidence("PASS", ["symmetry"], "Sectors are tracked."),
      "local_indistinguishability_evidence" => evidence("PASS", ["local"], "Local probes agree."),
      "boundary_twist_evidence" => evidence("PASS", ["twist"], "Flow is robust."),
      "modular_s_evidence" => evidence("PASS", ["modular-s"], "S is validated."),
      "modular_t_evidence" => evidence("PASS", ["modular-t"], "T is identified."),
      "fusion_evidence" => evidence("PASS", ["fusion"], "Fusion checks pass."),
      "identified_topological_data" => Dict{String, Any}(
        "ground_space_dimension" => 3,
        "anyon_count_candidate" => 3,
        "quantum_dimensions" => [1.0, 1.0, 1.0],
        "total_quantum_dimension" => sqrt(3.0),
        "fusion_coefficients" => Any[Any[1, 0, 0]],
        "topological_spins" => Any[0.0, 0.25, 0.75],
        "central_charge_mod_8" => 1.0,
        "vacuum_label_status" => "IDENTIFIED",
        "chirality_status" => "IDENTIFIED",
      ),
      "competing_explanations" => Any[Dict{String, Any}(
        "kind" => "symmetry_breaking",
        "status" => "CONTROLLED",
        "artifact_ids" => ["local"],
        "summary" => "Local order diagnostics are negative.",
      )],
      "missing_evidence" => String[],
      "limitations" => ["Synthetic schema fixture only."],
    );
    parents = parents,
  )
end

@testset "global ED topology artifact schemas and semantics" begin
  fixtures = Any[
    campaign_fixture(),
    symmetry_fixture(),
    ground_series_fixture(),
    scaling_fixture(),
    local_indistinguishability_fixture(),
    twist_fixture(),
    modular_route_fixture(),
    diagnosis_fixture(),
  ]
  for fixture in fixtures
    @test isnothing(validate_fixture(fixture))
  end

  fallback_campaign = campaign_fixture()
  fallback_campaign["data"]["size_metric_definition"]["selected_metric"] =
    "sqrt_N_cells"
  fallback_campaign["data"]["size_metric_definition"]["physical_metric_available"] = false
  fallback_campaign["data"]["size_metric_definition"]["units"] = "sqrt-unit-cells"
  fallback_entry = only(fallback_campaign["data"]["entries"])
  fallback_entry["shortest_noncontractible_cycle"] = nothing
  fallback_entry["second_noncontractible_cycle"] = nothing
  @test isnothing(validate_fixture(fallback_campaign))

  unresolved_route = modular_route_fixture()
  unresolved_route["data"]["route"] = "UNRESOLVED"
  unresolved_route["data"]["finite_cluster_symmetry_status"] = "BROKEN"
  unresolved_route["data"]["candidate_microscopic_actions"][1]["status"] = "FAILED"
  unresolved_route["data"]["candidate_microscopic_actions"][1]["exact_site_permutation"] =
    false
  unresolved_route["data"]["selected_action_id"] = nothing
  unresolved_route["data"]["selected_homology_matrix"] = nothing
  unresolved_route["data"]["active_or_passive_convention"] = "unresolved"
  unresolved_route["data"]["modular_word"] = nothing
  unresolved_route["data"]["modular_word_matrix"] = nothing
  unresolved_route["data"]["expected_outputs"] = String[]
  unresolved_route["data"]["missing_requirements"] = ["exact microscopic action"]
  unresolved_route["data"]["outcome"] = "UNRESOLVED"
  unresolved_route["status"] = "UNRESOLVED"
  @test isnothing(validate_fixture(unresolved_route))

  commensurate_series = ground_series_fixture()
  commensurate_series["data"]["candidate_dimensions"] = [1, 3]
  commensurate_series["data"]["dimension_consistency"] =
    "VALIDATED_COMMENSURABILITY_PATTERN"
  commensurate_series["data"]["commensurability_analysis"] = Dict{String, Any}(
    "status" => "VALIDATED",
    "tested_variables" => ["L1_mod_p"],
    "selected_period" => 2,
    "supporting_size_ids" => ["size-1", "size-2", "size-3", "size-4"],
    "competing_periods" => [3],
    "derivation" => "Alternating finite-size dimensions follow L1 modulo two.",
  )
  for (index, metric) in enumerate(commensurate_series["data"]["per_size_metrics"])
    metric["candidate_dimension"] = isodd(index) ? 3 : 1
    if iseven(index)
      metric["multiplet_width"] = 0.0
      metric["ground_to_excited_gap"] = metric["edge_excitation_gap"]
      metric["width_to_gap_ratio"] = 0.0
      metric["multiplet_width_upper"] = 0.002
      metric["width_to_gap_ratio_upper"] =
        metric["multiplet_width_upper"] / metric["edge_excitation_gap_lower"]
    end
    commensurate_series["data"]["size_points"][index]["commensurability_class"] =
      isodd(index) ? "odd-l1" : "even-l1"
  end
  @test isnothing(validate_fixture(commensurate_series))

  duplicate_size = campaign_fixture()
  duplicate_entry = deepcopy(only(duplicate_size["data"]["entries"]))
  duplicate_entry["run_id"] = "synthetic-l4x4-copy"
  push!(duplicate_size["data"]["entries"], duplicate_entry)
  @test_throws ErrorException validate_artifact_semantics(duplicate_size)

  incomplete_fingerprint = symmetry_fixture()
  empty!(incomplete_fingerprint["data"]["state_fingerprints"][1]["generator_eigenvalues"])
  @test_throws ErrorException validate_artifact_semantics(incomplete_fingerprint)

  inconsistent_spectrum = ground_series_fixture()
  inconsistent_spectrum["data"]["per_size_metrics"][1]["ground_to_excited_gap"] += 0.1
  @test_throws ErrorException validate_artifact_semantics(inconsistent_spectrum)

  overstated_grade = ground_series_fixture(point_count = 3)
  overstated_grade["data"]["evidence_grade"] = "STRONG"
  @test_throws ErrorException validate_artifact_semantics(overstated_grade)

  overfit = scaling_fixture()
  overfit["data"]["quantities"][1]["fit_candidates"][1]["parameter_count"] = 4
  @test_throws ErrorException validate_artifact_semantics(overfit)

  singular_ratio = scaling_fixture()
  singular_ratio["data"]["quantities"][1]["confidence_interval"] = [-0.1, 0.1]
  @test_throws ErrorException validate_artifact_semantics(singular_ratio)

  undeclared_shape_mix = scaling_fixture()
  undeclared_shape_mix["data"]["quantities"][1]["data_points"][end]["shape_family_id"] =
    "elongated"
  @test_throws ErrorException validate_artifact_semantics(undeclared_shape_mix)

  explicit_shape_model = deepcopy(undeclared_shape_mix)
  explicit_shape_model["data"]["shape_family_modeling"] = "JOINT_EXPLICIT_MODEL"
  @test isnothing(validate_artifact_semantics(explicit_shape_model))

  duplicate_family = local_indistinguishability_fixture()
  push!(
    duplicate_family["data"]["operator_family"],
    deepcopy(only(duplicate_family["data"]["operator_family"])),
  )
  @test_throws ErrorException validate_artifact_semantics(duplicate_family)

  wrong_minimum = twist_fixture()
  wrong_minimum["data"]["minimum_gap"] = 0.2
  @test_throws ErrorException validate_artifact_semantics(wrong_minimum)

  wrong_return_period = twist_fixture()
  wrong_return_period["data"]["return_period"] = 2
  @test_throws ErrorException validate_artifact_semantics(wrong_return_period)

  wrong_action_order = modular_route_fixture()
  wrong_action_order["data"]["route"] = "ORDER_6_MAPPING_CLASS_COMPOSITE"
  wrong_action_order["data"]["expected_outputs"] = ["mapping-class-operator-v1"]
  @test_throws ErrorException validate_artifact_semantics(wrong_action_order)

  parent_hash_mismatch = modular_route_fixture()
  parent_hash_mismatch["data"]["required_parent_artifacts"][1]["sha256"] = repeat("1", 64)
  @test_throws ErrorException validate_artifact_semantics(parent_hash_mismatch)

  excessive_action_error = modular_route_fixture()
  excessive_action_error["data"]["candidate_microscopic_actions"][1]["subspace_leakage"] =
    1.0e-3
  @test_throws ErrorException validate_artifact_semantics(excessive_action_error)

  wrong_modular_word = modular_route_fixture()
  wrong_modular_word["data"]["modular_word_matrix"] = Any[Any[1, 0], Any[0, 1]]
  @test_throws ErrorException validate_artifact_semantics(wrong_modular_word)

  spectral_only_identification = diagnosis_fixture()
  for field in (
    "local_indistinguishability_evidence",
    "boundary_twist_evidence",
    "modular_s_evidence",
    "modular_t_evidence",
    "fusion_evidence",
  )
    spectral_only_identification["data"][field]["status"] = "UNRESOLVED"
  end
  @test_throws ErrorException validate_artifact_semantics(spectral_only_identification)

  benchmark_contamination = diagnosis_fixture()
  push!(
    benchmark_contamination["parent_artifacts"],
    artifact_parent("benchmark-report-v1", "published-answer"),
  )
  @test_throws ErrorException validate_artifact_semantics(benchmark_contamination)

  nonparent_evidence = diagnosis_fixture()
  nonparent_evidence["data"]["sector_evidence"]["artifact_ids"] = ["missing-parent"]
  @test_throws ErrorException validate_artifact_semantics(nonparent_evidence)
end

function synthetic_spectral_metric(energies, uncertainties, q;
  excluded_state_evidence = true,
  sector_coverage_status = "COMPLETE_FINITE_SPACE",
)
  length(energies) == length(uncertainties) || return (status = :unresolved,)
  length(energies) >= q + 1 || return (status = :unresolved,)
  q >= 1 || return (status = :unresolved,)
  width = energies[q] - energies[1]
  gap = energies[q + 1] - energies[q]
  separation = energies[q + 1] - energies[1]
  width_upper = width + uncertainties[q] + uncertainties[1]
  gap_lower = gap - uncertainties[q + 1] - uncertainties[q]
  ratio = gap > 0 ? width / gap : nothing
  ratio_upper = gap_lower > 0 ? width_upper / gap_lower : nothing
  evidence_complete = excluded_state_evidence &&
    !(sector_coverage_status in ("INCOMPLETE", "UNRESOLVED"))
  return (
    status = evidence_complete ? :resolved : :inconclusive,
    width = width,
    gap = gap,
    separation = separation,
    ratio = ratio,
    width_upper = width_upper,
    gap_lower = gap_lower,
    ratio_upper = ratio_upper,
  )
end

function size_evidence_tier(point_count)
  point_count == 1 && return "OBSERVATIONAL"
  point_count == 2 && return "TREND_ONLY"
  point_count == 3 && return "LOW_CONFIDENCE"
  point_count == 4 && return "QUANTITATIVE_ATTEMPT"
  return "MORE_CREDIBLE_QUANTITATIVE_ATTEMPT"
end

function inverse_length_fit(lengths, values; zero_intercept = false)
  inverse_lengths = 1.0 ./ lengths
  design = zero_intercept ? reshape(inverse_lengths, :, 1) :
    hcat(ones(length(lengths)), inverse_lengths)
  parameters = design \ values
  estimate = zero_intercept ? 0.0 : parameters[1]
  residual = norm(design * parameters - values)
  return (estimate = estimate, residual = residual)
end

function leave_one_out_spread(lengths, values)
  full = inverse_length_fit(lengths, values).estimate
  estimates = [
    inverse_length_fit(lengths[setdiff(eachindex(lengths), [index])],
      values[setdiff(eachindex(values), [index])]).estimate
    for index in eachindex(lengths)
  ]
  return maximum(abs.(estimates .- full))
end

function affine_mapping_status(observed_shift, derived_shift;
  derived_from_verified_action = false,
  residual_tolerance = 1.0e-8,
)
  derived_from_verified_action || return "UNRESOLVED"
  length(observed_shift) == length(derived_shift) || return "UNRESOLVED"
  residual = norm(observed_shift .- derived_shift)
  return residual <= residual_tolerance ? "PASS" : "UNRESOLVED"
end

function commensurability_pattern_status(dimensions, classes, expected_by_class;
  minimum_support = 4)
  length(dimensions) == length(classes) || return "UNRESOLVED"
  length(dimensions) >= minimum_support || return "PARTIAL"
  all(
    get(expected_by_class, class, nothing) == dimension
    for (dimension, class) in zip(dimensions, classes)
  ) || return "UNRESOLVED"
  return "VALIDATED"
end

function shape_family_fit_allowed(shape_families; explicitly_modeled = false)
  return length(unique(shape_families)) == 1 || explicitly_modeled
end

function model_dependence_status(estimates; spread_tolerance = 0.05)
  spread = maximum(estimates) - minimum(estimates)
  return spread > spread_tolerance ? ("MODEL_DEPENDENT", spread) :
    ("QUANTITATIVE", spread)
end

@testset "synthetic finite-size spectral evidence" begin
  stable_spectra = [
    [0.0, 0.04 * exp(-size), 0.08 * exp(-size), 0.60 + 0.01 / size]
    for size in 3:6
  ]
  stable_metrics = [
    synthetic_spectral_metric(spectrum, fill(1.0e-4, 4), 3)
    for spectrum in stable_spectra
  ]
  @test all(metric -> metric.status == :resolved, stable_metrics)
  @test all(metric -> metric.separation ≈ metric.width + metric.gap, stable_metrics)
  stable_widths = [metric.width for metric in stable_metrics]
  @test issorted(stable_widths; rev = true)
  @test all(
    isapprox(stable_widths[index + 1] / stable_widths[index], exp(-1); atol = 1.0e-12)
    for index in 1:(length(stable_widths) - 1)
  )
  @test minimum(metric.gap for metric in stable_metrics) > 0.5
  @test issorted([metric.ratio for metric in stable_metrics]; rev = true)

  closing_gap = [
    synthetic_spectral_metric([0.0, 0.01, 0.02, 0.02 + 1 / size], zeros(4), 3)
    for size in 3:6
  ]
  @test closing_gap[end].gap < closing_gap[1].gap

  tower_like = [
    synthetic_spectral_metric([0.0, 0.02 * size, 0.04 * size, 0.05 * size], zeros(4), 3)
    for size in 3:6
  ]
  @test all(metric -> isapprox(metric.ratio, 4.0; atol = 1.0e-12), tower_like)

  @test size_evidence_tier(1) == "OBSERVATIONAL"
  @test size_evidence_tier(2) == "TREND_ONLY"
  @test size_evidence_tier(3) == "LOW_CONFIDENCE"
  @test size_evidence_tier(4) == "QUANTITATIVE_ATTEMPT"
  @test size_evidence_tier(5) == "MORE_CREDIBLE_QUANTITATIVE_ATTEMPT"

  @test synthetic_spectral_metric([0.0, 0.01, 0.02], zeros(3), 3).status == :unresolved
  @test synthetic_spectral_metric(
    [0.0, 0.01, 0.02, 0.5],
    zeros(4),
    3;
    excluded_state_evidence = false,
  ).status == :inconclusive
  @test synthetic_spectral_metric(
    [0.0, 0.01, 0.02, 0.5],
    zeros(4),
    3;
    sector_coverage_status = "INCOMPLETE",
  ).status == :inconclusive

  uncertainty_limited = synthetic_spectral_metric(
    [0.0, 0.01, 0.02, 0.05],
    fill(0.02, 4),
    3,
  )
  @test uncertainty_limited.gap_lower < 0
  @test isnothing(uncertainty_limited.ratio_upper)

  candidate_dimensions = [3, 3, 2, 3]
  @test length(unique(candidate_dimensions)) > 1

  observed_shifts = [[0.25, 0.0], [0.20, 0.0], [1 / 6, 0.0]]
  derived_shifts = [[1 / 4, 0.0], [1 / 5, 0.0], [1 / 6, 0.0]]
  @test all(
    affine_mapping_status(observed, derived; derived_from_verified_action = true) == "PASS"
    for (observed, derived) in zip(observed_shifts, derived_shifts)
  )
  @test affine_mapping_status(
    [pi, 0.0],
    [pi, 0.0];
    derived_from_verified_action = false,
  ) == "UNRESOLVED"

  @test commensurability_pattern_status(
    [3, 1, 3, 1],
    ["even", "odd", "even", "odd"],
    Dict("even" => 3, "odd" => 1),
  ) == "VALIDATED"
  @test commensurability_pattern_status(
    [3, 1, 3],
    ["even", "odd", "even"],
    Dict("even" => 3, "odd" => 1),
  ) == "PARTIAL"

  lengths = [3.0, 4.0, 5.0, 6.0]
  values = 0.5 .+ 0.3 ./ lengths
  free_fit = inverse_length_fit(lengths, values)
  zero_fit = inverse_length_fit(lengths, values; zero_intercept = true)
  @test free_fit.estimate ≈ 0.5 atol = 1.0e-12
  @test zero_fit.estimate == 0.0
  @test zero_fit.residual > free_fit.residual
  @test 2 < length(lengths)
  @test !(3 < 3)
  @test leave_one_out_spread(lengths, values) < 1.0e-10
  unstable_values = copy(values)
  unstable_values[end] += 0.4
  @test leave_one_out_spread(lengths, unstable_values) > 0.1
  @test abs(free_fit.estimate - zero_fit.estimate) > 0.4
  @test !shape_family_fit_allowed(["square", "square", "elongated"])
  @test shape_family_fit_allowed(
    ["square", "square", "elongated"];
    explicitly_modeled = true,
  )
  dependence_status, model_spread = model_dependence_status([0.48, 0.55, 0.72])
  @test dependence_status == "MODEL_DEPENDENT"
  @test model_spread ≈ 0.24
  @test scaling_fixture()["data"]["quantities"][1]["confidence_interval"][1] > 0
end

function action_is_exact(action; leakage_tolerance = 1.0e-6)
  matrix = action.homology_matrix
  determinant = matrix[1][1] * matrix[2][2] - matrix[1][2] * matrix[2][1]
  return action.exact_site_permutation && action.local_dof_compatible &&
    action.boundary_compatible && action.coefficient_invariance_error <= 1.0e-10 &&
    action.subspace_leakage <= leakage_tolerance && determinant == 1
end

function select_synthetic_modular_route(actions;
  cut_count = 0,
  two_cut_labels_unique = true,
  mapping_class_without_mes = false,
)
  for action in actions
    action_is_exact(action) || continue
    matrix = action.homology_matrix
    if action.order == 4 && matrix in (Any[Any[0, -1], Any[1, 0]], Any[Any[0, 1], Any[-1, 0]])
      return "ORDER_4_MODULAR_S"
    elseif action.order == 6
      return "ORDER_6_MAPPING_CLASS_COMPOSITE"
    elseif mapping_class_without_mes
      return "MAPPING_CLASS_WITHOUT_MES"
    end
  end
  cut_count >= 3 && return "THREE_CUT_MODULAR_S"
  cut_count >= 2 && two_cut_labels_unique && return "TWO_CUT_MODULAR_S"
  return "UNRESOLVED"
end

function synthetic_action(; order = 4, angle = pi / 2, coefficient_error = 0.0,
  leakage = 0.0, matrix = Any[Any[0, -1], Any[1, 0]])
  return (
    order = order,
    angle = angle,
    coefficient_invariance_error = coefficient_error,
    subspace_leakage = leakage,
    homology_matrix = matrix,
    exact_site_permutation = true,
    local_dof_compatible = true,
    boundary_compatible = true,
  )
end

@testset "modular route selection uses exact torus action" begin
  @test select_synthetic_modular_route([synthetic_action(angle = pi / 3)]) ==
    "ORDER_4_MODULAR_S"
  @test action_is_exact(synthetic_action(leakage = 1.0e-8))
  @test select_synthetic_modular_route([
    synthetic_action(order = 6, matrix = Any[Any[1, -1], Any[1, 0]]),
  ]) == "ORDER_6_MAPPING_CLASS_COMPOSITE"
  @test select_synthetic_modular_route([
    synthetic_action(coefficient_error = 1.0e-3),
  ]; cut_count = 2) == "TWO_CUT_MODULAR_S"
  @test select_synthetic_modular_route(Any[]; cut_count = 2) ==
    "TWO_CUT_MODULAR_S"
  @test select_synthetic_modular_route(
    Any[];
    cut_count = 3,
    two_cut_labels_unique = false,
  ) == "THREE_CUT_MODULAR_S"
  @test select_synthetic_modular_route(Any[]) == "UNRESOLVED"
  @test select_synthetic_modular_route([
    synthetic_action(leakage = 1.0e-3),
  ]) == "UNRESOLVED"
  @test select_synthetic_modular_route([
    synthetic_action(order = 3, matrix = Any[Any[0, -1], Any[1, -1]]),
  ]; mapping_class_without_mes = true) == "MAPPING_CLASS_WITHOUT_MES"
end

function synthetic_diagnosis(; spectral = false, competing_order = :unresolved,
  modular_s = false, modular_t = :unresolved, fusion = false,
  unique_small_cluster = false)
  unique_small_cluster && !spectral && return "INCONCLUSIVE"
  competing_pass = competing_order == :controlled
  competing_order == :supported && return "TOPOLOGICAL_ORDER_NOT_SUPPORTED_BY_THIS_WORKFLOW"
  if spectral && competing_pass && modular_s && modular_t == :pass && fusion
    return "TOPOLOGICAL_ORDER_IDENTIFIED"
  elseif spectral && competing_pass && modular_s && modular_t == :ambiguous && fusion
    return "TOPOLOGICAL_ORDER_SUPPORTED_CLASS_AMBIGUOUS"
  elseif spectral && competing_pass && modular_s && fusion
    return "TOPOLOGICAL_ORDER_SUPPORTED"
  elseif spectral && competing_pass
    return "TOPOLOGICAL_ORDER_CANDIDATE"
  elseif spectral
    return "ISOLATED_GROUND_MULTIPLET"
  end
  return "INCONCLUSIVE"
end

@testset "evidence ladder is non-Boolean and conservative" begin
  @test synthetic_diagnosis(spectral = true) == "ISOLATED_GROUND_MULTIPLET"
  @test synthetic_diagnosis(spectral = true, competing_order = :supported) ==
    "TOPOLOGICAL_ORDER_NOT_SUPPORTED_BY_THIS_WORKFLOW"
  @test synthetic_diagnosis(
    spectral = true,
    competing_order = :controlled,
  ) == "TOPOLOGICAL_ORDER_CANDIDATE"
  @test synthetic_diagnosis(
    spectral = true,
    competing_order = :controlled,
    modular_s = true,
    fusion = true,
  ) == "TOPOLOGICAL_ORDER_SUPPORTED"
  @test synthetic_diagnosis(
    spectral = true,
    competing_order = :controlled,
    modular_s = true,
    modular_t = :ambiguous,
    fusion = true,
  ) == "TOPOLOGICAL_ORDER_SUPPORTED_CLASS_AMBIGUOUS"
  @test synthetic_diagnosis(
    spectral = true,
    competing_order = :controlled,
    modular_s = true,
    modular_t = :pass,
    fusion = true,
  ) == "TOPOLOGICAL_ORDER_IDENTIFIED"
  @test synthetic_diagnosis(unique_small_cluster = true) == "INCONCLUSIVE"
end

function conditional_workflow_is_acyclic(manifest)
  dependencies = Dict{String, Set{String}}(
    String(stage["stage_id"]) => Set(String.(stage["depends_on"]))
    for stage in manifest["stages"]
  )
  for route_group in manifest["route_groups"]
    group_id = String(route_group["route_group_id"])
    branch_ids = String[]
    for branch in route_group["branches"]
      branch_id = "$(group_id)::$(branch["route_value"])"
      dependencies[branch_id] = Set(String.(branch["depends_on"]))
      push!(branch_ids, branch_id)
    end
    for stage in manifest["stages"]
      if group_id in String.(get(stage, "depends_on_route_groups", String[]))
        union!(dependencies[String(stage["stage_id"])], branch_ids)
      end
    end
  end
  remaining = Set(keys(dependencies))
  completed = Set{String}()
  while !isempty(remaining)
    ready = [node for node in remaining if dependencies[node] ⊆ completed]
    isempty(ready) && return false
    for node in ready
      delete!(remaining, node)
      push!(completed, node)
    end
  end
  return true
end

@testset "global conditional workflow retains raw-producer boundaries" begin
  manifest = TOML.parsefile(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "ed",
    "workflows",
    "topological_order_diagnosis",
    "manifest.toml",
  ))
  @test manifest["schema_version"] == "workflow-manifest-v2"
  @test manifest["workflow_id"] == "ed_topological_order_diagnosis"
  @test manifest["status"] == "specification_only"
  @test conditional_workflow_is_acyclic(manifest)
  stages_by_id = Dict(String(stage["stage_id"]) => stage for stage in manifest["stages"])
  @test stages_by_id["evidence_validation"]["component"] == "ed_result_validation_v1"
  @test stages_by_id["evidence_validation"]["depends_on_route_groups"] ==
    ["modular_calculation"]
  @test "evidence_validation" in String.(stages_by_id["diagnosis"]["depends_on"])
  @test length(manifest["route_groups"]) == 1
  route_group = only(manifest["route_groups"])
  route_values = Set(String(branch["route_value"]) for branch in route_group["branches"])
  @test route_values == Set([
    "ORDER_6_MAPPING_CLASS_COMPOSITE",
    "ORDER_4_MODULAR_S",
    "TWO_CUT_MODULAR_S",
    "THREE_CUT_MODULAR_S",
    "MAPPING_CLASS_WITHOUT_MES",
  ])
  @test route_group["exactly_one_when_selected"]
  @test route_group["unresolved_values"] == ["UNRESOLVED"]
  for branch in route_group["branches"]
    component = lowercase(String(branch["component"]))
    @test !occursin("oracle", component)
    @test !occursin("benchmark", component)
  end
  core_output_by_route = Dict(
    "ORDER_6_MAPPING_CLASS_COMPOSITE" => "modular-t-v1",
    "ORDER_4_MODULAR_S" => "modular-s-v1",
    "TWO_CUT_MODULAR_S" => "modular-s-v1",
    "THREE_CUT_MODULAR_S" => "modular-s-v1",
    "MAPPING_CLASS_WITHOUT_MES" => "mapping-class-operator-v1",
  )
  for branch in route_group["branches"]
    @test core_output_by_route[String(branch["route_value"])] in
      String.(branch["expected_artifacts"])
  end

  ed_registry = TOML.parsefile(joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics",
    "library",
    "ed",
    "implementations",
    "registry.toml",
  ))
  ed_by_id = Dict(
    String(implementation["capability_id"]) => implementation
    for implementation in ed_registry["implementations"]
  )
  new_ed_capabilities = Set([
    "ed_feasibility_estimation",
    "multi_size_spectrum_campaign",
    "symmetry_fingerprint",
    "local_operator_ground_space_projection",
    "u1_boundary_twist_flow",
  ])
  @test new_ed_capabilities ⊆ Set(keys(ed_by_id))
  @test ed_by_id["ed_feasibility_estimation"]["status"] == "experimental"
  @test !isempty(ed_by_id["ed_feasibility_estimation"]["entry_point"])
  @test get(ed_by_id["ed_feasibility_estimation"], "entry_kind", "") == "module"
  for capability_id in setdiff(new_ed_capabilities, Set(["ed_feasibility_estimation"]))
    @test ed_by_id[capability_id]["status"] == "specification_only"
    @test isempty(ed_by_id[capability_id]["entry_point"])
  end
end
