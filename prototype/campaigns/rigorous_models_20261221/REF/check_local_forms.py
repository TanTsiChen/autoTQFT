"""One clean hexagon. Test only the A45 and A55 quadratic forms by integer arithmetic.

No imports from A, row-span tests, clock spectra or gap-constant calculations.
The input coefficients are in Z[t], t positive and t^4 = 1 - t^2.
"""
from itertools import product
from math import gcd, lcm


ZERO = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
T = (0, 1, 0, 0)
T2 = (0, 0, 1, 0)
D = (3, 0, 1, 0)  # 1 + d^2
SCORES = ((6, 6, 0), (-5, -5, -5), (-4, -4, 1),
          (-5, -5, -5), (-1, -1, 0), (11, 11, 11))


def add(x, y):
    return tuple(a+b for a, b in zip(x, y))


def scale(n, x):
    return tuple(n*a for a in x)


def mul(x, y):
    z = [0]*7
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            z[i+j] += a*b
    for k in (6, 5, 4):
        z[k-4] += z[k]
        z[k-2] -= z[k]
    return tuple(z[:4])


def sign(n):
    return (n > 0) - (n < 0)


def even_sign(a, b):
    # 2(a+b t^2) = (2a-b) + b sqrt(5)
    p = 2*a-b
    if p*b >= 0:
        return sign(p+b)
    return sign(p)*sign(p*p-5*b*b)


def field_sign(x):
    # Separate x = A + t B, with A and B even. Opposite signs
    # are resolved by comparing A^2 with t^2 B^2 in Q(sqrt(5)).
    a, b, c, d = x
    sa, sb = even_sign(a, c), even_sign(b, d)
    if sa*sb >= 0:
        return sa or sb
    u, _, v, _ = mul(x, (a, -b, c, -d))
    return sa*even_sign(u, v)


def positive_semidefinite(matrix):
    # Eliminate a positive diagonal with a scaled Schur complement.
    # A matrix with vanishing diagonal must be zero to pass.
    while matrix:
        signs = [field_sign(row[i]) for i, row in enumerate(matrix)]
        if -1 in signs:
            return False
        if 1 not in signs:
            return all(x == ZERO for row in matrix for x in row)
        i = signs.index(1)
        keep = [j for j in range(len(matrix)) if j != i]
        matrix = [[add(mul(matrix[i][i], matrix[j][k]),
                       scale(-1, mul(matrix[j][i], matrix[i][k])))
                   for k in keep] for j in keep]
        # A positive common integer factor has no effect on the test.
        factor = gcd(*(a for row in matrix for x in row for a in x))
        if factor > 1:
            matrix = [[tuple(a//factor for a in x) for x in row] for row in matrix]
    return True


def image_row(a, b):
    # Propagate this single *input* word forward through the four extended
    # recouplings and contract with the eight unnormalized terminal vectors.
    active = [(b, ONE)]
    for j in range(4):
        updated = []
        for w, coeff in active:
            pair = (w[5], a[j+1])
            other = (w[j-1] if j else a[0], w[j+1])
            flip = w[:j] + (1-w[j],) + w[j+1:]
            if pair == other == (1, 1):
                updated.append((w, mul(coeff, scale((-1)**w[j], T2))))
                updated.append((flip, mul(coeff, T)))
            elif pair != (1, 1) and other[0] != other[1]:
                updated.append((flip, coeff))
            else:
                updated.append((w, coeff))
        active = updated
    digon = ((ONE, ZERO, ZERO, (1, 0, 1, 0)),
             (ZERO, ONE, ONE, (0, 1, 0, 1)))[a[5]]
    row = [ZERO]*8
    for w, coeff in active:
        if w[3] == a[5]:
            key = 4*w[0]+2*w[1]+w[2]
            row[key] = add(row[key], mul(coeff, digon[2*w[4]+w[5]]))
    return row


def violation_columns(a, b):
    # Rotate each local tuple back to corner 0 or 1 before reading its column.
    columns = {}
    for j in range(6):
        triple = (a[j], b[j], b[j-1])
        if sum(triple) == 1:
            for _ in range(j//2):
                triple = triple[-1:] + triple[:-1]
            columns[j] = triple.index(1)
    return columns


def check_face(a):
    terms = []
    for b in product((0, 1), repeat=6):
        cols = violation_columns(a, b)
        if not cols:
            continue
        odd = any(j % 2 for j in cols)
        from_zero = any(j % 2 == 0 and slot != 2 for j, slot in cols.items())
        forbidden = odd or from_zero
        # k times supplied indicator minus target outside supplied set.
        first = int(odd) - int(cols.get(0) in (0, 1) and not odd)
        second = 3*int(forbidden) - int(2 in cols and not forbidden)
        score = sum(SCORES[j][slot] for j, slot in cols.items())
        if score > 18:
            raise ArithmeticError("Score exceeds one")
        # Score-one words violate corner 5. They are omitted under the
        # supplied corner-5 rule, as in the Schur test of (8).
        terms.append((image_row(a, b), first, second, 18-score))
    denom = lcm(*(d for _, _, _, d in terms if d))
    forms = [[[ZERO]*8 for _ in range(8)] for _ in range(3)]
    for i in range(8):
        forms[2][i][i] = scale(denom, D)
    for row, first, second, d in terms:
        weights = (first, second, -18*(denom//d) if d else 0)
        entries = [(i, x) for i, x in enumerate(row) if x != ZERO]
        for i, x in entries:
            for j, y in entries:
                xy = mul(x, y)
                for m, n in zip(forms, weights):
                    m[i][j] = add(m[i][j], scale(n, xy))
    for name, matrix in zip(("A45 first", "A45 second", "A55"), forms):
        if not positive_semidefinite(matrix):
            raise ArithmeticError((a, name))


if __name__ == "__main__":
    for exterior in product((0, 1), repeat=6):
        check_face(exterior)
    print("One face, all 64 exterior blocks. Both A45 forms and the A55 form are PSD.")
