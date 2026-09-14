using Test, Nemo
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")
using .SymbolicScalars, .SymbolicOperators
import .SymbolicOperators: evaluate

# Inject a typed indeterminate scalar at the arithmetic boundary. No such
# extension is accepted through the closed JSON input grammar.
struct IndeterminateScalar end
SymbolicScalars.scalar(::Domain,::IndeterminateScalar)=throw(Nonresult("unresolved","Injected indeterminate zero test."))

sym(name) = Dict("symbol"=>name)
con(value) = Dict("constant"=>value)
loc(j,name) = Dict("local"=>[j,name])
add(xs...) = Dict("sum"=>collect(xs))
mul(xs...) = Dict("product"=>collect(xs))
scale(c,x) = Dict("scale"=>[c,x])
adj(x) = Dict("adjoint"=>x)
comm(x,y) = Dict("commutator"=>[x,y])
anti(x,y) = Dict("anticommutator"=>[x,y])
eq(x,y) = Dict("left"=>x,"right"=>y)
domain(parameters=Dict()) = Dict("field"=>"Q(zeta8)","parameters"=>parameters)
paulis() = Dict("I"=>[[1,0],[0,1]], "X"=>[[0,1],[1,0]],
                "Y"=>[[0,Dict("mul"=>[-1,con("i")])],[con("i"),0]],"Z"=>[[1,0],[0,-1]])
function xxz(;redundant=false)
    operators = Dict{String,Any}(p*string(j)=>loc(j,p) for p in ("X","Y","Z") for j in 0:1)
    operators["H"] = add(mul("Z0","Z1"),scale(sym("g"),add(mul("X0","X1"),mul("Y0","Y1"))))
    basis = Any[loc(j,p) for p in ("X","Y","Z") for j in 0:1]
    redundant && append!(basis,[scale(2,add("Z0","Z1")),0])
    return Dict("spaces"=>Dict("spin"=>Dict("operators"=>paulis())),"sites"=>["spin","spin"],
                "operators"=>operators,"relations"=>[eq(comm("H","Q"),0)],
                "unknown"=>Dict("name"=>"Q","basis"=>basis,"coefficient_domain"=>"real"))
end
function request(problem;operation="check",spec=domain(),kwargs...)
    return Dict("problem"=>problem,"operation"=>operation,"domain"=>spec,(string(k)=>v for (k,v) in kwargs)...)
end
function dense(a,terms)
    dim = prod(s[1] for s in a.sites)
    out = fill(zero(a.domain.fractions),dim,dim)
    for (word,c) in terms
        blocks = [SymbolicOperators.local_basis(a,a.sites[j][1])[word[j]+1] for j in eachindex(word)]
        out += Ref(c).*reduce(kron,blocks)
    end
    return out
end

@testset "Every supplied request obligation is consumed or refused" begin
    p=Dict("spaces"=>Dict("q"=>Dict("operators"=>Dict("Z"=>[[1,0],[0,-1]]))),
        "sites"=>["q"],"operators"=>Dict("H"=>Dict("local"=>[0,"Z"])))
    bad=deepcopy(p)
    bad["relations"]=[Dict("left"=>1,"right"=>0)]
    @test evaluate(request(bad))["status"]=="not_an_identity"
    @test evaluate(request(p;operation="stabilizers"))["status"]=="complete_stabilizer_spectrum"
    for operation in ("stabilizers","transform","quadratic","decompose")
        @test_throws ArgumentError evaluate(request(bad;operation))
        unknown=deepcopy(p)
        unknown["unknown"]=Dict("name"=>"Q","basis"=>[1])
        @test_throws ArgumentError evaluate(request(unknown;operation))
        branches=request(p;operation,branches="affine")
        @test_throws ArgumentError evaluate(branches)
    end
    @test_throws ArgumentError evaluate(request(p;operation="stabilizers",quadratic=Dict()))
end

