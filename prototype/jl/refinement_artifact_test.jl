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

@testset "exact residual gauge index" begin
    G = RA.GaugeClasses
    # Independent determinantal divisors for every two-dimensional matrix
    # with entries in -2:2, not an SNF replay of the implementation.
    for a in -2:2, b in -2:2, c in -2:2, d in -2:2
        matrix = Nemo.matrix(Nemo.ZZ, 2, 2, [a, b, c, d])
        determinant = a*d - b*c
        expected = determinant != 0 ? nothing :
            a == b == 0 ? (c == d == 0 ? BigInt(1) : nothing) :
            BigInt(div(gcd(a, b), gcd(gcd(a, b), gcd(c, d))))
        @test G.residual_gauge_order(matrix, [1], [2]) == expected
        @test G.residual_gauge_order(matrix, [1, 2], [2]) == 1
    end
    @test G.residual_gauge_order(Nemo.zero_matrix(Nemo.ZZ, 0, 0), Int[], Int[]) == 1
    # Each Smith factor fits Int64, but their product does not. The legacy
    # diagnostic silently overflowed here; the true index is 2^80.
    n = big(2)^40
    matrix = Nemo.matrix(Nemo.ZZ, 4, 2, [n, 0, 0, n, 1, 0, 0, 1])
    @test G.residual_gauge_order(matrix, [1, 2], [3, 4]) == big(2)^80
    @test G.residual_gauge_order(matrix, [1, 2], [1, 2]) == 1
    @test_throws BoundsError G.residual_gauge_order(matrix, [5], [1])
end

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

        # Reversal changes the full braided category, not its fusion parent.
        # It remains untrusted until the same complete refinement consumer
        # checks N/F/R, child completeness, quotients and exact identities.
        reverse_R = RA.GaugeClasses.reverse_braiding(R)
        @test RA.GaugeClasses.reverse_braiding(reverse_R) == R
        @test R != reverse_R
        asymmetric = Dict(("a", "b", "1") => Q(2), ("b", "a", "1") => Q(3))
        @test RA.GaugeClasses.reverse_braiding(asymmetric) ==
            Dict(("a", "b", "1") => inv(Q(3)), ("b", "a", "1") => inv(Q(2)))
        reverse_path = emit_parent(directory, "reverse-z3", labels, "1", Nd, F, reverse_R)
        reverse_artifact = RA.build_scalar_refinement_artifact(reverse_path)
        @test RA.replay_scalar_refinement_artifact(reverse_artifact)["replayed"] === true
        @test reverse_artifact["parent_spec"]["N"] == artifact["parent_spec"]["N"]
        @test reverse_artifact["parent_spec"]["F"] == artifact["parent_spec"]["F"]
        @test reverse_artifact["parent_spec"]["R"] != artifact["parent_spec"]["R"]
        missing_R = copy(R)
        delete!(missing_R, ("a", "b", "1"))
        @test_throws KeyError RA.GaugeClasses.reverse_braiding(missing_R)
        zero_R = copy(R)
        zero_R[("a", "b", "1")] = Q(0)
        @test_throws DivideError RA.GaugeClasses.reverse_braiding(zero_R)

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

