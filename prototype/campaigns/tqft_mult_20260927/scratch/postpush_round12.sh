#!/bin/zsh
# Round-12 documentation update (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/MomentDuality.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
n='prototype/lean_budget/MomentDuality.lean,claim-scoped'
if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("and `EvenBudget.lean` (the even-parity chain for violators) in the repository.",
    "`EvenBudget.lean` (the even-parity chain for violators) and `MomentDuality.lean` (weak duality for the square-moment problem) in the repository.")
rep("with all twenty-five modules: `lake build` gives \"Build completed successfully (8992 jobs)\"",
    "with all twenty-six modules: `lake build` gives \"Build completed successfully (8993 jobs)\"")
rep("`AxiomsAll14.lean`, which issues `#print axioms` for 288 declarations (285 report the three standard axioms,",
    "`AxiomsAll15.lean`, which issues `#print axioms` for 298 declarations (295 report the three standard axioms,")
rep("the eleven `SharpForm.lean` theorems and the two `EvenBudget.lean` theorems). Summary:",
    "the eleven `SharpForm.lean` theorems, the two `EvenBudget.lean` theorems and the ten `MomentDuality.lean` declarations). Summary:")
rep("| all 288 audited declarations (`AxiomsAll14.lean`;", "| all 298 audited declarations (`AxiomsAll15.lean`;")
rep("(the bound depends on the spherical root), then `CentreDataEven E X` is empty | proved (main workflow) |",
    "(the bound depends on the spherical root), then `CentreDataEven E X` is empty | proved (main workflow) |\n"
    "| `CentreDataEven.wq`, `wq_nonneg`, `coe_wq`, `mem_θ_pow`, `P`, `P_eq_sum`, `coe_P`, `weak_duality`, `coe_P_one`, `exists_branch` (`MomentDuality.lean`) | the weights are nonnegative rationals $w_Z=(2b_Z-ka_Z)^2/4$; the moment sums $P_m=\\sum_Zw_Z\\theta_Z^m$ are elements of the cyclotomic subfield $\\mathbb Q(\\zeta)\\subset\\mathbb C$; **weak duality**: for any $\\mathbb Q$-linear functionals $\\Lambda_1,\\Lambda_2:\\mathbb Q(\\zeta)\\to\\mathbb Q$ with $\\Lambda_1(\\xi)+\\Lambda_2(\\xi^2)\\le1$ on every $M$-th root of unity $\\xi$, $\\Lambda_1(P_1)+\\Lambda_2(P_2)\\le W$; $P_1=-(k/2)(2d-\\kappa+k)$ and $P_2=(2d-\\kappa)(\\nu-kt/2)-k^2/2$ for some $\\nu=\\pm1$ ($\\nu_2(X)$) and an integer $t$ with $\\lvert t\\rvert\\le N$ ($t=\\sum_{c\\ne X}d_c\\nu_2(c)$, the branch structure of §4.4) | proved (delegated to gpt-6-astra, re-verified) |")
rep("Status: the reduction identities of §4.4 ($B_j=\\kappa t_j$, $A_j=2Nt_j$, $P_j$, $W$; steps (i)–(iv) of the categorical reduction in algebraic form, with the equivariance, the induced unit $V$ and the index-zero moments as hypotheses) are in Lean (`SquareMoment.lean`, 2026-09-29); (b)'s first lemma is in Lean;",
    "Status: (a) is in Lean (`MomentDuality.lean`, `CentreDataEven.weak_duality`: for a supplied `CentreDataEven`, any $\\mathbb Q$-linear certificate functionals on $\\mathbb Q(\\zeta_M)$ bounded by $1$ on the $M$-th roots of unity give $\\Lambda_1(P_1)+\\Lambda_2(P_2)\\le W$, with the branch form of $P_2$); the reduction identities of §4.4 ($B_j=\\kappa t_j$, $A_j=2Nt_j$, $P_j$, $W$; steps (i)–(iv) of the categorical reduction in algebraic form, with the equivariance, the induced unit $V$ and the index-zero moments as hypotheses) are in Lean (`SquareMoment.lean`, 2026-09-29); (b)'s first lemma is in Lean;")
rep("Not yet in Lean: the moment-problem duality lemma (a), the Galois-averaged coordinates, the tail bound and the per-ring certificate checks.",
    "Not yet in Lean: the Galois-averaged coordinates (the certificate functionals $\\Lambda_i$ as coordinate maps of $\\mathrm{Tr}_{L/F}/[L:F]$, uniform in $M$), the tail bound and the per-ring certificate checks.")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  Twenty-five modules; 288 audited\n  declarations (285 on the three standard axioms, three on fewer).\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Twelfth round (2026-09-30).** `MomentDuality.lean` (delegated to
  gpt-6-astra, re-verified): the weights are nonnegative rationals, the moment
  sums P_m are elements of the cyclotomic subfield Q(zeta), and weak duality
  holds: any Q-linear certificate functionals bounded by 1 on the M-th roots
  of unity give Lambda_1(P_1) + Lambda_2(P_2) <= W; P_1 is explicit and P_2
  has the branch form (2d - kappa)(nu - k t/2) - k^2/2 with nu = +-1 and an
  integer |t| <= N. This is item (a) of the square-moment plan; the
  Galois-averaged coordinates (uniform in M), the tail bound and the per-ring
  certificate checks remain on paper. Twenty-six modules; 298 audited
  declarations (295 on the three standard axioms, three on fewer).

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 12): MomentDuality.lean (gpt-6-astra, re-verified): wq nonnegative rational weights, P m in Q(zeta), weak_duality (Q-linear certificate functionals bounded by 1 on M-th roots of unity give Lambda_1(P_1)+Lambda_2(P_2) <= W), coe_P_one, exists_branch (P_2 = (2d-kappa)(nu - k t/2) - k^2/2, nu = +-1, |t| <= N). Plan item (a) done; coordinates, tail bound, certificates remain on paper. Twenty-six modules; 298 audited declarations (295 standard axioms, 3 on fewer)." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
