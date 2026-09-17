#!/usr/bin/env julia

using JSON
using Nemo
using Test

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantArtifact

const Cuntz = CyclicNearGroupCuntzCategory
const Artifact = CyclicNearGroupInvariantArtifact

@testset "explicit relative coefficient coordinates remain untrusted" begin
    CF = Artifact.CoefficientFields
    K,z = Artifact.cyclotomic_field(4)
    P,t = Artifact.polynomial_ring(K,"t")
    zq = Artifact.root_of_unity(Cuntz.Q,4)
    for (f, roots) in ((t^2-2, [sqrt(Cuntz.Q(2)), -sqrt(Cuntz.Q(2))]),
            (t^2-1, [Cuntz.Q(1), Cuntz.Q(-1)]))
        for root in roots
            coordinates = Dict(root=>t, root+zq=>t+z, zq=>P(z))
            events = Any[]
            observe = (phase,kind,id,ordinal,count,state;message=nothing) ->
                push!(events,(;phase,kind,id,ordinal,count,state,message))
            home = CF.relative_coefficient_home(K,zq,f,root,coordinates;progress=observe)
            old = CF.relative_coefficient_home(collect(keys(coordinates)))
            @test all(CF.embedded_value(home.field,home.embedding_root,home.val2field[q]) == q &&
                CF.embedded_value(old.field,old.embedding_root,old.val2field[q]) == q
                for q in keys(coordinates) if q != 1 && q != -1)
            @test all(CF.embedded_value(home.field,home.embedding_root,home.val2field[q]) == q
                for q in keys(coordinates))
            @test any(e.phase == "COEFFICIENT_HOME_FIELD_FACTORIZATION" &&
                e.state == "RETURNED" for e in events)
            @test count(e -> e.phase == "COEFFICIENT_HOME_EXPLICIT_COORDINATE_REPLAY" && e.state == "RETURNED",
                events) == length(coordinates)
            broken = CF.relative_coefficient_home(K,zq,f,root,coordinates;
                progress=(args...;kwargs...) -> error("observer unavailable"))
            @test broken.descriptor == home.descriptor
            @test all(CF.embedded_value(broken.field,broken.embedding_root,broken.val2field[q]) == q
                for q in keys(coordinates))
            transient = CF.relative_coefficient_home(K,zq,f,root,coordinates;
                descriptor=false, progress=(args...;kwargs...) -> error("observer unavailable"))
            @test transient.descriptor === nothing
            @test all(CF.embedded_value(transient.field,transient.embedding_root,transient.val2field[q]) == q
                for q in keys(coordinates))
            for (q, coordinate) in transient.val2field
                @test CF.embedded_value_equals(transient.field,transient.embedding_root,coordinate,q)
                @test !CF.embedded_value_equals(transient.field,transient.embedding_root,coordinate,q+1)
                q != conj(q) && @test !CF.embedded_value_equals(
                    transient.field,transient.embedding_root,coordinate,conj(q))
            end
            wrong = copy(coordinates); wrong[root] += 1
            @test_throws ErrorException CF.relative_coefficient_home(K,zq,f,root,wrong)
            @test_throws ErrorException CF.relative_coefficient_home(K,zq,f,root,wrong;descriptor=false)
        end
    end
    @test_throws ErrorException CF.relative_coefficient_home(K,zq+1,t^2-2,
        sqrt(Cuntz.Q(2)),Dict(sqrt(Cuntz.Q(2))=>t))
    @test_throws ErrorException CF.relative_coefficient_home(K,zq,t^2-2,Cuntz.Q(3),Dict(Cuntz.Q(3)=>t))
    @test_throws ErrorException CF.relative_coefficient_home(K,zq,zero(P),Cuntz.Q(0),Dict(Cuntz.Q(0)=>t))
    rational_ring,u = Artifact.polynomial_ring(Artifact.Nemo.QQ,"u")
    for p in (u^3-u-1, (u^2+1)^2*(u-2), u^4+1, 2*u^2-1, zero(rational_ring))
        expected = Artifact.Nemo.roots(Cuntz.Q,p)
        actual = CF._unordered_exact_roots(p)
        @test sort(actual;lt=Artifact.Nemo.is_less_root_order) == expected
    end
end

function n1_invariants()
    delta = (Cuntz.Q(1) + sqrt(Cuntz.Q(5))) / Cuntz.Q(2)
    (
        order = 1,
        multiplicity = 1,
        delta = delta,
        pairing = reshape(Cuntz.Exact[Cuntz.Q(1)], 1, 1),
        a = Cuntz.Exact[Cuntz.Q(1)],
        b = Cuntz.Exact[-inv(delta)],
        c = Cuntz.Q(1),
        source_branch = "Z1+1-exact-artifact-control",
    )
end

function v4_invariants()
    Q = Cuntz.Q
    i, r = sqrt(Q(-1)), sqrt(Q(2))
    coordinates = vec(collect(Iterators.product(0:1, 0:1)))
    (order=4, multiplicity=4, group_orders=(2, 2), delta=2+2r,
     pairing=[Q(-1)^sum(x .* y) for x in coordinates, y in coordinates],
     a=[i^(-x[1]^2-x[2]^2+2x[2]) for x in coordinates],
     b=[-inv(2+2r), (-1-i)/(2r), (-1+i)/(2r), Q(1)/2], c=Q(1),
     source_branch="V4-complete-exact-control")
end

@testset "finite abelian group law and complete source equations" begin
    for orders in ((), (2,), (3,), (2, 2), (2, 4), (4, 4))
        n = prod(orders; init=1)
        group = Cuntz._group(n, orders)
        add(x, y) = Cuntz._group_add(group, x, y)
        @test all(add(x, 0) == x == add(0, x) for x in 0:n-1)
        @test all(add(x, Cuntz._group_neg(group, x)) == 0 for x in 0:n-1)
        @test all(add(x, y) == add(y, x) for x in 0:n-1, y in 0:n-1)
        @test all(add(add(x, y), z) == add(x, add(y, z)) for x in 0:n-1, y in 0:n-1, z in 0:n-1)
        reached = Set([0])
        while true
            next = union(reached, Set(add(g, s) for g in reached for s in Cuntz._group_generators(group)))
            next == reached && break
            reached = next
        end
        @test reached == Set(0:n-1)
        if length(orders) <= 1
            @test all(add(x, y) == mod(x+y, n) for x in 0:n-1, y in 0:n-1)
        end
    end
    for orders in ((2,), (true, 4), (0, 2), (-2, -2), (1, 4), "2x2")
        @test_throws ErrorException Cuntz._group(4, orders)
    end
    invs = v4_invariants()
    @test Cuntz.validate_cyclic_near_group_invariants(invs) === nothing
    for (n, orders) in ((4, [4]), (6, [2, 3]), (8, [4, 2]), (4, [true, 4]), (1, []))
        @test_throws Artifact.InvariantArtifactRejected Artifact._canonical_group_orders(orders, n)
    end
    @test Artifact._canonical_group_orders([2, 4], 8) == (2, 4)
    @test_throws ErrorException Cuntz.validate_cyclic_near_group_invariants(
        merge(invs, (group_orders=(4,),)))
    # XOR is an independent indexing control for every V4 residual, including
    # nonzero residuals. Comparing zero solutions alone would hide a bad index.
    for b in (invs.b, invs.b .+ Cuntz.Q(1), zero.(invs.b))
        actual = Cuntz.cyclic_near_group_b_equation_residuals(merge(invs, (b=b,)))
        Q, d, a, chi, c = Cuntz.Q, invs.delta, invs.a, invs.pairing, invs.c
        expected = [b[1]+inv(d)]
        for x in 0:3
            append!(expected, [sum(conj(chi[x+1,y+1])*b[y+1] for y in 0:3)-2c*conj(b[x+1]),
                a[x+1]*b[x+1]-conj(b[x+1]),
                sum(b[xor(t,x)+1]*conj(b[t+1]) for t in 0:3)-Q(x==0)+inv(d)])
            append!(expected, [sum(b[xor(t,x)+1]*b[xor(t,y)+1]*conj(b[t+1]) for t in 0:3) -
                conj(chi[x+1,y+1])*b[x+1]*b[y+1]+c/(2d) for y in 0:3])
        end
        @test length(actual) == length(expected) == 29
        @test [row.residual for row in actual] == expected
    end
end

