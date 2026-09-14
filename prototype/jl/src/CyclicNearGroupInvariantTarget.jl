"""Source-blind equation targets for cyclic `Z_n+n` near-group search.

For a fixed cyclic order and nondegenerate pairing parameter, equation (3.2)
has a finite mechanically enumerable set of quadratic invariants `a` and
Gauss-sum phases `c`. This module derives every such branch without consulting
an external category or a table of known solutions. Only the `b` vector is
left for a proposal/search method.

Every branch exposes the same exact `1 + 3n + n^2` residual denominator from
`CyclicNearGroupCuntzCategory`. A zero residual vector is still only a complete
low-dimensional compiler input; complete F compilation and the independent
general matrix pentagon verifier remain mandatory.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupInvariantTarget

using Nemo
import Hecke

using ..CyclicNearGroupCuntzCategory
include("SparsePoly.jl")

export CyclicNearGroupBranch,
       branch_key,
       b_equation_denominator,
       cyclic_automorphism_multipliers,
       cyclic_automorphism_indices,
       branch_automorphism_multiplier,
       cyclic_branch_automorphism_orbits,
       enumerate_cyclic_near_group_branches,
       reduce_odd_cyclic_branch,
       complete_z13_branch,
       z13_source_field_coordinates,
       z15_source_field_coordinates,
       screen_z14_branch,
       complete_z14_branch,
       z14_source_field_coordinates,
       b_equation_residuals,
       complete_invariants

const Q = CyclicNearGroupCuntzCategory.Q
const Exact = CyclicNearGroupCuntzCategory.Exact

struct CyclicNearGroupBranch
    order::Int
    multiplicity::Int
    pairing_parameter::Int
    quadratic_exponent::Int
    cubic_root_index::Int
    delta::Exact
    pairing::Matrix{Exact}
    a::Vector{Exact}
    c::Exact
end

reject(message) =
    error("cyclic near-group invariant target: " * String(message))

"""Stable human-readable coordinate for one mechanically derived branch."""
branch_key(branch::CyclicNearGroupBranch) =
    "z$(branch.order)-plus-$(branch.order)-p$(branch.pairing_parameter)-" *
    "q$(branch.quadratic_exponent)-c$(branch.cubic_root_index)"

"""Number of exact scalar residuals for one proposed `b` vector."""
function b_equation_denominator(order)
    order isa Int && !(order isa Bool) && order >= 1 ||
        reject("order must be a positive Int")
    1 + 3 * order + order^2
end

"""Return every automorphism multiplier of the cyclic group of given order."""
function cyclic_automorphism_multipliers(order)
    order isa Int && !(order isa Bool) && order >= 1 ||
        reject("cyclic order must be a positive Int")
    order == 1 && return [0]
    [multiplier for multiplier in 1:(order - 1)
     if gcd(multiplier, order) == 1]
end

"""Return the object-index image of one cyclic-group automorphism."""
function cyclic_automorphism_indices(order, multiplier)
    multipliers = cyclic_automorphism_multipliers(order)
    multiplier isa Int && !(multiplier isa Bool) &&
        multiplier in multipliers ||
        reject("multiplier is not a cyclic-group automorphism")
    [Int(mod(BigInt(multiplier) * value, order))
     for value in 0:(order - 1)]
end

"""Return an exact automorphism carrying one base branch to another.

This compares only the already exact `(pairing,a,c)` data.  A witness proves
that solution search may use one representative for this branch orbit because
pullback carries every full `b` solution bijectively to the other branch.  It
does not assert that either branch has a solution or identify two categories.
"""
function branch_automorphism_multiplier(
        left::CyclicNearGroupBranch, right::CyclicNearGroupBranch)
    left.order == right.order &&
        left.multiplicity == right.multiplicity &&
        left.delta == right.delta && left.c == right.c || return nothing
    order = left.order
    for multiplier in cyclic_automorphism_multipliers(order)
        image = cyclic_automorphism_indices(order, multiplier)
        pairing_equal = all(
            right.pairing[g + 1, h + 1] ==
                left.pairing[image[g + 1] + 1, image[h + 1] + 1]
            for g in 0:(order - 1), h in 0:(order - 1))
        pairing_equal || continue
        all(right.a[x + 1] == left.a[image[x + 1] + 1]
            for x in 0:(order - 1)) && return multiplier
    end
    nothing
end

"""Partition one exact same-order branch denominator into automorphism orbits."""
function cyclic_branch_automorphism_orbits(
        branches::AbstractVector{<:CyclicNearGroupBranch})
    isempty(branches) && reject("branch denominator must be nonempty")
    order = first(branches).order
    all(branch -> branch.order == order, branches) ||
        reject("branch orbit input must have one cyclic order")
    keys = branch_key.(branches)
    length(unique(keys)) == length(keys) ||
        reject("branch orbit input contains duplicate branches")

    remaining = trues(length(branches))
    orbits = Vector{Vector{CyclicNearGroupBranch}}()
    for representative in eachindex(branches)
        remaining[representative] || continue
        orbit = CyclicNearGroupBranch[]
        for candidate in eachindex(branches)
            remaining[candidate] || continue
            branch_automorphism_multiplier(
                branches[representative], branches[candidate]) === nothing &&
                continue
            push!(orbit, branches[candidate])
            remaining[candidate] = false
        end
        push!(orbits, orbit)
    end
    all(!, remaining) || reject("branch orbit partition is incomplete")
    orbits
end

function _pairing_parameters(order, selected)
    expected = if selected === nothing
        order == 1 ? [0] :
            [parameter for parameter in 1:(order - 1)
             if gcd(parameter, order) == 1]
    else
        selected isa AbstractVector ||
            reject("pairing parameters must be an ordered integer vector")
        all(value -> value isa Int && !(value isa Bool), selected) ||
            reject("pairing parameters must contain only Int values")
        values = Int.(selected)
        values == sort!(unique(copy(values))) ||
            reject("pairing parameters must be distinct and increasing")
        values
    end
    isempty(expected) && reject("pairing parameter denominator is empty")
    for parameter in expected
        if order == 1
            parameter == 0 ||
                reject("the trivial cyclic group requires pairing parameter zero")
        else
            1 <= parameter < order && gcd(parameter, order) == 1 ||
                reject("pairing parameter is not a unit modulo the order")
        end
    end
    expected
end

function _candidate_quadratics(order, parameter, pairing_root)
    # The product law with y=1 recursively forces
    #   a(x)=a(1)^x * pairing(1,1)^(-x(x-1)/2).
    # Closing the recursion around Z_n forces a(1)^(2n)=1. Enumerating the
    # 2n-th roots and then checking inversion/product is therefore exhaustive,
    # not a heuristic ansatz.
    half_root = root_of_unity(Q, 2 * order)
    candidates = Tuple{Int,Vector{Exact}}[]
    for exponent in 0:(2order - 1)
        values = Exact[
            half_root^(exponent * x) *
            pairing_root^mod(-div(parameter * x * (x - 1), 2), order)
            for x in 0:(order - 1)]
        any(existing -> existing[2] == values, candidates) && continue
        inversion = all(
            values[x + 1] == values[mod(-x, order) + 1]
            for x in 0:(order - 1))
        product = all(
            values[mod(x + y, order) + 1] *
                pairing_root^mod(parameter * x * y, order) ==
                values[x + 1] * values[y + 1]
            for x in 0:(order - 1), y in 0:(order - 1))
        values[1] == Q(1) && inversion && product &&
            push!(candidates, (exponent, values))
    end
    isempty(candidates) &&
        reject("equation 3.2 has no quadratic branch")
    candidates
end

function _candidate_c_values(order, a)
    # The Gauss-sum equation fixes c^3. QQBar is algebraically closed, so the
    # three distinct cube roots below are the complete c denominator.
    gauss_sum = sum(a; init=Q(0))
    iszero(gauss_sum) && reject("quadratic Gauss sum vanished")
    c_cubed = sqrt(Q(order)) / gauss_sum
    first_root = root(c_cubed, 3)
    cube_root = root_of_unity(Q, 3)
    values = Exact[]
    for exponent in 0:2
        candidate = first_root * cube_root^exponent
        any(==(candidate), values) || push!(values, candidate)
    end
    length(values) == 3 || reject("Gauss phase did not have three roots")
    all(value -> value^3 == c_cubed, values) ||
        reject("Gauss phase root extraction changed")
    sort!(values; lt=(left, right) ->
        real(left) < real(right) ||
        (real(left) == real(right) && imag(left) < imag(right)))
    values
end

"""Enumerate every source-blind `(pairing,a,c)` branch for one cyclic order.

