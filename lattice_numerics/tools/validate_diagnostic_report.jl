# Compatibility entry point for the frozen v1 diagnostic-report implementation.

include(joinpath(
  @__DIR__,
  "..",
  "harness",
  "src",
  "legacy",
  "validate_diagnostic_report_v1.jl",
))

isdefined(@__MODULE__, :LatticeNumericsHarness) || include(joinpath(
  @__DIR__,
  "..",
  "harness",
  "src",
  "LatticeNumericsHarness.jl",
))
using .LatticeNumericsHarness

const DIAGNOSTIC_COMPATIBILITY_ENTRYPOINT = normpath(abspath(@__FILE__))
const DIAGNOSTIC_LEGACY_RENDERER_SOURCE = normpath(joinpath(
  @__DIR__,
  "..",
  "harness",
  "src",
  "legacy",
  "validate_diagnostic_report_v1.jl",
))

# Existing callers identify the renderer through this compatibility entry point.
# Keep that lookup bound to the frozen v1 implementation bytes.
function diagnostic_file_sha256(path::AbstractString)
  candidate = normpath(abspath(String(path)))
  source_path = candidate == DIAGNOSTIC_COMPATIBILITY_ENTRYPOINT ?
    DIAGNOSTIC_LEGACY_RENDERER_SOURCE : path
  return invoke(diagnostic_file_sha256, Tuple{Any}, source_path)
end

function diagnostic_v2_bound_artifact(repository_root, reference, expected_type)
  String(reference["artifact_type"]) == expected_type ||
    error("Expected $(expected_type), found $(reference["artifact_type"]).")
  path = diagnostic_require_contained_file(
    repository_root, String(reference["path"]), expected_type,
  )
  diagnostic_file_sha256(path) == String(reference["sha256"]) ||
    error("Hash mismatch for $(reference["artifact_id"]).")
  artifact = diagnostic_read_json(path)
  String(artifact["artifact_type"]) == expected_type ||
    error("Referenced artifact type does not match for $(reference["artifact_id"]).")
  String(artifact["artifact_id"]) == String(reference["artifact_id"]) ||
    error("Referenced artifact ID does not match for $(reference["artifact_id"]).")
  return (path = path, artifact = artifact)
end

function diagnostic_validate_registered_artifact_cli(path)
  validator = joinpath(@__DIR__, "validate_artifact.jl")
  output = IOBuffer()
  command = `$(Base.julia_cmd()) --startup-file=no $validator $path`
  process = run(pipeline(ignorestatus(command); stdout = output, stderr = output))
  success(process) || error(
    "Registered schema/artifact validation failed for $(path):\n$(String(take!(output)))",
  )
  return nothing
end

function diagnostic_v2_require_direct_parent(artifact, reference, label)
  matches = filter(get(artifact, "parent_artifacts", Any[])) do parent
    all(
      String(parent[field]) == String(reference[field])
      for field in ("artifact_type", "artifact_id", "path", "sha256")
    )
  end
  length(matches) == 1 || error("$(label) must be bound exactly once as a direct parent.")
  return only(matches)
end

function diagnostic_v2_validate_post_seal_appendices(repository_root, report, report_data)
  ledger = get(report_data, "artifact_ledger", Any[])
  eligibility_entries = filter(
    entry -> String(entry["role"]) == "BENCHMARK_ELIGIBILITY",
    ledger,
  )
  benchmark_entries = filter(
    entry -> String(entry["role"]) == "POST_SEAL_BENCHMARK",
    ledger,
  )
  used_eligibility_ids = Set{String}()
  used_benchmark_ids = Set{String}()

  for (index, reference) in enumerate(report_data["post_seal_benchmark_appendices"])
    label = "Post-seal benchmark appendix $(index)"
    diagnostic_v2_require_direct_parent(report, reference, label)
    benchmark_matches = filter(benchmark_entries) do entry
      all(
        String(entry[field]) == String(reference[field])
        for field in ("artifact_type", "artifact_id", "path", "sha256")
      )
    end
    length(benchmark_matches) == 1 ||
      error("$(label) must appear exactly once in the report artifact ledger.")
    push!(used_benchmark_ids, String(reference["artifact_id"]))

    benchmark = diagnostic_v2_bound_artifact(
      repository_root, reference, "observable-diagnostic-v2",
    )
    diagnostic_validate_registered_artifact_cli(benchmark.path)
    benchmark_data = benchmark.artifact["data"]
    String(benchmark_data["suite_id"]) == "benchmark_comparison" ||
      error("$(label) does not use the benchmark-comparison suite.")
    String(benchmark_data["evaluation_phase"]) == "POST_SEAL_BENCHMARK" ||
      error("$(label) is not post-seal.")

    eligibility_id = String(reference["eligibility_receipt_artifact_id"])
    eligibility_hash = String(reference["eligibility_receipt_sha256"])
    matches = filter(eligibility_entries) do entry
      String(entry["artifact_id"]) == eligibility_id &&
        String(entry["sha256"]) == eligibility_hash &&
        String(entry["artifact_type"]) == "benchmark-eligibility-receipt-v1"
    end
    length(matches) == 1 ||
      error("$(label) must bind exactly one benchmark-eligibility ledger entry.")
    eligibility_reference = only(matches)
    diagnostic_v2_require_direct_parent(report, eligibility_reference, "$(label) eligibility receipt")
    eligibility = diagnostic_v2_bound_artifact(
      repository_root, eligibility_reference, "benchmark-eligibility-receipt-v1",
    )
    diagnostic_validate_registered_artifact_cli(eligibility.path)
    String(eligibility.artifact["data"]["eligibility_status"]) == "ELIGIBLE" ||
      error("$(label) was emitted without an ELIGIBLE benchmark receipt.")
    diagnostic_v2_require_direct_parent(
      benchmark.artifact, eligibility_reference, "$(label) eligibility receipt",
    )
    push!(used_eligibility_ids, eligibility_id)
  end

  Set(String(entry["artifact_id"]) for entry in benchmark_entries) == used_benchmark_ids ||
    error("Report artifact ledger contains an unreferenced post-seal benchmark appendix.")
  Set(String(entry["artifact_id"]) for entry in eligibility_entries) == used_eligibility_ids ||
    error("Report artifact ledger contains an unreferenced benchmark-eligibility receipt.")
  return nothing
