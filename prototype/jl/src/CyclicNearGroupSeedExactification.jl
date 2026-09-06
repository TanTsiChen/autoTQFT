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
       cyclic_phase_b_seed,
       numeric_b_equation_residuals,
       refine_b_seed,
       refine_cyclic_phase_seed,
       refine_linear_b_seed,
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
        accepted_steps=nothing, last_step_norm=nothing,
        residual_decrease=nothing, optimizer_variable_count=nothing,
        finite_difference_bits=nothing, jacobian_method=nothing)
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
            last_step_norm = last_step_norm,
            residual_decrease = residual_decrease,
            optimizer_variable_count = optimizer_variable_count,
            finite_difference_bits = finite_difference_bits,
            jacobian_method = jacobian_method,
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

function _fourier_residual(parameters, b, n, x, square_root_order)
    sum(conj(parameters.pairing[x + 1, y + 1]) * b[y + 1]
        for y in 0:(n - 1)) -
        square_root_order * parameters.c * conj(b[x + 1])
end

_conjugation_residual(parameters, b, n, x) =
    parameters.a[x + 1] * b[mod(-x, n) + 1] - conj(b[x + 1])

function _real_components(values)
    result = Vector{BigFloat}(undef, 2 * length(values))
    for (index, value) in enumerate(values)
        result[2index - 1] = real(value)
        result[2index] = imag(value)
    end
    result
end

function _complex_residuals(parameters, b, n)
    delta = parameters.delta
    pairing = parameters.pairing
    c = parameters.c
    residuals = Complex{BigFloat}[]
    push!(residuals, b[1] + inv(delta))
    square_root_order = sqrt(BigFloat(n))
    for x in 0:(n - 1)
        push!(residuals,
            _fourier_residual(parameters, b, n, x, square_root_order))
        push!(residuals,
            _conjugation_residual(parameters, b, n, x))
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

function _linear_real_residuals(parameters, b, n)
    square_root_order = sqrt(BigFloat(n))
    residuals = Complex{BigFloat}[]
    for x in 0:(n - 1)
        push!(residuals,
            _fourier_residual(parameters, b, n, x, square_root_order))
        push!(residuals,
            _conjugation_residual(parameters, b, n, x))
    end
    _real_components(residuals)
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

function _real_residual_vector(parameters, b, n)
    _real_components(_complex_residuals(parameters, b, n))
end

function _real_residual_vector(parameters, variables, b_zero, n)
    _real_residual_vector(
        parameters, _unpack_variables(variables, b_zero, n), n)
end

_maximum_absolute(values) =
    isempty(values) ? zero(BigFloat) : maximum(abs, values)

# The optimizer stacks real and imaginary parts, but its accuracy target is
# the modulus of each source equation, not the largest component separately.
function _maximum_complex_residual(real_components)
    iseven(length(real_components)) ||
        reject("internal complex residual shape changed")
    isempty(real_components) && return zero(BigFloat)
    maximum(hypot(real_components[index], real_components[index + 1])
        for index in 1:2:length(real_components))
end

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

function _require_refinement_options(
        precision_bits, target_bits, maximum_iterations,
        maximum_residual_evaluations, initial_damping, jacobian_method)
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
    initial_damping isa Real && !(initial_damping isa Bool) &&
        isfinite(initial_damping) && initial_damping > 0 ||
        reject("initial_damping must be finite and positive")
    jacobian_method in (:analytic, :central) ||
        reject("jacobian_method must be :analytic or :central")
    nothing
end

_constrained_difference_bits(precision_bits, target_bits) = min(
    div(precision_bits, 3),
    max(min(96, max(48, div(precision_bits, 4))),
        div(target_bits, 2) + 16))

function _phase_seed_inputs(branch, phase_turns, self_inverse_sign)
    branch.order >= 3 ||
        reject("cyclic phase seeds require order at least three")
    phase_turns isa AbstractVector ||
        reject("cyclic phase turns must be a vector")
    pair_count = div(branch.order - 1, 2)
    length(phase_turns) == pair_count ||
        reject("cyclic phase-turn shape changed")
    selected_turns = BigFloat[]
    for value in phase_turns
        value isa Real && !(value isa Bool) ||
            reject("cyclic phase turns must be real numbers")
        selected = BigFloat(value)
        isfinite(selected) && 0 <= selected < one(BigFloat) ||
            reject("cyclic phase turns must lie in [0,1)")
        push!(selected_turns, selected)
    end
    self_inverse_sign isa Int && !(self_inverse_sign isa Bool) &&
        self_inverse_sign in (0, 1) ||
        reject("self-inverse phase sign must be zero or one")
    isodd(branch.order) && self_inverse_sign != 0 &&
        reject("odd cyclic order has no self-inverse phase sign")
    selected_turns, self_inverse_sign
