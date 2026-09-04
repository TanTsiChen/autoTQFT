# P1-R114 orphaned batch-identity-root contraction

Date: 2026-09-04

## Outcome

P1-R114 removes two claim-scoped Julia batch entrypoints that no current
runtime, gate, test, task, or process consumes. Their former Python consumers
were already removed by earlier mainline contraction. The cut removes two
executables and 433 physical source lines without adding a wrapper or a new
batch framework.

The exact candidate commit is
`cd3f789a9c292cd547f19b2756aeab51fca392f9`. The initial report recorded its
lifecycle inventory as 62 `live-core` and 627 `claim-scoped` executables: 689
sources and 285,911 physical source lines. A fresh exact per-file recount
corrects the line total to 285,973; the source/file partition and every
experimental conclusion are unchanged. The repository therefore remains
above the P1-R exit
ceilings of 300 executable sources and 120,000 lines.

## Selected boundary

The removed roots are:

- `prototype/jl/scientific_scalar_family_identity_driver.jl`, 230 lines,
  SHA-256
  `78ca81a8cf48a71a4d737aaf0e59a7ee887e615fad816ce0f9751d9bb7e99d5a`;
  and
- `prototype/jl/own_canon_scalar_reference_identity_batch_driver.jl`, 203
  lines, SHA-256
  `998ea7a15ea25144756d83e17401f1feea4d9a388ea36a5709d6c96334242716`.

The sorted path-and-hash manifest has SHA-256
`9ffd871a912b686bed74427463b5dbfce2e7b50da01d25264554e86ac10bc240`.
At pre-cut commit `5f5728f6b78ce9a81a04685269f35d5537c5af82`, repository-wide source,
gate, task, and process searches found no consumer beyond each root's own
usage string and lifecycle row.

The first root reused a based-ring context and fusion parent but recomputed
the expensive character lattices for each member. The second belonged to a
separate own-canon reference stack whose index consumer is absent. Neither is
the current complete-category identity path, so reviving either would create
a second framework rather than implement the next measured optimization.

The retained live path remains
`prototype/jl/scalar_identity_driver.jl` with `src/ScalarIdentity.jl` and
`src/CanonicalGaugeLattice.jl`. Claim-scoped `Spine.jl` and
`ScalarOrbitIdentity.jl` also remain because current Atlas, C7, and other
named consumers still use them.

## Non-weakening evidence

Before and after the cut, the same controls passed:

- live scalar identity exact IDs, relabelling, complete-coordinate, and
  progress checks;
- retained Spine v2 ring-isomorphism and complete-preimage checks;
- Python canonical-N, identity/preimage, closure, atomic-set, and collision
  checks; and
- the five-family finite-symmetry production path through complete exact
  `N/F/R`, qualified verification, SP2 identity, atomic retention, and public
  reopen.

The four pre-cut transcript SHA-256 values are
`5463a947e6b99f9218b36230dd1919737c751c90c1e98717dde0604eabc8ec72`,
`2eec3b351527213cba557073efbb558e9becfda797a6ed11f737e1f8123f7528`,
`c116279a8680be67212a2a06110898546d6c5e02cab7010d950de4dcc889d055`,
and `b4306678a83f0fb07dbfd57b1417b4b48189601a781e89c9ee6b35981a818946`.
The corresponding post-cut values are
`1d4090eb241c3e402a6ca5e85c316e085f876ea1d150f8461bf18f6dfdd0ef52`,
`aa274ff0bfda59b9d422b0408d2bc3e8b4746ebbd76f87585e97034ffb67dc25`,
`22d989f99bff9634fba0a6f1e9769231138719cd020d5f3b0f099686d2fab3ce`,
and `ef48fbe5e2551440d3d84fccc42681e8e03915b17d94062f51c26fd021ce68f8`.

Finally, the complete clean detached development gate passed from the exact
candidate commit in 214.86 seconds with 2,813,296,640 bytes peak RSS and zero
swaps. Its 229,647-byte transcript has SHA-256
`76b32dc723a59e7abbc2f9f0bf1ebbc9580bf9fa46c7061b453cd6464d2629dc`.

## Scientific boundary and next work

P1-R114 changes no `N`, `F`, or `R` datum, verifier rule, canonical lattice,
SP2 identity, retained result, or authority boundary. Historical evidence and
the exact producing revisions remain in Git.

The next P1-A performance proposition stays in the live `ScalarIdentity`
route. It should first compare two complete members with the same canonical
based ring and support in one process against independent single-member
baselines. Reuse is admissible only under an exact key that binds the based
ring, support pattern, and lattice canonicalization version, and only if both
outputs remain byte-identical with measured time/RSS benefit. It is neither
persistent resume state nor permission to change the identity format.

No category, equivalence, novelty, exhaustion, admission, release, writer,
product, resume, campaign, or other scientific authority follows from this
repository contraction.
