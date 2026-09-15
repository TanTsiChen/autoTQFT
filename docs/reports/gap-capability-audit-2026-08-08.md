# GAP capability audit for the theory pipeline

> **2026-09-12 implementation update:** the fixed three-group trial producer
> and its protocol/launcher are retired. Current main retains independent
> character/full-N replay of saved records and the complete N/F/R consumers;
> [current commands](../INSTALL_AND_OPERATE.md) require an existing trial input.
> General GAP backend adoption is still separate. Historical trial commands
> and the dated observations below are not current execution instructions.

> **2026-08-27 successor:** [ADR 0051](../decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)
> adopts GAP at one fixed finite-group proposal-control scope. The existing
> S3, order-22 D11, and A4 character/full-`N` trial now feeds a canonical
> full-`N` label bridge and existing exact constructors; a clean safe-copy run
> materialized complete exact `N/F/R` for all three and passed the ordinary
> general verifier through two scalar and one matrix route with exit zero.
> Every authority remains false. GAP still does not replace the verifier,
> generic `F/R` solving, continuous-gauge equivalence, novelty, or release.
> This dated report otherwise preserves its original capability audit; see the
> [2026-08-27 repository audit](repository-science-code-and-documentation-audit-2026-08-27.md)
> for current status and order.

Date: 2026-08-08

Status: official-document capability audit, the version-pinned `Rep(G)`
character/fusion baseline, and the faithful-coloured-graph `Aut(N)`
differential, and the fixed `V4` F/R orbit/stabilizer differential are complete
at proposal-trial scope.  The remaining HAP, content-bound interoperation,
authenticated-environment, scaling, and continuous-gauge boundary trials are
open.  This report authorizes no production backend, algorithm replacement,
category verdict, or product dependency.

## Decision summary

GAP is a strong candidate proposal/certificate backend for the finite,
discrete part of the symmetry lane and for selected discrete preprocessing in
category equivalence.  It can materially help with finite groups, character
tables, representations, finite group actions, orbit/stabilizer calculations,
explicit finite-group cohomology, and candidate generation for `Aut(N)`.

GAP does not replace autoTQFT's complete `N/F/R` verifier and does not solve the
continuous

\[
\prod_{a,b,c} GL(N_c^{ab})
\]

gauge-existence problem.  It also does not establish the correct polynomial
ideal, determinant-localized branch completeness, independently replayable
nonmembership certificates, a category-level global quotient, uniqueness, or
database admission merely by calling its Singular interface.

The recommended order is therefore:

1. run small version-pinned representative trials, beginning with the now
   completed `Rep(G)` and `Aut(N)` differentials;
2. consider GAP first in the finite-group symmetry proposal lane only after the
   claim-specific trials required by the selected proposition pass;
3. treat the successful Ferret differential as evidence for possible discrete
   `Aut(N)` preprocessing, not as runtime or release authority;
4. retain the existing exact autoTQFT witnesses and independent replayers as
   the only scientific authority; and
5. select the production high-rank/genuine-multiplicity equivalence algorithm
   only after these trials, without expecting GAP to decide the continuous
   gauge step.

## Executed `Rep(G)` character/fusion baseline

The proposal-only candidate
`prototype/gap_rep_character_fusion_trial_candidate.py` runs an explicit,
path-free GAP line protocol for

- `S3 = <(1 2 3),(1 2)>`;
- the order-22 dihedral group
  `D11 = <(1 ... 11),(2 11)(3 10)(4 9)(5 8)(6 7)>`; and
- `A4 = <(1 2 3),(1 2)(3 4)>`.

GAP reports its checks of the displayed relations, order, and exponent, then
exports every conjugacy-class size and representative order, every
irreducible-character value as reduced rational coefficients in one common
cyclotomic basis, and every tensor multiplicity including zero coefficients.
The strict protocol rejects nonzero process exit, partial output, missing
termination, reordered groups, duplicate fields, and trailing data.  GAP is
launched with `-r`, so user initialization cannot modify this fixed trial.

