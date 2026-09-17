#!/usr/bin/env julia

using Test
import JSON
import SHA
import Nemo

include(joinpath(@__DIR__, "src", "MatrixEquivalence.jl"))
using .MatrixEquivalence
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .ExactRuntimeProbe

const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")
const CLASSIFICATION_CERTIFICATE = joinpath(
    @__DIR__, "..", "fixtures",
    "a4_neargroup_classification_certificate.json")

@testset "ordinary factor boundary exposes native phases without changing factors" begin
    CF = MatrixEquivalence.CoefficientFields
    K,_ = Nemo.cyclotomic_field(5)
    P,t = Nemo.polynomial_ring(Nemo.QQ, "t")
    expected = CF.observed_field_factorization(K, t^2-2)
    prior = CF.Hecke.get_verbosity_level(:PolyFactor)
    mktempdir() do directory
        open(joinpath(directory, "stdout"), "w+") do output
            open(joinpath(directory, "stderr"), "w+") do diagnostics
                events = String[]
                observer = (phase,kind,id,ordinal,count,state;message=nothing) ->
                    push!(events, state)
                actual = redirect_stdout(output) do
                    redirect_stderr(diagnostics) do
                        CF.observed_field_factorization(K, t^2-2; progress=observer)
                    end
                end
                @test Dict(actual) == Dict(expected)
                @test events == ["STARTED", "RETURNED"]
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
                seekstart(output)
                @test isempty(read(output, String))
                seekstart(diagnostics)
                @test occursin("Trager", read(diagnostics, String))
                broken = CF.observed_field_factorization(K, t^2-2;
                    progress=(args...;kwargs...) -> error("observer unavailable"))
                @test Dict(broken) == Dict(expected)
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
                empty!(events)
                @test_throws Exception CF.observed_field_factorization(
                    K, zero(P); progress=observer)
                @test events == ["STARTED", "FAILED"]
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
            end
        end
    end
end

@testset "complete matrix-pair coefficient descriptor roundtrip" begin
    CF = MatrixEquivalence.CoefficientFields
    # Use the actual pair value-selection owner, including the joint F/R case.
    side = MatrixEquivalence._pair_side(FIXTURE,
        MatrixEquivalence.Verify._load_matrix_spec_envelope(FIXTURE))
    polynomial_ring,_ = Nemo.polynomial_ring(Nemo.QQ, "t")
    for braided in (false, true)
        values = MatrixEquivalence._pair_values(side, side, braided)
        home = CF.relative_coefficient_home(values)
        replay = CF.coefficient_home_from_descriptor(values, home.descriptor)
        @test home.route == CF.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
        @test replay.route == "embedded_primitive@v1"
        @test home.descriptor == replay.descriptor
        @test Set(keys(home.val2field)) == Set(keys(replay.val2field))
        for value in Set(values), field in (home, replay)
            coordinate = get(field.val2field, value, nothing)
            if coordinate === nothing
                @test Nemo.degree(Nemo.minpoly(polynomial_ring, value)) == 1
            else
                @test CF.embedded_value(field.field, field.embedding_root, coordinate) == value
            end
        end
    end
end

function artifact_reference(identity, schema, raw)
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" => identity,
        "artifact_schema" => schema,
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => bytes2hex(SHA.sha256(raw)))
end

function parent_pair(candidate_path, reference_path)
    subjects = [
        artifact_reference(
            "matrix-parent-a", "spec@v2", read(candidate_path)),
        artifact_reference(
            "matrix-parent-b", "spec@v2", read(reference_path)),
    ]
    receipts = [
        artifact_reference(
            "matrix-parent-receipt-a",
            "scientific-verification-receipt@v1-candidate",
            collect(codeunits("receipt-a"))),
        artifact_reference(
            "matrix-parent-receipt-b",
            "scientific-verification-receipt@v1-candidate",
            collect(codeunits("receipt-b"))),
    ]
    family = artifact_reference(
        "matrix-frozen-parent-family",
        "scientific-frozen-parent-family@v1-candidate",
        collect(codeunits("family")))
    members = Any[
        Dict{String,Any}(
            "subject" => subject,
            "parent_receipt" => receipt,
            "parent_receipt_id" => receipt["artifact_id"])
        for (subject, receipt) in zip(subjects, receipts)]
    sort!(
        members;
        by = row -> (
            row["subject"]["artifact_id"], row["parent_receipt_id"]))
    body = Dict{String,Any}(
        "authority" =>
            "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer",
        "frozen_parent_family" => family,
        "categorical_profile" => "fusion_category",
        "member_proposition_profile" =>
            "fusion-category-validity@v1",
        "members" => members,
        "pair_semantics" =>
            "one_unordered_pair_from_one_supplied_frozen_parent_family",
        "scientific_verdict" => "NONE",
        "solution_family_exhaustion_authority" => false,
        "exact_equivalence_authority" => false,
        "global_quotient_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" =>
            "scientific-exact-presentation-pair@v1-candidate",
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "pair_id" => "exact-presentation-pair-sha256-" *
            bytes2hex(SHA.sha256(
                collect(codeunits("matrix-parent-pair")))),
        "body" => body)