@testset "Exact scalar interchange and excluded input domains" begin
    d = Domain(domain(Dict("g"=>"real","w"=>"complex")))
    g = scalar(d,sym("g"))
    w = scalar(d,sym("w"))
    @test conjugate(d,scalar(d,con("i"))*g) == -scalar(d,con("i"))*g
    @test realpart(d,w)+scalar(d,con("i"))*imagpart(d,w)==w
    @test scalar(d,Dict("mul"=>[sym("g"),Dict("inv"=>sym("g"))])) == 1
    @test d.restrictions == [g]
    root = scalar(d,con("sqrt2"))
    @test root^2==2
    @test root == conjugate(d,root)
    for x in [zero(d.fractions),one(d.fractions),g,w,root,scalar(d,con("i")),(g^2+root)/(g-1)]
        @test scalar(d,encode(d,x))==x
    end
    specialized = merge(domain(Dict("g"=>"real")),Dict("specialization"=>Dict("g"=>0)))
    @test_throws ArgumentError scalar(Domain(specialized),Dict("mul"=>[sym("g"),Dict("inv"=>sym("g"))]))
    @test_throws ArgumentError scalar(d,"g")
    @test_throws ArgumentError scalar(d,0.1)
    @test_throws ArgumentError scalar(d,true)
    @test_throws ArgumentError scalar(d,sym("undeclared"))
    @test_throws ArgumentError scalar(d,Dict("rational"=>[1,0]))
    @test_throws Nonresult scalar(d,Dict("sin"=>sym("g")))
    @test_throws ArgumentError Domain(merge(domain(Dict("g"=>"real","h"=>"real")),
        Dict("specialization"=>Dict("g"=>1,"h"=>sym("g")))))
end

@testset "Scalar growth budgets apply after parsing" begin
    p=Dict("spaces"=>Dict("q"=>Dict("operators"=>Dict("I"=>[[1,0],[0,1]]))),
           "sites"=>["q"], "operators"=>Dict(),
           "relations"=>[eq(mul([add(1,scale(sym("g"),1)) for _ in 1:50]...),0)])
    spec=domain(Dict("g"=>"real"))
    complete=evaluate(request(p;spec))
    @test complete["status"]=="not_an_identity"
    @test complete["counts"]["peak_scalar_terms"]==52
    limited=evaluate(request(p;spec,budgets=Dict("scalar_terms"=>1000)))
    @test limited["status"]=="resource_limit"
    @test limited["counts"]["products"]>0
    @test limited["counts"]["scalar_terms"]>1000
    @test limited["coverage"]!="complete_in_input_domain"
    # Exact elimination uses already materialized coefficients; it cannot
    # escape the same budget merely by avoiding scalar AST parsing.
    d=Domain(spec;limits=Dict("scalar_terms"=>3))
    g=d.symbols["g"]
    @test_throws Nonresult SymbolicOperators.echelon(d,[[g,one(d.fractions)]],2)
    @test d.counts["scalar_terms"]>3
end

@testset "F1 complete XXZ span and exceptional symmetry" begin
    spec = domain(Dict("g"=>"real"))
    problem = xxz()
    r = evaluate(request(problem;operation="solve",spec,branches="univariate"))
    @test r["status"]=="parameter_branches"
    @test r["coverage"]=="complete_in_input_domain"
    @test r["generic"]["operator_freedom_dimension"]==1
    @test length(r["branches"])==3
    @test isempty(r["unresolved_exceptional_loci"])
    @test r["counts"]["peak_scalar_terms"]>0
    @test r["counts"]["peak_coefficient_decimal_digits"]>0
    @test r["counts"]["products"]>=r["generic"]["counts"]["products"]
    generic_domain=Domain(spec)
    generic_vectors=matrix(generic_domain.fractions,hcat([
        [scalar(generic_domain,c) for c in v] for v in r["generic"]["coefficient_directions"]]...))
    magnetization=matrix(generic_domain.fractions,6,1,[0,0,0,0,1,1])
    @test rank(hcat(generic_vectors,magnetization))==rank(generic_vectors)==1
    d = Domain(domain())
    sizes = Dict(scalar(d,b["specialization"]["g"])=>b["result"]["operator_freedom_dimension"] for b in r["branches"])
    @test sizes==Dict(d.fractions(-1)=>3,d.fractions(0)=>2,d.fractions(1)=>3)
    redundant = evaluate(request(xxz(;redundant=true);operation="solve",spec,branches="univariate"))
    @test redundant["generic"]["operator_freedom_dimension"]==1
    @test redundant["generic"]["coefficient_nullity"]==3
    for b in redundant["branches"]
        @test b["result"]["coefficient_nullity"]==b["result"]["operator_freedom_dimension"]+2
    end
    # Independent literal commutators expose each coefficient constraint,
    # and compare complete operator spaces, not a chosen nullspace basis.
    for (g,dimension) in [(2,1),(0,2),(1,3),(-1,3)]
        s = merge(spec,Dict("specialization"=>Dict("g"=>g)))
        result = evaluate(request(problem;operation="solve",spec=s))
        a = Algebra(problem,Domain(s))
        F = a.domain.fractions
        X = F.([0 1;1 0]); Z = F.([1 0;0 -1]); I2=F.([1 0;0 1])
        Y = Ref(F(a.domain.zeta^2)).*F.([0 -1;1 0])
        H = kron(Z,Z)+g*(kron(X,X)+kron(Y,Y))
        @test dense(a,expression(a,"H"))==H
        basis = [kron(P,I2) for P in (X,Y,Z)]
        append!(basis,[kron(I2,P) for P in (X,Y,Z)])
        M = hcat([vec(H*P-P*H) for P in basis]...)
        @test rank(matrix(F,M))==6-dimension
        vectors = result["coefficient_directions"]
        returned = []
        for v in vectors
            # Public basis order is X0,X1,Y0,Y1,Z0,Z1.
            c = [scalar(a.domain,x) for x in v]
            Q = sum(Ref(c[j]).*basis[[1,4,2,5,3,6][j]] for j in 1:6)
            @test iszero(H*Q-Q*H)
            push!(returned,vec(Q))
        end
        @test rank(matrix(F,hcat(returned...)))==dimension
    end