The optional pairing-parameter vector is itself part of the proposed finite
denominator and therefore must already be sorted and duplicate-free.
"""
function enumerate_cyclic_near_group_branches(
        order; pairing_parameters=nothing, progress=nothing)
    order isa Int && !(order isa Bool) && order >= 1 ||
        reject("order must be a positive Int")
    parameters = _pairing_parameters(order, pairing_parameters)
    delta = (Q(order) + sqrt(Q(order)^2 + 4 * Q(order))) / 2
    pairing_root = root_of_unity(Q, order)
    branches = CyclicNearGroupBranch[]
    started_ns = time_ns()
    phase = "CYCLIC_NEAR_GROUP_BASE_BRANCH_ENUMERATION"
    CyclicNearGroupCuntzCategory._emit_progress(
        progress, phase, "STARTED", 0, length(parameters), started_ns)
    try
        for (parameter_ordinal, parameter) in enumerate(parameters)
            pairing = Exact[
                pairing_root^mod(parameter * x * y, order)
                for x in 0:(order - 1), y in 0:(order - 1)]
            for (quadratic_exponent, a) in
                    _candidate_quadratics(order, parameter, pairing_root)
                for (cubic_root_index, c) in
                        enumerate(_candidate_c_values(order, a))
                    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_base(
                        order, order, delta, pairing, a, c)
                    push!(branches, CyclicNearGroupBranch(
                        order, order, parameter, quadratic_exponent,
                        cubic_root_index, delta, copy(pairing), copy(a), c))
                end
            end
            CyclicNearGroupCuntzCategory._emit_progress(
                progress, phase, "OBSERVED", parameter_ordinal,
                length(parameters), started_ns)
        end
        length(unique(branch_key.(branches))) == length(branches) ||
            reject("derived branch keys are not unique")
    catch error
        CyclicNearGroupCuntzCategory._emit_progress(
            progress, phase, "FAILED", 0, length(parameters), started_ns)
        rethrow(error)
    end
    CyclicNearGroupCuntzCategory._emit_progress(
        progress, phase, "RETURNED", length(parameters),
        length(parameters), started_ns)
    branches
end

"""Evaluate the common exact residual target for one proposed `b` vector."""
function b_equation_residuals(
        branch::CyclicNearGroupBranch, b; progress=nothing)
    residuals =
        CyclicNearGroupCuntzCategory.cyclic_near_group_b_equation_residuals(
            branch.order, branch.multiplicity, branch.delta,
            branch.pairing, branch.a, b, branch.c; progress=progress)
    length(residuals) == b_equation_denominator(branch.order) ||
        reject("exact residual denominator changed")
    residuals
end

function _cyclic_linear_norms(n, K, imaginary_unit, delta, sqrt_order, pairing, a, c, bar;
        self_inverse=nothing)
    parts(value) = ((value + bar(value)) / 2,
        (value - bar(value)) / (2 * imaginary_unit))
    rows = Vector{typeof(c)}[]
    cr, ci = parts(c)
    for x in 0:(n-1)
        re, im = fill(zero(K), (2n+1)), fill(zero(K), (2n+1))
        for y in 0:(n-1)
            dr, di = parts(bar(pairing[x+1, y+1]))
            re[y+1], re[y+n+1] = dr, -di
            im[y+1], im[y+n+1] = di, dr
        end
        re[x+1] -= sqrt_order * cr; re[x+n+1] -= sqrt_order * ci
        im[x+1] -= sqrt_order * ci; im[x+n+1] += sqrt_order * cr
        append!(rows, [re, im])
        re, im = fill(zero(K), (2n+1)), fill(zero(K), (2n+1))
        ar, ai = parts(a[x+1]); negative = mod(-x, n)
        re[negative+1] += ar; re[negative+n+1] -= ai; re[x+1] -= 1
        im[negative+1] += ai; im[negative+n+1] += ar; im[x+n+1] += 1
        append!(rows, [re, im])
    end
    fixed = [(1, -inv(delta)), (n+1, zero(K))]
    if self_inverse !== nothing
        iseven(n) || reject("odd order has no nonzero self-inverse coordinate")
        x = div(n,2)+1
        a[x]*self_inverse == bar(self_inverse) &&
            self_inverse*bar(self_inverse) == inv(K(n)) ||
            reject("self-inverse coordinate does not cover a valid norm sign")
        re,im = parts(self_inverse)
        append!(fixed, [(x,re), (x+n,im)])
    end
    for (column, value) in fixed
        row = fill(zero(K), (2n+1))
        row[column], row[end] = one(K), value
        push!(rows, row)
    end
    M = matrix(K, rows)
    all(value -> bar(value) == value, M) || reject("linear system is not real")
    r, reduced = rref(M)
    pivots = [findfirst(!iszero, [reduced[i,j] for j in 1:(2n+1)]) for i in 1:r]
    (2n+1) in pivots && return nothing
    free = setdiff(1:2n, pivots)
    d = length(free)
    affine = zero_matrix(K, 2n, d+1)
    for (j, coordinate) in enumerate(free)
        affine[coordinate, j+1] = one(K)
    end
    for (j, coordinate) in enumerate(pivots)
        affine[coordinate, 1] = reduced[j, (2n+1)]
        for (k, variable) in enumerate(free)
            affine[coordinate, k+1] = -reduced[j, variable]
        end
    end
    M[:, 1:2n] * affine == hcat(M[:, (2n+1):(2n+1)], zero_matrix(K, nrows(M), d)) ||
        reject("complete affine reconstruction failed")
    all(bar(value) == value for value in affine) ||
        reject("affine coordinates are not real")
    # Pivot equations and the unchanged free coordinates prove both directions.
    affine, _real_affine_norms(affine,n)
end

function _real_affine_norms(affine,n)
    K,d = base_ring(affine),ncols(affine)-1
    pairs = [(i,j) for i in 1:d for j in i:d]
    norms = zero_matrix(K, n-1, length(pairs)+d+1)
    for x in 2:n
        for row in (x, x+n)
            for (k,(i,j)) in enumerate(pairs)
                norms[x-1,k] += (i==j ? 1 : 2)*affine[row,i+1]*affine[row,j+1]
            end
            for j in 1:d
                norms[x-1,length(pairs)+j] += 2*affine[row,1]*affine[row,j+1]
            end
            norms[x-1,end] += affine[row,1]^2
        end
        norms[x-1,end] -= inv(K(n))
    end
    norms
end

function _z14_exact_base(branch)
    (branch.order,branch.multiplicity) == (14,14) || reject("completion requires Z14+14")
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_base(14,14,
        branch.delta,branch.pairing,branch.a,branch.c)
    conductor = isone(branch.c^56) ? 56 : 168
    K,z = cyclotomic_field(conductor)
    zq = root_of_unity(Q,conductor)
    P,_ = polynomial_ring(Nemo.QQ,"s")
    degree(K)==(conductor==56 ? 24 : 48) &&
        minpoly(P,zq)==change_base_ring(Nemo.QQ,minpoly(z);parent=P) ||
        reject("Z14 coefficient embedding is not injective")
    bar(v) = sum((coeff(v,j)*z^mod(-j,conductor) for j in 0:degree(K)-1); init=zero(K))
    # FLINT evaluates one exact power-basis polynomial without repeated
    # QQBar binary-resultant factorization (also used by CoefficientFields).
    image(v) = Nemo.evaluate(parent(defining_polynomial(K))(v), zq)
    phases = [zq^j for j in 0:conductor-1]
    phase(v) = begin
        index = findfirst(==(v),phases)
        index === nothing && reject("base phase is outside the Z14 coefficient field")
        z^(index-1)
    end
    imaginary_unit = z^div(conductor,4)
    sqrt7 = sum((z^(div(conductor,7)*j*j) for j in 0:6); init=zero(K))/imaginary_unit
    sqrt_order,delta = (z^div(conductor,8)+z^div(7*conductor,8))*sqrt7,7+3*sqrt7
    image(sqrt_order)==sqrt(Q(14)) && image(delta)==branch.delta ||
        reject("Z14 real embedding changed")
    pairing,a,c = phase.(branch.pairing),phase.(branch.a),phase(branch.c)
    image.(bar.(pairing))==conj.(branch.pairing) &&
        image.(bar.(a))==conj.(branch.a) && image(bar(c))==conj(branch.c) ||
        reject("Z14 coefficient conjugation changed")
    half = phase(sqrt(conj(branch.a[8])))/sqrt_order
    K,imaginary_unit,delta,sqrt_order,pairing,a,c,half,bar,image
end

function _constant_one_in_rows(M)
    constant = zero_matrix(base_ring(M),ncols(M),1); constant[end,1] = 1
    solved,weights = can_solve_with_solution(transpose(M),constant;side=:right)
    solved && transpose(M)*weights != constant && reject("norm contradiction replay failed")
    solved
end

function _odd_cyclic_exact_base(branch)
    n = branch.order
    n in (13,15) && branch.multiplicity==n ||
        reject("odd source reduction is qualified only for Z13+13 and Z15+15")
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_base(n,n,
        branch.delta,branch.pairing,branch.a,branch.c)
    conductor = isone(branch.c^(4n)) ? 4n : 12n
    B,z = cyclotomic_field(conductor)
    zq = root_of_unity(Q,conductor)
    P,_ = polynomial_ring(Nemo.QQ,"s")
    minpoly(P,zq)==change_base_ring(Nemo.QQ,minpoly(z);parent=P) ||
        reject("odd cyclic embedding is not injective")
    bar_base(v) = sum((coeff(v,j)*z^mod(-j,conductor)
        for j in 0:degree(B)-1);init=zero(B))
    image_base(v) = Nemo.evaluate(parent(defining_polynomial(B))(v),zq)
    T,t = polynomial_ring(B,"d")
    f = t^2-n*t-n
    is_irreducible(f) && branch.delta^2-n*branch.delta-n==0 ||
        reject("odd cyclic real quadratic extension is not faithful")
    K,delta = number_field(f,"delta";cached=false,check=false)
    bar(v) = K(bar_base(coeff(v,0)))+K(bar_base(coeff(v,1)))*delta
    image(v) = image_base(coeff(v,0))+image_base(coeff(v,1))*branch.delta
    phases = [zq^j for j in 0:conductor-1]
    phase(v) = begin
        index = findfirst(==(v),phases)
        index === nothing && reject("base phase is outside the odd cyclic coefficient field")
        K(z^(index-1))
    end
    im = K(z^div(conductor,4))
    sqrt_order = K(sum((z^(div(conductor,n)*j*j) for j in 0:n-1);init=zero(B)))
    mod(n,4)==3 && (sqrt_order /= im)
    image(im)==root_of_unity(Q,4) && image(sqrt_order)==sqrt(Q(n)) &&
        bar(delta)==delta && sqrt_order^2==n || reject("odd cyclic real embedding changed")
    pairing,a,c = phase.(branch.pairing),phase.(branch.a),phase(branch.c)
    for value in unique([vec(pairing);a;c])
        image(bar(value))==conj(image(value)) || reject("odd cyclic coefficient conjugation changed")
    end
    K,im,delta,sqrt_order,pairing,a,c,bar,image
end

"""Derive the full Z13/Z15 source target over real free coordinates.

