"""Exact normal-gauge N/F construction for finite abelian G+|G| systems.

Complete source equations are checked before the eight tensor-word formulas
emit every associator coordinate, including zeros. These formulas are the
Cuntz fusion-path basis change of Evans--Gannon, Corollary 5, at the positive
dimension root. The result is an untrusted proposal. Acceptance requires the
ordinary matrix verifier or the qualified source-theorem entrypoint, which
also binds the actual complete supplied N/F. No classification follows.

Historical cyclic entrypoints use the cyclic group law. Explicit group_orders
gives cyclic factors with the first coordinate varying fastest. The same
formulas apply to that group law and only to the n'=n invariant profile.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupCuntzCategory

using Nemo

export validate_cyclic_near_group_base,
       visit_cyclic_near_group_b_residuals,
       visit_normal_gauge_F,
       normal_gauge_category,
       cyclic_near_group_b_equation_residuals,
       validate_cyclic_near_group_invariants,
       construct_cyclic_near_group_category,
       z3_plus_3_invariants,
       construct_z3_plus_3_category

const Q = Nemo.QQBarField()
const Exact = Nemo.QQBarFieldElem

reject(message) = error("cyclic near-group Cuntz construction: " * message)

function _emit_progress(
        progress, phase, state, completed, total, started_ns;
        coordinate=nothing, orientation=nothing, observed_ns=nothing,
        observation_paced::Bool=false)
    progress === nothing && return nothing
    try
        now_ns = observed_ns === nothing ? time_ns() : observed_ns
        progress((
            phase = String(phase),
            state = String(state),
            completed = completed,
            total = total,
            coordinate = coordinate,
            orientation = orientation,
            elapsed_nanoseconds = Int(now_ns - started_ns),
            observation_paced = observation_paced,
            scientific_authority = false,
            execution_authority = false,
            category_authority = false,
            resume_authority = false,
            standalone_authority = false,
        ))
    catch
        nothing
    end
    nothing
end

"""Run a phase with bounded, work-unit-based internal observations.

