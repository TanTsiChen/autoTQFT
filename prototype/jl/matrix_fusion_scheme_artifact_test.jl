#!/usr/bin/env julia

include(joinpath(
    @__DIR__, "src",
    "MatrixFusionSchemeArtifacts.jl"))
using .MatrixFusionSchemeArtifacts
using Test

const A = MatrixFusionSchemeArtifacts
const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures",
    "matrix_fusion_scheme_a4.artifact.proposal.json")
const PARENT = joinpath(
    @__DIR__, "..", "fixtures",
    "mult_control_a4.spec.json")

@testset "complete matrix fusion-scheme artifact" begin
    artifact =
        A.build_matrix_fusion_scheme_artifact(
            PARENT)
    persisted =
        A.load_matrix_fusion_scheme_artifact(
            FIXTURE)
    @test artifact == persisted
    @test A.replay_matrix_fusion_scheme_artifact(
        persisted)["replayed"] === true
    @test persisted["product_authority"] === false
    @test persisted["source_scheme"][
        "metadata"]["configured_truncation"] === false
    @test length(
        persisted["source_scheme"][
            "coordinates"]) == 249
    @test persisted["source_scheme"][
        "complete_equation_count"] == 1461
    @test [
        family["count"]
        for family in
            persisted["source_scheme"][
                "equation_families"]
    ] == [1250, 208, 3, 0]
    @test length(
        persisted["gauge_action"][
            "full_product_gl_factors"]) == 19
    @test length(
        persisted["gauge_action"][
            "strict_unit_variable_factors"]) == 12
    @test persisted["gauge_action"][
        "negative_orbit_decision_available"] === false
    @test persisted["gauge_action"][
        "theorem_bindings"][
            "closed_orbit_stabilizer"][
                "source_version"] ==
          "arXiv:1305.2229v1"
    @test persisted["gauge_action"][
        "theorem_bindings"][
            "geometric_quotient"][
                "source_version"] ==
          "arXiv:1509.03275v1"
    @test persisted["gauge_action"][
        "theorem_bindings"][
            "finite_orbit_support"][
                "locator"] ==
          "Theorem 2.28"
    @test "NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED" in
          persisted["limitations"]

    # Polynomial-ring monomial order is an engine representation and cannot
    # change the embedded exact sparse polynomial system.
    ring_payload =
        persisted["based_ring"][
            "canonical_identity"]["payload"]
    labels = String.(ring_payload["labels"])
    unit = String(ring_payload["unit"])
    Nd = Dict{NTuple{3,String},BigInt}(
        (
            String(row[1]),
            String(row[2]),
            String(row[3])) =>
                BigInt(row[4])
        for row in ring_payload["N"])
    lex_scheme =
        A.MatrixFusionScheme.matrix_fusion_scheme(
            labels, unit, Nd;
            ordering = :lex)
    @test A._source_scheme(lex_scheme) ==
          persisted["source_scheme"]

    promoted = deepcopy(persisted)
    promoted["product_authority"] = true
    @test A.replay_matrix_fusion_scheme_artifact(
        promoted)["replayed"] === false

    missing_coordinate = deepcopy(persisted)
    pop!(
        missing_coordinate["source_scheme"][
            "coordinates"])
    @test A.replay_matrix_fusion_scheme_artifact(
        missing_coordinate)["replayed"] === false

    missing_equation = deepcopy(persisted)
    pop!(
        missing_equation["source_scheme"][
            "equation_families"][1][
                "polynomials"])
    @test A.replay_matrix_fusion_scheme_artifact(
        missing_equation)["replayed"] === false

    changed_gauge_action = deepcopy(persisted)
    pop!(
        changed_gauge_action["gauge_action"][
            "full_product_gl_factors"])
    @test A.replay_matrix_fusion_scheme_artifact(
        changed_gauge_action)["replayed"] === false
end

@testset "canonical based-ring coordinates and zero-coordinate point" begin
    persisted =
        A.load_matrix_fusion_scheme_artifact(
            FIXTURE)
    payload =
        persisted["based_ring"][
            "canonical_identity"]["payload"]
    old_to_new = Dict(
        "1" => "vacuum",
        "2" => "x",
        "3" => "y",
        "4" => "z")
    relabeled_N =
        Dict{NTuple{3,String},BigInt}(
            (
                old_to_new[String(row[1])],
                old_to_new[String(row[2])],
                old_to_new[String(row[3])]) =>
                    BigInt(row[4])
            for row in payload["N"])
    relabeled =
        A.build_matrix_fusion_scheme_artifact(
            ["z", "vacuum", "y", "x"],
            "vacuum",
            relabeled_N)
    @test relabeled == persisted

    vec =
        A.build_matrix_fusion_scheme_artifact(
            ["u"], "u",
            Dict(("u", "u", "u") => 1))
    @test vec["source_scheme"][
        "metadata"]["scientific_variable_count"] == 0
    @test vec["source_scheme"][
        "metadata"]["ambient_variable_count"] == 1
    @test vec["source_scheme"][
        "complete_equation_count"] == 1
    @test vec["source_scheme"][
        "coordinates"] == Any[
            Dict{String,Any}(
                "kind" =>
                    "zero_coordinate_anchor")]
    @test A.replay_matrix_fusion_scheme_artifact(
        vec)["replayed"] === true
end

println(
    "MATRIX FUSION-SCHEME ARTIFACT TESTS PASS")
