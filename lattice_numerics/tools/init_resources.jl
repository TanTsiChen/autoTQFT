# Initialize the ignored, local-first compute resource profile.

using TOML

const PROFILE_RELATIVE_PATH =
  "lattice_numerics/resources/local/default/profile.toml"
const DMRG_PROJECT_SOURCE_RELATIVE_PATH =
  "lattice_numerics/environments/dmrg/Project.toml"
const DMRG_PROJECT_LOCAL_RELATIVE_PATH =
  "lattice_numerics/resources/local/default/environments/dmrg/Project.toml"

function parse_force(arguments)
  force = false
  for argument in arguments
    if argument == "--force"
      force = true
    else
      error("Unsupported command-line option. Supported option: --force")
    end
  end
  return force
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

availability(command) =
  Sys.which(command) === nothing ? "unavailable" : "available"

package_visibility(package_name) =
  Base.find_package(package_name) === nothing ? "unavailable" : "available"

function detected_memory_bytes()
  memory = Sys.total_memory()
  return memory > UInt64(typemax(Int64)) ? typemax(Int64) : Int64(memory)
end

function build_profile()
  slurm_commands = ("sbatch", "squeue", "sacct", "scancel")
  slurm_status =
    all(command -> Sys.which(command) !== nothing, slurm_commands) ?
    "available" : "unavailable"

  return Dict(
    "schema_version" => "1.1",
    "id" => "default",
    "backend" => "local",
    "enabled" => true,
    "default" => true,
    "commands" => Dict(
      "julia" => "julia",
      "cuda_probe" => "nvidia-smi",
      "slurm_submit" => "sbatch",
      "slurm_queue" => "squeue",
      "slurm_accounting" => "sacct",
      "slurm_cancel" => "scancel",
    ),
    "environments" => Dict(
      "dmrg_project" => DMRG_PROJECT_LOCAL_RELATIVE_PATH,
    ),
    "hardware" => Dict(
      "source" => "probe",
      "os" => string(Sys.KERNEL),
      "architecture" => string(Sys.ARCH),
      "cpu_threads" => Int(Sys.CPU_THREADS),
      "memory_bytes" => detected_memory_bytes(),
    ),
    "capabilities" => Dict(
      "julia" => "available",
      "julia_version" => string(VERSION),
      "itensors" => package_visibility("ITensors"),
      "itensor_mps" => package_visibility("ITensorMPS"),
      "hdf5" => package_visibility("HDF5"),
      "json3" => package_visibility("JSON3"),
      "cuda_cli" => availability("nvidia-smi"),
      "slurm_cli" => slurm_status,
    ),
    "policy" => Dict(
      "auto_install_packages" => false,
      "auto_connect_remote" => false,
    ),
    "provenance" => Dict(
      "source" => "lattice_numerics/tools/init_resources.jl",
    ),
  )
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

function prepare_local_dmrg_project(repository_root, force)
  source_path = joinpath(
    repository_root,
    split(DMRG_PROJECT_SOURCE_RELATIVE_PATH, '/')...,
  )
  destination_path = joinpath(
    repository_root,
    split(DMRG_PROJECT_LOCAL_RELATIVE_PATH, '/')...,
  )

  isfile(source_path) ||
    error("The tracked DMRG Project.toml declaration is missing.")
  path_is_ignored(repository_root, DMRG_PROJECT_LOCAL_RELATIVE_PATH) ||
    error("Refusing to prepare a local Julia project outside an ignored path.")

  if isfile(destination_path) && !force
    return "Preserved"
  end

  action = isfile(destination_path) ? "Updated" : "Created"
  write_bytes_atomically(destination_path, read(source_path))
  return action
end

function write_profile(profile_path, profile)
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

function run_initializer()
  force = parse_force(ARGS)
  repository_root = find_repository_root()
  profile_path = joinpath(
    repository_root,
    split(PROFILE_RELATIVE_PATH, '/')...,
  )

  path_is_ignored(repository_root, PROFILE_RELATIVE_PATH) || error(
    "Refusing to write a local resource profile until its repository-relative path is ignored by Git.",
  )

  environment_action = prepare_local_dmrg_project(repository_root, force)
  println(
    "$(environment_action) local Julia project: $(DMRG_PROJECT_LOCAL_RELATIVE_PATH)",
  )

  if isfile(profile_path) && !force
    println("Existing resource profile preserved: $(PROFILE_RELATIVE_PATH)")
  else
    action = isfile(profile_path) ? "Updated" : "Created"
    write_profile(profile_path, build_profile())
    println("$(action) resource profile: $(PROFILE_RELATIVE_PATH)")
  end
end

try
  run_initializer()
catch exception
  message =
    exception isa ErrorException ?
    sprint(showerror, exception) :
    "Resource profile initialization failed."
  println(stderr, "Error: $(message)")
  exit(1)
end
