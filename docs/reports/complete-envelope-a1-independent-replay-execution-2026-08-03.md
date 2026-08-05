# Complete-envelope A1 independent replay execution — 2026-08-03

## Result

A standalone Julia implementation independently resolved the frozen old-A1
CR-1 archive and compared the complete reconstructed logical-root stream with
the frozen oracle byte for byte.  The run completed normally and published one
canonical receipt:

`complete-envelope-a1-independent-replay-sha256-76df79cf5608ff11c5b337b772d7acf9028d064d76192b81d7175602c8e89784`

The receipt is 4,561 bytes with SHA-256
`4f7b9afdb8cc392f7854c0cb76fd938ccb20a61a2977a53bc191b91bdd195b88`.
Independent exact-JSON parsing, canonical byte round-trip, receipt-ID
recomputation, and Draft 2020-12 schema validation all passed.  The receipt
contains no machine-local path.

After receipt publication, the dedicated independent-reader and execution-
boundary regression suite passed all 153 checks, including exact-parser,
source-substitution, graph, identity, oracle-position mutation, receipt,
single-traversal, environment, and no-authority controls.

This closes independent implementation and independent evidence only for
`cr1-old-a1-archive-closure-and-complete-logical-root-byte-roundtrip@v1`.
It is not a category-algebra replay, scientific verdict, category identity,
equivalence decision, admission, writer authorization, product result, or
released component/runtime result.

## Frozen input and exact accounting

The receipt binds:

- closure manifest
  `closed-artifact-closure-manifest-sha256-0c51db2b3620f5eae31b2ee240ba56d952e934e5e3453f93303599def92913e5`;
- logical root
  `complete-envelope-root-sha256-3a21124c82d952cbfe60a871747476a8e1b061a3fe0765c0cfdc5fcd61335bdb`;
- RuntimeContract
  `atlas-runtime-contract-v2-sha256-6a5798d0e20f76019ecec14a0c97846897bce7b25c850b4e5ca91b221c906a55`;
- profile registry
  `closed-artifact-profile-registry-sha256-2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262`;
- 121 artifacts and 586 typed dependency occurrences;
- 58 distinct complete identity nodes;
- one identity occurrence directly in the logical root, 523 nested identity
  occurrences, and therefore 524 closure identity-dependency occurrences;
  and
- exactly 6,942,387,135 reconstructed bytes with SHA-256
  `9f7dc2ce95449e748c01cd6a1552e5581a3f9774317cecfca935420b363e2780`.

The oracle comparison reports an exact byte match.  No caller profile handler,
prior verdict, prior receipt, parent-process capability, caller-supplied
result, or scientific cache was consumed.  Category algebra was not
recomputed.

## Independent implementation and runtime binding

The receipt binds four source members and their canonical source-bundle digest
`7ff06adedc5cd9a339d93608307bb12793fc9b736a3ea72f96f15ed8d0ffef93`:

- `prototype/jl/src/CanonicalIdentity.jl`:
  `d259957cf6b11e0d356529f605ecb05e6732b703b3d3437d54d4f9aa00e72e7d`;
- `prototype/jl/complete_envelope_a1_independent_replay.jl`:
  `f4ef73e32441672f1d42db28691ef88c3b8750f54adf162567fdfd9c21935639`;
- `prototype/jl/src/CompleteEnvelopeIndependentReplay.jl`:
  `d9e748c3de84cf154e266d9734bd98332f32a15daa13cbb89104d0fa116e0eca`;
  and
- the receipt schema:
  `800bd1cb01b41bd35f7b20e85f4210dd843f58479f5881a0837498f8529a3993`.

The standalone process used Julia 1.12.6 on Darwin/aarch64 with one Julia
thread, no startup file, no history file, and no `-L` or `-e` load/eval
command.  It loaded pre-hashed private exact-byte copies of the independent
reader and canonical-identity implementation before module evaluation, then
rehashed every bound source after the oracle comparison.  Python and the
archive's Runtime-selected reader were not loaded.  The active project bytes
matched:

- `Project.toml`:
  `7a42115c361ecb7b07a1730d433aa05a8cfcc63a5f5bb26bad0b8ef9181371c5`;
  and
- `Manifest.toml`:
  `cf539c9613515c851b95ecf04b25c2e7025ca45befd0594486bc882d6ded37dd`.

## Preflight accounting correction

An earlier launch stopped in the cheap preflight before entering the sole
complete oracle traversal.  The target had incorrectly compared the logical
root's direct occurrence count with the closure-wide identity-dependency
count.  The failure published no receipt and established no result.

The corrected boundary names and checks the two propositions separately:
the logical root has one direct identity occurrence, while the complete
manifest has 524 identity-dependency occurrences, of which 523 are nested.
The final source hashes above include that correction.  No validator was
weakened and no observed result was substituted for a compiled target.

## Diagnostic execution observations

The successful run reported 682.96 seconds real time, 678.61 seconds user
time, 6.07 seconds system time, maximum resident set size 720,158,720 bytes,
and peak memory footprint 605,996,232 bytes.  The process report recorded zero
page faults, zero swaps, and zero block output operations.  These measurements
describe this run only.  They are neither time or memory limits nor grounds to
narrow any scientific proposition.

## Authority boundary and remaining work

The receipt sets `independent_implementation` and `independent_evidence` true
only at the exact old-A1 closure/round-trip scope.  It keeps all of the
following false:

- released authority;
- scientific authority;
- category-identity authority;
- equivalence authority;
- admission authority;
- writer authority; and
- product authority.

The fixed registry's other 22 profiles were absent from the old capture and
remain typed unresolved in this historical implementation.  The successor
[fixed-profile and route replay](cr1-independent-profile-union-replay-2026-08-03.md)
implements those profiles and has now published independently bound current-A1
and representative ordinary-scalar receipts.  The old receipt and driver
remain bound to their original committed reader bytes; their compiled hash was
not advanced to the successor source.

Released effective-component/runtime-environment authority, immutable human
activation, canonical-support/C7 consumption of the now-tested
receipt-to-presentation-evidence candidate, successor claim assurance and
admission, exact category-canon membership, event/current-view semantics,
common assembly, and the single guarded writer remain separate open gates.
