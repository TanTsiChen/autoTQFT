# Source-bound static-import cache pre-audit — 2026-08-04

## Scope

The passing C6-assurance baseline exposed a control-plane bottleneck before
any category mathematics: nested component/runtime validation repeatedly
parses the same repository-local Python bytes into an AST.  A read-only stack
sample confirmed `ast.parse`/Python compilation as the active hot path.  The
full source hashes, registry documents, runtime documents, profile callbacks,
and scientific evidence joins are not the source of this cost.

This increment may cache only the pure static-import syntax projection of one
exact source blob.  It must not cache a scientific verdict, registry verdict,
runtime verdict, dependency hash, file lookup, component binding, closure,
receipt, claim, or assurance result.

## Exact cache key and retained validation

The cache key is the pair `(repository-relative filename, exact raw bytes)`.
Its value contains only:

- the syntactically imported absolute module names;
- whether a relative import occurred; and
- whether a dynamic import call occurred.

Every caller still:

1. resolves and rereads the current repository file;
2. filters imported names against the current repository;
3. rejects relative and unregistered dynamic imports;
4. recomputes every dependency SHA-256 from current bytes;
5. reconstructs and compares the complete registry/runtime document; and
6. checks the fixed semantic digest and all authority boundaries.

If a source byte changes, the key changes and the AST is parsed again.  A new
static or dynamic import necessarily changes an already bound source blob, so
it cannot be hidden by a cached projection.  Cache eviction changes only
runtime.  The cache is process-local, nonserializable, and not persisted or
shared between clean replays.

This spends a small amount of memory to avoid duplicate CPU work; it is not a
time-for-space trade that slows computation, and no RAM or time budget changes
the accepted proposition.

## Required differential controls

The implementation must demonstrate mechanically that:

- identical filename/byte pairs invoke `ast.parse` once in one process and
  return identical projections;
- one changed byte produces a cache miss and a fresh parse;
- dynamic and relative imports remain fail-closed;
- dependency-byte mutation still invalidates the component registry;
- generated component/effective documents and the 49 profile descriptors are
  unchanged;
- source-bound Runtime candidates are reminted because the validator source
  byte changed; and
- scalar/A1 assurance behavior and every no-authority field remain unchanged.

The optimization is rejected if it changes any candidate registry meaning,
profile universe, mathematical trace, closure dependency, admission boundary,
or failure-to-non-verdict rule.

## Implementation checkpoint

The cache is implemented in the root static-import scanner and reused by the
v17 dynamic-import-aware closure scanner.  It stores only the three pure
syntax projections named above.  The focused test monkeypatches `ast.parse`
and proves one parse for an identical filename/byte pair, a fresh parse after
one byte-sequence change, and unchanged dynamic/relative-import rejection.
The existing temporary-repository dependency mutation continues to fail
closed.

Fresh-process generation on the same machine measured:

- component-v17: 1.14 s;
- effective-v17: 7.14 s;
- Runtime-v4: 367.41 s;
- component-v18: 1.49 s;
- effective-v18: 12.56 s; and
- Runtime-v5: 391.12 s, versus approximately 18 minutes for the pre-cache
  Runtime-v5 baseline.

The slower Runtime-v4 base remains a separately identified import/identity
validation cost and was not widened into this increment.  The cache therefore
closes the measured repeated-AST problem without claiming that all Runtime
control-plane cost is solved.

All source-bound descendants were reminted in dependency order.  The passing
bindings are component-v17
`cc54121251de30e50af2bb3066a90994e31946ac069ca7c8a36cbee1df76fa7f`,
effective-v17
`fd9b63d5b5d9b192ce20b2e0ee0c31ee4566c5e1ce8f285a75ee454e4bdc9227`,
Runtime-v4
`382af532c5ec1020425ce00bf1aaea9d7c767f6eda40db6bf7f52f4face49fe1`,
component-v18
`3c0212adb3832feff511d9f5dcfe5140d21dee230972962e0a976903f50223aa`,
effective-v18
`40a9b8e2cf774ec6902928b7a7f6c36801aeb6f24e32ac4eba3fc61de16c1c43`,
and Runtime-v5
`5994a26bd84eae64f20ef42dd2263eeb43c613ccd2a0df299159aa9fc539b64f`.
The 47- and 49-profile registry identities are unchanged because no profile
descriptor or validator meaning changed.

The final post-cache integrated differential completed normally in 1229.59 s
wall time.  Both the scalar two-receipt and A1 shared-receipt routes reproduced
the full unchanged candidate vertical: primary C7, compact `F -> R` closure,
fresh independent C6 mathematics, native 37/47-profile validation, and fresh
49-profile no-algebra assurance replay.  Cross-route evidence was rejected.
Every collision, missing-runtime, no-admission, no-C4/C5-reexecution, and
no-category-algebra control remained in force.  This closes the optimization
as an exact-semantics implementation improvement; it creates no new scientific
claim or authority.
