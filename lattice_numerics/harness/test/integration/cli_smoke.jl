@testset "thin CLI smoke" begin
  mktempdir(joinpath(@__DIR__, "..")) do directory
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
