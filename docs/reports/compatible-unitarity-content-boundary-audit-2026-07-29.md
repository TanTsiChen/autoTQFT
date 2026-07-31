# Compatible-unitarity content boundary audit — 2026-07-29

**Status:** proposal-only scalar content-bound candidate implemented; not
released and not product authority

**Owner:** `T-UNIT-RIB`, ADRs 0022, 0026, 0032, and 0034

**Question:** what is already proved by the exact compatible-unitarity
primitives, what remains missing from the content-bound chain, and what is the
smallest next implementation that preserves the distinction between a supplied
positive witness and a complete existence decision?

## Scientific result

The repository already contains two useful exact mathematical primitives in
`Verify.jl`.

1. `verify_compatible_unitary_witness_v2` checks one supplied complete family
   of positive-definite Hermitian Gram blocks. It checks exact Hermiticity and
   Sylvester positivity, every complete associator isometry, canonical unit
   normalization, and, when a braided presentation is supplied, every complete
   braiding isometry. A positive result is a parent-unitarizability witness
   relative to the exact supplied parent presentation.
2. `verify_unitary_ribbon_child_v2` additionally reconstructs the exact
   Drinfeld-induced pivotal data for one balanced child. For an exact ribbon
   child, a nonpositive real or nonreal simple ribbon quantum dimension is a
   theorem-level obstruction. If all simple ribbon dimensions are positive and
   the complete parent metric witness passes, Galindo's theorem identifies that
   exact child as the unique unitary ribbon child of the bound unitary braided
   parent.

The primary-source hypotheses were rechecked against Yamagami Section 4 and
Galindo arXiv v3. Galindo v3 is the corrected 2024 revision. Theorem 3.2 gives
automatic unitarity of a braiding on a unitary fusion category; Proposition 3.4
describes the ribbon torsor by simple-object signs; Theorem 3.5 uses positivity
of all simple quantum dimensions to select the unique unitary ribbon structure.
Those results support the existing exact theorem-application path.

<!-- scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955 -->
<!-- scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3 -->

The current focused Julia baseline passes pointed `Z3`, a non-unit-modulus
scalar gauge, the two exact `Rep(Z2)` ribbon children, and the genuine-
multiplicity `Rep(A4)` metric before and after a non-diagonal non-unitary
`GL(2)` presentation change. Non-Hermitian, indefinite, incomplete,
associator-incompatible, and braiding-incompatible candidate metrics are
rejected.

## Content-bound implementation result

The in-memory primitive previously did not provide:

- canonical physical bytes for a complete metric presentation;
- a registered logical metric-witness identity bound to one exact ribbon
  child and its complete balanced parent presentation;
- a persistent validity proposition that replays both parent unitarizability
  and child identification;
- exact reuse of the already minted balanced, induced-pivotal, lineage,
  spherical, and ribbon identities;
- content-bound parser, primary-artifact, proposition, and subject components;
  or
- a claim-runtime relation verdict, released component, admission path,
  writer, or product profile.

The candidate now closes the first five items for complete
multiplicity-free scalar data. Its identity-domain, subject/artifact, and
component-registry semantic SHA-256 values are respectively
`e80a1cf91690db5133a8d217785c3a26425db0e8d3844c7951bed0107430b93d`,
`ebe5c4a776baaf8e03a4a5bbf8ec714e0ba9721deedbcf40f0fe6c3ad281ecd3`,
and
`5903b3041afc8add5d11a4dc3bb35b8b651ea2af008e9a10ab1809a3c24969a4`.
The last item remains open. The existing matrix primitive and its `Rep(A4)`
controls are retained, but matrix child identity remains blocked by general
matrix equivalence. The scalar candidate refuses rather than projects a
matrix block.

## Exact proposition split

Three propositions must remain distinct.

### Supplied parent witness

Given exact `F/R` and a complete exact Gram family `G`, does this particular
`G` make every fusion-space metric positive Hermitian and every associator and
braiding block an isometry? A negative result rejects this candidate witness
only. It does not prove that another compatible metric does not exist.

### Same-child compatible unitarity

Given a proved ribbon child and a proved parent witness, do the exact
Drinfeld lineage, twist, and simple quantum dimensions identify this same
child as the unique unitary ribbon child? This is the positive Stage-I claim
surface. The semantic subject is the existing exact ribbon-child identity; no
new category identity or metric quotient is required.

### Existence or nonexistence over all metrics

Does any compatible positive metric exist for the parent or child? A complete
answer is a real-algebraic existence problem. This content-bound slice does not
solve it. Failure of one witness, numerical optimization, a bounded ansatz,
or resource exhaustion remains `UNRESOLVED`.

An exact nonpositive real or nonreal ribbon quantum dimension is different:
after the ribbon child itself has been proved and identified, positivity in
every unitary ribbon category supplies a complete child-level obstruction.
That outcome may be `PROVED_INVALID` for compatible-unitary-ribbon status
without searching over metrics.

## Implemented scientifically complete slice

The implementation consumes:

- one proved-valid complete scalar balanced proposition;
- its freshly replayed balanced, induced-pivotal, lineage, spherical, and
  ribbon identity resolution;
