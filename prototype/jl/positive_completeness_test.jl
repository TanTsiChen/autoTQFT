#!/usr/bin/env julia
# Positive-F completeness regression:
#   R4 is local even when its engine count matches;
#   a replayed slice plus an exhaustive replayed pivot-zero cover is global;
#   a bounded-cover miss and a nonterminal point both remain local-only.
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve
using .Solve.SparsePolys
using .GaugeClasses
import JSON, Nemo, Singular

labels = ["1", "t"]
unit = "1"
Nd = Dict(
    ("1", "1", "1") => 1,
    ("1", "t", "t") => 1,
    ("t", "1", "t") => 1,
    ("t", "t", "1") => 1,
    ("t", "t", "t") => 1,
)
Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0

outcome = Solve.solve_pentagon(labels, unit, Nc)
@assert outcome isa Solve.PentagonSolved
sols = outcome.solutions
@assert length(sols) == 2

work = mktempdir()
proved = 0
for (k, table) in enumerate(sols)
    path = joinpath(work, "fib_$k.json")
    Solve.emit_spec(labels, unit, Nd, table, path; ring = "fib", cat = string(k))
    verdict = Solve.Verify.verify_fusion_category(path)
    @assert verdict[1] in (:PROVED, :DISPROVED)
    global proved += verdict[1] == :PROVED
end
accounting = Dict{String,Any}(
    "total" => length(sols), "proved" => proved,
    "disproved" => length(sols) - proved, "unresolved" => 0)

# An engine count is useful slice evidence but cannot establish global gauge coverage.
engine_slice = Solve.pentagon_completeness(labels, unit, Nc, length(sols))
@assert engine_slice["certified"] === true
@assert engine_slice["scope"] == "main_gauge_slice"
@assert engine_slice["trust"] == "engine"
local_only = Solve.certify_positive_coverage(
    labels, unit, Nc, engine_slice, accounting, joinpath(work, "engine_only"))
@assert local_only["certified"] === false
@assert local_only["route"] == "main_slice_only"

# Emit and independently replay the main-slice vdim witness.
proofdir = joinpath(work, "global")
mkpath(proofdir)
slice_path = joinpath(proofdir, "slice_vdim.json")
witnessed_slice = Solve.pentagon_completeness(
    labels, unit, Nc, length(sols); witness = slice_path)
@assert witnessed_slice["trust"] == "witnessed"
@assert witnessed_slice["replay"]["checks"]["standard_monomials"] == length(sols)

# A deliberately empty bounded ladder proves nothing and must request a child chart.
missed = Solve.certify_positive_coverage(
    labels, unit, Nc, witnessed_slice, accounting, proofdir;
    knife_db = (), knife_only = true)
@assert missed["certified"] === false
@assert missed["route"] == "main_slice_only"
@assert occursin("child chart", missed["reason"])

# The normal bounded ladder closes Fibonacci's one non-M1 pivot-zero stratum.
coverage_cert = Solve.certify_positive_coverage(
    labels, unit, Nc, witnessed_slice, accounting, proofdir)
@assert coverage_cert["certified"] === true
@assert coverage_cert["route"] == "main_slice_plus_empty_pivot_strata"
@assert coverage_cert["slice"]["replay"]["replayed"] === true
strata = coverage_cert["strata"]
@assert strata["pivots"] == strata["m1_pivots"] + strata["strata_pivots"]
@assert strata["strata_pivots"] == 1
@assert all(row["replay"]["replayed"] === true for row in strata["strata"])

# The complete full-ideal atlas is an independent route, not an inference from
# the empty-strata fast path.  It localizes every F-block determinant, replays
# every chart count, and proves the rank-deficient residual empty.
atlas_dir = joinpath(work, "full_ideal_atlas")
atlas = Solve.enumerate_full_ideal_child_atlas(
    labels, unit, Nc, atlas_dir)
@assert atlas isa Solve.FullIdealAtlasSolved
@assert length(atlas.solutions) == length(sols)
@assert atlas.certificate["algebra_certified"] === true
@assert atlas.certificate["n_full_rank_charts"] == 2
@assert atlas.certificate["n_rank_deficient_residuals"] == 1
@assert atlas.certificate["replay"]["replayed"] === true
@assert all(
    row["replay"]["replayed"] === true
    for row in atlas.certificate["leaves"])
@assert only(
    row for row in atlas.certificate["leaves"]
    if row["leaf_id"] == "leaf-000002")["extracted"] == 0
