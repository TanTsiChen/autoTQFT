#!/usr/bin/env julia

using Test, Nemo, JSON
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .CyclicNearGroupCuntzCategory
const Cuntz = CyclicNearGroupCuntzCategory

function rejected_with(builder, fragment)
    try
        builder()
        false
    catch error
        occursin(fragment, sprint(showerror, error))
    end
end

function entry_counts(category)
    (
        length(category.fusion),
        sum((length(block) for block in values(category.F)); init=0),
        sum((length(block) for block in values(category.R)); init=0),
    )
end

function expected_f_count(category)
    labels = category.labels
    nonunit = [label for label in labels if label != category.unit]
    Nv(a, b, c) = get(category.fusion, (a, b, c), 0)
    sum(
        Nv(a, b, e) * Nv(e, c, d) *
        Nv(b, c, f) * Nv(a, f, d)
        for a in nonunit, b in nonunit, c in nonunit,
            d in labels, e in labels, f in labels)
end

counted_progress = Any[]
counted_value = Cuntz._run_counted_progress_stage(
        event -> push!(counted_progress, event),
        "COUNTED_PROGRESS_CONTROL", 5;
        target_reports=2, minimum_interval_ns=0) do advance
    for coordinate in 1:5
        advance((coordinate,))
    end
    :counted_value
end
counted_value == :counted_value ||
    error("counted progress changed the builder result")
all(event.observation_paced == (event.state == "OBSERVED")
    for event in counted_progress) || error("counted pacing ownership changed")
broken_output = Cuntz._run_counted_progress_stage(
        _ -> error("unavailable output"), "BROKEN_PACED_OUTPUT", 2;
        minimum_interval_ns=0) do advance
    advance((1,))
    advance((2,))
    :unchanged_result
end
broken_output == :unchanged_result || error("output failure changed counted work")
[(event.state, event.completed, event.total, event.coordinate)
 for event in counted_progress] == [
    ("STARTED", 0, 5, nothing),
    ("OBSERVED", 3, 5, (3,)),
    ("RETURNED", 5, 5, nothing),
] || error("counted progress observation boundary changed")

active_progress = Any[]
Cuntz._run_counted_progress_stage(
        event -> push!(active_progress, event),
        "COUNTED_PROGRESS_ACTIVE_CONTROL", 2;
        target_reports=24, minimum_interval_ns=0) do advance
    advance(("first-work-unit",); observe_only=true)
    advance((1,))
    advance(("second-work-unit",); observe_only=true)
    advance((2,))
end
[(event.state, event.completed, event.total, event.coordinate)
 for event in active_progress] == [
    ("STARTED", 0, 2, nothing),
    ("PROGRESS", 0, 2, ("first-work-unit",)),
    ("OBSERVED", 1, 2, (1,)),
    ("PROGRESS", 1, 2, ("second-work-unit",)),
    ("RETURNED", 2, 2, nothing),
] || error("counted active-coordinate observation changed the denominator")

periodic_clock_values = UInt64[0, 10, 60, 70, 80]
periodic_clock_index = Ref(0)
periodic_clock = function()
    periodic_clock_index[] += 1
    periodic_clock_values[periodic_clock_index[]]
end
periodic_progress = Any[]
Cuntz._run_counted_progress_stage(
        event -> push!(periodic_progress, event),
        "COUNTED_PROGRESS_PERIODIC_CONTROL", 1;
        minimum_interval_ns=60, maximum_interval_ns=240,
        clock_ns=periodic_clock) do advance
    advance(("inner", 0); observe_only=true, periodic_only=true)
    advance(("inner", 64); observe_only=true, periodic_only=true)
    advance((1,))
end
[(event.state, event.completed, event.elapsed_nanoseconds, event.coordinate)
 for event in periodic_progress] == [
    ("STARTED", 0, 0, nothing),
    ("OBSERVED", 0, 60, ("inner", 64)),
    ("RETURNED", 1, 80, nothing),
] || error("counted periodic inner observation changed")