@testset "rho adjoint and generator covariance full literal controls" begin
    # Orthogonality alone does not prove the range relation. The proper
    # isometry family s_1*s_i satisfies every Gram predicate but has range
    # s_1*s_1^*, not 1; retain the independent full range-sum rejection.
    generators = [Cuntz._generator(i) for i in 1:2]
    proper = [Cuntz._multiply(generators[1], x) for x in generators]
    for i in 1:2, j in 1:2
        @test Cuntz._scalar_value(Cuntz._multiply(Cuntz._star(proper[i]), proper[j]), 2) ==
            Cuntz.Q(i == j ? 1 : 0)
    end
    counted = Any[]
    advance = (c; observe_only=false, kwargs...) -> observe_only || push!(counted, c)
    err = try
        Cuntz._check_rho_orthogonality_and_range(proper, 2, 0, advance, nothing, nothing)
        nothing
    catch error
        error
    end
    @test err isa ErrorException && occursin("range sum", sprint(showerror, err))
    @test counted == [("RHO_ORTHOGONALITY", 1, 1),
        ("RHO_ORTHOGONALITY", 1, 2), ("RHO_ORTHOGONALITY", 2, 2)]
    @test_throws ErrorException Cuntz._check_rho_orthogonality_and_range(
        generators[1:1], 2, 0, (c; kwargs...) -> nothing, nothing, nothing)
    for invs in (n1_invariants(), Cuntz.z3_plus_3_invariants(),
            Cuntz.z3_plus_3_invariants(conjugate_system=true), v4_invariants())
        @test Cuntz.validate_cyclic_near_group_invariants(invs) === nothing
        n, group = invs.order, Cuntz._group(invs)
        generators = Cuntz._group_generators(group)
        home = Artifact._source_field_parameters(invs, nothing).home
        image = Artifact._relative_coefficient_image(invs, nothing; base_home=home)
        for arithmetic in (nothing, image)
            counted, observations = Any[], Any[]
            advance = (coordinate; observe_only=false, kwargs...) ->
                push!(observe_only ? observations : counted, coordinate)
            context = Cuntz._build_context(invs, advance, nothing;
                coefficient_image=arithmetic)
            coordinates(label) = Set(c for c in counted if first(c) == label)
            @test coordinates("U_PRODUCT") == Set(("U_PRODUCT", g, h) for g in 0:n-1, h in 0:n-1)
            for label in ("U_LEFT_UNITARITY", "U_RIGHT_UNITARITY")
                @test coordinates(label) == Set((label, g) for g in 0:n-1)
            end
            @test coordinates("RHO_ORTHOGONALITY") ==
                Set(("RHO_ORTHOGONALITY", i, j) for i in 1:2n for j in i:2n)
            @test ("RHO_ORTHOGONALITY_DERIVED_BY_ADJOINT",
                "direct_relations", n*(2n+1), "covered_relations", 4n^2) in observations
            # Independent literal evaluation includes the entire lower triangle
            # in the original QQBar algebra, for both constructor arithmetics.
            images = context.rho_images
            @test all(Cuntz._star(Cuntz._star(x)).terms == x.terms for x in images)
            for i in 1:2n, j in 1:2n
                value = Cuntz._multiply(Cuntz._star(images[i]), images[j])
                @test Cuntz._scalar_value(value, 2n) == Cuntz.Q(i == j ? 1 : 0)
                reverse = Cuntz._multiply(Cuntz._star(images[j]), images[i])
                @test Cuntz._scalar_value(Cuntz._star(value), 2n) ==
                    Cuntz._scalar_value(reverse, 2n)
            end
            # Keep off-diagonal and final-diagonal failures; the reduction
            # cannot assume that the supplied images are already isometries.
            # The zero operator tests the last norm without introducing a
            # coefficient outside the already checked constructor image.
            for replacement in (images[1], Cuntz._scale(Cuntz.Q(0), images[end]))
                wrong = copy(images); wrong[end] = replacement
                @test_throws ErrorException Cuntz._check_rho_orthogonality_and_range(
                    wrong, 2n, n, (c; kwargs...) -> nothing, nothing, arithmetic)
            end
            @test coordinates("RHO_RANGE_SUM") == Set([("RHO_RANGE_SUM",)])
            for label in ("ALPHA_RHO_COVARIANCE", "RHO_ALPHA_COVARIANCE")
                @test coordinates(label) == Set((label, g, i) for g in generators for i in 1:2n)
            end
            @test length(counted) == 3n^2 + 3n + 1 + 4n*length(generators)
            @test ("RHO_COVARIANCE_DERIVED_BY_GROUP_LAW",
                "group_generators", Tuple(generators),
                "direct_relations", 4n*length(generators),
                "covered_relations", 4n^2) in observations
            # The default evaluator still checks the entire literal family;
            # selected-element mode on an arbitrary context proves no closure.
            empty!(counted)
            literal = @timed Cuntz._check_rho_covariance(context, advance;
                coefficient_image=arithmetic)
            @test length(counted) == 4n^2
            for label in ("ALPHA_RHO_COVARIANCE", "RHO_ALPHA_COVARIANCE")
                @test coordinates(label) == Set((label, g, i) for g in 0:n-1, i in 1:2n)
            end
            empty!(counted)
            derived = @timed Cuntz._check_rho_covariance(context, advance;
                coefficient_image=arithmetic, group_elements=generators)
            @test literal.value === derived.value === nothing
            @test length(counted) == 4n*length(generators)
            println("COVARIANCE_WHOLE_FAMILY order=", n, " factors=", generators,
                " arithmetic=", arithmetic === nothing ? "QQBar" : "checked_field",
                " literal_relations=", 4n^2, " direct_relations=", 4n*length(generators),
                " literal_seconds=", literal.time, " generator_seconds=", derived.time)
            for selection in ([0, 0], [-1], [n], [true], [1.0])
                @test_throws ErrorException Cuntz._check_rho_covariance(context, advance;
                    coefficient_image=arithmetic, group_elements=selection)
            end
            if n > 1
                @test_throws ErrorException Cuntz._check_rho_covariance(context, advance;
                    coefficient_image=arithmetic, group_elements=Int[])
                # Change a nongenerator U only. A generator-only evaluator may
                # miss this; both the full evaluator and retained product law
                # must refuse. These are premise tests, not a trusted-input flag.
                wrong_u = copy(context.unitaries)
                wrong_u[n] = wrong_u[1]
                @test n-1 ∉ generators
                @test_throws ErrorException Cuntz._check_rho_covariance(
                    merge(context, (unitaries=wrong_u,)), advance; coefficient_image=arithmetic)
                g = first(generators)
                h = Cuntz._group_sub(group, n-1, g)
                @test_throws ErrorException Cuntz._assert_equal(
                    Cuntz._multiply(wrong_u[g+1], wrong_u[h+1]), wrong_u[n], 2n,
                    "U representation product failed")
            end
            # Check the action law, including adjoints, for all small g/h and
            # every Cuntz generator, not just values on a zero solution.
            words = vcat(context.s_generators, context.t_generators)
            append!(words, Cuntz._star.(words))
            @test all(Cuntz._alpha_terms(context, Cuntz._group_add(group, g, h), word) ==
                Cuntz._alpha_terms(context, g,
                    Cuntz._CuntzElement(Cuntz._alpha_terms(context, h, word)))
                for g in 0:n-1, h in 0:n-1, word in words)
        end
        if n > 1
            pairing = copy(invs.pairing); pairing[n, n] *= -1
            bad = merge(invs, (pairing=pairing,))
            events = Any[]
            @test_throws ErrorException Cuntz.construct_cyclic_near_group_category(bad;
                progress=e -> push!(events, e))
            @test !any(e.phase == "CUNTZ_ENDOMORPHISM_REPLAY" for e in events)
            empty!(events)
            err = try
                Cuntz._build_context(bad, (c; kwargs...) -> push!(events, c), nothing)
                nothing
            catch error
                error
            end
            @test err isa ErrorException && occursin("U representation product failed", sprint(showerror, err))
            @test !any(first(c) == "ACTIVE_RHO_IMAGE_CONSTRUCTION" for c in events)
        end
    end
end

