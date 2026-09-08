#!/usr/bin/env julia
# witness_roundtrip: emit witness@v1 for every claim class on two exactly-known rings, then REPLAY
# each through the SparsePolys chain (no Groebner engine), plus NEGATIVE controls (a tampered claim
# and a forged saturation element MUST be rejected -- the replayer is proven non-vacuous).
# Writes fixtures/witness_roundtrip.json.  Usage: julia --project=<env> witness_roundtrip.jl
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON
const Witness = Solve.Witness

outdir = get(ENV, "WITNESS_DIR", mktempdir())
results = Any[]
fails = String[]

function record!(name, test, replayed, checks; extra = Dict{String,Any}())
    row = Dict{String,Any}("ring" => name, "test" => test, "replayed" => replayed, "checks" => checks)
    merge!(row, extra)
    push!(results, row)
    replayed || push!(fails, "$name/$test")
    println(rpad("$name/$test", 34), " replayed=", replayed)
end

function ring_tests!(name, labels, unit, Nd)
    Nc = (a, b, c) -> get(Nd, (a, b, c), 0) > 0
    wd = joinpath(outdir, name); mkpath(wd)
    outcome = Solve.solve_pentagon(labels, unit, Nc)
    outcome isa Solve.PentagonSolved || error("$name: pentagon solve did not return tables")
    sols = outcome.solutions
    # -- claim class 1: R4 vdim (gauge-fixed pentagon ideal, degrevlex GB witness) --
    wp = joinpath(wd, "r4.json")
    cert = Solve.pentagon_completeness(labels, unit, Nc, length(sols); witness = wp)
    haskey(cert, "witness") && !haskey(cert["witness"], "error") || error("$name: r4 emission failed: $(get(cert, "witness", "missing"))")
    rep = Witness.replay_pentagon(wp, labels, unit, Nc)
    record!(name, "pentagon_vdim", rep["replayed"], rep["checks"],
            extra = Dict{String,Any}("witness" => cert["witness"], "vdim" => cert["vdim"]))
    # -- claim class 2: strata emptiness (ungauged + pivot, bub^s cofactor identity) --
    scert = Solve.pentagon_strata_certificate(labels, unit, Nc; witness_dir = wd)
    for row in scert["strata"]
        w = get(row, "witness", nothing)
        w isa Dict && haskey(w, "file") || error("$name: strata emission failed on $(row["pivot"]): $w")
        rep = Witness.replay_pentagon(joinpath(wd, w["file"]), labels, unit, Nc)
        record!(name, "strata_empty:$(row["pivot"])", rep["replayed"], rep["checks"],
                extra = Dict{String,Any}("witness" => w))
    end
    # -- claim class 3: hexagon vdim (cyclotomic coefficients exercise the K lane) --
    ft = sols[1]
    hs = Solve.solve_hexagon(labels, unit, Nd, ft)
    hs isa Vector || error("$name: hexagon solve returned $(hs)")
    wh = joinpath(wd, "hex.json")
    hcert = Solve.hexagon_completeness(labels, unit, Nd, ft, length(hs); witness = wh)
    haskey(hcert, "witness") && !haskey(hcert["witness"], "error") || error("$name: hex emission failed: $(get(hcert, "witness", "missing"))")
    rep = Witness.replay_hexagon(wh, labels, unit, Nd, ft)
    record!(name, "hexagon_vdim", rep["replayed"], rep["checks"],
            extra = Dict{String,Any}("witness" => hcert["witness"], "vdim" => hcert["vdim"],
                                     "coeff_field" => JSON.parsefile(wh)["coeff_field"]))
    (wp = wp, wd = wd)
end

# Ising: nonabelian, sqrt(2) F-values -> Q(zeta_8) hexagon lane
isingN = Dict(("1","1","1")=>1, ("1","psi","psi")=>1, ("1","sigma","sigma")=>1,
              ("psi","1","psi")=>1, ("psi","psi","1")=>1, ("psi","sigma","sigma")=>1,
              ("sigma","1","sigma")=>1, ("sigma","psi","sigma")=>1,
              ("sigma","sigma","1")=>1, ("sigma","sigma","psi")=>1)
ip = ring_tests!("ising", ["1", "psi", "sigma"], "1", isingN)

# Fibonacci: golden-ratio F-values -> Q(zeta_5) hexagon lane
fibN = Dict(("1","1","1")=>1, ("1","t","t")=>1, ("t","1","t")=>1,
            ("t","t","1")=>1, ("t","t","t")=>1)
fp = ring_tests!("fib", ["1", "t"], "1", fibN)

# -- NEGATIVE CONTROL A: tampered vdim claim must fail exactly at claim_vdim --
d = JSON.parsefile(ip.wp)
d["claim"]["vdim"] = Int(d["claim"]["vdim"]) + 1
tp = joinpath(outdir, "tampered_claim.json")
open(tp, "w") do fh; write(fh, Solve.canonical_json(d)); end
isingNc = (a, b, c) -> get(isingN, (a, b, c), 0) > 0
rep = Witness.replay_pentagon(tp, ["1", "psi", "sigma"], "1", isingNc)
ok = !rep["replayed"] && rep["checks"]["claim_vdim"] == false
record!("ising", "NEGATIVE_tampered_claim_rejected", ok, rep["checks"])

# -- NEGATIVE CONTROL B: forged saturation element must fail at binding_bub. Fibonacci carries
# an explicit non-M1 stratum; Ising's pivots are all discharged directly by M1 under C4.
sf = filter(f -> startswith(f, "strata_pivot"), readdir(fp.wd))[1]
d = JSON.parsefile(joinpath(fp.wd, sf))
nv = Int(d["nvars"])
d["bub"] = [Any["1/1", [i == 1 ? 1 : 0 for i in 1:nv]]]    # x1: not 1, not the true bubble product
tb = joinpath(outdir, "forged_bub.json")
open(tb, "w") do fh; write(fh, Solve.canonical_json(d)); end
fibNc = (a, b, c) -> get(fibN, (a, b, c), 0) > 0
rep = Witness.replay_pentagon(tb, ["1", "t"], "1", fibNc)
ok = !rep["replayed"] && get(rep["checks"], "binding_bub", nothing) == false
record!("fib", "NEGATIVE_forged_bub_rejected", ok, rep["checks"])

npos = count(r -> !startswith(r["test"], "NEGATIVE"), results)
doc = Dict{String,Any}(
    "schema" => "witness-roundtrip@v1",
    "summary" => Dict{String,Any}("tests" => length(results), "positive_replays" => npos,
                                  "negative_controls" => length(results) - npos,
                                  "all_passed" => isempty(fails)),
    "note" => "every positive claim replayed WITHOUT a Groebner engine (SparsePolys chain: " *
              "cofactor identities + division + Buchberger + standard-monomial count); " *
              "negative controls prove the replayer rejects tampered claims and forged bubs",
    "results" => results)
fx = joinpath(@__DIR__, "..", "fixtures", "witness_roundtrip.json")
open(fx, "w") do fh; write(fh, Solve.canonical_json(doc)); end
println("wrote ", abspath(fx))
isempty(fails) || (println("FAILURES: ", fails); exit(1))
println("WITNESS ROUNDTRIP: ALL PASSED (", length(results), " tests)")
