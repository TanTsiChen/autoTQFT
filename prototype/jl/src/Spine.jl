# Spine: the catalogue-identity CORE (ADR 0016 D5/D7) as a reusable module -- minting
# (spine_mint.jl driver) and D4 relation edges + residual-gauge computation (spine_edges.jl
# driver) share one implementation of the canonical-key machinery.  Full semantics documented
# on the functions and in the spine_mint.jl driver header.
module Spine

include(joinpath(@__DIR__, "Solve.jl"))
include(joinpath(@__DIR__, "GaugeClasses.jl"))
include(joinpath(@__DIR__, "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "IdentityDomainRegistry.jl"))
include(joinpath(@__DIR__, "CanonicalGaugeLattice.jl"))
using .Solve, .GaugeClasses
using .CanonicalIdentity
using .IdentityDomainRegistry
using .CanonicalGaugeLattice
import Nemo, JSON, SHA
const QQBAR = Nemo.QQBarField()
const BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
const BASED_RING_CANONICALIZATION =
    "unit-duality-layout-lexmin@v1"
const SPINE_KEY_SCHEMA = "spine-canonical-key@v3"

# The digest binds exact registry content, not a machine-specific path.  The
# repo-relative path remains portable, and the proposal-only activation has
# no authority to change current product identities.
const IDENTITY_DOMAIN_REGISTRY_SHA256 =
    "59630fd7729056299c6cf48e0031178b" *
    "5c5a1212344720b841e708db63d67439"
const IDENTITY_DOMAIN_REGISTRY =
    IdentityDomainRegistry.load_registry(
        normpath(joinpath(
            @__DIR__,
            "..",
            "..",
            "identity_domain_registry_proposal.json"));
        expected_sha256 = IDENTITY_DOMAIN_REGISTRY_SHA256,
        require_released = false)
const BASED_RING_PROFILE = (
    object_kind = "based_ring",
    identity_profile = BASED_RING_KEY_SCHEMA,
    equivalence_ruleset = BASED_RING_CANONICALIZATION,
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const NOCAT_SPINE_PROFILE = (
    object_kind = "categorical_spine",
    identity_profile = SPINE_KEY_SCHEMA,
    equivalence_ruleset = "autotqft-rules@0.2",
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
    equivalence_ruleset = "equivalence@v1-joint-fr-gauge@2",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const CURRENT_BRAIDED_TERMINAL_VERDICTS = (
    "MTC_pseudounitary",
    "premodular",
    "symmetric",
    "nondegenerate_braided_nonunitary",
    "degenerate_braided_nonunitary",
    "symmetric_nonunitary",
)

"""Compatibility routing for the legacy short-spine computation.

This is not category admission: released product rows still require the
successor receipt/current-view/guarded-writer vertical.  It merely prevents a
negative, nonterminal, unknown, or legacy unbound record from entering an F/R
orbit computation because of its filename.  Rejecting a child does not erase
an independently admitted fusion parent.
"""
function _spine_record_routing(kind, entry)
    get(entry, "schema", "") == "kb-entry@v2" ||
        return (false, "legacy_or_unknown_entry_schema")
    classification = get(entry, "classification", Dict{String,Any}())
    classification isa AbstractDict ||
        return (false, "invalid_classification_shape")
    type_tag = String(get(classification, "type", ""))
    profile = String(get(classification, "profile", ""))
    if kind == :parent
        return (
            type_tag == "pentagon_PROVED" &&
                profile == "fusion_cat@v1",
            "fusion_parent_requires_current_exact_routing")
    elseif kind == :child
        expected_profile =
            type_tag == "MTC_pseudounitary" ?
                "modular@v1" : "braided@v1"
        return (
            type_tag in CURRENT_BRAIDED_TERMINAL_VERDICTS &&
                profile == expected_profile,
            "braided_child_requires_current_terminal_routing")
    end
    (false, "record_role_has_no_current_spine_routing")
end

function _emit(row)
    out = get(ENV, "RESULTS_JSONL", "")
    isempty(out) && return
    open(out, "a") do fh
        JSON.print(fh, row); write(fh, "\n")
    end
end

_obj(e) = get(e, "schema", "") == "kb-entry@v2" ? e["payload"]["object"] : e["object"]

"rebuild a QQBar table from a serialized algnum dict with '|'-joined keys of arity `n`."
function _table(d, ::Val{n}) where {n}
    T = Dict{NTuple{n,String},Nemo.QQBarFieldElem}()
    for (k, x) in d
        T[NTuple{n,String}(String.(split(k, "|")))] =
            Solve.Verify.rebuild_algnum(x)
    end
    T
end

"Exactly enumerate Aut(N) through the shared gauge/orbit identity core."
ring_automorphisms(labels, unit, Nd) =
    GaugeClasses.ring_automorphisms(labels, unit, Nd)

"""(zero-pattern, kernel-invariant vector) of an ordered value vector under exponent matrix M.
`kcache` memoizes the left kernel BY SUPPORT PATTERN -- the kernel depends only on the pattern,
and a big ring's slices share few patterns (the FR_8 sweep recomputed it thousands of times)."""
function _signature(vals::Vector{Nemo.QQBarFieldElem}, M, kcache)
    support = Int[i for (i, v) in enumerate(vals) if !iszero(v)]
    K = get!(kcache, support) do
        Nemo.kernel(M[support, :])
    end
    invs = [begin
                acc = QQBAR(1)
                for (s, ki) in enumerate(support)
                    e = Int(K[j, s]); e == 0 && continue
                    acc *= vals[ki]^e
                end
                acc
            end for j in 1:Nemo.nrows(K)]
    (Tuple(i in support for i in 1:length(vals)), invs)
end

const SCALAR_GAUGE_SIGNATURE_SCHEMA =
    "scalar-gauge-orbit-signature@v2"

"""Complete scalar gauge signature using the canonical saturated lattice.

This is the accepted ADR 0023 successor primitive.  The legacy ``_signature``
above remains untouched until the coordinated identity migration so current
production-v1 addresses cannot change merely because the implementation
landed.
"""
function _canonical_lattice_signature(
        vals::Vector{Nemo.QQBarFieldElem},
        exponent_matrix::Nemo.ZZMatrix,
        kernel_cache)
    length(vals) == Nemo.nrows(exponent_matrix) ||
        error("gauge values/exponent-matrix row count mismatch")
    support = Int[
        index for (index, value) in enumerate(vals)
        if !iszero(value)
    ]
    basis = get!(kernel_cache, support) do
        CanonicalGaugeLattice.canonical_saturated_left_kernel(
            exponent_matrix[support, :])
    end
    invariants = [
        begin
            value = QQBAR(1)
            for (support_index, coordinate) in enumerate(support)
                exponent = BigInt(basis[row, support_index])
                iszero(exponent) && continue
                value *= vals[coordinate]^exponent
            end
            value
        end
        for row in 1:Nemo.nrows(basis)
    ]
    (
        support_pattern =
            Tuple(index in support for index in eachindex(vals)),
        saturated_kernel_basis = basis,
        invariant_vector = invariants,
    )
end

function _canonical_lattice_signature_document(signature)
    basis = signature.saturated_kernel_basis
    Dict{String,Any}(
        "schema" => SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "lattice_canonicalization" =>
            CanonicalGaugeLattice.CANONICALIZATION,
        "support_pattern" => Int[
            present ? 1 : 0
            for present in signature.support_pattern
        ],
        "saturated_kernel_basis" => [
            BigInt[
                BigInt(basis[row, column])
                for column in 1:Nemo.ncols(basis)
            ]
            for row in 1:Nemo.nrows(basis)
        ],
        "invariant_vector" => [
            _ser_q(value)
            for value in signature.invariant_vector
        ],
    )
end

_serialize_canonical_lattice_signature(signature) =
    Solve._cjson(
        _canonical_lattice_signature_document(signature))

function _canonical_lattice_orbit_signature(
        own_signature, relabeled_signatures)
    minimum(
        _serialize_canonical_lattice_signature(signature)
        for signature in vcat(
            [own_signature],
            [signature for (_, signature) in
             relabeled_signatures]))
end

_ser_q(v) = Solve._serialize_qqbar(v)
_ser_tab(vals) = Solve._cjson([_ser_q(v) for v in vals])
_inv_sorted(sig) = sort([_ser_q(v) for v in sig[2]]; by = Solve._cjson)
_sid(parts) = "SP-" * SHA.bytes2hex(SHA.sha256(Solve._cjson(parts)))[1:16]

function _exact_permutations(values::Vector{T}) where {T}
    isempty(values) && return [T[]]
    out = Vector{Vector{T}}()
    for index in eachindex(values)
        rest = T[
            values[other]
            for other in eachindex(values)
            if other != index
        ]
        for tail in _exact_permutations(rest)
            push!(out, vcat(T[values[index]], tail))
        end
    end
    out
end

"""Ring-isomorphism canonical content for the full-identity protocol.

The unit is sent to ``"1"`` and the non-unit tensor is minimized over every
bijection compatible with the exact dual involution.  Sparse-row order,
simple-object names, and incoming label order are therefore presentation only.
The remaining based-ring axioms stay independent L0/verifier obligations.
"""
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
    coefficients =
        Dict{Tuple{String,String,String},BigInt}()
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
            if coefficient(a, b, unit) == 1
        ]
        length(partners) == 1 &&
            all(coefficient(a, b, unit) in (0, 1) for b in labels) ||
            error("fusion-unit pairing does not define a simple dual")
        dual[a] = only(partners)
    end
    dual[unit] == unit &&
        all(dual[dual[a]] == a for a in labels) ||
        error("fusion-unit pairing is not an involution")

    nonunit = String[a for a in labels if a != unit]
    source_position =
        Dict(label => index for (index, label) in enumerate(labels))
    self_dual = String[
        label for label in nonunit if dual[label] == label
    ]
    dual_pairs = Tuple{String,String}[
        (label, dual[label])
        for label in nonunit
        if source_position[label] < source_position[dual[label]]
    ]
    length(self_dual) + 2length(dual_pairs) == length(nonunit) ||
        error("dual-orbit partition is incomplete")

    rank = length(labels)
    target_self_dual = collect(2:(1 + length(self_dual)))
    first_pair = 2 + length(self_dual)
    target_pairs = Tuple{Int,Int}[
        (first_pair + 2index, first_pair + 2index + 1)
        for index in 0:(length(dual_pairs) - 1)
    ]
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
                for (index, (left, right)) in
                        enumerate(dual_pairs)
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
                    coefficient(
                        inverse[a], inverse[b], inverse[c])
                    for a in 2:rank
                    for b in 2:rank
                    for c in 2:rank
                ]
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
            for target in 1:rank
        ],
        "canonical_cell_vector" => best_vector,
        "automorphism_order" => automorphism_order,
        "N" => canonical_rows,
    )
    (
        payload = payload,
        canonical_to_source = copy(inverse),
        source_to_canonical = copy(source_to_canonical),
    )
