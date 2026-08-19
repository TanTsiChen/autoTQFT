# Modular Route Selection Workflow

## Purpose

Select the strongest mechanically valid Modular path from finite-cluster
geometry, homology action, cut evidence, and ground-space stability without
routing from a lattice name, model identifier, angle label, or benchmark.

## Applicability

The model snapshot and lattice mapping describe a torus, the ground-space
dimension is selected or explicitly unresolved across sizes, and the geometry
adapter registry can enumerate candidate microscopic actions and cuts.

## Required artifacts

`model-snapshot-v1`, `lattice-mapping-v1`, and `ground-space-series-v1` are
required. Validated `mapping-class-operator-v1`, `cut-spec-v1`, and
`mes-basis-v1` artifacts are optional evidence.

## Produced artifacts

One `modular-route-v1` with the selected route or `UNRESOLVED`, every tested
microscopic action, the induced integer homology matrix, active/passive and
bra/ket conventions, cuts, modular word and its mechanically evaluated integer
matrix, exact parent identities, expected outputs, missing requirements, and
outcome.

## Algorithm stages

For each microscopic action, verify exact site permutation, local-space and
boundary compatibility, the action order, resolved Hamiltonian coefficient
invariance, cut mapping, orientation-preserving integer homology action,
projected ground-space matrix, and leakage. Route from the induced homology
matrix and evidence:

Each action stores measured action-power, coefficient-invariance, and
subspace-leakage errors next to their tolerances, plus cut-mapping and MES
alignment status. An action can be `PASS` only when every required status and
bound passes.

| Route | Required evidence | Result boundary |
| --- | --- | --- |
| `ORDER_4_MODULAR_S` | Passing order-four action inducing `S` or `S^-1` | Modular-S candidate only; orientation/inverse retained |
| `ORDER_6_MAPPING_CLASS_COMPOSITE` | Passing order-six action with a mechanically decomposed word | Composite mapping-class evidence; T/U separation may remain ambiguous |
| `TWO_CUT_MODULAR_S` | Two oriented MES bases with unique label alignment | Two-basis Modular-S |
| `THREE_CUT_MODULAR_S` | Three primitive cuts when two-cut alignment is ambiguous | Symmetry-independent Modular-S |
| `MAPPING_CLASS_WITHOUT_MES` | Valid action and projection but no MES interpretation | Mapping-class evidence without an S/T identification |
| `UNRESOLVED` | No complete route | No branch; list every missing requirement |

An angle is metadata. It cannot override a homology matrix or rescue broken
coefficient invariance. Excessive subspace leakage blocks mapping-class
interpretation.

## Numerical controls

Permutation, coefficient-invariance, action-power, subspace-leakage,
homology-integrality, MES-conditioning, and label-alignment tolerances are
explicit. They are independent of candidate topology and benchmark values.

## Validation gates

The selected action is one passing candidate; its stored determinant equals
the determinant of its homology matrix and is `+1`; order-four routing accepts
only `S` or `S^-1`; action-power, coefficient, and leakage errors remain below
their recorded tolerances; every parent hash replays; cut counts match the
selected path; the evaluated word matrix reproduces the selected homology
action; and expected output types agree with the route.

## Ambiguity and failure semantics

Several valid but inequivalent words or label alignments retain route
`UNRESOLVED` with outcome `AMBIGUOUS`, so no conditional branch executes.
Missing geometry, cuts, MES rank, exact action, resource capacity, or safe
leakage produces outcome `UNRESOLVED`. No route is inferred from lattice
family alone.

## Resource model

Routing itself is compact. Constructing MES bases or projected mapping-class
operators retains the cost and resource status of its parent workflow.

## Benchmark hook

The route artifact is sealed before any oracle opens. A benchmark cannot
choose a route, modular word, vacuum, chirality, or label alignment.

## Composition examples

`workflow-manifest-v2` composites use this artifact's `route` field to select
exactly one branch, while `UNRESOLVED` selects none. The final diagnosis waits
for the route group before consuming optional Modular evidence.

## Scientific source binding

Zhu, Sheng, and Haldane, arXiv:1305.2255v1, PDF page 3, paragraph beginning
"Specially", records the honeycomb `2 x 4 x 4` overlap as
`<Xi-II|Xi-I> = U S^-1` under that paper's pi/3 convention. This is a
model-and-convention-specific composite word, not a universal angle rule.
Zhang, Grover, and Vishwanath, arXiv:1412.0677v2, Section III and Eq. (12),
derive a three-bipartition Modular-S procedure without lattice symmetry or a
prior two-cut label assignment. These sources fix the route boundaries used
here; stored homology and convention data still determine each run's word.

## Implementation status

The selector workflow remains `specification_only`; no callable route engine
is promoted.
