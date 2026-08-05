# Prototype: the exact verifier

**Status:** prototype; replaceable; not released authority

This directory holds the PYTHON LANE — the E3 oracle, recognition (validation annex), corpus
adapters, KB machinery, and orchestration glue — plus, under `jl/`, the JULIA EXACT CORE
(ADR 0012: Singular.jl + Nemo + Hecke) where the trusted checker, the classifier and the
solver live. Contracts between the lanes are the versioned schemas in `schemas/` (compatibility-only
legacy spec@v1/v2 and the accepted production exact-root spec@v3 from ADR 0020,
the ring-specific and rule-gate-pending
`a4-neargroup-classification-certificate@proposal-v1`,
the proposal-only
`matrix-fusion-scheme-and-gauge-action@proposal-v1` common D3.4 source,
the proposal-only L0 `l0-exhaustion-*@v1` plan/subtree/index/replay family,
verdicts@v1,
ring_result@v2 (historical v1 remains read-only),
the proposal-only collision-safe `canonical-identity@v1`, typed
`spine-origin@v1`, `spine@v2`, validity-event-v2, and migration contracts from
ADR 0023,
kb-entry@v2 — `kb_entry_v2.schema.json` — and kb-entry@v1). The verifier's **four certified decisions**
([ADR 0009](../docs/decisions/0009-verifier-scope-and-phased-roadmap.md)), each exact,
E-graded, with a certificate and a first-class blocker:

- **R2 consistency** — which declared categorical profile, if any, does the
  supplied presentation satisfy? (the ladder below)
- **R3 identity** — is it the same as X? (`identity.py`)
- **R4 completeness** — are these all, up to equivalence? (`completeness.py`, `braid_completeness.py`)
- **R5 characterization** — what is it, and how does it relate? (`characterize.py`)

R2 is an exact-checker ladder up the categorical hierarchy from a based ring to a
modular tensor category, each rung a
necessary condition checked before the next. Consistency is the axiom set L0–L4;
unitarity is a verified CLASSIFICATION predicate, not a consistency rung — the
classifier semantics of [ADR 0011](../docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md)
(authority: `jl/src/Verify.jl`) supersede this lane's historical L5 gate: non-unitary
objects are classified catalogue entries, never rejections. A unitary TQFT
claim additionally needs the typed construction, compatible-unitary evidence
and invertible/anomaly data required by ADR 0017 and the active contracts.
Accepted ADR 0022 has a non-product exact checker for a supplied complete
positive fusion-space metric and all F/R isometry equations. Product
activation remains deferred. The checker is a parent-unitarity witness only:
it neither identifies a unitary-compatible refinement child nor turns all
ribbon children unitary.
The in-memory `verify_balanced_pivotal_lineage_v2` primitive now locks EGNO
(8.30) to the repository's Bartlett fair-pairing and source-row R convention,
derives every induced pivotal coordinate, and requires ribbon/induced-spherical
agreement. A separate theorem-application primitive combines that lineage
with a complete supplied parent metric and positive ribbon dimensions;
`Rep(Z2)` retains both ribbon children and proves compatibility only for the
positive-dimension child. These are proposal predicates relative to supplied
F/R, not product children. Separate scalar proposal primitives now replay the
complete braided-to-fusion stabilizer inclusion, every raw-child action
square, and lineage descent to child orbits; certified quotient paths also
reject partial F/R key universes. The proposal-only scalar bundle now
persists parent-bound child/lineage/completeness identities and freshly
rebuilds all exact claims. Independent Python validation closes the
persistence/reference boundary but is not a second categorical derivation.
Direct atomic child witnesses, complete compatible-metric existence,
released profiles, product wiring, and multiplicity equivalence remain open;
rejection of one metric is not a non-unitarizability theorem, and
release/completeness remain open. The matrix parent checker now also verifies both exact hexagons for an
independently representation-constructed braided `Rep(A4)` control with
`N^{3,3}_3=2`; this closes a checker control, not general matrix solving or
`equivalence@v2`. A second fusion-only parent for the same near-group ring is
constructed from the nontrivial invariant `V4` 3-cocycle; its exact matrix
pentagon and opposite pivotal indicator pass independently, preventing the
D3.4 mini-trial from silently testing only the ordinary `Rep(A4)` class. A
deterministic proposal certificate embeds both selector-free exact-root
parents, binds the ring-specific two-class theorem and canonical indicator
sources, and independently replays exactly-once support plus eleven tamper
controls. It remains rule-gated and does not release the general
product-`GL` quotient or `equivalence@v2`.
The common D3.4 source has a separate proposal artifact which embeds every
strict-unit matrix-fusion coordinate and retained sparse equation, plus the
complete product-`GL` factor and associator-path census. Fresh Julia
regeneration and an independent pure-Python reconstruction agree exactly.
That common-source artifact verifies no quotient-theorem hypothesis,
leaves the strict-unit-to-full-`G` bridge open, and itself supplies
neither a solver nor a negative orbit decision.
A proposal-only candidate-PAIR orbit decision now exists
(`jl/src/MatrixEquivalence.jl` + `jl/matrix_equivalence_driver.jl`, design
in `docs/design/equivalence-v2-candidate-pair-decision.md`): per exhaustive
unit-fixing based-ring isomorphism, the full-gauge determinant-inverted
system yields either an extracted witness replayed by the independent
matrix-gauge checker (`EQUIVALENT`) or a unit-ideal cofactor identity replayed
without the Gröbner engine (`DISTINCT`), with every miss nonterminal. The
negative replay rebuilds the proposition from frozen inputs with the same
audited compiler; it is not implementation-independent. Every result binds
the exact candidate/reference bytes once both inputs are readable. The two
Rep(A4)-ring parents decide `DISTINCT` in agreement with the pinned
two-class certificate; the gauged/relabelled self-pair decides
`EQUIVALENT` at both profiles. These are sound terminal branches, not a total
pairwise decision: witness extraction and an independently implemented
negative proposition compiler remain open. The general product-`GL` quotient,
census counting, and any rule release also remain open, and the released
candidate-equivalence adapter still fails closed on matrix pairs.
Results are
stored through the pre-ledger persistence of
[ADR 0003](../docs/decisions/0003-pre-ledger-persistence.md).

Every checker is an **E2** result — `EXACT_CERTIFIED`, exact and replayable but
not yet Lean — per [credibility grading](../docs/CREDIBILITY_GRADING.md); a completeness
count reaches **E3** (`EXACT_CROSS_CHECKED`) when the Singular backend confirms it, and the
based-ring rung additionally has a **Lean (`VERIFIED`, E4)** lane. Python and the
file-based store are **replaceable prototype choices**; the semantics — the
profile predicates, the topological data and the record model — are what matter.

## Current drivers (the mechanical chain)

- `jl/src/L0Exhaustion.jl` + `jl/l0_exhaustion_campaign.jl` +
  `category_l0_release.py` + `category_l0_canon.py` — durable
  multiplicity-free L0 campaign, finite cross-rank release, and single-writer
  canonical promotion path. A canonical plan enumerates every duality/prefix
  subtree; completed subtrees are immutable and resumable; a positive
  operational subtree stop remains nonterminal; and a per-rank scientific
  exhaustion claim exists only after a fresh full-cover and accepted-leaf
  replay. The explicit
  `campaigns/category_l0_multfree_ranks_1_7_release_v1.json` manifest declares
  exactly ranks 1--7 with fusion multiplicity at most one. Its release artifact
  additionally binds every plan/index/replay and independently checks every
  based ring and collision-safe identity in Python. It claims based-ring
  coverage only, not all categorifications. Clean snapshot `703d0b8` has now
  produced and freshly replayed all seven ranks (1/2/4/10/16/39/43 rings) and
  the canonical 115-ring `REPLAYED_FINITE_WINDOW_EXHAUSTION` release artifact.
  The new writer derives `rings@v2` only from that release and its exact
  evidence, embeds each complete replay, and publishes a complete-set manifest
  last. Canonical promotion is complete: all product consumers require the
  validated `category-l0-canon@v1` file universe and no historical `rings@v1`
  fallback remains. File-universe, digest, release-binding, source-firewall,
  and consumer-bypass mutations pass. The governed CLIs reject every
  external-source variable and the prior-product `KB_DIR` before generation,
  replay, or promotion.
- `theory_boundary_gate.py` + `production_specs.py` — exact pre-autonomous
  launch gate and own-canon spec writer. The candidate manifest binds all
  non-retired boundary dispositions, registry/ruleset bytes, scientific
  windows, strict solver/thread environment, and every deterministic spec
  byte. Current open gaps make autonomous authority fail closed; the
  development-candidate mode is non-launchable. Production waves are
  no-ingest and use an isolated staging KB; product minting remains behind a
  future whole-set barrier and dedicated single writer.
- `ring_pipeline.py` — the one-command orchestrator (intake → solve → certify → classify → ingest), optional per-ring watchdog (`0` disables it), quarantine, idempotent resume, `--jobs`. New NOCAT attempts also compile the candidate ADR 0039 find-one and empty-domain requests into an append-only `solver_contract_attempts/attempt-NNNNNN/` archive. These sidecars carry no verdict, identity, admission, writer, or product authority.
- `rank_one_braided_replay_test.py` — environment-dependent strict N-only
  producer-to-independent-replayer regression. It locks the certified
  non-atlas F-quotient membership seam as well as the joint F/R quotient, and
  proves that supplied F or F/R data cannot satisfy a global-completeness
  request.
- `verify_parallel.py` + `merge_verdicts.py` — the committed parallel-classify instantiation of the GENERAL parallelism rules (`docs/design/ring-pipeline.md`); optional chunk/spec watchdogs produce an honest unresolved TIMEOUT lane, never scientific completion.
- `s2_campaign.py` — certificate campaigns
  (strata/hexagon/spine/edges sweeps from a code snapshot, resumable
  `TIMEOUT_BUDGET` lane; `--budget 0` disables the operational time limit).
  Child output remains a bounded in-memory diagnostic tail rather than an
  algebraic inner-loop I/O workload. Its governed positive-strata mode proves that
  `--code` is the exact tracked `prototype/` tree at the recorded commit,
  rejects mixed-generation result sinks, resolves the complete ordered spec
  partition against the source-local AnyonWiki tree pin, and removes all six
  external-database locations from each solver child.
- `positive_strata.py` + `campaigns/positive_strata_v1.json` — the no-ingest
  whole-set writer/barrier replacing the historical 19/23 summary. The
  manifest binds both the AnyonWiki commit and the portable hash of its own
  `data/`; a resource exit remains unresolved and cannot enter the governed
  fixture.
- `kb_validity.py` + `nocat_recert.py` + `campaigns/c4_nocat_v2.json` — append-only evidence
  validity and two-phase C4 re-certification. The historical 24 NOCAT assertions are partitioned
  into 18 active no-ingest targets plus exact-positive-evidence-bound invalidations for `R6_013`,
  the constructive `Rep(D(S3))` subcategory realization of `R6_015`, and an independently
  verified exact F-table for each of `R6_026` and `R7_038`. A fifth counterexample identifies
  `R7_016` exactly with `Rep(D_11)` by reconstructing the order-22 dihedral representations,
  character orthogonality, and all tensor decompositions over `Q(zeta_11)`. A sixth
  counterexample is an exact solver-produced F-table for `R7_027`, independently replayed
  against every Pentagon equation. The last active transition diagnostic, `R7_029`, closes by a
  replayed exact identity in the complete transformed localized ideal; the finite-field support
  calculation is only an untrusted proposer and is re-solved over `QQ`. The formal frozen
  campaign produced 17 replayed `EMPTY` results before `R7_029` honestly stopped at the soft
  8 GiB envelope; resuming the same snapshot at 10 GiB reran only that target and produced the
  eighteenth replayed `EMPTY`. The whole-set barrier validated all 18 active artifacts and all
  six bound invalidations before the single writer released `autotqft-rules@0.2` and upgraded
  all 18 active KB entries. Its frozen N-only workers stop with the non-ingestible
  `COUNTEREXAMPLE` status as soon as one emitted F-table receives an exact `PROVED` verdict;
  this refutes NOCAT without pretending to enumerate all F-symbols or solve any hexagons. New
  candidate-adapter runs archive the entire complete batch returned by the solver before that
  first check and invoke the separate empty-domain request only if no verified witness was found.
  The empty-domain sidecar retains a C4 proof only as an untrusted certificate candidate; the
  existing independent C4 replay remains the sole `EMPTY` authority. `Vec(Z_2)` locks lossless
  early-return accounting, and `R4_010` reproduces the released proof grade and witness hashes.
  The current vector-returning solver API still needs a streaming/materialization callback before
  D5 can be guaranteed across a process death inside the returned-batch archive transaction.
  The older e52 snapshot still contains `R6_026` as an active
  target and is therefore audit-only, never harvestable.
  `c4_nocat_v1.json` remains immutable audit history for the stopped first wave.