Exact Fourier/conjugation elimination is bijective, with no variable division
or nonzero-coordinate assumption. All `1+3n+n^2` original residuals remain.
The invertible character transform proves equivalence of all autocorrelations
to the `n-1` norm equations (b(0) is fixed). Certified degree-at-most-three
norm consequences are necessary only; an unresolved target is not a source
solution, nonexistence claim or category verdict.

`norm_reduction === nothing` records a checked norm contradiction. Otherwise
its constraints use the original affine coordinates, and its substitution
(constant column first) reconstructs them from the retained `free` coordinates.
All returned b, conjugate, norm and residual polynomials use only those new
coordinates. The affine map is bijective on the certified constraint locus;
no coordinate is assumed nonzero.
"""
function reduce_odd_cyclic_branch(branch::CyclicNearGroupBranch; progress=nothing)
    Cuntz = CyclicNearGroupCuntzCategory
    n = branch.order
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_ODD_SOURCE_REDUCTION",6) do advance
        advance(("EXACT_BASE_EMBEDDING",);observe_only=true)
        K,im,delta,sqrt_order,pairing,a,c,bar,image = _odd_cyclic_exact_base(branch)
        advance(("EXACT_BASE_EMBEDDING_RETURNED",))
        advance(("REAL_LINEAR_SYSTEM",4n+2,2n);observe_only=true)
        linear = _cyclic_linear_norms(n,K,im,delta,sqrt_order,pairing,a,c,bar)
        linear === nothing && reject("odd cyclic affine system is inconsistent; no source target emitted")
        affine,norms = linear
        d = ncols(affine)-1
        d>0 || reject("odd cyclic constant target requires explicit completion")
        advance(("REAL_LINEAR_SYSTEM_RETURNED",2n,d))
        advance(("NORM_LINEAR_CONSEQUENCES",d);observe_only=true)
        consequences = _norm_linear_consequences(norms,d)
        advance(("NORM_LINEAR_CONSEQUENCES_RETURNED",consequences===nothing ? -1 : nrows(consequences)))
        reduction = nothing
        if consequences !== nothing
            advance(("NORM_AFFINE_SUBSTITUTION",d,nrows(consequences));observe_only=true)
            r,rows = rref(consequences)
            pivots = Int[findfirst(!iszero,[rows[i,j] for j in 1:d+1]) for i in 1:r]
            d+1 in pivots && reject("unreplayed norm linear contradiction")
            free = setdiff(1:d,pivots)
            isempty(free) && reject("odd cyclic constant norm target requires explicit completion")
            substitution = zero_matrix(K,d,length(free)+1)
            for (j,coordinate) in enumerate(free)
                substitution[coordinate,j+1] = one(K)
            end
            for (i,pivot) in enumerate(pivots)
                substitution[pivot,1] = -rows[i,d+1]
                for (j,coordinate) in enumerate(free)
                    substitution[pivot,j+1] = -rows[i,coordinate]
                end
            end
            # RREF divides only by nonzero constants in the checked field.
            # Projection to unchanged free coordinates is the inverse on the
            # entire constraint locus, including every coordinate-zero stratum.
            all(bar(v)==v for v in consequences) && all(bar(v)==v for v in substitution) &&
                substitution[free,:]==hcat(zero_matrix(K,length(free),1),identity_matrix(K,length(free))) &&
                consequences[:,1:d]*substitution==
                    hcat(-consequences[:,d+1:d+1],zero_matrix(K,nrows(consequences),length(free))) ||
                reject("norm affine substitution or reverse projection failed")
            affine = hcat(affine[:,1:1],zero_matrix(K,2n,length(free))) +
                affine[:,2:d+1]*substitution
            reduction = (constraints=consequences,substitution=substitution,free=free)
            d = length(free)
            norms = _real_affine_norms(affine,n)
        end
        advance(("NORM_AFFINE_SUBSTITUTION_RETURNED",2n,d))
        P,u = polynomial_ring(K,["u$j" for j in 1:d])
        coordinates = [affine[j,1]+sum((affine[j,k+1]*u[k] for k in 1:d);init=zero(P))
            for j in 1:2n]
        b = [coordinates[x]+im*coordinates[x+n] for x in 1:n]
        conjugates = [coordinates[x]-im*coordinates[x+n] for x in 1:n]
        residuals = []
        Cuntz.visit_cyclic_near_group_b_residuals(
                n,delta,pairing,a,b,c,sqrt_order,bar.(pairing),conjugates;
                progress=progress) do row
            push!(residuals,row)
        end
        length(residuals)==b_equation_denominator(n) && all(iszero(row.residual) for row in residuals
            if row.equation in ("B_ZERO","FOURIER","CONJUGATION")) ||
            reject("original linear residual reconstruction failed")
        advance(("COMPLETE_RESIDUALS_RETURNED",b_equation_denominator(n)))
        advance(("AUTOCORRELATION_NORM_REPLAY",n);observe_only=true)
        characters = matrix(K,pairing)
        characters*transpose(matrix(K,bar.(pairing)))==n*identity_matrix(K,n) ||
            reject("character transform is not invertible")
        autocorrelations = [row.residual for row in residuals if row.equation=="AUTOCORRELATION"]
        powers = [[u[i]*u[j] for i in 1:d for j in i:d];u;[one(P)]]
        for x in 1:n
            norm = x==1 ? b[x]*conjugates[x]-inv(delta)^2 :
                sum((norms[x-1,j]*powers[j] for j in eachindex(powers));init=zero(P))
            norm==b[x]*conjugates[x]-(x==1 ? inv(delta)^2 : inv(K(n))) ||
                reject("norm coefficient reconstruction failed")
            sum((bar(pairing[x,y])*autocorrelations[y] for y in 1:n);init=zero(P))==n*norm ||
                reject("original autocorrelation/norm equivalence failed")
        end
        advance(("AUTOCORRELATION_NORM_REPLAY_RETURNED",n))
        (field=K, image=image, affine=affine, b=b, conjugates=conjugates,
            base=(delta=delta,pairing=pairing,a=a,c=c,sqrt_order=sqrt_order,imaginary_unit=im,bar=bar),
            residuals=residuals, norms=norms, norm_reduction=reduction)
    end
end

"""Exact real Z13 source quotient; unexpected shapes are unresolved, not empty.

