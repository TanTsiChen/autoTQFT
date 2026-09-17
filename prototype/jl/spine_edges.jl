#!/usr/bin/env julia
# spine_edges: ADR 0016 D4 -- coarser/adjacent relations as EDGES (never entry-merging), plus
# the residual-gauge order of every F-spine.
#
#   REVERSAL: the reverse braided category C^rev has c^rev_{X,Y} = (c_{Y,X})^{-1}, i.e.
#   R^rev{ab}_c = (R^{ba}_c)^{-1} with F unchanged -- an exact table transform.  Each R-spine's
#   representative is transformed, its D5 canonical key recomputed through the SAME Spine
#   machinery, and the edge {reverse_of -> <key>} recorded; a key with no spine yet is recorded
#   as reverse_absent (catalogue-coverage information, not an error).  Self-reverse spines
#   (symmetric braidings) get the edge onto themselves.
#
#   RESIDUAL GAUGE (v2 vocabulary trivial | finite:<n> | unresolved): the number of distinct
#   slice solutions per labeled gauge class = the index |(L_supp + L_fix) / L_fix| of row
#   lattices of the gauge exponent matrix (L_fix = rows of the gauge-fixed pivot keys, L_supp =
#   rows of the F-support keys), computed exactly by Smith normal form.  Finite precisely when
#   the two lattices share their Q-span (the gauge fix kills all continuous freedom); a rank
#   mismatch is recorded as "unresolved", never guessed.  Validation targets: FR_4_1_0_3's
#   known uniform 4-fold residual; FR_2_1_0_1 trivial.
#
# Usage: julia --project=<env> spine_edges.jl [ring ...]      (default: every ring with spines)
# Env: KB_DIR, RESULTS_JSONL. Rows are legacy migration evidence only;
# The legacy Python edge writer is retired; these rows do not mutate the KB.
include(joinpath(@__DIR__, "src", "Spine.jl"))
import .Spine
import .Spine: Solve, GaugeClasses
import Nemo, JSON

const QQBAR = Nemo.QQBarField()

_prod_snf(M) = begin
    S = Nemo.snf(M)
    p = 1
    for i in 1:min(Nemo.nrows(S), Nemo.ncols(S))
        iszero(S[i, i]) || (p *= Int(S[i, i]))
    end
    p
end

"residual-gauge order of one F-support pattern; `nothing` when the lattice ranks disagree."
function residual_order(MF, fixed::Vector{Int}, support::Vector{Int})
    Lf = MF[fixed, :]
    Lb = vcat(Lf, MF[support, :])
    rf, rb = Nemo.rank(Lf), Nemo.rank(Lb)
    rf == rb || return nothing                             # continuous residual survives: unresolved
    cf, cb = _prod_snf(Lf), _prod_snf(Lb)
    cb == 0 && return nothing
    div(cf, cb)                                            # |(L_supp+L_fix)/L_fix| = cov(Lf)/cov(Lb)
end

