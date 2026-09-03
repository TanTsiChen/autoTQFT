module NumericalSummaryCLITests

using JSON3
using LinearAlgebra
using SHA
using Test

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
const REPOSITORY_ROOT = normpath(joinpath(HARNESS_ROOT, "..", ".."))
const TOOLS_ROOT = joinpath(REPOSITORY_ROOT, "lattice_numerics", "tools")
const SUMMARY_ASSEMBLER_CLI = joinpath(TOOLS_ROOT, "assemble_numerical_validation_summary.jl")
const SUMMARY_RENDERER_CLI = joinpath(TOOLS_ROOT, "render_numerical_validation_summary.jl")
const SNAPSHOT_SHA256 = repeat("a", 64)
const RUN_RELATIVE_ROOT =
  "lattice_numerics/work/source.test/ed/run.test"

module SummaryReceiptValidatorHarness
const VALIDATOR_PATH = normpath(joinpath(
  @__DIR__, "..", "..", "..", "tools", "validate_artifact.jl",
))
include(VALIDATOR_PATH)
end

posix_path(parts...) = replace(joinpath(parts...), '\\' => '/')

function write_json_fixture(path, value)
  mkpath(dirname(path))
  bytes = JSON3.write(value) * "\n"
  open(path, "w") do io
    write(io, bytes)
  end
  return bytes2hex(sha256(codeunits(bytes)))
end

function fixture_artifact(artifact_type, artifact_id, data; parents = Any[], status = "COMPLETED")
  return Dict{String, Any}(
    "schema_version" => artifact_type,
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "run_id" => "run.test",
    "producer" => Dict{String, Any}(
      "kind" => "workflow", "component_id" => "cli-fixture", "component_version" => "1",
    ),
    "method" => "ed",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "cli-fixture",
      "version" => "1",
      "source_sha256" => SNAPSHOT_SHA256,
      "registry_status" => "run_local",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "status" => status,
    "model_snapshot_sha256" => SNAPSHOT_SHA256,
    "parent_artifacts" => parents,
    "numerical_controls" => Any[],
    "limitations" => String[],
    "payloads" => Any[],
    "data" => data,
  )
end

function complex_matrix(values)
  return Dict{String, Any}(
    "real" => [[Float64(real(value)) for value in row] for row in values],
    "imag" => [[Float64(imag(value)) for value in row] for row in values],
  )
end

function write_parent(fake_repository_root, relative_path, artifact)
  physical_path = joinpath(fake_repository_root, split(relative_path, '/')...)
  digest = write_json_fixture(physical_path, artifact)
  return Dict{String, Any}(
    "artifact" => artifact,
    "path" => relative_path,
    "sha256" => digest,
  )
end

