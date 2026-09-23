"""Exact SP2 identity for one complete scalar fusion or braided presentation.

The caller owns exact category validity.  This module owns only the complete
scalar coordinate universes, canonical based-ring coordinates, the exact
``Aut(N) ⋉ Gauge`` character-lattice invariants, and registered F/R identity
envelopes.  It never solves pentagon equations, checks category validity,
loads a catalogue, or grants admission/product authority.
"""
module ScalarIdentity

include(joinpath(@__DIR__, "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "CanonicalGaugeLattice.jl"))

import ..SpecIO: Exact
import Nemo

export fusion_identity, braided_orbit_fields, scalar_orbit_batch, encode,
       SCALAR_GAUGE_SIGNATURE_SCHEMA, refinement_identity_context,
       refinement_child_identity

const QQBAR = Nemo.QQBarField()
const JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"
const SCALAR_GAUGE_SIGNATURE_SCHEMA =
    "scalar-gauge-orbit-signature@v2"
const BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
const BASED_RING_CANONICALIZATION =
    "unit-duality-layout-lexmin@v1"
const SPINE_KEY_SCHEMA = "spine-canonical-key@v3"

const IDENTITY_DOMAIN_REGISTRY_SHA256 =
    "59630fd7729056299c6cf48e0031178b" *
    "5c5a1212344720b841e708db63d67439"
const IDENTITY_DOMAIN_REGISTRY =
    CanonicalIdentity.load_identity_domains(
        normpath(joinpath(
            @__DIR__, "..", "..",
            "identity_domain_registry_proposal.json"));
        expected_sha256 = IDENTITY_DOMAIN_REGISTRY_SHA256)
const BASED_RING_PROFILE = (
    object_kind = "based_ring",
    identity_profile = BASED_RING_KEY_SCHEMA,
    equivalence_ruleset = BASED_RING_CANONICALIZATION,
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const F_SPINE_PROFILE = (
    object_kind = "categorical_spine",
    identity_profile = SPINE_KEY_SCHEMA,
    equivalence_ruleset = "equivalence@v1",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const R_SPINE_PROFILE = (
    object_kind = "categorical_spine",
    identity_profile = SPINE_KEY_SCHEMA,
    equivalence_ruleset = JOINT_GAUGE_RULESET,
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)

encode(value) = CanonicalIdentity.canonical_bytes(value)

function _observe(progress, phase, state; details...)
    progress === nothing && return nothing
    try
        progress((;
            phase = String(phase),
            state = String(state),
            scientific_authority = false,
            execution_authority = false,
            resume_authority = false,
            standalone_authority = false,
            details...))
    catch
        nothing
    end
    nothing
end

function _scalar_coordinate_universe(labels, unit, Nd)
    nonunit = [label for label in labels if label != unit]
    multiplicity(a, b, c) = get(Nd, (a, b, c), 0)
    fkeys = NTuple{6,String}[
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if multiplicity(a, b, e) > 0 &&
           multiplicity(e, c, d) > 0 &&
           multiplicity(b, c, f) > 0 &&
           multiplicity(a, f, d) > 0]
    rkeys = NTuple{3,String}[
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if multiplicity(a, b, c) > 0]
    fkeys, rkeys
end

function _gauge_matrix(keys, labels, unit, multiplicity)
    nonunit = [label for label in labels if label != unit]
    vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if multiplicity(a, b, c)]
    vertex_index = Dict(
        vertex => index
        for (index, vertex) in enumerate(vertices))
    matrix = Nemo.zero_matrix(
        Nemo.ZZ, length(keys), max(length(vertices), 1))
    for (row, (a, b, c, d, e, f)) in enumerate(keys)
        for (vertex, sign) in (
                ((a, b, e), 1), ((e, c, d), 1),
                ((b, c, f), -1), ((a, f, d), -1))
            if vertex[1] != unit && vertex[2] != unit &&
                    haskey(vertex_index, vertex)
                matrix[row, vertex_index[vertex]] += sign
            end
        end
    end
    matrix
end

function _joint_gauge_matrix(
        fusion_matrix, rkeys, labels, unit, multiplicity)
    nonunit = [label for label in labels if label != unit]
    vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if multiplicity(a, b, c)]
    vertex_index = Dict(
        vertex => index
        for (index, vertex) in enumerate(vertices))
    braiding_matrix = Nemo.zero_matrix(
        Nemo.ZZ, length(rkeys), max(length(vertices), 1))
    for (row, (a, b, c)) in enumerate(rkeys)
        haskey(vertex_index, (a, b, c)) &&
            (braiding_matrix[row, vertex_index[(a, b, c)]] += 1)
        haskey(vertex_index, (b, a, c)) &&
            (braiding_matrix[row, vertex_index[(b, a, c)]] -= 1)
    end
    vcat(fusion_matrix, braiding_matrix)
end

function _canonical_lattice_signature(
        values::Vector{Nemo.QQBarFieldElem},
        exponent_matrix::Nemo.ZZMatrix,
        kernel_cache)
    length(values) == Nemo.nrows(exponent_matrix) ||
        error("gauge values/exponent-matrix row count mismatch")
    support = Int[]
    support_bytes = Vector{UInt8}(undef, length(values))
    for (index, value) in enumerate(values)
        present = !iszero(value)
        support_bytes[index] = present ? 0x01 : 0x00
        present && push!(support, index)
    end
    support_key = String(support_bytes)
    basis = get!(kernel_cache, support_key) do
        CanonicalGaugeLattice.canonical_saturated_left_kernel(
            exponent_matrix[support, :])
    end
    invariants = [
        begin
            value = QQBAR(1)
            for (support_index, coordinate) in enumerate(support)
                exponent = BigInt(basis[row, support_index])
                iszero(exponent) && continue
                value *= values[coordinate]^exponent
            end
            value
        end
        for row in 1:Nemo.nrows(basis)]
    (
        support_key = support_key,
        saturated_kernel_basis = basis,
        invariant_vector = invariants,
    )
end

function _signature_document(signature)
    basis = signature.saturated_kernel_basis
    Dict{String,Any}(
        "schema" => SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "lattice_canonicalization" =>
            CanonicalGaugeLattice.CANONICALIZATION,
        "support_pattern" => Int[
            byte == 0x01 ? 1 : 0
            for byte in codeunits(signature.support_key)],
        "saturated_kernel_basis" => [
            BigInt[
                BigInt(basis[row, column])
                for column in 1:Nemo.ncols(basis)]
            for row in 1:Nemo.nrows(basis)],
        "invariant_vector" => [
            Exact.serialize_qqbar(value)
            for value in signature.invariant_vector],
    )
end

_serialize_signature(signature) =
    CanonicalIdentity.canonical_json(_signature_document(signature))

_serialize_invariant_vector(signature) =
    CanonicalIdentity.canonical_json([
        Exact.serialize_qqbar(value)
        for value in signature.invariant_vector])

function _canonical_orbit_signature(own, relabeled)
    minima = Dict{String,Tuple{String,Any}}()
    function consider(signature)
        serialized_invariants =
            _serialize_invariant_vector(signature)
        incumbent = get(minima, signature.support_key, nothing)
        if incumbent === nothing ||
                serialized_invariants < incumbent[1]
            minima[signature.support_key] =
                (serialized_invariants, signature)
        end
        nothing
    end
    consider(own)
    foreach(consider, relabeled)
    minimum(
        _serialize_signature(signature)
        for (_, signature) in values(minima))
end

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
        "schema" => BASED_RING_KEY_SCHEMA,
        "canonicalization" => BASED_RING_CANONICALIZATION,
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

# Exact pruned canonicalization.
#
# The relabeling space is exactly the one enumerated by
# `_canonical_based_ring_layout_exhaustive`: the unit at position 1, the
# self-dual labels at positions 2..1+s in any order, and the dual pairs at
# the following consecutive position pairs in any order and either
# orientation.  A pair slot receives a non-self-dual label and its dual is
# placed on the partner slot at once.
#
# The search is a depth-first assignment of source labels to positions
# with two exact prunings.
#   * Bound (`_scan_against_best!`): the cell vector is scanned in index
#     order against the best vector found so far.  Every completion of a
#     node is either already larger than the best vector or agrees with it
#     on the scanned prefix; agreement restricts which label each open
#     position may still receive, and a label or position left with one
#     option is committed to the node as a forced placement.  A cell that
#     must exceed the best value prunes the node; the first cell that may
#     fall below it chooses the position to branch on.
#   * Orbit (`_orbit_representatives`): an automorphism that fixes every
#     assigned label maps a branch onto a branch with the same multiset of
#     cell vectors, so only one representative per orbit of the pointwise
#     stabilizer is explored and its leaves are counted with the orbit
#     size.  The candidate set of a branch is closed under that stabilizer
#     because every domain restriction is derived from assigned labels.
#
# Two minimizers differ by a based-ring automorphism (unit fixed, duals
# preserved), so the number of minimizing relabelings equals the group
# order.  The group is enumerated by the same assignment search in
# equality mode (every determined cell must match the vector of the base
# relabeling); the weighted minimizer count is then required to equal that
# order, which cross-checks the orbit weights against the group.

struct _BasedRingLayoutDomain
    labels::Vector{String}
    unit::Int
    rank::Int
    coefficient::Array{BigInt,3}
    dual::Vector{Int}
    self_dual::Vector{Int}
    dual_pairs::Vector{Tuple{Int,Int}}
    decisions::Vector{Tuple{Int,Bool}}
    partner::Vector{Int}
    cells::Vector{NTuple{3,Int}}
end

mutable struct _LayoutAssignment
    inverse::Vector{Int}
    position::Vector{Int}
    assigned::Vector{Int}
    nodes::Int
end

mutable struct _LexminLayoutState
    assignment::_LayoutAssignment
    best_vector::Union{Nothing,Vector{BigInt}}
    best_inverse::Vector{Int}
    best_count::Int
    domain_table::Matrix{Bool}
end

function _based_ring_layout_domain(labels, unit, Nrows)
    labels isa AbstractVector &&
        all(label isa AbstractString for label in labels) &&
        unit isa AbstractString ||
        error("based-ring labels and unit must be strings")
    labels = String.(labels)
    unit = String(unit)
    !isempty(labels) && length(Set(labels)) == length(labels) &&
        unit in labels ||
        error("invalid based-ring identity labels/unit")
    rank = length(labels)
    index = Dict(label => i for (i, label) in enumerate(labels))
    coefficient = zeros(BigInt, rank, rank, rank)
    seen = falses(rank, rank, rank)
    for row in Nrows
        row isa AbstractVector && length(row) == 4 ||
            error("malformed sparse fusion row")
        all(row[i] isa AbstractString for i in 1:3) ||
            error("fusion-row labels must be strings")
        a, b, c = String(row[1]), String(row[2]), String(row[3])
        haskey(index, a) && haskey(index, b) && haskey(index, c) ||
            error("fusion row uses an unknown label")
        row[4] isa Integer && !(row[4] isa Bool) ||
            error("fusion coefficient is not an exact integer")
        value = BigInt(row[4])
        value > 0 ||
            error("sparse fusion coefficient must be positive")
        key = (index[a], index[b], index[c])
        seen[key...] &&
            error("duplicate sparse fusion coefficient")
        seen[key...] = true
        coefficient[key...] = value
    end
    unit_index = index[unit]
    for a in 1:rank, b in 1:rank
        coefficient[unit_index, a, b] == (a == b ? 1 : 0) ||
            error("left-unit fusion rows are invalid")
        coefficient[a, unit_index, b] == (a == b ? 1 : 0) ||
            error("right-unit fusion rows are invalid")
    end
    dual = zeros(Int, rank)
    for a in 1:rank
        partners = Int[
            b for b in 1:rank if coefficient[a, b, unit_index] == 1]
        length(partners) == 1 &&
            all(coefficient[a, b, unit_index] in (0, 1) for b in 1:rank) ||
            error("fusion-unit pairing does not define a simple dual")
        dual[a] = only(partners)
    end
    dual[unit_index] == unit_index &&
        all(dual[dual[a]] == a for a in 1:rank) ||
        error("fusion-unit pairing is not an involution")
    self_dual = Int[
        a for a in 1:rank if a != unit_index && dual[a] == a]
    dual_pairs = Tuple{Int,Int}[
        (a, dual[a]) for a in 1:rank if a != unit_index && a < dual[a]]
    length(self_dual) + 2length(dual_pairs) == rank - 1 ||
        error("dual-orbit partition is incomplete")
    first_pair = 2 + length(self_dual)
    decisions = vcat(
        Tuple{Int,Bool}[(t, false) for t in 2:(1 + length(self_dual))],
        Tuple{Int,Bool}[
            (first_pair + 2index, true)
            for index in 0:(length(dual_pairs) - 1)])
    partner = zeros(Int, rank)
    for (t, is_pair) in decisions
        is_pair || continue
        partner[t] = t + 1
        partner[t + 1] = t
    end
    cells = NTuple{3,Int}[
        (a, b, c) for a in 2:rank for b in 2:rank for c in 2:rank]
    _BasedRingLayoutDomain(
        labels, unit_index, rank, coefficient, dual, self_dual,
        dual_pairs, decisions, partner, cells)
end

_cell_index(rank, a, b, c) =
    ((a - 2) * (rank - 1) + (b - 2)) * (rank - 1) + (c - 1)

_layout_cell_vector(domain, inverse) = BigInt[
    domain.coefficient[inverse[a], inverse[b], inverse[c]]
    for (a, b, c) in domain.cells]

function _lexicographic_cmp(x::Vector{BigInt}, y::Vector{BigInt})
    length(x) == length(y) ||
        error("cell vectors of different length are incomparable")
    for i in eachindex(x)
        x[i] < y[i] && return -1
        x[i] > y[i] && return 1
    end
    0
end

function _new_layout_assignment(domain)
    inverse = zeros(Int, domain.rank)
    position = zeros(Int, domain.rank)
    inverse[1] = domain.unit
    position[domain.unit] = 1
    _LayoutAssignment(inverse, position, Int[], 0)
end

function _assign_layout!(assignment, t, label)
    assignment.inverse[t] == 0 && assignment.position[label] == 0 ||
        error("canonical relabeling assigns an occupied position or label")
    assignment.inverse[t] = label
    assignment.position[label] = t
    push!(assignment.assigned, t)
end

function _unassign_layout!(assignment, t)
    pop!(assignment.assigned) == t ||
        error("canonical relabeling unassigns out of order")
    assignment.position[assignment.inverse[t]] = 0
    assignment.inverse[t] = 0
end

# Unassigned source labels admissible at the next decision, in source order.
_layout_candidates(domain, position, is_pair) = is_pair ?
    Int[
        a for a in 1:domain.rank
        if a != domain.unit && domain.dual[a] != a && position[a] == 0] :
    Int[a for a in domain.self_dual if position[a] == 0]

# Every cell that became determined by assigning position `n` (all three
# positions assigned, at least one equal to `n`) must equal the target.
function _new_cells_match(domain, target, assignment, n)
    rank = domain.rank
    coefficient = domain.coefficient
    inverse = assignment.inverse
    assigned = assignment.assigned
    x = inverse[n]
    for b in assigned, c in assigned
        coefficient[x, inverse[b], inverse[c]] ==
            target[_cell_index(rank, n, b, c)] || return false
    end
    for a in assigned
        a == n && continue
        for c in assigned
            coefficient[inverse[a], x, inverse[c]] ==
                target[_cell_index(rank, a, n, c)] || return false
        end
    end
    for a in assigned
        a == n && continue
        for b in assigned
            b == n && continue
            coefficient[inverse[a], inverse[b], x] ==
                target[_cell_index(rank, a, b, n)] || return false
        end
    end
    true
end

function _equal_layout_search!(found, domain, target, assignment, depth)
    assignment.nodes += 1
    if depth > length(domain.decisions)
        push!(found, copy(assignment.inverse))
        return
    end
    t, is_pair = domain.decisions[depth]
    for label in _layout_candidates(domain, assignment.position, is_pair)
        _assign_layout!(assignment, t, label)
        consistent = _new_cells_match(domain, target, assignment, t)
        if consistent && is_pair
            _assign_layout!(assignment, t + 1, domain.dual[label])
            _new_cells_match(domain, target, assignment, t + 1) &&
                _equal_layout_search!(
                    found, domain, target, assignment, depth + 1)
            _unassign_layout!(assignment, t + 1)
        elseif consistent
            _equal_layout_search!(
                found, domain, target, assignment, depth + 1)
        end
        _unassign_layout!(assignment, t)
    end
end

# All relabelings of the layout space whose cell vector equals `target`.
function _layout_relabelings_with_vector(domain, target)
    found = Vector{Vector{Int}}()
    assignment = _new_layout_assignment(domain)
    _equal_layout_search!(found, domain, target, assignment, 1)
    found, assignment.nodes
end

# The based-ring automorphism group as label-index permutations: the
# relabelings sharing the cell vector of the base relabeling
# (unit, self-dual labels, dual pairs in source order) form the coset
# base ∘ Aut.
function _based_ring_layout_automorphisms(domain)
    base = vcat(
        Int[domain.unit], domain.self_dual,
        Int[x for pair in domain.dual_pairs for x in pair])
    length(base) == domain.rank ||
        error("base relabeling is incomplete")
    base_position = invperm(base)
    found, nodes = _layout_relabelings_with_vector(
        domain, _layout_cell_vector(domain, base))
    automorphisms = Vector{Int}[
        Int[inverse[base_position[l]] for l in 1:domain.rank]
        for inverse in found]
    automorphisms, nodes
end

_pointwise_stabilizer(automorphisms, fixed) = Vector{Int}[
    automorphism for automorphism in automorphisms
    if all(automorphism[l] == l for l in fixed)]

# Orbit representatives (smallest source index) and orbit sizes of the
# candidate labels under the given automorphisms, in source order.
function _orbit_representatives(candidates, automorphisms, rank)
    parent = collect(1:rank)
    function root(x)
        while parent[x] != x
            parent[x] = parent[parent[x]]
            x = parent[x]
        end
        x
    end
    for automorphism in automorphisms, x in candidates
        y = automorphism[x]
        y in candidates ||
            error("stabilizer does not preserve the candidate set")
        rx, ry = root(x), root(y)
        rx == ry && continue
        parent[max(rx, ry)] = min(rx, ry)
    end
    sizes = Dict{Int,Int}()
    for x in candidates
        sizes[root(x)] = get(sizes, root(x), 0) + 1
    end
    representatives = Int[x for x in candidates if root(x) == x]
    representatives, Int[sizes[x] for x in representatives]
end

# Cells determined exactly by assigning `new_positions`, in cell order.
function _newly_determined_cells(assignment, new_positions)
    positions = sort(vcat(assignment.assigned, collect(new_positions)))
    NTuple{3,Int}[
        (a, b, c)
        for a in positions for b in positions for c in positions
        if a in new_positions || b in new_positions || c in new_positions]
end

# Position domains conditional on agreement with the best vector.
#
# `domain_table[g, c]` is true while the unassigned label `g` may still be
# placed on the unassigned position `c` by a completion whose cell vector
# agrees with the best vector on the scanned prefix.  A dual pair is one
# decision: `g` on a pair slot means `dual[g]` on the partner slot, so both
# entries are always updated together.
function _reset_position_domains!(domain, state)
    assignment = state.assignment
    table = state.domain_table
    for c in 1:domain.rank, g in 1:domain.rank
        table[g, c] = assignment.inverse[c] == 0 &&
            assignment.position[g] == 0 && g != domain.unit &&
            ((domain.partner[c] == 0) == (domain.dual[g] == g))
    end
end

function _forbid_placement!(domain, table, g, c)
    table[g, c] = false
    partner = domain.partner[c]
    partner == 0 || (table[domain.dual[g], partner] = false)
end

# Commit `g` on `c` (and its dual on the partner slot) as a forced
# assignment of the current node and clear the affected domains.
function _force_placement!(domain, state, forced, g, c)
    assignment = state.assignment
    table = state.domain_table
    partner = domain.partner[c]
    if partner == 0
        _assign_layout!(assignment, c, g)
        push!(forced, c)
    else
        left, right = partner > c ? (c, partner) : (partner, c)
        left_label = left == c ? g : domain.dual[g]
        _assign_layout!(assignment, left, left_label)
        push!(forced, left)
        _assign_layout!(assignment, right, domain.dual[left_label])
        push!(forced, right)
    end
    for p in 1:domain.rank
        table[g, p] = false
        table[domain.dual[g], p] = false
    end
    for h in 1:domain.rank
        table[h, c] = false
        partner == 0 || (table[h, partner] = false)
    end
end

# Naked and hidden singles: an unassigned position with one admissible
# label, or an unassigned label with one admissible position, is forced.
# Returns false when a domain is empty, i.e. no completion agrees with the
# best vector on the scanned prefix.
function _propagate_singles!(domain, state, forced)
    assignment = state.assignment
    table = state.domain_table
    rank = domain.rank
    changed = true
    while changed
        changed = false
        for c in 2:rank
            assignment.inverse[c] == 0 || continue
            count = 0
            single = 0
            for g in 1:rank
                table[g, c] || continue
                count += 1
                single = g
            end
            count == 0 && return false
            if count == 1
                _force_placement!(domain, state, forced, single, c)
                changed = true
            end
        end
        for g in 1:rank
            g != domain.unit && assignment.position[g] == 0 || continue
            count = 0
            single = 0
            for c in 2:rank
                table[g, c] || continue
                count += 1
                single = c
            end
            count == 0 && return false
            if count == 1
                _force_placement!(domain, state, forced, g, single)
                changed = true
            end
        end
    end
    true
end

# Value of the cell with exactly one unassigned position when label `g`
# is placed there (`x`, `y`, `z` are the assigned labels, 0 = unassigned).
_unknown_cell_value(coefficient, x, y, z, g) =
    x == 0 ? coefficient[g, y, z] :
    (y == 0 ? coefficient[x, g, z] : coefficient[x, y, g])

# Scan the cell vector in order against the best vector, restricting
# position domains to completions that agree with it.
#
# Invariant while the scan continues: every completion of the node either
# is already larger than the best vector or agrees with it on the scanned
# prefix and respects the domains and forced placements.  Hence
#   * a determined cell (three assigned positions) above the best value
#     prunes the node, and one below it ends the scan (:below);
#   * a cell with exactly two assigned positions ranges over the domain of
#     the third: every admissible value above the best prunes, some value
#     below it ends the scan (:stop), otherwise the domain is restricted
#     to the labels attaining the best value;
#   * a cell with fewer than two assigned positions is only known to be
#     >= 0, so it ends the scan (:stop) unless the best value is zero.
# A forced placement restarts the scan (:forced) so that the cells it
# determines are compared as well; a scan that reaches the end returns
# :complete.  The second element is the position to branch on.
function _scan_against_best!(domain, state, forced)
    best = state.best_vector::Vector{BigInt}
    assignment = state.assignment
    inverse = assignment.inverse
    coefficient = domain.coefficient
    table = state.domain_table
    rank = domain.rank
    for (i, (a, b, c)) in enumerate(domain.cells)
        x, y, z = inverse[a], inverse[b], inverse[c]
        assigned = (x != 0) + (y != 0) + (z != 0)
        if assigned == 3
            value = coefficient[x, y, z]
            value > best[i] && return (:prune, 0)
            value < best[i] && return (:below, 0)
        elseif assigned == 2
            u = x == 0 ? a : (y == 0 ? b : c)
            minimum = nothing
            for g in 1:rank
                table[g, u] || continue
                value = _unknown_cell_value(coefficient, x, y, z, g)
                (minimum === nothing || value < minimum) &&
                    (minimum = value)
            end
            minimum === nothing && return (:prune, 0)
            minimum > best[i] && return (:prune, 0)
            minimum < best[i] && return (:stop, u)
            restricted = false
            for g in 1:rank
                table[g, u] &&
                    _unknown_cell_value(coefficient, x, y, z, g) != best[i] ||
                    continue
                _forbid_placement!(domain, table, g, u)
                restricted = true
            end
            if restricted
                before = length(forced)
                _propagate_singles!(domain, state, forced) ||
                    return (:prune, 0)
                length(forced) > before && return (:forced, 0)
            end
        else
            iszero(best[i]) ||
                return (:stop, x == 0 ? a : (y == 0 ? b : c))
        end
    end
    (:complete, 0)
end

function _undo_forced!(assignment, forced)
    for t in Iterators.reverse(forced)
        _unassign_layout!(assignment, t)
    end
end

function _lexmin_layout_search!(state, domain, stabilizer, weight)
    assignment = state.assignment
    assignment.nodes += 1
    rank = domain.rank
    forced = Int[]
    branch = 0
    if state.best_vector !== nothing
        _reset_position_domains!(domain, state)
        outcome = :forced
        while outcome == :forced
            outcome, branch = _scan_against_best!(domain, state, forced)
        end
        if outcome == :prune
            _undo_forced!(assignment, forced)
            return
        end
    end
    if length(assignment.assigned) == rank - 1
        vector = _layout_cell_vector(domain, assignment.inverse)
        if state.best_vector === nothing ||
                _lexicographic_cmp(vector, state.best_vector) < 0
            state.best_vector = vector
            state.best_inverse = copy(assignment.inverse)
            state.best_count = weight
        elseif vector == state.best_vector
            state.best_count += weight
        end
        _undo_forced!(assignment, forced)
        return
    end
    if branch == 0
        branch = findfirst(==(0), assignment.inverse)
    end
    partner = domain.partner[branch]
    partner != 0 && partner < branch && (branch = partner)
    new_positions = partner == 0 ? (branch,) : (branch, partner)
    candidates = state.best_vector === nothing ?
        Int[
            g for g in 1:rank
            if g != domain.unit && assignment.position[g] == 0 &&
                ((partner == 0) == (domain.dual[g] == g))] :
        Int[g for g in 1:rank if state.domain_table[g, branch]]
    node_stabilizer = isempty(forced) ? stabilizer :
        _pointwise_stabilizer(
            stabilizer, Int[assignment.inverse[t] for t in forced])
    representatives, orbit_sizes =
        _orbit_representatives(candidates, node_stabilizer, rank)
    cells = _newly_determined_cells(assignment, new_positions)
    place!(label) = begin
        _assign_layout!(assignment, branch, label)
        partner == 0 ||
            _assign_layout!(assignment, partner, domain.dual[label])
    end
    remove!() = begin
        partner == 0 || _unassign_layout!(assignment, partner)
        _unassign_layout!(assignment, branch)
    end
    sort_keys = Vector{BigInt}[]
    for label in representatives
        place!(label)
        push!(sort_keys, BigInt[
            domain.coefficient[
                assignment.inverse[a],
                assignment.inverse[b],
                assignment.inverse[c]]
            for (a, b, c) in cells])
        remove!()
    end
    order = sort(
        collect(eachindex(representatives));
        lt = (i, j) -> begin
            c = _lexicographic_cmp(sort_keys[i], sort_keys[j])
            c < 0 || (c == 0 && representatives[i] < representatives[j])
        end)
    for k in order
        label = representatives[k]
        place!(label)
        fixed = partner == 0 ? (label,) : (label, domain.dual[label])
        _lexmin_layout_search!(
            state, domain, _pointwise_stabilizer(node_stabilizer, fixed),
            weight * orbit_sizes[k])
        remove!()
    end
    _undo_forced!(assignment, forced)
end

function _based_ring_layout_payload(domain, inverse, vector, automorphism_order)
    rank = domain.rank
    source_to_canonical = invperm(inverse)
    canonical_rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = domain.coefficient[inverse[a], inverse[b], inverse[c]]
        iszero(value) ||
            push!(canonical_rows, Any[
                string(a), string(b), string(c), value])
    end
    payload = Dict{String,Any}(
        "schema" => BASED_RING_KEY_SCHEMA,
        "canonicalization" => BASED_RING_CANONICALIZATION,
        "rank" => rank,
        "labels" => string.(1:rank),
        "unit" => "1",
        "dual_pair_count" => length(domain.dual_pairs),
        "dual" => String[
            string(source_to_canonical[domain.dual[inverse[target]]])
            for target in 1:rank],
        "canonical_cell_vector" => vector,
        "automorphism_order" => automorphism_order,
        "N" => canonical_rows,
    )
    (
        payload = payload,
        canonical_to_source = String[domain.labels[l] for l in inverse],
    )
end

function _canonical_based_ring_layout(labels, unit, Nrows)
    domain = _based_ring_layout_domain(labels, unit, Nrows)
    automorphisms, automorphism_nodes =
        _based_ring_layout_automorphisms(domain)
    state = _LexminLayoutState(
        _new_layout_assignment(domain), nothing, Int[], 0,
        falses(domain.rank, domain.rank))
    _lexmin_layout_search!(state, domain, automorphisms, 1)
    state.best_vector === nothing &&
        error("based-ring canonicalization found no relabeling")
    state.best_count == length(automorphisms) ||
        error("based-ring canonicalization minimizer count " *
              "disagrees with the automorphism group order")
    layout = _based_ring_layout_payload(
        domain, state.best_inverse, state.best_vector::Vector{BigInt},
        length(automorphisms))
    # p maps canonical labels to source labels. The complete group in the
    # canonical coordinates is p^-1 Aut(N) p, not another search problem.
    source_to_canonical = invperm(state.best_inverse)
    canonical_automorphisms = sort!(Vector{Int}[
        Int[source_to_canonical[sigma[state.best_inverse[j]]]
            for j in 1:domain.rank]
        for sigma in automorphisms]; by=Tuple)
    (
        payload = layout.payload,
        canonical_to_source = layout.canonical_to_source,
        canonical_automorphisms = canonical_automorphisms,
        search_nodes = (
            automorphism = automorphism_nodes,
            lexmin = state.assignment.nodes),
    )
end

_mint_based_ring_identity(labels, unit, Nrows) =
    _mint_based_ring_identity(_canonical_based_ring_layout(labels, unit, Nrows).payload)

function _mint_based_ring_identity(payload)
    CanonicalIdentity.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        BASED_RING_PROFILE,
        payload)
end

function _orbit_context(labels, unit, Nrows)
    _orbit_context(_canonical_based_ring_layout(labels, unit, Nrows))
end

# A caller with a checked canonical layout need not repeat its exact-N search.
# Both entry paths share coordinate, gauge-matrix and support-kernel ownership.
function _orbit_context(layout)
    payload = layout.payload
    canonical_labels = String.(payload["labels"])
    canonical_unit = String(payload["unit"])
    canonical_Nd = Dict{Tuple{String,String,String},BigInt}()
    for row in payload["N"]
        canonical_Nd[(
            String(row[1]), String(row[2]), String(row[3]))] =
                BigInt(row[4])
    end
    multiplicity(a, b, c) =
        get(canonical_Nd, (a, b, c), 0) > 0
    fkeys, rkeys = _scalar_coordinate_universe(
        canonical_labels, canonical_unit, canonical_Nd)
    commutative = all(
        get(canonical_Nd, (a, b, c), 0) ==
            get(canonical_Nd, (b, a, c), 0)
        for a in canonical_labels
        for b in canonical_labels
        for c in canonical_labels)
    fusion_matrix = _gauge_matrix(
        fkeys, canonical_labels, canonical_unit, multiplicity)
    (
        labels = canonical_labels,
        unit = canonical_unit,
        Nd = canonical_Nd,
        based_ring_identity = _mint_based_ring_identity(payload),
        fkeys = fkeys,
        rkeys = rkeys,
        fmatrix = fusion_matrix,
        # One exact-N operation owns these support-restricted integer kernels.
        # F and joint characters have different matrices and separate tables;
        # coordinates/invariants/verdicts are never retained here.
        f_bases = Dict{Vector{Int},_SparseKernelBasis{BigInt}}(),
        joint_bases = Dict{Vector{Int},_SparseKernelBasis{BigInt}}(),
        joint_matrix = commutative ?
            _joint_gauge_matrix(
                fusion_matrix, rkeys, canonical_labels,
                canonical_unit, multiplicity) : nothing,
        automorphisms = [
            Dict(canonical_labels[j] => canonical_labels[sigma[j]]
                 for j in eachindex(canonical_labels))
            for sigma in layout.canonical_automorphisms],
        canonical_to_source = Dict(
            string(target) => source
            for (target, source) in
                enumerate(layout.canonical_to_source)),
    )
end

function _pull_f_to_canonical(table, context)
    Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
        key => get(
            table,
            ntuple(
                index -> context.canonical_to_source[key[index]], 6),
            QQBAR(0))
        for key in context.fkeys)