The builder receives an `advance(coordinate)` callback and must call it once
for each declared work unit.  It may additionally call
`advance(coordinate; observe_only=true)` immediately before a known coarse
work unit; that emits the active coordinate without increasing the completed
denominator or delaying later counted reports.  Intermediate counted
observations are capped by a task-relative stride and an exponentially
backed-off wall interval, so short controls do not flood logs while long phases
expose both exact progress and the current coordinate without reporting every
minute indefinitely.
An inner loop may additionally set `periodic_only=true`; its coordinate is
then emitted only when that same wall interval is due and remains non-counting.
Callback behavior is verdict-inert; the work-unit count assertion is not.
"""
function _run_counted_progress_stage(
        builder, progress, phase, total;
        target_reports=24,
        minimum_interval_ns=60_000_000_000,
        maximum_interval_ns=900_000_000_000,
        clock_ns=time_ns)
    total isa Int && !(total isa Bool) && total >= 0 ||
        reject("progress work denominator must be a nonnegative Int")
    target_reports isa Int && !(target_reports isa Bool) &&
        target_reports >= 1 ||
        reject("progress target report count must be a positive Int")
    minimum_interval_ns isa Int && !(minimum_interval_ns isa Bool) &&
        minimum_interval_ns >= 0 ||
        reject("progress minimum interval must be a nonnegative Int")
    maximum_interval_ns isa Int && !(maximum_interval_ns isa Bool) &&
        maximum_interval_ns >= minimum_interval_ns ||
        reject("progress maximum interval must cover the minimum interval")
    clock_ns isa Function || reject("progress clock must be callable")
    started_ns = clock_ns()
    started_ns isa UInt64 || reject("progress clock must return UInt64")
    completed = Ref(0)
    active_coordinate = Ref{Any}(nothing)
    stride = max(1, cld(max(total, 1), target_reports))
    next_report = Ref(stride)
    last_report_ns = Ref(started_ns)
    current_interval_ns = Ref(minimum_interval_ns)
    _emit_progress(
        progress, phase, "STARTED", 0, total, started_ns;
        observed_ns=started_ns)
    record_observation = function(now, coordinate)
        _emit_progress(
            progress, phase, "OBSERVED", completed[], total,
            started_ns; coordinate=coordinate, observed_ns=now,
            observation_paced=true)
        last_report_ns[] = now
        next_report[] = min(total, completed[] + stride)
        if current_interval_ns[] > 0
            current_interval_ns[] = min(
                maximum_interval_ns,
                current_interval_ns[] <= div(maximum_interval_ns, 2) ?
                    2 * current_interval_ns[] : maximum_interval_ns)
        end
        nothing
    end
    advance = function(
            coordinate;
            observe_only::Bool=false,
            periodic_only::Bool=false)
        periodic_only && !observe_only &&
            reject("periodic progress observation must be non-counting")
        active_coordinate[] = coordinate
        if observe_only
            progress === nothing && return nothing
            now = clock_ns()
            now isa UInt64 || reject("progress clock must return UInt64")
            now >= last_report_ns[] || reject("progress clock moved backwards")
            if periodic_only
                now - last_report_ns[] >= current_interval_ns[] ||
                    return nothing
                record_observation(now, coordinate)
                return nothing
            end
            _emit_progress(
                progress, phase, "PROGRESS", completed[], total,
                started_ns; coordinate=coordinate, observed_ns=now)
            return nothing
        end
        completed[] < total ||
            reject("progress work denominator was exceeded")
        completed[] += 1
        progress === nothing && return nothing
        now = clock_ns()
        now isa UInt64 || reject("progress clock must return UInt64")
        now >= last_report_ns[] || reject("progress clock moved backwards")
        interval_due =
            now - last_report_ns[] >= current_interval_ns[]
        stride_due = completed[] >= next_report[]
        wall_fallback_due = minimum_interval_ns > 0 && interval_due
        if completed[] < total && interval_due &&
                (stride_due || wall_fallback_due)
            record_observation(now, coordinate)
        end
        nothing
    end
    try
        result = builder(advance)
        completed[] == total ||
            reject("progress work denominator was not completed")
        returned_ns = clock_ns()
        returned_ns isa UInt64 ||
            reject("progress clock must return UInt64")
        returned_ns >= last_report_ns[] ||
            reject("progress clock moved backwards")
        _emit_progress(
            progress, phase, "RETURNED", total, total, started_ns;
            observed_ns=returned_ns)
        result
    catch error
        failed_ns = clock_ns()
        failed_ns isa UInt64 ||
            reject("progress clock must return UInt64")
        failed_ns >= started_ns || reject("progress clock moved backwards")
        _emit_progress(
            progress, phase, "FAILED", completed[], total, started_ns;
            coordinate=active_coordinate[],
            observed_ns=failed_ns)
        rethrow(error)
    end
end

function _run_progress_stage(builder, progress, phase, total)
    started_ns = time_ns()
    _emit_progress(progress, phase, "STARTED", 0, total, started_ns)
    try
        result = builder()
        _emit_progress(
            progress, phase, "RETURNED", total, total, started_ns)
        result
    catch error
        _emit_progress(progress, phase, "FAILED", 0, total, started_ns)
        rethrow(error)
    end
end

function _sum_exact(values, initial=Q(0))
    result = initial
    for value in values
        result += value
    end
    result
end

function _require_invariant_fields(invariants)
    required = (:order, :multiplicity, :delta, :pairing, :a, :b, :c)
    for field in required
        hasproperty(invariants, field) ||
            reject("invariant payload is missing $(String(field))")
    end
    nothing
end

function _require_exact(value, label)
    value isa Exact || reject("$label is not an exact QQBar value")
    value
end

"""Finite product coordinates, not an untrusted caller-supplied group table.

