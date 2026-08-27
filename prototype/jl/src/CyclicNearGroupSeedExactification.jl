"""Untrusted numerical-seed refinement and exactification for cyclic near groups.

This module is deliberately split at a hard authority boundary:

* `refine_b_seed` is a numerical, heuristic proposer.  Its convergence status
  is never a mathematical verdict.
* `exactify_b_approximation` uses FLINT algebraic-number recognition only to
  propose `QQBar` coordinates, then accepts them only when the unchanged exact
  cyclic near-group residual checker proves every equation is zero.

The resulting exact invariant tuple is still only compiler input.  Complete F
construction and the independent general matrix pentagon verifier remain
mandatory before a category is counted.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupSeedExactification

using LinearAlgebra
using Nemo

using ..CyclicNearGroupCuntzCategory
using ..CyclicNearGroupInvariantTarget

export BSeedRefinement,
       ExactBReconstruction,
       SeedExactificationRejected,
       normalized_polar_b_seed,
       numeric_b_equation_residuals,
       refine_b_seed,
       exactify_b_approximation

const Cuntz = CyclicNearGroupCuntzCategory
const Target = CyclicNearGroupInvariantTarget
const Exact = Cuntz.Exact

struct SeedExactificationRejected <: Exception
    message::String
end

function Base.showerror(io::IO, error::SeedExactificationRejected)
    print(io, "cyclic near-group seed exactification: ", error.message)
end

reject(message) = throw(SeedExactificationRejected(String(message)))

"""Numerical refinement result with no scientific authority.

The final three fields make the expensive common solver budget auditable
independently of proposer slots and wall-clock noise.
"""
struct BSeedRefinement
    status::Symbol
    approximation::Vector{Complex{BigFloat}}
    iterations::Int
    residual_norm::BigFloat
    maximum_residual::BigFloat
    last_step_norm::BigFloat
    precision_bits::Int
    residual_evaluations::Int
    jacobian_builds::Int
    accepted_steps::Int
end

"""Exact low-dimensional `b` proposal accepted by every exact source equation.

`recognition_parameters[i]` records the `(max_degree, max_coefficient_bits)`
search bound at which FLINT recognized coordinate `b(i)`, for `i=1,...,n-1`.
The mechanically fixed `b(0)=-1/delta` is not proposed or recognized.  These
bounds are provenance, not algebraic-degree claims.
"""
struct ExactBReconstruction
    b::Vector{Exact}
    recognition_parameters::Vector{Tuple{Int,Int}}
    enclosure_radius::BigFloat
    invariants::NamedTuple
end

function _emit_progress(
        progress, phase, state, completed, total, started_ns;
        coordinate=nothing, iteration=nothing, residual_norm=nothing,
        maximum_residual=nothing, damping=nothing,
        residual_evaluations=nothing, jacobian_builds=nothing,
        accepted_steps=nothing)
    progress === nothing && return nothing
    try
        progress((
            phase = String(phase),
            state = String(state),
            completed = completed,
            total = total,
            coordinate = coordinate,
            iteration = iteration,
            residual_norm = residual_norm,
            maximum_residual = maximum_residual,
            damping = damping,
            residual_evaluations = residual_evaluations,
            jacobian_builds = jacobian_builds,
            accepted_steps = accepted_steps,
            elapsed_nanoseconds = Int(time_ns() - started_ns),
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

function _require_precision(precision_bits)
    precision_bits isa Int && !(precision_bits isa Bool) &&
        precision_bits >= 128 ||
        reject("precision_bits must be an Int of at least 128")
    precision_bits
end

function _complex_midpoint(value::Exact, precision_bits::Int)
    box = AcbField(precision_bits)(value)
    Complex{BigFloat}(BigFloat(real(box)), BigFloat(imag(box)))
end

function _numeric_branch(branch, precision_bits)
    (
        delta = _complex_midpoint(branch.delta, precision_bits),
        pairing = [
            _complex_midpoint(value, precision_bits)
            for value in branch.pairing],
        a = [_complex_midpoint(value, precision_bits) for value in branch.a],
        c = _complex_midpoint(branch.c, precision_bits),
    )
end

function _require_seed(branch, seed)
    seed isa AbstractVector || reject("seed must be a complex vector")
    length(seed) == branch.order || reject("seed vector shape changed")
    converted = Complex{BigFloat}[]
    for value in seed
        value isa Number || reject("seed entries must be numeric")
        candidate = Complex{BigFloat}(
            BigFloat(real(value)), BigFloat(imag(value)))
        isfinite(real(candidate)) && isfinite(imag(candidate)) ||
            reject("seed entries must be finite")
        push!(converted, candidate)
    end
    converted
end

"""Build a numerical seed from an untrusted polar direction.

