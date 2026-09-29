#!/bin/zsh
# Round-5 documentation update for the Lean track (run only when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/DimNeZero.lean" "$L/RankOneAbsorption.lean" "$L/RankOneSpherical.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
for n in ['prototype/lean_budget/DimNeZero.lean,claim-scoped','prototype/lean_budget/RankOneAbsorption.lean,claim-scoped','prototype/lean_budget/RankOneSpherical.lean,claim-scoped']:
    if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("`SphericalRealization.lean` (the dimension character of a spherical realization) and `FusionSubring.lean` (fusion subrings) in the repository.",
    "`SphericalRealization.lean` (the dimension character of a spherical realization), `DimNeZero.lean` (dimensions of simples are nonzero), `RankOneAbsorption.lean` and `RankOneSpherical.lean` (the absorption theorem for rank-one extensions) and `FusionSubring.lean` (fusion subrings) in the repository.")
rep("with all twelve modules: `lake build` gives \"Build completed successfully (8979 jobs)\"",
    "with all fifteen modules: `lake build` gives \"Build completed successfully (8982 jobs)\"")
rep("`AxiomsAll2.lean`, which issues `#print axioms` for 129 declarations: the 54 above plus every theorem and definition added on 2026-09-29 (",
    "`AxiomsAll3.lean`, which issues `#print axioms` for 151 declarations (149 report the three standard axioms, two definitions report `propext` only): the 54 above plus every theorem and definition added on 2026-09-29 (")
rep("the eight `FusionSubring.lean` declarations and the 35 `SphericalRealization.lean` declarations). Summary:",
    "the eight `FusionSubring.lean` declarations, the 35 `SphericalRealization.lean` declarations, and the `DimNeZero.lean`, `RankOneAbsorption.lean` and `RankOneSpherical.lean` declarations). Summary:")
rep("| `[propext, Classical.choice, Quot.sound]` | all 129 audited declarations (`AxiomsAll2.lean`;",
    "| `[propext, Classical.choice, Quot.sound]` | all 151 audited declarations (`AxiomsAll3.lean`; two definitions need only `propext`;")
rep("| `dim_biproduct`, `FusionRealization.multiplicity_eq_finrank`, `dim_rightDual`, `SphericalRealization.dimS_unit`, `dimS_mul`, `dimS_dual` | $\\dim$ is additive over finite biproducts; the multiplicity of $S_k$ in any decomposition of $X$ is $\\dim\\mathrm{Hom}(S_k,X)$; $\\dim X^*=\\dim X$ (spherical); **the dimension character**: $\\dim_{\\mathbf 1}=1$, $\\dim_i\\dim_j=\\sum_kN_{ij}^k\\dim_k$, $\\dim_{i^*}=\\dim_i$ | proved |",
    "| `dim_biproduct`, `FusionRealization.multiplicity_eq_finrank`, `dim_rightDual`, `SphericalRealization.dimS_unit`, `dimS_mul`, `dimS_dual` | $\\dim$ is additive over finite biproducts; the multiplicity of $S_k$ in any decomposition of $X$ is $\\dim\\mathrm{Hom}(S_k,X)$; $\\dim X^*=\\dim X$ (spherical); **the dimension character**: $\\dim_{\\mathbf 1}=1$, $\\dim_i\\dim_j=\\sum_kN_{ij}^k\\dim_k$, $\\dim_{i^*}=\\dim_i$ | proved |\n"
    "| `SphericalRealization.dim_S_ne_zero`, `dimS_ne_zero` (`DimNeZero.lean`) | dimensions of the labelled simples are nonzero (ENO Thm 2.3 in the semisimple pivotal setting: the coevaluation and the pivotal evaluation are nonzero elements of the one-dimensional spaces $\\mathrm{Hom}(\\mathbf 1,X\\otimes X^*)$, $\\mathrm{Hom}(X\\otimes X^*,\\mathbf 1)$, whose composition pairing is nonzero) | proved |\n"
    "| `FusionRingData.IsRankOneExtension`, `rankOneKappa`, `rankOneN`, `IsRankOneExtension.self_dual`, `absorb_left`, `absorb_right` (`RankOneAbsorption.lean`) | a rank-one extension $R(K,\\kappa)$ as a ring with a distinguished $X$: $X\\ne\\mathbf 1$ and $N_{cX}^e=0$ for $c,e\\ne X$ (self-duality of $X$ and the absorption coefficients $N_{cX}^X=N_{XX}^c=N_{Xc}^X$ are proved from the axioms) | definitions, proved |\n"
    "| `SphericalRealization.dimS_eq_of_absorb`, `dimS_X_sq`; `dimS_eq_coeff`, `dimS_X_quadratic` (`RankOneSpherical.lean`) | **absorption**: in every spherical realization of a rank-one extension, $\\dim c=N_{XX}^c$ for $c\\ne X$ and $d=\\dim X$ satisfies $d^2=N+\\kappa d$ (first with the hypothesis $\\dim X\\ne0$, then unconditionally via `dimS_ne_zero`) | proved |")
