using Test
using TOML
using LinearAlgebra

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
const FIXTURE_ROOT = normpath(joinpath(@__DIR__, "..", "fixtures"))

include(joinpath(HARNESS_ROOT, "src", "campaign", "SpectrumMetrics.jl"))
include(joinpath(HARNESS_ROOT, "src", "campaign", "SizeRoles.jl"))
include(joinpath(HARNESS_ROOT, "src", "diagnostics", "SourceResolver.jl"))
include(joinpath(HARNESS_ROOT, "src", "topology", "MESBranchEnumeration.jl"))
include(joinpath(HARNESS_ROOT, "src", "topology", "ModularAlignment.jl"))
include(joinpath(HARNESS_ROOT, "src", "topology", "ModularQuality.jl"))
include(joinpath(HARNESS_ROOT, "src", "validation", "BenchmarkEligibility.jl"))

const FIXTURE_IDS = [
    "honeycomb_fermion_nu_third_regression_v1",
    "checkerboard_boson_nu_quarter_regression_v1",
    "honeycomb_boson_nu_half_legacy_regression_v1",
]

fixture_path(fixture_id) = joinpath(FIXTURE_ROOT, fixture_id, "fixture.toml")
load_fixture(fixture_id) = TOML.parsefile(fixture_path(fixture_id))

function complex_matrix(table, real_key, imag_key)
    real_rows = table[real_key]
    imag_rows = table[imag_key]
    length(real_rows) == length(imag_rows) || throw(DimensionMismatch("real and imaginary row counts differ"))
    isempty(real_rows) && return Matrix{ComplexF64}(undef, 0, 0)
    column_count = length(first(real_rows))
    all(length(row) == column_count for row in real_rows) ||
        throw(DimensionMismatch("real matrix is ragged"))
    all(length(row) == column_count for row in imag_rows) ||
        throw(DimensionMismatch("imaginary matrix is ragged"))
    return [ComplexF64(real_rows[row][column], imag_rows[row][column])
            for row in eachindex(real_rows), column in 1:column_count]
end

function representative_candidates(cut)
    matrix = complex_matrix(cut, "coefficient_matrix_real", "coefficient_matrix_imag")
    cut_id = cut["cut_id"]
    entropies = cut["entropies"]
    size(matrix, 2) == length(entropies) || throw(DimensionMismatch("MES entropy count differs from basis width"))
    return [MESBranchEnumeration.MESCandidate(
        "$(cut_id)-candidate-$(lpad(string(column), 2, '0'))",
        "$(cut_id)-cluster-$(lpad(string(column), 2, '0'))",
        cut_id,
        entropies[column],
        matrix[:, column],
    ) for column in axes(matrix, 2)]
end

function replay_representative_mes(fixture)
    mes = fixture["mes"]
    q = fixture["modular"]["dimension"]
    cut_i_candidates = representative_candidates(mes["cut_i"])
    cut_ii_candidates = representative_candidates(mes["cut_ii"])
    cut_i = MESBranchEnumeration.enumerate_mes_bases(
        cut_i_candidates; ground_dimension = q, allow_unverified_legacy = true,
    )
    cut_ii = MESBranchEnumeration.enumerate_mes_bases(
        cut_ii_candidates; ground_dimension = q, allow_unverified_legacy = true,
    )
    reversed_cut_i = MESBranchEnumeration.enumerate_mes_bases(
        reverse(cut_i_candidates); ground_dimension = q, allow_unverified_legacy = true,
    )
    reversed_cut_ii = MESBranchEnumeration.enumerate_mes_bases(
        reverse(cut_ii_candidates); ground_dimension = q, allow_unverified_legacy = true,
    )
    paired = MESBranchEnumeration.pair_cross_cut_branches(
        cut_ii.branches, cut_i.branches; allow_unverified_legacy = true,
    )
    return (; cut_i, cut_ii, reversed_cut_i, reversed_cut_ii, paired)
