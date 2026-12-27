#!/usr/bin/env julia
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "TQFTQualification.jl"))
include(joinpath(@__DIR__, "src", "SpinTorus.jl"))
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .Verify, .MatrixPresentationFixtures, Nemo, Test
const Q = Verify.QQBAR

# Every positive control first obtains its independent complete coherence
# proof. Neither a recognizable fusion ring nor successful qualification is
# allowed to replace this check. All generated source files are temporary.
function checked(labels, N, F, R; unit=first(labels))
    template = Dict{String,Any}("labels"=>labels, "unit"=>unit,
        "N"=>[Any[a,b,c,n] for ((a,b,c),n) in N],
        "unrecognised"=>String[], "multiplicity_free"=>maximum(values(N)) == 1)
    mktempdir() do directory
        path = write_document(joinpath(directory,"parent.json"),
            exact_matrix_document(template,F,R === nothing ? Dict() : R))
        @test (R === nothing ? Verify.verify_fusion_category_v2(path) : verify_braided_v2(path))[1] == :PROVED
        TQFTQualification.qualify(labels,unit,N,F,R)
    end
end

# A distinct test-only vector exercises optional arithmetic failure without
# replacing a global backend method or affecting later native qualifications.
struct ChargeFailure <: AbstractVector{QQBarFieldElem}
    values::Vector{QQBarFieldElem}
    error::Exception
end
Base.size(v::ChargeFailure) = size(v.values)
Base.getindex(v::ChargeFailure, i::Int) = v.values[i]
Verify.fermionic_charge_mod_half(s, t::ChargeFailure; progress=nothing) = throw(t.error)

@testset "metric order uses fusion dimensions, then the block labels" begin
    labels = ["1", "x", "y"]
    # Sparse dimension control, independent of the metric search.
    N = Dict(("x","x","1")=>1, ("1","x","x")=>1, ("x","x","y")=>2,
             ("y","x","x")=>2, ("y","x","y")=>1, ("x","y","x")=>1)
    F = Dict((a,b,c,d,e,e)=>1 for (a,b,c,d,e) in [
        ("x","x","x","x","1"), ("x","x","x","x","y"),
        ("x","x","x","y","y"), ("x","y","x","y","x"), ("x","1","x","y","x")])
    expected = [("x","x","x","y"), ("x","y","x","y"), ("x","x","x","x")]
    @test TQFTQualification.metric_block_keys(labels,"1",N,F) == expected
    @test isempty(TQFTQualification.metric_block_keys(labels,"1",N,Dict()))
end

@testset "selected spin projection checks every sector and preserves failed observation" begin
    labels = ["0","e","m","f"]
    label(a) = labels[a+1]
    N = Dict((label(a),label(b),label(xor(a,b)))=>1 for a in 0:3 for b in 0:3)
    F = scalar_blocks(Dict((label(a),label(b),label(c),label(xor(xor(a,b),c)),
        label(xor(a,b)),label(xor(b,c)))=>Q(1) for a in 1:3 for b in 1:3 for c in 1:3),4)
    R = scalar_blocks(Dict((label(a),label(b),label(xor(a,b)))=>Q((-1)^((a>>1)*(b&1)))
        for a in 1:3 for b in 1:3),2)
    qualification = checked(labels,N,F,R;unit="0")
    modular = qualification["interpretations"]["bosonic_modular"]["data"]
    @test modular["fermion_centralizers"] == [Dict("fermion"=>"f","simple_labels"=>["0","f"])]
    @test qualification["interpretations"]["fermionic_anyon"]["status"] == "DISPROVED"
    # All three nontrivial objects are fermions for this second braiding.
    R3 = scalar_blocks(Dict((label(a),label(b),label(xor(a,b)))=>
        Q((-1)^((a>>1)*(b&1) + (a&1)*(b&1) + (a>>1)*(b>>1))) for a in 1:3 for b in 1:3),2)
    other = checked(labels,N,F,R3;unit="0")["interpretations"]["bosonic_modular"]["data"]
    @test other["fermion_centralizers"] == [Dict("fermion"=>x,"simple_labels"=>["0",x]) for x in labels[2:end]]
    derive(data=modular; f="f", parent=["0","f"], progress=nothing) =
        SpinTorus.derive(labels,"0",N,F,f,parent,data;progress=progress)
    result = derive()
    @test result["mapping_class_actions_complete"]
    @test derive(progress=event->error("observer unavailable")) == result
    @test result["maps"]["S"]["01"]["target_sector"] == "10"
    @test result["maps"]["T"]["01"]["target_sector"] == "00"
    @test all(m["even"]["matrix"] == [[Q(1)]] for m in values(result["maps"]["S"]))
    @test all(m["odd"]["matrix"] == [] for m in values(result["maps"]["S"]))
    bad = deepcopy(modular)
    bad["normalized_S"][1][1] += 1
    @test_throws ErrorException derive(bad)
    @test_throws ErrorException derive(;f="e",parent=["0","e"])
    @test_throws ErrorException derive(;parent=["0"])
    @test_throws ErrorException SpinTorus.project((i,j)->Q(i==j),[Dict(1=>Q(2))],[Dict(1=>Q(1))],1)
    @test_throws ErrorException SpinTorus.project((i,j)->Q(i==j),[Dict(1=>Q(1)),Dict(1=>Q(1))],
        [Dict(1=>Q(1)),Dict(2=>Q(1))],2)