Norm division and certified row operations derive six quadratics from the
original residuals and their coefficient conjugates. On the declared real
coordinates conjugation adds no restriction. Both ideal containments and the
Groebner criterion are replayed before the cyclic-coordinate quartic is used.
All pivots divide field constants only; no coordinate-zero stratum is lost.
"""
function _z13_source_parameterization(target; progress=nothing)
    target.norm_reduction === nothing && return nothing
    Cuntz,SP = CyclicNearGroupCuntzCategory,SparsePolys
    K = target.field; P = parent(first(target.b)); u = gens(P)
    length(u)==3 && length(target.residuals)==209 || reject("Z13 source shape is unresolved")
    T = typeof(one(K)); bar = target.base.bar
    sparse(p) = SP.SPoly{T}(3,Dict{Vector{Int},T}(
        collect(e)=>v for (e,v) in zip(exponent_vectors(p),coefficients(p))))
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z13_QUARTIC_REDUCTION",5) do advance
        advance(("NORM_ROW_SPACE",nrows(target.norms),ncols(target.norms));observe_only=true)
        r,rows = rref(target.norms)
        r==4 || reject("Z13 norm rank is unresolved")
        solved,weights = can_solve_with_solution(transpose(target.norms),transpose(rows[1:r,:]);side=:right)
        solved && transpose(target.norms)*weights==transpose(rows[1:r,:]) ||
            reject("Z13 norm row-space reconstruction failed")
        powers = [[u[i]*u[j] for i in 1:3 for j in i:3];u;[one(P)]]
        basis = [sparse(sum(rows[i,j]*powers[j] for j in eachindex(powers))) for i in 1:r]
        advance(("NORM_ROW_SPACE_RETURNED",r))
        original = sparse.([row.residual for row in target.residuals])
        remainders = Cuntz._run_counted_progress_stage(
                progress,"CYCLIC_Z13_SOURCE_REMAINDERS",length(original)) do next
            map(enumerate(original)) do (i,p)
                value = SP.reduce_full(p,basis,:degrevlex)
                next(("SOURCE_EQUATION",i))
                value
            end
        end
        nonzero = filter(!iszero,remainders)
        isempty(nonzero) && reject("Z13 cubic source shape is unresolved")
        exponents = sort!(unique(vcat([collect(keys(p.terms)) for p in nonzero]...));
            lt=(left,right)->SP.mono_lt(:degrevlex,right,left))
        M = matrix(K,[[get(p.terms,e,zero(K)) for e in exponents] for p in nonzero])
        M = vcat(M,matrix(K,[bar(M[i,j]) for i in 1:nrows(M),j in 1:ncols(M)]))
        advance(("CUBIC_ROW_SPACE",nrows(M),ncols(M));observe_only=true)
        cubic_rank,reduced = rref(M)
        solved,weights = can_solve_with_solution(transpose(M),transpose(reduced[1:cubic_rank,:]);side=:right)
        solved && transpose(M)*weights==transpose(reduced[1:cubic_rank,:]) ||
            reject("Z13 cubic row-space reconstruction failed")
        for i in 1:cubic_rank
            all(iszero(reduced[i,j]) for j in eachindex(exponents) if sum(exponents[j])>2) || continue
            push!(basis,SP.SPoly{T}(3,Dict(exponents[j]=>reduced[i,j]
                for j in eachindex(exponents) if !iszero(reduced[i,j]))))
        end
        length(basis)==6 && all(!iszero,basis) || reject("Z13 quadratic closure is unresolved")
        advance(("CUBIC_ROW_SPACE_RETURNED",cubic_rank,length(basis)))
        advance(("GROEBNER_AND_IDEAL_REPLAY",length(basis));observe_only=true)
        SP.buchberger_certified(basis,:degrevlex) || reject("Z13 quadratic basis is unresolved")
        # Reverse containment: all original generators, their actual
        # coefficient conjugates and every norm vanish in the derived ideal.
        conjugate(p) = SP.SPoly{T}(3,Dict(e=>bar(v) for (e,v) in p.terms))
        norms = [sparse(sum(target.norms[i,j]*powers[j] for j in eachindex(powers))) for i in 1:12]
        all(iszero(SP.reduce_full(p,basis,:degrevlex)) for p in [original;conjugate.(original);norms]) ||
            reject("Z13 source ideal containment failed")
        advance(("GROEBNER_AND_IDEAL_REPLAY_RETURNED",209,length(SP.standard_monomials(basis,:degrevlex))))
        advance(("CYCLIC_COORDINATE",4);observe_only=true)
        f,coordinates = _cyclic_quartic_coordinates(basis,P,bar)
        U = parent(f)
        advance(("CYCLIC_COORDINATE_RETURNED",degree(f)))
        substitute(p) = sum((v*prod(coordinates[i]^e[i] for i in 1:3)
            for (e,v) in p.terms);init=zero(U))
        Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z13_QUARTIC_REPLAY",length(original)) do next
            for (i,p) in enumerate(original)
                iszero(rem(substitute(p),f)) || reject("Z13 quartic omitted a source equation")
                next(("SOURCE_EQUATION",i))
            end
        end
        all(iszero(rem(substitute(p),f)) for p in [basis;norms]) || reject("Z13 quartic ideal reconstruction failed")
        advance(("QUARTIC_REPLAY_RETURNED",209))
        f,coordinates
    end
end

"""Recover a reversible real quartic from the checked four-dimensional quotient.

Both odd source reductions use the basis 1,u1,u2,u3. The caller proves its
source-ideal equality; here the multiplication map and inverse coordinates
are checked. A noncyclic, nonreal or nonreduced quotient is unresolved.
"""
function _cyclic_quartic_coordinates(basis,P,bar)
    SP = SparsePolys
    K,u = base_ring(P),gens(P); T = typeof(one(K))
    length(u)==3 || reject("cyclic quartic requires three quotient coordinates")
    sparse(p) = SP.SPoly{T}(3,Dict(collect(e)=>c for
        (e,c) in zip(exponent_vectors(p),coefficients(p))))
    monomials = [[0,0,0],[1,0,0],[0,1,0],[0,0,1]]
    Set(SP.standard_monomials(basis,:degrevlex))==Set(monomials) ||
        reject("cyclic quartic quotient basis is unresolved")
    multiplication = zero_matrix(K,4,4)
    for (j,e) in enumerate(monomials)
        value = SP.reduce_full(SP.SPoly{T}(3,Dict(e.+[0,0,1]=>one(K))),basis,:degrevlex)
        all(key in monomials for key in keys(value.terms)) || reject("multiplication left the quotient basis")
        for (i,key) in enumerate(monomials)
            multiplication[i,j] = get(value.terms,key,zero(K))
        end
    end
    V = hcat([multiplication^j*identity_matrix(K,4)[:,1:1] for j in 0:3]...)
    solved,A = can_solve_with_solution(V,identity_matrix(K,4);side=:right)
    solved && V*A==identity_matrix(K,4) || reject("cyclic coordinate is unresolved")
    U,t = polynomial_ring(K,"t")
    f = charpoly(U,multiplication)
    coordinates = [sum(A[i,j+1]*t^(i-1) for i in 1:4) for j in 1:3]
    degree(f)==4 && isone(leading_coefficient(f)) && degree(gcd(f,derivative(f)))==0 &&
        coordinates[3]==t && all(bar(c)==c for p in [f;coordinates] for c in coefficients(p)) ||
        reject("real square-free quartic is unresolved")
    back(p) = sparse(sum((coeff(p,j)*u[3]^j for j in 0:degree(p));init=zero(P)))
    all(iszero(SP.reduce_full(back(coordinates[j])-sparse(u[j]),basis,:degrevlex)) for j in 1:3) &&
        iszero(SP.reduce_full(back(f),basis,:degrevlex)) || reject("inverse quartic coordinate replay failed")
    f,coordinates
end

"""Exact Z15 real source quotient, retaining every original/conjugate equation.

