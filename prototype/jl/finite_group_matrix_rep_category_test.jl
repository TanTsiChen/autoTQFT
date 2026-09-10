#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "FiniteGroupScalarRepCategory.jl"))

using .Solve
using .FiniteGroupScalarRepCategory
using SHA

function entry_counts(category)
    (
        length(category.fusion),
        sum(length(block) for block in values(category.F)),
        sum(length(block) for block in values(category.R)),
    )
end

function expected_matrix_entry_counts(category)
    labels = category.labels
    unit = category.unit
    nonunit = [label for label in labels if label != unit]
    Nv(a, b, c) = get(category.fusion, (a, b, c), 0)
    fcount = sum(
        Nv(a, b, e) * Nv(e, c, d) *
        Nv(b, c, f) * Nv(a, f, d)
        for a in nonunit, b in nonunit, c in nonunit,
            d in labels, e in labels, f in labels)
    rcount = sum(
        Nv(a, b, c) * Nv(b, a, c)
        for a in nonunit, b in nonunit, c in labels)
    fcount, rcount
end

function assert_near_group(category, invertibles, rho, coefficient)
    for left in invertibles, right in invertibles
        expected = left == category.unit ? right : nothing
        sum(get(category.fusion, (left, right, target), 0)
            for target in category.labels) == 1 ||
            error("invertible product is not simple")
        all(get(category.fusion, (left, right, target), 0) == 0
            for target in category.labels if target ∉ invertibles) ||
            error("invertible product left the invertible sector")
        expected === nothing ||
            get(category.fusion, (left, right, expected), 0) == 1 ||
            error("unit action changed")
    end
    for invertible in invertibles
        get(category.fusion, (invertible, rho, rho), 0) == 1 ||
            error("left near-group action changed")
        get(category.fusion, (rho, invertible, rho), 0) == 1 ||
            error("right near-group action changed")
        sum(get(category.fusion, (invertible, rho, target), 0)
            for target in category.labels) == 1 ||
            error("left near-group action gained another summand")
        sum(get(category.fusion, (rho, invertible, target), 0)
            for target in category.labels) == 1 ||
            error("right near-group action gained another summand")
    end
    for target in category.labels
        expected = target == rho ? coefficient : target in invertibles ? 1 : 0
        get(category.fusion, (rho, rho, target), 0) == expected ||
            error("near-group square changed at $target")
    end
end

function emit_category(category, path)
    Solve.emit_matrix_spec(
        category.labels, category.unit, category.fusion,
        category.F, path;
        rblocks = category.R,
        ring = category.ring,
        cat = category.category)
end

# Replay a reported counterexample directly, without support indexing or a
# contracted-prefix cache. A traversal change need not preserve the first
# failing coordinate, but that coordinate must still be an exact failure.
function direct_pentagon_sides(category, F, coordinate)
    a,b,c,d,e,f,g,k,l,m1,m2,m3,n1,r1,r2 = coordinate
    N(a,b,c) = get(category.fusion,(a,b,c),0)
    zero,one = Solve.Verify.QQb(0),Solve.Verify.QQb(1)
    function entry(a,b,c,d,e,f,al,be,ga,de)
        a==category.unit && return (e==b && f==d && be==ga) ? one : zero
        b==category.unit && return (e==a && f==c && be==de) ? one : zero
        c==category.unit && return (e==d && f==b && al==de) ? one : zero
        F[(a,b,c,d,e,f)][(al,be,ga,de)]
    end
    lhs = sum((entry(f,c,d,e,g,l,m2,m3,n1,n2) *
        entry(a,b,l,e,f,k,m1,n2,r1,r2) for n2 in 1:N(f,l,e));init=zero)
    rhs = sum((entry(a,b,c,g,f,h,m1,m2,s1,s2) *
        entry(a,h,d,e,g,k,s2,m3,t1,r2) *
        entry(b,c,d,k,h,l,s1,t1,n1,r1)
        for h in category.labels for s1 in 1:N(b,c,h)
        for s2 in 1:N(a,h,g) for t1 in 1:N(h,d,k));init=zero)
    lhs,rhs
end

a4 = construct_matrix_category(
    a4_irreducibles();
    ring = "Rep(A4)-fusion-ring",
    category = "Rep(A4)-independent-exact-CG-gauge")
a4.labels == ["1", "1p", "1pp", "3"] ||
    error("A4 label order changed")
