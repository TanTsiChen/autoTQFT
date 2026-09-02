module ResourceInitializerCLITestHarness
include(normpath(joinpath(
  @__DIR__, "..", "..", "..", "tools", "init_resources.jl",
)))
end

module ResourceProbeCLITestHarness
include(normpath(joinpath(
  @__DIR__, "..", "..", "..", "tools", "probe_resources.jl",
)))
end

module PlainErrorFormatterTestHarness
include(normpath(joinpath(
  @__DIR__, "..", "..", "..", "tools", "diagnostic_cli_common.jl",
)))
end

function resource_cli_fake_repository(parent)
  root = joinpath(parent, "fake-resource-repository")
  project_directory = joinpath(
    root,
    "lattice_numerics",
    "environments",
    "diagnostics",
  )
  mkpath(project_directory)
  mkpath(joinpath(root, "lattice_numerics", "resources"))
  write(
    joinpath(project_directory, "Project.toml"),
    "[deps]\nTOML = \"fa267f1f-6049-4f14-aa54-33bafae1ed76\"\n",
  )
  write(
    joinpath(root, "lattice_numerics", "environments", "registry.toml"),
    """
    schema_version = "environment-registry-v1"

    [[environments]]
    id = "diagnostics"
    project = "lattice_numerics/environments/diagnostics/Project.toml"
    smoke_imports = ["TOML"]

    [environments.capability_probes]
    structured_toml = ["TOML"]
    """,
  )
  write(
    joinpath(root, ".gitignore"),
    "lattice_numerics/resources/local/\n",
  )
  run(pipeline(`git -C $root init -q`; stdout = devnull, stderr = devnull))
  return realpath(root)
end

@testset "plain resource setup and computer-check messages" begin
  mktempdir() do directory
    repository_root = resource_cli_fake_repository(directory)
    setup_output = IOBuffer()
    profile_path = ResourceInitializerCLITestHarness.run_initializer(
      ["--all-environments"];
      repository_root = repository_root,
      output = setup_output,
    )
    setup_message = String(take!(setup_output))
    @test profile_path ==
      "lattice_numerics/resources/local/default/profile.toml"
    @test occursin(
      "The Result-processing software settings were saved to ",
      setup_message,
    )
    @test occursin("The computer setup was saved to ", setup_message)
    @test occursin("Setup finished.", setup_message)
    @test occursin("No packages were installed.", setup_message)
    @test occursin(
      "This step did not test whether the software can run.",
      setup_message,
    )
    @test !occursin("schema", lowercase(setup_message))
    @test !occursin("resource profile", lowercase(setup_message))

    preserved_output = IOBuffer()
    ResourceInitializerCLITestHarness.run_initializer(
      ["--all-environments"];
      repository_root = repository_root,
      output = preserved_output,
    )
    @test occursin(
      "were already present and were left unchanged.",
      String(take!(preserved_output)),
    )

    check_output = IOBuffer()
    details_path = ResourceProbeCLITestHarness.run_probe(
      [
        "--probe-id", "check-1", "--all-environments",
        "--require", "structured_toml",
      ];
      repository_root = repository_root,
      output = check_output,
    )
    check_message = String(take!(check_output))
    @test details_path ==
      "lattice_numerics/resources/local/default/probes/check-1.json"
    @test occursin("The computer check finished.", check_message)
    @test occursin("Available:", check_message)
    @test occursin("Missing:", check_message)
    @test occursin("Could not check:", check_message)
    @test occursin("Details were saved to ", check_message)
    @test !occursin("resource probe", lowercase(check_message))
    @test !occursin("capability", lowercase(check_message))
    @test !occursin("schema", lowercase(check_message))
  end

  mktempdir() do directory
    repository_root = resource_cli_fake_repository(directory)
    error = try
      ResourceProbeCLITestHarness.run_probe(
        String[];
        repository_root = repository_root,
        output = devnull,
      )
      nothing
    catch exception
      exception
    end
    @test error isa ErrorException

    ordinary = IOBuffer()
    withenv("LATTICE_NUMERICS_DEBUG" => nothing) do
      ResourceProbeCLITestHarness.print_probe_error(ordinary, error)
    end
    ordinary_message = String(take!(ordinary))
    @test ordinary_message ==
      "Could not check this computer.\n" *
      "Reason: This computer has not been prepared for lattice_numerics.\n" *
      "Next step: Run this setup command.\n" *
      "  julia lattice_numerics/tools/init_resources.jl --all-environments\n"
    @test !occursin("Technical details:", ordinary_message)

    debug = IOBuffer()
    withenv("LATTICE_NUMERICS_DEBUG" => "1") do
      ResourceProbeCLITestHarness.print_probe_error(debug, error)
    end
    @test occursin("Technical details:", String(take!(debug)))
  end

  older_setup = ErrorException(
    "The saved setup was created by an older project version.",
  )
  older_setup_output = IOBuffer()
  withenv("LATTICE_NUMERICS_DEBUG" => nothing) do
    ResourceInitializerCLITestHarness.print_initialization_error(
      older_setup_output,
      older_setup,
    )
  end
  @test occursin(
    "Next step: Run the setup command again with --force.",
    String(take!(older_setup_output)),
  )