end

function _rref_affine_space(matrix, right_hand_side, tolerance)
    row_count, variable_count = size(matrix)
    length(right_hand_side) == row_count ||
        reject("internal linear-system shape changed")
    work = hcat(copy(matrix), copy(right_hand_side))
    pivot_columns = Int[]
    pivot_row = 1
    for column in 1:variable_count
        pivot_row > row_count && break
        selected_row = pivot_row
        selected_value = abs(work[pivot_row, column])
        for candidate_row in (pivot_row + 1):row_count
            candidate_value = abs(work[candidate_row, column])
            if candidate_value > selected_value
                selected_row = candidate_row
                selected_value = candidate_value
            end
        end
        selected_value > tolerance || continue
        if selected_row != pivot_row
            saved = copy(work[pivot_row, :])
            work[pivot_row, :] = work[selected_row, :]
            work[selected_row, :] = saved
        end
        work[pivot_row, :] ./= work[pivot_row, column]
        for row in 1:row_count
            row == pivot_row && continue
            factor = work[row, column]
            abs(factor) > tolerance || continue
            work[row, :] .-= factor .* work[pivot_row, :]
        end
        push!(pivot_columns, column)
        pivot_row += 1
    end

    for row in pivot_row:row_count
        maximum(abs, view(work, row, 1:variable_count)) <= tolerance &&
            abs(work[row, end]) > tolerance &&
            reject("linear source equations are numerically inconsistent")
    end
    free_columns = setdiff(collect(1:variable_count), pivot_columns)
    particular = zeros(BigFloat, variable_count)
    for (row, column) in enumerate(pivot_columns)
        particular[column] = work[row, end]
    end
    basis = zeros(BigFloat, variable_count, length(free_columns))
    for (basis_column, free_column) in enumerate(free_columns)
        basis[free_column, basis_column] = one(BigFloat)
        for (row, pivot_column) in enumerate(pivot_columns)
            basis[pivot_column, basis_column] = -work[row, free_column]
        end
    end
    particular, basis
end

function _orthonormalize_columns(basis, tolerance)
    result = similar(basis)
    for column in axes(basis, 2)
        candidate = copy(basis[:, column])
        for prior in 1:(column - 1)
            candidate .-= dot(result[:, prior], candidate) .* result[:, prior]
        end
        magnitude = norm(candidate)
        magnitude > tolerance ||
            reject("linear source-equation basis lost rank")
        result[:, column] = candidate ./ magnitude
    end
    result
end

function _linear_b_parameterization(branch, parameters, seed, precision_bits)
    order = branch.order
    b_zero = -inv(parameters.delta)
    zero_variables = zeros(BigFloat, 2 * (order - 1))
    base = _linear_real_residuals(
        parameters, _unpack_variables(zero_variables, b_zero, order), order)
    matrix = Matrix{BigFloat}(undef, length(base), length(zero_variables))
    for column in eachindex(zero_variables)
        unit_variables = copy(zero_variables)
        unit_variables[column] = one(BigFloat)
        matrix[:, column] = _linear_real_residuals(
            parameters,
            _unpack_variables(unit_variables, b_zero, order), order) - base
    end
    pivot_tolerance = ldexp(one(BigFloat), -div(precision_bits, 2))
    particular, raw_basis = _rref_affine_space(
        matrix, -base, pivot_tolerance)
    basis = _orthonormalize_columns(raw_basis, pivot_tolerance)
    seed_variables = _pack_variables(seed)
    initial_parameters = transpose(basis) * (seed_variables - particular)
    unpacker = candidate -> _unpack_variables(
        particular + basis * candidate, b_zero, order)
    linear_error = _maximum_absolute(
        _linear_real_residuals(parameters, unpacker(initial_parameters), order))
    linear_error <= ldexp(one(BigFloat), -div(precision_bits, 3)) ||
        reject("linear source-equation parameterization lost precision")
    initial_parameters, unpacker, _complex_tangents(basis, order)
end

