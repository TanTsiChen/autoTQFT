include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA

file_digest(path) = bytes2hex(sha256(read(path)))

function assembly_main(args)
  require_arity(args, 1, 2, "assemble_diagnostics.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  registries = LatticeNumericsHarness.load_harness_registries()
  suite_id = String(request["suite_id"])
  haskey(registries.suites_by_id, suite_id) || error("Unknown v2 suite: $(suite_id)")
  scopes = haskey(request, "scopes") ? request["scopes"] :
    haskey(request, "scope") ? Any[request["scope"]] : Any[]
  diagnostic = LatticeNumericsHarness.assemble_complete_observable_diagnostic(
    registries.suites_by_id[suite_id], request["criteria"], registries.criteria_by_id;
    policy_registry = registries.policies_by_id,
    policy_sources = get(request, "policy_sources", Dict{String, Any}()),
    scopes = scopes,
    contexts = get(request, "contexts", get(request, "context", Dict{String, Any}())),
    criterion_registry_version = get(registries.criterion_document, "registry_version", "2"),
    criterion_registry_sha256 = file_digest(joinpath(
      registries.root, "lattice_numerics", "library", "common", "diagnostics",
      "criterion_registry_v2.toml",
    )),
    suite_contract_sha256 = file_digest(joinpath(
      registries.root, split(String(registries.suites_by_id[suite_id]["path"]), '/')...,
    )),
    source_adapter_sha256 = file_digest(joinpath(
      registries.root, "lattice_numerics", "harness", "src", "diagnostics", "SourceResolver.jl",
    )),
    diagnostic_instance_id = get(request, "diagnostic_instance_id", nothing),
    diagnostic_scope = get(request, "scope", nothing),
  )
  result = get(request, "emit_data_only", false) ? diagnostic : artifact_envelope(
    request,
    "observable-diagnostic-v2",
    diagnostic;
    component_id = "observable_diagnostic_assembler",
    implementation_source_path = @__FILE__,
  )
  write_json(output, result)
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(assembly_main, ARGS))
end