- `canonical_identity.py` + `jl/src/CanonicalIdentity.jl` — pre-activation
  implementation evidence for accepted ADR 0023 canonical scientific identity.
  Independent strict exact-JSON parsers reject duplicate keys and ambiguous
  values.
  `kb_identity_v2.py` and `jl/src/Spine.jl` additionally canonicalize sparse
  N-row order, retain the full F/joint-FR orbit-key preimage, validate
  some full-identity relation references, keep event sequence outside identity,
  canonically order event evidence, and publish only a serialized complete
  staged spine/event set after canonical-byte equality. The latest local
  successor increment also embeds and validates the exact expected F-parent
  envelope of every R spine, while event v3 resolves and byte-compares its
  complete subject identity and independently hashes and replays every cited
  evidence artifact. `identity_domain_registry.py`,
  `identity_domain_registry_proposal.json`, and
  `jl/src/IdentityDomainRegistry.jl` independently bind the same nineteen
  proposal identity profiles—BR, three SP levels, EV, five immutable edge
  types, SR, the MRS/MSR/MUI/MUM migration surfaces, scalar pivotal and
  balanced children, balanced-to-pivotal lineage, and scalar-refinement
  completeness—to exact registry bytes. Staging mint/validate
  calls reject caller-selected domains, a changed file digest, in-memory
  mutation, and proposal-as-released use. The repo-relative lookup is portable;
  the digest binds content rather than a machine path.
  `spine_record.py` and
  `schemas/normalized_spine_records_v1_proposal.schema.json` implement the
  accepted normalized-record seam locally: origin, provenance, entry
  membership, relation, and realization correspondence are independent
  immutable full-envelope edges, while SR revisions contain only canonically
  ordered exact references plus event-v3 and `supersedes` references.
  Consumers resolve every endpoint, load and replay evidence as the exact edge
  assertion, retain category and symmetry origins together, reject an
  in-window symmetry edge without its separate matching category edge, and
  turn incompatible same-layer membership/correspondence or
  profile-declared exclusive claims into typed scientific-record conflicts.
  New evidence creates a new acyclic record revision; presentation-local
  names, representatives, rows, and orbit sizes remain in scoped edge context.
  `scalar_refinement_artifact.py`,
  `schemas/scalar_refinement_bundle_proposal_v1.schema.json`, and the Julia
  `RefinementArtifacts` module close the proposal-only scalar refinement
  persistence seam. One bundle embeds the exact verified F/R parent, the
  complete raw Smith solutions, exact parent-stabilizer quotients, canonical
  pivotal and balanced child identities, balanced-to-pivotal lineage, and one
  completeness identity. Fresh Julia replay rebuilds the complete bundle from
  its parent; the Python code independently validates canonical persistence,
  exact roots, registry binding, full-envelope references, partitions, counts,
  and classifications. It is not a second derivation of the categorical
  mathematics and has no product or KB-write authority.
  `migration_universe.py`,
  `migration_surface_registry_proposal.json`, and
  `schemas/migration_universe_v1_proposal.schema.json` implement the accepted
  all-root closure mechanism without releasing a product manifest. Logical
  root IDs, complete portable tree snapshots, exactly-once file
  classifications, registered format-aware full semantic scans, complete MUI
  item envelopes, and replayed MRS scans are all embedded in one MUM identity.
  Both root-scanner and format-validator profiles are admitted by the
  content-bound registry, so a caller-provided implementation cannot authorize
  a new format. The aggregate item digest is only an integrity summary:
  consumers validate
  the full embedded items and rerun every root scanner. Different logical
  roots with identical bytes remain distinct provenance occurrences; only two
  logical IDs resolving to the same physical root are rejected as aliases.
  Missing/changed roots, scanner-time mutation, unclassified files, unknown
  surfaces or formats, omitted required surfaces, changed replay, and
  incomplete item accounting fail closed. Physical machine paths never enter
  the manifest.
  `atlas_migration_policy_registry.py`,
  `atlas_migration_policy_registry_proposal.json`,
  `schemas/atlas_migration_policy_registry_v1_proposal.schema.json`,
  `atlas_migration_views.py`, and
  `schemas/atlas_migration_views_v1_proposal.schema.json` add the proposal-only
  MC-6 layer without replacing that inventory. Every MUI is independently
  classified as one legacy identity or semantic occurrence, receives exactly
  one evidence-bound immutable disposition, and is covered by one complete
  disposition manifest. Identity and semantic dispositions cannot authorize
  one another; any current, regenerated, reminted, or annex disposition must
  name an exact successor, but that reference never supplies product coverage
  or current authority. An independently replayed query scope then supplies
  current admitted, nonterminal, and validation-annex record sets. The public
  snapshot mechanically projects migrated semantic occurrences and exposes
  exactly four mutually scoped views; migration successor links never populate
  `current_admitted`. Its count report accepts only an explicitly enumerated
  finite subject domain and separates proved true, proved false, unknown, and
  conflict, with admitted exact support required for false. These controls use
  synthetic roots and proposal callbacks. A content-bound proposal registry
  freezes the allowed classifier/disposition profiles, view routing, public
  record/scope profiles, and count-state support minima; caller-selected
  profile meanings fail closed. It does not content-bind or release the callback
  implementations. Real-root dispositions, released content-bound classifiers,
  domain-membership/claim-state/support validators, citable views, genesis
  authority, and all product writes remain open.
  `atlas_validator_component_registry.py`,
  `atlas_validator_component_registry_candidate.json`, and
  `schemas/atlas_validator_component_registry_v1_candidate.schema.json`
  begin the concrete proposal-to-release boundary without activating it. The
  registry accounts for all fourteen claim-validation-suite component roles
  and content-binds four existing deterministic registry validators to fixed
  entrypoints, complete recursive repository-local import closures, registered
  data/schema dependencies, and the pinned Python requirements. Ten roles
  remain explicitly open. Component identities contain only portable
  repository-relative paths; alternate load locations, changed bytes,
  unregistered entrypoints, omitted dependencies, incomplete role accounting,
  and released use fail closed. Fresh-process execution, live runtime
  attestation, independent replay, the remaining components, and human rule
  review remain release blockers. This candidate issues no scientific verdict
  and has no admission or writer authority.
  `identity_domain_registry_artifact_v2.py`,
  `atlas_subject_artifact_registry_v2.py`,
  `atlas_n_primary_artifact.py`,
  `atlas_n_based_ring_independent.py`, and
  `atlas_validator_component_registry_v2.py` implement the first
  proposal-only ADR 0034 vertical slice. Canonical dense and explicitly
  omitted-zero sparse blobs decode to one complete ordered rank-cubed `N`
  tensor identity; physical bytes, logical presentation, exact validity
  proposition, and canonical based-ring subject remain distinct. A complete
  invalid tensor mints no subject. The ordinary exact checker and a separately
  written dense left-regular replay must agree. The fixed parser, decoding,
  proposition, and post-validity subject callables are N-scoped partial
  candidates with explicit call signatures; all four parent suite roles remain
  globally open until successor claim-runtime adapters and all released scopes
  exist. Cross-language replay, item-accounted legacy disposition, `F/R` and
  refinement slices, runtime attestation, human release, migration, admission,
  and product writing remain open.
  `identity_domain_registry_artifact_v8.py`,
  `atlas_subject_artifact_registry_v12.py`,
  `atlas_subject_artifact_effective_v12.py`, and
  `atlas_validator_component_registry_v12.py` implement the ADR 0037
  release-candidate support boundary. They keep N-validity-v2,
  canonicalization, the unchanged based-ring subject, and the stronger
  pullback/full-`Aut(N)` context separate; bind a closed multi-blob evidence
  package and scoped components; and compile the exact root-plus-v2--v12
  artifact vocabulary once while rechecking every source digest. The compiled
  vocabulary has eight artifact profiles and explicit legacy dispositions.
  It has no claim, admission, writer, migration, or product authority. The
  legacy claim runtime remains bound to the root registry, so a generic
  successor runtime adapter requires a separate human architecture decision;
  these records must not be inserted under legacy identities.
  `identity_domain_registry_artifact_v3.py` through
  `identity_domain_registry_artifact_v4.py`,
  `atlas_subject_artifact_registry_v3.py` through
  `atlas_subject_artifact_registry_v6.py`, `atlas_f_primary_artifact.py`,
  `atlas_f_scalar_subject.py`, `atlas_r_primary_artifact.py`,
  `atlas_r_scalar_subject.py`, and the matching component overlays continue
  ADR 0034 vertically. F physical bytes, complete
  parent-bound associator matrices, local fusion validity, and scalar semantic
  identity remain separate; genuine multiplicity still needs matrix
  equivalence. R physical bytes decode to one complete exact F-parent-bound
  braiding function, and local validity requires ordinary and independent
  exact agreement on every invertible R block and both hexagons. Neither R
  logical identity nor local validity is a braided-category identity. The
  scalar joint successor consumes only a replayed positive proposition and
  identifies the orbit of that single complete `(F,R)` point under the
  existing exact `Aut(N)`-by-joint-gauge profile. It computes the complete
  concatenated character lattice, independently reconstructs its canonical
  saturated kernel in Python, retains the exact F parent, and rejects genuine
  multiplicity. It does not enumerate all braidings, prove a supplied family
  exhaustive, partition a complete solution set, establish modularity or a
  ribbon child, or grant release or product authority.
  `atlas_profile_registry.py`,
  `atlas_profile_registry_proposal.json`, and
  `schemas/atlas_profile_registry_v1_proposal.schema.json` provide the first
  executable, proposal-only MC-1 through MC-3 atlas boundary. They fix the
  six open-world facets, the exact subject DAG, nine categorical profiles
  including the same-ribbon-child UMTC conjunction, six core predicates, and
  seventeen subject-typed core data items. Complete exact N/F and N/F/R remain
  primary profile coordinates; modular data cannot replace exact category
  identity.
  <!-- scientific-ref: Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2 -->
  External labels, pseudo-unitarity claims, and field absences cannot replace
  the required primary coordinates. The validator
  rejects self-release, has no verdict or writer authority, and deliberately
  leaves historical rulesets unchanged.
  `atlas_claim_contract_registry.py`,
  `atlas_claim_contract_registry_proposal.json`,
  `atlas_claim_record.py`,
  `atlas_claim_state.py`,
  `atlas_release_gate.py`,
  `atlas_assembly.py`,
  `atlas_edge_profile_registry.py`,
  `atlas_edge_record.py`,
  `atlas_edge_catalog.py`,
  `schemas/atlas_claim_contract_registry_v1_proposal.schema.json`, and
  `schemas/atlas_claim_records_v1_proposal.schema.json` plus
  `schemas/atlas_claim_state_v1_proposal.schema.json` and
  `schemas/atlas_release_gate_v1_proposal.schema.json` plus
  `schemas/atlas_assembly_v1_proposal.schema.json` plus
  `schemas/atlas_edge_records_v1_proposal.schema.json` and
  `schemas/atlas_edge_catalog_v1_proposal.schema.json` provide the
  proposal-only MC-4 record mechanism. They separate logical claim keys,
  proved-value claims, epistemic assessments, operational attempts, exact
  evidence replay, and exactly accounted assurance bundles with a declared
  logical artifact-locator token resolved by proposal callbacks; check shaped ancestry verdicts and the
  same-ribbon-child UMTC identity join; retain equal-value records in the
  supplied proposal set; and report unequal exclusive-value conflict
  candidates. Scientific conflict and current validity require guarded
  admission receipts. Each v2 CL/AS/AT record binds one validated `AB` identity.
  AB v1 binds the exact record assertion and asserted outcome to one
  self-contained complete proof-artifact package, reloads and freshly replays
  its exact bytes, requires an evidence-to-replay bijection, and checks a
  layout-neutral support-accounting digest. Independent proof paths remain
  independent compatible claims. This proposal mechanism does not establish
  that the producer supplied every expected record from a run, and its
  caller-supplied locator/parser/replayer callbacks have no release or
  admission authority. Evidence binds complete claim
  semantics and premise projections while complete premise records are
  separately retained and replayed. This removes ER-local evidence-history
  duplication only. The state proposal then binds exact validation-suite and
  admission receipts, closes a monotone admission-manifest lineage under all
  required-profile and premise dependencies, and keeps validity and lifecycle
  on separate explicit predecessor chains. No-op and sibling transitions
  reject; dependency-impact proofs are recomputed against the current exact
  manifest, so a newly admitted dependent cannot escape an earlier
  invalidation. Lifecycle retraction, operational outcomes, and nominal
  supersession cannot implicitly invalidate a claim. The folded receipt still
  states that released admission/current validity is not established.
  The post-admission proposal independently replays the exact expected roots
  and complete logical CL/AS/AT closure of a run, then compares both with a
  freshly unpacked claim bundle. Availability and current-policy coverage use
  separate scope-specific predecessor chains. Missing events remain
  `NOT_ESTABLISHED`; no-op and sibling heads reject; neither axis changes
  scientific validity. Availability covers every admitted historical claim
  and its complete resource closure. Policy coverage uses a complete
  object-scoped required/optional claim-key partition, retains every active
  effectively valid record—including unequal values—and requires each record
  to pass the current policy rather than selecting a preferred proof path.
  Conflict resolution is deliberately separate: `atlas_assembly.py` retains
  all equal-value proofs, types unequal exclusive-value groups, and blocks a
  conflicted assembly without changing scientific validity. Its assembled
  revision mechanically cross-checks every admitted CL and in-scope AS/AT key
  against policy scope, requires policy current claims to equal the complete
  ACTIVE/effectively-VALID state set, and binds the complete normalized-edge
  history, gate folds, expected receipts, artifacts, and revision lineage. An
  independently replayed exact spine-scope manifest prevents subset selection;
  the guarded-writer proposal checks one active revision per expected spine and
  returns `NO_WRITE_PROPOSAL_ONLY` without touching product storage.
  MC-5 typed edges reuse the same mechanism: an exact edge key is the CK
  subject, its positive role-typed result is the exact CL value, and the CL is
  the edge-record identity. The proposal registry fixes construction, reverse,
  Deligne-product, and external-mapping endpoint/equivalence semantics;
  structural controls retain repeated Deligne factors, replay reverse
  involution, reject shortcut/wrong-profile claims, retain equal proofs, and
  keep failures in AS/AT. Because an alleged result cannot safely choose its
  own conflict domain, `atlas_edge_catalog.py` assembles all keys selected by
  one finite run under one global policy/conflict fold. Every selected key has
  an exact CL/AS/AT disposition; internal product edges and external validation
  mappings are disjoint projections; one closed history has one global active
  revision; and each predecessor replays with its own run context. The
  nonmutating edge writer returns `NO_WRITE_PROPOSAL_ONLY`. Selected-run
  accounting is not universal relation completeness, and all mathematical
  witness callbacks remain proposal-only under ADRs 0029 and 0033.
  `identity_domain_registry_successor.py` preserves the
  immutable proposal-4 registry while giving new Atlas identities one
  pinned proposal resolution surface. `atlas_subject_artifact_registry.py` declares the
  dual-parent ribbon subject, N/F/R/pivotal/balanced artifact requirements,
  exact endpoint/common-parent relations, and the metric same-child relation.
  Subject/artifact proposal v10 implements accepted ADR 0032 at the registry boundary: local
  roles compile mechanically to explicit effective roles; every required role
  needs one or more validated instances with no arbitrary upper bound; every
  distinct supplied artifact is retained; witness parents and connected extras
  cannot substitute for coordinate anchors; and value applicability makes a
  positive UMTC explicitly require both balanced coordinates and the
  compatible-unitary metric without imposing that positive witness on a
  proved negative. `atlas_claim_record.py` enforces those policies within the
  proposal mechanism: it validates every registered artifact through typed
  callbacks, checks exact/direct-parent subject binding, retains all distinct
  alternatives, rejects substitutions and disconnected extras, and requires
  all proved-true conjuncts for a positive UMTC versus one or more proved-false
  same-child conjuncts for a negative UMTC. The callbacks are not released
  content-bound validators and carry no admission authority.
  `atlas_refinement_subject_identity.py` structurally replays a real scalar
  fixture's spherical/ribbon wrappers without copying coordinates or
  independently recomputing F/R coherence. `atlas_claim_bundle.py` physically
  interns full envelopes in a canonical fully tagged DAG, separately indexes
  declared roots and all reachable CL/AS/AT, and rejects unreachable physical
  nodes. Its ordinals are bundle-local and hashes never decide equality. It
  does not prove that the caller supplied every record expected from a run;
  that requires an independently replayed manifest/receipt. These mechanisms
  have no released admission, actual guarded-writer, assembled-view product,
  or product authority, and
  their registries list those release blockers. Routine bundle
  validation still expands complete logical envelopes. Release requires a
  demonstrated feasible full-scale run with complete exact-byte semantics; it
  does not prescribe streaming, materialization, or any fixed resource budget.
  Avoidable recursion/materialization remains an optimization opportunity only
  when changing it preserves that proposition.
  The current AT outcome list is only the minimal ADR 0028 proposal vocabulary:
  product release also requires an explicit lossless mapping for every existing
  campaign status, including resource-exhaustion and runner-error states, so
  none is silently collapsed into `TIMEOUT` or `IMPLEMENTATION_FAILURE`.
  `canonical_identity.py` now exposes a nonrecursive canonical-byte iterator
  and streaming SHA-256 proposal primitive with byte-for-byte oracle tests,
  including depth beyond Python's recursion limit. The legacy canonicalizer
  remains authoritative despite 500 deterministic randomized differential
  controls; independent cross-language vectors and the bundle integration have
  not closed, so the bundle validator has not switched yet.
  The human-reviewed ribbon identity decision is implemented in proposal v2:
  the subject key binds the exact balanced and induced spherical children,
  while convention-locked Drinfeld lineage remains a separate mandatory exact
  relation/admission premise for minting and validation. The compatibility-only
  v1 remint validates its old balanced, spherical, and lineage references
  against the complete artifact before producing the unique v2 identity; v1 is
  no longer a current registry profile. None of these wrappers has product
  authority.
  <!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
  `discovery_claim_registry.json` now
  also represents the accepted three-stage genesis order: no-ingest external
  route qualification, a blind product covering both released proposal
  coordinates with exactly-once category identity, and only then
  native-profile external-record validation. Exact external mapping remains a
  distinct stronger annex claim and is never invented for an underdetermining
  source record.
  These tools do not yet bind the successor gauge-lattice profile into product
  identity, release the profile/proposition/evidence validators or registries,
  persist the claim bundle or product snapshot, publish a real all-root
  manifest, assign dispositions, or supply the independent remint evidence.
  `canonical_gauge_lattice.py` and
  `jl/src/CanonicalGaugeLattice.jl` now provide the isolated accepted
  successor primitive: independent Smith/kernel paths reproduce the unique
  saturated row-Hermite character basis and verify annihilation, full nullity,
  saturation, exact gauge invariance, and non-orbit separation. It is not
  wired into legacy IDs before the successor profile and migration.
  `spine_origin.py` makes the proposal spine path fail closed unless its exact
  based-ring identity has either an authorized L0 replay/leaf origin or a
  released symmetry family/member/construction origin. The writer supplies
  the frozen L0 window; in-window symmetry objects require a matching category
  origin, while exact outside-window coordinates carry no L0-completeness
  claim. Replay assertion fields and caller-selected smaller windows do not
  self-authorize. The fixed category-origin adapter runs the committed Julia
  campaign replay without a wall-time cap and accepts only byte-identical
  canonical output from a clean matching code snapshot.
  `canonical_identity_migration.py` accounts for every old record, membership,
  parent, relation, campaign reference, historical mention, and test fixture
  in the current repository; its genesis mode rejects omissions and unresolved
  items within that development inventory. Genesis-ready validation now also
  resolves each complete target envelope byte-for-byte in a closed target set
  and rejects compatibility-only event-v2 targets. The local test set is not
  release authority. The amended design additionally requires human-reviewed
  release of the proposal identity-domain registry and edge-profile validators,
  product wiring of the locally controlled canonical multi-origin record
  assembly, and an all-authoritative-root migration manifest. These are
  necessary proposal controls, not scientific migration evidence. They do not
  release or mutate the current `SP-`/`EV-` KB. `kb_spine.py` and
  `kb_validity.py` separately reject detectable short-ID collisions as
  defense-in-depth while the human rule gate remains open.
