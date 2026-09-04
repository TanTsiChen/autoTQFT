# Validate a typed artifact envelope, payload hashes, and declared HDF5 datasets.

using SHA
using TOML

Base.find_package("JSON3") === nothing && error(
  "JSON3.jl is required in the selected artifact environment.",
)
import JSON3

include(joinpath(@__DIR__, "validate_diagnostic_report.jl"))
# Bundle construction is defined in `lattice_numerics/tools/model_source.jl`.
isdefined(@__MODULE__, :ModelSource) ||
  include(joinpath(@__DIR__, "model_source.jl"))

if Base.find_package("HDF5") !== nothing
  import HDF5
end

function file_sha256(path)
  return open(path, "r") do io
    bytes2hex(sha256(io))
  end
end

function usage_error()
  error(
    "Usage: julia --project=<selected-environment> " *
    "lattice_numerics/tools/validate_artifact.jl <artifact.json>",
  )
end

function find_repository_root()
  git_command = Sys.which("git")
  git_command === nothing && error("Git is required to locate the repository root.")
  root = try
    strip(
      read(
        pipeline(
          `$git_command -C $(@__DIR__) rev-parse --show-toplevel`,
          stderr = devnull,
        ),
        String,
      ),
    )
  catch
    error("Unable to locate the Git repository root.")
  end
  isdir(joinpath(root, "lattice_numerics")) ||
    error("The repository root does not contain lattice_numerics.")
  return root
end

function repository_path(repository_root, relative_path)
  relative_path isa AbstractString || error("Payload path must be a string.")
  startswith(relative_path, "lattice_numerics/") ||
    error("Payload path must be repository-relative under lattice_numerics.")
  occursin('\\', relative_path) && error("Payload path must use POSIX separators.")
  any(part -> part in ("", ".", ".."), split(relative_path, '/')) &&
    error("Payload path contains a forbidden segment.")
  return joinpath(repository_root, split(relative_path, '/')...)
end

function require_contained_file(repository_root, relative_path, role)
  candidate = repository_path(repository_root, relative_path)
  isfile(candidate) || error("$(role) does not exist: $(relative_path)")
  root_real = realpath(repository_root)
  candidate_real = realpath(candidate)
  relative_real = relpath(candidate_real, root_real)
  (relative_real == ".." || startswith(relative_real, "../")) &&
    error("$(role) resolves outside the repository through a symbolic link.")
  return candidate_real
end

function require_keys(object, keys, context)
  for key in keys
    haskey(object, key) || error("Missing $(context) field: $(key)")
  end
end

function json_equal(left, right)
  if left isa Real && !(left isa Bool) && right isa Real && !(right isa Bool)
    return left == right
  end
  return left == right
end

function decode_json_pointer_token(token)
  return replace(token, "~1" => "/", "~0" => "~")
end

function resolve_json_pointer(document, fragment)
  fragment == "#" && return document
  startswith(fragment, "#/") ||
    error("Unsupported JSON Schema fragment: $(fragment)")
  current = document
  for raw_token in split(fragment[3:end], '/')
    token = decode_json_pointer_token(raw_token)
    if current isa AbstractDict
      haskey(current, token) ||
        error("Unresolved JSON Schema pointer token: $(token)")
      current = current[token]
    elseif current isa AbstractVector
      index = tryparse(Int, token)
      index === nothing && error("Invalid JSON Schema array pointer: $(token)")
      0 <= index < length(current) ||
        error("JSON Schema array pointer is out of range: $(token)")
      current = current[index + 1]
    else
      error("JSON Schema pointer traverses a scalar at token: $(token)")
    end
  end
  return current
end

function load_schema_document(path, cache)
  normalized = normpath(path)
  haskey(cache, normalized) && return cache[normalized]
  isfile(normalized) || error("Referenced JSON Schema does not exist: $(normalized)")
  document = JSON3.read(read(normalized, String), Dict{String, Any})
  cache[normalized] = document
  return document
end

function resolve_schema_reference(reference, context_path, context_document, cache)
  reference_string = String(reference)
  pieces = split(reference_string, '#'; limit = 2)
  reference_path = pieces[1]
  fragment = length(pieces) == 2 ? "#" * pieces[2] : "#"
  if isempty(reference_path)
    return resolve_json_pointer(context_document, fragment), context_path, context_document
  end
  occursin(r"^[A-Za-z][A-Za-z0-9+.-]*://", reference_path) &&
    error("Remote JSON Schema references are not allowed during artifact validation.")
  target_path = normpath(joinpath(dirname(context_path), reference_path))
  target_document = load_schema_document(target_path, cache)
  return resolve_json_pointer(target_document, fragment), target_path, target_document
end

function schema_type_matches(value, expected_type)
  expected_type == "null" && return value === nothing
  expected_type == "boolean" && return value isa Bool
  expected_type == "integer" && return value isa Integer && !(value isa Bool)
  expected_type == "number" && return value isa Real && !(value isa Bool) && isfinite(value)
  expected_type == "string" && return value isa AbstractString
  expected_type == "array" && return value isa AbstractVector
  expected_type == "object" && return value isa AbstractDict
  error("Unsupported JSON Schema type: $(expected_type)")
end

function schema_errors(
  value,
  schema,
  context_path,
  context_document,
  cache,
  instance_path;
  seen = Set{Tuple{String, UInt}}(),
)
  schema isa Bool && return schema ? String[] : ["$(instance_path): schema is false"]
  schema isa AbstractDict ||
    return ["$(instance_path): schema node is not an object or boolean"]

  marker = (context_path, objectid(schema))
  marker in seen && return ["$(instance_path): recursive schema reference is unsupported"]
  local_seen = copy(seen)
  push!(local_seen, marker)
  errors = String[]

  if haskey(schema, raw"$ref")
    referenced, target_path, target_document = resolve_schema_reference(
      schema[raw"$ref"],
      context_path,
      context_document,
      cache,
    )
    append!(
      errors,
      schema_errors(
        value,
        referenced,
        target_path,
        target_document,
        cache,
        instance_path;
        seen = local_seen,
      ),
    )
  end

  if haskey(schema, "allOf")
    for child in schema["allOf"]
      append!(
        errors,
        schema_errors(
          value,
          child,
          context_path,
          context_document,
          cache,
          instance_path;
          seen = local_seen,
        ),
      )
    end
  end

  if haskey(schema, "anyOf")
    alternatives = [
      schema_errors(
        value,
        child,
        context_path,
        context_document,
        cache,
        instance_path;
        seen = local_seen,
      )
      for child in schema["anyOf"]
    ]
    any(isempty, alternatives) ||
      push!(errors, "$(instance_path): no anyOf alternative matched")
  end

  if haskey(schema, "oneOf")
    match_count = count(
      isempty,
      [
        schema_errors(
          value,
          child,
          context_path,
          context_document,
          cache,
          instance_path;
          seen = local_seen,
        )
        for child in schema["oneOf"]
      ],
    )
    match_count == 1 ||
      push!(errors, "$(instance_path): expected exactly one oneOf match, found $(match_count)")
  end

  if haskey(schema, "not")
    isempty(
      schema_errors(
        value,
        schema["not"],
        context_path,
        context_document,
        cache,
        instance_path;
        seen = local_seen,
      ),
    ) && push!(errors, "$(instance_path): forbidden not-schema matched")
  end

  if haskey(schema, "if")
    condition_matches = isempty(
      schema_errors(
        value,
        schema["if"],
        context_path,
        context_document,
        cache,
        instance_path;
        seen = local_seen,
      ),
    )
    branch = condition_matches ? get(schema, "then", nothing) : get(schema, "else", nothing)
    branch === nothing || append!(
      errors,
      schema_errors(
        value,
        branch,
        context_path,
        context_document,
        cache,
        instance_path;
        seen = local_seen,
      ),
    )
  end

  if haskey(schema, "const") && !json_equal(value, schema["const"])
    push!(errors, "$(instance_path): value does not match const")
  end
  if haskey(schema, "enum") &&
     !any(candidate -> json_equal(value, candidate), schema["enum"])
    push!(errors, "$(instance_path): value is not in enum")
  end

  type_matches = true
  if haskey(schema, "type")
    declared = schema["type"]
    declared_types = declared isa AbstractVector ? String.(declared) : [String(declared)]
    type_matches = any(expected -> schema_type_matches(value, expected), declared_types)
    type_matches || push!(
      errors,
      "$(instance_path): expected type $(join(declared_types, " or ")), " *
      "found $(typeof(value))",
    )
  end
  type_matches || return errors

  if value isa AbstractString
    haskey(schema, "minLength") && length(value) < Int(schema["minLength"]) &&
      push!(errors, "$(instance_path): string is shorter than minLength")
    haskey(schema, "pattern") &&
      !occursin(Regex(String(schema["pattern"])), value) &&
      push!(errors, "$(instance_path): string does not match pattern")
  elseif value isa Real && !(value isa Bool)
    haskey(schema, "minimum") && value < schema["minimum"] &&
      push!(errors, "$(instance_path): number is below minimum")
    haskey(schema, "maximum") && value > schema["maximum"] &&
      push!(errors, "$(instance_path): number is above maximum")
    haskey(schema, "exclusiveMinimum") && value <= schema["exclusiveMinimum"] &&
      push!(errors, "$(instance_path): number is not above exclusiveMinimum")
    haskey(schema, "exclusiveMaximum") && value >= schema["exclusiveMaximum"] &&
      push!(errors, "$(instance_path): number is not below exclusiveMaximum")
  elseif value isa AbstractVector
    haskey(schema, "minItems") && length(value) < Int(schema["minItems"]) &&
      push!(errors, "$(instance_path): array is shorter than minItems")
    haskey(schema, "maxItems") && length(value) > Int(schema["maxItems"]) &&
      push!(errors, "$(instance_path): array is longer than maxItems")
    if get(schema, "uniqueItems", false)
      for left in eachindex(value), right in (left + 1):length(value)
        json_equal(value[left], value[right]) &&
          push!(errors, "$(instance_path): array items are not unique")
      end
    end
    if haskey(schema, "items")
      for (index, item) in enumerate(value)
        append!(
          errors,
          schema_errors(
            item,
            schema["items"],
            context_path,
            context_document,
            cache,
            "$(instance_path)/$(index - 1)";
            seen = local_seen,
          ),
        )
      end
    end
    if haskey(schema, "contains")
      matching_items = count(item -> isempty(schema_errors(
        item,
        schema["contains"],
        context_path,
        context_document,
        cache,
        instance_path;
        seen = local_seen,
      )), value)
      minimum_matches = Int(get(schema, "minContains", 1))
      maximum_matches = Int(get(schema, "maxContains", typemax(Int)))
      matching_items < minimum_matches && push!(
        errors, "$(instance_path): fewer items match contains than minContains",
      )
      matching_items > maximum_matches && push!(
        errors, "$(instance_path): more items match contains than maxContains",
      )
    end
  elseif value isa AbstractDict
    haskey(schema, "minProperties") && length(value) < Int(schema["minProperties"]) &&
      push!(errors, "$(instance_path): object has fewer than minProperties")
    haskey(schema, "maxProperties") && length(value) > Int(schema["maxProperties"]) &&
      push!(errors, "$(instance_path): object has more than maxProperties")
    required = String.(get(schema, "required", Any[]))
    for key in required
      haskey(value, key) || push!(errors, "$(instance_path): missing required property $(key)")
    end
    properties = get(schema, "properties", Dict{String, Any}())
    if haskey(schema, "propertyNames")
      for key in keys(value)
        append!(
          errors,
          schema_errors(
            String(key),
            schema["propertyNames"],
            context_path,
            context_document,
            cache,
            "$(instance_path)/<property-name>";
            seen = local_seen,
          ),
        )
      end
    end
    for (key, property_schema) in properties
      haskey(value, key) || continue
      append!(
        errors,
        schema_errors(
          value[key],
          property_schema,
          context_path,
          context_document,
          cache,
          "$(instance_path)/$(key)";
          seen = local_seen,
        ),
      )
    end
    if haskey(schema, "additionalProperties")
      additional_schema = schema["additionalProperties"]
      known = Set(String.(keys(properties)))
      for key in keys(value)
        String(key) in known && continue
        if additional_schema === false
          push!(errors, "$(instance_path): additional property $(key) is forbidden")
        elseif additional_schema !== true
          append!(
            errors,
            schema_errors(
              value[key],
              additional_schema,
              context_path,
              context_document,
              cache,
              "$(instance_path)/$(key)";
              seen = local_seen,
            ),
          )
        end
      end
    end
  end
  return errors
end

function validate_registered_schema(artifact, schema_path)
  cache = Dict{String, Any}()
  schema_document = load_schema_document(schema_path, cache)
  errors = schema_errors(
    artifact,
    schema_document,
    schema_path,
    schema_document,
    cache,
    "\$",
  )
  isempty(errors) || error(
    "Artifact does not satisfy its registered schema:\n" *
    join(["- $(issue)" for issue in unique(errors)], "\n"),
  )
  return nothing
end

function registered_artifact_schema_paths(repository_root)
  registry_path = joinpath(
    repository_root,
    "lattice_numerics",
    "library",
    "common",
    "artifacts",
    "artifact-types.toml",
  )
  isfile(registry_path) || error("Artifact registry is missing from the repository root.")
  registry = TOML.parsefile(registry_path)
  return Dict(
    String(entry["type"]) => repository_path(repository_root, String(entry["schema"]))
    for entry in get(registry, "artifacts", Any[])
  )
end

function run_payload_identity(path, label)
  normalized = replace(String(path), '\\' => '/')
  matched = match(
    r"^lattice_numerics/work/([^/]+)/(ed|dmrg)/([^/]+)/(?:inputs/model|outputs)/",
    normalized,
  )
  matched === nothing && error("$(label) is outside a canonical run tree.")
  return (
    namespace = String(matched.captures[1]),
    method = String(matched.captures[2]),
    run_id = String(matched.captures[3]),
  )
end

function read_parent_documents(artifact, repository_root)
  documents = Dict{String, Any}()
  for parent in artifact["parent_artifacts"]
    require_keys(parent, ("artifact_type", "artifact_id", "path", "sha256"), "parent")
    parent_id = String(parent["artifact_id"])
    haskey(documents, parent_id) && error("Duplicate parent artifact ID: $(parent_id)")
    occursin(r"^[0-9a-f]{64}$", String(parent["sha256"])) ||
      error("Invalid parent hash for $(parent_id).")
    parent_path = require_contained_file(repository_root, String(parent["path"]), "Parent artifact")
    parent_bytes = read(parent_path)
    bytes2hex(sha256(parent_bytes)) == String(parent["sha256"]) ||
      error("Parent artifact hash mismatch for $(parent_id).")
    document = JSON3.read(String(parent_bytes), Dict{String, Any})
    get(document, "artifact_id", nothing) == parent_id ||
      error("Parent artifact ID mismatch for $(parent_id).")
    get(document, "artifact_type", nothing) == String(parent["artifact_type"]) ||
      error("Parent artifact type mismatch for $(parent_id).")
    documents[parent_id] = document
  end
  return documents
