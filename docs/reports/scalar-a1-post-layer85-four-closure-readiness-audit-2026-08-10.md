# Scalar/A1 post-Layer-85 four-closure readiness audit

Date: 2026-08-10

Status: the fixed terminal profile projection is independently replayed through
all 85 profiles.  A corrected three-entrypoint downstream-acceptance inventory
and a stdlib-only independent reconstruction of its static,
registered-dynamic, and repository-file safety sets now pass.  The positive
authority inventory is also independently reconstructed, including exact
equality of its 179 selected instance edges.  The 389-file inventory is not
the execution boundary of the complete scientific release run. None of the
four complete ADR-0043 release closures, the portable package, external
trust, fresh release replay, or any authority is established.

## Audit result

The work remains on the Stage-I scientific critical path, but the next release
gate is not another terminal profile layer.  It is the exact release-unit
boundary required by
[ADR 0043](../decisions/0043-exact-authority-projection-and-four-closure-release-unit.md).

Layer 85 proves the exact interpretation of the fixed terminal scientific
graph: 85 profiles, 1,015 artifact payloads, and 6,639 typed occurrences.  It
does not prove that this terminal graph is the complete release unit.  In
particular, the reviewed semantic seed is not one of the 1,015 terminal
payloads.  The current authority-acceptance candidate contains 474 distinct
artifact references: 466 occur in the terminal payload set and eight do not.
Those eight include the semantic seed, direct Runtime, callback/component/
effective roots, repository envelope, qualification profile registry, and the
terminal manifest itself.  Therefore neither `85/85` nor `1015/6639` can be
promoted into an artifact-and-occurrence release-closure claim.

The prior execution audits are also correct only at their stated seed scope.
The 2,740 unresolved-dispatch count belongs to the direct profile compiler plus
the registered profile callbacks.  The accepted semantic seed names three
actual adapter entrypoints.  Re-deriving from all three expands the mechanical
boundary as follows:

| Inventory | Compiler/callback checkpoint | Accepted three-stage chain |
|---|---:|---:|
| static local modules | 114 | 132 |
| static local import edges | 483 in the dependency checkpoint | 562 |
| registered-dynamic expanded modules | 120 | 138 |
| registered repository files | 284 | 303 |
| mechanically named existing paths | 266 | 300 |
| conservative repository-file union | 352 | 389 |
| positively reached functions | 911 | 1,154 |
| resolved positive call edges | 1,883 | 2,616 |
| unresolved dispatch sites | 2,740 | 3,587 |
| lexical import sites | 1,115 | 1,259 |
| selected external import names | 35 | 37 |
| unresolved external call sites | 318 | 383 |

The expanded graph still reaches no matrix adapter and no Runtime-v10 through
Runtime-v12 predecessor.  The numerical increase is not a regression in the
scientific chain.  It corrects the quantified execution seed from a component
compiler to the three entrypoints that the accepted proposition actually
uses.

## New mechanical evidence

The compact candidate
`scalar-a1-release-direct-chain-execution-sha256-11061b152e67fb1a5c99d116115e1547077b119fe9a1aef058828519210e4d4e`
binds:

- the three adapter module/callable pairs directly from the reviewed semantic
  seed;
- exact sorted-set commitments for 132 static modules, 562 static import
  edges, 16 dynamic-import sites, 138 registered-dynamic modules, 107 exact
  registry entrypoint declarations, 303 registered repository files, and 300
  mechanically named existing paths;
- the exact 389-file mechanical safety union, with all bytes named by
  repository-relative paths and content digests;
- the 37-file supplement beyond the older 352-file compiler envelope,
  including both downstream direct adapters and the direct qualification
  Runtime; and
- diagnostic commitments for 1,154 positive functions, 2,616 resolved calls,
  3,587 unresolved dispatch sites, 1,629 exact runtime leaves, 1,259 lexical
  imports, 561 selected local import edges, 37 external import names, and 383
  unresolved external calls.

