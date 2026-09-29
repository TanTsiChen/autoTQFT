#!/bin/zsh
# Round-6 documentation addendum (run after postpush_round5.sh, when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/SubringRealization.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
n='prototype/lean_budget/SubringRealization.lean,claim-scoped'
if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("and `FusionSubring.lean` (fusion subrings) in the repository.",
    "and `FusionSubring.lean`, `SubringRealization.lean` (fusion subrings and closure of categorifiability under them) in the repository.")
rep("with all fifteen modules: `lake build` gives \"Build completed successfully (8982 jobs)\"",
    "with all sixteen modules: `lake build` gives \"Build completed successfully (8983 jobs)\"")
rep("`AxiomsAll3.lean`, which issues `#print axioms` for 151 declarations (149 report the three standard axioms, two definitions report `propext` only):",
    "`AxiomsAll4.lean`, which issues `#print axioms` for 191 declarations (189 report the three standard axioms, two definitions report `propext` only):")
rep("and the `DimNeZero.lean`, `RankOneAbsorption.lean` and `RankOneSpherical.lean` declarations). Summary:",
    "the `DimNeZero.lean`, `RankOneAbsorption.lean` and `RankOneSpherical.lean` declarations, and the 40 `SubringRealization.lean` declarations). Summary:")
rep("| `[propext, Classical.choice, Quot.sound]` | all 151 audited declarations (`AxiomsAll3.lean`; two definitions need only `propext`;",
    "| `[propext, Classical.choice, Quot.sound]` | all 191 audited declarations (`AxiomsAll4.lean`; two definitions need only `propext`;")
rep("Not yet proved: closure under fusion subrings, and transport along a based-ring isomorphism to a separately presented ring (a based-ring isomorphism is a basis bijection under which the coefficients agree; `reindex` covers the bijection, the coefficient-agreement transport is the remaining API).",
    "Also proved: closure under fusion subrings (`Categorifiable.sub`, `SubringRealization.lean`: the full subcategory of objects supported on a fusion-closed set of simples is an abelian rigid monoidal full subcategory realizing the subring). Not yet proved: transport along a based-ring isomorphism to a separately presented ring (a based-ring isomorphism is a basis bijection under which the coefficients agree; `reindex` covers the bijection, the coefficient-agreement transport is the remaining API).")
rep("Fusion subrings are formalized at ring level (`FusionRingData.sub`, `FusionSubring.lean`). Still open: the categorical closure `Categorifiable.sub` (the full subcategory of objects supported on $P$ needs closure under kernels, cokernels and finite products for Mathlib's abelian full-subcategory instance, plus rigidity; none of these is proved yet), and transport along a based-ring isomorphism to a separately presented ring (coefficient agreement under the basis bijection).",
    "Fusion subrings are formalized at ring level (`FusionRingData.sub`, `FusionSubring.lean`) and categorifiability is closed under them (`Categorifiable.sub`, `SubringRealization.lean`, second attempt: the support predicate is defined by Hom-vanishing, $\\mathrm{Hom}(S_k,X)=0$ for $k\\notin P$; closure under subobjects, quotients, limits, biproducts, tensor products and both duals is proved from the multiplicity lemmas and the pairing axiom, Mathlib's abelian full-subcategory instance and `ExactPairing.ofFullyFaithful` supply the structure, and the labelled simples, decompositions and multiplicities transfer along the fully faithful inclusion). Still open: transport along a based-ring isomorphism to a separately presented ring (coefficient agreement under the basis bijection).")
rep("| `SphericalRealization.dimS_eq_of_absorb`, `dimS_X_sq`; `dimS_eq_coeff`, `dimS_X_quadratic` (`RankOneSpherical.lean`) | **absorption**: in every spherical realization of a rank-one extension, $\\dim c=N_{XX}^c$ for $c\\ne X$ and $d=\\dim X$ satisfies $d^2=N+\\kappa d$ (first with the hypothesis $\\dim X\\ne0$, then unconditionally via `dimS_ne_zero`) | proved |",
    "| `SphericalRealization.dimS_eq_of_absorb`, `dimS_X_sq`; `dimS_eq_coeff`, `dimS_X_quadratic` (`RankOneSpherical.lean`) | **absorption**: in every spherical realization of a rank-one extension, $\\dim c=N_{XX}^c$ for $c\\ne X$ and $d=\\dim X$ satisfies $d^2=N+\\kappa d$ (first with the hypothesis $\\dim X\\ne0$, then unconditionally via `dimS_ne_zero`) | proved |\n"
    "| `FusionRealization.Supp`, `supp_iff_decomp`, `supp_of_mono`, `supp_of_epi`, `supp_of_isLimit`, `supp_tensor`, `supp_rightDual`, `supp_leftDual`, `suppAbelian`, `suppRigidCategory`, `FusionRealization.sub`, `Categorifiable.sub` (`SubringRealization.lean`) | the objects supported on a fusion subring form an abelian rigid monoidal full subcategory realizing the subring; **categorifiability is closed under fusion subrings** | proved |")
rep("fusion subrings at ring level | proved (`Pivotal.lean`, `SphericalRealization.lean`, `DimNeZero.lean`, `RankOneAbsorption.lean`, `RankOneSpherical.lean`, `FusionSubring.lean`); categorical closure of `Categorifiable` under subrings open | §11.5 |",
    "fusion subrings and closure of `Categorifiable` under them | proved (`Pivotal.lean`, `SphericalRealization.lean`, `DimNeZero.lean`, `RankOneAbsorption.lean`, `RankOneSpherical.lean`, `FusionSubring.lean`, `SubringRealization.lean`) | §11.5 |")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  modules; 151 audited declarations (149 on the three standard axioms, two\n  definitions on propext alone).\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Sixth round (same day).** `SubringRealization.lean` closes the item
  left open in the third round: categorifiability is closed under fusion
  subrings (`Categorifiable.sub`). The support predicate is Hom-vanishing
  against the excluded simples; closure under subobjects, quotients, limits,
  biproducts, tensor products and duals follows from the multiplicity lemmas
  and the pairing axiom; Mathlib's abelian full-subcategory instance and the
  fully faithful transport of exact pairings supply the structure. Sixteen
  modules; 191 audited declarations (189 on the three standard axioms, two
  definitions on propext alone).

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 6): SubringRealization.lean proves Categorifiable.sub (closure of categorifiability under fusion subrings): support by Hom-vanishing, closure under subobjects/quotients/limits/biproducts/tensor/duals, abelian full subcategory + ExactPairing.ofFullyFaithful, transfer of simples/decomp/mult. Delegated to gpt-6-astra (second attempt with the concrete plan), re-verified. Sixteen modules; 191 audited declarations (189 standard axioms, 2 propext only)." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
