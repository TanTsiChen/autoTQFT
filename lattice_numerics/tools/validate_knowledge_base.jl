# Validate the tracked and newly added lattice_numerics knowledge graph.

using TOML

const REQUIRED_MODEL_HEADINGS = [
  "## Model metadata",
  "## Lattice and boundary conditions",
  "## Local Hilbert space",
  "## Canonical labels and indexing",
  "## Hamiltonian",
  "## Physical parameters and constraints",
  "## Symmetries and conserved quantities",
  "## Geometry-dependent identities",
  "## Optional candidate topological orders",
  "## Optional benchmark entry points",
  "## Model-level validation invariants",
]

const REQUIRED_WORKFLOW_HEADINGS = [
  "## Purpose",
  "## Applicability",
  "## Required artifacts",
  "## Produced artifacts",
  "## Algorithm stages",
  "## Numerical controls",
  "## Validation gates",
  "## Ambiguity and failure semantics",
  "## Resource model",
  "## Benchmark hook",
  "## Composition examples",
  "## Implementation status",
]

const ALLOWED_WORKFLOW_STATUSES = Set([
  "production",
  "experimental",
  "specification_only",
  "educational",
])

const ROOT_REFERENCE_PATTERN =
  r"lattice_numerics/[A-Za-z0-9_./<>*-]+"

mutable struct JsonCursor
  bytes::Vector{UInt8}
  index::Int
end

function json_error(cursor, message)
  error("JSON parse error at byte $(cursor.index): $(message)")
end

at_end(cursor) = cursor.index > length(cursor.bytes)

function skip_json_space!(cursor)
  while !at_end(cursor) && cursor.bytes[cursor.index] in (0x20, 0x09, 0x0a, 0x0d)
    cursor.index += 1
  end
end

function consume_json_byte!(cursor, expected)
  at_end(cursor) && json_error(cursor, "unexpected end of input")
  cursor.bytes[cursor.index] == expected ||
    json_error(cursor, "expected byte $(Char(expected))")
  cursor.index += 1
end

function parse_json_hex4!(cursor)
  cursor.index + 3 <= length(cursor.bytes) ||
    json_error(cursor, "incomplete Unicode escape")
  digits = String(cursor.bytes[cursor.index:(cursor.index + 3)])
  occursin(r"^[0-9A-Fa-f]{4}$", digits) ||
    json_error(cursor, "invalid Unicode escape")
  cursor.index += 4
  return parse(Int, digits; base = 16)
end

function parse_json_string!(cursor)
  consume_json_byte!(cursor, UInt8('"'))
  output = IOBuffer()
  while !at_end(cursor)
    byte = cursor.bytes[cursor.index]
    cursor.index += 1
    if byte == UInt8('"')
      return String(take!(output))
    elseif byte == UInt8('\\')
      at_end(cursor) && json_error(cursor, "incomplete escape")
      escape = cursor.bytes[cursor.index]
      cursor.index += 1
      if escape == UInt8('"')
        write(output, UInt8('"'))
      elseif escape == UInt8('\\')
        write(output, UInt8('\\'))
      elseif escape == UInt8('/')
        write(output, UInt8('/'))
      elseif escape == UInt8('b')
        write(output, UInt8(0x08))
      elseif escape == UInt8('f')
        write(output, UInt8(0x0c))
      elseif escape == UInt8('n')
        write(output, UInt8('\n'))
      elseif escape == UInt8('r')
        write(output, UInt8('\r'))
      elseif escape == UInt8('t')
        write(output, UInt8('\t'))
      elseif escape == UInt8('u')
        codepoint = parse_json_hex4!(cursor)
        if 0xd800 <= codepoint <= 0xdbff
          cursor.index + 1 <= length(cursor.bytes) ||
            json_error(cursor, "missing low surrogate")
          cursor.bytes[cursor.index] == UInt8('\\') &&
            cursor.bytes[cursor.index + 1] == UInt8('u') ||
            json_error(cursor, "missing low surrogate")
          cursor.index += 2
          low = parse_json_hex4!(cursor)
          0xdc00 <= low <= 0xdfff ||
            json_error(cursor, "invalid low surrogate")
          codepoint = 0x10000 + ((codepoint - 0xd800) << 10) + (low - 0xdc00)
        elseif 0xdc00 <= codepoint <= 0xdfff
          json_error(cursor, "unpaired low surrogate")
        end
        write(output, Char(codepoint))
      else
        json_error(cursor, "invalid escape")
      end
    elseif byte < 0x20
      json_error(cursor, "unescaped control character")
    else
      write(output, byte)
    end
  end
  json_error(cursor, "unterminated string")
end

