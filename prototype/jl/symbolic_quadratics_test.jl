using Test, Nemo, JSON
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")
using .SymbolicScalars
import .SymbolicOperators: evaluate
const QF=SymbolicOperators.SymbolicQuadratics

sym(s)=Dict("symbol"=>s)
smul(xs...)=Dict("mul"=>collect(xs))
loc(j,p)=Dict("local"=>[j,p])
scale(c,x)=Dict("scale"=>[c,x])
product(xs...)=Dict("product"=>collect(xs))
const PAULIS=Dict("X"=>[[0,1],[1,0]],"Y"=>[[0,smul(-1,Dict("constant"=>"i"))],[Dict("constant"=>"i"),0]],"Z"=>[[1,0],[0,-1]])

function ising(n;spectrum=false)
    domain=Dict{String,Any}("field"=>"Q(zeta8)","parameters"=>Dict("J"=>"real","h"=>"real"))
    terms=Any[scale(smul(-1,sym("J")),product(loc(j,"X"),loc(mod(j+1,n),"X"))) for j in 0:n-1]
    append!(terms,[scale(smul(-1,sym("h")),loc(j,"Z")) for j in 0:n-1])
    gammas=Any[product([loc(k,"Z") for k in 0:j-1]...,loc(j,p)) for j in 0:n-1 for p in ("X","Y")]
    sectors=Any[]
    for p in (-1,1)
        A=Any[Any[0 for _ in 1:2*n] for _ in 1:2*n]
        function entry(j,k,c)
            A[j+1][k+1]=c; A[k+1][j+1]=smul(-1,c)
        end
        for j in 0:n-1
            entry(2*j,2*j+1,smul(2,sym("h")))
            j<n-1 && entry(2*j+1,2*j+2,smul(2,sym("J")))
        end
        entry(2*n-1,0,smul(-2*p,sym("J")))
        push!(sectors,Dict("parity"=>p,"matrix"=>A,"shift"=>0))
    end
    return Dict{String,Any}("operation"=>"quadratic","domain"=>domain,
        "problem"=>Dict("spaces"=>Dict("q"=>Dict("operators"=>PAULIS)),"sites"=>fill("q",n),
            "operators"=>Dict("H"=>Dict("sum"=>terms))),
        "quadratic"=>Dict("majoranas"=>gammas,"parity"=>product([loc(j,"Z") for j in 0:n-1]...),
            "sectors"=>sectors,"spectrum"=>spectrum))
end

function bit_hamiltonian(n,J,h,ring)
    H=fill(zero(ring),2^n,2^n)
    for state in 0:2^n-1
        H[state+1,state+1]=-h*(n-2*count_ones(state))
        for j in 0:n-1
            out=xor(state,1<<(n-1-j),1<<(n-1-mod(j+1,n)))
            H[out+1,state+1]-=J
        end
    end
    return H
end

function decoded(node)
    Q=QQBarField()
    if haskey(node,"rational")
        a,b=parse.(BigInt,node["rational"])
        return Q(QQ(a,b))
    end
    value=node["real_algebraic"]
    R,_=polynomial_ring(ZZ,"x")
    polynomial=R(parse.(BigInt,value["polynomial"]))
    return sort!([x for x in roots(Q,polynomial) if is_real(x)];lt=(a,b)->a<b)[value["root_index"]+1]
end

function spectrum_oracle(n,J,h,p)
    H=bit_hamiltonian(n,QQ(J),QQ(h),QQ)
    selected=[s+1 for s in 0:2^n-1 if (iseven(count_ones(s)) ? 1 : -1)==p]
    R,_=polynomial_ring(QQ,"e")
    polynomial=charpoly(R,matrix(QQ,H[selected,selected]))
    println(stderr,JSON.json(Dict("phase"=>"independent_spin_roots_start","sites"=>n,"dimension"=>length(selected))))
    values=roots(QQBarField(),polynomial)
    println(stderr,JSON.json(Dict("phase"=>"independent_spin_roots_return","sites"=>n,"roots"=>length(values))))
    return Dict(x=>count(==(x),values) for x in unique(values))
end

function compare_spectra(result,n,J,h;orientation=1)
    @test result["status"]=="quadratic_mapping_checked"
    @test result["spectrum_coverage"]=="complete_physical_space"
    @test sum(parse(Int,s["total_states"]) for s in result["spectra"])==2^n
    for sector in result["spectra"]
        @test sector["status"]=="complete_quadratic_sector_spectrum"
        actual=Dict(decoded(row["energy"])=>parse(Int,row["multiplicity"]) for row in sector["spectrum"])
        expected=spectrum_oracle(n,J,h,orientation*sector["parity"])
        @test actual==expected
        @test sum(values(actual))==2^(n-1)
        levels=sort!(collect(keys(expected));lt=(a,b)->a<b)
        @test decoded(sector["ground_energy"])==first(levels)
        @test parse(Int,sector["ground_multiplicity"])==expected[first(levels)]
        if length(levels)>1
            @test decoded(sector["gap"]["energy"])==levels[2]-levels[1]
        else
            @test sector["gap"]["status"]=="no_excited_level"
        end
    end
end

function emit(event)
    println(stderr,JSON.json(event)); flush(stderr)
end

