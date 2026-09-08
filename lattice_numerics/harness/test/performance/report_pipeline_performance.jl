using SHA
import JSON3

const PERFORMANCE_RUN_PREFIX =
  "lattice_numerics/work/report-pipeline/ed/performance-test/outputs"
const PERFORMANCE_RESTART_COUNT = 4096

function performance_restart_records(count)
  return Any[
    Dict{String, Any}(
      "restart_id" => "restart-$(lpad(index, 5, '0'))",
      "converged" => index % 11 != 0,
      "selected" => index in (17, 1024, count),
      "termination_reason" => index % 11 == 0 ? "ITERATION_STOP" : "CONVERGED",
      "reproduction_coefficient_error" => (index % 17) / 1.0e6,
      "reproduction_purity_error" => (index % 13) / 1.0e7,
      "gradient_norm" => (index % 19) / 1.0e8,
      "coefficient" => collect(index:(index + 15)),
    )
    for index in 1:count
  ]
end

function performance_report_metadata(report)
  data = report["data"]
  fields = (
    "report_id", "model_id", "model_snapshot_sha256", "run_or_campaign_ids",
    "system_sizes", "resource_profile_id", "resource_probe_id", "implementation_hashes",
    "rendered_markdown_path", "rendered_markdown_sha256",
  )
  return Dict{String, Any}(field => data[field] for field in fields)
end

function write_performance_json(path, value)
  open(path, "w") do io
    write(io, RendererForTest.canonical_json(value))
    write(io, '\n')
  end
  return path
end

function child_render_memory_metrics(request_path)
  harness_source = normpath(joinpath(
    @__DIR__, "..", "..", "src", "LatticeNumericsHarness.jl",
  ))
  child_source = raw"""
    include(ARGS[1])
    import .LatticeNumericsHarness
    import JSON3
    using SHA

    request = JSON3.read(read(ARGS[2], String), Dict{String, Any})
    writer = (role, contents, digest) ->
      "lattice_numerics/work/report-pipeline/ed/performance-test/outputs/payloads/" *
      role * "-" * digest * ".json"
    rss_before = Int(Sys.maxrss())
    rendered = LatticeNumericsHarness.render_bounded_markdown(
      request["report"], Any[request["diagnostic"]], request["claims"];
      payload_writer = writer,
    )
    replayed = LatticeNumericsHarness.render_bounded_markdown(
      request["report"], Any[request["diagnostic"]], request["claims"];
      payload_writer = writer,
    )
    rendered_hash = bytes2hex(sha256(codeunits(rendered.markdown)))
    inline_coefficient_marker = string(Char(34), "coefficient", Char(34), ":[")
    metrics = Dict{String, Any}(
      "externalized_value_count" => Int(rendered.rendering_usage["externalized_value_count"]),
      "markdown_bytes" => ncodeunits(rendered.markdown),
      "markdown_sha256" => rendered_hash,
      "peak_rss_bytes" => Int(Sys.maxrss()),
      "replay_hash_identity" => rendered_hash ==
        bytes2hex(sha256(codeunits(replayed.markdown))),
      "rss_before_render_bytes" => rss_before,
      "summary_only" => !occursin(inline_coefficient_marker, rendered.markdown),
    )
    print(LatticeNumericsHarness.Renderer.canonical_json(metrics))
  """
  output = read(
    `$(test_julia_cmd()) --startup-file=no -e $child_source $harness_source $request_path`,
    String,
  )
  return JSON3.read(output, Dict{String, Any})
end

