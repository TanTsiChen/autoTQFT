#!/usr/bin/env julia
# Exact matrix-hexagon controls. Rep(A4) is constructed independently from
# explicit finite-group representations and the symmetric tensor-factor flip
# by the retained historical producer, now reproduced exactly by
# autotqft.completion.representations.alternating_four. This checker sees only
# the resulting exact F/R coordinates.
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Verify
using .GaugeClasses
using Nemo
using Test
import JSON

const Q = Nemo.QQBarField()
const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")

include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures

@testset "owned JSON tree and private read-only matrix storage" begin
    parsed = JSON.parse("{\"a\":[{\"b\":1}]}", dicttype=Verify.SpecIO._UniqueJSONDict)
    outer, array, inner = parsed.data, parsed["a"], parsed["a"][1].data
    plain = Verify.SpecIO._plain_json(parsed)
    @test plain === outer
    @test plain["a"] === array
    @test plain["a"][1] === inner
    @test plain == Dict("a" => [Dict("b" => 1)])
    @test_throws SystemError Verify.load_spec_document(
        joinpath(@__DIR__, "..", "fixtures", "not-a-specification"))
end

@testset "matrix pooling changes storage, not values or predicates" begin
    labels = ["1", "x", "y"]
    label(a) = labels[mod(a,3)+1]
    root = Verify.SpecIO.rebuild_exact(Dict("coeffs" => [1,1,1],
        "root_order" => Verify.Exact.EXACT_ROOT_ORDER, "root_index" => 1))
    document = Dict{String,Any}(
        "schema" => "spec@v3", "indexing" => "multiplicity@v2",
        "labels" => labels, "unit" => "1",
        "N" => [[label(a),label(b),label(a+b),1] for a in 0:2 for b in 0:2],
        "F" => Dict(join((label(a),label(b),label(c),label(a+b+c),
                          label(a+b),label(b+c),1,1,1,1), "|") => Dict("rat" => [1,1])
                    for a in 1:2 for b in 1:2 for c in 1:2),
        "R" => Dict(join((label(a),label(b),label(a+b),1,1), "|") =>
                        Verify.SpecIO.serialize_qqbar(root^(a*b))
                    for a in 1:2 for b in 1:2))
    original = deepcopy(document)
    owned = Verify._load_matrix_spec_envelope("unused"; document=document)
    shared = Verify._load_matrix_spec_envelope("unused"; document=document, read_only=true)
    @test owned.data == shared.data
    @test document == original
    @test length(Set(objectid(block) for block in values(owned.data[4]))) == 8
    @test length(Set(objectid(block) for block in values(shared.data[4]))) == 1
    @test length(Set(objectid(value) for block in values(shared.data[4]) for value in values(block))) == 1
    keys_f = collect(keys(owned.data[4]))
    first_value = owned.data[4][keys_f[1]][(1,1,1,1)]
    second_value = owned.data[4][keys_f[2]][(1,1,1,1)]
    @test first_value !== second_value
    Nemo.zero!(first_value)
    @test isone(second_value)
    @test all(isone(value) for block in values(shared.data[4]) for value in values(block))
    owned = Verify._load_matrix_spec_envelope("unused"; document=document)
    before = deepcopy(shared.data)
    for loaded in (owned, shared)
        @test first(Verify._verify_fusion_category_v2_loaded(loaded)) == :PROVED
        @test first(Verify._verify_braided_after_fusion_v2_loaded(loaded)) == :PROVED
    end
    @test shared.data == before
    image = Verify._matrix_coefficient_image(shared.data[4])
    transported = Verify._transport_matrix_values(shared.data[4], image.values)
    @test length(Set(objectid(block) for block in values(transported))) == 1
    @test all(isone(value) for block in values(transported) for value in values(block))
    @test isempty(Verify._transport_matrix_values(empty(shared.data[5]), image.values))
    for change in (:missing, :bad_f, :bad_r)
        bad = deepcopy(document)
        if change == :missing
            delete!(bad["F"], first(keys(bad["F"])))
        else
            table = bad[change == :bad_f ? "F" : "R"]
            table[first(keys(table))] = Dict("rat" => [2,1])
        end
        outcomes = map((false, true)) do read_only
            loaded = Verify._load_matrix_spec_envelope("unused"; document=bad, read_only=read_only)
            f = Verify._verify_fusion_category_v2_loaded(loaded)
            first(f) == :PROVED ? Verify._verify_braided_after_fusion_v2_loaded(loaded) : f
        end
        @test outcomes[1] == outcomes[2]
        @test first(outcomes[1]) != :PROVED
    end
    # Genuine multiplicity, mixed blocks and zeros exercise the same owner.
    a4 = Verify._load_matrix_spec_envelope(FIXTURE; read_only=true)
    a4_before = deepcopy(a4.data)
    @test a4.data == Verify._load_matrix_spec_envelope(FIXTURE).data
    @test first(Verify._verify_fusion_category_v2_loaded(a4)) == :PROVED
    @test first(Verify._verify_braided_after_fusion_v2_loaded(a4)) == :PROVED
    @test a4.data == a4_before