end

# File digests authenticate JSON bytes; model identities authenticate scientific input.
# A bundled snapshot deliberately has different digests for those two purposes.
function validate_parent_model_identity(artifact, parent_documents)
  identity = String(artifact["model_snapshot_sha256"])
  for (parent_id, document) in parent_documents
    String(get(document, "model_snapshot_sha256", "")) == identity ||
      error("Parent model snapshot identity mismatch for $(parent_id).")
    if String(document["artifact_type"]) == "model-snapshot-v1"
      data = document["data"]
      if haskey(data, "bundle_sha256")
        String(data["bundle_sha256"]) == String(document["model_snapshot_sha256"]) ||
          error("Parent model snapshot identity differs from its bundle SHA-256.")
      end
    end
  end
  return true
end

function validate_direct_parent_schemas(
  artifact, repository_root; allowed_run_ids = nothing,
  parent_documents = read_parent_documents(artifact, repository_root),
)
  registered = registered_artifact_schema_paths(repository_root)
  validate_parent_model_identity(artifact, parent_documents)
  parent_ids = Set{String}()
  for parent in artifact["parent_artifacts"]
    parent_type = String(parent["artifact_type"])
    parent_id = String(parent["artifact_id"])
    parent_id in parent_ids && error("Duplicate parent artifact ID: $(parent_id)")
    push!(parent_ids, parent_id)
    haskey(registered, parent_type) || error(
      "Direct parent artifact type is not registered: $(parent_type)",
    )
    document = parent_documents[parent_id]
    String(get(document, "artifact_type", "")) == parent_type &&
      String(get(document, "artifact_id", "")) == parent_id || error(
        "Direct parent artifact identity mismatch for $(parent_id).",
      )
    identity = run_payload_identity(parent["path"], "Direct parent path")
    String(document["run_id"]) == identity.run_id || error(
      "Direct parent run ID differs from its repository path for $(parent_id).",
    )
    String(document["method"]) == identity.method || error(
      "Direct parent method differs from its repository path for $(parent_id).",
    )
    allowed_run_ids === nothing || identity.run_id in Set(String.(allowed_run_ids)) ||
      error("Direct parent $(parent_id) belongs to an undeclared run.")
    validate_registered_schema(document, registered[parent_type])
    if parent_type == "modular-data-series-v1"
      validate_modular_data_series_artifact(document, repository_root)
    else
      validate_artifact_semantics(document; repository_root = repository_root)
    end
  end
  return true
end

function validate_modular_data_series_artifact(
  artifact, repository_root;
  parent_documents = read_parent_documents(artifact, repository_root),
)
  String(get(artifact, "artifact_type", "")) == "modular-data-series-v1" ||
    error("Modular-data-series validation requires modular-data-series-v1.")
  registered = registered_artifact_schema_paths(repository_root)
  haskey(registered, "modular-data-series-v1") || error(
    "The modular-data-series-v1 schema is not registered.",
  )
  validate_registered_schema(
    artifact, registered["modular-data-series-v1"],
  )
  validate_artifact_semantics(artifact; repository_root = repository_root)
  validate_direct_parent_schemas(artifact, repository_root; parent_documents = parent_documents)

  parent_bindings = Any[]
  for parent in artifact["parent_artifacts"]
    relative_path = String(parent["path"])
    digest = String(parent["sha256"])
    push!(parent_bindings, Dict{String, Any}(
      "artifact" => parent_documents[String(parent["artifact_id"])],
      "path" => relative_path,
      "sha256" => digest,
    ))
  end
  LatticeNumericsHarness.validate_modular_data_series_closure(
    artifact, parent_bindings,
  )
  return true
end

function validate_numerical_summary_artifact(
  artifact, repository_root; parent_documents = nothing,
)
  String(get(artifact, "artifact_type", "")) == "numerical-validation-summary-v1" ||
    error("Numerical-summary validation requires numerical-validation-summary-v1.")
  registered = registered_artifact_schema_paths(repository_root)
  haskey(registered, "numerical-validation-summary-v1") || error(
    "The numerical-validation-summary-v1 schema is not registered.",
  )
  validate_registered_schema(
    artifact, registered["numerical-validation-summary-v1"],
  )
  validate_artifact_semantics(artifact)
  payload_roles = Set{String}()
  for payload in artifact["payloads"]
    role = String(payload["role"])
    role in payload_roles && error("Duplicate payload role: $(role)")
    push!(payload_roles, role)
    payload_path = require_contained_file(
      repository_root, String(payload["path"]), "Numerical-summary payload",
    )
    file_sha256(payload_path) == String(payload["sha256"]) || error(
      "Numerical-summary payload hash mismatch for role $(role).",
    )
  end
  LatticeNumericsHarness.validate_numerical_summary_closure(
    artifact; repository_root = repository_root, parent_documents = parent_documents,
  )
  return true
end

function approximately_equal(left, right; atol = 1.0e-10, rtol = 1.0e-10)
  return isapprox(Float64(left), Float64(right); atol = atol, rtol = rtol)
end

function integer_matrix2(matrix)
  length(matrix) == 2 && all(row -> length(row) == 2, matrix) ||
    error("Expected a two-by-two integer matrix.")
  return [Int(matrix[row][column]) for row in 1:2, column in 1:2]
end

function determinant2(matrix)
  parsed = integer_matrix2(matrix)
  return parsed[1, 1] * parsed[2, 2] - parsed[1, 2] * parsed[2, 1]
end

function require_unique_ids(records, field, context)
  ids = String[String(record[field]) for record in records]
  length(ids) == length(unique(ids)) || error("$(context) repeats $(field).")
  return ids
end

function validate_status_count_record(record, records, statuses, context)
  for status in statuses
    count(item -> String(item["status"]) == status, records) == Int(record[status]) ||
      error("$(context) count mismatch for $(status).")
  end
  Int(record["total"]) == length(records) || error("$(context) total count mismatch.")
  return true
end

function tar_header_text(header, range)
  bytes = header[range]
  terminator = findfirst(iszero, bytes)
  selected = terminator === nothing ? bytes : bytes[1:(terminator - 1)]
  return String(selected)
end

function tar_octal_value(header, range, label)
  text = strip(replace(String(header[range]), '\0' => ""))
  isempty(text) && return 0
  occursin(r"^[0-7]+$", text) || error("Diagnostic export has an invalid tar $(label) field.")
  return parse(Int, text; base = 8)
end

function validate_deterministic_tar(path)
  bytes = read(path)
  length(bytes) >= 1024 && mod(length(bytes), 512) == 0 ||
    error("Diagnostic export is not a complete block-aligned tar archive.")
  entries = Any[]
  seen_paths = Set{String}()
  offset = 1
  found_terminator = false
  while offset + 511 <= length(bytes)
    header = bytes[offset:(offset + 511)]
    if all(iszero, header)
      length(bytes) - offset + 1 >= 1024 ||
        error("Diagnostic export lacks the two terminating tar blocks.")
      all(iszero, bytes[offset:end]) ||
        error("Diagnostic export contains bytes after its tar terminator.")
      found_terminator = true
      break
    end

    checksum_header = copy(header)
    checksum_header[149:156] .= UInt8(' ')
    tar_octal_value(header, 149:156, "checksum") == sum(Int(byte) for byte in checksum_header) ||
      error("Diagnostic export tar header checksum mismatch.")
    startswith(tar_header_text(header, 258:263), "ustar") ||
      error("Diagnostic export is not a ustar archive.")
    tar_octal_value(header, 101:108, "mode") == 0o644 ||
      error("Diagnostic export tar entry mode is not normalized to 0644.")
    tar_octal_value(header, 109:116, "uid") == 0 ||
      error("Diagnostic export tar uid is not normalized to zero.")
    tar_octal_value(header, 117:124, "gid") == 0 ||
      error("Diagnostic export tar gid is not normalized to zero.")
    tar_octal_value(header, 137:148, "mtime") == 0 ||
      error("Diagnostic export tar timestamp is not normalized to zero.")
    header[157] == UInt8('0') || error("Diagnostic export tar contains a non-file entry.")
    all(iszero, header[266:329]) ||
      error("Diagnostic export tar contains owner or group names.")

    name = tar_header_text(header, 1:100)
    prefix = tar_header_text(header, 346:500)
    entry_path = isempty(prefix) ? name : "$(prefix)/$(name)"
    isempty(entry_path) && error("Diagnostic export tar contains an empty path.")
    startswith(entry_path, '/') && error("Diagnostic export tar contains an absolute path.")
    any(part -> part in ("", ".", ".."), split(entry_path, '/')) &&
      error("Diagnostic export tar contains path traversal.")
    entry_path in seen_paths && error("Diagnostic export tar repeats an entry path.")
    push!(seen_paths, entry_path)

    size = tar_octal_value(header, 125:136, "size")
    data_start = offset + 512
    data_end = data_start + size - 1
    size == 0 || data_end <= length(bytes) ||
      error("Diagnostic export tar entry extends beyond the archive.")
    contents = size == 0 ? UInt8[] : bytes[data_start:data_end]
    padded_end = data_start + cld(size, 512) * 512 - 1
    padded_end <= length(bytes) || error("Diagnostic export tar padding is truncated.")
    if size > 0 && padded_end > data_end
      all(iszero, bytes[(data_end + 1):padded_end]) ||
        error("Diagnostic export tar padding is not zero-normalized.")
    end
    push!(entries, (path = entry_path, contents = contents))
    offset = padded_end + 1
  end
  found_terminator || error("Diagnostic export tar terminator is missing.")
  return entries
end

function require_contained_nonlink_file(repository_root, relative_path, role)
  candidate = repository_path(repository_root, relative_path)
  current = repository_root
  for component in split(relative_path, '/')
    current = joinpath(current, component)
    islink(current) && error("$(role) traverses a symbolic link: $(relative_path)")
  end
  return require_contained_file(repository_root, relative_path, role)
end

function validate_model_snapshot_bundle!(
  artifact;
  repository_root = nothing,
)
  data = artifact["data"]
  has_files = haskey(data, "snapshot_files")
  has_bundle_hash = haskey(data, "bundle_sha256")
  has_files == has_bundle_hash ||
    error("Model snapshot bundle fields must be present together.")
  has_files || return true

  snapshot_files = data["snapshot_files"]
  bundle_hash = ModelSource.canonical_bundle_sha256(snapshot_files)
  bundle_hash == String(data["bundle_sha256"]) ||
    error("Model snapshot bundle SHA-256 does not replay from its file list.")
  bundle_hash == String(artifact["model_snapshot_sha256"]) ||
    error("Model snapshot identity differs from the bundle SHA-256.")

  primary_files = [
    entry for entry in snapshot_files if String(entry["bundle_path"]) == "model.md"
  ]
  length(primary_files) == 1 ||
    error("A model snapshot bundle requires exactly one model.md entry.")
  String(only(primary_files)["sha256"]) == String(data["normalized_sha256"]) ||
    error("Normalized model SHA-256 differs from the model.md bundle entry.")

  snapshot_path = String(data["snapshot_path"])
  snapshot_root = replace(dirname(snapshot_path), '\\' => '/')
  expected_primary_path = snapshot_root * "/model.md"
  snapshot_path == expected_primary_path ||
    error("Bundled model snapshot_path must name inputs/model/model.md.")

  root = repository_root === nothing ? find_repository_root() : repository_root
  verified_files = Dict{String, String}()
  for entry in snapshot_files
    bundle_path = String(entry["bundle_path"])
    file_path = snapshot_root * "/" * bundle_path
    snapshot_file = require_contained_nonlink_file(
      root,
      file_path,
      "Model snapshot bundle file",
    )
    file_sha256(snapshot_file) == String(entry["sha256"]) ||
      error("Model snapshot bundle file hash mismatch: $(bundle_path)")
    verified_files[bundle_path] = snapshot_file
  end

  expected_bundle_paths = sort!(vcat(
    ["model.md"],
    ModelSource.discover_contract_dependencies(read(verified_files["model.md"])),
  ))
  actual_bundle_paths = sort!([
    String(entry["bundle_path"]) for entry in snapshot_files
  ])
  actual_bundle_paths == expected_bundle_paths ||
    error("Model snapshot bundle does not exactly match model.md contract dependencies.")
  if String(data["validation_status"]) == "PASS"
    contract_issues = ModelSource.model_source_contract_issues(
      read(verified_files["model.md"]),
      actual_bundle_paths,
    )
    isempty(contract_issues) || error(
      "PASS model snapshot violates MODEL_SPEC.md: " *
      join(contract_issues, "; "),
    )
  end
  return true
end