- one explicitly named exact ribbon-child endpoint; and
- one dense exact scalar Gram value for every nonzero fusion channel.

It:

1. reject non-ribbon inputs as outside this profile rather than classifying
   them as negative compatible-unitary ribbon categories;
2. reject genuine multiplicity at the content-bound identity boundary while
   retaining the existing matrix mathematical checker;
3. replay the complete braided parent and balanced lineage;
4. replay the supplied Gram witness and same-child theorem application;
5. compare the exact induced-pivotal coordinates and ribbon quantum
   dimensions against the bound balanced proposition;
6. return `PROVED_VALID`, theorem-level `PROVED_INVALID`, or `UNRESOLVED` with
   the correct quantifier semantics;
7. reuse the exact existing ribbon-child identity instead of minting a
   synonymous subject; and
8. state explicitly that metric existence, metric-orbit enumeration, global
   refinement completeness, independent mathematical replay, release, and
   product authority were not computed.

The metric artifact is evidence, not a new categorical quotient. Distinct
complete supplied metrics may be retained as distinct artifacts attached to
the same exact child. This follows the accepted unbounded artifact-cardinality
policy and avoids introducing an unnecessary or scientifically unjustified
metric canonicalization problem.

Inside one Julia driver invocation, the exact parent metric result is computed
once and then supplied to the same-child classifier. The classifier still
reconstructs the complete Drinfeld lineage. Calling the public convenience
wrapper at that point had previously recomputed the same deterministic parent
equations and was not an independent check. The receipt names this exact-result
reuse explicitly. Registered entrypoints and fresh processes still replay the
complete chain.

## Required and executed controls

- `Rep(Z2)` with both exact ribbon children: both remain ribbon children, only
  the positive-dimension child is compatible-unitary.
- A valid positive child with a rejected candidate metric: the result is
  `UNRESOLVED`, never a negative existence claim.
- A non-unit-modulus presentation gauge with the exactly transformed Gram
  witness: the abstract positive result is unchanged.
- Exact-root data, missing/repeated/extra Gram coordinates, changed child or
  parent identities, wrong-profile references, same-profile malformed child
  payloads, noncanonical physical bytes, and mutated replay receipts.
- Genuine-multiplicity fail-closure at the scalar artifact/identity boundary,
  alongside the unchanged passing matrix `Rep(A4)` primitive control.
- Registry scope and digest mutations, release promotion, global-completeness
  promotion, and false registration of the still-missing claim-runtime
  additional-artifact relation role.

The final complete Python content-bound suite passed in 923.28 seconds. Phase
timings were recorded separately and were not acceptance thresholds: the
small exact compatible-unitarity Julia driver was about eight seconds, while
fresh balanced proposition and scalar subject/equivalence replays were roughly
29 and 46 seconds respectively. The focused Julia primitive suite also passed
22 pointed/gauge checks, 8 child-separation checks including the exact nonreal
obstruction branch, and 16 genuine-multiplicity `Rep(A4)` checks. The Python
suite additionally rejected changed balanced/ribbon endpoints, incomplete,
repeated, extra and reordered Gram coordinates, noncanonical bytes, a reminted
false global-completeness receipt, non-ribbon input, and scalar projection of
genuine multiplicity.

A substantial un-timed preamble revalidates the same immutable registry and
component closures through several adversarial public entrypoints before the
first scientific example is printed. Process observation showed active CPU and
low resident memory rather than I/O blocking. This is a later performance-audit
target: cached prevalidated immutable inputs may remove deterministic duplicate
work, but no registry, dependency, endpoint, or mathematical check may be
dropped to obtain that improvement.

The timing decomposition matters scientifically: most proposition latency in
this control is the exact balanced subject/equivalence chain, not the Gram
isometry equations. No time or memory observation changed a verdict or reduced
the tested coordinate universe.

The 2026-07-30 milestone pre-push audit detected that the nonreal-dimension
correction in `Verify.jl` also changed the recursive source closure bound by
component candidates v3--v10. The complete v3--v11 successor chain was
regenerated in predecessor order and every candidate now equals its committed
`expected_document()` under the fixed semantic digest. No component scope,
proposition, verdict, or authority changed.

The later strict-braided milestone changed the content-bound `db_schema.py`
and `Verify.jl` bytes while preserving the registered component roles and
contracts. The native pre-push gate detected the resulting closure drift. The
complete v3--v11 chain was again regenerated in predecessor order, and a fresh
process proved exact equality between every committed candidate and its
`expected_document()` under the new semantic digest. This remint changes only
the dependency-bound component identities; it edits no registered scope,
scientific proposition, verdict rule, or authority.

## Remaining work after this slice

The following remain separate:

- construction or exact solution of compatible metrics when none is supplied;
- complete positive-metric existence and nonexistence decisions;
- matrix child identity and general matrix equivalence;
- global refinement-child and metric-witness census/quotient completeness;
- independent mathematical replay and released theorem certificates;
- the claim-runtime additional-artifact endpoint relation validator;
- item-accounted legacy/external migration and three-source qualification; and
- admission, database writing, UMTC same-child conjunction activation, and
  product release.
