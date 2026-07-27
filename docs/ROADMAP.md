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
| I.b | verifier validation vs external answer keys (source-local enumeration, object mapping, one-by-one report) | `docs/reports/verifier-validation-report.md` + `validation-campaign-record.md`; signature ledger; `sources/manifest.json` | 🔄 the 2026-07-20 snapshot remains valuable historical calibration (closed loop C 120/120; 3 external mismatch candidates + 1 verifier false-negative), but its 110/564 “union” count was a rank-plus-T-fingerprint join, not object-level entity resolution, and none of the historical external-error labels is grandfathered under `external-error-dossier@v2`. The v3 all-source content manifest, immutable 168/168-terminal Kac source capture, and separately linked validation-derived artifact have now been generated; `KacReference@v0` remains historical. Exact Kac `S` reconstruction, migration of legacy consumers, the pinned every-S-block rerun for the online corpora, lossless source inventories, source-local N/S mappings, exact entity resolution, and v2 re-adjudication of every historical mismatch remain before I.b can close at #45 |
| I.c | solver: partial data → certified completion proposals (propose/verify) | ADR 0006; `Solve.jl` (pentagon + triang.lib fallback, exact general-field hexagon, R4 slice certificates) | ✅ per-solution propose/verify in the mult-free window. Hexagon coefficients use a small-cyclotomic performance route with an exact embedded primitive-field fallback, so the conductor ceiling is not a capability boundary. Remaining walls include deep-real recognition ×36 cats and stdfglm-timeout rings. Presolve-localized positive R4 is replayable, but this does **not** claim the general lower-stratum chart cover, which remains I.f |
| I.d | autonomous production machinery | `docs/design/ring-pipeline.md`; `docs/design/agent-system.md`; `docs/design/agentic-theory-control-and-proposal-experiments.md` | ✅ #44 closed the scientific campaign machinery: all intake lanes, v2 ingest, inline certificates/witnesses, a snapshot-isolated driver with disable-able operational watchdogs, durable evidence, honest TIMEOUT, and the deterministic agent execution/adjudication kernel. `T-ASYS4` increment 4 closed current-summary wave state, bounded diagnostic routing, wall-bound advisory algorithm proposals, the exact knife twin gate, and local-only machine-attested harvest commits. `T-MAIN-AGENT` then landed `main-agent-action@v1`: a tool-free main agent selects one content-bound eligible action; the kernel rechecks ledger/ruleset/coverage state, exact registered capabilities, campaign snapshot, source firewall, item/manifest accounting and current-summary identity before the original per-kind executor/adjudicator runs. Invalid, stale, unavailable or timed-out control falls back to fresh FIFO without consuming a scientific-task attempt. Session delegation is exactly one level to the pre-registered profile; the action cannot create commands, capabilities, verdicts, writers or rule changes. The historical “46/46” S/T calibration checked only the first S block of each successfully parsed S-bearing ring and did not fail on source parse errors; it remains calibration history and the pinned every-block rerun belongs to #45 |
| I.e | own both production first quantifiers: category-coordinate L0 global finite-window enumeration plus symmetry-coordinate family-parameter construction; evaluate heuristic AI proposal without assigning it completeness | `docs/design/ring-enumerator.md`; `docs/design/symmetry-native-proposal-lane.md`; `docs/design/agentic-theory-control-and-proposal-experiments.md`; ADR 0007/0008/0019 | 🔄 L0 multiplicity-free ranks 1–7 have exact deterministic complete-run outputs (1/2/4/10/16/39/43) and corpus reconciliation, but the old counters are not durable/replayed partial-exhaustion certificates. Land subtree artifacts, budget/resume, cover replay, and leaf digests; replay 1–7 before rank 8–9. Multiplicity additionally needs a declared finite rank×maximum-multiplicity window and its own ring enumerator. The previously named construction library was not productized: freeze the structured-family and realization-seed contracts, land an exact `A1` `N/S/T -> F/R` pilot, then expand root-data and closure-operation manifests. Both lanes are mandatory; family coverage never substitutes for L0 completeness, and Kac remains validation-only. After the generic theory-proposal envelope exists, compare mechanical-only, main-agent-direct, on-demand-worker, and specialized-worker proposal while factoring placement from representation (`T-AI-PROPOSE`); the outcome may be no permanent specialized proposer |
| I.f | constructive completeness at every middle quantifier + grade self-description | hexagon completeness certificate; R4 stratification; replayable witnesses; ADR 0017/0018; `docs/design/categorical-refinement-profiles.md`; `kb/registry/profiles.json` | 🔄 C4 historical NOCAT re-certification is closed under `autotqft-rules@0.2`: the corrected partition is 18 active targets plus six exact invalidations; one frozen no-ingest snapshot produced 17 independently replayed `EMPTY` results and an honest `MEM_BUDGET` for `R7_029` under the soft 8 GiB pressure profile, then the same snapshot resumed at 10 GiB, reran only `R7_029`, and produced its replayed `EMPTY`. The 18-plus-six whole-set barrier passed and the single writer upgraded all 18 active KB entries. The resource change altered neither the proposition nor the evidence threshold. The deterministic full-ideal child atlas now replays every determinant-localized leaf, cover exhaustion, terminal exact F checks, and explicit Aut(N)-then-Gauge membership edges; a constructed exact ideal supplies the surviving-child regression because the current corpus has no natural survivor. Zero-dimensional multiplicity is now removed by an exact characteristic-zero trace-form replay rather than an admitted radical-engine count, and the strict joint `(F,R)` quotient emits/replays every class×automorphism membership edge. The exact Laurent-character hexagon route has closed all 18 historical raw-count timeouts in a commit-bound whole-set audit: seven Smith-index systems contain 3,153 raw braidings in total and eleven character-relation systems are empty; every parent and witness rechecked independently. The first positive-strata replacement attempt exposed an emitter regression after exact bounded membership had already been proved: a redundant target lift discarded available provenance. Complete tracked-basis extraction repaired that wall, but the next pressure run caught an overbroad tracked route on `FR_3_1_0_3` at more than 24 GB and worse wall time. The corrected router retains complete tracked and quotient-support exact paths and admits finite-field-proposed support only after fresh `QQ` membership, exact full-width identity reconstruction and independent replay. A same-machine A/B rejected using that compaction on wider inputs because its small memory reduction cost substantial time. The frozen `ddaf40d` no-watchdog campaign then certified all 23 active targets under one proposition; a fresh process replayed all 21 referenced complete-list-bound witnesses, and the whole-set validator confirmed exact target, witness, replay, source and snapshot partitions before the single writer replaced the fixture. Five W1 main-slice targets remain explicitly unresolved, and the fixture expressly records that the three-database external union was not evaluated. The immediate I.f obligation is now fresh strict braided artifacts with complete terminal-pair accounting, coefficient-field coverage, joint quotient replay and corrected R-spine minting. Compatible-unitary-structure evidence and pivotal/spherical plus balanced/ribbon enumeration remain open. ADR 0018 accepts the full child hierarchy. The historical joint-spine R character had the wrong relative sign: 199 R-spines are quarantined and must be reminted under `equivalence@v1-joint-fr-gauge@2`; 98 F-spines are unaffected |
| I.g | multiplicity capability (spec@v2, equivalence@v2, finite-window first quantifier) | ADR 0018; `docs/design/multiplicity.md` (D3.1-D3.6; quotient route open pending D3.4) | ⏳ (#49), genesis-blocking. `spec@v2` and matrix pentagon controls landed; both currently explicit external multiplicity residuals now have independent exact N-level determinations: rank-5 `(A2)_4` neutral factor and rank-6 `(G2)_3`, both with max N = 2. This makes 2 a provisional external-reproduction hypothesis only. A lossless pinned census must determine `m_external` for the rank-at-most-6 slice before the first window freezes; afterward the project deliberately expands beyond `m_external`, with no permanent finite multiplicity ceiling. Matrix hexagon, matrix F/R controls, and `equivalence@v2` remain open |
| I.h | genesis: debug KB → the product DB (its own open project) | ADR 0003, 0014, 0015, 0016 D7; `docs/design/characterization-and-construction-lineage.md` | ⏳ after I.e–I.g + #45. Before the one-shot supersession wave, `T-KB-CHAR` must split intrinsic R5 claims, refinement-dependent facts, presentation-derived quantities, construction lineage, and external-source family matches; the current opaque fields and 69 GH-derived debug tags cannot be copied into the blind product. The layered license decision executes at its triggers |
| I.i | Lean E4 expansion (today: based-ring rung only) | the grade-elevation axis | ⏳ **does NOT block genesis (ruling 2026-07-20)**: entries ship at E2/E3 and upgrade as Lean coverage grows; the DB is versioned ("max grade = released rule-set coverage") |

**I.f coefficient-field update (2026-07-27):** scalar
multiplicity-free hexagons now have a general exact embedded primitive-field
fallback. The finite cyclotomic conductor ceiling is a performance route, not
a capability window, and witness replay reconstructs the declared field
without consulting that ceiling. The remaining braided work is a fresh
governed campaign with terminal-pair accounting, field/count replay, the exact
joint quotient, and corrected R-spine minting.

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

**External-union membership correction (2026-07-26):** the external validation
union has three membership sources. AnyonWiki and
Gannon--Hoehn--Yamauchi are online external databases. Kac is a local external
database generated from a pinned official distribution and a versioned finite
query manifest. Its program-derived origin changes the provenance and
independence grade, not membership. In particular, common-mode provenance
between Gannon--Hoehn--Yamauchi `km*` rows and Kac is recorded without deleting
either source record. The union cardinality is determined only after
object-level entity resolution; neither adding source-local counts nor
deduplicating by T fingerprints is admissible.

**Source/completion boundary (2026-07-26):** an external database is never
“completed” in place. Its source-capture layer records exactly the fields,
tokens and absences present in the pinned source. Our exact recognitions and
reconstructions of missing topological data live in a separate
validation-derived layer linked by immutable source-record IDs. The product DB
is a third, union-blind layer generated from our declared scope and carries no
external data or source tags. Expanding the local Kac DB means expanding its
versioned official-program query manifest and capturing the returned fields; it
does not authorize calling our derived c/S/N/F/R values Kac source data.

**Portable-pin boundary (2026-07-26):** source identity is exact content, not a
machine path. Tree hashes use normalized repo-independent relative names and
file bytes in an unambiguous NUL-delimited record encoding and exclude mtimes,
permissions and host metadata; symlinks and special files fail closed. Kac's full
capture/derived annex stays in the external-data workspace pending an explicit
redistribution decision; `sources/manifest.json` records its content identity
and env-variable names, never its local path. Migration copies the same bytes,
changes env paths and runs `--check`; it never regenerates expected hashes to
fit the new machine. Different bytes require a new versioned source snapshot.

- **A (chain validated, current window):** for EVERY union element inside the declared
  capability window (mult-free × skeletal × solver reach), BLIND reproduction (zero external
  input) or refutation-with-proof — 100%, zero leaks. Out-of-window rows are NOT debts against
  A: each carries its named boundary (rank>reach / multiplicity / refinement depth / …) and the
  capability release that will bring it in-window.
- **B (window expansions):** each capability release (rank 8–9, D3 multiplicity,
  explicit refinement profiles)
  re-closes its ENLARGED union∩window at the same 100% bar.
- **C (genesis):** the FULL union cleared — every element definitive (reproduced / refuted /
  object-level admissibility-verdicted at ANY rank; the object-level check lane is a NECESSARY
  chain-validation component, not annex garnish); honest lanes empty; the DB ships, including
  multiplicity (standing ruling). Out-of-window is SEQUENCING, never permanent exclusion:
  nothing leaks past genesis.

Current truth: rings 353/353 passed the historical based-ring check. The old
ranks-1--7 campaign recorded 24 exact mismatch candidates (20
`FR_6_1_0_6` rows plus four `FR_7_1_2_12` rows), but these are not current
external-error verdicts or refutation theorems until migrated and re-adjudicated
under the v2 source/version/theorem/independent-replay contract. The separate
GH pairing candidate is likewise unresolved at the current claim layer. The
blind production run HARVESTED (audited chain: 14 rings ingested — R3_003 + R5_011 solved
with braidings, 12 historical engine-cited NOCAT records; **C4 ruling 2026-07-24:**
all historical debug NOCAT records require current evidence-validity plus global proof replay.
The first frozen no-ingest wave stopped fail-closed after exposing proof-extraction walls; no
harvest or ingest occurred from that wave. Exact full-determinant replay now closes `R6_003`, while exact
fusion-category counterexamples invalidate `R6_013`, `R6_015`, `R6_026`, `R7_016`, `R7_027`, and `R7_038`. The corrected v2
manifest binds the remaining 18 active ring/spec/N-payload identities and all six exact
invalidation events as one disjoint historical partition. The e52 snapshot remains audit-only.
The corrected frozen snapshot then produced 17 replayed `EMPTY` results plus one honest
soft-envelope stop at `R7_029`; a same-snapshot 10 GiB resume completed that target without
changing its exact proposition or admission rule. The 18-plus-six whole-set barrier passed,
`autotqft-rules@0.2` was released, and all 18 active NOCAT entries were upgraded);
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

**REFUTATION EPISTEMICS (the lead's safeguard, 2026-07-22; clarified
2026-07-26):** THE PRIOR (lead's calibration): external DBs are HIGHLY reliable
— beyond a limited number of often-obvious typos, their confidence is very
high. Therefore on ANY mismatch the FIRST hypothesis is OUR-SIDE error (source
acquisition / parse / convention / normalization / entity resolution /
recognition / solver / checker — our caught false-negative FR_7_1_2_11 is the
standing proof), and the self-suspicion checklist runs to exhaustion with
recorded artifacts BEFORE a refutation may even be drafted. Missing fields,
parse or recognition failure, bounded search misses and disagreement under one
mapping are never external-error verdicts.

Refuting external data remains our HEAVIEST claim class. Every refutation
carries a machine-generated DOSSIER binding the pinned bytes and source-local
record, the exact field or relation under judgment, the source's actual claim,
the applicable theorem, all substituted exact values, an independently
replayed nonzero residual/contradiction certificate, source parsing and
entity-mapping certificates, the complete relevant convention variants, and
passing controls. The claim scope is no broader than those bytes, that version,
that record and that field/relation; one bad row never licenses “this database
is wrong.” The structural and release-admission contract is
`prototype/schemas/external_error_dossier_v2.schema.json` plus
`prototype/external_error_dossier.py`.

The TYPO SIGNATURE — one value, pairing, export slip or upstream generator slip
replicated over a family — is strong causal evidence, not a logical
prerequisite. A systematic defect may be claimed when a theorem-level
contradiction survives the same complete procedure and an independent
implementation. Diffuse unexplained disagreement defaults to
`DISPUTED_UNRESOLVED`, even when we cannot find our bug. The confidence ladder
is: `REFUTED-DATA-INTERNAL` (a convention-independent contradiction) or
`REFUTED-THEOREM-REPLAYED` (a specified theorem fails exactly under every
admissible mapping and an independent replayer) >
`REFUTED-CONVENTION-ROBUST` (legacy strong grade, to migrate into one of the
first two with explicit theorem/replay fields) > `REFUTED-AS-PARSED` (not a
refutation verdict at all). Whatever cannot reach a strong grade is
machine-classified unresolved. The escalation ladder is PART OF THE REFUTATION
PATH, executed at judgment time, not deferred work. HUMAN EXPERT REVIEW at the
GENESIS gate confirms or rejects a complete strong dossier; if review must
supply missing proof, the dossier is incomplete. Refuted data is never
deleted: source row plus dossier remain in the validation annex permanently.
The historical v1 dossier retrofit exists
(`prototype/fixtures/refutation_dossiers.json`): FR_6_1_0_6 and the GH pairing finding
carry data-internal arguments, while FR_7_1_2_12 carries the legacy
`REFUTED-CONVENTION-ROBUST` grade. Before any of these findings is a current
release claim, the dossier writer/schema must migrate them to the clarified
contract, bind source versions and exact theorem/replay fields mechanically,
and re-adjudicate them. Historical prose does not grandfather a refutation.

**Enforcement — the NO-LEAK audit (`prototype/coverage_audit.py`):** every tracked set must
partition into DEFINITIVE + NAMED-DEFERRED with zero third-state items; the audit is RED until
then, red audits block step closures and the DONE gate, and the red list IS the todo inventory
(no progress claim outranks it). Accounting GREEN is necessary but not sufficient:
it says no item was lost, not that named-deferred obligations were solved. Scientific
closure additionally requires zero deferred items in the quantified set; an explicit
partial checkpoint remains non-closure.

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

Shape: the two CALIBRATION pillars — Levin–Wen factory from our certified
compatible-unitary spherical F-data (achiral: exact Z(C) answers) and the
bosonic-FQH pseudopotential family (chiral:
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

**Final-goal canon (rulings of 2026-07-24, unitary input scope reconciled with
ADR 0013 on 2026-07-26; owner realization-protocol.md §1b):**
REALIZATION COMPLETENESS relative to the released realization profile. The
current Hermitian gapped-model profile applies to compatible-unitary entries;
non-unitary mathematical entries remain explicitly theory-only rather than
silently receiving LW/WW models. Per realization-eligible entry, deliver (a) a certified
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
| Mechanized canonical data path (only committed writers/verifiers mutate canon; untrusted human/AI proposals remain outside guarded trees; logs never data carriers) | ✅ operative; log-bridge retirement pending |
| General parallelism rules (correctness first; committed machinery only; jobs = mechanical default, recorded) | ✅ codified + instantiated |
| Contracts (spec / verdicts / ring_result / kb-entry @v1) | ✅; schema evolution via the rule-evolution gate |
| Dynamic KB (intent-first events, plan-then-commit, idempotent) | ✅ storage/event machinery. F-spine canon remains valid. R-spine canon is ❗QUARANTINED after the relative gauge-character sign correction: all 199 historical R-spines and their edges require remint, and `kb_index` excludes them until stamped `equivalence@v1-joint-fr-gauge@2`. Current canonical audit: all 18 historical NOCAT rows have definitive proof admission under `autotqft-rules@0.2`; 98/297 spines are current and 199 are named-deferred; entry membership is 387 definitive + 4848 named-deferred + 325 unaccounted out of 5560. `coverage_audit` therefore remains intentionally RED with 325 leaks, all in spine membership. The previous 1012/5235 and GREEN metrics are historical only. The committed `sources-manifest@v3` now pins all three local snapshots and the Kac query/generator/backend/capture chain; online authenticity, lossless source-local inventories and exact entity resolution remain open I.b obligations |
| Timing/telemetry (advisory, never trust-chain; env-stamped, no identifiers) | ✅ v1; keycount×degree buckets + peak-RSS + contention flags pending |
| Certificates program (trust decoupling; minimal permissive checker) | 📐 direction fixed (ADR 0013); replayable witnesses start in I.f |
| Two human gates only (rule evolution; genesis) | ✅ operative |
| Main-agent control | ✅ `main-agent-action@v1` selects one typed eligible action; the deterministic kernel rechecks exact state/capability/source/snapshot/accounting bindings, records the decision, and retains FIFO fallback without changing scientific authority |
| Specialized AI theory proposer | 🧪 open method decision, not an assumed role; `T-AI-PROPOSE` compares main-agent direct proposal, on-demand delegation, and specialized workers across direct-data/structured-ansatz/constructor representations |
| Remote/cluster execution (registered 2026-07-22, after the OOM crash showed one machine's ceiling) | 📐 design due BEFORE step 8: the ten parallel rules apply verbatim (scheduler limits replace the local watchdog operationally; scheduler exits remain resumable residuals, never scientific ceilings; snapshots/input bindings/resume/single-writer port as-is); the certificate architecture makes the cluster UNTRUSTED COMPUTE (everything remote is a proposal, replayed locally); control plane = the local agent orchestrating over SSH (submit/poll/harvest), never touching data content — the mechanization red line unchanged |
| Licensing (engine GPL-forced / trust-face MIT / DB CC-BY) | decided in layers; EXECUTES before repo-public or the first external contribution |

**The two enterprises (kept from the original roadmap — still the governing economics):**
populating the DB to the current ceiling is an automated, compute-bounded activity; RAISING the
ceiling — authoring profiles, rules, and formal checkers — is the human effort and the critical
path. The reachable grade of any entry equals the coverage of the released rule/checker library
(ADR 0001 D6). That library sets the epistemic ceiling. Compute can be the
operational rate limiter and may motivate algorithm or hardware changes, but
it never lowers the ceiling or converts an unfinished feasible computation into
a terminal grade.

**The north-star progress metric (FIXED, lead ruling 2026-07-24; supersedes the open
example list in STATUS.md):** per lane, the two-component criterion **accounting
saturation x autonomy**, both components mechanically measured. It is a progress
metric below the stricter Track-T DONE gate, not a substitute for scientific
completion —

- **Theory lane (Track T):** ceiling = the released rule/checker library; an entry's
  reachable state = its verification grade under that library. ACCOUNTING SATURATION = 100% of
  entries at their reachable grade (DEFINITIVE + NAMED-DEFERRED with a mechanical
  reason, zero third-state — exactly `coverage_audit` accounting green, which is
  already the enforcement). Named-deferred items remain scientific obligations,
  so this condition alone never closes Track T. AUTONOMY = non-gate human events per production wave = 0 (ledger
  event classification; the only human events are the two constitutional gates).
- **Realization lane (Track R, activates at the Track-T DONE gate):** ceiling = the
  released INSTRUMENT/CONSTRUCTOR library (RV-ladder tiers, calibrated extractors,
  tier constructors LW/QD | Majorana | WW-boundary | generic) together with the
  released realization-profile registry. A theory entry first receives a
  mechanical profile-applicability result. Each eligible entry's reachable
  state is one of the three completeness outcomes (certified-tier realization |
  theorem-backed obstruction certificate | NAMED-DEFERRED with a mechanical reason).
  An ineligible entry (currently, a non-unitary category under the Hermitian
  gapped-model profile) must carry a typed applicability outcome with the exact
  reason and is not a failed search; `OUT_OF_REALIZATION_PROFILE` is the
  proposed contract token, not yet a released schema value. SATURATION = every theory entry has a
  terminal applicability result and every eligible entry is in one of the
  three outcome states at the current instrument ceiling, with zero untyped
  residue. AUTONOMY = the same two gates; measurement campaigns
  are machine-run end to end. Operational resources may set the pace of either
  lane, but they never define its scientific scope or reachable grade.

PROGRESS = the ceiling itself rising (rule/instrument releases — the human critical
path), with the machine re-saturating automatically after each release. The unified
north star: both lanes saturated at their released ceilings with zero non-gate human
events, in the master order (theory lane first).

## 4. The problem register (identified during development; every item named, none unknown)

**Science/capability walls** (window-relative, honest lanes carry them):
W1 Groebner-timeout rings (FR_4_1_0_6, FR_5_1_0_6/7/10,
FR_5_1_2_4, and the blind N-only obligation for FR_7_1_2_12; its historical
external-data mismatch cannot de-list the ring before v2 re-adjudication and
does not prove that the ring has no categorification); the production rank-6/7 wall tail — 75 quarantined rings — is the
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
D2/#51; W4 scalar hexagon coefficient-field homes — **CLOSED** by the exact
embedded primitive-field fallback; the finite cyclotomic conductor ceiling is
route-only, while matrix-valued multiplicity remains a separate W6 obligation;
W5 rank 8–9 enumeration scale
(external counts 96/142) → incremental associativity, sound symmetry pruning, then durable
subtree artifacts/budget/resume/replay; the current in-memory prefix partition alone supplies no
partial-exhaustion certificate. Separately, the historical FR_8_1_0_1 spine mint timed out at
7200s (128 parents × 4096 children); its harvested F-orbits remain useful, but all historical
R-spines are quarantined after the joint-action correction. W6 multiplicity → S4/#49;
W7 STRATA scaling — CLOSED for the declared historical 23-target subcampaign (2026-07-26):
degree-bounded standard bases with replayable exact cofactors replace the old 2h+ full-Gröbner
wall. The governed `ddaf40d` snapshot certified 23/23 active targets with no resource watchdog;
21/21 referenced witnesses replayed in a fresh process, and the whole-set validator admitted the
single-writer `positive-strata-campaign@v1` fixture. Five W1 main-slice targets remain
named-deferred. This closure is AnyonWiki-local and does not evaluate either other external source
or the three-source object union.

**Trust residuals** (closure paths fixed): T1 Singular inside the completeness-claim trust base
→ witness@v1 IMPLEMENTED (emit + engine-free replay, roundtrip-proven with negative controls;
`docs/design/replayable-witnesses.md`) — zero-dimensional multiplicity is now removed by an
engine-free exact trace-form rank replay over the characteristic-zero quotient algebra; an
engine radical count is proposal/diagnostic evidence only; T2 encoding
common-mode → E3 dual implementations continuing, Lean E4 the final seal; T3 the strata
certificate's bubble saturation is a CONSERVATIVE lower bound — an honest not-certified is
possible where full-determinant saturation would certify (sharpening option recorded).

**Engineering debts** (named; none lower the scientific bar): structured
gauge-class field (schema evolution), quarantine durable archiving, log-bridge
retirement, verify_phase → verify_parallel, cross-lane rung-0 differential
test, canonical JSON serialization in emit_spec, and timing profiles for
keycount×degree buckets + peak RSS + contention flags. The earlier
bare-serial `s2_certify` debt is closed by process-per-item
`s2_campaign.py`, an explicit optional wall-clock limit (`0` disables it),
honest `TIMEOUT_BUDGET`/`MEM_BUDGET`, bounded diagnostic output, and resumable
scientifically terminal rows. Sysimage selection now requires both the
production Manifest hash and a machine-local runtime fingerprint; a migrated
image with embedded old depot or Julia paths is ignored until rebuilt.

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

0. ✅ Completed: freeze the semantic audit and regression suite with stale R-spines and
   signature-only external proxies quarantined. ADR 0018 accepts the refinement hierarchy
   and the no-permanent-cap multiplicity policy; `max N=2` remains only the current
   source-reproduction hypothesis;
1. ✅ Completed: run the corrected frozen 18-target C4 campaign no-ingest, validate the 18+6
   partition, and perform one controlled harvest to `autotqft-rules@0.2`. An exact-positive
   F-table ends an individual NOCAT audit as non-ingestible `COUNTEREXAMPLE`; it does not trigger
   R4/hexagon work or masquerade as an all-F enumeration. The initial 8 GiB soft-envelope stop
   and same-snapshot 10 GiB resume are operational history, not a scientific boundary;
2. ✅ Completed: implement/replay the full-ideal surviving child-chart route, constructed exact
   survivor, and explicit cross-chart membership quotient;
3. ✅ Completed: the frozen `ddaf40d` snapshot certified all 23 governed positive-strata
   targets with watchdogs disabled; 21/21 witnesses replayed independently, the whole-set barrier
   passed, and the single writer replaced the fixture while retaining five explicit W1 residuals
   and `external_union_evaluated=false`;
4. ✅ Completed: run the post-W7 generality audit before routing policy can
   propagate into later theory stages. The audit classifies lossless
   representations, exact transformations, theorem-specific specializations,
   empirically calibrated routes, capability boundaries, and terminal
   authority separately; the route-invariance matrix now includes the same
   `Vec(Z2)` hexagon system under Laurent-character and generic exact
   Groebner counting, plus explicit non-binomial fallthrough;
5. ✅ Completed: close `T-ASYS4` increment 4 with current-state wave
   iteration, advisory wall-bound algorithm proposals, the allowlisted exact
   knife twin gate, and a local-only machine-attested harvest commit. The
   machine path requires a frozen strict ACCEPT manifest that content-binds
   every writer file and the exact staged set; it never reuses the human data
   acknowledgement and never pushes;
6. ✅ Completed: land the required main-agent controller:
   `main-agent-action@v1`, typed eligible state, guarded one-action
   nomination, frozen-run/source/coverage/item-accounting checks,
   deterministic fallback, portable decision records, and one-level
   registered-worker delegation. Creation-order FIFO remains the execution
   fallback rather than the strategic policy;
7. close multiplicity-free braiding completeness (the 18 historical raw-count
   walls and general scalar coefficient-field home are exactly closed;
   remaining work is governed terminal-pair accounting, exact-field witness
   replay, trace-form/Smith evidence and exhaustive joint-quotient replay) and
   validate the corrected R-spine mint;
8. implement compatible-unitary evidence and the approved fusion-parent
   pivotal/spherical plus braided-parent balanced/ribbon refinement profiles;
9. freeze the symmetry-coordinate producer and realization-seed contracts; land
   a production-blind exact `A1` pilot through complete replayed `F/R`.
   Exact root-data `N/S/T` generalization may proceed in parallel, but no
   partial modular data is promoted to a full category and Track-R
   adjudication remains frozen;
10. run the factorized AI-proposal experiment under the frozen verifier and
   source firewall: mechanical-only, main-agent-direct, on-demand worker, and
   specialized worker, with proposal placement separated from direct-data,
   structured-ansatz, and restricted-constructor representations. Hold
   whole-system information, tools and total compute constant, count
   coordination cost, and include a main-agent-only extra-sampling control.
   Resolve whether a permanent topology-proposer profile is warranted; either
   answer is acceptable, and no arm contributes a negative or completeness
   claim;
11. land durable category-coordinate L0 exhaustion artifacts, replay ranks
   1--7, then enumerate ranks 8--9;
12. run the pinned rank-at-most-6 source multiplicity census, freeze `m_external`, then
   complete D3 in the corrected order through `equivalence@v2`, bounded
   multiplicity-ring enumeration, external-slice re-close, higher-cap discovery
   windows, and higher-Lie-type symmetry-coordinate `F/R`;
13. losslessly enumerate every record in the pinned snapshots/versioned query
   manifests of all three external databases, without claiming to exhaust any
   source's unqueried capability or backfilling absent fields, and close
   object-level entity resolution; retain the two-online-database subset as a
   view, and grade Kac/common-mode corroboration separately without removing
   Kac membership;
14. close `T-KB-CHAR`: migrate external-source family/fingerprint tags to the
   annex, regenerate internal construction edges independently, type every
   intrinsic/refinement/derived claim to its actual subject, and eliminate
   opaque catch-all fields from the released schema;
15. remint the final spine, freeze the full snapshot, and execute #45 as a layered clean-room
   regeneration. At this frozen final-validation stage, relax or disable the
   development-time 8 GiB pressure envelope by default; retain telemetry and
   host-safety controls while prioritizing prompt completion of the unchanged
   exact validation contract.

Lean (I.i) proceeds in parallel as grades allow; it cannot substitute for any missing quantified
coverage above.

Current gate baseline (2026-07-26): `coverage_audit` is deliberately RED, not a production
regression. All 18 historical NOCAT records now have current global proof admission; the
remaining 325 leaks are entries outside current spine membership. The 199 stale R-spines and
their 4848 otherwise uncovered members are named-deferred rather than falsely counted as current
identity evidence. A future green result must be earned by remint and actual membership closure;
changing the audit partition to hide these obligations is forbidden.
