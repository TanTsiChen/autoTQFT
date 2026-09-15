# Independent audit of symbolic research: mathematics, design and necessity

Audited source: `689b1784738ddd1b245621fc6e5fc11f610556d9` on the session
integration branch. This review covers the original Phase 1 design, the
Phases 2--4 continuation received from PR #39, and the subsequent
`projected_paths` and lattice feedback integration. Earlier qualification
reports remain evidence for their stated tests; they do not establish the
necessity of the whole design. Author identity is not evidence for or against
any mathematical claim.

Subsequent disposition is recorded in the [contraction review](general-symbolic-research-contraction-2026-09-14.md)
and [closeout audit](symbolic-closeout-review-2026-09-15.md). Source links below
refer to the audited revision, including implementations retired afterward.

**Assessment:** retain useful finite algebra as optional research tools, but
do not accept the current collection of features as an established autonomous
construction capability. Two implementation defects are reproduced below.
The research entry also inherits a coefficient restriction that is narrower
than the project's existing model domain. Specialized complete-spectrum
features have valid mathematics in their supported cases, but their priority
and incremental construction value have not been demonstrated.

This is an audit, not an implementation or publication unit. It changes no
executable source, numerical ownership, category verifier, lattice contract,
completed scientific record or remote state. Proposed corrections below remain
open. Their scope is the affected symbolic interface; unrelated numerical
research need not wait.

## Project-specific value decision

The recommendation is stronger than "repair the bugs and continue the existing
plan." **Do not continue the Phases 2--4 feature sequence as an independent
scientific roadmap. Consolidate useful mathematical capabilities into the
existing lattice research and checking workflow.** A separate symbolic worker
may remain a convenient optional execution context; its existence is not a
scientific objective or a necessary new research layer. Fixing S1--S3 would not,
by itself, change this architectural assessment.

There are three different notions of generality here:

1. **Mathematical generality exists.** Parameter-dependent operator identities,
   linear constraints, exceptional loci and supplied-map checks apply to
   classes of Hamiltonians, not just named fixtures. They can help test local
   couplings, constraints and correspondences needed by a construction. These
   are worth retaining, with supported domains explicit.
2. **Incremental value over existing tools is uneven.** Parameter-domain and
   exceptional-locus handling add capabilities to the existing constant-domain
   operator checks. Calculation, retained programs, research feedback and reuse
   already exist in `lattice_program`. Supplying Julia arithmetic does not
   independently justify another full research workflow. Shared mathematical
   kernels and their independent checks need not be removed with redundant
   orchestration.
3. **Generality of autonomous construction is absent from the demonstrated
   capability.** The supplied-Hamiltonian studies do not choose physical
   degrees of freedom or develop a category-to-interaction mechanism. They
   address forward algebra questions after those choices. Useful forward
   analysis can inform construction, but it has not done so consequentially in
   the recent receiving experiment.

The actual cases support the following more specific judgments:

| Case | Demonstrated contribution | Value for the current scientific objective |
| --- | --- | --- |
| XXZ dimer, generic and enhanced-symmetry parameters | Develops and reuses a finite-span conserved-operator tool; separate checks recover the complete requested spaces. | Real method reuse and a useful algebra problem class. The task already specifies searching one-site conserved operators; it does not demonstrate autonomous problem selection or a new construction mechanism. |
| Finite toric-code spectra and the 75 XYZ-dimer ordering cells | Correct finite spectra/branch bookkeeping within the tested domain. | Good kernel controls. Continuing to elaborate these complete spectra has low priority for constructing new microscopic realizations. Familiarity alone is not the objection; the absence of a construction decision requiring the extra work is. |
| Four-/six-site Ising Majorana checks | Validates a supplied representation, parity boundaries and complete spectra. | A specialized verifier with conditional value. It contributes neither a discovered fermionization nor a general interacting-model construction in these tests. |
| Dimer-to-nonuniform four-site XXZ sector transfer | Reuses a tool that searches a class of additive diagonal charges and builds sectors; the broken-symmetry control limits the claim honestly. | Genuine transfer within a defined analysis class. Production benefit belongs to numerical methods and requires scalable representation/cost evidence; complete dense reconstruction at dimensions four and sixteen is not that evidence. |
| Field-perturbed toric-code path study | Develops an experimental method and obtains checked formal low-order coefficients without a full matrix. | Useful additional checking of a construction argument. The original lattice proposal already contains the second-/third-order formulas and an author diagnostic. The symbolic brief supplies the reference and asks for low-order effective operators. No new interaction or improved candidate results, and feedback does not reuse the tool. |

