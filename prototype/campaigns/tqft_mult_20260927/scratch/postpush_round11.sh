#!/bin/zsh
# Round-11: STATUS.md and ROADMAP.md entries for the Lean track (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
cd "$W"
python - <<'EOF'
import pathlib
S=pathlib.Path('STATUS.md'); t=S.read_text()
anchor="### Repository contraction and scientific evidence\n"
assert t.count(anchor)==1
new='''### Multiplicity budget conjecture and its Lean formalization (2026-09-28/29)

The [multiplicity budget report](docs/reports/multiplicity-budget-conjecture-2026-09-28.md)
states the conjecture MB (`M² + M ≤ D − r + 2` for categorifiable fusion rings),
proves its ring-level classification (Theorem 3.9: a violator is a rank-one
extension `R(K, M)` of an integral fusion ring with `M ≥ 3 FPdim K − rank K + 1`)
and records the categorical exclusions. MB itself is open. The
[campaign report](docs/reports/tqft-multiplicity-campaign-2026-09-27.md) keeps
the session-by-session record.

The formal track lives in `prototype/lean_budget/` (Lean 4, Mathlib
v4.35.0-rc3, claim-scoped; see the report's
[§11](docs/reports/multiplicity-budget-conjecture-2026-09-28.md#11-lean-formalization-plan)).
Proved without `sorry` and audited to the three standard axioms: Theorem 3.9 in
both directions, existence of the Frobenius–Perron dimension, a categorical
witness `Categorifiable R := Nonempty (FusionRealization R)` on Mathlib's rigid
linear monoidal API with relabelling, based-ring-isomorphism transport and
closure under fusion subrings, a pivotal/spherical layer with the dimension
character and rank-one absorption, Corollary 4.5 and Theorem 4.4 for spherical
realizations conditional on an explicit Drinfeld-centre interface
(`CentreData`), hence MB for spherical realizations with odd parameters
conditional on that interface, the even-parity square-moment problem
conditional on `CentreDataEven`, the first-moment triangle bound, and
Theorem 3.19 (the sharp form `κ ≤ 2N`) with Dong–Schopieray Lemma 4.3 as a
named hypothesis. Not formalized: the construction of the centre interfaces
from a realization, Lemma 4.3 itself, and the Galois-averaged certificates and
tail bound of the even-parity exclusions (on paper, checked by exact rational
arithmetic). Every interface field is classified as a literature input, a
consequence, or an auxiliary convention; the conditional theorems assert
nothing about the existence of those data. Development subagents (gpt-6-astra)
wrote and reviewed packages; the main workflow re-verified each by
recompilation, forbidden-token grep and `#print axioms`.

'''
t=t.replace(anchor,new+anchor); S.write_text(t); print("status ok")

R=pathlib.Path('docs/ROADMAP.md'); t=R.read_text()
anchor="### P1-R — physical repository focus and usability\n"
assert t.count(anchor)==1
new='''### MB-L — formal verification of the multiplicity budget

The Lean track under `prototype/lean_budget/` (state in
[STATUS](../STATUS.md#multiplicity-budget-conjecture-and-its-lean-formalization-2026-09-2829),
plan in the report's [§11.5](reports/multiplicity-budget-conjecture-2026-09-28.md#115-ordered-lemma-plan))
proceeds by uniform theorems, not per-ring case studies. Remaining
boundaries, in order: (1) a human specialist's reading of the categorical
reduction of the even-parity exclusions (§4.4); (2) the weak-duality lemma and
the Galois-averaged coordinates of roots of unity in `ℚ(√s)`, then the tail
bound and per-ring certificate checks, so that a conditional even-parity
exclusion (emptiness of `CentreDataEven`) is machine-checked; (3) a Lean
construction of the centre interfaces from a spherical realization, which needs
a Mathlib theory of the Drinfeld centre, twists and indicators that does not
exist yet; (4) Dong–Schopieray Lemma 4.3. Universal MB remains an open
conjecture; no item here mints a categorical exclusion by itself.

'''
t=t.replace(anchor,new+anchor); R.write_text(t); print("roadmap ok")
EOF
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 11): STATUS.md subsection 'Multiplicity budget conjecture and its Lean formalization' (current facts, proved/conditional/not-formalized split) and ROADMAP checkpoint 'MB-L — formal verification of the multiplicity budget' (remaining boundaries in order). No Lean change." | tail -1 | cut -c1-60
git status --short
