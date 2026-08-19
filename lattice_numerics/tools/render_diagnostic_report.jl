include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA

function rendering_budget(request)
  values = get(request, "rendering_budget", Dict{String, Any}())
  defaults = LatticeNumericsHarness.DEFAULT_RENDERING_BUDGET
  return LatticeNumericsHarness.RenderingBudget(
    maximum_inline_scalar_count = Int(get(
      values, "maximum_inline_scalar_count", defaults.maximum_inline_scalar_count,
    )),
    maximum_inline_vector_length = Int(get(
      values, "maximum_inline_vector_length", defaults.maximum_inline_vector_length,
    )),
    maximum_inline_matrix_dimension = Int(get(
      values, "maximum_inline_matrix_dimension", defaults.maximum_inline_matrix_dimension,
    )),
    maximum_inline_table_rows = Int(get(
      values, "maximum_inline_table_rows", defaults.maximum_inline_table_rows,
    )),
    maximum_inline_json_bytes = Int(get(
      values, "maximum_inline_json_bytes", defaults.maximum_inline_json_bytes,
    )),
    maximum_markdown_bytes = Int(get(
      values, "maximum_markdown_bytes", defaults.maximum_markdown_bytes,
    )),
    maximum_comprehensive_json_bytes = Int(get(
      values,
      "maximum_report_json_bytes",
      get(
        values,
        "maximum_comprehensive_json_bytes",
        defaults.maximum_comprehensive_json_bytes,
      ),
    )),
  )
end

function canonical_artifact_sha256(artifact)
  bytes = LatticeNumericsHarness.Renderer.canonical_json(artifact) * "\n"
  return bytes2hex(sha256(codeunits(bytes)))
end

function source_report_sha256(request, report)
  expected = get(request, "source_report_json_sha256", nothing)
  source_file = get(request, "source_report_file", nothing)
  observed = if source_file === nothing
    canonical_artifact_sha256(report)
  else
    isfile(String(source_file)) || error("Source report file does not exist.")
    parsed = read_json(String(source_file))
    LatticeNumericsHarness.Renderer.canonical_json(parsed) ==
      LatticeNumericsHarness.Renderer.canonical_json(report) ||
      error("Source report file and render request contain different artifacts.")
    bytes2hex(sha256(read(String(source_file))))
  end
  expected === nothing || String(expected) == observed ||
    error("Source-report SHA-256 does not match its bytes.")
  return observed
end

function payload_writer(request, markdown_output, output_repository_path)
  physical_directory = String(get(
    request,
    "payload_output_directory",
    joinpath(dirname(abspath(markdown_output)), "payloads"),
  ))
  repository_prefix = String(get(
    request,
    "payload_repository_prefix",
    replace(joinpath(dirname(output_repository_path), "payloads"), '\\' => '/'),
  ))
  return function (role, contents, digest)
    filename = "$(role)-$(digest).json"
    physical_path = joinpath(physical_directory, filename)
    if isfile(physical_path)
      read(physical_path, String) == contents ||
        error("A renderer payload path already contains different bytes.")
    else
      write_text(physical_path, contents)
    end
    return replace(joinpath(repository_prefix, filename), '\\' => '/')
  end
end

function render_main(args)
  require_arity(
    args, 2, 3,
    "render_diagnostic_report.jl <request.json> <report.md> [receipt.json|-]",
  )
  args[2] == "-" && error("The bounded renderer requires a file-backed Markdown output.")
  request = read_json(args[1])
  for field in ("report", "diagnostics", "source_report_path", "output_markdown_path")
    haskey(request, field) || error("Render request lacks $(field).")
  end
  claims = haskey(request, "claim_ledger") ? request["claim_ledger"] :
    get(request, "claims", Any[])
  report = request["report"]
  budget = rendering_budget(request)
  output_repository_path = String(request["output_markdown_path"])
  writer = payload_writer(request, args[2], output_repository_path)
  language = String(get(request, "language", "en"))
  rendered = LatticeNumericsHarness.render_bounded_markdown(
    report,
    request["diagnostics"],
    claims;
    budget = budget,
    payload_writer = writer,
    size_exception = get(request, "size_exception", nothing),
    budget_exceptions = get(request, "budget_exceptions", Any[]),
    post_seal_benchmark_appendices = get(
      request, "post_seal_benchmark_appendices", Any[],
    ),
    language = language,
  )
  Bool(rendered.objective_language_lint["passed"]) ||
    error("Objective-language lint failed; the report was not written.")
  report_data = haskey(report, "data") ? report["data"] : report
  length(args) == 3 && haskey(report_data, "rendered_markdown_path") &&
    String(report_data["rendered_markdown_path"]) != output_repository_path &&
    error("Report and render request bind different Markdown paths.")
  rendered_hash = bytes2hex(sha256(codeunits(rendered.markdown)))
  length(args) == 3 && haskey(report_data, "rendered_markdown_sha256") &&
    String(report_data["rendered_markdown_sha256"]) != rendered_hash &&
    error("Report and deterministic rendering bind different Markdown hashes.")
  write_text(args[2], rendered.markdown)
  if length(args) == 3
    report_hash = source_report_sha256(request, report)
    data = LatticeNumericsHarness.Renderer.rendering_receipt_data(
      rendered;
      source_report_artifact_id = report["artifact_id"],
      source_report_path = request["source_report_path"],
      source_report_json_sha256 = report_hash,
      output_markdown_path = output_repository_path,
      budget = budget,
      language = language,
    )
    receipt = LatticeNumericsHarness.Renderer.rendering_receipt_envelope(
      data,
      report;
      metadata = get(request, "receipt_envelope", Dict{String, Any}()),
    )
    write_json(args[3], receipt)
  end
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(render_main, ARGS))
end
