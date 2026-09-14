# Julia-backed symbolic research program

This maintained design and implementation plan defines `symbolic-study`: an
LLM research program for a supplied finite Hamiltonian, reusable experimental
analysis tools, and separately checked mathematical claims. The Julia backend
and Phase 1 scope are selected by
[ADR 0056](../decisions/0056-julia-backed-symbolic-research.md).
[Detailed product requirements](symbolic-study-prd.md) own itemized observable
behavior and exact acceptance fixtures. [Status](../../STATUS.md) owns
implementation facts; the
[roadmap](../ROADMAP.md#symbolic-research-phase-1) owns execution priority.

Phase 1 builds the executable research program and qualifies it on a bounded
pilot. This design defines the acceptance boundary; implementation facts and
remaining work belong to status. It supplies neither verifier qualification
nor a measured speedup, finite-size result or thermodynamic conclusion.

## Scientific subject and boundary

The initial subject is a fixed finite lattice, ordered finite local spaces and
explicit local operator matrices, with symbolic scalar couplings. The separate
study specification selects parameters, exact coefficient domains, assumptions
and requested questions. It binds an existing
[`lattice-model@v2` definition](lattice-model-v2-release.md) without changing
that released format. Geometry, local dimensions and local matrices are fixed
within a study; changing them creates a separately bound subject.

Coupling-dependent model conditions remain in the original physical definition
and in `physical_parameter_scope`. They do not change the fixed operator
representation. Symbolic coupling variation is an explicitly labelled formal
algebraic extension; the kernel does not solve or silently impose the physical
inequalities. Each check retains `physical-domain.json` with those conditions.
An explicit specialization fixing every parameter used by them is checked
through the existing lattice expression evaluator. An incomplete substitution
remains unresolved and never fills missing values from the anchor. Algebraic
success outside the physical domain is not a valid physical specialization;
an outside-domain failure, or a failure whose relation to that domain remains
unresolved, does not by itself refute a restricted physical claim. Whole-domain
physical coverage remains a separate question. Numerical decomposition exports
still use the original, validated physical anchor only.

Each claim states its subject, proposition, quantifier, parameter domain,
conditions, conventions, complete finite denominator where applicable, and
nonclaims. Distinguish a domain identity, a generic-parameter result, a result
on a named branch, and equality at a selected substitution. A conserved
operator within a declared span does not prove integrability or exhaust all
conserved operators. A finite toric-code calculation proves no arbitrary-size
theorem, thermodynamic phase, category realization or novelty.

Retain conjectures, failed approaches and partial derivations as research.
Unsupported input, unresolved equality, incomplete branch coverage, exhausted
resources and execution failure remain distinct from a mathematical
counterexample. Generated code cannot assign its own checked status.

### Position in the category-to-lattice chain

This program is an optional research tool for the lattice proposer and for
explicitly selected physical-only algebra questions. The scientific chain
remains verified category, microscopic lattice candidate, independent physical
checks, target-blind numerical research, and separate comparison and feedback.
It has no universal `symbolic_ok` gate. Unavailable Julia, unsupported local
spaces, exhausted symbolic budgets or a disproved optional solvability claim
do not prevent an otherwise valid candidate from reaching numerical research.
An established physical-definition or source-transcription error still needs
repair through the existing independent candidate-check boundary.

A numerical method may depend on a particular algebraic proposition. For
example, an invariant-subspace solver needs the relevant invariance and
coverage evidence; a failed commutator check can make that method inapplicable.
It does not refute the Hamiltonian's low-energy TQFT or require every other
method to wait. Numerical planning, solving, analysis, resource decisions and
job lifetime stay with their existing owners. Deterministic numerical kernels
may call qualified algebra directly without running a symbolic research agent.
An admitted numerical job continues and can be collected while an optional
symbolic study is absent, running or failed. Later findings inform a new
assessment or candidate revision; they do not rewrite a frozen computation.

Receiving symbolic findings must preserve the original candidate/model and
source association, its neutral physical view, the exact symbolic subject,
the structured request and assumptions, and the original checked result.
Binding a neutral symbolic subject is not a source-fidelity check of an
unrelated formula. Target-aware history goes to lattice research or the
separate comparison side; it is never copied into blind numerical inputs.
The finite kernel's domain is an applicability limit, not a new restriction
on the released lattice contract or on nonexactly solvable candidates.

`symbolic_program.lattice_research_resources` is the receiving entrypoint for
the existing `study_handoff.prepare_check_feedback_task(..., resources=...)`.
It reopens a recorded symbolic snapshot and the selected retained candidate,
checks equality of their neutral physical model, and returns ordinary readable
references with an explicit association index. All attempts, conditions and
negative or unresolved findings remain available. The index retains original
source/model bindings without converting algebra evidence into a source check.
This explicit import creates neither an automatic symbolic stage nor a new
required-feedback or numerical-admission field. It does not wait for a live
symbolic session. Experimental tool adoption stays a separate review decision.

## Implementation boundaries and stack

Python continues to own the program, task preparation, process control,
contracts and evidence through the existing DSH worker and research writers.
Julia owns the selected symbolic kernels and confined experimental research
code. Reuse public owners under `autotqft.lattice`, `autotqft.realization` and
`autotqft.backends`, and the selected Julia kernel area. Do not introduce a
second agent host, a Julia orchestration framework or a new flat live owner.

| Component | Selected use | Qualification boundary |
| --- | --- | --- |
| Nemo and AbstractAlgebra | Exact rational/algebraic coefficients, polynomial and fraction-field arithmetic, matrices and finite linear problems | Declare domains and embeddings; check conversions, complete residuals and specialization conditions. |
| Singular | Selected polynomial-system and exceptional-locus calculations that need its algorithms | Preserve original equations and all asserted branches; generic elimination is not complete parameter coverage. |
| QuantumAlgebra.jl | Candidate package for boson, fermion and spin derivations, ordering and adjoints | Check species, grading and representation conventions against the supplied finite operator. |
| QuantumClifford.jl | Candidate package for Pauli phases, dependencies and stabilizer operations | Qualify complete character and multiplicity accounting against a separate finite matrix construction. |
| Symbolics.jl / SymbolicUtils.jl | Optional general expressions and rewrite exploration | An expression or rewrite is a proposed derivation until checked in the declared domain. |
| Existing Python finite operator implementation | Preserved baseline during Phase 1 | Compare its supported constant-coefficient domain; it is not an oracle for new parameter-branch claims. |

Julia is the selected research backend. Individual new package choices and
versions remain subject to the pilot; freeze the resolved source/runtime and
dependency versions before qualification. Nemo, Hecke and Singular already
appear in the repository's Julia project. Full OSCAR is optional when a
specific calculation needs its additional integration. SageMath is an optional
future comparator, not a second required runtime. Direct FLINT tuning or other
acceleration follows a measured fixed workload.

Preserve the current
[finite operator API](examples/operator-algebra-research-guide.md), its
implementation and affected consumers throughout qualification. New Julia
capabilities do not silently replace the baseline or migrate the category
verifier. A later consumer cutover requires complete-output comparison,
resource measurements and its own affected-consumer review.

## Parameter-aware finite algebra

Use the lattice interpreter's public geometry expansion and ordered term
semantics. Bind site and basis order, local normalization, parity, adjoints,
boundary multiplicities and coefficient substitutions explicitly. An anchor
substitution must reproduce the original physical operator, and every other
tested concrete assignment must reproduce the corresponding interpreted
physical definition. Compare complete matrix entries or all basis-vector
actions on the selected small instances; equal sorted spectra are insufficient.

Keep sparse ordered tensor operators as the finite executable semantics.
General symbolic quantum expressions may propose mappings into that
representation. Declaring an operator Hermitian is an assumption about an
abstract symbol, not a check of the supplied Hamiltonian. For truncated bosons,
check the finite matrix algebra rather than importing the untruncated CCR.

Machine interchange uses structured expressions with exact numbers, declared
symbols, permitted operations and explicit algebraic embeddings as needed.
Readable formulas accompany these expressions but are not reparsed with
unrestricted evaluation. A hash binds source or evidence bytes; it does not
establish an identity. Package-specific objects must not silently cross the
Python/Julia boundary through display strings or arbitrary object loading.

Support relations, adjoints, commutators, substitutions and a finite-span
linear conserved-operator search. Declare real or complex unknown coefficients
and return exact residuals, a particular solution when applicable, coefficient
freedom and distinct operator freedom. Redundant basis coefficients and the
zero operator do not count as independent conserved quantities.

Record conditions introduced by inversions, pivot selection, normalization or
rational simplification, including excluded denominator zeros. For example,
`diag(g, 0)` has nullity one for `g != 0` and nullity two for `g = 0`.
Specializing a generic nullspace basis cannot substitute for solving that
exceptional branch. Polynomial-domain arithmetic alone does not close it.
Conjugation also depends on declared parameter reality and algebraic embeddings.

Provide explicit specialization and bounded branch investigation. A complete
coverage claim needs a justified cover of the asserted parameter domain and
checked results on every member, including intersections when relevant.
Otherwise report the investigated conditions and unresolved remainder.
Uncertain zero tests stay unresolved; never coerce them to a negative or use
sampling as proof of an identity.

### Foundation request boundary

The Python `autotqft.backends.symbolic.evaluate` boundary accepts `operation`,
`domain`, `problem` and optional `budgets` and `branches`. `check` and `solve`
use the existing finite-operator expression vocabulary: zero/identity,
references, ordered local factors, sums, products, scaling, adjoints,
commutators and anticommutators. A solve additionally supplies the unknown's
name, ordered basis and `coefficient_domain` (`real` or `complex`). Returned
directions use real free coordinates, including for conjugate-linear
constraints on complex unknowns. Every coefficient direction is replayed;
coefficient nullity and distinct operator dimension are separate outputs.

The domain uses `field: Q(zeta8)`, parameter names mapped to `real` or
`complex`, optional exact constant `specialization`, and original `nonzero`
conditions. Its embedding is `zeta8=exp(i*pi/4)`. Scalar expressions are
integers or single-operation objects: `rational: [numerator, denominator]`
(decimal integer strings are allowed), `symbol`, `constant: i|sqrt2`,
`algebraic` (four rational power-basis coordinates), `add`, `mul`, `inv`,
`pow: [expression, integer]`, `conj`, `re`, and `im`. Display formulas have no
input authority. Original inverse restrictions survive cancellation.

Exact input constants are normalized by membership in the declared field,
including equivalent `phase_pi` and radical spellings. Constants outside
`Q(zeta8)` remain unsupported; numerical rounding never establishes membership.

`branches: univariate` investigates the pivot exceptional set for one remaining
real parameter. It factors rational univariate restrictions, resolves all
linear factors against the original problem, and explicitly retains unresolved
higher-degree or nonrational exceptional loci. `generic` reports its nonzero
conditions without asserting coverage of their zeros. A branch budget limits
the investigation; scalar/product work is counted across the whole attempt.
`scalar_terms` counts materialized numerator and denominator terms cumulatively
at measured scalar, operator and elimination boundaries, including arithmetic
growth after parsing. `peak_scalar_terms` is the largest individual measured
scalar. These counters bound selected algebra work; process time and memory
limits separately cover work inside native calls.

`transform` takes a `transformation` object instead of `problem`: `kind`
(`unitary` or `isometry`), `source_hamiltonian`, `target_hamiltonian` and `map`
as explicit row matrices. Isometry, compression and invariance have separate
residuals; a unitary also checks the other adjoint inverse identity.

`autotqft.realization.symbolic_input.prepare_symbolic_input` takes a released
physical model and a map of selected instance parameters to real/complex. It
returns the finite problem, original anchor, ordered term occurrences and
basis conventions. The first coefficient lift supports polynomial couplings
and conjugation in term definitions. A selected parameter in incidence, local
matrices, fields or family conditions is refused, since those structures are
fixed in this study. The released lattice format and interpreter are unchanged.

## Checked transformations

Research tools may propose operator mappings and reductions. Phase 1 checking
covers explicit finite identities and supplied finite unitary or isometric
maps with declared source/target spaces and basis conventions.

For a unitary `U`, check both inverse identities and the claimed conjugation
of the Hamiltonian. For an isometry `V`, check `V^dagger V = I` and the supplied
compression `H_reduced = V^dagger H V`. If the claim is an invariant reduction,
also check `H V = V H_reduced`; compression alone does not establish it.
Neither a proper invariant subspace nor its spectrum establishes completeness
for the entire original Hilbert space.

Free-fermion mappings, perturbative expansions and infinite-dimensional
algebras may be explored and retained. Their stronger validity, remainder
bounds and representation claims require separate checks; they are not
automatic Phase 1 solvability results.

### Projected Pauli paths for construction research

`projected_paths` computes a formal ordered virtual-path sum on a supplied
joint eigenspace of commuting signed Hermitian Pauli constraints. The `paths`
object supplies `reference`, `perturbation`, `constraints` and positive integer
`order`. The first two use the ordinary operator expression grammar. Each
constraint supplies `operator` and `eigenvalue` (+1 or -1). The kernel checks
`reference + perturbation = H`, consistent signed dependencies, Hermiticity,
and that the reference belongs to the constraint algebra and is scalar on
the selected space. It does not choose that space or assert it is the ground
space. Unequal couplings, Y operators, redundant consistent constraints and
arbitrary finite qubit incidence use the same mechanism.

The output represents `P` times a Pauli sum times `P`, reduced modulo the
constraints without selecting named logical operators. It counts every
ordered perturbation path, including the complete continuations removed by
an intermediate return to `P`. Other intermediate characters contribute
`1/(E0-E)`; every visited denominator and its uncancelled nonzero condition
is retained, even if the final sum vanishes. A visited resonance is unresolved,
and exhaustion does not emit a completed operator. There is no full character
enumeration, projector expansion or Hilbert-space matrix allocation.

Only the visited denominators are checked. If the global reduced resolvent
`R = Q/(E0-H0)`, `Q = I-P`, exists, the result equals
`P V (R V)^(order-1) P`. An unvisited resonance can still prevent that global
resolvent from existing: `global_resolvent_domain` remains `not_established`.
The returned formal chain is not a complete effective-Hamiltonian expansion;
folded/normalization terms, spectral isolation, convergence, remainder bounds
and phase interpretation are separate questions. In particular, increasing
the requested order does not automatically calculate higher-order
Schrieffer-Wolff coefficients. This optional finite-qubit method does not
restrict the physical lattice contract or require exact solvability of `H`.

Independent full matrices on small nonuniform and non-CSS subjects qualify
the projection signs, character dependencies, denominators and complete
chain sums through order four. These controls differ from replaying the
research agent's case-specific path code; neither constitutes an arbitrary-
size or thermodynamic result.

## Research sessions and reusable tools

Prepare two explicit modes, fixed for each session:

- **Physical-only:** the Hamiltonian, algebraic questions and compatible
  physical-only research/tool history, without supplied category targets or
  target-aware construction context.
- **Target-aware:** the Hamiltonian plus selected category/construction
  context, with that provenance bound to research and tool versions.

Mode selection controls accessible resources, copied skills, descriptions,
imports and dependency closures. Target information in code comments, tests,
tool descriptions or retained outputs is also context. A target-aware tool
version cannot enter a physical-only session through a later import. Changing
mode requires a separately prepared session. This program does not grant
arbitrary code or target access to the existing blind numerical role.

Expose compact capabilities through the existing worker, program manifest and
skill: inspect inputs, author calculations, check relations, solve within a
span, check transformations, analyze stabilizers, retain/run selected tools,
and freeze findings. These are composable research operations, not a mandatory
sequence of scientific tests for every model. Exact verb names and field
layouts belong to implementation review of the existing contracts.

An experimental tool version retains source, declared interface and inputs,
explicitly selected dependencies, context provenance, tests and outputs through
the existing research mechanism. Calls and later-session imports select an
immutable version; a mutable name or implicit latest version cannot satisfy
that binding. Revising code creates another version. Dependency changes must
not alter execution of a previously selected version silently.

Qualify confined Julia execution before running model-written Julia. The
current Python confinement is a baseline, not qualification of a new runtime.
Use frozen dependencies, explicit read/write grants, denied network and
undeclared child execution, and bounded resources. Account for Julia package
loading, compilation and cache behavior without exposing writable host code
or installing model-written plugins in the host process. A missing execution
backend returns unavailable; it never falls back to unrestricted execution.

Self-authored tests help tool development but do not qualify a checker.
Experimental outputs supply candidates to separately qualified checks. Bind
feedback to the exact subject and tool version through the existing scoped
check handoff, retaining negative, unresolved and failed attempts. Promotion
into the trusted engine remains a reviewed development change.

Freezing findings selects exact host-ledger `symbolic_check` records. Matching
hashes and a self-consistent generated report do not establish producer origin.
Reopening also verifies that every embedded checked proposition equals its
original earlier host check, including its subject, request, assumptions,
status and backend evidence. Narrative notes retain their research authority.
Authentic failed, unavailable and unresolved checks remain readable without
executing the mathematics again.

## Complete finite commuting-Pauli analysis

For `n` qubits and an explicitly supplied Hamiltonian, check Hermiticity and
pairwise Pauli commutation with exact phases. Compute independent generators
of binary rank `r`, reconstruct every term as a signed product of those
generators, and retain all dependencies. Share qualified primitives with the
existing numerical Pauli consumer through a public boundary; preserve its
complete-count and failure semantics rather than adding a competing owner.

For each of all `2^r` generator characters `chi` in `{+1,-1}^r`, derive

```text
P_j = epsilon_j * product_k G_k ^ a_jk
E(chi) = c_0 + sum_j c_j * epsilon_j * product_k chi_k ^ a_jk
joint-eigenspace multiplicity = 2^(n-r)
```

Check the conditions for that parameterization and the dimension sum `2^n`.
Equal energies require aggregation of character multiplicities; zero couplings
and special parameter values can change that aggregation. A signed dependency
such as `(XX)(YY)(ZZ) = -I` constrains term eigenvalues and does not invalidate
the Hamiltonian. It does forbid assigning `+1` to all three simultaneously.

Ground-state energy, ground-state multiplicity and the gap above the full
ground eigenspace additionally require complete minimization and the relevant
coupling conditions. A character parameterization may be complete while its
symbolic ordering remains unresolved. Commutation alone establishes none of
these additional conclusions. If all energies coincide, retain that case
explicitly rather than inventing a first excited level.

Use a finite periodic toric-code Hamiltonian as the first end-to-end example.
The proposed small reference is a `2 x 2` square torus with eight edge qubits,
four star and four plaquette terms, with explicit periodic edge incidence.
Freeze the actual physical input and parameter cases before comparing results.
Derive the generator rank, dependencies, complete energies and multiplicities
from those bytes; do not import a target-predicted degeneracy as an answer.
The independently constructed small exact matrix must use a separate
incidence/action construction, not the candidate's own tensor export.

## Phase 1 work units and acceptance

The following order is an implementation dependency order. It does not impose
an algebraic checklist on the research agent.

1. **Foundation and correspondence:** freeze the baseline workload and
   scientific conventions; implement exact interchange, parameter assumptions,
   finite algebra, branch conditions and the public model correspondence.
2. **Executable research program:** connect both context modes, confined Julia
   calculation, immutable experimental tool versions, reuse, scoped checks and
   feedback through the existing worker and research mechanisms.
3. **Solvability and actual research episode:** qualify the shared Pauli
   primitives and complete finite analysis, then execute the deciding pilot
   with an LLM-developed conserved-operator tool and fresh-session reuse.

The deciding pilot compares complete outputs and accounting, not selected
successful residuals or timings:

| Pilot | Required evidence |
| --- | --- |
| Exceptional parameter values | [PRD F1](symbolic-study-prd.md#f1---xxz-dimer-continuous-symmetry-and-symmetry-enhancement) and R02/R04: complete generic/exceptional conserved spaces, redundant bases and explicit denominator/coverage conditions. |
| Fermionic signs and finite actions | [PRD F2](symbolic-study-prd.md#f2---two-fermionic-modes-number-conservation-versus-parity), F3 and R01/R03: full actions, adjoints, CAR, finite-cutoff corrections and boundary multiplicities. |
| Finite toric-code stabilizers | [PRD F5](symbolic-study-prd.md#f5---toric-code-paired-defects-and-two-logical-qubits) and R06/R07: complete characters, signed dependencies, condition-qualified spectra and independent small exact blocks. |
| AI-written conserved-operator tool | [PRD E1/E2](symbolic-study-prd.md#6-actual-llm-acceptance-episodes): actual development, separate checks, frozen-version reuse and finite solvability findings. |

For the tool pilot, demonstrate a nonzero conserved operator independent of
the identity and Hamiltonian within the declared search span and parameter
conditions. Check independence again where specialization can change it;
returning the identity alone does not establish the intended tool usefulness.

Existing constant-coefficient algebra and numerical-consumer regressions must
continue to pass. Controls must reject stale versions, altered outputs and
context/dependency leakage, and retain compilation, execution and resource
failures without changing their scientific meaning. Exercise both session
modes; one actual episode does not prove useful yield across Hamiltonian
families. Same-implementation replay proves reproducibility, not algorithmic
independence, even when called through another language.

Measure complete-path wall time, peak memory and expression growth, including
process startup, compilation, conversions, checking and retention. Distinguish
cold execution from reuse of an already prepared runtime. Freeze explicit,
configurable budgets before a comparison; exhaustion leaves the requested
claim unresolved. A performance claim needs matched complete workloads and
unchanged scientific accounting.

Before any known-long launch, qualify progress using a representative small
input and a fake failure: expensive transitions emit entry and return/failure;
finite loops report exact counts; opaque algebra exposes available phase and
basis/queue/degree movement; returns expose sizes and elapsed time; observation
failure leaves scientific bytes unchanged. Follow the existing
[resource and durable-execution policy](../INSTALL_AND_OPERATE.md#memory-budget-and-host-safety)
for frozen persistent source copies, fresh external outputs, compute-side
durability and a passive watcher. Resume only whole validated units under
identical bindings, never partial algebra or compiler state.

Phase 1 is complete when an LLM can study the supplied finite Hamiltonian,
develop and reuse the frozen analysis tool, and obtain separately checked,
assumption-qualified finite solvability results, with all four pilot rows and
the affected controls satisfied. Record the actual implementation, source,
runtime, complete comparisons, costs and limitations in a qualification report.
Documentation acceptance or a scripted simulation of the LLM episode does not
satisfy that milestone.

## Subsequent scope

The [Phases 2--4 PRD](symbolic-study-phases-2-4.md) extends this design with
affine parameter strata and coupled spectral ordering, checked
finite quadratic-fermion reductions, then cross-model frozen-tool reuse and
complete sector-based numerical consumption. It owns the itemized requirements,
independent physics arguments and acceptance tests. These are additional
capabilities, not retrospective Phase 1 requirements. Delivery and qualification
evidence are owned by [status](../../STATUS.md).

General nonlinear parameter stratification, perturbative remainder bounds,
automatic tool-evolution search and large-system optimization follow demonstrated
research needs. General family-size theorems, canonical-verifier migration and
product/database release retain their separate scientific and review boundaries.