Python does not call GAP for replay.  It reconstructs each cyclotomic
polynomial and performs exact `Q[x]/Phi_m` arithmetic with rational
coefficients.  It checks the degree-squared census, every row and column
orthogonality identity, all tensor-product inner products, nonnegative
integrality, and the complete character reconstruction on each exported
weighted table.  It then exhausts every unit-preserving bijection to the fixed
repository control and compares all `rank^3` coefficients.  The complete
full-N isomorphism sets are:

| control | bijections exhausted | full-N isomorphisms | coefficients per witness |
|---|---:|---:|---:|
| `Rep(S3)` | 2 | 1 | 27 |
| `Rep(D11)`, order 22 | 720 | 5 | 343 |
| `Rep(A4)` | 6 | 2 | 64 |

All three tensors also pass the ordinary based-ring validator and the separate
dense based-ring replayer.  Two complete executions produced identical
canonical bytes.  The focused adversarial test rejects proof-bearing
class-size, character-value, fusion-tensor, replay, program, authority,
version, partial-process, and executable-source-binding mutations.  A coupled
caller/export version mutation cannot bypass the fixed GAP 4.16.0 gate.

Observed candidate metadata:

- observed GAP core `4.16.0`;
- loaded packages `GAPDoc 1.6.10`, `PrimGrp 4.0.2`, `SmallGrp 1.5.4`, and
  `TransGrp 3.6.5`;
- GAP program SHA-256
  `57d76cfb9680e5120ad91ab6d6b2103d3625ae087f2ae2e98bb88259649f68d9`;
- canonical trial-document SHA-256
  `6fe8cd823898da634dae218d20a76f051c3df238d47ed1fdf7a09ccc359d852e`;
  and
- one measured build at approximately 3.2 seconds and the full two-build
  deterministic/fail-closed focused test at approximately 5.6 seconds, with
  145 MB maximum RSS and zero swap.

The time and memory values are observations, not admission thresholds.  The
official GAP 4.16.0 source archive was separately verified against published
SHA-256
`aaa296b32a5d7bf25fd80f241d23ec1f58b74e991ae730fafe40e54eb3af6e7e`.
The portable trial records that digest only as release metadata and explicitly
sets executable-source-binding authority to false: it observes
`GAPInfo.Version` but does not mechanically prove that the running executable
was built from that archive.  An authenticated production environment remains
open.

The scoped result is
`PROVED_FIXED_CONTROL_CHARACTER_N_DIFFERENTIAL`.  It independently replays
the exported character/fusion arithmetic and proves the complete finite set
of unit-preserving based-ring full-N isomorphisms to each fixed control.  It
does not independently enumerate the finite groups, reconstruct GAP's
character-table algorithm, authenticate reported relations or class orders,
prove declared conductors minimal, or authenticate generator probes, package
observations, or executable source.  Those fields are explicitly excluded
backend observations with authority false.  A probe-derived named label is
checked only as one member of the independently exhausted N-isomorphism set.
Based-ring N-isomorphism is not fusion-category equivalence.  The candidate
supplies no `F`, `R`, category identity/equivalence, admission, release,
writer, or product authority and is not wired into a production runtime.

## Semantic distinction: group automorphisms are not `Aut(N)`

The repository uses

\[
\operatorname{Aut}(N)=\{\sigma\in S_r:\sigma(\mathbf 1)=\mathbf 1,
\;N_{\sigma(a)\sigma(b)}^{\sigma(c)}=N_{ab}^{c}\}.
\]

This is the automorphism group of a based fusion tensor.  GAP's group
`AutomorphismGroup(G)` concerns automorphisms of a finite group `G`; it is a
different proposition.  A coloured relational-graph encoding may reduce
`Aut(N)` to graph automorphisms, but adoption requires a proof that the
encoding is faithful in both directions.  Merely verifying returned
generators proves only a subgroup, not completeness.

## Executed faithful-graph `Aut(N)` differential

