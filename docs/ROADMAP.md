# Scope, stages, status — the canonical map

**Audience:** everyone. **Role:** the single canonical view of the project's ultimate scope, its
stages, each stage's design anchors, status, and todo. Decision records live in
`docs/decisions/`; designs in `docs/design/`; this file is the map that places them. It
supersedes the earlier capability roadmap (P0–P4 framing; its anchors ADR 0004–0009 remain the
historical design record of phases I.a/I.c) and supersedes `STATUS.md` as the stage map
(STATUS retains finer phase history).

## 1. Ultimate scope and the three axes

**Ceiling:** any well-defined topological theory of matter, plus its physical realizations. The
mathematical object is an OPEN, TYPED profile family; the verifier is a CLASSIFIER over that
registry (`DISPROVED` = inconsistent only; every self-consistent object is classified), never a
single-profile checker. The project advances along three independent axes:

| Axis | Meaning | Ladder |
|---|---|---|
| Theory breadth | which profiles the classifier covers | (2+1)d bosonic semisimple → fermionic → beyond (higher-d, non-semisimple, …) |
| Verification depth | the grade of each catalogue entry | exact-certified (E2) → independent cross-checks (E3) → machine-formalized (E4, Lean) |
| Realization | physical models realizing the theories | calibration pillars (Levin–Wen factory + bosonic-FQH) → measurement machinery → generic realization search (chiral targets); THEORY ≠ MODEL, separate canon + correspondence edges |

**Master ordering (ADR 0013):** theory side COMPLETE (including multiplicity and the
auto-search proposing new data) → realization side FIRST → demand-pulled profile extensions
(fermionic likely first).

**The deliverable is OUR OWN DATABASE** — the certified-complete classification catalogue,
released as its own open project; every entry self-produced (product/annex separation: no
external data, no external source tags), at its highest reachable grade.

## 2. Stage map

### Stage I — the narrow-TQFT stage (CURRENT)