end

_canonical_based_ring(labels, unit, Nrows) =
    _canonical_based_ring_layout(labels, unit, Nrows).payload

function _full_based_ring_identity(labels, unit, Nrows)
    IdentityDomainRegistry.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        BASED_RING_PROFILE,
        _canonical_based_ring(labels, unit, Nrows);
        expected_registry_sha256 =
            IDENTITY_DOMAIN_REGISTRY_SHA256)
end

"""Build the one canonical based-ring coordinate system used by spine identity.

The exact gauge signature is complete only in a fixed coordinate system:
permuting the F-symbol rows also changes the integer-kernel basis returned by
the exact linear-algebra backend.  We therefore pull every `(F,R)` table to the
lexicographically canonical based-ring presentation *before* serializing its
`Aut(N) ⋉ Gauge` orbit signature.

There may be several source-to-canonical maps when the based ring has
automorphisms.  Choosing any one is harmless because the subsequent exhaustive
canonical-ring automorphism sweep minimizes over precisely the ambiguity
between those maps.
"""
function _canonical_orbit_context(labels, unit, Nrows)
    layout = _canonical_based_ring_layout(labels, unit, Nrows)
    payload = layout.payload
    canonical_labels = String.(payload["labels"])
    canonical_unit = String(payload["unit"])
    canonical_Nd = Dict{Tuple{String,String,String},BigInt}()
    for row in payload["N"]
        value = BigInt(row[4])
        canonical_Nd[(
            String(row[1]), String(row[2]), String(row[3]))] =
                value
    end
    canonical_Nc(a, b, c) =
        get(canonical_Nd, (a, b, c), 0) > 0
    fkeys = Solve.pentagon_keys(
        canonical_labels, canonical_unit, canonical_Nc)
    rkeys = NTuple{3,String}[
        (a, b, c)
        for a in canonical_labels if a != canonical_unit
        for b in canonical_labels if b != canonical_unit
        for c in canonical_labels
        if canonical_Nc(a, b, c)
    ]
    commutative = all(
        get(canonical_Nd, (a, b, c), 0) ==
            get(canonical_Nd, (b, a, c), 0)
        for a in canonical_labels,
            b in canonical_labels,
            c in canonical_labels)
    (
        layout = layout,
        labels = canonical_labels,
        unit = canonical_unit,
        Nd = canonical_Nd,
        fkeys = fkeys,
        rkeys = rkeys,
        fmatrix = GaugeClasses.gauge_matrix(
            fkeys, canonical_labels, canonical_unit, canonical_Nc),
        joint_matrix =
            commutative ?
                GaugeClasses.joint_gauge_matrix(
                    fkeys, rkeys, canonical_labels,
                    canonical_unit, canonical_Nc) :
                nothing,
        automorphisms = ring_automorphisms(
            canonical_labels, canonical_unit, canonical_Nd),
        canonical_to_source = Dict(
            string(target) => source
            for (target, source) in
                enumerate(layout.canonical_to_source)),
    )
