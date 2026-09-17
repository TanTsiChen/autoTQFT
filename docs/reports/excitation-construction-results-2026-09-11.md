# Physical reflection flux, charge conversion and the existing lattice grammar

This dated G/B episode constructs and independently checks a physical
charge-conversion mechanism after the
[projected scalar-action obstruction](physical-parent-research-results-2026-09-11.md).
The new fermion/boson/qubit Hamiltonian has a gauge-invariant reflection-flux
pair term and a nonzero charge-converting closed interaction path. Its
interacting low-energy TQFT remains unresolved. A separate concrete encoding
shows that the existing lattice grammar already expresses its infinite-link
primitives; no grammar extension is needed for those operators.

The [prospective protocol](excitation-construction-protocol-2026-09-11.md)
supplies the unchanged complete metaplectic member
`(p,r,kappa,lambda)=(2,1,1,1)` with `so(5)_2` fusion rules, all 58 N, 725 F
and 47 R coordinates, and its separate positive physical interpretation.
The lattice proposer chooses the new mechanism from 31 retained principle
versions and their original checks. Its recalled Chern-band, local gauging,
parton and orbifold influences are disclosed; no literature-blind discovery
or novelty is claimed. Work key `lattice-excitation-construction-o1ua_r2k`
uses clean persistent source `24430a65` and existing interfaces.

## The physical construction

The immutable formula `F_O2` uses a square lattice with identity periodic
boundaries, `Lx,Ly>=3`, ten physical fermion modes per vertex and one ordinary
boson plus one qubit per oriented link. The fermions form five orbital pairs
`(A,B)`. The link boson occupation is bijectively relabeled by integer electric
field, and the qubit supplies the reflection component of
`O(2)=U(1) semidirect Z2`. Every local action, coefficient, adjoint, plaquette
order, fermion order and JW convention is explicit. No cutoff, hidden parton
space or hard Gauss projection is inserted.

For each pair, the even particle-hole involution acts as
`(00,10,01,11) -> (11,-10,01,00)`. Its five-flavor product `C` reverses
`Q=N-5`, giving the true unitary representation
`U(theta,s)=exp(i theta Q) C^s`. With orbital Pauli matrices, the bare hoppings are

```text
T_x=(sigma_z-i sigma_x)/2, T_y=(sigma_z-i sigma_y)/2.
s=0: exp(-i theta) f_i^dagger T f_j + full adjoint.
s=1: exp(+i theta) f_i^dagger T sigma_x f_j^dagger + full adjoint.
```

This conditional bond is `U_j(g) h_ij U_j(g)^dagger`; its link convention is
`g_ij -> k_j g_ij k_i^-1`. The Hamiltonian adds an orbital mass, bi-invariant
electric energy, plaquette class functions and energetic Haar-projector
penalties. This local gauging rule requires a supplied invariant interaction
and physical representation. It is not a general TQFT-realization theorem.

The actual electric term contains `-g_r P_(E=0) X_s/2`. It commutes with
endpoint gauge actions and flips both incident plaquette determinant
holonomies. It therefore supplies a physical reflection-flux pair change.
The projector onto `E=0` matters: bare `X_s` fails rotation covariance.
The intended operator can create, annihilate or move flux pairs; its action
does not establish their dressed energy or deconfinement.

The complete CAR calculation gives a nonzero ordered four-bond commutator
path around a plaquette. In particle/hole coordinates, the ordinary path
preserves charge grading, while a path with reflection holonomy reverses it.
Both path matrices have squared Frobenius norm `1/4`; their traces are
`-1/2` and zero. These are literal interaction-algebra statements in a link
coordinate fiber, not unitary adiabatic transport, a full propagator, a Berry
exchange or a measured low-energy Wilson operator. Gauge transformations
themselves act trivially in the invariant sector; the mechanism concerns
holonomy and relational charge transport.

## What connects to the target, and what remains conditional

At flat trivial links and `m=-1`, the free-band anchor has
`|d|^2=1+2(1-cos(kx))(1-cos(ky))`, hence band separation `2J`. For the stated
Berry convention `C=(i/2pi) integral Tr P[partial_x P,partial_y P]`, its
negative-energy band has Chern number one. Trivial masses and reversed
orientation give the expected different integers. This is a free-band result;
no interacting many-body gap or Berry-to-response sign join is inferred.

