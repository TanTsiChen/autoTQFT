using Test
using TOML
using SHA
import JSON3

if !isdefined(@__MODULE__, :validate_registered_schema)
  include(joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl"))
end

const FCI_E2E_FIXTURE_ROOT = normpath(joinpath(@__DIR__, "..", "fixtures"))
const FCI_E2E_FIXTURE_IDS = [
  "honeycomb_fermion_nu_third_regression_v1",
  "checkerboard_boson_nu_quarter_regression_v1",
  "honeycomb_boson_nu_half_legacy_regression_v1",
]
const FCI_E2E_SCHEMA_ROOT = normpath(joinpath(
  @__DIR__, "..", "..", "..", "library", "common", "artifacts", "schemas",
))

fci_e2e_sha256(path) = bytes2hex(sha256(read(path)))
fci_e2e_tag(value) = replace(lowercase(String(value)), r"[^a-z0-9._-]" => "-")

function fci_e2e_write_json(path, value)
  mkpath(dirname(path))
  open(path, "w") do io
    write(io, LatticeNumericsHarness.Renderer.canonical_json(value), '\n')
  end
  return path
end

function fci_e2e_reference(artifact, path, repository_path)
  return Dict{String, Any}(
    "artifact_type" => String(artifact["artifact_type"]),
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => String(repository_path),
    "sha256" => fci_e2e_sha256(path),
  )
end

function fci_e2e_envelope(
  artifact_type,
  artifact_id,
  run_id,
  model_snapshot_sha256,
  data;
  parents = Any[],
  component_id = "fci-e2e-regression",
  component_version = "2",
  method = "ed",
  limitations = Any[],
)
  source_path = joinpath(
    @__DIR__, "..", "..", "src", "LatticeNumericsHarness.jl",
  )
  return Dict{String, Any}(
    "schema_version" => String(artifact_type),
    "artifact_type" => String(artifact_type),
    "artifact_id" => String(artifact_id),
    "run_id" => String(run_id),
    "producer" => Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => String(component_id),
      "component_version" => String(component_version),
    ),
    "method" => String(method),
    "implementation" => Dict{String, Any}(
      "implementation_id" => String(component_id),
      "version" => String(component_version),
      "source_sha256" => fci_e2e_sha256(source_path),
      "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => String(model_snapshot_sha256),
    "parent_artifacts" => Any[parents...],
    "numerical_controls" => Any[],
    "status" => "COMPLETED",
    "limitations" => sort!(unique(String.(limitations))),
    "payloads" => Any[],
    "data" => data,
  )
end

function fci_e2e_schema_path(artifact_type)
  return joinpath(FCI_E2E_SCHEMA_ROOT, "$(artifact_type).schema.json")
end

function fci_e2e_validate_artifact(artifact)
  validate_registered_schema(
    artifact,
    fci_e2e_schema_path(String(artifact["artifact_type"])),
  )
  validate_artifact_semantics(artifact)
  return true
end

function fci_e2e_complex_matrix(table, real_key, imaginary_key)
  real_rows = table[real_key]
  imaginary_rows = table[imaginary_key]
  length(real_rows) == length(imaginary_rows) ||
    error("FCI fixture complex-matrix rows differ.")
  return [
    ComplexF64(real_rows[row][column], imaginary_rows[row][column])
    for row in eachindex(real_rows), column in eachindex(first(real_rows))
  ]
end

function fci_e2e_complex_record(matrix)
  return Dict{String, Any}(
    "real" => [Float64[real(value) for value in row] for row in eachrow(matrix)],
    "imaginary" => [Float64[imag(value) for value in row] for row in eachrow(matrix)],
  )
end

function fci_e2e_mes_candidates(cut)
  matrix = fci_e2e_complex_matrix(
    cut, "coefficient_matrix_real", "coefficient_matrix_imag",
  )
  return [
    LatticeNumericsHarness.MESCandidate(
      "$(cut["cut_id"])-candidate-$(column)",
      "$(cut["cut_id"])-cluster-$(column)",
      String(cut["cut_id"]),
      Float64(cut["entropies"][column]),
      matrix[:, column],
    )
    for column in axes(matrix, 2)
  ]
end

function fci_e2e_source_artifact!(
  tracked_files,
  output_root,
  relative_output,
  artifact_type,
  artifact_id,
  run_id,
  model_snapshot_sha256,
  values;
  dimensions = Dict{String, Any}(),
)
  data = Dict{String, Any}("values" => values)
  for (key, value) in dimensions
    data[String(key)] = value
  end
  document = Dict{String, Any}(
    "artifact_type" => String(artifact_type),
    "artifact_id" => String(artifact_id),
    "run_id" => String(run_id),
    "model_snapshot_sha256" => String(model_snapshot_sha256),
    "data" => data,
  )
  relative = "sources/$(fci_e2e_tag(artifact_id)).json"
  physical = joinpath(output_root, split(relative, '/')...)
  fci_e2e_write_json(physical, document)
  tracked_files[relative] = "SCIENTIFIC_PAYLOAD"
  document["path"] = "$(relative_output)/$(relative)"
  document["sha256"] = fci_e2e_sha256(physical)
  return document
end

function fci_e2e_data_requirement()
  return Dict{String, Any}(
    "required_count" => 1,
    "observed_count" => 1,
    "required_scope" => "one uniquely selected compact-fixture operand",
    "satisfied" => true,
    "missing_inputs" => Any[],
    "next_executable_action" => nothing,
  )
end

function fci_e2e_evaluate_value(
  registries,
  criterion_id,
  source,
  value_key,
  scope;
  selector = Dict{String, Any}(),
  context = Dict{String, Any}(),
  payload_summary = nothing,
  limitations = Any[],
)
  entry = registries.criteria_by_id[String(criterion_id)]
  resolution = LatticeNumericsHarness.resolve_typed_source(
    String(entry["source_adapter_id"]),
    Any[source];
    selector = selector,
    operand_pointer = "/data/values/$(value_key)",
    required_artifact_type = String(source["artifact_type"]),
    criterion_id = String(criterion_id),
    selector_scope = scope,
  )
  policy = LatticeNumericsHarness.resolve_policy(
    entry; policy_registry = registries.policies_by_id,
  )
  record = LatticeNumericsHarness.evaluate_criterion(
    entry;
    raw_value = resolution.value,
    derived_value = resolution.value,
    scope = scope,
    policy_resolution_receipt = policy,
    source_resolution_receipt = resolution.receipt,
    data_requirement = fci_e2e_data_requirement(),
    context = context,
    payload_summary = payload_summary,
    limitations = limitations,
  )
  replay = LatticeNumericsHarness.evaluate_criterion(
    entry;
    raw_value = resolution.value,
    derived_value = resolution.value,
    scope = scope,
    policy_resolution_receipt = policy,
    source_resolution_receipt = resolution.receipt,
    data_requirement = fci_e2e_data_requirement(),
    context = context,
    payload_summary = payload_summary,
    limitations = limitations,
  )
  @test record == replay
  @test record["source_resolution_receipt"]["resolution_status"] == "RESOLVED"
  @test record["source_artifacts"] == resolution.receipt["selected_sources"]
  return record
end

function fci_e2e_diagnostic!(
  tracked_files,
  registries,
  output_root,
  relative_output,
  fixture_tag,
  run_id,
  model_snapshot_sha256,
  suite_id,
  scope,
  supplied,
  parents;
  context = Dict{String, Any}(),
  limitations = Any[],
)
  suite = registries.suites_by_id[String(suite_id)]
  criterion_registry_path = joinpath(
    registries.root,
    "lattice_numerics",
    "library",
    "common",
    "diagnostics",
    "criterion_registry_v2.toml",
  )
  suite_path = joinpath(registries.root, split(String(suite["path"]), '/')...)
  source_resolver_path = joinpath(
    registries.root,
    "lattice_numerics",
    "harness",
    "src",
    "diagnostics",
    "SourceResolver.jl",
  )
  scope_id = String(scope["scope_id"])
  assembly_keywords = (
    policy_registry = registries.policies_by_id,
    scopes = Any[scope],
    contexts = Dict(scope_id => context),
    criterion_registry_version = String(
      get(registries.criterion_document, "registry_version", "2"),
    ),
    criterion_registry_sha256 = fci_e2e_sha256(criterion_registry_path),
    suite_contract_sha256 = fci_e2e_sha256(suite_path),
    source_adapter_sha256 = fci_e2e_sha256(source_resolver_path),
    diagnostic_instance_id = "$(suite_id):$(scope_id)",
    diagnostic_scope = scope,
  )
  data = LatticeNumericsHarness.assemble_complete_observable_diagnostic(
    suite,
    supplied,
    registries.criteria_by_id;
    assembly_keywords...,
  )
  replay = LatticeNumericsHarness.assemble_complete_observable_diagnostic(
    suite,
    reverse(Any[supplied...]),
    registries.criteria_by_id;
    assembly_keywords...,
  )
  @test data == replay
  @test data["coverage"]["complete"]
  @test isempty(data["coverage"]["unexpected_criterion_ids"])
  @test isempty(data["coverage"]["missing_criterion_ids"])
  @test all(
    criterion -> begin
      LatticeNumericsHarness.validate_criterion_state!(criterion)
      true
    end,
    data["criteria"],
  )
  resolved_pointer_records = filter(
    criterion -> !isempty(criterion["source_artifacts"]),
    data["criteria"],
  )
  @test all(
    criterion ->
      criterion["source_resolution_receipt"]["resolution_status"] == "RESOLVED" &&
      length(criterion["source_artifacts"]) == 1 &&
      haskey(only(criterion["source_artifacts"]), "json_pointer"),
    resolved_pointer_records,
  )
  artifact_id = "diagnostic.$(fixture_tag).$(fci_e2e_tag(suite_id)).$(fci_e2e_tag(scope_id))"
  artifact = fci_e2e_envelope(
    "observable-diagnostic-v2",
    artifact_id,
    run_id,
    model_snapshot_sha256,
    data;
    parents = parents,
    component_id = "observable-diagnostic-assembler",
    limitations = limitations,
  )
  relative = "diagnostics/$(fci_e2e_tag(suite_id))-$(fci_e2e_tag(scope_id)).json"
  physical = joinpath(output_root, split(relative, '/')...)
  fci_e2e_write_json(physical, artifact)
  tracked_files[relative] = "BLIND_DIAGNOSTIC"
  @test fci_e2e_validate_artifact(artifact)
  return (
    artifact = artifact,
    binding = Dict{String, Any}(
      "artifact" => artifact,
      "path" => "$(relative_output)/$(relative)",
      "sha256" => fci_e2e_sha256(physical),
    ),
  )
end

function fci_e2e_snapshot(binding, criterion)
  artifact = binding["artifact"]
  return Dict{String, Any}(
    "criterion_id" => String(criterion["criterion_id"]),
    "criterion_version" => String(criterion["criterion_version"]),
    "criterion_instance_id" => String(criterion["criterion_instance_id"]),
    "status" => String(criterion["status"]),
    "evaluation_phase" => String(criterion["evaluation_phase"]),
    "scope" => criterion["scope"],
    "observable_diagnostic_artifact_type" => String(artifact["artifact_type"]),
    "observable_diagnostic_artifact_id" => String(artifact["artifact_id"]),
    "observable_diagnostic_path" => String(binding["path"]),
    "observable_diagnostic_sha256" => String(binding["sha256"]),
  )
end

function fci_e2e_legacy_v1_regeneration!(
  tracked_files,
  fixture,
  output_root,
  relative_output,
  run_id,
  model_snapshot_sha256,
)
  @test fixture["legacy"]
  source_document = Dict{String, Any}(
    "artifact_type" => "run-manifest-v1",
    "artifact_id" => "legacy-fixture-source",
    "model_snapshot_sha256" => model_snapshot_sha256,
    "data" => Dict(
      "fixture_id" => fixture["fixture_id"],
      "schema_version" => fixture["schema_version"],
      "historical_summary_is_physical_claim" => false,
    ),
  )
  source_relative = "legacy-v1/legacy-fixture-source.json"
  source_path = joinpath(output_root, split(source_relative, '/')...)
  fci_e2e_write_json(source_path, source_document)
  tracked_files[source_relative] = "SCIENTIFIC_PAYLOAD"
  source_reference = Dict{String, Any}(
    "artifact_type" => "run-manifest-v1",
    "artifact_id" => "legacy-fixture-source",
    "path" => "$(relative_output)/$(source_relative)",
    "sha256" => fci_e2e_sha256(source_path),
    "json_pointer" => "/data",
  )

  criteria = Any[]
  for fixture_criterion in fixture["criteria"]
    status = String(fixture_criterion["expected_status"])
    missing = status in ("INSUFFICIENT_DATA", "NOT_EVALUATED", "UNRESOLVED")
    observed = String(fixture_criterion["criterion_id"]) == "spectrum_series.size_count" ? 1 :
      missing ? 0 : 1
    required = String(fixture_criterion["criterion_id"]) == "spectrum_series.size_count" ? 3 : 1
    raw_result = status == "NOT_EVALUATED" ? nothing : Dict{String, Any}(
      "kind" => "text_identifier",
      "value" => String(fixture_criterion["reason_code"]),
      "units" => nothing,
    )
    push!(criteria, Dict{String, Any}(
      "criterion_id" => String(fixture_criterion["criterion_id"]),
      "criterion_version" => "1",
      "observable_id" => "reproducibility",
      "suite_id" => "reproducibility",
      "evaluation_phase" => "BLIND",
      "criterion_type" => String(fixture_criterion["criterion_type"]),
      "scope" => String(fixture_criterion["scope"]),
      "question" => "Regenerate the compact legacy criterion without promoting its historical status.",
      "applicability" => Dict{String, Any}(
        "applicable" => true,
        "reason_code" => String(fixture_criterion["reason_code"]),
        "evaluated_model_facts" => Any["The compact legacy summary was read as recorded."],
      ),
      "data_requirement" => Dict{String, Any}(
        "required_count" => required,
        "observed_count" => observed,
        "required_scope" => "legacy compact-regression evidence",
        "satisfied" => !missing,
        "missing_inputs" => missing ? Any[String(fixture_criterion["reason_code"])] : Any[],
        "next_executable_action" => missing ?
          "Produce a current typed artifact for this criterion." : nothing,
      ),
      "status" => status,
      "status_reason" => String(fixture_criterion["reason_code"]),
      "raw_result" => raw_result,
      "derived_result" => nothing,
      "threshold" => Dict{String, Any}(
        "threshold_kind" => "NONE",
        "origin" => "NONE",
        "comparison_operator" => "NONE",
        "units" => nothing,
        "policy_id" => "none",
        "policy_version" => "1",
        "source_path" =>
          "lattice_numerics/library/common/diagnostics/criterion_registry.toml",
      ),
      "comparison" => nothing,
      "uncertainty" => nothing,
      "source_artifacts" => Any[source_reference],
      "evidence_scope" => "Historical summary replay only.",
      "limitations" => Any[
        "Historical status is reproducibility evidence and is not a new physical claim.",
      ],
    ))
  end
  criterion_ids = String[criterion["criterion_id"] for criterion in criteria]
  diagnostic_data = diagnostic_assemble_observable_data(
    "reproducibility",
    "reproducibility",
    "1",
    "BLIND",
    criteria,
    criterion_ids,
  )
  implementation_hash = fci_e2e_sha256(joinpath(
    @__DIR__, "..", "..", "src", "legacy", "validate_diagnostic_report_v1.jl",
  ))
  diagnostic = fci_e2e_envelope(
    "observable-diagnostic-v1",
    "diagnostic.legacy-regeneration",
    run_id,
    model_snapshot_sha256,
    diagnostic_data;
    component_id = "legacy-diagnostic-regenerator",
    component_version = "1",
    limitations = Any[
      "The compact fixture does not contain the full original v1 artifact closure.",
    ],
  )
  diagnostic["implementation"]["source_sha256"] = implementation_hash
  diagnostic_relative = "legacy-v1/observable-diagnostic-v1.json"
  diagnostic_path = joinpath(output_root, split(diagnostic_relative, '/')...)
  fci_e2e_write_json(diagnostic_path, diagnostic)
  tracked_files[diagnostic_relative] = "SCIENTIFIC_PAYLOAD"

  snapshots = Any[
    Dict{String, Any}(
      "criterion_id" => criterion["criterion_id"],
      "status" => criterion["status"],
      "evaluation_phase" => "BLIND",
      "observable_diagnostic_artifact_id" => diagnostic["artifact_id"],
      "scope" => criterion["scope"],
    ) for criterion in criteria
  ]
  claim = Dict{String, Any}(
    "claim_id" => "claim.legacy_regeneration_evidence",
    "claim_text" => "The legacy summary is retained without creating a current physical claim.",
    "scope" => "legacy_run",
    "decision_rule_id" => "historical_summary_is_reproducibility_only",
    "required_criteria" => criterion_ids,
    "optional_criteria" => Any[],
    "criterion_status_snapshot" => snapshots,
    "status" => "INSUFFICIENT_EVIDENCE",
    "status_reason" => "Missing current typed artifacts prevent a physical claim.",
  )
  claim_data = diagnostic_assemble_claim_data("1", Any[claim])
  claim_ledger = fci_e2e_envelope(
    "claim-ledger-v1",
    "claims.legacy-regeneration",
    run_id,
    model_snapshot_sha256,
    claim_data;
    component_id = "legacy-claim-regenerator",
    component_version = "1",
    limitations = Any[
      "Historical summary outcomes are not promoted to current scientific claims.",
    ],
  )
  claim_ledger["implementation"]["source_sha256"] = implementation_hash
  claim_relative = "legacy-v1/claim-ledger-v1.json"
  claim_path = joinpath(output_root, split(claim_relative, '/')...)
  fci_e2e_write_json(claim_path, claim_ledger)
  tracked_files[claim_relative] = "SCIENTIFIC_PAYLOAD"

  diagnostic_reference = fci_e2e_reference(
    diagnostic,
    diagnostic_path,
    "$(relative_output)/$(diagnostic_relative)",
  )
  claim_reference = fci_e2e_reference(
    claim_ledger,
    claim_path,
    "$(relative_output)/$(claim_relative)",
  )
  blind_reference = merge(copy(diagnostic_reference), Dict{String, Any}(
    "observable_id" => "reproducibility",
    "suite_id" => "reproducibility",
    "evaluation_phase" => "BLIND",
  ))
  missing_ledger = diagnostic_missing_data_ledger(Any[diagnostic])
  report_data = Dict{String, Any}(
    "report_id" => "report.legacy-regeneration-v1",
    "model_id" => String(fixture["model_family"]),
    "model_snapshot_sha256" => model_snapshot_sha256,
    "run_or_campaign_ids" => Any[run_id],
    "system_sizes" => sort!(unique(String[spectrum["size_id"] for spectrum in fixture["spectra"]])),
    "resource_profile_id" => "compact-regression",
    "resource_probe_id" => "not-executed",
    "implementation_hashes" => Any[implementation_hash],
    "observable_diagnostics" => Any[blind_reference],
    "claim_ledger_artifact_id" => claim_ledger["artifact_id"],
    "criterion_counts" => diagnostic_data["criterion_counts"],
    "claim_counts" => claim_data["claim_counts"],
    "missing_data_ledger" => missing_ledger,
    "artifact_ledger" => Any[
      merge(copy(diagnostic_reference), Dict("role" => "BLIND_DIAGNOSTIC")),
      merge(copy(claim_reference), Dict("role" => "CLAIM_LEDGER")),
      Dict{String, Any}(
        "artifact_type" => source_reference["artifact_type"],
        "artifact_id" => source_reference["artifact_id"],
        "path" => source_reference["path"],
        "sha256" => source_reference["sha256"],
        "role" => "SOURCE",
      ),
    ],
    "post_seal_benchmark_appendices" => Any[],
    "rendered_markdown_path" => "$(relative_output)/legacy-v1/report.md",
    "rendered_markdown_sha256" => repeat("0", 64),
  )
  report = fci_e2e_envelope(
    "comprehensive-topology-report-v1",
    "report.legacy-regeneration-v1",
    run_id,
    model_snapshot_sha256,
    report_data;
    parents = Any[diagnostic_reference, claim_reference],
    component_id = "legacy-diagnostic-regenerator",
    component_version = "1",
    limitations = Any[
      "The full original v1 closure is absent from the compact fixture.",
      "Historical benchmark statuses are reproducibility-only, not current physical evidence.",
    ],
  )
  report["implementation"]["source_sha256"] = implementation_hash
  preview = diagnostic_render_markdown(report, Any[diagnostic], claim_ledger)
  report["data"]["rendered_markdown_sha256"] = bytes2hex(sha256(codeunits(preview)))
  markdown = diagnostic_render_markdown(report, Any[diagnostic], claim_ledger)
  @test markdown == preview
  @test diagnostic_objective_language_lint(markdown)["passed"]
  report_relative = "legacy-v1/report.json"
  report_path = joinpath(output_root, split(report_relative, '/')...)
  markdown_relative = "legacy-v1/report.md"
  markdown_path = joinpath(output_root, split(markdown_relative, '/')...)
  fci_e2e_write_json(report_path, report)
  write(markdown_path, markdown)
  tracked_files[report_relative] = "SCIENTIFIC_PAYLOAD"
  tracked_files[markdown_relative] = "SCIENTIFIC_PAYLOAD"

  loaded_report = diagnostic_read_json(report_path)
  @test loaded_report == report
  validate_registered_schema(
    loaded_report,
    fci_e2e_schema_path("comprehensive-topology-report-v1"),
  )
  @test isnothing(diagnostic_validate_artifact_semantics(loaded_report))
  @test occursin("spectrum_series.size_count", markdown)
  @test occursin("tee.available", markdown)
  @test occursin("reproducibility.schema_version_drift", markdown)
  @test isempty(loaded_report["data"]["post_seal_benchmark_appendices"])

  report_reference = fci_e2e_reference(
    report,
    report_path,
    "$(relative_output)/$(report_relative)",
  )
  lint = diagnostic_objective_language_lint(markdown)
  receipt = fci_e2e_envelope(
    "report-rendering-receipt-v1",
    "receipt.legacy-regeneration-v1",
    run_id,
    model_snapshot_sha256,
    Dict{String, Any}(
      "source_report_json_sha256" => report_reference["sha256"],
      "template_version" => DIAGNOSTIC_TEMPLATE_VERSION,
      "renderer_source_sha256" => implementation_hash,
      "output_markdown_sha256" => bytes2hex(sha256(codeunits(markdown))),
      "criterion_row_count" => diagnostic_marker_count(
        markdown, DIAGNOSTIC_CRITERION_ROW_MARKER,
      ),
      "claim_row_count" => diagnostic_marker_count(
        markdown, DIAGNOSTIC_CLAIM_ROW_MARKER,
      ),
      "language" => "en",
      "objective_language_lint" => lint,
    );
    parents = Any[report_reference],
    component_id = "legacy-diagnostic-renderer",
    component_version = "1",
    limitations = Any[
      "This receipt covers compact legacy regeneration, not the absent original closure.",
    ],
  )
  receipt["implementation"]["source_sha256"] = implementation_hash
  receipt_relative = "legacy-v1/rendering-receipt-v1.json"
  receipt_path = joinpath(output_root, split(receipt_relative, '/')...)
  fci_e2e_write_json(receipt_path, receipt)
  tracked_files[receipt_relative] = "SCIENTIFIC_PAYLOAD"
  validate_registered_schema(
    receipt,
    fci_e2e_schema_path("report-rendering-receipt-v1"),
  )
  @test isnothing(diagnostic_validate_artifact_semantics(receipt))
  return (
    report = report,
    receipt = receipt,
    markdown = markdown,
    limitation = "The compact fixture cannot exercise the original v1 file-closure validator.",
  )
end

function fci_e2e_run_fixture(fixture_id, nonce)
  repository_root = LatticeNumericsHarness.find_repository_root()
  registries = LatticeNumericsHarness.load_harness_registries(repository_root)
  fixture_path = joinpath(FCI_E2E_FIXTURE_ROOT, fixture_id, "fixture.toml")
  fixture = TOML.parsefile(fixture_path)
  fixture_tag = fci_e2e_tag(fixture_id)
  model_id = "fci-e2e-$(fixture_tag)-$(nonce)"
  run_id = "run-$(nonce)"
  relative_output = "lattice_numerics/work/$(model_id)/ed/$(run_id)/outputs"
  model_work_root = joinpath(repository_root, "lattice_numerics", "work", model_id)
  output_root = joinpath(repository_root, split(relative_output, '/')...)
  tracked_files = Dict{String, String}()
  mkpath(output_root)
  try
    model_snapshot_sha256 = String(fixture["provenance"]["source_package_sha256"])
    diagnostics = Any[]
    bindings = Any[]

    reproducibility_values = Dict{String, Any}(
      "reproducibility.source_hash" => true,
      "reproducibility.environment_declaration" => true,
      "reproducibility.implementation_hash" => true,
      "reproducibility.payload_hashes" => true,
      "reproducibility.seal_completeness" => false,
      "reproducibility.schema_version" => true,
      "reproducibility.current_schema_compatibility" => !Bool(fixture["legacy"]),
      "reproducibility.validator_receipt" => true,
      "reproducibility.rerun_status" => true,
    )
    campaign_scope = Dict{String, Any}(
      "scope_id" => "campaign",
      "scope_kind" => "CAMPAIGN",
      "campaign_id" => "campaign-$(fixture_tag)",
    )
    reproducibility_source = fci_e2e_source_artifact!(
      tracked_files,
      output_root,
      relative_output,
      "run-manifest-v1",
      "source.$(fixture_tag).reproducibility",
      run_id,
      model_snapshot_sha256,
      reproducibility_values;
      dimensions = Dict("scientific_role" => "reproducibility"),
    )
    reproducibility_records = Any[
      fci_e2e_evaluate_value(
        registries,
        criterion_id,
        reproducibility_source,
        criterion_id,
        campaign_scope;
        selector = Dict("run_id" => run_id),
        limitations = Any[
          "Compact regression inputs do not contain the complete sealed production package.",
        ],
      )
      for criterion_id in registries.suites_by_id["reproducibility"]["criterion_ids"]
    ]
    reproducibility = fci_e2e_diagnostic!(
      tracked_files,
      registries,
      output_root,
      relative_output,
      fixture_tag,
      run_id,
      model_snapshot_sha256,
      "reproducibility",
      campaign_scope,
      reproducibility_records,
      Any[fci_e2e_reference(
        reproducibility_source,
        joinpath(output_root, "sources", "$(fci_e2e_tag(reproducibility_source["artifact_id"])).json"),
        reproducibility_source["path"],
      )];
      limitations = Any[
        "Seal completeness is intentionally false because the full source package is absent.",
      ],
    )
    push!(diagnostics, reproducibility.artifact)
    push!(bindings, reproducibility.binding)

    for spectrum in fixture["spectra"]
      q = Int(spectrum["q"])
      scope_id = String(spectrum["size_id"])
      scope = Dict{String, Any}(
        "scope_id" => scope_id,
        "scope_kind" => "SIZE",
        "size_id" => scope_id,
      )
      analysis = LatticeNumericsHarness.analyze_spectrum(
        spectrum["energies"],
        spectrum["residuals"];
        q = q,
        global_guard_passed = Bool(spectrum["global_guard_passed"]),
        requested_state_count = Int(spectrum["requested_state_count"]),
        converged_state_count = Int(spectrum["converged_state_count"]),
      )
      values = Dict{String, Any}(
        "spectrum.energy_list" => spectrum["energies"],
        "spectrum.ground_group_dimension" => q,
        "spectrum.multiplet_width_delta" => analysis.bounds.splitting,
        "spectrum.edge_excitation_gap" => analysis.bounds.gap,
        "spectrum.bottom_to_excited_gap" =>
          spectrum["energies"][q + 1] - spectrum["energies"][1],
        "spectrum.residual_maximum" => maximum(Float64.(spectrum["residuals"])),
        "spectrum.ground_group_residual_maximum" => analysis.residuals.by_role.ground_group,
        "spectrum.first_excluded_state_residual" => analysis.residuals.by_role.first_excluded,
        "spectrum.auxiliary_tail_residual_maximum" => analysis.residuals.by_role.auxiliary_tail,
        "spectrum.coverage_role" => String(spectrum["coverage_status"]),
      )
      analysis.bounds.ratio === nothing ||
        (values["spectrum.width_to_gap_ratio"] = analysis.bounds.ratio)
      if q == 1
        values["spectrum.unique_ground_state_isolation"] = Dict{String, Any}(
          "status" => String(analysis.unique_ground_state_isolation.status),
          "gap_lower" => analysis.bounds.gap_lower,
        )
      end
      spectrum_source = fci_e2e_source_artifact!(
        tracked_files,
        output_root,
        relative_output,
        "low-energy-spectrum-v1",
        "source.$(fixture_tag).spectrum.$(fci_e2e_tag(scope_id))",
        run_id,
        model_snapshot_sha256,
        values;
        dimensions = Dict("size_id" => scope_id),
      )
      spectrum_records = Any[
        fci_e2e_evaluate_value(
          registries,
          criterion_id,
          spectrum_source,
          criterion_id,
          scope;
          selector = Dict("size_id" => scope_id),
          context = Dict("ground_group_dimension" => q),
          limitations = Any[
            "Only values retained in the compact fixture are evaluated.",
          ],
        )
        for criterion_id in sort!(collect(keys(values)))
      ]
      spectrum_diagnostic = fci_e2e_diagnostic!(
        tracked_files,
        registries,
        output_root,
        relative_output,
        fixture_tag,
        run_id,
        model_snapshot_sha256,
        "spectrum_per_size",
        scope,
        spectrum_records,
        Any[fci_e2e_reference(
          spectrum_source,
          joinpath(output_root, "sources", "$(fci_e2e_tag(spectrum_source["artifact_id"])).json"),
          spectrum_source["path"],
        )];
        context = Dict("ground_group_dimension" => q),
        limitations = Any[
          "Unretained spectrum operands remain explicit missing-data rows.",
        ],
      )
      push!(diagnostics, spectrum_diagnostic.artifact)
      push!(bindings, spectrum_diagnostic.binding)
    end

    mes_scope_id = Bool(fixture["local_indistinguishability"]["available"]) ?
      String(fixture["local_indistinguishability"]["size_id"]) :
      String(first(fixture["spectra"])["size_id"])
    mes_scope = Dict{String, Any}(
      "scope_id" => mes_scope_id,
      "scope_kind" => "SIZE",
      "size_id" => mes_scope_id,
    )
    q = Int(fixture["modular"]["dimension"])
    cut_i = LatticeNumericsHarness.enumerate_mes_bases(
      fci_e2e_mes_candidates(fixture["mes"]["cut_i"]);
      ground_dimension = q,
      allow_unverified_legacy = true,
    )
    cut_ii = LatticeNumericsHarness.enumerate_mes_bases(
      fci_e2e_mes_candidates(fixture["mes"]["cut_ii"]);
      ground_dimension = q,
      allow_unverified_legacy = true,
    )
    @test all(!branch.scientifically_verified for branch in cut_i.branches)
    @test all(!branch.scientifically_verified for branch in cut_ii.branches)
    @test all(branch.legacy_evidence_used for branch in cut_i.branches)
    @test all(branch.legacy_evidence_used for branch in cut_ii.branches)
    paired = LatticeNumericsHarness.pair_cross_cut_branches(
      cut_ii.branches, cut_i.branches; allow_unverified_legacy = true,
    )
    @test all(pair -> pair.blind_valid, paired.valid_pairs)
    @test all(!child.scientifically_verified for child in paired.raw_modular_children)
    @test all(child.legacy_evidence_used for child in paired.raw_modular_children)
    mes_values = Dict{String, Any}(
      "mes.restart_count" => Int(fixture["mes"]["restart_count"]),
      "mes.independent_minima_count" => Int(fixture["mes"]["cut_i_observed_branch_count"]),
      "mes.branch_count" => Int(fixture["mes"]["blind_cross_cut_pair_count"]),
      "mes.minima_cluster_count" => Int(fixture["mes"]["cut_i_observed_branch_count"]),
      "mes.complete_branch_count" => min(
        Int(cut_i.complete_branch_count), Int(cut_ii.complete_branch_count),
      ),
    )
    mes_source = fci_e2e_source_artifact!(
      tracked_files,
      output_root,
      relative_output,
      "mes-basis-v2",
      "source.$(fixture_tag).mes",
      run_id,
      model_snapshot_sha256,
      mes_values;
      dimensions = Dict("size_id" => mes_scope_id, "branch_id" => "representative"),
    )
    mes_source_path = joinpath(
      output_root, "sources", "$(fci_e2e_tag(mes_source["artifact_id"])).json",
    )
    mes_payload = Dict{String, Any}(
      "role" => "mes_restart_summary",
      "path" => String(mes_source["path"]),
      "media_type" => "application/json",
      "sha256" => String(mes_source["sha256"]),
      "byte_count" => filesize(mes_source_path),
      "record_count" => Int(fixture["mes"]["restart_count"]),
      "summary" => Dict{String, Any}(
        "compact_fixture" => true,
        "full_restart_rows_present" => false,
        "original_payload_sha256" => String(get(
          fixture["mes"], "restart_payload_sha256", model_snapshot_sha256,
        )),
      ),
    )
    mes_records = Any[
      fci_e2e_evaluate_value(
        registries,
        criterion_id,
        mes_source,
        criterion_id,
        mes_scope;
        selector = Dict("size_id" => mes_scope_id),
        payload_summary = criterion_id == "mes.restart_count" ? mes_payload : nothing,
        limitations = Any[
          "Full MES restart rows are absent; this value is a compact payload summary.",
        ],
      )
      for criterion_id in sort!(collect(keys(mes_values)))
    ]
    mes_diagnostic = fci_e2e_diagnostic!(
      tracked_files,
      registries,
      output_root,
      relative_output,
      fixture_tag,
      run_id,
      model_snapshot_sha256,
      "mes",
      mes_scope,
      mes_records,
      Any[fci_e2e_reference(mes_source, mes_source_path, mes_source["path"])];
      limitations = Any[
        "The compact fixture retains summarized restarts and one representative basis branch.",
      ],
    )
    push!(diagnostics, mes_diagnostic.artifact)
    push!(bindings, mes_diagnostic.binding)

    raw_modular = fci_e2e_complex_matrix(
      fixture["modular"], "raw_matrix_real", "raw_matrix_imag",
    )
    raw_before = copy(raw_modular)
    labels = String.(fixture["modular"]["candidate_labels"])
    alignments = Any[
      LatticeNumericsHarness.blind_modular_alignment(
        raw_modular;
        row_labels = labels,
        column_labels = labels,
        vacuum_row_label = label,
        vacuum_column_label = label,
      )
      for label in labels
    ]
    @test raw_modular == raw_before
    @test all(!alignment.blind_receipt.target_used for alignment in alignments)
    @test all(alignment.postseal_benchmark_aligned === nothing for alignment in alignments)
    @test all(
      LatticeNumericsHarness.replay_blind_alignment(raw_modular, alignment.blind_receipt) ≈
        alignment.blind_aligned for alignment in alignments
    )
    modular_values = Dict{String, Any}(
      "modular_s.matrix_finite" => all(isfinite, raw_modular),
      "modular_s.matrix_dimension" => size(raw_modular) == (q, q),
      "modular_s.raw_matrix" => fci_e2e_complex_record(raw_modular),
      "modular_s.branch_pair_count" => Int(fixture["mes"]["blind_cross_cut_pair_count"]),
      "modular_s.alignment_replay" => true,
      "modular_s.blind_aligned_matrix" => Any[
        Dict{String, Any}(
          "candidate_label" => label,
          "matrix" => fci_e2e_complex_record(alignment.blind_aligned),
        ) for (label, alignment) in zip(labels, alignments)
      ],
    )
    modular_source = fci_e2e_source_artifact!(
      tracked_files,
      output_root,
      relative_output,
      "modular-s-v2",
      "source.$(fixture_tag).modular-s",
      run_id,
      model_snapshot_sha256,
      modular_values;
      dimensions = Dict(
        "size_id" => mes_scope_id,
        "branch_id" => "all-blind-candidates",
        "matrix_role" => "raw_and_blind_aligned",
      ),
    )
    modular_source_path = joinpath(
      output_root, "sources", "$(fci_e2e_tag(modular_source["artifact_id"])).json",
    )
    modular_context = Dict("modular_s_route_applicable" => true)
    modular_records = Any[
      fci_e2e_evaluate_value(
        registries,
        criterion_id,
        modular_source,
        criterion_id,
        mes_scope;
        selector = Dict("size_id" => mes_scope_id),
        context = modular_context,
        limitations = Any[
          "No benchmark target, unique vacuum, or fusion interpretation is used.",
        ],
      )
      for criterion_id in sort!(collect(keys(modular_values)))
    ]
    modular_diagnostic = fci_e2e_diagnostic!(
      tracked_files,
      registries,
      output_root,
      relative_output,
      fixture_tag,
      run_id,
      model_snapshot_sha256,
      "modular_s",
      mes_scope,
      modular_records,
      Any[fci_e2e_reference(modular_source, modular_source_path, modular_source["path"])];
      context = modular_context,
      limitations = Any[
        "Raw and blind-aligned matrices remain separate; no oracle correction is present.",
      ],
    )
    push!(diagnostics, modular_diagnostic.artifact)
    push!(bindings, modular_diagnostic.binding)

    if Bool(fixture["legacy"])
      legacy_missing_suites = (
        ("spectrum_cross_size", campaign_scope, Dict{String, Any}()),
        ("local_indistinguishability", mes_scope, Dict{String, Any}()),
        ("boundary_twist_flow", mes_scope, Dict("conserved_u1_available" => true)),
        ("tee", campaign_scope, Dict(
          "direct_tee_route_applicable" => false,
          "modular_tee_route_applicable" => true,
        )),
      )
      for (suite_id, scope, context) in legacy_missing_suites
        absent = fci_e2e_diagnostic!(
          tracked_files,
          registries,
          output_root,
          relative_output,
          fixture_tag,
          run_id,
          model_snapshot_sha256,
          suite_id,
          scope,
          Any[],
          Any[];
          context = context,
          limitations = Any[
            "The compact legacy fixture contains no current typed source for this suite.",
          ],
        )
        push!(diagnostics, absent.artifact)
        push!(bindings, absent.binding)
      end

      modular_t_values = Dict{String, Any}(
        "modular_t.candidate_count" => Int(fixture["modular"]["modular_t_candidate_count"]),
      )
      modular_t_source = fci_e2e_source_artifact!(
        tracked_files,
        output_root,
        relative_output,
        "modular-t-v1",
        "source.$(fixture_tag).modular-t-summary",
        run_id,
        model_snapshot_sha256,
        modular_t_values;
        dimensions = Dict("size_id" => mes_scope_id, "branch_id" => "ambiguous"),
      )
      modular_t_source_path = joinpath(
        output_root,
        "sources",
        "$(fci_e2e_tag(modular_t_source["artifact_id"])).json",
      )
      modular_t_context = Dict("modular_t_route_applicable" => true)
      modular_t_record = fci_e2e_evaluate_value(
        registries,
        "modular_t.candidate_count",
        modular_t_source,
        "modular_t.candidate_count",
        mes_scope;
        selector = Dict("size_id" => mes_scope_id),
        context = modular_t_context,
        limitations = Any[
          "Two retained candidates do not establish unique Modular-T identification.",
        ],
      )
      modular_t_diagnostic = fci_e2e_diagnostic!(
        tracked_files,
        registries,
        output_root,
        relative_output,
        fixture_tag,
        run_id,
        model_snapshot_sha256,
        "modular_t",
        mes_scope,
        Any[modular_t_record],
        Any[fci_e2e_reference(
          modular_t_source,
          modular_t_source_path,
          modular_t_source["path"],
        )];
        context = modular_t_context,
        limitations = Any[
          "Historical ambiguity is retained and no unique Modular-T claim is emitted.",
        ],
      )
      push!(diagnostics, modular_t_diagnostic.artifact)
      push!(bindings, modular_t_diagnostic.binding)
    end

    all_snapshots = Any[]
    for binding in bindings
      for criterion in binding["artifact"]["data"]["criteria"]
        push!(all_snapshots, fci_e2e_snapshot(binding, criterion))
      end
    end
    candidate_scope = Dict{String, Any}(
      "scope_id" => mes_scope_id,
      "scope_kind" => "SIZE",
      "size_id" => mes_scope_id,
      "artifact_type" => "mes-basis-v2",
      "branch_status" => "blind_valid",
      "scientific_roles" => Any["modular"],
    )
    claim_rule = registries.claims_by_id["claim.mes_complete"]
    diagnostics_root = joinpath(
      repository_root, "lattice_numerics", "library", "common", "diagnostics",
    )
    claim_data = LatticeNumericsHarness.assemble_claim_ledger(
      Any[claim_rule],
      all_snapshots,
      Any[candidate_scope];
      registry_version = String(get(registries.claim_document, "registry_version", "2")),
      registry_sha256 = fci_e2e_sha256(joinpath(diagnostics_root, "claim_registry_v2.toml")),
      criterion_registry_version = String(get(
        registries.criterion_document, "registry_version", "2",
      )),
      criterion_registry_sha256 = fci_e2e_sha256(joinpath(
        diagnostics_root, "criterion_registry_v2.toml",
      )),
    )
    replayed_claim_data = LatticeNumericsHarness.assemble_claim_ledger(
      Any[claim_rule],
      reverse(all_snapshots),
      Any[candidate_scope];
      registry_version = String(get(registries.claim_document, "registry_version", "2")),
      registry_sha256 = fci_e2e_sha256(joinpath(diagnostics_root, "claim_registry_v2.toml")),
      criterion_registry_version = String(get(
        registries.criterion_document, "registry_version", "2",
      )),
      criterion_registry_sha256 = fci_e2e_sha256(joinpath(
        diagnostics_root, "criterion_registry_v2.toml",
      )),
    )
    @test claim_data == replayed_claim_data
    @test only(claim_data["claims"])["status"] == "INSUFFICIENT_EVIDENCE"
    @test only(claim_data["claims"])["scope_selection_receipt"]["selected_scope_ids"] ==
      [mes_scope_id]
    @test all(
      snapshot -> snapshot["evaluation_phase"] == "BLIND",
      only(claim_data["claims"])["criterion_status_snapshot"],
    )
    claim_parents = Any[
      Dict{String, Any}(
        "artifact_type" => binding["artifact"]["artifact_type"],
        "artifact_id" => binding["artifact"]["artifact_id"],
        "path" => binding["path"],
        "sha256" => binding["sha256"],
      ) for binding in bindings
    ]
    @test all(
      parent -> !occursin("benchmark", lowercase(String(parent["artifact_type"]))),
      claim_parents,
    )
    claim_ledger = fci_e2e_envelope(
      "claim-ledger-v2",
      "claims.$(fixture_tag)",
      run_id,
      model_snapshot_sha256,
      claim_data;
      parents = claim_parents,
      component_id = "claim-ledger-evaluator",
      limitations = Any[
        "Compact fixture summaries do not satisfy the full MES completeness claim.",
      ],
    )
    claim_relative = "claims/claim-ledger.json"
    claim_path = joinpath(output_root, split(claim_relative, '/')...)
    fci_e2e_write_json(claim_path, claim_ledger)
    tracked_files[claim_relative] = "CLAIM_LEDGER"
    @test fci_e2e_validate_artifact(claim_ledger)
    claim_binding = Dict{String, Any}(
      "artifact" => claim_ledger,
      "path" => "$(relative_output)/$(claim_relative)",
      "sha256" => fci_e2e_sha256(claim_path),
    )

    report_relative = "reports/report.json"
    markdown_relative = "reports/report.md"
    report_metadata = Dict{String, Any}(
      "report_id" => "report.$(fixture_tag)",
      "model_id" => String(fixture["model_family"]),
      "model_snapshot_sha256" => model_snapshot_sha256,
      "run_or_campaign_ids" => Any[run_id],
      "system_sizes" => sort!(unique(vcat(
        String[spectrum["size_id"] for spectrum in fixture["spectra"]],
        String[mes_scope_id],
      ))),
      "resource_profile_id" => "compact-regression",
      "resource_probe_id" => "not-executed",
      "implementation_hashes" => Any[fci_e2e_sha256(joinpath(
        repository_root,
        "lattice_numerics",
        "harness",
        "src",
        "LatticeNumericsHarness.jl",
      ))],
      "rendered_markdown_path" => "$(relative_output)/$(markdown_relative)",
      "rendered_markdown_sha256" => repeat("0", 64),
    )
    report_limitations = Any[
      "This report regenerates compact regression evidence and executes no production solver.",
      "No benchmark appendix is emitted because the compact fixture is not benchmark-eligible.",
    ]
    Bool(fixture["legacy"]) && push!(
      report_limitations,
      "Historical v1 benchmark summaries are reproducibility-only and do not satisfy v2 eligibility.",
    )
    envelope_metadata = Dict{String, Any}(
      "artifact_id" => "report.$(fixture_tag)",
      "run_id" => run_id,
      "method" => "ed",
      "limitations" => report_limitations,
    )
    preview_report = LatticeNumericsHarness.assemble_comprehensive_report_artifact(
      report_metadata,
      bindings,
      claim_binding;
      envelope_metadata = envelope_metadata,
    )
    reordered_preview = LatticeNumericsHarness.assemble_comprehensive_report_artifact(
      report_metadata,
      reverse(bindings),
      claim_binding;
      envelope_metadata = envelope_metadata,
    )
    @test preview_report == reordered_preview
    @test isempty(preview_report["data"]["post_seal_benchmark_appendices"])

    payload_writer = function (role, contents, digest)
      relative = "render-payloads/value-$(digest).json"
      physical = joinpath(output_root, split(relative, '/')...)
      mkpath(dirname(physical))
      write(physical, contents)
      @test fci_e2e_sha256(physical) == digest
      tracked_files[relative] = "SCIENTIFIC_PAYLOAD"
      return "$(relative_output)/$(relative)"
    end
    preview_render = LatticeNumericsHarness.render_bounded_markdown(
      preview_report,
      diagnostics,
      claim_ledger;
      payload_writer = payload_writer,
    )
    report_metadata["rendered_markdown_sha256"] = bytes2hex(sha256(
      codeunits(preview_render.markdown),
    ))
    report = LatticeNumericsHarness.assemble_comprehensive_report_artifact(
      report_metadata,
      bindings,
      claim_binding;
      envelope_metadata = envelope_metadata,
    )
    rendered = LatticeNumericsHarness.render_bounded_markdown(
      report,
      diagnostics,
      claim_ledger;
      payload_writer = payload_writer,
    )
    replayed_render = LatticeNumericsHarness.render_bounded_markdown(
      report,
      reverse(diagnostics),
      claim_ledger;
      payload_writer = payload_writer,
    )
    @test rendered.markdown == replayed_render.markdown
    @test bytes2hex(sha256(codeunits(rendered.markdown))) ==
      String(report["data"]["rendered_markdown_sha256"])
    @test rendered.objective_language_lint["passed"]
    @test rendered.inline_usage["within_budget"]
    @test isempty(rendered.budget_exceptions)

    report_path = joinpath(output_root, split(report_relative, '/')...)
    markdown_path = joinpath(output_root, split(markdown_relative, '/')...)
    fci_e2e_write_json(report_path, report)
    write(markdown_path, rendered.markdown)
    tracked_files[report_relative] = "SOURCE_REPORT"
    tracked_files[markdown_relative] = "RENDERED_REPORT"
    @test fci_e2e_validate_artifact(report)

    report_hash = fci_e2e_sha256(report_path)
    receipt_data = LatticeNumericsHarness.rendering_receipt_data(
      rendered;
      source_report_artifact_id = report["artifact_id"],
      source_report_path = "$(relative_output)/$(report_relative)",
      source_report_json_sha256 = report_hash,
      output_markdown_path = "$(relative_output)/$(markdown_relative)",
    )
    receipt = LatticeNumericsHarness.rendering_receipt_envelope(
      receipt_data,
      report;
      metadata = Dict{String, Any}(
        "artifact_id" => "receipt.$(fixture_tag).rendering",
        "run_id" => run_id,
        "method" => "ed",
      ),
    )
    receipt_relative = "receipts/rendering-receipt.json"
    receipt_path = joinpath(output_root, split(receipt_relative, '/')...)
    fci_e2e_write_json(receipt_path, receipt)
    tracked_files[receipt_relative] = "VALIDATION_RECEIPT"
    @test fci_e2e_validate_artifact(receipt)
    @test LatticeNumericsHarness.validate_v2_report!(
      report,
      diagnostics,
      claim_ledger;
      rendering_receipt = receipt,
      repository_root = repository_root,
    )

    legacy_replay = Bool(fixture["legacy"]) ?
      fci_e2e_legacy_v1_regeneration!(
        tracked_files,
        fixture,
        output_root,
        relative_output,
        run_id,
        model_snapshot_sha256,
      ) : nothing
    if legacy_replay !== nothing
      @test occursin("original v1 file-closure", legacy_replay.limitation)
      @test fixture["benchmark"]["eligibility_expected"] ==
        "not_replayable_from_legacy_summary"
    else
      @test fixture["benchmark"]["eligibility_expected"] == "ineligible"
    end

    allowlist = sort!(collect(keys(tracked_files)))
    sealed_sha256 = Dict{String, String}(
      relative => fci_e2e_sha256(joinpath(output_root, split(relative, '/')...))
      for relative in allowlist
    )
    export_keywords = (
      allowlist = allowlist,
      source_report_id = report["artifact_id"],
      source_report_type = report["artifact_type"],
      source_report_archive_entry_path = report_relative,
      source_report_path = "$(relative_output)/$(report_relative)",
      source_report_sha256 = report_hash,
      source_repository_prefix = relative_output,
      sealed_paths = allowlist,
      sealed_sha256 = sealed_sha256,
      scientific_roles = tracked_files,
      source_report_validator = document -> begin
        document == report || error("Export reloaded different report bytes.")
        fci_e2e_validate_artifact(document)
      end,
      archive_repository_path = "$(relative_output)/exports/diagnostics.tar",
      portable_manifest_repository_path =
        "$(relative_output)/exports/export_manifest.json",
      policy_source_path = joinpath(
        repository_root,
        "lattice_numerics",
        "library",
        "common",
        "conventions",
        "numerical-policies.toml",
      ),
      exporter_source_path = joinpath(
        repository_root,
        "lattice_numerics",
        "harness",
        "src",
        "diagnostics",
        "Exporter.jl",
      ),
      export_id = "export.$(fixture_tag)",
    )
    archive_path = joinpath(output_root, "exports", "diagnostics.tar")
    export_result = LatticeNumericsHarness.export_diagnostics(
      output_root,
      archive_path;
      export_keywords...,
    )
    replay_result = LatticeNumericsHarness.export_diagnostics(
      output_root,
      joinpath(output_root, "replay", "diagnostics.tar");
      merge(export_keywords, (allowlist = reverse(allowlist),))...,
    )
    @test export_result["archive_sha256"] == replay_result["archive_sha256"]
    @test export_result["portable_manifest"] == replay_result["portable_manifest"]
    @test export_result["manifest"]["determinism_receipt"]["byte_identical"]
    @test all(
      entry -> !occursin("benchmark", lowercase(String(entry["scientific_role"]))) ||
        entry["scientific_role"] == "POST_SEAL_BENCHMARK",
      export_result["manifest"]["files"],
    )
    @test !any(
      entry -> String(entry["scientific_role"]) == "POST_SEAL_BENCHMARK",
      export_result["manifest"]["files"],
    )
    export_manifest = LatticeNumericsHarness.export_manifest_envelope(
      export_result,
      report;
      metadata = Dict{String, Any}(
        "limitations" => Any[
          "The export contains compact regression artifacts, not production raw packages.",
        ],
      ),
    )
    export_manifest_relative = "exports/manifest-artifact.json"
    export_manifest_path = joinpath(
      output_root, split(export_manifest_relative, '/')...,
    )
    fci_e2e_write_json(export_manifest_path, export_manifest)
    @test fci_e2e_validate_artifact(export_manifest)
    @test validate_export_archive_closure(export_manifest, repository_root)

    return (
      fixture_id = fixture_id,
      diagnostic_count = length(diagnostics),
      criterion_count = Int(report["data"]["criterion_counts"]["total"]),
      missing_count = length(report["data"]["missing_data_ledger"]),
      markdown_sha256 = receipt["data"]["output_markdown_sha256"],
      archive_sha256 = export_result["archive_sha256"],
      archive_size_bytes = export_result["archive_size_bytes"],
      legacy_v1_replayed = legacy_replay !== nothing,
    )
  finally
    isdir(model_work_root) && rm(model_work_root; recursive = true, force = true)
  end
end

@testset "end-to-end compact three-FCI regression pipeline" begin
  nonce = "$(getpid())-$(time_ns())"
  results = Any[
    fci_e2e_run_fixture(fixture_id, "$(index)-$(nonce)")
    for (index, fixture_id) in enumerate(FCI_E2E_FIXTURE_IDS)
  ]
  @test [result.fixture_id for result in results] == FCI_E2E_FIXTURE_IDS
  @test all(result.diagnostic_count >= 4 for result in results)
  @test all(result.criterion_count > 0 for result in results)
  @test all(result.missing_count > 0 for result in results)
  @test length(unique(result.markdown_sha256 for result in results)) == length(results)
  @test length(unique(result.archive_sha256 for result in results)) == length(results)
  @test all(result.archive_size_bytes > 0 for result in results)
  @test [result.legacy_v1_replayed for result in results] == [false, false, true]
end
