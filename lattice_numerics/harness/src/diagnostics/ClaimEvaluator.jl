module ClaimEvaluator

using SHA
using ..HarnessTypes
using ..ScopeResolver

export evaluate_claim, assemble_claim_ledger

function snapshot_scope_id(snapshot)
  scope = get(snapshot, "scope", get(snapshot, "scope_id", "campaign"))
  return scope isa AbstractDict ? String(get(scope, "scope_id", "campaign")) : String(scope)
end

function scope_status(rule, snapshots, scope_id)
  required = String.(get(rule, "required_criteria", Any[]))
  contradiction = Set(String.(get(rule, "contradiction_criteria", Any[])))
  scoped = filter(snapshot -> snapshot_scope_id(snapshot) == scope_id, snapshots)
  by_id = Dict{String, Any}()
  for snapshot in scoped
    id = String(snapshot["criterion_id"])
    haskey(by_id, id) && error("Scope $(scope_id) repeats criterion $(id).")
    by_id[id] = snapshot
  end
  missing = setdiff(Set(required), Set(keys(by_id)))
  isempty(missing) || return "INSUFFICIENT_EVIDENCE"
  statuses = Dict(id => String(by_id[id]["status"]) for id in required)
  any(id -> id in contradiction && statuses[id] == "FAIL", required) && return "CONTRADICTED"
  any(status -> status == "UNRESOLVED", values(statuses)) && return "UNRESOLVED"
  any(status -> status == "INSUFFICIENT_DATA", values(statuses)) && return "INSUFFICIENT_EVIDENCE"
  any(status -> status == "NOT_EVALUATED", values(statuses)) && return "NOT_EVALUATED"
  all(status -> status == "NOT_APPLICABLE", values(statuses)) && return "NOT_APPLICABLE"
  all(status -> status == "PASS", values(statuses)) && return "ESTABLISHED"
  return "INSUFFICIENT_EVIDENCE"
end

function aggregate_status(statuses, quantifier, quantifier_result)
  isempty(statuses) && return "INSUFFICIENT_EVIDENCE"
  if quantifier_result
    return "ESTABLISHED"
  elseif any(==("CONTRADICTED"), statuses)
    return "CONTRADICTED"
  elseif any(==("UNRESOLVED"), statuses)
    return "UNRESOLVED"
  elseif any(==("INSUFFICIENT_EVIDENCE"), statuses)
    return "INSUFFICIENT_EVIDENCE"
  elseif any(==("NOT_EVALUATED"), statuses)
    return "NOT_EVALUATED"
  elseif all(==("NOT_APPLICABLE"), statuses)
    return "NOT_APPLICABLE"
  end
  return "INSUFFICIENT_EVIDENCE"
end

