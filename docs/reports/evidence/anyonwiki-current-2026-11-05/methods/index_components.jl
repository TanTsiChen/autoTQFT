using JSON,Nemo
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/Exact.jl"))
using .Exact

base=JSON.parsefile(ARGS[1]); rows=JSON.parsefile(ARGS[2]); output=ARGS[3]
cache=Dict{Any,Any}(); vals=base["values"]; failures=[]
function from_candidate(candidate)
    key=JSON.json(candidate)
    get!(cache,key) do
        if haskey(candidate,"rat")
            return QQb(QQ(BigInt(candidate["rat"][1]),BigInt(candidate["rat"][2])))
        end
        return Exact.qqbar_from(BigInt.(candidate["coeffs"]),candidate["re"],candidate["im"])
    end
end
ii=sqrt(QQb(-1))
for (j,row) in enumerate(rows)
    row["complete"] || continue
    try
        re=from_candidate(row["real_candidate"]); im=from_candidate(row["imag_candidate"])
        iszero(imag(re)) && iszero(imag(im)) || error("component candidate is not real")
        vals[row["index"]+1]=Exact.serialize_qqbar(re+ii*im)
    catch error
        push!(failures,Dict("index"=>row["index"],"error"=>sprint(showerror,error)))
    end
    if j%50==0
        println(JSON.json(Dict("indexed"=>j,"total"=>length(rows),"failures"=>length(failures))));flush(stdout)
    end
end
ispath(output) && error("output already exists")
open(output,"w") do io
    JSON.print(io,Dict("values"=>vals,"specs"=>[],"failures"=>failures))
end