end

function _pull_r_to_canonical(table, context)
    Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
        key => get(
            table,
            ntuple(
                index -> context.canonical_to_source[key[index]], 3),
            QQBAR(0))
        for key in context.rkeys)
end

function _f_orbit_signature_reference(table, context)
    canonical = _pull_f_to_canonical(table, context)
    values(candidate) = Nemo.QQBarFieldElem[
        get(candidate, key, QQBAR(0))
        for key in context.fkeys]
    cache = Dict{String,Any}()
    own = _canonical_lattice_signature(
        values(canonical), context.fmatrix, cache)
    relabeled = (
        _canonical_lattice_signature(
            Nemo.QQBarFieldElem[
                get(
                    canonical,
                    ntuple(
                        index -> automorphism[key[index]], 6),
                    QQBAR(0))
                for key in context.fkeys],
            context.fmatrix,
            cache)
        for automorphism in context.automorphisms
        if any(
            automorphism[label] != label
            for label in context.labels))
    _canonical_orbit_signature(own, relabeled)
end

function _joint_orbit_signature_reference(f_table, r_table, context)
    context.joint_matrix === nothing &&
        error("joint F/R identity requires a commutative based ring")
    canonical_f = _pull_f_to_canonical(f_table, context)
    canonical_r = _pull_r_to_canonical(r_table, context)
    function values(f_candidate, r_candidate)
        vcat(
            Nemo.QQBarFieldElem[
                get(f_candidate, key, QQBAR(0))
                for key in context.fkeys],
            Nemo.QQBarFieldElem[
                get(r_candidate, key, QQBAR(0))
                for key in context.rkeys])
    end
    cache = Dict{String,Any}()
    own = _canonical_lattice_signature(
        values(canonical_f, canonical_r),
        context.joint_matrix,
        cache)
    relabeled = (
        _canonical_lattice_signature(
            vcat(
                Nemo.QQBarFieldElem[
                    get(
                        canonical_f,
                        ntuple(
                            index -> automorphism[key[index]], 6),
                        QQBAR(0))
                    for key in context.fkeys],
                Nemo.QQBarFieldElem[
                    get(
                        canonical_r,
                        ntuple(
                            index -> automorphism[key[index]], 3),
                        QQBAR(0))
                    for key in context.rkeys]),
            context.joint_matrix,
            cache)
        for automorphism in context.automorphisms
        if any(
            automorphism[label] != label
            for label in context.labels))
    _canonical_orbit_signature(own, relabeled)
