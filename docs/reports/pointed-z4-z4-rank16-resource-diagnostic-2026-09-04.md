# Pointed Z4 x Z4 rank-16 resource diagnostic

Date: 2026-09-04

## Outcome

One fixed nondegenerate pointed `Z/4 x Z/4` presentation was constructed,
exactly verified, assigned a Julia SP2 identity kernel, and independently
rechecked by the Python identity validator from exact source/preregistration
commit `529a61b2107d3b3abc77d12d0a03b8beeae0fb99`.

The mathematical path closes, but its current cost profile does not support a
rapid multi-member campaign. Construction took 1.27 seconds and qualified
verification took 25.41 seconds; generic Julia SP2 computation took 3,994.72
seconds, peaked at 14,411,464,704 bytes RSS, and emitted a 67,564,063-byte
kernel. All stages recorded zero swaps. The next scientific work is therefore
a fixed-workload SP2 algorithm/representation experiment, not a new
`Z/4 x Z/4` profile or campaign.

## Frozen diagnostic subject

No repository profile, schema, route, wrapper, or campaign was added. The
existing two-factor Braunling formula and its already supported exact eighth
roots directly materialized diagnostic parameter

```text
G = Z/4 x Z/4
p = [1, 1]
q01 = 0.
```

Its exact polar radical contains only the unit, hence the quadratic form is
nondegenerate. The rank-16 canonical spec contains:

- 256 fusion coordinates;
- 3,375 nonunit associator coordinates; and
- 225 nonunit braiding coordinates.

The constructor performed 65,536 exact cocycle pentagon checks and produced a
157,185-byte spec with SHA-256
`a085b16653a4b41740f44f69996356c4deaea0ee022eb6d1e123277929d722c6`.
Construction used 68,730,880 bytes peak RSS and zero swaps. An earlier launch
stopped before import completion because the system Python lacked the pinned
project dependency; it produced no spec and no state was reused.

## Exact verification

The qualified closed-scalar verifier reconstructed all 3,600 exact `F/R`
values, checked 1,048,576 scalar pentagons and 131,072 scalar hexagons, and
returned `PROVED` without invoking a solver. Its complete execution took
25.41 seconds, used 2,445,852,672 bytes peak RSS, and recorded zero swaps.

Retained diagnostic evidence includes:

- verification receipt
  `verification-receipt-sha256-b44ab29b829f2c059ae2dc2dceff62a8d0a7444ba0368c4dcde01b3bc95382cb`;
- receipt SHA-256
  `a2b71c4637ca0a1af9fde7e195a5621be8657b363c583f5cb747727f2ba26e77`;
- verifier-kernel SHA-256
  `97d476a55132b020b7690e05922a727ded2b8baed269a33f23f500492764198a`;
  and
- verifier transcript SHA-256
  `bdcb00278f5badacda4aad9e8f51be67372a3928b6b30e5a62bc23461247c822`.

This demonstrates that complete rank-16 pointed-category verification is not
the limiting stage on this workload.

## SP2 identity boundary

The generic Julia identity owner found based-ring automorphism order 96,
F-character-lattice rank 3,165, and joint F/R-character-lattice rank 3,390.
It minted
`SP2-sha256-eb733d5ed4fed082c863c6a2775750158b0ecf76e0594b6a1b375327afc1ee66`.
The 67,564,063-byte kernel has SHA-256
`bcc55e79c49c3bd956ac2a6cf2361dd8556f6331a893fbc59ac2d24aced5d719`;
the Julia transcript SHA-256 is
`e04235d2a87566c7d96c856bdfb48bd306c773f2336d1b254b8f83017fd4f7ba`.

Native stage output located the cost in `F_CHARACTER_LATTICE` and
`JOINT_CHARACTER_LATTICE`. Process samples placed their long internal work in
FLINT's dense integer SNF/HNF implementation. The F stage returned after
roughly half an hour; the larger joint stage and subsequent materialization
occupied most of the remainder. FLINT exposes no completed/total measure for
that inner call, so the logs correctly identify the mathematical substage but
do not invent a percentage.

The existing independent Python validator then accepted the saved kernel and
the same spec in 142.84 seconds with 2,786,033,664 bytes peak RSS and zero
swaps. It recovered the same automorphism order, lattice rank, and SP2 ID. Its
transcript SHA-256 is
`10b4edf0fb0a286fe52bfa2affd18d0646b7a7ed9049ff5f2515f18b18bb0cd9`.
Thus the scientific bottleneck is Julia kernel construction and the dense
kernel representation, not a disagreement between the two implementations.

## Parameter-space yield

A separate finite diagnostic enumerated all 256 exact quadratic traces and
all 96 automorphisms of `Z/4 x Z/4`. Every source parameter has a distinct
labelled trace. The action has 28 orbits with size histogram:

```text
2 x 1, 6 x 3, 6 x 6, 1 x 8, 10 x 12, 3 x 24.
```

The 3,373-byte orbit diagnostic has SHA-256
`cde18e7c0946658a84a69dbc8d64df1d636fea28aaeba9ffce96af71d5613d8b`.
This denominator is materially more informative than the five-orbit
`Z/3 x Z/3` control, but 28 direct executions of the measured generic identity
path would not be a rapid iteration loop.

## Decision and next experiment

Keep the `Z/4 x Z/4` campaign closed. Preserve this exact spec, verifier
receipt, identity kernel, transcripts, and producing Git commit as the fixed
performance baseline. The next experiment must improve the existing SP2
mathematics/representation rather than add orchestration:

1. separate canonical-layout, integer-kernel, HNF, saturation, invariant, and
   envelope costs on this fixed subject;
2. test the smallest exact alternative to the large dense saturation/identity
   payload while retaining independent replay and identical SP2 equivalence
   semantics; and
3. compare exact semantic output, runtime, memory, and failure behavior before
   changing any live identity rule or opening a campaign.

This diagnostic is not an atomically published search result and establishes
no source-blind discovery, full-family partition, model advantage, novelty,
external comparison, admission, permanent proposer share, release, writer,
product, resume, or other campaign authority. It adds no executable source and
does not change the current 62-live-core/629-claim-scoped inventory.
