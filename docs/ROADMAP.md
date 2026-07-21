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
| Realization | physical models realizing the theories | lattice (Levin–Wen factory) → numerical extraction → chiral; THEORY ≠ MODEL, separate canon + correspondence edges |

**Master ordering (ADR 0013):** theory side COMPLETE (including multiplicity and the
auto-search proposing new data) → realization side FIRST → demand-pulled profile extensions
(fermionic likely first).

**The deliverable is OUR OWN DATABASE** — the certified-complete classification catalogue,
released as its own open project; every entry self-produced (product/annex separation: no
external data, no external source tags), at its highest reachable grade.

## 2. Stage map

### Stage I — theory side complete (CURRENT)

The claim to be earned: *"a certified-complete classification catalogue of (2+1)d bosonic
semisimple fusion/braided/modular categories (unitary AND non-unitary): every well-defined
object exactly once under the declared equivalence (ADR 0016), every quantifier of the
completeness claim constructively certified, produced autonomously."*

**Scope precision — NOT "UMTC only":** the catalogue's territory is the FULL type lattice —
fusion (no braiding) → braided → {symmetric | premodular | modular} × {unitary | non-unitary},
plus braided-nonribbon and the NOCAT theorems (rings admitting no categorification). UMTC is
the DEEPEST RUNG, not the scope; the classifier semantics (ADR 0011: every self-consistent
object classified, DISPROVED = inconsistent only) is what makes this a classification catalogue
rather than a UMTC checker. Excluded from Stage I (Stage-III material): fermionic,
non-semisimple, higher dimensions.

