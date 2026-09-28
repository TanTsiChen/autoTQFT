"""equivalence@v2 candidate-pair orbit decision (proposal-only).

Decides whether two frozen, profile-proved matrix parents on isomorphic based
rings are the same category, by the D3.4 audit's admissible pairwise route:
for each exhaustively enumerated unit-fixing based-ring isomorphism, the full
polynomial system for the gauge matrices with every determinant inverted is
consistent iff a gauge exists.  A nonempty system becomes `EQUIVALENT` only
through an extracted exact witness replayed by the separate dual-label-basis
adapter and the landed same-basis matrix-gauge checker. A complete self-braiding
trace obstruction can exclude all braided gauges without ring-map search.
Otherwise an empty system becomes `DISTINCT` only through an exact unit-ideal cofactor identity replayed without the Gröbner
engine against generators freshly rebuilt from the frozen inputs by the same
audited proposition compiler.  That replay is engine-independent but not
implementation-independent.  Everything else is nonterminal.

The system quantifies over the FULL gauge group: unit-involving F blocks are
generated from the same blockwise transform with the contract-fixed implicit
identity blocks substituted, so no strict-unit-to-full-G theorem bridge is
assumed anywhere in a terminal verdict.

scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
  (for fixed fusion data, gauge orbits are exactly the fibers of the
  equivalence quotient; the finite based-ring relabelling group completes
  monoidal equivalence)
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
  (the simultaneous F/R gauge action and the based-ring-relabelled orbit
  description support the braided terminal semantics; no claim identifying
  the full stabilizer with scalar coboundaries is imported. The search uses
  only the locally checked coboundary subgroup; every miss is nonterminal.)

This module releases no rule.  Its ruleset tag is `@proposal`, its authority
is one frozen candidate against one frozen reference, and the D3.4 global
quotient, census, exactly-once counting and catalogue re-key stay open.
"""
module MatrixEquivalence

include(joinpath(@__DIR__, "Verify.jl"))
include(joinpath(@__DIR__, "GaugeClasses.jl"))
include(joinpath(@__DIR__, "MatrixGaugeWitnessDualBasis.jl"))
include(joinpath(@__DIR__, "SparsePoly.jl"))
include(joinpath(@__DIR__, "ExactIdeals.jl"))
using .Verify
using .GaugeClasses
import .MatrixGaugeWitnessDualBasis
import .ExactIdeals
import .Verify.SpecIO: canonical_json
import .Verify: CoefficientFields
import Singular, Nemo, SHA

export decide_pair, decide_proved_pair, replay_distinct_certificate,
       witness_gauge_matrices, stderr_progress_callback,
       PAIR_SCHEMA, PAIR_RULESET

const QQBAR = Nemo.QQBarField()
const PAIR_SCHEMA = "matrix-equivalence-pair@proposal-v3"
const PAIR_RULESET =
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2"
const CERTIFICATE_SCHEMA =
    "matrix-equivalence-unit-ideal@proposal-v2"
const SUBJECT_PAIR_SCHEMA =
    "matrix-equivalence-subject-pair@proposal-v1"
const MAPPING_DIRECTION =
    MatrixGaugeWitnessDualBasis.MAPPING_DIRECTION
const GAUGE_COORDINATE_BASIS = "candidate_target"
const CLAIM_SCOPE =
    "one_frozen_candidate_one_frozen_reference_only_" *
    "no_global_quotient_no_census_no_rule_release"
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"
const _PROGRESS_VERBOSE_UNIT_COUNT = 8
const _PROGRESS_INITIAL_INTERVAL_NS = UInt64(60_000_000_000)
const _PROGRESS_MAXIMUM_INTERVAL_NS = UInt64(1_800_000_000_000)

# Proposer-only witness-search controls.  These bound ONLY the search for a
# positive witness; a miss is nonterminal (`INDETERMINATE`) and no negative
# verdict ever depends on them.
const WITNESS_SLICE_ATTEMPTS = 3

# Cheap exact positive proposals must precede the full determinant-inverted
# Gröbner decision.  This cap bounds a generic search over one nontrivial
# fusion-space basis permutation at a time.  Every hit is replayed by the
# separate exact witness checker; exhausting the cap has no negative meaning.
const STRUCTURED_PERMUTATION_WITNESS_LIMIT = 512

function _emit_progress(
        progress, phase, unit_kind, unit_id,
        ordinal::Int, count::Int, state; message = nothing)
    progress === nothing && return nothing
    try
        progress(
            String(phase), String(unit_kind), String(unit_id),
            ordinal, count, String(state); message = message)
    catch
        nothing
    end
    nothing
end