end

@testset "model input details survive plain error formatting" begin
  external_path = "/selected/input/model.md"
  external_missing = ErrorException(
    "The external model description does not exist or is not a file:\n" *
    external_path,
  )
  external_message =
    PlainErrorFormatterTestHarness.DiagnosticCLICommon.format_user_error(
      external_missing;
      action = "read the model description",
      debug = false,
    )
  @test occursin(external_path, external_message)
  @test !occursin("A required input file could not be found", external_message)

  missing_section = ErrorException(
    "The model description could not be used.\n" *
    "Missing section: Hamiltonian Metadata.",
  )
  missing_section_message =
    PlainErrorFormatterTestHarness.DiagnosticCLICommon.format_user_error(
      missing_section;
      action = "read the model description",
      debug = false,
    )
  @test occursin("Missing section: Hamiltonian Metadata.", missing_section_message)

  duplicate = ErrorException(
    "The same model file was included twice: model.md. " *
    "Remove the duplicate reference and try again.",
  )
  duplicate_message =
    PlainErrorFormatterTestHarness.DiagnosticCLICommon.format_user_error(
      duplicate;
      action = "read the model description",
      debug = false,
    )
  @test occursin("included twice: model.md", duplicate_message)
end

@testset "thin CLI smoke" begin
  mktempdir() do directory
    request_path = joinpath(directory, "state.json")
    output_path = joinpath(directory, "state-output.json")
    open(request_path, "w") do io
      write(io, """
      {"applicability_state":"APPLICABLE","execution_state":"EXECUTED",\
      "data_sufficiency_state":"SUFFICIENT","evaluation_state":"EVALUATED",\
      "comparison_result":true}
      """)
    end
    cli = joinpath(@__DIR__, "..", "..", "..", "tools", "project_criterion_state.jl")
    command = `$(Base.julia_cmd()) --startup-file=no $cli $request_path $output_path`
    @test success(pipeline(command; stdout = devnull, stderr = devnull))
    @test occursin("\"status\":\"PASS\"", read(output_path, String))
  end
end

function cli_json_request(directory, tool_name, request)
  request_path = joinpath(directory, "$(tool_name)-request.json")
  output_path = joinpath(directory, "$(tool_name)-output.json")
  open(request_path, "w") do io
    write(io, LatticeNumericsHarness.Renderer.canonical_json(request), '\n')
  end
  cli = joinpath(@__DIR__, "..", "..", "..", "tools", "$(tool_name).jl")
  command = `$(Base.julia_cmd()) --startup-file=no $cli $request_path $output_path`
  process = run(pipeline(ignorestatus(command); stdout = devnull, stderr = devnull))
  return (
    success = success(process),
    output = isfile(output_path) ? read(output_path, String) : "",
    output_path = output_path,
  )
