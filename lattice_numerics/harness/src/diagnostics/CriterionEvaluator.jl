module CriterionEvaluator

using SHA
using ..ApplicabilityResolver
using ..SourceResolver

export compare_values, evaluate_criterion

function compare_values(operator, left, right; uncertainty_adjustment = nothing)
  op = String(operator)
  op == "NONE" && return nothing
  op in ("EQ", "EXACT_MATCH") && return left == right
  op == "LT" && return left < right
  op == "LE" && return left <= right
  op == "GE" && return left >= right
  op == "GT" && return left > right
  op == "IS_TRUE" && return left === true
  op == "IS_FALSE" && return left === false
  if op == "WITHIN_RANGE"
    right isa AbstractVector && length(right) == 2 ||
      error("WITHIN_RANGE requires a two-element right operand.")
    return right[1] <= left <= right[2]
  elseif op == "APPROX_EQUAL"
    adjustment = uncertainty_adjustment isa AbstractDict ? uncertainty_adjustment : Dict()
    atol = Float64(get(adjustment, "absolute_tolerance", 0.0))
    rtol = Float64(get(adjustment, "relative_tolerance", 0.0))
    return isapprox(left, right; atol = atol, rtol = rtol)
  end
  error("Unsupported comparison operator: $(op)")
end

function result_record(value; kind = nothing, units = nothing)
  value === nothing && return nothing
  inferred = kind === nothing ?
    (value isa Real ? "scalar" : value isa AbstractVector ? "vector" :
      value isa AbstractMatrix ? "matrix" : value isa AbstractString ? "text_identifier" : "table") :
    String(kind)
  return Dict{String, Any}("kind" => inferred, "value" => value, "units" => units)
end

function policy_threshold(receipt)
  receipt isa AbstractDict || return Dict{String, Any}(
    "threshold_kind" => "NONE", "value" => nothing, "origin" => "NONE",
    "comparison_operator" => "NONE", "policy_id" => nothing,
    "policy_version" => nothing, "source_path" => nothing, "units" => nothing,
  )
  status = String(get(receipt, "resolution_status", "UNRESOLVED"))
  resolved = get(receipt, "resolved_threshold", nothing)
  resolved isa AbstractDict && return Dict{String, Any}(String(k) => v for (k, v) in resolved)
  origin = get(receipt, "selected_origin", nothing)
  if status == "RESOLVED" && resolved !== nothing
    return Dict{String, Any}(
      "threshold_kind" => origin == "EXACT_IDENTITY" ? "EXACT_IDENTITY" : "SCALAR",
      "value" => resolved,
      "origin" => something(origin, "NONE"),
      "comparison_operator" => String(get(receipt, "comparison_operator", "LE")),
      "policy_id" => get(receipt, "selected_policy_id", nothing),
      "policy_version" => get(receipt, "selected_policy_version", nothing),
      "source_path" => get(receipt, "selected_source_path", get(receipt, "source_path", nothing)),
      "units" => get(receipt, "units", nothing),
    )
  end
  return Dict{String, Any}(
    "threshold_kind" => "NONE", "value" => nothing,
    "origin" => status == "NOT_REQUIRED" ? "NONE" : something(origin, "NONE"),
    "comparison_operator" => "NONE",
    "policy_id" => get(receipt, "selected_policy_id", nothing),
    "policy_version" => get(receipt, "selected_policy_version", nothing),
    "source_path" => get(receipt, "selected_source_path", nothing),
    "units" => nothing,
  )
end

function normalized_scope(scope)
  scope isa AbstractDict && return Dict{String, Any}(String(k) => v for (k, v) in scope)
  id = String(scope)
  kind = id == "campaign" ? "CAMPAIGN" : "SIZE"
  return Dict{String, Any}("scope_id" => id, "scope_kind" => kind)
end

function not_required_source_receipt(criterion_id, scope, adapter_id)
  return Dict{String, Any}(
    "criterion_id" => criterion_id,
    "source_adapter_id" => String(adapter_id),
    "source_adapter_version" => "2",
    "source_adapter_sha256" => SourceResolver.source_sha256(),
    "selector_scope" => scope,
    "candidates" => Any[],
    "selected_sources" => Any[],
    "resolution_status" => "NOT_REQUIRED",
  )
end

function default_policy_receipt(criterion_id, criterion_type)
  descriptive = String(criterion_type) == "DESCRIPTIVE"
  origin = descriptive ? "NONE" : nothing
  allowed = descriptive ? ["NONE"] : ["USER_REQUEST"]
  return Dict{String, Any}(
    "criterion_id" => criterion_id,
    "resolver_id" => "criterion_default_policy_projection",
    "resolver_version" => "2",
    "resolver_source_sha256" => bytes2hex(sha256(read(@__FILE__))),
    "allowed_origins" => allowed,
    "priority_order" => allowed,
    "override_allowed" => false,
    "considered_sources" => Any[],
    "selected_origin" => origin,
    "selected_policy_id" => nothing,
    "selected_policy_version" => nothing,
    "selected_source_path" => nothing,
    "selected_field_path" => nothing,
    "resolved_threshold" => nothing,
    "override_applied" => false,
    "resolution_status" => descriptive ? "NOT_REQUIRED" : "UNRESOLVED",
  )
end