The original E1/E2/P4 episode details above are taken from their published
repository qualification reports; their original work archives are unavailable
in this workspace and were not freshly replayed. The recent path-study brief
and retained history were inspected directly. A task-specific acceptance
episode is legitimate, but its assigned question must remain visible when
interpreting claims about autonomy.

In particular, the original retained `revisions/r0001/source.md`, written
before the symbolic episode, already states the second-order shift
`-369/20000 P` and third-order logical coefficients `-9/64000` and `-9/125000`
at the selected anchor. It describes an author calculation of all 7,140
distinct degree-three error monomials and the twelve nonzero logical loops.
The subsequent native path checks add independently qualified accounting of
the ordered paths and their formal coefficients. This is a checking gain;
the case does not show the symbolic role finding an interaction that the
lattice proposer could not construct. The original author diagnostics alone
are not independent verification, so this gain should not be dismissed.

Receiving an assigned question is entirely appropriate for a mathematical
helper. The helper need not duplicate the lattice proposer's responsibility
for choosing a construction. The criticism concerns the claimed value and
development priority of a separate feature roadmap, not the legitimacy of
delegating algebraic work or independently verifying a supplied argument.

The design agrees with the project's philosophy in allowing generated tools,
retaining unsuccessful research, separating generated output from checker
authority, and keeping solvability optional. Its **development priorities
depart from that philosophy** when complete spectral exercises become the
mandatory continuation, before a construction problem establishes their need.
The instructions do not literally force every agent through all methods; the
misalignment is in what the project builds and treats as capability progress.

The fixed finite Hamiltonian is a reasonable subject for a checker. It is too
restrictive as the universal entry to construction research, where local
degrees of freedom, candidate operators or the map itself may still be under
development. Existing lattice research already permits such preliminary
calculations. Preserve that freedom rather than requiring a finished model to
access every new mathematical capability.

The governing test for an extension should be a concrete contribution to
constructing or rejecting a candidate, discovering a reusable relation or
method, or improving an applicable numerical calculation. Do not require a
new phase discovery for every tool to be useful. Equally, do not count a larger
verified menu of known finite calculations as progress toward autonomous
development of quantum-double, string-net or further construction frameworks.

## Generality is a receiving requirement

This requirement applies to the older Python lattice research tools, Phase 1,
PR #39 and our later additions. A search/verifier organized around a particular
coefficient field, accepted dimension list or fixture-derived ansatz is not an
acceptable general foundation. Adding more such cases, or moving refusals
behind a generic-looking entrypoint, does not meet the requirement.

The input describes mathematical objects, expressions, relations, assumptions
and a requested question. Each computation still needs precise scalar semantics
and a method with valid premises. Those premises belong to that computation;
they must not become a fixed catalogue of permissible research problems.
Reuse suitable existing mathematical facilities without creating one public
verifier per coefficient field or model family. Generality must include
working capability, not merely accepting an input and returning unsupported.

| Restriction | Required disposition |
| --- | --- |
| `SymbolicScalars.Domain` requires `Q(zeta8)`; arithmetic, complex units, measurement and interchange also assume four coordinates. | This is not a one-line guard. Do not accept it as the general scalar contract or replace eight with another preferred cyclotomic order. Use general exact/symbolic scalar objects and declared assumptions. |
| Julia `SymbolicOperators.Algebra` and the older Python `operator_algebra.Algebra` both restrict local dimensions to 1--8. | The old tool is not exempt. Dimension is input data; a tested range is not a scientific restriction. Actual execution budgets and mathematical premises govern computation. |
| Local matrices must be constant; selected model parameters occur only in coupling coefficients. | Parameterized operators are legitimate inputs. Lower them to a fixed basis where appropriate instead of requiring the author to satisfy one spelling of equivalent mathematics. |
| Study preparation requires an already interpreted finite lattice Hamiltonian. | This can be one checking mode, but not the universal entry to operator, mapping or construction research. Formal expressions and relations must remain usable before a full candidate or finite cutoff exists. Finite matrix checks do not prove abstract or all-size claims. |
| Finite-span solving handles a supplied unknown/basis, while automatic loci and ordering use selected univariate or rational-affine algorithms. | These are scoped methods, not a definition of general operator/symmetry search. A fixed onsite-charge ansatz must not determine the search space; a restricted search failure has only its declared scope. |
| Stabilizer, Majorana and projected-path algorithms require their corresponding structures. | Preserve their mathematical premises. They can serve matching questions, but cannot define general symbolic research or Hamiltonian eligibility. |

