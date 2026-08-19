# Square-Torus Three-Cut DMRG Modular-S Workflow

## Purpose

Compose method stages, square-edge geometry, and common observable workflows
without embedding any model oracle.

## Applicability

An even square torus has horizontal/vertical edge degrees of freedom and a
validated DMRG path including replica-SWAP contraction.

## Required artifacts

`model-snapshot-v1` and normalized run plan.

## Produced artifacts

The typed artifacts listed by the manifest, ending in raw `modular-s-v1` and a
separate `validation-report-v1`.

## Algorithm stages

Execute the manifest DAG: mapped/MPO low-energy search, common ground grouping,
Gram orthonormalization, geometry-only three cuts, method-only replica-SWAP,
common deterministic multistart MES, common three-basis formula, and common
quality checks.

## Numerical controls

All DMRG, contraction, optimizer, conditioning, and quality controls are
versioned at their owning stages. No oracle controls them.

## Validation gates

Every parent hash and stage validation passes; cut roles, state order, and
ground-basis mappings remain reconstructible end to end.

## Ambiguity and failure semantics

Ambiguous ground grouping, ill-conditioned Gram data, failed restarts, or an
unsafe matrix invariant remains explicit and blocks a completed topology
claim.

## Resource model

Low-energy search and four-layer SWAP contraction dominate. Estimate both from
smoke evidence and probe required storage for temporary transaction pairs.

## Benchmark hook

After sealing raw and quality artifacts, an explicitly selected oracle may be
opened by the generic comparator.

## Composition examples

The toric-code built-in model satisfies the geometry facts but does not own
this workflow.

## Implementation status

`specification_only`.
