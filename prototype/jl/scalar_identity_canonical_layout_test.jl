#!/usr/bin/env julia

# Exactness of the pruned based-ring canonical layout.
#
# The pruned `_canonical_based_ring_layout` must return the same payload as
# the exhaustive `_canonical_based_ring_layout_exhaustive` (the true
# lexicographic minimum over the unit/duality layout space and the number of
# relabelings attaining it), its `automorphism_order` must equal the order
# of the based-ring automorphism group computed independently by
# `_ring_automorphisms`, and the rank-16 group ring of Z2^4 must finish.

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))

using .SpecIO
using .ScalarIdentity

# Independent exhaustive reference, outside the ordinary identity kernel.
function _exact_permutations(values::Vector{T}) where {T}
    isempty(values) && return [T[]]
    permutations = Vector{Vector{T}}()
    for index in eachindex(values)
        rest = T[
            values[other]
            for other in eachindex(values)
            if other != index]
        for tail in _exact_permutations(rest)
            push!(permutations, vcat(T[values[index]], tail))
        end
    end
    permutations
end

function _canonical_based_ring_layout_exhaustive(labels, unit, Nrows)
    labels isa AbstractVector &&
        all(label isa AbstractString for label in labels) &&
        unit isa AbstractString ||
        error("based-ring labels and unit must be strings")
    labels = String.(labels)
    unit = String(unit)
    !isempty(labels) && length(Set(labels)) == length(labels) &&
        unit in labels ||
        error("invalid based-ring identity labels/unit")
    coefficients = Dict{Tuple{String,String,String},BigInt}()
    for row in Nrows
        row isa AbstractVector && length(row) == 4 ||
            error("malformed sparse fusion row")
        all(row[index] isa AbstractString for index in 1:3) ||
            error("fusion-row labels must be strings")
        a, b, c = String(row[1]), String(row[2]), String(row[3])
        a in labels && b in labels && c in labels ||
            error("fusion row uses an unknown label")
        row[4] isa Integer && !(row[4] isa Bool) ||
            error("fusion coefficient is not an exact integer")
        value = BigInt(row[4])
        value > 0 ||
            error("sparse fusion coefficient must be positive")
        key = (a, b, c)
        haskey(coefficients, key) &&
            error("duplicate sparse fusion coefficient")
        coefficients[key] = value
    end
    coefficient(a, b, c) =
        get(coefficients, (a, b, c), BigInt(0))
    for a in labels, b in labels
        coefficient(unit, a, b) == (a == b ? 1 : 0) ||
            error("left-unit fusion rows are invalid")
        coefficient(a, unit, b) == (a == b ? 1 : 0) ||
            error("right-unit fusion rows are invalid")
    end
    dual = Dict{String,String}()
    for a in labels
        partners = String[
            b for b in labels
            if coefficient(a, b, unit) == 1]
        length(partners) == 1 &&
            all(coefficient(a, b, unit) in (0, 1) for b in labels) ||
            error("fusion-unit pairing does not define a simple dual")
        dual[a] = only(partners)
    end
    dual[unit] == unit &&
        all(dual[dual[a]] == a for a in labels) ||
        error("fusion-unit pairing is not an involution")

    nonunit = String[label for label in labels if label != unit]
    source_position = Dict(
        label => index
        for (index, label) in enumerate(labels))
    self_dual = String[
        label for label in nonunit if dual[label] == label]
    dual_pairs = Tuple{String,String}[
        (label, dual[label])
        for label in nonunit
        if source_position[label] < source_position[dual[label]]]
    length(self_dual) + 2length(dual_pairs) == length(nonunit) ||
        error("dual-orbit partition is incomplete")

    rank = length(labels)
    target_self_dual = collect(2:(1 + length(self_dual)))
    first_pair = 2 + length(self_dual)
    target_pairs = Tuple{Int,Int}[
        (first_pair + 2index, first_pair + 2index + 1)
        for index in 0:(length(dual_pairs) - 1)]
    best_vector = nothing
    best_inverse = nothing
    automorphism_order = 0
    for self_targets in _exact_permutations(target_self_dual)
        for pair_order in
                _exact_permutations(collect(1:length(target_pairs)))
            for orientation in 0:(2^length(dual_pairs) - 1)
                source_to_target = Dict{String,Int}(unit => 1)
                for (source, target) in zip(
                        self_dual, self_targets)
                    source_to_target[source] = target
                end
                for (index, (left, right)) in enumerate(dual_pairs)
                    target_left, target_right =
                        target_pairs[pair_order[index]]
                    if ((orientation >> (index - 1)) & 1) == 1
                        target_left, target_right =
                            target_right, target_left
                    end
                    source_to_target[left] = target_left
                    source_to_target[right] = target_right
                end
                length(source_to_target) == rank ||
                    error("canonical relabeling is incomplete")
                inverse = fill("", rank)
                for (source, target) in source_to_target
                    inverse[target] = source
                end
                vector = BigInt[
                    coefficient(inverse[a], inverse[b], inverse[c])
                    for a in 2:rank for b in 2:rank for c in 2:rank]
                if best_vector === nothing ||
                        Tuple(vector) < Tuple(best_vector)
                    best_vector = vector
                    best_inverse = inverse
                    automorphism_order = 1
                elseif vector == best_vector
                    automorphism_order += 1
                end
            end
        end
    end
    best_vector === nothing &&
        error("based-ring canonicalization found no relabeling")
    inverse = best_inverse::Vector{String}
    source_to_canonical = Dict(
        source => target
        for (target, source) in enumerate(inverse))
    canonical_rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = coefficient(inverse[a], inverse[b], inverse[c])
        iszero(value) ||
            push!(canonical_rows, Any[
                string(a), string(b), string(c), value])
    end
    payload = Dict{String,Any}(
        "schema" => ScalarIdentity.BASED_RING_KEY_SCHEMA,
        "canonicalization" => ScalarIdentity.BASED_RING_CANONICALIZATION,
        "rank" => rank,
        "labels" => string.(1:rank),
        "unit" => "1",
        "dual_pair_count" => length(dual_pairs),
        "dual" => String[
            string(source_to_canonical[dual[inverse[target]]])
            for target in 1:rank],
        "canonical_cell_vector" => best_vector,
        "automorphism_order" => automorphism_order,
        "N" => canonical_rows,
    )
    (
        payload = payload,
        canonical_to_source = copy(inverse),
    )
