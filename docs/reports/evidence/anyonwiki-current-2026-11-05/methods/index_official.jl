using JSON,Nemo
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/Exact.jl"))
using .Exact
const POLY=first(polynomial_ring(QQ,"x";cached=false))
const BALL=ArbField(256)
const TOL=BALL(QQ(1,BigInt(10)^50))
function decimal(s)
    parts=split(lowercase(s),'e');power=length(parts)==2 ? parse(Int,parts[2]) : 0
    parts=split(parts[1],'.');power-=length(parts)==2 ? length(parts[2]) : 0
    n=parse(BigInt,join(parts));power>=0 ? QQ(n*BigInt(10)^power) : QQ(n,BigInt(10)^(-power))
end
near(z,target)=abs(BALL(real(z))-BALL(decimal(target["re"])))<TOL && abs(BALL(imag(z))-BALL(decimal(target["im"])))<TOL
const ROOTS=Dict();const VALUES=Dict()
function source_value(identifier)
    get!(VALUES,identifier) do
        parts=split(identifier,"__");length(parts)==2 || error("invalid scalar identifier")
        coeffs=parse.(BigInt,split(parts[1],'_'));index=parse(Int,parts[2])
        roots=get!(ROOTS,parts[1]) do
            p=POLY(coeffs);degree(p)==length(coeffs)-1 || error("zero leading coefficient")
            is_irreducible(p) || error("reducible source polynomial")
            r=unique(Nemo.roots(QQb,p));length(r)==degree(p) || error("incomplete roots")
            tagged=[(z,iszero(imag(z))) for z in r]
            sort!(tagged;lt=(a,b)->a[2]!=b[2] ? a[2] :
                (Nemo.is_equal_real(a[1],b[1]) ? Nemo.is_less_imag(a[1],b[1]) : Nemo.is_less_real(a[1],b[1])))
            first.(tagged)
        end
        1<=index<=length(roots) || error("source root index out of range")
        roots[index]
    end
end
base=JSON.parsefile(ARGS[1]);proposals=JSON.parsefile(ARGS[2]);results=[]
for row in proposals["rows"]
    hits=[];errors=[]
    for candidate in row["candidates"]
        try
            value=source_value(candidate["qqb_id"])
            near(value,row["original"]) && push!(hits,(value,candidate))
        catch error
            push!(errors,Dict("qqb_id"=>candidate["qqb_id"],"detail"=>sprint(showerror,error)))
        end
    end
    values=unique(first.(hits));i=row["index"]
    if i<0
        isempty(values) || error("adverse source-proximity control passed")
        push!(results,Dict("index"=>i,"status"=>"EXPECTED_SOURCE_MISMATCH"));continue
    end
    if length(values)==1
        z=only(values)
        if base["values"][i+1]!==nothing
            v=base["values"][i+1]
            old=haskey(v,"rat") ? QQb(QQ(BigInt(v["rat"][1]),BigInt(v["rat"][2]))) :
                Exact.qqbar_from_root_index(BigInt.(v["coeffs"]),v["root_order"],v["root_index"])
            old==z || error("official control differs from the original exact candidate")
        end
        base["values"][i+1]=Exact.serialize_qqbar(z)
        push!(results,Dict("index"=>i,"status"=>"EXACT_CANDIDATE","source"=>last(first(hits)),"component_bound"=>"1e-50"))
    else
        row["control"] && error("positive exact-scalar control was not matched")
        push!(results,Dict("index"=>i,"status"=>"UNRESOLVED","matches"=>length(values),"errors"=>errors))
    end
    if length(results)%50==0 println(JSON.json(Dict("processed"=>length(results),"unrecognized"=>count(isnothing,base["values"]))));flush(stdout) end
end
ispath(ARGS[3]) && error("output already exists")
open(ARGS[3],"w") do io JSON.print(io,base) end
open(ARGS[4],"w") do io JSON.print(io,Dict("results"=>results,"controls"=>proposals["controls"],"source_commit"=>proposals["source_commit"])) end
println(JSON.json(Dict("unrecognized"=>count(isnothing,base["values"]),"root_polynomials"=>length(ROOTS))))