Certified row combinations of the sources and norm multiples give two real
linear constraints and six quadratics. The affine projection is invertible
on the whole constraint locus, including zero strata. Reverse reduction of
all 626 inputs and the Groebner criterion prove ideal equality, not a sample.
"""
function _z15_source_parameterization(target; progress=nothing)
    target.norm_reduction === nothing && return nothing
    Cuntz,SP = CyclicNearGroupCuntzCategory,SparsePolys
    K,P = target.field,parent(first(target.b)); u = gens(P)
    d = length(u); T = typeof(one(K)); bar = target.base.bar
    d==5 && length(target.residuals)==271 || reject("Z15 source shape is unresolved")
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z15_QUARTIC_REDUCTION",5) do advance
        powers = [[u[i]*u[j] for i in 1:d for j in i:d];u;[one(P)]]
        norms = [sum(target.norms[i,j]*powers[j] for j in eachindex(powers))
            for i in 1:nrows(target.norms)]
        conjugate(p) = sum((bar(c)*prod(u[i]^e[i] for i in 1:d)
            for (e,c) in zip(exponent_vectors(p),coefficients(p)));init=zero(P))
        original = [row.residual for row in target.residuals]
        inputs = [original;conjugate.(original);norms;[p*x for p in norms for x in u]]
        length(inputs)==626 || reject("Z15 source input denominator changed")
        polynomials = unique([inv(leading_coefficient(p))*p for p in inputs if !iszero(p)])
        exponents = sort!(unique([Tuple(e) for p in polynomials for e in exponent_vectors(p)]);
            by=e->(-sum(e),Tuple(-v for v in e)))
        rows = [Dict(Tuple(e)=>c for (e,c) in zip(exponent_vectors(p),coefficients(p))) for p in polynomials]
        M = matrix(K,[[get(row,e,zero(K)) for e in exponents] for row in rows])
        advance(("FULL_ROW_SPACE",nrows(M),ncols(M));observe_only=true)
        # Native LU selects independent ORIGINAL rows. Only that small basis
        # needs RREF; no second wide transpose-RREF is needed to select it.
        # The certificate below proves each consequence from these rows, and
        # both complete original-input replays still prove reverse containment.
        permutation = one(SymmetricGroup(nrows(M)))
        r = lu!(permutation,deepcopy(M))
        row_order = inv(permutation)
        independent = M[Int[row_order[i] for i in 1:r],:]
        advance(("INDEPENDENT_ORIGINAL_ROWS",r,nrows(M));observe_only=true)
        rank_rows,reduced = rref(independent)
        rank_rows==r || reject("Z15 independent original-row rank changed")
        row_degree(i) = maximum(sum(exponents[j]) for j in eachindex(exponents) if !iszero(reduced[i,j]))
        low = Int[i for i in 1:r if row_degree(i)<=2]
        linear = Int[i for i in low if row_degree(i)<=1]
        all(row_degree(i)>0 for i in low) || reject("Z15 source has an unresolved constant consequence")
        advance(("ORIGINAL_ROW_CERTIFICATE",r,length(low));observe_only=true)
        solved,certificate = can_solve_with_solution(transpose(independent),transpose(reduced[low,:]);side=:right)
        solved && transpose(independent)*certificate==transpose(reduced[low,:]) ||
            reject("Z15 source row-space reconstruction failed")
        advance(("LOW_DEGREE_CONSEQUENCES_RETURNED",r,length(low),length(linear)))
        polynomial(i) = sum((reduced[i,j]*prod(u[k]^exponents[j][k] for k in 1:d)
            for j in eachindex(exponents));init=zero(P))
        units = [ntuple(k->Int(k==j),d) for j in 1:d]
        linear_rows = matrix(K,[[get(Dict(Tuple(e)=>c for (e,c) in
            zip(exponent_vectors(polynomial(i)),coefficients(polynomial(i)))),e,zero(K))
            for e in [units;[ntuple(_->0,d)]]] for i in linear])
        rank_linear,L = rref(linear_rows)
        rank_linear==length(linear)==2 || reject("Z15 real linear reduction is unresolved")
        pivots = Int[findfirst(!iszero,[L[i,j] for j in 1:d]) for i in 1:rank_linear]
        free = setdiff(1:d,pivots)
        Q,v = polynomial_ring(K,["v$j" for j in eachindex(free)])
        substitution = [zero(Q) for _ in 1:d]
        for (j,k) in enumerate(free); substitution[k]=v[j]; end
        for (i,k) in enumerate(pivots)
            substitution[k] = -L[i,d+1]-sum(L[i,f]*v[j] for (j,f) in enumerate(free))
        end
        substitute(p) = sum((c*prod(substitution[i]^e[i] for i in 1:d)
            for (e,c) in zip(exponent_vectors(p),coefficients(p)));init=zero(Q))
        all(iszero(substitute(polynomial(i))) for i in linear) && substitution[free]==v &&
            all(bar(c)==c for p in substitution for c in coefficients(p)) ||
            reject("Z15 real affine substitution or inverse projection failed")
        advance(("BIJECTIVE_REAL_SUBSTITUTION_RETURNED",d,length(free)))
        quadratics = filter(!iszero,substitute.(polynomial.(low)))
        monomials = sort!(unique([collect(e) for p in quadratics for e in exponent_vectors(p)]);
            lt=(left,right)->SP.mono_lt(:degrevlex,right,left))
        qm = matrix(K,[[get(Dict(collect(e)=>c for (e,c) in
            zip(exponent_vectors(p),coefficients(p))),e,zero(K)) for e in monomials] for p in quadratics])
        qr,qrows = rref(qm)
        basis = [SP.SPoly{T}(3,Dict(monomials[j]=>qrows[i,j] for j in eachindex(monomials)
            if !iszero(qrows[i,j]))) for i in 1:qr]
        advance(("GROEBNER_AND_IDEAL_REPLAY",qr,length(inputs));observe_only=true)
        qr==6 && SP.buchberger_certified(basis,:degrevlex) || reject("Z15 quadratic closure is unresolved")
        sparse(p) = SP.SPoly{T}(3,Dict(collect(e)=>c for (e,c) in zip(exponent_vectors(p),coefficients(p))))
        all(iszero(SP.reduce_full(sparse(substitute(p)),basis,:degrevlex)) for p in inputs) ||
            reject("Z15 source ideal containment failed")
        advance(("GROEBNER_AND_IDEAL_REPLAY_RETURNED",qr,length(inputs)))
        advance(("CYCLIC_COORDINATE",4);observe_only=true)
        f,coordinates = _cyclic_quartic_coordinates(basis,Q,bar)
        U = parent(f)
        to_quartic(p) = sum((c*prod(coordinates[i]^e[i] for i in 1:3)
            for (e,c) in zip(exponent_vectors(p),coefficients(p)));init=zero(U))
        images = [rem(to_quartic(p),f) for p in substitution]
        advance(("CYCLIC_COORDINATE_RETURNED",degree(f)))
        Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z15_QUARTIC_REPLAY",length(inputs)) do next
            for (i,p) in enumerate(inputs)
                value = sum((c*prod(images[j]^e[j] for j in 1:d)
                    for (e,c) in zip(exponent_vectors(p),coefficients(p)));init=zero(U))
                iszero(rem(value,f)) || reject("Z15 quartic omitted a source equation")
                next(("SOURCE_EQUATION",i))
            end
        end
        advance(("QUARTIC_REPLAY_RETURNED",length(inputs)))
        f,images
    end
end

"""Screen both signs using necessary linear/norm equations; survival is unresolved.

Fourier transformation of autocorrelation gives 14*|b(x)|²=1 for x != 0.
At x=7, conjugation forces b(7)=±sqrt(conj(a(7)))/sqrt(14). Neither sign
is omitted. The complete real linear system and all thirteen norm equations
are retained. An exclusion needs a checked constant-one row-space certificate.
"""
function screen_z14_branch(branch::CyclicNearGroupBranch; progress=nothing)
    K,im,delta,sqrt_order,pairing,a,c,half,bar,_ = _z14_exact_base(branch)
    CyclicNearGroupCuntzCategory._run_counted_progress_stage(
            progress,"CYCLIC_Z14_NECESSARY_SCREEN",2) do advance
        map(0:1) do sign
            advance(("LINEAR_NORMS",sign); observe_only=true)
            solution = _cyclic_linear_norms(14,K,im,delta,sqrt_order,pairing,a,c,bar;
                self_inverse=(-1)^sign*half)
            if solution === nothing
                result = (sign=sign, outcome=:EXCLUDED_LINEAR, free_real_coordinates=0, norm_rank=0)
            else
                affine,norms = solution
                result = (sign=sign, outcome=_constant_one_in_rows(norms) ? :EXCLUDED_NORM_ROW_SPACE : :UNRESOLVED,
                    free_real_coordinates=ncols(affine)-1, norm_rank=rank(norms))
            end
            advance(("SIGN_RETURNED",sign,String(result.outcome)))
            result
        end
    end
end

function _norm_linear_consequences(norms,d)
    K = base_ring(norms)
    unit = [ntuple(k->Int(k==j),d) for j in 1:d]
    zeroexp = ntuple(_->0,d)
    powers = [[Tuple(unit[i].+unit[j]) for i in 1:d for j in i:d]; unit; [zeroexp]]
    length(powers)==ncols(norms) || reject("norm monomial accounting changed")
    multipliers = [zeroexp;unit]
    exponents = sort!(unique([Tuple(e.+m) for e in powers for m in multipliers]);
        by=e->(-sum(e),Tuple(-v for v in e)))
    column = Dict(e=>j for (j,e) in enumerate(exponents))
    M = zero_matrix(K,nrows(norms)*length(multipliers),length(exponents))
    for (i,m) in enumerate(multipliers), row in 1:nrows(norms), (j,e) in enumerate(powers)
        M[(i-1)*nrows(norms)+row,column[Tuple(e.+m)]] += norms[row,j]
    end
    # Each row is one original norm times 1 or a free real coordinate.
    r,reduced = rref(M)
    rows = [i for i in 1:r if all(iszero(reduced[i,j])
        for (j,e) in enumerate(exponents) if sum(e)>1)]
    # Degree-descending RREF already exposes the entire degree <= 1 row
    # subspace, including a constant contradiction. An empty subspace has no
    # claimed consequences to certify and needs no second factorization.
    isempty(rows) && return zero_matrix(K,0,d+1)
    solved,certificate = can_solve_with_solution(transpose(M),transpose(reduced[rows,:]);side=:right)
    solved && transpose(M)*certificate==transpose(reduced[rows,:]) ||
        reject("derived linear consequences left the original norm ideal")
    linear = reduced[rows, [column[e] for e in [unit;[zeroexp]]]]
    any(all(iszero(linear[i,j]) for j in 1:d) && !iszero(linear[i,d+1])
        for i in 1:nrows(linear)) && return nothing
    linear
end

function _z14_norm_parameterization(norms,d)
    _constant_one_in_rows(norms) && return nothing
    d in (2,3) || reject("Z14 norm dimension is unresolved")
    linear = _norm_linear_consequences(norms,d)
    linear === nothing && return nothing
    nrows(linear)==d-1 || reject("norm linear consequences do not leave one coordinate")
    K = base_ring(norms)
    unit = [ntuple(k->Int(k==j),d) for j in 1:d]
    powers = [[Tuple(unit[i].+unit[j]) for i in 1:d for j in i:d]; unit; [ntuple(_->0,d)]]
    order = collect(d:-1:1) # Preserve the fixed branch's first free coordinate/root ordering.
    _,linear = rref(linear[:,[order;d+1]])
    pivots = [findfirst(!iszero,[linear[i,j] for j in 1:d+1]) for i in 1:d-1]
    d+1 in pivots && reject("unreplayed linear contradiction")
    free = only(setdiff(1:d,pivots))
    P,t = polynomial_ring(K,"u")
    coordinates = [zero(P) for _ in 1:d]; coordinates[order[free]]=t
    for (i,pivot) in enumerate(pivots)
        coordinates[order[pivot]] = -linear[i,d+1]-linear[i,free]*t
    end
    all(iszero(linear[i,d+1]+sum((linear[i,j]*coordinates[order[j]]
        for j in 1:d);init=zero(P))) for i in 1:d-1) ||
        reject("norm linear coordinate reconstruction failed")
    monomials = [prod((coordinates[i]^e[i] for i in 1:d);init=one(P)) for e in powers]
    polynomials = [sum((norms[i,j]*monomials[j] for j in 1:ncols(norms));init=zero(P))
        for i in 1:nrows(norms)]
    f = zero(P); weights = [zero(P) for _ in polynomials]
    for (i,p) in enumerate(polynomials)
        iszero(p) && continue
        f,s,tweight = gcdx(f,p)
        weights = [s*w for w in weights]; weights[i] += tweight
    end
    sum((weights[i]*polynomials[i] for i in eachindex(weights));init=zero(P))==f ||
        reject("norm gcd Bezout reconstruction failed")
    degree(f)==0 && return nothing
    degree(f)==2 && isone(leading_coefficient(f)) || reject("norm solution polynomial is unresolved")
    all(iszero(rem(p,f)) for p in polynomials) || reject("norm reconstruction omitted an equation")
    f,coordinates
end

function _affine_b_polynomials(affine, f, free_coordinates, imaginary_unit)
    P = parent(f)
    n = div(nrows(affine),2)
    nrows(affine)==2n || reject("source affine dimension is not even")
    coordinates = [rem(affine[j,1]+sum((affine[j,k+1]*free_coordinates[k]
        for k in eachindex(free_coordinates)); init=zero(P)), f) for j in 1:2n]
    [coordinates[x]+imaginary_unit*coordinates[x+n] for x in 1:n]
end

"""Materialize exact images of a real square-free number-field quotient.