function _stderr_progress_callback(
        context; clock = time_ns,
        initial_interval_ns = _PROGRESS_INITIAL_INTERVAL_NS,
        maximum_interval_ns = _PROGRESS_MAXIMUM_INTERVAL_NS)
    initial_interval_ns isa UInt64 && initial_interval_ns > 0 ||
        error("progress initial interval must be a positive UInt64")
    maximum_interval_ns isa UInt64 &&
        maximum_interval_ns >= initial_interval_ns ||
        error("progress maximum interval must cover the initial interval")
    context_string = String(context)
    started_ns = clock()
    last_report_ns = Dict{String,UInt64}()
    report_interval_ns = Dict{String,UInt64}()
    observed_event_count = Dict{String,Int}()
    completed_phases = Set{String}()
    (phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> begin
        try
            phase_string = String(phase)
            state_string = String(state)
            ordinal_int = Int(ordinal)
            count_int = Int(count)
            now = clock()
            seen = get(observed_event_count, phase_string, 0) + 1
            observed_event_count[phase_string] = seen
            prior = get(last_report_ns, phase_string, nothing)
            interval = get(
                report_interval_ns, phase_string, initial_interval_ns)
            due = prior !== nothing && now >= prior &&
                now - prior >= interval
            first_completion = state_string == "RETURNED" &&
                ordinal_int == count_int &&
                !(phase_string in completed_phases)
            initial_small_batch =
                count_int <= _PROGRESS_VERBOSE_UNIT_COUNT &&
                seen <= 2 * max(count_int, 1)
            emit = initial_small_batch ||
                state_string == "FAILED" || prior === nothing || due ||
                first_completion
            emit || return nothing
            first_completion && push!(completed_phases, phase_string)
            if due
                report_interval_ns[phase_string] = min(
                    maximum_interval_ns,
                    interval > maximum_interval_ns ÷ 2 ?
                        maximum_interval_ns : 2 * interval)
            else
                get!(report_interval_ns, phase_string, initial_interval_ns)
            end
            last_report_ns[phase_string] = now
            elapsed_nanoseconds = Int(now - started_ns)
            document = Dict{String,Any}(
                "schema" => PROGRESS_SCHEMA,
                "lane" => "category_matrix_equivalence",
                "context" => context_string,
                "phase" => phase_string,
                "unit_kind" => String(unit_kind),
                "unit_id" => String(unit_id),
                "unit_ordinal" => ordinal_int,
                "unit_count" => count_int,
                "state" => state_string,
                "elapsed_nanoseconds" => elapsed_nanoseconds,
                "scientific_authority" => false,
                "execution_authority" => false,
                "resume_authority" => false,
                "standalone_authority" => false)
            message === nothing ||
                (document["message"] = String(message))
            # One write keeps a native Singular status fragment from landing
            # between the protocol prefix and its JSON document.
            write(
                stderr,
                string(
                    PROGRESS_PREFIX,
                    canonical_json(document), "\n"))
            flush(stderr)
        catch
            nothing
        end
        nothing
    end
end

"""Build one dynamically paced, fail-open stderr sink for an operational caller."""
stderr_progress_callback(context) = _stderr_progress_callback(context)

function _observed_singular(worker, progress)
    (progress === nothing || !ExactIdeals.NATIVE_PROTOCOL_ENABLED[]) &&
        return worker()
    redirect_stdout(stderr) do
        Singular.with_prot(worker, true)
    end
end

function _progress_stdout(worker, progress)
    progress === nothing && return worker()
    redirect_stdout(stderr) do
        worker()
    end
end

function _equation_progress(progress, unit_id)
    progress === nothing && return nothing
    event -> begin
        total = Int(event.total)
        ordinal = total <= 0 ? 1 :
            event.state == "STARTED" ? 1 :
            event.state == "FAILED" ?
                min(total, Int(event.completed) + 1) :
                min(total, max(1, Int(event.completed)))
        coordinate = if event.coordinate === nothing
            "none"
        elseif event.coordinate isa Tuple ||
               event.coordinate isa AbstractArray
            join(string.(event.coordinate), "|")
        else
            string(event.coordinate)
        end
        orientation = event.orientation === nothing ?
            "none" : string(event.orientation)
        message =
            "completed=$(event.completed)/$(event.total) " *
            "coordinate=$coordinate orientation=$orientation " *
            "elapsed_ns=$(event.elapsed_nanoseconds)"
        for (field, label) in (
                (:unique_values, "unique_values"),
                (:cache_hits, "cache_hits"),
                (:cache_misses, "cache_misses"))
            hasproperty(event, field) || continue
            message *= " $label=$(getproperty(event, field))"
        end
        unit_kind = event.phase ==
            "EXACT_SPEC_VALUE_RECONSTRUCTION" ?
            "EXACT_VALUE" : "EQUATION_PREDICATE"
        # The common progress envelope has positive ordinals; completed=0/0
        # in the message remains the exact count for an empty F/R table.
        unit_count = max(1, total)
        _emit_progress(
            progress, event.phase, unit_kind, unit_id,
            ordinal, unit_count, event.state;
            message = message)
    end
end

# ---------------------------------------------------------------------------
# result envelope

function _result(outcome, profile, proof_kind, detail;
                 evidence = Dict{String,Any}())
    Dict{String,Any}(
        "schema" => PAIR_SCHEMA,
        "ruleset" => PAIR_RULESET,
        "claim_scope" => CLAIM_SCOPE,
        "outcome" => outcome,
        "categorical_profile" => profile,
        "proof_kind" => proof_kind,
        "detail" => detail,
        "evidence" => evidence)
end

# ---------------------------------------------------------------------------
# input loading

struct PairSide
    path::String
    labels::Vector{String}
    unit::String
    fusion::Dict{NTuple{3,String},Int}
    FM::Dict{NTuple{6,String},Dict{NTuple{4,Int},Nemo.QQBarFieldElem}}
    RM::Dict{NTuple{3,String},Dict{NTuple{2,Int},Nemo.QQBarFieldElem}}
end

struct ProvedParentPairInputError <: Exception
    message::String
end

Base.showerror(io::IO, error::ProvedParentPairInputError) =
    print(io, error.message)

_parent_pair_error(message) =
    throw(ProvedParentPairInputError(message))

function _pair_side(path, loaded)
    labels, unit, Nd, FM, RM = loaded.data
    PairSide(path, labels, unit, Nd, FM, RM)
end

function _load_side(path, profile; progress = nothing, unit_id = "subject")
    # Load the exact presentation once.  The historical route parsed it once
    # inside the profile verifier and then a second time for the pair engine.
    # Reusing the same loaded object changes no predicate and avoids an
    # unnecessary exact-root reconstruction even on the standalone oracle.
    equation_progress = _equation_progress(progress, unit_id)
    loaded = Verify._load_matrix_spec_envelope(
        path; progress = equation_progress)
    fusion = Verify._verify_fusion_category_v2_loaded(
        loaded; progress = equation_progress)
    check = if profile == "fusion_category"
        fusion
    elseif fusion[1] == :PROVED
        Verify._verify_braided_after_fusion_v2_loaded(
            loaded; progress = equation_progress)
    else
        fusion
    end
    check[1] == :PROVED ||
        return (nothing, String(check[1]), String(check[2]))
    (_pair_side(path, loaded), "PROVED", "")
end

"Load exact matrix coordinates whose requested profile is already proved."
function _load_proved_side(
        path; progress = nothing, unit_id = "subject")
    # This performs the complete duplicate-key/schema/index/exact-root parse,
    # but deliberately does not replay based-ring, pentagon, or hexagon
    # predicates.  The only public caller first validates an exact positive
    # parent-pair dependency bound to these same bytes.
    _pair_side(
        path,
        Verify._load_matrix_spec_envelope(
            path; progress = _equation_progress(progress, unit_id)))
end

_nv(side::PairSide, a, b, c) = get(side.fusion, (a, b, c), 0)

"""A label-free necessary braided invariant, not an equivalence classifier.

The full gauge law R'_ab = U_ab R_ab U_ba^-1 is conjugation only when
a=b. Thus (multiplicity, trace(R_aa^c)), counted over ALL such channels,
is unchanged under arbitrary invertible gauges and object relabelling.
No pivotal/ribbon structure, common coefficient field or ring-map search
is needed. Equal multisets prove nothing; unequal ones exclude every map.
"""
function _self_braiding_traces(side::PairSide)
    counts=Dict{Tuple{Int,Nemo.QQBarFieldElem},Int}()
    for ((a,b,c),n) in side.fusion
        a==b && n>0 || continue
        value=a==side.unit ? QQBAR(n) :
            sum((side.RM[(a,a,c)][(i,i)] for i in 1:n);init=QQBAR(0))
        key=(n,value)
        counts[key]=get(counts,key,0)+1
    end
    counts
end

function _self_braiding_trace_obstruction(A::PairSide,B::PairSide)
    left,right=_self_braiding_traces(A),_self_braiding_traces(B)
    left==right && return nothing
    # Retain one exact count mismatch, not another category fingerprint or
    # duplicate database. Canonical ordering only selects a readable witness.
    witnesses=[Dict{String,Any}("multiplicity"=>n,
        "trace"=>Verify.Exact.serialize_qqbar(value),
        "candidate_count"=>get(left,(n,value),0),
        "reference_count"=>get(right,(n,value),0))
        for (n,value) in union(keys(left),keys(right))
        if get(left,(n,value),0)!=get(right,(n,value),0)]
    first(sort!(witnesses;by=canonical_json))
end

# ---------------------------------------------------------------------------
# based-ring isomorphism exhaustion (unit-fixing; colours prune only, every
# completed bijection is rechecked on the complete fusion tensor)

function _object_colour(side::PairSide, a)
    entries = sort!([
        _nv(side, a, b, c)
        for b in side.labels for c in side.labels])
    left_sums = sort!([
        sum(_nv(side, a, b, c) for c in side.labels)
        for b in side.labels])
    right_sums = sort!([
        sum(_nv(side, b, a, c) for c in side.labels)
        for b in side.labels])
    (a == side.unit, Tuple(entries),
     Tuple(left_sums), Tuple(right_sums))
end

function based_ring_isomorphisms(A::PairSide, B::PairSide)
    length(A.labels) == length(B.labels) ||
        return Vector{Dict{String,String}}()
    colours_a = Dict(
        a => _object_colour(A, a) for a in A.labels)
    colours_b = Dict(
        b => _object_colour(B, b) for b in B.labels)
    candidates = Dict(
        a => [b for b in B.labels
              if colours_a[a] == colours_b[b]]
        for a in A.labels)
    any(isempty, values(candidates)) &&
        return Vector{Dict{String,String}}()
    order = sort!(
        collect(A.labels);
        by = a -> (length(candidates[a]), a))
    out = Vector{Dict{String,String}}()
    mapping = Dict{String,String}()
    used = Set{String}()
    function visit(position)
        if position > length(order)
            all(
                _nv(A, a, b, c) ==
                    _nv(B, mapping[a], mapping[b], mapping[c])
                for a in A.labels
                for b in A.labels
                for c in A.labels) &&
                push!(out, copy(mapping))
            return
        end
        a = order[position]
        for b in candidates[a]
            b in used && continue
            (a == A.unit) == (b == B.unit) || continue
            mapping[a] = b
            push!(used, b)
            assigned = collect(keys(mapping))
            partial_ok = all(
                _nv(A, x, y, z) ==
                    _nv(B, mapping[x], mapping[y], mapping[z])
                for x in assigned
                for y in assigned
                for z in assigned)
            partial_ok && visit(position + 1)
            delete!(used, b)
            delete!(mapping, a)
        end
    end
    visit(1)
    out
end

"Mechanically validate one complete unit-fixing based-ring isomorphism."
function _valid_based_ring_isomorphism(A::PairSide, B::PairSide, sigma)
    sigma isa AbstractDict || return false
    length(A.labels) == length(B.labels) || return false
    Set(keys(sigma)) == Set(A.labels) || return false
    all(value -> value isa String, values(sigma)) || return false
    length(Set(values(sigma))) == length(A.labels) || return false
    Set(values(sigma)) == Set(B.labels) || return false
    get(sigma, A.unit, nothing) == B.unit || return false
    all(
        _nv(A, a, b, c) ==
            _nv(B, sigma[a], sigma[b], sigma[c])
        for a in A.labels for b in A.labels for c in A.labels)
end

# ---------------------------------------------------------------------------
# exact value handling

"Exact rational content of a degree-one QQBar value."
function _rational_value(value)
    Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    mp = Nemo.minpoly(Zx, value)
    Nemo.degree(mp) == 1 ||
        error("value is not rational")
    q = -Nemo.coeff(mp, 0) // Nemo.coeff(mp, 1)
    Rational{BigInt}(q)
end

"All exact values appearing in both parents (F and, when braided, R)."
function _pair_values(A::PairSide, B::PairSide, braided)
    values = Nemo.QQBarFieldElem[]
    for side in (A, B)
        for block in Base.values(side.FM),
            value in Base.values(block)
            push!(values, value)
        end
        braided || continue
        for block in Base.values(side.RM),
            value in Base.values(block)
            push!(values, value)
        end
    end
    values
end

"""Coefficients of one exact value in the `QQ[z]` presentation of the
coefficient home (`z` the embedded generator; `nothing` field means QQ)."""
function _value_coeffs(value, home)
    if haskey(home.val2field, value)
        element = home.val2field[value]
        K = home.field
        return [Rational{BigInt}(Nemo.coeff(element, i))
                for i in 0:(Nemo.degree(K) - 1)]
    end
    [_rational_value(value)]
end

"Minimal polynomial of the embedded generator as ascending QQ coefficients."
function _home_minpoly(home)
    home.field === nothing && return nothing
    K = home.field
    polynomial = Nemo.defining_polynomial(K)
    [Rational{BigInt}(Nemo.coeff(polynomial, i))
     for i in 0:Nemo.degree(polynomial)]
end

# ---------------------------------------------------------------------------
# the gauge polynomial system

struct GaugeSystem
    variables::Vector{String}
    var_index::Dict{String,Int}
    spaces::Vector{NTuple{3,String}}          # all nonzero fusion spaces
    variable_spaces::Vector{NTuple{3,String}} # spaces carrying U/V variables
    fixed_spaces::Set{NTuple{3,String}}       # strict-unit-fixed spaces
    zindex::Int                                # 0 when the field is QQ
end

_u_name(space, row, col) =
    "u|" * join(space, "|") * "|$row|$col"
_v_name(space, row, col) =
    "v|" * join(space, "|") * "|$row|$col"

"""Lay out variables for the gauge system.  `strict_unit_slice` fixes every
unit-adjacent gauge to the identity (witness search only); the full system
carries variables on every nonzero fusion space."""
function _gauge_layout(A::PairSide, home; strict_unit_slice)
    spaces = sort!([
        key for (key, multiplicity) in A.fusion
        if multiplicity > 0])
    fixed = Set{NTuple{3,String}}()
    variable_spaces = NTuple{3,String}[]
    for space in spaces
        if strict_unit_slice &&
           (space[1] == A.unit || space[2] == A.unit)
            push!(fixed, space)
        else
            push!(variable_spaces, space)
        end
    end
    variables = String[]
    for space in variable_spaces
        n = A.fusion[space]
        for row in 1:n, col in 1:n
            push!(variables, _u_name(space, row, col))
        end
    end
    for space in variable_spaces
        n = A.fusion[space]
        for row in 1:n, col in 1:n
            push!(variables, _v_name(space, row, col))
        end
    end
    zindex = 0
    if home.field !== nothing
        push!(variables, "zK")
        zindex = length(variables)
    end
    GaugeSystem(
        variables,
        Dict(name => i for (i, name) in enumerate(variables)),
        spaces, variable_spaces, fixed, zindex)
end

# sparse QQ polynomials assembled as exponent-vector => coefficient maps
const SparseGen = Dict{Vector{Int},Rational{BigInt}}

function _add_term!(p::SparseGen, exponents::Vector{Int},
                    coefficient::Rational{BigInt})
    iszero(coefficient) && return p
    current = get(p, exponents, Rational{BigInt}(0))
    total = current + coefficient
    if iszero(total)
        delete!(p, exponents)
    else
        p[exponents] = total
    end
    p
end

"One monomial in a single gauge variable (or a constant when `index == 0`)."
function _linear_exponents(system::GaugeSystem, index::Int)
    exponents = zeros(Int, length(system.variables))
    index > 0 && (exponents[index] = 1)
    exponents
end

"""A symbolic gauge entry: either an exact constant (fixed space) or one
variable index."""
struct GaugeEntry
    constant::Union{Rational{BigInt},Nothing}
    index::Int
end

function _gauge_entry(system::GaugeSystem, A::PairSide,
                      space, row, col)
    if space in system.fixed_spaces
        return GaugeEntry(
            Rational{BigInt}(row == col ? 1 : 0), 0)
    end
    GaugeEntry(
        nothing,
        system.var_index[_u_name(space, row, col)])
end

"""Multiply two symbolic gauge entries against an exact `QQ[z]` coefficient
and add the resulting monomial into `p`.  `zpow` carries the z-power of the
coefficient."""
function _add_product!(p::SparseGen, system::GaugeSystem,
                       coefficient::Rational{BigInt}, zpow::Int,
                       entries::Vector{GaugeEntry}, sign::Int)
    value = Rational{BigInt}(sign) * coefficient
    iszero(value) && return p
    exponents = zeros(Int, length(system.variables))
    zpow > 0 && (exponents[system.zindex] += zpow)
    for entry in entries
        if entry.constant !== nothing
            value *= entry.constant
            iszero(value) && return p
        else
            exponents[entry.index] += 1
        end
    end
    _add_term!(p, exponents, value)
end

"""The implicit strict-unit F block: identity under the contract-fixed
canonical path pairing whenever a, b, or c is the unit.  The enumerated
paths already force the unit-determined internal channels, so the pairing
matches the one free multiplicity index on each side."""
function _implicit_unit_entry(unit, a, b, c,
                              left, right, row, col)
    _, al, be = left[row]
    _, ga, de = right[col]
    a == unit && return be == ga ? 1 : 0
    b == unit && return be == de ? 1 : 0
    c == unit && return al == de ? 1 : 0
    error("implicit unit block requested for a non-unit triple")
end

"""Exact F block of one side as QQBar matrix entries, with implicit
strict-unit identity blocks generated for unit-involving triples."""
function _f_entry(side::PairSide, a, b, c, d,
                  left, right, row, col)
    if side.unit in (a, b, c)
        return QQBAR(_implicit_unit_entry(
            side.unit, a, b, c, left, right, row, col))
    end
    e, al, be = left[row]
    f, ga, de = right[col]
    block = get(side.FM, (a, b, c, d, e, f), nothing)
    block === nothing &&
        throw(Verify.SpecificationInputError(
            "missing F block ($a,$b,$c;$d;$e,$f)"))
    value = get(block, (al, be, ga, de), nothing)
    value === nothing &&
        throw(Verify.SpecificationInputError(
            "missing F entry ($a,$b,$c;$d) at ($al,$be,$ga,$de)"))
    value
end

_left_paths(side::PairSide, a, b, c, d) = [
    (e, al, be)
    for e in side.labels
    for al in 1:_nv(side, a, b, e)
    for be in 1:_nv(side, e, c, d)]
_right_paths(side::PairSide, a, b, c, d) = [
    (f, ga, de)
    for f in side.labels
    for ga in 1:_nv(side, b, c, f)
    for de in 1:_nv(side, a, f, d)]

"""Generate the complete pair system for one relabelling `sigma`
(candidate = target, reference = source): every F block equation
`F_cand · U_right − U_left · F_ref^sigma = 0`, the braided R equations,
and both two-sided inverse identities per variable space.  Unit-involving
blocks are included except on the strict-unit slice, where they are
identically satisfied."""
function _pair_generators(A::PairSide, B::PairSide, sigma,
                          system::GaugeSystem, home;
                          braided,
                          include_unit_blocks = true)
    generators = SparseGen[]

    minpoly = _home_minpoly(home)
    if minpoly !== nothing
        p = SparseGen()
        for (power, coefficient) in enumerate(minpoly)
            exponents = zeros(Int, length(system.variables))
            exponents[system.zindex] = power - 1
            _add_term!(p, exponents,
                       Rational{BigInt}(coefficient))
        end
        push!(generators, p)
    end

    value_coeffs(value) = _value_coeffs(value, home)

    for a in A.labels, b in A.labels, c in A.labels,
        d in A.labels
        has_unit = A.unit in (a, b, c)
        has_unit && !include_unit_blocks && continue
        left = _left_paths(A, a, b, c, d)
        isempty(left) && continue
        right = _right_paths(A, a, b, c, d)
        isempty(right) && continue
        for row in eachindex(left), col in eachindex(right)
            p = SparseGen()
            e_row = left[row][1]
            f_col = right[col][1]
            # F_cand(row, mid) * U_right(mid, col): U_right couples paths
            # with equal internal channel f.
            for mid in eachindex(right)
                f_mid, ga_mid, de_mid = right[mid]
                f_mid == f_col || continue
                value = has_unit ?
                    QQBAR(_implicit_unit_entry(
                        A.unit, a, b, c, left, right,
                        row, mid)) :
                    _f_entry(A, a, b, c, d, left, right,
                             row, mid)
                iszero(value) && continue
                entries = [
                    _gauge_entry(
                        system, A, (b, c, f_col),
                        ga_mid, right[col][2]),
                    _gauge_entry(
                        system, A, (a, f_col, d),
                        de_mid, right[col][3])]
                for (zpow, coefficient) in
                    enumerate(value_coeffs(value))
                    _add_product!(
                        p, system, coefficient, zpow - 1,
                        entries, 1)
                end
            end
            # U_left(row, mid) * F_ref^sigma(mid, col): U_left couples paths
            # with equal internal channel e.
            for mid in eachindex(left)
                e_mid, al_mid, be_mid = left[mid]
                e_mid == e_row || continue
                value = has_unit ?
                    QQBAR(_implicit_unit_entry(
                        A.unit, a, b, c, left, right,
                        mid, col)) :
                    begin
                        smap = x -> sigma[x]
                        e_s, al_s, be_s = left[mid]
                        f_s, ga_s, de_s = right[col]
                        block = get(
                            B.FM,
                            (smap(a), smap(b), smap(c),
                             smap(d), smap(e_s), smap(f_s)),
                            nothing)
                        block === nothing &&
                            throw(Verify.SpecificationInputError(
                                "missing reference F block"))
                        v = get(
                            block, (al_s, be_s, ga_s, de_s),
                            nothing)
                        v === nothing &&
                            throw(Verify.SpecificationInputError(
                                "missing reference F entry"))
                        v
                    end
                iszero(value) && continue
                entries = [
                    _gauge_entry(
                        system, A, (a, b, e_row),
                        left[row][2], al_mid),
                    _gauge_entry(
                        system, A, (e_row, c, d),
                        left[row][3], be_mid)]
                for (zpow, coefficient) in
                    enumerate(value_coeffs(value))
                    _add_product!(
                        p, system, coefficient, zpow - 1,
                        entries, -1)
                end
            end
            isempty(p) || push!(generators, p)
        end
    end

    if braided
        nonunit = [x for x in A.labels if x != A.unit]
        for a in nonunit, b in nonunit, c in A.labels
            n = _nv(A, a, b, c)
            n == 0 && continue
            cand = get(A.RM, (a, b, c), nothing)
            src = get(
                B.RM, (sigma[a], sigma[b], sigma[c]),
                nothing)
            (cand === nothing || src === nothing) &&
                throw(Verify.SpecificationInputError(
                    "missing R block for the braided profile"))
            for row in 1:n, col in 1:n
                p = SparseGen()
                # R_cand(row, mid) * U(b,a,c)(mid, col)
                for mid in 1:n
                    value = cand[(row, mid)]
                    iszero(value) && continue
                    entries = [_gauge_entry(
                        system, A, (b, a, c), mid, col)]
                    for (zpow, coefficient) in
                        enumerate(_value_coeffs(value, home))
                        _add_product!(
                            p, system, coefficient, zpow - 1,
                            entries, 1)
                    end
                end
                # U(a,b,c)(row, mid) * R_ref^sigma(mid, col)
                for mid in 1:n
                    value = src[(mid, col)]
                    iszero(value) && continue
                    entries = [_gauge_entry(
                        system, A, (a, b, c), row, mid)]
                    for (zpow, coefficient) in
                        enumerate(_value_coeffs(value, home))
                        _add_product!(
                            p, system, coefficient, zpow - 1,
                            entries, -1)
                    end
                end
                isempty(p) || push!(generators, p)
            end
        end
    end

    # two-sided inverse identities: U V = V U = I on every variable space
    for space in system.variable_spaces
        n = A.fusion[space]
        for (first_name, second_name) in
            ((_u_name, _v_name), (_v_name, _u_name))
            for row in 1:n, col in 1:n
                p = SparseGen()
                for mid in 1:n
                    exponents = zeros(
                        Int, length(system.variables))
                    exponents[system.var_index[
                        first_name(space, row, mid)]] += 1
                    exponents[system.var_index[
                        second_name(space, mid, col)]] += 1
                    _add_term!(p, exponents,
                               Rational{BigInt}(1))
                end
                row == col &&
                    _add_term!(
                        p,
                        zeros(Int, length(system.variables)),
                        Rational{BigInt}(-1))
                isempty(p) || push!(generators, p)
            end
        end
    end

    generators
end

# ---------------------------------------------------------------------------
# Singular bridge

function _singular_ring(system::GaugeSystem; ordering)
    Singular.polynomial_ring(
        Singular.QQ, system.variables;
        ordering = ordering)
end

function _singular_poly(R, generator::SparseGen)
    builder = Singular.MPolyBuildCtx(R)
    for (exponents, coefficient) in
        sort!(collect(generator); by = first)
        Singular.push_term!(
            builder,
            Singular.QQ(coefficient),
            exponents)
    end
    Singular.finish(builder)
end

function _unit_basis_index(G)
    for i in 1:Singular.ngens(G)
        p = G[i]
        iszero(p) && continue
        if all(
            all(iszero, exponents)
            for exponents in Singular.exponent_vectors(p))
            return i
        end
    end
    nothing
end

_is_unit_ideal(G) = _unit_basis_index(G) !== nothing

# ---------------------------------------------------------------------------
# serialization

function _serialize_sparse(generator::SparseGen)
    Any[
        Any[
            string(numerator(coefficient)) * "/" *
            string(denominator(coefficient)),
            Any[exponents...]]
        for (exponents, coefficient) in
            sort!(collect(generator); by = first)]
end

function _parse_rational(text)
    pieces = split(String(text), "/")
    length(pieces) == 2 ||
        error("certificate coefficient is not p/q")
    numerator = parse(BigInt, pieces[1])
    denominator = parse(BigInt, pieces[2])
    denominator > 0 ||
        error("certificate coefficient has a nonpositive denominator")
    numerator // denominator
end

function _parse_sparse(serialized, nvars)
    p = SparseGen()
    for term in serialized
        length(term) == 2 ||
            error("certificate polynomial term is malformed")
        exponents = Int[Int(x) for x in term[2]]
        length(exponents) == nvars ||
            error("certificate exponent width is wrong")
        all(x -> x >= 0, exponents) ||
            error("certificate exponent is negative")
        _add_term!(p, exponents, _parse_rational(term[1]))
    end
    p
end

_sparse_to_spoly(p::SparseGen, nvars) =
    SparsePolys.SPoly{Rational{BigInt}}(
        nvars,
        Dict(
            copy(exponents) => coefficient
            for (exponents, coefficient) in p))

function _singular_to_sparse(p, nvars)
    out = SparseGen()
    for (exponents, coefficient) in zip(
            Singular.exponent_vectors(p),
            Singular.coefficients(p))
        _add_term!(
            out, Int[exponents...],
            Rational{BigInt}(Singular.QQ(coefficient)))
    end
    out
end

function _file_sha256(path)
    open(path, "r") do io
        SHA.bytes2hex(SHA.sha256(io))
    end
end

"Bind one caller-owned exact input without persisting another local copy."
function _subject_binding(path, role)
    Dict{String,Any}(
        "schema" => "exact-input-byte-binding@proposal-v1",
        "role" => role,
        "media_type" => "application/json",
        "byte_count" => filesize(path),
        "digest_algorithm" => "sha256",
        "sha256" => _file_sha256(path))
end

function _subject_pair(candidate_path, reference_path)
    Dict{String,Any}(
        "schema" => SUBJECT_PAIR_SCHEMA,
        "candidate" => _subject_binding(
            candidate_path, "candidate"),
        "reference" => _subject_binding(
            reference_path, "reference"))
end

function _subject_unchanged(path, binding)
    filesize(path) == binding["byte_count"] &&
        _file_sha256(path) == binding["sha256"]
end

function _subject_pair_unchanged(
        candidate_path, reference_path, subjects)
    _subject_unchanged(
        candidate_path, subjects["candidate"]) &&
        _subject_unchanged(
            reference_path, subjects["reference"])
end

function _validate_parent_artifact_reference(
        reference, label; expected_schema = nothing)
    reference isa AbstractDict ||
        _parent_pair_error("$label artifact reference is absent")
    Set(keys(reference)) == Set([
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256"]) ||
        _parent_pair_error("$label artifact-reference fields changed")
    reference["schema"] == "scientific-artifact-reference@v1" ||
        _parent_pair_error("$label artifact-reference schema changed")
    reference["artifact_id"] isa AbstractString ||
        _parent_pair_error("$label artifact identity is not a string")
    reference["artifact_schema"] isa AbstractString ||
        _parent_pair_error("$label artifact schema is not a string")
    expected_schema === nothing ||
        reference["artifact_schema"] == expected_schema ||
        _parent_pair_error("$label artifact schema changed")
    reference["media_type"] == "application/json" ||
        _parent_pair_error("$label artifact is not exact JSON")
    count = reference["byte_count"]
    count isa Integer && !(count isa Bool) && count >= 0 ||
        _parent_pair_error("$label byte count is invalid")
    digest = reference["sha256"]
    digest isa AbstractString &&
        occursin(r"^[0-9a-f]{64}$", digest) ||
        _parent_pair_error("$label digest is invalid")
    nothing
end

function _validate_proved_parent_pair(
        pair_path, candidate_path, reference_path, profile)
    pair = Verify.load_spec_document(pair_path)
    pair isa AbstractDict ||
        _parent_pair_error("proved-parent pair is not an object")
    Set(keys(pair)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "pair_id",
        "body"]) ||
        _parent_pair_error("proved-parent pair fields changed")
    pair["schema"] ==
        "scientific-exact-presentation-pair@v1-candidate" ||
        _parent_pair_error("unsupported proved-parent pair schema")
    pair["canonicalizer"] == "autotqft-exact-json@v1" ||
        _parent_pair_error("proved-parent pair canonicalizer changed")
    pair["digest_algorithm"] == "sha256" ||
        _parent_pair_error("proved-parent pair digest algorithm changed")
    pair_id = pair["pair_id"]
    pair_id isa AbstractString &&
        occursin(r"^exact-presentation-pair-sha256-[0-9a-f]{64}$", pair_id) ||
        _parent_pair_error("proved-parent pair identity is malformed")

    body = pair["body"]
    body isa AbstractDict ||
        _parent_pair_error("proved-parent pair body is absent")
    Set(keys(body)) == Set([
        "authority", "categorical_profile",
        "member_proposition_profile", "members", "pair_semantics",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "exact_equivalence_authority", "global_quotient_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority"]) ||
        _parent_pair_error("proved-parent pair body fields changed")
    body["authority"] ==
        "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer" ||
        _parent_pair_error("proved-parent pair authority changed")
    body["categorical_profile"] == profile ||
        _parent_pair_error("proved-parent pair profile changed")
    accepted_parent_profiles = profile == "fusion_category" ?
        Set([
            "fusion-category-validity@v1",
            "braided-fusion-category-validity@v1"]) :
        Set(["braided-fusion-category-validity@v1"])
    body["member_proposition_profile"] in accepted_parent_profiles ||
        _parent_pair_error(
            "proved-parent proposition is too weak for this pair")
    body["pair_semantics"] ==
        "one_unordered_pair_of_proved_presentations" ||
        _parent_pair_error("proved-parent pair semantics changed")
    body["scientific_verdict"] == "NONE" ||
        _parent_pair_error("proved-parent input acquired a verdict")
    for key in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        body[key] === false ||
            _parent_pair_error(
                "proved-parent input acquired forbidden authority at $key")
    end
    members = body["members"]
    members isa AbstractVector && length(members) == 2 ||
        _parent_pair_error(
            "proved-parent pair requires exactly two members")
    ordering = Tuple{String,String}[]
    subject_bindings = Tuple{Int,String}[]
    for row in members
        row isa AbstractDict && Set(keys(row)) == Set([
            "subject", "parent_receipt", "parent_receipt_id"]) ||
            _parent_pair_error("proved-parent pair member fields changed")
        subject = row["subject"]
        receipt = row["parent_receipt"]
        _validate_parent_artifact_reference(subject, "proved parent subject")
        _validate_parent_artifact_reference(
            receipt, "proved parent receipt";
            expected_schema =
                "scientific-verification-receipt@v1-candidate")
        receipt_id = row["parent_receipt_id"]
        receipt_id isa AbstractString &&
            receipt["artifact_id"] == receipt_id ||
            _parent_pair_error("proved-parent receipt identity changed")
        push!(ordering, (
            String(subject["artifact_id"]), String(receipt_id)))
        push!(subject_bindings, (
            Int(subject["byte_count"]), String(subject["sha256"])))
    end
    ordering == sort(ordering) ||
        _parent_pair_error("proved-parent pair members are not canonical")
    length(unique(first.(ordering))) == 2 ||
        _parent_pair_error("proved-parent pair repeats a subject")
    length(unique(last.(ordering))) == 2 ||
        _parent_pair_error("proved-parent pair repeats a receipt")
    expected_subjects = sort([
        (filesize(path), _file_sha256(path))
        for path in (candidate_path, reference_path)])
    sort(subject_bindings) == expected_subjects ||
        _parent_pair_error(
            "proved-parent pair subjects differ from the exact input bytes")
    pair
end

function _attach_proved_parent_evidence!(result, pair, pair_sha256)
    body = pair["body"]
    evidence = result["evidence"]
    evidence["proved_parent_receipt_mode"] = true
    evidence["frozen_pair_id"] = pair["pair_id"]
    evidence["frozen_pair_sha256"] = pair_sha256
    evidence["parent_receipt_ids"] = sort([
        row["parent_receipt_id"] for row in body["members"]])
    evidence[
        "closed_object_proposition_consumed_from_parent_receipts"] =
        body["member_proposition_profile"]
    evidence["repeated_object_verification_skipped"] = true
    evidence["global_quotient_claimed"] = false
    result
end

function _field_descriptor(home)
    home.field === nothing && return "QQ"
    home.descriptor
end

# ---------------------------------------------------------------------------
# DISTINCT: unit-ideal certificate per relabelling

function _unit_ideal_certificate(A, B, sigma, system,
                                 generators, R, I, home,
                                 braided;
                                 progress = nothing,
                                 unit_id = "relabeling")
    _emit_progress(
        progress, "UNIT_IDEAL_TRACKED_BASIS", "RELABELING",
        unit_id, 1, 1, "STARTED";
        message =
            "variables=$(length(system.variables)) " *
            "generators=$(length(generators))")
    started = time_ns()
    row = try
        # This path is reached only after the ordinary, untracked basis has
        # proved inconsistency.  Recompute with provenance here rather than
        # imposing tracked transformations on every consistent gauge system.
        tracked_basis, transformation = _observed_singular(
            () -> ExactIdeals.lift_std_sparse(I), progress)
        constant_index = _unit_basis_index(tracked_basis)
        constant_index === nothing &&
            error("tracked standard basis did not reproduce the unit ideal")
        constant = tracked_basis[constant_index]
        tracked_row = Array(transformation[constant_index])
        length(tracked_row) == length(generators) ||
            error("tracked unit-ideal cofactor row width is wrong")
        normalized = [cofactor / constant for cofactor in tracked_row]
        # Check the exact identity in-engine before anything is serialized.
        acc = zero(R)
        for (i, cofactor) in enumerate(normalized)
            iszero(cofactor) && continue
            acc += cofactor * _singular_poly(R, generators[i])
        end
        acc == one(R) ||
            error("tracked unit-ideal cofactor identity failed in-engine")
        _emit_progress(
            progress, "UNIT_IDEAL_TRACKED_BASIS", "RELABELING",
            unit_id, 1, 1, "RETURNED";
            message =
                "variables=$(length(system.variables)) " *
                "generators=$(length(generators)) " *
                "basis=$(Singular.ngens(tracked_basis)) " *
                "constant_row=$constant_index " *
                "elapsed_ns=$(time_ns() - started)")
        normalized
    catch error
        _emit_progress(
            progress, "UNIT_IDEAL_TRACKED_BASIS", "RELABELING",
            unit_id, 1, 1, "FAILED";
            message =
                "variables=$(length(system.variables)) " *
                "generators=$(length(generators)) " *
                "elapsed_ns=$(time_ns() - started)")
        rethrow(error)
    end
    cofactors = Dict{String,Any}()
    for (i, cofactor) in enumerate(row)
        iszero(cofactor) && continue
        cofactors[string(i)] = _serialize_sparse(
            _singular_to_sparse(
                cofactor, length(system.variables)))
    end
    Dict{String,Any}(
        "schema" => CERTIFICATE_SCHEMA,
        "ruleset" => PAIR_RULESET,
        "mapping_direction" => MAPPING_DIRECTION,
        "target_to_source_labels" => Dict(
            label => sigma[label] for label in A.labels),
        "polynomial_coordinate_basis" =>
            GAUGE_COORDINATE_BASIS,
        "profile_braided" => braided,
        "variables" => copy(system.variables),
        "coeff_field" => _field_descriptor(home),
        "generator_encoding" => "sparse_qq_stream@v1",
        "generators" => Any[
            _serialize_sparse(generator)
            for generator in generators],
        "cofactors" => cofactors,
        "candidate_sha256" => _file_sha256(A.path),
        "reference_sha256" => _file_sha256(B.path))
end

"""Replay one DISTINCT certificate without the Gröbner engine.

The trusted proposition compiler rebuilds the generators from frozen inputs,
requires exact agreement with the serialized stream, and verifies
`1 = sum c_i f_i` by sparse exact arithmetic.  This separates the certificate
checker from Singular, but deliberately does not claim an implementation-
independent reconstruction of the categorical equations.
"""
function _replay_distinct_certificate_loaded(
        A::PairSide, B::PairSide, certificate)
    try
        certificate isa AbstractDict || return false
        String(certificate["schema"]) ==
            CERTIFICATE_SCHEMA || return false
        String(certificate["ruleset"]) ==
            PAIR_RULESET || return false
        String(certificate["generator_encoding"]) ==
            "sparse_qq_stream@v1" || return false
        String(certificate["mapping_direction"]) ==
            MAPPING_DIRECTION || return false
        String(certificate["polynomial_coordinate_basis"]) ==
            GAUGE_COORDINATE_BASIS || return false
        certificate["profile_braided"] isa Bool || return false
        _file_sha256(A.path) ==
            String(certificate["candidate_sha256"]) ||
            return false
        _file_sha256(B.path) ==
            String(certificate["reference_sha256"]) ||
            return false
        profile = Bool(certificate["profile_braided"]) ?
            "braided_fusion_category" : "fusion_category"
        sigma = Dict(
            String(key) => String(value)
            for (key, value) in
                certificate["target_to_source_labels"])
        _valid_based_ring_isomorphism(A, B, sigma) || return false
        braided = profile == "braided_fusion_category"
        home = CoefficientFields.coefficient_home_from_descriptor(
            _pair_values(A, B, braided),
            certificate["coeff_field"])
        system = _gauge_layout(
            A, home; strict_unit_slice = false)
        [String(name) for name in
         certificate["variables"]] == system.variables ||
            return false
        nvars = length(system.variables)
        rebuilt = _pair_generators(
            A, B, sigma, system, home;
            braided = braided,
            include_unit_blocks = true)
        declared = certificate["generators"]
        length(declared) == length(rebuilt) || return false
        for (serialized, generator) in zip(declared, rebuilt)
            _parse_sparse(serialized, nvars) == generator ||
                return false
        end
        acc = SparsePolys.spzero(
            Rational{BigInt}, nvars)
        for (key, serialized) in certificate["cofactors"]
            index = parse(Int, String(key))
            1 <= index <= length(rebuilt) || return false
            cofactor = _sparse_to_spoly(
                _parse_sparse(serialized, nvars), nvars)
            acc = acc + cofactor * _sparse_to_spoly(
                rebuilt[index], nvars)
        end
        acc == SparsePolys.spconst(
            nvars, Rational{BigInt}(1)) || return false
        # Detect replacement during a long replay. Production callers should
        # supply content-addressed immutable paths; this pre/post identity
        # check fails closed without adding per-pair temporary-file writes.
        _file_sha256(A.path) ==
            String(certificate["candidate_sha256"]) &&
            _file_sha256(B.path) ==
                String(certificate["reference_sha256"])
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) &&
            rethrow()
        false
    end
end

function _replay_distinct_certificate_bound(
        candidate_path, reference_path, certificate)
    try
        certificate isa AbstractDict || return false
        # Direct indexing deliberately preserves operational exceptions from
        # a certificate provider.  OOM/interrupt must never collapse into a
        # scientific certificate rejection.
        String(certificate["schema"]) == CERTIFICATE_SCHEMA ||
            return false
        profile_braided = certificate["profile_braided"]
        profile = profile_braided === true ?
            "braided_fusion_category" :
            profile_braided === false ?
            "fusion_category" : nothing
        profile === nothing && return false
        A, _, _ = _load_side(candidate_path, profile)
        B, _, _ = _load_side(reference_path, profile)
        (A === nothing || B === nothing) && return false
        _replay_distinct_certificate_loaded(A, B, certificate)
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) &&
            rethrow()
        false
    end
