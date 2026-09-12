println(stderr, "{\"phase\":\"packages_start\"}")
flush(stderr)
using JSON
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")

function emit(event)
    println(stderr,JSON.json(event))
    flush(stderr)
end
emit(Dict("phase"=>"packages_return","julia_version"=>string(VERSION)))

result = try
    request = JSON.parsefile("request.json")
    SymbolicOperators.evaluate(request;observer=emit)
catch e
    status = e isa ArgumentError || e isa KeyError ? "invalid_input" : "implementation_failure"
    emit(Dict("phase"=>"algebra_failure","status"=>status))
    Dict("status"=>status,"reason"=>sprint(showerror,e),"coverage"=>"not_established")
end
open(joinpath(ENV["RESEARCH_OUTPUT"],"result.json"),"w") do io
    JSON.print(io,result)
end
