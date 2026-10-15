#!/usr/bin/env python3
"""Generate Lean instances of `isEmpty_centreDataEven_of_pairCert` (PairExclusion.lean).

For each pair (N, k) the certificate is produced by `pair_certificate.py`; every hypothesis of
the theorem is then discharged in Lean by `norm_num` / `decide +kernel`, so this script is only a
convenience and needs no trust.

Usage: gen_pair_lean.py N k [N k ...]   (prints Lean declarations to stdout)
"""
import sys
import pair_certificate as P


def factor_exp(n):
    return max(P.factor(n).values())


def lean_q(x):
    if x.denominator == 1:
        return f"{x.numerator}"
    return f"{x.numerator}/{x.denominator}"


def lean_list(l):
    return "[" + ", ".join(str(x) for x in l) + "]"


def gen(N, k, gaps_style=False):
    r = P.certify(N, k, verbose=False)
    assert not r["failed"], (N, k, r["failed"])
    kap, s, f, w = r["kap"], r["s"], r["f"], r["w"]
    e = factor_exp(N * (kap * kap + 4 * N))
    name = f"N{N}K{kap}"
    certs = ",\n    ".join("(" + ", ".join(lean_q(v) for v in c) + ")" for c in r["certs"])
    out = []
    out.append(f"""/-- Two-moment certificate for `(N, k) = ({N}, {k})`: `κ = {kap}`,
`κ² + 4N = {kap * kap + 4 * N} = {f}² · {s}`, Gauss primes `{r['Pg']}`, other Cauchy primes `{r['Pe']}`. -/
def EvenCert.PairCert.certs{name} : List EvenCert.PairCert.Q4 :=
  [{certs}]
""")
    hk = f"(hκ : R.rankOneKappa X = {kap})"
    out.append(f"""/-- No even centre data exist for `(N, κ) = ({N}, {kap})`, i.e. `(N, k) = ({N}, {k})`. -/
theorem isEmpty_centreDataEven_N{N}_K{kap} (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = {N}) {hk} :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := {N}) (k := {k}) (f := {f}) (s := {s})
    (e := {e}) .{w} {lean_list(r['Pg'])} {lean_list(r['Pe'])} EvenCert.PairCert.certs{name} hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
""")
    return "\n".join(out), name


if __name__ == "__main__":
    a = list(map(int, sys.argv[1:]))
    for i in range(0, len(a), 2):
        txt, _ = gen(a[i], a[i + 1])
        print(txt)
