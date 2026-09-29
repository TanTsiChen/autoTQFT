#!/bin/zsh
# Round-10 documentation update (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/SharpForm.lean" "$L/EvenBudget.lean" "$L/SphericalBudget.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
for n in ['prototype/lean_budget/SharpForm.lean,claim-scoped','prototype/lean_budget/EvenBudget.lean,claim-scoped']:
    if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("and `MomentBound.lean` (the first-moment triangle bound) in the repository.",
    "`MomentBound.lean` (the first-moment triangle bound) `SharpForm.lean` (Theorem 3.19: the sharp form $\\kappa\\le2N$, conditional on Dong–Schopieray Lemma 4.3 as a named hypothesis) and `EvenBudget.lean` (the even-parity chain for violators) in the repository.")
rep("with all twenty-three modules: `lake build` gives \"Build completed successfully (8990 jobs)\"",
    "with all twenty-five modules: `lake build` gives \"Build completed successfully (8992 jobs)\"")
rep("`AxiomsAll12.lean`, which issues `#print axioms` for 275 declarations (272 report the three standard axioms,",
    "`AxiomsAll14.lean`, which issues `#print axioms` for 288 declarations (285 report the three standard axioms,")
rep("the eight `EvenBridge.lean` declarations and the nine `MomentBound.lean` theorems). Summary:",
    "the eight `EvenBridge.lean` declarations, the nine `MomentBound.lean` theorems, the eleven `SharpForm.lean` theorems and the two `EvenBudget.lean` theorems). Summary:")
rep("| all 275 audited declarations (`AxiomsAll12.lean`;", "| all 288 audited declarations (`AxiomsAll14.lean`;")
rep("| `FPDim.violation_isRankOneExtension` (`SphericalBudget.lean`) | Theorem 3.9 repackaged: a violator has a maximizer $X$ with `IsRankOneExtension` and $2N+1\\le\\kappa$ (from the threshold $M\\ge3\\,\\mathrm{FPdim}K-\\operatorname{rank}K+1$ and $\\operatorname{rank}K\\le\\mathrm{FPdim}K$) | proved |",
    "| `FPDim.violation_isRankOneExtension` (`SphericalBudget.lean`) | Theorem 3.9 repackaged: a violator has a maximizer $X$ with `IsRankOneExtension`, $2N+1\\le\\kappa$ (from the threshold $M\\ge3\\,\\mathrm{FPdim}K-\\operatorname{rank}K+1$ and $\\operatorname{rank}K\\le\\mathrm{FPdim}K$) and irrational $d_X$ | proved |")
rep("while the negative root $1-\\sqrt2$ is not excluded by this bound) | proved (main workflow) |",
    "while the negative root $1-\\sqrt2$ is not excluded by this bound) | proved (main workflow) |\n"
    "| `IsRankOneExtension.rank_sub_one_le_rankOneN`, `one_le_rank_sub_one`, `FPDim.d_X_quadratic`, `rankOne_not_budget_iff_three_le`, `rankOne_budget_iff_le_two`, `rankOne_budget_iff_kappa_le`, `SphericalRealization.dimS_not_rational`, `conjecture_iff_sharp`, `conjecture_of_sharp` (`SharpForm.lean`) | $1\\le\\operatorname{rank}K\\le N$; $d_X^2=N+\\kappa d_X$ for the FP dimension; **the sharp form**: for a rank-one extension with $\\kappa=Nk$ the budget fails iff $k\\ge3$, and with $N\\mid\\kappa$ the budget holds iff $\\kappa\\le2N$; irrationality of $d_X$ transfers to the spherical dimension $\\dim X$ (the hypothesis of the even-parity bridge); **Theorem 3.19**: with Dong–Schopieray Lemma 4.3 as the named hypothesis `hDS` ($N\\mid\\kappa$ for every categorifiable rank-one extension with irrational $d_X$), `Conjecture` is equivalent to $\\kappa\\le2N$ for every such ring, and the implication from the sharp bound to `Conjecture` needs no divisibility | proved (main workflow) |\n"
    "| `SphericalRealization.even_moments_of_violation`, `no_centreDataEven_of_violation` (`EvenBudget.lean`) | **the even-parity chain for violators**: a violator's maximizer $X$ has irrational spherical dimension in every spherical realization $E$, and every `D : CentreDataEven E X` satisfies the moment identities $P_m$, the mass $W$ and the first-moment bound; for a supplied spherical realization $E$ of a violator, if $\\kappa=Nk$ and the maximizer fails the first-moment bound evaluated at $\\dim_EX$ (the bound depends on the spherical root), then `CentreDataEven E X` is empty | proved (main workflow) |")