end

@testset "one exact sparse N view, original document unchanged" begin
    original = Verify.load_spec_document(FIXTURE)
    baseline = Verify._load_matrix_spec_envelope(FIXTURE)
    labels, unit, n, f, r = baseline.data
    zero_row = only([Any[a,b,c,0] for a in labels[1:1] for b in labels[1:1]
                     for c in labels[2:2]])
    for extra in ([zero_row], [Any[a,b,c,0] for a in labels for b in labels for c in labels
                              if !haskey(n,(a,b,c))])
        document = deepcopy(original)
        append!(document["N"], extra)
        reverse!(document["N"])
        saved = deepcopy(document)
        loaded = Verify._load_matrix_spec_envelope("unused"; document=document)
        @test loaded.data == baseline.data
        @test document == saved
    end
    for extra in ([zero_row, zero_row], [zero_row, Any[zero_row[1:3]...,1]],
                  [Any[zero_row[1:3]...,false]], [Any[zero_row[1:3]...,-1]],
                  [Any[zero_row[1:3]...,0.0]], [Any["unknown",zero_row[2:4]...]])
        document = deepcopy(original)
        append!(document["N"], extra)
        @test_throws Verify.SpecificationInputError Verify._load_matrix_spec_envelope("unused"; document=document)
    end
    # Process-local C1 snapshots own a sparse value function, even when a
    # mathematical caller supplies explicit zeros and mutable BigInts directly.
    owned = Dict(key => BigInt(value) for (key,value) in n)
    owned[Tuple(zero_row[1:3])] = BigInt(0)
    loaded = merge(baseline, (data=(copy(labels),unit,owned,f,r),))
    key = Verify._based_ring_domain_key(loaded)
    @test key == Verify._based_ring_domain_key(baseline)
    @test length(key[3]) == length(n)
    domain = Verify._certify_based_ring_domain_loaded(loaded).domain
    @test Verify._consume_based_ring_domain(baseline,domain) === nothing
    loaded.data[1][2] = "changed"
    @test key != Verify._based_ring_domain_key(loaded)
    loaded.data[1][2] = labels[2]
    @test key == Verify._based_ring_domain_key(loaded)
    Base.GMP.MPZ.set!(owned[first(keys(n))], BigInt(19))
    @test key == Verify._based_ring_domain_key(baseline)
    @test_throws ErrorException Verify._consume_based_ring_domain(loaded,domain)
end

function compare_hexagon_arithmetic(path)
    loaded = Verify._load_matrix_spec_envelope(path)
    events = []
    field = Verify._verify_braided_after_fusion_v2_loaded(
        loaded; progress=e->push!(events,e))
    algebraic = Verify._verify_matrix_hexagons(loaded, Verify.QQBAR)
    @test field == algebraic
    @test Verify._verify_braided_after_fusion_v2_loaded(
        loaded; progress=e->error("observer failure")) == field
    @test any(e->e.phase=="MATRIX_COEFFICIENT_IMAGE_REPLAY" &&
        e.state=="RETURNED", events)
    if field[1] == :PROVED
        terminal = only(filter(e->e.phase=="MATRIX_HEXAGON" &&
            e.state=="RETURNED", events))
        @test terminal.completed == terminal.total > 0
    end
