# Numerical receiving of repeated local physical conditions

This receives the contract at `6435b09c3` (PR #262) and prepares the finite
kagome ring-exchange benchmark in issue #257. The initial input and tests add
no production solver, projector, state protocol or constraint language. The
separate issue #270 correction below qualifies the existing momentum adapter.

## Scientific input

`harness/benchmarks/numerical/set-2/case-014` implements Eq. (3) of Zhu, Gong
and Sheng, J. Stat. Mech. (2014) P08012: one four-spin ring exchange on each
bow tie, with total Sz zero separately on every elementary hexagon. Energy is
in units of the ring amplitude. There is no added RK term, finite penalty or
substitution by the paper's distinct two-body Hamiltonian. The default finite
instance has 2 by 2 kagome cells, three spin-1/2 factors per cell.

The evaluator-only `kagome_ring_input.py` writes the ordinary model and
physical-condition files. Research receives their neutral joint transport,
without model identity or expected phase. The local conditions define the
question; they are not optional symmetry hints. Periodic aliases and omitted
open-boundary domain occurrences retain the contract's explicit semantics.

## Numerical qualification

The 43 existing lattice-condition, numerical-input and numerical-consumer
tests pass without skips. Four additional controls use the actual benchmark:

- An independent padded kagome graph recovers hexagons and bow ties by squared
  distances. Integer bit actions form the reference on the original physical
  product space. At 12 and 18 sites, independently selected supports and
  matrix-free restricted actions agree. The reference checks that H has no
  transitions out of the selected space.
- The complete 12-site restricted spectrum agrees with independent full-space
  projection. A standard native six-state solve agrees with that complete
  reference. This tests lowest-k values, not a proposed ground multiplicity.
- Saving and loading the retained vectors preserves physical indices. Local
  matrix elements, physical-site entropies and returned MES candidate Renyi-2
  entropies agree with independent full-vector contractions. The constrained
  many-body space is never reinterpreted as a new site tensor product.
- A globally conserved but locally violating exchange is refused. Replacing
  the local conditions by global Sz=0 produces a different, larger support.

Separate fresh-process construction observations, using the same operation:

| Sites | Hexagon equations | Allowed dimension | Sector construction seconds | Process peak RSS, MB |
| --- | --- | --- | --- | --- |
| 12 | 4 | 88 | 0.0042 | 123.1 |
| 18 | 6 | 464 | 0.0566 | 130.0 |
| 24 | 8 | 3,040 | 1.6181 | 430.1 |

RSS includes the Python/native runtime, Hamiltonian and basis-construction
temporaries; it is not the storage of the returned states. These measurements
qualify this finite input and a nontrivial overlapping-constraint count. They
are not a scalability bound for the 36--60-site literature calculations.
In particular, the current simultaneous-charge basis constructor retains
reachable suffix charge sets; many local constraints can grow those sets well
beyond the final selected dimension. Review that cost before a larger research
request rather than inferring it from the final vector size.

## General-agent finite input use

A fresh agent consumed the neutral prepared input and ordinary operation help
from clean source `9ac9cbbe9`. It received the supplied finite instance and a
general low-energy research question, without the benchmark name, expected
phase, ground-state count, reference spectrum or prescribed measurement recipe.
The explicit test scope was this finite instance, not a size campaign.

The agent resolved all four hexagon conditions and retained the 88-dimensional
allowed basis, rather than the 924 states allowed by global magnetization alone.
It ran a native 12-state solve, then used the small complete diagonalization to
resolve coverage and multiplicity. Four native excited pairs had residuals
slightly above the requested target; the agent preserved that diagnostic and
used the complete reference, whose largest residual is 4.83e-15. It did not
confuse accurate energies with individually qualified eigenvectors.

The finite ground space has dimension three at energy -4, with exterior
separation 1.1715728752538066. Local two-site correlations distinguish its rays.
The agent therefore retained the finite manifold, microscopic entropy and
conditional modular observations without claiming a universal phase from the
degeneracy or the simple-looking overlap matrix. It neither replaced the
constraints nor inferred a negative bulk conclusion from this tiny torus.

Independent receiving rebuilt the graph/bit-action reference, checked all 88
levels and the ground projector (Frobenius difference 7.34e-15), three local
projected correlations and 12 returned MES-ray Renyi-2 entropies (maximum
independent entropy difference 1.34e-15). All 43 supplied input/help/source files
remain unchanged. The agent reached its terminal assessment with no active
jobs in approximately 24 minutes. This qualifies actual input consumption and
finite physical-coordinate analysis, not the universality of its conditional
S/T interpretation or the benchmark's thermodynamic phase.

## Receiving boundary

The numerical owner accepts PR #262's contract and existing consumer boundary.
The independent numerical operations need no adaptation to consume this
finite diagonal case. Full-chain may receive the contract independently of a
larger scientific campaign. This report does not establish intrinsic order,
TEE, modular matrices, scalable constrained MPS or full release acceptance.
Issue #257's bounded numerical receiving, including generic-agent input use,
is implemented and qualified in PR #267, stacked on #262. Independent review
and integration remain outstanding. Receive #262's contract before #267's
actual input and controls; larger-size basis construction and constrained MPS
remain separate capabilities. The benchmark catalog's prepared status is an
input fact, not a phase result.

One separate capability gap was exposed by the actual trajectory: its source
momentum adapter requires each charge component to remain fixed, while a
translation can permute the local hexagon equations and preserve their common
allowed space. Independent physical permutations preserve all 88 indices and
commute exactly with the small reference H, but `Hamiltonian.translations`
rejects this input on the agent's producing revision. Issue #270 tracks this
existing adapter; the separately qualified correction follows below.
The ordinary constrained solve used here is correct; momentum reduction and
large-size enumeration must not be inferred from this finite acceptance.

## Momentum reduction for invariant physical support (#270)

The correction replaces the charge-table equality restriction with exact
membership checks in the generator maps already needed to construct translation
orbits. A translation may exchange or redundantly represent local equations;
what must remain invariant is their common selected physical space. No equation
matching language, new solver, additional basis enumeration or physical
classification rule is introduced. The existing Hamiltonian invariance,
local-label/grading and charge-conservation checks remain in their owners.

All 89 affected tests pass without skips, in separate native scalar processes:
16 translation controls, five actual constrained-input controls, 38 Hamiltonian
and compiled-action controls, and 30 physical-condition consumers. New controls
cover permuted and redundant equations, integer and modular targets, several
local spaces, fermionic translation signs, and nonuniform selections which must
still be refused. The complete 12- and 18-site momentum spectra, expanded
eigenstates and ground projectors agree with independent physical-coordinate
references. A native small momentum solve, ordinary save/load and local entropy
also agree. Neither partial-sector coverage nor a selected momentum is treated
as the global ground space.

A separate 24-site public-operation probe retains 3,040 allowed product states.
The eight momentum dimensions are 410, 376, 362, 376, 402, 376, 362 and 376;
their sum recovers the selected space. Applying the ordinary constrained action
to expanded random columns agrees with expanding each momentum action, with
maximum Frobenius difference 6.30e-16. Compression/expansion differences remain
below 3.16e-16. Both real and complex character blocks use double precision.
No ambient dense Hamiltonian or large solve is constructed.

In that process, ordinary support/action construction took 1.668 seconds,
translation construction 1.620 seconds, and the eight composition checks 0.043
seconds. Peak process RSS was 726.1 MB for the probe which builds both
representations sequentially; this is not the memory of the final blocks or an
isolated incremental-cost measurement. These observations do not qualify the
larger many-constraint suffix-set enumeration mentioned above. The correction
is a separate reviewable increment on PR #267; it is not a prerequisite for
receiving the already qualified ordinary constrained path in #262/#267.

Raw qualification outputs remain outside the repository with the work unit.
Small regression controls and the actual physical inputs are retained here;
no large state archive or private execution configuration is published. The
finite agent workspace, original trajectory, states and external independent
checker remain with the receiving work unit. The supplied paper is preserved;
temporary PDF-reader dependencies can be removed after extracting the model
definition. No large campaign or new numerical environment was created.

## Merged-main closeout

The independently reviewed series is merged in order:

| PR | Merged commit | Received responsibility |
| --- | --- | --- |
| #262 | `2ad255235` | Repeated local physical conditions and neutral lattice transport. |
| #267 | `77618299c` | Actual constrained kagome input and independent finite numerical receiving. |
| #271 | `5a9278602` | Momentum reduction when translations preserve the common selected space. |

On the final merged source, 102 selected tests pass without skips: 81 public
input, physical-condition, Hamiltonian and compiled-action controls, 16
translation controls, and five actual constrained-kagome controls. Native real
and complex solves use separate processes. The delivered Hamiltonian/translation
implementation, their controls and the actual benchmark input are identical to
`d63d4a7c0`; the other merged numerical method increments retain their separate
qualification. No further production repair was needed.

This completes #257 and #270 at the stated finite boundary and removes that
dependency from full-chain's next E2E. The original live-agent trajectory is not
rerun or relabeled as an experiment on the merge. It remains scientific evidence
from its producing source, alongside the new merged-source regressions.
General constrained-MPS support and larger simultaneous-charge enumeration
remain unqualified by this handoff. First numerical release #136 remains open.

Current follow-through is owned by the roadmap: receive #268/#269, qualify
difficult MES under #260, then complete actual conditional-result comparison
and feedback. Raw merged-test logs remain in the same external receiving work
unit; the runtime is reused, the tests leave no active numerical job, and no
large scientific archive or new environment is created for this closeout.
