"""Native exact-ideal proposals shared by scalar completion and matrix identity.

Polynomial/torus point extraction and tracked basis construction live here.
Consumers compile their own equations and independently check all witnesses;
this module assigns no categorical verdict, coverage or identity authority.
SparsePoly remains the engine-free replay arithmetic, without this dependency.
"""
module ExactIdeals
import Singular, Nemo, Hecke
# Hecke supplies exact roots for polynomials with QQBar coefficients.  Do not
# rely on an unrelated verifier importing that extension before this module.

const QQBAR = Nemo.QQBarField()
const NATIVE_PROTOCOL_ENABLED = Ref(false)

export solutions_from_gb, solutions_via_triang, lift_std_sparse, solve_character_system

"""Emit verdict-inert exact-GB operational progress.

The callback is an optional observation sink, never part of the solver
contract.  A broken sink therefore cannot change the selected generators,
the ideal, the returned basis, or any downstream scientific result.
"""
function emit_progress(progress, args...; details...)
    progress === nothing && return nothing
    try
        progress(args...; details...)
    catch
        nothing
    end
    nothing
end

"""Propose every exact point of the torus system x^A = constants.

The caller supplies a checked integer matrix and nonzero QQBar constants.
Smith transformation and exact diagonal roots give candidate points, not a
completeness verdict. Consumers must independently replay the original system,
including empty proposals. Positive dimension or extraction failure is unresolved;
there is no sampling, degree cutoff, or partial positive result.
"""
function solve_character_system(A::Nemo.ZZMatrix, constants; progress = nothing)
    rows, variables = Nemo.nrows(A), Nemo.ncols(A)
    length(constants) == rows && all(c -> c isa Nemo.QQBarFieldElem && !iszero(c), constants) ||
        throw(ArgumentError("character matrix needs one nonzero exact constant per row"))
    unresolved(detail; evidence...) = (
        status=:UNRESOLVED, solutions=Vector{Nemo.QQBarFieldElem}[],
        evidence=Dict{String,Any}("detail"=>detail, (string(k)=>v for (k,v) in evidence)...))
    observe(event; details...) = emit_progress(
        progress, event, 1, rows, 0, 0; variable_count=variables, details...)
    observe("character_smith_start")
    started = time_ns()
    D, U, V = try
        Nemo.snf_with_transform(A)
    catch err
        return unresolved("Smith transformation unavailable ($(nameof(typeof(err))))")
    end
    observe("character_smith_returned"; duration_nanoseconds=time_ns()-started)
    U * A * V == D || return unresolved("Smith transformation failed its exact identity")
    rank = Int(Nemo.rank(A))
    transformed = [prod((constants[j]^BigInt(U[i,j]) for j in 1:rows
                         if !iszero(U[i,j])); init=QQBAR(1)) for i in 1:rows]
    if any(transformed[i] != 1 for i in (rank+1):rows)
        return (status=:EMPTY, solutions=Vector{Nemo.QQBarFieldElem}[],
                evidence=Dict{String,Any}("rank"=>rank, "dimension"=>-1, "point_count"=>BigInt(0)))
    end
    rank == variables || return unresolved(
        "refinement character system is positive-dimensional";
        rank=rank, dimension=variables-rank)

    invariants = BigInt[]
    root_lists = Vector{Vector{Nemo.QQBarFieldElem}}()
    _, z = Nemo.polynomial_ring(QQBAR, "z")
    observe("character_roots_start")
    for i in 1:variables
        diagonal = BigInt(D[i,i])
        iszero(diagonal) && return unresolved("full-rank Smith form contains a zero diagonal")
        constant = diagonal < 0 ? inv(transformed[i]) : transformed[i]
        diagonal = abs(diagonal)
        diagonal <= typemax(Int) || return unresolved(
            "Smith invariant exceeds polynomial-exponent addressability")
        degree = Int(diagonal)
        roots_exact = try
            unique(Nemo.roots(QQBAR, z^degree-constant))
        catch err
            return unresolved("exact diagonal root extraction failed ($(nameof(typeof(err))))")
        end
        length(roots_exact) == degree || return unresolved("exact diagonal root enumeration is incomplete")
        sort!(roots_exact; lt=Nemo.is_less_root_order)
        push!(invariants, diagonal)
        push!(root_lists, roots_exact)
        if i == variables || i % max(1, cld(variables,20)) == 0
            observe("character_roots_progress"; processed_count=i, input_count=variables)
        end
    end
    point_count = prod(invariants; init=BigInt(1))
    point_count <= typemax(Int) || return unresolved(
        "finite refinement set exceeds in-memory collection addressability"; point_count=point_count)
    solutions = Vector{Nemo.QQBarFieldElem}[]
    sizehint!(solutions, Int(point_count))
    observe("character_points_start"; input_count=Int(point_count))
    for (index, roots) in enumerate(Iterators.product(root_lists...))
        push!(solutions, [prod((roots[k]^BigInt(V[j,k]) for k in 1:variables
                               if !iszero(V[j,k])); init=QQBAR(1)) for j in 1:variables])
        if index == point_count || index % max(1, cld(Int(point_count),20)) == 0
            observe("character_points_progress"; processed_count=index, input_count=Int(point_count))
        end
    end
    (status=:SOLVED, solutions=solutions,
     evidence=Dict{String,Any}("rank"=>rank, "dimension"=>0,
                              "smith_invariants"=>invariants, "point_count"=>point_count))
