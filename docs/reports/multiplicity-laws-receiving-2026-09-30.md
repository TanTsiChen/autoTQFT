# Multiplicity Laws Research Campaign: bounded receiving review

This is a dated intake review, not acceptance of the whole campaign, a new
category, a universal multiplicity theorem or a framework extension. The
research contribution remains attributable to the incoming campaign; the
checks below are subsequent receiving work.

## Sources and disposition

The fixed delivery is `tqft-multiplicity-laws-20260928` at
`9d88e5d821347e3e2399e70dec5e0983b8957a8c`, compared with its shared base
`a115350ad54d248f194120464d588c3cdcc455e9`. The receiving theory source is
`a4bc07ad`. No branch merge or remote publication was performed.

The delta has 57 commits and 238 added/changed files, with 27,011 added lines:
201 campaign-record files, 31 Lean-package files and six documentation/inventory/
task files. There is no net change to the live Python/Julia execution owners.
The campaign README explicitly classifies its programs and delegation records
as inert research material, not live owners or tests. Do not import this tree,
its task state or its roadmap as a framework delivery.

The two principal incoming reports are the
[construction campaign](https://github.com/TanTsiChen/autoTQFT/blob/9d88e5d821347e3e2399e70dec5e0983b8957a8c/docs/reports/tqft-multiplicity-campaign-2026-09-27.md)
and the
[multiplicity-budget study](https://github.com/TanTsiChen/autoTQFT/blob/9d88e5d821347e3e2399e70dec5e0983b8957a8c/docs/reports/multiplicity-budget-conjecture-2026-09-28.md).
They contain research beyond the earlier scalar campaign; the two campaigns'
rank-22 subjects must not be conflated.

| Material | Scientific value | Receiving boundary |
| --- | --- | --- |
| Structured high-multiplicity constructions | Session 03 reports two rank-22/max-2 complete N/F/R presentations; session 04 reports rank-18/max-2 relative local modules; session 07 reports rank-6/max-2 local modules. | Original category/proof and method roots were not supplied in the Git tree or located in the inspected local delivery. Reported PROVED is not yet receiving acceptance. |
| Construction identity and negative results | Exact modular data, proposed permutation/charge-conjugation gauging interpretations, neutral-sector comparisons and failed attempts can guide subsequent research. | Matching modular data is not categorical equivalence or a coherent action witness. Session 19's rank-18/max-2 Z3+3 centre verification timed out: no positive category verdict. |
| Multiplicity laws and reductions | Ring-level restrictions narrow possible counterexamples; indicator moments and rational separating certificates can avoid large missing-data solves in their proved domains. | The universal budget remains a conjecture in the delivery. Scoped certificate arithmetic is reviewed below; no new acceptance/rejection predicate is installed. |
| Lean developments | Explicit fusion realizations, ring reductions, conditional centre/indicator arguments and weak duality are useful research proof material. | Hypothesis audit only here; no independent Lean rebuild. Conditional theorems do not establish their hypotheses. No runtime/build dependency is added. |
| Tool feedback | Earlier empty-optional-input and native-failure feedback problems are relevant framework lessons. | #93/#94 are already addressed in the current PR #96-derived baseline. This intake did not establish another live-owner defect. |
| Tube/string-net research | Session 24's algebraic/model calculations are separate research leads. | Not numerical/model qualification; any consumer interpretation belongs to the full-chain/numerical owners. No implementation is transferred here. |

## Exact arithmetic checks

The external receiving checker reuses the supplied rational certificate and
orbit-coordinate formulas, then independently checks selected coordinates by
direct cyclotomic polynomial reduction. It does not execute the campaign's
search scripts or replay any category verifier.

- **6,432 near-group parameter pairs:** exact integer-radical signs reproduce
  the budget threshold `m <= 2|G|` on the stated grid (`1 <= |G| <= 64`,
  `0 <= m <= 3|G|+2`). This finite control is not a general proof or a
  categorifiability criterion. The rank-two ring `X^2 = 1 + 3X` violates the
  proposed budget, ruling out its use as an unconditional fusion-ring law.
- **14 certificate cases:** seven reported new exclusions, two known exclusion
  controls and five non-refutation controls. All rational branches in the
  supplied tables are covered. There are **816,000** exact functional
  evaluations over orders 1 through 12,000 in ten quadratic discriminants.
  The known exclusions are R(C3,12) and R(C1,2); the other controls are
  Fibonacci, R(C3,3), R(C5,5), R(C3,6) and R(C2,2).
- **Tail arithmetic:** 12,000 totient checks and a nonnegative-coefficient
  polynomial check support the reported totient estimate. The receiving checker
  derives the exceptional squarefree-`q` search limit from that estimate instead
  of inheriting `q < 200`; the largest required limit is 10. All resulting
  cutoffs fit inside 12,000; the largest exclusion cutoff is 4,872. The incoming
  cap therefore loses none of these cases, but is not a general-purpose bound.
- **60 independent coordinate checks:** direct averages in `Q[z]/Phi_L(z)`,
  using an independent Kronecker-symbol implementation, agree for both signs
  and both moments on 15 selected `(discriminant, order)` pairs. Adverse controls
  detect a wrong odd-order squaring sign and an overstrong dual functional.

For the seven reported new exclusions, the minimum dual value and allowed mass
are respectively:

| Ring | Minimum dual value | Mass W |
| --- | ---: | ---: |
| R(C4,12) | 89 | 151/2 |
| R(C2 x C2,12) | 89 | 151/2 |
| R(C4,16) | 134 | 128 |
| R(C5,20) | 203 | 202 |
| R(C6,18) | 575/2 | 339/2 |
| R(Rep S3,18) | 575/2 | 339/2 |
| R(C7,28) | 1022 | 398 |

Each exclusion certificate has maximum value 1 on the complete finite orbit
domain. None of the five controls is refuted; this does not prove their
existence. These checks validate the finite arithmetic and cutoff calculation,
not the entire categorical reduction or a machine-checked all-orders theorem.
The direct polynomial check is independent only on its declared finite sample;
the 816,000 evaluations otherwise use the incoming coordinate formula.

The complete diagnostic took **3.99 s wall**, **93,569,024 bytes maximum RSS**,
with zero swaps, using the existing qualified Python environment and SymPy
1.14.0. This is receiving cost, not a measured improvement of category search.

## Hypotheses that must survive any future use

The proposed budget is `M^2 + M <= D - r + 2`, where `D` is global
**Frobenius–Perron** dimension, not an arbitrary spherical dimension. Ring
reduction, categorical realization, spherical structure, centre identities,
certificate validity and complete-category verification are different claims.

Static inspection of `SphericalBridge.lean`, `SphericalBudget.lean`,
`EvenBudget.lean` and `SharpForm.lean` confirms explicit boundaries:

- `CentreData`/`CentreDataEven` supply centre, indicator and cyclotomic facts;
  their existence for every required realization is not constructed there.
- The obstruction conclusions can assert emptiness of these supplied-data
  interfaces. That is not by itself nonexistence of a fusion category.
- `conjecture_iff_sharp` assumes the named divisibility statement `hDS` and
  reduces the conjecture to another bound; it does not prove that bound.
- The incoming final Lean axiom-audit claim is not independently reproduced in
  this intake. No Lean toolchain was available on the selected environment's
  PATH; no new installation or package dependency was introduced.

The literature supports scoped bridges, not an unconditional budget rule:
Dong–Schopieray's Lemma 4.3 concerns divisibility for near-integral categories
with irrational FP dimension, while Corollary 4.1 supplies a relevant
Galois/pseudo-unitary reduction. Neither is the desired general sharp upper
bound. [Primary paper](https://arxiv.org/html/2407.15955v1).
Ng–Schauenburg Theorem 4.1 assumes a spherical fusion category; its indicator
formula cannot simply be attached to an arbitrary fusion ring.
[Primary paper](https://arxiv.org/pdf/math/0601012).

## Follow-through without framework expansion

1. Request references or a minimal artifact bundle for the session-03
   rank-22/max-2 and session-04 rank-18/max-2 constructions: actual complete
   category bytes, original verification/retention outputs, exact method source
   and helpers, and the corresponding history including typed failures. Do not
   request duplicate environments, full checkouts or whole unrelated databases.
2. Receive those bytes through the existing complete-data, proof and method
   readers. Preserve field/gauge, N/F versus N/F/R, extra-structure premises and
   unresolved identity. Any new proof/reproduction should answer a named gap;
   receipt alone does not require restarting every original calculation.
3. Use the campaign's methods through the existing confined research loop when
   a selected scientific question benefits. Add or repair a shared tool only
   for a demonstrated capability or correctness gap, with affected consumers;
   a new family does not by itself require a new framework owner.
4. Keep broader theorem formalization and novelty assessment as separate
   research, not automatic M3 gates. No unreceived category is forwarded as a
   verified downstream input. Full-chain receives a qualified complete result
   or an actual interface change, not this entire research programme.

The bounded intake is complete; full scientific/category receipt remains open.
The existing fourteen release duties, first-release scope and P1-A/P1-R
priorities are unchanged. There is no production-code, schema, verifier,
database or source-lifecycle-inventory change.

## Evidence and lifecycle

`WORK/theory-multiplicity-intake.PbaSXz3L` retains about **36 KiB**: the actual
receiving checker and log, its runner, and the two selected incoming checker/
output files. The incoming checker stayed byte-identical. Its source is also
recoverable from `9d88e5d8`; no checkout, environment or category database was
copied. The computation completed and its owned passive watcher was retired.
No other session's jobs or files were touched. No full gate, Lean build,
category-proof replay, independent consumer acceptance or publication is claimed.

Focused record checks pass: source lifecycle, scientific-reference structure,
privacy self-test (20 controls), changed-file privacy scan, task-ledger
validation and diff whitespace. These do not add mathematical assurance to the
arithmetic and hypothesis review described above.

## Material availability and framework follow-through — 2026-10-07

**Correction to the handoff wording.** Research material is available. The
unlocated part is the original run products for particular reported categories,
not the contribution as a whole. Remote tips were checked again, without
merging or creating another checkout:

| Delivery | Available material | Remaining receiving scope |
| --- | --- | --- |
| First search campaign, `537ee9198` | Committed programs/reports and the two supplied `tqft_search_20260918_*.zip` archives. Their entry lists were read without extraction. | Preserve its existing receiving scope; do not confuse its rank-22 results with the later multiplicity campaign. |
| Multiplicity Laws campaign, `9d88e5d8` | The committed reports, 201 campaign-record files including 99 Python programs, and the Lean package. | Selected reported complete categories still need their original category/proof and executed method products located and inspected. Research source availability does not imply those products were committed. |
| Wild-methods continuation, `bd79d08fa` | Descends from `9d88e5d8`; its entire added delta consists of four report/status/roadmap/ledger files. The earlier programs remain available unchanged. | Its later mathematical and category claims retain their reported scope; the added records do not supply new original run products. |

The multiplicity campaign records its runs outside the source checkout, under
`$AUTOTQFT_WORK/dsh-runs/tqft-mult-*`, and explicitly says outputs remain
machine-local. Neither a registered campaign worktree nor these original run
directories was found in the inspected local worktrees/shared data locations.
The two supplied archives contain the first campaign, not the later run roots.
This is a location result for the inspected sources, not evidence that the
originals never existed or were deleted. Git can recover committed research
source, but not uncommitted generated source or output from another host.

**Using what is already supplied.** All 99 committed Python programs parse;
two existing invalid-escape warnings are recorded, not suppressed. This is
syntax inventory only, not execution, dependency qualification or mathematical
acceptance. Direct inspection of `scratch/camod.py`, `scratch/ng_exact.py` and
`scratch/s33-34/exact_certificates_check.py` separates useful module/ring
calculations and exact conditional arithmetic from complete category proof.
In particular, ring/module calculations do not construct F/R, finite grids do
not prove a universal multiplicity budget, and certificate use still needs the
categorical hypotheses above. `camod.py` also uses fixed-width NumPy integer
arrays; a future shared exact tool would need a justified input range or an
exact representation, not wholesale promotion of this research script.

**Historical blocker versus current capability.** The continuation's session 91
reports a degree-80 coefficient blocked by the old degree-64 literal interface.
Current method research exposes launch-owned `max_literal_degree` and
`max_literal_bits`; direct exact verification has no such method-intake ceiling.
Five focused existing controls pass in **0.480 s**, covering enlarged bounds
across F/R and auxiliary source/field/basis inputs, actual large-rational method
execution and ordinary verification, malformed literals and reuse under a new
grant. These are intake/selected-loop controls, not verification of the missing
Z11+11 presentation or its degree-160 field. The default remains 64/256 unless
the launch explicitly grants more; inspect `describe` before a large run.
Session 104's expensive field construction and interrupted verification also
remain unresolved for that original input. Supported field-coordinate witnesses
provide a research route, not a demonstrated speedup or completed replay of it.
The focused log is retained with the existing pre-handoff evidence under
`WORK/theory-adversarial-handoff-20261007-nVGwrz/materials-literal-controls.log`.

**Decision.** Continue independent framework receiving and study of the available
programs without waiting for these particular run products. Keep only their
category/claim receiving pending. Locating originals comes before any decision
to reproduce a selected result; neither absence at the inspected paths nor a
research report authorizes rerunning the whole campaign, adopting its code into
the core, or promoting a category claim. This closes material-location and
caller reconciliation, not a full scientific review of all 109 sessions. No
production code, acceptance predicate, dependency, DB or release gate changes.
