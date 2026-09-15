# Spine: the catalogue-identity CORE (ADR 0016 D5/D7) as a reusable module -- minting
# (spine_mint.jl driver) and D4 relation edges + residual-gauge computation (spine_edges.jl
# driver) share one implementation of the canonical-key machinery.  Full semantics documented
# on the functions and in the spine_mint.jl driver header.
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
    ScalarIdentity.SCALAR_GAUGE_SIGNATURE_SCHEMA

_ser_q(v) = Solve.Verify.Exact.serialize_qqbar(v)
_ser_tab(vals) = Solve.canonical_json([_ser_q(v) for v in vals])
_inv_sorted(sig) = sort([_ser_q(v) for v in sig[2]]; by = Solve.canonical_json)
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
            SHA.sha256(Solve.canonical_json(body)))[1:24]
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
    cands = [Solve.canonical_json([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
             for s in vcat([own_sig], [sg for (_, sg) in relabeled])]
    minimum(cands)
end

"""union-find merge: i ~ j when some Aut-relabel of i's values has j's signature.  Signatures
are SERIALIZED ONCE and merged by dict lookup -- never pairwise QQBar equality (the O(n²) exact
comparison sweep was the FR_8_1_0_1 wall: ~4096 children ground a single core for hours)."""
function _orbits(n, sigs, relabeled_sigs)
    ser(s) = Solve.canonical_json([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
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
        dkey(i) = (Solve.canonical_json(_inv_sorted(sigs[i])), _ser_tab(fval(Ftabs[i])))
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
            jd(i) = (Solve.canonical_json(_inv_sorted(jsigs[i])), _ser_tab(jval(kids[i][1], kids[i][2])))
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
