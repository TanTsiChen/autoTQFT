module BenchmarkEligibility

export SCIENTIFIC_ROLES, ScientificCheck, profile_requirements,
       benchmark_eligibility

const SCIENTIFIC_ROLES = (
    :MODEL_IDENTITY,
    :GROUND_GROUP,
    :ISOLATION_GAP,
    :SPECTRUM_TAIL,
    :MES_PARENT,
    :MODULAR_PARENT,
    :BENCHMARK_SPECTRUM,
    :BENCHMARK_MES,
    :BENCHMARK_MODULAR,
)

const PROFILE_REQUIREMENTS = Dict(
    :BENCHMARK_SPECTRUM => [
        :MODEL_IDENTITY, :GROUND_GROUP, :ISOLATION_GAP, :SPECTRUM_TAIL,
        :BENCHMARK_SPECTRUM,
    ],
    :BENCHMARK_MES => [
        :MODEL_IDENTITY, :GROUND_GROUP, :MES_PARENT, :BENCHMARK_MES,
    ],
    :BENCHMARK_MODULAR => [
        :MODEL_IDENTITY, :GROUND_GROUP, :ISOLATION_GAP, :MES_PARENT,
        :MODULAR_PARENT, :BENCHMARK_MODULAR,
    ],
)

struct ScientificCheck
    check_id::String
    role::Symbol
    artifact_id::String
    status::Symbol
    detail::String

    function ScientificCheck(
        check_id::AbstractString,
        role::Symbol,
        artifact_id::AbstractString,
        status::Symbol;
        detail::AbstractString = "",
    )
        isempty(check_id) && throw(ArgumentError("check_id must be nonempty"))
        role in SCIENTIFIC_ROLES || throw(ArgumentError("unsupported scientific role: $role"))
        isempty(artifact_id) && throw(ArgumentError("artifact_id must be nonempty"))
        status in (:pass, :fail, :missing, :not_applicable) ||
            throw(ArgumentError("unsupported scientific check status: $status"))
        new(String(check_id), role, String(artifact_id), status, String(detail))
    end
end

function _role_order(role)
    return something(findfirst(==(role), SCIENTIFIC_ROLES), typemax(Int))
end

profile_requirements(profile::Symbol) = haskey(PROFILE_REQUIREMENTS, profile) ?
    copy(PROFILE_REQUIREMENTS[profile]) : throw(ArgumentError("unsupported benchmark profile: $profile"))

function _fold_role(checks)
    isempty(checks) && return :missing
    any(check -> check.status == :fail, checks) && return :fail
    any(check -> check.status == :missing, checks) && return :missing
    any(check -> check.status == :pass, checks) && return :pass
    return :not_applicable
end

"""Evaluate only the declared dependency roles and retain a complete eligibility receipt."""
function benchmark_eligibility(
    benchmark_id::AbstractString,
    required_roles,
    checks::AbstractVector{ScientificCheck},
)
    isempty(benchmark_id) && throw(ArgumentError("benchmark_id must be nonempty"))
    roles = sort!(unique!(Symbol.(collect(required_roles))); by = _role_order)
    isempty(roles) && throw(ArgumentError("at least one dependency role is required"))
    all(role -> role in SCIENTIFIC_ROLES, roles) || throw(ArgumentError("an unsupported dependency role was requested"))
    ids = [check.check_id for check in checks]
    length(ids) == length(unique(ids)) || throw(ArgumentError("scientific check identifiers must be unique"))
    ordered_checks = sort!(collect(checks); by = check -> (_role_order(check.role), check.check_id))
    role_records = NamedTuple[]
    blocking_checks = NamedTuple[]
    for role in roles
        role_checks = [check for check in ordered_checks if check.role == role]
        status = _fold_role(role_checks)
        artifacts = sort!(unique(check.artifact_id for check in role_checks))
        push!(role_records, (
            role = role,
            status = status,
            bound_artifacts = artifacts,
            check_ids = [check.check_id for check in role_checks],
        ))
        if status != :pass
            if isempty(role_checks)
                push!(blocking_checks, (
                    role = role,
                    check_id = nothing,
                    artifact_id = nothing,
                    status = :missing,
                    detail = "no check was bound to the required role",
                ))
            else
                for check in role_checks
                    check.status == :pass && continue
                    push!(blocking_checks, (
                        role = role,
                        check_id = check.check_id,
                        artifact_id = check.artifact_id,
                        status = check.status,
                        detail = check.detail,
                    ))
                end
            end
        end
    end
    bound_artifacts = sort!(unique(artifact for record in role_records for artifact in record.bound_artifacts))
    eligible = all(record.status == :pass for record in role_records)
    unrelated_checks = [(
        check_id = check.check_id,
        role = check.role,
        artifact_id = check.artifact_id,
        status = check.status,
    ) for check in ordered_checks if !(check.role in roles)]
    return (
        benchmark_id = String(benchmark_id),
        required_roles = roles,
        bound_artifacts = bound_artifacts,
        role_status = role_records,
        eligibility_status = eligible ? :eligible : :ineligible,
        blocking_checks = blocking_checks,
        unrelated_checks = unrelated_checks,
    )
end

end # module
