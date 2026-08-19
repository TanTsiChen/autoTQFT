module MissingDataAssembler

export assemble_missing_data_ledger

function assemble_missing_data_ledger(diagnostics)
  entries = Any[]
  for diagnostic in diagnostics
    criteria = haskey(diagnostic, "criteria") ? diagnostic["criteria"] :
      get(get(diagnostic, "data", Dict()), "criteria", Any[])
    for criterion in criteria
      status = String(criterion["status"])
      status in ("INSUFFICIENT_DATA", "NOT_EVALUATED", "UNRESOLVED") || continue
      requirement = get(criterion, "data_requirement", Dict{String, Any}())
      missing = get(requirement, "missing_inputs", Any[])
      isempty(missing) && (missing = Any[status == "UNRESOLVED" ?
        String(get(criterion, "unresolved_operand", "unspecified_operand")) :
        "calculation_not_executed"])
      scope = get(
        criterion,
        "scope",
        Dict{String, Any}("scope_id" => "campaign", "scope_kind" => "CAMPAIGN"),
      )
      scope_record = scope isa AbstractDict ?
        Dict{String, Any}(String(key) => value for (key, value) in scope) :
        Dict{String, Any}(
          "scope_id" => String(scope),
          "scope_kind" => String(scope) == "campaign" ? "CAMPAIGN" : "SIZE",
        )
      scope_id = String(scope_record["scope_id"])
      criterion_id = String(criterion["criterion_id"])
      next_action = get(requirement, "next_executable_action", nothing)
      if next_action === nothing
        next_action = status == "UNRESOLVED" ?
          "Resolve the recorded operand or policy branch and replay the criterion." :
          status == "INSUFFICIENT_DATA" ?
            "Produce the missing source input and replay the criterion." :
            "Execute the registered criterion evaluator for this scope."
      end
      for item in missing
        push!(entries, Dict{String, Any}(
          "criterion_id" => criterion_id,
          "criterion_instance_id" => String(get(
            criterion, "criterion_instance_id", "$(criterion_id)@$(scope_id)",
          )),
          "scope" => scope_record,
          "execution_state" => String(get(criterion, "execution_state", "NOT_EXECUTED")),
          "data_sufficiency_state" => String(get(
            criterion,
            "data_sufficiency_state",
            status == "INSUFFICIENT_DATA" ? "INSUFFICIENT" : "SUFFICIENT",
          )),
          "evaluation_state" => String(get(
            criterion,
            "evaluation_state",
            status == "UNRESOLVED" ? "UNRESOLVED" : "NOT_REQUESTED",
          )),
          "reason_code" => String(get(
            criterion,
            "reason_code",
            status == "UNRESOLVED" ? "ATTEMPTED_BUT_UNRESOLVED" :
              status == "INSUFFICIENT_DATA" ? "APPLICABLE_INPUT_MISSING" :
              "APPLICABLE_CALCULATION_NOT_EXECUTED",
          )),
          "missing_input" => String(item),
          "observed" => get(requirement, "observed_count", nothing),
          "required" => get(requirement, "required_count", nothing),
          "status" => status,
          "next_executable_action" => String(next_action),
        ))
      end
    end
  end
  sort!(entries; by = entry -> (
    String(entry["criterion_id"]),
    String(entry["scope"]["scope_id"]),
    String(entry["missing_input"]),
  ))
  return entries
end

end
