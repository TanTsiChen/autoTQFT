#!/usr/bin/env julia

"""Focused operational-progress controls for the exact scalar verifier.

The test builds one small exact A1 presentation independently of Verify,
checks the complete ordinary and observed verdicts byte-for-value, and proves
that an observer exception cannot affect the scientific result.
"""

using JSON
using Test
import Nemo

include(joinpath(@__DIR__, "quantum_group_generate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .ScientificExactVerifierProgress

@testset "sparse exact based-ring products preserve every associativity coordinate" begin
    labels = ["1", "x", "y"]
    nonunit = labels[2:3]
    function dense_failure(Nd)
        value(a, b, c) = get(Nd, (a, b, c), BigInt(0))
        for a in labels, b in labels, c in labels, d in labels
            l = sum(value(a, b, e) * value(e, c, d) for e in labels)
            r = sum(value(b, c, e) * value(a, e, d) for e in labels)
            l == r || return (:DISPROVED,
                "based_ring/associativity: (a,b,c,d)=($a,$b,$c,$d) LHS=$l != RHS=$r")
        end
        nothing
    end
    for coefficients in Iterators.product(ntuple(_ -> 0:2, 8)...)
        Nd = Dict{Tuple{String,String,String},BigInt}()
        for a in labels
            Nd[("1", a, a)] = Nd[(a, "1", a)] = 1
        end
        for a in nonunit
            Nd[(a, a, "1")] = 1
        end
        for (key, n) in zip(Iterators.product(nonunit, nonunit, nonunit), coefficients)
            Nd[key] = n
        end
        before = deepcopy(Nd)
        expected = dense_failure(Nd)
        actual = Verify.verify_based_ring(labels, "1", Nd)
        if expected === nothing
            @test !startswith(actual[2], "based_ring/associativity:")
        else
            @test actual == expected
        end
        @test Nd == before
    end
    for n in (BigInt(0), BigInt(1), BigInt(2), BigInt(10)^50)
        Nd = Dict(("1", "1", "1") => BigInt(1), ("1", "x", "x") => BigInt(1),
                  ("x", "1", "x") => BigInt(1), ("x", "x", "1") => BigInt(1),
                  ("x", "x", "x") => n)
        @test Verify.verify_based_ring(["1", "x"], "1", Nd)[1] == :PROVED
    end
end

function _with_spec(callback, spec)
    directory = mktempdir()
    path = joinpath(directory, "spec.json")
    open(path, "w") do handle
        JSON.print(handle, spec)
    end
    try
        callback(path)
    finally
        rm(directory; force = true, recursive = true)
    end
end

function _a1_fuses(level, left, right, target)
    lower = abs(left - right)
    upper = min(left + right, 2 * level - left - right)
    lower <= target <= upper && iseven(target - lower)
end

@testset "contained coordinates avoid factoring without losing field extensions" begin
    CF=Verify.CoefficientFields
    Q=Verify.QQBAR
    P,t=Verify.Nemo.polynomial_ring(Verify.Nemo.QQ,"t")
    inputs=[sqrt(Q(2)),1+3sqrt(Q(2)),sqrt(Q(3)),sqrt(Q(2))+sqrt(Q(3)),
            sqrt(Q(6)),sqrt(Q(5)),sqrt(Q(2))+sqrt(Q(3))+sqrt(Q(5))]
    original=deepcopy(inputs)
    for (descriptor,keep_relative) in ((false,false),(true,false),(false,true))
        events=[]
        observe(args...;kwargs...)=push!(events,(args,kwargs))
        home=CF.relative_coefficient_home(inputs;descriptor=descriptor,
            keep_relative=keep_relative,progress=observe)
        @test Verify.Hecke.absolute_degree(home.field)==8
        @test !(home.embedding_root isa NamedTuple)
        @test Verify.Hecke.is_defining_polynomial_nice(home.field)
        @test CF.is_faithful_embedding(home.field,home.embedding_root)
        @test all(home.image_equals(home.val2field[v],v) for v in inputs)
        @test any(e->e[1][1]=="COEFFICIENT_HOME_RELATIVE_MERGE" &&
            occursin("coordinate_recognition=true",string(get(e[2],:message,""))),events)
        @test count(e->e[1][1]=="COEFFICIENT_HOME_RELATIVE_EXTENSION" &&
            e[1][end]=="STARTED",events)==2
        @test (home.descriptor===nothing)==!descriptor
        # Encoding/decoding the existing witness must preserve every value and
        # its embedding after the primitive field changes twice.
        encoded=CF.coefficient_home_coordinates(home;encode_scalar=Verify.Exact.serialize_qqbar)
        reopened=CF.coefficient_home_from_coordinates(encoded;decode_scalar=Verify.SpecIO.rebuild_exact)
        @test all(reopened.image_equals(reopened.val2field[v],v) for v in inputs)
    end
    @test inputs==original
    scaled=[v/7 for v in inputs]
    relative=CF.relative_coefficient_home(scaled;descriptor=false,keep_relative=true)
    @test relative.embedding_root isa NamedTuple
    @test all(relative.image_equals(relative.val2field[v],v) for v in scaled)
    home=CF.relative_coefficient_home(inputs;descriptor=false,
        progress=(args...;kwargs...)->error("observer cannot decide membership"))
    @test all(home.image_equals(home.val2field[v],v) for v in inputs)

    # Equal minimal-polynomial degrees do not imply membership. A nonreal
    # conjugate of a real cubic generator still requires the exact extension.
    roots=Verify.Nemo.roots(Q,t^3-2)
    real_root=only(filter(isreal,roots))
    nonreal_root=first(filter(v->!isreal(v),roots))
    inputs=[real_root,nonreal_root,1+real_root+nonreal_root]
    home=CF.relative_coefficient_home(inputs;descriptor=false)
    @test Verify.Nemo.degree(home.field)==6
    @test all(home.image_equals(home.val2field[v],v) for v in inputs)

    # Legal coefficients can exceed the bounded LLL rounding precision. A
    # target or basis precision miss must retain exact factorization, not turn
    # a complete supplied alphabet into an operational failure.
    for exponent in (300,3000)
        inputs=[sqrt(Q(2)),Q(Verify.Nemo.ZZ(10)^exponent)+sqrt(Q(2))]
        home=CF.relative_coefficient_home(inputs;descriptor=false)
        @test all(home.image_equals(home.val2field[v],v) for v in inputs)
    end
    C=Verify.Nemo.AcbField(576;cached=false)
    large=C(Q(Verify.Nemo.ZZ(10)^300)+sqrt(Q(2)))
    @test CF._reduced_basis_lattice([C(1),large],256)===nothing
    reduced=CF._reduced_basis_lattice([C(1),C(sqrt(Q(2)))],256)
    @test CF._adjoined_basis_relation(reduced,large,256)===nothing
end

@testset "exact verifier progress is exact and verdict-inert" begin
    @test Verify.SpecIO.parse_exact_json("{\"a\":1}") == Dict("a" => 1)
    for bytes in ("{\"a\":1,\"a\":2}", "{\"a\":{\"x\":1,\"x\":2}}", "{")
        @test_throws Verify.SpecificationInputError Verify.SpecIO.parse_exact_json(bytes)
    end
    @test_throws SystemError Verify.SpecIO.load_spec_document(
        joinpath(mktempdir(), "not-created.json"))
    decoder = Verify.ExactValueDecoder()
    repeated_literal = Dict{String,Any}(
        "rat" => Any[1, 1])
    first_repeated = Verify.decode_exact_value!(
        decoder, repeated_literal)
    second_repeated = Verify.decode_exact_value!(
        decoder, deepcopy(repeated_literal))
    @test first_repeated == second_repeated == Verify.QQBAR(1)
    @test first_repeated !== second_repeated
    @test decoder.misses == 1
    @test decoder.hits == 1
    Verify.Nemo.zero!(first_repeated)
    third_repeated = Verify.decode_exact_value!(
        decoder, deepcopy(repeated_literal))
    @test iszero(first_repeated)
    @test second_repeated == third_repeated == Verify.QQBAR(1)
    @test second_repeated !== third_repeated
    @test decoder.misses == 1
    @test decoder.hits == 2
    reordered_decoder = Verify.ExactValueDecoder()
    algebraic_literal = Dict{String,Any}(
        "coeffs" => Any[1, 1, 1],
        "root_order" => Verify.Exact.EXACT_ROOT_ORDER,
        "root_index" => 1)
    reordered_literal = Dict{String,Any}(
        "root_index" => 1,
        "coeffs" => Any[1, 1, 1],
        "root_order" => Verify.Exact.EXACT_ROOT_ORDER)
    first_algebraic = Verify.decode_exact_value!(
        reordered_decoder, algebraic_literal)
    second_algebraic = Verify.decode_exact_value!(
        reordered_decoder, reordered_literal)
    @test first_algebraic == second_algebraic
    @test first_algebraic !== second_algebraic
    @test reordered_decoder.misses == 1
    @test reordered_decoder.hits == 1

    inverse_sqrt_two = sqrt(Verify.QQb(2)) / 2
    hadamard = [inverse_sqrt_two inverse_sqrt_two;
                inverse_sqrt_two -inverse_sqrt_two]
    saved_hadamard = deepcopy(hadamard)
    @test Verify._prove_exact_row_isometry(hadamard, conj)
    isometry_events = Any[]
    @test Verify._prove_exact_row_isometry(hadamard, conj;
        advance = (row, other, completed, total) ->
            push!(isometry_events, (row, other, completed, total)))
    @test isometry_events == [
        (1, 1, 0, 3), (1, 1, 1, 3),
        (1, 2, 1, 3), (1, 2, 2, 3),
        (2, 2, 2, 3), (2, 2, 3, 3)]
    @test hadamard == saved_hadamard
    failed_observer = Verify.start_progress(
        _event -> error("deliberate observer failure"), "ISOMETRY_CONTROL", () -> 1)
    @test Verify._prove_exact_row_isometry(hadamard, conj;
        advance = (row, other, completed, total) ->
            Verify._observe_equation_progress_if_due!(
                failed_observer, (row, other, completed, total)))
    triangular = Verify.QQb.([1 1; 0 1])
    rejected_isometry_events = Any[]
    @test !Verify._prove_exact_row_isometry(triangular, conj;
        advance = (row, other, completed, total) ->
            push!(rejected_isometry_events, (row, other, completed, total)))
    @test rejected_isometry_events == [(1, 1, 0, 3)]
    @test !iszero(Verify.Nemo.det(Verify.Nemo.matrix(Verify.QQBAR, triangular)))
    @test !Verify._prove_exact_row_isometry(reshape(Verify.QQb.([1,0]),1,2), conj)
    @test !Verify._prove_exact_row_isometry(hadamard, value -> zero(value))
    @test Verify._prove_exact_row_isometry(hadamard, conj;
        advance=(_...)->error("direct observer failure"))
    @test_throws ErrorException Verify._prove_exact_row_isometry(hadamard, conj;maximum_products=-1)
    P,x=Verify.Nemo.polynomial_ring(Verify.Nemo.QQ,"isometry_x")
    K,z=Verify.Nemo.number_field(x^4+1,"isometry_z")
    PK,t=Verify.Nemo.polynomial_ring(K,"isometry_t")
    L,a=Verify.Nemo.number_field(t^2-K(3),"isometry_a")
    conjugate_K=v->sum(Verify.Nemo.coeff(v,j)*inv(z)^j for j in 0:3)
    conjugate_L=v->sum(L(conjugate_K(Verify.Nemo.coeff(v,j)))*a^j for j in 0:1)
    for (field,phase,bar) in ((Verify.Nemo.QQ,Verify.Nemo.QQ(1),identity),
            (K,z,conjugate_K),(L,L(z),conjugate_L),
            (Verify.QQBAR,Verify.Nemo.root_of_unity(Verify.QQBAR,8),conj))
        seed = field === L ? a+L(z) : phase+field(2)
        values = [field(0),field(1),field(-1),seed,-seed,seed^2,-seed^2,1+seed]
        @test_throws ArgumentError Verify._row_product_evaluator(field(0),field(1),-1)
        for capacity in (0,1,4,32768)
            product = Verify._row_product_evaluator(field(0),field(1),capacity)
            @test all(product(left,right)==left*right && product(right,left)==left*right
                for left in values, right in values)
        end
        for n in 1:5
            vector=[field(i)*phase^i for i in 1:n]
            norm=sum(vector[i]*bar(vector[i]) for i in 1:n)
            A=[field(i==j)-2*vector[i]*bar(vector[j])/norm for i in 1:n,j in 1:n]
            bad=copy(A);bad[1,1]+=3
            # Dense direct arithmetic is the independent local oracle. The
            # zero/tiny capacities force transparent uncached fallbacks.
            for matrix in (A,bad), capacity in (0,1,4,32768)
                expected=all(sum(matrix[i,k]*bar(matrix[j,k]) for k in 1:n)==field(i==j)
                    for i in 1:n for j in i:n)
                events=Any[]
                actual=Verify._prove_exact_row_isometry(matrix,bar;maximum_products=capacity,
                    advance=(row,other,done,total)->push!(events,(row,other,done,total)))
                @test actual==expected
                @test last(events)[4]==n*(n+1)÷2
                if actual
                    @test last(events)[3]==n*(n+1)÷2
                end
            end
        end
        @test Verify._prove_exact_row_isometry(fill(field(0),0,0),bar;maximum_products=0)
        @test !Verify._prove_exact_row_isometry(fill(field(1),2,3),bar;maximum_products=0)
    end
    rational_values = Dict(:control => Dict(i => Verify.QQb(i-1) for i in 1:3))
    rational_image = Verify._matrix_coefficient_image(rational_values)
    failed_observer_image = Verify._matrix_coefficient_image(
        rational_values; progress = _event -> error("deliberate image observer failure"))
    @test rational_image.field === Verify.Nemo.QQ
    @test rational_image.values == failed_observer_image.values
    @test all(rational_image.values[value] == i-1
        for (i,value) in rational_values[:control])

    # The conjugation map is the selected exact complex embedding, not a
    # number field's unspecified conjugate. Observer failure cannot alter it.
    nonreal = sqrt(Verify.QQb(2)) + sqrt(Verify.QQb(-1))
    field_x,x = Verify.Nemo.polynomial_ring(Verify.Nemo.QQ,"embedding_control")
    embedded,_ = Verify.Nemo.number_field(x^2-2,"a";cached=false)
    @test Verify.CoefficientFields.is_faithful_embedding(embedded,sqrt(Verify.QQb(2)))
    @test Verify.CoefficientFields.is_faithful_embedding(embedded,-sqrt(Verify.QQb(2)))
    @test !Verify.CoefficientFields.is_faithful_embedding(embedded,sqrt(Verify.QQb(3)))
    reducible,_ = Verify.Nemo.number_field((x^2-2)*(x-1),"b";cached=false,check=false)
    @test !Verify.CoefficientFields.is_faithful_embedding(reducible,sqrt(Verify.QQb(2)))
    @test Verify.CoefficientFields.embedded_value_equals(
        embedded,sqrt(Verify.QQb(2)),Verify.Nemo.gen(embedded)+1,sqrt(Verify.QQb(2))+1)
    @test !Verify.CoefficientFields.embedded_value_equals(
        embedded,sqrt(Verify.QQb(2)),Verify.Nemo.gen(embedded)+2,sqrt(Verify.QQb(2))+1)
    CF=Verify.CoefficientFields
    relative_polynomials,t=Verify.Nemo.polynomial_ring(embedded,"relative_control")
    relative,beta=Verify.Nemo.number_field(t^2-3,"b";cached=false)
    relative_embedding=(base=sqrt(Verify.QQb(2)),generator=sqrt(Verify.QQb(3)))
    @test CF.is_faithful_embedding(relative,relative_embedding)
    @test !CF.is_faithful_embedding(relative,merge(relative_embedding,(base=sqrt(Verify.QQb(3)),)))
    @test !CF.is_faithful_embedding(relative,merge(relative_embedding,(generator=sqrt(Verify.QQb(5)),)))
    split_relative,_=Verify.Nemo.number_field(t^2-2,"split";cached=false,check=false)
    @test !CF.is_faithful_embedding(split_relative,
        (base=sqrt(Verify.QQb(2)),generator=sqrt(Verify.QQb(2))))
    # Binomial embedding uses r^2, not a guessed sign or a new compositum.
    # Compare the complete old root relation on both real and complex roots,
    # including reducible towers and wrong conjugate/base choices.
    for radicand in (-5,-3,-1,1,2,3,5), base_sign in (-1,1), root_sign in (-1,1)
        tower,generator=Verify.Nemo.number_field(t^2-radicand,"binomial";
            cached=false,check=false)
        embedding=(base=base_sign*sqrt(Verify.QQb(2)),
            generator=root_sign*sqrt(Verify.QQb(radicand)))
        valid=Verify.Nemo.is_irreducible(Verify.Nemo.defining_polynomial(tower))
        @test CF.is_faithful_embedding(tower,embedding)==valid
        @test !CF.is_faithful_embedding(tower,merge(embedding,
            (generator=embedding.generator+1,)))
        @test !CF.is_faithful_embedding(tower,merge(embedding,
            (base=sqrt(Verify.QQb(7)),)))
    end
    for (base_field,base_embedding) in ((embedded,sqrt(Verify.QQb(2))),
            (relative,relative_embedding)), sign in (-1,1)
        polynomials,variable=Verify.Nemo.polynomial_ring(base_field,"nested_binomial")
        square=sign*(base_field(2)+Verify.Nemo.gen(base_field))
        square_image=CF.embedded_value(base_field,base_embedding,square)
        tower,_=Verify.Nemo.number_field(variable^2-square,"nested";
            cached=false,check=false)
        root=sqrt(square_image)
        expected=Verify.Nemo.is_irreducible(Verify.Nemo.defining_polynomial(tower))
        for selected in (root,-root)
            @test CF.is_faithful_embedding(tower,
                (base=base_embedding,generator=selected))==expected
            @test !CF.is_faithful_embedding(tower,
                (base=base_embedding,generator=selected+1))
        end
    end
    for coordinate in (relative(Verify.Nemo.gen(embedded)),beta,
            relative(Verify.Nemo.gen(embedded))+beta,zero(beta))
        expected=CF.embedded_value(relative,relative_embedding,coordinate)
        @test CF.embedded_value_equals(relative,relative_embedding,coordinate,expected)
        @test !CF.embedded_value_equals(relative,relative_embedding,coordinate+1,expected)
    end
    @test CF.embedded_value(relative,relative_embedding,
        relative(Verify.Nemo.gen(embedded))+beta)==sqrt(Verify.QQb(2))+sqrt(Verify.QQb(3))
    complex_relative,complex_beta=Verify.Nemo.number_field(t^2+1,"complex";cached=false)
    complex_embedding=(base=sqrt(Verify.QQb(2)),generator=sqrt(Verify.QQb(-1)))
    @test CF.is_faithful_embedding(complex_relative,complex_embedding)
    # The local batch proves its unchanged embedding once, not once per value.
    # It still rejects every wrong coordinate, wrong root and reducible field.
    shifted,shifted_generator=Verify.Nemo.number_field(t^2-2*t-2,"shifted";cached=false)
    shifted_embedding=(base=sqrt(Verify.QQb(2)),generator=1+sqrt(Verify.QQb(3)))
    for (field,embedding) in ((embedded,sqrt(Verify.QQb(2))),
            (relative,relative_embedding),(complex_relative,complex_embedding),
            (shifted,shifted_embedding))
        compare=CF.embedded_value_checker(field,embedding)
        for a in -1:1, b in -1:1
            coordinate=field(a)+b*Verify.Nemo.gen(field)
            expected=CF.embedded_value(field,embedding,coordinate)
            @test compare(coordinate,expected)
            @test !compare(coordinate,expected+1)
            @test !compare(coordinate+1,expected)
            @test compare(coordinate,expected)==
                CF.embedded_value_equals(field,embedding,coordinate,expected)
        end
        @test_throws ErrorException compare(Verify.Nemo.QQ(1),Verify.QQb(1))
        owner_events=Any[]
        observe_home(args...;kwargs...)=push!(owner_events,(args,kwargs))
        local_home=CF.CoefficientHome("control",field,embedding,
            Dict{Verify.QQBarFieldElem,Any}(),nothing;progress=observe_home)
        @test [e[1][6] for e in owner_events]==["STARTED","RETURNED"]
        @test local_home.image_equals(field(1),Verify.QQb(1))
        @test !local_home.image_equals(field(1),Verify.QQb(0))
        @test_throws ErrorException local_home.image_equals(Verify.Nemo.QQ(1),Verify.QQb(1))
    end
    failed_owner=Any[]
    @test_throws ErrorException CF.CoefficientHome("wrong-root",embedded,sqrt(Verify.QQb(3)),
        Dict{Verify.QQBarFieldElem,Any}(),nothing;
        progress=(args...;kwargs...)->push!(failed_owner,args))
    @test [e[6] for e in failed_owner]==["STARTED","FAILED"]
    @test_throws ErrorException CF.embedded_value_checker(embedded,sqrt(Verify.QQb(3)))
    @test_throws ErrorException CF.embedded_value_checker(relative,
        merge(relative_embedding,(generator=sqrt(Verify.QQb(5)),)))
    @test_throws ErrorException CF.embedded_value_checker(relative,
        merge(relative_embedding,(base=sqrt(Verify.QQb(7)),)))
    @test_throws ErrorException CF.embedded_value_checker(split_relative,
        (base=sqrt(Verify.QQb(2)),generator=sqrt(Verify.QQb(2))))
    for sign in (-1,1)
        coordinate=complex_relative(Verify.Nemo.gen(embedded))+sign*complex_beta
        expected=sqrt(Verify.QQb(2))+sign*sqrt(Verify.QQb(-1))
        @test CF.embedded_value_equals(complex_relative,complex_embedding,coordinate,expected)
        @test !CF.embedded_value_equals(complex_relative,complex_embedding,coordinate+1,expected)
    end
    @test CF._recognize_coordinate(embedded,sqrt(Verify.QQb(2)),
        1+sqrt(Verify.QQb(2)))==1+Verify.Nemo.gen(embedded)
    @test CF._recognize_coordinate(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(3)))===nothing
    @test CF._recognize_coordinate(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(-1)))===nothing
    basis=[one(embedded),Verify.Nemo.gen(embedded)]
    basis_images=C->[C(1),C(sqrt(Verify.QQb(2)))]
    recognize=CF._basis_recognizer(basis,basis_images)
    @test recognize(embedded,sqrt(Verify.QQb(2)),1/sqrt(Verify.QQb(2)))==basis[2]/2
    @test recognize(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(5)))===nothing
    @test recognize(embedded,-sqrt(Verify.QQb(2)),sqrt(Verify.QQb(2)))===nothing
    # Tower law excludes an impossible coefficient sector without invoking
    # the untrusted numerical basis. Divisibility alone is not membership:
    # the same-degree wrong-field and wrong-embedding controls above remain.
    degree_events=Any[]
    excluded=CF._basis_recognizer(basis,C->error("excluded degree reached LLL"))
    @test excluded(embedded,sqrt(Verify.QQb(2)),Verify.Nemo.root(Verify.QQb(3),3);
        progress=(phase,kind,id,ordinal,count,state;message=nothing)->push!(degree_events,(phase,state)))===nothing
    @test degree_events==[("COEFFICIENT_HOME_DEGREE_EXCLUSION","RETURNED")]
    @test excluded(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(2))+sqrt(Verify.QQb(3)))===nothing
    mktemp() do _,log
        display=verifier_progress_callback("category_local_verifier","BASIS_TEST","basis")
        progress=(phase,kind,id,ordinal,count,state;message=nothing)->display((;
            phase,state,completed=state=="RETURNED" ? ordinal : ordinal-1,total=count,
            coordinate=(kind,id,message),orientation=nothing,elapsed_nanoseconds=0))
        redirect_stderr(log) do
            @test recognize(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(2));progress=progress)==basis[2]
        end
        seekstart(log)
        documents=[JSON.parse(line[length("AUTOTQFT_PROGRESS ")+1:end]) for line in eachline(log)]
        @test [d["state"] for d in documents if d["phase"]=="COEFFICIENT_HOME_BASIS_EXACT_CHECK"]==["STARTED","RETURNED"]
    end
    fallback_events=Any[]
    @test CF._basis_recognizer([basis[1],basis[2]+1],basis_images)(
        embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(2));
        progress=(phase,kind,id,ordinal,count,state;message=nothing)->push!(fallback_events,(phase,state)))===nothing
    @test count(==(("COEFFICIENT_HOME_BASIS_FALLBACK","RETURNED")),fallback_events)==3
    @test count(==(("COEFFICIENT_HOME_BASIS_RECOGNITION","RETURNED")),fallback_events)==6
    @test findlast(==(("COEFFICIENT_HOME_BASIS_LATTICE","RETURNED")),fallback_events) <
        findfirst(==(("COEFFICIENT_HOME_BASIS_FALLBACK","STARTED")),fallback_events)
    # Force every preconditioned proposal to miss in this disposable test
    # process. The unchanged original method must still find the exact value;
    # no test-only injection parameter is added to scientific code.
    Core.eval(CF, :(_adjoined_basis_relation(reduced,value,bits::Integer) =
        [Nemo.ZZ(0) for _ in 1:(Nemo.nrows(reduced)+1)]))
    forced_method=which(CF._adjoined_basis_relation,(Any,Any,Integer))
    try
        empty!(fallback_events)
        forced=CF._basis_recognizer(basis,basis_images)
        @test Base.invokelatest(forced,embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(2));
            progress=(phase,kind,id,ordinal,count,state;message=nothing)->push!(fallback_events,(phase,state)))==basis[2]
        @test count(==(("COEFFICIENT_HOME_BASIS_LATTICE","RETURNED")),fallback_events)==3
        @test count(==(("COEFFICIENT_HOME_BASIS_FALLBACK","RETURNED")),fallback_events)==1
    finally
        Base.delete_method(forced_method)
    end
    reuse_events=Any[]
    reuse_recognize=CF._basis_recognizer(basis,basis_images)
    for offset in 1:3
        @test reuse_recognize(embedded,sqrt(Verify.QQb(2)),offset+sqrt(Verify.QQb(2));
            progress=(phase,kind,id,ordinal,count,state;message=nothing)->push!(reuse_events,(phase,state)))==offset+basis[2]
    end
    @test count(==(("COEFFICIENT_HOME_BASIS_LATTICE","RETURNED")),reuse_events)==1
    failure_events=Any[]
    @test_throws ErrorException CF._basis_recognizer(basis,C->error("bad basis proposal"))(
        embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(2));
        progress=(phase,kind,id,ordinal,count,state;message=nothing)->push!(failure_events,(phase,state)))
    @test failure_events==[("COEFFICIENT_HOME_BASIS_RECOGNITION","STARTED"),
        ("COEFFICIENT_HOME_BASIS_RECOGNITION","FAILED")]
    @test CF.relative_coefficient_home(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(3)),
        [sqrt(Verify.QQb(2))+sqrt(Verify.QQb(3))];basis=basis,basis_images=basis_images)===nothing
    # A genuine relative base has rational dimension four, not relative
    # degree two. Reuse it when the radical is already present; otherwise
    # qualify a second extension, its exact conjugates and the existing codec.
    tower_basis=[relative(1),relative(Verify.Nemo.gen(embedded)),beta,
        relative(Verify.Nemo.gen(embedded))*beta]
    tower_images=C->[C(1),C(sqrt(Verify.QQb(2))),C(sqrt(Verify.QQb(3))),C(sqrt(Verify.QQb(6)))]
    @test Verify.Nemo.degree(relative)==2 && CF.Hecke.absolute_degree(relative)==4
    @test_throws ErrorException CF.relative_coefficient_home(relative,relative_embedding,
        sqrt(Verify.QQb(3)),[sqrt(Verify.QQb(2))];basis=vcat(tower_basis,tower_basis),basis_images=tower_images)
    @test_throws ErrorException CF.relative_coefficient_home(relative,relative_embedding,
        sqrt(Verify.QQb(3)),[sqrt(Verify.QQb(2))];basis=tower_basis[1:0],basis_images=tower_images)
    # Recognition can use a proper rational span without asserting that it
    # spans K. Mixed sectors still miss, even when the value belongs to K.
    short_images=C->tower_images(C)[1:2]
    short_inputs=[sqrt(Verify.QQb(2)),sqrt(Verify.QQb(6))]
    short_home=CF.relative_coefficient_home(relative,relative_embedding,sqrt(Verify.QQb(3)),
        short_inputs;basis=tower_basis[1:2],basis_images=short_images)
    @test short_home.field===relative
    @test Set(keys(short_home.val2field))==Set(short_inputs)
    @test all(CF.embedded_value_equals(relative,relative_embedding,
        short_home.val2field[v],v) for v in short_inputs)
    @test CF.relative_coefficient_home(relative,relative_embedding,sqrt(Verify.QQb(3)),
        [sqrt(Verify.QQb(2))+sqrt(Verify.QQb(3))];basis=tower_basis[1:2],basis_images=short_images)===nothing
    tower_recognize=CF._basis_recognizer(tower_basis,tower_images)
    @test tower_recognize(relative,relative_embedding,sqrt(Verify.QQb(6)))==tower_basis[4]
    @test tower_recognize(relative,relative_embedding,sqrt(Verify.QQb(5)))===nothing
    # Use absolute degree four rather than relative degree two; a genuine
    # mixed quadratic coefficient must not be removed by the cheap filter.
    @test tower_recognize(relative,relative_embedding,
        sqrt(Verify.QQb(2))+sqrt(Verify.QQb(3)))==tower_basis[2]+tower_basis[3]
    # Complete bounded coefficient grids, not selected successful relations.
    # The expected field coordinates are known independently of either LLL
    # proposal. Include a proper span and genuine same-degree nonmembers.
    exact_images=[Verify.QQb(1),sqrt(Verify.QQb(2)),sqrt(Verify.QQb(3)),sqrt(Verify.QQb(6))]
    for scale in (Verify.Nemo.QQ(1),Verify.Nemo.QQ(1)/7,Verify.Nemo.QQ(1)/2^30)
        for coefficients in Iterators.product(ntuple(_->-1:1,4)...)
            target=sum((scale*coefficients[i]*exact_images[i] for i in 1:4);init=Verify.QQb(0))
            expected=sum((scale*coefficients[i]*tower_basis[i] for i in 1:4);init=relative(0))
            @test tower_recognize(relative,relative_embedding,target)==expected
        end
        proper_recognize=CF._basis_recognizer(tower_basis[1:2],short_images)
        for coefficients in Iterators.product(-2:2,-2:2)
            target=sum((scale*coefficients[i]*exact_images[i] for i in 1:2);init=Verify.QQb(0))
            expected=sum((scale*coefficients[i]*tower_basis[i] for i in 1:2);init=relative(0))
            @test proper_recognize(relative,relative_embedding,target)==expected
        end
    end
    for target in (sqrt(Verify.QQb(5)),-sqrt(Verify.QQb(5)),sqrt(Verify.QQb(7)),
                   -sqrt(Verify.QQb(7)),sqrt(Verify.QQb(-1)),-sqrt(Verify.QQb(-1)))
        @test tower_recognize(relative,relative_embedding,target)===nothing
    end
    degree_six,eta=CF.Hecke.number_field(t^3-3,"degree-six";cached=false)
    six_basis=[degree_six(1),degree_six(Verify.Nemo.gen(embedded)),eta]
    @test CF.Hecke.absolute_degree(degree_six)==6
    # Degree four is smaller than six but does not divide it.
    @test CF._basis_recognizer(six_basis,C->error("nondivisor reached LLL"))(
        degree_six,(base=sqrt(Verify.QQb(2)),generator=Verify.Nemo.root(Verify.QQb(3),3)),
        sqrt(Verify.QQb(2))+sqrt(Verify.QQb(5)))===nothing
    # Mixed tower coordinates used to reconstruct large QQBar composita.
    # Compare with explicit arithmetic on small real/complex and cubic
    # controls; close roots force certified precision refinement, not a
    # tolerance-based equality. Quadratic sign-conjugates share the minpoly.
    for exponent in (2,3)
        tower,generator=CF.Hecke.number_field(t^exponent-3,"mixed";cached=false)
        generator_image=Verify.Nemo.root(Verify.QQb(3),exponent)
        embedding=(base=sqrt(Verify.QQb(2)),generator=generator_image)
        for scale in (Verify.Nemo.QQ(1),Verify.Nemo.QQ(1)/Verify.Nemo.ZZ(2)^200)
            coordinate=tower(Verify.Nemo.gen(embedded))+scale*generator
            expected=sqrt(Verify.QQb(2))+scale*generator_image
            @test CF.embedded_value(tower,embedding,coordinate)==expected
            @test CF.embedded_value_equals(tower,embedding,coordinate,expected)
            @test !CF.embedded_value_equals(tower,embedding,coordinate,-expected)
            @test !CF.embedded_value_equals(tower,embedding,
                coordinate+Verify.Nemo.QQ(1)/Verify.Nemo.ZZ(2)^300,expected)
            @test !CF.embedded_value_equals(tower,
                merge(embedding,(generator=sqrt(Verify.QQb(5)),)),coordinate,expected)
        end
    end
    @test CF.relative_coefficient_home(relative,relative_embedding,sqrt(Verify.QQb(-1)),
        [sqrt(Verify.QQb(2))+sqrt(Verify.QQb(-1))];basis=tower_basis,basis_images=tower_images)===nothing
    for radical in (sqrt(Verify.QQb(3)),sqrt(Verify.QQb(-1))),
            observer in (nothing,(args...;kwargs...)->error("broken tower observer"))
        originals=[Verify.QQb(0),Verify.QQb(1),sqrt(Verify.QQb(2)),sqrt(Verify.QQb(3)),
            sqrt(Verify.QQb(2))+sqrt(Verify.QQb(3)),radical*sqrt(Verify.QQb(2)),radical*sqrt(Verify.QQb(3))]
        inputs=unique(vcat(originals,conj.(originals)))
        proposed=CF.relative_coefficient_home(relative,relative_embedding,radical,inputs;
            basis=tower_basis,basis_images=tower_images,progress=observer)
        @test proposed!==nothing && proposed.descriptor===nothing
        reused=isreal(radical)
        @test (proposed.field===relative)==reused
        @test CF.Hecke.absolute_degree(proposed.field)==(reused ? 4 : 8)
        @test all(CF.embedded_value_equals(proposed.field,proposed.embedding_root,
            proposed.val2field[value],value) for value in inputs)
        encoded=CF.coefficient_home_coordinates(proposed;encode_scalar=Verify.Exact.serialize_qqbar)
        @test length(encoded["fields"])==(reused ? 2 : 3)
        decoded=CF.coefficient_home_from_coordinates(encoded;
            decode_scalar=Verify.SpecIO.rebuild_exact,progress=observer)
        @test CF.coefficient_home_coordinates(decoded;encode_scalar=Verify.Exact.serialize_qqbar)==encoded
        image=Verify._matrix_coefficient_image(Dict(:control=>Dict(enumerate(originals)));
            coefficient_home=decoded)
        @test Set(keys(image.values))==Set(inputs)
        @test all(CF.embedded_value_equals(image.field,image.embedding_root,
            image.values[value],value) for value in inputs)
    end
    # Include a nonreal coefficient but omit its conjugate from the input F
    # map. The verifier must obtain that actual conjugate itself, not infer it
    # from isometry or from a category equation it is about to check.
    for simple_home in (CF.coefficient_home([Verify.QQb(0),Verify.QQb(2)/3]),
                        CF.relative_coefficient_home([sqrt(Verify.QQb(2))]))
        encoded=CF.coefficient_home_coordinates(simple_home;encode_scalar=Verify.Exact.serialize_qqbar)
        decoded=CF.coefficient_home_from_coordinates(encoded;decode_scalar=Verify.SpecIO.rebuild_exact)
        @test CF.coefficient_home_coordinates(decoded;encode_scalar=Verify.Exact.serialize_qqbar)==encoded
    end
    complex_values=[Verify.QQb(0),Verify.QQb(1),sqrt(Verify.QQb(2)),sqrt(Verify.QQb(-1)),
        -sqrt(Verify.QQb(-1)),sqrt(Verify.QQb(-2)),-sqrt(Verify.QQb(-2))]
    complex_F=Dict(:control=>Dict(i=>v for (i,v) in enumerate(complex_values[1:4])))
    for observer in (nothing,(args...;kwargs...)->error("broken basis observer"))
        proposed=CF.relative_coefficient_home(embedded,sqrt(Verify.QQb(2)),sqrt(Verify.QQb(-1)),
            complex_values;basis=basis,basis_images=basis_images,progress=observer)
        @test proposed!==nothing && proposed.descriptor===nothing
        image=Verify._matrix_coefficient_image(complex_F;coefficient_home=proposed)
        encoded=CF.coefficient_home_coordinates(proposed;encode_scalar=Verify.Exact.serialize_qqbar)
        decoded=CF.coefficient_home_from_coordinates(
            Verify.SpecIO.parse_exact_json(JSON.json(encoded));
            decode_scalar=Verify.SpecIO.rebuild_exact,progress=observer)
        @test CF.coefficient_home_coordinates(decoded;encode_scalar=Verify.Exact.serialize_qqbar)==encoded
        unchanged_events=Any[]
        transported=Verify._matrix_coefficient_image(complex_F;coefficient_home=decoded,
            progress=e->push!(unchanged_events,e))
        @test !any(e.phase in ("COEFFICIENT_HOME_EMBEDDING_REPLAY",
            "MATRIX_COEFFICIENT_FIELD_EMBEDDING") for e in unchanged_events)
        @test Set(keys(transported.values))==Set(keys(image.values))
        @test all(CF.embedded_value_equals(transported.field,transported.embedding_root,
            coordinate,value) for (value,coordinate) in transported.values)
        for damage in (:extra_field,:duplicate_value,:short_coordinate,:noncanonical_rational,
                       :reducible_field,:wrong_root)
            changed=deepcopy(encoded)
            damage==:extra_field && (changed["accepted"]=Any[])
            damage==:duplicate_value && push!(changed["values"],deepcopy(first(changed["values"])))
            damage==:short_coordinate && pop!(changed["values"][1][2])
            damage==:noncanonical_rational && (changed["fields"][1]["polynomial"][1]="2/2")
            damage==:reducible_field && (changed["fields"][1]["polynomial"]=["-1/1","0/1","1/1"])
            damage==:wrong_root && (changed["fields"][1]["root"]=Dict("rat"=>[7,1]))
            @test_throws ErrorException CF.coefficient_home_from_coordinates(
                changed;decode_scalar=Verify.SpecIO.rebuild_exact)
        end
        for damage in (:missing,:wrong_coordinate)
            changed=deepcopy(encoded)
            i=only(findall(row->Verify.SpecIO.rebuild_exact(row[1])==sqrt(Verify.QQb(-1)),changed["values"]))
            damage==:missing && deleteat!(changed["values"],i)
            damage==:wrong_coordinate && (changed["values"][i][2]=deepcopy(
                only(row[2] for row in changed["values"] if iszero(Verify.SpecIO.rebuild_exact(row[1])))))
            untrusted=CF.coefficient_home_from_coordinates(changed;decode_scalar=Verify.SpecIO.rebuild_exact)
            @test_throws ErrorException Verify._matrix_coefficient_image(complex_F;coefficient_home=untrusted)
        end
        @test all(CF.embedded_value_equals(image.field,image.embedding_root,c,v)
            for (v,c) in image.values)
        @test image.conjugates[image.values[sqrt(Verify.QQb(-1))]]==
            image.values[-sqrt(Verify.QQb(-1))]
        for damage in (:missing_conjugate,:wrong_conjugate,:wrong_parent,:wrong_embedding,:not_a_field)
            coordinates=copy(proposed.val2field)
            field,root=proposed.field,proposed.embedding_root
            imaginary=sqrt(Verify.QQb(-1))
            damage==:missing_conjugate && delete!(coordinates,-imaginary)
            damage==:wrong_conjugate && (coordinates[-imaginary]=coordinates[imaginary])
            damage==:wrong_parent && (coordinates[imaginary]=one(embedded))
            damage==:wrong_embedding && (root=merge(root,(generator=sqrt(Verify.QQb(3)),)))
            damage==:not_a_field && ((field,root)=(split_relative,
                (base=sqrt(Verify.QQb(2)),generator=sqrt(Verify.QQb(2)))))
            @test_throws ErrorException begin
                bad=CF.CoefficientHome(proposed.route,field,root,coordinates,nothing)
                Verify._matrix_coefficient_image(complex_F;coefficient_home=bad)
            end
        end
    end
    reduced_events=Any[]
    observe_reduced(args...;kwargs...)=push!(reduced_events,(args,kwargs))
    # A nonintegral quadratic sector, repeated conjugate/sign variants and
    # another independent extension exercise both recognition and fallback.
    for input in ([sqrt(Verify.QQb(2)),sqrt(Verify.QQb(3))/7,
                   -sqrt(Verify.QQb(3))/7,sqrt(Verify.QQb(6))/7],
                  [sqrt(Verify.QQb(2)),sqrt(Verify.QQb(3)),sqrt(Verify.QQb(5))])
        saved=deepcopy(input)
        expected_degree=length(input)==4 ? 4 : 8
        for keep_relative in (false,true),
                observer in (observe_reduced,(args...;kwargs...)->error("broken reduced observer"))
            home=CF.relative_coefficient_home(input;reduced=true,descriptor=false,
                keep_relative=keep_relative,progress=observer)
            @test Verify.Hecke.absolute_degree(home.field)==expected_degree
            @test CF.is_faithful_embedding(home.field,home.embedding_root)
            @test home.descriptor===nothing
            for value in input
                @test CF.embedded_value_equals(home.field,home.embedding_root,home.val2field[value],value)
                @test !CF.embedded_value_equals(home.field,home.embedding_root,home.val2field[value]+1,value)
            end
        end
        @test input==saved
    end
    @test any(event[1][1]=="COEFFICIENT_HOME_REDUCED_PROPOSAL" for event in reduced_events)
    @test_throws ErrorException CF.relative_coefficient_home([nonreal];reduced=1)
    @test_throws ErrorException CF.relative_coefficient_home([nonreal];descriptor=1)
    @test_throws ErrorException CF.relative_coefficient_home([nonreal];keep_relative=1)
    @test_throws ErrorException CF.relative_coefficient_home([nonreal];keep_relative=true)
    exact_values = Dict(:control => Dict(1 => nonreal, 2 => conj(nonreal)))
    original_exact_values = deepcopy(exact_values)
    image_events = Any[]
    for observer in (event -> push!(image_events,event),
                     _event -> error("deliberate field observer failure"))
        image = Verify._matrix_coefficient_image(exact_values; progress=observer)
        @test Verify.Nemo.degree(image.field) == 4
        for value in values(exact_values[:control])
            mapped = image.values[value]
            @test Verify.CoefficientFields.embedded_value(
                image.field,image.embedding_root,mapped) == value
            @test image.conjugates[mapped] == image.values[conj(value)]
        end
    end
    @test exact_values == original_exact_values
    for phase in ("COEFFICIENT_HOME_EMBEDDING_REPLAY", "MATRIX_COEFFICIENT_IMAGE_REPLAY")
        @test any(event.phase==phase && event.state=="STARTED" for event in image_events)
        @test any(event.phase==phase && event.state=="RETURNED" for event in image_events)
    end

    # Exercise the actual nonintegral-presentation branch, not just fields
    # already represented by a small monic polynomial. The exact selected
    # complex embedding and all input/conjugate values must survive the map.
    scaled_values=Dict(:control=>Dict(1=>nonreal/7,2=>conj(nonreal)/7))
    original_scaled=deepcopy(scaled_values)
    reduction_events=Any[]
    scopes=(:Simplify,:AbsNumFieldOrder,:LLL)
    original_levels=map(Verify.Hecke.get_verbosity_level,scopes)
    for observer in (event->push!(reduction_events,event),
                     _event->error("deliberate reduction observer failure"))
        image=Verify._matrix_coefficient_image(scaled_values;progress=observer)
        @test Verify.Hecke.is_defining_polynomial_nice(image.field)
        @test Verify.Nemo.degree(image.field)==4
        for (value,coordinate) in image.values
            @test Verify.CoefficientFields.embedded_value(
                image.field,image.embedding_root,coordinate)==value
            @test image.conjugates[coordinate]==image.values[conj(value)]
        end
        @test map(Verify.Hecke.get_verbosity_level,scopes)==original_levels
    end
    @test scaled_values==original_scaled
    for phase in ("COEFFICIENT_HOME_BASE_REDUCTION","COEFFICIENT_HOME_EMBEDDING_REPLAY")
        @test any(event.phase==phase && event.state=="STARTED" for event in reduction_events)
        @test any(event.phase==phase && event.state=="RETURNED" for event in reduction_events)
    end
    # A supplied nonintegral home really reaches the matrix-side change of
    # field, unlike the already reduced default proposal above. Its old image
    # closure must not be reused for the different field parent.
    supplied=CF.relative_coefficient_home(collect(values(scaled_values[:control])))
    @test !Verify.Hecke.is_defining_polynomial_nice(supplied.field)
    changed_events=Any[]
    changed_image=Verify._matrix_coefficient_image(scaled_values;coefficient_home=supplied,
        progress=e->push!(changed_events,e))
    @test changed_image.field !== supplied.field
    @test any(e.phase=="MATRIX_COEFFICIENT_FIELD_EMBEDDING" && e.state=="RETURNED"
        for e in changed_events)
    @test all(CF.embedded_value(changed_image.field,changed_image.embedding_root,c)==v
        for (v,c) in changed_image.values)
    @test_throws ErrorException supplied.image_equals(
        changed_image.values[nonreal/7],nonreal/7)
    # Two independent quadratic extensions do not fit the proposed sector.
    # The general construction retains its final relative extension instead
    # of forcing a tall absolute primitive through presentation reduction.
    # The explicit absolute-home reduction remains tested above. Neither a
    # recognition miss nor observation is a verdict.
    fallback_values=Dict(:control=>Dict(i=>sqrt(Verify.QQb(n))/7
        for (i,n) in enumerate((2,3,5))))
    fallback_events=Any[]
    for observer in (event->push!(fallback_events,event),
                     _event->error("broken fallback observer"))
        image=Verify._matrix_coefficient_image(fallback_values;progress=observer)
        @test Verify.Hecke.absolute_degree(image.field)==8
        @test image.embedding_root isa NamedTuple
        for (value,coordinate) in image.values
            @test CF.embedded_value_equals(image.field,image.embedding_root,coordinate,value)
        end
        @test map(Verify.Hecke.get_verbosity_level,scopes)==original_levels
    end
    for phase in ("COEFFICIENT_HOME_EMBEDDING_REPLAY","MATRIX_COEFFICIENT_IMAGE_REPLAY")
        @test any(event.phase==phase && event.state=="STARTED" for event in fallback_events)
        @test any(event.phase==phase && event.state=="RETURNED" for event in fallback_events)
    end
    @test !any(event.phase=="MATRIX_FIELD_PRESENTATION_REDUCTION" for event in fallback_events)

    for literal in (repeated_literal, algebraic_literal)
        reader = Verify.ExactValueDecoder()
        borrowed = Verify.decode_exact_value!(reader, literal; read_only=true)
        repeated = Verify.decode_exact_value!(reader, deepcopy(literal); read_only=true)
        editable = Verify.decode_exact_value!(reader, literal)
        @test borrowed === repeated === only(values(reader.values))
        @test editable == borrowed && editable !== borrowed
        Verify.Nemo.zero!(editable)
        @test borrowed == Verify.rebuild_exact(literal)
        @test (reader.misses, reader.hits) == (1, 2)
    end

    # Reuse is structural, not algebraic: a noncanonical encoding of the
    # already decoded value 1 must still pass through the exact contract and
    # fail closed. Boolean/integer equality must not collide in the key.
    strict_decoder = Verify.ExactValueDecoder()
    @test Verify.decode_exact_value!(
              strict_decoder, Dict("rat" => Any[1, 1])) == Verify.QQBAR(1)
    @test_throws Verify.SpecificationInputError begin
        Verify.decode_exact_value!(
            strict_decoder, Dict("rat" => Any[2, 2]))
    end
    @test_throws Verify.SpecificationInputError begin
        Verify.decode_exact_value!(
            strict_decoder, Dict("rat" => Any[true, 1]))
    end
    @test_throws Verify.SpecificationInputError begin
        Verify.decode_exact_value!(
            strict_decoder, Dict("rat" => Any[1.0, 1]))
    end
    @test strict_decoder.misses == 1
    @test strict_decoder.hits == 0

    # Keys retain value structure, not aliases to the caller's mutable arrays.
    mutable_reader = Verify.ExactValueDecoder()
    mutable_literal = Dict("rat"=>Any[1,1])
    @test Verify.decode_exact_value!(mutable_reader,mutable_literal)==Verify.QQBAR(1)
    mutable_literal["rat"][1]=2
    @test Verify.decode_exact_value!(mutable_reader,mutable_literal)==Verify.QQBAR(2)
    @test Verify.decode_exact_value!(mutable_reader,Dict("rat"=>Any[1,1]))==Verify.QQBAR(1)
    @test (mutable_reader.misses,mutable_reader.hits)==(2,1)

    count_labels = collect(0:3)
    nc_calls = Ref(0)
    counting_nc(a, b, c) = begin
        nc_calls[] += 1
        iseven(a + b + c)
    end
    Verify._scalar_pentagon_equation_count(count_labels, counting_nc)
    @test nc_calls[] == length(count_labels)^3

    # Compare the whole ordered equation universe and every RHS summation
    # support, including nonassociative tensors. This is a symbolic support
    # identity for arbitrary F values, not a test only on category witnesses.
    for mask in 0:255
        labels = [0, 1]
        fuses(a,b,c) = !iszero(mask & (1 << (4a + 2b + c)))
        support = Verify.ClosedScalar._scalar_fusion_support(labels, fuses)
        dense = [(a,b,c,d,e,f,g,k,l)
            for a in labels for b in labels for c in labels for d in labels
            for e in labels for f in labels for g in labels for k in labels
            for l in labels
            if fuses(a,b,f) && fuses(g,d,e) && fuses(a,k,e) && fuses(c,d,l)]
        joined = [(a,b,c,d,e,f,g,k,l)
            for a in labels for b in labels for c in labels for d in labels
            for e in labels for f in support.outputs[(a,b)]
            for g in support.left[(d,e)] for k in support.right[(a,e)]
            for l in support.outputs[(c,d)]]
        @test joined == dense
        @test Verify._scalar_pentagon_equation_count(labels, fuses) == length(dense)
        allowed(a,b,c,d,e,f) =
            fuses(a,b,e) && fuses(e,c,d) && fuses(b,c,f) && fuses(a,f,d)
        for (a,b,c,d,e,f,g,k,l) in dense
            rhs = [h for h in labels
                if allowed(a,b,c,g,f,h) && allowed(a,h,d,e,g,k) &&
                   allowed(b,c,d,k,h,l)]
            common = fuses(f,c,g) && fuses(b,l,k)
            reduced = common ? [h for h in support.outputs[(b,c)]
                if fuses(a,h,g) && fuses(h,d,k)] : Int[]
            @test reduced == rhs
            if !common
                @test !(allowed(f,c,d,e,g,l) && allowed(a,b,l,e,f,k))
            end
        end
    end

    matrix_count_labels = collect(1:4)
    matrix_multiplicity(a, b, c) = mod(a + 2b + 3c, 3)
    dense_matrix_count = sum(
        sum(
            BigInt(matrix_multiplicity(a, b, f)) *
            matrix_multiplicity(f, c, g) *
            matrix_multiplicity(g, d, e)
            for f in matrix_count_labels, g in matrix_count_labels) *
        sum(
            BigInt(matrix_multiplicity(c, d, l)) *
            matrix_multiplicity(b, l, k) *
            matrix_multiplicity(a, k, e)
            for l in matrix_count_labels, k in matrix_count_labels)
        for a in matrix_count_labels, b in matrix_count_labels,
            c in matrix_count_labels, d in matrix_count_labels,
            e in matrix_count_labels)
    matrix_calls = Ref(0)
    counting_matrix_multiplicity(a, b, c) = begin
        matrix_calls[] += 1
        matrix_multiplicity(a, b, c)
    end
    @test Verify._matrix_pentagon_equation_count(
        matrix_count_labels, counting_matrix_multiplicity) ==
        dense_matrix_count
    @test matrix_calls[] == length(matrix_count_labels)^3
    dense_associator_count = sum(
        begin
            row_dimension = sum(
                matrix_multiplicity(a, b, e) *
                matrix_multiplicity(e, c, d)
                for e in matrix_count_labels)
            column_dimension = sum(
                matrix_multiplicity(b, c, f) *
                matrix_multiplicity(a, f, d)
                for f in matrix_count_labels)
            row_dimension > 0 && row_dimension == column_dimension
        end
        for a in matrix_count_labels, b in matrix_count_labels,
            c in matrix_count_labels, d in matrix_count_labels)
    @test Verify._matrix_associator_invertibility_block_count(
        matrix_count_labels, matrix_multiplicity) ==
        dense_associator_count

    near_group_order = 14
    near_group_labels = collect(0:near_group_order)
    near_group_calls = Ref(0)
    function near_group_multiplicity(a, b, c)
        near_group_calls[] += 1
        if a < near_group_order && b < near_group_order
            return Int(c == mod(a + b, near_group_order))
        elseif a < near_group_order || b < near_group_order
            return Int(c == near_group_order)
        end
        c == near_group_order ? near_group_order : 1
    end
    @test Verify._matrix_pentagon_equation_count(
        near_group_labels, near_group_multiplicity) == 13_371_512
    @test near_group_calls[] == length(near_group_labels)^3

    for (level, pentagon_rows, hexagon_rows) in (
            (5, 57_024, 3_360),
            (14, 94_533_328, 524_280))
        labels = string.(0:level)
        fuses(a, b, c) = _a1_fuses(
            level, parse(Int, a), parse(Int, b), parse(Int, c))
        @test Verify._scalar_pentagon_equation_count(labels, fuses) ==
              pentagon_rows
        @test div(
            Verify._scalar_hexagon_predicate_count(labels, fuses), 2) ==
              hexagon_rows
    end

    spec = build_a1_spec(1)
    _with_spec(spec) do path
        ordinary = Verify.verify_closed_scalar_object(path)
        @test ordinary.fusion[1] == :PROVED
        @test ordinary.braided !== nothing
        @test ordinary.braided[1] == :PROVED
        @test ordinary.classification[1] == :MTC_pseudounitary

        events = Any[]
        observed = Verify.verify_closed_scalar_object(
            path; progress = event -> push!(events, event))
        @test observed == ordinary
        # Operational configuration and worker pulses may interleave. Phase
        # boundaries and complete totals, not array offsets, are the contract.
        boundaries=[(event.phase,event.state) for event in events
                    if event.state in ("STARTED","RETURNED")]
        @test boundaries[1:6] == [
            ("EXACT_SPEC_VALUE_RECONSTRUCTION", "STARTED"),
            ("EXACT_SPEC_VALUE_RECONSTRUCTION", "RETURNED"),
            ("SCALAR_PENTAGON", "STARTED"),
            ("SCALAR_PENTAGON", "RETURNED"),
            ("SCALAR_HEXAGON", "STARTED"),
            ("SCALAR_HEXAGON", "RETURNED"),
        ]
        classification_phases = [
            "MODULAR_CLASSIFICATION_PERRON_ROOTS",
            "MODULAR_CLASSIFICATION_NORMS",
            "MODULAR_CLASSIFICATION_MUGER_CENTER",
            "MODULAR_CLASSIFICATION_CANONICAL_TWISTS",
            "MODULAR_CLASSIFICATION_TWIST_ORDERS",
            "MODULAR_CLASSIFICATION_TOTAL_DIMENSION",
            "MODULAR_CLASSIFICATION_MODULAR_DATA",
            "MODULAR_CLASSIFICATION_TWIST_PHASES",
            "MODULAR_CLASSIFICATION_S_DETERMINANT",
            "MODULAR_CLASSIFICATION_ST_MATRIX",
            "MODULAR_CLASSIFICATION_S_SYMMETRY",
            "MODULAR_CLASSIFICATION_S_SQUARED",
            "MODULAR_CLASSIFICATION_ST_CUBED",
            "MODULAR_CLASSIFICATION_GAUSS_NORM",
            "MODULAR_CLASSIFICATION_GAUSS_ORDER",
            "MODULAR_CLASSIFICATION_GAUSS_PHASE",
        ]
        @test unique([event.phase for event in events]) == vcat(
            [
                "EXACT_SPEC_VALUE_RECONSTRUCTION",
                "SCALAR_PENTAGON",
                "SCALAR_HEXAGON",
            ],
            classification_phases)
        for phase in classification_phases
            phase_events = [
                event for event in events if event.phase == phase]
            @test first(phase_events).state == "STARTED"
            @test last(phase_events).state == "RETURNED"
            @test any(event.state == "OBSERVED" for event in phase_events)
        end
        perron_events = [
            event for event in events
            if event.phase == "MODULAR_CLASSIFICATION_PERRON_ROOTS"]
        @test first(perron_events).total == 2
        @test [
            only(event.coordinate) for event in perron_events
            if event.orientation == "ROOT_STARTED"] == ["0", "1"]
        @test last(perron_events).completed ==
              last(perron_events).total == 2
        exact_load = events[3]
        @test exact_load.completed == exact_load.total ==
              length(spec["F"]) + length(spec["R"])
        @test exact_load.unique_values == exact_load.cache_misses
        @test exact_load.cache_hits + exact_load.cache_misses ==
              exact_load.total
        @test exact_load.cache_hits >= 0
        mktemp() do _stderr_path, stderr_io
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "category_exact_loader", "FOCUSED_TEST",
                    "level-1-spec")(exact_load)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test document["phase"] ==
                  "EXACT_SPEC_VALUE_RECONSTRUCTION"
            @test document["unit_kind"] == "EXACT_VALUE"
            @test document["elapsed_nanoseconds"] isa Integer
            @test document["elapsed_nanoseconds"] >= 0
            @test occursin(
                "elapsed_ns=$(document["elapsed_nanoseconds"])",
                document["message"])
            @test occursin("unique_values=", document["message"])
            @test occursin("cache_hits=", document["message"])
            @test occursin("cache_misses=", document["message"])
        end
        mktemp() do _stderr_path, stderr_io
            empty_event = (
                phase = "EXACT_SPEC_VALUE_RECONSTRUCTION",
                state = "RETURNED",
                completed = 0,
                total = 0,
                coordinate = nothing,
                orientation = nothing,
                elapsed_nanoseconds = 1,
                unique_values = 0,
                cache_hits = 0,
                cache_misses = 0)
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "category_exact_loader", "FOCUSED_TEST",
                    "empty-spec")(empty_event)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test document["unit_ordinal"] == 1
            @test document["unit_count"] == 1
            @test document["elapsed_nanoseconds"] == 1
            @test occursin("completed=0/0", document["message"])
        end
        pentagon = only(filter(e->e.phase=="SCALAR_PENTAGON" && e.state=="RETURNED",events))
        hexagon = only(filter(e->e.phase=="SCALAR_HEXAGON" && e.state=="RETURNED",events))
        @test pentagon.completed == pentagon.total == 32
        @test hexagon.completed == hexagon.total == 32
        for phase in ("SCALAR_PENTAGON","SCALAR_HEXAGON")
            configuration=only(filter(e->e.phase==phase && e.orientation=="equation-blocks",events))
            @test configuration.workers==Threads.nthreads(:default)
            @test configuration.completed==0
        end
        for event in events
            @test event.scientific_authority === false
            @test event.execution_authority === false
            @test event.resume_authority === false
            @test event.standalone_authority === false
            @test event.elapsed_nanoseconds >= 0
        end

        mktemp() do _stderr_path, stderr_io
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "symmetry_a1_exact_verifier", "FOCUSED_TEST",
                    "level-1-closed-scalar")(pentagon)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            @test startswith(raw, "AUTOTQFT_PROGRESS ")
            @test endswith(raw, "\n")
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test document["schema"] ==
                  "scientific-operational-progress-event@v1-candidate"
            @test document["lane"] == "symmetry_a1_exact_verifier"
            @test document["context"] == "FOCUSED_TEST"
            @test document["phase"] == "SCALAR_PENTAGON"
            @test document["unit_ordinal"] == 32
            @test document["unit_count"] == 32
            @test document["state"] == "RETURNED"
            @test all(document[field] === false for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"))
        end

        mktemp() do _stderr_path, stderr_io
            unknown = (
                phase="SEARCH_TREE",
                state="PROGRESS",
                completed=8,
                total=nothing,
                coordinate=(3, 1),
                orientation=nothing,
                elapsed_nanoseconds=17,
            )
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "candidate_equivalence", "FOCUSED_TEST",
                    "based-ring-search")(unknown)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test document["unit_ordinal"] == 8
            @test document["unit_count"] === nothing
            @test occursin("completed=8/?", document["message"])
        end

        mktemp() do _stderr_path, stderr_io
            numerical = (
                phase="CYCLIC_NEAR_GROUP_NUMERICAL_SEED_REFINEMENT",
                state="OBSERVED",
                completed=3,
                total=80,
                coordinate=2,
                orientation=nothing,
                elapsed_nanoseconds=19,
                iteration=3,
                residual_evaluations=52,
                jacobian_builds=3,
                accepted_steps=2,
                maximum_residual=big"1e-20",
                residual_norm=big"2e-20",
                damping=big"1e-8",
            )
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "category_seed_proposer", "FOCUSED_TEST",
                    "z5-seed-slot-1")(numerical)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test occursin("coordinate=2", document["message"])
            @test occursin("iteration=3", document["message"])
            @test occursin(
                "residual_evaluations=52", document["message"])
            @test occursin("jacobian_builds=3", document["message"])
            @test occursin("accepted_steps=2", document["message"])
            @test occursin(
                "maximum_residual=1.00000000e-20", document["message"])
            @test occursin(
                "residual_norm=2.00000000e-20", document["message"])
            @test length(document["message"]) < 360
        end

        mktemp() do _stderr_path, stderr_io
            clock = Ref(UInt64(0))
            callback = ScientificExactVerifierProgress.
                _verifier_progress_callback(
                    "category_local_verifier", "THROTTLE_TEST",
                    "long-phase";
                    clock=() -> clock[],
                    observed_initial_interval_ns=UInt64(60),
                    observed_maximum_interval_ns=UInt64(240))
            event(state, completed) = (
                phase="LONG_EXACT_PHASE",
                state=state,
                completed=completed,
                total=10,
                coordinate=(completed,),
                orientation=nothing,
                elapsed_nanoseconds=Int(clock[]),
            )
            redirect_stderr(stderr_io) do
                callback(event("STARTED", 0))
                clock[] = 59
                callback(event("OBSERVED", 1))
                clock[] = 60
                callback(event("OBSERVED", 2))
                clock[] = 179
                callback(event("OBSERVED", 3))
                clock[] = 180
                callback(event("OBSERVED", 4))
                clock[] = 181
                callback(event("RETURNED", 10))
            end
            seekstart(stderr_io)
            documents = [
                JSON.parse(line[length("AUTOTQFT_PROGRESS ") + 1:end])
                for line in eachline(stderr_io)]
            @test [document["state"] for document in documents] == [
                "STARTED", "OBSERVED", "OBSERVED", "RETURNED"]
            @test [document["unit_ordinal"] for document in documents] == [
                1, 2, 4, 10]
        end

        # Exercise both real equation producers over two simulated hours.
        # Their 15-minute observations must not acquire a second outer backoff;
        # untimed first-block observations still use the existing outer pacer.
        for producer in (:completed_equation, :inside_equation)
            mktemp() do _stderr_path, stderr_io
                clock=Ref(UInt64(0))
                interval=UInt64(Verify._EQUATION_PROGRESS_MIN_INTERVAL_NS)
                callback=ScientificExactVerifierProgress._verifier_progress_callback(
                    "category_local_verifier","PACED_EQUATION_TEST",string(producer);
                    clock=()->clock[])
                redirect_stderr(stderr_io) do
                    tracker=Verify.start_progress(callback,"MATRIX_PENTAGON",()->8)
                    for _ in 1:4
                        Verify._observe_equation_progress_if_due!(tracker,(0,))
                    end
                    for ordinal in 1:8
                        clock[]+=interval
                        # Unsigned clock arithmetic also handles wraparound.
                        tracker.last_report_ns=time_ns()-interval
                        if producer==:completed_equation
                            Verify.advance_progress!(tracker,(ordinal,))
                        else
                            tracker.completed=ordinal
                            Verify._observe_equation_progress_if_due!(tracker,(ordinal,))
                        end
                    end
                    Verify.finish_progress!(tracker)
                end
                seekstart(stderr_io)
                documents=[JSON.parse(line[length("AUTOTQFT_PROGRESS ")+1:end])
                    for line in eachline(stderr_io)]
                @test [d["state"] for d in documents]==[
                    "STARTED";fill("OBSERVED",8);"RETURNED"]
                @test [d["unit_ordinal"] for d in documents[2:end-1]]==collect(1:8)
                @test all(!haskey(d,"observation_paced") for d in documents)
            end
        end

        observer_calls = Ref(0)
        broken = Verify.verify_closed_scalar_object(
            path; progress = event -> begin
                observer_calls[] += 1
                error("operational observer failure")
            end)
        @test observer_calls[] > 0
        @test broken == ordinary
    end

    # Compare the complete public verifier, including original completeness and
    # rigidity, with QQBar. A supplied image must not select fewer equations.
    ising=build_a1_spec(2)
    ising["indexing"]="multiplicity@v2"
    ising["F"]=Dict(key*"|1|1|1|1"=>value for (key,value) in ising["F"])
    ising["R"]=Dict(key*"|1|1"=>value for (key,value) in ising["R"])
    _with_spec(ising) do path
        loaded=Verify._load_matrix_spec_envelope(path)
        ordinary=Verify.verify_fusion_category_v2(path)
        @test ordinary[1]==:PROVED
        base,base_gen=Verify.Nemo.number_field(x^2-3,"base";cached=false)
        original=unique([v for block in values(loaded.data[4]) for v in values(block)])
        inputs=unique(vcat(original,conj.(original),[Verify.QQb(0),Verify.QQb(1)]))
        proposed=CF.relative_coefficient_home(base,sqrt(Verify.QQb(3)),sqrt(Verify.QQb(2)),inputs;
            basis=[one(base),base_gen],basis_images=C->[C(1),C(sqrt(Verify.QQb(3)))])
        proposed=CF.coefficient_home_from_coordinates(
            CF.coefficient_home_coordinates(proposed;encode_scalar=Verify.Exact.serialize_qqbar);
            decode_scalar=Verify.SpecIO.rebuild_exact)
        events=Any[]
        @test Verify.verify_fusion_category_v2(path;coefficient_home=proposed,
            progress=e->push!(events,e))==ordinary
        @test Verify.verify_fusion_category_v2(path;coefficient_home=proposed,
            progress=_event->error("broken relative matrix observer"))==ordinary
        reference_events=Any[]
        Verify.verify_fusion_category_v2(path;progress=e->push!(reference_events,e))
        for phase in ("MATRIX_ASSOCIATOR_INVERTIBILITY","MATRIX_PENTAGON")
            actual=only(e for e in events if e.phase==phase && e.state=="RETURNED")
            expected=only(e for e in reference_events if e.phase==phase && e.state=="RETURNED")
            @test actual.completed==actual.total==expected.completed==expected.total
        end
        key=first(k for (k,v) in ising["F"] if abs(Verify.rebuild_algnum(v))==inverse_sqrt_two)
        for damage in (:missing,:rigidity,:equation)
            changed=deepcopy(ising)
            damage==:missing && delete!(changed["F"],key)
            damage==:rigidity && (changed["F"][key]=Dict("rat"=>[0,1]))
            damage==:equation && (changed["F"][key]=Dict("rat"=>[1,1]))
            _with_spec(changed) do changed_path
                result=Verify.verify_fusion_category_v2(changed_path)
                @test result[1] in (:INPUT_INCOMPLETE,:DISPROVED)
                @test Verify.verify_fusion_category_v2(changed_path;coefficient_home=proposed)==result
            end
        end
    end

    matrix_spec = deepcopy(spec)
    matrix_spec["indexing"] = "multiplicity@v2"
    matrix_spec["F"] = Dict(
        key * "|1|1|1|1" => value
        for (key, value) in matrix_spec["F"])
    matrix_spec["R"] = Dict(
        key * "|1|1" => value
        for (key, value) in matrix_spec["R"])
    _with_spec(matrix_spec) do path
        ordinary = Verify.verify_braided_v2(path)
        @test ordinary[1] == :PROVED

        events = Any[]
        observed = Verify.verify_braided_v2(
            path; progress = event -> push!(events, event))
        @test observed == ordinary
        exact_load_returned = only([
            event for event in events
            if event.phase == "EXACT_SPEC_VALUE_RECONSTRUCTION" &&
               event.state == "RETURNED"])
        @test exact_load_returned.completed ==
              exact_load_returned.total ==
              length(matrix_spec["F"]) + length(matrix_spec["R"])
        @test exact_load_returned.unique_values ==
              exact_load_returned.cache_misses
        @test exact_load_returned.cache_hits >= 0
        pentagon_returned = only([
            event for event in events
            if event.phase == "MATRIX_PENTAGON" &&
               event.state == "RETURNED"])
        hexagon_returned = only([
            event for event in events
            if event.phase == "MATRIX_HEXAGON" &&
               event.state == "RETURNED"])
        @test pentagon_returned.completed ==
              pentagon_returned.total == 16
        @test pentagon_returned.strict_unit_identities == 15
        @test all(
            !hasproperty(pentagon_returned, field)
            for field in (
                :formal_zero_predicates,
                :exact_residual_evaluations,
                :exact_residual_cache_hits,
                :monomial_evaluations,
                :monomial_cache_hits,
                :monomial_cache_entries,
                :monomial_cache_saturated,
                :residual_cache_entries,
                :residual_cache_saturated))
        @test hexagon_returned.completed ==
              hexagon_returned.total == 16
        associator_returned = only([
            event for event in events
            if event.phase == "MATRIX_ASSOCIATOR_INVERTIBILITY" &&
               event.state == "RETURNED"])
        @test associator_returned.exact_isometry_attempts == 0
        @test associator_returned.exact_isometry_certificates == 0
        @test associator_returned.determinant_evaluations == 0
        @test associator_returned.scalar_nonzero_checks ==
              associator_returned.total
        @test any(
            event.phase == "MATRIX_HEXAGON" &&
            event.state == "OBSERVED" &&
            event.orientation == "matrix-block-start"
            for event in events)
        @test all(
            event.scientific_authority === false &&
            event.execution_authority === false &&
            event.resume_authority === false &&
            event.standalone_authority === false
            for event in events)

        matrix_entry = only([
            event for event in events
            if event.phase == "MATRIX_PENTAGON" &&
               event.state == "RETURNED"])
        mktemp() do _stderr_path, stderr_io
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "category_local_verifier", "FOCUSED_MATRIX",
                    "matrix-item-1")(matrix_entry)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            @test startswith(raw, "AUTOTQFT_PROGRESS ")
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test document["phase"] == "MATRIX_PENTAGON"
            @test document["state"] == "RETURNED"
            @test occursin("completed=16/16", document["message"])
            @test occursin("strict_unit_identities=15", document["message"])
            for field in (
                    "formal_zero_predicates",
                    "exact_residual_evaluations",
                    "exact_residual_cache_hits",
                    "monomial_evaluations",
                    "monomial_cache_hits",
                    "monomial_cache_entries",
                    "monomial_cache_saturated",
                    "residual_cache_entries",
                    "residual_cache_saturated")
                @test !occursin("$field=", document["message"])
            end
        end

        associator_block_start = only([
            event for event in events
            if event.phase == "MATRIX_ASSOCIATOR_INVERTIBILITY" &&
               event.state == "OBSERVED" &&
               event.orientation == "matrix-block-start"])
        mktemp() do _stderr_path, stderr_io
            redirect_stderr(stderr_io) do
                verifier_progress_callback(
                    "category_local_verifier", "FOCUSED_MATRIX",
                    "matrix-item-1")(associator_block_start)
            end
            seekstart(stderr_io)
            raw = read(stderr_io, String)
            document = JSON.parse(chomp(raw)[length(
                "AUTOTQFT_PROGRESS ") + 1:end])
            @test occursin(
                "block_dimension=$(associator_block_start.block_dimension)",
                document["message"])
            for field in (
                    "scalar_nonzero_checks",
                    "exact_isometry_attempts",
                    "exact_isometry_certificates",
                    "determinant_evaluations")
                @test occursin("$field=", document["message"])
            end
        end
    end
