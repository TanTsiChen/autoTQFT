#!/usr/bin/env julia
# C4 no-completion admission regression:
#   engine empty != theorem;
#   plain gauge-slice EMPTY + complete strata -> globally replayed NOCAT;
#   localized EMPTY additionally replays every presolve elimination and binds the reduced ideal;
#   a tampered trace is rejected.
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Solve
import JSON, Singular

# Candidate-core compaction is an untrusted cost optimization.  It may remove a generator only
# after a fresh exact membership hit on the smaller set; a miss remains a miss, and the result is
# deterministic.  Scientific admission is still exercised end-to-end below.
Rprobe, (xprobe, yprobe) = Singular.polynomial_ring(
    Singular.QQ, ["x", "y"]; ordering = :degrevlex)
probe_gens = [yprobe, xprobe + yprobe, xprobe, xprobe - 1]
raw_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,))
@assert Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), direct_only = true) ===
        nothing
compact_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), core_compaction = "ddmin",
    core_compaction_max_probes = 32)
repeat_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), core_compaction = "ddmin",
    core_compaction_max_probes = 32)
@assert raw_probe !== nothing && raw_probe.selected == length(probe_gens)
@assert compact_probe !== nothing && compact_probe.selected == 2
@assert compact_probe.indices == [3, 4]
@assert repeat_probe.indices == compact_probe.indices
@assert Solve.Witness.bounded_membership_candidate(
    Rprobe, [xprobe * yprobe]; degree_bounds = (2,),
    core_compaction = "ddmin") === nothing
window_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, [xprobe - 1, yprobe, xprobe]; degree_bounds = (2,),
    core_priority = [1], search_strategy = "term_count_windows",
    window_size = 1)
@assert window_probe !== nothing
@assert window_probe.indices == [1, 3]
priority_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), core_priority = [3, 4],
    search_strategy = "priority_only")
@assert priority_probe !== nothing
@assert priority_probe.indices == [3, 4]

# A 90%-full prefix can be strictly harder than the full ideal when the final
# relations supply decisive reductions.  The geometric proposer must promote
# that rung to the full allowed generator set.
near_full_gens = [
    isodd(i) ? xprobe : yprobe for i in 1:69]
push!(near_full_gens, one(Rprobe) - xprobe - yprobe)
near_full_attempts = Int[]
near_full_core = Solve.Witness._bounded_generator_core(
    Rprobe, near_full_gens, one(Rprobe), 0, 2;
    progress = (event, _, k, _, _) ->
        event == "attempt" && push!(near_full_attempts, k))
@assert near_full_attempts == [70]
@assert length(near_full_core.indices) == 70
@assert near_full_core.s == 0

# An exact full saturation returns the exponent at which the localization
# stabilizes.  That exponent is proof data, not a heuristic search cap: witness
# extraction must use it even when it exceeds the bounded proposer smax.
Rpower, (upower,) = Singular.polynomial_ring(
    Singular.QQ, ["u"]; ordering = :degrevlex)
power_gens = [upower^3]
power_sat, power_exponent = Singular.saturation(
    Singular.Ideal(Rpower, power_gens),
    Singular.Ideal(Rpower, upower))
@assert Singular.dimension(Singular.std(power_sat)) == -1
@assert Int(power_exponent) == 3
power_path = tempname()
Solve.Witness.emit_empty(
    power_path, Rpower, power_gens; bub = upower, smax = 1,
    exact_power = Int(power_exponent),
    system = "exact_saturation_power_regression")
power_doc = JSON.parsefile(power_path)
@assert power_doc["s"] == 3
power_conv, power_type = Solve.Witness._convT(nothing)
power_sparse_gens = [
    Solve.Witness.sing2sp(g, 1, power_conv, power_type)
    for g in power_gens]
power_sparse_bub =
    Solve.Witness.sing2sp(upower, 1, power_conv, power_type)
power_replay = Solve.Witness._replay(
    power_doc, power_sparse_gens, nothing;
    expected_bub = power_sparse_bub)