end

# Independent backtracking oracle, retained outside the production kernel.
function _ring_automorphisms(labels, unit, Nd)
    multiplicity(a, b, c) = get(Nd, (a, b, c), 0)
    signatures = Dict(
        a => (
            a == unit,
            sort([
                multiplicity(a, b, c)
                for b in labels for c in labels]),
            sort([
                multiplicity(b, a, c)
                for b in labels for c in labels]))
        for a in labels)
    automorphisms = Vector{Dict{String,String}}()
    function visit(
            permutation::Dict{String,String}, remaining::Vector{String})
        if isempty(remaining)
            all(
                multiplicity(a, b, c) ==
                    multiplicity(
                        permutation[a], permutation[b], permutation[c])
                for a in labels for b in labels for c in labels) &&
                push!(automorphisms, copy(permutation))
            return
        end
        source = first(remaining)
        for target in labels
            target in values(permutation) && continue
            signatures[source] == signatures[target] || continue
            permutation[source] = target
            assigned = collect(keys(permutation))
            consistent = all(
                multiplicity(a, b, c) ==
                    multiplicity(
                        permutation[a], permutation[b], permutation[c])
                for a in assigned for b in assigned for c in assigned)
            consistent && visit(permutation, remaining[2:end])
            delete!(permutation, source)
        end
    end
    visit(
        Dict(unit => unit),
        String[label for label in labels if label != unit])
    automorphisms
end

const PAYLOAD_FIELDS = (
    "schema", "canonicalization", "rank", "labels", "unit",
    "dual_pair_count", "dual", "canonical_cell_vector",
    "automorphism_order", "N")

function fusion_rows(multiplicities)
    Any[
        Any[a, b, c, value]
        for ((a, b, c), value) in multiplicities
        if value > 0]
end

function coefficient_dict(rows)
    Dict{Tuple{String,String,String},BigInt}(
        (String(row[1]), String(row[2]), String(row[3])) => BigInt(row[4])
        for row in rows)
end