end

# Exact orbit-signature minimum without one signature per automorphism.
#
# The orbit signature is the minimum, as a canonical JSON string, of the
# lattice signature documents of the own coordinate vector and of its
# relabeling by every based-ring automorphism; the reference
# implementations `_f_orbit_signature_reference` and
# `_joint_orbit_signature_reference` build and serialize every document.
# This implementation returns the same string:
#   * a relabeling only permutes coordinates, so it is an index map, and
#     the coordinate values are interned so that every relabeled vector
#     is a small integer vector; relabelings with the same integer vector
#     have the same document and are evaluated once;
#   * each invariant is the product of the interned values with exponents
#     summed from one sparse kernel-basis row and is memoized by exponent
#     tuple (exact algebraic equality; `Exact.serialize_qqbar` depends
#     only on the algebraic number);
#   * documents are compared through the serialized `invariant_vector`
#     fragment, the first member of the key-sorted document: its elements
#     are JSON objects, hence prefix-free, so the first differing element
#     decides; on an equal common prefix the longer array is smaller
#     (`,` < `]`); a full tie between different supports falls back to
#     the complete serialized documents;
#   * the winner is serialized once by the unchanged `_serialize_signature`.

struct _SparseKernelBasis{T}
    basis::Nemo.ZZMatrix
    columns::Vector{Vector{Int}}
    entries::Vector{Vector{T}}
