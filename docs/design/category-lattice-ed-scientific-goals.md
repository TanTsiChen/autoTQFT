# Automated Propose–Verify Research for Topological Phases

**Date:** 2026-09-04

**Status:** discussion draft for the category-to-lattice integration branch.
The scientific objective follows the current research direction; specific
criteria and architecture remain subject to review.

**Purpose:** establish the complete research chain and its evidence requirements
before reviewing modules, defining interfaces, or scheduling implementation.

## 1. Core scientific objective

Connect three forms of automation: category proposal, search, and exact
verification; lattice-model proposal for a given category; and finite-size
numerical solution and topological characterization of a given lattice
model. Together they form a complete automated propose–verify research loop.

The central physical question is: given a verified category, propose lattice
models whose low-energy physics realizes the corresponding TQFT, and use
verifiable finite-size numerical methods to support, falsify within a stated
scope, or leave unresolved those candidates. The desired outcomes are
microscopic realization candidates supported by strong numerical evidence.

    category proposal / search
      -> exact verification and identity
      -> a given category and target TQFT
      -> lattice-model proposal
      -> explicit Hamiltonian and implementation checks
      -> numerical solution, validation, and observable extraction
      -> evaluation against the target
      -> support / scoped falsification / insufficient evidence
      -> feedback into subsequent candidates, parameters, or tests

No component may treat the desired result as an established fact. Target
information can guide proposal and test design; evidence determines
mathematical validity, numerical reliability, and physical conclusions
separately. Failures, counterexamples, ambiguity, and unresolved results
remain available to guide subsequent research.

## 2. Three forms of automation and their verification responsibilities

| Component | Inputs and outputs | Verification responsibility |
| --- | --- | --- |
| Category proposal/search–verifier | Complete category data from a declared search domain, construction, or structured proposal | Check every required exact constraint and the applicable identity claim; proposal origin supplies no validity guarantee |
| Category to lattice proposal | Hamiltonian families, parameters, and mechanism hypotheses conditioned on a given category and microscopic constraints | Check model specification and implemented operators; assess the claimed low-energy realization using downstream numerical evidence |
| Lattice to numerical characterization | Finite-system solutions and topological observables for a fixed Hamiltonian and numerical problem | Validate implementation, accuracy, coverage, and extraction methods before producing comparison evidence |

Passing a lattice contract establishes only its stated specification
requirements. It does not establish the target low-energy physics. The
physical verifier for the second component must consume reliable evidence
from the third. The numerical component must also be able to analyze a given
Hamiltonian and retain valid observations without a target comparison.

Records and the knowledge base serve this chain by preserving theory inputs,
candidates, raw data, analyses, conclusions, and feedback. Completing that
infrastructure does not supply physical evidence for a candidate.

## 3. Define the scientific problem

### Theory search and the given target

- Declare the category search domain and method. Finite rank/multiplicity
  windows and finite construction families carry separate coverage claims.
- Bind each realization task to fixed category data, identity, and existing
  verification evidence.
- Specify the additional structures, orientation, and other choices needed
  to interpret that category as the target TQFT.
- Retain testable predictions, applicability conditions, conventions, and
  known identification ambiguities.

The realization hypothesis for a candidate is:

\[
H(\lambda)\ \xrightarrow{\mathrm{low\ energy}}\ \mathcal T(\mathcal C).
\]

The arrow is the relation being tested. If a construction produces a
different object, such as the center of its input category or a doubled
theory, record how that output relates to the target. Do not count it as a
realization of the original target without establishing the required relation.

### Allowed microscopic models

Specify spatial dimension, local degrees of freedom, local Hilbert spaces,
locality, interaction range and order, and any required Hermiticity or
symmetry conditions. State the parameter space and the points or regions
under examination.

These constraints define the scientific problem. They cannot be changed
silently to obtain a match.

### Numerical scope

Specify finite geometries, sizes, boundaries, sectors, low-energy properties,
observables, competing explanations, and method applicability. Error,
convergence, and support/exclusion criteria must be reviewable independently
of the hoped-for answer.

Record execution budgets and stopping conditions separately. Scientific
domains, numerical approximations or representation truncations, and
operational stops have different meanings. Exhausting a budget does not
change the criteria.