# Exercise the actual composition, not each pacer in isolation. Raw events
# from other producers still need the output pacer; counted Cuntz events do not.
mktemp() do _path, io
    clock = Ref(UInt64(0))
    ticks = [60, 180, 420, 900, 1800, 2700, 3600, 4500, 5400, 6300]
    callback = ScientificExactVerifierProgress._verifier_progress_callback(
        "test", "COUNTED_COMPOSITION", "unit"; clock=() -> clock[])
    internal = Int[]
    forward = event -> begin
        event.state == "OBSERVED" && push!(internal, event.elapsed_nanoseconds)
        callback(event)
    end
    value = redirect_stderr(io) do
        result = Cuntz._run_counted_progress_stage(forward, "PACED", length(ticks);
                clock_ns=() -> clock[]) do advance
            for tick in ticks
                clock[] = UInt64(tick) * 1_000_000_000
                advance(("inner", tick); observe_only=true, periodic_only=true)
                advance(("complete", tick))
            end
            :unchanged_result
        end
        # A raw event in the same callback still takes the output-owned route.
        for (state, count) in (("STARTED", 0), ("OBSERVED", 1), ("RETURNED", 2))
            Cuntz._emit_progress(callback, "RAW", state, count, 2, clock[];
                observed_ns=clock[])
        end
        rejected_with(() -> Cuntz._run_counted_progress_stage(
                forward, "PACED_FAILURE", 2; clock_ns=() -> clock[]) do advance
            advance(("partial",))
        end, "work denominator was not completed") ||
            error("composed output accepted an incomplete work denominator")
        result
    end
    value == :unchanged_result || error("composed observer changed the result")
    seekstart(io)
    documents = [JSON.parse(line[length("AUTOTQFT_PROGRESS ") + 1:end])
                 for line in eachline(io)]
    internal == ticks .* 1_000_000_000 == [d["elapsed_nanoseconds"]
        for d in documents if d["state"] == "OBSERVED"] ||
        error("output pacer discarded an already-paced observation")
    all(!haskey(d, "observation_paced") for d in documents) ||
        error("internal pacing hint leaked into the wire format")
    completed = only(d for d in documents
        if d["phase"] == "PACED" && d["state"] == "RETURNED")
    completed["unit_count"] == length(ticks) ||
        error("composed pacing changed the work denominator")
    [d["state"] for d in documents if d["phase"] == "RAW"] ==
        ["STARTED", "RETURNED"] || error("raw observations lost output pacing")
    documents[end]["state"] == "FAILED" &&
        occursin("completed=1/2", documents[end]["message"]) ||
        error("composed output suppressed the partial failure")
end

rejected_with(
    () -> Cuntz._run_counted_progress_stage(
            _event -> nothing, "COUNTED_PROGRESS_PERIODIC_MISUSE", 1;
            minimum_interval_ns=0) do advance
        advance(("invalid",); periodic_only=true)
    end,
    "must be non-counting") ||
    error("counted periodic observation was allowed to change the denominator")

wall_clock_values = UInt64[
    0, 10, 20, 30, 40, 60, 180, 190, 200, 210, 220, 230]
wall_clock_index = Ref(0)
wall_clock = function()
    wall_clock_index[] += 1
    wall_clock_values[wall_clock_index[]]
end
wall_progress = Any[]
Cuntz._run_counted_progress_stage(
        event -> push!(wall_progress, event),
        "COUNTED_PROGRESS_WALL_FALLBACK_CONTROL", 10;
        target_reports=2, minimum_interval_ns=60, maximum_interval_ns=240,
        clock_ns=wall_clock) do advance
    for coordinate in 1:10
        advance((coordinate,))
    end
end
[(event.state, event.completed, event.elapsed_nanoseconds)
 for event in wall_progress] == [
    ("STARTED", 0, 0),
    ("OBSERVED", 5, 60),
    ("OBSERVED", 6, 180),
    ("RETURNED", 10, 230),
] || error("counted progress wall-time fallback changed")
counted_failure_progress = Any[]
rejected_with(
    () -> Cuntz._run_counted_progress_stage(
            event -> push!(counted_failure_progress, event),
            "COUNTED_PROGRESS_FAILURE_CONTROL", 2;
            minimum_interval_ns=0) do advance
        advance((1,))
    end,
    "work denominator was not completed") ||
    error("incomplete counted progress denominator was accepted")
last(counted_failure_progress).state == "FAILED" &&
    last(counted_failure_progress).completed == 1 &&
    last(counted_failure_progress).coordinate == (1,) ||
    error("counted progress failure location changed")