end

const _SPARSE_ENTRY_BOUND = BigInt(2)^40
const _SPARSE_COLUMN_BOUND = 2^20

function _sparse_kernel_basis(exponent_matrix, support)
    basis = CanonicalGaugeLattice.canonical_saturated_left_kernel(
        exponent_matrix[support, :])
    columns = Vector{Int}[]
    entries = Vector{BigInt}[]
    for row in 1:Nemo.nrows(basis)
        row_columns = Int[]
        row_entries = BigInt[]
        for column in 1:Nemo.ncols(basis)
            entry = BigInt(basis[row, column])
            iszero(entry) && continue
            push!(row_columns, column)
            push!(row_entries, entry)
        end
        push!(columns, row_columns)
        push!(entries, row_entries)
    end
    _SparseKernelBasis{BigInt}(basis, columns, entries)
end

# Exponent sums fit in `Int` when every entry is small and rows are short.
_fits_int(sparse::_SparseKernelBasis{BigInt}) =
    Nemo.ncols(sparse.basis) <= _SPARSE_COLUMN_BOUND && all(
        abs(entry) <= _SPARSE_ENTRY_BOUND
        for row in sparse.entries for entry in row)

_with_entry_type(::Type{T}, sparse::_SparseKernelBasis) where {T} =
    _SparseKernelBasis{T}(
        sparse.basis, sparse.columns,
        Vector{T}[T.(row) for row in sparse.entries])

