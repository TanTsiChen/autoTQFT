using SHA
import JSON3

if !isdefined(LatticeNumericsHarness, :ReportAssembler)
  Base.include(
    LatticeNumericsHarness,
    joinpath(@__DIR__, "..", "..", "src", "diagnostics", "ReportAssembler.jl"),
  )
end

if !isdefined(@__MODULE__, :validate_registered_schema)
  include(joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl"))
end

const ReportAssemblerForTest = LatticeNumericsHarness.ReportAssembler
const RendererForTest = LatticeNumericsHarness.Renderer
const ExporterForTest = LatticeNumericsHarness.Exporter
const TEST_SHA_A = repeat("a", 64)
const TEST_SHA_B = repeat("b", 64)
const TEST_SHA_C = repeat("c", 64)
const TEST_RUN_PREFIX = "lattice_numerics/work/report-pipeline/ed/test-run/outputs"
const PIPELINE_SCHEMA_ROOT = joinpath(
  @__DIR__, "..", "..", "..", "library", "common", "artifacts", "schemas",
)

function validate_pipeline_envelope(artifact)
  schema_filename = Dict(
    "comprehensive-topology-report-v2" => "comprehensive-topology-report-v2.schema.json",
    "report-rendering-receipt-v2" => "report-rendering-receipt-v2.schema.json",
    "diagnostic-export-manifest-v1" => "diagnostic-export-manifest-v1.schema.json",
  )[String(artifact["artifact_type"])]
  validate_registered_schema(artifact, joinpath(PIPELINE_SCHEMA_ROOT, schema_filename))
  validate_artifact_semantics(artifact)
  return true
end

function write_pipeline_json(path, value)
  open(path, "w") do io
    JSON3.write(io, value)
    write(io, '\n')
  end
end

function pipeline_counts(statuses, vocabulary)
  result = Dict{String, Any}(status => count(==(status), statuses) for status in vocabulary)
  result["total"] = length(statuses)
  return result
end

function pipeline_criterion(; status = "REPORTED", raw_value = 1.0, missing = false)
  return Dict{String, Any}(
    "criterion_id" => missing ? "spectrum.cross_size_gap" : "mes.restart_summary",
    "criterion_instance_id" => missing ?
      "spectrum.cross_size_gap@campaign" : "mes.restart_summary@size-l24",
    "scope" => missing ?
      Dict("scope_id" => "campaign", "scope_kind" => "CAMPAIGN") :
      Dict("scope_id" => "size-l24", "scope_kind" => "SIZE", "size_id" => "size-l24"),
    "status" => status,
    "reason_code" => missing ? "APPLICABLE_INPUT_MISSING" : "APPLICABLE_RAW_VALUE_AVAILABLE",
    "execution_state" => missing ? "NOT_EXECUTED" : "EXECUTED",
    "data_sufficiency_state" => missing ? "INSUFFICIENT" : "SUFFICIENT",
    "evaluation_state" => missing ? "NOT_REQUESTED" : "EVALUATED",
    "data_requirement" => Dict{String, Any}(
      "required_count" => missing ? 4 : 1,
      "observed_count" => missing ? 2 : 1,
      "required_scope" => missing ? "shape-compatible sizes" : "selected size",
      "satisfied" => !missing,
      "missing_inputs" => missing ? ["two additional comparable sizes"] : String[],
      "next_executable_action" => missing ? "Complete two additional comparable sizes." : nothing,
    ),
    "raw_result" => Dict("value" => raw_value),
    "derived_result" => nothing,
    "threshold" => nothing,
    "source_artifacts" => Any[],
  )
end

function pipeline_diagnostic(criteria; phase = "BLIND", artifact_id = "diagnostic.mes")
  statuses = String[String(criterion["status"]) for criterion in criteria]
  data = Dict{String, Any}(
    "diagnostic_instance_id" => "mes:size-l24",
    "observable_id" => "mes",
    "suite_id" => phase == "BLIND" ? "mes" : "benchmark_comparison",
    "criterion_registry_version" => "2",
    "criterion_registry_sha256" => TEST_SHA_A,
    "evaluation_phase" => phase,
    "scope" => Dict("scope_id" => "size-l24", "scope_kind" => "SIZE", "size_id" => "size-l24"),
    "criteria" => criteria,
    "criterion_counts" => pipeline_counts(statuses, (
      "PASS", "FAIL", "REPORTED", "INSUFFICIENT_DATA", "NOT_EVALUATED",
      "NOT_APPLICABLE", "UNRESOLVED",
    )),
    "coverage" => Dict("complete" => true),
    "payload_summary" => Any[],
  )
  return Dict{String, Any}(
    "schema_version" => "observable-diagnostic-v2",
    "artifact_type" => "observable-diagnostic-v2",
    "artifact_id" => artifact_id,
    "run_id" => "test-run",
    "status" => "COMPLETED",
    "parent_artifacts" => Any[],
    "data" => data,
  )
end

function pipeline_claim_ledger()
  claim = Dict{String, Any}(
    "claim_id" => "claim.mes_reproduced", "status" => "ESTABLISHED",
    "scope_selector" => "SELECTED_MODULAR_SIZE", "quantifier" => "EXISTS",
    "decision_rule_id" => "required_criteria_pass",
  )
  return Dict{String, Any}(
    "schema_version" => "claim-ledger-v2",
    "artifact_type" => "claim-ledger-v2",
    "artifact_id" => "claims.test",
    "run_id" => "test-run",
    "status" => "COMPLETED",
    "data" => Dict{String, Any}(
      "registry_sha256" => TEST_SHA_B,
      "criterion_registry_sha256" => TEST_SHA_A,
      "claims" => Any[claim],
      "claim_counts" => pipeline_counts(
        ["ESTABLISHED"],
        (
          "ESTABLISHED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NOT_EVALUATED",
          "NOT_APPLICABLE", "UNRESOLVED",
        ),
      ),
    ),
  )
end

function pipeline_report_artifact(raw_value = 1.0)
  criteria = Any[
    pipeline_criterion(raw_value = raw_value),
    pipeline_criterion(status = "INSUFFICIENT_DATA", missing = true),
  ]
  diagnostic = pipeline_diagnostic(criteria)
  claims = pipeline_claim_ledger()
  diagnostic_binding = Dict{String, Any}(
    "artifact" => diagnostic,
    "path" => "$(TEST_RUN_PREFIX)/diagnostic-mes.json",
    "sha256" => TEST_SHA_B,
  )
  claim_binding = Dict{String, Any}(
    "artifact" => claims,
    "path" => "$(TEST_RUN_PREFIX)/claims.json",
    "sha256" => TEST_SHA_C,
  )
  metadata = Dict{String, Any}(
    "report_id" => "report.test",
    "model_id" => "model.test",
    "model_snapshot_sha256" => TEST_SHA_A,
    "run_or_campaign_ids" => ["test-run"],
    "system_sizes" => ["size-l24"],
    "resource_profile_id" => "local",
    "resource_probe_id" => "probe.test",
    "implementation_hashes" => [TEST_SHA_C],
    "rendered_markdown_path" => "$(TEST_RUN_PREFIX)/report.md",
    "rendered_markdown_sha256" => TEST_SHA_B,
  )
  report = ReportAssemblerForTest.assemble_comprehensive_report_artifact(
    metadata, Any[diagnostic_binding], claim_binding,
  )
  return report, diagnostic, claims, diagnostic_binding, claim_binding
end

@testset "schema-shaped comprehensive report assembly" begin
  report, diagnostic, claims, diagnostic_binding, claim_binding = pipeline_report_artifact()
  @test report["schema_version"] == "comprehensive-topology-report-v2"
  @test validate_pipeline_envelope(report)
  @test report["artifact_type"] == report["schema_version"]
  @test report["status"] == "COMPLETED"
  @test report["data"]["criterion_counts"]["total"] == 2
  @test report["data"]["claim_counts"]["ESTABLISHED"] == 1
  @test report["data"]["observable_diagnostics"][1]["evaluation_phase"] == "BLIND"
  @test report["data"]["claim_ledger"]["artifact_id"] == "claims.test"
  @test length(report["data"]["missing_data_ledger"]) == 1
  missing = only(report["data"]["missing_data_ledger"])
  @test missing["criterion_instance_id"] == "spectrum.cross_size_gap@campaign"
  @test missing["scope"] == Dict("scope_id" => "campaign", "scope_kind" => "CAMPAIGN")
  @test missing["observed"] == 2
  @test missing["required"] == 4
  @test missing["next_executable_action"] == "Complete two additional comparable sizes."
  @test diagnostic["data"]["criteria"][1]["raw_result"]["value"] == 1.0
  @test sort(String.(get.(report["parent_artifacts"], "artifact_id", ""))) ==
    ["claims.test", "diagnostic.mes"]

  post_seal = pipeline_diagnostic(
    Any[pipeline_criterion()]; phase = "POST_SEAL_BENCHMARK", artifact_id = "benchmark.test",
  )
  invalid_binding = Dict{String, Any}(
    "artifact" => post_seal,
    "path" => "$(TEST_RUN_PREFIX)/benchmark.json",
    "sha256" => TEST_SHA_A,
  )
  @test_throws ErrorException ReportAssemblerForTest.assemble_comprehensive_report(
    report["data"], Any[invalid_binding], claim_binding,
  )

  benchmark_binding = Dict{String, Any}(
    "artifact" => post_seal,
    "path" => "$(TEST_RUN_PREFIX)/benchmark.json",
    "sha256" => TEST_SHA_A,
  )
  @test_throws ErrorException ReportAssemblerForTest.assemble_comprehensive_report_artifact(
    report["data"], Any[diagnostic_binding], claim_binding;
    post_seal_benchmark_appendices = Any[benchmark_binding],
  )
  merge!(benchmark_binding, Dict{String, Any}(
    "eligibility_receipt_artifact_type" => "benchmark-eligibility-receipt-v1",
    "eligibility_receipt_artifact_id" => "eligibility.test",
    "eligibility_receipt_path" => "$(TEST_RUN_PREFIX)/eligibility.json",
    "eligibility_receipt_sha256" => TEST_SHA_C,
  ))
  report_with_benchmark = ReportAssemblerForTest.assemble_comprehensive_report_artifact(
    report["data"], Any[diagnostic_binding], claim_binding;
    post_seal_benchmark_appendices = Any[benchmark_binding],
  )
  @test validate_pipeline_envelope(report_with_benchmark)
  @test length(report_with_benchmark["data"]["post_seal_benchmark_appendices"]) == 1
  @test any(
    parent -> parent["artifact_id"] == "eligibility.test",
    report_with_benchmark["parent_artifacts"],
  )
  @test any(
    entry -> entry["role"] == "BENCHMARK_ELIGIBILITY",
    report_with_benchmark["data"]["artifact_ledger"],
  )
end

@testset "bounded renderer externalizes MES evidence and emits a full receipt" begin
  @test RendererForTest.canonical_json("\0") == "\"\\u0000\""
  restart_records = Any[
    Dict{String, Any}(
      "restart_id" => "r$(index)", "converged" => index <= 23,
      "selected" => index in (2, 7),
      "termination_reason" => index <= 23 ? "CONVERGED" : "ITERATION_STOP",
      "coefficient" => [index, index + 1, index + 2],
    )
    for index in 1:30
  ]
  report, diagnostic, claims, _, _ = pipeline_report_artifact(restart_records)
  diagnostic["data"]["criteria"][1]["source_artifacts"] = Any[Dict{String, Any}(
    "artifact_type" => "ground-space-v1",
    "artifact_id" => "ground.size-l24",
    "path" => "$(TEST_RUN_PREFIX)/ground-size-l24.json",
    "sha256" => TEST_SHA_A,
  )]
  missing_entry = only(report["data"]["missing_data_ledger"])
  missing_entry["missing_input"] = "typed_source_operand"
  missing_entry["next_executable_action"] =
    "Produce the registered source artifact for this criterion scope."
  written = Dict{String, String}()
  writer = function (role, contents, digest)
    written[digest] = contents
    return "$(TEST_RUN_PREFIX)/payloads/$(role)-$(digest).json"
  end
  rendered = RendererForTest.render_bounded_markdown(
    report, Any[diagnostic], claims;
    payload_writer = writer,
  )
  replayed = RendererForTest.render_bounded_markdown(
    report, Any[diagnostic], claims;
    payload_writer = writer,
  )
  @test rendered.markdown == replayed.markdown
  @test rendered.rendering_usage["externalized_value_count"] == 1
  @test length(rendered.externalized_payloads) == 1
  payload = only(rendered.externalized_payloads)
  @test payload["record_count"] == 30
  @test occursin("30 optimization attempts were recorded", payload["rendered_summary"])
  @test occursin("23 converged", payload["rendered_summary"])
  @test occursin("2 attempts were selected", payload["rendered_summary"])
  @test !occursin("restart_count", payload["rendered_summary"])
  @test !occursin("converged_count", payload["rendered_summary"])
  @test !occursin("r2", payload["rendered_summary"])
  @test bytes2hex(sha256(codeunits(written[payload["sha256"]]))) == payload["sha256"]
  @test !occursin("\"coefficient\":[", rendered.markdown)
  @test rendered.inline_usage["within_budget"]
  @test rendered.objective_language_lint["passed"]
  for heading in (
    "# Detailed Numerical Check Report",
    "## Calculation details",
    "## Checks performed",
    "## Checks that could not be completed",
    "## Conclusions supported by the checks",
    "## Optional comparison with known results",
    "## Technical details",
    "### Identifiers",
    "### Source files for individual checks",
    "### Large saved result files",
    "### Files used for this report",
  )
    @test occursin(heading, rendered.markdown)
  end
  @test occursin("| Check | System size or calculation part | Result | Measured value | Calculated value | Required value or limit | Reason |", rendered.markdown)
  @test occursin("| Conclusion | Status |", rendered.markdown)
  main_report, technical_details = split(
    rendered.markdown, "\n## Technical details\n"; limit = 2,
  )
  @test occursin("minimum-entanglement state (MES)", main_report)
  @test occursin("δ/Δ is the dimensionless finite-size splitting ratio", main_report)
  @test findfirst("q is the candidate", main_report).start < findfirst("| Field |", main_report).start
  @test !occursin("exact solver", lowercase(main_report))
  @test occursin("### MES — Size l24", main_report)
  @test occursin("MES restart summary", main_report)
  @test occursin("Conclusion MES reproduced", main_report)
  @test occursin("A required numerical result", main_report)
  @test occursin(
    "Run the calculation that provides the data needed for this check.", main_report,
  )
  @test occursin("The required numerical result was available", main_report)
  @test occursin("See the saved result listed in Technical details.", main_report)
  for internal in (
    "mes.restart_summary", "claim.mes_reproduced", "diagnostic.mes",
    "observable-diagnostic-v2", "typed_source_operand", "source artifact",
    "criterion scope", "restart_count", "converged_count", TEST_SHA_A,
    TEST_SHA_B, TEST_SHA_C, TEST_RUN_PREFIX, "report.test", "test-run",
  )
    @test !occursin(internal, main_report)
  end
  @test occursin("MES restart summary (`mes.restart_summary`)", technical_details)
  @test occursin("$(TEST_RUN_PREFIX)/ground-size-l24.json", technical_details)
  @test occursin("Ground size l24 (`ground.size-l24`)", technical_details)
  @test occursin("Numerical checks (`BLIND_DIAGNOSTIC`)", technical_details)
  @test occursin("Numerical checks file v2 (`observable-diagnostic-v2`)", technical_details)
  @test occursin("MES checks (`diagnostic.mes`)", technical_details)
  @test occursin(TEST_SHA_A, technical_details)
  @test occursin(TEST_SHA_B, technical_details)
  @test occursin(TEST_SHA_C, technical_details)
  @test occursin("report.test", technical_details)
  @test occursin("test-run", technical_details)
  @test !occursin("Payload:", rendered.markdown)
  @test !occursin("payload-required", rendered.markdown)
  for forbidden in (
    "Lattice Numerics Diagnostic Report", "Report metadata", "Criterion diagnostics",
    "Missing-data ledger", "Claim ledger", "Post-seal benchmark appendix",
    "External payloads", "Artifact ledger", "Selector", "Quantifier", "Decision rule",
  )
    @test !occursin(forbidden, rendered.markdown)
  end
  for code in (
    "REPORTED", "INSUFFICIENT_DATA", "ESTABLISHED", "NOT_EVALUATED",
    "NOT_APPLICABLE", "UNRESOLVED",
  )
    @test !occursin(Regex("\\b$(code)\\b"), rendered.markdown)
  end

  for technical_value in (
    TEST_SHA_A,
    "$(TEST_RUN_PREFIX)/raw-result.json",
    "diagnostic.raw_result@size-l24",
    "observable-diagnostic-v2",
  )
    technical_report, technical_diagnostic, technical_claims, _, _ =
      pipeline_report_artifact(technical_value)
    technical_render = RendererForTest.render_bounded_markdown(
      technical_report, Any[technical_diagnostic], technical_claims,
    ).markdown
    technical_main = first(split(
      technical_render, "\n## Technical details\n"; limit = 2,
    ))
    @test !occursin(technical_value, technical_main)
    @test occursin(
      "Recorded; the exact technical value is available in the JSON report",
      technical_main,
    )
  end

  report_hash = bytes2hex(sha256(codeunits(RendererForTest.canonical_json(report) * "\n")))
  receipt_data = RendererForTest.rendering_receipt_data(
    rendered;
    source_report_artifact_id = report["artifact_id"],
    source_report_path = "$(TEST_RUN_PREFIX)/report.json",
    source_report_json_sha256 = report_hash,
    output_markdown_path = "$(TEST_RUN_PREFIX)/report.md",
  )
  receipt = RendererForTest.rendering_receipt_envelope(receipt_data, report)
  @test receipt["schema_version"] == "report-rendering-receipt-v2"
  @test validate_pipeline_envelope(receipt)
  @test receipt["data"]["renderer_source_sha256"] == RendererForTest.renderer_source_sha256()
  @test receipt["data"]["template_sha256"] == RendererForTest.render_template_sha256()
  @test receipt["data"]["output_markdown_bytes"] == ncodeunits(rendered.markdown)
  @test receipt["data"]["deterministic_ordering"]["passed"]
  @test receipt["data"]["objective_language_lint"]["passed"]
  @test length(receipt["payloads"]) == 2

  lint = RendererForTest.objective_language_lint("# Result\nThis probab" * "ly passes.\n")
  @test !lint["passed"]
  @test lint["forbidden_phrase_count"] == 1
end

@testset "rendering size budgets fail closed and record bounded exceptions" begin
  report, diagnostic, claims, _, _ = pipeline_report_artifact()
  tiny = LatticeNumericsHarness.RenderingBudget(
    maximum_markdown_bytes = 10,
    maximum_comprehensive_json_bytes = 10_000_000,
  )
  @test_throws ErrorException RendererForTest.render_bounded_markdown(
    report, Any[diagnostic], claims; budget = tiny,
  )
  allowed = RendererForTest.render_bounded_markdown(
    report, Any[diagnostic], claims;
    budget = tiny,
    size_exception = "The registered criterion inventory is finite and requires a larger table.",
  )
  @test length(allowed.budget_exceptions) == 1
  @test allowed.budget_exceptions[1]["metric"] == "MARKDOWN_BYTES"
  @test allowed.budget_exceptions[1]["bounded"]
  @test allowed.budget_exceptions[1]["observed"] == ncodeunits(allowed.markdown)
end

function tar_entry_paths(path)
  bytes = read(path)
  paths = String[]
  offset = 1
  while offset + 511 <= length(bytes)
    header = bytes[offset:(offset + 511)]
    all(iszero, header) && break
    name_bytes = header[1:100]
    name_end = findfirst(iszero, name_bytes)
    name = String(name_end === nothing ? name_bytes : name_bytes[1:(name_end - 1)])
    size_bytes = header[125:136]
    size_end = findfirst(iszero, size_bytes)
    size_text = strip(String(size_end === nothing ? size_bytes : size_bytes[1:(size_end - 1)]))
    size = isempty(size_text) ? 0 : parse(Int, size_text; base = 8)
    push!(paths, name)
    offset += 512 + cld(size, 512) * 512
  end
  return paths
end

function tar_entry_payload(path, target)
  bytes = read(path)
  offset = 1
  while offset + 511 <= length(bytes)
    header = bytes[offset:(offset + 511)]
    all(iszero, header) && break
    name_bytes = header[1:100]
    name_end = findfirst(iszero, name_bytes)
    name = String(name_end === nothing ? name_bytes : name_bytes[1:(name_end - 1)])
    size_bytes = header[125:136]
    size_end = findfirst(iszero, size_bytes)
    size_text = strip(String(size_end === nothing ? size_bytes : size_bytes[1:(size_end - 1)]))
    size = isempty(size_text) ? 0 : parse(Int, size_text; base = 8)
    name == target && return bytes[(offset + 512):(offset + 511 + size)]
    offset += 512 + cld(size, 512) * 512
  end
  error("Tar entry does not exist: $(target)")
end

@testset "deterministic exporter excludes junk and emits a manifest envelope" begin
  mktempdir() do directory
    mkpath(joinpath(directory, "diagnostics"))
    mkpath(joinpath(directory, "reports"))
    mkpath(joinpath(directory, "__MACOSX"))
    source_report = pipeline_report_artifact()[1]
    write_pipeline_json(joinpath(directory, "diagnostics", "report.json"), source_report)
    write(joinpath(directory, "reports", "report.md"), "# Report\n")
    write(joinpath(directory, ".DS_Store"), "junk")
    write(joinpath(directory, "__MACOSX", "._report"), "junk")
    allowlist = ["reports/report.md", "diagnostics/report.json"]
    first_archive = joinpath(directory, "first.tar")
    second_archive = joinpath(directory, "second.tar")
    source_hash = bytes2hex(sha256(read(joinpath(directory, "diagnostics", "report.json"))))
    sealed_hashes = Dict(
      relative => bytes2hex(sha256(read(joinpath(directory, split(relative, '/')...))))
      for relative in allowlist
    )
    keywords = (
      allowlist = allowlist,
      source_report_id = source_report["artifact_id"],
      source_report_archive_entry_path = "diagnostics/report.json",
      source_report_path = "$(TEST_RUN_PREFIX)/diagnostics/report.json",
      source_report_sha256 = source_hash,
      source_repository_prefix = TEST_RUN_PREFIX,
      sealed_paths = allowlist,
      sealed_sha256 = sealed_hashes,
      scientific_roles = Dict(
        "diagnostics/report.json" => "SOURCE_REPORT",
        "reports/report.md" => "RENDERED_REPORT",
      ),
      source_report_validator = validate_pipeline_envelope,
      archive_repository_path = "$(TEST_RUN_PREFIX)/diagnostics.tar",
      portable_manifest_repository_path = "$(TEST_RUN_PREFIX)/export_manifest.json",
      policy_source_path = joinpath(
        LatticeNumericsHarness.find_repository_root(),
        "lattice_numerics", "library", "common", "conventions", "numerical-policies.toml",
      ),
      exporter_source_path = joinpath(
        @__DIR__, "..", "..", "..", "tools", "export_diagnostics.jl",
      ),
    )
    first_result = ExporterForTest.export_diagnostics(directory, first_archive; keywords...)
    reverse_keywords = merge(keywords, (allowlist = reverse(allowlist),))
    second_result = ExporterForTest.export_diagnostics(
      directory, second_archive; reverse_keywords...,
    )
    @test first_result["archive_sha256"] == second_result["archive_sha256"]
    @test tar_entry_paths(first_archive) == [
      "diagnostics/report.json", "export_manifest.json", "reports/report.md",
    ]
    @test tar_entry_payload(first_archive, "diagnostics/report.json") ==
      read(joinpath(directory, "diagnostics", "report.json"))
    @test !any(path -> occursin("DS_Store", path) || occursin("MACOSX", path), tar_entry_paths(first_archive))
    @test all(
      file -> startswith(file["source_path"], TEST_RUN_PREFIX),
      first_result["manifest"]["files"],
    )
    @test first_result["manifest"]["determinism_receipt"]["byte_identical"]
    @test first_result["manifest"]["archive"]["timestamp_normalization"] == Dict(
      "strategy" => "fixed_utc_timestamp",
      "normalized_timestamp_utc" => "1970-01-01T00:00:00Z",
    )
    envelope = ExporterForTest.export_manifest_envelope(first_result, source_report)
    @test envelope["schema_version"] == "diagnostic-export-manifest-v1"
    @test validate_pipeline_envelope(envelope)
    @test envelope["data"]["source_report"]["sha256"] == source_hash
    @test envelope["implementation"]["source_sha256"] ==
      first_result["manifest"]["exporter"]["source_sha256"]
    @test envelope["payloads"][1]["role"] == "portable_manifest"
    @test_throws ErrorException ExporterForTest.export_manifest_envelope(
      first_result, source_report; metadata = Dict("method" => "dmrg"),
    )

    bad_hash_keywords = merge(keywords, (source_report_sha256 = TEST_SHA_A,))
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, joinpath(directory, "bad-hash.tar");
      bad_hash_keywords...,
    )
    unsealed_keywords = merge(keywords, (sealed_paths = ["diagnostics/report.json"],))
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, joinpath(directory, "unsealed.tar");
      unsealed_keywords...,
    )
    wrong_seal_keywords = merge(
      keywords,
      (sealed_sha256 = merge(sealed_hashes, Dict("reports/report.md" => TEST_SHA_A)),),
    )
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, joinpath(directory, "wrong-seal.tar");
      wrong_seal_keywords...,
    )
    wrong_report_keywords = merge(keywords, (source_report_id = "report.other",))
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, joinpath(directory, "wrong-report.tar");
      wrong_report_keywords...,
    )
    invalid_path_archive = joinpath(directory, "invalid-path.tar")
    invalid_path_keywords = merge(keywords, (archive_repository_path = "report.json",))
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, invalid_path_archive; invalid_path_keywords...,
    )
    @test !isfile(invalid_path_archive)
    source_report_bytes = read(joinpath(directory, "diagnostics", "report.json"))
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, joinpath(directory, "diagnostics", "report.json"); keywords...,
    )
    @test read(joinpath(directory, "diagnostics", "report.json")) == source_report_bytes
    incomplete_roles = merge(
      keywords, (scientific_roles = Dict("diagnostics/report.json" => "SOURCE_REPORT"),),
    )
    @test_throws ErrorException ExporterForTest.export_diagnostics(
      directory, joinpath(directory, "incomplete-roles.tar"); incomplete_roles...,
    )
    @test_throws ErrorException ExporterForTest.validate_export_allowlist(directory, [".DS_Store"])
    @test_throws ErrorException ExporterForTest.validate_export_allowlist(
      directory, ["__MACOSX/._report"],
    )
    if Sys.isunix()
      symlink(joinpath(directory, "diagnostics"), joinpath(directory, "linked-diagnostics"))
      @test_throws ErrorException ExporterForTest.validate_export_allowlist(
        directory, ["linked-diagnostics/report.json"],
      )
    end
  end