end

function _pull_f_to_canonical(F, context)
    Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
        key => get(
            F,
            ntuple(
                index ->
                    context.canonical_to_source[key[index]],
                6),
            QQBAR(0))
        for key in context.fkeys)
end

function _pull_r_to_canonical(R, context)
    Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
        key => get(
            R,
            ntuple(
                index ->
                    context.canonical_to_source[key[index]],
                3),
            QQBAR(0))
        for key in context.rkeys)
end

"""Canonical F-orbit signature in canonical based-ring coordinates."""
function _canonical_f_orbit_signature(F, context)
    canonical_F = _pull_f_to_canonical(F, context)
    values(table) = Nemo.QQBarFieldElem[
        get(table, key, QQBAR(0))
        for key in context.fkeys
    ]
    kernel_cache = Dict{Vector{Int},Any}()
    own = _signature(
        values(canonical_F), context.fmatrix, kernel_cache)
    relabeled = [
        (
            sigma,
            _signature(
                values(GaugeClasses.relabel_table(
                    canonical_F, context.fkeys, sigma)),
                context.fmatrix,
                kernel_cache))
        for sigma in context.automorphisms
    ]
    _canon_sig(own, relabeled)
end

"""Canonical joint `(F,R)` orbit signature in canonical ring coordinates."""
function _canonical_joint_fr_orbit_signature(F, R, context)
    context.joint_matrix === nothing &&
        error(
            "joint F/R identity requires a commutative based ring")
    canonical_F = _pull_f_to_canonical(F, context)
    canonical_R = _pull_r_to_canonical(R, context)
    values(Ftable, Rtable) = vcat(
        Nemo.QQBarFieldElem[
            get(Ftable, key, QQBAR(0))
            for key in context.fkeys
        ],
        Nemo.QQBarFieldElem[
            get(Rtable, key, QQBAR(0))
            for key in context.rkeys
        ])
    kernel_cache = Dict{Vector{Int},Any}()
    own = _signature(
        values(canonical_F, canonical_R),
        context.joint_matrix,
        kernel_cache)
    relabeled = [
        (
            sigma,
            _signature(
                values(
                    GaugeClasses.relabel_table(
                        canonical_F, context.fkeys, sigma),
                    GaugeClasses.relabel_r_table(
                        canonical_R, context.rkeys, sigma)),
                context.joint_matrix,
                kernel_cache))
        for sigma in context.automorphisms
    ]
    _canon_sig(own, relabeled)