"""Group ring of the abelian group Z_{orders[1]} x ... x Z_{orders[end]}."""
function abelian_group_ring(orders)
    elements = vec(collect(Iterators.product(
        (0:(order - 1) for order in orders)...)))
    label(element) = join(string.(element), ",")
    labels = String[label(element) for element in elements]
    unit = label(ntuple(_ -> 0, length(orders)))
    multiplicities = Dict{Tuple{String,String,String},Int}()
    for a in elements, b in elements
        c = ntuple(i -> mod(a[i] + b[i], orders[i]), length(orders))
        multiplicities[(label(a), label(b), label(c))] = 1
    end
    labels, unit, multiplicities
end

"""Group ring of the permutation group generated by `generators`
(permutations as vectors, composed as `(p ∘ q)[i] = p[q[i]]`)."""
function permutation_group_ring(generators)
    degree = length(first(generators))
    identity = collect(1:degree)
    elements = [identity]
    queue = [identity]
    while !isempty(queue)
        p = popfirst!(queue)
        for q in generators
            r = [p[q[i]] for i in 1:degree]
            r in elements && continue
            push!(elements, r)
            push!(queue, r)
        end
    end
    label(p) = join(string.(p), "")
    labels = String[label(p) for p in elements]
    multiplicities = Dict{Tuple{String,String,String},Int}()
    for p in elements, q in elements
        multiplicities[(label(p), label(q), label([p[q[i]] for i in 1:degree]))] = 1
    end
    labels, label(identity), multiplicities
end

"""Group ring of the quaternion group Q8 (units of the quaternions)."""
function quaternion_group_ring()
    elements = [
        (s * e[1], s * e[2], s * e[3], s * e[4])
        for e in ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
        for s in (1, -1)]
    function multiply(p, q)
        a1, b1, c1, d1 = p
        a2, b2, c2, d2 = q
        (a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2,
         a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2,
         a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2,
         a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2)
    end
    label(e) = join(string.(e), ",")
    labels = String[label(e) for e in elements]
    multiplicities = Dict{Tuple{String,String,String},Int}()
    for p in elements, q in elements
        multiplicities[(label(p), label(q), label(multiply(p, q)))] = 1
    end
    labels, label((1, 0, 0, 0)), multiplicities
end

function ring_from_products(labels, unit, products)
    multiplicities = Dict{Tuple{String,String,String},Int}()
    for a in labels
        multiplicities[(unit, a, a)] = 1
        multiplicities[(a, unit, a)] = 1
    end
    for ((a, b), terms) in products
        for (c, value) in terms
            multiplicities[(a, b, c)] = value
        end
    end
    labels, unit, multiplicities
end

fibonacci_ring() = ring_from_products(
    ["1", "t"], "1", Dict(("t", "t") => Dict("1" => 1, "t" => 1)))

ising_ring() = ring_from_products(
    ["1", "s", "p"], "1", Dict(
        ("s", "s") => Dict("1" => 1, "p" => 1),
        ("s", "p") => Dict("s" => 1),
        ("p", "s") => Dict("s" => 1),
        ("p", "p") => Dict("1" => 1)))

function tambara_yamagami_ring(orders)
    group_labels, unit, group_multiplicities = abelian_group_ring(orders)
    labels = vcat(group_labels, ["m"])
    multiplicities = Dict{Tuple{String,String,String},Int}(
        group_multiplicities)
    for g in group_labels
        multiplicities[(g, "m", "m")] = 1
        multiplicities[("m", g, "m")] = 1
        multiplicities[("m", "m", g)] = 1
    end
    labels, unit, multiplicities
end

rep_s3_ring() = ring_from_products(
    ["1", "s", "r"], "1", Dict(
        ("s", "s") => Dict("1" => 1),
        ("s", "r") => Dict("r" => 1),
        ("r", "s") => Dict("r" => 1),
        ("r", "r") => Dict("1" => 1, "s" => 1, "r" => 1)))

# Rep(A4): the two non-trivial characters form a dual pair and the
# three-dimensional representation has multiplicity 2 in its square.
rep_a4_ring() = ring_from_products(
    ["1", "w", "wb", "r"], "1", Dict(
        ("w", "w") => Dict("wb" => 1),
        ("w", "wb") => Dict("1" => 1),
        ("wb", "w") => Dict("1" => 1),
        ("wb", "wb") => Dict("w" => 1),
        ("w", "r") => Dict("r" => 1),
        ("r", "w") => Dict("r" => 1),
        ("wb", "r") => Dict("r" => 1),
        ("r", "wb") => Dict("r" => 1),
        ("r", "r") => Dict("1" => 1, "w" => 1, "wb" => 1, "r" => 2)))