end

"Check one certificate against stable, exact caller-owned input bytes."
function replay_distinct_certificate(
        candidate_path, reference_path, certificate)
    _replay_distinct_certificate_bound(
        candidate_path, reference_path, certificate)
end

# ---------------------------------------------------------------------------
# EQUIVALENT: witness search (proposer-only; misses are nonterminal)

"""Choose independent coboundary weights among one-dimensional fusion spaces.

The scalar gauge zeta(a)zeta(b)/zeta(c) fixes F/R: both triple-tree factors
are zeta(a)zeta(b)zeta(c)/zeta(d), and the two R factors agree. This proves
subgroup containment, not a description of the full stabilizer. Available
one-dimensional spaces may not span the full weight rank. Anchoring selected
entries to one restricts only witness proposal, never a negative decision.
"""
function _torus_anchor_spaces(A::PairSide, system::GaugeSystem)
    nonunit = [x for x in A.labels if x != A.unit]
    index = Dict(x => i for (i, x) in enumerate(nonunit))
    weight(space) = begin
        w = zeros(Int, length(nonunit))
        haskey(index, space[1]) && (w[index[space[1]]] += 1)
        haskey(index, space[2]) && (w[index[space[2]]] += 1)
        haskey(index, space[3]) && (w[index[space[3]]] -= 1)
        w
    end
    all_weights = [weight(space)
                   for space in system.variable_spaces]
    isempty(all_weights) && return NTuple{3,String}[]
    matrix_of(rows) = Nemo.matrix(
        Nemo.QQ,
        [Rational{BigInt}(rows[i][j])
         for i in eachindex(rows),
             j in eachindex(nonunit)])
    target_rank = Nemo.rank(matrix_of(all_weights))
    anchors = NTuple{3,String}[]
    selected = Vector{Vector{Int}}()
    for space in system.variable_spaces
        A.fusion[space] == 1 || continue
        candidate = vcat(selected, [weight(space)])
        if Nemo.rank(matrix_of(candidate)) > length(selected)
            push!(anchors, space)
            push!(selected, weight(space))
            length(selected) == target_rank && break
        end
    end
    anchors
