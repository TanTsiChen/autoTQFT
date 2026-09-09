module DiagnosticCLICommon

using JSON3
using SHA

include(joinpath(@__DIR__, "..", "harness", "src", "LatticeNumericsHarness.jl"))
using .LatticeNumericsHarness

export LatticeNumericsHarness, read_json, write_json, write_text,
  write_json_atomic, write_text_atomic, write_files_transactionally,
  CLIUsageError, debug_enabled, format_user_error, print_user_error,
  require_arity, run_cli, artifact_envelope

include(joinpath(@__DIR__, "cli_user_errors.jl"))
using .CLIUserErrors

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
