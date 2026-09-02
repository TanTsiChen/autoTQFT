include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA
include(joinpath(@__DIR__, "validate_artifact.jl"))

const NUMERICAL_SUMMARY_SCHEMA = joinpath(
  @__DIR__, "..", "library", "common", "artifacts", "schemas",
  "numerical-validation-summary-v1.schema.json",
)
const NUMERICAL_SUMMARY_RECEIPT_SCHEMA = joinpath(
  @__DIR__, "..", "library", "common", "artifacts", "schemas",
  "numerical-summary-rendering-receipt-v1.schema.json",
)

function summary_repository_location(path, filename)
  normalized = replace(String(path), '\\' => '/')
  pattern = Regex(
    "^lattice_numerics/work/([^/]+)/(ed|dmrg)/([^/]+)/outputs/summary/" *
    replace(filename, "." => raw"\.") * "\$",
  )
  matched = match(pattern, normalized)
  matched === nothing && error(
    "Summary repository path must end in outputs/summary/$(filename) under one run.",
  )
  return (
    directory = dirname(normalized),
    namespace = String(matched.captures[1]),
    method = String(matched.captures[2]),
    run_id = String(matched.captures[3]),
  )
end

function physical_summary_repository_root(path)
  current = dirname(abspath(path))
  while dirname(current) != current
    if basename(current) == "work" && basename(dirname(current)) == "lattice_numerics"
      return dirname(dirname(current))
    end
    current = dirname(current)
  end
  error("Physical summary file is outside lattice_numerics/work.")
end

function validate_summary_output_paths(request, markdown_output, receipt_output)
  source = summary_repository_location(
    request["source_summary_path"], "numerical_validation_summary.json",
  )
  output = summary_repository_location(
    request["output_markdown_path"], "numerical_validation_summary.md",
  )
  source.directory == output.directory || error(
    "Summary JSON and Markdown repository paths must belong to the same run.",
  )
  summary = request["summary"]
  source.method == String(summary["method"]) || error(
    "Summary method differs from its repository path.",
  )
  source.run_id == String(summary["run_id"]) || error(
    "Summary run ID differs from its repository path.",
  )
  payload_prefix = replace(String(get(
    request, "payload_repository_prefix", "$(output.directory)/payloads",
  )), '\\' => '/')
  payload_prefix == "$(output.directory)/payloads" || error(
    "Summary payloads must use the run-local outputs/summary/payloads directory.",
  )
  basename(abspath(markdown_output)) == "numerical_validation_summary.md" || error(
    "Physical Markdown output must use the canonical summary filename.",
  )
  if receipt_output !== nothing && receipt_output != "-"
    basename(abspath(String(receipt_output))) ==
      "numerical_validation_summary_rendering_receipt.json" || error(
        "Physical receipt output must use the canonical summary filename.",
      )
    dirname(abspath(String(receipt_output))) == dirname(abspath(markdown_output)) || error(
      "Markdown and rendering receipt must share one physical summary directory.",
    )
  end
  if haskey(request, "source_summary_file")
    dirname(abspath(String(request["source_summary_file"]))) ==
      dirname(abspath(markdown_output)) || error(
        "Source summary JSON and Markdown must share one physical summary directory.",
      )
  end
  if haskey(request, "payload_output_directory")
    abspath(String(request["payload_output_directory"])) ==
      joinpath(dirname(abspath(markdown_output)), "payloads") || error(
        "Physical payload output must be the summary payloads directory.",
      )
  end
  return nothing
end

function summary_rendering_budget(request)
  values = get(request, "rendering_budget", Dict{String, Any}())
  defaults = LatticeNumericsHarness.DEFAULT_NUMERICAL_SUMMARY_BUDGET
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
      get(values, "maximum_comprehensive_json_bytes", defaults.maximum_comprehensive_json_bytes),
    )),
  )
end

function canonical_artifact_sha256(artifact)
  bytes = LatticeNumericsHarness.Renderer.canonical_json(artifact) * "\n"
  return bytes2hex(sha256(codeunits(bytes)))
end

function summary_source_sha256(request, summary)
  expected = get(request, "source_summary_sha256", nothing)
  source_file = get(request, "source_summary_file", nothing)
  observed = if source_file === nothing
    canonical_artifact_sha256(summary)
  else
    isfile(String(source_file)) || error("Source summary file does not exist.")
    parsed = read_json(String(source_file))
    LatticeNumericsHarness.Renderer.canonical_json(parsed) ==
      LatticeNumericsHarness.Renderer.canonical_json(summary) ||
      error("Source summary file and render request contain different artifacts.")
    bytes2hex(sha256(read(String(source_file))))
  end
  expected === nothing || String(expected) == observed ||
    error("Source-summary SHA-256 does not match its bytes.")
  return observed