end

"""Deterministic extra affine slice generators for one retry attempt.
Constants come from a fixed integer recurrence; they restrict only the
proposer's search."""
function _extra_slice(system::GaugeSystem, attempt::Int,
                      count::Int)
    generators = SparseGen[]
    state = 1009 * attempt + 7
    nextval() = (state = mod(state * 31 + 17, 1013); state + 1)
    for _ in 1:count
        p = SparseGen()
        for index in eachindex(system.variables)
            index == system.zindex && continue
            coefficient = Rational{BigInt}(nextval() % 13 - 6)
            iszero(coefficient) && continue
            _add_term!(
                p, _linear_exponents(system, index),
                coefficient)
        end
        _add_term!(
            p, zeros(Int, length(system.variables)),
            Rational{BigInt}(-(nextval() % 11 + 1)))
        push!(generators, p)
    end
    generators
end

function _full_gauge_dict(A::PairSide, assignment)
    gauge = Dict{NTuple{3,String},Any}()
    for (space, multiplicity) in A.fusion
        multiplicity > 0 || continue
        gauge[space] = Nemo.identity_matrix(
            QQBAR, multiplicity)
    end
    for (space, block) in assignment
        gauge[space] = block
    end
    gauge
end

"Advance one integer vector to its next lexicographic permutation."
function _next_lexicographic_permutation!(values::Vector{Int})
    pivot = length(values) - 1
    while pivot >= 1 && values[pivot] >= values[pivot + 1]
        pivot -= 1
    end
    pivot == 0 && return false
    successor = length(values)
    while values[successor] <= values[pivot]
        successor -= 1
    end
    values[pivot], values[successor] =
        values[successor], values[pivot]
    reverse!(values, pivot + 1, length(values))
    true
