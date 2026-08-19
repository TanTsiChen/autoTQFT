module ScopeResolver

using SHA
using ..HarnessTypes

export select_scopes, quantify_scopes, scope_filter_predicates, scope_record,
  scope_resolver_sha256

scope_resolver_sha256() = bytes2hex(sha256(read(@__FILE__)))

scope_id(scope) = String(get(scope, "scope_id", get(scope, "size_id", get(scope, "artifact_id", "campaign"))))

function scope_record(scope)
  nested = get(scope, "scope", nothing)
  nested isa AbstractDict && return Dict{String, Any}(String(k) => v for (k, v) in nested)
  kind = String(get(scope, "scope_kind",
    get(scope, "aggregate", false) ? "AGGREGATE_ARTIFACT" :
    haskey(scope, "size_id") || scope_id(scope) != "campaign" ? "SIZE" : "CAMPAIGN"))
  result = Dict{String, Any}("scope_id" => scope_id(scope), "scope_kind" => uppercase(kind))
  for key in ("campaign_id", "run_id", "size_id", "cut_id", "branch_id", "scientific_role")
    haskey(scope, key) && (result[key] = scope[key])
  end
  return result
end

function scope_filter_predicates(scope_filter)
  aliases = Dict(
    "required_roles" => ("scientific_roles", "CONTAINS"),
    "validation_statuses" => ("validation_status", "IN"),
    "artifact_types" => ("artifact_type", "IN"),
    "matrix_roles" => ("matrix_role", "IN"),
    "branch_statuses" => ("branch_status", "IN"),
    "verlinde_branch_statuses" => ("verlinde_branch_status", "IN"),
  )
  predicates = Any[]
  for (raw_key, value) in sort!(collect(scope_filter); by = item -> String(first(item)))
    key = String(raw_key)
    if haskey(aliases, key)
      field, operator = aliases[key]
    elseif endswith(key, "_minimum")
      field, operator = key[1:(end - ncodeunits("_minimum"))], "GE"
    elseif value isa AbstractVector
      field, operator = key, "IN"
    else
      field, operator = key, "EQ"
    end
    normalized_value = value isa AbstractVector && all(
      item -> item isa AbstractString || item isa Real || item isa Bool,
      value,
    ) ? sort!(Any[value...]; by = string) : value
    push!(predicates, Dict{String, Any}(
      "field" => field, "operator" => operator, "value" => normalized_value,
    ))
  end
  return predicates
end

function candidate_value(scope, key)
  haskey(scope, key) && return scope[key]
  nested = get(scope, "scope", nothing)
  nested isa AbstractDict && haskey(nested, key) && return nested[key]
  return nothing
end

function filter_matches(scope, scope_filter)
  for (key, expected) in scope_filter
    name = String(key)
    if name == "required_roles"
      actual_roles = candidate_value(scope, "scientific_roles")
      actual_roles === nothing && (actual_roles = candidate_value(scope, "roles"))
      actual = actual_roles isa AbstractVector ? Set(String.(actual_roles)) : Set([String(something(actual_roles, ""))])
      issubset(Set(String.(expected)), actual) || return false
      continue
    elseif haskey(Dict(
      "validation_statuses" => "validation_status", "artifact_types" => "artifact_type",
      "matrix_roles" => "matrix_role", "branch_statuses" => "branch_status",
      "verlinde_branch_statuses" => "verlinde_branch_status",
    ), name)
      mapped = Dict(
        "validation_statuses" => "validation_status", "artifact_types" => "artifact_type",
        "matrix_roles" => "matrix_role", "branch_statuses" => "branch_status",
        "verlinde_branch_statuses" => "verlinde_branch_status",
      )[name]
      candidate_value(scope, mapped) in expected || return false
      continue
    elseif endswith(name, "_minimum")
      field = name[1:(end - ncodeunits("_minimum"))]
      actual = candidate_value(scope, field)
      actual isa Real && actual >= expected || return false
      continue
    end
    actual = candidate_value(scope, name)
    if expected isa AbstractVector
      matches = actual isa AbstractVector ?
        !isempty(intersect(Set(actual), Set(expected))) : actual in expected
      matches || return false
    elseif actual != expected
      return false
    end
  end
  return true
end

