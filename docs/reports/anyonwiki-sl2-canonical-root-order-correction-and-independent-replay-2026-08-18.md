# AnyonWiki `S+h` canonical-root correction and independent replay — 2026-08-18

**Audience:** scientific reviewers, exact-arithmetic implementers, and external-
validation maintainers

**Status:** implementation correction and current-snapshot candidate replay
passed; every source-truth, source-datum-validity, reproduction, mapping,
external-error, record-disposition, admission, release, writer, product,
census, novelty, genesis, and union authority remains false

**Purpose:** record why the earlier primary-only exact-value evidence was not
sufficient, the exact mathematical correction, the independent Julia/Nemo
replay, and the remaining boundary before AnyonWiki can contribute to complete
external scientific validation

## 1. Scientific decision

The correction is required. It is not optional compatibility work and it is
not an optimization. The project identifies a non-rational algebraic value by
its primitive positive-leading irreducible integer minimal polynomial and its
one-based position in the exact lexicographic order

\[
  (\operatorname{Re} z,\operatorname{Im} z).
\]

This order is part of the scientific identity contract in
[ADR 0020](../decisions/0020-exact-algebraic-root-identity.md). A computer-
algebra library's root-array order is not that contract. If the implementation
serializes the wrong index, two equal algebraic values can receive different
scientific identities and two independent solvers can appear to disagree.
Downstream hashes, mappings, equivalence checks, and database records would
then be unreliable even when the underlying algebra is correct.

The repair therefore keeps the accepted exact identity and changes the faulty
primary implementation. It does not change the identity to preserve old bytes,
and it does not make the independent implementation imitate the old output.

## 2. Defect exposed by independent replay

The first complete-record primary/independent join found a disagreement in the
`FR_6_1_4_5` source record. For the exact expression

```text
(1/sqrt(3*sqrt(5)/2 + 15/2)) * exp(-2*pi*i/3)
```

both implementations obtained the same algebraic number and the same minimal
polynomial, whose ascending coefficients are

```text
[1, 0, 15, 0, 180, 0, 675, 0, 2025].
```

The old Python/SymPy primary serializer assigned canonical index 1. The
independent Julia/Nemo implementation assigned index 3. Exact and diagnostic
inspection showed that index 3 is the correct position under the public global
`(Re, Im)` order.

The cause was a false implementation assumption: after separating real and
nonreal `ComplexRootOf` objects, the primary path treated SymPy's nonreal
sequence as globally ordered by real part and then imaginary part. For this
polynomial SymPy groups conjugate pairs in an order that is not the global
real-part order. The library behavior is valid for its own API, but it is not
the repository's canonical identity.

This is an autoTQFT implementation defect, not evidence of an AnyonWiki error.
It changes no source token, source assertion, source-datum equation, or record
disposition.

## 3. Exact correction

Let a real-coefficient square-free polynomial be `f`, and write

\[
 f(u+iv)=A(u,v)+iv\,C(u,v).
\]

For every nonreal root `z=u+iv`, its real part `u` is a real root of

\[
 R(u)=\operatorname{sqf}\!\left(\operatorname{Res}_v(A(u,v),C(u,v))\right).
\]

The corrected primary implementation computes this resultant exactly over
the rationals, isolates the real roots of `R` using rational intervals, and
assigns each nonreal root to its unique exact real-part interval. Nonreal roots
with different projected real-part ordinals are ordered by those ordinals. If
two distinct roots have exactly the same real part, their exact imaginary
isolating intervals are refined until ordered. Real roots and nonreal roots
are merged by the existing exact isolating-interval comparison, including the
possible equal-real-part case.

No floating approximation selects a root. Interval refinement has no fixed
iteration, precision, time, or memory cutoff. The adaptive interval width is a
proof procedure, not a scientific truncation. Missing exact backend support is
`OPERATIONAL_UNAVAILABLE`; it is never converted to a source mismatch or a
scientific verdict.

This canonical serialization order remains distinct from AnyonWiki's source
`Root[p,k]` convention. The source orders real roots and members within one
conjugate pair but does not order multiple conjugate pairs. The three current
families with that source ambiguity remain `TYPED_UNRESOLVED`. A canonical
internal order cannot invent missing source semantics.

## 4. Independent route and complete current-snapshot result

The independent path does not import the primary parser or primary receipt
builder. It independently:

1. reconstructs the selected source-occurrence inventory and physical page
   spans;
2. reparses the complete exact fusion tensor `N`;
3. proves the based-ring conditions and derives FP dimensions in Julia/Nemo;
4. translates those FP values into the public algebraic-root identity using
   exact `QQBar` comparison;
5. reparses every physical `S` prefactor, cell, and rational `h` token with a
   separately written Julia/Nemo kernel;
6. evaluates each complete `S_ab = P_block C_ab` value;
7. remints an independent complete-record receipt; and
8. joins only the exact mathematical projection with the primary receipt.

Focused evidence includes the defect expression above, six real source records
covering exact and unresolved branches, primary-parser poisoning after the
primary candidate is frozen, explicit disagreement, missing-closure, and
authority-escalation controls.

The frozen full harness then streamed the complete supported current source
domain and passed:

- 46 of 46 selected records joined;
- 97 blocks: 84 `PARSED_EXACT` and 13 `TYPED_UNRESOLVED`;
- 5,298 physical `S` coordinates;
- 410 `h` vectors and 3,048 `h` coordinates;
- 4,937 exact `S` coordinates and 361 typed-unresolved `S` coordinates;
- 360 `UNRESOLVED_SOURCE_ROOT_ORDER` residuals;
- one `UNDEFINED_FP_ALIAS`, one declared/physical shape mismatch, and one
  unsupported trailing source token; and
- exact global mathematical-occurrence uniqueness, while permitting shared
  content-addressed artifacts and identical source bytes.

After synchronizing the semantic profile's exact accepted-decision binding and
current implementation status, the current-byte ordered process-local join
digest was
`e40cd09b4de405630e239b72a6d7767d9b6fb87b6d72c318bd6a54b92bf3f9db`.
It is diagnostic evidence for this pinned run, not a permanent expected hash or
a database identity.

The current-byte full run took approximately 649.3 seconds. The Python process
reported an observed peak of about 339 MB in its platform units; the enclosing
process-tree measurement observed about 831 MB, with zero swaps. These are telemetry only.
They neither define a resource gate nor limit future rank, source, token,
polynomial, or database scope.

The harness retains one primary and one independent candidate at a time,
persists no candidate or join artifact, and emits PASS only after exact domain
exhaustion and all censuses close. Its runtime manifest binds selected direct
components, the Julia Project/Manifest, and the reported Julia/Nemo versions;
it explicitly does not claim a complete transitive release closure.

## 5. Supersession and authority boundary

The earlier 46-record primary-only full run remains useful evidence for source
coverage, physical counts, and residual discovery. Its canonical algebraic
value bytes and any identities derived from them are superseded wherever the
old nonreal-root ordering mattered. They must not be grandfathered into later
comparison, mapping, release, or database artifacts.

The new run proves only that two distinct implementations reconstruct the same
exact source-value projection or the same typed residual for every currently
supported record. Agreement is necessary for scientific validation but is not
source truth. In particular, this checkpoint does not prove that:

- the reconstructed `S+h` data satisfy the corrected fourteen-condition
  source-datum profile in the later
  [equation audit](anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md);
- a verified autoTQFT product reproduces the source datum;
- any based-ring isomorphism is compatible with the complete source/product
  data;
- an AnyonWiki record is correct or erroneous; or
- any complete record has one of ADR 0031's five dispositions.

## 6. Required next order

The next scientific work remains, with item 1's implementation status updated
by the 2026-08-20 successor checkpoint:

1. retain the implemented complete exact primary PARI/GP-or-SymPy validity
   candidate and separate Julia/Nemo replay plus their targeted
   `FR_6_1_0_14` assertion-level refutation; run and close the complete current
   410-pair proposition over every fully parsed record;
2. add the source-blind labelled exact product `s_EGNO`, translated `S_AW`,
   and twist projection plus independent replay;
3. compare over the complete exact dual-preserving based-ring-isomorphism
   fibre without heuristic pruning;
4. convert only released assertion-level results into inputs for the complete-
   item five-disposition assembler; and
5. rerun the complete three-source benchmark from a clean product genesis.

Unknown-category search remains downstream of this external scientific
benchmark closure. Performance work may amortize Julia startup and reuse exact
results keyed by complete scientific inputs, but it may not merge the primary
and independent mathematics, use approximate root selection, or reduce the
owed source domain.
