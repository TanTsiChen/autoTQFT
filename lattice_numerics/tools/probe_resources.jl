# Create an ignored, run-time resource probe separate from static configuration.

using Dates
using SHA
using TOML

const REGISTRY_RELATIVE_PATH = "lattice_numerics/environments/registry.toml"
const IDENTIFIER_PATTERN = r"^[a-z0-9][a-z0-9_-]*$"

struct ProbeOptions
  profile_id::String
  probe_id::Union{Nothing, String}
  environment_ids::Vector{String}
  all_environments::Bool
  required_capabilities::Vector{String}
end

function parse_options(arguments)
  profile_id = "default"
  probe_id = nothing
  environment_ids = String[]
  all_environments = false
  required_capabilities = String[]
  index = 1
  while index <= length(arguments)
    argument = arguments[index]
    if argument in ("--profile", "--probe-id", "--environment", "--require")
      index < length(arguments) || error("$(argument) requires a value.")
      value = arguments[index + 1]
      if argument != "--require"
        occursin(IDENTIFIER_PATTERN, value) ||
          error("Invalid identifier for $(argument): $(value)")
      elseif isempty(value) || occursin(r"[\r\n]", value)
        error("Invalid capability name.")
      end
      if argument == "--profile"
        profile_id = value
      elseif argument == "--probe-id"
        probe_id = value
      elseif argument == "--environment"
        push!(environment_ids, value)
      else
        push!(required_capabilities, value)
      end
      index += 2
    elseif argument == "--all-environments"
      all_environments = true
      index += 1
    else
      error(
        "Unsupported option $(argument). Use --profile, --probe-id, " *
        "--environment, --all-environments, or --require.",
      )
    end
  end
  all_environments && !isempty(environment_ids) && error(
    "Use either --all-environments or one or more --environment options.",
  )
  return ProbeOptions(
    profile_id,
    probe_id,
    unique(environment_ids),
    all_environments,
    unique(required_capabilities),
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

repository_path(root, relative_path) =
  joinpath(root, split(relative_path, '/')...)

function path_is_ignored(repository_root, relative_path)
  git_command = Sys.which("git")
  git_command === nothing && return false
  return success(
    pipeline(
      `$git_command -C $repository_root check-ignore -q -- $relative_path`,
      stdout = devnull,
      stderr = devnull,
    ),
  )
end

function default_probe_id()
  timestamp = Dates.format(
    Dates.unix2datetime(time()),
    dateformat"yyyymmddTHHMMSSsss",
  )
  return lowercase("probe-$(timestamp)z")
end

function load_registry(repository_root)
  raw = TOML.parsefile(repository_path(repository_root, REGISTRY_RELATIVE_PATH))
  get(raw, "schema_version", nothing) == "environment-registry-v1" ||
    error("Unsupported environment registry schema.")
  return Dict(
    String(entry["id"]) => Dict{String, Any}(entry)
    for entry in get(raw, "environments", Any[])
  )
end

function selected_environment_ids(options, profile, registry)
  available = sort!(collect(keys(get(profile, "environments", Dict()))))
  selected = if options.all_environments || isempty(options.environment_ids)
    available
  else
    options.environment_ids
  end
  for environment_id in selected
    haskey(registry, environment_id) ||
      error("Unknown environment identifier: $(environment_id)")
    environment_id in available ||
      error("Environment $(environment_id) is not mapped by the static profile.")
  end
  return selected
end

function command_status(repository_root, command)
  if occursin('/', command)
    return isfile(repository_path(repository_root, command)) ?
           "available" : "unavailable"
  end
  return Sys.which(command) === nothing ? "unavailable" : "available"
end

function environment_load_status(repository_root, project_relative_path, imports)
  project_file = repository_path(repository_root, project_relative_path)
  isfile(project_file) || return "unavailable"
  all(package -> occursin(r"^[A-Za-z][A-Za-z0-9_]*$", package), imports) ||
    return "unavailable"
  code = join(["using $(package)" for package in imports], ";")
  project_directory = dirname(project_file)
  command = `$(Base.julia_cmd()) --startup-file=no --history-file=no --project=$project_directory -e $code`
  return try
    success(pipeline(command, stdout = devnull, stderr = devnull)) ?
    "available" : "unavailable"
  catch
    "unavailable"
  end
end

function escape_json_string(value)
  output = IOBuffer()
  write(output, '"')
  for character in value
    if character == '"'
      write(output, "\\\"")
    elseif character == '\\'
      write(output, "\\\\")
    elseif character == '\n'
      write(output, "\\n")
    elseif character == '\r'
      write(output, "\\r")
    elseif character == '\t'
      write(output, "\\t")
    elseif Int(character) < 0x20
      write(output, "\\u", lpad(string(Int(character), base = 16), 4, '0'))
    else
      write(output, character)
    end
  end
  write(output, '"')
  return String(take!(output))
end

function json_text(value; indent = 0)
  if value isa AbstractDict
    keys_sorted = sort!(collect(keys(value)); by = string)
    isempty(keys_sorted) && return "{}"
    entries = [
      repeat(" ", indent + 2) * escape_json_string(string(key)) * ": " *
      json_text(value[key]; indent = indent + 2)
      for key in keys_sorted
    ]
    return "{\n" * join(entries, ",\n") * "\n" * repeat(" ", indent) * "}"
  elseif value isa AbstractVector
    isempty(value) && return "[]"
    entries = [
      repeat(" ", indent + 2) * json_text(item; indent = indent + 2)
      for item in value
    ]
    return "[\n" * join(entries, ",\n") * "\n" * repeat(" ", indent) * "]"
  elseif value isa AbstractString
    return escape_json_string(value)
  elseif value isa Bool
    return value ? "true" : "false"
  elseif value === nothing
    return "null"
  elseif value isa Integer || value isa AbstractFloat
    return string(value)
  end
  error("Unsupported value in JSON encoder: $(typeof(value))")
end

function write_atomically(destination_path, content)
  directory = dirname(destination_path)
  mkpath(directory)
  temporary_path, io = mktemp(directory)
  try
    write(io, content)
    write(io, '\n')
    close(io)
    mv(temporary_path, destination_path; force = true)
  finally
    isopen(io) && close(io)
    isfile(temporary_path) && rm(temporary_path; force = true)
  end
end

function software_name(environment_id)
  environment_id == "dmrg" && return "DMRG software"
  environment_id == "ed" && return "exact-diagonalization software"
  environment_id == "diagnostics" && return "result-processing software"
  return replace(String(environment_id), '_' => ' ') * " software"
end

function check_name(name)
  text = String(name)
  text == "julia" && return "Julia"
  return replace(text, '_' => ' ')
end

function readable_list(values)
  items = sort!(unique(String.(values)))
  return isempty(items) ? "none" : join(items, ", ")
end

function run_probe(
  arguments = ARGS;
  repository_root = find_repository_root(),
  output = stdout,
)
  options = parse_options(arguments)
  profile_relative_path =
    "lattice_numerics/resources/local/$(options.profile_id)/profile.toml"
  profile_path = repository_path(repository_root, profile_relative_path)
  isfile(profile_path) || error(
    "This computer has not been prepared for lattice_numerics.",
  )
  profile = TOML.parsefile(profile_path)
  get(profile, "schema_version", nothing) == "resource-profile-v2" ||
    error("Dynamic probes require resource-profile-v2.")
  get(profile, "id", nothing) == options.profile_id ||
    error("Static profile ID mismatch.")

  registry = load_registry(repository_root)
  selected = selected_environment_ids(options, profile, registry)
  commands = get(profile, "commands", Dict())
  command_checks = Dict(
    String(name) => command_status(repository_root, String(command))
    for (name, command) in commands
  )

  load_tests = Dict{String, String}()
  for environment_id in selected
    project_relative_path = String(profile["environments"][environment_id])
    imports = String.(get(registry[environment_id], "smoke_imports", String[]))
    load_tests[environment_id] = environment_load_status(
      repository_root,
      project_relative_path,
      imports,
    )
  end

  availability = Dict{String, String}()
  for capability in options.required_capabilities
    owners = [
      environment_id for environment_id in selected
      if haskey(
        get(registry[environment_id], "capability_probes", Dict()),
        capability,
      )
    ]
    if isempty(owners)
      availability[capability] = "unknown"
    else
      capability_statuses = [
        environment_load_status(
          repository_root,
          String(profile["environments"][environment_id]),
          String.(registry[environment_id]["capability_probes"][capability]),
        )
        for environment_id in owners
      ]
      availability[capability] =
        "available" in capability_statuses ? "available" : "unavailable"
    end
  end

  scheduler_reachability = if get(profile, "backend", "local") == "local"
    "not_checked"
  elseif haskey(command_checks, "scheduler_query") &&
         command_checks["scheduler_query"] == "available"
    "unknown"
  else
    "unavailable"
  end

  probe_id = something(options.probe_id, default_probe_id())
  output_relative_path =
    "lattice_numerics/resources/local/$(options.profile_id)/probes/$(probe_id).json"
  path_is_ignored(repository_root, output_relative_path) ||
    error("Refusing to write a probe outside the ignored resource tree.")
  output_path = repository_path(repository_root, output_relative_path)
  isfile(output_path) && error(
    "Probe identifiers are immutable; choose a new --probe-id.",
  )

  memory = Sys.total_memory()
  memory_bytes = memory > UInt64(typemax(Int64)) ? typemax(Int64) : Int64(memory)
  document = Dict{String, Any}(
    "schema_version" => "resource-probe-v1",
    "probe_id" => probe_id,
    "profile_id" => options.profile_id,
    "profile_sha256" => bytes2hex(sha256(read(profile_path))),
    "observed_at" => Dates.format(
      Dates.unix2datetime(time()),
      dateformat"yyyy-mm-ddTHH:MM:SS.sssZ",
    ),
    "required_capabilities" => options.required_capabilities,
    "availability" => availability,
    "command_checks" => command_checks,
    "environment_load_tests" => load_tests,
    "scheduler_reachability" => scheduler_reachability,
    "capacity_hints" => Dict{String, Any}(
      "cpu_threads" => Int(Sys.CPU_THREADS),
      "memory_bytes" => memory_bytes,
    ),
  )
  write_atomically(
    output_path,
    json_text(document),
  )
  available_items = String[]
  missing_items = String[]
  unchecked_items = String[]
  for (name, status) in command_checks
    push!(status == "available" ? available_items : missing_items, check_name(name))
  end
  for (environment_id, status) in load_tests
    push!(
      status == "available" ? available_items : missing_items,
      software_name(environment_id),
    )
  end
  for (name, status) in availability
    target = status == "available" ? available_items :
             status == "unavailable" ? missing_items : unchecked_items
    push!(target, check_name(name))
  end
  if scheduler_reachability == "unavailable"
    push!(missing_items, "job scheduler")
  elseif scheduler_reachability == "unknown"
    push!(unchecked_items, "job scheduler")
  end
  println(output, "The computer check finished.")
  println(output, "Available: $(readable_list(available_items)).")
  println(output, "Missing: $(readable_list(missing_items)).")
  println(output, "Could not check: $(readable_list(unchecked_items)).")
  println(output, "Details were saved to $(output_relative_path).")
  return output_relative_path
end

function probe_error_reason(exception)
  technical = lowercase(sprint(showerror, exception))
  occursin("has not been prepared", technical) &&
    return "This computer has not been prepared for lattice_numerics."
  (occursin("older", technical) || occursin("resource-profile-v2", technical)) &&
    return "The saved computer setup was created by an older project version."
  occursin("unsupported option", technical) &&
    return "A command option was not recognized."
  occursin("not mapped", technical) &&
    return "The requested software settings have not been saved."
  return "The computer check could not be completed."
end

function print_probe_error(io, exception)
  println(io, "Could not check this computer.")
  println(io, "Reason: $(probe_error_reason(exception))")
  if occursin("has not been prepared", lowercase(sprint(showerror, exception)))
    println(io, "Next step: Run this setup command.")
    println(io, "  julia lattice_numerics/tools/init_resources.jl --all-environments")
  else
    println(io, "Next step: Check the saved setup and command options, then try again.")
  end
  if get(ENV, "LATTICE_NUMERICS_DEBUG", "") == "1"
    println(io, "Technical details: $(sprint(showerror, exception))")
  end
  return nothing
end

if abspath(PROGRAM_FILE) == @__FILE__
  try
    run_probe()
  catch exception
    print_probe_error(stderr, exception)
    exit(1)
  end
end
