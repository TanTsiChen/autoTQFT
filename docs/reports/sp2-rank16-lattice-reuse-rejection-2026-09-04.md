# Rank-16 SP2 lattice-reuse rejection

Date: 2026-09-04

## Outcome

Process-local reuse of the canonical orbit context and F/joint character
lattice bases is exact, but it is not a useful optimization for the current
rank-16 SP2 producer. Two separate optimized single-member baselines took
2,118.63 seconds in total. The shared-context two-member run took 2,103.32
seconds, only 15.31 seconds or 0.72 percent less, while peak RSS rose to
25,670,664,192 bytes from the larger single-member baseline of
15,709,208,576 bytes, an increase of about 63 percent. All runs recorded zero
swaps.

The candidate is therefore rejected from the live implementation. Commit
d76ae1be5c3b2e7b9d25c55d2d6fed3ced49ea7e restores ScalarIdentity.jl and
scalar_identity_test.jl exactly to their preregistration state. The candidate
commits and external evidence remain available, but no cache API, persistent
state, resume behavior, or campaign route remains in current source.

## Fixed subjects

Task T-SP2-R16-PERF2 was preregistered at commit
9b4b770c. It fixed two complete pointed Z/4 x Z/4 presentations from distinct
parameter orbits:

- p11-q0, spec SHA-256
  a085b16653a4b41740f44f69996356c4deaea0ee022eb6d1e123277929d722c6;
- p13-q0, spec SHA-256
  5e4c5c918686e75556100bef27bf82d2b9b276413fd8c32968d6d1b2f5f815d9.

Both have the same exact labelled based ring, 256 nonzero N entries, 3,375
nonzero F coordinates, 225 nonzero R coordinates, and the same support
patterns. Their F values agree, while 128 R values differ. Thus they have the
same fusion parent but distinct braided subjects.

The p11 reconstruction is byte-identical to the original fixed diagnostic
spec. The new p13 presentation independently passed 1,048,576 pentagons and
131,072 hexagons with receipt
verification-receipt-sha256-90a3595b1e7b6fc92964482425a67d1462adbf2461992f74fbb0bb4566eff149.

## Candidate and the rejected first key

The first local candidate, commit 1c208063, used a support-index tuple as the
cache key. Its first real rank-16 call exposed a Julia inference warning over
an NTuple of length 3,375. That run was stopped before producing output and
is retained only as rejected diagnostic evidence.

Commit 28498d977f98920dc88b25f78cd966ef9bb9a331 replaced that key with a
compact immutable binary string. Low-rank byte differentials and the complete
finite-symmetry vertical passed without the warning. The candidate remained
strictly process-local and accepted a prepared context only when exact
labelled N, lattice-canonicalization version, and support keys agreed.

## Complete differential

| Measurement | p11 single | p13 single | shared pair |
| --- | ---: | ---: | ---: |
| elapsed time | 1,029.39 s | 1,089.24 s | 2,103.32 s |
| peak RSS | 15,603,040,256 B | 15,709,208,576 B | 25,670,664,192 B |
| swaps | 0 | 0 | 0 |

The shared run measured its members separately:

| Stage | p11 cache state and time | p13 cache state and time |
| --- | ---: | ---: |
| prepared orbit context | 153.722 s | reused validation, 0.000592 s |
| F character lattice | 1 miss / 96 hits, 266.125 s | 0 misses / 97 hits, 288.882 s |
| joint character lattice | 1 miss / 96 hits, 388.978 s | 0 misses / 97 hits, 395.631 s |
| complete member | 1,107.602 s | 987.981 s |

Zero misses did not reduce either second-member lattice stage. The expensive
work is therefore not the now-optimized integer-kernel basis construction.
It is dominated by exact invariant evaluation, repeated support handling, and
repeated serialization/comparison of a very large common lattice signature
across all 96 based-ring automorphisms. Retaining the prepared basis also
caused the unacceptable memory increase.

## Exact output and independent validation

The p11 candidate output is byte-identical to its optimized single-member
baseline: 67,564,063 bytes with SHA-256
bcc55e79c49c3bd956ac2a6cf2361dd8556f6331a893fbc59ac2d24aced5d719.

The p13 candidate output is byte-identical to its new single-member baseline:
67,546,229 bytes with SHA-256
315de5f3685395dc9109514546d718efeb08f99b43b3ff9c23214d11d67690e2.
Independent Python validation accepted its complete lattice and recovered
F rank 3,165, joint rank 3,390, and
SP2-sha256-d4bf8e92efc949cc6f4736c9f66cbaf4ca63df2be2a38f425e2599e171a8f2f1
in 141.20 seconds with 1,782,235,136 bytes peak RSS and zero swaps.

The complete shared-run transcript has SHA-256
3376a651cb6baeb0940162ff8c53675b1a30eb4a10a81e58b5af5e4b9cd96561.
The byte-differential transcript has SHA-256
6992d2cf3feeeae5e81f0fc9ae4cf9ab13e3450c9dfaca0ad63ba957d6bd709d,
and the independent Python transcript has SHA-256
b806b5a40cceda55d887cff86983087b779b039a777ba9a75ba67eebf94bdfad.

## Decision and next experiment

Do not promote process-local lattice reuse and do not open a Z/4 x Z/4
campaign. The next bounded SP2 experiment should keep the same exact subjects
and current identity bytes, but stream the automorphism-orbit minimum and
factor common support/lattice material so that it is serialized once per
distinct layout rather than once per orbit candidate. It must not introduce a
new identity format or persistent cache. Promotion still requires
byte-identical outputs, independent Python replay, lower time and memory,
low-rank mutations, and a clean exact safe-copy gate.

This negative performance result grants no proposal, category, equivalence,
novelty, exhaustion, admission, release, writer, product, resume, campaign, or
other scientific authority.
