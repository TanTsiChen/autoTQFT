#!/bin/zsh
# Round-14 documentation update (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/GaloisAverage.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
n='prototype/lean_budget/GaloisAverage.lean,claim-scoped'
if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("and `MomentDuality.lean` (weak duality for the square-moment problem) in the repository.",
    "`MomentDuality.lean` (weak duality for the square-moment problem) and `GaloisAverage.lean` (the Galois average over an intermediate field and the rational coordinate $\\mu(m)/\\varphi(m)$ of the average of a root of unity) in the repository.")
rep("with all twenty-six modules: `lake build` gives \"Build completed successfully (8993 jobs)\"",
    "with all twenty-seven modules: `lake build` gives \"Build completed successfully (8994 jobs)\"")
rep("`AxiomsAll15.lean`, which issues `#print axioms` for 298 declarations (295 report the three standard axioms;",
    "`AxiomsAll16.lean`, which issues `#print axioms` for 305 declarations (302 report the three standard axioms;")
rep("the two `EvenBudget.lean` theorems and the ten `MomentDuality.lean` declarations). Summary:",
    "the two `EvenBudget.lean` theorems, the ten `MomentDuality.lean` declarations and the seven `GaloisAverage.lean` declarations). Summary:")
rep("the audit's import closure covers all 26 roots)", "the audit's import closure covers all 27 roots)")
rep("| the other 295 of the 298 audited declarations (`AxiomsAll15.lean`;", "| the other 302 of the 305 audited declarations (`AxiomsAll16.lean`;")
rep("($t=\\sum_{c\\ne X}d_c\\nu_2(c)$, the branch structure of §4.4) | proved (delegated to gpt-6-astra, re-verified) |",
    "($t=\\sum_{c\\ne X}d_c\\nu_2(c)$, the branch structure of §4.4) | proved (delegated to gpt-6-astra, re-verified) |\n"
    "| `galoisAverage`, `galoisAverage_apply`, `galoisAverage_algebraMap`, `trace_galoisAverage`, `trace_galoisAverage_primitiveRoot`, `rational_coordinate_galoisAverage`, `galoisAverage_smul_ratCast` (`GaloisAverage.lean`) | for a number field $L$ and an intermediate field $F$, the Galois average $\\operatorname{avg}_F(x)=\\mathrm{Tr}_{L/F}(x)/[L:F]$ is $F$-linear, fixes $F$, and satisfies $\\mathrm{Tr}_{F/\\mathbb Q}(\\operatorname{avg}_Fx)/[F:\\mathbb Q]=\\mathrm{Tr}_{L/\\mathbb Q}(x)/[L:\\mathbb Q]$; for a primitive $m$-th root of unity this is $\\mu(m)/\\varphi(m)$, and **for a quadratic $F$ with a trace-zero basis element $\\theta$ (e.g. $\\sqrt s$) the rational coordinate of $\\operatorname{avg}_F(\\xi)=a+b\\theta$ is $a=\\mu(m)/\\varphi(m)$**, the rational part of the coordinate formula of §4.4 (*Tail bound and exact certificates*), independent of $F$ | proved (delegated to gpt-6-astra, re-verified) |")
rep("(b)'s first lemma is in Lean;",
    "(b)'s rational coordinate is in Lean in general (`rational_coordinate_galoisAverage`: the Galois average over any quadratic subfield has rational part $\\mu(m)/\\varphi(m)$, from `trace_primitiveRoot_div_finrank` and the tower law of traces, `GaloisAverage.lean`);")
rep("Not yet in Lean: the Galois-averaged coordinates (the certificate functionals $\\Lambda_i$ as coordinate maps of $\\mathrm{Tr}_{L/F}/[L:F]$, uniform in $M$), the tail bound and the per-ring certificate checks.",
    "Not yet in Lean: the $\\sqrt s$-coordinate of the Galois average (the induced quadratic Gauss sum and its bound $\\lvert b\\rvert\\le h/\\varphi(m)$), the certificate functionals as coordinate maps uniform in $M$, the tail bound and the per-ring certificate checks.")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  declarations rather than every definition.\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Fourteenth round (2026-09-30).** `GaloisAverage.lean` (delegated to
  gpt-6-astra, re-verified): the Galois average over an intermediate field F
  of a number field L (Tr_{L/F}/[L:F]) is F-linear, fixes F, and its trace
  to Q agrees with the full normalized trace; for a primitive m-th root of
  unity this is mu(m)/phi(m), so for a quadratic F with a trace-zero basis
  element the rational coordinate of the average of any root of unity is
  mu(m)/phi(m), independently of F. This is the rational part of the
  coordinate formula behind the certificates; the sqrt(s)-coordinate (Gauss
  sums), the tail bound and the per-ring checks remain on paper.
  Twenty-seven modules; 305 audited declarations (302 on the three standard
  axioms, three on fewer).

''')
P.write_text(t); print("campaign ok")

S=pathlib.Path('STATUS.md'); t=S.read_text()
old="wrote and reviewed packages; the main workflow re-verified each by\nrecompilation, forbidden-token grep and `#print axioms`.\n"
assert t.count(old)==1
t=t.replace(old, old+"The track was frozen at twenty-seven modules on 2026-09-30 and recorded as a\nshowcase milestone of the formal-verification workflow (user decision);\nfurther Lean packages are not planned, and the unformalized items above stay\nlisted as boundaries.\n")
S.write_text(t); print("status milestone ok")
Rm=pathlib.Path('docs/ROADMAP.md'); t=Rm.read_text()
old="(4) Dong–Schopieray Lemma 4.3 itself. Universal MB remains an open\nconjecture; no item here mints a categorical exclusion by itself.\n"
assert t.count(old)==1
t=t.replace(old, old+"Frozen 2026-09-30: the twenty-seven-module state (report §11) is the recorded\nmilestone of this track; the boundaries above remain open and are not\nscheduled unless a later decision reopens the track.\n")
Rm.write_text(t); print("roadmap milestone ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 14): GaloisAverage.lean (gpt-6-astra, re-verified): galoisAverage F = Tr_{L/F}/[L:F] as an F-linear map fixing F; trace_galoisAverage (tower compatibility); trace_galoisAverage_primitiveRoot (= mu(m)/phi(m)); rational_coordinate_galoisAverage (rational coordinate of the average of a root of unity over a quadratic field with trace-zero basis element is mu(m)/phi(m)). Rational part of the certificate coordinates; sqrt(s)-coordinate, tail bound, per-ring checks remain on paper. Twenty-seven modules; 305 audited declarations (302 standard axioms, 3 on fewer). Track frozen at this state on 2026-09-30 and recorded as a showcase milestone (user decision); no further Lean packages planned." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
