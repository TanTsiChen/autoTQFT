module SuiteAssembler

using SHA
using ..ApplicabilityResolver
using ..CriterionEvaluator
using ..PolicyResolver
using ..SourceResolver

export assemble_observable_diagnostic, assemble_complete_observable_diagnostic

const STATUSES = (
  "PASS", "FAIL", "REPORTED", "INSUFFICIENT_DATA", "NOT_EVALUATED",
  "NOT_APPLICABLE", "UNRESOLVED",
)

function criterion_scope_id(criterion)
  scope = get(criterion, "scope", Dict("scope_id" => "campaign"))
  return scope isa AbstractDict ? String(get(scope, "scope_id", "campaign")) : String(scope)
end

function assemble_observable_diagnostic(
  suite_entry,
  criteria;
  criterion_registry_version = "2",
  criterion_registry_sha256 = repeat("0", 64),
  suite_contract_sha256 = repeat("0", 64),
  source_adapter_sha256 = bytes2hex(sha256(read(@__FILE__))),
  diagnostic_instance_id = nothing,
  diagnostic_scope = nothing,
)
  suite_id = String(suite_entry["suite_id"])
  expected = String.(get(suite_entry, "criterion_ids", get(suite_entry, "criteria", Any[])))
  expected = [item isa AbstractDict ? String(item["criterion_id"]) : String(item) for item in expected]
  emitted = String[String(criterion["criterion_id"]) for criterion in criteria]
  instance_ids = String[
    String(get(criterion, "criterion_instance_id", "$(criterion["criterion_id"])@campaign"))
    for criterion in criteria
  ]
  duplicate_instances = sort!(unique(String[
    id for id in instance_ids if count(==(id), instance_ids) > 1
  ]))
  missing = sort!(collect(setdiff(Set(expected), Set(emitted))))
  unexpected = sort!(collect(setdiff(Set(emitted), Set(expected))))
  scope_ids = unique(String[criterion_scope_id(criterion) for criterion in criteria])
  expected_instance_count = length(expected) * max(length(scope_ids), 1)
  counts = Dict{String, Any}(status => count(c -> String(c["status"]) == status, criteria) for status in STATUSES)
  counts["total"] = length(criteria)
  scope_record = if diagnostic_scope isa AbstractDict
    Dict{String, Any}(String(k) => v for (k, v) in diagnostic_scope)
  elseif length(criteria) == 1 || length(scope_ids) == 1
    scope = get(first(criteria), "scope", Dict("scope_id" => "campaign", "scope_kind" => "CAMPAIGN"))
    scope isa AbstractDict ? Dict{String, Any}(String(k) => v for (k, v) in scope) :
      Dict{String, Any}("scope_id" => String(scope), "scope_kind" => "SIZE")
  else
    Dict{String, Any}("scope_id" => "campaign", "scope_kind" => "CAMPAIGN")
  end
  instance_id = diagnostic_instance_id === nothing ?
    "$(suite_id):$(scope_record["scope_id"])" : String(diagnostic_instance_id)
  payloads = Any[]
  for criterion in criteria
    append!(payloads, get(criterion, "payload_summary", Any[]))
  end
  return Dict{String, Any}(
    "diagnostic_instance_id" => instance_id,
    "observable_id" => String(get(suite_entry, "observable_id", suite_id)),
    "suite_id" => suite_id,
    "suite_version" => String(get(suite_entry, "suite_version", "2")),
    "suite_contract_path" => String(get(
      suite_entry, "path", "lattice_numerics/library/common/diagnostics/suites/v2/$(suite_id).toml",
    )),
    "suite_contract_sha256" => suite_contract_sha256,
    "criterion_registry_version" => String(criterion_registry_version),
    "criterion_registry_sha256" => criterion_registry_sha256,
    "evaluation_phase" => lowercase(String(get(suite_entry, "phase", "blind"))) == "blind" ?
      "BLIND" : "POST_SEAL_BENCHMARK",
    "scope" => scope_record,
    "source_adapter_id" => String(get(suite_entry, "source_adapter_id", "UnknownSourceAdapter")),
    "source_adapter_version" => "2",
    "source_adapter_sha256" => source_adapter_sha256,
    "criteria" => criteria,
    "criterion_counts" => counts,
    "coverage" => Dict{String, Any}(
      "registered_criterion_count" => length(expected),
      "expected_criterion_instance_count" => expected_instance_count,
      "emitted_criterion_instance_count" => length(emitted),
      "missing_criterion_ids" => missing,
      "unexpected_criterion_ids" => unexpected,
      "duplicate_criterion_instance_ids" => duplicate_instances,
      "complete" => isempty(missing) && isempty(unexpected) && isempty(duplicate_instances) &&
        length(emitted) == expected_instance_count,
    ),
    "payload_summary" => payloads,
  )
