# Included by numerical_summary_cli.jl: complete on-disk scientific inputs, with
# no benchmark access and no replacement for the validator or reporting entry points.

function prepare_identity_test_repository(root)
  target = joinpath(root, "lattice_numerics", "library", "common", "artifacts")
  mkpath(target)
  source = joinpath(REPOSITORY_ROOT, "lattice_numerics", "library", "common", "artifacts")
  cp(joinpath(source, "artifact-types.toml"), joinpath(target, "artifact-types.toml"))
  cp(joinpath(source, "schemas"), joinpath(target, "schemas"))
  environment_source = joinpath(REPOSITORY_ROOT, "lattice_numerics", "environments", "runtime")
  environment_target = joinpath(root, "lattice_numerics", "environments", "runtime")
  mkpath(environment_target)
  for name in ("Project.toml", "README.md")
    cp(joinpath(environment_source, name), joinpath(environment_target, name))
  end
end

function complete_summary_chain(root; legacy_snapshot = false, execution_driver = nothing)
  model_id = "test-model-anonymous"
  run_id = "run.anonymous"
  run_root = "lattice_numerics/work/$(model_id)/ed/$(run_id)"
  output_root = "$(run_root)/outputs/scientific"
  contract_root = "lattice_" * "contract"
  contracts = Dict(
    "$(contract_root)/lattices/anonymous/lattice.md" =>
      "# Lattice\nA periodic square array of cells with sites a and b; only intracell terms.\n",
    "$(contract_root)/lattices/anonymous/symmetries.md" =>
      "# Symmetries\nNo nontrivial symmetry reduction is requested.\n",
    "$(contract_root)/local_hilbert_spaces/anonymous/local.md" =>
      "# Local space\nEach site has occupation n = 0 or 1.\n",
  )
  model_source = SummaryReceiptValidatorHarness.ModelSource
  headings = model_source.ModelContractValidation.REQUIRED_MODEL_HEADINGS
  document = "# Anonymous two-site Hamiltonian\n\n" * join(headings, "\n\n") *
    "\n\nH = sum_cells(0.125 n_a + 2.125 n_b + 0.75 n_a n_b).\n" *
    "The basis is (0,0), (1,0), (0,1), (1,1); all occupations are retained.\n" *
    "```toml\nlocal_dimensions = [2, 2]\nonsite_coefficients = [0.125, 2.125]\n" *
    "interaction_coefficient = 0.75\nclustering_window = 0.25\nminimum_lattice_size = [1, 1]\n```\n" *
    join(["- `$(path)`" for path in sort!(collect(keys(contracts)))], "\n") * "\n"
  for (relative, contents) in contracts
    target = joinpath(root, split(relative, '/')...)
    mkpath(dirname(target))
    write(target, contents)
  end
  source_path = joinpath(root, "anonymous-model.md")
  write(source_path, document)
  source = model_source.resolve_model_source(root; kind = "external", external_path = source_path)
  snapshot_data = model_source.snapshot_model_source(root, source, "$(run_root)/inputs/model/model.md")
  snapshot_data["model_id"] = model_id
  snapshot_data["validation_status"] = "PASS"
  model_identity = snapshot_data["bundle_sha256"]
  if legacy_snapshot
    delete!(snapshot_data, "bundle_sha256")
    delete!(snapshot_data, "snapshot_files")
    model_identity = snapshot_data["normalized_sha256"]
  end
  bindings = Dict{String, Any}()
  implementation_id = "anonymous-full-diagonalization"
  implementation_hash = bytes2hex(sha256(read(@__FILE__)))
  environment_id = "diagnostics"
  environment_declaration_path = "lattice_numerics/environments/diagnostics/Project.toml"
  method_family = "full diagonalization"
  function save(kind, id, data; parents = Any[], status = "COMPLETED")
    artifact = fixture_artifact(kind, id, data; parents = parents, status = status)
    artifact["run_id"] = run_id
    artifact["model_snapshot_sha256"] = model_identity
    artifact["implementation"]["implementation_id"] = implementation_id
    artifact["implementation"]["source_sha256"] = implementation_hash
    artifact["environment"]["environment_id"] = environment_id
    artifact["environment"]["declaration_path"] = environment_declaration_path
    artifact["numerical_controls"] = Any[Dict(
      "name" => "method_family", "value" => method_family,
      "semantic_role" => "lossless_transform", "source" => implementation_id,
    )]
    binding = write_parent(root, "$(output_root)/$(id).json", artifact)
    bindings[id] = binding
    return binding
  end
  reference(binding) = Dict{String, Any}(
    "artifact_type" => binding["artifact"]["artifact_type"],
    "artifact_id" => binding["artifact"]["artifact_id"],
    "path" => binding["path"], "sha256" => binding["sha256"],
  )
  snapshot = save("model-snapshot-v1", "model.anonymous", snapshot_data)

  # Obtain both energies and residuals from the Hamiltonian. The execution
  # driver can supply a selected target calculation from a separate process.
  execution = execution_driver === nothing ? nothing : execution_driver(;
    repository_root = root, run_root, snapshot, model_identity,
  )
  lattice_size = (1, 1)
  if execution === nothing
    # The original identity regression retains its four-state calculation.
    occupations = [(0, 0), (1, 0), (0, 1), (1, 1)]
    hamiltonian = Matrix(Diagonal([
      0.125 * a + 2.125 * b + 0.75 * a * b for (a, b) in occupations
    ]))
    eigensystem = eigen(Symmetric(hamiltonian))
    energies = eigensystem.values
    residuals = [norm(hamiltonian * eigensystem.vectors[:, index] -
      energies[index] * eigensystem.vectors[:, index]) for index in eachindex(energies)]
  else
    energies, residuals = execution.energies, execution.residuals
    lattice_size = execution.lattice_size
    implementation_id, implementation_hash = execution.implementation_id, execution.implementation_hash
    environment_id, method_family = execution.environment_id, execution.method_family
    environment_declaration_path = execution.environment_declaration_path
  end
  clustering_window = execution === nothing ? 0.25 : execution.clustering_window
  q = count(energy -> energy - first(energies) <= clustering_window, energies)
  width = energies[q] - first(energies)
  gap = energies[q + 1] - energies[q]
  L1, L2 = lattice_size
  cell_count = L1 * L2
  entry = Dict{String, Any}(
    "size_id" => "size.anonymous", "model_parameters" => Dict("intracell_interaction" => 0.75),
    "L1" => L1, "L2" => L2, "N_cells" => cell_count, "N_sites" => 2cell_count,
    "conserved_charge" => Dict("label" => "particle_number", "value" => "all sectors"),
    "physical_area" => Float64(cell_count), "shortest_noncontractible_cycle" => Float64(min(L1, L2)),
    "second_noncontractible_cycle" => Float64(max(L1, L2)), "aspect_ratio" => L2 / L1,
    "shape_family_id" => "anonymous-square", "commensurability_class" => "onsite",
    "full_hilbert_dimension" => length(energies),
    "estimated_largest_sector_dimension" => length(energies),
    "estimated_vector_bytes" => execution === nothing ? 32 : execution.estimate.vector_bytes,
    "estimated_krylov_bytes" => execution === nothing ? 0 : execution.estimate.krylov_bytes,
    "estimated_state_storage_bytes" => execution === nothing ? 128 : execution.estimate.state_storage_bytes,
    "resource_profile_id" => "test", "probe_id" => "test",
    "role" => "spectrum", "run_id" => run_id,
    "implementation_source_sha256" => implementation_hash,
    "implementation_family_id" => implementation_id,
    "terminal_status" => "COMPLETED", "low_energy_spectrum_artifact_id" => "spectrum.anonymous",
    "ground_space_artifact_id" => "ground.anonymous",
    "symmetry_fingerprint_artifact_id" => "symmetry.anonymous",
  )
  campaign = save("ed-size-campaign-v1", "campaign.anonymous", Dict{String, Any}(
    "campaign_id" => "campaign.anonymous", "model_snapshot_sha256" => model_identity,
    "physical_parameter_set_sha256" => bytes2hex(sha256("0.125,2.125,0.75")),
    "boundary_topology" => "torus",
    "size_metric_definition" => Dict{String, Any}(
      "primary_metric" => "shortest_noncontractible_cycle", "fallback_metric" => "sqrt_N_cells",
      "selected_metric" => "shortest_noncontractible_cycle", "physical_metric_available" => true,
      "units" => "lattice-spacing",
    ),
    "shape_family_policy" => "Compare equal aspect ratios separately.",
    "commensurability_policy" => "The onsite Hamiltonian is legal on each selected periodic array.",
    "implementation_source_sha256" => implementation_hash,
    "implementation_family_id" => implementation_id, "environment_id" => environment_id,
    "spectrum_size_set" => ["size.anonymous"], "modular_size_set" => String[],
    "entries" => Any[entry],
  ); parents = Any[reference(snapshot)])
  spectrum = save("low-energy-spectrum-v1", "spectrum.anonymous", Dict{String, Any}(
    "energies" => energies, "residuals" => residuals,
    "state_mappings" => Any[Dict("sorted_index" => i - 1, "discovery_index" => i - 1)
      for i in eachindex(energies)],
    "coverage_status" => "COMPLETE_FINITE_SPACE",
    "next_state_evidence" => "Full diagonalization retains every state, including the next excitation.",
  ); parents = Any[reference(campaign)])
  ground = save("ground-space-v1", "ground.anonymous", Dict{String, Any}(
    "outcome" => "PASS", "dimension" => q, "member_indices" => collect(0:(q - 1)),
    "energy_spread" => width, "separation_to_next" => gap,
    "clustering_criterion" => "Retain energies within $(clustering_window) of the finite-system minimum.",
  ); parents = Any[reference(spectrum)])
  symmetry = save("symmetry-fingerprint-v1", "symmetry.anonymous", Dict{String, Any}(
    "reciprocal_basis_convention" => "No momentum sector decomposition is used.",
    "verified_generators" => Any[],
    "state_fingerprints" => Any[Dict{String, Any}(
      "sorted_state_index" => i - 1, "energy" => energies[i], "generator_eigenvalues" => Any[],
      "raw_integer_labels" => Dict{String, Any}(), "physical_momentum_components" => Any[],
      "other_conserved_quantum_numbers" => Dict{String, Any}(), "multiplicity" => 1,
      "uncertainty" => Dict("energy_absolute" => residuals[i], "eigenvalue_absolute" => 0.0),
    ) for i in eachindex(energies)],
  ); parents = Any[reference(spectrum)])
  series = save("ground-space-series-v1", "series.anonymous", Dict{String, Any}(
    "size_points" => Any[Dict{String, Any}(
      "size_id" => "size.anonymous", "low_energy_spectrum_artifact_id" => "spectrum.anonymous",
      "ground_space_artifact_id" => "ground.anonymous", "symmetry_fingerprint_artifact_id" => "symmetry.anonymous",
      "L1" => L1, "L2" => L2, "N_sites" => 2cell_count, "size_metric_value" => Float64(min(L1, L2)),
      "shape_family_id" => "anonymous-square", "commensurability_class" => "onsite",
    )],
    "candidate_dimensions" => [q], "selected_dimension" => q,
    "dimension_consistency" => "EXACT_ACROSS_SIZES",
    "commensurability_analysis" => Dict{String, Any}(
      "status" => "NOT_APPLICABLE", "tested_variables" => String[], "selected_period" => nothing,
      "supporting_size_ids" => String[], "competing_periods" => Int[],
      "derivation" => "One finite size does not establish a scaling trend.",
    ),
    "sector_correspondence" => Any[],
    "per_size_metrics" => Any[Dict{String, Any}(
      "size_id" => "size.anonymous", "candidate_dimension" => q, "spectrum_state_count" => length(energies),
      "multiplet_width" => width, "edge_excitation_gap" => gap, "ground_to_excited_gap" => width + gap,
      "multiplet_width_upper" => width, "edge_excitation_gap_lower" => gap,
      "width_to_gap_ratio" => width / gap, "width_to_gap_ratio_upper" => width / gap,
      "excluded_state_evidence" => true, "sector_coverage_status" => "COMPLETE_FINITE_SPACE",
    )],
    "finite_size_scaling_artifact_id" => nothing, "outcome" => "STABLE", "evidence_grade" => "INCONCLUSIVE",
  ); parents = Any[reference(campaign), reference(spectrum), reference(ground), reference(symmetry)])

  # The covering validation is written only after the complete file chain has
  # passed the same entry-point function used by the command-line validator.
  for binding in (snapshot, campaign, spectrum, ground, symmetry, series)
    SummaryReceiptValidatorHarness.run_validator(binding["path"]; repository_root = root)
  end
  validation = save("validation-report-v1", "validation.anonymous", Dict{String, Any}(
    "outcome" => "PASS", "checks" => Any[Dict("check_id" => "scientific-files", "status" => "PASS")],
    "cross_file_checks_passed" => true,
  ); parents = Any[reference(series)], status = "PASS")
  SummaryReceiptValidatorHarness.run_validator(validation["path"]; repository_root = root)
  request = Dict{String, Any}(
    "summary_metadata" => Dict{String, Any}(
      "summary_id" => "summary.anonymous", "model_id" => model_id, "model_snapshot_sha256" => model_identity,
      "run_or_campaign_ids" => [run_id], "system_sizes" => ["size.anonymous"],
    ),
    "envelope" => Dict{String, Any}(
      "artifact_id" => "summary.anonymous", "run_id" => run_id, "method" => "ed",
      "numerical_controls" => Any[Dict(
        "name" => "method_family", "value" => method_family,
        "semantic_role" => "lossless_transform", "source" => implementation_id,
      )],
    ),
    "ground_space_series" => series, "evidence_validation" => validation,
  )
  return (; bindings, request, run_root, model_identity, q, width, gap, execution)
