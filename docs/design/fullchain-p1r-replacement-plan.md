# Full-chain contribution to joint P1-R implementation

This plan maps scientific responsibilities across the reconstruction.
The original comparison used full-chain revisions `da943193` and
`2dd53d46`, theory revisions `15b11b4b`, `362409e7` and `27d08f1a`, and
the [numerical review](../reports/numerical-e2e-corrections-2026-10-01.md#numerical-contribution-to-the-joint-p1-r-discussion--2026-10-01).
Those revisions identify the baseline of the review. For present-day
work, use the [implementation map](../ARCHITECTURE.md#full-chain-and-numerical-owners),
[current capabilities](../../STATUS.md#category-to-lattice-delivery)
and [development order](../ROADMAP.md#continuing-construction-and-supporting-work).

**On this page**

- [Resulting scientific responsibilities](#resulting-scientific-responsibilities)
- [Owner decisions and replacement map](#owner-decisions-and-replacement-map)
- [Concurrent research-host reconstruction](#concurrent-research-host-reconstruction)
- [Execution and receiving order](#execution-and-receiving-order)
- [Unresolved scale decision](#unresolved-scale-decision)

The [received handoff correction](../reports/theory-p1r-owner-handoff-2026-09-30.md#theory-receives-the-full-chain-handoff-correction--2026-10-04)
keeps earlier source-specific plans as history, not successor API requirements.
Receive scientific responsibilities and necessary original evidence; reader
names, research envelopes and result/storage shapes are replaceable. Other
owners' current implementations and later plans are not imported by this
documentation receipt.

The numerical discussion section is received as supplied documentation only;
its ongoing scientific campaign is not accepted by copying that section.
The later theory clarification changes responsibilities/current prose, not the
matrix producer or these tested consumers. Its records and guidance are received separately at `d92ad046` and `67ec684e`;
its shared-boundary conclusions are reflected here.
The four separately reviewed batches are now published through #141–#144,
ending at main `c23e371b`; the [theory receiving record](../reports/theory-receiving-closeout-2026-09-29.md#pr-141144-publication-and-theory-receiving--2026-10-01)
preserves local theory reviews and records affected combined-source checks.

## Resulting scientific responsibilities

```text
complete category and original proof -> lattice construction research
          |                                      |
optional metric/ribbon witness                   H(lambda)
          |                                      |
checked conditional TQFT predictions     independent candidate checks
          |                                      |
          |                              physical numerical input
          |                                      |
          |                              blind numerical research
          |                                      |
          +-------------------------------> comparison
                                                  |
                                  lattice research / parameter feedback
```

Category verification, optional physical interpretation, numerical inference
and target comparison assert different propositions. Preserve their public
owners and role access. A failed or unavailable interpretation does not reject
a complete category. Target mismatch is not evidence against every other TQFT.
Parameter research remains an agent capability with evidence-based continuation,
revision and stopping, not an imposed exhaustive scan or analytic-proof gate.

## Owner decisions and replacement map

| Unit / owner | Concrete resulting implementation | Preserved boundary and ending condition |
| --- | --- | --- |
| F-R1 / full-chain | Keep the received original-category, independent task and historical-resource ownership from PR #99. | No new storage service or shared mutable role inputs. This scoped redesign is already closed; new correctness evidence can reopen an affected operation, not the whole project. |
| F-R2 / full-chain, theory and numerical co-review | The task writer reads the explicit exact witness and calls the existing matrix producer once. Category-run, research-loop and operator inputs forward witness/time; actual role consumers share the bound output. | Mathematical producer PR #125 stays unchanged. Original A2 positive, weighted affine degenerate, unavailable/wrong input, scalar output, exact transport, prepared-input reuse and actual ED/comparison/feedback controls qualify the join. Implementation `b3cd8dc5` is independently reviewed and published through #143. No witness search or category reconstruction prerequisite. |
| F-R3 / full-chain; numerical owns states and measurements | Decode already bound manifest/model bytes using the one lattice JSON parser. Comparison task preparation reopens original numerical evidence; comparison quantities use that frozen input. | Keep independent source checks and numerical state/measurement validation. The bounded complete-call trace identifies and removes same-operation rereads; no source owner, numerical algorithm, archive protocol or category-target isolation is removed. |
| F-R4 / full-chain; C and DSH keep their lifetimes | One internal lattice-run read supplies the checked result and inputs to feedback validation. The public completed/recovery result remains unchanged. | Scientific responses, accepted checkpoints, input routing, pending C jobs and transport recovery remain distinct. Qualify continue/revise/research/pause/stop and incomplete/recovered paths. No new scheduler, persistent cache or combined agent context. |
| F-R5 / theory producer, full-chain consumer | Retain the already received canonical witness stream and shared exact arithmetic/tool owners. | No second full-chain mathematical toolkit, repeat acceptance of the same producer, or deletion of independent equations. The recorded producer/receiver scopes remain authoritative. |
| F-R6 / all owners, full-chain joins | Select affected public controls on the actual publication head, using the current common gate and explicit theory scopes. | Numerical #136 owns the [full scientific release E2E](../ROADMAP.md#first-release-benchmark-and-publication-boundary). F-R2 transport does not require another full campaign; changes to autonomous scientific decisions do require new relevant evidence. Gate success alone is not release acceptance. |

The [complete-call trace](../reports/fullchain-p1r-trace-2026-10-01.md) supplies
the F-R3/F-R4 dispositions. It found no basis to retire a whole runner, merge
role contexts or remove independent state checks. Remaining repeated metadata
validation in numerical reopening is an optional measured inspection owned by
numerical methods; its reported cost does not establish a science blocker.
Do not introduce a cross-operation cache to avoid it.

Theory's separate [remaining units](theory-development-execution-plan.md#remaining-structural-work-units)
retain construction, completion, exact verification, scoped identity, useful
research tools and independent assurance. Its original-proof trace at
`79fdea5a` established no justified owner removal. That completed review is not
an outstanding deletion assignment. Theory's
[mainline reconstruction](theory-development-execution-plan.md#framework-mainline-reconstruction-study)
separates preserved mathematics from replaceable runtime protocols, then tests
independent operations/products and switches research and actual consumers
before joint closeout. Status distinguishes qualified scientific controls from
the reopened theory architecture acceptance; the
[theory packet](../reports/theory-p1r-owner-handoff-2026-09-30.md#local-reconstruction-batches-for-the-next-receiving-unit--2026-10-03)
names their actual receiving scope. This does not reopen closed F-R units,
change the physical producer or pause other owners. Numerical methods'
solver/coverage, measurement, minimal C and retention responsibilities remain
with that session.
Separate ED and MPS representations are not redundant scientific-state copies.

## Concurrent research-host reconstruction

Theory has reviewed the later full-chain working joint plan at its
[recorded scope](../reports/theory-p1r-owner-handoff-2026-09-30.md#theory-review-of-the-joint-host-boundary--2026-10-04).
Accept common scientific/host ownership and coordinated shared-adapter editing,
not blanket acceptance of another domain's design or uncommitted implementation.
The [shared editing boundary](../FULLCHAIN_PARALLEL_WORK.md#shared-host-adapter-changes)
permits any affected owner to lead one coherent change, with full-chain receiving
the integration. It does not reserve shared-file implementation to full-chain,
merge role contexts or require parallel Worker replacements.

Theory's [research/DSH boundary](theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
preserves programmable method research as well as direct mathematics and
independent category products. Current Worker inputs already use the independent
complete checker/proof writer; the known-reference caller now uses direct
mathematics and the same independent product. The structured CLI now uses that
product too, and the compact-archive writer is retired. Necessary original
archives have a read-only boundary, not inferred standalone-proof closure or
a permanent writer compatibility stack. Do not repeat completed caller switches
from an older call diagram. Close demonstrated method/reuse coupling, with scientific and behavioral checks
in each unit. Receive usable public products without waiting for all owner work.
The proof reader, optional construction-information reader, exporter and affected
consumers form one receiving unit; an old reader's refusal of optional context is
not an invalid category or a reason to discard useful construction information.

The later committed joint plan at `6a9d190af` retains this division: theory's
fixed delivery is received at `f2a2269f5`; selected lattice candidate/check/
decision consumers, material ownership and numerical-return integration keep
their respective owners. Theory continues its qualified independent chain and
reviews affected category meaning; it does not take over these downstream units
or restart retired theory controls. Apply the
[theory implementation/receiving boundary](theory-development-execution-plan.md#implementation-and-receiving-ownership)
when reconciling a later delivery. This selective design reconciliation is not
receipt of the later full-chain implementation or its ongoing worktree.

## Execution and receiving order

1. **Bounded consumer unit: closed through #143/#144.** F-R2 and the
   demonstrated F-R3/F-R4 reader changes preserve original data, target
   blindness, adverse bindings and continuation outcomes. Do not append an
   unrelated mathematical or scheduler redesign to the completed unit.
2. **Owner co-review and independent receiving: closed for this increment.**
   Exact-head reviews pass and #141–#144 are merged, preserving original
   commits. Native mathematics and numerical methods are unchanged; existing
   producer qualification remains attributable to its source. Subsequent
   mathematical or prediction/observation changes need their affected owner
   review. Numerical #136 remains separate. Apply the
   [publication scope rule](../FULLCHAIN_PARALLEL_WORK.md#pr-scope-boundary): keep
   unrelated owner work separate, but deliver a coupled theory reconstruction
   and its necessary shared consumers as a working whole. Local incremental
   receiving does not require incompatible main-branch cutovers.
3. **Complete the remaining owner implementations and receiving first.**
   The earlier `18f7f92f8` reader/detached-operation handoff supplies a baseline,
   not a required successor interface or a complete reconstruction plan. Each
   owner qualifies its actual remaining scientific and research responsibilities;
   full-chain receives affected shared consumers. Theory follows the current
   caller and host-boundary sequence above, preserving qualified mathematics
   rather than repeating closed kernel reviews. Do not make a scale promise or
   new count audit a launch requirement. No implementation or actual receiving
   is claimed merely by accepting the responsibility division.
4. **Continue useful lattice research independently.** Select a concrete
   construction or parameter question on the accepted inputs, let the lattice
   proposer use its research tools and accumulated methods, and require actual
   independent checks/numerical feedback for the resulting claims. Choose
   follow-up work from the remaining scientific question, expected information
   and useful alternatives when available. Unavailable interpretation,
   a resource wait or unfinished global enumeration does not stop this lane.
5. **Joint scale decision after implementation and receiving.** Use the actual
   resulting architecture, preserved capability and measured nonoverlapping
   outcomes. Retain the current constraints until an explicit reviewed decision;
   neither assign the residual gap to one owner nor book proposed savings.
6. **F-R6 qualification of the selected release candidate.** Combine independently
   received theory, full-chain and numerical outcomes. Exercise the changed
   role joins and the relevant real-agent scientific paths; reconcile current
   documentation and measured source counts. Close only claims supported by
   their evidence, retaining remaining mathematical and numerical limits.

Steps 3 and 4 may proceed concurrently with numerical #136. The user places
step 5 after the finite implementation/receiving units, not before them.
The five structural conditions still set the work's ending conditions;
"improve first" does not authorize indefinite polishing or theoretical
optimality as a new release requirement. The scale decision constrains a
whole-P1-R completion claim, not useful implementation or scientific research.

## Unresolved scale decision

The test-inclusive inventory at merged main `2dd53d46` contains **458 executable
sources /225,171 physical lines**. This receiving increment has **458 /225,332**:
zero net sources and 161 additional lines, including five navigation-test lines
received with the separate guidance batch. It adds a missing scientific join
and removes repeated reads, but establishes no large repository contraction.
The approved **300 /120,000** constraints and all five structural conditions
remain unchanged. The current gap is **158 sources /105,332 lines**; it is not a
deletion budget. The older 453 /221,957 count in the producer packet is a
different baseline, not a competing count of this head.

The combined supplied maps still do not establish a sufficient contraction.
Theory's disjoint ownership analysis in
`git show 362409e7:docs/reports/p1r-release-target-review-2026-09-21.md`
("Post-receiving structural decision input") shows why assigning the whole gap
to one owner while fixing the others is not a supported plan. Its theory
documentation is received in the separate `67ec684e` batch. Numerical fixes and these consumer
joins do not resolve the gap.
This is a planning gap, not proof that a smaller architecture is impossible.

After implementation and consumer receiving, the joint decision must either
identify further whole responsibilities with qualified replacements sufficient
for the existing scope, or explicitly
review the release scope/constraint conflict. Necessary mathematical kernels,
independent tests, useful research extension points and physical observables
cannot silently be traded for a count. File merging, moving tests out of the
inventory and renaming a path do not meet this requirement. Until that decision,
retain the constraints and pursue concrete scientific/structural work without
claiming whole-repository P1-R completion.