end

@testset "punctured contraction traces every multiplicity coordinate" begin
    # Arithmetic control for the contraction, NOT a complete category or a
    # new positive scientific example. Public consumers below/in spin_test
    # separately own the complete-category and modular premises.
    labels = ["1","f","b","x"]
    z = root_of_unity(Q,16)
    N = Dict(("b","1","b")=>1,("b","f","b")=>1,("b","x","b")=>2)
    F = Dict(("f","b","f","b","b","b")=>Dict((1,1,1,1)=>Q(-1)),
        ("f","b","x","b","b","b")=>Dict((1,i,j,1)=>Q(i == j ? (-1)^(i+1) : 0) for i in 1:2,j in 1:2))
    modular = Dict("twists"=>[Q(1),Q(-1),z,Q(1)],"quantum_dimensions"=>fill(Q(1),4),
        "total_quantum_dimension"=>Q(2),"multiplicative_central_charge"=>z)
    run(f=F;progress=nothing) = SpinTorus.punctured_s(labels,"1",N,f,"f",[3],modular;progress=progress)
    result = run()
    @test result["status"] == "PROVED"
    @test result["matrix"] == [[z^-2]]
    @test run(progress=event->error("unavailable observer")) == result
    G = matrix(Q,[1 1;1 2])
    transformed = G*diagonal_matrix([Q(1),Q(-1)])*inv(G)
    gauged = deepcopy(F)
    gauged[("f","b","x","b","b","b")] = Dict((1,i,j,1)=>transformed[i,j] for i in 1:2,j in 1:2)
    @test run(gauged) == result
    # Losing the second channel, or an incorrect F value, must not get a
    # positive punctured map merely because the ordinary S was already known.
    for key in ((1,2,2,1),(1,1,1,1))
        bad = deepcopy(F)
        bad[("f","b","x","b","b","b")][key] = Q(0)
        received = run(bad)
        @test received["status"] == "UNRESOLVED"
        @test received["matrix"] === nothing
        @test !all(values(received["checks"]))
    end
end

