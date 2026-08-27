#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))

using .Solve
using .CyclicNearGroupCuntzCategory
using SHA

const Cuntz = CyclicNearGroupCuntzCategory

alphabet_size = 6
generators = [Cuntz._generator(token) for token in 1:alphabet_size]
for left in 1:alphabet_size, right in 1:alphabet_size
    value = Cuntz._scalar_value(
        Cuntz._multiply(Cuntz._star(generators[left]), generators[right]),
        alphabet_size)
    value == (left == right ? Cuntz.Q(1) : Cuntz.Q(0)) ||
        error("Cuntz generator orthogonality changed")
end
range_sum = Cuntz._sum_elements(
    Cuntz._multiply(generator, Cuntz._star(generator))
    for generator in generators)
Cuntz._iszero_element(
    Cuntz._subtract(range_sum, Cuntz._one_element()), alphabet_size) ||
    error("complete Cuntz range sum changed")
partial_range_sum = Cuntz._sum_elements(
    Cuntz._multiply(generator, Cuntz._star(generator))
    for generator in generators[1:end - 1])
!Cuntz._iszero_element(
    Cuntz._subtract(partial_range_sum, Cuntz._one_element()),
    alphabet_size) || error("incomplete Cuntz range sum was accepted")

first_prefix = Cuntz._multiply(
    Cuntz._rank_one((1, 2), (3,)),
    Cuntz._rank_one((3, 4), (5,)))
Cuntz._iszero_element(Cuntz._subtract(
    first_prefix, Cuntz._rank_one((1, 2, 4), (5,))),
    alphabet_size) || error("Cuntz right-prefix reduction changed")
second_prefix = Cuntz._multiply(
    Cuntz._rank_one((1,), (2, 3)),
    Cuntz._rank_one((2,), (4,)))
Cuntz._iszero_element(Cuntz._subtract(
    second_prefix, Cuntz._rank_one((1,), (4, 3))),
    alphabet_size) || error("Cuntz left-prefix reduction changed")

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

primary_progress = Any[]
primary = construct_z3_plus_3_category(
    progress=event -> push!(primary_progress, event))
conjugate_category = construct_z3_plus_3_category(
    z3_plus_3_invariants(conjugate_system=true);
    category="Z3+3-Cuntz-exact-conjugate-gauge")

primary.labels == ["g0", "g1", "g2", "rho"] ||
    error("Z3+3 label order changed")
primary.maximum_multiplicity == 3 ||
    error("Z3+3 maximum multiplicity changed")
get(primary.fusion, ("rho", "rho", "rho"), 0) == 3 ||
    error("Z3+3 rho multiplicity changed")
all(get(primary.fusion, ("rho", "rho", "g$g"), 0) == 1
    for g in 0:2) || error("Z3+3 invertible rho-square sector changed")
isempty(primary.R) || error("fusion-only Z3+3 unexpectedly gained R data")
entry_counts(primary) == entry_counts(conjugate_category) == (19, 263, 0) ||
    error("Z3+3 N/F/R coordinate denominator changed")
expected_f_count(primary) == expected_f_count(conjugate_category) == 263 ||
    error("Z3+3 complete F-coordinate denominator changed")
[(event.phase, event.state, event.completed, event.total)
 for event in primary_progress] == [
    ("CUNTZ_INVARIANT_REPLAY", "STARTED", 0, 1),
    ("CUNTZ_INVARIANT_REPLAY", "RETURNED", 1, 1),
    ("CUNTZ_ENDOMORPHISM_REPLAY", "STARTED", 0, 88),
    ("CUNTZ_ENDOMORPHISM_REPLAY", "RETURNED", 88, 88),
    ("CUNTZ_FUSION_BASIS", "STARTED", 0, 64),
    ("CUNTZ_FUSION_BASIS", "RETURNED", 64, 64),
    ("CUNTZ_F_COMPILER", "STARTED", 0, 108),
    ("CUNTZ_F_COMPILER", "RETURNED", 108, 108),
] || error("Z3+3 compiler progress boundary changed")
all(
    event.scientific_authority === false &&
    event.execution_authority === false &&
    event.resume_authority === false &&
    event.standalone_authority === false
    for event in primary_progress) ||
    error("Z3+3 compiler progress gained authority")

