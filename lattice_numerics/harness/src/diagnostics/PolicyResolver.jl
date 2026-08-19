module PolicyResolver

using SHA
using ..HarnessTypes

export resolve_policy, threshold_from_policy

function threshold_from_policy(policy, value_path)
  current = policy
  for component in split(String(value_path), '.')
    current isa AbstractDict || error("Policy value path traverses a scalar.")
    haskey(current, component) || error("Policy value path does not resolve: $(value_path)")
    current = current[component]
  end
  return current
end

source_sha256(path = @__FILE__) = bytes2hex(sha256(read(path)))

function candidate_summary(candidate; selected = false)
  return Dict{String, Any}(
    "origin" => String(candidate["origin"]),
    "policy_id" => get(candidate, "policy_id", nothing),
    "policy_version" => get(candidate, "policy_version", nothing),
    "source_path" => get(candidate, "source_path", nothing),
    "field_path" => get(candidate, "field_path", nothing),
    "available" => get(candidate, "available", true),
    "rejection_reason" => selected || !get(candidate, "available", true) ?
      get(candidate, "rejection_reason", nothing) : "LOWER_PRIORITY",
    "resolved_value" => get(candidate, "value", nothing),
  )
end

function registered_generic_candidate(entry, policy_registry)
  policy_id = String(get(
    entry, "generic_policy_id", get(entry, "policy_id", get(entry, "threshold_policy_id", "")),
  ))
  isempty(policy_id) && return nothing
  haskey(policy_registry, policy_id) || return nothing
  policy = policy_registry[policy_id]
  field_path = String(get(entry, "policy_value_path", ""))
  isempty(field_path) && error("Generic policy $(policy_id) lacks policy_value_path.")
  prefix = "policies.$(policy_id)."
  value_path = startswith(field_path, prefix) ? field_path[(ncodeunits(prefix) + 1):end] : field_path
  registered_operator = String(get(
    entry, "resolved_comparison_operator", get(entry, "comparison_operator", "LE"),
  ))
  if registered_operator == "POLICY_DEFINED"
    leaf = lowercase(last(split(value_path, '.')))
    registered_operator = startswith(leaf, "minimum_") ? "GE" :
      (startswith(leaf, "maximum_") || occursin("tolerance", leaf) || occursin("error", leaf)) ? "LE" :
      error("Criterion $(entry["criterion_id"]) must register a concrete policy comparison operator.")
  end
  return Dict{String, Any}(
    "origin" => "GENERIC_POLICY",
    "policy_id" => policy_id,
    "policy_version" => String(get(policy, "policy_version", "1")),
    "value" => threshold_from_policy(policy, value_path),
    "operator" => registered_operator,
    "units" => get(entry, "threshold_units", nothing),
    "source_path" => "lattice_numerics/library/common/conventions/numerical-policies.toml",
    "field_path" => field_path,
    "available" => true,
    "rejection_reason" => nothing,
  )
end

function threshold_record(selected)
  origin = String(selected["origin"])
  value = get(selected, "value", nothing)
  operator = String(get(selected, "operator", "NONE"))
  return Dict{String, Any}(
    "threshold_kind" => origin == "NONE" ? "NONE" :
      origin == "EXACT_IDENTITY" ? "EXACT_IDENTITY" :
      value isa AbstractVector && length(value) == 2 ? "RANGE" : "SCALAR",
    "value" => value,
    "units" => get(selected, "units", nothing),
    "comparison_operator" => operator,
    "origin" => origin,
    "policy_id" => get(selected, "policy_id", nothing),
    "policy_version" => get(selected, "policy_version", nothing),
    "source_path" => get(selected, "source_path", nothing),
  )
end