The mixed-radix index is a bijection from the Cartesian product of the cyclic
factors. Componentwise addition supplies the group laws; the radix strides
are a generating set because every coordinate is an integer multiple of its
own stride. No cyclic single-generator assumption is made for a product.
"""
struct _FiniteAbelianGroup
    addition::Matrix{Int}
    inverses::Vector{Int}
    generators::Vector{Int}
end

function _group(n, orders)
    orders === nothing && return n
    orders isa Union{Tuple,AbstractVector} &&
        all(q -> q isa Int && !(q isa Bool) && q >= 2, orders) ||
        reject("group orders must be cyclic factors at least two")
    prod(BigInt(q) for q in orders; init=BigInt(1)) == n ||
        reject("group factors do not have the declared order")
    strides = Int[]
    stride = 1
    for q in orders
        push!(strides, stride)
        stride *= q
    end
    coordinates = [[div(x, s) % q for (s, q) in zip(strides, orders)]
                   for x in 0:(n - 1)]
    addition = [sum(s * mod(a + b, q)
        for (s, q, a, b) in zip(strides, orders, coordinates[x + 1], coordinates[y + 1]);
        init=0) for x in 0:(n - 1), y in 0:(n - 1)]
    inverses = [sum(s * mod(-a, q)
        for (s, q, a) in zip(strides, orders, coordinates[x + 1]); init=0)
        for x in 0:(n - 1)]
    _FiniteAbelianGroup(addition, inverses, strides)
end

_group_orders(invariants) = hasproperty(invariants, :group_orders) ?
    invariants.group_orders : nothing
_group(invariants) = _group(invariants.order, _group_orders(invariants))
_group_add(n::Int, x, y) = mod(x + y, n)
_group_add(group::_FiniteAbelianGroup, x, y) = group.addition[x + 1, y + 1]
_group_neg(n::Int, x) = mod(-x, n)
_group_neg(group::_FiniteAbelianGroup, x) = group.inverses[x + 1]
_group_sub(group, x, y) = _group_add(group, x, _group_neg(group, y))
_group_generators(n::Int) = n == 1 ? Int[] : [1]
_group_generators(group::_FiniteAbelianGroup) = group.generators

"""Check the exact pairing, dimension, quadratic, and Gauss-sum equations.

This is the source-blind branch boundary before the still-unknown `b` vector.
It proves no solution of the remaining equations and no category statement.
"""
function validate_cyclic_near_group_base(
        n, multiplicity, delta, pairing, a, c; group_orders=nothing)
    n isa Int && !(n isa Bool) && n >= 1 ||
        reject("cyclic group order must be a positive Int")
    multiplicity == n ||
        reject("only the exact n'=n near-group profile is supported")
    group = _group(n, group_orders)
    size(pairing) == (n, n) || reject("pairing shape changed")
    length(a) == n || reject("quadratic invariant vector shape changed")
    _require_exact(delta, "delta")
    _require_exact(c, "c")
    for (label, values) in (("pairing", pairing), ("a", a))
        for value in values
            _require_exact(value, "$label entry")
        end
    end
    delta^2 == Q(n) * delta + Q(n) ||
        reject("near-group dimension equation failed")
    c * conj(c) == Q(1) || reject("c is not unit modulus")

    for x in 0:(n - 1), y in 0:(n - 1), z in 0:(n - 1)
        pairing[x + 1, y + 1] == pairing[y + 1, x + 1] ||
            reject("pairing is not symmetric")
        pairing[x + 1, y + 1] * conj(pairing[x + 1, y + 1]) == Q(1) ||
            reject("pairing is not unit modulus")
        pairing[x + 1, _group_add(group, y, z) + 1] ==
            pairing[x + 1, y + 1] * pairing[x + 1, z + 1] ||
            reject("pairing character law failed")
    end
    length(unique([Tuple(pairing[row, :]) for row in 1:n])) == n ||
        reject("pairing is degenerate")

    a[1] == Q(1) || reject("equation 3.2 unit failed")
    for x in 0:(n - 1), y in 0:(n - 1)
        a[x + 1] == a[_group_neg(group, x) + 1] ||
            reject("equation 3.2 inversion failed")
        a[_group_add(group, x, y) + 1] * pairing[x + 1, y + 1] ==
            a[x + 1] * a[y + 1] ||
            reject("equation 3.2 product failed")
    end
    _sum_exact(a) == sqrt(Q(n)) * c^(-3) ||
        reject("equation 3.2 Gauss sum failed")
    nothing
end

function _visit_cyclic_near_group_b_equations(
        visit, n, multiplicity, delta, pairing, a, b, c;
        progress=nothing, group_orders=nothing)
    validate_cyclic_near_group_base(
        n, multiplicity, delta, pairing, a, c; group_orders=group_orders)
    length(b) == n || reject("b invariant vector shape changed")
    for value in b
        _require_exact(value, "b entry")
    end
    visit_cyclic_near_group_b_residuals(
        visit, n, delta, pairing, a, b, c, sqrt(Q(n)),
        conj.(pairing), conj.(b); progress=progress, group_orders=group_orders)
end

"""Visit the complete common equations in one exact commutative coefficient algebra.