The large reconstructible row sets are committed as canonical sorted-set
digests rather than copied into another large record.  This changes no
scientific predicate and avoids turning repeated evidence serialization into
the dominant operation.

The stdlib-only receipt
`scalar-a1-release-direct-chain-execution-independent-replay-sha256-4c4d0b2ba415037df6963366c9ed19d438fb4fd923de9e145e063f43e777364c`
independently reparses the semantic seed and source syntax, resolves the
registered dynamic entrypoints and dependency maps, reconstructs all 389
repository-file rows, and proves exact equality for the static,
registered-dynamic, and repository safety sets.  It deliberately does not
claim independent reconstruction of the positive call diagnostic, complete
execution influence, or source closure.

An independent positive-authority reader separately starts from the persisted
semantic seed, both Runtime records and their repository components, the
independent profile and callback readers, all three adapter source ASTs, and
the terminal observation. It validates the terminal index and occurrence
ordering, uniqueness, DAG reachability, and all 6,639 profile-typing
relations, then exactly matches the 179 selected acceptance edges. Receipt
`scalar-a1-release-authority-positive-independent-replay-sha256-73a126756cd08df8470dd832064ed0d803d7fe241377dc8a8c84687e9fe7350d`
therefore establishes equality of the named positive inventory. It does not
reconstruct the twelve denial boundaries, supply the terminal artifact
payload bytes, or establish the complete authority graph.

## Execution-phase boundary correction before enforcement

The three adapters in the semantic seed are the correct roots for the
downstream acceptance transformation, but they are not the roots of the full
release-required scientific computation.  The distinction is mechanical:

- `atlas_fr_receipt_backed_subject_test.py` imports Runtime-v11 and
  Runtime-v12 at module initialization, obtains the two closed routes from a
  historical test fixture, and only later invokes the direct route and
  downstream adapters;
- both direct occurrence-capture programs import that historical vertical and
  substitute selected downstream calls.  The downstream capture states
  explicitly that predecessor imports make it unsuitable as an
  execution-influence closure;
- the Layer-85 independent receipt keeps `category_algebra_recomputed`,
  `complete_execution_influence_closure`, `exact_source_byte_closure`,
  `complete_artifact_occurrence_release_closure`, and
  `fresh_release_replay_complete` false; and
- the clean direct terminal replay keeps
  `registered_algebra_entrypoint_inventory_complete`,
  `complete_category_algebra_nonexecution_established`,
  `subprocess_and_other_thread_execution_guarded`,
  `complete_execution_influence_closure_established`, and
  `exact_source_byte_closure_established` false.

Consequently the 389-file set is a valid conservative safety envelope for the
three-stage downstream acceptance sub-chain.  Enforcing it as the final
release allowlist would omit the producer and primary mathematical validation
phase and would violate ADR-0043 D2, D3, D4, and D8.  Such enforcement is
prohibited until direct full-release phase roots are explicit and their
separate closures are mechanically derived.

The required release execution is phase-specific:

| Phase | Required behavior | Boundary consequence |
|---|---|---|
| proposal/producer and primary mathematical validation | construct the two exact inputs and run every release-required solver, ideal, pentagon, hexagon, C6, C7, and equivalence path | mathematical entrypoints are required inputs to this phase and cannot be denied by the downstream envelope |
| assurance and downstream acceptance | consume frozen exact mathematical outputs, build memberships, assurance, qualification, and origin support | the 389-file inventory is evidence for this sub-boundary; mathematical recomputation must be fatal after assurance |
| independent replay | reconstruct the accepted mathematical and occurrence claims through distinct Python/Julia implementations | its roots and runtime suppliers are separate from the primary phase and must be included in the complete release unit |
| archive and handoff | persist exact artifacts object-first and the terminal root last | archive code and every handed-off byte are typed release dependencies, not incidental file access |
| package verification and relocation | independently reconstruct all selected bytes outside the package being authenticated | the verifier and out-of-package trust root cannot be supplied by the package under verification |

