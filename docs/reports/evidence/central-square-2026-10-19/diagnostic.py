"""Finite-field diagnostic for one retained central rho tensor square.

Research only: no category verdict, characteristic-zero splitting, or new
constructor. Inputs are the original coefficient home, source and solution.
The original full NF and complete half-braiding checks remain prerequisites.
Rows are input fusion paths, with left = F * right. For X=Y=rho,
c_(X tensor Y),rho = F (id_X tensor c_Y) F^-1 (c_X tensor id_Y) F.
The two middle crossings have identical matrices in this particular square.
"""

import argparse
import json
import resource
import signal
import time
from pathlib import Path

from flint import nmod_mat, nmod_poly
from sympy import isprime


N = 17


def key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def evaluate(value, generators, prime):
    if not generators:
        a, b = map(int, value.split("/"))
        return a * pow(b, -1, prime) % prime
    result = 0
    for coefficient in reversed(value):
        result = (result * generators[-1]
                  + evaluate(coefficient, generators[:-1], prime)) % prime
    return result


def specialization(home, start):
    """Choose a small unramified split place; never numerical root matching."""
    for prime in range(start + (1 - start) % 204, start + 100000, 204):
        if not isprime(prime):
            continue
        options = [[]]
        for field in home["fields"]:
            next_options = []
            for generators in options:
                polynomial = nmod_poly([
                    evaluate(c, generators, prime) for c in field["polynomial"]
                ], prime)
                if polynomial.gcd(polynomial.derivative()).degree() != 0:
                    continue
                roots = polynomial.roots()
                next_options.extend(generators + [int(root)] for root, m in roots if m == 1)
            options = next_options
        for generators in options:
            # The extra square root only fixes an isomorphic binary gauge.
            roots = nmod_poly([-generators[1], 0, 1], prime).roots()
            if roots:
                sqrt_d = int(roots[0][0])
                check_place(home, prime, generators, sqrt_d)
                return prime, generators, sqrt_d
    raise RuntimeError("no admissible split place in this diagnostic search window")


def check_place(home, prime, generators, sqrt_d):
    """A homomorphism on the localized coefficient presentation, not Q itself."""
    assert isprime(prime) and len(generators) == len(home["fields"])
    for i, field in enumerate(home["fields"]):
        polynomial = nmod_poly([evaluate(c, generators[:i], prime)
                                for c in field["polynomial"]], prime)
        assert polynomial.degree() == len(field["polynomial"])-1
        assert polynomial(generators[i]) == 0 and polynomial.derivative()(generators[i]) != 0
    # Check every coordinate denominator, not just the atoms selected below.
    for _, coordinates in home["values"]:
        evaluate(coordinates, generators, prime)
    assert sqrt_d*sqrt_d % prime == generators[1] and sqrt_d % prime


