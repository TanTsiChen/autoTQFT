"""D187. Exact formal walk coefficients on one 4 by 4 period, no spectrum.

x,y are exponents retaining displacements, so only the constant term of
a diagonal entry contributes. Work directly with the scaled Z powers.
"""
from fractions import Fraction as F
from math import comb


def kernel(j, a):
    # 8K, indexed by input residue and spin. Each matrix entry is an
    # integer times i**phase. Output column = (dx, dy, spin, phase, value).
    table = {}
    for x in range(4):
        for y in range(4):
            for h in range(2):
                out = [(0, 0, 1-h, 0, (2*h-1)*j)]
                out.append((1-2*h, 0, 1-h, 0, (2*h-1)*8))
                for dy in (-1, 1):
                    t = (y + min(0, dy)) % 4
                    ph = 0
                    if x in (1, 2) and not t % 2:
                        ph = -dy*a*(1-t)
                    for k in range(2):
                        val = 4*(1-2*k) if dy == -1 else -4*(1-2*h)
                        out.append((0, dy, k, ph, val))
                table[x, y, h] = out

    def apply(v):
        # Last index is 0 for real, 1 for imaginary.
        w = {}
        for (x, y, h, p), b in v.items():
            for dx, dy, k, ph, val in table[x % 4, y % 4, h]:
                q = (p+ph) % 4
                key = x+dx, y+dy, k, q % 2
                w[key] = w.get(key, 0) + b*val*(1 if q < 2 else -1)
        return {i: b for i, b in w.items() if b}

    return apply


def interval(j, a):
    apply = kernel(j, a)
    r = j+16
    traces = [0]*49
    for spin in range(2):
        col = {(0, 0, spin, 0): 1}
        for h in range(25):
            # <Z^(2h)> by norm, <Z^(2h+1)> by one application of K.
            n = sum(t*t for t in col.values())
            traces[2*h] += n
            if h == 24:
                break
            y = apply(col)
            traces[2*h+1] += r*r*n - sum(t*t for t in y.values())
            next_col = apply(y)
            for i, b in col.items():
                next_col[i] = next_col.get(i, 0) + r*r*b
            col = {i: b for i, b in next_col.items() if b}
    upper = tail = F(1)
    for h in range(1, 49):
        z = F(traces[h], 2*r**(2*h))
        assert 0 <= z <= 1
        c = F(comb(2*h, h), (2*h-1)*4**h)
        upper -= c*z
        tail -= c
    return F(r, 8)*(upper-tail*z), F(r, 8)*upper


def chord(j, x, y, multiplicity):
    c = F(multiplicity, 16*min(j, 15-j))
    b = y-x-c
    t = max(0, min(1, -b/(2*c)))
    minimum = x+t*(b+c*t)
    assert minimum > F(7, 250)
    return minimum


def ppm(x):
    return x*10**6 // 1


if __name__ == "__main__":
    vals = {}
    for j in range(5, 12):
        f, g, h = [interval(j, a) for a in range(3)]
        vals[j] = 2*(f[0]-g[1]), f[0]-h[1]
        print("8m", j, "floors", list(map(ppm, vals[j])), flush=True)
    for j in range(5, 11):
        print("interval", j, "minima", [
            ppm(chord(j, vals[j][k], vals[j+1][k], 2-k)) for k in (0, 1)])
    assert min(vals[8]) >= F(41667, 10**6)
    for q, width in [(F(11, 16), F(1, 2000)), (F(1, 2), F(1, 10**9))]:
        assert 32*52**2*q**52 < width and 53**2*q < 52**2
    assert 2*F(7, 250)-F(1, 2000) == F(111, 2000)
    assert 2*F(41667, 10**6)-F(1, 10**9) > F(1, 12)
