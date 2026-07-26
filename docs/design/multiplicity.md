# Multiplicity capability (D3 / I.g / #49) — design

**Audience:** theory-track builders; the genesis gate
**Status:** open implementation design (first draft 2026-07-24; correctness audit
2026-07-25; window policy accepted in ADR 0018);
GENESIS-BLOCKING by the standing ruling
(2026-07-20: the first public release includes multiplicity). Anchors: ADR 0013 (master
ordering as refined by ADR 0018: mult-free search architecture first →
matrix-valued F/R capability → versioned bounded-multiplicity windows with no
fixed ceiling), ADR 0016 D6 (equivalence@v2 re-key), ROADMAP I.g/W6.
**Test vectors in hand:** the (G2)_3 Kac–Peterson determination (rank 6, max N = 2,
exact-margin modular data, `prototype/fixtures/kac_peterson_mult.json`); the neutral
rank-5 factor of (A2)_4 (max N = 2,
`prototype/fixtures/a2_level4_factor_mult.json`); and the union ledger's out-of-window
`multiplicity` boundary annotations. The latter are validation targets, not a substitute
for bounded ring enumeration.
**Corpus reality check (AUD-13, 2026-07-24):** AnyonWiki carries NO true multiplicity
F/R data — all 353 rings are multiplicity-free (multtab N>1 rows: zero corpus-wide),
and the round-trip's lone MULTIPLICITY grade traced to an upstream file shipped with
unresolved git merge-conflict markers (two mult-free cats spliced; the repeated keys
were the splice, not matrix entries). Every union multiplicity row is GH/Kac-sourced,
so matrix-LEVEL F/R validation data must be self-generated (see D3.2).

**Scope correction:** the current L0 enumerator owns only the multiplicity-free
first quantifier `N in {0,1}`. The stations below mostly address a *given*
multiplicity-bearing fusion ring. They do not enumerate the ring list. A complete
multiplicity release additionally needs a finite declared `(rank, maximum fusion
multiplicity)` window, a sound exhaustive ring generator for that window, and a
replayed exhaustion certificate. “Includes a multiplicity example” is not
“complete over multiplicity.”

## 1. What lifts, mathematically

With fusion multiplicities N^{ab}_c > 1 every hom space Hom(a⊗b, c) carries a basis
index α ∈ {1..N^{ab}_c}:

- **F-symbols become MATRICES**: [F^{abc}_d]_{(e,α,β),(f,γ,δ)} — block-indexed by the
  internal channel AND its multiplicity indices; the pentagon becomes matrix identities
  with sums over internal multiplicity labels.
- **R-symbols become matrices** [R^{ab}_c]_{α,β} acting on the multiplicity space.
- **The gauge group becomes CONTINUOUS AND NON-ABELIAN**: a gauge transformation is an
  element of ∏_{a,b,c} GL(N^{ab}_c) (mult-free: the torus of scalars). This single fact
  drives every design decision below.

## 2. The five stations

### D3.1 Contracts (spec@v2 landed; equivalence@v2 open)

- `spec@v2`: N carried as now (integers, already exact); F/R entries gain multiplicity
  index tuples. Representation: sparse map key = (a,b,c,d,e,f,α,β,γ,δ) → algnum (same
  exact-value encoding as v1; the v1 reader embeds as the all-indices-=1 slice, so v1
  specs REMAIN VALID v2 specs — no migration of existing artifacts).
- `equivalence@v2` (ADR 0016 D6): the catalogue key must decide orbits under
  `prod GL(N^{ab}_c)` together with `Aut(N)`. This is not implemented. In
  particular, an `R^{ab}_c` block for `a != b` maps between two separately
  gauged multiplicity spaces, so its ordinary trace is not intrinsically
  defined as a gauge invariant; a finite collection of convenient traces may
  also fail to separate orbits. The release needs either an exact orbit-witness
  procedure or a proven separating invariant/canonical-form theorem on the
  admitted solution locus. Existing multiplicity-free keys require a
  mechanically checked compatibility map; equality of displayed hash strings
  is not assumed.

### D3.2 Checker first (verify before solve — the cheap half, and test data exists)

