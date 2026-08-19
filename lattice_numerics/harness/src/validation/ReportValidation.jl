module ReportValidation

using ..ApplicabilityResolver
using ..ArtifactClosure
using ..HarnessTypes
using ..MissingDataAssembler
using ..PolicyResolver
using ..SchemaCompatibility
using ..ScopeResolver
using ..SourceResolver

export validate_v2_criterion!, validate_v2_report!

function validate_policy_receipt(record)
  receipt = get(record, "policy_resolution_receipt", nothing)
  status = String(record["status"])
  receipt isa AbstractDict || error("V2 criterion lacks a policy-resolution receipt.")
  String(get(receipt, "criterion_id", record["criterion_id"])) == String(record["criterion_id"]) ||
    error("Policy-resolution receipt binds a different criterion.")
  resolver_id = String(get(receipt, "resolver_id", ""))
  if resolver_id == "registry_directed_policy_resolver"
    String(get(receipt, "resolver_source_sha256", "")) == PolicyResolver.source_sha256() ||
      error("Policy-resolution receipt has a stale resolver source hash.")
  end
  if status in ("PASS", "FAIL")
    String(get(receipt, "resolution_status", "")) == "RESOLVED" ||
      error("Numerical $(status) has an unresolved policy receipt.")
    get(receipt, "selected_origin", nothing) === nothing &&
      error("Resolved policy receipt lacks selected_origin.")
    threshold = get(record, "threshold", nothing)
    resolved = get(receipt, "resolved_threshold", nothing)
    threshold == resolved || error("Criterion threshold differs from its policy receipt.")
    comparison = get(record, "comparison", nothing)
    comparison isa AbstractDict || error("Numerical $(status) lacks a replayable comparison.")
    get(comparison, "right_operand", nothing) == get(threshold, "value", nothing) ||
      error("Criterion comparison does not use the resolved policy threshold.")
    String(get(comparison, "operator", "")) == String(get(threshold, "comparison_operator", "")) ||
      error("Criterion comparison operator differs from its policy receipt.")
  end
  return true
end

function scope_id(value)
  value isa AbstractDict || return String(value)
  return String(get(value, "scope_id", "campaign"))
end

function validate_source_receipt(
  record;
  parent_artifacts = nothing,
  repository_root = nothing,
  model_snapshot_sha256 = nothing,
)
  receipt = get(record, "source_resolution_receipt", nothing)
  receipt isa AbstractDict || error("V2 criterion lacks a source-resolution receipt.")
  String(get(receipt, "criterion_id", "")) == String(record["criterion_id"]) ||
    error("Source-resolution receipt binds a different criterion.")
  adapter_id = String(get(receipt, "source_adapter_id", ""))
  haskey(SourceResolver.SOURCE_ADAPTERS, adapter_id) ||
    error("Source-resolution receipt names an unknown adapter.")
  String(get(receipt, "source_adapter_sha256", "")) == SourceResolver.source_sha256() ||
    error("Source-resolution receipt has a stale adapter source hash.")
  scope_id(get(receipt, "selector_scope", "campaign")) == scope_id(record["scope"]) ||
    error("Source-resolution receipt selects a different criterion scope.")

  source_status = String(get(receipt, "resolution_status", ""))
  criterion_status = String(record["status"])
  allowed = if criterion_status in ("PASS", "FAIL", "REPORTED")
    Set(["RESOLVED"])
  elseif criterion_status == "NOT_APPLICABLE"
    Set(["RESOLVED", "NOT_REQUIRED"])
  elseif criterion_status == "INSUFFICIENT_DATA"
    Set(["MISSING"])
  elseif criterion_status == "NOT_EVALUATED"
    Set(["RESOLVED"])
  else
    Set(["RESOLVED", "AMBIGUOUS", "INVALID"])
  end
  source_status in allowed || error(
    "Criterion status $(criterion_status) is incompatible with source status $(source_status).",
  )
  selected = get(receipt, "selected_sources", Any[])
  get(record, "source_artifacts", Any[]) == selected ||
    error("Criterion source_artifacts differ from the source-resolution receipt.")
  if source_status == "RESOLVED"
    parent_artifacts === nothing || ArtifactClosure.validate_source_receipt_closure(
      receipt,
      parent_artifacts;
      repository_root = repository_root,
      expected_raw_value = get(get(record, "raw_result", Dict()), "value", nothing),
      compare_expected_raw_value = get(record, "raw_result", nothing) isa AbstractDict,
      phase = String(get(record, "evaluation_phase", "BLIND")),
      model_snapshot_sha256 = model_snapshot_sha256,
    )
  elseif !isempty(selected)
    error("An unresolved source receipt cannot carry selected sources.")
  end
  return true
end

