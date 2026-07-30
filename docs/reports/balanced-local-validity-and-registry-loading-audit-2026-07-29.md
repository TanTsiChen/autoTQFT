# Balanced local-validity and registry-loading audit

- **Date:** 2026-07-29
- **Scope:** proposal-only `R -> balanced/ribbon -> Drinfeld-induced pivotal`
  vertical slice, plus static registry predecessor loading on that path
- **Authority:** implementation and audit evidence only; no rule release,
  semantic child, enumeration, admission, writer, or product authority

## Outcome

The next ADR 0034 vertical slice is implemented without collapsing local
validity into semantic identity or global refinement completeness. It binds:

1. canonical physical bytes for one dense complete twist function;
2. one complete exact logical twist presentation bound to one exact logical
   `R` presentation;
3. a replayed positive `R` validity proposition for that exact parent;
4. every complete double-braiding block and the exact ribbon-duality
   classification;
5. the convention-locked Drinfeld reconstruction;
6. verifier-derived pivotal coordinates, never producer-supplied values;
7. a derived complete pivotal physical/logical artifact and the existing
   pivotal local-validity proposition; and
8. exact agreement between the ribbon predicate and sphericality of the
   induced pivotal presentation.

The proposition does not mint a balanced child, a ribbon wrapper, or an
induced pivotal semantic child. Those identities require their applicable
parent-stabilizer components. It also does not enumerate all refinements,
prove quotient completeness, decide general matrix equivalence, or establish
compatible unitarity.

## Scientific boundary

The local input is a dense exact scalar `theta[a]` for every simple object of
the bound `R` presentation. Omission has no zero or reconstruction semantics.
The local checker uses the accepted source-row/target-column convention and
tests the full matrix equation on every admissible channel,

```text
theta[c] I = theta[a] theta[b] R^ab_c R^ba_c.
```

A balanced presentation is retained when
`theta[a*] != theta[a]`; this classifies it as non-ribbon rather than
invalidating it. The accepted Drinfeld convention is

```text
egno-8.30__bartlett-pairing-fair__source-row-r@v1
j = u compose theta.
```

The checker reconstructs `u` from the verified parent `F/R` and fair duality
data, derives the pivotal coordinates, and replays every pivotal block. A
ribbon/spherical disagreement is unresolved implementation or convention
failure. A producer cannot supply an induced pivotal value because the
physical balanced schema has no such field.

This is the correct one-object local proposition for Stage I. The existing
global Smith enumeration, stabilizer quotient, lineage descent, and
completeness bundle remain separate and unchanged. They are mandatory only
for claims that quantify over the whole refinement set, including finite
census and product genesis.

## Identity and component surfaces

Three new artifact-layer profiles are registered:

- `balanced-coordinate-physical-blob-body@v1`;
- `complete-balanced-logical-coordinate-presentation@v1`; and
- `balanced-braided-fusion-category-validity-proposition-body@v1`.

Their proposal-only identity overlay has semantic SHA-256
`fbef1f5814e59c703eb3c93f791092eb179c80b72f34e1c704a62be049e15fa6`.
The balanced subject/artifact contract has semantic SHA-256
`80c347d0cd9a8165ec2faeeb894a19a4ae1f0985bcce931c4c1bea476be91df9`.
The content-bound parser, primary-decoding validator, and local-proposition
validator overlay has semantic SHA-256
`4ea693ffa8839c858c8bf0d88a413cef891597546097dd0f19e051967e144ecb`.

All three surfaces are proposal or release candidates with
`product_authority=false`. Their explicit blockers include an independent
balanced mathematical replay, balanced and induced-pivotal semantic-subject
resolution, general matrix equivalence, exhaustive refinement enumeration and
quotienting, compatible unitarity, runtime attestation, legacy dispositions,
claim-runtime wiring, and human immutable release review.

## Static registry loading defect

Before the balanced mathematics ran, a fresh import exposed repeated
recursive validation of the same immutable predecessor registries. In an
ordered control where `R` already imports its `N/F` dependencies, the measured
`R -> pivotal -> balanced` import path consumed approximately 76 seconds.
The expensive work was repeated schema/semantic reconstruction of unchanged
registry documents, not category mathematics.

The correction distinguishes two unlike obligations:

- a scientific validity proposition must execute its mathematical checker
  unless an exact transaction-local validation context was freshly issued;