end

@testset "Rank-jump domain, excluded zeros and bounded branch coverage" begin
    p=Dict("spaces"=>Dict("q"=>Dict("operators"=>paulis())),"sites"=>["q"],
           "operators"=>Dict("H"=>scale(sym("g"),loc(0,"Z"))),
           "unknown"=>Dict("name"=>"Q","basis"=>[loc(0,"X"),loc(0,"Z")],"coefficient_domain"=>"real"),
           "relations"=>[eq(comm("H","Q"),0)])
    spec=domain(Dict("g"=>"real"))
    result=evaluate(request(p;operation="solve",spec,branches="univariate"))
    @test result["generic"]["coefficient_nullity"]==1
    @test only(result["branches"])["result"]["coefficient_nullity"]==2
    restricted=merge(spec,Dict("nonzero"=>[sym("g")]))
    result=evaluate(request(p;operation="solve",spec=restricted,branches="univariate"))
    @test isempty(result["branches"])
    @test length(result["excluded_input_points"])==1
    @test result["coverage"]=="complete_in_input_domain"
    result=evaluate(request(p;operation="solve",spec,branches="univariate",budgets=Dict("branches"=>1)))
    @test result["status"]=="resource_limit"
    @test result["coverage"]=="not_established"
    @test result["counts"]["products"]>0
    p["operators"]["H"]=scale(Dict("add"=>[Dict("pow"=>[sym("g"),2]),-2]),loc(0,"Z"))
    result=evaluate(request(p;operation="solve",spec,branches="univariate"))
    @test result["coverage"]=="unresolved"
    @test !isempty(result["unresolved_exceptional_loci"])
end

@testset "Affine and conjugate-linear constraints" begin
    base = Dict("spaces"=>Dict("spin"=>Dict("operators"=>paulis())),"sites"=>["spin"],
                "operators"=>Dict("X"=>loc(0,"X"),"Y"=>loc(0,"Y"),"Z"=>loc(0,"Z")),
                "unknown"=>Dict("name"=>"Q","basis"=>["X","Z"],"coefficient_domain"=>"real"),
                "relations"=>[eq(comm("Z","Q"),scale(Dict("mul"=>[2,con("i")]),"Y"))])
    r = evaluate(request(base;operation="solve"))
    @test r["status"]=="solution_space"
    @test r["operator_freedom_dimension"]==1
    d=Domain(domain())
    @test [scalar(d,x) for x in r["particular_coefficients"]]==[1,0]
    base["relations"]=[eq(comm("Z","Q"),1)]
    @test evaluate(request(base;operation="solve"))["status"]=="no_solution_in_declared_span"
    base["unknown"]["basis"]=["X"]
    base["unknown"]["coefficient_domain"]="complex"
    base["relations"]=[eq(adj("Q"),scale(-1,"Q"))]
    r=evaluate(request(base;operation="solve"))
    @test r["solution_parameter_field"]=="real"
    @test r["coefficient_nullity"]==1
    @test scalar(d,only(only(r["coefficient_directions"])))==scalar(d,con("i"))
    base["unknown"]["coefficient_domain"]="real"
    @test evaluate(request(base;operation="solve"))["coefficient_nullity"]==0
    base["relations"]=[eq(mul("Q","Q"),0)]
    @test evaluate(request(base;operation="solve"))["status"]=="unsupported"