function shuffled_presentation(labels, unit, multiplicities, seed)
    # Deterministic label shuffle without a random dependency.
    order = collect(1:length(labels))
    state = seed
    for i in length(order):-1:2
        state = mod(state * 1103515245 + 12345, 2^31)
        j = mod(state, i) + 1
        order[i], order[j] = order[j], order[i]
    end
    labels[order], unit, multiplicities
end

function assert_payload_equal(name, pruned, exhaustive)
    for field in PAYLOAD_FIELDS
        pruned[field] == exhaustive[field] || error(
            "$(name): field $(field) differs between pruned and " *
            "exhaustive layouts: $(pruned[field]) vs $(exhaustive[field])")
    end
    Set(keys(pruned)) == Set(keys(exhaustive)) == Set(PAYLOAD_FIELDS) ||
        error("$(name): payload field sets differ")
end

function check_case(name, labels, unit, multiplicities)
    rows = fusion_rows(multiplicities)
    pruned = ScalarIdentity._canonical_based_ring_layout(labels, unit, rows)
    exhaustive = _canonical_based_ring_layout_exhaustive(
        labels, unit, rows)
    assert_payload_equal(name, pruned.payload, exhaustive.payload)
    automorphisms = _ring_automorphisms(
        labels, unit, coefficient_dict(rows))
    pruned.payload["automorphism_order"] == length(automorphisms) || error(
        "$(name): automorphism_order $(pruned.payload["automorphism_order"])" *
        " != |Aut| $(length(automorphisms))")
    # The automorphism group found by the layout search must be the same
    # set as the one found by `_ring_automorphisms`.
    domain = ScalarIdentity._based_ring_layout_domain(labels, unit, rows)
    layout_automorphisms, _ =
        ScalarIdentity._based_ring_layout_automorphisms(domain)
    layout_set = Set(
        Dict(domain.labels[l] => domain.labels[automorphism[l]]
             for l in 1:domain.rank)
        for automorphism in layout_automorphisms)
    layout_set == Set(automorphisms) ||
        error("$(name): automorphism groups differ")
    # canonical_to_source must be a minimizer: relabeling the source
    # through it reproduces the canonical rows.
    source_to_canonical = Dict(
        source => string(target)
        for (target, source) in enumerate(pruned.canonical_to_source))
    expected_action = sort!([
        [parse(Int, source_to_canonical[sigma[source]])
         for source in pruned.canonical_to_source]
        for sigma in automorphisms]; by=Tuple)
    pruned.canonical_automorphisms == expected_action ||
        error("$(name): conjugated complete action differs from independent Aut(N)")
    canonical_dict = coefficient_dict(pruned.payload["N"])
    relabeled = Dict{Tuple{String,String,String},BigInt}(
        (source_to_canonical[a], source_to_canonical[b],
         source_to_canonical[c]) => BigInt(value)
        for ((a, b, c), value) in multiplicities if value > 0)
    relabeled == canonical_dict ||
        error("$(name): canonical_to_source is not a minimizer")
    # Label-order independence of the canonical payload.
    for seed in (7, 91)
        shuffled = shuffled_presentation(labels, unit, multiplicities, seed)
        shuffled_pruned = ScalarIdentity._canonical_based_ring_layout(
            shuffled[1], shuffled[2], fusion_rows(shuffled[3]))
        assert_payload_equal(
            "$(name) shuffled $(seed)", shuffled_pruned.payload,
            exhaustive.payload)
        shuffled_pruned.canonical_automorphisms == expected_action ||
            error("$(name): canonical action depends on source labels/order")
    end
    println(
        "  $(name): rank=$(length(labels)) " *
        "pairs=$(pruned.payload["dual_pair_count"]) " *
        "aut=$(pruned.payload["automorphism_order"]) " *
        "nodes=$(pruned.search_nodes) pruned==exhaustive")
    pruned
end