end

function diagnostic_v2_main(arguments)
  length(arguments) == 2 || error(
    "Usage: validate_diagnostic_report.jl <comprehensive-report.json> <rendering-receipt.json>",
  )
  report_path = abspath(arguments[1])
  receipt_path = abspath(arguments[2])
  report = diagnostic_read_json(report_path)
  receipt = diagnostic_read_json(receipt_path)
  String(report["artifact_type"]) == "comprehensive-topology-report-v2" ||
    error("V2 dispatch requires comprehensive-topology-report-v2.")
  String(receipt["artifact_type"]) == "report-rendering-receipt-v2" ||
    error("V2 report requires report-rendering-receipt-v2.")

  diagnostic_validate_registered_artifact_cli(report_path)
  diagnostic_validate_registered_artifact_cli(receipt_path)

  repository_root = diagnostic_find_repository_root()
  report_data = report["data"]
  diagnostics = Any[]
  for reference in report_data["observable_diagnostics"]
    diagnostic_v2_require_direct_parent(report, reference, "Blind diagnostic")
    bound = diagnostic_v2_bound_artifact(
      repository_root, reference, "observable-diagnostic-v2",
    )
    diagnostic_validate_registered_artifact_cli(bound.path)
    push!(diagnostics, bound.artifact)
  end
  diagnostic_v2_require_direct_parent(report, report_data["claim_ledger"], "Claim ledger")
  claim_bound = diagnostic_v2_bound_artifact(
    repository_root, report_data["claim_ledger"], "claim-ledger-v2",
  )
  diagnostic_validate_registered_artifact_cli(claim_bound.path)
  diagnostic_v2_validate_post_seal_appendices(repository_root, report, report_data)

  receipt_data = receipt["data"]
  String(receipt_data["source_report_artifact_id"]) == String(report["artifact_id"]) ||
    error("Rendering receipt binds a different source report ID.")
  String(receipt_data["source_report_json_sha256"]) == diagnostic_file_sha256(report_path) ||
    error("Rendering receipt binds a different source report hash.")
  markdown_path = diagnostic_require_contained_file(
    repository_root, String(receipt_data["output_markdown_path"]), "Rendered Markdown",
  )
  diagnostic_file_sha256(markdown_path) == String(receipt_data["output_markdown_sha256"]) ||
    error("Rendered Markdown hash differs from the rendering receipt.")
  filesize(markdown_path) == Int(receipt_data["output_markdown_bytes"]) ||
    error("Rendered Markdown byte count differs from the rendering receipt.")

  validate_v2_report!(
    report,
    diagnostics,
    claim_bound.artifact;
    rendering_receipt = receipt,
    repository_root = repository_root,
  )
  println(
    "Validated v2 diagnostic report ", report["artifact_id"],
    " and rendering receipt ", receipt["artifact_id"], ".",
  )
  return nothing
end

function diagnostic_dispatch_main(arguments)
  length(arguments) == 2 || return diagnostic_main(arguments)
  report = diagnostic_read_json(arguments[1])
  if String(get(report, "schema_version", "")) == "comprehensive-topology-report-v2"
    return diagnostic_v2_main(arguments)
  end
  return diagnostic_main(arguments)
end

if abspath(PROGRAM_FILE) == @__FILE__
  try
    diagnostic_dispatch_main(ARGS)
  catch diagnostic_error
    println(stderr, "ERROR: ", sprint(showerror, diagnostic_error))
    exit(1)
  end
end