end

function _observed_triangular_decomposition(decompose, ideal, progress)
    (progress === nothing || !NATIVE_PROTOCOL_ENABLED[]) &&
        return decompose(ideal)
    Singular.with_prot(() -> decompose(ideal), true)
end

"""Compute a tracked basis and return its transformation as a sparse module.

The pinned Singular.jl wrapper named `lift_std_sparse_transformation_matrix`
calls the dense `id_LiftStd` entry point and then copies that matrix into a
module.  LibSingular exposes `id_LiftStd_sparse`, which performs the same exact
tracked standard-basis computation but transfers the result directly as a
sparse module.  Avoiding that representation copy changes no algebraic
semantics; each consumer must still check its selected transformation rows.
"""
function lift_std_sparse(
        M::Singular.sideal{S}; complete_reduction::Bool = false) where S
    R = Singular.base_ring(M)
    basis_ptr, transform_ptr = GC.@preserve M R begin
        Singular.libSingular.id_LiftStd_sparse(
            M.ptr, R.ptr, complete_reduction)
    end
    Singular.sideal{S}(R, basis_ptr), Singular.Module(R, transform_ptr)
end

"""Exact distinct-assignment filter with expected linear lookup.

Hashing is only an index: every occupied bucket is checked with exact QQBar tuple equality, so a
hash collision cannot merge distinct algebraic points.  Missing coordinates are canonically zero,
matching every downstream table conversion."""
function _dedup_assignments(solutions, nvars::Int)
    buckets = Dict{UInt,Vector{Any}}()
    out = Dict{Int,Nemo.QQBarFieldElem}[]
    for solution in solutions
        signature = Tuple(get(solution, i, QQBAR(0)) for i in 1:nvars)
        bucket = get!(buckets, hash(signature), Any[])
        any(prior -> prior == signature, bucket) && continue
        push!(bucket, signature)
        push!(out, solution)
    end
    out
end

# ---- shape-position extraction: Singular lex GB -> Nemo QQ univariate -> QQBar roots -> back-subst ----

_qq(c) = Nemo.QQ(Rational{BigInt}(Singular.QQ(c)))         # Singular n_Q -> Nemo QQ

"variables (1-based indices) actually present in a Singular polynomial `p`."
function _vars_in(p)
    s = Set{Int}()
    for ev in Singular.exponent_vectors(p), (i, e) in enumerate(ev)
        e > 0 && push!(s, i)
    end
    s