function minimal_summary_request(fake_repository_root)
  scientific_root = "$(RUN_RELATIVE_ROOT)/outputs/scientific"
  ground_path = "$(scientific_root)/ground-space.json"
  ground_artifact = fixture_artifact(
    "ground-space-v1",
    "ground.size-1",
    Dict{String, Any}("size_id" => "size-1"),
  )
  ground_physical = joinpath(fake_repository_root, split(ground_path, '/')...)
  ground_digest = write_json_fixture(ground_physical, ground_artifact)
  ground_parent = Dict{String, Any}(
    "artifact_type" => "ground-space-v1",
    "artifact_id" => "ground.size-1",
    "path" => ground_path,
    "sha256" => ground_digest,
  )
  campaign_parent = Dict{String, Any}(
    "artifact_type" => "ed-size-campaign-v1",
    "artifact_id" => "campaign.test",
    "path" => "$(scientific_root)/campaign.json",
    "sha256" => SNAPSHOT_SHA256,
  )
  spectrum_parent = Dict{String, Any}(
    "artifact_type" => "low-energy-spectrum-v1",
    "artifact_id" => "spectrum.size-1",
    "path" => "$(scientific_root)/spectrum.json",
    "sha256" => SNAPSHOT_SHA256,
  )
  symmetry_parent = Dict{String, Any}(
    "artifact_type" => "symmetry-fingerprint-v1",
    "artifact_id" => "symmetry.size-1",
    "path" => "$(scientific_root)/symmetry.json",
    "sha256" => SNAPSHOT_SHA256,
  )

  series_artifact = fixture_artifact(
    "ground-space-series-v1",
    "ground-series.cli-test",
    Dict{String, Any}(
      "size_points" => Any[Dict{String, Any}(
        "size_id" => "size-1",
        "low_energy_spectrum_artifact_id" => "spectrum.size-1",
        "ground_space_artifact_id" => "ground.size-1",
        "symmetry_fingerprint_artifact_id" => "symmetry.size-1",
        "L1" => 4,
        "L2" => 4,
        "N_sites" => 16,
        "size_metric_value" => 4.0,
        "shape_family_id" => "square",
        "commensurability_class" => "generic",
      )],
      "candidate_dimensions" => [2],
      "selected_dimension" => 2,
      "per_size_metrics" => Any[Dict{String, Any}(
        "size_id" => "size-1",
        "candidate_dimension" => 2,
        "spectrum_state_count" => 3,
        "multiplet_width" => 0.2,
        "edge_excitation_gap" => 2.0,
        "ground_to_excited_gap" => 2.2,
        "multiplet_width_upper" => 0.3,
        "edge_excitation_gap_lower" => 1.5,
        "width_to_gap_ratio" => 0.1,
        "width_to_gap_ratio_upper" => 0.2,
        "excluded_state_evidence" => true,
        "sector_coverage_status" => "COMPLETE_FINITE_SPACE",
      )],
      "dimension_consistency" => "EXACT_ACROSS_SIZES",
      "commensurability_analysis" => Dict{String, Any}(
        "status" => "NOT_APPLICABLE",
        "tested_variables" => String[],
        "selected_period" => nothing,
        "supporting_size_ids" => String[],
        "competing_periods" => Int[],
        "derivation" => "single-size fixture",
      ),
      "sector_correspondence" => Any[],
      "finite_size_scaling_artifact_id" => nothing,
      "outcome" => "STABLE",
      "evidence_grade" => "INCONCLUSIVE",
    );
    parents = Any[campaign_parent, spectrum_parent, ground_parent, symmetry_parent],
  )
  series_binding = write_parent(
    fake_repository_root,
    "$(scientific_root)/ground-space-series.json",
    series_artifact,
  )

  t_artifact = fixture_artifact(
    "modular-t-v1",
    "modular-t.size-1",
    Dict{String, Any}(
      "outcome" => "UNIQUELY_IDENTIFIED",
      "common_phase_status" => "IDENTIFIED",
      "evidence" => ["validated mapping-class fixture"],
      "missing_evidence" => String[],
      "admissible_candidates" => Any[Dict{String, Any}(
        "candidate_id" => "candidate-1",
        "matrix" => complex_matrix([
          [1.0 + 0.0im, 0.0 + 0.0im],
          [0.0 + 0.0im, 0.0 + 1.0im],
        ]),
        "vacuum_label_status" => "IDENTIFIED",
      )],
    );
    parents = Any[ground_parent],
  )
  t_binding = write_parent(
    fake_repository_root,
    "$(scientific_root)/modular-t.json",
    t_artifact,
  )
  t_binding["size_id"] = "size-1"
  t_binding["shape_family_id"] = "square"
  t_binding["size_metric_value"] = 4.0
  t_binding["N_sites"] = 16
  t_binding["ground_space_artifact_id"] = "ground.size-1"

  validation_parents = Any[
    Dict{String, Any}(
      "artifact_type" => binding["artifact"]["artifact_type"],
      "artifact_id" => binding["artifact"]["artifact_id"],
      "path" => binding["path"],
      "sha256" => binding["sha256"],
    ) for binding in (series_binding, t_binding)
  ]
  validation_artifact = fixture_artifact(
    "validation-report-v1",
    "validation.cli-test",
    Dict{String, Any}(
      "outcome" => "PASS",
      "checks" => Any[Dict{String, Any}(
        "check_id" => "scientific-parent-closure",
        "status" => "PASS",
      )],
      "cross_file_checks_passed" => true,
    );
    parents = validation_parents,
    status = "PASS",
  )
  validation_binding = write_parent(
    fake_repository_root,
    "$(scientific_root)/validation-report.json",
    validation_artifact,
  )

  return Dict{String, Any}(
    "summary_metadata" => Dict{String, Any}(
      "summary_id" => "summary.cli-test",
      "model_id" => "model.test",
      "model_snapshot_sha256" => SNAPSHOT_SHA256,
      "run_or_campaign_ids" => ["run.test"],
      "system_sizes" => ["size-1"],
    ),
    "envelope" => Dict{String, Any}(
      "artifact_id" => "summary.cli-test",
      "run_id" => "run.test",
      "method" => "ed",
    ),
    "ground_space_series" => series_binding,
    "modular_t" => Any[t_binding],
    "evidence_validation" => validation_binding,
  )
