# Physical predictions

[Category data and physical predictions](../SCIENTIFIC_METHODS.md) · [Documentation](../README.md)

## From category to realization

A theory can come from an independent specification or from a verified
category with the additional structure required for the physical claim.
For example, the [direct classification](../design/categorical-refinement-profiles.md#direct-interpretation-of-the-given-braiding)
checks the braiding supplied with the category. A nonunitary category
can still yield mathematical results. A model for a unitary phase needs
the corresponding positive structure.

An observable needs a convention and a domain. A bosonic modular matrix
acts on labels of the modular category. In a super-modular category the
local fermion pairs labels, so reduced S and squared twists refer to
fermion orbits. A prediction from a particular [spin refinement](../design/categorical-refinement-profiles.md#selected-fermionic-torus-refinement)
must identify the extension, boundary conditions and parity sector.
These distinctions affect what a finite measurement can test.

General lattice models are the primary realization and framework design
route. Coupled-wire constructions, continuum many-body models including
fractional quantum Hall candidates, and topological action presentations
remain complementary scientific outputs. They may yield independently useful
results and inform lattice proposals; producing a lattice counterpart is not
a prerequisite for retaining their own scoped claims.

Distinguish a continuum many-body Hamiltonian whose IR is under investigation
from a topological action that presents the proposed IR theory. A wire or
continuum model needs evidence appropriate to its physical realization claim;
an action presentation needs a checked relation to its typed TQFT. Neither
inherits evidence for an associated lattice model without a justified bridge.
The early designs retained these construction and presentation streams in
[ADR 0004, Sections 3--5](../decisions/0004-tqft-boundary-and-realizations.md)
and [ADR 0005, Sections 1 and 4](../decisions/0005-realization-production-topology.md).
Their historical staging does not set the current execution order.

One realization study binds that fixed target, an explicit Hamiltonian or
family, microscopic constraints, parameter and finite-system scope, testable
predictions, and competing explanations. It can start from a suitable target
without waiting for category classification or external comparison to finish.
A parameter point is a valid initial question; stability over a region is a
separate stronger proposition.

Full-chain automation aims to advance these studies to scientifically valuable
points for human assessment and guidance, including promising candidates,
scoped adverse findings and consequential choices. The
[lattice research design](../design/lattice-proposer.md#scientific-progress-and-expert-intervention)
separates recognizing a useful lead from confirming a phase. A closed search
loop or zero human intervention is not an independent scientific objective.

The relation is many-to-many: one target can have several physical realizations,
one Hamiltonian family can support different phase hypotheses in different
regions, and several mechanisms can explain aspects of the same model. A model
family therefore has no single authoritative category label. Category and
symmetry search remain complementary mathematical coordinates; construction
routes and numerical methods are separate choices within the physical study.

Model specification, implementation conformance, numerical solution,
observable extraction, and physical interpretation have distinct verification
obligations. Numerical studies retain raw data, finite-size assumptions,
analysis choices, uncertainty, and competing interpretations. Their
conclusions do not inherit the epistemic status of exact category verification.
Finite-size deviations are interpreted under the predictions' applicability
conditions, rather than requiring an arbitrary cluster to equal a TQFT.

Target information and theoretical mechanisms guide lattice proposal and
separate target-aware comparison. The numerical role receives the physical
Hamiltonian and conditions, without preset target answers; it develops its
own hypotheses from general knowledge and observations. Expected features
cannot substitute for measured ones or repair unfavorable observations.
Preserve adaptive selection history and separate exploratory feedback from
confirmation. A model can be characterized without a target, and a mechanism
can fail while the model remains viable.

The numerical assessment usually starts with small systems. The agent
selects more expensive calculations according to the physical questions
that remain open and the available resources. A promising result on a
small system can motivate further work. If a calculation exceeds the
available resources, the associated question remains open.

Evidence distinguishes support direction, identification within the tested
hypotheses, robustness to analysis choices, and data adequacy. Supporting a
different legitimate TQFT is a scientific output: it requires affirmative
evidence for that interpretation, not merely a mismatch with the intended
target. A best match in a finite collection need not be an adequate match or
a unique identification. Missing data, unresolved alternatives, gapless or
symmetry-breaking explanations, and operational failures remain explicit.
Evidence for a topological sector coexisting with gapless modes is narrower
than evidence that a pure TQFT describes the entire low-energy theory.

Known constructions and generic-model search are complementary methods.
Construction anchors, few-body and local-space simplification, comparisons
between independent realizations, and tests of mechanism-guided versus direct
proposal are retained research questions. Experimental platforms are declared
restrictions of selected studies. Connecting theory, numerics, and experiment
is a confirmed knowledge-base objective; an experimentally implemented model
is not required for every lattice study. Distinguish the physical system, the
actual preparation/control/readout, and the proposition tested. Preparing a
state, simulating dynamics, measuring a response, and testing a Hamiltonian's
low-energy phase are different achievements, including on the same device.

Real-material studies will need their own material-to-effective-model
evidence. A later version may connect DFT with strong-correlation numerical
methods for that purpose; designing or implementing that chain is outside the
current version. Quantum-simulator studies instead need a checked relation
between the intended model or operation and the implemented controls and
measurements. Analog, digital, and combined implementations do not by
themselves specify which scientific claim was tested. The
[experimental knowledge requirements](../KNOWLEDGE_BASE_AND_GOVERNANCE.md#16-experimental-connections-and-future-material-extension)
preserve these distinct paths without enlarging the physical lattice contract.

The [realization design](../design/realization-protocol.md) develops these
requirements while leaving concrete protocols and interfaces for incremental
confirmation. Small-system ED provides valuable spectral, sector and geometry
evidence for its finite problem and an independent reference for DMRG.
ED before DMRG is a useful research route; applicable prior ED evidence can
be reused without requiring a new ED solve before each DMRG operation.
The [numerical research contract](../design/first-round-numerical-protocol.md#research-scale-method-choice-and-stopping)
separates method selection from implementation qualification. The
[roadmap](../ROADMAP.md) owns development order and release scope.

<a id="scientific-nonclaims"></a>

## Limits of the conclusions

The repository being executable does not imply:

- a new category has been discovered;
- a selected family or finite rank is completely classified;
- all external databases have been reproduced;
- a category is novel;
- a public database is released; or
- a microscopic realization has been established.

Every such claim requires its own frozen scope, terminal evidence, and review.

---

[Category data and physical predictions](../SCIENTIFIC_METHODS.md)
