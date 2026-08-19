# Torus Ground-Space Degeneracy Workflow

## Purpose

Infer a finite-system numerical ground group from validated low-energy evidence
without importing a theoretical degeneracy.

## Applicability

Both noncontractible directions are periodic, and the input covers all states
that could belong below the proposed separation. ED and DMRG may both supply
the input, but method-specific coverage limitations remain explicit.

## Required artifacts

One `low-energy-spectrum-v1` artifact containing ordered energies, residual or
convergence evidence, state mappings, coverage status, a declared clustering
policy, and at least one state above a candidate group unless the complete
finite Hilbert space is exhausted.

## Produced artifacts

One `ground-space-v1` artifact with numerical dimension, member indices,
energy spread, separation to the next state, clustering criterion, coverage
limitation, and `PASS`, `AMBIGUOUS`, or `UNRESOLVED`.

## Algorithm stages

Validate ordering and coverage, apply the declared energy-clustering criterion
to contiguous low-energy states, require evidence for the first excluded
state, and retain every competing grouping allowed by uncertainty. Loop or
sector diagnostics may characterize members but may not force the dimension.

## Numerical controls

The clustering tolerance states scale, norm, source, and role. It is not read
from a candidate topology or benchmark. Residual and convergence uncertainty
must be small enough to support the observed group separation.

## Validation gates

Energies and mappings are finite and aligned; every member passes its method
gate; coverage is adequate; the reported spread and next-state separation are
recomputed; and the input contains no silently omitted sector or candidate.

## Ambiguity and failure semantics

Overlapping uncertainty intervals, inadequate coverage, or no observed state
above the group yields `AMBIGUOUS` or `UNRESOLVED`, never a forced dimension.
A resource or convergence failure is not evidence against degeneracy.

## Resource model

The workflow is compact post-processing over a validated spectrum. State
payloads are read only when a diagnostic explicitly requires them.

## Benchmark hook

After sealing, a comparator may test the inferred dimension and energies. An
expected dimension never changes clustering or search termination.

## Composition examples

An ED sector merge or a multistart DMRG candidate search can both feed this
workflow and then provide the resulting ground-space artifact to MES search.

## Implementation status

The scientific contract is `specification_only`; no callable common
implementation is promoted.