function select_scopes(selector, candidates; scope_filter = Dict{String, Any}())
  selector_name = HarnessTypes.require_enum(selector, HarnessTypes.SCOPE_SELECTORS, "scope selector")
  ordered = sort!(Any[candidate for candidate in candidates]; by = scope_id)
  ordered_ids = scope_id.(ordered)
  length(ordered_ids) == length(unique(ordered_ids)) ||
    error("Scope candidates must have unique scope IDs.")
  filtered = filter(scope -> filter_matches(scope, scope_filter), ordered)
  selected = Any[]

  if selector_name == "CAMPAIGN"
    selected = filter(
      scope -> uppercase(String(get(scope_record(scope), "scope_kind", ""))) == "CAMPAIGN",
      filtered,
    )
  elseif selector_name == "EACH_COMPLETED_SIZE"
    selected = filter(scope -> get(scope, "completed", false), filtered)
  elseif selector_name == "ANY_VALIDATION_READY_SIZE"
    selected = filter(scope -> get(scope, "validation_ready", false), filtered)
  elseif selector_name == "ALL_SHAPE_COMPATIBLE_SIZES"
    selected = filter(scope -> get(scope, "validation_ready", false) && get(scope, "shape_compatible", false), filtered)
  elseif selector_name == "LARGEST_VALIDATION_READY_SIZE"
    ready = filter(scope -> get(scope, "validation_ready", false), filtered)
    if !isempty(ready)
      _, largest_index = findmax(
        scope -> Float64(get(scope, "size_metric_value", 0.0)),
        ready,
      )
      selected = Any[ready[largest_index]]
    end
  elseif selector_name in ("SELECTED_MODULAR_SIZE", "SELECTED_COMPETING_ORDER_SIZE", "SELECTED_TWIST_SIZE")
    role = Dict(
      "SELECTED_MODULAR_SIZE" => "modular",
      "SELECTED_COMPETING_ORDER_SIZE" => "competing_order",
      "SELECTED_TWIST_SIZE" => "twist",
    )[selector_name]
    selected = filter(scope -> begin
      roles = candidate_value(scope, "scientific_roles")
      roles === nothing && (roles = candidate_value(scope, "roles"))
      role in String.(roles isa AbstractVector ? roles : Any[something(roles, "")])
    end, filtered)
  elseif selector_name == "AGGREGATE_ARTIFACT"
    selected = filter(scope -> get(scope, "aggregate", false) ||
      uppercase(String(get(scope_record(scope), "scope_kind", ""))) == "AGGREGATE_ARTIFACT", filtered)
  end

  selected_ids = Set(scope_id.(selected))
  rejected = Any[
    Dict{String, Any}(
      "scope_id" => scope_id(scope),
      "reason" => filter_matches(scope, scope_filter) ? "SELECTOR_NOT_SATISFIED" : "SCOPE_FILTER_MISMATCH",
    )
    for scope in ordered if !(scope_id(scope) in selected_ids)
  ]
  return (
    selected = selected,
    receipt = Dict{String, Any}(
      "scope_selector" => selector_name,
      "candidate_scopes" => Any[
        Dict{String, Any}(
          "scope" => scope_record(scope),
          "eligible" => scope_id(scope) in selected_ids,
          "rejection_reason" => scope_id(scope) in selected_ids ? nothing :
            filter_matches(scope, scope_filter) ? "SELECTOR_NOT_SATISFIED" : "SCOPE_FILTER_MISMATCH",
        ) for scope in ordered
      ],
      "selected_scope_ids" => scope_id.(selected),
      "rejected_scopes" => rejected,
      "scope_filter" => scope_filter_predicates(scope_filter),
    ),
  )
end

function quantify_scopes(selected, predicate; quantifier = "EXISTS", at_least = nothing)
  name = HarnessTypes.require_enum(quantifier, HarnessTypes.QUANTIFIERS, "claim quantifier")
  results = Bool[predicate(scope) for scope in selected]
  result = if name == "EXISTS"
    any(results)
  elseif name == "FOR_ALL"
    !isempty(results) && all(results)
  elseif name == "EXACTLY_ONE"
    count(identity, results) == 1
  elseif name == "AT_LEAST"
    at_least isa Integer || error("AT_LEAST requires an integer bound.")
    count(identity, results) >= at_least
  elseif name == "AGGREGATE"
    length(results) == 1 && only(results)
  else
    false
  end
  return Dict{String, Any}(
    "candidate_count" => length(results),
    "selected_count" => count(identity, results),
    "required_count" => name == "AT_LEAST" ? at_least :
      name == "EXACTLY_ONE" ? 1 : name in ("FOR_ALL", "AGGREGATE") ? length(results) : 1,
    "satisfied" => result,
    "result_reason" => result ? "QUANTIFIER_SATISFIED" : "QUANTIFIER_NOT_SATISFIED",
  )
end

end