function validate_v2_criterion!(
  record;
  parent_artifacts = nothing,
  repository_root = nothing,
  model_snapshot_sha256 = nothing,
)
  ApplicabilityResolver.validate_criterion_state!(record)
  validate_policy_receipt(record)
  status = String(record["status"])
  if status == "INSUFFICIENT_DATA"
    requirement = get(record, "data_requirement", Dict())
    get(requirement, "satisfied", true) === false ||
      error("INSUFFICIENT_DATA must bind an unsatisfied data requirement.")
    isempty(get(requirement, "missing_inputs", Any[])) &&
      error("INSUFFICIENT_DATA must identify missing inputs.")
  end
  validate_source_receipt(
    record;
    parent_artifacts = parent_artifacts,
    repository_root = repository_root,
    model_snapshot_sha256 = model_snapshot_sha256,
  )
  return record
end

function diagnostic_data(diagnostic)
  return haskey(diagnostic, "data") ? diagnostic["data"] : diagnostic
end

function validate_count_record(recorded, rows, statuses, label)
  for status in statuses
    count(row -> String(row["status"]) == status, rows) == Int(recorded[status]) ||
      error("$(label) count mismatch for $(status).")
  end
  Int(recorded["total"]) == length(rows) || error("$(label) total count mismatch.")
  return true
end