end

function normalized_scope_record(scope)
  scope isa AbstractDict &&
    return Dict{String, Any}(String(key) => value for (key, value) in scope)
  id = String(scope)
  return Dict{String, Any}(
    "scope_id" => id,
    "scope_kind" => id == "campaign" ? "CAMPAIGN" : "SIZE",
  )
end

function assemble_complete_observable_diagnostic(
  suite_entry,
  supplied_criteria,
  criteria_by_id;
  policy_registry = Dict{String, Any}(),
  policy_sources = Dict{String, Any}(),
  scopes = Any[],
  contexts = Dict{String, Any}(),
  assembly_keywords...,
)
  expected = String.(get(suite_entry, "criterion_ids", Any[]))
  isempty(expected) && error("Suite contract has no registered criterion IDs.")
  criteria = Any[criterion for criterion in supplied_criteria]
  scope_records = Any[normalized_scope_record(scope) for scope in scopes]
  if isempty(scope_records)
    seen_scope_ids = Set{String}()
    for criterion in criteria
      scope = normalized_scope_record(get(criterion, "scope", "campaign"))
      id = String(scope["scope_id"])
      id in seen_scope_ids || push!(scope_records, scope)
      push!(seen_scope_ids, id)
    end
  end
  isempty(scope_records) && push!(
    scope_records,
    Dict{String, Any}("scope_id" => "campaign", "scope_kind" => "CAMPAIGN"),
  )
  sort!(scope_records; by = scope -> String(scope["scope_id"]))
  length(scope_records) == length(Set(String(scope["scope_id"]) for scope in scope_records)) ||
    error("Diagnostic assembly scopes must have unique scope IDs.")

  emitted = Set{Tuple{String, String}}()
  for criterion in criteria
    key = (String(criterion["criterion_id"]), criterion_scope_id(criterion))
    key in emitted && error("Diagnostic assembly repeats criterion $(key[1]) at scope $(key[2]).")
    push!(emitted, key)
  end
  for scope in scope_records
    scope_id = String(scope["scope_id"])
    context = if contexts isa AbstractDict && haskey(contexts, scope_id) &&
      contexts[scope_id] isa AbstractDict
      contexts[scope_id]
    else
      contexts
    end
    for criterion_id in expected
      (criterion_id, scope_id) in emitted && continue
      haskey(criteria_by_id, criterion_id) ||
        error("Suite criterion $(criterion_id) is missing from the central registry.")
      entry = criteria_by_id[criterion_id]
      policy_candidates = policy_sources isa AbstractDict ?
        get(policy_sources, criterion_id, Any[]) : Any[]
      policy_receipt = PolicyResolver.resolve_policy(
        entry, policy_candidates; policy_registry = policy_registry,
      )
      applicable = ApplicabilityResolver.rule_applicable(
        get(entry, "applicability_rule_id", "always_applicable_v1"), context,
      )
      source_receipt = applicable ? SourceResolver.unresolved_source_receipt(
        entry["source_adapter_id"], criterion_id, scope; status = "MISSING",
      ) : nothing
      data_requirement = applicable ? Dict{String, Any}(
        "required_count" => 1,
        "observed_count" => 0,
        "required_scope" => "one unambiguous typed source operand",
        "satisfied" => false,
        "missing_inputs" => Any["typed_source_operand"],
        "next_executable_action" =>
          "Produce the registered source artifact for this criterion scope.",
      ) : Dict{String, Any}(
        "required_count" => nothing,
        "observed_count" => nothing,
        "required_scope" => "verified inapplicable criterion",
        "satisfied" => true,
        "missing_inputs" => Any[],
        "next_executable_action" => nothing,
      )
      push!(criteria, CriterionEvaluator.evaluate_criterion(
        entry;
        raw_value = nothing,
        derived_value = nothing,
        scope = scope,
        policy_resolution_receipt = policy_receipt,
        source_resolution_receipt = source_receipt,
        applicability_state = applicable ? "APPLICABLE" : "NOT_APPLICABLE",
        execution_state = "NOT_EXECUTED",
        data_sufficiency_state = applicable ? "INSUFFICIENT" : "NOT_REQUIRED",
        evaluation_state = "NOT_REQUESTED",
        data_requirement = data_requirement,
        context = context,
        limitations = applicable ?
          Any["No admissible source operand was available for this criterion scope."] : Any[],
      ))
    end
  end
  criterion_rank = Dict(id => index for (index, id) in enumerate(expected))
  sort!(criteria; by = criterion -> (
    criterion_scope_id(criterion),
    get(criterion_rank, String(criterion["criterion_id"]), typemax(Int)),
    String(criterion["criterion_id"]),
  ))
  return assemble_observable_diagnostic(suite_entry, criteria; assembly_keywords...)
end

end
