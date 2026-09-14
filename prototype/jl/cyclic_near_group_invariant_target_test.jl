#!/usr/bin/env julia

using Test
using Nemo

include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantTarget

const Cuntz = CyclicNearGroupCuntzCategory
const Target = CyclicNearGroupInvariantTarget

function matches_base(branch, invariants)
    branch.order == invariants.order &&
        branch.multiplicity == invariants.multiplicity &&
        branch.delta == invariants.delta &&
        branch.pairing == invariants.pairing &&
        branch.a == invariants.a &&
        branch.c == invariants.c
end

function branch_signature(branch)
    (
        branch_key(branch),
        branch.order,
        branch.multiplicity,
        branch.pairing_parameter,
        branch.quadratic_exponent,
        branch.cubic_root_index,
        branch.delta,
        branch.pairing,
        branch.a,
        branch.c,
    )
end

@testset "complete degree-three norm row-space consequences" begin
    C,z = cyclotomic_field(5)
    for K in (QQ,C)
        scale = K===QQ ? K(2) : 1+z
        # Columns are x^2, xy, y^2, x, y, 1. Empty consequences do not mean
        # a solution exists: <x^2,xy-1> derives x here but needs another
        # multiplication to derive 1. Only a replayed constant excludes.
        cases = [
            (zero_matrix(K,0,6),zero_matrix(K,0,3)),
            (zero_matrix(K,2,6),zero_matrix(K,0,3)),
            (matrix(K,[[1,0,0,0,0,-1]]),zero_matrix(K,0,3)),
            (matrix(K,[[1,0,0,0,0,0],[1,0,0,1,1,0]]),matrix(K,[[1,1,0]])),
            (matrix(K,[[1,0,0,0,0,0],[0,1,0,0,0,-1]]),matrix(K,[[1,0,0]])),
            (matrix(K,[[1,0,0,0,0,-1],[1,0,0,0,0,0]]),nothing),
            (matrix(K,[[1,0,0,0,0,-1],[1,0,0,1,0,-1]]),nothing),
        ]
        for (input,expected) in cases
            original = deepcopy(input)
            for norms in (input,input[end:-1:1,:],scale*input,vcat(input,scale*input))
                @test Target._norm_linear_consequences(norms,2)==expected
            end
            @test input==original
        end
        @test_throws ErrorException Target._norm_linear_consequences(zero_matrix(K,1,5),2)
    end
end