@testset "C2, semion and sVec have different interpretation subjects" begin
    labels = ["1", "x"]
    N = Dict(("1","1","1")=>1, ("1","x","x")=>1,
        ("x","1","x")=>1, ("x","x","1")=>1)
    for (f,r,modular,fermionic) in ((Q(1),Q(1),false,false),
            (Q(-1),root_of_unity(Q,4),true,false), (Q(1),Q(-1),false,true))
        F = scalar_blocks(Dict(("x","x","x","x","1","1")=>f),4)
        R = scalar_blocks(Dict(("x","x","1")=>r),2)
        result = checked(labels,N,F,R)
        @test result["unitarizable"]["value"] === true
        @test result["spherical"]["value"] === true
        branches = result["interpretations"]
        @test branches["state_sum"]["subject"] == "Drinfeld_center_of_input"
        @test branches["state_sum"]["data"]["bulk_total_quantum_dimension"] == 2
        @test branches["state_sum"]["data"]["bulk_S_T"] === nothing
        @test branches["state_sum"]["data"]["topological_entanglement_entropy"]["gamma_nats"]["argument"] == 2
        @test branches["bosonic_modular"]["status"] == (modular ? "PROVED" : "DISPROVED")
        @test branches["fermionic_anyon"]["status"] == (fermionic ? "PROVED" : "DISPROVED")
        if modular
            data = branches["bosonic_modular"]["data"]
            gram = Dict(k=>identity_matrix(Q,m) for (k,m) in N)
            for (sign, outcome) in ((1,"PROVED"), (-1,"DISPROVED"))
                gram[("x","x","1")][1,1] = Q(sign)
                tested = TQFTQualification.qualify(labels,"1",N,F,R;gram=gram)
                @test tested["checks"]["supplied_metric"]["outcome"] == outcome
                @test tested["unitarizable"]["value"] === true
                @test tested["interpretations"]["bosonic_modular"]["unitary"] === true
                @test tested["interpretations"]["bosonic_modular"]["data"] == data
            end
            @test isempty(data["fermion_centralizers"])
            @test data["closed_surface_dimensions"] == [Q(1),Q(2),Q(4),Q(8)]
            @test data["twists"] == [Q(1),r]
            @test data["checks"]["S_unitarity"] === true
            @test data["topological_spins_mod_1"] == [Q(0),Q(1)/4]
            @test data["topological_entanglement_entropy"]["gamma_nats"]["argument"] == sqrt(Q(2))
            @test data["absolute_chiral_central_charge"] === nothing
        end
        if fermionic
            data = branches["fermionic_anyon"]["data"]
            @test data["spin_TQFT"] == "not_selected"
            @test data["fermion_pairs"] == [["1","x"]]
            @test data["reduced"]["normalized_S"] == [[Q(1)]]
            @test data["reduced"]["twist_squares"] == [Q(1)]
            @test data["reduced"]["topological_spins_mod_half"] == [Q(0)]
            @test data["topological_spins_mod_1"] == [Q(0),Q(1)/2]
            # Bare sVec adds no intrinsic disk entropy: gamma=ln(1), not ln(sqrt(2)).
            @test data["topological_entanglement_entropy"]["gamma_nats"]["argument"] == 1
            # Exercise the actual optional calculation boundary. Algebraic
            # failure preserves the already established theory; cancellation
            # and unexpected implementation errors are not swallowed.
            for error in (DomainError(0,"optional charge control"), DivideError(),
                          OverflowError("optional charge control"))
                kept = deepcopy(data)
                kept["reduced"]["twist_squares"] = ChargeFailure(kept["reduced"]["twist_squares"],error)
                TQFTQualification.fermionic_observables!(kept)
                @test !haskey(kept,"chiral_central_charge_mod_half")
                @test kept["reduced"]["checks"]["central_charge"]["outcome"] == "UNRESOLVED"
                @test kept["reduced"]["normalized_S"] == data["reduced"]["normalized_S"]
                @test kept["reduced"]["twist_squares"] == data["reduced"]["twist_squares"]
                @test kept["torus_ground_space"] == data["torus_ground_space"]
                @test kept["topological_entanglement_entropy"] == data["topological_entanglement_entropy"]
            end
            for error in (InterruptException(), ErrorException("unexpected implementation control"))
                kept = deepcopy(data)
                kept["reduced"]["twist_squares"] = ChargeFailure(kept["reduced"]["twist_squares"],error)
                @test_throws typeof(error) TQFTQualification.fermionic_observables!(kept)
            end
        end
        nf = checked(labels,N,F,nothing)
        @test nf["interpretations"]["state_sum"]["status"] == "PROVED"
        @test all(nf["interpretations"][key]["status"] == "UNRESOLVED"
            for key in ("bosonic_modular","fermionic_anyon"))
    end
end

