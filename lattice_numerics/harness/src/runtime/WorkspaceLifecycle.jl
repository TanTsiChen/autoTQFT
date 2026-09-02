module WorkspaceLifecycle

using SHA

using ..RegistryLoader: find_repository_root

export WorkspaceBusyError, WorkspaceSafetyError,
  WORKSPACE_LIFECYCLE_SOURCE_SHA256, source_sha256, with_fresh_workspace

const WORKSPACE_LIFECYCLE_SOURCE_SHA256 = bytes2hex(sha256(read(@__FILE__)))
const _WORKSPACE_RELATIVE_PATH = joinpath("lattice_numerics", "work")
const _LOCK_RELATIVE_PATH = joinpath(
  "lattice_numerics",
  "resources",
  "local",
  "locks",
  "lattice_numerics_work.lock",
)

struct WorkspaceSafetyError <: Exception
  message::String
end

Base.showerror(io::IO, error::WorkspaceSafetyError) = print(io, error.message)

struct WorkspaceBusyError <: Exception
  message::String
end

Base.showerror(io::IO, error::WorkspaceBusyError) = print(io, error.message)

source_sha256() = WORKSPACE_LIFECYCLE_SOURCE_SHA256

_entry_exists(path) = ispath(path) || islink(path)

function _contains_parent_reference(path)
  return any(part -> part == "..", splitpath(String(path)))
end

function _canonical_repository_root(repository_root)
  supplied = String(repository_root)
  isempty(supplied) && throw(WorkspaceSafetyError("Repository root must not be empty."))
  _contains_parent_reference(supplied) &&
    throw(WorkspaceSafetyError("Repository root must not contain parent traversal."))

  lexical_root = normpath(abspath(supplied))
  _entry_exists(lexical_root) ||
    throw(WorkspaceSafetyError("Repository root does not exist."))
  islink(lexical_root) &&
    throw(WorkspaceSafetyError("Repository root must not be a symbolic link."))
  isdir(lexical_root) ||
    throw(WorkspaceSafetyError("Repository root must be a directory."))

  root = realpath(lexical_root)
  root == lexical_root ||
    throw(WorkspaceSafetyError("Repository root path must not contain symbolic links."))
  root == dirname(root) &&
    throw(WorkspaceSafetyError("Filesystem root cannot be used as a repository root."))
  return root
end

function _require_real_directory(path, label)
  islink(path) && throw(WorkspaceSafetyError("$(label) must not be a symbolic link."))
  isdir(path) || throw(WorkspaceSafetyError("$(label) must be a directory."))
  realpath(path) == path ||
    throw(WorkspaceSafetyError("$(label) must resolve without symbolic links."))
  return path
end

function _validate_workspace_target(repository_root, candidate)
  root = _canonical_repository_root(repository_root)
  lattice_root = joinpath(root, "lattice_numerics")
  _require_real_directory(lattice_root, "lattice_numerics root")

  supplied = String(candidate)
  _contains_parent_reference(supplied) &&
    throw(WorkspaceSafetyError("Workspace target must not contain parent traversal."))
  target = normpath(abspath(supplied))
  expected = joinpath(lattice_root, "work")
  target == expected ||
    throw(WorkspaceSafetyError("Workspace target is not lattice_numerics/work."))
  dirname(target) == lattice_root ||
    throw(WorkspaceSafetyError("Workspace target is not below lattice_numerics."))
  relpath(target, root) == _WORKSPACE_RELATIVE_PATH ||
    throw(WorkspaceSafetyError("Workspace target escapes the repository root."))
  target != root ||
    throw(WorkspaceSafetyError("Repository root cannot be used as the workspace target."))
  target != lattice_root ||
    throw(WorkspaceSafetyError("lattice_numerics cannot be used as the workspace target."))
  islink(target) &&
    throw(WorkspaceSafetyError("Workspace target must not be a symbolic link."))
  if ispath(target) && !isdir(target)
    throw(WorkspaceSafetyError("Workspace target must be a directory when it exists."))
  end
  return (repository_root = root, lattice_root = lattice_root, workspace = target)
end

function _workspace_paths(repository_root)
  root = _canonical_repository_root(repository_root)
  candidate = joinpath(root, "lattice_numerics", "work")
  paths = _validate_workspace_target(root, candidate)
  return merge(paths, (lock = joinpath(root, split(_LOCK_RELATIVE_PATH, Base.Filesystem.path_separator)...),))
end

function _ensure_real_directory(path, label)
  islink(path) && throw(WorkspaceSafetyError("$(label) must not be a symbolic link."))
  if ispath(path)
    isdir(path) || throw(WorkspaceSafetyError("$(label) must be a directory."))
  else
    mkdir(path)
  end
  return _require_real_directory(path, label)
end