An additional deconfined bosonic Chern-gauge reduction would connect the
charge composites to the previously checked parent metric
`q(n)=exp(2 pi i 3 n^2/5)`. With further anomaly-free inversion-gauging
premises, its orbit and defect dimensions agree with the target. These
premises include ground-sector selection, survival of the charged gap,
monopole/local-sector identification, reflection deconfinement and a justified
bosonic interpretation. Finite energetic penalties do not by themselves
remove all microscopic odd-parity excitations or prove the absence of a
transparent fermion.

There is a useful conditional discrimination. For the separately assumed
undecorated reflection orbifold of four chiral bosons, the oscillator weight
is `4/16=1/4`; the two defect twists square to `-1`. The target's two
dimension-sqrt(5) twists are `-1,+1`, whose squares are `+1`. Relabeling,
attaching the Z2 charge or reversing chirality does not remove this mismatch.
The reflected-boson weight agrees with
[Ginsparg, section 6.2](https://arxiv.org/pdf/hep-th/9108028) and
[Keller--Zadeh, equation (5.1)](https://arxiv.org/pdf/1907.08207), consulted
by the reviewer after freezing the independent derivation. Those references
do not assign this lattice Hamiltonian its discrete gauging choice or phase.

Thus matching dimensions, TEE and chiral central charge modulo eight would
not establish this full target. The actual lattice cocycle, flux-core
statistics and complete crossed F/R correspondence are still unknown. A
possible SPT decoration is an unconstructed changed route. The conditional
mismatch neither identifies `F_O2` nor excludes it in every regime. Exact
solvability and a prior phase proof remain unnecessary for candidate eligibility.

## Independent checks and an encoding witness

The reviewer reconstructs the frozen question before opening current author
code, source or results. Its opposite endpoint convention is explicitly
translated by `g_author=g_review^-1` and
`E_review=-(-1)^s E_author`. Thirty-nine exact zero identities and three
adverse controls pass, together with six small float64 band quadratures.
The question disclosed the mechanism; this is independent reconstruction,
not blind discovery.

Subsequent source-aware comparison checks every entry in the original 60 and
refined 107 author residual matrices, all six local operator matrices, the
complete 1,024-entry onsite action, eight transport blocks and both loop
matrices. All agree. There are ten refined nonzero matrices with 272 nonzero
entries. A reviewer-added symbolic check covers all 256 plaquette link/vertex
reflection choices at arbitrary rotation variables. The largest reconstructed
matter matrix is 16 by 16; the ten-mode action is a permutation. No large
lattice matrix, numerical study or ED/DMRG result is produced.

The initial source lists operations not directly present as grammar primitives;
the final author derivation already disclaims encoding impossibility and
allows indirect local expressions. Independent review supplies a concrete
current-v2 witness for all nonnegative occupations:

```text
even(n) = [phase_pi(n)==1]
E(n) = -n/2 for even n; (n+1)/2 for odd n
V: 0 -> 1; positive even n -> n-2; odd n -> n+2
R_E: 0 -> 0; positive even n -> n-1; odd n -> n+1
P_(E=0): retain n=0 and annihilate every other occupation.
```

Existing conditions and finite shifts suffice, including mechanically derived
adjoints. The public `LocalSpace` consumer passes 280 selected exact action
comparisons, covering the zero boundary, both parity branches and large
occupation labels. The displayed case analysis establishes the intended
all-occupation definition; these selected probes do not qualify the entire
grammar. The full Hamiltonian and its multi-factor integer Gauss projector
remain unencoded. This narrows the real task without adding a rotor language
or asserting that every full encoding is impossible.

## Preserved attempts and receiving boundary

The first author diagnostic completes with dyadic Float atoms in two adverse
matrices. Its first exact-type repair fails and emits none of four requested
outputs; a fresh repair passes an exact-type audit on every saved residual.
The original adverse q=2 specialization at `z=i` happens to vanish despite a
nonzero symbolic residual; a new rational point distinguishes it. All failed
and successful attempts remain. The reviewer also retains a preflight result-
assembly path error and two comparison errors: selecting the failed author
record, and using structural equality for equal symbolic norm expressions.
Fresh corrected versions pass. These failures do not become physical negatives.

The initial actual `gpt-6-astra` / `max` session completes in 1,678.578 seconds,
with five confined calculation attempts, four successful and one failed,
and no transport retry or physical target submission. The original complete
file index is traversed programmatically; describe pages deliver 163 of 1,063
resources, and 22 input resources are fully delivered by read calls. Neither
catalogue traversal nor delivery is a claim of understanding every history.

A fresh actual `gpt-6-astra` / `max` feedback session completes in 721.936
seconds. It responds to all ten independent findings, updates the seven
original claims and adds `L1` for the reviewer-demonstrated local encoding.
One successful 0.092-second documentary calculation checks the complete input
and lossless view; no new physical calculation is performed. Full catalogue
delivery and all 32 incoming history versions are verified, with 35 input
resources fully delivered by read calls. There are no transport retries or
worker errors. The author separately notices and clarifies an ambiguous
shorthand: Chern number `+1` and free band separation `2J` are two facts.
The original record and clarification both remain.

Independent review of the full response and all eight claim objects accepts
the scoped revision. Public retention/reopening takes 44.331 seconds with
inference and native launches forbidden. All 33 principle versions reopen
with their original check subjects; four historical versions remain unchecked.
All 1,133 initial and 1,148 feedback files are unchanged. Both workers have
completed and disposed; the local harness subsequently removes only its owned
idle Node hosts. The resulting exit code is not a failed scientific attempt.

This episode changes neither the live lattice contract nor numerical code.
The unchanged live implementation was qualified by G0/G1 at `06dd03cb` in
the preceding development episode; that is not a new gate result here.
Focused mathematical, source and encoding checks, source-lifecycle and gate
inventories, privacy self-test and documentation checks support this report.

The closing theory checkpoint remains `8672df69`, with selected complete N/F
construction and pointed-consumer work active, not a new verified braided
input. At the closing checkpoint the numerical owner has completed its chain
review and qualification. Its receiving snapshot is `ecc9eeb2`, explicitly
joining `24430a65` with numerical `5958c7dd`; `a535cfbb` records final delivery
evidence on the numerical branch. That branch tip is not the joined receiving
snapshot. These are now inputs to the next integration review; none is merged
or independently qualified by this construction episode.

The next priority is to review that delivery while preserving this complete
research continuation. Subsequent lattice construction should address an
actual remaining physical/definition question or select another microscopic
route. A missing full Gauss encoding and the bosonic/cocycle joins are concrete
open questions; new link primitives and another target-data calculation are
not automatically required. This episode establishes no general discovery-yield
gain, generated-tool adoption, new universal framework or scientific admission.

## Retained evidence

Under the work key above:

- `retrieval-01-attempt1/lattice/research/0003/o2-fermion-source.md` retains
  the 9,973-byte physical source, SHA-256
  `9eb06ea06266575c2f3143338e405c852c0b37f71eed1460972df8cf068f8760`.
  The frozen question, derivation and seven-claim principle are records
  `0001`, `0008` and `0009`; the principle hash is
  `8bdca9bc665529fedc99c47ae7476c894bad4e29aec56cdc90c4eb72713904fe`.
- `independent-derivation.md`, `independent_check.py`, `independent-result.json`
  and `independent-before-author-boundary.json` bind the question-informed
  reconstruction. `compare_author_v3.py` and `author-comparison-result.json`
  retain the subsequent comparison; both earlier failures remain separately.
- `existing-link-local-space.json`, `check_existing_encoding.py` and
  `existing-encoding-result.json` retain the concrete existing-vocabulary
  witness, SHA-256
  `18b09ee329a99a76b6afb23a0fbe70799ce9eb2c3a5ae834af516676dbf17f77`.
- `initial-review-result.json`, `catalogue-comparison.json`, the original
  exposure audit and `initial-frozen-inventory.json` retain actual delivery
  and all 1,133 unchanged initial files. `current-principle-check.json`
  binds the ten findings to the exact new principle.
- `researchfeedback-01-attempt1/lattice/research/0003/record.json` retains
  the eight-claim successor, SHA-256
  `c6ccb3c8ed21d32695be19298255d8856235b8e024a4c2e1cf4d99639ccea789`.
  Its separate notation clarification is record `0004`.
  `final-review.md` and `response-scope-check.json` retain the receiving review;
  the check hash is
  `aa9249f53b22633c0c5115cdfa1c055479d1c551f813e194589cee585e17a918`.
- `feedback-documentary-comparison.json`, `feedback-inspection-result.json`
  and `reviewed-feedback.json` retain exact joins and the original-file audit.
  `reviewed-continuation-task` contains 1,163 resources and all 33 versions;
  its 276,220-byte input index has SHA-256
  `7277c8156867940d583208e81ba8c06b2030b6ed8342299202adefee35b1a3fb`.