@testset "Fibonacci and nonunitary Yang-Lee: existence is not positive-metric guessing" begin
    labels = ["1","t"]
    N = Dict(("1","1","1")=>1, ("1","t","t")=>1,
        ("t","1","t")=>1, ("t","t","1")=>1, ("t","t","t")=>1)
    zeta10 = root_of_unity(Q,10)
    for sign in (1,-1)
        d = (Q(1) + sign*sqrt(Q(5)))/2
        F = scalar_blocks(Dict(("t","t","t","1","t","t")=>Q(1),
            ("t","t","t","t","1","1")=>1/d,
            ("t","t","t","t","1","t")=>sqrt(1/d),
            ("t","t","t","t","t","1")=>sqrt(1/d),
            ("t","t","t","t","t","t")=>-1/d),4)
        # Galois conjugation zeta10 -> zeta10^3 exchanges the two dimensions.
        power = sign == 1 ? 1 : 3
        R = scalar_blocks(Dict(("t","t","1")=>zeta10^(6*power),
            ("t","t","t")=>zeta10^(3*power)),2)
        result = checked(labels,N,F,R)
        @test result["unitarizable"]["value"] === (sign == 1)
        @test result["checks"]["pseudo_unitary"] === (sign == 1)
        @test result["checks"]["spherical"]["quantum_dimensions"]["t"] == d
        branch = result["interpretations"]["bosonic_modular"]
        @test branch["status"] == "PROVED"
        @test branch["unitary"] === (sign == 1)
        gram = Dict(k=>identity_matrix(Q,m) for (k,m) in N)
        gram[("t","t","1")][1,1] = Q(-1)
        tested = TQFTQualification.qualify(labels,"1",N,F,R;gram=gram)
        @test tested["checks"]["supplied_metric"]["outcome"] == "DISPROVED"
        @test tested["unitarizable"] == result["unitarizable"]
        if sign == 1
            @test tested["checks"]["identity_metric"]["outcome"] == "PROVED"
        else
            @test !any(haskey(tested["checks"], k) for k in ("identity_metric","diagonal_metric","full_metric"))
        end
        @test tested["interpretations"]["bosonic_modular"]["data"] == branch["data"]
        # Independent low-degree QQbar replay of the same predicates that
        # production now evaluates in its checked common coefficient field.
        s = matrix(Q,[branch["data"]["normalized_S"][i][j] for i in 1:2,j in 1:2])
        t = diagonal_matrix(branch["data"]["twists"])
        @test s*s == identity_matrix(Q,2)
        @test (s*t)^3 == branch["data"]["multiplicative_central_charge"]*s*s
        @test s == matrix(Q,[1 d; d -1])/sqrt(1+d^2)
        observed = Verify.derive_modular_data_v2(labels,"1",N,
            Dict(zip(labels,branch["data"]["twists"])),
            Dict("quantum_dimensions"=>Dict("1"=>Q(1),"t"=>d));
            transparent=["1"],require_unitary=sign == 1,
            progress=event->error("observer unavailable"))
        @test observed[1] == :PROVED
        @test observed[3]["normalized_S"] == branch["data"]["normalized_S"]
        bad_child = Dict("quantum_dimensions"=>Dict("1"=>Q(1),"t"=>Q(3)/2))
        bad = Verify.derive_modular_data_v2(labels,"1",N,
            Dict(zip(labels,branch["data"]["twists"])),bad_child;
            transparent=["1"],require_unitary=sign == 1)
        @test bad[1] == :UNRESOLVED
        @test branch["data"]["closed_surface_dimensions"] == Q.([1,2,5,15])
        @test haskey(branch["data"],"chiral_central_charge_mod_8") == (sign == 1)
        @test haskey(branch["data"],"topological_entanglement_entropy") == (sign == 1)
        @test haskey(result["interpretations"]["state_sum"]["data"],"topological_entanglement_entropy") == (sign == 1)
        @test result["interpretations"]["state_sum"]["status"] == "PROVED"
        @test result["checks"]["coherence_reverified"] === false
        if sign == -1
            # A contradictory alleged positive premise is not allowed to
            # override the independent non-pseudounitarity obstruction.
            @test_throws ErrorException TQFTQualification.qualify(labels,"1",N,F,R;
                metric_check=Dict("outcome"=>"PROVED","data"=>Dict("compatible_unitarity"=>true)))
        end
    end
end