function validate_export_archive_closure(artifact, repository_root)
  data = artifact["data"]
  archive = data["archive"]
  String(archive["media_type"]) == "application/x-tar" ||
    error("Diagnostic exporter validation supports only deterministic ustar archives.")
  archive_path = require_contained_nonlink_file(
    repository_root, String(archive["path"]), "Diagnostic export archive",
  )
  filesize(archive_path) == Int(archive["byte_count"]) ||
    error("Diagnostic export archive byte count mismatch.")
  archive_hash = file_sha256(archive_path)
  archive_hash == String(archive["sha256"]) ||
    error("Diagnostic export archive hash mismatch.")

  entries = validate_deterministic_tar(archive_path)
  entry_paths = String[entry.path for entry in entries]
  entry_paths == String.(archive["entry_paths"]) ||
    error("Diagnostic export archive members differ from the manifest.")
  entry_paths == sort(entry_paths) || error("Diagnostic export archive members are not sorted.")
  length(entry_paths) == Int(archive["entry_count"]) ||
    error("Diagnostic export archive entry count mismatch.")
  entry_by_path = Dict(entry.path => entry.contents for entry in entries)

  files = data["files"]
  file_entry_paths = String[String(file["archive_entry_path"]) for file in files]
  length(file_entry_paths) == length(unique(file_entry_paths)) ||
    error("Diagnostic export manifest repeats an archive entry path.")
  source_paths = String[String(file["source_path"]) for file in files]
  length(source_paths) == length(unique(source_paths)) ||
    error("Diagnostic export manifest repeats a repository source path.")
  Set(source_paths) == Set(String.(data["allowlist"]["allowed_source_paths"])) ||
    error("Diagnostic export files differ from the exact source-path allowlist.")
  portable = data["portable_manifest"]
  portable_entry_path = String(portable["archive_entry_path"])
  Set(entry_paths) == union(Set(file_entry_paths), Set([portable_entry_path])) ||
    error("Diagnostic export archive contains an undeclared member.")

  for file in files
    entry_path = String(file["archive_entry_path"])
    haskey(entry_by_path, entry_path) || error("Diagnostic export archive omits $(entry_path).")
    contents = entry_by_path[entry_path]
    length(contents) == Int(file["byte_count"]) ||
      error("Diagnostic export member byte count mismatch for $(entry_path).")
    bytes2hex(sha256(contents)) == String(file["sha256"]) ||
      error("Diagnostic export member hash mismatch for $(entry_path).")
    source_path = require_contained_nonlink_file(
      repository_root, String(file["source_path"]), "Diagnostic export source",
    )
    filesize(source_path) == Int(file["byte_count"]) ||
      error("Diagnostic export source byte count changed for $(entry_path).")
    file_sha256(source_path) == String(file["sha256"]) ||
      error("Diagnostic export source hash changed for $(entry_path).")
  end

  portable_path = require_contained_nonlink_file(
    repository_root, String(portable["payload_path"]), "Portable export manifest",
  )
  portable_bytes = read(portable_path)
  length(portable_bytes) == Int(portable["byte_count"]) ||
    error("Portable export manifest byte count mismatch.")
  portable_hash = bytes2hex(sha256(portable_bytes))
  portable_hash == String(portable["sha256"]) ||
    error("Portable export manifest hash mismatch.")
  haskey(entry_by_path, portable_entry_path) &&
    entry_by_path[portable_entry_path] == portable_bytes ||
    error("Archived portable manifest differs from its payload.")
  portable_document = JSON3.read(String(portable_bytes), Dict{String, Any})
  String(portable_document["schema_version"]) == "portable-diagnostic-export-manifest-v1" ||
    error("Portable export manifest has an unsupported schema version.")
  String(portable_document["source_report_id"]) == String(data["source_report"]["artifact_id"]) ||
    error("Portable export manifest binds a different source report.")
  String(portable_document["exporter_source_sha256"]) == String(data["exporter"]["source_sha256"]) ||
    error("Portable export manifest binds a different exporter.")
  portable_document["files"] == files ||
    error("Portable export manifest file inventory differs from the artifact manifest.")

  source_report_files = filter(
    file -> String(file["scientific_role"]) == "SOURCE_REPORT", files,
  )
  length(source_report_files) == 1 ||
    error("Diagnostic export must contain exactly one source report.")
  source_report_file = only(source_report_files)
  source_report = data["source_report"]
  String(source_report_file["source_path"]) == String(source_report["path"]) ||
    error("Exported source-report path differs from its artifact reference.")
  String(source_report_file["sha256"]) == String(source_report["sha256"]) ||
    error("Exported source-report hash differs from its artifact reference.")
  parent_matches = filter(artifact["parent_artifacts"]) do parent
    all(
      String(parent[field]) == String(source_report[field])
      for field in ("artifact_type", "artifact_id", "path", "sha256")
    )
  end
  length(parent_matches) == 1 ||
    error("Diagnostic export source report must be bound exactly once as a direct parent.")

  exporter_hash = String(data["exporter"]["source_sha256"])
  exporter_paths = [
    joinpath(
      repository_root, "lattice_numerics", "harness", "src", "diagnostics", "Exporter.jl",
    ),
    joinpath(repository_root, "lattice_numerics", "tools", "export_diagnostics.jl"),
  ]
  exporter_hash in Set(file_sha256(path) for path in exporter_paths if isfile(path)) ||
    error("Diagnostic export binds stale exporter implementation bytes.")
  String(artifact["implementation"]["source_sha256"]) == exporter_hash ||
    error("Diagnostic export envelope and data bind different exporter bytes.")

  policy = data["allowlist"]
  policy_path = joinpath(
    repository_root, "lattice_numerics", "library", "common", "conventions",
    "numerical-policies.toml",
  )
  file_sha256(policy_path) == String(policy["policy_source_sha256"]) ||
    error("Diagnostic export binds a stale allowlist policy source.")
  policy_registry = TOML.parsefile(policy_path)["policies"][String(policy["policy_id"])]
  String(policy_registry["policy_version"]) == String(policy["policy_version"]) ||
    error("Diagnostic export binds the wrong allowlist policy version.")

  receipt = data["determinism_receipt"]
  for (field, expected) in (
    ("exporter_source_sha256", exporter_hash),
    ("source_report_sha256", String(source_report["sha256"])),
    ("portable_manifest_sha256", portable_hash),
    ("first_archive_sha256", archive_hash),
    ("replayed_archive_sha256", archive_hash),
  )
    String(receipt[field]) == expected ||
      error("Diagnostic export determinism receipt mismatch for $(field).")
  end
  payload_matches = filter(
    payload -> String(payload["role"]) == "portable_manifest" &&
      String(payload["path"]) == String(portable["payload_path"]) &&
      String(payload["sha256"]) == portable_hash,
    artifact["payloads"],
  )
  length(payload_matches) == 1 ||
    error("Diagnostic export must bind its portable manifest as one payload.")
  return true
end

function complex_matrix_dimension(record, context)
  real_rows = record["real"]
  imaginary_rows = record["imag"]
  length(real_rows) == length(imaginary_rows) ||
    error("$(context) real and imaginary row counts differ.")
  row_count = length(real_rows)
  for index in eachindex(real_rows)
    length(real_rows[index]) == length(imaginary_rows[index]) ||
      error("$(context) real and imaginary column counts differ.")
    length(real_rows[index]) == row_count || error("$(context) matrix must be square.")
  end
  return row_count
end

function validate_ed_size_campaign_v2(data)
  entries = data["entries"]
  size_ids = require_unique_ids(entries, "size_id", "V2 ED campaign")
  size_ids == sort(size_ids) || error("V2 ED campaign entries are not deterministically ordered.")
  for entry in entries
    Int(entry["estimated_largest_sector_dimension"]) <= Int(entry["full_hilbert_dimension"]) ||
      error("Estimated sector dimension exceeds the full Hilbert dimension.")
    String(entry["implementation_source_sha256"]) == String(data["implementation_source_sha256"]) ||
      error("Campaign entry uses a different implementation source hash.")
    String(entry["implementation_family_id"]) == String(data["implementation_family_id"]) ||
      error("Campaign entry uses a different implementation family.")
  end
  roles = ("smoke", "spectrum", "modular", "competing_order", "twist", "tee")
  for role in roles
    declared = String.(data["$(role)_size_set"])
    expected = sort!(String[
      entry["size_id"] for entry in entries if role in String.(entry["roles"])
    ])
    sort(declared) == expected || error("Campaign $(role) size set differs from entry roles.")
    receipt = data["selector_receipts"][role]
    String(receipt["scientific_role"]) == role ||
      error("Campaign $(role) selector receipt has the wrong role.")
    sort(String.(receipt["candidate_size_ids"])) == sort(size_ids) ||
      error("Campaign $(role) selector receipt has an incomplete candidate set.")
    sort(String.(receipt["selected_size_ids"])) == expected ||
      error("Campaign $(role) selector receipt differs from the selected size set.")
    rejected = Set(String(item["size_id"]) for item in receipt["rejected_sizes"])
    rejected == setdiff(Set(size_ids), Set(expected)) ||
      error("Campaign $(role) selector receipt has an incorrect rejection set.")
    isempty(expected) || String(receipt["resolution_status"]) == "SELECTED" ||
      error("A nonempty campaign role selection is not marked SELECTED.")
  end
  return true
end

function validate_boundary_twist_flow_v2(data)
  initial = data["initial_path"]
  refined = data["refined_path"]
  receipt = data["convergence_receipt"]
  Int(receipt["initial_point_count"]) == length(initial) ||
    error("Twist convergence receipt has the wrong initial point count.")
  Int(receipt["refined_point_count"]) == length(refined) ||
    error("Twist convergence receipt has the wrong refined point count.")
  refined_ids = require_unique_ids(refined, "point_id", "Refined twist path")
  initial_ids = Set(require_unique_ids(initial, "point_id", "Initial twist path"))
  issubset(initial_ids, Set(refined_ids)) ||
    error("Refined twist path does not retain every initial point.")
  steps = data["transport_steps"]
  length(steps) == length(refined) - 1 ||
    error("Twist transport-step count does not span the refined path.")
  for (index, step) in enumerate(steps)
    String(step["from_point_id"]) == refined_ids[index] ||
      error("Twist transport step starts at the wrong refined point.")
    String(step["to_point_id"]) == refined_ids[index + 1] ||
      error("Twist transport step ends at the wrong refined point.")
    length(step["overlap_singular_values"]) == Int(data["tracked_subspace_dimension"]) ||
      error("Twist singular-value count differs from the tracked subspace dimension.")
    length(step["principal_angles"]) == Int(data["tracked_subspace_dimension"]) ||
      error("Twist principal-angle count differs from the tracked subspace dimension.")
  end
  gaps = data["multiplet_isolation_gap_along_refined_path"]
  Set(String(sample["point_id"]) for sample in gaps) == Set(refined_ids) ||
    error("Twist gap samples do not cover the refined path.")
  expected_gap = minimum(Float64(sample["lower_bound"]) for sample in gaps)
  data["minimum_gap"] === nothing || approximately_equal(data["minimum_gap"], expected_gap) ||
    error("Twist minimum gap does not equal the conservative path minimum.")
  expected_leakage = maximum(Float64(step["subspace_leakage"]) for step in steps)
  data["maximum_subspace_leakage"] === nothing ||
    approximately_equal(data["maximum_subspace_leakage"], expected_leakage) ||
    error("Twist maximum leakage does not replay from transport steps.")
  length(data["spectral_permutation"]) == Int(data["tracked_subspace_dimension"]) ||
    error("Twist spectral permutation has the wrong dimension.")
  String(receipt["status"]) == "CONVERGED" &&
    !(receipt["scientific_thresholds_satisfied"] && receipt["transport_replay_passed"]) &&
    error("A converged twist receipt must satisfy scientific and replay thresholds.")
  return true
end

function validate_mes_basis_v2(artifact, data)
  payload = data["restart_payload"]
  summary = data["restart_summary"]
  Int(payload["record_count"]) == Int(summary["restart_count"]) ||
    error("MES restart payload and summary counts differ.")
  payload_matches = filter(
    item -> String(item["path"]) == String(payload["path"]) &&
      String(item["sha256"]) == String(payload["sha256"]),
    artifact["payloads"],
  )
  length(payload_matches) == 1 ||
    error("MES restart payload must be bound exactly once by the artifact envelope.")
  clustering = data["clustering_receipt"]
  String(clustering["restart_payload_sha256"]) == String(payload["sha256"]) ||
    error("MES clustering receipt binds a different restart payload.")
  clusters = data["minima_clusters"]
  cluster_ids = require_unique_ids(clusters, "cluster_id", "MES minima clusters")
  Int(clustering["cluster_count"]) == length(clusters) ||
    error("MES cluster count differs from emitted clusters.")
  for cluster in clusters
    String(cluster["representative_restart_id"]) in String.(cluster["member_restart_ids"]) ||
      error("MES cluster representative is not a cluster member.")
    length(cluster["phase_fixed_coefficients"]["real"]) == Int(data["dimension"]) ||
      error("MES cluster coefficient dimension differs from the ground space.")
  end
  enumeration = data["branch_enumeration_receipt"]
  Int(enumeration["required_basis_rank"]) == Int(data["dimension"]) ||
    error("MES enumeration rank differs from the ground-space dimension.")
  Set(String.(enumeration["candidate_cluster_ids"])) == Set(cluster_ids) ||
    error("MES enumeration candidate clusters differ from emitted clusters.")
  branches = data["basis_branches"]
  branch_ids = require_unique_ids(branches, "branch_id", "MES basis branches")
  valid_ids = Set(String(branch["branch_id"]) for branch in branches if
    String(branch["validity_status"]) == "VALID")
  Set(String.(enumeration["valid_branch_ids"])) == valid_ids ||
    error("MES enumeration valid branch IDs differ from emitted valid branches.")
  for branch in branches
    length(branch["ordered_cluster_ids"]) == Int(data["dimension"]) ||
      error("MES branch does not contain a complete basis.")
    length(branch["representative_restart_ids"]) == Int(data["dimension"]) ||
      error("MES branch restart list does not contain a complete basis.")
    complex_matrix_dimension(branch["coefficient_matrix"], "MES coefficient") ==
      Int(data["dimension"]) || error("MES coefficient matrix has the wrong dimension.")
  end
  Bool(enumeration["enumeration_complete"]) && String(enumeration["status"]) != "COMPLETE" &&
    error("Complete MES enumeration is not marked COMPLETE.")
  isempty(branch_ids) && String(summary["summary_status"]) == "COMPLETE" &&
    error("A complete MES summary cannot omit every basis branch.")
  return true
end

