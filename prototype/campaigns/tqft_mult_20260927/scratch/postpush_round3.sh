#!/bin/zsh
# Round-3 documentation update for the Lean track (run only when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/Pivotal.lean" "$L/FusionSubring.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
for n in ['prototype/lean_budget/Pivotal.lean,claim-scoped','prototype/lean_budget/FusionSubring.lean,claim-scoped']:
    if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("`TrivialRealization.lean` (the $\\mathrm{Vec}_{\\mathbb C}$ witness and relabelling invariance) and `NearIntegralIndicator.lean` (Corollary 4.5 from named inputs) in the repository.",
    "`TrivialRealization.lean` (the $\\mathrm{Vec}_{\\mathbb C}$ witness and relabelling invariance), `NearIntegralIndicator.lean` and `NearIntegralCyclotomic.lean` (Corollary 4.5 from named inputs), `FibonacciIndicator.lean` (the Fibonacci data inhabit the interface), `Pivotal.lean` (pivotal and spherical structures, traces, dimensions) and `FusionSubring.lean` (fusion subrings) in the repository.")
rep("Last run 2026-09-29 (late) on v4.35.0-rc3 with all nine modules: `lake build` gives \"Build completed successfully (8976 jobs)\"",
    "Last run 2026-09-29 (late) on v4.35.0-rc3 with all eleven modules: `lake build` gives \"Build completed successfully (8978 jobs)\"")
rep("and `Axioms3.lean` (the 11 declarations added on 2026-09-29: `exists_fpDim`, `FusionRealization.finrank_hom`, `FusionRealization.N_unit_left`, `BraidedCategorifiable.categorifiable`, `trivialRing_categorifiable`, `Categorifiable.reindex`, `cyclotomic_two_neg`, `sum_primitiveRoots_eq_moebius`, `trace_primitiveRoot_div_finrank`, `NearIntegralIndicatorData.kappa_eq_N`, `nearGroup_k_eq_one`). Summary:",
    "and, at the end of the day, `AxiomsAll.lean`, which issues `#print axioms` for 94 declarations: the 54 above plus every theorem and definition added on 2026-09-29 (`exists_fpDim`, the `FusionRealization` lemmas, `trivialRing_categorifiable`, `Categorifiable.reindex`, `cyclotomic_two_neg`, the two cyclotomic-trace theorems, `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one`, the `NearIntegralCyclotomicData` theorems, `fibonacciIndicatorData`, the sixteen `Pivotal.lean` declarations and the eight `FusionSubring.lean` declarations). Summary:")
rep("| `[propext, Classical.choice, Quot.sound]` | all 65 audited declarations (54 in `Axioms.lean`, 11 in `Axioms3.lean`; on v4.24 `FusionRingData.dual_anti_mult` reported only `[propext, Quot.sound]`), including",
    "| `[propext, Classical.choice, Quot.sound]` | all 94 audited declarations (`AxiomsAll.lean`; on v4.24 `FusionRingData.dual_anti_mult` reported only `[propext, Quot.sound]`), including")
rep("| `fibonacciIndicatorData`, `fibonacci_kappa_eq_N` (`FibonacciIndicator.lean`) | the Fibonacci centre's data ($E=\\mathbb Q(\\zeta_5)$, $d=1+\\zeta+\\zeta^4$, four centre simples, $\\nu_j(\\tau)$ as a closed formula) inhabit the interface: joint satisfiability | proved |",
    "| `fibonacciIndicatorData`, `fibonacci_kappa_eq_N` (`FibonacciIndicator.lean`) | the Fibonacci centre's data ($E=\\mathbb Q(\\zeta_5)$, $d=1+\\zeta+\\zeta^4$, four centre simples, $\\nu_j(\\tau)$ as a closed formula) inhabit the interface: joint satisfiability | proved |\n"
    "| `PivotalStructure`, `trR`, `trL`, `dimR`, `dimL`, `SphericalStructure`, `dim` (`Pivotal.lean`) | pivotal structure on a Mathlib `RigidCategory` (natural $X\\cong X^{**}$ with explicit unit and tensor comparisons from `rightDualTensorIso` and adjoint mates), the two pivotal traces and dimensions, spherical = traces agree | definitions |\n"
    "| `trR_comp`, `trR_conj`, `dimR_congr`, `dimR_unit`, `trR_add`, `trR_smul`, `dimR_eq_dimL`, `dim_tensor` | cyclicity and conjugation invariance of the trace, $\\dim$ invariant under isomorphism, $\\dim\\mathbf 1=1$, additivity and $\\mathbb C$-linearity of the trace, and (spherical) $\\dim(X\\otimes Y)=\\dim X\\cdot\\dim Y$; the purely pivotal multiplicativity of `dimR` was not closed | proved |\n"
    "| `FusionRingData.IsSubring`, `FusionRingData.sub`, `sub_N`, `sub_unit`, `sub_dual`, `isSubring_univ`, `isSubring_unit` (`FusionSubring.lean`) | fusion subrings (unit, dual-closed, fusion-closed subsets of the basis) are fusion rings | proved |")
