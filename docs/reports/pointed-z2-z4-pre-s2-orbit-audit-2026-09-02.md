# Pointed Z2 x Z4 pre-S2 orbit audit

Date: 2026-09-02

## Outcome

Exact commit `8f485ac2` closes the bounded automorphism, sampled-identity, and
cost audit requested by the earlier
[constructor control](pointed-z2-z4-pre-s2-control-2026-09-02.md).

The finite parameter calculation finds 30 exact automorphism orbits in the
64-point `Z/2 x Z/4` quadratic-form cover. One nontrivial mate of the
designated control then traverses the existing complete `N/F/R`, qualified
verifier, SP2 identity, root-last publication, and public-reopen path. The two
sampled members receive the same SP2 identity at about 34 seconds per member.

This supports the domain as a computationally practical held-out S2
candidate. It is not a real-model calibration, source-blind search, complete
SP2 partition, external comparison, or novelty result.

## Exact finite parameter audit

The focused control independently constructs homomorphisms from the possible
images of the order-two and order-four generators. It checks every retained
bijection against all 64 group products and obtains exactly eight elements of
`Aut(Z/2 x Z/4)`.

All 64 constructor parameters have distinct exact quadratic-trace signatures.
Pullback by the eight automorphisms partitions those signatures into:

- eight orbits of size one;
- sixteen orbits of size two; and
- six orbits of size four.

The designated control orbit is exactly
`{p11-q1, p17-q0, p31-q0, p37-q1}`. The independent trace calculation for
`p11-q1` equals the trace materialized by the production constructor. The
real audit selects only `p17-q0` as a nontrivial mate; it does not execute the
remaining 62 source points or register a campaign family.

## Complete-path sample

Both `p11-q1` and `p17-q0` materialized complete rank-eight presentations with
64 fusion, 343 associator, and 49 braiding coordinates. Each passed the
qualified exact verifier, atomic publication, in-process reopen, and a second
fresh-process public reopen.

Their end-to-end member measurements were:

| Parameter | Elapsed seconds | Result |
|---|---:|---|
| `p11-q1` | 34.165337292 | `finite-symmetry-verified-category-sha256-1943cfc8250313a1eab1f9e2f2c2abde302fad628344df5ea070d72d927b62a4` |
| `p17-q0` | 34.544514458 | `finite-symmetry-verified-category-sha256-fff838a7c2a6ba923750e5390333398f8b5740488cd7141dce8a95e4b5d6a251` |

Both results contain identity
`SP2-sha256-5ad345327c30aff7147a9a3f77b81aec7d611925657c412e2f033aed15021d79`.
Two observations do not justify a uniform-cost or whole-domain ETA.

The current `p11-q1` `SPEC.json` and `IDENTITY_KERNEL.json` are byte-identical
to the earlier retained control. Its current receipt and result IDs differ
because the receipt binds the current exact runtime/verifier execution, not
because the complete presentation or SP2 identity changed.

## Retained evidence

The sampled results bind:

- proposals
  `solver-proposal-sha256-45efc4cacc6f9035cb90b3787c93902c183f4e4519626c1ebc018743190f5028`
  and
  `solver-proposal-sha256-30ff94b9ed6a3b0ea9c36197525a29360f7a3605cec5fea16a6d7f520268f560`;
- receipts
  `verification-receipt-sha256-320f4aca6891685246373ccbbc422d2b21df58e0443a0044fca0f3fa7271d9f2`
  and
  `verification-receipt-sha256-0ec13f6619d7b01a0152b0f891ca8abaa08cdb30fab469399808547d94d75515`;
- result-file SHA-256 values
  `4bdf4fba65ce282a253ad45bce54a96e17fcf74e7b21962443df046b634ba5e0`
  and
  `cb2e8742e83a8d30ffd20d660f0f2cd6a8f9f612fa3dc184278e171772a80021`;
  and
- transcript SHA-256
  `36d47c682d13273281f3d03a0fc995f667dbb1d56ce75ab143f94a0081b0fc7e`.

The reproducible entrypoint is:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_test \
  --julia --real-z2-z4-orbit-audit <fresh-output-root>
```

## Scientific boundary and next decision

Every result authority remains false. The exact parameter quotient is not a
computed full-domain SP2 partition, and one matched orbit does not license a
generic identity shortcut.

If real S1 later selects this held-out domain for S2, the consuming campaign
should bind 30 representatives to an explicit coverage map for all 64 source
parameters. That preserves the source denominator while avoiding known
automorphism duplicates. The S2 manifest, proposal budgets, deterministic
floor, and method mix remain unfrozen until real S1 supplies the missing
proposal-method evidence. No additional representative campaign should be
started merely to occupy resources while that decision is blocked.
