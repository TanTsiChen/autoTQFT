# Scalar/A1 two-route identical-presentation preactivation audit

Date: 2026-08-08

Status: a real two-route exact intersection has been reproduced with the
current proposers; the focused CR-1 control is implemented, independently
audited, and passes its final post-audit execution.  The complete release-
assurance vertical remains open.  No membership, identity, assurance, origin-
support, release, current-view, writer, product, census, external-union, or
genesis authority follows from this audit.

## Why the existing full vertical is not this control

The fourth scalar/A1 vertical selects the frozen scalar `R2_001` pair-4
presentation and the A1 level-one presentation.  They are different exact
presentation bytes with different presentation memberships, although their
complete scalar category identities establish one `EQUIVALENT` pair and one
class.  That is a required distinct-presentation control.

ADR 0042 separately requires one byte-identical presentation to pass two
legitimate route kinds.  At each categorical level it must have one pure
membership, two route-specific assurances, and every occurrence-specific
origin.  The distinct-presentation vertical cannot satisfy that requirement
by equivalence, and it must not be replaced.

Existing focused tests prove portions of the rule with synthetic envelopes:
one presentation can retain two assurances, a singleton membership can retain
multiple qualifications, and selected-owner projection can replay exact owner
sets.  They do not compose those rules with real scalar and A1 proposal/CR-1
origins.

## Reproduced real two-route intersection

No new mathematical route or gauge-normalization rule is needed.  The existing
A1 level-one constructor and the source-blind scalar category route naturally
intersect at the same stored presentation.

The fixed A1 level-one control has:

- complete canonical `spec@v3`: 377 bytes, SHA-256
  `4464753ded9727e900a0cd098aac5cf6e60b9f9d7926719a88dd0bd538662e00`;
  and
- canonical N/F presentation: 298 bytes, SHA-256
  `95e9feea5897bfad5b4b2747e07fc4a54d0a416415f1413029bc0ceb8d6d4d68`.

Starting from the same complete exact N, the real scalar F proposer returned
two complete proposals.  Exactly one N/F proposal equalled the A1 N/F bytes;
the other was retained as a distinct unselected sibling.  After exact
verification of the selected F parent, the real scalar R proposer returned two
complete proposals.  Exactly one complete N/F/R proposal equalled the A1
377-byte specification; the other again remained a distinct sibling.

These are genuinely different F/R proposal routes: the A1 route directly
constructs N/F/R from its formula family, while the scalar Julia route solves
N-to-F-to-R.  They deliberately share the same N extracted from the A1
subject.  This control therefore proves two-route F/R generation and exact
intersection, not independent generation of N.

Observed times were approximately 23.2 seconds for A1 construction plus scalar
F proposal, 10.6 seconds for selected-F verification, and 19.4 seconds for the
scalar R proposal.  These are diagnostics, not time limits, route thresholds,
or scientific acceptance conditions.  The A1 level-one fixture is one exact
regression proposition, not a permanent level, rank, or capability boundary.

The exploratory reproduction used regression source mode.  The focused
control instead omits a test override and checks that the production default is
`source_blind_discovery`; it injects hostile registered external-source and
`KB_DIR` values, checks their removal from the proposer environment, and
rejects sentinel leakage into retained artifacts.  This establishes the
declared environment-variable firewall for this fixture, not an operating-
system filesystem sandbox or released source-package binding.

## Exact preactivation proposition

For F and R separately:

- the selected scalar-category and A1-symmetry canonical `spec@v3` bytes are
  equal;
- their decoded logical N/F or N/F/R identity-envelope bytes are equal;
- their pure membership proposition is therefore one at that categorical
  level;
- their route manifests, assurances, and origin occurrences remain distinct;
  and
- changing route evidence cannot re-key the pure membership or mathematical
  category identity.

The terminal R selected scope contains one R membership, one class, and zero
pair proofs.  The exact case must not invoke pair equivalence merely to
rediscover byte equality.  Its F parent is a separate F-profile membership, so
“one membership” never means merging F and R profiles.

The 83-profile qualification layer must retain two assurances for the one R
membership and two for its one F parent.  D11 then requires four route/level
origin-support records and four independent Julia selected-owner replays.  The
origin-support aggregate has exactly two memberships, four assurances, and
four supports.

## Focused control now selected

The cheap control executes the real route intersection only through proposal,
exact local verification, and CR-1 provenance:

1. generate the complete A1 level-one batch;
2. run the scalar F proposer from the same exact N and retain its complete
   two-proposal batch before uniquely selecting the A1-equal N/F bytes;