end

"""Accepted ADR 0023 F signature with a canonical saturated character basis."""
function _canonical_f_orbit_signature_v2(F, context)
    canonical_F = _pull_f_to_canonical(F, context)
    values(table) = Nemo.QQBarFieldElem[
        get(table, key, QQBAR(0))
        for key in context.fkeys
    ]
    kernel_cache = Dict{Vector{Int},Any}()
    own = _canonical_lattice_signature(
        values(canonical_F), context.fmatrix, kernel_cache)
    relabeled = [
        (
            sigma,
            _canonical_lattice_signature(
                values(GaugeClasses.relabel_table(
                    canonical_F, context.fkeys, sigma)),
                context.fmatrix,
                kernel_cache))
        for sigma in context.automorphisms
    ]
    _canonical_lattice_orbit_signature(own, relabeled)
end

"""Accepted ADR 0023 joint F/R signature with canonical saturated lattice."""
function _canonical_joint_fr_orbit_signature_v2(F, R, context)
    context.joint_matrix === nothing &&
        error(
            "joint F/R identity requires a commutative based ring")
    canonical_F = _pull_f_to_canonical(F, context)
    canonical_R = _pull_r_to_canonical(R, context)
    values(Ftable, Rtable) = vcat(
        Nemo.QQBarFieldElem[
            get(Ftable, key, QQBAR(0))
            for key in context.fkeys
        ],
        Nemo.QQBarFieldElem[
            get(Rtable, key, QQBAR(0))
            for key in context.rkeys
        ])
    kernel_cache = Dict{Vector{Int},Any}()
    own = _canonical_lattice_signature(
        values(canonical_F, canonical_R),
        context.joint_matrix,
        kernel_cache)
    relabeled = [
        (
            sigma,
            _canonical_lattice_signature(
                values(
                    GaugeClasses.relabel_table(
                        canonical_F, context.fkeys, sigma),
                    GaugeClasses.relabel_r_table(
                        canonical_R, context.rkeys, sigma)),
                context.joint_matrix,
                kernel_cache))
        for sigma in context.automorphisms
    ]
    _canonical_lattice_orbit_signature(own, relabeled)
