module ReportAssembler

using SHA
using ..MissingDataAssembler: assemble_missing_data_ledger

export assemble_comprehensive_report, assemble_comprehensive_report_artifact,
  assemble_report_envelope

const CRITERION_STATUSES = (
  "PASS", "FAIL", "REPORTED", "INSUFFICIENT_DATA", "NOT_EVALUATED",
  "NOT_APPLICABLE", "UNRESOLVED",
)
const CLAIM_STATUSES = (
  "ESTABLISHED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NOT_EVALUATED",
  "NOT_APPLICABLE", "UNRESOLVED",
)
const REPORT_LEDGER_ROLES = Set([
  "SOURCE", "BLIND_DIAGNOSTIC", "CLAIM_LEDGER", "VALIDATION_RECEIPT",
  "BENCHMARK_ELIGIBILITY", "POST_SEAL_BENCHMARK", "PAYLOAD",
])

string_dict(value) = Dict{String, Any}(String(key) => child for (key, child) in value)

function require_fields(value, fields, label)
  value isa AbstractDict || error("$(label) must be an object.")
  for field in fields
    haskey(value, field) || error("$(label) lacks $(field).")
  end
  return value
end

artifact_data(artifact) = haskey(artifact, "data") ? artifact["data"] : artifact

function binding_parts(binding, label)
  require_fields(binding, ["path", "sha256"], label)
  artifact = haskey(binding, "artifact") ? binding["artifact"] : binding
  require_fields(
    artifact,
    ["artifact_type", "artifact_id", "schema_version", "status", "data"],
    "$(label).artifact",
  )
  String(artifact["artifact_type"]) == String(artifact["schema_version"]) ||
    error("$(label) artifact type and schema version differ.")
  String(artifact["status"]) == "COMPLETED" ||
    error("$(label) must bind a completed artifact.")
  return artifact, String(binding["path"]), String(binding["sha256"])
end

function reference(binding, label; expected_type = nothing)
  artifact, path, digest = binding_parts(binding, label)
  expected_type === nothing || String(artifact["artifact_type"]) == expected_type ||
    error("$(label) must bind $(expected_type).")
  return Dict{String, Any}(
    "artifact_type" => String(artifact["artifact_type"]),
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => path,
    "sha256" => digest,
  )
end

function count_statuses(items, statuses, label)
  counts = Dict{String, Any}(status => 0 for status in statuses)
  for item in items
    status = String(item["status"])
    haskey(counts, status) || error("Unknown $(label) status: $(status)")
    counts[status] = Int(counts[status]) + 1
  end
  counts["total"] = length(items)
  return counts
end

function assert_declared_counts(declared, observed, label)
  for (status, count) in observed
    Int(get(declared, status, -1)) == Int(count) ||
      error("$(label) count mismatch for $(status).")
  end
  return true
end

function diagnostic_reference(binding, index)
  artifact, path, digest = binding_parts(binding, "diagnostics[$(index)]")
  String(artifact["artifact_type"]) == "observable-diagnostic-v2" ||
    error("A comprehensive v2 report may reference only observable-diagnostic-v2 artifacts.")
  data = artifact_data(artifact)
  String(data["evaluation_phase"]) == "BLIND" ||
    error("Blind diagnostics cannot contain post-seal benchmark results.")
  return Dict{String, Any}(
    "artifact_type" => "observable-diagnostic-v2",
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => path,
    "sha256" => digest,
    "diagnostic_instance_id" => String(data["diagnostic_instance_id"]),
    "observable_id" => String(data["observable_id"]),
    "suite_id" => String(data["suite_id"]),
    "scope_id" => String(data["scope"]["scope_id"]),
    "evaluation_phase" => "BLIND",
  )
end

