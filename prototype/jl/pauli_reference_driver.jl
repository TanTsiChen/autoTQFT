using JSON
include("src/PauliAlgebra.jl")
using .PauliAlgebra

function reference(request)
    n=Int(request["qubits"])
    limit=parse(BigInt,request["max_sectors"])
    basis=CommutingBasis(n)
    rows=Any[]; remainder=Int[]
    # The caller supplies its deterministic coefficient-priority order.
    for (j,pair) in enumerate(request["paulis"])
        key=Tuple(parse(BigInt,x) for x in pair)
        if !all(g->commutes(key,g),basis.generators)
            push!(remainder,j-1)
        else
            character=adjoin!(basis,key)
            rank=length(basis.generators)
            if (big(1)<<rank)>limit
                return Dict("status"=>"resource_limit","reference_rank_lower_bound"=>rank,
                            "total_sectors_lower_bound"=>string(big(1)<<rank))
            end
            push!(rows,Dict("term"=>j-1,"mask"=>string(character.combination),"sign"=>character.sign))
        end
        if j%256==0 || j==length(request["paulis"])
            JSON.print(stderr,Dict("phase"=>"pauli_reference_terms","completed"=>j,"total"=>length(request["paulis"]))); println(stderr)
        end
    end
    return Dict("status"=>"complete","rank"=>length(basis.generators),
                "reference"=>rows,"remainder"=>remainder)
end

request=JSON.parsefile("request.json")
JSON.print(stderr,Dict("phase"=>"pauli_reference_start","terms"=>length(request["paulis"]))); println(stderr)
result=try
    reference(request)
catch
    JSON.print(stderr,Dict("phase"=>"pauli_reference_failure")); println(stderr)
    rethrow()
end
open(joinpath(ENV["RESEARCH_OUTPUT"],"result.json"),"w") do io
    JSON.print(io,result)
end
JSON.print(stderr,Dict("phase"=>"pauli_reference_return","status"=>result["status"])); println(stderr)