end

function _full_spine_identity(
        level, labels, unit, Nrows;
        f_orbit_signature = nothing,
        joint_fr_orbit_signature = nothing)
    level = String(level)
    payload = Dict{String,Any}(
        "schema" => SPINE_KEY_SCHEMA,
        "level" => level,
        "based_ring_identity" =>
            _full_based_ring_identity(labels, unit, Nrows),
    )
    profile = if level == "NOCAT"
        f_orbit_signature === nothing ||
            error("NOCAT identity cannot carry an F-orbit signature")
        joint_fr_orbit_signature === nothing ||
            error("NOCAT identity cannot carry a joint F/R signature")
        NOCAT_SPINE_PROFILE
    elseif level == "F"
        f_orbit_signature === nothing &&
            error("F identity requires its canonical orbit signature")
        joint_fr_orbit_signature === nothing ||
            error("F identity cannot carry a joint F/R signature")
        payload["canonical_f_orbit_signature"] =
            String(f_orbit_signature)
        F_SPINE_PROFILE
    elseif level == "R"
        f_orbit_signature === nothing &&
            error("R identity requires its canonical F-orbit signature")
        joint_fr_orbit_signature === nothing &&
            error("R identity requires its canonical joint F/R signature")
        payload["canonical_f_orbit_signature"] =
            String(f_orbit_signature)
        payload["canonical_joint_fr_orbit_signature"] =
            String(joint_fr_orbit_signature)
        R_SPINE_PROFILE
    else
        error("unsupported spine identity level $level")
    end
    IdentityDomainRegistry.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        profile,
        payload;
        expected_registry_sha256 =
            IDENTITY_DOMAIN_REGISTRY_SHA256)
end

"""Validate and fold the append-only evidence-validity registry.

Spine is a scientific consumer, so it repeats the registry's integrity checks instead of
assuming that a separate Python audit has already run.  Any malformed sequence, payload
identity change, evidence-byte drift, or content/ID mismatch aborts catalogue construction.
"""
function _load_evidence_validity(kb)
    kb = abspath(kb)
    path = joinpath(kb, "validity_events.jsonl")
    isfile(path) || return Dict{String,Tuple{String,String}}()
    repo = dirname(kb)
    required = Set([
        "schema", "seq", "event_id", "subject_id",
        "subject_payload_sha256", "evidence_validity", "reason_code",
        "evidence"])
    evidence_required = Set(["path", "sha256", "profile", "outcome"])
    validity = Dict{String,Tuple{String,String}}()
    subject_payloads = Dict{String,String}()
    expected_seq = 1
    for line in eachline(path)
        isempty(strip(line)) &&
            error("blank line in append-only evidence-validity registry")
        event = JSON.parse(line)
        Set(String.(keys(event))) == required ||
            error("invalid evidence-validity event shape")
        get(event, "schema", "") ==
            "kb-evidence-validity-event@v1" ||
            error("unsupported evidence-validity event schema")
        Int(get(event, "seq", 0)) == expected_seq ||
            error("evidence-validity event sequence is not contiguous")
        subject = String(event["subject_id"])
        isempty(subject) &&
            error("empty evidence-validity subject")
        payload = String(event["subject_payload_sha256"])
        occursin(r"^[0-9a-f]{64}$", payload) ||
            error("invalid evidence-validity payload hash")
        status = String(event["evidence_validity"])
        status in ("VALID", "UNDER_REVIEW", "INVALIDATED") ||
            error("unsupported evidence-validity status")
        isempty(String(event["reason_code"])) &&
            error("empty evidence-validity reason code")
        evidence = event["evidence"]
        evidence isa Vector && !isempty(evidence) ||
            error("evidence-validity event lacks bound evidence")
        for ref in evidence
            Set(String.(keys(ref))) == evidence_required ||
                error("invalid evidence-validity reference shape")
            relative = String(ref["path"])
            (isempty(relative) || isabspath(relative) ||
             ".." in split(relative, '/')) &&
                error("unsafe evidence-validity reference path")
            evidence_path = normpath(
                joinpath(repo, split(relative, '/')...))
            within = relpath(evidence_path, repo)
            (within == ".." || startswith(within, "../") ||
             !isfile(evidence_path)) &&
                error("missing evidence-validity reference")
            digest = String(ref["sha256"])
            occursin(r"^[0-9a-f]{64}$", digest) ||
                error("invalid evidence-validity reference hash")
            SHA.bytes2hex(SHA.sha256(read(evidence_path))) == digest ||
                error("evidence-validity reference bytes changed")
            (isempty(String(ref["profile"])) ||
             isempty(String(ref["outcome"]))) &&
                error("incomplete evidence-validity reference")
        end
        body = Dict{String,Any}(
            String(k) => v for (k, v) in event
            if String(k) != "event_id")
        expected_id = "EV-" * SHA.bytes2hex(
            SHA.sha256(Solve._cjson(body)))[1:24]
        String(event["event_id"]) == expected_id ||
            error("evidence-validity event ID does not bind its content")
        previous = get!(subject_payloads, subject, payload)
        previous == payload ||
            error("one validity subject has multiple payload identities")
        validity[subject] = (payload, status)
        expected_seq += 1
    end
    validity