function benchmark_reference(binding, index)
  artifact, path, digest = binding_parts(binding, "post_seal_benchmark_appendices[$(index)]")
  String(artifact["artifact_type"]) == "observable-diagnostic-v2" ||
    error("A benchmark appendix must be an observable-diagnostic-v2 artifact.")
  data = artifact_data(artifact)
  String(data["evaluation_phase"]) == "POST_SEAL_BENCHMARK" ||
    error("A benchmark appendix must be evaluated post-seal.")
  String(data["suite_id"]) == "benchmark_comparison" ||
    error("A benchmark appendix must use the benchmark_comparison suite.")
  eligibility_id = get(binding, "eligibility_receipt_artifact_id", nothing)
  eligibility_hash = get(binding, "eligibility_receipt_sha256", nothing)
  eligibility_path = get(binding, "eligibility_receipt_path", nothing)
  eligibility_type = get(binding, "eligibility_receipt_artifact_type", nothing)
  eligibility_id === nothing && error("Benchmark appendix lacks an eligibility receipt ID.")
  eligibility_hash === nothing && error("Benchmark appendix lacks an eligibility receipt hash.")
  eligibility_path === nothing && error("Benchmark appendix lacks an eligibility receipt path.")
  eligibility_type === nothing && error("Benchmark appendix lacks an eligibility receipt artifact type.")
  String(eligibility_type) == "benchmark-eligibility-receipt-v1" ||
    error("Benchmark appendix requires benchmark-eligibility-receipt-v1.")
  return Dict{String, Any}(
    "artifact_type" => "observable-diagnostic-v2",
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => path,
    "sha256" => digest,
    "suite_id" => "benchmark_comparison",
    "evaluation_phase" => "POST_SEAL_BENCHMARK",
    "eligibility_receipt_artifact_id" => String(eligibility_id),
    "eligibility_receipt_sha256" => String(eligibility_hash),
  )
end

function payload_key(payload)
  return (String(payload["path"]), String(payload["sha256"]), String(payload["role"]))
end

function collect_payloads(diagnostics)
  by_path = Dict{String, Any}()
  for diagnostic in diagnostics
    for payload in get(artifact_data(diagnostic), "payload_summary", Any[])
      normalized = string_dict(payload)
      path = String(normalized["path"])
      if haskey(by_path, path)
        payload_key(by_path[path]) == payload_key(normalized) ||
          error("Conflicting payload summaries share path $(path).")
      else
        by_path[path] = normalized
      end
    end
  end
  return sort!(collect(values(by_path)); by = payload_key)
end

function ledger_entry(reference, role; scientific_roles = Any[])
  role in REPORT_LEDGER_ROLES || error("Invalid report artifact-ledger role: $(role)")
  result = Dict{String, Any}(
    "artifact_type" => String(reference["artifact_type"]),
    "artifact_id" => String(reference["artifact_id"]),
    "path" => String(reference["path"]),
    "sha256" => String(reference["sha256"]),
    "role" => role,
  )
  isempty(scientific_roles) ||
    (result["scientific_roles"] = sort!(unique(String.(scientific_roles))))
  return result
end

function artifact_ledger(diagnostic_bindings, claim_binding, benchmark_bindings, payloads, extras)
  entries = Any[]
  for (index, binding) in enumerate(diagnostic_bindings)
    artifact, _, _ = binding_parts(binding, "diagnostics[$(index)]")
    push!(entries, ledger_entry(reference(binding, "diagnostics[$(index)]"), "BLIND_DIAGNOSTIC"))
    for parent in get(artifact, "parent_artifacts", Any[])
      push!(entries, ledger_entry(parent, "SOURCE"))
    end
  end
  push!(entries, ledger_entry(reference(claim_binding, "claim_ledger"), "CLAIM_LEDGER"))
  for (index, binding) in enumerate(benchmark_bindings)
    push!(entries, ledger_entry(
      reference(binding, "post_seal_benchmark_appendices[$(index)]"),
      "POST_SEAL_BENCHMARK",
    ))
    eligibility_reference = Dict{String, Any}(
      "artifact_type" => String(binding["eligibility_receipt_artifact_type"]),
      "artifact_id" => String(binding["eligibility_receipt_artifact_id"]),
      "path" => String(binding["eligibility_receipt_path"]),
      "sha256" => String(binding["eligibility_receipt_sha256"]),
    )
    push!(entries, ledger_entry(eligibility_reference, "BENCHMARK_ELIGIBILITY"))
  end
  for payload in payloads
    role_id = replace(String(payload["role"]), r"[^a-z0-9._-]" => "_")
    payload_ref = Dict{String, Any}(
      "artifact_type" => "diagnostic-payload-v1",
      "artifact_id" => "payload.$(role_id).$(String(payload["sha256"])[1:16])",
      "path" => String(payload["path"]),
      "sha256" => String(payload["sha256"]),
    )
    push!(entries, ledger_entry(payload_ref, "PAYLOAD"))
  end
  for extra in extras
    require_fields(extra, ["artifact_type", "artifact_id", "path", "sha256", "role"], "artifact_ledger entry")
    push!(entries, string_dict(extra))
  end

  by_identity = Dict{Tuple{String, String, String}, Any}()
  for entry in entries
    key = (String(entry["artifact_id"]), String(entry["path"]), String(entry["role"]))
    if haskey(by_identity, key)
      String(by_identity[key]["sha256"]) == String(entry["sha256"]) ||
        error("Conflicting artifact-ledger hashes for $(key).")
      roles = union(
        Set(String.(get(by_identity[key], "scientific_roles", Any[]))),
        Set(String.(get(entry, "scientific_roles", Any[]))),
      )
      isempty(roles) || (by_identity[key]["scientific_roles"] = sort!(collect(roles)))
    else
      by_identity[key] = entry
    end
  end
  return sort!(collect(values(by_identity)); by = entry -> (
    String(entry["role"]), String(entry["artifact_type"]),
    String(entry["artifact_id"]), String(entry["path"]),
  ))