end

@testset "field equations do not adjoin unused conjugates" begin
    CF=Verify.CoefficientFields
    P,t=polynomial_ring(QQ,"t")
    K,a=number_field(t^3-2,"a";cached=false)
    theta=Verify.SpecIO.rebuild_exact(Dict("coeffs"=>[-2,0,0,1],
        "root_order"=>Verify.Exact.EXACT_ROOT_ORDER,"root_index"=>2))
    @test !isreal(theta)
    exact(v)=CF.embedded_value(K,theta,v)
    encode(v)=Verify.SpecIO.serialize_qqbar(exact(v))
    label(x)="o"*string(mod(x,3))
    u(x,y)=Int((mod(x,3),mod(y,3))==(1,2))
    # A non-orthogonal vertex gauge of Vec(C3), in a field not stable under
    # conjugation. The F/R equations and splitting maps only need Q(theta).
    F=Dict(join((label(x),label(y),label(z),label(x+y+z),label(x+y),label(y+z),1,1,1,1),"|")=>
        a^(u(x,y)+u(x+y,z)-u(y,z)-u(x,y+z)) for x in 1:2 for y in 1:2 for z in 1:2)
    R=Dict(join((label(x),label(y),label(x+y),1,1),"|")=>a^(u(x,y)-u(y,x))
        for x in 1:2 for y in 1:2)
    document=Dict("schema"=>"spec@v3","indexing"=>"multiplicity@v2",
        "labels"=>label.(0:2),"unit"=>label(0),
        "N"=>[[label(x),label(y),label(x+y),1] for x in 0:2 for y in 0:2],
        "F"=>Dict(k=>encode(v) for (k,v) in F),"R"=>Dict(k=>encode(v) for (k,v) in R))
    coordinates=Dict{typeof(Q(0)),Any}(exact(v)=>v
        for v in vcat(collect(values(F)),collect(values(R))))
    home=CF.CoefficientHome("test",K,theta,coordinates,nothing)
    values_by_block=Dict(:all=>Dict(enumerate(collect(keys(coordinates)))))
    original=deepcopy(coordinates)
    plain=Verify._matrix_coefficient_image(values_by_block;conjugate_inputs=false)
    conjugated=Verify._matrix_coefficient_image(values_by_block)
    @test Verify.Hecke.absolute_degree(plain.field)==3
    @test Verify.Hecke.absolute_degree(conjugated.field)==6
    @test plain.conjugates===nothing
    @test length(plain.values)==4
    @test length(conjugated.values)==6
    for v in keys(coordinates)
        @test CF.embedded_value(plain.field,plain.embedding_root,plain.values[v])==v
        @test CF.embedded_value(conjugated.field,conjugated.embedding_root,
            conjugated.conjugates[conjugated.values[v]])==conj(v)
    end
    # Omitting a genuinely needed conjugate still fails for the original
    # row-isometry consumer; the new choice is not an input-validation bypass.
    @test_throws ErrorException Verify._matrix_coefficient_image(values_by_block;coefficient_home=home)
    loaded=Verify._load_matrix_spec_envelope("unused";document=document)
    @test first(Verify._verify_fusion_category_v2_loaded(loaded))==:PROVED
    reference=Verify._verify_matrix_hexagons(loaded,Q)
    @test first(reference)==:PROVED
    for proposal in (nothing,home)
        observed=[]
        @test Verify._verify_braided_after_fusion_v2_loaded(loaded;
            coefficient_home=proposal,progress=e->push!(observed,e))==reference
        prepared=only(e for e in observed if e.phase=="MATRIX_COEFFICIENT_IMAGE_REPLAY" && e.state=="RETURNED")
        @test prepared.total==prepared.completed==4
        proposal===nothing || @test !any(startswith(e.phase,"COEFFICIENT_HOME_RELATIVE_") for e in observed)
    end
    @test coordinates==original
    wrong=copy(coordinates); wrong[theta]=K(1)
    bad=CF.CoefficientHome("test",K,theta,wrong,nothing)
    @test_throws ErrorException Verify._verify_braided_after_fusion_v2_loaded(loaded;coefficient_home=bad)
    splittings=Dict("simple_modules"=>[Dict("label"=>label(x),"vector_space_dimension"=>1) for x in 0:2],
        "fusion_basis"=>Dict("indexing"=>"multiplicity@v2",
            "channels"=>[Dict("labels"=>[label(x),label(y),label(x+y)],
                "injections"=>[[[encode(a^u(x,y))]]]) for x in 0:2 for y in 0:2]))
    observed=[]
    @test occursin("complete splitting basis",last(Verify._verify_fusion_category_v2_loaded(
        loaded;splitting_basis=splittings,progress=e->push!(observed,e))))
    prepared=only(e for e in observed if e.phase=="MATRIX_COEFFICIENT_IMAGE_REPLAY" && e.state=="RETURNED")
    @test prepared.total==prepared.completed==4
    @test !any(e.phase=="MATRIX_PENTAGON" for e in observed)
