using Test, Nemo
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")
using .SymbolicScalars
import .SymbolicOperators: evaluate

symbol(name)=Dict("symbol"=>name)
localop(j,p)=Dict("local"=>[j,p])
operator_product(xs)=Dict("product"=>xs)
operator_sum(xs)=Dict("sum"=>xs)
scaled(c,x)=Dict("scale"=>[c,x])
function qubits(n,terms,parameters)
    matrices=Dict("X"=>[[0,1],[1,0]],"Y"=>[[0,Dict("mul"=>[-1,Dict("constant"=>"i")])],[Dict("constant"=>"i"),0]],"Z"=>[[1,0],[0,-1]])
    return Dict{String,Any}("operation"=>"stabilizers","domain"=>Dict("field"=>"Q(zeta8)","parameters"=>parameters),
        "problem"=>Dict("spaces"=>Dict("q"=>Dict("operators"=>matrices)),"sites"=>fill("q",n),"operators"=>Dict("H"=>operator_sum(terms))))
end
function toric()
    edge(x,y,d)=2*(mod(x,2)+2*mod(y,2))+d
    stars=[[edge(x,y,0),edge(x-1,y,0),edge(x,y,1),edge(x,y-1,1)] for y in 0:1 for x in 0:1]
    faces=[[edge(x,y,0),edge(x+1,y,1),edge(x,y+1,0),edge(x,y,1)] for y in 0:1 for x in 0:1]
    terms=[scaled(Dict("mul"=>[-1,symbol(coupling)]),operator_product([localop(j,p) for j in support]))
           for (coupling,p,supports) in (("Je","X",stars),("Jm","Z",faces)) for support in supports]
    return qubits(8,terms,Dict("Je"=>"real","Jm"=>"real")),stars,faces
end
function histogram(result)
    d=Domain(Dict("field"=>"Q(zeta8)"))
    return Dict(SymbolicOperators.SymbolicPaulis.rational_constant(d,scalar(d,row["energy"]))=>parse(BigInt,row["multiplicity"]) for row in result["spectrum"])
end

@testset "Pauli phases and the singlet-triplet argument" begin
    paulis=SymbolicOperators.SymbolicPaulis
    literal=[Complex{Int}[1 0;0 1],Complex{Int}[0 1;1 0],Complex{Int}[0 -im;im 0],Complex{Int}[1 0;0 -1]]
    labels=[(big(0),big(0)),(big(1),big(0)),(big(1),big(1)),(big(0),big(1))]
    for i in 1:4,j in 1:4
        word,phase=paulis.product(labels[i],labels[j])
        @test literal[i]*literal[j]==im^phase*literal[findfirst(==(word),labels)]
    end
    request=qubits(2,[scaled(symbol("J"),operator_product([localop(0,p),localop(1,p)])) for p in ("X","Y","Z")],Dict("J"=>"real"))
    result=evaluate(request)
    @test result["rank"]==2
    @test result["dependency_dimension"]==1
    @test only(result["dependency_basis"])["sign"]==-1
    @test all(prod(row["term_eigenvalues"])==-1 for row in result["characters"])
    @test length(result["minimization"]["branches"])==3
    for (coupling,expected) in ((1,Dict(QQ(-3)=>1,QQ(1)=>3)),(0,Dict(QQ(0)=>4)),(-1,Dict(QQ(-1)=>3,QQ(3)=>1)))
        request["domain"]["specialization"]=Dict("J"=>coupling)
        actual=evaluate(request)
        @test histogram(actual)==Dict(QQ(energy)=>weight for (energy,weight) in expected)
        @test actual["minimization"]["status"]=="complete"
    end
end