atlas_quotient = GaugeClasses.classify_orbits(
    atlas.solutions,
    Solve.pentagon_keys(labels, unit, Nc),
    labels, unit, Nd)
@assert atlas_quotient["certified"] === true
@assert atlas_quotient["membership_replay"]["replayed"] === true
@assert length(atlas_quotient["membership_witnesses"]) ==
        length(atlas_quotient["classes"]) *
        length(atlas_quotient["automorphisms"])

# Cover and localization metadata are theorem scope, not advisory labels.
tampered_atlas = deepcopy(atlas.certificate)
tampered_atlas["leaves"][2]["zero_indices"] = Int[]
tampered_atlas_replay =
    Solve.replay_full_ideal_child_atlas(
        tampered_atlas, labels, unit, Nc, atlas_dir)
@assert tampered_atlas_replay["replayed"] === false
@assert tampered_atlas_replay["checks"][
            "binding_leaf_metadata"] === false
first_leaf_path = joinpath(
    atlas_dir,
    basename(String(
        atlas.certificate["leaves"][1]["witness"]["file"])))
tampered_leaf_doc = JSON.parsefile(first_leaf_path)
tampered_leaf_doc["context"]["determinant_count"] =
    Int(tampered_leaf_doc["context"]["determinant_count"]) + 1
tampered_leaf_path =
    joinpath(atlas_dir, "tampered_leaf_vdim.json")
open(tampered_leaf_path, "w") do fh
    write(fh, Solve._cjson(tampered_leaf_doc))
end
tampered_leaf_replay = Solve.Witness.replay_pentagon(
    tampered_leaf_path, labels, unit, Nc)
@assert tampered_leaf_replay["replayed"] === false
@assert tampered_leaf_replay["checks"][
            "binding_determinants"] === false

# No current corpus object supplies a genuinely surviving lower chart, so use
# an exact constructed regression.  The rank-one torus has two coordinates
# with the same character, the full ideal is <x*y>, and x+y is localized:
#
#   x != 0 -> x=1, y=0       (preferred chart)
#   x  = 0, y != 0 -> y=1    (surviving child chart)
#   x  = y = 0               (empty residual because x+y != 0).
#
# All three leaf counts are emitted by Singular and independently replayed
# with SparsePolys.  The two surviving points have different gauge-invariant
# zero patterns, while the exact coordinate-swap automorphism exchanges them;
# this is the minimal cross-chart quotient regression.
toy_weights = Nemo.zero_matrix(Nemo.ZZ, 2, 1)
toy_weights[1, 1] = 1
toy_weights[2, 1] = 1
toy_tree = Solve._character_chart_tree(
    toy_weights, Int[], [1, 2])
@assert [leaf["kind"] for leaf in toy_tree.leaves] ==
        ["full_rank", "full_rank", "rank_deficient"]
@assert toy_tree.leaves[2]["zero_indices"] == [1]
@assert toy_tree.leaves[2]["fixed_indices"] == [2]
toy_counts = Int[]
toy_points = Vector{Vector{Nemo.QQBarFieldElem}}()
for leaf in toy_tree.leaves
    Rtoy, toy_vars = Singular.polynomial_ring(
        Singular.QQ, ["x", "y", "z"]; ordering = :lex)
    toy_gens = typeof(zero(Rtoy))[
        toy_vars[1] * toy_vars[2]]
    append!(
        toy_gens,
        [toy_vars[i] - one(Rtoy)
         for i in Int.(leaf["fixed_indices"])])
    append!(
        toy_gens,
        [toy_vars[i] for i in Int.(leaf["zero_indices"])])
    push!(
        toy_gens,
        toy_vars[3] * (toy_vars[1] + toy_vars[2]) -
            one(Rtoy))
    Gtoy = Singular.std(Singular.Ideal(Rtoy, toy_gens))
    dtoy = Int(Singular.dimension(Gtoy))
    @assert dtoy in (-1, 0)
    vtoy = dtoy == -1 ? 0 : Int(Singular.vdim(Gtoy))
    push!(toy_counts, vtoy)
    if dtoy == 0
        extracted = Solve.solutions_from_gb(Gtoy, 3)
        extracted === nothing &&
            (extracted = Solve.solutions_via_triang(Gtoy, 3))
        @assert extracted !== nothing
        @assert length(extracted) == vtoy
        append!(
            toy_points,
            [[get(point, 1, Solve.QQBAR(0)),
              get(point, 2, Solve.QQBAR(0))]
             for point in extracted])
    end
    toy_path = joinpath(
        work, "toy_$(leaf["leaf_id"]).json")
    Solve.Witness.emit_gb(
        toy_path, Rtoy, toy_gens,
        Dict{String,Any}("vdim" => vtoy);
        ordering = :lex,
        system = "toy_full_ideal_chart")
    Ttoy = Rational{BigInt}
    sparse_vars = [
        spvar(3, i, one(Ttoy)) for i in 1:3]
    sparse_gens = SPoly{Ttoy}[
        sparse_vars[1] * sparse_vars[2]]
    append!(
        sparse_gens,
        [sparse_vars[i] - spconst(3, one(Ttoy))
         for i in Int.(leaf["fixed_indices"])])
    append!(
        sparse_gens,
        [sparse_vars[i]
         for i in Int.(leaf["zero_indices"])])
    push!(
        sparse_gens,
        sparse_vars[3] *
            (sparse_vars[1] + sparse_vars[2]) -
        spconst(3, one(Ttoy)))
    toy_doc = JSON.parsefile(toy_path)
    toy_replay = Solve.Witness._replay(
        toy_doc, sparse_gens, nothing)
    @assert toy_replay["replayed"] === true
    @assert toy_replay["checks"]["standard_monomials"] ==
            vtoy
