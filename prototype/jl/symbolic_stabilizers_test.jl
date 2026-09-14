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

# Independent small full matrices qualify projected-path phases, projectors and
# resolvent signs. They do not use Pauli masks, quotient reduction or syndromes.
function literal_word(d,word)
    F=d.fractions; i=F(d.zeta^2)
    local_matrices=[matrix(F,[1 0;0 1]),matrix(F,[0 1;1 0]),matrix(F,[0 -i;i 0]),matrix(F,[1 0;0 -1])]
    out=matrix(F,1,1,[1])
    for p in word
        local_matrix=local_matrices[p+1]; n=nrows(out); expanded=zero_matrix(F,2*n,2*n)
        for a in 1:n,b in 1:n,c in 1:2,e in 1:2
            expanded[2*(a-1)+c,2*(b-1)+e]=out[a,b]*local_matrix[c,e]
        end
        out=expanded
    end
    return out
end
word_expression(word)=operator_product([localop(j-1,("I","X","Y","Z")[p+1]) for (j,p) in enumerate(word) if p!=0])
function path_request(n,reference,perturbation,constraints;parameters=Dict{String,String}(),order=3)
    h0=operator_sum([scaled(c,word_expression(w)) for (c,w) in reference])
    v=operator_sum([scaled(c,word_expression(w)) for (c,w) in perturbation])
    request=qubits(n,[h0,v],parameters)
    request["operation"]="projected_paths"
    request["problem"]["operators"]=Dict{String,Any}("H"=>operator_sum([h0,v]),"H0"=>h0,"V"=>v)
    request["paths"]=Dict("reference"=>"H0","perturbation"=>"V","order"=>order,
        "constraints"=>[Dict("operator"=>scaled(sign,word_expression(w)),"eigenvalue"=>e) for (sign,w,e) in constraints])
    return request
end
function full_path_comparison(request,reference,perturbation,constraints,point)
    result=evaluate(request)
    @test result["status"]=="projected_paths_complete"
    d=Domain(merge(request["domain"],Dict("specialization"=>point))); F=d.fractions
    n=length(request["problem"]["sites"]); I=identity_matrix(F,2^n)
    op(terms)=sum((scalar(d,c)*literal_word(d,w) for (c,w) in terms);init=zero_matrix(F,2^n,2^n))
    P=I
    for (sign,w,e) in constraints
        P=P*(I+e*sign*literal_word(d,w))/2
    end
    @test P*P==P
    @test tr(P)==parse(BigInt,result["projector_rank"])
    E0=scalar(d,result["reference_energy"]); H0,V=op(reference),op(perturbation)
    @test H0*P==E0*P
    Q=I-P; R=Q*inv(E0*I-H0+P)*Q
    expected=P*V*(R*V)^(request["paths"]["order"]-1)*P
    actual=zero_matrix(F,2^n,2^n)
    for row in result["operator"]
        x,z=parse(BigInt,row["pauli"]["x"]),parse(BigInt,row["pauli"]["z"])
        word=[isodd(x>>j) ? (isodd(z>>j) ? 2 : 1) : (isodd(z>>j) ? 3 : 0) for j in 0:n-1]
        actual+=scalar(d,row["coefficient"])*literal_word(d,word)
    end
    @test P*actual*P==expected
    accounting=result["accounting"]
    @test accounting["accounted_ordered_paths"]==accounting["total_ordered_paths"]
    @test result["global_resolvent_domain"]=="not_established"
    return result
end

