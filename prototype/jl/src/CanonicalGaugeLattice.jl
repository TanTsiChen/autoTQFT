module CanonicalGaugeLattice

import Nemo

export scalar_coordinates, scalar_gauge_matrix, JOINT_GAUGE_RULESET

const CANONICALIZATION = "autotqft-saturated-row-hnf@v1"
const JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"

"""Complete non-unit scalar F/R coordinate universes of a supplied N.

The caller owns based-ring/category validity and the scalar profile. Unit-leg
coordinates are implicit strict identities; no permitted non-unit coordinate
is omitted. Quotient/replay callers compare this universe with supplied keys.
"""
function scalar_coordinates(labels, unit, Nd)
    nonunit = [label for label in labels if label != unit]
    multiplicity(a, b, c) = get(Nd, (a, b, c), 0)
    fkeys = NTuple{6,String}[
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if multiplicity(a, b, e) > 0 &&
           multiplicity(e, c, d) > 0 &&
           multiplicity(b, c, f) > 0 &&
           multiplicity(a, f, d) > 0]
    rkeys = NTuple{3,String}[
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if multiplicity(a, b, c) > 0]
    fkeys, rkeys
end

"""Integer characters of the strict-unit scalar action on ordered F, then R.

F transforms by u_ab^e u_ec^d / (u_bc^f u_af^d), and R by u_ab^c/u_ba^c.
One compiler fixes their relative sign for identity, finite quotients and
refinement stabilizers. Empty rkeys selects F alone; this does not forget a
braiding or prove completeness/validity. Zero coordinate strata are handled
by each caller's full support-restricted lattice, not by dropping rows here.
"""
function scalar_gauge_matrix(fkeys, rkeys, labels, unit, multiplicity)
    nonunit = [label for label in labels if label != unit]
    vertices = [(a, b, c) for a in nonunit for b in nonunit for c in labels
                if multiplicity(a, b, c)]
    index = Dict(vertex => i for (i, vertex) in enumerate(vertices))
    matrix = Nemo.zero_matrix(Nemo.ZZ, length(fkeys) + length(rkeys), max(length(vertices), 1))
    for (row, (a, b, c, d, e, f)) in enumerate(fkeys)
        for (vertex, sign) in (((a, b, e), 1), ((e, c, d), 1),
                               ((b, c, f), -1), ((a, f, d), -1))
            haskey(index, vertex) && (matrix[row, index[vertex]] += sign)
        end
    end
    for (i, (a, b, c)) in enumerate(rkeys)
        row = length(fkeys) + i
        haskey(index, (a, b, c)) && (matrix[row, index[(a, b, c)]] += 1)
        haskey(index, (b, a, c)) && (matrix[row, index[(b, a, c)]] -= 1)
    end
    matrix
end

function _nonzero_row_hnf(matrix::Nemo.ZZMatrix)
    hnf = Nemo.hnf(matrix)
    rows = Int[
        row for row in 1:Nemo.nrows(hnf)
        if any(!iszero(hnf[row, column])
               for column in 1:Nemo.ncols(hnf))
    ]
    isempty(rows) &&
        return Nemo.zero_matrix(Nemo.ZZ, 0, Nemo.ncols(hnf))
    Nemo.matrix(
        Nemo.ZZ,
        length(rows),
        Nemo.ncols(hnf),
        [hnf[row, column]
         for row in rows
         for column in 1:Nemo.ncols(hnf)],
    )
end

"""Every pivot of a row-Hermite basis equals 1.

In row-Hermite form the entries above a pivot lie in `[0, pivot)`, so when
every pivot is 1 the basis restricted to its pivot columns is exactly the
identity matrix.  Any integer vector in the rational row span then has
coefficients equal to its own pivot coordinates, hence integer coefficients,
hence lies in the row lattice: the lattice is saturated.  This is the exact
saturation proof used before the Smith form, which remains the decision for
a basis with a pivot above 1.
"""
function _row_hnf_pivots_all_one(basis::Nemo.ZZMatrix)
    for row in 1:Nemo.nrows(basis)
        pivot = findfirst(
            column -> !iszero(basis[row, column]),
            1:Nemo.ncols(basis))
        pivot === nothing && return false
        isone(basis[row, pivot]) || return false
    end
    true