end

"""Try bounded exact permutation gauges before any Gröbner calculation.

The proposal changes one multiplicity-greater-than-one fusion-space basis at
a time and leaves every other gauge block equal to the identity.  It is
deliberately incomplete: a miss or budget exhaustion is nonterminal.  A hit
is returned only after the separate dual-basis exact witness replay proves
the complete F/R transformation for the selected based-ring relabelling.
"""
function _structured_permutation_witness(
        A::PairSide, B::PairSide, sigma;
        braided, maximum_attempts::Int)
    maximum_attempts >= 0 ||
        error("structured permutation witness budget is negative")
    attempts = 0
    spaces = sort([
        space for (space, multiplicity) in A.fusion
        if multiplicity > 1])
    for space in spaces
        multiplicity = A.fusion[space]
        permutation = collect(1:multiplicity)
        while _next_lexicographic_permutation!(permutation)
            attempts >= maximum_attempts &&
                return nothing, attempts, true
            block = Nemo.zero_matrix(
                QQBAR, multiplicity, multiplicity)
            for row in 1:multiplicity
                block[row, permutation[row]] = QQBAR(1)
            end
            gauge = _full_gauge_dict(
                A,
                Dict{NTuple{3,String},Any}(space => block))
            replay =
                MatrixGaugeWitnessDualBasis.verify_matrix_parent_gauge_witness_dual_basis(
                    A.labels, A.unit, A.fusion,
                    B.labels, B.unit, B.fusion,
                    B.FM, braided ? B.RM : nothing,
                    A.FM, braided ? A.RM : nothing,
                    sigma, gauge)
            attempts += 1
            replay[1] == :PROVED &&
                return gauge, attempts, false
        end
    end
    nothing, attempts, false
