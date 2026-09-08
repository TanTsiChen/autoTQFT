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

using ..CyclicNearGroupCuntzCategory

export CyclicNearGroupBranch,
       branch_key,
       b_equation_denominator,
       cyclic_automorphism_multipliers,
       cyclic_automorphism_indices,
       branch_automorphism_multiplier,
       cyclic_branch_automorphism_orbits,
       enumerate_cyclic_near_group_branches,
       screen_z14_branch,
       complete_z14_branch,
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

function _z14_linear_norms(K, imaginary_unit, delta, sqrt_order, pairing, a, c, half, bar)
    parts(value) = ((value + bar(value)) / 2,
        (value - bar(value)) / (2 * imaginary_unit))
    rows = Vector{typeof(c)}[]
    cr, ci = parts(c)
    for x in 0:13
        re, im = fill(zero(K), 29), fill(zero(K), 29)
        for y in 0:13
            dr, di = parts(bar(pairing[x+1, y+1]))
            re[y+1], re[y+15] = dr, -di
            im[y+1], im[y+15] = di, dr
        end
        re[x+1] -= sqrt_order * cr; re[x+15] -= sqrt_order * ci
        im[x+1] -= sqrt_order * ci; im[x+15] += sqrt_order * cr
        append!(rows, [re, im])
        re, im = fill(zero(K), 29), fill(zero(K), 29)
        ar, ai = parts(a[x+1]); negative = mod(-x, 14)
        re[negative+1] += ar; re[negative+15] -= ai; re[x+1] -= 1
        im[negative+1] += ai; im[negative+15] += ar; im[x+15] += 1
        append!(rows, [re, im])
    end
    a[8]*half == bar(half) && half*bar(half) == inv(K(14)) ||
        reject("self-inverse coordinate does not cover a valid norm sign")
    b7r, b7i = parts(half)
    for (column, value) in ((1, -inv(delta)), (15, zero(K)), (8, b7r), (22, b7i))
        row = fill(zero(K), 29)
        row[column], row[end] = one(K), value
        push!(rows, row)
    end
    M = matrix(K, rows)
    all(value -> bar(value) == value, M) || reject("linear system is not real")
    r, reduced = rref(M)
    pivots = [findfirst(!iszero, [reduced[i,j] for j in 1:29]) for i in 1:r]
    29 in pivots && return nothing
    free = setdiff(1:28, pivots)
    d = length(free)
    affine = zero_matrix(K, 28, d+1)
    for (j, coordinate) in enumerate(free)
        affine[coordinate, j+1] = one(K)
    end
    for (j, coordinate) in enumerate(pivots)
        affine[coordinate, 1] = reduced[j, 29]
        for (k, variable) in enumerate(free)
            affine[coordinate, k+1] = -reduced[j, variable]
        end
    end
    M[:, 1:28] * affine == hcat(M[:, 29:29], zero_matrix(K, 60, d)) ||
        reject("complete affine reconstruction failed")
    all(bar(value) == value for value in affine) ||
        reject("affine coordinates are not real")
    # Pivot equations and the unchanged free coordinates prove both directions.
    pairs = [(i,j) for i in 1:d for j in i:d]
    norms = zero_matrix(K, 13, length(pairs)+d+1)
    for x in 2:14
        for row in (x, x+14)
            for (k,(i,j)) in enumerate(pairs)
                norms[x-1,k] += (i==j ? 1 : 2)*affine[row,i+1]*affine[row,j+1]
            end
            for j in 1:d
                norms[x-1,length(pairs)+j] += 2*affine[row,1]*affine[row,j+1]
            end
            norms[x-1,end] += affine[row,1]^2
        end
        norms[x-1,end] -= inv(K(14))
    end
    affine, norms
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
            solution = _z14_linear_norms(K,im,delta,sqrt_order,pairing,a,c,(-1)^sign*half,bar)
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

function _z14_norm_parameterization(norms,d)
    _constant_one_in_rows(norms) && return nothing
    d in (2,3) || reject("Z14 norm dimension is unresolved")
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
    _constant_one_in_rows(M) && return nothing
    r,reduced = rref(M)
    rows = [i for i in 1:r if all(iszero(reduced[i,j])
        for (j,e) in enumerate(exponents) if sum(e)>1)]
    length(rows)==d-1 || reject("norm linear consequences do not leave one coordinate")
    order = collect(d:-1:1) # Preserve the fixed branch's first free coordinate/root ordering.
    _,linear = rref(reduced[rows,vcat([column[unit[j]] for j in order],column[zeroexp])])
    solved,certificate = can_solve_with_solution(transpose(M),transpose(reduced[rows,:]);side=:right)
    solved && transpose(M)*certificate==transpose(reduced[rows,:]) ||
        reject("derived linear consequences left the original norm ideal")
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
            linear = _z14_linear_norms(K,im,delta,sqrt_order,pairing,a,c,(-1)^sign*half,bar)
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
            coordinates = [rem(affine[j,1]+sum((affine[j,k+1]*free_coordinates[k]
                for k in eachindex(free_coordinates));init=zero(P)),f) for j in 1:28]
            b = [coordinates[x]+im*coordinates[x+14] for x in 1:14]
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