@assert power_replay["replayed"] === true

# Laurent-localized structural identities must be found before a Groebner
# search, but only when every claimed unit and linear pivot condition is exact.
Rlocal, (ulocal, vlocal, zlocal) = Singular.polynomial_ring(
    Singular.QQ, ["u", "v", "z"]; ordering = :degrevlex)

# A monomial c*u*x with u supported on independently known units gives the
# exact localized elimination x=0.  Powers of x and products of two nonunits
# remain untouched: treating either as x=0 would be only a radical/branch step.
Q = Rational{BigInt}
localized_zero = Solve.Presolve.sp_from_terms(
    4, [([2, 0, 1, 0], one(Q))])
zero_propagation = Solve.Presolve.sp_from_terms(
    4, [([0, 0, 1, 0], one(Q)), ([0, 0, 0, 1], one(Q))])
zero_red, zero_trace, zero_inconsistent, zero_finished =
    Solve.Presolve.presolve(
        [localized_zero, zero_propagation]; units = Set([1]))
@assert isempty(zero_red)
@assert first.(zero_trace) == [3, 4]
@assert all(iszero(expr) for (_, expr) in zero_trace)
@assert !zero_inconsistent && zero_finished

powered_nonunit = Solve.Presolve.sp_from_terms(
    4, [([1, 0, 2, 0], one(Q))])
product_nonunits = Solve.Presolve.sp_from_terms(
    4, [([1, 0, 1, 1], one(Q))])
@assert isempty(Solve.Presolve.presolve(
    [powered_nonunit]; units = Set([1]))[2])
@assert isempty(Solve.Presolve.presolve(
    [product_nonunits]; units = Set([1]))[2])
@assert iszero(only(Solve.Witness._trace_candidates(
    localized_zero, 3, Set([1]))))
@assert isempty(Solve.Witness._trace_candidates(
    powered_nonunit, 3, Set([1])))
@assert isempty(Solve.Witness._trace_candidates(
    product_nonunits, 3, Set([1])))

localized_zero_laurent = Solve.Witness.LPoly{Q}(
    4, Dict{Solve.Witness.LMono,Q}(
        Solve.Witness.LMono([(1, 2), (3, 1)]) => one(Q)))
powered_nonunit_laurent = Solve.Witness.LPoly{Q}(
    4, Dict{Solve.Witness.LMono,Q}(
        Solve.Witness.LMono([(1, 1), (3, 2)]) => one(Q)))
@assert iszero(only(Solve.Witness._trace_candidates(
    localized_zero_laurent, 3, Set([1]))))
@assert isempty(Solve.Witness._trace_candidates(
    powered_nonunit_laurent, 3, Set([1])))

# The exact toric checker retains finite torsion, rejects inconsistent
# character constants, and exhausts every zero/nonzero branch.  These are
# checker tests over hand-built sparse systems, independent of Singular.
spterm(nv, pairs, coefficient = one(Q)) =
    Solve.Presolve.SP(
        Solve.Presolve.SM(pairs) => coefficient)
function spsum(parts...)
    out = Solve.Presolve.SP()
    for part in parts, (monomial, coefficient) in part
        Solve.Presolve._padd!(out, monomial, coefficient)
    end
    out
end

# The pre-toric router recognizes exactly the same one- and two-generator
# patterns without first materializing the whole reduced system in Singular.
direct_monomial_system = [
    spterm(3, [(1, 2), (2, 1)])]
@assert Solve._c4_sparse_direct_possible(
    direct_monomial_system, [1, 2, 3], Set([1, 2]), 2)
@assert !Solve._c4_sparse_direct_possible(
    direct_monomial_system, [1, 2, 3], Set([1, 2]), 1)
direct_pair_system = [
    spterm(3, [(1, 1), (3, 1)]),
    spsum(
        spterm(3, [(2, 1)]),
        spterm(3, [(3, 1)])),
]
@assert Solve._c4_sparse_direct_possible(
    direct_pair_system, [1, 2, 3], Set([1, 2]), 1)
