module DiagnosticCLICommon

using JSON3
using SHA

include(joinpath(@__DIR__, "..", "harness", "src", "LatticeNumericsHarness.jl"))
using .LatticeNumericsHarness

export LatticeNumericsHarness, read_json, write_json, write_text,
  write_json_atomic, write_text_atomic, write_files_transactionally,
  CLIUsageError, debug_enabled, format_user_error, print_user_error,
  require_arity, run_cli, artifact_envelope

struct CLIUsageError <: Exception
  reason::String
  example::String
end

function Base.showerror(io::IO, exception::CLIUsageError)
  print(io, exception.reason)
  isempty(exception.example) || print(io, "\nExample:\n  ", exception.example)
end

debug_enabled() = get(ENV, "LATTICE_NUMERICS_DEBUG", "") == "1"

function plain_error_reason(exception)
  exception isa CLIUsageError && return exception.reason
  original = sprint(showerror, exception)
  if startswith(original, "The model description") ||
     startswith(original, "The external model description") ||
     startswith(original, "The same model file was included twice") ||
     startswith(original, "Missing section:")
    return original
  end
  technical = lowercase(original)
  if occursin("does not exist", technical) || occursin("no such file", technical)
    return "A required input file could not be found."
  elseif occursin("json", technical) &&
         (occursin("parse", technical) || occursin("invalid", technical))
    return "An input file is not valid JSON."
  elseif occursin("same run", technical) ||
         occursin("same calculation", technical) ||
         occursin("different artifacts", technical)
    return "The selected result files do not belong to the same calculation."
  elseif occursin("sha-256", technical) || occursin("hash", technical)
    return "A saved file has changed or does not match the selected input."
  elseif occursin("schema", technical) || occursin("file format", technical)
    return "An input or saved result does not use the expected file format."
  elseif occursin("permission", technical) || occursin("access denied", technical)
    return "The command does not have permission to use one of the selected files."
  elseif occursin("outside", technical) ||
         occursin("path", technical) ||
         occursin("directory", technical)
    return "One of the selected file locations is not allowed for this command."
  end
  return "The command could not use the supplied input."
end

function plain_error_next_step(exception, fallback)
  exception isa CLIUsageError &&
    return "Provide the required arguments as shown in the example below."
  original = sprint(showerror, exception)
  technical = lowercase(original)
  startswith(original, "The same model file was included twice") &&
    return "Remove the duplicate model-file reference and try again."
  startswith(original, "Missing section:") &&
    return "Add the missing model section and try again."
  startswith(original, "The model description") &&
    return "Make the listed corrections to model.md and try again."
  startswith(original, "The external model description") &&
    return "Choose an existing model.md file and try again."
  (occursin("does not exist", technical) || occursin("no such file", technical)) &&
    return "Check the input-file path and try again."
  occursin("json", technical) &&
    (occursin("parse", technical) || occursin("invalid", technical)) &&
    return "Correct the JSON input and try again."
  (occursin("same run", technical) || occursin("same calculation", technical) ||
   occursin("different artifacts", technical)) &&
    return "Use result files from one calculation and try again."
  (occursin("sha-256", technical) || occursin("hash", technical)) &&
    return "Recreate the changed result file or select its matching input."
  (occursin("schema", technical) || occursin("file format", technical)) &&
    return "Use a result file created by the current project version."
  (occursin("permission", technical) || occursin("access denied", technical)) &&
    return "Check the file permissions and try again."
  (occursin("outside", technical) || occursin("path", technical) ||
   occursin("directory", technical)) &&
    return "Move the input into an allowed project location and try again."
  return fallback
end

function format_user_error(
  exception;
  action = "complete the command",
  next_step = "Check the input files and try again.",
  debug = debug_enabled(),
)
  lines = String[
    "Could not $(action).",
    "Reason: $(plain_error_reason(exception))",
    "Next step: $(plain_error_next_step(exception, next_step))",
  ]
  if exception isa CLIUsageError && !isempty(exception.example)
    push!(lines, "", "Example:", "  $(exception.example)")
  end
  debug && push!(lines, "Technical details: $(sprint(showerror, exception))")
  return join(lines, '\n')
end

function print_user_error(
  io,
  exception;
  action = "complete the command",
  next_step = "Check the input files and try again.",
  debug = debug_enabled(),
)
  println(io, format_user_error(
    exception;
    action = action,
    next_step = next_step,
    debug = debug,
  ))
  return nothing
end

function read_json(path)
  path == "-" && return JSON3.read(read(stdin, String), Dict{String, Any})
  isfile(path) || error("JSON input does not exist: $(path)")
  return JSON3.read(read(path, String), Dict{String, Any})
end

function write_json(path, value)
  encoded = LatticeNumericsHarness.Renderer.canonical_json(value) * "\n"
  if path == "-"
    print(stdout, encoded)
  else
    parent = dirname(abspath(path))
    isdir(parent) || mkpath(parent)
    open(path, "w") do io
      write(io, encoded)
    end
  end
  return value
end

