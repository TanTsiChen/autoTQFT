"""Exact SP2 identity for one complete scalar braided presentation.

The caller owns exact category validity.  This module owns only the complete
scalar coordinate universes, canonical based-ring coordinates, the exact
``Aut(N) ⋉ Gauge`` character-lattice invariants, and registered F/R identity
envelopes.  It never solves pentagon equations, checks category validity,
loads a catalogue, or grants admission/product authority.
"""
module ScalarIdentity

include(joinpath(@__DIR__, "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "IdentityDomainRegistry.jl"))
include(joinpath(@__DIR__, "CanonicalGaugeLattice.jl"))

import ..ScalarSpec: Exact
import Nemo

export braided_orbit_fields, prepare_braided_orbit_context, encode,
       SCALAR_GAUGE_SIGNATURE_SCHEMA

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
    IdentityDomainRegistry.load_registry(
        normpath(joinpath(
            @__DIR__, "..", "..",
            "identity_domain_registry_proposal.json"));
        expected_sha256 = IDENTITY_DOMAIN_REGISTRY_SHA256,
        require_released = false)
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
        fkeys, rkeys, labels, unit, multiplicity)
    fusion_matrix =
        _gauge_matrix(fkeys, labels, unit, multiplicity)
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

function _relabel_f(table, keys, automorphism)
    Dict(
        key => table[(
            automorphism[key[1]], automorphism[key[2]],
            automorphism[key[3]], automorphism[key[4]],
            automorphism[key[5]], automorphism[key[6]])]
        for key in keys
        if haskey(table, (
            automorphism[key[1]], automorphism[key[2]],
            automorphism[key[3]], automorphism[key[4]],
            automorphism[key[5]], automorphism[key[6]])))
end

function _relabel_r(table, keys, automorphism)
    Dict(
        key => table[(
            automorphism[key[1]], automorphism[key[2]],
            automorphism[key[3]])]
        for key in keys
        if haskey(table, (
            automorphism[key[1]], automorphism[key[2]],
            automorphism[key[3]])))
end

struct PreparedBraidedOrbitContext
    labelled_ring_key::Vector{UInt8}
    lattice_canonicalization::String
    orbit
    f_kernel_cache::Dict{String,Any}
    joint_kernel_cache::Dict{String,Any}
end

function _labelled_ring_key(labels, unit, Nd, Nrows)
    canonical_rows = sort(collect(
        CanonicalIdentity.canonical_json(row)
        for row in Nrows))
    encode(Dict{String,Any}(
        "schema" => "scalar-labelled-based-ring-cache-key@v1",
        "lattice_canonicalization" =>
            CanonicalGaugeLattice.CANONICALIZATION,
        "labels" => String.(labels),
        "unit" => String(unit),
        "dense_N" => BigInt[
            BigInt(get(Nd, (a, b, c), 0))
            for a in labels for b in labels for c in labels],
        "sparse_N_rows" => canonical_rows,
    ))
end

"""Prepare process-local exact lattice reuse for one labelled based ring."""
function prepare_braided_orbit_context(labels, unit, Nd, Nrows)
    PreparedBraidedOrbitContext(
        _labelled_ring_key(labels, unit, Nd, Nrows),
        CanonicalGaugeLattice.CANONICALIZATION,
        _orbit_context(labels, unit, Nrows),
        Dict{String,Any}(),
        Dict{String,Any}(),
    )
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
        support_pattern =
            Tuple(index in support for index in eachindex(values)),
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
            present ? 1 : 0
            for present in signature.support_pattern],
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

function _canonical_orbit_signature(own, relabeled)
    minimum(
        _serialize_signature(signature)
        for signature in vcat(
            [own], [signature for (_, signature) in relabeled]))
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

function _canonical_based_ring_layout(labels, unit, Nrows)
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

function _mint_based_ring_identity(labels, unit, Nrows)
    layout = _canonical_based_ring_layout(labels, unit, Nrows)
    IdentityDomainRegistry.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        BASED_RING_PROFILE,
        layout.payload;
        expected_registry_sha256 = IDENTITY_DOMAIN_REGISTRY_SHA256)
end

