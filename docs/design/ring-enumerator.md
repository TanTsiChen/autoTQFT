# The L0 ring enumerator — owning the catalogue's first quantifier

Status: design + first build landed (Enumerate.jl; see the 2026-07-21 addendum below) (S1 of the science-goal audit; task #46). ADR 0016 fixes what an entry is; this
fixes where the RING LIST comes from: today "all fusion rings of rank r" is inherited from
AnyonWiki — the last external link in the completeness claim. The enumerator replaces it with our
own certified enumeration; the corpus then demotes to a validation-annex oracle here too.

## Object

Multiplicity-free based rings of rank n: basis `{1 = x_1, ..., x_n}`, an involution `*` on the
basis fixing the unit, structure constants `N ∈ {0,1}^{n^3}` satisfying unit rows/columns,
simple-unit pairing `N(a,b,1) = δ_{b,a*}`, associativity, and the duality compatibilities
(anti-multiplicativity, Frobenius reciprocity — checked even where derivable: the enumerator's
output must pass the rung-0 checker verbatim). Commutativity is NOT assumed (Vec_{S3}).

## Method: canonical-form backtracking (isomorph-free by construction)

1. **Duality first.** Enumerate involutions `*` on `{x_2..x_n}` up to conjugation by S_{n-1}
   (i.e., the number of self-dual elements; pairs are interchangeable) — a tiny outer loop that
   fixes the symmetry group for stage 2 to the stabilizer `Stab(*) ≤ S_{n-1}`.
2. **Cell order.** Fill `N(a,b,c)` (non-unit triples, quotiented by the duality symmetries
   `N(a,b,c) = N(b*,a*,c*) = N(a*,c,b)` — one representative per Frobenius orbit) in a fixed
   canonical cell order (lex on orbit representatives).
3. **Propagation + pruning at every assignment:** partial associativity residues (any fully
   determined instance of `Σ_e N(a,b,e)N(e,c,d) = Σ_e N(b,c,e)N(a,e,d)` must already hold;
   any instance whose remaining cells cannot fix a violated bound prunes), pairing totals
   (each `a` has exactly one dual — built in), and the row-growth bound from
   Frobenius–Perron positivity (the partial fusion matrix `N_a` must admit a positive
   eigenvector — cheap necessary integer bounds applied incrementally).
4. **Canonicity test (McKay-style canonical augmentation):** a completed (or extended) partial
   table is kept only if it is the lexicographic minimum of its `Stab(*)`-orbit. Output is
   therefore one representative per ring-isomorphism class, with `Aut(N)` obtained for free as
   the stabilizer computed during the final canonicity check.
5. **Layer-0 propose/verify:** every emitted ring is passed through `Verify.verify_based_ring`
   before it exists downstream — the enumerator is an untrusted proposer like everything else.

## The completeness certificate (honest grading)

- **v1 grade — deterministic exhaustion:** the search is a pure function of (n, cell order,
  pruning rules); the certificate is the REPLAYABLE RUN: rule-set version, node/prune/accept
  counters per depth, and the content hash of the emitted list. Same program, same tree.
- **Upgrade path (same program as A1's witnesses):** an independent second implementation
  (different language or different cell order — the tree differs, the LIST must not) turns
  common-mode exhaustion into a cross-checked one; the Lean lane's eventual target is the
  pruning rules' soundness lemmas (a prune may never remove a completable table).
- **Validation annex:** exact reconciliation against AnyonWiki's 353 (ranks 1–9), one rank at a
  time — any diff is a finding on one side or the other (either our prune is unsound or the
  corpus list has a gap; both are results).

## Search technology selection (decided, 2026-07-20): MECHANICAL core, LLM at the rule-evolution gate

The lead asked the question directly (LLM-based vs mechanical); the analysis by the search's four
functions settles it:

| Function | Nature | Verdict |
|---|---|---|
| coverage generation (certified lane) | finite CSP exhaustion | mechanical — completeness certificates only exist for deterministic search trees |
| frontier scheduling | cost prediction + priority | mechanical execution of a VERSIONED policy (see below); policy authorship is meta-lane |
| beyond-frontier discovery | interesting objects past certified bounds | construction library (proof-carrying families: pointed, TY, near-group, quantum groups, doubles, gaugings) + exhaustive low-rank — historically the ONLY sources; generative guessing of raw N dies at the constraint density |
| target-directed entry | invariants → objects | constrained search (mechanical) |

Two decisive arguments: (1) DOMAIN STRUCTURE — hard algebraic constraints, small combinatorial
core, completeness-as-deliverable, an exact verifier as fitness oracle: the best case for
mechanical search, the worst case for generative proposals; (2) REPLAYABILITY — the autonomy
loop must pass the E2E clean-room replay; any runtime LLM call makes proposals unreplayable and
the determinism assertion unsatisfiable, so LLM has no legal position INSIDE the loop.

LLM's position (irreplaceable, outside the data path, at the rule-evolution gate): author the
scheduler policy / construction library / pruning lemmas (compiled into versioned code),
interpret anomalies and outputs into conjectures for the Lean lane, curate the literature list
of known exotic targets (annex). Admissible hybrid: LLM-AUTHORED heuristics (branch/variable
order) compiled into code — they affect visit ORDER only, never the exhausted result set.
Rejected: runtime LLM proposals; any LLM contribution to a completeness claim. This aligns with
the north-star economics: the rate limiter is the rule/checker library — LLM accelerates rule
AUTHORSHIP (the critical path), not candidate generation (compute-bounded, already cheap).

## The frontier scheduler (policy versioned, execution mechanical)

The scheduler decides work order, never content: inputs = the DB frontier (what exists, what is
UNRESOLVED/TIMEOUT, which ranks are exhausted), the cost model (timing profile keyed by
pentagon-key count × field degree — the telemetry program feeds exactly this), and per-wave
budgets. Policy (rank order, exhaust-vs-deepen weighting, retry budgets for censored items) is a
versioned artifact authored at the rule-evolution gate; the loop executes it mechanically.

## Parallel instantiation + PARTIAL-EXHAUSTION certificates (added 2026-07-21, lead's catch)

The serial-first build violated our own instantiation discipline; corrected as follows.

- **Tree work reduces to the flat-list pattern**: the first `PREFIX_DEPTH` orbit cells are
  enumerated serially into the consistent prefix assignments — a STATIC partition into
  independent subtrees. The partition is a fixed function of n alone (never of the worker
  count): results and certificates are jobs-invariant (general rule 7).
- **Thread grain, by evidence (general rule 3)**: `Enumerate.jl` is pure-functional integer
  Julia — no Singular, no global state — so Julia THREADS are the legal grain here, unlike the
  Singular-backed lanes (process isolation). Same rules, different engine evidence, different
  grain: this is what "the rules are general" buys.
- **PARTIAL-EXHAUSTION semantics (the completeness-level analog of the honest TIMEOUT
  verdict)**: certificates are PER-SUBTREE counters plus their deterministic sum. A budgeted
  run that finishes subtrees 1..j holds a *certified partial cover* ("these subtrees are
  exhausted; here is the resumable remainder") instead of all-or-nothing — window-relative
  honesty extended to enumeration completeness itself. Full budget/resume machinery lands when
  ranks 8–9 need it; the certificate shape is in place now.

## Staging + integration

Ranks 1–5 first (counts small, walls known), then 6–7, then 8–9 (the corpus's own frontier).
Julia, exact integers, in the exact-core env; parallelism (if needed at ranks 8–9) = the GENERAL
rules instantiated over disjoint duality-type subtrees (rule 1: subtree independence; rule 4:
partition of the involution classes; rule 7: output canonical, order-independent).
Output contract: `rings@v1` (list of canonical N + duality + |Aut| + certificate block), consumed
by ring_pipeline production mode as the search producer — closing the autonomy loop's front end.
