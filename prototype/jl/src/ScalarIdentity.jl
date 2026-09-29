"""Exact SP2 identity for one complete scalar fusion or braided presentation.

The caller owns exact category validity.  This module owns only the complete
scalar coordinate universes and the exact
``Aut(N) ⋉ Gauge`` character-lattice invariants, and registered F/R identity
envelopes. Python's identity.spine supplies the complete canonical N layout
and Aut(N); this kernel does not repeat that search. It never solves pentagon equations, checks category validity,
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

# Preserve the exact stored domains without loading or pinning a global table.
const BASED_RING_DOMAIN = "autotqft.based-ring@isomorphism-v1"
const F_SPINE_DOMAIN = "autotqft.spine.f@equivalence-v1"
const R_SPINE_DOMAIN = "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2"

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


function _mint_based_ring_identity(payload)
    CanonicalIdentity.mint_identity(BASED_RING_DOMAIN, "BR", payload)
end

"""Decode the internal layout computed by the qualified Python N owner.

This is a data boundary, not a certificate or a public unchecked-context
identity API. Canonical minimality and complete Aut(N) belong to that owner;
the native entry additionally checks its source transport against every N row.
"""
function canonical_layout(document::AbstractDict)
    payload = document["payload"]
    labels = String.(payload["labels"])
    payload["schema"] == BASED_RING_KEY_SCHEMA &&
        payload["canonicalization"] == BASED_RING_CANONICALIZATION &&
        payload["rank"] == length(labels) &&
        labels == string.(1:length(labels)) && payload["unit"] == "1" ||
        error("canonical N labels/unit changed")
    source = String[document["canonical_to_source"][label] for label in labels]
    length(Set(source)) == length(labels) || error("canonical N source map repeats labels")
    actions = sort!([parse.(Int, String.(action))
        for action in document["canonical_automorphisms"]]; by=Tuple)
    length(actions) == payload["automorphism_order"] > 0 &&
        length(Set(Tuple.(actions))) == length(actions) &&
        all(sort(action) == collect(eachindex(labels)) && first(action) == 1 for action in actions) ||
        error("canonical N action is incomplete or malformed")
    (; payload, canonical_to_source=source, canonical_automorphisms=actions)
end

# A checked canonical layout supplies the one native gauge context.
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

function _source_orbit_context(layout, labels, unit, Nd; progress=nothing)
    _observe(progress, "GAUGE_CHARACTER_CONTEXT", "STARTED")
    context = _orbit_context(layout)
    Set(values(context.canonical_to_source)) == Set(labels) &&
        context.canonical_to_source[context.unit] == unit ||
        error("canonical N layout changed its source labels/unit")
    transported = Dict(
        (context.canonical_to_source[a], context.canonical_to_source[b],
         context.canonical_to_source[c]) => value
        for ((a,b,c), value) in context.Nd if value != 0)
    transported == Dict(key=>value for (key,value) in Nd if value != 0) ||
        error("canonical N layout changed its complete source tensor")
    _observe(progress, "GAUGE_CHARACTER_CONTEXT", "RETURNED";
        automorphism_order=length(context.automorphisms))
    context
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
        F_SPINE_DOMAIN
    elseif level == "R"
        f_signature === nothing &&
            error("R identity requires its canonical F-orbit signature")
        joint_signature === nothing &&
            error("R identity requires its canonical joint F/R signature")
        payload["canonical_f_orbit_signature"] = String(f_signature)
        payload["canonical_joint_fr_orbit_signature"] =
            String(joint_signature)
        R_SPINE_DOMAIN
    else
        error("unsupported scalar identity level $level")
    end
    CanonicalIdentity.mint_identity(profile, "SP", payload)
end

"""All canonical parent minimizers for scalar refinement identities.

