module FiniteSizeScaling

using LinearAlgebra
using Statistics

export finite_size_analysis, fit_by_name

const SUPPORTED_MODELS = (:constant, :linear, :quadratic)

function _design_matrix(x::Vector{Float64}, model::Symbol)
    model == :constant && return ones(length(x), 1)
    model == :linear && return hcat(ones(length(x)), x)
    model == :quadratic && return hcat(ones(length(x)), x, x .^ 2)
    throw(ArgumentError("unsupported scaling model: $model"))
end

function _fit_model(x::Vector{Float64}, y::Vector{Float64}, model::Symbol)
    X = _design_matrix(x, model)
    rank(X) == size(X, 2) || return nothing
    coefficients = X \ y
    predictions = X * coefficients
    residuals = y - predictions
    rss = sum(abs2, residuals)
    dof = length(y) - size(X, 2)
    covariance = if dof > 0
        variance = rss / dof
        variance .* pinv(transpose(X) * X)
    else
        fill(NaN, size(X, 2), size(X, 2))
    end
    standard_errors = sqrt.(max.(0.0, diag(covariance)))
    return (
        model = model,
        parameter_count = size(X, 2),
        residual_dof = dof,
        coefficients = collect(coefficients),
        standard_errors = collect(standard_errors),
        thermodynamic_intercept = coefficients[1],
        intercept_standard_error = standard_errors[1],
        predictions = collect(predictions),
        residuals = collect(residuals),
        rss = rss,
        rmse = sqrt(rss / length(y)),
    )
end

function _predict(coefficients, model::Symbol, x::Float64)
    model == :constant && return coefficients[1]
    model == :linear && return coefficients[1] + coefficients[2] * x
    model == :quadratic && return coefficients[1] + coefficients[2] * x + coefficients[3] * x^2
    throw(ArgumentError("unsupported scaling model: $model"))
end

function _leave_one_out(x::Vector{Float64}, y::Vector{Float64}, model::Symbol)
    predictions = NamedTuple[]
    for omitted in eachindex(x)
        keep = [index for index in eachindex(x) if index != omitted]
        fit = _fit_model(x[keep], y[keep], model)
        fit === nothing && return nothing
        prediction = _predict(fit.coefficients, model, x[omitted])
        push!(predictions, (
            omitted_index = omitted,
            x = x[omitted],
            observed = y[omitted],
            predicted = prediction,
            residual = y[omitted] - prediction,
        ))
    end
    residuals = [entry.residual for entry in predictions]
    return (
        predictions = predictions,
        rms_residual = sqrt(mean(abs2, residuals)),
        maximum_absolute_residual = maximum(abs, residuals),
    )
end

"""
Analyze values against a caller-supplied scaling coordinate (normally `1/L`).

Two points produce only descriptive trends, three produce explicitly
low-confidence fits, and four or more admit only models with at least
`minimum_residual_dof` residual degrees of freedom.
"""
function finite_size_analysis(
    scaling_coordinate::AbstractVector,
    values::AbstractVector;
    models = SUPPORTED_MODELS,
    minimum_residual_dof::Integer = 2,
)
    length(scaling_coordinate) == length(values) || throw(DimensionMismatch("coordinates and values differ in length"))
    length(values) >= 2 || throw(ArgumentError("at least two valid sizes are required"))
    minimum_residual_dof >= 2 || throw(ArgumentError("quantitative fits require at least two residual degrees of freedom"))
    x = Float64.(scaling_coordinate)
    y = Float64.(values)
    all(isfinite, x) && all(isfinite, y) || throw(ArgumentError("scaling data must be finite"))
    length(unique(x)) == length(x) || throw(ArgumentError("scaling coordinates must be unique"))
    requested_models = unique!(Symbol.(collect(models)))
    all(model -> model in SUPPORTED_MODELS, requested_models) || throw(ArgumentError("an unsupported model was requested"))
    sort!(requested_models; by = model -> findfirst(==(model), SUPPORTED_MODELS))

    order = sortperm(x)
    x = x[order]
    y = y[order]
    trends = [(
        left_index = index,
        right_index = index + 1,
        delta_coordinate = x[index + 1] - x[index],
        delta_value = y[index + 1] - y[index],
        slope = (y[index + 1] - y[index]) / (x[index + 1] - x[index]),
    ) for index in 1:(length(x) - 1)]

    n = length(x)
    mode = n == 2 ? :descriptive : n == 3 ? :low_confidence : :quantitative
    fit_records = NamedTuple[]
    rejected_models = NamedTuple[]
    if n > 2
        for model in requested_models
            fit = _fit_model(x, y, model)
            if fit === nothing
                push!(rejected_models, (model = model, reason = :rank_deficient))
                continue
            end
            required_dof = mode == :quantitative ? minimum_residual_dof : 1
            if fit.residual_dof < required_dof
                push!(rejected_models, (
                    model = model,
                    reason = :insufficient_residual_dof,
                    residual_dof = fit.residual_dof,
                    required_dof = required_dof,
                ))
                continue
            end
            loo = _leave_one_out(x, y, model)
            push!(fit_records, merge(fit, (
                confidence = mode == :low_confidence ? :low : :quantitative,
                leave_one_out = loo,
            )))
        end
    end

    intercepts = [fit.thermodynamic_intercept for fit in fit_records]
    model_spread = length(intercepts) >= 2 ? maximum(intercepts) - minimum(intercepts) : nothing
    uncertainty_envelope = isempty(fit_records) ? nothing : maximum(
        isfinite(fit.intercept_standard_error) ? fit.intercept_standard_error : 0.0
        for fit in fit_records
    )
    return (
        point_count = n,
        mode = mode,
        sorted_input_indices = order,
        scaling_coordinate = x,
        values = y,
        trends = trends,
        fits = fit_records,
        rejected_models = rejected_models,
        model_spread = model_spread,
        intercept_uncertainty_envelope = uncertainty_envelope,
        quantitative_ready = mode == :quantitative && length(fit_records) >= 2,
    )
end

function fit_by_name(result, model::Symbol)
    matches = [fit for fit in result.fits if fit.model == model]
    isempty(matches) && return nothing
    return only(matches)
end

end # module