cases = Any[
    ("Z2", abelian_group_ring((2,))),
    ("Z3", abelian_group_ring((3,))),
    ("Z4", abelian_group_ring((4,))),
    ("V4", abelian_group_ring((2, 2))),
    ("Z5", abelian_group_ring((5,))),
    ("Z6", abelian_group_ring((6,))),
    ("Z7", abelian_group_ring((7,))),
    ("Z8", abelian_group_ring((8,))),
    ("Z2xZ4", abelian_group_ring((2, 4))),
    ("Z2^3", abelian_group_ring((2, 2, 2))),
    ("Z3^2", abelian_group_ring((3, 3))),
    ("S3", permutation_group_ring([[2, 1, 3], [2, 3, 1]])),
    ("D4", permutation_group_ring([[2, 3, 4, 1], [1, 4, 3, 2]])),
    ("Q8", quaternion_group_ring()),
    ("Fibonacci", fibonacci_ring()),
    ("Ising", ising_ring()),
    ("TY(V4)", tambara_yamagami_ring((2, 2))),
    ("TY(Z3)", tambara_yamagami_ring((3,))),
    ("TY(Z2^3)", tambara_yamagami_ring((2, 2, 2))),
    ("Rep(S3)", rep_s3_ring()),
    ("Rep(A4)", rep_a4_ring()),
]
println("pruned versus exhaustive canonical layouts")
expected_orders = Dict(
    "Z2" => 1, "Z3" => 2, "Z4" => 2, "V4" => 6, "Z5" => 4, "Z6" => 2,
    "Z7" => 6, "Z8" => 4, "Z2xZ4" => 8, "Z2^3" => 168, "Z3^2" => 48,
    "S3" => 6, "D4" => 8, "Q8" => 24, "Fibonacci" => 1,
    "Ising" => 1, "TY(V4)" => 6, "TY(Z3)" => 2, "TY(Z2^3)" => 168,
    "Rep(S3)" => 1, "Rep(A4)" => 2)
for (name, (labels, unit, multiplicities)) in cases
    length(labels) == length(Set(labels)) || error("$(name): label clash")
    elapsed = @elapsed layout = check_case(name, labels, unit, multiplicities)
    layout.payload["automorphism_order"] == expected_orders[name] ||
        error("$(name): unexpected automorphism order")
    println("    elapsed=$(round(elapsed; digits = 3))s")
end

# Rank 16: the group ring of Z2^4 (15 mutually tied self-dual labels).
labels, unit, multiplicities = abelian_group_ring((2, 2, 2, 2))
rows = fusion_rows(multiplicities)
elapsed = @elapsed layout = ScalarIdentity._canonical_based_ring_layout(
    labels, unit, rows)
layout.payload["rank"] == 16 || error("Z2^4: wrong rank")
layout.payload["automorphism_order"] == 20160 ||
    error("Z2^4: automorphism_order $(layout.payload["automorphism_order"])")
layout.payload["dual_pair_count"] == 0 || error("Z2^4: dual pairs")
length(layout.payload["canonical_cell_vector"]) == 15^3 ||
    error("Z2^4: wrong cell-vector length")
shuffled = shuffled_presentation(labels, unit, multiplicities, 2026)
shuffled_elapsed = @elapsed shuffled_layout =
    ScalarIdentity._canonical_based_ring_layout(
        shuffled[1], shuffled[2], fusion_rows(shuffled[3]))
assert_payload_equal("Z2^4 shuffled", shuffled_layout.payload, layout.payload)
shuffled_layout.canonical_automorphisms == layout.canonical_automorphisms ||
    error("Z2^4: canonical action depends on source labels/order")
length(unique(layout.canonical_automorphisms)) == 20160 ||
    error("Z2^4: incomplete or duplicated canonical action")
println(
    "  Z2^4: rank=16 aut=$(layout.payload["automorphism_order"]) " *
    "nodes=$(layout.search_nodes) elapsed=$(round(elapsed; digits = 3))s " *
    "shuffled_nodes=$(shuffled_layout.search_nodes) " *
    "shuffled_elapsed=$(round(shuffled_elapsed; digits = 3))s")

println(
    "scalar_identity_canonical_layout_test: PASS " *
    "cases=$(length(cases)) pruned_equals_exhaustive=true " *
    "automorphism_order_equals_group_order=true " *
    "z2_4_rank16=true z2_4_seconds=$(round(elapsed; digits = 3))")
