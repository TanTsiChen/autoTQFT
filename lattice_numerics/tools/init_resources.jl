# Initialize static resource configuration and ignored environment declarations.

using TOML

const REGISTRY_RELATIVE_PATH = "lattice_numerics/environments/registry.toml"
const IDENTIFIER_PATTERN = r"^[a-z0-9][a-z0-9_-]*$"

struct Options
  profile_id::String
  environment_ids::Vector{String}
  all_environments::Bool
  force::Bool
end

function parse_options(arguments)
  profile_id = "default"
  environment_ids = String[]
  all_environments = false
  force = false
  index = 1

  while index <= length(arguments)
    argument = arguments[index]
    if argument == "--profile" || argument == "--environment"
      index < length(arguments) || error("$(argument) requires a value.")
      value = arguments[index + 1]
      occursin(IDENTIFIER_PATTERN, value) ||
        error("Invalid identifier for $(argument): $(value)")
      if argument == "--profile"
        profile_id = value
      else
        push!(environment_ids, value)
      end
      index += 2
    elseif argument == "--all-environments"
      all_environments = true
      index += 1
    elseif argument == "--force"
      force = true
      index += 1
    else
      error(
        "Unsupported option $(argument). Use --profile, --environment, " *
        "--all-environments, or --force.",
      )
    end
  end

  all_environments && !isempty(environment_ids) && error(
    "Use either --all-environments or one or more --environment options.",
  )
  return Options(
    profile_id,
    unique(environment_ids),
    all_environments,
    force,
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
  isempty(root) && error("Git returned an empty repository root.")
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

function load_environment_registry(repository_root)
  registry_path = repository_path(repository_root, REGISTRY_RELATIVE_PATH)
  isfile(registry_path) || error("Environment registry is missing.")
  registry = TOML.parsefile(registry_path)
  get(registry, "schema_version", nothing) == "environment-registry-v1" ||
    error("Unsupported environment registry schema.")

  indexed = Dict{String, Dict{String, Any}}()
  for raw_entry in get(registry, "environments", Any[])
    entry = Dict{String, Any}(raw_entry)
    environment_id = get(entry, "id", "")
    occursin(IDENTIFIER_PATTERN, environment_id) ||
      error("Invalid environment identifier in registry.")
    haskey(indexed, environment_id) &&
      error("Duplicate environment identifier: $(environment_id)")

    source_relative_path = get(entry, "project", "")
    startswith(source_relative_path, "lattice_numerics/environments/") ||
      error("Environment project must be repository-relative.")
    basename(source_relative_path) == "Project.toml" ||
      error("Environment project must name Project.toml.")
    isfile(repository_path(repository_root, source_relative_path)) ||
      error("Missing Project.toml for environment $(environment_id).")
    indexed[environment_id] = entry
  end
  isempty(indexed) && error("Environment registry contains no environments.")
  return indexed
end

function selected_environment_ids(options, registry)
  selected = if options.all_environments || isempty(options.environment_ids)
    sort!(collect(keys(registry)))
  else
    options.environment_ids
  end
  for environment_id in selected
    haskey(registry, environment_id) ||
      error("Unknown environment identifier: $(environment_id)")
  end
  return selected
end

function local_project_relative_path(profile_id, environment_id)
  return "lattice_numerics/resources/local/$(profile_id)/environments/" *
         "$(environment_id)/Project.toml"
end

function write_bytes_atomically(destination_path, content)
  destination_directory = dirname(destination_path)
  mkpath(destination_directory)
  temporary_path, temporary_io = mktemp(destination_directory)
  try
    write(temporary_io, content)
    close(temporary_io)
    mv(temporary_path, destination_path; force = true)
  finally
    isopen(temporary_io) && close(temporary_io)
    isfile(temporary_path) && rm(temporary_path; force = true)
  end
end

function copy_environment(
  repository_root,
  profile_id,
  environment_id,
  registry_entry,
  force,
)
  source_relative_path = registry_entry["project"]
  destination_relative_path =
    local_project_relative_path(profile_id, environment_id)
  path_is_ignored(repository_root, destination_relative_path) || error(
    "Refusing to prepare an environment outside the ignored resource tree.",
  )

  source_path = repository_path(repository_root, source_relative_path)
  destination_path = repository_path(repository_root, destination_relative_path)
  if isfile(destination_path) && !force
    return :preserved, destination_relative_path
  end

  action = isfile(destination_path) ? :updated : :created
  write_bytes_atomically(destination_path, read(source_path))
  return action, destination_relative_path
end

function new_local_profile(profile_id)
  return Dict{String, Any}(
    "schema_version" => "resource-profile-v2",
    "id" => profile_id,
    "backend" => "local",
    "enabled" => true,
    "default" => profile_id == "default",
    "commands" => Dict{String, Any}("julia" => "julia"),
    "environments" => Dict{String, Any}(),
    "policy" => Dict{String, Any}(
      "auto_install_packages" => false,
      "auto_connect_remote" => false,
    ),
  )
end

function normalized_existing_profile(profile, profile_id, force)
  schema_version = get(profile, "schema_version", nothing)
  schema_version == "resource-profile-v2" && return profile
  force || error(
    "The saved setup was created by an older project version. " *
    "Run the setup command again with --force.",
  )

  migrated = new_local_profile(profile_id)
  for key in (
    "backend",
    "enabled",
    "default",
    "commands",
    "connection",
    "declared_limits",
    "policy",
  )
    haskey(profile, key) && (migrated[key] = profile[key])
  end
  if haskey(profile, "scheduler")
    old_scheduler = Dict{String, Any}(profile["scheduler"])
    scheduler_kind = String(get(old_scheduler, "kind", ""))
    isempty(scheduler_kind) || begin
      defaults = if haskey(old_scheduler, "defaults")
        Dict{String, Any}(old_scheduler["defaults"])
      else
        Dict{String, Any}(
          String(key) => value for (key, value) in old_scheduler
          if String(key) != "kind"
        )
      end
      migrated["scheduler"] = Dict{String, Any}(
        "kind" => scheduler_kind,
        "defaults" => defaults,
      )
    end
  end
  migrated["schema_version"] = "resource-profile-v2"
  migrated["id"] = profile_id
  migrated["environments"] = Dict{String, Any}()
  return migrated
end

function write_profile_atomically(profile_path, profile)
  profile_directory = dirname(profile_path)
  mkpath(profile_directory)
  temporary_path, temporary_io = mktemp(profile_directory)
  try
    TOML.print(temporary_io, profile; sorted = true)
    write(temporary_io, '\n')
    close(temporary_io)
    mv(temporary_path, profile_path; force = true)
  finally
    isopen(temporary_io) && close(temporary_io)
    isfile(temporary_path) && rm(temporary_path; force = true)
  end
end

function software_name(environment_id)
  environment_id == "dmrg" && return "DMRG"
  environment_id == "ed" && return "Exact-diagonalization"
  environment_id == "diagnostics" && return "Result-processing"
  return replace(String(environment_id), '_' => ' ')
end

function run_initializer(
  arguments = ARGS;
  repository_root = find_repository_root(),
  output = stdout,
)
  options = parse_options(arguments)
  registry = load_environment_registry(repository_root)
  selected = selected_environment_ids(options, registry)

  profile_relative_path =
    "lattice_numerics/resources/local/$(options.profile_id)/profile.toml"
  path_is_ignored(repository_root, profile_relative_path) || error(
    "Refusing to write a resource profile outside the ignored resource tree.",
  )
  profile_path = repository_path(repository_root, profile_relative_path)
  profile = if isfile(profile_path)
    normalized_existing_profile(
      Dict{String, Any}(TOML.parsefile(profile_path)),
      options.profile_id,
      options.force,
    )
  else
    new_local_profile(options.profile_id)
  end
  get(profile, "id", nothing) == options.profile_id ||
    error("Existing profile ID does not match --profile.")

  environment_map = Dict{String, Any}(
    String(key) => value for (key, value) in
    get(profile, "environments", Dict{String, Any}())
  )
  for environment_id in selected
    action, destination_relative_path = copy_environment(
      repository_root,
      options.profile_id,
      environment_id,
      registry[environment_id],
      options.force,
    )
    environment_map[environment_id] = destination_relative_path
    if action == :preserved
      println(
        output,
        "The $(software_name(environment_id)) software settings were already " *
        "present and were left unchanged.",
      )
    else
      println(
        output,
        "The $(software_name(environment_id)) software settings were saved to " *
        "$(destination_relative_path).",
      )
    end
  end
  profile["environments"] = environment_map
  write_profile_atomically(profile_path, profile)
  setup_directory = replace(dirname(profile_relative_path), '\\' => '/') * "/"
  println(output, "The computer setup was saved to $(setup_directory).")
  println(output, "Setup finished.")
  println(output, "No packages were installed.")
  println(output, "This step did not test whether the software can run.")
  return profile_relative_path
end

function initialization_error_reason(exception)
  technical = lowercase(sprint(showerror, exception))
  occursin("older project version", technical) &&
    return "The saved setup was created by an older project version."
  occursin("git is required", technical) &&
    return "Git is required to find the project files."
  occursin("unsupported option", technical) &&
    return "A command option was not recognized."
  occursin("unknown environment", technical) &&
    return "The requested software setup is not available."
  return "The computer setup could not be saved."
end

function print_initialization_error(io, exception)
  println(io, "Could not save the computer setup.")
  println(io, "Reason: $(initialization_error_reason(exception))")
  technical = lowercase(sprint(showerror, exception))
  if occursin("older project version", technical)
    println(io, "Next step: Run the setup command again with --force.")
  else
    println(io, "Next step: Check the command options and try again.")
  end
  if get(ENV, "LATTICE_NUMERICS_DEBUG", "") == "1"
    println(io, "Technical details: $(sprint(showerror, exception))")
  end
  return nothing
end

if abspath(PROGRAM_FILE) == @__FILE__
  try
    run_initializer()
  catch exception
    print_initialization_error(stderr, exception)
    exit(1)
  end
end