- `symmetry_a1_s0.py` +
  `campaigns/symmetry_a1_s0_pilot_v1.json` +
  `jl/symmetry_a1_s0_replay.jl` — proposal-only, production-blind exact
  simply connected `A1` WZW S0 construction at the explicit structural pilot
  levels 1--4. It emits exact `N`, unnormalized `S`, topological twists,
  quantum/global dimensions, the positive total quantum dimension, and the
  WZW central-charge/anomaly phase in `Q(zeta_(8(k+2)))`. Python and
  independent Julia/Nemo implementations replay the exact modular identities;
  fresh-process external-source poisoning leaves canonical output unchanged.
  `F/R`, categorical refinements, and realization are explicitly absent, so
  its honest `EXACT_N_ST_PRESENT` adapter fails the product-origin authority
  gate. The level set is not permanent. The generic exact based-ring
  relabeling minimum was constructed factorially for all-self-dual `A1`. The
  proposal-only `based_ring_canonical_sat.py` path now reproduces its unchanged
  payload and complete automorphism order with source-bound CNF and two exact
  UNSAT certificates. Its immutable v1 DRUP route and retained direct encoding
  remain differential oracles. The accepted immutable v2 path in
  `based_ring_canonical_lrat.py` binds standard ASCII LRAT RUP-only proofs;
  `jl/src/BasedRingCanonicalLRAT.jl` independently parses and replays their
  ordered antecedents after the existing Julia implementation reconstructs the
  full payload and CNFs. Both versions use an exact three-stage shared tensor
  circuit with `O(B r^3)` auxiliary variables and `O(B r^4)` clauses for
  coefficient bit width `B`, without any scientific cutoff. Adversarial
  controls and the independent Julia reconstruction in
  `jl/src/BasedRingCanonicalSAT.jl`
  reproduce both the direct and compact propositions. The v2 contract requires
  assurance level 3: Python and Julia full replay plus the source-pinned
  Lrat-Trim development reference. The default CaDiCaL producer and Lrat-Trim
  checker are installed machine-locally by
  `../scripts/install_sat_evidence_tools.py`. The replaceable Python proposer
  dependencies are pinned separately in `../requirements-sat-evidence.txt` so
  they do not silently alter the trusted core validator-component bindings;
  neither dependency set, native tool, source pin, nor solver return has
  authority. Both persisted level-30 v2 claims have now passed initial and
  post-`fsync` fresh Python/Julia plus reference replay, and the complete
  affected regressions passed. The human integration decision is now recorded
  by ADR 0036. Its proposal-only successor in
  `based_ring_canonicalization_integration.py` separates exact N validity,
  unchanged canonical-identity admission, and the stronger legacy-pullback plus
  complete-`Aut(N)` context. An N-only subject consumes the first two records;
  F/R equivalence additionally consumes the third. Required-route,
  route-agnostic, and differential requests preserve the actual method and
  every failed attempt without a rank or resource threshold. Independent
  `jl/src/BasedRingCanonicalIntegration.jl` reconstruction covers the legacy
  selector and full automorphism action. The separate proposal-only
  `jl/src/BasedRingCanonicalSpineAdapter.jl` reproduces the current exhaustive
  F and joint F/R orbit identities without changing `jl/src/Spine.jl`. All
  successor records remain proposal-only. A fresh persisted-package rank-31
  replay has now passed in solver-disabled Python and independent Julia; both
  paths agree on the unchanged payload, legacy pullback, and complete
  order-two `Aut(N)` action. The package locator, released component bindings,
  typed failure boundary, guarded admission writer, component-bound replay,
  migration, and immutable rule release are still required before any product
  entrypoint changes or distinct `F/R` categories can be merged.