function _complex_tangents(real_basis, order)
    tangents = zeros(Complex{BigFloat}, order, size(real_basis, 2))
    for column in axes(real_basis, 2), g in 2:order
        tangents[g, column] = Complex{BigFloat}(
            real_basis[2g - 3, column], real_basis[2g - 2, column])
    end
    tangents
end

function _phase_tangents(b, order)
    tangents = zeros(Complex{BigFloat}, order, div(order - 1, 2))
    for g in axes(tangents, 2)
        tangents[g + 1, g] = im * b[g + 1]
        negative = mod(-g, order) + 1
        tangents[negative, g] = -im * b[negative]
    end
    tangents
end

# Wirtinger derivatives of every source equation. Along a real parameter
# direction db, dr = direct*db + conjugate*conj(db). In particular the
# anti-linear Fourier/conjugation terms cannot use a complex-step derivative.
function _b_equation_derivatives(parameters, b, n)
    count = Target.b_equation_denominator(n)
    direct = zeros(Complex{BigFloat}, count, n)
    conjugate = zeros(Complex{BigFloat}, count, n)
    direct[1, 1] = 1
    fourier_factor = sqrt(BigFloat(n)) * parameters.c
    row = 1
    for x in 0:(n - 1)
        for g in 0:(n - 1)
            direct[row + 1, g + 1] = conj(parameters.pairing[x + 1, g + 1])
            direct[row + 3, g + 1] = conj(b[mod(g - x, n) + 1])
            conjugate[row + 3, g + 1] = b[mod(g + x, n) + 1]
        end
        conjugate[row + 1, x + 1] = -fourier_factor
        direct[row + 2, mod(-x, n) + 1] = parameters.a[x + 1]
        conjugate[row + 2, x + 1] = -1
        row += 3
        for y in 0:(n - 1)
            row += 1
            for g in 0:(n - 1)
                direct[row, g + 1] =
                    b[mod(g - x + y, n) + 1] * conj(b[mod(g - x, n) + 1]) +
                    b[mod(g - y + x, n) + 1] * conj(b[mod(g - y, n) + 1])
                conjugate[row, g + 1] =
                    b[mod(g + x, n) + 1] * b[mod(g + y, n) + 1]
            end
            pairing = conj(parameters.pairing[x + 1, y + 1])
            direct[row, x + 1] -= pairing * b[y + 1]
            direct[row, y + 1] -= pairing * b[x + 1]
        end
    end
    row == count || reject("derivative residual denominator changed")
    direct, conjugate
end

function _analytic_jacobian(parameters, b, tangents, order)
    direct, conjugate = _b_equation_derivatives(parameters, b, order)
    rows = size(direct, 1)
    jacobian = zeros(BigFloat, 2rows, size(tangents, 2))
    for column in axes(tangents, 2), g in axes(tangents, 1)
        tangent = tangents[g, column]
        iszero(tangent) && continue
        for row in 1:rows
            value = direct[row, g] * tangent +
                conjugate[row, g] * conj(tangent)
            jacobian[2row - 1, column] += real(value)
            jacobian[2row, column] += imag(value)
        end
    end
    jacobian
end

function _cyclic_phase_b(parameters, phase_radians, order, self_inverse_sign)
    pair_count = div(order - 1, 2)
    length(phase_radians) == pair_count ||
        reject("internal cyclic phase shape changed")
    radius = inv(sqrt(BigFloat(order)))
    b = fill(Complex{BigFloat}(0), order)
    b[1] = -inv(parameters.delta)
    for g in 1:pair_count
        b[g + 1] = radius * cis(phase_radians[g])
        b[mod(-g, order) + 1] =
            conj(parameters.a[g + 1]) * conj(b[g + 1])
    end
    if iseven(order)
        self_inverse = div(order, 2)
        base_phase = -angle(parameters.a[self_inverse + 1]) / 2
        b[self_inverse + 1] = radius * cis(
            base_phase + BigFloat(self_inverse_sign) * big(pi))
    end
    b
end