function evaluate_claim(rule, snapshots, candidate_scopes)
  rule isa AbstractDict || error("Claim rule must be an object.")
  relevant_ids = Set(String.(vcat(
    get(rule, "required_criteria", Any[]),
    get(rule, "optional_criteria", Any[]),
    get(rule, "contradiction_criteria", Any[]),
  )))
  relevant_snapshots = Any[
    snapshot for snapshot in snapshots if String(snapshot["criterion_id"]) in relevant_ids
  ]
  sort!(relevant_snapshots; by = snapshot -> (
    snapshot_scope_id(snapshot),
    String(snapshot["criterion_id"]),
    String(get(snapshot, "observable_diagnostic_artifact_id", "")),
  ))
  selector = String(rule["scope_selector"])
  quantifier = String(rule["quantifier"])
  selected = ScopeResolver.select_scopes(
    selector,
    candidate_scopes;
    scope_filter = get(rule, "scope_filter", Dict{String, Any}()),
  )
  scope_ids = String.(selected.receipt["selected_scope_ids"])
  statuses = String[scope_status(rule, relevant_snapshots, id) for id in scope_ids]
  status_map = Dict(scope_ids[index] => statuses[index] for index in eachindex(scope_ids))
  quantifier_receipt = ScopeResolver.quantify_scopes(
    selected.selected,
    scope -> get(status_map, String(get(scope, "scope_id", get(scope, "size_id", get(scope, "artifact_id", "campaign")))), "") == "ESTABLISHED";
    quantifier = quantifier,
    at_least = get(rule, "quantifier_count", nothing),
  )
  status = aggregate_status(statuses, quantifier, Bool(quantifier_receipt["satisfied"]))
  final_result = status == "ESTABLISHED" ? true : status == "CONTRADICTED" ? false : nothing
  scope_filter = ScopeResolver.scope_filter_predicates(get(rule, "scope_filter", Dict{String, Any}()))
  aggregation_rule = String(get(rule, "aggregation_rule", "criterion_status_projection"))
  selection_receipt = Dict{String, Any}(
    "claim_id" => String(rule["claim_id"]),
    "resolver_id" => "registered_scope_quantifier_resolver",
    "resolver_version" => "2",
    "resolver_source_sha256" => ScopeResolver.scope_resolver_sha256(),
    "scope_selector" => selector,
    "quantifier" => quantifier,
    "scope_filter" => scope_filter,
    "aggregation_rule" => aggregation_rule,
    "candidate_scopes" => selected.receipt["candidate_scopes"],
    "selected_scope_ids" => scope_ids,
    "rejected_scopes" => selected.receipt["rejected_scopes"],
    "quantifier_result" => quantifier_receipt,
    "criterion_status_snapshot" => relevant_snapshots,
    "final_decision_rule_result" => final_result,
  )
  return Dict{String, Any}(
    "claim_id" => String(rule["claim_id"]),
    "claim_version" => String(get(rule, "claim_version", "2")),
    "claim_text" => String(get(rule, "claim_text", rule["claim_id"])),
    "phase" => "BLIND",
    "decision_rule_id" => String(get(rule, "decision_rule_id", "all_required_pass")),
    "contradiction_rule_id" => String(get(rule, "contradiction_rule_id", "none")),
    "scope_selector" => selector,
    "quantifier" => quantifier,
    "scope_filter" => scope_filter,
    "aggregation_rule" => aggregation_rule,
    "required_criteria" => String.(get(rule, "required_criteria", Any[])),
    "optional_criteria" => String.(get(rule, "optional_criteria", Any[])),
    "contradiction_criteria" => String.(get(rule, "contradiction_criteria", Any[])),
    "criterion_status_snapshot" => relevant_snapshots,
    "scope_selection_receipt" => selection_receipt,
    "status" => status,
    "status_reason" => "REGISTERED_SCOPE_AND_QUANTIFIER_REPLAY",
  )
end

function assemble_claim_ledger(
  claim_rules,
  snapshots,
  candidate_scopes;
  registry_version = "2",
  registry_sha256 = repeat("0", 64),
  criterion_registry_version = "2",
  criterion_registry_sha256 = repeat("0", 64),
)
  rules = claim_rules isa AbstractDict ? collect(values(claim_rules)) : Any[claim_rules...]
  sort!(rules; by = rule -> String(rule["claim_id"]))
  claims = Any[]
  for rule in rules
    claim_id = String(rule["claim_id"])
    scoped_candidates = candidate_scopes isa AbstractDict ?
      get(candidate_scopes, claim_id, get(candidate_scopes, "default", Any[])) :
      candidate_scopes
    push!(claims, evaluate_claim(rule, snapshots, scoped_candidates))
  end
  counts = Dict{String, Any}(
    status => count(claim -> String(claim["status"]) == status, claims)
    for status in HarnessTypes.CLAIM_STATUSES
  )
  counts["total"] = length(claims)
  return Dict{String, Any}(
    "registry_version" => String(registry_version),
    "registry_sha256" => String(registry_sha256),
    "criterion_registry_version" => String(criterion_registry_version),
    "criterion_registry_sha256" => String(criterion_registry_sha256),
    "scope_resolver_id" => "registered_scope_quantifier_resolver",
    "scope_resolver_version" => "2",
    "scope_resolver_sha256" => ScopeResolver.scope_resolver_sha256(),
    "claims" => claims,
    "claim_counts" => counts,
  )
end

end
