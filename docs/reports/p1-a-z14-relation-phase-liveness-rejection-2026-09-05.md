# Z14 relation-phase liveness and covariance performance rejection

Date: 2026-09-05

## Outcome

PRES11K is rejected on both preregistered resource predicates. At frozen
candidate `3a71d4703217f717d71cd118f0348b33a490e2a3`, the exact 1,009-relation
prefix returned: all 224 unitary relations, all 784 rho-orthogonality
relations, and the rho range relation. The range calculation again classified
499,408 matched contributions into 247,156 words, 31,052 ordered coefficient
pairs, 6,493 signatures, and 75,409 signature entries, then reduced the result
to scalar one.

The covariance tail returned 663 of its fixed 784 relations before the
external gate failed closed at total context check 1,672. Those returned
relations comprise 332 alpha-rho identities and 331 rho-alpha identities in
the unchanged alternating order. No returned exact identity failed, but the
remaining 121 covariance relations were not evaluated and the context is not
complete.

Covariance reached 901.567083334 seconds against its fixed 900-second limit.
The worker then exited with status one after reporting
`status=PERFORMANCE_REJECTED stage=CONTEXT_CHECK_1672`; this was a controlled
performance rejection, not a crash or mathematical counterexample. The
rho-orthogonality block took 176.843337458 seconds and the range took
49.973621375 seconds. The complete through-range prefix passed its fixed time
checks before covariance began.

Maximum RSS was 10,980,802,560 bytes, above the fixed 9,703,620,608-byte
ceiling by 1,277,181,952 bytes, or 13.16 percent. Worker swaps were zero. This
memory predicate had already rejected the proposition before the covariance
time predicate fired.

PRES11K establishes neither a complete context nor any F tensor, artifact
bridge, category, verifier result, identity, novelty, model result, writer,
product, release, resume, or general-backend result.

## Liveness result

The candidate moved rho adjoints into a private orthogonality/range function
and covariance observation state into a private covariance function, without
changing the equations, their order, or the 1,793 counted relations. It set
the coefficient-image argument to `nothing` and requested one full collection
between the two calls.

The external probe measured both sides of that boundary. At range return,
current RSS was 10,065,215,488 bytes and process high-water RSS was
10,980,802,560 bytes. At covariance entry, current RSS was 10,065,297,408
bytes and the high-water mark was unchanged. Thus there was no immediate
operating-system RSS reduction at the explicit boundary. This observation
does not prove that Julia objects remained live: freed heap pages may remain
resident and be reused. Covariance did not raise the process high-water mark,
which is consistent with reuse, but the already incurred range peak still
fails the fixed gate.

The observed peak is 886,046,720 bytes, or 7.47 percent, below PRES11J's
11,866,849,280-byte peak. That cross-run observation is not promoted to a
causal speed or memory claim; PRES11K also repaired and fully preflighted the
external observer and added explicit resource landmarks. The fixed acceptance
predicate, not a favourable comparison, determines rejection.

## Observability and next experiment

PRES11K made the covariance tail non-opaque. Dynamic reports located returned
relation counts 207, 383, and 627 at approximately 241, 541, and 841 seconds
after covariance entry. These observations were sufficient to predict the
time-gate failure before it occurred. No individual covariance relation
formed an hours-long black box.

The detailed source callback nevertheless admits 10,192 active calls and
8,232 inner 64-match batch calls over a complete tail. PRES11K does not
establish that this instrumentation caused either failed resource predicate,
but it shows that such fine granularity is unnecessary for this workload. The
next differential may therefore keep the private relation phases, the
covariance-entry landmark, and the existing counted relation progress while
removing only the inner alpha/product-stage callbacks. It must preserve the
original covariance formulas and exact alternating count, and it must not
weaken long-task visibility below the observed relation-level cadence.

Before another Z14 run, that successor must pass complete exact Z3 context
and failure-accounting controls, the canonical paired-Z3 test, and the frozen
development gate. It receives no authority to change the range evaluator,
add a backend or framework, compile F, open an artifact bridge, allocate a
model arm, or alter the fixed scientific/resource predicates.

## Evidence

- candidate commit:
  `3a71d4703217f717d71cd118f0348b33a490e2a3`;
- candidate tree:
  `b17264905812eec88c7ef6a3119cb7094adfb338`;
- exact input SHA-256:
  `6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`;
- source SHA-256:
  `ccf0f5ef74aa1ffd3a2333b6526bef6871487a9947ab9b8c1d9c8a23bb208bb3`;
- exact shared observer SHA-256:
  `b4c15cd87d410dc6ef2f2b74fb445724d070677e64fda2d68e076ec0e4557b56`;
- external probe SHA-256:
  `8d64ae4b7f272d531210162bee8c63b4b4cdb3295f119461e6527326d34b4c7c`;
- frozen run manifest SHA-256:
  `1c7205a7e3bb4280a0a2adfed94a0718380e6eae3e5bf04b09d6f50538355b18`;
- run-log SHA-256:
  `90a0878781a594e4a3a4ea57bcb6f1941c8adfcbe3cfa239b9be5b34d962b8c3`;
- watcher-log SHA-256:
  `770dceb4f48ffc7aa45441c84be6ca86ee3d9df5cd37a14c0609a73f682fafd0`;
- terminal-status SHA-256:
  `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865`;
- exact Z3 preflight-log SHA-256:
  `1bc51e4273daf102855765e5d90e82164ae1a4a7583a5001a46c9ad081cd546f`;
- focused-test log SHA-256:
  `4f72112fe46980f0a4c9bf3eb8234dda5e4466b8b71860cfff0352d8b0b8cfde`;
- complete development-gate log SHA-256:
  `f76ae6d21316452fe474f4b5a46ea4f69ca0aa4539e4ca12d1dc39440db95eeb`;
- external work key: `pres11k-z14-3a71d470`;
- elapsed process time: 2,190.69 seconds;
- user/system time: 2,178.89/13.31 seconds;
- maximum RSS: 10,980,802,560 bytes;
- peak memory footprint: 9,061,246,072 bytes; and
- swaps: zero.

The admitted trial started from zero in one clean frozen worktree with one
visible persistent `tmux` compute pane and one read-only watcher pane. It
reused no partial computation and never entered F compilation. Both panes
reached terminal state; their empty session shell was closed only after all
fixed logs and hashes were captured. The frozen checkout and evidence remain
available under the stable external work key.