The unknown coordinates are scaled onto the exact numerical image of the
`x=0` autocorrelation sphere.  Relative nonnegative weights and phase turns in
`[0,1)` remain proposer-controlled; `b(0)` and the total norm do not.  This is
only seed normalization and makes no equation or category claim.
"""
function normalized_polar_b_seed(
        branch::Target.CyclicNearGroupBranch, weights, phase_turns;
        precision_bits=256)
    _require_precision(precision_bits)
    weights isa AbstractVector && phase_turns isa AbstractVector ||
        reject("polar seed weights and phases must be vectors")
    unknown_count = branch.order - 1
    length(weights) == length(phase_turns) == unknown_count ||
        reject("polar seed direction shape changed")
    setprecision(BigFloat, precision_bits) do
        numeric_weights = BigFloat[]
        numeric_turns = BigFloat[]
        for (weight, turn) in zip(weights, phase_turns)
            weight isa Real && !(weight isa Bool) ||
                reject("polar seed weights must be real numbers")
            turn isa Real && !(turn isa Bool) ||
                reject("polar seed phases must be real numbers")
            selected_weight = BigFloat(weight)
            selected_turn = BigFloat(turn)
            isfinite(selected_weight) && selected_weight >= 0 ||
                reject("polar seed weights must be finite and nonnegative")
            isfinite(selected_turn) &&
                0 <= selected_turn < one(BigFloat) ||
                reject("polar seed phase turns must lie in [0,1)")
            push!(numeric_weights, selected_weight)
            push!(numeric_turns, selected_turn)
        end
        if unknown_count == 0
            delta = real(_complex_midpoint(branch.delta, precision_bits))
            return Complex{BigFloat}[-inv(delta)]
        end
        weight_norm_squared = sum(abs2, numeric_weights)
        weight_norm_squared > 0 ||
            reject("polar seed direction must have positive norm")
        delta = real(_complex_midpoint(branch.delta, precision_bits))
        b_zero = -inv(delta)
        unknown_energy =
            one(BigFloat) - inv(delta) - abs2(b_zero)
        unknown_energy > 0 || reject("polar seed energy is not positive")
        scale = sqrt(unknown_energy / weight_norm_squared)
        Complex{BigFloat}[
            b_zero;
            [scale * weight * cis(2big(pi) * turn)
             for (weight, turn) in zip(numeric_weights, numeric_turns)]]
    end
end

function _complex_residuals(parameters, b, n)
    delta = parameters.delta
    pairing = parameters.pairing
    a = parameters.a
    c = parameters.c
    residuals = Complex{BigFloat}[]
    push!(residuals, b[1] + inv(delta))
    square_root_order = sqrt(BigFloat(n))
    for x in 0:(n - 1)
        push!(residuals,
            sum(conj(pairing[x + 1, y + 1]) * b[y + 1]
                for y in 0:(n - 1)) -
            square_root_order * c * conj(b[x + 1]))
        push!(residuals,
            a[x + 1] * b[mod(-x, n) + 1] - conj(b[x + 1]))
        push!(residuals,
            sum(b[mod(t + x, n) + 1] * conj(b[t + 1])
                for t in 0:(n - 1)) -
            (x == 0 ? one(BigFloat) : zero(BigFloat)) + inv(delta))
        for y in 0:(n - 1)
            push!(residuals,
                sum(b[mod(t + x, n) + 1] *
                        b[mod(t + y, n) + 1] * conj(b[t + 1])
                    for t in 0:(n - 1)) -
                conj(pairing[x + 1, y + 1]) * b[x + 1] * b[y + 1] +
                c / (delta * square_root_order))
        end
    end
    length(residuals) == Target.b_equation_denominator(n) ||
        reject("numerical residual denominator changed")
    residuals
end

"""Evaluate the heuristic numerical image of the exact `b` equations.