end

@testset "F2 CAR, complex pairing, parity and complete bit actions" begin
    space = Dict("operators"=>Dict("a"=>[[0,1],[0,0]],"Z"=>[[1,0],[0,-1]]),"parity"=>[1,-1])
    D=Dict("add"=>[sym("u"),Dict("mul"=>[con("i"),sym("v")])])
    operators=Dict{String,Any}("c0"=>loc(0,"a"),"c1"=>loc(1,"a"))
    operators["C"]=mul(adj("c0"),adj("c1"))
    operators["N"]=add(mul(adj("c0"),"c0"),mul(adj("c1"),"c1"))
    operators["P"]=mul(loc(0,"Z"),loc(1,"Z"))
    operators["H"]=add(scale(sym("t"),add(mul(adj("c0"),"c1"),mul(adj("c1"),"c0"))),
                        scale(D,"C"),scale(Dict("conj"=>D),adj("C")))
    relations=Any[eq(anti("c$i","c$j"),0) for i in 0:1 for j in 0:1]
    append!(relations,[eq(anti("c$i",adj("c$j")),Int(i==j)) for i in 0:1 for j in 0:1])
    append!(relations,[eq(adj("H"),"H"),eq(comm("P","H"),0),
                       eq(comm("N","H"),add(scale(Dict("mul"=>[2,D]),"C"),scale(Dict("mul"=>[-2,Dict("conj"=>D)]),adj("C"))))])
    problem=Dict("spaces"=>Dict("fermion"=>space),"sites"=>["fermion","fermion"],"operators"=>operators,"relations"=>relations)
    spec=domain(Dict("t"=>"real","u"=>"real","v"=>"real"))
    @test evaluate(request(problem;spec))["status"]=="relations_hold"
    a=Algebra(problem,Domain(spec)); d=a.domain; F=d.fractions
    annihilators=[]
    for mode in 0:1
        M=fill(zero(F),4,4)
        for state in 0:3
            occupied=[(state>>1)&1,state&1]
            occupied[mode+1]==0 && continue
            target=state ⊻ (1<<(1-mode))
            M[target+1,state+1]=F((-1)^sum(occupied[1:mode];init=0))
        end
        push!(annihilators,M)
        @test dense(a,expression(a,"c$mode"))==M
    end
    c0,c1=annihilators; star(m)=SymbolicOperators.dagger(d,m)
    C=star(c0)*star(c1); t=scalar(d,sym("t")); delta=scalar(d,D)
    expected=Ref(t).*(star(c0)*c1+star(c1)*c0)+Ref(delta).*C+Ref(conjugate(d,delta)).*star(C)
    @test dense(a,expression(a,"H"))==expected
    problem["relations"]=[eq(comm("N","H"),0)]
    @test evaluate(request(problem;spec))["status"]=="not_an_identity"
    specialized=merge(spec,Dict("specialization"=>Dict("u"=>0,"v"=>0)))
    @test evaluate(request(problem;spec=specialized))["status"]=="relations_hold"
    broken=deepcopy(problem); broken["spaces"]["fermion"]["parity"]=[1,1]
    broken["relations"]=[eq(anti("c0",adj("c1")),0)]
    @test evaluate(request(broken;spec))["status"]=="not_an_identity"
end

