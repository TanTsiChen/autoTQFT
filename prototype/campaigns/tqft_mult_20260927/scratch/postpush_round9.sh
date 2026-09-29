#!/bin/zsh
# Round-9 documentation update (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/EvenBridge.lean" "$L/MomentBound.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
for n in ['prototype/lean_budget/EvenBridge.lean,claim-scoped','prototype/lean_budget/MomentBound.lean,claim-scoped']:
    if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("and `GaloisExchange.lean` (a Galois automorphism exchanging the two roots of the dimension quadratic, with its exponent on a primitive root) in the repository.",
    "`GaloisExchange.lean` (a Galois automorphism exchanging the two roots of the dimension quadratic, with its exponent on a primitive root) `EvenBridge.lean` (the even-parity bridge: from `CentreDataEven` to the square-moment problem) and `MomentBound.lean` (the first-moment triangle bound) in the repository.")
rep("with all twenty-one modules: `lake build` gives \"Build completed successfully (8988 jobs)\"",
    "with all twenty-three modules: `lake build` gives \"Build completed successfully (8990 jobs)\"")
rep("`AxiomsAll10.lean`, which issues `#print axioms` for 258 declarations (255 report the three standard axioms,",
    "`AxiomsAll12.lean`, which issues `#print axioms` for 275 declarations (272 report the three standard axioms,")
rep("the seven `SphericalBudget.lean` theorems, the 13 `SquareMoment.lean` declarations and the four `GaloisExchange.lean` theorems). Summary:",
    "the seven `SphericalBudget.lean` theorems, the 13 `SquareMoment.lean` declarations, the four `GaloisExchange.lean` theorems, the eight `EvenBridge.lean` declarations and the nine `MomentBound.lean` theorems). Summary:")
rep("| all 258 audited declarations (`AxiomsAll10.lean`;", "| all 275 audited declarations (`AxiomsAll12.lean`;")
rep("the automorphism $\\sigma_u$ that the even-parity reduction needs, now constructed rather than assumed | proved (delegated to gpt-6-astra, re-verified) |",
    "the automorphism $\\sigma_u$ that the even-parity reduction needs, now constructed rather than assumed | proved (delegated to gpt-6-astra, re-verified) |\n"
    "| `CentreDataEven`, `CentreDataEven.a/b/t/w`, `CentreDataEven.moments`, `mass`, `moments_at` (`EvenBridge.lean`) | `CentreDataEven` extends `CentreData` by the even-parity inputs: $k$ with $\\kappa=Nk$ (Ostrik's induced unit / DS Lemma 4.3), the convention $\\nu_0=\\dim$, the centre's unit and the induced-unit summand $V$ with $F(V)=\\mathbf 1+kX$ and twist one, and NS Thm 4.1 for the integral part ($Nt_j=\\sum_Y(\\dim Y)^2\\theta_Y^j$, integer $\\dim Y$); **for a spherical realization of a rank-one extension with irrational $\\dim X$ and such data, the completed-square weights $w_Z=(b_Z-ka_Z/2)^2$ on the centre labels other than $\\mathbf 1,V$ satisfy $\\sum w_Z\\theta_Z^m=(2d-\\kappa)(\\nu_m(X)-kt_m/2)-k^2/2$ for every $m$ and $\\sum w_Z=2N+(N^2-1)k^2/2$**: the moment problem of §4.4, with the exchanging automorphism from `GaloisExchange.lean`, the equivariance $\\sigma(t_j)=t_{uj}$ derived from the integral-part formula, the index-zero moments derived from $\\nu_0=\\dim$ and irrationality, and the Galois index removed by a modular inverse and the $M$-periodicity of the indicators | proved (delegated to gpt-6-astra, re-verified) |\n"
    "| `CentreDataEven.w_eq_int_sq`, `w_eq_norm`, `norm_θ`, `norm_moment_le`, `t_one`, `first_moment`, `sum_norm_w`, `first_moment_bound`; `no_centreDataEven_of_first_moment` (`MomentBound.lean`) | the weights are quarter squares of integers, the twists have modulus one, so every moment is bounded by the mass; $t_1=1$ and $\\nu_1(X)=0$ give $P_1=-(k/2)(2d-\\kappa+k)$; hence **`CentreDataEven` forces $(k/2)\\,\\lvert2d-\\kappa+k\\rvert\\le W$**, and a ring violating this bound has no `CentreDataEven` (the triangle-inequality certificate, the weakest of §4.4; for the positive root $d=1+\\sqrt2$ of the rank-2 ring $X^2=\\mathbf 1+2X$ it gives $2+2\\sqrt2>2=W$, recovering Ostrik's exclusion numerically in the pseudo-unitary case, while the negative root $1-\\sqrt2$ is not excluded by this bound) | proved (main workflow) |")
rep("Not yet in Lean: the moment-problem duality lemma (a), the passage from `CentreData`-type inputs to the remaining hypotheses of `SquareMoment.lean` (the equivariance field and the induced unit), and the coordinates and tail bound.",
    "The passage from the centre inputs to the square-moment problem is in Lean as well (`EvenBridge.lean`, item 17: `CentreDataEven.moments_at` and `mass`). Not yet in Lean: the moment-problem duality lemma (a), the Galois-averaged coordinates, the tail bound and the per-ring certificate checks.")
