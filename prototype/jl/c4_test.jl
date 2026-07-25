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

# Laurent-localized structural identities must be found before a Groebner
# search, but only when every claimed unit and linear pivot condition is exact.
Rlocal, (ulocal, vlocal, zlocal) = Singular.polynomial_ring(
    Singular.QQ, ["u", "v", "z"]; ordering = :degrevlex)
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
           "AUTOTQFT_C4_STRATA_COVER"]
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
finally
    restore_env()
end

println("C4 TEST: ALL PASS")
