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

const ALLOWED_WORKFLOW_MANIFEST_SCHEMAS = Set([
  "workflow-manifest-v1",
  "workflow-manifest-v2",
])

const ALLOWED_MODULAR_ROUTES = Set([
  "ORDER_6_MAPPING_CLASS_COMPOSITE",
  "ORDER_4_MODULAR_S",
  "TWO_CUT_MODULAR_S",
  "THREE_CUT_MODULAR_S",
  "MAPPING_CLASS_WITHOUT_MES",
  "UNRESOLVED",
])

const DIAGNOSTIC_CRITERION_STATUSES = Set([
  "PASS",
  "FAIL",
  "REPORTED",
  "INSUFFICIENT_DATA",
  "NOT_EVALUATED",
  "NOT_APPLICABLE",
  "UNRESOLVED",
])

const DIAGNOSTIC_CRITERION_TYPES = Set([
  "STRUCTURAL",
  "NUMERICAL_QUALITY",
  "EVIDENCE_AVAILABILITY",
  "DESCRIPTIVE",
  "INTERPRETATION",
  "BENCHMARK",
  "REPRODUCIBILITY",
])

const DIAGNOSTIC_THRESHOLD_ORIGINS = Set([
  "GENERIC_POLICY",
  "WORKFLOW_CONFIGURATION",
  "USER_REQUEST",
  "DERIVED_FROM_UNCERTAINTY",
  "MODEL_BENCHMARK_ORACLE",
  "EXACT_IDENTITY",
  "NONE",
])

const DIAGNOSTIC_SUITE_COMPARISON_MODES = Set([
  "POLICY_DEFINED",
  "COUNT_OR_SCOPE_REQUIREMENT",
  "REGISTERED_RULE",
  "ORACLE_DEFINED",
  "EXACT_MATCH",
  "NONE",
])

const REQUIRED_DIAGNOSTIC_SUITES = Set([
  "model_input",
  "single_particle_band",
  "ed_execution",
  "spectrum_per_size",
  "spectrum_cross_size",
  "local_indistinguishability",
  "boundary_twist_flow",
  "entanglement_entropy",
  "mes",
  "modular_s",
  "modular_t",
  "tee",
  "benchmark_comparison",
  "reproducibility",
])

