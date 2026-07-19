# Class/orbit re-baseline: for every ring with solved candidates, partition into gauge classes
# (GaugeClasses kernel invariants) and -- where Aut is enumerable and classes few -- into
# fusion-ring-automorphism orbits (the corpus's counting semantics).
include(joinpath(ENV["AUTOTQFT"], "prototype/jl/src/Solve.jl"))
include(joinpath(ENV["AUTOTQFT"], "prototype/jl/src/GaugeClasses.jl"))
using .Solve, .GaugeClasses
import Nemo

function automorphisms(labels, unit, Nd)
    non = [x for x in labels if x != unit]
    perms = Vector{Dict{String,String}}()
    function rec(assigned, remaining)
        if remaining == 0
            push!(perms, copy(assigned)); return
        end
        a = non[length(assigned)]                          # next source label (assigned incl. unit)
        for b in non
            b in values(assigned) && continue
            assigned2 = copy(assigned); assigned2[a] = b
            rec(assigned2, remaining - 1)
        end
    end
    rec(Dict(unit => unit), length(non))
    # filter: must preserve N
    filter(perms) do sig
        all(get(Nd, (a, b, c), 0) == get(Nd, (sig[a], sig[b], sig[c]), 0)
            for a in labels, b in labels, c in labels)
    end
end

function main()
    dirs = split(ENV["DIRS"], ",")
    byring = Dict{String,Vector{String}}()
    for d in dirs, f in readdir(d)
        m = match(r"^(?:sv|solved)_(FR_[0-9_]+)_(\d+)\.json$", f)
        m === nothing && continue
        push!(get!(byring, m.captures[1], String[]), joinpath(d, f))
    end
    for ring in sort(collect(keys(byring)))
        files = sort(byring[ring])
        labels, unit, Nd, _, _ = Solve.Verify.load_spec(files[1])
        Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
        ks = Solve.pentagon_keys(labels, unit, Nc)
        tabs = [Solve.Verify.load_spec(f)[4] for f in files]
        t = @elapsed classes = GaugeClasses.classify_tables(tabs, ks, labels, unit, Nc)
        sizes = sort([length(c) for c in classes]; rev = true)
        autos = automorphisms(labels, unit, Nd)
        orbstr = "orbits=?"
        if length(classes) <= 24 && length(autos) > 1
            reps = [tabs[first(c)] for c in classes]
            ext = copy(reps)
            for sig in autos
                all(sig[a] == a for a in labels) && continue
                for r in reps
                    push!(ext, GaugeClasses.relabel_table(r, ks, sig))
                end
            end
            allcls = GaugeClasses.classify_tables(ext, ks, labels, unit, Nc)
            C = length(classes)
            parent = collect(1:C)
            find(x) = (while parent[x] != x; x = parent[x]; end; x)
            for cls in allcls
                base = [i for i in cls if i <= C]
                imgs = [mod1(i - C, C) for i in cls if i > C]
                isempty(base) && !isempty(imgs) && println("    ANOMALY: relabeled rep in no base class")
                for grp in (base, imgs), i in grp, j in grp
                    parent[find(i)] = find(j)
                end
                if !isempty(base) && !isempty(imgs)
                    for i in imgs; parent[find(i)] = find(base[1]); end
                end
            end
            orbstr = "orbits=" * string(length(Set(find(i) for i in 1:C)))
        elseif length(autos) == 1
            orbstr = "orbits=" * string(length(classes)) * " (Aut trivial)"
        end
        println(rpad(ring, 14), " n=", length(tabs), " classes=", length(classes),
                " sizes=", sizes, " |Aut|=", length(autos), " ", orbstr, "  $(round(t, digits=1))s")
        flush(stdout)
    end
    println("REBASELINE DONE")
end
main()