This is a scientific phase boundary, not a request for a generic sandbox or a
new control-plane subsystem.  Existing digest selection, empty-environment,
read-only-mount, and no-fallback mechanisms may later enforce the derived
sets, but they cannot define those sets.

## Direct-validation checkpoint and producer boundary

The first additive implementation step preserves all historical candidate
bytes while removing their initialization from the reusable entrypoint:

- the already evidence-bound 83/85 projector remains byte-for-byte unchanged.
  A separate additive projector removes exactly the three qualification and
  two origin-support schemas from its reviewed direct 85-profile output to
  reconstruct the exact 80-profile ancestor.  All three documents, raw
  bytes, and references equal their historical composed counterparts;
- a stdlib-only module-initialization graph over the reusable vertical and
  the new direct validation candidate reaches 176 repository modules and does
  not reach Runtime-v10, Runtime-v11, Runtime-v12, the matrix pair/profile
  path, or any historical downstream adapter.  Those modules remain available
  only behind the explicit historical-differential loader; and
- `scalar_a1_release_direct_validation_vertical_candidate.py` selects the
  direct 80/83/85 registries and all three direct adapters, disables the
  unselected common 81-profile matrix-bearing join, and keeps algebra fatal
  after assurance.

That candidate is deliberately not called a full release driver.  It still
obtains both input routes from the historical exact fixture constructors and
therefore records producer/solver rerun, complete execution influence, exact
source bytes, and fresh release replay as false.

The missing producer operation must not be confused with missing solver
machinery.  `symmetry_a1_s1_crosspath.solve_category` already implements the
correct source-blind category phase: it receives the released-L0 N-only
`R2_001` input, freezes complete F and braided evidence before reading the A1
release, and has independently replayed the complete two-F-orbit/four-joint-
F/R-orbit result.  This is the producer that a final release run must reuse.

`solver_verifier_scalar_a1_exact_intersection_fixture` supplies valuable real
solver/verifier and complete-batch controls, but it is a different
proposition.  It constructs A1 first, uses the A1 exact NF bytes to select one
of the two F parents, and only then solves the braidings above that selected
parent.  It therefore cannot replace the frozen source-blind whole-category
phase, even though every proposal batch it actually emits is losslessly
retained.

The remaining interface gap at that checkpoint was initially phrased as a
conversion of the selected post-freeze intersection into an ordinary proposal
bundle and CR-1.  The later provenance audit corrected that wording.  Once only
frozen campaign bytes are available, the adapter may transport and verify them
but cannot truthfully assert a new solver invocation, normal return, raw-engine
candidate count, or producer origin.  A future fresh causal run may retain its
genuine proposal archives directly.  Both paths must retain complete sibling
evidence and hand exact bytes—not process-local Python objects—across the phase
boundary.

That interface now has an additive no-authority candidate.  The
`scalar_a1_source_blind_postfreeze_bridge.py` checkpoint first freshly
validates the promoted cross-path release, retains the complete promoted
release tree plus the exact repository-relative campaign-manifest bytes, and
freezes both F and all four joint F/R presentations before constructing the A1
proposal.  Because the historical proposal interface requires a route-local
`cat` equal to its parent, the bridge owns one explicit transport projection:
only `cat` changes.  Schema, index convention, reference ring, labels, unit,
N, F, R, unresolved-coordinate list, and multiplicity flag remain exact under
the projection, while both source and transported bytes remain content
addressed.  The transported category rows are not re-described as solver
outputs: their batch and lineage explicitly deny producer invocation, normal
return, and raw-engine-candidate accounting, and their artifact addresses are
disjoint from solver-proposal addresses.