# Index maps of the relabelings: `map[i]` is the index of the key whose
# value the automorphism assigns to coordinate `i`, or 0 when the image
# key is outside the coordinate universe (value 0), exactly as
# `_relabel_f`/`_relabel_r` followed by `get(candidate, key, 0)`.
function _relabeling_index_maps(keys, labels, automorphisms)
    isempty(keys) && return Vector{Int}[Int[] for _ in automorphisms]
    label_index = Dict(label => i for (i, label) in enumerate(labels))
    arity = length(first(keys))
    encoded = [
        ntuple(k -> label_index[key[k]], arity) for key in keys]
    key_index = Dict(key => i for (i, key) in enumerate(encoded))
    function index_map(automorphism)
        image = Int[
            label_index[automorphism[label]] for label in labels]
        Int[
            get(key_index, ntuple(k -> image[key[k]], arity), 0)
            for key in encoded]
    end
    Vector{Int}[index_map(automorphism) for automorphism in automorphisms]
end

# Interned coordinate values: the distinct nonzero values and the own
# vector as value ids (0 = zero).
function _intern_coordinates(vector::Vector{Nemo.QQBarFieldElem})
    distinct = Nemo.QQBarFieldElem[]
    ids = zeros(Int, length(vector))
    for (i, value) in enumerate(vector)
        iszero(value) && continue
        id = findfirst(==(value), distinct)
        if id === nothing
            push!(distinct, value)
            id = length(distinct)
        end
        ids[i] = id
    end
    distinct, ids