@assert !Solve._c4_sparse_direct_possible(
    direct_pair_system, [1, 2, 3], Set([1, 2]), 0)
@assert !Solve._c4_sparse_direct_possible(
    [spterm(3, [(3, 1)])], [1, 2, 3], Set([1, 2]), 16)

det_entries = Matrix{Solve.Presolve.SP}(undef, 2, 2)
det_entries[1, 1] = spterm(4, [(1, 1)])
det_entries[1, 2] = spterm(4, [(2, 1)])
det_entries[2, 1] = spterm(4, [(3, 1)])
det_entries[2, 2] = spterm(4, [(4, 1)])
det2 = Solve._toric_sparse_determinant(det_entries)
@assert det2 == spsum(
    spterm(4, [(1, 1), (4, 1)]),
    spterm(4, [(2, 1), (3, 1)], -one(Q)))

torsion_system = [
    spsum(spterm(2, [(1, 2)]), spterm(2, [], -Q(4))),
    spsum(spterm(2, [(1, 1), (2, 1)]), spterm(2, [], -Q(2))),
]
torsion_toric = Solve._toric_localized_sparse_system(
    torsion_system, 2, Set([1, 2]))
@assert torsion_toric.applicable && !torsion_toric.inconsistent
@assert torsion_toric.torsion_invariants == [2]
@assert torsion_toric.nvars == 1
@assert torsion_toric.units == Set([1])

inconsistent_characters = [
    spsum(spterm(1, [(1, 1)]), spterm(1, [], -one(Q))),
    spsum(spterm(1, [(1, 1)]), spterm(1, [], -Q(2))),
]
inconsistent_toric = Solve._toric_localized_sparse_system(
    inconsistent_characters, 1, Set([1]))
@assert inconsistent_toric.inconsistent
@assert inconsistent_toric.inconsistency_reason == "character_relation"

branched_system = [
    spsum(spterm(2, [(1, 1)]), spterm(2, [], -one(Q))),
    spsum(spterm(2, [(2, 1)]), spterm(2, [], -one(Q))),
    spsum(spterm(2, [(2, 1)]), spterm(2, [], -Q(2))),
]
branched_toric = Solve._toric_localized_sparse_system(
    branched_system, 2, Set([1]))
branched = Solve._toric_branch_analysis(branched_toric)
@assert branched.certified
@assert branched.closed == 2 && branched.survivors == 0
@assert Set(row.method for row in branched.branches) ==
        Set(["unit_monomial", "character_relation"])

# Positive control: the Fibonacci pentagon system has an exact fusion-category
# realization, so the full-determinant toric checker must retain a branch.
fib_labels = ["1", "t"]
fib_unit = "1"
fib_N = Dict(
    ("1", "1", "1") => 1, ("1", "t", "t") => 1,
    ("t", "1", "t") => 1, ("t", "t", "1") => 1,
    ("t", "t", "t") => 1)
fib_Nc(a, b, c) = get(fib_N, (a, b, c), 0) > 0
fib_keys = Solve.pentagon_keys(fib_labels, fib_unit, fib_Nc)
fib_fixed = Solve.gauge_fixed_keys(
    fib_keys, fib_labels, fib_unit, fib_Nc)
_, _, _, fib_gens = Solve.pentagon_system(
    fib_labels, fib_unit, fib_Nc, fib_keys, fib_fixed)
fib_sparse = [
    Solve.Presolve.sp_from_sparse_terms(
        zip(
            Singular.exponent_vectors(generator),
            (Rational{BigInt}(Singular.QQ(coefficient))
             for coefficient in Singular.coefficients(generator))))
    for generator in fib_gens]
fib_units = Solve.m1_unit_keys(fib_keys)
fib_red, fib_trace, fib_inconsistent, _ =
    Solve.Presolve.presolve_sparse(
        fib_sparse, length(fib_keys);
        units = fib_units, budget_s = Inf,
        localized_monomial_zeros = false)
@assert !fib_inconsistent
fib_kept = sort!(collect(
    setdiff(Set(eachindex(fib_keys)), Set(first.(fib_trace)))))
