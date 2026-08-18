# Validate a typed artifact envelope, payload hashes, and declared HDF5 datasets.

using SHA
using TOML

Base.find_package("JSON3") === nothing && error(
  "JSON3.jl is required in the selected artifact environment.",
)
import JSON3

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

function validate_artifact_semantics(artifact)
  artifact_type = String(artifact["artifact_type"])
  data = artifact["data"]

  if artifact_type == "low-energy-spectrum-v1"
    count = length(data["energies"])
    length(data["residuals"]) == count ||
      error("Spectrum energies and residuals must have equal length.")
    length(data["state_mappings"]) == count ||
      error("Spectrum energies and state mappings must have equal length.")
    issorted(data["energies"]) || error("Spectrum energies must be sorted.")
    sorted_indices = sort([
      Int(mapping["sorted_index"]) for mapping in data["state_mappings"]
    ])
    sorted_indices == collect(0:(count - 1)) ||
      error("Spectrum sorted_index values must be a complete zero-based permutation.")
    discovery_indices = [Int(mapping["discovery_index"]) for mapping in data["state_mappings"]]
    length(unique(discovery_indices)) == count ||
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

function run_validator()
  length(ARGS) == 1 || usage_error()
  repository_root = find_repository_root()
  artifact_argument = ARGS[1]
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
  validate_artifact_semantics(artifact)
  occursin(r"^[0-9a-f]{64}$", String(artifact["model_snapshot_sha256"])) ||
    error("model_snapshot_sha256 is invalid.")

  parent_ids = Set{String}()
  for parent in artifact["parent_artifacts"]
    require_keys(parent, ("artifact_type", "artifact_id", "path", "sha256"), "parent")
    parent_id = String(parent["artifact_id"])
    parent_id in parent_ids && error("Duplicate parent artifact ID: $(parent_id)")
    push!(parent_ids, parent_id)
    occursin(r"^[0-9a-f]{64}$", String(parent["sha256"])) ||
      error("Invalid parent hash for $(parent_id).")
    parent_path = require_contained_file(
      repository_root,
      String(parent["path"]),
      "Parent artifact",
    )
    file_sha256(parent_path) == String(parent["sha256"]) ||
      error("Parent artifact hash mismatch for $(parent_id).")
    parent_document = JSON3.read(read(parent_path, String), Dict{String, Any})
    get(parent_document, "artifact_id", nothing) == parent_id ||
      error("Parent artifact ID mismatch for $(parent_id).")
    get(parent_document, "artifact_type", nothing) == String(parent["artifact_type"]) ||
      error("Parent artifact type mismatch for $(parent_id).")
  end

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

  println(
    "Artifact validation passed: $(artifact["artifact_id"]) " *
    "($(artifact["artifact_type"]))",
  )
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
