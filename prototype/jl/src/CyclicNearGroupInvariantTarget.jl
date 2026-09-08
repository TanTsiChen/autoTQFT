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
       complete_fixed_z14_branch,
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

function _fixed_z14_linear_parameterization(K, z, delta, sqrt_order, a, c, sign)
    sign in (0, 1) || reject("fixed branch requires both binary sign strata")
    bar(value) = sum((coeff(value,j)*z^mod(-j,56)
        for j in 0:degree(K)-1); init=zero(K))
    pairing = [z^mod(4*x*y,56) for x in 0:13, y in 0:13]
    affine, norms = _z14_linear_norms(K,z^14,delta,sqrt_order,pairing,a,c,
        (-1)^sign*z^49/sqrt_order,bar)
    size(affine) == (28,3) && affine[27:28,:] == matrix(K,[0 1 0; 0 0 1]) ||
        reject("fixed branch linear rank or free coordinates changed")
    affine, norms
end

"""Screen both sign strata using exact necessary equations; survival is unresolved.

The Fourier transform of autocorrelation gives n*|b(x)|²=1 for x != 0,
because |c|=1 and the pairing is nondegenerate. At x=7, conjugation then
forces b(7)=±sqrt(conj(a(7)))/sqrt(14), with neither sign omitted. Solve the
complete real Fourier/conjugation/b(0) system and form all thirteen norm equations.
A checked constant-one row-space certificate excludes only that sign stratum.
The residual quadratic system is not solved. No nonlinear source solution,
complete F, category verdict or census follows.
"""
function screen_z14_branch(branch::CyclicNearGroupBranch; progress=nothing)
    (branch.order,branch.multiplicity) == (14,14) || reject("screen requires Z14+14")
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_base(14,14,
        branch.delta,branch.pairing,branch.a,branch.c)
    K,z = cyclotomic_field(168)
    zq = root_of_unity(Q,168)
    P,_ = polynomial_ring(Nemo.QQ,"s")
    degree(K)==48 && minpoly(P,zq)==change_base_ring(Nemo.QQ,minpoly(z);parent=P) ||
        reject("screen field embedding is not injective")
    bar(v) = sum((coeff(v,j)*z^mod(-j,168) for j in 0:degree(K)-1); init=zero(K))
    image(v) = sum((Q(coeff(v,j))*zq^j for j in 0:degree(K)-1); init=Q(0))
    phase_values = [zq^j for j in 0:167]
    phase(v) = begin
        index = findfirst(==(v),phase_values)
        index === nothing && reject("base phase is outside the screen field")
        z^(index-1)
    end
    sqrt7 = sum((z^(24*j*j) for j in 0:6); init=zero(K))/z^42
    sqrt_order,delta = (z^21+z^147)*sqrt7,7+3*sqrt7
    image(sqrt_order)==sqrt(Q(14)) && image(delta)==branch.delta ||
        reject("screen real embedding changed")
    pairing,a,c = phase.(branch.pairing),phase.(branch.a),phase(branch.c)
    image.(bar.(pairing))==conj.(branch.pairing) &&
        image.(bar.(a))==conj.(branch.a) && image(bar(c))==conj(branch.c) ||
        reject("screen coefficient conjugation changed")
    half = phase(sqrt(conj(branch.a[8])))/sqrt_order
    CyclicNearGroupCuntzCategory._run_counted_progress_stage(
            progress,"CYCLIC_Z14_NECESSARY_SCREEN",2) do advance
        map(0:1) do sign
            advance(("LINEAR_NORMS",sign); observe_only=true)
            solution = _z14_linear_norms(K,z^42,delta,sqrt_order,pairing,a,c,(-1)^sign*half,bar)
            if solution === nothing
                result = (sign=sign, outcome=:EXCLUDED_LINEAR, free_real_coordinates=0, norm_rank=0)
            else
                affine,norms = solution
                constant = zero_matrix(K,ncols(norms),1); constant[end,1] = 1
                excluded,weights = can_solve_with_solution(transpose(norms),constant;side=:right)
                excluded && transpose(norms)*weights != constant && reject("norm contradiction replay failed")
                result = (sign=sign, outcome=excluded ? :EXCLUDED_NORM_ROW_SPACE : :UNRESOLVED,
                    free_real_coordinates=ncols(affine)-1, norm_rank=rank(norms))
            end
            advance(("SIGN_RETURNED",sign,String(result.outcome)))
            result
        end
    end