@testset "fermionic central charge from orbit matrices" begin
    # The orbit data for a modular factor times sVec coincide with S and
    # squared twists of that factor. Compare to its ordinary Gauss sum.
    d = (Q(1)+sqrt(Q(5)))/2
    fib = matrix(Q,[1 d; d -1])/sqrt(1+d^2)
    z = root_of_unity(Q,5)^2
    for t in (z,conj(z))
        r, witness = Verify.fermionic_charge_mod_half(fib,[Q(1),t^2])
        xi = (1+d^2*t)/sqrt(1+d^2)
        @test witness["exp_minus_4pi_i_c"] == conj(xi)^16
        @test r == (t == z ? Q(3)/10 : Q(1)/5)
        @test length(witness["conjugations"]) > 1
    end
    # A non-split PSU(2)_6 orbit has c=9/4 mod 1/2, inherited from SU(2)_6.
    h = Q(1)+sqrt(Q(2))
    psu = matrix(Q,[1 h; h -1])/sqrt(1+h^2)
    @test first(Verify.fermionic_charge_mod_half(psu,Q.([1,-1]))) == Q(1)/4
    @test Verify.fermionic_charge_mod_half(psu,[Q(1),z]) === nothing
    @test Verify.fermionic_charge_mod_half(psu,Q.([1,2])) === nothing
end

@testset "multiplicity-two category and nonorthonormal gauge" begin
    path = joinpath(@__DIR__,"..","fixtures","mult_control_a4.spec.json")
    @test verify_braided_v2(path)[1] == :PROVED
    loaded = Verify._load_matrix_spec_envelope(path;native_field=false,read_only=true)
    labels,unit,N,F,R = loaded.data
    @test maximum(values(N)) == 2
    result = TQFTQualification.qualify(labels,unit,N,F,R)
    @test result["spherical"]["value"] === true
    @test result["interpretations"]["state_sum"]["status"] == "PROVED"
    @test result["interpretations"]["bosonic_modular"]["status"] == "DISPROVED"
    @test result["interpretations"]["fermionic_anyon"]["status"] == "DISPROVED"
    @test result["unitarizable"]["value"] === true
    @test result["checks"]["diagonal_metric"]["outcome"] == "PROVED"
    @test haskey(result["interpretations"]["state_sum"]["data"],"topological_entanglement_entropy")

    gram = Dict(k=>(unit in (k[1],k[2]) || k[3] != "3" ? 1 : 3)*identity_matrix(Q,n)
        for (k,n) in N if n > 0)
    metric = Verify.verify_compatible_unitary_witness_v2(labels,unit,N,F,gram;RM=R)
    @test metric[1] == :PROVED
    phases = String[]
    reused = TQFTQualification.qualify(labels,unit,N,F,R;
        metric_check=Dict("outcome"=>string(metric[1]),"reason"=>metric[2],"data"=>metric[3]),
        progress=event->push!(phases,event.phase))
    @test reused["unitarizable"]["value"] === true
    @test reused["checks"]["metric_reused"] === true
    @test reused["checks"]["metric"]["data"] == metric[3]
    @test reused["interpretations"]["state_sum"]["data"]["topological_entanglement_entropy"]["gamma_nats"]["argument"] == 12
    @test !haskey(reused["checks"],"identity_metric")
    @test !("UNITARY_METRIC_POSITIVITY" in phases)
    @test !("UNITARY_ASSOCIATOR_ISOMETRY" in phases)
    @test !("UNITARY_BRAIDING_ISOMETRY" in phases)

    # The identity metric fails after rescaling, but a diagonal one is recovered.
    gauge = Dict(k=>(k[1] == unit || k[2] == unit ? 1 : 2)*identity_matrix(Q,n) for (k,n) in N)
    Fg,Rg = gauge_tables(labels,unit,N,F,R,gauge)
    changed = checked(labels,N,Fg,Rg;unit=unit)
    @test changed["unitarizable"]["value"] === true
    @test changed["checks"]["diagonal_metric"]["outcome"] == "PROVED"
    @test changed["checks"]["identity_metric"]["outcome"] == "DISPROVED"
    @test changed["spherical"]["value"] === true
    @test changed["interpretations"]["state_sum"]["status"] == "PROVED"
    @test haskey(changed["interpretations"]["state_sum"]["data"],"topological_entanglement_entropy")

    # A genuine change mixing multiplicity indices needs non-diagonal blocks.
    gauge[("3","3","3")] = matrix(Q, [1 1; 0 1])
    Fg,Rg = gauge_tables(labels,unit,N,F,R,gauge)
    mixed = checked(labels,N,Fg,Rg;unit=unit)
    @test mixed["unitarizable"]["value"] === true
    @test mixed["checks"]["diagonal_metric"]["outcome"] == "UNRESOLVED"
    @test mixed["checks"]["full_metric"]["outcome"] == "PROVED"
    @test mixed["interpretations"]["bosonic_modular"]["status"] == "DISPROVED"
    @test mixed["interpretations"]["fermionic_anyon"]["status"] == "DISPROVED"
    @test mixed["interpretations"]["state_sum"]["data"] == result["interpretations"]["state_sum"]["data"]
    transported = Dict(k=>transpose(inv(gauge[k]))*block*inv(gauge[k]) for (k,block) in gram)
    supplied = TQFTQualification.qualify(labels,unit,N,Fg,Rg;gram=transported)
    @test supplied["checks"]["supplied_metric"]["outcome"] == "PROVED"
    @test supplied["unitarizable"]["value"] === true
    @test supplied["interpretations"]["bosonic_modular"]["status"] == "DISPROVED"
    @test supplied["interpretations"]["fermionic_anyon"]["status"] == "DISPROVED"
    rejected = TQFTQualification.qualify(labels,unit,N,Fg,Rg;gram=gram)
    @test rejected["checks"]["supplied_metric"]["outcome"] == "DISPROVED"
    @test rejected["unitarizable"]["value"] === true
    @test rejected["checks"]["full_metric"] == mixed["checks"]["full_metric"]
    # Test a complex, non-triangular change of basis independently of the
    # positive-definiteness checker. Object scaling can change the norm.
    z = root_of_unity(Q,4)
    gauge[("3","3","3")] = matrix(Q,[Q(2) z; Q(1) Q(1)])
    Fg,Rg = gauge_tables(labels,unit,N,F,R,gauge)
    events = Any[]
    mixed = TQFTQualification.qualify(labels,unit,N,Fg,Rg;progress=e->push!(events,e))
    @test mixed["checks"]["full_metric"]["outcome"] == "PROVED"
    G = mixed["checks"]["full_metric"]["gram"]["3|3|3"]
    V = inv(gauge[("3","3","3")])
    expected = transpose(map_entries(conj,V))*V
    @test all(G[i][j]*expected[1,1] == G[1][1]*expected[i,j] for i in 1:2,j in 1:2)
    @test any(e->e.phase=="MULTIPLICITY_METRIC_SHAPES",events)
    @test any(e->e.phase=="UNITARY_BRAIDING_ISOMETRY" && e.state=="RETURNED",events)