@testset "complete rho phase products and coordinate collisions" begin
    Q = Cuntz.Q
    # The final input is an arithmetic control, not a valid category source.
    controls = [n1_invariants(), Cuntz.z3_plus_3_invariants(),
        Cuntz.z3_plus_3_invariants(conjugate_system=true), v4_invariants(),
        merge(n1_invariants(), (c=(Q(3)+4sqrt(Q(-1)))/5,))]
    for invs in controls
        n, group = invs.order, Cuntz._group(invs)
        s = [Cuntz._generator(i) for i in 1:n]
        t = [Cuntz._generator(n+i) for i in 1:n]
        adjoints = [Cuntz._star(Cuntz._unitary(invs,s,t,g)) for g in 0:n-1]
        # Literal old product order, all three term families and all z/w/x/h.
        # Keep the test independent of the local product-reuse implementation.
        expected = [Cuntz._sum_elements(vcat(
            [Cuntz._rank_one((h+1,), (n+x+1,),
                conj(invs.pairing[x+1,h+1])*invs.c*inv(sqrt(Q(n))*sqrt(invs.delta))*
                    invs.pairing[z+1,x+1]) for h in 0:n-1 for x in 0:n-1],
            [Cuntz._rank_one((n+x+1,h+1), (h+1,),
                invs.pairing[x+1,h+1]*
                    (conj(invs.a[z+1]*invs.c)/sqrt(Q(n))*invs.pairing[z+1,x+1]))
                for x in 0:n-1 for h in 0:n-1],
            [Cuntz._rank_one((n+w+1,n+x+1), (n+Cuntz._group_add(group,w,x)+1,),
                invs.a[x+1]*invs.b[Cuntz._group_sub(group,z,x)+1]*
                    invs.pairing[z+1,Cuntz._group_add(group,w,x)+1])
                for w in 0:n-1 for x in 0:n-1])) for z in 0:n-1]
        plain = Cuntz._rho_generator_images(invs,s,t,adjoints)
        @test [e.terms for e in plain[n+1:end]] == [e.terms for e in expected]
        values = unique(vcat(invs.a, invs.b, vec(invs.pairing),
            [invs.c,invs.delta,sqrt(invs.delta),sqrt(Q(n))]))
        coordinates = Dict(v=>v for v in values)
        events = Any[]
        image = Cuntz._rho_coefficient_image(invs,coordinates,==;
            progress=e->push!(events,e))
        mapped = Cuntz._rho_generator_images(invs,s,t,adjoints;coefficient_image=image)
        @test [e.terms for e in mapped] == [e.terms for e in plain]
        @test all(image.path_lookup(v)==v && image.path_lookup(conj(v))==conj(v)
            for e in mapped for v in Base.values(e.terms))
        done = filter(e->e.phase=="CUNTZ_COEFFICIENT_PROPAGATION" &&
            e.state=="RETURNED",events)
        @test [e.completed for e in done] == collect(1:2n)
        @test all(e.total==2n for e in done)
        inert = Cuntz._rho_coefficient_image(invs,coordinates,==;
            progress=e->error("unavailable rho observer"))
        @test [e.terms for e in Cuntz._rho_generator_images(invs,s,t,adjoints;
            coefficient_image=inert)] == [e.terms for e in plain]
        if n > 1
            for component in (:image, :conjugate_source, :conjugate_image)
                fresh = Cuntz._rho_coefficient_image(invs,coordinates,==)
                phases = copy(fresh.conjugate_a_c)
                old = phases[2]
                parts = [getproperty(old,name) + (name==component ? Q(1) : Q(0))
                    for name in (:source,:image,:conjugate_source,:conjugate_image)]
                phases[2] = Cuntz._PairedCoefficient(parts...)
                wrong = merge(fresh,(conjugate_a_c=phases,))
                @test_throws r"acquired inconsistent.*coordinates" Cuntz._rho_generator_images(
                    invs,s,t,adjoints;coefficient_image=wrong)
            end
        end
    end
end

@testset "source constants use identities only when exact" begin
    Q = Cuntz.Q
    phi = (Q(1)+sqrt(Q(5)))/2
    for delta in (phi,Q(2)), sqrt_order in (Q(1),Q(2))
        residuals = Any[]
        events = Any[]
        Cuntz.visit_cyclic_near_group_b_residuals(
            row -> push!(residuals,row.residual), 1,delta,reshape([Q(1)],1,1),
            [Q(1)],[Q(2)],Q(1),sqrt_order,reshape([Q(1)],1,1),[Q(2)];
            progress=e -> push!(events,e))
        @test residuals == [2+inv(delta), 2-2sqrt_order, Q(0),
            3+inv(delta), 4+inv(delta*sqrt_order)]
        @test last(events).state == "RETURNED" && last(events).completed == 5
    end
end

function rebind!(document)
    document["artifact_id"] = Artifact._artifact_id(document["body"])
    document
end

function rebind_target!(document)
    document["artifact_id"] =
        Artifact._target_artifact_id(document["body"])
    document
end

function duplicate_top_schema(raw, schema=Artifact.SCHEMA)
    marker = "\"schema\":\"$schema\""
    replacement = marker * "," * marker
    replace(String(raw), marker => replacement; count=1)
end

@testset "faithful source-field residual arithmetic" begin
    residual_count = 0
    for (invariants, pairing_parameter) in ((n1_invariants(), 0),
            (Cuntz.z3_plus_3_invariants(), 1),
            (Cuntz.z3_plus_3_invariants(conjugate_system=true), 2))
        variants = [copy(invariants.b), zero.(invariants.b)]
        if invariants.order == 3
            for index in 1:3
                changed = copy(invariants.b)
                changed[index] += Cuntz.Q(1)
                push!(variants, changed)
            end
        end
        for (ordinal, b) in enumerate(variants)
            selected = merge(invariants, (b=b,))
            expected = Cuntz.cyclic_near_group_b_equation_residuals(selected)
            parameters = Artifact._source_field_parameters(selected, nothing)
            embed = value -> Artifact.CoefficientFields.embedded_value(
                parameters.home.field, parameters.home.embedding_root, value)
            # Actual conjugates are inputs, not inferred from the equation
            # being tested. Mutating b must still expose that equation's failure.
            @test embed.(parameters.conjugate_b) == conj.(b)
            actual = Any[]
            Cuntz.visit_cyclic_near_group_b_residuals(
                    selected.order, parameters.delta, parameters.pairing,
                    parameters.a, parameters.b, parameters.c, parameters.sqrt_order,
                    parameters.conjugate_pairing, parameters.conjugate_b) do row
                push!(actual, merge(row, (residual=embed(row.residual),)))
            end
            @test actual == expected
            @test length(actual) == selected.order^2 + 3 * selected.order + 1
            residual_count += length(actual)
            document = Artifact.encode_exact_invariant_artifact(selected;
                pairing_parameter=pairing_parameter, ansatz_key="source-field-control",
                producer_kind="deterministic_constructor",
                producer_ruleset="source-field-arithmetic-control")
            events = Any[]
            if ordinal == 1
                result = validate_exact_invariant_artifact(document;
                    coefficient_arithmetic=:relative_field,
                    progress=e -> push!(events, e))
                @test result.invariants == selected
                @test all(iszero(row.residual) for row in actual)
                supplied_events = Any[]
                supplied = validate_exact_invariant_artifact(document;
                    coefficient_arithmetic=:relative_field,
                    proposed_coefficient_home=parameters.home,
                    progress=e -> push!(supplied_events,e))
                @test supplied.invariants == selected
                replay = only(filter(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                    e.state == "RETURNED",supplied_events))
                @test replay.completed == replay.total == selected.order^2 + 3 * selected.order + 1
                @test validate_exact_invariant_artifact(document;
                    coefficient_arithmetic=:relative_field,proposed_coefficient_home=parameters.home,
                    progress=_ -> error("observer failed")).invariants == selected
                @test_throws ErrorException validate_exact_invariant_artifact(
                    document;proposed_coefficient_home=parameters.home)
            else
                @test any(!iszero(row.residual) for row in actual)
                @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
                    document; coefficient_arithmetic=:relative_field,
                    progress=e -> push!(events, e))
                @test any(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                    e.state == "FAILED", events)
                @test !any(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                    e.state == "RETURNED", events)
                # Correct field coordinates for a false source do not prove its equations.
                @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
                    document;coefficient_arithmetic=:relative_field,
                    proposed_coefficient_home=parameters.home)
            end
        end
    end
    @test residual_count == 200

    parameters = Artifact._source_field_parameters(n1_invariants(), nothing)
    home = parameters.home
    value = only(n1_invariants().b)
    changed = copy(home.val2field)
    changed[value] += 1
    document = Artifact.encode_exact_invariant_artifact(n1_invariants();
        pairing_parameter=0,ansatz_key="supplied-home-control",
        producer_kind="deterministic_constructor",producer_ruleset="untrusted-field-control")
    other_root = only(filter(!=(home.embedding_root),
        Artifact.Nemo.roots(Cuntz.Q,Artifact.Nemo.defining_polynomial(home.field))))
    for proposal in (Artifact.CoefficientFields.CoefficientHome(
                home.route,home.field,home.embedding_root,changed,nothing),
            Artifact.CoefficientFields.CoefficientHome(
                home.route,home.field,home.embedding_root+1,home.val2field,nothing),
            Artifact.CoefficientFields.CoefficientHome(
                home.route,home.field,other_root,home.val2field,nothing))
        @test_throws ErrorException validate_exact_invariant_artifact(document;
            coefficient_arithmetic=:relative_field,proposed_coefficient_home=proposal)
    end
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=home.field, embedding_root=home.embedding_root, val2field=changed),
        [value], nothing)
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=home.field, embedding_root=home.embedding_root + 1,
            val2field=home.val2field), [value], nothing)
    # A root of a reducible defining polynomial need not give an injective
    # map. Matching only its rational input coordinates would miss this.
    polynomial_ring, t = Artifact.Nemo.polynomial_ring(Artifact.Nemo.QQ, "t")
    foreign, _ = Artifact.Nemo.number_field(t^2 - 2, "foreign"; cached=false)
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=home.field, embedding_root=home.embedding_root,
            val2field=Dict(Cuntz.Q(1) => foreign(1))), [Cuntz.Q(1)], nothing)
    quotient, _ = Artifact.Nemo.number_field((t^2 - 5) * (t - 1), "bad"; check=false)
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=quotient, embedding_root=sqrt(Cuntz.Q(5)), val2field=Dict()),
        [Cuntz.Q(1)], nothing)
end