@testset "report pipeline performance measurements" begin
  restart_records = performance_restart_records(PERFORMANCE_RESTART_COUNT)
  warmed_report, diagnostic, claims, diagnostic_binding, claim_binding =
    pipeline_report_artifact(restart_records)
  metadata = performance_report_metadata(warmed_report)
  metadata["rendered_markdown_path"] = "$(PERFORMANCE_RUN_PREFIX)/report.md"

  GC.gc()
  assembly_started_ns = time_ns()
  report = ReportAssemblerForTest.assemble_comprehensive_report_artifact(
    metadata, Any[diagnostic_binding], claim_binding,
  )
  assembly_elapsed_ns = Int(time_ns() - assembly_started_ns)
  @test assembly_elapsed_ns >= 0

  render_input_report = deepcopy(report)
  payload_writer = (role, contents, digest) ->
    "$(PERFORMANCE_RUN_PREFIX)/payloads/$(role)-$(digest).json"
  first_render = RendererForTest.render_bounded_markdown(
    render_input_report, Any[diagnostic], claims; payload_writer = payload_writer,
  )
  second_render = RendererForTest.render_bounded_markdown(
    render_input_report, Any[diagnostic], claims; payload_writer = payload_writer,
  )
  first_render_hash = bytes2hex(sha256(codeunits(first_render.markdown)))
  second_render_hash = bytes2hex(sha256(codeunits(second_render.markdown)))
  render_hash_identity = first_render_hash == second_render_hash
  @test render_hash_identity
  @test first_render.markdown == second_render.markdown
  @test first_render.rendering_usage["externalized_value_count"] == 1
  @test !occursin("\"coefficient\":[", first_render.markdown)

  budget = LatticeNumericsHarness.DEFAULT_RENDERING_BUDGET
  markdown_bytes = ncodeunits(first_render.markdown)
  report["data"]["rendered_markdown_sha256"] = first_render_hash
  report_json = RendererForTest.canonical_json(report) * "\n"
  report_json_bytes = ncodeunits(report_json)
  @test markdown_bytes <= budget.maximum_markdown_bytes
  @test report_json_bytes <= budget.maximum_comprehensive_json_bytes

  mktempdir() do directory
    child_request_path = joinpath(directory, "child-render-request.json")
    write_performance_json(child_request_path, Dict{String, Any}(
      "report" => render_input_report,
      "diagnostic" => diagnostic,
      "claims" => claims,
    ))
    memory_metrics = child_render_memory_metrics(child_request_path)
    @test Int(memory_metrics["peak_rss_bytes"]) > 0
    @test Int(memory_metrics["peak_rss_bytes"]) >=
      Int(memory_metrics["rss_before_render_bytes"])
    @test Int(memory_metrics["externalized_value_count"]) == 1
    @test Bool(memory_metrics["summary_only"])
    @test Bool(memory_metrics["replay_hash_identity"])
    @test occursin(r"^[0-9a-f]{64}$", String(memory_metrics["markdown_sha256"]))
    @test Int(memory_metrics["markdown_bytes"]) <= budget.maximum_markdown_bytes

    report_path = joinpath(directory, "report.json")
    markdown_path = joinpath(directory, "report.md")
    write_performance_json(report_path, report)
    open(markdown_path, "w") do io
      write(io, first_render.markdown)
    end
    allowlist = ["report.json", "report.md"]
    sealed_sha256 = Dict{String, Any}(
      relative => bytes2hex(sha256(read(joinpath(directory, relative))))
      for relative in allowlist
    )
    exporter_source = normpath(joinpath(
      @__DIR__, "..", "..", "..", "tools", "export_diagnostics.jl",
    ))
    policy_source = joinpath(
      LatticeNumericsHarness.find_repository_root(),
      "lattice_numerics", "library", "common", "conventions", "numerical-policies.toml",
    )
    export_keywords = (
      allowlist = allowlist,
      source_report_id = report["artifact_id"],
      source_report_archive_entry_path = "report.json",
      source_report_path = "$(PERFORMANCE_RUN_PREFIX)/report.json",
      source_report_sha256 = sealed_sha256["report.json"],
      source_report_validator = validate_pipeline_envelope,
      source_repository_prefix = PERFORMANCE_RUN_PREFIX,
      sealed_paths = allowlist,
      sealed_sha256 = sealed_sha256,
      scientific_roles = Dict(
        "report.json" => "SOURCE_REPORT", "report.md" => "RENDERED_REPORT",
      ),
      archive_repository_path = "$(PERFORMANCE_RUN_PREFIX)/diagnostics.tar",
      portable_manifest_repository_path = "$(PERFORMANCE_RUN_PREFIX)/export_manifest.json",
      policy_source_path = policy_source,
      exporter_source_path = exporter_source,
      export_id = "performance-export",
    )
    first_archive = joinpath(directory, "diagnostics-first.tar")
    second_archive = joinpath(directory, "diagnostics-second.tar")
    first_export = ExporterForTest.export_diagnostics(
      directory, first_archive; export_keywords...,
    )
    second_export = ExporterForTest.export_diagnostics(
      directory, second_archive; export_keywords...,
    )
    export_hash_identity = first_export["archive_sha256"] == second_export["archive_sha256"]
    @test export_hash_identity
    @test read(first_archive) == read(second_archive)
    @test first_export["archive_size_bytes"] == filesize(first_archive)
    @test first_export["archive_size_bytes"] > 0

    structured_metrics = Dict{String, Any}(
      "schema_version" => "report-pipeline-performance-metrics-v1",
      "fixture" => Dict{String, Any}(
        "mes_restart_count" => PERFORMANCE_RESTART_COUNT,
        "summary_only" => true,
      ),
      "measurements" => Any[
        Dict{String, Any}(
          "metric_id" => "report_assembly_elapsed", "unit" => "nanoseconds",
          "value" => assembly_elapsed_ns, "assertion_policy" => "measure_only",
        ),
        Dict{String, Any}(
          "metric_id" => "render_peak_rss", "unit" => "bytes",
          "value" => Int(memory_metrics["peak_rss_bytes"]),
          "baseline_value" => Int(memory_metrics["rss_before_render_bytes"]),
          "assertion_policy" => "measure_only",
        ),
        Dict{String, Any}(
          "metric_id" => "comprehensive_json_size", "unit" => "bytes",
          "value" => report_json_bytes,
          "budget" => budget.maximum_comprehensive_json_bytes,
          "assertion_policy" => "registered_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "markdown_size", "unit" => "bytes",
          "value" => markdown_bytes, "budget" => budget.maximum_markdown_bytes,
          "assertion_policy" => "registered_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "export_archive_size", "unit" => "bytes",
          "value" => first_export["archive_size_bytes"],
          "assertion_policy" => "measure_only",
        ),
      ],
      "invariants" => Dict{String, Any}(
        "comprehensive_json_within_budget" => true,
        "export_hash_identity" => export_hash_identity,
        "markdown_within_budget" => true,
        "render_hash_identity" => render_hash_identity,
        "render_sha256" => first_render_hash,
        "export_sha256" => first_export["archive_sha256"],
      ),
    )
    println(
      "REPORT_PIPELINE_PERFORMANCE_METRICS=" *
      RendererForTest.canonical_json(structured_metrics),
    )
  end
end