end

"degree of `p` in variable index `vi` (computed from exponent vectors, API-independent)."
_deg(p, vi) = maximum((ev[vi] for ev in Singular.exponent_vectors(p)); init = 0)

"""Enumerate a 0-dim ideal's solutions from its lex GB `G` by a general TRIANGULAR (regular-chain)
solve.  Each variable x_i has exactly one generator leading it (lex leading variable = the smallest
present index), and its other variables are all > i (triangular).  Process i = n..1: substitute the
already-solved higher variables into x_i's generator to get a univariate over QQBar (algebraically
closed) and BRANCH on its roots -- so a degree>1 generator at ANY level (e.g. Ising's √2 at a middle
variable, not just x_n) multiplies the solution set.  `nothing` if `G` is not in triangular form."""
function solutions_from_gb(G, nvars; conv = c -> QQBAR(_qq(c)))
    bylead = Dict{Int,Vector{Any}}()                       # var-index i -> ALL generators leading x_i
    for i in 1:Singular.ngens(G)
        p = G[i]; vs = _vars_in(p)
        if isempty(vs)
            iszero(p) && continue
            return Dict{Int,Nemo.QQBarFieldElem}[]         # a nonzero constant makes the locus empty
        end
        li = minimum(vs)
        all(j > li for j in vs if j != li) || return nothing   # a generator spans two non-lead vars
        push!(get!(bylead, li, Any[]), p)
    end
    for i in 1:nvars
        haskey(bylead, i) || return nothing                # some variable is undetermined
    end
    Ry, y = Nemo.polynomial_ring(QQBAR, "y")
    # specialize p at `sub` (all vars > i known) to a univariate in x_i over QQBar; `conv` maps a
    # Singular coefficient to QQBar (QQ by default; a number-field embedding for the hexagon solve)
    function _specialize(p, i, sub)
        coeffs = Dict{Int,Nemo.QQBarFieldElem}()
        for (ev, c) in zip(Singular.exponent_vectors(p), Singular.coefficients(p))
            monval = QQBAR(1)
            for (j, e) in enumerate(ev)
                (j == i || e == 0) && continue
                monval *= sub[j]^e                         # j > i: already solved
            end
            coeffs[ev[i]] = get(coeffs, ev[i], QQBAR(0)) + conv(c) * monval
        end
        sum((get(coeffs, k, QQBAR(0)) * y^k for k in 0:maximum(keys(coeffs))); init = zero(Ry))
    end
    sols = [Dict{Int,Nemo.QQBarFieldElem}()]
    for i in nvars:-1:1
        gens_i = sort(bylead[i]; by = p -> _deg(p, i))     # branch on the LOWEST-degree generator;
        next = Dict{Int,Nemo.QQBarFieldElem}[]             # the rest act as FILTERS (all must vanish)
        for sub in sols
            poly = _specialize(gens_i[1], i, sub)
            iszero(poly) && return nothing                 # degenerate specialization: not triangular here
            for rho in Nemo.roots(poly)
                ok = true
                for q in gens_i[2:end]
                    qq = _specialize(q, i, sub)
                    if !iszero(Nemo.evaluate(qq, rho))
                        ok = false; break
                    end
                end
                if ok
                    s2 = copy(sub); s2[i] = rho; push!(next, s2)
                end
            end
        end
        sols = next
    end
    _dedup_assignments(sols, nvars)
end