invalid_invariants = z3_plus_3_invariants()
invalid_b = copy(invalid_invariants.b)
invalid_b[1] += 1
invalid_invariants = (; invalid_invariants..., b=invalid_b)
invalid_progress = Any[]
invalid_rejected = Ref(false)
try
    construct_z3_plus_3_category(
        invalid_invariants;
        progress=event -> push!(invalid_progress, event))
catch
    invalid_rejected[] = true
end
invalid_rejected[] || error("invalid Z3+3 invariants were accepted")
[(event.phase, event.state) for event in invalid_progress] == [
    ("CUNTZ_INVARIANT_REPLAY", "STARTED"),
    ("CUNTZ_INVARIANT_REPLAY", "FAILED"),
] || error("invalid Z3+3 progress did not fail at the invariant boundary")

for (base, block) in primary.F
    conjugate_block = get(conjugate_category.F, base, nothing)
    conjugate_block === nothing && error("conjugate F block is absent")
    keys(conjugate_block) == keys(block) ||
        error("conjugate F coordinate support changed")
    all(conjugate_block[key] == conj(value)
        for (key, value) in block) ||
        error("conjugate F values changed")
end

mktempdir() do directory
    observations = String[]
    cases = (
        (
            name="primary",
            category=primary,
            exact_bytes=(
                20520,
                "fff1aa6b47943bc0c03e1e60d1c56d8b5a5c7b6bc36726b176069deebc4fe5bc"),
        ),
        (
            name="conjugate",
            category=conjugate_category,
            exact_bytes=(
                20530,
                "2689d2a3b82af7405ab34af482cc6433b5cb34b5679c088b764339862f2db351"),
        ),
    )
    for case in cases
        name = case.name
        category = case.category
        path = joinpath(directory, "$name.spec.json")
        Solve.emit_matrix_spec(
            category.labels, category.unit, category.fusion,
            category.F, path;
            rblocks=category.R,
            ring=category.ring,
            cat=category.category)
        events = Any[]
        verdict = Solve.Verify.verify_fusion_category_v2(
            path; progress=event -> push!(events, event))
        verdict[1] == :PROVED ||
            error("$name Z3+3 failed the general matrix pentagon verifier")
        started = only(event for event in events
            if event.phase == "MATRIX_PENTAGON" && event.state == "STARTED")
        returned = only(event for event in events
            if event.phase == "MATRIX_PENTAGON" && event.state == "RETURNED")
        returned.completed == returned.total == started.total ||
            error("$name Z3+3 progress did not close")
        started.total == 5346 ||
            error("$name Z3+3 pentagon denominator changed")
        raw = read(path)
        (length(raw), bytes2hex(SHA.sha256(raw))) == case.exact_bytes ||
            error("$name Z3+3 canonical exact bytes changed")
        push!(observations,
            "$name:$(join(entry_counts(category), '/')):" *
            "$(length(raw)):$(bytes2hex(SHA.sha256(raw))):" *
            "$(started.total)")
    end

    replay_path = joinpath(directory, "primary-reemit.spec.json")
    Solve.emit_matrix_spec(
        primary.labels, primary.unit, primary.fusion,
        primary.F, replay_path;
        rblocks=primary.R,
        ring=primary.ring,
        cat=primary.category)
    read(replay_path) == read(joinpath(directory, "primary.spec.json")) ||
        error("Z3+3 canonical emission is not deterministic")

    mutated_F = deepcopy(primary.F)
    mutated_base = first(sort(collect(keys(mutated_F))))
    mutated_coordinate = first(sort(collect(keys(mutated_F[mutated_base]))))
    mutated_F[mutated_base][mutated_coordinate] += 1
    mutated_path = joinpath(directory, "mutated.spec.json")
    Solve.emit_matrix_spec(
        primary.labels, primary.unit, primary.fusion,
        mutated_F, mutated_path;
        rblocks=primary.R,
        ring=primary.ring,
        cat=primary.category)
    mutated_verdict = Solve.Verify.verify_fusion_category_v2(mutated_path)
    mutated_verdict[1] == :DISPROVED ||
        error("mutated Z3+3 F coordinate was not exactly disproved")

    println(
        "cyclic_near_group_cuntz_category_test: PASS ",
        join(observations, " "))
end
