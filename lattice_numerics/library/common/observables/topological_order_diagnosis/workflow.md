# Topological-Order Diagnosis Workflow

## Purpose

Synthesize blind spectral, finite-size, symmetry, competing-order, Modular,
and fusion evidence into a bounded diagnosis of two-dimensional gapped
intrinsic topological order on a finite torus.

## Applicability

The workflow is not a universal detector for SPT or invertible phases,
gapless topological phases, fracton orders, boundary-only phenomena, or
unreviewed symmetry-enriched size effects. It consumes only validated raw
artifacts; a benchmark is never a parent.

## Required artifacts

`ground-space-series-v1`, `modular-route-v1`, and a
`validation-report-v1` are required. `local-indistinguishability-v1`,
`boundary-twist-flow-v1`, `modular-s-v1`, and `modular-t-v1` are optional but
their absence limits the reachable diagnosis.

## Produced artifacts

One `topological-order-diagnosis-v1` with scope, outcome, confidence, typed
evidence summaries and parent IDs, supported topological data only,
competing explanations, missing evidence, and limitations.

## Algorithm stages

Replay every evidence field from direct parent hashes, then apply the ordered
evidence ladder:

| Outcome | Minimum interpretation |
| --- | --- |
| `TOPOLOGICAL_ORDER_NOT_SUPPORTED_BY_THIS_WORKFLOW` | This workflow's evidence disfavors a stable isolated multiplet or supports a competing local order; it is not a theorem excluding all topological order |
| `INCONCLUSIVE` | Size, coverage, resources, sector maps, fits, or Modular routing are insufficient |
| `ISOLATED_GROUND_MULTIPLET` | Spectral isolation exists, but ordinary order is not controlled |
| `TOPOLOGICAL_ORDER_CANDIDATE` | At least moderate stable series and no clear competing order, but reliable Modular data are absent |
| `TOPOLOGICAL_ORDER_SUPPORTED` | Stable multiplet, local-indistinguishability or robust twist evidence, and reliable S/fusion checks |
| `TOPOLOGICAL_ORDER_SUPPORTED_CLASS_AMBIGUOUS` | Support is strong and S/fusion are stable, while vacuum, chirality, or T/U class remains unresolved |
| `TOPOLOGICAL_ORDER_IDENTIFIED` | Stable series, controlled competitors, reliable S and T/U or equivalent data, fusion, dimensions, spins, and modular relations agree with all physical ambiguities resolved |

Store only topological data derived from raw parents. A topology candidate
document cannot fill an absent quantum dimension, fusion coefficient, spin,
vacuum label, chirality, or central charge.

## Numerical controls

Evidence-grade rules, fit policy identity, Modular quality policy, leakage and
conditioning tolerances, fusion near-integer policy, and confidence synthesis
version are recorded. Policy changes produce a new artifact rather than
mutating a prior diagnosis.

## Validation gates

All evidence IDs are direct parents; no benchmark report is a parent; an
inconclusive diagnosis propagates `UNRESOLVED`; spectral evidence alone cannot
produce identified topology; support requires a competing-order control plus
S/fusion evidence; class ambiguity retains unresolved T; a negative diagnosis
requires failed evidence or a supported competing explanation; an
inconclusive diagnosis enumerates missing evidence; and identification has no
missing required evidence and resolves dimensions, fusion, spins, vacuum, and
chirality.

## Ambiguity and failure semantics

Operational failure, resource exhaustion, absent routes, and missing evidence
remain `INCONCLUSIVE`. A closing gap, inconsistent dimension, or strong local
order can support `TOPOLOGICAL_ORDER_NOT_SUPPORTED_BY_THIS_WORKFLOW`, with the
explicit non-exclusion caveat. A unique small-size state is never an automatic
negative diagnosis.

## Resource model

Synthesis is compact. It never launches a missing ED, DMRG, MES, or twist
calculation implicitly; those remain separately planned workflows and retain
their operational status.

## Benchmark hook

After the blind diagnosis is sealed and hashed, a comparator may write a
separate report for dimensions, momenta, energies, MES bases, or Modular gauge
classes. Comparison cannot alter the raw diagnosis.

## Composition examples

The ED-first global composite invokes this workflow after its conditional
Modular route group. If ED cannot produce a sufficient size series, the result
is `INCONCLUSIVE` or `RESOURCE_UNAVAILABLE`; a DMRG continuation is a separate
future workflow.

## Scientific source binding

Zhang et al., arXiv:1111.2342v2, abstract and Sections II-IV, establish MES
bases and their transformations as a route to modular data from torus ground
states. Regnault and Bernevig, arXiv:1105.4867v2, abstract and flux-insertion
results, provide an FCI example combining degeneracy, charge-density-wave
checks, entanglement evidence, and spectral flow. These examples motivate a
multi-evidence diagnosis; neither supplies a universal sufficient criterion
or an oracle for a new model.

## Implementation status

The diagnosis synthesizer remains `specification_only`; no callable common
implementation is promoted.
