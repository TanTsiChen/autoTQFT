# CR-1 successor compact profile and role inventory — 2026-08-04

## Decision and authority boundary

This report freezes the candidate artifact language used to connect the
receipt-backed scalar/A1 execution lane to compact successor support and claim
records.  It implements the representation decision in [ADR 0040](../decisions/0040-closed-artifact-reference-and-exact-byte-closure.md) without changing the
mathematical predicates proved by the solver, one-object verifier, C7 orbit
resolver, independent replay, or later admission layer.

The candidate registry is the exact union of:

- the unchanged 30-profile CR-1 scalar/A1 base, with registry identity
  `closed-artifact-profile-registry-sha256-2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262`;
  and
- the seven-profile receipt-backed successor overlay described below.

The resulting 37-profile candidate has registry identity
`closed-artifact-profile-registry-sha256-2783edee3dd6e9f59b3cf0d8124c40bf8600a2fd934cd2a64f949f5a6dc9d9ed`.
The compiler mechanically rejects any change to a base descriptor, missing or
additional profile, duplicate profile, role/target change, or different
registry identity.

A registry descriptor is not a scientific verdict.  A detached artifact
reference is not evidence.  The only usable transport unit is a freshly
resolved closure containing every exact byte assignment and every typed
dependency occurrence.  The registry, RuntimeContract, adapter, C7 result,
support, and claim candidates grant no admission, current-view, release,
writer, or product authority.  The primary-only claim candidate also declares
`scientific_authority: false` and never changes in place; the separately
required independent C6 replay and assurance/admission join must create new
downstream evidence and admission records.

## Immutable 30-profile CR-1 base

All exact-JSON profiles require canonical UTF-8 JSON and
`application/json`.  The five source profiles retain opaque exact bytes with
the media types shown.  `SOURCES` below means the exact target union
`implementation-source@v1`, `json-document-source@v1`,
`json-schema-source@v1`, `julia-source@v1`, and `python-source@v1`.

| Artifact profile | Media | Permitted dependency roles and target profiles |
| --- | --- | --- |
| `complete-exact-n-presentation@v1` | JSON | none |
| `complete-exact-nf-presentation@v1` | JSON | none |
| `complete-exact-nfr-presentation@v1` | JSON | none |
| `exact-runtime-attestation@v1` | JSON | none |
| `scientific-braided-child-implementation@v1-candidate` | JSON | `validator_component` → `SOURCES` |
| `scientific-braided-child-kernel@v1-candidate` | JSON | none |
| `scientific-closed-object-implementation@v1-candidate` | JSON | `validator_component` → `SOURCES` |
| `scientific-closed-object-kernel@v1-candidate` | JSON | none |
| `scientific-proposal-origin@v1-candidate` | JSON | `producer_output` → scalar-category proposal output or A1 primary output; `proposed_presentation` → complete `N/F` or `N/F/R`; `solver_input` → complete `N`, complete `N/F`, verification receipt, symmetry ruleset, or symmetry parameter |
| `scientific-scalar-category-proposal-output@v1-candidate` | JSON | none |
| `atlas-runtime-contract@v2-candidate` | JSON | `runtime_base_contract` → JSON document source; `runtime_component_registry` → JSON document source; `validator_component` → `SOURCES` |
| `scientific-scalar-category-receipt-chain-root@v1-candidate` | JSON | `fusion_proposal_bundle`, `braiding_proposal_bundle` → proposal bundle; `fusion_proposal_origin`, `braiding_proposal_origin` → proposal origin; `fusion_selected_proposal` → complete `N/F`; `braiding_selected_proposal` → complete `N/F/R`; `fusion_verification_receipt`, `braided_verification_receipt` → verification receipt |
| `scientific-solver-proposal-bundle@v1-candidate` | JSON | `proposed_presentation` → complete `N/F` or `N/F/R`; `solver_request` → solver request |
| `scientific-solver-request@v1-candidate` | JSON | `coordinate_domain` → complete `N`, complete `N/F`, or symmetry parameter; `solver_input` → complete `N`, complete `N/F`, verification receipt, symmetry ruleset, or symmetry parameter |
| `scientific-verification-receipt@v1-candidate` | JSON | `predicate_evidence` → complete `N/F`, complete `N/F/R`, braided-child kernel, closed-object kernel, or verification receipt; `runtime_contract` → exact runtime attestation; `validator_component` → `SOURCES`; `verified_subject` → complete `N/F` or `N/F/R`; `verifier_implementation` → braided-child or closed-object implementation |
| `scientific-a1-symmetry-receipt-root@v1-candidate` | JSON | `symmetry_proposal_bundle` → proposal bundle; `symmetry_proposal_origin` → proposal origin; `symmetry_selected_proposal` → complete `N/F/R`; `symmetry_verification_receipt` → verification receipt |
| `scientific-scalar-category-receipt-chain-root@v2-candidate` | JSON | `closed_artifact_runtime` → CR-1 RuntimeContract-v2; `legacy_receipt_root` → scalar receipt-chain root |
| `scientific-a1-symmetry-receipt-root@v2-candidate` | JSON | `closed_artifact_runtime` → CR-1 RuntimeContract-v2; `legacy_receipt_root` → A1 symmetry receipt root |
| `closed-artifact-receipt-state@v1-candidate` | JSON | `receipt_root` → runtime-bound scalar or A1 receipt root; `state_receipt` → verification receipt |
| `closed-artifact-receipt-assembly@v1-candidate` | JSON | `receipt_root` → runtime-bound scalar or A1 receipt root; `receipt_state` → receipt state |
| `symmetry-a1-s1-primary-output@v1` | JSON | none |
| `symmetry-construction-ruleset@v1-candidate` | JSON | none |
| `symmetry-constructor-parameter@v1-candidate` | JSON | `embedded_artifact` → symmetry ruleset |
| `implementation-source@v1` | `text/plain` | none |
| `json-document-source@v1` | `application/json` | none |
| `json-schema-source@v1` | `application/json` | none |
| `julia-source@v1` | `text/plain` | none |
| `python-source@v1` | `text/plain` | none |
| `complete-envelope-identity-node@v1-candidate` | JSON | `identity_dependency` → complete-envelope identity node |
| `complete-envelope-logical-root@v1-candidate` | JSON | `root_identity` → complete-envelope identity node |

