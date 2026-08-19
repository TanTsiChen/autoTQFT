include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon

function state_main(args)
  require_arity(args, 1, 2, "project_criterion_state.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  projection = LatticeNumericsHarness.project_criterion_status(
    request["applicability_state"], request["execution_state"],
    request["data_sufficiency_state"], request["evaluation_state"];
    criterion_type = get(request, "criterion_type", "NUMERICAL_QUALITY"),
    comparison_result = get(request, "comparison_result", nothing),
    raw_value_available = get(request, "raw_value_available", false),
    threshold_required = get(request, "threshold_required", true),
    unresolved_operand = get(request, "unresolved_operand", nothing),
  )
  write_json(output, Dict("status" => projection.status, "reason_code" => projection.reason_code))
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(state_main, ARGS))
end