end

mutable struct _InvariantMemo{T}
    values::Vector{Nemo.QQBarFieldElem}
    by_exponents::Dict{Vector{T},Int}
    literal_index::Dict{String,Int}
    literals::Vector{String}
    invariants::Vector{Nemo.QQBarFieldElem}
end

_InvariantMemo{T}(values) where {T} = _InvariantMemo{T}(
    values, Dict{Vector{T},Int}(), Dict{String,Int}(),
    String[], Nemo.QQBarFieldElem[])

# Literal id of the invariant with the given exponent tuple; equal
# serialized literals share one id.  `exponents` is a scratch vector, so
# the memo stores a copy of it as its key.
function _invariant_literal!(
        memo::_InvariantMemo{T}, exponents::Vector{T}) where {T}
    known = get(memo.by_exponents, exponents, 0)
    known == 0 || return known
    value = QQBAR(1)
    for (v, exponent) in enumerate(exponents)
        iszero(exponent) && continue
        value *= memo.values[v]^BigInt(exponent)
    end
    literal = CanonicalIdentity.canonical_json(
        Exact.serialize_qqbar(value))
    startswith(literal, "{") ||
        error("invariant literal is not a prefix-free JSON object")
    id = get!(memo.literal_index, literal) do
        push!(memo.literals, literal)
        push!(memo.invariants, value)
        length(memo.literals)
    end
    memo.by_exponents[copy(exponents)] = id
    id
end

# Invariant literal ids of the relabeled value-id vector `ids` on
# `sparse`, decided against the current best fragment row by row.
# Returns `nothing` as soon as the candidate fragment is larger, else
# the complete literal-id vector and `:smaller` or `:tie`.
function _candidate_invariant_literals(
        memo::_InvariantMemo{T}, sparse::_SparseKernelBasis{T},
        support, ids, best_literals) where {T}
    exponents = zeros(T, length(memo.values))
    literals = Int[]
    status = best_literals === nothing ? :smaller : :tie
    for row in eachindex(sparse.columns)
        fill!(exponents, zero(T))
        columns = sparse.columns[row]
        entries = sparse.entries[row]
        for k in eachindex(columns)
            exponents[ids[support[columns[k]]]] += entries[k]
        end
        literal = _invariant_literal!(memo, exponents)
        push!(literals, literal)
        status == :tie || continue
        if row > length(best_literals)
            status = :smaller
        elseif literal != best_literals[row]
            cmp(memo.literals[literal],
                memo.literals[best_literals[row]]) > 0 && return nothing
            status = :smaller
        end
    end
    status == :tie && length(literals) < length(best_literals) &&
        return nothing
    literals, status
end

_signature_from_literals(memo, sparse, support, literals, coordinate_count) = (
    support_key = String(UInt8[
        index in support ? 0x01 : 0x00 for index in 1:coordinate_count]),
    saturated_kernel_basis = sparse.basis,
    invariant_vector = Nemo.QQBarFieldElem[
        memo.invariants[literal] for literal in literals],
)

# Minimum serialized signature over the own vector and its relabelings.
function _minimum_orbit_signature(
        values::Vector{Nemo.QQBarFieldElem},
        exponent_matrix::Nemo.ZZMatrix,
        index_maps;
        bases_by_support=Dict{Vector{Int},_SparseKernelBasis{BigInt}}())
    length(values) == Nemo.nrows(exponent_matrix) ||
        error("gauge values/exponent-matrix row count mismatch")
    distinct, own_ids = _intern_coordinates(values)
    candidates = Vector{Int}[own_ids]
    seen = Set{Vector{Int}}([own_ids])
    for index_map in index_maps
        ids = Int[
            index == 0 ? 0 : own_ids[index] for index in index_map]
        ids in seen && continue
        push!(seen, ids)
        push!(candidates, ids)
    end
    supports = Vector{Int}[
        Int[index for (index, id) in enumerate(ids) if id != 0]
        for ids in candidates]
    basis_index = Dict{Vector{Int},Int}()
    bases = _SparseKernelBasis{BigInt}[]
    for support in supports
        get!(basis_index, support) do
            sparse = get!(bases_by_support, support) do
                _sparse_kernel_basis(exponent_matrix, support)
            end
            push!(bases, sparse)
            length(bases)
        end
    end
    T = all(_fits_int, bases) ? Int : BigInt
    _minimum_orbit_signature_over(
        _InvariantMemo{T}(distinct),
        _SparseKernelBasis{T}[_with_entry_type(T, sparse) for sparse in bases],
        Int[basis_index[support] for support in supports],
        candidates, supports, length(values))
end

