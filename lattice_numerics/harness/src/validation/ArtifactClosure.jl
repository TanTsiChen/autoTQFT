module ArtifactClosure

using SHA
import JSON3
using ..SourceResolver

export validate_source_receipt_closure

function file_sha256(path)
  return open(path, "r") do io
    bytes2hex(sha256(io))
  end
end

function contained_repository_file(repository_root, relative_path, role)
  text = String(relative_path)
  startswith(text, "lattice_numerics/") ||
    error("$(role) path is not repository-relative under lattice_numerics.")
  occursin('\\', text) && error("$(role) path must use POSIX separators.")
  any(part -> part in ("", ".", ".."), split(text, '/')) &&
    error("$(role) path contains a forbidden segment.")
  candidate = joinpath(repository_root, split(text, '/')...)
  isfile(candidate) || error("$(role) does not exist: $(text)")
  root_real = realpath(repository_root)
  candidate_real = realpath(candidate)
  relative_real = relpath(candidate_real, root_real)
  (relative_real == ".." || startswith(relative_real, "../")) &&
    error("$(role) resolves outside the repository.")
  return candidate_real
end

function blind_source_forbidden(source, document)
  artifact_type = lowercase(String(source["artifact_type"]))
  path = lowercase(String(source["path"]))
  occursin("benchmark", artifact_type) && return true
  occursin("candidate", artifact_type) && occursin("topology", artifact_type) && return true
  any(fragment -> occursin(fragment, path), (
    "/benchmarks/", "/oracles/", "candidate_topology", "candidate-topology",
  )) && return true
  for key in (
    "candidate_topology_opened", "candidate_topology_access",
    "candidate_topology_loaded", "benchmark_oracle_opened",
  )
    get(document, key, false) === true && return true
    get(get(document, "data", Dict()), key, false) === true && return true
  end
  return false
end

function resolve_payload_dataset(repository_root, document, dataset_name)
  matches = Any[]
  for payload in get(document, "payloads", Any[])
    for dataset in get(payload, "datasets", Any[])
      String(get(dataset, "name", "")) == String(dataset_name) &&
        push!(matches, (payload = payload, dataset = dataset))
    end
  end
  length(matches) == 1 ||
    error("Selected payload dataset must resolve exactly once: $(dataset_name)")
  match = only(matches)
  payload_path = contained_repository_file(
    repository_root, match.payload["path"], "Selected source payload",
  )
  file_sha256(payload_path) == String(match.payload["sha256"]) ||
    error("Selected source payload SHA-256 differs from its declaration.")
  if haskey(match.dataset, "json_pointer")
    return SourceResolver.resolve_pointer(document, match.dataset["json_pointer"])
  end
  return nothing
end

function source_value(repository_root, source, parent; phase, model_snapshot_sha256)
  for key in ("artifact_type", "artifact_id", "path", "sha256")
    String(source[key]) == String(parent[key]) ||
      error("Selected source differs from its direct parent at $(key).")
  end
  path = contained_repository_file(repository_root, source["path"], "Selected source")
  file_sha256(path) == String(source["sha256"]) ||
    error("Selected source SHA-256 differs from its declaration.")
  document = JSON3.read(read(path, String), Dict{String, Any})
  for key in ("artifact_type", "artifact_id")
    String(document[key]) == String(source[key]) ||
      error("Selected source document differs at $(key).")
  end
  if model_snapshot_sha256 !== nothing
    String(get(document, "model_snapshot_sha256", "")) == String(model_snapshot_sha256) ||
      error("Selected source has a different model snapshot SHA-256.")
  end
  String(phase) == "BLIND" && blind_source_forbidden(source, document) &&
    error("Blind criteria cannot bind benchmark or candidate-topology sources.")
  has_pointer = haskey(source, "json_pointer")
  has_dataset = haskey(source, "payload_dataset")
  has_pointer != has_dataset ||
    error("Selected source must bind exactly one JSON pointer or payload dataset.")
  return has_pointer ?
    SourceResolver.resolve_pointer(document, source["json_pointer"]) :
    resolve_payload_dataset(repository_root, document, source["payload_dataset"])
end

function validate_source_receipt_closure(
  receipt,
  parent_artifacts;
  repository_root = nothing,
  expected_raw_value = nothing,
  compare_expected_raw_value = false,
  phase = "BLIND",
  model_snapshot_sha256 = nothing,
)
  receipt isa AbstractDict || error("Source-resolution receipt must be an object.")
  String(get(receipt, "resolution_status", "")) == "RESOLVED" ||
    error("Source-resolution receipt is not resolved.")
  adapter_id = String(get(receipt, "source_adapter_id", ""))
  haskey(SourceResolver.SOURCE_ADAPTERS, adapter_id) ||
    error("Source-resolution receipt names an unknown adapter: $(adapter_id)")
  String(get(receipt, "source_adapter_sha256", "")) == SourceResolver.source_sha256() ||
    error("Source-resolution receipt has a stale adapter source hash.")
  parents = Dict{String, Any}()
  for parent in parent_artifacts
    id = String(parent["artifact_id"])
    haskey(parents, id) && error("Duplicate parent artifact ID: $(id)")
    parents[id] = parent
  end
  selected = get(receipt, "selected_sources", Any[])
  length(selected) == 1 || error("Resolved source receipt must select exactly one source.")
  candidates = get(receipt, "candidates", Any[])
  candidate_ids = String[String(candidate["artifact_id"]) for candidate in candidates]
  candidate_ids == sort(candidate_ids) ||
    error("Source-resolution candidates are not in deterministic artifact-ID order.")
  length(candidate_ids) == length(unique(candidate_ids)) ||
    error("Source-resolution receipt repeats a candidate artifact.")
  selected_candidate_ids = Set(String(candidate["artifact_id"]) for candidate in candidates if
    get(candidate, "selected", false) === true)
  selected_source_ids = Set(String(source["artifact_id"]) for source in selected)
  selected_candidate_ids == selected_source_ids ||
    error("Selected sources differ from the selected candidate set.")
  resolved_values = Any[]
  for source in selected
    id = String(source["artifact_id"])
    haskey(parents, id) || error("Selected source $(id) is not a direct parent.")
    parent = parents[id]
    String(source["artifact_type"]) == String(parent["artifact_type"]) ||
      error("Selected source type differs from its parent reference.")
    for key in ("path", "sha256")
      source_value = get(source, key, nothing)
      source_value === nothing && continue
      source_value == get(parent, key, nothing) ||
        error("Selected source $(id) differs from parent at $(key).")
    end
    String(source["artifact_type"]) in
      SourceResolver.SOURCE_ADAPTERS[adapter_id].admissible_artifact_types ||
      error("Selected source type is not admissible for $(adapter_id).")
    if repository_root !== nothing
      push!(resolved_values, source_value(
        repository_root,
        source,
        parent;
        phase = phase,
        model_snapshot_sha256 = model_snapshot_sha256,
      ))
    end
  end
  if compare_expected_raw_value && repository_root !== nothing && length(resolved_values) == 1
    only(resolved_values) == expected_raw_value ||
      error("Criterion raw result does not equal its uniquely selected source value.")
  end
  return true
end

end