function write_text(path, value)
  text = String(value)
  if path == "-"
    print(stdout, text)
  else
    parent = dirname(abspath(path))
    isdir(parent) || mkpath(parent)
    open(path, "w") do io
      write(io, text)
    end
  end
  return value
end

function byte_vector(value)
  value isa Vector{UInt8} && return value
  value isa AbstractVector{UInt8} && return collect(UInt8, value)
  return collect(codeunits(String(value)))
end

function write_files_transactionally(files)
  normalized = Pair{String, Vector{UInt8}}[]
  seen = Set{String}()
  for entry in files
    destination = abspath(String(first(entry)))
    destination in seen && error("Transactional output repeats path $(destination).")
    push!(seen, destination)
    push!(normalized, destination => byte_vector(last(entry)))
  end
  staged = Dict{String, String}()
  backups = Dict{String, String}()
  installed = String[]
  try
    for (destination, bytes) in normalized
      parent = dirname(destination)
      isdir(parent) || mkpath(parent)
      temporary, io = mktemp(parent)
      try
        write(io, bytes)
        flush(io)
        close(io)
        readback = read(temporary)
        readback == bytes || error("Transactional output readback failed for $(destination).")
        bytes2hex(sha256(readback)) == bytes2hex(sha256(bytes)) ||
          error("Transactional output SHA-256 replay failed for $(destination).")
        if endswith(lowercase(destination), ".json")
          JSON3.read(String(readback))
        end
        staged[destination] = temporary
      catch
        isopen(io) && close(io)
        ispath(temporary) && rm(temporary; force = true)
        rethrow()
      end
    end
    for (destination, _) in normalized
      if ispath(destination)
        backup, io = mktemp(dirname(destination))
        close(io)
        rm(backup; force = true)
        mv(destination, backup)
        backups[destination] = backup
      end
      mv(staged[destination], destination)
      delete!(staged, destination)
      push!(installed, destination)
    end
  catch
    for destination in reverse(installed)
      ispath(destination) && rm(destination; recursive = true, force = true)
    end
    for (destination, backup) in backups
      ispath(backup) && mv(backup, destination; force = true)
    end
    for temporary in values(staged)
      ispath(temporary) && rm(temporary; force = true)
    end
    rethrow()
  end
  for backup in values(backups)
    ispath(backup) && rm(backup; recursive = true, force = true)
  end
  return [destination for (destination, _) in normalized]
end

function write_json_atomic(path, value)
  path == "-" && return write_json(path, value)
  encoded = LatticeNumericsHarness.Renderer.canonical_json(value) * "\n"
  write_files_transactionally([String(path) => encoded])
  return value
end

function write_text_atomic(path, value)
  path == "-" && return write_text(path, value)
  write_files_transactionally([String(path) => String(value)])
  return value
end

function require_arity(
  args,
  minimum,
  maximum,
  usage;
  reason = minimum == maximum ?
    "This command needs $(minimum) input $(minimum == 1 ? "value" : "values")." :
    "This command needs between $(minimum) and $(maximum) input values.",
  example = "julia lattice_numerics/tools/$(usage)",
)
  minimum <= length(args) <= maximum || throw(CLIUsageError(reason, example))
  return args
end

function artifact_envelope(
  request,
  artifact_type,
  data;
  component_id,
  component_version = "2",
  implementation_id = component_id,
  implementation_version = "2",
  implementation_source_path,
)
  metadata = get(request, "envelope", request)
  for key in ("artifact_id", "run_id", "model_snapshot_sha256")
    haskey(metadata, key) || error("Artifact envelope metadata lacks $(key).")
  end
  implementation = get(metadata, "implementation", Dict{String, Any}(
    "implementation_id" => String(implementation_id),
    "version" => String(implementation_version),
    "source_sha256" => bytes2hex(sha256(read(implementation_source_path))),
    "registry_status" => "experimental",
  ))
  return Dict{String, Any}(
    "schema_version" => String(artifact_type),
    "artifact_type" => String(artifact_type),
    "artifact_id" => String(metadata["artifact_id"]),
    "run_id" => String(metadata["run_id"]),
    "producer" => get(metadata, "producer", Dict{String, Any}(
      "kind" => "stage",
      "component_id" => String(component_id),
      "component_version" => String(component_version),
    )),
    "method" => String(get(metadata, "method", "common")),
    "implementation" => implementation,
    "environment" => get(metadata, "environment", Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    )),
    "model_snapshot_sha256" => String(metadata["model_snapshot_sha256"]),
    "parent_artifacts" => get(metadata, "parent_artifacts", Any[]),
    "numerical_controls" => get(metadata, "numerical_controls", Any[]),
    "status" => "COMPLETED",
    "limitations" => get(metadata, "limitations", Any[]),
    "payloads" => get(metadata, "payloads", Any[]),
    "data" => data,
  )
end

function run_cli(
  main_function,
  args;
  action = "complete the command",
  next_step = "Check the input files and try again.",
  error_io = stderr,
)
  try
    main_function(args)
  catch exception
    print_user_error(
      error_io,
      exception;
      action = action,
      next_step = next_step,
    )
    return 1
  end
  return 0
end

end