@testset "F3 finite trace obstruction and observation controls" begin
    space=Dict("operators"=>Dict("a"=>[[0,1,0],[0,0,con("sqrt2")],[0,0,0]],"top"=>[[0,0,0],[0,0,0],[0,0,1]]))
    problem=Dict("spaces"=>Dict("boson"=>space),"sites"=>["boson"],"operators"=>Dict("a"=>loc(0,"a")),
                 "relations"=>[eq(comm("a",adj("a")),add(1,scale(-3,loc(0,"top"))))])
    r=request(problem)
    reference=evaluate(r)
    @test reference["status"]=="relations_hold"
    observed=[]
    @test evaluate(r;observer=x->push!(observed,x))==reference
    @test evaluate(r;observer=x->error("observer unavailable"))==reference
    @test first(observed)["phase"]=="algebra_start"
    @test last(observed)["phase"]=="algebra_return"
    a=Algebra(problem,Domain(domain()))
    @test dense(a,expression(a,comm("a",adj("a"))))==a.domain.fractions.([1 0 0;0 1 0;0 0 -2])
    problem["relations"]=[eq(comm("a",adj("a")),1)]
    @test evaluate(request(problem))["status"]=="not_an_identity"
    @test evaluate(request(problem;budgets=Dict("products"=>1)))["status"]=="resource_limit"
    problem["relations"]=[eq(scale(IndeterminateScalar(),loc(0,"top")),0)]
    uncertain=evaluate(request(problem))
    @test uncertain["status"]=="unresolved"
    @test uncertain["coverage"]=="not_established"
    problem["relations"]=[eq(scale(Dict("sin"=>1),loc(0,"top")),0)]
    @test evaluate(request(problem))["status"]=="unsupported"
end

@testset "F4 compression versus invariance and F1 unitary conjugation" begin
    spec=domain(Dict("g"=>"real","delta"=>"real"))
    H=[[sym("delta"),sym("g")],[sym("g"),Dict("mul"=>[-1,sym("delta")])]]
    transform=Dict("kind"=>"isometry","source_hamiltonian"=>H,"map"=>[[1],[0]],"target_hamiltonian"=>[[sym("delta")]])
    r=Dict("operation"=>"transform","domain"=>spec,"transformation"=>transform)
    answer=evaluate(r)
    @test answer["isometry"]["holds"]
    @test answer["compression"]["holds"]
    @test !answer["invariance"]["holds"]
    r["domain"]=merge(spec,Dict("specialization"=>Dict("g"=>0)))
    @test evaluate(r)["invariance"]["holds"]
    transform["map"]=[[2],[0]]
    @test !evaluate(r)["isometry"]["holds"]
    spec=domain(Dict("g"=>"real"))
    g2=Dict("mul"=>[2,sym("g")]); minusg2=Dict("mul"=>[-2,sym("g")])
    transform=Dict("kind"=>"unitary","source_hamiltonian"=>[[1,0,0,0],[0,-1,g2,0],[0,g2,-1,0],[0,0,0,1]],
                   "map"=>[[1,0,0,0],[0,-1,0,0],[0,0,1,0],[0,0,0,-1]],
                   "target_hamiltonian"=>[[1,0,0,0],[0,-1,minusg2,0],[0,minusg2,-1,0],[0,0,0,1]])
    answer=evaluate(Dict("operation"=>"transform","domain"=>spec,"transformation"=>transform))
    @test all(answer[k]["holds"] for k in ("isometry","coisometry","compression","invariance"))
    bound=Dict("operation"=>"transform","domain"=>spec,"transformation"=>transform,"problem"=>xxz())
    @test_throws ArgumentError evaluate(bound)
    # This consumer asks for the physical transformation, not the fixture's
    # separate conserved-operator solve. Neither obligation may be ignored.
    delete!(bound["problem"],"relations")
    delete!(bound["problem"],"unknown")
    @test evaluate(bound)["source_correspondence"]["holds"]
    wrong=deepcopy(bound)
    wrong["problem"]["operators"]["H"]=scale(-1,xxz()["operators"]["H"])
    checked=evaluate(wrong)
    @test !checked["source_correspondence"]["holds"]
    @test checked["compression"]["holds"]
    limited=deepcopy(bound); limited["budgets"]=Dict("rows"=>1)
    @test evaluate(limited)["status"]=="resource_limit"
    wrong=deepcopy(bound); wrong["transformation"]["kind"]="antiunitary"
    @test evaluate(wrong)["status"]=="unsupported"
end

println("symbolic_operators_test: ALL PASS")
