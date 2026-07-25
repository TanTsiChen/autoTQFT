#!/usr/bin/env julia
# C4 no-completion admission regression:
#   engine empty != theorem;
#   plain gauge-slice EMPTY + complete strata -> globally replayed NOCAT;
#   localized EMPTY additionally replays every presolve elimination and binds the reduced ideal;
#   a tampered trace is rejected.
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Solve
import JSON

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
           "AUTOTQFT_PRESOLVE_UNITS", "AUTOTQFT_C4_CERTIFICATE_FIRST"]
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

    # Bare Singular dim=-1 is a candidate, never a theorem.
    plain = Solve.solve_pentagon(labels, unit, Nc)
    @assert plain isa Solve.PentagonEmptyCandidate
    @assert !(plain isa Solve.PentagonProvedEmpty)
    admitted = Solve.certify_no_categorification(labels, unit, Nc, plain, mktempdir())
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
    @assert localized_doc["context"]["trace_encoding"] == "sparse_monomials@v1"
    @assert localized_doc["gens_hash_encoding"] == "sparse_stream@v1"
    @assert localized_doc["context"]["generator_core"]["selected"] <=
            localized_doc["context"]["generator_core"]["total"]
    stratum_ref = local_admitted.proof["strata"]["strata"][1]["witness"]["file"]
    stratum_doc = JSON.parsefile(joinpath(local_dir, basename(stratum_ref)))
    @assert stratum_doc["context"]["gauge_mode"] == "m1_basis"
    @assert stratum_doc["context"]["system"] == "strata_product"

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