Reopening no longer accepts derived metadata merely because a reminted handoff
is self-consistent.  It rechecks the promoted manifest's fixed scientific scope,
the release and promotion-attestation envelopes, every release-tree digest, the
strict complete-F/R result, every source path, F and joint-F/R orbit number,
terminal verdict, source and transport route label, comparison result, and the
unique pair-4 intersection.  Missing source bytes and self-consistent mutations
of the completeness flag, F orbit, R verdict, or R route label fail closed.
The ordinary verifier then proves both F and all four joint F/R siblings plus
the A1 proposal.  The selected scalar receipts enter a no-authority
transport-verification summary, not the producer-specific proposal CR-1.  The
A1 proposal independently closes through its ordinary current-byte,
non-runtime-bound constructor CR-1.  A
typed scalar transport-to-release/CR-1 successor remains an explicit open
interface rather than manufacturing producer provenance.

The reminted exact handoff is
`scalar-a1-postfreeze-handoff-sha256-364af0ddd2f90cd445e6ad8328252d1f7207e4d844d2e9dcb148f2a4c415c91d`;
it accounts for 18 source artifacts and 36 total pre-verification assignments.
The reminted end-to-end control completed in 269.95 seconds with a
1,385,562,112-byte maximum resident set and zero swap or block I/O.  These are
diagnostics, not proposition bounds.  This closes the exact post-freeze
transport checkpoint, not producer closure.
It replays an already promoted source-blind release; it does not invoke a fresh
N-only category solve, grant any authority, establish a transitive source tree
for the solver/runtime/L0 inputs, or yet bind the transport handoff and all
sibling receipts into the final release profile and occurrence graph.

A separate fixture-input-backed execution of
`scalar_a1_release_direct_validation_vertical_candidate.py` subsequently
passed the selected direct 80/83/85-profile release, qualification, and
origin-support vertical for both routes, four fresh independent Julia origin
projections, and the final A1 construction binding. Runtime-v10/v11/v12 and
the matrix candidate remained outside that entrypoint. The process used
8,031.83 user plus 171.59 system seconds (8,203.42 CPU seconds), reached
1,141,637,120-byte maximum RSS, and performed zero swap and zero block I/O.
Its 19,675.68-second elapsed time includes host sleep and therefore is not an
algorithmic timing baseline. This is independent evidence for the direct
downstream boundary, not composition evidence: the run used the reviewed
fixtures, did not consume the post-freeze handoff, and did not rerun the N-only
producer. A single exact bridge-to-direct execution remains required.

## Four-closure status

| ADR-0043 closure | Mechanically established | Still required before release |
|---|---|---|
| authority acceptance | reviewed semantic seed; ten direct Runtime roots; 85 profile nodes; 677 type edges; 170 callback slots; three adapter stages; 179 selected terminal instance edges; independent exact equality of that positive inventory and independent structural/type checking of the terminal graph | complete graph reconstruction beyond the positive subset; persisted fresh denial replay for all twelve negative classes; package- and hostile-process substitution controls |
| execution influence | actual three-entrypoint downstream-acceptance static and registered sets; exact positive-call diagnostics; independent equality of the static/registered/repository safety subsets | direct full-release phase roots without broad predecessor initialization; separate primary-mathematics, downstream, independent-replay, archive, and package-verifier influence sets; phase-specific enforcement; exact import, file, native-load, thread, network, and subprocess policy; external runtime suppliers; independent reconstruction and fresh adversarial replay |
| exact source bytes | exact current bytes for the 389-file repository safety union; independent equality for that union; separate current-machine external-runtime inventory; exact promoted-release tree, campaign manifest, source/transport presentations and batch artifacts in the post-freeze bridge | decide the final selected influence boundary mechanically; bind the fresh producer's transitive L0, solver, CPython, stdlib, distributions, Julia, package, artifact, native and selected system bytes; independently rebuild and relocate the portable package |
| artifact and typed occurrences | independent Layer-85 equality for the terminal 1,015 artifacts and 6,639 occurrences, including exact route/assurance/origin joins; complete exact assignment accounting inside the post-freeze handoff | derive the release-unit union from the semantic seed, producer handoff, every sibling receipt, Runtime/profile roots and terminal proposition; add every nonterminal-root role occurrence; independently prove exact set equality without treating either the terminal manifest or the handoff as the whole release unit |

