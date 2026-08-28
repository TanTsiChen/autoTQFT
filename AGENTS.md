# AGENTS.md — agent session router (vendor-neutral)

This file routes; it owns no rules. Every rule below links its owner — read the owner before
acting on the summary. It is written for ANY agent harness (Claude Code, Codex-style CLIs,
API-driven runners, humans): the framework is the REPOSITORY — contracts, verbs and gates —
and every model is an untrusted client of it. CLAUDE.md is a pointer to this file; other
harnesses read it directly.

## Boot order

1. `python3 scripts/task_ledger.py show` + [tasks/checkpoint.json](tasks/checkpoint.json) —
   where execution stands ([tasks/README.md](tasks/README.md)).
2. [docs/ROADMAP.md](docs/ROADMAP.md) — THE canonical map: scope, stages, status, the problem
   register (named walls W1–W7, trust residuals, engineering debts).
3. [STATUS.md](STATUS.md) — finer phase history only (superseded as the stage map).
4. [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md) — working style and proof boundaries.

**Verdict-semantics authority:**
[ADR 0011](docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md) +
`prototype/jl/src/Verify.jl`: the verifier CLASSIFIES; `DISPROVED` = inconsistent only;
non-unitary objects are catalogue entries, never rejections. (The 2026-07-22 retraction
bleed in THEORY_AND_REALIZATION_CONTRACTS.md, CREDIBILITY_GRADING.md, SCIENCE_OVERVIEW.md,
STATUS.md §L5 and prototype/README.md was cleaned in the 2026-07-23 full-corpus doc audit;
the legacy sympy lane's historical L5 gate is annotated as superseded E3-oracle behavior.)

## Invariants (mechanically enforced where structurally decidable; scientific adequacy remains an explicit review obligation)

1. **Scientific correctness strictly dominates performance and resource use** — an
   optimization may preserve or strengthen the scientific contract, never narrow its
   proposition, exactness, required coverage, claim-required independent
   evidence, or fail-closed semantics.
   Resource exhaustion remains `TIMEOUT`, `UNRESOLVED` or incomplete work; it never lowers
   the evidence bar. The theory-side 8 GiB profile is only a diagnostic for
   algorithmic time/space complexity and avoidable representation/lifetime
   waste, never an optimization target or admission threshold. A calculation
   with feasible complexity remains an active obligation regardless of one
   machine, watchdog, or attempt history; whole-set closure requires zero
   operational residual. Every decision remains auditable after acceptance;
   acceptance never waives a theorem hypothesis, completeness obligation,
   exact replay, or product-activation gate. Science-first work selection is
   equally strict: after choosing the scientific claim, implement the exact
   evidence and integrity machinery it needs, then improve its algorithms;
   optional defense, unreleased compatibility, and generic infrastructure do
   not outrank realization of the scientific objective. Necessary science is
   not skipped because its return on effort is low. Owner:
   [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).
2. **Mechanized canonical data path** — `kb/`, `rings/`, generated releases
   below `symmetry/`, `prototype/fixtures/`, and `tasks/ledger.jsonl` are
   written only by their committed writers; no human
   or LLM hand-edits canonical scientific state. AI-generated candidates may
   enter only as untrusted proposal artifacts outside those guarded trees and
   acquire authority only through the released verifier and writers. Owner:
   [docs/ROADMAP.md](docs/ROADMAP.md) §3 +
   docs/design/ring-pipeline.md. Writers: the kb-ingest and ring-campaign
   playbooks; the ledger CLI.
3. **Focused changed-surface checks pass before commit, and the claim-scoped
   development gate passes before push** — the shared pre-push entry proves
   repository integrity and a fixed cross-cutting scientific kernel. It does
   not promise compatibility with every unreleased candidate or remint a
   whole-repository provenance chain. Explicit scientific-milestone, supported
   migration/archive, and production-activation propositions retain their
   stronger gates; a push pass grants none of those authorities. Owner:
   [ADR 0044](docs/decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md)
   + [repository governance](docs/REPOSITORY_GOVERNANCE.md). The executable
   applicability matrix is `scripts/validation_gate_policy.json`; its cheap
   validator runs before the development suite and permits only G0/G1 to be
   automatic on an ordinary push. G2--G6 require an explicit semantic scope,
   G5 is `claim_selected_active`, and G6 remains `not_implemented`.
   The exact active command sequence is separately bound by
   `scripts/development_gate_entry_inventory.json`: 51 ordered G0/G1 entries,
   including one shared-process aggregate over four Julia bodies and 14 named
   temporary transitions. The inventory has no semantic selection authority;
   coordinated inventory/shell changes are human-reviewed rule evolution.
4. **No verdict collapse** — TIMEOUT, unsupported input and implementation failure are
   operational states, never refutation or acceptance; failure to find a witness is not a
   refutation. Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
5. **No silent truncation** — a hidden top-k/cap/clip is truncation, not optimization.
   Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
6. **Refutation prior** — on any mismatch vs an external corpus, the first hypothesis is
   our-side error; run the refutation-dossier playbook's ladder before drafting any
   refutation. Owner: [docs/ROADMAP.md](docs/ROADMAP.md) §2.
7. **NO-LEAK accounting is necessary, not sufficient, and claim-scoped** — a
   red `python3 prototype/coverage_audit.py` blocks any migration, census,
   genesis, or release claim whose declared complete denominator contains a
   listed leak. It does not refute or globally block a disjoint candidate or
   family claim. Its red list remains part of the full todo inventory. Green
   means every item in that audit denominator is accounted for as definitive
   or named-deferred; it is not scientific completion while a deferred
   obligation required by the selected claim remains.
8. **Two human gates only** (rule evolution; genesis). LLMs propose, critique and explain;
   they never issue scientific verdicts. Owner:
   [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).
9. **Every finite bound has a declared semantic type** — it is either part of the stated
   finite proposition, a lossless/exact transformation, a proposer-only search control, or
   an operational stop. Only the first two may support a terminal scientific verdict.
   Every proposer/operational miss remains explicit and has a tested fail-closed path.
   In particular, `fusion_multiplicity_window_max` bounds the objects in one
   versioned multiplicity window but never truncates the equations of an
   admitted object; `cyclotomic_route_max_conductor` only chooses a coefficient
   representation and has a complete general-field fallback.
   Public identifiers and configuration keys must name both the quantity and
   its semantic role (for example `fusion_multiplicity_window_max` or
   `cyclotomic_route_max_conductor`); do not introduce a bare `maxN`, `limit`,
   or `threshold` where mathematical, routing, and operational bounds could be
   confused.
   Owner: [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).
10. **Positive witnesses and replay admission are monotone** — one independently verified exact
    object immediately defeats a conflicting `NONE`/`NOCAT` claim, even if later enumeration
    work is incomplete. An exact engine-side count remains useful evidence, but a
    release-facing completeness grade requires its declared theorem or independently replayed
    witness path. Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
11. **The external-validation target is a complete three-database record union** — AnyonWiki
    and Gannon--Hoehn--Yamauchi are online external databases; Kac is a local external database
    generated by a pinned official program and a versioned finite query manifest. All three
    supply source-local membership records. Shared generation provenance, including
    Gannon--Hoehn--Yamauchi `km*` rows derived with Kac, lowers the independence of a
    corroboration edge but never deletes a source row or union obligation. Final validation
    extracts one immutable native claim profile per record. Positive and value assertions are
    rederived from a complete exact source-blind product subject with an exact or precision-
    certified field comparison; a logical negative requires a separately released exact-negative
    certificate for the identical normalized proposition. Otherwise the applicable reviewed
    scientific-error or source-integrity disposition is used. Zero unresolved records is
    required. Native-profile
    reproduction is not exact category identity: exact category mappings and any object-union
    cardinality are stronger separately replayed claims, and fingerprints or source-local
    counts never identify or deduplicate objects. The blind product nevertheless contains every
    category exactly once under each released exact equivalence; an unresolved product-identity
    pair blocks the quantified census or release. Assertion-level evidence never owns a record
    disposition; the deterministic complete-record assembler alone mints one of the five
    dispositions after consuming every item and typed absence. A reviewed error dossier enters
    only through a content-bound independent replay of its proof/source/component/runtime/review
    closure. Complete external scientific validation and broad verified search
    advance in parallel: benchmark closure remains mandatory for the benchmark
    claim, but it is not a scheduling prerequisite for proposing, exactly
    verifying, and retaining categories. External rows never seed blind
    proposals. Owner:
    [docs/ROADMAP.md](docs/ROADMAP.md) section 2 +
    [ADR 0010](docs/decisions/0010-db-answer-key-closed-loop-and-tower-frontier.md) +
    [ADR 0031](docs/decisions/0031-native-profile-external-record-reproduction-and-union-closure.md) +
    [ADR 0045](docs/decisions/0045-source-negative-assertions-and-exact-negative-certificates.md).
12. **External sources are never completed in place** — preserve exactly what each pinned source
    actually supplies: source-local identity, raw bytes/tokens, declared fields, absences and parse
    state. A missing field remains `SOURCE_FIELD_ABSENT`; an undecidable parse remains unresolved.
    Exact reconstruction of missing or numeric topological data belongs to a separately
    provenance-linked validation-derived artifact. The blind product DB is a third layer and
    carries neither external bytes nor external source tags. No derived value may be relabelled as
    a source assertion. Owner: [ADR 0010](docs/decisions/0010-db-answer-key-closed-loop-and-tower-frontier.md)
    D1/D2/D4 + [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
13. **External-error claims are theorem-level, versioned and local** — absence, parse failure,
    recognition failure, a bounded miss or disagreement under one convention is never an error
    verdict. A claim that an external record is wrong requires an exact violated theorem or
    identity, complete source/version/object/convention audit, independent mechanical replay and a
    machine-generated dossier. The claim names the precise source snapshot, record and field or
    relation; it never indicts an entire database by extrapolation. A typo-like cause is strong
    supporting evidence, not a logical prerequisite: a systematic contradiction may be claimed
    only if it survives the same stricter procedure. Owner: [docs/ROADMAP.md](docs/ROADMAP.md)
    section 2. Mechanical contract:
    `prototype/schemas/external_error_dossier_v2.schema.json` +
    `prototype/external_error_dossier.py`.
14. **Both scientific coordinates inside the production search line are
    mandatory** — category-coordinate L0 enumerates by categorical rank and
    fusion multiplicity and owns global completeness over a declared finite
    window; the symmetry coordinate enumerates by root datum, level, global
    form and construction operations and owns family-parameter coverage plus
    traceable realization seeds. Neither is an optimization, fallback, or
    replacement for the other. These are not separate lifecycle lanes or
    proposal methods: their claims remain separate inside one search line and
    their outputs merge only through exact category equivalence. Kac is
    validation-only and never supplies the production symmetry coordinate.
    Owner:
    [docs/design/symmetry-native-proposal-lane.md](docs/design/symmetry-native-proposal-lane.md)
    + [docs/ROADMAP.md](docs/ROADMAP.md) I.e.
15. **Agentic control is distinct from a specialized proposer** — the target
    system has one main agent choosing eligible actions through a deterministic
    control kernel. Whether proposal generation stays with that agent, is
    delegated on demand, or merits a permanent topology-specialist subagent is
    decided only by a controlled comparison. No placement changes verifier
    authority or completeness semantics. Proposal method is also independent
    of category-versus-symmetry coordinates: the first matched calibration may
    use equal deterministic/LLM slots, but it sets no permanent LLM share and
    retains a deterministic exploration floor. Only terminal complete exact
    data for the asserted profile, followed by the ordinary verifier and exact
    identity/equivalence, count as category yield; partial `N`, an ansatz, a
    family name, or a fake/generated harness response does not. Owners:
    [docs/design/agentic-theory-control-and-proposal-experiments.md](docs/design/agentic-theory-control-and-proposal-experiments.md)
    + [ADR 0051](docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md).
16. **Discovery and census are separate claim gates** — the current discovery
    milestone requires one complete exact category, checked by the qualified
    canonical verifier plus its claim-selected assurance, with a new internal
    product identity and exact `THREE_DATABASE_UNMATCHED` status. That status is
    relative only to the authenticated AnyonWiki, GHY, and finite-Kac category-
    reference scopes; it is not an absolute novelty theorem and does not
    require an exhaustive high-rank table.
    This does not waive finite-window, family-coverage, global quotient,
    external-union, or clean-genesis obligations: those still block the claims
    they support. A capability becomes a hard blocker only when it is a
    necessary proof obligation of the selected versioned claim, not merely
    because a candidate contains multiplicity or optional stronger data or an
    implementation can run it. The single verifier authority compiles separate
    local-profile, optional-enrichment, three-database comparison, census, and
    genesis lanes;
    optional failure cannot erase a proved lower profile. Capabilities already
    stronger than the current milestone are preserved and audited for their
    exact proposition, generality, future consumer, regressions, and adverse
    coupling into the discovery path; reclassification never authorizes
    deletion, narrowing, or bypass of a claim-required check. These lanes are
    nevertheless conjunctive at Stage-I theory product activation: one
    certified discovery and the repeated empty-state clean-genesis/full-union
    gate must both close. Scope grows only for the frozen union, released
    finite-window/family manifests, or the selected discovery claim; this is
    not an absolute-census mandate. Owner:
    [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md) ("Scope
    completeness to the claim without weakening it") +
    [ADR 0024](docs/decisions/0024-claim-calibrated-verification-lanes.md) +
    [ADR 0047](docs/decisions/0047-three-database-relative-discovery-and-literature-knowledge.md) +
    [ADR 0048](docs/decisions/0048-search-mainline-and-proportionate-exact-validation.md) +
    [docs/ROADMAP.md](docs/ROADMAP.md) section 5.
17. **Three-database comparison is finite; literature is a knowledge plane** —
    a manifest or self-hashed replay assertion is not reference evidence. For
    each external database, distinguish complete source-local enumeration from
    authentication of every category-reference occurrence to its exact
    comparison presentation. One authenticated exact equivalent establishes a
    database match. `THREE_DATABASE_UNMATCHED` instead requires complete role-
    aware disposition of every plausible category reference in all three
    frozen scopes. Own-canon identity is a separate internal deduplication fact.
    Exact valid categories may be retained without this external label; the
    comparison is mandatory only for a claim that reports it or closes the
    selected discovery milestone and may be batched after identity freeze.
    An inspected open-literature knowledge capability is essential project
    infrastructure and may inform proposals, constructions, theorem
    strategies, and interpretation before or after candidate freeze. It is
    not an exhaustive denominator or admission blocker, and no individual
    valid candidate needs an exhaustive literature search. Search absence
    proves nothing. Any literature result actually supporting a claim remains
    bound under the scientific-reference policy, and no literature input gains
    verifier, external-error, ingest, or writer authority. Owner:
    [ADR 0047](docs/decisions/0047-three-database-relative-discovery-and-literature-knowledge.md) +
    [docs/ROADMAP.md](docs/ROADMAP.md) section 5.
18. **Avoid defensive scope creep** — exact local validity and exact category
    equivalence are non-negotiable for every claim that uses them. They do not
    make complete external benchmarking, open-literature exhaustion, product
    activation, every optional refinement, or a whole-chain rerun prerequisites
    for generating and retaining a narrower exact category result. Tests and
    second implementations are selected by the changed proposition and claim;
    long exact runs use isolated commits while disjoint development continues.
    A human-facing agent-search origin tag is useful optional metadata, never a
    validity or admission gate. Any new blocker must name the precise false
    claim or integrity failure it prevents and its evidence consumer. Owner:
    [ADR 0048](docs/decisions/0048-search-mainline-and-proportionate-exact-validation.md)
    + [ADR 0051](docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md).
19. **External scientific dependencies are source-traceable** — every theorem,
    classification, formula, convention, algorithmic correctness result, or
    data interpretation used to support a scientific claim is bound near its
    use to an inspected source with a stable version, precise locator, role,
    hypotheses, and convention translation. A surname or theorem nickname is
    not a reference, and a citation never substitutes for exact verification.
    The pre-push checker validates declared binding integrity; contributors and
    scientific reviewers remain responsible for finding dependencies and
    deciding whether the source actually supports the proposition. Legacy
    backfill remains explicit rather than being hidden behind a green
    structural check. Owner:
    [docs/SCIENTIFIC_REFERENCE_POLICY.md](docs/SCIENTIFIC_REFERENCE_POLICY.md).
20. **The Modular Category Atlas is open-world and faceted** — authoritative
    classification consists of typed profile, intrinsic-predicate,
    construction, relation, theorem-domain, and provenance claims bound to
    exact subjects. Missing claims are unknown rather than false; closed-world
    inference requires an explicit complete theorem or census domain; named
    families may overlap; fingerprints and external labels cannot create
    category identity or internal construction lineage; and novelty is a
    separately evidenced scoped claim, never a catch-all class. Owner:
    [ADR 0025](docs/decisions/0025-open-world-faceted-modular-category-atlas.md).
21. **UMTC is a same-child profile conjunction** — a current UMTC claim
    requires both a modular-category claim and a compatible-unitary-ribbon
    claim on the same canonical ribbon child under the released exact
    equivalence and identity rules. Pseudo-unitarity, parent unitarizability,
    a shared lower parent, fingerprints, and historical or external labels do
    not establish the join. Failed witness search is nonterminal, and every
    proved lower profile survives an unresolved or refuted conjunct. A proved
    positive conjunction requires every registered conjunct to be proved true;
    a proved negative conjunction requires at least one same-subject conjunct
    to be proved false. Missing, unresolved, or proved-true conjuncts cannot
    serve as a negative premise. Owner:
    [ADR 0026](docs/decisions/0026-same-child-umtc-profile-join.md).
22. **Exact N/F/R precede characterization** — complete exact `N/F` are the
    primary data of a fusion-category object, and a braided, modular, or UMTC
    object additionally requires complete exact `R`; refinement children bind
    their own complete coordinates. `S/T`, twists, dimensions, fingerprints,
    external data, and R5 predicates never replace missing `F/R`. Local object
    coordinate closure remains distinct from solution-family and global
    quotient exhaustion. Stage-I product rows additionally close the
    subject-typed core data and predicates accepted by ADR 0027, while stronger
    optional R5 claims retain their full evidence bar without blocking a lower
    profile unless explicitly claimed. Owner:
    [ADR 0027](docs/decisions/0027-stage-i-core-characterization-vocabulary.md).
23. **Claims are immutable records, not mutable object fields** — mathematical
    spine identity, complete primary-coordinate artifacts, admitted scientific
    claims, nonterminal assessments, evidence, and assembled object-record
    revisions have separate content-derived identities. A proved false value
    needs exact evidence; unresolved or operational outcomes remain assessment
    records. New evidence creates a revision rather than an overwrite;
    incompatible admitted values under one claim key block release. Physical
    bundles may group logical claims only with complete item identities and
    accounting. One assurance bundle supports one record assertion; it does
    not make independent proof paths identical, prove that every expected run
    output was supplied, establish current validity, or grant admission.
    No event implies no validity baseline: a released exact admission receipt
    is required. Admission manifests evolve monotonically and remain closed
    under proof dependencies; an inherited receipt cannot disappear. Validity
    and lifecycle are separate predecessor chains, with no-op/sibling rejection
    and complete dependency impact recomputed against the current manifest.
    Retraction, timeout, and nominal supersession never silently invalidate a
    scientific claim. Expected-run completeness compares independently
    replayed exact roots and the complete logical record closure. Availability
    and current-policy coverage are separate scope-specific event chains:
    missing evidence is `NOT_ESTABLISHED`, neither gate changes validity, and
    every admitted historical record remains resolvable. Current policy must
    completely partition in-scope claim keys, retain every active effectively
    valid record (including mutually conflicting values), and cover each
    rather than selecting a preferred source. A separate exact-value fold
    retains all equal-value proofs, emits typed conflict groups for unequal
    exclusive values, and blocks assembly without changing validity. A full
    Atlas revision must mechanically cross-check the policy scope against all
    admitted CL and in-scope AS/AT records, bind the complete normalized-edge
    history and all gate folds, and retain the complete artifact/current/
    historical accounting. Release scope is independently replayed; the
    proposal guarded writer requires an exact one-active-head-per-expected-
    spine bijection and performs no product mutation.
    Inline object sheets and SQL are derived views with no claim authority.
    Owner:
    [ADR 0028](docs/decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md).
24. **Construction and relation edges are exact typed propositions** — every
    authoritative edge has a released profile, role-typed exact endpoints,
    an explicit equivalence scope, and replayed evidence. Exact equivalence
    under the selected object profile resolves identity rather than creating
    an `equivalent_to` edge. Internal category construction requires complete
    exact primary coordinates at the claimed level; braided reverse, ribbon
    reverse, Deligne product, Galois action, opposite category, Witt/Morita,
    and physical realization are not interchangeable relations. External
    mappings remain validation-annex claims, `S/T` agreement never identifies
    a category, and a missing edge is unknown rather than false. Owner:
    [ADR 0029](docs/decisions/0029-stage-i-construction-and-relation-ontology-v1.md).
25. **Genesis is enclosed by validation but remains source-blind** — before
    genesis, route the complete source-local AnyonWiki,
    Gannon--Hoehn--Yamauchi, and finite Kac inventories through every
    legitimately supported solver/verifier path in a no-ingest qualification
    campaign. Then generate the product from an empty state with neither
    external nor legacy answer data nor row-directed scheduling inside that
    run, freeze it, and only afterward perform exact record-level union
    validation. A discovered
    autoTQFT defect requires rule review and a new empty-state run; comparison
    never patches the product. Legacy identity and semantic occurrences are
    independently typed and item-accounted without promoting history; a
    migration disposition or successor link never admits a current claim. The
    default current view is populated only from an independently scoped frozen
    product snapshot, and public current claims, historical assertions,
    nonterminal assessments, and the validation annex remain separate views.
    Counts require an exact finite denominator and keep proved true, proved
    false, unknown, and conflict distinct; absence never enters the false
    count. Owner:
    [ADR 0030](docs/decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md) +
    [ADR 0031](docs/decisions/0031-native-profile-external-record-reproduction-and-union-closure.md).
26. **Artifact-role completeness is not artifact uniqueness** — every required
    semantic role has at least one fully validated artifact instance and no
    arbitrary instance cap. Every distinct supplied instance is retained and
    checked; coalescence merges only repeated obligations with the same exact
    role, subject, and validated endpoints, never distinct scientific
    artifacts. Witness parents and connected extras cannot substitute for an
    independent coordinate anchor, and absence of a positive witness never
    proves a negative. Artifact roles bind their exact-value applicability: a
    positive UMTC explicitly requires balanced coordinates and a compatible-
    unitary metric, while a proved negative requires affirmative negative
    evidence rather than that positive witness. Owner:
    [ADR 0032](docs/decisions/0032-artifact-role-cardinality-and-coalescence.md).
27. **Typed-edge conflicts are global within the exact selected run** — keep
    the MC-4 CL as the edge-record identity and make every value for one exact
    edge key meet in one global conflict fold. Never let an alleged output
    spine choose the conflict domain. Independently replay and item-account the
    finite required/optional edge-key scope, non-edge proof-support keys, and
    complete CL/AS/AT disposition; this closes the selected run, not the
    universe of possible relations. Retain every equal proof, block every
    unequal value, keep internal construction/relation edges disjoint from
    external validation-annex mappings, and require one global active catalog
    revision. Historical revisions replay under their own bound run contexts.
    Owner:
    [ADR 0033](docs/decisions/0033-global-selected-run-edge-catalog-assembly.md).
28. **Solver proposals and verifier judgments are separate execution
    contracts** — choosing or completing unknown coordinates belongs to an
    untrusted solver; checking one frozen closed proposition belongs to the
    single-object verifier; completeness, emptiness, and global quotient
    claims belong to explicit set/equivalence certifiers. Every complete
    presentation and origin in a normal-return batch is durably archived and
    freshly replayed before selection, but no proposal is a category or
    product row before exact validity and equivalence. A no-root interruption
    is a `NONTERMINAL` attempt with no proposal disposition or scientific
    state; a retry is a distinct fully bound attempt and cannot be claimed to
    reproduce an invisible failed prefix. A route that can produce complete
    presentations well before normal return and cannot mechanically reproduce
    the same outputs on exact rerun must predeclare a durable-acknowledged
    prefix or use smaller archive-atomic normal-return batches. Deterministic,
    exactly replayable routes may use that prefix as an optional recovery
    enhancement. Neither batch retention nor an acknowledged prefix proves
    C8 coverage, emptiness, or a global quotient; those require a separate
    declared frontier/cover checkpoint.
    Verification follows a cheap-exact dependency DAG; an exact early
    counterexample may stop a scoped claim, while heuristics and resources
    never prune a census or create a verdict. Content-bound reuse requires the
    full artifact/proposition/runtime/component binding and never substitutes
    for the independent implementation or fresh release replay required by the
    selected claim. Independent evidence uses a distinct implementation in a
    fresh process; a global
    presentation quotient requires both exact-equivalence replay and complete
    set closure, never only one of them. A validation session is
    nonserializable, binds one exact execution, rejects local
    state/assembly shape and parent-edge defects before dependency replay, and
    cannot cross into an independent or release receipt. State, assembly, and
    the guarded writer consume receipts and invoke no category algebra. Owner:
    [ADR 0039](docs/decisions/0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md).
29. **Claim-complete release slices are not project-complete classifications**
    — `complete` for the first scalar/A1 immutable unit means complete exact
    validation and identity of each admitted presentation, not enumeration of
    all scalar categories, A1 levels, ranks, or symmetry families. That unit
    grants no matrix, census, future-DB uniqueness, product, external-union,
    novelty, or genesis authority. A later matrix identity must either prove
    its genuine-multiplicity complete-N domain disjoint from the scalar domain
    or prove an exact cross-profile identity/equivalence bridge throughout any
    multiplicity-free overlap. An unsupported overlap is `INDETERMINATE` and
    cannot create a second product identity or be hidden by routing. Owner:
    [ADR 0042](docs/decisions/0042-released-scalar-a1-category-identity-membership-and-assurance.md) +
    [release-unit audit](docs/reports/scalar-a1-route-scoped-immutable-release-unit-decision-audit-2026-08-08.md).
30. **Release authority is an exact projection with four distinct closures** —
    the first scalar/A1 unit derives and independently reconstructs its
    authority-acceptance, execution-influence, exact source-byte, and
    artifact/typed-occurrence closures. Shared physical source remains bound
    whenever it can influence selected execution; broader matrix and symmetry
    candidates remain preserved without authority. A profile count, source
    scan, runtime trace, handwritten complete allowlist, or dormant flag cannot
    substitute for any closure. The successor bootstraps the selected common
    engine directly rather than inheriting broad predecessor initialization,
    and every authority remains false until the separate trust and immutable-
    activation decisions close. Owner:
    [ADR 0043](docs/decisions/0043-exact-authority-projection-and-four-closure-release-unit.md).
31. **Source polarity is not mathematical truth** — preserve an authenticated
    source-negative Boolean as a scientific assertion, but grant it no theorem,
    source-correctness, external-error, or product authority. Blank, absent,
    unavailable, and parse-unresolved fields are not false. A terminal
    mathematical negative requires one complete normalized proposition and an
    independently replayed exact certificate: finite exhaustive zero, exact
    algebraic emptiness, a theorem/invariant obstruction, or complete pair-
    inequivalence at the claimed scope. Solver emptiness, bounded misses,
    resource stops, product/database absence, and adapter-declared completeness
    remain unresolved. Exact-negative evidence is assertion support; it does
    not add a sixth ADR-0031 record disposition or bypass the strict external-
    error dossier. Owner:
    [ADR 0045](docs/decisions/0045-source-negative-assertions-and-exact-negative-certificates.md).
32. **Verifier qualification is distinct from production candidate checking**
    — the untrusted solver and the exact verifier remain separate for every
    candidate. Before activation, one exact verifier implementation is
    qualified for a versioned semantic domain through complete predicate-
    generation controls, adversarial and mutation evidence, and any
    independent/formal path required by its assurance profile. The ordinary
    production hot path then runs that qualified canonical verifier once per
    candidate; a second verifier implementation runs per result only when the
    selected claim explicitly requires it. Fresh same-implementation replay is
    lifecycle evidence, not algorithmic independence. Any verdict-changing
    code, component, runtime, convention, equation compiler, or domain change
    triggers affected-scope requalification. Existing external-error, exact-
    negative, formal, release, and genesis requirements remain strict until
    separately amended. Owner:
    [ADR 0046](docs/decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md).

## Environment

The repo commits CONTRACTS, never machines: no interpreter path, venv/conda name, or host
detail is checked in.  Machine-local setup lives in gitignored `.autotqft/env.local`
(sourced by the gate script when present — ops meets it via ship -> suites; may export
`AUTOTQFT_PYTHON`). The authoritative install, migration, support, and run-mode
procedure is [docs/INSTALL_AND_OPERATE.md](docs/INSTALL_AND_OPERATE.md);
the committed `.autotqft/*.example` files are the portable configuration
templates.

- Python: CPython 3.12.x through `AUTOTQFT_PYTHON`; exact Python dependencies
  are pinned in `requirements.txt`.
- Julia exact core: `prototype/jl` (Manifest-pinned; deps = Singular/Nemo/Hecke, not full
  Oscar). `JULIA_BIN`, `JULIA_VERIFY_PROJECT`, `JULIA_SYSIMAGE` (see
  `prototype/jl/latest_sysimage.sh`). A package sysimage is machine-local: the
  resolver requires both the Manifest hash and a runtime fingerprint covering
  the depot, Julia executable/version, OS, and architecture. A copied or moved
  image is ignored until rebuilt; it is never a portable scientific artifact.
- Raw downloaded external repositories, archives and executables are LOCAL and
  env-located, never vendored:
  `ANYONWIKI_DIR` and `GANNONHOEHN_DIR` locate the two online external databases;
  `KAC_ARCHIVE` and `KAC_BIN` locate the official distribution and pristine program used
  to generate the versioned local Kac external database.
  `KAC_SOURCE_CAPTURE` and `KAC_VALIDATION_DERIVED` locate the full generated
  validation snapshot in the external-data workspace. The repo manifest pins
  their bytes without persisting machine-local paths. Do not commit those full
  artifacts unless a redistribution review explicitly approves a separate
  annex; migration copies the bytes and changes env paths, never expected
  hashes. The portable package/check contract is
  [sources/README.md](sources/README.md). Production runs leave every
  external-source variable unset (seven variables, mechanically checked by the
  `production` environment profile; this is the source-variable enforcement of
  the five conceptual firewalls in ROADMAP section 2).
  Source-blind category and symmetry producers additionally remove `KB_DIR` so
  a prior product catalogue cannot become proposal input; `KB_DIR` is not one
  of the seven external-source variables. This is an answer-key firewall, not
  a mathematical-knowledge embargo: general scientific literature may inform
  untrusted proposals, but exact database rows and post-freeze comparison
  results may not be laundered back into proposal inputs.
- Lean lane: `prototype/lean` (lake, toolchain-pinned).
- There is deliberately no TODO.md; coordination = docs/ROADMAP.md + the tasks/
  ledger (STATUS.md = finer phase history).

## Commands

- Ops verbs (orchestration face, docs/design/agent-harness.md): `python3 prototype/ops.py
  status | launch | campaign | ship | audit | query | conformance | agent` (harvest stays
  with the kb-ingest playbook; an ops verb for it is planned, not yet implemented).
  `launch production` is intentionally narrower than the generic development
  launch surface: it requires exactly one committed `production-campaign@v2`
  manifest plus its external spec directory, a clean worktree matching HEAD,
  an all-entry theory-boundary disposition with no blind-product blocker, and
  exact frozen-snapshot revalidation. It snapshots the complete tracked
  repository, copies only manifest-bound spec bytes, removes every registered
  solver control and external-source variable from the ambient environment,
  installs the manifest solver/thread profile, and defaults the operational
  wall-time limit to disabled. Production computation is always `--no-ingest`
  against an isolated staging KB path; only a later complete-set validator and
  dedicated single writer may mint the product DB.
- Agent system (constrained main-agent control over the deterministic
  execution kernel; owner docs/design/agent-system.md):
  `agent state | next | step | enqueue | loop [--poll N] | gate | reclaim` —
  the default `step`/`loop` path gives one content-bound typed eligible-state
  view to the tool-free main agent, mechanically rechecks its single
  nomination, then runs the ledger `exec:` task ->
  executor (session kinds on an untrusted backend: claude-cli | openai-compat |
  fake; the currently registered theory VERB kinds run committed ops verbs
  without an LLM)
  -> mechanical adjudication -> ledger advance; accepted artifacts land in the
  `proposals/` inbox (non-canonical, unguarded by design); lease/retry supervision
  escalates exhausted tasks to the blocked HUMAN-GATE queue (`agent gate`); WAITING
  tasks (campaign still live) are visible skips, polled by `--poll`.  The theory-side
  campaign lifecycle chains as verb kinds: retry-wave (`campaign resume`) ->
  current-state next-wave routing -> harvest-validate -> audit-claims -> local
  machine-attested harvest commit. The commit path requires an ACCEPTED strict
  validation manifest whose hashes cover the exact staged set; it never reuses
  the human data acknowledgement. The loop's authority ends at the local
  commit: PUSH stays outside the loop (details in
  docs/design/agent-system.md). A stale, malformed, timed-out, or unavailable
  controller consumes no scientific-task attempt and uses the freshly derived
  creation-order FIFO fallback; `--scheduler fifo` exposes that same fallback
  directly. Campaign snapshot, source firewall, item accounting, coverage and
  registered worker capabilities are rebound before lease.
- Environment availability:
  `"$AUTOTQFT_PYTHON" scripts/check_environment.py core|theory|production|external|formal`
- Full repository conformance audit (includes NO-LEAK accounting but is not
  itself the scientific DONE gate or an installation check):
  `"$AUTOTQFT_PYTHON" prototype/ops.py conformance`
- Development-push suites (one shared push entry, also run by ship):
  `./scripts/prepush_suites.sh`
- Gate applicability (routing policy only; grants no scientific authority):
  `"$AUTOTQFT_PYTHON" scripts/validation_gate_policy.py --check`
- Exact ordinary-push entry binding (command inventory only; grants no
  semantic selection authority):
  `"$AUTOTQFT_PYTHON" scripts/development_gate_entry_inventory.py --check`
- Current scalar/A1 scientific-milestone entrypoint (explicit package and
  previously absent output only; the finite 2026-08-15 returned-batch package
  passed, while broader fresh-end-to-end, release, external-union, genesis,
  writer, and product claims remain false):
  `./scripts/scientific_milestone_suites.sh --archive-directory PATH --package-id ID --output ABSENT_PATH`
- Coverage: `python3 prototype/coverage_audit.py [--json out.json]`
- Privacy: `./scripts/privacy_scan.sh incremental` — the pre-push current-`HEAD` content
  scan (verified frontier: only unproved reachable blobs re-scanned; ruleset change /
  missing frontier / missing tip ⇒ cold current-lineage rescan; weekly/manual CI re-runs
  the explicit all-ref `all` audit). Scope includes COMMIT MESSAGES and the
  conversation-bleed tripwire (committed content and messages are English-only; CJK is a
  finding; five pre-tripwire commits + six historical blob versions are named debt in the
  scanner). Per-file `file <path>` via the post-edit hook; self-test
  `./scripts/test_privacy_scan.sh`. Both scans run inside `prepush_suites.sh`, so hook and
  ship pushes meet them mechanically.
- Ledger: `python3 scripts/task_ledger.py show | add | set | note | validate`
  (committing ledger/data-tree changes needs the explicit `AUTOTQFT_DATA_COMMIT=1`
  acknowledgment — the pre-commit guard asks for it).
- Dashboard (read-only status view): `python3 scripts/dashboard.py build | serve | json`

## Long-test safe-copy rule

A test, qualification, or scientific run must use a clean isolated worktree or
equivalent immutable code snapshot when prior executions of the same route or
the same heavy stage have already shown long wall time, or when the execution
enters a known opaque/unbounded algebra stage, large complete verifier
denominator, or full-corpus pass. Do not rely on a precise pre-run duration
guess. In the absence of stronger evidence, roughly thirty minutes is an
operational escalation reference, not a scientific cutoff or a universal hard
threshold.

Before launch, inspect the ledger, checkpoint, retained run logs, and the
entrypoint's transitive Julia/external driver for prior wall-time evidence. A
wrapper rename, successor module, narrower public entrypoint, `focused` test
label, or small input cardinality does not reset known-long status when it
reaches the same heavy stage. If a route can enter opaque exact algebra and no
same-stage evidence establishes a short bound, classify it as known-long by
default. Unknown duration is not evidence of a cheap run.

If an initially plausible short test becomes unexpectedly long in the mutable
development worktree, do not kill it merely to rearrange work. Freeze that
worktree against edits for the remainder of the run and move continuing
development to a new isolated worktree. Every long run uses a fresh output root
outside the mutable development worktree, and its running checkout remains
read-only.

Treat that immutable checkout as a live runtime dependency, not merely as the
session that originally created it. Prefer one checkout per heavy task. If a
deliberate shared checkout is used, name every consumer at launch. Before
removing any safe worktree, inspect live process commands, project paths,
working directories, and `tmux` panes for references to its absolute path;
remove it only after every consumer and its terminal assembly or reopen has
finished. A completed producer session does not release a checkout still used
by another verifier. This cleanup lease is operational integrity only and
grants no scientific or resume authority.

The main development worktree remains available for disjoint code,
documentation, review, and cheap focused tests while the long job runs. This
does not prohibit controlled heavy-task concurrency: admit another task only
after measuring core and memory capacity, fixing independent writable roots,
and deciding which task yields at a natural local-resume boundary if pressure
rises. The long job stays bound to its exact tested commit and receives a new
run identity after any affected dependency change. The computation itself,
not merely the Codex client, runs directly in a named `tmux` session so a
Codex restart cannot destroy its process tree. Codex attaches to that session
for a visible terminal and active, dynamically paced monitoring. Running Codex
inside `tmux` alone is not a substitute because Codex-managed child sessions
may still end with the Codex process. An isolated worktree does not imply a
generic supervisor. See
`docs/design/theory-development-execution-plan.md` under "Harness,
documentation, and parallel execution".

Use one descriptively named `tmux` session per heavy task and name its
`compute` and `progress` panes or windows. Before launch, expose the exact
commit, checkout, output root, command, progress reader, and pane purpose to
the human; later status reports reuse those names. Do not create several
anonymous background terminals and ask the human to infer their ownership.

A known-long route must also declare an operational progress surface before it
runs. Emit phase changes and failures immediately. For exact finite loops,
report an exact completed/total denominator at a pace chosen for the observed
wall time and cost per unit. For opaque algebra or external black boxes, report
only the last confirmed phase, exact input dimensions, elapsed time, and
resource observations; never invent a percentage or ETA. Progress events and
summaries are verdict-inert, must not affect scientific identities or resume
eligibility, and use stderr or an operational sidecar when stdout is a result
protocol. Stable user-facing summaries are dynamically paced from prior and
current evidence rather than a universal fixed interval.

Progress boundaries are themselves evidence-driven and must be revised as a
performance experiment reveals its real bottlenecks. An observed hour-scale
silent interval is an operational escalation signal, not proof of a stuck
process and not a kill threshold. Before repeating the same instrumentable
stage, split it into algorithmically meaningful phases or expose exact
iteration/denominator events with bounded, measured overhead. If the exact
library call is genuinely opaque, record that limitation and its input
dimensions explicitly; prefer a separately versioned exact strategy with
observable substeps when one is available. Do not accept repeated hour-scale
silence merely because an outer process remains alive.

**Observability-before-launch gate.** Do not launch or relaunch a known-long
route merely because its code, clean checkout, `tmux` session, or local resume
boundary is ready. First exercise the exact progress path with fake failures
and the smallest representative exact input. The gate must prove that each
known expensive transition has a pre-call event, that instrumentable native
kernel progress reaches stderr or the operational sidecar, that returned
events carry exact input/output sizes and operational elapsed time, and that a
broken observation sink leaves the scientific bytes unchanged. Use those
early events to review performance without waiting for the complete heavy
task. Once a real run starts its code and controls remain immutable; interim
performance evidence guides a later version and never hot-patches the running
process or grants a scientific verdict.

## Delegation policy

Core repository development is owned by the active main agent. Do not create
subagents merely to occupy parallel capacity, to divide one coupled edit, or
to compensate for a long scientific process. Multiple agents do not share one
continuous working memory, their independent error risks accumulate, and
their intermediate decisions are harder for a human to inspect and redirect.

Delegation is appropriate only when the boundary is both explicit and
independent: for example, separate read-only reproductions of different
external databases, a small self-contained module or contract with a fixed
file surface, or an exact-byte read-only audit of already frozen work. Before
delegation, state the immutable inputs, permitted files, expected output,
authority boundary, test budget, and whether any heavy process is allowed.
Overlapping edits in one shared worktree are prohibited; use an isolated
worktree when an authorized delegated edit genuinely requires one. Subagent
output is never accepted by status alone: the main agent reviews the exact
bytes, reruns claim-scoped checks, and performs any integration into the main
development worktree. If those conditions are absent, continue sequentially
in the main agent while independent heavy computation runs in its safe copy.

## The vendor-neutral frame

The framework survives model/vendor change because nothing load-bearing lives in a vendor
surface. Single source, generated adapters; enforcement never relies on the agent's honor:

- **Profiles** — [harness/profiles/](harness/profiles/) is the ONE source for every agent
  role and subagent (description + tool policy + ops-verb whitelist + system prompt).
  `python3 harness/gen_adapters.py` regenerates the vendor surfaces (`.claude/agents/*` and
  `harness/generated/*.system.md` for API-driven runners); `--check` fails on drift and runs
  inside conformance. Edit profiles, never the generated files.
- **Enforcement ladder** — remote CI/branch protection is authoritative only for
  checks actually configured there (currently privacy, not the Python/Julia
  scientific kernel). Native git hooks (`scripts/githooks/`, one-time
  `./scripts/install_githooks.sh`) are the vendor-neutral local floor for the
  pre-commit data-path guard, append-only ledger check, and exact-final-tip
  development-push gate. Git's explicit hook bypass remains possible, so a
  remote commit is not by itself evidence that the scientific gate ran; retain
  the recorded final-tip result. One push may batch several reviewed local
  commits; the gate binds the clean checked-out tip OID/tree once. Per-vendor
  niceties
  (`.claude/settings.json` hooks) are UX only and carry no correctness.
- **Contracts** — free-form agent reasoning necks down at versioned contracts
  ([harness/contracts/](harness/contracts/) for the realization side, `prototype/db_schema.py`
  for the theory side); validators judge, models propose.

## Harness surfaces (generated / adapter level)

Playbooks (Claude-skill form under `.claude/skills/`, content vendor-neutral):
`ring-campaign` (launching any pipeline/certificate campaign), `witness-replay`,
`kb-ingest`, `refutation-dossier`. Agent profiles (source in harness/profiles/):
`claims-audit` (counts vs artifacts, run after harvests and before closures),
`docs-consistency` (after doc-heavy or ADR commits), `campaign-babysitter` (spawn at launch
for any campaign expected to run more than a few minutes). Claude-specific hooks live in
`.claude/settings.json` + `scripts/hooks/` (data-path guard, native-pre-push
delegation guard, per-file privacy lint).  The harness never hosts the long
scientific push calculation: the vendor-neutral native Git hook owns it on the
clean final outbound tip snapshot, and a missing native hook fails closed.
