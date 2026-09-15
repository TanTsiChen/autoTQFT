# Complete conserved-sector spectrum qualification, 2026-09-12

Source `b871a011` adds public `compare_sectors` to join original retained
spectra for one identical physical Hamiltonian and charge definition. Exact
charge cardinalities account for every nonempty block. A complete, checked,
full-rank frame in every block establishes finite lowest-index coverage;
missing, failed or partially solved blocks remain explicit. Precision is a
separate assessment, and no manifold dimension or physical phase is selected.
The operation reads bound metadata without loading vectors or diagonalizing.

## Complete 3x3 experiment

The interacting spin-1 Hamiltonian from the preceding
[anonymous study](numerical-spin-research-2026-09-12.md) is unchanged. Its open
and fully periodic 3x3 instances each have 19 nonempty total-Sz sectors, from
-9 to 9. All 38 ordinary C jobs use standard real Hermitian LAPACK `evd`,
retaining every eigenvalue and eigenvector. The largest block has dimension
3,139; each boundary's complete union has dimension 19,683.

Both complete unions pass. Deliberately omitting the central sector leaves
exactly 3,139 unresolved dimensions and blocks unrestricted lowest-index
claims. The test preserves that incomplete result alongside the full union.
Cross-sector degeneracy is retained. A prefix cutting it does not acquire
resolved state precision merely because every sector has been solved.

The independent reference reuses the preceding post-freeze QuSpin Hamiltonian
bytes and their verified physical-coordinate adapter. Every block is again
diagonalized completely to obtain all reference columns. Neither the original
low-vector reference nor an arbitrary subset substitutes for the complete
requested eigenspaces. The QuSpin physical construction is independent;
LAPACK is shared and is not an independent solver implementation.

All **38/38 blocks and 39,366 returned state columns** pass. The original fixed
comparison tolerances remain energy 2e-10, subspace 1e-7 and cluster separation
2e-10. All 24 requested gap estimates contain the corresponding complete
reference gaps; these floating estimates are not certified intervals.

| Quantity | Largest discrepancy |
| --- | ---: |
| Independent Hamiltonian entries | 0 |
| Every ordered energy | 1.43e-14 |
| Complete eigenspaces | 7.26e-13 |

All 693 frozen research files remain unchanged by spectrum comparison and
public reopen with eigensolvers, compilation and array loading disabled.
Original QuSpin reference files also remain unchanged. Subsequent independent
vector comparison loads arrays explicitly and retains its own complete
reference columns; this is separate from the metadata-only public operation.

## Cost and actual parallelism

The pool allows eight threads and 6 GiB, with each job granted four threads
and 3 GiB. Admission deferral and later explicit submission preserve each
original request. Startup and periodic reviews read numerical progress, not
only process liveness: 88 review records retain 2,926 progress events.

The complete batch, planning, collection and frozen reopen take 56.32 seconds.
Two actual jobs overlap. The largest single-job sampled RSS is 778 MB; the
central-block upper estimates are 2.13 and 2.17 GB, above the measured peaks.
The two central jobs take 3.32 and 3.29 seconds each. No elapsed estimate or
observed resource threshold terminates a computation.

Four allocated threads do not imply four busy cores. The largest sampled
single-job peak is about 1.56 CPU cores; the largest whole-job average is
about 1.03. These short finite blocks qualify overlapping C execution and
allocation/observation, not four-core scaling or a backend performance winner.
The separate complete-vector reference takes 16.31 seconds and peaks at
809 MB with four allocated threads. Its work and execution scope differ.

## Shared consumers and remaining work

The implementation passes 155 affected Python tests, the final seven public
controls after source-binding review, TypeScript build and all 53 DSH tests
on the frozen numerical source. These include an actual scripted numerical
profile using complete/incomplete unions. Ordinary G0/G1 also pass on that
source. A receiving checkout must qualify the independently advancing
full-chain interfaces separately.

Work key `numerical-ed-release-_jba1xca` retains both complete calculations,
independent references, log reviews and costs. The C driver hash is
`69dcb7beb9fb50a20baf3bda3ed9a27949d644781856ce5786bac6c4c85b4ea6`;
the reference driver hash is
`55d823a483e62ecf79b9f43aaebc38e70f5a2e1d775a0158796b16f93dd5d733`.

This closes the selected complete-sector union and actual 3x3 integration
qualification. It does not qualify unsolved or partial sector unions, merge
state frames for measurements, resolve the original difficult fine-direction
counterexamples, or establish interacting path/modular physics. Useful blind
research continuation and broader measurement qualification remain required
before general numerical release.