end

@testset "complete matrix F domain cardinality" begin
    function dense_count(labels, unit, n)
        nv(a,b,c) = BigInt(get(n, (a,b,c), 0))
        sum(nv(a,b,e)*nv(e,c,d)*nv(b,c,f)*nv(a,f,d)
            for a in labels for b in labels for c in labels if unit ∉ (a,b,c)
            for d in labels for e in labels for f in labels; init=BigInt(0))
    end
    labels = ["1", "x"]
    triples = [(a,b,c) for a in labels for b in labels for c in labels]
    # Exhaust all 3^8 tensors, including nonassociative and nonunital input:
    # the count itself must not borrow a validity assumption from its caller.
    for values in Iterators.product(ntuple(_ -> 0:2, 8)...)
        n = Dict(zip(triples, values))
        @test Verify._matrix_f_coordinate_count(labels,"1",n) == dense_count(labels,"1",n)
    end
    n = Dict(triple => 10^10 for triple in triples)
    @test Verify._matrix_f_coordinate_count(labels,"1",n) == dense_count(labels,"1",n) > typemax(Int)
    @test Verify._matrix_f_coordinate_count(["1"],"1",Dict(("1","1","1")=>1)) == 0
    loaded = Verify._load_matrix_spec_envelope(FIXTURE)
    labels, unit, n, f, r = loaded.data
    events = []
    @test Verify._matrix_f_coordinate_count(labels,unit,n;progress=e->push!(events,e)) == 123
    @test Verify._matrix_f_coordinate_count(labels,unit,n;progress=e->error("observer failure")) == 123
    @test first(events).state == "STARTED" && last(events).state == "RETURNED"
    @test last(events).completed == last(events).total == 27
    # An extra inadmissible entry cannot replace a missing admissible entry
    # merely by preserving the count. Unit entries cannot fill the hole either.
    base = first(keys(f)); index = first(keys(f[base]))
    for substitution in (:out_of_bounds, :unit)
        changed = deepcopy(f)
        delete!(changed[base],index)
        if substitution == :out_of_bounds
            changed[base][(99,1,1,1)] = Q(1)
        else
            changed[(unit,unit,unit,unit,unit,unit)] = Dict((1,1,1,1)=>Q(1))
        end
        bad = merge(loaded,(data=(labels,unit,n,changed,r),))
        expected = substitution == :out_of_bounds ? :INPUT_INVALID : :INPUT_INCOMPLETE
        @test first(Verify._verify_fusion_category_v2_loaded(bad)) == expected
    end
end

