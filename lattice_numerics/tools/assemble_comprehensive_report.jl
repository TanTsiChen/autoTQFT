include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA

if !isdefined(LatticeNumericsHarness, :ReportAssembler)
  Base.include(
    LatticeNumericsHarness,
    joinpath(@__DIR__, "..", "harness", "src", "diagnostics", "ReportAssembler.jl"),
  )
end

function comprehensive_report_main(args)
  require_arity(
    args, 1, 2,
    "assemble_comprehensive_report.jl <request.json> [report.json|-]",
  )
  request = read_json(args[1])
  haskey(request, "report_metadata") || error("Request lacks report_metadata.")
  haskey(request, "diagnostics") || error("Request lacks diagnostic artifact bindings.")
  haskey(request, "claim_ledger") || error("Request lacks a claim-ledger artifact binding.")
  envelope_metadata = Dict{String, Any}(
    String(key) => value for (key, value) in get(request, "envelope", Dict{String, Any}())
  )
  haskey(envelope_metadata, "implementation") &&
    error("The comprehensive-report assembler implementation identity is tool-owned.")
  haskey(envelope_metadata, "producer") &&
    error("The comprehensive-report assembler producer identity is tool-owned.")
  envelope_metadata["implementation"] = Dict{String, Any}(
    "implementation_id" => "comprehensive_report_assembler",
    "version" => "2",
    "source_sha256" => bytes2hex(sha256(read(@__FILE__))),
    "registry_status" => "experimental",
  )
  envelope_metadata["producer"] = Dict{String, Any}(
    "kind" => "workflow",
    "component_id" => "comprehensive_report_assembler",
    "component_version" => "2",
  )
  artifact = LatticeNumericsHarness.ReportAssembler.assemble_comprehensive_report_artifact(
    request["report_metadata"],
    request["diagnostics"],
    request["claim_ledger"];
    post_seal_benchmark_appendices = get(
      request, "post_seal_benchmark_appendices", Any[],
    ),
    additional_artifact_ledger = get(request, "additional_artifact_ledger", Any[]),
    envelope_metadata = envelope_metadata,
  )
  write_json(length(args) == 2 ? args[2] : "-", artifact)
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(comprehensive_report_main, ARGS))
end