end

function scientific_checks(fixture)
    return [BenchmarkEligibility.ScientificCheck(
        check["check_id"],
        Symbol(check["role"]),
        check["artifact_id"],
        Symbol(check["status"]);
        detail = get(check, "detail", ""),
    ) for check in fixture["benchmark"]["role_checks"]]
end

function spectrum_source_artifacts(fixture)
    source_records = [source for source in fixture["provenance"]["sources"]
                      if occursin("spectrum", source["role"])]
    artifacts = Dict{String,Any}[]
    for spectrum in fixture["spectra"]
        matches = [source for source in source_records
                   if get(source, "scope", "") == spectrum["size_id"]]
        source = if length(matches) == 1
            only(matches)
        elseif length(fixture["spectra"]) == 1 && length(source_records) == 1
            only(source_records)
        else
            error("fixture spectrum provenance does not resolve uniquely")
        end
        push!(artifacts, Dict{String,Any}(
            "artifact_type" => "low-energy-spectrum-v1",
            "artifact_id" => "fixture-spectrum-$(spectrum["size_id"])",
            "path" => source["basename"],
            "sha256" => source["sha256"],
            "data" => Dict{String,Any}(
                "size_id" => spectrum["size_id"],
                "q" => spectrum["q"],
            ),
        ))
    end
    return artifacts
end

function replay_spectrum_source_resolution(fixture; reverse_inputs = false)
    artifacts = spectrum_source_artifacts(fixture)
    reverse_inputs && reverse!(artifacts)
    return [SourceResolver.resolve_typed_source(
        "SpectrumPerSizeSourceAdapter",
        artifacts;
        selector = Dict("size_id" => spectrum["size_id"]),
        operand_pointer = "/data/q",
        required_artifact_type = "low-energy-spectrum-v1",
        criterion_id = "fixture.spectrum.q",
        selector_scope = spectrum["size_id"],
    ) for spectrum in fixture["spectra"]]
end

@testset "identity-free compact fixture provenance" begin
    sha256_pattern = r"^[0-9a-f]{64}$"
    loaded = [load_fixture(fixture_id) for fixture_id in FIXTURE_IDS]
    loaded_reversed = [load_fixture(fixture_id) for fixture_id in reverse(FIXTURE_IDS)]
    @test [fixture["fixture_id"] for fixture in loaded] == FIXTURE_IDS
    @test reverse([fixture["fixture_id"] for fixture in loaded_reversed]) == FIXTURE_IDS

    for (fixture_id, fixture) in zip(FIXTURE_IDS, loaded)
        @test fixture["schema_version"] == "scientific-regression-fixture-v1"
        @test fixture["fixture_id"] == fixture_id
        provenance = fixture["provenance"]
        @test provenance["identity_free"]
        @test basename(provenance["source_package_basename"]) == provenance["source_package_basename"]
        @test occursin(sha256_pattern, provenance["source_package_sha256"])
        fixture_text = read(fixture_path(fixture_id), String)
        @test !occursin(join(("/", "Users", "/")), fixture_text)
        @test !occursin(join(("\\", "Users", "\\")), fixture_text)
        for source in provenance["sources"]
            @test basename(source["basename"]) == source["basename"]
            @test !isabspath(source["basename"])
            @test occursin(sha256_pattern, source["sha256"])
        end
    end
end


@testset "typed spectrum source resolution is deterministic" begin
    for fixture_id in FIXTURE_IDS
        fixture = load_fixture(fixture_id)
        forward = replay_spectrum_source_resolution(fixture)
        reversed = replay_spectrum_source_resolution(fixture; reverse_inputs = true)
        @test [result.value for result in forward] == [spectrum["q"] for spectrum in fixture["spectra"]]
        @test [result.value for result in reversed] == [result.value for result in forward]
        @test [result.receipt for result in reversed] == [result.receipt for result in forward]
        @test all(result.receipt["resolution_status"] == "RESOLVED" for result in forward)
        @test all(length(result.receipt["selected_sources"]) == 1 for result in forward)
    end