def constants(home, source, solution, start):
    assert home["fields"] == solution["coefficient_fields"]
    assert source["order"] == source["multiplicity"] == N
    assert source["pairing_parameter"] == 1
    p, generators, sqrt_d = specialization(home, start)
    values = {key(raw): coordinates for raw, coordinates in home["values"]}

    def image(raw):
        if "rat" in raw:
            a, b = raw["rat"]
            return int(a) * pow(int(b), -1, p) % p
        return evaluate(values[key(raw)], generators, p)

    z = pow(image(source["a"][1]), 15, p)
    c, r = image(source["c"]), image(solution["r_literal"])
    d = generators[1]
    assert pow(z, N, p) == 1 and z != 1
    assert pow(c, 3, p) == 1 and c != 1 and c == r
    assert (d*d-N*d-N) % p == 0 and sqrt_d*sqrt_d % p == d
    Z = lambda k: pow(z, k % N, p)
    sn = sum(Z(9*g*g) for g in range(N)) % p
    assert sn*sn % p == N
    b = [image(v) for v in source["b"]]
    bars = [b[0]] + [pow(N*v, -1, p) for v in b[1:]]
    assert all(image(source["a"][g]) == Z(8*g*g) for g in range(N))
    assert b[0] == -pow(d, -1, p) % p
    x = [evaluate(v, generators, p) for v in solution["x"]]
    assert len(x) == N and all(x)
    # Check the complete previously derived residual system after mapping.
    y = [x[w]*Z(-w-8*w*w) % p for w in range(N)]
    W = [sum(bars[l]*Z(9*l*l+h*l) for l in range(N)) % p for h in range(N)]
    residuals = [(r*r-sn*pow(d, -1, p)-Z(8)*pow(c, -1, p)*sum(y)) % p]
    residuals += [(r*x[j]*Z(8*j*j-j)-Z(-8)*pow(d, -1, p)
                   - sum(y[w]*bars[(j-w) % N] for w in range(N))) % p
                  for j in range(N)]
    residuals += [(x[i]*x[j]*Z(8+i*j-i-j)*W[(-i-j) % N]
                   - sum(y[w]*bars[(i-w) % N]*bars[(j-w) % N] for w in range(N))
                   - Z(-8)*pow(sn*d*c, -1, p)) % p for i in range(N) for j in range(N)]
    assert len(residuals) == 307 and not any(residuals)
    return p, generators, sqrt_d, z, c, d, sn, bars, x


def nullspace(rows, columns, prime):
    if not rows:
        return [[int(i == j) for i in range(columns)] for j in range(columns)]
    matrix = nmod_mat(rows, prime)
    vectors, count = matrix.nullspace()
    return [[int(vectors[i, j]) for i in range(columns)] for j in range(count)]


def commutant(matrices, size, prime):
    rows = []
    for matrix in matrices:
        for i in range(size):
            for j in range(size):
                row = [0] * (size*size)
                for k in range(size):
                    row[i*size+k] += int(matrix[k, j])
                    row[k*size+j] -= int(matrix[i, k])
                if any(v % prime for v in row):
                    rows.append(row)
    basis = nullspace(rows, size*size, prime)
    return [nmod_mat(size, size, vector, prime) for vector in basis]


def square_crossing(associator, crossing):
    return associator * crossing * associator.inv() * crossing * associator


def group_crossings(prime, z):
    """All invertible test objects, checked in their actual path order."""
    Z = lambda k: pow(z, k % N, prime)
    unit = nmod_mat([[int(i == j) for j in range(N)] for i in range(N)], prime)
    checked = 0
    for g in range(N):
        A, B, C = (nmod_mat(N, N, prime) for _ in range(3))
        for i in range(N):
            for j in range(N):
                # F_(rho,rho,g)^rho, F_(rho,g,rho)^rho, F_(g,rho,rho)^rho.
                A[i, j] = Z(-8*g*g+g*j) if i == (j+g) % N else 0
                B[i, j] = int(j == (i-g) % N)
                C[i, j] = Z(-i*g) if i == j else 0
        q = Z(9*g*g)
        E = q*q*(A*B.inv()*C)
        assert E == q*unit
        # Every other target has a one-dimensional channel: scalars commute.
        for h in range(N):
            assert q*q*pow(Z(g*h), -1, prime) % prime == Z(g*g-g*h)
        checked += N*N+N
    return checked


def rho_endomorphism(scalars, matrix, prime, *, outer_copy=False):
    """Act on an inner/outer binary-copy index, not a spatial tensor position.

    Both tree orders list the inner-copy index first. An underlying square
    endomorphism therefore uses matrix tensor I in BOTH tree bases. Crossing
    rho over the square instead acts on the outer index: I tensor matrix.
    """
    out = nmod_mat(N+N*N, N+N*N, prime)
    for g, scalar in enumerate(scalars):
        out[g, g] = scalar
    for a in range(N):
        for aa in range(N):
            for b in range(N):
                if outer_copy:
                    out[N+b*N+a, N+b*N+aa] = matrix[a, aa]
                else:
                    out[N+a*N+b, N+aa*N+b] = matrix[a, aa]
    return out