end

function run_cli_capture(tool, arguments; environment = Dict{String, String}())
  active_project = Base.active_project()
  project_arguments = active_project === nothing ? String[] :
    ["--project=$(dirname(active_project))"]
  command = Cmd(vcat(
    String.(Base.julia_cmd().exec),
    project_arguments,
    ["--startup-file=no", tool],
    String.(arguments),
  ))
  command_environment = Dict{String, String}(
    String(key) => String(value) for (key, value) in ENV
  )
  command_environment["LATTICE_NUMERICS_DEBUG"] = "0"
  merge!(command_environment, environment)
  command = setenv(command, command_environment)
  stdout_buffer = IOBuffer()
  stderr_buffer = IOBuffer()
  process = run(pipeline(
    ignorestatus(command);
    stdout = stdout_buffer,
    stderr = stderr_buffer,
  ))
  return (
    exitcode = Int(process.exitcode),
    stdout = String(take!(stdout_buffer)),
    stderr = String(take!(stderr_buffer)),
  )
end

function run_test_cli(tool, arguments)
  result = run_cli_capture(tool, arguments)
  if result.exitcode != 0
    error(
      "CLI failed with exit $(result.exitcode): " *
      result.stderr * result.stdout,
    )
  end
  return result
end

@testset "summary CLI failures are plain and debug details are opt-in" begin
  wrong_arity = run_cli_capture(SUMMARY_ASSEMBLER_CLI, String[])
  @test wrong_arity.exitcode == 1
  @test occursin("Could not create the numerical summary.", wrong_arity.stderr)
  @test occursin("Reason: This command needs an input file", wrong_arity.stderr)
  @test occursin(
    "Next step: Provide the required arguments as shown in the example below.",
    wrong_arity.stderr,
  )
  @test occursin("Example:", wrong_arity.stderr)
  @test !occursin("Usage:", wrong_arity.stderr)
  @test !occursin("Stacktrace", wrong_arity.stderr)

  mktempdir() do directory
    missing = joinpath(directory, "missing-request.json")
    ordinary = run_cli_capture(SUMMARY_ASSEMBLER_CLI, [missing])
    @test ordinary.exitcode == 1
    @test occursin(
      "Reason: A required input file could not be found.",
      ordinary.stderr,
    )
    @test occursin(
      "Next step: Check the input-file path and try again.",
      ordinary.stderr,
    )
    @test !occursin("Technical details:", ordinary.stderr)
    @test !occursin("JSON input does not exist", ordinary.stderr)
    @test !occursin("sha-256", lowercase(ordinary.stderr))
    @test !occursin("schema", lowercase(ordinary.stderr))
    @test !occursin("Stacktrace", ordinary.stderr)

    debug = run_cli_capture(
      SUMMARY_ASSEMBLER_CLI,
      [missing];
      environment = Dict("LATTICE_NUMERICS_DEBUG" => "1"),
    )
    @test debug.exitcode == 1
    @test occursin("Technical details: JSON input does not exist", debug.stderr)
    @test occursin(missing, debug.stderr)
    @test !occursin("Stacktrace", debug.stderr)
  end
end