@testset "scalar embedding agrees with the scalar hexagon" begin
    work = mktempdir()
    scalar_doc = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => "SEMION_MATRIX_EMBEDDING",
        "cat" => "control",
        "labels" => ["1", "s"],
        "unit" => "1",
        "N" => Any[
            Any["1", "1", "1", 1],
            Any["1", "s", "s", 1],
            Any["s", "1", "s", 1],
            Any["s", "s", "1", 1]],
        "F" => Dict(
            "s|s|s|s|1|1" =>
                Dict("rat" => Any[-1, 1])),
        "R" => Dict(
            "s|s|1" => Dict(
                "coeffs" => Any[1, 0, 1],
                "root_order" => Verify.Exact.EXACT_ROOT_ORDER,
                "root_index" => 2)),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
    scalar_path = write_document(
        joinpath(work, "semion-scalar.json"), scalar_doc)
    scalar = Verify.verify_braided(scalar_path)
    @test scalar[1] == :PROVED
    lifted = deepcopy(scalar_doc)
    lifted["indexing"] = "multiplicity@v2"
    lifted["F"] = Dict(
        key * "|1|1|1|1" => value
        for (key, value) in lifted["F"])
    lifted["R"] = Dict(
        key * "|1|1" => value
        for (key, value) in lifted["R"])
    lifted_path = write_document(
        joinpath(work, "semion-matrix.json"), lifted)
    @test Verify.verify_braided_v2(lifted_path)[1] ==
          scalar[1]
    # F is rational while R needs i: mapping only the F alphabet is invalid.
    compare_hexagon_arithmetic(lifted_path)
    CF=Verify.CoefficientFields
    imaginary=sqrt(Q(-1))
    f_home=CF.relative_coefficient_home(Q.([-1,0,1]);descriptor=false)
    full_home=CF.relative_coefficient_home([Q(-1),Q(0),Q(1),imaginary,-imaginary];descriptor=false)
    for home in (f_home,full_home)
        events=[]
        @test Verify.verify_braided_v2(lifted_path;coefficient_home=home,
            progress=e->push!(events,e))==Verify.verify_braided_v2(lifted_path)
        @test Verify.verify_braided_v2(lifted_path;coefficient_home=home,
            progress=_e->error("broken coordinate observer"))[1]==:PROVED
        terminal=only(e for e in events if e.phase=="MATRIX_HEXAGON" && e.state=="RETURNED")
        @test terminal.completed==terminal.total==16
        # The F-only field must extend; a supplied complete field must not be
        # rediscovered. Both use the exact image checks and full equations.
        @test any(e->startswith(e.phase,"COEFFICIENT_HOME_"),events)==(home===f_home)
    end
    loaded=Verify._load_matrix_spec_envelope(lifted_path)
    for damage in (:missing_conjugate,:wrong_image)
        coordinates=copy(full_home.val2field)
        damage==:missing_conjugate ? delete!(coordinates,-imaginary) :
            (coordinates[imaginary]=full_home.field(1))
        proposed=CF.CoefficientHome(full_home.route,full_home.field,
            full_home.embedding_root,coordinates,full_home.descriptor)
        if damage==:missing_conjugate
            @test Verify.verify_braided_v2(lifted_path;coefficient_home=proposed)[1]==:PROVED
        else
            @test_throws ErrorException Verify._verify_braided_after_fusion_v2_loaded(
                loaded;coefficient_home=proposed)
        end
    end
    wrong = deepcopy(lifted)
    wrong["R"]["s|s|1|1|1"] = Dict("rat"=>[1,1])
    wrong_path = write_document(joinpath(work,"semion-wrong-R.json"),wrong)
    @test Verify.verify_braided_v2(wrong_path)[1] == :DISPROVED
    @test Verify.verify_braided_v2(wrong_path;coefficient_home=full_home)[1] == :DISPROVED
    compare_hexagon_arithmetic(wrong_path)
    # The discarded v1-to-v2 test driver also exercised altered/missing F.
    # Keep those scientific sentinels on the single maintained input format.
    for (name, value, expected) in (
            ("altered-F", Dict("rat"=>[3,1]), :DISPROVED),
            ("missing-F", nothing, :INPUT_INCOMPLETE))
        changed = deepcopy(lifted)
        key = only(keys(changed["F"]))
        value === nothing ? delete!(changed["F"],key) : (changed["F"][key]=value)
        path = write_document(joinpath(work,name*".json"),changed)
        @test first(Verify.verify_fusion_category_v2(path)) == expected
    end
    duplicate = joinpath(work,"duplicate-member.json")
    write(duplicate,"{\"schema\":\"spec@v3\","*read(lifted_path,String)[2:end])
    @test first(Verify.verify_fusion_category_v2(duplicate)) == :INPUT_INVALID
    retired = deepcopy(lifted)
    retired["schema"] = "spec@v2"
    delete!(retired,"indexing")
    @test first(Verify.verify_fusion_category_v2(
        write_document(joinpath(work,"retired-v2.json"),retired))) == :INPUT_INVALID