function validate_modular_s_v2(data)
  records = data["matrix_records"]
  roles = ("raw_overlap", "blind_convention_aligned", "lowdin_conditioned", "polar_unitary")
  dimensions = Int[]
  for role in roles
    record = records[role]
    String(record["role"]) == role || error("Modular matrix record has the wrong role.")
    push!(dimensions, complex_matrix_dimension(record["matrix"], "Modular $(role)"))
    length(record["singular_values"]) == dimensions[end] ||
      error("Modular $(role) singular-value count has the wrong dimension.")
  end
  length(unique(dimensions)) == 1 || error("Modular matrix roles have different dimensions.")
  dimension = only(unique(dimensions))
  alignment = data["blind_alignment_receipt"]
  sort(Int.(alignment["row_permutation"])) == collect(0:(dimension - 1)) ||
    error("Blind Modular row permutation is not complete.")
  sort(Int.(alignment["column_permutation"])) == collect(0:(dimension - 1)) ||
    error("Blind Modular column permutation is not complete.")
  length(alignment["row_phases"]["real"]) == dimension ||
    error("Blind Modular row phases have the wrong dimension.")
  length(alignment["column_phases"]["real"]) == dimension ||
    error("Blind Modular column phases have the wrong dimension.")
  quality_roles = String[String(item["matrix_role"]) for item in data["quality_evaluations"]]
  Set(quality_roles) == Set(roles) ||
    error("Modular quality evaluations do not cover every matrix role.")
  length(quality_roles) == length(unique(quality_roles)) ||
    error("Modular quality evaluations repeat a matrix role.")
  for evaluation in data["quality_evaluations"]
    semantics = String(evaluation["raw_or_aligned_semantics"])
    role = String(evaluation["matrix_role"])
    role == "raw_overlap" && semantics != "RAW" &&
      error("Raw-overlap quality must use RAW semantics.")
    role == "blind_convention_aligned" && semantics != "BLIND_ALIGNED" &&
      error("Blind-aligned quality must use BLIND_ALIGNED semantics.")
    role in ("lowdin_conditioned", "polar_unitary") && semantics != "CONDITIONED" &&
      error("Conditioned Modular matrices must use CONDITIONED semantics.")
  end
  enumeration = data["verlinde_enumeration_receipt"]
  branches = data["verlinde_branches"]
  branch_ids = require_unique_ids(branches, "branch_id", "Verlinde branches")
  safe_vacua = Set(Int.(enumeration["denominator_safe_vacuum_indices"]))
  Set(Int(branch["vacuum_index"]) for branch in branches) == safe_vacua ||
    error("Verlinde branches do not cover every denominator-safe vacuum.")
  surviving = Set(String(branch["branch_id"]) for branch in branches if
    String(branch["branch_status"]) == "SURVIVES")
  Set(String.(enumeration["surviving_branch_ids"])) == surviving ||
    error("Verlinde surviving branch IDs differ from emitted branches.")
  for branch in branches
    String(branch["evaluated_matrix_role"]) == String(enumeration["evaluated_matrix_role"]) ||
      error("Verlinde branch evaluates a different matrix role.")
    length(branch["rounded_fusion_table"]) == dimension ||
      error("Verlinde fusion tensor has the wrong rank dimension.")
  end
  Bool(enumeration["enumeration_complete"]) && String(enumeration["status"]) != "COMPLETE" &&
    error("Complete Verlinde enumeration is not marked COMPLETE.")
  isempty(branch_ids) && !isempty(safe_vacua) &&
    error("Safe Verlinde vacua exist without emitted branches.")
  return true
end

function validate_benchmark_eligibility_receipt(data)
  required = Set(String.(data["required_roles"]))
  role_status = data["role_status"]
  roles = Set(require_unique_ids(role_status, "role", "Benchmark eligibility roles"))
  required == roles || error("Benchmark eligibility role status differs from required roles.")
  all_passed = all(item -> String(item["status"]) == "PASS", role_status)
  Bool(data["all_required_roles_passed"]) == all_passed ||
    error("Benchmark eligibility role-pass summary is incorrect.")
  all_sealed = all(item -> String(item["seal_status"]) == "SEALED", data["bound_artifacts"])
  Bool(data["all_bound_artifacts_sealed"]) == all_sealed ||
    error("Benchmark eligibility seal summary is incorrect.")
  status = String(data["eligibility_status"])
  expected = all_passed && all_sealed ? "ELIGIBLE" :
    any(item -> String(item["status"]) == "UNRESOLVED", role_status) ||
      any(item -> String(item["seal_status"]) == "SEAL_UNRESOLVED", data["bound_artifacts"]) ?
      "UNRESOLVED" : "INELIGIBLE"
  status == expected || error("Benchmark eligibility status does not replay from roles and seals.")
  status == "ELIGIBLE" && !isempty(data["blocking_checks"]) &&
    error("An eligible benchmark receipt cannot contain blocking checks.")
  return true
end

