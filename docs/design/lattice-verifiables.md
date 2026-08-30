# Lattice-verifiable TQFT data × numerical methods (Stage-I Track-R data note, 2026-07-22)

**Status:** deferred historical Track-R design note; it is not a current
execution owner or numerical-evidence authority. The active order is owned by
the [roadmap](../ROADMAP.md).

This note records the realization track's data inventory and verification
semantics. The theory-side philosophy transfers wholesale: QUANTIZED targets +
untrusted extraction + a self-produced exact answer key.  The verification ARCHITECTURE
(RV ladder, S/T extraction protocol, finite-size systematics, bias defenses, search
engine) is owned by [realization-protocol.md](realization-protocol.md); this note owns
the datum-by-datum inventory and the bar.

## The matrix

| datum | extraction | rigor shape |
|---|---|---|
| rank = torus GSD | ED; DMRG cylinder degeneracy; PEPS transfer fixed points | integer, gap-protected — cheapest checkpoint |
| S, T | minimally-entangled-states overlaps (DMRG both cylinder directions); momentum polarization (twists + c- from translation-eigenvalue scaling); small-size ED modular overlaps | a certified error interval plus an explicit denominator/separation hypothesis may isolate an exact candidate; noisy numerics alone are never exact evidence |
| D (TEE = log D) | Kitaev-Preskill / Levin-Wen subtraction; cylinder-intercept extrapolation; sign-free Monte Carlo swap | scalar, noisy, cheap; checks D^2 = sum d^2 |
| individual d_a | per-MES topological entropy log(D/d_a) | algebraic targets -> recognition station |
| twists, c- | momentum polarization; entanglement-spectrum Li-Haldane counting (identifies the chiral CFT, stronger than c) | rational / mod-8 -> rounding gates |
| fusion N | punctured/higher-genus GSD = fusion-space dims; numeric S -> Verlinde + INTEGRALITY GATE (st_intake's sibling) | integers -> strong [superseded — see REVISION: N is Verlinde-derived from S, not independent] |
| full UMTC data incl. F/R level | TUBE-ALGEBRA (Q-algebra) diagonalization of the lattice operator algebra -> Z(C) outright | quasi-exact on fixed-point models |
| boundary/wall data (condensable algebras) | boundary entanglement spectra; gappability | realization echo of R5 characterization |

## Design principles (theory-side philosophy, transferred)

1. QUANTIZED TARGETS FIRST: GSD, N, twist denominators, c mod 8 — a rounding
   gate may nominate an exact value only when a declared error model and
   separation/denominator bound prove uniqueness. The exact theory checker
   must then verify that candidate; finite noisy data never becomes a theorem
   merely by rounding. Protocols should route through quantized quantities and
   minimize contact with continuous ones.
2. THE LEVIN-WEN ACE: LW ground states are EXACT PEPS (fixed-point tensors known) — for
   models built from OUR certified F-data, extraction can be quasi-exact contraction, far
   above generic variational rigor.  The realization closed loop: LW(C) -> extract -> compare
   to OUR exactly computed Drinfeld center Z(C).
3. TRUST STRUCTURE UNCHANGED: ITensor/TeNPy = two independent UNTRUSTED proposers; the exact
   Z(C) = the self-produced answer key; disagreement = a finding; error bars live in scoped
   claims (size/bond-dimension windows) — the lane-relative "verified(scoped)" bar.

## Forward hooks

- Z(C) as a THEORY-SIDE capability is a prerequisite — and centers routinely carry
  MULTIPLICITY even for mult-free C: one more motivation line into the D3 gate
  (= the multiplicity capability, docs/design/multiplicity.md — ROADMAP I.g/#49).
- Chirality: LW is doubled (c- = 0 identically); chiral realizations (coupled wires, model
  Hamiltonians) are step 3, where numerics are dirtiest and the quantized-target principle
  matters most.  [Note: the Walker-Wang-boundary tier (admitted 2026-07-24,
  docs/design/realization-protocol.md) is now the named chiral positive-control route;
  this staging predates it.]

## Measuring fusion and F/R specifically

**Fusion N (integer targets, four routes):** punctured-GSD counting (fusion-space dims as
near-degeneracies with explicit anyon insertions); the Verlinde route (MES -> S -> integrality
gate, st_intake's realization sibling); string-operator algebra in solvable models (channel
count = rank of an overlap matrix, quasi-exact at fixed points); tube-algebra idempotent
multiplication tables.

**F/R -- the gauge-variance premise first.** Only two legal meanings:
(a) GAUGE-INVARIANT COMBINATIONS -- and the complete measurable list is exactly our
kernel-monomial invariants (the spine machinery's left-kernel monomials): FS indicators via
partial rotations, monodromies via double-braiding phases, twists via momentum polarization;
in general EVERY kernel invariant = a closed-diagram evaluation = the expectation of a
specific closed operator network on the lattice.  Systematic program: one lattice protocol
per invariant.
(b) FULL TABLES require a physically self-fixed basis: the TUBE ALGEBRA (annulus operators;
exact-PEPS contraction of its structure constants at fixed points; central idempotents =
Z(C) anyons; half-braidings = R; associativity of the idempotent decomposition rebuilds F --
the algebra ITSELF is the gauge), or the MPO-algebra route (PEPS + MPO symmetries; the MPO
fusion tensors' associators ARE the F-data in the MPO gauge; the operable form for perturbed
models).

**Closed-loop comparison semantics:** extraction vs our exact Z(C) happens at the
GAUGE-INVARIANT level (spine keys) -- never raw tables.  The theory side's kernel-invariant
machinery is, unchanged, the realization side's comparator: both stages share one identity
spine.


## Revision: practical parsimony cut

The elaborate F/R section above conflates in-principle constructions with practice.  Honest
state: the standard numerical toolkit (MES, momentum polarization, entanglement spectra, TEE)
yields EXACTLY {S, T (= twists), c-, quantum dims/D, GSD} -- N is Verlinde-derived from S, not
independent; tube/MPO F/R extraction is circular for validation on fixed-point models (the
data was the INPUT) and heroic elsewhere; experiment has never measured an F.

Scope of the supersession, stated explicitly: the four-routes fusion-N paragraph
("Measuring fusion and F/R specifically") is superseded by the N-is-Verlinde-derived-from-S
position; the F/R tables discussion (a)/(b) is superseded as a practical goal (it stands
as the in-principle appendix); the closed-loop comparison-semantics paragraph (the
gauge-invariant spine-key comparator) is OUTSIDE the supersession and remains operative.

THEREFORE the Track-R bar is MODULAR-DATA-LEVEL: LW(C) -> extract (S, T, c) of Z(C) ->
compare to our exact Z(C).  [Note: the bar as stated covers the LW tier; the 2026-07-24
tier map (realization-protocol.md) adds Majorana / WW-boundary / generic tiers with
their own comparators.]  F/R-level lattice extraction is explicitly NOT a goal (the section
above stands as an in-principle appendix).  The Mignard-Schauenburg non-identifiability of
modular data is handled as a PRODUCT FEATURE: the catalogue mechanically enumerates its
fingerprint-colliding entry pairs (machinery already in the identity spine), so the
realization lane knows precisely where modular-level validation cannot distinguish -- the MS
ambiguity becomes a concrete table instead of a vague caveat.
