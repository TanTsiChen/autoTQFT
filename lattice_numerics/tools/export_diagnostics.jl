include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA
import JSON3

include(joinpath(@__DIR__, "validate_artifact.jl"))

function validate_export_source_report(report)
  artifact_type = String(report["artifact_type"])
  schema_path = joinpath(
    LatticeNumericsHarness.find_repository_root(),
    "lattice_numerics", "library", "common", "artifacts", "schemas",
    artifact_type * ".schema.json",
  )
  validate_registered_schema(report, schema_path)
  validate_artifact_semantics(report)
  return true
end

function validate_export_cli_paths(args, request)
  exporter = LatticeNumericsHarness.Exporter
  archive_target = exporter.resolve_output_target(args[2], "Archive output")
  sidecar_target = exporter.resolve_output_target(
    joinpath(dirname(archive_target), "export_manifest.json"),
    "Portable-manifest sidecar output",
  )
  outputs = Pair{String, String}[
    "Archive output" => archive_target,
    "Portable-manifest sidecar output" => sidecar_target,
  ]
  if length(args) == 3 && args[3] != "-"
    push!(outputs, "Manifest-artifact output" => exporter.resolve_output_target(
      args[3], "Manifest-artifact output",
    ))
  end
  for first_index in eachindex(outputs), second_index in (first_index + 1):length(outputs)
    exporter.physical_paths_alias(outputs[first_index].second, outputs[second_index].second) &&
      error("$(outputs[first_index].first) collides with $(outputs[second_index].first).")
  end
  inputs = Pair{String, String}[]
  args[1] == "-" || push!(inputs, "Export request" => realpath(args[1]))
  source_root = realpath(String(request["source_root"]))
  for relative in request["allowlist"]
    path = joinpath(source_root, split(String(relative), '/')...)
    isfile(path) && push!(inputs, "Allowlisted input $(relative)" => realpath(path))
  end
  for output in outputs, input in inputs
    exporter.physical_paths_alias(output.second, input.second) &&
      error("$(output.first) collides with $(input.first).")
  end
  return true
end

function export_main(args)
  require_arity(
    args, 2, 3,
    "export_diagnostics.jl <request.json> <diagnostics.tar> [manifest-artifact.json|-]",
  )
  request = read_json(args[1])
  for field in (
    "source_root", "allowlist", "sealed_paths", "sealed_sha256", "scientific_roles",
    "source_report",
    "source_report_archive_entry_path", "source_repository_prefix",
    "archive_repository_path", "portable_manifest_repository_path",
  )
    haskey(request, field) || error("Export request lacks $(field).")
  end
  source_report = request["source_report"]
  String(source_report["artifact_type"]) in (
    "comprehensive-topology-report-v1", "comprehensive-topology-report-v2",
  ) || error("Export source_report has an unsupported artifact type.")
  validate_export_source_report(source_report)
  manifest_metadata = get(request, "manifest_envelope", Dict{String, Any}())
  LatticeNumericsHarness.Exporter.validate_manifest_envelope_metadata(manifest_metadata)
  validate_export_cli_paths(args, request)
  report_entry = String(request["source_report_archive_entry_path"])
  report_file = joinpath(String(request["source_root"]), split(report_entry, '/')...)
  isfile(report_file) || error("Export source-report file does not exist.")
  report_bytes = read(report_file)
  parsed_report = JSON3.read(String(copy(report_bytes)), Dict{String, Any})
  LatticeNumericsHarness.Renderer.canonical_json(parsed_report) ==
    LatticeNumericsHarness.Renderer.canonical_json(source_report) ||
    error("Export source-report file and request contain different artifacts.")
  report_hash = bytes2hex(sha256(report_bytes))
  haskey(request, "source_report_sha256") &&
    String(request["source_report_sha256"]) != report_hash &&
    error("Export request records the wrong source-report SHA-256.")
  result = LatticeNumericsHarness.export_diagnostics(
    request["source_root"],
    args[2];
    allowlist = request["allowlist"],
    source_report_id = source_report["artifact_id"],
    source_report_type = source_report["artifact_type"],
    source_report_path = get(request, "source_report_path", nothing),
    source_report_archive_entry_path = request["source_report_archive_entry_path"],
    source_report_sha256 = report_hash,
    source_repository_prefix = request["source_repository_prefix"],
    source_repository_paths = get(
      request, "source_repository_paths", Dict{String, Any}(),
    ),
    scientific_roles = request["scientific_roles"],
    source_report_validator = validate_export_source_report,
    sealed_paths = request["sealed_paths"],
    sealed_sha256 = request["sealed_sha256"],
    export_id = get(request, "export_id", "diagnostic-export"),
    archive_repository_path = request["archive_repository_path"],
    portable_manifest_repository_path = request["portable_manifest_repository_path"],
    exporter_source_path = @__FILE__,
    policy_source_path = joinpath(
      LatticeNumericsHarness.find_repository_root(),
      "lattice_numerics",
      "library",
      "common",
      "conventions",
      "numerical-policies.toml",
    ),
  )
  manifest_artifact = LatticeNumericsHarness.Exporter.export_manifest_envelope(
    result,
    source_report;
    metadata = manifest_metadata,
  )
  write_json(length(args) == 3 ? args[3] : "-", manifest_artifact)
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(export_main, ARGS))
end