@testset "exact phase inverses and finite progress" begin
    # Arithmetic diagnostics, not claims that these arbitrary c solve n=1.
    # Include a unit-modulus algebraic number that is not a root of unity.
    N, Q = Artifact.Nemo, Cuntz.Q
    phases = [Q(1), N.root_of_unity(Q, 28),
        N.root_of_unity(Q, 3), (Q(3)+4sqrt(Q(-1)))/5]
    for phase in phases
        invs = merge(n1_invariants(), (c=phase,))
        values = unique(vcat(vec(invs.pairing),invs.a,invs.b,
            [invs.c,invs.delta,sqrt(invs.delta),Q(1)]))
        coordinates = Dict(value=>value for value in values)
        events = Any[]
        checked = Any[]
        image_equals = (value, expected) -> begin
            push!(checked, (value, expected))
            value == expected
        end
        image = Cuntz._rho_coefficient_image(invs,coordinates,image_equals;
            progress=e -> push!(events,e))
        @test image.invariants.c.image == phase
        @test image.invariants.c.conjugate_image == conj(phase) == inv(phase)
        expected = length(unique(vcat(invs.a,vec(invs.pairing),[invs.c])))
        done = only(filter(e -> e.phase == "CUNTZ_PHASE_CONJUGATE_COORDINATES" &&
            e.state == "RETURNED",events))
        @test done.completed == done.total == expected
        replay = only(filter(e -> e.phase == "CUNTZ_SOURCE_COEFFICIENT_REPLAY" &&
            e.state == "RETURNED", events))
        @test length(checked) == replay.completed == replay.total
        @test all(pair -> pair[1] == pair[2], checked)
        image.register_derived(Cuntz._PairedCoefficient(Q(1),Q(2),Q(1),Q(2)))
        @test_throws ErrorException image.finish(1)
        @test last(events).phase == "CUNTZ_DERIVED_COEFFICIENT_REPLAY" &&
            last(events).state == "FAILED"
        inert = Cuntz._rho_coefficient_image(invs,coordinates,==;
            progress=_ -> error("broken phase observer"))
        @test inert.invariants.c.conjugate_image == image.invariants.c.conjugate_image
    end
    invs = merge(n1_invariants(), (c=phases[3],))
    coordinates = Dict(value=>value for value in vcat(vec(invs.pairing),
        invs.a,invs.b,[invs.c,invs.delta,sqrt(invs.delta),Q(1)]))
    coordinates[invs.c] = Q(2)
    events = Any[]
    @test_throws ErrorException Cuntz._rho_coefficient_image(
        invs,coordinates,==;progress=e -> push!(events,e))
    @test last(events).phase == "CUNTZ_PHASE_CONJUGATE_COORDINATES" &&
        last(events).state == "FAILED"
end

@testset "complete cyclic rho-unitary reduction" begin
    for orientation in (false, true)
        inv = Cuntz.z3_plus_3_invariants(conjugate_system=orientation)
        CF = Artifact.CoefficientFields
        sources = unique(vcat(vec(inv.pairing), inv.a, inv.b,
            [inv.c, inv.delta, sqrt(Cuntz.Q(inv.order))]))
        home = CF.relative_coefficient_home(sources)
        image = Artifact._relative_coefficient_image(inv, nothing; base_home=home)
        context = Cuntz._build_context(inv, (_coordinate; kwargs...) -> nothing, nothing;
            coefficient_image=image)
        # Complete largest block, not selected rows: check the premises by
        # explicit Cuntz multiplication, then compare every coefficient and
        # every generic reconstruction with the finite-dimensional derivation.
        n = inv.order
        words = vcat(context.s_generators, [Cuntz._multiply(a, b)
            for a in context.t_generators for b in context.t_generators])
        left_paths = [(0, index, 1, word) for (index, word) in enumerate(words)]
        right = vcat(context.rho_s_prefixes, [Cuntz._multiply(a, b)
            for a in context.rho_images[n+1:end] for b in context.t_generators])
        adjoints = Cuntz._star.(right)
        @test length(words) == length(right) == n + n^2
        for i in eachindex(right), j in eachindex(right)
            @test Cuntz._scalar_value(Cuntz._multiply(adjoints[i], right[j]),
                context.alphabet_size) == Cuntz.Q(i == j ? 1 : 0)
        end
        span = Cuntz._pure_word_span(left_paths, right)
        complete_block(span) = [Cuntz._path_coordinates(context, right, adjoints, word,
            _ -> nothing, ("complete-block", index); orthonormal_word_span=span)
            for (index, word) in enumerate(words)]
        @test complete_block(nothing) == complete_block(span)
        reference_block = @timed complete_block(nothing)
        derived_block = @timed complete_block(span)
        @test reference_block.value == derived_block.value
        println("F_COMPLETE_WORD_BLOCK orientation=", orientation,
            " dimension=", length(words), " coordinates=", length(words)^2,
            " explicit_seconds=", reference_block.time,
            " derived_seconds=", derived_block.time,
            " explicit_allocated_bytes=", reference_block.bytes,
            " derived_allocated_bytes=", derived_block.bytes)
        field = parent(image.zero)
        embedded(value) = field === home.field ?
            CF.embedded_value(home.field, home.embedding_root, value) :
            sum(sqrt(inv.delta)^power * CF.embedded_value(
            home.field, home.embedding_root, Nemo.coeff(value, power))
            for power in 0:(Nemo.degree(field) - 1); init=Cuntz.Q(0))
        for g in 0:(inv.order - 1)
            alpha_images = vcat(
                [context.s_generators[mod(h + g, inv.order) + 1]
                    for h in 0:(inv.order - 1)],
                [Cuntz._scale(inv.pairing[z + 1, g + 1], context.t_generators[z + 1])
                    for z in 0:(inv.order - 1)])
            action = Cuntz._matrix_unit_action(context.unitaries[g + 1],
                context.alphabet_size; coefficient_image=image.path_lookup)
            for rho in context.rho_images
                mapped_alpha = Cuntz._alpha_terms(context, g, rho;
                    coefficient_image=image.path_lookup, zero_value=image.zero)
                @test Dict(key => embedded(value) for (key, value) in mapped_alpha) ==
                    Cuntz._apply_images(rho, alpha_images).terms
                mapped_conjugate = Cuntz._conjugate_matrix_unit_terms(rho, action;
                    coefficient_image=image.path_lookup, zero_value=image.zero)
                @test Dict(key => embedded(value) for (key, value) in mapped_conjugate) ==
                    Cuntz._multiply(Cuntz._multiply(context.unitaries[g + 1], rho),
                        Cuntz._star(context.unitaries[g + 1])).terms
            end
        end
        wrong_unitaries = copy(context.unitaries)
        wrong_unitaries[2] = wrong_unitaries[1]
        wrong_context = merge(context, (unitaries=wrong_unitaries,))
        for arithmetic in (nothing, image)
            @test_throws ErrorException Cuntz._check_rho_covariance(
                wrong_context, (_coordinate; kwargs...) -> nothing;
                coefficient_image=arithmetic)
        end
        for arithmetic in (nothing, image)
            advance = (_coordinate; kwargs...) -> nothing
            Cuntz._check_rho_covariance(context, advance; coefficient_image=arithmetic)
            measured = @timed Cuntz._check_rho_covariance(
                context, advance; coefficient_image=arithmetic)
            println("COVARIANCE_COMPLETE_Z3 orientation=", orientation,
                " arithmetic=", arithmetic === nothing ? "QQBar" : "checked_field",
                " relations=36 seconds=", measured.time, " allocated_bytes=", measured.bytes)
        end
        # Sharing formulas must not admit coordinates for another source.
        changed = [merge(image, (invariants=merge(image.invariants,
            NamedTuple{(name,)}((2 .* getproperty(image.invariants, name),))),))
            for name in (:a, :b, :pairing)]
        append!(changed, [
            merge(image, (invariants=merge(image.invariants, (c=2*image.invariants.c,)),)),
            merge(image, (inverse_delta=2*image.inverse_delta,)),
            merge(image, (conjugate_a_c=2 .* image.conjugate_a_c,))])
        for wrong in changed
            @test_throws ErrorException Cuntz._rho_generator_images(
                inv, context.s_generators, context.t_generators, Cuntz._star.(context.unitaries);
                coefficient_image=wrong)
        end
        events = Any[]
        reduced = Cuntz._checked_rho_unitary_images(context, image, e -> push!(events, e))
        @test length(reduced) == inv.order
        for g in 0:(inv.order - 1)
            expanded = Cuntz._apply_images(context.unitaries[g + 1], context.rho_images)
            @test Cuntz._assert_equal(expanded, reduced[g + 1], context.alphabet_size,
                "whole rho unitary differs") === true
            for h in 0:(inv.order - 1)
                @test Cuntz._assert_equal(
                    Cuntz._multiply(reduced[g + 1], context.s_generators[h + 1]),
                    context.s_generators[mod(h - g, inv.order) + 1],
                    context.alphabet_size, "rho unitary S action differs") === true
                @test Cuntz._assert_equal(
                    Cuntz._multiply(reduced[g + 1], context.t_generators[h + 1]),
                    Cuntz._scale(inv.a[g + 1] * conj(inv.pairing[g + 1, h + 1]),
                        Cuntz._multiply(context.t_generators[mod(h + g, inv.order) + 1],
                            context.unitaries[g + 1])),
                    context.alphabet_size, "rho unitary T action differs") === true
            end
        end
        returned = only(filter(e -> e.state == "RETURNED", events))
        @test returned.phase == "CUNTZ_RHO_UNITARY_REPLAY"
        @test returned.completed == returned.total == inv.order^2 + 2
        @test any(e -> e.coordinate isa Tuple &&
            first(e.coordinate) == "GROUPED_EXACT_QUOTIENT_REDUCTION_RETURNED", events)
        @test [x.terms for x in Cuntz._checked_rho_unitary_images(
            context, image, _ -> error("failed observer"))] == [x.terms for x in reduced]
        wrong = Cuntz._add(reduced[2], Cuntz._multiply(
            context.s_generators[1], Cuntz._star(context.s_generators[1])))
        @test_throws ErrorException Cuntz._check_rho_unitary_generator(
            context, wrong, image, (_coordinate; kwargs...) -> nothing)
        wrong_a = copy(inv.a)
        wrong_a[end] *= -1
        wrong_context = merge(context, (invariants=merge(inv, (a=wrong_a,)),))
        failed_events = Any[]
        @test_throws ErrorException Cuntz._checked_rho_unitary_images(
            wrong_context, image, e -> push!(failed_events, e))
        @test last(failed_events).state == "FAILED"
        @test last(failed_events).completed >= 2
        @test !any(e -> e.state == "RETURNED", failed_events)
    end