end

@testset "order-three pullback direction" begin
    labels = ["1", "a", "b", "c"]
    unit = "1"
    bits = Dict(
        "1" => (0, 0), "a" => (1, 0),
        "b" => (0, 1), "c" => (1, 1))
    label_of = Dict(value => key for (key, value) in bits)
    product(x, y) = label_of[(
        xor(bits[x][1] == 1, bits[y][1] == 1) ? 1 : 0,
        xor(bits[x][2] == 1, bits[y][2] == 1) ? 1 : 0)]
    Nd = Dict(
        (a, b, product(a, b)) => 1
        for a in labels for b in labels)
    cocycle(a, b, c) =
        isodd(bits[a][1] * bits[b][1] * bits[c][1]) ?
            Q(-1) : Q(1)
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for a in labels, b in labels, c in labels
        unit in (a, b, c) && continue
        d = product(product(a, b), c)
        e = product(a, b)
        f = product(b, c)
        FM[(a, b, c, d, e, f)] =
            Dict((1, 1, 1, 1) => cocycle(a, b, c))
    end
    template = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => "V4_ORDER_THREE_PULLBACK",
        "cat" => "control",
        "labels" => labels,
        "unit" => unit,
        "N" => Any[
            Any[a, b, product(a, b), 1]
            for a in labels for b in labels],
        "F" => Dict{String,Any}(),
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
    work = mktempdir()
    source_path = write_document(
        joinpath(work, "v4-source.json"),
        exact_matrix_document(template, FM, Dict()))
    @test Verify.verify_fusion_category_v2(
              source_path)[1] == :PROVED

    cycle_sigma = Dict(
        "1" => "1", "a" => "b",
        "b" => "c", "c" => "a")
    inverse_sigma = Dict(
        value => key for (key, value) in cycle_sigma)
    pullback_F = Dict(
        base => deepcopy(FM[
            ntuple(index -> cycle_sigma[base[index]], 6)])
        for base in keys(FM))
    pullback_path = write_document(
        joinpath(work, "v4-pullback.json"),
        exact_matrix_document(template, pullback_F, Dict()))
    @test Verify.verify_fusion_category_v2(
              pullback_path)[1] == :PROVED

    gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd)
    witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, nothing, pullback_F, nothing,
            cycle_sigma, gauge)
    @test witness[1] == :PROVED
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, nothing, pullback_F, nothing,
              inverse_sigma, gauge)[1] ==
          :DISPROVED
end