function _orbit_context(labels, unit, Nrows)
    layout = _canonical_based_ring_layout(labels, unit, Nrows)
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
    (
        labels = canonical_labels,
        unit = canonical_unit,
        Nd = canonical_Nd,
        fkeys = fkeys,
        rkeys = rkeys,
        fmatrix = _gauge_matrix(
            fkeys, canonical_labels, canonical_unit, multiplicity),
        joint_matrix = commutative ?
            _joint_gauge_matrix(
                fkeys, rkeys, canonical_labels,
                canonical_unit, multiplicity) : nothing,
        automorphisms = _ring_automorphisms(
            canonical_labels, canonical_unit, canonical_Nd),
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

function _f_orbit_signature(table, context, kernel_cache)
    canonical = _pull_f_to_canonical(table, context)
    values(candidate) = Nemo.QQBarFieldElem[
        get(candidate, key, QQBAR(0))
        for key in context.fkeys]
    own = _canonical_lattice_signature(
        values(canonical), context.fmatrix, kernel_cache)
    relabeled = [
        (
            automorphism,
            _canonical_lattice_signature(
                values(_relabel_f(
                    canonical, context.fkeys, automorphism)),
                context.fmatrix,
                kernel_cache))
        for automorphism in context.automorphisms]
    _canonical_orbit_signature(own, relabeled)
end

function _joint_orbit_signature(
        f_table, r_table, context, kernel_cache)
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
    own = _canonical_lattice_signature(
        values(canonical_f, canonical_r),
        context.joint_matrix, kernel_cache)
    relabeled = [
        (
            automorphism,
            _canonical_lattice_signature(
                values(
                    _relabel_f(
                        canonical_f, context.fkeys, automorphism),
                    _relabel_r(
                        canonical_r, context.rkeys, automorphism)),
                context.joint_matrix,
                kernel_cache))
        for automorphism in context.automorphisms]
    _canonical_orbit_signature(own, relabeled)
end

function _mint_spine_identity(
        level, labels, unit, Nrows;
        f_signature = nothing,
        joint_signature = nothing)
    payload = Dict{String,Any}(
        "schema" => SPINE_KEY_SCHEMA,
        "level" => String(level),
        "based_ring_identity" =>
            _mint_based_ring_identity(labels, unit, Nrows),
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
    IdentityDomainRegistry.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        profile,
        payload;
        expected_registry_sha256 = IDENTITY_DOMAIN_REGISTRY_SHA256)
end

function _signature_document(signature, label)
    document = CanonicalIdentity.loads_exact_json(signature)
    get(document, "schema", nothing) ==
        SCALAR_GAUGE_SIGNATURE_SCHEMA ||
        error("$label signature schema changed")
    get(document, "lattice_canonicalization", nothing) ==
        CanonicalGaugeLattice.CANONICALIZATION ||
        error("$label canonical lattice rule changed")
    document
end

function braided_orbit_fields(
        labels, unit, Nd, F, R, Nrows;
        progress = nothing, prepared_context = nothing)
    _observe(progress, "SCALAR_COORDINATE_UNIVERSE", "STARTED")
    all(value <= 1 for value in values(Nd)) ||
        error("joint F/R orbit refuses genuine fusion multiplicity")
    fkeys, rkeys = _scalar_coordinate_universe(labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("joint F/R orbit input has an incomplete F universe")
    length(R) == length(rkeys) && Set(keys(R)) == Set(rkeys) ||
        error("joint F/R orbit input has an incomplete R universe")
    _observe(
        progress, "SCALAR_COORDINATE_UNIVERSE", "RETURNED";
        f_coordinate_count = length(fkeys),
        r_coordinate_count = length(rkeys))

    _observe(progress, "CANONICAL_ORBIT_CONTEXT", "STARTED")
    context_started = time_ns()
    prepared = if prepared_context === nothing
        prepare_braided_orbit_context(labels, unit, Nd, Nrows)
    elseif prepared_context isa PreparedBraidedOrbitContext
        prepared_context
    else
        error("prepared scalar orbit context has the wrong type")
    end
    prepared.lattice_canonicalization ==
        CanonicalGaugeLattice.CANONICALIZATION ||
        error("prepared scalar orbit context changed lattice version")
    prepared.labelled_ring_key ==
        _labelled_ring_key(labels, unit, Nd, Nrows) ||
        error("prepared scalar orbit context has the wrong labelled ring")
    context = prepared.orbit
    _observe(
        progress, "CANONICAL_ORBIT_CONTEXT", "RETURNED";
        automorphism_order = length(context.automorphisms),
        elapsed_nanoseconds = time_ns() - context_started)
    _observe(progress, "F_CHARACTER_LATTICE", "STARTED")
    f_started = time_ns()
    f_cache_before = length(prepared.f_kernel_cache)
    f_signature = _f_orbit_signature(
        F, context, prepared.f_kernel_cache)
    f_cache_misses = length(prepared.f_kernel_cache) - f_cache_before
    orbit_evaluations = 1 + length(context.automorphisms)
    _observe(
        progress, "F_CHARACTER_LATTICE", "RETURNED";
        lattice_cache_hits = orbit_evaluations - f_cache_misses,
        lattice_cache_misses = f_cache_misses,
        lattice_cache_entries = length(prepared.f_kernel_cache),
        elapsed_nanoseconds = time_ns() - f_started)
    _observe(progress, "JOINT_CHARACTER_LATTICE", "STARTED")
    joint_started = time_ns()
    joint_cache_before = length(prepared.joint_kernel_cache)
    joint_signature = _joint_orbit_signature(
        F, R, context, prepared.joint_kernel_cache)
    joint_cache_misses =
        length(prepared.joint_kernel_cache) - joint_cache_before
    _observe(
        progress, "JOINT_CHARACTER_LATTICE", "RETURNED";
        lattice_cache_hits = orbit_evaluations - joint_cache_misses,
        lattice_cache_misses = joint_cache_misses,
        lattice_cache_entries = length(prepared.joint_kernel_cache),
        elapsed_nanoseconds = time_ns() - joint_started)
    f_document = _signature_document(
        f_signature, "joint F/R fusion parent")
    joint_document = _signature_document(
        joint_signature, "joint F/R orbit")
    _observe(progress, "SP2_ENVELOPE_MINT", "STARTED")
    fusion_parent = _mint_spine_identity(
        "F", labels, unit, Nrows;
        f_signature = f_signature)
    subject = _mint_spine_identity(
        "R", labels, unit, Nrows;
        f_signature = f_signature,
        joint_signature = joint_signature)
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
            length(f_document["saturated_kernel_basis"]),
        "joint_character_lattice_rank" =>
            length(joint_document["saturated_kernel_basis"]),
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