end

@testset "strict matrix unit identities preserve their input premises" begin
    original = JSON.parsefile(joinpath(@__DIR__, "..", "fixtures", "mult_control_a4.spec.json"))
    unit = original["unit"]
    repeated = only(row[1] for row in original["N"]
        if row[1] == row[2] == row[3] && row[4] == 2)
    for coordinate in (
            (unit,repeated,repeated,repeated,repeated,repeated,1,1,2,1),
            (repeated,unit,repeated,repeated,repeated,repeated,1,1,1,2),
            (repeated,repeated,unit,repeated,repeated,repeated,1,1,1,2))
        key = join(coordinate, "|")
        valid = deepcopy(original)
        valid["F"][key] = Dict("rat" => [0,1])
        _with_spec(valid) do path
            events = Any[]
            @test Verify.verify_fusion_category_v2(path;
                progress=event->push!(events,event))[1] == :PROVED
            returned = only(event for event in events
                if event.phase == "MATRIX_PENTAGON" && event.state == "RETURNED")
            @test returned.strict_unit_identities == 595
            @test returned.completed == returned.total
        end
        valid["F"][key] = Dict("rat" => [1,1])
        _with_spec(valid) do path
            verdict = Verify.verify_fusion_category_v2(path)
            @test verdict[1] == :INPUT_INVALID
            @test occursin("canonical value", verdict[2])
        end
    end