- `identity_domain_registry_artifact_v9.py` +
  `identity_domain_registry_artifact_v10.py` +
  `atlas_runtime_contract_v1.py` + `atlas_record_engine.py` +
  `atlas_support_record_v1.py` + `atlas_successor_admission_v1.py` — the first
  two ADR 0038 successor-runtime milestones. Identity v9 adds exactly the
  RuntimeContract, typed subject-resolution support, and typed
  additional-artifact relation support; v10 adds exactly assurance-bundle,
  generic record-admission receipt, and dependency-closed admission-manifest
  identities. Runtime candidate 2 supersedes the earlier support-only
  candidate and binds the exact Atlas vocabulary, effective root-to-v12
  subject/artifact contract, seven v12 component scopes, both support and
  assurance/admission schema/validator blobs, and the legacy claim contract
  only as a byte-exact differential target. It forbids ambient registry
  mutation, automatic successor fallback, legacy reinterpretation, scientific
  resource thresholds, and support/admission writer authority. The based-ring
  subject record retains complete logical N, N-validity-v2, canonical
  proposition, closed package, composite E3, component closure, and the
  unchanged subject without consuming the stronger context. A separate
  relation record binds that context to the subject and only the declared
  complete F or joint F/R quotient scope. The version-neutral engine now owns
  exact record maps, dependency closure, acyclicity, canonical graph
  accounting, and descendant projection; the legacy claim-state adapter
  reproduces its frozen dependency-edge bytes and full existing tests. The
  successor assurance freshly replays the exact E3 and complete support,
  receipts bind that assurance without becoming product rows, and a manifest
  requires the complete subject-to-relation dependency closure. One native
  Fibonacci vertical passes Python, Julia, and reference replay plus
  adversarial evidence/component/runtime/scope/dependency/authority and typed
  non-verdict controls. Exact E3 reuse is transaction-local and occurs only
  under identical runtime, package, E3, component, and route bindings. These
  remain release candidates. Successor N/F/R claims plus baseline state and
  common assembly are now implemented without event, writer, or product
  authority. The separate frozen legacy MC-4 differential now reproduces the
  complete claim-state, conflict, assembly, release-scope, and no-write writer
  proposal bytes exactly. The exact transaction-session RuntimeContract
  remint, real A1 session differential, single guarded writer, remaining frozen
  large differentials, migration, immutable release, and product activation
  remain open.
- `solver_verifier_contract.py` +
  `schemas/scientific_solver_request_v1_candidate.schema.json` +
  `schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json` +
  `schemas/scientific_verification_receipt_v1_candidate.schema.json` — the
  ADR 0039 proposal-only execution boundary. Four explicit solver query kinds
  distinguish one witness, partial completion, declared finite exhaustion,
  and proposed empty-locus proof. A solver bundle retains every already
  materialized complete presentation through distinct artifacts and exact
  origin accounting, even after an operational stop, but grants no verdict,
  category identity, admission, writer, or product authority. A verification
  receipt binds one closed proposition or one explicit set/equivalence
  certificate to a monotone cheap-exact plan, complete trace, runtime, route,
  implementation, and component closure. Reuse requires the complete binding;
  a hash-address hit still requires exact artifact-byte comparison, and
  repeated execution of one implementation cannot become independent
  evidence. Public receipt construction is split into closed-object,
  fresh-independent, assurance, set, equivalence, and state entrypoints; an
  exact global quotient must contain both C7 relation replay and C8 set
  closure. Assurance and state receipts cannot rerun category algebra.
  `jl/src/Verify.jl::verify_closed_scalar_object` is the first matching local
  executor: one exact scalar document is parsed once, fusion and applicable
  braided predicates run once, and classification consumes the proved lower
  rung. Scope-selected process-local proof states let F consumers stop after
  fusion and R/refinement/ordinary-spine consumers stop after braiding; only
  classification consumers run the classifier. F, R, and context-bound
  identity kernels parse their presentation once, and the context-bound path
  performs local proof before C7 equivalence-context reconstruction. The exact
  pair-equivalence kernel also parses each scalar endpoint once and reuses C1
  and fusion only for the identical in-memory object. These proof states have
  no serializer or independent-evidence authority. Standalone rung entrypoints
  remain independent differential oracles, and the matrix braided wrapper
  likewise reuses one parsed document and one pentagon result.
  `solver_verifier_object_executor.py` now emits a typed primary receipt for
  one complete scalar or genuine-multiplicity `spec@v3`; exact Z3 braided and
  `Rep(A4)` multiplicity-two fusion controls pass.  A separately resolved
  `scientific-frozen-parent-family@v1-candidate` binds supplied subject and
  positive receipt bytes without claiming a solution domain.  From it,
  `solver_verifier_equivalence_executor.py` selects one canonical pair and
  runs the C7 exact scalar relabel/gauge kernel without replaying the two
  parent object propositions.  The C7 receipt still has no global quotient,
  category identity, admission, writer, or product authority.
  `solver_verifier_solution_domain.py` separately binds the exact enumeration
  request and request-domain bytes, lossless bundle, every terminal object
  receipt, proved-positive family, and untrusted coverage candidate without
  declaring that family exhaustive.  The first profile-specific consumer,
  `solver_verifier_scalar_fusion_coverage.py`, freshly replays rank-one,
  witnessed main-slice-plus-empty-strata, or full-ideal child-atlas coverage.
  It consumes parent validity, requires every counted scalar-F point to be
  positively verified, and emits only a C0/C8 declared-family receipt.  Real
  rank-one, Fibonacci main-slice, and `Vec(Z_2)` full-atlas controls pass.  No
  equivalence, global quotient, identity, admission, writer, or product work
  is performed by this C8 endpoint.
  `solver_verifier_scalar_fusion_quotient.py` then optionally consumes the
  positive C8 receipt and replays the exact support-restricted
  character-lattice gauge classes, exhaustive `Aut(N)` actions, every
  class-action membership, and the resulting whole-family orbit partition.
  Its C0/C7/C8 receipt consumes all object and coverage parents without
  rerunning them, and it never replaces the retained presentations with one
  row.  Rank-one and `Vec(Z_2)` positive controls plus a false-membership
  rejection pass.  Category identity, admission, writer, product authority,
  parent admission, and independent/release replay remain separate open work.
  `solver_verifier_braided_child_executor.py` consumes one positive exact F
  parent and checks only the bound R child; it never repeats the parent's
  pentagon. A dependent child is typed by its positive fusion receipt and exact
  parent relation, not by a storage-profile whitelist; C0 requires parent bytes
  with no supplied R and exact child-to-parent N/F equality. The generic primary
  verifier likewise does not mistake a source/domain artifact profile for a
  proposition type: a content-bound complete artifact may request only its
  lower fusion proposition, preserving an established parent when an optional
  stronger child fails. Common proposal outputs still use distinct NF and NFR
  identities, including when rank-one coordinate bytes agree.
  `solver_verifier_scalar_braiding_coverage.py` separately proves a
  requested nonempty R family or exact empty R locus, and
  `solver_verifier_scalar_braiding_quotient.py` replays the one global joint
  F/R quotient over all positive pairs.  The receipt-only
  `solver_verifier_braiding_domain_accounting.py` then requires exactly one
  positive-or-empty terminal per supplied F parent and the joint quotient
  whenever any positive pair exists.  Rank-one, noncommutative `Vec(S_3)`, and
  complete `Vec(Z_2)` controls pass without minting identity or product rows.
  These stronger C8/C7 claims run only when requested; one-object discovery
  validity does not schedule them implicitly.
  `solver_verifier_proposal_adapters.py` and
  `jl/scientific_scalar_category_proposal_driver.jl` give the ordinary scalar
  N-to-F/proved-F-to-R routes and the A1 family-parameter constructor one
  lossless request/bundle interface.  Every normal-return proposal, origin,
  exact input, and producer output is content-bound before checking.  The
  solver ordinal is retained only as an origin: equal coordinates coalesce
  within one profile, while NF and NFR artifact identities remain typed even
  when rank-one coordinate bytes agree.  `verify_one_proposal` lets an
  orchestrating agent choose one archived proposal at a time but dispatches it
  only to the route-authorized primary F, dependent R-child, or complete A1
  verifier.  It returns a separate receipt and leaves the immutable bundle at
  `NOT_YET_VERIFIED`; it never schedules C7/C8.  The
  adapters grant no verdict, completeness, equivalence, identity, admission,
  writer, or product authority.  The rank-one category differential retains
  the standalone braided verdict while the parent-plus-child plan uses one C4
  predicate rather than two; the A1 level-1 proposal retains the exact primary
  constructor output and passes the same ordinary closed-object verifier.
  Candidate first-positive and NOCAT adapters now compile explicit requests
  and archive every complete member of a normally returned solver batch before
  verifier inspection; arbitrary-interruption streaming and general legacy
  activation remain open. These adapters release no rule or data.