@testset "original refinement record and persistence boundary" begin
    original_path = joinpath(
        @__DIR__, "..", "fixtures",
        "scalar_refinement_z3.artifact.proposal.json")
    original_raw = read(original_path, String)
    original = RA.load_scalar_refinement_artifact(original_path)
    @test original_raw == RA.CanonicalIdentity.canonical_json(original) * "\n"

    function reject_change(change, label)
        artifact = deepcopy(original)
        change(artifact)
        @testset "$label" begin
            @test RA.replay_scalar_refinement_artifact(artifact)["replayed"] === false
        end
    end

    function remint_completeness(artifact)
        artifact["completeness_identity"] =
            RA.CanonicalIdentity.mint_registered_identity(
                RA.ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
                RA.COMPLETENESS_PROFILE,
                artifact["completeness_identity"]["payload"])
    end

    # These are the full old Python persistence suite's semantic controls.
    # Fresh native replay checks their mathematical claims too; no separate
    # structural/schema result can authorize a category or a child.
    reject_change("proposal promoted to product") do artifact
        artifact["product_authority"] = true
    end
    reject_change("wrong identity registry") do artifact
        artifact["identity_domain_registry_sha256"] = "0"^64
    end
    reject_change("braided-to-fusion parent mismatch") do artifact
        fusion = artifact["parent_identities"]["fusion"]["canonical_identity"]
        wrong = RA.ScalarIdentity._mint_spine_identity(
            "F", fusion["payload"]["based_ring_identity"];
            f_signature = "{\"control\":\"different-f-parent\"}")
        artifact["parent_identities"]["fusion"] = RA._identity_reference(wrong)
    end
    reject_change("missing raw balanced child") do artifact
        pop!(artifact["raw_children"]["balanced"])
    end
    reject_change("duplicate raw index") do artifact
        artifact["raw_children"]["pivotal"][2]["raw_index"] = 1
    end
    reject_change("noncanonical exact coordinate") do artifact
        artifact["raw_children"]["pivotal"][1]["coordinates"][1] =
            Dict("rat" => [2, 2])
    end
    reject_change("quotient partition omission") do artifact
        pop!(artifact["quotient_children"]["pivotal"][2]["raw_members"])
    end
    reject_change("quotient partition overlap") do artifact
        push!(artifact["quotient_children"]["pivotal"][1]["raw_members"], 1)
    end
    reject_change("child identity digest") do artifact
        artifact["quotient_children"]["pivotal"][1]["identity"]["digest"] = "0"^64
    end
    reject_change("child parent full-envelope mismatch") do artifact
        reference = artifact["quotient_children"]["pivotal"][1]["identity"]["payload"]["parent"]
        reference["canonical_identity"]["payload"]["level"] = "R"
    end
    reject_change("missing lineage identity") do artifact
        pop!(artifact["lineage_edges"])
    end
    reject_change("lineage classification disagreement") do artifact
        artifact["lineage_edges"][1]["payload"]["ribbon_spherical_agreement"] = false
    end
    reject_change("completeness raw count") do artifact
        artifact["completeness_identity"]["payload"]["balanced"]["raw_child_count"] += 1
    end
    reject_change("false completeness claim") do artifact
        artifact["completeness_identity"]["payload"]["certified_claims"]["balanced_raw_set_smith_complete"] = false
    end
    reject_change("omitted completeness claim") do artifact
        delete!(artifact["completeness_identity"]["payload"]["certified_claims"],
            "balanced_raw_set_smith_complete")
        remint_completeness(artifact)
    end
    reject_change("Smith invariant count mismatch") do artifact
        artifact["completeness_identity"]["payload"]["balanced"]["smith_invariants"] = [1, 1, 2]
        remint_completeness(artifact)
    end
    reject_change("stabilizer order mismatch") do artifact
        artifact["completeness_identity"]["payload"]["balanced"]["parent_stabilizer_order"] = 1
        remint_completeness(artifact)
    end
    reject_change("invalid braided stabilizer") do artifact
        push!(artifact["replay_diagnostics"]["braided_parent_stabilizer_label_actions"],
            ["1", "missing", "labels"])
    end
    reject_change("duplicate forgetful witness") do artifact
        witnesses = artifact["replay_diagnostics"]["forgetful_membership_witnesses"]
        push!(witnesses, deepcopy(first(witnesses)))
    end
    reject_change("wrong Drinfeld action target") do artifact
        witness = first(artifact["replay_diagnostics"]["complete_action_lineage_witnesses"])
        witness["target_balanced_child"] = 2
        witness["target_induced_pivotal_child"] = 2
    end
    reject_change("wrong orbit-lineage target") do artifact
        artifact["replay_diagnostics"]["orbit_lineage_witnesses"][1]["induced_pivotal_child_orbit"] = 2
    end

    duplicate_key = chop(rstrip(original_raw)) *
        ",\"schema\":\"scalar-refinement-bundle@proposal-v1\"}"
    @test_throws ErrorException RA.CanonicalIdentity.loads_exact_json(duplicate_key)
    mktempdir() do directory
        path = joinpath(directory, "noncanonical.json")
        write(path, " " * original_raw)
        @test_throws ErrorException RA.load_scalar_refinement_artifact(path)
    end
    @test read(original_path, String) == original_raw
end

println("SCALAR REFINEMENT ARTIFACT TESTS PASS")
