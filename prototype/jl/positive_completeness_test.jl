#!/usr/bin/env julia
# Positive-F completeness regression:
#   R4 is local even when its engine count matches;
#   a replayed slice plus an exhaustive replayed pivot-zero cover is global;
#   a bounded-cover miss and a nonterminal point both remain local-only.
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON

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
