module Exporter

using SHA
using JSON3
using TOML
using ..Renderer: canonical_json

export export_diagnostics, validate_export_allowlist, export_manifest_envelope

const FORBIDDEN_NAMES = Set([".DS_Store"])
const FORBIDDEN_SUFFIXES = (".swp", ".swo", ".tmp", "~")
const SCIENTIFIC_ROLES = Set([
  "SOURCE_REPORT", "RENDERED_REPORT", "BLIND_DIAGNOSTIC", "CLAIM_LEDGER",
  "SCIENTIFIC_PAYLOAD", "VALIDATION_RECEIPT", "POST_SEAL_BENCHMARK",
])
const RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"
const RUN_PAYLOAD_PREFIX_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"
const IDENTIFIER_PATTERN = r"^[a-z0-9][a-z0-9._-]*$"

function validate_relative_path(path)
  text = replace(String(path), '\\' => '/')
  startswith(text, '/') && error("Export paths must be relative.")
  components = split(text, '/')
  any(component -> component in ("", ".", ".."), components) &&
    error("Export path contains a forbidden segment: $(text)")
  occursin(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$", text) ||
    error("Export path is not a portable ASCII archive-entry path: $(text)")
  any(component -> component == "__MACOSX", components) &&
    error("Export path contains __MACOSX metadata.")
  basename = last(components)
  basename in FORBIDDEN_NAMES && error("Export path contains operating-system metadata.")
  startswith(basename, "._") && error("Export path contains an AppleDouble file.")
  any(suffix -> endswith(basename, suffix), FORBIDDEN_SUFFIXES) &&
    error("Export path contains a temporary or editor file.")
  return join(components, '/')
end

function validate_run_payload_path(path, label)
  text = validate_relative_path(path)
  occursin(RUN_PAYLOAD_PATTERN, text) ||
    error("$(label) is not a repository-relative run payload path: $(text)")
  return text
end

function validate_run_payload_prefix(path)
  text = validate_relative_path(rstrip(String(path), '/'))
  occursin(RUN_PAYLOAD_PREFIX_PATTERN, text) ||
    error("Export source_repository_prefix is not a run payload directory: $(text)")
  return text
end

function validate_identifier(value, label)
  text = String(value)
  occursin(IDENTIFIER_PATTERN, text) || error("$(label) is not a valid identifier: $(text)")
  return text
end

function reject_symlink_components(root, relative)
  current = root
  for component in split(relative, '/')
    current = joinpath(current, component)
    islink(current) && error("Export refuses a path with a symbolic-link component: $(relative)")
  end
  return true
end

function resolve_output_target(path, label)
  absolute = normpath(abspath(String(path)))
  islink(absolute) && error("$(label) must not be a symbolic link.")
  isdir(absolute) && error("$(label) must be a file path.")
  parent = dirname(absolute)
  suffix = String[]
  while !isdir(parent)
    islink(parent) && error("$(label) has a symbolic-link parent component.")
    ispath(parent) && error("$(label) has a non-directory parent component.")
    next_parent = dirname(parent)
    next_parent == parent && error("$(label) has no existing directory ancestor.")
    pushfirst!(suffix, basename(parent))
    parent = next_parent
  end
  resolved_parent = isempty(suffix) ? realpath(parent) : joinpath(realpath(parent), suffix...)
  return normpath(joinpath(resolved_parent, basename(absolute)))
end

function physical_paths_alias(left, right)
  normpath(String(left)) == normpath(String(right)) && return true
  ispath(left) && ispath(right) && return Base.Filesystem.samefile(left, right)
  return false
end

function reject_physical_collision(output, inputs, label)
  for input in inputs
    physical_paths_alias(output, input) &&
      error("$(label) collides with an allowlisted input: $(output)")
  end
  return output
end

function validate_export_allowlist(source_root, allowlist)
  root = realpath(source_root)
  normalized = sort!(unique(validate_relative_path.(allowlist)))
  isempty(normalized) && error("Export allowlist must contain at least one file.")
  length(normalized) == length(allowlist) || error("Export allowlist contains duplicates.")
  for relative in normalized
    path = joinpath(root, split(relative, '/')...)
    isfile(path) || error("Allowlisted export file does not exist: $(relative)")
    reject_symlink_components(root, relative)
    rel = relpath(realpath(path), root)
    (rel == ".." || startswith(rel, "../")) && error("Export path escapes source root.")
  end
  return normalized
end

function file_sha256(path)
  return open(path, "r") do io
    bytes2hex(sha256(io))
  end
end

function media_type(path)
  lower = lowercase(path)
  endswith(lower, ".json") && return "application/json"
  endswith(lower, ".md") && return "text/markdown"
  endswith(lower, ".toml") && return "application/toml"
  (endswith(lower, ".h5") || endswith(lower, ".hdf5")) && return "application/x-hdf5"
  endswith(lower, ".txt") && return "text/plain"
  endswith(lower, ".png") && return "image/png"
  endswith(lower, ".svg") && return "image/svg+xml"
  error("Export allowlist contains a file with an unsupported media type: $(path)")
end

function repository_path(relative, prefix, mappings)
  if haskey(mappings, relative)
    return validate_relative_path(String(mappings[relative]))
  elseif prefix !== nothing
    normalized_prefix = validate_run_payload_prefix(prefix)
    return validate_relative_path(normalized_prefix * "/" * relative)
  end
  return validate_relative_path(relative)
end

function octal_field(value, width)
  digits = string(value; base = 8)
  ncodeunits(digits) <= width - 1 || error("Tar value exceeds header field.")
  return lpad(digits, width - 1, '0') * "\0"
end

function write_field!(header, range, text)
  bytes = collect(codeunits(String(text)))
  length(bytes) <= length(range) || error("Tar header field is too long.")
  isempty(bytes) && return header
  header[first(range):(first(range) + length(bytes) - 1)] = bytes
  return header
end

function split_tar_path(path)
  ncodeunits(path) <= 100 && return (path, "")
  positions = findall(==('/'), path)
  for position in reverse(positions)
    prefix = path[1:(position - 1)]
    name = path[(position + 1):end]
    ncodeunits(prefix) <= 155 && ncodeunits(name) <= 100 && return (name, prefix)
  end
  error("Export path is too long for deterministic ustar: $(path)")
end

function tar_header(path, size)
  header = fill(UInt8(0), 512)
  name, prefix = split_tar_path(path)
  write_field!(header, 1:100, name)
  write_field!(header, 101:108, octal_field(0o644, 8))
  write_field!(header, 109:116, octal_field(0, 8))
  write_field!(header, 117:124, octal_field(0, 8))
  write_field!(header, 125:136, octal_field(size, 12))
  write_field!(header, 137:148, octal_field(0, 12))
  header[149:156] .= UInt8(' ')
  header[157] = UInt8('0')
  write_field!(header, 258:263, "ustar\0")
  write_field!(header, 264:265, "00")
  write_field!(header, 346:500, prefix)
  checksum = sum(Int(byte) for byte in header)
  checksum_text = lpad(string(checksum; base = 8), 6, '0') * "\0 "
  write_field!(header, 149:156, checksum_text)
  return header
end

function write_tar_entry(io, path, bytes)
  write(io, tar_header(path, length(bytes)))
  write(io, bytes)
  padding = mod(-length(bytes), 512)
  padding == 0 || write(io, fill(UInt8(0), padding))
end

function write_archive_file(path, payloads)
  parent = dirname(abspath(path))
  isdir(parent) || mkpath(parent)
  temporary, io = mktemp(parent)
  try
    for relative in sort!(collect(keys(payloads)))
      write_tar_entry(io, relative, payloads[relative])
    end
    write(io, fill(UInt8(0), 1024))
    flush(io)
    close(io)
    mv(temporary, path; force = true)
  catch
    isopen(io) && close(io)
    ispath(temporary) && rm(temporary; force = true)
    rethrow()
  end
  return path
end

function write_atomic_file(path, bytes)
  parent = dirname(abspath(path))
  isdir(parent) || mkpath(parent)
  temporary, io = mktemp(parent)
  try
    write(io, bytes)
    flush(io)
    close(io)
    mv(temporary, path; force = true)
  catch
    isopen(io) && close(io)
    ispath(temporary) && rm(temporary; force = true)
    rethrow()
  end
  return path
end

function export_diagnostics(
  source_root,
  archive_path;
  allowlist,
  source_report_id,
  source_report_archive_entry_path,
  sealed_paths,
  sealed_sha256,
  scientific_roles,
  source_report_validator,
  source_repository_prefix,
  archive_repository_path,
  portable_manifest_repository_path,
  policy_source_path,
  exporter_source_path,
  source_report_type = "comprehensive-topology-report-v2",
  source_report_path = nothing,
  source_report_sha256 = nothing,
  source_repository_paths = Dict{String, Any}(),
  export_id = "diagnostic-export",
)
  validate_identifier(source_report_id, "Source-report artifact ID")
  String(source_report_type) in (
    "comprehensive-topology-report-v1", "comprehensive-topology-report-v2",
  ) || error("Export source-report artifact type is unsupported.")
  validate_identifier(export_id, "Export artifact ID")
  source_repository_prefix === nothing &&
    error("Export requires an explicit source_repository_prefix.")
  validate_run_payload_prefix(source_repository_prefix)
  isfile(String(exporter_source_path)) || error("Diagnostic exporter source does not exist.")
  isfile(String(policy_source_path)) || error("Diagnostic export policy source does not exist.")
  policy_document = TOML.parsefile(String(policy_source_path))
  policy = get(
    get(policy_document, "policies", Dict()), "diagnostic_export_allowlist_v1", nothing,
  )
  policy isa AbstractDict ||
    error("Diagnostic export policy source lacks diagnostic_export_allowlist_v1.")
  String(get(policy, "policy_version", "")) == "1" ||
    error("Diagnostic export allowlist policy has an unsupported version.")
  String(get(policy, "archive_format", "")) == "ustar" ||
    error("Diagnostic export allowlist policy requires an unsupported archive format.")
  Int(get(policy, "normalized_timestamp", -1)) == 0 ||
    error("Diagnostic export allowlist policy requires an unsupported timestamp.")
  get(policy, "reject_symbolic_links", false) === true ||
    error("Diagnostic export allowlist policy must reject symbolic links.")
  get(policy, "exclude_unsealed_payloads", false) === true ||
    error("Diagnostic export allowlist policy must exclude unsealed payloads.")
  policy_hash = file_sha256(String(policy_source_path))
  files = validate_export_allowlist(source_root, allowlist)
  root = realpath(source_root)
  "export_manifest.json" in files && error("The portable export manifest is exporter-owned.")
  file_set = Set(files)
  normalized_sealed = validate_relative_path.(sealed_paths)
  sealed = Set(normalized_sealed)
  length(sealed) == length(normalized_sealed) ||
    error("Sealed-path declarations contain duplicates.")
  sealed == file_set || error("Sealed-path declarations must exactly equal the export allowlist.")
  sealed_hash_keys = Set(validate_relative_path(String(key)) for key in keys(sealed_sha256))
  sealed_hash_keys == file_set ||
    error("Sealed SHA-256 declarations must exactly cover the export allowlist.")
  role_keys = Set(validate_relative_path(String(key)) for key in keys(scientific_roles))
  role_keys == file_set ||
    error("Scientific-role declarations must exactly cover the export allowlist.")
  repository_override_keys = Set(
    validate_relative_path(String(key)) for key in keys(source_repository_paths)
  )
  issubset(repository_override_keys, file_set) ||
    error("Repository-path mappings contain entries outside the export allowlist.")
  report_entry_path = validate_relative_path(source_report_archive_entry_path)
  report_entry_path in files || error("The source report must be present in the export allowlist.")
  repository_paths = Dict{String, String}(
    relative => repository_path(relative, source_repository_prefix, source_repository_paths)
    for relative in files
  )
  length(unique(values(repository_paths))) == length(repository_paths) ||
    error("Export repository-source paths must be unique.")
  for path in values(repository_paths)
    validate_run_payload_path(path, "Export source path")
  end
  report_path = source_report_path === nothing ?
    repository_paths[report_entry_path] : validate_run_payload_path(
      source_report_path, "Source-report path",
    )
  validate_run_payload_path(report_path, "Source-report path")
  report_path == repository_paths[report_entry_path] ||
    error("Source-report repository path does not match its allowlisted archive entry.")
  archive_repo_path = validate_run_payload_path(archive_repository_path, "Archive path")
  portable_path = validate_run_payload_path(
    portable_manifest_repository_path, "Portable-manifest path",
  )
  archive_repo_path == portable_path &&
    error("Archive and portable-manifest repository paths must differ.")
  basename(portable_path) == "export_manifest.json" ||
    error("Portable-manifest repository path must end in export_manifest.json.")
  dirname(portable_path) == dirname(archive_repo_path) ||
    error("Archive and portable-manifest repository paths must share a directory.")
  portable_path in values(repository_paths) &&
    error("Portable-manifest path collides with an allowlisted source path.")
  archive_repo_path in values(repository_paths) &&
    error("Archive path collides with an allowlisted source path.")
  input_paths = String[
    realpath(joinpath(root, split(relative, '/')...)) for relative in files
  ]
  archive_output = resolve_output_target(archive_path, "Archive output")
  manifest_output = resolve_output_target(
    joinpath(dirname(archive_output), "export_manifest.json"),
    "Portable-manifest sidecar output",
  )
  physical_paths_alias(archive_output, manifest_output) &&
    error("Archive and portable-manifest sidecar outputs collide.")
  reject_physical_collision(archive_output, input_paths, "Archive output")
  reject_physical_collision(manifest_output, input_paths, "Portable-manifest sidecar output")
  entries = Any[]
  payloads = Dict{String, Vector{UInt8}}()
  for relative in files
    path = joinpath(root, split(relative, '/')...)
    bytes = read(path)
    payloads[relative] = bytes
    role = String(scientific_roles[relative])
    role in SCIENTIFIC_ROLES || error("Invalid scientific export role: $(role)")
    (relative == report_entry_path) == (role == "SOURCE_REPORT") ||
      error("Exactly the explicit source-report entry must have SOURCE_REPORT role.")
    digest = bytes2hex(sha256(bytes))
    declared_sealed_digest = String(sealed_sha256[relative])
    occursin(r"^[0-9a-f]{64}$", declared_sealed_digest) ||
      error("Invalid sealed SHA-256 declaration for $(relative).")
    digest == declared_sealed_digest ||
      error("Sealed SHA-256 declaration does not match $(relative).")
    push!(entries, Dict{String, Any}(
      "archive_entry_path" => relative,
      "source_path" => repository_paths[relative],
      "scientific_role" => role,
      "media_type" => media_type(relative),
      "byte_count" => length(bytes),
      "sha256" => digest,
      "sealed" => true,
    ))
  end
  exporter_hash = file_sha256(String(exporter_source_path))
  report_bytes = payloads[report_entry_path]
  computed_report_hash = bytes2hex(sha256(report_bytes))
  report_hash = source_report_sha256 === nothing ? computed_report_hash : String(source_report_sha256)
  report_hash == computed_report_hash || error(
    "Source-report SHA-256 does not match the exported bytes: " *
    "declared=$(report_hash), computed=$(computed_report_hash).",
  )
  report_document = JSON3.read(String(copy(report_bytes)), Dict{String, Any})
  String(get(report_document, "artifact_type", "")) == String(source_report_type) ||
    error("Source-report artifact type does not match the export request.")
  String(get(report_document, "artifact_id", "")) == String(source_report_id) ||
    error("Source-report artifact ID does not match the export request.")
  source_report_validator isa Function ||
    error("Export requires a callable source-report schema/semantic validator.")
  source_report_validator(report_document)
  portable_manifest = Dict{String, Any}(
    "schema_version" => "portable-diagnostic-export-manifest-v1",
    "source_report_id" => String(source_report_id),
    "exporter_source_sha256" => exporter_hash,
    "files" => entries,
  )
  manifest_bytes = collect(codeunits(canonical_json(portable_manifest) * "\n"))
  manifest_hash = bytes2hex(sha256(manifest_bytes))
  payloads["export_manifest.json"] = manifest_bytes
  archive_entries = sort!(collect(keys(payloads)))
  write_archive_file(archive_output, payloads)
  first_hash = file_sha256(archive_output)
  replay_directory = mktempdir()
  replay_path = joinpath(replay_directory, "replay.tar")
  try
    write_archive_file(replay_path, payloads)
    replay_hash = file_sha256(replay_path)
    first_hash == replay_hash || error("Deterministic archive replay was not byte-identical.")
  finally
    rm(replay_directory; recursive = true, force = true)
  end
  write_atomic_file(manifest_output, manifest_bytes)
  manifest = Dict{String, Any}(
    "export_id" => String(export_id),
    "source_report" => Dict{String, Any}(
      "artifact_type" => String(source_report_type), "artifact_id" => String(source_report_id),
      "path" => report_path, "sha256" => report_hash,
    ),
    "exporter" => Dict{String, Any}(
      "implementation_id" => "diagnostic_exporter", "version" => "1",
      "source_sha256" => exporter_hash,
    ),
    "allowlist" => Dict{String, Any}(
      "policy_id" => "diagnostic_export_allowlist_v1", "policy_version" => "1",
      "policy_source_sha256" => policy_hash,
      "allowed_source_paths" => sort!(collect(values(repository_paths))),
      "path_match_semantics" => "exact_repository_relative_path",
    ),
    "portable_manifest" => Dict{String, Any}(
      "archive_entry_path" => "export_manifest.json", "payload_path" => portable_path,
      "media_type" => "application/json", "byte_count" => length(manifest_bytes),
      "sha256" => manifest_hash,
      "content_scope" => "exported_files_only_excluding_manifest_and_archive",
    ),
    "files" => entries,
    "archive" => Dict{String, Any}(
      "path" => archive_repo_path, "media_type" => "application/x-tar",
      "byte_count" => filesize(archive_output), "sha256" => first_hash,
      "entry_count" => length(archive_entries), "entry_paths" => archive_entries,
      "entry_ordering" => "lexicographic_utf8",
      "timestamp_normalization" => Dict(
        "strategy" => "fixed_utc_timestamp", "normalized_timestamp_utc" => "1970-01-01T00:00:00Z",
      ),
      "ownership_normalization" => "uid_gid_zero_no_owner_names",
      "permission_normalization" => "files_0644_directories_0755",
      "contains_portable_manifest" => true,
    ),
    "exclusion_checks" => Dict{String, Any}(
      "ds_store_absent" => true, "macosx_directory_absent" => true,
      "apple_double_absent" => true, "editor_swap_absent" => true,
      "temporary_files_absent" => true, "unsealed_payloads_absent" => true,
      "absolute_paths_absent" => true, "path_traversal_absent" => true,
    ),
    "determinism_receipt" => Dict{String, Any}(
      "exporter_source_sha256" => exporter_hash, "source_report_sha256" => report_hash,
      "portable_manifest_sha256" => manifest_hash, "replay_count" => 2,
      "first_archive_sha256" => first_hash, "replayed_archive_sha256" => first_hash,
      "byte_identical" => true, "entries_sorted" => true, "timestamps_normalized" => true,
      "all_content_hashes_verified" => true, "status" => "PASS",
    ),
  )
  return Dict{String, Any}(
    "manifest" => manifest,
    "portable_manifest" => portable_manifest,
    "portable_manifest_path" => manifest_output,
    "archive_path" => archive_output,
    "archive_sha256" => first_hash,
    "archive_size_bytes" => filesize(archive_output),
  )
end

function validate_manifest_envelope_metadata(metadata)
  unexpected = setdiff(Set(String.(keys(metadata))), Set(["limitations"]))
  isempty(unexpected) || error(
    "Export-manifest envelope metadata may override only limitations; found $(sort!(collect(unexpected))).",
  )
  return true
end

function export_manifest_envelope(result, source_report; metadata = Dict{String, Any}())
  validate_manifest_envelope_metadata(metadata)
  data = result["manifest"]
  exporter = data["exporter"]
  report = data["source_report"]
  portable = data["portable_manifest"]
  String(source_report["artifact_type"]) == String(report["artifact_type"]) ||
    error("Export source-report type differs from the manifest binding.")
  String(source_report["artifact_id"]) == String(report["artifact_id"]) ||
    error("Export source-report ID differs from the manifest binding.")
  return Dict{String, Any}(
    "schema_version" => "diagnostic-export-manifest-v1",
    "artifact_type" => "diagnostic-export-manifest-v1",
    "artifact_id" => String(data["export_id"]),
    "run_id" => String(source_report["run_id"]),
    "producer" => Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => String(exporter["implementation_id"]),
      "component_version" => String(exporter["version"]),
    ),
    "method" => String(source_report["method"]),
    "implementation" => Dict{String, Any}(
      "implementation_id" => String(exporter["implementation_id"]),
      "version" => String(exporter["version"]),
      "source_sha256" => String(exporter["source_sha256"]),
      "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => String(source_report["model_snapshot_sha256"]),
    "parent_artifacts" => Any[Dict{String, Any}(
      "artifact_type" => String(report["artifact_type"]),
      "artifact_id" => String(report["artifact_id"]),
      "path" => String(report["path"]),
      "sha256" => String(report["sha256"]),
    )],
    "numerical_controls" => Any[
      Dict{String, Any}(
        "name" => "export_allowlist",
        "semantic_role" => "operational_stop",
        "value" => data["allowlist"]["allowed_source_paths"],
        "source" => String(data["allowlist"]["policy_id"]),
      ),
      Dict{String, Any}(
        "name" => "archive_timestamp",
        "semantic_role" => "lossless_transform",
        "value" => data["archive"]["timestamp_normalization"]["normalized_timestamp_utc"],
        "units" => "UTC",
        "source" => "diagnostic_export_allowlist_v1",
      ),
    ],
    "status" => "COMPLETED",
    "limitations" => sort!(unique(String.(get(metadata, "limitations", Any[])))),
    "payloads" => Any[Dict{String, Any}(
      "role" => "portable_manifest",
      "path" => String(portable["payload_path"]),
      "media_type" => "application/json",
      "sha256" => String(portable["sha256"]),
    )],
    "data" => data,
  )
end

end