entry_counts(a4) == (19, 123, 15) ||
    error("A4 N/F/R entry denominator changed")
a4.maximum_multiplicity == 2 ||
    error("A4 maximum multiplicity changed")
expected_matrix_entry_counts(a4) == (123, 15) ||
    error("A4 complete-coordinate denominator changed")
assert_near_group(a4, ["1", "1p", "1pp"], "3", 2)

aff5 = construct_matrix_category(
    affine_prime_irreducibles(5);
    ring = "Rep(Aff1(F5))-fusion-ring",
    category = "Rep(Aff1(F5))-independent-exact-CG-gauge")
aff5.labels == ["x0", "x1", "x2", "x3", "rho"] ||
    error("Aff1(F5) label order changed")
entry_counts(aff5) == (29, 376, 28) ||
    error("Aff1(F5) N/F/R entry denominator changed")
aff5.maximum_multiplicity == 3 ||
    error("Aff1(F5) maximum multiplicity changed")
expected_matrix_entry_counts(aff5) == (376, 28) ||
    error("Aff1(F5) complete-coordinate denominator changed")
assert_near_group(aff5, ["x0", "x1", "x2", "x3"], "rho", 3)

scalar_control = construct_scalar_category(dihedral_irreducibles(3))
(length(scalar_control.fusion), length(scalar_control.F),
 length(scalar_control.R)) == (11, 24, 6) ||
    error("multiplicity-free scalar control changed")

