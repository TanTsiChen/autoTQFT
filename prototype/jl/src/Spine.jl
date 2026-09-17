"""Historical short-spine identity and edge-diagnostic mathematics.

Current complete identities and refinement artifacts use ScalarIdentity
without this legacy producer path. Existing short-ID records stay unchanged;
these helpers serve historical signature controls and the separate legacy
edge/residual diagnostic, never fresh category or product admission.
"""
module Spine

include(joinpath(@__DIR__, "Solve.jl"))
include(joinpath(@__DIR__, "GaugeClasses.jl"))
include(joinpath(@__DIR__, "SpecIO.jl"))
include(joinpath(@__DIR__, "ScalarIdentity.jl"))
using .Solve, .GaugeClasses
const CanonicalIdentity = ScalarIdentity.CanonicalIdentity
const IdentityDomainRegistry = ScalarIdentity.IdentityDomainRegistry
const CanonicalGaugeLattice = ScalarIdentity.CanonicalGaugeLattice
import Nemo, JSON, SHA
const QQBAR = Nemo.QQBarField()
const BASED_RING_KEY_SCHEMA = ScalarIdentity.BASED_RING_KEY_SCHEMA
const BASED_RING_CANONICALIZATION =
    ScalarIdentity.BASED_RING_CANONICALIZATION
const SPINE_KEY_SCHEMA = ScalarIdentity.SPINE_KEY_SCHEMA

# The digest binds exact registry content, not a machine-specific path.  The
# repo-relative path remains portable, and the proposal-only activation has
# no authority to change current product identities.
const IDENTITY_DOMAIN_REGISTRY_SHA256 =
    ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256
const IDENTITY_DOMAIN_REGISTRY =
    ScalarIdentity.IDENTITY_DOMAIN_REGISTRY
const BASED_RING_PROFILE = ScalarIdentity.BASED_RING_PROFILE
const NOCAT_SPINE_PROFILE = (
    object_kind = "categorical_spine",
    identity_profile = SPINE_KEY_SCHEMA,
    equivalence_ruleset = "autotqft-rules@0.2",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const F_SPINE_PROFILE = ScalarIdentity.F_SPINE_PROFILE
const R_SPINE_PROFILE = ScalarIdentity.R_SPINE_PROFILE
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
    ScalarIdentity.SCALAR_GAUGE_SIGNATURE_SCHEMA

_ser_q(v) = Solve.Verify.Exact.serialize_qqbar(v)
_sid(parts) = "SP-" * SHA.bytes2hex(SHA.sha256(Solve.canonical_json(parts)))[1:16]

_canonical_based_ring_layout(labels, unit, Nrows) =
    ScalarIdentity._canonical_based_ring_layout(labels, unit, Nrows)

_full_based_ring_identity(labels, unit, Nrows) =
    ScalarIdentity._mint_based_ring_identity(labels, unit, Nrows)

_canonical_orbit_context(labels, unit, Nrows) =
    ScalarIdentity._orbit_context(labels, unit, Nrows)

_pull_f_to_canonical(table, context) =
    ScalarIdentity._pull_f_to_canonical(table, context)

_pull_r_to_canonical(table, context) =
    ScalarIdentity._pull_r_to_canonical(table, context)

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

_canonical_f_orbit_signature_v2(table, context) =
    ScalarIdentity._f_orbit_signature(table, context).serialized

_canonical_joint_fr_orbit_signature_v2(f_table, r_table, context) =
    ScalarIdentity._joint_orbit_signature(f_table, r_table, context).serialized

function _full_spine_identity(
        level, labels, unit, Nrows;
        f_orbit_signature = nothing,
        joint_fr_orbit_signature = nothing)
    level = String(level)
    if level != "NOCAT"
        return ScalarIdentity._mint_spine_identity(
            level, _full_based_ring_identity(labels, unit, Nrows);
            f_signature = f_orbit_signature,
            joint_signature = joint_fr_orbit_signature)
    end
    f_orbit_signature === nothing ||
        error("NOCAT identity cannot carry an F-orbit signature")
    joint_fr_orbit_signature === nothing ||
        error("NOCAT identity cannot carry a joint F/R signature")
    IdentityDomainRegistry.mint_registered_identity(
        IDENTITY_DOMAIN_REGISTRY,
        NOCAT_SPINE_PROFILE,
        Dict{String,Any}(
            "schema" => SPINE_KEY_SCHEMA,
            "level" => level,
            "based_ring_identity" =>
                _full_based_ring_identity(labels, unit, Nrows));
        expected_registry_sha256 = IDENTITY_DOMAIN_REGISTRY_SHA256)
end
"""The orbit's CANONICAL signature form, member-subset independent: an Aut(N)⋉Gauge orbit is
Aut(N)·(one gauge class), so the Aut sweep of ANY single member visits every gauge class in the
orbit; the canonical form = minimal serialized (zero-pattern, ORDERED invariant vector) over that
sweep.  Ordered -- NOT the sorted multiset, which collides distinct classes (found on
FR_3_1_0_1: two orbits, one hash).  Feeds the spine id (D5)."""
function _canon_sig(own_sig, relabeled)
    cands = [Solve.canonical_json([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
             for s in vcat([own_sig], [sg for (_, sg) in relabeled])]
    minimum(cands)
end

end # module