end

"""Run the pair-wide bounded structured permutation proposer exactly once.

The producer and persisted replayer share this deterministic enumeration so
the serialized search-route label cannot drift from the actual pre-Gröbner
state.  The returned witness remains positive-only; `nothing` has no negative
meaning.
"""
function _structured_permutation_pair_witness(
        A::PairSide, B::PairSide, isomorphisms;
        braided, progress = nothing)
    any(multiplicity > 1 for multiplicity in values(A.fusion)) ||
        return nothing
    structured_attempts = 0
    isomorphism_count = length(isomorphisms)
    for (ordinal, sigma) in enumerate(isomorphisms)
        remaining =
            STRUCTURED_PERMUTATION_WITNESS_LIMIT -
            structured_attempts
        remaining <= 0 && break
        unit_id = "relabeling-" * lpad(string(ordinal), 6, '0')
        _emit_progress(
            progress, "STRUCTURED_PERMUTATION_GAUGE_REPLAY",
            "RELABELING", unit_id,
            ordinal, isomorphism_count, "STARTED";
            message =
                "remaining_budget=$remaining pair_budget=" *
                string(STRUCTURED_PERMUTATION_WITNESS_LIMIT))
        structured_started = time_ns()
        gauge, attempts, truncated =
            _structured_permutation_witness(
                A, B, sigma;
                braided = braided,
                maximum_attempts = remaining)
        structured_attempts += attempts
        matched = gauge !== nothing
        _emit_progress(
            progress, "STRUCTURED_PERMUTATION_GAUGE_REPLAY",
            "RELABELING", unit_id,
            ordinal, isomorphism_count, "RETURNED";
            message =
                "attempts=$attempts " *
                "cumulative_attempts=$structured_attempts " *
                "matched=$matched truncated=$truncated " *
                "elapsed_ns=$(time_ns() - structured_started)")
        matched && return (sigma = sigma, gauge = gauge)
        truncated && break
    end
    nothing
end

function _assignment_from_solution(A::PairSide, system,
                                   solution)
    assignment = Dict{NTuple{3,String},Any}()
    for space in system.variable_spaces
        n = A.fusion[space]
        block = Nemo.zero_matrix(QQBAR, n, n)
        for row in 1:n, col in 1:n
            index = system.var_index[
                _u_name(space, row, col)]
            block[row, col] = get(
                solution, index, QQBAR(0))
        end
        iszero(Nemo.det(block)) && return nothing
        assignment[space] = block
    end
    assignment
end

function _witness_search(A::PairSide, B::PairSide, sigma,
                         home; braided, progress = nothing,
                         unit_id = "relabeling")
    system = _gauge_layout(
        A, home; strict_unit_slice = true)
    generators = _pair_generators(
        A, B, sigma, system, home;
        braided = braided,
        include_unit_blocks = false)
    for anchor in _torus_anchor_spaces(A, system)
        p = SparseGen()
        _add_term!(
            p,
            _linear_exponents(
                system,
                system.var_index[_u_name(anchor, 1, 1)]),
            Rational{BigInt}(1))
        _add_term!(
            p, zeros(Int, length(system.variables)),
            Rational{BigInt}(-1))
        push!(generators, p)
    end
    root = home.embedding_root
    for attempt in 0:(WITNESS_SLICE_ATTEMPTS - 1)
        attempt_ordinal = attempt + 1
        attempt_id = unit_id * "-slice-" * lpad(string(attempt_ordinal), 2, '0')
        _emit_progress(
            progress, "WITNESS_SLICE_GROEBNER", "WITNESS_SLICE",
            attempt_id, attempt_ordinal, WITNESS_SLICE_ATTEMPTS,
            "STARTED")
        attempt_started = time_ns()
        attempt_generators = attempt == 0 ? generators :
            vcat(generators,
                 _extra_slice(system, attempt, attempt))
        R, _ = _singular_ring(system; ordering = :lex)
        I = Singular.Ideal(
            R,
            [_singular_poly(R, generator)
             for generator in attempt_generators])
        G = _observed_singular(
            () -> Singular.std(I; complete_reduction = true),
            progress)
        unit_ideal = _is_unit_ideal(G)
        dimension = unit_ideal ? -1 : Singular.dimension(G)
        _emit_progress(
            progress, "WITNESS_SLICE_GROEBNER", "WITNESS_SLICE",
            attempt_id, attempt_ordinal, WITNESS_SLICE_ATTEMPTS,
            "RETURNED";
            message =
                "basis=$(Singular.ngens(G)) dimension=$dimension " *
                "elapsed_ns=$(time_ns() - attempt_started)")
        unit_ideal && continue
        dimension == 0 || continue
        _emit_progress(
            progress, "WITNESS_ROOT_EXTRACTION", "WITNESS_SLICE",
            attempt_id, attempt_ordinal, WITNESS_SLICE_ATTEMPTS,
            "STARTED")
        extraction_started = time_ns()
        solutions = ExactIdeals.solutions_from_gb(
            G, length(system.variables))
        solutions === nothing &&
            (solutions = _progress_stdout(
                () -> ExactIdeals.solutions_via_triang(
                    G, length(system.variables);
                    progress = progress === nothing ? nothing :
                        (_args...; _details...) -> nothing),
                progress))
        _emit_progress(
            progress, "WITNESS_ROOT_EXTRACTION", "WITNESS_SLICE",
            attempt_id, attempt_ordinal, WITNESS_SLICE_ATTEMPTS,
            "RETURNED";
            message =
                "candidates=$(solutions === nothing ? 0 : length(solutions)) " *
                "elapsed_ns=$(time_ns() - extraction_started)")
        solutions === nothing && continue
        for solution in solutions
            if system.zindex > 0
                get(solution, system.zindex, QQBAR(0)) ==
                    root || continue
            end
            assignment = _assignment_from_solution(
                A, system, solution)
            assignment === nothing && continue
            gauge = _full_gauge_dict(A, assignment)
            replay =
                MatrixGaugeWitnessDualBasis.verify_matrix_parent_gauge_witness_dual_basis(
                    A.labels, A.unit, A.fusion,
                    B.labels, B.unit, B.fusion,
                    B.FM, braided ? B.RM : nothing,
                    A.FM, braided ? A.RM : nothing,
                    sigma, gauge)
            replay[1] == :PROVED && return gauge
        end
    end
    nothing
end

function _serialize_gauge(A::PairSide, gauge)
    out = Dict{String,Any}()
    for (space, block) in gauge
        n = A.fusion[space]
        out[join(space, "|")] = Any[
            Any[
                Verify.Exact.serialize_qqbar(block[row, col])
                for col in 1:n]
            for row in 1:n]
    end
    out
end

"Rebuild a serialized witness gauge into exact QQBar matrices."
function witness_gauge_matrices(serialized, labels, Nd)
    serialized isa AbstractDict || error("witness gauge is not a dictionary")
    gauge = Dict{NTuple{3,String},Any}()
    for (key, rows) in serialized
        parts = split(String(key), "|")
        length(parts) == 3 ||
            error("witness gauge key is malformed")
        space = NTuple{3,String}(String.(parts))
        n = get(Nd, space, 0)
        n > 0 || error("witness gauge names a zero fusion space")
        rows isa AbstractVector && length(rows) == n &&
            all(row -> row isa AbstractVector && length(row) == n, rows) ||
            error("witness gauge has the wrong complete block shape")
        block = Nemo.zero_matrix(QQBAR, n, n)
        for row in 1:n, col in 1:n
            block[row, col] =
                Verify.rebuild_algnum(rows[row][col])
        end
        gauge[space] = block
    end
    gauge
end

# ---------------------------------------------------------------------------
# the decision

function _sigma_fast_path(A::PairSide, B::PairSide, sigma,
                          braided)
    for (key, block) in A.FM
        source = get(
            B.FM,
            NTuple{6,String}(sigma[x] for x in key),
            nothing)
        source === nothing && return false
        block == source || return false
    end
    length(A.FM) == length(B.FM) || return false
    if braided
        for (key, block) in A.RM
            source = get(
                B.RM,
                NTuple{3,String}(sigma[x] for x in key),
                nothing)
            source === nothing && return false
            block == source || return false
        end
        length(A.RM) == length(B.RM) || return false
    end
    true
end