fib_toric = Solve._toric_full_determinant_analysis(
    fib_red, fib_trace, fib_kept, length(fib_keys), fib_units,
    fib_keys, fib_labels, fib_unit, fib_Nc)
@assert !fib_toric.certified
@assert fib_toric.branches.survivors > 0

# A bounded chart-selector miss is not a missing mathematical chart.  The
# completion boundary must substitute the deterministic exact full-rank
# complement and retain an empty hint set.
fib_default_fixed = Solve.gauge_fixed_keys(
    fib_keys, fib_labels, fib_unit, fib_Nc)
fake_incomplete_selection = Dict{Symbol,Any}(
    :complete => false,
    :complement => Int[],
    :hints => Dict{Int,Dict{Symbol,Any}}(),
    :candidate_rows => 1,
    :candidate_hits => 0,
    :direct_candidate_hits => 0,
    :bounded_candidates_attempted => 1,
    :full_rank => 1,
    :m1_rank => 0)
fallback_chart = Solve._c4_exact_chart_from_selection(
    fib_keys, fib_labels, fib_unit, fib_Nc, fib_default_fixed,
    fib_units, fake_incomplete_selection)
expected_fallback_complement = sort!([
    i for i in fib_default_fixed if !(i in fib_units)])
@assert fallback_chart.selection[:source] ==
        "cost_aware_fallback_default"
@assert fallback_chart.selection[:complement] ==
        expected_fallback_complement
@assert isempty(fallback_chart.selection[:hints])
@assert fallback_chart.fixed == Solve.c4_gauge_basis(
    fib_keys, fib_labels, fib_unit, fib_Nc,
    expected_fallback_complement)

monomial_probe = Solve.Witness.bounded_membership_candidate(
    Rlocal, [ulocal^2 * vlocal^3, zlocal + 1];
    bub = ulocal * vlocal, smax = 8, degree_bounds = (2,))
@assert monomial_probe !== nothing
@assert monomial_probe.method == "direct_monomial"
@assert monomial_probe.s == 3
@assert monomial_probe.indices == [1]

pair_gens = [vlocal^2 + zlocal * (ulocal + vlocal * zlocal),
             ulocal * zlocal]
pair_probe = Solve.Witness.bounded_membership_candidate(
    Rlocal, pair_gens; bub = ulocal * vlocal, smax = 8,
    degree_bounds = (2,))
@assert pair_probe !== nothing
@assert pair_probe.method == "direct_localized_pair"
@assert pair_probe.s == 2
@assert pair_probe.indices == [1, 2]
@assert Solve.Witness._direct_localized_pair_membership(
    Rlocal, [pair_gens[1], ulocal * zlocal^2],
    ulocal * vlocal, 8) === nothing
@assert Solve.Witness.bounded_membership_candidate(
    Rlocal, pair_gens; bub = ulocal * vlocal, smax = 8,
    degree_bounds = (2,), core_priority = [1],
    search_strategy = "priority_only") === nothing

pair_path = tempname()
Solve.Witness.emit_empty(
    pair_path, Rlocal, pair_gens; bub = ulocal * vlocal, smax = 8,
    system = "localized_pair_regression", degBound = 2,
    exact_core = pair_probe.indices, exact_power = pair_probe.s)
pair_doc = JSON.parsefile(pair_path)
@assert pair_doc["s"] == 2
@assert Set(keys(pair_doc["cofactors"][1])) == Set(["1", "2"])
@assert pair_doc["context"]["generator_core"]["strategy"] ==
        "direct_localized_pair_identity"

entry = JSON.parsefile(joinpath(@__DIR__, "..", "..", "kb", "objects", "NOCAT__R4_010.json"))
obj = entry["payload"]["object"]
labels = String.(obj["labels"])
unit = String(obj["unit"])
Nd = Dict{Tuple{String,String,String},Int}()
for t in obj["N"]
    Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4])
end
Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0