end

@testset "exact cyclic near-group invariant artifact" begin
    n1 = n1_invariants()
    # The image boundary rejects wrong coordinates independently of any
    # downstream context relation, including a bad supplied embedding.
    coordinate_values = unique(vcat(vec(n1.pairing), n1.a, n1.b,
        Cuntz.Exact[n1.c, n1.delta, sqrt(n1.delta), Cuntz.Q(1)]))
    coordinates = Dict(value => value for value in coordinate_values)
    @test Cuntz._rho_coefficient_image(n1, coordinates, ==).zero == Cuntz.Q(0)
    changed_coordinates = copy(coordinates)
    changed_coordinates[n1.b[1]] *= 2
    @test_throws ErrorException Cuntz._rho_coefficient_image(
        n1, changed_coordinates, ==)
    @test_throws ErrorException Cuntz._rho_coefficient_image(
        n1, coordinates, (value, expected) -> value + 1 == expected)
    @test_throws ErrorException iszero(Cuntz._PairedCoefficient(
        Cuntz.Q(0), Cuntz.Q(1), Cuntz.Q(0), Cuntz.Q(1)))
    build_progress = Any[]
    first_artifact = build_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1",
        progress=event -> push!(build_progress, event))
    @test count(
        event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            event.state == "STARTED",
        build_progress) == 1
    @test count(
        event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            event.state == "RETURNED",
        build_progress) == 1
    second = build_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1")
    @test first_artifact == second
    @test Artifact.encode_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1") ==
        first_artifact
    unproved = merge(n1, (b=Cuntz.Exact[Cuntz.Q(0)],))
    untrusted_document = Artifact.encode_exact_invariant_artifact(
        unproved;
        pairing_parameter=0,
        ansatz_key="z1-serialization-is-not-validation",
        producer_kind="untrusted_worker",
        producer_ruleset="artifact-boundary-negative-control@v1")
    @test all(value === false for value in
        values(untrusted_document["body"]["authorities"]))
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
        untrusted_document)
    validated = validate_exact_invariant_artifact(first_artifact)
    @test validated.invariants == n1
    @test startswith(first_artifact["artifact_id"], Artifact.ID_PREFIX)
    @test all(
        value === false
        for value in values(first_artifact["body"]["authorities"]))
    @test all(
        value === false
        for value in values(first_artifact["body"]["source_firewall"]))

    primary = z3_plus_3_invariants()
    conjugate_system = z3_plus_3_invariants(conjugate_system=true)
    primary_artifact = build_exact_invariant_artifact(
        primary;
        pairing_parameter=1,
        ansatz_key="z3-plus-3-primary-control",
        producer_kind="main_agent",
        producer_ruleset="z3-plus-3-exact-calibration@v1")
    conjugate_artifact = build_exact_invariant_artifact(
        conjugate_system;
        pairing_parameter=2,
        ansatz_key="z3-plus-3-conjugate-control",
        producer_kind="main_agent",
        producer_ruleset="z3-plus-3-exact-calibration@v1")
    @test validate_exact_invariant_artifact(primary_artifact).invariants ==
          primary
    @test validate_exact_invariant_artifact(conjugate_artifact).invariants ==
          conjugate_system
    @test_throws ErrorException validate_exact_invariant_artifact(
        first_artifact; coefficient_arithmetic=:unsupported)

    different_origin = deepcopy(primary_artifact)
    different_origin["body"]["proposal_origin"] = Dict(
        "producer_kind" => "exact_solver",
        "producer_ruleset" => "method-neutral-origin-control@v1")
    rebind!(different_origin)
    @test different_origin["artifact_id"] != primary_artifact["artifact_id"]
    @test validate_exact_invariant_artifact(different_origin).invariants ==
          validate_exact_invariant_artifact(primary_artifact).invariants

    stale_id = deepcopy(first_artifact)
    stale_id["body"]["ansatz_key"] = "changed"
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(stale_id)

    authority_mutation = deepcopy(first_artifact)
    authority_mutation["body"]["authorities"]["novelty_authority"] = true
    rebind!(authority_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(authority_mutation)

    firewall_mutation = deepcopy(first_artifact)
    firewall_mutation["body"]["source_firewall"][
        "external_database_rows_available_to_proposer"] = true
    rebind!(firewall_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(firewall_mutation)

    equation_mutation = deepcopy(first_artifact)
    equation_mutation["body"]["b"][1] = Dict("rat" => [0, 1])
    rebind!(equation_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(equation_mutation)

    noncanonical_exact = deepcopy(first_artifact)
    noncanonical_exact["body"]["a"][1] = Dict("rat" => [2, 2])
    rebind!(noncanonical_exact)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(noncanonical_exact)

    nonstring_key = Dict{Any,Any}(first_artifact)
    nonstring_key[:schema] = pop!(nonstring_key, "schema")
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(nonstring_key)

    malformed_exact = deepcopy(first_artifact)
    malformed_exact["body"]["a"] = Any[["not", "an", "exact", "value"]]
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(malformed_exact)

    for invalid in (stale_id, authority_mutation, firewall_mutation,
            equation_mutation, noncanonical_exact, nonstring_key, malformed_exact)
        @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
            invalid; coefficient_arithmetic=:relative_field)
    end

    @test_throws Artifact.InvariantArtifactRejected begin
        build_exact_invariant_artifact(
            primary;
            pairing_parameter=2,
            ansatz_key="wrong-pairing",
            producer_kind="main_agent",
            producer_ruleset="wrong-pairing-control@v1")
    end

    schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_exact_invariants_v1_candidate.schema.json"))
    @test schema["properties"]["schema"]["const"] == Artifact.SCHEMA
    @test schema["properties"]["body"]["properties"][
        "category_coordinate_closure_assertion"]["const"] == "not_claimed"

    target = build_equation_target_artifact(
        5;
        target_role="calibration",
        target_key="z5-plus-5-source-blind-calibration-v1")
    validated_target = validate_equation_target_artifact(target)
    @test length(validated_target.branches) == 12
    @test target["body"]["pairing_parameters"] == [1, 2, 3, 4]
    @test target["body"]["base_branch_count"] == 12
    @test target["body"]["b_coordinate_count_per_branch"] == 5
    @test target["body"]["equation_denominator"][
        "per_branch_residual_count"] == 41
    @test target["body"]["equation_denominator"][
        "all_branch_residual_slot_count"] == 492
    @test all(value === false
        for value in values(target["body"]["source_firewall"]))
    @test all(value === false
        for value in values(target["body"]["payload_absence"]))
    @test all(value === false
        for value in values(target["body"]["authorities"]))
    @test all(
        Set(keys(branch)) == Set([
            "branch_key", "pairing_parameter", "quadratic_exponent",
            "cubic_root_index", "a", "c"])
        for branch in target["body"]["branches"])

    stale_target = deepcopy(target)
    stale_target["artifact_id"] =
        Artifact.TARGET_ID_PREFIX * repeat("0", 64)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(stale_target)

    target_solution_injection = deepcopy(target)
    target_solution_injection["body"]["branches"][1]["c"] =
        deepcopy(target["body"]["delta"])
    rebind_target!(target_solution_injection)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(target_solution_injection)

    same_id_target_injection = deepcopy(target)
    same_id_target_injection["body"]["branches"][1]["c"] =
        deepcopy(target["body"]["delta"])
    @test same_id_target_injection["artifact_id"] == target["artifact_id"]
    @test_throws Artifact.InvariantArtifactRejected begin
        validate_equation_target_artifact(same_id_target_injection)
    end

    target_authority = deepcopy(target)
    target_authority["body"]["authorities"][
        "proposal_method_authority"] = true
    rebind_target!(target_authority)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(target_authority)

    target_schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_equation_target_v1_candidate.schema.json"))
    @test target_schema["properties"]["schema"]["const"] ==
          Artifact.TARGET_SCHEMA
    @test target_schema["properties"]["body"]["properties"][
        "payload_absence"]["\$ref"] == "#/\$defs/payloadAbsence"

    mktempdir() do directory
        path = joinpath(directory, "invariants.json")
        write_progress = Any[]
        raw = write_exact_invariant_artifact(
            path, first_artifact;
            progress=event -> push!(write_progress, event))
        @test count(event -> event.state == "STARTED", write_progress) == 1
        @test read(path) == raw
        load_progress = Any[]
        @test load_exact_invariant_artifact(
            path; progress=event -> push!(load_progress, event)).invariants == n1
        @test count(event -> event.state == "STARTED", load_progress) == 1

        field_path = joinpath(directory, "field-written.json")
        supplied_home = Artifact._source_field_parameters(n1,nothing).home
        @test write_exact_invariant_artifact(field_path, first_artifact;
            coefficient_arithmetic=:relative_field,proposed_coefficient_home=supplied_home) == raw
        @test load_exact_invariant_artifact(field_path).invariants == n1
        @test load_exact_invariant_artifact(field_path;coefficient_arithmetic=:relative_field,
            proposed_coefficient_home=supplied_home).invariants == n1
        unavailable_path = joinpath(directory, "unsupported-arithmetic.json")
        @test_throws ErrorException write_exact_invariant_artifact(
            unavailable_path, first_artifact; coefficient_arithmetic=:unsupported)
        @test !ispath(unavailable_path)

        construction_progress = Any[]
        constructed = construct_category_from_exact_invariant_artifact(
            path; progress=event -> push!(construction_progress, event))
        @test constructed.document == first_artifact
        @test constructed.invariants == n1
        @test constructed.category.labels == ["g0", "rho"]
        @test length(constructed.category.fusion) == 5
        @test sum(length(block) for block in
                  values(constructed.category.F); init=0) == 5
        @test count(
            event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                event.state == "STARTED",
            construction_progress) == 1
        @test count(
            event -> event.phase == "CUNTZ_INVARIANT_REPLAY" &&
                event.state == "RETURNED",
            construction_progress) == 1
        ordinary_categories = Dict{String,Any}()
        for (name, document, expected) in (
                ("n1", first_artifact, constructed.category),
                ("primary", primary_artifact, nothing),
                ("conjugate", conjugate_artifact, nothing))
            selected = name == "n1" ? path : joinpath(directory, name * ".json")
            name == "n1" || write_exact_invariant_artifact(selected, document)
            before = read(selected)
            ordinary = expected === nothing ?
                construct_category_from_exact_invariant_artifact(selected).category : expected
            ordinary_categories[name] = ordinary
            events = Any[]
            mapped = construct_category_from_exact_invariant_artifact(
                selected; coefficient_arithmetic=:relative_field,
                progress=event -> push!(events, event))
            @test mapped.document == document
            @test mapped.category == ordinary
            supplied = load_exact_invariant_artifact(selected;coefficient_arithmetic=:relative_field)
            @test construct_category_from_exact_invariant_artifact(selected;
                coefficient_arithmetic=:relative_field,
                proposed_coefficient_home=supplied.coefficient_home).category == ordinary
            if name == "n1"
                inv = supplied.invariants
                CF = Artifact.CoefficientFields
                home = CF.relative_coefficient_home(
                    [inv.delta, inv.b[1], sqrt(inv.delta)]; descriptor=false)
                contained_events = Any[]
                image = Artifact._relative_coefficient_image(
                    inv, e -> push!(contained_events,e); base_home=home)
                @test parent(image.zero) === home.field
                @test image.inverse_sqrt_delta.image * home.val2field[sqrt(inv.delta)] == 1
                @test any(e -> e.phase == "CUNTZ_SQRT_DELTA_EXTENSION" &&
                    e.state == "RETURNED" && e.completed == e.total == 1,
                    contained_events)
                @test any(e -> e.phase == "COEFFICIENT_HOME_FIELD_FACTORIZATION" &&
                    e.state == "STARTED" && occursin("minimal_polynomial_degree=2",
                        string(e.coordinate)), contained_events)
                @test construct_category_from_exact_invariant_artifact(selected;
                    coefficient_arithmetic=:relative_field,
                    proposed_coefficient_home=home).category == ordinary
                # A genuine tower uses the same shared embedding checker and
                # still reconstructs the whole category, not only source data.
                _, tower_variable = Nemo.polynomial_ring(home.field, "i")
                tower, _ = Nemo.number_field(tower_variable^2 + 1, "i"; cached=false)
                root = (base=home.embedding_root, generator=sqrt(Cuntz.Q(-1)))
                tower_home = CF.CoefficientHome("untrusted-tower", tower, root,
                    Dict(value => tower(coordinate) for
                        (value, coordinate) in home.val2field), nothing)
                wire = CF.coefficient_home_coordinates(tower_home;
                    encode_scalar=Verify.Exact.serialize_qqbar)
                reopened = CF.coefficient_home_from_coordinates(wire;
                    decode_scalar=Verify.SpecIO.rebuild_exact)
                @test CF.is_faithful_embedding(reopened.field, reopened.embedding_root)
                @test construct_category_from_exact_invariant_artifact(selected;
                    coefficient_arithmetic=:relative_field,
                    proposed_coefficient_home=reopened).category == ordinary
                wrong_root = CF.CoefficientHome("untrusted-tower", tower,
                    (base=root.base, generator=Cuntz.Q(1)), tower_home.val2field, nothing)
                @test_throws ErrorException load_exact_invariant_artifact(selected;
                    coefficient_arithmetic=:relative_field,
                    proposed_coefficient_home=wrong_root)
                wrong_coordinates = copy(tower_home.val2field)
                wrong_coordinates[inv.delta] += one(tower)
                wrong_home = CF.CoefficientHome("untrusted-tower", tower, root,
                    wrong_coordinates, nothing)
                @test_throws ErrorException load_exact_invariant_artifact(selected;
                    coefficient_arithmetic=:relative_field,
                    proposed_coefficient_home=wrong_home)
            end
            @test read(selected) == before
            n = mapped.invariants.order
            for (phase, total) in (
                    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", n^2 + 3n + 1),
                    ("CUNTZ_INVARIANT_REPLAY", 1),
                    ("CUNTZ_COEFFICIENT_HOME", 1),
                    ("CUNTZ_ENDOMORPHISM_REPLAY", 3n^2 + 3n + 1 +
                        4n*length(Cuntz._group_generators(Cuntz._group(mapped.invariants)))))
                @test count(e -> e.phase == phase && e.state == "STARTED", events) == 1
                returned = only(filter(e -> e.phase == phase && e.state == "RETURNED", events))
                @test returned.completed == returned.total == total
            end
            @test any(e -> startswith(e.phase, "COEFFICIENT_HOME_") &&
                e.state == "RETURNED", events)
            @test count(e -> e.phase == "COEFFICIENT_HOME_RELATIVE_INITIAL_EMBEDDING" &&
                e.state == "STARTED", events) == 1
            @test any(e -> e.phase == "CYCLIC_SOURCE_FIELD_REPLAY" &&
                e.state == "RETURNED" && e.completed == e.total > 0, events)
            @test any(e -> e.phase == "CUNTZ_DERIVED_COEFFICIENT_REPLAY" &&
                e.state == "RETURNED" && e.completed == e.total > 0, events)
            rho_returns = filter(e -> e.phase == "CUNTZ_RHO_UNITARY_REPLAY" &&
                e.state == "RETURNED", events)
            @test n == 1 ? isempty(rho_returns) :
                only(rho_returns).completed == only(rho_returns).total == n^2 + 2
            @test all(e -> !e.scientific_authority && !e.resume_authority, events)
            span_report = only(filter(e -> e.coordinate isa Tuple &&
                length(e.coordinate) >= 5 && e.coordinate[5] ==
                "ORTHONORMAL_WORD_SPAN", events))
            @test span_report.coordinate[6:end] == (
                "path_dimension", n+n^2, "complete_coordinates", (n+n^2)^2,
                "derived_left_replays", n+n^2, "reconstruction_coefficient_products", 0)
            product_report = only(filter(e -> e.coordinate isa Tuple && !isempty(e.coordinate) &&
                first(e.coordinate) == "RHO_COEFFICIENT_PRODUCTS_RETURNED", events))
            @test product_report.state == "PROGRESS"
            @test product_report.completed == 3n^2 + 3n
            @test product_report.total == 3n^2 + 3n + 1 +
                4n*length(Cuntz._group_generators(Cuntz._group(mapped.invariants)))
            requests, products, operands =
                (product_report.coordinate[index] for index in (3, 5, 7))
            @test 0 < products < requests
            @test products <= operands * (operands + 1) ÷ 2
            @test construct_category_from_exact_invariant_artifact(
                selected; coefficient_arithmetic=:relative_field,
                progress=_ -> error("failed observer")).category == ordinary
        end
        unsupported_progress = Any[]
        @test_throws ErrorException construct_category_from_exact_invariant_artifact(
            path; coefficient_arithmetic=:unsupported,
            progress=event -> push!(unsupported_progress, event))
        @test isempty(unsupported_progress)
        # Exercise the actual public CLI/progress transport, not only a local
        # callback. Its complete output must match the ordinary constructor.
        cli_spec = joinpath(directory, "cli.spec.json")
        cli_report = joinpath(directory, "cli-report.json")
        cli_progress = joinpath(directory, "cli-progress.log")
        driver = joinpath(@__DIR__, "cyclic_near_group_cuntz_category_generate.jl")
        project = dirname(Base.active_project())
        cli_source = joinpath(directory, "primary.json")
        run(pipeline(`$(Base.julia_cmd()) --startup-file=no --history-file=no --threads=1 --project=$project $driver $cli_source $cli_spec relative_field`;
            stdout=cli_report, stderr=cli_progress))
        report = JSON.parsefile(cli_report)
        @test report["coefficient_arithmetic"] == "relative_field"
        @test report["persisted_exact_invariant_replayed"] === true
        ordinary = ordinary_categories["primary"]
        f_count = sum(length(block) for block in values(ordinary.F))
        @test report["F_coordinate_count"] == f_count && report["R_coordinate_count"] == 0
        @test report["general_matrix_pentagon_verifier_executed"] === false
        expected_spec = joinpath(directory, "ordinary.spec.json")
        Verify.SpecIO.emit_matrix_spec(ordinary.labels, ordinary.unit, ordinary.fusion,
            ordinary.F, expected_spec; rblocks=ordinary.R, ring=ordinary.ring, cat=ordinary.category)
        @test read(cli_spec) == read(expected_spec)
        prefix = "AUTOTQFT_PROGRESS "
        events = [JSON.parse(line[(length(prefix)+1):end])
            for line in readlines(cli_progress) if startswith(line, prefix)]
        @test count(e -> e["phase"] == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            e["state"] == "RETURNED", events) == 1
        @test any(e -> e["phase"] == "CUNTZ_SPEC_COORDINATE_SERIALIZATION" &&
            e["state"] == "RETURNED" && e["unit_count"] == f_count + 1, events)
        @test any(e -> e["phase"] == "CUNTZ_RHO_UNITARY_REPLAY" &&
            e["state"] == "RETURNED" && e["unit_count"] == 11, events)
        @test_throws Artifact.InvariantArtifactRejected write_exact_invariant_artifact(path, first_artifact)

        newline_path = joinpath(directory, "newline.json")
        write(newline_path, vcat(raw, UInt8('\n')))
        @test_throws Artifact.InvariantArtifactRejected load_exact_invariant_artifact(newline_path)

        duplicate_path = joinpath(directory, "duplicate.json")
        write(duplicate_path, duplicate_top_schema(raw))
        @test_throws Artifact.InvariantArtifactRejected load_exact_invariant_artifact(duplicate_path)
        invalid_progress = Any[]
        @test_throws Artifact.InvariantArtifactRejected construct_category_from_exact_invariant_artifact(
            duplicate_path; coefficient_arithmetic=:relative_field,
            progress=event -> push!(invalid_progress, event))
        @test !any(e -> e.phase == "CUNTZ_COEFFICIENT_HOME", invalid_progress)
        @test any(e -> e.phase == "CUNTZ_INVARIANT_REPLAY" &&
            e.state == "FAILED", invalid_progress)

        target_path = joinpath(directory, "target.json")
        target_raw = write_equation_target_artifact(target_path, target)
        @test read(target_path) == target_raw
        @test length(load_equation_target_artifact(target_path).branches) == 12

        duplicate_target_path = joinpath(directory, "duplicate-target.json")
        write(
            duplicate_target_path,
            duplicate_top_schema(target_raw, Artifact.TARGET_SCHEMA))
        @test_throws Artifact.InvariantArtifactRejected load_equation_target_artifact(duplicate_target_path)
    end
end

@testset "complete selected Z13 source artifacts and untrusted field transport" begin
    Target = CyclicNearGroupInvariantTarget
    branch = only(b for b in Target.enumerate_cyclic_near_group_branches(13;pairing_parameters=[1])
        if Target.branch_key(b)=="z13-plus-13-p1-q12-c1")
    observe = e -> begin
        if e.state in ("STARTED","RETURNED","FAILED")
            println("Z13_ARTIFACT ",e.phase," ",e.state," ",e.completed,"/",e.total)
            flush(stdout)
        end
    end
    @test Target.z13_source_field_coordinates(n1_invariants()) === nothing
    other = first(Target.enumerate_cyclic_near_group_branches(13;pairing_parameters=[2]))
    @test Target.z13_source_field_coordinates(merge(n1_invariants(),
        (order=13,multiplicity=13,delta=other.delta,pairing=other.pairing,a=other.a,c=other.c))) === nothing
    solutions = Target.complete_z13_branch(branch;progress=observe)
    @test length(solutions)==4
    mktempdir() do directory
        for (index,b) in enumerate(solutions)
            invariants = (order=13,multiplicity=13,delta=branch.delta,pairing=branch.pairing,
                a=branch.a,b=b,c=branch.c,source_branch=Target.branch_key(branch)*"-root-$index")
            document = encode_exact_invariant_artifact(invariants;
                pairing_parameter=1,ansatz_key="complete-z13-source",
                producer_kind="exact_solver",producer_ruleset="complete-real-source-quartic")
            path = joinpath(directory,"root-$index.json")
            events = Any[]
            raw = write_exact_invariant_artifact(path,document;coefficient_arithmetic=:relative_field,
                progress=e -> begin push!(events,e);observe(e) end)
            checked = load_exact_invariant_artifact(path;coefficient_arithmetic=:relative_field,progress=observe)
            @test checked.document==document && checked.invariants==invariants && read(path)==raw
            @test degree(checked.coefficient_home.field)==96
            @test any(e.phase=="CYCLIC_SOURCE_FIELD_REPLAY" && e.state=="RETURNED" &&
                e.completed==e.total==41 for e in events)
            @test any(e.phase=="CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" && e.state=="RETURNED" &&
                e.completed==e.total==209 for e in events)
            @test !any(e.phase=="COEFFICIENT_HOME_FIELD_FACTORIZATION" for e in events)
            @test all(!e.scientific_authority && !e.resume_authority for e in events)
            index==1 || continue
            home = checked.coefficient_home
            values = collect(keys(home.val2field))
            poisoned = copy(home.val2field);poisoned[home.embedding_root]+=1
            @test_throws ErrorException Artifact._checked_field_coordinates(
                (field=home.field,embedding_root=home.embedding_root,val2field=poisoned),values,nothing)
            wrong_root = conj(home.embedding_root)
            @test wrong_root!=home.embedding_root && iszero(evaluate(defining_polynomial(home.field),wrong_root))
            @test_throws ErrorException Artifact._checked_field_coordinates(
                (field=home.field,embedding_root=wrong_root,val2field=home.val2field),values,nothing)
            changed = copy(b);changed[3]+=1
            invalid = encode_exact_invariant_artifact(merge(invariants,(b=changed,));
                pairing_parameter=1,ansatz_key="invalid-z13-source",
                producer_kind="exact_solver",producer_ruleset="source-control")
            rejected = joinpath(directory,"must-not-exist.json")
            @test_throws ErrorException write_exact_invariant_artifact(rejected,invalid;
                coefficient_arithmetic=:relative_field,progress=observe)
            @test !ispath(rejected)
            broken = load_exact_invariant_artifact(path;coefficient_arithmetic=:relative_field,
                progress=_ -> error("observer unavailable"))
            @test broken.document==checked.document && broken.invariants==checked.invariants
            @test read(path)==raw
        end
    end
end

@testset "selected Z15 source quotient reaches the ordinary strict field consumer" begin
    Target,CF = CyclicNearGroupInvariantTarget,Artifact.CoefficientFields
    observe = e -> begin
        if e.state in ("STARTED","RETURNED","FAILED")
            println("Z15_ARTIFACT ",e.phase," ",e.state," ",e.completed,"/",e.total);flush(stdout)
        end
    end
    branch = only(b for b in Target.enumerate_cyclic_near_group_branches(15;pairing_parameters=[1])
        if Target.branch_key(b)=="z15-plus-15-p1-q14-c1")
    target = Target.reduce_odd_cyclic_branch(branch;progress=observe)
    f,free = Target._z15_source_parameterization(target;progress=observe)
    b = Target._affine_b_polynomials(target.affine,f,free,target.base.imaginary_unit)
    conjugates = [parent(f)([target.base.bar(coeff(p,j)) for j in 0:degree(p)]) for p in b]
    result = Target._real_quotient_images(f,[b;conjugates],target.image;progress=observe)
    @test length(result.roots)==4
    @test all(length(row)==30 && row[16:30]==conj.(row[1:15]) for row in result.images)
    @test Target.z15_source_field_coordinates(n1_invariants())===nothing
    other = first(Target.enumerate_cyclic_near_group_branches(15;pairing_parameters=[2]))
    @test Target.z15_source_field_coordinates(merge(n1_invariants(),
        (order=15,multiplicity=15,delta=other.delta,pairing=other.pairing,a=other.a,c=other.c)))===nothing
    mktempdir() do directory
        for (index,row) in enumerate(result.images)
            invariants = (order=15,multiplicity=15,delta=branch.delta,pairing=branch.pairing,
                a=branch.a,b=row[1:15],c=branch.c,source_branch=Target.branch_key(branch))
            document = encode_exact_invariant_artifact(invariants;pairing_parameter=1,
                ansatz_key=Target.branch_key(branch),producer_kind="deterministic_constructor",
                producer_ruleset="z15-source-coordinate-control")
            path = joinpath(directory,"root-$index.json")
            events = Any[]
            checked = validate_exact_invariant_artifact(document;coefficient_arithmetic=:relative_field,
                progress=e->begin push!(events,e);observe(e) end)
            @test checked.document==document && checked.invariants==invariants
            home = checked.coefficient_home
            @test degree(home.field)==2 && degree(base_ring(parent(defining_polynomial(home.field))))==64
            @test any(e.phase=="CYCLIC_SOURCE_FIELD_REPLAY" && e.state=="RETURNED" &&
                e.completed==e.total==47 for e in events)
            @test any(e.phase=="CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" && e.state=="RETURNED" &&
                e.completed==e.total==271 for e in events)
            @test !any(e.phase=="COEFFICIENT_HOME_RELATIVE_ABSOLUTIZATION" for e in events)
            @test all(!e.scientific_authority && !e.resume_authority for e in events)
            index==1 || continue
            raw = write_exact_invariant_artifact(path,document;coefficient_arithmetic=:relative_field,
                proposed_coefficient_home=home,progress=observe)
            reopened = load_exact_invariant_artifact(path;coefficient_arithmetic=:relative_field,
                progress=_ -> error("observer unavailable"))
            @test reopened.document==document && reopened.invariants==invariants && read(path)==raw
            value = invariants.delta
            wrong = copy(home.val2field);wrong[value]+=1
            @test_throws ErrorException validate_exact_invariant_artifact(document;
                coefficient_arithmetic=:relative_field,proposed_coefficient_home=CF.CoefficientHome(
                    home.route,home.field,home.embedding_root,wrong,nothing))
            wrong_root = (base=home.embedding_root.base,generator=-home.embedding_root.generator)
            @test_throws ErrorException validate_exact_invariant_artifact(document;
                coefficient_arithmetic=:relative_field,proposed_coefficient_home=CF.CoefficientHome(
                    home.route,home.field,wrong_root,home.val2field,nothing))
            # Correct arithmetic for a false b still fails the ORIGINAL equations.
            changed = copy(invariants.b);changed[3]+=1
            bad = encode_exact_invariant_artifact(merge(invariants,(b=changed,));pairing_parameter=1,
                ansatz_key="false-source",producer_kind="deterministic_constructor",producer_ruleset="control")
            actual = copy(home.val2field)
            actual[changed[3]] = home.val2field[invariants.b[3]]+1
            actual[conj(changed[3])] = home.val2field[conj(invariants.b[3])]+1
            @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(bad;
                coefficient_arithmetic=:relative_field,proposed_coefficient_home=CF.CoefficientHome(
                    home.route,home.field,home.embedding_root,actual,nothing))
            failed_path = joinpath(directory,"must-not-exist.json")
            @test_throws ErrorException write_exact_invariant_artifact(failed_path,bad;
                coefficient_arithmetic=:relative_field,progress=observe)
            @test !ispath(failed_path) && read(path)==raw
        end
    end
end

@testset "complete V4 source, Cuntz and matrix verifier" begin
    invs = v4_invariants()
    firewall = Dict(field => false for field in Artifact._FIREWALL_FIELDS)
    firewall["exact_literature_solution_values_available_to_proposer"] = true
    document = build_exact_invariant_artifact(invs;
        ansatz_key="V4-known-exact-control", producer_kind="deterministic_constructor",
        producer_ruleset="finite-abelian-completion-control", source_firewall=firewall)
    @test document["schema"] == Artifact.ABELIAN_SCHEMA
    @test !haskey(document["body"], "pairing_parameter")
    @test Dict(pairs(validate_exact_invariant_artifact(document).invariants)) == Dict(pairs(invs))
    @test_throws Artifact.InvariantArtifactRejected encode_exact_invariant_artifact(
        invs; pairing_parameter=1, ansatz_key="wrong-domain", producer_kind="main_agent",
        producer_ruleset="control")
    for mutation in (:cyclic_schema, :wrong_group, :missing_pairing, :wrong_pairing,
            :wrong_b, :authority, :origin_consumed, :noncanonical)
        bad = deepcopy(document)
        body = bad["body"]
        if mutation == :cyclic_schema
            bad["schema"] = Artifact.SCHEMA
        elseif mutation == :wrong_group
            body["group_orders"] = [4]
        elseif mutation == :missing_pairing
            pop!(body["pairing"])
        elseif mutation == :wrong_pairing
            body["pairing"][2][3] = Dict("rat" => [-1, 1])
        elseif mutation == :wrong_b
            body["b"][2] = Dict("rat" => [0, 1])
        elseif mutation == :authority
            body["authorities"]["category_validity_authority"] = true
        elseif mutation == :origin_consumed
            body["source_firewall"]["proposal_origin_consumed_by_compiler"] = true
        else
            body["a"][1] = Dict("rat" => [2, 2])
        end
        rebind!(bad)
        for arithmetic in (:qqbar, :relative_field)
            @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(bad;
                coefficient_arithmetic=arithmetic)
        end
    end
    # Compare all full operator identities, not just the generating subfamily.
    home = Artifact._source_field_parameters(invs, nothing).home
    image = Artifact._relative_coefficient_image(invs, nothing; base_home=home)
    context = Cuntz._build_context(invs, (_coordinate; kwargs...) -> nothing, nothing;
        coefficient_image=image)
    events = Any[]
    images = Cuntz._checked_rho_unitary_images(context, image, e -> push!(events, e))
    @test last(events).completed == last(events).total == 35
    @test all(any(e -> e.coordinate == ("RHO_UNITARY_GENERATOR", g), events) for g in (1, 2))
    for g in 0:3
        @test Cuntz._assert_equal(images[g+1],
            Cuntz._apply_images(context.unitaries[g+1], context.rho_images),
            context.alphabet_size, "complete noncyclic rho unitary differs")
    end
    wrong_second = Cuntz._add(images[3], Cuntz._rank_one((1,), (1,)))
    @test_throws ErrorException Cuntz._check_rho_unitary_generator(
        context, wrong_second, image, (_coordinate; kwargs...) -> nothing; g=2)
    mktempdir() do directory
        source = joinpath(directory, "source.json")
        write_exact_invariant_artifact(source, document)
        original_source = read(source)
        baseline = construct_category_from_exact_invariant_artifact(source).category
        observed = Any[]
        mapped = construct_category_from_exact_invariant_artifact(source;
            coefficient_arithmetic=:relative_field, progress=e -> begin
                push!(observed, e)
                if e.state in ("STARTED", "RETURNED", "FAILED")
                    println("V4_COMPLETE_STAGE ", e.phase, " ", e.state, " ", e.completed, "/", e.total)
                    flush(stdout)
                end
            end).category
        @test mapped == baseline
        @test isempty(mapped.R) && mapped.ring == "Z2xZ2+4-near-group-ring"
        @test length(mapped.fusion) == 29
        @test construct_category_from_exact_invariant_artifact(source;
            coefficient_arithmetic=:relative_field,
            progress=_ -> error("observer unavailable")).category == mapped
        spec = joinpath(directory, "complete.json")
        Verify.SpecIO.emit_matrix_spec(mapped.labels, mapped.unit, mapped.fusion,
            mapped.F, spec; rblocks=mapped.R, ring=mapped.ring, cat=mapped.category)
        verdict = Verify.verify_fusion_category_v2(spec)
        @test verdict[1] == :PROVED
        println("V4_COMPLETE_VERIFIER ", verdict)
        # A supplied deeper field is valid arithmetic, not a different
        # category. Implicit unit blocks must not rely on field-object hashes.
        loaded = Verify._load_spec_v3_matrix_envelope(spec)
        base_image = Verify._matrix_coefficient_image(loaded.data[4])
        field, embedding = base_image.field, base_image.embedding_root
        for prime in (101, 103)
            P, x = Nemo.polynomial_ring(field, "u")
            field, _ = Nemo.number_field(x^2-prime, "s$prime"; cached=false)
            embedding = (base=embedding, generator=sqrt(Cuntz.Q(prime)))
        end
        coordinates = Dict(v=>field(c) for (v,c) in base_image.values)
        CF = Verify.CoefficientFields
        home = CF.CoefficientHome("embedded_relative@v1", field, embedding, coordinates, nothing)
        @test Verify._verify_fusion_category_v2_loaded(loaded; coefficient_home=home)[1] == :PROVED
        # Exact unit conjugacy does not excuse a false input coordinate.
        bad_coordinates = copy(coordinates)
        bad_coordinates[Cuntz.Q(1)] = field(0)
        bad_home = CF.CoefficientHome("embedded_relative@v1", field, embedding, bad_coordinates, nothing)
        @test_throws ErrorException Verify._verify_fusion_category_v2_loaded(
            loaded; coefficient_home=bad_home)
        @test read(source) == original_source
        @test any(e -> e.phase == "CUNTZ_RHO_UNITARY_REPLAY" && e.state == "RETURNED" &&
            e.completed == e.total == 35, observed)
        @test any(e -> e.phase == "CUNTZ_F_COMPILER" && e.state == "RETURNED" &&
            e.completed == e.total == 320, observed)
    end
end

println("cyclic_near_group_invariant_artifact_test: PASS")