function _equivalent_result(A, B, sigma, gauge, profile,
                            braided, isomorphism_count;
                            witness_search_route)
    route_arithmetic = Dict(
        "SUPPLIED_EXACT_WITNESS_REPLAY" => "EXACT_QQBAR",
        "DIRECT_EXACT_WITNESS_REPLAY" => "EXACT_QQBAR",
        "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY" =>
            "EXACT_QQBAR",
        "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY" =>
            "EXACT_QQBAR_AND_QQ_GROEBNER")
    haskey(route_arithmetic, witness_search_route) ||
        error("unknown exact witness-search route")
    replay = MatrixGaugeWitnessDualBasis.verify_matrix_parent_gauge_witness_dual_basis(
        A.labels, A.unit, A.fusion,
        B.labels, B.unit, B.fusion,
        B.FM, braided ? B.RM : nothing,
        A.FM, braided ? A.RM : nothing,
        sigma, gauge)
    replay[1] == :PROVED ||
        return _result(
            "INDETERMINATE", profile,
            "WITNESS_REPLAY_FAILED",
            "an extracted witness did not replay through the separate exact adapter")
    _result(
        "EQUIVALENT", profile,
        "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH",
        "an exact relabelling-and-gauge witness replays through the separate exact adapter";
        evidence = Dict{String,Any}(
            "equivalence_ruleset" => PAIR_RULESET,
            "based_ring_isomorphism_count" =>
                isomorphism_count,
            "mapping_direction" => MAPPING_DIRECTION,
            "target_to_source_labels" => Dict(
                label => sigma[label]
                for label in A.labels),
            "gauge_coordinate_basis" =>
                GAUGE_COORDINATE_BASIS,
            "target_basis_gauge" => _serialize_gauge(A, gauge),
            "witness_replay" => String(replay[1]),
            "witness_checker_ruleset" =>
                replay[3]["ruleset"],
            "witness_search_route" => witness_search_route,
            "arithmetic" => route_arithmetic[witness_search_route]))
end

"Check one supplied full gauge; a miss never starts a search or proves distinctness."
function _supplied_witness_result(A, B, profile, witness; progress = nothing)
    witness isa AbstractDict && Set(keys(witness)) == Set([
        "target_side", "target_to_source_labels", "target_basis_gauge"]) ||
        error("supplied witness fields are malformed")
    side = witness["target_side"]
    side in ("candidate", "reference") || error("supplied witness target is unknown")
    target, source = side == "candidate" ? (A, B) : (B, A)
    sigma = witness["target_to_source_labels"]
    sigma isa AbstractDict && Set(keys(sigma)) == Set(target.labels) &&
        Set(values(sigma)) == Set(source.labels) && length(sigma) == length(source.labels) ||
        error("supplied witness map is not a complete bijection")
    gauge = witness_gauge_matrices(witness["target_basis_gauge"], target.labels, target.fusion)
    if side == "reference"
        # The portable pair is unordered. Re-express a caller's reverse
        # witness on its canonical target basis; do not silently reverse sigma.
        sigma = Dict(value => key for (key, value) in sigma)
        gauge = Dict(space => inv(gauge[Tuple(sigma[x] for x in space)])
                     for (space, m) in A.fusion if m > 0)
    end
    _emit_progress(progress, "SUPPLIED_GAUGE_REPLAY", "PAIR",
        "candidate-reference", 1, 1, "STARTED")
    result = _equivalent_result(A, B, sigma, gauge, profile,
        profile == "braided_fusion_category", nothing;
        witness_search_route = "SUPPLIED_EXACT_WITNESS_REPLAY")
    _emit_progress(progress, "SUPPLIED_GAUGE_REPLAY", "PAIR",
        "candidate-reference", 1, 1, "RETURNED";
        message = "outcome=" * result["outcome"] * " no_map_enumeration=true")
    result
end

function _decide(
        candidate_path, reference_path, profile; progress = nothing)
    profile in ("fusion_category",
                "braided_fusion_category") ||
        return _result(
            "INPUT_INVALID", profile, "UNSUPPORTED_PROFILE",
            "the pair decision accepts fusion_category or braided_fusion_category")
    A, a_outcome, a_detail = _load_side(
        candidate_path, profile;
        progress = progress, unit_id = "candidate")
    A === nothing &&
        return _result(
            a_outcome in ("INPUT_INVALID", "UNSUPPORTED") ?
                a_outcome : "INDETERMINATE",
            profile, "CANDIDATE_PROFILE_NOT_PROVED",
            "the candidate is not proved at the requested profile: " *
            a_detail)
    B, b_outcome, b_detail = _load_side(
        reference_path, profile;
        progress = progress, unit_id = "reference")
    B === nothing &&
        return _result(
            b_outcome in ("INPUT_INVALID", "UNSUPPORTED") ?
                b_outcome : "INDETERMINATE",
            profile, "REFERENCE_PROFILE_NOT_PROVED",
            "the reference is not proved at the requested profile: " *
            b_detail)

    _decide_loaded(A, B, profile; progress = progress)
end

"Run only the exact pair proposition on two already proved endpoints."
function _decide_loaded(
        A::PairSide, B::PairSide, profile;
        progress = nothing,
        supplied_witness = nothing,
        coefficient_home_constructor = CoefficientFields.coefficient_home)
    supplied_witness === nothing || return _supplied_witness_result(
        A, B, profile, supplied_witness; progress = progress)
    braided = profile == "braided_fusion_category"

    if braided
        _emit_progress(progress,"SELF_BRAIDING_TRACE","PAIR",
            "candidate-reference",1,1,"STARTED")
        obstruction=_self_braiding_trace_obstruction(A,B)
        _emit_progress(progress,"SELF_BRAIDING_TRACE","PAIR",
            "candidate-reference",1,1,"RETURNED";
            message="distinct=$(obstruction!==nothing)")
        obstruction===nothing || return _result("DISTINCT",profile,
            "EXACT_SELF_BRAIDING_TRACE_EXCLUSION",
            "the complete multisets of self-braiding traces differ; every label map and full gauge is excluded";
            evidence=Dict{String,Any}("equivalence_ruleset"=>PAIR_RULESET,
                "self_braiding_trace_obstruction"=>obstruction))
    end

    _emit_progress(
        progress, "BASED_RING_ISOMORPHISM_SEARCH", "PAIR",
        "candidate-reference", 1, 1, "STARTED")
    isomorphism_started = time_ns()
    isomorphisms = based_ring_isomorphisms(A, B)
    _emit_progress(
        progress, "BASED_RING_ISOMORPHISM_SEARCH", "PAIR",
        "candidate-reference", 1, 1, "RETURNED";
        message =
            "isomorphisms=$(length(isomorphisms)) " *
            "elapsed_ns=$(time_ns() - isomorphism_started)")
    if isempty(isomorphisms)
        return _result(
            "DISTINCT", profile,
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
            "the complete exact fusion tensors admit no unit-fixing based-ring isomorphism";
            evidence = Dict{String,Any}(
                "equivalence_ruleset" => PAIR_RULESET,
                "based_ring_isomorphism_count" => 0,
                "based_ring_isomorphism_search_exhausted" =>
                    true))
    end

    isomorphism_count = length(isomorphisms)
    for (ordinal, sigma) in enumerate(isomorphisms)
        unit_id = "relabeling-" * lpad(string(ordinal), 6, '0')
        _emit_progress(
            progress, "DIRECT_GAUGE_REPLAY", "RELABELING",
            unit_id, ordinal, isomorphism_count, "STARTED")
        matched = _sigma_fast_path(A, B, sigma, braided)
        if !matched
            _emit_progress(
                progress, "DIRECT_GAUGE_REPLAY", "RELABELING",
                unit_id, ordinal, isomorphism_count, "RETURNED";
                message = "exact_coordinate_match=false")
            continue
        end
        gauge = _full_gauge_dict(
            A, Dict{NTuple{3,String},Any}())
        result = _equivalent_result(
            A, B, sigma, gauge, profile, braided,
            isomorphism_count;
            witness_search_route =
                "DIRECT_EXACT_WITNESS_REPLAY")
        equivalent = result["outcome"] == "EQUIVALENT"
        _emit_progress(
            progress, "DIRECT_GAUGE_REPLAY", "RELABELING",
            unit_id, ordinal, isomorphism_count, "RETURNED";
            message = "exact_coordinate_match=true witness_replayed=$equivalent")
        equivalent && return result
    end

    # Equivalent multiplicity-bearing presentations often differ only by a
    # canonical basis permutation induced by the selected based-ring
    # relabelling.  Try that finite exact positive route before constructing a
    # coefficient home or asking Singular to decide the full gauge ideal.
    # The shared cap is pair-wide, so many relabellings or large
    # multiplicities cannot silently create an unbounded pre-search.
    structured = _structured_permutation_pair_witness(
        A, B, isomorphisms;
        braided = braided, progress = progress)
    if structured !== nothing
        return _equivalent_result(
            A, B, structured.sigma, structured.gauge,
            profile, braided, isomorphism_count;
            witness_search_route =
                "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY")
    end

    _emit_progress(
        progress, "COEFFICIENT_HOME_CONSTRUCTION", "PAIR",
        "candidate-reference", 1, 1, "STARTED")
    coefficient_started = time_ns()
    home = coefficient_home_constructor(
        _pair_values(A, B, braided);
        progress = progress)
    _emit_progress(
        progress, "COEFFICIENT_HOME_CONSTRUCTION", "PAIR",
        "candidate-reference", 1, 1, "RETURNED";
        message = "elapsed_ns=$(time_ns() - coefficient_started)")

    certificates = Any[]
    unresolved = Vector{Dict{String,String}}()
    for (ordinal, sigma) in enumerate(isomorphisms)
        unit_id = "relabeling-" * lpad(string(ordinal), 6, '0')
        _emit_progress(
            progress, "RELABELING_GAUGE_DECISION", "RELABELING",
            unit_id, ordinal, isomorphism_count, "STARTED")
        _emit_progress(
            progress, "GAUGE_SYSTEM_ASSEMBLY", "RELABELING",
            unit_id, ordinal, isomorphism_count, "STARTED")
        assembly_started = time_ns()
        system = _gauge_layout(
            A, home; strict_unit_slice = false)
        generators = _pair_generators(
            A, B, sigma, system, home;
            braided = braided,
            include_unit_blocks = true)
        R, _ = _singular_ring(
            system; ordering = :degrevlex)
        I = Singular.Ideal(
            R,
            [_singular_poly(R, generator)
             for generator in generators])
        _emit_progress(
            progress, "GAUGE_SYSTEM_ASSEMBLY", "RELABELING",
            unit_id, ordinal, isomorphism_count, "RETURNED";
            message =
                "variables=$(length(system.variables)) " *
                "generators=$(length(generators)) " *
                "elapsed_ns=$(time_ns() - assembly_started)")
        _emit_progress(
            progress, "RELABELING_STANDARD_BASIS", "RELABELING",
            unit_id, ordinal, isomorphism_count, "STARTED";
            message =
                "variables=$(length(system.variables)) " *
                "generators=$(length(generators))")
        basis_started = time_ns()
        G = _observed_singular(() -> Singular.std(I), progress)
        unit_ideal = _is_unit_ideal(G)
        _emit_progress(
            progress, "RELABELING_STANDARD_BASIS", "RELABELING",
            unit_id, ordinal, isomorphism_count, "RETURNED";
            message =
                "basis=$(Singular.ngens(G)) unit_ideal=$unit_ideal " *
                "elapsed_ns=$(time_ns() - basis_started)")
        if unit_ideal
            certificate = _unit_ideal_certificate(
                A, B, sigma, system, generators, R, I,
                home, braided;
                progress = progress, unit_id = unit_id)
            _replay_distinct_certificate_loaded(A, B, certificate) ||
                return _result(
                    "INDETERMINATE", profile,
                    "CERTIFICATE_SELF_REPLAY_FAILED",
                    "a unit-ideal certificate failed its engine-free self replay")
            push!(certificates, certificate)
            _emit_progress(
                progress, "RELABELING_GAUGE_DECISION", "RELABELING",
                unit_id, ordinal, isomorphism_count, "RETURNED";
                message = "disposition=UNIT_IDEAL_CERTIFICATE_REPLAYED")
            continue
        end
        # This relabelling's system is consistent by engine report; only a
        # replayed extracted witness can make that terminal.
        gauge = _witness_search(
            A, B, sigma, home; braided = braided,
            progress = progress, unit_id = unit_id)
        if gauge !== nothing
            _emit_progress(
                progress, "RELABELING_GAUGE_DECISION", "RELABELING",
                unit_id, ordinal, isomorphism_count, "RETURNED";
                message = "disposition=EXACT_WITNESS_EXTRACTED")
            return _equivalent_result(
                A, B, sigma, gauge, profile, braided,
                isomorphism_count;
                witness_search_route =
                    "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY")
        end
        push!(unresolved, sigma)
        _emit_progress(
            progress, "RELABELING_GAUGE_DECISION", "RELABELING",
            unit_id, ordinal, isomorphism_count, "RETURNED";
            message = "disposition=WITNESS_EXTRACTION_UNRESOLVED")
    end
    isempty(unresolved) ||
        return _result(
            "INDETERMINATE", profile,
            "ORBIT_WITNESS_EXTRACTION_INCOMPLETE",
            "a relabelling's gauge system is not excluded and no witness was extracted; failure to find a witness is not a refutation";
            evidence = Dict{String,Any}(
                "mapping_direction" => MAPPING_DIRECTION,
                "unresolved_target_to_source_label_maps" => Any[
                    Dict(
                        label => sigma[label]
                        for label in A.labels)
                    for sigma in unresolved]))

    _result(
        "DISTINCT", profile,
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION",
        "every unit-fixing based-ring isomorphism has a replayed unit-ideal cofactor identity over the determinant-inverted full gauge system";
        evidence = Dict{String,Any}(
            "equivalence_ruleset" => PAIR_RULESET,
            "based_ring_isomorphism_count" =>
                length(isomorphisms),
            "based_ring_isomorphism_search_exhausted" =>
                true,
            "unit_ideal_certificates" => certificates,
            "arithmetic" => "EXACT_QQ_GROEBNER_WITH_ENGINE_FREE_REPLAY"))