This is an algebra-only stream, not a validator. Callers must establish the
base premises and, when transporting coefficients, an injective embedding
and exact images of every input and its actual conjugate. In particular the
conjugation equation under test must not supply its own conjugate inputs.
"""
function visit_cyclic_near_group_b_residuals(
        visit, n, delta, pairing, a, b, c, sqrt_order,
        conjugate_pairing, conjugate_b; progress=nothing, group_orders=nothing)
    group = _group(n, group_orders)
    total = 1 + 3 * n + n^2
    phase = "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS"
    _run_counted_progress_stage(progress, phase, total) do advance
        advance(("SOURCE_CONSTANTS",); observe_only=true)
        zero_value, one_value = zero(delta), one(delta)
        # Use the checked quadratic identities instead of a large absolute-
        # field xgcd. Arbitrary diagnostic inputs keep the general formula.
        inverse_delta = !iszero(n) && delta * (delta - n) == n ?
            (delta - n) / n : inv(delta)
        cubic_constant = !iszero(n) && sqrt_order^2 == n ?
            c * inverse_delta * sqrt_order / n : c * inverse_delta / sqrt_order
        local products, cubics
        record = function(row)
            coordinate = (row.equation, row.x, row.y)
            advance(coordinate)
            visit(row)
        end
        record((
            equation = "B_ZERO", x = 0, y = -1,
            residual = b[1] + inverse_delta))
        for x in 0:(n - 1)
            # Exact QQBar arithmetic can spend a long time inside one native
            # operation.  Announce the bounded x-block before entering it so
            # that a blocked residual is not mistaken for an unknown phase.
            advance((
                "X_EQUATION_BLOCK", x, "equation_count", n + 3);
                observe_only=true)
            record((
                equation = "FOURIER", x = x, y = -1,
                residual = _sum_exact((
                    conjugate_pairing[x + 1, y + 1] * b[y + 1]
                    for y in 0:(n - 1)), zero_value) -
                    sqrt_order * c * conjugate_b[x + 1]))
            record((
                equation = "CONJUGATION", x = x, y = -1,
                residual = a[x + 1] * b[_group_neg(group, x) + 1] -
                    conjugate_b[x + 1]))
            record((
                equation = "AUTOCORRELATION", x = x, y = -1,
                residual = _sum_exact((
                    b[_group_add(group, t, x) + 1] * conjugate_b[t + 1]
                    for t in 0:(n - 1)), zero_value) -
                    (x == 0 ? one_value : zero_value) + inverse_delta))
            if x == 0
                # Keep the first cheap rejection points before cubic setup.
                # Share products/sums, not full residuals: a diagnostic
                # pairing need not be symmetric or a valid character.
                products, cubics = Matrix{Any}(undef, n, n), Matrix{Any}(undef, n, n)
                _run_counted_progress_stage(progress, "NEAR_GROUP_B_PAIR_PRODUCTS", div(n * (n + 1), 2)) do paired
                    for i in 1:n, j in i:n
                        paired(("PAIR_PRODUCT", i, j); observe_only=true, periodic_only=true)
                        products[i, j] = products[j, i] = b[i] * b[j]
                        paired((i, j))
                    end
                end
            end
            for y in 0:(n - 1)
                if x <= y
                    cubics[x + 1, y + 1] = cubics[y + 1, x + 1] = _sum_exact((
                        products[_group_add(group, t, x) + 1, _group_add(group, t, y) + 1] *
                        conjugate_b[t + 1] for t in 0:(n - 1)), zero_value)
                end
                record((
                    equation = "CUBIC", x = x, y = y,
                    residual = cubics[x + 1, y + 1] -
                        conjugate_pairing[x + 1, y + 1] * products[x + 1, y + 1] +
                        cubic_constant))
            end
        end
    end
    nothing
end

"""Return every exact residual in the remaining `b` equation system.