"""FALLBACK extraction for a 0-dim lex GB that is NOT triangular (some variable led by no generator
alone, or the branch generator specializing to zero -- e.g. FR_4_1_0_5 / FR_5_1_0_1): decompose the
variety into TRIANGULAR components with Singular's triang.lib (Lazard's `triangL` on the REDUCED lex
GB is the standard entry; `triangLfak` / `triangM` are backups), run the regular-chain extractor on
each component, and UNION the solutions with exact QQBar dedup (components may share points).
All-or-nothing: if ANY component resists extraction the whole call returns `nothing` -- a partial
union would silently break the enumeration-completeness accounting -- so UNRESOLVED stays honest.
Runs only on the fallback path; the fast path never pays for the decomposition."""
function solutions_via_triang(
        G, nvars; conv = c -> QQBAR(_qq(c)), progress = nothing)
    input_count = Singular.ngens(G)
    emit_progress(
        progress, "triangular_reduced_basis_start", 1,
        input_count, 0, 0;
        input_count = input_count,
        basis_engine = "std_complete_reduction")
    reduced_started = time_ns()
    Gr = try
        progress === nothing ?
        Singular.std(G; complete_reduction = true) :
        Singular.with_prot(
            () -> Singular.std(G; complete_reduction = true), true)
        # triang.lib REQUIRES a reduced lex GB
    catch
        return nothing
    end
    emit_progress(
        progress, "triangular_reduced_basis_returned", 1,
        input_count, Singular.ngens(Gr), 0;
        input_count = input_count,
        basis_engine = "std_complete_reduction",
        duration_nanoseconds = time_ns() - reduced_started)
    comps = nothing
    decompositions = (
        ("triangL", Singular.LibTriang.triangL),
        ("triangLfak", Singular.LibTriang.triangLfak),
        ("triangM", Singular.LibTriang.triangM))
    for (ordinal, (method, decomp)) in enumerate(decompositions)
        emit_progress(
            progress, "triangular_decomposition_start", ordinal,
            Singular.ngens(Gr), 0, length(decompositions) - ordinal;
            input_count = Singular.ngens(Gr),
            decomposition_method = method,
            decomposition_method_count = length(decompositions))
        decomposition_started = time_ns()
        comps = try
            _observed_triangular_decomposition(
                decomp, Gr, progress)
        catch
            nothing
        end
        returned_count = comps isa Vector ? length(comps) : 0
        emit_progress(
            progress,
            comps isa Vector && !isempty(comps) ?
                "triangular_decomposition_returned" :
                "triangular_decomposition_unresolved",
            ordinal, Singular.ngens(Gr), returned_count,
            length(decompositions) - ordinal;
            input_count = Singular.ngens(Gr),
            candidate_count = returned_count,
            decomposition_method = method,
            decomposition_method_count = length(decompositions),
            duration_nanoseconds = time_ns() - decomposition_started)
        comps isa Vector && !isempty(comps) && break
        comps = nothing
    end
    comps === nothing && return nothing
    sols = Dict{Int,Nemo.QQBarFieldElem}[]
    for (ordinal, T) in enumerate(comps)
        T isa Singular.sideal || return nothing
        component_count = length(comps)
        emit_progress(
            progress, "triangular_component_start", ordinal,
            Singular.ngens(T), length(sols), component_count - ordinal;
            input_count = Singular.ngens(T),
            component_count = component_count)
        # a unit-ideal component (nonzero constant generator) has an EMPTY variety: contributes nothing
        if any(
                i -> !iszero(T[i]) && isempty(_vars_in(T[i])),
                1:Singular.ngens(T))
            emit_progress(
                progress, "triangular_component_returned", ordinal,
                Singular.ngens(T), length(sols), component_count - ordinal;
                input_count = Singular.ngens(T),
                candidate_count = 0,
                component_count = component_count,
                unit_ideal_component = true)
            continue
        end
        s = solutions_from_gb(T, nvars; conv = conv)
        s === nothing && return nothing                    # non-extractable component: stay honest
        append!(sols, s)
        emit_progress(
            progress, "triangular_component_returned", ordinal,
            Singular.ngens(T), length(sols), component_count - ordinal;
            input_count = Singular.ngens(T),
            candidate_count = length(s),
            component_count = component_count,
            unit_ideal_component = false)
    end
    _dedup_assignments(sols, nvars)
end

end # module ExactIdeals