@testset "Complete finite toric spectrum, zero couplings and limitations" begin
    request,stars,faces=toric()
    result=evaluate(request)
    @test result["status"]=="complete_stabilizer_spectrum"
    @test (result["rank"],result["total_characters"],result["character_multiplicity"])==(6,"64","4")
    @test result["dependency_dimension"]==2
    @test all(row["sign"]==1 for row in result["dependency_basis"])
    @test length(result["spectrum"])==9
    redundant=deepcopy(request)
    terms=reverse(redundant["problem"]["operators"]["H"]["sum"])
    redundant["problem"]["operators"]["H"]=operator_sum(
        [scaled(Dict("rational"=>[1,2]),term) for term in terms for _ in 1:2])
    duplicate_result=evaluate(redundant)
    @test duplicate_result["characters"]==result["characters"]
    @test duplicate_result["spectrum"]==result["spectrum"]
    @test duplicate_result["rank"]==result["rank"]
    @test sum(parse(BigInt,row["multiplicity"]) for row in result["characters"])==256
    @test result["minimization"]["status"]=="complete"
    branches=result["minimization"]["branches"]
    @test length(branches)==9
    for branch in branches
        signs=Dict(c["parameter"]=>c["sign"] for c in branch["conditions"])
        values=Dict("Je"=>2*signs["Je"],"Jm"=>3*signs["Jm"])
        d=Domain(merge(request["domain"],Dict("specialization"=>values)))
        @test scalar(d,branch["ground_energy"])==-4*abs(values["Je"])-4*abs(values["Jm"])
        zeros=count(iszero,Base.values(values))
        @test parse(Int,branch["ground_multiplicity"])==(zeros==0 ? 4 : zeros==1 ? 32 : 256)
        if zeros==2
            @test branch["gap"]["status"]=="no_excited_level"
        else
            gaps=[SymbolicOperators.SymbolicPaulis.rational_constant(d,scalar(d,x)) for x in branch["gap"]["minimum_of"]]
            @test minimum(gaps)==4*minimum(abs(v) for v in Base.values(values) if v!=0)
        end
    end
    for (Je,Jm,expected) in ((1,1,Dict(-8=>4,-4=>48,0=>152,4=>48,8=>4)),
                            (1,2,Dict(-12=>4,-8=>24,-4=>28,0=>144,4=>28,8=>24,12=>4)),
                            (0,1,Dict(-4=>32,0=>192,4=>32)),(1,0,Dict(-4=>32,0=>192,4=>32)),
                            (0,0,Dict(0=>256)))
        point=deepcopy(request); point["domain"]["specialization"]=Dict("Je"=>Je,"Jm"=>Jm)
        actual=evaluate(point)
        @test histogram(actual)==Dict(QQ(energy)=>weight for (energy,weight) in expected)
        @test actual["minimization"]["ground_multiplicity"]==string(expected[minimum(keys(expected))])
    end
    perturbation=deepcopy(request)
    perturbation["domain"]["parameters"]["h"]="real"
    push!(perturbation["problem"]["operators"]["H"]["sum"],scaled(symbol("h"),localop(0,"Z")))
    @test evaluate(perturbation)["status"]=="noncommuting_terms"
    perturbation["domain"]["specialization"]=Dict("h"=>0)
    @test evaluate(perturbation)["spectrum"]==result["spectrum"]
    tiny=deepcopy(request); tiny["budgets"]=Dict("characters"=>1)
    limited=evaluate(tiny)
    @test (limited["status"],limited["completed_characters"],limited["total_characters"])==("resource_limit",0,"64")
    tiny["budgets"]=Dict("branches"=>1)
    limited=evaluate(tiny)
    @test limited["status"]=="complete_stabilizer_spectrum"
    @test limited["minimization"]["status"]=="resource_limit"
    @test evaluate(request;observer=x->error("observer unavailable"))==result
    algebra=deepcopy(request); algebra["operation"]="check"
    operators=algebra["problem"]["operators"]
    stabilizers=[operator_product([localop(j,p) for j in support]) for (p,supports) in (("X",stars),("Z",faces)) for support in supports]
    loops=[operator_product([localop(j,p) for j in support]) for (p,support) in
           (("Z",[0,2]),("X",[0,4]),("Z",[1,5]),("X",[1,3]))]
    relations=[Dict("left"=>Dict("commutator"=>[loop,g]),"right"=>0) for loop in loops for g in stabilizers]
    for i in 1:4,j in i+1:4
        op=(i,j) in ((1,2),(3,4)) ? "anticommutator" : "commutator"
        push!(relations,Dict("left"=>Dict(op=>[loops[i],loops[j]]),"right"=>0))
    end
    for g in stabilizers
        push!(relations,Dict("left"=>operator_product([g,g]),"right"=>1))
    end
    for group in (stabilizers[1:4],stabilizers[5:8])
        push!(relations,Dict("left"=>operator_product(group),"right"=>1))
    end
    for edge in 0:7,(p,supports) in (("Z",stars),("X",faces))
        @test count(support->edge in support,supports)==2
        for (j,g) in enumerate(stabilizers)
            flips=(p=="Z" && j<=4 && edge in stars[j]) || (p=="X" && j>4 && edge in faces[j-4])
            push!(relations,Dict("left"=>Dict((flips ? "anticommutator" : "commutator")=>[localop(edge,p),g]),"right"=>0))
        end
    end
    push!(relations,Dict("left"=>Dict("adjoint"=>"H"),"right"=>"H"))
    algebra["problem"]["relations"]=relations
    @test evaluate(algebra)["status"]=="relations_hold"
    # An arbitrary coupled affine spectrum still has complete characters,
    # but need not pass the Cartesian proof used for sign-branch minimization.
    coupled=qubits(2,[scaled(symbol("a"),operator_product([localop(0,"X"),localop(1,"X")])),
                      scaled(symbol("b"),operator_product([localop(0,"Y"),localop(1,"Y")])),
                      operator_product([localop(0,"Z"),localop(1,"Z")])],Dict("a"=>"real","b"=>"real"))
    @test evaluate(coupled)["minimization"]["status"]=="unresolved"
