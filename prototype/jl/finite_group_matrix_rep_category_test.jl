#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "Solve.jl"))

using .Solve
using SHA

# Python produces untrusted complete specs; these checks still use the native
# verifier, emitter and literal counterexample replay, not constructor verdicts.
function representation_input(kind, parameter, name)
    mktempdir() do directory
        file = joinpath(directory, "input.spec.json")
        python = get(ENV, "AUTOTQFT_PYTHON", "python3")
        command = `$python -B -m autotqft.completion.representations $kind $file --name $name`
        parameter === nothing || (command = `$command --parameter $parameter`)
        run(pipeline(addenv(command,
            "PYTHONPATH" => normpath(joinpath(@__DIR__, "..")),
            "PYTHONDONTWRITEBYTECODE" => "1"), stdout=devnull))
        document = Solve.Verify.load_spec_document(file)
        labels,unit,N,F,R = document["indexing"] == "scalar@v1" ?
            Solve.Verify.load_spec(file) : Solve.Verify.load_spec_v2(file)
        (labels=labels, unit=unit, fusion=N, F=F, R=R,
         ring=document["ring"], category=document["cat"],
         maximum_multiplicity=maximum(values(N)))
    end
end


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

a4 = representation_input("a4", nothing, "Rep(A4)")
a4.labels == ["1", "1p", "1pp", "3"] ||
    error("A4 label order changed")
entry_counts(a4) == (19, 123, 15) ||
    error("A4 N/F/R entry denominator changed")
a4.maximum_multiplicity == 2 ||
    error("A4 maximum multiplicity changed")
expected_matrix_entry_counts(a4) == (123, 15) ||
    error("A4 complete-coordinate denominator changed")
assert_near_group(a4, ["1", "1p", "1pp"], "3", 2)

aff5 = representation_input("affine", 5, "Rep(Aff1(F5))")
aff5.labels == ["x0", "x1", "x2", "x3", "rho"] ||
    error("Aff1(F5) label order changed")
entry_counts(aff5) == (29, 376, 28) ||
    error("Aff1(F5) N/F/R entry denominator changed")
aff5.maximum_multiplicity == 3 ||
    error("Aff1(F5) maximum multiplicity changed")
expected_matrix_entry_counts(aff5) == (376, 28) ||
    error("Aff1(F5) complete-coordinate denominator changed")
assert_near_group(aff5, ["x0", "x1", "x2", "x3"], "rho", 3)

scalar_control = representation_input("dihedral", 3, "Rep(D6)")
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
    Solve.Verify.load_spec_v2(aff5_path) ==
        (aff5.labels,aff5.unit,aff5.fusion,aff5.F,aff5.R) ||
        error("Aff1(F5) complete exact emitter round trip changed")
    Solve.Verify.verify_braided_v2(aff5_path)[1] == :PROVED ||
        error("Aff1(F5) charge-orbit presentation failed full verification")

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

cases = [
    (
        name = "Rep(D6)",
        family = ("dihedral",3),
        labels = ["1", "e", "r1"],
        counts = (11, 24, 6),
        equations = (683, 258),
        dual_pair = ("e", "e"),
        fusion_sha256 =
            "f917105a91f10a19711ab8f411684af7cafec823dbef8478964b6eab6e8bc083",
        spec_bytes_sha256 = (
            1321,
            "8b4c8efc5ca15382938ae069a7465bd33cbba22051844c9d432807bb2a03a7b0"),
    ),
    (
        name = "Rep(D20)",
        family = ("dihedral",10),
        labels = ["x00", "x01", "x10", "x11",
                  "r1", "r2", "r3", "r4"],
        counts = (88, 991, 73),
        equations = (149312, 16640),
        dual_pair = ("x01", "x01"),
        fusion_sha256 =
            "23f3b5e13a6b0ec69ccd77a1d43e3e19220ba54740ae4ca7b210b1a140c93597",
        spec_bytes_sha256 = (
            39346,
            "a5336bc23f2743cb64bcf3f003a10669ac5b37edba6e9f65b90af5991d4c2fb0"),
    ),
    (
        name = "Rep(D26)",
        family = ("dihedral",13),
        labels = ["1", "e", "r1", "r2", "r3", "r4", "r5", "r6"],
        counts = (106, 1399, 91),
        equations = (289598, 23648),
        dual_pair = ("e", "e"),
        fusion_sha256 =
            "0f2c9c68e88d30cf527b05b34f13b636b960412e7d7a58388ce1dac137ff3c25",
        spec_bytes_sha256 = (
            51468,
            "0fc65862677caae82b806b68e131c0993867123480ff1e64005ddcb4e683899f"),
    ),
    (
        name = "Rep(Dic5)",
        family = ("dicyclic",5),
        labels = ["x0", "x1", "x2", "x3", "r1", "r2", "r3", "r4"],
        counts = (88, 991, 73),
        equations = (149312, 16640),
        dual_pair = ("x1", "x3"),
        fusion_sha256 =
            "7dfb011e322b566e3e72ac56e6853be74f2271eb7ff0b16206b9ea29b2f34260",
        spec_bytes_sha256 = (
            49756,
            "4fecc0aaacc2781e13811ce30448bedb692c16debc08cbdccf5943ef36a4b9c7"),
    ),
]