@testset "source-blind cyclic near-group invariant targets" begin
    @test b_equation_denominator(1) == 5
    @test b_equation_denominator(3) == 19
    @test b_equation_denominator(5) == 41
    @test b_equation_denominator(14) == 239
    @test_throws ErrorException b_equation_denominator(true)

    n1 = enumerate_cyclic_near_group_branches(1)
    branch_progress = Any[]
    n3 = enumerate_cyclic_near_group_branches(
        3; progress=event -> push!(branch_progress, event))
    n5 = enumerate_cyclic_near_group_branches(5)
    n14 = enumerate_cyclic_near_group_branches(14)
    @test length(n1) == 3
    @test length(n3) == 6
    @test length(n5) == 12
    @test length(n14) == 36
    @test [(event.state, event.completed, event.total)
           for event in branch_progress] == [
        ("STARTED", 0, 2),
        ("OBSERVED", 1, 2),
        ("OBSERVED", 2, 2),
        ("RETURNED", 2, 2),
    ]
    @test all(
        event.phase == "CYCLIC_NEAR_GROUP_BASE_BRANCH_ENUMERATION" &&
        event.scientific_authority === false &&
        event.execution_authority === false &&
        event.resume_authority === false &&
        event.standalone_authority === false
        for event in branch_progress)
    @test Set(branch.pairing_parameter for branch in n1) == Set([0])
    @test Set(branch.pairing_parameter for branch in n3) == Set([1, 2])
    @test Set(branch.pairing_parameter for branch in n5) == Set([1, 2, 3, 4])
    @test Set(branch.pairing_parameter for branch in n14) ==
          Set([1, 3, 5, 9, 11, 13])
    @test all(
        count(row -> row.pairing_parameter == parameter, n5) == 3
        for parameter in (1, 2, 3, 4))
    @test all(
        count(row -> row.pairing_parameter == parameter, n14) == 6
        for parameter in (1, 3, 5, 9, 11, 13))
    @test length(unique(branch_key.(n14))) == length(n14)

    @test cyclic_automorphism_multipliers(14) == [1, 3, 5, 9, 11, 13]
    @test cyclic_automorphism_indices(5, 2) == [0, 2, 4, 1, 3]
    @test_throws ErrorException cyclic_automorphism_indices(14, 2)
    n14_orbits = cyclic_branch_automorphism_orbits(n14)
    @test length(n14_orbits) == 12
    @test all(length(orbit) == 3 for orbit in n14_orbits)
    @test sort(branch_key.(vcat(n14_orbits...))) ==
          sort(branch_key.(n14))
    for orbit in n14_orbits
        representative = first(orbit)
        @test all(
            branch_automorphism_multiplier(representative, member) in
                cyclic_automorphism_multipliers(14)
            for member in orbit)
    end
    @test branch_automorphism_multiplier(n14[1], n14[2]) === nothing
    @test_throws ErrorException cyclic_branch_automorphism_orbits(
        CyclicNearGroupBranch[])

    repeated_n5 = enumerate_cyclic_near_group_branches(5)
    @test branch_signature.(repeated_n5) == branch_signature.(n5)
    for branch in vcat(n1, n3, n5, n14)
        @test Cuntz.validate_cyclic_near_group_base(
            branch.order, branch.multiplicity, branch.delta,
            branch.pairing, branch.a, branch.c) === nothing
        @test !hasfield(typeof(branch), :b)
    end

    @test_throws ErrorException enumerate_cyclic_near_group_branches(
        5; pairing_parameters=[2, 1])
    @test_throws ErrorException enumerate_cyclic_near_group_branches(
        5; pairing_parameters=[1, 1])
    @test_throws ErrorException enumerate_cyclic_near_group_branches(
        5; pairing_parameters=[0])

    for system in (
            z3_plus_3_invariants(),
            z3_plus_3_invariants(conjugate_system=true))
        branch = only(filter(row -> matches_base(row, system), n3))
        residuals = b_equation_residuals(branch, system.b)
        @test length(residuals) == 19
        @test count(row -> row.equation == "B_ZERO", residuals) == 1
        @test count(row -> row.equation == "FOURIER", residuals) == 3
        @test count(row -> row.equation == "CONJUGATION", residuals) == 3
        @test count(row -> row.equation == "AUTOCORRELATION", residuals) == 3
        @test count(row -> row.equation == "CUBIC", residuals) == 9
        @test all(row -> iszero(row.residual), residuals)
        @test complete_invariants(
            branch, system.b; source_branch=system.source_branch) == system

        mutated = copy(system.b)
        mutated[1] += Cuntz.Q(1)
        @test any(
            row -> !iszero(row.residual),
            b_equation_residuals(branch, mutated))
        rejection_progress = Any[]
        @test_throws ErrorException complete_invariants(
            branch, mutated;
            progress=event -> push!(rejection_progress, event))
        failed = only(event for event in rejection_progress
            if event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
               event.state == "FAILED")
        @test failed.completed == 1
        @test failed.coordinate == ("B_ZERO", 0, -1)
    end
end