@testset "Projected virtual paths: complete independent matrices and limitations" begin
    ref=[(7,(0,0,0)),(-2,(3,0,0)),(-3,(0,3,0)),(-1,(3,3,0))]
    pert=[(1,(1,0,0)),(2,(2,0,1)),(-1,(0,2,0)),(3,(0,0,3)),(1,(1,1,0))]
    constraints=[(1,(3,0,0),1),(1,(0,3,0),-1)]
    for order in 1:4
        request=path_request(3,ref,pert,constraints;order)
        full_path_comparison(request,ref,pert,constraints,Dict())
    end
    # Non-CSS signed dependencies, Y phases and redundant constraints.
    signed=[(1,(1,1,0),1),(1,(2,2,0),-1),(-1,(3,3,0),-1)]
    signed_ref=[(-2,(1,1,0)),(3,(2,2,0)),(-1,(3,3,0))]
    signed_pert=[(1,(1,0,0)),(2,(2,0,0)),(3,(3,0,0)),(1,(0,0,1)),(2,(0,0,3)),(1,(2,0,2)),(-1,(0,2,1))]
    for selected in (signed,reverse(signed)),order in 1:4
        request=path_request(3,signed_ref,signed_pert,selected;order)
        full_path_comparison(request,signed_ref,signed_pert,selected,Dict())
    end
    # Unequal symbolic reference couplings; all low-order paths, no uniform J.
    g,h=symbol("g"),symbol("h")
    weighted=[(Dict("mul"=>[-1,g]),(3,3,0)),(Dict("mul"=>[-1,h]),(0,3,3)),
              (Dict("mul"=>[-1,Dict("add"=>[g,h])]),(3,0,3))]
    flip=[(1,(1,0,0)),(2,(0,1,0)),(3,(0,0,1))]
    code=[(1,(3,3,0),1),(1,(0,3,3),1)]
    for order in 1:4,point in (Dict("g"=>1,"h"=>2),Dict("g"=>-2,"h"=>5))
        request=path_request(3,weighted,flip,code;parameters=Dict("g"=>"real","h"=>"real"),order)
        result=full_path_comparison(request,weighted,flip,code,point)
        order>1 && @test !isempty(result["nonzero_conditions"])
    end
    request=path_request(3,ref,pert,constraints)
    baseline=evaluate(request)
    @test evaluate(request;observer=event->error("passive observer failure"))==baseline
    zero=path_request(3,ref,Tuple[],constraints)
    @test evaluate(zero)["accounting"]["total_ordered_paths"]=="0"
    @test isempty(evaluate(zero)["operator"])
    limited=deepcopy(request); limited["budgets"]=Dict("products"=>1)
    @test evaluate(limited)["status"]=="resource_limit"
    limited["budgets"]=Dict("exponent"=>2)
    @test evaluate(limited)["status"]=="resource_limit"
    wrong=deepcopy(request); wrong["problem"]["operators"]["H"]=0
    @test evaluate(wrong)["status"]=="not_an_identity"
    for field in ("branches","ordering","transformation","quadratic","decomposition")
        extra=deepcopy(request); extra[field]=Dict()
        @test_throws ArgumentError evaluate(extra)
    end
    for field in ("relations","unknown")
        extra=deepcopy(request); extra["problem"][field]=Dict()
        @test_throws ArgumentError evaluate(extra)
    end
    for operation in ("check","solve","stabilizers")
        extra=deepcopy(request); extra["operation"]=operation
        @test_throws ArgumentError evaluate(extra)
    end
    bad=path_request(3,ref,pert,vcat(constraints,[(1,(3,0,0),-1)]))
    @test_throws ArgumentError evaluate(bad)
    bad=path_request(3,ref,pert,vcat(constraints,[(1,(1,0,0),1)]))
    @test_throws ArgumentError evaluate(bad)
    bad=path_request(3,ref,[(Dict("constant"=>"i"),(1,0,0))],constraints)
    @test evaluate(bad)["status"]=="not_hermitian"
    bad=path_request(3,vcat(ref,[(1,(0,0,3))]),pert,constraints)
    @test evaluate(bad)["status"]=="unsupported"
    bad=path_request(3,vcat(ref,[(1,(1,0,0))]),pert,constraints)
    @test evaluate(bad)["status"]=="unsupported"
    # Visited resonances are unresolved, not a zero coupling or phase failure.
    resonant=[(1,(3,0)),(1,(0,3))]; sector=[(1,(3,0),1),(1,(0,3),-1)]
    @test evaluate(path_request(2,resonant,[(1,(1,1))],sector;order=2))["status"]=="unresolved"
    partial=evaluate(path_request(2,resonant,[(1,(1,0))],sector;order=2))
    @test partial["status"]=="projected_paths_complete"
    @test partial["global_resolvent_domain"]=="not_established"
    # Vanishing third-order sum must retain the uncancelled visited denominator.
    one=path_request(1,[(g,(3,))],[(1,(1,))],[(1,(3,),1)];parameters=Dict("g"=>"real"))
    result=evaluate(one)
    @test isempty(result["operator"])
    @test !isempty(result["nonzero_conditions"])
    one["domain"]["specialization"]=Dict("g"=>0)
    @test evaluate(one)["status"]=="unresolved"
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