function validate_artifact_semantics(artifact; repository_root = nothing)
  diagnostic_validate_artifact_semantics(artifact)
  artifact_type = String(artifact["artifact_type"])
  data = artifact["data"]

  if artifact_type == "model-snapshot-v1"
    validate_model_snapshot_bundle!(artifact; repository_root = repository_root)
  elseif artifact_type == "modular-data-series-v1"
    LatticeNumericsHarness.validate_modular_data_series_semantics(artifact)
  elseif artifact_type == "observable-diagnostic-v2"
    for criterion in data["criteria"]
      LatticeNumericsHarness.validate_v2_criterion!(
        criterion;
        parent_artifacts = artifact["parent_artifacts"],
        repository_root = repository_root === nothing ? find_repository_root() : repository_root,
        model_snapshot_sha256 = artifact["model_snapshot_sha256"],
      )
    end
    recorded_counts = data["criterion_counts"]
    statuses = LatticeNumericsHarness.HarnessTypes.CRITERION_STATUSES
    for status in statuses
      count(criterion -> String(criterion["status"]) == status, data["criteria"]) ==
        Int(recorded_counts[status]) || error("V2 diagnostic count mismatch for $(status).")
    end
    Int(recorded_counts["total"]) == length(data["criteria"]) ||
      error("V2 diagnostic total count mismatch.")
    Bool(data["coverage"]["complete"]) ||
      error("A completed v2 observable diagnostic must have complete suite coverage.")
  elseif artifact_type == "claim-ledger-v2"
    parents = Dict(String(parent["artifact_id"]) => parent for parent in artifact["parent_artifacts"])
    for claim in data["claims"]
      snapshot_keys = Set{Tuple{String, String, String}}()
      String(claim["scope_selector"]) in LatticeNumericsHarness.HarnessTypes.SCOPE_SELECTORS ||
        error("V2 claim has an invalid scope selector.")
      String(claim["quantifier"]) in LatticeNumericsHarness.HarnessTypes.QUANTIFIERS ||
        error("V2 claim has an invalid quantifier.")
      receipt = claim["scope_selection_receipt"]
      String(receipt["claim_id"]) == String(claim["claim_id"]) ||
        error("V2 scope receipt binds a different claim.")
      String(receipt["scope_selector"]) == String(claim["scope_selector"]) ||
        error("V2 scope receipt uses a different selector.")
      String(receipt["quantifier"]) == String(claim["quantifier"]) ||
        error("V2 scope receipt uses a different quantifier.")
      receipt["criterion_status_snapshot"] == claim["criterion_status_snapshot"] ||
        error("V2 scope receipt has a different criterion snapshot.")
      Bool(receipt["quantifier_result"]["satisfied"]) ==
        (String(claim["status"]) == "ESTABLISHED") ||
        error("V2 claim status does not replay from its quantifier.")
      selected_scope_ids = Set(String.(receipt["selected_scope_ids"]))
      eligible_scope_ids = Set(
        String(candidate["scope"]["scope_id"])
        for candidate in receipt["candidate_scopes"] if candidate["eligible"] === true
      )
      selected_scope_ids == eligible_scope_ids ||
        error("V2 scope receipt selection differs from eligible candidates.")
      for snapshot in claim["criterion_status_snapshot"]
        scope = snapshot["scope"]
        key = (
          String(snapshot["criterion_instance_id"]),
          String(snapshot["observable_diagnostic_artifact_id"]),
          String(scope["scope_id"]),
        )
        key in snapshot_keys && error("V2 claim ledger repeats a criterion/diagnostic/scope snapshot.")
        push!(snapshot_keys, key)
        diagnostic_id = String(snapshot["observable_diagnostic_artifact_id"])
        haskey(parents, diagnostic_id) ||
          error("V2 claim snapshot diagnostic is not a direct parent.")
        parent = parents[diagnostic_id]
        for (snapshot_field, parent_field) in (
          ("observable_diagnostic_artifact_type", "artifact_type"),
          ("observable_diagnostic_artifact_id", "artifact_id"),
          ("observable_diagnostic_path", "path"),
          ("observable_diagnostic_sha256", "sha256"),
        )
          String(snapshot[snapshot_field]) == String(parent[parent_field]) ||
            error("V2 claim snapshot differs from its parent at $(snapshot_field).")
        end
      end
    end
    validate_status_count_record(
      data["claim_counts"], data["claims"],
      LatticeNumericsHarness.HarnessTypes.CLAIM_STATUSES, "V2 claim ledger",
    )
  elseif artifact_type == "comprehensive-topology-report-v2"
    all(reference -> String(reference["evaluation_phase"]) == "BLIND", data["observable_diagnostics"]) ||
      error("V2 report blind diagnostics contain a post-seal artifact.")
    all(reference -> String(reference["evaluation_phase"]) == "POST_SEAL_BENCHMARK", data["post_seal_benchmark_appendices"]) ||
      error("V2 report benchmark appendix contains a blind artifact.")
  elseif artifact_type == "report-rendering-receipt-v2"
    budget = data["rendering_budget"]
    Int(data["output_markdown_bytes"]) <= Int(budget["maximum_markdown_bytes"]) ||
      !isempty(data["budget_exceptions"]) ||
      error("V2 rendering receipt exceeds its Markdown budget without an exception.")
    Bool(data["deterministic_ordering"]["passed"]) ||
      error("V2 rendering receipt records nondeterministic ordering.")
    Bool(data["objective_language_lint"]["passed"]) ||
      error("V2 rendering receipt records failed objective-language lint.")
  elseif artifact_type == "diagnostic-export-manifest-v1"
    archive = data["archive"]
    portable = data["portable_manifest"]
    files = data["files"]
    determinism = data["determinism_receipt"]
    String(determinism["first_archive_sha256"]) == String(determinism["replayed_archive_sha256"]) ||
      error("Diagnostic export replay hash differs.")
    Bool(determinism["byte_identical"]) || error("Diagnostic export is not byte-identical.")
    String(archive["sha256"]) == String(determinism["first_archive_sha256"]) ||
      error("Diagnostic export archive hash differs from its determinism receipt.")
    String(portable["sha256"]) == String(determinism["portable_manifest_sha256"]) ||
      error("Portable export manifest hash differs from its determinism receipt.")
    String(data["source_report"]["sha256"]) == String(determinism["source_report_sha256"]) ||
      error("Diagnostic export source-report hash differs from its determinism receipt.")
    String(data["exporter"]["source_sha256"]) == String(determinism["exporter_source_sha256"]) ||
      error("Diagnostic export implementation differs from its determinism receipt.")
    declared_entries = String.(archive["entry_paths"])
    declared_entries == sort(declared_entries) ||
      error("Diagnostic export entry paths are not deterministically ordered.")
    length(declared_entries) == Int(archive["entry_count"]) ||
      error("Diagnostic export entry count differs from its path inventory.")
    file_entries = String[String(file["archive_entry_path"]) for file in files]
    Set(declared_entries) == union(Set(file_entries), Set([String(portable["archive_entry_path"])])) ||
      error("Diagnostic export entry inventory differs from its files and portable manifest.")
    source_paths = String[String(file["source_path"]) for file in files]
    Set(source_paths) == Set(String.(data["allowlist"]["allowed_source_paths"])) ||
      error("Diagnostic export file inventory differs from its allowlist.")
    count(file -> String(file["scientific_role"]) == "SOURCE_REPORT", files) == 1 ||
      error("Diagnostic export must contain exactly one source report.")
  elseif artifact_type == "ed-size-campaign-v2"
    validate_ed_size_campaign_v2(data)
  elseif artifact_type == "boundary-twist-flow-v2"
    validate_boundary_twist_flow_v2(data)
  elseif artifact_type == "mes-basis-v2"
    validate_mes_basis_v2(artifact, data)
  elseif artifact_type == "modular-s-v2"
    validate_modular_s_v2(data)
  elseif artifact_type == "benchmark-eligibility-receipt-v1"
    validate_benchmark_eligibility_receipt(data)
  elseif artifact_type == "low-energy-spectrum-v1"
    energy_count = length(data["energies"])
    length(data["residuals"]) == energy_count ||
      error("Spectrum energies and residuals must have equal length.")
    length(data["state_mappings"]) == energy_count ||
      error("Spectrum energies and state mappings must have equal length.")
    issorted(data["energies"]) || error("Spectrum energies must be sorted.")
    sorted_indices = sort([
      Int(mapping["sorted_index"]) for mapping in data["state_mappings"]
    ])
    sorted_indices == collect(0:(energy_count - 1)) ||
      error("Spectrum sorted_index values must be a complete zero-based permutation.")
    discovery_indices = [Int(mapping["discovery_index"]) for mapping in data["state_mappings"]]
    length(unique(discovery_indices)) == energy_count ||
      error("Spectrum discovery_index values must be unique.")
    numerical_payloads = filter(
      payload -> String(payload["media_type"]) in
        ("application/x-hdf5", "application/x-matlab-data"),
      artifact["payloads"],
    )
    if !isempty(numerical_payloads)
      any(
        declaration -> get(declaration, "json_pointer", nothing) == "/data/energies",
        Iterators.flatten(get(payload, "datasets", Any[]) for payload in numerical_payloads),
      ) || error("Spectrum numerical payload must bind its energies to JSON.")
    end
  elseif artifact_type == "lattice-mapping-v1"
    Int(data["canonical_count"]) == Int(data["implementation_count"]) ||
      error("A bijective lattice mapping must have equal domain and codomain sizes.")
    role = String(data["mapping_payload_role"])
    payloads = filter(payload -> String(payload["role"]) == role, artifact["payloads"])
    length(payloads) == 1 ||
      error("Lattice mapping must bind exactly one mapping payload role.")
    String(only(payloads)["sha256"]) == String(data["mapping_sha256"]) ||
      error("Lattice mapping hash must match its declared payload hash.")
  elseif artifact_type == "single-particle-band-v1"
    band_count = Int(data["band_count"])
    target_band_index = Int(data["target_band_index"])
    0 <= target_band_index < band_count ||
      error("Single-particle target band index is out of range.")
    if haskey(data, "ordered_band_energies")
      for energies in data["ordered_band_energies"]
        length(energies) == band_count ||
          error("Every single-particle energy row must contain every band.")
        issorted(Float64.(energies)) ||
          error("Single-particle energies must be ordered at each momentum.")
      end
    else
      role = String(data["band_energy_payload_role"])
      payloads = filter(payload -> String(payload["role"]) == role, artifact["payloads"])
      length(payloads) == 1 ||
        error("Single-particle band energies must bind exactly one declared payload role.")
    end
    bandwidth = Float64(data["target_band_bandwidth"])
    direct_gap = Float64(data["minimum_direct_gap"])
    flatness = Float64(data["flatness_ratio"])
    energy_uncertainty = Float64(data["numerical_uncertainty"]["energy_absolute"])
    if bandwidth > 0
      expected_flatness = direct_gap / bandwidth
      flatness_tolerance = max(1.0e-10, 4 * energy_uncertainty / bandwidth)
      isapprox(flatness, expected_flatness; atol = flatness_tolerance, rtol = 1.0e-10) ||
        error("Single-particle flatness must equal direct gap divided by bandwidth.")
    elseif direct_gap > 0
      error("A zero-bandwidth artifact cannot encode finite flatness as a JSON number.")
    end
    chern = Float64(data["chern_number"])
    chern_uncertainty = Float64(data["numerical_uncertainty"]["chern_absolute"])
    abs(chern - round(chern)) <= chern_uncertainty ||
      error("Single-particle Chern number is not integer within declared uncertainty.")
  elseif artifact_type == "ground-space-v1"
    Int(data["dimension"]) == length(data["member_indices"]) ||
      error("Ground-space dimension must equal the number of member indices.")
    outcome = String(data["outcome"])
    status = String(artifact["status"])
    outcome in ("AMBIGUOUS", "UNRESOLVED") && status != outcome &&
      error("Ground-space ambiguity or unresolved status must propagate to the envelope.")
    outcome == "PASS" && Int(data["dimension"]) < 1 &&
      error("A passing ground space must contain at least one state.")
  elseif artifact_type == "ed-size-campaign-v1"
    String(data["model_snapshot_sha256"]) == String(artifact["model_snapshot_sha256"]) ||
      error("Campaign model hash must match the artifact envelope.")
    model_parents = filter(
      parent -> String(parent["artifact_type"]) == "model-snapshot-v1",
      artifact["parent_artifacts"],
    )
    length(model_parents) == 1 ||
      error("An ED size campaign requires exactly one model-snapshot parent.")
    entries = data["entries"]
    size_ids = String.(entry["size_id"] for entry in entries)
    run_ids = String.(entry["run_id"] for entry in entries)
    length(unique(size_ids)) == length(size_ids) ||
      error("Campaign size identifiers must be unique.")
    length(unique(run_ids)) == length(run_ids) ||
      error("Campaign run identifiers must be unique.")
    known_sizes = Set(size_ids)
    spectrum_sizes = Set(String.(data["spectrum_size_set"]))
    modular_sizes = Set(String.(data["modular_size_set"]))
    for field in ("spectrum_size_set", "modular_size_set")
      declared = Set(String.(data[field]))
      issubset(declared, known_sizes) ||
        error("Campaign $(field) contains an unknown size identifier.")
    end
    issubset(modular_sizes, spectrum_sizes) ||
      error("Every modular campaign size must also belong to the spectrum size set.")
    campaign_family = String(data["implementation_family_id"])
    campaign_source = String(data["implementation_source_sha256"])
    physical_metric_available = Bool(data["size_metric_definition"]["physical_metric_available"])
    selected_metric = String(data["size_metric_definition"]["selected_metric"])
    selected_metric == (
      physical_metric_available ? "shortest_noncontractible_cycle" : "sqrt_N_cells"
    ) || error("Campaign selected size metric disagrees with physical-metric availability.")
    for entry in entries
      Int(entry["estimated_largest_sector_dimension"]) <=
        Int(entry["full_hilbert_dimension"]) ||
        error("Estimated sector dimension exceeds the full Hilbert dimension.")
      if physical_metric_available
        entry["shortest_noncontractible_cycle"] !== nothing &&
          entry["second_noncontractible_cycle"] !== nothing ||
          error("A campaign with a physical size metric must record both torus cycles.")
      else
        entry["shortest_noncontractible_cycle"] === nothing &&
          entry["second_noncontractible_cycle"] === nothing ||
          error("Unavailable physical torus cycles must be null so sqrt_N_cells is an explicit fallback.")
      end
      if String(entry["implementation_family_id"]) == campaign_family
        String(entry["implementation_source_sha256"]) == campaign_source ||
          error("One campaign implementation family has multiple source hashes.")
      end
      role = String(entry["role"])
      size_id = String(entry["size_id"])
      (role in ("spectrum", "both")) == (size_id in spectrum_sizes) ||
        error("Campaign spectrum role and spectrum_size_set disagree.")
      (role in ("modular", "both")) == (size_id in modular_sizes) ||
        error("Campaign modular role and modular_size_set disagree.")
      if String(entry["terminal_status"]) == "COMPLETED" &&
         String(entry["role"]) != "smoke"
        entry["low_energy_spectrum_artifact_id"] !== nothing ||
          error("A completed non-smoke campaign entry lacks a spectrum artifact.")
        entry["ground_space_artifact_id"] !== nothing ||
          error("A completed non-smoke campaign entry lacks a ground-space artifact.")
      end
    end
  elseif artifact_type == "symmetry-fingerprint-v1"
    generators = data["verified_generators"]
    generator_ids = String.(generator["generator_id"] for generator in generators)
    length(unique(generator_ids)) == length(generator_ids) ||
      error("Symmetry generator identifiers must be unique.")
    expected_generators = Set(generator_ids)
    state_indices = Int[]
    for state in data["state_fingerprints"]
      push!(state_indices, Int(state["sorted_state_index"]))
      eigenvalues = state["generator_eigenvalues"]
      state_generators = String.(entry["generator_id"] for entry in eigenvalues)
      length(unique(state_generators)) == length(state_generators) ||
        error("A state fingerprint repeats a generator eigenvalue.")
      Set(state_generators) == expected_generators ||
        error("Every state fingerprint must address every verified generator exactly once.")
    end
    length(unique(state_indices)) == length(state_indices) ||
      error("Symmetry state indices must be unique.")
    sort(state_indices) == collect(0:(length(state_indices) - 1)) ||
      error("Symmetry state indices must be complete and zero-based.")
  elseif artifact_type == "ground-space-series-v1"
    parent_by_id = Dict(
      String(parent["artifact_id"]) => parent
      for parent in artifact["parent_artifacts"]
    )
    Base.count(
      parent -> String(parent["artifact_type"]) == "ed-size-campaign-v1",
      artifact["parent_artifacts"],
    ) == 1 || error("A ground-space series requires one campaign parent.")
    size_points = data["size_points"]
    size_ids = String.(point["size_id"] for point in size_points)
    length(unique(size_ids)) == length(size_ids) ||
      error("Ground-space series size identifiers must be unique.")
    known_sizes = Set(size_ids)
    commensurability = data["commensurability_analysis"]
    supporting_sizes = Set(String.(commensurability["supporting_size_ids"]))
    issubset(supporting_sizes, known_sizes) ||
      error("Commensurability evidence references an unknown size.")
    selected_period = commensurability["selected_period"]
    selected_period !== nothing &&
      Int(selected_period) in Int.(commensurability["competing_periods"]) &&
      error("The selected commensurability period cannot remain a competing period.")
    if String(data["dimension_consistency"]) == "VALIDATED_COMMENSURABILITY_PATTERN"
      String(commensurability["status"]) == "VALIDATED" ||
        error("Validated dimension periodicity requires validated commensurability evidence.")
    end
    selected_dimension = data["selected_dimension"]
    selected_dimension === nothing ||
      Int(selected_dimension) in Int.(data["candidate_dimensions"]) ||
      error("Selected ground-space dimension is not a recorded candidate.")
    for point in size_points
      for (field, expected_type) in (
        ("low_energy_spectrum_artifact_id", "low-energy-spectrum-v1"),
        ("ground_space_artifact_id", "ground-space-v1"),
        ("symmetry_fingerprint_artifact_id", "symmetry-fingerprint-v1"),
      )
        parent_id = String(point[field])
        haskey(parent_by_id, parent_id) ||
          error("Ground-space series references a non-parent artifact.")
        String(parent_by_id[parent_id]["artifact_type"]) == expected_type ||
          error("Ground-space series parent type does not match its size-point role.")
      end
    end
    scaling_id = data["finite_size_scaling_artifact_id"]
    if scaling_id !== nothing
      haskey(parent_by_id, String(scaling_id)) ||
        error("Ground-space series scaling artifact is not a direct parent.")
      String(parent_by_id[String(scaling_id)]["artifact_type"]) ==
        "finite-size-scaling-v1" ||
        error("Ground-space series scaling parent has the wrong artifact type.")
    end
    metric_sizes = String[]
    for metric in data["per_size_metrics"]
      size_id = String(metric["size_id"])
      push!(metric_sizes, size_id)
      size_id in known_sizes || error("Ground-space metric references an unknown size.")
      dimension = Int(metric["candidate_dimension"])
      dimension in Int.(data["candidate_dimensions"]) ||
        error("A per-size dimension is absent from the recorded candidates.")
      dimension < Int(metric["spectrum_state_count"]) ||
        error("A candidate ground group requires an explicitly computed excluded state.")
      width = Float64(metric["multiplet_width"])
      gap = Float64(metric["edge_excitation_gap"])
      separation = Float64(metric["ground_to_excited_gap"])
      approximately_equal(separation, width + gap) ||
        error("Ground-to-excited gap must equal multiplet width plus edge gap.")
      ratio = metric["width_to_gap_ratio"]
      if gap > 0
        ratio !== nothing && approximately_equal(ratio, width / gap) ||
          error("Width-to-gap ratio is inconsistent with per-size energies.")
      else
        ratio === nothing ||
          error("Width-to-gap ratio must be unresolved when the edge gap is nonpositive.")
      end
      width_upper = Float64(metric["multiplet_width_upper"])
      gap_lower = Float64(metric["edge_excitation_gap_lower"])
      ratio_upper = metric["width_to_gap_ratio_upper"]
      width_upper + 1.0e-12 >= width ||
        error("Conservative multiplet-width upper bound is below the central value.")
      gap_lower <= gap + 1.0e-12 ||
        error("Conservative edge-gap lower bound exceeds the central value.")
      if gap_lower > 0
        ratio_upper !== nothing && approximately_equal(ratio_upper, width_upper / gap_lower) ||
          error("Conservative width-to-gap ratio is inconsistent with its bounds.")
      else
        ratio_upper === nothing ||
          error("Conservative ratio must be unresolved when the gap lower bound is nonpositive.")
      end
    end
    length(unique(metric_sizes)) == length(metric_sizes) ||
      error("Ground-space series contains duplicate per-size metrics.")
    Set(metric_sizes) == known_sizes ||
      error("Ground-space series must contain one metric for every size point.")
    grade = String(data["evidence_grade"])
    point_count = length(size_points)
    grade == "STRONG" && point_count < 4 &&
      error("Strong finite-size evidence requires at least four comparable sizes.")
    grade == "MODERATE" && point_count < 3 &&
      error("Moderate finite-size evidence requires at least three comparable sizes.")
    grade == "WEAK" && point_count < 2 &&
      error("Weak finite-size evidence requires at least two comparable sizes.")
    if any(
      metric -> !Bool(metric["excluded_state_evidence"]) ||
                String(metric["sector_coverage_status"]) in ("INCOMPLETE", "UNRESOLVED"),
      data["per_size_metrics"],
    )
      grade == "INCONCLUSIVE" ||
        error("Missing excluded-state or sector-coverage evidence must be inconclusive.")
    end
    for correspondence in data["sector_correspondence"]
      String(correspondence["from_size_id"]) in known_sizes ||
        error("Sector correspondence has an unknown source size.")
      String(correspondence["to_size_id"]) in known_sizes ||
        error("Sector correspondence has an unknown destination size.")
      if String(correspondence["mapping_kind"]) == "derived_affine_momentum_shift"
        any(value -> value !== nothing, correspondence["derived_shift"]) ||
          error("An affine momentum mapping must record its derived shift.")
        String(correspondence["status"]) == "PASS" &&
          correspondence["residual"] === nothing &&
          error("A passing affine momentum mapping must record a residual.")
      end
      String(correspondence["status"]) == "PASS" &&
        correspondence["residual"] === nothing &&
        error("Every passing sector correspondence must record a residual.")
      String(correspondence["mapping_kind"]) == "unresolved" &&
        String(correspondence["status"]) == "PASS" &&
        error("An unresolved sector mapping cannot pass.")
    end
  elseif artifact_type == "finite-size-scaling-v1"
    parent_by_id = Dict(
      String(parent["artifact_id"]) => parent
      for parent in artifact["parent_artifacts"]
    )
    Base.count(
      parent -> String(parent["artifact_type"]) == "ed-size-campaign-v1",
      artifact["parent_artifacts"],
    ) == 1 || error("Finite-size scaling requires one campaign parent.")
    shape_family_modeling = String(data["shape_family_modeling"])
    quantities = data["quantities"]
    quantity_ids = String.(quantity["quantity_id"] for quantity in quantities)
    length(unique(quantity_ids)) == length(quantity_ids) ||
      error("Finite-size scaling quantity identifiers must be unique.")
    quantities_by_id = Dict(String(quantity["quantity_id"]) => quantity for quantity in quantities)
    for quantity in quantities
      points = quantity["data_points"]
      point_ids = String.(point["size_id"] for point in points)
      length(unique(point_ids)) == length(point_ids) ||
        error("Finite-size data points must have unique size identifiers per quantity.")
      shape_families = Set(String(point["shape_family_id"]) for point in points)
      commensurability_classes = Set(
        String(point["commensurability_class"]) for point in points
      )
      length(shape_families) > 1 && shape_family_modeling != "JOINT_EXPLICIT_MODEL" &&
        error("Mixed shape families require an explicit joint fit model.")
      length(commensurability_classes) == 1 ||
        error("Each finite-size quantity must fit one commensurability class.")
      for point in points
        for (field, expected_type) in (
          ("low_energy_spectrum_artifact_id", "low-energy-spectrum-v1"),
          ("ground_space_artifact_id", "ground-space-v1"),
        )
          parent_id = String(point[field])
          haskey(parent_by_id, parent_id) ||
            error("Finite-size data point references a non-parent artifact.")
          String(parent_by_id[parent_id]["artifact_type"]) == expected_type ||
            error("Finite-size data-point parent has the wrong artifact type.")
        end
      end
      fits = quantity["fit_candidates"]
      fit_ids = String.(fit["fit_id"] for fit in fits)
      length(unique(fit_ids)) == length(fit_ids) ||
        error("Finite-size fit identifiers must be unique per quantity.")
      for fit in fits
        if Bool(fit["accepted"])
          Int(fit["parameter_count"]) + 1 < length(points) ||
            error("An accepted finite-size fit requires at least two residual degrees of freedom.")
          fit["exclusion_reason"] === nothing ||
            error("An accepted finite-size fit cannot carry an exclusion reason.")
        else
          fit["exclusion_reason"] !== nothing ||
            error("A rejected finite-size fit must record its exclusion reason.")
        end
      end
      accepted_fits = filter(fit -> Bool(fit["accepted"]), fits)
      length(accepted_fits) > 1 && quantity["model_spread"] === nothing &&
        error("Multiple accepted finite-size fits require model-spread reporting.")
      selected_fit = quantity["selected_fit"]
      if selected_fit !== nothing
        matching = filter(fit -> String(fit["fit_id"]) == String(selected_fit), fits)
        length(matching) == 1 && Bool(only(matching)["accepted"]) ||
          error("Selected finite-size fit must name one accepted candidate.")
      end
      interval = quantity["confidence_interval"]
      interval === nothing || Float64(interval[1]) <= Float64(interval[2]) ||
        error("Finite-size confidence interval is reversed.")
      status = String(quantity["extrapolation_status"])
      status == "QUANTITATIVE" && length(points) < 4 &&
        error("Quantitative finite-size extrapolation requires at least four sizes.")
      status == "LOW_CONFIDENCE" && length(points) < 3 &&
        error("Low-confidence finite-size extrapolation requires at least three sizes.")
      status == "TREND_ONLY" && length(points) > 2 &&
        error("TREND_ONLY is reserved for one- or two-size evidence.")
    end
    if haskey(quantities_by_id, "edge_excitation_gap") &&
       haskey(quantities_by_id, "width_to_gap_ratio")
      gap_interval = quantities_by_id["edge_excitation_gap"]["confidence_interval"]
      ratio = quantities_by_id["width_to_gap_ratio"]
      if gap_interval !== nothing &&
         Float64(gap_interval[1]) <= 0 <= Float64(gap_interval[2])
        ratio["thermodynamic_estimate"] === nothing ||
          error("Thermodynamic ratio must be unresolved when the gap interval contains zero.")
        String(ratio["extrapolation_status"]) != "QUANTITATIVE" ||
          error("A denominator interval containing zero cannot yield a quantitative ratio.")
      end
    end
  elseif artifact_type == "local-indistinguishability-v1"
    family_ids = String.(family["family_id"] for family in data["operator_family"])
    length(unique(family_ids)) == length(family_ids) ||
      error("Local-operator family identifiers must be unique.")
    size_ids = String.(point["size_id"] for point in data["size_dependence"])
    length(unique(size_ids)) == length(size_ids) ||
      error("Local-indistinguishability size points must be unique.")
    outcome = String(data["outcome"])
    outcome in ("AMBIGUOUS", "UNRESOLVED") && String(artifact["status"]) != outcome &&
      error("Local-indistinguishability ambiguity must propagate to the envelope.")
  elseif artifact_type == "boundary-twist-flow-v1"
    point_count = length(data["theta_path"])
    length(data["multiplet_isolation_gap_along_path"]) == point_count ||
      error("Boundary-twist gaps must have one value per path point.")
    length(data["subspace_overlap_tracking"]) == point_count - 1 ||
      error("Boundary-twist overlap tracking must connect every adjacent path point.")
    for (index, step) in enumerate(data["subspace_overlap_tracking"])
      Int(step["from_index"]) == index - 1 && Int(step["to_index"]) == index ||
        error("Boundary-twist overlap records must follow adjacent path indices.")
    end
    dimension = Int(data["tracked_subspace_dimension"])
    permutation = Int.(data["spectral_permutation"])
    sort(permutation) == collect(0:(dimension - 1)) ||
      error("Boundary-twist spectral permutation must cover the tracked subspace.")
    visited = falses(dimension)
    permutation_order = 1
    for start in 0:(dimension - 1)
      visited[start + 1] && continue
      cycle_length = 0
      current = start
      while !visited[current + 1]
        visited[current + 1] = true
        current = permutation[current + 1]
        cycle_length += 1
      end
      permutation_order = lcm(permutation_order, cycle_length)
    end
    data["return_period"] === nothing ||
      Int(data["return_period"]) == permutation_order ||
      error("Boundary-twist return period is inconsistent with the spectral permutation.")
    approximately_equal(
      data["minimum_gap"],
      minimum(Float64.(data["multiplet_isolation_gap_along_path"])),
    ) || error("Boundary-twist minimum gap is inconsistent with the path.")
    outcome = String(data["outcome"])
    outcome in ("AMBIGUOUS", "UNRESOLVED") && String(artifact["status"]) != outcome &&
      error("Boundary-twist ambiguity must propagate to the envelope.")
    outcome == "ROBUST_FLOW" && Float64(data["minimum_gap"]) <= 0 &&
      error("A robust boundary-twist flow requires a positive isolation gap.")
  elseif artifact_type == "modular-route-v1"
    parent_by_id = Dict(String(parent["artifact_id"]) => parent for parent in artifact["parent_artifacts"])
    required_parent_types = Set(String(parent["artifact_type"]) for parent in data["required_parent_artifacts"])
    Set(("model-snapshot-v1", "lattice-mapping-v1", "ground-space-series-v1")) ⊆
      required_parent_types ||
      error("Modular route requires model, lattice, and ground-space-series parents.")
    required_parent_ids = String.(parent["artifact_id"] for parent in data["required_parent_artifacts"])
    length(unique(required_parent_ids)) == length(required_parent_ids) ||
      error("Modular route repeats a required parent artifact.")
    for required_parent in data["required_parent_artifacts"]
      artifact_id = String(required_parent["artifact_id"])
      haskey(parent_by_id, artifact_id) ||
        error("Modular route requires a parent absent from the envelope.")
      parent = parent_by_id[artifact_id]
      String(parent["artifact_type"]) == String(required_parent["artifact_type"]) ||
        error("Modular-route parent type does not match the envelope.")
      String(parent["sha256"]) == String(required_parent["sha256"]) ||
        error("Modular-route parent hash does not match the envelope.")
    end
    actions = data["candidate_microscopic_actions"]
    action_ids = String.(action["action_id"] for action in actions)
    length(unique(action_ids)) == length(action_ids) ||
      error("Microscopic action identifiers must be unique.")
    for action in actions
      determinant = determinant2(action["homology_matrix"])
      determinant == Int(action["determinant"]) ||
        error("Microscopic action determinant is inconsistent with its homology matrix.")
      if String(action["status"]) == "PASS"
        Bool(action["exact_site_permutation"]) &&
          Bool(action["local_dof_compatible"]) &&
          Bool(action["boundary_compatible"]) ||
          error("A passing microscopic action must pass exact geometry compatibility.")
        determinant == 1 && String(action["orientation"]) == "preserving" ||
          error("A passing torus modular action must induce an orientation-preserving SL(2,Z) matrix.")
        Float64(action["power_identity_error"]) <=
          Float64(action["power_identity_tolerance"]) ||
          error("A passing microscopic action exceeds its identity-power tolerance.")
        Float64(action["coefficient_invariance_error"]) <=
          Float64(action["coefficient_invariance_tolerance"]) ||
          error("A passing microscopic action exceeds its coefficient-invariance tolerance.")
        Float64(action["subspace_leakage"]) <=
          Float64(action["subspace_leakage_tolerance"]) ||
          error("A passing microscopic action exceeds its subspace-leakage tolerance.")
        String(action["cut_mapping_status"]) in ("PASS", "NOT_REQUIRED") ||
          error("A passing microscopic action has unresolved cut mapping.")
        String(action["mes_alignment_status"]) in ("PASS", "NOT_REQUIRED") ||
          error("A passing microscopic action has unresolved MES alignment.")
      end
    end
    route = String(data["route"])
    outcome = String(data["outcome"])
    outcome in ("AMBIGUOUS", "UNRESOLVED") && String(artifact["status"]) != outcome &&
      error("Modular-route ambiguity must propagate to the envelope.")
    if route == "UNRESOLVED"
      isempty(data["missing_requirements"]) &&
        error("An unresolved modular route must list missing requirements.")
      outcome in ("AMBIGUOUS", "UNRESOLVED") ||
        error("An unresolved route cannot be marked selected.")
      all(
        field -> data[field] === nothing,
        ("selected_action_id", "selected_homology_matrix", "modular_word", "modular_word_matrix"),
      ) || error("An unresolved modular route cannot retain selected action or word fields.")
      isempty(data["expected_outputs"]) ||
        error("An unresolved modular route cannot declare conditional outputs.")
    else
      outcome == "SELECTED" ||
        error("A concrete modular route must have SELECTED outcome.")
      isempty(data["missing_requirements"]) ||
        error("A selected modular route cannot retain missing requirements.")
      word_matrix = integer_matrix2(data["modular_word_matrix"])
      determinant2(data["modular_word_matrix"]) == 1 ||
        error("A selected Modular word must represent an SL(2,Z) matrix.")
    end
    if route in (
      "ORDER_6_MAPPING_CLASS_COMPOSITE",
      "ORDER_4_MODULAR_S",
      "MAPPING_CLASS_WITHOUT_MES",
    )
      selected_id = String(data["selected_action_id"])
      matching = filter(action -> String(action["action_id"]) == selected_id, actions)
      length(matching) == 1 && String(only(matching)["status"]) == "PASS" ||
        error("A mapping-class route must select one passing microscopic action.")
      selected_matrix = integer_matrix2(data["selected_homology_matrix"])
      selected_matrix == integer_matrix2(only(matching)["homology_matrix"]) ||
        error("Selected homology matrix does not match the selected microscopic action.")
      selected_matrix == integer_matrix2(data["modular_word_matrix"]) ||
        error("The mechanically decomposed Modular word does not reproduce the homology action.")
      if route == "ORDER_4_MODULAR_S"
        Int(only(matching)["order"]) == 4 ||
          error("ORDER_4_MODULAR_S requires an exact order-four action.")
        selected_matrix in (
          [0 -1; 1 0],
          [0 1; -1 0],
        ) || error("Order-four route must induce S or its inverse.")
      elseif route == "ORDER_6_MAPPING_CLASS_COMPOSITE"
        Int(only(matching)["order"]) == 6 ||
          error("ORDER_6_MAPPING_CLASS_COMPOSITE requires an exact order-six action.")
      end
    elseif route == "TWO_CUT_MODULAR_S"
      length(data["cut_artifact_ids"]) >= 2 ||
        error("Two-cut Modular-S requires two cut artifacts.")
    elseif route == "THREE_CUT_MODULAR_S"
      length(data["cut_artifact_ids"]) >= 3 ||
        error("Three-cut Modular-S requires three cut artifacts.")
    end
    if route in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S")
      word_matrix = integer_matrix2(data["modular_word_matrix"])
      word_matrix in ([0 -1; 1 0], [0 1; -1 0]) ||
        error("A Modular-S route must record S or its inverse as the decomposed word matrix.")
    end
    expected_outputs = Set(String.(data["expected_outputs"]))
    route in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S") &&
      !("modular-s-v1" in expected_outputs) &&
      error("Selected Modular-S route does not declare a Modular-S output.")
    route in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S") &&
      "modular-t-v1" in expected_outputs &&
      error("A Modular-S route cannot authorize an independent Modular-T output.")
    route in ("ORDER_6_MAPPING_CLASS_COMPOSITE", "MAPPING_CLASS_WITHOUT_MES") &&
      !("mapping-class-operator-v1" in expected_outputs) &&
      error("Selected mapping-class route does not declare its operator artifact.")
    route in ("ORDER_6_MAPPING_CLASS_COMPOSITE", "MAPPING_CLASS_WITHOUT_MES") &&
      !("modular-t-v1" in expected_outputs) &&
      error("A Modular-T mapping-class route must declare its Modular-T output.")
    route in ("ORDER_6_MAPPING_CLASS_COMPOSITE", "MAPPING_CLASS_WITHOUT_MES") &&
      "modular-s-v1" in expected_outputs &&
      error("A mapping-class-only route cannot authorize Modular S.")
  elseif artifact_type == "topological-order-diagnosis-v1"
    parent_ids = Set(String(parent["artifact_id"]) for parent in artifact["parent_artifacts"])
    parent_types = Set(String(parent["artifact_type"]) for parent in artifact["parent_artifacts"])
    Set(("ground-space-series-v1", "modular-route-v1", "validation-report-v1")) ⊆
      parent_types ||
      error("A diagnosis requires ground-space-series, modular-route, and validation parents.")
    any(parent -> String(parent["artifact_type"]) == "benchmark-report-v1", artifact["parent_artifacts"]) &&
      error("A blind topological diagnosis cannot depend on a benchmark report.")
    evidence_fields = (
      "spectral_evidence",
      "finite_size_evidence",
      "sector_evidence",
      "local_indistinguishability_evidence",
      "boundary_twist_evidence",
      "modular_s_evidence",
      "modular_t_evidence",
      "fusion_evidence",
    )
    for field in evidence_fields
      issubset(Set(String.(data[field]["artifact_ids"])), parent_ids) ||
        error("Diagnosis evidence $(field) references a non-parent artifact.")
      String(data[field]["status"]) in ("PASS", "FAIL", "AMBIGUOUS") &&
        isempty(data[field]["artifact_ids"]) &&
        error("Resolved diagnosis evidence $(field) must cite a direct parent.")
    end
    for explanation in data["competing_explanations"]
      issubset(Set(String.(explanation["artifact_ids"])), parent_ids) ||
        error("A competing explanation references a non-parent artifact.")
      String(explanation["status"]) in ("CONTROLLED", "SUPPORTED", "AMBIGUOUS") &&
        isempty(explanation["artifact_ids"]) &&
        error("A resolved competing explanation must cite a direct parent.")
    end
    outcome = String(data["outcome"])
    outcome == "INCONCLUSIVE" && String(artifact["status"]) != "UNRESOLVED" &&
      error("An inconclusive diagnosis must propagate UNRESOLVED to the envelope.")
    outcome != "INCONCLUSIVE" && String(artifact["status"]) != "PASS" &&
      error("A completed scientific diagnosis must use a passing envelope.")
    spectral_pass = String(data["spectral_evidence"]["status"]) == "PASS"
    finite_size_pass = String(data["finite_size_evidence"]["status"]) == "PASS"
    local_pass = String(data["local_indistinguishability_evidence"]["status"]) == "PASS"
    twist_pass = String(data["boundary_twist_evidence"]["status"]) == "PASS"
    modular_s_pass = String(data["modular_s_evidence"]["status"]) == "PASS"
    modular_t_pass = String(data["modular_t_evidence"]["status"]) == "PASS"
    fusion_pass = String(data["fusion_evidence"]["status"]) == "PASS"
    decisive_failure = any(
      field -> String(data[field]["status"]) == "FAIL",
      (
        "spectral_evidence",
        "finite_size_evidence",
        "local_indistinguishability_evidence",
        "boundary_twist_evidence",
      ),
    )
    competing_supported = any(
      explanation -> String(explanation["status"]) == "SUPPORTED",
      data["competing_explanations"],
    )
    competing_controlled = all(
      explanation -> String(explanation["status"]) == "CONTROLLED",
      data["competing_explanations"],
    )
    if outcome == "TOPOLOGICAL_ORDER_IDENTIFIED"
      spectral_pass && (local_pass || twist_pass) && modular_s_pass &&
        modular_t_pass && fusion_pass && competing_controlled ||
        error("Identified topological order requires stable, competing-order, S, T, and fusion evidence.")
      isempty(data["missing_evidence"]) ||
        error("Identified topological order cannot retain missing required evidence.")
      identified = data["identified_topological_data"]
      all(
        field -> identified[field] !== nothing,
        (
          "ground_space_dimension",
          "anyon_count_candidate",
          "quantum_dimensions",
          "total_quantum_dimension",
          "fusion_coefficients",
          "topological_spins",
          "central_charge_mod_8",
        ),
      ) || error("Identified topological order must retain the identified topological data.")
      String(identified["vacuum_label_status"]) == "IDENTIFIED" &&
        String(identified["chirality_status"]) == "IDENTIFIED" ||
        error("Identified topological order requires resolved vacuum and chirality labels.")
    elseif outcome == "TOPOLOGICAL_ORDER_SUPPORTED"
      spectral_pass && (local_pass || twist_pass) && modular_s_pass && fusion_pass ||
        error("Supported topological order requires spectrum, competing-order, S, and fusion evidence.")
    elseif outcome == "TOPOLOGICAL_ORDER_SUPPORTED_CLASS_AMBIGUOUS"
      spectral_pass && (local_pass || twist_pass) && modular_s_pass && fusion_pass &&
        String(data["modular_t_evidence"]["status"]) in ("AMBIGUOUS", "UNRESOLVED") ||
        error("Class-ambiguous support requires strong evidence with unresolved Modular-T data.")
    elseif outcome == "ISOLATED_GROUND_MULTIPLET"
      spectral_pass || error("An isolated ground multiplet requires passing spectral evidence.")
    elseif outcome == "TOPOLOGICAL_ORDER_CANDIDATE"
      spectral_pass && finite_size_pass && !decisive_failure && !competing_supported ||
        error("A topological-order candidate requires stable finite-size evidence without a supported competing order.")
    elseif outcome == "TOPOLOGICAL_ORDER_NOT_SUPPORTED_BY_THIS_WORKFLOW"
      decisive_failure || competing_supported ||
        error("A negative workflow diagnosis requires failed evidence or a supported competing explanation.")
    elseif outcome == "INCONCLUSIVE"
      isempty(data["missing_evidence"]) &&
        error("An inconclusive diagnosis must enumerate missing evidence.")
    end
  elseif artifact_type == "cut-spec-v1"
    a_sites = Set(Int.(data["a_sites"]))
    b_sites = Set(Int.(data["b_sites"]))
    isempty(intersect(a_sites, b_sites)) ||
      error("Cut A and B site sets must be disjoint.")
    isempty(union(a_sites, b_sites)) && error("A cut cannot partition an empty site set.")
  elseif artifact_type == "mes-basis-v1"
    dimension = Int(data["dimension"])
    for field in ("purities", "entropies", "phase_fixing_indices", "selected_restarts")
      length(data[field]) == dimension ||
        error("MES field $(field) must have one value per basis column.")
    end
    restart_count = Int(data["restart_count"])
    length(data["restart_records"]) == restart_count ||
      error("MES restart_count must equal the number of restart records.")
    restart_indices = Set(Int(record["restart_index"]) for record in data["restart_records"])
    restart_indices == Set(0:(restart_count - 1)) ||
      error("MES restart indices must be complete and zero-based.")
    for selected in Int.(data["selected_restarts"])
      selected in restart_indices || error("MES selected restart does not exist.")
      record = only(filter(
        candidate -> Int(candidate["restart_index"]) == selected,
        data["restart_records"],
      ))
      Bool(record["converged"]) ||
        error("Every selected MES restart must be converged.")
      haskey(record, "reproduction_coefficient_error") ||
        error("Selected MES restart lacks coefficient reproduction evidence.")
      haskey(record, "reproduction_purity_error") ||
        error("Selected MES restart lacks purity reproduction evidence.")
    end
    matrix = data["coefficient_matrix"]
    real_shape = nested_array_shape(matrix["real"])
    imag_shape = nested_array_shape(matrix["imag"])
    real_shape == [dimension, dimension] ||
      error("MES coefficient matrix must be square with the declared dimension.")
    imag_shape == real_shape ||
      error("MES real and imaginary coefficient matrices must have equal shape.")
  elseif artifact_type in ("mapping-class-operator-v1", "modular-s-v1")
    matrices = if artifact_type == "mapping-class-operator-v1"
      Any[data["subspace_matrix"]]
    else
      vcat(
        Any[data["result_matrix"]],
        Any[data["raw_overlaps"]...],
        [data[field] for field in ("lowdin_matrix", "polar_matrix") if haskey(data, field)],
      )
    end
    for matrix in matrices
      real_shape = nested_array_shape(matrix["real"])
      imag_shape = nested_array_shape(matrix["imag"])
      real_shape == imag_shape ||
        error("Complex matrix real and imaginary shapes must agree.")
      length(real_shape) == 2 && real_shape[1] == real_shape[2] ||
        error("Topology matrices must be square.")
    end
    if artifact_type == "modular-s-v1"
      quality_status = String(data["quality_status"])
      status = String(artifact["status"])
      quality_status in ("AMBIGUOUS", "UNRESOLVED", "OUTPUT_INVALID") &&
        status != quality_status &&
        error("Modular-S quality status must propagate to the envelope.")
    end
  elseif artifact_type == "modular-t-v1"
    outcome = String(data["outcome"])
    candidate_count = length(data["admissible_candidates"])
    outcome == "UNIQUELY_IDENTIFIED" && candidate_count != 1 &&
      error("A uniquely identified Modular-T artifact must contain exactly one candidate.")
    outcome == "AMBIGUOUS" && candidate_count < 2 &&
      error("An ambiguous Modular-T artifact must retain at least two candidates.")
    outcome in ("AMBIGUOUS", "UNRESOLVED") &&
      String(artifact["status"]) != outcome &&
      error("Modular-T ambiguity or unresolved status must propagate to the envelope.")
    candidate_ids = String.(candidate["candidate_id"] for candidate in data["admissible_candidates"])
    length(unique(candidate_ids)) == length(candidate_ids) ||
      error("Modular-T candidate identifiers must be unique.")
  elseif artifact_type == "tee-v1"
    inferred = String(data["evidence_kind"]) == "inferred_from_modular_s"
    inferred == !Bool(data["independent_measurement"]) ||
      error("TEE evidence kind and independent_measurement are inconsistent.")
    outcome = String(data["outcome"])
    outcome in ("AMBIGUOUS", "UNRESOLVED") &&
      String(artifact["status"]) != outcome &&
      error("TEE ambiguity or unresolved status must propagate to the envelope.")
    inferred && data["total_quantum_dimension"] === nothing &&
      error("TEE inferred from Modular-S must record total quantum dimension.")
    if data["gamma"] !== nothing && data["total_quantum_dimension"] !== nothing
      isapprox(
        Float64(data["gamma"]),
        log(Float64(data["total_quantum_dimension"]));
        atol = 1.0e-12,
        rtol = 1.0e-12,
      ) || error("TEE gamma and total quantum dimension are inconsistent.")
    end
  elseif artifact_type == "renyi-entropy-v1"
    isapprox(
      Float64(data["entropy"]),
      -log(Float64(data["purity"]));
      atol = 1.0e-12,
      rtol = 1.0e-12,
    ) || error("Renyi-2 entropy must equal minus log purity.")
  elseif artifact_type == "validation-report-v1"
    outcome = String(data["outcome"])
    String(artifact["status"]) == outcome ||
      error("Validation outcome must propagate to the envelope.")
  end
  return nothing
