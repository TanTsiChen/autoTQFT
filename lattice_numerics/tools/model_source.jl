module ModelSource

using SHA

include(joinpath(@__DIR__, "model_contract.jl"))
using .ModelContractValidation:
  contract_markdown_references,
  model_contract_issues

export ResolvedModelSource,
  canonical_bundle_sha256,
  discover_contract_dependencies,
  model_source_contract_issues,
  resolve_model_source,
  snapshot_model_source,
  source_metadata

const IDENTIFIER_PATTERN = r"^[a-z0-9][a-z0-9._-]*$"
const REPOSITORY_SOURCE_PATTERN =
  r"^repo://[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"
const SNAPSHOT_MODEL_PATH_PATTERN =
  r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/inputs/model/model\.md$"
const BUNDLE_CONTRACT_PATH_PATTERN =
  r"^lattice_contract/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*\.md$"

struct ResolvedModelSource
  source_kind::String
  model_id::Union{Nothing, String}
  source_uri::Union{Nothing, String}
  opaque_source_id::Union{Nothing, String}
  model_bytes::Vector{UInt8}
end

function normalized_repository_path(relative_path, role)
  relative_path isa AbstractString || error("$(role) must be a string.")
  path = String(relative_path)
  isempty(path) && error("$(role) is empty.")
  startswith(path, '/') && error("$(role) must be repository-relative.")
  occursin('\\', path) && error("$(role) must use POSIX separators.")
  parts = split(path, '/')
  any(part -> part in ("", ".", ".."), parts) &&
    error("$(role) contains a forbidden path segment.")
  replace(normpath(path), '\\' => '/') == path ||
    error("$(role) is not normalized.")
  return path
end

function contained_repository_file(repository_root, relative_path, role)
  normalized = normalized_repository_path(relative_path, role)
  candidate = joinpath(repository_root, split(normalized, '/')...)
  isfile(candidate) || error("$(role) does not exist.")
  root_real = realpath(repository_root)
  candidate_real = realpath(candidate)
  relative_real = relpath(candidate_real, root_real)
  (relative_real == ".." || startswith(relative_real, "../")) &&
    error("$(role) resolves outside the repository through a symbolic link.")
  return candidate_real
end

function builtin_model_paths(repository_root)
  index_relative_path = "lattice_numerics/models/INDEX.md"
  index_path = contained_repository_file(
    repository_root,
    index_relative_path,
    "Built-in model index",
  )
  content = read(index_path, String)
  row_pattern = r"(?m)^\|\s*`([a-z0-9][a-z0-9._-]*)`\s*\|\s*`(lattice_numerics/models/[A-Za-z0-9._/-]+/model\.md)`\s*\|"
  paths = Dict{String, String}()
  for row in eachmatch(row_pattern, content)
    model_id = String(row.captures[1])
    model_path = normalized_repository_path(
      String(row.captures[2]),
      "Built-in model path",
    )
    haskey(paths, model_id) && error("Built-in model index repeats model ID $(model_id).")
    paths[model_id] = model_path
  end
  isempty(paths) && error("Built-in model index contains no model rows.")
  return paths
end

function validate_optional_identifier(value, role)
  value === nothing && return nothing
  text = String(value)
  occursin(IDENTIFIER_PATTERN, text) || error("$(role) is invalid.")
  return text
end

function resolve_model_source(
  repository_root;
  kind,
  model_id = nothing,
  source_uri = nothing,
  external_path = nothing,
  opaque_source_id = nothing,
)
  source_kind = String(kind)
  source_kind in ("builtin", "repository", "external") ||
    error("Unsupported model source kind: $(source_kind).")
  normalized_model_id = validate_optional_identifier(model_id, "Model ID")
  normalized_opaque_id =
    validate_optional_identifier(opaque_source_id, "Opaque source ID")

  if source_kind == "builtin"
    normalized_model_id === nothing && error("A built-in source requires model_id.")
    source_uri === nothing || error("A built-in source must not provide source_uri.")
    external_path === nothing || error("A built-in source must not provide external_path.")
    normalized_opaque_id === nothing ||
      error("A built-in source must not provide opaque_source_id.")
    paths = builtin_model_paths(repository_root)
    haskey(paths, normalized_model_id) || error("Unknown built-in model ID.")
    model_path = contained_repository_file(
      repository_root,
      paths[normalized_model_id],
      "Built-in model source",
    )
    return ResolvedModelSource(
      source_kind,
      normalized_model_id,
      nothing,
      nothing,
      read(model_path),
    )
  elseif source_kind == "repository"
    source_uri === nothing && error("A repository source requires source_uri.")
    external_path === nothing || error("A repository source must not provide external_path.")
    normalized_opaque_id === nothing ||
      error("A repository source must not provide opaque_source_id.")
    uri = String(source_uri)
    occursin(REPOSITORY_SOURCE_PATTERN, uri) ||
      error("Repository source URI is not normalized.")
    relative_path = uri[(length("repo://") + 1):end]
    model_path = contained_repository_file(
      repository_root,
      relative_path,
      "Repository model source",
    )
    return ResolvedModelSource(
      source_kind,
      normalized_model_id,
      uri,
      nothing,
      read(model_path),
    )
  end

  normalized_model_id === nothing || error("An external source must not provide model_id.")
  source_uri === nothing || error("An external source must not provide source_uri.")
  external_path === nothing && error("An external source requires a runtime path.")
  isfile(external_path) || error("External model source does not exist or is not a file.")
  return ResolvedModelSource(
    source_kind,
    nothing,
    nothing,
    normalized_opaque_id,
    read(external_path),
  )
end