The rational norm supplies every possible root. Exact divisibility and
square-freeness fix the number of roots in the selected embedding. Rigorous
balls may only exclude candidates; reaching that exact count proves the
whole root set. Coordinate characteristic polynomials and unique enclosure
matches then prove each image, without costly binary QQBar resultants.
There is no fixed-precision acceptance, clipped root set or numeric fitting.
"""
function _real_quotient_images(f, polynomials, raw_image; progress=nothing)
    Cuntz = CyclicNearGroupCuntzCategory
    K,U,d = base_ring(f),parent(f),degree(f)
    d>0 && isone(leading_coefficient(f)) && degree(gcd(f,derivative(f)))==0 ||
        reject("source image quotient must be monic and square-free")
    images = Dict{typeof(one(K)),Exact}()
    image(v) = get!(() -> raw_image(v),images,v)
    norm_roots = Dict{Nemo.QQPolyRingElem,Vector{Exact}}()
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_REAL_QUOTIENT_IMAGES",length(polynomials)+1) do advance
        function superset(p, label)
            p = divexact(p,gcd(p,derivative(p)))
            advance(("RATIONAL_NORM",label,degree(p));observe_only=true)
            normpoly = Hecke.absolute_norm(p)
            normpoly = divexact(normpoly,gcd(normpoly,derivative(normpoly)))
            degree(normpoly)>0 && iszero(rem(change_base_ring(K,normpoly;parent=U),p)) ||
                reject("source norm polynomial omitted a root")
            advance(("RATIONAL_NORM_RETURNED",label,degree(normpoly));observe_only=true)
            get!(norm_roots,normpoly) do
                advance(("NORM_ROOT_ISOLATION",label,degree(normpoly));observe_only=true)
                norm_candidates = unique(Nemo.roots(Q,normpoly))
                length(norm_candidates)==degree(normpoly) || reject("source norm root denominator changed")
                advance(("NORM_ROOT_ISOLATION_RETURNED",label,length(norm_candidates));observe_only=true)
                norm_candidates
            end
        end
        candidates = superset(f,"SOURCE")
        coefficients = [image(coeff(f,j)) for j in 0:d]
        all(iszero(imag(c)) for c in coefficients) || reject("source quotient is not real")
        precision = 64
        while length(candidates)>d
            CC = AcbField(precision;cached=false)
            c = CC.(coefficients)
            candidates = filter(candidates) do root
                value = last(c); x = CC(root)
                for a in reverse(c[1:end-1]); value=value*x+a; end
                contains_zero(value)
            end
            length(candidates)>=d || reject("source root enclosure lost a required root")
            advance(("SOURCE_ROOT_EXCLUSION",precision,length(candidates),d);observe_only=true)
            precision = Base.checked_mul(precision,2)
        end
        length(candidates)==d || reject("source root count is unresolved")
        roots = sort!(filter(root->iszero(imag(root)),candidates);lt=Nemo.is_less_root_order)
        advance(("REAL_ROOTS_RETURNED",length(roots),d))
        found = [Exact[] for _ in roots]
        multiplication = zero_matrix(K,d,d)
        for j in 1:d-1; multiplication[j+1,j]=1; end
        for j in 1:d; multiplication[j,d]=-coeff(f,j-1); end
        powers = [multiplication^j for j in 0:d-1]
        for (ordinal, polynomial) in enumerate(polynomials)
            p = rem(polynomial,f)
            advance(("COORDINATE",ordinal,length(polynomials));observe_only=true)
            if degree(p)<=0
                for row in found; push!(row,image(coeff(p,0))); end
            elseif !isempty(roots)
                operator = sum((coeff(p,j)*powers[j+1] for j in 0:degree(p));init=zero_matrix(K,d,d))
                characteristic = charpoly(U,operator)
                iszero(rem(evaluate(characteristic,p),f)) || reject("source coordinate annihilator replay failed")
                values = superset(characteristic,ordinal)
                c = [image(coeff(p,j)) for j in 0:degree(p)]
                for (i,root) in enumerate(roots)
                    precision = 64
                    possible = values
                    while true
                        CC = AcbField(precision;cached=false)
                        value=CC(last(c)); x=CC(root)
                        for a in reverse(c[1:end-1]); value=value*x+CC(a); end
                        possible = filter(candidate->overlaps(CC(candidate),value),possible)
                        isempty(possible) && reject("source coordinate enclosure lost its image")
                        if length(possible)==1
                            push!(found[i],only(possible)); break
                        end
                        advance(("COORDINATE_REFINEMENT",ordinal,i,precision,length(possible));observe_only=true)
                        precision = Base.checked_mul(precision,2)
                    end
                end
            end
            advance(("COORDINATE_RETURNED",ordinal,length(roots)))
        end
        (roots=roots,images=found)
    end
end

"""Complete one Z13 source branch, not a complete category or family census.

All original source equations hold modulo the certified quartic. Every real
root and its b/conjugate images are materialized by exact annihilators and
rigorous exclusion. Unexpected algebra or failed replay throws, never returns
an empty source set. Checked norm contradictions are genuine exclusions.
"""
function complete_z13_branch(branch::CyclicNearGroupBranch; progress=nothing)
    (branch.order,branch.multiplicity)==(13,13) || reject("completion requires Z13+13")
    target = reduce_odd_cyclic_branch(branch;progress=progress)
    parameterization = _z13_source_parameterization(target;progress=progress)
    parameterization === nothing && return Vector{Exact}[]
    f,coordinates = parameterization
    b = _affine_b_polynomials(target.affine,f,coordinates,target.base.imaginary_unit)
    conjugates = [parent(f)([target.base.bar(coeff(p,j)) for j in 0:degree(p)]) for p in b]
    substitute(p) = sum((v*prod(coordinates[i]^e[i] for i in 1:3)
        for (e,v) in zip(exponent_vectors(p),coefficients(p)));init=zero(parent(f)))
    all(rem(substitute(target.b[j]),f)==b[j] &&
        rem(substitute(target.conjugates[j]),f)==conjugates[j] for j in 1:13) ||
        reject("Z13 source images differ from the fully replayed affine map")
    result = _real_quotient_images(f,[b;conjugates],target.image;progress=progress)
    all(length(row)==26 && row[14:26]==conj.(row[1:13]) for row in result.images) ||
        reject("Z13 actual source conjugate reconstruction failed")
    solutions = [row[1:13] for row in result.images]
    length(unique(solutions))==length(result.roots) || reject("Z13 source roots lost distinctness")
    solutions
end

"""Propose rational field coordinates for the selected Z13 p1-q12-c1 base.

