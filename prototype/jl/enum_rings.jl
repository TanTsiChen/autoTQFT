#!/usr/bin/env julia
# L0 enumerator driver (task #46): enumerate all mult-free based rings of each rank in a range,
# rung-0 certify EVERY emitted ring (propose/verify at layer 0 -- the enumerator is untrusted),
# and write a rings@v1 artifact per rank with a deterministic complete-run record.
# This driver has no durable partial-run/resume or independent exhaustion replayer.
# Usage: OUT=<dir> julia --project=<env> enum_rings.jl <lo-hi>
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Enumerate, .Verify
import JSON, SHA

function main(lo, hi)
    outdir = get(ENV, "OUT", ".")
    mkpath(outdir)
    for n in lo:hi
        t = @elapsed (rings, cert) = Enumerate.enumerate_rings(n)
        # rung-0 gate on every emitted ring: the checker, not the enumerator, issues validity
        rows = Vector{Dict{String,Any}}()
        list_encodings = String[]
        nbad = 0
        for (dual, Nd, aut) in rings
            labels = [string(i) for i in 1:n]
            Nds = Dict{Tuple{String,String,String},Int}()
            for ((a, b, c), v) in Nd
                Nds[(string(a), string(b), string(c))] = v
            end
            r = Verify.verify_based_ring(labels, "1", Nds)
            r[1] == :PROVED || (nbad += 1; println("  RUNG-0 REJECT: ", r); continue)
            key = Enumerate.canonical_key(n, dual, Nd)
            entries = sort(collect(Nd))
            push!(rows, Dict("rank" => n, "dual" => dual, "aut_order" => aut,
                             "canonical_cellvec" => Int.(key[2]), "pair_count" => key[1],
                             "N" => [Any[string(a), string(b), string(c), v]
                                     for ((a, b, c), v) in entries]))
            push!(list_encodings, join([
                "rank=" * string(n),
                "dual=" * join(dual, ","),
                "aut=" * string(aut),
                "pair_count=" * string(key[1]),
                "cellvec=" * join(Int.(key[2]), ","),
                "N=" * join(
                    [join((a, b, c, v), ",") for ((a, b, c), v) in entries],
                    ";"),
            ], "|"))
        end
        nbad == 0 || error(
            "enumerator emitted $nbad rung-0-invalid candidates; refusing artifact")
        doc = Dict("schema" => "rings@v1", "rank" => n, "count" => length(rows),
                   "rung0_rejects" => nbad, "rings" => rows,
                   "certificate" => Dict(
                       "ruleset" => "enum@v1 (duality layouts, Frobenius-orbit cells, "
                                    * "determined-associativity pruning, Stab(*) leaf canonicity)",
                       "claim_grade" => "DETERMINISTIC_COMPLETE_RUN_RECORD",
                       "enumeration_finished" => true,
                       "all_emitted_rung0_proved" => true,
                       "durable_partial_resume" => false,
                       "independent_exhaustion_replay" => false,
                       "per_layout" => cert,
                       "seconds" => round(t, digits = 2),
                       "list_sha256_encoding" => "enum-ring-list-lines@v1",
                       "list_sha256" => bytes2hex(
                           SHA.sha256(join(list_encodings, "\n")))))
        p = joinpath(outdir, "rings_rank$(n).json")
        open(p, "w") do fh; JSON.print(fh, doc); end
        println("rank $n: $(length(rows)) rings ($(nbad) rung-0 rejects) in $(round(t, digits=2))s -> $(basename(p))")
        flush(stdout)
    end
end

lo, hi = parse.(Int, split(get(ARGS, 1, "1-4"), "-"))
main(lo, hi)
