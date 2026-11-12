#!/usr/bin/env julia
# Complete-parent properties and exact local recoupling. No category-name rules.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify, Nemo

const QB = Verify.QQBAR

function main()
    length(ARGS) == 2 || error("usage: category_braid.jl SPEC REQUEST")
    progress(event) = (println(stderr, Verify.SpecIO.canonical_json(Dict(
        string(k)=>v for (k,v) in pairs(event)))); flush(stderr))
    doc = Verify.SpecIO.load_spec_document(ARGS[1])
    request = Verify.SpecIO.load_spec_document(ARGS[2])
    decoder = Verify.SpecIO.ExactValueDecoder(get(doc, "coefficient_field", nothing))
    scalar = doc["indexing"] == "scalar@v1"
    loaded = scalar ? Verify.SpecIO._load_spec_v3_scalar_envelope(
        ARGS[1]; document=doc, progress=progress, native_field=false) :
        Verify._load_matrix_spec_envelope(ARGS[1]; document=doc, progress=progress,
            decoder=decoder, native_field=false, read_only=true)
    labels, unit, N, F, R = loaded.data
    if scalar
        F = Dict(k=>Dict((1,1,1,1)=>v) for (k,v) in F)
        R = Dict(k=>Dict((1,1)=>v) for (k,v) in R)
    end
    decode(v) = Verify.SpecIO.decode_exact_value!(decoder, v)
    n(a,b,c) = get(N,(a,b,c),0)
    gram = Dict{NTuple{3,String},MatElem}()
    if get(request,"gram",nothing) === nothing
        # An identity metric is a proposed witness, checked on EVERY F/R below.
        for ((a,b,c),m) in N
            m > 0 && (gram[(a,b,c)] = identity_matrix(QB,m))
        end
    else
        for (key,rows) in request["gram"]
            parts = split(key,"|"); length(parts)==3 || error("invalid metric channel")
            channel = NTuple{3,String}(parts); m = get(N,channel,0)
            m > 0 && length(rows)==m && all(length(row)==m for row in rows) || error("invalid metric shape")
            gram[channel] = matrix(QB,[decode(rows[i][j]) for i in 1:m,j in 1:m])
        end
    end
    checks = verify_category_structures_v2(labels,unit,N,F,R; gram=gram,progress=progress)
    output = Dict{String,Any}("properties"=>Dict(name=>Dict("outcome"=>string(v[1]),
        "reason"=>v[2],"data"=>length(v)>2 ? v[3] : nothing) for (name,v) in checks),
        "sectors"=>Any[],"fibonacci_objects"=>Any[],
        "pointed"=>all(sum(n(a,b,c) for c in labels)==1 for a in labels,b in labels))
    if checks["metric"][1] != :PROVED
        println(Verify.SpecIO.canonical_json(output)); return
    end
    function fentry(a,b,c,d,e,f,i,j,h,l)
        a==unit && return QB(e==b && f==d && j==h)
        b==unit && return QB(e==a && f==c && j==l)
        c==unit && return QB(e==d && f==b && i==l)
        F[(a,b,c,d,e,f)][(i,j,h,l)]
    end
    rentry(a,b,c,i,j) = a==unit || b==unit ? QB(i==j) : R[(a,b,c)][(i,j)]
    bases(a,b,c,d) = ([(e,i,j) for e in labels for i in 1:n(a,b,e) for j in 1:n(e,c,d)],
                      [(f,h,l) for f in labels for h in 1:n(b,c,f) for l in 1:n(a,f,d)])
    # scientific-ref:Freedman_Larsen_Wang_Fibonacci_density@math_0103200v1
    # Match the entire two-object subcategory, in arbitrary vertex gauge.
    # This is stronger than matching N, a twist, or a selected B3 image.
    z = Nemo.root_of_unity(QB,10)
    for a in labels
        a==unit && continue
        all(n(a,a,c)==Int(c==unit || c==a) for c in labels) || continue
        p=fentry(a,a,a,a,unit,unit,1,1,1,1)
        q=fentry(a,a,a,a,unit,a,1,1,1,1)
        s=fentry(a,a,a,a,a,unit,1,1,1,1)
        fentry(a,a,a,unit,a,a,1,1,1,1)==1 || continue
        fentry(a,a,a,a,a,a,1,1,1,1)==-p && p*p+p==1 &&
            is_real(p) && p>0 && q*s==p || continue
        chirality = findfirst(sign -> rentry(a,a,unit,1,1)==z^(6*sign) &&
                                      rentry(a,a,a,1,1)==z^(3*sign), [1,-1])
        chirality === nothing && continue
        push!(output["fibonacci_objects"],Dict("anyon"=>a,"mirror"=>chirality==2,
            "checked"=>"closed two-object N and every nonunit F/R coordinate"))
    end
    cap = request["max_conductor"]
    cap isa Integer && !(cap isa Bool) && cap>=1 || error("positive conductor search bound required")
    selected=request["sectors"]
    for (ordinal,item) in enumerate(selected)
        a,t=item["anyon"],item["total"]
        a in labels && t in labels || error("unknown local charge")
        left,right=bases(a,a,a,t); d=length(left)
        d>0 && d==length(right) || error("empty or unequal fusion bases")
        progress((stage="braid_sector",state="STARTED",ordinal=ordinal,total=length(selected),dimension=d))
        f=matrix(QB,[fentry(a,a,a,t,e,g,i,j,h,l) for (e,i,j) in left,(g,h,l) in right])
        exchange(basis)=matrix(QB,[e==g && j==l ? rentry(a,a,e,i,h) : QB(0)
                                   for (e,i,j) in basis,(g,h,l) in basis])
        gs=[exchange(left),f*exchange(right)*inv(f)]
        h=matrix(QB,[e==g ? gram[(a,a,e)][i,h]*gram[(e,a,t)][j,l] : QB(0)
                      for (e,i,j) in left,(g,h,l) in left])
        # Spanning-forest diagonal gauge: no assumed family or orthonormal basis.
        # It often removes radicals introduced only by normalization of vertices.
        weights=fill(QB(0),d)
        for start in 1:d
            !iszero(weights[start]) && continue
            weights[start]=QB(1); queue=[start]; cursor=1
            while cursor<=length(queue)
                i=queue[cursor]; cursor+=1
                for j in 1:d
                    iszero(weights[j]) || continue
                    k=findfirst(g -> !iszero(g[i,j]) || !iszero(g[j,i]),gs)
                    k===nothing && continue
                    g=gs[k]
                    weights[j]=!iszero(g[i,j]) ? weights[i]/g[i,j] : weights[i]*g[j,i]
                    push!(queue,j)
                end
            end
        end
        changed=[matrix(QB,[g[i,j]*weights[j]/weights[i] for i in 1:d,j in 1:d]) for g in gs]
        metric=matrix(QB,[conj(weights[i])*h[i,j]*weights[j] for i in 1:d,j in 1:d])
        # The field recognizer proves each image exactly. A bounded miss abstains.
        values=unique(vcat([collect(g)[:] for g in changed]...,collect(metric)[:]))
        home=Verify.CoefficientFields.cyclotomic_home(values;max_conductor=cap,progress=progress)
        row=Dict{String,Any}("anyon"=>a,"total"=>t,"dimension"=>d,
            "basis"=>[[e,i-1,j-1] for (e,i,j) in left],"right_basis"=>[[e,i-1,j-1] for (e,i,j) in right],
            "diagonal_basis_change"=>[Verify.Exact.serialize_qqbar(v) for v in weights])
        if home===nothing
            row["status"]="unsupported_coefficient_field"
            row["reason"]="exact normalized coordinates not found within declared conductor search"
        else
            conductor,K,root,images=home
            function coordinates(v)
                if is_rational(v)
                    pair=Verify.Exact.serialize_qqbar(v)["rat"]
                    return [string(pair[1])*"/"*string(pair[2])]
                end
                x=images[v]
                [string(numerator(coeff(x,i)))*"/"*string(denominator(coeff(x,i))) for i in 0:degree(K)-1]
            end
            encode(g)=[[coordinates(g[i,j]) for j in 1:ncols(g)] for i in 1:nrows(g)]
            row["status"]="derived"
            row["representation"]=Dict("conductor"=>conductor,"generators"=>[encode(g) for g in changed],
                                         "gram"=>encode(metric))
        end
        push!(output["sectors"],row)
        progress((stage="braid_sector",state="RETURNED",ordinal=ordinal,total=length(selected),dimension=d))
    end
    println(Verify.SpecIO.canonical_json(output))
end

main()
