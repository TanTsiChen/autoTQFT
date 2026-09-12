# Microscopic construction research: an explicit trial and a scoped obstruction

This G/B episode advances the checked non-pointed effective-parent result to
an explicit conventional lattice Hamiltonian and a discriminating microscopic
consistency check. The selected implementation of effective inversion as
onsite SU(5) color conjugation fails on the proposed five-state local space.
Independent algebra and source checks support that scoped obstruction. They
do not exclude the target category, determine the trial Hamiltonian's phase,
or establish a new general construction framework.

The [prospective protocol](microscopic-construction-protocol-2026-09-11.md)
continues the [non-pointed result](nonpointed-lattice-research-results-2026-09-11.md).
Scientific artifacts use work key `lattice-microscopic-construction-75dkhib4`.
The initial source is
`d8b15b57`; the fresh successor is `06dd03cb`. Both remain clean persistent
snapshots. No numerical delivery, C implementation or solver is changed.

## Same complete input, a new microscopic question

The active input remains the complete fixed metaplectic member
`(p,r,kappa,lambda)=(2,1,1,1)` with `so(5)_2` fusion rules: 58 N, 725 F and 47 R
coordinates, and its separately checked positive physical interpretation.
The preceding condensation calculation identifies a pointed parent with
`q(n)=exp(2 pi i 3 n^2/5)` and compatible even `K=-A4`. Effective inversion
`W=-I` was available; a microscopic onsite implementation was not.

The initial task preserves all 27 prior principle versions, their original
checks and failures, including four historically unchecked versions.
Preparation reopens all 896 prior files unchanged. A model-free worker check
reconstructs all 899 initial resources by pagination and refuses unavailable
roles and files. The actual initial lattice proposer receives the complete
catalogue and all 27 recall entries. Independent decoding of the delivered
compact view reproduces every N/F/R coordinate and its metadata. Whole-input
ingestion and delivered bytes do not prove model understanding.

The lattice proposer selects and freezes its question before calculation:
can effective anyon inversion be implemented by a complex-linear unitary
onsite conjugation of an SU(5) fundamental color action? This is one proposed
microscopic identification, not a necessary condition on every realization
of the category or every candidate Hamiltonian. Supplied research and recalled
SU(N) chiral-exchange reasoning are disclosed influences; new literature
retrieval remains disabled.

## Explicit Hamiltonian and independent checks

The trial has a triangular lattice with vectors `(1,0)` and
`(1/2,sqrt(3)/2)`, one ungraded five-state qudit per site, and explicit matrix
units `E_ab=|a><b|`. Its source is

```text
H/J0 = J sum_bonds P_ij + i kappa sum_CCW_triangles (C_ijk - C_ijk^dagger)
P_ij = sum_ab E_ab(i) E_ba(j)
C_ijk = P_ij P_jk = sum_abc E_ab(i) E_bc(j) E_ca(k)
C |u,v,w> = |w,u,v>
```

The bond rows are `(r,r+e0)`, `(r,r+e1)`, `(r,r+e1-e0)`; the CCW triangle
rows are `(r,r+e0,r+e1)` and `(r+e0+e1,r+e1,r+e0)`. The family uses periodic
identity boundaries with `Lx,Ly>=3`, basis labels `0..4` and y-outer/x-inner
site ordering. The lattice-model document supplies all 25 local matrices,
25 undoubled bond templates and 125 cycle templates with their complete
adjoint added once. Its frozen definition instance is `3 by 3, J=1, kappa=1/5`.
These parameters are not a demonstrated topological regime. Uniform couplings
are a property of this chosen trial, not a restriction on the lattice contract.

The independent derivation precedes author-code exposure. Later source
comparisons are labeled separately.

1. A single traceless Hermitian generator
   `T=diag(1,1,1,1,-4)` forces every entry of a putative intertwiner to vanish:
   `(t_a+t_b) u_ab=0`, with pair sums only `2,-3,-8`. An independently assembled
   full 600 by 25 generator system has rank 25. All 15,000 entries of the
   author's separate system are subsequently compared.
