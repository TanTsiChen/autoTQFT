module DiagnosticCLICommon

using JSON3
using SHA

include(joinpath(@__DIR__, "..", "harness", "src", "LatticeNumericsHarness.jl"))
using .LatticeNumericsHarness

export LatticeNumericsHarness, read_json, write_json, write_text, require_arity,
  run_cli, artifact_envelope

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

function require_arity(args, minimum, maximum, usage)
  minimum <= length(args) <= maximum || error("Usage: $(usage)")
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

function run_cli(main_function, args)
  try
    main_function(args)
  catch exception
    println(stderr, "ERROR: ", sprint(showerror, exception))
    return 1
  end
  return 0
end

end
