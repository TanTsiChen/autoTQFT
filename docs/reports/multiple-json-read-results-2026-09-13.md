# Exact multiple-path JSON reads

The existing lattice proposer, independent proposal-check and target-comparison
read operations now accept an optional `json_paths` list. This is the P1-4
implementation increment; actual model use and ordinary runtime qualification
remain pending. It adds no search service, query language or scientific policy.

## Behavior and boundaries

A request selects one retained JSON resource and one to eight explicit paths.
The reader parses the resource once and returns ordered `selections`. Each
entry has exactly the text, original resource binding, structural metadata and
pagination of the corresponding ordinary `json_path` call. Order and duplicate
paths are preserved. Page size and any supplied offset apply to each selection;
an unfinished selection continues through the existing single-path operation.
The eight-path limit bounds one tool response, not a scientific denominator.

The two selection forms are mutually exclusive. A missing path refuses the
whole request, while an existing null value is returned as null. Duplicate JSON
keys, nonfinite values and invalid navigation cannot produce a successful
subset. Resource isolation and PDF/text separation are unchanged. Values that
look like filenames are returned as values; the reader never follows them.
The numerical agent's interface is not changed by this increment.

## Retained-workload comparison

Work `fullchain-multipath-read-_84ysjpm` freezes the replay question before
comparing reader outputs. The final workload includes all 192 read calls from
the selected completed research trace, including its eighteen numerical-quantity
reads. It preserves all 54 original input resources, totaling 15,937,525 bytes.
It performs no new scientific calculation.

All new single reads and eligible multiple reads equal the original recorded
responses and the `7c265bf4` reader, including complete page text, binding,
member keys or element count, and continuation offset. Twelve groups already
requested within the same original step, for the same resource and pagination,
can share a call: 192 calls become 158. Nothing from a later reasoning step is
prefetched to obtain this reduction.

The local reader-only times are 0.136 seconds for the original implementation,
0.122 seconds for new single reads and 0.102 seconds for multiple reads.
Common file loading is outside these timed loops. Same-step calls need not
represent separate inference roundtrips. This replay therefore establishes
exact output compatibility and fewer eligible tool calls, not an observed
LLM latency, cost or research-capability improvement.

## Validation and remaining limits

The four focused controls pass in 0.139 seconds. They exercise all three role
readers and PDF rejection, including Unicode pagination, original bindings,
failed evidence, null versus absent values and cross-role access refusal.
Construction-principle metadata also remains available on the first page.
Source lifecycle, development-gate inventory, validation policy and whitespace
checks pass; no live executable owner is added.

The broader selected Python run executes 141 tests in 11.774 seconds:
130 pass, ten fail and one raises an error in confined diagnostic paths. Several
failures explicitly report `Diagnostic resource observation failed:
PermissionError`; an unchanged-source representative also fails with that
permission error. Original logs and all other failures remain retained.
The suite is not reported as passing, and confinement or resource observation
has not been weakened to obtain a pass.

Local dependency repair restores the existing pinned files from a qualified
snapshot into an independent development dependency tree. The lockfile and
running snapshot remain unchanged; failed offline-install attempts are kept.
A direct forced TypeScript build passes in 0.782 seconds. The ordinary build
wrapper still fails at its dependency-status subprocess under the current
execution permissions; that outcome is retained separately.

Ordinary G0/G1 and actual role use of the new operation remain outstanding.
New durable model launches also require runtime access currently unavailable
to this development session. The already-started scientific episode continues
on its immutable original source. This increment does not qualify a release
or claim completion of P1-4.
