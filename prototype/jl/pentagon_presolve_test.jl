#!/usr/bin/env julia
using Test
include(joinpath(@__DIR__, "src", "Solve.jl"))
const P = Solve.Presolve
const S = Solve.Singular

function a1_ring(level)
    labels = string.(0:level)
    N = Dict((string(a), string(b), string(c)) => 1
        for a in 0:level for b in 0:level for c in 0:level
        if iseven(a + b + c) && abs(a-b) <= c <= min(a+b, 2level-a-b))
    labels, N, (a, b, c) -> haskey(N, (a, b, c))
end

native_sparse(g) = P.sp_from_sparse_terms(zip(
    S.exponent_vectors(g), (Rational{BigInt}(S.QQ(c)) for c in S.coefficients(g))))

@testset "sparse generator arithmetic preserves operands" begin
    x, y = P.variable(1), P.variable(3)
    a = P.Polynomial(P.SP(P.SM([(1, 1)]) => big(2)//7,
                         P.SM() => -big(3)//5))
    before = deepcopy(a.terms)
    @test iszero(a - a)
    @test a + zero(P.Polynomial) == a
    @test a * one(P.Polynomial) == a
    @test iszero(a * zero(P.Polynomial))
    @test (x + y) * (x - y) == x*x - y*y
    @test a.terms == before
    @test length(Set([a, deepcopy(a), a + zero(P.Polynomial)])) == 1
    @test (a*y).terms == P.SP(P.SM([(1, 1), (3, 1)]) => big(2)//7,
                              P.SM([(3, 1)]) => -big(3)//5)
end

@testset "complete ordered pentagon generators and gauges" begin
    for level in 1:4
        labels, N, Nc = a1_ring(level)
        @test Solve.Verify.verify_based_ring(labels, "0", N)[1] == :PROVED
        keys = Solve.pentagon_keys(labels, "0", Nc)
        for fixed in (Int[], Solve.m1_gauge_fixed_keys(keys, labels, "0", Nc),
                       Solve.gauge_fixed_keys(keys, labels, "0", Nc))
            sparse = Solve.pentagon_presolve_system(labels, "0", Nc, keys, fixed)
            _, _, _, native = Solve.pentagon_system(labels, "0", Nc, keys, fixed)
            @test sparse == native_sparse.(native)
            if level <= 2
                @test P.presolve_sparse_fixedpoint(
                    deepcopy(sparse), length(keys); units = Solve.m1_unit_keys(keys)) ==
                      P.presolve_sparse_fixedpoint(
                    native_sparse.(native), length(keys); units = Solve.m1_unit_keys(keys))
            end
        end
    end
    labels = ["unit"]
    @test isempty(Solve.pentagon_presolve_system(
        labels, "unit", (a,b,c)->true, NTuple{6,String}[], Int[]))
end

@testset "actual presolve caller and independent complete-category check" begin
    labels = ["1", "t"]
    N = Dict(("1","1","1")=>1, ("1","t","t")=>1,
             ("t","1","t")=>1, ("t","t","1")=>1, ("t","t","t")=>1)
    Nc(a,b,c) = haskey(N, (a,b,c))
    withenv("AUTOTQFT_PENTAGON_ENGINE"=>"singular",
            "AUTOTQFT_C4_GAUGE_BASIS"=>"default",
            "AUTOTQFT_C4_GAUGE_COMPLEMENT"=>nothing,
            "AUTOTQFT_C4_CERTIFICATE_FIRST"=>"0",
            "AUTOTQFT_C4_TORIC_FULL_DETERMINANT"=>"0",
            "AUTOTQFT_C4_EXACT_GB"=>"std",
            "AUTOTQFT_PRESOLVE_STATS_ONLY"=>nothing) do
        plain = withenv("AUTOTQFT_PENTAGON_PRESOLVE"=>nothing) do
            Solve.solve_pentagon(labels, "1", Nc)
        end
        reduced = withenv("AUTOTQFT_PENTAGON_PRESOLVE"=>"1") do
            Solve.solve_pentagon(labels, "1", Nc)
        end
        @test plain isa Solve.PentagonSolved
        @test reduced isa Solve.PentagonSolved
        @test Set(plain.solutions) == Set(reduced.solutions)
        mktempdir() do directory
            for (i, F) in enumerate(reduced.solutions)
                path = joinpath(directory, "category_$i.json")
                Solve.emit_spec(labels, "1", N, F, path)
                @test Solve.Verify.verify_fusion_category(path)[1] == :PROVED
            end
        end
    end
end