end

function _fixed_z14_norm_quadratic(norms)
    K = base_ring(norms)
    rank_norms, reduced = rref(norms)
    rank_norms == 3 && reduced[1:3, 1:3] == identity_matrix(K, 3) &&
        iszero(reduced[1, 5]) || reject("fixed branch norm row space changed")
    q = reduced[1:3, :]
    rank(vcat(norms, q)) == 3 || reject("norm reduction left the original row space")
    P, t = polynomial_ring(K, "u")
    A, C = q[1, 4], q[1, 6]
    B, D, E = q[2, 4], q[2, 5], q[2, 6]
    f = t^2 + A*t + C
    remainder = evaluate(f, -D)
    iszero(remainder) && reject("fixed branch denominator-zero stratum is unresolved")
    inverse = -(t + A - D) / remainder
    rem((t + D)*inverse, f) == one(P) || reject("norm denominator inverse failed")
    v = rem(-(B*t + E)*inverse, f)
    monomials = (t^2, t*v, v^2, t, v, one(P))
    all(iszero(rem(sum((norms[j, k]*monomials[k] for k in 1:6);
        init=zero(P)), f)) for j in 1:nrows(norms)) ||
        reject("quadratic reconstruction lost an original norm equation")
    # f and the mixed equation lie in the full norm row space; the checked
    # inverse and reverse substitution preserve every solution, including
    # explicit exclusion of the denominator-zero stratum.
    f, v
end