function _minimum_orbit_signature_over(
        memo::_InvariantMemo{T},
        bases::Vector{_SparseKernelBasis{T}},
        candidate_basis, candidates, supports, coordinate_count) where {T}
    best = nothing
    best_document = nothing
    for (k, ids) in enumerate(candidates)
        sparse = bases[candidate_basis[k]]
        support = supports[k]
        decided = _candidate_invariant_literals(
            memo, sparse, support, ids,
            best === nothing ? nothing : best.literals)
        decided === nothing && continue
        literals, status = decided
        candidate = (
            literals = literals, sparse = sparse, support = support)
        if status == :smaller
            best = candidate
            best_document = nothing
            continue
        end
        # Equal fragments and lengths: only different supports can differ.
        support == best.support && continue
        best_document === nothing && (best_document =
            _serialize_signature(_signature_from_literals(
                memo, best.sparse, best.support, best.literals,
                coordinate_count)))
        document = _serialize_signature(_signature_from_literals(
            memo, sparse, support, literals, coordinate_count))
        if document < best_document
            best = candidate
            best_document = document
        end
    end
    best === nothing && error("orbit signature found no candidate")
    serialized = best_document === nothing ?
        _serialize_signature(_signature_from_literals(
            memo, best.sparse, best.support, best.literals,
            coordinate_count)) :
        best_document
    # This is the rank of the winning saturated character basis, including
    # zero-support cases. Carry it from the calculation instead of decoding
    # the just-serialized (potentially very large) basis merely to count rows.
    (; serialized, lattice_rank=Nemo.nrows(best.sparse.basis))
end

function _f_orbit_signature(table, context)
    canonical = _pull_f_to_canonical(table, context)
    values = Nemo.QQBarFieldElem[
        get(canonical, key, QQBAR(0)) for key in context.fkeys]
    _minimum_orbit_signature(
        values, context.fmatrix,
        _relabeling_index_maps(
            context.fkeys, context.labels, context.automorphisms);
        bases_by_support=context.f_bases)
end

function _joint_orbit_signature(f_table, r_table, context)
    context.joint_matrix === nothing &&
        error("joint F/R identity requires a commutative based ring")
    canonical_f = _pull_f_to_canonical(f_table, context)
    canonical_r = _pull_r_to_canonical(r_table, context)
    values = vcat(
        Nemo.QQBarFieldElem[
            get(canonical_f, key, QQBAR(0)) for key in context.fkeys],
        Nemo.QQBarFieldElem[
            get(canonical_r, key, QQBAR(0)) for key in context.rkeys])
    f_maps = _relabeling_index_maps(
        context.fkeys, context.labels, context.automorphisms)
    r_maps = _relabeling_index_maps(
        context.rkeys, context.labels, context.automorphisms)
    offset = length(context.fkeys)
    index_maps = Vector{Int}[
        vcat(
            f_map,
            Int[index == 0 ? 0 : offset + index for index in r_map])
        for (f_map, r_map) in zip(f_maps, r_maps)]
    _minimum_orbit_signature(values, context.joint_matrix, index_maps;
        bases_by_support=context.joint_bases)
end

function _mint_spine_identity(
        level, based_ring_identity;
        f_signature = nothing,
        joint_signature = nothing)
    payload = Dict{String,Any}(
        "schema" => SPINE_KEY_SCHEMA,
        "level" => String(level),
        # Returned F/R identities remain independently mutable documents;
        # only the already-computed same-operation mathematics is reused.
        "based_ring_identity" => deepcopy(based_ring_identity),
    )
    profile = if level == "F"
        f_signature === nothing &&
            error("F identity requires its canonical orbit signature")
        joint_signature === nothing ||
            error("F identity cannot carry a joint F/R signature")
        payload["canonical_f_orbit_signature"] = String(f_signature)
        F_SPINE_PROFILE
    elseif level == "R"
        f_signature === nothing &&
            error("R identity requires its canonical F-orbit signature")
        joint_signature === nothing &&
            error("R identity requires its canonical joint F/R signature")
        payload["canonical_f_orbit_signature"] = String(f_signature)
        payload["canonical_joint_fr_orbit_signature"] =
            String(joint_signature)
        R_SPINE_PROFILE
    else
        error("unsupported scalar identity level $level")
    end
    CanonicalIdentity.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        profile,
        payload)
end

"""All canonical parent minimizers for scalar refinement identities.

This is identity mathematics, not category validity or child completeness.
One operation shares the parent calculation across every child; no persistent
cache or source/version lock is involved. Every minimizing label map is kept,
including maps with identical invariant vectors but different child actions.
"""
function refinement_identity_context(labels, unit, Nrows, F, R)
    context = _orbit_context(labels, unit, Nrows)
    context.joint_matrix === nothing &&
        error("balanced refinement identity requires a commutative based ring")
    canonical_F = _pull_f_to_canonical(F, context)
    canonical_R = _pull_r_to_canonical(R, context)
    function minimizers(joint)
        matrix = joint ? context.joint_matrix : context.fmatrix
        cache = Dict{String,Any}()
        candidates = [
            begin
                values = Nemo.QQBarFieldElem[
                    canonical_F[ntuple(i -> sigma[key[i]], 6)]
                    for key in context.fkeys]
                if joint
                    append!(values, Nemo.QQBarFieldElem[
                        canonical_R[ntuple(i -> sigma[key[i]], 3)]
                        for key in context.rkeys])
                end
                signature = _serialize_signature(
                    _canonical_lattice_signature(values, matrix, cache))
                (; sigma, signature)
            end
            for sigma in context.automorphisms]
        isempty(candidates) && error("canonical ring has no automorphism")
        signature = minimum(c.signature for c in candidates)
        expected = joint ? _joint_orbit_signature(F, R, context) :
            _f_orbit_signature(F, context)
        signature == expected.serialized ||
            error("refinement minimizers disagree with parent orbit identity")
        signature, [c.sigma for c in candidates if c.signature == signature]
    end
    fsignature, fmaps = minimizers(false)
    rsignature, rmaps = minimizers(true)
    fusion = _mint_spine_identity("F", context.based_ring_identity;
        f_signature=fsignature)
    braided = _mint_spine_identity("R", context.based_ring_identity;
        f_signature=fsignature, joint_signature=rsignature)
    (; labels=String.(labels), canonical=context,
       pivotal=(identity=fusion, minimizers=fmaps),
       balanced=(identity=braided, minimizers=rmaps))
end

"""Exact scalar child key bound to the full canonical parent envelope.

The complete minimizer-coordinate orbit is the key, never one representative
or a solver index. The caller separately proves validity and completeness.
"""
function refinement_child_identity(kind::Symbol, child, parents)
    kind in (:pivotal, :balanced) || error("unsupported refinement kind")
    child isa AbstractDict && Set(keys(child)) == Set(parents.labels) &&
        all(v -> v isa Nemo.QQBarFieldElem && !iszero(v), values(child)) ||
        error("child needs one nonzero exact coordinate per simple label")
    context = parents.canonical
    parent = getproperty(parents, kind)
    canonical_child = Dict(label => child[context.canonical_to_source[label]]
        for label in context.labels)
    coordinate_sets = Dict{String,Any}()
    for sigma in parent.minimizers
        coordinates = [Exact.serialize_qqbar(canonical_child[sigma[label]])
            for label in context.labels]
        coordinate_sets[CanonicalIdentity.canonical_json(coordinates)] = coordinates
    end
    profile = (
        object_kind="categorical_refinement_child",
        identity_profile=kind == :pivotal ? "pivotal-refinement-child-key@v1" :
            "balanced-refinement-child-key@v1",
        equivalence_ruleset=kind == :pivotal ? "equivalence@v1-parent-stabilizer@v1" :
            "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1",
        canonicalizer=CanonicalIdentity.CANONICALIZER)
    payload = Dict{String,Any}(
        "schema" => "categorical-refinement-child-key@v1",
        "kind" => String(kind),
        "coordinate_convention" => "simple-label-scalars-pullback@v1",
        "canonicalization" => "canonical-parent-signature-minimizer-orbit@v1",
        "equivalence_ruleset" => profile.equivalence_ruleset,
        "canonical_labels" => copy(context.labels),
        "parent" => Dict("schema" => "canonical-identity-reference@v1",
            "id" => parent.identity["id"], "canonical_identity" => deepcopy(parent.identity)),
        "canonical_parent_minimizer_coordinate_orbit" =>
            [coordinate_sets[key] for key in sort!(collect(keys(coordinate_sets)))])
    CanonicalIdentity.mint_registered_identity(IDENTITY_DOMAIN_REGISTRY, profile, payload)
