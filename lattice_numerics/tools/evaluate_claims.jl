include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA

file_digest(path) = bytes2hex(sha256(read(path)))

function claim_main(args)
  require_arity(args, 1, 2, "evaluate_claims.jl <request.json> [output.json|-]")
  request = read_json(args[1])
  output = length(args) == 2 ? args[2] : "-"
  registries = LatticeNumericsHarness.load_harness_registries()
  single_claim = haskey(request, "claim_id")
  if single_claim
    claim_id = String(request["claim_id"])
    haskey(registries.claims_by_id, claim_id) || error("Unknown v2 claim: $(claim_id)")
    result = LatticeNumericsHarness.evaluate_claim(
      registries.claims_by_id[claim_id], request["criterion_status_snapshot"],
      request["candidate_scopes"],
    )
  else
    claim_ids = haskey(request, "claim_ids") ? String.(request["claim_ids"]) :
      sort!(collect(keys(registries.claims_by_id)))
    unknown = setdiff(Set(claim_ids), Set(keys(registries.claims_by_id)))
    isempty(unknown) || error("Unknown v2 claims: $(sort!(collect(unknown)))")
    rules = Any[registries.claims_by_id[id] for id in claim_ids]
    diagnostics_root = joinpath(
      registries.root, "lattice_numerics", "library", "common", "diagnostics",
    )
    result = LatticeNumericsHarness.assemble_claim_ledger(
      rules,
      request["criterion_status_snapshot"],
      request["candidate_scopes"];
      registry_version = get(registries.claim_document, "registry_version", "2"),
      registry_sha256 = file_digest(joinpath(diagnostics_root, "claim_registry_v2.toml")),
      criterion_registry_version = get(
        registries.criterion_document, "registry_version", "2",
      ),
      criterion_registry_sha256 = file_digest(joinpath(
        diagnostics_root, "criterion_registry_v2.toml",
      )),
    )
  end
  output_value = single_claim || get(request, "emit_data_only", false) ? result : artifact_envelope(
    request,
    "claim-ledger-v2",
    result;
    component_id = "claim_ledger_evaluator",
    implementation_source_path = @__FILE__,
  )
  write_json(output, output_value)
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(claim_main, ARGS))
end
