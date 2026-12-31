# Design maturity baseline

**Audience:** contributors reviewing the repository as a whole
**Status:** active design-authority orientation
**Purpose:** distinguish stable direction, exploratory design and released authority

## Purpose

This page distinguishes design intent, qualified capability and publication.
It is not another constitution, implementation plan or release contract. The
[roadmap](ROADMAP.md) owns scope and order, [status](../STATUS.md) owns current
facts, and dated reports retain the evidence and history.

## Stable project direction

The durable direction is summarized by the
[project principles](PROJECT_CONSTITUTION.md),
[research roadmap](RESEARCH_ROADMAP.md) and
[system overview](SYSTEM_OVERVIEW.md):

- proposals are separated from verification authority;
- category construction, lattice proposal and numerical investigation can
  start independently or exchange results through [defined inputs](SYSTEM_OVERVIEW.md#logical-flow).
  The [numerical agent](design/realization-protocol.md#agent-roles-and-information-boundaries)
  can assess the Hamiltonian without knowing the target. Comparison can
  use predictions from a verified category or an independently specified theory.
- Python is the default first-party control/search/accounting language; Julia
  is retained for proposition-selected exact kernels, measured threaded
  kernels, and independent/historical replay; cross-route execution is
  qualification- or claim-selected, not a routine duplicate candidate path;
- exact and numerical claims use different evidence standards;
- proof, refutation and unresolved work are distinct;
- development sessions select work under the [shared decision rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review),
  while runtime research roles retain their own input and authority boundaries;
- proposal method is independent of bounded-enumeration versus symmetry
  coordinates; a complete positive result needs exact verification of its
  full declared N/F or N/F/R profile, with identity and novelty kept separate;
- original scientific inputs, evidence and actual producing source remain
  recoverable without maintaining every old experiment protocol; and
- architecture supports a clear, usable and extensible scientific chain, with
  justified mathematical and operational responsibilities; simplicity is not
  an independent code- or capability-reduction objective.

The numbered [decision records](decisions/) preserve accepted choices and
supersession; [credibility grading](CREDIBILITY_GRADING.md) separates evidence
and assurance. Accepting a design neither implements it nor qualifies its
mathematics. Current owners and supported domains are in
[architecture](ARCHITECTURE.md) and status, not inferred from an ADR's title.

[ADR 0055](decisions/0055-category-to-lattice-research-and-incremental-ed-design.md)
confirms the coupled category-to-lattice objective, readiness of individual
targets and independent evidence boundaries, and records the initial ED-led
development sequence. Current research selects among implemented ED and finite
DMRG methods under the [numerical research contract](design/first-round-numerical-protocol.md#research-scale-method-choice-and-stopping);
that historical sequence is not an ED-first runtime requirement. The ADR
supersedes the global theory-complete realization gate and overly general
numerical-protocol rules. Concrete interfaces, algorithms, observations, and
thresholds remain proposals until jointly confirmed during development with
relevant evidence. The [realization design](design/realization-protocol.md)
owns those requirements and open choices; no numerical capability is qualified
by accepting the direction.

The [first matrix research release](ROADMAP.md#first-matrix-research-release)
aims to support category research at higher rank and with nontrivial
fusion multiplicities. A successful calculation alone cannot establish
general classification or novelty.
Research exposes limits and validates improvements; independent scientific
results do not automatically extend framework scope or the release backlog.
Complete supplied data need no missing-data solve. Experimental methods can
evolve within their authorized area but cannot modify trusted acceptance or
completed data. [P1-R](../PROJECT_CONTINUITY.md#p1-r-supports-scientific-research)
makes the actual proposal-to-evidence chain modular, maintainable and adaptable;
needed interfaces or abstractions can add code. Neither a package layout nor a
source-count target proves that work complete. Python/native cutovers retain
their exact scope and independent mathematics rather than reproduce one
implementation in another language.

The [theory reconstruction plan](design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
realizes these requirements through selective qualified-mathematics inheritance
and finite control-path cutovers. Exact data/operations, open method research
and scientific products have separate responsibilities. Direct operations/read,
the existing genuine-multiplicity research vertical, remaining capability and
consumer cutover, then joint closeout form the release path. APIs and any needed
conversion follow actual consumers. Neither the plan nor the current layout
by itself qualifies the whole reconstruction; each bounded unit needs its own
implementation or justified reuse and affected qualification.

## Foundation authority

The [development guidelines](../CONTRIBUTING.md) and
[governance contract](REPOSITORY_GOVERNANCE.md#gate-applicability-contract)
own development and publication checks. The actual ordinary-push sequence is
[`scripts/prepush_suites.sh`](../scripts/prepush_suites.sh); no second command
inventory, source mirror or automatic stronger-gate selector is maintained.
Focused checks follow changed propositions. A gate proves only its declared
engineering/scientific kernel, not a milestone, new category or product state.

The detailed Markdown files in this directory are design inputs. They contain
scientific requirements and possible mechanisms that will be tested as their
capabilities are implemented. They do not form one released monolithic
specification, and later practice may replace their schemas, module boundaries
or workflows.

## Future scientific releases

Mathematical validity rests on the evidence for the stated subject and the
verifier's qualified domain. Method delivery, actual consumer acceptance,
publication and product activation are separate boundaries. A release binds
the implementation, conventions and evidence needed by its declared scope;
it does not turn experimental prose into a proof.

Original released evidence remains immutable and readable or recoverable.
When current consumers need old data in a new package format, a scoped
conversion preserves complete values and proof subjects; perpetual runtime
compatibility is not required. Shared writers, registries, signatures and
product views are developed only for their separately selected consumers,
not prerequisites added by this orientation page.