"""Materialize a theorem-constrained cyclic seed from independent phases.

For orders at least three, every nonzero coordinate has modulus `1/sqrt(n)`;
the equation-3.3 conjugation relation fills the negative coordinate, and the
order-two coordinate for even `n` has one explicit binary choice. The seed
does not claim the Fourier, autocorrelation, or cubic equations, convergence,
or a category.
"""
function cyclic_phase_b_seed(
        branch::Target.CyclicNearGroupBranch, phase_turns;
        self_inverse_sign=0, precision_bits=256)
    _require_precision(precision_bits)
    setprecision(BigFloat, precision_bits) do
        selected_turns, selected_sign = _phase_seed_inputs(
            branch, phase_turns, self_inverse_sign)
        parameters = _numeric_branch(branch, precision_bits)
        _cyclic_phase_b(
            parameters, 2big(pi) .* selected_turns,
            branch.order, selected_sign)
    end
end

function _refine_parameterized_seed(
        branch, parameters, initial_variables, unpacker;
        precision_bits, target_bits, maximum_iterations,
        maximum_residual_evaluations, initial_damping, progress,
        phase, stop_at_parameter_resolution, finite_difference_bits,
        jacobian_method, tangent_builder)
    variables = copy(initial_variables)
    approximation = unpacker(variables)
    residual_evaluations = Ref(0)
    evaluator = function(candidate)
        residual_evaluations[] += 1
        _real_residual_vector(parameters, unpacker(candidate), branch.order)
    end
    residuals = evaluator(variables)
    residual_norm = norm(residuals)
    maximum_residual = _maximum_complex_residual(residuals)
    target = ldexp(one(BigFloat), -target_bits)
    damping = BigFloat(initial_damping)
    finite_difference_bits isa Int &&
        1 <= finite_difference_bits < precision_bits ||
        reject("finite-difference bits must lie below working precision")
    difference_scale = ldexp(one(BigFloat), -finite_difference_bits)
    reported_difference_bits =
        jacobian_method == :central ? finite_difference_bits : nothing
    last_step_norm = BigFloat(Inf)
    residual_decrease = zero(BigFloat)
    jacobian_builds = 0
    accepted_steps = 0
    started_ns = time_ns()

    function finish(status, iterations)
        _emit_progress(
            progress, phase, "RETURNED", iterations, maximum_iterations,
            started_ns; iteration=iterations, residual_norm=residual_norm,
            maximum_residual=maximum_residual, damping=damping,
            residual_evaluations=residual_evaluations[],
            jacobian_builds=jacobian_builds,
            accepted_steps=accepted_steps, last_step_norm=last_step_norm,
            residual_decrease=residual_decrease,
            optimizer_variable_count=length(variables),
            finite_difference_bits=reported_difference_bits,
            jacobian_method=String(jacobian_method))
        BSeedRefinement(
            status, approximation, iterations, residual_norm,
            maximum_residual, last_step_norm, precision_bits,
            residual_evaluations[], jacobian_builds, accepted_steps)
    end

    _emit_progress(
        progress, phase, "STARTED", 0, maximum_iterations, started_ns;
        iteration=0, residual_norm=residual_norm,
        maximum_residual=maximum_residual, damping=damping,
        residual_evaluations=residual_evaluations[],
        jacobian_builds=jacobian_builds, accepted_steps=accepted_steps,
        last_step_norm=last_step_norm,
        residual_decrease=residual_decrease,
        optimizer_variable_count=length(variables),
        finite_difference_bits=reported_difference_bits,
        jacobian_method=String(jacobian_method))

    if maximum_residual <= target
        last_step_norm = zero(BigFloat)
        return finish(:CONVERGED, 0)
    end

    for iteration in 1:maximum_iterations
        jacobian_cost = jacobian_method == :central ? 2 * length(variables) : 0
        residual_evaluations[] < maximum_residual_evaluations &&
            residual_evaluations[] + jacobian_cost <=
            maximum_residual_evaluations ||
            return finish(:EVALUATION_LIMIT, iteration - 1)
        jacobian = if jacobian_method == :central
            _finite_difference_jacobian(
                evaluator, variables, residuals, difference_scale)
        else
            _analytic_jacobian(parameters, approximation,
                tangent_builder(approximation), branch.order)
        end
        jacobian_builds += 1
        normal = transpose(jacobian) * jacobian
        gradient = transpose(jacobian) * residuals
        accepted = false
        evaluation_limit = false
        stagnated = false
        residual_decrease = zero(BigFloat)
        for _attempt in 1:16
            regularized = copy(normal)
            for diagonal in axes(regularized, 1)
                regularized[diagonal, diagonal] += damping *
                    (one(BigFloat) + abs(normal[diagonal, diagonal]))
            end
            candidate_step = try
                -(regularized \ gradient)
            catch error
                error isa SingularException || rethrow()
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
                candidate_approximation = unpacker(candidate_variables)
                last_step_norm = norm(
                    _pack_variables(candidate_approximation) -
                    _pack_variables(approximation))
                residual_decrease = residual_norm - candidate_norm
                variables = candidate_variables
                approximation = candidate_approximation
                residuals = candidate_residuals
                residual_norm = candidate_norm
                maximum_residual = _maximum_complex_residual(residuals)
                damping = max(damping / 4, eps(BigFloat))
                accepted = true
                accepted_steps += 1
                # Keep the same conservative step-resolution boundary in
                # the matched analytic/central differential. The target-
                # squared decrease guard stops a nonzero local
                # minimum without truncating a survivor above target accuracy.
                stagnated = stop_at_parameter_resolution &&
                    (norm(candidate_step) <= difference_scale^2 *
                        max(one(BigFloat), norm(variables)) ||
                     residual_decrease <= target^2 *
                        max(one(BigFloat), residual_norm))
                break
            end
            damping *= 8
        end

        state = !accepted || stagnated ? "STALLED" : "OBSERVED"
        _emit_progress(
            progress, phase, state, iteration, maximum_iterations,
            started_ns; iteration=iteration, residual_norm=residual_norm,
            maximum_residual=maximum_residual, damping=damping,
            residual_evaluations=residual_evaluations[],
            jacobian_builds=jacobian_builds,
            accepted_steps=accepted_steps, last_step_norm=last_step_norm,
            residual_decrease=residual_decrease,
            optimizer_variable_count=length(variables),
            finite_difference_bits=reported_difference_bits,
            jacobian_method=String(jacobian_method))

        evaluation_limit && return finish(:EVALUATION_LIMIT, iteration)
        maximum_residual <= target && return finish(:CONVERGED, iteration)
        (!accepted || stagnated) &&
            return finish(:STALLED, iteration)
    end
    finish(:ITERATION_LIMIT, maximum_iterations)
