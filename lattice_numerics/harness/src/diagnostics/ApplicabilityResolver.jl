module ApplicabilityResolver

using ..HarnessTypes

export project_criterion_status, validate_state_tuple, validate_criterion_state!

function rule_applicable(rule_id, context)
  rule = String(rule_id)
  rule in ("", "always_applicable_v1") && return true
  dimension = get(context, "ground_group_dimension", nothing)
  rule in ("multiplet_dimension_gt_one", "ground_group_dimension_gt_one_v1") &&
    return dimension === nothing ? true : Int(dimension) > 1
  rule == "ground_group_dimension_eq_one_v1" &&
    return dimension === nothing ? true : Int(dimension) == 1
  context_keys = Dict(
    "conserved_u1_available_v1" => "conserved_u1_available",
    "direct_tee_route_applicable_v1" => "direct_tee_route_applicable",
    "modular_s_route_applicable_v1" => "modular_s_route_applicable",
    "modular_t_route_applicable_v1" => "modular_t_route_applicable",
    "modular_tee_route_applicable_v1" => "modular_tee_route_applicable",
    "post_seal_benchmark_phase_v1" => "post_seal_benchmark_phase",
  )
  haskey(context_keys, rule) || error("Unknown applicability rule: $(rule)")
  key = context_keys[rule]
  return !haskey(context, key) || Bool(context[key])
end

export rule_applicable

function validate_state_tuple(
  applicability_state,
  execution_state,
  data_sufficiency_state,
  evaluation_state,
)
  applicability = HarnessTypes.require_enum(
    applicability_state, HarnessTypes.APPLICABILITY_STATES, "applicability state",
  )
  execution = HarnessTypes.require_enum(
    execution_state, HarnessTypes.EXECUTION_STATES, "execution state",
  )
  sufficiency = HarnessTypes.require_enum(
    data_sufficiency_state, HarnessTypes.DATA_SUFFICIENCY_STATES,
    "data sufficiency state",
  )
  evaluation = HarnessTypes.require_enum(
    evaluation_state, HarnessTypes.EVALUATION_STATES, "evaluation state",
  )

  applicability == "NOT_APPLICABLE" && evaluation == "EVALUATED" &&
    error("An inapplicable criterion cannot be evaluated.")
  execution == "NOT_EXECUTED" && evaluation == "EVALUATED" &&
    error("An unexecuted criterion cannot be evaluated.")
  evaluation == "EVALUATED" && execution != "EXECUTED" &&
    error("EVALUATED requires EXECUTED.")
  sufficiency == "INSUFFICIENT" && evaluation == "EVALUATED" &&
    error("Insufficient data cannot produce an evaluated result.")
  evaluation == "NOT_REQUESTED" && execution == "EXECUTED" &&
    error("An executed criterion cannot be NOT_REQUESTED.")
  return (
    applicability_state = applicability,
    execution_state = execution,
    data_sufficiency_state = sufficiency,
    evaluation_state = evaluation,
  )
end

function project_criterion_status(
  applicability_state,
  execution_state,
  data_sufficiency_state,
  evaluation_state;
  criterion_type = "NUMERICAL_QUALITY",
  comparison_result = nothing,
  raw_value_available = false,
  threshold_required = true,
  unresolved_operand = nothing,
)
  state = validate_state_tuple(
    applicability_state, execution_state, data_sufficiency_state, evaluation_state,
  )

  if state.applicability_state == "NOT_APPLICABLE"
    return (status = "NOT_APPLICABLE", reason_code = "VERIFIED_NOT_APPLICABLE")
  elseif state.data_sufficiency_state == "INSUFFICIENT"
    return (status = "INSUFFICIENT_DATA", reason_code = "APPLICABLE_INPUT_MISSING")
  elseif state.execution_state == "NOT_EXECUTED"
    return (
      status = "NOT_EVALUATED",
      reason_code = "APPLICABLE_CALCULATION_NOT_EXECUTED",
    )
  elseif state.execution_state == "ATTEMPTED" || state.evaluation_state == "UNRESOLVED"
    unresolved_operand === nothing &&
      error("An unresolved criterion must identify an unresolved operand, branch, or policy.")
    reason = String(unresolved_operand) == "policy" ?
      "APPLICABLE_THRESHOLD_UNRESOLVED" : "ATTEMPTED_BUT_UNRESOLVED"
    return (status = "UNRESOLVED", reason_code = reason)
  elseif state.evaluation_state == "NOT_REQUESTED"
    return (status = "NOT_EVALUATED", reason_code = "APPLICABLE_CALCULATION_NOT_EXECUTED")
  end

  if String(criterion_type) == "DESCRIPTIVE" || (!threshold_required && raw_value_available)
    raw_value_available || error("A reported criterion must have a raw value.")
    return (status = "REPORTED", reason_code = "APPLICABLE_RAW_VALUE_AVAILABLE")
  end
  comparison_result isa Bool || begin
    unresolved_operand === nothing && (unresolved_operand = "policy")
    return (
      status = "UNRESOLVED",
      reason_code = "APPLICABLE_THRESHOLD_UNRESOLVED",
    )
  end
  return (
    status = comparison_result ? "PASS" : "FAIL",
    reason_code = "APPLICABLE_AND_EVALUATED",
  )
