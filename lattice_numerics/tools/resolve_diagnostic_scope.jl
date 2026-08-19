include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon

function scope_main(args)
  require_arity(args, 1, 2, "resolve_diagnostic_scope.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  result = LatticeNumericsHarness.select_scopes(
    request["scope_selector"], request["candidate_scopes"];
    scope_filter = get(request, "scope_filter", Dict{String, Any}()),
  )
  write_json(output, Dict("selected" => result.selected, "receipt" => result.receipt))
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(scope_main, ARGS))
end