end

"""Refine one untrusted complex seed with a deterministic damped least-squares step.

`b(0)=-1/delta` is substituted exactly in the numerical image, leaving
`2(order-1)` real variables.  Every remaining exact equation contributes both
real and imaginary residuals.  `CONVERGED` means only that this heuristic
numeric objective crossed `2^-target_bits`; exactification is a separate and
mandatory operation.

The default `jacobian_method=:analytic` differentiates every polynomial and
anti-linear term. `:central` retains the finite-difference control used by
frozen v1 trial plans. Residual evaluations and Jacobian builds are counted
separately; an analytic build does not consume hidden residual evaluations.
"""
function refine_b_seed(
        branch::Target.CyclicNearGroupBranch, seed;
        precision_bits=512, target_bits=min(128, div(precision_bits, 3)),
        maximum_iterations=80, maximum_residual_evaluations=10_000,
        initial_damping=BigFloat("1e-6"),
        progress=nothing, jacobian_method=:analytic)
    _require_refinement_options(
        precision_bits, target_bits, maximum_iterations,
        maximum_residual_evaluations, initial_damping, jacobian_method)

    setprecision(BigFloat, precision_bits) do
        values = _require_seed(branch, seed)
        parameters = _numeric_branch(branch, precision_bits)
        b_zero = -inv(parameters.delta)
        values[1] = b_zero
        variables = _pack_variables(values)
        unpacker = candidate ->
            _unpack_variables(candidate, b_zero, branch.order)
        tangents = _complex_tangents(
            Matrix{BigFloat}(I, length(variables), length(variables)), branch.order)
        _refine_parameterized_seed(
            branch, parameters, variables, unpacker;
            precision_bits=precision_bits, target_bits=target_bits,
            maximum_iterations=maximum_iterations,
            maximum_residual_evaluations=maximum_residual_evaluations,
            initial_damping=initial_damping, progress=progress,
            phase="CYCLIC_NEAR_GROUP_NUMERICAL_SEED_REFINEMENT",
            stop_at_parameter_resolution=false,
            jacobian_method=jacobian_method,
            tangent_builder=(_ -> tangents),
            finite_difference_bits=
                min(96, max(48, div(precision_bits, 4))))
    end
end

