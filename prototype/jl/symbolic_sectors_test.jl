using Test, Nemo
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")
using .SymbolicScalars
import .SymbolicOperators: evaluate

loc(j,p)=Dict("local"=>[j,p])
product(xs...)=Dict("product"=>collect(xs))
scale(c,x)=Dict("scale"=>[c,x])
const PAULIS=Dict("X"=>[[0,1],[1,0]],"Y"=>[[0,Dict("mul"=>[-1,Dict("constant"=>"i")])],[Dict("constant"=>"i"),0]],"Z"=>[[1,0],[0,-1]])

function chain(n)
    terms=Any[]
    for j in 0:n-2,p in ("X","Y","Z")
        coefficient=p=="Z" ? 2*j+1 : Dict("mul"=>[j+1,Dict("symbol"=>"g")])
        push!(terms,scale(coefficient,product(loc(j,p),loc(j+1,p))))
    end
    return Dict{String,Any}("operation"=>"decompose",
        "domain"=>Dict("field"=>"Q(zeta8)","parameters"=>Dict("g"=>"real")),
        "problem"=>Dict("spaces"=>Dict("q"=>Dict("operators"=>PAULIS)),"sites"=>fill("q",n),
            "operators"=>Dict("H"=>Dict("sum"=>terms))),
        "decomposition"=>Dict("charge"=>Dict("sum"=>[loc(j,"Z") for j in 0:n-1]),
            "sectors"=>Any[Dict("label"=>n-2*k,"map"=>[
                [Int(row==column) for column in 0:2^n-1 if count_ones(column)==k] for row in 0:2^n-1]) for k in 0:n]))
end

@testset "Complete dense size is budgeted before machine-integer conversion" begin
    request=chain(2)
    # No large map or matrix is constructed: the finite representation itself
    # exceeds the declared row budget, including beyond machine-integer sizes.
    for n in (32,64)
        request["problem"]["sites"]=fill("q",n)
        result=evaluate(request)
        @test result["status"]=="resource_limit"
        @test occursin("complete dense representation",result["reason"])
    end
end

@testset "Magnetization selection rule and complete XXZ decomposition" begin
    for n in (2,4)
        request=chain(n)
        events=Any[]
        result=evaluate(request;observer=e->push!(events,e))
        @test result["status"]=="sector_decomposition_checked"
        @test result["coverage"]=="complete_physical_space"
        @test [s["dimension"] for s in result["sectors"]]==[binomial(n,k) for k in 0:n]
        @test all(c->c["holds"],result["checks"])
        d=Domain(request["domain"])
        g=scalar(d,Dict("symbol"=>"g"))
        H=fill(zero(d.fractions),2^n,2^n)
        for state in 0:2^n-1,j in 0:n-2
            b1,b2=(state>>(n-1-j))&1,(state>>(n-2-j))&1
            H[state+1,state+1]+=(2*j+1)*(-1)^(b1+b2)
            if b1!=b2
                H[xor(state,1<<(n-1-j),1<<(n-2-j))+1,state+1]+=2*(j+1)*g
            end
        end
        @test SymbolicOperators.matrix_expression(d,result["source_hamiltonian"])==H
        full=zero(H)
        for (k,s) in enumerate(result["sectors"])
            rows=[state+1 for state in 0:2^n-1 if count_ones(state)==k-1]
            V=SymbolicOperators.matrix_expression(d,s["map"])
            B=SymbolicOperators.matrix_expression(d,s["hamiltonian"])
            @test H[rows,rows]==B
            full+=V*B*transpose(V)
        end
        @test full==H
        @test evaluate(request;observer=_->error("observer"))==result
        @test any(e->e["phase"]=="sector_decomposition" && e["completed"]==e["total"],events)
        omitted=deepcopy(request);pop!(omitted["decomposition"]["sectors"])
        @test evaluate(omitted)["status"]=="sector_decomposition_not_established"
        duplicate=deepcopy(request);push!(duplicate["decomposition"]["sectors"],duplicate["decomposition"]["sectors"][1])
        @test evaluate(duplicate)["status"]=="sector_decomposition_not_established"
        wrong=deepcopy(request)
        for s in wrong["decomposition"]["sectors"]
            s["map"][[1,2]]=s["map"][[2,1]]
        end
        @test evaluate(wrong)["status"]=="sector_decomposition_not_established"
        broken=deepcopy(request);push!(broken["problem"]["operators"]["H"]["sum"],loc(0,"X"))
        @test evaluate(broken)["status"]=="sector_decomposition_not_established"
        tiny=deepcopy(request);tiny["budgets"]=Dict("products"=>1)
        @test evaluate(tiny)["status"]=="resource_limit"
    end
end
