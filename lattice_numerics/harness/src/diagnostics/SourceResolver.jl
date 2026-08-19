module SourceResolver

using SHA

export SourceAdapter, SOURCE_ADAPTERS, resolve_typed_source, resolve_pointer,
  source_sha256, unresolved_source_receipt

struct SourceAdapter
  adapter_id::String
  admissible_artifact_types::Set{String}
  selection_dimensions::Vector{String}
end

const SOURCE_ADAPTERS = Dict(
  "ModelInputSourceAdapter" => SourceAdapter(
    "ModelInputSourceAdapter",
    Set(["model-snapshot-v1", "lattice-mapping-v1", "validation-report-v1"]),
    ["run_id", "size_id", "scientific_role"],
  ),
  "BandSourceAdapter" => SourceAdapter(
    "BandSourceAdapter", Set(["single-particle-band-v1", "validation-report-v1"]),
    ["run_id", "size_id"],
  ),
  "EDValidationSourceAdapter" => SourceAdapter(
    "EDValidationSourceAdapter",
    Set(["validation-report-v1", "low-energy-spectrum-v1", "lattice-mapping-v1", "ed-size-campaign-v2"]),
    ["run_id", "size_id", "scientific_role"],
  ),
  "SpectrumPerSizeSourceAdapter" => SourceAdapter(
    "SpectrumPerSizeSourceAdapter",
    Set(["low-energy-spectrum-v1", "ground-space-v1", "validation-report-v1", "run-manifest-v1"]),
    ["run_id", "size_id", "scientific_role"],
  ),
  "SpectrumSeriesSourceAdapter" => SourceAdapter(
    "SpectrumSeriesSourceAdapter",
    Set(["ed-size-campaign-v2", "ground-space-series-v1", "finite-size-scaling-v1"]),
    ["run_id", "campaign_id", "shape_family_id"],
  ),
  "LocalIndistinguishabilitySourceAdapter" => SourceAdapter(
    "LocalIndistinguishabilitySourceAdapter",
    Set(["local-indistinguishability-v1", "ground-space-v1", "ed-size-campaign-v2", "validation-report-v1"]),
    ["run_id", "size_id", "scientific_role"],
  ),
  "BoundaryTwistFlowSourceAdapter" => SourceAdapter(
    "BoundaryTwistFlowSourceAdapter",
    Set(["boundary-twist-flow-v1", "boundary-twist-flow-v2", "ground-space-v1", "ground-space-series-v1", "validation-report-v1"]),
    ["run_id", "size_id", "scientific_role"],
  ),
  "EntanglementEntropySourceAdapter" => SourceAdapter(
    "EntanglementEntropySourceAdapter",
    Set(["cut-spec-v1", "purity-evaluator-v1", "renyi-entropy-v1", "entropy-scaling-series-v1", "tee-v1"]),
    ["run_id", "size_id", "cut_id", "scientific_role"],
  ),
  "MESSourceAdapter" => SourceAdapter(
    "MESSourceAdapter",
    Set(["ground-space-v1", "cut-spec-v1", "purity-evaluator-v1", "mes-basis-v2"]),
    ["run_id", "size_id", "cut_id", "branch_id"],
  ),
  "ModularSourceAdapter" => SourceAdapter(
    "ModularSourceAdapter",
    Set(["mes-basis-v2", "cut-spec-v1", "modular-s-v2", "validation-report-v1"]),
    ["run_id", "size_id", "cut_id", "branch_id", "matrix_role"],
  ),
  "ModularTSourceAdapter" => SourceAdapter(
    "ModularTSourceAdapter",
    Set(["ground-space-v1", "mes-basis-v2", "modular-t-v1", "mapping-class-operator-v1", "modular-s-v2", "validation-report-v1"]),
    ["run_id", "size_id", "branch_id", "matrix_role"],
  ),
  "TEESourceAdapter" => SourceAdapter(
    "TEESourceAdapter",
    Set(["tee-v1", "entropy-scaling-series-v1", "modular-s-v2", "renyi-entropy-v1", "validation-report-v1"]),
    ["run_id", "campaign_id", "size_id", "branch_id"],
  ),
  "BenchmarkSourceAdapter" => SourceAdapter(
    "BenchmarkSourceAdapter",
    Set(["benchmark-report-v1", "benchmark-eligibility-receipt-v1", "validation-report-v1"]),
    ["run_id", "size_id", "scientific_role"],
  ),
  "ReproducibilitySourceAdapter" => SourceAdapter(
    "ReproducibilitySourceAdapter",
    Set(["model-snapshot-v1", "run-manifest-v1", "validation-report-v1", "report-rendering-receipt-v2"]),
    ["run_id", "scientific_role"],
  ),
)