rep("a categorical exclusion would in addition require constructing `CentreDataEven E X` from the realization.",
    "a categorical exclusion would in addition require constructing `CentreDataEven E X` from the realization.\n"
    "18. **Done (2026-09-29): Theorem 3.19 in its irrational-$d_X$ formulation, as a conditional Lean theorem** (`SharpForm.lean`, main workflow; reviewed read-only by gpt-6-astra, no Lean issues). From `rankOne_budget_iff` and $1\\le\\operatorname{rank}K\\le N$ (the unit lies in $K$, every $d_c\\ge1$): for a rank-one extension with $\\kappa=Nk$ the budget fails iff $k\\ge3$ (`rankOne_not_budget_iff_three_le`), and with $N\\mid\\kappa$ the budget holds iff $\\kappa\\le2N$ (`rankOne_budget_iff_kappa_le`). `conjecture_iff_sharp` states Theorem 3.19 with Dong–Schopieray Lemma 4.3 carried as the named hypothesis `hDS` (for every categorifiable rank-one extension with irrational $d_X$, $N\\mid\\kappa$): `Conjecture` is equivalent to the sharp bound $\\kappa\\le2N$ for every such ring (the report's statement over all near-integral categories is equivalent, since a rational $d_X$ is an integer $n$ with $N=n(n-\\kappa)>\\kappa$; when $\\kappa=0$ the divisibility $N\\mid0$ is automatic, so `hDS` asks no more than Lemma 4.3); `conjecture_of_sharp` is the half that needs no divisibility (the sharp bound implies the conjecture, because a violator is a rank-one extension with irrational $d_X$ and $\\kappa\\ge2N+1$ by `violation_isRankOneExtension`, which now also returns the irrationality). `dimS_not_rational` transfers irrationality from the FP dimension to the spherical dimension of $X$ (both are roots of $x^2=N+\\kappa x$; a rational spherical root would make $d_X\\in\\{q,\\kappa-q\\}$ rational), so the hypothesis of the even-parity bridge is available for every spherical realization of a violator. Not formalized: Lemma 4.3 itself (its proof uses the canonical spherical structure of DS Lemma 4.1 and Dong–Chen–Wang Thm 4.5). `EvenBudget.lean` composes the chain: `even_moments_of_violation` (a violator's maximizer has irrational spherical dimension in every spherical realization, and every `CentreDataEven` for it satisfies $P_m$, $W$ and the first-moment bound) and `no_centreDataEven_of_violation` (for a supplied spherical realization $E$, if $\\kappa=Nk$ and the maximizer fails the first-moment bound evaluated at $\\dim_EX$, then `CentreDataEven E X` is empty; the bound depends on the spherical root and nothing transfers between realizations), the even-parity analogue of `no_centreData_of_violation` for the weakest certificate.")
rep("| Lean: **the even-parity square-moment problem**:",
    "| Lean: **Theorem 3.19 in its irrational-$d_X$ formulation**, conditional on Dong–Schopieray Lemma 4.3 as the named hypothesis `hDS`: `Conjecture` iff $\\kappa\\le2N$ for every categorifiable rank-one extension with irrational $d_X$ (the rational-$d_X$ rings satisfy the bound automatically, $N=n(n-\\kappa)>\\kappa$); the sharp form at ring level (with $N\\mid\\kappa$, budget iff $\\kappa\\le2N$); irrationality transfer to the spherical dimension | proved (`conjecture_iff_sharp`, `conjecture_of_sharp`, `rankOne_budget_iff_kappa_le`, `dimS_not_rational`, §11.5 item 18) | §11.5 |\n| Lean: **the even-parity square-moment problem**:")
rep("Now $kN\\ge3N-r_{\\mathcal D}+1$ iff $k\\ge3$, because $r_{\\mathcal D}\\le N$.", "Now $kN\\ge3N-r_{\\mathcal D}+1$ iff $k\\ge3$, because $1\\le r_{\\mathcal D}\\le N$.")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
wrap_old="  wording corrections and to reclassified field docstrings. `MomentBound.lean` (main workflow): the weights are\n"
assert t.count(wrap_old)==1
t=t.replace(wrap_old, "  wording corrections and to reclassified field docstrings.\n  `MomentBound.lean` (main workflow): the weights are\n")
anchor="  declarations (272 on the three standard axioms, three on fewer).\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Tenth round (same day).** `SharpForm.lean` (main workflow): Theorem 3.19
  as a conditional Lean theorem. For a rank-one extension with kappa = N k
  the budget fails iff k >= 3, and with N | kappa it holds iff kappa <= 2N
  (from `rankOne_budget_iff` and 1 <= rank K <= N). `conjecture_iff_sharp`
  carries Dong-Schopieray Lemma 4.3 as a named hypothesis and shows the
  budget conjecture equivalent to the sharp bound kappa <= 2N for every
  categorifiable rank-one extension with irrational d_X; the half from the
  sharp bound to the conjecture needs no divisibility. `dimS_not_rational`
  transfers irrationality from the FP dimension to the spherical dimension,
  the hypothesis of the even-parity bridge. `EvenBudget.lean` composes the
  chain for violators: irrational spherical dimension, the moment identities
  and the first-moment bound for every supplied interface, and emptiness of
  the interface for a realization in which the bound fails. A fourth
  gpt-6-astra read-only review found no Lean issue in SharpForm and
  EvenBudget and confirmed hDS as an honest rendering of DS Lemma 4.3.
  Twenty-five modules; 288 audited
  declarations (285 on the three standard axioms, three on fewer).

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 10): SharpForm.lean: 1 <= rank K <= N; d_X^2 = N + kappa d_X for the FP dimension; rankOne_not_budget_iff_three_le / rankOne_budget_iff_kappa_le (sharp form: with N | kappa, budget iff kappa <= 2N); dimS_not_rational (irrationality transfers to the spherical dimension); conjecture_iff_sharp = Theorem 3.19 with Dong-Schopieray Lemma 4.3 as named hypothesis hDS; conjecture_of_sharp unconditional half. violation_isRankOneExtension now also returns Irrational d_X. EvenBudget.lean: even_moments_of_violation, no_centreDataEven_of_violation (the even-parity chain for violators; emptiness is realization-specific). Fourth gpt-6-astra read-only review: no Lean issues; hDS confirmed as honest rendering of DS Lemma 4.3 (kappa = 0 case trivial); wording made realization-specific. Twenty-five modules; 288 audited declarations (285 standard axioms, 3 on fewer)." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