end

@testset "report pipeline CLIs emit typed artifact envelopes" begin
  mktempdir() do directory
    report, diagnostic, claims, diagnostic_binding, claim_binding = pipeline_report_artifact()
    metadata = Dict{String, Any}(
      key => value for (key, value) in report["data"]
      if key in (
        "report_id", "model_id", "model_snapshot_sha256", "run_or_campaign_ids",
        "system_sizes", "resource_profile_id", "resource_probe_id", "implementation_hashes",
        "rendered_markdown_path", "rendered_markdown_sha256",
      )
    )
    assembly_request = Dict{String, Any}(
      "report_metadata" => metadata,
      "diagnostics" => Any[diagnostic_binding],
      "claim_ledger" => claim_binding,
    )
    assembly_request_path = joinpath(directory, "assembly-request.json")
    assembly_output_path = joinpath(directory, "assembled-report.json")
    write_pipeline_json(assembly_request_path, assembly_request)
    assembly_cli = joinpath(
      @__DIR__, "..", "..", "..", "tools", "assemble_comprehensive_report.jl",
    )
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $assembly_cli $assembly_request_path $assembly_output_path`;
      stdout = devnull, stderr = devnull,
    ))
    assembled = JSON3.read(read(assembly_output_path, String), Dict{String, Any})
    @test assembled["artifact_type"] == "comprehensive-topology-report-v2"
    @test validate_pipeline_envelope(assembled)
    @test assembled["implementation"]["source_sha256"] ==
      bytes2hex(sha256(read(assembly_cli)))
    assembly_replay_path = joinpath(directory, "assembled-report-replay.json")
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $assembly_cli $assembly_request_path $assembly_replay_path`;
      stdout = devnull, stderr = devnull,
    ))
    @test read(assembly_output_path) == read(assembly_replay_path)

    source_report_path = joinpath(directory, "source-report.json")
    markdown_path = joinpath(directory, "report.md")
    receipt_path = joinpath(directory, "rendering-receipt.json")
    render_request = Dict{String, Any}(
      "report" => report,
      "diagnostics" => Any[diagnostic],
      "claim_ledger" => claims,
      "source_report_file" => source_report_path,
      "source_report_path" => "$(TEST_RUN_PREFIX)/source-report.json",
      "output_markdown_path" => report["data"]["rendered_markdown_path"],
    )
    render_request_path = joinpath(directory, "render-request.json")
    write_pipeline_json(source_report_path, report)
    write_pipeline_json(render_request_path, render_request)
    render_cli = joinpath(@__DIR__, "..", "..", "..", "tools", "render_diagnostic_report.jl")
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $render_cli $render_request_path $markdown_path`;
      stdout = devnull, stderr = devnull,
    ))
    report["data"]["rendered_markdown_sha256"] = bytes2hex(sha256(read(markdown_path)))
    write_pipeline_json(source_report_path, report)
    write_pipeline_json(render_request_path, render_request)
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $render_cli $render_request_path $markdown_path $receipt_path`;
      stdout = devnull, stderr = devnull,
    ))
    receipt = JSON3.read(read(receipt_path, String), Dict{String, Any})
    @test receipt["artifact_type"] == "report-rendering-receipt-v2"
    @test validate_pipeline_envelope(receipt)
    @test receipt["data"]["output_markdown_sha256"] == bytes2hex(sha256(read(markdown_path)))
    markdown_replay_path = joinpath(directory, "report-replay.md")
    receipt_replay_path = joinpath(directory, "rendering-receipt-replay.json")
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $render_cli $render_request_path $markdown_replay_path $receipt_replay_path`;
      stdout = devnull, stderr = devnull,
    ))
    @test read(markdown_path) == read(markdown_replay_path)
    @test read(receipt_path) == read(receipt_replay_path)

    export_request = Dict{String, Any}(
      "source_root" => directory,
      "allowlist" => ["source-report.json", "report.md", "rendering-receipt.json"],
      "sealed_paths" => ["source-report.json", "report.md", "rendering-receipt.json"],
      "sealed_sha256" => Dict(
        relative => bytes2hex(sha256(read(joinpath(directory, relative))))
        for relative in ("source-report.json", "report.md", "rendering-receipt.json")
      ),
      "scientific_roles" => Dict(
        "source-report.json" => "SOURCE_REPORT",
        "report.md" => "RENDERED_REPORT",
        "rendering-receipt.json" => "VALIDATION_RECEIPT",
      ),
      "source_report" => report,
      "source_report_archive_entry_path" => "source-report.json",
      "source_report_path" => "$(TEST_RUN_PREFIX)/bundle/source-report.json",
      "source_repository_prefix" => "$(TEST_RUN_PREFIX)/bundle",
      "archive_repository_path" => "$(TEST_RUN_PREFIX)/bundle/diagnostics.tar",
      "portable_manifest_repository_path" => "$(TEST_RUN_PREFIX)/bundle/export_manifest.json",
    )
    export_request_path = joinpath(directory, "export-request.json")
    archive_path = joinpath(directory, "diagnostics.tar")
    manifest_path = joinpath(directory, "manifest-artifact.json")
    write_pipeline_json(export_request_path, export_request)
    export_cli = joinpath(@__DIR__, "..", "..", "..", "tools", "export_diagnostics.jl")
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $export_cli $export_request_path $archive_path $manifest_path`;
      stdout = devnull, stderr = devnull,
    ))
    manifest = JSON3.read(read(manifest_path, String), Dict{String, Any})
    @test manifest["artifact_type"] == "diagnostic-export-manifest-v1"
    @test validate_pipeline_envelope(manifest)
    @test manifest["data"]["determinism_receipt"]["byte_identical"]
    @test manifest["implementation"]["source_sha256"] ==
      bytes2hex(sha256(read(export_cli)))
    archive_replay_path = joinpath(directory, "diagnostics-replay.tar")
    manifest_replay_path = joinpath(directory, "manifest-artifact-replay.json")
    @test success(pipeline(
      `$(Base.julia_cmd()) --startup-file=no $export_cli $export_request_path $archive_replay_path $manifest_replay_path`;
      stdout = devnull, stderr = devnull,
    ))
    @test read(archive_path) == read(archive_replay_path)
    @test read(manifest_path) == read(manifest_replay_path)
  end
end