def right_partial_trace(group_outputs, rho_output, dimension, prime):
    """Dimension-weighted trace over the last rho, in the left-tree basis.

    This is the semisimple spherical trace formula, not an ordinary matrix
    trace. Its categorical use assumes the original positive spherical gauge.
    """
    scalars = [dimension*int(rho_output[g, g]) % prime for g in range(N)]
    matrix = nmod_mat(N, N, prime)
    for a in range(N):
        for aa in range(N):
            matrix[a, aa] = (
                pow(dimension, -1, prime)*sum(int(H[a, aa]) for H in group_outputs)
                + sum(int(rho_output[N+a*N+b, N+aa*N+b]) for b in range(N))
            ) % prime
    return scalars, matrix


def generated_algebra(generators, prime):
    """Small modular algebra only; retain independent words, not all powers."""
    unit = ([1]*N, nmod_mat([[int(i == j) for j in range(N)] for i in range(N)], prime))
    basis, rows, words = [unit], [[1]*N+sum(unit[1].tolist(), [])], [""]
    cursor = 0
    while cursor < len(basis):
        scalars, matrix = basis[cursor]
        for name, (s, m) in generators:
            result = ([a*b % prime for a, b in zip(scalars, s)], matrix*m)
            row = result[0]+sum(result[1].tolist(), [])
            if nmod_mat(rows+[row], prime).rank() > len(rows):
                basis.append(result)
                rows.append(row)
                words.append(words[cursor]+name)
        cursor += 1
    return basis, words


def independence_minor(rows, prime):
    """Retain a small nonzero minor witnessing this row family's independence."""
    matrix = nmod_mat(rows, prime)
    reduced, rank = matrix.rref()
    assert rank == len(rows)
    columns = [next(j for j in range(reduced.ncols()) if reduced[i, j])
               for i in range(rank)]
    determinant = int(nmod_mat([[int(matrix[i, j]) for j in columns]
                               for i in range(rank)], prime).det())
    assert determinant
    return {"columns": columns, "determinant": determinant}


def spectral_certificate(scalars, matrix, prime):
    """Finite-place certificates, not lifted equalities or original projectors.

    Distinct powers give a characteristic-zero LOWER bound. A squarefree
    characteristic polynomial prevents distinct integral roots colliding at
    this place, but does not by itself turn a modular root into an exact root.
    """
    size = matrix.nrows()
    assert size == matrix.ncols() and size > 0
    charpoly = matrix.charpoly()
    annihilator = matrix.minpoly()
    for value in scalars:
        if annihilator(value):
            annihilator *= nmod_poly([-value, 1], prime)
    power = nmod_mat([[int(i == j) for j in range(size)] for i in range(size)], prime)
    scalar_power = [1]*len(scalars)
    rows = []
    for _ in range(annihilator.degree()):
        rows.append(scalar_power+list(map(int, sum(power.tolist(), []))))
        scalar_power = [a*b % prime for a, b in zip(scalar_power, scalars)]
        power *= matrix
    # Independently verify the reported recurrence on every actual block.
    coefficients = list(map(int, annihilator.coeffs()))
    residual = [a+sum(coefficients[i]*rows[i][j] for i in range(len(rows)))
                for j, a in enumerate(scalar_power+list(map(int, sum(power.tolist(), []))))]
    assert not any(a % prime for a in residual)
    classes = [[i for i, v in enumerate(scalars) if v == value]
               for value in dict.fromkeys(scalars)]
    discriminant = int(annihilator.discriminant())
    blocks = None
    if discriminant:
        # CRT projectors are checked only in this finite-place algebra. An
        # irreducible factor of degree>1 is NOT a single complex simple object.
        projectors, blocks = [], []
        zero = nmod_mat(size, size, prime)
        for factor, exponent in annihilator.factor()[1]:
            assert exponent == 1
            quotient = annihilator//factor
            gcd, inverse, _ = quotient.xgcd(factor)
            assert gcd == 1
            polynomial = quotient*inverse % annihilator
            coordinates = [sum(int(coefficient)*rows[i][j]
                               for i, coefficient in enumerate(polynomial.coeffs())) % prime
                           for j in range(len(rows[0]))]
            s = coordinates[:len(scalars)]
            m = nmod_mat(size, size, coordinates[len(scalars):], prime)
            assert all(value in (0, 1) for value in s) and m*m == m
            assert all(not any(a*b for a, b in zip(s, t)) and m*n == zero and n*m == zero
                       for t, n in projectors)
            projectors.append((s, m))
            blocks.append({"factor_degree": factor.degree(),
                           "scalar_indices": [i for i, value in enumerate(s) if value],
                           "rho_rank": m.rank()})
        assert all(sum(s[i] for s, _ in projectors) % prime == 1 for i in range(len(scalars)))
        assert sum((m for _, m in projectors), zero) == nmod_mat(
            [[int(i == j) for j in range(size)] for i in range(size)], prime)
    return {"power_dimension": len(rows),
            "power_minor": independence_minor(rows, prime),
            "rho_characteristic_polynomial": list(map(int, charpoly.coeffs())),
            "rho_discriminant": int(charpoly.discriminant()),
            "rho_factor_degrees": sorted([factor.degree(), exponent]
                                         for factor, exponent in charpoly.factor()[1]),
            "group_values": scalars,
            "group_value_classes": classes,
            "rho_polynomial_at_group_values": [int(charpoly(v)) for v in scalars],
            "annihilating_polynomial": coefficients,
            "annihilator_discriminant": discriminant,
            "finite_field_projector_blocks": blocks}


