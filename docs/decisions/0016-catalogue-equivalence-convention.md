# 0016. The catalogue equivalence convention (entry granularity)

Status: accepted (S0 of the science-goal audit, 2026-07-20)

## Context

The deliverable is a claim: *"a certified-complete classification catalogue: every well-defined
object appears EXACTLY ONCE, under a declared equivalence, at its highest reachable grade."*
"Exactly once" is meaningless until the equivalence relation is pinned. The candidate relations,
finest to coarsest: labeled tables < gauge equivalence < gauge + ring automorphism < monoidal /
braided equivalence < (Witt, categorical Morita, ...). The catalogue must declare which one
defines an ENTRY, version it, and say what the others become.

## Decision

**D1. Entry granularity (equivalence@v1): orbits under `Aut(N) ⋉ Gauge`.**
*[D1/D5 refine ADR 0015 D3's spine-id granularity phrasing ("per R3 gauge
class") to the orbit level — cross-reference added 2026-07-24.]*
A THEORY-side parent entry is an equivalence class of certified pairs `(N, F)` under relabeling
by ring automorphisms composed with gauge transformations; a braided child entry is a class of
`(N, F, R)` under the same group acting on both tables.

**D2. Why this is not a proxy but the mathematical relation itself (v1 scope).**
PROPOSITION (multiplicity-free, skeletal): two multiplicity-free skeletal categorifications are
monoidally equivalent iff their `(N, F)` lie in the same `Aut(N) ⋉ Gauge` orbit; braided
equivalence likewise for `(N, F, R)`. Sketch: a monoidal equivalence between skeletal semisimple
categories is a bijection on simples preserving fusion — a ring automorphism — and its tensorator
is precisely a gauge transformation on F; conversely both operations assemble into equivalences.
Standard coherence folklore; flagged for the Lean lane as a formalization target. CONSEQUENCE:
within v1 scope, catalogue identity is DECIDABLE AND EXACT — the kernel-invariant gauge classes
(complete for the continuous gauge group) refined by the exactly-computed `Aut(N)` action decide
membership; no heuristic sits inside identity.

**D3. Fingerprints are NEVER identity.** Twist/S-multiset fingerprints remain a MATCHING tool for
the validation annex (Mignard–Schauenburg: equal modular data does not imply equivalence). They
cannot merge entries. Cross-ring collisions cannot occur at entry level (a categorification
determines its based ring; different N ⇒ different object), so the MS hazard is confined to the
annex where it is already caveated.

**D4. What the coarser/adjacent relations become: EDGES, not identity.** Reversal/mirror
(`C^rev`), Galois conjugation, opposite category, Deligne factors, (later) Witt classes and
Morita/center relations are recorded as computed involutions/edges between entries in
`characterization` — first-class catalogue content, never entry-merging.

**D5. Canonical representative + key (feeds the spine).** Each entry's representative is chosen
DETERMINISTICALLY (parallel rule 7): the orbit member whose serialized invariant vector (sorted
kernel-invariant values, then lexicographic tie-break over the canonicalized table) is minimal.
The entry key = spine id = content hash of (canonical N, the orbit's invariant vector[, R-orbit
invariants for children]). Chunking/scheduling cannot affect keys.

**D6. Versioning + upgrade path.** This is `equivalence@v1`. The multiplicity upgrade adds
Hom-basis freedom (the gauge group grows to include per-triple basis changes); non-skeletal or
non-semisimple extensions likewise re-key. Any change is a RULE-EVOLUTION event: new version
stamp, entries re-keyed mechanically, genesis-grade re-validation — never a silent re-meaning of
"exactly once".

**D7. Debug-KB consequence.** Current SOLVED entries are slice candidates (pre-dedup, honestly
labeled). Genesis maps them into orbit entries carrying: representative, member list (slice
indices), |orbit|, the invariant vector, and the certificates of every member. Counting
reconciliations (corpus slice = Σ|orbit| × residual gauge) stay as annex validation.

**D8. Joint `(F,R)` gauge convention and the 2026-07-25 identity correction.** In the
multiplicity-free vertex-basis convention used by the checkers,

\[
\widetilde F^{abc}_{d;ef}
=F^{abc}_{d;ef}
\frac{u^{ab}_e u^{ec}_d}{u^{bc}_f u^{af}_d},
\qquad
\widetilde R^{ab}_c
=R^{ab}_c\frac{u^{ab}_c}{u^{ba}_c}.
\]

The first joint-spine implementation encoded the R row with the inverse character while retaining
the displayed F convention. That is not a harmless inversion of all gauge coordinates: it changes
the relative F/R action, joint invariant vectors, orbit membership, and content-derived R-spine
IDs. The shared implementation is now bound to
`equivalence@v1-joint-fr-gauge@2`, with an asymmetric non-unit-gauge `Z3` regression.
F-only spines are unaffected. Every R-spine minted by the earlier implementation is quarantined
from the derived index and must be reminted; its old ID and relation edges are historical
engineering artifacts, not current braided-category identity evidence.

## Consequences

The catalogue's "exactly once" acquires a constructive decision procedure inside the declared
scope; equivalence claims beyond the scope (multiplicity, non-skeletal) are versioned out rather
than silently assumed. The first spine/kb_index build has landed; F-spines
remain usable, while the historical R-spines are quarantined under D8 and must
be reminted with complete membership. Characterization and construction
lineage still require their typed subject split before genesis.