const REQUIRED_DIAGNOSTIC_CLAIMS = Set([
  "claim.finite_size_isolated_ground_multiplet",
  "claim.cross_size_ground_space_stable",
  "claim.thermodynamic_splitting_vanishes",
  "claim.thermodynamic_gap_nonzero",
  "claim.local_indistinguishability_established",
  "claim.boundary_twist_multiplet_isolated",
  "claim.mes_complete",
  "claim.modular_s_constructed",
  "claim.modular_s_finite_size_acceptable",
  "claim.fusion_ring_numerically_supported",
  "claim.modular_t_uniquely_identified",
  "claim.tee_directly_measured",
  "claim.tee_inferred",
  "claim.intrinsic_topological_order_supported",
  "claim.topological_order_uniquely_identified",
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
    schema_version = String(get(document, "schema_version", ""))
    schema_version in ALLOWED_WORKFLOW_MANIFEST_SCHEMAS ||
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
    schema_version == "workflow-manifest-v1" && haskey(document, "route_groups") &&
      add_error!(errors, relative_path, "conditional route groups require workflow-manifest-v2")
    schema_version == "workflow-manifest-v2" && kind != "composite" &&
      add_error!(errors, relative_path, "workflow-manifest-v2 is reserved for conditional composites")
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
      manifest_artifact_types(document, "optional_requires_artifacts"),
      manifest_artifact_types(document, "produces_artifacts"),
      manifest_artifact_types(document, "optional_produces_artifacts"),
      optional_input_types,
    )
      artifact_type in artifact_types ||
        add_error!(errors, relative_path, "unknown artifact type: $(artifact_type)")
    end
    for route_group in get(document, "route_groups", Any[])
      selector_artifact_type = String(get(route_group, "selector_artifact_type", ""))
      selector_artifact_type in artifact_types || add_error!(
        errors,
        relative_path,
        "unknown route selector artifact type: $(selector_artifact_type)",
      )
      for branch in get(route_group, "branches", Any[])
        for artifact_type in String.(get(branch, "expected_artifacts", Any[]))
          artifact_type in artifact_types || add_error!(
            errors,
            relative_path,
            "unknown conditional artifact type: $(artifact_type)",
          )
        end
      end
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
    schema_version = String(get(document, "schema_version", ""))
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
    route_groups = get(document, "route_groups", Any[])
    schema_version == "workflow-manifest-v2" && isempty(route_groups) &&
      add_error!(errors, relative_path, "workflow-manifest-v2 composite has no route groups")
    route_group_ids = String[]
    conditional_outputs = union(
      Set(manifest_artifact_types(document, "produces_artifacts")),
      Set(manifest_artifact_types(document, "optional_produces_artifacts")),
    )
    augmented_dependencies = Dict{String, Vector{String}}(
      stage_id => copy(stage_dependencies)
      for (stage_id, stage_dependencies) in dependencies
    )
    for route_group in route_groups
      route_group_id = String(get(route_group, "route_group_id", ""))
      occursin(r"^[a-z][a-z0-9_]*$", route_group_id) ||
        add_error!(errors, relative_path, "invalid route_group_id: $(route_group_id)")
      route_group_id in route_group_ids &&
        add_error!(errors, relative_path, "duplicate route_group_id: $(route_group_id)")
      route_group_id in stage_ids &&
        add_error!(errors, relative_path, "route_group_id conflicts with a stage_id: $(route_group_id)")
      push!(route_group_ids, route_group_id)
      selector_stage_id = String(get(route_group, "selector_stage_id", ""))
      selector_stage_id in known_stage_ids || add_error!(
        errors,
        relative_path,
        "route group $(route_group_id) has an unknown selector stage: $(selector_stage_id)",
      )
      String(get(route_group, "selector_artifact_type", "")) == "modular-route-v1" ||
        add_error!(errors, relative_path, "route group $(route_group_id) must select from modular-route-v1")
      selector_artifact_type = String(get(route_group, "selector_artifact_type", ""))
      matching_selector_stages = filter(
        stage -> String(get(stage, "stage_id", "")) == selector_stage_id,
        stages,
      )
      if length(matching_selector_stages) == 1
        selector_component = String(get(only(matching_selector_stages), "component", ""))
        if haskey(workflow_ids, selector_component)
          selector_document = toml_documents[workflow_ids[selector_component]]
          selector_outputs = union(
            Set(manifest_artifact_types(selector_document, "produces_artifacts")),
            Set(manifest_artifact_types(selector_document, "optional_produces_artifacts")),
          )
          selector_artifact_type in selector_outputs || add_error!(
            errors,
            relative_path,
            "route selector component $(selector_component) does not produce $(selector_artifact_type)",
          )
        end
      end
      String(get(route_group, "selector_field", "")) == "route" ||
        add_error!(errors, relative_path, "route group $(route_group_id) must select the route field")
      get(route_group, "exactly_one_when_selected", false) === true ||
        add_error!(errors, relative_path, "route group $(route_group_id) must be mutually exclusive")
      unresolved_values = String.(get(route_group, "unresolved_values", Any[]))
      isempty(unresolved_values) &&
        add_error!(errors, relative_path, "route group $(route_group_id) declares no unresolved value")
      length(unique(unresolved_values)) == length(unresolved_values) ||
        add_error!(errors, relative_path, "route group $(route_group_id) repeats an unresolved value")
      for route_value in unresolved_values
        route_value in ALLOWED_MODULAR_ROUTES ||
          add_error!(errors, relative_path, "unknown unresolved route value: $(route_value)")
      end
      Set(unresolved_values) == Set(["UNRESOLVED"]) ||
        add_error!(errors, relative_path, "Modular route groups must reserve only UNRESOLVED as branchless")
      branches = get(route_group, "branches", Any[])
      isempty(branches) &&
        add_error!(errors, relative_path, "route group $(route_group_id) has no branches")
      branch_values = String[]
      branch_dependencies = Set{String}()
      for branch in branches
        route_value = String(get(branch, "route_value", ""))
        route_value in branch_values &&
          add_error!(errors, relative_path, "route group $(route_group_id) repeats route $(route_value)")
        push!(branch_values, route_value)
        route_value in ALLOWED_MODULAR_ROUTES ||
          add_error!(errors, relative_path, "unknown modular route value: $(route_value)")
        route_value in unresolved_values &&
          add_error!(errors, relative_path, "unresolved route $(route_value) cannot have a branch")
        component = String(get(branch, "component", ""))
        component in components || add_error!(
          errors,
          relative_path,
          "unindexed route component: $(component)",
        )
        expected_artifacts = Set(String.(get(branch, "expected_artifacts", Any[])))
        isempty(expected_artifacts) &&
          add_error!(errors, relative_path, "route $(route_value) declares no expected artifacts")
        issubset(expected_artifacts, conditional_outputs) || add_error!(
          errors,
          relative_path,
          "route $(route_value) expects undeclared output artifacts",
        )
        if haskey(workflow_ids, component)
          component_document = toml_documents[workflow_ids[component]]
          component_outputs = union(
            Set(manifest_artifact_types(component_document, "produces_artifacts")),
            Set(manifest_artifact_types(component_document, "optional_produces_artifacts")),
          )
          isempty(intersect(expected_artifacts, component_outputs)) && add_error!(
            errors,
            relative_path,
            "route $(route_value) expected artifacts do not include an output of $(component)",
          )
        end
        route_value in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S") &&
          !("modular-s-v1" in expected_artifacts) &&
          add_error!(errors, relative_path, "route $(route_value) omits modular-s-v1")
        route_value in ("ORDER_6_MAPPING_CLASS_COMPOSITE", "MAPPING_CLASS_WITHOUT_MES") &&
          !("mapping-class-operator-v1" in expected_artifacts) &&
          add_error!(errors, relative_path, "route $(route_value) omits mapping-class-operator-v1")
        for dependency in String.(get(branch, "depends_on", Any[]))
          dependency in known_stage_ids || add_error!(
            errors,
            relative_path,
            "route $(route_value) depends on unknown stage $(dependency)",
          )
          push!(branch_dependencies, dependency)
        end
        selector_stage_id in String.(get(branch, "depends_on", Any[])) ||
          add_error!(errors, relative_path, "route $(route_value) does not depend on its selector stage")
      end
      length(unique(branch_values)) == length(branch_values) ||
        add_error!(errors, relative_path, "route group $(route_group_id) has duplicate branch values")
      Set(branch_values) == setdiff(ALLOWED_MODULAR_ROUTES, Set(unresolved_values)) ||
        add_error!(errors, relative_path, "route group $(route_group_id) does not cover every selected route")
      augmented_dependencies[route_group_id] = sort!(collect(branch_dependencies))
    end
    known_route_groups = Set(route_group_ids)
    for stage in stages
      stage_id = String(get(stage, "stage_id", ""))
      route_dependencies = String.(get(stage, "depends_on_route_groups", Any[]))
      schema_version == "workflow-manifest-v1" && !isempty(route_dependencies) &&
        add_error!(errors, relative_path, "route dependencies require workflow-manifest-v2")
      for route_group_id in route_dependencies
        route_group_id in known_route_groups || add_error!(
          errors,
          relative_path,
          "stage $(stage_id) depends on unknown route group $(route_group_id)",
        )
        push!(augmented_dependencies[stage_id], route_group_id)
      end
    end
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
    augmented_ids = vcat(stage_ids, route_group_ids)
    dag_has_cycle(augmented_ids, augmented_dependencies) &&
      add_error!(errors, relative_path, "workflow conditional graph contains a cycle")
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

function diagnostic_field(document, names, default = nothing)
  for name in names
    haskey(document, name) && return document[name]
  end
  return default
end

function validate_diagnostic_registries!(
  files,
  toml_documents,
  artifact_types,
  errors,
)
  diagnostics_root = "lattice_numerics/library/common/diagnostics"
  registry_path = "$(diagnostics_root)/criterion_registry.toml"
  claim_registry_path = "$(diagnostics_root)/claim_registry.toml"
  required_contracts = (
    "$(diagnostics_root)/INDEX.md",
    "$(diagnostics_root)/criterion_contract.md",
    "$(diagnostics_root)/report_contract.md",
    registry_path,
    claim_registry_path,
  )
  for path in required_contracts
    path in files || add_error!(errors, path, "required diagnostic contract is missing")
  end
  haskey(toml_documents, registry_path) || begin
    add_error!(errors, registry_path, "criterion registry is missing or invalid")
    return
  end

  registry = toml_documents[registry_path]
  get(registry, "schema_version", nothing) == "criterion-registry-v1" ||
    add_error!(errors, registry_path, "unsupported criterion registry schema")
  declared_statuses = Set(String.(get(registry, "statuses", get(registry, "status_values", Any[]))))
  declared_statuses == DIAGNOSTIC_CRITERION_STATUSES || add_error!(
    errors,
    registry_path,
    "criterion registry must declare the complete seven-status vocabulary",
  )
  declared_types = Set(String.(get(registry, "criterion_types", Any[])))
  declared_types == DIAGNOSTIC_CRITERION_TYPES || add_error!(
    errors,
    registry_path,
    "criterion registry must declare the complete criterion-type vocabulary",
  )

  criteria_by_id = Dict{String, Any}()
  registry_suite_members = Dict{String, Set{String}}()
  for entry in get(registry, "criteria", Any[])
    criterion_id = String(get(entry, "criterion_id", ""))
    occursin(r"^[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+$", criterion_id) ||
      add_error!(errors, registry_path, "invalid criterion_id: $(criterion_id)")
    haskey(criteria_by_id, criterion_id) &&
      add_error!(errors, registry_path, "duplicate criterion_id: $(criterion_id)")
    criteria_by_id[criterion_id] = entry
    version = String(diagnostic_field(entry, ("criterion_version", "version"), ""))
    isempty(version) && add_error!(errors, registry_path, "criterion $(criterion_id) lacks a version")
    suite_id = String(get(entry, "suite_id", ""))
    suite_id in REQUIRED_DIAGNOSTIC_SUITES ||
      add_error!(errors, registry_path, "criterion $(criterion_id) has an unknown suite")
    push!(get!(registry_suite_members, suite_id, Set{String}()), criterion_id)
    criterion_type = String(get(entry, "criterion_type", ""))
    criterion_type in DIAGNOSTIC_CRITERION_TYPES ||
      add_error!(errors, registry_path, "criterion $(criterion_id) has an invalid type")
    phase = String(diagnostic_field(entry, ("evaluation_phase", "phase"), ""))
    phase in ("blind", "post_seal") ||
      add_error!(errors, registry_path, "criterion $(criterion_id) has an invalid phase")
    suite_id == "benchmark_comparison" && phase != "post_seal" &&
      add_error!(errors, registry_path, "benchmark criterion $(criterion_id) is not post-seal")
    suite_id != "benchmark_comparison" && phase != "blind" &&
      add_error!(errors, registry_path, "blind criterion $(criterion_id) is not in the blind phase")
  end
  isempty(criteria_by_id) && add_error!(errors, registry_path, "criterion registry is empty")

  registered_suite_metadata = Dict{String, Any}()
  for suite in get(registry, "suites", Any[])
    suite_id = String(get(suite, "suite_id", ""))
    haskey(registered_suite_metadata, suite_id) &&
      add_error!(errors, registry_path, "duplicate suite metadata: $(suite_id)")
    registered_suite_metadata[suite_id] = suite
    expected_path = "$(diagnostics_root)/suites/$(suite_id).toml"
    String(get(suite, "path", "")) == expected_path ||
      add_error!(errors, registry_path, "suite $(suite_id) has an incorrect path")
    expected_path in files ||
      add_error!(errors, registry_path, "suite $(suite_id) path does not resolve")
    isempty(String(get(suite, "suite_version", ""))) &&
      add_error!(errors, registry_path, "suite $(suite_id) lacks a version")
    occursin(r"^[a-z][a-z0-9_]*$", String(get(suite, "observable_id", ""))) ||
      add_error!(errors, registry_path, "suite $(suite_id) has an invalid observable_id")
    String(get(suite, "phase", "")) in ("blind", "post_seal") ||
      add_error!(errors, registry_path, "suite $(suite_id) has an invalid phase")
    Int(get(suite, "criterion_count", -1)) ==
      length(get(registry_suite_members, suite_id, Set{String}())) ||
      add_error!(errors, registry_path, "suite $(suite_id) metadata count is incorrect")
  end
  Set(keys(registered_suite_metadata)) == REQUIRED_DIAGNOSTIC_SUITES ||
    add_error!(errors, registry_path, "central suite metadata is incomplete")

  policy_registry_path =
    "lattice_numerics/library/common/conventions/numerical-policies.toml"
  policy_ids = haskey(toml_documents, policy_registry_path) ?
    Set(String.(keys(get(toml_documents[policy_registry_path], "policies", Dict{String, Any}())))) :
    Set{String}()
  reserved_policy_ids = Set([
    "none",
    "exact_identity",
    "workflow_configuration",
    "user_request",
    "derived_from_uncertainty",
    "model_benchmark_oracle",
    "selected_oracle",
    "benchmark_firewall_v1",
    "data_requirement",
    "reproducibility_contract_v1",
  ])

  suite_paths = sort!(filter(
    path -> startswith(path, "$(diagnostics_root)/suites/") && endswith(path, ".toml"),
    files,
  ))
  discovered_suite_ids = Set{String}()
  seen_suite_criteria = Dict{String, String}()
  for suite_path in suite_paths
    haskey(toml_documents, suite_path) || continue
    suite = toml_documents[suite_path]
    get(suite, "schema_version", nothing) == "criterion-suite-v1" ||
      add_error!(errors, suite_path, "unsupported criterion suite schema")
    suite_id = String(get(suite, "suite_id", ""))
    push!(discovered_suite_ids, suite_id)
    basename(suite_path) == "$(suite_id).toml" ||
      add_error!(errors, suite_path, "suite filename does not match suite_id")
    suite_id in REQUIRED_DIAGNOSTIC_SUITES ||
      add_error!(errors, suite_path, "unknown diagnostic suite")
    suite_phase = String(diagnostic_field(suite, ("evaluation_phase", "phase"), ""))
    suite_phase in ("blind", "post_seal") ||
      add_error!(errors, suite_path, "invalid suite phase")
    entries = get(suite, "criteria", Any[])
    Int(get(suite, "criterion_count", -1)) == length(entries) ||
      add_error!(errors, suite_path, "criterion_count does not match emitted entries")
    local_ids = Set{String}()
    if haskey(registered_suite_metadata, suite_id)
      metadata = registered_suite_metadata[suite_id]
      for key in ("suite_version", "observable_id", "phase", "criterion_count")
        string(get(suite, key, "")) == string(get(metadata, key, "")) ||
          add_error!(errors, suite_path, "suite $(suite_id) metadata differs at $(key)")
      end
    end
    suite_id == "benchmark_comparison" && suite_phase != "post_seal" &&
      add_error!(errors, suite_path, "benchmark suite must be post-seal")
    suite_id != "benchmark_comparison" && suite_phase != "blind" &&
      add_error!(errors, suite_path, "non-benchmark suite must be blind")
    for entry in entries
      criterion_id = entry isa AbstractString ? String(entry) : String(get(entry, "criterion_id", ""))
      criterion_id in local_ids &&
        add_error!(errors, suite_path, "duplicate suite criterion: $(criterion_id)")
      push!(local_ids, criterion_id)
      if haskey(seen_suite_criteria, criterion_id)
        add_error!(
          errors,
          suite_path,
          "criterion $(criterion_id) also appears in $(seen_suite_criteria[criterion_id])",
        )
      else
        seen_suite_criteria[criterion_id] = suite_path
      end
      haskey(criteria_by_id, criterion_id) || begin
        add_error!(errors, suite_path, "unregistered criterion: $(criterion_id)")
        continue
      end
      registered = criteria_by_id[criterion_id]
      String(get(registered, "suite_id", "")) == suite_id ||
        add_error!(errors, suite_path, "criterion $(criterion_id) is assigned to another suite")
      if entry isa AbstractDict
        String(get(entry, "criterion_type", "")) == String(get(registered, "criterion_type", "")) ||
          add_error!(errors, suite_path, "criterion $(criterion_id) type differs from the registry")
        entry_version = String(diagnostic_field(entry, ("criterion_version", "version"), ""))
        registered_version = String(diagnostic_field(registered, ("criterion_version", "version"), ""))
        entry_version == registered_version ||
          add_error!(errors, suite_path, "criterion $(criterion_id) version differs from the registry")
        default_status = String(get(entry, "default_missing_status", "NOT_EVALUATED"))
        default_status in DIAGNOSTIC_CRITERION_STATUSES ||
          add_error!(errors, suite_path, "criterion $(criterion_id) has an invalid default status")
        default_status == "FAIL" &&
          add_error!(errors, suite_path, "missing data cannot default to FAIL")
        question = String(get(entry, "question", ""))
        isempty(strip(question)) &&
          add_error!(errors, suite_path, "criterion $(criterion_id) lacks a question")
        isempty(String(get(entry, "evaluation_mode", ""))) &&
          add_error!(errors, suite_path, "criterion $(criterion_id) lacks an evaluation mode")
        threshold_origin = String(get(entry, "threshold_origin", ""))
        threshold_origin in DIAGNOSTIC_THRESHOLD_ORIGINS ||
          add_error!(errors, suite_path, "criterion $(criterion_id) has an invalid threshold origin")
        comparison_mode = String(get(entry, "comparison_operator", ""))
        comparison_mode in DIAGNOSTIC_SUITE_COMPARISON_MODES ||
          add_error!(errors, suite_path, "criterion $(criterion_id) has an invalid comparison mode")
        source_types = String.(get(entry, "source_artifact_types", Any[]))
        isempty(source_types) &&
          add_error!(errors, suite_path, "criterion $(criterion_id) has no source artifact types")
        for source_type in source_types
          source_type in artifact_types || add_error!(
            errors,
            suite_path,
            "criterion $(criterion_id) references unknown artifact type $(source_type)",
          )
        end
        policy_id = String(get(entry, "threshold_policy_id", "none"))
        policy_id in union(policy_ids, reserved_policy_ids) || add_error!(
          errors,
          suite_path,
          "criterion $(criterion_id) references unknown threshold policy $(policy_id)",
        )
        policy_id in policy_ids && threshold_origin != "GENERIC_POLICY" && add_error!(
          errors,
          suite_path,
          "criterion $(criterion_id) does not mark its registered policy as GENERIC_POLICY",
        )
        threshold_origin == "NONE" &&
          !(policy_id == "none" && comparison_mode == "NONE") && add_error!(
            errors,
            suite_path,
            "criterion $(criterion_id) has inconsistent no-threshold metadata",
          )
        criterion_type = String(get(entry, "criterion_type", ""))
        criterion_type == "DESCRIPTIVE" && threshold_origin != "NONE" && add_error!(
          errors,
          suite_path,
          "descriptive criterion $(criterion_id) cannot declare a verdict threshold",
        )
        criterion_type == "BENCHMARK" && suite_id != "benchmark_comparison" &&
          add_error!(errors, suite_path, "benchmark criterion $(criterion_id) is outside its suite")
        criterion_type != "BENCHMARK" && suite_id == "benchmark_comparison" &&
          add_error!(errors, suite_path, "benchmark suite criterion $(criterion_id) has the wrong type")
      end
    end
    expected = get(registry_suite_members, suite_id, Set{String}())
    local_ids == expected || add_error!(
      errors,
      suite_path,
      "suite criterion set does not exactly match the central registry",
    )
  end
  discovered_suite_ids == REQUIRED_DIAGNOSTIC_SUITES || add_error!(
    errors,
    diagnostics_root,
    "diagnostic suite files do not match the required fourteen-suite set",
  )
  Set(keys(seen_suite_criteria)) == Set(keys(criteria_by_id)) || add_error!(
    errors,
    registry_path,
    "criterion registry and suite files are not a complete bijection",
  )

  haskey(toml_documents, claim_registry_path) || begin
    add_error!(errors, claim_registry_path, "claim registry is missing or invalid")
    return
  end
  claim_registry = toml_documents[claim_registry_path]
  get(claim_registry, "schema_version", nothing) == "claim-registry-v1" ||
    add_error!(errors, claim_registry_path, "unsupported claim registry schema")
  claim_ids = Set{String}()
  decision_rule_ids = Set(
    String(get(rule, "decision_rule_id", ""))
    for rule in get(claim_registry, "decision_rules", Any[])
  )
  contradiction_rule_ids = Set(
    String(get(rule, "contradiction_rule_id", ""))
    for rule in get(claim_registry, "contradiction_rules", Any[])
  )
  for claim in get(claim_registry, "claims", Any[])
    claim_id = String(get(claim, "claim_id", ""))
    occursin(r"^claim\.[a-z][a-z0-9_]*$", claim_id) ||
      add_error!(errors, claim_registry_path, "invalid claim_id: $(claim_id)")
    claim_id in claim_ids &&
      add_error!(errors, claim_registry_path, "duplicate claim_id: $(claim_id)")
    push!(claim_ids, claim_id)
    String(diagnostic_field(claim, ("evaluation_phase", "phase"), "blind")) == "blind" ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) is not blind")
    required_list = String.(get(claim, "required_criteria", Any[]))
    optional_list = String.(get(claim, "optional_criteria", Any[]))
    contradiction_list = String.(get(claim, "contradiction_criteria", Any[]))
    length(unique(required_list)) == length(required_list) ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) repeats a required criterion")
    length(unique(optional_list)) == length(optional_list) ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) repeats an optional criterion")
    length(unique(contradiction_list)) == length(contradiction_list) ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) repeats a contradiction criterion")
    required = Set(required_list)
    optional = Set(optional_list)
    contradiction = Set(contradiction_list)
    isempty(required) && add_error!(errors, claim_registry_path, "claim $(claim_id) has no required criteria")
    isempty(intersect(required, optional)) ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) repeats required criteria as optional")
    issubset(contradiction, required) ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) has a non-required contradiction criterion")
    for criterion_id in union(required, optional, contradiction)
      haskey(criteria_by_id, criterion_id) || begin
        add_error!(errors, claim_registry_path, "claim $(claim_id) uses unknown criterion $(criterion_id)")
        continue
      end
      criterion = criteria_by_id[criterion_id]
      String(get(criterion, "criterion_type", "")) == "BENCHMARK" &&
        add_error!(errors, claim_registry_path, "blind claim $(claim_id) depends on a benchmark")
      String(diagnostic_field(criterion, ("evaluation_phase", "phase"), "")) == "post_seal" &&
        add_error!(errors, claim_registry_path, "blind claim $(claim_id) depends on post-seal evidence")
    end
    contradiction_rule = String(get(claim, "contradiction_rule_id", "none"))
    String(get(claim, "decision_rule_id", "")) in decision_rule_ids ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) names an unknown decision rule")
    contradiction_rule in contradiction_rule_ids ||
      add_error!(errors, claim_registry_path, "claim $(claim_id) names an unknown contradiction rule")
    isempty(contradiction) && contradiction_rule != "none" &&
      add_error!(errors, claim_registry_path, "claim $(claim_id) has a contradiction rule without criteria")
    !isempty(contradiction) && contradiction_rule == "none" &&
      add_error!(errors, claim_registry_path, "claim $(claim_id) lacks an explicit contradiction rule")
  end
  REQUIRED_DIAGNOSTIC_CLAIMS ⊆ claim_ids ||
    add_error!(errors, claim_registry_path, "claim registry omits a required scientific claim")
  isempty(claim_ids) && add_error!(errors, claim_registry_path, "claim registry is empty")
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
  validate_diagnostic_registries!(
    files,
    toml_documents,
    artifact_types,
    errors,
  )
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
