# Historical gate scientific-yield audit — 2026-08-15

> **Successor checkpoint (2026-08-20):** the 58-entry count below is the
> audited 2026-08-15 point-in-time gate, not the current ordinary-push
> inventory. The active checked inventory now binds exactly 51 ordered G0/G1
> entries (22 G0 and 29 G1), 14 explicit transitions, 48 Python commands, two
> shell commands, one Julia aggregate, and four Julia test bodies. It binds
> exact commands and owner metadata only; it has no semantic-selector,
> classification, release, or scientific-verdict authority. The predecessor
> proposal adapter moved to G2 qualification rather than being deleted.

## Question and ruling

This audit asks how much of the former monolithic pre-push gate protected a
current scientific proposition, how much protected release/evidence machinery,
and how much merely preserved unreleased construction history.

The gate was not scientifically empty. Broad validation exposed several real
correctness and rigor defects. It was nevertheless mis-scoped: most of its
growth was release, provenance, migration, archive, and numbered-candidate
machinery, and that machinery was made an unconditional dependency of every
development push. The correct response is therefore neither to restore the
old gate nor to delete every test that left it.

The repository must retain current mathematical validators, solver/verifier
contract tests, exact external-source controls, and claim-required independent
replay. It should consolidate or retire unreleased predecessor chains and
additive historical receipts when a current consumer and any irreplaceable
scientific archive have been accounted for. No pre-release candidate version
is preserved merely because it has a version number or digest.

This audit creates no new gate.

## Method and count correction

The audited old entry is `scripts/prepush_suites.sh` at `b03ed8c`; the audited
current entry is the working successor to `0b47139`. Commands were counted
from actual shell invocations:

- every Python target in the main `for` loop;
- every direct Python command;
- every direct Julia command; and
- the two shell-level privacy commands.

Comments and `echo` labels were excluded. This corrects the earlier
token-level count of 240, which could count a displayed label and its executed
path separately. For example, the historical script displayed
`agent_system_test.py` but executed
`../harness/system/agent_system_test.py` once.

| Inventory | Unique top-level invocations |
|---|---:|
| former monolithic gate | 236 |
| current development gate | 58 |
| retained from the former gate | 53 |
| removed from ordinary push | 183 |
| new development-policy regressions | 5 |

The default entry is therefore smaller by 178 top-level invocations, a 75.4%
reduction. This is an ownership correction, not a scientific acceptance
shortcut. Aggregate tests and imported modules can execute additional work;
the old category-v2 aggregate alone deliberately re-executed fourteen tests
that had already appeared separately. Top-level invocation count is not a
runtime model.

## Functional inventory of the 183 removed invocations

The following mutually exclusive grouping was checked against the actual old
and current command lists. It describes primary responsibility and is not by
itself a deletion decision.

| Primary responsibility | Count |
|---|---:|
| scalar/A1 release and provenance chain | 41 |
| Atlas evidence, claim, migration, and assembly layers | 36 |
| direct science, discovery, symmetry/category, and external-source checks | 29 |
| numbered Runtime/registry/component predecessor tests | 24 |
| solver/verifier execution and interface checks | 20 |
| category-v2 release-candidate chain | 12 |
| exact primary N/F/R/pivotal artifact checks | 8 |
| non-theory control-plane checks | 5 |
| other release-evidence checks | 4 |
| independent Julia replay checks outside the scalar/A1 prefix family | 4 |
| **total** | **183** |

This gives three useful higher-level facts:

1. 57 invocations directly exercise scientific data, mathematical artifacts,
   or solver/verifier behavior. They must not be discarded as “version
   compatibility.” They are focused `G2`, milestone, or product-validation
   assets according to the proposition being tested.
2. 121 invocations primarily exercise release, evidence, provenance,
   migration, archive, or candidate-version machinery. Some are essential to
   a named claim, but they do not belong to every push and do not all deserve
   permanent support before the first release.
3. 5 invocations are control-plane concerns. They may be valuable in their
   own owning suite, but they are not theory validation merely because they
   once ran beside it.

A separate keyword cross-check found mathematical operations in 85 of the 183
files and historical/predecessor/archive vocabulary in 78, with an overlap of
34. This overlap is why filenames and the word “legacy” cannot authorize bulk
deletion: a historical replay can still contain unique scientific evidence.

At least 42 invocations form an unambiguous first consolidation set:

- 24 tests from numbered Runtime, component, subject-registry,
  identity-registry, or exact-attestation predecessor stacks; and