This function exists only for proposal refinement and diagnostics.  A small
numeric residual never certifies an equation or a category.
"""
function numeric_b_equation_residuals(
        branch::Target.CyclicNearGroupBranch, b; precision_bits=256)
    _require_precision(precision_bits)
    setprecision(BigFloat, precision_bits) do
        values = _require_seed(branch, b)
        _complex_residuals(_numeric_branch(branch, precision_bits), values,
            branch.order)
    end
end

function _unpack_variables(variables, b_zero, n)
    length(variables) == 2 * (n - 1) ||
        reject("internal numerical variable shape changed")
    b = Vector{Complex{BigFloat}}(undef, n)
    b[1] = b_zero
    for index in 2:n
        offset = 2 * (index - 2)
        b[index] = Complex{BigFloat}(
            variables[offset + 1], variables[offset + 2])
    end
    b
end

function _pack_variables(b)
    variables = BigFloat[]
    for index in 2:length(b)
        push!(variables, real(b[index]), imag(b[index]))
    end
    variables
end

function _real_residual_vector(parameters, variables, b_zero, n)
    complex_values = _complex_residuals(
        parameters, _unpack_variables(variables, b_zero, n), n)
    result = Vector{BigFloat}(undef, 2 * length(complex_values))
    for (index, value) in enumerate(complex_values)
        result[2index - 1] = real(value)
        result[2index] = imag(value)
    end
    result
end

_maximum_absolute(values) =
    isempty(values) ? zero(BigFloat) : maximum(abs, values)

function _finite_difference_jacobian(
        evaluator, variables, residuals, difference_scale)
    rows = length(residuals)
    columns = length(variables)
    jacobian = Matrix{BigFloat}(undef, rows, columns)
    for column in 1:columns
        step = difference_scale * (one(BigFloat) + abs(variables[column]))
        positive = copy(variables)
        negative = copy(variables)
        positive[column] += step
        negative[column] -= step
        jacobian[:, column] =
            (evaluator(positive) - evaluator(negative)) / (2step)
    end
    jacobian
end

"""Refine one untrusted complex seed with a deterministic damped least-squares step.