"""Complete the two exact b solutions of the fixed p1-q27-c1 Z14 branch.

Fourier and autocorrelation imply |b(x)|²=1/14 for x != 0. Conjugation at
x=7 then gives exactly the two signs below. Exact linear elimination and all
thirteen necessary norms exclude sign zero and reduce sign one to a quadratic.
Every original source equation is replayed modulo that quadratic, using the
common residual owner and actual coefficient conjugation. The two roots are
real in the checked cyclotomic embedding. No numerical seed, known b vector,
external database or partial state enters this method.

This is one source-branch completion, not all Z14 branches, complete F/R,
category verification or a new-category claim. Persisted outputs still cross
the strict exact-invariant loader before complete F construction.
"""
function complete_fixed_z14_branch(branch::CyclicNearGroupBranch; progress=nothing)
    (branch.order, branch.multiplicity, branch.pairing_parameter,
        branch.quadratic_exponent, branch.cubic_root_index) == (14, 14, 1, 27, 1) ||
        reject("exact quadratic completion supports only the fixed Z14 branch")
    Cuntz = CyclicNearGroupCuntzCategory
    Cuntz._run_counted_progress_stage(progress, "CYCLIC_FIXED_BRANCH_COMPLETION", 4) do advance
        K, z = cyclotomic_field(56)
        zq = root_of_unity(Q, 56)
        Qs, _ = polynomial_ring(Nemo.QQ, "s")
        _, s = polynomial_ring(Nemo.ZZ, "s")
        minpoly(Qs, zq) == change_base_ring(Nemo.QQ, cyclotomic(56, s); parent=Qs) &&
            degree(K) == 24 ||
            reject("cyclotomic embedding is not injective")
        images = Dict{typeof(z),Exact}()
        image(value) = get!(images, value) do
            sum((Q(coeff(value, j))*zq^j for j in 0:(degree(K)-1)); init=Q(0))
        end
        bar(value) = sum((coeff(value, j)*z^mod(-j, 56)
            for j in 0:(degree(K)-1)); init=zero(K))
        sqrt7 = sum((z^mod(8*j*j, 56) for j in 0:6); init=zero(K)) / z^14
        sqrt_order = (z^7 + z^49)*sqrt7
        delta, c = 7 + 3*sqrt7, z^21
        a = [z^mod(2*(27*x-x*(x-1)), 56) for x in 0:13]
        pairing = [z^mod(4*x*y, 56) for x in 0:13, y in 0:13]
        image(delta) == branch.delta && image(sqrt_order) == sqrt(Q(14)) &&
            image(c) == branch.c && image.(a) == branch.a &&
            image.(pairing) == branch.pairing || reject("fixed branch exact base changed")
        Cuntz.validate_cyclic_near_group_base(14, 14, branch.delta,
            branch.pairing, branch.a, branch.c)
        advance(("EXACT_BASE_EMBEDDING", 56))

        advance(("SIGN_ZERO_LINEAR_SYSTEM", 60, 28); observe_only=true)
        _, negative_norms = _fixed_z14_linear_parameterization(K, z, delta, sqrt_order, a, c, 0)
        constant_one = matrix(K, 6, 1, [0, 0, 0, 0, 0, 1])
        solved, weights = can_solve_with_solution(transpose(negative_norms), constant_one; side=:right)
        solved && transpose(negative_norms)*weights == constant_one ||
            reject("fixed sign-zero contradiction could not be replayed")
        advance(("SIGN_ZERO_CONSTANT_ONE", 13))

        advance(("SIGN_ONE_LINEAR_SYSTEM", 60, 28); observe_only=true)
        affine, norms = _fixed_z14_linear_parameterization(K, z, delta, sqrt_order, a, c, 1)
        f, v = _fixed_z14_norm_quadratic(norms)
        P, t = parent(f), gen(parent(f))
        coordinates = [rem(affine[j, 1] + affine[j, 2]*t + affine[j, 3]*v, f) for j in 1:28]
        b = [coordinates[x] + z^14*coordinates[x+14] for x in 1:14]
        conjugate_b = [P([bar(coeff(value, j)) for j in 0:degree(value)]) for value in b]
        residual_count = Ref(0)
        Cuntz.visit_cyclic_near_group_b_residuals(
            14, delta, pairing, a, b, c, sqrt_order, bar.(pairing), conjugate_b;
            progress=progress) do row
            iszero(rem(row.residual, f)) || reject("fixed quadratic source equation failed: $(row.equation)")
            residual_count[] += 1
        end
        residual_count[] == b_equation_denominator(14) || reject("fixed source denominator changed")
        advance(("SIGN_ONE_ALL_SOURCE_POLYNOMIALS", residual_count[]))

        advance(("EXACT_REAL_ROOT_MATERIALIZATION", 2); observe_only=true)
        A, C = image(coeff(f, 1)), image(coeff(f, 0))
        discriminant = A^2 - 4*C
        iszero(imag(A)) && iszero(imag(C)) && real(discriminant) > 0 ||
            reject("fixed quadratic does not have two distinct real roots")
        roots = [(-A - sqrt(discriminant))/2, (-A + sqrt(discriminant))/2]
        evaluate_image(poly, root) = sum((image(coeff(poly, j))*root^j
            for j in 0:degree(poly)); init=Q(0))
        all(iszero(evaluate_image(f, root)) for root in roots) || reject("exact quadratic roots failed")
        solutions = [[evaluate_image(value, root) for value in b] for root in roots]
        all(evaluate_image(conjugate_b[j], roots[k]) == conj(solutions[k][j])
            for k in 1:2, j in 1:14) || reject("exact solution conjugate replay failed")
        solutions[1] != solutions[2] || reject("fixed quadratic roots lost distinct b solutions")
        advance(("EXACT_SOURCE_SOLUTIONS", length(solutions)))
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
