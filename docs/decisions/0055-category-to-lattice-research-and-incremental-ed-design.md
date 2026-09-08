# 0055 — Category-to-lattice research and incremental ED design

**Status:** accepted scientific direction and development principles, 2026-09-04;
concrete designs require incremental confirmation; no numerical qualification
or product activation

**Builds on:** [ADR 0004](0004-tqft-boundary-and-realizations.md),
[ADR 0005](0005-realization-production-topology.md),
[ADR 0007](0007-discovery-engine.md), and
[ADR 0015](0015-kb-federation-theory-realization-canons-spine-identity-schema-evolution.md)

## Context

The original project design already coupled category search and exact
verification to the search for physical realizations. Recent development has
concentrated on the category engine. Resuming realization work should preserve
that scientific objective while reviewing earlier numerical proposals against
concrete cases.

The physical question is whether a proposed lattice model has strong,
verifiable finite-size evidence for the low-energy TQFT associated with a
given verified category, or whether the evidence excludes that interpretation
within a declared scope or leaves it unresolved. Automation connects category
proposal and verification, target-conditioned model proposal, numerical
characterization, evidence assessment, and feedback.

## Decisions

### D1 — The unit is a scoped realization study

One study binds the required exact target data, TQFT interpretation, candidate
Hamiltonian, microscopic constraints, numerical question, and evidence scope.
It may start at a parameter point. Region stability and catalogue completeness
are separate claims.

Replace the global theory-complete prerequisite in
[ADR 0013 D3/D4](0013-scope-axes-v1-deliverable-master-ordering-and-certificates.md)
with readiness of the actual inputs needed by the selected study. This does
not weaken category verification or alter any existing classification claim.
Theory and realization development proceed independently.

### D2 — Keep scientific boundaries explicit

Retain category/model separation, specification/implementation separation,
raw-data/analysis separation, and exact/numerical evidence separation.
The numerical component can characterize a specified lattice problem without
a target comparison. Model-to-theory correspondences preserve the tested
scope and compatible alternatives rather than asserting an exact identity
from finite observations.

Reuse the four numerical evidence axes: direction, discrimination, robustness,
and data adequacy. Operational failures and implementation conformance retain
their own outcomes. Strong support requires affirmative evidence; a mismatch
need not identify the actual phase.

### D3 — Independence concerns acceptance, not absence of theory

Targets may guide proposals, observable selection, and preregistered study
design. Expected answers must not establish observed degeneracy, fix ambiguous
extraction choices, repair data, or alter acceptance after results are seen.
Retain adaptive selection history and separate exploration from confirmation.

Replace the universal theory-free battery and compulsory whole-catalogue
classification with qualified method domains and explicit, scientifically
motivated hypothesis sets. Preserve uncertainty about alternatives outside
the tested set and about categories indistinguishable by the observations.

### D4 — Mechanisms are optional and their claims are scoped

Effective theories may guide and explain research. Their unverified steps do
not determine numerical-quality acceptance or independently establish a
realization. A failed approximation does not by itself refute the model.

Refine the July effective-theory annotation policy: independently checked
exact subclaims retain their own evidence grade. Conditional exact results,
approximation control, and empirical adequacy remain separate. A combined
argument must expose premises and dependencies rather than promote an entire
mechanism through one checked step.

Construction routes and experimental platforms are configurable research
choices. They are not a universal hierarchy of valid targets or evidence.
Reproduction, a new realization, a new stable region, and a new phase are
different scientific contributions.

### D5 — ED first, with a narrow theory boundary

ED is the initial numerical scope; its results are assessed at their declared
propositions without requiring DMRG. Larger-size evidence may still be needed
for a stronger conclusion. DMRG is deferred.

Use a separate integration branch and worktree. Consume immutable category
results through reviewed public boundaries, with explicit producing and
reading versions. Do not import theory private helpers or use mutable files
from another development worktree. Keep correspondence evidence on the
realization side and theory grades unchanged.

### D6 — Confirm concrete design incrementally

This decision confirms objectives, evidence boundaries, and working
principles. It does not freeze package layout, artifact serialization,
Hamiltonian language, first target or geometry, observables, numerical
algorithms, thresholds, search quotas, or final acceptance profiles.

Prepare and review a concrete choice with the relevant bounded evidence as
development reaches it. Record the confirmed scope before relying on it as a
scientific implementation contract. Exploratory code and controls may inform
that discussion; neither prose approval nor a passing prototype qualifies the
whole numerical pipeline. Routine reversible work within an already confirmed
scope does not need repeated approval.

## Consequences and preservation

The current [realization design](../design/realization-protocol.md) owns the
requirements and open choices. The scientific overview, current architecture,
and roadmap retain their respective ownership. The separate scientific-goals
discussion draft is consolidated into these owners.

Earlier ADRs and scientific artifacts remain historical evidence. This
decision changes the realization activation prerequisite and the identified
overly general protocol rules; it preserves exact input qualification,
typed TQFT construction, scoped numerical evidence, and independent theory
and realization ownership. The old protocol's detailed algorithms and
construction coverage assertions are not implicitly accepted by this decision.

Implementation must resolve the documented MES ambiguity, momentum-
polarization normalization, and finite-size control questions before adopting
those methods. Method-specific literature and controls remain necessary;
no first numerical experiment or scientific result is claimed here.
