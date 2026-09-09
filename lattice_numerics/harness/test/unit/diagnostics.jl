using SHA
using .LatticeNumericsHarness: project_criterion_status, resolve_policy,
  resolve_typed_source, select_scopes, quantify_scopes, evaluate_claim,
  evaluate_criterion, validate_v2_criterion!, render_bounded_markdown,
  assemble_missing_data_ledger,
  validate_source_receipt_closure, assemble_claim_ledger

@testset "criterion state projection" begin
  @test project_criterion_status(
    "APPLICABLE", "EXECUTED", "SUFFICIENT", "EVALUATED";
    comparison_result = true,
  ).status == "PASS"
  @test project_criterion_status(
    "APPLICABLE", "EXECUTED", "SUFFICIENT", "EVALUATED";
    comparison_result = false,
  ).status == "FAIL"
  @test project_criterion_status(
    "APPLICABLE", "EXECUTED", "SUFFICIENT", "EVALUATED";
    criterion_type = "DESCRIPTIVE", raw_value_available = true,
  ).status == "REPORTED"
  @test project_criterion_status(
    "APPLICABLE", "NOT_EXECUTED", "INSUFFICIENT", "NOT_REQUESTED",
  ).status == "INSUFFICIENT_DATA"
  @test project_criterion_status(
    "APPLICABLE", "NOT_EXECUTED", "SUFFICIENT", "NOT_REQUESTED",
  ).status == "NOT_EVALUATED"
  @test project_criterion_status(
    "NOT_APPLICABLE", "NOT_EXECUTED", "NOT_REQUIRED", "NOT_REQUESTED",
  ).status == "NOT_APPLICABLE"
  @test project_criterion_status(
    "APPLICABLE", "ATTEMPTED", "SUFFICIENT", "UNRESOLVED";
    unresolved_operand = "branch",
  ).status == "UNRESOLVED"
  @test_throws ErrorException project_criterion_status(
    "APPLICABLE", "EXECUTED", "INSUFFICIENT", "EVALUATED";
    comparison_result = false,
  )
end

@testset "schema-shaped missing-data ledger" begin
  diagnostic = Dict("criteria" => Any[Dict{String, Any}(
    "criterion_id" => "spectrum.first_excluded_state_present",
    "criterion_instance_id" => "spectrum.first_excluded_state_present@l18",
    "scope" => Dict("scope_id" => "l18", "scope_kind" => "SIZE"),
    "execution_state" => "NOT_EXECUTED",
    "data_sufficiency_state" => "INSUFFICIENT",
    "evaluation_state" => "NOT_REQUESTED",
    "reason_code" => "APPLICABLE_INPUT_MISSING",
    "status" => "INSUFFICIENT_DATA",
    "data_requirement" => Dict(
      "required_count" => 4,
      "observed_count" => 3,
      "missing_inputs" => ["first_excluded_state"],
      "next_executable_action" => "Compute one additional eigenpair.",
    ),
  )])
  ledger = assemble_missing_data_ledger(Any[diagnostic])
  @test length(ledger) == 1
  @test ledger[1]["criterion_instance_id"] ==
    "spectrum.first_excluded_state_present@l18"
  @test ledger[1]["scope"]["scope_kind"] == "SIZE"
  @test ledger[1]["observed"] == 3
  @test ledger[1]["required"] == 4
  @test ledger[1]["next_executable_action"] == "Compute one additional eigenpair."
  @test !haskey(ledger[1], "observed_count")
end