2. For every positive finite block of unchanged fundamental sites, the total
   generator has extrema b and -4b. Its spectrum cannot be sent to its negative
   by a unitary. This all-b argument includes center-neutral blocks and does
   not cover projected subspaces or changed local representations.
3. Pure complex conjugation is antiunitary and reverses the nonzero chirality
   term. Ordinary color-relabeling invariance is insufficient to implement the
   specified conjugation. A whole-source matrix-element witness prevents an
   accidental cancellation between triangles from obscuring the distinction.
4. SU(2) supplies a positive complex-linear unitary-involution control. Its
   corresponding antiunitary squares to -I. A changed ten-state local space
   `5 direct-sum conjugate(5)` admits a unitary block-swap conjugation action.
   This is local representation feasibility only; an enlarged parent
   Hamiltonian, its phase and gauging remain unconstructed.
5. All 25 local operator definitions and the ordered local cycle agree with
   independent matrix-unit and basis-permutation constructions. The complete
   resolved formal Hamiltonian agrees for `(Lx,Ly,J,kappa)` equal to
   `(3,3,1,1/5)`, `(3,3,-2,-3/7)`, `(3,3,0,0)` and `(3,4,1,1/5)`,
   with 5,175 or 6,900 pre-combination contributions. The zero-coupling case
   is a consistency control, not discriminating evidence. Reversing one triangle
   family changes a selected matrix element from `i/5` to `-i/5`; doubling one
   diagonal bond template changes a product-state expectation from 27 to 54.
   Both erroneous documents remain definition-valid but fail source fidelity.

The largest local Hilbert-space operator matrix has dimension 125; the
rectangular intertwiner constraints are retained separately. The 3 by 3 and
3 by 4 documents are interpreted as formal operators; no complete many-body matrix,
eigensolve or finite-size study is performed. No SU(5) level-one phase,
microscopic gauging, target-specific crossed-data join or target TQFT is
established. A phase proof is not required to retain a candidate; this result
instead identifies a failure of one specified construction mechanism.

## Actual execution and minimal tool correction

All actual scientific sessions select `gpt-6-astra` with `max` effort through
the existing local-login route. Credentials and runtime configuration remain
outside Git. There is no weaker-model fallback or token cap.

The first session performs three successful calculations and generates the
26,010-byte model. The existing `check` tool refuses its registered calculation
output ID because it accepts only a flat draft name. The lattice proposer
begins retranscribing the JSON. Two stream-idle timeouts and WebSocket closure
then end the session as failed after 1,505.452 seconds, before any principle
or physical proposal is submitted. The refusal and transport failure are
distinct from mathematical or physical failure; all 928 initial files remain
retained.

The concrete authoring gap is fixed in the existing `check` and `propose`
arguments. They accept a draft name or exact registered document identifier
and consume its original bytes. No arbitrary path is opened, no new tool or
physical contract is introduced, and explicit predecessor-source reuse still
requires its predecessor. Definition validity keeps its existing non-verdict
boundary. Tests cover actual calculation outputs, invalid generated input,
immutable submitted bytes and refused unregistered files.

The public construction handoff already supports runs without a submitted
principle. It reopens the interrupted research as references with all 27
historical versions, without inventing a completed result. A fresh recovery
session on the qualified successor directly checks the original model by its
resource identifier. The returned binding matches the generated file exactly;
source fidelity and physical constraints remain explicitly unchecked by that
mechanical tool. Independent review is withheld until a research conclusion
has been frozen. The recovery completes in 816.629 seconds without a new
calculation or transport retry. It retains nine scoped claims and the trial
as research material, with no physical target submission. One rejected
retention call incorrectly assigns historical checks to a new subject; the
corrected call preserves all nine claim objects and cites those checks as
historical sources. Their independent-check authority stays with the original
subjects. The completed worker is disposed before cleanup of its idle hosts.