envkeys = ["AUTOTQFT_PENTAGON_ENGINE", "AUTOTQFT_PENTAGON_PRESOLVE",
           "AUTOTQFT_PRESOLVE_UNITS", "AUTOTQFT_C4_CERTIFICATE_FIRST",
           "AUTOTQFT_C4_GAUGE_BASIS",
           "AUTOTQFT_C4_GAUGE_COMPLEMENT",
           "AUTOTQFT_C4_STRATA_COVER",
           "AUTOTQFT_C4_TORIC_FULL_DETERMINANT",
           "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"]
saved = Dict(k => get(ENV, k, nothing) for k in envkeys)
function restore_env()
    for (k, v) in saved
        v === nothing ? delete!(ENV, k) : (ENV[k] = v)
    end
end

try
    ENV["AUTOTQFT_PENTAGON_ENGINE"] = "singular"
    delete!(ENV, "AUTOTQFT_PENTAGON_PRESOLVE")
    delete!(ENV, "AUTOTQFT_PRESOLVE_UNITS")
    delete!(ENV, "AUTOTQFT_C4_GAUGE_BASIS")
    delete!(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT")
    delete!(ENV, "AUTOTQFT_C4_STRATA_COVER")
    ENV["AUTOTQFT_C4_TORIC_FULL_DETERMINANT"] = "0"
    ENV["AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"] = "12"

    # Bare Singular dim=-1 is a candidate, never a theorem.
    plain = Solve.solve_pentagon(labels, unit, Nc)
    @assert plain isa Solve.PentagonEmptyCandidate
    @assert !(plain isa Solve.PentagonProvedEmpty)
    plain_dir = mktempdir()
    admitted = Solve.certify_no_categorification(
        labels, unit, Nc, plain, plain_dir)
    @assert admitted isa Solve.PentagonProvedEmpty
    @assert admitted.proof["scope"] == "all_categorifications"
    @assert admitted.proof["route"] == "gauge_slice_plus_strata"
    @assert admitted.proof["replayed"] === true
    @assert admitted.proof["strata"]["pivots"] ==
            admitted.proof["strata"]["m1_pivots"] +
            admitted.proof["strata"]["strata_pivots"]
    @assert admitted.proof["strata"]["strata_pivots"] ==
            length(admitted.proof["strata"]["strata"])
    @assert admitted.proof["strata"]["m1_pivots"] ==
            length(admitted.proof["strata"]["m1"])
    # This ring's maximal M1-independent gauge subset has codimension one.  The priority
    # basis therefore leaves exactly one explicit lower-stratum proof obligation.
    @assert admitted.proof["strata"]["strata_pivots"] == 1
    @assert admitted.proof["strata"]["strata_gauge"] == "m1_basis"
    @assert admitted.proof["strata"]["strata_cover"] == "product"
    @assert isempty(intersect(Set(admitted.proof["strata"]["m1"]),
                              Set(r["pivot"] for r in admitted.proof["strata"]["strata"])))

    # Spine admission rejects the historical engine-only entry and accepts exactly the compacted
    # C4 grade under the released ruleset.
    rejected = false
    try
        Spine.mint_ring("R4_010", [(:nocat, 0, entry)])
    catch
        rejected = true
    end
    @assert rejected
    admitted_entry = deepcopy(entry)
    st = admitted.proof["strata"]
    pub(ref) = Dict{String,Any}("file" => ref["file"], "kind" => ref["kind"],
                                 "sha256" => ref["sha256"], "replayed" => true)
    admitted_entry["grades"]["no_categorification"] = Dict{String,Any}(
        "scope" => admitted.proof["scope"], "route" => admitted.proof["route"],
        "replayed" => true, "pivots" => st["pivots"],
        "m1_pivots" => st["m1_pivots"], "strata_pivots" => st["strata_pivots"],
        "m1" => st["m1"], "strata" => [r["pivot"] for r in st["strata"]],
        "slice_witness" => pub(admitted.proof["slice"]["witness"]),
        "strata_witnesses" => [pub(r["witness"]) for r in st["strata"]])
    admitted_entry["window"]["ruleset"] = "autotqft-rules@0.2"
    admitted_entry["window"]["reach"]["completeness"] = "witnessed"
    @assert Spine.mint_ring("R4_010", [(:nocat, 0, admitted_entry)]) == 1

    # The localized route must independently replay the trace and reconstructed reduced ideal.
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_C4_CERTIFICATE_FIRST"] = "1"
    local_candidate = Solve.solve_pentagon(labels, unit, Nc)
    @assert local_candidate isa Solve.PentagonEmptyCandidate
    @assert local_candidate.evidence["method"] == "certificate_first"
    local_dir = mktempdir()
    # A valid witness from a different chart is not resumable in this chart.
    # Seed both expected paths with old-chart bytes; certification must reject
    # their scope and overwrite them with the current complement's witnesses.
    cost_complement = local_candidate.proof_context[:gauge_complement]
    keys = Solve.pentagon_keys(labels, unit, Nc)
    units = Solve.m1_unit_keys(keys)
    duplicate_rejected = try
        Solve.c4_gauge_basis(
            keys, labels, unit, Nc,
            vcat(cost_complement, [first(cost_complement)]))
        false
    catch
        true
    end
    @assert duplicate_rejected
    alternate = nothing
    for i in eachindex(keys)
        (i in units || i in cost_complement) && continue
        candidate_complement = [i]
        try
            Solve.c4_gauge_basis(
                keys, labels, unit, Nc, candidate_complement)
            alternate = candidate_complement
            break
        catch
        end
    end
    @assert alternate !== nothing
    old_explicit = get(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT", nothing)
    alternate_dir = mktempdir()
    alternate_admitted = try
        ENV["AUTOTQFT_C4_GAUGE_COMPLEMENT"] = join(alternate, ",")
        alternate_candidate = Solve.solve_pentagon(labels, unit, Nc)
        @assert alternate_candidate isa Solve.PentagonEmptyCandidate
        Solve.certify_no_categorification(
            labels, unit, Nc, alternate_candidate, alternate_dir)
    finally
        old_explicit === nothing ?
            delete!(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT") :
            (ENV["AUTOTQFT_C4_GAUGE_COMPLEMENT"] = old_explicit)
    end
    @assert alternate_admitted isa Solve.PentagonProvedEmpty
    cp(joinpath(alternate_dir, "slice_empty.json"),
       joinpath(local_dir, "slice_empty.json"))
    old_stratum_ref =
        alternate_admitted.proof["strata"]["strata"][1]["witness"]["file"]
    cp(joinpath(alternate_dir, basename(old_stratum_ref)),
       joinpath(local_dir, "strata_pivot$(only(cost_complement)).json"))
    local_admitted = Solve.certify_no_categorification(
        labels, unit, Nc, local_candidate, local_dir)
    @assert local_admitted isa Solve.PentagonProvedEmpty
    checks = local_admitted.proof["slice"]["replay"]["checks"]
    for check in ("binding_trace_sha256", "binding_trace_encoding", "binding_m1_units",
                  "binding_trace_denominators", "trace_exact",
                  "binding_gens_hash_encoding", "binding_gens_sha256",
                  "cofactor_identity_bub_s")
        @assert checks[check] === true
    end
    localized_doc = JSON.parsefile(joinpath(local_dir, "slice_empty.json"))
    @assert localized_doc["context"]["gauge_complement_indices"] ==
            cost_complement
    @assert localized_doc["context"]["trace_encoding"] == "sparse_monomials@v1"
    @assert localized_doc["gens_hash_encoding"] == "sparse_stream@v1"
    @assert localized_doc["context"]["generator_core"]["selected"] <=
            localized_doc["context"]["generator_core"]["total"]
    stratum_ref = local_admitted.proof["strata"]["strata"][1]["witness"]["file"]
    stratum_doc = JSON.parsefile(joinpath(local_dir, basename(stratum_ref)))
    @assert stratum_doc["context"]["gauge_mode"] == "m1_basis"
    @assert stratum_doc["context"]["system"] == "strata"
    @assert stratum_doc["context"]["gauge_complement_indices"] ==
            local_admitted.proof["strata"]["gauge_complement_indices"]
    @assert local_admitted.proof["strata"]["strata_cover"] == "per_pivot"

    # An interrupted outer campaign may have completed proof files without a terminal
    # ring_result.  Resume must replay and reuse those bytes instead of recomputing exact algebra.
    resumed = Solve.certify_no_categorification(
        labels, unit, Nc, local_candidate, local_dir)
    @assert resumed isa Solve.PentagonProvedEmpty
    @assert resumed.proof["slice"]["witness"]["sha256"] ==
            local_admitted.proof["slice"]["witness"]["sha256"]
    @assert all(get(r, "resumed_witness", false) for r in resumed.proof["strata"]["strata"])

    # Negative control: trace mutation cannot retain the theorem.
    witness = joinpath(local_dir, "slice_empty.json")
    tampered = JSON.parsefile(witness)
    tampered["context"]["trace_sha256"] = repeat("0", 64)
    bad = joinpath(local_dir, "tampered_trace.json")
    open(bad, "w") do fh
        write(fh, Solve._cjson(tampered))
    end
    replay = Solve.Witness.replay_pentagon(bad, labels, unit, Nc)
    @assert replay["replayed"] === false
    @assert replay["checks"]["binding_trace_sha256"] === false

    # Production toric route: the proposer may cache its exact analysis, but
    # admission independently reconstructs the pentagons, trace, all F-block
    # determinants, Smith reduction, and exhaustive branch partition.
    ENV["AUTOTQFT_C4_TORIC_FULL_DETERMINANT"] = "1"
    toric_candidate = Solve.solve_pentagon(labels, unit, Nc)
    @assert toric_candidate isa Solve.PentagonEmptyCandidate
    @assert toric_candidate.evidence["method"] ==
            "full_associator_determinant_branch_cover"
    @assert toric_candidate.proof_context[:kind] ==
            :toric_branch_slice
    toric_dir = mktempdir()
    toric_admitted = Solve.certify_no_categorification(
        labels, unit, Nc, toric_candidate, toric_dir)
    @assert toric_admitted isa Solve.PentagonProvedEmpty
    toric_path = joinpath(toric_dir, "slice_empty.json")
    toric_doc = JSON.parsefile(toric_path)
    @assert toric_doc["schema"] == "toric-branch-witness@v1"
    @assert toric_doc["context"]["system"] ==
            "pentagon_toric_full_determinant"
    toric_checks = toric_admitted.proof["slice"]["replay"]["checks"]
    for check in (
            "binding_analysis", "binding_determinant_scope",
            "determinant_trace_exact", "branch_partition_exhaustive",
            "all_branches_closed")
        @assert toric_checks[check] === true
    end

    # The cached proposer document is not trusted: changing even one analysis
    # field is rejected by the independent reconstruction.
    toric_doc["analysis"]["branch_cover"]["closed"] =
        Int(toric_doc["analysis"]["branch_cover"]["closed"]) + 1
    bad_toric = joinpath(toric_dir, "tampered_toric_analysis.json")
    open(bad_toric, "w") do fh
        write(fh, Solve._cjson(toric_doc))
    end
    toric_replay =
        Solve.Witness.replay_pentagon(bad_toric, labels, unit, Nc)
    @assert toric_replay["replayed"] === false
    @assert toric_replay["checks"]["binding_analysis"] === false
finally
    restore_env()
end

# A concrete exact fusion category over the historical R6_013 tensor is the
# regression that prevents the invalidated NOCAT assertion from returning.
# The verifier checks the based ring, every associator determinant and every
# pentagon equation directly; the toric proposer is not consulted here.
r6013_counterexample = joinpath(
    @__DIR__, "..", "fixtures", "fusion_category",
    "r6_013_toric_counterexample.json")
@assert Solve.Verify.verify_fusion_category(r6013_counterexample)[1] == :PROVED

println("C4 TEST: ALL PASS")