@testset "complete source residuals over independent polynomial inputs" begin
    for orders in ((1,), (3,), (2, 2), (2, 4), (4, 4))
        n = prod(orders)
        P, variables = polynomial_ring(QQ, ["b$j" for j in 1:2n])
        b, bar = variables[1:n], variables[n+1:2n]
        # Independent coordinates and arbitrary asymmetric pairing. Neither
        # actual conjugacy nor a source equation may be assumed in this test.
        points = vec(collect(Iterators.product((0:q-1 for q in orders)...)))
        index = Dict(point => j for (j, point) in enumerate(points))
        add(i, j) = index[Tuple(mod(points[i][k] + points[j][k], orders[k]) for k in eachindex(orders))]
        neg(i) = index[Tuple(mod(-points[i][k], orders[k]) for k in eachindex(orders))]
        pairing = [QQ(x + 2y, 7) for x in 1:n, y in 1:n]
        a, delta, sqrt_order, c = [QQ(j, 5) for j in 1:n], QQ(2), QQ(3), QQ(5)
        before = deepcopy((b, bar, pairing, a))
        expected = [(equation="B_ZERO", x=0, y=-1, residual=b[1]+inv(delta))]
        for x in 1:n
            append!(expected, [
                (equation="FOURIER", x=x-1, y=-1,
                 residual=sum(pairing[x,y]*b[y] for y in 1:n)-sqrt_order*c*bar[x]),
                (equation="CONJUGATION", x=x-1, y=-1, residual=a[x]*b[neg(x)]-bar[x]),
                (equation="AUTOCORRELATION", x=x-1, y=-1,
                 residual=sum(b[add(t,x)]*bar[t] for t in 1:n)-QQ(x==1)+inv(delta))])
            append!(expected, [(equation="CUBIC", x=x-1, y=y-1,
                residual=sum(b[add(t,x)]*b[add(t,y)]*bar[t] for t in 1:n)-
                    pairing[x,y]*b[x]*b[y]+c/(delta*sqrt_order)) for y in 1:n])
        end
        events, actual = Any[], Any[]
        Cuntz.visit_cyclic_near_group_b_residuals(row -> push!(actual,row),
            n, delta, pairing, a, b, c, sqrt_order, pairing, bar;
            group_orders=(n==1 ? nothing : orders), progress=e -> push!(events,e))
        @test actual == expected
        @test length(actual) == n^2 + 3n + 1
        @test (b, bar, pairing, a) == before
        @test last(events).state == "RETURNED" && last(events).completed == length(actual)
        paired = only(filter(e -> e.phase=="NEAR_GROUP_B_PAIR_PRODUCTS" && e.state=="RETURNED",events))
        @test paired.completed == paired.total == div(n*(n+1),2)
        broken = Any[]
        Cuntz.visit_cyclic_near_group_b_residuals(row -> push!(broken,row),
            n, delta, pairing, a, b, c, sqrt_order, pairing, bar;
            group_orders=(n==1 ? nothing : orders), progress=_ -> error("broken observer"))
        @test broken == expected
        for stop in ("B_ZERO", "FOURIER", "CONJUGATION", "AUTOCORRELATION")
            failed = Any[]
            @test_throws ErrorException Cuntz.visit_cyclic_near_group_b_residuals(
                row -> row.equation == stop && error("consumer stopped"),
                n, delta, pairing, a, b, c, sqrt_order, pairing, bar;
                group_orders=(n==1 ? nothing : orders), progress=e -> push!(failed,e))
            @test !any(e -> e.phase == "NEAR_GROUP_B_PAIR_PRODUCTS", failed)
        end
    end
end