@testset "summary CLIs are byte-stable in the default fake run tree" begin
  mktempdir() do temporary_root
    fake_repository_root = joinpath(temporary_root, "fake-repository")
    mkpath(joinpath(fake_repository_root, "lattice_numerics", "work"))
    fake_artifact_root = joinpath(
      fake_repository_root, "lattice_numerics", "library", "common", "artifacts",
    )
    mkpath(fake_artifact_root)
    cp(
      joinpath(
        REPOSITORY_ROOT, "lattice_numerics", "library", "common", "artifacts",
        "artifact-types.toml",
      ),
      joinpath(fake_artifact_root, "artifact-types.toml"),
    )
    cp(
      joinpath(
        REPOSITORY_ROOT, "lattice_numerics", "library", "common", "artifacts", "schemas",
      ),
      joinpath(fake_artifact_root, "schemas"),
    )
    @test startswith(relpath(fake_repository_root, REPOSITORY_ROOT), "..")

    sentinel = joinpath(
      fake_repository_root,
      "lattice_numerics",
      "work",
      "preserved-run",
      "sentinel.txt",
    )
    mkpath(dirname(sentinel))
    write(sentinel, "preserve")

    request_directory = joinpath(temporary_root, "requests")
    assembler_request_path = joinpath(request_directory, "assemble.json")
    write_json_fixture(
      assembler_request_path,
      minimal_summary_request(fake_repository_root),
    )

    summary_relative_path =
      "$(RUN_RELATIVE_ROOT)/outputs/summary/numerical_validation_summary.json"
    markdown_relative_path =
      "$(RUN_RELATIVE_ROOT)/outputs/summary/numerical_validation_summary.md"
    receipt_relative_path =
      "$(RUN_RELATIVE_ROOT)/outputs/summary/numerical_validation_summary_rendering_receipt.json"
    summary_path = joinpath(fake_repository_root, split(summary_relative_path, '/')...)
    markdown_path = joinpath(fake_repository_root, split(markdown_relative_path, '/')...)
    receipt_path = joinpath(fake_repository_root, split(receipt_relative_path, '/')...)

    first_assembly = run_test_cli(
      SUMMARY_ASSEMBLER_CLI,
      [assembler_request_path, summary_path],
    )
    @test occursin("The numerical summary was created.", first_assembly.stderr)
    @test occursin("JSON: $(summary_path)", first_assembly.stderr)
    first_summary_bytes = read(summary_path)
    first_summary_hash = bytes2hex(sha256(first_summary_bytes))
    @test read(sentinel, String) == "preserve"
    run_test_cli(SUMMARY_ASSEMBLER_CLI, [assembler_request_path, summary_path])
    second_summary_bytes = read(summary_path)
    @test first_summary_bytes == second_summary_bytes
    @test first_summary_hash == bytes2hex(sha256(second_summary_bytes))

    summary = JSON3.read(String(second_summary_bytes), Dict{String, Any})
    schema_root = joinpath(
      REPOSITORY_ROOT, "lattice_numerics", "library", "common", "artifacts", "schemas",
    )
    @test isnothing(SummaryReceiptValidatorHarness.validate_registered_schema(
      summary,
      joinpath(schema_root, "numerical-validation-summary-v1.schema.json"),
    ))
    @test SummaryReceiptValidatorHarness.validate_direct_parent_schemas(
      summary, fake_repository_root,
    )
    @test Set(String.(keys(summary["data"]))) == Set([
      "summary_id",
      "model_id",
      "run_or_campaign_ids",
      "system_sizes",
      "generation_status",
      "sources",
      "ground_state_degeneracy",
      "modular_data",
      "source_selection_policy",
    ])
    @test length(summary["data"]["ground_state_degeneracy"]["per_size"]) == 1
    @test length(summary["data"]["modular_data"]["per_size"]) == 1
    renderer_request = Dict{String, Any}(
      "summary" => summary,
      "source_summary_file" => summary_path,
      "source_summary_path" => summary_relative_path,
      "source_summary_sha256" => first_summary_hash,
      "output_markdown_path" => markdown_relative_path,
    )
    renderer_request_path = joinpath(request_directory, "render.json")
    write_json_fixture(renderer_request_path, renderer_request)

    first_render = run_test_cli(
      SUMMARY_RENDERER_CLI,
      [renderer_request_path, markdown_path],
    )
    @test occursin("The readable numerical summary was created.", first_render.stderr)
    @test occursin("Markdown: $(markdown_path)", first_render.stderr)
    first_markdown = read(markdown_path, String)
    @test !isfile(receipt_path)
    @test !isdir(joinpath(dirname(markdown_path), "payloads"))
    headings = filter(
      line -> startswith(line, "#"),
      split(first_markdown, '\n'),
    )
    @test headings == [
      "# Numerical Results Summary",
      "## 1. Ground-state degeneracy",
      "## 2. Modular S and T matrices",
      "## Limitations",
    ]
    @test occursin(
      "The available data did not determine whether the ground-state count is stable",
      first_markdown,
    )
    @test ncodeunits(first_markdown) <= 64 * 1024
    @test read(sentinel, String) == "preserve"

    run_test_cli(SUMMARY_RENDERER_CLI, [renderer_request_path, markdown_path])
    second_markdown = read(markdown_path, String)
    @test first_markdown == second_markdown
    @test bytes2hex(sha256(codeunits(first_markdown))) ==
      bytes2hex(sha256(codeunits(second_markdown)))
    @test !isfile(receipt_path)
    @test read(sentinel, String) == "preserve"

    summary_directory = dirname(summary_path)
    @test posix_path(relpath(summary_directory, fake_repository_root)) ==
      "$(RUN_RELATIVE_ROOT)/outputs/summary"
    @test sort(readdir(summary_directory)) == [
      "numerical_validation_summary.json",
      "numerical_validation_summary.md",
    ]

    run_test_cli(
      SUMMARY_RENDERER_CLI,
      [renderer_request_path, markdown_path, receipt_path],
    )
    first_receipt_bytes = read(receipt_path)
    @test read(markdown_path, String) == first_markdown
    @test !isdir(joinpath(summary_directory, "payloads"))
    run_test_cli(
      SUMMARY_RENDERER_CLI,
      [renderer_request_path, markdown_path, receipt_path],
    )
    second_receipt_bytes = read(receipt_path)
    @test first_receipt_bytes == second_receipt_bytes
    @test bytes2hex(sha256(first_receipt_bytes)) ==
      bytes2hex(sha256(second_receipt_bytes))
    @test read(markdown_path, String) == first_markdown
    @test sort(readdir(summary_directory)) == [
      "numerical_validation_summary.json",
      "numerical_validation_summary.md",
      "numerical_validation_summary_rendering_receipt.json",
    ]

    receipt = JSON3.read(String(second_receipt_bytes), Dict{String, Any})
    @test isnothing(SummaryReceiptValidatorHarness.validate_registered_schema(
      receipt,
      joinpath(schema_root, "numerical-summary-rendering-receipt-v1.schema.json"),
    ))
    @test receipt["data"]["source_summary_sha256"] == first_summary_hash
    @test receipt["data"]["output_markdown_sha256"] ==
      bytes2hex(sha256(codeunits(second_markdown)))
    @test receipt["data"]["output_markdown_bytes"] == ncodeunits(second_markdown)
    @test receipt["data"]["deterministic_ordering"]["passed"]
    externalized = receipt["data"]["externalized_payloads"]
    @test isempty(externalized)
    @test length(receipt["payloads"]) == 1
    @test only(receipt["payloads"])["role"] == "rendered_markdown"
    @test !occursin("External payload:", second_markdown)

    @test SummaryReceiptValidatorHarness.validate_numerical_summary_rendering_receipt(
      receipt, fake_repository_root,
    )
    tampered_markdown = second_markdown * "\n"
    write(markdown_path, tampered_markdown)
    tampered_receipt = deepcopy(receipt)
    tampered_digest = bytes2hex(sha256(codeunits(tampered_markdown)))
    tampered_receipt["data"]["output_markdown_sha256"] = tampered_digest
    tampered_receipt["data"]["output_markdown_bytes"] = ncodeunits(tampered_markdown)
    markdown_payload = only(filter(
      payload -> String(payload["role"]) == "rendered_markdown",
      tampered_receipt["payloads"],
    ))
    markdown_payload["sha256"] = tampered_digest
    @test_throws ErrorException SummaryReceiptValidatorHarness.validate_numerical_summary_rendering_receipt(
      tampered_receipt, fake_repository_root,
    )
  end
