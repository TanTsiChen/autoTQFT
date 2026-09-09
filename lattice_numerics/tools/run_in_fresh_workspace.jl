module FreshWorkspaceRuntime

using TOML
using UUIDs

const HARNESS_SOURCE_ROOT = normpath(joinpath(@__DIR__, "..", "harness", "src"))

include(joinpath(HARNESS_SOURCE_ROOT, "diagnostics", "RegistryLoader.jl"))
include(joinpath(HARNESS_SOURCE_ROOT, "runtime", "WorkspaceLifecycle.jl"))

end


function run_in_fresh_workspace_main(
    args = ARGS;
    repository_root = FreshWorkspaceRuntime.RegistryLoader.find_repository_root(),
    log_io = stderr,
)
  arguments = String[String(argument) for argument in args]
  if length(arguments) < 2 || first(arguments) != "--"
    println(log_io, "Could not start the calculation.")
    println(log_io, "Reason: This command needs a program to run.")
    println(log_io, "Next step: Put -- before the program and try again.")
    println(log_io)
    println(log_io, "Example:")
    println(
      log_io,
      "  julia lattice_numerics/tools/run_in_fresh_workspace.jl -- julia calculation.jl",
    )
    return 64
  end

  command = Cmd(arguments[2:end])
  process = FreshWorkspaceRuntime.WorkspaceLifecycle.with_fresh_workspace(
    repository_root = repository_root,
    log_io = log_io,
    completion_success = success,
  ) do _workspace
    # A one-use lease binds an acceptance child to this uninterrupted lock owner.
    # General calculation commands receive the same lease without needing to use it.
    lock = joinpath(repository_root, "lattice_numerics", "resources", "local", "locks",
      "lattice_numerics_work.lock")
    lease_path = joinpath(lock, "child-lease.toml")
    claim_path = joinpath(lock, "acceptance-claimed")
    token = string(FreshWorkspaceRuntime.UUIDs.uuid4())
    open(lease_path, "w") do io
      FreshWorkspaceRuntime.TOML.print(io, Dict("token" => token, "owner_pid" => getpid()); sorted = true)
    end
    try
      child = addenv(command,
        "LATTICE_NUMERICS_WORKSPACE_TOKEN" => token,
        "LATTICE_NUMERICS_WORKSPACE_OWNER" => string(getpid()))
      run(ignorestatus(child))
    finally
      isfile(claim_path) && rm(claim_path)
      isfile(lease_path) && rm(lease_path)
    end
  end
  if !success(process)
    println(log_io, "The calculation stopped with exit code $(process.exitcode).")
    println(log_io, "No incomplete result was marked as finished.")
  end
  return Int(process.exitcode)
end

function _workspace_debug_enabled()
  return get(ENV, "LATTICE_NUMERICS_DEBUG", "") == "1"
end

function _print_workspace_error(io, error)
  println(io, "Could not start the calculation.")
  if error isa FreshWorkspaceRuntime.WorkspaceLifecycle.WorkspaceSafetyError
    println(io, "Reason: The temporary work folder did not pass its safety checks.")
    println(io, "Next step: Check the repository path and try again.")
  else
    println(io, "Reason: The calculation could not be started.")
    println(io, "Next step: Check the command and try again.")
  end
  _workspace_debug_enabled() &&
    println(io, "Technical details: $(sprint(showerror, error))")
  return nothing
end

function _run_in_fresh_workspace_cli(args)
  try
    return run_in_fresh_workspace_main(args)
  catch error
    error isa FreshWorkspaceRuntime.WorkspaceLifecycle.WorkspaceBusyError ||
      _print_workspace_error(stderr, error)
    return 1
  end
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(_run_in_fresh_workspace_cli(ARGS))
end
