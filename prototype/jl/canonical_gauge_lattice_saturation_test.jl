#!/usr/bin/env julia

# The exact saturation fast path of CanonicalGaugeLattice: a row-Hermite
# basis whose pivots are all 1 is saturated (its pivot columns carry the
# identity), so the Smith form is only consulted for a basis with a larger
# pivot.  Controls: the two criteria agree on random exponent matrices, a
# saturated basis with a pivot above 1 is still accepted through the Smith
# form, and an unsaturated candidate is still rejected.

import Nemo
import Random
using Test
include(joinpath(@__DIR__, "src", "CanonicalGaugeLattice.jl"))
using .CanonicalGaugeLattice

const CGL = CanonicalGaugeLattice

@testset "Nonzero row-Hermite bases imply full row rank" begin
    # Compare every small matrix with its complete native normal form, not a
    # digest or a few selected entries. Include empty shapes and trailing zeros.
    for rows in 0:3, columns in 0:3
        for entries in Iterators.product(ntuple(_ -> -1:1, rows * columns)...)
            basis = Nemo.matrix(Nemo.ZZ, rows, columns, collect(entries))
            canonical = basis == Nemo.hnf(basis)
            full_rank = Nemo.rank(basis) == rows
            @test CGL._is_row_hnf(basis) == (canonical && full_rank)
        end
    end
    for entries in Iterators.product(ntuple(_ -> -2:2, 6)...)
        basis = Nemo.matrix(Nemo.ZZ, 2, 3, collect(entries))
        @test CGL._is_row_hnf(basis) ==
            (basis == Nemo.hnf(basis) && Nemo.rank(basis) == 2)
    end
    # Each malformed basis has the correct expected nullity, so a preceding
    # dimension test cannot hide dependence, zero-row or HNF failures.
    exponent = Nemo.matrix(Nemo.ZZ, 3, 1, [0, 0, 1])
    for entries in (
            [1, 0, 0, 0, 0, 0], [1, 0, 0, 2, 0, 0],
            [0, 1, 0, 1, 0, 0], [-1, 0, 0, 0, 1, 0],
            [1, 1, 0, 0, 1, 0])
        basis = Nemo.matrix(Nemo.ZZ, 2, 3, entries)
        @test_throws ErrorException CGL.validate_canonical_saturated_left_kernel(exponent, basis)
    end
    # Canonical and independent, but not a kernel of this exponent matrix.
    @test_throws ErrorException CGL.validate_canonical_saturated_left_kernel(
        exponent, Nemo.matrix(Nemo.ZZ, 2, 3, [1, 0, 1, 0, 1, 0]))
    # Canonical and annihilating, but wrong rational nullity or finite index.
    @test_throws ErrorException CGL.validate_canonical_saturated_left_kernel(
        exponent, Nemo.matrix(Nemo.ZZ, 1, 3, [1, 0, 0]))
    @test_throws ErrorException CGL.validate_canonical_saturated_left_kernel(
        exponent, Nemo.matrix(Nemo.ZZ, 2, 3, [2, 0, 0, 0, 1, 0]))
end

function random_exponent_matrix(rng, rows, columns)
    Nemo.matrix(Nemo.ZZ, rows, columns, [rand(rng, -1:1) for _ in 1:(rows * columns)])
end

function smith_all_ones(basis)
    smith = Nemo.snf(basis)
    all(abs(smith[index, index]) == 1 for index in 1:Nemo.nrows(basis))
end

rng = Random.MersenneTwister(20260907)
agree = 0
fast = 0
for trial in 1:40
    exponent = random_exponent_matrix(rng, 6 + (trial % 5), 2 + (trial % 3))
    basis = CGL.canonical_saturated_left_kernel(exponent)
    Nemo.nrows(basis) == 0 && continue
    pivots_one = CGL._row_hnf_pivots_all_one(basis)
    pivots_one && (global fast += 1)
    # Theorem check: pivots all one implies a trivial Smith form.
    (!pivots_one || smith_all_ones(basis)) || error("pivot criterion disagrees with the Smith form on trial $trial")
    global agree += 1
end
agree >= 30 || error("too few random trials produced a kernel")

# A saturated lattice with a pivot above 1: rows (2, 1) annihilate M = [1; -2].
exponent = Nemo.matrix(Nemo.ZZ, 2, 1, [1, -2])
basis = CGL.canonical_saturated_left_kernel(exponent)
(Nemo.nrows(basis) == 1 && basis[1, 1] == 2 && basis[1, 2] == 1) || error("unexpected kernel of [1; -2]")
CGL._row_hnf_pivots_all_one(basis) && error("pivot 2 must not take the fast path")
CGL.validate_canonical_saturated_left_kernel(exponent, basis) === basis || error("saturated pivot-2 basis rejected")

# An unsaturated candidate (a row doubled) must still be rejected by the Smith form.
exponent = Nemo.matrix(Nemo.ZZ, 3, 1, [1, 1, -2])
basis = CGL.canonical_saturated_left_kernel(exponent)
Nemo.nrows(basis) == 2 || error("unexpected kernel rank for [1; 1; -2]")
doubled = Nemo.matrix(Nemo.ZZ, 2, 3, vcat([2 * basis[1, c] for c in 1:3], [basis[2, c] for c in 1:3]))
rejected = try
    CGL.validate_canonical_saturated_left_kernel(exponent, doubled)
    false
catch err
    occursin("nonsaturated", sprint(showerror, err)) || occursin("row-Hermite", sprint(showerror, err))
end
rejected || error("unsaturated candidate accepted")

println("canonical_gauge_lattice_saturation_test: PASS random_trials=$agree fast_path=$fast pivot_two_saturated=true doubled_row_rejected=true")