- 18 Python/Julia tests for the additive layer-37, 49, 58, 62, 66, 70, 80,
  83, and 85 scalar/A1 replay sequence.

The nine checked-in additive JSON receipts alone contain about 11.1 MB of
increasing prefix projections over the same predecessor manifest. The final
layer still calls into earlier replay code, so consolidation requires a
self-contained current or frozen final replay; simply deleting intermediate
files would break the archived proof rather than simplify it.

The repository-wide numbered-stack audit remains relevant: the five largest
families contain 252 implementation, candidate, schema, generator, and test
files with 210 explicit inter-version imports. The imports show that the
problem is not only gate selection. Historical implementations remain on
current import paths, so deleting tests alone would leave the repeated work and
make the chain less observable.

### First-set consumer audit

The first read-only consumer pass gives a more precise disposition for those
42 invocations:

| Question | Result |
|---|---|
| directly executed by the current ordinary gate | no |
| declared released/public consumer | none; the project has not released its database or candidate format |
| true field whose key contains `authority` in the associated checked-in candidate families | 0 |
| current candidate or archive consumer | yes |
| scientifically distinct assertions inside the versions | yes |
| safe for immediate blind deletion | no |

The consumers fall into two coherent chains:

- Runtime-v2 and component-v14 still underlie the CR-1 frozen archive and
  fresh-replay implementation. They must be replaced by one self-contained
  archive package before their predecessor imports disappear.
- Runtime-v10 through v12, component-v23 through v25, and identity-v17 through
  v19 still underlie the category-v2 membership, release-basis,
  assurance-qualification, and origin-support candidates. Those semantic
  propositions are distinct even though their cumulative implementation
  versions are not a desirable permanent architecture.

The additive Julia replay is literally nested: layer 85 includes layer 83,
which includes layer 80, and so on to layer 37. The nine implementation
modules total 19,493 lines and about 896 kB before their drivers, tests, and
JSON receipts. This is a successor-refactor target, not nine supported public
versions.

Accordingly, the immediate deletion count is zero. The approved consolidation
set remains 42 command-level tests plus their owning cumulative
implementations and receipts. Consolidation must preserve the distinct
scientific propositions as named tests of one current interface while
separating the single historical archive into a self-contained package. Once
those two replacements pass complete projection and independent-replay
checks, the predecessor implementations, prefix receipts, and tests become
retirement candidates without a migration promise.

## What the expensive runs actually yielded

### Scientifically valuable findings

The broader solver/verifier development and full verticals produced material
corrections that must survive as focused regressions:

- exact matrix input validation was strengthened for strict-unit coordinates,
  and fusion arithmetic was promoted before axiom checks to prevent a machine
  integer wraparound false positive;
- an `IdentityCollisionError` could be caught and reinterpreted as ordinary
  mathematical `DISTINCT`; the repair preserves collision quarantine through
  category assembly and partitioning;
- the full scalar/A1 vertical exposed a stale singleton assumption after
  7,451.95 seconds: two distinct exact presentations had the same complete
  mathematical category identity and required two memberships, one
  `EQUIVALENT` pair, and one class;
- the pre-full-validation audit corrected complete R-to-F support coverage,
  independent-replay ordering, and no-algebra guards; and
- resource failures were prevented from becoming scientific rejections in the
  outbound path.

These are direct contributions to correctness, accuracy, and rigor. Their
focused negative controls are current scientific assets even though the
historical whole-chain route that exposed them should not run on every push.

The complete historical/current A1 differential and independent Julia replay
also established a real but narrow scientific fact: exact N/F/R and local
coherence agreement for the declared A1 level-one proposition. That evidence
should be retained as one self-contained frozen archive. It does not establish
total equivalence, a census, or current product authority, and it does not
justify preserving every intermediate candidate layer.

### Runs dominated by the wrong proposition

The documented recent push-blocking sequence is much less favorable:

| Event | Result | Scientific disposition |
|---|---|---|
| 12,745.19-second old push attempt | selected mathematical projection unchanged; whole-repository provenance IDs became stale after an unrelated source addition | pre-release closure churn; removed from ordinary push |
| first later push failure | gate named an uncommitted v23 adversarial test | gate-manifest integrity defect, not a mathematical finding |
| second later push failure | cold child depended on ambient `PYTHONPATH` | reusable reproducibility defect; retain the focused isolated-import regression |
| third later push failure | a test-source byte change invalidated an authority candidate and three downstream receipts while every scientific field and graph count stayed unchanged | pre-release digest cascade; do not remint for unrelated development |

