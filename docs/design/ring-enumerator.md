# The L0 ring enumerator — owning the catalogue's first quantifier

**Status:** accepted claim-scoped category-lane design. Its retained finite
release is immutable evidence, not the current rapid-search path or a claim
about categorification. Current category-lane priority and implementation state
are owned by the [roadmap](../ROADMAP.md).

The selected historical snapshot `703d0b8` generated and freshly replayed the
multiplicity-free rank-1--7 window (1/2/4/10/16/39/43; 115 total). Three replay
paths reproduced the same `REPLAYED_FINITE_WINDOW_EXHAUSTION` bytes, and the
release-only writer published the seven `rings@v2` members plus the set
manifest root-last. `Enumerate.jl` provides deterministic static subtree
partitioning; `L0Exhaustion.jl` adds canonical immutable subtree artifacts,
whole-unit resume, accepted-leaf digests, and a fresh full-cover replayer. The
released manifest selects exactly ranks 1--7 at
`fusion_multiplicity_window_max=1`; it claims neither categorification, larger
multiplicity, unlisted ranks, nor an absolute census. Historical predecessor
outputs do not inherit that claim. ADR 0016 fixes what an entry is; this design
fixes where the ring list comes from.

Current whole-rank execution uses `autotqft.search.rings` for plans, storage,
attempt recovery, replay assembly and the existing finite-release boundary.
The process-local `RingSearch` worker exposes the unchanged reference,
partial-canonical and incremental-associativity mathematical kernels, with
greedy native subtree threading and ordinary native ring checks. Python
independently checks every complete leaf and canonical identity. The old
Julia control owner and its campaign/fixture commands are retired; historical
campaign replay uses its producing Git revision. The older `rings@v1` producer
and in-memory scheduler remain retired. This does not reinterpret historical
records, rewrite completed DBs or expand the released finite window.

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

- **Released historical grade — deterministic complete-run record:** the search is a pure function of
  `(n, cell order, pruning rules)`. A successful invocation visits every in-memory subtree,
  records its prefix and counters, rung-0 checks every accepted leaf, and hashes the emitted
  list under a declared encoding. Counters are telemetry; they do not independently prove that
  no subtree or accepted leaf was omitted.
- **Released finite-window contract:** one canonical plan
  binds rank, multiplicity window, ruleset, code snapshot, implementation-source hashes, every
  canonical duality layout, and every consistent prefix. Each completed subtree is written once
  with exact counters, rung-0-clean accepted leaves, and an accepted-leaf digest. A partial or
  merely complete index always carries `scientific_exhaustion_claim=false`. Only a fresh replayer
  that rebuilds the exact cover, reruns every subtree, rechecks every ring, and compares every
  artifact can emit `REPLAYED_EXHAUSTION`. The cross-rank release additionally
  binds every listed plan/index/replay exactly once, independently checks every
  accepted ring and collision-safe identity in Python, and emits
  `REPLAYED_FINITE_WINDOW_EXHAUSTION` only after every replay byte is reproduced.
- **Common-mode boundary:** the fresh subtree replay intentionally reruns the
  same committed enumerator. It proves that the deterministic plan is complete,
  that no planned subtree or leaf was lost in persistence, and that every
  output survives exact checking; it is not a second derivation of the search
  tree. Search completeness still rests on the audited exhaustive binary-cell
  construction, the fully-determined-associativity-only pruning rule, the full
  stabilizer quotient, and regressions. The independent Python path checks
  based-ring validity and identity, not enumeration completeness.
- **Executed grade for the selected window:** clean snapshot `703d0b8` ran and
  freshly replayed every rank-1--7 subtree with the source firewall closed,
  retained the exact artifact set and cross-rank release identity, and admitted
  the 115-member finite based-ring-window claim only after every declared
  member was checker-clean and no planned subtree was missing or unexpected.
  Any successor window must repeat this contract under its own frozen manifest;
  the current release does not transfer exhaustion to rank 8, higher
  multiplicity, or categorifications.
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
| beyond-frontier discovery | interesting objects past certified bounds | the [symmetry coordinate](symmetry-native-proposal-lane.md) of the shared search line supplies proof-carrying family coverage; optional heuristic proposals may add positives but no coverage |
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
remains the route here to a global finite `(categorical rank, maximum fusion
multiplicity)` exhaustion claim. A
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

## Parallel instantiation and durable partial exhaustion

The serial-first build violated our own instantiation discipline; corrected as follows.

- **Tree work reduces to the flat-list pattern**: the first `PREFIX_DEPTH` orbit cells are
  enumerated serially into the consistent prefix assignments — a STATIC partition into
  independent subtrees. The partition is a fixed function of n alone (never of the worker
  count): results and certificates are jobs-invariant (general rule 7).
- **Thread grain, by evidence (general rule 3)**: `Enumerate.jl` is pure-functional integer
  Julia — no Singular, no global state — so Julia THREADS are the legal grain here, unlike the
  Singular-backed lanes (process isolation). Same rules, different engine evidence, different
  grain: this is what "the rules are general" buys.
- The proposed campaign writes only after a whole subtree completes; it does not perform
  high-frequency persistence inside algebraic enumeration. A positive
  `operational_max_new_subtrees` stops one invocation after a deterministic prefix of missing
  jobs and emits `PARTIAL_NONTERMINAL`; zero disables the stop. Resume validates and preserves
  existing immutable artifacts, reconstructs the remaining obligations, and cannot promote a
  partial set. Thread count and the operational stop do not enter the mathematical plan.
- These mechanisms remain a hard prerequisite to the rank-8/9 production campaign because the
  proposal still needs clean-snapshot release evidence through rank 7.

## Staging + integration

Ranks 1–7 have now been rerun from clean snapshot `703d0b8`, freshly replayed,
and assembled under the explicit finite release manifest. The per-rank counts
are 1/2/4/10/16/39/43 and the 115-ring cross-rank artifact carries
`REPLAYED_FINITE_WINDOW_EXHAUSTION`; two separately invoked builders plus the
initial member replays produced identical canonical bytes. The release-only
single writer has promoted all seven `rings@v2` files and published the exact
set manifest last. Every product consumer now validates that manifest, all
rank-file digests, and the bound release before reading a ring; there is no
historical `rings@v1` fallback. File-universe, release-digest, mutation, and
consumer-bypass controls pass. Ranks 8–9 remain proposal/successor census work
unless a later reviewed manifest actually selects them; passing the rank-7
gate does not by itself expand the Stage-I scientific scope.
Julia, exact integers, in the exact-core env; parallelism (if needed at ranks 8–9) = the GENERAL
rules instantiated over disjoint duality-type subtrees (rule 1: subtree independence; rule 4:
partition of the involution classes; rule 7: output canonical, order-independent).
The current `rings@v2` input embeds the exact replay, binds the canonical
cross-rank release and collision-safe identity digest, and is covered by a
manifest over the complete rank-file set. Historical `rings@v1` records are
audit history only and carry no current product authority.