3. verify that selected F parent;
4. run the scalar R proposer and retain its complete two-proposal batch before
   uniquely selecting the A1-equal N/F/R bytes;
5. verify both selected braided presentations;
6. build the real scalar CR-1 chain and A1 CR-1 receipt; and
7. compare exact proposal, logical-presentation, typed-reference, route-root,
   verification-receipt/provenance, and origin fields.

The unselected scalar siblings remain in their full proposal bundles.  Exact
selection follows complete batch retention and may not become a filter.  The
focused control must reject another F/R selection presented as identical,
specification or parent mutation, missing/crossed origins, deleted unselected
siblings, and any source-firewall violation.

The complete-batch snapshot and selection in this focused control are
process-local.  They do not establish the separately required durable
archive-before-selection proposition or ADR-0039 D5.  The selection helper is
an internal snapshot assertion, not a qualification capability, and the
returned scope statement is freshly constructed no-authority metadata rather
than evidence.

Passing this control proves only that the real two routes share the exact
fixture and that their CR-1 provenance preserves it.  It does not close the
ADR-0042 release blocker and cannot substitute for independent C6/C7, release
assurance, qualification, 85-profile origin support, Julia replay, immutable
roots, or fresh released replay.

## Final focused execution and audit

The focused implementation is
`prototype/solver_verifier_scalar_a1_exact_intersection_fixture.py`, with its
adversarial test registered in the common pre-push gate.  Independent review
confirmed that the A1 formula constructor and scalar Julia N-to-F-to-R solver
are different F/R proposal routes, their selected exact bytes and typed
references agree, and their CR-1 roots, route labels, and origins remain
distinct.  It also confirmed that no release-layer assurance artifact is
created here.

The first test revision removed an unselected F sibling but did not exercise
the symmetric unselected-R deletion fault.  That was a blocking coverage gap
relative to this report's declared adversarial matrix, although no underlying
mathematical failure had been observed.  The final test deletes the unselected
R artifact from the real braiding batch and requires the complete CR-1 batch
validation path to reject it.  The mutable scope constant and public-looking
selection helper were also replaced by a freshly constructed no-authority
scope statement and an explicitly internal snapshot assertion; neither is a
qualification capability.

The final source-blind execution passed in 274.25 seconds with 279.34 seconds
user time, 16.43 seconds system time, maximum child-process RSS 1,590,231,040
bytes, zero swap, and zero block input/output.  These are operational
observations from one run, not acceptance budgets, route thresholds, memory
constraints, or evidence of scalability.  The independent review found no
remaining blocker for this scoped control after the R-sibling fault was added.

## Complete exact-case vertical still required

The separate full exact-case vertical retains both complete proposal batches
and then executes:

- ordinary complete N/F/R local validity;
- independent C6;
- candidate admission and pure F/R membership;
- declared mathematical identity and independent C7;
- one fresh route assurance from each route at each level;
- a singleton R scope and partition with no pair proof;
- complete 83-profile assurance qualification;
- four D11 origin supports and four fresh Julia archive projections; and
- fresh exact closure replay.

It is expected to have the same order of cost as the fourth vertical, whose
current reference is about 8,183 seconds, because it still executes two rank-
two assurance routes.  That observation is neither a watchdog nor a hard
budget.  The exact-case vertical is additive; the different-presentation
vertical remains a regression.

After new immutable release roots exist, the exact case must be replayed again
under those exact bytes.  Candidate evidence cannot be relabelled as released.

## Required adversarial and no-algebra boundaries

The full control rejects another scalar F or R sibling claimed as identical;
any changed spec, logical F/R envelope, typed reference, or F parent; missing,
duplicated, overwritten, or crossed assurance; a fabricated pair proof;
non-singleton scope/counts; missing R-to-F assurance or support; selected-owner
subset, superset, duplicate, wrong owner, route, or level; removal of any
unselected proposal/origin; equal-address unequal-byte collision; stale Runtime,
CR-1 archive, or Julia replay; and premature authority.

After the two upstream assurances exist, downstream partition, qualification,
origin-support, and assembly replay runs with proposer, solver, ideal,
pentagon, hexagon, ordinary validity, C6, C7, category-identity, and pair-
equivalence entrypoints fatal.  Resource or operational failure remains
nonterminal and never becomes scientific rejection.

Runtime-v12 remains an immutable 83-profile predecessor with
`identical_presentation_multiple_origin_qualified=false`.  It cannot be
modified or promoted in place.  Any eventual authority-bearing successor must
bind the exact 85-profile registry, selected Python projector, independent
Julia projection and typed receipt, scalar/A1 callable closure, portable
release package, and separately authenticated trust root.