end

@testset "common-field producer, complete predicates and selected consumers" begin
    # A genuine multiplicity-2 control, with all values already in one field.
    original = Verify.load_spec_document(joinpath(@__DIR__, "..", "fixtures", "mult_control_a4.spec.json"))
    K,z = Nemo.cyclotomic_field(12; cached=false)
    root = Verify.Exact.standard_primitive_root(12)
    function value(raw)
        haskey(raw,"rat") && return K(Nemo.QQ(raw["rat"]...))
        p,i = raw["coeffs"],raw["root_index"]
        s = z + inv(z)
        p == [-3,0,1] && return s
        p == [-1,0,3] && return inv(s)
        p == [-1,0,27] && return inv(3s)
        p == [1,1,1] && return i==1 ? z^8 : z^4
        p == [1,3,9] && return (i==1 ? z^8 : z^4)/3
        error("unaccounted fixture coefficient")
    end
    function blocks(table, arity)
        out = Dict{Any,Any}()
        for (key,raw) in table
            parts = split(key,'|')
            base,index = Tuple(String.(parts[1:arity])),Tuple(parse.(Int,parts[arity+1:end]))
            get!(out,base,Dict{Any,Any}())[index] = value(raw)
        end
        out
    end
    N = Dict((a,b,c)=>n for (a,b,c,n) in original["N"])
    F,R = blocks(original["F"],6),blocks(original["R"],3)
    compact = Verify.SpecIO.matrix_spec(original["labels"],original["unit"],N,F;
        rblocks=R,coefficient_field=(K,root))
    @test length(compact["F"])==length(original["F"])
    @test length(compact["R"])==length(original["R"])
    @test any(haskey(v,"coordinates") for v in values(compact["F"]))
    _with_spec(compact) do path
        scalar,loaded = Verify._load_complete_category(path)
        @test !scalar
        @test loaded.coefficient_field !== nothing
        ordinary = Verify.load_spec_v2(path)
        for (name,arity,table) in (("F",6,ordinary[4]),("R",3,ordinary[5]))
            for (base,block) in table, (index,v) in block
                key = join((base...,index...),'|')
                @test v == Verify.rebuild_exact(original[name][key])
            end
        end
        events = Any[]
        checked = Verify.verify_category(path; braided=true, progress=e->push!(events,e))
        @test checked.fusion[1]==checked.braiding[1]==:PROVED
        @test any(e.phase=="EXACT_INPUT_FIELD" && e.state=="RETURNED" for e in events)
        @test !any(e.phase=="MATRIX_COEFFICIENT_IMAGE_REPLAY" for e in events)
        @test any(e.phase=="MATRIX_PENTAGON" && e.completed==e.total for e in events)
    end
    @test_throws Verify.SpecificationInputError Verify.SpecIO.matrix_spec(
        original["labels"],original["unit"],N,F; rblocks=R,coefficient_field=(K,Verify.QQb(1)))

    # Q(nonreal cube-root(2)) is not conjugation closed. Ordinary coherence
    # must not acquire that optional physical/arithmetic precondition.
    P,t = Nemo.polynomial_ring(Nemo.QQ,"t";cached=false)
    L,a = Nemo.number_field(t^3-2,"a";cached=false)
    image = Verify.rebuild_exact(Dict("coeffs"=>[-2,0,0,1],
        "root_order"=>"real_imag_lex_exact@v1","root_index"=>2))
    labels = string.(0:2)
    plus(x,y) = string(mod(parse(Int,x)+parse(Int,y),3))
    u(x,y) = x=="1" && y=="2" ? a : one(L)
    n = Dict((x,y,plus(x,y))=>1 for x in labels for y in labels)
    f = Dict((x,y,z,plus(plus(x,y),z),plus(x,y),plus(y,z)) =>
        Dict((1,1,1,1)=>u(y,z)*u(x,plus(y,z))/(u(x,y)*u(plus(x,y),z)))
        for x in labels[2:3] for y in labels[2:3] for z in labels[2:3])
    r = Dict((x,y,plus(x,y))=>Dict((1,1)=>u(y,x)/u(x,y)) for x in labels[2:3] for y in labels[2:3])
    proposal = Verify.SpecIO.matrix_spec(labels,"0",n,f;rblocks=r,coefficient_field=(L,image))
    _with_spec(proposal) do path
        checked = Verify.verify_category(path;braided=true)
        @test checked.fusion[1]==checked.braiding[1]==:PROVED
    end
    scalar = merge(proposal, Dict("indexing"=>"scalar@v1",
        "F"=>Dict(join(split(k,'|')[1:6],'|')=>v for (k,v) in proposal["F"]),
        "R"=>Dict(join(split(k,'|')[1:3],'|')=>v for (k,v) in proposal["R"])))
    _with_spec(scalar) do path
        checked = Verify.verify_category(path;braided=true)
        @test checked.fusion[1]==checked.braiding[1]==:PROVED
    end
    trivial = merge(scalar, Dict("labels"=>["0"],"N"=>[["0","0","0",1]],
        "F"=>Dict(),"R"=>Dict()))
    _with_spec(trivial) do path
        checked = Verify.verify_category(path;braided=true)
        @test checked.fusion[1]==checked.braiding[1]==:PROVED
    end
    reducible = merge(proposal,Dict("coefficient_field"=>Dict("coeffs"=>[-1,0,1],
        "root_order"=>"real_imag_lex_exact@v1","root_index"=>2)))
    _with_spec(reducible) do path
        @test Verify.verify_category(path;braided=true).fusion[1]==:INPUT_INVALID
    end
    _with_spec(merge(trivial,Dict("coefficient_field"=>nothing))) do path
        @test Verify.verify_category(path;braided=true).fusion[1]==:INPUT_INVALID
    end
    # A selected higher-degree coefficient must use exact polynomial evaluation,
    # not a chain of expensive QQBar intermediate sums/products. Compare with
    # the independent polynomial-image equality primitive used by field replay.
    K35,z35 = Nemo.cyclotomic_field(35;cached=false)
    root35 = Verify.Exact.standard_primitive_root(35)
    coefficients = [Nemo.QQ(i*i+3i+1,i+2) for i in 0:Nemo.degree(K35)-1]
    literal = Dict("coordinates"=>[[BigInt(Nemo.numerator(q)),BigInt(Nemo.denominator(q))] for q in coefficients])
    decoder = Verify.SpecIO.ExactValueDecoder(Verify.Exact.serialize_qqbar(root35))
    selected = Verify.SpecIO.decode_exact_value!(decoder,literal)
    expected = K35(parent(Nemo.defining_polynomial(K35))(coefficients))
    @test Verify.CoefficientFields.embedded_value_equals(K35,root35,expected,selected)
end

println("verify_scalar_progress_test: PASS")