The finite tensor/graded representation already uses supplied incidence rather
than lattice-name dispatch. Preserve that property, nonuniform/disordered
coefficients and arbitrary supplied supports. Do not introduce a policy per
lattice, assume translation symmetry, or make commuting/free-fermion structure
a gate.

New probes on the same immutable source show that both Python and Julia accept
the Hermitian identity on an eight-dimensional site and reject the equivalent
nine-dimensional case because of the explicit guard. Julia rejects the local
matrix `A=diag(g,1)` for real `g`, but accepts its Hermiticity identity when
written as `A=((g+1)/2)I+((g-1)/2)Z`. This is a representation obstruction,
not mathematical inability to express that operator. A condition `g^2-1=0`
is refused by the affine-condition interface; that is an algorithm boundary,
not a false condition or model.

The five native and two Python probes are retained in
`generality-native-results.json` and `generality-python-results.json` under the
existing work key. All requests complete with those outcomes; no generality
qualification is claimed. The largest local matrix is nine by nine; no
eigensolve or model call runs.

The next scope review must identify the smallest useful general object/query
interface using existing mathematical facilities. Do not build a new CAS or a
registry of field-specific checkers. Acceptance must exercise the same
operation across coefficient choices, dimensions, equivalent representations
and interaction structures, with meaningful positive/negative results.
Examples are controls for an algorithm, not an input whitelist. An unsolved
question retains its meaning and evidence rather than becoming rejection.

## Scientific criterion and reviewed surface

The scientific chain starts with a complete category verified for its claimed
profile, develops microscopic lattice candidates for the associated TQFT,
and uses finite-size evidence to support, contradict or leave unresolved their
low-energy interpretation. Evidence for another TQFT can also be useful.
Neither global category enumeration nor exact solvability of every proposed
Hamiltonian is a prerequisite. Both exactly solvable constructions and
interacting models with an emergent TQFT remain relevant.

A symbolic calculation earns its place by resolving an actual construction
question, checking a proposed algebraic argument, or justifying a particular
numerical method. Reproducing a finite known spectrum is a kernel control,
not evidence of category-to-Hamiltonian discovery. Useful negative results
count; a prescribed positive construction is not an appropriate acceptance
criterion for an autonomous researcher.

The audit reads the following connected surfaces:

| Surface | Sources and purpose |
| --- | --- |
| Original intent and advertised scope | [ADR 0056](../decisions/0056-julia-backed-symbolic-research.md), [maintained design](../design/symbolic-study.md), [Phase 1 PRD](../design/symbolic-study-prd.md), [Phases 2--4 PRD](../design/symbolic-study-phases-2-4.md), and their qualification/receiving reports. |
| Physical input and exact interchange | [symbolic_input.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/realization/symbolic_input.py), [symbolic.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/backends/symbolic.py), and the existing lattice interpreter/physical-only preparation. |
| Mathematics | `prototype/jl/src/{SymbolicScalars,SymbolicParameters,SymbolicOperators,SymbolicPaulis,SymbolicQuadratics,PauliAlgebra}.jl` and the five native symbolic test suites. |
| Research, tool reuse and claim authority | [symbolic_program.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/realization/symbolic_program.py), the [program manifest](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/integrations/dsh/programs/symbolic-study/program.json), and its [agent instructions](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/.agents/skills/program-symbolic-study/SKILL.md). |
| Existing consumers and overlap | [lattice_program.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/realization/lattice_program.py), [lattice_research.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/realization/lattice_research.py), [research_loop.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/realization/research_loop.py), candidate feedback, and [dense_reference.py](https://github.com/TanTsiChen/autoTQFT/blob/689b1784738ddd1b245621fc6e5fc11f610556d9/prototype/autotqft/realization/dense_reference.py). |

The new probes run on an immutable checkout of the audited source. Primary
papers were checked for effective-Hamiltonian, topological-stability and
exactly solvable construction claims. The canonical category equations and
their numerical/theoretical implementations are outside this audit.

## Findings, ordered by consequence

### S1. P0: some structured requests receive a pass without checking their relations

`symbolic_program.py:465` accepts one shared collection of query fields and
copies `relations` and `unknown` into the problem. The dispatch at
`SymbolicOperators.jl:606` does not consume these fields for `stabilizers`,
`quadratic`, `decompose` or `transform`. Nevertheless, the report at
`symbolic_program.py:520` labels the entire retained structured request as
passed when the selected primary operation succeeds.

Reproduction: use a valid finite Hamiltonian, append the deliberately false
operator relation `{"left": 1, "right": 0}`, and change only the operation
and its required method inputs.

| Operation | Native result | Was the added relation evaluated? |
| --- | --- | --- |
| `check` | `not_an_identity`, nonzero identity residual | Yes; false. |
| `stabilizers` | `complete_stabilizer_spectrum` | No. |
| `quadratic` with valid supplied Majoranas and both parity sectors | `quadratic_mapping_checked` | No. |
| `decompose` with valid exhaustive sectors | `sector_decomposition_checked` | No. |
| `transform` with the identity map | `transformation_checked` | No. |

An actual confined Worker reproduces the end-user defect on a four-dimensional
dimer: `check` reports `failed`, whereas `stabilizers` with the same false
relation reports `passed`. Both requests and results reopen through the public
reader. The algebra did **not** prove `I=0`; the query/report boundary silently
dropped an obligation. Existing positive tests do not protect this boundary.

**Minimal correction:** reject fields that the selected operation will not
evaluate, and bind each reported claim to the subproblem actually evaluated.
Apply this at both the public query and direct native boundary where needed.
The recent `projected_paths` entry already rejects extra relations; it shows
that a local correction is possible without a new schema framework. Do not
retrospectively treat old reports with ignored fields as checked conjunctions.

This is release-critical for advertised structured symbolic checking. It is
not grounds to invalidate separately established spectra, category proofs or
numerical results that do not depend on the omitted propositions.

### S2. P1: a valid numerical artifact breaks symbolic-to-lattice feedback

`symbolic_program.numerical` writes an `eigensystem.npz` at lines 620--622.
The receiving function `lattice_research_resources` calls `raw.decode("utf-8")`
on **every** material at lines 142--145 and assigns a text suffix. A legitimate
binary output therefore cannot cross this receiving boundary.

The audit executes a real confined four-dimensional XXZ decomposition with
sector dimensions `[1, 2, 1]`, then its real complete numerical consumer.
The result is `complete_numerical_spectrum`; public reopening succeeds and
retains `research/0004/eigensystem.npz`. Calling the receiving function raises
`UnicodeDecodeError`. Only the proposal-reopening boundary is replaced by a
matching physical-candidate fixture in this probe; the symbolic execution,
numerical arrays, symbolic reopening and failing receiver are real. This is
a controlled integration reproduction, not a fresh lattice-agent E2E run.

**Minimal correction:** preserve binary resources through the existing
artifact mechanism and expose their typed reference and readable summary.
Do not decode all artifacts as text or drop original attempts to make the
handoff pass. The earlier actual receiving pilot did not run `numerical`, so
it could not establish this path.

### S3. P1: the finite checker's coefficient domain gates the research session

`symbolic_input.prepare_symbolic_input` fixes the coefficient field to
`Q(zeta8)`, and `symbolic.scalar_expression` rejects values outside it.
`symbolic_program.prepare_task:191` performs this conversion before an agent
can write a calculation or develop a tool. It converts the prepared local
operator definitions, including definitions unused in a selected question.

An actual repository control demonstrates the consequence:

| Input | Physical/symbolic preparation outcome |
| --- | --- |
| Built-in Z2 quantum-double example, 2 by 2 | Accepted; finite dimension 256. |
| Built-in Z3 quantum-double example | Rejected by symbolic preparation: `Scalar is outside rational functions over Q(zeta8).` |
| The same Z3 input through `symbolic_program.prepare_task` | Rejected before the research session starts. |

The Z3 clock phase `(-1+i*sqrt(3))/2` is outside this field. No Z3 Hamiltonian
matrix or eigensystem is built in this test. The refusal is mathematically
honest for the selected kernel, but the integration gives it excessive reach.
An optional checker's unsupported coefficient should not prevent otherwise
valid microscopic research. Finite local dimensions and fixed local matrices
are also explicit limits of this representation, not limits on the project's
physical model contract.

**Required correction:** replace the fixed-field premise of the public
research/checking design with general scalar objects and declared assumptions,
using existing mathematical facilities. Keeping an unrestricted model outside
the checker while ordinary algebra remains confined to the same field is
insufficient. Do not implement a growing whitelist of number fields, silently
approximate exact values, or impose a backend encoding on category output.
The generality requirement above also applies to the older Python tool and
pre-candidate research inputs.

### S4. Scientific scope: `projected_paths` is not a complete effective Hamiltonian

The new primitive in `SymbolicPaulis.jl:28` computes a specified ordered path
sum. When the reduced resolvent exists, its meaning is

\[
P V (R V)^{k-1} P,\qquad R=Q(E_0-H_0)^{-1}Q,\quad Q=I-P.
\]

It rejects intermediate returns to `P` and checks denominators encountered on
visited paths. It does not construct the additional folded/normalization
terms of a general effective-Hamiltonian expansion. This distinction follows
from the unitary block-decoupling construction and fourth-order terms in
[Bravyi, DiVincenzo and Loss, Sections 3.1--3.4](https://arxiv.org/abs/1105.0675).

A complete two-level counterexample makes the boundary explicit. Take

\[
H_0=\begin{pmatrix}0&0\\0&1\end{pmatrix},\quad
V=X,\quad P=|0\rangle\langle0|,\quad H(\lambda)=H_0+\lambda V.
\]

The native path results at orders one through four are `0, -P, 0, 0`.
Independent diagonalization gives

\[
E_-(\lambda)=\frac{1-\sqrt{1+4\lambda^2}}2
=-\lambda^2+\lambda^4-2\lambda^6+O(\lambda^8).
\]

Thus the fourth-order path chain is zero while the fourth-order low-energy
coefficient is nonzero. This is **not** a bug in the declared path operation;
the code explicitly excludes the full expansion. Calling it a complete
effective-Hamiltonian solver would be wrong.

A separate two-qubit control leaves an unvisited state at energy `E0` outside
`P`. The finite second-order path sum still completes, while a global inverse
on `Q` does not exist. The native result correctly reports
`global_resolvent_domain: not_established`. Selecting `P`, proving it is the
relevant low-energy space, and supplying isolation/error premises remain
separate tasks.

**Disposition:** retain this as an optional formal algebra primitive where an
actual construction needs virtual-process coefficients. Do not promote more
orders into a full effective theory. A claim that a derived interaction
describes low energy must explain the approximation and its applicability;
numerical screening need not wait for a universal perturbation theorem.

### S5. Design necessity: complete finite spectra have displaced cheaper questions

The stabilizer path first finds independent commuting Pauli generators and
then enumerates all `2^r` characters. It does not expose a first-class
structure-only success result through `stabilizers`. Complete spectra can be
useful, but commutation, signed dependencies, constraint consistency and
selected projected actions do not inherently require this enumeration.

The retained actual research demonstrates the mismatch. A rank-16 reference
asks for 65,536 characters; the full-spectrum attempts include two recorded
2 GiB RSS-limit failures and a structural-budget stop. The eventual question
about virtual processes does not require the entire spectrum. This is an
observed choice-of-question problem, not evidence that larger numerical
allocations or a second scheduler are needed.

Likewise, complete affine ordering of all 75 XYZ-dimer cells and exact
four-/six-site free-fermion spectra are legitimate controls. No retained
experiment establishes that expanding these particular features increases
the lattice proposer's ability to construct two-dimensional TQFT candidates.
Their status should be **qualified specialized methods**, not the scientific
priority list for further autonomous research.

**Minimal correction:** make the requested mathematical question determine
the work. Reuse existing rank/dependency/action primitives when sufficient.
Keep explicit complete-spectrum requests available and honest about their
cost. Defer specialized spectrum/ordering extensions without a consumer.

### S6. Research capability and the separate symbolic role remain partly unproven

The existing lattice research program already provides calculations, finite
operator checks/constraint solving, research records and reusable methods.
The symbolic program adds useful parameter handling and a confined Julia tool
path, but it is primarily an investigator of a **supplied finite Hamiltonian**.
It does not itself implement category-to-microscopic construction discovery.

Earlier episodes report an AI-written conserved-operator tool and reuse from
a dimer to a nonuniform four-site chain. That supports a bounded reuse claim.
It does not establish autonomous discovery of a construction framework,
improved proposal yield, or transfer to a new topological mechanism.

For the recent [actual construction receiving](symbolic-lattice-research-receiving-2026-09-14.md),
the public reopening audit finds 13 symbolic research records: two
calculations, seven checks, one experimental tool, two tool runs and one
findings record. A separate native-path history has three checks and one
findings record. The supplied candidate is a known toric-code Hamiltonian
with noncommuting fields. The research performs useful identities and
parameter analysis, then produces formal path coefficients; it does not use
the quadratic-fermion operation.

Actual lattice proposer feedback reads the association index and selected
supplementary coefficient-comparison fields. It does not read the original
symbolic checks or invoke/reuse the new tool. The candidate remains unchanged
and the phase remains unassessed. The pilot runs no numerical/comparison
episode. These are meaningful integration facts, but no construction
improvement or consequential tool transfer follows from them.

`research_loop` permits the program name in launcher validation but does not
automatically dispatch a symbolic research stage. The recent integration was
explicitly orchestrated. Adding the name to an allowlist is not a connected
autonomous loop, and connecting it automatically before showing utility would
not resolve the scientific gap.

**Disposition:** keep symbolic research optional and callable for a concrete
question. A separate role can be useful for an extended derivation or context
separation, but is not a mandatory stage or an independently justified new
research platform. Existing DSH execution, artifacts, checked claims and
method reuse should remain the owners. Evaluate capability through an actual
unanswered construction question and consequential independent reuse, including
failures and cost, rather than adding more prescribed examples.

## Mathematical assessment of each component

These assessments separate supported mathematics from research utility. Passing
the selected controls does not constitute a formal proof of all implementation
paths.

| Component | What is mathematically established in its declared domain | Scientific use and boundary | Recommendation |
| --- | --- | --- | --- |
| Exact scalar and parameter algebra | Rational functions over the selected exact field, explicit conjugation, affine equalities, and retained inverse exclusions. Branch calculations re-solve original equations. | Useful for coupling conditions and exceptional loci. Nonlinear unresolved branches and physical inequalities are not silently solved. | Retain; fix applicability at the research entry. |
| Finite operator identities | A complete local matrix basis gives exact tensor-operator residuals. Graded embeddings include fermionic parity strings and adjoints. | Checks Hermiticity, commutators, projector/string identities and proposed mappings in a supplied representation. Does not search all representations. | Core optional tool; repair request fidelity first. |
| Finite-span `solve` | Linear or conjugate-linear coefficient constraints, with coefficient nullity separated from distinct operator freedom; scoped parameter branches. | Can seek conserved operators or fit unknown local couplings in a supplied affine ansatz. It is not general nonlinear projector solving, symmetry classification or integrability discovery. | Retain; let the lattice proposer choose the question/ansatz. |
| Affine spectrum ordering | Exhaustive ordered partitions, exact feasibility and crossing conditions within the supported rational-affine problem. | Correct finite parameter study; potentially expensive and unrelated to most construction steps. | Available specialized method; defer expansion without demonstrated need. |
| Pauli stabilizers | Signed dependencies and rank determine allowed characters and their multiplicity; complete character accounting gives a finite spectrum. | Useful for Pauli constraints and code/reference spaces. Neither arbitrary commuting-projector models nor all category realizations reduce to this representation efficiently. | Retain structural primitives; request full spectra explicitly. |
| `transform` | Given a finite map, checks isometry/unitarity, compression, invariance and source correspondence separately. | A valid compression alone does not establish invariant or low-energy dynamics. No map is discovered by the checker. | Retain as a scoped verifier, with all required subclaims explicit. |
| `quadratic` and mode spectra | Checks supplied Majoranas, CAR, adjoints, parity, both sector correspondences and, when requested, complete constant-specialization spectra. | Valid for supplied exact quadratic representations. Generic quartic interactions are not reduced or approximated by this operation. | Keep optional if retained at all; no mainline priority or automatic invocation. |
| `decompose` | Checks conserved charge, complete orthogonal sector maps, invariance and exact Hamiltonian reconstruction. | Valid basis/sector evidence. Current explicit dense matrices limit its computational use. | Retain scoped checking; scalable sector construction and solving stay numerical responsibilities. |
| `projected_paths` | Complete specified formal paths, signed Pauli reduction and visited denominators. | Potentially useful induced-interaction calculation; not full perturbation theory or proof of a TQFT. | Experimental construction support with the S4 boundary. |
| Generated Julia tools and frozen reuse | Retains source, tests, dependencies, context and execution evidence; generated tools cannot certify themselves. | Provides infrastructure for learning a method. Self-tests, hashes and retention do not prove mathematical validity or improved research ability. | Reuse the existing host; assess actual transfer before expanding machinery. |

For commuting independent Pauli generators `g1,...,gr`, a joint projector is
`2^(-r) product_j (I+s_j g_j)`. Independence and the vanishing trace of every
nonidentity Pauli imply rank `2^(n-r)`. This explains the character counting;
it does not characterize excitations or topological order. For example,
`H=-Z1 Z2` has two ground states and a finite gap, but a local `Z1`
distinguishes those states. The finite count alone is insufficient evidence
for topological degeneracy.

The finite boson distinction is also real mathematics: a truncated oscillator
has `[a,a†]=I-d|d-1><d-1|`, not the infinite canonical commutator. A checker
must use the actual declared representation. Whether a cutoff or fixed-particle
sector is physically adequate belongs to proposal/numerical analysis, not a
new blanket stability requirement in the lattice contract.

## What quadratic fermions do, and what this implementation does not do

The operation receives `gamma_a`, a parity operator, matrices `A` and shifts.
It checks the proposed formula
`H = shift + (i/4) sum_ab A_ab gamma_a gamma_b` on the stated parity sectors.
It is a **mapping verifier**, not a transformation that turns an arbitrary
interacting Hamiltonian into a quadratic one. A generic added four-Majorana
interaction fails this correspondence. No mean-field approximation,
interaction integration, parton construction or automatic mapping discovery
is supplied by this method.

An interacting microscopic spin system can sometimes admit a useful fermionic
representation, but the physical map and its constraints must be established.
For example, Kitaev's honeycomb construction introduces an enlarged Majorana
space, local physical constraints and gauge sectors before obtaining quadratic
fermion dynamics. Those steps matter: the present two-parity-sector checker
does not implement that whole construction or its physical projection.
[Kitaev, Sections 2.1--2.3](https://arxiv.org/abs/cond-mat/0506438)

Consequently, neither "this is a general interacting-model tool" nor "fermion
methods have no relevance to anyon physics" is an acceptable conclusion.
The relevant design question is whether checking a supplied quadratic map
resolves a current lattice-construction obstacle. The reviewed pilot supplies
no such evidence. Its dedicated spectrum extensions can be deferred without
restricting the rest of the scientific chain.

## Construction and phase claims need more than solvability diagnostics

Quantum-double and string-net constructions organize degrees of freedom,
local interactions and excitation/string data using specific algebraic input.
Checking a supplied finite Hamiltonian is a different capability from finding
that organization. In particular, Levin--Wen string-net constructions use
consistent fusion/recoupling data and appropriate physical conditions; their
doubled phases do not provide a universal recipe for every target category.
[Levin and Wen](https://arxiv.org/abs/cond-mat/0404617)

The current finite matrix language can check selected local consequences of a
proposed construction, subject to its coefficient and size limits. There is no
demonstrated autonomous mechanism here for deriving quantum-double/Levin--Wen
frameworks, much less going beyond them. That is a research-capability goal,
not a missing menu of model-name constructors to hard-code.

Likewise, commutation, exact finite degeneracy and a formal perturbative
coefficient are not stability premises by themselves. The applicable
commuting-projector stability theorem assumes topological-order conditions
and restrictions on perturbations. Those premises need their own support
before that theorem can be invoked; the theorem is not an admission condition
for all general Hamiltonians.
[Bravyi, Hastings and Michalakis, Sections 1--2](https://arxiv.org/abs/1001.0344)

Failure of a selected solvability method should therefore return a scoped
negative or unavailable result. It neither rejects an otherwise valid lattice
candidate nor chooses its low-energy category. Numerical study and separate
target-aware comparison retain their own work and evidence boundaries.

## Minimal design direction and execution order

1. **Repair S1 before relying on structured symbolic pass labels.** Reuse the
   present query/check owners. Include omitted-obligation controls for every
   advertised operation, and retain the narrower meaning of old evidence.
2. **Repair S2 and replace the narrow research/checking premise (S3).** Review
   the smallest useful general object/query interface before migrating retained
   methods. Test a real numerical artifact roundtrip and working operations
   across scalar domains, dimensions and equivalent representations. A generic
   wrapper around the old restrictions is insufficient. Unsupported checks
   still leave ordinary research and numerical routes available; no new
   lattice-contract fields are needed.
3. **Narrow the active research scope.** Prefer existing algebra, constraint,
   transformation and reuse facilities. Keep full spectral ordering,
   quadratic spectra and the dedicated symbolic role optional. Do not build
   a second numerical solver, scheduler or large symbolic framework.
4. **Choose an unanswered construction question.** Let the lattice proposer
   develop the physical mechanism and request a calculation when it helps.
   Verify its actual mathematical claim, including useful refutations. Extend
   a kernel only when existing tools demonstrably obstruct that question.
5. **Assess consequential reuse.** A later independent inquiry should retrieve,
   apply, modify or reject the retained method for a reason. Compare against
   the existing tool baseline under matched allowed information where causal
   improvement is claimed. Report construction progress, avoided mistakes,
   valid candidates/negative conclusions and total cost. More notes or
   available tools alone are not self-improvement.

The lattice proposer owns research decisions and candidate revisions. A
symbolic worker performs selected derivations with a declared context.
Independent checkers own the propositions they actually check. Numerical
agents own executable study planning, eigensolving, convergence and physical
data analysis. Target-aware research history cannot be imported into a blind
numerical context merely by stripping its title. The existing context/import
restrictions are useful and should survive any simplification.

## New validation and retained evidence

Persistent work key: `symbolic-science-audit-t19q33cj`. It retains the immutable
source, audit scripts, native requests/results, actual Worker task/run, test
logs and a read-only reopening summary. Runtime configuration stays local and
is excluded from this report and repository changes.

| Control | Result |
| --- | --- |
| Native operator suite | 113 assertions pass. |
| Native parameter suite | 505 assertions pass. |
| Native quadratic suite, explicit full four-/six-site scope | 282 assertions pass. |
| Native sector suite | 38 assertions pass. |
| Native stabilizer/path suite | 659 assertions pass, including the 173 new path controls. |
| New native probes | Ten requests reproduce ignored relations, all four two-level path orders and the unvisited resonance boundary. |
| New Python/Worker probes | Existing Z2/Z3 preparation, false-relation reports, real decomposition/numerical production, binary receiving failure and an independent exact two-level series. |
| Existing Python symbolic suites | 33 tests pass in 443.56 s, including actual confined execution and retained evidence controls. |
| Read-only original research reopening | 13 original symbolic records and four native-path records reopen; all original attempts remain visible. |

The native total is **1,597 assertions**; the 48-assertion default quadratic
probe was also run but is not counted twice. The largest allocated finite
Hamiltonian in these native controls has dimension 256. Larger dimension
descriptors in refusal tests are not allocated matrices. Execution uses
per-process single-thread settings and independent persistent write roots.

The new actual Worker algebra calls on the dimer take approximately 32--37
seconds each with sampled peak RSS near 1.1 GB. The native algebra observations
are only part of that time. These measurements show meaningful fixed startup
cost, not a universal complexity bound or a Julia-versus-Python benchmark.
No matched performance study justifies a default replacement of existing
constant-domain consumers, consistent with ADR 0056's original caveat.

No new LLM session, target-category discovery, numerical phase assessment,
full-chain E2E or publication is claimed by this audit. The older actual
research reports and reopened records are used at their stated scope, not
represented as freshly reproduced agent experiments. Existing green tests
and the newly reproduced defects coexist: the tests validate selected
mathematics, while the new counterexamples expose uncovered interface and
scope problems.

Concurrent theory and numerical worktrees remain independent. This review
does not import their later commits or uncommitted work and does not block
their development on the symbolic findings.