end

function consistent_value(values, label)
  unique_values = unique(values)
  length(unique_values) == 1 || error("Inconsistent $(label) values across report inputs.")
  return only(unique_values)
end

function assemble_comprehensive_report(
  metadata,
  diagnostic_bindings,
  claim_binding;
  post_seal_benchmark_appendices = Any[],
  additional_artifact_ledger = Any[],
)
  require_fields(
    metadata,
    [
      "report_id", "model_id", "model_snapshot_sha256", "run_or_campaign_ids",
      "system_sizes", "resource_profile_id", "resource_probe_id",
      "implementation_hashes", "rendered_markdown_path", "rendered_markdown_sha256",
    ],
    "report metadata",
  )
  isempty(diagnostic_bindings) && error("A comprehensive report requires a blind diagnostic.")
  claim_artifact, _, _ = binding_parts(claim_binding, "claim_ledger")
  String(claim_artifact["artifact_type"]) == "claim-ledger-v2" ||
    error("A comprehensive v2 report requires claim-ledger-v2.")

  diagnostics = Any[]
  diagnostic_references = Any[]
  all_criteria = Any[]
  for (index, binding) in enumerate(diagnostic_bindings)
    artifact, _, _ = binding_parts(binding, "diagnostics[$(index)]")
    data = artifact_data(artifact)
    String(data["criterion_registry_version"]) == "2" ||
      error("A v2 report cannot bind a non-v2 criterion registry.")
    Bool(data["coverage"]["complete"]) || error("Observable diagnostic coverage is incomplete.")
    observed = count_statuses(data["criteria"], CRITERION_STATUSES, "criterion")
    assert_declared_counts(data["criterion_counts"], observed, "observable diagnostic")
    append!(all_criteria, data["criteria"])
    push!(diagnostics, artifact)
    push!(diagnostic_references, diagnostic_reference(binding, index))
  end
  sort!(diagnostic_references; by = item -> (
    String(item["suite_id"]), String(item["scope_id"]),
    String(item["diagnostic_instance_id"]), String(item["artifact_id"]),
  ))
  diagnostic_keys = [
    (String(item["diagnostic_instance_id"]), String(item["artifact_id"]))
    for item in diagnostic_references
  ]
  length(unique(diagnostic_keys)) == length(diagnostic_keys) ||
    error("A report cannot bind a diagnostic artifact/instance pair twice.")

  claim_data = artifact_data(claim_artifact)
  claims = get(claim_data, "claims", Any[])
  claim_counts = count_statuses(claims, CLAIM_STATUSES, "claim")
  assert_declared_counts(claim_data["claim_counts"], claim_counts, "claim ledger")
  criterion_counts = count_statuses(all_criteria, CRITERION_STATUSES, "criterion")
  criterion_hash = consistent_value(
    String[artifact_data(diagnostic)["criterion_registry_sha256"] for diagnostic in diagnostics],
    "criterion-registry SHA-256",
  )
  String(claim_data["criterion_registry_sha256"]) == criterion_hash ||
    error("Claim ledger and diagnostics bind different criterion registries.")

  payloads = collect_payloads(diagnostics)
  benchmark_references = Any[
    benchmark_reference(binding, index)
    for (index, binding) in enumerate(post_seal_benchmark_appendices)
  ]
  sort!(benchmark_references; by = item -> String(item["artifact_id"]))
  ledger = artifact_ledger(
    diagnostic_bindings, claim_binding, post_seal_benchmark_appendices,
    payloads, additional_artifact_ledger,
  )

  run_ids = sort!(unique(String.(metadata["run_or_campaign_ids"])))
  sizes = sort!(unique(String.(metadata["system_sizes"])))
  implementation_hashes = sort!(unique(String.(metadata["implementation_hashes"])))
  isempty(run_ids) && error("A report requires at least one run or campaign ID.")
  isempty(sizes) && error("A report requires at least one system size.")
  isempty(implementation_hashes) && error("A report requires an implementation hash.")

  return Dict{String, Any}(
    "report_id" => String(metadata["report_id"]),
    "model_id" => String(metadata["model_id"]),
    "model_snapshot_sha256" => String(metadata["model_snapshot_sha256"]),
    "run_or_campaign_ids" => run_ids,
    "system_sizes" => sizes,
    "resource_profile_id" => String(metadata["resource_profile_id"]),
    "resource_probe_id" => String(metadata["resource_probe_id"]),
    "implementation_hashes" => implementation_hashes,
    "criterion_registry_version" => "2",
    "criterion_registry_sha256" => criterion_hash,
    "claim_registry_version" => "2",
    "claim_registry_sha256" => String(claim_data["registry_sha256"]),
    "observable_diagnostics" => diagnostic_references,
    "claim_ledger" => reference(claim_binding, "claim_ledger"; expected_type = "claim-ledger-v2"),
    "criterion_counts" => criterion_counts,
    "claim_counts" => claim_counts,
    "missing_data_ledger" => assemble_missing_data_ledger(diagnostics),
    "artifact_ledger" => ledger,
    "report_payloads" => payloads,
    "post_seal_benchmark_appendices" => benchmark_references,
    "rendered_markdown_path" => String(metadata["rendered_markdown_path"]),
    "rendered_markdown_sha256" => String(metadata["rendered_markdown_sha256"]),
  )