- `closed_artifact_closure.py` +
  `schemas/closed_artifact_profile_registry_v1_candidate.schema.json` +
  `schemas/closed_artifact_closure_manifest_v1_candidate.schema.json` — the
  ADR 0040 `CR-1` proposal-only compact-reference boundary. A nonserializable
  compiled profile capability binds canonical descriptors to process-local
  validators without release authority. The manifest retains a nonempty root
  set, one exact assignment per artifact identity, and every typed dependency
  occurrence; its resolver requires the exact registry and all artifact bytes,
  rejects missing, extra, duplicate, cyclic, mistyped, noncanonical, and
  unreachable inputs, and retains both unequal byte sequences on an
  equal-address collision while publishing no root. Exact-JSON and opaque
  non-JSON controls pass through distinct registered profiles. Each artifact
  is validated once per resolver, a fresh resolver repeats the checks rather
  than consuming a prior cache, and a 2,000-node dependency chain is checked
  iteratively. This candidate invokes no category algebra and has no verdict,
  equivalence, admission, writer, database, independent-evidence, or product
  authority. `solver_verifier_cr1_adapter.py` now closes the already computed
  scalar-category proposal batches plus F-parent/R-child receipts through
  this boundary. It binds every proposal to its exact origin and producer row,
  rejects exchanged origin ownership, and checks the typed outer profile of
  every root reference. With every solver and one-object verifier entrypoint
  replaced by a fatal control during closure, the two receipt byte strings
  remain unchanged and the chain retains exactly one C4 parent predicate. The
  explicitly A1-scoped adapter closes the existing symmetry proposal and
  direct braided receipt; its constructor and verifier entrypoints are fatal
  during closure and the receipt bytes remain unchanged. Both routes now use
  one input-independent fixed candidate registry. Its reviewed scientific and
  route universe has 23 explicit artifact schemas, media interpretations, and
  role/target sets. Runtime-bound integration adds exactly five interface
  profiles—the CR-1 RuntimeContract, two typed runtime-bound roots, receipt
  state, and receipt assembly. The complete-envelope differential adds two
  transport-only identity-node/root profiles, so the compiled registry has 30
  profiles. Neither the five interface profiles nor the two transport profiles
  widen category or symmetry-family coverage. Input
  artifacts cannot expand the universe, and an unknown profile yields a typed
  unsupported non-verdict rather than a scientific rejection. The
  implementation profiles bind their complete outer bodies, expected logical
  component sets, source media profiles, and content-bound component
  identities. Compiled profile maps/descriptors and resolved reference/byte
  tables are mechanically immutable as well as noncopyable and
  nonserializable. The atomic adapter path reuses its already validated
  builder index instead of immediately validating the same immutable bytes a
  second time; its manifest is unchanged, while every later fresh resolver
  still repeats the complete validation. The real scalar-plus-A1 vertical
  passes under these stricter callbacks with unchanged receipts.
  `atlas_validator_component_registry_v14.py`,
  `atlas_validator_component_effective_v14.py`, and
  `atlas_runtime_contract_v2.py` now bind that compiler, the fixed registry
  identity, the effective component, and every selected implementation/schema
  byte through one candidate RuntimeContract; callers cannot inject callbacks.
  `solver_verifier_cr1_runtime_adapter.py` builds a single exact closure rooted
  at receipt assembly. Its state consumes only unchanged receipts and typed
  parent edges, and fatal controls prove that state/assembly invoke neither
  category algebra nor a writer. These artifacts still grant no scientific,
  admission, release, database, or product authority. Other category and
  symmetry profiles remain named capability extensions rather than implicit
  coverage. `solver_verifier_cr1_fresh_replay.py` now sends both closures as
  one canonical exact-byte batch to a new interpreter without files or an
  operational timeout. The child recompiles the fixed registry, resolves every
  byte and edge with category-algebra entrypoints made fatal, and returns exact
  assembly/state/root/receipt snapshots that match the parent byte-for-byte.
  Its receipt explicitly says that a fresh process is not an independent
  implementation or independent evidence. This same-implementation replay
  therefore did not satisfy the separate distinct-implementation obligation.
  `closed_artifact_archive.py` now persists a freshly resolved closure with
  every exact object written and fsynced before the manifest root is linked.
  It replays the complete closure from physical object bytes before root
  publication; exact retries are idempotent, while equal-address unequal-byte
  collisions and corruption beneath an already published root retain the
  conflicting evidence in quarantine and never repair or select one side.
  Controls cover interruption after the first object, before the root link,
  and after the root link but before the root-directory fsync.
  `solver_verifier_cr1_archive.py` removes caller registry choice, requires the
  effective-v14 RuntimeContract/component binding, and reloads the scalar and
  A1 receipt closures byte-for-byte with category algebra fatal. This is
  physical archive authority only: it grants no scientific, admission,
  product-writer, product, or release authority.
  `complete_envelope_cr1_bridge.py` now compactly represents every distinct
  valid old identity while preserving every logical occurrence and exact
  expanded byte. `complete_envelope_a1_oracle_capture.py` observes the
  unchanged final old assembly only after the frozen oracle returns normally,
  adds no timeout or inner-loop I/O, and publishes one coarse exact capture.
  `complete_envelope_a1_fresh_replay.py` mechanically spawns a new interpreter;
  a same-process caller cannot claim a fresh replay. The scientific crosswalk
  compares the complete A1 level-1 N tensor and exact F=-1/R=+i logical
  identities under only the declared `0/g0`, `1/g1` bijection. The current
  proposer/verifier/Runtime/fresh-replay/archive composition passes and the
  final result denies total semantic equivalence, census completeness, and
  independent evidence. The actual frozen-oracle capture and combined
  differential subsequently passed under the final Runtime binding: the
  unique 6,942,387,135-byte old assembly was compared completely, the current
  93-artifact archive replayed, and the scoped A1 N/F/R and local-coherence
  crosswalk agreed. A standalone Julia implementation subsequently resolved
  all 121 old-archive artifacts and 586 dependency occurrences and compared
  the complete old stream exactly under a content-bound receipt. This is
  independent evidence only for the old CR-1 closure/round-trip scope. A
  source-bound successor Julia implementation now validates the other 22
  exact-JSON profiles plus the current-A1 and representative-scalar route
  relations. Together the three receipts exercise all 30 fixed registry
  profiles without widening their declared scope.
  `solver_verifier_cr1_successor_adapter.py` now transports each unchanged
  positive receipt into distinct complete `F` and `R` presentation-evidence
  records. The scalar route retains its receipt parent; the A1 route derives
  both levels from one receipt while retaining an exact adapter `F -> R`
  dependency. A process-local nonserializable session validates one runtime
  trust root and reuses an expectation only for the same immutable resolved
  closure instance; a second instance replays the adapter-relevant bytes and
  joins. Fresh sessions remain required for independent or release replay.
  Fatal controls establish zero category
  algebra and the records deny scientific-claim, subject, equivalence,
  admission, state, writer, release, and product authority. Released
  component/runtime and environment authority and human immutable activation
  remain open for the scalar/A1 component. The guarded-writer boundary review
  is complete: a CR-1 archive or presentation-evidence record is not an
  admitted current view. Receipt-backed successor support/claim admission,
  exact category-canon identity, event/current-view semantics, common
  assembly, and the single product writer remain separate Stage-I integration
  gates.
- `solver_verifier_cr1_successor_compact.py` +
  `solver_verifier_cr1_successor_resolved.py` +
  `solver_verifier_cr1_successor_records.py` +
  `solver_verifier_cr1_successor_claim_compat.py` +
  `atlas_runtime_contract_v3.py` — the compact receipt-backed successor
  vertical. The immutable 30-profile CR-1 registry is extended by exactly
  seven reviewed profiles for adapter, based-ring identity, compact semantic
  subject, C7 result, support-v3, primary-only claim-v2, and RuntimeContract-v3.
  Both scalar two-receipt and A1 shared-receipt routes now pass the complete
  old-oracle C7 differential, fresh exact-byte closure replay, `SP2`/`XR2`
  reconstruction, dependency-occurrence accounting, collision rejection,
  support-v3, and v1-key/N-parent-compatible claim-v2. Closure construction
  runs no solver or local category algebra. Fixed resolved validators replay
  deterministic semantic/context/receipt joins; same-closure reuse is never
  independent evidence and a fresh closure revalidates. The focused
  compatibility implementation is byte-equal to the legacy claim-key/N-claim
  oracle without source-binding the legacy implementation. These records
  remain `PRIMARY_ONLY_NOT_ADMISSIBLE`. Independent C6 replay, a separate
  evidence-only assurance composite, and native N/context claim validation now
  exist, but none changes these primary records in place. Candidate admission,
  released runtime environment, immutable human review, current-view/assembly,
  and the guarded writer remain open.
- `exact_runtime_attestation_v2.py` +
  `solver_verifier_cr1_independent_c6.py` +
  `solver_verifier_cr1_independent_c6_records.py` +
  `solver_verifier_cr1_successor_compact_c6.py` +
  `atlas_runtime_contract_v4.py` — the process-local receipt-backed C6
  mathematical executor and its registered exact-byte evidence closure.
  Runtime v2 adds a domain-separated C6 execution context while delegating
  every environment-body check to immutable v1.
  The executor freshly replays exact adapter/source-receipt/logical-transport
  joins, retains the primary receipt evidence closure, and invokes only the
  separately implemented Atlas F/R Julia kernels. The scalar route uses an
  independent F process plus a full independent F/R process; A1 shares one
  full braided execution while emitting distinct F and R receipts. Positive
  routes, exact transport differential, F/R mathematical mutations,
  implementation distinction, collision controls, and absence of primary
  solver/equivalence/admission/writer authority pass. The immutable 37-profile
  successor registry is preserved byte-for-byte and extended by ten explicit
  C6 profiles for runtime-v2, the source-bound profile RuntimeContract,
  implementation, kernel, logical N/F/R, complete NF/NFR transports, and the
  receipt wrapper. The resulting 47-profile closure passes fresh resolution
  with all category-algebra entrypoints fatal. Component/effective v17 and
  Runtime-v4 bind the route compiler and every selected source byte; the old
  generic receipt profile remains fail-closed. A C6 wrapper alone still has no
  assurance, admission, release, current-view, writer, or product authority.
- `solver_verifier_cr1_c6_assurance.py` +
  `atlas_validator_component_registry_v18.py` +
  `atlas_validator_component_effective_v18.py` +
  `atlas_runtime_contract_v5.py` — the receipt-backed C6 evidence-composition
  boundary. Primary claims are fully validated only in their unchanged native
  37-profile closure; independent wrappers are fully validated only in their
  unchanged native 47-profile closure. A fixed Runtime-v3 validator and a
  nonserializable capability issued by the fixed source-bound Runtime-v5
  loader are both mandatory. Exact shared references and canonical bytes are
  then joined, without pretending that a 47/49-profile descendant registry is
  the original validator capability. The immutable 47 descriptors are
  extended by exactly two assurance profiles, yielding the 49-profile registry
  `closed-artifact-profile-registry-sha256-6ba5f29e7e53b1bd5a1c184fb2c8a4d78bba7803700dbb9b0e356c7f1daec612`.
  Component-v18, effective-v18, and Runtime-v5 bind the compiler and exact
  source closure. Scalar two-receipt and A1 shared-receipt routes pass native
  validation, exact F-to-R assurance construction, and fresh 49-profile
  no-algebra replay; cross-route evidence, collisions, missing runtime, raw
  Runtime-shaped documents, invented native N/context evidence, and old
  admission-v1/v2/v3 acceptance fail closed. These composites explicitly
  remain non-admissible and grant no category-identity, equivalence, release,
  current-view, writer, or product authority. Candidate admission, released
  component/environment authority, and immutable activation remain open.
  Exact source-import syntax is now reused only for an
  identical repository-relative filename and byte string; fresh scalar/A1
  differential replay preserved all mathematics and negative controls. The
  remaining Runtime-v4 import/identity cost is tracked separately, and source
  validation is never skipped.
- `solver_verifier_cr1_native_n_context.py` +
  `atlas_validator_component_registry_v19.py` +
  `atlas_validator_component_effective_v19.py` +
  `atlas_runtime_contract_v6.py` — the native Atlas N/context and separately
  bound claim-validation boundary. The immutable 49-profile assurance registry
  is preserved byte-for-byte and extended by nine exact profiles for the Atlas
  subject record, context-relation record, complete equivalence-context
  identity, candidate-admission receipt and manifest, native N support, native
  context support, F/R claim validation, and source-bound Runtime-v6. The
  resulting 58-profile registry is
  `closed-artifact-profile-registry-sha256-9280a66ba9feb8dbff246a05b6dbed6d6601d63b8a513878b8e613d87c91425a`.
  Native N support keeps context out of the lower subject proposition. Native
  context support separately checks the exact relation endpoints, canonical
  proposition, E3 package/result, complete pullback and `Aut(N)` action,
  receipt, and closed manifest. F/R validation first replays the unchanged
  49-profile assurance, then preserves the exact F-to-R parent chain without
  rerunning E3, C4, C5, C6, C7, or a category solver. Scalar two-receipt and A1
  shared-receipt routes pass fresh 58-profile replay; cross-route substitution,
  partial `Aut(N)`, manifest omission/substitution, collisions, missing runtime,
  raw Runtime-shaped inputs, and old admission-v1/v2/v3 parsing fail closed.
  The measured full diagnostic took 1,836.18 seconds with a 1,137,360,896-byte
  maximum resident set and no swap; these are observations, not scientific
  limits. Claim validation states only that later candidate-admission
  prerequisites were validated. It grants no admission, category identity,
  equivalence, release, current-view, writer, or product authority. The
  distinct candidate-admission version is implemented below.
