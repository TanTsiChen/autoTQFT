# Small exact/adverse controls; optional held-out block comparison.
using Test
include("two_channel_search.jl")

function save(path, value)
    open(path,"w") do io
        JSON.print(io,value)
    end
    path
end

function fibonacci(gauged=false)
    phi=(1+sqrt(Q(5)))/2
    invphi=inv(phi); off=sqrt(invphi)
    keys=[("tau","1","1"),("tau","1","tau"),("tau","tau","1"),
          ("tau","tau","tau"),("1","tau","tau")]
    values=[invphi,off,off,-invphi,Q(1)]
    U(a,b,c)=a==b=="tau" ? Q(c=="1" ? 2 : 3) : Q(1)
    F=Dict()
    for ((d,e,f),v) in zip(keys,values)
        if gauged
            v*=U("tau","tau",e)*U(e,"tau",d)/(U("tau","tau",f)*U("tau",f,d))
        end
        F[join(("tau","tau","tau",d,e,f,1,1,1,1),"|")]=Verify.Exact.serialize_qqbar(v)
    end
    Dict("schema"=>"spec@v3","indexing"=>"multiplicity@v2","labels"=>["1","tau"],
        "unit"=>"1","multiplicity_free"=>true,"unrecognised"=>[],"F"=>F,"R"=>Dict(),
        "N"=>[["1","1","1",1],["1","tau","tau",1],["tau","1","tau",1],
              ["tau","tau","1",1],["tau","tau","tau",1]])
end

@testset "two-channel completion is not acceptance" begin
    mktempdir() do root
        answers=Any[]
        for gauged in (false,true)
            nf=fibonacci(gauged)
            input=save(joinpath(root,"nf.json"),nf)
            output=joinpath(root,"candidates-$(gauged).json")
            search(input,"tau",output)
            result=JSON.parsefile(output)
            # Stopping at a singleton scale is not full coherence: the equal
            # eigenvalue branch reaches R=1 and must fail the native verifier.
            @test length(result["candidates"])==3
            @test sum(b["scale_count"] for b in result["branches"])==3
            verdicts=Symbol[]
            for R in result["candidates"]
                @test length(R)==2
                verdict=first(Verify.verify_braided_v2(save(joinpath(root,"full.json"),merge(nf,Dict("R"=>R)))))
                push!(verdicts,verdict)
                x=Verify.rebuild_algnum(R["tau|tau|1|1|1"])
                y=Verify.rebuild_algnum(R["tau|tau|tau|1|1"])
                if verdict==:PROVED
                    @test x==y^2 && iszero(y^2+2/(1+sqrt(Q(5)))*y+1)
                else
                    @test verdict==:DISPROVED && x==y==1
                end
            end
            @test count(==(:PROVED),verdicts)==2 && count(==(:DISPROVED),verdicts)==1
            push!(answers,Set(JSON.json(r) for r in result["candidates"]))
            @test_throws ErrorException search(input,"unknown",joinpath(root,"refused.json"))
            @test_throws ErrorException search(save(input,merge(nf,Dict("R"=>first(result["candidates"])))),
                                               "tau",joinpath(root,"refused.json"))
            @test !ispath(joinpath(root,"refused.json"))
        end
        @test answers[1]==answers[2] # scalar self-braid survives vertex rescaling
        bad=fibonacci()
        bad["F"]["tau|tau|tau|tau|1|1|1|1|1|1"]=Dict("rat"=>[0,1])
        # The method has no scientific authority to reject this entire ring.
        for key in keys(bad["F"])
            bad["F"][key]=Dict("rat"=>[0,1])
        end
        @test_throws Exception search(save(joinpath(root,"singular.json"),bad),"tau",joinpath(root,"bad.json"))
        @test !ispath(joinpath(root,"bad.json"))
    end
end

if length(ARGS)==3
    # Both complete tables use the same retained F bases. This comparison
    # happens only after searching; the reference is never a search input.
    reference=JSON.parsefile(ARGS[2]); results=Any[]
    value(table,a,b,c,i,j)=Verify.rebuild_algnum(table[join((a,b,c,i,j),"|")])
    for (ordinal,R) in enumerate(JSON.parsefile(ARGS[3])["candidates"])
        same=true; opposite=true; entries=0
        for (a,b,c,m) in reference["N"]
            (iszero(m) || a==reference["unit"] || b==reference["unit"]) && continue
            candidate=matrix(Q,[value(R,a,b,c,i,j) for i in 1:m,j in 1:m])
            original=matrix(Q,[value(reference["R"],a,b,c,i,j) for i in 1:m,j in 1:m])
            swapped=matrix(Q,[value(reference["R"],b,a,c,i,j) for i in 1:m,j in 1:m])
            same &= candidate==original
            opposite &= candidate==inv(swapped) # not entrywise reciprocals
            entries+=m*m
        end
        push!(results,Dict("candidate"=>ordinal,"exact_coordinates"=>entries,
                           "same_as_original"=>same,"opposite_to_original"=>opposite))
    end
    @test count(r["same_as_original"] for r in results)==1
    @test count(r["opposite_to_original"] for r in results)==1
    println(JSON.json(Dict("heldout_comparisons"=>results)))
end