function decode_pointer_token(token)
  return replace(String(token), "~1" => "/", "~0" => "~")
end

function resolve_pointer(document, pointer)
  text = String(pointer)
  text in ("", "#") && return document
  startswith(text, "#/") && (text = text[2:end])
  startswith(text, '/') || error("JSON pointer must begin with slash.")
  current = document
  for raw in split(text[2:end], '/')
    token = decode_pointer_token(raw)
    if current isa AbstractDict
      haskey(current, token) || error("JSON pointer does not resolve: $(pointer)")
      current = current[token]
    elseif current isa AbstractVector
      index = tryparse(Int, token)
      index === nothing && error("JSON pointer array index is not an integer.")
      0 <= index < length(current) || error("JSON pointer array index is out of range.")
      current = current[index + 1]
    else
      error("JSON pointer traverses a scalar.")
    end
  end
  return current
end

function lookup_dimension(artifact, key)
  haskey(artifact, key) && return artifact[key]
  data = get(artifact, "data", nothing)
  data isa AbstractDict && haskey(data, key) && return data[key]
  scope = data isa AbstractDict ? get(data, "scope", nothing) : nothing
  scope isa AbstractDict && haskey(scope, key) && return scope[key]
  return nothing
end

function source_reference(artifact, pointer)
  normalized_pointer = startswith(String(pointer), "#") ? String(pointer)[2:end] : String(pointer)
  return Dict{String, Any}(
    "artifact_type" => String(artifact["artifact_type"]),
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => get(artifact, "path", nothing),
    "sha256" => get(artifact, "sha256", nothing),
    "json_pointer" => normalized_pointer,
  )
end

source_sha256(path = @__FILE__) = bytes2hex(sha256(read(path)))

function normalized_scope(scope, selector)
  scope isa AbstractDict && return Dict{String, Any}(String(k) => v for (k, v) in scope)
  id = scope === nothing ? String(get(selector, "size_id", get(selector, "run_id", "campaign"))) : String(scope)
  kind = haskey(selector, "cut_id") ? "CUT" : haskey(selector, "size_id") ? "SIZE" :
    haskey(selector, "run_id") ? "RUN" : "CAMPAIGN"
  return Dict{String, Any}("scope_id" => id, "scope_kind" => kind)
end

function candidate_record(artifact, selected, reason)
  for key in ("artifact_type", "artifact_id", "path", "sha256")
    haskey(artifact, key) || error("Source artifact lacks $(key).")
  end
  return Dict{String, Any}(
    "artifact_type" => String(artifact["artifact_type"]),
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => String(artifact["path"]),
    "sha256" => String(artifact["sha256"]),
    "scope_match" => reason === nothing || !startswith(String(reason), "SELECTOR_MISMATCH"),
    "selected" => selected,
    "rejection_reason" => reason,
  )
end