end

@testset "spectrum q=1, uncertainty, and residual scientific roles" begin
    fixture_results = Dict{String,Any}()
    for fixture_id in FIXTURE_IDS
        fixture = load_fixture(fixture_id)
        results = Dict{String,Any}()
        for spectrum in fixture["spectra"]
            result = SpectrumMetrics.analyze_spectrum(
                spectrum["energies"],
                spectrum["residuals"];
                q = spectrum["q"],
                global_guard_passed = spectrum["global_guard_passed"],
                requested_state_count = spectrum["requested_state_count"],
                converged_state_count = spectrum["converged_state_count"],
            )
            results[spectrum["size_id"]] = result
            @test result.q == spectrum["q"]
            @test result.ratio_criterion.applicable == spectrum["expected_ratio_applicable"]
            @test result.coverage.first_excluded_present == spectrum["expected_first_excluded_present"]
            @test result.coverage.global_guard_passed == spectrum["global_guard_passed"]
            @test result.residuals.by_role.ground_group ≈ spectrum["expected_ground_residual_maximum"]
            @test result.residuals.by_role.first_excluded ≈ spectrum["expected_first_excluded_residual"]
            @test result.residuals.by_role.auxiliary_tail ≈ spectrum["expected_tail_residual_maximum"]
            @test result.bounds.gap !== nothing
            @test result.bounds.gap_lower !== nothing
            @test result.bounds.gap_lower <= result.bounds.gap
        end
        fixture_results[fixture_id] = results
    end

    q1 = fixture_results[FIXTURE_IDS[1]]["2x3"]
    @test q1.q == 1
    @test q1.bounds.ratio === nothing
    @test q1.bounds.ratio_upper === nothing
    @test q1.ratio_criterion.status == :not_applicable
    @test q1.ratio_criterion.reason == :unique_ground_state
    @test q1.coverage.first_excluded_present
    @test !q1.coverage.complete
    @test q1.unique_ground_state_isolation.status == :fail
    @test q1.bounds.gap_lower > 0

    q3 = fixture_results[FIXTURE_IDS[1]]["2x6"]
    @test q3.q == 3
    @test q3.ratio_criterion.status == :measured
    @test q3.bounds.ratio > 0
    @test q3.bounds.ratio_upper >= q3.bounds.ratio
    @test !q3.coverage.complete

    checkerboard = fixture_results[FIXTURE_IDS[2]]["4x5"]
    @test checkerboard.residuals.by_role.ground_group < 1e-8
    @test checkerboard.residuals.by_role.first_excluded > 1e-4
    @test checkerboard.residuals.by_role.auxiliary_tail > checkerboard.residuals.by_role.first_excluded

    legacy = fixture_results[FIXTURE_IDS[3]]["4x4"]
    @test legacy.q == 2
    @test legacy.coverage.complete
    @test legacy.ratio_criterion.status == :measured
end