end

function write_json(path, document)
    open(path, "w") do handle
        JSON.print(handle, document)
    end
end

@testset "matrix receipt-consuming C7" begin
    mktempdir() do temporary
        candidate_path = joinpath(temporary, "candidate.json")
        reference_path = joinpath(temporary, "reference.json")
        pair_path = joinpath(temporary, "pair.json")
        twisted_path = joinpath(temporary, "twisted.json")
        twisted_pair_path = joinpath(temporary, "twisted-pair.json")
        cp(FIXTURE, candidate_path)
        classification = JSON.parsefile(CLASSIFICATION_CERTIFICATE)
        twisted_class = only([
            row for row in classification["classes"]
            if occursin("nontrivial", row["class_id"])])
        write_json(twisted_path, twisted_class["representative_spec"])
        reference = JSON.parsefile(FIXTURE)
        reference["cat"] = "byte-distinct receipt-bound reference"
        write_json(reference_path, reference)
        pair = parent_pair(candidate_path, reference_path)
        write_json(pair_path, pair)
        twisted_pair = parent_pair(candidate_path, twisted_path)
        write_json(twisted_pair_path, twisted_pair)

        standalone_seconds = @elapsed standalone =
            MatrixEquivalence.decide_pair(
                candidate_path, reference_path, "fusion_category")
        @test standalone["outcome"] == "EQUIVALENT"
        @test standalone["proof_kind"] ==
            "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
        standalone_distinct_seconds = @elapsed standalone_distinct =
            MatrixEquivalence.decide_pair(
                candidate_path, twisted_path, "fusion_category")
        @test standalone_distinct["outcome"] == "DISTINCT"
        @test standalone_distinct["proof_kind"] ==
            "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"

        # Poison both endpoint-verification entrypoints after establishing the
        # unchanged standalone oracle.  The parent-receipt route must still
        # execute the complete pair proposition, proving it does not replay
        # either endpoint's local predicates.
        @eval MatrixEquivalence.Verify begin
            function _verify_fusion_category_v2_loaded(_loaded)
                error("receipt-consuming pair replayed fusion validity")
            end
            function _verify_braided_after_fusion_v2_loaded(_loaded)
                error("receipt-consuming pair replayed braided validity")
            end
        end
        receipt_seconds = @elapsed receipt_bound =
            MatrixEquivalence.decide_proved_pair(
                candidate_path, reference_path, "fusion_category", pair_path)
        @test receipt_bound["outcome"] == standalone["outcome"]
        @test receipt_bound["proof_kind"] == standalone["proof_kind"]
        evidence = receipt_bound["evidence"]
        @test evidence["proved_parent_receipt_mode"] === true
        @test evidence["repeated_object_verification_skipped"] === true
        @test evidence["global_quotient_claimed"] === false
        @test evidence["parent_receipt_ids"] == [
            "matrix-parent-receipt-a", "matrix-parent-receipt-b"]

        receipt_distinct_seconds = @elapsed receipt_bound_distinct =
            MatrixEquivalence.decide_proved_pair(
                candidate_path, twisted_path, "fusion_category",
                twisted_pair_path)
        @test receipt_bound_distinct["outcome"] ==
            standalone_distinct["outcome"]
        @test receipt_bound_distinct["proof_kind"] ==
            standalone_distinct["proof_kind"]
        @test receipt_bound_distinct["evidence"][
            "repeated_object_verification_skipped"] === true
        @test length(receipt_bound_distinct["evidence"][
            "unit_ideal_certificates"]) == 2

        relative_routes = String[]
        relative_constructor = (values; progress = nothing) -> begin
            home = MatrixEquivalence.CoefficientFields.relative_coefficient_home(
                values; progress = progress)
            push!(relative_routes, home.route)
            home
        end
        relative_distinct = MatrixEquivalence._decide_proved_pair(
            candidate_path, twisted_path, "fusion_category",
            twisted_pair_path;
            coefficient_home_constructor = relative_constructor)
        expected_relative_route = MatrixEquivalence.CoefficientFields.
            COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
        @test relative_routes == [expected_relative_route]
        @test relative_distinct["outcome"] ==
            receipt_bound_distinct["outcome"]
        @test relative_distinct["proof_kind"] ==
            receipt_bound_distinct["proof_kind"]
        @test length(relative_distinct["evidence"][
            "unit_ideal_certificates"]) == 2

        direct_with_injection = MatrixEquivalence._decide_proved_pair(
            candidate_path, reference_path, "fusion_category", pair_path;
            coefficient_home_constructor =
                (_values; progress = nothing) ->
                    error("direct witness unexpectedly built a field"))
        @test direct_with_injection["outcome"] == "EQUIVALENT"
        @test direct_with_injection["proof_kind"] ==
            receipt_bound["proof_kind"]

        runtime_path = joinpath(temporary, "runtime.json")
        experimental_output_path = joinpath(
            temporary, "relative-pair.json")
        experimental_stdout_path = joinpath(
            temporary, "relative-pair.stdout")
        experimental_stderr_path = joinpath(
            temporary, "relative-pair.stderr")
        write_json(
            runtime_path,
            Dict{String,Any}(
                "schema" => "exact-runtime-attestation@v1",
                "attestation_id" => "matrix-relative-control",
                "observation_context" =>
                    "candidate_equivalence_parent_receipt_process",
                "body" => ExactRuntimeProbe.observe_julia_runtime()))
        driver = joinpath(
            @__DIR__, "matrix_equivalence_parent_receipt_driver.jl")
        julia_command = Base.julia_cmd()
        project_directory = dirname(Base.active_project())
        command = `$julia_command --startup-file=no --history-file=no --project=$project_directory $driver $candidate_path $twisted_path fusion_category $runtime_path $experimental_output_path $twisted_pair_path $expected_relative_route`
        process = open(experimental_stdout_path, "w") do stdout_handle
            open(experimental_stderr_path, "w") do stderr_handle
                run(pipeline(
                    ignorestatus(command),
                    stdout = stdout_handle,
                    stderr = stderr_handle))
            end
        end
        @test success(process)
        if success(process)
            experimental = JSON.parsefile(experimental_output_path)
            @test experimental["outcome"] ==
                receipt_bound_distinct["outcome"]
            @test experimental["proof_kind"] ==
                receipt_bound_distinct["proof_kind"]
            @test experimental["evidence"][
                "nondefault_coefficient_home_experiment"] === true
            @test experimental["evidence"][
                "coefficient_home_construction_requested"] ==
                expected_relative_route
            @test experimental["evidence"][
                "coefficient_home_construction_observed"] ==
                expected_relative_route
            @test experimental["evidence"][
                "default_coefficient_home_route_changed"] === false
            @test experimental["evidence"][
                "scientific_process_runtime_attested"] === true
            @test occursin(
                "COEFFICIENT_HOME_RELATIVE_MERGE",
                read(experimental_stderr_path, String))
        end

        forged = deepcopy(pair)
        forged["body"]["members"][1]["subject"]["sha256"] =
            repeat("0", 64)
        forged_path = joinpath(temporary, "forged-pair.json")
        write_json(forged_path, forged)
        rejected = MatrixEquivalence.decide_proved_pair(
            candidate_path, reference_path, "fusion_category", forged_path)
        @test rejected["outcome"] == "INPUT_INVALID"
        @test rejected["proof_kind"] ==
            "PROVED_PARENT_PAIR_CONTRACT_FAILURE"

        println(
            "matrix parent-receipt differential: standalone=",
            round(standalone_seconds; digits = 3), "s receipt-bound=",
            round(receipt_seconds; digits = 3), "s; distinct standalone=",
            round(standalone_distinct_seconds; digits = 3),
            "s receipt-bound=",
            round(receipt_distinct_seconds; digits = 3), "s")
    end
end