The stable denominator is `1 + 3n + n^2`: one fixed `b(0)` equation, `n`
Fourier equations, `n` conjugation equations, `n` autocorrelations, and `n^2`
cubic equations. Returning residuals rather than a verdict lets proposal and
solver methods share exactly the same target while the full validator remains
the only consumer that accepts a zero-residual solution.
"""
function cyclic_near_group_b_equation_residuals(
        n, multiplicity, delta, pairing, a, b, c; progress=nothing, group_orders=nothing)
    residuals = NamedTuple{
        (:equation, :x, :y, :residual),
        Tuple{String,Int,Int,Exact}}[]
    _visit_cyclic_near_group_b_equations(
        row -> push!(residuals, row),
        n, multiplicity, delta, pairing, a, b, c;
        progress=progress, group_orders=group_orders)
    residuals
end

cyclic_near_group_b_equation_residuals(invariants; progress=nothing) =
    cyclic_near_group_b_equation_residuals(
        invariants.order, invariants.multiplicity, invariants.delta,
        invariants.pairing, invariants.a, invariants.b, invariants.c;
        progress=progress, group_orders=_group_orders(invariants))

"""Check the exact Evans--Gannon `n'=n` finite abelian source invariants.

This proves only that the supplied low-dimensional invariant tuple satisfies
the compiler's exact source equations. It does not bind the emitted F data.
Complete verification uses either the general matrix predicates or the
qualified source-theorem entrypoint with its full actual-N/F binding.
"""
function validate_cyclic_near_group_invariants(invariants; progress=nothing)
    _require_invariant_fields(invariants)
    n = invariants.order
    delta = invariants.delta
    pairing = invariants.pairing
    a = invariants.a
    b = invariants.b
    c = invariants.c
    equation_errors = Dict(
        "B_ZERO" => "equation 3.3 b(0) failed",
        "FOURIER" => "equation 3.3 Fourier relation failed",
        "CONJUGATION" => "equation 3.3 conjugation relation failed",
        "AUTOCORRELATION" => "equation 3.4 autocorrelation failed",
        "CUBIC" => "equation 3.4 cubic relation failed",
    )
    _visit_cyclic_near_group_b_equations(
            n, invariants.multiplicity, delta, pairing, a, b, c;
            progress=progress, group_orders=_group_orders(invariants)) do equation
        iszero(equation.residual) ||
            reject(equation_errors[equation.equation])
    end
    nothing
end

"""Return one of the two exact conjugate `Z3+3` invariant systems."""
function z3_plus_3_invariants(; conjugate_system::Bool=false)
    n = 3
    delta = (Q(3) + sqrt(Q(21))) / Q(2)
    omega = root_of_unity(Q, 3)
    c = root_of_unity(Q, 12)^(-1)
    pairing = [omega^(mod(x * y, n))
               for x in 0:(n - 1), y in 0:(n - 1)]
    a = [pairing[x + 1, x + 1] for x in 0:(n - 1)]
    b0 = -inv(delta)
    kappa = b0 * (sqrt(Q(n)) * c - Q(1))
    discriminant = kappa^2 - Q(4) * omega^2 / Q(3)
    roots = [(kappa + sqrt(discriminant)) / Q(2),
             (kappa - sqrt(discriminant)) / Q(2)]
    selected = only([root for root in roots if real(root) < 0])
    b = [b0, selected, conj(selected) / a[2]]
    primary = (
        order = n,
        multiplicity = n,
        delta = delta,
        pairing = pairing,
        a = a,
        b = b,
        c = c,
        source_branch = "Z3+3-c-minus-exact-negative-real-b1",
    )
    validate_cyclic_near_group_invariants(primary)
    conjugate_system || return primary
    conjugated = (
        order = n,
        multiplicity = n,
        delta = delta,
        pairing = conj.(pairing),
        a = conj.(a),
        b = conj.(b),
        c = conj(c),
        source_branch = "Z3+3-c-plus-exact-conjugate",
    )
    validate_cyclic_near_group_invariants(conjugated)
    conjugated
end

"""Compile complete fusion N/F, with explicit group factors or cyclic default."""
function construct_cyclic_near_group_category(
        invariants;
        ring=nothing,
        category=nothing,
        progress=nothing)
    _run_progress_stage(
        () -> validate_cyclic_near_group_invariants(
            invariants; progress=progress), progress,
        "CUNTZ_INVARIANT_REPLAY", 1)
    normal_gauge_category(
        invariants; ring=ring, category=category, progress=progress)
end

"""Visit every normal-gauge F coordinate as two exact multiplicative factors.