function _prepare_lock_parent(paths)
  resources = joinpath(paths.lattice_root, "resources")
  local_resources = joinpath(resources, "local")
  locks = joinpath(local_resources, "locks")
  _ensure_real_directory(resources, "Resource directory")
  _ensure_real_directory(local_resources, "Local resource directory")
  _ensure_real_directory(locks, "Workspace lock directory")
  dirname(paths.lock) == locks ||
    throw(WorkspaceSafetyError("Workspace lock path is not the canonical lock path."))
  islink(paths.lock) &&
    throw(WorkspaceSafetyError("Workspace lock must not be a symbolic link."))
  return paths.lock
end

function _acquire_lock(lock_path)
  islink(lock_path) &&
    throw(WorkspaceSafetyError("Workspace lock must not be a symbolic link."))
  try
    mkdir(lock_path)
  catch
    if _entry_exists(lock_path)
      throw(WorkspaceBusyError(
        "Workspace lock is already held: $(_LOCK_RELATIVE_PATH)",
      ))
    end
    rethrow()
  end
  return lock_path
end

function _release_lock(lock_path)
  islink(lock_path) &&
    throw(WorkspaceSafetyError("Workspace lock changed into a symbolic link."))
  if ispath(lock_path)
    isdir(lock_path) ||
      throw(WorkspaceSafetyError("Workspace lock changed into a non-directory entry."))
    isempty(readdir(lock_path)) ||
      throw(WorkspaceSafetyError("Workspace lock directory is not empty."))
    rm(lock_path)
  end
  return nothing
end

function _log_lifecycle(io, phase, status)
  if phase == "preflight" && status == "LOCK_ACQUIRED"
    println(io, "Starting a new calculation.")
    println(
      io,
      "Temporary results from the previous calculation in " *
      "lattice_numerics/work/ will be removed.",
    )
  elseif phase == "preflight" && status == "LOCK_UNAVAILABLE"
    println(io, "Another calculation is already using lattice_numerics/work/.")
    println(io, "Nothing was deleted. Try again after that calculation finishes.")
  elseif phase == "preflight" && status == "WORKSPACE_READY"
    println(io, "The work folder is ready.")
  elseif phase == "completion" && status == "SUCCESS"
    println(io, "The calculation finished successfully.")
  elseif phase == "completion" && status == "FAILED"
    println(io, "The calculation stopped because of an error.")
    println(io, "No incomplete result was marked as finished.")
  end
  if get(ENV, "LATTICE_NUMERICS_DEBUG", "") == "1"
    println(
      io,
      "Technical details: workspace_lifecycle phase=$(phase) " *
      "target=$(_WORKSPACE_RELATIVE_PATH) " *
      "source_sha256=$(WORKSPACE_LIFECYCLE_SOURCE_SHA256) status=$(status)",
    )
  end
  flush(io)
  return nothing
end

function _invoke_workspace_callback(f, workspace)
  applicable(f, workspace) && return f(workspace)
  applicable(f) && return f()
  throw(ArgumentError("Workspace callback must accept the workspace path or no arguments."))
end

"""
    with_fresh_workspace(f; repository_root=find_repository_root(), log_io=stderr)

Acquire the canonical workspace lock, replace `lattice_numerics/work` with an empty
directory exactly once, and hold the lock while `f` runs. The callback may accept the
workspace path or no arguments. Its return value and exceptions are preserved.
`completion_success` classifies a normal return for the compact completion log; a false
classification does not replace or throw away the callback result.
"""
function with_fresh_workspace(
    f;
    repository_root = find_repository_root(),
    log_io = stderr,
    completion_success = _result -> true,
)
  paths = _workspace_paths(repository_root)
  lock_path = _prepare_lock_parent(paths)
  try
    _acquire_lock(lock_path)
  catch error
    error isa WorkspaceBusyError && _log_lifecycle(log_io, "preflight", "LOCK_UNAVAILABLE")
    rethrow()
  end

  try
    _log_lifecycle(log_io, "preflight", "LOCK_ACQUIRED")
    paths = _validate_workspace_target(paths.repository_root, paths.workspace)
    if ispath(paths.workspace)
      rm(paths.workspace; recursive = true)
    end
    mkdir(paths.workspace)
    isempty(readdir(paths.workspace)) ||
      throw(WorkspaceSafetyError("Fresh workspace is not empty."))
    _log_lifecycle(log_io, "preflight", "WORKSPACE_READY")

    result = _invoke_workspace_callback(f, paths.workspace)
    completed = completion_success(result)
    completed isa Bool || throw(ArgumentError("completion_success must return Bool."))
    completed && _log_lifecycle(log_io, "completion", "SUCCESS")
    return result
  catch
    _log_lifecycle(log_io, "completion", "FAILED")
    rethrow()
  finally
    _release_lock(lock_path)
  end
end

end