Thus, among these four documented push blockers, one produced a reusable
scientific-reproducibility correction, one repaired gate plumbing, and two
were no-mathematics provenance refresh events. This is the clearest evidence
that the late gate had become dominated by release-history maintenance.

The 89,978.33-second `atlas_support_admission_v2_test.py` run gives a second
example. Its new deterministic-receipt rejection-order controls had already
executed; the remaining time was spent in assembly/state canonical identity
revalidation. A focused test of the changed production control-flow
proposition passed in 3.53 seconds while retaining the full production receipt
construction and validation functions and substituting only unrelated
downstream interfaces. The focused test is the appropriate regression for
that change. The broad test remains callable only when its complete assembly
claim is actually under review.

The 10,243.30-second direct-route capture was also useful once: it established
the exact candidate evidence graph and localized a canonical-serialization
hotspot. It granted no release or product authority. Repeating it after
unrelated changes would turn a useful diagnostic into compatibility churn.

### What successful long runs mean

A passing long run is not worthless merely because it found no defect. It may
establish a named finite proposition. The problem was that many successful
runs established authority-free, unreleased candidate closures that were
immediately superseded by another numbered closure and then became permanent
push obligations. At Stage I, that is release engineering ahead of the
scientific product boundary.

Successful candidate evidence should therefore be read as one of:

- a current focused regression whose mathematical predicate remains active;
- a named milestone result that is rerun only when that milestone is claimed;
- a self-contained frozen scientific archive; or
- superseded pre-release construction history that can be retired.

It is not automatically a supported version.

## Retention and retirement ruling

### Retain and keep executable

- exact N/F/R/pivotal and local-coherence validators;
- multiplicity controls, matrix equivalence, canonical scientific identity,
  collision quarantine, negative and metamorphic controls;
- solver/verifier object, set, equivalence, lossless-return, and fail-closed
  interface tests;
- category and symmetry proposal-lane tests;
- all three external-database source, record, convention, and union checks;
- focused regressions for every real scientific defect listed above; and
- independent replay required by a current milestone or immutable release.

Their absence from ordinary pre-push changes ownership, not scientific value.

### Preserve as a compact archive, not a live compatibility stack

- the one complete historical/current A1 scientific differential;
- the corresponding independent implementation receipt at its exact declared
  scope; and
- any source bytes, environment manifest, and checker required to replay that
  frozen claim without importing the current predecessor chain.

Archive identity must remain immutable. It must not constrain successor IDs or
silently use current source bytes.

### Consolidate or retire before the first production DB run

- numbered Runtime/component/registry generations with no released consumer,
  current writer, explicit migration, or unique scientific claim;
- additive prefix receipts when one self-contained final replay preserves all
  scientific evidence;
- aggregate tests that merely rerun already executed component tests without
  adding a cross-component proposition;
- whole-repository source/digest cascades for authority-free experimental
  candidates; and
- migration/compatibility paths for formats that were never released and have
  no retained external consumer.

Retirement requires a read-only consumer audit, preservation of any unique
scientific archive, and a differential comparison of the complete current
mathematical projection. It does not require building a new compatibility
framework for the artifacts being retired.

## Execution order

1. Keep the current 58-invocation development gate while profiling only its
   remaining duplicate computation; do not restore any of the 183 removed
   invocations by default.
2. Audit the 42 clear predecessor/additive candidates first. Identify their
   current imports, unique scientific assertions, archive dependencies, and
   absence of released consumers.
3. Build one direct current Runtime/registry/evidence closure instead of
   importing the numbered predecessor chain. Compare its complete N/F/R,
   refinement, identity, equivalence, occurrence, and authority projections
   before removing predecessors.
4. Retain or rebuild one self-contained historical A1 archive replay, then
   retire redundant prefix receipts and tests.
5. Assemble the current claim-selected scientific milestone from current
   solver/verifier outputs and independent evidence. Do not remint historical
   layers merely to make a gate green.
6. Return validation effort to the Stage-I critical path: symmetry and category
   proposal lanes, current end-to-end solver/verifier behavior, exact
   equivalence/uniqueness in the declared domain, and the authenticated union
   of the three external databases.

This ordering removes compatibility debt without deleting scientific
capability and without allowing performance work to weaken correctness,
accuracy, completeness, or rigor.
