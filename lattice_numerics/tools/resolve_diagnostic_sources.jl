include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon

function source_main(args)
  require_arity(args, 1, 2, "resolve_diagnostic_sources.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  resolved = LatticeNumericsHarness.resolve_typed_source(
    request["adapter_id"], request["artifacts"];
    selector = get(request, "selector", Dict{String, Any}()),
    operand_pointer = get(request, "operand_pointer", "/data"),
    required_artifact_type = get(request, "required_artifact_type", nothing),
    criterion_id = get(request, "criterion_id", "diagnostic.source_resolution"),
    selector_scope = get(request, "selector_scope", nothing),
    strict = get(request, "strict", false),
  )
  write_json(output, Dict("value" => resolved.value, "receipt" => resolved.receipt))
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(source_main, ARGS))
end