@testset "independently constructed braided Rep(A4)" begin
    @test Verify.verify_fusion_category_v2(FIXTURE)[1] ==
          :PROVED
    braided = Verify.verify_braided_v2(FIXTURE)
    @test braided[1] == :PROVED
    @test occursin("matrix hexagon", braided[2])

    labels, unit, Nd, FM, RM =
        Verify.load_spec_v2(FIXTURE)
    @test get(Nd, ("3", "3", "3"), 0) == 2
    @test RM[("3", "3", "3")] == Dict(
        (1, 1) => Q(0), (1, 2) => Q(1),
        (2, 1) => Q(1), (2, 2) => Q(0))
    for ((a, b, c), raw) in RM
        n = get(Nd, (a, b, c), 0)
        block = matrix(
            Q,
            [raw[(row, col)]
             for row in 1:n, col in 1:n])
        reverse_raw = RM[(b, a, c)]
        reverse = matrix(
            Q,
            [reverse_raw[(row, col)]
             for row in 1:n, col in 1:n])
        @test block * reverse == identity_matrix(Q, n)
    end

    work = mktempdir()
    template = JSON.parsefile(FIXTURE)
    exact = exact_matrix_document(template, FM, RM)
    exact_path = write_document(
        joinpath(work, "a4-exact-v3.json"), exact)
    @test Verify.verify_braided_v2(exact_path)[1] ==
          :PROVED
    compare_hexagon_arithmetic(exact_path)

    # A non-diagonal GL(2) vertex-basis change exercises the full joint
    # F/R convention. The transformed R^{33}_3 is not symmetric, so a hidden
    # transpose or reversed gauge factor is detected.
    gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd
        if multiplicity > 0)
    gauge[("3", "3", "3")] =
        matrix(Q, [Q(2) Q(1); Q(0) Q(1)])
    gauged_FM, gauged_RM =
        gauge_tables(labels, unit, Nd, FM, RM, gauge)
    gauged = exact_matrix_document(
        template, gauged_FM, gauged_RM)
    gauged_path = write_document(
        joinpath(work, "a4-gauged-v3.json"), gauged)
    @test Verify.verify_braided_v2(gauged_path)[1] ==
          :PROVED
    gauged_R333 = gauged_RM[("3", "3", "3")]
    @test gauged_R333[(1, 2)] !=
          gauged_R333[(2, 1)]

    # A complex, nonorthogonal gauge distinguishes inverse braiding from
    # conjugation or transposition while retaining a complete positive parent.
    complex_gauge = copy(gauge)
    complex_gauge[("3", "3", "3")] =
        matrix(Q, [Q(1) sqrt(Q(-1)); Q(0) Q(2)])
    complex_gauge[("1p", "3", "3")] =
        matrix(Q, 1, 1, [root_of_unity(Q, 3)])
    complex_F, complex_R = gauge_tables(
        labels, unit, Nd, FM, RM, complex_gauge)
    complex_path = write_document(
        joinpath(work, "a4-complex-gauge.json"),
        exact_matrix_document(template, complex_F, complex_R))
    @test Verify.verify_braided_v2(complex_path)[1] == :PROVED
    compare_hexagon_arithmetic(complex_path)

    identity_sigma = Dict(label => label for label in labels)
    matrix_witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, RM, gauged_FM, gauged_RM,
            identity_sigma, gauge)
    @test matrix_witness[1] == :PROVED
    @test matrix_witness[3]["f_blocks_checked"] > 0
    @test matrix_witness[3]["r_blocks_checked"] > 0
    @test matrix_witness[3]["claim_scope"] ==
          "positive orbit membership only"

    fusion_matrix_witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, nothing, gauged_FM, nothing,
            identity_sigma, gauge)
    @test fusion_matrix_witness[1] == :PROVED
    @test fusion_matrix_witness[3][
              "r_blocks_checked"] == 0

    # The independent dense transform above exercises all four Hom indices.
    # A nonorthogonal complex gauge also distinguishes transpose from adjoint
    # in the full gauge action. Every explicit zero is a coordinate.
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
        labels, unit, Nd, FM, RM, complex_F, complex_R,
        identity_sigma, complex_gauge)[1] == :PROVED
    for table in (complex_F, complex_R), block in values(table), index in keys(block)
        original = block[index]
        block[index] = original + Q(1)
        @test GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd, FM, RM, complex_F, complex_R,
            identity_sigma, complex_gauge)[1] == :DISPROVED
        block[index] = original
    end

    identity_gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd
        if multiplicity > 0)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, identity_gauge)[1] ==
          :DISPROVED

    incomplete_gauge = copy(gauge)
    delete!(incomplete_gauge, ("3", "3", "3"))
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, incomplete_gauge)[1] ==
          :INPUT_INCOMPLETE

    singular_gauge = copy(gauge)
    singular_gauge[("3", "3", "3")] =
        matrix(Q, [Q(1) Q(0); Q(0) Q(0)])
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, singular_gauge)[1] ==
          :INPUT_INVALID

    unit_changing_sigma = copy(identity_sigma)
    unit_changing_sigma["1"] = "3"
    unit_changing_sigma["3"] = "1"
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              unit_changing_sigma, gauge)[1] ==
          :INPUT_INVALID

    mutated_target_R = deepcopy(gauged_RM)
    mutated_target_R[("3", "3", "3")][(1, 1)] += Q(1)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, mutated_target_R,
              identity_sigma, gauge)[1] ==
          :DISPROVED

    mutated_target_F = deepcopy(gauged_FM)
    mutated_F_key = first(keys(mutated_target_F))
    mutated_F_entry =
        first(keys(mutated_target_F[mutated_F_key]))
    mutated_target_F[mutated_F_key][mutated_F_entry] += Q(1)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, mutated_target_F, gauged_RM,
              identity_sigma, gauge)[1] ==
          :DISPROVED

    zeta = Dict(
        "1" => Q(2), "1p" => Q(3),
        "1pp" => Q(5), "3" => Q(7))
    full_gauge = Dict(
        key => (
            zeta[key[1]] * zeta[key[2]] /
                zeta[key[3]]) * gauge[key]
        for key in keys(gauge))
    full_gauged_FM, full_gauged_RM =
        gauge_tables(
            labels, unit, Nd, FM, RM, full_gauge)
    @test full_gauged_FM == gauged_FM
    @test full_gauged_RM == gauged_RM
    normalized =
        GaugeClasses.normalize_matrix_gauge_units(
            labels, unit, Nd, full_gauge)
    @test normalized[1] == :PROVED
    normalized_gauge = normalized[3]
    @test all(
        normalized_gauge[key] ==
            identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd
        if multiplicity > 0 &&
           (key[1] == unit || key[2] == unit))
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, normalized_gauge)[1] ==
          :PROVED
    inconsistent_units = copy(full_gauge)
    inconsistent_units[("1", "3", "3")] =
        Q(3) * identity_matrix(Q, 1)
    @test GaugeClasses.normalize_matrix_gauge_units(
              labels, unit, Nd,
              inconsistent_units)[1] ==
          :INPUT_INVALID

    outer_sigma = Dict(
        "1" => "1", "1p" => "1pp",
        "1pp" => "1p", "3" => "3")
    sigma_gauged_FM, sigma_gauged_RM =
        gauge_tables(
            labels, unit, Nd, FM, RM, gauge;
            sigma = outer_sigma)
    sigma_gauged = exact_matrix_document(
        template, sigma_gauged_FM, sigma_gauged_RM)
    sigma_gauged_path = write_document(
        joinpath(work, "a4-outer-gauged-v3.json"),
        sigma_gauged)
    @test Verify.verify_braided_v2(
              sigma_gauged_path)[1] == :PROVED
    outer_matrix_witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, RM, sigma_gauged_FM, sigma_gauged_RM,
            outer_sigma, gauge)
    @test outer_matrix_witness[1] == :PROVED
    @test outer_matrix_witness[3]["relabeling"] ==
          [outer_sigma[label] for label in labels]
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, sigma_gauged_FM, sigma_gauged_RM,
              identity_sigma, gauge)[1] ==
          :DISPROVED

    wrong_joint = exact_matrix_document(
        template, gauged_FM, RM)
    wrong_joint_path = write_document(
        joinpath(work, "a4-wrong-joint-gauge.json"),
        wrong_joint)
    wrong_joint_verdict =
        Verify.verify_braided_v2(wrong_joint_path)
    @test wrong_joint_verdict[1] == :DISPROVED
    @test occursin("matrix hex", wrong_joint_verdict[2])

    missing = deepcopy(template)
    delete!(missing["R"], "3|3|3|2|1")
    missing_path = write_document(
        joinpath(work, "a4-missing-R.json"), missing)
    @test Verify.verify_braided_v2(missing_path)[1] ==
          :INPUT_INCOMPLETE

    mutated = deepcopy(template)
    mutated["R"]["3|3|3|1|1"] = Dict("rat" => [1, 1])
    mutated_path = write_document(
        joinpath(work, "a4-mutated-R.json"), mutated)
    mutated_verdict = Verify.verify_braided_v2(mutated_path)
    @test mutated_verdict[1] == :DISPROVED
    @test occursin("matrix hex", mutated_verdict[2])

    contradictory_unit = deepcopy(template)
    contradictory_unit["R"]["1|3|3|1|1"] =
        Dict("rat" => [2, 1])
    contradictory_unit_path = write_document(
        joinpath(work, "a4-bad-unit-R.json"),
        contradictory_unit)
    @test Verify.verify_braided_v2(
              contradictory_unit_path)[1] ==
          :INPUT_INVALID
end

println("MATRIX HEXAGON TESTS PASS")