rep("Remaining for the bridge: non-vanishing of $\\dim$ on simples (ENO Thm 2.3), the Drinfeld centre's simples and twists, and the indicator formula.",
    "Item 14 supplies the non-vanishing and the absorption identities; remaining for the bridge: the Drinfeld centre's simples and twists, and the indicator formula.\n"
    "14. **Done (2026-09-29): non-vanishing of dimensions and the absorption theorem** (`DimNeZero.lean`, `RankOneAbsorption.lean`, `RankOneSpherical.lean`; delegated to gpt-6-astra and re-verified). `dimS_ne_zero`: in a spherical realization every labelled simple has nonzero dimension (the elementary form of ENO Thm 2.3: $\\mathrm{Hom}(\\mathbf 1,X\\otimes X^*)$ and $\\mathrm{Hom}(X\\otimes X^*,\\mathbf 1)$ are one-dimensional by `mult` and the pairing axiom, the coevaluation and the pivotal evaluation are nonzero by the zigzag identities, and the unit summand of $X\\otimes X^*$ shows the composition pairing is nonzero). `IsRankOneExtension R X` records a rank-one extension by two conditions ($X\\ne\\mathbf 1$; $N_{cX}^e=0$ for $c,e\\ne X$), from which self-duality of $X$ and the absorption coefficients follow. `dimS_eq_coeff` and `dimS_X_quadratic` then give, for every spherical realization of $R(K,\\kappa)$, $\\dim c=d_c$ for $c\\in K$ and $d^2=N+\\kappa d$ for $d=\\dim X$: exactly the fields `dK`, `N`, `κ`, `d`, `hd` of the indicator interface (item 10), now derived from a spherical realization rather than assumed. What the interface still assumes and Mathlib cannot yet supply: the Drinfeld centre's finite list of simples with their twists, the forgetful multiplicities, and the Ng–Schauenburg indicator formula.")
rep("the dimension character of a spherical realization ($\\dim_{\\mathbf 1}=1$, $\\dim_i\\dim_j=\\sum_kN_{ij}^k\\dim_k$, $\\dim_{i^*}=\\dim_i$); fusion subrings at ring level | proved (`Pivotal.lean`, `SphericalRealization.lean`, `FusionSubring.lean`);",
    "the dimension character of a spherical realization ($\\dim_{\\mathbf 1}=1$, $\\dim_i\\dim_j=\\sum_kN_{ij}^k\\dim_k$, $\\dim_{i^*}=\\dim_i$); dimensions of simples nonzero; absorption for rank-one extensions ($\\dim c=d_c$, $d^2=N+\\kappa d$); fusion subrings at ring level | proved (`Pivotal.lean`, `SphericalRealization.lean`, `DimNeZero.lean`, `RankOneAbsorption.lean`, `RankOneSpherical.lean`, `FusionSubring.lean`);")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  non-vanishing of dimensions of simples). Twelve modules; 129 audited\n  declarations report only the three standard axioms.\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Fifth round (same day).** `DimNeZero.lean`: dimensions of the labelled
  simples are nonzero (the elementary form of ENO Theorem 2.3: the cup and
  the pivotal cap are nonzero elements of one-dimensional Hom spaces whose
  composition pairing is nonzero). `RankOneAbsorption.lean` and
  `RankOneSpherical.lean`: a rank-one extension R(K, kappa) as a ring with a
  distinguished X, and in every spherical realization dim c = N_XX^c for
  c in K and dim X squared = N + kappa dim X. These are the ring-side fields
  of the indicator interface, now derived rather than assumed. Fifteen
  modules; 151 audited declarations (149 on the three standard axioms, two
  definitions on propext alone).

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 5): DimNeZero.lean (dimS_ne_zero: dimensions of simples nonzero, elementary ENO Thm 2.3 in the semisimple pivotal setting), RankOneAbsorption.lean (IsRankOneExtension; self_dual, absorb_left/right proved from the axioms; dimS_eq_of_absorb, dimS_X_sq), RankOneSpherical.lean (unconditional dimS_eq_coeff, dimS_X_quadratic). Delegated to gpt-6-astra, re-verified. Fifteen modules; 151 audited declarations (149 standard axioms, 2 propext only). Bridge remaining: centre simples/twists, indicator formula." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