end

function resolve_instance_pointer(document, pointer)
  startswith(pointer, '/') || error("JSON instance pointer must start with slash.")
  current = document
  for raw_token in split(pointer[2:end], '/')
    token = decode_json_pointer_token(raw_token)
    if current isa AbstractDict
      haskey(current, token) ||
        error("JSON instance pointer does not resolve: $(pointer)")
      current = current[token]
    elseif current isa AbstractVector
      index = tryparse(Int, token)
      index === nothing && error("JSON instance pointer has a noninteger array index.")
      0 <= index < length(current) ||
        error("JSON instance pointer array index is out of range.")
      current = current[index + 1]
    else
      error("JSON instance pointer traverses a scalar: $(pointer)")
    end
  end
  return current
end

function nested_array_shape(value)
  value isa AbstractVector || return Int[]
  isempty(value) && return [0]
  child_shapes = [nested_array_shape(child) for child in value]
  all(shape -> shape == first(child_shapes), child_shapes) ||
    error("JSON mirror is ragged and cannot match an HDF5 dataset.")
  return vcat(length(value), first(child_shapes))
end

function compare_hdf5_json_values(dataset_name, dataset_value, json_value)
  expected_shape = collect(size(dataset_value))
  actual_shape = nested_array_shape(json_value)
  actual_shape == expected_shape || error(
    "HDF5/JSON shape mismatch for $(dataset_name): " *
    "HDF5 $(expected_shape), JSON $(actual_shape)",
  )
  function compare_dimension(json_node, indices)
    depth = length(indices)
    if depth == length(expected_shape)
      hdf5_value = isempty(indices) ? dataset_value : dataset_value[indices...]
      json_equal(hdf5_value, json_node) || error(
        "HDF5/JSON value mismatch for $(dataset_name) at index " *
        "$(Tuple(index - 1 for index in indices)).",
      )
      return
    end
    json_node isa AbstractVector ||
      error("HDF5/JSON rank mismatch for $(dataset_name).")
    for index in eachindex(json_node)
      compare_dimension(json_node[index], (indices..., index))
    end
  end
  compare_dimension(json_value, ())