function evaluate_criterion(
  criterion_entry;
  raw_value = nothing,
  derived_value = raw_value,
  scope = "campaign",
  policy_resolution_receipt = nothing,
  source_resolution_receipt = nothing,
  applicability_state = "APPLICABLE",
  execution_state = "EXECUTED",
  data_sufficiency_state = "SUFFICIENT",
  evaluation_state = "EVALUATED",
  data_requirement = Dict{String, Any}(
    "required_count" => nothing, "observed_count" => nothing,
    "required_scope" => "bound source operands", "satisfied" => true,
    "missing_inputs" => Any[], "next_executable_action" => nothing,
  ),
  uncertainty = nothing,
  context = Dict{String, Any}(),
  unresolved_operands = Any[],
  payload_summary = nothing,
  limitations = Any[],
)
  criterion_entry isa AbstractDict || error("Criterion entry must be an object.")
  criterion_id = String(criterion_entry["criterion_id"])
  criterion_type = String(criterion_entry["criterion_type"])
  scope_record = normalized_scope(scope)
  scope_id = String(scope_record["scope_id"])

  applicability_rule_id = String(get(criterion_entry, "applicability_rule_id", "always_applicable_v1"))
  if !ApplicabilityResolver.rule_applicable(applicability_rule_id, context)
    applicability_state = "NOT_APPLICABLE"
    execution_state = "NOT_EXECUTED"
    data_sufficiency_state = "NOT_REQUIRED"
    evaluation_state = "NOT_REQUESTED"
  end

  policy_receipt = policy_resolution_receipt isa AbstractDict ? policy_resolution_receipt :
    default_policy_receipt(criterion_id, criterion_type)
  threshold = policy_threshold(policy_receipt)
  policy_status = String(get(policy_receipt, "resolution_status", "UNRESOLVED"))
  threshold_required = criterion_type != "DESCRIPTIVE" &&
    !(String(get(threshold, "origin", "NONE")) == "NONE")
  unresolved = Any[String(item) for item in unresolved_operands]
  if applicability_state == "APPLICABLE" && evaluation_state == "EVALUATED" &&
     criterion_type != "DESCRIPTIVE" && policy_status == "UNRESOLVED"
    evaluation_state = "UNRESOLVED"
    execution_state = execution_state == "EXECUTED" ? "ATTEMPTED" : execution_state
    "policy" in unresolved || push!(unresolved, "policy")
  end

  comparison_result = nothing
  comparison = nothing
  operator = get(threshold, "comparison_operator", nothing)
  if evaluation_state == "EVALUATED" && operator !== nothing && operator != "NONE"
    comparison_result = compare_values(
      operator,
      derived_value,
      get(threshold, "value", nothing);
      uncertainty_adjustment = uncertainty,
    )
    comparison = Dict{String, Any}(
      "operator" => operator,
      "left_operand" => derived_value,
      "right_operand" => get(threshold, "value", nothing),
      "result" => comparison_result,
      "uncertainty_adjustment" => uncertainty,
    )
  end

  projected = ApplicabilityResolver.project_criterion_status(
    applicability_state, execution_state, data_sufficiency_state, evaluation_state;
    criterion_type = criterion_type,
    comparison_result = comparison_result,
    raw_value_available = raw_value !== nothing,
    threshold_required = threshold_required,
    unresolved_operand = isempty(unresolved) ? nothing : first(unresolved),
  )
  sources = source_resolution_receipt isa AbstractDict ?
    get(source_resolution_receipt, "selected_sources", Any[]) : Any[]
  source_receipt = source_resolution_receipt isa AbstractDict ? source_resolution_receipt :
    not_required_source_receipt(
      criterion_id, scope_record, get(criterion_entry, "source_adapter_id", "NoSourceAdapter"),
    )
  payload_records = payload_summary === nothing ? Any[] :
    payload_summary isa AbstractVector ? Any[payload_summary...] : Any[payload_summary]
  record = Dict{String, Any}(
    "criterion_id" => criterion_id,
    "criterion_version" => String(get(criterion_entry, "criterion_version", "2")),
    "criterion_instance_id" => "$(criterion_id)@$(scope_id)",
    "observable_id" => String(get(criterion_entry, "observable_id", get(criterion_entry, "suite_id", "unknown"))),
    "suite_id" => String(criterion_entry["suite_id"]),
    "evaluation_phase" => uppercase(String(get(criterion_entry, "phase", "blind"))) == "BLIND" ?
      "BLIND" : "POST_SEAL_BENCHMARK",
    "criterion_type" => criterion_type,
    "scope" => scope_record,
    "question" => String(get(criterion_entry, "question", criterion_id)),
    "applicability" => Dict{String, Any}(
      "applicable" => applicability_state == "APPLICABLE",
      "reason_code" => projected.reason_code,
      "evaluated_model_facts" => String.(get(context, "evaluated_model_facts", Any[])),
    ),
    "applicability_state" => String(applicability_state),
    "execution_state" => String(execution_state),
    "data_sufficiency_state" => String(data_sufficiency_state),
    "evaluation_state" => String(evaluation_state),
    "reason_code" => projected.reason_code,
    "status_reason" => projected.reason_code,
    "data_requirement" => data_requirement,
    "status" => projected.status,
    "raw_result" => result_record(raw_value),
    "derived_result" => result_record(derived_value),
    "threshold" => threshold,
    "comparison" => comparison,
    "uncertainty" => uncertainty,
    "source_artifacts" => sources,
    "policy_resolution_receipt" => policy_receipt,
    "source_resolution_receipt" => source_receipt,
    "unresolved_operand" => isempty(unresolved) ? nothing : join(unresolved, ","),
    "payload_summary" => payload_records,
    "evidence_scope" => scope_id,
    "limitations" => Any[String(item) for item in limitations],
  )
  ApplicabilityResolver.validate_criterion_state!(record)
  return record
end

end