The proved quartic contains a 96-dimensional rational subalgebra generated
by b(1). Solve for every source coordinate in that power basis, replay the
maps in the original quotient and prove the defining polynomial irreducible.
The degree is a checked shape for this base, not a cap on general search.
Other bases return nothing. These remain untrusted coordinates: the caller
must check a faithful actual embedding, every input image and all equations.
"""
function z13_source_field_coordinates(invariants; progress=nothing)
    (invariants.order,invariants.multiplicity)==(13,13) || return nothing
    branch = only(b for b in enumerate_cyclic_near_group_branches(13;pairing_parameters=[1])
        if branch_key(b)=="z13-plus-13-p1-q12-c1")
    (invariants.delta,invariants.pairing,invariants.a,invariants.c)==
        (branch.delta,branch.pairing,branch.a,branch.c) || return nothing
    length(invariants.b)==13 || return nothing
    Cuntz = CyclicNearGroupCuntzCategory
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z13_SOURCE_FIELD",5) do advance
        target = reduce_odd_cyclic_branch(branch;progress=progress)
        f,free = _z13_source_parameterization(target;progress=progress)
        K,P,base = target.field,parent(f),target.base
        B = base_ring(parent(defining_polynomial(K)))
        (degree(f),degree(K),degree(B))==(4,2,24) ||
            reject("Z13 source-field quotient shape is unresolved")
        b = _affine_b_polynomials(target.affine,f,free,base.imaginary_unit)
        conjugates = [P([base.bar(coeff(p,j)) for j in 0:degree(p)]) for p in b]
        polynomials = vcat(P.(vec(base.pairing)),P.(base.a),b,
            P.(vec(base.bar.(base.pairing))),conjugates,
            P.([base.delta,base.sqrt_order,base.c]))
        values = vcat(vec(invariants.pairing),invariants.a,invariants.b,
            vec(conj.(invariants.pairing)),conj.(invariants.b),
            Exact[invariants.delta,sqrt(Q(13)),invariants.c])
        length(values)==length(polynomials)==380 || reject("Z13 source accounting changed")
        advance(("QUOTIENT_RETURNED",4,380))
        # Use the original quotient directly: no second complex-coordinate
        # quotient or number-field factorization is needed for this solve.
        powers = typeof(f)[]
        power = one(P)
        Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z13_RATIONAL_BASIS",96) do next
            for exponent in 0:95
                push!(powers,power)
                power = rem(power*b[2],f)
                next(("SOURCE_POWER",exponent))
            end
        end
        advance(("RATIONAL_BASIS_RETURNED",192,96))
        targets = unique(polynomials)
        advance(("RATIONAL_SOLVE",192,96,length(targets)+1);observe_only=true)
        X = _rational_quotient_coordinates(f,powers,[targets;power];progress=progress)
        advance(("RATIONAL_SOLVE_RETURNED",length(targets)+1))
        R,x = polynomial_ring(Nemo.QQ,"source")
        preimages = [sum(X[i,j]*x^(i-1) for i in 1:96) for j in 1:ncols(X)]
        defining = x^96-last(preimages)
        advance(("QUOTIENT_REPLAY_RETURNED",length(targets)))
        advance(("RATIONAL_IRREDUCIBILITY",degree(defining));observe_only=true)
        degree(defining)==96 && isone(leading_coefficient(defining)) &&
            is_irreducible(defining) || reject("Z13 primitive source field is unresolved")
        advance(("RATIONAL_IRREDUCIBILITY_RETURNED",96))
        lookup = Dict(p=>preimages[j] for (j,p) in enumerate(targets))
        (polynomial=defining,root=invariants.b[2],
            coordinates=Dict(value=>lookup[p] for (value,p) in zip(values,polynomials)))
    end
end

"""Solve and replay exact rational coordinates in an odd-source quotient.

The basis may span a subalgebra (Z13: 96 in 192) or the whole quotient
(Z15: 128 in 128). Independence and every requested image are mandatory;
failure to span is unresolved, never permission to drop a source coordinate.
"""
function _rational_quotient_coordinates(f,powers,targets; progress=nothing)
    K = base_ring(f); B = base_ring(parent(defining_polynomial(K)))
    rows,columns = degree(f)*degree(K)*degree(B),length(powers)
    all(parent(p)===parent(f) && degree(p)<degree(f) for p in [powers;targets]) ||
        reject("source quotient coordinates must be reduced in the original parent")
    vector(p) = [coeff(coeff(coeff(p,k),j),i) for k in 0:degree(f)-1
        for j in 0:degree(K)-1 for i in 0:degree(B)-1]
    basis = vector.(powers); images = vector.(targets)
    V = matrix(Nemo.QQ,rows,columns,[basis[j][i] for i in 1:rows for j in 1:columns])
    W = matrix(Nemo.QQ,rows,length(targets),[images[j][i] for i in 1:rows for j in eachindex(targets)])
    CyclicNearGroupCuntzCategory._run_counted_progress_stage(
            progress,"CYCLIC_RATIONAL_QUOTIENT_COORDINATES",2) do advance
        advance(("EXACT_LINEAR_SOLVE",rows,columns,length(targets));observe_only=true)
        solved,X = can_solve_with_solution(V,W;side=:right)
        solved && V*X==W && rank(V)==columns || reject("rational source basis does not span its targets")
        advance(("EXACT_LINEAR_SOLVE_RETURNED",rows,columns,length(targets)))
        all(sum((X[i,j]*powers[i] for i in eachindex(powers));init=zero(parent(f)))==p
            for (j,p) in enumerate(targets)) || reject("rational source coordinate replay failed")
        advance(("QUOTIENT_REPLAY_RETURNED",length(targets)))
        X
    end
end

"""Propose the selected Z15 p1-q14-c1 source's complete 64-by-2 basis.

Inside the proved quartic, u=sqrt(15)*b(1)*c generates a degree-64 subfield.
Both its powers and sqrt(15) times those powers are needed to span the full
128-dimensional rational quotient. The existing coefficient consumer checks
the actual embedding, every source/conjugate image and all source equations.
Other bases return nothing; this is not a category constructor or census.
"""
function z15_source_field_coordinates(invariants; progress=nothing)
    (invariants.order,invariants.multiplicity)==(15,15) || return nothing
    branch = only(b for b in enumerate_cyclic_near_group_branches(15;pairing_parameters=[1])
        if branch_key(b)=="z15-plus-15-p1-q14-c1")
    (invariants.delta,invariants.pairing,invariants.a,invariants.c)==
        (branch.delta,branch.pairing,branch.a,branch.c) || return nothing
    length(invariants.b)==15 || return nothing
    Cuntz = CyclicNearGroupCuntzCategory
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z15_SOURCE_FIELD",4) do advance
        target = reduce_odd_cyclic_branch(branch;progress=progress)
        f,free = _z15_source_parameterization(target;progress=progress)
        K,P,base = target.field,parent(f),target.base
        B = base_ring(parent(defining_polynomial(K)))
        (degree(f),degree(K),degree(B))==(4,2,16) || reject("Z15 source-field quotient shape is unresolved")
        b = _affine_b_polynomials(target.affine,f,free,base.imaginary_unit)
        conjugates = [P([base.bar(coeff(p,j)) for j in 0:degree(p)]) for p in b]
        polynomials = vcat(P.(vec(base.pairing)),P.(base.a),b,
            P.(vec(base.bar.(base.pairing))),conjugates,P.([base.delta,base.sqrt_order,base.c]))
        values = vcat(vec(invariants.pairing),invariants.a,invariants.b,
            vec(conj.(invariants.pairing)),conj.(invariants.b),Exact[invariants.delta,sqrt(Q(15)),invariants.c])
        length(values)==length(polynomials)==498 || reject("Z15 source accounting changed")
        advance(("QUOTIENT_RETURNED",4,498))
        generator = rem(P(base.sqrt_order)*b[2]*P(base.c),f)
        powers = typeof(f)[]; power = one(P)
        Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z15_RATIONAL_BASIS",64) do next
            for exponent in 0:63
                push!(powers,power)
                power = rem(power*generator,f)
                next(("SOURCE_POWER",exponent))
            end
        end
        append!(powers,[rem(P(base.sqrt_order)*p,f) for p in powers])
        targets = unique(polynomials)
        X = _rational_quotient_coordinates(f,powers,[targets;power];progress=progress)
        all(iszero(X[i,end]) for i in 65:128) || reject("Z15 proposed generator does not close in degree 64")
        R,x = polynomial_ring(Nemo.QQ,"source")
        defining = x^64-sum(X[i,end]*x^(i-1) for i in 1:64)
        advance(("RATIONAL_BASIS_RETURNED",128,128,length(targets)))
        root = sqrt(Q(15))*invariants.b[2]*invariants.c
        minimal = minpoly(R,root)
        degree(defining)==64 && isone(leading_coefficient(defining)) &&
            degree(gcd(defining,derivative(defining)))==0 &&
            defining*leading_coefficient(minimal)==minimal || reject("Z15 source embedding does not match its quotient")
        field,_ = number_field(minimal,"normalized_source";cached=false,check=false)
        S,t = polynomial_ring(field,"t")
        extension = t^2-15
        advance(("SOURCE_TOWER_IRREDUCIBILITY",64,2);observe_only=true)
        is_irreducible(extension) || reject("Z15 source quadratic tower is unresolved")
        advance(("SOURCE_TOWER_IRREDUCIBILITY_RETURNED",64,2))
        preimages = [S(field(sum(X[i,j]*x^(i-1) for i in 1:64))) +
            t*S(field(sum(X[64+i,j]*x^(i-1) for i in 1:64))) for j in eachindex(targets)]
        lookup = Dict(p=>preimages[j] for (j,p) in enumerate(targets))
        coordinates = Dict{Exact,typeof(extension)}()
        for (value,p) in zip(values,polynomials)
            haskey(coordinates,value) && coordinates[value]!=lookup[p] &&
                reject("Z15 supplied values collapse distinct source coordinates")
            coordinates[value] = lookup[p]
        end
        advance(("SOURCE_COORDINATES_RETURNED",length(coordinates)))
        (field=field,base_root=root,polynomial=extension,root=sqrt(Q(15)),coordinates=coordinates)
    end
end

"""Propose explicit field coordinates for a supplied Z14 source, not validity.

