# Honeycomb-Torus FCI Topology ED Workflow

## Purpose

Compose fixed-particle, number-conserving ED with reusable two-cut topology
workflows while preserving independent S, T, and TEE evidence boundaries.

## Applicability

The normalized model has a periodic two-sublattice honeycomb layout, conserved
hard-core particle number, explicit canonical bonds and translations, and all
required ED implementation capabilities are promoted. The strict `4x4`
rotation branch is optional and size-gated.

## Required artifacts

`model-snapshot-v1`; optional direct TEE additionally requires a compatible
multi-size entropy series. A single-particle Bloch identity precheck may be run
from canonical real-space bonds but is diagnostic and cannot read an oracle
until its own raw result is sealed.

## Produced artifacts

Unconditional typed artifacts end with Modular-S and its validation. Requested
and applicable optional branches may additionally emit mapping-class,
Modular-T, or TEE artifacts. Missing optional outputs may be absent only when
the run plan marks them unrequested or inapplicable; they may not be counted as
passed.

## Algorithm stages

Use the hard-core occupation and number-conserving action adapters, validate
both translations from resolved terms, enumerate all compatible momentum
sectors, solve and merge global low energy, apply the common ground grouping,
reconstruct selected states into one fixed-particle basis, generate the two
honeycomb cuts, evaluate fixed-particle purity and Renyi-2, find MES for each
cut, derive two-basis Modular-S, and run common quality checks.

When explicitly requested and exactly applicable, validate `Q`, emit a
mapping-class artifact, and run Modular-T candidate analysis. Direct TEE needs
multi-size or reviewed region-combination input. TEE from S is separately
labelled inferred.

## Numerical controls

Basis representation, residual/coverage, reconstruction, purity,
multistart/refinement, conditioning, rotation, and quality controls belong to
their owning stages. The old fixed bit convention is not global; every
implementation records its own mapping.

## Validation gates

Require site and translation bijections, channel counts and multiplicities,
Hermiticity, Bloch/real-space consistency when requested, sector-dimension sum,
global coverage, residuals, common-basis norms/orthogonality, cut coverage,
charge-block normalization, direct/tensor purity agreement, MES stability,
and raw/Lowdin/polar Modular-S records.

## Ambiguity and failure semantics

No expected doublet may choose states. A stable rank-two S/fusion result does
not select vacuum or chirality. The reviewed rotation may produce two
conjugate candidates; output `AMBIGUOUS` with both. A single `4x4` entropy set
cannot produce direct TEE.

## Resource model

The fixed-particle basis, sector eigensolves, common-basis vectors, and purity
kernels require explicit estimates and smoke-derived re-estimation. Resource
stops remain nonterminal.

## Benchmark hook

After all raw artifacts are transactionally sealed and hashed, selected
profile-specific oracles may be compared independently. They do not select a
sector, state, MES, vacuum, spin, or chirality.

## Composition examples

The two-cut S result can feed either modular quality or inferred TEE. The
rotation branch feeds T independently. A future multi-size series feeds direct
TEE without requiring T.

## Implementation status

The complete workflow remains `specification_only`.