function resolve_policy(
  criterion_entry,
  supplied_sources = Any[];
  policy_registry = Dict{String, Any}(),
)
  criterion_entry isa AbstractDict || error("Criterion registry entry must be an object.")
  criterion_id = String(criterion_entry["criterion_id"])
  allowed = String.(get(criterion_entry, "allowed_threshold_origins", Any[]))
  priority = String.(get(criterion_entry, "priority_order", allowed))
  override_allowed = Bool(get(criterion_entry, "override_allowed", false))
  isempty(allowed) && error("Criterion $(criterion_id) has no allowed threshold origins.")
  Set(priority) == Set(allowed) ||
    error("Criterion $(criterion_id) policy priority is not a permutation of allowed origins.")
  all(origin -> origin in HarnessTypes.POLICY_ORIGINS, allowed) ||
    error("Criterion $(criterion_id) has an unknown policy origin.")

  candidates = Any[candidate for candidate in supplied_sources]
  if "GENERIC_POLICY" in allowed
    generic = registered_generic_candidate(criterion_entry, policy_registry)
    generic === nothing || push!(candidates, generic)
  end
  if "EXACT_IDENTITY" in allowed
    push!(candidates, Dict{String, Any}(
      "origin" => "EXACT_IDENTITY", "policy_id" => "exact_identity",
      "policy_version" => "1", "value" => get(criterion_entry, "exact_value", true),
      "operator" => "EXACT_MATCH", "units" => nothing,
      "source_path" => "lattice_numerics/library/common/diagnostics/criterion_registry_v2.toml",
      "field_path" => "criteria.$(criterion_id).exact_value", "available" => true,
      "rejection_reason" => nothing,
    ))
  elseif "NONE" in allowed
    push!(candidates, Dict{String, Any}(
      "origin" => "NONE", "policy_id" => nothing, "policy_version" => nothing,
      "value" => nothing, "operator" => "NONE", "units" => nothing,
      "source_path" => nothing, "field_path" => nothing, "available" => true,
      "rejection_reason" => nothing,
    ))
  end

  for candidate in candidates
    origin = HarnessTypes.require_enum(candidate["origin"], HarnessTypes.POLICY_ORIGINS, "policy origin")
    origin in allowed || error("Criterion $(criterion_id) received forbidden policy origin $(origin).")
  end

  selected = nothing
  for origin in priority
    matching = filter(
      candidate -> String(candidate["origin"]) == origin && get(candidate, "available", true),
      candidates,
    )
    isempty(matching) && continue
    length(matching) == 1 || error("Ambiguous $(origin) policy for criterion $(criterion_id).")
    selected = only(matching)
    break
  end

  considered = [candidate_summary(candidate; selected = candidate === selected) for candidate in candidates]
  priority_rank = Dict(origin => index for (index, origin) in enumerate(priority))
  sort!(considered; by = candidate -> (
    get(priority_rank, String(candidate["origin"]), typemax(Int)),
    String(candidate["origin"]),
    string(get(candidate, "policy_id", "")),
    string(get(candidate, "source_path", "")),
    string(get(candidate, "field_path", "")),
  ))
  if selected === nothing
    return Dict{String, Any}(
      "criterion_id" => criterion_id,
      "resolver_id" => "registry_directed_policy_resolver",
      "resolver_version" => "2",
      "resolver_source_sha256" => source_sha256(),
      "allowed_origins" => allowed,
      "priority_order" => priority,
      "override_allowed" => override_allowed,
      "considered_sources" => considered,
      "selected_origin" => nothing,
      "selected_policy_id" => nothing,
      "selected_policy_version" => nothing,
      "selected_source_path" => nothing,
      "selected_field_path" => nothing,
      "resolved_threshold" => nothing,
      "override_applied" => false,
      "resolution_status" => "UNRESOLVED",
    )
  end

  selected_origin = String(selected["origin"])
  generic_available = any(
    candidate -> String(candidate["origin"]) == "GENERIC_POLICY" && get(candidate, "available", true),
    candidates,
  )
  override_applied = generic_available && selected_origin != "GENERIC_POLICY"
  override_applied && !override_allowed &&
    error("Criterion $(criterion_id) does not allow a generic policy override.")
  return Dict{String, Any}(
    "criterion_id" => criterion_id,
    "resolver_id" => "registry_directed_policy_resolver",
    "resolver_version" => "2",
    "resolver_source_sha256" => source_sha256(),
    "allowed_origins" => allowed,
    "priority_order" => priority,
    "override_allowed" => override_allowed,
    "considered_sources" => considered,
    "selected_origin" => selected_origin,
    "selected_policy_id" => get(selected, "policy_id", nothing),
    "selected_policy_version" => get(selected, "policy_version", nothing),
    "selected_source_path" => get(selected, "source_path", nothing),
    "selected_field_path" => get(selected, "field_path", nothing),
    "resolved_threshold" => selected_origin == "NONE" ? nothing : threshold_record(selected),
    "override_applied" => override_applied,
    "resolution_status" => selected_origin == "NONE" ? "NOT_REQUIRED" : "RESOLVED",
  )
end

end
