"""Fast exact version of dimclass.py for many global dimensions D in a real quadratic field.
A fusion category C with FPdim(C)=D can violate the budget only through a tuple (M, r, g, u)
surviving filters (W), (A), (F), (U) (see dimclass.py).  Floats are used only to bound loop
ranges (with slack); every inclusion/exclusion decision is exact."""
import sympy as sp, math, json
from exact_lib import exact_sign

def quad_parts(D):
    D = sp.expand(D)
    a = sp.Rational(0); b = sp.Rational(0); c = None
    for term in sp.Add.make_args(D):
        coeff, rest = term.as_coeff_Mul()
        if rest == 1:
            a += coeff
        else:
            assert rest.is_Pow and rest.exp == sp.Rational(1, 2), rest
            if c is None: c = rest.base
            assert c == rest.base
            b += coeff
    return a, b, (c or 1)

def alg_int(a, b, c, g):
    # (a + b sqrt c)/g algebraic integer  <=> trace and norm integral (b != 0), or (a/g integer) if b == 0
    if b == 0:
        return (a / g).q == 1
    tr = 2 * a / g; nm = (a * a - c * b * b) / (g * g)
    return tr.q == 1 and nm.q == 1

def survivors(D):
    a, b, c = quad_parts(D)
    Df = float(sp.N(D, 30))
    gs = [g for g in range(1, int(Df) + 2) if alg_int(a, b, c, sp.Integer(g))]
    out = []
    M = 3
    while True:
        dMf = (M + math.sqrt(M * M + 4)) / 2
        if 1 + M * dMf > Df - 1 + 1e-9:
            break
        rlo = Df + 2 - M * M - M; rhi = Df - M * dMf
        for r in range(max(2, math.floor(rlo) - 1), math.floor(rhi) + 2):
            for g in gs:
                if g > r - 1:
                    break
                u = r - 1 - g
                dMg = (M + math.sqrt(M * M + 4 * g)) / 2
                if Df - r + 1 - (g + M * dMg) - u < -1e-6:
                    continue
                # exact confirmation of all inequalities
                dM = (M + sp.sqrt(M * M + 4)) / 2
                dMg_e = (M + sp.sqrt(M * M + 4 * g)) / 2
                if exact_sign(r - (D + 2 - M * M - M)) <= 0: continue
                if exact_sign(D - (r - 1) - (1 + M * dM)) < 0: continue
                if exact_sign(D - r + 1 - (g + M * dMg_e) - u) < 0: continue
                out.append((M, r, g, u))
        M += 1
    return out

cands = {}
def ng(n, m):
    d = (m + sp.sqrt(m * m + 4 * n)) / 2
    return sp.expand(2 * n + m * d)
for n in range(1, 31):
    cands[f"Z{n}+{n} (and any G+|G| with |G|={n})"] = ng(n, n)
cands["Z3+6"] = ng(3, 6)
cands["Z4xZ4+16"] = ng(16, 16)
cands["Z7xZ7+49"] = ng(49, 49)
cands["Z2+2 x Vec? (half-E6)"] = ng(2, 2)
for N in (3, 5, 7, 9, 11):
    d = (N + sp.sqrt(N * N + 4)) / 2
    cands[f"HI Z{N} class"] = sp.expand(N * (1 + d * d))
cands["AH class"] = 136 + 32 * sp.sqrt(17)
cands["2D2 / 3^Z4 de-equiv"] = 20 + 8 * sp.sqrt(5)
cands["Yu B (2x Z3+6)"] = 2 * ng(3, 6)
cands["Yu D (3x Z3+6)"] = 3 * ng(3, 6)
cands["Z2x Z2-quadratic C_{4,8,4}"] = 108 + 60 * sp.sqrt(3)
res = {}
for k, D in cands.items():
    s = survivors(D)
    res[k] = dict(D=str(D), survivors=s)
    print(f"{k:40s} D~{float(sp.N(D)):10.3f} survivors: {s[:10]}{' ...(%d)' % len(s) if len(s) > 10 else ''}")
json.dump(res, open('$AUTOTQFT_WORK/multiplicity-budget/scratch/nearquad/dimclass2_out.json', 'w'), indent=1, default=str)

print("\n--- after rank<=3 classification filters (Ostrik rank 2 [any fusion cat]; Ostrik rank 3 pivotal => M<=2;"
      " Larson Z3 near-group m<=6 when (r,g,u)=(4,3,0)) ---")
summary = {}
for k, v in res.items():
    left = [s for s in v['survivors'] if s[1] >= 4 and not (s[1] == 4 and s[2] == 3 and s[3] == 0 and s[0] > 6)]
    left = [s for s in left if not (s[1] == 4 and s[2] == 3 and s[3] == 0)]  # Larson: Z3+m, M=m<=6 < window M
    summary[k] = left
    print(f"{k:40s} residual (M,r,g,u) with r>=4: {len(left)}  min r: {min([s[1] for s in left]) if left else '-'}  {left[:6]}")
json.dump(summary, open('$AUTOTQFT_WORK/multiplicity-budget/scratch/nearquad/dimclass2_residual.json', 'w'), indent=1)
