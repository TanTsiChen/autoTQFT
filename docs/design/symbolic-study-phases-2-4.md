# Symbolic research Phases 2--4

This historical PRD records the continuation of the finite
[Phase 1 program](symbolic-study-prd.md). Its implementation requirements and
acceptance fixtures explain the original qualification, not the current work
order. The [general mathematical-tool design](symbolic-study.md) supersedes
this feature roadmap. Completed research records retain their original meaning
under [ADR 0056](../decisions/0056-julia-backed-symbolic-research.md).

The objective is to make the same research program useful beyond its first
commuting pilot: reason across parameter loci, check finite fermionic
reductions, and transfer reusable tools and checked decompositions to another
model and a numerical consumer. No model-name dispatch, alternate agent host,
general plugin framework or new category verifier is required.

**On this page**

- [Phase 2: parameter loci and spectral ordering](#phase-2-parameter-loci-and-spectral-ordering)
- [Phase 3: checked quadratic-fermion reductions](#phase-3-checked-quadratic-fermion-reductions)
- [Phase 4: cross-model research and numerical consumption](#phase-4-cross-model-research-and-numerical-consumption)
- [Delivery, validation and maintenance](#delivery-validation-and-maintenance)

<details>
<summary>All sections</summary>

- [Phase 2: parameter loci and spectral ordering](#phase-2-parameter-loci-and-spectral-ordering)
  - [P2.1 - Affine parameter constraints and their intersections](#p21---affine-parameter-constraints-and-their-intersections)
  - [P2.2 - Complete ordering of a finite affine spectrum](#p22---complete-ordering-of-a-finite-affine-spectrum)
  - [P2.3 - Research-interface and persistence qualification](#p23---research-interface-and-persistence-qualification)
- [Phase 3: checked quadratic-fermion reductions](#phase-3-checked-quadratic-fermion-reductions)
  - [P3.1 - Check the complete finite representation and mapping](#p31---check-the-complete-finite-representation-and-mapping)
  - [P3.2 - Complete spectra, parity and zero modes](#p32---complete-spectra-parity-and-zero-modes)
  - [P3.3 - Qualify exact algebra and execution cost](#p33---qualify-exact-algebra-and-execution-cost)
- [Phase 4: cross-model research and numerical consumption](#phase-4-cross-model-research-and-numerical-consumption)
  - [P4.1 - Complete checked sector decomposition](#p41---complete-checked-sector-decomposition)
  - [P4.2 - One public numerical consumer of the checked decomposition](#p42---one-public-numerical-consumer-of-the-checked-decomposition)
  - [P4.3 - Actual AI-written tool transfer](#p43---actual-ai-written-tool-transfer)
- [Delivery, validation and maintenance](#delivery-validation-and-maintenance)

</details>

## Phase 2: parameter loci and spectral ordering

### P2.1 - Affine parameter constraints and their intersections

Accept exact rational affine equalities in the real parameter coordinates,
alongside existing constant specializations and nonzero restrictions. Reduce
equalities by exact linear algebra, retain their original equations, and
substitute the resulting parameterization in every operator and input
restriction. Complex parameters use their declared real/imaginary coordinates.
An inconsistent domain is an empty input domain, never an operator theorem.

Automatic finite-span analysis investigates affine exceptional factors in
pivots, including intersections. A branch consists of explicit zero/nonzero
conditions and a complete solution of the original problem on that locus.
Partition the input domain without overlaps; retain unresolved nonlinear
exceptional loci and a complete account of investigated/pending work. Divisions
introduced by the solver must not become unreported assumptions. Original
inverse exclusions remain exclusions even after cancellation.

**Acceptance:** `diag(g,h)` has nullity zero off the axes, one on either
punctured axis, and two at their intersection. Test an affine translated and
linearly mixed version, a redundant equation, an excluded axis, an inconsistent
domain, and a nonlinear exceptional factor that remains unresolved. Compare
all returned directions and dimensions against direct original equations.

### P2.2 - Complete ordering of a finite affine spectrum

For a completely accounted finite spectrum whose energies are rational affine
forms, support coupled ordering under affine parameter conditions. Return
feasible branches with ordered coincident-energy groups, each group's full
multiplicity, ground energy/dimension, and the gap above the entire ground
space. Include all crossing surfaces and their intersections. Supply exact
feasibility witnesses and checked conditions; witnesses alone do not establish
the branch cover. Infeasible ordering cells are excluded by exact arithmetic.

Keep the existing Cartesian-multiplicity method as a qualified fast path.
Ordering is separately budgeted: exhaustion preserves the established full
spectrum and marks ordering coverage incomplete. Nonaffine ordering remains
explicitly unsupported or unresolved; floating samples never decide a cell.

**Acceptance:** use the anisotropic Heisenberg dimer
`H = Jx XX + Jy YY + Jz ZZ`, with all three couplings real. The literal Bell
vectors give all four energies:

```text
Phi+ :  Jx - Jy + Jz       Phi- : -Jx + Jy + Jz
Psi+ :  Jx + Jy - Jz       Psi- : -Jx - Jy - Jz
```

The signed Pauli dependency `(XX)(YY)(ZZ)=-I` fixes the allowed labels.
The energy map is an isomorphism from the three couplings to four energies
with zero sum. Consequently every ordered set partition of four distinct
labels is realizable: 24 strict orders, 36 orders with three groups, 14 with
two groups, and one complete coincidence, for 75 cells. This is an independent
complete denominator for the ordering oracle. Check all cells and every
energy group against the four literal Bell projectors, including the origin,
isotropic singlet/triplet lines and all ground-state crossing faces. Also
test a spectrum with impossible orders, a nonzero common shift, and affine
domain restrictions; redundant energy expressions must aggregate multiplicity.

### P2.3 - Research-interface and persistence qualification

Expose these operations through the existing structured check interface.
Retain equations, branch conditions, feasibility/coverage accounting and
resource outcomes with the original request. Reading a completed check never
executes algebra. Exercise a prepared physical-only study through the actual
worker; verify that changed assumptions or a stale check cannot qualify a new
claim. Existing univariate, toric Cartesian and constant-coefficient regressions
must continue to pass. Measure complete calls, not only elimination time.

## Phase 3: checked quadratic-fermion reductions

### P3.1 - Check the complete finite representation and mapping

Accept supplied finite Majorana operators, a real antisymmetric coefficient
matrix, scalar shift, and any parity-sector claims. Check every CAR relation,
actual adjoints, the parity convention and the Hamiltonian correspondence on
the claimed subspace. A correct quadratic formula with the wrong periodic
boundary or omitted parity sector fails correspondence. Full-space coverage
requires all claimed sectors to be orthogonal, invariant and exhaustive.

The convention is
`H = constant + (i/4) sum_ab A_ab gamma_a gamma_b`, with
`{gamma_a,gamma_b}=2 delta_ab I` and
`P=(-i)^N gamma_0 ... gamma_(2N-1)`. Stated conventions travel with the result.
The kernel checks supplied operators; it does not infer a mapping from a model
name. Symbolic mapping identities are checked on their declared coupling domain.

### P3.2 - Complete spectra, parity and zero modes

For exact constant specializations, derive all nonnegative single-particle
energies from the real antisymmetric matrix and reconstruct the entire finite
many-body spectrum, with multiplicities and any parity restriction. Account
for the canonical-mode vacuum parity, including its change at a zero mode.
Zero modes preserve state count and cannot be discarded as numerical noise.

Support the resulting real algebraic energies through a closed exact output
representation: defining integer polynomial and unambiguous real-root
selection, or an equivalent qualified exact encoding. Parameter-dependent
mapping validity and exact spectra at specializations remain separate claims.
No floating eigenvalue or unproved radical branch becomes an exact value.
Report all `2^N` states, or both parity sectors totaling that dimension.

**Acceptance:** the periodic transverse-field Ising ring
`H=-J sum_j X_j X_(j+1)-h sum_j Z_j`. With
`gamma_(2j)=(prod_(k<j) Z_k) X_j` and
`gamma_(2j+1)=(prod_(k<j) Z_k) Y_j`, interior couplings are
`i J gamma_(2j+1) gamma_(2j+2)`, onsite couplings are
`i h gamma_(2j) gamma_(2j+1)`, and the boundary term is
`-i J P gamma_(2N-1) gamma_0`. Thus its sign depends on parity.

Check the mapping symbolically and all matrix actions for four and six sites.
An independent occupation-bit construction of the spin Hamiltonian supplies
complete characteristic polynomials and parity-sector dimensions. Compare
complete exact spectra at `(J,h)=(1,2),(1,1),(1,0),(0,1),(0,0),(-1,1)`.
These cases include nontrivial algebraic energies, a zero mode, decoupled
limits, the completely degenerate Hamiltonian and changed signs. Verify a
relabeling with odd Majorana orientation, which changes the vacuum-parity
bookkeeping but not the properly reconstructed physical spectrum.

Deliberate defects remove the Jordan--Wigner string, reverse the boundary sign,
omit a sector, double-count a zero mode, or supply a non-skew matrix. Each must
be rejected at its actual boundary. Add a quartic perturbation: a failed
quadratic correspondence limits this method, not global solvability.

### P3.3 - Qualify exact algebra and execution cost

Use the existing Nemo installation where its exact algebraic-number operations
support the selected calculation. New algebraic output readers must reject
ambiguous roots and malformed polynomials without evaluating formula strings.
Qualify progress around characteristic-polynomial/root operations and full
Fock enumeration, including fake failures, before real known-long runs.
Compare complete results to the independent finite matrices; engine/language
names do not establish independence. Keep all output and execution budgets
explicit and record cold startup, algebra, enumeration and retained sizes.

## Phase 4: cross-model research and numerical consumption

### P4.1 - Complete checked sector decomposition

A research tool may propose a conserved charge and a list of finite sector
maps. Separately check charge conservation, map orthonormality, mutual
orthogonality, the sum of projectors being identity, and zero leakage from
every sector. Compute or check each compressed Hamiltonian. Return the complete
decomposition and its conditions; one valid invariant block does not establish
coverage of the physical Hilbert space.

**Acceptance:** a number-conserving spin chain has
`Q=sum_j Z_j`. Its magnetization sectors have dimensions `binomial(N,k)`.
The elementary selection rule
`(q_a-q_b) H_ab = [Q,H]_ab = 0` forces all cross-sector entries to vanish.
For two- and four-site XXZ models, compare every block and reconstruct the
entire original operator. An omitted block, repeated block, wrong basis order
or transverse-field perturbation must invalidate the corresponding claim.

### P4.2 - One public numerical consumer of the checked decomposition

Connect the retained exact decomposition to the existing complete-spectrum
numerical consumer through a public handoff. Bind the physical model,
specialization, basis, maps and check; revalidate bytes before use. The consumer
diagonalizes every block and reconstructs eigenvectors in the original basis,
then applies its ordinary residual, orthonormality and complete-dimension
checks to that full eigensystem. Compare the entire numerical output proposition
to the unreduced consumer, allowing equivalent degenerate eigenspace bases.

No silent fallback hides a rejected or stale decomposition. Exact mathematical
checking and numerical quality remain separate results. Target-aware research
history cannot enter a physical-only numerical study through a decomposition;
only an explicitly qualified physical-only handoff enters that path. Do not
install generated tools in the numerical worker or import their comments,
descriptions and tests as numerical context. Preserve existing blind numerical
inputs and completed archives; any optional new input has explicit semantics.

### P4.3 - Actual AI-written tool transfer

Run actual physical-only research episodes with the selected local Codex
provider/model configuration. An agent develops a tool that proposes conserved
charges and sector maps for the supplied finite model, tests it, invokes it
and obtains separate exact checks. Freeze one useful version. A fresh session
uses that exact version on a different Hamiltonian and geometry: the dimer
followed by a nonuniform four-site XXZ chain. Rewriting source under the same
version, returning a reference fixture instead of inspecting the input, or
only replaying a mock agent does not satisfy transfer.

The second episode submits the complete decomposition to the numerical
consumer. Retain source/dependency identity, actual inputs and outputs,
separate checks, full spectrum and failures. Present an explicit broken-symmetry
control to the frozen tool and preserve the exact checker rejection or the
tool's honest applicability refusal. A self-authored success marker has no
authority. Demonstrate an unrelated prior version remains readable without
running it or binding it to today's code.

## Delivery, validation and maintenance

P2.1--P4.3 are all required for this continuation. The phase labels describe
dependency order within this optional method increment. They are not universal
prerequisites for a lattice candidate or numerical study. Implementation and focused qualification
proceed Phase 2, then Phase 3, then Phase 4; actual tool transfer follows the
qualified interfaces. Keep useful completed increments while later work is
open. A single dated qualification report maps every requirement to its
complete evidence and measured costs, and states any remaining limitations.

Extend the current scalar/operator/stabilizer owners and research writer.
Create a mathematical module only for a cohesive operation used by the actual
consumers. For example affine feasibility can serve both parameter-locus
analysis and spectral ordering. Do not add a registry, envelope or separate
framework for each requirement or fixture. New executable sources enter the
lifecycle inventory. Runtime or worker changes run their affected integration
and context controls; numerical changes run the existing complete-spectrum
regressions and historical no-execution readers.

Retain all Phase 1 positive physics fixtures and selected baseline comparisons.
Test complete mathematical objects, not pretty-printing or pivot choices.
Confinement, tampering, stale versions, exact budgets and observer-failure
controls apply to new operations. Run the ordinary G0/G1 gate on the final
frozen source. Follow repository memory, observability and durable-execution
rules for known-long computations and actual episodes. Optimizations need a
matched complete workload; neither Linux confinement nor a runtime speedup is
implied by these phases. General integrability, arbitrary-size theorems,
thermodynamic phases and category realization remain separate propositions.