The last two profiles are differential transport only.  In the successor lane
they may enter solely under the named N/context scope
`complete-envelope-atlas-n-context-input@v1-differential` or the claim-key and
N-parent scope
`complete-envelope-atlas-claim-key-and-n-parent-input@v1-differential`;
they are not a native compact successor representation and cannot be
relabelled as one.  RuntimeContract-v3 lists both scopes exactly instead of
hiding them under one aggregate compatibility flag.

## Seven-profile successor overlay

Every overlay artifact is canonical exact JSON with `application/json` media.
The role table is closed: an input batch cannot add a validator, role, target
schema, or artifact profile.

| Artifact profile | Exact dependency roles and target profiles |
| --- | --- |
| `scientific-verification-receipt-adapter-record@v1-candidate` | `source_closure_root` → receipt assembly; `source_receipt_state` → receipt state; `source_receipt_root` → runtime-bound scalar or A1 receipt root; `source_cr1_runtime` → CR-1 RuntimeContract-v2; `source_receipt` → verification receipt; `source_presentation` and `receipt_verified_subject` → complete `N/F` or `N/F/R`; `receipt_runtime_contract` → exact runtime attestation; `receipt_verifier_implementation` → braided-child or closed-object implementation; `receipt_validator_component` → `SOURCES`; `receipt_predicate_evidence` → complete `N/F`, complete `N/F/R`, braided-child kernel, closed-object kernel, or verification receipt |
| `atlas-based-ring-semantic-identity@v1-candidate` | none |
| `atlas-compact-category-semantic-subject@v1-candidate` | `based_ring_semantic_identity` → based-ring semantic identity; the compact artifact has its own full-body content address, while the body separately retains the claimed original `SP2` mathematical identity |
| `scientific-receipt-backed-context-subject-result@v2-candidate` | `successor_runtime` → RuntimeContract-v3; `presentation_evidence` → receipt adapter; `atlas_context_compatibility` → complete-envelope logical root; `semantic_parent` → based-ring identity at F level or compact F semantic subject at R level; `semantic_subject` → compact semantic subject; optional R-only `fusion_c7_result` → receipt-backed C7 result. The body retains the complete exact kernel receipt and the original `XR2` result ID rather than a lossy summary. |
| `scientific-receipt-backed-support-record@v3-candidate` | `successor_runtime` → RuntimeContract-v3; `presentation_evidence` → receipt adapter; `direct_c7_result` → receipt-backed C7 result; `atlas_context_compatibility` → complete-envelope logical root; `semantic_parent` → based-ring identity at F level or compact F semantic subject at R level; `semantic_subject` → compact semantic subject; optional R-only `fusion_support` → receipt-backed support |
| `scientific-receipt-backed-claim-record@v2-candidate` | `successor_runtime` → RuntimeContract-v3; `support_record` → receipt-backed support; `semantic_subject` → compact semantic subject; `semantic_claim_key` → complete-envelope compatibility root for the unchanged v1 semantic claim key; `required_parent_claim` → exact N-claim compatibility root at F level or receipt-backed F claim at R level |
| `atlas-runtime-contract@v3-candidate` | `base_cr1_runtime` → CR-1 RuntimeContract-v2; `base_atlas_runtime`, `effective_component_registry` → JSON document source; every `validator_component` occurrence → one of `SOURCES` with profile-correct media |