@testset "Exact quadratic modes and selected algebraic embedding" begin
    d=Domain(Dict("field"=>"Q(zeta8)","parameters"=>Dict()))
    for coupling in (d.fractions(2),d.fractions(-2),scalar(d,Dict("constant"=>"sqrt2"))+1,d.fractions(0))
        A=[zero(coupling) coupling;-coupling zero(coupling)]
        exact=QF.algebraic_value(d,QQBarField(),QF.exact_field_value(d,coupling))
        for p in (-1,1)
            result=QF.complete_spectrum(d,A,d.fractions(0),p)
            @test result["total_states"]=="1"
            @test decoded(only(result["spectrum"])["energy"])==-p*exact/2
        end
    end
    pfaffian_matrix=matrix(d.field,[0 2 3 5;-2 0 7 11;-3 -7 0 13;-5 -11 -13 0])
    @test QF.pfaffian(d,pfaffian_matrix)==2*13-3*11+5*7
    @test QF.pfaffian(d,pfaffian_matrix[[2,1,3,4],[2,1,3,4]])==-(2*13-3*11+5*7)
end

@testset "Representative mapping, observable roots and honest failures" begin
    request=ising(3;spectrum=true)
    request["domain"]["specialization"]=Dict("J"=>1,"h"=>2)
    events=Any[]
    result=evaluate(request;observer=e->(push!(events,e);emit(e)))
    compare_spectra(result,3,1,2)
    @test all(phase->any(e->e["phase"]==phase,events),
        ("quadratic_car","quadratic_mapping","quadratic_characteristic_start","quadratic_characteristic_return",
         "quadratic_roots_start","quadratic_roots_return","quadratic_fock_states","algebra_return"))
    @test evaluate(request;observer=_->error("controlled observation failure"))==result
    observed_domain=Domain(request["domain"];observer=e->(push!(events,e);emit(e)))
    @test_throws ErrorException QF.observed(observed_domain,"quadratic_roots";degree=2,terms=3) do
        error("controlled exact-operation failure")
    end
    @test last(events)["phase"]=="quadratic_roots_failure"
    tiny=deepcopy(request);tiny["budgets"]=Dict("characters"=>1)
    stopped=evaluate(tiny;observer=emit)
    @test stopped["mapping_holds"]
    @test stopped["spectrum_coverage"]=="not_established"
    @test all(s->s["status"]=="resource_limit",stopped["spectra"])
    fail=deepcopy(request);fail["budgets"]=Dict("products"=>1)
    @test evaluate(fail;observer=emit)["status"]=="resource_limit"
    symbolic=ising(3;spectrum=true)
    @test evaluate(symbolic)["spectrum_coverage"]=="not_established"
    bad=deepcopy(request);bad["quadratic"]["majoranas"][3]=loc(1,"X")
    @test evaluate(bad)["status"]=="quadratic_mapping_not_established"
    bad=deepcopy(request);pop!(bad["quadratic"]["sectors"])
    @test evaluate(bad)["coverage"]=="incomplete_sector_cover"
    bad=deepcopy(request);push!(bad["quadratic"]["majoranas"],loc(0,"X"),loc(0,"Y"))
    @test_throws ArgumentError evaluate(bad)
    bad=deepcopy(request);bad["quadratic"]["sectors"][1]["matrix"][1][2]=7
    @test_throws ArgumentError evaluate(bad)
    bad=deepcopy(request)
    for s in bad["quadratic"]["sectors"]
        s["matrix"][1][end]=smul(-1,s["matrix"][1][end])
        s["matrix"][end][1]=smul(-1,s["matrix"][end][1])
    end
    @test !evaluate(bad)["mapping_holds"]
    bad=deepcopy(request)
    push!(bad["problem"]["operators"]["H"]["sum"],product(loc(0,"Z"),loc(1,"Z")))
    @test !evaluate(bad)["mapping_holds"]
end

if get(ENV,"SYMBOLIC_QUADRATIC_SCOPE","probe")=="full"
    @testset "All finite Ising actions and complete parity spectra" begin
        for n in (4,6)
            request=ising(n)
            @test evaluate(request;observer=emit)["status"]=="quadratic_mapping_checked"
            d=Domain(request["domain"])
            a=SymbolicOperators.Algebra(request["problem"],d)
            @test SymbolicOperators.full_matrix(a,"H")==bit_hamiltonian(n,scalar(d,sym("J")),scalar(d,sym("h")),d.fractions)
            for j in 0:n-1,kind in 0:1
                actual=SymbolicOperators.full_matrix(a,request["quadratic"]["majoranas"][2*j+kind+1])
                expected=fill(zero(d.fractions),2^n,2^n)
                for state in 0:2^n-1
                    prefix=count_ones(state>>(n-j))
                    bit=(state>>(n-1-j))&1
                    coefficient=(-1)^prefix*(kind==0 ? one(d.fractions) : d.fractions(d.zeta^2)*(-1)^bit)
                    expected[xor(state,1<<(n-1-j))+1,state+1]=coefficient
                end
                @test actual==expected
            end
            for (J,h) in ((1,2),(1,1),(1,0),(0,1),(0,0),(-1,1))
                at=deepcopy(request);at["domain"]["specialization"]=Dict("J"=>J,"h"=>h)
                at["quadratic"]["spectrum"]=true
                compare_spectra(evaluate(at;observer=emit),n,J,h)
                if (J,h)==(1,1)
                    at["quadratic"]["majoranas"][[1,2]]=at["quadratic"]["majoranas"][[2,1]]
                    at["quadratic"]["parity"]=scale(-1,at["quadratic"]["parity"])
                    permutation=vcat([2,1],collect(3:2*n))
                    for s in at["quadratic"]["sectors"]
                        s["parity"]=-s["parity"]
                        s["matrix"]=[[s["matrix"][j][k] for k in permutation] for j in permutation]
                    end
                    compare_spectra(evaluate(at;observer=emit),n,J,h;orientation=-1)
                end
            end
        end
    end
end
