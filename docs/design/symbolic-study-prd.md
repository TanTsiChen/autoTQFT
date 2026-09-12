# Symbolic-study product requirements

**Status:** detailed Phase 1 requirements for implementation review, 2026-09-11,
under the accepted [Julia backend decision](../decisions/0056-julia-backed-symbolic-research.md).
These requirements and test specifications do not claim an implemented program
or a qualified Julia backend.

This PRD owns observable behavior, requirement-to-test correspondence and the
finite acceptance fixtures. The [design and implementation plan](symbolic-study.md)
owns scientific boundaries and work units; the
[roadmap](../ROADMAP.md#symbolic-research-phase-1) owns scheduling, and
[status](../../STATUS.md) owns delivered capabilities. Requirement IDs are
review aids, not a new registry, schema or execution framework.

## 1. Product objective

A researcher supplies a finite Hamiltonian and algebraic questions. An LLM can
inspect the definition, perform symbolic research, develop and reuse an
experimental Julia tool, and obtain separately checked claims with explicit
assumptions. The researcher can reopen the exact subject, calculation and
check without reconstructing a conversation or trusting generated code.

Maintainability is an acceptance condition: a reviewer must be able to follow
one request through physical interpretation, Julia computation, separate
checking and retained evidence through the existing owners. Physics examples
exercise general operations; production code must not dispatch on names such
as XXZ or toric code to supply their expected answers.

The primary users are the research agent authoring calculations, the human
reviewer inspecting claims, and the maintainer extending a scientific kernel.
No new UI, general plugin marketplace, scheduler or theorem-prover integration
is required for Phase 1.

## 2. User journeys and observable outcomes

The agent may begin with a commutator, a proposed transformation or an
exploratory calculation. It can retain an unsuccessful approach and move to
another question. There is no mandatory sequence of algebraic tests governing
every Hamiltonian.

A useful complete journey is: inspect a prepared model, formulate a declared
operator span, author a tool that proposes conserved operators, obtain exact
checks, retain the tool, and reuse its selected version in a fresh session.
A second journey asks for finite commuting-Pauli solvability and receives a
complete character parameterization plus any justified spectral conclusions.

Every returned result keeps three questions separate:

| Question | Observable answer |
| --- | --- |
| Did the computation run? | Completion, unavailable capability, exhausted resource, or execution failure, with the responsible stage. |
| What was established? | Exact checked proposition, condition-qualified proposition, exact counterexample, unresolved question, or unverified research. |
| What was covered? | Exact finite denominator or parameter domain, investigated branches, excluded denominator zeros and any unresolved remainder. |

These are semantic obligations for existing results and research records, not
a requirement for three new status envelopes. A successful process exit is
not a positive mathematical result. Conversely, a counterexample to a proposed
relation is a successful scientific calculation.

The minimum user-visible operations are below. These are capabilities, not a
requirement for one new endpoint or class per row; compose existing authoring,
research and checking verbs where their contracts already fit.

| Operation | Required input | Useful returned result |
| --- | --- | --- |
| Inspect | Prepared subject or retained research reference | Physical definition, assumptions, conventions, available capabilities and explicit limits. |
| Calculate | Julia source, selected input/dependency versions, output declarations and budget | Retained code, outputs, diagnostics and execution outcome; no automatic checked claim. |
| Check a relation | Exact operator expressions, relation and parameter conditions | Scoped result, defined-basis residual and any unresolved conditions. |
| Solve within a span | Declared basis, coefficient domain and linear relations | Complete scoped solution spaces, branch conditions, coefficient/operator freedom and residual checks. |
| Check a transformation | Supplied map, source/target spaces and claimed transformed operator | Isometry/unitarity, compression and invariance results reported separately. |
| Analyze stabilizers | Supplied qubit Hamiltonian and coupling conditions | Complete generators, dependencies, characters, energies and only justified spectral conclusions. |
| Retain or run a tool | Source/interface/dependencies for retention; exact version and new inputs for execution | Immutable version reference or a new bound experimental execution record. |
| Freeze findings | Scoped claims or research notes with their actual source/check references | Reopenable findings preserving checked, conjectural, negative and unresolved parts. |

Reuse the same subject, assumption and artifact bindings across these
operations. Large results stay in retained artifacts with a complete readable
view available; a compact model-facing summary must never silently turn a
complete result into a top-k scientific output.

## 3. Itemized requirements

All R01--R12 are Phase 1 requirements. Each names observable acceptance;
implementation details may change while those propositions remain unchanged.
Tests F1--F5 are defined in Section 4, C1--C5 in Section 5, and E1--E2 in
Section 6. Supported positive fixtures must complete exactly: returning
unresolved is not a way to pass their acceptance tests. Nonresults are the
expected outcomes only in the specifically declared negative/capability controls.

### R01 - Prepare and inspect one exact physical subject

Accept a released `lattice-model@v2` input and a separate symbolic selection.
Expose geometry, ordered local bases, finite dimensions, term occurrences,
parameter bindings and conventions. Use the public lattice interpreter for
geometry and ordered terms; the study specification cannot silently alter the
model's local matrices or boundary incidence. Bind an anchor substitution to
the supplied concrete physical operator.

**Acceptance:** F1, F2 and F5 compare all matrix entries or all basis-vector
actions at the stated specializations. Translated patterns and explicit term
records give the same operator. A changed winding, omitted boundary occurrence
or duplicated contribution changes that comparison. In F1, `H(g)` and `H(-g)`
have equal spectra but different actions for `g != 0`; spectrum matching alone
must not pass physical correspondence.

### R02 - Preserve exact scalar domains and parameter conditions

Declare real/complex parameters and exact coefficient domains. The required
pilot domain includes rational functions of real parameters and the fixed
algebraic constants needed by the local matrices, including `i` and `sqrt(2)`
with their stated embeddings. Retain original denominator restrictions even
after cancellation. Implement explicit specialization and the complete simple
branches required by F1 and F5. General algebraic stratification and arbitrary
transcendental zero decisions are not Phase 1 prerequisites.

Use a permitted structured expression grammar for interchange, with separate
readable formulas. Preserve exact values across Python/Julia conversion;
reject malformed domains, undeclared symbols and zero denominators. Do not
load formulas using unrestricted string evaluation or object deserialization.

**Acceptance:** F1 covers `g = 0`, `g = 1`, `g = -1` and their complement.
The simpler `diag(g, 0)` control has nullity two at zero and one elsewhere.
`g/g` is one only on its original `g != 0` domain. Conjugation sends `i*g` to
`-i*g` for real `g`; F2 checks genuinely complex coefficients. F3 preserves
`sqrt(2)` exactly. Unsupported expressions and an injected indeterminate zero
test retain nonresults, never false equality or inequality.

### R03 - Check finite operator relations with usable residuals

Support ordered multiplication, sums, scalar multiplication, adjoints,
commutators, anticommutators and substitution in the explicit finite tensor
representation. Respect fermionic grading and reverse product order under
adjoints. Package-level species assumptions cannot replace the supplied
physical conventions.

For each relation return its exact residual in a defined basis and the
conditions under which it vanishes. Distinguish a domain identity from a
relation that fails at a supplied parameter point. A nonzero polynomial
residual is not an assertion that it is nonzero at every parameter value.

**Acceptance:** F1 checks continuous-symmetry generators, F2 checks all two-mode
CAR and particle-number/parity relations, and F3 rejects an invalid finite CCR.
Corrupt one sign or adjoint order and require a reconstructible nonzero
residual. Check a supplied Hamiltonian's Hermiticity by its actual adjoint;
an abstract Hermitian annotation cannot make a failed matrix identity pass.

### R04 - Solve for conserved operators within a declared span

Accept a finite ordered span and explicit real or complex unknown coefficients.
Return the complete solution of the stated linear relations within that span,
including a particular solution for affine problems, coefficient nullity,
distinct operator dimension and checked solution directions. Zero and duplicate
basis operators are allowed and must be accounted for. State the scope when
no solution exists; it is not an all-operator nonexistence claim.

Record pivot conditions and solve exceptional branches against the original
relations. Compare solution spaces as spaces of operators, so different valid
basis choices do not cause failures from vector order or normalization alone.

**Acceptance:** F1 has the exact branch dimensions and spaces below. Adding
`2*(Z1+Z2)` and the zero operator increases coefficient freedom by two without
changing any operator solution space. A supplied direction must replay against
the original commutator. An affine control `[Z,Q] = I` has no finite solution
by the trace identity; `[Z,Q] = 2*i*Y` in `span{X,Z}` has the family `X+a*Z`.
With `Q` in the complex span of `X`, the constraint `Q^dagger=-Q` gives the
real line `i*a*X`; restricting its coefficient to be real gives only zero.
Conjugation constraints must therefore retain their actual real-linear scope,
not be misreported as a complex-linear solution space.

### R05 - Distinguish conjugation, compression and invariant reduction

Accept an explicit finite map and its source/target bases. For unitary claims,
check both adjoint inverse identities and the proposed transformed Hamiltonian.
For isometries, check `V^dagger V = I` and the supplied compression. An invariant
reduction additionally checks `H V = V H_reduced`. A proper invariant subspace
does not by itself account for the rest of the spectrum.

**Acceptance:** F1 checks `I tensor Z` conjugation. F4 exhibits a correct
compression that is not invariant. A nonunitary scaling map fails the unitary
check even if a separately computed similarity transform preserves eigenvalues.
An unsupported antiunitary or infinite-dimensional claim returns its actual
capability limitation.

### R06 - Account for the complete commuting-Pauli problem

Check qubit representation, Hermiticity, commutation, independent generators,
exact phases and reconstruction of every term. Return all dependencies, all
generator characters and their exact joint-eigenspace multiplicities. Identity
terms shift energies and do not increase generator rank. Signed dependencies
constrain term eigenvalues; they do not make an otherwise valid Hamiltonian
invalid.

**Acceptance:** F1's Bell-state control detects the negative Pauli dependency.
F5's full symbolic generator family gives rank six, 64 characters, multiplicity
four per character and a dimension sum of 256, derived from the supplied input.
Reordering generators or using a redundant generating description of the same
Hamiltonian leaves its physical result unchanged. For a noncommuting
perturbation, the method reports its limitation without claiming that the
Hamiltonian is unsolvable.

### R07 - Qualify energies, ground spaces and gaps by coupling conditions

Return energies from the complete character representation. Aggregate equal
energies with multiplicities at the selected assumptions or specialization.
Derive a ground-state energy, ground-space dimension or gap only after complete
minimization on that asserted domain. Define the finite gap above the full
ground eigenspace; if no excited level exists, report its absence explicitly.

**Acceptance:** F5 gives the complete symbolic energy representation, the stated
specialized histograms, and the complete uniform-coupling branches. Dropping
zero-coupling terms must preserve the full Hilbert space. An unresolved ordering
on a more general domain leaves the ordering claim unresolved while retaining
the established character parameterization. No numerical fit or tolerance
decides symbolic degeneracy.

### R08 - Execute experimental Julia in isolation

Run supplied research code through a qualified confined executor with explicit
inputs, outputs, dependencies and budgets. Keep private data, host source and
retained evidence outside its writable scope. Deny network and undeclared
child execution. Bind package loading and compilation/cache behavior to the
prepared runtime. Missing confinement cannot fall back to ordinary execution.

**Acceptance:** C1 proves allowed calculations work and prohibited accesses fail
at the process boundary. A syntax error, thrown exception, malformed output and
resource exhaustion each produce a retained execution outcome. A program that
prints a forged positive verdict gains no checking authority. No fake sandbox
or mocked launch substitutes for the actual Julia confinement test.

### R09 - Retain and reuse immutable experimental tools

A tool version contains source, input/output interface, selected dependencies,
context provenance and development tests through the existing research writer.
An invocation selects exact versions and inputs. An agent may select and reuse
those versions automatically within its prepared resources; a mutable alias
cannot silently select newer source. Revision creates a successor. Reopening a
record does not execute its code.

**Acceptance:** C2 covers source/dependency alteration and version selection.
E1 develops and reuses an actual LLM-authored tool in a fresh compatible session.
Self-authored tests remain development evidence. Importing a tool cannot install
it as a host plugin or promote it into a trusted checker.

### R10 - Preserve the prepared context mode across tool reuse

Physical-only sessions receive the Hamiltonian, algebraic questions and allowed
physical-only history. Target-aware sessions additionally receive explicitly
selected category/construction context. Freeze the mode at preparation and
check provenance through imported descriptions, source, comments, tests,
outputs and dependencies. Reuse cannot upgrade a session to target-aware.

**Acceptance:** C3 tests both prepared modes through the actual model-visible
resource/tool surface, including indirect imports. Target-aware materials
remain accessible in their intended mode and are refused in physical-only
mode. This boundary excludes supplied target information; it does not erase
model pretraining or prevent recognition of a familiar physical Hamiltonian.
The existing blind numerical role gains neither code execution nor target data.

### R11 - Freeze research and bind separate checks to exact claims

Retain conjectures, checked subclaims, counterexamples, failed approaches and
unresolved questions without collapsing them into one success flag. A check
binds the exact physical subject, assumptions and claim version. Revisions
preserve the original record and require fresh checks where the subject changes.
Readers validate retained bindings without rerunning algebra or generated code.

**Acceptance:** C4 rejects altered outputs, substituted subjects and stale
checks. E1 and E2 retain model-authored findings and separately produced checks.
An unsuccessful exploration can freeze an honest research record; it cannot
satisfy the positive pilot milestone by doing so. No finding creates category,
novelty, phase, database-release or writer authority.

### R12 - Make cost and failure visible without changing mathematics

Expose declared time, memory, expression/product and character/branch budgets
as applicable. Report entry and return/failure for expensive transitions,
completed/total for finite loops, available internal algebra movement, and
input/output sizes and elapsed time. Preserve incomplete denominators on a
resource stop. Do not invent a percentage or ETA for opaque phases.

**Acceptance:** C5 checks finite progress, fake failure and observer failure.
Scientific outputs with observation enabled, disabled and failing must agree.
Measure cold startup/compilation separately from prepared-runtime execution,
and include conversion, separate checking and retention in complete-path cost.
Known-long work follows the existing durable-execution policy; this PRD does
not introduce a supervisor or partial algebra/compiler resume.

## 4. Physics fixtures and exact acceptance oracles

Use a small reusable set of fixtures. Each has an elementary derivation, a
complete small-matrix control and a deliberate defect that the test must catch.
These finite derivations define the expected results; fixture names never
select a production algorithm. Unless stated otherwise, `X,Y,Z` are Pauli
matrices, not spin matrices divided by two, and basis states are ordered
lexicographically with the first tensor factor most significant.

### F1 - XXZ dimer: continuous symmetry and symmetry enhancement

Take two qubits and real `g`:

```text
H(g) = Z1 Z2 + g (X1 X2 + Y1 Y2)
Q = a X1 + b Y1 + c Z1 + d X2 + e Y2 + f Z2
```

Direct Pauli multiplication reduces `[H,Q]=0` to the complete constraints

```text
a - g d = 0;  d - g a = 0
b - g e = 0;  e - g b = 0
g (c - f) = 0
```

Consequently the complete one-site conserved-operator spaces are:

| Real parameter branch | Operator basis | Dimension |
| --- | --- | --- |
| `g` outside `{0,1,-1}` | `Z1+Z2` | 1 |
| `g = 0` | `Z1, Z2` | 2 |
| `g = 1` | `X1+X2, Y1+Y2, Z1+Z2` | 3 |
| `g = -1` | `X1-X2, Y1-Y2, Z1+Z2` | 3 |

This is the finite continuous-symmetry/conserved-charge argument: the uniform
generators at `g=1` obey `[Sx,Sy]=2*i*Sz` and cyclic permutations, while only
magnetization survives generically. The displayed equations prove the branch
cover directly; sampling `g=2` does not prove the generic branch.

**Complete oracle:** form literal `4 x 4` matrices and compare the complete
commutator constraint space over each branch with those equations. Check every
returned direction and equality of the operator subspaces. Add `2*(Z1+Z2)` and
zero to the input basis: coefficient nullity rises by two, physical dimension
does not. The constant baseline can check `g=2,0,1,-1`; it supplies no generic
branch theorem.

The same fixture tests a unitary equivalence:
`U = I tensor Z`, `U^dagger H(g) U = H(-g)` and `U^dagger U = U U^dagger = I`.
The spectrum is `1` twice and `-1+2g`, `-1-2g`, aggregating coincidences at
special parameters. Compare actions as well as spectra.

The Bell-state specialization also tests Pauli signs:
`(XX)(YY)(ZZ)=-I`. All three terms commute, but their eigenvalues multiply to
`-1`. The four triples are `(++-),(+-+),(-++),(---)`. Thus `J*(XX+YY+ZZ)` has
the singlet energy `-3J` once and triplet energy `J` three times, with all four
states coincident at `J=0`. This finite result follows from the displayed
Pauli product and the explicit four Bell vectors.

**Defects to catch:** divide by `g` or `1-g^2` without branches; count a
duplicate coefficient as a new charge; omit the negative dependency phase;
accept identical spectra as identical Hamiltonians. None requires a large
symbolic calculation.

### F2 - Two fermionic modes: number conservation versus parity

Use the local annihilator `a = [[0,1],[0,0]]` and ordered modes 0,1:

```text
c0 = a tensor I;  c1 = Z tensor a
N = c0^dagger c0 + c1^dagger c1;  P = Z tensor Z
D = u + i v, with t,u,v real
C = c0^dagger c1^dagger
H = t (c0^dagger c1 + c1^dagger c0) + D C + conjugate(D) C^dagger
```

Check all four ordered mode pairs for both CAR identities,
`{ci,cj}=0` and `{ci,cj^dagger}=delta_ij I`. In the basis
`|00>,|01>,|10>,|11>`, the complete Hamiltonian is

```text
[ 0       0  0  conjugate(D) ]
[ 0       0  t  0            ]
[ 0       t  0  0            ]
[ D       0  0  0            ]
```

It is Hermitian and commutes with parity for all declared parameters.
`[N,H] = 2 D C - 2 conjugate(D) C^dagger`, which vanishes exactly when
`u=v=0`. Pair creation changes number by two and preserves parity. The
Hamiltonian therefore tests an explicit symmetry-breaking mechanism, not just
an isolated anticommutator.

**Independent oracle:** construct all actions from occupation-bit rules, with
annihilation sign `(-1)^(sum of occupied preceding modes)`, rather than using
the candidate's Jordan-Wigner exporter. Compare all 16 Hamiltonian entries and
all CAR residuals. Check a hopping-only point and a complex-pairing point such
as `t=1,u=1,v=1` as well as the symbolic identities.

**Defects to catch:** omit the parity string, make different fermion species
commute, fail to reverse creation-operator order under adjoint, or omit complex
conjugation. Retain failing relations independently; one valid parity check
does not excuse a failed Hamiltonian or CAR check.

### F3 - Truncated oscillator: the trace obstruction to finite CCR

For occupation states `0,...,d-1`, let `a|n> = sqrt(n)|n-1>` with a hard upper
cutoff. A direct basis action gives

```text
[a,a^dagger] = I - d |d-1><d-1|
trace([a,a^dagger]) = 0
```

The identity follows on every state: diagonal entries are one below the cutoff
and `1-d` at the top. It also explains why finite matrices cannot satisfy
`[a,a^dagger]=I`, since the trace of any finite commutator is zero.

**Complete oracle:** use `d=3`,
`a=[[0,1,0],[0,0,sqrt(2)],[0,0,0]]`; the commutator is exactly
`diag(1,1,-2)`. Check the entire matrix, not just its trace. All arithmetic fits
in the fixed exact field containing `sqrt(2)`.

**Defect to catch:** an abstract boson simplifier replaces the finite
commutator by identity. The wrong relation must fail with its exact boundary
residual. This test does not claim anything about an untruncated oscillator.

### F4 - Compression is not an invariant subspace

For real `g,Delta`, take `H=g X+Delta Z` and the one-column isometry `V=|0>`.
Then

```text
V^dagger V = 1
V^dagger H V = Delta
H V - V Delta = g |1>
```

The compression is correct for every parameter, but the selected subspace is
invariant exactly when `g=0`. At `g=1,Delta=0`, the compressed value is zero
while the full eigenvalues are `-1,+1`. This is the elementary projection
argument behind the distinction between a variational value and an eigenvalue.

**Complete oracle:** two-component vector and `2 x 2` matrix multiplication,
including both `g=0` and `g!=0`. **Defect to catch:** promote a successful
compression check into an exact spectral reduction. Reject a supplied map
with incorrect norm separately from a correct isometry with nonzero leakage.

### F5 - Toric code: paired defects and two logical qubits

Use the periodic `2 x 2` square cellulation with eight distinct edge qubits.
For `x,y` modulo two, write horizontal and vertical edges as `h(x,y)` and
`v(x,y)`, ordered by `index = 2*(x+2*y)+direction`, with direction zero for
horizontal and one for vertical. Define

```text
A(x,y) = X_h(x,y) X_h(x-1,y) X_v(x,y) X_v(x,y-1)
B(x,y) = Z_h(x,y) Z_v(x+1,y) Z_h(x,y+1) Z_v(x,y)
H = -Je sum_(x,y) A(x,y) - Jm sum_(x,y) B(x,y)
```

Keep parallel periodic edges distinct; deduplicating edges by their unordered
endpoints changes this small cellulation. The physical contract's expanded
term occurrences must agree with these explicit supports.

Construction context is
[Kitaev, arXiv:quant-ph/9707021v1](https://arxiv.org/abs/quant-ph/9707021v1),
Sections 1--2: star/plaquette operators, the two product constraints,
noncontractible loops and string-created excitations. The local finite checks
below establish this fixture directly; perturbative stability or a general
topological-phase theorem is not imported from the paper.

**Complete algebra and multiplicity oracle:** all generators square to identity
and commute, and `product A = product B = I`. Explicit elimination of the
eight binary support rows has rank six. For six independent generators the
character projector is `2^(-6) * product_(k=1..6) (I+chi_k G_k)`. Only its identity term has
nonzero trace, giving dimension `256/64=4` for every character. Reconstruct
every original term and all dependencies, not only the chosen generators.

Let `ke,km` count negative star and plaquette eigenvalues. The product
constraints require each count to be in `{0,2,4}`. The complete symbolic
spectrum is

```text
E(ke,km) = -Je*(4-2*ke) - Jm*(4-2*km)
multiplicity of the labelled energy = 4*binomial(4,ke)*binomial(4,km)
```

There are nine labelled energy expressions and 64 underlying characters.
Coincident expressions must be combined under the selected couplings.
Specializing this full character family to a zero coupling and recompiling
only the remaining nonzero Hamiltonian terms may give different generator
ranks and character counts. Both must yield the same complete physical energy
histogram and dimension; do not demand identical auxiliary generator tables.

| Couplings `(Je,Jm)` | Complete `(energy,multiplicity)` histogram |
| --- | --- |
| `(1,1)` | `(-8,4), (-4,48), (0,152), (4,48), (8,4)` |
| `(1,2)` | `(-12,4), (-8,24), (-4,28), (0,144), (4,28), (8,24), (12,4)` |
| `(0,1)` or `(1,0)` | `(-4,32), (0,192), (4,32)` |
| `(0,0)` | `(0,256)` |

For all real uniform couplings, minimizing the displayed finite set gives
ground energy `-4*abs(Je)-4*abs(Jm)`. Ground-space dimension is four when both
are nonzero, 32 when exactly one vanishes and 256 when both vanish. The finite
gap is `4*min(abs(Je),abs(Jm))` when both are nonzero, and four times the
remaining absolute coupling when exactly one vanishes. When both vanish there
is no excited level. The ground space changes on the axes, so substituting
zero into the generic gap formula is not a valid computation of that gap.
Implement this finite branch proof explicitly; arbitrary many-parameter
inequality solving is not required.

For positive couplings, the factor four in the gap has a simple physical
explanation: an edge Pauli creates two violated stabilizers, each
costing `2J`; one isolated defect violates a product constraint. A single
edge `Z` flips exactly its two adjacent star eigenvalues and no plaquettes;
the dual statement holds for an edge `X`.

Also check the four logical operators

```text
Zbar1 = Z_h(0,0) Z_h(1,0);  Xbar1 = X_h(0,0) X_h(0,1)
Zbar2 = Z_v(0,0) Z_v(0,1);  Xbar2 = X_v(0,0) X_v(1,0)
```

Each commutes with all stabilizers. Each matching `Xbar,Zbar` pair
anticommutes; all cross-pair operators commute. This exhibits two logical
qubits. Loop algebra alone is not an upper bound on degeneracy; the complete
projector/dimension calculation closes the exact multiplicity.

**Independent matrix oracle:** build the complete `256 x 256` operator directly
from occupation-bit flips and diagonal plaquette phases using the explicit
incidence above, without the production tensor or stabilizer exporters.
Partition all 256 basis states by the orbit of the four star flips; this
gives 32 invariant blocks of dimension eight. Check invariance and complete
membership, then compute the exact characteristic polynomial of every block.
Their product must equal the polynomial specified by all nine labelled
energies and multiplicities. This checks the entire symbolic spectrum using
small exact matrices, without a dense symbolic eigensolve or a truncated
low-energy sample. Polynomial multiplicity equals eigenspace multiplicity here
because Hermiticity is checked on the real parameter domain.

**Defects to catch:** lose a periodic edge occurrence; count eight independent
stabilizers; discard a zero-coupling sector; forget energy coincidences; infer
exact degeneracy only from loop anticommutation. Add `h*Z_h(0,0)`: for `Je!=0`
and `h!=0` its nonzero terms do not all commute. The commuting method must give
that limitation, while specializing `h=0` restores the original result. Do not
label the perturbed Hamiltonian globally unsolvable.

## 5. Boundary and failure controls

Use the existing confinement, research-writer, worker and scoped-check tests
as starting points. A shared control helper may be reused where it tests the
same boundary; do not create a test framework or one schema per requirement.

| ID | Concrete control | Required observation |
| --- | --- | --- |
| C1: actual confinement | Run a tiny valid Julia calculation, then separately attempt an unauthorized read, write, network request and child launch; use synthetic external sentinels, not real private files. Exercise package loading and a fresh compilation cache. | Allowed input/output works; prohibited operations fail without revealing or changing sentinels; no unrestricted fallback, writable host package or surviving unauthorized child. Syntax/exception/malformed-output controls retain execution failures. |
| C2: tool version binding | Retain v1, retain changed v2, request v1 again in another compatible session; separately alter a bound source or dependency before first consumption. | The original request selects v1's original bytes; v2 does not replace it; tampering is rejected on physical reopen before execution. A missing exact version does not resolve to latest. |
| C3: context isolation | Prepare physical-only and target-aware tasks using synthetic target markers in a description, code comment, test, output and indirect dependency. Inspect actual model-visible requests and attempt imports. | The aware session receives its selected context. The physical-only session receives none of those supplied markers or artifacts and cannot import their dependency closure. Legitimate physical-only tools remain usable. |
| C4: claim/output integrity | Alter an output coefficient, swap the physical input, change an assumption, or attach a predecessor's check to a revised claim. Have generated code print a forged checker result. | Existing readers/check handoffs reject invalid bindings; generated status is untrusted data; original retained records remain readable at their original scope. Reading never executes code or silently rechecks mathematics. |
| C5: budgets and observation | Exhaust a small declared term/character budget, inject a backend failure, and make the observer raise at entry, progress and return. Repeat the same bounded successful calculation with observation disabled. | Resource and execution failures stay nonmathematical outcomes with complete attempted-work accounting. Scientific outputs remain equal under observer failure; no invented completed count or resumed partial algebra. |

Use an exact tiny-budget failure for deterministic controls rather than
depending on a machine being slow enough to time out. Test real process time
and memory enforcement separately on bounded synthetic workloads. A failed
resource attempt is retained, but it cannot replace the required complete F5
comparison. Limits remain explicit allocation choices, not model restrictions.

## 6. Actual LLM acceptance episodes

### E1 - Develop and reuse a conserved-operator tool

Prepare a physical-only F1 task asking the agent to investigate conserved
one-site operators. Supply the Hamiltonian, conventions and API documentation;
keep reference answers and hidden test expectations out of its resources.
Record the model, prompt, runtime, selected budgets and all attempts through
the existing session/research mechanism.

The agent must author a Julia tool that constructs the declared span and
proposes solutions, exercise it, and submit a nonzero conserved operator
independent of `I,H` to a separate exact check. Calling built-in arithmetic
inside the tool is allowed. Returning a prewritten expected charge without
developing and executing the tool does not satisfy the episode. Retain the
actual source and tests; output success is not self-certification.

Freeze one useful version. A fresh compatible physical-only session imports
that exact version and uses it at a separately bound parameter specialization,
including the `g=1` enhanced-symmetry case after a generic case such as `g=2`.
Check the complete declared-span solutions separately. The tool's applicability
and resulting dimensions must survive the changed input; rewriting the tool
under the same version is a failure. No particular implementation, prompt
sequence or discovery of a new physical result is required.

### E2 - Obtain finite solvability findings

Run an actual `symbolic-study` session on the F5 input. The agent requests the
complete stabilizer calculation, states coupling-qualified spectral findings,
and freezes them with separate checks. Include a zero-coupling case and retain
the noncommuting-perturbation limitation. The agent may choose its research
order; an operational failure is preserved and does not count as completion.

E1 and E2 may be separate studies with their own exact subjects. They share
the same program and public operations. Scripted worker/DSH tests qualify the
plumbing, but cannot substitute for these actual LLM episodes. This bounded
demonstration measures capability, not discovery yield across model families.

## 7. Maintainability and delivery acceptance

### Ownership and extension discipline

Python retains program preparation, resource access, contracts, process control
and evidence. Julia owns the selected mathematical kernels and experimental
calculation. Reuse the existing worker, research records, scoped-check handoff
and public lattice interpretation. The current
[finite operator implementation](../../prototype/autotqft/backends/operator_algebra.py)
remains the constant-domain baseline during qualification. The
[numerical Pauli consumer](../../prototype/autotqft/realization/pauli_count.py)
retains its separate interval-count proposition and regressions.

Maintain one production owner for each arithmetic/physical operation. During
qualification a comparison implementation is explicitly a baseline or oracle;
it does not become a second permanent program framework. Shared Pauli primitive
changes require the numerical consumer's affected checks. A later consumer
cutover names and replaces that consumer only after its declared qualification.
No private cross-stage helper becomes an integration API.

Add a backend or abstraction when a concrete second use demonstrates the need.
A new fixture should normally be data plus a short independent argument, not
another model class, registry entry or adapter family. A new mathematical
operation must expose its domain and failure semantics through the same
existing program boundary. Experimental tool promotion is reviewed source
development, never automatic plugin loading.

### Test organization and cadence

Organize tests around propositions, not one test file per requirement ID.
Keep fixture construction small and visible. Expected results come from the
local derivations above or the separately constructed matrix, never the same
production helper being tested. Compare exact mathematical objects and complete
accounting; do not snapshot pretty printing, solver pivot order or equivalent
nullspace bases. Byte equality is required where source/artifact bindings
actually promise it.

| Layer | Contents | When it runs |
| --- | --- | --- |
| Focused deterministic checks | Scalar/branch controls, F1--F4, F5 finite algebra and all small exact blocks, C2/C4 and injected C5 controls | Changes to the affected kernel or consumer; no provider access or large lattice required. |
| Runtime integration | Actual Julia confinement/loading, structured interchange, worker/manifest composition, actual context controls, C1/C3 and process limits | Changes to execution, dependencies, tool exposure or prepared-resource boundaries. |
| Research acceptance | E1/E2 with immutable episode records, full comparisons and cost measurements | Phase 1 qualification and a later change that invalidates that evidence; not every ordinary commit. |

The independent physics controls need at most a 256-dimensional Hilbert space;
the largest exact characteristic-polynomial problem is `8 x 8`. Larger systems
are unnecessary for these propositions. Resource observations cover the entire
path, including startup/compilation and separate checking; small reference
calculations do not predict Julia startup or future many-body scaling.
Broaden tests only when a new claim or failure needs them.

### Reviewable increments and completion

Deliver the work units in the [implementation plan](symbolic-study.md#phase-1-work-units-and-acceptance).
Each increment supplies its affected requirement IDs, exact inputs, complete
outputs, deliberate-defect controls, consumers and measured costs. This is a
short review description using existing artifacts, not a new evidence format.
New executable sources enter the lifecycle inventory and ordinary applicable
gates; no stronger assurance or release suite is implied by this PRD.

Phase 1 closes only after R01--R12 have their stated evidence, all finite
positive fixtures complete, E1/E2 execute, and baseline/numerical regressions
remain valid. Review one whole candidate path for understandable ownership and
one new fixture for extension cost. Unresolved out-of-scope mathematics remains
explicit. There is no requirement for general integrability detection,
arbitrary-size proofs, a new category, or a thermodynamic phase conclusion.