end

"""The orbit's CANONICAL signature form, member-subset independent: an Aut(N)⋉Gauge orbit is
Aut(N)·(one gauge class), so the Aut sweep of ANY single member visits every gauge class in the
orbit; the canonical form = minimal serialized (zero-pattern, ORDERED invariant vector) over that
sweep.  Ordered -- NOT the sorted multiset, which collides distinct classes (found on
FR_3_1_0_1: two orbits, one hash).  Feeds the spine id (D5)."""
function _canon_sig(own_sig, relabeled)
    cands = [Solve._cjson([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
             for s in vcat([own_sig], [sg for (_, sg) in relabeled])]
    minimum(cands)
end

"""union-find merge: i ~ j when some Aut-relabel of i's values has j's signature.  Signatures
are SERIALIZED ONCE and merged by dict lookup -- never pairwise QQBar equality (the O(n²) exact
comparison sweep was the FR_8_1_0_1 wall: ~4096 children ground a single core for hours)."""
function _orbits(n, sigs, relabeled_sigs)
    ser(s) = Solve._cjson([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
    par = collect(1:n)
    find(i) = (while par[i] != i; i = par[i]; end; i)
    idx = Dict{String,Vector{Int}}()
    for j in 1:n
        push!(get!(idx, ser(sigs[j]), Int[]), j)
    end
    for i in 1:n, (_, sg) in relabeled_sigs[i]
        for j in get(idx, ser(sg), Int[])
            i == j && continue
            par[find(i)] = find(j)
        end
    end
    byroot = Dict{Int,Vector{Int}}()
    for i in 1:n; push!(get!(byroot, find(i), Int[]), i); end
    sort(collect(values(byroot)); by = minimum)
end

function mint_ring(ring, recs)
    nocat = [e for (kind, _, e) in recs if kind == :nocat]
    n_minted = 0
    if !isempty(nocat)
        # The historical compact grade binds producer fields and witness
        # hashes, but this consumer neither reconstructs nor independently
        # replays the polynomial certificate content.  Shape checks are not
        # theorem checks.  A successor evidence profile must bring a content
        # replayer and reminted subject before this branch can mint.
        error("NOCAT:$ring is UNDER_REVIEW: content-bound independent replay " *
              "and successor-profile remint are required before spine mint")
    end
    routed = Tuple[]
    for record in recs
        kind, _, entry = record
        admitted, reason = _spine_record_routing(kind, entry)
        if admitted
            push!(routed, record)
        else
            _emit(Dict(
                "kind" => "spine_member_rejected",
                "ring" => ring,
                "entry_id" => String(get(entry, "id", "")),
                "reason" => reason,
                "authority" => "routing_only_no_category_verdict"))
        end
    end
    # ---- collect certified slices, lane-blind: deduped F tables + (F,R) records ----
    parents = [(tag, e) for (kind, tag, e) in routed if kind == :parent]
    cats    = [(tag, e) for (kind, tag, e) in routed if kind == :cat]
    childs  = [(tag, e) for (kind, tag, e) in routed if kind == :child]
    if isempty(parents) && isempty(cats)
        isempty(childs) ||
            error("routed braided child lacks its exact routed F parent")
        return n_minted
    end
    e0 = !isempty(parents) ? parents[1][2] : cats[1][2]
    obj0 = _obj(e0)
    labels = String.(obj0["labels"]); unit = String(obj0["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in obj0["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    keys6 = Solve.pentagon_keys(labels, unit, Nc)
    Ftabs = Vector{Dict{NTuple{6,String},Nemo.QQBarFieldElem}}()   # deduped F slices
    fmembers = Vector{Vector{String}}()                            # entry ids per F slice
    fidx_of = Dict{String,Int}()                                   # serialized F -> slice index
    fval(F) = Nemo.QQBarFieldElem[get(F, k, QQBAR(0)) for k in keys6]
    slice_of_parent = Dict{Int,Int}()                              # SOLVED slice k -> F index
    function fslice!(F, eid)
        key = _ser_tab(fval(F))
        i = get!(fidx_of, key) do
            push!(Ftabs, F); push!(fmembers, String[]); length(Ftabs)
        end
        push!(fmembers[i], eid)
        i
    end
    crecs = Vector{Tuple{Int,Dict{NTuple{3,String},Nemo.QQBarFieldElem},String}}()  # (fidx, R, id)
    for (k, e) in parents
        slice_of_parent[k] = fslice!(_table(_obj(e)["F"], Val(6)), e["id"])
    end
    for (_, e) in cats
        o = _obj(e)
        fi = fslice!(_table(o["F"], Val(6)), e["id"])
        R = _table(get(o, "R", Dict{String,Any}()), Val(3))
        isempty(R) || push!(crecs, (fi, R, e["id"]))
    end
    for ((fk, _), e) in childs
        haskey(slice_of_parent, fk) ||
            error("routed braided child lacks its exact routed F parent")
        push!(crecs, (slice_of_parent[fk], _table(get(_obj(e), "R", Dict{String,Any}()), Val(3)), e["id"]))
    end
    # ---- F-level orbits ----
    MF = GaugeClasses.gauge_matrix(keys6, labels, unit, Nc)
    auts = ring_automorphisms(labels, unit, Nd)
    kcF = Dict{Vector{Int},Any}()
    sigs = [_signature(fval(F), MF, kcF) for F in Ftabs]
    rel = [[(σ, _signature(fval(GaugeClasses.relabel_table(F, keys6, σ)), MF, kcF)) for σ in auts]
           for F in Ftabs]
    orbits = _orbits(length(Ftabs), sigs, rel)
    # ---- joint (F,R) machinery ----
    non = [x for x in labels if x != unit]
    rkeys = NTuple{3,String}[(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    commutative = all(get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0)
                      for a in labels, b in labels, c in labels)
    MJ = commutative && !isempty(rkeys) ?
         GaugeClasses.joint_gauge_matrix(keys6, rkeys, labels, unit, Nc) :
         nothing
    !isempty(childs) && MJ === nothing &&
        error(
            "routed braided child has no released joint F/R identity route " *
            "(including the rank-one empty-R case)")
    canonical_context =
        _canonical_orbit_context(labels, unit, obj0["N"])
    rval(R) = Nemo.QQBarFieldElem[get(R, k, QQBAR(0)) for k in rkeys]
    for orbit in orbits
        dkey(i) = (Solve._cjson(_inv_sorted(sigs[i])), _ser_tab(fval(Ftabs[i])))
        repi = argmin(Dict(i => dkey(i) for i in orbit))
        canon = _canonical_f_orbit_signature(
            Ftabs[orbit[1]], canonical_context)
        inv = _inv_sorted(sigs[repi])
        sid = _sid([obj0["N"], canon])
        full_identity = _full_spine_identity(
            "F", labels, unit, obj0["N"];
            f_orbit_signature = canon)
        mem = sort(unique(vcat((fmembers[i] for i in orbit)...)))
        _emit(Dict("kind" => "spine", "level" => "F", "spine_id" => sid, "ring" => ring,
                   "representative" => fmembers[repi][1], "members" => mem,
                   "orbit_size" => length(orbit), "aut_order" => length(auts),
                   "invariant_vector" => inv,
                   "canonical_identity" => full_identity))
        n_minted += 1
        MJ === nothing && continue
        kids = [(fi, R, id) for (fi, R, id) in crecs if fi in orbit]
        isempty(kids) && continue
        kcJ = Dict{Vector{Int},Any}()
        jval(fi, R) = vcat(fval(Ftabs[fi]), rval(R))
        jsigs = [_signature(jval(fi, R), MJ, kcJ) for (fi, R, _) in kids]
        jrel = [[(σ, begin
                      Fp = GaugeClasses.relabel_table(Ftabs[fi], keys6, σ)
                      Rp = GaugeClasses.relabel_r_table(R, rkeys, σ)
                      _signature(vcat(Nemo.QQBarFieldElem[get(Fp, k, QQBAR(0)) for k in keys6],
                                      Nemo.QQBarFieldElem[get(Rp, k, QQBAR(0)) for k in rkeys]), MJ, kcJ)
                  end) for σ in auts] for (fi, R, _) in kids]
        for jo in _orbits(length(kids), jsigs, jrel)
            jd(i) = (Solve._cjson(_inv_sorted(jsigs[i])), _ser_tab(jval(kids[i][1], kids[i][2])))
            jrep = argmin(Dict(i => jd(i) for i in jo))
            jfi, jR, _ = kids[jo[1]]
            jcanon = _canonical_joint_fr_orbit_signature(
                Ftabs[jfi], jR, canonical_context)
            jinv = _inv_sorted(jsigs[jrep])
            joint_identity = _full_spine_identity(
                "R", labels, unit, obj0["N"];
                f_orbit_signature = canon,
                joint_fr_orbit_signature = jcanon)
            _emit(Dict("kind" => "spine", "level" => "R", "spine_id" => _sid([obj0["N"], canon, jcanon]),
                       "ring" => ring, "parent_spine" => sid, "representative" => kids[jrep][3],
                       "parent_spine_identity_id" => full_identity["id"],
                       "members" => sort([kids[i][3] for i in jo]),
                       "orbit_size" => length(jo), "invariant_vector" => jinv,
                       "canonical_identity" => joint_identity,
                       "equivalence_ruleset" =>
                           GaugeClasses.JOINT_GAUGE_RULESET))
            n_minted += 1
        end
    end
    n_minted
end

function main(rings)
    kb = get(ENV, "KB_DIR", normpath(joinpath(@__DIR__, "..", "..", "..", "kb")))
    objdir = joinpath(kb, "objects")
    validity = _load_evidence_validity(kb)
    byring = Dict{String,Vector{Tuple}}()
    for fn in sort(readdir(objdir))
        endswith(fn, ".json") || continue
        path = joinpath(objdir, fn)
        entry = JSON.parsefile(path)
        if haskey(validity, String(entry["id"]))
            payload, status = validity[String(entry["id"])]
            payload == String(get(entry, "payload_sha256", "")) ||
                error("evidence-validity payload does not match KB entry")
            status == "VALID" || continue
        end
        if (m = match(r"^NOCAT__(.+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (:nocat, 0, entry))
        elseif (m = match(r"^SOLVED__(.+)__(\d+)__R(\d+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (
                :child, (parse(Int, m[2]), parse(Int, m[3])), entry))
        elseif (m = match(r"^SOLVED__(.+)__(\d+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (
                :parent, parse(Int, m[2]), entry))
        elseif (m = match(r"^(FR_[0-9_]+)__cat_(.+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (
                :cat, String(m[2]), entry))
        end
    end
    todo = isempty(rings) ? sort(collect(keys(byring))) : rings
    total = 0
    terminal_count = 0
    incomplete_count = 0
    error_count = 0
    for ring in todo
        haskey(byring, ring) || (println("SKIP $ring: no entries"); continue)
        routing_rejections = [
            (entry, reason)
            for (kind, _, entry) in byring[ring]
            for (admitted, reason) in
                (_spine_record_routing(kind, entry),)
            if !admitted
        ]
        ok = true
        t = @elapsed n = try
            mint_ring(ring, byring[ring])
        catch err
            ok = false
            error_count += 1
            _emit(Dict("kind" => "spine_error", "ring" => ring, "error" => sprint(showerror, err)))
            println(rpad(ring, 16), " ERROR: ", sprint(showerror, err)[1:min(end, 160)])
            0
        end
        # per-ring completion marker: the resume key for the budgeted campaign driver
        if ok && isempty(routing_rejections)
            _emit(Dict("kind" => "spine_ring_done", "ring" => ring, "n" => n,
                       "seconds" => round(t, digits = 1),
                       "authority" =>
                           "legacy_candidate_orbit_complete_no_admission"))
            terminal_count += 1
        elseif ok
            _emit(Dict(
                "kind" => "spine_ring_incomplete",
                "ring" => ring,
                "n" => n,
                "rejected_entry_ids" => sort(String[
                    String(get(entry, "id", ""))
                    for (entry, _) in routing_rejections]),
                "reason" =>
                    "one_or_more_inputs_have_no_current_candidate_routing",
                "authority" => "nonterminal_no_completion_authority"))
            incomplete_count += 1
        end
        total += n
        println(rpad(ring, 16), " spines=", n, "  $(round(t, digits=1))s")
        flush(stdout)
    end
    println(
        "SPINE MINT FINISHED: emitted=$total terminal=$terminal_count " *
        "incomplete=$incomplete_count errors=$error_count")
end

end # module