@testset "complete normal-gauge construction and ordinary matrix proof" begin
    Q = Cuntz.Q
    D = (Q(1) + sqrt(Q(5))) / 2
    n1 = (order=1, multiplicity=1, delta=D,
        pairing=reshape(Cuntz.Exact[Q(1)],1,1), a=Cuntz.Exact[Q(1)],
        b=Cuntz.Exact[-inv(D)], c=Q(1), source_branch="positive-n1")
    primary = z3_plus_3_invariants()
    conjugated = z3_plus_3_invariants(;conjugate_system=true)
    categories = []
    mktempdir() do directory
        for (invariants, counts, pentagons) in ((n1,(5,5,0),50),
                (primary,(19,263,0),5346), (conjugated,(19,263,0),5346))
            events = Any[]
            category = construct_cyclic_near_group_category(invariants;
                progress=e -> push!(events,e))
            push!(categories, category)
            @test entry_counts(category) == counts
            @test expected_f_count(category) == counts[2]
            @test category.maximum_multiplicity == invariants.order
            @test category.labels == vcat(["g$g" for g in 0:invariants.order-1],["rho"])
            @test category.unit == "g0" && isempty(category.R)
            @test category.categorical_profile == "fusion_category"
            # Independently traverse every N-admissible multiplicity position.
            N(a,b,c) = get(category.fusion,(a,b,c),0)
            keys_expected = Set((a,b,c,d,e,f,al,be,ga,de)
                for a in category.labels if a != category.unit
                for b in category.labels if b != category.unit
                for c in category.labels if c != category.unit
                for d in category.labels for e in category.labels for f in category.labels
                for al in 1:N(a,b,e) for be in 1:N(e,c,d)
                for ga in 1:N(b,c,f) for de in 1:N(a,f,d))
            @test Set((key...,index...) for (key,block) in category.F for index in keys(block)) == keys_expected
            @test construct_cyclic_near_group_category(invariants;
                progress=_ -> error("observer unavailable")) == category
            complete = only(e for e in events if e.phase == "CUNTZ_F_COMPILER" && e.state == "RETURNED")
            @test complete.completed == complete.total == counts[2]
            @test count(e -> e.phase == "CUNTZ_INVARIANT_REPLAY" && e.state == "RETURNED",events) == 1
            @test all(!e.scientific_authority && !e.category_authority &&
                !e.execution_authority && !e.resume_authority && !e.standalone_authority for e in events)

            path = joinpath(directory,"$(invariants.source_branch).json")
            serialized = Any[]
            Verify.SpecIO.emit_matrix_spec(category.labels,category.unit,
                category.fusion,category.F,path; rblocks=category.R,
                ring=category.ring,cat=category.category,
                coordinate_advance=c -> push!(serialized,c))
            @test length(serialized) == counts[2]+1
            @test length(unique(serialized)) == length(serialized)
            @test last(serialized) == ("DOCUMENT_WRITE",)
            loaded = Verify._load_matrix_spec_envelope(path)
            @test loaded.data == (category.labels,category.unit,category.fusion,category.F,category.R)
            checked = Any[]
            @test Verify.verify_fusion_category_v2(path;progress=e -> push!(checked,e))[1] == :PROVED
            returned = only(e for e in checked if e.phase == "MATRIX_PENTAGON" && e.state == "RETURNED")
            @test returned.completed == returned.total == pentagons
            reemitted = joinpath(directory,"repeat.json")
            Verify.SpecIO.emit_matrix_spec(category.labels,category.unit,category.fusion,
                category.F,reemitted;ring=category.ring,cat=category.category)
            @test read(reemitted) == read(path)
            rm(reemitted)
        end
        a,b = categories[2:3]
        @test all(b.F[key][index] == conj(value) for (key,block) in a.F for (index,value) in block)
        wrong = deepcopy(a.F)
        key = first(sort(collect(keys(wrong))))
        index = first(sort(collect(keys(wrong[key]))))
        wrong[key][index] += 1
        path = joinpath(directory,"wrong.json")
        Verify.SpecIO.emit_matrix_spec(a.labels,a.unit,a.fusion,wrong,path)
        @test Verify.verify_fusion_category_v2(path)[1] == :DISPROVED
        delete!(wrong[key],index)
        Verify.SpecIO.emit_matrix_spec(a.labels,a.unit,a.fusion,wrong,path)
        @test Verify.verify_fusion_category_v2(path)[1] != :PROVED
    end

    @test_throws ErrorException construct_z3_plus_3_category(n1)
    @test_throws ErrorException construct_cyclic_near_group_category(n1;ring="")
    @test_throws ErrorException construct_cyclic_near_group_category(n1;category="")
    @test_throws ErrorException validate_cyclic_near_group_invariants(merge(n1,(delta=Float64(D),)))
    # The raw source-equation API is not a C*-category claim. Normal-gauge
    # construction additionally requires the canonical positive dimension.
    @test_throws r"positive dimension" Cuntz._construct_validated_cyclic_near_group_category(
        merge(n1,(delta=(Q(1)-sqrt(Q(5)))/2,)))
    bad = copy(primary.b); bad[1] += 1
    events = Any[]
    @test_throws ErrorException construct_cyclic_near_group_category(
        merge(primary,(b=bad,));progress=e -> push!(events,e))
    @test last(events).phase == "CUNTZ_INVARIANT_REPLAY" && last(events).state == "FAILED"
    @test !any(e.phase == "CUNTZ_F_COMPILER" for e in events)
end
println("cyclic_near_group_cuntz_category_test: PASS")