observations = String[]
mktempdir() do directory
    for case in cases
        category = representation_input(case.family..., case.name)
        category.labels == case.labels ||
            error("$(case.name) label order changed")
        (length(category.fusion), length(category.F), length(category.R)) ==
            case.counts || error("$(case.name) N/F/R denominator changed")
        all(multiplicity == 1 for multiplicity in values(category.fusion)) ||
            error("$(case.name) scalar construction gained multiplicity")
        fusion_rows = [Any[a, b, c, multiplicity]
            for ((a, b, c), multiplicity) in
                sort(collect(category.fusion); by = pair -> pair[1])]
        bytes2hex(SHA.sha256(codeunits(Solve.canonical_json(fusion_rows)))) ==
            case.fusion_sha256 ||
            error("$(case.name) exact fusion rows changed")
        get(category.fusion, (
            case.dual_pair[1], case.dual_pair[2], category.unit), 0) == 1 ||
            error("$(case.name) exact dual pair changed")

        path = joinpath(directory, case.name * ".spec.json")
        Solve.emit_spec(
            category.labels, category.unit, category.fusion,
            category.F, path;
            rtab = category.R,
            ring = category.ring,
            cat = category.category)
        raw = read(path)
        (length(raw), bytes2hex(SHA.sha256(raw))) ==
            case.spec_bytes_sha256 ||
            error("$(case.name) exact N/F/R bytes changed")
        events = Any[]
        verification = Solve.Verify.verify_closed_scalar_object(
            path; progress = event -> push!(events, event))
        verification.fusion[1] == :PROVED ||
            error("$(case.name) failed the general pentagon verifier")
        verification.braided !== nothing &&
            verification.braided[1] == :PROVED ||
            error("$(case.name) failed the general hexagon verifier")
        verification.classification[1] == :symmetric ||
            error("$(case.name) did not classify as symmetric")
        starts = [(event.phase, event.total) for event in events
                  if event.state == "STARTED"]
        returns = [(event.phase, event.completed, event.total) for event in events
                   if event.state == "RETURNED"]
        classification_denominators = [
            ("MODULAR_CLASSIFICATION_PERRON_ROOTS",
             length(category.labels)),
            ("MODULAR_CLASSIFICATION_NORMS", 1),
            ("MODULAR_CLASSIFICATION_MUGER_CENTER", 1),
            ("MODULAR_CLASSIFICATION_CANONICAL_TWISTS", 1),
            ("MODULAR_CLASSIFICATION_TWIST_ORDERS", 1),
            ("MODULAR_CLASSIFICATION_TOTAL_DIMENSION", 1),
            ("MODULAR_CLASSIFICATION_MODULAR_DATA", 1),
            ("MODULAR_CLASSIFICATION_TWIST_PHASES", 1),
            ("MODULAR_CLASSIFICATION_S_DETERMINANT", 1),
        ]
        starts == vcat([
            ("EXACT_SPEC_VALUE_RECONSTRUCTION",
             case.counts[2] + case.counts[3]),
            ("SCALAR_PENTAGON", case.equations[1]),
            ("SCALAR_HEXAGON", case.equations[2]),
        ], classification_denominators) ||
            error("$(case.name) progress denominator changed")
        returns == vcat([
            ("EXACT_SPEC_VALUE_RECONSTRUCTION",
             case.counts[2] + case.counts[3],
             case.counts[2] + case.counts[3]),
            ("SCALAR_PENTAGON", case.equations[1], case.equations[1]),
            ("SCALAR_HEXAGON", case.equations[2], case.equations[2]),
        ], [(phase, total, total)
            for (phase, total) in classification_denominators]) ||
            error("$(case.name) progress closure changed")
        push!(observations,
            "$(case.name):$(join(case.counts, '/'))")
    end
    for n in (2,4)
        category = representation_input("dicyclic", n, "Rep(Dic$n)")
        path = joinpath(directory,"dic$n.spec.json")
        Solve.emit_spec(category.labels,category.unit,category.fusion,category.F,path;
            rtab=category.R,ring=category.ring,cat=category.category)
        verdict = Solve.Verify.verify_closed_scalar_object(path)
        verdict.fusion[1] == :PROVED && verdict.braided[1] == :PROVED &&
            verdict.classification[1] == :symmetric || error("complete even dicyclic category")
        push!(observations,"Dic$n:complete-symmetric")
    end
end

print(
    "finite_group_rep_scalar_checks: PASS ",
    join(observations, " "), " all_pentagon_hexagon=symmetric\n")