This is identity mathematics, not category validity or child completeness.
One operation shares the parent calculation across every child; no persistent
cache or source/version lock is involved. Every minimizing label map is kept,
including maps with identical invariant vectors but different child actions.
"""
function refinement_identity_context(labels, unit, Nd, F, R, layout)
    context = _source_orbit_context(layout, labels, unit, Nd)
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
    domain = kind == :pivotal ?
        "autotqft.refinement.child.pivotal@equivalence-v1-parent-stabilizer" :
        "autotqft.refinement.child.balanced@equivalence-v1-joint-fr-parent-stabilizer"
    ruleset = kind == :pivotal ? "equivalence@v1-parent-stabilizer@v1" :
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1"
    payload = Dict{String,Any}(
        "schema" => "categorical-refinement-child-key@v1",
        "kind" => String(kind),
        "coordinate_convention" => "simple-label-scalars-pullback@v1",
        "canonicalization" => "canonical-parent-signature-minimizer-orbit@v1",
        "equivalence_ruleset" => ruleset,
        "canonical_labels" => copy(context.labels),
        "parent" => Dict("schema" => "canonical-identity-reference@v1",
            "id" => parent.identity["id"], "canonical_identity" => deepcopy(parent.identity)),
        "canonical_parent_minimizer_coordinate_orbit" =>
            [coordinate_sets[key] for key in sort!(collect(keys(coordinate_sets)))])
    CanonicalIdentity.mint_identity(domain, "CH", payload)
end

function _prepare_fusion_orbit(
        labels, unit, Nd, F, context, progress; braiding=nothing)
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

    _observe(progress, "F_CHARACTER_LATTICE", "STARTED")
    f_signature = _f_orbit_signature(F, context)
    _observe(progress, "F_CHARACTER_LATTICE", "RETURNED")
    (; fkeys, rkeys, context, f_signature)
end

"""Exact F-only identity; category validity belongs to the upstream verifier."""
function fusion_identity(labels, unit, Nd, F, layout; progress=nothing)
    context = _source_orbit_context(layout, labels, unit, Nd; progress=progress)
    prepared = _prepare_fusion_orbit(labels, unit, Nd, F, context, progress)
    _observe(progress, "SP2_ENVELOPE_MINT", "STARTED")
    subject = _mint_spine_identity(
        "F", prepared.context.based_ring_identity;
        f_signature=prepared.f_signature.serialized)
    _observe(progress, "SP2_ENVELOPE_MINT", "RETURNED")
    subject
end

function braided_orbit_fields(
        labels, unit, Nd, F, R, layout; progress = nothing)
    context = _source_orbit_context(layout, labels, unit, Nd; progress=progress)
    prepared = _prepare_fusion_orbit(
        labels, unit, Nd, F, context, progress; braiding=R)
    _braided_orbit_fields(labels, unit, Nd, F, R, prepared, progress)
end

"""Ordered identities for complete presentations with the same exact N.

The qualified Python owner supplies the canonical N layout once. Its source
transport is checked here against the complete labelled tensor. Every
occurrence receives complete coordinate and invariant evaluation; no result
prefix or persistent context cache is returned on failure.
"""
function scalar_orbit_batch(presentations, layout; fusion_only=false, progress=nothing)
    fusion_only isa Bool || error("scalar identity profile must be explicit")
    isempty(presentations) && return Dict{String,Any}[]
    labels, unit, raw_N, _F, _R = first(presentations)
    # Omitted and explicit zero coefficients define the same labelled tensor.
    Nd = Dict(key => value for (key, value) in raw_N if value != 0)
    all(p -> p[1] == labels && p[2] == unit &&
        Dict(key => value for (key, value) in p[3] if value != 0) == Nd, presentations) ||
        error("scalar identity batch changed its exact N domain")
    context = _source_orbit_context(layout, labels, unit, Nd; progress=progress)
    results = Dict{String,Any}[]
    for (index, (_labels, _unit, _Nd, F, R)) in enumerate(presentations)
        _observe(progress, "OCCURRENCE", "STARTED";
            completed=index, total=length(presentations))
        try
            fusion_only && !isempty(R) && error("F-only identity requires an explicit empty R table")
            prepared = _prepare_fusion_orbit(labels, unit, Nd, F, context, progress;
                braiding=fusion_only ? nothing : R)
            if fusion_only
                _observe(progress, "SP2_ENVELOPE_MINT", "STARTED")
                push!(results, _mint_spine_identity("F", context.based_ring_identity;
                    f_signature=prepared.f_signature.serialized))
                _observe(progress, "SP2_ENVELOPE_MINT", "RETURNED")
            else
                push!(results, _braided_orbit_fields(
                    labels, unit, Nd, F, R, prepared, progress))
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

function _braided_orbit_fields(labels, unit, Nd, F, R, prepared, progress)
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
