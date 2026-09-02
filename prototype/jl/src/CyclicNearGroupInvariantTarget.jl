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