end

function buffered_payload_writer(request, markdown_output, output_repository_path, buffered_files)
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
    physical_path = abspath(joinpath(physical_directory, filename))
    bytes = String(contents)
    if haskey(buffered_files, physical_path)
      buffered_files[physical_path] == bytes ||
        error("A summary payload path received different bytes.")
    else
      buffered_files[physical_path] = bytes
    end
    return replace(joinpath(repository_prefix, filename), '\\' => '/')
  end
end

function numerical_summary_render_main(args)
  require_arity(
    args, 2, 3,
    "render_numerical_validation_summary.jl request.json numerical_validation_summary.md";
    reason = "This command needs an input file and an output file.",
    example = "julia lattice_numerics/tools/render_numerical_validation_summary.jl request.json numerical_validation_summary.md",
  )
  args[2] == "-" && error("Numerical summary rendering requires a file-backed Markdown output.")
  request = read_json(args[1])
  for field in (
    "summary", "source_summary_file", "source_summary_path", "output_markdown_path",
  )
    haskey(request, field) || error("Render request lacks $(field).")
  end
  validate_summary_output_paths(
    request, args[2], length(args) == 3 ? args[3] : nothing,
  )
  summary = request["summary"]
  source_hash = summary_source_sha256(request, summary)
  repository_root = physical_summary_repository_root(String(request["source_summary_file"]))
  physical_relative = replace(
    relpath(abspath(String(request["source_summary_file"])), repository_root), '\\' => '/',
  )
  physical_relative == String(request["source_summary_path"]) || error(
    "Physical source summary does not match source_summary_path.",
  )
  validate_numerical_summary_artifact(summary, repository_root)
  output_repository_path = String(request["output_markdown_path"])
  buffered_files = Dict{String, String}()
  writer = buffered_payload_writer(request, args[2], output_repository_path, buffered_files)
  language = String(get(request, "language", "en"))
  rendered = LatticeNumericsHarness.render_numerical_summary(
    summary;
    budget = summary_rendering_budget(request),
    payload_writer = writer,
    language = language,
  )
  receipt = nothing
  if length(args) == 3
    data = LatticeNumericsHarness.numerical_summary_rendering_receipt_data(
      rendered;
      source_summary_artifact_id = summary["artifact_id"],
      source_summary_path = request["source_summary_path"],
      source_summary_sha256 = source_hash,
      output_markdown_path = output_repository_path,
      language = language,
    )
    receipt_metadata = Dict{String, Any}(
      String(key) => value for (key, value) in
      get(request, "receipt_envelope", Dict{String, Any}())
    )
    haskey(receipt_metadata, "implementation") &&
      error("The numerical-summary renderer implementation identity is tool-owned.")
    haskey(receipt_metadata, "producer") &&
      error("The numerical-summary renderer producer identity is tool-owned.")
    receipt_metadata["implementation"] = Dict{String, Any}(
      "implementation_id" => "numerical_validation_summary_renderer",
      "version" => "1",
      "source_sha256" => bytes2hex(sha256(read(@__FILE__))),
      "registry_status" => "experimental",
    )
    receipt_metadata["producer"] = Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => "numerical_validation_summary_renderer",
      "component_version" => "1",
    )
    receipt = LatticeNumericsHarness.numerical_summary_rendering_receipt_envelope(
      data, summary; metadata = receipt_metadata,
    )
    validate_registered_schema(receipt, NUMERICAL_SUMMARY_RECEIPT_SCHEMA)
    validate_artifact_semantics(receipt)
  end

  output_files = Pair{String, Any}[abspath(args[2]) => rendered.markdown]
  append!(output_files, [path => contents for (path, contents) in buffered_files])
  if length(args) == 3 && args[3] != "-"
    push!(output_files, abspath(args[3]) =>
      (LatticeNumericsHarness.Renderer.canonical_json(receipt) * "\n"))
  end
  write_files_transactionally(output_files)
  length(args) == 3 && args[3] == "-" && write_json("-", receipt)
  println(stderr, "The readable numerical summary was created.")
  println(stderr, "Markdown: $(args[2])")
  if length(args) == 3 && args[3] != "-"
    println(stderr, "Audit record: $(args[3])")
  end
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(
    numerical_summary_render_main,
    ARGS;
    action = "create the readable numerical summary",
    next_step = "Use the JSON summary and request file from one calculation, then try again.",
  ))
end