end

function numerical_summary_receipt_budget(record)
  return LatticeNumericsHarness.RenderingBudget(
    maximum_inline_scalar_count = Int(record["maximum_inline_scalar_count"]),
    maximum_inline_vector_length = Int(record["maximum_inline_vector_length"]),
    maximum_inline_matrix_dimension = Int(record["maximum_inline_matrix_dimension"]),
    maximum_inline_table_rows = Int(record["maximum_inline_table_rows"]),
    maximum_inline_json_bytes = Int(record["maximum_inline_json_bytes"]),
    maximum_markdown_bytes = Int(record["maximum_markdown_bytes"]),
    maximum_comprehensive_json_bytes = Int(record["maximum_report_json_bytes"]),
  )
end

function validate_numerical_summary_rendering_receipt(
  artifact, repository_root;
  parent_documents = read_parent_documents(artifact, repository_root),
)
  data = artifact["data"]
  parents = artifact["parent_artifacts"]
  length(parents) == 1 ||
    error("A numerical-summary rendering receipt requires exactly one summary parent.")
  parent = only(parents)
  String(parent["artifact_type"]) == "numerical-validation-summary-v1" ||
    error("A numerical-summary rendering receipt has the wrong parent type.")
  for (data_field, parent_field) in (
    ("source_summary_artifact_id", "artifact_id"),
    ("source_summary_path", "path"),
    ("source_summary_sha256", "sha256"),
  )
    String(data[data_field]) == String(parent[parent_field]) ||
      error("Rendering receipt source summary differs from its direct parent at $(parent_field).")
  end
  String(data["renderer_source_sha256"]) ==
    LatticeNumericsHarness.numerical_summary_renderer_source_sha256() ||
    error("Numerical-summary renderer source hash is stale.")
  String(data["template_source_sha256"]) ==
    LatticeNumericsHarness.numerical_summary_template_sha256() ||
    error("Numerical-summary template hash is stale.")

  summary = parent_documents[String(parent["artifact_id"])]
  String(summary["artifact_type"]) == "numerical-validation-summary-v1" ||
    error("Rendering receipt source has the wrong artifact type.")
  String(summary["artifact_id"]) == String(data["source_summary_artifact_id"]) ||
    error("Rendering receipt source artifact ID does not replay.")
  String(summary["model_snapshot_sha256"]) == String(artifact["model_snapshot_sha256"]) ||
    error("Rendering receipt and source summary use different model snapshots.")
  source_identity = run_payload_identity(
    data["source_summary_path"], "Rendering receipt source-summary path",
  )
  output_identity = run_payload_identity(
    data["output_markdown_path"], "Rendering receipt Markdown path",
  )
  source_identity == output_identity || error(
    "Rendering receipt source and output paths belong to different runs.",
  )
  source_identity.run_id == String(summary["run_id"]) || error(
    "Source-summary path run differs from its envelope run ID.",
  )
  source_identity.method == String(summary["method"]) || error(
    "Source-summary path method differs from its envelope method.",
  )
  String(artifact["run_id"]) == String(summary["run_id"]) || error(
    "Rendering receipt run ID differs from the source summary.",
  )
  String(artifact["method"]) == String(summary["method"]) || error(
    "Rendering receipt method differs from the source summary.",
  )
  validate_numerical_summary_artifact(summary, repository_root)

  isempty(data["externalized_payloads"]) || error(
    "Numerical-summary rendering receipts cannot contain externalized payloads.",
  )
  replayed = LatticeNumericsHarness.render_numerical_summary(
    summary;
    budget = numerical_summary_receipt_budget(data["rendering_budget"]),
    language = String(data["language"]),
  )
  expected_data = LatticeNumericsHarness.numerical_summary_rendering_receipt_data(
    replayed;
    source_summary_artifact_id = data["source_summary_artifact_id"],
    source_summary_path = data["source_summary_path"],
    source_summary_sha256 = data["source_summary_sha256"],
    output_markdown_path = data["output_markdown_path"],
    language = data["language"],
  )
  LatticeNumericsHarness.Renderer.canonical_json(expected_data) ==
    LatticeNumericsHarness.Renderer.canonical_json(data) ||
    error("Numerical-summary rendering receipt does not replay deterministically.")

  length(artifact["payloads"]) == 1 || error(
    "A numerical-summary rendering receipt must contain only its Markdown payload.",
  )
  markdown_payload = only(artifact["payloads"])
  String(markdown_payload["role"]) == "rendered_markdown" ||
    error("Numerical-summary rendering receipt lacks its Markdown payload.")
  for (data_field, payload_field) in (
    ("output_markdown_path", "path"),
    ("output_markdown_sha256", "sha256"),
  )
    String(data[data_field]) == String(markdown_payload[payload_field]) ||
      error("Rendering receipt Markdown differs from its payload at $(payload_field).")
  end
  markdown_path = require_contained_file(
    repository_root, String(data["output_markdown_path"]), "Rendered numerical summary",
  )
  markdown = read(markdown_path, String)
  markdown == replayed.markdown ||
    error("Rendered numerical-summary Markdown differs from deterministic replay.")
  bytes2hex(sha256(codeunits(markdown))) == String(data["output_markdown_sha256"]) ||
    error("Rendered numerical-summary Markdown hash does not replay.")
  ncodeunits(markdown) == Int(data["output_markdown_bytes"]) ||
    error("Rendered numerical-summary Markdown byte count does not replay.")
  replayed_lint = Dict{String, Any}(
    String(key) => value
    for (key, value) in LatticeNumericsHarness.objective_language_lint(markdown)
  )
  replayed_lint["checked_sections"] = [
    "metadata",
    "ground_state_degeneracy",
    "modular_data",
    "limitations",
  ]
  replayed_lint == data["objective_language_lint"] ||
    error("Numerical-summary objective-language lint does not replay.")

  return true