end

function validate_criterion_state!(record)
  record isa AbstractDict || error("Criterion record must be an object.")
  for key in (
    "applicability_state", "execution_state", "data_sufficiency_state",
    "evaluation_state", "status", "reason_code",
  )
    haskey(record, key) || error("Criterion record lacks $(key).")
  end
  state = validate_state_tuple(
    record["applicability_state"], record["execution_state"],
    record["data_sufficiency_state"], record["evaluation_state"],
  )
  status = HarnessTypes.require_enum(record["status"], HarnessTypes.CRITERION_STATUSES, "status")
  reason = HarnessTypes.require_enum(record["reason_code"], HarnessTypes.REASON_CODES, "reason code")

  status in ("PASS", "FAIL", "REPORTED") && state.execution_state != "EXECUTED" &&
    error("$(status) requires execution_state = EXECUTED.")
  status in ("PASS", "FAIL", "REPORTED") && state.evaluation_state != "EVALUATED" &&
    error("$(status) requires evaluation_state = EVALUATED.")
  status == "NOT_APPLICABLE" && state.applicability_state != "NOT_APPLICABLE" &&
    error("NOT_APPLICABLE requires applicability_state = NOT_APPLICABLE.")
  status == "INSUFFICIENT_DATA" && state.data_sufficiency_state != "INSUFFICIENT" &&
    error("INSUFFICIENT_DATA requires an unsatisfied data requirement.")
  status == "NOT_EVALUATED" && get(get(record, "comparison", Dict()), "result", nothing) === true &&
    error("NOT_EVALUATED cannot carry a successful comparison.")
  status == "FAIL" && state.data_sufficiency_state == "INSUFFICIENT" &&
    error("FAIL requires sufficient data.")
  status == "FAIL" && !(get(get(record, "comparison", Dict()), "result", nothing) === false) &&
    error("FAIL requires a replayable false comparison.")
  if status == "UNRESOLVED"
    unresolved = get(record, "unresolved_operand", nothing)
    (unresolved === nothing || isempty(strip(String(unresolved)))) &&
      error("UNRESOLVED must identify an operand, branch, or policy.")
  end
  status in ("PASS", "FAIL", "REPORTED") &&
    !(reason in ("APPLICABLE_AND_EVALUATED", "APPLICABLE_RAW_VALUE_AVAILABLE")) &&
    error("Evaluated status $(status) has a non-executed or unresolved reason code.")
  status == "PASS" && !(get(get(record, "comparison", Dict()), "result", nothing) === true) &&
    error("PASS requires a replayable true comparison.")
  status == "REPORTED" && get(record, "raw_result", nothing) === nothing &&
    error("REPORTED requires a raw result.")
  expected_reasons = Dict(
    "NOT_APPLICABLE" => Set(["VERIFIED_NOT_APPLICABLE"]),
    "INSUFFICIENT_DATA" => Set(["APPLICABLE_INPUT_MISSING"]),
    "NOT_EVALUATED" => Set(["APPLICABLE_CALCULATION_NOT_EXECUTED"]),
    "UNRESOLVED" => Set(["APPLICABLE_THRESHOLD_UNRESOLVED", "ATTEMPTED_BUT_UNRESOLVED"]),
  )
  haskey(expected_reasons, status) && !(reason in expected_reasons[status]) &&
    error("Status $(status) has incompatible reason code $(reason).")
  return record
end

end