function source_metadata(source::ResolvedModelSource)
  metadata = Dict{String, Any}("source_kind" => source.source_kind)
  source.model_id === nothing || (metadata["model_id"] = source.model_id)
  source.source_uri === nothing || (metadata["source_uri"] = source.source_uri)
  source.opaque_source_id === nothing ||
    (metadata["opaque_source_id"] = source.opaque_source_id)
  return metadata
end

function discover_contract_dependencies(model_bytes::AbstractVector{UInt8})
  text = String(copy(model_bytes))
  isvalid(text) || error("Model source is not valid UTF-8 Markdown.")
  dependencies = Set{String}()
  for reference in contract_markdown_references(text)
    path = normalized_repository_path(reference, "Contract dependency path")
    occursin(BUNDLE_CONTRACT_PATH_PATTERN, path) ||
      error("Contract dependency path is invalid.")
    push!(dependencies, path)
  end
  return sort!(collect(dependencies))
end

function model_source_contract_issues(model_bytes, known_contract_paths)
  text = String(copy(model_bytes))
  isvalid(text) || error("Model source is not valid UTF-8 Markdown.")
  return model_contract_issues(text, Set(String.(known_contract_paths)))
end

function bundle_entry(entry)
  entry isa AbstractDict || error("Snapshot-file entry must be an object.")
  haskey(entry, "bundle_path") || error("Snapshot-file entry lacks bundle_path.")
  haskey(entry, "sha256") || error("Snapshot-file entry lacks sha256.")
  path = normalized_repository_path(entry["bundle_path"], "Bundle path")
  (path == "model.md" || occursin(BUNDLE_CONTRACT_PATH_PATTERN, path)) ||
    error("Bundle path is outside the model snapshot vocabulary.")
  digest = String(entry["sha256"])
  occursin(r"^[0-9a-f]{64}$", digest) ||
    error("Snapshot-file SHA-256 is invalid.")
  return path, digest
end

function canonical_bundle_sha256(entries)
  normalized = Tuple{String, String}[]
  paths = Set{String}()
  for entry in entries
    path, digest = bundle_entry(entry)
    path in paths && error("Snapshot-file list repeats bundle path $(path).")
    push!(paths, path)
    push!(normalized, (path, digest))
  end
  isempty(normalized) && error("Snapshot-file list is empty.")
  sort!(normalized; by = first)
  manifest = join(["$(digest)  $(path)\n" for (path, digest) in normalized])
  return bytes2hex(sha256(codeunits(manifest)))
end

function validated_snapshot_path(snapshot_path)
  path = normalized_repository_path(snapshot_path, "Snapshot model path")
  occursin(SNAPSHOT_MODEL_PATH_PATTERN, path) ||
    error("Snapshot model path is outside the required run inputs/model layout.")
  return path
end

function write_snapshot_file(root, bundle_path, bytes)
  destination = joinpath(root, split(bundle_path, '/')...)
  mkpath(dirname(destination))
  open(destination, "w") do io
    write(io, bytes)
  end
  return destination
end

function snapshot_destination(repository_root, snapshot_path)
  current = repository_root
  for component in split(dirname(snapshot_path), '/')
    current = joinpath(current, component)
    islink(current) &&
      error("Snapshot destination traverses a symbolic link.")
    ispath(current) && !isdir(current) &&
      error("Snapshot destination parent is not a directory.")
  end
  return joinpath(repository_root, split(snapshot_path, '/')...)
end

function snapshot_model_source(
  repository_root,
  source::ResolvedModelSource,
  snapshot_path,
)
  normalized_snapshot_path = validated_snapshot_path(snapshot_path)
  dependency_paths = discover_contract_dependencies(source.model_bytes)

  source_files = Pair{String, Vector{UInt8}}["model.md" => copy(source.model_bytes)]
  for dependency_path in dependency_paths
    dependency_file = contained_repository_file(
      repository_root,
      dependency_path,
      "Contract dependency",
    )
    push!(source_files, dependency_path => read(dependency_file))
  end
  contract_issues = model_source_contract_issues(
    source.model_bytes,
    dependency_paths,
  )
  isempty(contract_issues) || error(
    "Model source violates MODEL_SPEC.md: " * join(contract_issues, "; "),
  )

  snapshot_files = Any[
    Dict{String, Any}(
      "bundle_path" => bundle_path,
      "sha256" => bytes2hex(sha256(bytes)),
    )
    for (bundle_path, bytes) in source_files
  ]
  sort!(snapshot_files; by = entry -> String(entry["bundle_path"]))
  bundle_sha256 = canonical_bundle_sha256(snapshot_files)
  normalized_sha256 = only(
    String(entry["sha256"])
    for entry in snapshot_files if entry["bundle_path"] == "model.md"
  )

  snapshot_absolute_path =
    snapshot_destination(repository_root, normalized_snapshot_path)
  snapshot_root = dirname(snapshot_absolute_path)
  ispath(snapshot_root) && error("Snapshot model directory already exists.")
  snapshot_parent = dirname(snapshot_root)
  mkpath(snapshot_parent)
  staging_root = mktempdir(snapshot_parent; prefix = ".model-snapshot-")
  moved = false
  try
    for (bundle_path, bytes) in source_files
      written_path = write_snapshot_file(staging_root, bundle_path, bytes)
      bytes2hex(sha256(read(written_path))) == bytes2hex(sha256(bytes)) ||
        error("Snapshot copy failed SHA-256 readback.")
    end
    mv(staging_root, snapshot_root)
    moved = true
  finally
    !moved && isdir(staging_root) && rm(staging_root; recursive = true)
  end

  result = source_metadata(source)
  result["snapshot_path"] = normalized_snapshot_path
  result["normalized_sha256"] = normalized_sha256
  result["snapshot_files"] = snapshot_files
  result["bundle_sha256"] = bundle_sha256
  return result
end

end