end

"""Decide one frozen candidate against one frozen reference at the given
profile.  Typed nonterminal outcomes follow the candidate-equivalence
adapter's vocabulary; no operational failure may become a verdict."""
function decide_pair(
        candidate_path, reference_path, profile; progress = nothing)
    # Reject an invalid proposition before touching caller paths. Valid-profile
    # inputs are bound before computation and rehashed afterward. Production
    # callers should supply content-addressed immutable paths; a detected
    # replacement is nonterminal and no per-pair temporary copy is written.
    profile in ("fusion_category",
                "braided_fusion_category") ||
        return _decide(
            candidate_path, reference_path, profile;
            progress = progress)
    subject_binding = nothing
    try
        subjects = _subject_pair(
            candidate_path, reference_path)
        subject_binding = subjects
        result = _decide(
            candidate_path, reference_path, profile;
            progress = progress)
        if !_subject_pair_unchanged(
                candidate_path, reference_path, subjects)
            result = _result(
                "INDETERMINATE", profile,
                "SUBJECT_BYTES_CHANGED_DURING_DECISION",
                "a candidate or reference path changed while the pair was being evaluated")
        end
        result["subjects"] = subjects
        result
    catch error
        error isa InterruptException && rethrow()
        error isa OutOfMemoryError && rethrow()
        result = if error isa Verify.SpecificationInputError ||
                    error isa Verify.Exact.ExactInputError
            _result(
                "INPUT_INVALID", profile,
                "EXACT_INPUT_CONTRACT_FAILURE",
                "an input failed the exact specification contract")
        elseif error isa Verify.VerifierCapabilityError
            _result(
                "UNSUPPORTED", profile,
                "EXACT_VERIFIER_CAPABILITY_BOUNDARY",
                "the exact verifier cannot address this input")
        else
            _result(
                "INDETERMINATE", profile,
                "IMPLEMENTATION_FAILURE",
                "the candidate-pair exact decision did not close")
        end
        result["detail"] *= "; " * Verify.failure_detail(error)
        subject_binding === nothing ||
            (result["subjects"] = subject_binding)
        result
    end
end

"""Internal proved-parent pair entry with an injectable coefficient-home route.

The public entry below always supplies `CoefficientFields.coefficient_home`.  The injection
exists only so a separately labelled experiment can run the unchanged
downstream pair proposition with a qualified non-default exact constructor.
"""
function _decide_proved_pair(
        candidate_path, reference_path, profile, parent_pair_path;
        progress = nothing,
        supplied_witness = nothing,
        coefficient_home_constructor = CoefficientFields.coefficient_home)
    profile in ("fusion_category",
                "braided_fusion_category") ||
        return _result(
            "INPUT_INVALID", profile, "UNSUPPORTED_PROFILE",
            "the proved-parent pair decision accepts fusion_category or braided_fusion_category")
    subject_binding = nothing
    parent_pair_binding = nothing
    try
        subjects = _subject_pair(candidate_path, reference_path)
        subject_binding = subjects
        dependency = _subject_binding(
            parent_pair_path, "proved_parent_pair")
        parent_pair_binding = dependency
        pair = _validate_proved_parent_pair(
            parent_pair_path, candidate_path, reference_path, profile)
        _subject_unchanged(parent_pair_path, dependency) ||
            _parent_pair_error(
                "proved-parent pair bytes changed while being validated")

        A = _load_proved_side(
            candidate_path;
            progress = progress, unit_id = "candidate")
        B = _load_proved_side(
            reference_path;
            progress = progress, unit_id = "reference")
        result = _decide_loaded(
            A, B, profile;
            progress = progress,
            supplied_witness = supplied_witness,
            coefficient_home_constructor = coefficient_home_constructor)
        if !_subject_pair_unchanged(
                candidate_path, reference_path, subjects) ||
           !_subject_unchanged(parent_pair_path, dependency)
            result = _result(
                "INDETERMINATE", profile,
                "SUBJECT_OR_PARENT_BYTES_CHANGED_DURING_DECISION",
                "a presentation or proved-parent dependency changed while the pair was being evaluated")
        else
            _attach_proved_parent_evidence!(
                result, pair, dependency["sha256"])
        end
        result["subjects"] = subjects
        result
    catch error
        error isa InterruptException && rethrow()
        error isa OutOfMemoryError && rethrow()
        result = if error isa ProvedParentPairInputError
            _result(
                "INPUT_INVALID", profile,
                "PROVED_PARENT_PAIR_CONTRACT_FAILURE",
                "the exact proved-parent pair dependency failed closed")
        elseif error isa Verify.SpecificationInputError ||
               error isa Verify.Exact.ExactInputError
            # A positive parent receipt and an unparsable bound presentation
            # contradict the execution chain.  This can never refute the
            # mathematical pair proposition or either parent.
            _result(
                "INDETERMINATE", profile,
                "PROVED_PARENT_RECONSTRUCTION_FAILURE",
                "a receipt-bound exact parent could not be reconstructed")
        elseif error isa Verify.VerifierCapabilityError
            _result(
                "UNSUPPORTED", profile,
                "EXACT_VERIFIER_CAPABILITY_BOUNDARY",
                "the exact pair engine cannot address these proved parents")
        else
            _result(
                "INDETERMINATE", profile,
                "IMPLEMENTATION_FAILURE",
                "the proved-parent candidate-pair decision did not close")
        end
        result["detail"] *= "; " * Verify.failure_detail(error)
        subject_binding === nothing ||
            (result["subjects"] = subject_binding)
        parent_pair_binding === nothing ||
            (result["evidence"]["proved_parent_pair_input_sha256"] =
                parent_pair_binding["sha256"])
        result
    end
end

"""Decide one exact pair while consuming two already positive parent receipts.

The proved-parent document is the same no-verdict frozen-family dependency
used by the scalar C7 executor.  This route parses and reconstructs both
complete exact matrix presentations, then runs the unchanged exhaustive C7
pair engine.  It does not replay based-ring, pentagon, or hexagon predicates,
and it grants no quotient, identity, admission, writer, or product authority.
"""
function decide_proved_pair(
        candidate_path, reference_path, profile, parent_pair_path;
        progress = nothing, supplied_witness = nothing)
    _decide_proved_pair(
        candidate_path, reference_path, profile, parent_pair_path;
        progress = progress,
        supplied_witness = supplied_witness,
        coefficient_home_constructor = CoefficientFields.coefficient_home)
end

end # module