@testset "dimension evidence, nonmonotonic ratios, and size roles" begin
    honeycomb = load_fixture(FIXTURE_IDS[1])
    completed_honeycomb = [point for point in honeycomb["size_series"] if point["completed_validation_ready"]]
    @test sort(unique(point["q"] for point in completed_honeycomb)) == [1, 3]
    unavailable = only(point for point in honeycomb["size_series"] if !point["completed_validation_ready"])
    @test unavailable["size_id"] == "4x6"
    @test unavailable["terminal_status"] == "RESOURCE_UNAVAILABLE"

    checkerboard = load_fixture(FIXTURE_IDS[2])
    @test unique(point["q"] for point in checkerboard["size_series"]) == [4]
    ratios = [point["ratio"] for point in checkerboard["size_series"]]
    @test !all(diff(ratios) .>= 0)
    @test !all(diff(ratios) .<= 0)
    @test checkerboard["size_series_policy"]["ratio_sequence_is_nonmonotonic"]
    @test !checkerboard["size_series_policy"]["monotonic_ratio_fit_supported"]

    candidates = SizeRoles.SizeCandidate[]
    for point in checkerboard["size_series"]
        lattice_size = Tuple(parse.(Int, split(point["size_id"], "x")))
        capabilities = point["default_local_role"] ?
            [:spectrum, :many_body_local_projection] : [:spectrum]
        push!(candidates, SizeRoles.SizeCandidate(
            point["size_id"], lattice_size;
            particles = point["particle_count"],
            shape_family = "checkerboard",
            capabilities = capabilities,
            cost = prod(lattice_size),
            model_is_interacting = true,
            ground_group_vectors_validated = point["default_local_role"],
            ground_group_dimension = point["q"],
            ground_group_residual = point["default_local_role"] ? 0.0 : nothing,
        ))
    end
    requirement = SizeRoles.RoleRequirement(
        :competing_order;
        minimum_count = 1,
        maximum_count = length(candidates),
        required_capabilities = [:many_body_local_projection],
        maximum_ground_group_residual = 1e-8,
    )
    assignment = SizeRoles.assign_size_roles(candidates, [requirement])
    reversed_assignment = SizeRoles.assign_size_roles(reverse(candidates), [requirement])
    selected_ids = only(assignment.assignments).selected_ids
    @test selected_ids == only(reversed_assignment.assignments).selected_ids
    @test "2x2" ∉ selected_ids
    @test sort(selected_ids) == sort([
        point["size_id"] for point in checkerboard["size_series"] if point["default_local_role"]
    ])
end

@testset "summarized MES evidence and representative blind branch replay" begin
    expected_restart_counts = Dict(
        FIXTURE_IDS[1] => 6597,
        FIXTURE_IDS[2] => 18073,
        FIXTURE_IDS[3] => 33,
    )
    expected_pair_counts = Dict(
        FIXTURE_IDS[1] => 6,
        FIXTURE_IDS[2] => 4,
        FIXTURE_IDS[3] => 1,
    )
    for fixture_id in FIXTURE_IDS
        fixture = load_fixture(fixture_id)
        mes = fixture["mes"]
        @test mes["restart_count"] == expected_restart_counts[fixture_id]
        @test mes["cut_i_observed_branch_count"] * mes["cut_ii_observed_branch_count"] ==
              mes["blind_cross_cut_pair_count"] == expected_pair_counts[fixture_id]
        if haskey(mes, "restart_payload_basename")
            @test basename(mes["restart_payload_basename"]) == mes["restart_payload_basename"]
            @test occursin(r"^[0-9a-f]{64}$", mes["restart_payload_sha256"])
        end

        replay = replay_representative_mes(fixture)
        @test replay.cut_i.complete_branch_count == 1
        @test replay.cut_ii.complete_branch_count == 1
        @test !only(replay.cut_i.branches).scientifically_verified
        @test only(replay.cut_i.branches).legacy_evidence_used
        @test !only(replay.cut_ii.branches).scientifically_verified
        @test only(replay.cut_ii.branches).legacy_evidence_used
        @test only(replay.cut_i.branches).candidate_ids ==
              only(replay.reversed_cut_i.branches).candidate_ids
        @test only(replay.cut_ii.branches).candidate_ids ==
              only(replay.reversed_cut_ii.branches).candidate_ids
        @test only(replay.cut_i.branches).basis ≈ only(replay.reversed_cut_i.branches).basis
        @test only(replay.cut_ii.branches).basis ≈ only(replay.reversed_cut_ii.branches).basis
        @test length(replay.paired.pairs) == 1
        @test length(replay.paired.valid_pairs) == 1
        @test length(replay.paired.raw_modular_children) == 1
        @test only(replay.paired.pairs).blind_valid
        @test !only(replay.paired.raw_modular_children).scientifically_verified
        @test only(replay.paired.raw_modular_children).legacy_evidence_used
        raw = complex_matrix(fixture["modular"], "raw_matrix_real", "raw_matrix_imag")
        @test only(replay.paired.raw_modular_children).raw_overlap ≈ raw atol = 2e-11 rtol = 2e-11
    end