The independently matched 389-file set is a conservative mechanical safety
boundary for the downstream acceptance sub-chain, not a whole-release
execution allowlist and not an exact source-closure claim.
Likewise, the 3,587 unresolved dispatch sites are not evidence that 3,587
handwritten target decisions are scientifically necessary.  The accepted
implementation method permits a coarser exact authority boundary: bind every
selected module and runtime supplier in full, expose only the reviewed
entrypoints, and fail closed on every import, file read, native load, network
operation, or subprocess outside the reviewed manifest.  A positive runtime
trace remains adversarial evidence rather than a completeness proof.

## Science-first audit

The correction satisfies the project's priority order.

- **Correctness:** the execution inventory starts from all three accepted
  adapters.  It does not omit the downstream qualification and origin-support
  stages merely because the earlier compiler audit was smaller.  The direct
  validation candidate still runs the primary F/R mathematics, C6, C7, the
  scalar/A1 release memberships, and their exact release-basis equivalence.
  It omits only the duplicate post-assurance common 81-profile representation,
  whose profile registry imports the unselected matrix pair candidate; the
  historical differential retains that evidence unchanged.
- **Accuracy:** terminal scientific evidence, authority acceptance, execution
  influence, source bytes, and artifact occurrences remain different
  propositions.  Each true field states only the subset independently
  reconstructed.
- **Completeness:** every mechanically named repository byte in the selected
  three-stage safety universe is retained.  The fixture-backed input and
  missing fresh-producer/typed-occurrence integration remain blockers rather
  than being inferred from the now-passing promoted-release bridge.
  Unresolved dispatch and external dependencies likewise remain blockers
  rather than negative-reachability claims.
- **Rigor:** content identities, exact set commitments, duplicate rejection,
  source-byte checks, independent syntax reconstruction, adversarial remints,
  and all no-authority fields are mechanically tested.

No rank, level, time, RAM, call-count, file-count, or package-size threshold
was introduced.  The larger boundary is accepted because the proposition
requires it.  Performance remains diagnostic and secondary.

## Correct next order

1. Retain the three-entrypoint inventory as the downstream-acceptance
   sub-boundary; do not use either it or the narrower compiler inventory as a
   whole-release fact.
2. Complete the direct phase roots.  The direct 80/83/85 validation candidate,
   broad-predecessor-free initialization boundary, and exact post-freeze
   promoted-release bridge now exist.  Next give the handoff and its complete
   verification result fixed typed profiles, bind every sibling receipt and
   source occurrence, and feed the two selected CR-1 roots into the direct
   downstream vertical.  Then replace promoted-release replay with a fresh
   `solve_category` run under the same interface.  Do not use the match-guided
   intersection fixture as whole-category producer evidence.
3. Mechanically derive separate execution-influence and exact-source sets for
   the primary mathematical, downstream acceptance, independent replay,
   archive/handoff, and package-verifier phases.  Independently reconstruct
   each set before enforcing a phase-specific policy: mathematical entrypoints
   are required before assurance and fatal after assurance.
4. Retain the independently matched positive authority inventory and persist
   all negative-boundary replays. Package-substitution and hostile-process
   controls remain downstream of an actual frozen package; their absence must
   not be hidden by calling positive-set equality a complete authority graph.
5. Mint the generic qualification Runtime/component successor only from the
   closed source set, then derive the unified semantic-seed/Runtime/terminal
   artifact-and-occurrence closure and independently prove exact equality.
6. Build the repository-portable exact-byte package, select an out-of-package
   trust record by a later human decision, run the complete fresh release
   replay, inspect the frozen activation diff, and only then consider immutable
   authority.

This ordering does not delay category or symmetry proposal research, but none
of that parallel candidate work can substitute for the first scalar/A1
release-unit proof.
