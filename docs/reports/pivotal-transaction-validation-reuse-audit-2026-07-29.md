# Science-first audit of transaction-local pivotal validation reuse

- **Date:** 2026-07-29
- **Scope:** proposal-only `F -> pivotal local validity -> scalar pivotal child
  identity` execution
- **Decision authority:** implementation only; no scientific rule, profile,
  verdict, admission, release, writer, or product authority

## Question and answer

The scalar pivotal integration path repeatedly executed already completed
mathematics when one exact fusion parent had several refinement children. The
scientific question was not whether a check was expensive, but whether two
executions represented two distinct proof obligations.

They did not. Within one top-level execution transaction, a freshly built
exact `F` validity proposition is one proposition, and each freshly built exact
pivotal validity proposition is one child-specific proposition. Re-executing
either proposition without changing any canonical byte adds no independent
evidence. The scalar parent-stabilizer identity kernel, however, is a separate
child-specific obligation and must still run for every nominated child.

The accepted implementation therefore removes duplicate execution only. It
does not remove, sample, truncate, weaken, or memoize any proof obligation.

## Exact call audit

The controlled workload is one trivial-`F` `Z2` fusion parent with its two
pivotal children. Before this increment the path executed:

| Exact stage | Why it ran | Executions before | Scientifically required |
|---|---|---:|---:|
| `F` local proposition replay | initial `F` build; again in each pivotal build; again in each pivotal proposition validation | 5 | 1 for the unchanged exact parent |
| pivotal local replay | once in each pivotal build and again in each child resolver | 4 | 2, once for each exact child |
| scalar pivotal identity kernel | exact parent stabilizer and child orbit | 2 | 2, once for each exact child |

The transaction-local path executes the same workload as `1 / 2 / 2`. The
unavoidable child identity kernels are unchanged.

## Accepted execution contract

The implementation uses a private, transaction-local context with all of the
following properties:

1. It is issued only around the exact result of a fresh complete builder or a
   complete validator execution in the same trusted call chain.
2. It retains the complete canonical identity bytes. A digest is not accepted
   as a substitute for full-envelope equality.
3. Its proposition kind is fixed, so an `F`-parent context cannot authorize a
   pivotal-child proposition.
4. It is immutable through its normal interface, cannot be serialized, is not
   written to disk, and carries no cross-process authority.
5. Any changed canonical byte or wrong proposition kind fails before the next
   mathematical kernel runs.
6. The registered one-argument component entrypoint remains unchanged and
   performs the full ordinary replay when no transaction-local context exists.
7. The context is private implementation state, not an artifact, receipt,
   certificate, claim, identity, cache entry, or evidence record. Arbitrary
   Python code execution is outside this data-boundary guarantee and is never
   treated as a trusted proposer surface.
8. The context is discarded with the top-level transaction. There is no
   global cache and no persisted verdict cache.

This is consistent with `PROJECT_CONTINUITY.md`: transaction-local reuse may
remove duplicate execution only after complete validation of exactly the same
canonical bytes.

## Mechanical controls

The focused suite now proves all of the following:

- replacing the `F` replay by a hard failure after the parent context is
  issued does not affect construction of both `Z2` pivotal propositions;
- replacing the pivotal replay by a hard failure after both child contexts are
  issued does not affect their scalar identity resolution;
- the context path and the registered full-replay path produce identical
  canonical resolution bytes;
- a changed proposition envelope is rejected with the old context;
- an `F` context is rejected where a pivotal context is required;
- a context cannot be serialized; and
- rank one, both `Z2` children, nonspherical `Z3`, the nontrivial `V4`
  `[1,1,2]` stabilizer partition, genuine-multiplicity `Rep(A4)` fail-closure,
  and all existing registry, scope, authority, and remint-tamper controls
  remain present.

The ordinary pivotal primary-artifact suite remains a separate control and
uses the unchanged public full-replay API.

## Diagnostic measurements

Measurements are observations, not acceptance thresholds. On the same local
environment, the controlled `Z2` path changed from 71.116 seconds with replay
counts `5 / 4 / 2` to 40.373 seconds with counts `1 / 2 / 2`, a 43.2 percent
wall-time reduction. The exact child identities and complete resolution
envelopes are unchanged.

The exact committed-HEAD full integration baseline was 622.01 real seconds
with 585.70 diagnostic seconds. The final focused run after this increment
passed in 461.79 real seconds with 426.83 diagnostic seconds, reductions of
25.8 and 27.1 percent respectively. The separate ordinary pivotal-primary
suite also passed through the full public replay path. No wall-time, memory,
rank, multiplicity, or child-count value in this report enters a scientific
proposition.

## Boundaries and next decision

This increment does not combine the pivotal local theorem with the scalar
identity theorem, and it does not claim that the identity kernel independently
replays the local theorem. It also does not add multi-process state, a Julia
daemon, a persisted cache, or batch scientific semantics.

The next balanced/ribbon vertical slice may use the same private
transaction-local principle only after its own call graph classifies every
calculation by proposition. A shared Julia process or batch kernel is a
separate decision: it is admissible only if every child retains an individual
exact receipt, failures remain item-local and fail closed, output bytes are
unchanged, and no independent replay obligation disappears.