Reuse the source solver's cyclotomic base and linear/quadratic coordinates.
The supplied b vector selects a root; every proposed coordinate must reproduce
the actual input, including its conjugates. A nonmatch returns nothing for the
general coefficient route. No source equation or category check is skipped.
"""
function z14_source_field_coordinates(invariants; progress=nothing)
    (invariants.order, invariants.multiplicity) == (14,14) || return nothing
    Cuntz = CyclicNearGroupCuntzCategory
    Cuntz._run_progress_stage(progress, "CYCLIC_Z14_EXPLICIT_FIELD_COORDINATES", 1) do
        K,im,delta,sqrt_order,pairing,a,c,half,bar,raw_image = _z14_exact_base(invariants)
        images = Dict{typeof(c),Exact}()
        image(v) = get!(() -> raw_image(v),images,v)
        length(invariants.b) == 14 || return nothing
        sign = findfirst(s -> invariants.b[8] == (-1)^s*image(half), 0:1)
        sign === nothing && return nothing
        linear = _cyclic_linear_norms(14,K,im,delta,sqrt_order,pairing,a,c,bar;
            self_inverse=(-1)^(sign-1)*half)
        linear === nothing && return nothing
        affine,norms = linear
        result = _z14_norm_parameterization(norms,ncols(affine)-1)
        result === nothing && return nothing
        f,free = result
        P = parent(f)
        b = _affine_b_polynomials(affine,f,free,im)
        pivot = findfirst(v -> degree(v) == 1, b)
        pivot === nothing && return nothing
        root = (invariants.b[pivot]-image(coeff(b[pivot],0)))/image(coeff(b[pivot],1))
        evaluate(p) = sum((image(coeff(p,j))*root^j for j in 0:degree(p)); init=Q(0))
        iszero(imag(root)) && iszero(evaluate(f)) || return nothing
        conjugates = [P([bar(coeff(v,j)) for j in 0:degree(v)]) for v in b]
        values = vcat(vec(invariants.pairing), invariants.a, invariants.b,
            vec(conj.(invariants.pairing)), conj.(invariants.b),
            Exact[invariants.delta, sqrt(Q(14)), invariants.c])
        polynomials = vcat(P.(vec(pairing)), P.(a), b,
            P.(vec(bar.(pairing))), conjugates, P.([delta,sqrt_order,c]))
        length(values) == length(polynomials) || reject("source coordinate accounting changed")
        coordinates = Dict{Exact,Any}()
        matched = Cuntz._run_counted_progress_stage(progress,
                "CYCLIC_Z14_SUPPLIED_COORDINATE_MATCH", length(values)) do advance
            equal = true
            for (ordinal, (value, polynomial)) in enumerate(zip(values,polynomials))
                equal &= evaluate(polynomial) == value
                coordinates[value] = polynomial
                advance(("SOURCE_COORDINATE",ordinal))
            end
            equal
        end
        matched || return nothing
        (field=K, base_root=image(gen(K)), polynomial=f, root=root, coordinates=coordinates)
    end
end

"""Complete one enumerated Z14 source branch, without a category/census verdict.

Both b(7) signs and the full real Fourier/conjugation system are checked.
Multiplying all thirteen norms by 1 and each free coordinate derives certified
linear consequences. A univariate gcd, replayed with its Bezout identity,
then preserves the entire norm solution set, without variable division or
omitted zero strata. Every source equation is checked modulo the quadratic;
its real roots are materialized with their actual conjugates. An unexpected
algebraic shape raises an unresolved error, never an empty solution claim.
"""
function complete_z14_branch(branch::CyclicNearGroupBranch; progress=nothing)
    Cuntz = CyclicNearGroupCuntzCategory
    Cuntz._run_counted_progress_stage(progress,"CYCLIC_Z14_BRANCH_COMPLETION",2) do advance
        advance(("EXACT_BASE_EMBEDDING",); observe_only=true)
        K,im,delta,sqrt_order,pairing,a,c,half,bar,raw_image = _z14_exact_base(branch)
        images = Dict{typeof(c),Exact}()
        image(v) = get!(() -> raw_image(v),images,v)
        solutions = Vector{Exact}[]
        for sign in 0:1
            advance(("LINEAR_NORMS",sign,60,28); observe_only=true)
            linear = _cyclic_linear_norms(14,K,im,delta,sqrt_order,pairing,a,c,bar;
                self_inverse=(-1)^sign*half)
            if linear === nothing
                advance(("EXCLUDED_LINEAR",sign)); continue
            end
            affine,norms = linear
            advance(("NORM_ELIMINATION",sign,ncols(affine)-1); observe_only=true)
            result = _z14_norm_parameterization(norms,ncols(affine)-1)
            if result === nothing
                advance(("EXCLUDED_NORMS",sign)); continue
            end
            f,free_coordinates = result
            P = parent(f)
            b = _affine_b_polynomials(affine,f,free_coordinates,im)
            conjugates = [P([bar(coeff(v,j)) for j in 0:degree(v)]) for v in b]
            checked = Ref(0)
            Cuntz.visit_cyclic_near_group_b_residuals(
                14,delta,pairing,a,b,c,sqrt_order,bar.(pairing),conjugates;progress=progress) do row
                iszero(rem(row.residual,f)) || reject("norm roots leave a source equation unresolved: $(row.equation)")
                checked[] += 1
            end
            checked[]==b_equation_denominator(14) || reject("complete source denominator changed")
            advance(("REAL_ROOT_MATERIALIZATION",sign,checked[]); observe_only=true)
            A,C = image(coeff(f,1)),image(coeff(f,0))
            iszero(imag(A)) && iszero(imag(C)) || reject("source quadratic is not real")
            discriminant = A^2-4*C
            if real(discriminant)<0
                advance(("EXCLUDED_REAL_ROOTS",sign)); continue
            end
            roots = iszero(discriminant) ? [-A/2] : [(-A-sqrt(discriminant))/2,(-A+sqrt(discriminant))/2]
            evaluate_image(poly,root) = sum((image(coeff(poly,j))*root^j for j in 0:degree(poly));init=Q(0))
            advance(("ROOT_EQUATION_REPLAY",sign,length(roots)); observe_only=true)
            all(iszero(evaluate_image(f,root)) for root in roots) || reject("exact source roots failed")
            found = [Exact[] for _ in roots]
            advance(("EXACT_SOURCE_COORDINATES",sign,length(roots),14); observe_only=true)
            for (k,root) in enumerate(roots), j in 1:14
                advance(("SOURCE_COORDINATE",sign,k,j,14); observe_only=true,periodic_only=true)
                value = evaluate_image(b[j],root)
                evaluate_image(conjugates[j],root)==conj(value) ||
                    reject("source conjugate reconstruction failed at root $k coordinate $j")
                push!(found[k],value)
            end
            length(found)==1 || found[1]!=found[2] || reject("source roots lost distinctness")
            append!(solutions,found)
            advance(("EXACT_SOURCE_SOLUTIONS",sign,length(found)))
        end
        solutions
    end
end

"""Accept a zero-residual `b` vector as complete exact compiler input.

This function grants no category verdict. The caller must still compile the
complete N/F presentation and pass the independent matrix verifier.
"""
function complete_invariants(
        branch::CyclicNearGroupBranch, b;
        source_branch=branch_key(branch), progress=nothing)
    source_branch isa AbstractString && !isempty(source_branch) ||
        reject("source branch must be a nonempty string")
    invariants = (
        order = branch.order,
        multiplicity = branch.multiplicity,
        delta = branch.delta,
        pairing = copy(branch.pairing),
        a = copy(branch.a),
        b = b,
        c = branch.c,
        source_branch = String(source_branch),
    )
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
        invariants; progress=progress)
    invariants
end

end
