# The L0 ring enumerator — owning the catalogue's first quantifier

Status: design + first build landed; assurance correction 2026-07-25. `Enumerate.jl` has a
deterministic static subtree partition and has completed ranks 1--7, but it does not yet have
durable subtree artifacts, budget/resume, or an independent exhaustion replayer. Those outputs
are exact candidate lists and complete-run records, not yet admitted exhaustion certificates.
ADR 0016 fixes what an entry is; this design fixes where the ring list must ultimately come from.

## Object

Multiplicity-free based rings of rank n: basis `{1 = x_1, ..., x_n}`, an involution `*` on the
basis fixing the unit, structure constants `N ∈ {0,1}^{n^3}` satisfying unit rows/columns,
simple-unit pairing `N(a,b,1) = δ_{b,a*}`, associativity, and the duality compatibilities
(anti-multiplicativity, Frobenius reciprocity — checked even where derivable: the enumerator's
output must pass the rung-0 checker verbatim). Commutativity is NOT assumed (Vec_{S3}).

## Implemented method: exact backtracking with leaf canonicalization

1. **Duality first.** Enumerate involutions `*` on `{x_2..x_n}` up to conjugation by S_{n-1}
   (i.e., the number of self-dual elements; pairs are interchangeable) — a tiny outer loop that
   fixes the symmetry group for stage 2 to the stabilizer `Stab(*) ≤ S_{n-1}`.
2. **Cell order.** Fill `N(a,b,c)` (non-unit triples, quotiented by the duality symmetries
   `N(a,b,c) = N(b*,a*,c*) = N(a*,c,b)` — one representative per Frobenius orbit) in a fixed
   canonical cell order (lex on orbit representatives).
3. **Implemented sound pruning:** a branch dies only when an associativity identity whose two
   sides are already fully determined fails. Pairing and Frobenius symmetries are built into the
   cells. Interval propagation, FP-positivity bounds, and partial canonical augmentation are
   prospective optimizations; they are not present in `enum@v1` and may be added only with a
   soundness regression.
4. **Leaf canonicity:** a completed table is retained only if it is the lexicographic minimum of
   its `Stab(*)` orbit. Output has one representative per ring-isomorphism class, with `Aut(N)`
   computed as the leaf stabilizer. The current implementation does not prune noncanonical
   partial branches.
5. **Layer-0 propose/verify:** every emitted ring is passed through `Verify.verify_based_ring`
   before it exists downstream — the enumerator is an untrusted proposer like everything else.

## Exhaustion assurance (honest grading)

- **Current grade — deterministic complete-run record:** the search is a pure function of
  `(n, cell order, pruning rules)`. A successful invocation visits every in-memory subtree,
  records its prefix and counters, rung-0 checks every accepted leaf, and hashes the emitted
  list under a declared encoding. Counters are telemetry; they do not independently prove that
  no subtree or accepted leaf was omitted.
- **Required release grade — replayable exhaustion:** persist each deterministic subtree as an
  independently addressable artifact with input/ruleset binding, accepted-leaf digest, terminal
  counters, and a completed/pending state; implement budgeted execution and lossless resume; then
  independently rebuild the prefix partition, replay pruning/leaf checks, verify the disjoint
  cover, and recompute the final list digest. A full-rank claim is admitted only when every
  subtree is closed and the union is checker-clean.
