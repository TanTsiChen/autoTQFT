# Handover — the science, the arc of the design, and the working style

**Audience:** the next contributor (human or agent) taking up this project
**Status:** point-in-time onboarding narrative (written 2026-07-24); NOT a
coordination owner — authority stays where it lives (ROADMAP = map,
ledger = execution state, ADRs = decisions, design/ = designs). This file owns
only the narrative and the working-style distillation.
**Purpose:** enable the next contributor to RECOVER THE WAY THIS PROJECT WORKS,
not merely to continue its tasks. Code status is deliberately thin here — git
history and the ledger are the accurate record.

**Subsequent boundary/status note (2026-07-28):** the current theory product
gate is conjunctive: one certified source-blind discovery plus a repeated
empty-state blind build whose frozen output clears the authenticated union of
the three external databases. This is bounded by released manifests and the
frozen union, not an absolute census. Since this point-in-time narrative was
written, independently replayed source-local universes have landed for the
pre-genesis own canon, AnyonWiki, GHY, and finite Kac v2; GHY retains 22
mapping/adjudication residuals and candidate-bound literature audit remain
open. Literature review begins only after a candidate is frozen, uses general
search tools and human domain review, and records evidence rather than
building a provider-specific search engine. A separate proposal-only artifact
independently replays the GHY residuals as
20 source-listing-authenticated WZW coordinates with Kac necessary-invariant
candidates, one broken locator, and one exact source-field cardinality
conflict. It releases no mapping, source correction, equivalence, product
input, or external-error claim. The conflict now also has a full-record,
two-implementation `external-error-dossier@v2` candidate at strong grade, but
its review is `PENDING`, its evidence is staged outside the repository, and it
is explicitly not release-admissible; those adjudications remain open. The first
finite A1 S1 manifest now supplies exact `N/F/R` at levels
1--4, the category L0 manifest is released for all multiplicity-free based
rings at ranks 1--7, and the first exact category/symmetry cross-path is
released at A1 level 1 after a phase-separated N-only solve and fresh replay.
ROADMAP and the ledger remain authoritative for exact counts and next work;
the older 168-point Kac, S0-only, pre-L0-release, and pre-cross-path bullets
below are historical state. A project-wide scientific-reference policy now
requires inspected sources, precise result locators, hypotheses, and convention
translations near every paper-derived claim. Its first pass corrected the
d-number attribution and bound the current A1, multiplicity, `Rep(A4)`, and
refinement mainlines; terminal exact-algebra and other legacy backfill remains
an explicit cross-cutting task rather than a claimed closure.

**Subsequent external-union semantics note (2026-07-28):** ADR 0031 defines
that clearance over the complete disjoint source-record union. Every
authenticated native assertion must be rederived from a complete exact blind-
product subject; exact category mapping and compatibility-fiber exhaustion are
separate stronger claims. Metadata/source-integrity and scientific-error
dispositions remain distinct, and zero unresolved records is required. This
does not relax product identity: every released product category occurs
exactly once under the declared exact equivalence.

Reading order for a new contributor: AGENTS.md (boot order + invariants) →
this file → docs/ROADMAP.md → docs/PROJECT_CONSTITUTION.md → ADRs 0011, 0012,
0013, 0016 → the design docs of the track you touch → the task ledger
(`python3 scripts/task_ledger.py show`).

---

## 1. What this project is

One sentence: **an autonomous framework that produces a certified-complete
classification catalogue of topological theories of matter — and then realizes
them.**

Precisely: the v1 deliverable is a certified-complete classification catalogue
of (2+1)d bosonic semisimple fusion/braided/modular categories, unitary and
non-unitary, over explicitly declared finite rank-by-multiplicity windows;
multiplicity is inside the completion bar and no finite cap is permanent.
Every well-defined object appears exactly once under the declared equivalence
(ADR 0016/0018), every quantifier of the completeness claim is constructively
certified, and both category-coordinate and symmetry-coordinate production
lanes run autonomously (ADR 0013/0019). The ultimate ceiling is any
well-defined topological theory of matter plus its physical realizations.
Track R first classifies applicability under the released realization profile.
Under the current Hermitian gapped-model profile, compatible-unitary entries
then require a certified realization at a named tier, a theorem-backed
obstruction certificate, or an honest NAMED-DEFERRED; non-unitary entries
remain explicitly outside the current realization profile/theory-only rather
than receiving an automatic LW or WW claim. The proposed typed outcome is
`OUT_OF_REALIZATION_PROFILE`; it is not yet a released schema value. This is realization completeness
relative to a declared profile,
with generic (non-fine-tuned) models as the scientific core and the
cold-atom-realizable subclass as the flagship.

Three sentences of philosophy that govern everything:

1. **The verifier is a CLASSIFIER, never a gatekeeper** (ADR 0011): DISPROVED
   means inconsistent and nothing else; every self-consistent object is
   classified; non-unitary objects are catalogue entries, never rejections.
2. **Verified is lane-relative**: theory-verified ⟺ Lean (E4 apex; the Julia
   exact core is E2, independent cross-checks E3 by the independence
   criterion); lattice-verified ⟺ scoped numerics. No lane borrows another's
   bar.
3. **The rule/checker library sets the epistemic ceiling**: populating the DB
   to that ceiling is automated; RAISING it (rules, profiles, formal checkers)
   is the human critical path. Compute may still be the operational rate
   limiter and must be addressed by algorithms, watchdog policy, scheduling,
   or hardware without lowering the claim. The north-star progress metric is
   fixed (ROADMAP §3): per lane, accounting saturation (100% of entries
   definitively classified or named-deferred under the released library) ×
   autonomy (zero non-gate human events). Track-T DONE is stricter and requires
   the named residuals to close.

## 2. How the design got here (the arc, with reasons)

The order below is the order things were LEARNED, which is the order that
explains the design. Each turn names what forced it.

1. **Checker ladder first** (ADRs 0006–0009). The exact E2 ladder (based ring →
   fusion → braided → modular/UMTC) was built and hardened before any search,
   on the propose/verify split: engines are untrusted proposers, trust rests on
   checkers. Forced by: LLM-era reality — free-form reasoning necks down at
   contracts and validators, never at promises.