| Phase | Content | Design anchors | Status |
|---|---|---|---|
| I.a | verifier build & hardening (checker ladder → classifier) | ADR 0009, 0011, 0012; `prototype/jl/src/Verify.jl` | ✅ |
| I.b | verifier validation vs the external answer key (union bar, one-by-one, report) | `docs/reports/verifier-validation-report.md` + `validation-campaign-record.md`; union ledger; `sources/manifest.json` | ✅ closed at snapshot (2026-07-20): closed loop C 120/120, ledger 110/564 REPRODUCED with every other row wall-annotated, 3 corpus findings (24 entries, one with a DATA-INTERNAL proof) + 1 verifier false-negative caught & fixed (`db8c216`); the FINAL report regenerates at the #45 clean-room replay |
| I.c | solver: partial data → certified completions (propose/verify) | ADR 0006; `Solve.jl` (pentagon + triang.lib fallback, hexagon tier-1, R4 slice certificates) | ✅ in the mult-free window; walls named (deep-real recognition ×36 cats, Hecke tier-2, stdfglm-timeout rings) |
| I.d | autonomous production machinery | `docs/design/ring-pipeline.md` (incl. the GENERAL parallelism rules, correctness-first); ring_pipeline v0; verify_parallel + honest TIMEOUT lane; dynamic KB | ✅ #44 CLOSED (2026-07-21): all lanes (N-only / N+F / full-data F_PRESENT / S,T-only Verlinde calibrated 46/46), v2 ingest with window stamps + gauge classes, inline S2 certificates + witnesses, budgeted campaign driver (spine/edges modes), durable evidence archiving; #45 clean-room replay pending (step 10) |
| I.e | own the FIRST quantifier: L0 ring enumerator + exhaustion certificate; search core MECHANICAL, LLM at the rule-evolution gate only | `docs/design/ring-enumerator.md` (incl. the technology-selection verdict + frontier scheduler); ADR 0007/0008 (layered search, search↔verify coupling) | 🔄 ranks 1–7 SELF-ENUMERATED exact (1/2/4/10/16/39/43, corpus-reconciled), thread-parallel + partial-exhaustion certificates; rank 8–9 campaign = step 8 (#46) |
| I.f | constructive completeness at every middle quantifier + grade self-description | hexagon completeness certificate; R4 stratification (slice → moduli); replayable witnesses (Singular exits the trust base); `registry/profiles.json` + entry-level window stamps | 🔄 #48 ✅ (registry rules@0.1 + window stamps); #47 machinery COMPLETE + campaign-validated (217 hex certs, 14 strata, witness@v1 with 262/262 engine-free replays, all ingested as grades); coverage tails: W7 strata 9 rings + 18 hex TIMEOUTs |
| I.g | multiplicity capability (equivalence@v2 re-key per ADR 0016 D6) | design doc pending | ⏳ (#49) — **genesis-blocking by ruling (2026-07-20): the first public release includes multiplicity** |
| I.h | genesis: debug KB → the product DB (its own open project) | ADR 0003, 0014, 0015, 0016 D7 | ⏳ after I.e–I.g + #45; the layered license decision executes at its triggers |
| I.i | Lean E4 expansion (today: based-ring rung only) | the grade-elevation axis | ⏳ **does NOT block genesis (ruling 2026-07-20)**: entries ship at E2/E3 and upgrade as Lean coverage grows; the DB is versioned ("max grade = released rule-set coverage") |

**THE MASTER METRIC — the union bar (the lead's quantifier, 2026-07-22, PRECISIFIED):**
the Stage-I theory-side PASS TEST is BLIND REPRODUCTION + CROSS-CHECK — strictly WEAKER than
universal enumeration: (1) the production chain runs with ZERO external-DB input (clean-room);
(2) its output must CONTAIN every cat of the AW∪GH∪Kac union as our own self-produced entries;
(3) mechanical cross-check leaves every union cat in exactly one of two states — REPRODUCED or
REFUTED-with-proof — never a third; (4) object-level S/T records (incl. the GH rank-165+ tail)
take the CHECK lane (admissibility + matching), not the reproduce lane; (5) full-scope
exhaustion certificates (rings, R4/strata, hexagon) are the CATALOGUE'S OWN content — what
makes it more than a mirror — but are NOT the gate. Honest lanes must be EMPTY over the union
at the gate. Current truth: rings 353/353 blind-reproduced+cross-checked; union cats r1-7
verdicted (16 refutation theorems), r8-9 partial; object-level check lane 113/564, with 452
rows needing per-row wall attribution and the any-rank admissibility campaign registered.

**Enforcement — the NO-LEAK audit (`prototype/coverage_audit.py`):** every tracked set must
partition into DEFINITIVE + NAMED-DEFERRED with zero third-state items; the audit is RED until
then, red audits block step closures and the DONE gate, and the red list IS the todo inventory
(no progress claim outranks it).

**Stage-I DONE gate:** ring list self-enumerated with exhaustion certificate; F-level and
braiding-level completeness constructive (certificates, not empirics); multiplicity lifted; the
E2E clean-room replay green; genesis shipped; the external-DB validation archived as the FINAL
report in the annex. At this gate: the post-completion stack review (#40) and the license
execution.

### Stage II — realization side (next)

Levin–Wen factory from OUR certified F-data (unitary entries route in via the classifier's
flag) → numerical extraction (modular data from ground states; ITensor/TeNPy as UNTRUSTED
proposers, two independent implementations as cross-checks; licenses verified Apache-2.0, pin
`physics-tenpy>=1.0.4`) → chiral realizations. The realization lane's "verified" = scoped
numerics (the lane-relative bar); its closed loop: exact theory-side Drinfeld-center modular
data is the self-produced answer key. Realization canon separate from the theory canon;
correspondence edges are DB content. Cross-stack boundaries follow the same contract discipline
(model@v1 / extraction@v1 siblings).

### Stage III — demand-pulled extensions

Fermionic first (likely), then further well-defined profiles. Each extension = a
profile-registry addition + rule releases + catalogue growth through the SAME machine; the
general parallel rules, the contracts, and the equivalence-convention versioning are already
stated generally for this.

## 3. Cross-stage infrastructure

| Item | Status |
|---|---|
| Mechanization (no human/LLM in the data path, incl. transfer; logs never data carriers) | ✅ operative; log-bridge retirement pending |
| General parallelism rules (correctness first; committed machinery only; jobs = mechanical default, recorded) | ✅ codified + instantiated |
| Contracts (spec / verdicts / ring_result / kb-entry @v1) | ✅; schema evolution via the rule-evolution gate |
| Dynamic KB (intent-first events, plan-then-commit, idempotent) | ✅; `sources/manifest.json` ✅; SPINE CANON machinery ✅ (D5/D7 exact, D4 reversal edges, residual-gauge orders, 353/353 witness replays); coverage ❗OPEN: ring-level 29/30 but ENTRY-level 19.3% (1012/5235 — FR_8_1_0_1 alone holds 4224 entries, 1 covered; its children-sharded mint is the W5 knife). The step CLOSES at 100% entry cover, not before. + kb_index ✅ |
| Timing/telemetry (advisory, never trust-chain; env-stamped, no identifiers) | ✅ v1; keycount×degree buckets + peak-RSS + contention flags pending |
| Certificates program (trust decoupling; minimal permissive checker) | 📐 direction fixed (ADR 0013); replayable witnesses start in I.f |
| Two human gates only (rule evolution; genesis) | ✅ operative |
| Licensing (engine GPL-forced / trust-face MIT / DB CC-BY) | decided in layers; EXECUTES before repo-public or the first external contribution |

**The two enterprises (kept from the original roadmap — still the governing economics):**
populating the DB to the current ceiling is an automated, compute-bounded activity; RAISING the
ceiling — authoring profiles, rules, and formal checkers — is the human effort and the critical
path. The reachable grade of any entry equals the coverage of the released rule/checker library
(ADR 0001 D6); the rate limiter is the rule library, never compute.

## 4. The problem register (identified during development; every item named, none unknown)

**Science/capability walls** (window-relative, honest lanes carry them):
W1 six Groebner-timeout rings (FR_4_1_0_6, FR_5_1_0_6/7/10, FR_5_1_2_4, FR_7_1_2_12) — knives:
sysimage, bigger budgets, elimination strategy; W2 deep-real recognition (36 cats,
probe-certified beyond deg 24) → D4; W3 non-spherical pivotal terminal verdicts (6 entries) →
D2/#51; W4 non-cyclotomic hexagon fields → Hecke tier-2; W5 rank 8–9 enumeration scale
(96/142) → FP-positivity pruning + partial-exhaustion budgets — SAME wall class (2026-07-21): FR_8_1_0_1
spine minting TIMEOUT at 7200s (128 parents × 4096 children joint sweep; harvested F-orbits are
final, remainder resumes loss-free; knife = children-sharded minting over the campaign driver); W6 multiplicity → S4/#49;
W7 STRATA scaling — BROKEN by the bounded-membership knife (2026-07-21): degree-bounded std + lift_std-tracked cofactors certify emptiness in seconds where the full Groebner ran 2h+ (FR_4_1_0_4: 14/14 pivots at degBound=2, s=1; gen-3 campaign broke 5 of the 9 wall rings, every witness engine-free replayed 353/353). RESIDUE (4 rings): FR_4_1_0_5, FR_4_1_2_4, FR_5_1_0_3, FR_5_1_2_3 — knife ladder db<=4 misses and the full-std fallback burns the budget; next: deeper ladder (db 6-8, s to 16) in knife-only mode to separate 'needs deeper bound' from 'honestly surviving stratum' (the latter is catalogue content). Honest state: 14/23 certified, 9
TIMEOUT rows (resumable).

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
rank-8/9 enumeration → cell-level process sharding over the thread-parallel enumerator with
per-cell partial-exhaustion budgets; D4 recognition + e2e clean-room → `s2_campaign`/
`ring_pipeline` respectively. Serial runs only as validation-scale smoke tests.

## 5. Current position and near-term order

**Inside Stage I, closing I.b and entering I.e/I.f/I.g** — the pivot from *"prove the
instrument is right"* (the validation chapter; the v2 re-verify + convergence wave + FINAL
report close it) to *"the instrument produces OUR catalogue"* (the production chapter; the
S-track).

Near-term execution order: v2 convergence wave (FINAL report) → #46 enumerator build →
#47/#48 constructive completeness + registry → #44 finish + #45 E2E → #49 multiplicity →
genesis. Lean (I.i) proceeds in parallel as grades allow.