function main(rings)
    kb = get(ENV, "KB_DIR", normpath(joinpath(@__DIR__, "..", "..", "kb")))
    spdir = joinpath(kb, "spine")
    spines = [JSON.parsefile(joinpath(spdir, fn)) for fn in sort(readdir(spdir)) if endswith(fn, ".json")]
    byring = Dict{String,Vector{Any}}()
    for s in spines
        push!(get!(byring, s["ring"], Any[]), s)
    end
    entryof = Dict{String,Any}()                           # representative entry id -> entry
    objdir = joinpath(kb, "objects")
    for fn in readdir(objdir)
        endswith(fn, ".json") || continue
        e = JSON.parsefile(joinpath(objdir, fn))
        entryof[e["id"]] = e
    end
    todo = isempty(rings) ? sort(collect(keys(byring))) : rings
    nrows = 0
    for ring in todo
        sps = get(byring, ring, Any[])
        isempty(sps) && continue
        fsp = [s for s in sps if s["level"] == "F"]
        raw_rsp = [s for s in sps if s["level"] == "R"]
        rsp = [
            s for s in raw_rsp
            if get(s, "equivalence_ruleset", "") ==
               GaugeClasses.JOINT_GAUGE_RULESET]
        nstale = length(raw_rsp) - length(rsp)
        nstale > 0 &&
            println(rpad(ring, 16), " quarantined $nstale stale R spines; remint required")
        isempty(fsp) && continue
        e0 = entryof[fsp[1]["representative"]]
        obj0 = Spine._obj(e0)
        labels = String.(obj0["labels"]); unit = String(obj0["unit"])
        Nd = Dict{Tuple{String,String,String},Int}()
        for t in obj0["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
        Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
        keys6 = Solve.pentagon_keys(labels, unit, Nc)
        MF = GaugeClasses.gauge_matrix(keys6, labels, unit, Nc)
        fixed = Solve.gauge_fixed_keys(keys6, labels, unit, Nc)
        auts = Spine.ring_automorphisms(labels, unit, Nd)
        kcF = Dict{Vector{Int},Any}()
        fval(F) = Nemo.QQBarFieldElem[get(F, k, QQBAR(0)) for k in keys6]
        # ---- residual gauge per F-spine (support from the representative's table) ----
        for s in fsp
            F = Spine._table(Spine._obj(entryof[s["representative"]])["F"], Val(6))
            vals = fval(F)
            support = Int[i for (i, v) in enumerate(vals) if !iszero(v)]
            n = isempty(keys6) ? 1 : residual_order(MF, fixed, support)
            Spine._emit(Dict("kind" => "spine_residual", "spine_id" => s["spine_id"],
                             "residual_gauge" => n === nothing ? "unresolved" :
                                                 n == 1 ? "trivial" : "finite:$n"))
            nrows += 1
        end
        # ---- reversal edges per R-spine ----
        isempty(rsp) && continue
        non = [x for x in labels if x != unit]
        rkeys = NTuple{3,String}[(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
        commutative = all(get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0)
                          for a in labels, b in labels, c in labels)
        (commutative && !isempty(rkeys)) || continue
        MJ = GaugeClasses.joint_gauge_matrix(
            keys6, rkeys, labels, unit, Nc)
        kcJ = Dict{Vector{Int},Any}()
        parent_canon = Dict{String,String}()               # parent spine id -> its canonical F key part
        for s in fsp
            F = Spine._table(Spine._obj(entryof[s["representative"]])["F"], Val(6))
            sig = Spine._signature(fval(F), MF, kcF)
            rel = [(σ, Spine._signature(fval(GaugeClasses.relabel_table(F, keys6, σ)), MF, kcF))
                   for σ in auts]
            parent_canon[s["spine_id"]] = Spine._canon_sig(sig, rel)
        end
        known = Dict(s["spine_id"] => true for s in rsp)
        for s in rsp
            e = entryof[s["representative"]]
            obj = Spine._obj(e)
            # solver-lane children are NORMALIZED (R + parent ref, no F copy): resolve F
            # through the parent entry; corpus cat entries carry their own F.
            F = if haskey(obj, "F") && !isempty(obj["F"])
                Spine._table(obj["F"], Val(6))
            else
                pid = get(e, "parent_id", get(e, "parent", nothing))
                pid === nothing && continue
                Spine._table(Spine._obj(entryof[pid])["F"], Val(6))
            end
            R = Spine._table(get(obj, "R", Dict{String,Any}()), Val(3))
            Rrev = Dict{NTuple{3,String},Nemo.QQBarFieldElem}()
            degen = false
            for k in rkeys
                v = get(R, (k[2], k[1], k[3]), QQBAR(0))
                iszero(v) && (degen = true; break)
                Rrev[k] = inv(v)
            end
            degen && continue                              # degenerate stored R: no reverse edge
            jv = vcat(fval(F), Nemo.QQBarFieldElem[Rrev[k] for k in rkeys])
            jsig = Spine._signature(jv, MJ, kcJ)
            jrel = [(σ, begin
                        Fp = GaugeClasses.relabel_table(F, keys6, σ)
                        Rp = GaugeClasses.relabel_r_table(Rrev, rkeys, σ)
                        Spine._signature(vcat(Nemo.QQBarFieldElem[get(Fp, k, QQBAR(0)) for k in keys6],
                                              Nemo.QQBarFieldElem[get(Rp, k, QQBAR(0)) for k in rkeys]), MJ, kcJ)
                    end) for σ in auts]
            jcanon = Spine._canon_sig(jsig, jrel)
            target = Spine._sid([obj0["N"], parent_canon[s["parent_spine"]], jcanon])
            Spine._emit(Dict("kind" => "spine_edge", "spine_id" => s["spine_id"],
                             "edge" => "reverse_of", "other" => target,
                             "other_present" => haskey(known, target)))
            nrows += 1
        end
        Spine._emit(Dict("kind" => "edges_ring_done", "ring" => ring))   # driver resume marker
        println(rpad(ring, 16), " edges+residuals emitted")
        flush(stdout)
    end
    println("SPINE EDGES DONE: $nrows rows")
end

main(String.(ARGS))