def rho_associator(prime, z, c, d, sn, bars, sqrt_d):
    """The original rho/rho/rho block; both square-root signs are explicit."""
    Z = lambda k: pow(z, k % N, prime)
    F = nmod_mat(N+N*N, N+N*N, prime)
    for g in range(N):
        for h in range(N):
            F[g, h] = pow(d, -1, prime)*Z(-g*h) % prime
        for j in range(N):
            for k in range(N):
                F[g, N+j*N+k] = pow(sn*sqrt_d*c, -1, prime)*Z(-j*k+k*g) % prime
    for i in range(N):
        for j in range(N):
            row = N+i*N+j
            F[row, (-i-j) % N] = pow(sqrt_d, -1, prime)*Z(-8*j*j) % prime
            for k in range(N):
                col = N+k*N+(i+j) % N
                F[row, col] = bars[(k-j) % N]*Z(-8*j*j-k*(i+j)) % prime
    return F


def average(scalars, matrix, outputs, rho_crossing, rho_inverse, dimension, prime):
    """Mueger's spherical conditional expectation, in this fixed source gauge.

    All 17 invertible test objects conjugate the underlying endomorphism
    trivially. The noninvertible contribution uses its complete half-braiding.
    """
    right = rho_endomorphism(scalars, matrix, prime)
    groups = [E*matrix*E.inv() for E in outputs]
    s, m = right_partial_trace(groups, rho_crossing*right*rho_inverse, dimension, prime)
    scale = pow((N+dimension*dimension) % prime, -1, prime)
    return ([scale*(N*a+dimension*b) % prime for a, b in zip(scalars, s)],
            scale*(N*matrix+dimension*m))