end

function _is_row_hnf(basis::Nemo.ZZMatrix)
    # FLINT permits trailing zero rows in HNF; a basis must have none.
    Nemo.is_hnf(basis) && (Nemo.nrows(basis) == 0 || any(
        !iszero(basis[Nemo.nrows(basis), column])
        for column in 1:Nemo.ncols(basis)))
end

function _validate_canonical_left_kernel_shape(
        exponent_matrix::Nemo.ZZMatrix,
        basis::Nemo.ZZMatrix)
    support_size = Nemo.nrows(exponent_matrix)
    Nemo.ncols(basis) == support_size ||
        error("gauge-character basis has the wrong ambient dimension")
    expected_rank =
        support_size - Nemo.rank(exponent_matrix)
    Nemo.nrows(basis) == expected_rank ||
        error("gauge-character basis has the wrong rank")
    expected_rank == 0 && return basis
    _is_row_hnf(basis) ||
        error("gauge-character basis is not canonical row-Hermite")
    basis * exponent_matrix ==
        Nemo.zero_matrix(
            Nemo.ZZ,
            expected_rank,
            Nemo.ncols(exponent_matrix)) ||
        error(
            "gauge-character basis does not annihilate " *
            "the exponent matrix")
    # Nonzero HNF rows have strictly increasing nonzero pivots. Their pivot
    # columns form an upper-triangular matrix with nonzero diagonal, proving
    # full row rank without a second exact rank computation.
    basis
end

"""Validate the unique saturated row-Hermite basis of the integer left kernel.

Containment, the full rational nullity, and saturation prove that the supplied
row lattice is exactly ``{ell in Z^rows(M) : ell*M = 0}``, not a finite-index
sublattice.  The explicit row-Hermite conditions then prove canonicality.
"""
function validate_canonical_saturated_left_kernel(
        exponent_matrix::Nemo.ZZMatrix,
        basis::Nemo.ZZMatrix)
    _validate_canonical_left_kernel_shape(exponent_matrix, basis)
    isempty(basis) && return basis
    _row_hnf_pivots_all_one(basis) && return basis
    smith = Nemo.snf(basis)
    all(
        abs(smith[index, index]) == 1
        for index in 1:Nemo.nrows(basis)) ||
        error(
            "gauge-character basis spans a nonsaturated sublattice")
    basis
end

"""Canonicalize and validate a supplied complete integer-kernel basis."""
function canonicalize_saturated_left_kernel(
        exponent_matrix::Nemo.ZZMatrix,
        candidate_basis::Nemo.ZZMatrix)
    Nemo.ncols(candidate_basis) == Nemo.nrows(exponent_matrix) ||
        error("candidate kernel basis has the wrong ambient dimension")
    canonical = _nonzero_row_hnf(candidate_basis)
    validate_canonical_saturated_left_kernel(
        exponent_matrix, canonical)
end

"""Compute the canonical saturated integer left kernel from the PID basis."""
function canonical_saturated_left_kernel(
        exponent_matrix::Nemo.ZZMatrix)
    # Over the PID ZZ, Nemo.kernel returns a basis of the integer kernel, not
    # a finite-index spanning set. Row-Hermite canonicalization applies only
    # unimodular basis changes, so the result remains saturated. Keep the
    # complete SNF-based validator above for arbitrary supplied bases and
    # independent replay; do not recompute that certificate immediately after
    # the pinned producer established saturation by construction.
    candidate = Nemo.kernel(exponent_matrix; side = :left)
    canonical = _nonzero_row_hnf(candidate)
    _validate_canonical_left_kernel_shape(exponent_matrix, canonical)
end

end
