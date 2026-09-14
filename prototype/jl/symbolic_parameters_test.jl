using Test, Nemo
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")
using .SymbolicScalars
import .SymbolicOperators: evaluate

symbol(s)=Dict("symbol"=>s)
sadd(xs...)=Dict("add"=>collect(xs))
smul(xs...)=Dict("mul"=>collect(xs))
localop(j,p)=Dict("local"=>[j,p])
scaled(c,x)=Dict("scale"=>[c,x])
product(xs...)=Dict("product"=>collect(xs))
domain(names...)=Dict{String,Any}("field"=>"Q(zeta8)","parameters"=>Dict(s=>"real" for s in names))
const PAULIS=Dict("X"=>[[0,1],[1,0]],"Y"=>[[0,smul(-1,Dict("constant"=>"i"))],[Dict("constant"=>"i"),0]],"Z"=>[[1,0],[0,-1]])

function diagonal_problem(g=symbol("g"),h=symbol("h"))
    return Dict("spaces"=>Dict("q"=>Dict("operators"=>PAULIS)),"sites"=>["q"],"operators"=>Dict("H"=>0),
        "unknown"=>Dict("name"=>"Q","basis"=>[localop(0,"X"),localop(0,"Y")],"coefficient_domain"=>"real"),
        "relations"=>[Dict("left"=>scaled(c,Dict("anticommutator"=>["Q",localop(0,p)])),"right"=>0) for (c,p) in ((g,"X"),(h,"Y"))])
end

function in_branch(spec,branch,point)
    d=Domain(merge(spec,Dict("specialization"=>point)))
    return all(x->iszero(scalar(d,x)),branch["equal_conditions"]) &&
        all(x->!iszero(scalar(d,x)),branch["nonzero_conditions"])
end

