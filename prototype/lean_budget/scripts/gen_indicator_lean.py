#!/usr/bin/env python3
"""Generate IndicatorCerts*.lean from scripts/frontier_data/indicator_certs.jsonl."""
import json, sys
from fractions import Fraction as Fr
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import pair_certificate as pc


def q(x):
    x = Fr(x)
    return f"{x.numerator}" if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def cover_e(N, kap, Pg, Pe):
    n = N * (kap * kap + 4 * N)
    base = 2
    for p in Pg + Pe:
        base *= p
    e = 1
    while base ** e % n:
        e += 1
    return e


def block(r):
    N, k, kap, s, f, w = r['N'], r['k'], r['kap'], r['s'], r['f'], r['w']
    Pg, Pe, Js, E = r['Pg'], r['Pe'], r['Js'], r['E']
    e = cover_e(N, kap, Pg, Pe)
    name = f"N{N}K{kap}"
    certs = ",\n    ".join("((" + ", ".join(q(v) for v in c[:4]) + "), [" +
                           ", ".join(q(v) for v in c[4:]) + "])" for c in r['certs'])
    return f'''/-- Higher-indicator certificate for `(N, k) = ({N}, {k})`: `κ = {kap}`,
`κ² + 4N = {kap * kap + 4 * N} = {f}² · {s}`, Gauss primes `{Pg}`, other Cauchy primes `{Pe}`,
extra moments `J ∈ {Js}`. -/
def EvenCert.PairCert.certsM{name} : List EvenCert.PairCert.QM :=
  [{certs}]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = ({N}, {kap})`, i.e. `(N, k) = ({N}, {k})`. -/
theorem no_sphericalRealization_N{N}_K{kap} (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = {N}) (hκ : R.rankOneKappa X = {kap}) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := {N}) (k := {k}) (f := {f}) (s := {s})
    (e := {e}) (E₀ := {E}) .{w} {Pg} {Pe} {Js} EvenCert.PairCert.certsM{name} hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
'''


def main(per_file=6, start_index=2):
    rs = [json.loads(l) for l in open('scripts/frontier_data/indicator_certs.jsonl')]
    rs = sorted([r for r in rs if r.get('found')], key=lambda r: (r['N'], r['k']))
    rs = [r for r in rs if (r['N'], r['k']) != (8, 4)]
    files = []
    for i in range(0, len(rs), per_file):
        chunk = rs[i:i + per_file]
        idx = start_index + i // per_file
        pairs = ", ".join(f"({r['N']}, {r['k']})" for r in chunk)
        body = "\n".join(block(r) for r in chunk)
        txt = f'''import PairExclusionM

/-!
# Frontier pairs closed by higher-indicator certificates (part {idx})

Pairs: {pairs}. Each exclusion is an instance of `no_sphericalRealization_of_pairCertM`
(`PairExclusionM.lean`); the certificates were found with `scripts/indicator_certs.py` and all
finite checks are run by the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {{ι : Type}} [Fintype ι] [DecidableEq ι] {{R : FusionRingData ι}}

{body}
end AutoTQFT
'''
        fn = f"IndicatorCerts{idx}.lean"
        open(fn, 'w').write(txt)
        files.append(fn)
    print(" ".join(files))


if __name__ == "__main__":
    main()
