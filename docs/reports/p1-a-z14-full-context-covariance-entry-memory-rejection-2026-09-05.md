# Z14 full-context covariance-entry memory rejection

Date: 2026-09-05

## Outcome

PRES11J is rejected on its preregistered memory gate. At frozen code commit
`e58c9a21d7b2f955845ec8cbc978320ff5ee6f84`, the repository context owner
returned all 224 unitary relations, all 784 rho-orthogonality relations, and
the single rho range relation. The unchanged compact range calculation
classified 499,408 matched contributions into 247,156 words, 31,052 ordered
coefficient pairs, 6,493 signatures, and 75,409 signature entries, then
reduced the result to scalar one. It entered the existing covariance block at
relation 1,009 of 1,793.

The range phase took 45.110102042 seconds. Maximum RSS was
11,866,849,280 bytes, above the fixed 9,703,620,608-byte ceiling by
2,163,228,672 bytes, or 22.29 percent. Worker swaps were zero, but the fixed
memory predicate already rejects the proposition.

The first covariance observation also exposed an
`UndefVarError: alphabet_size not defined` in the external probe callback.
That variable belongs only to the claim-scoped observation script; the
repository's exact Z1 and Z3 source controls had passed. This is therefore a
probe-preflight failure, not evidence for or against a covariance identity.
It does show that testing source-level callback events is insufficient: the
exact external callback used by a heavy run must execute on a small complete
context first.

PRES11J establishes neither a complete context nor any F tensor, artifact
bridge, category, verifier result, identity, novelty, model result, writer,
product, release, resume, or general-backend result.

## Interpretation

The retained PRES11I range-only process peaked at 8,373,862,400 bytes. PRES11J
used the same formulas and prefix but continued from the range phase into the
callback-rich covariance block inside one monolithic `_build_context` frame.
The 28 large rho adjoints are required by orthogonality and range but not by
covariance; nevertheless, their owning frame remains live. The covariance
closures and their Julia specializations also share that frame. The observed
11.87 GB peak does not prove which retained object dominates, but it is enough
to reject another unchanged monolithic run.

The next proposition is consequently relation-phase liveness separation, not
another accumulator, batch-size, arithmetic backend, or repaired replay of
PRES11J. It must preserve the exact equations, iteration order, and 1,793
counted relations while allowing range-only adjoints and callback state to
leave their natural scopes before covariance.

## Evidence

- candidate code commit:
  `e58c9a21d7b2f955845ec8cbc978320ff5ee6f84`;
- candidate tree:
  `87ff94fdd5734cf8438bc6bb748c8ffc20a8ae36`;
- exact input SHA-256:
  `6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`;
- source SHA-256:
  `416fc14fbfbd47cf8186e50107c05e5c98b3033793c63b19fb6511643fea0721`;
- focused-test SHA-256:
  `614814b9681887251b9ac21599ef27a3237db0192b16cf2d71f2b017b3949ec3`;
- external-probe SHA-256:
  `aff71d7718310e0822092c32a03c8cb663ffaf4670903e5807a93b3df586df5d`;
- run-log SHA-256:
  `ba97c66c817588354acd1bf541361bedf23f8a872696a0a7bc042c8bde7c1eb9`;
- terminal-status SHA-256:
  `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865`;
- external work key: `pres11j-z14-e58c9a21`;
- elapsed process time: 1,257.88 seconds;
- user/system time: 1,246.93/12.02 seconds;
- maximum RSS: 11,866,849,280 bytes;
- peak memory footprint: 9,171,969,264 bytes; and
- swaps: zero.

The run started from zero in one clean frozen worktree with one visible
persistent `tmux` worker and one read-only watcher. It reused no partial
computation. Dynamic observations had no verdict or resume authority. Both
processes reached terminal state and no PRES11J process remains.

## Next boundary

PRES11K may extract only two meaningful private relation phases from the
existing context owner: the rho-orthogonality/range phase that owns rho
adjoints, and the covariance phase that owns its observation callback. One
explicit collection at that boundary is allowed. No formula, relation order,
counted denominator, range evaluator, public API, persistence mechanism, or
compiler path may change.

Before any Z14 run, the exact external covariance callback must run through a
complete Z3 context and the candidate must pass the complete frozen-safe-copy
development gate. Only then may one from-zero Z14 full-context trial use the
unchanged prefix, 900-second covariance, 9,703,620,608-byte RSS, zero-swap,
zero-exit, and all-1,793-relation gates.
