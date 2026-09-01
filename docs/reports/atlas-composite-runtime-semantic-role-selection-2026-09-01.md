# Atlas composite Runtime semantic-role selection

Date: 2026-09-01

## Decision

The old flat Atlas component artifact is not one current Runtime and is not
one deletion unit.  Its roles split as follows:

- retain the fourteen source-closed component implementations that validate
  registry structure, `N`, and based-ring evidence;
- treat the other thirty-three component implementations as frozen,
  non-current provenance until a named proposition selects one of them;
- do not refresh any dependency digest merely to make the composite Runtime
  open;
- do not build a smaller replacement Runtime around the retained `N` and
  based-ring roles, because the existing component/callback boundary already
  selects them directly; and
- retire composite orchestration only as complete consumer clusters after
  retained consumers have been separated from it.

This is a semantic-selection boundary.  It changes no source, artifact,
category result, verifier verdict, identity result, database, release state,
or authority.

## Exact current observations

The flat component artifact contains four unscoped components and forty-three
scoped implementations.  A read-only recomputation of every declared source
digest gives fourteen live implementations and thirty-three stale ones.  The
fourteen live implementations cover seventeen role/scope rows because three
implementations serve two scopes each.

The live set is:

| Role group | Exact retained surface |
| --- | --- |
| registry structure | profile, claim-contract, identity-domain, and subject-artifact registry validators |
| based-ring package | parser, locator, subject/parent validator, additional-artifact relation validator, proposition validator, and E3 evidence replay |
| `N` coordinates | parser, subject/parent projection, primary-artifact validation, and validity-proposition validation |

The base flat Runtime selects nine role/scope rows.  Seven are the live
based-ring rows above.  The two scalar `F`/joint-`F/R` context-subject rows are
stale, so the Runtime correctly fails closed before it can serve the old
composite route.

The flat CR-1 Runtime selects the `closed_artifact_scalar_a1` profile compiler;
that implementation is stale.  The later current-control stack selects seven
successor, C6, assurance, native-context, admission, membership, and
independent-C7 profile compilers; all seven source closures are stale.  Direct
controls reproduce the resulting fail-closure.  In contrast, the focused
current callback control opens and resolves four selected `N` callables while
validating their complete source closure before and after import.

The explicit G5 command does not import the base Atlas Runtime, the flat CR-1
Runtime, or the seven-layer current-control stack.  It opens one archived
package and invokes the selected independent Julia replay.  Thus retaining
the independent G5 mathematics does not select the stale composite Runtime.
The recorded G5 package remains subject to its separately documented archive-
availability gap.

## Why there is no immediate whole-ladder deletion

A Python import-graph reverse traversal from the base flat Runtime reaches
280 modules and about 113,000 lines.  That graph includes historical archive
replays, scalar/A1 product orchestration, category-coordinate experiments,
and rank-four runners.  Connectivity therefore measures accumulated coupling;
it does not prove that all 280 modules form one scientific proposition or may
be deleted together.

The numbered v1--v12 Runtime ladder is also not an isolated chain.  Its
versions bind distinct component overlays, frozen candidate bytes, release
experiments, and independent replay inputs.  Removing only the Runtime
filenames would fragment those source-bound records.  Conversely, keeping a
failed executable merely because its frozen JSON remains is not justified.

Protected computations continue from their frozen safe copies and are not
part of this refactor boundary.

## Physical refactor order

1. Keep the flat component artifact and callback selector only for the named
   source-closed registry/`N`/based-ring controls while those controls have
   retained consumers.
2. For each direct base-Runtime consumer, identify its exact proposition.
   Move a retained proposition to the already existing direct component or
   live scientific boundary; do not introduce a compatibility Runtime.
3. Delete each obsolete owner/backend/glue/test cluster in the same increment
   that removes its last composite dependency, with a proposition-sized
   before/after control.
4. Reassess the base flat Runtime, flat CR-1 Runtime, and seven-layer current-
   control stack only after their real consumers are gone.  Remove their
   implementation, tests, and unconsumed candidate records together when the
   complete cluster is bounded.
5. Review numbered Runtime/component ladders by whole scientific consumer,
   preserving immutable candidate bytes and selected independent mathematics;
   never regenerate historical artifacts as a cleanup step.

The first safe deletion is therefore determined by a whole consumer leaf, not
by version number, file count, or the desire to make the stale composite test
green.