@testset "exact real quotient images with complete root accounting" begin
    K,z = cyclotomic_field(4)
    P,t = polynomial_ring(K,"t")
    image(v) = Nemo.evaluate(parent(defining_polynomial(K))(v),root_of_unity(Cuntz.Q,4))
    f = t^4-10t^2+1
    polynomials = [one(P),zero(P),t,t^2,(1+z)*t+2,t^4]
    events = Any[]
    result = Target._real_quotient_images(f,polynomials,image;progress=e->push!(events,e))
    expected = sort!(Nemo.roots(Cuntz.Q,Nemo.QQ["t"][1]([1,0,-10,0,1]));lt=Nemo.is_less_root_order)
    @test result.roots==expected
    @test result.images==[[sum((image(coeff(p,j))*root^j for j in 0:degree(p));init=Cuntz.Q(0))
        for p in polynomials] for root in expected]
    @test last(events).state=="RETURNED" && last(events).completed==last(events).total==7
    @test all(e.scientific_authority===false && e.resume_authority===false for e in events)
    @test Target._real_quotient_images(f,polynomials,image;progress=_ -> error("observer unavailable"))==result
    @test isempty(Target._real_quotient_images(t^4+1,polynomials,image).roots)
    @test_throws ErrorException Target._real_quotient_images((t-1)^2,polynomials,image)
    @test_throws ErrorException Target._real_quotient_images(2f,polynomials,image)
    @test_throws ErrorException Target._real_quotient_images(one(P),polynomials,image)
    # Close conjugate roots force precision refinement; interval overlap is
    # not itself acceptance. Exact norm inclusion and the final count are.
    B,s = Target.Hecke.quadratic_field(2)
    U,u = polynomial_ring(B,"u")
    tiny = B(1)//B(big(2)^80)
    close = (u-s)*(u-s-tiny)*(u+s)*(u+s+tiny)
    embed(v) = Cuntz.Q(coeff(v,0))+Cuntz.Q(coeff(v,1))*sqrt(Cuntz.Q(2))
    close_events = Any[]
    found = Target._real_quotient_images(close,[u,u^2],embed;progress=e->push!(close_events,e))
    @test Set(found.roots)==Set([sqrt(Cuntz.Q(2)),sqrt(Cuntz.Q(2))+Cuntz.Q(1)//Cuntz.Q(big(2)^80),
        -sqrt(Cuntz.Q(2)),-sqrt(Cuntz.Q(2))-Cuntz.Q(1)//Cuntz.Q(big(2)^80)])
    @test found.images==[[root,root^2] for root in found.roots]
    @test any(e.coordinate!==nothing && first(e.coordinate)=="SOURCE_ROOT_EXCLUSION" &&
        e.coordinate[2]>64 for e in close_events)
end

@testset "complete Z13 source reduction and real images, not categories" begin
    branches = enumerate_cyclic_near_group_branches(13)
    orbits = cyclic_branch_automorphism_orbits(branches)
    @test length(branches)==36 && length(orbits)==6
    @test all(length(orbit)==6 for orbit in orbits)
    survivors = String[]
    for orbit in orbits
        branch = first(orbit)
        before = branch_signature(branch)
        events = Any[]
        target = reduce_odd_cyclic_branch(branch;progress=e -> begin
            push!(events,e)
            if e.phase=="CYCLIC_ODD_SOURCE_REDUCTION"
                println("Z13_TARGET ",branch_key(branch)," ",e.state," ",e.coordinate)
                flush(stdout)
            end
        end)
        d = ncols(target.affine)-1
        @test nrows(target.affine)==26 && d==3
        @test length(target.b)==length(target.conjugates)==13
        @test length(target.residuals)==209
        @test count(row -> row.equation=="CUBIC",target.residuals)==169
        @test branch_signature(branch)==before
        @test last(events).state=="RETURNED" && last(events).completed==last(events).total==6
        @test all(e.scientific_authority===false && e.resume_authority===false for e in events)
        # Injectivity and actual conjugation are proved by the coefficient
        # embedding. Check the entire original equation stream, not a prefix;
        # repeated binary QQBar factorization is not additional independence.
        base=target.base
        if target.norm_reduction !== nothing
            push!(survivors,branch_key(branch))
            reduction = target.norm_reduction
            K = target.field
            im = base.imaginary_unit
            original_affine,original_norms = Target._cyclic_linear_norms(
                13,K,im,base.delta,base.sqrt_order,base.pairing,base.a,base.c,base.bar)
            @test ncols(original_affine)==5 && nrows(reduction.constraints)==1
            @test reduction.substitution[reduction.free,:]==
                hcat(zero_matrix(K,d,1),identity_matrix(K,d))
            @test original_affine[:,2:5]*reduction.substitution +
                hcat(original_affine[:,1:1],zero_matrix(K,26,d))==target.affine
            # Exact polynomial comparison on the whole constraint locus, not
            # sampled agreement: reconstruct every original residual and norm
            # before substituting, then compare all coefficients afterwards.
            P,u = polynomial_ring(K,["old$j" for j in 1:4])
            coords = [original_affine[j,1]+sum(original_affine[j,k+1]*u[k] for k in 1:4)
                for j in 1:26]
            b = [coords[x]+im*coords[x+13] for x in 1:13]
            conjugates = [coords[x]-im*coords[x+13] for x in 1:13]
            old = []
            Cuntz.visit_cyclic_near_group_b_residuals(row -> push!(old,row),
                13,base.delta,base.pairing,base.a,b,base.c,base.sqrt_order,base.bar.(base.pairing),conjugates)
            new = gens(parent(first(target.b)))
            substitute = [reduction.substitution[j,1]+sum(reduction.substitution[j,k+1]*new[k] for k in 1:d)
                for j in 1:4]
            @test all(evaluate(old[j].residual,substitute)==target.residuals[j].residual for j in eachindex(old))
            @test all(evaluate(b[j],substitute)==target.b[j] &&
                evaluate(conjugates[j],substitute)==target.conjugates[j] for j in 1:13)
            oldpowers = [[u[i]*u[j] for i in 1:4 for j in i:4];u;[one(P)]]
            newpowers = [[new[i]*new[j] for i in 1:d for j in i:d];new;[one(parent(first(new)))]]
            @test all(evaluate(sum(original_norms[i,j]*oldpowers[j] for j in eachindex(oldpowers)),substitute)==
                sum(target.norms[i,j]*newpowers[j] for j in eachindex(newpowers)) for i in 1:12)
        end
        for point in (fill(0,d), [(-1)^j*j for j in 1:d])
            values = [evaluate(p,target.field.(point)) for p in target.b]
            original = []
            Cuntz.visit_cyclic_near_group_b_residuals(
                row -> push!(original,row),13,base.delta,base.pairing,base.a,values,base.c,
                base.sqrt_order,base.bar.(base.pairing),base.bar.(values))
            @test [(r.equation,r.x,r.y) for r in original] ==
                [(r.equation,r.x,r.y) for r in target.residuals]
            @test all(original[j].residual==evaluate(
                target.residuals[j].residual,target.field.(point)) for j in eachindex(original))
            @test any(!iszero(row.residual) for row in original)
            @test all(evaluate(target.conjugates[j],target.field.(point))==base.bar(values[j])
                for j in eachindex(values))
        end
        # Full QQBar transport control at b=0 exercises every phase/constant
        # without manufacturing high-degree repeated arithmetic in the test.
        zero_original=b_equation_residuals(branch,fill(Cuntz.Q(0),13))
        zero_field=[]
        Cuntz.visit_cyclic_near_group_b_residuals(
            row -> push!(zero_field,row),13,base.delta,base.pairing,base.a,fill(zero(target.field),13),
            base.c,base.sqrt_order,base.bar.(base.pairing),fill(zero(target.field),13))
        images=Dict()
        @test all(zero_original[j].residual==get!(() -> target.image(zero_field[j].residual),
            images,zero_field[j].residual) for j in eachindex(zero_original))
        println("Z13_TARGET_RETURN ",branch_key(branch)," free=",d,
            " norm_rank=",rank(target.norms)," consequences=",
            target.norm_reduction===nothing ? "contradiction" : nrows(target.norm_reduction.constraints))
        flush(stdout)
        complete_events = Any[]
        solutions = complete_z13_branch(branch;progress=e -> begin
            push!(complete_events,e)
            if e.phase in ("CYCLIC_Z13_QUARTIC_REDUCTION","CYCLIC_REAL_QUOTIENT_IMAGES")
                println("Z13_COMPLETION ",branch_key(branch)," ",e.state," ",e.completed,"/",e.total," ",e.coordinate)
                flush(stdout)
            end
        end)
        @test length(solutions)==(target.norm_reduction===nothing ? 0 : 4)
        @test all(length(values)==13 && values[1]==-inv(branch.delta) for values in solutions)
        @test length(unique(solutions))==length(solutions)
        @test branch_signature(branch)==before
        @test all(e.scientific_authority===false && e.resume_authority===false for e in complete_events)
        if !isempty(solutions)
            @test last(complete_events).state=="RETURNED" &&
                last(complete_events).completed==last(complete_events).total==27
            @test any(e.phase=="CYCLIC_Z13_QUARTIC_REPLAY" && e.state=="RETURNED" &&
                e.completed==e.total==209 for e in complete_events)
        end
        println("Z13_COMPLETE_RETURN ",branch_key(branch)," source_vectors=",length(solutions));flush(stdout)
        if branch==first(first(orbits))
            broken = reduce_odd_cyclic_branch(branch;progress=_ -> error("observer unavailable"))
            # Canonical exact coefficient expressions compare different
            # process-local relative-field parents, never floating values.
            @test string(defining_polynomial(target.field))==string(defining_polynomial(broken.field))
            @test all(string(getproperty(target,key))==string(getproperty(broken,key))
                for key in (:affine,:norms,:b,:conjugates,:residuals,:norm_reduction))
            K,im,delta,sqrt_order,pairing,a,c,bar,_ = Target._odd_cyclic_exact_base(branch)
            @test_throws ErrorException Target._cyclic_linear_norms(
                13,K,im,delta,sqrt_order,pairing,a,c,bar;self_inverse=K(0))
            changed_residuals=copy(target.residuals)
            changed_residuals[1]=merge(changed_residuals[1],(residual=one(parent(first(target.b))),))
            @test_throws ErrorException Target._z13_source_parameterization(
                merge(target,(residuals=changed_residuals,)))
        end
    end
    @test survivors==["z13-plus-13-p1-q12-c1","z13-plus-13-p2-q24-c3"]
    @test_throws ErrorException reduce_odd_cyclic_branch(first(enumerate_cyclic_near_group_branches(3)))
    @test_throws ErrorException complete_z13_branch(first(enumerate_cyclic_near_group_branches(3)))
    branch=first(branches)
    @test_throws ErrorException reduce_odd_cyclic_branch(CyclicNearGroupBranch(
        13,13,branch.pairing_parameter,branch.quadratic_exponent,branch.cubic_root_index,
        branch.delta,branch.pairing,branch.a,branch.c+1))
    @test_throws ErrorException complete_z13_branch(CyclicNearGroupBranch(
        13,13,branch.pairing_parameter,branch.quadratic_exponent,branch.cubic_root_index,
        branch.delta,branch.pairing,branch.a,branch.c+1))
end

@testset "complete Z15 source targets and exact quartic quotients, not categories" begin
    branches = enumerate_cyclic_near_group_branches(15)
    orbits = cyclic_branch_automorphism_orbits(branches)
    @test length(branches)==24 && length(orbits)==12
    @test all(length(orbit)==2 for orbit in orbits)
    survivors = String[]
    for orbit in orbits
        branch = first(orbit)
        before = deepcopy(branch_signature(branch))
        events = Any[]
        target = reduce_odd_cyclic_branch(branch;progress=e -> begin
            push!(events,e)
            if e.phase=="CYCLIC_ODD_SOURCE_REDUCTION"
                println("Z15_TARGET ",branch_key(branch)," ",e.state," ",e.coordinate)
                flush(stdout)
            end
        end)
        base,K = target.base,target.field
        d = ncols(target.affine)-1
        @test nrows(target.affine)==30 && d in (3,4,5)
        @test length(target.b)==length(target.conjugates)==15
        @test length(target.residuals)==b_equation_denominator(15)==271
        @test Dict(kind=>count(row->row.equation==kind,target.residuals)
            for kind in ("B_ZERO","FOURIER","CONJUGATION","AUTOCORRELATION","CUBIC"))==
            Dict("B_ZERO"=>1,"FOURIER"=>15,"CONJUGATION"=>15,"AUTOCORRELATION"=>15,"CUBIC"=>225)
        @test all(iszero(row.residual) for row in target.residuals
            if row.equation in ("B_ZERO","FOURIER","CONJUGATION"))
        @test target.image(base.sqrt_order)==sqrt(Cuntz.Q(15))
        @test target.image(base.imaginary_unit)==root_of_unity(Cuntz.Q,4)
        @test target.image.(base.pairing)==branch.pairing && target.image.(base.a)==branch.a
        @test target.image(base.c)==branch.c && target.image(base.delta)==branch.delta
        @test all(base.bar(value)==value for value in target.affine)
        @test branch_signature(branch)==before
        @test last(events).state=="RETURNED" && last(events).completed==last(events).total==6
        @test all(e.scientific_authority===false && e.resume_authority===false for e in events)
        if target.norm_reduction !== nothing
            push!(survivors,branch_key(branch))
            @test d==5 && nrows(target.norm_reduction.constraints)==0
            @test target.norm_reduction.free isa Vector{Int}
            @test target.norm_reduction.free==collect(1:5)
            @test target.norm_reduction.substitution==hcat(zero_matrix(K,5,1),identity_matrix(K,5))
            # Surviving this necessary screen is not an exact source solution:
            # all 225 original cubic polynomials remain in the same target.
            @test any(!iszero(row.residual) for row in target.residuals if row.equation=="CUBIC")
            quotient_events = Any[]
            f,coordinates = Target._z15_source_parameterization(target;progress=e->begin
                push!(quotient_events,e)
                if e.phase=="CYCLIC_Z15_QUARTIC_REDUCTION"
                    println("Z15_QUOTIENT ",branch_key(branch)," ",e.state," ",e.coordinate);flush(stdout)
                end
            end)
            @test degree(f)==4 && length(coordinates)==d
            @test degree(gcd(f,derivative(f)))==0
            substitute(p) = sum((c*prod(coordinates[i]^e[i] for i in 1:d)
                for (e,c) in zip(exponent_vectors(p),coefficients(p)));init=zero(parent(f)))
            @test all(iszero(rem(substitute(row.residual),f)) for row in target.residuals)
            @test all(base.bar(c)==c for p in coordinates for c in coefficients(p))
            @test any(e.phase=="CYCLIC_Z15_QUARTIC_REPLAY" && e.state=="RETURNED" &&
                e.completed==e.total==626 for e in quotient_events)
            @test all(!e.scientific_authority && !e.resume_authority for e in quotient_events)
            if length(survivors)==1
                @test Target._z15_source_parameterization(target;
                    progress=_ -> error("observer unavailable"))==(f,coordinates)
                # Invertible row scaling and duplicating an existing equation
                # into an identically zero row preserve the entire ideal.
                scaled = [merge(row,(residual=(K(2)+base.imaginary_unit)^mod(i,3)*row.residual,))
                    for (i,row) in enumerate(target.residuals)]
                @test iszero(scaled[1].residual)
                scaled[1] = merge(scaled[1],(residual=scaled[end].residual,))
                @test Target._z15_source_parameterization(
                    merge(target,(residuals=scaled,)))==(f,coordinates)
                changed = copy(target.residuals)
                changed[1] = merge(changed[1],(residual=one(parent(first(target.b))),))
                failures = Any[]
                @test_throws ErrorException Target._z15_source_parameterization(
                    merge(target,(residuals=changed,));progress=e->push!(failures,e))
                @test last(failures).state=="FAILED"
                @test_throws ErrorException Target._z15_source_parameterization(
                    merge(target,(residuals=target.residuals[1:end-1],)))
            end
        else
            @test d in (3,4)
            @test Target._z15_source_parameterization(target)===nothing
        end
        println("Z15_TARGET_RETURN ",branch_key(branch)," norm_excluded=",target.norm_reduction===nothing);flush(stdout)
        if branch==first(first(orbits))
            broken = reduce_odd_cyclic_branch(branch;progress=_ -> error("observer unavailable"))
            @test all(string(getproperty(target,key))==string(getproperty(broken,key))
                for key in (:affine,:norms,:b,:conjugates,:residuals,:norm_reduction))
        end
    end
    @test survivors==["z15-plus-15-p1-q14-c1","z15-plus-15-p2-q28-c3",
        "z15-plus-15-p7-q8-c3","z15-plus-15-p11-q4-c1"]
    @test_throws ErrorException complete_z13_branch(first(branches))
    @test z13_source_field_coordinates((order=15,multiplicity=15))===nothing
    @test z15_source_field_coordinates((order=13,multiplicity=13))===nothing
    failures = Any[]
    @test_throws ErrorException reduce_odd_cyclic_branch(
        first(enumerate_cyclic_near_group_branches(14));progress=e->push!(failures,e))
    @test first(failures).state=="STARTED" && last(failures).state=="FAILED"
end

@testset "complete Z14 source branch, not category verification" begin
    branches = enumerate_cyclic_near_group_branches(14; pairing_parameters=[1])
    branch = only(row for row in branches if branch_key(row) == "z14-plus-14-p1-q27-c1")
    unchanged = branch_signature(branch)
    events = Any[]
    solutions = complete_z14_branch(branch; progress=event -> push!(events, event))
    @test length(solutions) == 2
    @test all(length(values) == 14 for values in solutions)
    @test imag(solutions[1][13]) < imag(solutions[2][13])
    @test all(values[1] == -inv(branch.delta) for values in solutions)
    @test all(values[8] == -root_of_unity(Cuntz.Q, 56)^49/sqrt(Cuntz.Q(14)) for values in solutions)
    @test all(branch.a[x+1]*values[mod(-x, 14)+1] == conj(values[x+1])
        for values in solutions for x in 0:13)
    @test branch_signature(branch) == unchanged
    @test any(event.phase == "CYCLIC_Z14_BRANCH_COMPLETION" &&
        event.state == "RETURNED" && event.completed == event.total == 2 for event in events)
    @test any(event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
        event.state == "RETURNED" && event.completed == event.total == 239 for event in events)
    @test all(event.scientific_authority === false && event.resume_authority === false for event in events)
    @test complete_z14_branch(branch; progress=_ -> error("observer unavailable")) == solutions
    @test_throws ErrorException complete_z14_branch(first(enumerate_cyclic_near_group_branches(3)))
    changed_a = copy(branch.a); changed_a[2] += Cuntz.Q(1)
    changed = CyclicNearGroupBranch(branch.order, branch.multiplicity,
        branch.pairing_parameter, branch.quadratic_exponent, branch.cubic_root_index,
        branch.delta, copy(branch.pairing), changed_a, branch.c)
    @test_throws ErrorException complete_z14_branch(changed)

    invariants = (order=14, multiplicity=14, delta=branch.delta,
        pairing=branch.pairing, a=branch.a, c=branch.c, b=first(solutions))
    supplied_events = Any[]
    supplied = z14_source_field_coordinates(invariants;
        progress=e -> push!(supplied_events,e))
    @test supplied !== nothing && degree(supplied.polynomial)==2 && degree(supplied.field)==24
    @test Set(invariants.b) <= Set(keys(supplied.coordinates))
    @test Set(conj.(invariants.b)) <= Set(keys(supplied.coordinates))
    @test any(e.phase == "CYCLIC_Z14_SUPPLIED_COORDINATE_MATCH" &&
        e.state == "RETURNED" && e.completed == e.total == 437 for e in supplied_events)
    wrong_b = copy(invariants.b); wrong_b[1] += Cuntz.Q(1)
    @test z14_source_field_coordinates(merge(invariants,(b=wrong_b,))) === nothing
    wrong_half = copy(invariants.b); wrong_half[8] = Cuntz.Q(0)
    @test z14_source_field_coordinates(merge(invariants,(b=wrong_half,))) === nothing
    @test z14_source_field_coordinates(Cuntz.z3_plus_3_invariants()) === nothing

    # Complete norm-row reconstruction must distinguish a valid reduction,
    # an unresolved zero denominator, and an inconsistent third constraint.
    K, _ = cyclotomic_field(56)
    norms = matrix(K, [[1, 0, 0, 0, 0, -1], [0, 1, 0, 0, 0, -1], [0, 0, 1, 0, 0, -1]])
    f, coordinates = Target._z14_norm_parameterization(norms, 2)
    @test f == gen(parent(f))^2-1
    @test coordinates == [gen(parent(f)), gen(parent(f))]
    changed_norms = deepcopy(norms); changed_norms[3, 6] = 2
    @test_throws ErrorException Target._z14_norm_parameterization(changed_norms, 2)
    @test Target._z14_norm_parameterization(matrix(K, [[0,0,0,0,0,1]]), 2) === nothing
    zero_denominator = hcat(identity_matrix(K, 3), zero_matrix(K, 3, 3))
    @test_throws ErrorException Target._z14_norm_parameterization(zero_denominator, 2)
    @test_throws ErrorException Target._z14_norm_parameterization(zero_matrix(K, 3, 6), 2)
    three = matrix(K, [
        [1,0,0,0,0,0,0,0,0,-1], [0,1,0,0,0,0,0,0,0,-1],
        [0,0,1,0,0,0,0,0,0,-1], [0,0,0,1,0,0,0,0,0,-1],
        [0,0,0,0,0,1,0,0,0,-1]])
    f3, coordinates3 = Target._z14_norm_parameterization(three, 3)
    @test f3 == gen(parent(f3))^2-1
    @test coordinates3 == fill(gen(parent(f3)), 3)
end

@testset "complete necessary screening of all Z14 branch orbits" begin
    branches = enumerate_cyclic_near_group_branches(14)
    orbits = cyclic_branch_automorphism_orbits(branches)
    surviving = String[]
    excluded_signs = 0
    for orbit in orbits
        branch = first(orbit)
        before = branch_signature(branch)
        events = Any[]
        rows = screen_z14_branch(branch; progress=e -> push!(events,e))
        @test [r.sign for r in rows] == [0,1]
        @test rows[1].outcome == :EXCLUDED_NORM_ROW_SPACE
        q = branch.quadratic_exponent
        @test rows[2].outcome == (q in (27,25) ? :UNRESOLVED : :EXCLUDED_NORM_ROW_SPACE)
        @test branch_signature(branch) == before
        @test last(events).state == "RETURNED" && last(events).completed == last(events).total == 2
        @test all(e.scientific_authority === false for e in events)
        excluded_signs += count(r -> r.outcome != :UNRESOLVED,rows)
        any(r -> r.outcome == :UNRESOLVED,rows) && push!(surviving,branch_key(branch))
        println("Z14_SCREEN ",branch_key(branch)," ",rows); flush(stdout)
        completion_events = Any[]
        solutions = complete_z14_branch(branch; progress=e -> begin
            push!(completion_events, e)
            if e.phase == "CYCLIC_Z14_BRANCH_COMPLETION"
                println("Z14_COMPLETION ",branch_key(branch)," ",e.state," ",e.coordinate)
                flush(stdout)
            end
        end)
        @test length(solutions) == (q in (27,25) ? 2 : 0)
        @test all(length(values)==14 && values[1]==-inv(branch.delta) for values in solutions)
        @test all(branch.a[x+1]*values[mod(-x,14)+1]==conj(values[x+1])
            for values in solutions for x in 0:13)
        if branch_key(branch) == "z14-plus-14-p1-q27-c2"
            for values in solutions
                invariants = (order=14, multiplicity=14, delta=branch.delta,
                    pairing=branch.pairing, a=branch.a, c=branch.c, b=values)
                supplied = z14_source_field_coordinates(invariants)
                @test supplied !== nothing && degree(supplied.field)==48
                @test degree(supplied.polynomial)==2
            end
        end
        @test branch_signature(branch) == before
        @test last(completion_events).state == "RETURNED" &&
            last(completion_events).completed == last(completion_events).total == 2
        println("Z14_COMPLETE ",branch_key(branch)," source_vectors=",length(solutions)); flush(stdout)
    end
    @test excluded_signs == 18
    @test length(surviving) == 6 # Necessary screen alone grants no source solution.
    @test screen_z14_branch(first(branches); progress=_ -> error("observer unavailable")) ==
        screen_z14_branch(first(branches))
    @test_throws ErrorException screen_z14_branch(first(enumerate_cyclic_near_group_branches(3)))
    b = first(branches)
    @test_throws ErrorException screen_z14_branch(CyclicNearGroupBranch(
        14,14,b.pairing_parameter,b.quadratic_exponent,b.cubic_root_index,
        b.delta,b.pairing,b.a,b.c+1))
end

println(
    "cyclic_near_group_invariant_target_test: PASS " *
    "branches=3/6/12/36 residuals=5/19/41/239")