`b(0)=-1/delta` is substituted exactly in the numerical image, leaving
`2(order-1)` real variables.  Every remaining exact equation contributes both
real and imaginary residuals.  `CONVERGED` means only that this heuristic
numeric objective crossed `2^-target_bits`; exactification is a separate and
mandatory operation.
"""
function refine_b_seed(
        branch::Target.CyclicNearGroupBranch, seed;
        precision_bits=512, target_bits=min(128, div(precision_bits, 3)),
        maximum_iterations=80, maximum_residual_evaluations=10_000,
        initial_damping=BigFloat("1e-6"),
        progress=nothing)
    _require_precision(precision_bits)
    target_bits isa Int && !(target_bits isa Bool) &&
        32 <= target_bits < precision_bits ||
        reject("target_bits must be an Int in [32, precision_bits)")
    maximum_iterations isa Int && !(maximum_iterations isa Bool) &&
        maximum_iterations >= 1 ||
        reject("maximum_iterations must be a positive Int")
    maximum_residual_evaluations isa Int &&
        !(maximum_residual_evaluations isa Bool) &&
        maximum_residual_evaluations >= 1 ||
        reject("maximum_residual_evaluations must be a positive Int")
    initial_damping > 0 || reject("initial_damping must be positive")

    setprecision(BigFloat, precision_bits) do
        values = _require_seed(branch, seed)
        parameters = _numeric_branch(branch, precision_bits)
        b_zero = -inv(parameters.delta)
        values[1] = b_zero
        variables = _pack_variables(values)
        residual_evaluations = Ref(0)
        evaluator = function(candidate)
            residual_evaluations[] += 1
            _real_residual_vector(
                parameters, candidate, b_zero, branch.order)
        end
        residuals = evaluator(variables)
        residual_norm = norm(residuals)
        maximum_residual = _maximum_absolute(residuals)
        target = ldexp(one(BigFloat), -target_bits)
        damping = BigFloat(initial_damping)
        difference_scale = ldexp(
            one(BigFloat), -min(96, max(48, div(precision_bits, 4))))
        last_step_norm = BigFloat(Inf)
        jacobian_builds = 0
        accepted_steps = 0
        started_ns = time_ns()
        phase = "CYCLIC_NEAR_GROUP_NUMERICAL_SEED_REFINEMENT"
        _emit_progress(
            progress, phase, "STARTED", 0, maximum_iterations, started_ns;
            iteration=0, residual_norm=residual_norm,
            maximum_residual=maximum_residual, damping=damping,
            residual_evaluations=residual_evaluations[],
            jacobian_builds=jacobian_builds,
            accepted_steps=accepted_steps)

        if maximum_residual <= target
            approximation = _unpack_variables(
                variables, b_zero, branch.order)
            _emit_progress(
                progress, phase, "RETURNED", 0, maximum_iterations,
                started_ns; iteration=0, residual_norm=residual_norm,
                maximum_residual=maximum_residual, damping=damping,
                residual_evaluations=residual_evaluations[],
                jacobian_builds=jacobian_builds,
                accepted_steps=accepted_steps)
            return BSeedRefinement(
                :CONVERGED, approximation, 0, residual_norm,
                maximum_residual, zero(BigFloat), precision_bits,
                residual_evaluations[], jacobian_builds, accepted_steps)
        end

        for iteration in 1:maximum_iterations
            jacobian_cost = 2 * length(variables)
            if residual_evaluations[] + jacobian_cost >
                    maximum_residual_evaluations
                approximation = _unpack_variables(
                    variables, b_zero, branch.order)
                _emit_progress(
                    progress, phase, "RETURNED", iteration - 1,
                    maximum_iterations, started_ns; iteration=iteration - 1,
                    residual_norm=residual_norm,
                    maximum_residual=maximum_residual, damping=damping,
                    residual_evaluations=residual_evaluations[],
                    jacobian_builds=jacobian_builds,
                    accepted_steps=accepted_steps)
                return BSeedRefinement(
                    :EVALUATION_LIMIT, approximation, iteration - 1,
                    residual_norm, maximum_residual, last_step_norm,
                    precision_bits, residual_evaluations[], jacobian_builds,
                    accepted_steps)
            end
            jacobian = _finite_difference_jacobian(
                evaluator, variables, residuals, difference_scale)
            jacobian_builds += 1
            normal = transpose(jacobian) * jacobian
            gradient = transpose(jacobian) * residuals
            accepted = false
            candidate_step = BigFloat[]
            evaluation_limit = false
            for _attempt in 1:16
                regularized = copy(normal)
                for diagonal in axes(regularized, 1)
                    regularized[diagonal, diagonal] += damping *
                        (one(BigFloat) + abs(normal[diagonal, diagonal]))
                end
                candidate_step = try
                    -(regularized \ gradient)
                catch error
                    error isa InterruptException && rethrow()
                    BigFloat[]
                end
                if length(candidate_step) != length(variables) ||
                        any(value -> !isfinite(value), candidate_step)
                    damping *= 16
                    continue
                end
                if residual_evaluations[] >= maximum_residual_evaluations
                    evaluation_limit = true
                    break
                end
                candidate_variables = variables + candidate_step
                candidate_residuals = evaluator(candidate_variables)
                candidate_norm = norm(candidate_residuals)
                if isfinite(candidate_norm) && candidate_norm < residual_norm
                    variables = candidate_variables
                    residuals = candidate_residuals
                    residual_norm = candidate_norm
                    maximum_residual = _maximum_absolute(residuals)
                    last_step_norm = norm(candidate_step)
                    damping = max(damping / 4, eps(BigFloat))
                    accepted = true
                    accepted_steps += 1
                    break
                end
                damping *= 8
            end

            _emit_progress(
                progress, phase, accepted ? "OBSERVED" : "STALLED",
                iteration, maximum_iterations, started_ns;
                iteration=iteration, residual_norm=residual_norm,
                maximum_residual=maximum_residual, damping=damping,
                residual_evaluations=residual_evaluations[],
                jacobian_builds=jacobian_builds,
                accepted_steps=accepted_steps)

            if evaluation_limit
                approximation = _unpack_variables(
                    variables, b_zero, branch.order)
                _emit_progress(
                    progress, phase, "RETURNED", iteration,
                    maximum_iterations, started_ns; iteration=iteration,
                    residual_norm=residual_norm,
                    maximum_residual=maximum_residual, damping=damping,
                    residual_evaluations=residual_evaluations[],
                    jacobian_builds=jacobian_builds,
                    accepted_steps=accepted_steps)
                return BSeedRefinement(
                    :EVALUATION_LIMIT, approximation, iteration,
                    residual_norm, maximum_residual, last_step_norm,
                    precision_bits, residual_evaluations[], jacobian_builds,
                    accepted_steps)
            end

            if maximum_residual <= target
                approximation = _unpack_variables(
                    variables, b_zero, branch.order)
                _emit_progress(
                    progress, phase, "RETURNED", iteration,
                    maximum_iterations, started_ns; iteration=iteration,
                    residual_norm=residual_norm,
                    maximum_residual=maximum_residual, damping=damping,
                    residual_evaluations=residual_evaluations[],
                    jacobian_builds=jacobian_builds,
                    accepted_steps=accepted_steps)
                return BSeedRefinement(
                    :CONVERGED, approximation, iteration, residual_norm,
                    maximum_residual, last_step_norm, precision_bits,
                    residual_evaluations[], jacobian_builds, accepted_steps)
            end
            if !accepted
                approximation = _unpack_variables(
                    variables, b_zero, branch.order)
                _emit_progress(
                    progress, phase, "RETURNED", iteration,
                    maximum_iterations, started_ns; iteration=iteration,
                    residual_norm=residual_norm,
                    maximum_residual=maximum_residual, damping=damping,
                    residual_evaluations=residual_evaluations[],
                    jacobian_builds=jacobian_builds,
                    accepted_steps=accepted_steps)
                return BSeedRefinement(
                    :STALLED, approximation, iteration, residual_norm,
                    maximum_residual, last_step_norm, precision_bits,
                    residual_evaluations[], jacobian_builds, accepted_steps)
            end
        end

        approximation = _unpack_variables(
            variables, b_zero, branch.order)
        _emit_progress(
            progress, phase, "RETURNED", maximum_iterations,
            maximum_iterations, started_ns; iteration=maximum_iterations,
            residual_norm=residual_norm,
            maximum_residual=maximum_residual, damping=damping,
            residual_evaluations=residual_evaluations[],
            jacobian_builds=jacobian_builds,
            accepted_steps=accepted_steps)
        BSeedRefinement(
            :ITERATION_LIMIT, approximation, maximum_iterations,
            residual_norm, maximum_residual, last_step_norm, precision_bits,
            residual_evaluations[], jacobian_builds, accepted_steps)
    end
end

function _recognition_schedule(schedule, precision_bits)
    schedule isa AbstractVector && !isempty(schedule) ||
        reject("recognition schedule must be a nonempty vector")
    converted = Tuple{Int,Int}[]
    for entry in schedule
        entry isa Tuple && length(entry) == 2 ||
            reject("recognition schedule entries must be pairs")
        degree, bits = entry
        degree isa Int && !(degree isa Bool) && degree >= 1 ||
            reject("recognition degree must be a positive Int")
        bits isa Int && !(bits isa Bool) && bits >= 1 ||
            reject("recognition coefficient bound must be a positive Int")
        degree * bits <= 4 * precision_bits ||
            reject("recognition schedule exceeds the available precision")
        push!(converted, (degree, bits))
    end
    converted == sort!(unique(copy(converted))) ||
        reject("recognition schedule must be distinct and increasing")
    all(converted[index][2] <= converted[index + 1][2]
        for index in 1:(length(converted) - 1)) ||
        reject("recognition coefficient bounds must be nondecreasing")
    converted
end

function _recognition_box(center, radius, precision_bits)
    real_field = ArbField(precision_bits)
    complex_field = AcbField(precision_bits)
    radius_ball = real_field(radius)
    real_box = Nemo.ArbFieldElem(real_field(real(center)), radius_ball)
    imaginary_box = Nemo.ArbFieldElem(real_field(imag(center)), radius_ball)
    complex_field(real_box, imaginary_box)
end

"""Recognize every approximate coordinate and prove all exact `b` equations.