## 4. Target-directed proposal and feedback

Category proposers may use construction knowledge, deterministic search, or
LLMs. Their outputs may fail completion or verification. A finite search
sample does not establish a complete classification. External answers must
not leak into a test that claims source-blind proposal.

Lattice proposers use target structure, topological data, physical mechanisms,
known models, and prior feedback. Each candidate should contain:

1. An explicit Hamiltonian and parameters.
2. A mechanism or working hypothesis for its proposed target low-energy
   behavior.
3. Priority tests and observations that would weaken or exclude that
   interpretation.

Constructions and heuristics have applicability domains. Searching a fixed
template family is a valid scoped experiment; failure within that family does
not establish the absence of other realizations.

Feedback can select subsequent models, parameters, sizes, or observables.
Retain each round's selection process and previously used data. Distinguish
evidence used to select a candidate during exploration from subsequent
independent confirmation. Improving proposals through feedback must not
rewrite raw results or lower acceptance criteria.

## 5. Make independence from desired outcomes checkable

### Separate proposal from judgment

The target category may condition lattice proposals, but the candidate's
expected low-energy behavior must not enter the verifier as an established
fact. Numerical methods can select observables and computational scope for
the research question. Any target-dependent fit or assumption must be
explicit and must not masquerade as an independent observation.

### Specify criteria before confirmation

Before a computation intended to confirm a conclusion, specify the target,
scope, observables, numerical quality conditions, and physical criteria.
Interpretations, thresholds, or data selections introduced after inspecting
results constitute a new analysis version. Record and test them accordingly.

### Do not force the expected topological features

- Do not substitute the target's expected degeneracy for a measured
  ground-space dimension. Spectral coverage and low-energy subspace selection
  require independent justification.
- Do not hide mismatches by selecting sectors, samples, MES minima, vacuum,
  chirality, gauge, or relabeling branches.
- Numerical quality checks and applicable ambiguity accounting precede target
  matching. Theoretical answers must not repair raw matrices.
- Energy convergence or agreement of a few quantities does not automatically
  establish the target realization.

### Check computational methods independently

Hamiltonian action, finite-system solution, and observable extraction each
have verification obligations. Use applicable independent references,
positive and negative controls, and competing situations that could produce
false identification. Repeating the same implementation is not independent
evidence.

### Preserve complete research accounting

Record all actual attempts and their selection scope, including mismatches,
failures, nonconvergence, and unresolved outcomes. Success rates, method
comparisons, and coverage claims require complete denominators. Presentation
and subsequent search policy must not erase failures or unresolved evidence.

These principles constrain inspectable dataflow and decisions; they do not
claim to eliminate every prior preference of a proposal method. Theoretical
knowledge and target conditioning are research resources. Treating a desired
conclusion as a premise of its own acceptance is the circularity to exclude.

## 6. Numerical evidence and scientific outcomes

Evaluate three questions separately:

1. **Does the computation implement the candidate model?** Check geometry,
   basis, operators, boundaries, coefficients, counting, and representation
   mappings.
2. **Are the finite-system results reliable?** Establish required spectral and
   state coverage, residuals, orthogonality, degeneracy handling, errors, and
   controls.
3. **Do the observations discriminate the target?** Use applicable low-energy
   spectra, size dependence, topological responses, loop or braiding
   information, entanglement, or modular data, together with the selected
   competing-explanation tests.

The target and method determine the observable set and thresholds. This draft
does not assert a universally sufficient topological identification protocol.

| Scientific outcome | Meaning |
| --- | --- |
| Strong numerical support | Reviewed evidence requirements are met: discriminating observations, numerical reliability, applicable finite-size behavior, and treatment of competing explanations jointly support the candidate |
| Scoped falsification or exclusion | Within reliable computation and applicable predictions, evidence contradicts the target interpretation; state the parameters, predictions, and assumptions excluded |
| Insufficient evidence or remaining ambiguity | Available sizes, precision, observables, or competing-explanation tests do not support a decisive judgment |

Strong support requires affirmative evidence, not merely a lack of observed
contradictions. Report ambiguity when several theories remain compatible with
the observations. Interpret finite-size deviations using the applicability
scale and corrections of the predictions; an arbitrarily small system is not
required to equal an asymptotic TQFT exactly.