The proposal-only candidate
`prototype/gap_aut_n_graph_differential_candidate.py` encodes every ordered
triple, including every zero coefficient, in a vertex-coloured incidence
graph.  Object vertices have a separate unit colour; relation vertices are
coloured by the exact nonnegative coefficient; and left-input, right-input,
and output slots have three distinct colours.  Consequently each based-ring
automorphism has one graph extension, while every colour-preserving graph
automorphism projects to a unit-fixing permutation preserving the complete
tensor.  The independent replay reconstructs all vertices, colours, edges,
and gadgets rather than trusting feature flags.

Ferret `1.0.16` was the functioning GAP `4.16.0` backend for this trial.  GRAPE
loaded, but its external `dreadnaut` command was unavailable in the audited
environment, so no GRAPE result was consumed.  The Ferret proposal and the
repository's existing exhaustive oracle agreed element for element:

| control | complete `Aut(N)` order |
|---|---:|
| `Vec(Z4)` | 2 |
| `Vec(V4)` | 6 |
| `Rep(A4)` | 2 |
| `Vec(S3)` | 6 |

Thus 16/16 projected elements agree, with the unit, all duals, and all 408
dense `N` coordinates independently replayed.  The four graphs contain 1,650
vertices and 2,448 edges in total.  Equality of the graph-group order and the
number of distinct object projections excludes a projection kernel on these
controls; equality with the independent exhaustive set supplies the trial's
completeness differential.  Omitting any one of the unit colour, three slot
roles, or coefficient colours fails structural replay, even if a forged flag
claims the feature is present.  Missing, unsupported, failed, partial,
malformed, unaudited, or internally inconsistent backend/package provenance
remains `NONTERMINAL` and cannot mean an empty or complete automorphism set.
The Ferret call explicitly sets `nodeLimit := false`; no search-node budget
participates in the proposition.  GAP is launched with `-r`, so a user's GAP
initialization file cannot change this fixed trial.

Two complete executions produce identical canonical bytes.  The focused
test takes approximately one second and about 147 MB maximum RSS on the
audited machine; these are observations, not admission limits.  Recorded
digests are:

- GAP program template SHA-256
  `f3f23227fa65c34932576869d6ce118047427d140d013a3a6b97f9eb25e7c003`;
- instantiated program SHA-256
  `8381b91ea27e6542426da971403aaa42345d64633e6249054c9561452a57c861`;
  and
- canonical trial-document SHA-256
  `7edd6eab6ff9321c2c9c51e056cc98c1b840d2531f069affec0d5c94d7c785b0`.

The candidate is not wired into runtime and grants no `Aut(N)`, category,
equivalence, identity, admission, release, writer, product, backend-source, or
production-environment authority.  The successful differential supports
further evaluation of the algorithm/backend; it does not silently replace the
current oracle.

## Executed F/R orbit/stabilizer differential

The proposal-only
`prototype/gap_orbit_stabilizer_trial_candidate.py` uses the complete six-member
`Aut(N) ~= S3` action on one fixed pointed `V4` scalar F/R presentation.  GAP
first exhausts the custom inverse-pullback right-action law and only then calls
its orbit/stabilizer routine.  Python independently reconstructs the complete
finite action, while the repository Julia differential rechecks all three F/R
points and all 18 action edges.  The completed trial has:

- six group elements, 36 multiplication entries, all inverse tuples, 384 dense
  N checks, 27 F coordinates, and nine R coordinates;
- all 108 right-action equations, a complete three-point orbit, a complete
  two-element stabilizer, and exact orbit-stabilizer equality;
- exactly 54 failures for the deliberately wrong direct-pullback action,
  including the frozen `X_x != X_z` noncommuting witness; and
- exact Python fusion/braided verification of each point plus 18 Julia-replayed
  action edges.

The GAP program, portable export, and canonical document SHA-256 values are
`19d5ecc84ee1fde7027f0dcce2785b6cc04e19a798217ed96e37b5b45a8afc97`,
`ddb6de99bff06fc944b685dc49de1a56c192e19caadd5da9440a0cd8f80c7625`,
and `53541fe9addc3f968fb6d788d71e9bd4a6e9c9ed5b70ef1ca86f9f5b7a986854`.
The approximately 10.1-second, 1.4-GB-RSS focused execution is a diagnostic,
not a threshold.

