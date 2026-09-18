# Model-driven category method development toward potentially new braided categories — 2026-09-18

This report records four accounted `method-development` sessions launched on
2026-09-18 with the goal "a potentially new TQFT and the method/program that
finds it". Every session used the shared DSH launcher on the `relay-openai`
route with `gpt-6-astra` at reasoning effort `max` (an explicit `--effort max`
that the relay accepted; the launch record retains the effective request
configuration), 16 proposal slots, a 3600 s identity budget and eight method
versions. Sessions 01 and 02 ran on the frozen main commit `ea5ced44`; sessions
03 and 04 ran on the frozen local commit `844b78e7`, which adds the bounded
`AUTOTQFT_METHOD_MAX_OUTPUT_BYTES` ceiling (16 MiB declared for those runs).
Briefs, launch records, run roots and post-hoc analysis files stay under the
machine-local work root; nothing here is a release, a novelty claim or product
state. Firewall class `source_blind`: no external record was supplied to any
session; the catalogue comparison below is a separate post-hoc reading.

## What the generated methods construct

Every method was written by the model inside the session, executed only in the
confined worker backend, and every emitted presentation crossed the unchanged
completion, qualified exact verifier, SP2 identity and evidence owners.

| Session | Method (version) | Construction stated by the proposer | Domain run | Verified terminal roots |
| --- | --- | --- | --- | --- |
| 01 | `tl-rational-recoupling` v1, qualified | quantum Racah 6j sums in a square-root-free trivalent gauge over the real Chebyshev field, A1 ribbon braiding | levels 2, 6, 8 | ranks 3, 7, 9 (SU(2)_2, SU(2)_6, SU(2)_8) |
| 01 | `diagonal-boson-condensation` v1 -> v2, v2 qualified | local modules of the boson 1+(k,2) in SU(2)_k x C(Z4,q_s): a fusion-changing Z2 zesting (odd-by-odd fusion twisted by the simple current k) | (2,1), (6,1), (6,3), (6,5), (6,7); (10,1) exceeded 1 MiB | rank 3 once, rank 7 four times with four distinct identities |
| 02 | `symmetric-group-parity-cocycle` v1, qualified | D(S3) from monomial Yetter-Drinfeld representations and exact intertwiner overlaps, then the abelian 3-cocycle twist (alpha = (-1)^(pqr), beta = i^(pq)) of the flux-parity grading | parity_twist 0, 1 | rank 8 twice, distinct identities |
| 02 | `dihedral-parity-cocycle` v1, concluded unresolved | the same for D(D5) with the parity twist | rotation order 5 exceeded 1 MiB | none |
| 02 | `cyclic-lift-braided-zesting` v1, concluded unresolved | a cyclic-lift zesting | lift order 4 exceeded 1 MiB | none |

Session 01 took 2635.9 s (9 of 16 slots, 8 of 8 validations terminal, validation
CPU 498.3 s, rank-9 identity 206.5 s); session 02 took 1422.2 s (4 slots, 2 of 2
terminal, validation CPU 126.1 s). No verifier counterexample occurred in
either session. The rank-11 and rank-16 experiments ended as the typed class
`unsupported_output` on presentation size alone (construction under one second,
peak sampled RSS under 140 MB), which motivated the bounded ceiling override.

## Post-hoc reading (machine-local diagnostics, no authority)

Two floating-point tools under the work root read the retained `SPEC.json`
files: transparency of every object from the gauge-invariant monodromy
R(a,b,c)R(b,a,c) and invertibility of the monodromy-weighted S-matrix, and
fusion-ring isomorphism against the cached AnyonWiki list of multiplicity-free
rings up to rank 9 with its categorifiability flags.

- All ten retained braidings of sessions 01 and 02 are non-degenerate under
  the floating-point monodromy test (only the unit is transparent).
- Rank <= 9 rings match catalogued entries with a modular categorification
  flag: SU(2)_6 (FR^{7,0}_7), Zest(SU(2)_6) (FR^{7,2}_11; AnyonWiki names this
  ring exactly), SU(2)_8 (FR^{9,0}_27) and Rep(D(D3)) (FR^{8,0}_14). AnyonWiki
  lists every multiplicity-free fusion category up to rank 7, so no rank <= 7
  output can be new; the rank-8 outputs are the untwisted and a twisted double
  of S3, both classical. None of these is a novelty result.