end

@testset "raw Modular retention, blind alignment, and reversal" begin
    for fixture_id in FIXTURE_IDS
        fixture = load_fixture(fixture_id)
        modular = fixture["modular"]
        raw = complex_matrix(modular, "raw_matrix_real", "raw_matrix_imag")
        raw_before = copy(raw)
        labels = modular["candidate_labels"]
        alignments = [ModularAlignment.blind_modular_alignment(
            raw;
            row_labels = labels,
            column_labels = labels,
            vacuum_row_label = label,
            vacuum_column_label = label,
        ) for label in labels]
        @test length(alignments) == modular["dimension"]
        @test raw == raw_before
        @test all(alignment.raw == raw for alignment in alignments)
        @test all(!alignment.blind_receipt.target_used for alignment in alignments)
        @test all(alignment.postseal_benchmark_aligned === nothing for alignment in alignments)
        @test all(ModularAlignment.replay_blind_alignment(raw, alignment.blind_receipt) ≈
                  alignment.blind_aligned for alignment in alignments)

        forward = first(alignments)
        reversed_indices = reverse(collect(eachindex(labels)))
        reversed_alignment = ModularAlignment.blind_modular_alignment(
            raw[reversed_indices, reversed_indices];
            row_labels = labels[reversed_indices],
            column_labels = labels[reversed_indices],
            vacuum_row_label = first(labels),
            vacuum_column_label = first(labels),
        )
        @test reversed_alignment.blind_aligned ≈ forward.blind_aligned
        quality = ModularQuality.evaluate_modular_quality(
            raw,
            forward.blind_aligned;
            lowdin_matrix = forward.lowdin,
            polar_matrix = forward.polar,
            unitarity_tolerance = 1e-5,
            symmetry_tolerance = 1e-5,
        )
        @test quality.raw_metrics.singular_values ≈ modular["source_singular_values"] atol = 2e-11 rtol = 2e-11
        @test isfinite(quality.raw_metrics.unitarity_residual)
        @test modular["raw_matrix_retained"]
        @test !modular["target_input_present"]
    end

    honeycomb = load_fixture(FIXTURE_IDS[1])
    raw = complex_matrix(honeycomb["modular"], "raw_matrix_real", "raw_matrix_imag")
    benchmark = honeycomb["benchmark"]
    magnitude_error = maximum(abs.(abs.(raw) .- benchmark["published_uniform_magnitude"]))
    @test magnitude_error > benchmark["published_max_abs_error_threshold"]
    @test benchmark["published_reference_mismatch_visible"]
    @test !benchmark["descriptive_mismatch_is_official_result"]
    @test !benchmark["official_comparison_executed"]
    @test benchmark["official_reason_code"] == "REFERENCE_SIZE_RESOURCE_UNAVAILABLE"

    legacy = load_fixture(FIXTURE_IDS[3])
    @test legacy["modular"]["reference_grade_status"] == "PASS"
    @test legacy["modular"]["finite_size_grade_status"] == "OUTPUT_INVALID"
    @test legacy["modular"]["vacuum_status"] == "AMBIGUOUS"
    @test legacy["modular"]["modular_t_candidate_count"] == 2
end