Use a checked source constructor when source validity is required. This formula
operation assumes those premises; it neither checks them nor proves a category.
The callback receives (key, indices, amplitude, phase),
including zeros. Construction multiplies the factors; complete-input proof
may instead check their exact image in its already validated source field.
This algebraic stream grants no category verdict and saves no partial table.
The binary inclusions are 1, U_g, S_g and T_x; left
paths are J_ab^e J_ec^d and right paths are a(J_bc^f) J_af^d. Each entry below
is the coefficient in left = F * right, not the inverse convention.

The eight group/rho word types reduce using character orthogonality and the
quadratic a relation. For rho,rho,g the reduction uses
rho(U_g)T_x = a(g) conj(chi(g,x)) T_(x+g) U_g and
rho(U_g)S_h = S_(h-g). This identity follows from the checked source Fourier
and autocorrelation equations and delta^2 = n*delta+n. The four rho^3
subblocks are read directly from rho(S_g) and rho(T_x).
"""
function visit_normal_gauge_F(visit, invariants;
        progress=nothing, phase="CUNTZ_F_COMPILER")
    n = invariants.order
    invariants.delta == (Q(n) + sqrt(Q(n^2 + 4n))) / 2 ||
        reject("normal-gauge construction requires the positive dimension root")
    D = invariants.delta
    pairing, bar_pairing = invariants.pairing, conj.(invariants.pairing)
    av, bar_a = invariants.a, conj.(invariants.a)
    bar_b = conj.(invariants.b)
    cv, bar_c = invariants.c, conj(invariants.c)
    group = _group(invariants)
    plus(a, b) = _group_add(group, a, b)
    minus(a, b) = _group_sub(group, a, b)
    neg(a) = _group_neg(group, a)
    chi(a, b) = pairing[a + 1, b + 1]
    bar_chi(a, b) = bar_pairing[a + 1, b + 1]
    sqrt_D, sqrt_n = sqrt(D), sqrt(Q(n))
    objects = 0:n
    rho = n
    labels = [a < n ? "g$a" : "rho" for a in objects]
    fusion = Dict{NTuple{3,String},Int}()
    for a in objects, b in objects
        if a < n && b < n
            fusion[(labels[a+1], labels[b+1], labels[plus(a,b)+1])] = 1
        elseif a < n || b < n
            fusion[(labels[a+1], labels[b+1], "rho")] = 1
        else
            for c in objects
                fusion[("rho", "rho", labels[c+1])] = c == rho ? n : 1
            end
        end
    end
    N(a,b,c) = get(fusion, (labels[a+1],labels[b+1],labels[c+1]), 0)

    # Keep the high-degree amplitude separate from the low-degree unitary
    # phase. The consumer chooses exact multiplication or exact image proof.
    one_value, zero_value = Q(1), Q(0)
    inverse_D = (D - n) / n
    inverse_sqrt_D = sqrt_D * inverse_D
    inverse_sqrt_n = sqrt_n / n
    inverse_joint = inverse_sqrt_n * inverse_sqrt_D

    function entry(a,b,c,d,e,f,alpha,beta,gamma,delta)
        if a < rho
            b < rho && return (one_value, one_value)
            c < rho && return (one_value, chi(a,c))
            d < rho && return (one_value, one_value)
            return (one_value, beta == gamma ? bar_chi(beta-1,a) : zero_value)
        elseif b < rho
            c < rho && return (one_value, one_value)
            d < rho && return (one_value, chi(b,d))
            return (one_value, delta-1 == minus(beta-1,b) ? one_value : zero_value)
        elseif c < rho
            d < rho && return (one_value, one_value)
            return (one_value, alpha-1 == plus(delta-1,c) ?
                bar_a[c+1] * chi(c,delta-1) : zero_value)
        elseif d < rho
            return (inverse_sqrt_n, av[gamma] * cv *
                bar_chi(alpha-1,plus(d,gamma-1)))
        elseif e < rho
            f < rho && return (inverse_D, bar_chi(f,e))
            return (inverse_joint, bar_c *
                bar_chi(gamma-1,delta-1) * chi(delta-1,e))
        elseif f < rho
            return f == neg(plus(alpha-1,beta-1)) ?
                (inverse_sqrt_D, bar_a[beta]) : (one_value, zero_value)
        end
        delta-1 == plus(alpha-1,beta-1) ?
            (bar_b[minus(gamma-1,beta-1)+1],
                bar_a[beta] * bar_chi(gamma-1,delta-1)) : (one_value, zero_value)
    end

    # Count the entire N-determined domain before evaluation, not just nonzeros.
    total = sum(sum(N(a,b,e) * N(e,c,d) for e in objects)^2
        for a in 1:n, b in 1:n, c in 1:n, d in objects)
    _run_counted_progress_stage(progress, phase, total) do advance
        for a in 1:n, b in 1:n, c in 1:n, d in objects
            left = [(e,al,be) for e in objects for al in 1:N(a,b,e) for be in 1:N(e,c,d)]
            right = [(f,ga,de) for f in objects for ga in 1:N(b,c,f) for de in 1:N(a,f,d)]
            length(left) == length(right) || reject("fusion-path dimensions differ")
            length(left) > 1 && advance((a,b,c,d,"F_BLOCK",length(left)); observe_only=true)
            for (e,al,be) in left, (f,ga,de) in right
                key = Tuple(labels[x+1] for x in (a,b,c,d,e,f))
                visit(key, (al,be,ga,de), entry(a,b,c,d,e,f,al,be,ga,de)...)
                advance((a,b,c,d,e,f,al,be,ga,de))
            end
        end
    end
    (labels=labels, unit="g0", fusion=fusion, maximum_multiplicity=n)
end

"""Assemble the normal-gauge formulas, without certifying the source or category.