Extend the E2 ladder to matrix-valued data: pentagon/hexagon evaluation with
multiplicity sums and explicit rigidity predicates. Unitarity is a separate
existential compatible-metric problem: singular values and `R R†` in an
arbitrary `GL` presentation depend on the chosen bases and cannot certify
unitarizability. A unitary claim requires supplied or constructed positive
Hermitian forms and an exact check that F and R are unitary with respect to
those forms. Modular S/T remain label-indexed scalar data after the necessary
pivotal/spherical/ribbon structure has been supplied or constructed.
Status (2026-07-25): the matrix PENTAGON checker is validated on both landed F-level
vectors (embedding regression + Rep(A4) control). Independent Kac–Peterson/Verlinde
recomputations determine the N-level data of both multiplicity rows in the current
committed external-union snapshot: (G2)_3 has rank 6 and max N = 2; the neutral factor
of (A2)_4 has rank 5, max N = 2, and its sole coefficient greater than one is
\(N^{(1,1),(1,1)}_{(1,1)}=2\). The matrix HEXAGON lift and matrix F/R controls remain.

Validation vectors, in order (corrected per the AUD-13 corpus reality check — no
published machine-readable matrix F/R exists in our corpora):
(1) **the embedding regression — DONE (2026-07-24)**: every v1-verified
categorification, lifted via `spec_to_v2` (all-indices-1), must reproduce its v1
verdict through the matrix checker — hundreds of free test cases, zero new data, and
it proves the matrix code path degenerates correctly (landed: the v2 checker matches
v1 verdicts on lifted specs; a perturbed entry -> DISPROVED; a dropped entry ->
INPUT_INCOMPLETE);
(2) **external N-level determinations — DONE at the exact modular-data level
(2026-07-25)**: (G2)_3 and the neutral rank-5 factor of (A2)_4 are independently
recomputed from Kac–Peterson S and Verlinde N at 60 decimal digits with a 1e-30
admission margin. Their F/R-level data remain a later self-generation target. The
`GH:5fieldsx` identity is still rechecked against the pinned source during the lossless
external-source sweep; the local fixture does not replace that source-object mapping;
(3) **a self-built small matrix example — DONE (2026-07-24)**: Rep(A4), rank 4 with the
genuine N^{33}_3 = 2 channel (`prototype/mult_control.py`, its committed writer;
`prototype/fixtures/mult_control_a4.spec.json`): 123 exact F entries, matrix pentagon
PROVED. The control surfaced two CONTRACT clauses now normative for every spec@v2
producer: (i) every in-box entry is EXPLICIT, exact zeros included — absence means
"not computed", never "zero"; (ii) the unit-slot intertwiner gauge is FIXED at the
canonical scale-1 identity (the checker's unit-identity convention; normalizing unit
intertwiners is an illegal gauge and breaks every pentagon threading a unit internal).

### D3.3 Solver (matrix-valued pentagon)

The variables are now matrix ENTRIES; system size multiplies by ∏ N² factors on top of
the already-fatal v1 scale (the W1 finding: rank-6 mult-free = 2979 vars OOMs every
general-purpose engine). CONSEQUENCE: the mult solver is NOT "v1 with more variables" —
it launches only behind the W1 preprocessing knife — as landed: solitary-linear +
unit-monomial binomial elimination localized at 1x1-block units, cheap-first
threshold ladder, budget stop, target-size gate (docs/design/ring-pipeline.md,
localized-completeness section); component splitting remains an unlanded idea —
which is therefore a D3.3 PREREQUISITE, not an optimization.
Sequencing per ADR 0013 stands: architecture now, capability after the knife.

### D3.4 Completeness certificates under a continuous gauge group (the research core)

THE hard problem, named plainly: v1's R4 certificate counts points (vdim of the
gauge-fixed 0-dim ideal). With ∏ GL(N) gauge freedom the solution variety is
POSITIVE-dimensional by construction (orbits), and naive gauge fixing no longer reduces
to isolated points (non-abelian stabilizers). Candidate routes, to be settled by a
dedicated mini-trial before D3.3 work begins:

1. **Slice + stabilizer accounting**: fix a partial gauge (echelon form per hom space)
   and construct an exhaustive stratum cover. Dimension equality alone does not count
   orbits, and connected components need not be individual orbits; stabilizers and
   nonclosed-orbit behavior require explicit proof.
