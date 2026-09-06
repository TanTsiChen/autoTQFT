#!/usr/bin/env julia
#= A rigorous residual obstruction for the four fixed first-branch Z14 seeds.

For p1-q13-c1, every complex b vector has at least one of the complete 239
source residuals larger than 1/10000. This is a fixed-presentation statement,
not Z14 category nonexistence or a search/census result. No optimizer or
floating-point eigenvalue is used to accept the certificate.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
=#
using Nemo
using Test

include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))

using .CyclicNearGroupInvariantTarget
using .CyclicNearGroupSeedExactification

const WEIGHTS = [12, 20, 17, -8, 15, -62, -4, -62, 15, -8, 17, 20, 12]
const PENALTY = 1000
const LOWER_BOUND = 1 // 2
const TOLERANCE = 1 // 10000

# x = (1, Re b(0), Im b(0), ..., Re b(13), Im b(13)).
# x' M x = sum_g weights[g]*(|b(g)|^2 - 1/14)
#           + PENALTY*(|B_ZERO|^2 + sum_x(|FOURIER_x|^2+|CONJUGATION_x|^2)).
function penalty_matrix(branch; weights=WEIGHTS, precision_bits=256)
    n = branch.order
    n == 14 && length(weights) == 13 || error("fixed certificate shape changed")
    R = ArbField(precision_bits)
    C = AcbField(precision_bits)
    pairing = C.(branch.pairing)
    a, c = C.(branch.a), C(branch.c)
    root_n = sqrt(R(n))
    rows = [C(0) for _ in 1:(1 + 2n), _ in 1:(1 + 2n)]
    rows[1, 1] = inv(C(branch.delta))
    rows[1, 2], rows[1, 3] = C(1), C(0, 1)
    for x in 0:(n - 1), g in 0:(n - 1), part in 0:1
        v = part == 0 ? C(1) : C(0, 1)
        column = 2 + 2g + part
        rows[2 + 2x, column] = conj(pairing[x + 1, g + 1]) * v -
            (g == x ? root_n * c * conj(v) : C(0))
        rows[3 + 2x, column] =
            (g == mod(-x, n) ? a[x + 1] * v : C(0)) -
            (g == x ? conj(v) : C(0))
    end
    matrix = [R(0) for _ in axes(rows, 2), _ in axes(rows, 2)]
    for i in axes(matrix, 1), j in 1:i
        value = PENALTY * sum(real(conj(rows[k, i]) * rows[k, j])
            for k in axes(rows, 1))
        matrix[i, j] = value
        matrix[j, i] = value
    end
    matrix[1, 1] -= R(sum(weights)) / n
    for (g, weight) in enumerate(weights), part in 0:1
        matrix[2 + 2g + part, 2 + 2g + part] += weight
    end
    matrix, rows
end

# Interval LDL: every division requires a strictly positive interval pivot.
# Failure/overlap is inconclusive, never a negative or acceptance verdict.
function positive_pivots(matrix, lower_bound)
    work = deepcopy(matrix)
    for i in axes(work, 1)
        work[i, i] -= lower_bound
    end
    pivots = eltype(work)[]
    for k in axes(work, 1)
        pivot = work[k, k]
        Nemo.is_positive(pivot) || return nothing
        push!(pivots, pivot)
        for i in (k + 1):size(work, 1), j in (k + 1):i
            value = work[i, j] - work[i, k] * work[j, k] / pivot
            work[i, j], work[j, i] = value, value
        end
    end
    pivots
end

@testset "fixed Z14 first-branch residual obstruction" begin
    branches = enumerate_cyclic_near_group_branches(14; pairing_parameters=[1])
    branch = only(b for b in branches if branch_key(b) == "z14-plus-14-p1-q13-c1")
    Q = CyclicNearGroupCuntzCategory.Q
    @test branch.c == root_of_unity(Q, 24)^11
    @test branch.delta == Q(7) + 3sqrt(Q(7))
    @test b_equation_denominator(14) == 239
    matrix, rows = penalty_matrix(branch)
    pivots = positive_pivots(matrix, LOWER_BOUND)
    @test pivots !== nothing
    @test length(pivots) == 29

    # If every original residual is <= e, autocorrelation at zero implies
    # ||b||^2 <= 1+e. Fourier-transforming the autocorrelation equations and
    # using the Fourier residual gives, for g != 0,
    # ||b(g)|^2-1/14| <= e + 2sqrt(1+e)*e/sqrt(14) + e^2/14.
    # At e=1/10000 this is strictly below 2e (checked with rational bounds).
    @test (1 + TOLERANCE) < 14 // 9
    @test 1 + 2 // 3 + TOLERANCE / 14 < 2
    upper_bound = sum(abs, WEIGHTS) * 2TOLERANCE +
        PENALTY * 29TOLERANCE^2
    @test upper_bound == 5469 // 100000
    @test upper_bound < LOWER_BOUND

    # Check the coefficient assembly against the public full residual API on
    # an arbitrary complex vector, including an intentionally wrong b(0).
    setprecision(BigFloat, 256) do
        b = [Complex{BigFloat}(g // 17, (g^2 + 1) // 101) for g in 0:13]
        residuals = numeric_b_equation_residuals(branch, b; precision_bits=256)
        linear_indices = [1; [index for x in 0:13 for index in (2 + 17x, 3 + 17x)]]
        x = [big"1.0"; [part for z in b for part in (real(z), imag(z))]]
        expected = sum(WEIGHTS[g] * (abs2(b[g + 1]) - big"1.0" / 14)
            for g in 1:13) + PENALTY * sum(abs2, residuals[linear_indices])
        R = parent(matrix[1, 1])
        value = sum(R(x[i]) * matrix[i, j] * R(x[j])
            for i in eachindex(x), j in eachindex(x))
        @test abs(BigFloat(value) - expected) < big"1e-65"
    end

    # A changed certificate must fail closed. The known-positive q27 branch
    # must also fail this particular matrix certificate, without any claim
    # being made merely from that failure.
    zero_weights, _ = penalty_matrix(branch; weights=zeros(Int, 13))
    @test positive_pivots(zero_weights, LOWER_BOUND) === nothing
    positive_branch = only(b for b in branches
        if branch_key(b) == "z14-plus-14-p1-q27-c1")
    positive_matrix, _ = penalty_matrix(positive_branch)
    @test positive_pivots(positive_matrix, LOWER_BOUND) === nothing
    println("CERTIFICATE: 29/29 interval LDL pivots positive for M-(1/2)I")
    println("CONTRADICTION: all 239 residuals <= 1/10000 implies P <= ",
        upper_bound, " < 1/2 <= P")
end

println("cyclic_near_group_z14_first_branch_obstruction_test: PASS")