end
@assert toy_counts == [1, 1, 0]
@assert toy_points == [
    [Solve.QQBAR(1), Solve.QQBAR(0)],
    [Solve.QQBAR(0), Solve.QQBAR(1)]]
toy_cache = Dict{Any,Any}()
toy_signatures = [
    GaugeClasses._value_signature(
        point, toy_weights, toy_cache)
    for point in toy_points]
@assert toy_signatures[1] != toy_signatures[2]
@assert GaugeClasses._value_signature(
            reverse(toy_points[1]),
            toy_weights, toy_cache) ==
        toy_signatures[2]
toy_labels = ["1", "x", "y"]
toy_keys = NTuple{6,String}[
    ("x", "x", "x", "x", "x", "x"),
    ("y", "y", "y", "y", "y", "y")]
toy_tables = [
    Dict(
        toy_keys[1] => Solve.QQBAR(1),
        toy_keys[2] => Solve.QQBAR(0)),
    Dict(
        toy_keys[1] => Solve.QQBAR(0),
        toy_keys[2] => Solve.QQBAR(1))]
toy_quotient = GaugeClasses.classify_orbits(
    toy_tables, toy_keys, toy_labels, "1",
    Dict{Tuple{String,String,String},Int}())
@assert toy_quotient["certified"] === true
@assert toy_quotient["classes"] == [[1], [2]]
@assert toy_quotient["orbits"] == [[1, 2]]
@assert toy_quotient["membership_replay"]["replayed"] === true
@assert length(toy_quotient["membership_witnesses"]) == 4
@assert count(
    edge -> edge["source"] != edge["target"],
    toy_quotient["membership_witnesses"]) == 2

# The cost-aware C4 chart must preserve the positive branch too: select its
# complement from exact zero-stratum candidates, enumerate the same F-symbol
# points on that slice, replay the vdim witness, and close global coverage with
# the same complement and candidate handoff.
cost_env = ("AUTOTQFT_PENTAGON_PRESOLVE",
            "AUTOTQFT_C4_CERTIFICATE_FIRST",
            "AUTOTQFT_C4_GAUGE_BASIS",
            "AUTOTQFT_C4_GAUGE_COMPLEMENT")