function unresolved_source_receipt(
  adapter_id,
  criterion_id,
  selector_scope;
  status = "MISSING",
  candidates = Any[],
)
  id = String(adapter_id)
  haskey(SOURCE_ADAPTERS, id) || error("Unknown source adapter: $(id)")
  status_name = String(status)
  status_name in ("MISSING", "AMBIGUOUS", "INVALID", "NOT_REQUIRED") ||
    error("Invalid unresolved source status: $(status_name)")
  scope = selector_scope isa AbstractDict ?
    Dict{String, Any}(String(key) => value for (key, value) in selector_scope) :
    Dict{String, Any}(
      "scope_id" => String(selector_scope),
      "scope_kind" => String(selector_scope) == "campaign" ? "CAMPAIGN" : "SIZE",
    )
  ordered = sort!(Any[candidate for candidate in candidates]; by = item -> String(item["artifact_id"]))
  return Dict{String, Any}(
    "criterion_id" => String(criterion_id),
    "source_adapter_id" => id,
    "source_adapter_version" => "2",
    "source_adapter_sha256" => source_sha256(),
    "selector_scope" => scope,
    "candidates" => ordered,
    "selected_sources" => Any[],
    "resolution_status" => status_name,
  )
end

function resolve_typed_source(
  adapter_id,
  artifacts;
  selector = Dict{String, Any}(),
  operand_pointer = "/data",
  required_artifact_type = nothing,
  criterion_id = "diagnostic.source_resolution",
  selector_scope = nothing,
  strict = true,
)
  id = String(adapter_id)
  haskey(SOURCE_ADAPTERS, id) || error("Unknown source adapter: $(id)")
  adapter = SOURCE_ADAPTERS[id]
  selected = Any[]
  rejected = Any[]
  candidate_records = Any[]
  for artifact in artifacts
    artifact isa AbstractDict || error("Source artifact must be an object.")
    artifact_type = String(get(artifact, "artifact_type", ""))
    reason = nothing
    if !(artifact_type in adapter.admissible_artifact_types)
      reason = "ARTIFACT_TYPE_NOT_ADMISSIBLE"
    elseif required_artifact_type !== nothing && artifact_type != String(required_artifact_type)
      reason = "ARTIFACT_TYPE_NOT_SELECTED"
    else
      for (key, expected) in selector
        String(key) in adapter.selection_dimensions ||
          error("Adapter $(id) does not support selector dimension $(key).")
        actual = lookup_dimension(artifact, String(key))
        if actual != expected
          reason = "SELECTOR_MISMATCH_$(uppercase(String(key)))"
          break
        end
      end
    end
    if reason === nothing
      push!(selected, artifact)
    end
    push!(rejected, reason === nothing ? nothing : Dict(
      "artifact_id" => get(artifact, "artifact_id", "unknown"),
      "reason" => reason,
    ))
    push!(candidate_records, candidate_record(artifact, reason === nothing, reason))
  end
  filter!(item -> item !== nothing, rejected)

  sort!(candidate_records; by = item -> String(item["artifact_id"]))
  candidate_ids = String[item["artifact_id"] for item in candidate_records]
  if length(selected) != 1
    status = isempty(selected) ? "MISSING" : "AMBIGUOUS"
    if status == "AMBIGUOUS"
      for candidate in candidate_records
        if get(candidate, "selected", false) === true
          candidate["selected"] = false
          candidate["rejection_reason"] = "AMBIGUOUS_MATCH"
        end
      end
    end
    receipt = Dict{String, Any}(
      "criterion_id" => String(criterion_id),
      "source_adapter_id" => id,
      "source_adapter_version" => "2",
      "source_adapter_sha256" => source_sha256(),
      "selector_scope" => normalized_scope(selector_scope, selector),
      "candidates" => candidate_records,
      "selected_sources" => Any[],
      "resolution_status" => status,
    )
    strict && error("Source resolution $(status) for adapter $(id): candidates $(candidate_ids)")
    return (value = nothing, source = nothing, receipt = receipt)
  end
  artifact = only(selected)
  value = resolve_pointer(artifact, operand_pointer)
  reference = source_reference(artifact, String(operand_pointer))
  receipt = Dict{String, Any}(
    "criterion_id" => String(criterion_id),
    "source_adapter_id" => id,
    "source_adapter_version" => "2",
    "source_adapter_sha256" => source_sha256(),
    "selector_scope" => normalized_scope(selector_scope, selector),
    "candidates" => candidate_records,
    "selected_sources" => Any[reference],
    "resolution_status" => "RESOLVED",
  )
  return (value = value, source = artifact, receipt = receipt)
end

end
