# Scope, stages, status — the canonical map

> **2026-08-29 architecture and mainline-refactor successor:** the
> [whole-repository language/backend audit](reports/python-julia-native-backend-architecture-audit-2026-08-28.md)
> establishes a reproducible tracked-file inventory, and the human review has
> accepted
> [ADR 0052](decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md).
> The accepted cut makes Python the default new control plane,
> consolidates cross-language or replaceable native exact boundaries behind
> narrow structured adapters, permits Julia
> only for justified exact/threaded/independent-compatibility kernels, places
> solver migration before verifier migration, and requires new Z14 control,
> accounting, progress, and conservative resume to be Python-owned before the
> first long call.  It does not require eliminating the current Julia exact
> kernel before Z14 and does not authorize a cosmetic rewrite or custom large
> C/C++ kernel.
> The first consumer-scoped cutover is implemented and qualified: the v2
> proposal adapter delegates only configured Julia command construction to
> `prototype/backends/julia_process.py`; its environment scrub, process I/O,
> typed output/failure semantics, progress, and accounting remain local.  The
> shared boundary shape tests, dependency-closure controls, and a real Julia
> end-to-end differential pass.  The active finite-symmetry search chain is
> grouped under `prototype/search/`, and two superseded fixed-calibration
> executors were deleted rather than wrapped.  This is the first reduction of
> real boundaries and root-level code, not a migration denominator or blanket
> rewrite.  Next: run the real four-plus-four model calibration when provider
> configuration exists; continue deterministic symmetry search meanwhile;
> compare solver backends on fixed exact workloads; retire Julia driver/glue
> only when pulled by a live consumer; consider the canonical verifier last.
>
> **2026-08-28 exact-pair provenance correction:** the historical
> exact-`e6b475d7` Z5 survivor-1-versus-10 root contains a valid exact
> permutation-gauge witness but incorrectly names that execution as the direct
> table-equality route.  Current persisted replay therefore rejects the root;
> it is historical evidence, not an admissible current category-v2 pair or
> partition edge, and its bytes are never rewritten.  The corrected producer
> distinguishes direct, pair-wide structured-permutation, and Gröbner routes,
> while the replayer reconstructs the same deterministic first applicable
> route before replaying the exact witness.  The new proved-parent handoff
> consumes an exact positive pair only to avoid repeating C1--C5 and always
> reruns complete C7.  It binds every input before and after execution, carries
> no independent-implementation claim, and grants no identity, quotient,
> resume, release, writer, or product authority.  Exact clean commit
> `f43d2c19` has now produced the required immutable successor root
> `cyclic-near-group-seed-survivor-equivalence-sha256-0726aa6af27a9fbfc7e908d3d0f6f0c83abc4314dcda706272792f2f86d24973`.
> Its producer and a separate proved-parent replay agree on the structured
> relabelling-2 witness, and the handoff emits terminal category-v2 pair
> disposition `CPD22-sha256-f4ec5c8b15ce8ed2447f15553a00aea1b8ec6997c7ca993ce535e2e3dba23c8b`
> without rerunning a C1--C5 matrix predicate.  The full safe-copy persisted-
> replay suite subsequently passed `168/168` in `5m14.7s` with exit status zero
> and transcript SHA-256
> `35879f988b332bd42d62e81f8993dbf980ca5854e8a0a8392c0e2f7f7fe5da45`,
> fully qualifying the implementation change at its declared scope.
>
> Fresh current-process reopen now establishes complete verifier-positive Z5
> bundles for all ten survivors.  The survivor-4 and survivor-7 immutable runs
> at exact commit `35d5392d` returned zero with complete 26-artifact roots and
> `61,250/61,250` matrix pentagon predicates.  This establishes ten valid
> presentations, not ten distinct categories.  The historical 1-versus-10
> witness establishes the mathematical equivalence but its route-mislabeled
> root remains ineligible.  The fresh corrected root and category-v2 handoff now close the
> selected 1-versus-10 edge at candidate-evidence scope; the full ten-member
> quotient remains open.  The A1 construction and its dense-versus-path
> differential remain
> distinct: differential members 5--12 have root-last `COMPLETE`, while level
> 13 has terminal raw output but no member `COMPLETE`.  A conservative
> same-campaign continuation has imported only 5--12 and is rerunning level 13
> as a whole in a fresh output root.  Two R4 workers remain active and
> unchanged: batch8-mstd and
> toric-v8fix.  They supply operational/performance observations only.
> A clean-`409efdeb` production call has deeply reopened the complete ten-root
> inventory, freshly replayed the corrected pair, and reached the adaptive
> planner.  It returned `PAIR_REQUIRED`, emitted no partition or authority,
> and selected survivor 10 versus survivor 7 as the first complete-scope exact
> pair.  Exact commit `e535c8e6` passed the complete pair battery, reproduced
> that request, and started the pair from a fresh immutable root.  Its bounded
> positive routes missed before the complete path entered coefficient-home
> construction; no negative verdict follows.  Exact commit `708c2fbd`
> centralizes exact QQBar de-duplication before `minpoly` and adds timed
> coefficient-field stages.  Exact successor `4b2a6c48` reuses classified
> minimal polynomials only within one coefficient-home call while retaining
> exact order and descriptor semantics; `42f42fe0` then exposes candidate
> scaling/addition, generator/value minimal polynomials, field construction,
> factorization, and exact embedding matching as paired verdict-inert phases.
> Focused gates and the full immutable Python-plus-Julia matrix-equivalence
> battery pass.  The older real-input observation retained 66 unique values
> from 2,994 coordinates and reached primitive merge 44/63.  All 82 stacks in
> a bounded main-thread sample were inside QQBar binary arithmetic over FLINT
> factorization before that candidate returned, strongly locating—not solving—
> the current hour-scale candidate-root arithmetic wall.  No real-input speedup
> is established.  Exact candidate `f0bbf466` now supplies a separate,
> non-default coefficient-field construction that never forms each successive
> primitive generator by QQBar binary addition.  It factors the incoming exact
> minimal polynomial over the current field, selects one factor by unique
> overlap across the complete certified Acb root enclosures, constructs the
> selected relative extension, converts it to an absolute simple field, and
> transports all retained coordinates through the exact isomorphism.  It
> enumerates an exact QQBar primitive root once at the end and reuses that root
> enumeration in the unchanged embedded-field descriptor.  Factorization,
> factor-root isolation, relative construction, absolutization, embedding
> enumeration/selection, coordinate transport, final exact-root enumeration,
> and descriptor construction all have pre/post progress events.  Real,
> complex, already-contained, overlapping-subfield, throwing-observer, exact
> coordinate, and independent descriptor-replay controls pass; the immutable
> matrix-equivalence battery passes on `f0bbf466`.  Label-only successor
> `822505a2` identifies the emitter as `embedded_relative_candidate@v1` and its
> focused gate passes.  The public `coefficient_home` still selects the old
> route.  No real Z5 timing, default-route replacement, pair verdict, or
> scientific authority follows.  The immutable production pair and isolated
> observation are both nonterminal and partial state from neither is reusable.
> Exact commit `18207c40` adds only the read-only experiment entry needed after
> the older duplicate returns.  It reuses the exact matrix loader and pair
> value order, runs the non-default constructor, reconstructs its descriptor
> through the public replay path, proves both coordinate maps by exact QQBar
> equality, and emits a hash/count/degree/timing summary with every authority
> false and no descriptor body.  The A4 exact and CLI controls pass; this is
> neither real Z5 performance evidence nor a downstream pair disposition.
> Exact commit `bddda97c` then routes the same constructor through an internal
> proved-parent pair seam while the public pair entry still pins the default
> constructor.  The focused Julia receipt controls pass 31/31, and the full
> immutable matrix battery returns zero.  Exact commit `7b1098c0`, with
> transport-test successor `eb421937`, carries that single registered,
> default-off request through the existing Python snapshot executor and the
> existing Z5 survivor-pair owner.  Default argv is unchanged; experimental
> kernels bind requested/observed route evidence and cannot reopen as default
> results.  A fresh A4 executor differential returns the same terminal
> `DISTINCT` outcome and exact proof kind under both constructors.  This closes
> the experimental downstream plumbing, not a real Z5 run, speedup, activation,
> or public-route decision.
> The earlier eight-member survivor-10-versus-5 result remains a diagnostic of
> incomplete scope and is not executable work.  See the
> [complete-inventory review](reports/z5-complete-verification-inventory-and-next-pair-2026-08-28.md).
>
> **2026-08-28 science-mainline successor:** ADR 0051 fixes the first rapid
> iteration chain as method-labelled source-blind proposal -> cheap exact
> prefilters/exactification -> complete profile data -> one complete ordinary
> verifier run -> exact internal identity/equivalence -> retained candidate.
> For the first braided pilots, category yield means complete exact `N/F/R`;
> partial `N`, a structured ansatz, a family label, or a generated response is
> still only a proposal.  Proposal method and mathematical coordinate are
> independent: category and symmetry remain coequal mandatory coordinates,
> while deterministic, LLM-guided, literature-informed, GAP-assisted, and
> human proposal are replaceable methods with no verdict authority.  The
> matched first LLM calibration may use equal slots, but no permanent LLM
> percentage is accepted; adaptive allocation requires terminal controlled
> evidence and retains a deterministic exploration floor.
>
> Commit `6021f16d` added the first portable GAP-to-complete-category control.
> GAP replays the complete character and full-`N` tensors for
> `Rep(S3)`, the order-22 `Rep(D11)` control, and `Rep(A4)`; existing exact
> Clebsch--Gordan constructors then materialize complete `N/F/R`, and the
> adapter accepts them only after whole-tensor `N` agreement.  The adapter
> reuses `theory-candidate@v1`, invokes neither a generic solver nor GAP's
> Singular interface, and grants no validity, novelty, admission, release,
> writer, or product authority.  At exact commit `97a6749a`, a shared
> lane-neutral identity primitive and an immutable safe-copy control take S3
> and D11 from complete exact `N/F/R` through the ordinary verifier, fresh
> logical replay, and scalar SP2 identity.  A4 completes the ordinary exact
> matrix verifier and then fails closed with
> `VERIFIED_IDENTITY_CAPABILITY_UNAVAILABLE`; no stable general-matrix identity
> is inferred.  Commit `fc8722d2` adds a thin claimed-exact scalar retained-
> outcome owner over the existing discovery campaign, first-positive verifier
> and replay, and SP2 owners.  It publishes `OUTCOME.json` last, publicly
> reopens the complete dependency topology and full identity kernel, treats
> normal unresolved execution as unresolved rather than nonexistence, and
> adds no second solver, verifier, database, assurance, lifecycle, or resume
> framework.  An immutable safe-copy end-to-end run at exact `fc8722d2`
> returned zero, published outcome
> `complete-scalar-braided-candidate-outcome-sha256-acea81768f80cfaeaabbd5fcdddd106d7cbf62255916d17957ba9bfa0ed28997`,
> established braided identity
> `SP2-sha256-e5a37712d34189526cb7a64d909cefa1d072ebe6695db38547398af9ee5379d4`,
> and passed public durable reopen with every authority false.  Its supplied Z3
> fixture is a known contract control, not discovery or generated-proposal
> evidence.
>
> Exact commits `e014cb38`, `52ebc874`, and `bcb877c6` close the first
> finite-symmetry parameter-to-retained-outcome control and its two measured
> duplicate-work boundaries.  The pointed-`V4` control materializes complete
> `16 N / 27 F / 9 R`, reaches terminal SP2 identity
> `SP2-sha256-5ded8201242ff3bc88f1ad877f00988ebac6418d2de4b47a939b1e3404bd3d67`,
> and publicly reopens byte-identically.  The bridge successor removed two
> duplicate deep reopens; the outcome-owner successor then kept private
> staging validation to canonical bytes/topology/bindings/join equality and
> left the complete scientific replay to the unchanged final public reopen.
> The immutable same-input event count fell from six to four to three
> 650-event cycles while the source/proposal/claimed-candidate/disposition/SP2
> projection stayed fixed.  A separate fresh process still uses exactly one
> cycle and reproduces the summary bytes.  This is known-family plumbing and
> equation/output-preserving efficiency evidence, not discovery, family
> coverage, novelty, lifecycle, writer, or product authority.
>
> The complete labelled pointed-`V4` quadratic-form stratum and its fixed
> terminal campaign are now implementation-qualified.  The constructor emits
> all 32 exact `16/27/9` `N/F/R` presentations; local cocycle/hexagon controls
> pass, the canonical Julia verifier proves all 32 and disproves one corrupted
> semion control, and the common bridge accepts the family.  The campaign
> delegates every member to that bridge, binds one identical clean commit/tree
> and all input bytes, reuses only complete same-plan members, discards hidden
> partial staging, and emits an SP2 partition only after all 32 members reopen.
> Fault injection covers continuation, terminal-root refusal, drift, orphaned
> staging, and unresolved accounting.  Per-member progress exposes exact
> `16/27/9` input dimensions and elapsed time, while the shared outcome owner
> exposes timed verifier, fresh-replay, and logical-replay/SP2 transitions.
> The exact-commit `785b4611` campaign then returned zero, published
> `RESULT`, `PARTITION`, and root-last `COMPLETE`, and deeply publicly reopened
> all 32 complete `16/27/9` presentations.  Its selected labelled stratum has
> zero unresolved members and ten exact SP2 classes of sizes
> `1/3/3/6/3/3/3/6/1/3`, hence 22 duplicate presentations.  This closes the
> first measured compiler/dedup calibration.  It is selected-stratum internal
> identity/equivalence only—not ten new categories, a global family quotient
> or census, external comparison or novelty, or admission, release, writer,
> product, or resume authority.  The terminal root is not a resume input.
> The frozen calibration review now measures ten exact identities among 32
> selected-cover presentations and 22 duplicate presentations.  The 31 fresh members report
> a 169.401-second mean; ordinary verification, fresh replay, and logical
> replay/SP2 together account for 58.00% of their reported elapsed sum, with
> logical replay/SP2 the largest named phase.  This selects the already frozen,
> still-unopened source-blind `Z14+14` cyclic near-group target as the next
> discovery-oriented stratum, behind a terminal `Z5+5` mechanical
> compile/verify/equivalence calibration and a separately frozen Z14 execution
> budget.  The absent clean-context LLM arm blocks method comparison, not
> deterministic development.  See the
> [calibration and selection review](reports/pointed-v4-terminal-calibration-and-next-stratum-selection-2026-08-27.md).
> At exact commit `e6b475d7`, the preselected Z5 survivor-1-versus-10
> pair produced a complete exact permutation-gauge witness before Singular,
> and the unchanged dual-basis checker replayed it.  A later stricter persisted
> replay found that the bundle mislabeled this structured hit as a direct
> route.  It therefore preserves the mathematical duplicate observation but
> is not current pair/partition evidence.  The qualified `f43d2c19` successor
> now closes that pair edge through fresh category-v2 handoff.  This still
> supplies no quotient of all ten keys and does not open
> Z14.  See the
> [focused Z5 pair review](reports/z5-permutation-gauge-equivalence-optimization-2026-08-27.md).
>
> A real generated context-free/literature-informed pair remains blocked only
> on configuration of the real agent harness.  Fake responses or the current
> answer-aware development context will not be reported as real LLM evidence.
> This does not block deterministic proposal, verifier/equivalence development,
> or the GAP and symmetry controls.  `R4_005` now has one complete exact
> positive realization: the even full fusion subcategory of A1 level 7
> transports `30/335/23` `N/F/R`, passes ordinary coherence, independent C6,
> SP2 identity, independent C7, and Julia-free public reopen.  This closes
> existential categorifiability, not all categorifications or the ten-ring
> campaign.  The two remaining generic-Gröbner workers are therefore only
> performance/enumeration evidence pending a reviewed stop decision; they
> have not been stopped.  The
> [focused resolution](reports/r4-005-a1-level7-even-positive-resolution-2026-08-28.md)
> records exact roots and nonclaims.  Long A1, remaining rank-four, and Z5
> work does not serialize main-branch development, and no nonterminal process
> supplies a percentage, ETA, or category result.

> **2026-08-27 matrix-verifier target successor:** exact commits `2932308b`,
> `16f32466`, `7fce8b7b`, and `1afbc62e` add process-local literal-polynomial
> residual replay, an explicit associator-invertibility phase, and an exact
> row-isometry sufficient certificate for large `spec@v3` blocks.  Legacy
> inputs and small blocks keep determinants; a failed isometry attempt falls
> through to the same determinant and has no negative meaning.  Focused
> A4/`Aff_1(F5)`, legacy-v2, mutation, Hadamard, non-isometry, and progress
> controls pass.  The survivor-five associator subphase has terminally closed
> all 296 blocks in about 169.18 seconds: 295 determinant evaluations and one
> exact certificate for the 30-by-30 rho block, with neither bounded cache
> saturated.  Its following 61,250-predicate matrix pentagon remains
> nonterminal, so no whole-verifier speed, memory, or category claim follows.
> Static same-input traversal found 37,909 formal-zero predicates and 15,643
> distinct nonempty signatures.  A separate bounded field probe rejected each
> of the first three existing degree-sixteen literals as a generator covering
> all 49 values; it does not reject every possible exact field backend, but it
> blocks an unevidenced single-existing-generator shortcut.  All of these
> caches and probes are call-local diagnostics, never resume or scientific
> state.

> **2026-08-28 matrix-pentagon A/B successor:** a clean same-input safe-copy
> control retained literal tokens and the large-block row-isometry certificate
> but selected the predecessor direct-QQBar pentagon predicate.  Its first
> timed checkpoint, `26236/61250` at about 911.55 seconds, was indistinguishable
> from the residual route's `26208/61250` at about 905.70 seconds.  In the next
> expensive region the direct route reached `27048/61250` at about 1852.39
> seconds, while the residual route had reached only `26355/61250` at about
> 1827.99 seconds and did not reach `27097/61250` until about 2792.33 seconds.
> The control changed only pentagon residual selection; intervening main
> commits did not change that residual algorithm.  Current `main` therefore
> keeps exact-token replay for the sufficient row-isometry proof but restores
> the canonical `iszero(lhs-rhs)` pentagon path and removes the dead hot-loop
> branches.  Exact progress, A4/`Aff_1(F5)`, mutation, and first-failure
> controls pass.  This is a strong local route-selection observation under
> concurrent load, not a universal speedup, whole-verifier result, category
> verdict, or reusable computation.  The diagnostic was deliberately stopped
> after the second checkpoint and grants no terminal scientific authority.

> **2026-08-27T15:18Z matrix-verifier supported-path successor:** after the
> existing matrix-F completeness pass has proved every required nonunit block
> and coordinate, the pentagon hot path now uses a local accessor whose callers
> have already established fusion support.  It retains the canonical unit-slot
> formulas but does not repeat four `N`-table lookups for each F value.  On the
> frozen `Z5+5` structure, the preceding RHS-prefix cache leaves 4,991,350 F
> value accesses, so this removes 19,965,400 redundant integer support lookups
> without removing or reordering a QQBar operation, equation, progress
> predicate, or first-failure check.  Complete A4, `Aff_1(F5)`, and both
> `Z3+3` conjugates remain exactly PROVED; the fixed A4 mutation keeps its
> first failure after 210 completed predicates, and deleting one coordinate
> from a nontrivial A4 F block returns `INPUT_INCOMPLETE` before the hot path.
> Two initial opposite-order, loaded-host `Aff_1(F5)` observations were about
> 0.192/0.215 seconds for the prefix-cache predecessor and 0.177/0.198 seconds
> for the successor, but a later immutable single pair reversed direction at
> 0.148/0.175 seconds.  After warming Aff1 itself, nine-run medians were about
> 0.234 seconds for the predecessor and 0.225 seconds for the successor, with
> broad, overlapping ranges.  Thus no runtime direction is established; the
> evidence here is the structural lookup count, not a Z5 wall-time,
> peak-memory, or universal speedup claim.  The unactivated A1 path candidate
> was fail-closed rebound to
> Verify SHA-256 `0c8ca8f3...856b4`, qualification `ac0cd0fd...413de`, and
> artifact SHA-256 `278cefb8...d275`; its fresh level-five real differential
> again passed all eleven exact phases.  Existing immutable A1 and Z5 workers
> retain their old bytes and are neither patched nor reinterpreted.
>
> **2026-08-27T14:54Z matrix-verifier successor:** the primary exact matrix
> pentagon path now reuses only the left-associated product of the first two
> RHS `F` factors within one fixed outer-label block.  Those factors are
> independent of `(l,n1,r1)`; the equation, `s1/s2/t1` summation, addition,
> label, and first-failure orders remain unchanged.  On the exact `Z5+5`
> fusion structure, 4,114,250 prefix requests reduce to 219,275 exact prefix
> products, and total QQBar multiplication requests reduce structurally from
> 8,447,775 to 4,552,800 across all 61,250 matrix-pentagon predicates.  The
> cache is enabled only when the exact right-path reuse count exceeds one,
> remains local to one verifier call, and is neither persisted nor resume
> state.  Complete A4, `Aff_1(F5)`, and both `Z3+3` conjugate controls remain
> exactly PROVED; an A4 single-coordinate mutation returns the same old/new
> first failure after 210 completed predicates.  A noisy same-input
> `Aff_1(F5)` local A/B
> showed no regression in either ordering, but no Z5 wall-time, peak-memory,
> or universal speedup claim follows.  The independent Atlas implementation
> is unchanged.  The unactivated A1 path candidate was fail-closed rebound to
> Verify SHA-256 `d6cc331b...a6be2`, qualification `15a83b23...acb0e`, and a
> freshly bound level-5 differential whose 11 exact phases all pass.  Existing
> immutable A1 and Z5 workers retain their old bytes and are not reinterpreted.
>
> **2026-08-27T14:26Z A1 exact-arithmetic successor:** the unactivated
> fusion-path candidate now computes each validated nonunit `R` inverse once
> per verification call and reuses it only inside the two exact hexagon
> traversals.  On the frozen level-13 structure this changes 348,416 inverse
> requests (two per 66,080 path row plus one per 216,256 nonzero inner term)
> into 533 exact divisions, one for every required `R` coordinate.  Every
> coordinate is still checked for presence and exact nonzeroness before its
> inverse is formed, and all 132,160 two-orientation hexagon predicates remain.
> A fresh level-5 real differential retained the exact successor stdout and
> all 11 progress-phase denominators.  This is a structural removal of
> duplicate exact arithmetic, not a wall-time or memory improvement claim;
> the cache is call-local, unpersisted, and carries no resume, verdict,
> identity, activation, or lifecycle authority.  The immutable running A1
> predecessor is unchanged.
>
> **2026-08-27T14:17Z scientific-development successor (supersedes the
> A1/R4 live counters below, not their retained evidence):** the immutable
> A1 levels-five-through-thirteen worker has completed all 52,930,944 dense
> level-13 pentagon predicates and entered the exact 708,736-predicate dense
> hexagon phase.  Its latest retained event is 273,279/708,736 after the first
> three fifteen-minute observation windows.  This is an internal phase fraction,
> not a whole-level or whole-family ETA; path replay still follows and no
> family root or verifier activation exists.  The five R4 workers remain
> nonterminal, while the independent Z5 complete-category chain continues to
> compile survivors 2--4, verify survivors 5--6, and compare the already
> verified survivor pair through C7.  Those tasks do not block main-branch
> development.
>
> Current `main` now fail-closed refreshes the unactivated A1 fusion-path
> candidate against the exact current `Verify.jl` bytes after the load-local
> algebraic-literal cache and progress changes.  The scalar pentagon and
> hexagon loops covered by the support qualification are unchanged.  A fresh
> level-5 real differential returned exactly equal dense/path fusion,
> braiding, classification, and empty first-failure observations.  Both loads
> exposed all 678 exact coordinates as 42 fully validated structural misses
> plus 636 private-copy cache hits.  This establishes current-source
> compatibility and observability only; the concurrently running predecessor
> snapshot is neither hot-patched nor reinterpreted, wall times under the
> loaded host are not a performance comparison, and every activation,
> release, identity, novelty, writer, and product authority remains false.
>
> **2026-08-29 live scientific/product successor (supersedes every
> earlier live-status paragraph below, while retaining their completed
> evidence):** the exact six-member factorized-siblings/A1 route has now
> crossed the full authority-free product-candidate boundary.  A fresh
> qualification and 611-object release package were independently reopened;
> clean detached commit `c661cd27` then passed both the direct current-view
> transaction and package-router real gates, including complete replay before
> write, recovery after a lost commit response, idempotent reapplication, and
> durable reopen.  A separate persistent traversal produced generation-one
> snapshot `causal-product-current-view-sha256-1090290b...f46182` under active
> head `causal-product-active-head-sha256-33cd5b11...bac031`: 9 mathematical
> records (4 F, 5 R), 11 memberships, 11 physical presentations, and all 12
> assurance occurrences from both category and symmetry coordinates.  The
> identical membership supported twice is coalesced once while both evidence
> occurrences remain.  The exact evidence and remaining boundary are recorded
> in the [six-member current-view readiness checkpoint](reports/lane-neutral-six-member-current-view-readiness-2026-08-26.md).
> ADR 0050 now accepts the science-first comparison, selected-scope, origin,
> and trust semantics: P0 is the typed F/R mathematical inventory, P1 is the
> versioned presentation/membership/parent/edge graph, P2 is semantic evidence
> adequacy, and P3 retains exact run history.  The six semantic R members and
> mechanical F-parent/current closure replace any output-defined denominator;
> the activation manifest is non-self-referential and a separately trusted
> signed tag binds its commit.  The first authority-free implementation now
> passes its focused, compatibility, schema, and isolated real-product gates.
> It resolves the semantic scope before P0--P3 projection, keeps the scope
> definition separate from its exact current-view resolution, reuses the
> authenticated public reopen closure, and reconstructs P0/P1/P2 from the P3
> byte closure before returning. At exact commit `785b4611`, a fresh
> six-member qualification (596 artifacts) and release package (611 artifacts)
> publicly reopened. Two fresh product directories then resolved the same
> semantic scope and reproduced identical P0/P1/P2 roots. Each run-local P3
> independently retained and validated exactly one generation-one transaction
> receipt; P3 equality was observed but is not required by ADR 0050.
> Presentation/membership/current-scope mechanics and two-clean comparison are
> therefore closed at this development tip. Construction/relation-edge
> accounting and evidence adequacy, fresh selected-final-tip qualification,
> immutable implementation activation, concrete signer selection, released
> current-view/writer, product, census, novelty, external-union, and genesis
> authority remain open. This is not a released database. The historical
> [comparison-policy review](reports/lane-neutral-product-l0-l1-l2-policy-review-2026-08-26.md)
> and
> [immutable-activation preflight](reports/lane-neutral-product-immutable-activation-preflight-2026-08-26.md)
> reviews record the pre-decision alternatives without self-activating them.
> An additive proposal-only A1 construction-edge adapter now consumes one live
> validated binding, reopens its complete referenced evidence byte closure, and
> emits the shared Atlas edge key/result/witness plus MC-4 claim and projection.
> Its retained replay is deliberately structural: it serializes no live
> credential, reruns no category algebra, and establishes neither independent
> construction replay nor scientific edge admission.  It therefore cannot be
> placed directly in ADR-0050 P1.  Exact commit `1c906c33` now closes the next
> evidence-connection node without altering that proposal: one process-local
> four-edge capability joins levels 1--4 to the existing typed A1 transitive
> closure at identical finite-manifest member, construction replay, complete
> presentation bytes, and F/R SP2 output, and binds the independent
> formula/general-verifier, C6, and C7 evidence.  It grants no standalone,
> admission, catalog, P2, or product authority.  The next product-side
> dependency order is to consume this capability at scientific admission,
> assemble the complete selected four-edge scope through the existing global
> `atlas_edge_catalog`, resolve conflicts, establish P2 evidence adequacy, and
> only then add an ADR-0050 P1/P2 successor.  Origin, family labels, proposal
> provenance, and the unchanged structural proposal claim remain insufficient
> shortcuts.
>
> The A1 levels-five-through-thirteen differential has advanced through the
> complete level-12 dense pentagon denominator of 28,477,943, dense hexagon
> denominator of 466,102, path pentagon denominator of 5,770,583, and path
> hexagon denominator of 87,906.  Its immutable worker has entered the
> level-13 dense pentagon denominator of 52,930,944 and was observed through
> at least 41,976,126 predicates on 2026-08-29, so no family root or path
> activation exists.  The two retained R4_005 exact-GB arms remain CPU-active
> and nonterminal.  The 8-generator `mstd` arm continues to emit new native
> basis/reduction events, with its observed critical-pair queue reaching
> 5,686,376; the toric arm remains CPU-active after its last exposed product-
> and chain-criterion counts but has emitted no newer internal stage.  The
> other three experimental arms are retired historical observations, not live
> workers or resume inputs.  Neither retained arm has produced a proposal,
> verifier receipt, result, failure root, or COMPLETE, and no whole-task
> percentage or ETA is inferred.
>
> Main development remains in the primary `main` worktree; long scientific
> computations use detached safe copies. Search remains the primary line. The
> remaining ADR-0050 edge/evidence closure, final-tip qualification, trust, and
> activation work are independent product follow-ups, not blockers for search
> or the external-database benchmark.

> **2026-08-26T06:48Z live operational successor (supersedes every earlier
> live-status paragraph below, but not their retained scientific results):**
> development continues on a clean local `main` while six scientific workers
> run from isolated tmux-owned checkouts: one A1 family differential and five
> no-authority `R4_005` performance arms.  All six Julia workers remain
> present and CPU-active.  Process presence, resource use, protocol counters,
> and phase events remain operational observations rather than verdicts.
>
> The A1 levels-five-through-thirteen same-campaign differential has atomically
> completed levels 5--10.  Level 11 has now returned all 14,636,128 dense
> pentagon predicates and all 297,024 dense hexagon predicates.  Both dense
> phases emitted exact terminal RETURNED events; the ordered nonisolated dense
> side took 47,410,545,538,500 nanoseconds, about 13.17 hours.  The same
> immutable worker has now entered `PATH_PENTAGON` with an exact denominator
> of 2,987,920 predicates; the latest stable observation is 2,166,255
> completed predicates.  This is a real phase transition and a local
> equation denominator, not a whole-level or whole-family ETA.  Levels 12--13
> still follow, and no whole-family differential root, path activation,
> release, or lifecycle authority exists yet.  Future executions also expose
> the formerly silent dense-to-path preparation interval at `c1761100`:
> path input,
> fusion preparation, F-table closure, rigidity, associator invertibility,
> braided preparation/commutativity, and R-table/invertibility now surround
> the existing pentagon/hexagon phases with exact traversal denominators.  A
> complete level-five real regression preserves the prior differential stdout
> SHA while observing all ten phases.  The active level-11 worker retains its
> older immutable bytes and is not hot-patched.
>
> The 16-generator `std` arm reports stable Singular activity with a latest
> critical-pair queue near 3.63 million.  The 8-generator `mstd` arm remains in
> iteration two with basis size 10,727 and an expanding queue near 4.17
> million.  The older 4-generator `mstd` arm remains inside a call whose bytes
> expose only worker-presence observations.  The localized-v7 arm completed
> its 5,458-input candidate scan and then entered another CPU-active interval
> without a completed protocol event.  The corrected toric-v8 arm safely
> represented its declared `2^92` structural branch count without
> materializing the partition, completed one exact basis protocol, and then
> entered a localized membership normal-form calculation.  None of the five
> arms has returned a proposal, verifier receipt, result, failure root, or
> COMPLETE; their whole-task completion fractions and ETAs remain unknown.
>
> Current `main` now exposes the membership-power denominator, per-power
> start/return, and native Singular reduction protocol for future executions
> (`23c3e3d3`, `bc670bac`).  It also exposes complete-basis, radical,
> witness-lift/serialization, child-atlas leaf/trace-form, witness syzygy/lift,
> strata fallback, and triangular-decomposition/component stages
> (`38f7cc91`, `dcbdec12`, `a264183e`).  Matrix presentation equivalence now
> additionally reports closed-object equation progress, based-ring search,
> each exact relabelling, gauge-system assembly, standard-basis, unit-ideal
> lift, witness-slice and root-extraction phases (`84dbc961`).  Its Python
> executor still discards child stdout because the exact result uses a
> separate output file, but now inherits verdict-inert stderr so both the
> common structured events and libSingular's native protocol reach the
> caller's transcript.  Default, observed and broken-observer Z2 decisions
> reproduce the prior canonical result hashes, and the real proved-parent
> subprocess regression passes.  Closed-object primary verification and the
> parent-bound braided-child route now likewise forward the existing exact
> scalar/matrix equation events through verdict-inert stderr (`00d7caa4`).
> The primary route reports the C4 and C5 denominators it actually evaluates;
> the child route reports only its C5 work and does not claim a repeated C4
> replay.  Both executors retain stdout isolation, and detached real regressions
> reproduce the prior closed-object and child kernel bytes exactly.
> Independent CR-1 C6 replay now exposes exact F invertibility/pentagon and R
> block-invertibility/two-orientation hexagon denominators while retaining
> stdout isolation (`3995c1b6`).  Trivial and Z2 default/observed/broken-
> observer runs reproduce the prior canonical science hashes, and the existing
> two-F/four-R family control passes.  The current unnumbered Runtime stack now
> closes the former callback/source-binding debt: `0ce8b06f` remints the
> current callback, component, base-Runtime, and CR-1 Runtime references, and
> `6de36bec` binds the directly included shared Julia progress helper and moves
> the full C6 gate onto the flat-current 40-plus-10 profile stack.  The eight
> current-artifact gates and the complete four-phase C6 focused test pass.  The
> numbered v12--v17 artifacts remain immutable historical predecessors; no
> release, admission, writer, product, or standalone authority follows.
> Atlas F/R primary artifacts now expose both their ordinary Verify replay and
> independent Atlas replay through inherited verdict-inert stderr
> (`a89b9791`).  Child stdout remains the sole exact scientific document;
> focused real Z2 runs reproduce the frozen pre-change F and R stdout hashes,
> the complete F/R artifact suites and joint C7 suite pass, and the C7 source
> closure includes exactly 45 source/data/environment files.  The current
> component, base-Runtime, CR-1 Runtime, and callback snapshot are reminted to
> those exact bytes.  Progress grants no scientific, execution, resume,
> standalone, release, writer, or product authority.
>
> Candidate-pair equivalence now exposes exact C4/C5 equation phases, an
> unknown-denominator power-of-two based-ring search trace, and an exact
> gauge-relabeling denominator (`4926add7`).  The scalar braided and fusion
> global quotient replayers now expose input reconstruction, character-matrix
> assembly, support-kernel and invariant stages, power-of-two Aut(N) search,
> and approximately one-percent exact orbit-edge progress (`dce2fcf1`,
> `1592228a`).  Their child stdout remains isolated while operational stderr is
> inherited.  Fixed pre-change replay hashes, normal observers, and throwing
> observers agree, and the complete clean-checkout Julia gate passes.  These
> events carry no scientific, execution, resume, or standalone authority and
> provide no fabricated whole-task fraction.
>
> Compatible-unitary primary replay now exposes both complete scalar-F and
> braided-F/R parent equation phases (`b8eeea97`); F/R scalar subjects expose
> their exact parent replays (`5401fd12`), and pivotal/balanced scalar subjects
> expose their fusion or braided parent replays (`16050de6`).  Their focused
> exact-output gates pass under the flat-current component stack, and the full
> compatible-unitary suite passed in a detached safe copy in 1,287.43 seconds
> after the test was moved to current components (`37c959e7`).  The pivotal and
> balanced full suites are now running sequentially in another detached safe
> copy after the same current-component migration (`a172871b`).  Rep(A4)
> near-group certificate construction and independent replay now expose all
> six matrix-pentagon calls with exact 1,846-equation denominators
> (`ddc15d79`); the frozen certificate and replayer stdout hashes, the valid
> result, and all eleven tamper dispositions remain unchanged.  These events
> are stderr-only and carry no scientific, execution, resume, or standalone
> authority.
>
> Current `main` through `3e5a2597` also closes the next authority-free
> category/A1 integration layer without adding another execution framework.
> The issued admission capability retains one category-coordinate rank-two
> member and four A1 members through the existing 143-profile complete
> evidence graph.  The 145-profile successor adds exactly ten per-member F/R
> release-basis assurances and one five-member root retaining four exact
> braided identity classes and seven necessary pair dispositions.  Focused
> tests validate and freshly reopen the exact 5/10/4/7 contract and preserve
> every scientific, qualification, release, current-view, writer and product
> authority as false.  The five-member positive control remains deliberately
> synthetic and therefore does not establish production profile resolution.
>
> Separately, a fresh current-code revalidation at immutable commit
> `65eea756` consumed only the retained untrusted rank-three candidate bytes,
> reran the production F/R, C6 and C7 route, returned
> `VERIFIED_POSITIVE_ARCHIVED`, and publicly reopened the resulting 109-artifact
> factorized lane-neutral closure.  Its source manifest is
> `closed-artifact-closure-manifest-sha256-d03f73c799c3d710da24201ea0abf310c2742799c7864df38e236ac002f9faf2`.
> The new category-only adapter then deep-reopened that exact source and
> freshly resolved a 110-artifact admission closure with one rank-three
> member, two F/R memberships, two level-specific classes and zero cross-lane
> joins.  The admission ID is
> `lane-neutral-category-admission-sha256-6cfd59efbd438280e7898a8054b2a91fee2e0bf86eb93e6230faa74c36c9013a`.
> This is the first real current category-only admission input, but it is not
> the rank-two member used by the factorized-siblings/A1 route below.  It
> grants no novelty, external-comparison,
> qualification, release, current-view, writer, product or lifecycle
> authority.
>
> Current `main` through `d5f5337d` now closes the exact current rank-two
> production prerequisite and corrects the earlier five-member scope without
> replacing its historical bytes.  The selected factorized braided member and
> its unselected sibling share one F identity; the selected R identity remains
> distinct from A1 level one, while the unselected sibling is exactly the A1
> level-one braided class.  The six-member successor therefore retains both
> factorized siblings and A1 levels one through four, twelve F/R assurances,
> five braided classes, eleven necessary pair proofs, and the sole cross-lane
> sibling/A1 join.  A clean detached real execution consumed the current
> rank-two archive, rebuilt the four-member A1 transitive closure, freshly
> replayed the sibling archive through C4/C5 and one SP2 batch, reran the
> sibling C6/C7 checks, then freshly resolved the six-member admission and
> release basis.  It returned in 649.399 seconds with 548 artifacts under
> admission
> `lane-neutral-category-admission-sha256-518267cc5ecc92e781e495fff5dae6599051a3f5ac75764395d5b072ab0856e3`,
> basis root
> `lane-neutral-factorized-siblings-a1-release-basis-root-sha256-52e10f444c70655f97fda885c0754cb8fd6ec7b759cca3ac06345bdbf621c7db`,
> and manifest
> `closed-artifact-closure-manifest-sha256-37d84d2e764cc686b243d0ec7cbe74ea247af42b77fdb887c6dbb87909e64115`.
> This establishes the exact authority-free basis prerequisite only.  Fresh
> claim-specific release qualification/runtime, symmetry-package routing,
> common-writer traversal, immutable activation, and every release/product
> authority remain open.
>
> Running checkouts are immutable and
> are not hot-patched: in particular, the active toric-v8 membership call
> remains silent under its older bytes.  The next performance decision still
> consumes terminal evidence or a separately reviewed stop decision; progress
> alone does not select a proposer profile.  The scientific order remains:
> finish and audit the A1 family differential, bind its terminal level-7
> member into the rank-eight category chain, decide the R4 proposer profile
> from the active experiments, then start a fresh rank-four campaign through
> the committed per-ring conservative resume route.  In parallel, code work
> audits the remaining genuinely long scientific child callpoints and does not
> start another heavy solver while the current six workers remain active.
> Local pivotal/balanced refinement internals that do not yet expose a
> truthful exact denominator remain a narrower observability debt; they are
> not grounds to modify the central verifier or fabricate a percentage.

> **2026-08-25 later live operational and scientific successor (supersedes
> the earlier 2026-08-25 block below):** development continues on `main` while
> four scientific workers remain isolated in tmux-owned clean checkouts.  The
> A1 levels-five-through-thirteen construction is complete and publicly
> reopened.  Its same-campaign dense-versus-path differential has atomically
> completed levels 5--10 and is in the level-11 dense pentagon replay.  The
> latest retained observation is 8,807,424 of 14,636,128 equation predicates
> (60.18%).  Levels 12 and 13 still follow; no whole-family differential root,
> path activation, release, or lifecycle authority exists yet.
>
> Three no-authority `R4_005` exact-Gröbner performance arms are active.  The
> 16-generator `std` and 8-generator `mstd` arms continue to expose advancing
> Singular native transcripts and critical-pair queues, but neither has
> returned a proposal or terminal attempt.  The new 4-generator `mstd` arm has
> so far emitted only five-minute worker-presence observations after entering
> a later `mstd` call after two earlier batches returned; because this process
> is bound to pre-fix bytes, only worker-presence observations are externally
> visible during that call.  The successor driver now restores structured
> native-protocol routing for future profiled runs, without hot-patching or
> restarting this one.  The current silence is negative performance evidence,
> not proof of a hang or a mathematical result.
> No arm has a verifier receipt, result, failure root, or COMPLETE, and no
> fraction or whole-task ETA is inferred from its internal counters.
>
> The bounded rank-eight representation-category cohort closed its prior
> independent C7 stage.  At exact detached commit
> `195272bd1cdfb37c9dc8b5402cb6ae8226c75144`, `Rep(D20)`, `Rep(D26)`, and
> `Rep(Dic5)` retain full local C4/C5, independent C6, one SP2 identity each,
> and independent joint F/R C7.  The C7 archive publicly reopens under manifest
> `closed-artifact-closure-manifest-sha256-7a8513497e627a67c7da070e36d4c86dd9826af3f52d5be3c44ba4d20a09094a`
> and assurance ID
> `category-l0-rank8-group-rep-independent-c7-sha256-76d7811531245600d48b65fb88065a5d7bf108da4a655d1c1be76f7e0bf2d76a`.
> This closes that three-object assurance cohort; it does not by itself mutate
> the 45-row workload, claim novelty or external comparison, or grant
> admission, release, writer, product, or rank-eight census authority.  A
> current-source successor C7 replay has now also returned normally, archived,
> and publicly reopened under assurance ID
> `category-l0-rank8-group-rep-independent-c7-sha256-f496c8505c14483432e7043d7b12a13fc2e79e055c862869cc63483da8344d5a`.
> Its three joint replays agree with their independent SP2 envelopes across 28
> invariant candidates.  This is a current-source bounded assurance successor,
> not novelty, admission, release, writer, product, or census authority.
> A later source-bound implementation successor now selects the incremental
> exact gauge-kernel backend for future independent-C7 replays.  It exposes
> diagonalization, pivot-slot, canonical-HNF, and complete-validation stages
> while retaining the existing canonical validator.  Exhaustive small,
> sparse-tall, and real focused C7 differentials reproduce the prior scientific
> bytes.  One same-process diagnostic observed 0.146 versus 0.053 seconds on a
> 96x11 matrix and 50.10 versus 8.21 seconds on a 400x20 matrix; these are
> shape-specific observations, not a universal performance ratio.  Existing
> assurances remain immutable under their earlier source closures, and no
> large C7 campaign has yet run with this successor.
>
> The structured-ansatz development path now has an exact 6+39 rank-eight
> accounting and input package plus a complete candidate-local outcome and
> finite-batch resume boundary.  One candidate runs through the existing
> discovery, C6, C7, and lane-neutral archive owners.  A verified positive and
> a normal-return UNRESOLVED observation are both complete candidate units, but
> UNRESOLVED is explicitly not nonexistence.  Only a root-last, deeply reopened
> OUTCOME is reusable; interrupted fragments are retained as opaque orphans and
> the candidate restarts from its beginning.  Cross-version reuse, terminal
> RESULT/COMPLETE roots, and released databases are rejected as resume inputs.
> The fixed rank-eight adapter joins exactly the 39 packaged candidates to this
> engine and reports only an observed verified-positive yield and a lower bound
> after the six already verified rows.  Cheap synthetic and adversarial gates
> pass, but no real 39-candidate campaign has run and no completeness, solver-
> skip, scientific, or lifecycle authority follows.
>
> The bounded proposal-method experiment now also has a structured-ansatz
> route beside its direct-exact route.  Matched context-free and literature-
> informed plans use the same existing exactifier and complete candidate-
> outcome campaign, with literature attribution kept outside every scientific
> call.  The adapter reports verified-positive yield and distinct exact member
> references only; it does not compare category-equivalence classes, compute
> novelty, or grant proposer, admission, release, or product authority.  Cheap
> route, resume-invariance, attribution, budget, schema, and authority tests
> pass.  A fixed source-blind calibration input now gives each arm two
> rank-3/4 candidates: cyclic-group N tensors on the control side and
> formula-reconstructed A1 level-2/3 N tensors on the informed side.  All four
> pass the existing based-ring exactifier and supply no F/R coordinates.  Its
> fixed 12-file package now deep-reopens every plan, payload, envelope,
> attribution, and batch ID with exact topology and canonical-byte checks.  A
> thin prepare/run-arm/reopen-arm/compare CLI delegates execution and
> whole-candidate resume to the existing owners rather than adding another
> persistence layer.  Its first real context-free candidate completed F/R,
> two-path C6, independent C7, and durable assurance reopens, but published no
> OUTCOME: the lane-neutral compiler fail-closed on two archive-local profile-
> registry artifacts that were present in the physical C6/C7 closures but not
> referenced by the compiled scientific dependency graph.  A retained
> transcript plus an authority-free replay observed exactly `108` stored versus
> `106` referenced artifacts, with those two registries as the only extras.
> The successor validates each assurance registry and removes only that
> archive-local validation input before compiling the member; physical-closure
> regressions cover both C6 and C7.  At exact clean successor commit
> `978c6ac20d810c0cbbde74c30416888401aadc90`, both two-candidate arms then
> completed through their review/resume boundaries and public reopens.  The
> cyclic `Z3`/`Z4` control and A1 level-2/3 informed arms each retained two of
> two verified-positive outcomes and two distinct member references.  Their
> exact evaluations are `a982c638...` and `a329b844...`; comparison
> `7137f569...` records zero cross-arm member-reference overlap.  Equal
> inference/tool budget is not attested, however, and equivalence, novelty,
> admission, and permanent proposer-role decisions remain false.  The fixed
> calibration therefore closes its route test but does not establish a
> proposal-method advantage.  A successor also exposes the previously silent
> arm-level terminal reopen, result reopen, and evaluation-assembly stages as
> fail-open operational events.  Failed predecessor roots grant no authority.
>
> A successor now implements the first genuinely generated, rather than fixed,
> paired input boundary.  One tool-free agent profile emits exactly two
> untrusted scalar structured ansatzes in rank-four/rank-five order.  The
> context-free arm does not read the literature-context file; the informed arm
> receives the frozen inspected context.  Both arms have zero tools, zero
> feedback rounds, a 1,800-second configured wall budget, and a 4,096-token
> output ceiling.  Accepted runs record model, prompt/output hashes,
> configuration, and normalized provider token usage when supplied, but do not
> attest equal hidden inference compute.  The strict response contract permits
> no F/R data and fixes every scientific and lifecycle authority false.  Cheap
> transport, schema, source-isolation, malformed-usage, backend, and full
> agent-system tests pass.  A thin materializer now consumes the exact accepted
> response and run-manifest bytes for both arms, requires the same backend,
> model, and configured generation envelope but not equal reported token usage
> or hidden compute, and freezes all four rows as ordinary theory-candidate
> inputs with the existing plans and informed attributions.  Its strict reopen
> rejects provenance/configuration drift, noncanonical bytes, topology changes,
> and candidate mutations.  Focused controls pass all four valid rows through
> the existing exactifier and reject a schema-valid unit-law fault.  No real
> pair or complete outcome campaign has run.  An ephemeral pre-F/R review
> command uses the same public exactifier in a temporary tree, reports the
> four-row exactified/rejected vector, and reuses the existing source-blind
> structural profiler to report F-coordinate, gauge, raw-pentagon, and
> nonzero-term counts before solver entry.  It performs zero writes to the
> frozen package; the profile is not an ETA or categorifiability claim, and the
> review is neither a checkpoint nor reusable scientific evidence.  No new
> execution framework was added.  A thin execution wrapper now preserves the
> original two-proposal denominator per arm while selecting only exactified
> rows and matching informed attributions for the existing whole-candidate
> outcome/resume owner.  A zero-exactified arm creates no output and grants no
> nonexistence inference; terminal comparison reports rejection counts beside
> the unchanged existing outcome comparison and keeps hidden-compute,
> equivalence, novelty, and lifecycle authority false.
>
> The fixed 38-candidate rank-eight route now exposes a conservative
> whole-candidate review boundary rather than an execution cap.  After any
> caller-selected number of newly completed OUTCOME roots it may return an
> in-memory, authority-free nonterminal observation with no RESULT or COMPLETE;
> a later invocation deep-reopens those whole candidates and continues the
> unchanged denominator.  Incomplete candidate fragments are never reused.  A
> source-blind exact structural profile records ranges of 499--16,751 scalar F
> coordinates, 58,016--5,094,220 raw pentagon rows, and 8,640--6,213,870
> structurally nonzero right-hand-side terms.  That profile does not activate
> scheduling: the current order is already broadly monotone, and the few
> richer tie-breaks require real runtime evidence before a separate schedule
> qualification.
> The proposal-method arm API reuses this boundary directly: a paused arm
> returns only an in-memory authority-free observation and publishes neither
> EVALUATION nor paired COMPARISON; a terminal arm retains the previous exact
> evaluation and reopen behavior.  The fixed four-candidate calibration used
> that boundary to review and then resume one complete candidate at a time
> without another resume or checkpoint framework.
> The fixed 7+38 adapter likewise propagates the option while retaining the
> exact `45 = 7 known-positive + 38 experimental` accounting; its paused
> observation makes no yield or terminal claim.  The older 6+39 adapter remains
> unchanged and is not the planned real route.
>
> The immediate order is: (1) finish and audit the A1 family differential;
> (2) bind its terminal level-7 member to the existing rank-eight transport,
> complete the category verification/identity join, and derive a fresh 7+38
> workload rather than blindly running the current row 31 again; then run only
> the first current-order candidate and stop at the review boundary before any
> broader 38-candidate execution; (3) use only
> terminal `R4_005` evidence to select or reject a proposer profile, then start
> a fresh rank-four campaign through the committed per-ring resume route; (4)
> qualify the exact clean-checkout launch for the bounded rank-eight outcome
> campaign but defer its expensive real run until the A1 row-31 decision and a
> resource review; and (5) run an explicitly bounded structured-ansatz
> context-free/literature-informed proposal experiment through the shared
> outcome boundary.  The fixed calibration is now complete and non-
> discriminating; next design a bounded source-blind experiment with an
> attested matched inference/tool budget and compare exact-verified yield
> without assigning completeness or proposal-provenance authority.  Steps
> (2), (4), and (5) do not wait for the active Gröbner calculations.

> **2026-08-25 live operational and scientific successor (supersedes the
> 2026-08-24 block below):** development is continuing on `main` while all
> long calculations remain in isolated tmux-owned clean checkouts.  The A1
> levels-five-through-thirteen construction has atomically completed levels
> 5--12 and is in the independent dense replay for level 13.  Its latest exact
> pentagon observation is 42,272,590 of 52,930,944 equation predicates
> (79.87%).  Recent cadence suggests roughly 2.5 hours for the remaining
> pentagon predicates, but hexagon work and final publication still follow, so
> this is not a whole-task ETA.  No family result or root COMPLETE exists yet.
> The already-committed same-campaign differential is ready: after the family
> root publicly reopens, it will run one full dense verifier and one full
> unactivated path verifier per level, persist only root-last COMPLETE levels,
> and resume only those whole-level units.
>
> Both `R4_005` exact-Gröbner arms remain CPU-active inside Singular.  The
> 16-generator `std` arm's latest native transcript has 4,455,474 characters
> and a critical-pair queue observation of 2,934,611.  The 8-generator `mstd`
> arm's latest transcript has 5,030,501 characters and a queue observation of
> 3,212,936.  Their protocol streams continue to advance, but neither has
> published a proposal, terminal attempt, verifier receipt, result, failure,
> or COMPLETE.  Queue growth is internal-work evidence, not a completed
> fraction or convergence estimate.  No proposer profile will be selected and
> no fresh rank-four campaign will start until these arms reach a terminal
> boundary or a separately reviewed stop decision.
>
> The rank-eight realization queue has advanced independently.  Exact pointed
> constructions for workload rows 1--3 (rings 7, 71, and 89) now have local
> verification, independent C6, category identities, independent C7, and one
> publicly reopened selected-scope closure.  The three singleton classes are
> `C2xC2xC2`, `C4xC2`, and `C8`; the durable selected-scope root is
> `category-l0-rank8-pointed-selected-scope-sha256-b31f9720a5e5f119a170085419a16d79a86490e01dc6c88be77d6c9c8200e805`
> under manifest
> `closed-artifact-closure-manifest-sha256-86ac04f3c6c865be4b2342a5d25288fca95322d113d203d311c0267a1b967eff`.
> This closes exactly the selected pointed scope and leaves 42 of the original
> 45 realization work items outside it; it does not claim a complete rank-eight
> category universe, external comparison, or novelty.
>
> A separate exact route identifies A1 level 7 with the unique rank-eight
> workload row 31/ring 14.  The full A1 scalar presentation has a unique label
> isomorphism into that workload coordinate system, and the committed
> transport now relabels all 120 positive N rows, 2,975 F coordinates, and 105
> R coordinates reversibly without changing any exact value.  That transport
> deliberately does not yet bind the unfinished family root/member receipt,
> rerun the category verifier, mint a category identity, or remove ring 14
> from the search denominator.  Once the family and dense-versus-path roots
> close, the next successor must bind those exact terminal bytes and complete
> the current category verification/identity chain.  Only then does the
> general rank-eight search denominator fall from 42 to 41.
>
> Three further source-blind structural routes now match standard finite-group
> representation categories against all 45 workload rows.  `Rep(D26)` matches
> row 17/ring 34, `Rep(D20)` matches row 11/ring 1, and `Rep(Dic5)` matches row
> 12/ring 56.  The tensor rules were checked on every ordered triple and were
> independently reconstructed from complete character tables; the dicyclic
> route explicitly retains its nontrivial `x1`/`x3` dual pair.  A shared exact
> representation-matrix constructor now derives multiplicities from complete
> intertwiner spaces, fixes deterministic Clebsch--Gordan bases, computes F as
> the exact triple-tensor change of basis, and computes symmetric R from the
> tensor flip.  It materialized three canonical `spec@v3` fixtures with exact
> N/F/R denominators `88/991/73`, `106/1399/91`, and `88/991/73`.
> Fresh general-verifier processes checked every one of their 588,222 combined
> pentagon predicates and 56,928 combined hexagon predicates; all three
> returned fusion `PROVED`, braided `PROVED`, and classification `symmetric`.
> The fixtures and construction manifest intentionally persist no ordinary
> verifier receipt or category identity yet, so none of the three rows has
> been removed from the 42-item general-search denominator.  The next shared
> proposer/receipt/identity join should consume these fixed bytes through the
> existing category pipeline instead of sending the known group-theoretical
> cases through a blind Gröbner search.
>
> The 45-item realization workload is also explicitly a multiplicity-free
> scope, not the universe of rank-eight fusion categories.  For example,
> `Rep(A4xC2)` has rank eight but its three-dimensional tensor square contains
> multiplicity two, so its based ring is outside this workload.  Closing all
> 45 rows would therefore close only the declared multiplicity-free workload;
> any broader rank-eight completeness claim requires a separately declared
> multiplicity-bearing search universe.
>
> The execution order is therefore explicit: (1) finish and publicly reopen
> the A1 family; (2) run/audit its same-commit whole-level dense-versus-path
> differential; (3) bind the terminal level-7 member to the rank-eight
> transport and complete category verification/identity; (4) implement the
> source-blind fixture proposer for the three finite-group routes and pass its
> fixed subjects through the current receipt/identity chain; (5) use terminal
> `R4_005` evidence to select or reject an exact
> proposer profile; (6) start a fresh rank-four campaign through the committed
> per-ring minimal-resume route,
> never importing the old 44+intent-only operational prefix across a changed
> profile; and (7) reuse those reviewed execution primitives for the remaining
> multiplicity-free rank-eight realization items.  Steps (4) and (5) are
> independent development lanes and do not wait on one another.  Kac's
> nineteen nonempty N-level
> fibres, rank five, A1 level 14, and broader external-database work remain
> later claim-scoped lanes, not blockers for this sequence.

> **2026-08-24 live operational successor (supersedes the 2026-08-23
> blocks below):** development remains unblocked by the isolated calculations.
> The two `R4_005` exact-Gröbner arms are still inside Singular native
> standard-basis work and continue to emit internal protocol observations.
> The 16-generator `std` arm remains in iteration one, with its latest native
> transcript at 4,251,799 characters and critical-pair queue observation at
> 2,823,190.  The 8-generator `mstd` arm remains in iteration two with a
> retained basis of 10,727; its latest transcript is 4,718,140 characters,
> with leading-term degree 33 and queue observation 3,092,569.  Both
> queues and native transcripts continue to change, but neither arm has
> published a proposal, terminal attempt, verifier receipt, result, failure,
> or COMPLETE.  They therefore provide performance observations only, not a
> completed fraction, ETA, or scientific verdict.
>
> The A1 levels-five-through-thirteen construction has atomically completed
> levels 5--12 and is in the independent dense replay for level 13.  Its
> latest exact pentagon observation was 31,689,884 of 52,930,944 equation
> predicates.  The family root is still incomplete, so no whole-family claim
> or path activation follows.  On the independent L0 category coordinate, the
> rank-eight partial-canonical campaign produced and freshly replayed all
> 1,024 subtree artifacts.  Independent durable audit reproduced the exact
> 308,197,208 visited nodes and 96 accepted based-ring occurrences, including
> their complete ordered digest.  A separately implemented Julia/Nemo
> assurance then agreed ring-by-ring with the Python obstruction partition:
> 51 are exact-negative candidates, 45 remain undecided by the implemented
> cheap obstructions, and zero are unresolved.  These are based-ring and
> necessary-condition results, not rank-eight categories or a solver-skip
> qualification; all serialized authorities remain false.
> A source-blind realization workload now retains all 45 obstruction survivors
> exactly once.  It deterministically compiles each based-ring presentation to
> a separate exact N-only `spec@v3` and orders the complete queue by ascending
> F-coordinate count, pentagon structural-row count, N-row count, and original
> replay ordinal.  The observed ranges are 343--16,751 F coordinates and
> 32,768--5,094,220 raw pentagon rows.  Workload ID
> `category-l0-rank8-realization-workload-sha256-a0b0e3495d43999164bb9c7fffadf209ba9df0123d309dae5b7270fc056fc5bb`
> applies no subset, cap, timeout, external-database lookup, or prior solver
> outcome.  Its order is a scheduling heuristic, not categorifiability evidence
> or permission to skip any survivor.
>
> A separate optimization milestone has closed without changing those active
> runs.  The incremental-associativity candidate exactly matched the already
> qualified partial-canonical search over every one of the 2,075 subtrees at
> ranks 2--7: 3,108,072 nodes, every counter, and all 114 accepted rings.
> The run independently reconstructed 130,900 orbit-to-equation support
> edges, retained a full associativity check at every leaf, and typechecked
> the rank-independent Lean 4.32 dependency theorem.  Qualification ID
> `l0-incremental-associativity-qualification-sha256-cfc91051f7f6b9d131a0012ddc625daa7de751398bb0642143f6a4011b17f447`
> remains authority-free and explicitly records `candidate_activated=false`.
> That successor retains exact node milestones and adds a low-cost wall-clock
> fallback: it samples the clock only once per million visited nodes and can
> report at roughly 10, 40, and 100 minutes, then hourly, without changing a
> search branch or result if reporting fails.  The complete ranks-two-through-
> seven differential and Lean proof were rerun after this source change; the
> counters and accepted rings remained exact.
> The fresh current-byte worst-subtree rank-eight timing differential has now
> published and publicly reopened.  Both arms traversed exactly 61,523,269
> nodes with exact prune, leaf, accepted-ring, retained-byte, and persisted-
> subtree equality.  The qualified partial-canonical baseline took
> 1,343.750190209 seconds; the once-per-layout incremental plan took
> 0.631196292 seconds and incremental search took 978.787007208 seconds, for
> 979.418203500 seconds total.  The observed saving was 364.331986709 seconds,
> or 27.1% wall time (1.372x).  Qualification ID
> `l0-incremental-associativity-performance-qualification-sha256-aeae8e85e0377712458c60f8a994b4857c8c207bde3a78fd94c28d88b5d01843`
> remains a fixed-subtree observation rather than a whole-rank timing claim.
> The public activation review reopened that artifact and the ranks-two-
> through-seven correctness qualification, then returned
> `REVIEW_FOR_SEPARATE_ACTIVATION` under review ID
> `l0-incremental-associativity-activation-review-sha256-120bb898dbece99a7eabb5b6d9ca3e9a9b504dd332425136c65411f783940360`.
>
> The required separate versioned change is now implemented as the explicit
> `run-incremental-v3` execution profile in the existing resumable per-subtree
> engine.  It preserves the v2 profile and historical artifacts, builds one
> incremental watch/layout plan per duality layout rather than per subtree,
> and binds the frozen correctness, performance, and activation-review
> evidence into every v3 plan.  A complete rank-three campaign differential
> matches v2 subtree-by-subtree in every search counter and accepted leaf, and
> its final ring bytes are exact; partial v3 campaigns reuse only complete
> immutable subtrees.  This activates an execution strategy, not exhaustion or
> product authority: all serialized authorities remain false, the full
> associativity check still runs at every leaf, and no rank-eight category or
> solver result follows.
>
> The optimized real eleven-record Kac build published a canonical bundle
> containing all 11 records, and the clean detached public full-reopen has now
> returned normally over all eleven records.  The audit reproduced bundle SHA
> `c39fb049ba40896551dd9cdb98efb6e573d9e521018eedd2a2133a341dff1d7d`,
> reported `public_full_reopen=true`, and confirmed that the durable bundle
> bytes were unchanged.  The separate complete 121-ordered-pair harness started
> from that immutable root at clean commit `8f5b9cf6`, completed 36 ordered
> pairs, and then reached the independent diagonal `A:14:1` fibre.  Its old
> implementation attempted an explicit colour-block denominator of
> `14! = 87,178,291,200` candidate bijections and was later terminated with
> exit 137 before publishing a pair root or final result.  That retained site
> is operationally incomplete and grants no mathematical conclusion.
>
> The fixed-source-order constraint backtrack is now both committed and closed
> by a fresh real 121-pair run from the immutable prepared root.  The run
> published all 121 canonical pair documents plus its final root under ID
> `kac-rank15-fibre-only-run-sha256:eb533a99b2ab7f23de60f4e1ed67be88402d3bef7b0f9efbc492d1c9a330d101`.
> Independent read-only validation recomputed every canonical byte count,
> SHA-256, pair ID, complete fibre, order, and run identity.  The exact mapping-
> count histogram is 0:102, 2:14, 4:2, 8:1, 22:1, and 32:1; nineteen ordered
> pairs have nonempty necessary relabelling fibres and 102 have empty fibres.
> All primary/independent counts agree.  These are exact N-level necessary-
> invariant results only: no nonempty fibre establishes category equivalence,
> and every scientific, equivalence, benchmark, release, and product authority
> remains false.
>
> The next execution gates remain, in order: finish and audit the A1 family;
> run its whole-family dense-versus-path differential; continue monitoring both
> R4 arms until each reaches a terminal closure before choosing any proposer
> profile; then start a fresh versioned resumable rank-four campaign only under
> that reviewed profile.  In parallel, the now-activated incremental L0 profile
> may drive future based-ring enumeration, while the complete 45-ring rank-eight
> realization workload remains the actual category-search queue and must retain
> every item until exact F/R verification.  Rank nine, A1 level fourteen, and
> rank five real search remain later heavy slots rather than prerequisites for
> continuing code and theory development.

> **2026-08-23 live operational successor (supersedes the current-status
> block immediately below):** two isolated, tmux-owned, no-authority
> `R4_005` exact-Gröbner performance arms are active over the fixed rank-four
> fusion request.  The `incremental_std_v1` arm is still in its first
> 16-generator ideal-growth iteration; its latest retained native-protocol
> event reports 1,405,360 observed characters, 8,067 newly reported standard-
> basis elements and 40,174 zero reductions in the preceding interval, with a
> latest critical-pair queue observation of 1,221,566.  The separate `mstd_v5`
> arm is in its second iteration with a retained basis size of 10,727 and an
> 8-generator increment; its latest event reports 1,044,734 observed native
> characters, 4,694 newly reported basis elements, 14,446 zero reductions,
> leading-term degree 21, and a latest queue observation of 920,659.  Both
> Julia workers remain CPU-active.  Neither arm has published a proposal,
> terminal attempt, verifier receipt, result, failure root, or COMPLETE, so
> these counters establish internal work and permit performance comparison
> only; they are not a completed fraction, ETA, or mathematical verdict.
>
> The finite-Kac watched checker has completed and publicly reopened a fresh
> real 115-ring G2 campaign at exact clean commit `756b8fc3` after adding
> verdict-inert propagation progress.  All 115 natural ring units
> closed the compatibility validator, watched validator, the same certificate
> and four proof blobs, and one independent Julia replay before their atomic
> per-ring COMPLETE; the final public reopen passed over 1,038 regular files
> with no symlink.  All 805 certificate, proof-CNF, proof-DRUP, and Julia
> science files are byte-identical to the preceding `b03e3f84` campaign.
> Artifact mtimes observed about 428 seconds from CAMPAIGN to root
> COMPLETE, and the exact result ID is
> `based-ring-watched-julia-g2-result-sha256-5b61837aa6b2a8e3481cd3685f93450a66c94b6566bcc1a04f1e1673696dcf57`;
> the root COMPLETE ID is
> `based-ring-watched-julia-g2-complete-sha256-151cf5cc94a2666c1595aabeab76025e69b9525e3b4463a08edb83a910edbab1`.
> The immutable campaign result still records
> `production_switch_performed=false` and every authority false; the campaign
> itself did not change production.  Current main now separately binds the
> public canonical-certificate validation route to that exact campaign commit,
> 115-ring result ID, root COMPLETE ID, 460 compatibility checks, 230 watched
> checks, and 115 independent Julia replays.  Production replays each of the
> two exact DRUP propositions once with the watched checker; that checker now
> emits the exact proof-line denominator plus time-thinned queue-pop,
> watch-visit, and remaining-queue observations from inside repeated RUP
> propagation.  Reporting failures are swallowed and cannot alter a verdict;
> timed observations use a ten-minute, then thirty-minute, then one-hour
> cadence without percentage or ETA claims.  The former
> naive-plus-watched route remains explicitly named only for compatibility
> differentials.  Focused malformed-proof, callpoint, Kac-route, prepared-
> record, fibre, and 115-ring synthetic controls pass without changing
> certificate, proof-blob, canonical-payload, or Kac result schemas.  This
> closes the reviewed watched-only production switch.  The optimized real
> eleven-record build/reopen is now active in an isolated tmux-owned checkout
> at exact commit `3149bf84`.  Its first record's canonical proposer has
> returned and the first canonical validator has remained CPU-active for more
> than thirty minutes.  That immutable predecessor cannot acquire the new
> inner events in place, and no prepared bundle has yet published, so this is
> operational progress rather than a record or benchmark result.  Separately,
> the complete 121-pair stage now has a
> default-unrun real harness.  It accepts only a fully reopened eleven-record
> capability, executes all ordered pairs including diagonals, emits one
> verdict-inert STARTED/RETURNED pair stream, and then deep-validates the exact
> 121-pair-plus-run topology without rerunning fibre mathematics.  Its cheap
> fake, failure-prefix, observer-failure, callpoint, output-isolation, and
> privacy controls pass.  No real 121-pair execution has run, partial pairs
> are not resumable or authoritative, and all persisted authorities remain
> false.
>
> Development proceeds independently in the main worktree.  The exact scalar
> verifier now has a verdict-inert callback for dense pentagon and hexagon
> equation progress, with exact denominators, wall-clock-throttled observation,
> first-failure coordinates, and fail-open observer semantics.  The same
> stderr protocol is connected to A1 replay/path candidates and the ordinary
> category C4/C5 scalar verifier.  Focused real-Julia controls pass for both
> one-shot and persistent local-verification paths; A1 level five reproduces
> the exact dense/path denominators, while current Runtime/CR1 successors are
> reminted without changing the historical projection.  These bytes are
> locally committed development evidence and do not activate the path candidate or
> alter a running R4 arm.  The matrix-multiplicity pentagon and hexagon now use
> the same exact-denominator path; an actual C4 fixture reported
> `MATRIX_PENTAGON 1846/1846` without changing its receipt.  Other long
> scientific lanes still require claim-specific review before launch rather
> than an assumption that this scalar/matrix coverage applies automatically.
> The read-only progress renderer now also discovers an explicit set of exact
> claim-specific log basenames, so A1 whole-level campaigns can expose their
> live primary and independent-replay stderr without changing science or
> treating arbitrary files as progress.
>
> The generic durable supervisor remains retired.  Heavy processes run in
> named tmux sessions from immutable safe copies; claim-specific atomic
> artifacts and local resume contracts remain separate from operational
> liveness.  The rank-four v2 resume route is still future-campaign-only and
> cannot import the historical v1 forty-four-complete-plus-one-intent prefix.
> After the two active arms close or fail, audit their exact artifacts, select
> or reject an optimization only through unchanged-verifier evidence, and then
> start a fresh versioned rank-four campaign whose COMPLETE rings are the only
> resumable units.

> **2026-08-23 current operational successor (supersedes the 2026-08-22
> block immediately below):** no heavy scientific process is currently
> active.  The visible-terminal, no-authority `R4_005` standard-basis
> diagnostic was interrupted with its Codex-owned process tree after roughly
> twenty-seven hours.  Its retained incomplete root still contains only the
> seven pre-result files: presolve reduced the fixed input to 121 variables
> and 5,504 solver generators, then all remaining wall time was spent in one
> `Singular.std` call with no native progress line, proposal, result, failure,
> or COMPLETE.  A later incremental-arm launch failed during worker startup
> before request dispatch and retained only its plan.  Neither event is a
> mathematical result, and neither incomplete root is reusable.
>
> Local commits through `02c3c21` separately fix an authority-free exact-GB
> profile pair (`std` versus `incremental_std_v1`) and route both arms through
> the existing single-F profiled session and ATTEMPT interface.  The existing
> arm runner now also provides the same durable archive, complete C4 replay,
> and public reopen contract for either exact-GB arm.  No exact-GB arm or
> backend differential has run.  Before either arm is relaunched, its exact
> observation path must pass small exact and failure controls, including
> native Singular protocol forwarding, staged structural/timing events,
> durable startup stderr, and observer-failure result invariance.  A future
> incremental arm may supply positive-object evidence
> only after fresh unchanged-verifier acceptance; it cannot by itself prove
> backend equivalence or complete proposal-set equality.  The committed
> rank-four v2 local resume mechanism remains future-campaign-only: it may
> reuse only root-last COMPLETE rings from the identical campaign and cannot
> import the historical v1 44-complete-plus-one-intent prefix.  A fresh v2
> rank-four campaign therefore remains pending the solver-profile decision.
>
> The finite-Kac G2 lane now has a default-unrun, per-ring 115-record
> candidate.  Its only resumable unit is one exact released ring after the
> existing compatibility and watched validators, the same certificate and
> four proof blobs, and one independent Julia replay close under an atomic
> COMPLETE.  Same-campaign restart deep-reopens complete rings and recomputes
> an incomplete ring from its beginning; changed code/runtime, completed
> campaigns, and released databases are ineligible.  Cheap synthetic coverage
> reused three rings and recomputed 112, but no real Julia campaign or watched-
> only switch has run and every serialized authority remains false.
>
> `T-LIT-KNOWLEDGE` now has its first executable boundary: a separate
> authority-free literature-proposal context can carry inspected-source
> metadata and concise construction, ansatz, hypothesis, convention, and
> equivalence-strategy notes into an untrusted proposal prompt.  Optional
> attribution binds that context to an existing `theory-candidate@v1` without
> changing the candidate envelope, payload, claim request, or verifier input.
> The contract embeds no source document or verbatim excerpt, scrubs the
> existing external-database and prior-product environment keys, and rejects
> any claim of exhaustive literature, search-miss evidence, automatic
> scientific-reference promotion, or lifecycle authority.  This is an input
> and provenance interface.  Its initial three-entry seed reuses already
> inspected repository references for the `A1` quantum-`6j` construction,
> adjoint/universal-grading search structure, and the Frobenius--Perron
> d-number obstruction.  This is not a broad literature corpus, retrieval
> connector, theory-proposer profile, or verified-yield experiment.
>
> The symmetry mainline now also has a local, default-unrun levels-five-
> through-thirteen successor ready for review.  The existing construction
> campaign gained a public read-only terminal reopen; it still accepts only
> its own exact same-commit/runtime root and never treats a completed result
> or released database as a resume root.  A separate dense-versus-path
> campaign consumes that reopened family as immutable input and uses one
> entire level as its only resume unit.  Each COMPLETE level binds the exact
> extracted scalar `spec@v3`, one dense invocation, one unactivated path
> invocation, exact full-positive equality, raw output, diagnostics, and a
> root-last receipt.  Incomplete levels restart, final publication is reopened
> from disk, and common early rejection cannot publish COMPLETE.  Cheap fake-
> runtime and adversarial gates pass; no levels-five-through-thirteen family
> construction or differential has run, the candidate remains unactivated,
> and all serialized authorities are false.

> **2026-08-22 current operational successor
> (supersedes the exact-commit `d23d397` operational status and
> supersedes every earlier live/current/next or rank-four/rank-five/A1-14
> execution-status statement below):** the old `a2791a5` rank-four process and
> old `feda521` finite-Kac process have exited; both termination causes are
> `UNKNOWN`, so neither exit is a PASS or a mathematical failure. Preserve both
> sites read-only. The old rank-four site contains 45 intents and 44
> deep-closed normal-return attempts. Old ordinal 45 is intent-only
> `NONTERMINAL`, with no validity result, result artifact, or SP2 execution.
> The old Kac baseline persisted no record checkpoint or result, so it contains
> zero recoverable scientific records.
>
> The old-prefix rank-four resume artifact is a plan validator only, not an
> executable continuation. It fixes a hypothetical new attempt at operational
> ordinal 46, with a new nonce and `retry_of` old 45, mapped to scientific
> position 45; it has created no fresh output or scientific result. The newer
> rank-four-specific v2 campaign instead implements conservative per-ring
> recovery for future campaigns: only an exact deep-reopened root-last COMPLETE
> ring from the same frozen campaign may be reused, an incomplete ring restarts
> from fusion, and all ten rings undergo fresh C4/C5 replay before one SP2
> batch. It does not authorize reuse of the old 44+1 v1 prefix, and no real v2
> campaign has run. The generic durable supervisor from commit `05c9eea` is
> retired from active architecture; its preserved state is historical
> operational evidence only. Future launches use visible terminal sessions and
> claim-specific fresh-output, COMPLETE-last, public-reopen, and local-resume
> contracts.
>
> The fresh full rank-four 10-record/214-row campaign,
> `rank4-full-05c9eea-20260821`, has now terminated operationally
> `INCOMPLETE`. The durable supervisor recorded `exit_code=1`; at the terminal
> boundary the sole active request was the `R4_005` fusion request, whose
> proposer had not returned a response. The preserved output contains exactly
> 45 intents, 44 complete canonical batch-plus-terminal closures, and ordinal
> 45 as intent-only. The child process group is drained. No validity freeze,
> final result, Julia SP2 artifact, PASS, database action, identity, novelty,
> admission, release, writer, or product authority exists. This establishes
> the terminal boundary, not the deeper cause: termination cause remains
> `UNKNOWN`, and the proposer-pre-response location is neither a mathematical
> failure nor a solver diagnosis. It neither invalidates nor authorizes reuse
> of the 44 closed operational units; preserve the exact worktree, output, and
> supervisor state read-only pending a separately reviewed continuation or
> fresh-rerun decision.
>
> On the symmetry coordinate of the shared search line, the singleton A1
> level-five real construction
> prerequisite completed and passed independent audit at exact clean commit
> `00d0d3d90246af90f6fbd45610300705391f018f`. Its public durable reopen passed.
> The canonical primary SHA-256 is
> `93fe6b7662eb496e8a8c65b7c15083cb518528eadb1a4bab49253e66a524a46d`,
> with exact N/F/R counts 56/633/45. One independent general-verifier replay
> passed the pentagon and both hexagons. The corrected exact clean commit
> `44ef5a0492b47330491a80d8f0bfd6cba04567a6` then ran one dense verifier and
> one unactivated path candidate over the same extracted scalar `spec@v3`.
> Both returned fusion and braided `PROVED`, no first failure, and identical
> `MTC_pseudounitary` classification; the exact result passed public durable
> reopen. This is a real positive correctness differential, not a production
> activation or a separate dense/path timing comparison. The candidate remains
> unactivated, its serialized qualification and every higher scientific and
> lifecycle authority remain false.
>
> On the category coordinate of the shared search line, the complete
> source-derived rank-five
> 16-record/620-row synthetic focused test passes, while the real rank-five
> search remains UNRUN. The complete-N-fibre-to-F/R handoff is qualified:
> an empty fibre is only an exact necessary-invariant exclusion, and every
> nonempty fibre remains unresolved pending exact joint F/R C7. On the
> symmetry coordinate, the source-blind A1 level-14 A0 is qualified at 680
> nonzero N
> rows, 94,836 nonunit scalar F keys, and 651 nonunit scalar R keys. Its
> default-unrun real harness is independently qualified. Real level-14
> construction and Julia execution remain UNRUN. All serialized scientific and
> lifecycle authorities remain false; only a future successful complete run or
> durable reopen may mint the narrow registered, nonserializable, PID-bound
> process-local capability.
>
> Same rank or the same N never establishes a category match, and a nonempty
> relabelling fibre never establishes equivalence. The 426 finite-Kac
> category-reference roles remain unresolved and block terminal
> `THREE_DATABASE_UNMATCHED` wherever that complete scope is claimed. Kac next
> is the real 115-ring independent-Julia campaign and result audit through the
> new local-resume route, then the audited watched-only switch, v2 real
> execution over 11 records, and the separate complete 121-pair stage.
> Own-canon identity, three-database status, scoped novelty, admission, and
> release remain independent layers; none follows from the current operational
> campaign or from the other layers.

> **Superseded exact-commit `a2791a5` status (2026-08-21; retained as
> historical context and superseded by the current block above; it superseded
> every earlier
> overlay-in-progress and real-C7/connected-run-unrun statement):** commits
> `a997444` and `4a3119d` implement, qualify, and independently audit the
> exact historical rank-three level-two overlay and its connected consumer.
> The real connected execution then passed at exact clean computation commit
> `4a3119d7652704423c12ef22b29bcc30447c5e8c`. One four-level C7 capability
> produced one lane-neutral handoff with four R roots, eight F/R memberships,
> and 20 generated artifacts.
>
> The same sealed handoff validated the level-one braided theorem and existing
> rank-two overlay with two exact matches inside the unchanged 34,632-pair
> denominator. It then validated the levels-two-through-four theorem and
> historical rank-three overlay: candidate occurrences 3 and 8 each matched
> the common-mode Gannon--Höhn ordinal 2928 and finite-Kac ordinal 3458, giving
> four braided exact matches inside the unchanged 119,288-pair denominator and
> leaving 119,284 prior pair dispositions unchanged. Common-mode provenance is
> not independent corroboration. Both target database folds remain
> not-unmatched; neither gains `THREE_DATABASE_UNMATCHED` or novelty.
>
> Positive match authority existed only in sealed process-local theorem and
> overlay executions. Serialized controls remain nonauthoritative and no match
> artifact was persisted. The post-C7 boundary recorded zero action rebuild,
> action durable validation, complete-N fibre, C4, C5, Julia-SP2, construction,
> quotient, own-canon, admission, release, or writer entry. Product and other
> lifecycle authorities remain false. The connected harness reported 2,329.33
> seconds; `/usr/bin/time` reported 2,333.26 seconds,
> 1,193,279,488-byte maximum RSS, and zero swap. The old Kac run was concurrent,
> so these are verdict-inert non-isolated observations.
>
> Next run rank-four search, qualify/run its action, and build the level-three
> overlay; independently complete rank-five focused qualification and search.
> Preserve the established old-Kac evidence → Julia/G2 → watched-only switch →
> optimized eleven-record → separate 121-fibre order. These lines continue in
> parallel.
>
> **Superseded exact-commit `99564d7` status (retained historical context):**
> exact clean computation commit
> `b9cd285` passed Phase 1 historical validation-only replay of the frozen
> rank-three result: 1,763,993 bytes, SHA-256
> `e126b08103a7c6730cff1e4309a8594849474cde664f378415efb8ba2bfee2fb`, ID
> `causal-discovery-bounded-rank3-result-sha256-9a35801f85f331859fe3f24d2c4ce38926b911fac3e4d9ef71685d3878c35d4f`.
> The clean detached `1508504` public validator reopened its complete archive
> once, replayed all 31 Python identities in groups 16/6/6/3, and observed zero
> C4, C5, Julia-SP2, or fibre calls. The zero-authority receipt ID is
> `bounded-rank3-1508504-replay-sha256-fb35d59ab9f5f0e578cdf76fde98e2b03d8be451c6e11e1af4edec2015513009`;
> receipt and candidate capability remain process-local. Two earlier
> invocations failed before the historical child and were not scientific
> replay or action attempts.
>
> Phase 2 then passed the real versioned rank-three-by-three-database action
> and durable validation. Its atomic dossier is 2,775,663 bytes, SHA-256
> `33fde3bd33e703278a02f9ca64835d80abbbfa750a1b37c198d89b8704bcfb9b`, ID
> `bounded-rank3-historical-three-db-action-sha256-cd5c589cde16beb9e9da09ff456fdb0d171a3c11c144724b791eed25e5dc5df4`.
> Build and replay each reopened the candidate and frozen 3,848-row scope once
> and replayed 31 identities. All 119,288 ordered pairs are retained through
> 592 groups and 16 complete-N fibres: 12 empty, three one-map, one two-map.
> Dispositions are 81,499 rank mismatch; 1,683 empty-fibre exclusion; 735
> nonempty-fibre unresolved; 1,240 compatible-rank unresolved; 13,206 Kac-role
> unresolved; 682 no-exact-comparison unresolved; and 20,243 noncategory.
> Only the two scoped necessary-exclusion classes have scientific authority;
> exact-positive, equivalence, `THREE_DATABASE_UNMATCHED`, novelty, admission,
> release, writer, product, and broader benchmark authority remain false.
> Build and replay ran zero candidate C4, C5, or Julia-SP2.
>
> Historical replay observed 10.03 seconds/131,612,672-byte maximum RSS and
> action plus replay 163.54 seconds/1,548,222,464-byte maximum RSS, both with
> zero swap but non-isolated alongside old Kac and therefore verdict-inert.
> The exact legacy level-two overlay successor is in implementation and
> qualification; real C7 and overlay remain UNRUN. Rank-four, rank-five, and
> Kac order is unchanged and continues in parallel.
>
> **Superseded exact-commit `8d0d3a8` status (retained historical context):**
> commit `3aeb99e` qualifies only the rank-five runner contract
> over the frozen 16-record/620-nonzero-N source-A0 denominator. It preserves
> every normal F/R return, opens every PROVED F parent, retains every PROVED R
> occurrence, and routes the complete survivor batch atomically to SP2. Its
> scientific focused test, real rank-five run, and Julia execution are still
> UNRUN; it is not a rank-five scientific result. Commit `8d0d3a8` qualifies
> only the explicit default-unrun Kac v2 optimized-eleven integration harness.
> On a selected clean detached exact commit, that harness performs one public
> 11-record/44-proof-blob build, persists the canonical zero-downstream-
> authority bundle, then uses fresh primary and independent sessions for one
> public full reopen. The build accounts for 11 proposer and 11 validator
> executions; reopen repeats full validation without a proposer, and every
> complete-fibre entrypoint is monitored at zero. The capabilities are
> nonpersisted process-local values. No real Kac 11-record, Julia, or 121-pair
> execution has occurred.
>
> Kac production remains on the compatibility route. At that predecessor freeze,
> the recorded order was to preserve
> the old Kac evidence, run independent Julia plus the claim-scoped 115-ring G2
> differential, switch watched-only only after exact qualification, run the
> ready v2 real-eleven harness, then run all 121 pairs separately. The two-lane
> cache is unactivated and partial pair files have no final authority. In
> parallel: real rank-three action then level-two overlay; full rank-four then
> adapter/action, real dossier, and level-three overlay; complete the rank-five
> scientific focused qualification and full real run before any rank-five
> consumer. These qualified contracts mint no match, database fold, three-
> database status, category equivalence, benchmark completion, or novelty.

**Audience:** everyone. **Role:** the single canonical view of the project's ultimate scope, its
stages, each stage's design anchors, status, and todo. Decision records live in
`docs/decisions/`; designs in `docs/design/`; this file is the map that places them. It
supersedes the earlier capability roadmap (P0–P4 framing; its anchors ADR 0004–0009 remain the
historical design record of phases I.a/I.c) and supersedes `STATUS.md` as the stage map
(STATUS retains finer phase history).

> **P0 authority correction (2026-08-05; supersedes every later C4-closed or
> definitive-NOCAT sentence in this file):** the 18 retained `EMPTY` artifacts
> and historical KB grades are manifest/envelope/hash-bound, but the current
> callable code does not independently reconstruct and replay the certificate
> algebra from their witness bytes. `nocat_recert` mutation is disabled and
> `coverage_audit` admits none of the 18. Their effective validity is
> `UNDER_REVIEW`, and both the Julia spine minter and generic spine writer reject the historical and compact
> producer-grade forms rather than trusting field/hash shape. I.f/C4 is therefore reopened for a
> content-replaying adapter, fresh whole-set replay, and remint. The six exact
> positive counterexample invalidations are separate and remain valid. No
> final product/current view may inherit NOCAT authority from the old schema,
> ruleset label, grade, or validity state.

> **Native positive-mint correction (2026-08-05):** the exact scalar native
> adapter still performs fresh N/F/R/classifier replay, but public KB minting
> now ends as `CATEGORY_CONTRACT_NO_INGEST` before any plan, event, or object.
> Immutable rules@0.2 lacks the six-tag/`pentagon_PROVED` vocabulary, legacy
> `umtc-v1` cannot truthfully type all scalar parents/children, and `debug`
> phase is not filtered by every consumer. The transaction machinery described
> later is retained candidate implementation tested only behind an isolated
> fault injection. Successor profile-typed envelopes, an append-only ruleset,
> guarded writer, and atomic completed current view are required before minting.

> **ADR-0039 D5 execution correction (2026-08-08; supersedes later wording
> that treats arbitrary-interruption retention as one universal production
> gate):** every production route requires archive-atomic retention and fresh
> replay of its complete normal-return batch before selection. A no-root
> interruption is `NONTERMINAL`. A route whose exact rerun cannot mechanically
> reproduce complete outputs must predeclare a durable-acknowledged prefix or
> use smaller archive-atomic normal-return batches; deterministic exactly
> replayable routes may use that prefix as an optional recovery enhancement.
> Finite-domain coverage and global quotients still require separate C8
> frontier/cover checkpoints. The policy is accepted. Category-lane causal
> normal-return attempt/package and raw A1 symmetry attempt/package paths now
> pass their declared deterministic scopes. The narrow durable-acknowledged
> prefix required for a selected non-exactly-replayable route, immutable
> production roots, release/bootstrap, and writer activation remain open.

> **Verifier-qualification correction (2026-08-20; supersedes any blanket
> reading that requires two verifier implementations in every production
> candidate hot path):** the solver/verifier boundary remains mandatory for
> every proposal. One exact verifier becomes canonical only after versioned,
> domain-scoped qualification. Ordinary in-domain production candidates then
> run that complete canonical verifier once; a second implementation or formal
> path runs per result only when the selected assurance profile requires it.
> Fresh same-implementation replay remains lifecycle evidence, not algorithmic
> independence. Verdict-changing implementation or domain changes trigger
> affected-scope requalification. Existing external-error, exact-negative,
> formal, release, and genesis rules remain strict pending their own audits.
> See [ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md).
> This directly governs the next source-blind discover vertical: build and
> profile its proposal-to-canonical-verifier-to-identity hot path now, in
> parallel with the remaining answer-key closure. External benchmark closure
> remains required for its benchmark and Stage-I claims, not as a scheduling
> prerequisite for verified search, exact equivalence, or candidate retention.
> Promotion-only external status, archive/release, and selected
> independent/formal evidence do not run speculatively on every rejected
> proposal.
> Python and Julia remain complementary rather than mutually substitutable.
> Julia owns declared expensive exact kernels and reusable mathematical
> contexts; Python owns scientific control, lossless source/occurrence
> accounting, typed contracts/failures, orchestration, cheap routing, and
> lookup. Cross-route execution is qualification- or claim-selected, not a
> routine double execution for every candidate.

> **Search-mainline and proportional-validation correction (2026-08-20):**
> [ADR 0048](decisions/0048-search-mainline-and-proportionate-exact-validation.md)
> supersedes sequential wording that placed broad verified search after
> external-benchmark closure or a complete whole-chain review. Exact local
> validity and exact equivalence remain absolute for every claim that uses
> them. Bounded real campaigns start after their connected local-validity and
> identity stage E2E; external scientific validation, three-database status,
> release, and broad cleanup proceed in parallel and gate only their own
> claims. Whole-chain and claim-scoped long tests run when their transition or
> dependency closure changes, not defensively after every edit. Agent-search
> display tags are optional non-authoritative metadata.
> The runtime successor is now a focused-tested, connected candidate: one
> content-bound canonical Julia worker serves both separately sealed F and
> parent-bound R batches, preserves complete C1/C4/C5 scientific signatures,
> and poisons on unexpected backend/protocol failure. On a four-request warm
> control it reduced wall time from 42.597 to 15.080 seconds with exact
> scientific equality. It now feeds the connected causal discovery consumer,
> but grants no verifier release/activation, novelty, admission, release,
> writer, or product authority.
> The connected causal consumer and persistent untrusted proposer now pass the
> ordinary F-to-dependent-R local-validity stage. The next identity stage also
> passes at candidate scope: one archive-qualified proved F parent plus its
> exact proved R child yields one complete scalar braided SP2 identity without
> rerunning C4/C5 and without requiring family exhaustion. The older validity-
> replaying route agrees exactly as a development differential. The first
> narrow real-reference sentinel also passes: current C4/C5 and the shared SP2
> core revalidate exact-rational rank-one and rank-two own-canon pairs, classify
> the source-blind rank-one survivor as a known match, and separate it from
> rank two. This is not an own-canon universe or three-source closure.
> Approximate-root reminting, full reference disposition, novelty, promotion
> assurance, admission, release, writer, and product remain open.
> A stronger process-local successor now focused-qualifies the complete
> current-v2 F/R action plan on an immutable exact snapshot: 5,566 source and
> witness occurrences are accounted, 24 historical negative assertions never
> enter the positive-reference lane, 25 exact F plus 35 exact R actions span
> ten N domains, and 75 F plus 166 R actions remain typed unresolved. It uses
> one C4 batch, parent-grouped C5, one captured-source Julia SP2 process, and
> occurrence-preserving identity buckets. The exact committed 25F/35R
> requalification passed once in an isolated worktree in 507.19 seconds with
> 1,423,032,320-byte maximum RSS and zero swap; all 35 batched R identities
> matched the singleton route. It remains claim-scoped, so this does not close
> own-canon disposition, equivalence, novelty, admission, release, writer, or
> product authority.
> A persistence successor is now focused-qualified around that index: it
> validates before writing, freezes the complete plan/index bytes, reopens once,
> and dispositions the nine bounded-pilot occurrences with one keyed lookup per
> unique identity. Positive equality is authoritative only as an exact known
> match in the frozen scope; empty remains pending. Exact detached commit
> `6b23d74` passed the real full integration once: `R1_001` and two `R2_001`
> occurrences matched exactly, and six remained pending. One index build and
> one scope reopen served the run with zero post-build C4/C5/Julia-SP2 replay;
> 175.76 seconds, 1,430,290,432-byte maximum RSS, and zero swap are
> observational only. No own-canon-universe, three-source, novelty, admission,
> release, writer, or product authority follows.
> The registered ordinary discover path now includes an action-local post-
> freeze identity successor. It writes and canonically reloads the parent,
> fully validates every parent archive, computes exactly one survivor SP2
> identity, and persists an outer identity projection without rerunning C4,
> C5, or SP2. Focused execution passed in 43.26 observed seconds. Standalone
> durable identity/runtime authority and production reference consumption
> remain open. Exact clean detached commit `062c97c` passed the registered
> main-agent integration once in 40.99 observed seconds, at 1,783,480,320-byte
> maximum RSS and zero swap; those measurements are observational only. The
> compact current-byte Vec(Z2) sentinel now runs that real
> identity successor and keeps only singleton own-canon construction and pair
> comparison in test code. It passed in 72.83 observed seconds and terminated
> at the exact own-canon rank-one known match. This closes the production
> identity transition and a known-match composition regression, not finite-
> reference completeness, novelty, admission, release, writer, or product
> authority. All seven external
> source variables plus `KB_DIR` are absent from proposal and survivor
> verification. Timing telemetry is observational and has no verdict
> authority.
> External high-rank validation remains a parallel scientific and performance
> workload. The frozen AnyonWiki rank-nine scaffold is focused-qualified but
> has not run a real campaign: its reviewed selection is 9 records/31 S blocks/
> 151 S+h assertions and its profile trio is 3/18/111. The selection is not a
> source-universe selector; live source-pin checking and process-local,
> non-durable execution provenance grant no scientific or lifecycle authority.
> The Kac categorical-rank-15 scaffold is now focused-qualified over a frozen
> 11-record full-fusion selection with 7,948 ordered nonzero `N` rows. It
> retains the `A1_14` source bridge and multiplicity-eight `E8_5`, and requires
> all 121 ordered fibres including diagonals. A real 11-record/121-
> fibre checkpoint on the pre-optimization `feda521` baseline was still
> running at this documentation freeze after more than three hours. That
> concurrent, non-isolated observation is operational only; no PASS,
> campaign-completion, or per-stage telemetry is recorded. Commit `c6eb483`
> reduces duplicate canonical proof replay from 12 to four checks per record;
> the focused exact differential found the certificate, proof blobs, and
> scientific projection unchanged. The optimized real 11-record run is unrun.
> Canonicalization remains proposal-only,
> and compact output is process-local with no durable replay,
> execution-provenance, category-equivalence, or lifecycle authority. The
> later frozen cohorts are source-blind A1 level 14 and GHY rank-1024--2002
> streamed profiles. Pilot subsets identify reusable hotspots only; each
> completed benchmark must replay its full frozen cohort without shrinking the
> scientific denominator or comparison fibre.
> Exact detached commit `1508504339bb44e4e4e0319eb43a4f08b4f6ca00`
> passed the complete released-L0 rank-three campaign once: all four records/
> 44 nonzero N rows, four nonempty F attempts yielding 16/16 proved F, 16 R
> attempts split into 10 nonempty and six empty normal returns, and 31/31 proved
> R occurrences retained as 20 semantic subjects. One persistent proposer and
> verifier made 20 proposer invocations and 14 verifier transports. One live
> atomic SP2 batch evaluated all 31 in order; its launch count is process-local.
> The live
> 131.20-second/2,397,782,016-byte-RSS observation was concurrent with the Kac
> checkpoint; persisted validation passed in 7.57 seconds/92,667,904 bytes with
> zero C4/C5/Julia-SP2 reruns. Own-canon and all three databases remain not
> evaluated; the occurrences are exact local identities, not 31 unique or new
> categories.
> [ADR 0049](decisions/0049-three-database-reference-roles-and-v1-comparison.md)
> is now materialized by the real source-bound scope PASS at exact commit
> `d9f0fe35194da3623b217ef074ec2d94969f12f3`. It preserves all 3,848 ordered
> occurrences: AnyonWiki/GHY/Kac 2,745/677/426; category/existential/
> noncategory/unresolved-Kac roles 2,659/110/653/426; rank+N/rank-only/
> unavailable capabilities 2,875/951/22; AW-FC/GHY-no-exact/Kac-full-N
> selectors 110/22/130; and rank-mismatch/fibre/no-exact/Kac/noncategory
> rank-two routes 655/2,092/22/426/653. The shallow-checkout attempt failed before
> output; the full-history exact checkout passed and reopened the scope. Its
> concurrent 64.37-second/422,723,584-byte-RSS observation is verdict-inert.
> This is scope/routing evidence only: no 3,848-record native-full benchmark,
> candidate comparison, exact positive, database-unmatched, novelty, or
> lifecycle authority follows.
> The predecessor action attempt at `8a2423c` rejected stale derived invariant
> bytes before output; preserve that as fail-closed operational evidence only.
> Exact detached commit `f3d5fdfb976049792b8218cfa357895165d35795`
> then passed the real current-root bundle and factorized rank-two comparison.
> The bundle persisted 2,745 AnyonWiki, 655 available GHY, and 426 Kac
> invariant artifacts, with 22 GHY rows typed unavailable. The action accounted
> exactly once for all 9-by-3,848 = 34,632 pairs and ran five unique complete
> labelled-N fibres with mapping counts 1/1/0/0/1. Its partition is 24,445
> rank-mismatch and 104 empty-complete-fibre necessary exclusions; 5,877
> noncategory not-applicable; and 67 compatible-rank/no-complete-N, 3,834
> unresolved-Kac-role, 198 no-exact-comparison, and 107 nonempty-fibre
> unresolved. It reran zero C4/C5/Julia-SP2. Bundle/action observations were
> 18.77/25.88 seconds and 434,946,048/263,979,008-byte maximum RSS while Kac
> was concurrent, hence non-isolated and verdict-inert. Exact positive,
> `THREE_DATABASE_UNMATCHED`, novelty, and every lifecycle authority remain
> false. Exact-presentation/theorem bridges for close fibres and Kac-role
> resolution are next; search beyond rank three, high-rank feedback, and
> internal deduplication continue in parallel.
> **Superseded predecessor status through exact commit `65d46a8` (retained as
> evidence history):** the code advanced those successors. The
> complete released rank-four denominator is frozen at ten records/214
> nonzero multiplicity-one `N` rows. Its claim-neutral multi-rank runner and
> opt-in real harness pass focused qualification and independent review, but
> the real rank-four/Julia run is unrun. The approved A1 bridge now binds only
> the common-mode Kac `A1_1` and GHY `kmA1_1` coordinates to the positive-
> chiral level-one exact presentation at braided-fusion-category scope. Its
> serialized result is always a nonauthoritative control; positive theorem-
> match authority exists only in a sealed process-local capability. The real
> C7-to-lane-neutral-to-theorem harness is connected and structurally audited
> but unrun. Commit `30ac2e5` completes and focused-qualifies the occurrence-
> preserving sparse overlay; independent audit passes with P0=P1=0. The
> explicit opt-in connection lands at `65d46a8`; independent harness audit also
> passes with P0=P1=0. The qualified route expects two common-mode potential
> theorem edges as a two-slot
> delta inside unchanged 34,632-pair accounting. The real connected integration
> is still unrun, so this is not an observed candidate match or database-fold
> PASS; serialized output remains control-only and match/fold authority remains
> sealed and process-local. Rank-four and later bounded
> search, the pending real A1 connected run, and optimized Kac/high-rank
> feedback continue in
> parallel; external closure does not serialize source-blind search.
> **Superseded exact-commit `4a58d3a` status (2026-08-21; retained historical context):** commit `74b5e01`
> focused-qualifies watched-only Stage 2 without activating it. Existing
> 115-ring G1 proves the released corpus/denominator and
> `direct↔compact↔exhaustive` agreement, not per-ring compatibility-vs-watched
> wrapper equality. Independent Julia, the claim-scoped 115-ring wrapper
> differential at G2, the production switch, and optimized real 11-record Kac
> remain open; G2 does not repeat G1. Commit
> `b60aff8` focused-qualified the rank-three action. Exact clean computation
> commit `b9cd285` has now passed historical replay plus real action/durable
> replay over exactly 31-by-3,848 = 119,288 occurrence pairs, four exact-N
> groups with multiplicities 16/6/6/3, 592 factorized groups, and 16 complete-N
> fibres, with zero candidate C4/C5/Julia-SP2 calls. Commit `4a58d3a` focused-qualifies the
> braided-only levels-two--four theorem decision/application over six exact
> GHY/Kac occurrences in three common-mode pairs, but performs no candidate
> join and no real C7 run. Preserve the old `feda521` output and terminal
> evidence before reclaiming its resources or starting a competing heavy real
> job in the same pool; code, harness, focused qualification, and isolated-
> resource work do not wait. The exact legacy level-two overlay successor is
> being implemented and qualified against the passed rank-three action dossier;
> real overlay and C7 remain unrun. Level three requires the real rank-four result, production-bound
> rank-four adapter/action implementation and qualification, real rank-four
> three-database dossier, then overlay; scaffolds may proceed in parallel.
> Once those consumers are ready, consume one shared real four-level C7/handoff
> in the level-one and levels-two--four consumers. Rank five may later supply the
> level-four candidate overlay. Until the real routes and exact joins pass,
> there is no exact match, per-database fold, aggregate, or
> `THREE_DATABASE_UNMATCHED` verdict.
> The ordinary-push suite is now statically bound to 51 ordered G0/G1 entries
> (22 G0, 29 G1; 48 Python commands, two shell commands, and one four-body Julia
> aggregate), with 14 explicitly temporary transitions. Its inventory binds
> exact commands and lifecycle facts but has no semantic test-selection or
> classification authority; changing it with the shell entry is human-reviewed
> rule evolution. The compact sentinel is the current G1 discovery vertical,
> the predecessor proposal-adapter differential moves to G2 without deletion,
> and the full own-canon qualification remains outside ordinary pre-push.
> The flat current component and Runtime artifacts bind the shared scalar-
> orbit implementation; numbered predecessor Runtime chains remain historical
> evidence rather than current compatibility gates.

> **Native-profile and symmetry execution correction (2026-08-17;
> supersedes the older current-status clauses in I.b, I.e, the `T-SYM` row,
> and dated reports):** GHY's candidate native adapter has a complete streamed
> primary/independent replay for 677 legacy union records plus 657 current
> validation-support annex profiles; the annex is not union membership and its
> 7,940 HTML sections retain no semantic-completeness authority. AnyonWiki now
> has streamed primary/independent source-local replay for all 2,745 records,
> including the 993 aggregate F/pivotal/optional-R occurrences. Kac now has the
> same candidate replay for all 426 pinned query records. The real ordered
> 3,848-record three-source selector membership also passes an independent
> membership oracle. That exact selector now also drives a process-local
> streamed composition through the three source-specific primary/independent
> adapter pairs for all 3,848 records, preserving order and multiplicity and
> mechanically excluding the 657-profile GHY annex. It writes no persistent
> artifact and closes no ADR 0031 reproduction or disposition claim; the
> record assembler, blind-product reproduction, source correctness, exact
> mappings, external-error adjudication, and union closure remain open. The A1
> causal path has advanced
> beyond typed membership:
> complete logical N/F/R transport, subject-bound F then R validity, primary
> SP2, and separately implemented per-member local-validity replay pass. The
> current causal proposal action now performs its complete archive reopen once
> in the exact subprocess; the parent checks action-local bindings, and later
> consumers still require the full persisted validator. The
> candidate two-path C6 assurance join now also passes without rerunning
> category algebra. Before normalized C6 projection, the current category-
> family and A1-symmetry adapters now exactly validate every explicitly supplied
> strict-unit F/R coordinate; the frozen CR1 predecessor remains historical and
> is migrated only for a selected current consumer. Independent C7 now replays
> all eight F/R subjects,
> partitions the four distinct-rank members, and recovers the unique level-1
> category cross-path match. A focused lane-neutral handoff candidate now
> content-binds physical F/R and receipt evidence to logical N/F/R and SP2,
> remints the existing ADR-0042 F/R identities and memberships without category
> algebra, and accounts for four A1 braided roots, eight F/R memberships, and
> 20 generated artifacts. The physical/logical cross-rank splice control fails
> closed. Exact detached commit `29f11e1` passed the real levels-1--4
> C7-connected handoff once: the same validated C7 capability produced all four
> roots/eight memberships/20 artifacts while post-C7 algebra, quotient,
> reference, admission, release, and writer entrypoints remained unopened.
> Standalone durability, cross-lane merge, admission, transitive release,
> reference, current-view, writer, product, own-canon, three-database, novelty,
> census, and global-quotient authority remain false. ADR 0045 also has a first candidate
> complete-N noncommutativity theorem route with independent replay and real
> AnyonWiki applicability; the v2 item result is `OPEN`, owns no record
> disposition, and grants no
> record or release authority. Section 5 owns the exact current state and
> remaining order.

> **External scientific benchmark priority correction (2026-08-17):** the
> [complete benchmark correction](reports/external-scientific-benchmark-completeness-correction-2026-08-17.md)
> supersedes any reading of the preceding adapter-defined record runs as full
> scientific reproduction. External scientific correctness remains a primary
> benchmark lane alongside improved verified category search. The AnyonWiki successor
> source universe now binds all 353 based-ring detail pages, a lossless census
> covers 3,531 field-family occurrences, and exact integer N has independent
> native reconstruction. Two source-blind implementations also agree on the
> complete exact-N structural profile for all 353 rings. All 353 upper-central
> rank sequences agree. All 284 upper-series ring-display tokens are retained,
> and complete factorized coordinate fibres for all 172 transitions close the
> presentation-independent comparison of all 47 multi-transition chains;
> 53 fibres are non-unique, and no unique generator presentation or
> display-name truth is claimed. The three
> grading-table comparisons now pass two content-bound exact candidate replays, 350
> sibling controls, exact named-group/Cayley-table checks, exhaustive
> relabeling exclusion, and `PENDING` dossier
> generation. Human review and record assembly remain open; they are not
> external-error verdicts. The Frobenius--Perron field now has a separate
> two-engine exact comparison over all 353 pages. It derives the Perron values
> from N, closes all 6,142 precision-declared decimal comparisons, and retains
> ten exact symbolic conflict candidates without granting an error verdict.
> Two source-bound candidate certificates retain the complete 353-record
> projections; fresh replay generates ten strictly `PENDING` dossiers with all
> passing controls retained. A separate
> [human scientific review](reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md)
> confirms the ten exact equalities false at assertion scope without rejecting
> any complete record or the database. The historical dossier bytes remain
> immutable `PENDING` evidence. Ten distinct successor dossiers now bind those
> predecessors and the exact report, produce content-derived review events,
> and pass a real 353-record fresh-child route into ten `OPEN` receipts.
> Released admission and record-level assembly remain open. A successor full page-science inventory candidate now
> passes all 353 pages, but it is limited to source-local token/availability/
> polarity accounting. A separate 46-record lossless source-occurrence replay
> passes for 97 physical S blocks and 410 S+h ordinal pairings. The
> dual-first-index S/h source convention is accepted after scientific audit;
> its versioned all-false semantic/equation profile and exact source-evidence
> binding pass focused and pinned-source checks. The separate exact-parser and
> independent-replay design is now science-audited; three polynomial families
> with multiple complex-conjugate pairs remain typed unresolved because the
> source does not order those pairs. Corrected Python/SymPy and separate
> Julia/Nemo parser implementations exact-join the complete current 46-record
> source-value domain; the independent route exposed and repaired a primary
> canonical-root-order defect. The complete exact primary PARI/GP-or-SymPy
> validity route and separate Julia/Nemo replay now agree on targeted
> `FR_6_1_0_14`, producing an assertion-level refutation candidate. The frozen
> full 410-pair campaign now passes exact primary/independent replay over all
> 46 records and 97 physical `S` blocks, retaining 382 proved self-consistency
> candidates, eight exact refutation candidates, and 20 typed-unresolved data.
> The source-blind product projection now has exact Julia/Nemo and separate
> Python/SymPy paths; the complete unit/dual-preserving based-ring-isomorphism
> fibre and exact `S+h` comparator each have two finite implementations. The
> first real sentinel exactly covers the two `FR_2_1_0_1` rows with
> anti-semion (`h=-1/4`, `c=7`) and semion (`h=1/4`, `c=1`) product subjects
> respectively and returns exact nonmatches for the crossed
> pairs. This is process-local assertion evidence only. The live-execution
> comparison now also passes against the actual causal product projection and
> primary/independent source parses, with the source opened only after the
> source-blind package and projections freeze. The subsequent complete
> process-local comparison freezes the current four-assurance product
> denominator and processes all 46 records/410 assertions: 780 exact
> comparisons over 41 complete fibres yield 2 covered, 388 with no isomorphic
> based ring in the current denominator, and 20 typed source-data unavailable.
> The optimized successor preserves that complete scientific projection while
> reducing observed wall time from 1734.43 to 935.78 seconds. Durable
> comparison closure, broader product coverage, source correctness, database-
> error review, record disposition, and every result authority remain open.
> Five manual
> categorification claims and seven multiline character grids' numeric semantics remain unresolved, and no
> source truth, reproduction, or disposition authority follows. Remaining exact
> detail-page comparisons and successor full-union validation remain open.

> **Repository-wide science/code correction (2026-08-20):** the
> [current point-in-time full audit](reports/repository-science-code-and-documentation-audit-2026-08-27.md)
> supersedes all earlier defect lists and todo ordering. The current v2 exact-negative
> item interface owns no record disposition, and a typed external-error
> admission candidate closes a synthetic fixture and the real FP assertion-
> successor route; its receipts stay `OPEN` and no released admission exists.
> The legacy v1 boundary validator is restored, while the separate
> claim-scope candidate remains non-launchable until humans freeze typed
> subjects and deterministic dependency compilers. Section 5 gives the exact
> current boundaries and remaining order.

## 1. Ultimate scope and the three axes

**Ceiling:** any well-defined topological theory of matter, plus its physical realizations. The
mathematical object is an OPEN, TYPED profile family; the verifier is a CLASSIFIER over that
registry (`DISPROVED` = inconsistent only; every self-consistent object is classified), never a
single-profile checker. The project advances along three independent axes:

| Axis | Meaning | Ladder |
|---|---|---|
| Theory breadth | which profiles the classifier covers | (2+1)d bosonic semisimple → fermionic → beyond (higher-d, non-semisimple, …) |
| Verification depth | the grade of each catalogue entry | exact-certified (E2) → independent cross-checks (E3) → machine-formalized (E4, Lean) |
| Realization | physical models realizing the theories | calibration pillars (Levin–Wen factory + bosonic-FQH) → measurement machinery → generic realization search (chiral targets); THEORY ≠ MODEL, separate canon + correspondence edges |

**Master ordering (ADR 0013, Stage-I boundary clarified 2026-07-28):** close
the Stage-I Track-T production gate below — not an absolute completion of all
category theory — then enter the realization side before demand-pulled profile
extensions (fermionic likely first).

**The deliverable is OUR OWN DATABASE** — a classification catalogue with
certified completeness inside every released, explicitly declared coverage
domain, released as its own open project; every entry is self-produced
(product/annex separation: no external data, no external source tags), at its
highest reachable grade. The coverage domains expand without a permanent rank
or multiplicity ceiling; an unknown global boundary is never hidden behind a
universal "all categories" claim.

## 2. Stage map

### Stage I — the narrow-TQFT stage (CURRENT)

**Stage boundary (the lead's ruling, 2026-07-23):** Stage I is the NARROW-TQFT stage and
contains BOTH sides — the theory track (Track T, current) and the lattice-realization
track (Track R, entered at the Track-T DONE gate per the master ordering). Realization is
INSIDE Stage I, not a separate stage; the demand-pulled extensions are Stage II. (Earlier
documents briefly numbered realization as "Stage II" and the extensions as "Stage III";
ADRs keep their historical wording — this map is the authority.)

#### Track T — theory-side completion (CURRENT WORK)

The stronger Track-T DONE claim to be earned is: *"a classification catalogue
of (2+1)d bosonic semisimple fusion/braided/modular categories (unitary AND
non-unitary), certified complete in each released finite window or family
manifest: every well-defined object in that declared domain exactly once under
the declared equivalence (ADR 0016), every quantifier of that scoped
completeness claim constructively certified, produced autonomously."*

**Current integrated Track-T target and its separate claim gates
(2026-08-20 successor):** the discovery and product-genesis propositions remain
separate so that neither can over-strengthen the other's verifier path, but the
current theory-side production target requires both. The discovery gate is to
produce at least one complete exact new internal product identity with claim-
selected assurance and `THREE_DATABASE_UNMATCHED` status under complete role-
aware comparison with the frozen AnyonWiki, GHY, and finite-Kac category-
reference scopes. A raw name or database-search miss cannot establish that
status, and the result is not called new to mathematics. Open literature is an
essential early proposal/theorem-strategy/interpretation knowledge plane, not
an exhaustive admission gate. A fusion-category discovery
must contain complete `(N,F)` data and is not yet a topological-phase claim; a
braided/ribbon/modular or compatible-unitary claim triggers the corresponding
complete `(R, refinement, modularity, unitarity)` obligations.

Before product genesis, the complete authenticated source-local inventories of
AnyonWiki, Gannon--Hoehn--Yamauchi, and the versioned finite Kac reference must
drive a no-ingest qualification campaign over every solver/verifier route their
actual fields legitimately support. That campaign finds chain defects early
but cannot supply product rows or blind coverage. The product-activation gate
then generates an independent autoTQFT database from an empty state under the
external-source firewall. Only after that blind result is frozen does
record-level validation compare it with the complete three-source union. Every
frozen source record receives one immutable native claim profile. Every
authenticated scientific assertion must be rederived from a complete exact
source-blind product subject and matched exactly or by a certificate against
the source's declared finite precision, or receive the applicable strict,
independently replayed scientific-error disposition. Records with no
authenticatable scientific assertion require a separate reviewed
metadata/source-integrity disposition; zero unresolved records is mandatory.
Native-profile reproduction never implies exact category mapping. The product
itself still contains every category exactly once under the declared exact
equivalence, while external exact mappings and compatibility-fiber coverage
are reported separately. The complete empty-state build and union validation
must then be repeated. A discovery artifact may close before genesis, and
genesis work may proceed alongside
discovery, but neither one alone activates the Stage-I theory product. A commit
or push is a development checkpoint, not product activation. The ordered
boundary is fixed by
[ADR 0030](decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md)
and the final-union proposition by
[ADR 0031](decisions/0031-native-profile-external-record-reproduction-and-union-closure.md).

The [MC-1 through MC-6 pre-implementation science-first
audit](reports/mc1-mc6-science-first-goal-alignment-audit-2026-07-28.md)
identified that a binary “exact category mapping or external error” rule was
invalid for a genuinely underdetermining but correct record. ADR 0031 resolves
that design blocker through native-profile record reproduction while retaining
complete exact product witnesses, strict dossier rules, separate exact mapping,
and zero unresolved records. Its schemas, adapters, campaigns, and evidence
remain product-activation blockers until implemented and audited.

To avoid overloading the historical stage numbering, this repository calls
the nearer target the **current discovery milestone**; the broader **Stage I**
label continues to mean the narrow-TQFT program containing Track T and Track R.
The long-term program still expands toward all categories that can be reached
with constructive coverage, but it claims only the windows and family
manifests whose boundaries have actually been proved.

An exhaustive high-rank or high-multiplicity table is **not** a prerequisite
for this first-discovery milestone. Track-T DONE and database genesis still
require the stronger global finite-window/family covers, exhaustive
equivalence quotients, complete native-profile three-source record-union
disposition, every separately claimed exact external category mapping, and
clean-room replay stated above. Nothing was waived: open work is classified below by the first
claim it can block, and candidate-specific capability gaps become hard blockers
as soon as a candidate touches them.

Likewise, an already implemented capability that proves more than the current
milestone is retained. Its stronger proposition, assurance level, generality
boundary, future census/genesis consumer, and regression evidence must be
audited; being off the immediate critical path is not a deletion or
specialization license.

**Stage-I breadth stop rule:** exactness and completeness are non-negotiable
inside a released claim, but breadth is expanded during this target only when
needed to close (a) a record in the frozen external union, (b) an explicitly
released category-window or symmetry-family manifest, or (c) the declared
profile, exact equivalence, or novelty proof of the certified discovery.
Interesting higher ranks, multiplicities, families, profiles, or realization
questions outside those obligations are successor work. A finite bound must
remain explicit, versioned, replayable, and relaxable; the ban on hidden or
permanent truncation does not require an unbounded Stage-I manifest and never
authorizes a universal census claim.

The implementation-level review and the frozen Stage-1 theory todo are in
[the Stage-1 theory capability-boundary audit](reports/stage1-theory-capability-boundary-audit-2026-07-27.md).

**Scope precision — NOT "UMTC only":** the catalogue's territory is the FULL type lattice —
fusion (no braiding) → braided → {symmetric | premodular | modular} × {unitary | non-unitary},
with pivotal/spherical and balanced/ribbon refinements represented as data-bearing children,
plus balanced-nonribbon children and the NOCAT theorems (rings admitting no categorification). UMTC is
the DEEPEST RUNG, not the scope; the classifier semantics (ADR 0011: every self-consistent
object classified, DISPROVED = inconsistent only) is what makes this a classification catalogue
rather than a UMTC checker. Excluded from Stage I (Stage-II extension material):
fermionic, non-semisimple, higher dimensions.

| Phase | Content | Design anchors | Status |
|---|---|---|---|
| I.a | verifier build & hardening (checker ladder → classifier) | ADR 0009, 0011, 0012; `prototype/jl/src/Verify.jl` | ✅ |
| I.b | verifier validation vs external answer keys (source-local enumeration, native-profile reproduction, exact mapping where proved, pre-genesis route qualification, one-by-one post-freeze report) | `docs/reports/verifier-validation-report.md` + `validation-campaign-record.md`; signature ledger; `sources/manifest.json`; ADR 0030/0031 | 🔄 the 2026-07-20 snapshot remains valuable historical calibration (closed loop C 120/120; 3 external mismatch candidates + 1 verifier false-negative), but its 110/564 “union” count was a rank-plus-T-fingerprint join, not object-level entity resolution, and none of the historical external-error labels is grandfathered under `external-error-dossier@v2`. The current v3 source manifest binds independently replayed source-local universes for AnyonWiki (5,393 items, 2,745 records, terminal exact-rank/fusion-tensor source adaptation), Gannon--Hoehn--Yamauchi (2,038 items, 677 records, 655 exact necessary-invariant adaptations plus 21 field-absent and one parse-conflict residual), and Kac query v2 (426 explicit points: 130 full-fusion and 296 metadata profiles, all retained and adapted at their available exact-invariant depth). AnyonWiki's frozen commit was authenticated against the official online ref at the recorded observation, and GHY is a complete listing-defined HTTPS capture rather than the old 477-record partial mirror. This does not close source correctness, the 22 GHY mapping/adjudication residuals, exact Kac `S` reconstruction, legacy-consumer migration, native-profile product reproduction, any stronger exact category mappings or cross-source joins, product comparison, pre-genesis exactly-once solver/verifier route qualification, or v2 re-adjudication of historical mismatches. `KacReference@v0` and the old 168-point capture remain historical. Pre-genesis qualification is mandatory but I.b closes only with the post-blind one-by-one union report at #45. |
| I.c | solver: partial data → certified completion proposals (propose/verify) | ADR 0006; `Solve.jl` (pentagon + triang.lib fallback, exact general-field hexagon, R4 slice certificates) | ✅ per-solution propose/verify in the mult-free window. Hexagon coefficients use a small-cyclotomic performance route with an exact embedded primitive-field fallback, so the conductor ceiling is not a capability boundary. Remaining walls include deep-real recognition ×36 cats and stdfglm-timeout rings. Presolve-localized positive R4 is replayable, but this does **not** claim the general lower-stratum chart cover, which remains I.f |
| I.d | autonomous production machinery | `docs/design/ring-pipeline.md`; `docs/design/agent-system.md`; `docs/design/agentic-theory-control-and-proposal-experiments.md` | ✅ #44 closed the scientific campaign machinery: all intake lanes, v2 ingest, inline certificates/witnesses, a snapshot-isolated driver with disable-able operational watchdogs, durable evidence, honest TIMEOUT, and the deterministic agent execution/adjudication kernel. `T-ASYS4` increment 4 closed current-summary wave state, bounded diagnostic routing, wall-bound advisory algorithm proposals, the exact knife twin gate, and local-only machine-attested harvest commits. `T-MAIN-AGENT` then landed `main-agent-action@v1`: a tool-free main agent selects one content-bound eligible action; the kernel rechecks ledger/ruleset/coverage state, exact registered capabilities, campaign snapshot, source firewall, item/manifest accounting and current-summary identity before the original per-kind executor/adjudicator runs. Invalid, stale, unavailable or timed-out control falls back to fresh FIFO without consuming a scientific-task attempt. Session delegation is exactly one level to the pre-registered profile; the action cannot create commands, capabilities, verdicts, writers or rule changes. The historical “46/46” S/T calibration checked only the first S block of each successfully parsed S-bearing ring and did not fail on source parse errors; it remains calibration history and the pinned every-block rerun belongs to #45 |
| I.e | own both production first quantifiers: category-coordinate L0 global finite-window enumeration plus symmetry-coordinate family-parameter construction; evaluate heuristic AI proposal without assigning it completeness | `docs/design/ring-enumerator.md`; `docs/design/symmetry-native-proposal-lane.md`; `docs/design/agentic-theory-control-and-proposal-experiments.md`; ADR 0007/0008/0019 | 🔄 The category-coordinate quantifier releases exactly the multiplicity-free rank-1--7 based-ring window (1/2/4/10/16/39/43, 115 total), not categorifications, larger multiplicity, unlisted ranks, or an absolute census. The symmetry coordinate has complete exact A1 levels 1--4 plus independent formula/general-verifier, C6, SP2, and independent-C7 evidence, including the unique level-1 cross-coordinate category identity. Those four A1 members compose with two factorized category-coordinate siblings into one exact six-member authority-free qualification, portable package, common-writer traversal, and ADR-0050 two-clean P0/P1/P2 plus independently validated P3 mechanics. The exact-`785b4611` pointed-`V4` campaign is terminal and deeply publicly reopened: its selected 32 labelled complete presentations partition into ten exact SP2 classes of sizes 1/3/3/6/3/3/3/6/1/3, with 22 duplicate presentations and zero unresolved. This is selected-stratum calibration, not ten new categories, a global family quotient/census, external novelty, or lifecycle authority. Released category/construction identity and admission, multiplicity-above-one quantifiers, broader family manifests, edge adequacy, trust, activation, census, novelty, and product authority remain open. Expansion is claim-selected rather than an automatic Stage-I blocker. Both scientific coordinates remain mandatory; deterministic, LLM, literature-informed, GAP-backed, and human proposal methods remain orthogonal and receive no completeness by origin. Kac remains validation-only. |
| I.f | constructive completeness at every middle quantifier + grade self-description | hexagon completeness certificate; R4 stratification; replayable witnesses; ADR 0017/0018; accepted ADR 0020/0021/0022/0023; `docs/design/categorical-refinement-profiles.md`; `kb/registry/profiles.json` | 🔄 C4 computation is retained as candidate evidence, but NOCAT authority is reopened. The frozen campaign produced 18 producer-declared `EMPTY` artifacts and six exact positive invalidations; the 18 compact grades bind envelopes and hashes, not consumer-side certificate-content replay, so they are `UNDER_REVIEW`, cannot mint NOCAT spines, and require a content-replaying adapter, fresh whole-set run, and successor-profile remint. The historical 8 GiB stop and same-snapshot 10 GiB resume remain useful operational evidence, not a scientific threshold or current theorem admission. The deterministic full-ideal child atlas now replays every determinant-localized leaf, cover exhaustion, terminal exact F checks, and explicit Aut(N)-then-Gauge membership edges; a constructed exact ideal supplies the surviving-child regression because the current corpus has no natural survivor. Zero-dimensional multiplicity is now removed by an exact characteristic-zero trace-form replay rather than an admitted radical-engine count, and the strict joint `(F,R)` quotient emits/replays every class×automorphism membership edge. The exact Laurent-character hexagon route has closed all 18 historical raw-count timeouts in a commit-bound whole-set audit: seven Smith-index systems contain 3,153 raw braidings in total and eleven character-relation systems are empty; every parent and witness rechecked independently. The first positive-strata replacement attempt exposed an emitter regression after exact bounded membership had already been proved: a redundant target lift discarded available provenance. Complete tracked-basis extraction repaired that wall, but the next pressure run caught an overbroad tracked route on `FR_3_1_0_3` at more than 24 GB and worse wall time. The corrected router retains complete tracked and quotient-support exact paths and admits finite-field-proposed support only after fresh `QQ` membership, exact full-width identity reconstruction and independent replay. A same-machine A/B rejected using that compaction on wider inputs because its small memory reduction cost substantial time. The frozen `ddaf40d` no-watchdog campaign then certified all 23 active targets under one proposition; a fresh process replayed all 21 referenced complete-list-bound witnesses, and the whole-set validator confirmed exact target, witness, replay, source and snapshot partitions before the single writer replaced the fixture. Five W1 main-slice targets remain explicitly unresolved, and the fixture expressly records that the three-database external union was not evaluated. Exact pivotal/spherical and balancing/ribbon proposal checkers now reconstruct complete operator blocks, enumerate every raw scalar child through exact Smith data, independently replay the solution count, and pass a multiplicity-free parent-stabilizer quotient mini-trial; the `V4` control proves that quotienting by all ring automorphisms would over-identify children. An exact compatible-unitary metric checker now verifies every positive Gram block and all induced F/R isometries, including a genuine `N^{3,3}_3=2` Rep(A4) witness and non-unit-modulus gauge covariance. The gauge test exposed and corrected the only matrix R convention consistent with accepted `equivalence@v1`: source-basis rows, target-basis columns, and `R'=U_ab R U_ba^-1`. The independent finite-group writer now also constructs the complete braided `Rep(A4)` F/R control from intertwiners and the symmetric flip; both exact matrix hexagons pass under v2, v3, and a non-diagonal joint gauge. The proposal-only scalar parent, child, lineage, quotient, and completeness artifact is now locally closed, including exact parent binding; complete compatible-metric existence, independent mathematical replay, profile release, product wiring, and the nonabelian multiplicity `equivalence@v2` quotient remain product-activation gaps under accepted ADR 0022. ADR 0020, ADR 0021, and the amended ADR 0022 and ADR 0023 designs were accepted prospectively on 2026-07-27; product activation for the latter two remains deferred. Candidate receipt-consuming scalar terminal-pair accounting and exhaustive joint F/R quotient replay now pass rank-one, `Vec(S_3)`, and complete `Vec(Z_2)` controls. The remaining braided-parent release work is the governed N-only whole-set campaign applying those mechanisms with exact-field witness replay, corrected R-spine minting, immutable rules, and product integration. The historical joint-spine R character had the wrong relative sign: 199 R-spines are quarantined and must be reminted under `equivalence@v1-joint-fr-gauge@2`; 98 F-spines are unaffected. The identity audit additionally found both short `SP-`/`EV-` digests and presentation-order-dependent sparse-N hashing. Existing ADR 0023 staging has cross-language canonical N/full-ID controls and a current-repository 1,953-item migration gate. Isolated successor primitives close the canonical saturated gauge lattice, exact R-to-F parent envelope, and event-v3 subject/evidence replay locally. A nineteen-entry content-bound proposal registry, including scalar child, lineage and refinement-completeness identities, plus a normalized immutable OR/PV/MB/RL/RC/SR layer, and proposal-only all-root mechanism now close exact edge endpoints, lossless category/symmetry origin coexistence, typed exclusive-claim conflicts, and append-only record supersession locally. Registry/profile release, product persistence, a released manifest over the real authoritative roots, real dispositions, independent remint, and production wiring remain open. The v1 KB is unchanged, item-specific remint evidence is absent, and the boundary remains open |
| I.g | multiplicity capability (spec@v2, equivalence@v2, finite-window first quantifier) | ADR 0018; `docs/design/multiplicity.md` (D3.1-D3.6); `docs/reports/multiplicity-d3.4-quotient-route-audit-2026-07-27.md` | ⏳ (#49). The first public product intends a finite multiplicity window, so the subset required by that frozen window is genesis-blocking; matrix local validity, candidate-pair equivalence, global quotient, matrix solving, and multiplicity L0 are separate claim gates rather than universal scalar-discovery prerequisites. `spec@v2`, exact matrix pentagon/hexagon checking, and an independently constructed braided `Rep(A4)` F/R control with `N^{3,3}_3=2` have landed; scalar embedding, v2/v3 identity, non-diagonal joint F/R gauge covariance, completeness, and equation mutations are tested. A strict-unit matrix fusion-scheme constructor with no configured truncation now rebuilds every F coordinate, pentagon equation, associator-inverse equation and rigidity-bubble localization for fixed proved, host-addressable `N`; all 1,461 retained Rep(A4) generators vanish exactly at the independent parent. A proposal-only common-source artifact embeds all 249 coordinates, all equations, all 19 product-`GL` factors and all 48 path blocks; fresh Julia regeneration and an independent pure-Python reconstruction agree exactly. It explicitly verifies no quotient-theorem hypothesis, lacks the strict-unit-to-full-`G` theorem bridge, and neither solves the scheme nor computes its quotient. An unaddressable input produces a nonterminal capability residual before construction rather than being clipped or mathematically rejected. A proposal-only exact parent-witness replayer proves supplied positive `Aut(N)`-then-`prod GL(N)` orbit memberships; Rep(A4) tests combine its nontrivial ring automorphism with a non-diagonal `GL(2)` change. It does not decide nonmembership. D3.4's theorem semantics are fixed to the exact geometric quotient. The ring-specific Rep(A4) support mini-trial now has a deterministic machine-readable proposal certificate: it pins the classification and invariant theorems, reconstructs all ring hypotheses and both based-ring automorphisms, embeds both selector-free exact-root `spec@v3` parents, replays their canonical indicators, and rejects eleven one-fault mutations. This gives proposal-level exactly-once support for this named ring only; the artifact remains rule-gated and explicitly does not release general `equivalence@v2`, a general product-`GL` quotient, or a matrix solver. Both previously explicit external multiplicity residuals have independent exact N-level determinations with maximum two, but the first 3,848-record preflight is unresolved: 116 in-window compatible-N fibres and 22 rank memberships remain open, so `m_external` is null and two is only an observed subset maximum. The complete pinned census must determine `m_external` for the rank-at-most-6 slice before the first window freezes; afterward the project deliberately expands beyond it, with no permanent finite multiplicity ceiling. A proposal-only exact candidate-pair orbit decision has landed (`docs/design/equivalence-v2-candidate-pair-decision.md`, `prototype/jl/src/MatrixEquivalence.jl`): for two profile-proved matrix parents it exhausts the unit-fixing based-ring isomorphisms and decides each through the full-gauge determinant-inverted polynomial system — `EQUIVALENT` only via an extracted witness replayed by the landed independent checker, `DISTINCT` only via per-isomorphism unit-ideal cofactor identities replayed engine-free, every miss nonterminal. The Rep(A4) self-pair (nontrivial automorphism plus non-diagonal `GL(2)` gauge) replays `EQUIVALENT` at both profiles and the two Rep(A4)-ring parents replay `DISTINCT` in agreement with the pinned two-class certificate; pointed controls agree with released scalar `equivalence@v1`. It releases no rule and adds no quotient, census, or exactly-once authority. General matrix F/R solving, rule-gated `equivalence@v2` release, the global product-`GL` quotient, child-quotient extension, and multiplicity L0 remain open |
| I.h | genesis: historical debug archive plus an independently generated product DB | ADR 0003, 0014, 0015, 0016 D7, 0030, 0031; `docs/design/characterization-and-construction-lineage.md` | ⏳ after I.e–I.g, `T-EXT-QUAL`, and #45. Before genesis, `T-KB-CHAR` must split intrinsic R5 claims, refinement-dependent facts, presentation-derived quantities, construction lineage, and external-source family matches; the current opaque fields and 69 GH-derived debug tags cannot be copied into the blind product. Every legacy identity and semantic occurrence must be dispositioned without erasure, but product rows are generated from an empty state rather than migrated answers. Native-profile external reproduction and exact category mapping remain separate annex claims; product categories remain exactly once under the released equivalence. The layered license decision executes at its triggers |
| I.i | Lean E4 expansion (today: based-ring rung only) | the grade-elevation axis | ⏳ **does NOT block genesis (ruling 2026-07-20)**: entries ship at E2/E3 and upgrade as Lean coverage grows; the DB is versioned ("max grade = released rule-set coverage") |

**I.g authority correction (2026-08-05):** the table row's phrase
"decides each" describes the exact proposition and its proof-carrying terminal
branches, not a total algorithm. The bounded positive witness proposer may
return `INDETERMINATE`, and the negative cofactor replay is independent of the
Gröbner engine but still uses the same audited proposition compiler. Therefore
general pair-decision closure, an implementation-independent negative compiler,
rule release, and every global quotient or census claim remain open. Persisted
exact result replay is now implemented at authority-free candidate scope as
recorded below; its CLI tests supply fresh-process separation, while its
receipt does not attest process history or producer independence. Every
valid-profile result with readable inputs
now binds the exact candidate/reference bytes before computation and rechecks them afterward;
production callers must supply content-addressed immutable paths, and the core
does not write a temporary copy per pair.

**I.g dual-label-basis correction (2026-08-05):** the proposal successor no
longer treats object names as a scientific boundary. It validates one complete
unit-fixing map from the candidate target basis to the reference source basis,
transports every F/R object label, and replays the full target-indexed matrix
gauge. Multiplicity indices remain Hom-basis coordinates. Both positive
witnesses and negative unit-ideal certificates pass cross-basis controls, but
the procedure remains partial, proposal-only, and without quotient, census,
rule-release, writer, or product authority.

**I.g persisted-pair replay checkpoint (2026-08-05):** an authority-free
candidate now replays one serialized terminal matrix-pair result from exact
bound candidate/reference/result bytes. It re-proves both requested parent
profiles, separately exhausts unit-fixing based-ring maps, replays positive
dual-label witnesses, and accepts a negative only from no ring map or one exact
unit-ideal identity per exhausted map. The 127-assertion fresh-process CLI
battery includes equal-rank `Vec(Z4)`/`Vec(V4)` exhaustion and complete
two-map `Z3` certificate accounting. This closes persisted exact replay only.
The unit-ideal proposition compiler and parent loader are still shared with the
producer; the receipt does not attest process history or producer provenance.
An independently implemented negative compiler, human rule release, the
global product-GL quotient, census, writer, and product authority remain open,
and the released adapter continues to fail closed on matrix pairs.

**CR-1 status correction (2026-08-03):** the time-sensitive I.e wording that
still lists RuntimeContract remint, the real A1 successor vertical, or final
frozen-byte differential as open is historical.  Those items are complete at
candidate-evidence scope, including the no-timeout actual-old/current
differential.  A standalone Julia implementation has now also replayed the
complete old compact archive and 6,942,387,135-byte oracle under a scoped
content-bound receipt.  Its successor independently validates all remaining
fixed profiles and has now published content-bound current-A1 and
representative ordinary-scalar route receipts.  The old/current/scalar
evidence set mechanically exercises every one of the 30 fixed registry
profiles.  Released component/runtime/environment authority, successor
admission/current-view and category identity, the common guarded-writer
integration, and human immutable activation remain open.  The detailed
current checkpoint and execution reports below are authoritative for this
boundary.

**I.f successor-Atlas checkpoint (2026-07-28):** proposal-only executable
MC-1--MC-3 subject/profile/core-data semantics and the MC-4 CK/CL/AS/AT/ER/AB
record mechanism now checks shaped proposal-callback ancestry verdicts, the
dual-parent ribbon path, the same-ribbon-child UMTC identity join, and
open-world outcome separation. Over a supplied proposal record set it retains
equal-value records and reports unequal exclusive-value conflict candidates;
only guarded admission plus current-validity receipts can make these product
scientific conflicts.
Evidence replay binds the complete CK/value and exact premise semantics without
recursively copying premise evidence histories; each supplied complete premise
record and its evidence are still resolved and replayed through proposal
callbacks. Each v2 CL/AS/AT record binds one proposal-only AB v1. The AB binds
the exact record assertion and outcome to one self-contained complete
proof-artifact package, freshly replays its exact bytes, requires an
evidence/replay bijection, and checks layout-neutral support accounting. It
does not establish expected-run output completeness or admission. A successor
identity overlay preserves the immutable proposal-4 base. Subject/artifact
proposal v10 now declares N/F/R/refinement types plus
exact endpoint/common-parent/metric same-child relations and implements ADR
0032's local-to-effective role compilation. Required roles need one or more
validated instances without an arbitrary upper bound; distinct supplied
instances are retained; witness parents and connected extras cannot replace
coordinate anchors; and a positive UMTC's explicit effective closure contains
both balanced coordinates and the compatible-unitary metric without imposing
that witness on a proved negative. The proposal CL mechanism now resolves each
registered artifact identity, invokes the profile and subject/relation
callbacks, requires complete value-applicable role coverage, retains all
distinct alternatives, and rejects duplicates, substitutions, wrong subjects,
and disconnected extras. It also distinguishes conjunction polarity: all
same-subject conjuncts must be proved true for a positive UMTC, while one or
more supplied conjuncts must each be proved false for a negative UMTC.
Released content-bound artifact and relation validators do not yet exist. A real scalar fixture structurally remints exact
spherical/ribbon wrappers and both ribbon parents without independently
recomputing F/R coherence. Canonical DAG packing uses an unambiguous tagged
wire format, separately accounts roots and every reachable CL/AS/AT, and
rejects noncanonical or unreachable nodes without changing logical IDs. It
cannot prove that a caller supplied the complete expected run output. The
proposal state layer now adds exact validation-suite, admission-receipt,
monotone closed admission-manifest, dependency-impact, validity-event,
lifecycle-event, and current-state-fold identities. A receipt, not event
absence, supplies the validity baseline. Manifest lineage cannot remove prior
receipts; state transitions reject no-ops and sibling heads; and every current
fold recomputes complete transitive impact against its exact manifest so new
dependents cannot escape an older invalidation. Lifecycle retraction,
operational outcomes, and nominal supersession have no implicit validity
effect. The post-admission proposal now independently replays both an exact
expected root set and complete logical CL/AS/AT closure, then compares both
against a freshly unpacked bundle. Availability and current-policy coverage
use separate scope-specific predecessor chains: absence of an event means
`NOT_ESTABLISHED`, no-op/sibling histories reject, and neither gate changes
scientific validity. Availability covers every admitted historical record and
its complete resource closure. Current policy fixes a complete object-scoped
required/optional claim-key partition, retains all active effectively valid
records—including unequal values—and requires each to pass coverage. A
separate typed conflict fold retains all equal-value proofs and blocks unequal
exclusive values without altering validity. Complete proposal assembled
revisions now cross-check every admitted CL and in-scope AS/AT key against
policy scope, require the policy current set to equal the full ACTIVE/
effectively-VALID state set, and bind normalized-edge history, all gates,
expected receipts, artifacts, and revision lineage. An independently replayed
spine-scope manifest plus a nonmutating writer guard proves exactly one active
assembled head per expected spine. All of this carries no product authority.
MC-5 now additionally has an exact proposal edge-profile registry and MC-4
adapters in which the edge key is the claim subject, the positive role-typed
result is the claim value, and the CL remains the edge-record identity. A real
A1 level-1 construction control binds fresh complete `N/F/R`, independent
formula reconstruction, the general verifier, and ordinary exact identity.
Structural controls cover construction, reverse, Deligne-product, and external
mapping semantics without granting their callbacks release authority. The
implementation audit found that per-spine folds cannot soundly detect two
unequal alleged outputs under one edge key. ADR 0033 therefore adds one
independently replayed finite selected-run scope, global conflict-free catalog
revision, disjoint product/validation-annex projections, exact historical
revision-context replay, and a nonmutating one-global-head writer. Every
selected edge key has an exact CL/AS/AT disposition, but this selected-run
closure is not a universal relation census.
MC-6 now reuses ADR 0023's all-root universe in a proposal-only occurrence-
disposition and query layer. Identity and semantic occurrences are classified
independently, separately dispositioned, and covered exactly once; a terminal
current/regenerated/reminted/annex label requires an exact successor reference
without granting that successor current authority. A separately replayed
record scope produces mutually scoped current, history, nonterminal, and annex
views, and explicit finite-domain counts keep proved true, proved false,
unknown, and conflict separate. Synthetic omission, duplicate, cross-kind,
source-leakage, cross-view, and undeclared-denominator controls pass. No real
legacy root has been dispositioned and no proposal artifact is released or
citable. A content-bound proposal registry now prevents runtime callers from
inventing classifier, disposition, view-routing, public-record/scope, or count
semantics. Its callbacks remain proposal implementations: released exact
domain-membership, claim-state, and supporting-record correspondence are still
required before any count is scientific evidence.
The first release-readiness increment now adds a release-candidate validator-
component registry for the fourteen roles in the MC-4 claim-validation suite.
It fixes the role-to-entrypoint mapping, recursively accounts for every local
Python import, binds the registered data/schema dependencies and exact pinned
requirements, and persists only repository-relative paths. Four existing
deterministic registry validators are bound; ten artifact, evidence,
proposition, record, assurance, and admission roles remain explicitly open.
Fresh-process execution, live runtime attestation, independent replay,
completion of those roles, and human rule-evolution review remain blockers;
the candidate refuses released use and has no product authority. The
[release-readiness audit](reports/atlas-release-readiness-dependency-audit-2026-07-29.md)
finds that the next rule decision is the exact primary-artifact envelope. The
first draft of
[ADR 0034](decisions/0034-exact-primary-artifact-envelopes-and-validator-boundaries.md)
was returned by its
[science-first boundary audit](reports/adr-0034-science-first-boundary-audit-2026-07-29.md).
Human review accepted the revised prospective design on 2026-07-29 without
releasing runtime authority. It separates blob, decoded logical presentation,
profile validity, and semantic category identity; closes the complete matrix/
refinement and external-source semantics; and replaces ambiguous “full ideal”
wording by complete polynomial-problem plus claim-bearing certificate
retention. Implementation is ordered as vertical `N`, `F`, `R`, and refinement
artifact/proposition slices, not as unvalidated artifact formats followed
later by mathematics.
The first proposal-only `N` slice now separates canonical physical bytes,
complete ordered logical coordinates, exact based-ring validity, and the
post-validity canonical based-ring subject. Dense/sparse decoding is lossless;
the sparse zero rule, coordinate order, convention, and arbitrary-precision
integer language are explicit. Ordinary and independently written dense exact
replays must agree, with noncommutative, huge-coefficient, mutation, and small
exhaustive differential controls. Four content-bound N-scoped callables are
registered as partial candidates, but their global suite roles remain open
because successor claim-runtime adapters, cross-language replay, other
profiles, real dispositions, and immutable release are absent. This is not a
claim, migration, writer, product, or genesis release.
The proposal-only `F` local-validity slice now likewise separates physical
bytes, complete parent-bound associator matrices, and the fusion-category
proposition. Its logical universe covers scalar and genuine-multiplicity data,
binds ordered Hom-space bases and full matrix conventions, and permits compact
storage to omit only mechanically reconstructed strict-unit entries. The
ordinary matrix verifier and a separately implemented exact replay must agree;
rank-one, indexed-root `Z3`, gauge-coboundary, malformed, singular/pentagon,
and `Rep(A4)` `N^{3,3}_3=2` controls exercise the boundary. Three F-scoped
local-validity callables are content-bound as partial candidates. A successor
now also binds the claim-required multiplicity-free scalar subject resolver:
it accepts only a replayed positive complete F proposition, rechecks the
N-derived scalar universe and fusion axioms, computes the canonical
`Aut(N)`-by-saturated-character-lattice signature, reuses the existing full
`SP2` profile, and independently remints the exact identity envelope and
based-ring parent in Python. Dense/compact, gauge, relabel/order,
inequivalent-`Z3`-cocycle, empty-coordinate, and real rank-six zero-support
controls pass. This candidate is not released and its Python replay is not a
second mathematical derivation of the orbit signature. General matrix
`equivalence@v2`, independent scalar identity release replay, and all global
solution/census claims remain open. The complete exact `R` local-validity
slice is now also implemented: dense and strict-unit encodings reconstruct one
F-parent-bound logical braiding function, and ordinary plus separately written
exact replays check every R block and both hexagons. Exact-root semion,
asymmetric scalar gauge, rank-one, invalid complete tables, noncommutative
`Vec(S3)`, and non-diagonal GL(2)-gauged `Rep(A4)` controls pass. This mints no
braided semantic identity by itself and computes no modularity, ribbon child,
global braiding enumeration, or quotient. A scope-limited successor now
closes the orbit identity of one proved-valid multiplicity-free scalar `(F,R)`
presentation under the existing exact `Aut(N)`-by-joint-gauge profile. It
uses the complete concatenated character matrix, independently reconstructs
its canonical saturated lattice in Python, and passes semion/anti-semion,
asymmetric gauge, relabel/order, rank-one, matrix-fail-closure, and
global-claim mutation controls. This is not solution-family exhaustion or an
exhaustive joint quotient. Candidate scalar positive/empty R-family C8, joint
F/R quotient, and all-F terminal accounting are now implemented separately;
they gain authority only for an explicitly supplied finite-domain claim. The
ordered continuation is the governed whole-set use of those receipts where a
census/genesis claim requires it, the remaining refinement/compatible-
unitarity release work, and the independent runtime/admission boundary;
general matrix equivalence continues on its own required lane. The first such refinement slice now
separates dense exact pivotal bytes, the complete `F`-parent-bound pivotal
presentation, and one child's local pivotal-validity proposition with a
separate spherical classification. It replays every matrix pivotal-operator
block and retains a valid non-spherical `Z3` child; `Z2` and genuine
multiplicity `Rep(A4)` controls also pass. The local slice itself supplies no
semantic child identity or enumeration. A separate scope-limited successor
now identifies one proved-valid multiplicity-free scalar pivotal child under
the exact stabilizer of its complete F parent. Rank-one, `Z2`, non-real `Z3`,
and matrix-fail-closure controls pass; the nontrivial `V4` cocycle gives the
required `[1,1,2]` child partition with six ring automorphisms and thereby
rejects an `Aut(N)` over-quotient. This is not all-child enumeration or
quotient completeness. A science-first call audit now removes only duplicate
execution within one top-level transaction: a private nonserializable context
binds complete canonical proposition bytes, while every child-local pivotal
check and scalar identity kernel still runs once and the registered public
component retains its full replay path. The controlled two-child `Z2` chain
changed from `5 / 4 / 2` to `1 / 2 / 2` F-local, pivotal-local, and identity-
kernel executions; this is diagnostic evidence, not a resource gate. See the
[transaction-local reuse audit](reports/pivotal-transaction-validation-reuse-audit-2026-07-29.md).
The next exact local slice now binds dense complete twist bytes to one exact
positive `R` proposition, checks every double-braiding block, retains balanced
non-ribbon children, derives the convention-locked Drinfeld pivotal
coordinates, and binds the resulting complete pivotal artifact and its local
validity proposition. Semion, non-ribbon `Z3`, invalid-twist, and genuine-
multiplicity `Rep(A4)` controls pass. It mints no balanced/ribbon semantic
child and invokes no global Smith enumeration; see the
[balanced local-validity audit](reports/balanced-local-validity-and-registry-loading-audit-2026-07-29.md).
A separate scalar successor now identifies one proved-valid balanced child
under its exact braided-parent stabilizer, its verifier-derived pivotal child
under the fusion-parent stabilizer, and their Drinfeld lineage. Ribbon and
non-ribbon `Z3` inputs reproduce the exact identities in the persisted global
bundle; a strict `V4` control separates the six fusion and two braided
stabilizers and the size-two balanced from size-three pivotal orbit. This is a
single-child identity path, not global refinement completeness. The component
registry closes only the scope-limited subject role: the claim-runtime
additional-artifact relation validator has a different endpoint-verdict
signature and remains open. See the
[balanced scalar subject and lineage audit](reports/balanced-scalar-subject-and-lineage-audit-2026-07-29.md).
Independent balanced mathematical replay, global refinement completeness,
general matrix equivalence, and release remain open. A subsequent
proposal-only scalar compatible-unitarity slice now binds one complete exact
Gram artifact to one proved balanced presentation and its existing exact
ribbon-v2 child. It separates positive same-child proof, theorem-level
nonpositive/nonreal dimension obstruction, and rejected-candidate
`UNRESOLVED`; a non-unit-modulus `Z3` gauge passes. It neither searches all
metrics nor supplies matrix child identity, global child/metric census,
independent replay, relation-validator, admission, or product authority. See
the [compatible-unitarity boundary audit](reports/compatible-unitarity-content-boundary-audit-2026-07-29.md).
Released content-bound
primary-artifact, assurance, locator/parser/replayer, proposition, admission,
state, availability, policy-coverage, expected-run, conflict, assembly, and
release-scope validators, the actual guarded product writer,
the complete lossless operational-outcome mapping, released mathematical edge
validators and catalog writers, MC-6 real-root dispositions/remint and released
views plus a content-bound public-count domain/state/support validator remain open
before genesis.
The human-reviewed ribbon identity decision is now closed: the proposal-v2
subject key contains the exact balanced child and exact induced spherical
child, while convention-locked Drinfeld lineage is a separate mandatory exact
relation/admission premise for every mint and replay. The superseded,
unreleased v1 key can only be reminted after its balanced, spherical, and
lineage references all match the validated artifact; it is not a current
registry profile. Neither v1 nor v2 has product authority.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
An additive nonrecursive exact-JSON byte iterator now matches the existing
canonicalizer on fixed vectors and handles depth beyond Python's recursion
limit; 500 deterministic randomized differential controls also agree, but the
iterator remains a proposal oracle companion pending independent cross-language
vectors. Routine bundle validation has
not switched to the future rope/streaming path and no resource budget enters
scientific admissibility. Before release, the frozen full-scale bundle must be
validated feasibly with complete exact-byte semantics, but no particular
streaming or materialized representation is mandated.

**I.f ADR 0022 acceptance boundary (2026-07-27):** the amended scientific
design is accepted, while the proposal checkers remain parent/refinement
evidence only. Product release additionally requires every
balanced child to persistently bind its Drinfeld-induced pivotal child, with
ribbon duality agreeing with induced sphericality and the complete
braided-to-fusion stabilizer map replayed. The in-memory
`egno-8.30__bartlett-pairing-fair__source-row-r@v1` reconstruction now derives
and rechecks the exact induced coordinates. Separate scalar proposal
primitives now replay the complete stabilizer inclusion, every raw-child
action square, and orbit descent; the strict-inclusion pointed `V4` control
maps three balanced orbits to two pivotal orbits. Certified scalar quotients
derive the complete F/R coordinate universe from `N` and reject partial-key
propositions. The Gram predicate proves parent
unitarizability, not arbitrary-child compatibility; the local
positive-dimension theorem application now identifies the compatible child
for a supplied proved metric, and symmetric `Rep(Z2)` retains both ribbon
twists while rejecting compatibility of the negative-dimension child.
Proposal-only scalar parent, child, lineage, quotient, and completeness
identities are now persistent and freshly regenerated from the embedded exact
parent. Independent Python validation closes the persistence/reference
boundary but does not independently derive the categorical mathematics.
Released theorem evidence, a genuinely independent mathematical replay, the
direct atomic child witness, and complete metric-existence semantics remain
required.

The L0 path provides canonical immutable subtree artifacts, lossless resume,
accepted-leaf digests, exact prefix-cover reconstruction, fresh replay, and an
explicit cross-rank release manifest/validator for multiplicity-free ranks
1--7. The persisted empty-prefix defect that broke rank-one replay in a fresh
process is fixed and regression-tested. These remain local implementation
controls until the clean frozen-snapshot campaign supplies every rank member
and the cross-rank release artifact.

**I.g Rep(A4)-ring correction (2026-07-27):** the D3.4 control
locus cannot be represented by the ordinary `Rep(A4)` orbit alone.
Etingof--Gelaki--Ostrik's `n=3` classification gives two monoidal
categorifications. The second, nontrivial invariant-`V4`-cocycle parent is now
constructed exactly, passes the matrix pentagon, and is separated from
ordinary `Rep(A4)` by both its nontrivial cohomology restriction and the
opposite exact indicator of the unique dimension-three object. The ring
hypotheses and its complete two-element based-ring automorphism group are
replayed. A deterministic proposal certificate now binds the pinned theorems,
both exact-root parents, canonical indicators, cohomology identities,
automorphism census and exactly-once accounting; an independent exact replayer
rejects eleven targeted mutations. It is deliberately marked
`PROPOSAL_ONLY_RULE_GATE_REQUIRED`: the general product-`GL` quotient, child
extension, matrix solver and released `equivalence@v2` remain open, so this
closes only the named-ring support mini-trial and does not close I.g.

**I.f coefficient-field update (2026-07-27; execution checkpoint 2026-08-01):** scalar
multiplicity-free hexagons now have a general exact embedded primitive-field
fallback. The finite cyclotomic conductor ceiling is a performance route, not
a capability window, and witness replay reconstructs the declared field
without consulting that ceiling. Candidate terminal-pair accounting and exact
joint quotient replay now consume proved object and per-parent coverage
receipts without recomputing them. Remaining release work is a fresh governed
campaign using those endpoints with field/count replay, corrected R-spine
minting, immutable rules, and product integration.

**THE MASTER METRIC — chain validation by WINDOWS, full-union clearance by GENESIS (the
lead's rulings, 2026-07-22, final form):** the external union is the INSTRUMENT that certifies
the solver-verifier chain; the DB is the chain's product. Three milestones:

**2026-07-25 assurance correction:** the committed “union ledger” is a
rank-plus-T-fingerprint corroboration index. It does not enumerate categorical
objects or prove entity equivalence, so its row counts cannot close the
object-level milestones below. Read “union” in those historical rulings as the
future lossless source-object inventory after entity resolution by source-local
IDs plus N/S/explicit mappings. Until that mapping exists, the old counts are
calibration statistics only.

**External-union membership correction (2026-07-26):** the external validation
union has three membership sources. AnyonWiki and
Gannon--Hoehn--Yamauchi are online external databases. Kac is a local external
database generated from a pinned official distribution and a versioned finite
query manifest. Its program-derived origin changes the provenance and
independence grade, not membership. In particular, common-mode provenance
between Gannon--Hoehn--Yamauchi `km*` rows and Kac is recorded without deleting
either source record. The source-record-union cardinality is the exactly-once
count of the three disjoint source-local inventories. A distinct category-
object-union cardinality may be reported only for the subset whose exact
category mappings and cross-source equivalences have been proved; neither
adding source-local counts nor deduplicating by T fingerprints is admissible
for that stronger count.

**Native-profile union correction (2026-07-28):** ADR 0031 separates complete
record-union validation from unique category identity. Each frozen record has
one source-derived native claim profile. Every authenticated scientific
assertion is rederived from a complete exact blind-product subject and matched
exactly or by a certified statement about the source's declared precision, or
receives the applicable strict dossier disposition. Exact category mapping and
compatibility-fiber exhaustion remain separate stronger claims. A source that
does not determine one category cannot weaken product identity: the product
still contains every category exactly once under the released equivalence, and
an unresolved product identity pair blocks the corresponding census/release.

**Source/completion boundary (2026-07-26):** an external database is never
“completed” in place. Its source-capture layer records exactly the fields,
tokens and absences present in the pinned source. Our exact recognitions and
reconstructions of missing topological data live in a separate
validation-derived layer linked by immutable source-record IDs. The product DB
is a third, union-blind layer generated from our declared scope and carries no
external data or source tags. Expanding the local Kac DB means expanding its
versioned official-program query manifest and capturing the returned fields; it
does not authorize calling our derived c/S/N/F/R values Kac source data.

**Portable-pin boundary (2026-07-26):** source identity is exact content, not a
machine path. Tree hashes use normalized repo-independent relative names and
file bytes in an unambiguous NUL-delimited record encoding and exclude mtimes,
permissions and host metadata; symlinks and special files fail closed. Kac's full
capture/derived annex stays in the external-data workspace pending an explicit
redistribution decision; `sources/manifest.json` records its content identity
and env-variable names, never its local path. Migration copies the same bytes,
changes env paths and runs `--check`; it never regenerates expected hashes to
fit the new machine. Different bytes require a new versioned source snapshot.

- **A (chain validated, current window):** for EVERY union element inside the declared
  capability window (mult-free × skeletal × solver reach), BLIND reproduction (zero external
  input) or refutation-with-proof — 100%, zero leaks. Out-of-window rows are NOT debts against
  A: each carries its named boundary (rank>reach / multiplicity / refinement depth / …) and the
  capability release that will bring it in-window.
- **B (window expansions):** each capability release (rank 8–9, D3 multiplicity,
  explicit refinement profiles)
  re-closes its ENLARGED union∩window at the same 100% bar.
- **C (genesis):** the FULL source-record union cleared — every native claim
  item definitive through exact/precision-certified reproduction from a
  complete blind-product subject or the applicable strict scientific-error,
  metadata, or source-integrity disposition; exact category mappings reported
  only where proved; honest unresolved lanes empty; the exactly-once product
  DB ships, including multiplicity (standing ruling). Out-of-window is
  SEQUENCING, never permanent exclusion: nothing leaks past genesis.

Current truth: rings 353/353 passed the historical based-ring check. The old
ranks-1--7 campaign recorded 24 exact mismatch candidates (20
`FR_6_1_0_6` rows plus four `FR_7_1_2_12` rows), but these are not current
external-error verdicts or refutation theorems until migrated and re-adjudicated
under the v2 source/version/theorem/independent-replay contract. The separate
GH pairing candidate is likewise unresolved at the current claim layer. The
blind production run HARVESTED (audited chain: 14 rings ingested — R3_003 + R5_011 solved
with braidings, 12 historical engine-cited NOCAT records; **C4 ruling 2026-07-24:**
all historical debug NOCAT records require current evidence-validity plus global proof replay.
The first frozen no-ingest wave stopped fail-closed after exposing proof-extraction walls; no
harvest or ingest occurred from that wave. Exact full-determinant replay now closes `R6_003`, while exact
fusion-category counterexamples invalidate `R6_013`, `R6_015`, `R6_026`, `R7_016`, `R7_027`, and `R7_038`. The corrected v2
manifest binds the remaining 18 active ring/spec/N-payload identities and all six exact
invalidation events as one disjoint historical partition. The e52 snapshot remains audit-only.
The corrected frozen snapshot then produced 17 replayed `EMPTY` results plus one honest
soft-envelope stop at `R7_029`; a same-snapshot 10 GiB resume completed that target without
changing its exact proposition or admission rule. The producer-side 18-plus-six
accounting barrier passed historically, but consumer-side certificate-content
replay did not exist. Consequently all 18 NOCAT rows are `UNDER_REVIEW`, the
old rules@0.2 shape has no current product authority, and successor replay/
remint remains mandatory);
the 75-ring unresolved tail = the named wall set,
64 TIMEOUT + 11 memory-wall RUNNER_ERROR, quarantined and routed to the knife line by the
lead's 2026-07-23 stop ruling — blind budget-doubling was rejected as the next algorithm,
not as permission to shrink scope; every row remains an explicit unresolved capability
obligation); out-of-window rows awaiting per-row boundary annotation (the
452-row repair — "correct vocabulary" = the honest wall/verdict labels of ADR 0011:
TIMEOUT / UNSUPPORTED / frontier classes, never refutation).

**PRODUCTION vs VALIDATION — the five firewalls (the lead's question, 2026-07-22):**
construction/discovery and union-validation are separated by MODE (production touches zero
external data; answer-key is the only place it exists), ARTIFACT (product DB, zero external
tags, vs annex ledger), CLAIM TYPE (intrinsic completeness certificates vs relational coverage
verdicts), DATA FLOW (external data never enters NOR STEERS production), and CAUSALITY
(validation strictly downstream; a chain bug it exposes returns ONLY through the
rule-evolution human gate, then a from-zero rerun). The decisive clause: the FINAL #45
clean-room run is union-blind EVEN IN SCHEDULING — its input is scope parameters (profile ×
rank window) alone, so union coverage is a THEOREM of window-completeness, never a target
aimed at; development-time union-informed scheduling is legal scaffolding that the final run
dismantles. The end state: the regenerated DB is checkable ON ITS OUTPUT ALONE (certificate
replay — witnesses, windows, audits, the annexed validation record), earning the same
hand-off-able confidence we today grant the external corpora, by a stronger mechanism: every
claim ships with its independently replayable proof.

**REFUTATION EPISTEMICS (the lead's safeguard, 2026-07-22; clarified
2026-07-26):** THE PRIOR (lead's calibration): external DBs are HIGHLY reliable
— beyond a limited number of often-obvious typos, their confidence is very
high. Therefore on ANY mismatch the FIRST hypothesis is OUR-SIDE error (source
acquisition / parse / convention / normalization / entity resolution /
recognition / solver / checker — our caught false-negative FR_7_1_2_11 is the
standing proof), and the self-suspicion checklist runs to exhaustion with
recorded artifacts BEFORE a refutation may even be drafted. Missing fields,
parse or recognition failure, bounded search misses and disagreement under one
mapping are never external-error verdicts.

Refuting external data remains our HEAVIEST claim class. Every refutation
carries a machine-generated DOSSIER binding the pinned bytes and source-local
record, the exact field or relation under judgment, the source's actual claim,
the applicable theorem, all substituted exact values, an independently
replayed nonzero residual/contradiction certificate, source parsing and
entity-mapping certificates, the complete relevant convention variants, and
passing controls. The claim scope is no broader than those bytes, that version,
that record and that field/relation; one bad row never licenses “this database
is wrong.” The structural and release-admission contract is
`prototype/schemas/external_error_dossier_v2.schema.json` plus
`prototype/external_error_dossier.py`.

The TYPO SIGNATURE — one value, pairing, export slip or upstream generator slip
replicated over a family — is strong causal evidence, not a logical
prerequisite. A systematic defect may be claimed when a theorem-level
contradiction survives the same complete procedure and an independent
implementation. Diffuse unexplained disagreement defaults to
`DISPUTED_UNRESOLVED`, even when we cannot find our bug. The confidence ladder
is: `REFUTED-DATA-INTERNAL` (a convention-independent contradiction) or
`REFUTED-THEOREM-REPLAYED` (a specified theorem fails exactly under every
admissible mapping and an independent replayer) >
`REFUTED-CONVENTION-ROBUST` (legacy strong grade, to migrate into one of the
first two with explicit theorem/replay fields) > `REFUTED-AS-PARSED` (not a
refutation verdict at all). Whatever cannot reach a strong grade is
machine-classified unresolved. The escalation ladder is PART OF THE REFUTATION
PATH, executed at judgment time, not deferred work. HUMAN EXPERT REVIEW at the
GENESIS gate confirms or rejects a complete strong dossier; if review must
supply missing proof, the dossier is incomplete. Refuted data is never
deleted: source row plus dossier remain in the validation annex permanently.
The historical v1 dossier retrofit exists
(`prototype/fixtures/refutation_dossiers.json`): FR_6_1_0_6 and the GH pairing finding
carry data-internal arguments, while FR_7_1_2_12 carries the legacy
`REFUTED-CONVENTION-ROBUST` grade. Before any of these findings is a current
release claim, the dossier writer/schema must migrate them to the clarified
contract, bind source versions and exact theorem/replay fields mechanically,
and re-adjudicate them. Historical prose does not grandfather a refutation.

**Enforcement — the NO-LEAK audit (`prototype/coverage_audit.py`):** every tracked set must
partition into DEFINITIVE + NAMED-DEFERRED with zero third-state items; the audit is RED until
then, red audits block step closures and the DONE gate, and the red list IS the todo inventory
(no progress claim outranks it). Accounting GREEN is necessary but not sufficient:
it says no item was lost, not that named-deferred obligations were solved. Scientific
closure additionally requires zero deferred items in the quantified set; an explicit
partial checkpoint remains non-closure.

**Track-T DONE gate:** every declared multiplicity-free and bounded-multiplicity ring window is
self-enumerated with replayed exhaustion evidence; F, braiding, and ribbon-refinement
completeness are constructive; compatible unitarity is classified without conflating it with
pseudo-unitarity; the final equivalence-version spine is reminted; the E2E clean-room replay is
green; genesis ships; and native-profile validation of the complete external record union plus
every separately proved exact category mapping is archived as the FINAL annex report. Every
product category remains exactly once under its released equivalence. At this gate: the
post-completion stack review (#40), the license
execution, and Track R opens.

#### Track R — realization side (enters at the Track-T DONE gate)

Design owners: [design/realization-protocol.md](design/realization-protocol.md)
(verification architecture: RV0–RV4 ladder, S/T extraction and finite-size protocol,
bias defenses, proposal P-ladder and search engine, contracts plan) +
[design/lattice-verifiables.md](design/lattice-verifiables.md) (data inventory; the
modular-data-level bar).

Shape: the two CALIBRATION pillars — Levin–Wen factory from our certified
compatible-unitary spherical F-data (achiral: exact Z(C) answers) and the
bosonic-FQH pseudopotential family (chiral:
Laughlin-boson → SU(2)_2 → SU(2)_3 ⊃ Fibonacci) — calibrate the measurement machinery;
**exactly-solvable models are calibration objects, never search targets (the lead's
ruling, 2026-07-23)** *[refined 2026-07-24: the "never" binds NEW-framework searches;
SINGLE exactly-solvable models are an active bounded search lane, and serendipity
flags run on every model — the three-tier stance in realization-protocol.md]*. The
Track-R deliverable is the numerically adjudicated GENERIC realization: family +
coupling-region proposals through a multi-fidelity funnel (anchor-and-deform first),
phase established by measurement, not theorem. Numerics via
untrusted proposers with two independent implementations (ITensor/TeNPy; licenses
verified Apache-2.0, pin `physics-tenpy>=1.0.4`); the lane's "verified" = scoped
numerics (the lane-relative bar); its closed loop: exact theory-side Drinfeld-center
modular data is the self-produced answer key; the mechanically enumerated MS-ambiguity
table is the honest identification boundary. Realization canon separate from the theory
canon; correspondence edges are DB content. Contract discipline: the model-profile
registry (statistics-agnostic envelope + `qudit@v2` + `orbital@v1`) with
numerics-plan / extraction / correspondence @v1 siblings.

**Final-goal canon (rulings of 2026-07-24, unitary input scope reconciled with
ADR 0013 on 2026-07-26; owner realization-protocol.md §1b):**
REALIZATION COMPLETENESS relative to the released realization profile. The
current Hermitian gapped-model profile applies to compatible-unitary entries;
non-unitary mathematical entries remain explicitly theory-only rather than
silently receiving LW/WW models. Per realization-eligible entry, deliver (a) a certified
realization at a named tier (LW/QD | Majorana | **Walker-Wang-boundary** [ADMITTED as
a distinct tier: bulk-exact + boundary-measured two-segment certificate; a finite slab
has net c = 0, so no upgrade to standalone — the tier stays separate forever] |
generic), or (b) a theorem-backed obstruction certificate, or (c) honest
NAMED-DEFERRED. Generic models are the scientific core; the cold-atom-realizable
subclass is the flagship. The **wire-compiler** is authorized at design level as
INFRASTRUCTURE subordinate to the main goal of proposing genuinely NEW lattice models.
**T-WITT** (authorized, ledger): the Lagrangian/Witt scan builds the LW-reachable vs
beyond-region campaign map (annex-first). The **effective-theory design is CONVERGED**
(master invariant: ET existence/quality never affects verification or its confidence
tier; six bias channels with named defenses; the ET-guided vs direct/blind LANE
EXPERIMENT adjudicates ET's generative value — never a premise).

### Stage II — demand-pulled extensions

Fermionic first (likely; fermionic FQH is the registered demand-driver — the bosonic-FQH
calibration pillar stays inside Stage I, electrons do not), then further well-defined
profiles. Clarified 2026-07-24: "fermionic" here means the INTERPRETATION and
REALIZATION layers (spin-TQFT bridge, 16-fold-way quotients, fermionic lattice
profiles); the CLASSIFICATION of super-modular / slightly-degenerate categorical
data — bosonic categorical objects with Müger center sVec — is v1 content already
(CORE_MODEL profile graph, det S = 0 branch). Each extension = a profile-registry addition on BOTH sides (the fermionic
lattice model-profile is designed together with the fermionic theory extension, never
before it) + rule releases + catalogue growth through the SAME machine; the general
parallel rules, the contracts, and the equivalence-convention versioning are already
stated generally for this.

## 3. Cross-stage infrastructure

| Item | Status |
|---|---|
| Mechanized canonical data path (only committed writers/verifiers mutate canon; untrusted human/AI proposals remain outside guarded trees; logs never data carriers) | 🔄 The historical/debug guarded-tree anti-hand-edit tripwire is operative. An authority-free product-current selector, complete head, and atomic common writer pass the scalar controls and the exact six-member category/symmetry package through reopen, recovery, and deterministic clean replay. Unavailable or boundary-invalid input fails before state layout; unsupported registered profiles return no-write `INDETERMINATE` before full replay or product access. ADR-0050 P0/P1/P2 projection and independent run-local P3 receipt validation pass a two-clean development trial. They are not released or activated; construction/relation-edge adequacy, selected-tip qualification, release/bootstrap authentication, trust, and activation remain open. Legacy KB writers are compatibility-only and grant no authority. |
| General parallelism rules (correctness first; committed machinery only; jobs = mechanical default, recorded) | ✅ codified + instantiated |
| Contracts (spec / verdicts / ring_result / kb-entry) | 🔄 `ring_result@v2` is a compatibility/debug boundary. Its six current positive tags are cross-language locked by `ring-result-v2-braided-terminal-routing@v1`; a content-closed successor and release remain open. Schema evolution still uses the rule-evolution gate. |
| Dynamic KB (intent-first events, plan-then-commit, idempotent) | 🔄 Legacy storage/event machinery exists, but it is not a released product writer/current view. Historical F-spine orbit/equivalence calculations remain candidate routing evidence only; they are not C7 admission or currentness. R-spine canon is ❗QUARANTINED after the relative gauge-character sign correction: all 199 historical R-spines and their edges require remint, and `kb_index` excludes them until stamped `equivalence@v1-joint-fr-gauge@2`. Accepted ADR 0020 additionally requires every F and joint `(F,R)` content key to be reminted under exact-root serialization before genesis; acceptance is prospective, the migration remains open, and no existing debug ID is silently reinterpreted. The 18 historical NOCAT rows are `UNDER_REVIEW` and excluded from spine mint and product coverage until content replay/remint; the six exact positive invalidations remain authoritative. Consequently all older definitive-entry and coverage numerators are stale and must be recomputed before release. The committed `sources-manifest@v3` pins the three external source identities and the Kac query/generator/backend/capture chain. Its AnyonWiki and GHY source-local universes now replay independently; the GHY pin is a complete official-listing capture whose 677 records and 2,037 raw responses yield 655 exact necessary-invariant mappings, 21 listing-only records with all endpoints absent, and one parse-unresolved source inconsistency. GHY universe enumeration is closed but its 22-record mapping/adjudication residual remains nonterminal; exact three-source entity resolution and the post-blind one-by-one union report remain open I.b obligations. |
| Native result → debug-KB boundary | 🔄 Exact scalar `spec@v3` now receives fresh N/F/R/classifier replay, type-sensitive collision checks, a manifest-bound no-clobber transaction, exact occupied-parent read-set replay, and interrupted-prefix recovery. Batch classification writes once at completion without reducing checks. Legacy spec remains compatibility-only, genuine multiplicity remains representation-only pending its full matrix vertical, producer `EMPTY` is typed `NOCAT_NO_INDEPENDENT_REPLAY`, and positive scalar KB mint is typed `CATEGORY_CONTRACT_NO_INGEST`. The 24 historical NOCAT files remain immutable audit records, but the 18 non-invalidated assertions are effectively `UNDER_REVIEW` and cannot mint spines; each future admitted theorem requires independent content replay and remint. The authority-free common writer is not the legacy debug-KB writer and now passes scalar and exact six-member category/symmetry packages. Its router keeps unsupported profiles no-write; its ADR-0050 comparator closes development P0/P1/P2 plus independently validated P3 mechanics without granting writer or product authority. Released activation, release/bootstrap, edge adequacy, final-tip qualification, trust, immutable product/current-view integration, and the successor category ruleset remain open. |
| Timing/telemetry (advisory, never trust-chain; env-stamped, no identifiers) | ✅ v1; keycount×degree buckets + peak-RSS + contention flags pending |
| Certificates program (trust decoupling; minimal permissive checker) | 📐 direction fixed (ADR 0013); replayable witnesses start in I.f |
| Two human gates only (rule evolution; genesis) | ✅ operative |
| Main-agent control | ✅ `main-agent-action@v1` selects one typed eligible action; the deterministic kernel rechecks exact state/capability/source/snapshot/accounting bindings, records the decision, and retains FIFO fallback without changing scientific authority |
| Specialized AI theory proposer | 🧪 open method decision, not an assumed role; `T-AI-PROPOSE` compares main-agent direct proposal, on-demand delegation, and specialized workers across direct-data/structured-ansatz/constructor representations |
| Remote/cluster execution (registered 2026-07-22, after the OOM crash showed one machine's ceiling) | 📐 design due BEFORE step 8: the ten parallel rules apply verbatim (scheduler limits replace the local watchdog operationally; scheduler exits remain resumable residuals, never scientific ceilings; snapshots/input bindings/resume/single-writer port as-is); the certificate architecture makes the cluster UNTRUSTED COMPUTE (everything remote is a proposal, replayed locally); control plane = the local agent orchestrating over SSH (submit/poll/harvest), never touching data content — the mechanization red line unchanged |
| Licensing (engine GPL-forced / trust-face MIT / DB CC-BY) | decided in layers; EXECUTES before repo-public or the first external contribution |

**The two enterprises (kept from the original roadmap — still the governing economics):**
populating the DB to the current ceiling is an automated, compute-bounded activity; RAISING the
ceiling — authoring profiles, rules, and formal checkers — is the human effort and the critical
path. The reachable grade of any entry equals the coverage of the released rule/checker library
(ADR 0001 D6). That library sets the epistemic ceiling. Compute can be the
operational rate limiter and may motivate algorithm or hardware changes, but
it never lowers the ceiling or converts an unfinished feasible computation into
a terminal grade.

**The north-star progress metric (FIXED, lead ruling 2026-07-24; supersedes the open
example list in STATUS.md):** per lane, the two-component criterion **accounting
saturation x autonomy**, both components mechanically measured. It is a progress
metric below the stricter Track-T DONE gate, not a substitute for scientific
completion —

- **Theory lane (Track T):** ceiling = the released rule/checker library; an entry's
  reachable state = its verification grade under that library. ACCOUNTING SATURATION = 100% of
  entries at their reachable grade (DEFINITIVE + NAMED-DEFERRED with a mechanical
  reason, zero third-state — exactly `coverage_audit` accounting green, which is
  already the enforcement). Named-deferred items remain scientific obligations,
  so this condition alone never closes Track T. AUTONOMY = non-gate human events per production wave = 0 (ledger
  event classification; the only human events are the two constitutional gates).
- **Realization lane (Track R, activates at the Track-T DONE gate):** ceiling = the
  released INSTRUMENT/CONSTRUCTOR library (RV-ladder tiers, calibrated extractors,
  tier constructors LW/QD | Majorana | WW-boundary | generic) together with the
  released realization-profile registry. A theory entry first receives a
  mechanical profile-applicability result. Each eligible entry's reachable
  state is one of the three completeness outcomes (certified-tier realization |
  theorem-backed obstruction certificate | NAMED-DEFERRED with a mechanical reason).
  An ineligible entry (currently, a non-unitary category under the Hermitian
  gapped-model profile) must carry a typed applicability outcome with the exact
  reason and is not a failed search; `OUT_OF_REALIZATION_PROFILE` is the
  proposed contract token, not yet a released schema value. SATURATION = every theory entry has a
  terminal applicability result and every eligible entry is in one of the
  three outcome states at the current instrument ceiling, with zero untyped
  residue. AUTONOMY = the same two gates; measurement campaigns
  are machine-run end to end. Operational resources may set the pace of either
  lane, but they never define its scientific scope or reachable grade.

PROGRESS = the ceiling itself rising (rule/instrument releases — the human critical
path), with the machine re-saturating automatically after each release. The unified
north star: both lanes saturated at their released ceilings with zero non-gate human
events, in the master order (theory lane first).

## 4. The problem register (identified during development; every item named, none unknown)

**Science/capability walls** (window-relative, honest lanes carry them):
W1 Groebner-timeout rings (FR_4_1_0_6, FR_5_1_0_6/7/10,
FR_5_1_2_4, and the blind N-only obligation for FR_7_1_2_12; its historical
external-data mismatch cannot de-list the ring before v2 re-adjudication and
does not prove that the ring has no categorification); the production rank-6/7 wall tail — 75 quarantined rings — is the
same wall class) — **knife state 2026-07-24 (ledger T-ASYS4 seq 73-87)**: the PRESOLVE knife
LANDED (solitary-linear + unit-monomial binomial elimination localized at the 1x1-block
units, cheap-first threshold ladder, budget stop, target-size gate; exact, bijective,
regression-gated); R6_012 falls 2979 → 264 variables (fixpoint) and 7/10 sampled wall rings
land far below the ~300-variable line; msolve tested as the untrusted engine lane
(sign-aware rendering, generic-linform parametrization parsing) — on the 8 GB origin
machine both general-purpose engines stay walled by GENERATOR MASS (msolve memory, Singular
time). The trace-bound all-M1 localized-completeness path has landed for reduced positive systems;
the remaining walls require structural reduction or bigger-machine runs per the probe runbook.
HOMOTOPY
CONTINUATION stays registered as a further untrusted proposer (certified path-tracking,
exactify + checker certify, COUNT settled by algebra/witnesses); W2 deep-real recognition (36 cats,
probe-certified beyond deg 24) → D4; W3 non-spherical pivotal terminal verdicts (6 entries) →
D2/#51; W4 scalar hexagon coefficient-field homes — **CLOSED** by the exact
embedded primitive-field fallback; the finite cyclotomic conductor ceiling is
route-only, while matrix-valued multiplicity remains a separate W6 obligation;
W5 rank 8–9 enumeration scale
(external counts 96/142) → incremental associativity and sound symmetry pruning after the locally
implemented durable subtree/resume/replay contract is reviewed and used for a clean-snapshot
rank 1--7 replay; the historical in-memory records alone supply no partial-exhaustion
certificate. Separately, the historical FR_8_1_0_1 spine mint timed out at
7200s (128 parents × 4096 children); its harvested F-orbits remain useful, but all historical
R-spines are quarantined after the joint-action correction. W6 multiplicity → S4/#49;
W7 STRATA scaling — CLOSED for the declared historical 23-target subcampaign (2026-07-26):
degree-bounded standard bases with replayable exact cofactors replace the old 2h+ full-Gröbner
wall. The governed `ddaf40d` snapshot certified 23/23 active targets with no resource watchdog;
21/21 referenced witnesses replayed in a fresh process, and the whole-set validator admitted the
single-writer `positive-strata-campaign@v1` fixture. Five W1 main-slice targets remain
named-deferred. This closure is AnyonWiki-local and does not evaluate either other external source
or the three-source record union under ADR 0031.

**Trust residuals** (closure paths fixed): T1 Singular inside the completeness-claim trust base
→ witness@v1 IMPLEMENTED (emit + engine-free replay, roundtrip-proven with negative controls;
`docs/design/replayable-witnesses.md`) — zero-dimensional multiplicity is now removed by an
engine-free exact trace-form rank replay over the characteristic-zero quotient algebra; an
engine radical count is proposal/diagnostic evidence only; T2 encoding
common-mode → E3 dual implementations continuing, Lean E4 the final seal; T3 the strata
certificate's bubble saturation is a CONSERVATIVE lower bound — an honest not-certified is
possible where full-determinant saturation would certify (sharpening option recorded).

**Engineering debts** (named; none lower the scientific bar): structured
gauge-class field (schema evolution), quarantine durable archiving, log-bridge
retirement, verify_phase → verify_parallel, cross-lane rung-0 differential
test, canonical JSON serialization in emit_spec, and timing profiles for
keycount×degree buckets + peak RSS + contention flags. The earlier
bare-serial `s2_certify` debt is closed by process-per-item
`s2_campaign.py`, an explicit optional wall-clock limit (`0` disables it),
honest `TIMEOUT_BUDGET`/`MEM_BUDGET`, bounded diagnostic output, and resumable
scientifically terminal rows. Sysimage selection now requires both the
production Manifest hash and a machine-local runtime fingerprint; a migrated
image with embedded old depot or Julia paths is ignored until rebuilt.

**Execution harnesses of the remaining steps** (parallelism rule 9: named in the plan, never
improvised at launch): spine minting + witness replays + certificate sweeps → `s2_campaign.py`
modes (per-item process + budget + resume); #50 production regeneration → `ring_pipeline --jobs`;
rank-8/9 enumeration → durable subtree jobs only after their artifact/replay contract is released
and clean-snapshot ranks 1--7 replay;
D4 recognition + e2e clean-room → `s2_campaign`/
`ring_pipeline` respectively. Serial runs only as validation-scale smoke tests.

## 5. Audited current position and full remaining order

**Authoritative current snapshot: 2026-08-28.** The detailed implementation
chronology in section 6 remains evidence and dependency history. When one of
its older “next” statements conflicts with this section, this section and the
task ledger control current ordering. The complete supporting audit is
[repository science, code, and documentation audit](reports/repository-science-code-and-documentation-audit-2026-08-27.md).
The [external scientific benchmark completeness correction](reports/external-scientific-benchmark-completeness-correction-2026-08-17.md)
supersedes any use of discovery as a substitute for the benchmark, or any
interpretation of source-local adapter replay as complete three-database
scientific validation. ADR 0048 separately governs their parallel execution,
and ADR 0051 owns the complete-category rapid-iteration loop inside the search
mainline.

### 5.1 Scientific target and present node

Stage-I theory activation requires two separately evidenced results:

1. at least one database-answer-blind, complete exact category that is a new
   internal product identity, passes its claim-selected assurance, and is
   `THREE_DATABASE_UNMATCHED` under complete role-aware comparison with the
   frozen AnyonWiki, GHY, and finite-Kac category-reference scopes; and
2. a repeated empty-state source-blind product build that contains each
   category exactly once under every released equivalence and, only after
   freezing, reproduces or rigorously dispositions every authenticated record
   in the complete AnyonWiki, Gannon--Hoehn--Yamauchi, and local Kac union.

Both results remain activation gates, but neither serializes the present
execution order. Verified category proposal, exact local validation, identity,
and equivalence are the active search mainline now; complete scientific
validation of all three external databases advances in parallel as its main
correctness and performance pressure line. Exact survivors are retained with
only their proved claims while database-relative status remains pending.
External records schedule post-freeze validation and comparison; they never
supply proposal or solver answers to the blind product.

Both discovery coordinates are required scientific coordinates inside the
production search line.  The category coordinate owns finite
`(rank, fusion multiplicity)` window claims.  The symmetry coordinate owns
finite construction-family manifest claims.  They meet only through exact
category equivalence.  This target is complete inside every declared claim
but does not require an unbounded all-rank census.

The present fast-development node is the complete-category proposal portfolio,
not completion of rank four or of the external union.  The first connected
loop freezes one source-blind target stratum and common budgets, compares
method-labelled proposals, applies cheap exact rejection and deterministic
materialization, verifies every complete surviving profile once, and then
closes internal identity/equivalence before counting distinct category yield.
The first symmetry-facing matched control and the category-facing generated
pair use existing constructors and outcome owners; the GAP `Rep(G)` bridge is
the fixed finite-group structured-proposal control.  Real LLM evidence waits
for a real configured harness, but deterministic work continues.  No proposal
method has a fixed production share, and no partial object is promoted merely
because its remaining coordinates would require a costly solver.

The finite scalar category solver--verifier has reached a strong causal
checkpoint: complete normal-return archival, per-object exact verification,
C8 finite-domain coverage, F and joint-F/R quotients, family SP2 identity,
independently implemented C6 and C7, two-way quotient/identity agreement,
lossless admission grouping, an ADR-0042 release-basis join, and an isolated
durable qualification package all pass the retained Vec(Z2) control. The
authority-free current-view/common-writer candidate also passes the complete
single-package Vec(Z2) vertical: six exact category records, all presentation/
membership/assurance/origin occurrences, objects-first/root-last publication,
atomic head selection, interruption/retry/commit-response-loss recovery,
stale-head and unequal-byte-collision rejection, and second-empty-directory
equality. A second real control independently solves, verifies, quotients, and
qualifies two rank-one packages with equal F/R mathematical identities but
distinct presentations/memberships. Applying both preserves two mathematical
records while extending generation one to two and memberships/assurances from
two to four; reopen, recovery, retry, deterministic clean replay, and the
external/KB firewall pass. This closes the real two-package composition check,
not release or broader-profile generality.

The main-agent category proposal registry now also contains an F-only causal
successor candidate. For one source-blind scalar exact-N input it freezes the
campaign and candidate bytes, publishes the complete normal-return F archive,
verifies every archived presentation in one homogeneous local-verifier
process, and selects the first proved member in preserved solver order. The
predecessor first-positive route remains a focused/historical differential.
The successor now also has a separately registered fresh independent F replay:
it reloads the selected exact archive member, losslessly transports all
explicit scalar coordinates including redundant strict-unit coordinates, and
runs `AtlasFIndependent` in a new Julia process without accepting the stored
primary `PROVED` bit. Focused one-fault controls and the exact clean-commit
main-agent proposal-to-replay integration pass. The registered action now runs
the independent mathematics once: immediate output validation reconstructs all
exact bindings without repeating the same implementation, whereas persisted
reuse retains a mandatory fresh replay. Those F-only artifacts close only
independent F local-validity evidence and retain no dependent-R authority.
A newer registered braided successor opens one exact dependent-R attempt for
each proved F parent in solver order and serves the complete F batch plus every
opened normal-return R batch through one persistent canonical-verifier worker.
Every returned member is retained, every child is exact-parent bound, and an R
producer stop remains nonterminal. Its focused real-chain and attempt-identity
controls and exact committed main-agent integration pass; the source firewall
and action-local no-duplicate checker remain intact, while process/timing/RSS/
transport telemetry stays outside candidate identity. Independent R promotion,
novelty, admission, release, writer, product, and genesis authority remain
open. A separate survivor-only successor now transports one archive-qualified
proved F/R child into exact SP2 identity without rerunning C4/C5, and the
current own-canon consumer establishes the exact rank-one known match. The
complete current-v2 action plan has also passed its claim-scoped 25F/35R
qualification on commit `0a028709547ca5f18e502983f37120ac41ab7961` in 507.19
seconds. The compact 72.83-second G1 sentinel runs the production prefix
through the registered action-local post-freeze identity successor; only the
singleton reference construction/comparison remains inside the test harness.
Standalone durable identity/runtime authority, production finite-reference
disposition, novelty, and promotion remain the next claim-bearing transitions.

The production rank-at-most-two campaign now uses one atomic ordered Julia SP2
batch; singleton execution remains only a claim-scoped G2 differential oracle.
Exact detached commit `2ecedfae6582a74353bdb08ac42bf7dde1ee2ae3` passed the
complete `R1_001`/`R2_001`/`R2_002` cohort once. It retained 5/5 proved F
parents and 9/9 proved R occurrences as nine distinct SP2 identities, with one
persistent proposer and verifier, eight globally ordered requests, C4=5,
C5=9, and nine SP2 evaluations. The live run observed one batch launch; this
is process-local topology evidence, not durable telemetry. It took 55.55
seconds with 1,792,868,352-byte maximum RSS and zero swap. Persisted validation
passed in 3.03 seconds with 76,988,416-byte maximum RSS and zero swap, replaying
deep Python identity validation while invoking no C4, C5, singleton SP2, or
batch SP2. Against the earlier 142.72-second same-cohort singleton run, this is
one 2.57x/61.1% wall-time observation with essentially unchanged peak RSS,
not a general complexity result. The normalized projections are not whole-byte
equal: their commit-bound validity artifact ID/hash differ, while every other
projected scientific field is exact equal. The batch result keeps own-canon and
all three databases not evaluated, and no novelty, admission, release, writer, product,
census, genesis, or standalone durable identity authority follows.

The complete released rank-three campaign passed once on exact detached
commit `1508504`: all four records/44 nonzero N rows yielded 16 proved F
presentations, 16 R attempts (10 nonempty and six empty), and 31 proved R
occurrences representing 20 semantic subjects. The persistent proposer and
verifier made 20 proposer invocations and 14 verifier transports. One live
atomic SP2 batch evaluated all 31 in order; its launch count is process-local.
The live 131.20-second/2,397,782,016-byte-RSS observation was concurrent;
persisted
validation passed in 7.57 seconds/92,667,904 bytes with no C4/C5/Julia-SP2
rerun. At that local-result freeze, own-canon and all three databases were not
evaluated; the later exact action status is recorded in the `99564d7` successor
above.

Commits `594eea5` and `c54324a` freeze the complete released rank-four
denominator at ten records/214 nonzero multiplicity-one `N` rows and connect it
to the claim-neutral multi-rank runner plus opt-in real harness. Focused
qualification and independent review pass.  The first full campaign later
terminated operationally incomplete at `R4_005`, leaving 44 complete earlier
attempt units and one intent-only nonterminal unit but no campaign result.  No
generic cross-campaign resume is authorized.  Five immutable `R4_005` exact-GB
strategy arms are now active as differentiated formulation, observability, and
performance experiments.  They expose native or outer phase evidence at
different depths, but none has returned a proposal, verifier receipt, result,
failure root, or `COMPLETE`; no whole-task percentage, ETA, backend-equivalence,
or production-profile choice follows.  Their nonterminal state does not block
the complete-category rapid search loop.

The real ADR-0049 scope passed once on exact detached commit `d9f0fe3`,
preserving all 3,848 ordered occurrences and its complete role, capability,
selector, and rank-two action partitions. A shallow checkout failed before
writing; the full-history exact checkout passed and reopened the scope. The
64.37-second/422,723,584-byte-RSS observation was concurrent and verdict-inert.
It ran neither the native-full benchmark nor candidate comparisons and grants
no status authority. The predecessor action attempt at `8a2423c` then failed
closed before output on stale derived invariant bytes. Exact commit `f3d5fdf`
subsequently passed the mutually content-bound current-root bundle and the real
factorized rank-two action over all 34,632 occurrence pairs. It persisted
2,745/655/426 available AnyonWiki/GHY/Kac invariant artifacts, typed 22 GHY
rows unavailable, and ran five unique complete labelled-N fibres with mapping
counts 1/1/0/0/1. The exact outcomes were 24,445 rank-mismatch and 104 empty-
fibre necessary exclusions; 5,877 noncategory not-applicable; and 67 no-
complete-N, 3,834 Kac-role, 198 no-exact-comparison, and 107 nonempty-fibre
unresolved pairs, with zero C4/C5/Julia-SP2 reruns. That durable action by
itself establishes no exact positive, database-unmatched, novelty, or
lifecycle authority.

Commits `a997444` and `4a3119d` completed, qualified, and independently audited
the historical rank-three level-two overlay and connected consumer. The exact
clean `4a3119d` run used one four-level C7/handoff (four R roots, eight
memberships, 20 artifacts) for both available overlays. It established two
rank-two exact matches among 34,632 pairs and four common-mode rank-three
matches for candidate occurrences 3 and 8 against GHY ordinal 2928 and Kac
ordinal 3458 among 119,288 pairs, leaving 119,284 rank-three dispositions
unchanged. Both target folds remain not-unmatched. Positive authority was
sealed and process-local; serialized controls remain nonauthoritative and no
match artifact persisted. After the handoff, action rebuild/durable validation,
complete-N fibre, C4/C5/Julia-SP2, construction, quotient, own-canon,
admission, release, and writer entry counts were zero.

Watched-only Stage 2 remains focused-qualified but
unactivated. Existing 115-ring G1 proves the released corpus/denominator and
`direct↔compact↔exhaustive` agreement, not per-ring compatibility-vs-watched
wrapper equality. Independent Julia, the claim-scoped 115-ring wrapper
differential at G2, the production switch, and optimized real 11-record Kac
remain open; G2 does not repeat G1. The rank-three action was focused-qualified
and has now passed at exact clean computation commit `b9cd285`: all 119,288
occurrence pairs, four exact-N candidate groups of multiplicities 16/6/6/3,
592 factorized groups, and 16 complete-N fibres, with no candidate
C4/C5/Julia-SP2. Preserve the old Kac output/terminal evidence before
reclaiming its resources or starting another heavy real job in the same pool;
code, harness, focused qualification, and isolated-resource work continue.
The next external-positive chain is real rank-four search, production-bound
rank-four action qualification/execution, a real rank-four three-database
dossier, then its level-three overlay under a freshly minted sealed capability;
scaffolds may proceed in parallel. Rank-five focused qualification/search and
Kac/high-rank work remain parallel. The observed matches establish neither
`THREE_DATABASE_UNMATCHED` nor novelty or lifecycle authority.

The first AnyonWiki rank-nine external-feedback execution scaffold is also
focused-qualified without a real campaign run. The frozen reviewed selection
contains 9 records, 31 physical S blocks, and 151 S+h assertions; the
registered profile trio contains 3/18/111. This selection is explicitly not an
AnyonWiki source universe. The production surface accepts only live concrete
primary/independent parser sessions and verifies the committed source pin at
runtime. Its serialized output retains only process-local, non-durable
execution provenance: neither the source-pin join nor an independently
replayable route provenance is persisted. Every scientific verdict,
reproduction, mapping, source-correctness, external-error, admission, release,
writer, product, novelty, census, universe-completeness, durable-replay, and
execution-provenance authority remains false. The profile trio and full frozen
selection still require separate real executions; no focused result may be
reported as either campaign's completion.

The Kac categorical-rank-15 external-feedback route has now completed its
optimized fixed 11-record scope and a separate fresh public 121-ordered-pair
primary/independent complete-`N` fibre campaign.  The frozen selection retains
all 7,948 ordered nonzero `N` rows, the `A1_14` source bridge,
multiplicity-eight `E8_5`, and every diagonal.  Primary and independent mapping
counts agree for all pairs; the exact histogram is 102 empty, fourteen of size
two, two of size four, and one each of sizes eight, twenty-two, and thirty-two.
Thus nineteen fibres are nonempty.  These are complete-`N` necessary-invariant
fibres only: an empty fibre can support the separately authorized necessary
exclusion, while every nonempty fibre remains unresolved until the selected
claim runs exact joint `F/R` equivalence.  The roots grant no category
equivalence, reproduction, benchmark-completion, novelty, admission, release,
writer, product, or lifecycle authority and do not become proposal inputs.

The symmetry coordinate has complete exact A1 `N/F/R` at levels 1--4, independent
formula and pentagon/hexagon replay, family coverage, scalable exact
canonicalization controls, and one complete A1 level-1 category cross-path.
Its causal path now retains all four normal returns and origins, binds four
typed construction-presentation memberships, transports the complete logical
`N/F/R` without loss, computes fresh subject-bound F then dependent-R local
validity, and mints primary SP2 identities. A separately implemented Julia
kernel then rechecks dense N and every F pentagon and parent-dependent R
hexagon for each of the four distinct subjects in one startup-amortized
process. These are candidate local-validity results: the explicit two-path C6
assurance join now binds all eight exact F/R primary/independent propositions
and complete source-execution inventories without recomputing category algebra.
Independent C7 then separately recomputes the complete relabel-minimizer and
gauge-invariant identities for all eight F/R subjects, agrees with every
primary SP2 identity, quantifies all six unordered cross-member pairs, proves
them non-equivalent by distinct simple-object cardinality, and recovers the
unique level-1 full category cross-path intersection. This establishes a
four-singleton candidate partition only for the exact C6 input domain; it is
not a family/category census. Category admission, transitive release
qualification, and writer admission remain open. A lane-neutral handoff now
retains the four R roots, eight F/R memberships, and 20 supporting artifacts
without algebra replay. Exact clean commit `4a3119d` exercised that same-
process C7 capability once through the level-one and levels-two--four theorem
consumers and the available rank-two/rank-three overlays. It established two
rank-two and four common-mode rank-three braided matches. Positive authority
existed only in the sealed process-local executions; serialized controls remain
nonauthoritative and no match artifact persisted.

The external source-local universes are enumerated at 5,393 items/2,745
records for AnyonWiki, 2,038/677 for GHY, and 426 explicit Kac-v2 query points.
The GHY candidate now streams all 677 legacy records through primary and
independent native-profile construction and separately replays one current
global plus 656 current membership profiles. Those 657 current profiles are a
validation-support annex, not a fourth database and not union membership; its
7,940 HTML sections remain rendering evidence without semantic-completeness,
reproduction, mapping, or source-correctness authority. The AnyonWiki
candidate now covers all 2,745 records: 353 ring, 989 listed-category, 410
modular-data, and 993 aggregate F/pivotal/optional-R occurrences. A real one-
record-at-a-time primary/independent replay passes with exact raw-occurrence
accounting; 238 absent optional-R fields remain typed source absence, not a
negative category claim. Kac now likewise streams all 426 pinned records
through primary construction and a separately implemented transcript/source
replay: 130 full S/fusion captures and 296 metadata-depth captures. Its finite
query projection and `max_primaries` data-depth policy are explicitly not Kac
capability or source-membership bounds. The exact no-dedup selector passes the
real ordered 2,745 + 677 + 426 = 3,848-record union membership with an
implementation-independent membership oracle. A real process-local stream now
also consumes that exact ordered selection and sends every record through its
source-specific primary and independent adapter once. It accounts 14,477 /
22,133 / 3,206 native items and 12,007 / 21,315 / 2,354 terminal raw
occurrences for AnyonWiki/GHY/Kac respectively, rejects identity reuse, retains
only compact identities until final exactly-once comparison, and makes the
GHY current-support constructors unreachable. The run passed in 380.659
seconds with peak RSS 761,839,616 bytes and zero swaps. Those measurements are
observations, not limits. The result is a process-local candidate diagnostic,
not a persistent artifact; no product reproduction, source correctness,
mapping, record-disposition, external-error, release, writer, product, or
union authority follows.

The first AnyonWiki validation-derived scientific layer now reconstructs the
exact based-ring structure twice from the pinned complete integer N tensor. For
all 353 pinned rings, both implementations verify the based-ring axioms and
agree on every basis-subset fusion subring, the adjoint subring, the upper
central series, and the possibly nonabelian universal grading. Exact source
comparison closes all 723 displayed N-preserving permutations, all 1,145
displayed proper nontrivial subrings, all 1,242 displayed subring/adjoint links
through explicit coefficient-wise isomorphisms, all 353 adjoint subsets, and
all 353 upper-central rank sequences and grading partitions. Both
implementations retain all 284 upper-series ring-display tokens and construct
complete factorized coordinate fibres for all 172 transitions. Fifty-three
fibres are non-unique, but every compatible map sends the local subset to the
same exact original-presentation subring. This closes all 47 multi-transition
chains modulo relabelling while leaving unique generator presentation and
display-name truth false. It retains 3 grading-table
candidate residuals. Two content-bound implementations now freshly parse page
and CSV, rederive the exact grading theorem across all 353 rings, retain 350
passing sibling controls, prove every displayed group-name token against an
exact named Cayley table, and exhaust every abstract group isomorphism. They
generate three strictly `PENDING` dossiers. No external-error verdict follows:
human review and the record assembler remain open. The Frobenius--Perron
comparison now independently derives exact Perron roots from each complete N
tensor and checks every page and `qdims.csv` occurrence. Two implementations
agree on 3,061 exact symbolic equalities and all 6,142 strict unique-nearest
decimal comparisons, while retaining ten exact symbolic conflict candidates.
Separate source-bound candidate certificates retain the complete 353-record
projections and freshly replay into ten strictly `PENDING` dossiers, with all
matching symbolic and decimal controls retained. The separate
[human scientific review](reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md)
confirms all ten equality contradictions at assertion scope only. Historical
dossier bytes remain immutable `PENDING` evidence. Ten distinct successors now
bind each predecessor and the exact report, and the real 353-record route emits
ten `OPEN` candidate receipts with no authority. Released admission and record-
level assembly remain open. The first complete page-science
candidate also passes primary and independent replay for all 353 pages. It
contains 1,500 assertion items and 5,071 nonassertion items; 353 symbolic and
353 numeric page character-token sections; 346 standard `chars.csv` tables plus
seven unique lossless multiline token grids with zero lexical residual and
unresolved numeric/character semantics; and 307 source SL2-unavailable states.
A separate 46-record source-occurrence replay passes for 97 physical S blocks
and 410 S+h ordinal pairings. Their exact source evidence, accepted
dual-first-index category convention, complete comparison quantifier,
authority ceiling, rejected shortcuts, and implementation order are isolated
in the
[accepted S/h semantics decision](reports/anyonwiki-sl2-source-semantics-decision-2026-08-18.md).
The separate
[source-datum validity equation audit](reports/anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md)
corrects the provisional shape token, restores direct simultaneous
diagonalization of every labelled fusion matrix, and derives the dual-first
balancing and positive-Gauss projective conventions exactly. Its fourteen
conditions are mandatory and may not be reduced by rank, family, runtime, or
resource routing.
Acceptance by itself fixed the interpretation only; the later candidate parser
replay below does not close validity/reproduction receipts, comparison results,
or release authority. The first
machine profile now binds the corrected fourteen-condition equation list, two propositions,
relabelling quantifier, six pinned evidence files, and all-false authority
ceiling; it produces no scientific result. The
[exact source-parser and independent-replay design](design/anyonwiki-sl2-exact-source-parser-and-replay.md)
fixes a closed expression language, source-root/branch/alias proof obligations,
two genuinely separate implementations, disjoint unresolved/operational/
rejected/disagreement states, and the required adversarial evidence. That
design is implemented at candidate scope: corrected Python/SymPy and separate
Julia/Nemo parser paths exact-join all 46 current source-value projections.
The replay exposed and repaired a primary canonical-root-order defect. The
validity layer now has a complete exact primary hybrid--PARI/GP for certified
real-cyclotomic blocks and complete SymPy fallback--and separate Julia/Nemo
replay. Their targeted `FR_6_1_0_14` exact join agrees on all fourteen
conditions and gives an assertion-level refutation candidate. It is not a
database-error or record-disposition decision. The complete frozen 410-pair
campaign now passes exact primary/independent replay at assertion scope; it
persists no artifact and grants no result authority,
and leaves the three underdetermined multi-complex-pair source-root families
typed unresolved pending a separate accepted ordering rule.
Categorification content partitions into 214 absent,
134 source criterion-negative, and five manual/positive residuals. The exact
raw partition is 351 records with five attachments and two with six. This is a
source-local token/availability/polarity inventory, not character or SL2 truth,
source correctness, native-profile reproduction, or record disposition. The
full S/h validity census, five manual claims, seven multiline-grid numeric
interpretations, remaining exact page comparisons, and successor full-union
replay stay open.

The first complete process-local comparison of an explicit frozen causal
product denominator against that 46-record/410-assertion source domain also
passes. The denominator contains four qualified braided assurances: two yield
exact modular projections and two are typed inapplicable. The campaign executes
780 exact source/product comparisons over 41 complete based-ring fibres and
returns two covered assertions, 388 assertions with no isomorphic based ring
in the current product denominator, and 20 source-exact-datum unavailable
states. The optimized exact successor preserves every count and outcome while
reducing observed wall time from 1734.43 to 935.78 seconds; maximum RSS remains
about 1.87 GB with zero swap. This is performance and process-local comparison
evidence, not benchmark closure: the denominator is far too small, the 20
source residuals remain unresolved, no artifact is persisted, and every
source-correctness, disposition, mapping, error, admission, release, writer,
product, union, census, novelty, and genesis authority remains false.

These algorithms isolate the structural/FP derivations from the remaining page
answers after taking pinned external N as input. They do not establish that the
blind product generated that N; final validation must apply the same exact
propositions to the frozen product subject.

Source correctness, released exact-negative certificate/record assembly, 22 GHY
mapping/adjudication residuals, the external rank-at-most-6 multiplicity
census, pre-genesis route qualification, frozen-product native-profile
reproduction, exact mappings where claimed, and the final zero-unresolved
union report remain open. External data are validation-only and cannot seed or
repair the blind product. The configured external environment passes source-
pin plus Kac-replay checks. The first 3,848-record multiplicity preflight
remains `UNRESOLVED`: 1,856 exact-N singletons are known, 1,854 records lie
outside rank at most 6, 116 in-window exact-N fibres remain unresolved, and 22
rank memberships remain unauthenticated. Therefore `m_external` is still null;
the observed singleton maximum of two is not a bound.

ADR 0045's first candidate theorem-obstruction vertical now normalizes one
complete exact N proposition, checks all Grothendieck-ring commutativity
coefficients, binds EGNO Remark 4.14.9, and independently replays the complete
proof and source-applicability byte closure. Real AnyonWiki record
`FR_6_1_2_1` supplies the exact witness
`N[2,3,5]=0 != N[3,2,5]=1`. Its raw `F` token only selects the source
assertion; it is not proof. The v2 application item is `OPEN` and contains no
record disposition. A typed external-error admission candidate separately
passes one synthetic route and the real FP assertion-scoped successor route.
No grading dossier is admitted or assembler-eligible. The grading dossiers and
historical FP predecessor bytes remain `PENDING`; ten distinct FP successors
now produce only `OPEN` candidate receipts. Its six explicit blockers are
`AUTHENTICATED_HUMAN_REVIEW_IDENTITY`,
`RELEASED_EXTERNAL_ERROR_ADMISSION`,
`RELEASED_PRIMARY_AND_INDEPENDENT_PROOF_IMPLEMENTATION_EXECUTION`,
`RELEASED_ROUTE_SPECIFIC_VALIDATOR_AND_TRANSITIVE_RUNTIME_CLOSURE`,
`RELEASED_SOURCE_INVENTORY_AND_SEMANTIC_PROFILE`, and
`RELEASED_FIVE_DISPOSITION_ASSEMBLER`. Source-
correctness, external-error, writer, product, and union authority remain false.

### 5.2 Active blockers, residuals, and decision points

- **Record disposition remains assembler-owned:** v2 exact-negative
  applicability now reports only item support (`OPEN`) and carries no record
  disposition. A content-bound typed admission candidate also replaces the
  dossier helper Boolean for its synthetic and real FP candidate routes. This
  closes the two candidate-interface defects, not release: its six blockers
  above remain, grading dossiers and historical FP predecessors stay
  `PENDING`, FP successor receipts stay `OPEN`, and no admission receipt is an
  assembler input. The deterministic assembler alone may emit exactly one of
  the five ADR-0031 dispositions after consuming every item and typed absence.
- **Claim-scope policy requires a human freeze:** the legacy v1 all-entry
  theory-boundary validator is restored as the historical launch surface. A
  separate candidate rejects missing, duplicate, stale, cyclic, or cross-
  registry selected dependency closures and blocks every selected open gap,
  but its roots and edges are still caller declarations. Until typed clean-
  product and external-validation subject schemas plus deterministic scope
  compilers are human-frozen, `scope_policy` remains unresolved and the
  candidate is never ready. It grants no phase-launch authority.

- **Current88 exact-reader defect is claim-scoped:** the 88-profile, 788-artifact, 4,251-
  occurrence current observation is captured, but independent replay fails
  closed later in the release-route source-inventory projection. One real
  relation, all four retained admission receipts, and all four real admission
  manifests now pass exact current Runtime/component replay. The manifests have
  record counts `[1,1,2,2]`, dependency-edge counts `[0,0,1,1]`, six typed
  receipt occurrences, and two dependency edges; corrupt edges, a two-cycle,
  either accounting hash, and a reminted Runtime fail closed. Add an exact
  current-aware `scientific-category-release-route-manifest@v1-candidate`
  source-inventory validator and occurrence dispatch; do not mutate frozen
  Layer80, accept arbitrary provenance profiles, or alias identities. This
  blocks claims citing current88 replay, not category mathematics, the causal
  writer, symmetry qualification, external native-profile work, or discovery.
- **Current-view release boundary incomplete:** scalar controls and the exact
  six-member category/symmetry package traverse the common writer. The
  ADR-0050 authority-free comparator and exact-`785b4611` two-clean trial close
  P0/P1/P2 equality plus independent one-receipt P3 validation at development
  scope. Unsupported registered profiles remain nonterminal no-write
  `INDETERMINATE`. Construction/relation-edge adequacy, fresh selected-tip
  qualification, release/bootstrap authentication, trust, and immutable
  activation remain open. Matrix and other bridges remain claim-triggered.
- **Construction-edge proposal is not admission:** the additive A1 adapter
  now requires a live validated CR-1 binding, reopens every referenced evidence
  byte, and emits the common Atlas claim/projection with exact structural
  durable replay.  A separate exact four-member capability now joins those
  proposal edges to the existing independent construction-membership,
  formula/general-verifier, C6, C7, and typed-closure evidence at the same
  member, presentation, and F/R output.  It does not replace or admit the
  proposal claim.  Edge admission, complete selected-scope conflict/catalog
  closure, and product evidence adequacy remain false.  Consume the join at
  the existing admission and `atlas_edge_catalog` boundaries; do not route
  either the proposal package or the join directly into ADR-0050 P1.
- **Symmetry qualification incomplete:** raw causal archival, typed
  construction-presentation membership, lossless logical N/F/R transport,
  primary subject-bound F-to-R validity, primary SP2, and separately
  implemented per-member local-validity replay now pass for A1 levels 1--4.
  Their candidate two-path C6 assurance join also passes exact subject,
  receipt, runtime, implementation, and complete-inventory binding without
  rerunning category algebra. Independent C7 now passes the complete exact
  four-member/eight-subject candidate domain and all six cross-member pairs.
  Its transitive release closure, category membership/admission, release
  qualification, and common-writer traversal remain open.
- **External selected-native composition passes at candidate scope:** GHY's
  complete 677-record legacy candidate, AnyonWiki's complete 2,745-record
  scope, and Kac's complete 426-record pinned query scope each retain their
  source-local streamed replay. The exact ordered 3,848-record selector now
  drives all three primary/independent adapter pairs in one process-local
  stream, with no deduplication or persistent output and with the separate
  657-profile GHY current-support annex mechanically excluded. This is not
  native-profile reproduction, a released component/runtime result, or the
  five-disposition assembler. Source-negative assertions retain source
  polarity. ADR 0045 now has one independently replayed v2 item candidate for
  complete-N noncommutativity; its state is `OPEN`, not a record disposition,
  until released source/certificate/applicability and five-disposition
  assembly close. All other negative propositions still need
  their own sound exact route.
- **Multiplicity scope open:** the exact-N subset contains 1,855 multiplicity-
  one records and one multiplicity-two record, but 116 compatible-N fibres and
  22 rank memberships remain unresolved. Determine `m_external` from the
  complete pinned rank-at-most-6 slice, freeze the first finite product window,
  and close exactly its matrix solve/equivalence/quotient/enumeration
  obligations. No finite cap is permanent.
- **Legacy coverage is red but scoped:** the current audit reports 343 leaks
  and 5,502 deferred obligations, including all 18 historical NOCAT rows and
  unaccounted/quarantined spine memberships. This blocks claims whose declared
  denominator contains those records. It is not a universal discovery/family
  blocker, and green accounting alone would not prove scientific completion.
- **Release trust and references remain incomplete:** current exact profiles,
  package readers, identity/equivalence rules, writer, and required source
  closure need one reviewed immutable release. Scientific-reference backfill
  remains open on exact-algebra, quotient, constructor, and legacy claim paths.

### 5.3 Full remaining order

The detailed dependency graph, parallel work waves, stage barriers, harness
matrix, cleanup nodes, and exact nonclaims are now fixed in the
[theory-side development execution plan](design/theory-development-execution-plan.md).
Stage-I still requires two noninterchangeable results: complete zero-unresolved
scientific validation of the 3,848-record three-source benchmark, and at least
one database-answer-blind complete new internal product identity with
`THREE_DATABASE_UNMATCHED` status. Activation is their
conjunction. The benchmark remains one active Stage-I scientific gate, while category
discover wiring, symmetry common-trunk integration, source-owned profile work,
and harness/performance work proceed in parallel without receiving premature
three-database-status, release, writer, or product authority. Early survivors
may be frozen and may close category admission under their own exact identity
and claim-selected assurance profiles before external comparison. Only the
selected discovery-status promotion waits for all applicable three-database
comparisons. Literature-informed proposal work proceeds throughout and gains
no verifier authority.

The governing program has parallel rapid-search/equivalence, external-
benchmark, and product/release lines. Category and symmetry are coequal
scientific coordinates inside the rapid-search line, not peer lifecycle
lanes; deterministic, LLM, literature-informed, GAP-backed, and human inputs
are proposal methods that may cross either coordinate. Source-blind discovery
implementation, bounded real campaigns, and performance profiling proceed
while source profiles, product scopes, clean genesis, and post-freeze three-
source validation close. Each line grants only its own exact claims; Stage-I
remains the conjunction of the selected discovery and complete benchmark
gates. The numbered engineering dependencies below refine that parallel
program.
The discover lane carries no three-database-status, release, or product
authority until those claims close and never reads external records. Its
accepted production topology, current
duplication findings, telemetry, and implementation order are fixed by the
[source-blind discover hot-path performance audit](reports/source-blind-discover-hot-path-performance-audit-2026-08-20.md):
ordinary candidates run one qualified canonical verifier; separate
implementations return for verifier qualification and selected promotion, not
as an unconditional per-candidate tax.
The companion
[discover E2E scientific review](reports/source-blind-discover-e2e-scientific-review-2026-08-20.md)
requires executable qualification of each transition as well as the final
whole chain. It separates one-candidate, opened-batch, reference-scope,
finite-domain/census, and transition completeness. The full-repository
duplication inventory begins before successor wiring, proved hot-path
duplication is removed stage by stage, and broad structural cleanup follows a
stable connected discovery baseline without suspending disjoint bounded search.
The candidate persistent verifier session now closes the first execution-
topology step and supplies process-local science/file/timing telemetry. The
registered braided successor also closes the causal F-to-dependent-R handoff:
one worker serves the complete F batch and every opened parent-bound R batch,
all normal-return members remain accounted, and operational stops remain
unresolved. Telemetry does not enter candidate identity. The exact committed
main-agent integration now passes; proposer persistence and survivor-only
identity, internal deduplication, and three-database status follow it.
The direct scalar F/R proposer also has a separate persistent-worker candidate:
one worker returns exactly the same proposal documents as two complete
one-shot requests while reducing the current observed Vec(Z2) F-then-R wall
time from 23.84 to 12.14 seconds. The worker remains untrusted and process-local.
The ordinary discover path now publishes a request-specific durable intent
before dispatch, archives the complete batch before a terminal, and records
request completion separately from worker lifetime. A worker failure leaves a
reopenable nonterminal intent and operational-unavailable result; it cannot
become an empty batch or scientific negative. The production test forbids the
one-shot proposer and observes one proposer plus one verifier worker. This
boundary prevents an execution optimization from silently rewriting causal
archive evidence; identity, novelty, promotion, admission, and release remain
the next scientific stages.

The global execution priorities are therefore not the numeric order of the
external-benchmark dependency list below.  That list orders work *inside its
own lane*.  Current cross-lane priority is:

| priority | active outcome | stop/review boundary |
|---|---|---|
| E0 | finish the rapid-search vertical: run the real four-plus-four LLM calibration when a provider is configured, continue deterministic symmetry-family construction meanwhile, and retain only complete exact `N/F/R` that pass the ordinary verifier and identity/equivalence path; close planner-selected Z5 pairs as the smaller opening preflight, then extend the accepted shared backend boundary to the selected Z14 execution, freeze its controlled execution/profile/resume budget, and open the source-blind `Z14+14` target | neither an unconfigured model, unfinished R4/external work, nor architecture migration blocks deterministic search development; unclosed Z5 equivalence still blocks the selected Z14 long call, and no partial proposal, one pair, or calibration permits method advantage, rank-eight widening, novelty, or release claims |
| E1 | conservatively rerun A1 differential level 13 after importing only complete levels 5--12; improve solver, verifier, observability, and equivalence from real A1/R4/Z5 and bounded-pilot evidence while the two retained immutable R4 computations continue | accept only exact-output/equation-preserving changes; no live run is patched, no incomplete A1 level is reused, and no nonterminal R4 arm selects production policy |
| E2 | advance complete source-owned AnyonWiki/GHY/Kac profiles and the zero-unresolved external benchmark in parallel; advance the lane-neutral product comparison/release boundary only at its own dependency nodes, with construction-edge proposal, independent replay, admission/catalog closure, and P1/P2 integration kept distinct | neither line supplies proposal answers or blocks retaining a narrower exact category; each grants only its selected claim, and a proposal edge is never an admitted product edge |
| E3 | attach claim-selected assurance, three-database status, and common-writer admission to selected exact internal identities | no status or product claim is inferred from local validity, a name, same rank, same `N`, or a nonempty relabelling fibre |
| E4 | scale category windows and symmetry manifests using measured terminal yield and complexity | retain deterministic coverage owners and a deterministic proposal exploration floor; no observed subset becomes a permanent cap |
| E5 | freeze rules/trust, repeat clean genesis plus complete post-freeze benchmark, and activate Stage I | activation remains the conjunction of one selected exact discovery and the repeated zero-unresolved product/benchmark gate |

The E0 Z5 closure now has a thin deterministic selected-partition planner.  It
derives stable category-v2 subjects only from complete verifier-positive roots,
accepts only terminal exact pair dispositions, and requests one missing pair
at a time in canonical subject order.  Completion delegates to the existing
category-v2 scope and partition validators with a sufficient sparse proof:
connected equivalence edges within every class and direct distinctness between
all class anchors.  It adds no equivalence algorithm, global quotient, generic
resume framework, or lifecycle authority.  Its production entry additionally
requires every root to bind the same canonical frozen inventory and exact
coverage of its declared contiguous ordinals and coordinate keys before the
generic planner may return a pair.  Focused fail-closed controls pass.  The
clean-`409efdeb` real call now deeply reopens all ten positive roots and the
corrected 1-versus-10 edge.  It returns `PAIR_REQUIRED` with no partition and
selects survivor 10 versus survivor 7 as the first complete-scope request.
The earlier eight-root 10-versus-5 request remains diagnostic only.  See the
[complete-inventory review](reports/z5-complete-verification-inventory-and-next-pair-2026-08-28.md).

The disjoint Z14 control surface now begins with a read-only Python selected-
target binding rather than an execution framework.  It reopens the exact
125,205 frozen bytes, checks their SHA-256, domain-separated artifact ID,
existing schema, source firewall, six cyclic unit parameters, 36 branches,
and 239-per-branch/8,604-total residual denominator.  Focused real-Z14,
generic-Z5, mutation, canonical-byte, and direct-file controls pass.  Julia
still owns exact algebraic target re-derivation.  The accepted shared process
adapter has one qualified v2 proposal consumer but the Z14 execution consumer
and budget remain unopened; no Z14 solver call, scientific verdict, or resume
authority follows.

The shared exact-verifier progress callback now exposes its already measured
elapsed time as a typed nonnegative field as well as retained display text.
The existing read-only watcher has an opt-in finite-loop view that reports the
exact completed denominator together with whole-trajectory, trailing-half,
and trailing-quarter rates and linear remaining-work projections.  It never
parses old human-readable messages to manufacture typed history, assumes
uniform equation cost, or grants liveness, verdict, resume, execution, or
lifecycle authority.  Focused Julia/Python and cross-process controls preserve
the exact scientific output.  Existing immutable Z5/A1 attempts remain bound
to their original progress bytes; this successor is for later run identities
and the Z14 observability preflight, not a live-run patch.

The release nodes are likewise cumulative rather than rhetorical: an untrusted
proposal; a complete verifier-positive presentation; an exact internal
identity/equivalence result; a claim-selected assurance and optional external
status; admitted current-view membership under released rules; then repeated
clean-genesis/product activation.  No earlier node is called a released
category database.

The following numbered list is the complete external-benchmark/product
dependency order that proceeds beside E0--E1:

1. Complete the scientific-field inventory and native profile for every record
   in AnyonWiki, GHY, and Kac. Treat the existing 3,848-record stream as valid
   dispatch/source-local evidence only. AnyonWiki's 353 based-ring detail pages
   are the first active closure: their exact section inventory is finite, their
   page tree is now source-bound, exact integer N is implemented, and the
   complete N-derived structural layer now passes under two implementations.
   Retain the now-passing complete factorized coordinate fibres for all 172
   upper-central transitions and their 47 multi-transition chains; do not
   choose a unique map or promote ring-display tokens to name truth. Retain the
   passing two-path certificates, 350 sibling controls,
   exhaustive relabeling census, and `PENDING` dossiers for the 3 grading-table
   candidates; perform human review together before any external-error verdict,
   then pass any reviewed result through the still-open record assembler.
   Retain the passing two-engine Frobenius--Perron comparison over every page:
   3,061 exact symbolic matches, 6,142 strict unique-nearest decimal matches,
   and ten exact symbolic conflict candidates. Retain the passing source-bound
   primary and independent candidate certificates, their complete 353-record
   projections, and ten historical `PENDING` dossier bytes. Retain the accepted
   assertion-scoped human review and the passing exact-document-bound successor
   events, reminted dossiers, and ten `OPEN` receipts without assigning record
   disposition. Release the still-blocked closures only through separate review.
   Retain the passing 46-record lossless SL2 source-occurrence replay and the
   [accepted S/h source-semantics decision](reports/anyonwiki-sl2-source-semantics-decision-2026-08-18.md).
   Retain its passing versioned exact equation profile and source-evidence
   binding. Retain the corrected Python/SymPy and separate Julia/Nemo exact
   source parsers and their complete current-domain process-local join under the
   [science-audited exact-parser design](design/anyonwiki-sl2-exact-source-parser-and-replay.md),
   including the independently exposed
   [canonical-root correction](reports/anyonwiki-sl2-canonical-root-order-correction-and-independent-replay-2026-08-18.md).
   Retain the complete exact primary PARI/GP-or-SymPy validity candidate and
   separate Julia/Nemo replay. Their frozen current 46-record campaign now
   exact-joins all 97 physical `S` blocks and 410 `S+h` pairs, retaining 382
   proved self-consistency candidates, eight exact refutation candidates, and
   20 typed-unresolved data at assertion scope. Retain the implemented exact
   standard-EGNO plus dual-first-index product projection, its separate Python/
   SymPy replay, the two complete unit/dual-preserving relabelling-fibre
   algorithms, and the exact two-path `S+h` comparator. The first real source
   sentinel covers the `h=-1/4` row with the central-charge-seven anti-semion
   and the `h=1/4` row with the central-charge-one semion and rejects both
   crossed pairings exactly. Retain the passing live-execution join between the
   actual causal product projection and exact primary/independent source-parser
   executions; the source becomes available only after the source-blind package
   and projections freeze. Retain the now-passing explicit current source-blind
   product denominator and complete 46-record/410-assertion process-local
   comparison: 780 exact comparisons over 41 complete fibres give two covered
   assertions, 388 with no isomorphic based ring in the current product
   denominator, and 20 typed source-exact-datum unavailable states. Preserve
   the optimized one-worker/prepared-data/prepared-fibre execution only under
   its full identity; it changes no denominator or mathematical result. Expand
   the source-blind product capabilities and close the 20 source residuals
   rather than shrinking either denominator. Add an assertion-admission artifact only when a real downstream
   trust or assembler consumer requires it; do not interpose a wrapper that
   merely renames this process-local candidate. Keep every downstream result
   unresolved until the applicable implementation and evidence gates pass;
   neither an exact assertion match
   nor a targeted refutation is a database-error or record-disposition result.
   Complete five manual/positive categorification claims, seven multiline
   character grids' numeric semantics, and every
   remaining exact page comparison. The
   passing 353-page candidate is an inventory boundary, not source truth.
2. Implement and independently verify every exact derivation, precision model,
   identity/equivalence decision, compatible fibre, multiplicity/refinement
   route, and source-shaped comparison demanded by the complete profiles.
   Share exact derivations across repeated source presentations; never shrink
   the scientific denominator for runtime or memory.
3. Retain the passing source-local replays, exact 3,848-record selector, and
   process-local selected-native composition without promoting them to native-
   profile reproduction. Complete ADR 0045's normalized negative
   proposition/certificate/applicability framework around the passing narrow
   noncommutative-N v2 `OPEN` item: close all six admission blockers, release
   the required source inventory and component/runtime closure, add further
   proof routes only when demanded, and implement the five-disposition
   assembler. Every assembler input must retain
   the exact selected occurrence, source-local replay, and authority ceilings;
   GHY's 657 current annex profiles never enter the union.
4. Freeze the typed clean-product and external-validation subject schemas and
   deterministic claim-scope compilers by explicit human decision. Until then,
   retain legacy v1 for its historical all-entry proposition and keep the
   claim-scope candidate non-launchable; never hand-author roots or edges to
   obtain readiness.
5. Preserve both passing common-writer controls: the single-package Vec(Z2)
   baseline and real rank-one two-package generation-two extension. Add
   release/bootstrap while retaining the passing package-bound category
   unsupported-profile `INDETERMINATE` no-write route; symmetry package
   routing remains a separate qualification task. Human-review the L0
   category-census, L1 full-scientific-product, and L2 evidence-adequacy
   equality policy before implementing the read-only lineage-independent root
   for repeated clean-genesis comparison; never call a weak category-only match
   the same full DB. Rerun no category algebra in state.
6. Retain the passing A1 primary, separately implemented local-validity, and
   candidate two-path C6 assurance join plus independent C7 four-member
   identity partition. Retain the proposal-only generic construction-edge
   adapter without treating it as admission. Bind the existing independent A1
   construction-membership replay to the exact same category outputs, assemble
   the complete four-edge selected scope through `atlas_edge_catalog`, resolve
   conflicts and scientific admission, then establish ADR-0050 P1/P2 edge
   adequacy. Add transitive release closure and release qualification only
   after those propositions close. Route A1 levels 1--4 through the common writer and
   reproduce the level-1 cross-path without either coordinate serving as the other's
   answer key. Qualify each distinct based-ring/rank member; do not fabricate
   the category coordinate's one-shared-F-family quotient shape.
7. Resolve the exact product domains needed to cover every benchmark
   assertion. Close the currently exposed 116 compatible-N fibres and 22 rank
   memberships, but treat the rank-at-most-6 census only as a diagnostic
   subset. Determine multiplicity and solver/refinement requirements from the
   complete scientific profiles, using category and symmetry construction
   domains together where appropriate. Implement every matrix solve,
   equivalence, quotient, and L0 capability those exact domains require.
   Complete online-source authentication, GHY residual adjudication, Kac
   construction/query links, claim-required ribbon/compatible-unitary
   profiles, scientific references, and no-ingest route qualification. No
   observed subset maximum becomes a permanent cap.
8. Freeze the exact rule, profile, category-window, symmetry-family, source,
   and Kac-query scopes needed for the first Stage-I product slice. Perform the
   rule-evolution human decision only after code and adversarial evidence are
   ready.
9. From an empty product state with every external source unavailable, run all
   released category windows and symmetry manifests through the common writer.
   Prove exactly-once uniqueness under the released equivalences and freeze the
   product before any external comparison.
10. Against the frozen product, reproduce or rigorously disposition every
   authenticated scientific assertion and record occurrence in the complete
   three-source union at its native profile. Positive/value assertions consume
   exact product subjects; logical
   negatives consume released exact-negative certificates for identical
   propositions. Report exact mappings, compatible fibres, scientific-error
   dossiers, and source-integrity outcomes as distinct stronger claims;
   external bytes cannot patch the product.
11. Close every in-scope residual without lowering the evidence bar, repeat the
   complete clean genesis and post-freeze union validation, and activate only
   after this scientific benchmark gate closes.
12. From E0, in parallel with steps 1--11 rather than after them, make category
   discovery and exact equivalence primary development work in both category
   and symmetry coordinates, using
   the already profiled source-blind hot path. Every ordinary candidate
   receives one complete run of the qualified canonical verifier. Retain exact
   valid candidates immediately. A selected `THREE_DATABASE_UNMATCHED`
   promotion additionally requires new internal identity, exact three-
   database category-reference disposition, and exactly the assurance profile
   frozen for that claim; no generic first-discovery label adds an independent
   route. Literature-informed, heuristic, and AI proposal methods may add
   candidates but never validity, exclusion, or coverage authority. No
   literature-completeness audit or agent-search tag is a promotion
   prerequisite. Treat proposer method and mathematical coordinates as
   independent experimental axes: first pair deterministic and LLM-guided
   proposals inside the same symmetry stratum, count only complete exact
   `N/F/R` terminal outcomes as category yield, and report proposal share
   separately from expensive-verification resource share. The matched pilot's
   equal slots are a control rather than a permanent LLM allocation; any later
   adaptive allocation retains a deterministic exploration floor and uses only
   terminal, source-blind, resource-accounted outcomes.

The additive current88 reader remains a valid, explicitly scoped archive/
current-provenance obligation. Finish its Layer80 successor only when a
selected release/archive claim consumes it; it is not ahead of the causal
writer, symmetry, external-native, or discovery paths merely because it is
older.

Rank-8/9 enumeration, universal high-rank census, every symmetry family,
unselected matrix-quotient generality, a permanent AI proposer, whole-history
unreleased compatibility, and generalized adversarial infrastructure remain
valuable successor work unless a frozen union, released manifest, or selected
discovery claim pulls them forward.

## 6. Detailed implementation and dependency record

> This section preserves the accumulated point-in-time implementation record.
> Its open items are classified by the authoritative section 5; a historical
> statement that called an item universally blocking does not override the
> selected claim's actual proof dependencies.

**Inside Stage I Track T — the historical I.b calibration is preserved, but object-level I.b
re-closure and I.e/I.f/I.g remain open** — the pivot from *"prove the
instrument is right"* (the validation chapter; the v2 re-verify + convergence wave + FINAL
report close it) to *"the instrument produces OUR catalogue"* (the production chapter; the
S-track).

### 6.1 Claim-gated todo classification

The former single blocking chain mixed five propositions. Use these gates:

- **Discovery:** needed to launch or close the current one-object discovery
  milestone.
- **Claim-required:** a hard admission obligation only when the selected
  versioned proposition requires that local profile or exact decision. Data
  presence and implementation reach do not by themselves trigger a stronger
  lane.
- **Census:** required for an exhaustive finite-window or symmetry-family
  coverage claim.
- **Genesis:** required for the final own-canon database and three-source
  validation, not for accepting an isolated discovery artifact.
- **Research/maintenance:** useful work with no independent scientific blocking
  authority; it becomes blocking only if it exposes a defect in evidence used
  by a claim.

This classification controls which computation a particular claim invokes;
it is not a release sequence. The current Stage-I theory product activates
only when both the discovery gate and the genesis gate close. Tasks in a
stronger census lane become production blockers only when the frozen release
manifest or external-union disposition actually requires their proposition.

One ledger item may contain more than one gate. The row splits its components;
the broad task identifier must not be used to make the stricter component a
universal prerequisite or to make the later component disappear.

**2026-08-02 `T-SV-EXEC` checkpoint.**  The unchanged pre-CR-1
complete-envelope A1 oracle completed with exit status 0 after 47,118.08
diagnostic seconds; its exact source and runtime roots are frozen in the
[oracle report](reports/expanded-envelope-a1-oracle-freeze-2026-08-02.md).
No resource threshold or release authority follows.  The compact successor
now implements the complete post-oracle harness: an exact logical-envelope
bridge stores each distinct canonical identity once while retaining every
identity/reference occurrence, a non-invasive wrapper observes exactly one
unchanged final assembly and performs only coarse post-computation
persistence, and a public replay API can assert `fresh_process = true` only by
spawning a new interpreter.  The same child that reconstructs and compares the
complete old canonical byte stream extracts the validated seven-record N/F/R
claim projection, so the expanded assembly is not loaded a second time.

The scientific crosswalk applies only the declared `0 -> g0`, `1 -> g1`
bijection and compares the complete fusion tensor plus exact F and R logical
identities.  The current A1 receipt itself proves contract, fusion coherence,
and braided coherence for the same exact presentation.  It does not inherit
the old based-ring canonicalization, assurance/admission, claim-dependency,
state, or assembly propositions; the result explicitly denies total semantic
equivalence and census completeness.  Cheap exact comparison precedes the
larger Runtime closure.  The real current-side proposer/verifier/crosswalk,
Runtime-bound closure, new-interpreter replay, and durable archive composition
passes under the final binding.  A fresh process remains same-implementation
evidence, not independent implementation evidence.

The fixed registry has 30 profiles: 23 scientific/route profiles, five
interface profiles, and two transport-only complete-envelope bridge profiles.
The latter do not widen category or symmetry-family coverage.  Final candidate
bindings are profile registry
`2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262`,
v14 `4ed5662be779ea5606c60c09f3bd2595192e2f12b43bba9ba2ff9984f44a3cfb`,
effective-v14
`5406ec1c0b62b5760426d54165142960f8a1e21aeff5bcba71661f96a54abad2`,
and RuntimeContract-v2
`cbcae466278f639e33e110f09df45e22407e599323abade005789fbc9eaceb68`.
Focused v14/effective/runtime, capture, fresh-process, crosswalk, and
differential controls pass.  The no-timeout actual frozen-oracle capture and
combined differential have now also passed: the unique 6,942,387,135-byte old
assembly was compared completely; the current 93-artifact Runtime archive
replayed; and the exact A1 level-1 N/F/R plus local-coherence crosswalk agreed.
The result claims neither total semantic equivalence nor census completeness.
A standalone Julia implementation has subsequently resolved all 121 old
archive artifacts and 586 dependency occurrences and compared the complete
old stream exactly under receipt
`complete-envelope-a1-independent-replay-sha256-76df79cf5608ff11c5b337b772d7acf9028d064d76192b81d7175602c8e89784`.
That receipt is independent evidence only for the old CR-1 closure and
round-trip proposition.  A source-bound successor Julia implementation now
validates the other 22 exact-JSON profiles, exact embedded references and
route cross-document relations.  Fresh current-A1 and representative-scalar
runs published receipts
`cr1-independent-archive-replay-sha256-2cb8d39be4945dd268fa275f3ebbffeed037297ce484f73a73286b7f4aa2c98c`
and
`cr1-independent-archive-replay-sha256-5063cfc2ba4dfd8af72b5e5151884ed69a7c6ee76f70195a8a44e5a94a928568`.
Together with the historical bridge replay they exercise all 30 fixed
registered profiles; see the
[fixed-profile replay report](reports/cr1-independent-profile-union-replay-2026-08-03.md).
Released component/runtime and environment authority and human immutable
activation remain later component gates.  The guarded-writer review is
already complete: a CR-1 archive is not an admitted current view.  A tested
candidate now transports unchanged scalar and A1 receipts into exact complete
`F -> R` presentation-evidence records with no category algebra and no
scientific-claim, subject, equivalence, admission, state, writer, release, or
product authority.  The receipt-backed successor now also binds those records
to canonical based-ring context, computes only C7, closes the immutable
30-plus-7-profile exact-byte graph under RuntimeContract-v3, and emits
support-v3 plus primary-only claim-v2.  Scalar two-receipt and A1
shared-receipt verticals both pass the unchanged-oracle differential, fresh
`SP2`/`XR2` reconstruction, exact occurrence/byte preservation, collision
controls, and v1 claim-key/N-parent compatibility.  These artifacts remain
non-admissible.  A process-local independent C6 executor now passes the
scalar two-process and A1 shared-process mathematical controls under a
domain-separated runtime-v2 attestation, including exact transport,
implementation-independence, mutation, and collision checks.  Its separate
ten-profile overlay preserves the immutable 37-profile base and closes a
47-profile exact wrapper graph under source-bound component/effective-v17
and RuntimeContract-v4.  Scalar and A1 fresh no-algebra resolution,
dependency/substitution controls, and released-authority rejection pass.
A separate two-profile assurance overlay now preserves those 47 descriptors
exactly and closes a 49-profile composite graph.  It fully validates primary
claims only under their native 37-profile registry and C6 wrappers only
under their native 47-profile registry, requires fixed Runtime-v3 and
source-bound Runtime-v5 process-local capabilities, then performs only exact
cross-lane joins and fresh no-algebra replay.  Scalar and A1 pass, while a
scalar-primary/A1-C6 cross-route join, raw Runtime-shaped input, collisions,
missing runtime, invented native N/context evidence, and old-admission
acceptance fail closed.  The composite remains explicitly non-admissible.
An exact-byte-keyed static-import syntax cache subsequently reminted every
source-bound descendant and passed the complete scalar/A1 differential in
1229.59 s without changing either registry identity, mathematics, rejection
control, or authority; Runtime-v4 import/identity validation remains a
separate measured control-plane cost.
A separate nine-profile native overlay now preserves all 49 assurance
descriptors exactly and closes a 58-profile graph.  It validates complete
Atlas subject/context records, their candidate receipts and closed manifests,
the exact logical N and based-ring endpoints, and the complete pullback plus
`Aut(N)` action before separately binding assured F/R claim validation.
Scalar two-receipt and A1 shared-receipt routes pass source-bound construction
and fresh no-algebra replay; cross-route evidence, partial automorphism data,
manifest substitutions, collisions, missing runtime, raw Runtime-shaped
inputs, and old-admission parsing fail closed.  The full diagnostic completed
in 1,836.18 s with maximum RSS 1,137,360,896 bytes and no swap; these are
measurements rather than scientific limits.  The 58-profile result remains
non-admissible and grants no category-identity, equivalence, release,
current-view, writer, or product authority.  The new candidate-admission
version, released runtime/environment and immutable-rule review, exact
category-canon membership, event/current-view and post-admission folds,
common assembly, and the single guarded writer remain separate Stage-I
product-integration gates.
A separate four-profile candidate-admission overlay now preserves every
58-profile descriptor exactly and closes a 62-profile presentation-level
graph. It admits either one exact F validation or one exact F-to-R chain;
each manifest row directly binds level, receipt, and target validation.
Scalar two-receipt and A1 shared-receipt routes pass source-bound
construction and fresh 62-profile no-algebra replay, while cross-route
parents, R-without-F, duplicate receipts, missing target/runtime, raw or
forged capabilities, source-media substitutions, collisions, old admission
parsers, and every predecessor registry fail closed. The full diagnostic
completed in 2,316.65 s with maximum RSS 1,137,967,104 bytes and no swap;
these remain observations rather than scientific limits. This closes
validated-presentation candidate admission only. Exact equivalence and
category-canon membership, released admission/environment, event/current
view, common assembly, immutable activation, and the guarded writer remain
open and must not be inferred from the 62-profile result.
A separate four-profile category-membership overlay now preserves every
62-profile descriptor exactly and closes a 66-profile candidate graph. It
joins each admitted F or exact F-to-R presentation chain to the complete SP2
identity already reconstructed by the native C7 evidence; it neither mints a
second category identifier nor reruns category algebra. F uses
`equivalence@v1`, R uses `equivalence@v1-joint-fr-gauge@2`, and every R
membership must project to the exact retained F envelope. Scalar two-receipt
and A1 shared-receipt routes pass F-only and F/R construction, fresh
66-profile replay, complete-envelope and occurrence accounting, collisions,
missing dependencies, ruleset and parent mutations, cross-route joins, raw
or forged capabilities, false authority, and every predecessor registry. The
full diagnostic completed in 3,547.80 s with maximum RSS 1,147,060,224 bytes
and no swap; these remain observations rather than scientific limits. This
closes candidate membership in one exact category identity class only.
Independent C7 assurance, the released equivalence/identity/component/runtime
and environment bundle, current-canon membership, uniqueness/novelty,
claim-selected C8/global quotient, event/current-view folds, common assembly,
immutable activation, and the guarded writer remain separate gates. C8 is not
inserted into the single-candidate discovery path unless the selected claim is
a census or finite-family quotient.

A further four-profile independent-C7 overlay now preserves every 66-profile
descriptor exactly and closes a 70-profile candidate graph.  Its separately
bound 65-file mathematical implementation enumerates the complete
canonical-label minimizer fibre without a cutoff, independently reconstructs
the F and joint F/R character matrices, uses the Python/SymPy saturated-lattice
backend rather than the primary Julia/Nemo orbit kernel, and evaluates every
exact monomial through an isolated Julia driver.  The completed run bound
Component-v22, effective-v22 and Runtime-v9 semantic digests
`99455ce930cfcc85acf5280c7460899954102320ecc8bf4912c597295e12956c`,
`acabffef631ace742410df35a51250471f99b7aa82a1d50fb5e9fd734cd74dfa`
and
`abce249a53b239b243df27015515eecb937e153644d0d0fcad6d6bd2bc1a3416`;
the resulting registry is
`closed-artifact-profile-registry-sha256-61b3670874111b19da1d10a94cf1a6e9bc93a0869737c9cf31738721e2c8990e`.
Scalar and A1 routes pass construction and fresh 70-profile replay with every
primary C7 entrypoint poisoned, exact runtime attestation, cross-route
rejection and complete authority controls.  The diagnostic completed in
6,957.25 s with maximum RSS 1,144,094,720 bytes and no swap; these are
measurements, not limits.  This closes only candidate independent-C7 assurance
for complete multiplicity-free scalar/A1 presentations.  Genuine multiplicity
remains fail-closed to `equivalence@v2`, and immutable release of the exact
equivalence/identity/component/runtime/environment bundle, normalized
membership edges, category canon, uniqueness/novelty, current view, common
assembly, final frozen replay and the guarded writer all remain open.  C8 and
global quotient remain claim-selected for family or census completeness.

**2026-08-05 exact-input and symmetry-origin correction checkpoint.** Three
exact-input or candidate-soundness defects were closed without expanding scientific
authority. The independent matrix-F path now checks every explicit
strict-unit and unit-forbidden coordinate before canonical projection; an
inconsistent Rep(A4) unit block is rejected by both ordinary and independent
F/R verification. The based-ring predicate now promotes every admitted
coefficient to arbitrary-precision arithmetic before checking the axioms; a
real machine-overflow false positive is `DISPROVED`. Normal spec loaders still
require machine-addressable multiplicities, so beyond-machine coefficients
remain an explicit input-capability gap rather than an end-to-end supported
route.

An additive `spine-origin@v2-candidate` retains v1 symmetry/L0 provenance and
binds exact F, joint F/R, and R-to-F-parent identities. The level-1 A1 control
mechanically rejects the other three categories with the same based ring. A
first draft's caller-selected full-category callback was rejected as unsound
even at candidate scope; the adapter is now fixed in-module and an echo
validator cannot be injected. The v2 record remains authority-free. Released
symmetry provenance still requires a source-bound post-independent-C7
promotion, immutable component/runtime closure, typed failure semantics, and
human rule review. An exact F/R, R-to-F-parent, presentation, or source-binding
mismatch may terminally refute only the origin-binding claim; unsupported,
runtime, resource, or missing-component failures remain nonterminal, and no
origin outcome refutes the category itself. Category validity is not
conditional on a symmetry origin, and the promotion must consume existing
category receipts rather than repeat C4/C5 or primary/independent C7. The
correctness fixes changed two files in the 65-file independent-C7 mathematical
closure. Candidate component-v22, effective-v22, and Runtime-v9 have been
mechanically reminted to
`2ceefedebadbadfa95aed30424b099af4c8404432fff5b9ff7c086b45028ab9e`,
`e5b5ec0458f5d9339c5fab5cf0517caaaf3abd2cdc833773d4da209496f54399`,
and
`20ec142bb2f1309593978cb369d936b29c46b1a22f317d07331c2878df77ca34`.
Fresh compilation of Runtime-v3 through Runtime-v9 reproduced every candidate
byte for byte and every registry validator accepted its corresponding
candidate. The fresh affected scalar/A1 70-profile replay under those bytes has
now passed in 7,196.38 seconds with maximum RSS 1,143,291,904 bytes and zero
recorded swaps. Both complete candidate verticals passed, primary-C7
entrypoints were poisoned during independent replay, and cross-route evidence
was rejected. The earlier 6,957.25-second execution remains evidence only for
the preceding closure; it was not transferred to the remint.

An additive candidate-only A1 construction-to-category binding is now
implemented and adversarially audited. It can issue a process-local credential
only after freshly replaying that complete source-bound 70-profile closure,
then binds one candidate instance of the accepted
`internal_category_construction@v1` profile to one exact joint-F/R category
output. Its operational receipt replay and passive MC-5 projection are
exact-byte joins and rerun no category algebra. The evidence root includes the
complete CR-1 manifest, A1 family and construction replays, F/R membership and
independent-C7 artifacts, Runtime-v8/v9, and the reminted effective/component
closure. It mints neither a validity verdict nor a second category identity
and every authority field remains false. The reminted integrated gate has now
passed: the A1 route issued the credential after another complete fresh F/R
independent-C7 replay, while the scalar route issued none; receipt reopen,
remint and passive MC-5 projection then passed with C4/C5/C7/A1 algebra
entrypoints fatal. The baseline completed in 7,926.21 seconds with maximum RSS
1,140,195,328 bytes and zero recorded swaps. The credential was process-local,
nonserializable and expired with the test process; no receipt, edge, rule or
product record was persisted or promoted. Additive MC-5 release and OR/SR
product wiring remain separate human decisions; v1 OR/SR semantics are not
silently reinterpreted.

**2026-08-06 current-byte qualification and release-identity checkpoint.**
The successor admission/session hardening now performs deterministic receipt,
manifest, assurance and local state/assembly joins before expensive replay,
without removing any scientific replay from a valid path. Runtime validation
and the admission proof DAG may be reused only under exact collision-checked
equality inside one process-local transaction. The A1 construction binding
may consume one nonserializable, one-use fresh-C7 observation only for the
same manifest and resolved closure; it cannot cross processes, closures,
levels or claims and is not independent evidence. The affected scalar/A1
70-profile vertical passed under the current bytes in 7,130.36 seconds with
maximum RSS 1,143,357,440 bytes and zero recorded swaps. A separate focused
independent-C7 execution passed in 374.67 seconds with maximum RSS
1,102,184,448 bytes and zero swaps. Both routes retained exact F-to-R
parentage, complete candidate admission/membership, primary-C7 poisoning,
cross-route rejection and all no-authority controls. These observations are
not scientific resource constraints.

The accepted release-identity rule is additive and versioned: authoritative
successor records will be newly minted v2 identities that bind their complete
immutable `candidate-evidence-manifest@v1` plus the released rule, component,
runtime, environment and replay basis. The manifest closes over the original
mixed-version candidate objects without relabelling them. No candidate
identity is mutated or
reinterpreted in place. The decision permits implementation of the released
vertical but grants no current-canon, uniqueness, release, writer or product
authority by itself.

Human review also accepts the narrowly scoped C7-reuse rule exercised by the
current-byte run. One complete fresh independent-C7 replay may produce one
nonserializable observation consumed atomically by the immediately following
A1 construction binding only for the same process, exact manifest and exact
resolved closure object. It cannot cross claims, levels, closures or
processes, cannot be consumed twice, and grants no independent or durable
authority. Fresh release and genuinely independent replay remain mandatory.

**2026-08-06 ADR-0042 scalar/A1 release-basis successor checkpoint.** A
science-first implementation audit found that the first successor draft had
hashed route-specific assurance into membership identity. That would mint a
second membership when an identical presentation was replayed by another
route or runtime and would violate MC-4 normalized claim/evidence semantics.
ADR 0042 now fixes four separate identities: route-independent mathematical
category identity; the pure presentation-to-category membership proposition;
route/runtime/evidence-specific assurance supporting that proposition; and
post-identity proposal or construction origins. Distinct equivalent
presentations retain distinct memberships to one category identity. An exact
duplicate presentation retains one membership while every assurance and
origin occurrence remains immutable and separately reachable.

The additive candidate uses identity registry v17
`f543ede0e609f5081fc6bf3c52c5b699c76d000fbff7ab6327a399caaef51e96`
and the scalar/A1-only 80-profile registry
`closed-artifact-profile-registry-sha256-5447e7b259dec77d6876ed04ff37633cb33d5a3650e3ff4d5c1187da51e07b81`.
Component v24, effective v24, and Runtime-v11 bind the exact selected sources
at semantic digests
`4cbb680861d054aa877f1deb37e07db7be6613d4d968470f9d8e1f4ccfd6103d`,
`719a6f425071be7a30d7a25ecdede2beb966f3467baafb0985a993b648f41ecd`,
and
`5d4d964f183f2a73476a9d916029d4a184bec116c314af0ada01c9a16445f3f5`.
The core, identity-domain, profile, effective-component, Runtime capability,
portable-root, collision, singleton-partition, and adapter boundary controls
pass. The first complete current-byte scalar/A1 mathematical vertical passed
every route-local gate and exposed the stale assumption that the real outputs
were one exact presentation. A corrected run then closed the right pair and
partition before exposing a test-only partition-wrapper field access. After a
focused schema control was added, the final current-byte vertical exited 0 in
7,534.18 seconds with maximum RSS 1,140,375,552 bytes and zero swaps. It proves
two exact-presentation memberships with equal complete category identity, two
retained route assurances, disjoint category/symmetry origins, one terminal
`EQUIVALENT` pair, and one two-member one-class one-proof partition, with all
cross-route evidence rejected and no downstream authority. These measurements
are diagnostics rather than limits. A separate assurance-qualified
pair/partition support proposition is still required before activation;
sibling assurance roots alone do not establish it. All records remain
candidate-only: immutable activation,
released roots and fresh assurance, current-scope closure, writer/product,
external-union, and genesis authority remain open. General matrix identity
and matrix release remain a separate lane and do not block this qualified
multiplicity-free scalar/A1 slice.

**2026-08-07 ADR-0042 selected-proposal origin-support checkpoint.** D11
Layer A is implemented additively and remains authority-free. Identity
registry v19 extends the unchanged v18 predecessor only with `ROS` exact
membership-origin-support and `ROQ` complete partition-coverage identities;
the 85-profile registry preserves every one of the 83 qualification profiles
and adds only those two support profiles. Python derives the complete owner
set for the exact selected proposal from the resolved CR-1 route source and
joins it through the exact membership/assurance/admission/primary-presentation
chain. No public API accepts an origin set, subset, digest-only replacement,
cardinality witness, or caller projection cache. The aggregate derives every
direct selected-scope obligation plus its exact `R`-to-`F` membership/
assurance parent and coalesces only an identical pair. The current scalar/A1
matched case therefore requires four typed `F/R` supports. A fresh Julia
process reopens
the fixed 30-profile CR-1 archive, independently validates the complete owner
map, requires the support root to equal the archive's assembly-selected legacy
root, and derives the selected subset without category algebra. The fixed
30-profile archive is the exact relevant CR-1 subgraph projection, not the
same manifest as the successor source closure. Its result and all assembled
supports explicitly lack scientific-construction, immutable-
activation, release, current-view, writer, and product authority.

The focused Python structural/adversarial controls and Julia selected-owner
mutation controls pass. This closes the candidate construction boundary only.
The complete current-byte scalar/A1 vertical through the sole 85-profile
partition-support root, a reviewed typed Julia replay binding, a successor
Runtime with authenticated package/bootstrap binding, and immutable activation
remain open. Runtime-v12 is a fixed predecessor and is not promoted in place.
Layer B symmetry/WZW/gauging/condensation construction edges remain separate
scientific propositions; neither Layer-A provenance nor its absence proves or
refutes one.

**2026-08-07 ADR-0042 assurance-qualification implementation checkpoint.**
The separate support proposition required by D7/D8 is implemented additively
at authority-free candidate scope. Identity registry v18 adds only the `RPQ`
and `RSQ` support domains. The 83-profile registry retains the complete
80-profile scalar/A1 release basis and adds one typed Runtime profile plus
pair- and partition-qualification profiles. Component/effective v25 and
Runtime-v12 bind the exact compiler, source closure, and fixed noncopyable
capability-bound adapter. The partition qualification is the sole final root;
it freshly resolves every exact membership assurance, every retained pair
proof and pair qualification, and the fixed Runtime without executing category
algebra. Missing, duplicate, crossed, unrelated, collision-bearing, or
caller-substituted support fails closed. Pure membership, pair, selected-scope,
and partition bytes remain unchanged.

The twelve-test fresh-process aggregate gate passed in 1,565.63 seconds with
maximum RSS 194,953,216 bytes and zero swaps. These observations are
diagnostics, not acceptance limits. This closes only the candidate
implementation blocker. Fresh released assurance, identical-presentation
multi-origin qualification, authenticated immutable identity/profile/
component/runtime activation, current-scope closure, common assembly, the
single guarded writer, product, external-union, and genesis authority remain
open. General matrix identity and independent matrix assurance remain a
separate lane. The full current-byte scalar/A1 vertical is a distinct execution
gate; focused support tests cannot substitute for it. That complete gate now
exits zero in 18,727.87 seconds with maximum RSS 1,138,475,008 bytes and zero
swaps. Both scientific routes, the common 81-profile and release-basis
80-profile closures, and the final Runtime-v12-bound 83-profile qualification
pass. Its sole partition-qualification root covers both exact membership
assurances and the retained equivalent pair proof without changing any pure
claim identity. These resource observations are diagnostics, not limits. The
fixed candidate Runtime still carries the current-byte activation blocker;
the external run is evidence for immutable review, not an in-place authority
change.

**2026-08-07 solver-verifier science audit; full-validation result recorded
2026-08-08.** Before the
changed 85-profile full vertical, the complete scalar/A1 chain and ADRs
0039--0042 were re-audited against correctness, accuracy, completeness, rigor,
and then efficiency. The audit preserves the proposition decomposition:
proposal, one-object validity, C6, admission, C7 identity/equivalence, C8
domain cover, membership, pair/partition, assurance, origin support,
scientific construction, and product authority remain distinct. It corrected
three material integration defects: every qualified R occurrence now brings
its exact F membership/assurance parent into D11; optional A1 Layer B runs only
after all Layer-A and crossed-route controls and performs its own immediately
consumed fresh C7 replay; and the centralized downstream no-category-algebra
guard now covers 31 solver, local-validity, C6, C7, ideal, and equivalence
entrypoints. The Julia projector now rejects a merely co-present legacy root
and requires the unique assembly/runtime-selected archive root. Focused
origin-support and Julia controls pass. No existing category verdict was
relaxed or invalidated. After three additional fail-closed integration findings
were corrected, the fourth current-byte full vertical for the exact rank-two
multiplicity-free scalar pair-4/A1-level-one fixture passed in 8,183.01 seconds
with maximum RSS 1,139,916,800 bytes and zero swaps. Its scope is not a
permanent rank, level, memory, or time bound. The complete
audit, nonclaims, efficiency analysis, and ordered path through immutable
release, production accounting, matrix/high-rank work, both scientific
coordinates of the production search line,
three-source route qualification, and repeated source-blind genesis are in
the [pre-full-validation audit](reports/solver-verifier-chain-and-plan-pre-full-validation-audit-2026-08-07.md).

**2026-08-06 category-v2 candidate implementation checkpoint.** ADR 0041's
first candidate milestone is implemented without collapsing its quantifiers.
Identity registry v16 and fixed validators keep the closed evidence manifest,
presentation membership, three-valued pair disposition, selected scope, and
selected-scope partition separate. Scalar category-coordinate and A1 symmetry
adapters share one membership profile, and SP2 joins their category class
exactly when their complete category identities agree without identifying
distinct exact presentations. The rank-distinct Vec/A1 level-one control remains as a negative
branch. The complete current-byte matched control now also proves that the
frozen source-blind `R2_001` pair-4 output and A1 level one retain two
exact-presentation F/R memberships, one terminal equivalent pair, selected
scope, and one-class
partition under all 81 profiles. Cross-route evidence is rejected. The matrix
adapter requires fresh persisted Julia replay before a terminal pair result;
this is not an independent implementation, a search miss remains
`INDETERMINATE`, and stable general matrix identity remains open.

The candidate closure now contains 81 exact profiles and is bound by
component/effective v23 and Runtime-v10. The profile registry and three
semantic digests are
`e504aa57fb037df0f3dd8936f7a2547d6fef33e003f649d5602e0e056ed20519`,
`b27ff5dddf390cc411d81e50c21a7917af636e65597088040aad70239eac9029`,
`f305ea9e12ca3ced4e0b647c81fbf967289746fab2922786cab357ab8ce34b4e`,
and
`f767bd74e97afdeb67f53e5180c669a61b1c6318d8819f45f58f5d767c2a55ee`.
Current-byte profile, effective-component, runtime, and fresh matrix gates
passed; the matrix path exercised terminal `EQUIVALENT` and `DISTINCT`
adapter branches in 171.41 seconds with maximum RSS 1,415,495,680 bytes and
no recorded swap. The complete matched scalar/A1 vertical passed from scratch
in 6,981.70 seconds with maximum RSS 1,139,212,288 bytes and no recorded swap.
It retained the predecessor 70-profile registry while allowing the closure
builder to supply the active compiled 81-profile registry exactly once; an
equal-identity/different-byte replacement remains a collision. Observed
running times and memory use are diagnostic data only, never scientific
cutoffs or release criteria.

The closing order is a partial order, not one global matrix barrier. First
freeze candidate implementation bytes and rerun the fresh matrix path plus the
complete scalar/A1 vertical; both qualifications are now complete at
authority-free candidate scope. The amended human scope decision now accepts
the first exact scalar/A1 route-scoped scientific unit: `complete` means
complete validation and identity of each admitted presentation, not a
scalar/A1 census or Stage-I product. A future matrix release must prove either
complete-N eligibility-domain disjointness or exact identity/equivalence
compatibility throughout any scalar overlap before matrix product membership,
future-DB uniqueness, or genesis. The accepted RU-A-prime release architecture
uses an exact scalar/A1 authority projection and separately derives the
authority-acceptance, execution-influence, exact-source, and artifact/typed-
occurrence closures; broader matrix and symmetry candidates remain preserved
without authority. The first authority-free implementation checkpoint rejects
the current 151-module adapter closure as that bootstrap because it reaches
Runtime-v10--v12 and the matrix adapter. The persisted descriptor snapshot and
a stdlib-only independent reader both derive the complete 85-profile typed
graph from one root with every authority false. A second exact binding and
independent reader account for all 170 callback definitions and 15 repo-local
defining sources, including factory-local functions and lambdas. Independent
callback execution is not inferred from this binding. A fixed direct compiler
now reproduces all 85 descriptors and 170 bindings without importing the
historical compiler, matrix adapter, or Runtime-v10--v12. Its static graph has
114 modules, 483 import edges, and 16 dynamic resolver sites; exact registered
resolution expands it to 120 modules and 17 entrypoint roots. The registered
projection has 284 files, while syntax finds 266 existing repository paths
and 68 reference-only gaps. No unresolved difference is called dormant.

The direct compiler plus 105 exact callback-definition seeds conservatively
reaches 911 functions in 77 modules through 1,883 resolved edges. It separates
1,245 exact runtime leaves from 2,740 unresolved dispatch sites. One
callable-parameter call is proved absent only under an exact `None` guard in
the positively resolved contexts; unresolved upstream dispatch prevents a
global non-reachability claim. Fixed propagation proves 101 file reads and 36
old-table omissions. The 86 fixed path names remain a separate evidence class;
12 old omissions have path-name but not target-byte influence. Twenty path
roles remain outside selected reads, 12 explained only by the separate CLI
graph and eight by neither selected nor CLI fixed-read proof.

The import-context audit separates 1,115 lexical imports into 1,100
module-initialization sites, one positively reached body import, and 14
not-yet-positively-reached body imports. Its selected graph has 114 modules and
478 edges. Seven hundred four selected initialization calls add 53 functions
outside the callback graph, giving 964 combined positive callables and 109
fixed reads with the same 36 old-table omissions. All 318 unresolved external
calls retain 19 lexical import associations: 201 stdlib roots in the audit
interpreter and 117 non-stdlib roots (`jsonschema` 115, `sympy` 2). Runtime
target identity, protocols, transitive package/native bytes, and environment
closure remain false. The ten exact main-guard calls remain a separate
six-entrypoint CLI capability with 13 reads, including 12 script-only residual
paths.

The conservative repository-byte envelope independently reconstructs the
mechanical union of the 284-file registered projection and all 266 path
references. It binds 352 exact files and 5,994,625 bytes: 86 registered-only,
198 common, and all 68 reference-only files. This fixed inventory is not an
execution allowlist or final source-occurrence closure. The standalone
component/effective pair binds the direct compiler, descriptor/callback/gap
evidence, and envelope; it resolves exactly one role/scope without v23--v25,
matrix, or Runtime-v10--v12 inheritance. A reviewed semantic seed fixes the
two accepted routes, F/R profiles and rulesets, complete-N multiplicity-free
eligibility, three adapter stages, exact route roles, four closure names, and
deferred claim classes without a rank or resource threshold. The direct
Runtime binds that seed, identity-v19, the stable 85-profile/677-edge graph,
and exact bootstrap bytes. Its known surface contains 126 local modules, 535
import edges, 16 still-open dynamic sites, and 298 mechanical paths. The
current content identities are
`scalar-a1-release-repository-byte-envelope-sha256-3d489025ca73f5da83acee44a48047698594cf382e2ce5543defb53e9c9fbc42`,
`scalar-a1-release-profile-component-sha256-f99e7c377826a3818097066bc2dca6fb6c2ea82f0e4713978040ef686bdba709`,
`scalar-a1-release-profile-effective-sha256-7ba276e2e5738888e6e8f0c13e6274bd1da96619221d7a7e3b1b03197b53a86c`,
`scalar-a1-release-semantic-seed-sha256-781c6482279072b745f20248da19bf0c85a7321a17fb68c9b531f92741e14a25`,
and
`scalar-a1-release-runtime-sha256-d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638`.

The successor mechanical authority-acceptance audit derives the ten Runtime
roots, all 85 profile nodes and 677 type-acceptance edges, all 170 callback
slots, both route-role inventories, all three direct adapter stages, and 179
selected instance edges from the observed terminal graph. It keeps profile
target unions, actual artifact occurrences, and scientific authority distinct.
Its identity is
`scalar-a1-release-authority-acceptance-v2-sha256-a1d752b9ec97c244447f6d3357364d2e09ef934974640f678f6dd9f937de373b`.
Independent positive-inventory receipt
`scalar-a1-release-authority-positive-independent-replay-sha256-73a126756cd08df8470dd832064ed0d803d7fe241377dc8a8c84687e9fe7350d`
reconstructs those Runtime/profile/callback/adapter sets, independently checks
the complete terminal graph's structure and profile typing, and exactly
matches the selected 179-edge subset. This closes the predecessor's missing
positive-set reconstruction, not the authority graph or artifact payload
closure: all twelve negative-boundary classes remain open for persisted
complete fresh replay, complete independent reconstruction is absent, and
every authority field remains false.

The post-Layer-85 correction now derives execution from the three adapters in
the reviewed semantic seed, rather than treating the narrower profile-compiler
audit as the full chain. Candidate
`scalar-a1-release-direct-chain-execution-sha256-11061b152e67fb1a5c99d116115e1547077b119fe9a1aef058828519210e4d4e`
binds 132 static modules, 138 registered-dynamic modules, a 389-file
mechanical repository safety union, 1,154 positive functions, and 3,587
unresolved dispatch sites without entering matrix or Runtime-v10--v12.
Independent receipt
`scalar-a1-release-direct-chain-execution-independent-replay-sha256-4c4d0b2ba415037df6963366c9ed19d438fb4fd923de9e145e063f43e777364c`
matches the static/import/registered-file sets, not the diagnostic call graph
or a complete execution/source closure. The exact status and next ordering are
in the
[post-Layer-85 four-closure audit](reports/scalar-a1-post-layer85-four-closure-readiness-audit-2026-08-10.md).
That audit now also records the phase correction: the three adapters are the
downstream acceptance roots, whereas the historical full vertical imports
Runtime-v11/v12 and computes their mathematical inputs first. The 389-file
set must not be enforced as a whole-release allowlist. The next closure step
is a direct full-release driver plus mechanically derived, independently
replayed phase boundaries for primary mathematics, downstream acceptance,
independent replay, archive/handoff, and package verification.
The first direct refactor now preserves the evidence-bound 83/85 projector
byte for byte and reconstructs the exact 80-profile ancestor in a separate
additive module. It excludes Runtime-v10/v11/v12, matrix pair/profile, and
historical downstream adapters from the 176-module initialization closure.
Its direct validation vertical is intentionally fixture-input-backed. At that
checkpoint, producer closure had to reuse the existing source-blind
`solve_category` whole-category phase
(two F and four joint F/R orbits frozen before A1 comparison) and add an exact
post-freeze handoff; the match-guided real-intersection fixture is not
whole-category producer evidence.  A later provenance audit clarified that an
already frozen release must use a no-producer transport/receipt interface,
whereas only a fresh causal run may supply ordinary proposal/CR-1 provenance.
That exact post-freeze interface is now implemented for replay of the promoted
release. It retains the complete promoted tree and campaign-manifest bytes,
projects only the route-local `cat`, mechanically rebinds every F/FR orbit and
verdict to exact result/comparison sources, and verifies all six category
siblings without creating solver request, normal-return, raw-engine, or
producer-origin claims.  The unique pair-4 scalar receipts enter a
no-authority transport summary; the independent A1 constructor alone retains
its ordinary current-byte, non-runtime-bound proposal CR-1. This is not yet the
fresh producer run or a
release-profile closure: the typed scalar transport successor, direct
downstream consumption, fresh causal `solve_category`, transitive
source/execution closure, and every authority remain open.  The reminted
end-to-end control completed in 269.95 seconds at 1,385,562,112-byte maximum
RSS with zero swap/block I/O; those observations are not scientific limits.

The separate fixture-input-backed direct entrypoint has now completed the
selected 80/83/85-profile release, qualification, and origin-support vertical
for both scalar/A1 routes, including four fresh independent Julia projections
and final A1 construction binding, while excluding Runtime-v10/v11/v12 and the
matrix candidate. It used 8,203.42 CPU seconds, reached 1,141,637,120-byte
maximum RSS, and performed no swap or block I/O. Its 19,675.68-second elapsed
time includes host sleep and is not a performance baseline. It neither
consumed the post-freeze handoff nor reran the N-only producer; composition of
the two passed checkpoints remains the next scientific execution boundary.

The predecessor direct Runtime ran the complete scalar/A1 vertical in 8,007.45
seconds with 1,138,065,408-byte maximum RSS and zero swap. The current
semantic-seed-bound `...d0658240` Runtime has now rerun the complete vertical
successfully in 8,394.56 seconds with 1,139,163,136-byte maximum RSS, zero swap,
and zero block I/O. Both real routes passed the old/direct output differential:
pure spec/category/membership output agreed, route and assurance evidence
reminted under the direct roots, and the unchanged old transform executed
against validated direct roots equalled every direct output and assignment.
The current run also passed the 80/81/83/85-profile closures, Runtime-v12
partition qualification, four fresh Julia archive projections, cross-route
rejection, and the separately ordered optional A1 Layer-B fresh-C7 one-use
construction binding. Current-byte route-output execution is therefore closed
at candidate scope only.

A later normal-return run durably published the exact terminal
`closed-artifact-closure-manifest-sha256-f9952be06b2c7437952c385f0cbab04e9fb0107f92fc2e8d798c5a30489b57e0`
archive object-first/root-last: 1,015 artifact payloads, 6,639 typed
occurrences, zero links, and approximately 36 MB on the observed filesystem.
It completed in 8,304.96 seconds with 1,146,798,080-byte maximum RSS, zero
swap, and zero block I/O. The files remain owner-writable, so this establishes
normal-return local retention and physical reloadability, not package
immutability or trust.

The direct-only fresh-process consumer then replayed that exact archive to
`scalar-a1-release-clean-direct-terminal-replay-sha256-b1509ceddcede1ddb0341cd8bf3453d7e702bd7f2f37b610f14e3662af9af3e6`
in 1,483.08 seconds with 187,596,800-byte maximum RSS, zero swap, and zero
block I/O. It compiled the direct 85-profile registry, validated all 1,015
artifacts and 6,639 occurrences, replayed qualification and origin-support
joins, recovered category-coordinate scalar and symmetry-coordinate A1
origins, and made every one of 31 registered algebra/search entrypoints fatal
(31 loaded, zero unguarded). This exact finite denial surface is not a complete
inventory of category mathematics, threads, subprocesses, hostile code-copy
paths, or execution influence. The receipt consequently keeps complete
algebra nonexecution, independent implementation/evidence, complete execution
influence, exact source-byte closure, portable package, out-of-package trust,
fresh release replay, and every authority field false.

The independent Julia reconstruction has now advanced additively from the
immutable historical 30-profile reader through the first seven successor
profiles. The 37-profile reader hash-checks every one of the 1,015 terminal
artifact payloads, generically validates all 6,639 manifest occurrences,
locally validates the 904 artifacts in its profile layer, and exactly
reconstructs their 822 typed dependency occurrences. It additionally resolves
both scalar and A1 adapter F/R chains through their source receipt, assembly,
state, runtime-root and legacy-root bindings, then checks the based-ring,
compact semantic-subject, C7, support and claim joins. The write-once candidate
receipt is
`scalar-a1-release-independent-layer37-replay-sha256-eb336e46b8144bea5d1c9d51c1f0bd663d54fc879334d3853cc3ac26a86ebaa9`.
The final archive replay took 10.05 seconds with 834,174,976-byte maximum RSS
and zero swap/block I/O; independent Python and Julia controls reconstruct the
same exact 904/822 subset from the committed terminal manifest and reject
reminted boundary mutations. This is not a C7-kernel mathematical replay, a
validation of the other 48 profiles, source-influence closure, full independent
release closure, packaging, trust, fresh release replay, or authority.

The additive reconstruction has subsequently reached the fixed 49-profile
C6-assurance boundary. The new Julia layer independently recompiles the twelve
added descriptors, validates all 24 added artifacts, reconstructs complete
N/F/R logical coordinates and deterministic matrix transports, resolves C6
wrapper/F-parent chains, and reconstructs primary/C6 assurance agreement. Its
cumulative terminal projection is exactly 928 artifacts and 1,557 typed
occurrences. The write-once receipt is
`scalar-a1-release-independent-layer49-replay-sha256-4b5ad2166860779530c9b4aa78bbdeb20f07765ad7a2d8a844a8fd45351c71b2`;
the final idempotent replay completed in 14.24 seconds at 980,893,696-byte
maximum RSS with zero swap/block I/O. Cross-language projection tests and
Julia reminted-join mutations pass.

This 49-profile result validates the archived receipt evidence but does not
rerun the C6 pentagon/hexagon kernel. It also exposes rather than hides a
historical scope restriction: the registered C6 transport validator requires
`multiplicity_free=true`, so the result is not evidence for general
multiplicity even though its coordinate indexing is `multiplicity@v2`. Both
facts are machine-readable false/nonclaim fields in the receipt.

The independent reconstruction first reached the fixed 58-profile native
N/context boundary. That additive reader recompiles all nine new descriptors,
validates 23 added artifacts, exactly projects 951 artifacts and 1,905 typed
occurrences, and reconstructs subject/relation/admission, complete-envelope
compatibility, and all four route/level claim joins. It independently checks
the complete based-ring axioms, rebuilds the canonical based ring, and proves
that the declared complete `Aut(N)` list is a tensor-preserving finite group
with the stated order. Its receipt is
`scalar-a1-release-independent-layer58-replay-sha256-f7d7fa4eff5fde19baf031598441420b0df061b4fd0e02961bd46578b6306d6e`;
the final driver replay completed in 113.15 seconds at 1,518,878,720-byte
maximum RSS with no swap or block I/O. It validates retained E3 evidence but
does not replay LRAT, and it does not recompute F/R category algebra,
solution-family exhaustion, or a global quotient.

The next immutable additive reader now reaches the 62-profile
presentation-candidate-admission boundary without changing any predecessor.
It recompiles four descriptors; validates one Runtime, four assurances, four
receipts, their Runtime-v20 source bindings, and both route-local F-to-R parent
chains; and exactly reproduces 960 artifacts and 2,212 typed occurrences. Its
receipt is
`scalar-a1-release-independent-layer62-replay-sha256-c3cb8a4026341885c1d941f3083b7903f06bfd714d6c1d323fb42642fb6f91c0`;
the final write-once replay took 170.74 seconds at 1,856,110,592-byte maximum
RSS with no swap or block I/O. The terminal archive contains no physical
candidate-admission-manifest instance. The receipt therefore keeps manifest
instance replay false, while separate synthetic F-only and F/R controls test
the validator and accounting. This layer establishes only exact
presentation-level candidate admission; category algebra, category identity,
equivalence, current-view membership, released admission, and every authority
remain false.

The additive 62-to-66 reader now reaches candidate category-identity
membership. It recompiles four descriptors and exactly validates one Runtime,
four assurances, four receipts, four manifests, and 340 new occurrences. For
both routes it reconstructs the SP2 identity from the semantic subject and
checks the exact R-to-F identity, assurance, and receipt projections. Receipt
`scalar-a1-release-independent-layer66-replay-sha256-4a964ef858e184a7360a081b9e5a6515eeddf921bfb26fd9317d08de2604aee0`
binds 66 profiles, 973 artifacts, and 2,552 occurrences. Its final write-once
replay took 226.41 seconds at 1,855,012,864-byte maximum RSS with no swap or
block I/O. A locally valid reminted R-SP2 identity with a different F
projection, crossed-route parents, and wrong receipt parents fail closed.
This does not rerun category algebra or establish global uniqueness, released
membership, current-view membership, or authority. The next immutable
successor consumes this 66-profile boundary without changing its meaning.

The additive 66-to-70 reader now reaches independently replayed C7 assurance.
It validates the four immutable independent-C7 profiles and their exact
10-artifact/414-occurrence surface, including the archived 65-file
mathematical source closure. Its separate Julia/Nemo path exhausts the full
canonical-label minimizer fibre, reconstructs the F and joint F/R character
matrices, proves each recorded canonical row-Hermite basis is the complete
saturated integer left kernel, reevaluates every invariant monomial in exact
QQBar arithmetic, and remints all four SP2 envelopes. Receipt
`scalar-a1-release-independent-layer70-replay-sha256-5bb09e7a9cbd1fe210449c1f90bfb50d73b395c5ee84a91aefc79092ac8ab02b`
binds 70 profiles, 983 artifacts, and 2,966 occurrences. Its final write-once
replay took 305.02 seconds at 2,146,172,928-byte maximum RSS with no swap or
block I/O. The exact scope is the retained complete multiplicity-free
scalar/A1 presentations. Multiplicity-bearing `equivalence@v2`, F/R category
algebra, solution-family exhaustion, global braiding or quotient computation,
C8, global uniqueness, release/current-view membership, and all authority
remain false. The next immutable additive boundary is 70-to-80.

The additive 70-to-80 reader now reaches the unqualified category release
basis. It recompiles ten descriptors and validates the exact
24-artifact/3,207-occurrence overlay: two embedded registries, two route-local
closed manifests, four canonical `spec@v3` transports, one recorded Runtime,
four route manifests, four assurances, four pure memberships, one pair, one
selected scope, and one scope partition. The Julia reader independently
matches each route closure to the layer-70 artifact/typed-edge projection and
reconstructs every spec from complete logical N/F/R coordinates. It does not
fold route or evidence into membership identity. The two route-distinct R
presentations are retained as separate memberships to the same complete
multiplicity-free mathematical identity, and the resulting one-class
partition proves exactly-once coverage only inside the supplied two-member
scope. Receipt
`scalar-a1-release-independent-layer80-replay-sha256-84080e10c8b23428f74e9d3de444fdefde02a8ce5f478544a927917f841b3e48`
binds 80 profiles, 1,007 artifacts, and 6,173 occurrences. The final write-once
replay took 306.74 seconds at 2,250,833,920-byte maximum RSS with no swap or
block I/O. This is not assurance qualification, proposal-origin support,
current/domain closure, census completeness, novelty, global uniqueness,
multiplicity-bearing equivalence, released membership, or authority. Continue
at 80-to-83, then 83-to-85, before proving exact equality of the four release
closures.

The additive 80-to-83 successor now independently reconstructs the candidate
assurance-support layer. It recompiles three descriptors and validates the
exact three-artifact/406-occurrence overlay: one Runtime with 388 selected
source occurrences and three typed root occurrences, one pair support, and one
partition support. Every selected archived source reference is recomputed from
its logical name and bytes; the base/effective/identity roots and terminal
profile alias are also checked. The Runtime loader remains one fixed external
bootstrap reference outside the archive and is therefore an explicit package,
trust, and source-closure blocker, not an implicitly validated component. The
support joins cover every member of the retained pair and supplied scope with
a matching candidate assurance and cover the retained partition proof with its
exact pair support. Receipt
`scalar-a1-release-independent-layer83-replay-sha256-a03c72045f9e704f9fe9bb6b09f5123da39d69a90e4756feb52a859534fa75b2`
binds 83 profiles, 1,010 artifacts, and 6,579 occurrences. It took 300.71
seconds at 2,198,814,720-byte maximum RSS with zero swap/block I/O. It does not
establish fresh released assurance, released qualification, independent
source-inventory completeness, source/execution closure, proposal-origin
support, current/domain/census/global claims, or authority. Two terminal
profiles remained at that checkpoint; the next paragraph records their
83-to-85 completion before exact four-closure set equality.

The terminal 83-to-85 successor is now complete. Its independent Julia reader
recompiles both origin-support descriptors and validates the exact
five-artifact/60-occurrence overlay: four route-and-level-specific
membership/assurance supports and one partition cover. It replays the full
route-local proposal-bundle owner universe, selects the complete owner set of
the route-selected proposal, rejects selected/unselected owner crossing, and
joins that proposal to the membership, C7, admission, claim/support, and
presentation-evidence records. The partition obligation set is derived from
the two qualified R rows plus their exact F parent membership/assurance pairs;
the four support rows must cover that derived set bijectively. Receipt
`scalar-a1-release-independent-layer85-replay-sha256-7c5b4299a30b99fbc46a735293b3b6e40a14701682901174c7bf27c388411e6c`
binds the complete 85-profile, 1,015-artifact, 6,639-occurrence terminal
projection. Its full replay took 315.47 seconds at 2,264,580,096-byte maximum
RSS with zero swap/block I/O. This is complete terminal-profile interpretation,
not complete release closure: operational proposal origin does not establish a
scientific construction edge, and released support, independent equality of
all four ADR-0043 closures, packaging, trust, fresh release replay, and every
authority remain false.

Sampling the cumulative full vertical also locates a real engineering hotspot
in repeated recursive exact-JSON canonicalization of growing prefix closures.
The 58-profile layer makes the cause concrete: only 23 new physical artifacts
add 348 occurrences, while canonical-identity references recursively embed
complete identities inside admission receipts and manifests, producing roughly
0.7--2.7 MB records that are repeatedly parsed and revalidated. This is a
successor-profile design debt, not permission to reinterpret immutable bytes
or skip a proof. A future non-recursive content-addressed successor must first
obtain exact Python/Julia byte equality, mutation and exception-domain
agreement, and archived-replay call counts; it must preserve every artifact,
occurrence, proposition, and fail-closed boundary and may not trade scientific
completeness for runtime or memory.

A stdlib-only exact selected-Runtime record reader now lets downstream joins
recognize immutable canonical bytes without importing or rerunning the full
Runtime/component/solver derivation; it exposes no Runtime capability and full
validation remains mandatory before execution. The no-authority execution
boundary
`scalar-a1-release-execution-boundary-sha256-9e3f1d7875a8741672546ed13b6192286f7102d0f8a3432b6baf7db380347d45`
separates orchestrator, untrusted producer, single-object verifier,
set/equivalence certifier, independent replayer, and typed join roles. It
requires immutable exact-byte handoff, full-binding-only sealed-worker reuse,
fresh independent/release replay, isolated Python/Julia invocation, no
scientific truncation, and NONTERMINAL resource stops. Enforcement is still
false.

The no-authority external-runtime observation
`scalar-a1-release-external-runtime-inventory-sha256-71737ef75c6c3e1a640652456d18a063ab5397adc9bbd7391de76d73417b1195`
now binds 15,298 entries in nine path-free logical roots, including
1,189,855,728 regular-file bytes. The Python partition retains every one of
2,808 installed-distribution file occurrences while keeping the nine
verifier-core distributions disjoint from the two producer-only SAT
distributions. Conservative whole Julia application, package, artifact, and
scratchspace trees and both native SAT-evidence binaries are also bound. A
fresh stdlib-only implementation independently rebuilt the trees and parsed
installed `RECORD` CSV files rather than importing the primary inventory.
This is a current-environment observation, not the portable package or an
execution allowlist. The venv control bytes are relocation-dependent, the
Julia selector is outside the selected direct runtime, excluded depot caches
are not proved unreachable, Julia Manifest-to-runtime reachability and native
loader/system-library closure remain open, and no source trust is inferred
from a receipt or digest. CPython 3.12 isolated startup with `-S` also requires
an explicit sealed dependency-root injection; that release mechanism is not
yet implemented.

Producer/verifier dependency separation and causal archive-aware handoff,
independently reconstructed authority-acceptance/execution/source/occurrence
closures, external loader/system bytes, portable package/trust anchor, fresh released
replay, and all scientific or release authority remain open. The
existing coding-agent Docker sandbox is explicitly not the verifier
release environment: it has agent API egress, optional persistent workspace,
a machine-local non-reproducible build contract, and default operational
resource stops. A later strict verifier profile may reuse only generic
digest-selection, empty-environment, read-only-mount, and fail-closed
mechanisms. The historical standalone CR-1 Julia replay's exact executable,
sysimage, package-tree, and native-library measurements are reusable closure
machinery, but its fixed inventory omits the selected Python runtime and is not
a portable package. The external trust record remains
undecided. Only after
that remaining choice may the lane add fresh
release assurance, newly minted closure-bound released
identity/profile/runtime authority, event/current-view folds, common assembly,
and the single guarded atomic writer without waiting for a general matrix
identity. No candidate object is promoted in place. In parallel, a released
matrix pair requires its own independent assurance, and a matrix presentation
requires a stable general identity before entering product membership or a
product partition. The combined v23/v10 candidate inventory must therefore
not be promoted wholesale; the release layer issues route-scoped capabilities
and fails closed on an
unsupported matrix route without reducing scalar/A1 authority. Frozen-byte
route replay still precedes external-union qualification and clean genesis.
No gate may infer authority from another claim type. Route-role completeness,
selected-scope uniqueness, census, current-view, writer, and product authority
all remain false at this checkpoint.

This checkpoint supersedes the time-sensitive “live”, “next”, profile-count,
Runtime-remint, A1-session, and pending-integration clauses in the historical
`I.e`, `T-SV-EXEC`, `T-SYM`, and ordered step 9 text below; those passages'
scientific claim decomposition and earlier evidence history remain in force.
In particular, the old `T-SV-EXEC` phrase that leaves category unsupported-
profile routing open is superseded by the passing package-bound scalar-F/R
router and its early no-write `INDETERMINATE` result. The exact six-member
category/symmetry package now also traverses that common route, and its
ADR-0050 two-clean development comparison closes P0/P1/P2 plus independent
P3 receipt mechanics. Release/bootstrap, edge adequacy, selected-tip
qualification, trust, and activation remain open.
The old `T-SYM` clause that stops before primary SP2, independent C6/C7, or
the C6 assurance join is likewise superseded by the candidate levels 1--4 C7
partition and exact six-member authority-free qualification/common-writer
traversal described in section 5; released category identity/admission,
immutable activation, and census authority remain open.

**Superseded 2026-08-21 discovery/reference status (retained as evidence
history):** the `T-DISCOVERY` and
`T-DISC-REFS` rows below retain their claim decomposition and evidence history,
but their “next/open” clauses are superseded. Exact commit `1508504` completed
the four-record rank-three campaign with 31 retained occurrences/20 semantic
subjects. Exact commit `d9f0fe3` completed the live 3,848-occurrence
source-bound scope/routing freeze, but not native-full replay or candidate
comparison. The predecessor action attempt at `8a2423c` rejected stale derived
invariant bytes before output. Exact commit `f3d5fdf` then passed the real
current-root bundle and factorized rank-two action: 2,745/655/426 available
AnyonWiki/GHY/Kac invariant artifacts plus 22 typed-unavailable GHY rows; all
34,632 occurrence pairs accounted exactly once; five complete labelled-N
fibres with mapping counts 1/1/0/0/1; 24,549 exact necessary exclusions; and
all other pairs explicitly not-applicable or unresolved. It produced no exact
positive, `THREE_DATABASE_UNMATCHED`, novelty, or lifecycle authority. Exact-
presentation work has now approved the braided-only common-mode A1 bridge, and
commit `30ac2e5` completes and focused-qualifies its occurrence-preserving
sparse overlay with independent audit P0=P1=0. Commit `65d46a8` connects it to
the explicit opt-in harness; independent harness audit also passes with
P0=P1=0. The real connected C7-to-
theorem-to-overlay integration remains unrun. Its two potential common-mode
theorem edges and two-slot delta inside unchanged 34,632-pair accounting are
qualified-route expectations, not an actual candidate match or database-fold
PASS. The complete
rank-four 10-record/214-row runner is focused-qualified and audited but unrun.
Kac canonical proof replay is reduced from 12 to four checks per record with
the scientific projection unchanged; the optimized real cohort is unrun,
while the older `feda521` baseline was still running after more than three
hours at this freeze and supplies no PASS. Search, the pending real A1
connected run, and Kac/high-rank feedback continue in parallel.

**Superseded successor through exact commit `4a58d3a` (retained as evidence
history):** watched-only Stage 2 is focused-qualified but unactivated, with its
existing 115-ring G1 limited to released-corpus/denominator and
`direct↔compact↔exhaustive` proof. The open claim-scoped 115-ring
compatibility-vs-watched wrapper differential is per-ring G2, not a repeated
G1; independent Julia, production switch, and optimized-real-Kac also remain
open.
The complete rank-three external action has now passed at exact clean
computation commit `b9cd285`: 31-by-3,848 = 119,288 occurrence pairs, four
exact-N groups of multiplicities 16/6/6/3, 592 factorized groups, and 16
complete-N fibres; candidate C4/C5/Julia-SP2 calls are zero. The braided-only
A1 levels-two--four decision/application is
focused-qualified over six exact GHY/Kac occurrences in three common-mode
pairs, with no candidate join or real C7 result. Preserve the old Kac evidence
before reclaiming that process's resources or scheduling a competing heavy
real job in the same pool; code, harness, focused, and isolated work do not
wait. The exact legacy level-two overlay successor is being implemented and
qualified against the passed rank-three dossier; real overlay and C7 remain
unrun. Level three requires the real rank-four result,
production-bound rank-four adapter/action implementation and qualification,
real rank-four three-database dossier, then overlay; scaffolds may proceed in
parallel. Once those consumers are ready, share one sealed real four-level
C7/handoff across the level-one and levels-two--four consumers.
Rank-five search may later supply the level-four candidate overlay. These
qualified surfaces establish no exact match, per-database fold, aggregate, or
`THREE_DATABASE_UNMATCHED` verdict.

**2026-08-29 real pointed-V4 proposal-method boundary:** exact commit
`aad50c27` registers one tool-free real-model kind whose response is exactly
four codes from the frozen eight-point pointed-bicharacter stratum. Duplicate
codes remain denominator slots. The accepted response and strict
`openai-compat` run manifest are frozen before the existing deterministic
constructor, ordinary verifier, second logical replay, and SP2 identity path
run against the same four-slot deterministic control. Terminal successes
retain complete exact `16/27/9` `N/F/R` presentations. Fake execution is a
hermetic harness control and cannot enter the real bridge. The contract and
materialization tests pass, but no real response or 4+4 runtime observation
exists, so there is no method advantage, permanent LLM share, category,
discovery, family-coverage, novelty, lifecycle, writer, or product result.
This missing external execution does not serialize deterministic search,
symmetry-family development, Z5 equivalence, or R4 diagnosis.

The `T-DISCOVERY` and `T-AI-PROPOSE` rows below retain accumulated historical
detail.  Their embedded eight-root/nonterminal-4-and-7 statements are
superseded by the complete-inventory checkpoint above: all ten roots now
reopen as `PROVED`, no selected partition exists, and survivor 10 versus 7 is
the production planner's next pair.  No other obligation in those rows is
weakened.

| Ledger item | Gate(s) | Reclassified obligation |
|---|---|---|
| `T-STAGE1-RELEASE` | Integrated activation | Umbrella only: both `T-DISCOVERY` and the repeated `T-50`/`T-45` clean-genesis gate must close, together with the two released scientific-coordinate manifests. The product is exactly once under its released equivalence; the external gate closes the complete native-profile record union and separately reports every proved exact category mapping. Its dependency list is not inherited by individual candidate checks. `T-STAGE1-PROD` was immediately superseded because it accidentally made all of `T-46` an unconditional release gate. |
| `T-DISCOVERY` | Discovery | Umbrella certified discovery campaign and current search mainline. Earlier exact rank-at-most-three identity, three-database comparison, and C7/handoff results retain their original limited authorities; the two retained `R4_005` exact-GB workers remain parallel and nonterminal. ADR 0051 makes replaceable source-blind proposals, complete exact profile materialization, canonical verification, and exact internal identity/equivalence the immediate loop. Exact commits `e014cb38`, `52ebc874`, and `bcb877c6` close the pointed-`V4` retained-outcome control and reduce duplicate identity-validation cycles from six to four to three without changing its scientific projection. At exact commit `785b4611`, the fixed 32-point campaign deeply reopened every complete `16/27/9` presentation and partitioned the selected cover into ten SP2 classes with 22 duplicate presentations and zero unresolved. The frozen review records `10/32` identity yield plus measured member/phase cost and selects the already frozen, unopened source-blind `Z14+14` target behind terminal `Z5+5` mechanical complete-`N/F` compilation, canonical verification, selected equivalence, and a separately frozen Z14 execution budget. Eight Z5 verification bundles (1, 2, 3, 5, 6, 8, 9, and 10) freshly reopen as `PROVED`; 4 and 7 have current-replayed compilations and active fresh canonical verifiers but remain nonterminal. At exact commit `e6b475d7`, the preselected survivor-1-versus-10 run retained a valid exact permutation-gauge witness but mislabeled its structured search as direct. Preserve it as historical witness evidence only. The qualified `f43d2c19` successor and fresh category-v2 handoff now close that pair edge; the ten-member partition still waits for positive survivors 4/7 and planner-selected comparisons. Proposed ADR 0052 adds a human architecture gate and shared Python/native-backend boundary before the first Z14 solver call without requiring the current Julia exact kernel to be replaced. Neither V4 nor incomplete Z5 therefore supplies a distinct-category count, method advantage, global census, novelty, admission, release, writer, product, or resume authority. The real generated-pair execution still awaits a configured harness but does not block deterministic work. The A1-dependent rank-eight route waits for its complete differential prerequisite; the active same-campaign continuation imports only complete levels 5--12 and reruns level 13 whole. Terminally audit R4 before selecting a production proposer backend, but do not wait for R4, benchmark, release, writer, or broad cleanup to advance disjoint search development. Literature informs proposal/theorem strategy but is not an admission gate or absolute-novelty denominator. |
| `T-DISC-CONTRACT` | Discovery launch (done) | ADR 0024, the claim/profile DAG, generic `theory-candidate@v1`, 52-entry claim-specific boundary disposition, and no-ingest `discovery-campaign@v1` are implemented and adversarially tested without changing `production-campaign@v2`. |
| `T-DISC-POSITIVE` | Discovery launch (done) | The candidate-scoped exact route accepts a complete claimed presentation only byte-for-byte after direct verification and may complete only a payload declared as partial constraints. Every miss or operational stop is unresolved; no negative, exhaustion, quotient, novelty, ingest, or writer claim is emitted. The stronger all-completions route remains unchanged. |
| `T-SV-EXEC` | Discovery + Census + Genesis infrastructure | ADR 0039 now separates coordinate-selecting solver requests, losslessly accounted untrusted proposal bundles, closed single-object verification receipts, set/equivalence certificate receipts, receipt state, and the guarded writer. Candidate schemas and a pure adversarial validator enforce four explicit solver quantifiers, path-free content binding, resource-inert scope, complete accounting of every already materialized presentation, cheap-exact trace order, exact-byte collision checks after content-address hits, full-binding reuse, distinct independent implementations, no category algebra in assurance/state receipts, and no proposal/writer/product authority. The receipt constructor surface now has distinct closed-object, fresh-independent, assurance, set, equivalence, and state entrypoints; global quotients mechanically require both C7 equivalence replay and C8 set closure. The linked route audit classifies the current production, symmetry, compatibility, and diagnostic solver surfaces by query and physical materialization behavior. Candidate first-positive and NOCAT adapters now archive each complete returned batch before inspecting its first member. NOCAT uses distinct find-one and empty-domain requests, append-only retry attempts, and a non-authoritative empty-locus candidate; the real `Vec(Z_2)` control preserves the early counterexample, while the `R4_010` control proves that producer-declared EMPTY and a historical compact grade cannot replace independent certificate-content replay. A nonserializable transaction-wide Atlas validation-session candidate now binds one exact execution, reuses one fully equal admission proof DAG, rejects local state/assembly defects before dependency replay, constructs each deterministic state/assembly once per exact parent, and preserves distinct fresh sessions for independent/release replay. The bundle-root streaming canonicalizer passes the complete unchanged-byte codec regression, and assembly round-trip comparison no longer materializes two recursively expanded byte strings. Julia now has once-loaded, scope-selected scalar fusion, braided, and classification ladders. F, R, context-bound identity, ordinary A1 spine, and refinement consumers stop at the rung they request; C7 context reconstruction follows local proof. Process-local proof states are exact-object-bound, nonserializable, and never independent evidence. The typed primary object executor now emits `one_closed_presentation` receipts for complete scalar and genuine-multiplicity `spec@v3`; exact braided Z3 and multiplicity-two `Rep(A4)` controls pass. A frozen supplied-family contract binds subject and positive parent-receipt bytes without claiming a solution domain. Its pair executor consumes exactly two parent dependencies and runs only the scalar C7 relabel/gauge decision, producing a C0/C7 receipt with no global quotient, identity, admission, or writer authority; the legacy standalone pair oracle remains unchanged. A separate declared-domain capability binds the exact enumeration request and request-domain bytes, lossless proposal bundle, every terminal object receipt, proved-positive family, and untrusted coverage candidate without inferring exhaustion. Its scalar-F C8 consumer freshly replays the rank-one, witnessed main-slice-plus-empty-strata, or full-ideal child-atlas cover while consuming rather than recomputing object validity. Rank-one, Fibonacci, and `Vec(Z_2)` controls pass; the resulting C0/C8 receipt has no equivalence, global-quotient, identity, admission, writer, or product authority. A distinct scalar global-quotient executor consumes that positive C8 receipt and all object parents, then replays the complete support-restricted character-lattice gauge classes, exhaustive `Aut(N)` list, every class-action membership, and the induced whole-family orbit partition without rerunning object validity or coverage. Rank-one and nontrivial `Vec(Z_2)` controls plus a false-membership rejection pass; its C0/C7/C8 receipt preserves every presentation and grants no category identity, admission, writer, product, independent-implementation, or release authority. Matrix braided verification also reuses one parse and pentagon result. Focused scalar, matrix, refinement, and candidate-equivalence controls pass, while legacy F/R semantic-subject suites correctly stop at stale source-bound registries only after their mathematical controls pass. The dependent scalar-R child consumes a proved F receipt and runs C5 without repeating C4. Separate positive-family and exact-empty R C8 executors, one global joint F/R quotient, and receipt-only terminal accounting now require exactly one terminal R disposition per supplied F parent; rank-one, `Vec(S_3)`, and complete `Vec(Z_2)` controls pass. Ordinary scalar N-to-F/proved-F-to-R and A1 parameter-to-N/F/R proposal adapters now share the same content-bound no-authority request/bundle interface. Their representative vertical preserves the standalone exact verdict, retains all normal-return proposals and producer origins, and reduces the tested parent-plus-child path from two C4 plans to one. The complete frozen legacy MC-4 state/assembly/no-write differential now reproduces every canonical digest. ADR 0040 accepts the `CR-1` resolved exact-byte closure boundary; its first proposal-only manifest/resolver candidate retains every typed dependency occurrence, validates exact-JSON and opaque-byte profiles separately, rejects incomplete or mistyped closure, preserves both sides of an equal-address unequal-byte collision, validates each artifact once per resolver, and grants no verdict, identity, admission, writer, independent-evidence, or product authority. The explicitly scalar-category N-to-F-to-R proposal/receipt vertical now resolves through CR-1 with both mathematical receipt byte strings unchanged, exactly one C4 parent predicate, and fatal controls proving that closure invokes no solver or one-object verifier. Its post-acceptance audit additionally binds each origin to its exact proposal row and distinct producer materialization, rejects exchanged origin ownership, and checks every route-specific outer reference profile. The explicitly A1-scoped symmetry proposal/direct-braided-receipt vertical uses the same boundary and likewise preserves its receipt while constructor and verifier entrypoints are fatal during closure. Both now use one fixed 23-schema candidate registry with explicit media and role/target rules; input bytes cannot expand the registry, unknown profiles remain typed non-verdict unsupported capabilities, and complete verifier-implementation/component bindings are checked. The real scalar-plus-A1 vertical passes with unchanged receipts. Matrix and additional symmetry profiles remain named extensions rather than implicit coverage. Exact RuntimeContract/component remint, receipt-only state/assembly, durable archive, and the actual complete-envelope A1 differential are complete at candidate-evidence scope. A standalone Julia implementation independently resolves the old 121-artifact archive and exactly compares its 6,942,387,135-byte logical root under a content-bound no-authority receipt. Its successor implements the other 22 exact-JSON profiles, exact embedded-reference binding, and scalar/A1 cross-document route replay; fresh current-A1 and representative-scalar receipts plus the historical bridge receipt mechanically exercise all 30 fixed registry descriptors. Released CR-1 profile/component and environment authority, claim-selected matrix-family set/equivalence profiles, symmetry qualification/common-writer admission, and immutable activation remain pending. The authority-free category current-view/writer now passes the full Vec(Z2) baseline and a real two-package rank-one existing-identity extension through generation two. Package-bound current scalar F/R routing and early no-write `INDETERMINATE` for every other well-formed profile pass; release/bootstrap and the canonical scientific comparison root remain open. The current vector-returning solver API also leaves arbitrary-interruption D5 closure open between in-memory return and durable batch commit. Downstream admission/current-view work may proceed against the frozen receipt interface; do not make unbounded completeness a Stage-I discovery prerequisite. Full ideal, finite exhaustion, global quotient, and fresh independent replay remain intact at the explicit claims that require them. ADR 0044 now assigns repository/current-kernel, current-provenance, explicit migration/archive, scientific-milestone, and production-activation checks to distinct gates; focused tests remain mandatory for their owning changed claim, unreleased candidates have no default compatibility promise, and a development-push pass grants no higher authority. |
| `T-DISC-AGENT` | Discovery launch (done) | Registered proposal, replay, and local admission-check actions carry the exact claim gate and frozen repository state through the deterministic kernel. The main agent nominates only; it cannot create a verifier, equivalence rule, verdict, or writer action. |
| `T-DISC-NOVELTY` | Three-database-relative discovery infrastructure (legacy slice done; successor activation open) | Candidate-centered exact pair disposition and `novelty-dossier@v1` are implemented, but v1's literature-universe model and broad novelty name are historical compatibility only. An authenticated valid reference based ring that is exhaustively nonisomorphic to the proved candidate is an exact necessary-invariant exclusion; same-ring scalar close matches require complete exact character-lattice decisions, and same-ring matrix close matches remain unresolved pending their claim-required method. Terminal pair results and first-positive evidence require their selected exact replay. Source-local replay implementations now exist outside the dossier, but the original full-`spec@v3` inventory contract has not yet been replaced and its validator registry intentionally remains fail-closed. The [v2 activation audit](reports/stage1-novelty-v2-activation-audit-2026-08-08.md) establishes that frozen v1 cannot select current reference roles. ADR 0047 now fixes the successor result as `THREE_DATABASE_UNMATCHED` over authenticated AnyonWiki, GHY, and finite-Kac category-reference scopes; own-canon identity is separate internal deduplication. Open literature informs proposals and characterization but is not a finite denominator or admission blocker. No current path can assert the successor status. |
| `T-DISC-REFS` | External comparison/status | ADR 0049 remains the accepted v1 role/capability policy over all 3,848 ordered occurrences: 2,745/677/426 by source; roles 2,659 category references, 110 existential fibres, 653 noncategory, and 426 unresolved Kac. Exact commit `f3d5fdf` passed the real rank-two action over all 34,632 pairs, with five complete labelled-N fibres and 24,549 scoped necessary exclusions. At clean computation commit `b9cd285`, the rank-three action/durable replay covered all 119,288 pairs through 592 groups and 16 complete-N fibres; its durable partition remains 81,499 rank mismatch, 1,683 empty-fibre exclusion, 735 nonempty-fibre unresolved, 1,240 compatible-rank unresolved, 13,206 Kac-role unresolved, 682 no-exact-comparison unresolved, and 20,243 noncategory. The exact `4a3119d` connected run added process-local braided theorem evidence: two rank-two matches and four common-mode rank-three matches, the latter joining candidate occurrences 3 and 8 to GHY ordinal 2928 and Kac ordinal 3458 without rebuilding or durably validating either action. The other 119,284 rank-three dispositions are unchanged, both target folds remain not-unmatched, and no match artifact persists. V1 terminal exclusions remain limited to exact rank mismatch or an exhaustive empty unit-fixing based-ring fibre; equal rank/N and nonempty fibres stay unresolved. Continue rank-four action/dossier and Kac-role resolution while bounded search and high-rank feedback run in parallel. Own-canon remains separate and open literature remains outside this finite denominator. |
| `T-CAP-REUSE-AUDIT` | Cross-cutting assurance | The shared-path audit is recorded in the Stage-1 capability-boundary report: stronger mechanisms are preserved and classified by exact proposition, theorem domain, assurance, generality, future consumer, regressions, and adverse Stage-1 coupling. Re-audit the relevant row whenever a candidate uses it or an implementation changes. |
| `T-GAP-CAP-AUDIT` | Discovery + Census tooling (in progress; not an unconditional release gate) | Before implementing a selected broader finite-group/group-theoretical category family, expanding the symmetry coordinate where group computation is a material dependency, replacing the existing exact `Aut(N)`, group-action/orbit, representation, or character-table paths, **or selecting the production high-rank/genuine-multiplicity equivalence algorithm**, audit the [official GAP system](https://www.gap-system.org/) and relevant versioned packages. Inventory the exact repository propositions and current implementations first; map only semantically matching GAP operations and hypotheses; test representative exact workloads for correctness, replayability, interoperability, provenance, and resource behavior; and record whether to adopt a backend, borrow an algorithm, or retain the current route. In particular, do not infer that finite-group functionality decides the continuous product-`GL` gauge problem. Pin all adopted core/package versions and complete input/output artifacts. GAP remains an untrusted proposer/certificate backend: the independent repository checker retains every validity, completeness, equivalence, identity, admission, writer, and product verdict. The [capability audit](reports/gap-capability-audit-2026-08-08.md), proposal-only fixed-control character-table/full-N differential, faithful-coloured-graph `Aut(N)` differential, and fixed `V4` F/R orbit/stabilizer differential now pass. The first exhausts every unit-preserving N-isomorphism for three controls while excluding backend metadata and category equivalence from its proof; the second agrees with the exhaustive repo oracle on all 16 automorphisms of four controls; and the third exhausts the complete six-element action, 108 action laws, three-point orbit, two-element stabilizer, and wrong-action negative control. All remain proposal-only with no runtime authority. HAP, content-bound interoperation, authenticated environment, scaling, and non-diagonal continuous-gauge boundary trials remain open. This work does not block earlier selected scalar/A1 claims. |
| `T-SCI-REF` | Cross-cutting scientific assurance | The active scientific-reference policy requires an inspected source, stable version, precise locator, repository role, hypotheses, and convention translation for every external result that supports a claim. The reviewed Ciamprone--Giannone--Pinzari specialization and Kac-manual semantics support only the approved braided, common-mode A1 theorem conclusions; they claim neither ribbon/UMTC equivalence nor locator-encoded global form. Exact commit `4a3119d` applied these level-one and levels-two-through-four conclusions once through a sealed process-local C7/handoff, producing two rank-two and four rank-three theorem matches. Serialized controls remain nonauthoritative and no positive match artifact persisted. Terminal exact-algebra, torsion/field, L0-exhaustion, constructor/interpretation, and legacy-prose backfill remain open in the linked audit. This is not a literature searcher and a green structural binding check is not semantic citation completeness. |
| `T-SYM` | Discovery + Census | The finite simply connected positive-chiral A1 levels-one-through-four assurance chain remains the released symmetry surface. Exact commit `4a3119d` executed independent C7 once and produced the lane-neutral handoff; its sealed theorem consumers established the retained rank-two and common-mode rank-three matches without novelty or lifecycle authority. The development surface also contains the literature-bound 64-point braided Tambara--Yamagami `V4` normal form and its method-neutral finite-symmetry adapter; the frozen 4+4 calibration reached complete ordinary, logical, and SP2 terminal categories but is not a 64-point quotient or discovery result. Exact commits `e014cb38`, `52ebc874`, and `bcb877c6` close the common pointed-`V4` complete-`N/F/R` retained-outcome control and reduce composed duplicate validation from six to four to three 650-event cycles while preserving one byte-identical fresh public reopen. All 32 labelled quadratic-form parameters compile to complete exact `16/27/9` N/F/R; 24 have nontrivial associators, all pass local cocycle/hexagon replay and the canonical verifier, and a corrupted control is rejected. At exact commit `785b4611`, the fixed campaign deeply reopened all 32 and partitioned the selected cover into ten SP2 classes with 22 duplicates and zero unresolved. The frozen review records `10/32` selected-cover identity yield and selects the already frozen `Z14+14` cyclic near-group target behind the smaller terminal `Z5+5` mechanical calibration and an explicit Z14 execution budget. This remains a bounded known-family calibration and target selection, not ten new categories, a global quotient/census, external novelty, method advantage, or lifecycle authority. The exact four-member A1 evidence composes with two factorized category-coordinate siblings into one six-member authority-free qualification, package, router, common-writer traversal, and ADR-0050 two-clean comparison. Released category/construction identity and admission, immutable rule release, C6/C7 where selected, edge adequacy, trust, activation, and every novelty/product authority remain open. Broader root-data/level/operation coverage is selected-manifest or later family-census work, not an implicit Stage-I demand. |
| `T-CAT-RELEASE` | Census + integrated activation (done for its declared proposition) | The explicit first manifest selects every multiplicity-free based ring at ranks 1--7 and states that neither all categorifications, larger multiplicity, unlisted ranks, nor an absolute census is claimed. Clean snapshot `703d0b8` generated and freshly replayed all seven members (1/2/4/10/16/39/43); the canonical 115-ring artifact carries `REPLAYED_FINITE_WINDOW_EXHAUSTION`, and three full replay paths produced identical release bytes. The release-only single writer promoted all seven `rings@v2` files and published `category-l0-canon@v1` last. Product intake and the strict braided campaign require the complete release-bound canon with no historical fallback; the reconciler and dashboard do likewise. `T-46` rank-8/9 work remains proposal/census work unless a later manifest selects it. |
| `T-46` | Discovery + Census | Rank-8/9 subtrees may propose candidates immediately with explicit incomplete coverage. Clean ranks-1--7 replay and a complete rank-8/9 cover are required only for the corresponding census claim. |
| `T-BRAID-COMP` | Claim-required + Census + Genesis | Exact R local validity and the proposal-only semantic orbit identity of one proved-valid multiplicity-free scalar `(F,R)` presentation are implemented as distinct slices. The latter does not enumerate all braidings or partition an exhaustive solution family. A braided existence claim needs those local hexagons and its applicable structural identity; novelty additionally needs exact inequivalence against every close match. Candidate scalar positive/empty terminal accounting and exhaustive joint F/R quotient replay are implemented over a supplied proved F family, preserve every presentation, and reject duplicate/missing terminal assignments; immutable release, corrected R-spine remint, matrix profiles, and product integration remain census/genesis work. |
| `T-49` | Claim-required + Census + Genesis | A multiplicity presentation triggers complete matrix-coordinate local equations. Only a possible same-ring novelty match additionally triggers a candidate-specific `prod GL` equivalence decision. The proposal compares independently named object-label bases through an exact unit-fixing based-ring map plus full target-basis gauge, but remains partial and unreleased. General `equivalence@v2`, the matrix solver, multiplicity L0, and child quotient still block multiplicity census/genesis, not one-object existence. |
| `T-UNIT-RIB` | Claim-required + Census + Genesis | Required only for a claim declared pivotal, spherical, balanced, ribbon, modular, or compatibly unitary, along the exact ancestor branch. Dense pivotal and balanced physical/logical artifacts and their one-child local propositions are implemented for complete scalar and matrix inputs. The balanced proposition binds one exact positive R parent, every double-braiding block, ribbon classification, convention-locked Drinfeld reconstruction, and the verifier-derived complete pivotal artifact plus local pivotal proposition; semion, retained non-ribbon Z3, and genuine-multiplicity Rep(A4) controls pass. Separate candidates identify one proved-valid multiplicity-free scalar pivotal child under its exact F-parent stabilizer and one scalar balanced child under its exact braided-parent stabilizer, then bind that balanced child to the exact induced pivotal child and Drinfeld lineage; applicable spherical/ribbon-v2 wrappers are reproduced exactly. The Z3 local path agrees byte-for-byte with the persisted global bundle, while V4 separates fusion/braided stabilizers and balanced/pivotal orbit sizes. A further candidate binds a canonical complete scalar Gram witness to that exact ribbon child, replays every parent F/R isometry and the same-child Galindo theorem path, and correctly separates positive proof, exact nonpositive/nonreal dimension obstruction, and rejected-candidate `UNRESOLVED`; non-unit-modulus gauge covariance passes. None of these local slices makes an all-child, metric-existence, or quotient-completeness claim, and genuine-multiplicity semantic identity fails closed. Transaction-local exact-result reuse removes only deterministic duplicate execution inside one trusted call; registered scientific entrypoints and fresh processes replay fully. A genuinely independent mathematical replay, the claim-runtime additional-artifact relation validator, complete compatible-metric existence, general matrix equivalence, exhaustive refinement-child/metric enumeration and quotient, and released product profiles remain open at their applicable gates. |
| `T-EXT-OBJECT` | Genesis | Historical task name retained. It now owns two noninterchangeable annex surfaces under ADR 0031: native-profile reproduction for every source record and exact category mappings/cross-source joins only wherever the stronger identity proposition is proved. It must not infer a universal object-union cardinality or weaken the exactly-once product spine. `T-DISC-REFS` owns the narrower source-local inventories and mapping/exclusion proofs needed for one candidate; its artifacts should be reused here without making global exact mapping a discovery prerequisite beyond the candidate's novelty claim. |
| `T-51` | Claim-required + Census | Required only for a selected non-spherical pivotal claim or evidence path; closing all six historical terminal rows belongs to catalogue census. |
| `AUD-13` | Claim-required + Genesis | If a novelty comparison must disposition the conflicted source record, use the exact repaired/source-local path and v2 dossier rules. Full corpus disposition remains external-validation work. |
| `AUD-2` | Discovery + Maintenance | Every released discovery artifact needs exact tool/provenance binding. Retrofitting the same fields across historical artifacts is maintenance/census hardening. |
| `T-EXT-CENSUS` | Census | Determine `m_external` for the pinned rank-at-most-6 three-source record slice. If a native record does not uniquely determine `N`, exhaust its compatible exact N-level fiber or leave the census unresolved; do not guess an external category mapping. The result does not define a permanent multiplicity boundary and does not block a candidate whose exact profile is already supported. |
| `T-SPINE` | Genesis | Restore exact entry-to-spine coverage under the released successor identity/equivalence rules. |
| `T-EXT-QUAL` | Genesis preparation | Before `T-50`, run the complete authenticated three-source inventories through exactly-once, no-ingest route selection under ADR 0030. A separate route-coverage manifest executes and independently replays every legitimately supported solver/completion/recognition/equivalence/verifier path on an admissible source-shaped input or a non-union synthetic isolation control, retains source insufficiency as a precise nonterminal mapping residual, and leaves no unexplained release-blocking chain defect. This campaign may use union-informed scheduling but grants no product coverage and has no product writer. Its evidence must bind the exact qualification-sensitive source, ruleset, profile, route, solver, verifier, equivalence, replay, and backend dependency closure used by genesis; a changed dependency invalidates and reopens every affected route before `T-50`. |
| `T-50` | Genesis | Blindly regenerate the product catalogue only after all product semantics and global completeness gates close. |
| `T-45` | Genesis | Final union-blind clean-room replay and three-source native-profile validation report, with exact category mappings, compatibility-fiber status, scientific-error dossiers, and source-integrity dispositions reported separately and zero unresolved records. |
| `T-KB-CHAR` | Genesis | The [classification-semantics audit](reports/modular-category-classification-semantics-authority-audit-2026-07-28.md) confirms that the exact verifier foundation is sound but the flat KB vocabulary is not genesis-ready: `classification.type` is overloaded, all 5,029 current `derived` rows are numeric `twist_h` only, and all 189 family-tag occurrences on 69 entries are external GHY fingerprint matches. ADRs [0025](decisions/0025-open-world-faceted-modular-category-atlas.md) through [0033](decisions/0033-global-selected-run-edge-catalog-assembly.md) fix the design direction; the [MC-1 through MC-6 science-first audit](reports/mc1-mc6-science-first-goal-alignment-audit-2026-07-28.md) clears all six designs for implementation only under their release-blocking obligations. Proposal all-occurrence disposition, four-view, and explicit-domain count mechanisms now pass synthetic adversarial controls, but no real legacy root is thereby migrated or released. Release the successor registry/schemas/writer, including native-profile external reproduction separate from exact mapping; inventory and disposition every legacy identity and semantic occurrence; migrate source material only to the annex; independently regenerate exactly-once product claims and construction lineage; and rebuild separated citable, scope-disclosing views without information loss. No current compatibility field or index acquires successor authority. |
| `AUD-9` | Genesis | Materialize entry-to-spine joins after `T-SPINE`; it cannot establish novelty for a candidate. |
| `T-AI-PROPOSE` | Research method | Controlled candidate-yield experiment only. The pointed and braided-TY `V4` 4+4 controls reached complete exact `N/F/R`, canonical verification, and SP2 identity but were known/synthetic calibrations with no hidden-inference attestation, so neither selects an LLM share. The A4/`Aff_1(F5)` and `Z3+3` routes separately calibrate genuine-multiplicity and Cuntz-invariant-to-complete-F compilation; they are known fusion-category controls, not discovery. The frozen `Z5+5` target has 12 pairing/`a`/`c` branches and 41 residuals per branch; its equal 48+48 plan binds one common solve/exact/compiler/verifier route and only a local fully returned seed-slot interruption boundary. The mechanical arm has accounted for all 48 slots, retaining 23 exact occurrences under ten exact-invariant coordinate keys. All ten survivor bundles freshly reopen with the unchanged matrix verifier equal to `PROVED`. The historical survivor-1-versus-10 root retains a valid exact permutation witness but is ineligible for current handoff because it mislabeled the structured route as direct; the qualified `f43d2c19` successor and fresh category-v2 handoff close that pair edge, while the ten-member partition waits for planner-selected comparisons. The clean-context LLM response remains honestly absent; this blocks matched method evidence, not deterministic completion. The pointed-V4 review selects the pre-registered, still-unopened `Z14+14` blind-discovery target—36 branches and 239 residuals per branch, 8,604 slots, SHA-256 `8ae2dc12...`—behind terminal Z5 mechanical compilation/verification/equivalence, the accepted ADR 0052 boundary, a selected Z14 execution consumer, and a separately frozen Z14 execution budget. The first v2 shared-boundary consumer is qualified, but it does not itself open Z14. Residual-slot counts are not equation ranks. Partial numerical state, complete F, verified-category roots, terminal campaigns, published data, and databases are never generic resume inputs. No arm owns negative, global-quotient, census, completeness, proposal-method advantage, permanent share, novelty, admission, release, writer, product, or lifecycle authority. |
| `T-LIT-KNOWLEDGE` | Discovery proposal knowledge (in progress) | The first authority-free context/attribution interface is implemented: inspected-source metadata and concise non-verbatim proposal notes can be rendered for an untrusted proposer, while a fixed candidate's exact envelope, payload, claim request, and verifier input remain independent of context provenance and retrieval order. An initial three-entry seed covers one symmetry construction, one structural search strategy, and one exact obstruction using already inspected repository references. No broad corpus, retrieval connector, registered theory-proposer profile, or yield/diversity experiment exists yet. Continue building the essential open-literature knowledge plane accepted by ADR 0047: inspected papers, books, citation graphs, and retrieval may improve constructions, theorem hypotheses, ansatzes, equivalence strategies, interpretation, and campaign direction before and during proposal generation. This project-level capability is required, while no individual candidate requires a citation or exhaustive literature search. Literature-derived outputs remain untrusted proposals; exact verification and claim-selected evidence own every verdict. The lane must keep exact external-database rows and post-freeze comparison answers behind the source firewall, must measure verified yield and diversity rather than retrieval volume, and must not introduce an exhaustive-literature denominator or an admission blocker. Any external result actually used to support a scientific claim still closes `T-SCI-REF`. |
| `T-WITT` | Downstream characterization/realization | Valuable for physical prioritization and lattice-realization seeds after a modular candidate exists; not a category-consistency or novelty gate. |
| `AUD-4` | Maintenance | Correct a prototype README self-test overclaim. |
| `AUD-5` | Maintenance/release assurance | Add CI scientific suites. Before any public result, the equivalent focused scientific suites must have run even if this CI packaging ticket is still open. |
| `AUD-6` | Performance maintenance | Improve privacy-scan throughput without changing scientific scope or evidence. |

`T-AI-PROPOSE` Z5 handoff checkpoint (2026-08-27): the downstream
survivor-inventory candidate now requires a complete 48-slot arm, reopens every
checkpoint under its historical run binding, and reruns every embedded exact
invariant under the current checker. It preserves all exact slot occurrences
while coalescing later complete-F work only across equal full invariant
coordinates. The lowest-ordinal representative is a compiler scheduling
choice, never category identity, equivalence, or deduplication. A 30-assertion
focused control closes a 46-miss plus two-occurrence/one-coordinate denominator,
canonical write/reopen, exact source replay, mutation rejection, and missing-slot
failure. The immutable `fc382eda` mechanical seed run subsequently returned
48/48 without resume in about 994.8 seconds: 25 coarse misses, 23 exact
occurrences, 10 exact-coordinate keys, and 39,834 residual evaluations. Those
counts were then independently retained by the current-checker inventory at
exact commit `c27a28bf`: 48/48 checkpoints replayed in about 194.3 seconds,
with inventory ID
`cyclic-near-group-seed-survivor-inventory-sha256-fac4a79b29e73b40808b0b00caf2a90f88ff9b887793c8a20c1c77f8588ef22f`.
The archive-atomic one-survivor compiler candidate now reconstructs and checks
the complete 41-row `Z5+5` fusion table, derives the full 1,497-coordinate F
denominator from N, emits coordinate-counted serialization progress, and
writes a no-resume completion receipt last. Its generic Z3 controls preserve
the canonical compiler bytes and reject incomplete F. Exact commit `bf786c8a`
has now compiled representative survivor one from an immutable safe copy. The
last-written receipt has ID
`cyclic-near-group-seed-survivor-compilation-sha256-93603efae9c127aa3bef98b9bcec8f11cd3db17c82c74576875702c628f69239`;
its canonical 104,623-byte complete fusion-only spec has SHA-256
`a4e5ba2db81aa5bb8c289e5f4fc61b21213ac7fe941e8dff9fece14e4ce0de5f`.
The F compiler returned all 750 outer blocks in about 334.5 seconds, after
which 1,498 serialization units and the completion receipt returned normally.
A fresh current-checker process then replayed the selected invariant and
reopened the full 41/1,497/0 N/F/R coverage. A thin artifacts-first/root-last
adapter now connects this immutable completed output to the existing ADR-0039
general matrix object verifier and retains its complete receipt closure without
introducing another pentagon implementation. Focused A4 genuine-multiplicity
controls pass. The real clean-checkout verifier has now also returned
`PROVED`: all 61,250 exact matrix pentagon predicates completed in about 149.91
seconds. Verification ID
`cyclic-near-group-seed-survivor-verification-sha256-7b63ab7dc55e78f7534bcf22e36902b33d13836743008bc09875ec8b365a9d76`
binds the 26-artifact physical closure and typed receipt
`verification-receipt-sha256-ba57d037a0a50d3de6db37d64c84a4ef8cd31d7ae7fa3b43695a16e676b1b01c`;
a fresh process reopened every byte and the `multiplicity@v2` kernel. This
establishes scoped exact fusion-category validity for that one complete
presentation, not category identity, inequivalence, external absence, novelty,
proposal-method advantage, admission, or lifecycle state. The counted compiler
progress now also has a wall-time fallback after completed work units. The F
phase additionally counts all 3,281 `Z5+5` exact Gram/path operations across
its 750 outer blocks, removing the previous path-dimension observability cutoff
without per-block lifecycle noise or category-byte changes. These exact work
ordinals are not equal-wall-time percentage estimates. A direct live sample
then showed one multiplicity-five block remaining unreturned for tens of
minutes, with repeated samples inside exact QQBar operations. The counted-stage
callback therefore now supports a non-counting active-coordinate observation,
and the F compiler uses it once before each path-dimension-above-one block.
This adds exactly 18 high-cost block-entry observations for `Z5+5`, including
the block coordinate, path dimension, exact-operation budget, and already completed exact-operation
count; it neither advances the denominator nor delays later counted reports.
The same hot-path review removes a duplicated QQBar multiplication in scalar
scaling and reuses each exact path adjoint instead of reconstructing it for
every Gram and coordinate product. Under the fixed `Z5+5` fusion
multiplicities, adjoint reuse removes 2,727 repeated Cuntz-element adjoint
evaluations while retaining every exact Gram predicate and path replay. The
canonical Z3 primary/conjugate byte counts and SHA-256 values, both 5,346-
pentagon checks, the active-coordinate denominator controls, and the 18-test
survivor compiler suite pass. This is structural operation reduction and
observability evidence, not a wall-time guarantee. A full survivor-one run of
the initial entry placement at commit `5d11eae5` returned the exact F phase in
about 368.74 seconds under the current concurrent load, emitted exactly 18
active-block observations, and reproduced the canonical 104,623-byte
`a4e5ba2...e5f` spec. It also showed that the `(rho,rho,g1,rho)` observation
was not emitted until about 37.05 seconds because right-path materialization
preceded it. The successor moves that observation before any path map is built
and hoists the exact object action that is invariant across the inner
second-map loop. Fixed `Z5+5` fusion multiplicities reduce those object-action
calls from 287 to 235 while preserving all 3,281 counted exact operations. The
adjacent same-machine successor returned the F phase in about 298.29 seconds
with the identical canonical spec, 70.48 seconds or 19.11% below the initial
368.77-second outer-phase observation. The persistent heavy-job set was the
same, but transient development tests were not process-identical, so this is a
strong local A/B observation rather than a universal runtime estimate. The
next exact loop invariant is the same acted first basis across all six `d`
blocks of one `(a,b,c)` triple. A triple-local cache reduces all Z5 object
actions from 235 to 170, and the expensive `a=rho` subset from 99 to 34. It
emits one non-counting right-action-group observation before each of the 25
rho triples so the cache construction is not a new black box. The immutable
`2bed1085` successor emitted all 25 group and 18 high-cost-block observations,
returned all 3,281 exact operations in about 232.81 seconds and the outer F
phase in about 232.86 seconds, and reproduced the same 104,623-byte canonical
spec. This is 65.43 seconds or 21.93% below the adjacent 298.29-second
action-hoist observation, and 135.91 seconds or 36.85% below the initial
368.77-second active-block observation. The persistent heavy-job set remained
unchanged, but this still establishes a local implementation comparison rather
than a universal runtime bound. The new group events also separate roughly
five-second acted-unitary construction from the remaining roughly
forty-eight-to-fifty-three-second multiplicity-five Gram/path blocks, exposing
the latter as the next performance question. The successor moves the repeated
right-path Gram premise to one stronger exact stage: for every ordered object
pair it verifies the complete inclusion family, including maps with distinct
simple targets. Since each already validated Cuntz object action is a unital
star homomorphism, every composed right-path inner product then factors into
the two checked inclusion-family Kronecker deltas. The compiler therefore
retains all `k^2` cross-basis inner products that determine F and all `k` exact
span replays, while it no longer recomputes the derived `k^2` right Gram entries
inside every block. Fixed Z5 accounting changes from 3,281 block-local exact
operations to 1,784, with a separate 135-operation complete-family premise
stage. Both canonical Z3 branches remain byte-identical and again pass all
5,346 pentagons; the 18-test survivor compilation contract also passes. The
immutable `3eb9bf73` Z5 successor then closed all 135 premise checks in about
0.139 seconds and all 1,784 F operations in about 18.020 seconds; the outer F
phase returned in about 18.054 seconds. It emitted the same 18 high-cost-block
and 25 action-group observations and reproduced the previous canonical
104,623-byte spec byte for byte. Against the adjacent `2bed1085` observation,
the exact and outer F phases fell by about 214.795 and 214.811 seconds, or
92.260% and 92.247%. The persistent heavy-job set remained unchanged, but this
is still a local implementation comparison rather than a universal runtime
bound. Historical degree-sixteen survivor traces now identify endomorphism
replay as the next compiler bottleneck: three complete 236-unit phases took
about 1,117.45, 1,118.22, and 1,200.01 seconds, with rho orthogonality and the
single range-sum check dominating while the final covariance checks were
short. The current successor first closes every U relation, then constructs
the rho images, and reuses one local exact adjoint per U/rho element across all
retained equations. This reduces the affected Z5 top-level adjoint requests
from 175 to 15 without retaining cache state into F compilation or resume.
Four non-counting coordinates mark U relations, rho-image construction,
orthogonality, and range sum without changing any work denominator or category
byte. Canonical Z3/N1, both 5,346-pentagon replays, and the 18-test survivor
compilation controls pass. A same-input degree-sixteen A/B remains open, so no
runtime or peak-memory improvement is claimed. A generic common-number-field
conversion did not return within a bounded 120-second experiment and was
rejected as a direct replacement; a narrower generator-based optimization
remains experimental.
The exact-sum successor at `b2033691` also replaces repeated whole-dictionary
copies by one in-place exact accumulation while preserving cancellation of
zero coefficients. Both canonical Z3 branches, their 5,346-pentagon checks,
and the 18-test survivor compiler contract pass. An adjacent survivor-ten A/B
reproduced the same complete spec bytes: the optimized and predecessor
endomorphism phases were about 29.82 and 29.30 seconds, while their exact-F
phases were about 24.54 and 24.72 seconds. This establishes the lower-copy
implementation and exact output invariance, but no measurable low-degree
wall-clock improvement and no degree-sixteen runtime claim.
The next identity
boundary is now connected without a new gauge solver: a positive
survivor-verification root exports one exact parent row into the existing
frozen-family gate, and a two-root adapter delegates C7 to the existing full-
matrix equivalence executor. An A4 genuine-multiplicity control closed by a
direct exact gauge witness and physically reopened the combined two-parent and
pair receipt closure. This is one-pair candidate evidence only, not a global
quotient or stable category identity; no real Z5 pair exists until a second
survivor is verified. The next category-v2 handoff now reopens that complete
pair closure and delegates its terminal kernel to the existing fresh
persisted-replay adapter. It retains each endpoint's own positive object
receipt as local-validity evidence rather than substituting the pair-specific
replay receipt. Consequently, one exact presentation has one stable
category-v2 subject key across every pair in the finite proposal scope. The
handoff validates the proved-parent kernel's complete fixed provenance through
the existing archive/executor contract, then emits and retains a content-bound
projection containing only the unchanged mathematical pair-result fields.
The generic persisted replayer continues to reject every extra evidence
field; it freshly proves the projected exact witness
against the same two bound presentations. The source parent kernel, projected
result bytes, replay receipt, and endpoint receipts remain separate exact
dependencies.
The persisted replay successor now exposes those long fresh checks through
verdict-inert stderr progress: complete endpoint pentagon/hexagon predicates,
the separately implemented based-ring-map search, positive gauge replay, and
each negative unit-ideal certificate all have explicit lifecycle events. It
also retains each freshly proved endpoint once for the whole replay rather
than reloading and re-proving both complete categories for every negative
certificate. Certificate-local exact path hashes and whole-call pre/post byte
bindings remain in force, so this removes duplicated computation without
weakening the proposition or turning progress into evidence.
A fresh Python `--julia` adapter control then passed both terminal
`EQUIVALENT` and `DISTINCT` assembly while the complete replay phase stream
remained visible in the outer process. Receipt forgery, byte mutation,
observation copying or serialization, and double consumption still fail
closed.
The focused A4 control closes the full positive-parent, parent-kernel, fresh-
replay, and endpoint-stable category-v2 route. This still decides one pair
only. The same focused boundary now composes three fully verified control
presentations, one exact `EQUIVALENT` pair, and one exact `DISTINCT` pair into
the existing category-v2 finite selected-scope and partition builders. The
result has two classes, covers every selected member exactly once, connects the
two-member class by its equivalence proof, and separates both class anchors by
the distinctness proof. A thin successor now collects only the exact parent
receipt closure required by those pair subjects, derives one bound 81-profile
registry from the common category-v2 registry by replacing exactly the matrix-
NF byte loader, and feeds the existing scope, partition, exact-closure, and
root-last archive owners. The common registry itself is unchanged. The three-
member control fresh-
resolved the complete graph, physically published its partition root last,
publicly reopened it, and rejected both a missing unique presentation and a
non-fresh output directory. Its domain-cover and census claims remain false.
This proves persisted interface compatibility, not a real Z5 partition,
category identity, quotient, census, novelty, release, writer, product, or
lifecycle authority.  Of the ten exact-invariant Z5 keys, survivors 1, 2, 3,
5, 6, 8, 9, and 10 now have complete verifier-positive bundles that freshly
reopen under the current checker.  Survivor 7 has terminally compiled its
complete 41-row `N` and 1,497-coordinate `F` and passed a fresh current-checker
reopen, but has not completed canonical verification.  Survivor 4's
compilation also passes current exact replay.  Fresh immutable canonical
verifiers are active for both keys but remain nonterminal.  Complete those two
keys with controlled concurrency, then execute the selected remaining pair
decisions without waiting for rank-four search. No compilation receipt,
wrapper exit alone, or nonterminal
verifier process counts as a category.
The selected-partition successor now makes that execution adaptive rather than
blindly scheduling the complete pair graph.  It derives endpoint-stable
category-v2 subjects directly from proved verification roots, consumes the
terminal pair records supplied to it, rejects nonterminal, duplicate,
contradictory, or out-of-scope pair records, and returns exactly one next pair
until the existing partition validator can close a sufficient proof graph.
Extra terminal pairs remain available for consistency checking but do not
inflate the terminal partition.  This planner is Python control logic around
the existing exact backend boundary proposed in ADR 0052; it does not move or
replace the Julia equivalence kernel.  Focused synthetic controls establish
input-order invariance, sparse proof sufficiency, and all-false authority, and
the existing A4 full-matrix focused route confirms that subjects projected
from verification roots match the pair handoff endpoints exactly.
The historical survivor-1-versus-10 root is no longer an eligible input:
current replay detects its structured-witness/direct-route provenance mismatch.
The corrected proved-parent adapter binds the exact parent pair and receipts,
skips repeated C1--C5 only under that binding, and freshly replays C7; the
planner waits for a new clean-commit survivor-1-versus-10 root.

The clean-context response handoff is also implemented without fabricating the
missing arm. A fresh importer accepts only the complete ordered 12-by-4 raw
polar-seed response, delegates proposal IDs and all authority/firewall fields
to the existing proposal constructor, and reports that context cleanliness is
requested but not mechanically attested. It runs no solver or verifier and
grants no outcome, comparison, method-share, novelty, or lifecycle authority.
The actual LLM-guided response and its 48-slot evaluation remain outstanding.

`T-KB-CHAR` implementation checkpoint (2026-07-28): the proposal-only atlas
profile registry now executes the accepted MC-1 through MC-3 subject/profile
and core-vocabulary semantics, including the same-child UMTC join and exact
N/F/R obligations. It cannot self-release, issue a verdict, or write product
data. The MC-4 proposal now adds separate CK/CL/AS/AT/ER/AB records, exact
profile-premise and same-child proposal-callback replay, open-world outcome separation, and
exclusive exact-value conflict detection without product authority. It now
also binds a pinned successor proposal identity overlay, declared exact
subject/artifact endpoint policies, structural scalar spherical/ribbon wrapper
replay, and a canonical fully tagged claim-envelope DAG pack with exact
physical round trip for its supplied roots. The
product planning registry has also been corrected to retain both
category/symmetry scientific coordinates and to separate no-ingest route
qualification, blind
exactly-once product generation, native-profile reproduction, and any stronger
exact external mapping. These are proposal slices, not closure of
`T-KB-CHAR`. ADR 0032's accepted registry policy now explicitly compiles
value-scoped local/effective artifact roles, retains every validated
alternative without an arbitrary instance cap, and requires balanced
coordinates plus the metric for a positive UMTC without imposing that
positive witness on a proved negative. Proposal claim-record artifact-instance
coverage, exact/direct-parent subject binding, and connected-additional-
artifact enforcement now run through typed caller-supplied callbacks; they
have no admission authority. Each v2 CL/AS/AT record binds one AB v1 whose
single evidence reference names a self-contained complete proof package. The
proposal validator binds the exact assertion/outcome, freshly replays the
bytes, and checks the evidence/replay bijection plus layout-neutral support
accounting; it does not prove expected-run completeness or admission.
Proposal validation-suite, admission-receipt, monotone manifest,
dependency-impact, validity/lifecycle event-chain, and current-state fold
mechanisms now also run with no product authority. They require a receipt
baseline, reject no-op/sibling transitions, keep lifecycle separate, preserve
all inherited receipts, and recompute current-universe dependency impact.
Released content-bound validators remain open, along with released assurance-
bundle/admission/state validation, availability/policy/expected-run/conflict/
assembly/scope validation, complete lossless operational-outcome mapping,
authoritative bundle admission, released identity/profile registries, the
actual product and annex writers, released content-bound edge witnesses,
views, migration dispositions, and release evidence. Bundle packing,
assembled-spine construction, and global selected-run edge-catalog construction
are completed proposal mechanisms; authoritative admission and persistence are
not.

### 6.2 Historical immediate execution order

> **ADR-0047 successor note (2026-08-20):** the numbered history below
> preserves the earlier candidate-bound literature rule. Current execution uses
> the finite `THREE_DATABASE_UNMATCHED` metric, keeps own-canon identity as
> internal deduplication, and treats open literature as proposal/theorem-
> strategy/interpretation knowledge rather than an admission gate. ROADMAP
> section 5.3 and ADR 0047 own the current order.

1. Use the closed candidate-launch boundary without weakening the retained
   product path. Preserve and checkpoint the terminal own-canon, AnyonWiki,
   and finite-Kac-v2 source-local replays. Review the proposal-only accounting
   of all 22 explicit GHY residuals: release validation-derived WZW mappings
   only under an approved rule, retain the broken locator without inference,
   and route the exact cardinality conflict through the strict external-error
   dossier process without filling or rewriting source fields. Before
   integrating the four finite typed database universes, make and version the
   source-specific category-reference-role and invariant-profile decision in
   the
   [novelty-v2 activation audit](reports/stage1-novelty-v2-activation-audit-2026-08-08.md),
   release the fail-closed own-canon v2 universe, and implement a new typed
   dossier/consumer. The frozen v1 universe remains historical compatibility
   and cannot be a live novelty selector. Then integrate all four universes
   into the fail-closed novelty action.
   Keep candidate-bound literature review separate: it begins only after a
   positive is frozen, uses general search tools plus human domain review,
   records all identified close hits and exact comparisons, and does not
   introduce a provider-specific search engine. Adjudicate source correctness
   separately from universe and mapping completeness. Preserve source
   membership before any entity resolution, and expand Kac only through a new
   explicit finite query manifest rather than treating v2 as its capability
   boundary.
2. In parallel, advance both scientific coordinates. Freshly replay a declared
   category-coordinate finite-window cover through the durable exhaustion
   contract. Freeze and integrate the implemented first finite A1 S1 manifest
   through its exact origin/equivalence path; do not expand it merely to create
   a larger table. Exploratory work outside the released manifests may propose
   positives but carries no coverage claim.
3. Also in parallel, close only the product-semantics and solver/verifier gaps
   selected by the intended release profiles and the frozen external union:
   global F/R accounting, refinement children, multiplicity/equivalence,
   collision-safe identity/remint, typed lineage, source-record reproduction,
   and exact external mapping or fiber exhaustion where a selected claim needs
   them remain blocking exactly where the compiled product claim requires them.
   Do not promote every retained stronger capability into a universal blocker.
   Implement ADR 0031's accepted native-claim, reproduction, exact-mapping,
   compatibility-fiber, scientific-error, and source-integrity separation
   without weakening the exactly-once product equivalence contract. In
   parallel, implement the exact dependency binding that makes `T-EXT-QUAL`
   qualification valid for the later genesis chain. Use ADR 0039's candidate
   interface to classify current routes before rewiring them: preserve every
   already materialized presentation, keep one-object validity separate from
   set/equivalence certification, and replace recursive wrapper replay only
   with full-binding receipt reuse plus the required independent path.
4. Run source-blind candidate campaigns from clean committed snapshots. For
   each positive, invoke every capability its declared profile requires and no
   unrelated census lane; freeze exact bytes, independently replay every axiom,
   and close exact own-canon and three-source comparisons. Then perform the
   separately documented candidate-bound literature audit with available
   general search tools and human domain review; do not introduce a dedicated
   provider search engine or claim exhaustive literature coverage. Admit a
   discovery only with a terminal novelty dossier. Either coordinate may
   supply it, but both scientific coordinates inside the production search
   line remain required.
5. Freeze the Stage-I release domains: the product profiles, category window,
   symmetry-family manifests, source snapshots, and Kac query manifest. From
   this point, broaden them only to resolve an item already inside those
   declared claims; record other scientifically valuable extensions as
   successor work.
6. Execute `T-EXT-QUAL`: route every record in the complete authenticated
   three-source inventories exactly once through the strongest legitimately
   supported validation path, run and independently replay every executable
   selected solver/verifier route, and resolve every unexplained
   release-blocking chain defect. Preserve genuine source insufficiency as an
   explicit nonterminal mapping residual. This campaign is no-ingest and may
   neither write product data nor supply blind coverage; it cannot pre-mint a
   post-freeze native-profile reproduction edge.
7. From an empty product DB, execute `T-50` under the external-source firewall
   with no copying or backfill. Prove that every product category occurs
   exactly once under the released equivalence and freeze the blind result
   before `T-EXT-OBJECT` derives native-profile reproduction edges and every
   supportable stronger exact mapping. `T-45` compares every source-local
   record in the authenticated three-database union. Operational stops,
   unresolved native assertions, and every mapping required by a selected
   stronger claim remain open work.
8. Close every in-scope residual without lowering its evidence bar, then repeat
   the complete empty-state build and post-freeze native-profile union
   validation. Report record disposition, comparison grade, exact mapping,
   compatibility-fiber, scientific-error, and metadata/integrity counts
   separately. Activate the Stage-I theory product only when this repeated
   genesis gate and `T-DISCOVERY` have both closed; commit/push checkpoints
   alone do not satisfy either gate.

### 6.3 Completed foundation and retained census/genesis dependency record

The numbered record below preserves completed work and the dependency order of
the stronger census/genesis claim. Its open items are not all prerequisites for
the first-discovery milestone; their gate is the table above.

0. ✅ Completed: freeze the semantic audit and regression suite with stale R-spines and
   signature-only external proxies quarantined. ADR 0018 accepts the refinement hierarchy
   and the no-permanent-cap multiplicity policy; the first exact preflight leaves
   `m_external` null, with two only an observed exact-N-subset maximum;
1. ⚠️ Historical compute completed; theorem admission reopened: the frozen 18-target C4
   campaign and 18+6 partition remain candidate/audit evidence, and the old controlled harvest
   remains immutable history, but it did not supply consumer-side certificate-content replay.
   Implement that replay adapter, rerun the whole set, and remint under a successor profile before
   any of the 18 can become product NOCAT authority. An exact-positive
   F-table ends an individual NOCAT audit as non-ingestible `COUNTEREXAMPLE`; it does not trigger
   R4/hexagon work or masquerade as an all-F enumeration. The initial 8 GiB soft-envelope stop
   and same-snapshot 10 GiB resume are operational history, not a scientific boundary;
2. 🔄 The full-ideal surviving child-chart tree, a constructed exact radical
   survivor, witness replay, and explicit cross-chart membership quotient have
   landed. The nonradical gap found by the 2026-07-27 boundary audit now has a
   tested implementation: scheme length is preserved separately and exact
   characteristic-zero trace-form rank supplies the independently replayed
   distinct-point count. The constructed nonreduced quotient is also routed
   through the exact accounting helper used by the production atlas, where it
   contributes one geometric point rather than scheme length four. ADR 0021
   was accepted on 2026-07-27; rerun the strict campaign under the accepted
   rule before calling the child-atlas capability closed;
3. ✅ Completed: the frozen `ddaf40d` snapshot certified all 23 governed positive-strata
   targets with watchdogs disabled; 21/21 witnesses replayed independently, the whole-set barrier
   passed, and the single writer replaced the fixture while retaining five explicit W1 residuals
   and `external_union_evaluated=false`;
4. ✅ Completed: run the post-W7 generality audit before routing policy can
   propagate into later theory stages. The audit classifies lossless
   representations, exact transformations, theorem-specific specializations,
   empirically calibrated routes, capability boundaries, and terminal
   authority separately; the route-invariance matrix now includes the same
   `Vec(Z2)` hexagon system under Laurent-character and generic exact
   Groebner counting, plus explicit non-binomial fallthrough. The whole-repo
   follow-up is now the machine-readable
   `prototype/theory_boundary_registry.json` and
   `docs/reports/theory-boundary-and-truncation-audit-2026-07-27.md`: it
   classifies every audited Julia control, preserves seven retired semantic-truncation
   regressions, and makes window expansion, capability closure, route
   differential testing, and operational relaxation separate actions. The
   reverse source scan also promotes positive-dimensional orbit quotienting
   and zero-dimensional exact-point extraction to explicit capability gates:
   either residual blocks the affected release window and cannot be hidden by
   a finite sample or an engine-side point count. The pre-autonomous launch
   seam is now mechanical: `production-campaign@v2` binds the exact boundary
   registry/ruleset, all non-retired phase dispositions, both finite scientific
   coordinates, the strict solver/thread environment, and every own-canon spec
   byte. Blind launch reruns the closed-world registry test in a complete clean
   HEAD snapshot, scrubs ambient solver and external-source variables, and
   refuses the current 14 blockers; genesis separately sees all 16 open gaps.
   A development candidate remains inspectable but has no launch authority.
   Even a future authorized production wave is mechanically no-ingest and
   targets an isolated staging KB; a complete-set validator and dedicated
   one-shot product writer remain required before canonical minting;
5. ✅ Completed: close `T-ASYS4` increment 4 with current-state wave
   iteration, advisory wall-bound algorithm proposals, the allowlisted exact
   knife twin gate, and a local-only machine-attested harvest commit. The
   machine path requires a frozen strict ACCEPT manifest that content-binds
   every writer file and the exact staged set; it never reuses the human data
   acknowledgement and never pushes;
6. ✅ Completed: land the required main-agent controller:
   `main-agent-action@v1`, typed eligible state, guarded one-action
   nomination, frozen-run/source/coverage/item-accounting checks,
   deterministic fallback, portable decision records, and one-level
   registered-worker delegation. Creation-order FIFO remains the execution
   fallback rather than the strategic policy;
7. before the expensive strict braided wave, use the
   [rule-evolution gate audit](reports/theory-rule-evolution-gate-0020-0023-2026-07-27.md)
   to record accepted ADR 0020/0021/0022/0023 and implement the deferred
   product obligations without changing current KB authority. The accepted
   `spec@v3` uses a primitive irreducible polynomial
   plus an exact real/imaginary-order root index; its Python and Julia file readers reject repeated
   JSON members recursively before any parser-selected object reaches the verifier. The implemented child
   atlas uses replayed trace-form distinct-point counting. The local
   refinement implementation reconstructs complete pivotal and double-braiding blocks,
   enumerates all raw scalar children without a finite-order/search cap, and
   quotients the multiplicity-free mini-trial by the exact parent stabilizer.
   Its convention-locked in-memory Drinfeld primitive now derives every
   induced pivotal coordinate and replays ribbon versus sphericality.
   Separate scalar primitives replay the complete stabilizer inclusion,
   raw-child action equivariance, and orbit descent, while rejecting partial
   F/R coordinate universes. A
   separate positive-dimension theorem application distinguishes
   child-compatible unitarity from parent unitarizability and passes the
   required two-ribbon `Rep(Z2)` control. The proposal-only scalar bundle now
   persists exact F/R parent envelopes, canonical child identities, lineage,
   complete Smith-count/quotient evidence, and one completeness identity.
   Separately, the content-bound primary-artifact lane now validates one
   nominated complete pivotal presentation against its exact F parent,
   reconstructs every matrix pivotal-operator block, and classifies
   sphericality without discarding valid non-spherical children. This local
   proposition neither invokes nor replaces the scalar bundle's all-child
   enumeration and quotient evidence, and it has no semantic-child or release
   authority.
   Fresh Julia replay regenerates the complete bundle; independent Python
   validation closes the persistence/reference boundary but does not
   independently derive the categorical mathematics. Profile release, a
   genuinely independent mathematical replay, the direct atomic witness, and
   complete metric-existence semantics remain open.
   Accepted ADR 0023 canonicalizes the saturated gauge-character lattice
   independently of backend basis, fixes product domains through a released
   registry, closes every scientific reference against an exact identity
   envelope, separates object identity from lossless multi-origin record
   evolution, and binds the migration universe to a released all-canon root
   manifest. The current staging implementation only partially implements
   these accepted amendments and has no product authority. The isolated Python/SymPy and
   Julia/Nemo canonical-lattice primitive now passes saturation, arbitrary
   exact gauge, non-orbit, relabeling and backend-basis mutation controls, but
   remains deliberately unwired until the successor identity profile is
   released. The successor proposal also closes exact R-to-F parent-envelope
   validation and event-v3 subject/evidence resolution plus replay locally.
   Its nineteen-entry identity-domain registry is content-bound and independently
   replayed in Python and Julia. In addition to the prior based-ring,
   spine/event, normalized-record, and migration identities, it fixes scalar
   pivotal-child, balanced-child, balanced-to-pivotal-lineage, and refinement-
   completeness profiles. It remains proposal-only. The normalized
   record proposal gives OR/PV/MB/RL/RC independent exact identities and
   assembles them in immutable SR revisions; exact endpoint/evidence replay,
   category/symmetry coexistence, mandatory membership/correspondence
   exclusivity, typed conflicts, and acyclic supersession pass locally.
   The all-root proposal mechanism likewise binds eleven required surface
   classes, complete logical-root snapshots, exactly-once file classifications,
   registry-bound scanner/format profiles, full format-validated item
   envelopes, and root-scanner replay while
   preserving byte-identical distinct roots as separate provenance.
   Genesis-ready
   migration resolves every exact target in a closed set and rejects
   compatibility-only event-v2 targets; that local set is not release
   authority. Registry/profile release, product record persistence, a released
   manifest over the real authoritative roots, real disposition, independent
   remint, and rollout gates remain open.
   The content-bound v3 solver-to-spine regression now solves and verifies all
   four Ising tables in fresh Julia processes, compares canonical bytes across
   two independent solves, passes the exact objects through actual Python
   ingestion, and reconstructs them as identical `QQBar` tables in the spine
   reader. A separate exact Ising identity regression exposed and repaired the
   presentation-coordinate orbit-signature defect: F and joint F/R signatures
   are now computed only after pulling the tables into canonical based-ring
   coordinates, and remain identical under label reorder plus simultaneous
   unit/non-unit renaming. The same chain passes after an empty Julia depot is instantiated
   from the pinned Manifest on Darwin arm64, the initial replay-qualified
   platform. Remaining rollout work includes legacy-evidence migration planning,
   scalar refinement profile release and independent mathematical replay, the
   multiplicity-bearing refinement contract, and the all-F/all-R spine remint
   boundary. ADR 0022 product activation remains deferred while the
   strict campaign is mechanically parent-only and mints no refinement child. That firewall is
   now bound in the manifest and each result, enforced by closed parent-row
   vocabularies in the whole-set validator and independent replayer, and
   covered by a forced hidden-child mutation. It does not release ADR 0022.
   Then close
   multiplicity-free braiding completeness (the 18 historical raw-count walls
   and general scalar coefficient-field home are exactly closed; remaining
   work is the governed N-only whole-set campaign applying the implemented
   candidate terminal-pair and joint-quotient receipts, exact-field witness
   replay, trace-form/Smith evidence, immutable release, and product
   integration) and validate the corrected R-spine mint. The strict
   campaign freezes bounded C4 misses to the complete exact fallback;
8. implement accepted ADR 0022 before product activation: release the
   parent-unitarity checker together with complete compatible-metric existence evidence,
   persistent balanced-to-induced-pivotal replay and child-specific unitary
   compatibility, including the direct atomic witness and the locally passing
   theorem-application path; release the child/lineage schemas and persistent
   completeness witness, and extend
   the proved parent-stabilizer quotient from scalar `equivalence@v1` to
   multiplicity `equivalence@v2`; then enumerate every admitted
   fusion-parent pivotal/spherical and braided-parent balanced/ribbon child;
9. preserve and freshly replay the released finite symmetry-coordinate A1 S1
   manifest and its level-1 category-solver cross-path; release and integrate
   the lossless scalable generic based-ring canonicalization before high-level
   expansion. A proposal-only SAT vertical
   slice now reproduces the unchanged lex-min tensor and exact automorphism
   order across the complete released 115-ring L0 window, carries explicit
   relabeling witnesses plus independently replayed v1 DRUP minimality and
   minimizer-completeness proofs, and has an independent Julia reconstruction.
   The certificate now binds a three-stage shared tensor circuit with
   `O(B r^3)` auxiliary variables and `O(B r^4)` clauses; the direct complete
   encoding remains the differential oracle and no cutoff enters either
   proposition.
   A portable proposal envelope now binds source, full canonical payload,
   complete relabeling witnesses, exact CNF/proof blobs and non-authority claim
   boundaries; Python and Julia reject targeted binding/proof mutations. It has
   not replaced the factorial production entrypoints. ADR 0035 selects the v2
   ASCII-LRAT/E3 evidence profile. Both durable level-30 proofs, fresh
   cross-language/reference replay, and the complete affected regressions are
   closed. ADR 0036 now accepts the claim-calibrated integration boundary:
   N validity and canonical identity resolve the lower based-ring subject,
   while legacy pullback and complete `Aut(N)` remain a separately required
   F/R-equivalence context behind a method-neutral exact-route interface. The
   successor implementation, its differential gates, and the fresh rank-31
   persisted-package integration replay now pass at proposal scope. ADR 0037
   and ADR 0038 now accept the release and successor-runtime architectures at
   release-candidate scope. The closed package, scoped components, explicit
   RuntimeContract, typed based-ring subject/context support records, common
   dependency/admission graph engine, and successor assurance/candidate-
   admission manifest now pass their focused native Fibonacci vertical. The
   legacy dependency graph also retains its exact bytes under the common
   engine adapter. Candidate successor claims and common state/assembly are
   implemented, and the complete frozen legacy state/assembly/no-write
   differential reproduces every canonical digest. The exact CR-1
   RuntimeContract/component remint and real A1 session are complete. The
   receipt-backed scalar/A1 successor now also passes its Runtime-v3 compact
   C7/support-v3/primary-claim-v2 vertical. A process-local independent C6
   executor passes scalar and A1 positive/mutation controls, and its immutable
   37-plus-10 source-bound profile/runtime overlay passes fresh no-algebra
   wrapper resolution. A further two-profile, source-bound assurance overlay
   now joins the native 37-profile primary closure and native 47-profile C6
   closure without rerunning C4/C5/C7 in fresh replay; scalar and A1 pass under
   the 49-profile registry, with no admission or release authority. Release
   evidence was then replayed after exact-byte source-import syntax caching;
   scalar and A1 remained differential-equal and cross-route evidence remained
   rejected, while all source-bound descendants were reminted. Native compact
   N/context, claim-validator profiles, and validated-presentation candidate
   admission, exact candidate SP2 membership and separately bound complete
   independent C7 assurance now pass the scalar/A1 58/62/66/70-profile gates
   without rerunning category algebra. Release still requires the exact
   equivalence/identity/environment/component bundle, event/current-view and
   post-admission folds, common assembly, single guarded-writer integration,
   final replay under frozen bytes, and immutable rule review before the
   high-level manifest expands. Claim-selected C8/global quotient remains
   mandatory for census and finite-family quotient claims, not for an isolated
   candidate membership.
   Symmetry origin is optional post-identity provenance and never a condition
   for category validity. Its future source-bound promotion occurs only after
   released independent C7, consumes the exact construction-presentation
   membership and category receipts without rerunning category algebra, and
   grants no category-validity, current-view, writer, novelty, census, or
   product authority. The current A1 independent replay plus ordinary spine
   reconstruction remains a candidate differential oracle, not the production
   promotion hot path. The 2026-08-05 mathematical-source remint received its
   own passing affected 70-profile replay; that candidate evidence did not
   itself release the source-bound promotion.
   Additional root-data
   `N/S/T` work proceeds only under a selected versioned claim; no partial
   modular data is promoted to a full category and Track-R adjudication remains
   frozen;
10. run the factorized AI-proposal experiment under the frozen verifier and
   source firewall: mechanical-only, main-agent-direct, on-demand worker, and
   specialized worker, with proposal placement separated from direct-data,
   structured-ansatz, and restricted-constructor representations. Hold
   whole-system information, tools and total compute constant, count
   coordination cost, and include a main-agent-only extra-sampling control.
   Resolve whether a permanent topology-proposer profile is warranted; either
   answer is acceptable, and no arm contributes a negative or completeness
   claim;
11. **completed:** retain the clean-snapshot, freshly replayed
   multiplicity-free ranks-1--7 L0 release, its governed `rings@v2` promotion,
   and the exact manifest requirement in every product consumer. Downstream
   intake now replays through that canon. Keep ranks 8--9 as proposal or
   successor census work unless a later reviewed manifest selects them;
12. before a selected higher-Lie, finite-group, or group-theoretical symmetry
   expansion, before replacing the existing exact group-action machinery, or
   before selecting the production high-rank/genuine-multiplicity equivalence
   algorithm, execute `T-GAP-CAP-AUDIT`; this is a triggered capability
   decision, not an automatic blocker for earlier scalar/A1 claims. Then run
   the pinned rank-at-most-6 source multiplicity census, freeze `m_external`, and
   complete D3 in the corrected order through `equivalence@v2`, bounded
   multiplicity-ring enumeration, external-slice re-close, higher-cap discovery
   windows, and higher-Lie-type symmetry-coordinate `F/R`;
13. losslessly enumerate every record in the pinned snapshots/versioned query
   manifests of all three external databases, without claiming to exhaust any
   source's unqueried capability or backfilling absent fields, and close
   object-level entity resolution; retain the two-online-database subset as a
   view, and grade Kac/common-mode corroboration separately without removing
   Kac membership;
14. close `T-KB-CHAR`: migrate external-source family/fingerprint tags to the
   annex, regenerate internal construction edges independently, type every
   intrinsic/refinement/derived claim to its actual subject, and eliminate
   opaque catch-all fields from the released schema; release the all-root
   identity/semantic disposition and separated public views under ADR 0030;
15. execute `T-EXT-QUAL` over every source-local record and every legitimately
   supported solver/verifier route with no product ingest, close every known
   release-blocking chain defect, and retain true source insufficiency under
   its exact nonterminal mapping status;
16. remint the final spine, execute `T-50` from an empty source-blind product
   state, freeze the full snapshot, and execute #45 as the post-freeze
   three-source comparison. At this frozen final-validation stage, relax or
   disable the development-time 8 GiB pressure envelope by default; retain
   telemetry and host-safety controls while prioritizing prompt completion of
   the unchanged exact validation contract. Close the residuals and repeat the
   complete empty-state build and comparison before activation.

Lean (I.i) proceeds in parallel as grades allow; it cannot substitute for any missing quantified
coverage above.

Current gate baseline (authority correction 2026-08-05): `coverage_audit` is
deliberately RED, not a production regression. All 18 historical NOCAT records
are `UNDER_REVIEW` and have no current global-proof or product admission; the
remaining 325 leaks are entries outside current spine membership. The 199
stale R-spines and their 4,848 otherwise uncovered members are named-deferred
rather than falsely counted as current identity evidence. A future green
result must be earned by content replay, remint, and actual membership closure;
changing the audit partition to hide these obligations is forbidden.