end

@testset "linear constraints on two multiplicity spaces" begin
    # A single synthetic associator tests the linear solver in isolation.
    # No category or coherence verdict is inferred from this block.
    first = ("a","a","z")
    second = ("z","b","d")
    reverse = ("b","z","d")
    N = Dict(first=>3,second=>2,reverse=>2)
    labels = ["a","b","z","d"]
    append!(labels,["f$j" for j in 1:6])
    for j in 1:6
        N[("a","b","f$j")] = N[("a","f$j","d")] = 1
    end
    z = root_of_unity(Q,4)
    T = matrix(Q,[1 1 0; 0 1 2; 0 0 1])
    V = matrix(Q,[Q(1) z; Q(0) Q(1)])
    exchange(M) = Dict((i,j)=>M[i,j] for i in 1:nrows(M), j in 1:ncols(M))
    R = Dict(first=>exchange(identity_matrix(Q,3)),reverse=>exchange(inv(V)),second=>exchange(V))
    # Exchange alone leaves a family of forms. No unique proposal is justified.
    @test TQFTQualification.metric_shapes(labels,"unit",N,Dict(),R) === nothing
    v = matrix(Q,6,1,collect(1:6))
    orthogonal = identity_matrix(Q,6) - (Q(2)/Q(91))*v*transpose(v)
    M = kronecker_product(T,V)*orthogonal
    F = Dict(("a","a","b","d","z","f$j")=>
        Dict((i,k,1,1)=>M[2*(i-1)+k,j] for i in 1:3, k in 1:2) for j in 1:6)
    G = TQFTQualification.metric_shapes(labels,"unit",N,F,R)
    @test G !== nothing
    @test G[first] == transpose(inv(T))*inv(T)
    @test G[second] == transpose(map_entries(conj,inv(V)))*inv(V)
    @test G[reverse] == identity_matrix(Q,2)