end

@testset "Independent 32-block matrix oracle on all 256 occupation states" begin
    request,stars,faces=toric()
    d=Domain(request["domain"]); Je=scalar(d,symbol("Je")); Jm=scalar(d,symbol("Jm"))
    # Direct bit actions use the stated edge incidence, not the tensor or
    # stabilizer exporter. Tensor factor zero is the most significant bit.
    flips=[sum(1<<(7-j) for j in support) for support in stars]
    face_sign(s,support)=isodd(sum((s>>(7-j))&1 for j in support)) ? -1 : 1
    S,E=polynomial_ring(d.fractions,"energy")
    unseen=Set(0:255); blocks=Vector{Vector{Int}}(); physical=Dict{Tuple{Int,Int},Int}()
    while !isempty(unseen)
        seed=minimum(unseen); orbit=Set([seed]); queue=[seed]
        while !isempty(queue)
            s=pop!(queue)
            for flip in flips
                t=xor(s,flip)
                if !(t in orbit)
                    push!(orbit,t); push!(queue,t)
                end
            end
        end
        @test length(orbit)==8
        @test issubset(orbit,unseen)
        setdiff!(unseen,orbit); states=sort!(collect(orbit)); push!(blocks,states)
        pos=Dict(s=>j for (j,s) in enumerate(states)); M=zero_matrix(d.fractions,8,8)
        plaquette=sum(face_sign(seed,support) for support in faces)
        @test plaquette in (-4,0,4)
        for (column,s) in enumerate(states)
            @test sum(face_sign(s,support) for support in faces)==plaquette
            M[column,column]-=Jm*plaquette
            for flip in flips
                M[pos[xor(s,flip)],column]-=Je
            end
        end
        println("toric matrix block ",length(blocks),"/32: characteristic polynomial start")
        observed=charpoly(S,M)
        expected=(E+4*Je+plaquette*Jm)*(E+plaquette*Jm)^6*(E-4*Je+plaquette*Jm)
        @test observed==expected
        for (slope,weight) in ((-4,1),(0,6),(4,1))
            key=(slope,-plaquette)
            physical[key]=get(physical,key,0)+weight
        end
    end
    @test length(blocks)==32
    @test length(unique(vcat(blocks...)))==256
    actual=evaluate(request)
    from_blocks=Dict(Je*se+Jm*sm=>multiplicity for ((se,sm),multiplicity) in physical)
    from_kernel=Dict(scalar(d,row["energy"])=>parse(Int,row["multiplicity"]) for row in actual["spectrum"])
    @test from_kernel==from_blocks
end

println("symbolic_stabilizers_test: ALL PASS")