@testset "policy resolution" begin
  stable = Dict{String, Any}(
    "criterion_id" => "test.stable",
    "allowed_threshold_origins" => ["USER_REQUEST", "GENERIC_POLICY"],
    "priority_order" => ["USER_REQUEST", "GENERIC_POLICY"],
    "override_allowed" => true,
    "generic_policy_id" => "test_policy_v1",
    "policy_value_path" => "maximum_error",
    "comparison_operator" => "LE",
  )
  policies = Dict{String, Any}(
    "test_policy_v1" => Dict("policy_version" => "1", "maximum_error" => 0.1),
  )
  generic = resolve_policy(stable; policy_registry = policies)
  @test generic["selected_origin"] == "GENERIC_POLICY"
  @test generic["resolved_threshold"]["value"] == 0.1

  requested = resolve_policy(
    stable,
    [Dict(
      "origin" => "USER_REQUEST", "policy_id" => "run", "policy_version" => "1",
      "value" => 0.05, "operator" => "LE", "available" => true,
    )];
    policy_registry = policies,
  )
  @test requested["selected_origin"] == "USER_REQUEST"
  @test requested["resolved_threshold"]["value"] == 0.05
  lower_priority = Dict(
    "origin" => "GENERIC_POLICY", "policy_id" => "manual-generic",
    "policy_version" => "1", "value" => 0.1, "operator" => "LE",
    "available" => true,
  )
  replay_a = resolve_policy(stable, Any[lower_priority, Dict(
    "origin" => "USER_REQUEST", "policy_id" => "run", "policy_version" => "1",
    "value" => 0.05, "operator" => "LE", "available" => true,
  )]; policy_registry = Dict{String, Any}())
  replay_b = resolve_policy(stable, reverse(Any[lower_priority, Dict(
    "origin" => "USER_REQUEST", "policy_id" => "run", "policy_version" => "1",
    "value" => 0.05, "operator" => "LE", "available" => true,
  )]); policy_registry = Dict{String, Any}())
  @test replay_a == replay_b

  model_dependent = Dict{String, Any}(
    "criterion_id" => "test.model_dependent",
    "allowed_threshold_origins" => ["USER_REQUEST", "WORKFLOW_CONFIGURATION"],
    "priority_order" => ["USER_REQUEST", "WORKFLOW_CONFIGURATION"],
  )
  @test resolve_policy(model_dependent)["resolution_status"] == "UNRESOLVED"

  exact = Dict{String, Any}(
    "criterion_id" => "test.identity",
    "allowed_threshold_origins" => ["EXACT_IDENTITY"],
    "priority_order" => ["EXACT_IDENTITY"],
    "exact_value" => true,
  )
  @test resolve_policy(exact)["selected_origin"] == "EXACT_IDENTITY"
end

@testset "typed source resolution" begin
  artifacts = Any[
    Dict{String, Any}(
      "artifact_type" => "low-energy-spectrum-v1",
      "artifact_id" => "spectrum-L18",
      "path" => "outputs/spectrum-L18.json",
      "sha256" => repeat("a", 64),
      "data" => Dict("size_id" => "L18", "gap" => 0.4),
    ),
    Dict{String, Any}(
      "artifact_type" => "low-energy-spectrum-v1",
      "artifact_id" => "spectrum-L24",
      "path" => "outputs/spectrum-L24.json",
      "sha256" => repeat("b", 64),
      "data" => Dict("size_id" => "L24", "gap" => 0.3),
    ),
  ]
  resolved = resolve_typed_source(
    "SpectrumPerSizeSourceAdapter", artifacts;
    selector = Dict("size_id" => "L24"), operand_pointer = "/data/gap",
  )
  @test resolved.value == 0.3
  @test resolved.receipt["selected_sources"][1]["artifact_id"] == "spectrum-L24"
  @test_throws ErrorException resolve_typed_source(
    "SpectrumPerSizeSourceAdapter", artifacts; operand_pointer = "/data/gap",
  )
  ambiguous = resolve_typed_source(
    "SpectrumPerSizeSourceAdapter", artifacts;
    operand_pointer = "/data/gap", strict = false,
  )
  @test ambiguous.value === nothing
  @test ambiguous.receipt["resolution_status"] == "AMBIGUOUS"
  @test all(candidate -> !candidate["selected"], ambiguous.receipt["candidates"])
end

@testset "source receipt closes over direct parent bytes and value" begin
  mktempdir() do repository_root
    source_directory = joinpath(repository_root, "lattice_numerics")
    mkpath(source_directory)
    source_path = joinpath(source_directory, "source.json")
    repository_relative_source = "lattice_" * "numerics/source.json"
    source_bytes = """
    {"artifact_type":"low-energy-spectrum-v1","artifact_id":"spectrum-l18",\
    "model_snapshot_sha256":"$(repeat("c", 64))","data":{"gap":0.25}}
    """
    write(source_path, source_bytes)
    source_hash = bytes2hex(sha256(read(source_path)))
    parent = Dict{String, Any}(
      "artifact_type" => "low-energy-spectrum-v1",
      "artifact_id" => "spectrum-l18",
      "path" => repository_relative_source,
      "sha256" => source_hash,
    )
    source = merge(copy(parent), Dict("json_pointer" => "/data/gap"))
    receipt = Dict{String, Any}(
      "source_adapter_id" => "SpectrumPerSizeSourceAdapter",
      "source_adapter_sha256" => LatticeNumericsHarness.SourceResolver.source_sha256(),
      "resolution_status" => "RESOLVED",
      "candidates" => Any[merge(copy(parent), Dict(
        "scope_match" => true, "selected" => true, "rejection_reason" => nothing,
      ))],
      "selected_sources" => Any[source],
    )
    @test validate_source_receipt_closure(
      receipt,
      Any[parent];
      repository_root = repository_root,
      expected_raw_value = 0.25,
      compare_expected_raw_value = true,
      model_snapshot_sha256 = repeat("c", 64),
    )
    @test_throws ErrorException validate_source_receipt_closure(
      receipt,
      Any[parent];
      repository_root = repository_root,
      expected_raw_value = 0.3,
      compare_expected_raw_value = true,
      model_snapshot_sha256 = repeat("c", 64),
    )
  end