mktempdir() do directory
    a4_path = joinpath(directory, "a4.spec.json")
    a4_replay_path = joinpath(directory, "a4-replay.spec.json")
    aff5_path = joinpath(directory, "aff5.spec.json")
    emit_category(a4, a4_path)
    emit_category(a4, a4_replay_path)
    emit_category(aff5, aff5_path)
    a4_raw = read(a4_path)
    a4_raw == read(a4_replay_path) ||
        error("A4 canonical emission is not deterministic")
    (length(a4_raw), bytes2hex(SHA.sha256(a4_raw))) == (
        7044,
        "af60573ebb6160f5517f531cad8cd9cd2a83af61e24114828727d8200747df36",
    ) || error("A4 canonical exact bytes changed")
    aff5_raw = read(aff5_path)
    (length(aff5_raw), bytes2hex(SHA.sha256(aff5_raw))) == (
        23707,
        "ed4d214edb94a641b55a0388d0a6bb1066e40522b087869bcebcec5a088eb666",
    ) || error("Aff1(F5) canonical exact bytes changed")

    events = Any[]
    verification = Solve.Verify.verify_braided_v2(
        a4_path; progress = event -> push!(events, event))
    verification[1] == :PROVED ||
        error("independently generated A4 failed the general matrix verifier")
    starts = [(event.phase, event.total) for event in events
              if event.state == "STARTED"]
    returns = [(event.phase, event.completed, event.total) for event in events
               if event.state == "RETURNED"]
    starts == [
        ("EXACT_SPEC_VALUE_RECONSTRUCTION", 138),
        ("MATRIX_ASSOCIATOR_INVERTIBILITY", 94),
        ("MATRIX_PENTAGON", 1846),
        ("MATRIX_HEXAGON", 356),
    ] || error("A4 matrix progress denominator changed")
    length(returns) == 4 || error("A4 matrix progress phase count changed")
    all(returns[index] ==
        (starts[index][1], starts[index][2], starts[index][2])
        for index in eachindex(starts)) ||
        error("A4 matrix progress did not close")
    any(event.phase == "MATRIX_ASSOCIATOR_INVERTIBILITY" &&
        event.state == "OBSERVED" &&
        event.orientation == "matrix-block-start" &&
        event.block_dimension > 0 for event in events) ||
        error("A4 associator block-start progress is absent")
    pentagon_returned = only(event for event in events
        if event.phase == "MATRIX_PENTAGON" && event.state == "RETURNED")
    all(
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
            :residual_cache_saturated)) ||
        error("A4 pentagon unexpectedly entered token-residual replay")
    all(
        event.scientific_authority === false &&
        event.execution_authority === false &&
        event.resume_authority === false &&
        event.standalone_authority === false
        for event in events) ||
        error("matrix progress event gained authority")

    mutated_F = deepcopy(a4.F)
    mutated_base = ("1pp", "1pp", "1pp", "1", "1p", "1p")
    mutated_coordinate = (1, 1, 1, 1)
    mutated_F[mutated_base][mutated_coordinate] == Solve.Verify.QQb(1) ||
        error("A4 fixed mutation control changed")
    mutated_F[mutated_base][mutated_coordinate] += 1
    mutated_path = joinpath(directory, "a4-mutated.spec.json")
    Solve.emit_matrix_spec(
        a4.labels, a4.unit, a4.fusion, mutated_F, mutated_path;
        rblocks = a4.R, ring = a4.ring, cat = a4.category)
    mutated_events = Any[]
    mutated_verdict = Solve.Verify.verify_fusion_category_v2(
        mutated_path; progress = event -> push!(mutated_events, event))
    mutated_verdict == (
        :DISPROVED,
        "pentagon (1p,1p,1pp,1pp,1,1pp | 1p,1pp,1p) " *
        "idx (1,1,1;1,1,1)",
    ) || error("A4 matrix first-failure verdict changed")
    failed = only(event for event in mutated_events
        if event.phase == "MATRIX_PENTAGON" && event.state == "FAILED")
    failed.coordinate == (
        "1p", "1p", "1pp", "1pp", "1",
        "1pp", "1p", "1pp", "1p", 1, 1, 1, 1, 1, 1,
    ) || error("A4 matrix first-failure coordinate changed")
    failed.completed == 210 ||
        error("A4 matrix first-failure completed count changed")

    # Scaling a whole nonunit associator keeps it invertible but breaks its
    # compatibility with other associators. Exercise multiplicity-bearing
    # failures, without treating one historical traversal as an authority.
    scaled_F = deepcopy(a4.F)
    for (key,block) in scaled_F
        key[1:4] == ("3","3","3","3") || continue
        for index in keys(block)
            block[index] *= 2
        end
    end
    scaled_path = joinpath(directory,"a4-scaled.spec.json")
    Solve.emit_matrix_spec(a4.labels,a4.unit,a4.fusion,scaled_F,scaled_path)
    scaled_events = Any[]
    scaled_verdict = Solve.Verify.verify_fusion_category_v2(scaled_path;
        progress=event -> push!(scaled_events,event))
    scaled_verdict[1] == :DISPROVED || error("scaled associator was accepted")
    scaled_failure = only(event for event in scaled_events if
        event.phase == "MATRIX_PENTAGON" && event.state == "FAILED")
    lhs,rhs = direct_pentagon_sides(a4,scaled_F,scaled_failure.coordinate)
    lhs != rhs || error("reported matrix counterexample is not an exact failure")
    0 <= scaled_failure.completed < scaled_failure.total == 1846 ||
        error("matrix failure progress lost its complete denominator")
    Solve.Verify.verify_fusion_category_v2(scaled_path;
        progress=_ -> error("intentional observer failure")) == scaled_verdict ||
        error("observer failure changed a matrix counterexample")

    incomplete_F = deepcopy(a4.F)
    incomplete_base = ("3", "3", "3", "3", "3", "3")
    incomplete_coordinate = (1, 1, 1, 1)
    length(incomplete_F[incomplete_base]) == 16 ||
        error("A4 incomplete-coordinate control block changed")
    delete!(incomplete_F[incomplete_base], incomplete_coordinate)
    incomplete_path = joinpath(directory, "a4-incomplete.spec.json")
    Solve.emit_matrix_spec(
        a4.labels, a4.unit, a4.fusion, incomplete_F, incomplete_path;
        rblocks = a4.R, ring = a4.ring, cat = a4.category)
    incomplete_verdict =
        Solve.Verify.verify_fusion_category_v2(incomplete_path)
    incomplete_verdict == (
        :INPUT_INCOMPLETE,
        "missing F entry (3|3|3|3|3|3|1|1|1|1)",
    ) || error(
        "A4 incomplete F coordinate boundary changed: " *
        repr(incomplete_verdict))

    println(
        "finite_group_matrix_rep_category_test: PASS ",
        "A4=", join(entry_counts(a4), '/'),
        " A4_bytes=", length(a4_raw),
        " A4_sha256=", bytes2hex(SHA.sha256(a4_raw)),
        " A4_progress=", join(["$(phase):$total" for
            (phase, total) in starts], ','),
        " Aff1F5=", join(entry_counts(aff5), '/'),
        " Aff1F5_bytes=", length(aff5_raw),
        " Aff1F5_sha256=", bytes2hex(SHA.sha256(aff5_raw)))
end