function parse_json_number!(cursor)
  start = cursor.index
  while !at_end(cursor) &&
        Char(cursor.bytes[cursor.index]) in "-+0123456789.eE"
    cursor.index += 1
  end
  token = String(cursor.bytes[start:(cursor.index - 1)])
  occursin(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$", token) ||
    json_error(cursor, "invalid number")
  if occursin(r"[.eE]", token)
    value = tryparse(Float64, token)
    value === nothing && json_error(cursor, "number is not representable")
    isfinite(value) || json_error(cursor, "non-finite number")
    return value
  end
  value = tryparse(Int64, token)
  value === nothing && json_error(cursor, "integer is not representable")
  return value
end

function parse_json_literal!(cursor, literal, value)
  stop = cursor.index + ncodeunits(literal) - 1
  stop <= length(cursor.bytes) || json_error(cursor, "incomplete literal")
  String(cursor.bytes[cursor.index:stop]) == literal ||
    json_error(cursor, "invalid literal")
  cursor.index = stop + 1
  return value
end

function parse_json_array!(cursor)
  consume_json_byte!(cursor, UInt8('['))
  values = Any[]
  skip_json_space!(cursor)
  if !at_end(cursor) && cursor.bytes[cursor.index] == UInt8(']')
    cursor.index += 1
    return values
  end
  while true
    push!(values, parse_json_value!(cursor))
    skip_json_space!(cursor)
    at_end(cursor) && json_error(cursor, "unterminated array")
    byte = cursor.bytes[cursor.index]
    cursor.index += 1
    byte == UInt8(']') && return values
    byte == UInt8(',') || json_error(cursor, "expected comma or closing bracket")
    skip_json_space!(cursor)
  end
end

function parse_json_object!(cursor)
  consume_json_byte!(cursor, UInt8('{'))
  values = Dict{String, Any}()
  skip_json_space!(cursor)
  if !at_end(cursor) && cursor.bytes[cursor.index] == UInt8('}')
    cursor.index += 1
    return values
  end
  while true
    !at_end(cursor) && cursor.bytes[cursor.index] == UInt8('"') ||
      json_error(cursor, "object key must be a string")
    key = parse_json_string!(cursor)
    haskey(values, key) && json_error(cursor, "duplicate object key $(key)")
    skip_json_space!(cursor)
    consume_json_byte!(cursor, UInt8(':'))
    skip_json_space!(cursor)
    values[key] = parse_json_value!(cursor)
    skip_json_space!(cursor)
    at_end(cursor) && json_error(cursor, "unterminated object")
    byte = cursor.bytes[cursor.index]
    cursor.index += 1
    byte == UInt8('}') && return values
    byte == UInt8(',') || json_error(cursor, "expected comma or closing brace")
    skip_json_space!(cursor)
  end
end

function parse_json_value!(cursor)
  skip_json_space!(cursor)
  at_end(cursor) && json_error(cursor, "expected value")
  byte = cursor.bytes[cursor.index]
  if byte == UInt8('{')
    return parse_json_object!(cursor)
  elseif byte == UInt8('[')
    return parse_json_array!(cursor)
  elseif byte == UInt8('"')
    return parse_json_string!(cursor)
  elseif byte == UInt8('t')
    return parse_json_literal!(cursor, "true", true)
  elseif byte == UInt8('f')
    return parse_json_literal!(cursor, "false", false)
  elseif byte == UInt8('n')
    return parse_json_literal!(cursor, "null", nothing)
  elseif byte == UInt8('-') || UInt8('0') <= byte <= UInt8('9')
    return parse_json_number!(cursor)
  end
  json_error(cursor, "unexpected value")
end

function parse_json_file(path)
  cursor = JsonCursor(read(path), 1)
  value = parse_json_value!(cursor)
  skip_json_space!(cursor)
  at_end(cursor) || json_error(cursor, "trailing content")
  return value
end

function find_repository_root()
  git_command = Sys.which("git")
  git_command === nothing && error("Git is required to locate the repository root.")
  root = strip(
    read(
      pipeline(
        `$git_command -C $(@__DIR__) rev-parse --show-toplevel`,
        stderr = devnull,
      ),
      String,
    ),
  )
  isempty(root) && error("Git returned an empty repository root.")
  isdir(joinpath(root, "lattice_numerics")) ||
    error("The repository root does not contain lattice_numerics.")
  return root
end

function knowledge_files(repository_root)
  git_command = Sys.which("git")
  git_command === nothing && error("Git is required.")
  output = read(
    `$git_command -C $repository_root ls-files --cached --others --exclude-standard -- lattice_numerics`,
    String,
  )
  files = String[]
  for relative_path in split(chomp(output), '\n')
    isempty(relative_path) && continue
    absolute_path = joinpath(repository_root, split(relative_path, '/')...)
    isfile(absolute_path) && push!(files, relative_path)
  end
  return sort!(unique(files))
end

function add_error!(errors, relative_path, message)
  push!(errors, "$(relative_path): $(message)")
end

function parse_all_files(repository_root, files, errors)
  toml_documents = Dict{String, Any}()
  json_documents = Dict{String, Any}()
  for relative_path in files
    absolute_path = joinpath(repository_root, split(relative_path, '/')...)
    if endswith(relative_path, ".toml")
      try
        toml_documents[relative_path] = TOML.parsefile(absolute_path)
      catch exception
        add_error!(errors, relative_path, "invalid TOML: $(sprint(showerror, exception))")
      end
    elseif endswith(relative_path, ".json")
      try
        json_documents[relative_path] = parse_json_file(absolute_path)
      catch exception
        add_error!(errors, relative_path, "invalid JSON: $(sprint(showerror, exception))")
      end
    elseif endswith(relative_path, ".jl")
      try
        Meta.parseall(read(absolute_path, String); filename = relative_path)
      catch exception
        add_error!(errors, relative_path, "invalid Julia syntax: $(sprint(showerror, exception))")
      end
    end
  end
  return toml_documents, json_documents
end

function contains_forbidden_absolute_path(content)
  unix_path = r"(?:^|[\"'`=(:\s])/(?:Users|home|root|private|Volumes|mnt)/[^\s\"'`)]+"m
  windows_path = r"[A-Za-z]:[\\/](?:Users|Documents and Settings)[\\/]"
  return occursin(unix_path, content) || occursin(windows_path, content)
end

function validate_text_policy!(repository_root, files, errors)
  secret_assignment = Regex(
    "(?i)\\b(?:password|api_key|access_token|client_secret)\\b" *
    "\\s*[:=]\\s*[\\\"'][^\\\"']+[\\\"']",
  )
  email_address = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
  for relative_path in files
    extension = lowercase(splitext(relative_path)[2])
    extension in (".md", ".toml", ".json", ".jl") || continue
    content = read(
      joinpath(repository_root, split(relative_path, '/')...),
      String,
    )
    occursin(r"\p{Han}", content) &&
      add_error!(errors, relative_path, "contains Han characters")
    contains_forbidden_absolute_path(content) &&
      add_error!(errors, relative_path, "contains a personal or machine absolute path")
    occursin(secret_assignment, content) &&
      add_error!(errors, relative_path, "contains a credential-like assignment")
    occursin(email_address, content) &&
      add_error!(errors, relative_path, "contains an email address")
    occursin("BEGIN " * "PRIVATE KEY", content) &&
      add_error!(errors, relative_path, "contains private-key material")
  end
end

function trim_reference(reference)
  result = String(reference)
  while !isempty(result) && last(result) in ('.', ',', ';', ':')
    result = chop(result)
  end
  return result
end

function conceptual_reference(reference)
  return occursin(r"[<>*]", reference) || occursin("...", reference) ||
         occursin("stable-id", reference) ||
         occursin("run-id", reference) ||
         startswith(reference, "lattice_numerics/work/") ||
         startswith(reference, "lattice_numerics/resources/local/")
end

function add_resolved_reference!(
  references,
  repository_root,
  known_files,
  source_relative_path,
  candidate,
  errors;
  report_missing = true,
)
  isempty(candidate) && return
  occursin('\\', candidate) && begin
    add_error!(errors, source_relative_path, "reference uses a non-POSIX separator: $(candidate)")
    return
  end
  conceptual_reference(candidate) && return
  any(part -> part == "..", split(candidate, '/')) && begin
    add_error!(errors, source_relative_path, "reference contains a parent segment: $(candidate)")
    return
  end
  normalized = replace(normpath(candidate), '\\' => '/')
  if normalized in known_files
    push!(references, normalized)
    return
  end
  absolute_path = joinpath(repository_root, split(normalized, '/')...)
  if isdir(absolute_path)
    index_path = joinpath(normalized, "INDEX.md")
    index_path in known_files && push!(references, index_path)
    return
  end
  if report_missing && occursin(r"\.(?:md|toml|json|jl)$", normalized)
    add_error!(errors, source_relative_path, "missing repository reference: $(candidate)")
  end
end

function split_json_reference(reference)
  return first(split(String(reference), '#'; limit = 2))
end

function walk_json_refs!(callback, value)
  if value isa AbstractDict
    for (key, child) in value
      key == raw"$ref" && child isa AbstractString && callback(child)
      walk_json_refs!(callback, child)
    end
  elseif value isa AbstractVector
    for child in value
      walk_json_refs!(callback, child)
    end
  end
end

function reference_graph(
  repository_root,
  files,
  json_documents,
  errors,
)
  known_files = Set(files)
  graph = Dict(relative_path => Set{String}() for relative_path in files)
  markdown_link_pattern = r"\[[^\]]*\]\(([^)]+)\)"

  for source_relative_path in files
    extension = lowercase(splitext(source_relative_path)[2])
    extension in (".md", ".toml", ".json", ".jl") || continue
    content = read(
      joinpath(repository_root, split(source_relative_path, '/')...),
      String,
    )
    references = graph[source_relative_path]

    for match in eachmatch(ROOT_REFERENCE_PATTERN, content)
      candidate = trim_reference(match.match)
      add_resolved_reference!(
        references,
        repository_root,
        known_files,
        source_relative_path,
        candidate,
        errors,
      )
    end

    if endswith(source_relative_path, ".md")
      for match in eachmatch(markdown_link_pattern, content)
        target = strip(match.captures[1])
        startswith(target, '<') && endswith(target, '>') &&
          (target = target[2:(end - 1)])
        target = first(split(target, '#'; limit = 2))
        isempty(target) && continue
        any(prefix -> startswith(target, prefix), ("http://", "https://", "mailto:")) && continue
        candidate = if startswith(target, "lattice_numerics/")
          target
        else
          replace(normpath(joinpath(dirname(source_relative_path), target)), '\\' => '/')
        end
        add_resolved_reference!(
          references,
          repository_root,
          known_files,
          source_relative_path,
          candidate,
          errors,
        )
      end
    end

    if haskey(json_documents, source_relative_path)
      walk_json_refs!(json_documents[source_relative_path]) do raw_reference
        any(prefix -> startswith(raw_reference, prefix), ("#", "http://", "https://")) && return
        reference_path = split_json_reference(raw_reference)
        isempty(reference_path) && return
        candidate = replace(
          normpath(joinpath(dirname(source_relative_path), reference_path)),
          '\\' => '/',
        )
        add_resolved_reference!(
          references,
          repository_root,
          known_files,
          source_relative_path,
          candidate,
          errors,
        )
      end
    end

    if basename(source_relative_path) == "manifest.toml"
      sibling = replace(joinpath(dirname(source_relative_path), "workflow.md"), '\\' => '/')
      sibling in known_files && push!(references, sibling)
    elseif basename(source_relative_path) == "workflow.md"
      sibling = replace(joinpath(dirname(source_relative_path), "manifest.toml"), '\\' => '/')
      sibling in known_files && push!(references, sibling)
    end
  end
  return graph
end

function validate_reachability!(files, graph, errors)
  seeds = ["lattice_numerics/README.md", "lattice_numerics/AGENTS.md"]
  known_files = Set(files)
  for seed in seeds
    seed in known_files || add_error!(errors, seed, "required root entry is missing")
  end
  pending = [seed for seed in seeds if seed in known_files]
  reachable = Set{String}()
  while !isempty(pending)
    current = pop!(pending)
    current in reachable && continue
    push!(reachable, current)
    for destination in get(graph, current, Set{String}())
      destination in reachable || push!(pending, destination)
    end
  end
  for relative_path in files
    relative_path in reachable ||
      add_error!(errors, relative_path, "is unreachable from README.md or AGENTS.md")
  end
end

function validate_root_contract!(repository_root, files, errors)
  required = Set([
    "lattice_numerics/README.md",
    "lattice_numerics/AGENTS.md",
  ])
  for relative_path in required
    relative_path in files || add_error!(errors, relative_path, "required file is missing")
  end
  old_basename = join(("agents", "numerics"), "_") * ".md"
  old_entry = "lattice_numerics/" * old_basename
  old_entry in files && add_error!(errors, old_entry, "obsolete entry still exists")
  for relative_path in files
    extension = lowercase(splitext(relative_path)[2])
    extension in (".md", ".toml", ".json", ".jl") || continue
    content = read(
      joinpath(repository_root, split(relative_path, '/')...),
      String,
    )
    relative_path != "lattice_numerics/tools/validate_knowledge_base.jl" &&
      occursin(old_basename, content) &&
      add_error!(errors, relative_path, "references the obsolete agent entry")
  end
end

function validate_models!(repository_root, files, errors)
  models_root = joinpath(repository_root, "lattice_numerics", "models")
  for (directory, _, _) in walkdir(models_root)
    basename(directory) == "methods" &&
      add_error!(errors, relpath(directory, repository_root), "model-owned methods directory is forbidden")
  end

  model_files = sort!(filter(
    path -> occursin(r"^lattice_numerics/models/[^/]+/model\.md$", path),
    files,
  ))
  isempty(model_files) && add_error!(errors, "lattice_numerics/models", "no built-in model documents found")
  forbidden = r"\b(?:Dmax|Lanczos|Krylov|sweep|scheduler|slurm|MES grid)\b"i
  for relative_path in model_files
    content = read(
      joinpath(repository_root, split(relative_path, '/')...),
      String,
    )
    for heading in REQUIRED_MODEL_HEADINGS
      occursin(heading, content) ||
        add_error!(errors, relative_path, "missing model heading: $(heading)")
    end
    occursin(forbidden, content) &&
      add_error!(errors, relative_path, "contains method, optimizer, or resource controls")
    occursin("Boundary condition", content) ||
      add_error!(errors, relative_path, "symmetry table lacks boundary conditions")
    occursin("Parameter condition", content) ||
      add_error!(errors, relative_path, "symmetry table lacks parameter conditions")

    model_directory = dirname(relative_path)
    topology_path = joinpath(model_directory, "topology_candidates.md")
    benchmark_index = joinpath(model_directory, "benchmarks", "INDEX.md")
    replace(topology_path, '\\' => '/') in files ||
      add_error!(errors, relative_path, "separate topology candidate file is missing")
    replace(benchmark_index, '\\' => '/') in files ||
      add_error!(errors, relative_path, "separate benchmark index is missing")
  end
end

function manifest_artifact_types(document, section)
  table = get(document, section, Dict{String, Any}())
  return String.(get(table, "types", Any[]))
end

function dag_has_cycle(stage_ids, dependencies)
  temporary = Set{String}()
  permanent = Set{String}()
  function visit(stage_id)
    stage_id in permanent && return false
    stage_id in temporary && return true
    push!(temporary, stage_id)
    for dependency in get(dependencies, stage_id, String[])
      visit(dependency) && return true
    end
    delete!(temporary, stage_id)
    push!(permanent, stage_id)
    return false
  end
  return any(visit, stage_ids)
end

function indexed_component_ids(repository_root, files)
  component_ids = Set{String}()
  first_column = r"(?m)^\|\s*`([a-z][a-z0-9_]*)`\s*\|"
  for relative_path in files
    basename(relative_path) == "INDEX.md" || continue
    content = read(
      joinpath(repository_root, split(relative_path, '/')...),
      String,
    )
    for match in eachmatch(first_column, content)
      push!(component_ids, match.captures[1])
    end
  end
  return component_ids
end

function validate_workflows!(
  repository_root,
  files,
  toml_documents,
  artifact_types,
  implementation_capabilities,
  errors,
)
  manifest_paths = sort!(filter(path -> basename(path) == "manifest.toml", files))
  workflow_ids = Dict{String, String}()
  components = indexed_component_ids(repository_root, files)

  for relative_path in manifest_paths
    haskey(toml_documents, relative_path) || continue
    document = toml_documents[relative_path]
    required_fields = (
      "schema_version",
      "workflow_id",
      "workflow_version",
      "kind",
      "status",
      "methods",
      "observables",
      "applies_when",
      "requires_artifacts",
      "produces_artifacts",
    )
    for field in required_fields
      haskey(document, field) ||
        add_error!(errors, relative_path, "missing manifest field: $(field)")
    end
    get(document, "schema_version", nothing) == "workflow-manifest-v1" ||
      add_error!(errors, relative_path, "unsupported workflow manifest schema")
    workflow_id = String(get(document, "workflow_id", ""))
    occursin(r"^[a-z][a-z0-9_]*$", workflow_id) ||
      add_error!(errors, relative_path, "invalid workflow_id")
    if haskey(workflow_ids, workflow_id)
      add_error!(errors, relative_path, "duplicate workflow_id also used by $(workflow_ids[workflow_id])")
    else
      workflow_ids[workflow_id] = relative_path
      push!(components, workflow_id)
    end
    status = String(get(document, "status", ""))
    status in ALLOWED_WORKFLOW_STATUSES ||
      add_error!(errors, relative_path, "invalid workflow status: $(status)")
    kind = String(get(document, "kind", ""))
    kind in ("observable", "composite") ||
      add_error!(errors, relative_path, "invalid workflow kind: $(kind)")
    haskey(document, "model_id") &&
      add_error!(errors, relative_path, "workflow applicability must not be selected by model_id")
    applies_when = get(document, "applies_when", Dict{String, Any}())
    (haskey(applies_when, "model_id") || haskey(applies_when, "model_ids")) &&
      add_error!(errors, relative_path, "workflow applicability must not be selected by a model identifier")
    if kind == "composite"
      methods = String.(get(document, "methods", Any[]))
      for method in methods
        method in ("ed", "dmrg") || continue
        known_capabilities = get(
          implementation_capabilities,
          method,
          Set{String}(),
        )
        for capability in String.(get(applies_when, "required_capabilities", Any[]))
          capability in known_capabilities || add_error!(
            errors,
            relative_path,
            "unregistered $(method) implementation capability: $(capability)",
          )
        end
      end
    end

    optional_input_types = String[]
    for entry in get(document, "optional_inputs", Any[])
      append!(optional_input_types, String.(get(entry, "types", Any[])))
    end
    for artifact_type in vcat(
      manifest_artifact_types(document, "requires_artifacts"),
      manifest_artifact_types(document, "produces_artifacts"),
      manifest_artifact_types(document, "optional_produces_artifacts"),
      optional_input_types,
    )
      artifact_type in artifact_types ||
        add_error!(errors, relative_path, "unknown artifact type: $(artifact_type)")
    end

    workflow_path = replace(joinpath(dirname(relative_path), "workflow.md"), '\\' => '/')
    if workflow_path in files
      workflow_content = read(
        joinpath(repository_root, split(workflow_path, '/')...),
        String,
      )
      for heading in REQUIRED_WORKFLOW_HEADINGS
        occursin(heading, workflow_content) ||
          add_error!(errors, workflow_path, "missing workflow heading: $(heading)")
      end
    else
      add_error!(errors, relative_path, "sibling workflow.md is missing")
    end
  end

  for relative_path in manifest_paths
    haskey(toml_documents, relative_path) || continue
    document = toml_documents[relative_path]
    String(get(document, "kind", "")) == "composite" || continue
    stages = get(document, "stages", Any[])
    isempty(stages) && add_error!(errors, relative_path, "composite workflow has no stages")
    stage_ids = String[]
    dependencies = Dict{String, Vector{String}}()
    for raw_stage in stages
      stage_id = String(get(raw_stage, "stage_id", ""))
      component = String(get(raw_stage, "component", ""))
      stage_id in stage_ids &&
        add_error!(errors, relative_path, "duplicate stage_id: $(stage_id)")
      push!(stage_ids, stage_id)
      dependencies[stage_id] = String.(get(raw_stage, "depends_on", Any[]))
      component in components ||
        add_error!(errors, relative_path, "unindexed stage component: $(component)")
    end
    known_stage_ids = Set(stage_ids)
    optional_stage_ids = Set(
      String(get(stage, "stage_id", "")) for stage in stages
      if get(stage, "optional", false) === true
    )
    for optional_input in get(document, "optional_inputs", Any[])
      input_stage = String(get(optional_input, "stage_id", ""))
      input_stage in optional_stage_ids || add_error!(
        errors,
        relative_path,
        "optional input targets a missing or nonoptional stage: $(input_stage)",
      )
      isempty(get(optional_input, "types", Any[])) && add_error!(
        errors,
        relative_path,
        "optional input for $(input_stage) declares no artifact types",
      )
    end
    for (stage_id, stage_dependencies) in dependencies
      for dependency in stage_dependencies
        dependency in known_stage_ids ||
          add_error!(errors, relative_path, "stage $(stage_id) depends on unknown stage $(dependency)")
        dependency == stage_id &&
          add_error!(errors, relative_path, "stage $(stage_id) depends on itself")
      end
    end
    dag_has_cycle(stage_ids, dependencies) &&
      add_error!(errors, relative_path, "workflow stage graph contains a cycle")
  end
end

function validate_json_refs!(
  repository_root,
  relative_path,
  document,
  files,
  errors,
)
  known_files = Set(files)
  walk_json_refs!(document) do raw_reference
    any(prefix -> startswith(raw_reference, prefix), ("#", "http://", "https://")) && return
    reference_path = split_json_reference(raw_reference)
    isempty(reference_path) && return
    candidate = replace(
      normpath(joinpath(dirname(relative_path), reference_path)),
      '\\' => '/',
    )
    candidate in known_files ||
      add_error!(errors, relative_path, "missing JSON schema reference: $(raw_reference)")
  end
end

function validate_artifacts!(
  repository_root,
  files,
  toml_documents,
  json_documents,
  errors,
)
  registry_path =
    "lattice_numerics/library/common/artifacts/artifact-types.toml"
  haskey(toml_documents, registry_path) || begin
    add_error!(errors, registry_path, "artifact registry is missing or invalid")
    return Set{String}()
  end
  registry = toml_documents[registry_path]
  artifact_types = Set{String}()
  for entry in get(registry, "artifacts", Any[])
    artifact_type = String(get(entry, "type", ""))
    schema_path = String(get(entry, "schema", ""))
    artifact_type in artifact_types &&
      add_error!(errors, registry_path, "duplicate artifact type: $(artifact_type)")
    push!(artifact_types, artifact_type)
    schema_path in files ||
      add_error!(errors, registry_path, "missing artifact schema: $(schema_path)")
    if haskey(json_documents, schema_path)
      schema = json_documents[schema_path]
      schema isa AbstractDict ||
        add_error!(errors, schema_path, "JSON schema root must be an object")
      if schema isa AbstractDict && haskey(schema, raw"$id")
        String(schema[raw"$id"]) == schema_path ||
          add_error!(errors, schema_path, "schema \$id does not match its repository path")
      end
      occursin("artifact-base-v1.schema.json", read(
        joinpath(repository_root, split(schema_path, '/')...),
        String,
      )) || add_error!(errors, schema_path, "typed artifact schema does not extend artifact-base-v1")
    end
  end

  for (relative_path, document) in json_documents
    endswith(relative_path, ".schema.json") || continue
    document isa AbstractDict || begin
      add_error!(errors, relative_path, "JSON schema root must be an object")
      continue
    end
    haskey(document, raw"$schema") ||
      add_error!(errors, relative_path, "JSON schema lacks \$schema")
    validate_json_refs!(repository_root, relative_path, document, files, errors)
  end

  base_schema_path =
    "lattice_numerics/library/common/artifacts/schemas/artifact-base-v1.schema.json"
  if haskey(json_documents, base_schema_path)
    required = get(json_documents[base_schema_path], "required", Any[])
    for field in ("model_snapshot_sha256", "parent_artifacts")
      field in required ||
        add_error!(errors, base_schema_path, "base provenance does not require $(field)")
    end
  end
  return artifact_types
end

function collect_key_names!(keys, value)
  if value isa AbstractDict
    for (key, child) in value
      push!(keys, String(key))
      collect_key_names!(keys, child)
    end
  elseif value isa AbstractVector
    for child in value
      collect_key_names!(keys, child)
    end
  end
end

function validate_benchmarks!(files, toml_documents, errors)
  ids = Dict{String, String}()
  for relative_path in files
    occursin("/benchmarks/", relative_path) || continue
    endswith(relative_path, ".toml") || continue
    haskey(toml_documents, relative_path) || continue
    document = toml_documents[relative_path]
    if occursin("/benchmarks/profiles/", relative_path)
      get(document, "schema_version", nothing) == "benchmark-profile-v1" ||
        add_error!(errors, relative_path, "benchmark profile has the wrong schema")
      profile_id = String(get(document, "profile_id", ""))
      isempty(profile_id) && add_error!(errors, relative_path, "benchmark profile lacks profile_id")
      haskey(ids, profile_id) ?
        add_error!(errors, relative_path, "duplicate benchmark ID: $(profile_id)") :
        (ids[profile_id] = relative_path)
      keys = Set{String}()
      collect_key_names!(keys, document)
      for forbidden_key in ("load_policy", "expected", "expected_matrix", "acceptance", "equivalence")
        forbidden_key in keys &&
          add_error!(errors, relative_path, "benchmark profile contains oracle field: $(forbidden_key)")
      end
    elseif occursin("/benchmarks/oracles/", relative_path)
      get(document, "schema_version", nothing) == "benchmark-oracle-v1" ||
        add_error!(errors, relative_path, "benchmark oracle has the wrong schema")
      oracle_id = String(get(document, "oracle_id", ""))
      isempty(oracle_id) && add_error!(errors, relative_path, "benchmark oracle lacks oracle_id")
      haskey(ids, oracle_id) ?
        add_error!(errors, relative_path, "duplicate benchmark ID: $(oracle_id)") :
        (ids[oracle_id] = relative_path)
      get(document, "load_policy", nothing) == "post_seal_only" ||
        add_error!(errors, relative_path, "oracle load_policy must be post_seal_only")
      keys = Set{String}()
      collect_key_names!(keys, document)
      for forbidden_key in ("seed", "optimizer_seed", "Dmax", "sweep_schedule")
        forbidden_key in keys &&
          add_error!(errors, relative_path, "oracle contains solver-control field: $(forbidden_key)")
      end
    else
      add_error!(errors, relative_path, "benchmark TOML must be under profiles/ or oracles/")
    end
  end
end

function validate_implementation_registries!(toml_documents, errors)
  capabilities_by_method = Dict{String, Set{String}}()
  for method in ("common", "ed", "dmrg")
    relative_path =
      "lattice_numerics/library/$(method)/implementations/registry.toml"
    haskey(toml_documents, relative_path) || begin
      add_error!(errors, relative_path, "implementation registry is missing or invalid")
      continue
    end
    document = toml_documents[relative_path]
    get(document, "schema_version", nothing) == "implementation-registry-v1" ||
      add_error!(errors, relative_path, "unsupported implementation registry schema")
    capabilities = Set{String}()
    for entry in get(document, "implementations", Any[])
      capability_id = String(get(entry, "capability_id", ""))
      capability_id in capabilities &&
        add_error!(errors, relative_path, "duplicate capability_id: $(capability_id)")
      push!(capabilities, capability_id)
      String(get(entry, "status", "")) in ALLOWED_WORKFLOW_STATUSES ||
        add_error!(errors, relative_path, "invalid implementation status for $(capability_id)")
      status = String(get(entry, "status", ""))
      entry_point = String(get(entry, "entry_point", ""))
      status == "specification_only" && !isempty(entry_point) &&
        add_error!(errors, relative_path, "specification-only capability $(capability_id) has an entry point")
      status in ("production", "experimental") && isempty(entry_point) &&
        add_error!(errors, relative_path, "callable capability $(capability_id) lacks an entry point")
      isempty(String(get(entry, "smoke_gate", ""))) &&
        add_error!(errors, relative_path, "missing smoke gate for $(capability_id)")
    end
    isempty(capabilities) &&
      add_error!(errors, relative_path, "implementation registry is empty")
    capabilities_by_method[method] = capabilities
  end
  return capabilities_by_method
end

function validate_environment_and_resources!(
  repository_root,
  files,
  toml_documents,
  errors,
)
  registry_path = "lattice_numerics/environments/registry.toml"
  if haskey(toml_documents, registry_path)
    registry = toml_documents[registry_path]
    get(registry, "schema_version", nothing) == "environment-registry-v1" ||
      add_error!(errors, registry_path, "unsupported environment registry schema")
    environment_ids = Set{String}()
    for entry in get(registry, "environments", Any[])
      environment_id = String(get(entry, "id", ""))
      environment_id in environment_ids &&
        add_error!(errors, registry_path, "duplicate environment ID: $(environment_id)")
      push!(environment_ids, environment_id)
      project_path = String(get(entry, "project", ""))
      project_path in files ||
        add_error!(errors, registry_path, "missing environment Project.toml: $(project_path)")
      isempty(get(entry, "capabilities", Any[])) &&
        add_error!(errors, registry_path, "environment $(environment_id) has no capability metadata")
      capabilities = Set(String.(get(entry, "capabilities", Any[])))
      capability_probes = get(entry, "capability_probes", Dict{String, Any}())
      probe_capabilities = Set(String.(keys(capability_probes)))
      capabilities == probe_capabilities || add_error!(
        errors,
        registry_path,
        "environment $(environment_id) capability list and probe map differ",
      )
      for (capability, imports) in capability_probes
        imports isa AbstractVector || add_error!(
          errors,
          registry_path,
          "capability probe $(environment_id).$(capability) must be an import array",
        )
      end
      isempty(get(entry, "smoke_imports", Any[])) &&
        add_error!(errors, registry_path, "environment $(environment_id) lacks smoke imports")
      isempty(String(get(entry, "implementation_status", ""))) &&
        add_error!(errors, registry_path, "environment $(environment_id) lacks implementation status")
    end
    "ed" in environment_ids ||
      add_error!(errors, registry_path, "ED environment is not registered")
  else
    add_error!(errors, registry_path, "environment registry is missing or invalid")
  end

  profile_schema =
    "lattice_numerics/resources/schemas/resource-profile.schema.json"
  if profile_schema in files
    content = read(
      joinpath(repository_root, split(profile_schema, '/')...),
      String,
    )
    for hardcoded_name in (
      "dmrg_project",
      "itensors",
      "itensor_mps",
      "hdf5",
      "json3",
      "cuda_cli",
      "slurm_cli",
    )
      occursin(hardcoded_name, lowercase(content)) &&
        add_error!(errors, profile_schema, "static resource schema hardcodes $(hardcoded_name)")
    end
    occursin("\"hardware\"", content) &&
      add_error!(errors, profile_schema, "static profile embeds dynamic hardware state")
    occursin("\"capabilities\"", content) &&
      add_error!(errors, profile_schema, "static profile embeds dynamic capability state")
  end
  probe_schema = "lattice_numerics/resources/schemas/resource-probe.schema.json"
  probe_schema in files ||
    add_error!(errors, probe_schema, "dynamic resource-probe schema is missing")

  for example in (
    "lattice_numerics/resources/examples/local.profile.toml",
    "lattice_numerics/resources/examples/slurm.profile.toml",
  )
    haskey(toml_documents, example) || continue
    document = toml_documents[example]
    get(document, "schema_version", nothing) == "resource-profile-v2" ||
      add_error!(errors, example, "resource example does not use resource-profile-v2")
    haskey(document, "hardware") &&
      add_error!(errors, example, "static profile example contains dynamic hardware")
    haskey(document, "capabilities") &&
      add_error!(errors, example, "static profile example contains dynamic capabilities")
  end

  for ignored_probe in (
    "lattice_numerics/work/probe",
    "lattice_numerics/resources/local/probe",
  )
    git_command = Sys.which("git")
    ignored = git_command !== nothing && success(
      pipeline(
        `$git_command -C $repository_root check-ignore -q -- $ignored_probe`,
        stdout = devnull,
        stderr = devnull,
      ),
    )
    ignored || add_error!(errors, ignored_probe, "required runtime path is not ignored")
  end
end

function validate_external_model_contract!(repository_root, files, errors)
  required_paths = (
    "lattice_numerics/models/MODEL_SPEC.md",
    "lattice_numerics/library/common/artifacts/schemas/run-manifest-v1.schema.json",
    "lattice_numerics/library/common/artifacts/schemas/model-snapshot-v1.schema.json",
  )
  for relative_path in required_paths
    relative_path in files || continue
    content = read(
      joinpath(repository_root, split(relative_path, '/')...),
      String,
    )
    for source_kind in ("builtin", "repository", "external")
      occursin(source_kind, content) ||
        add_error!(errors, relative_path, "model-source contract omits $(source_kind)")
    end
    occursin("snapshot", lowercase(content)) ||
      add_error!(errors, relative_path, "model-source contract omits snapshot semantics")
    occursin("sha256", lowercase(content)) ||
      add_error!(errors, relative_path, "model-source contract omits content hashing")
  end
end

function run_validator()
  repository_root = find_repository_root()
  errors = String[]
  files = knowledge_files(repository_root)
  isempty(files) && error("No lattice_numerics knowledge files were found.")

  toml_documents, json_documents =
    parse_all_files(repository_root, files, errors)
  validate_root_contract!(repository_root, files, errors)
  validate_text_policy!(repository_root, files, errors)
  graph = reference_graph(repository_root, files, json_documents, errors)
  validate_reachability!(files, graph, errors)
  validate_models!(repository_root, files, errors)
  artifact_types = validate_artifacts!(
    repository_root,
    files,
    toml_documents,
    json_documents,
    errors,
  )
  implementation_capabilities =
    validate_implementation_registries!(toml_documents, errors)
  validate_workflows!(
    repository_root,
    files,
    toml_documents,
    artifact_types,
    implementation_capabilities,
    errors,
  )
  validate_benchmarks!(files, toml_documents, errors)
  validate_environment_and_resources!(
    repository_root,
    files,
    toml_documents,
    errors,
  )
  validate_external_model_contract!(repository_root, files, errors)

  if isempty(errors)
    manifest_count = count(path -> basename(path) == "manifest.toml", files)
    schema_count = count(path -> endswith(path, ".schema.json"), files)
    println(
      "Knowledge-base validation passed: $(length(files)) files, " *
      "$(manifest_count) workflow manifests, $(schema_count) JSON schemas.",
    )
    return
  end

  println(stderr, "Knowledge-base validation failed with $(length(errors)) issue(s):")
  for issue in sort!(unique(errors))
    println(stderr, "- $(issue)")
  end
  exit(1)
end

try
  run_validator()
catch exception
  println(stderr, "Error: $(sprint(showerror, exception, catch_backtrace()))")
  exit(1)
end