rep("so Theorem 3.9 is available in both directions in the vocabulary of the bridge.",
    "so Theorem 3.9 is available in both directions in the vocabulary of the bridge.\n"
    "17. **Done (2026-09-29): the even-parity bridge** (`SquareMoment.lean`, `GaloisExchange.lean`, `EvenBridge.lean`; delegated to gpt-6-astra in three packages and re-verified). `SquareMoment.lean` is the algebraic core of §4.4's *square moments* in any field of characteristic zero: from the indicator equations and the equivariance $\\sigma(t_j)=t_{uj}$ of an automorphism exchanging the roots $d,d'$, $B_{uj}=\\kappa t_{uj}$, $A_{uj}=2Nt_{uj}$, and with $w_Z=(b_Z-ka_Z/2)^2$ the completed-square identities for $P_j$ and $W$ (the two twist-one summands removed). `GaloisExchange.lean` constructs the automorphism: in a finite Galois extension of $\\mathbb Q$ an irrational root of $d^2=N+\\kappa d$ is moved by some automorphism, which must send it to $\\kappa-d$; in $\\mathbb Q(\\zeta_M)$ that automorphism acts on $\\zeta$ by $\\zeta\\mapsto\\zeta^u$ with $(u,M)=1$. `EvenBridge.lean` defines `CentreDataEven` (the centre interface plus $\\kappa=Nk$, $\\nu_0=\\dim$, the centre's unit, Ostrik's induced-unit summand $V$ with $F(V)=\\mathbf 1+kX$, and NS Thm 4.1 for the integral part with integer centre dimensions; each field's docstring names its source) and proves `moments_at` and `mass`: for a spherical realization of a rank-one extension with $\\dim X\\notin\\mathbb Q$, the weights $w_Z$ on the centre labels other than $\\mathbf 1,V$ have total mass $W=2N+(N^2-1)k^2/2$ and moments $\\sum_Zw_Z\\theta_Z^m=(2d-\\kappa)(\\nu_m(X)-kt_m/2)-k^2/2$ for every $m$. This is the categorical reduction (i)–(iv) of §4.4 in Lean, with the equivariance derived from the integral-part formula rather than assumed, and the index-zero moments derived from $\\nu_0=\\dim$ and irrationality. What remains for a Lean-checked even-parity exclusion: the weak-duality lemma, the Galois-averaged coordinates of roots of unity in $\\mathbb Q(\\sqrt s)$, the tail bound, and the per-ring certificate checks (§4.4, *Tail bound and exact certificates*), all currently on paper and checked by exact rational arithmetic in Python. The weakest certificate, the triangle inequality on the first moment, is in Lean (`MomentBound.lean`): the weights are quarter squares of integers and the twists have modulus one, so $(k/2)\\lvert2d-\\kappa+k\\rvert\\le W$ is necessary for `CentreDataEven`, and `no_centreDataEven_of_first_moment` turns a failure of this bound into the emptiness of the interface.")
rep("| Lean: **MB for spherical realizations with odd parameters**, conditional on `CentreData`",
    "| Lean: **the even-parity square-moment problem for spherical realizations**, conditional on `CentreDataEven` (centre data plus $\\kappa=Nk$, $\\nu_0=\\dim$, the induced unit, NS for the integral part): weights $(b_Z-ka_Z/2)^2$ on the twists with mass $W=2N+(N^2-1)k^2/2$ and moments $P_m$; the exchanging automorphism constructed, the equivariance and index-zero moments derived | proved (`CentreDataEven.moments_at`, `CentreDataEven.mass`, §11.5 item 17); certificates and tail bound not in Lean | §11.5 |\n| Lean: **MB for spherical realizations with odd parameters**, conditional on `CentreData`")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  centre data is not formalized.\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Ninth round (same day).** `EvenBridge.lean` (delegated to gpt-6-astra,
  re-verified): `CentreDataEven` extends the centre interface by kappa = N k,
  the convention nu_0 = dim, the centre's unit, Ostrik's induced-unit summand
  V with F(V) = 1 + k X, and the Ng-Schauenburg formula for the integral part
  with integer centre dimensions; from it, for a spherical realization of a
  rank-one extension with irrational dim X, the completed-square weights on
  the twists have mass W = 2N + (N^2 - 1) k^2 / 2 and moments P_m for every
  index m. The exchanging automorphism is constructed (GaloisExchange), the
  equivariance and the index-zero moments are derived. This is the categorical
  reduction (i)-(iv) of the report's square-moment section in Lean; the
  coordinates, tail bound and per-ring certificates remain on paper with the
  exact Python check. `MomentBound.lean` (main workflow): the weights are
  quarter squares of integers and the twists have modulus one, so the first
  moment gives the necessary condition (k/2)|2d - kappa + k| <= W, the
  triangle-inequality certificate. Twenty-three modules; 275 audited
  declarations (272 on the three standard axioms, three on fewer).

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 9): EvenBridge.lean (gpt-6-astra, re-verified): CentreDataEven (CentreData + kappa = N k, nu_0 = dim, centre unit, induced-unit summand V with F(V) = 1 + kX, NS Thm 4.1 for the integral part); CentreDataEven.moments_at and mass: for a spherical realization of a rank-one extension with irrational dim X, the completed-square weights on the twists have mass W = 2N + (N^2-1)k^2/2 and moments P_m for every m (exchanging automorphism constructed, equivariance and index-zero moments derived). Categorical reduction (i)-(iv) of the square-moment section in Lean; coordinates, tail bound, certificates remain on paper. MomentBound.lean (main workflow): first-moment triangle bound (k/2)|2d - kappa + k| <= W necessary for CentreDataEven; no_centreDataEven_of_first_moment. Twenty-three modules; 275 audited declarations (272 standard axioms, 3 on fewer)." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