end

@testset "real model snapshot to summary preserves independent identity and file hashes" begin
  mktempdir() do root
    prepare_identity_test_repository(root)
    chain = complete_summary_chain(root)
    snapshot = chain.bindings["model.anonymous"]
    campaign = chain.bindings["campaign.anonymous"]
    @test chain.model_identity != snapshot["sha256"]
    @test only(campaign["artifact"]["parent_artifacts"])["sha256"] == snapshot["sha256"]
    @test campaign["artifact"]["data"]["model_snapshot_sha256"] == chain.model_identity

    summary_relative = "$(chain.run_root)/outputs/summary/numerical_validation_summary.json"
    markdown_relative = "$(chain.run_root)/outputs/summary/numerical_validation_summary.md"
    summary_path = joinpath(root, split(summary_relative, '/')...)
    markdown_path = joinpath(root, split(markdown_relative, '/')...)
    request_path = joinpath(root, "assemble-request.json")
    write_json_fixture(request_path, chain.request)
    run_test_cli(SUMMARY_ASSEMBLER_CLI, [request_path, summary_path])
    first_summary = read(summary_path)
    run_test_cli(SUMMARY_ASSEMBLER_CLI, [request_path, summary_path])
    @test first_summary == read(summary_path)
    SummaryReceiptValidatorHarness.run_validator(summary_path; repository_root = root)
    summary = JSON3.read(String(copy(first_summary)), Dict{String, Any})
    record = only(summary["data"]["ground_state_degeneracy"]["per_size"])
    @test record["degeneracy"] == chain.q == 2
    @test record["splitting_to_gap_ratio"] == chain.width / chain.gap == 0.0625
    @test all(row["s"]["status"] == "INSUFFICIENT_DATA" for row in summary["data"]["modular_data"]["per_size"])
    renderer_request = Dict{String, Any}(
      "summary" => summary, "source_summary_file" => summary_path,
      "source_summary_path" => summary_relative, "source_summary_sha256" => bytes2hex(sha256(first_summary)),
      "output_markdown_path" => markdown_relative,
    )
    render_path = joinpath(root, "render-request.json")
    write_json_fixture(render_path, renderer_request)
    run_test_cli(SUMMARY_RENDERER_CLI, [render_path, markdown_path])
    first_markdown = read(markdown_path, String)
    run_test_cli(SUMMARY_RENDERER_CLI, [render_path, markdown_path])
    @test first_markdown == read(markdown_path, String)
    @test occursin("q", first_markdown)
    @test occursin("δ/Δ", first_markdown)
    @test occursin("0.0625", first_markdown)
    @test occursin("| 1 × 1 | 2 | 0.0625", first_markdown)
    @test occursin("ground-state count is stable", first_markdown)
    @test occursin("Full diagonalization", first_markdown)
    @test !occursin("specific algorithm was not recorded", first_markdown)

    parent_path = joinpath(root, split(snapshot["path"], '/')...)
    original_bytes = read(parent_path)
    write(parent_path, vcat(original_bytes, UInt8[0x20]))
    failure = try
      SummaryReceiptValidatorHarness.run_validator(campaign["path"]; repository_root = root)
      nothing
    catch exception
      exception
    end
    @test failure isa ErrorException
    @test occursin("Parent artifact hash mismatch", sprint(showerror, failure))
    write(parent_path, original_bytes)

    wrong_model = deepcopy(campaign["artifact"])
    wrong_model["model_snapshot_sha256"] = repeat("c", 64)
    wrong_model["data"]["model_snapshot_sha256"] = repeat("c", 64)
    write_json_fixture(joinpath(root, split(campaign["path"], '/')...), wrong_model)
    failure = try
      SummaryReceiptValidatorHarness.run_validator(campaign["path"]; repository_root = root)
      nothing
    catch exception
      exception
    end
    @test failure isa ErrorException
    @test occursin("Parent model snapshot identity mismatch", sprint(showerror, failure))
  end

  mktempdir() do root
    prepare_identity_test_repository(root)
    legacy = complete_summary_chain(root; legacy_snapshot = true)
    snapshot = legacy.bindings["model.anonymous"]
    @test !haskey(snapshot["artifact"]["data"], "bundle_sha256")
    @test legacy.model_identity == snapshot["artifact"]["data"]["normalized_sha256"]
    @test legacy.model_identity != snapshot["sha256"]
  end
end