end

function parent_references_from_report(data)
  roles = Set([
    "BLIND_DIAGNOSTIC", "CLAIM_LEDGER", "BENCHMARK_ELIGIBILITY",
    "POST_SEAL_BENCHMARK",
  ])
  return Any[
    Dict{String, Any}(
      "artifact_type" => String(entry["artifact_type"]),
      "artifact_id" => String(entry["artifact_id"]),
      "path" => String(entry["path"]),
      "sha256" => String(entry["sha256"]),
    )
    for entry in data["artifact_ledger"] if String(entry["role"]) in roles
  ]
end

function assemble_report_envelope(data; metadata = Dict{String, Any}())
  source_hash = bytes2hex(sha256(read(@__FILE__)))
  report_id = String(data["report_id"])
  run_ids = String.(data["run_or_campaign_ids"])
  implementation = get(metadata, "implementation", Dict{String, Any}(
    "implementation_id" => "comprehensive_report_assembler",
    "version" => "2",
    "source_sha256" => source_hash,
    "registry_status" => "experimental",
  ))
  producer = get(metadata, "producer", Dict{String, Any}(
    "kind" => "workflow",
    "component_id" => "comprehensive_report_assembler",
    "component_version" => "2",
  ))
  environment = get(metadata, "environment", Dict{String, Any}(
    "environment_id" => "diagnostics",
    "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
  ))
  return Dict{String, Any}(
    "schema_version" => "comprehensive-topology-report-v2",
    "artifact_type" => "comprehensive-topology-report-v2",
    "artifact_id" => String(get(metadata, "artifact_id", report_id)),
    "run_id" => String(get(metadata, "run_id", first(run_ids))),
    "producer" => string_dict(producer),
    "method" => String(get(metadata, "method", "common")),
    "implementation" => string_dict(implementation),
    "environment" => string_dict(environment),
    "model_snapshot_sha256" => String(data["model_snapshot_sha256"]),
    "parent_artifacts" => get(metadata, "parent_artifacts", parent_references_from_report(data)),
    "numerical_controls" => get(metadata, "numerical_controls", Any[]),
    "status" => "COMPLETED",
    "limitations" => sort!(unique(String.(get(metadata, "limitations", Any[])))),
    # Scientific payloads remain owned by their diagnostic artifacts and are
    # referenced through report_payloads/artifact_ledger; the report envelope
    # does not re-declare or mutate them.
    "payloads" => get(metadata, "payloads", Any[]),
    "data" => data,
  )
end

function assemble_comprehensive_report_artifact(
  metadata,
  diagnostic_bindings,
  claim_binding;
  post_seal_benchmark_appendices = Any[],
  additional_artifact_ledger = Any[],
  envelope_metadata = Dict{String, Any}(),
)
  data = assemble_comprehensive_report(
    metadata, diagnostic_bindings, claim_binding;
    post_seal_benchmark_appendices = post_seal_benchmark_appendices,
    additional_artifact_ledger = additional_artifact_ledger,
  )
  return assemble_report_envelope(data; metadata = envelope_metadata)
end

end