- Associatively zesting D(S3) by its sign boson B (lambda(1,1) = B, so that T0
  and T1 become dual to each other) gives a fusion ring isomorphic to AnyonWiki
  ring FR^{8,2}_15, whose FC/PFC/UFC/BFC flags are blank and whose MFC flag is
  listed F. This motivated session 04. A verified braided categorification
  would be a potentially new braided fusion category in the precise sense that
  the catalogue records none; a non-degenerate one would conflict with the
  listed MFC flag and must go through the external-claim process before any
  statement is made.

## Sessions 03 and 04 (frozen `844b78e7`, 16 MiB ceiling)

Session 03's `diagonal-fermion-zesting` v1 (the same local-module zesting of
SU(2)_k x C(Z4,q_s) by the boson 1+(k,2), now with k = 6, 10, 14 and one odd
phase each) reached terminal identities at rank 7 and rank 11. The rank-7
identity equals session 01's Zest(SU(2)_6) root exactly, a cross-session
reproduction by an independently written derivation. The rank-11 output
(Zest(SU(2)_10): 16,906 F and 265 R coordinates, 1.48 MB) verified 182,468
predicates in 412.0 s and computed its exact SP2 identity in 921.9 s (1649.4 s
in total, worker peak sampled RSS about 10.9 GB, retained root 2.79 GB). Its
braiding is non-degenerate under the post-hoc monodromy test; its fusion ring
has two invertibles, non-self-dual odd labels, global dimension about 89.57
and no product decomposition, and lies beyond the cached AnyonWiki ring list
(rank <= 9). It is an instance of the braided zesting family for SU(2)_k with
k = 2 mod 4, so it is new to this repository and untabulated in the accessible
catalogue, not a new construction in the literature. The rank-15 candidate
(Zest(SU(2)_14), 10.05 MB) entered verification with 94,533,328 pentagon
predicates at roughly 4.7 million per 900 s.

Session 04's `dihedral-yd-zesting` derives D(D_n) (n = 3, 5) from monomial
Yetter-Drinfeld representations with an optional sign-boson associative
zesting (lambda(1,1) = B), a normalized sign 3-cochain, a scalar braided
zesting phase i^t and the optional parity cocycle. The lambda = B inputs
(t = 1, with and without the parity twist) both ended as `verifier_rejection`:
the feedback diagnostic re-run reports every pentagon equation satisfied and
the inverse hexagon failing at (T0,T0,T0,T0,E,C0) (residue -2*sqrt(3)*i/3 in
the twisted case). The proposer's own algebra shows the two hexagons demand
t11^2 = -w and t11^2 = w simultaneously for lambda = B, so this scalar
ansatz admits no braiding; the associative zesting of D(S3) by B is a
verified fusion-category structure on ring FR^{8,2}_15 in the diagnostic only,
and no braided evidence is retained. The lambda = 0 inputs reproduce session
02's untwisted and parity-twisted D(S3) identities exactly; version 3 was
qualified on those, and two rank-16 D(D5) candidates entered validation. The
untwisted rank-16 D(D5) verified completely, but its exact identity exhausted
the declared 3600 s budget and ended as the typed nonresult `unresolved` at
stage identity (4286.1 s in total); the whole verification is retained under
its `complete_verification_root`. Its parity-twisted twin was in validation
at the time of writing, as was session 03's rank-15 candidate (12.7 M of
94.5 M predicates after 3607 s). Both runs continue in their tmux sessions;
their manifests are written last and are the only completion evidence.

## Nonclaims

Retained identities are distinct within the scanned runs only. The generated
methods are research material inside their run roots; a qualified version is
an operational availability record for its declared domain. The post-hoc tools
decide nothing: non-degeneracy is a floating-point diagnostic, and a catalogue
match or miss is a reading of a cached external page, not an exact
equivalence, a novelty statement or an external-error claim.