end

@testset "diagnostic and replay entry points do not invoke workspace cleanup" begin
  protected_tools = [
    SUMMARY_ASSEMBLER_CLI,
    SUMMARY_RENDERER_CLI,
    joinpath(TOOLS_ROOT, "render_diagnostic_report.jl"),
    joinpath(TOOLS_ROOT, "validate_diagnostic_report.jl"),
    joinpath(TOOLS_ROOT, "export_diagnostics.jl"),
  ]
  for tool in protected_tools
    source = read(tool, String)
    @test !occursin("with_fresh_workspace", source)
    @test !occursin("run_in_fresh_workspace", source)
  end
end

@testset "concise summary rendering has no unused payload writer path" begin
  renderer_source = read(SUMMARY_RENDERER_CLI, String)
  @test !occursin("buffered_payload_writer", renderer_source)
  @test !occursin("payload_output_directory", renderer_source)
  @test !occursin("payload_repository_prefix", renderer_source)

  core_renderer_source = read(joinpath(
    REPOSITORY_ROOT, "lattice_numerics", "harness", "src", "reporting",
    "NumericalSummaryRenderer.jl",
  ), String)
  @test !occursin("payload_writer", core_renderer_source)

  validator_source = read(joinpath(TOOLS_ROOT, "validate_artifact.jl"), String)
  @test !occursin("replay_writer", validator_source)
end

include("model_snapshot_summary.jl")
include("planned_execution_summary.jl")

end