- `solver_verifier_cr1_candidate_admission.py` +
  `atlas_validator_component_registry_v20.py` +
  `atlas_validator_component_effective_v20.py` +
  `atlas_runtime_contract_v7.py` — exact validated-presentation candidate
  admission over the immutable 58-profile native claim boundary. Four new
  profiles bind a source-bound Runtime, admission assurance, receipt, and
  closed manifest, yielding the 62-profile registry
  `closed-artifact-profile-registry-sha256-c98e713676c8f9722bc59b2fbe81e50f1b181baa79b8ac0d0d6a04fb0ea7c310`.
  An F-only manifest is complete in its declared fusion-presentation scope; an
  R admission is valid only with the exact F receipt named by its native R
  validation. Every manifest row directly accounts for level, receipt, and
  target. Cheap exact joins precede native replay, and the F node recursively
  proved by R is reused only inside private empty transaction state. Scalar
  two-receipt and A1 shared-receipt routes pass F-only, F/R, and fresh
  62-profile no-algebra replay. Cross-route parent substitution, R-without-F,
  duplicates, missing target/runtime, raw or forged runtime capabilities,
  source-media substitution, collisions, old admission parsers, and all
  30/37/47/49/58 predecessor registries fail closed. The full diagnostic took
  2,316.65 seconds with 1,137,967,104-byte maximum RSS and no swap; these are
  observations, not limits. Candidate admission is presentation-level only.
  It grants no category identity, equivalence, released admission,
  current-view, writer, or product authority.
- `solver_verifier_cr1_category_membership.py` +
  `atlas_validator_component_registry_v21.py` +
  `atlas_validator_component_effective_v21.py` +
  `atlas_runtime_contract_v8.py` — exact candidate category-identity
  membership over the immutable 62-profile presentation-admission boundary.
  Four new profiles bind a source-bound Runtime, membership assurance,
  receipt, and closed manifest, yielding the 66-profile registry
  `closed-artifact-profile-registry-sha256-372edc98223307f391f696d6973956d98bd4b3a4ba3eb2141db34664b27db823`.
  The membership is an edge from an admitted presentation to the complete SP2
  identity already reconstructed by native C7 evidence; it does not mint a
  second category identifier or rerun category algebra. F uses
  `equivalence@v1`; R uses corrected joint F/R gauge equivalence and must
  project byte-exactly to the retained F membership. Scalar and A1 routes pass
  F-only and F/R construction, fresh 66-profile replay, exact-envelope and
  dependency accounting, collision, missing-dependency, ruleset, R-parent,
  cross-route, predecessor-registry, runtime-capability, and false-authority
  controls. The final diagnostic took 3,547.80 seconds with a
  1,147,060,224-byte maximum RSS and no swap; these are observations, not
  limits. This candidate grants no independent-C7, C8/global-quotient,
  current-canon, uniqueness, released-equivalence/admission, writer, or product
  authority. The separately bound independent C7 candidate required before
  authoritative promotion, deduplication, or writing is the next layer.
- `atlas_fr_independent_c7.py` +
  `solver_verifier_cr1_independent_c7.py` +
  `atlas_validator_component_registry_v22.py` +
  `atlas_validator_component_effective_v22.py` +
  `atlas_runtime_contract_v9.py` — genuinely separate complete C7 replay over
  the immutable 66-profile membership boundary. Four new profiles bind the
  exact 65-file mathematical implementation, Runtime-v9 capability, replay and
  manifest, yielding the 70-profile registry
  `closed-artifact-profile-registry-sha256-61b3670874111b19da1d10a94cf1a6e9bc93a0869737c9cf31738721e2c8990e`.
  The source, effective-component and Runtime semantic digests are
  `99455ce930cfcc85acf5280c7460899954102320ecc8bf4912c597295e12956c`,
  `acabffef631ace742410df35a51250471f99b7aa82a1d50fb5e9fd734cd74dfa`
  and
  `abce249a53b239b243df27015515eecb937e153644d0d0fcad6d6bd2bc1a3416`.
  Complete unit-fixing minimizer-fibre enumeration has no cutoff; F and joint
  F/R coordinate universes, character matrices, saturated lattices and exact
  monomials are independently rebuilt, with primary C7 entrypoints poisoned.
  Scalar and A1 construction plus fresh resolved replay pass in 6,957.25
  seconds with maximum RSS 1,144,094,720 bytes and no swap. These are
  observations, not limits. The result is candidate assurance for complete
  multiplicity-free scalar/A1 presentations only. Genuine multiplicity fails
  closed to `equivalence@v2`, and no C8/global quotient, released equivalence
  or identity, category canon, uniqueness/novelty, current-view, writer or
  product authority is granted.
- `atlas_validation_session.py` — a nonserializable, candidate-only
  transaction boundary over admission-v3, baseline state, and common assembly.
  One session binds one exact operational execution and one private replay
  transaction. Complete manifest identities are collision-compared, cached
  evidence-package members are reread byte-exactly, malformed local state or
  assembly fails before dependency replay, and each deterministic state or
  assembly is built once per exact parent binding. State/assembly invoke no
  F/R, pentagon, hexagon, ideal, or equivalence procedure. Independent and
  release replay require new sessions; the standalone public entrypoints stay
  fresh-transaction differential oracles. `atlas_claim_bundle.py` now mints
  and validates its root identity through the byte-equivalent streaming path,
  with the full physical/logical codec regression unchanged. The frozen legacy
  state/assembly/no-write path is also byte-identical. RuntimeContract remint
  and the captured old/current A1 N/F/R differential are complete at candidate-
  evidence scope. They do not supply released environment/component authority,
  exact equivalence, category-canon membership, current-view membership, or
  writer authority.
- `symmetry_a1_s1.py` + `symmetry_a1_s1_campaign.py` +
  `campaigns/symmetry_a1_s1_release_v1.json` +
  `schemas/symmetry_a1_s1_artifact_v1.schema.json` +
  `jl/src/A1WZW.jl` + `jl/symmetry_a1_s1_generate.jl` +
  `jl/symmetry_a1_s1_replay.jl` +
  `jl/symmetry_a1_s1_spine_identity.jl` — first released finite,
  production-blind
  category-producing A1 slice. For exactly levels 1--4 it materializes every
  compact-gauge exact `N/F/R` coefficient using the positive-root q-Racah
  formula. The primary constructor imports no verifier; the independent
  implementation reconstructs every formula and exact key universe, then runs
  the general pentagon, both-hexagon, rigidity/invertibility, and modular
  checks. A fresh replay is required before the origin adapter may return
  `FULL_CATEGORY_REPLAYED`. The modular cross-check is
  `MTC_pseudounitary`; compatible unitarity and microscopic realization are
  not claimed. Level 5 is exercised only as a no-coded-cap control and is not
  part of the released manifest. The governed no-ingest campaign persists and
  resumes every member byte-exactly, closes the finite family quantifier,
  matches levels 1--4 to the unique released L0 leaves at rank/position
  `2/1`, `3/1`, `4/2`, and `5/3`, and independently remints ordinary scalar F
  and joint-F/R spine identities in Python and Julia. An L0 match is only a
  based-ring origin; a category-coordinate F/R presentation merges only after
  complete ordinary exact equivalence. Clean snapshot `613ebcf` ran and
  replayed the whole finite family again before writer-only promotion; the
  released family has `FAMILY_PARAMETER_COVER_REPLAYED`. Higher-level
  expansion still requires the lossless scalable based-ring identity work;
  broader root data and closure operations remain separately selected work.
- `symmetry_a1_s1_crosspath.py` +
  `campaigns/symmetry_a1_s1_category_crosspath_level_1_v1.json` — governed
  two-phase comparison of the ordinary category and A1 construction lanes.
  Phase one gives only released-L0 `R2_001` N data to the strict category
  solver, freezes complete exact F and braided F/R coverage plus quotient
  evidence, and reads neither the symmetry release nor the prior product KB.
  Phase two freshly replays that evidence before loading A1 level 1, then runs
  the general verifier and collision-safe scalar identity path on every
  category presentation. Clean snapshot `56b25b5` certified 2 F orbits and 4
  joint F/R orbits; pair 4 is the unique positive-chiral A1 level-1 match. A
  second solve reproduced projection
  `7c56d4b6c849ff532cd0635ead11a33debd84a1bb6d81fac442f13e6a9a2ddb7`
  before writer promotion with `FULL_CATEGORY_CROSSPATH_REPLAYED`. This is one
  complete N/F/R cross-path, not a unitarity, novelty, realization, family
  expansion, or category-census claim.
- `export_spec.py` / `db_verify_julia.py` / `db_roundtrip_julia.py` — answer-key lane (external corpora → spec@v1 → classifier → closed-loop roundtrip).
- `kb_ingest.py` / `kb_assemble.py` — the dynamic KB (intent-event-first, plan-then-commit,
  idempotent; the registry rule-set release is also a mechanized writer action).
- Witness chain — `jl/witness_replay.jl` + the witness-replay playbook (engine-free replay of emitted witness@v1 certificates through SparsePolys).

## External validation snapshots

The two online external databases and the local Kac external database are
validation inputs, never production dependencies. Raw corpora, the Kac
archive/executable, and the full Kac source/derived captures live in the
separate external-data workspace. Follow the
[installation and operation runbook](../docs/INSTALL_AND_OPERATE.md), then
configure them with `ANYONWIKI_DIR`,
`GANNONHOEHN_DIR`, `KAC_ARCHIVE`, `KAC_BIN`, `KAC_SOURCE_CAPTURE`, and
`KAC_VALIDATION_DERIVED`; none of their absolute paths is committed.

[`sources/manifest.json`](../sources/README.md) pins exact content. Its tree identity is computed from
records sorted by NFC-normalized POSIX-relative name, each encoded exactly as
typed NUL-delimited directory/file records (file records additionally carry
the ASCII file SHA-256), so empty directories are identified while absolute
paths, mtimes, permissions and machines do not affect it. Symlinks and special
files fail closed. Relative names are rooted at the source-specific logical
root recorded in the manifest—AnyonWiki's resolved `data/` or exactly
`GANNONHOEHN_DIR`—never at the autoTQFT repo. A new contributor copies the same
snapshot package, changes only the env paths, then runs:

```bash
python3 prototype/gen_sources_manifest.py --check
python3 prototype/gen_kac_reference.py --check-derived-v1
```

Never use `--write` to make a migrated machine pass. A hash mismatch means
different bytes and therefore a different versioned external snapshot. Missing
corpora make the external-validation lane unavailable; they do not block the
blind production chain or the hermetic pre-push suites.

The pinned Kac executable is platform-specific even though the captured JSON is
portable. A contributor on an incompatible host can check the capture,
recompute the validation-derived layer, and do all ordinary work; full
official-program generative replay needs a compatible host or VM. Another
official platform binary is useful independent corroboration but receives its
own version and binary hash rather than replacing this pin.

Kac capture waits for the program's protocol prompt or process exit, not a
short idle interval. `KAC_COMMAND_WATCHDOG_SECONDS=0` (the default) disables
the optional transport watchdog; any positive-watchdog expiry rejects the
whole observation so a truncated transcript cannot become source evidence.

## The ladder (R2 consistency)

- `verify_based_ring.py` — `BasedRingProfile@v1` (L0): the fusion-ring axioms, exactly.
- `verify_fusion_category.py` — the pentagon equations (F-symbols) over a number
  field (exact, L1), plus two fusion-category axioms the pentagon alone does not
  force: **every associator F-matrix is invertible** (an isomorphism — a degenerate
  pentagon solution on a lower stratum is not a fusion category) and **F-symbol
  coverage** (every all-non-unit allowed channel must be supplied, else a missing key
  would silently default to 0). Multiplicity N>1 → `UNSUPPORTED`.
- `verify_braided.py` — the two hexagon equations (R-symbols, L2), plus **R-symbol
  coverage** (every allowed channel present) and **non-degeneracy** (every R invertible,
  |R| ≠ 0 — a braiding eigenvalue is invertible).