end

function _prepare_fusion_orbit(
        labels, unit, Nd, F, Nrows, progress; braiding=nothing, context=nothing)
    _observe(progress, "SCALAR_COORDINATE_UNIVERSE", "STARTED")
    all(value <= 1 for value in values(Nd)) ||
        error("scalar orbit refuses genuine fusion multiplicity")
    fkeys, rkeys = _scalar_coordinate_universe(labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("scalar orbit input has an incomplete F universe")
    if braiding !== nothing
        length(braiding) == length(rkeys) && Set(keys(braiding)) == Set(rkeys) ||
            error("joint F/R orbit input has an incomplete R universe")
    end
    _observe(
        progress, "SCALAR_COORDINATE_UNIVERSE", "RETURNED";
        f_coordinate_count = length(fkeys),
        r_coordinate_count = braiding === nothing ? 0 : length(rkeys))

    if context === nothing
        _observe(progress, "CANONICAL_ORBIT_CONTEXT", "STARTED")
        context = _orbit_context(labels, unit, Nrows)
        _observe(progress, "CANONICAL_ORBIT_CONTEXT", "RETURNED";
            automorphism_order = length(context.automorphisms))
    end
    _observe(progress, "F_CHARACTER_LATTICE", "STARTED")
    f_signature = _f_orbit_signature(F, context)
    _observe(progress, "F_CHARACTER_LATTICE", "RETURNED")
    (; fkeys, rkeys, context, f_signature)
end

"""Exact F-only identity; category validity belongs to the upstream verifier."""
function fusion_identity(labels, unit, Nd, F, Nrows; progress=nothing)
    prepared = _prepare_fusion_orbit(labels, unit, Nd, F, Nrows, progress)
    _observe(progress, "SP2_ENVELOPE_MINT", "STARTED")
    subject = _mint_spine_identity(
        "F", prepared.context.based_ring_identity;
        f_signature=prepared.f_signature.serialized)
    _observe(progress, "SP2_ENVELOPE_MINT", "RETURNED")
    subject
end

function braided_orbit_fields(
        labels, unit, Nd, F, R, Nrows; progress = nothing)
    prepared = _prepare_fusion_orbit(
        labels, unit, Nd, F, Nrows, progress; braiding=R)
    _braided_orbit_fields(labels, unit, Nd, F, R, Nrows, prepared, progress)
end

"""Ordered identities for complete presentations with the same exact N.

The context is constructed here, once; no caller-supplied context or stored
cache is trusted. Every occurrence still receives complete coordinate and
invariant evaluation. An error returns no result prefix.
"""
function scalar_orbit_batch(presentations; fusion_only=false, progress=nothing)
    fusion_only isa Bool || error("scalar identity profile must be explicit")
    isempty(presentations) && return Dict{String,Any}[]
    labels, unit, raw_N, _F, _R = first(presentations)
    # Omitted and explicit zero coefficients define the same labelled tensor.
    Nd = Dict(key => value for (key, value) in raw_N if value != 0)
    all(p -> p[1] == labels && p[2] == unit &&
        Dict(key => value for (key, value) in p[3] if value != 0) == Nd, presentations) ||
        error("scalar identity batch changed its exact N domain")
    Nrows = Any[Any[a, b, c, value] for ((a, b, c), value) in Nd if value > 0]
    _observe(progress, "CANONICAL_ORBIT_CONTEXT", "STARTED")
    context = _orbit_context(labels, unit, Nrows)
    _observe(progress, "CANONICAL_ORBIT_CONTEXT", "RETURNED";
        automorphism_order=length(context.automorphisms))
    results = Dict{String,Any}[]
    for (index, (_labels, _unit, _Nd, F, R)) in enumerate(presentations)
        _observe(progress, "OCCURRENCE", "STARTED";
            completed=index, total=length(presentations))
        try
            fusion_only && !isempty(R) && error("F-only identity requires an explicit empty R table")
            prepared = _prepare_fusion_orbit(labels, unit, Nd, F, Nrows, progress;
                braiding=fusion_only ? nothing : R, context=context)
            if fusion_only
                _observe(progress, "SP2_ENVELOPE_MINT", "STARTED")
                push!(results, _mint_spine_identity("F", context.based_ring_identity;
                    f_signature=prepared.f_signature.serialized))
                _observe(progress, "SP2_ENVELOPE_MINT", "RETURNED")
            else
                push!(results, _braided_orbit_fields(
                    labels, unit, Nd, F, R, Nrows, prepared, progress))
            end
        catch
            _observe(progress, "OCCURRENCE", "FAILED";
                completed=index, total=length(presentations))
            rethrow()
        end
        _observe(progress, "OCCURRENCE", "RETURNED";
            completed=index, total=length(presentations))
    end
    results
end

function _braided_orbit_fields(labels, unit, Nd, F, R, Nrows, prepared, progress)
    fkeys, rkeys, context, f_signature =
        prepared.fkeys, prepared.rkeys, prepared.context, prepared.f_signature
    _observe(progress, "JOINT_CHARACTER_LATTICE", "STARTED")
    joint_signature = _joint_orbit_signature(F, R, context)
    _observe(progress, "JOINT_CHARACTER_LATTICE", "RETURNED")
    _observe(progress, "SP2_ENVELOPE_MINT", "STARTED")
    fusion_parent = _mint_spine_identity(
        "F", context.based_ring_identity;
        f_signature = f_signature.serialized)
    subject = _mint_spine_identity(
        "R", context.based_ring_identity;
        f_signature = f_signature.serialized,
        joint_signature = joint_signature.serialized)
    _observe(progress, "SP2_ENVELOPE_MINT", "RETURNED")
    nonunit = [label for label in labels if label != unit]
    scalar_gauge_vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if get(Nd, (a, b, c), 0) > 0]
    Dict{String,Any}(
        "equivalence_ruleset" => JOINT_GAUGE_RULESET,
        "fusion_parent_equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1",
        "complete_f_coordinate_universe" => true,
        "complete_r_coordinate_universe" => true,
        "complete_joint_coordinate_universe" => true,
        "scalar_f_coordinate_count" => length(fkeys),
        "scalar_r_coordinate_count" => length(rkeys),
        "joint_coordinate_count" => length(fkeys) + length(rkeys),
        "scalar_gauge_vertex_count" => length(scalar_gauge_vertices),
        "f_character_lattice_rank" =>
            f_signature.lattice_rank,
        "joint_character_lattice_rank" =>
            joint_signature.lattice_rank,
        "based_ring_automorphism_order" =>
            length(context.automorphisms),
        "fusion_semantic_parent" => fusion_parent,
        "semantic_subject" => subject,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
    )
end

end