The enclosure radius guides FLINT candidate recognition; it is not asserted as
a certified numerical error bound.  Consequently, recognition alone has no
authority.  The returned value exists only after the independent exact target
checker reports literal `QQBar` zero for every residual.
"""
function exactify_b_approximation(
        branch::Target.CyclicNearGroupBranch, approximation;
        precision_bits=512,
        enclosure_radius=ldexp(one(BigFloat),
            -min(112, div(precision_bits, 3))),
        recognition_schedule=[(4, 32), (8, 64), (16, 64), (32, 64)],
        source_branch=Target.branch_key(branch), progress=nothing)
    _require_precision(precision_bits)
    enclosure_radius > 0 || reject("enclosure radius must be positive")
    parameters = _recognition_schedule(recognition_schedule, precision_bits)
    source_branch isa AbstractString && !isempty(source_branch) ||
        reject("source branch must be a nonempty string")

    setprecision(BigFloat, precision_bits) do
        values = _require_seed(branch, approximation)
        exact_b = Exact[-inv(branch.delta)]
        used = Tuple{Int,Int}[]
        started_ns = time_ns()
        phase = "CYCLIC_NEAR_GROUP_ALGEBRAIC_RECOGNITION"
        unknown_coordinate_count = max(0, length(values) - 1)
        _emit_progress(
            progress, phase, "STARTED", 0, unknown_coordinate_count,
            started_ns)
        for coordinate in 2:length(values)
            value = values[coordinate]
            box = _recognition_box(value, BigFloat(enclosure_radius),
                precision_bits)
            recognized = nothing
            selected = nothing
            for bounds in parameters
                degree, bits = bounds
                recognized = try
                    Nemo.guess(Cuntz.Q, box, degree, bits)
                catch error
                    error isa InterruptException && rethrow()
                    nothing
                end
                if recognized !== nothing
                    selected = bounds
                    break
                end
            end
            if recognized === nothing
                _emit_progress(
                    progress, phase, "FAILED", coordinate - 2,
                    unknown_coordinate_count, started_ns;
                    coordinate=coordinate - 1)
                reject("b($(coordinate - 1)) was not algebraically recognized")
            end
            push!(exact_b, recognized)
            push!(used, selected)
            _emit_progress(
                progress, phase, "OBSERVED", coordinate - 1,
                unknown_coordinate_count, started_ns;
                coordinate=coordinate - 1)
        end

        residuals = Target.b_equation_residuals(branch, exact_b)
        all(row -> iszero(row.residual), residuals) || begin
            _emit_progress(
                progress, phase, "FAILED", unknown_coordinate_count,
                unknown_coordinate_count, started_ns)
            reject("recognized coordinates failed the exact b equations")
        end
        invariants = Target.complete_invariants(
            branch, exact_b; source_branch=source_branch)
        _emit_progress(
            progress, phase, "RETURNED", unknown_coordinate_count,
            unknown_coordinate_count, started_ns)
        ExactBReconstruction(
            exact_b, used, BigFloat(enclosure_radius), invariants)
    end
end

end
