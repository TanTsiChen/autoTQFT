"""Independent exact necessary conditions on a supplied based ring.

Python/SymPy owns the primary checker; this selected Nemo replay does not
consume its answers. Passing is not category existence, coverage, or permission
to skip a solver. Historical L0 partition/assurance envelopes are not inputs.
"""
module Obstructions

import Nemo
using ..Verify
const SpecIO = Verify.SpecIO

export check

# scientific-ref: Thornton_braided_neargroup@arxiv_1102_4640v1
# scientific-ref: Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
# Applied only after all based-ring axioms; N/F validity is not refuted.
function _near_group_braiding_obstruction(labels, unit, tensor)
    invertibles = [a for a in labels if any(
        all(get(tensor, (a, b, c), 0) == (c == unit ? 1 : 0) for c in labels)
        for b in labels)]
    length(invertibles) == length(labels)-1 || return nothing
    n = length(invertibles)
    n > 1 && unit in invertibles || return nothing
    x = only(setdiff(labels, invertibles))
    k = get(tensor, (x, x, x), 0)
    k in (0, n) || return nothing
    # Independent dense all-triple recognition; no Python witness is input.
    for a in labels, b in labels
        if a == x && b == x
            all(get(tensor,(a,b,c),0) == (c == x ? k : 1) for c in labels) || return nothing
        elseif a == x || b == x
            all(get(tensor,(a,b,c),0) == (c == x ? 1 : 0) for c in labels) || return nothing
        else
            coefficients = [get(tensor,(a,b,c),0) for c in invertibles]
            get(tensor,(a,b,x),0) == 0 && count(==(1), coefficients) == 1 &&
                all(v -> v == 0 || v == 1, coefficients) || return nothing
        end
    end
    witness = Dict{String,Any}("invertible_labels"=>invertibles,
        "noninvertible_label"=>x, "group_order"=>n, "noninvertible_multiplicity"=>k)
    if iszero(k)
        all(get(tensor,(a,b,c),0) == get(tensor,(b,a,c),0)
            for a in invertibles for b in invertibles for c in labels) || return nothing
        nonselfinverse = [a for a in invertibles if get(tensor,(a,a,unit),0) != 1]
        isempty(nonselfinverse) && return nothing
        witness["nonselfinverse_labels"] = nonselfinverse
    end
    return witness
end

# scientific-ref: Ostrik_FPdim_d_number@arxiv_0810_3242v2
# Corollary 1.3 concerns FPdim(C), not every simple object's FP dimension.
# Lemma 2.7(v) requires the actual monic integral minimal polynomial.
function _d_number_decision(fp_dimension)
    Zx, _ = Nemo.polynomial_ring(Nemo.ZZ, "_l0_fp")
    polynomial = Nemo.minpoly(Zx, fp_dimension)
    Nemo.leading_coefficient(polynomial) == 1 ||
        throw(ArgumentError("independent FP minimal polynomial is not monic"))
    degree = Int(Nemo.degree(polynomial))
    degree >= 1 || throw(ArgumentError("independent FP minimal polynomial is constant"))
    coefficients = [
        BigInt(Nemo.coeff(polynomial, exponent))
        for exponent in degree:-1:0
    ]
    constant = coefficients[end]
    iszero(constant) && throw(ArgumentError("independent FP minimal polynomial has zero constant"))
    checks = Any[]
    for (index, coefficient) in enumerate(coefficients[2:end])
        coefficient_power = coefficient^degree
        constant_power = abs(constant^index)
        push!(checks, Dict{String,Any}(
            "index" => index,
            "coefficient" => coefficient,
            "coefficient_power" => coefficient_power,
            "constant_power" => constant_power,
            "divisible" => mod(coefficient_power, constant_power) == 0,
        ))
    end
    return (
        decision = all(check -> check["divisible"], checks),
        degree = degree,
        coefficients = coefficients,
        checks = checks,
    )
end

"""Recompute every implemented condition; an algebra failure propagates.

Commutativity obstructs only braided/modular categorification. FPdim(C)'s
d-number condition is necessary also for fusion categorification. All N
axioms are checked before Perron arithmetic. Observation has no verdict role.
"""
function check(labels, unit, tensor; target, progress=nothing)
    target in ("fusion", "braided", "modular") ||
        throw(ArgumentError("unsupported categorification target"))
    tracker = nothing
    try
        tracker = SpecIO.start_progress(progress, "OBSTRUCTION_BASED_RING", () -> 1)
        verdict = Verify.verify_based_ring(labels, unit, tensor)
        verdict[1] == :PROVED ||
            throw(ArgumentError("a proved based ring is required: " * verdict[2]))
        SpecIO.advance_progress!(tracker, nothing)
        SpecIO.finish_progress!(tracker)
        commutative = all(
            get(tensor, (a, b, c), 0) == get(tensor, (b, a, c), 0)
            for a in labels for b in labels for c in labels)
        tracker = SpecIO.start_progress(progress, "OBSTRUCTION_PERRON_DIMENSIONS", () -> 1)
        dimensions = Verify.perron_dims(labels, unit, tensor; progress=progress)
        SpecIO.advance_progress!(tracker, nothing)
        SpecIO.finish_progress!(tracker)
        replay = (decision=nothing, degree=nothing, coefficients=nothing, checks=Any[])
        if dimensions !== nothing
            tracker = SpecIO.start_progress(progress, "OBSTRUCTION_D_NUMBER", () -> 1)
            replay = _d_number_decision(sum(dimensions[label]^2 for label in labels))
            SpecIO.advance_progress!(tracker, nothing)
            SpecIO.finish_progress!(tracker)
        end
        failed = String[]
        (commutative || target == "fusion") || push!(failed, "commutative_fusion")
        replay.decision === false && push!(failed, "fpdim_is_d_number")
        witness = target == "fusion" ? nothing :
            _near_group_braiding_obstruction(labels, unit, tensor)
        condition = witness !== nothing && iszero(witness["noninvertible_multiplicity"]) ?
            "ty_non_elementary_group" : "near_group_equal_order"
        witness === nothing || push!(failed, condition * "_has_no_braiding")
        outcome = !isempty(failed) ? "OBSTRUCTED" :
            replay.decision === nothing ? "UNRESOLVED" : "NO_CHEAP_OBSTRUCTION"
        result = Dict{String,Any}(
            "target" => target, "outcome" => outcome,
            "failed_conditions" => failed, "commutative_fusion" => commutative,
            "d_number_decision" => replay.decision,
            "fp_minimal_polynomial_degree" => replay.degree,
            "fp_minimal_polynomial_coefficients" => replay.coefficients,
            "coefficient_divisibility_checks" => replay.checks,
        )
        witness === nothing || (result[condition * "_witness"] = witness)
        return result
    catch
        SpecIO.fail_progress!(tracker, nothing)
        rethrow()
    end
end

end