end

@testset "scope and claim replay" begin
  scopes = Any[
    Dict("scope_id" => "L18", "validation_ready" => true, "completed" => true, "size_metric_value" => 4.0),
    Dict("scope_id" => "L24", "validation_ready" => true, "completed" => true, "size_metric_value" => 5.0),
    Dict("scope_id" => "L30", "validation_ready" => false, "completed" => false, "size_metric_value" => 6.0),
  ]
  largest = select_scopes("LARGEST_VALIDATION_READY_SIZE", scopes)
  @test largest.receipt["selected_scope_ids"] == ["L24"]
  @test quantify_scopes(scopes, scope -> Bool(scope["validation_ready"]); quantifier = "EXISTS")["satisfied"]
  @test !quantify_scopes(scopes, scope -> Bool(scope["validation_ready"]); quantifier = "FOR_ALL")["satisfied"]

  rule = Dict{String, Any}(
    "claim_id" => "claim.test", "claim_text" => "At least one size is isolated",
    "scope_selector" => "ANY_VALIDATION_READY_SIZE", "quantifier" => "EXISTS",
    "required_criteria" => ["spectrum.isolated"], "optional_criteria" => Any[],
    "contradiction_criteria" => ["spectrum.isolated"],
  )
  snapshots = Any[
    Dict("criterion_id" => "spectrum.isolated", "scope" => "L18", "status" => "FAIL"),
    Dict("criterion_id" => "spectrum.isolated", "scope" => "L24", "status" => "PASS"),
  ]
  claim = evaluate_claim(rule, snapshots, scopes)
  @test claim["status"] == "ESTABLISHED"
  @test claim["scope_selection_receipt"]["quantifier_result"]["selected_count"] == 1
  ledger = assemble_claim_ledger(Any[rule], snapshots, scopes)
  @test ledger["claim_counts"]["ESTABLISHED"] == 1
  @test ledger["claim_counts"]["total"] == 1
  @test ledger["scope_resolver_sha256"] ==
    LatticeNumericsHarness.ScopeResolver.scope_resolver_sha256()
end

@testset "criterion evaluation and q=1 applicability" begin
  entry = Dict{String, Any}(
    "criterion_id" => "spectrum.ratio_finite_size_screen",
    "criterion_version" => "2", "criterion_type" => "NUMERICAL_QUALITY",
    "suite_id" => "spectrum_per_size_v2", "observable_id" => "spectrum_per_size",
    "applicability_rule_id" => "multiplet_dimension_gt_one",
  )
  policy = Dict{String, Any}(
    "resolution_status" => "RESOLVED", "selected_origin" => "GENERIC_POLICY",
    "selected_policy_id" => "ratio", "selected_policy_version" => "1",
    "resolved_threshold" => 0.1, "comparison_operator" => "LE",
    "units" => "dimensionless", "source_path" => "policy.toml",
  )
  q1 = evaluate_criterion(
    entry; raw_value = 0.0, policy_resolution_receipt = policy,
    context = Dict("ground_group_dimension" => 1),
  )
  @test q1["status"] == "NOT_APPLICABLE"
  @test q1["execution_state"] == "NOT_EXECUTED"

  q3 = evaluate_criterion(
    entry; raw_value = 0.05, derived_value = 0.06,
    policy_resolution_receipt = policy,
    context = Dict("ground_group_dimension" => 3),
  )
  @test q3["status"] == "PASS"
  @test q3["comparison"]["result"] === true

  invalid = deepcopy(q3)
  invalid["reason_code"] = "APPLICABLE_CALCULATION_NOT_EXECUTED"
  @test_throws ErrorException validate_v2_criterion!(invalid)
end

@testset "bounded deterministic rendering" begin
  criterion = Dict{String, Any}(
    "criterion_id" => "test.large", "scope" => "L24", "status" => "REPORTED",
    "reason_code" => "APPLICABLE_RAW_VALUE_AVAILABLE",
    "raw_result" => Dict("value" => collect(1:40)),
    "derived_result" => nothing, "threshold" => nothing,
    "source_artifacts" => Any[],
  )
  diagnostic = Dict("suite_id" => "test", "criteria" => Any[criterion])
  report = Dict("report_id" => "report-test")
  claim = Dict("claim_id" => "claim.test", "status" => "NOT_EVALUATED")
  first_render = render_bounded_markdown(report, Any[diagnostic], Any[claim])
  second_render = render_bounded_markdown(report, Any[diagnostic], Any[claim])
  @test first_render.markdown == second_render.markdown
  @test occursin(
    "No separate file was written; the complete value remains in the JSON report.",
    first_render.markdown,
  )
  @test !occursin("payload-required", first_render.markdown)
  @test first_render.rendering_usage["externalized_value_count"] == 1
end