function validate_v2_report!(
  report,
  diagnostics,
  claim_ledger;
  rendering_receipt = nothing,
  repository_root = nothing,
)
  SchemaCompatibility.schema_family(report) == "v2" || error("Report is not a v2 artifact.")
  all(diagnostic -> SchemaCompatibility.schema_family(diagnostic) == "v2", diagnostics) ||
    error("A v2 report cannot mix v1 observable diagnostics.")
  SchemaCompatibility.schema_family(claim_ledger) == "v2" ||
    error("A v2 report cannot bind a v1 claim ledger.")
  rendering_receipt === nothing || SchemaCompatibility.schema_family(rendering_receipt) == "v2" ||
    error("A v2 report cannot bind a v1 rendering receipt.")

  report_data = diagnostic_data(report)
  diagnostic_references = Dict{String, Any}()
  for reference in report_data["observable_diagnostics"]
    id = String(reference["artifact_id"])
    haskey(diagnostic_references, id) && error("Report repeats an observable diagnostic.")
    String(reference["evaluation_phase"]) == "BLIND" ||
      error("Report blind diagnostic reference has a post-seal phase.")
    diagnostic_references[id] = reference
  end
  all_ids = Set{Tuple{String, String, String}}()
  criterion_index = Dict{Tuple{String, String}, Any}()
  accumulated_criteria = Any[]
  for diagnostic in diagnostics
    data = diagnostic_data(diagnostic)
    diagnostic_id = String(diagnostic["artifact_id"])
    haskey(diagnostic_references, diagnostic_id) ||
      error("Loaded diagnostic is not referenced by the report.")
    reference = diagnostic_references[diagnostic_id]
    for key in ("diagnostic_instance_id", "observable_id", "suite_id")
      String(reference[key]) == String(data[key]) ||
        error("Report diagnostic reference differs at $(key).")
    end
    String(reference["scope_id"]) == scope_id(data["scope"]) ||
      error("Report diagnostic reference differs at scope_id.")
    String(data["evaluation_phase"]) == "BLIND" ||
      error("Blind diagnostic has a post-seal evaluation phase.")
    coverage = get(data, "coverage", Dict())
    get(coverage, "complete", false) === true || error("Observable diagnostic coverage is incomplete.")
    parents = get(diagnostic, "parent_artifacts", nothing)
    for criterion in get(data, "criteria", Any[])
      validate_v2_criterion!(
        criterion;
        parent_artifacts = parents,
        repository_root = repository_root,
        model_snapshot_sha256 = get(diagnostic, "model_snapshot_sha256", nothing),
      )
      key = (
        String(criterion["criterion_id"]), begin
          scope = get(criterion, "scope", Dict("scope_id" => "campaign"))
          scope isa AbstractDict ? String(get(scope, "scope_id", "campaign")) : String(scope)
        end,
        diagnostic_id,
      )
      key in all_ids && error("Duplicate criterion/diagnostic/scope key.")
      push!(all_ids, key)
      criterion_key = (String(criterion["criterion_instance_id"]), diagnostic_id)
      haskey(criterion_index, criterion_key) &&
        error("Duplicate criterion instance within an observable diagnostic.")
      criterion_index[criterion_key] = criterion
      push!(accumulated_criteria, criterion)
    end
    validate_count_record(
      data["criterion_counts"], data["criteria"], HarnessTypes.CRITERION_STATUSES,
      "Observable diagnostic",
    )
  end
  Set(keys(diagnostic_references)) == Set(String(diagnostic["artifact_id"]) for diagnostic in diagnostics) ||
    error("Report diagnostic reference set differs from the loaded diagnostics.")
  validate_count_record(
    report_data["criterion_counts"], accumulated_criteria, HarnessTypes.CRITERION_STATUSES,
    "Report criterion",
  )

  claim_reference = report_data["claim_ledger"]
  String(claim_reference["artifact_id"]) == String(claim_ledger["artifact_id"]) ||
    error("Report claim-ledger reference binds a different artifact.")
  claims = get(diagnostic_data(claim_ledger), "claims", Any[])
  for claim in claims
    haskey(claim, "scope_selection_receipt") || error("V2 claim lacks a scope-selection receipt.")
    receipt = claim["scope_selection_receipt"]
    haskey(receipt, "candidate_scopes") && haskey(receipt, "selected_scope_ids") ||
      error("V2 claim has an incomplete scope-selection receipt.")
    quantifier_result = get(receipt, "quantifier_result", nothing)
    quantifier_result isa AbstractDict && haskey(quantifier_result, "satisfied") ||
      error("V2 claim lacks a replayable quantifier result.")
    String(claim["scope_selector"]) in HarnessTypes.SCOPE_SELECTORS ||
      error("V2 claim has an invalid scope selector.")
    String(claim["quantifier"]) in HarnessTypes.QUANTIFIERS ||
      error("V2 claim has an invalid quantifier.")
    String(receipt["resolver_source_sha256"]) == ScopeResolver.scope_resolver_sha256() ||
      error("V2 claim has a stale scope-resolver source hash.")
    receipt["criterion_status_snapshot"] == claim["criterion_status_snapshot"] ||
      error("Claim snapshot differs from its scope-selection receipt.")
    candidate_scope_ids = String[scope_id(candidate["scope"]) for candidate in receipt["candidate_scopes"]]
    candidate_scope_ids == sort(candidate_scope_ids) ||
      error("Claim candidate scopes are not in deterministic order.")
    selected_scope_ids = String.(receipt["selected_scope_ids"])
    selected_scope_ids == sort(selected_scope_ids) ||
      error("Claim selected scopes are not in deterministic order.")
    eligible_scope_ids = String[
      scope_id(candidate["scope"]) for candidate in receipt["candidate_scopes"] if
      get(candidate, "eligible", false) === true
    ]
    eligible_scope_ids == selected_scope_ids ||
      error("Claim selected scopes differ from its eligible candidate set.")
    satisfied = Bool(quantifier_result["satisfied"])
    (String(claim["status"]) == "ESTABLISHED") == satisfied ||
      error("Claim establishment does not replay from its quantifier result.")
    expected_final = String(claim["status"]) == "ESTABLISHED" ? true :
      String(claim["status"]) == "CONTRADICTED" ? false : nothing
    receipt["final_decision_rule_result"] === expected_final ||
      error("Claim final decision result is inconsistent with its status.")
    for snapshot in claim["criterion_status_snapshot"]
      diagnostic_id = String(snapshot["observable_diagnostic_artifact_id"])
      key = (String(snapshot["criterion_instance_id"]), diagnostic_id)
      haskey(criterion_index, key) ||
        error("Claim snapshot does not resolve to an emitted criterion instance.")
      criterion = criterion_index[key]
      for field in ("criterion_id", "criterion_version", "status", "evaluation_phase")
        String(snapshot[field]) == String(criterion[field]) ||
          error("Claim snapshot differs from its criterion at $(field).")
      end
      snapshot["scope"] == criterion["scope"] ||
        error("Claim snapshot differs from its criterion scope.")
      reference = diagnostic_references[diagnostic_id]
      for (snapshot_field, reference_field) in (
        ("observable_diagnostic_artifact_type", "artifact_type"),
        ("observable_diagnostic_artifact_id", "artifact_id"),
        ("observable_diagnostic_path", "path"),
        ("observable_diagnostic_sha256", "sha256"),
      )
        String(snapshot[snapshot_field]) == String(reference[reference_field]) ||
          error("Claim snapshot diagnostic reference differs at $(snapshot_field).")
      end
    end
  end
  claim_data = diagnostic_data(claim_ledger)
  validate_count_record(
    claim_data["claim_counts"], claims, HarnessTypes.CLAIM_STATUSES, "Claim ledger",
  )
  validate_count_record(
    report_data["claim_counts"], claims, HarnessTypes.CLAIM_STATUSES, "Report claim",
  )
  report_data["missing_data_ledger"] ==
    MissingDataAssembler.assemble_missing_data_ledger(diagnostics) ||
    error("Report missing-data ledger does not replay from emitted criteria.")

  if rendering_receipt !== nothing
    rendering_data = diagnostic_data(rendering_receipt)
    String(rendering_data["source_report_artifact_id"]) == String(report["artifact_id"]) ||
      error("Rendering receipt binds a different report artifact.")
    String(rendering_data["output_markdown_path"]) ==
      String(report_data["rendered_markdown_path"]) ||
      error("Rendering receipt output path differs from the report Markdown path.")
    String(rendering_data["output_markdown_sha256"]) ==
      String(report_data["rendered_markdown_sha256"]) ||
      error("Rendering receipt output hash differs from the report Markdown hash.")
  end
  return true
end

end
