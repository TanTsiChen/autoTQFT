include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon

function policy_main(args)
  require_arity(args, 1, 2, "resolve_diagnostic_policy.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  registries = LatticeNumericsHarness.load_harness_registries()
  criterion_id = String(request["criterion_id"])
  haskey(registries.criteria_by_id, criterion_id) ||
    error("Unknown v2 criterion: $(criterion_id)")
  receipt = LatticeNumericsHarness.resolve_policy(
    registries.criteria_by_id[criterion_id],
    get(request, "supplied_sources", Any[]);
    policy_registry = registries.policies_by_id,
  )
  write_json(output, receipt)
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(policy_main, ARGS))
end