@testset "benchmark eligibility and firewall separation" begin
    for fixture_id in FIXTURE_IDS[1:2]
        fixture = load_fixture(fixture_id)
        benchmark = fixture["benchmark"]
        checks = scientific_checks(fixture)
        receipt = BenchmarkEligibility.benchmark_eligibility(
            "$(fixture_id)-spectrum-benchmark",
            BenchmarkEligibility.profile_requirements(:BENCHMARK_SPECTRUM),
            checks,
        )
        reversed_receipt = BenchmarkEligibility.benchmark_eligibility(
            "$(fixture_id)-spectrum-benchmark",
            BenchmarkEligibility.profile_requirements(:BENCHMARK_SPECTRUM),
            reverse(checks),
        )
        @test receipt == reversed_receipt
        @test receipt.eligibility_status == Symbol(benchmark["eligibility_expected"])
        @test !isempty(receipt.blocking_checks)
        @test benchmark["raw_artifact_sealed"]
        @test benchmark["oracle_opened_after_seal"]
        @test benchmark["allowed_equivalence_only"]
        @test !benchmark["target_correction_applied"]
        @test !benchmark["official_comparison_executed"]
    end

    honeycomb = load_fixture(FIXTURE_IDS[1])
    finite_scope = only(scope for scope in honeycomb["claim_scopes"]
                        if scope["claim_id"] == "evidence.finite_size_spectrum")
    @test finite_scope["scope"] == "2x6"
    @test !finite_scope["reference_failure_propagates"]
    @test finite_scope["status"] == "AVAILABLE_WITH_UNRESOLVED_GLOBAL_COVERAGE"

    checkerboard = load_fixture(FIXTURE_IDS[2])
    checker_receipt = BenchmarkEligibility.benchmark_eligibility(
        "checkerboard-spectrum-benchmark",
        BenchmarkEligibility.profile_requirements(:BENCHMARK_SPECTRUM),
        scientific_checks(checkerboard),
    )
    blocking_roles = Set(block.role for block in checker_receipt.blocking_checks)
    @test :ISOLATION_GAP in blocking_roles
    @test :SPECTRUM_TAIL in blocking_roles
    @test checkerboard["benchmark"]["official_reason_code"] == "REFERENCE_SIZE_OUTPUT_INVALID"

    legacy = load_fixture(FIXTURE_IDS[3])
    @test legacy["benchmark"]["historical_summary_outcome"] == "PASS"
    @test !legacy["benchmark"]["historical_summary_is_physical_claim"]
    @test !legacy["benchmark"]["new_role_receipt_available"]
    @test legacy["benchmark"]["eligibility_expected"] == "not_replayable_from_legacy_summary"
end

@testset "honest absent and summary-only evidence" begin
    honeycomb = load_fixture(FIXTURE_IDS[1])
    checkerboard = load_fixture(FIXTURE_IDS[2])
    for fixture in (honeycomb, checkerboard)
        @test fixture["local_indistinguishability"]["available"]
        @test fixture["local_indistinguishability"]["summary_only"]
        @test fixture["local_indistinguishability"]["outcome"] == "UNRESOLVED"
        twist = fixture["twist_flow"]
        @test twist["available"]
        @test twist["summary_only"]
        @test length(twist["minimum_singular_values"]) == length(twist["theta_parameters"]) - 1
        @test length(twist["maximum_principal_angles"]) == length(twist["theta_parameters"]) - 1
        @test twist["outcome"] == "UNRESOLVED"
    end

    legacy = load_fixture(FIXTURE_IDS[3])
    @test legacy["cross_size"]["observed_size_count"] == 1
    @test !legacy["cross_size"]["available"]
    @test !legacy["cross_size"]["positive_cross_size_claim_supported"]
    @test !legacy["local_indistinguishability"]["available"]
    @test !legacy["local_indistinguishability"]["positive_claim_supported"]
    @test !legacy["twist_flow"]["available"]
    @test !legacy["twist_flow"]["positive_claim_supported"]
    @test !legacy["tee"]["available"]
    @test !legacy["tee"]["positive_claim_supported"]
    @test legacy["schema_drift"]["present"]
    @test legacy["schema_drift"]["evidence_role"] == "REPRODUCIBILITY_ONLY"
    @test !legacy["schema_drift"]["physical_evidence"]
end