- **Upgrade path (same program as A1's witnesses):** an independent second implementation
  (different language or different cell order — the tree differs, the LIST must not) turns
  common-mode exhaustion into a cross-checked one; the Lean lane's eventual target is the
  pruning rules' soundness lemmas (a prune may never remove a completable table).
- **Validation annex:** exact reconciliation against AnyonWiki's 353 (ranks 1–9), one rank at a
  time — any diff is a finding on one side or the other (either our prune is unsound or the
  corpus list has a gap; both are results).

## Search technology selection: mechanical completeness, agentic control, experimental AI proposal

The search functions have different authority and therefore do not admit one
blanket “LLM-based versus mechanical” answer:

| Function | Nature | Verdict |
|---|---|---|
| coverage generation (certified lane) | finite CSP exhaustion | mechanical — completeness certificates only exist for deterministic search trees |
| frontier scheduling | state-dependent strategy and priority | one main agent nominates an eligible action; a deterministic kernel enforces contracts, locks, budgets, and postconditions; a deterministic fallback remains |
| beyond-frontier discovery | interesting objects past certified bounds | the [symmetry-coordinate construction lane](symmetry-native-proposal-lane.md) supplies proof-carrying family coverage; optional heuristic proposals may add positives but no coverage |
| target-directed entry | invariants → objects | constrained solvers and constructors, with AI proposal as an untrusted experimental input |

Hard algebraic constraints, finite-window completeness, and replay make
mechanical enumeration the correct owner of the L0 quantifier. That conclusion
does not establish that generative proposals are useless or illegal. A
stochastic proposal need not be rediscovered in a clean-room run: its frozen
exact artifact can be independently reverified, while only deterministic
enumerators and construction manifests contribute to completeness.

AI may therefore plan, propose direct data or structured ansatzes, author
candidate constructors, and engineer rules. During a frozen campaign it may
not alter the verifier, and neither a model miss nor repeated failure excludes
anything. Whether candidate generation belongs directly in the main agent, in
an on-demand worker, or in a permanent specialized subagent is unresolved and
must be measured under the protocol in
[agentic-theory-control-and-proposal-experiments.md](agentic-theory-control-and-proposal-experiments.md).

The technology ruling therefore creates two required mechanical production
quantifiers, not one search plus a heuristic shortcut. Category-coordinate L0
remains the route here to a global finite `(rank, max N)` exhaustion claim. A
symmetry-coordinate family producer may jump directly to a high-rank positive
construction and retain a traceable theory-to-lattice seed, but its replayed
cover says only that its declared family manifest was exhausted. Both routes
meet only at exact category equivalence; modular fingerprints and family names
do not deduplicate them.

## The frontier controller (agent choice, mechanically constrained execution)

The main agent decides work order and proposal strategy from the DB frontier
(what exists, what is `UNRESOLVED`/`TIMEOUT`, and which windows are exhausted),
coverage obligations, typed wall diagnostics, the cost model, and per-wave
budgets. Its choice is untrusted. A committed control kernel checks that the
action is eligible under the frozen action contract and then executes it;
mechanical postconditions, not agent narration, advance state. Every choice and
resolved input is recorded. A deterministic policy remains as a safe fallback
and as a comparison arm, not as the only permitted intelligence.

## Parallel instantiation; durable partial exhaustion still pending

The serial-first build violated our own instantiation discipline; corrected as follows.

- **Tree work reduces to the flat-list pattern**: the first `PREFIX_DEPTH` orbit cells are
  enumerated serially into the consistent prefix assignments — a STATIC partition into
  independent subtrees. The partition is a fixed function of n alone (never of the worker
  count): results and certificates are jobs-invariant (general rule 7).
- **Thread grain, by evidence (general rule 3)**: `Enumerate.jl` is pure-functional integer
  Julia — no Singular, no global state — so Julia THREADS are the legal grain here, unlike the
  Singular-backed lanes (process isolation). Same rules, different engine evidence, different
  grain: this is what "the rules are general" buys.
- The implementation currently launches every subtree and returns only after all finish.
  Per-subtree prefixes and counters make the partition visible, but there is no budget input,
  durable completion artifact, resume reader, or independent replay. Therefore an interrupted
  run currently certifies nothing and loses its unfinished work. These mechanisms are a hard
  prerequisite to the rank-8/9 production campaign, not something to add after it starts.

## Staging + integration

Ranks 1–7 have complete deterministic-run outputs and exact corpus reconciliation. They remain
pre-release evidence until the exhaustion artifact/replayer above is implemented and those ranks
are replayed under it. Ranks 8–9 follow only after that gate.
Julia, exact integers, in the exact-core env; parallelism (if needed at ranks 8–9) = the GENERAL
rules instantiated over disjoint duality-type subtrees (rule 1: subtree independence; rule 4:
partition of the involution classes; rule 7: output canonical, order-independent).
Output contract: `rings@v1` (list of canonical N + duality + |Aut| + a historically named
`certificate` block whose `claim_grade` currently says
`DETERMINISTIC_COMPLETE_RUN_RECORD`), consumed by ring_pipeline production mode as the search
producer. The field name never promotes the block to a released exhaustion certificate; only
the replayed assurance fields and independent cover replayer can do that.