This is the shared formula owner for both exact source-checking arithmetic
routes. Calling it directly supplies an untrusted proposal, never a proof.
"""
function normal_gauge_category(
        invariants; ring=nothing, category=nothing, progress=nothing)
    n = invariants.order
    group_name = _group_orders(invariants) === nothing ? "Z$(n)" :
        (isempty(invariants.group_orders) ? "Z1" : join(("Z$q" for q in invariants.group_orders), "x"))
    ring_name = ring === nothing ? "$(group_name)+$(n)-near-group-ring" : String(ring)
    category_name = category === nothing ? "$(group_name)+$(n)-Cuntz-exact-gauge" : String(category)
    isempty(ring_name) && reject("ring label must be nonempty")
    isempty(category_name) && reject("category label must be nonempty")
    F = Dict{NTuple{6,String},Dict{NTuple{4,Int},Exact}}()
    products = Dict{Tuple{Exact,Exact},Exact}()
    domain = visit_normal_gauge_F(invariants; progress=progress) do key, indices, amplitude, phase
        block = get!(F, key) do
            Dict{NTuple{4,Int},Exact}()
        end
        block[indices] = get!(products, (amplitude, phase)) do
            amplitude * phase
        end
    end
    result = (labels=domain.labels, unit=domain.unit, fusion=domain.fusion, F=F,
     R=Dict{NTuple{3,String},Dict{NTuple{2,Int},Exact}}(),
     ring=ring_name, category=category_name, maximum_multiplicity=n,
     categorical_profile="fusion_category")
    hasproperty(invariants, :source_branch) ?
        merge(result, (source_branch=invariants.source_branch,)) : result
end

"""Compile the calibrated exact `Z3+3` system through the generic compiler."""
function construct_z3_plus_3_category(
        invariants=z3_plus_3_invariants();
        ring="Z3+3-near-group-ring",
        category="Z3+3-Cuntz-exact-gauge",
        progress=nothing)
    _require_invariant_fields(invariants)
    invariants.order == 3 && invariants.multiplicity == 3 ||
        reject("the Z3+3 wrapper requires order and multiplicity three")
    construct_cyclic_near_group_category(
        invariants; ring=ring, category=category, progress=progress)
end

end