**Stage boundary (the lead's ruling, 2026-07-23):** Stage I is the NARROW-TQFT stage and
contains BOTH sides — the theory track (Track T, current) and the lattice-realization
track (Track R, entered at the Track-T DONE gate per the master ordering). Realization is
INSIDE Stage I, not a separate stage; the demand-pulled extensions are Stage II. (Earlier
documents briefly numbered realization as "Stage II" and the extensions as "Stage III";
ADRs keep their historical wording — this map is the authority.)

#### Track T — theory side complete (CURRENT)

The claim to be earned: *"a certified-complete classification catalogue of (2+1)d bosonic
semisimple fusion/braided/modular categories (unitary AND non-unitary): every well-defined
object exactly once under the declared equivalence (ADR 0016), every quantifier of the
completeness claim constructively certified, produced autonomously."*

**Scope precision — NOT "UMTC only":** the catalogue's territory is the FULL type lattice —
fusion (no braiding) → braided → {symmetric | premodular | modular} × {unitary | non-unitary},
with pivotal/spherical and balanced/ribbon refinements represented as data-bearing children,
plus balanced-nonribbon children and the NOCAT theorems (rings admitting no categorification). UMTC is
the DEEPEST RUNG, not the scope; the classifier semantics (ADR 0011: every self-consistent
object classified, DISPROVED = inconsistent only) is what makes this a classification catalogue
rather than a UMTC checker. Excluded from Stage I (Stage-II extension material):
fermionic, non-semisimple, higher dimensions.

| Phase | Content | Design anchors | Status |
|---|---|---|---|
| I.a | verifier build & hardening (checker ladder → classifier) | ADR 0009, 0011, 0012; `prototype/jl/src/Verify.jl` | ✅ |
| I.b | verifier validation vs external answer keys (source-local enumeration, object mapping, one-by-one report) | `docs/reports/verifier-validation-report.md` + `validation-campaign-record.md`; signature ledger; `sources/manifest.json` | 🔄 the 2026-07-20 snapshot remains valuable historical calibration (closed loop C 120/120; 3 corpus findings + 1 verifier false-negative), but its 110/564 “union” count was a rank-plus-T-fingerprint join, not object-level entity resolution. Lossless source-row accounting and fail-closed sweep commands have landed. The committed `sources-manifest@v1`, `KacReference@v0`, and first-S-only Verlinde fixture remain historical: regenerate the all-source content pin, retain every Kac source object, check every S block, then build N/S/source-ID mappings to re-close I.b at #45 |
| I.c | solver: partial data → certified completion proposals (propose/verify) | ADR 0006; `Solve.jl` (pentagon + triang.lib fallback, hexagon tier-1, R4 slice certificates) | ✅ per-solution propose/verify in the mult-free window; walls named (deep-real recognition ×36 cats, Hecke tier-2, stdfglm-timeout rings). Presolve-localized positive R4 is replayable, but this does **not** claim the general lower-stratum chart cover, which remains I.f |
| I.d | autonomous production machinery | `docs/design/ring-pipeline.md` (incl. the GENERAL parallelism rules, correctness-first); ring_pipeline v0; verify_parallel + honest TIMEOUT lane; dynamic KB | ✅ #44 machinery CLOSED (2026-07-21): all lanes (N-only / N+F / full-data F_PRESENT / S,T-only Verlinde), v2 ingest with window stamps + gauge classes, inline S2 certificates + witnesses, budgeted campaign driver (spine/edges modes), durable evidence archiving. The historical “46/46” S/T calibration checked only the first S block of each successfully parsed S-bearing ring and did not fail on source parse errors; it is calibration history, not full source-block coverage. The v2 sweep now accounts for every source ring and every S block and must be rerun with the pinned corpus at #45 |
| I.e | own the FIRST quantifier: L0 ring enumerator + exhaustion certificate; search core MECHANICAL, LLM at the rule-evolution gate only | `docs/design/ring-enumerator.md` (incl. the technology-selection verdict + frontier scheduler); ADR 0007/0008 (layered search, search↔verify coupling) | 🔄 multiplicity-free ranks 1–7 have exact deterministic complete-run outputs (1/2/4/10/16/39/43) and corpus reconciliation, but the old counters are not durable/replayed partial-exhaustion certificates. Land subtree artifacts, budget/resume, cover replay, and leaf digests; replay 1–7 before rank 8–9. Multiplicity additionally needs a declared finite rank×maximum-multiplicity window and its own ring enumerator |
| I.f | constructive completeness at every middle quantifier + grade self-description | hexagon completeness certificate; R4 stratification; replayable witnesses; ADR 0017/0018; `docs/design/categorical-refinement-profiles.md`; `kb/registry/profiles.json` | 🔄 C4’s corrected partition is 18 active plus six exact invalidations. Its first frozen no-ingest run admitted and independently replayed 16 active `EMPTY` results, while `R6_035` remained `MEM_BUDGET` and `R7_016`, `R7_027`, `R7_029`, and `R7_038` remained `TIMEOUT_BUDGET`; the whole-set barrier correctly refused harvest. A pre-freeze `R6_035` pilot now closes globally with a replayed v2 hybrid toric branch certificate under the soft 8 GiB profile. The `R7_038` transition diagnostic extracted 256 exact F-table candidates and independently verified one. The next audit exactly identified `R7_016` with `Rep(D_11)` by reconstructing all representations and tensor-character decompositions over `Q(zeta_11)`. The corrected `R7_027` fallback also extracted 256 exact candidates and independently verified one. All three historical NOCAT assertions are invalidated rather than optimized around. `R7_029` now closes by a replayed v3 exact identity in the complete transformed localized ideal; its untrusted modular support proposal is re-solved over `QQ`. Therefore all 18 active targets have individual exact closure evidence, but a new full frozen 18-target run and the 18-plus-six whole-set validation remain required before harvest. Presolve-localized positive vdim and exact F coverage/quotient have landed in code, while strict joint `(F,R)` completeness remains open. Other proof obligations: full-ideal surviving child charts + governed positive fixture; radical/squarefree replay and 18 hex field/time walls; compatible-unitary-structure witness; pivotal/spherical and balanced/ribbon refinement schema/enumeration. ADR 0018 accepts the full child hierarchy; implementation remains open. The historical joint-spine R character had the wrong relative sign: 199 R-spines are quarantined and must be reminted under `equivalence@v1-joint-fr-gauge@2`; 98 F-spines are unaffected |
| I.g | multiplicity capability (spec@v2, equivalence@v2, finite-window first quantifier) | ADR 0018; `docs/design/multiplicity.md` (D3.1-D3.6; quotient route open pending D3.4) | ⏳ (#49), genesis-blocking. `spec@v2` and matrix pentagon controls landed; both currently explicit external multiplicity residuals now have independent exact N-level determinations: rank-5 `(A2)_4` neutral factor and rank-6 `(G2)_3`, both with max N = 2. This makes 2 a provisional external-reproduction hypothesis only. A lossless pinned census must determine `m_external` for the rank-at-most-6 slice before the first window freezes; afterward the project deliberately expands beyond `m_external`, with no permanent finite multiplicity ceiling. Matrix hexagon, matrix F/R controls, and `equivalence@v2` remain open |
| I.h | genesis: debug KB → the product DB (its own open project) | ADR 0003, 0014, 0015, 0016 D7 | ⏳ after I.e–I.g + #45; the layered license decision executes at its triggers |
| I.i | Lean E4 expansion (today: based-ring rung only) | the grade-elevation axis | ⏳ **does NOT block genesis (ruling 2026-07-20)**: entries ship at E2/E3 and upgrade as Lean coverage grows; the DB is versioned ("max grade = released rule-set coverage") |

**THE MASTER METRIC — chain validation by WINDOWS, full-union clearance by GENESIS (the
lead's rulings, 2026-07-22, final form):** the external union is the INSTRUMENT that certifies
the solver-verifier chain; the DB is the chain's product. Three milestones:

**2026-07-25 assurance correction:** the committed “union ledger” is a
rank-plus-T-fingerprint corroboration index. It does not enumerate categorical
objects or prove entity equivalence, so its row counts cannot close the
object-level milestones below. Read “union” in those historical rulings as the
future lossless source-object inventory after entity resolution by source-local
IDs plus N/S/explicit mappings. Until that mapping exists, the old counts are
calibration statistics only.

- **A (chain validated, current window):** for EVERY union element inside the declared
  capability window (mult-free × skeletal × solver reach), BLIND reproduction (zero external
  input) or refutation-with-proof — 100%, zero leaks. Out-of-window rows are NOT debts against
  A: each carries its named boundary (rank>reach / multiplicity / coefficient-field home / …) and the
  capability release that will bring it in-window.
- **B (window expansions):** each capability release (rank 8–9, D3 multiplicity, Hecke tier-2)
  re-closes its ENLARGED union∩window at the same 100% bar.
- **C (genesis):** the FULL union cleared — every element definitive (reproduced / refuted /
  object-level admissibility-verdicted at ANY rank; the object-level check lane is a NECESSARY
  chain-validation component, not annex garnish); honest lanes empty; the DB ships, including
  multiplicity (standing ruling). Out-of-window is SEQUENCING, never permanent exclusion:
  nothing leaks past genesis.

Current truth: rings 353/353; union∩window cats r1–7 verdicted (24 refutation theorems =
20 FR_6_1_0_6 + 4 FR_7_1_2_12 after the convergence wave enlarged the FR_6_1_0_6 finding
from 12 to 20 broken entries — distinct counting from the I.b snapshot's "24 entries",
which summed three findings including the GH pairing rows); the
blind production run HARVESTED (audited chain: 14 rings ingested — R3_003 + R5_011 solved
with braidings, 12 historical engine-cited NOCAT records; **C4 ruling 2026-07-24:**
all historical debug NOCAT records require current evidence-validity plus global proof replay.
The first frozen no-ingest wave stopped fail-closed after exposing proof-extraction walls; no
harvest or ingest occurred. Exact full-determinant replay now closes `R6_003`, while exact
fusion-category counterexamples invalidate `R6_013`, `R6_015`, `R6_026`, `R7_016`, `R7_027`, and `R7_038`. The corrected v2
manifest binds the remaining 18 active ring/spec/N-payload identities and all six exact
invalidation events as one disjoint historical partition. The running e52 snapshot still
contains `R6_026`, so it is audit-only. A pre-freeze v3 global-membership pilot now closes
`R7_029`, the last active individual diagnostic; a corrected no-ingest campaign and whole-set
harvest remain pending);
the 75-ring unresolved tail = the named wall set,
64 TIMEOUT + 11 memory-wall RUNNER_ERROR, quarantined and routed to the knife line by the
lead's 2026-07-23 stop ruling — blind budget-doubling was rejected as the next algorithm,
not as permission to shrink scope; every row remains an explicit unresolved capability
obligation); out-of-window rows awaiting per-row boundary annotation (the
452-row repair — "correct vocabulary" = the honest wall/verdict labels of ADR 0011:
TIMEOUT / UNSUPPORTED / frontier classes, never refutation).

**PRODUCTION vs VALIDATION — the five firewalls (the lead's question, 2026-07-22):**
construction/discovery and union-validation are separated by MODE (production touches zero
external data; answer-key is the only place it exists), ARTIFACT (product DB, zero external
tags, vs annex ledger), CLAIM TYPE (intrinsic completeness certificates vs relational coverage
verdicts), DATA FLOW (external data never enters NOR STEERS production), and CAUSALITY
(validation strictly downstream; a chain bug it exposes returns ONLY through the
rule-evolution human gate, then a from-zero rerun). The decisive clause: the FINAL #45
clean-room run is union-blind EVEN IN SCHEDULING — its input is scope parameters (profile ×
rank window) alone, so union coverage is a THEOREM of window-completeness, never a target
aimed at; development-time union-informed scheduling is legal scaffolding that the final run
dismantles. The end state: the regenerated DB is checkable ON ITS OUTPUT ALONE (certificate
replay — witnesses, windows, audits, the annexed validation record), earning the same
hand-off-able confidence we today grant the external corpora, by a stronger mechanism: every
claim ships with its independently replayable proof.

**REFUTATION EPISTEMICS (the lead's safeguard, 2026-07-22):** THE PRIOR (lead's calibration): external DBs are
HIGHLY reliable — beyond a limited number of usually-OBVIOUS typos, their confidence is very
high. Therefore on ANY mismatch the FIRST hypothesis is OUR-SIDE error (parse / convention /
recognition / checker — our caught false-negative FR_7_1_2_11 is the standing proof), and the
self-suspicion checklist runs to exhaustion with recorded artifacts BEFORE a refutation may
even be drafted. A refutation must additionally fit the TYPO SIGNATURE — localized at the
CAUSE level (one value, one pairing, one upstream script slip replicating over a family), never
a diffuse systematic disagreement; diffuse mismatch defaults to "disputed, undecided —
suspected our-side" even when we cannot find our bug. This prior is also what makes the union a
certifying instrument: agreement with a high-confidence corpus is strong evidence FOR the
chain. Refuting external data remains our HEAVIEST claim class. Every refutation carries a machine-generated DOSSIER (refutation-dossier@v1: judged data
+ sha, declared convention mapping, the violated equation instances with all substituted
values, residual magnitudes vs sibling-pass controls, recognition certificates, the swept
convention variants) and a CONFIDENCE GRADE: REFUTED-DATA-INTERNAL (convention-independent
contradiction, e.g. byte-identical F between passing and failing siblings) >
REFUTED-CONVENTION-ROBUST (fails under every swept conventional variant) > REFUTED-AS-PARSED
(fails under our declared mapping only — NOT a refutation verdict at all: it is an honest
disagreement that the MACHINE, at judgment time, must escalate through the ladder
(data-internal contradiction search, then the full convention-variant sweep); whatever cannot
climb to the top two grades is MACHINE-classified "disputed, undecided" into the unresolved
register — never left hanging as "refuted" for a human to finish). The escalation ladder is
PART OF THE REFUTATION PATH, executed at judgment time, not deferred work. The HUMAN EXPERT
REVIEW of the findings book at the GENESIS gate (a checklist item, not a new gate) then
CONFIRMS strong-grade dossiers — if the review has to complete our work, that is itself a
process defect. Refuted data is never deleted: row + dossier live in the annex permanently.
The dossier retrofit is DONE (fixtures/refutation_dossiers.json): all three findings
graded at the top two levels — FR_6_1_0_6 REFUTED-DATA-INTERNAL, FR_7_1_2_12
REFUTED-CONVENTION-ROBUST, the GH pairing-misprint REFUTED-DATA-INTERNAL; the
convention-sweep station and the dossier emitter live in the refutation path.

**Enforcement — the NO-LEAK audit (`prototype/coverage_audit.py`):** every tracked set must
partition into DEFINITIVE + NAMED-DEFERRED with zero third-state items; the audit is RED until
then, red audits block step closures and the DONE gate, and the red list IS the todo inventory
(no progress claim outranks it).

**Track-T DONE gate:** every declared multiplicity-free and bounded-multiplicity ring window is
self-enumerated with replayed exhaustion evidence; F, braiding, and ribbon-refinement
completeness are constructive; compatible unitarity is classified without conflating it with
pseudo-unitarity; the final equivalence-version spine is reminted; the E2E clean-room replay is
green; genesis ships; and object-level external validation is archived as the FINAL annex
report. At this gate: the post-completion stack review (#40), the license
execution, and Track R opens.

#### Track R — realization side (enters at the Track-T DONE gate)

Design owners: [design/realization-protocol.md](design/realization-protocol.md)
(verification architecture: RV0–RV4 ladder, S/T extraction and finite-size protocol,
bias defenses, proposal P-ladder and search engine, contracts plan) +
[design/lattice-verifiables.md](design/lattice-verifiables.md) (data inventory; the
modular-data-level bar).

Shape: the two CALIBRATION pillars — Levin–Wen factory from OUR certified F-data
(achiral: exact Z(C) answers) and the bosonic-FQH pseudopotential family (chiral:
Laughlin-boson → SU(2)_2 → SU(2)_3 ⊃ Fibonacci) — calibrate the measurement machinery;
**exactly-solvable models are calibration objects, never search targets (the lead's
ruling, 2026-07-23)** *[refined 2026-07-24: the "never" binds NEW-framework searches;
SINGLE exactly-solvable models are an active bounded search lane, and serendipity
flags run on every model — the three-tier stance in realization-protocol.md]*. The
Track-R deliverable is the numerically adjudicated GENERIC realization: family +
coupling-region proposals through a multi-fidelity funnel (anchor-and-deform first),
phase established by measurement, not theorem. Numerics via
untrusted proposers with two independent implementations (ITensor/TeNPy; licenses
verified Apache-2.0, pin `physics-tenpy>=1.0.4`); the lane's "verified" = scoped
numerics (the lane-relative bar); its closed loop: exact theory-side Drinfeld-center
modular data is the self-produced answer key; the mechanically enumerated MS-ambiguity
table is the honest identification boundary. Realization canon separate from the theory
canon; correspondence edges are DB content. Contract discipline: the model-profile
registry (statistics-agnostic envelope + `qudit@v2` + `orbital@v1`) with
numerics-plan / extraction / correspondence @v1 siblings.

**Final-goal canon (rulings of 2026-07-24, owner realization-protocol.md §1b):**
REALIZATION COMPLETENESS relative to the catalogue — per entry, (a) a certified
realization at a named tier (LW/QD | Majorana | **Walker-Wang-boundary** [ADMITTED as
a distinct tier: bulk-exact + boundary-measured two-segment certificate; a finite slab
has net c = 0, so no upgrade to standalone — the tier stays separate forever] |
generic), or (b) a theorem-backed obstruction certificate, or (c) honest
NAMED-DEFERRED. Generic models are the scientific core; the cold-atom-realizable
subclass is the flagship. The **wire-compiler** is authorized at design level as
INFRASTRUCTURE subordinate to the main goal of proposing genuinely NEW lattice models.
**T-WITT** (authorized, ledger): the Lagrangian/Witt scan builds the LW-reachable vs
beyond-region campaign map (annex-first). The **effective-theory design is CONVERGED**
(master invariant: ET existence/quality never affects verification or its confidence
tier; six bias channels with named defenses; the ET-guided vs direct/blind LANE
EXPERIMENT adjudicates ET's generative value — never a premise).

### Stage II — demand-pulled extensions

Fermionic first (likely; fermionic FQH is the registered demand-driver — the bosonic-FQH
calibration pillar stays inside Stage I, electrons do not), then further well-defined
profiles. Clarified 2026-07-24: "fermionic" here means the INTERPRETATION and
REALIZATION layers (spin-TQFT bridge, 16-fold-way quotients, fermionic lattice
profiles); the CLASSIFICATION of super-modular / slightly-degenerate categorical
data — bosonic categorical objects with Müger center sVec — is v1 content already
(CORE_MODEL profile graph, det S = 0 branch). Each extension = a profile-registry addition on BOTH sides (the fermionic
lattice model-profile is designed together with the fermionic theory extension, never
before it) + rule releases + catalogue growth through the SAME machine; the general
parallel rules, the contracts, and the equivalence-convention versioning are already
stated generally for this.

## 3. Cross-stage infrastructure

| Item | Status |
|---|---|
| Mechanization (no human/LLM in the data path, incl. transfer; logs never data carriers) | ✅ operative; log-bridge retirement pending |
| General parallelism rules (correctness first; committed machinery only; jobs = mechanical default, recorded) | ✅ codified + instantiated |
| Contracts (spec / verdicts / ring_result / kb-entry @v1) | ✅; schema evolution via the rule-evolution gate |
| Dynamic KB (intent-first events, plan-then-commit, idempotent) | ✅ storage/event machinery. F-spine canon remains valid. R-spine canon is ❗QUARANTINED after the relative gauge-character sign correction: all 199 historical R-spines and their edges require remint, and `kb_index` excludes them until stamped `equivalence@v1-joint-fr-gauge@2`. Current canonical audit: 98/297 spines are current, 199 are named-deferred; entry membership is 387 definitive + 4848 named-deferred + 325 unaccounted out of 5560. Together with 18 unadmitted historical NOCAT rows, `coverage_audit` is intentionally RED with 343 leaks. The previous 1012/5235 and GREEN metrics are historical only. The committed source manifest is also historical v1 and must be regenerated under the all-source content-pin contract |
| Timing/telemetry (advisory, never trust-chain; env-stamped, no identifiers) | ✅ v1; keycount×degree buckets + peak-RSS + contention flags pending |
| Certificates program (trust decoupling; minimal permissive checker) | 📐 direction fixed (ADR 0013); replayable witnesses start in I.f |
| Two human gates only (rule evolution; genesis) | ✅ operative |
| Remote/cluster execution (registered 2026-07-22, after the OOM crash showed one machine's ceiling) | 📐 design due BEFORE step 8: the ten parallel rules apply verbatim (scheduler limits REPLACE the local watchdog; walltime = budgets; snapshots/resume/single-writer port as-is); the certificate architecture makes the cluster UNTRUSTED COMPUTE (everything remote is a proposal, replayed locally); control plane = the local agent orchestrating over SSH (submit/poll/harvest), never touching data content — the mechanization red line unchanged |
| Licensing (engine GPL-forced / trust-face MIT / DB CC-BY) | decided in layers; EXECUTES before repo-public or the first external contribution |

**The two enterprises (kept from the original roadmap — still the governing economics):**
populating the DB to the current ceiling is an automated, compute-bounded activity; RAISING the
ceiling — authoring profiles, rules, and formal checkers — is the human effort and the critical
path. The reachable grade of any entry equals the coverage of the released rule/checker library
(ADR 0001 D6); the rate limiter is the rule library, never compute.

**The north-star success metric (FIXED, lead ruling 2026-07-24; supersedes the open
example list in STATUS.md):** per lane, the two-component criterion **saturation x
autonomy**, both components mechanically measured —

- **Theory lane (Track T):** ceiling = the released rule/checker library; an entry's
  reachable state = its verification grade under that library. SATURATION = 100% of
  entries at their reachable grade (DEFINITIVE + NAMED-DEFERRED with a mechanical
  reason, zero third-state — exactly `coverage_audit` green, which is already the
  enforcement). AUTONOMY = non-gate human events per production wave = 0 (ledger
  event classification; the only human events are the two constitutional gates).
- **Realization lane (Track R, activates at the Track-T DONE gate):** ceiling = the
  released INSTRUMENT/CONSTRUCTOR library (RV-ladder tiers, calibrated extractors,
  tier constructors LW/QD | Majorana | WW-boundary | generic); an entry's reachable
  state = one of the three completeness outcomes (certified-tier realization |
  theorem-backed obstruction certificate | NAMED-DEFERRED with a mechanical reason).
  SATURATION = every entry in one of the three states at the current instrument
  ceiling, zero third-state. AUTONOMY = the same two gates; measurement campaigns
  are machine-run end to end. The rate-limiter statement generalizes: the
  realization lane's limiter is the instrument/constructor library, never compute.

PROGRESS = the ceiling itself rising (rule/instrument releases — the human critical
path), with the machine re-saturating automatically after each release. The unified
north star: both lanes saturated at their released ceilings with zero non-gate human
events, in the master order (theory lane first).

## 4. The problem register (identified during development; every item named, none unknown)

**Science/capability walls** (window-relative, honest lanes carry them):
W1 Groebner-timeout rings (FR_4_1_0_6, FR_5_1_0_6/7/10, FR_5_1_2_4; FR_7_1_2_12 de-listed —
refuted CONVENTION-ROBUST; the production rank-6/7 wall tail — 75 quarantined rings — is the
same wall class) — **knife state 2026-07-24 (ledger T-ASYS4 seq 73-87)**: the PRESOLVE knife
LANDED (solitary-linear + unit-monomial binomial elimination localized at the 1x1-block
units, cheap-first threshold ladder, budget stop, target-size gate; exact, bijective,
regression-gated); R6_012 falls 2979 → 264 variables (fixpoint) and 7/10 sampled wall rings
land far below the ~300-variable line; msolve tested as the untrusted engine lane
(sign-aware rendering, generic-linform parametrization parsing) — on the 8 GB origin
machine both general-purpose engines stay walled by GENERATOR MASS (msolve memory, Singular
time). The trace-bound all-M1 localized-completeness path has landed for reduced positive systems;
the remaining walls require structural reduction or bigger-machine runs per the probe runbook.
HOMOTOPY
CONTINUATION stays registered as a further untrusted proposer (certified path-tracking,
exactify + checker certify, COUNT settled by algebra/witnesses); W2 deep-real recognition (36 cats,
probe-certified beyond deg 24) → D4; W3 non-spherical pivotal terminal verdicts (6 entries) →
D2/#51; W4 unresolved hexagon coefficient-field homes → higher-conductor search + Hecke tier-2;
W5 rank 8–9 enumeration scale
(external counts 96/142) → incremental associativity, sound symmetry pruning, then durable
subtree artifacts/budget/resume/replay; the current in-memory prefix partition alone supplies no
partial-exhaustion certificate. Separately, the historical FR_8_1_0_1 spine mint timed out at
7200s (128 parents × 4096 children); its harvested F-orbits remain useful, but all historical
R-spines are quarantined after the joint-action correction. W6 multiplicity → S4/#49;
W7 STRATA scaling — BROKEN by the bounded-membership knife (2026-07-21): degree-bounded std + lift_std-tracked cofactors certify emptiness in seconds where the full Groebner ran 2h+ (FR_4_1_0_4: 14/14 pivots at degBound=2, s=1; every released witness engine-free replayed 353/353). The released gen-3 fixture remains honestly 19/23 with four TIMEOUT rows. A later no-ingest audit closed all four using db<=8, s<=16 and eight replayed per-pivot witnesses; deterministic routing now uses per-pivot for at most two residual pivots and product-first otherwise. A governed replacement campaign is still required before the fixture or KB state changes.

**Trust residuals** (closure paths fixed): T1 Singular inside the completeness-claim trust base
→ witness@v1 IMPLEMENTED (emit + engine-free replay, roundtrip-proven with negative controls;
`docs/design/replayable-witnesses.md`) — residual shrinks to radical-path claims (engine-cited,
recorded per certificate) until squarefree witnesses land; T2 encoding
common-mode → E3 dual implementations continuing, Lean E4 the final seal; T3 the strata
certificate's bubble saturation is a CONSERVATIVE lower bound — an honest not-certified is
possible where full-determinant saturation would certify (sharpening option recorded).

**Engineering debts** (named; none block science): structured gauge-class field (schema
evolution), quarantine durable archiving, log-bridge retirement, verify_phase →
verify_parallel, cross-lane rung-0 differential test, canonical JSON serialization in
emit_spec, timing profile keycount×degree buckets + peak-RSS + contention flags, sysimage +
Manifest-hash rebuild discipline; NEW (2026-07-21): `s2_certify` per-item budgets — the serial
campaign driver has no TIMEOUT lane, so one heavy strata ring stalls the whole generation
(observed: an ungauged rank-4 saturation running 40+ min); the next campaign generation gets
per-item budgets + resumable skip-done, per the honest-TIMEOUT machinery already in
`verify_parallel`.

**Execution harnesses of the remaining steps** (parallelism rule 9: named in the plan, never
improvised at launch): spine minting + witness replays + certificate sweeps → `s2_campaign.py`
modes (per-item process + budget + resume); #50 production regeneration → `ring_pipeline --jobs`;
rank-8/9 enumeration → durable subtree jobs only after their artifact/replay contract lands;
D4 recognition + e2e clean-room → `s2_campaign`/
`ring_pipeline` respectively. Serial runs only as validation-scale smoke tests.

## 5. Current position and near-term order

**Inside Stage I Track T — the historical I.b calibration is preserved, but object-level I.b
re-closure and I.e/I.f/I.g remain open** — the pivot from *"prove the
instrument is right"* (the validation chapter; the v2 re-verify + convergence wave + FINAL
report close it) to *"the instrument produces OUR catalogue"* (the production chapter; the
S-track).

Authoritative theory order:

0. freeze the completed semantic audit and regression suite with stale R-spines and
   signature-only external proxies quarantined. ADR 0018 accepts the refinement hierarchy
   and the no-permanent-cap multiplicity policy; `max N=2` remains only the current
   source-reproduction hypothesis;
1. freeze and run the corrected 18-target C4 campaign no-ingest, validate the 18+6 partition,
   and perform one controlled harvest. An exact-positive F-table ends an individual NOCAT audit
   as non-ingestible `COUNTEREXAMPLE`; it does not trigger R4/hexagon work or masquerade as an
   all-F enumeration;
2. implement/replay the full-ideal surviving child-chart route and cross-chart quotient;
3. replace the governed positive-strata fixture;
4. close multiplicity-free braiding completeness (field homes, squarefree replay, strict joint
   quotient) and validate the corrected R-spine mint;
5. implement compatible-unitary evidence and the approved fusion-parent
   pivotal/spherical plus braided-parent balanced/ribbon refinement profiles;
6. land durable L0 exhaustion artifacts, replay ranks 1--7, then enumerate ranks 8--9;
7. run the pinned rank-at-most-6 source multiplicity census, freeze `m_external`, then
   complete D3 in the corrected order through `equivalence@v2`, bounded
   multiplicity-ring enumeration, external-slice re-close, and higher-cap discovery windows;
8. complete pinned external source enumeration and object-level entity resolution;
9. remint the final spine, freeze the full snapshot, and execute #45 as a layered clean-room
   regeneration.

Lean (I.i) proceeds in parallel as grades allow; it cannot substitute for any missing quantified
coverage above.

Current gate baseline (2026-07-25): `coverage_audit` is deliberately RED, not a production
regression. Its 343 leaks are the audit-set sum of 18 historical NOCAT records lacking current
global proof admission and 325 entries outside current spine membership. The 199 stale R-spines
and their 4848 otherwise uncovered members are named-deferred rather than falsely counted as
current identity evidence. A future green result must be earned by recertification, remint, and
actual membership closure; changing the audit partition to hide these obligations is forbidden.
