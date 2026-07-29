# 0032 — Artifact-role cardinality, coalescence, and retained alternatives

**Status:** accepted scientific-design decision, 2026-07-29; proposal registry
and claim-record enforcement implemented; released content-bound validators,
guarded admission/writer integration, migration, and product authority deferred

**Builds on:**
[ADR 0022](0022-exact-categorical-refinement-child-contract.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0026](0026-same-child-umtc-profile-join.md),
[ADR 0027](0027-stage-i-core-characterization-vocabulary.md), and
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md)

## Context

The proposal-only Atlas registry already separates complete coordinate
artifacts from a compatible-unitarity witness and names the parent closure of
each `N/F/R` or refinement artifact. It did not yet specify three different
questions precisely enough:

1. how many validated artifact instances must cover one required semantic
   role;
2. when repeated requirements inherited through the profile DAG denote the
   same obligation; and
3. whether additional exact presentations or witnesses may be retained.

Conflating those questions creates errors in both directions. Requiring
exactly one artifact globally would mistake a record-format choice for
mathematical uniqueness and could discard valid alternative presentations or
witnesses. Requiring merely a nonempty artifact list would allow an unrelated
artifact to hide a missing `F`, `R`, refinement, or metric obligation.

The ambiguity was visible at the UMTC join. The proposal profile row named
only `balanced_coordinates`, although the compatible-unitary parent also
requires a positive dagger/metric witness. That witness could be recovered by
reading the profile ancestry informally, but release semantics cannot depend
on such an inference. Conversely, requiring byte-identical coordinate
artifacts from the modular and compatible-unitary proof paths would contradict
ADR 0026: distinct exact presentations may establish the same canonical
ribbon child after released exact-equivalence resolution.

## Decision

### D1 — A required role is a semantic obligation, not a file-count assertion

One runtime role occurrence is keyed by its registered role, artifact profile,
proved-value applicability, exact bound subject, and every validated relation
or join endpoint that gives the role meaning. Type equality, a shared lower
parent, a filename, a digest, or a fingerprint is insufficient.

Each role applicable to the claim's exact proved value has cardinality:

```text
minimum validated artifact instances = 1
maximum validated artifact instances = unbounded
```

The minimum is a completeness obligation. The absence of an upper bound
prevents storage policy from becoming a false uniqueness theorem. It is not a
requirement to manufacture redundant representations.

### D2 — Every supplied admitted instance is retained and validated

When a claim supplies several distinct artifact identities for one role, the
guarded admission path validates every supplied instance and retains every
one in the immutable closure. It cannot select one by arrival order, source
priority, size, runtime, or convenience.

Distinct coordinate presentations may coexist only after released exact
identity and equivalence validation binds each one to the required exact
subject and endpoints. Failure to establish that binding is nonterminal or a
typed conflict candidate; it is never resolved by silent selection.

An identical canonical artifact reference repeated within one canonical set
is rejected as a duplicate key. This removes a noncanonical repeated
reference, not a distinct presentation or proof.

### D3 — Coalescence merges obligations, not scientific artifacts

Profile inheritance may reach the same semantic role by several paths. Those
role occurrences coalesce only when the released registry and validators
establish the same role, artifact profile, exact subject, and exact relation
endpoints. One valid artifact instance may then cover every coalesced
occurrence.

Distinct artifact identities remain distinct even when they cover a
coalesced obligation. Byte equality is neither required nor sufficient for
subject equality. Roles with different artifact profiles or endpoint
semantics never coalesce merely because one artifact contains similar data or
references the other.

### D4 — Coordinate ancestry may cover weaker coordinate roots

The artifact-profile DAG mechanically records complete coordinate ancestry.
For example, an admitted `r_coordinates` artifact contains its exact
`f_coordinates` parent, and a balanced artifact closes its registered braided,
induced-pivotal, and common-parent obligations. A stronger coordinate root may
therefore cover a weaker inherited coordinate-root obligation after every
runtime endpoint relation passes.

A profile witness is not a coordinate root. In particular, the balanced
parent referenced by a metric witness does not allow the metric artifact to
replace the independently required balanced coordinate anchor.

### D5 — Local roles and effective roles are separate and mechanically linked

Every categorical profile declares local artifact roles for its own exact
subject and local data. Each role states whether it applies to every exact
Boolean value, only a proved `true`, or only a proved `false`. No role may
infer its applicability from artifact absence. The registry also carries the
effective roles obtained by traversing the complete profile DAG, coalescing
repeated obligation types and value domains, and removing only weaker
coordinate roots covered by the registered complete coordinate ancestry.

The validator recomputes the effective roles and requires exact equality with
the serialized rows. The effective list is therefore explicit for reviewers
and consumers but cannot drift from the profile and artifact DAGs.

### D6 — A positive UMTC has two explicit effective artifact roles

For exact value `true`, the effective artifact closure of
`unitary_modular_tensor_category` contains:

```text
subject_coordinates          -> balanced_coordinates
compatible_unitary_witness   -> compatible_unitary_metric
```

The balanced coordinate role applies to both proved values; the compatible-
unitary witness applies only to `true`. A proved-negative UMTC claim therefore
does not require the positive metric whose nonexistence or failed construction
may be the subject of the proof. It still requires complete balanced
coordinates, exact parent-claim semantics, and affirmative obstruction,
exhaustion, or theorem evidence for its false value.

The balanced obligations inherited through the modular and
compatible-unitary branches coalesce only on the same exact ribbon child and
validated endpoints. For value `true`, the metric remains a distinct mandatory
role. Parent
claims may retain different exact balanced presentations when released exact
equivalence resolves both to that child; byte identity is not required.

### D7 — Additional artifacts are connected, typed, and non-substitutive

An admitted claim may retain zero or more additional artifacts. Every such
artifact must have a registered type, exact content binding, and a validated
relation to the claim subject, a required artifact, or another admitted node
in the same closed support graph. It cannot satisfy a missing required role,
change the claim key or subject, or independently grant a verdict.

Unregistered or disconnected material may remain in a proposal, attempt, or
validation annex. It cannot enter the admitted product closure as an opaque
extra.

### D8 — A positive witness cannot define a negative by its absence

`compatible_unitary_metric` is a positive existence witness. At least one
valid instance establishes that witness role. Absence of a supplied witness,
rejection of one candidate, timeout, resource exhaustion, unsupported input, or
implementation failure does not prove nonexistence.

A negative compatible-unitarity claim requires its own complete exact
exhaustion, obstruction, or theorem-application evidence under a released
negative proposition profile. It cannot be represented by artifact
cardinality zero.

### D9 — Alternative proof paths remain independent logical claims

The one-assurance-bundle slot in the current claim-record proposal is a
physical support boundary, not a limit on scientific evidence. A bundle may
contain every item needed by its proof. Genuinely independent proof paths
normally mint independent compatible immutable claim records under the same
claim key, as required by ADR 0028; an assembler retains them all.

## Rejected alternatives

- **Exactly one artifact per role:** confuses one record's selected support
  with uniqueness of a mathematical presentation or witness.
- **At least one artifact anywhere in the claim:** permits an unrelated
  artifact to mask a missing role.
- **Witness-parent substitution:** would allow a metric container to hide a
  missing independently validated coordinate anchor.
- **Hash- or byte-based coalescence:** integrity and presentation equality do
  not decide exact categorical subject identity.
- **Select one of several valid artifacts:** loses evidence and makes
  scientific output depend on arbitrary ordering.
- **Treat a missing positive witness as false:** collapses incomplete search
  or operational failure into a mathematical negative.

## Consequences

- At acceptance, `atlas-subject-artifacts@proposal-7` recorded value-scoped
  local and mechanically compiled effective roles, the unbounded instance policy,
  exact duplicate rejection, retained alternatives, connected additional-
  artifact semantics, and the explicit two-role positive-UMTC closure. The
  current successor proposal v10 retains those semantics while adding later
  MC-4/MC-5/MC-6 identity roles.
- Each claim-contract successor is rebound to its exact subject/artifact
  registry revision; no old artifact acquires the successor binding.
- The proposal claim-record mechanism resolves every supplied artifact through
  its registered identity profile, calls a profile-specific validator, checks
  same-subject or declared direct-parent binding for required roles, validates
  connected extras, rejects duplicate exact references, and retains all
  distinct alternatives. These typed callbacks are explicit proposal
  boundaries, not released or independently content-bound scientific
  validators.
- Integrating value-scoped roles also closes the proposal conjunction-polarity
  path required by ADR 0026: positive same-subject conjunctions require every
  registered conjunct proved true; negative conjunctions require at least one
  registered conjunct proved false, and every supplied refuting conjunct must
  be false on the same exact child.
- Adversarial controls reject a hidden positive-UMTC metric, a metric made
  mandatory for a proved negative, witness-for-coordinate substitution, a
  fixed artifact upper bound, arbitrary selection, detached extras, and
  absence-derived negative semantics.
- Proposal v2 claim, assessment, and attempt records each bind one AB v1.
  The AB binds the exact assertion and outcome to one self-contained complete
  proof-artifact package, freshly replays its exact bytes, and verifies the
  evidence/replay bijection and support-accounting digest. This establishes
  only internal closure of supplied proposal support; expected-run output
  completeness and released validator authority remain separate obligations.
- These are proposal mechanism guarantees only. Release remains blocked on
  content-bound subject and endpoint extractors, complete coordinate and
  metric validators, a released additional-artifact relation validator,
  released assurance-bundle validation, expected-run accounting, guarded
  admission, and a human-reviewed release manifest.
- No existing KB object, claim, artifact, identity, or product row acquires
  successor authority through this decision or its proposal implementation.