- `verify_modular.py` — derives quantum dimensions, twists, the S-matrix and the
  chiral central charge `c` (Gauss sum) from `(N, F, R)`, checks modularity (L4) and the
  full modular-data admissibility (Verlinde reproduces the fusion, S²=C, S unitary,
  S symmetric, T finite order, (ST)³ = e^{2πi c/8} S², |Gauss| = D); a degenerate S →
  `NOT_MODULAR`. It also evaluates the two gauge-invariant unitarity tests:
  pseudo-unitarity via the F-bubble `[F^{a a* a}_a]_{1,1}` (the categorical |d| equals
  the Frobenius-Perron dim) and a unit-modulus monodromy diagnostic
  `R^{ab}_c R^{ba}_c` (|R| = 1). NOTE (ADR 0011): this legacy sympy lane historically
  folded these into a pass/fail gate — superseded semantics kept only as the E3 oracle;
  the Julia classifier records them as the unitarity classification flag (non-unitary =
  classified, never rejected). The one residual (recorded in `data.assumptions`): the
  tests are read in the presented gauge; full unitarizability of an arbitrary
  presentation is not separately certified. The admissibility and unitarity comparisons
  run as exact domain arithmetic in the modular data's number field K = ℚ(θ)
  (exact AND fast).

Each higher checker runs the lower one first as a necessary condition.

That dependency statement describes mathematical ancestry, not an
unconditional Stage-I execution ladder. ADR 0024 compiles only the branch and
claim lanes actually requested: optional braided or refinement data cannot
erase a proved fusion result, and global solving, quotient, census, and genesis
are separate propositions.

## Candidate-scoped Stage-I discovery adapters

- `theory_candidate.py` and `discovery_campaign.py` freeze an untrusted
  proposal, exact claim plan, clean Git snapshot, source firewall, and no-writer
  authority.
- `first_positive.py` plus `jl/first_positive_runner.jl` may expose one exact
  verifier-positive presentation. A claimed complete presentation is checked
  as the same bytes; only a payload explicitly declared as partial constraints
  may be completed. Timeouts, unsupported representations, solver misses, and
  failed checks are `UNRESOLVED`, never nonexistence or completeness evidence.
- `first_positive.py replay` and `jl/first_positive_replay.jl` independently
  rerun the bound exact verifier in a fresh process before downstream use.
- `candidate_equivalence.py` decides one frozen candidate/reference pair. It
  first proves the candidate profile and the reference based ring. Exhaustive
  nonisomorphism of their exact fusion tensors is a necessary-invariant
  exclusion even when an external record has no F/R presentation. Same-ring
  complete scalar presentations use exact character-lattice gauge orbits;
  same-ring matrix-valued close matches remain unsupported rather than being
  separated by a failed witness search.
- `source_universe.py` defines the lossless source-local substrate required by
  both novelty and genesis. Raw external bytes stay in their pinned snapshot
  and are addressed by portable source-relative paths plus exact hashes;
  based-ring, categorification, modular-data, and Kac-query records remain
  typed and source-local before entity resolution. A comparison may be a full
  exact `spec@v3` presentation or an `exact-reference-invariants@v1` profile.
  The latter can prove distinctness but never equivalence. Envelope validation
  grants no completeness or mapping authority by itself: each source-specific
  primary and independent replayer must rescan every source item and
  authenticate each mapping.
- `source_universe_anyonwiki.py` and its independent implementation release
  the frozen public-membership universe at 5,040 items and 2,745 records. Every
  record has a terminal exact rank and integer-fusion-tensor comparison
  profile. The separately pinned online authentication proves only that the
  local commit matched the official refs at the recorded observation time.
- `ghy_online_capture.py`, `source_universe_ghy_online.py`, and
  `source_universe_ghy_independent.py` implement the current frozen
  Gannon--Hoehn--Yamauchi path. The official listings, rather than
  an older partial mirror or a rank window, define membership. Every listed
  `.html`/`.m`/`.std` response is retained, including 404 bodies; records use
  the listing locator as their stable source-local identity while every
  parseable source-declared ID remains a separately bound assertion. Exact
  necessary invariants are exposed only when all present machine records parse
  and agree. A separate implementation reconstructs listing membership and the
  same exact profiles from the HTML serialization, including expanded
  simple-orbit multiplicities. Missing fields and cross-representation
  conflicts remain explicit nonterminal source states. The independently
  replayed universe contains 2,038 items and 677 records: 655 exact mappings,
  21 field-absent records, and one parse conflict. The legacy
  `source_universe_ghy.py` adapter covers
  only its pinned local mirror and cannot establish the online listing
  universe.
- `source_universe_kac.py` and its independent implementation replay every
  point in the explicit finite Kac v2 query: 426 records, including 130 at
  full-fusion depth and 296 metadata-only records. The finite query is not a
  Kac capability boundary, and mapping replay does not upgrade metadata-only
  source rows to full category data.
- `source_universe_own_canon.py`, its independent implementation, and
  `source_universe_own_canon_release.py` bind the pre-genesis novelty reference
  at 5,569 source items and 5,542 records. This is the historical/debug own
  canon, not the clean product canon that genesis must create.
- `novelty_dossier.py` preserves the original fail-closed v1 contract over the
  own canon, all three external source-local inventories, and a synthetic
  versioned-literature-universe model. That literature model is legacy
  compatibility evidence, not the Stage-I target: open literature is not a
  finitely replayable database and no repository searcher is planned. The
  original `novelty-reference-inventory@v1` also cannot be used for real-source
  release because it assumes every usable record is a full local `spec@v3`.
  A successor action must consume the typed finite-database substrate above,
  separately prove universe enumeration and every record mapping, and attach a
  documented candidate-bound open-literature audit after a positive is frozen.
  Although four source-specific replay implementations now exist, they are not
  yet wired into that successor action; GHY also retains 22 explicit
  mapping/adjudication residuals. The v1 dossier therefore remains fail-closed
  and cannot claim novelty, ingest data, write the product, or accuse an
  external source of error.

The positive solver still consumes the complete solution lists returned by
the current exact solver APIs before selecting the first verified witness;
“first” therefore means first exposed verifier-positive, not a streaming or
exhaustive claim. Partial scalar F constraints and general matrix solving are
also still unsupported. These are named capability limits, not truncations of
the equations or scientific standards.

## Exact substrate