def run(home, source, solution, start, event):
    p, generators, sqrt_d, z, c, d, sn, bars, x = constants(home, source, solution, start)
    Z = lambda k: pow(z, k % N, p)
    event("specialized", prime=p, generators=generators, complete_residuals=307)
    group_entries = group_crossings(p, z)
    crossing = nmod_mat([[x[j]*Z(8+9*i*i-(i+1)*j) % p
                         for j in range(N)] for i in range(N)], p)
    assert crossing.det()
    outputs = []
    for g in range(N):
        F = nmod_mat([[c*pow(sn, -1, p)*Z(8*j*j-i*(g+j)) % p
                       for j in range(N)] for i in range(N)], p)
        outputs.append(square_crossing(F, crossing))
    basis = commutant(outputs, N, p)
    event("invertible_outputs", output_blocks=N, commutant_dimension=len(basis))

    size = N+N*N
    F = rho_associator(p, z, c, d, sn, bars, sqrt_d)
    assert F.det()
    crossing_sum = rho_endomorphism([c*Z(8*g*g) % p for g in range(N)], crossing, p)
    E = square_crossing(F, crossing_sum)
    event("rho_output_crossing", dimension=size)
    assert crossing_sum*E == E*crossing_sum
    assert all(crossing*Q == Q*crossing for Q in outputs)
    # Restrict End(rho^2) by the complete invertible-output commutant first.
    zero = nmod_mat(N, N, p)
    end_basis = [rho_endomorphism([int(g == h) for g in range(N)], zero, p)
                 for h in range(N)]
    end_basis += [rho_endomorphism([0]*N, matrix, p) for matrix in basis]
    differences = [T*E-E*T for T in end_basis]
    # Stream small blocks of equations, retaining only the current nullspace.
    remaining = nmod_mat([[int(i == j) for j in range(len(end_basis))]
                          for i in range(len(end_basis))], p)
    checked = 0
    for begin in range(0, size*size, 1024):
        positions = range(begin, min(begin+1024, size*size))
        rows = [[int(D[k//size, k % size]) for D in differences] for k in positions]
        projected = nmod_mat(rows, p)*remaining
        small, count = projected.nullspace()
        reduced = nmod_mat([[int(small[i, j]) for j in range(count)]
                           for i in range(small.nrows())], p)
        remaining = remaining*reduced
        checked += len(rows)
    event("rho_output_commutant", equations=checked, dimension=remaining.ncols())
    assert remaining.ncols() > 0  # The identity must survive every intertwiner.
    identity = nmod_mat([[int(i == j) for j in range(size)] for i in range(size)], p)
    assert identity*E == E*identity
    # Inspect original underlying blocks of each modular endomorphism.
    qualified = []
    for j in range(remaining.ncols()):
        scalars = [int(remaining[g, j]) for g in range(N)]
        matrix = nmod_mat(N, N, p)
        for i, B in enumerate(basis):
            matrix += remaining[N+i, j]*B
        assert all(matrix*Q == Q*matrix for Q in outputs)
        T = rho_endomorphism(scalars, matrix, p)
        assert T*E == E*T
        qualified.append((scalars, matrix))
    commutative = all(A*B == B*A for _, A in qualified for _, B in qualified)
    # Self-braiding is a central endomorphism. Independent powers give a lower
    # bound in characteristic zero whenever their reductions are independent.
    power = nmod_mat([[int(i == j) for j in range(N)] for i in range(N)], p)
    scalars = [1]*N
    rows = []
    ranks = []
    for exponent in range(remaining.ncols()+1):
        rows.append(scalars + [int(v) for row in power.tolist() for v in row])
        ranks.append(nmod_mat(rows, p).rank())
        power = power*crossing
        scalars = [scalars[g]*c*Z(8*g*g) % p for g in range(N)]
    event("self_braiding_powers", ranks=ranks, commutative=commutative)
    braiding_polynomial = crossing.charpoly()
    paired_roots = {"group_representatives": list(range(9)),
                   "values": [c*Z(8*g*g) % p for g in range(9)]}
    paired_roots["polynomial_values"] = [int(braiding_polynomial(v)) for v in paired_roots["values"]]
    paired_roots["derivative_values"] = [int(braiding_polynomial.derivative()(v)) for v in paired_roots["values"]]
    paired_roots["leading_minor_determinants"] = [
        int(nmod_mat([[int(crossing[i,j])-int(i == j)*value for j in range(N-1)]
                      for i in range(N-1)], p).det()) for value in paired_roots["values"]]
    event("paired_braiding_roots", **paired_roots)
    # Cross X through the direct sum underlying X^2. Here the internal copy
    # index is unchanged: I_N tensor crossing, unlike crossing tensor I_N.
    reverse = rho_endomorphism([Z(9*g*g) for g in range(N)], crossing, p, outer_copy=True)
    monodromy_groups = [c*Z(8*g*g)*Q for g, Q in enumerate(outputs)]
    loop = right_partial_trace(monodromy_groups, E*reverse, d, p)
    loop_sum = rho_endomorphism(*loop, p)
    assert loop_sum*E == E*loop_sum
    assert all(loop[1]*Q == Q*loop[1] for Q in outputs)
    assert loop[1]*crossing == crossing*loop[1]
    generated, words = generated_algebra([
        ("B", ([c*Z(8*g*g) % p for g in range(N)], crossing)), ("L", loop)
    ], p)
    assert len(generated) <= remaining.ncols()
    event("monodromy_partial_trace", generated_dimension=len(generated), independent_words=words)
    inverse = E.inv()
    averaged = []
    for g in range(N):
        result = average([int(h == g) for h in range(N)], zero, outputs, E, inverse, d, p)
        T = rho_endomorphism(*result, p)
        assert T*E == E*T
        assert all(result[1]*Q == Q*result[1] for Q in outputs)
        averaged.append((f"P{g}", result))
    generators_for_square = [("B", ([c*Z(8*g*g) % p for g in range(N)], crossing))]+averaged
    averaged_basis, averaged_words = generated_algebra(generators_for_square, p)
    assert len(averaged_basis) <= remaining.ncols()
    event("averaged_group_projections", generated_dimension=len(averaged_basis), independent_words=averaged_words)
    group_average_dimension = len(averaged_basis)
    # A single selected matrix unit probes the genuine multiplicity space.
    unit = nmod_mat(N, N, p)
    unit[0, 0] = 1
    result = average([0]*N, unit, outputs, E, inverse, d, p)
    T = rho_endomorphism(*result, p)
    assert T*E == E*T
    assert all(result[1]*Q == Q*result[1] for Q in outputs)
    # Do the group projections actually need to be retained as generators?
    averaged_basis, averaged_words = generated_algebra([generators_for_square[0], ("U", result)], p)
    assert len(averaged_basis) <= remaining.ncols()
    event("averaged_matrix_unit", unit=[0, 0], generated_dimension=len(averaged_basis), independent_words=averaged_words)
    minor = independence_minor([s+sum(m.tolist(), []) for s, m in averaged_basis], p)
    event("independent_word_minor", **minor)
    # One preselected combination, not an unbounded coefficient search. If
    # it does not separate this algebra, retain that finite negative result.
    spectral = spectral_certificate(
        [(c*Z(8*g*g)+result[0][g]) % p for g in range(N)], crossing+result[1], p)
    assert spectral["power_dimension"] <= remaining.ncols()
    event("braiding_plus_average_spectrum", **spectral)
    # Substitute every generated basis element back, including P(P(t))=P(t).
    for s, m in averaged_basis:
        T = rho_endomorphism(s, m, p)
        assert T*E == E*T and all(m*Q == Q*m for Q in outputs)
        assert average(s, m, outputs, E, inverse, d, p) == (s, m)
    trace = lambda s, m: (sum(s)+d*sum(int(m[i, i]) for i in range(N))) % p
    assert trace(*result) == d
    # The only extra radical is sqrt(d). In the original block pattern its
    # sign change is S F S, S=diag(+I_N,-I_(N^2)). Tensor endomorphisms commute
    # with S, and the partial trace uses only its diagonal-sign blocks.
    small_identity = nmod_mat([[int(i == j) for j in range(N)] for i in range(N)], p)
    sign = rho_endomorphism([1]*N, -small_identity, p)
    flipped = rho_associator(p, z, c, d, sn, bars, -sqrt_d)
    assert flipped == sign*F*sign
    assert crossing_sum*sign == sign*crossing_sum
    flipped_E = square_crossing(flipped, crossing_sum)
    assert flipped_E == sign*E*sign
    assert average([0]*N, unit, outputs, flipped_E, flipped_E.inv(), d, p) == result
    event("square_root_gauge", sign_covariance=True, averaged_generator_unchanged=True)
    # The initial wrong tensor-position interpretation must fail, even though
    # it happens to agree on the scalar/group-only projection controls.
    groups = [Q*unit*Q.inv() for Q in outputs]
    bad_s, bad_m = right_partial_trace(groups, E*rho_endomorphism([0]*N, unit, p, outer_copy=True)*inverse, d, p)
    scale = pow((N+d*d) % p, -1, p)
    bad = rho_endomorphism([scale*d*s % p for s in bad_s], scale*(N*unit+d*bad_m), p)
    assert bad*E != E*bad
    event("averaging_controls", fixed_basis=len(averaged_basis), trace_preserved=True, wrong_copy_rejected=True)
    return {"status": "finite_field_diagnostic_only", "prime": p,
            "field_generators": generators, "sqrt_dimension": sqrt_d,
            "source_residuals": 307, "invertible_output_blocks": N,
            "invertible_test_object_entries": group_entries,
            "rho_output_dimension": size, "rho_output_equations": checked,
            "initial_end_dimension": N+N*N,
            "after_invertible_outputs": N+len(basis),
            "selected_commutant_dimension": remaining.ncols(),
            "commutative_at_this_place": commutative,
            "self_braiding_power_ranks": ranks,
            "paired_braiding_roots": paired_roots,
            "braiding_and_loop_dimension": len(generated),
            "braiding_and_loop_words": words,
            "braiding_and_averaging_dimension": len(averaged_basis),
            "braiding_and_averaging_words": averaged_words,
            "independent_word_minor": minor,
            "braiding_plus_average_spectrum": spectral,
            "square_root_sign_invariant_generator": True,
            "braiding_and_group_averaging_dimension": group_average_dimension,
            "averaged_matrix_units": [[0, 0]],
            "averaging_fixed_basis_count": len(averaged_basis),
            "averaging_trace_preserved": True,
            "wrong_copy_control": "rejected_by_complete_intertwiner_equations",
            "scope": "Finite-field tensor-square intertwiner calculation for all simple test objects under the retained original-source formulas. Not a characteristic-zero splitting, complete center, category or novelty proof."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("solution", type=Path)
    parser.add_argument("--start", type=int, default=1000000)
    args = parser.parse_args()
    signal.alarm(60)  # Finite diagnostic allowance, never a scientific verdict.
    started = time.monotonic()

    def event(phase, **values):
        print(json.dumps({"phase": phase, "elapsed_seconds": time.monotonic()-started,
                          **values}), flush=True)

    # Reopen the original complete proof read-only through its existing owner.
    from autotqft.evidence import category as CATEGORY
    proof = CATEGORY.reopen_receipt_archive(args.parent)
    assert proof.receipt["body"]["outcome"] == "PROVED"
    home = json.loads((args.parent/"9746ca0cee632f45f9bb41c13d72c80a53aa3e2aa21b93a01a96f0dda0dd0b64.bin").read_bytes())
    source = json.loads((args.parent/"00f832ac9c3c73b2f3a624b9cd26d23af0def509fcd9d86aff7ac0e998754294.bin").read_bytes())["body"]
    solution = json.loads(args.solution.read_bytes())
    result = run(home, source, solution, args.start, event)
    result["elapsed_seconds"] = time.monotonic()-started
    result["maxrss_platform_units"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # JSON receives Python ints, not FLINT scalar objects.
    print("RESULT", json.dumps(result, default=int), flush=True)


if __name__ == "__main__":
    main()