rep("Still open: closure under fusion subrings; transport along a based-ring isomorphism to a separately presented ring (coefficient agreement under the basis bijection); a spherical/pivotal layer (Mathlib has none yet; the mckoen pull requests and the TauCeti roadmap are the upstream candidates).",
    "Fusion subrings are formalized at ring level (`FusionRingData.sub`, `FusionSubring.lean`). Still open: the categorical closure `Categorifiable.sub` (the full subcategory of objects supported on $P$ needs closure under kernels, cokernels and finite products for Mathlib's abelian full-subcategory instance, plus rigidity; none of these is proved yet), and transport along a based-ring isomorphism to a separately presented ring (coefficient agreement under the basis bijection). A pivotal/spherical layer now exists (item 12); Mathlib itself has none yet (the mckoen pull requests and the TauCeti roadmap are the upstream candidates).")
rep("(d) Per-ring exact certificates ($C_4{+}12$ first), with Fibonacci and $C_3{+}6$ as regression controls. Status: (b)'s first lemma is in Lean; (b)'s quadratic coordinate, (c) and (d) are proved on paper with explicit constants (§4.4, *Tail bound and exact certificates*) and checked by exact rational arithmetic in Python, not in Lean.",
    "(d) Per-ring exact certificates ($C_4{+}12$ first), with Fibonacci and $C_3{+}6$ as regression controls. Status: (b)'s first lemma is in Lean; (b)'s quadratic coordinate, (c) and (d) are proved on paper with explicit constants (§4.4, *Tail bound and exact certificates*) and checked by exact rational arithmetic in Python, not in Lean.\n"
    "12. **Done (2026-09-29): pivotal and spherical structures** (`Pivotal.lean`, standalone on Mathlib's `RigidCategory`; delegated to gpt-6-astra and re-verified). `PivotalStructure` is a natural isomorphism $X\\cong X^{**}$ with explicit unit and tensor comparisons (built from Mathlib's `rightDualTensorIso`, `rightDualIso` and adjoint mates; the chosen right-dual instance is given local priority so one dual family is used throughout), `trR`/`trL` are the two pivotal traces in Mathlib's `ExactPairing` conventions, `SphericalStructure` asks that they agree. Proved: cyclicity, conjugation invariance, isomorphism invariance of $\\dim$, $\\dim\\mathbf 1=1$, additivity and $\\mathbb C$-linearity of the trace, and $\\dim(X\\otimes Y)=\\dim X\\cdot\\dim Y$ under the spherical axiom (the purely pivotal statement for `dimR` was attempted and not closed). This is the first step of the categorical bridge to item 10: next come a spherical structure on a `FusionRealization`, the dimension character on the fusion ring ($\\dim$ of the labelled simples is a ring character; $\\dim c=d_c$ by absorption), and only then the centre, its twists and indicators.")
rep("| Lean: Corollary 4.5 and Theorem 4.4 assembled from the named categorical inputs",
    "| Lean: pivotal and spherical structures on rigid categories, traces and dimensions, $\\dim$ multiplicative under the spherical axiom; fusion subrings at ring level | proved (`Pivotal.lean`, `FusionSubring.lean`); categorical closure of `Categorifiable` under subrings open | §11.5 |\n| Lean: Corollary 4.5 and Theorem 4.4 assembled from the named categorical inputs")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  specialist's reading of that reduction. Not formalized in Lean.\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Third round (same day).** `Pivotal.lean`: pivotal structures on
  Mathlib's rigid categories (natural X ~ X** with explicit unit and tensor
  comparisons), the two pivotal traces, dimensions, spherical structures;
  proved cyclicity, conjugation and isomorphism invariance, dim 1 = 1,
  additivity and C-linearity of the trace, and dim (X (x) Y) = dim X dim Y
  under the spherical axiom (the purely pivotal multiplicativity was not
  closed). `FusionSubring.lean`: fusion subrings are fusion rings (ring
  level); the categorical closure of `Categorifiable` under subrings is open,
  with the blockers recorded (closure of the supported full subcategory under
  kernels, cokernels, finite products; rigidity). Eleven modules; 94 audited
  declarations report only the three standard axioms.

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 3): Pivotal.lean (PivotalStructure on Mathlib RigidCategory, traces trR/trL, dimR/dimL, SphericalStructure; proved trR_comp, trR_conj, dimR_congr, dimR_unit, trR_add, trR_smul, dimR_eq_dimL, dim_tensor under spherical; pivotal-only dimR multiplicativity not closed) and FusionSubring.lean (IsSubring, sub, isSubring_univ/unit; Categorifiable.sub open: supported full subcategory needs kernel/cokernel/finite-product closure and rigidity). Both delegated to gpt-6-astra, re-verified. Eleven modules, 94 audited declarations, standard axioms only." | tail -1 | cut -c1-80
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
