# Braided TY E3 pre-S3 feasibility control

Date: 2026-09-04

## Outcome

Exact code commit `c7aa743996dd5c51866c08ffabe6939aa5cc390f`
extends the deterministic braided Tambara--Yamagami construction from
`V4=(Z/2)^2` to `E3=(Z/2)^3` through one dimension-general mathematical
owner. One fixed non-pointed rank-nine member materialized complete exact
`N/F/R`, passed the qualified verifier and SP2 identity, was published
atomically, and passed public reopen.

This is a bounded pre-S3 feasibility result. It is not an LLM run, campaign,
family-equivalence theorem, novelty result, external comparison, release, or
product claim.

## Denominator and refactor boundary

The exact labelled parameter denominator is

```text
28 symmetric nondegenerate 3x3 matrices over F2
x 2 Tambara--Yamagami tau signs
x 8 generator quadratic-refinement sign tuples
x 2 final braiding signs
= 896 labelled points.
```

An independent implementation enumerates all 168 elements of `GL(3,2)`,
pulls back both the bicharacter and quadratic refinement, and partitions the
896 points into sixteen orbits: eight of size 28 and eight of size 84. The
separate dimension-two control retains the established V4 64-point,
twenty-orbit result.

The former `search.braided_ty_v4` source is physically removed. Its successor
`search.braided_ty` owns one dimension-general elementary-2 group law,
bicharacter, quadratic refinement, Gauss sum, associator, and braiding
implementation. V4 remains the module-level compatibility surface; E3 is a
second strict constructor contract around the same formulas. A direct
64-member comparison against pre-change commit `7f0eb287` proves byte
identity for every complete V4 spec, and the full V4 positive and one-fault
negative controls pass.

The lifecycle inventory is now 62 live-core plus 625 claim-scoped executable
sources: 687 files and 285,336 physical source lines. Relative to P1-R115,
the live core grows by 355 lines and claim-scoped controls by 223 lines. No
second solver, verifier, identity, campaign, logging, persistence, or resume
framework was added. The repository remains far above the P1-R exit ceilings,
so this scientific addition does not defer contraction.

## Exact values and complete member

The independent exact-value control checks every sixteenth root of unity
against the existing algebraic serializer. It also checks both signs of
`1/sqrt(8)` using polynomial `8x^2-1` and the exact real-root ordering.

The fixed member uses the identity bicharacter matrix, positive tau sign,
three positive generator-delta signs, and positive epsilon sign. Its frozen
parameter ordinal is 480. The constructor emits:

- 88 fusion coordinates;
- 722 nonunit associator coordinates; and
- 71 nonunit braiding coordinates.

Before the independent verifier, the constructor checks 729 fusion
associativity instances, 512 identities in each bicharacter input, 64
quadratic-refinement products, 128 reduced hexagon identities, and the exact
Gauss-sum norm. These checks are defensive formula controls, not the category
verdict.

The qualified verifier independently reconstructs all 793 `F/R` values and
checks 101,952 scalar pentagons plus 16,272 scalar hexagons. That stage takes
13.646 seconds. SP2 then observes all 168 based-ring automorphisms and takes
71.125 seconds; it remains the dominant stage. The complete focused run takes
102.58 seconds, peaks at 4,889,444,352 bytes RSS, and records zero swaps. Its
13,229-byte transcript has SHA-256
`833afb452a38e7cdb46bba7d674bd16f2c8de991a49cfadc04eb3d7c9d9265c7`.

A separate public-entry execution retains the same fixed member outside the
checkout and passes a fresh-process reopen. It takes 110.15 seconds, including
15.456 seconds for verification and 83.837 seconds for SP2, peaks at
6,515,343,360 bytes RSS, and records zero swaps. The difference from the
focused run is observed resource variability, not a different parameter or
scientific route. The retained identities are:

- result
  `finite-symmetry-verified-category-sha256-91a5a6bddadc393221abd754ff55e3b7b47dc50c8b262eb3927f73e5dbb88099`;
- complete presentation
  `solver-proposal-sha256-f0d06f2b45fc292386bca0370bccb01688e574cbebeaa2dc53654bf4f587f1c4`;
- verification receipt
  `verification-receipt-sha256-1b81c3d2bca29a70e077b2d30fd49046ab3ef48c06dd8d00930c2868f2f37b81`;
  and
- SP2 identity
  `SP2-sha256-3c6aa848afab994e8a8ecfdf366c8b56cc070d41e74771581c952befc6f37b66`.

The result, complete-spec, and identity-kernel file SHA-256 values are,
respectively,
`37c39fbdb3813a9b78c780df9cfea258752abd95c80baa9996b0ca333f3146cb`,
`4044c93d60b1776818ec7d772f8b10cd8177d8dcc3c93ee55bce3d9ada7dc632`,
and `2958dacb879d769bdcc0cc9a25ca17e761b9078c910e4dfe68d82728eddf846e`.
The 14,496-byte retained-run transcript has SHA-256
`5361bf2ad9b4dd14b72fce2bed211aff9c99a8e7a92f503eaaebdc0f6a915868`.

The exact V4 regression takes 33.76 seconds, peaks at 1,042,644,992 bytes RSS,
and records zero swaps. Its transcript SHA-256 is
`05613eb1f78f37efb96f4656e981af2584a17f987bb3637f3cf170d026c84bb3`.

One earlier safe-copy launch failed before category mathematics because the
shared Julia depot was resolved relative to the nested checkout. It published
no result and no partial state was reused. The successful executions bind the
shared machine-local depot and the exact safe-copy project explicitly.

## Qualification and next decision

The complete clean-safe-copy development gate passes from the exact code
commit in 230.42 seconds with 2,898,395,136 bytes peak RSS and zero swaps. Its
229,688-byte transcript has SHA-256
`b978c2812ae53bd0f370ba27dcda829138ca9489e9907b9e92d12663ae8562e7`.
The shared finite-symmetry regression now accounts for all six supported
families, including E3 through the common completion/evidence dispatch; its
focused positive, mutation, atomic-publication, and production-vertical
controls pass in 32.45 seconds with 1,035,534,336 bytes peak RSS and zero
swaps.

The result establishes that a non-pointed rank-nine elementary-2 symmetry
proposal can reach a complete category without generic pentagon solving. It
also places the current cost boundary clearly: construction is below one
second, exact verification is about fourteen seconds, and SP2 consumes about
seventy-one seconds and most of the 4.89 GB peak.

Sixteen orbit representatives are computationally usable on this host, but
feasibility does not by itself justify a campaign. A naive sequential cover
would be roughly 27 minutes at the observed single-member wall time, and this
Tambara--Yamagami family is already theoretically classified. Before opening
S3, freeze a proposal question for which model selection has scientific
content, a matched deterministic floor, an explicit small budget, and no
permanent proposer share. If that review finds only arbitrary selection among
known parameters, retain E3 as a complete-category stress/control family and
choose a broader symmetry ansatz instead.

After closing this bounded node, resume P1-R with a whole-consumer map of the
remaining identity cluster. That refactor work is interleaved with P1-A; it
does not wait for R4 or for a future S3 campaign.