## Occurrence and exact-byte semantics

The physical closure deduplicates storage only by a validated exact artifact
address.  It does not deduplicate scientific obligations.  Every direct edge
is retained as a `(role, occurrence, exact reference)` entry, including two
different roles or occurrences that point to the same byte string.  There is
no arbitrary one-instance cap.  Equal addresses with unequal bytes are
quarantined as collisions; missing assignments, undeclared roles, wrong
target profiles, wrong media types, cycles, noncanonical exact-JSON bytes, and
unresolved references fail closed.

The compact semantic-subject artifact identity and mathematical spine identity
are deliberately distinct.  Local artifact validation checks the compact
record's complete-body content address.  Resolved-closure validation then
loads the exact based-ring identity, combines it with the declared level and
canonical F or joint F/R orbit signatures, reconstructs the registered `SP2`
identity, and requires exact equality with `original_identity_id`.  A locally
well-formed compact record therefore cannot acquire semantic authority merely
by copying an existing `SP2` string.  The based-ring dependency's outer
artifact ID must likewise equal the internal validated `BR2` identity; an
arbitrary alias is rejected rather than becoming a second semantic address.

For the successor records, fixed occurrence names preserve the semantic path:

- C7: runtime, presentation evidence, Atlas context, semantic parent,
  semantic subject, and the R-to-F C7 parent when applicable;
- support: the same context spine, direct C7 result, and the R-to-F support
  parent when applicable;
- claim: runtime, support, semantic subject, unchanged semantic claim key,
  and the exact N-to-F or F-to-R claim parent; and
- RuntimeContract: base CR-1 runtime, base Atlas runtime, effective component
  registry, and one indexed occurrence for every selected implementation or
  schema source.

Closure construction and graph resolution invoke no category solver,
pentagon, hexagon, or family enumerator.  Fixed resolved validators do replay
the deterministic semantic joins, context/receipt predicates, and compact
subject reconstruction selected by RuntimeContract-v3; they do not call the
solver or rerun local category algebra.  This separation removes repeated
representation work without weakening any local validity, exact-equivalence,
set-completeness, independent-replay, or admission obligation.

## Scope residuals

This frozen candidate covers the current scalar-category and A1 receipt
shapes.  Genuine multiplicity, matrix `F/R`, native compact Atlas N/context
artifacts, additional symmetry families, C6 independent mathematical replay,
assurance composition, released admission, state/assembly integration, and
the guarded product writer remain explicit later profiles or consumers.  They
are unsupported capabilities at this interface, not negative scientific
results and not permanent rank, multiplicity, memory, or time bounds.

That mechanical gate is now complete for both supported graph shapes.  Fresh
scalar two-receipt and A1 shared-receipt closures under this exact 37-profile
registry proved byte roundtrip, occurrence completeness, collision rejection,
exact `SP2`/`XR2` reconstruction, support-v3, and primary-only claim-v2 with
zero solver or local category-algebra execution in closure/record work.  The
next scientific gate is the separately profiled independent C6 mathematical
executor followed by assurance and admission; the remaining scope residuals
above stay open.