2. **Classifier turn** (ADR 0011). The verifier stopped being a UMTC checker
   and became a classifier over an open profile registry. Forced by: honest
   handling of non-unitary objects (Yang–Lee) and a retraction incident whose
   cleanup taught the corpus-wide lesson that verdict vocabulary leaks — the
   "no verdict collapse" invariant (TIMEOUT/unsupported/failure are operational
   states, never refutations) dates from this era and is now mechanical.
3. **Engine turn** (ADR 0012). sympy stalled at the degree-6 primitive-element
   field build; Sage stalled the same way; a layered benchmark decided
   Julia/{Singular, Nemo, Hecke} (deliberately NOT full Oscar). Forced by:
   measurement, not taste. Standing lessons: tooling choices are decided by
   evidence; dependency weight is never a decision axis; "cheap" serves lean,
   never replaces it.
4. **External-corpus discipline.** AnyonWiki and Gannon--Hoehn--Yamauchi are
   online external databases; Kac is a local external database generated by a
   pinned official program and query manifest. All three contribute
   source-local union membership and remain NON-AUTHORITATIVE regression inputs
   behind five firewalls (production runs leave them unset). Common-mode
   provenance changes independence weight, never membership. External source
   capture is immutable; our exact recognition/completion is a separate
   validation-derived layer, and absent source fields are never backfilled. The
   source pins are portable content identities: full captures stay in the
   external-data workspace, machine-local paths never enter the manifest, and
   migration copies the same bytes plus updates env paths rather than
   recomputing expected hashes. A byte change is a new source version, not a
   path repair. The
   refutation prior — on any mismatch, first suspect every our-side acquisition,
   parse, mapping, solver and checker step — produced three historical candidate
   corpus findings. They must be migrated and re-adjudicated under the current
   theorem/replay dossier contract before becoming release claims. The product
   carries no external data (product/annex separation);
   recognition-from-numerics is a validation tool, never a production path.
5. **Completeness as construction** (I.e/I.f). "All k completions" is proved,
   not asserted: enumeration exhaustion certificates, R4 completeness against
   vdim, hexagon completeness certificates, and replayable witnesses that take
   Singular OUT of the trust base (engine-free replay; trust ordering
   witness-replayed > engine-cited > untrusted-corroboration). The master
   metric (ROADMAP §2): window-relative 100% with zero leaks, windows growing
   by capability releases, full-union clearance by genesis.
6. **Scope and ordering** (ADR 0013 + the 2026-07-23 stage ruling). Theory
   complete (including multiplicity and auto-search) → realization FIRST →
   demand-pulled extensions (fermionic = interpretation/realization layers;
   super-modular categorical data is already v1 classification content). Stage
   I contains BOTH tracks; Track R opens at the Track-T DONE gate.
7. **Autonomy machinery** (docs/design/agent-system.md). The committed system
   now supplies both the deterministic execution kernel and the constrained
   strategic controller. `main-agent-state@v1` content-binds every eligible
   ledger action to the released ruleset, coverage state, exact registered
   profile, source mode, and campaign snapshot/item accounting; a tool-free
   main agent copies one action into `main-agent-action@v1`, after which the
   kernel recomputes the state before lease. Invalid, stale or unavailable
   control falls back to fresh FIFO without consuming a task attempt.
   Untrusted sessions and deterministic verb workers still pass through the
   original mechanical adjudicators into a non-canonical proposals inbox;
   lease/retry supervision escalates to a HUMAN-GATE queue. Whether the main
   agent delegates
   topological-data generation to a permanent specialist is an experiment, not
   a foregone role. Exactly two human gates exist (rule evolution; genesis);
   agents never issue scientific verdicts, and canonical state transitions
   remain mechanical. The loop's authority ends at the local commit; PUSH
   stays outside until a fixed graduation criterion is met (ten clean
   supervised cycles → the lead flips the flag).
8. **The algorithm-evolution method, live-fired** (the W1 knife line,
   2026-07-24, ledger T-ASYS4 seq 73–88). When the rank-6/7 pentagon wall
   resisted both general-purpose engines, the answer was not budget but a
   knife: hypothesis → pre-registered falsifier → bounded probes → ledger
   verdicts. Nine probes in one day took R6_012 from 2979 variables to 264
   (solitary-linear + unit-monomial binomial elimination localized at
   1x1-block units), identified the walls as structural (msolve: memory ~
   generator mass; Singular: time), and left a reusable protocol: this is how
   capability problems are attacked here.
9. **Track R design canon + the effective-theory convergence** (2026-07-24,
   docs/design/realization-protocol.md). The realization side was designed
   BEFORE its implementation opens: the tier map (LW/QD | Majorana |
   WW-boundary [distinct, two-segment certificate, never merged with
   standalone] | generic), the exhaustive coverage partition assigned by the
   T-WITT Lagrangian scan, the graded chiral-control list, and the
   effective-theory design with its master invariant — ET existence/quality
   NEVER affects verification or its confidence tier; six bias channels each
   with a named defense; and the LANE EXPERIMENT that makes ET's generative
   value a measured quantity instead of a premise.

## 3. The working style (the actual payload of this handover)

These are not aspirations; each is enforced mechanically where possible and
was paid for with a concrete mistake where not.