Code errors, missing dependencies, nonconvergence, and resource exhaustion
are separate computational states, not physical falsifications. Excluding
one parameter point does not exclude an entire Hamiltonian family or every
realization of the category.

## 7. Scientific deliverables and the initial ED stage

A complete research result connects:

    verified category and fixed target
      + explicit candidate Hamiltonian and parameters
      + reopenable finite-system raw results
      + validated observable extraction and error analysis
      + support / exclusion / unresolved conclusion
      + evidence-based next search or test

Primary outcomes are target realization candidates with strong evidence,
informative exclusions, and understanding of realization mechanisms.
Evaluate automation using scientific yield, evidence quality, research
scope, unresolved work, resource cost, and human intervention. Proposal counts
or successful process exits alone are insufficient.

The initial stage connects the existing category chain to lattice proposal
and uses ED for finite-size numerical tests. DMRG integration follows later.
An applicable existing category can start a realization task without waiting
for all category search to finish.

Known controlled models calibrate operators, solvers, and analysis methods.
State that role explicitly. The complete chain also needs actual
target-directed proposals and evidence feedback. ED generally uses
floating-point computation and must meet its numerical quality requirements.
Strong finite-size evidence and a mathematical proof of the thermodynamic
limit remain distinct claims.

## 8. Derive the framework from the objective

The logical responsibilities are category proposal and exact verification,
target and predictions, lattice proposal, model definition and implementation,
numerical solution, observable extraction, evidence evaluation, and feedback.

Shared mechanisms bind fixed inputs, complete accounting, raw results,
traceable dependencies, and reopenable conclusions. Each component can be
tested independently. Connections between components must also check subject,
parameters, conventions, and evidence consistency.

Review the existing theory implementation, the lattice contract and ED branch,
and future DMRG against their actual scientific responsibilities. Select
implementation tasks, directories, shared schemas, thresholds, and the first
complete experiment only after the objective and evidence semantics are clear.

### Development boundary with the evolving theory implementation

Develop this integration line on `integration/category-lattice-ed` in its own
worktree. Theory development continues independently. This branch owns the
connection from a verified category to lattice proposals and ED evidence;
the theory modules retain ownership of category construction, exact
verification, and identity.

- Consume completed, immutable category artifacts through a reviewed public
  reading and validation boundary. Bind the exact category data, conventions,
  identity, verification evidence, and producer version. Select a compatible
  reader explicitly; a content hash alone does not establish scientific
  validity.
- Keep target interpretation and lattice-facing transformations on the
  consumer side. Avoid dependencies on private theory helpers, mutable
  in-memory representations, or another worktree's live source and run files.
  Reuse the existing verifier and evidence contracts rather than reproducing
  their scientific logic inside the integration layer.
- Advance the theory revision or input snapshot deliberately. Review any
  changed data semantics and check compatibility against the fixed inputs
  needed by the selected ED experiment. Routine theory refactors should not
  require simultaneous changes in the lattice or numerical modules.
- Review the lattice contract and ED work from fixed branch revisions before
  adopting relevant pieces. Sharing a branch or passing a specification check
  does not qualify the implementation or its physical conclusions.
- Keep runtime configuration, output roots, and mutable caches independent
  across development worktrees. Long scientific runs use their own frozen
  source and input snapshots under the repository's existing run policy.

Define only the boundary required by the first complete ED experiment. These
principles do not freeze a serialization schema, add a generic integration
framework, or require theory development to wait for the realization work.

## Related repository documents

- [Project principles](../PROJECT_CONSTITUTION.md):
  proposal/verifier independence, correctness, and proposition scope.
- [Scientific overview](../SCIENCE_OVERVIEW.md):
  distinctions between theoretical objects and lattice realizations.
- [Scientific claims and evidence](../SCIENTIFIC_CLAIMS_AND_EVIDENCE.md):
  implementation correctness, numerical support, and exact proof.
- [Realization protocol draft](realization-protocol.md):
  material requiring review of individual methods and criteria, not an
  already qualified numerical standard.

This draft does not change ongoing theory development or release state.
Adopted objectives, boundaries, and designs should be integrated into the
appropriate current repository documents.