This proves only the fixed finite differential.  The Julia driver is a
repository differential after Python validation, not a standalone validator of
the raw artifact, and its result is not content-bound into the document.  The
GAP executable is version-observed but not source-authenticated, and the trial
does not bind the Python/Julia dependency closure.  It grants no general orbit
completeness, category equivalence, release, writer, product, runtime, or
production-backend authority.  The detailed action convention and independent
audit boundaries are recorded in the
[orbit/stabilizer trial audit](gap-orbit-stabilizer-pretrial-audit-2026-08-08.md).

## Capability map

| autoTQFT use | GAP capability | Audit disposition |
|---|---|---|
| finite-group proposal manifests | The [Small Groups Library](https://gap-packages.github.io/smallgrp/doc/chap1_mj.html) supplies complete, irredundant isomorphism representatives for each explicitly supported order/family and documents both historical identifier changes and the need for independent checks in critical applications. | conditional backend adoption, proposal-only; the library range is not a permanent project boundary |
| `Rep(G)` fusion tensor | Exact irreducible characters, products, and inner products are available through GAP's [character-table machinery](https://gap-system.github.io/gap/doc/ref/chap71_mj.html). | adopt as an exact `N` proposer after independent character/fusion replay; it supplies neither complete `F/R` nor category identity |
| explicit finite-group representations | [Repsn](https://gap-packages.github.io/repsn/doc/chap2_mj.html) constructs representations affording irreducible characters in its documented capability regime. | conditional proposer; every generator matrix, relator, and character must be independently checked; a documented degree regime is not an autoTQFT truncation |
| finite group action, orbit, stabilizer | GAP implements [group actions, orbits, and stabilizers](https://gap-system.github.io/gap/doc/ref/chap41_mj.html).  The manual explicitly states that a caller-supplied action law is assumed rather than tested. | adopt only with an autoTQFT action-law check, orbit closure, stabilizer membership, and orbit-stabilizer replay |
| `Aut(N)` candidate generation | [GRAPE](https://gap-packages.github.io/grape/htm/CHAP008.htm) provides graph automorphism/isomorphism tools; [Images](https://gap-packages.github.io/images/doc/chap2_mj.html) provides minimal/canonical images; [Ferret](https://gap-packages.github.io/ferret/) provides partition-backtrack operations. | representative faithful-encoding/Ferret differential completed; production adoption and scaling remain open, and the independent repository checker retains authority |
| explicit `H^3(G,U(1))` data | [HAP](https://gap-packages.github.io/hap/tutorial/chap7.html) computes group cohomology and demonstrates explicit degree-three cocycles; its [standard-cocycle API](https://gap-packages.github.io/hap/doc/chap19_mj.html) exports a function on group tuples. | conditional proposer for `Vec_G^omega`; export a complete finite table and independently check normalization, every cocycle equation, and any coboundary/equivalence claim |
| exact coefficient representation | GAP has exact [cyclotomic arithmetic](https://gap-system.github.io/gap/doc/ref/chap18.html), with a documented default conductor protection. | conditional interchange format/backend; the protection is operational only, never a scientific ceiling; Nemo/Hecke remain an independent coefficient-home route |
| Julia interoperation | [GAP.jl](https://oscar-system.github.io/GAP.jl/stable/basics/) exposes GAP objects/functions through a low-level bidirectional interface. | trial as a proposal-lane bridge; scientific artifacts must cross a canonical portable byte boundary rather than retain GAP object identity |
| Gröbner calculations | The GAP [Singular package](https://gap-packages.github.io/singular/) is an interface to external Singular. | retain the existing Julia/Singular/Nemo theory route; another wrapper adds no category-equivalence theorem |

The current official GAP release at the time of this audit is
[GAP 4.16.0](https://github.com/gap-system/gap/releases/tag/v4.16.0), whose
release assets include published SHA-256 values.  Exact core/package/backend
versions and source digests must be frozen by the trial manifest rather than
copied from a mutable package workspace.

## Matrix equivalence boundary

For a genuine-multiplicity pair, the current decision problem has two parts:

1. exhaust the finite unit-fixing based-ring isomorphisms `sigma`; and
2. for each `sigma`, decide whether invertible matrices `U_c^{ab}` jointly map
   all complete `F` data, and `R` when claimed, to the target.

GAP may accelerate the first part.  The second part is a continuous algebraic
group orbit/existence problem.  A terminal result remains valid only under the
existing semantics:

- `EQUIVALENT` requires a complete exact matrix witness independently replayed
  by autoTQFT;
- `DISTINCT` requires a complete independently replayed nonmembership/unit-
  ideal certificate for every finite `sigma` branch; and
- a GAP miss, unsupported case, resource stop, heuristic result, or incomplete
  subgroup remains `INDETERMINATE`.

GAP output order, printed representation, `SmallGroup(order,id)` locator, and
fast canonical-image bytes cannot be a permanent category identity.  Images
documents that its faster canonical image may change with implementation
versions, while caller-supplied stabilizer information can make the result
incorrect if it is wrong.

## Required portable evidence

Any accepted GAP trial must export portable, canonical artifacts sufficient
for an implementation-independent replay:

- finite group: ordered finite multiplication data for small cases, or faithful
  permutation generators plus exact order and replayable stabilizer-chain data;
- representation: generator matrices, relator images, and character values;
- character completeness: orthogonality, representation/character agreement,
  and the full degree-squared order identity;
- fusion: every character tensor-product decomposition independently recomputed;
- `Aut(N)`: exact preservation of unit, duals, and every `N_ab^c`, plus an
  independent completeness argument when the full group is claimed;
- orbit: exact start object, duplicate-free enumeration, and closure under all
  acting generators;
- stabilizer: membership, pointwise fixing, exact order, and orbit-stabilizer
  equality;
- cocycle: the complete finite `G^3 -> Z/q` table and exhaustive normalization
  and degree-three cocycle checks over `G^4`; and
- final category data: the ordinary autoTQFT pentagon, both hexagons, rigidity,
  exact-field, profile, equivalence, and provenance checks.

No GAP workspace, object address, display string, default iteration order, or
machine-local cache is scientific evidence.

## Representative trial milestone

The representative milestone is:

1. **`Rep(G)` baseline — completed at proposal-trial scope:** reconstruct exact
   character/fusion data for `S3`, `D11`, and `A4`; compare `A4` against the
   existing genuine-multiplicity control.
2. **`Aut(N)` differential — completed at proposal-trial scope:** complete
   permutation sets and group orders agree for `Vec(Z4)`, `Vec(V4)`,
   `Rep(A4)`, and `Vec(S3)`; all required adversarial omissions fail
   independent replay.
3. **Orbit/stabilizer — completed at proposal-trial scope:** the
   noncommutative `Aut(N) ~= S3` action on the pointed `V4` scalar F/R control
   passes complete finite replay, repository Julia differential, and the
   explicit wrong-right-action negative control documented in the
   [orbit/stabilizer pretrial audit](gap-orbit-stabilizer-pretrial-audit-2026-08-08.md).
4. **HAP cocycle — blocked on human convention decisions:** reconstruct a
   precisely selected `S3` degree-three proposition, a trivial cocycle, a
   coboundary-related pair, and selected `V4` control; independently traverse
   the complete finite cocycle equations and then run the ordinary category
   verifier.  The root embedding, tutorial/runtime discrepancy,
   normalization, coboundary direction, V4 class, and class-strength decisions
   are listed in the
   [HAP pretrial audit](gap-hap-h3-convention-pretrial-audit-2026-08-08.md).
5. **Interop:** export the same task through a GAP subprocess and GAP.jl; the
   canonical payload, not the in-memory object, must be byte-identical.
6. **Negative boundary:** on the existing non-diagonal `Rep(A4)` `GL(2)`
   controls, GAP may return only the finite relabelling part and must not issue
   an equivalence verdict.

The trial records wall time, CPU time, peak RSS, artifact size, exact versions,
and method path.  These are scale observations, not fixed time/memory
admission thresholds.  It writes only coarse complete trial artifacts, never
per-inner-loop logs.
