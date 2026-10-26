#= Experimental two-channel generator search, with no supplied R values.

The braid relation supplies a finite projective seed list when available.
Exact univariate GCD restricts its nonzero scale; all remaining coherence is
left to the independent full verifier. A known complete coherent N/F is a
mathematical premise, not an assertion established by this experimental tool.
Uses existing exact QQBar decoding, not a global primitive-element ansatz.
=#
using JSON, Nemo
import Hecke
include(joinpath(abspath(ARGS[1]),"prototype/jl/src/Verify.jl"))
const Q = Verify.QQBAR
const start = time_ns()
event(phase; kwargs...) = begin
    println(JSON.json(Dict("phase"=>phase,"seconds"=>(time_ns()-start)/1e9,
                           (string(k)=>v for (k,v) in kwargs)...))); flush(stdout)
end

function search(input, generator, output)
    document=JSON.parsefile(input)
    isempty(document["R"]) || error("No supplied R is permitted")
    labels,unit,N,F,_=Verify.load_spec_v2(input)
    n(a,b,c)=get(N,(a,b,c),0)
    event("loaded_nf";rank=length(labels),max_multiplicity=maximum(values(N)))
    self=[c for c in labels if n(generator,generator,c)>0]
    length(self)==2 && all(n(generator,generator,c)==1 for c in self) ||
        error("This experiment requires two scalar self-channels")
    # A tensor-length-minimal generation plan is computed from N alone.
    heights=Dict(unit=>0,generator=>1); steps=Tuple{String,String,String}[]
    while length(heights)<length(labels)
        choices=[(heights[a]+heights[b],c,a,b) for c in labels for a in labels for b in labels
                 if !haskey(heights,c) && haskey(heights,a) && haskey(heights,b) && n(a,b,c)>0]
        isempty(choices) && error("Selected object does not generate")
        height,c,a,b=minimum(choices)
        heights[c]=height;push!(steps,(c,a,b))
    end
    blocks=Dict()
    function associator(a,b,c,d)
        get!(blocks,(a,b,c,d)) do
            left=[(e,i,j) for e in labels for i in 1:n(a,b,e) for j in 1:n(e,c,d)]
            right=[(f,k,l) for f in labels for k in 1:n(b,c,f) for l in 1:n(a,f,d)]
            function entry(e,i,j,f,k,l)
                a==unit && return Q(e==b && f==d && j==k)
                b==unit && return Q(e==a && f==c && j==l)
                c==unit && return Q(e==d && f==b && i==l)
                F[(a,b,c,d,e,f)][(i,j,k,l)]
            end
            A=matrix(Q,[entry(e,i,j,f,k,l) for (e,i,j) in left,(f,k,l) in right])
            (left,right,A,inv(A))
        end
    end
    P,t=polynomial_ring(Q,"t")
    ratio_gcd=zero(P)
    for d in labels
        any(n(generator,generator,e)*n(e,generator,d)>0 for e in labels) || continue
        left,right,A,Ainv=associator(generator,generator,generator,d)
        M=diagonal_matrix([e==self[1] ? one(P) : t for (e,i,j) in left])
        T=diagonal_matrix([f==self[1] ? one(P) : t for (f,k,l) in right])
        B=map(P,A)*T*map(P,Ainv)
        residual=M*B*M-B*M*B
        for p in residual
            ratio_gcd=gcd(ratio_gcd,p)
        end
    end
    degree(ratio_gcd)>0 || error("No finite projective constraint established")
    ratio_gcd=divexact(ratio_gcd,leading_coefficient(ratio_gcd))
    ratios=unique(Nemo.roots(Q,ratio_gcd))
    prod(t-r for r in ratios)==divexact(ratio_gcd,gcd(ratio_gcd,derivative(ratio_gcd))) ||
        error("Incomplete projective root extraction")
    event("projective_roots";count=length(ratios),degree=degree(ratio_gcd),steps=steps)
    candidates=Any[]; branches=Any[]
    for (branch,ratio) in enumerate(ratios)
        iszero(ratio) && continue
        R=Dict((generator,generator,self[1],1,1)=>t,
               (generator,generator,self[2],1,1)=>ratio*t)
        value(a,b,c,i,j)=(a==unit || b==unit) ? P(i==j) : R[(a,b,c,i,j)]
        braid(rows,cols,a,b)=matrix(P,[e==f && j==l ? value(a,b,e,i,k) : zero(P)
            for (e,i,j) in rows,(f,k,l) in cols])
        function composite(a,b,c,d,reverse)
            al,ar,A,Ainv=associator(c,a,b,d)
            bl,br,B,Binv=associator(a,b,c,d)
            cl,cr,C,Cinv=associator(a,c,b,d)
            if reverse
                forced=map(P,B)*braid(br,cr,b,c)*map(P,Cinv)*braid(cl,al,a,c)*map(P,A)
                return bl,ar,forced
            end
            forced=map(P,Ainv)*braid(al,cl,c,a)*map(P,C)*braid(cr,br,c,b)*map(P,Binv)
            ar,bl,forced
        end
        for (target,a,b) in steps
            for d in labels
                count=n(target,generator,d); count==0 && continue
                rows,cols,forced=composite(a,b,generator,d,true)
                for i in 1:count,j in 1:count
                    R[(target,generator,d,i,j)]=forced[
                        only(findall(==((target,1,i)),rows)),only(findall(==((target,1,j)),cols))]
                end
            end
        end
        for (target,a,b) in steps
            for c in labels
                c==unit && continue
                for d in labels
                    count=n(c,target,d); count==0 && continue
                    rows,cols,forced=composite(a,b,c,d,false)
                    for i in 1:count,j in 1:count
                        R[(c,target,d,i,j)]=forced[
                            only(findall(==((target,1,i)),rows)),only(findall(==((target,1,j)),cols))]
                    end
                end
            end
            event("reconstructed_target";branch=branch,target=target,coordinates=length(R))
        end
        expected=sum(n(a,b,c)^2 for a in labels for b in labels for c in labels if a!=unit && b!=unit)
        length(R)==expected || error("Incomplete R reconstruction")
        # Intersect necessary equations by exact univariate GCD. Nonzero
        # generator braiding permits removing powers of t, not other factors.
        # At most one remaining point is sent to full verification; further
        # search-side equations cannot create another point.
        constraint=zero(P); witnesses=Any[]
        for a in labels,b in labels,c in labels,d in labels
            unit in (a,b,c) && continue
            any(n(c,a,e)*n(e,b,d)>0 for e in labels) || continue
            rows,cols,forced=composite(a,b,c,d,false)
            D=matrix(P,[f==g && s==q ? value(c,f,d,i,j) : zero(P)
                       for (f,s,i) in rows,(g,q,j) in cols])
            residual=forced-D
            for i in 1:nrows(residual),j in 1:ncols(residual)
                p=residual[i,j]
                iszero(p) && continue
                previous=constraint
                constraint=gcd(constraint,p)
                while !iszero(constraint) && iszero(coeff(constraint,0))
                    constraint=divexact(constraint,t)
                end
                if previous!=constraint
                    push!(witnesses,Dict("coordinate"=>[a,b,c,d,i,j],
                        "coefficients"=>[Verify.Exact.serialize_qqbar(coeff(p,k)) for k in 0:degree(p)]))
                end
                degree(constraint)<=1 && break
            end
            !iszero(constraint) && degree(constraint)<=1 && break
        end
        iszero(constraint) && error("No scale constraint found; this method remains unresolved")
        scales=filter(!iszero,unique(Nemo.roots(Q,constraint)))
        monic=divexact(constraint,leading_coefficient(constraint))
        squarefree=divexact(monic,gcd(monic,derivative(monic)))
        prod((t-r for r in scales);init=one(P))==squarefree || error("Incomplete nonzero scale roots")
        record=Dict("ratio"=>Verify.Exact.serialize_qqbar(ratio),"scale_degree"=>degree(constraint),
                    "constraint"=>[Verify.Exact.serialize_qqbar(coeff(constraint,j)) for j in 0:degree(constraint)],
                    "witnesses"=>witnesses,"scale_count"=>length(scales))
        push!(branches,record)
        for scale in scales
            push!(candidates,Dict(join(key,"|")=>Verify.Exact.serialize_qqbar(evaluate(p,scale)) for (key,p) in R))
        end
        event("scale_candidates";branch=branch,degree=degree(constraint),nonzero_scales=length(scales),total=length(candidates))
    end
    ispath(output) && error("Output already exists")
    open(output,"w") do io
        JSON.print(io,Dict("scope"=>"unverified candidates from necessary equations only",
                          "generator"=>generator,"steps"=>steps,"branches"=>branches,"candidates"=>candidates,
                          "projective_constraint"=>[Verify.Exact.serialize_qqbar(coeff(ratio_gcd,k)) for k in 0:degree(ratio_gcd)]))
    end
    event("candidate_output";candidates=length(candidates),bytes=filesize(output))
end
if abspath(PROGRAM_FILE)==@__FILE__
    search(ARGS[2],ARGS[3],ARGS[4])
end