- `numberfield.py` — the exact-arithmetic foundation every checker verdict rests on
  (within the demoted E3-oracle lane — ADR 0012; the trusted verdicts rest on the Julia
  core's QQBar).
  `is_zero` is **exact** (0 iff the minimal polynomial over ℚ is `t`) — never a
  numerical threshold; `zero_status` is the 3-valued form (`zero` / `nonzero` /
  `unknown`, so an inconclusive exact test is reported, never guessed — used by the
  hexagon checker); `exact_sign` is the exact sign (no float threshold, used to pick the
  positive Perron eigenvector); `as_root_of_unity` canonicalises a value to its cyclotomic
  form (so a solved F/R-symbol verifies in seconds). `Field` exposes the exact
  algebraic-field domain `K = ℚ(θ)` for hot-loop domain arithmetic (coefficient vectors,
  `== field.zero`), which is how `verify_modular` runs the admissibility (exact AND fast).
  Lean-portable (minimal-polynomial representation), per
  [ADR 0006](../docs/decisions/0006-verification-engine.md) §7.
- `singular_backend.py` — an **optional, untrusted** [Singular](https://www.singular.uni-kl.de/)
  backend (per-wall escalation, [ADR 0008](../docs/decisions/0008-layered-search-tooling-assurance.md) §5):
  when on PATH it re-computes an ideal's Krull dimension, the 0-dimensional `vdim`, and
  `vdim_radical` (the number of *distinct* solutions — what certifies an enumeration
  complete), differentially confirming R4 completeness at E3 (`EXACT_CROSS_CHECKED`). It now
  builds a **number-field ring** `ℚ(a)` with `minpoly` for non-rational (radical) coefficients,
  so a radical-coefficient ideal (e.g. the hexagon ideal after F is substituted) is
  cross-checkable, not just the rational case; an ideal it still cannot read is reported
  un-cross-checkable, never silently mishandled. Absent, the core stays pure-Python at E2 and
  records the missing capability as a first-class blocker.
  In the Julia production path, ordinary hexagon-vdim witnesses replay immediately. On a
  multiplicity mismatch, the radical engine is only a proposer/diagnostic: the replayed
  quotient Groebner basis supplies its standard-monomial basis, and the exact rank of the
  characteristic-zero trace pairing certifies the number of distinct geometric points.
  A failed or absent trace-form replay remains residual and cannot populate the
  release-facing braiding-completeness grade.

## Cheap obstructions (the cascade's cheap tier, ADR 0006 §3)

- `obstructions.py` — rigorous NECESSARY conditions that rule out a braided/modular
  categorification of a fusion ring *without* the pentagon/hexagon solve:
  **commutative fusion** (braided ⇒ a commutative Grothendieck ring; self-contained)
  and **FPdim(C) is a d-number** ([Ostrik, arXiv:0810.3242v2,
  Corollary 1.3](https://arxiv.org/abs/0810.3242); the exact criterion used by
  the checker is Section 2.3, Lemma 2.7). A failure is a cheap
  non-existence certificate — e.g. `Vec_S₃ → OBSTRUCTED` (non-commutative, so not
  braidable) — while passing every condition is *not* existence. Each condition
  records its trust basis (a directly-proved condition is more self-contained than
  one resting on a cited theorem).
  <!-- scientific-ref: Ostrik_FPdim_d_number@arxiv_0810_3242v2 -->

## Categorification solver (L1, ADR 0006)

- `categorify.py` — given a fusion ring (no F-symbols), *propose* F-symbols by
  solving the pentagon equations (sympy, untrusted), then *certify* each candidate
  with the L0 pentagon checker plus a non-degeneracy check — trust rests on the
  checker, not the solver. A cheap d-number obstruction can refute categorifiability
  first. On the regression fixtures it finds Fibonacci's two branches
  (Fibonacci and Yang–Lee, a Galois orbit) and the three H³(Z₃, U(1))
  associator cocycles; multiplicity → `UNSUPPORTED`. These fixture counts are
  not a general completeness guarantee for this proposer. This is the
  discovery direction (produce the data), atop the checkers (verify the data).

## Object identity — the linchpin (R3, ADR 0007)

- `identity.py` — the linchpin primitive: when are two objects THE SAME? Two graded
  layers, each rigorous.

  **R3a — fusion-ring identity.** A **fusion-ring isomorphism** (a unit-preserving
  basis bijection preserving every fusion coefficient), decided exactly in integer
  arithmetic, rigorous both ways: an isomorphism is a checked witness (`SAME`), an
  exhaustive search finding none is a certificate (`DISTINCT`, with the
  distinguishing invariant). `canonical_form` gives a relabel-invariant key — the
  join primitive for dedup / novelty. Validated against hand-derived automorphism
  groups: Vec/Fibonacci/Ising 1, Z₃ 2 (`Aut(Z₃)`), toric code 6 (`S₃`, permuting
  e,m,f), Vec_S₃ 6 (`Aut(S₃)`).

  **R3b — modular-data refinement.** Fusion-ring identity is only *necessary* for
  categorical equivalence, so `modular_equivalent` sharpens it with the gauge-invariant
  modular data. It scans the R3a isomorphisms and keeps those carrying the twists
  **T** (exactly): the S-matrix is a fixed function `S = f(N, θ, d)` of the fusion
  ring and the twists, so a fusion-ring iso that carries **T** carries **S** too —
  comparing twists is sufficient for equality of the derived modular data under
  that relabeling, not for equivalence of the underlying category. `DISTINCT`
  when none match (different gauge-invariant modular data proves inequivalence);
  `MODULAR_DATA_EQUIVALENT` when some relabeling matches (candidate corroboration only
  because inequivalent categories can share modular data; the rigorous positive
  certificate is R3c). Concretely: the toric code's
  fusion-automorphism S₃ (6) collapses to the twist-preserving Z₂ (2), and semion
  vs anti-semion — identical fusion ring and S-matrix — are separated by the twist
  alone (θ_s = i vs −i, c = 1 vs −1).

  **R3c — explicit gauge witness.** `gauge_equivalent` upgrades a modular-data match
  to a rigorous `SAME` by exhibiting the vertex gauge `u` and relabeling `σ` and
  checking *exactly* that gauge-transforming `(F, R)` and relabeling reproduces
  `(F', R')` on every symbol (propose the gauge by branch-free multiplicative
  elimination — all gauge-law exponents are ±1 — then verify; trust rests on the
  re-check, not the solver). `equivalent` orchestrates the whole ladder R3a → R3b →
  R3c into one verdict. Validated by gauge-and-recover: gauging Fibonacci's F and the
  toric code's R yields a still-valid UMTC (a non-circular guard on the gauge law)
  that R3c recovers as `EQUIVALENT`.

## Categorification completeness (R4, ADR 0007)

- `completeness.py` — legacy Python candidate enumerator for fusion-category structures.
  It removes continuous gauge freedom by a
  **transverse gauge-fix** — the gauge acts on `log F` through an exponent matrix
  `M` (entries ±1), so fixing a full-row-rank set of F-symbols to 1 kills exactly
  the continuous gauge. A Gröbner basis may certify that the slice is
  zero-dimensional, but `COMPLETE` additionally requires three independent logical
  obligations: exhaustive distinct-point enumeration, coverage of every lower gauge
  stratum, and a complete gauge-orbit quotient. The helper
  `identity.fusion_gauge_equivalent` proves SAME by an explicit witness; returning
  false does not prove DISTINCT. The legacy path therefore returns `UNRESOLVED`
  whenever any count, stratum, or quotient obligation is missing, while preserving
  every checker-verified candidate. The Julia exact-core coverage and quotient
  contracts are the production authority. Known-count fixtures remain regressions:
  Vec 1, Fibonacci 2, Z₃ 3 and Ising 2; they are not substitutes for certificates.
  C4 can prove a lower-stratum
  union empty for a no-categorification claim, but that monotone EMPTY route does not
  enumerate a surviving lower stratum; global positive-F enumeration remains open until
  every surviving chart is solved and quotient-deduplicated. When the optional
  `singular_backend` is present it computes the non-degenerate radical count and
  lower-stratum dimensions. Those results may close the count and stratum gates, but
  they do not by themselves close the quotient.
  C4 also has a full-determinant toric **EMPTY-only** route: sparse exact storage represents the
  complete presolved polynomial system. Smith character reduction plus an exhaustive bounded
  zero/nonzero branch cover can provide the proof; alternatively,
  `toric-branch-witness@v3` can replay one exact identity in the complete transformed localized
  ideal without claiming that an exponential branch table was enumerated. Finite-field support
  reduction is proposal-only and requires an exact `QQ` recheck. This is not a sparse substitute
  for a Gröbner basis, and it cannot enumerate a surviving component; positive solution
  extraction still uses the full chart ideal and exact per-table verification.
- `braid_completeness.py` — the **hexagon analogue** of `completeness`: does a fusion
  category have EXACTLY *k* braidings? With F fixed, **no gauge-fix is needed** (the
  F-preserving diagonal gauge acts trivially on R), so the R-variety is generically
  discrete. A zero-dimensional ideal does not imply that `sympy.solve` returned every
  point, so `COMPLETE` requires a matching exact distinct count; without one, the
  verified R-tables are retained under `UNRESOLVED`. Every candidate is
  hexagon-verified and tagged modular. Outcomes `COMPLETE` (count-certified) /
  `NONE` (non-commutative fusion — no braiding, k=0, a priori) / `UNRESOLVED`
  (positive-dimensional, solver-incomplete, or count-uncertified) /
  `UNSUPPORTED` (multiplicity). Singular's `vdim_radical` (of the R-non-degenerate ideal,
  now over ℚ(a)) supplies the independent count. Recovers: Fibonacci → 2 modular (c = ±14/5),
  semion → 2 (c = ±1), Ising → 4.

## Characterization (R5, ADR 0009)

- `characterize.py` — the fourth verifier decision: given a checker-accepted
  modular presentation,
  **what IS this object?** Like R2/R3/R4 it is exact and E-graded with a certificate and a
  blocker, but its output is structural **facts** (not a boolean), a tiered record:

  **Tier A — invariants.** rank, FPdim, total dimension D, central charge c, (S,T),
  quantum dimensions, twists, and the relabel-invariant fusion fingerprint (R3a canonical
  form) — read exactly from the verified modular data.

  **Tier B — type flags.** exact structural predicates on (N, d, θ): pointed / abelian /
  commutative / (weakly-)integral / self-dual / has-fermion (an invertible self-dual object
  with twist −1) / has-condensable-boson (twist +1).

  **Tier C — relations.** Deligne **primality** (Müger: prime iff its only modular
  subcategories are trivial and itself — searched via the non-degenerate S̃ submatrix of a
  fusion-closed subset); the cyclotomic **Galois orbit** of the twist vector (connecting a
  unitary entry to its non-unitary Galois cousins — semion ↔ anti-semion is orbit 2; toric
  code is Galois-stable, orbit 1); and lightweight **named-family placement** against a small
  catalogue, with a **NOVEL** flag when nothing matches (the candidate-new-object signal;
  honest — NOVEL means "not catalogued", not "provably new"). Tier A+B+C are built; the
  C-hard relations (Drinfeld-center recognition, gauging / anyon-condensation edges) are
  deferred (recorded as a blocker). Validated on the four fixtures: all four are PRIME;
  toric code is pointed/abelian/integral with a fermion; Ising is weakly-integral/self-dual
  with a fermion; Fibonacci is neither (weakly-)integral nor has a fermion.

## Generative search — L0 → L1 → L2 (ADR 0008)

The legacy Python object pipeline is **L0** enumerate fusion rings → **L1** propose
F-symbols → **L2** propose R-symbols → checker-verified braided/modular candidates.
Zero-dimensionality alone is not a completeness certificate, and the final equivalence
quotient is a separate obligation.

- `discover.py` — the legacy end-to-end candidate-cover driver. It runs
  L0 → L1 → L2 over a rank via the *completeness* enumerators (not the plain solvers,
  whose `sympy.solve` can silently return nothing where solutions exist). Candidates
  are merged only by an explicit exact gauge witness. Equal `(S,T)` without such a
  witness remains an unresolved quotient collision rather than being silently merged
  (the Mignard–Schauenburg boundary). It emits a characterized candidate cover: each
  representative is run through R5
  (`characterize`) for its central charge, named-family / NOVEL placement, Deligne
  primality and Galois-orbit size. Each ring resolves in a child process; its
  optional wall-clock watchdog defaults to disabled. A positive-watchdog exit
  is reported `UNRESOLVED` and
  counted separately. A global `complete` result requires every layer count and the
  equivalence quotient to be certified. Historical runs recovered the four unitary
  rank-2 candidates — semion
  (c=1), anti-semion (c=−1), Fibonacci (c=14/5), Fibonacci-conjugate (c=−14/5) —
  corresponding to the Rowell–Stong–Wang classification (Yang–Lee, non-unitary, is a
  CLASSIFIED in-scope entry per ADR 0011/0013 — this early driver predates that
  widening), and reaches the rank-3 Ising sector of the
  16-fold way; the higher-rank Gröbner/number-field frontier (Singular as primary solver)
  is future work for THIS python enumerator — the Julia enumerator has since
  self-enumerated ranks 1-7 exactly (1/2/4/10/16/39/43, corpus-reconciled; see
  rings/README.md).

- `braid.py` — the **L2** braiding solver: given a fusion category (N + F), propose
  R-symbols by solving the hexagon equations (untrusted, sympy) and certify each by the
  exact hexagon checker (`verify_braided`), tagging those that are modular (`verify_modular`,
  without thereby proving compatible unitarity) with their central charge `c` — the analogue
  of `categorify` (pentagon → F).
  From the bare fusion category alone it recovers the braidings: Fibonacci → 2 modular
  (c = ±14/5), semion → 2 (c = ±1), Ising → 4. `BRAIDABLE` (found some, checker-verified,
  each modular-tagged) / `NOT_BRAIDABLE` (e.g. non-commutative fusion) / `UNSUPPORTED`
  (multiplicity). Its certified-complete counterpart is `braid_completeness` (above).



- `fusion_rings.py` — the coarsest legacy generative layer (L0): from integer constraints
  alone (`categorical_rank`, `fusion_multiplicity_upper_bound`) enumerate
  fusion-ring candidates in that finite window,
  checker-verified (`verify_based_ring`) and deduped up to fusion-ring canonical form
  (R3a). This is where *new* fusion rings first appear — L1/categorify only fills in a
  *given* ring. The search is cut losslessly (fix the unit/duality entries, reduce the
  free `N^c_{ab}` by their Frobenius orbits) and solved by **backtracking with
  associativity forward-checking** — each associativity equation is checked once, when
  its last dependency orbit is assigned, so a partial table that breaks associativity
  is pruned immediately. An uninterrupted traversal of the entire bounded tree
  is mathematically exhaustive for its declared `(rank, m)` proposition, but a
  release-facing completeness claim still needs durable cover/replay evidence.
  Historical runs **reproduced AnyonWiki's multiplicity-free classification at rank 1..6 =
  1/2/4/10/16/39** (two independent enumerations agreeing) — the reproduce-existing-
  databases milestone. rank ≤5 is fast (<5 s), rank 6 ~10 min (`--full`); rank ≥7 is
  the frontier for THIS python enumerator (stronger pruning / representative enumeration
  is future work) — the Julia enumerator has since self-enumerated ranks 1-7 exactly
  (rank 7 = 43 rings, corpus-reconciled; see rings/README.md).
  `fusion_rings_test.py` rejects invalid windows and checks exact prefix invariance
  when the fusion-multiplicity window is enlarged.

## The Lean (E4) lane — based-ring rung

- `lean/BasedRing.lean` — the audited generic kernel (`BasedRingProfile@v1` as a
  decidable predicate with a soundness proof), Lean 4 core only.
- `gen_lean_cert.py` — generates a per-candidate Lean certificate from the *same*
  spec the Python engine and store consume, checked against the kernel; a
  certificate raises the based-ring result from `EXACT_CERTIFIED` to `VERIFIED`.
- `lean/check_certs.sh` — regenerate and check every certificate.

## Acceptance manifest — one command, auditable coverage

- `run_manifest.py` — runs every designed fixture through its verifier rung and checks
  the expected outcome, then prints the coverage table (exit 0 iff every case matches):

  ```bash
  python3 prototype/run_manifest.py
  ```

  It covers **26 fixture cases** across the four R2 rungs (based-ring / pentagon / hexagon /
  modular), the negative (`DISPROVED`) and input-failure (`INPUT_INVALID` / `INPUT_INCOMPLETE`)
  cases, and the out-of-scope `UNSUPPORTED` boundary (multiplicity N>1 at the pentagon rung),
  and names the R3/R4/R5 and generative self-tests to run directly (each module is executable
  and self-tests when run as `__main__`).

## Persistence and replay

- `store.py` — the pre-ledger store (content-addressed artifacts + append-only log).
- `run_slice.py` — the based-ring end-to-end runner and dossier generator.

```bash
python3 prototype/run_slice.py prototype/fixtures/toric_code.json
```

Each based-ring run stores the input as a content-addressed artifact → runs the
exact checker → records a scientific claim and run record → re-runs the checker on
the stored artifact to confirm replay → appends to the dossier. The store is
written under `prototype/.store/` (generated, not committed).

## Fixtures

- `fixtures/*.json` — the based-ring test set (positives, refutations, input failures).
- `fixtures/fusion_category/*.json` — pentagon fixtures (Fibonacci, semion, a refutation).
- `fixtures/braided/*.json` — braided/modular fixtures: the UMTCs Fibonacci (c=14/5),
  Ising (c=1/2), semion (c=1), toric code (c=0); Rep(Z₂) (`NOT_MODULAR`); and a
  hexagon refutation.