**Epistemic discipline**
- Verdict vocabulary is sacred: failure to find is never refutation; TIMEOUT
  is a lane, not a verdict; a probe that returns no reading is an
  instrumentation gap, not a result (the knife line's probe #1 lesson).
- The refutation prior: before claiming anything external is wrong, run the
  dossier ladder against yourself first. A strong claim binds the exact source
  version, record, field/relation and violated theorem, survives the complete
  relevant convention/entity-mapping audit, and replays in an independent
  implementation. A typo signature helps attribution but is not a logical
  requirement; one proven bad record never indicts a whole database.
- Trust is structural, never reputational: engines propose, checkers decide,
  certificates decouple trust from stack choice, witness replay beats engine
  citation. LLM output is untrusted by construction — including your own.
- Honest lanes over silent behavior, always: no silent truncation (a hidden
  top-k is truncation, not optimization), no silent fallbacks, every bound
  and cap logged, every deferred item NAMED with its blocker.

**Method discipline**
- Walls get names and registers (W1–W7); knives get hypotheses with
  PRE-REGISTERED falsifiers; probes are bounded; verdicts land on the ledger
  the same day. "Interesting" is not a verdict; "confirmed on the variable
  axis, refuted on the mass axis" is.
- Scale card before code: write the quantitative envelope (sizes, per-op
  costs, representation-boundary costs, MEASURED machine limits — read
  hw.memsize, never assume) BEFORE implementing anything scale-touching.
  Walls may falsify the card; they never substitute for it. (Paid for: a day
  of probes discovering costs a five-minute calculation would have predicted.)
- Compute policy: design and code at full speed; computation as short bounded
  diagnostics. Escalation is DIAGNOSIS (bounded ladder to discriminate
  compute-bound from wall-bound); attribution is the off-switch — diagnosed
  walls never get budget-doubled, and on the theory side a timeout may
  genuinely be compute-bound, so discriminate before judging.
- Parallelism only through committed machinery (the ten rules); never
  improvise a per-occasion parallel driver.

**Collaboration discipline (how to work with the scientific lead)**
- The lead is the scientific authority and the final reviewer/merger of every
  PR, permanently, at any scale. Two human gates only; everything else is
  mechanical.
- Major design is CO-DESIGNED: one foundational question at a time, a
  carefully reasoned position, the sharp decision point, then STOP for the
  ruling. No canon lands mid-discussion; one coherent rewrite at convergence.
  (Paid for: a day of polished taxonomies shipped faster than they were
  thought, each corrected by the lead.)
- Pressure-test, don't agree. The lead explicitly wants the design attacked,
  not summarized. When the lead corrects you, the correction lands in canon
  verbatim, dated, attributed ("the lead's ruling, YYYY-MM-DD").
- Scope discipline: never propose the minimal slice; scope at the full
  intended ambition and build properly. Never weigh "dependency heaviness";
  choose the most capable tool. Machine resources (RAM, cluster) are the
  lead's to manage — but calibrating your own instrumentation to the actual
  machine is your job.

**Documentation discipline**
- One owner per rule; every other mention links the owner. Supersession is by
  dated ANNOTATION, never deletion (ADRs are records; retraction bleed is a
  named failure mode with a corpus-wide audit history).
- The ledger is the execution record: every campaign, probe, verdict, and
  ruling gets a note the day it happens. Coordination = ROADMAP + ledger;
  there is deliberately no TODO.md.
- Committed content and commit messages are English-only (the privacy
  tripwire); no absolute paths, usernames, or machine identity in anything
  committed. The privacy scan and data-path guards are mechanical; do not
  fight them, they are usually right.
- Bindingness = mechanical enforcement (the normativity regime): prose
  MUST/SHOULD is design-intent until a validator/hook/gate enforces it.

## 4. State report (2026-07-26)

**Done and validated** (details: ROADMAP §2 phase table, reports/):
- E2 exact ladder has strong historical external calibration (three external
  mismatch candidates, one own false-negative caught and fixed). None of the
  historical candidates is a current external-error verdict before v2
  theorem/replay re-adjudication. The current
  source-row parser is lossless, but object-level external entity resolution
  remains open; T/signature joins are not an object union.
- Enumerator: multiplicity-free ranks 1–7 have exact deterministic complete-run
  outputs (1/2/4/10/16/39/43) and corpus reconciliation. They do not yet carry
  released, independently replayed exhaustion certificates. A local proposal
  now supplies canonical immutable subtree artifacts, lossless resume,
  accepted-leaf digests, tamper controls, and a fresh full-cover replayer; it
  still needs review and a clean frozen-snapshot run plus fresh replay through
  rank 7.
- Production machinery: ring pipeline + parallel verify + honest lanes +
  dynamic KB (event-sourced, spine canon, witness program 353/353 engine-free
  replays); blind production harvested 14 rings incl. 12 historical engine-cited
  NOCAT records. **C4 closure (2026-07-26):** all 18 active historical NOCAT records
  now have globally replayed admission under `autotqft-rules@0.2`; six false NOCAT
  assertions are separately invalidated by exact positive evidence.
- Agent system increments 1–5 (loop, supervision, audit kinds, theory-side
  campaign lifecycle, current-state/algorithm/commit closure, and constrained
  main-agent control).
- W1 knife line: presolve knife landed and regression-gated; R6_012
  2979 → 264 variables; wall-tail sample sweep: 7/10 rings far below the
  300-variable feasibility line; engine walls identified as structural.
- C4 replacement work closes the tracked-lift and chart-selection failures on `R5_004` and
  `R6_010`, and the exact full-determinant toric route closes `R6_003`; all pass global
  independent replay under the soft 8 GiB theory profile. A verified exact F-table proves the
  historical `R6_013` NOCAT assertion false, and an append-only validity event records the
  correction without rewriting the object. A separately reconstructed tensor-closed
  `Rep(D(S3))` subcategory proves the same for `R6_015`. The running e52 no-ingest audit then
  produced 24 exact `R6_026` F-tables before its downstream R4-completeness phase crossed the
  soft 8 GiB memory envelope and was recorded as `MEM_BUDGET`; all 24 passed independent exact
  verification, proving that historical NOCAT assertion false as well. A later `R7_038`
  transition diagnostic extracted 256 exact Pentagon tables; one retained table passes both the
  Julia/QQBar and Python/SymPy fusion checkers, so that historical NOCAT assertion is also
  invalidated. The downstream diagnostic's `MEM_BUDGET` occurred after the positive proof and has
  no negative scientific meaning. The next transition audit reconstructed all seven irreducible
  representations of the order-22 dihedral group \(D_{11}\), checked its exact character table
  and every tensor decomposition over `Q(zeta_11)`, and matched all 343 coefficients of
  `R7_016`; hence `Rep(D_11)` supplies a fifth exact counterexample. The corrected
  `R7_027` fallback then extracted 256 exact F-table candidates and independently proved the
  first against every Pentagon equation, supplying a sixth exact counterexample. The
  final `R7_029` diagnostic then proved the complete transformed localized ideal is the unit
  ideal through a replayed `toric-branch-witness@v3`; finite-field support reduction proposed 23
  columns, but `QQ` re-solving and independent replay carry the proof. The formal frozen
  campaign then produced 17 replayed `EMPTY` results plus an honest `MEM_BUDGET` for `R7_029`
  when its worker tree crossed the soft 8 GiB envelope. Resuming that same snapshot at 10 GiB
  reran only `R7_029` and produced the eighteenth replayed `EMPTY`; the resource change altered
  neither the proposition nor the evidence threshold. The 18-plus-six whole-set barrier passed,
  the single writer released `autotqft-rules@0.2`, and all 18 active KB entries were upgraded.
  The completeness audit also restores
  unbounded exact witness fallback, exact saturation exponents, and deterministic full-rank gauge
  fallback after bounded proposer misses. The e52 snapshot remains audit-only; it was not used
  for the controlled harvest.
- Classifier semantics now separate intrinsic pseudo-unitarity from compatible
  unitarizability and stop bare non-pseudo-unitary `(N,F,R)` at the braided
  rung. Strict global braided completeness includes a joint `(F,R)` quotient.
  A relative R-character sign bug was found in the historical spine mint: all
  199 R-spines are quarantined pending remint under
  `equivalence@v1-joint-fr-gauge@2`; 98 F-spines are unaffected.
- Track R has a detailed draft (tier map, WW admission, ET convergence, lane
  experiment), and T-WITT is authorized. The 2026-07-26 audit corrected its
  applicability boundary: physical LW/WW factories require compatible-unitary
  input, while non-unitary entries remain theory-only under the current
  Hermitian realization profile.
- The deterministic full-ideal positive-F atlas is implemented. It replays a disjoint
  support-rank chart cover, every determinant-localized leaf count, rank-deficient residual
  emptiness, terminal exact F checks, and explicit Aut(N)-then-Gauge membership edges across the
  union. A constructed exact ideal supplies the required genuinely surviving child regression;
  the current corpus still has no natural survivor. Eight GiB is only a soft pressure profile and
  is not used by the atlas as a scientific bound.
- The multiplicity lane now has a proposal-only exact parent-witness
  replayer. Given a complete unit-fixing ring automorphism and one invertible
  matrix on every fusion space, it checks every matrix F/R gauge equation.
  Rep(A4) covers its nontrivial `1p <-> 1pp` automorphism combined with a
  non-diagonal `GL(2)` change. An exact scalar-coboundary bridge also
  normalizes full gauges to the checker's strict-unit convention. These prove
  only supplied positive orbit membership and convention compatibility;
  invariant-ring generation, quotient coverage and exactly-once counting
  remain D3.4 obligations.
- The common fixed-`N` D3.4 source scheme is now executable:
  `MatrixFusionScheme.jl` generates every strict-unit matrix F coordinate,
  every pentagon equation, full two-sided associator inverses, and every
  rigidity-bubble inverse without a configured scientific or resource
  truncation. An input outside host matrix-index addressability produces a
  typed capability residual before construction and remains nonterminal; it
  is never clipped or mathematically rejected.
  Rep(A4) has 249 scientific coordinates and 1,461 retained equations in this
  presentation, all exactly satisfied by the independently constructed
  parent. These fixture counts are regression identities, not routing
  thresholds. A proposal artifact now embeds all coordinates and sparse
  equations plus all 19 product-`GL` factors and 48 associator path blocks.
  Fresh Julia regeneration and an independent pure-Python reconstruction
  agree exactly and reject structural, theorem-authority, quotient-authority,
  duplicate-key, and canonical-byte mutations. The artifact expressly
  verifies no quotient-theorem hypothesis and leaves the
  strict-unit-to-full-`G` theorem bridge open. The code does not yet solve the
  scheme, select a quotient presentation, decide negative orbit membership,
  or prove quotient exhaustion.
- The Rep(A4)-ring mini-trial must contain two classes. A second fusion-only
  parent is now built by inserting the nontrivial strictly `Z3`-invariant
  `V4` 3-cocycle into the same explicit representation/intertwiner data. The
  finite cocycle equation and action invariance are exhausted, while
  nontriviality is proved without a finite phase search by restriction to an
  order-two subgroup. Its 123-entry F-table passes the independent matrix
  pentagon; the ordinary and twisted parents have exact indicators `+1` and
  `-1` on the unique dimension-three object. The exact ring test reconstructs
  the `Z3+2` hypothesis and both unit-fixing based-ring automorphisms. The
  Etingof--Gelaki--Ostrik two-class theorem supplies a Rep(A4)-specific upper
  bound. The repository now carries a deterministic, machine-readable
  proposal certificate which binds that theorem and the canonical-pivotal and
  indicator-invariance sources to reconstructed ring hypotheses, both
  selector-free exact-root `spec@v3` parents, their content hashes,
  cohomology identities, the complete two-element ring-automorphism census,
  opposite canonical indicators and exactly-once accounting. A separate
  exact replayer accepts the artifact and rejects eleven one-fault mutations.
  Its release status is intentionally
  `PROPOSAL_ONLY_RULE_GATE_REQUIRED`: it closes the named-ring support
  mini-trial, not the general product-`GL` quotient, matrix solver, child
  quotient or released `equivalence@v2`.
- The first governed positive-strata replacement attempt exposed an emitter regression, not a
  failed theorem: exact bounded membership had already produced `[1]`, after which a redundant
  target lift discarded the available provenance and entered a long Singular wall. Complete
  tracked provenance repaired it, but the next frozen pressure run exposed an overbroad use of
  that route on `FR_3_1_0_3`: more than 24 GB and worse wall time than the previous exact path.
  The corrected router keeps complete tracked provenance on the wider systems, retains exact
  quotient-support lifting above that band, and permits finite-field support only as an untrusted
  proposal followed by fresh `QQ` membership, exact full-width cofactors and independent replay.
  A same-machine A/B rejected broad compaction because saving about 0.15 GiB cost 78 seconds.
  All three pressure endpoints and their seven witnesses replay from `N`. The subsequent frozen
  `ddaf40d` campaign ran with time and memory watchdogs disabled, certified all 23 active targets,
  and produced 21 referenced witnesses. A fresh process replayed all 21, and the whole-set
  validator checked exact target, witness, replay, source and code-snapshot partitions before the
  single writer replaced `s2_w7_campaign.json`. Five W1 main-slice targets remain explicitly
  unresolved; the fixture does not claim either other external source or the three-source union.
- The post-W7 generality gate reviews the full solver-to-certificate-to-verifier
  chain before later theory stages inherit its routing policy. Sparse storage
  and streaming are lossless representations; exact eliminations are
  reconstructible equivalences; Laurent-character hexagon and torus gauge
  quotient are theorem-domain specializations; values such as `6/3/64`,
  tracked width `4096`, lower-quarter modular proposal, near-full promotion,
  and the two-pivot switch are empirically calibrated routes only. They are
  not learned policies, universal constants, or scientific caps. The verifier
  consumes none of them, and route failure remains nonterminal. Exact
  differential regressions include generic-versus-Laurent `Vec(Z2)` counting
  and explicit non-binomial fallthrough. Repeat the generality audit after
  braided/refinement/multiplicity closure and before clean-room regeneration.
- Agent-system increment 4 is closed without enlarging agent scientific
  authority. Current `run_summary.json`, not append-only quarantine history,
  owns wave state; an unrecorded current `UNRESOLVED` is synthesized into the
  residual set. The next-wave verb enqueues strict validation, a finite
  diagnostic retry only for a wholly unattributed positive-budget timeout
  tail, or a wall-bound advisory algorithm proposal. `algorithm-proposal@v1`
  permits only an existing-replayer accelerator or an untrusted proposer
  behind the exact verifier, with complete fallback and a mandatory
  falsifier. The allowlisted knife twin gate passes on the current exact
  controls. A harvest commit is local-only and requires a frozen strict
  whole-set ACCEPT manifest plus SHA-256 coverage of the exact staged set
  through the native hook; it cannot reuse the human data acknowledgement,
  delete files, add an unbound blob, or push.
- Agent-system increment 5 is closed without adding a scientific trust path.
  The main agent selects exactly one content-bound existing action; it cannot
  supply commands, parameters, budgets, profiles, capabilities, writers,
  verifier changes, rule changes, or verdicts. Campaign actions bind the
  resolvable Git snapshot, committed frozen manifest when present, exact
  registry-item count/digest, and current run-summary identity. Blind
  production is ineligible while any external-source variable is set.
  Hermetic controls prove non-FIFO selection, reject capability tampering and
  stale ledger state before lease, and reject invalid campaign identity or
  item accounting. Session delegation is exactly one level to the task's
  pre-registered worker profile; controller failure uses the same FIFO kernel
  and does not burn a scientific-task attempt.

**Not done (the authoritative claim-gated order is ROADMAP §5):**

Do not resume this backlog as one linear precondition chain. The current
scientific milestone is one previously uncatalogued category with complete
exact data at its claimed profile, independent exact replay, candidate-specific
equivalence, and a versioned novelty audit. Exhaustive high-rank tables are not
required for that milestone, but every global census and genesis obligation
below remains required for the stronger catalogue claim.

The immediate order is: run category-coordinate candidate exploration in
already supported exact profiles without making an exhaustion claim; complete
the symmetry-coordinate lane's first full exact `F/R` constructor; send every
positive through the frozen verifier; compile matrix-coordinate, braided,
refinement/unitary, or external-object work only when the selected profile and
claim require it; and accept nothing until clean replay and the scoped novelty
dossier close. `T-DISCOVERY` owns that campaign. The complete task-by-task
classification is ROADMAP §5.1. The detailed bullets below preserve the
claim-required, census, genesis, and maintenance obligations and must not be
read as universal discovery blockers. ADR 0024 fixes the trigger: the selected
proposition, not incidental data presence or implementation reach, compiles the
blocking lane.

The generic Stage-I launch infrastructure is closed: `T-DISC-CONTRACT`,
`T-DISC-POSITIVE`, `T-DISC-AGENT`, and `T-DISC-NOVELTY` implement the
claim-calibrated candidate/campaign contracts, exact first-positive plus fresh
replay, guarded main-agent actions, candidate-centered pair disposition, and a
fail-closed novelty dossier. This does not mean that a novel category has been
found or admitted. A new campaign must be created from the clean commit that
contains these actions. `T-DISCOVERY` may then begin proposal and positive
search while `T-DISC-REFS` independently closes the own-canon, AnyonWiki,
Gannon--Hoehn--Yamauchi, and Kac external-database evidence and mappings.
Candidate-bound literature review is separate and starts only for a frozen
positive; no dedicated literature searcher is part of the repository plan.

Inside `T-DISC-CONTRACT`, ADR 0024, the planning-only
`discovery-claim-registry@v1`, generic `theory-candidate@v1`, 52-entry
claim-specific boundary disposition, and no-ingest
`discovery-campaign@v1` are implemented with adversarial non-escalation tests.
They do not issue a verdict. The dependent implementations now emit only
proposal-authority or exact scoped evidence: a claimed complete presentation
must verify without byte replacement, only declared partial constraints may be
completed, and terminal evidence is replayed in a fresh exact process. The
scoped-novelty branch of the dossier deliberately remains unresolved until
released replayers prove both universe completeness and
record-to-presentation authenticity for every record in scope. A scoped known
match is monotone and needs only one
authenticated record followed by exact equivalence; it does not wait for
unrelated universe closure. Full
source-to-source entity resolution remains later genesis work under
`T-EXT-OBJECT`, not a discovery launch prerequisite.

Do not delete machinery merely because it computes or certifies more than the
current milestone requires. `T-CAP-REUSE-AUDIT` inventories those stronger
capabilities and records their precise proposition, assurance, generality
boundary, future consumer, regressions, and adverse interaction with Stage-1
discovery. Audit a component before a selected claim relies on it;
otherwise retain it for later census/genesis work without forcing it onto the
first-discovery critical path. If it over-strengthens admission or triggers
unrelated global work, split the route with exact differential tests rather
than deleting the stronger capability or bypassing a claim-required check.

- Close multiplicity-free braiding: the exact Laurent-character route has
  closed all 18 historical raw-count timeouts (seven Smith-index systems,
  eleven exact contradictions, 18/18 fresh replays). Carry those counts, the
  trace-form fallback, terminal pair accounting and exhaustive joint-quotient
  membership replay into governed artifacts. Scalar coefficient-field coverage
  is now closed by an exact embedded primitive-field fallback; the finite
  cyclotomic conductor ceiling is only an emitter route, and replay is
  threshold-independent. Run strict global braided completeness and then a
  validation-scale corrected R-spine mint.
- Implement the accepted ADR 0022 design without treating acceptance as
  product activation: release the landed parent-unitarity metric checker and
  explicit pivotal/spherical plus balanced/ribbon predicates only together
  with balanced-to-Drinfeld-induced-pivotal binding, child-specific unitary
  compatibility, complete compatible-metric existence, equivalence, and
  exhaustive child enumeration. The convention-locked lineage primitive and
  positive-dimension theorem application now pass `Z3`, semion, both
  `Rep(Z2)` ribbon children, non-unitary presentation gauges, and
  multiplicity-bearing `Rep(A4)`. The scalar proposal layer now
  independently replays the complete braided-to-fusion stabilizer inclusion,
  every raw-child action square, and lineage descent to child orbits; a
  strict-inclusion pointed `V4` control gives six fusion actions, two braided
  actions, three balanced orbits, and two pivotal orbits. The proposal-only
  `RefinementArtifacts` bundle now persists exact F/R parent envelopes,
  canonical scalar child identities, lineage identities, complete
  Smith-count/quotient evidence, and one completeness identity. Fresh Julia
  replay regenerates the whole bundle; independent Python code replays the
  strict persistence boundary, including the R-to-F parent chain,
  parent-spec based-ring identity, exact claim keys, Smith counts, finite
  stabilizer groups, and complete action/quotient-lineage graphs. Z3 gauge/relabel
  invariance, conjugate-parent separation, rank-one empty coordinates,
  complete empty child sets, and mutations pass. This is not an independent
  mathematical implementation or a released product profile. The direct
  atomic unitary-child witness, complete metric existence, profile release,
  historical migration, product wiring, and multiplicity
  `equivalence@v2` remain open. Certified scalar quotient APIs derive the full
  F/R key universe from `N` and fail closed on any caller-selected partial
  coordinate set.
- Implement the accepted ADR 0023 design without treating acceptance as
  product activation. Preserve full exact identity envelopes and
  different-object-envelope collision quarantine while adding the canonical
  saturated gauge-lattice basis, registry-fixed identity domains, exact
  F-parent/event-subject/reference closure, object-versus-record separation
  with lossless multi-origin history, and a released all-canon migration-root
  manifest. Independently replay each amendment before product activation;
  migration and remint remain later gates. The isolated canonical-lattice
  primitive now passes independent Python/SymPy and Julia/Nemo saturation,
  exact-gauge, non-orbit, relabeling, and backend-basis mutation controls while
  preserving every legacy fixture ID. Exact R-to-F parent-envelope closure and
  event-v3 subject/evidence resolution plus replay now also pass locally.
  A nineteen-entry proposal-only identity-domain registry is also content-bound
  and independently replayed by Python and Julia; it fixes BR, NOCAT/F/R SP,
  event-v3, OR/PV/MB/RL/RC, SR, MRS/MSR/MUI/MUM, pivotal/balanced child,
  refinement-lineage, and refinement-completeness domains. Staging scientific calls
  recheck its digest, reject caller-selected domains and runtime mutation, and
  cannot consume it as released. Genesis-ready migration also resolves each
  complete target in a closed set and rejects compatibility-only event-v2
  targets, although the local set is not release authority. The normalized
  record proposal now gives origin, provenance, membership, relation, and
  realization correspondence immutable exact edge identities; SR revisions
  canonically reference them, retain category and symmetry origins together,
  replay evidence as exact assertions, reject unknown profiles and wrong
  endpoints, preserve edge-scoped presentation context, and turn incompatible
  valid exclusive claims into typed conflicts. Compatible evidence additions
  mint an acyclic superseding revision rather than changing SP or old records.
  The proposal all-root mechanism now content-binds a registry of eleven
  required genesis surface classes, logical roots, complete directory
  snapshots, exactly-once file classifications, content-bound root-scanner and
  format-validator profiles, registered format-aware semantic scans, full item
  envelopes, and replayed root-scan identities.
  It retains byte-identical but logically distinct roots as separate
  provenance, rejects physical-root aliases and scanner-time mutation, and
  persists no machine path. This is synthetic mechanism evidence only: no
  released real-root manifest or real disposition exists.
  Next bind the lattice only through the human-reviewed released successor
  profile and close registry/profile release, product record persistence,
  independent remint, real dispositions, and real-root manifest publication.
- Build the second required theory discovery coordinate: freeze the
  symmetry-family, construction-certificate, coverage, and realization-seed
  contracts; land a production-blind exact `A1` `N/S/T -> F/R` pilot; then
  expand root-data and closure-operation manifests. This is independent of,
  and cannot replace, category-coordinate L0.
- Review and release the locally implemented durable L0 plan/subtree/index/replay
  contract; run and freshly replay ranks 1–7 from a clean frozen snapshot
  before ranks 8–9.
- Complete I.g in the corrected order: pinned rank-at-most-6 multiplicity
  census; use both theorem-required exact parents of the Rep(A4) near-group
  ring, not only the braided `Rep(A4)` parent, for the D3.4
  geometric-quotient mini-trial; prove the common artifact's
  strict-unit-to-full-`G` theorem bridge;
  `equivalence@v2`; general matrix F/R solver; bounded multiplicity-ring
  enumeration; external-window re-close; higher-cap discovery expansions.
  The quotient semantics are fixed by theorem, while invariant-algebra,
  orbit-component, exhaustive-slice, or hybrid computational presentations
  remain to be adjudicated by complete certificates on Rep(A4). Arbitrary R
  traces and singular values do not solve the general GL-gauge/unitarity
  problem.
- Finish the pinned external source audit, native-profile reproduction, and
  every exact category mapping required by a selected claim; final
  R-spine remint follows the released equivalence version. The v3 all-source
  manifest and terminal 168-point lossless Kac source/derived split now exist.
  Legacy consumers, exact Kac S reconstruction, online every-S-block reruns,
  complete source inventories, native-profile adapters, exact mappings where
  proved, and v2 mismatch dossiers
  remain; the old mixed Kac reference and Verlinde fixture are historical.
- Wall-tail harvest campaign (knife lane end-to-end on the sub-300 rings) —
  ready, awaiting the lead's go; bigger-machine msolve runs per the
  machine-local runbook.
- Run the factorized theory-proposal experiment only after the main-agent and
  complete theory-profile dependencies close. Compare main-agent-direct,
  on-demand, and specialized workers without confounding placement with
  direct-data/structured-ansatz/constructor representations. A permanent
  topology proposer is an experimental outcome, not an assumption.
- Close the characterization/lineage migration before genesis. The current 69
  GH fingerprint family tags belong in the validation annex; intrinsic R5
  claims, refinement facts, derived quantities, and internally proved
  construction lineages need typed subjects rather than one opaque field.
- Rank 8–9 enumeration (after the certificate redesign), #45 clean-room replay,
  genesis (I.h), Lean E4 expansion (post-genesis axis), W2–W7 residues,
  T-WITT implementation (annex-first), Track R implementation (frozen until
  the Track-T DONE gate).

**Watch items (things that bite):**
- C4 admits EMPTY only after global witness replay. The 18 active historical records now carry
  that grade under `autotqft-rules@0.2`; future campaigns remain subject to the same admission.
  The ops verb snapshots `HEAD` (ignoring unrelated worktree dirt) and refuses a manifest absent
  from that snapshot.
- The current coverage baseline is RED with 325 audit-set leaks, all uncovered spine entries.
  All 18 historical NOCAT admissions are definitive. Only 98/297 spines are current; 199
  R-spines and 4848 otherwise uncovered entries are named-deferred under the corrected joint
  gauge ruleset.
  Never restore the historical 1012/5235 numerator by treating stale R IDs as evidence.
  Future accounting GREEN is necessary but not sufficient for scientific closure:
  every named-deferred or resource-stopped obligation in the quantified claim must also close.
- A cost-aware gauge chart solves the global-cover obligation but not necessarily the main
  localized slice. `R6_003` required a separately replayed full-determinant toric route; the
  attempted `R6_013`, `R6_015`, `R6_026`, `R7_016`, and `R7_038` emptiness claims were overturned by exact
  positive evidence.
  Do not substitute a bounded miss, full-GB status, or localization-only profiler reduction for
  a replayable proof, and never optimize around a counterexample. Fail-closed soundness and
  exhaustive search completeness are separate obligations.
- Knife floors are greedy-order-dependent engineering numbers, never semantic
  ones; report them as such.
- msolve quirks are documented IN THE CODE (sign-aware rendering; generic-
  linform parametrization; JSON BigInt) — read Presolve.jl/MSolveEngine.jl
  headers before touching that lane.
- The ET lane experiment must be BUILT as designed (budget floors,
  pre-registered per-class metrics) — without the floors, learned priors
  inherit ET selection bias invisibly (channel 6).
- The WW tier's certified-REALIZATION column requires the full two-segment
  certificate; WW-bulk-constructed is a construction fact, never a
  realization claim.
- External corpus mismatches: the three historical candidates justify strict
  v2 dossiers, but they do not yet prove an external error. Only a
  source-version/record-scoped exact theorem contradiction with independent
  replay and expert confirmation may say so.
- External finite decimals are source tokens, not exact identities. An
  unadmitted rational candidate remains a source-local unresolved row; it may
  never make a ring disappear or turn a comparison into a mismatch.
- T fingerprints are never source-object keys, including in generated reference
  sets. Preserve every Kac/WZW source-local record and every AnyonWiki S/T row;
  collision buckets are annotations only. A lossless source-capture command may
  persist call/parse failures as explicit nonterminal records so no evidence is
  lost; any source-closure, validation, or release gate must then fail closed.
  Missing corpora, skipped source files, partial pins, and nonterminal sweeps
  can never be reported as complete.
- Joint F/R equivalence must use the same vertex-basis convention as the
  checker. A global inversion of gauge coordinates is harmless only if applied
  to every character row; reversing the R rows relative to F changes braided
  orbits and IDs. In the matrix lift, `R'=U_ab R U_ba^-1` fixes the first
  stored index as a source-basis row and the second as a target-basis column.
- In the multiplicity lane, standard singular values and arbitrary block
  traces are presentation-dependent under the full GL gauge. Require a
  compatible metric witness or a proved separating invariant construction.
- The immutable ADR 0034 F local-validity candidate still proves only local
  fusion-category validity of a complete exact parent-bound associator
  presentation; never turn its `PROVED_VALID` row or logical-presentation ID
  directly into a category ID. A separate content-bound successor now resolves
  only proved-valid multiplicity-free scalar propositions under exact
  `Aut(N) ⋉ Gauge`, returning the existing full `SP2` subject after Julia
  computation and Python envelope/parent remint. It is proposal-only, is not
  an independent second mathematical orbit derivation, and has no admission or
  product authority. Genuine-multiplicity subjects still require the
  applicable `equivalence@v2`; matrix and R scopes fail closed.
- The ADR 0034 R local-validity successor now preserves every exact braiding
  matrix coordinate, binds one exact positive F proposition, and requires the
  ordinary matrix checker to agree with an independent entrywise replay on R
  invertibility and both hexagons. Its source-row/target-column convention is
  `R'=U_ab R U_ba^-1`; a non-diagonal gauged `Rep(A4)` control detects hidden
  transposes. `PROVED_VALID` still is not a braided-category identity and says
  nothing about modularity, ribbon structure, global braiding completeness,
  novelty, admission, or product state. A separate proposal-only scalar joint
  component now identifies the exact `Aut(N) ⋉ Gauge` orbit of one such valid
  multiplicity-free `(F,R)` presentation. It reconstructs the complete joint
  character lattice, retains the exact F parent, and is convention-controlled
  by semion/anti-semion and asymmetric Z3 gauge tests. Do not promote that
  single-presentation identity into all-braiding enumeration, solution-family
  exhaustion, or an exhaustive joint quotient; those remain separate global
  work. Genuine multiplicity remains on matrix `equivalence@v2`.
- The ADR 0034 balanced local-validity successor accepts exactly one complete
  dense twist function bound to one exact positive R proposition. It checks
  every double-braiding matrix block, retains balanced non-ribbon children,
  reconstructs `j=u compose theta` under the accepted EGNO/Bartlett
  convention, and binds the verifier-derived complete pivotal artifact plus
  its existing local pivotal proposition. Producer-supplied induced pivotal
  data is outside the schema. Semion fixes the pivotal-indicator sign,
  pointed Z3 fixes non-ribbon retention, and Rep(A4) exercises
  `N^{3,3}_3=2`. That local slice itself mints no semantic subject. A separate
  scalar successor now computes the complete braided- and fusion-parent
  stabilizers for one nominated child, mints the balanced and induced-pivotal
  child identities and their exact Drinfeld lineage, and emits spherical and
  ribbon-v2 wrappers only for the same proved ribbon/spherical child. Local
  ribbon and non-ribbon Z3 rows reproduce the byte-identical identities in the
  persisted global bundle. The strict V4 control gives fusion/braided
  stabilizer orders `6/2` and balanced/pivotal orbit sizes `2/3`, so all of
  `Aut(N)` cannot silently replace the braided stabilizer. This computes no
  all-child completeness. Only the scalar subject role is registered; the
  claim runtime's different-signature additional-artifact relation validator
  remains fail-closed. Compatible unitarity and global Smith completeness are
  separate lanes. See the
  `docs/reports/balanced-local-validity-and-registry-loading-audit-2026-07-29.md`
  and
  `docs/reports/balanced-scalar-subject-and-lineage-audit-2026-07-29.md`
  reports.
- The scalar compatible-unitarity successor now persists one complete exact
  Gram witness against one proved balanced presentation and the exact existing
  ribbon-v2 child. It replays the balanced subject/Drinfeld lineage, every
  parent F/R isometry, and the Galindo same-child theorem path. Positive
  `Rep(Z2)` proves compatible unitarity; its negative-dimension ribbon sibling
  is a theorem-level negative; one rejected candidate metric remains
  `UNRESOLVED`. Exact nonreal dimensions are likewise theorem-level
  obstructions because a unitary ribbon category has positive quantum
  dimensions. A non-unitary `Z3` presentation gauge passes with its transformed
  metric. Non-ribbon and genuine-multiplicity inputs fail closed in this scalar
  slice. Four candidate component roles are bound, but the claim-runtime
  relation role, metric-existence decision, matrix child identity, global
  census, independent replay, release, admission, writer, and product
  authority remain open. See
  `docs/reports/compatible-unitarity-content-boundary-audit-2026-07-29.md`.
- Sub-8GB-class machines: read the machine envelope before calibrating
  watchdogs; OS memory-pressure kills are silent (no jetsam report on some
  paths) and take whole process groups.
- Theory-side exact-symbolic design uses 8 GiB physical RAM as a soft pressure
  diagnostic, not an optimization target: use it to expose algorithmic
  time/space complexity as well as representation and object-lifetime waste;
  prefer Pareto improvements, one exact worker/thread by default, and report
  justified exceptions. This numeric reference does not apply to numerical
  realization work such as exact diagonalization or tensor networks; those
  stations declare dimension- and backend-specific resource profiles.
- Scientific feature development is itself a continuing test of the affected
  end-to-end proposer/solver/verifier/identity chain. Report contract loading,
  local mathematics, equivalence, and adversarial-gate timings separately so
  startup repetition is not misdiagnosed as solver complexity. Reuse within a
  top-level transaction is admissible only after a complete validation and
  only for exactly identical complete canonical bytes; a digest alone is not
  sufficient. The context is private, nonserializable, nonpersistent, and
  nonauthoritative, while an ordinary registered entrypoint still replays in
  full. It may skip duplicate execution, never a proof obligation. The current
  pivotal two-child control reduces F/pivotal/identity executions from
  `5/4/2` to `1/2/2`; see
  `docs/reports/pivotal-transaction-validation-reuse-audit-2026-07-29.md`.
  Do not confuse this scientific-proposition rule with a static successor
  registry reference: after an immutable predecessor contract has its own
  fixed semantics, a successor may bind its complete canonical bytes,
  accepted semantic digest, schema, and version without recursively executing
  the predecessor's entire validation tree on every import. Any changed byte
  still rejects, and this never substitutes for a mathematical proposition
  replay. The balanced loading audit records the resulting boundary and
  measured startup correction.
  Timing and memory observations remain diagnostics, not verdict thresholds.
- Treat every degree, exponent, generator, chart, branch, time, memory or
  candidate bound as a typed proof boundary. A proposer hit may yield a replayed
  certificate; a miss or resource stop never supports `EMPTY`, `NONE`,
  `COMPLETE`, or database admission.

## 5. First week protocol (suggested)

1. Boot per AGENTS.md and the
   [install runbook](INSTALL_AND_OPERATE.md); require green `theory` and
   pre-push checks, inspect `prototype/ops.py conformance` without hiding its
   currently named coverage gaps, and run the R3_001 smoke ring.
2. Read this file's §3 twice. Read PROJECT_CONTINUITY.md for the proof-
   boundary style. Skim the ledger tail (`task_ledger.py show`) — the last
   twenty notes ARE the current context.
3. Pick up the queue at its head (global braided completeness, followed by the
   accepted refinement hierarchy unless the lead redirects), and before the first substantive
   design exchange with the lead, re-read §3's collaboration discipline: one
   question at a time, pressure-test, no canon mid-discussion.
