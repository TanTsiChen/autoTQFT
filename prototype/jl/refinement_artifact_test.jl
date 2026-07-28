#!/usr/bin/env julia

# Exact persistence, identity, replay, and invariance controls for the
# proposal-only scalar categorical-refinement bundle.
include(joinpath(@__DIR__, "src", "RefinementArtifacts.jl"))
using .RefinementArtifacts
using Nemo
using Test

const RA = RefinementArtifacts
const Solve = RA.Solve
const Verify = RA.Verify
const Q = Solve.QQBAR

function pointed_z3()
    labels = ["1", "a", "b"]
    exponent = Dict("1" => 0, "a" => 1, "b" => 2)
    label(k) = labels[mod(k, 3) + 1]
    Nd = Dict(
        (a, b, label(exponent[a] + exponent[b])) => 1
        for a in labels for b in labels)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for a in labels[2:end], b in labels[2:end],
            c in labels[2:end]
        e = label(exponent[a] + exponent[b])
        f = label(exponent[b] + exponent[c])
        d = label(exponent[a] + exponent[b] + exponent[c])
        F[(a, b, c, d, e, f)] = Q(1)
    end
    zeta3 = root_of_unity(Q, 3)
    R = Dict(
        (a, b, label(exponent[a] + exponent[b])) =>
            zeta3^(exponent[a] * exponent[b])
        for a in labels[2:end]
        for b in labels[2:end])
    labels, Nd, F, R
end

identity_ids(groups) =
    sort!(
        String[
            group["identity"]["id"]
            for group in groups])

lineage_ids(artifact) =
    sort!(
        String[
            identity["id"]
            for identity in
                artifact["lineage_edges"]])

function emit_parent(
        directory, name, labels, unit, Nd, F, R)
    path = joinpath(directory, name * ".json")
    Solve.emit_spec(
        labels, unit, Nd, F, path;
        rtab = R,
        ring = "refinement-artifact-control",
        cat = name)
    path
end