end

@testset "non-self-dual fermionic data do not invent a spin theory" begin
    labels = ["a$i" for i in 0:5]
    label(i) = labels[mod(i,6)+1]
    N = Dict((label(a),label(b),label(a+b))=>1 for a in 0:5 for b in 0:5)
    F = scalar_blocks(Dict((label(a),label(b),label(c),label(a+b+c),label(a+b),label(b+c))=>Q(1)
        for a in 1:5 for b in 1:5 for c in 1:5),4)
    zeta = root_of_unity(Q,6)
    R = scalar_blocks(Dict((label(a),label(b),label(a+b))=>zeta^(a*b) for a in 1:5 for b in 1:5),2)
    result = checked(labels,N,F,R)
    @test result["unitarizable"]["value"] === true
    @test result["interpretations"]["bosonic_modular"]["status"] == "DISPROVED"
    branch = result["interpretations"]["fermionic_anyon"]
    @test branch["status"] == "PROVED"
    data = branch["data"]
    @test data["local_fermion"] == "a3"
    @test data["fermion_action"] == [label(a+3) for a in 0:5]
    @test data["twists"] == [zeta^(a*a) for a in 0:5]
    S = matrix(Q,[data["normalized_premodular_S"][i][j] for i in 1:6,j in 1:6])
    @test rank(S) == 3
    @test all(S[i,j] == S[mod(i+2,6)+1,j] for i in 1:6 for j in 1:6)
    @test data["spin_TQFT"] == "not_selected"
    @test data["chiral_central_charge_mod_half"] == 0
    sectors = data["torus_ground_space"]["sectors"]
    @test all(sectors[k]["dimensions"] == Dict("even"=>3,"odd"=>0,"total"=>3) for k in ("00","01","10"))
    @test sectors["11"]["dimensions"] == Dict("total"=>3)
    @test !haskey(data,"closed_surface_dimensions")
    @test !haskey(data,"chiral_central_charge_mod_8")
    reduced = data["reduced"]
    @test reduced["representatives"] == ["a0","a1","a2"]
    @test reduced["duals"] == ["a0","a2","a1"]
    @test reduced["twist_squares"] == [zeta^(2*a*a) for a in 0:2]
    @test reduced["topological_spins_mod_half"] == [Q(0),Q(1)/6,Q(1)/6]
    @test reduced["total_quantum_dimension"] == sqrt(Q(3))
    @test data["topological_entanglement_entropy"]["gamma_nats"]["argument"] == sqrt(Q(3))
    @test reduced["checks"]["Verlinde_coefficients"] == 27

    # These are local derived-data adverse controls on an independently
    # verified category, not a second coherence verifier.
    theta = Dict(zip(labels,data["twists"]))
    d = Dict(a=>Q(1) for a in labels)
    derive(N_,theta_,S_; f="a3") = Verify.derive_fermion_orbit_data_v2(
        labels,"a0",N_,theta_,d,f,sqrt(Q(6)),S_;require_unitary=true)
    @test derive(N,theta,S)[1] == :PROVED
    @test derive(N,theta,S;f="a0")[1] == :UNRESOLVED
    @test derive(N,merge(theta,Dict("a4"=>Q(1))),S)[1] == :UNRESOLVED
    @test derive(N,theta,2*S)[1] == :UNRESOLVED
    badN = copy(N)
    badN[("a1","a1","a2")] = 2
    @test derive(badN,theta,S)[1] == :UNRESOLVED
    badS = deepcopy(S)
    badS[1,2] += 1
    @test derive(N,theta,badS)[1] == :UNRESOLVED
end
