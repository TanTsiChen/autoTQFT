# Development

<a id="technical-documentation"></a>

[autoTQFT](../README.md) · [Contents](README.md) · [Project status](../STATUS.md)

The [maintainer guide](HANDOVER.md#current-code-map) pairs common tasks with
examples and checks. Use the links below to trace a calculation from its
inputs to the result a researcher sees.

## Architecture

The [system overview](SYSTEM_OVERVIEW.md#logical-flow) traces a study through
the research roles. The [software architecture](ARCHITECTURE.md) maps those
roles and their tools to the Python packages, Julia kernels, numerical libraries
and agent host.

<a id="scientific-contracts"></a>
<a id="research-methods-and-system-design"></a>

## Technical specifications

The [specifications by topic](development/specifications.md) link each part
of a calculation to its implementation and selected tests.

| Area | Topics |
| --- | --- |
| <a id="search-methods-and-integration"></a>**[Category research](development/specifications.md#category-research)** | Search and construction, exact verification, equivalence, TQFT interpretation and quantum computation |
| <a id="proposing-and-evaluating-models"></a><a id="lattice-definitions-and-worked-examples"></a><a id="numerical-studies"></a>**[Lattice research](development/specifications.md#lattice-research)** | Model proposals, Hamiltonians and physical constraints, numerical methods, observables and comparison |
| **[Shared infrastructure](development/specifications.md#shared-infrastructure)** | Agent integration, job execution and recovery, scientific records |

<a id="project-references"></a>

## Development plan

The [development plan](ROADMAP.md#development-priorities) sets software priorities
and acceptance criteria. [Open work](ROADMAP.md#open-work-and-acceptance)
lists the next checks for work shared across components.
The [research roadmap](RESEARCH_ROADMAP.md) describes
the scientific questions behind them. See [project references](development/project.md)
for the scope of each release and where to record a change.

<a id="governance-and-operation"></a>

## Development guidelines

[Repository guidelines](../CONTRIBUTING.md) · [Environment and testing](development/guidelines.md) · [Documentation](DOCUMENTATION.md) · [Privacy](PRIVACY_AND_INFORMATION_POLICY.md)

<a id="historical-record"></a>

## Archive

[Design decisions](decisions/README.md) explain the choices behind the
software. [Research reports](reports/README.md) record calculations and their
limitations. The [archive](development/archive.md) groups earlier implementations
and reviews by topic.
