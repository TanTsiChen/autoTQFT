#!/bin/zsh
# Round-13: narrative corrections from the seventh gpt-6-astra review (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
cd "$W"
python - <<'EOF'
import pathlib
def mk(path):
    P=pathlib.Path(path); t=[P.read_text()]
    def rep(old,new):
        assert t[0].count(old)==1, (path, old[:70])
        t[0]=t[0].replace(old,new)
    return P,t,rep
# STATUS.md
P,t,rep=mk('STATUS.md')
rep("(`CentreData`), hence MB for spherical realizations with odd parameters\nconditional on that interface, the even-parity square-moment problem\nconditional on `CentreDataEven`, the first-moment triangle bound, and\nTheorem 3.19 (the sharp form `κ ≤ 2N`) with Dong–Schopieray Lemma 4.3 as a\nnamed hypothesis.",
    "(`CentreData`), hence MB for a spherical realization whose rank-one\nmaximizers all have odd parameters and available centre data, the even-parity\nsquare-moment problem conditional on `CentreDataEven` (moments and mass of\nthe weights on the centre labels other than the unit and the induced-unit\nsummand), the first-moment triangle bound, weak duality against rational\ncertificate functionals, and Theorem 3.19 as an equivalence: the conjecture\nholds iff the sharp bound `κ ≤ 2N` holds for every categorifiable rank-one\nextension with irrational FP dimension, conditional on Dong–Schopieray\nLemma 4.3 as a named hypothesis (the bound itself is not proved).")
rep("from a realization, Lemma 4.3 itself, and the Galois-averaged certificates and\ntail bound of the even-parity exclusions (on paper, checked by exact rational\narithmetic).",
    "from a realization, Lemma 4.3 itself, and the Galois-averaged certificate\nfunctionals and tail bound of the even-parity exclusions (on paper, checked by\nexact rational arithmetic).")
P.write_text(t[0]); print("status ok")
# ROADMAP.md
P,t,rep=mk('docs/ROADMAP.md')
rep("(2) the weak-duality lemma and\nthe Galois-averaged coordinates of roots of unity in `ℚ(√s)`, then the tail\nbound and per-ring certificate checks, so that a conditional even-parity\nexclusion (emptiness of `CentreDataEven`) is machine-checked; (3) a Lean\nconstruction of the centre interfaces from a spherical realization, which needs\na Mathlib theory of the Drinfeld centre, twists and indicators that does not\nexist yet; (4) Dong–Schopieray Lemma 4.3.",
    "(2) the Galois-averaged\ncoordinates of roots of unity in `ℚ(√s)` as certificate functionals uniform in\nthe modulus, then the tail bound and per-ring certificate checks, so that a\nconditional even-parity exclusion (emptiness of `CentreDataEven`) is\nmachine-checked (weak duality, the rational weights and the second-moment\nbranch are already proved); (3) a Lean construction of the centre interfaces\nfrom a spherical realization, extending Mathlib's Drinfeld centre (object,\nmonoidal structure, forgetful functor and braiding exist; simples, twists,\nindicators and the induced unit do not), with the divisibility `N ∣ κ` of\nLemma 4.3 as a prerequisite or an explicit hypothesis of the `CentreDataEven`\nconstruction; (4) Dong–Schopieray Lemma 4.3 itself.")
P.write_text(t[0]); print("roadmap ok")
# report
P,t,rep=mk('docs/reports/multiplicity-budget-conjecture-2026-09-28.md')
rep("gives weights $(b_Z-ka_Z/2)^2$ on the twists with mass",
    "gives weights $(b_Z-ka_Z/2)^2$ on the centre labels other than $\\mathbf 1$ and the induced-unit summand $V$ (the remaining labels) with mass")
rep("the 54 above plus every theorem and definition added on 2026-09-29 (",
    "the 54 above plus the explicitly listed declarations added on 2026-09-29 (not every auxiliary definition or derived theorem has its own entry, for instance `FusionRingData.fpDim`, the pivotal trace and dimension definitions and `NearIntegralCyclotomicData.nearGroup_k_eq_one`; the audit's import closure covers all 26 roots) (")
rep("(295 report the three standard axioms, the two `DimNeZero.lean` non-vanishing lemmas report `propext` only, the definition `squareMomentWeight` reports `propext, Quot.sound`)",
    "(295 report the three standard axioms; the two auxiliary `DimNeZero.lean` lemmas `coevaluation_ne_zero_of_id_ne_zero` and `evaluation_ne_zero_of_id_ne_zero` report `propext` only; the definition `squareMomentWeight` reports `propext, Quot.sound`)")
rep("| `[propext, Classical.choice, Quot.sound]` | all 298 audited declarations (`AxiomsAll15.lean`; three declarations need fewer axioms; two definitions need only `propext`; on v4.24 `FusionRingData.dual_anti_mult` reported only `[propext, Quot.sound]`), including",
    "| `[propext]` | `coevaluation_ne_zero_of_id_ne_zero`, `evaluation_ne_zero_of_id_ne_zero` (auxiliary lemmas in `DimNeZero.lean`) |\n| `[propext, Quot.sound]` | `squareMomentWeight` (definition, `SquareMoment.lean`) |\n| `[propext, Classical.choice, Quot.sound]` | the other 295 of the 298 audited declarations (`AxiomsAll15.lean`; on v4.24 `FusionRingData.dual_anti_mult` reported only `[propext, Quot.sound]`), including")
P.write_text(t[0]); print("report ok")
# campaign
P,t,rep=mk('docs/reports/tqft-multiplicity-campaign-2026-09-27.md')
rep("  certificate checks remain on paper. Twenty-six modules; 298 audited\n  declarations (295 on the three standard axioms, three on fewer).\n",
    "  certificate checks remain on paper. Twenty-six modules; 298 audited\n  declarations (295 on the three standard axioms, three on fewer). A fifth\n  gpt-6-astra read-only review of the top-level narrative (STATUS subsection,\n  roadmap checkpoint, report status rows and axiom ledger) confirmed the\n  counts and the conditional statements and led to wording corrections:\n  Theorem 3.19 is an equivalence, the odd-parity budget quantifies over all\n  rank-one maximizers, the square-moment weights are those of the remaining\n  centre labels, weak duality is no longer listed as remaining, the axiom\n  ledger names its three exceptions, and the audit covers the listed\n  declarations rather than every definition.\n")
P.write_text(t[0]); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 13): fifth gpt-6-astra read-only review of the top-level narrative (STATUS subsection, ROADMAP MB-L, report status rows, section 11.1 axiom ledger): counts (26 modules, 298 declarations: 295/2/1) and conditional statements confirmed; corrections applied: Theorem 3.19 stated as an equivalence conditional on hDS, odd-parity budget quantified over all rank-one maximizers, square-moment weights on the remaining centre labels, weak duality removed from the remaining boundaries, Mathlib's existing Drinfeld centre named, divisibility as prerequisite of the CentreDataEven construction, axiom ledger split into its three exact rows, audit described as covering the listed declarations. No Lean change." | tail -1 | cut -c1-60
git status --short
