# Multiplicity capability (D3 / I.g / #49) — design

**Audience:** theory-track builders; the genesis gate
**Status:** open implementation design (first draft 2026-07-24; correctness audit
2026-07-25; window policy accepted in ADR 0018). The first public product is
intended to include a finite multiplicity window, so every capability required
by that frozen window is genesis-blocking. Local matrix verification,
candidate-specific equivalence, global quotient exhaustion, matrix solving,
and multiplicity L0 are nevertheless different propositions: none is a
universal prerequisite for a scalar discovery or for a matrix claim that does
not assert the stronger census. Anchors: ADR 0013 (master
ordering as refined by ADR 0018: mult-free search architecture first →
matrix-valued F/R capability → versioned bounded-multiplicity windows with no
fixed ceiling), ADR 0016 D6 (equivalence@v2 re-key), ROADMAP I.g/W6.
In this document `m_max` always means the maximum fusion coefficient
`max_{a,b,c} N^{ab}_c`; it is never an equation truncation or an operational
budget.

**Test vectors in hand:** the (G2)_3 Kac–Peterson determination (rank 6, `m_max = 2`,
exact-margin modular data, `prototype/fixtures/kac_peterson_mult.json`); the neutral
rank-5 factor of (A2)_4 (`m_max = 2`,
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
- **R-symbols become matrices** [R^{ab}_c]_{α,β}. In the accepted joint-gauge
  convention they are basis-expansion matrices
  `c_ab(B_ab)=R^{ab}_c B_ba`: the first index is the source-basis row and the
  second the target-basis column, so
  `R'^{ab}_c=U^{ab}_c R^{ab}_c (U^{ba}_c)^-1`.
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

  A proposal-only supplied-witness replayer now checks one exact positive
  membership claim: a unit-fixing fusion-ring automorphism pulls back the
  source parent, one complete invertible matrix is supplied on every nonzero
  fusion space, unit-adjacent matrices are fixed to the identity, and every
  transformed F and R block is compared exactly. The Rep(A4) control exercises
  both its nontrivial `1p <-> 1pp` ring automorphism and a non-diagonal
  `GL(2)` change on `Hom(3 tensor 3,3)`. A separate exact bridge checks the
  common unit scalar of a full gauge and removes it by a scalar coboundary,
  proving that the strict-unit witness convention does not discard such
  equivalences. These are necessary witness primitives, not the
  `equivalence@v2` decision: failure to find or replay a supplied witness does
  not prove inequivalence, and the primitives supply no global orbit coverage,
  invariant-ring generation, canonical quotient point, or exactly-once count.

  A proposal-only exact CANDIDATE-PAIR orbit decision has now landed
  (`docs/design/equivalence-v2-candidate-pair-decision.md`;
  `prototype/jl/src/MatrixEquivalence.jl`), the D3.4 audit's admissible
  pairwise route: for two profile-proved matrix parents and every
  exhaustively enumerated unit-fixing based-ring isomorphism, the full-gauge
  polynomial system with every determinant inverted (adjoined two-sided
  inverses; unit-involving blocks generated with the contract-fixed implicit
  identities, so no strict-unit-to-full-`G` bridge is assumed) evaluates the
  pair. `EQUIVALENT` is terminal only through an extracted exact witness
  replayed by the landed independent checker; `DISTINCT` only through one
  exact unit-ideal cofactor identity per isomorphism, replayed without the
  Gröbner engine against generators rebuilt by the same audited proposition
  compiler; a witness-search miss stays
  `INDETERMINATE`. Validation: the Rep(A4) self-pair under its nontrivial
  automorphism plus a non-diagonal `GL(2)` gauge replays `EQUIVALENT` at
  the fusion and braided profiles; Rep(A4) versus the nontrivial-cocycle
  parent replays `DISTINCT`, agreeing with the pinned
  Etingof--Gelaki--Ostrik two-class certificate; pointed `Z2`/`Z3`/`V4`
  controls agree with released scalar `equivalence@v1` classifications.
  This supplies sound proof-carrying terminal branches, not a total pairwise
  decision: the positive proposer is incomplete and the negative proposition
  compiler is not independently implemented. It is not a released rule and
  supplies no global quotient, census, exactly-once count, or catalogue re-key;
  the released candidate-equivalence adapter still fails closed on matrix
  pairs until the rule-evolution gate.

### D3.2 Checker first (verify before solve — the cheap half, and test data exists)

Extend the E2 ladder to matrix-valued data: pentagon/hexagon evaluation with
multiplicity sums and explicit rigidity predicates. Unitarity is a separate
existential compatible-metric problem: singular values and `R R†` in an
arbitrary `GL` presentation depend on the chosen bases and cannot certify
unitarizability. A unitary claim requires supplied or constructed positive
Hermitian forms and an exact check that F and R are unitary with respect to
those forms. Modular S/T remain label-indexed scalar data after the necessary
pivotal/spherical/ribbon structure has been supplied or constructed.
Status (2026-07-27): the matrix PENTAGON checker is validated on both landed F-level
vectors (embedding regression + Rep(A4) control). The proposal-only compatible-unitary
metric checker also passes Rep(A4)'s exact `N^{3,3}_3=2` witness and rejects
Hermiticity, positivity, completeness, and associator-isometry mutations; failure of
one supplied metric never proves non-unitarizability. Independent Kac–Peterson/Verlinde
recomputations determine the N-level data of both multiplicity rows in the current
committed external-union snapshot: (G2)_3 has rank 6 and `m_max = 2`; the neutral factor
of (A2)_4 has rank 5, `m_max = 2`, and its sole coefficient greater than one is
\(N^{(1,1),(1,1)}_{(1,1)}=2\). The exact matrix hexagon checker and one
independently constructed matrix F/R control now exist; general matrix F/R
solving remains open.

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
external-source sweep; the local fixture does not replace native-profile source-record
validation or any stronger exact category mapping required by the selected claim;
(3) **a self-built small matrix example — DONE (2026-07-24)**: Rep(A4), rank 4 with the
genuine N^{33}_3 = 2 channel (`prototype/mult_control.py`, its committed writer;
`prototype/fixtures/mult_control_a4.spec.json`): 123 exact F entries and 15 exact
R entries constructed from explicit representation matrices, intertwiners, and
the symmetric flip; matrix pentagon and both matrix hexagons are PROVED. The
control passes as legacy v2 and exact-root v3, and after a non-diagonal `GL(2)`
joint F/R gauge change. The control surfaced two CONTRACT clauses now normative for every spec@v2
producer: (i) every in-box entry is EXPLICIT, exact zeros included — absence means
"not computed", never "zero"; (ii) the unit-slot intertwiner gauge is FIXED at the
canonical scale-1 identity (the checker's unit-identity convention; normalizing unit
intertwiners is an illegal gauge and breaks every pentagon threading a unit internal).

A second fusion-only parent for the same based ring is now constructed from
the nontrivial strictly `Z3`-invariant class in `H^3(V4,U(1))`. Its normalized
cocycle is mechanically checked without a bounded cochain search, its 123
exact F entries pass the matrix pentagon, and the unique dimension-three
object has reconstructed pivotal indicator `-1` rather than `+1`. The
Etingof--Gelaki--Ostrik `n=3` classification shows why both parents, not only
`Rep(A4)`, are mandatory in the D3.4 control quotient. This theorem-backed
ring-specific route does not replace a general product-`GL` quotient
algorithm.

### D3.3 Solver (matrix-valued pentagon)

`MatrixFusionScheme.jl` now constructs the complete strict-unit system for any
proved based ring whose finite path spaces are addressable by the host, with
no configured rank, multiplicity, equation, degree, term, time or memory
truncation. An unaddressable multiplicity makes this implementation path
unavailable through a typed capability residual; it is never clipped and is
never a mathematical rejection. Every non-unit matrix F
entry is a coordinate; every pentagon contraction is generated. Full
associator invertibility is encoded
by adjoining a complete inverse matrix and both inverse identities for each
block, while one inverse coordinate per duality bubble encodes rigidity.
These auxiliary coordinates are uniquely determined and give an exact affine
presentation of the determinant- and bubble-localized scheme. They are not a
gauge slice or a time-for-space approximation.

The exact `Rep(A4)` control instantiates 123 F coordinates, 123 inverse
coordinates and three bubble inverses. After exact removal of tautologies and
duplicate equations, its system contains 1,250 nontrivial pentagon generators,
208 inverse generators and three rigidity generators. Every generator
vanishes at the independently constructed, matrix-verifier-admitted parent;
pentagon mutation, singular-block and bubble-localization controls fail. The
multiplicity-free specialization is also compared directly with the scalar
symbolic builder. These counts identify this fixture only and are not input
bounds.

A general matrix solver has **not** landed. Scalar W1 experience shows that a
blind general-purpose Gröbner call is unlikely to be a satisfactory production
algorithm, but it does not authorize a matrix-specific cutoff or make any
particular presolve knife mandatory. A future proposer may use exact
elimination, component splitting, invariant coordinates, charts or another
route only when its transformation is lossless or independently replayable,
its miss is nonterminal, and a complete fallback preserves the original
scheme. D3.4 must first provide a quotient certificate capable of consuming
the complete solution locus.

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

**Semantic ruling (2026-07-27):** the terminal object is the geometric quotient
`Spec(O(X(R,B))^G)`, following Hagge--Titsworth's arbitrary-multiplicity
fusion-scheme theorem and its closed-orbit premise from
Davidovich--Hagge--Wang. Ocneanu rigidity supplies finiteness, not the missing
computational certificate. The theorem does not select one production
algorithm: complete invariant algebra, certified localized orbit-component
decomposition, and an exhaustive slice atlas with complete polynomial orbit
decision may enter the Rep(A4) mini-trial as mechanically equivalent quotient
presentations. A finite trace-word set is terminal only if a checked theorem
proves that it generates or separates on the complete localized solution
scheme. The theorem audit, proof obligations, and exact Rep(A4) acceptance bar
are recorded in
`docs/reports/multiplicity-d3.4-quotient-route-audit-2026-07-27.md`.

The two exact Rep(A4)-ring parents described above and the positive
parent-witness replay in D3.1 are the lower-bound foundation for this
mini-trial. The Etingof--Gelaki--Ostrik classification supplies a
ring-specific two-class upper bound once its hypotheses are mechanically
bound. That binding now exists as a deterministic proposal certificate: it
embeds both selector-free exact-root `spec@v3` parents, reconstructs the ring
hypotheses and complete based-ring automorphism group, replays the canonical
indicators, and records exactly-once support. A separate exact replayer rejects
targeted theorem, class, lift, cohomology, automorphism, invariant, accounting
and authority mutations. The artifact remains
`PROPOSAL_ONLY_RULE_GATE_REQUIRED`; it is not a released
`equivalence@v2` rule and has no authority for a different ring.

The complete localized strict-unit fusion scheme described in D3.3 supplies
the common source ideal on which every general quotient presentation must
operate. The ring-specific theorem certificate does not choose or close that
general quotient algorithm.

The common source now also has a proposal-only persistent artifact. It
canonicalizes the based ring before construction, embeds the full coordinate
list and all sparse equations, and records the complete product-`GL` factor
and associator-path census. Rep(A4) binds 249 coordinates, 1,461 equations,
19 full-group factors, 12 strict-unit variable factors, seven unit-adjacent
identity factors, and 48 associator blocks. Fresh Julia regeneration and an
independent pure-Python reconstruction agree byte-for-byte; mutations and
authority overclaims fail closed. The artifact deliberately verifies no
geometric-quotient theorem hypothesis, supplies no negative orbit decision,
and records the still-open strict-unit-to-full-`G` theorem bridge. It is the
common exact input to the quotient pilots, not an `equivalence@v2` result.

### D3.5 Window re-close (milestone B)

Release = rules@vNEXT (profiles + equivalence@v2 + the new certificates) through the
rule-evolution human gate; then the enlarged union intersected with the declared window
re-closes at the 100% bar: blind reproduction or refutation, zero leaks. In the current
pre-preflight union snapshot the two explicitly multiplicity-deferred rows
were `GH:5fieldsx` and (G2)_3, and both fit the historical hypothesis
`m_external = 2`. That observation did not census every compatible exact-N
fibre and is not current window evidence. A regenerated, lossless pinned-
source census may expose more rows or a larger multiplicity; every such row is
accounted for before the first release cap is frozen.

### D3.6 The missing first quantifier

Choose and version a finite release window `(rank <= r_max,
max_{a,b,c} N^{ab}_c <= m_max)`. Extend the L0 generator from binary orbit cells to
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

The historical pre-preflight evidence suggested `m_external = 2`, but that
number has no accepted current or theoretical status. The lossless census must
determine the value from the complete declared slice. If any source row lacks
an exact N reconstruction, the census remains incomplete rather than assigning
a smaller cap.

The 2026-08-16 first exact preflight exercises that rule and remains
`UNRESOLVED`: among 3,848 records, 1,856 are exact-N singletons, 1,854 are
outside rank at most 6, 116 in-window compatible exact-N fibres remain open,
and 22 rank memberships remain open. Therefore `m_external` is null. The
singleton histogram (1,855 at multiplicity one and one at multiplicity two)
is an observed subset, not the accepted window.
Kac records are a third external-database membership set, although not a third
online set. Shared Kac generation provenance lowers corroboration independence
without removing any source row from the census.

After the external rank-at-most-6 slice re-closes, the project must increase `m_max`
beyond `m_external` in separately versioned discovery windows. No finite maximum
fusion multiplicity is a
permanent theory boundary. The long-term program has no fixed multiplicity ceiling;
resource limits may produce `TIMEOUT` or `UNRESOLVED`, never a scientific exclusion of
larger multiplicities.

## 3. What does NOT change

Verdict discipline (TIMEOUT/UNRESOLVED stay operational); the classifier frame (ADR
0011 — non-unitary mult objects are classified, never rejected); the two human gates
(D3 rule releases pass gate 1; nothing else new); the honest-lane machinery; the
KB/event-sourcing model (spec@v2 entries are ordinary entries under the re-key).

## 4. Order of work and current position

D3.1 typed input contract -> D3.2 checker (+ its three validation vectors) ->
candidate-specific D3.4 equivalence evidence -> the claim-selected solver or
completion route. A declared finite multiplicity census additionally requires
the general quotient/completeness route, D3.6 bounded multiplicity-ring
enumeration, and D3.5 release/re-close. This distinction preserves the stronger
programme without forcing global quotient exhaustion into every supplied-
object verification. Only the `spec@v2` part of D3.1 has landed as a released
contract; the proposal-only exact positive parent-witness
replayer, common full-equation/factor artifact, ring-specific Rep(A4)
exactly-once theorem certificate, and now the proposal-only candidate-pair
orbit decision have landed, but the released general equivalence rule, the
global quotient, and every census obligation remain open. D3.2 checker controls now include
matrix pentagon, both matrix hexagons, and supplied compatible-unitary metrics
on the genuine-multiplicity braided Rep(A4) vector. Both current external
multiplicity rows also have exact N-level determinations. General matrix F/R
solving and complete metric-existence artifacts remain; D3.3/D3.4 computations
are bounded mini-trials by construction.
This document closes the "design doc pending" cell at ROADMAP I.g. The window policy is
accepted; the pinned census that determines `m_external`, the quotient route, and the
implementation remain open. The next Stage-I decision point is after the
complete pinned rank-at-most-6 census determines `m_external` and the first
product window is frozen; that finite proposition selects which open matrix
capabilities are actual genesis blockers.