@testset "Affine equations and exact open-cell feasibility" begin
    P=SymbolicScalars.SymbolicParameters
    @test P.feasible([(QQFieldElem[0,1],true),(QQFieldElem[0,-1],false)],1)===nothing
    @test P.feasible([(QQFieldElem[-1,1],false),(QQFieldElem[1,-1],false)],1)==QQFieldElem[1]
    @test P.feasible([(QQFieldElem[0,1],true),(QQFieldElem[1,-1],true)],1)==QQFieldElem[1//2]
    @test P.feasible([(QQFieldElem[-1,0,1],true),(QQFieldElem[0,1,-1],true)],2)!==nothing
    spec=domain("g","h");spec["equal"]=[sadd(symbol("g"),smul(-1,symbol("h")))]
    d=Domain(spec)
    @test scalar(d,symbol("g"))==scalar(d,symbol("h"))
    redundant=deepcopy(spec)
    redundant["equal"]=Any[redundant["equal"]...,smul(2,first(redundant["equal"]))]
    rd=Domain(redundant)
    @test scalar(rd,symbol("g"))==scalar(rd,symbol("h"))
    spec["specialization"]=Dict("g"=>3)
    @test scalar(Domain(spec),symbol("h"))==3
    spec["equal"]=[symbol("g")]
    @test_throws Nonresult Domain(spec)
    @test_throws Nonresult Domain(merge(domain("g"),Dict("equal"=>[symbol("g")],"nonzero"=>[symbol("g")])))
    excluded=Domain(merge(domain("g"),Dict("equal"=>[symbol("g")])))
    @test_throws Nonresult scalar(excluded,Dict("inv"=>symbol("g")))
    @test_throws Nonresult Domain(merge(domain("g"),Dict("equal"=>[Dict("pow"=>[symbol("g"),2])])))
    complex_spec=domain("g");complex_spec["parameters"]["w"]="complex"
    complex_spec["equal"]=[sadd(symbol("w"),smul(-1,symbol("g")))]
    cd=Domain(complex_spec)
    @test scalar(cd,symbol("w"))==scalar(cd,symbol("g"))
end

@testset "Complete intersecting rank-jump strata" begin
    spec=domain("g","h")
    request=Dict{String,Any}("operation"=>"solve","domain"=>spec,"problem"=>diagonal_problem(),"branches"=>"affine","budgets"=>Dict("branches"=>128))
    result=evaluate(request)
    @test result["coverage"]=="complete_in_input_domain"
    @test length(result["branches"])==4
    @test sort([b["result"]["operator_freedom_dimension"] for b in result["branches"]])==[0,1,1,2]
    for g in -1:1,h in -1:1
        branch=only([b for b in result["branches"] if in_branch(spec,b,Dict("g"=>g,"h"=>h))])
        @test branch["result"]["coefficient_nullity"]==iszero(g)+iszero(h)
        d=Domain(merge(spec,Dict("specialization"=>Dict("g"=>g,"h"=>h))))
        for v in branch["result"]["coefficient_directions"]
            @test iszero(g*scalar(d,v[1])) && iszero(h*scalar(d,v[2]))
        end
    end
    shifted=deepcopy(request)
    shifted["problem"]=diagonal_problem(sadd(symbol("g"),symbol("h"),-1),sadd(symbol("g"),smul(-1,symbol("h"))))
    moved=evaluate(shifted)
    @test moved["coverage"]=="complete_in_input_domain"
    @test length(moved["branches"])==4
    midpoint=Dict("rational"=>[1,2])
    @test only(b for b in moved["branches"] if in_branch(spec,b,Dict("g"=>midpoint,"h"=>midpoint)))["result"]["coefficient_nullity"]==2
    excluded=deepcopy(request);excluded["domain"]["nonzero"]=[symbol("g")]
    @test length(evaluate(excluded)["branches"])==2
    nonlinear=deepcopy(request)
    nonlinear["problem"]=diagonal_problem(sadd(Dict("pow"=>[symbol("g"),2]),Dict("pow"=>[symbol("h"),2])),1)
    open=evaluate(nonlinear)
    @test open["coverage"]=="unresolved"
    @test !isempty(open["unresolved_exceptional_loci"])
    tiny=deepcopy(request);tiny["budgets"]["branches"]=1
    stopped=evaluate(tiny)
    @test stopped["coverage"]=="unresolved"
    @test stopped["stop"]["status"]=="resource_limit"
    @test length(stopped["pending_domains"])==2
    events=[]
    @test evaluate(request;observer=e->push!(events,e))==evaluate(request;observer=_->error("observer"))
    @test any(e->e["phase"]=="affine_strata",events)
end

@testset "XYZ Bell projectors and all 75 ordering cells" begin
    spec=domain("Jx","Jy","Jz")
    d=Domain(spec)
    jx,jy,jz=[scalar(d,symbol(n)) for n in ("Jx","Jy","Jz")]
    expected=[jx-jy+jz,-jx+jy+jz,jx+jy-jz,-jx-jy-jz]
    F=d.fractions
    X=map(F,[0 1;1 0]);Y=[F(0) -F(d.zeta^2);F(d.zeta^2) F(0)];Z=map(F,[1 0;0 -1])
    H=Ref(jx).*kron(X,X)+Ref(jy).*kron(Y,Y)+Ref(jz).*kron(Z,Z)
    bell=map(F,[1 1 0 0;0 0 1 1;0 0 1 -1;1 -1 0 0])
    @test H*bell==bell*[i==j ? expected[i] : zero(F) for i in 1:4,j in 1:4]
    @test bell*transpose(bell)==[F(i==j ? 2 : 0) for i in 1:4,j in 1:4]
    request=Dict{String,Any}("operation"=>"stabilizers","ordering"=>"affine","domain"=>spec,"budgets"=>Dict("branches"=>128),
        "problem"=>Dict("spaces"=>Dict("q"=>Dict("operators"=>PAULIS)),"sites"=>["q","q"],"operators"=>Dict("H"=>Dict("sum"=>
        [scaled(symbol(c),product(localop(0,p),localop(1,p))) for (c,p) in (("Jx","X"),("Jy","Y"),("Jz","Z"))]))))
    result=evaluate(request)
    @test result["status"]=="complete_stabilizer_spectrum"
    order=result["minimization"]
    @test order["status"]=="complete"
    @test order["total_orderings"]=="75"
    @test order["infeasible_orderings"]==0
    branches=order["branches"]
    @test [count(b->length(b["levels"])==k,branches) for k in 1:4]==[1,14,36,24]
    keys=Set{Tuple}()
    for branch in branches
        point=branch["witness"]
        at=Domain(merge(spec,Dict("specialization"=>point)))
        energies=[scalar(at,encode(d,e)) for e in expected]
        sorted=sort!(unique(energies);by=x->SymbolicOperators.SymbolicPaulis.rational_constant(at,x))
        @test length(sorted)==length(branch["levels"])
        @test all(x->iszero(scalar(at,x)),branch["equal_conditions"])
        @test all(x->SymbolicOperators.SymbolicPaulis.rational_constant(at,scalar(at,x))>0,branch["positive_conditions"])
        @test scalar(at,branch["ground_energy"])==first(sorted)
        @test parse(Int,branch["ground_multiplicity"])==count(==(first(sorted)),energies)
        if length(sorted)>1
            @test scalar(at,only(branch["gap"]["minimum_of"]))==sorted[2]-sorted[1]
        else
            @test branch["gap"]["status"]=="no_excited_level"
        end
        key=Tuple(Tuple(sort([findfirst(==(scalar(d,e)),expected) for e in level["coincident_energies"]])) for level in branch["levels"])
        push!(keys,key)
    end
    # Surjective assignments enumerate ordered set partitions independently of
    # the production insertion recursion. The invertible Bell energy map makes
    # every assignment realizable after subtracting the mean energy.
    oracle=Set{Tuple}()
    for k in 1:4,assignment in Iterators.product((1:k for _ in 1:4)...)
        length(unique(assignment))==k || continue
        push!(oracle,Tuple(Tuple(findall(==(group),collect(assignment))) for group in 1:k))
    end
    @test keys==oracle
    restricted=deepcopy(request);restricted["domain"]["equal"]=[sadd(symbol("Jx"),smul(-1,symbol("Jy"))),sadd(symbol("Jy"),smul(-1,symbol("Jz")))]
    @test length(evaluate(restricted)["minimization"]["branches"])==3
    tiny=deepcopy(request);tiny["budgets"]["branches"]=1
    stopped=evaluate(tiny)
    @test stopped["status"]=="complete_stabilizer_spectrum"
    @test stopped["minimization"]["status"]=="resource_limit"
    @test stopped["minimization"]["total_orderings"]=="75"
    @test stopped["minimization"]["considered_orderings"]==0
    shifted=Dict(e+3=>big(1) for e in expected)
    d.limits["branches"]=128
    @test SymbolicOperators.SymbolicPaulis.minimize_affine(d,shifted,big(4))["status"]=="complete"
end
