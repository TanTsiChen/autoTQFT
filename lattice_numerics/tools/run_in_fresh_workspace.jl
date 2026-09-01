module FreshWorkspaceRuntime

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
    println(log_io, "Usage: run_in_fresh_workspace.jl -- <program> [arguments...]")
    return 64
  end

  command = Cmd(arguments[2:end])
  process = FreshWorkspaceRuntime.WorkspaceLifecycle.with_fresh_workspace(
    repository_root = repository_root,
    log_io = log_io,
    completion_success = success,
  ) do _workspace
    run(ignorestatus(command))
  end
  return Int(process.exitcode)
end

function _run_in_fresh_workspace_cli(args)
  try
    return run_in_fresh_workspace_main(args)
  catch error
    println(stderr, "ERROR: ", sprint(showerror, error))
    return 1
  end
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(_run_in_fresh_workspace_cli(ARGS))
end