saved_cost_env = Dict(k => get(ENV, k, nothing) for k in cost_env)
try
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_C4_CERTIFICATE_FIRST"] = "1"
    ENV["AUTOTQFT_C4_GAUGE_BASIS"] = "cost_aware"
    delete!(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT")
    cost_outcome = Solve.solve_pentagon(labels, unit, Nc)
    @assert cost_outcome isa Solve.PentagonSolved
    @assert length(cost_outcome.solutions) == length(sols)
    @assert cost_outcome.proof_context[:gauge_basis_source] == "cost_aware"
    cost_dir = joinpath(work, "cost_aware_global")
    mkpath(cost_dir)
    cost_slice = Solve.pentagon_completeness(
        labels, unit, Nc, length(cost_outcome.solutions);
        witness = joinpath(cost_dir, "slice_vdim.json"),
        proof_context = cost_outcome.proof_context)
    @assert cost_slice["trust"] == "witnessed"
    cost_proved = 0
    for (k, ft) in enumerate(cost_outcome.solutions)
        path = joinpath(cost_dir, "cost_solution_$k.json")
        Solve.emit_spec(labels, unit, Nd, ft, path; ring = "fib", cat = "cost_$k")
        verdict = Solve.Verify.verify_fusion_category(path)
        cost_proved += verdict[1] == :PROVED
    end
    cost_accounting = Dict{String,Any}(
        "total" => length(cost_outcome.solutions),
        "proved" => cost_proved,
        "disproved" => length(cost_outcome.solutions) - cost_proved,
        "unresolved" => 0)
    @assert cost_accounting["proved"] == cost_accounting["total"]
    cost_coverage = Solve.certify_positive_coverage(
        labels, unit, Nc, cost_slice, cost_accounting, cost_dir;
        proof_context = cost_outcome.proof_context)
    @assert cost_coverage["certified"] === true
    @assert cost_coverage["strata"]["gauge_complement_indices"] ==
            cost_outcome.proof_context[:gauge_complement]
    @assert all(row["replay"]["replayed"] === true
                for row in cost_coverage["strata"]["strata"])
finally
    for k in cost_env
        saved_cost_env[k] === nothing ?
            delete!(ENV, k) : (ENV[k] = saved_cost_env[k])
    end
end

# Nonterminal point accounting blocks the global quantifier even when all algebraic witnesses exist.
unresolved = Dict{String,Any}(
    "total" => length(sols), "proved" => proved - 1,
    "disproved" => length(sols) - proved, "unresolved" => 1)
blocked = Solve.certify_positive_coverage(
    labels, unit, Nc, witnessed_slice, unresolved, proofdir)
@assert blocked["certified"] === false
@assert occursin("terminal", blocked["reason"])

# Presolve-localized positive completeness: this rank-3 example has an intermediate elimination
# in which an M1 coordinate is represented by a non-monomial expression.  The final all-M1 open
# set must nevertheless be reconstructed from the trace, encoded by sparse Rabinowitsch factors,
# counted, and replayed without trusting Singular.
rank3_labels = ["1", "2", "3"]
rank3_N = Dict(
    ("1", "1", "1") => 1,
    ("1", "2", "2") => 1,
    ("1", "3", "3") => 1,
    ("2", "1", "2") => 1,
    ("2", "2", "1") => 1,
    ("2", "3", "3") => 1,
    ("3", "1", "3") => 1,
    ("3", "2", "3") => 1,
    ("3", "3", "1") => 1,
    ("3", "3", "2") => 1,
)
rank3_Nc(a, b, c) = get(rank3_N, (a, b, c), 0) > 0
presolve_env = ("AUTOTQFT_PENTAGON_PRESOLVE", "AUTOTQFT_PRESOLVE_BUDGET")
saved_env = Dict(k => get(ENV, k, nothing) for k in presolve_env)
try
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_PRESOLVE_BUDGET"] = "Inf"
    localized_outcome = Solve.solve_pentagon(rank3_labels, "1", rank3_Nc)
    @assert localized_outcome isa Solve.PentagonSolved
    @assert localized_outcome.proof_context[:kind] == :localized_positive
    localized_path = joinpath(work, "localized_vdim.json")
    localized_cert = Solve.pentagon_completeness(
        rank3_labels, "1", rank3_Nc, length(localized_outcome.solutions);
        witness = localized_path,
        proof_context = localized_outcome.proof_context)
    @assert localized_cert["certified"] === true
    @assert localized_cert["trust"] == "witnessed"
    @assert localized_cert["localization"]["scope"] == "all_m1_1x1_nonzero"
    @assert localized_cert["localization"]["reduced_nvars"] == 5
    @assert localized_cert["localization"]["factor_count"] == 1
    @assert localized_cert["replay"]["checks"]["binding_localization_factors"] === true

    # The factor count is independently derived, not trusted metadata.
    tampered = JSON.parsefile(localized_path)
    tampered["context"]["localization_factor_count"] =
        Int(tampered["context"]["localization_factor_count"]) + 1
    tampered_path = joinpath(work, "localized_vdim_tampered.json")
    open(tampered_path, "w") do fh
        write(fh, Solve._cjson(tampered))
    end
    tampered_replay = Solve.Witness.replay_pentagon(
        tampered_path, rank3_labels, "1", rank3_Nc)
    @assert tampered_replay["replayed"] === false
    @assert tampered_replay["checks"]["binding_localization_factors"] === false
finally
    for k in presolve_env
        saved_env[k] === nothing ? delete!(ENV, k) : (ENV[k] = saved_env[k])
    end
end

println("POSITIVE COMPLETENESS TEST: ALL PASS")
