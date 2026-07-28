#!/usr/bin/env julia
# witness_replay: the REPLAY STATION -- sweep a campaign's emitted witness@v1 files and replay
# EVERY one through the engine-free SparsePolys chain (no sampling: the flip from "engine:
# Singular" to "replayed" is per-certificate and total).  Strata witnesses replay against the
# ring's N alone; hexagon witnesses against (N, F) of their solved spec.
# Usage: julia --project=<env> witness_replay.jl <witness_root> <ring_spec_dir> <hex_spec_dir>
# Rows via RESULTS_JSONL (logs are never data carriers); exit 1 if any replay fails.
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON
const Witness = Solve.Witness

function _emit(row)
    out = get(ENV, "RESULTS_JSONL", "")
    isempty(out) && return
    campaign = get(ENV, "AUTOTQFT_CAMPAIGN_IDENTITY", "")
    operational = get(ENV, "AUTOTQFT_CAMPAIGN_OPERATIONAL", "")
    if !isempty(campaign)
        replay_id = get(ENV, "AUTOTQFT_REPLAY_ID", "")
        isempty(operational) &&
            error("governed replay requires AUTOTQFT_CAMPAIGN_OPERATIONAL")
        isempty(replay_id) &&
            error("governed replay requires AUTOTQFT_REPLAY_ID")
        row["campaign"] = JSON.parse(campaign)
        row["operational"] = JSON.parse(operational)
        row["attempt_id"] = replay_id
        row["attempt_status"] = "OK"
    elseif !isempty(operational)
        error("campaign operational metadata has no campaign identity")
    end
    open(out, "a") do fh
        JSON.print(fh, row); write(fh, "\n")
    end
end

function _ringN(specpath)
    j = Solve.Verify.load_spec_document(specpath)
    labels = String.(j["labels"]); unit = String(j["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in j["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    labels, unit, Nd
end

wroot, ringdir, hexdir = ARGS[1], ARGS[2], ARGS[3]
nok = 0; nfail = 0; failures = String[]

# strata witnesses: <wroot>/<ring>/strata_pivot*.json
for rdir in sort(filter(isdir, readdir(wroot; join = true)))
    ring = basename(rdir)
    spec = joinpath(ringdir, ring * ".json")
    witnesses = sort(filter(f -> endswith(f, ".json"), readdir(rdir; join = true)))
    if !isfile(spec)
        for w in witnesses
            global nfail += 1
            push!(failures, "$ring/$(basename(w))")
            _emit(Dict(
                "kind" => "witness_replay", "system" => "strata",
                "ring" => ring, "witness" => basename(w),
                "replayed" => false,
                "checks" => Dict("spec_present" => false),
                "seconds" => 0.0))
        end
        println("FAIL $ring: no ring spec")
        continue
    end
    labels, unit, Nd = _ringN(spec)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    if isempty(witnesses)
        println(rpad(ring, 14), " no strata witnesses")
        continue
    end
    t = @elapsed replays =
        Witness.replay_pentagon_strata(witnesses, labels, unit, Nc)
    length(replays) == length(witnesses) ||
        error("replay result cardinality differs from the witness set")
    for (w, rep) in zip(witnesses, replays)
        ok = rep["replayed"] === true
        ok ? (global nok += 1) : (global nfail += 1; push!(failures, "$ring/$(basename(w))"))
        _emit(Dict("kind" => "witness_replay", "system" => "strata", "ring" => ring,
                   "witness" => basename(w), "replayed" => ok, "checks" => rep["checks"],
                   "seconds" => round(t, digits = 3)))
    end
    println(rpad(ring, 14), " strata witnesses replayed")
    flush(stdout)
end

# hexagon witnesses: <wroot>/<name>_hex.json
for w in sort(filter(f -> endswith(f, "_hex.json"), readdir(wroot; join = true)))
    name = replace(basename(w), "_hex.json" => "")
    spec = joinpath(hexdir, name * ".json")
    if !isfile(spec)
        global nfail += 1
        push!(failures, basename(w))
        _emit(Dict(
            "kind" => "witness_replay", "system" => "hexagon",
            "input" => name, "witness" => basename(w),
            "replayed" => false,
            "checks" => Dict("spec_present" => false),
            "seconds" => 0.0))
        println("FAIL $name: no hex spec")
        continue
    end
    labels, unit, Nd, Ftab, _ = Solve.Verify.load_spec(spec)
    t = @elapsed rep = Witness.replay_hexagon(w, labels, unit, Nd, Ftab)
    ok = rep["replayed"] === true
    ok ? (global nok += 1) : (global nfail += 1; push!(failures, basename(w)))
    _emit(Dict("kind" => "witness_replay", "system" => "hexagon", "input" => name,
               "witness" => basename(w), "replayed" => ok, "checks" => rep["checks"],
               "seconds" => round(t, digits = 3)))
    println(rpad(name, 30), " replayed=", ok, "  $(round(t, digits=2))s")
    flush(stdout)
end

println("WITNESS REPLAY SWEEP: ok=$nok fail=$nfail")
isempty(failures) || (println("FAILURES: ", failures); exit(1))
