# Multiplicity capability (D3 / I.g / #49) — design

**Audience:** theory-track builders; the genesis gate
**Status:** design (first draft 2026-07-24); GENESIS-BLOCKING by the standing ruling
(2026-07-20: the first public release includes multiplicity). Anchors: ADR 0013 (master
ordering: mult-free search architecture first → matrix-valued F/R capability →
full-region search), ADR 0016 D6 (equivalence@v2 re-key), ROADMAP I.g/W6.
**Test vectors in hand:** the (G2)_3 Kac–Peterson determination (max N = 2, exact-margin
modular data, `prototype/fixtures/kac_peterson_mult.json`); the union ledger's
out-of-window `multiplicity` boundary annotations (all become in-window at this
capability's release — milestone B re-closes the enlarged window at the same 100% bar).
**Corpus reality check (AUD-13, 2026-07-24):** AnyonWiki carries NO true multiplicity
F/R data — all 353 rings are multiplicity-free (multtab N>1 rows: zero corpus-wide),
and the round-trip's lone MULTIPLICITY grade traced to an upstream file shipped with
unresolved git merge-conflict markers (two mult-free cats spliced; the repeated keys
were the splice, not matrix entries). Every union multiplicity row is GH/Kac-sourced,
so matrix-LEVEL F/R validation data must be self-generated (see D3.2).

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

### D3.1 Contracts (spec@v2 + equivalence@v2)

- `spec@v2`: N carried as now (integers, already exact); F/R entries gain multiplicity
  index tuples. Representation: sparse map key = (a,b,c,d,e,f,α,β,γ,δ) → algnum (same
  exact-value encoding as v1; the v1 reader embeds as the all-indices-=1 slice, so v1
  specs REMAIN VALID v2 specs — no migration of existing artifacts).
- `equivalence@v2` (ADR 0016 D6): the catalogue key must be gauge-orbit-invariant under
  the enlarged group. v1's key vocabulary (kernel-monomial invariants / twist multisets)
  survives where gauge-invariant; the D6 re-key adds multiplicity-aware invariants
  (traces of R-matrices per channel, characters of the induced representations — all
  basis-independent by construction). Existing mult-free keys are UNCHANGED under the
  embedding (a compatibility theorem to be checked mechanically at re-key time: every
  v1 entry's v2 key equals its v1 key).

### D3.2 Checker first (verify before solve — the cheap half, and test data exists)

Extend the E2 ladder to matrix-valued data: pentagon/hexagon evaluation with
multiplicity sums; unitarity classification via singular values / polar decomposition
predicates (gauge-invariant: |det|, traces of R R†); admissibility unchanged at the
modular level (S/T are scalar matrices over the label set regardless of N).
Status (2026-07-24): the matrix PENTAGON checker is validated on both landed vectors
(embedding regression + Rep(A4) control); the matrix HEXAGON lift and the (G2)_3
object-level vector remain.

Validation vectors, in order (corrected per the AUD-13 corpus reality check — no
published machine-readable matrix F/R exists in our corpora):
(1) **the embedding regression — DONE (2026-07-24)**: every v1-verified
categorification, lifted via `spec_to_v2` (all-indices-1), must reproduce its v1
verdict through the matrix checker — hundreds of free test cases, zero new data, and
it proves the matrix code path degenerates correctly (landed: the v2 checker matches
v1 verdicts on lifted specs; a perturbed entry -> DISPROVED; a dropped entry ->
INPUT_INCOMPLETE);
(2) **(G2)_3 object-level**: modular-data admissibility vs the Kac–Peterson station
(S/T level; F/R-level for WZW towers is a later self-generation target);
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

1. **Slice + stabilizer accounting**: fix a partial gauge (echelon form per hom space),
   certify the residual variety's dimension equals the residual gauge dimension, and
   count orbits as connected components — component counting via radical/primary
   decomposition (Singular primdec is in the backend ladder for exactly this).
2. **Invariant-ring route**: compute gauge-invariant coordinates (the kernel-monomial
   machinery generalizes: traces of F/R words) and certify completeness in the
   invariant variety, which IS 0-dimensional; vdim semantics then transfer verbatim.
3. **Ocneanu-rigidity-backed finite enumeration**: rigidity guarantees finitely many
   orbits; a certificate of the form "k orbits found + the deformation cohomology
   H²=0 at each" — requires new checker rules (rule-evolution gate).

Route 2 is the design favorite (it reuses the spine/kernel-invariant machinery and
keeps R4's vocabulary), but the choice is explicitly OPEN until the mini-trial; the
losing routes are recorded as rejected-with-reasons.

### D3.5 Window re-close (milestone B)

Release = rules@vNEXT (profiles + equivalence@v2 + the new certificates) through the
rule-evolution human gate; then the enlarged union∩window (all `multiplicity`-deferred
rows) re-closes at the 100% bar: blind reproduction or refutation, zero leaks; the
(G2)_3 row flips from NAMED_DEFERRED to REPRODUCED_BY_OURS as the first scalp.

## 3. What does NOT change

Verdict discipline (TIMEOUT/UNRESOLVED stay operational); the classifier frame (ADR
0011 — non-unitary mult objects are classified, never rejected); the two human gates
(D3 rule releases pass gate 1; nothing else new); the honest-lane machinery; the
KB/event-sourcing model (spec@v2 entries are ordinary entries under the re-key).

## 4. Order of work and current position

D3.1 contracts → D3.2 checker (+ its three validation vectors) → D3.4 mini-trial
(certificate route decision) → D3.3 solver (behind the W1 preprocessing knife) → D3.5
release + re-close. D3.1 has LANDED (spec@v2 + its validator + the two normative
producer clauses from the Rep(A4) control); D3.2 is PARTIALLY COMPLETE — matrix
pentagon validated on both landed vectors, matrix hexagon lift and the (G2)_3
object-level vector remain — continuing under the light-compute policy; D3.3/D3.4
computations are bounded mini-trials by
construction. This document closes the "design doc pending" cell at ROADMAP I.g.
