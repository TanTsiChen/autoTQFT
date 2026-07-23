#!/usr/bin/env julia
# v2_checker_test: the D3.2 embedding regression + mutation rejections (Julia lane, manual;
# the python gate stays julia-free).  For each v1 spec argument:
#   1. scalar verdict (verify_fusion_category) computed as the reference;
#   2. the spec is lifted to spec@v2 (all-indices-1 -- the trivial embedding; the
#      CONTRACT owner of the lift is python db_schema.spec_to_v2, duplicated here only
#      as the two-line test fixture generator) and verify_fusion_category_v2 must agree;
#   3. one value perturbed  -> v2 must DISPROVE (pentagon or M1);
#   4. one entry dropped    -> v2 must INPUT_INCOMPLETE.
# Usage: julia --project=<env> v2_checker_test.jl <v1-spec.json> ...
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

function lift_v1(path, out)
    j = JSON.parsefile(path)
    j["schema"] = "spec@v2"
    j["F"] = Dict(k * "|1|1|1|1" => v for (k, v) in j["F"])
    j["R"] = Dict(k * "|1|1" => v for (k, v) in get(j, "R", Dict()))
    open(out, "w") do fh; JSON.print(fh, j); end
    j
end

fails = 0
for path in ARGS
    if endswith(path, ".v2.json") || occursin("mult_control", path)
        # direct spec@v2 positive (the genuine-N=2 control): must PROVE as-is
        got = Verify.verify_fusion_category_v2(path)
        println(rpad(basename(path), 30), " matrix=", got[1],
                got[1] == :PROVED ? "  (genuine-multiplicity positive)" : "  UNEXPECTED")
        global fails += got[1] == :PROVED ? 0 : 1
        continue
    end
    ref = Verify.verify_fusion_category(path)
    dir = mktempdir()
    v2p = joinpath(dir, "lift.json")
    j = lift_v1(path, v2p)
    got = Verify.verify_fusion_category_v2(v2p)
    ok = got[1] == ref[1]
    println(rpad(basename(path), 30), " scalar=", ref[1], " matrix=", got[1], ok ? "  MATCH" : "  MISMATCH!")
    global fails += ok ? 0 : 1
    if ref[1] == :PROVED && !isempty(j["F"])
        k1 = first(sort(collect(keys(j["F"]))))
        mut = deepcopy(j)
        v = mut["F"][k1]
        mut["F"][k1] = haskey(v, "rat") ? Dict("rat" => [v["rat"][1] + 3 * v["rat"][2], v["rat"][2]]) :
                                          Dict("rat" => [3, 1])
        mp = joinpath(dir, "mut.json")
        open(mp, "w") do fh; JSON.print(fh, mut); end
        mv = Verify.verify_fusion_category_v2(mp)
        println("  perturbed  -> ", mv[1], mv[1] == :DISPROVED ? "  (rejected, good)" : "  UNEXPECTED")
        global fails += mv[1] == :DISPROVED ? 0 : 1
        dropped = deepcopy(j)
        delete!(dropped["F"], k1)
        dp = joinpath(dir, "drop.json")
        open(dp, "w") do fh; JSON.print(fh, dropped); end
        dv = Verify.verify_fusion_category_v2(dp)
        println("  dropped    -> ", dv[1], dv[1] == :INPUT_INCOMPLETE ? "  (incomplete, good)" : "  UNEXPECTED")
        global fails += dv[1] == :INPUT_INCOMPLETE ? 0 : 1
    end
end
println(fails == 0 ? "V2 CHECKER TESTS PASS" : "V2 CHECKER TESTS FAIL ($fails)")
exit(fails == 0 ? 0 : 1)