2. **Invariant-ring route**: compute gauge-invariant coordinates (the kernel-monomial
   torus machinery does not automatically generalize to the nonabelian group).
   A trace-word/quiver-invariant construction is usable only after proving that it
   separates the relevant closed orbits and that the resulting quotient scheme is
   zero-dimensional with replayable degree/count evidence.
3. **Ocneanu-rigidity-backed finite enumeration**: rigidity guarantees finitely many
   orbits for fixed fusion data, but `H²=0` at each found point proves local rigidity,
   not that no other orbit was missed. It must be paired with a global algebraic
   degree, quotient, or exhaustive-cover certificate.

No route is selected. The mini-trial must exhibit a nontrivial exact example,
state the quotient theorem it relies on, and replay both coverage and
exactly-once counting before a route can be accepted.

### D3.5 Window re-close (milestone B)

Release = rules@vNEXT (profiles + equivalence@v2 + the new certificates) through the
rule-evolution human gate; then the enlarged union intersected with the declared window
re-closes at the 100% bar: blind reproduction or refutation, zero leaks. In the current
committed union snapshot the two explicitly multiplicity-deferred rows are
`GH:5fieldsx` and (G2)_3, and both fit the provisional `max N <= 2` hypothesis.
A regenerated, lossless pinned-source census may expose more rows or a larger
multiplicity; every such row is accounted for before the first release cap is frozen.

### D3.6 The missing first quantifier

Choose and version a finite release window `(rank <= r_max,
max N^{ab}_c <= m_max)`. Extend the L0 generator from binary orbit cells to
bounded integer cells with sound associativity/Frobenius/duality propagation,
canonicalization, durable subtree certificates, and independent replay.
Reconcile each window first with external lists, then demote those lists to the
annex. Increasing `m_max` is a window expansion with a new exhaustion
campaign; no finite `m_max` may be described as “all multiplicities.”

**Accepted window policy (ADR 0018):**

```text
rank <= 6
max_{a,b,c} N^{ab}_c <= m_external

m_external = the largest exactly reconstructed fusion multiplicity among every
source object of rank <= 6 in the losslessly enumerated pinned object-level
union of AnyonWiki, Gannon--Hoehn--Yamauchi, and the versioned local Kac
database
```

The current committed evidence gives only the provisional hypothesis
`m_external = 2`: it covers both presently known external multiplicity residuals but has
no special theoretical status. The lossless census must confirm or increase it. If any
source row lacks an exact N reconstruction, the census remains incomplete rather than
assigning a smaller cap.
Kac records are a third external-database membership set, although not a third
online set. Shared Kac generation provenance lowers corroboration independence
without removing any source row from the census.

After the external rank-at-most-6 slice re-closes, the project must increase `m_max`
beyond `m_external` in separately versioned discovery windows. No finite `max N` is a
permanent theory boundary. The long-term program has no fixed multiplicity ceiling;
resource limits may produce `TIMEOUT` or `UNRESOLVED`, never a scientific exclusion of
larger multiplicities.

## 3. What does NOT change

Verdict discipline (TIMEOUT/UNRESOLVED stay operational); the classifier frame (ADR
0011 — non-unitary mult objects are classified, never rejected); the two human gates
(D3 rule releases pass gate 1; nothing else new); the honest-lane machinery; the
KB/event-sourcing model (spec@v2 entries are ordinary entries under the re-key).

## 4. Order of work and current position

D3.1 typed input contract → D3.2 checker (+ its three validation vectors) → D3.4
quotient/completeness mini-trial → equivalence@v2 decision → D3.3 solver
(behind the W1 preprocessing knife) → D3.6 bounded multiplicity-ring
enumeration → D3.5 release + re-close. Only the `spec@v2` part of D3.1 has
landed; the equivalence relation remains open. D3.2 is PARTIALLY COMPLETE — matrix
pentagon is validated on both landed F-level vectors and both current external
multiplicity rows have exact N-level determinations; matrix hexagon and matrix F/R
controls remain. D3.3/D3.4 computations are bounded mini-trials by construction.
This document closes the "design doc pending" cell at ROADMAP I.g. The window policy is
accepted; the pinned census that determines `m_external`, the quotient route, and the
implementation remain open.