- a static successor registry may refer to an immutable predecessor contract
  by its complete canonical bytes, accepted semantic SHA-256, schema, and
  registry version instead of recursively re-running the entire predecessor
  validation tree merely to name it.

The corrected artifact modules fully validate their current identity and
subject registries once, then select the complete new-entry set from those
same freshly validated documents. The corrected subject successors reject any
predecessor whose canonical digest, schema, or version differs from the fixed
binding. There is no global verdict cache, persisted context, digest-only
scientific proposition, skipped mathematical checker, or changed identity
payload.

In the post-correction ordered import control, measured times were 1.97, 6.15,
1.97, 5.87, and 11.19 seconds for `N`, `F`, `R`, pivotal, and balanced
respectively, approximately 27.15 seconds in total. Measurements are
diagnostic observations, never test thresholds or scientific budgets.

Because implementation source bytes changed while registry semantics did not,
the content-bound component registries v5 through v8 were mechanically
reminted. Their current semantic SHA-256 values are:

| Component overlay | Current semantic SHA-256 |
|---|---|
| v5 R local validity | `6dbf470ecf80d94b71381bca19d79a1c8f533a40feaa1f2b35509273feb56d23` |
| v6 scalar joint F/R subject | `fe8597bcefb936138b22fe20bd8ff11beb63cd9ab444cfc94937f677847d6e9b` |
| v7 pivotal local validity | `9b5d8f0b474ed09c93be0d0e97c6cdeb928f911da562e4397a298d5287a28070` |
| v8 scalar pivotal subject | `9020450b7ec73df6b2dbb3eea6c7fd2a27bbfe60590bf24c719c681138de0b43` |

This remint reflects dependency bytes and does not change a profile,
proposition, verdict, identity, scope, or release status.

## Mechanical controls

The balanced focused suite passes all of the following:

- the pivotal-indicator-sensitive semion reconstructs the fair duality factor
  `-1`, fair unit-channel braiding `i`, Drinfeld scalar `-i`, and induced
  pivotal coordinate `1`;
- the derived pivotal artifact and its exact pivotal validity proposition
  reproduce the coordinates emitted by the lineage checker;
- pointed `Z3` retains a valid balanced non-ribbon child and derives a valid
  nonspherical pivotal presentation;
- symmetric `Rep(A4)` exercises the complete genuine-multiplicity
  `N^{3,3}_3=2` path while semantic identity remains unresolved under general
  matrix equivalence;
- a complete but invalid semion twist produces `PROVED_INVALID` and no
  derived pivotal artifact;
- reordered physical entries preserve logical identity while changing the
  physical blob identity;
- incomplete, duplicate, outside-parent, reducible-root, noncanonical-byte,
  duplicate-key, wrong-parent, producer-induced-pivotal, registry, scope,
  authority, logical-remint, and proposition-remint mutations fail closed; and
- the three registered component entrypoints replay their exact scoped
  contracts and reject subject-resolution or released use.

The full focused suite passed in 332.53 real seconds. Runtime is recorded to
separate loading from mathematics, not to define admissibility.

The runtime changes also passed the complete upstream R-local, pivotal-local,
scalar joint-F/R subject, and scalar pivotal-subject regressions in 206.85,
167.61, 342.59, and 343.61 real seconds respectively. These suites retain the
noncommutative and genuine-multiplicity local controls, semion separation,
non-spherical retention, the exact `V4` parent-stabilizer partitions, and every
no-global-claim boundary. The measurements are observations only; none is a
timeout, acceptance threshold, or scientific scope limit.

## Subsequent status and remaining ordered work

Later on 2026-07-29, the separate multiplicity-free scalar semantic successor
identified one proved-valid balanced child under the exact braided-parent
stabilizer, resolved its verifier-derived pivotal presentation through the
fusion-parent stabilizer, bound both parents and the lineage edge, and minted
the accepted v2 ribbon wrapper only for the same balanced and induced
spherical endpoints. That later result does not retroactively give this local
validity proposition semantic or completeness authority; its boundary and
controls are recorded in the
[balanced scalar subject audit](balanced-scalar-subject-and-lineage-audit-2026-07-29.md).

Compatible unitarity remains a separate child-specific vertical slice. The
claim-runtime additional-artifact connection validator, global Smith
enumeration and exhaustive child quotient remain separate lanes, and general
matrix equivalence remains open. None of those obligations may be inferred
from either single-child result.

<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->
