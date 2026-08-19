import JSON3
using SHA

function write_report_validation_json(path, value)
  open(path, "w") do io
    write(io, LatticeNumericsHarness.Renderer.canonical_json(value), '\n')
  end
  return path
end

function run_report_validation_cli(repository_root, tool_name, request, request_path, output_path)
  write_report_validation_json(request_path, request)
  tool = joinpath(repository_root, "lattice_numerics", "tools", "$(tool_name).jl")
  command = `$(Base.julia_cmd()) --startup-file=no $tool $request_path $output_path`
  success(pipeline(command; stdout = devnull, stderr = devnull)) ||
    error("$(tool_name) failed in report-validation integration test.")
  return JSON3.read(read(output_path, String), Dict{String, Any})
end

@testset "v2 report CLI validates regenerated repository-backed closure" begin
  repository_root = LatticeNumericsHarness.find_repository_root()
  nonce = string(getpid(), "-", time_ns())
  model_id = "harness-report-smoke-$(nonce)"
  run_id = "run-$(nonce)"
  relative_output = "lattice_numerics/work/$(model_id)/ed/$(run_id)/outputs"
  model_work_root = joinpath(repository_root, "lattice_numerics", "work", model_id)
  output_root = joinpath(repository_root, split(relative_output, '/')...)
  mkpath(output_root)
  try
    model_hash = repeat("a", 64)
    diagnostic_path = joinpath(output_root, "diagnostic.json")
    diagnostic = run_report_validation_cli(
      repository_root,
      "assemble_diagnostics",
      Dict{String, Any}(
        "suite_id" => "model_input",
        "criteria" => Any[],
        "scope" => Dict("scope_id" => "campaign", "scope_kind" => "CAMPAIGN"),
        "artifact_id" => "diagnostic.$(run_id)",
        "run_id" => run_id,
        "model_snapshot_sha256" => model_hash,
      ),
      joinpath(output_root, "diagnostic-request.json"),
      diagnostic_path,
    )

    claim_path = joinpath(output_root, "claims.json")
    claim_ledger = run_report_validation_cli(
      repository_root,
      "evaluate_claims",
      Dict{String, Any}(
        "claim_ids" => ["claim.tee_directly_measured"],
        "criterion_status_snapshot" => Any[],
        "candidate_scopes" => Any[Dict(
          "scope_id" => "tee-series",
          "scope_kind" => "AGGREGATE_ARTIFACT",
          "aggregate" => true,
          "artifact_type" => "tee-v1",
          "route" => "direct",
        )],
        "artifact_id" => "claims.$(run_id)",
        "run_id" => run_id,
        "model_snapshot_sha256" => model_hash,
      ),
      joinpath(output_root, "claims-request.json"),
      claim_path,
    )

    binding = function (artifact, path, filename)
      Dict{String, Any}(
        "artifact" => artifact,
        "path" => "$(relative_output)/$(filename)",
        "sha256" => bytes2hex(sha256(read(path))),
      )
    end
    diagnostic_binding = binding(diagnostic, diagnostic_path, "diagnostic.json")
    claim_binding = binding(claim_ledger, claim_path, "claims.json")
    report_path = joinpath(output_root, "report.json")
    markdown_path = joinpath(output_root, "report.md")
    receipt_path = joinpath(output_root, "rendering-receipt.json")
    report_metadata = Dict{String, Any}(
      "report_id" => "report.$(run_id)",
      "model_id" => model_id,
      "model_snapshot_sha256" => model_hash,
      "run_or_campaign_ids" => [run_id],
      "system_sizes" => ["campaign"],
      "resource_profile_id" => "local-test",
      "resource_probe_id" => "probe.$(run_id)",
      "implementation_hashes" => [repeat("b", 64)],
      "rendered_markdown_path" => "$(relative_output)/report.md",
      "rendered_markdown_sha256" => repeat("c", 64),
    )
    assembly_request_path = joinpath(output_root, "report-request.json")
    report = run_report_validation_cli(
      repository_root,
      "assemble_comprehensive_report",
      Dict{String, Any}(
        "report_metadata" => report_metadata,
        "diagnostics" => Any[diagnostic_binding],
        "claim_ledger" => claim_binding,
      ),
      assembly_request_path,
      report_path,
    )

    render_request_path = joinpath(output_root, "render-request.json")
    render_request = Dict{String, Any}(
      "report" => report,
      "diagnostics" => Any[diagnostic],
      "claim_ledger" => claim_ledger,
      "source_report_file" => report_path,
      "source_report_path" => "$(relative_output)/report.json",
      "output_markdown_path" => "$(relative_output)/report.md",
    )
    write_report_validation_json(render_request_path, render_request)
    renderer = joinpath(repository_root, "lattice_numerics", "tools", "render_diagnostic_report.jl")
    preview = `$(Base.julia_cmd()) --startup-file=no $renderer $render_request_path $markdown_path`
    @test success(pipeline(preview; stdout = devnull, stderr = devnull))

    report_metadata["rendered_markdown_sha256"] = bytes2hex(sha256(read(markdown_path)))
    report = run_report_validation_cli(
      repository_root,
      "assemble_comprehensive_report",
      Dict{String, Any}(
        "report_metadata" => report_metadata,
        "diagnostics" => Any[diagnostic_binding],
        "claim_ledger" => claim_binding,
      ),
      assembly_request_path,
      report_path,
    )
    render_request["report"] = report
    write_report_validation_json(render_request_path, render_request)
    final_render = `$(Base.julia_cmd()) --startup-file=no $renderer $render_request_path $markdown_path $receipt_path`
    @test success(pipeline(final_render; stdout = devnull, stderr = devnull))

    validator = joinpath(
      repository_root, "lattice_numerics", "tools", "validate_diagnostic_report.jl",
    )
    validation = `$(Base.julia_cmd()) --startup-file=no $validator $report_path $receipt_path`
    @test success(pipeline(validation; stdout = devnull, stderr = devnull))
  finally
    rm(model_work_root; recursive = true, force = true)
  end
end