## Reviewed feedback and continuation

A fresh lattice proposer receives the exact recovered principle, all nine
current findings and their readable independent evidence. It completes in
691.906 seconds, without transport retry, worker error or new calculation.
It checks the original generated model through the corrected document route
and retains one successor with no physical submission. All nine claim IDs
remain; their wording updates the review status and distinguishes original
work from reviewer controls. The response addresses every finding and stops
only the specified microscopic lift. Other implementations of inversion,
changed local spaces and interacting constructions remain eligible.

Independent receiving review reads the full response and all nine claim
objects, checks their scientific meaning and exact predecessor/check joins,
and attaches a scoped response check. It clarifies that the earlier formal
Hamiltonian sums and selected product-state columns are finite many-body
operator checks even though no full matrix or eigensolve was performed.
The final public handoff reopens 29 principle versions, including four
historically unchecked versions, and preserves every prior check on its
original subject. All 928 initial, 937 recovery and 957 feedback files remain
unchanged. Reopening this continuation launches neither inference nor native
work. A retained experience record is available for the next lattice proposer;
automatic installation of a new tool or general construction framework is not
part of this result.

## Validation and remaining work

The changed authoring and physical-feedback consumers pass 43 focused tests
in 3.340 seconds. The existing construction-history tests pass 20 tests in
0.292 seconds. Ordinary G0/G1 passes on clean source `06dd03cb` in 265.094
seconds. These checks confer no scientific milestone, release or admission.

The closing theory checkpoint is `4b5693a1`, following fixed-entry retirement
and exact norm-reduction work. The new commit retires inactive product intake;
its changed paths do not alter the public lattice-delivery interface. Separate
source-artifact experiments remain in progress, without a new complete-category
claim. This episode retains its frozen input and imports none of that work.
Numerical architecture receiving remains deferred to completion of the
numerical session's own review.

`T-FULLCHAIN-MICROSCOPIC-CONSTRUCTION` closes this bounded episode. The next
research question should use the obstruction to choose a viable physical
representation/action and an explicit parent, or another microscopic route.
The lattice proposer selects and tests that choice; this report does not
prescribe a ten-state construction. Parent phase, effective excitation action,
target-specific crossed data, gauging dynamics and low-energy evidence remain
separate unresolved steps. The numerical session's architecture review remains
a receiving prerequisite, not a blocker for further lattice research.

## Retained evidence

Under the stated work key, the principal inspection points are:

- `retrieval-01-attempt1/lattice/research/0001/question.md`: the pre-calculation
  question and its explicit scope.
- `retrieval-01-attempt1/lattice/research/0004/output-trial-model.json`: the
  unchanged 26,010-byte model, SHA-256
  `59c65738f03a42a6a57fb675a130ebf44d45f179d5a2eef73f86c449e15272aa`.
- `independent-before-author.md`, `independent_before_author.py` and their
  result: the exposure order, independent proof and exact controls.
  `compare_author.py` and `adverse_witness.py` retain the subsequent actual-model
  comparisons and physical mutations with separate results.
- `current-review-v2.md` and `current-principle-check-v2.json`: the nine findings
  delivered to the fresh lattice proposer. Earlier preparation files remain
  retained after a support-name collision; the actual task uses the corrected
  uniquely named references.
- `researchfeedback-01-attempt1/lattice/research/0002/record.json`: the retained
  26,027-byte successor, SHA-256
  `7c9211aa6a4e8abc85707a2d24ff8f3bebaa6a72a987036c0aa31bb00a883502`.
  `final-review.md`, `response-scope-check.json` and `reviewed-feedback.json`
  provide the receiving assessment and public handoff result.
- `reviewed-continuation-task`: the reopened next research input. Run terminals,
  original transcripts, exposure inspections and `attempt-summary.json`
  distinguish the initial failure, completed recovery and completed feedback.

Hashes identify the reviewed bytes; the derivations and discriminating controls
support the propositions. Runtime settings and credentials are not project
artifacts.
