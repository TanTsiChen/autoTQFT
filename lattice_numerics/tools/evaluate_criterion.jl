include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon

function criterion_main(args)
  require_arity(args, 1, 2, "evaluate_criterion.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  registries = LatticeNumericsHarness.load_harness_registries()
  criterion_id = String(request["criterion_id"])
  haskey(registries.criteria_by_id, criterion_id) ||
    error("Unknown v2 criterion: $(criterion_id)")
  entry = registries.criteria_by_id[criterion_id]
  policy_receipt = get(request, "policy_resolution_receipt", nothing)
  if policy_receipt === nothing
    policy_receipt = LatticeNumericsHarness.resolve_policy(
      entry, get(request, "supplied_policy_sources", Any[]);
      policy_registry = registries.policies_by_id,
    )
  end
  source_receipt = get(request, "source_resolution_receipt", nothing)
  raw_value = get(request, "raw_value", nothing)
  execution_state = get(request, "execution_state", "EXECUTED")
  data_sufficiency_state = get(request, "data_sufficiency_state", "SUFFICIENT")
  evaluation_state = get(request, "evaluation_state", "EVALUATED")
  unresolved_operands = Any[get(request, "unresolved_operands", Any[])...]
  data_requirement = get(request, "data_requirement", Dict{String, Any}(
    "required_count" => nothing, "observed_count" => nothing,
    "required_scope" => "bound source operands", "satisfied" => true,
    "missing_inputs" => Any[], "next_executable_action" => nothing,
  ))
  if source_receipt === nothing && haskey(request, "artifacts")
    haskey(request, "operand_pointer") ||
      error("Typed source resolution requires operand_pointer.")
    resolved = LatticeNumericsHarness.resolve_typed_source(
      entry["source_adapter_id"],
      request["artifacts"];
      selector = get(request, "selector", Dict{String, Any}()),
      operand_pointer = request["operand_pointer"],
      required_artifact_type = get(request, "required_artifact_type", nothing),
      criterion_id = criterion_id,
      selector_scope = get(request, "scope", nothing),
      strict = false,
    )
    source_receipt = resolved.receipt
    source_status = String(source_receipt["resolution_status"])
    if source_status == "RESOLVED"
      raw_value === nothing && (raw_value = resolved.value)
    elseif source_status == "MISSING"
      execution_state = "NOT_EXECUTED"
      data_sufficiency_state = "INSUFFICIENT"
      evaluation_state = "NOT_REQUESTED"
      data_requirement = Dict{String, Any}(
        "required_count" => 1,
        "observed_count" => 0,
        "required_scope" => "one unambiguous typed source operand",
        "satisfied" => false,
        "missing_inputs" => Any["typed_source_operand"],
        "next_executable_action" =>
          "Produce the registered source artifact for this criterion scope.",
      )
    else
      execution_state = "ATTEMPTED"
      data_sufficiency_state = "SUFFICIENT"
      evaluation_state = "UNRESOLVED"
      push!(unresolved_operands, "source_selection")
    end
  elseif source_receipt === nothing
    context = get(request, "context", Dict{String, Any}())
    applicable = LatticeNumericsHarness.rule_applicable(
      get(entry, "applicability_rule_id", "always_applicable_v1"), context,
    )
    applicable && error(
      "Applicable criterion evaluation requires source_resolution_receipt or artifacts plus operand_pointer.",
    )
  end
  record = LatticeNumericsHarness.evaluate_criterion(
    entry;
    raw_value = raw_value,
    derived_value = get(request, "derived_value", raw_value),
    scope = get(request, "scope", "campaign"),
    policy_resolution_receipt = policy_receipt,
    source_resolution_receipt = source_receipt,
    applicability_state = get(request, "applicability_state", "APPLICABLE"),
    execution_state = execution_state,
    data_sufficiency_state = data_sufficiency_state,
    evaluation_state = evaluation_state,
    data_requirement = data_requirement,
    uncertainty = get(request, "uncertainty", nothing),
    context = get(request, "context", Dict{String, Any}()),
    unresolved_operands = unresolved_operands,
    payload_summary = get(request, "payload_summary", nothing),
    limitations = get(request, "limitations", Any[]),
  )
  write_json(output, record)
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(criterion_main, ARGS))
end