"""Refine independent cyclic phases while preserving known source constraints.

This route keeps `b(0)`, every nonzero modulus, equation-3.3 conjugation, and
the even-order self-inverse sign fixed at every numerical iterate. All full
source residuals remain in the objective. A `STALLED` return at the shared
step-resolution boundary is only a local numerical observation and has no
negative or category authority.
"""
function refine_cyclic_phase_seed(
        branch::Target.CyclicNearGroupBranch, phase_turns;
        self_inverse_sign=0, precision_bits=512,
        target_bits=min(128, div(precision_bits, 3)),
        maximum_iterations=80, maximum_residual_evaluations=10_000,
        initial_damping=BigFloat("1e-6"), progress=nothing,
        jacobian_method=:analytic)
    _require_refinement_options(
        precision_bits, target_bits, maximum_iterations,
        maximum_residual_evaluations, initial_damping, jacobian_method)
    setprecision(BigFloat, precision_bits) do
        selected_turns, selected_sign = _phase_seed_inputs(
            branch, phase_turns, self_inverse_sign)
        parameters = _numeric_branch(branch, precision_bits)
        variables = 2big(pi) .* selected_turns
        unpacker = candidate -> _cyclic_phase_b(
            parameters, candidate, branch.order, selected_sign)
        finite_difference_bits = _constrained_difference_bits(
            precision_bits, target_bits)
        _refine_parameterized_seed(
            branch, parameters, variables, unpacker;
            precision_bits=precision_bits, target_bits=target_bits,
            maximum_iterations=maximum_iterations,
            maximum_residual_evaluations=maximum_residual_evaluations,
            initial_damping=initial_damping, progress=progress,
            phase="CYCLIC_NEAR_GROUP_PHASE_SEED_REFINEMENT",
            stop_at_parameter_resolution=true,
            jacobian_method=jacobian_method,
            tangent_builder=(b -> _phase_tangents(b, branch.order)),
            finite_difference_bits=finite_difference_bits)
    end
end

"""Refine one seed inside the real-linear equation-(3.3) solution space.

The seed supplies only an initial direction. It is projected onto the complete
numerical affine solution space of the Fourier and conjugation equations with
`b(0)` fixed, following the source paper's linear-first route. The unchanged
full residual vector remains the optimization objective, and only subsequent
exactification can accept the result.
"""
function refine_linear_b_seed(
        branch::Target.CyclicNearGroupBranch, seed;
        precision_bits=512, target_bits=min(128, div(precision_bits, 3)),
        maximum_iterations=80, maximum_residual_evaluations=10_000,
        initial_damping=BigFloat("1e-6"), progress=nothing,
        jacobian_method=:analytic)
    _require_refinement_options(
        precision_bits, target_bits, maximum_iterations,
        maximum_residual_evaluations, initial_damping, jacobian_method)
    setprecision(BigFloat, precision_bits) do
        values = _require_seed(branch, seed)
        parameters = _numeric_branch(branch, precision_bits)
        values[1] = -inv(parameters.delta)
        variables, unpacker, tangents = _linear_b_parameterization(
            branch, parameters, values, precision_bits)
        finite_difference_bits = _constrained_difference_bits(
            precision_bits, target_bits)
        _refine_parameterized_seed(
            branch, parameters, variables, unpacker;
            precision_bits=precision_bits, target_bits=target_bits,
            maximum_iterations=maximum_iterations,
            maximum_residual_evaluations=maximum_residual_evaluations,
            initial_damping=initial_damping, progress=progress,
            phase="CYCLIC_NEAR_GROUP_LINEAR_SEED_REFINEMENT",
            stop_at_parameter_resolution=true,
            jacobian_method=jacobian_method,
            tangent_builder=(_ -> tangents),
            finite_difference_bits=finite_difference_bits)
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

        invariants = try
            Target.complete_invariants(
                branch, exact_b; source_branch=source_branch,
                progress=progress)
        catch error
            error isa InterruptException && rethrow(error)
            error isa ErrorException && startswith(
                error.msg, "cyclic near-group Cuntz construction:") ||
                rethrow(error)
            _emit_progress(
                progress, phase, "FAILED", unknown_coordinate_count,
                unknown_coordinate_count, started_ns)
            reject("recognized coordinates failed the exact b equations")
        end
        _emit_progress(
            progress, phase, "RETURNED", unknown_coordinate_count,
            unknown_coordinate_count, started_ns)
        ExactBReconstruction(
            exact_b, used, BigFloat(enclosure_radius), invariants)
    end
end

end