@testset "persistent exact scalar refinement artifact" begin
    labels, Nd, F, R = pointed_z3()
    mktempdir() do directory
        path =
            emit_parent(
                directory, "pointed-z3",
                labels, "1", Nd, F, R)
        artifact =
            RA.build_scalar_refinement_artifact(path)

        @test artifact["schema"] ==
              "scalar-refinement-bundle@proposal-v1"
        @test artifact["activation"] ==
              "proposal-only"
        @test artifact["product_authority"] === false
        @test length(
            artifact["raw_children"]["pivotal"]) == 3
        @test length(
            artifact["raw_children"]["balanced"]) == 3
        @test length(
            artifact[
                "quotient_children"]["pivotal"]) == 2
        @test length(
            artifact[
                "quotient_children"]["balanced"]) == 2
        @test length(artifact["lineage_edges"]) == 2
        @test RA.replay_scalar_refinement_artifact(
            artifact)["replayed"] === true

        pivotal_groups =
            artifact[
                "quotient_children"]["pivotal"]
        balanced_groups =
            artifact[
                "quotient_children"]["balanced"]
        @test sort!(
            length.(
                getindex.(
                    pivotal_groups,
                    "raw_members"))) == [1, 2]
        @test sort!(
            length.(
                getindex.(
                    balanced_groups,
                    "raw_members"))) == [1, 2]
        @test length(Set(identity_ids(pivotal_groups))) == 2
        @test length(Set(identity_ids(balanced_groups))) == 2
        @test artifact[
            "completeness_identity"]["payload"][
                "certified_claims"][
                    "direct_and_induced_pivotal_sets_equal"] ===
              true

        # Every member of one independently replayed quotient orbit has the
        # same canonical child identity, while the distinct orbit does not.
        raw_pivotal =
            artifact["raw_children"]["pivotal"]
        for group in pivotal_groups
            ids = Set(
                raw_pivotal[index]["child"]["id"]
                for index in group["raw_members"])
            @test ids == Set([group["identity"]["id"]])
        end
        raw_balanced =
            artifact["raw_children"]["balanced"]
        for group in balanced_groups
            ids = Set(
                raw_balanced[index]["child"]["id"]
                for index in group["raw_members"])
            @test ids == Set([group["identity"]["id"]])
        end

        removed_child = deepcopy(artifact)
        pop!(
            removed_child[
                "raw_children"]["balanced"])
        @test RA.replay_scalar_refinement_artifact(
            removed_child)["replayed"] === false

        mutated_coordinate = deepcopy(artifact)
        mutated_coordinate[
            "raw_children"]["balanced"][1][
                "coordinates"][1] =
                    Dict("rat" => [2, 1])
        @test RA.replay_scalar_refinement_artifact(
            mutated_coordinate)["replayed"] === false

        mutated_lineage = deepcopy(artifact)
        mutated_lineage["lineage_edges"][1][
            "payload"]["ribbon_spherical_agreement"] =
                false
        @test RA.replay_scalar_refinement_artifact(
            mutated_lineage)["replayed"] === false

        mutated_parent = deepcopy(artifact)
        mutated_parent["parent_spec"]["R"] =
            Dict{String,Any}()
        @test RA.replay_scalar_refinement_artifact(
            mutated_parent)["replayed"] === false

        output =
            joinpath(directory, "artifact.json")
        RA.write_scalar_refinement_artifact(
            path, output)
        @test RA.load_scalar_refinement_artifact(
            output) ==
              artifact

        # A non-unit-modulus strict-unit vertex gauge changes the displayed
        # parent tables but not any parent, child, lineage, or completeness
        # scientific identity.
        vertex_gauge(a, b, c) =
            (a == "1" || b == "1") ? Q(1) :
            (a == "a" && b == "b" && c == "1") ?
                Q(2) : Q(1)
        gauged_F =
            Dict{NTuple{6,String},QQBarFieldElem}(
                key => begin
                    a, b, c, d, e, f = key
                    F[key] *
                    vertex_gauge(a, b, e) *
                    vertex_gauge(e, c, d) /
                    (vertex_gauge(b, c, f) *
                     vertex_gauge(a, f, d))
                end
                for key in keys(F))
        gauged_R = Dict(
            (a, b, c) =>
                value *
                vertex_gauge(a, b, c) /
                vertex_gauge(b, a, c)
            for ((a, b, c), value) in R)
        gauged_path =
            emit_parent(
                directory, "pointed-z3-gauged",
                labels, "1", Nd,
                gauged_F, gauged_R)
        gauged =
            RA.build_scalar_refinement_artifact(
                gauged_path)
        @test gauged["parent_identities"] ==
              artifact["parent_identities"]
        @test identity_ids(
            gauged["quotient_children"]["pivotal"]) ==
              identity_ids(pivotal_groups)
        @test identity_ids(
            gauged["quotient_children"]["balanced"]) ==
              identity_ids(balanced_groups)
        @test lineage_ids(gauged) ==
              lineage_ids(artifact)
        @test gauged["completeness_identity"] ==
              artifact["completeness_identity"]

        # A genuinely different braided parent cannot share balanced-child
        # identities merely because its fusion parent and raw label vectors
        # look similar.  Parent binding is part of the complete child
        # envelope.
        conjugate_R = Dict(
            key => conj(value)
            for (key, value) in R)
        conjugate_path =
            emit_parent(
                directory, "pointed-z3-conjugate-braiding",
                labels, "1", Nd, F, conjugate_R)
        conjugate =
            RA.build_scalar_refinement_artifact(
                conjugate_path)
        @test conjugate["parent_identities"]["fusion"] ==
              artifact["parent_identities"]["fusion"]
        @test conjugate["parent_identities"]["braided"] !=
              artifact["parent_identities"]["braided"]
        @test isempty(
            intersect(
                Set(identity_ids(
                    conjugate[
                        "quotient_children"]["balanced"])),
                Set(identity_ids(balanced_groups))))

        # Rename and reorder every source label.  The embedded presentation
        # changes, but all scientific identities remain exactly invariant.
        old_to_new =
            Dict("1" => "vac", "a" => "p", "b" => "q")
        relabel_key(key) =
            ntuple(
                index -> old_to_new[key[index]],
                length(key))
        relabeled_labels = ["q", "vac", "p"]
        relabeled_N = Dict(
            relabel_key(key) => value
            for (key, value) in Nd)
        relabeled_F =
            Dict{NTuple{6,String},QQBarFieldElem}(
                relabel_key(key) => value
                for (key, value) in F)
        relabeled_R =
            Dict{NTuple{3,String},QQBarFieldElem}(
                relabel_key(key) => value
                for (key, value) in R)
        relabeled_path =
            emit_parent(
                directory, "pointed-z3-relabeled",
                relabeled_labels, "vac",
                relabeled_N, relabeled_F, relabeled_R)
        relabeled =
            RA.build_scalar_refinement_artifact(
                relabeled_path)
        @test relabeled["parent_identities"] ==
              artifact["parent_identities"]
        @test identity_ids(
            relabeled[
                "quotient_children"]["pivotal"]) ==
              identity_ids(pivotal_groups)
        @test identity_ids(
            relabeled[
                "quotient_children"]["balanced"]) ==
              identity_ids(balanced_groups)
        @test lineage_ids(relabeled) ==
              lineage_ids(artifact)
        @test relabeled["completeness_identity"] ==
              artifact["completeness_identity"]
    end
end

@testset "rank-one empty joint coordinate universe" begin
    labels = ["u"]
    Nd = Dict(("u", "u", "u") => 1)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    mktempdir() do directory
        path =
            emit_parent(
                directory, "vec",
                labels, "u", Nd, F, R)
        artifact =
            RA.build_scalar_refinement_artifact(path)
        @test artifact[
            "parent_identities"]["braided"]["id"] ==
              artifact[
                  "parent_identities"]["braided"][
                      "canonical_identity"]["id"]
        @test length(
            artifact["raw_children"]["pivotal"]) == 1
        @test length(
            artifact["raw_children"]["balanced"]) == 1
        @test length(
            artifact[
                "quotient_children"]["pivotal"]) == 1
        @test length(
            artifact[
                "quotient_children"]["balanced"]) == 1
        @test length(artifact["lineage_edges"]) == 1
        @test RA.replay_scalar_refinement_artifact(
            artifact)["replayed"] === true
    end
end

@testset "empty exact refinement sets remain representable" begin
    inconsistent = [
        (
            row = Dict("u" => 1),
            constant = Q(1),
            channel = ("u", "u", "u"),
        ),
        (
            row = Dict("u" => 1),
            constant = Q(-1),
            channel = ("u", "u", "u"),
        ),
    ]
    complete_empty =
        RA._solve_complete_refinement(
            ["u"], inconsistent,
            "empty-control")
    @test isempty(complete_empty.solutions)
    @test complete_empty.point_count == 0
    @test isempty(complete_empty.smith_invariants)
end

println("SCALAR REFINEMENT ARTIFACT TESTS PASS")
