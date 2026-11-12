using JSON, Nemo
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"], "prototype", "jl", "src", "Exact.jl"))
using .Exact

input = JSON.parsefile(ARGS[1])
values = []
failures = []
cache = Dict{Any,Any}()
for (i,row) in enumerate(input["pairs"])
    candidate = row["candidate"]
    value = try
      if candidate === nothing
        nothing
    elseif haskey(candidate, "rat")
        Exact.serialize_qqbar(QQb(QQ(BigInt(candidate["rat"][1]), BigInt(candidate["rat"][2]))))
    else
        key = (Tuple(BigInt.(candidate["coeffs"])), candidate["re"], candidate["im"])
        get!(cache,key) do
            Exact.serialize_qqbar(Exact.qqbar_from(collect(key[1]), key[2], key[3]))
        end
      end
    catch error
        push!(failures, Dict("index"=>i-1,"error"=>sprint(showerror,error)))
        nothing
    end
    push!(values,value)
    if i % 100 == 0
        println(stderr, JSON.json(Dict("indexed"=>i,"total"=>length(input["pairs"])))); flush(stderr)
    end
end
for row in input["specs"]
    spec=row["spec"]
    for name in ("F","R")
        for key in keys(spec[name])
            spec[name][key]=values[spec[name][key]+1]
        end
    end
end
ispath(ARGS[2]) && error("output already exists")
open(ARGS[2],"w") do io
    JSON.print(io,Dict("values"=>values,"specs"=>input["specs"],"failures"=>failures))
end