end

function validate_hdf5_payload(payload_path, datasets, artifact)
  isdefined(@__MODULE__, :HDF5) || error(
    "HDF5.jl is required to validate an HDF5 payload in the selected environment.",
  )
  HDF5.h5open(payload_path, "r") do handle
    for declaration in datasets
      require_keys(
        declaration,
        ("name", "shape", "element_type"),
        "HDF5 dataset declaration",
      )
      dataset_name = String(declaration["name"])
      haskey(handle, dataset_name) ||
        error("Declared HDF5 dataset is missing: $(dataset_name)")
      dataset = handle[dataset_name]
      actual_shape = collect(size(dataset))
      expected_shape = Int.(declaration["shape"])
      actual_shape == expected_shape || error(
        "HDF5 shape mismatch for $(dataset_name): " *
        "expected $(expected_shape), found $(actual_shape)",
      )
      actual_type = string(eltype(dataset))
      expected_type = String(declaration["element_type"])
      actual_type == expected_type || error(
        "HDF5 element type mismatch for $(dataset_name): " *
        "expected $(expected_type), found $(actual_type)",
      )
      dataset_value = read(dataset)
      if haskey(declaration, "json_pointer")
        json_value = resolve_instance_pointer(
          artifact,
          String(declaration["json_pointer"]),
        )
        compare_hdf5_json_values(dataset_name, dataset_value, json_value)
      end
    end
  end
end

function validate_candidate_branch_closure(artifact, repository_root)
  direct_ids = Set(String(p["artifact_id"]) for p in artifact["parent_artifacts"])
  function resolve(parent)
    # Historical closure did not require transitive files. Missing indirect
    # sources can only establish absence of candidate evidence, never a branch.
    candidate_path = repository_path(repository_root, parent["path"])
    !isfile(candidate_path) && !(String(parent["artifact_id"]) in direct_ids) && return nothing
    path = require_contained_file(repository_root, parent["path"], "Candidate branch parent")
    file_sha256(path) == parent["sha256"] || error("Candidate branch parent hash differs.")
    document = JSON3.read(read(path, String), Dict{String,Any})
    for key in ("artifact_id", "artifact_type")
      document[key] == parent[key] || error("Candidate branch parent identity differs.")
    end
    return document
  end
  type = artifact["artifact_type"]
  if type == "low-energy-manifold-candidates-v1"
    refs = filter(p -> p["artifact_type"] == "low-energy-spectrum-v1", artifact["parent_artifacts"])
    length(refs) == 1 || error("Candidate set requires one spectrum parent.")
    LatticeNumericsHarness.validate_candidate_set(artifact, resolve(only(refs)))
  elseif type in ("ground-space-series-v1", "modular-data-series-v1")
    data = artifact["data"]
    has_candidate_parent = any(artifact["parent_artifacts"]) do parent
      document = resolve(parent)
      if document["artifact_type"] == "ground-space-series-v1"
        return haskey(document["data"], "candidate_manifold_dimension") || any(document["parent_artifacts"]) do source
          source["artifact_type"] == "ground-space-v1" || return false
          ground = resolve(source)
          ground !== nothing && LatticeNumericsHarness.candidate_branch_lineage(ground, resolve) !== nothing
        end
      elseif document["artifact_type"] in ("ground-space-v1", "modular-s-v1", "modular-s-v2", "modular-t-v1", "fusion-rules-v1")
        return LatticeNumericsHarness.candidate_branch_lineage(document, resolve) !== nothing
      end
      return false
    end
    if has_candidate_parent || haskey(data, "candidate_manifold_dimension") || haskey(data, "candidate_ground_space_artifact_ids")
      haskey(data, "candidate_manifold_dimension") && haskey(data, "candidate_ground_space_artifact_ids") ||
        error("Candidate series must bind both dimension and ground identities.")
      expected = Set(String.(data["candidate_ground_space_artifact_ids"]))
      found = Set{String}()
      points = type == "ground-space-series-v1" ? data["size_points"] : data["per_size_records"]
      allowed_sizes = Set(String(p["size_id"]) for p in points)
      length(unique(p["shape_family_id"] for p in points)) == 1 || error("Candidate series mixes shape families.")
      if type == "ground-space-series-v1"
        data["candidate_dimensions"] == [data["candidate_manifold_dimension"]] || error("Candidate ground-series dimension inventory differs.")
        data["selected_dimension"] == data["candidate_manifold_dimension"] || error("Candidate ground-series selected dimension differs.")
        all(m -> m["candidate_dimension"] == data["candidate_manifold_dimension"], data["per_size_metrics"]) || error("Candidate per-size metrics mix dimensions.")
        parent_by_id = Dict(String(p["artifact_id"]) => p for p in artifact["parent_artifacts"])
        for point in points
          ground_id = String(point["ground_space_artifact_id"])
          haskey(parent_by_id, ground_id) || error("Candidate size row lacks its ground-space parent.")
          ground = resolve(parent_by_id[ground_id])
          branch = LatticeNumericsHarness.candidate_branch_lineage(ground, resolve)
          branch !== nothing && branch.size_id == point["size_id"] && branch.dimension == data["candidate_manifold_dimension"] ||
            error("Candidate ground-space row is assigned to another physical size or dimension.")
          spectra = filter(p -> p["artifact_type"] == "low-energy-spectrum-v1", ground["parent_artifacts"])
          length(spectra) == 1 && only(spectra)["artifact_id"] == point["low_energy_spectrum_artifact_id"] ||
            error("Candidate size row spectrum differs from its ground-space source.")
        end
      else
        sources = [resolve(p) for p in artifact["parent_artifacts"] if
          p["artifact_type"] in ("modular-s-v1", "modular-s-v2", "modular-t-v1")]
        for point in points
          for record_id in get(point, "s_record_ids", Any[])
            matches = filter(sources) do source
              source["artifact_type"] in ("modular-s-v1", "modular-s-v2") || return false
              source["artifact_id"] == record_id || (source["artifact_type"] == "modular-s-v2" &&
                source["data"]["branch_pair"]["branch_pair_id"] == record_id)
            end
            length(matches) == 1 || error("Candidate Modular S row lacks its unique scientific source.")
            branch = LatticeNumericsHarness.candidate_branch_lineage(only(matches), resolve)
            branch !== nothing && branch.size_id == point["size_id"] && branch.dimension == data["candidate_manifold_dimension"] ||
              error("Candidate Modular S row is assigned to another physical size or dimension.")
          end
          for candidate_id in get(point, "t_candidate_ids", Any[])
            matches = filter(sources) do source
              source["artifact_type"] == "modular-t-v1" || return false
              any(c -> c["candidate_id"] == candidate_id, source["data"]["admissible_candidates"]) || return false
              branch = LatticeNumericsHarness.candidate_branch_lineage(source, resolve)
              branch !== nothing && branch.size_id == point["size_id"] && branch.dimension == data["candidate_manifold_dimension"]
            end
            length(matches) == 1 || error("Candidate Modular T row lacks its same-size scientific source.")
          end
        end
      end
      function walk(document, active=Set{String}())
        id = String(document["artifact_id"])
        id in active && error("Candidate series parent cycle.")
        active = union(active, Set([id]))
        doc_type = document["artifact_type"]
        if doc_type in ("ground-space-v1", "mes-basis-v1", "mes-basis-v2", "modular-s-v1", "modular-s-v2", "modular-t-v1", "fusion-rules-v1")
          branch = LatticeNumericsHarness.candidate_branch_lineage(document, resolve)
          branch === nothing && error("Candidate series has a legacy or unbound scientific branch.")
          branch.dimension == data["candidate_manifold_dimension"] || error("Candidate series mixes dimensions.")
          branch.size_id in allowed_sizes || error("Candidate series branch belongs to another size.")
          push!(found, branch.ground_space_artifact_id)
        elseif doc_type == "ground-space-series-v1"
          for parent in document["parent_artifacts"]
            parent["artifact_type"] == "ground-space-v1" && walk(resolve(parent), active)
          end
        end
      end
      for parent in artifact["parent_artifacts"]
        walk(resolve(parent))
      end
      found == expected || error("Candidate series ground-space inventory differs from its scientific chains.")
    end
  elseif type in ("ground-space-v1", "mes-basis-v1", "mes-basis-v2", "modular-s-v1", "modular-s-v2", "modular-t-v1", "fusion-rules-v1")
    LatticeNumericsHarness.candidate_branch_lineage(artifact, resolve)
  end
  return true
end

function validate_repository_artifact_closure(
  artifact, repository_root;
  parent_documents = read_parent_documents(artifact, repository_root),
)
  validate_parent_model_identity(artifact, parent_documents)
  validate_candidate_branch_closure(artifact, repository_root)
  artifact_type = String(artifact["artifact_type"])
  if artifact_type == "fusion-rules-v1"
    source_id = artifact["data"]["source_s_artifact_id"]
    if source_id === nothing
      LatticeNumericsHarness.validate_fusion_rules_artifact(artifact)
    else
      haskey(parent_documents, String(source_id)) || error("Fusion rules require their source S parent.")
      validate_direct_parent_schemas(artifact, repository_root; parent_documents = parent_documents)
      LatticeNumericsHarness.validate_fusion_rules_artifact(artifact, parent_documents[String(source_id)])
    end
  elseif artifact_type == "diagnostic-export-manifest-v1"
    validate_export_archive_closure(artifact, repository_root)
  elseif artifact_type == "modular-data-series-v1"
    validate_modular_data_series_artifact(artifact, repository_root; parent_documents = parent_documents)
  elseif artifact_type == "numerical-validation-summary-v1"
    validate_numerical_summary_artifact(artifact, repository_root; parent_documents = parent_documents)
  elseif artifact_type == "numerical-summary-rendering-receipt-v1"
    validate_numerical_summary_rendering_receipt(
      artifact, repository_root; parent_documents = parent_documents,
    )
  end
  return true
end

function run_validator(artifact_argument; repository_root = find_repository_root())
  artifact_path = if isabspath(artifact_argument)
    normpath(artifact_argument)
  else
    normpath(joinpath(repository_root, artifact_argument))
  end
  relative_artifact = relpath(artifact_path, repository_root)
  startswith(relative_artifact, "..") &&
    error("Artifact JSON must be inside the repository workspace.")
  isfile(artifact_path) || error("Artifact JSON does not exist.")
  artifact_path = realpath(artifact_path)
  relative_artifact = relpath(artifact_path, realpath(repository_root))
  (relative_artifact == ".." || startswith(relative_artifact, "../")) &&
    error("Artifact JSON resolves outside the repository through a symbolic link.")

  artifact = JSON3.read(read(artifact_path, String), Dict{String, Any})
  require_keys(
    artifact,
    (
      "schema_version",
      "artifact_type",
      "artifact_id",
      "run_id",
      "model_snapshot_sha256",
      "parent_artifacts",
      "payloads",
      "data",
    ),
    "artifact",
  )
  artifact["schema_version"] == artifact["artifact_type"] ||
    error("schema_version and artifact_type must agree.")
  artifact_registry_path = joinpath(
    repository_root,
    "lattice_numerics",
    "library",
    "common",
    "artifacts",
    "artifact-types.toml",
  )
  artifact_registry = TOML.parsefile(artifact_registry_path)
  registered_types = Dict(
    String(entry["type"]) => String(entry["schema"])
    for entry in get(artifact_registry, "artifacts", Any[])
  )
  artifact_type = String(artifact["artifact_type"])
  haskey(registered_types, artifact_type) ||
    error("Artifact type is not registered: $(artifact_type)")
  registered_schema_path =
    repository_path(repository_root, registered_types[artifact_type])
  isfile(registered_schema_path) ||
    error("Registered artifact schema is missing for $(artifact_type).")
  validate_registered_schema(artifact, registered_schema_path)
  validate_artifact_semantics(artifact; repository_root = repository_root)
  occursin(r"^[0-9a-f]{64}$", String(artifact["model_snapshot_sha256"])) ||
    error("model_snapshot_sha256 is invalid.")

  parent_documents = read_parent_documents(artifact, repository_root)

  payload_roles = Set{String}()
  for payload in artifact["payloads"]
    require_keys(payload, ("role", "path", "media_type", "sha256"), "payload")
    role = String(payload["role"])
    role in payload_roles && error("Duplicate payload role: $(role)")
    push!(payload_roles, role)
    payload_path = require_contained_file(
      repository_root,
      String(payload["path"]),
      "Payload",
    )
    actual_hash = file_sha256(payload_path)
    expected_hash = String(payload["sha256"])
    actual_hash == expected_hash ||
      error("Payload hash mismatch for role $(role).")

    media_type = String(payload["media_type"])
    if media_type in ("application/x-hdf5", "application/x-matlab-data")
      haskey(payload, "datasets") ||
        error("HDF5 payload $(role) must declare datasets.")
      isempty(payload["datasets"]) &&
        error("HDF5 payload $(role) must declare at least one dataset.")
      validate_hdf5_payload(payload_path, payload["datasets"], artifact)
    elseif haskey(payload, "datasets") && !isempty(payload["datasets"])
      error("Only HDF5 payloads may declare HDF5 datasets.")
    end
  end

  validate_repository_artifact_closure(
    artifact, repository_root; parent_documents = parent_documents,
  )

  println(
    "Artifact validation passed: $(artifact["artifact_id"]) " *
    "($(artifact["artifact_type"]))",
  )
end

function run_validator()
  length(ARGS) == 1 || usage_error()
  return run_validator(ARGS[1])
end

if abspath(PROGRAM_FILE) == @__FILE__
  try
    run_validator()
  catch exception
    message = exception isa ErrorException ?
              sprint(showerror, exception) :
              sprint(showerror, exception, catch_backtrace())
    println(stderr, "Error: $(message)")
    exit(1)
  end
end