end

@testset "independent diagnostic CLI entry points" begin
  mktempdir(joinpath(@__DIR__, "..")) do directory
    policy = cli_json_request(directory, "resolve_diagnostic_policy", Dict(
      "criterion_id" => "spectrum.ratio_finite_size_screen",
    ))
    @test policy.success
    @test occursin("\"resolution_status\":\"RESOLVED\"", policy.output)
    @test occursin("spectrum_ratio_finite_size_screen_v1", policy.output)

    source_path = "lattice_" * "numerics/harness/test/fixtures/source.json"
    source = cli_json_request(directory, "resolve_diagnostic_sources", Dict(
      "adapter_id" => "SpectrumPerSizeSourceAdapter",
      "criterion_id" => "spectrum.isolation_gap",
      "selector" => Dict("size_id" => "l18"),
      "operand_pointer" => "/data/gap",
      "artifacts" => Any[Dict(
        "artifact_type" => "low-energy-spectrum-v1",
        "artifact_id" => "spectrum-l18",
        "path" => source_path,
        "sha256" => repeat("a", 64),
        "data" => Dict("size_id" => "l18", "gap" => 0.25),
      )],
    ))
    @test source.success
    @test occursin("\"resolution_status\":\"RESOLVED\"", source.output)
    @test occursin("\"value\":0.25", source.output)

    criterion = cli_json_request(directory, "evaluate_criterion", Dict(
      "criterion_id" => "spectrum.ratio_finite_size_screen",
      "raw_value" => 0.0,
      "context" => Dict("ground_group_dimension" => 1),
      "scope" => Dict("scope_id" => "l18", "scope_kind" => "SIZE"),
    ))
    @test criterion.success
    @test occursin("\"status\":\"NOT_APPLICABLE\"", criterion.output)
    @test occursin("\"execution_state\":\"NOT_EXECUTED\"", criterion.output)

    scope = cli_json_request(directory, "resolve_diagnostic_scope", Dict(
      "scope_selector" => "LARGEST_VALIDATION_READY_SIZE",
      "candidate_scopes" => Any[
        Dict("scope_id" => "l18", "validation_ready" => true, "size_metric_value" => 18),
        Dict("scope_id" => "l24", "validation_ready" => true, "size_metric_value" => 24),
      ],
    ))
    @test scope.success
    @test occursin("\"selected_scope_ids\":[\"l24\"]", scope.output)

    claim = cli_json_request(directory, "evaluate_claims", Dict(
      "claim_id" => "claim.tee_directly_measured",
      "criterion_status_snapshot" => Any[],
      "candidate_scopes" => Any[Dict(
        "scope_id" => "tee-series",
        "scope_kind" => "AGGREGATE_ARTIFACT",
        "aggregate" => true,
        "artifact_type" => "tee-v1",
        "route" => "direct",
      )],
    ))
    @test claim.success
    @test occursin("\"status\":\"INSUFFICIENT_EVIDENCE\"", claim.output)
    @test occursin("\"scope_selector\":\"AGGREGATE_ARTIFACT\"", claim.output)

    assembly = cli_json_request(directory, "assemble_diagnostics", Dict(
      "suite_id" => "model_input",
      "criteria" => Any[],
      "scope" => Dict("scope_id" => "campaign", "scope_kind" => "CAMPAIGN"),
      "artifact_id" => "model-input-diagnostic",
      "run_id" => "smoke-run",
      "model_snapshot_sha256" => repeat("b", 64),
    ))
    @test assembly.success
    @test occursin("\"suite_id\":\"model_input\"", assembly.output)
    @test occursin("\"complete\":true", assembly.output)
    @test occursin("\"INSUFFICIENT_DATA\":10", assembly.output)
    validator = joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl")
    validation_command = `$(Base.julia_cmd()) --startup-file=no $validator $(assembly.output_path)`
    @test success(pipeline(validation_command; stdout = devnull, stderr = devnull))
  end
end
