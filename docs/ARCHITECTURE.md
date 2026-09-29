# Current architecture

This document owns the live system shape. It does not restate historical
implementation chronology; dated reports and ADRs retain that record.

## 1. Scientific vertical

### Research systems and reusable tools

autoTQFT comprises three cooperating research systems, not only a fixed
pipeline of tool calls:

- Category/TQFT research proposes and constructs categories, develops
  mathematical and programmatic methods for completion and verification, and
  studies reusable patterns and mathematical structure.
- Lattice proposal and full-chain coordination research constructions for a
  typed TQFT target, organize studies, and assess the returned evidence for
  realization of intrinsic topological order.
- Numerical research determines which accessible topological data and other
  diagnostics can inform that assessment, chooses and develops suitable
  methods and parameters, and returns results with precision, convergence,
  finite-size and applicability limits.

Framework and tools are responsibilities, not mandatory separate layers or
identical agent architectures. Theory primarily accumulates qualified mathematics,
programs and checkable results; numerics needs original measurements, convergence
and relevant study history. Neither implies a separate memory system. The lattice
proposer's construction experience has a different demonstrated consumer. Extend
each existing path only for a concrete scientific or execution need, following
the repository's [minimal implementation rule](../AGENTS.md#minimal-implementation-rule).
Research can improve methods as well as produce results. Experimental code cannot
self-approve results or change trusted acceptance; verifier changes need their
own scientific qualification. Information-access and numerical-role boundaries
still apply.

The maintained theory acceptance path within that research loop is:

```text
proposal                 untrusted, method-labelled
  |
  v
construction/completion  complete N/F or N/F/R; solve only missing data
  |
  v
exact verification       qualified verdict for the frozen complete bytes
  |
  v
identity/equivalence     scoped exact comparison where computed
  |
  v
retained evidence        content-bound, root-last, reopenable
```

No stage may infer a stronger claim from a prior stage's success. In
particular, proposal success is not category existence, verifier success is not
novelty, and one pair decision is not a global quotient. The identity step is
not a retention prerequisite: the evidence owner retains complete positive
N/F or N/F/R with an explicit unresolved identity when no such proof exists.

Complete scalar identity uses the SP2 owner after complete exact verification.
The old flat `identity.py` facade, ring-key codec and graded comparison protocol
are retired. Bounded enumeration and characterization use the current complete
based-ring canonical payload directly, not digest equality. The source-native
two-path modular comparison retains every ring map and exact S/T comparison;
an invariant match is not category equivalence. Independent supplied-gauge
generation and cross-multiplied witness checks remain in the existing
metamorphic and complete-identity controls, not a second production facade.
Historical fingerprints/results remain unchanged and use their producing Git
revision when replay is needed.

Claim-scoped canonical-SAT evidence uses one shared-bit relabeling encoding,
with separate Python and Julia CNF reconstruction and LRAT proof replay.
The obsolete expanded encoding and proposal-v1 DRUP execution chain are
retired. Current LRAT retains both complete finite claims and the independent
reference-checker qualification; no proof or identity semantics change. Old
DRUP artifacts remain immutable and can be read at `20a1e5a5`, not silently
converted into LRAT or supported by a compatibility wrapper on current main.
The normalized proposal adapter checks the complete primary/automorphism
layout, then uses the same exact context builder as `ScalarIdentity`, without
repeating canonical search. Its computed based-ring identity is not category
validity or admission. Per-operation F and joint support-kernel tables remain
separate; independent proof mathematics is not merged with the proposer.

Claim-scoped `characterize.py` retains exact modular invariants, type flags,
fusion-subcategory factorization and twist-vector Galois information. It now
consumes canonical scalar N/F/R through the existing source-blind modular
projection, not a second modular checker. Exact phases are reused for the
twist-vector orbit; this is not a categorical Galois classification. Invalid
inputs, unsupported profiles and unavailable arithmetic remain distinct.
The retired string-presentation checker is recoverable at `f22c72c2`; current
test fixtures are mechanically converted without rewriting original data.
Independent S-unitarity/Verlinde and native identity controls remain. External
Kac checks use the source-capture/validation-derived separation and source-local
comparison owners, not the retired mixed-layer corroboration oracle. Its old
reference file remains readable by the historical audit; catalogue matches do
not establish category identity, novelty or an assurance upgrade.

The three-source environment boundary is read-only. `source_universe`
authenticates the selected source bytes and retained contracts through the
source-specific snapshot readers; portable tree identity belongs to
`evidence.files`. It does not regenerate a manifest or compare historical
producer hashes to current code. Source-local occurrence generation, exact
mapping, independent replay and validation-derived Kac reconstruction remain
separate scientific consumers. The original registry is not reminted during
refactoring; its retired producer is recoverable in Git.

The separate GHY seven-page semantic-support capture protocol is retired;
its original query, semantic declarations and captured observations remain
historical data. The maintained listing capture and source-universe readers
retain their complete URL/occurrence accounting and independent exact replay.
`kac_peterson` retains the independent Weyl-sum/Verlinde numerical controls,
not the old local-mirror parser, fingerprint source matcher or fixture writer.
Agreement of twist and dimension multisets never becomes an exact source or
category identification. Current source-native comparisons use their existing
exact consumers; neither retired producer is replaced by a compatibility layer.

Claim-scoped `db_numeric_categories` owns finite-precision F/R recognition,
standalone Verlinde proposals and one complete-record/all-S-block diagnostic
walk. Duplicate calibration and partial S/T-to-spec writers are retired.
Numerical agreement remains diagnostic, with exact category/source claims at
their separate verification boundaries; historical outputs use producing Git.

External-error admission is not implemented by a generic dossier predicate.
The old structural validator, schema and exclusive tests are retired; they
checked declared grades, checker names and review strings without resolving
source bytes, replaying proofs or authenticating a review. Actual source-native
intake, independent mathematical comparison and the finite three-database
reference-input consumer remain. Original pending dossiers and diagnostic
records remain historical evidence; their producing revision is recoverable.
A future released disposition needs a concrete evidence-consuming consumer
and the separately authorized human decision, not another declaration wrapper.

Generic completion uses one direct-membership support proposer in `Witness`
for both sparse presolve and Singular input. Integer divisibility inequalities
select a monomial or localized two-generator candidate and its least power.
These direct patterns need neither a separate sparse Boolean recognizer nor
a CAS trial-power ladder.
Exact coefficient extraction and the complete polynomial identity remain at
emission, followed by the independent sparse replayer. General bounded and
unbounded algebra, complete strata and full positive coverage remain distinct.

The existing native A1 constructor shares exact q-6j evaluations by sorted
triangle/quadrilateral semisums. The single positive radical of their factorial
ratio replaces four separately computed triangle radicals, preserving the
original positive gauge and every F/R coordinate. Independent formula replay
is unchanged; this mathematical reuse is not a second constructor or verifier.

## 2. Live owners

The live Python code is under `prototype/autotqft/`:

| Package | Responsibility | Main public boundary |
| --- | --- | --- |
| `search` | method-neutral candidate envelope and exact finite-symmetry constructors | validate/build parameter candidates; construct complete family data |
| `completion` | exact proposal materialization and necessary multi-output accounting | return the complete construction and useful mathematical metadata; retain request/bundle accounting only for genuine solver batches |
| `verification` | complete-spec validation, shared scalar/matrix execution, and typed receipts | `closed_object.execute_closed_presentation`; freeze or reopen one complete presentation |
| `identity` | based-ring spine, scalar SP2, scoped finite-abelian source orbits and exact matrix pair/finite-partition evidence | compute or validate the selected identity/equivalence claim for the same complete proofs; no implicit global matrix quotient |
| `evidence` | canonical JSON, references, atomic files, and retained result | run or reopen one complete finite-symmetry result |
| `backends` | runtime adapters and scoped exact kernels | observe the configured exact runtime; evaluate explicitly supplied finite operator questions without assigning category or phase evidence |
| `lattice` | v2 model-definition interpretation, independent of the theory loop | `Geometry`/`expand_domain`, `LocalSpace`, `resolve_terms`, and unified `interpret` |
| `realization` | category input, lattice proposal, physical handoff, numerical study and frozen comparison | Public readers; separate proposal, numerical and comparison roles; `study_handoff` joins; complete and partial numerical consumers with independent execution |

Development ownership follows the [three-session agreement](FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation),
not the number of runtime scientific agents. Numerical methods maintains C/D
algorithms, execution backends, resources, task lifetime and qualified recovery;
full-chain development integrates workflow and historical-reader consumers
and organizes F research. Candidate-specific size and method selection, solve
scheduling and initial analysis remain with isolated numerical roles and their qualified
deterministic policies. Theory handoffs preserve complete N/F versus N/F/R,
verification and identity scope; physical interpretation is a separate consumer.
Public interfaces and physical representations may evolve through
[implemented, validated proposals](FULLCHAIN_PARALLEL_WORK.md#public-contract-evolution).
Full-chain coordinates acceptance; changes to category meaning need theory
co-review, not a transfer of the interpretation implementation into theory.

The [first matrix research release](ROADMAP.md#first-matrix-research-release)
uses these same owners. A matrix proposal, candidate-local proof reduction or
necessary research-result output does not introduce another lane, verifier
framework or evidence registry. Python owns control and readable results;
selected native mathematics remains where justified by exactness, independence
or complete-path cost. A report channel is not currently a general classification
capability and cannot carry category-validity authority. Release work qualifies
real consumers and removes replaced responsibilities, not just adapters.

`evidence.exact_json` owns exact JSON parsing, detached exact-value copying and
canonical object-byte intake.
Parsing checks decoded strings/keys without constructing a discarded encoding;
retained-object intake additionally checks the complete canonical bytes.
Canonical encoding checks the full built-in exact-value tree before a single
standard-library encoding, retaining every repeated occurrence. Nonbuiltin
values keep their recursive dispatch; deep streaming remains separate.
Completion, receipts and claim-scoped readers retain their typed semantic
checks while sharing that intake. Copies preserve the canonical round trip's
value language, sorted keys, tuple-to-list conversion and child isolation;
they do not encode and parse a transient whole document. Distinct deep-copy
semantics remain separate. There is no parsed-proof cache or new schema.

Structured parameters are ordinary mathematical inputs, not content-addressed
stratum/ruleset documents. The construction routes check the selected family,
profile and coordinates without rebuilding a catalogue or hashing descriptive
text. Completion returns one construction. At retention, the writer stores its
output in `SPEC.json` and references it from construction metadata; it does not
emit stratum/ruleset sidecars or a second embedded output spec. Original supplied
input bytes remain evidence, including an originally supplied presentation.
Fresh artifact addresses use the existing input-byte reference, not an optional
proposal `parameter_id`. Completed readers use the address actually recorded
in the result, while checking its schema and original byte binding.

Presented input has only complete N/F and N/F/R profiles; scalar/multiplicity
indexing selects the appropriate mathematics, not another proposal family.
Recorded method inspection reads untrusted research without current execution
admission. Running or applying a method checks the current statement; adapting
an obsolete profile uses ordinary explicit proposal, not a compatibility runner.

Completed readers check the recorded inputs, mathematical obligations and proof
subjects. They do not reconstruct today's parameter, implementation declaration
or receipt to compare serialized shapes. Optional historical fields stay in
original records; they do not become fresh execution gates. Batch input/parent
bindings and complete mathematical results are checked, while process counts,
topology and log metadata are observations, not validity conditions. Explicit
BR/SP2/refinement domains belong to their identity owners; no whole-registry
digest or entry count controls ordinary identity calculation.

In particular, retained category profiles and constructor labels come from
their recorded construction and complete proof, not the live completion
catalogue. Presented-input equality and full-subcategory coordinate restriction
remain checked mathematical relations; they do not run a constructor or today's
input validator. Completed bounded-enumeration reads likewise use the recorded
attempt controls, not today's defaults. Live-attempt resume checks remain
separate. Scalar expression parsing catches malformed expressions only;
memory/runtime failures remain nonresults at the verifier boundary.

The shared Python/Julia data-contract owner `evidence.category_contract` reuses one checked
validator for each already process-local schema definition. Every document
still receives complete shape and semantic validation, with the library's
draft and error selection preserved. Neither input validity nor mathematical
proofs are cached; recorded artifacts and contracts are unchanged.

Matrix acceptance has one exact input format: `spec@v3` with
`multiplicity@v2` coordinates. The old matrix schema, decimal-selector loader,
scalar-to-old-matrix lift and exclusive version-comparison driver are retired.
The Rep(A4) fixture is converted once through the existing exact writer with
every mathematical value checked; current constructors and independent proof
controls consume it directly. The scalar external-recognition bridge still
uses its own v1 input until a separately qualified producer cutover. A raw
historical parent read does not execute an old matrix verifier or confer a new
verdict. Completed databases and historical proof subjects are not rewritten.

`verification.coordinates` owns dense/sparse N decoding, explicit dual data
and two based-ring checks. The retired F/R coordinate-blob schemas, adapters
and dual-replay launchers are not another current category representation.
`verification.independent_based_ring` and `identity.independent_scalar` own
the independent N and full scalar C7 mathematics. Independent C7 reads complete
`spec@v3` directly through the existing scalar contract, retaining its own
all-minimizer, coordinate, saturated-lattice and exact invariant algorithms.
Explicit strict-unit contradictions are refused before any projection; C7
still requires an already valid category and is not a coherence proof.
These are qualification capabilities, not mandatory duplicate execution of
every ordinary candidate.
Native independent F/R and exact monomial kernels remain distinct from the
primary implementation. Current mathematical controls exercise both F/R
implementations directly on complete data, including genuine multiplicity.

The small `realization.category_input` consumer calls the public evidence
reader and inspector. It preserves complete data, construction parameters,
origin and claim scope without changing the theory owners or the physical
model language. `evidence.finite_symmetry` also owns the bounded construction
catalogue and original-byte member reader. Ordered attachment batches share
one fresh terminal/directory check; each member retains its exact byte/schema
check, without a cache or repeated terminal encoding for unrelated members.
This reader never reconstructs missing construction artifacts.
`verification.scalar_spec` owns the exact all-label
abelian-group/N predicate. The exporter checks recorded cyclic-factor label
coordinates against complete N, with the bounded V4 presentation-order
fallback when no supported recorded map exists. This separates recorded reads,
new group enrichment and physical claims without a second evidence framework.
The same exporter consumes `identity.spine.braiding_transparency` for optional
scalar or matrix double-braiding structure. Search selection shares that
mathematical owner; the old scalar-proposal-owned query is removed without a
forwarding wrapper. Scalar products retain their existing arithmetic; matrix
channels use complete exact sparse contractions in the supplied bases, with
separate ordered-channel witnesses. Matrix diagnostics check complete N/R
accounting without rescanning F; public intake still requires the full original
N/F/R proof. The existing rational/selected-field
backends suffice for admitted local arithmetic; unsupported optional arithmetic
leaves this diagnostic uncomputed. Public export starts no native process.
Other errors propagate. Receiving duplicates no algorithm, and complete data,
original proofs and physical interpretation retain their separate meanings.
For fresh public dihedral/selected untwisted S3/A4-double sources, `completion.representations`
returns optional module coordinates and complete scalar or matrix splitting bases from
the same construction. The separate module-reconstruction helper is retired.
`search.representation` records them with the complete construction; the same
category-input exporter reads only those retained bytes as
`construction_group_and_modules`. Group definitions, source labels, underlying
vector-space bases and group actions on those vector spaces are not categorical
or physical symmetry actions. This optional record gains no independent
mathematical authority from its byte binding. Its optional `fusion_basis`
supplies every injection, module Gram and coordinate-metric candidate in the
same basis as F/R. For the recorded injection-Gram matrix Lambda, the metric
is its inverse transpose; the scalar case is the inverse norm. All multiplicity
indices and complete channel denominators remain explicit. The fixed public S3 constructor applies
the positive scalar change of fusion basis to all F/R entries and injections,
yielding identity fusion metrics; its low-level default preserves the original
gauge. Exact coherence, identity and the existing physical interpreter still
check their own complete propositions. Python owns the bounded quadratic-input
normalization; independent QQBar/C6 qualifies its full output. No new physical
profile or generic basis-change framework is introduced. Old records are not
enriched or regauged by current-constructor replay.
Selected cyclic-inflation S3/A4 doubles use the same representation constructor
and public proposal/completion/verification chain. Their explicit cocycle power
changes projective actions and the ambient associator, not just R. The recorded
group, quotient character, cocycle formula and convention stay readable as
construction inputs. They do not enter the ordinary representation/metric
certificate view; no physical action, general gauging or identity is inferred.
Exact recoupling uses a diagonal subsystem when singleton rows cover all
channels; otherwise it keeps general exact row reduction. Both routes verify
the full original change-of-basis equation, including nonpivot rows. The old
R6/R7 realization generators are retired; `fusion_realization` only reads and
checks their recorded exact module/ring witnesses.
The exporter also calls the public `identity.spine` invertible-object and
adjoint/universal-grading queries on complete retained N. They need no full
subring enumeration or new F/R verification. Neither group defines a categorical
or microscopic symmetry action.

`search.subcategory` owns full restriction of scalar or matrix N/F and N/F/R
parents. It replaces the scalar-only source without a compatibility wrapper;
the retained scalar parameter contract is unchanged. Explicit profile bindings
share the same closure and coordinate restriction: only simple-label positions
are filtered or relabelled, never multiplicity indices. N/F input does not gain
R. Every child still receives complete ordinary exact verification.
Simple selections are sets: validation, construction and retained membership
checks use the parent simple order without rewriting the supplied proposal.
This does not permit reordering a complete presentation or its matrix bases.
The retained-input inventory accepts original positive complete-proof roots as
well as scalar identity terminals. Receipt IDs do not become category identities.
Stacking's existing selection verbs consume these parents. `search.deligne`
replaces the scalar-only product source and shares one complete scalar/matrix
tensor-product algorithm. Explicit whole products and product subcategories
accept N/F or N/F/R; either N/F factor selects N/F, explicitly forgetting any
other braiding. Both braided factors select N/F/R. Hom indices use the
lexicographic product basis; strict-unit blocks retain the identity matrix,
not a table of ones. Optional centralizer information is computed only for
declared braided parents.

Default pairs and the retained scalar parameter contract stay scalar braided.
Other explicit pairs materialize complete data during proposal and use the
existing presented-data proof/public-read owner with origin
`deterministic-construction`. Factor IDs are input provenance, not category
equivalence. This introduces no second proof store or construction-certificate
format. Proposal cost is separate from ordinary full verification and model
cost; original reads do not run the current product constructor.

The full-subcategory owner can carry supplied parent modules and fusion bases
through the same construction record. It checks all parent labels, channels
and matrix shapes before restricting the original coordinates. Within one
construction invocation, the validated detached parameter feeds the private
projection directly; the full parent and full child are each checked once.
Public restriction still checks its own complete parent, and unselected
coordinates and supplied channels are never exempted. No validation cache or
authority token survives the call. Retained-root
selection reads this optional data only when that operation requests it; the
construction group does not identify the child's whole representation category.
The product owner follows the same local boundary: parameter construction
checks each whole factor once, and construction checks both whole factors and
the whole output. Direct `product_spec` remains a checked public entry; selected
simple pairs never excuse incomplete coordinates outside that selection.
Input restrictions precede product materialization; arithmetic, implementation
and generated-output failures are operational nonresults, not input rejections.
`evidence.finite_symmetry.inspect_retained_result` checks the complete recorded
proof and identity in one fresh transaction. Its optional prior summary is a
comparison hint. The original positive contract/coherence proof binds the
complete presentation; reopening checks its bytes and construction joins,
not today's complete-presentation schema a second time. Fresh completion and
verification still own their full input checks. Claimed subcategory relations
and scalar identity keep their separate mathematical checks.
Public retained-root selection reports unreadable evidence
separately from absent categories; programming and resource failures propagate.
Its [development input](design/category-proposal-input.md)
does not infer a physical TQFT, implement a solver or create a new admission
boundary. `realization.tqft_interpretation` separately checks selected pointed-V4
positive-ribbon profiles: historical strict sign data, or exact fourth-root
F/R including nontrivial associators. Its opt-in general pointed profile also
accepts non-self-dual finite abelian fusion with exact unit-modulus F/R and
explicit conjugate-monodromy S / positive-twist T conventions. These pointed
domains use one implementation; exact field/encoding operations are shared
with the self-dual path, not another interpretation framework.
Its self-dual scalar positive-cup profile
also derives dimensions, modular data and conditional genus, TEE and central
charge predictions with exact unitary/ribbon checks. Unsupported gauges or
scalar domains remain explicit nonpredictions. It derives conditional physical data
after public category verification; it owns no coherence verifier. Its scalar
ordering and output encoding reuse the public `backends.exact_algebraic` owner,
preserving reduced number-field coordinates. Conditional TEE comparison uses
the same exact scalar domain before converting the logarithm to binary64.
`category_input` also consumes existing complete primary-proof roots through
`verification.closed_object.reopen_closed_execution`. Exact matrix N/F and
N/F/R remain distinct; the original receipt is not converted to a scalar
identity terminal. A bare proof carries no invented construction provenance.
`category_handoff` connects actual category-program validations to a prepared
lattice task through public readers and existing writers, preserving all
recorded outcomes. The finite-symmetry result retains complete
NF/NFR construction and full proof even without an identity. The special
presented-data proof-only handoff is retired; actual worker, method feedback
and lattice input use the same complete result join. A standalone primary
proof is still readable without invented construction provenance.
Supplied/generated full presentations with positive proof
and unresolved identity need an exact candidate/spec/profile join; readiness
for construction input is separate from identity-terminal counts. Category
validation exposes immediate same-run identity feedback; the handoff owns no
verifier or identity algorithm. Ordered scalar/matrix block navigation shares
one fusion-basis implementation and preserves all coordinates and unit deltas.
The public cyclic N/F provenance-aware reader remains separate; its richer
source-orbit receiving and external-native adapters still need consumer work.
`proposal.prepare_proposal` binds the supplied formula, physical
model and assembly declarations without inferring source fidelity or a phase.
`numerical_input.prepare_numerical_input` transports the existing v2 definition
to neutral identifiers and excludes source metadata. It implements the physical
input boundary only; numerical algorithms and agent access controls remain
separate. Its dependency is the public lattice interpreter, with no theory or
numerical-reference imports.
`lattice_task` prepares read-only research inputs through the public exporter.
It stages the advertised original construction members through the public
artifact reader and maps them to flat task resources. The optional resource
index points to the category view for typed structures; it carries no second
copy of those data and no scientific authority. Provenance-only implementation
references grant no source access. Shared historical proposal reopening
preserves original view bytes while accepting absent additive enrichment.
`lattice_program` owns scoped draft authoring, definition checks, frozen
proposal versions and lattice proposer decisions through the existing DSH worker.
It calls public lattice/proposal consumers and
imports no numerical reference or private theory implementation. Its DSH
`action` verb copies only the existing physical interpreter's source closure
into the confined diagnostic runtime, returning selected complete exact columns
through the research writer. It adds no operator semantics or solver.
The program's DSH
manifest lives under `integrations/dsh/programs/lattice-proposal`; the worker
serves it alone, outside the category registry's free-exploration union.
The optional frozen `research_policy` resource controls new literature access
through the same task/program owners. Feedback preserves it; imported histories
retain their original permission as context without overriding the destination.
`lattice_research` supplies public arXiv retrieval, document/physical-action
adapters and research retention. `backends.confined` owns Python execution and
the shared Python/Julia process lifecycle; `backends.julia_process` retains
Julia runtime/project selection and staging. The two former polling, capture,
resource-stop and cleanup implementations are replaced, not retained as
fallbacks. Existing lattice diagnostic defaults and public result meanings
are unchanged. Original sources, copied inputs, generated code, outputs
and nonresults remain research material; they have no independent-check or
numerical-evidence authority. The first execution backend is macOS Seatbelt,
with read/write grants, denied network/children and clean environment. Missing
backends return unavailable. This capability does not change the physical
contract or grant research tools to the numerical role.
`backends.operator_algebra` supplies finite tensor-operator expansion, equalities
and real linear coefficient solving. Its public `evaluate` boundary takes explicit local
matrices, ordered factors, named operators or relations and an optional coefficient span, with a
caller-supplied exact scalar parser. It has no category, lattice-family or
phase-decision dependency. The three optional verbs in `lattice_program` reuse
the existing confined worker and research writer; their retained queries bind
the kernel source. `algebra_expand` exposes ordinary tensor expressions with
all parity strings, explicit local basis matrices and support. The
[operator interface](design/examples/operator-algebra-research-guide.md)
defines residuals, graded embeddings and work budgets without dimension or
factor-count whitelists. This does not
make an exact relation or a conserved quantity a proposal-admission condition.
Mathematical construction research uses those existing lattice tools and the
independent `proposal-check` role. `realization.symbolic_evidence` only reopens
completed experiments from the retired symbolic program. It preserves the old
source/request/output bytes and context; its receiving audit exposes known
unconsumed obligations without requalifying historical pass labels. Binary
references survive feedback and research continuation as ordinary opaque data.

The fixed-field producer, dedicated symbolic role, complete-spectrum kernels
and symbolic-owned numerical/decomposition entry are retired. Optional
calculations use established mathematical libraries in the existing confined
research process. Physical assumptions, exceptional parameter sets, projection
and approximation scope belong to the question and its independent check;
no new restriction enters the lattice contract or numerical admission.
`PauliAlgebra.jl` still owns signed Pauli phases and generator reconstruction
for the numerical interval counter's explicitly selected native qualification.
`realization.pauli_count.native_reference` owns that confined invocation.
Numerical code retains coefficient ordering, complete count/interval evidence,
perturbation bounds, eigensolvers and precision checks. No symbolic agent is
required to run or collect numerical work.
See the [mathematical research design](design/symbolic-study.md).

`construction_research` reopens selected construction-principle research
prefixes and appends exact-version feedback or reuse inputs for a fresh proposer
session, including explicitly cited model/response context and its dependencies.
`recall` searches this frozen catalogue and current-session principles
with transparent lexical matching and complete pagination, including failures
and withdrawals. The `principle` verb uses the existing research writer for claims,
assumptions, derivations, sources and reasoned successor decisions. Research
imports install no code and carry no phase/admission authority. The physical
lattice contract and numerical input remain unchanged. The current handoff
supports selected prefixes or every recorded principle of an explicit run,
preserving indexed ancestors, exact-version feedback and unsuccessful notes.
Whole-run import merges duplicate versions and their checks without ranking.
This is a supplied catalogue, not global knowledge search or autonomous program
adoption; see the [construction research boundary](design/lattice-proposer.md#construction-principles-and-scientific-self-evolution).
`proposal_check_program` owns the separate check-producing context, explicit
subject task, confined calculations and existing scoped report output. Its
generated checker remains unqualified; mathematical independence, adequacy
and scientific acceptance require separate claim-selected qualification.
It imports no whole proposer history and owns no model or numerical study.
Optional `principle.check_request` binds a construction question and selected
materials. `research_loop.run_construction_research` routes those exact subjects
through the same check role and full-history feedback writer before model
selection. `research_decision` also allows a fresh research context without a
model, principle or check: the original task, recorded intent and complete
history supply the continuation. The lattice proposer owns method selection;
the driver supplies no scientific recipe. Explicit pause/completion stops the
route, while allocation exhaustion remains operational. It retains all requested outcomes, exact-version responses and
remaining operational allocation. Explicit model selection keeps the existing
candidate route; construction checks confer no numerical eligibility, checker
qualification or program-adoption authority.
Retained programs can be selected directly by `lattice_program.calculate` with
new inputs, using the same confined execution owner and immutable records.
This adds no program installer, research manager or numerical planning owner.
Both the lattice proposer and check role can select exact physical Hamiltonian
columns through `lattice_research.physical_action`, which retains the existing
interpreter's source closure and complete destinations in confinement. The
check role owns its selected inputs and records. A shared interpreter is the
implementation side of conformance, not an independent source oracle or phase
assessment; its use does not qualify a generated checker.
`numerical_program` separately owns numeric-policy input, frozen instance plans,
execution through `dense_reference` or the qualified `low_energy` consumer,
and immutable initial analysis. It exposes
only physical inputs and its own results. The fresh DSH `numerical-study` role
has no other-role, arbitrary-file or supplied-code tool. The declared tool
boundary has actual CLI controls; it is not an OS sandbox. Run accounting keeps
numerical results, lattice revisions and category verification distinct.
The optional `mps` owner uses the shared local-product compiler and exact
diagonal-charge proof with TeNPy's native finite MPO/MPS and two-site DMRG.
It preserves physical chain/JW order, explicit additive/parity sectors,
retained-state refinement and local/string/prefix-entropy measurements. Optional
explicit same-model/sector orthogonality references use the native DMRG
projector, with energy-origin handling and measured final overlaps. Their
original tensors are frozen C inputs and included in memory planning; they
do not establish a level index or complete manifold.
`mps_observables` owns physical-region rearrangement, Schmidt entropy,
candidate-MPS cross contractions and explicit permutation/local-gate actions.
Candidate local/string products use native `mps.operator_matrix` environments;
the actual Gram metric controls span averages and basis-independent scalar
contrasts. Dependent candidates retain their raw matrix elements without a
silently reduced or invented ensemble.
It reuses `topological_observables` for entropy subtraction, SciPy MES search
and conditional modular interpretation. It constructs no full ket and owns
no DMRG candidate-discovery or phase-classification policy.
The MPS trial comparison reports energy, state and measurement differences without
ground-space certification. The method is independently callable. Complete
resource planning, public create_experiment/run/measure, retained-state history/refinement
and C's prepared computation closure are connected and qualified. Actual
C lifecycle and selected cost-aware ED/DMRG research choices have separate
receiving evidence; method-side tests do not establish broader autonomous
reliability. The [candidate-space receiving](reports/numerical-mps-candidate-research-2026-09-16.md)
separately checks one actual role's candidate completion, MES and physical-action
decisions; it does not qualify general MPS research or thermodynamic inference.
`resource_read` supplies pure exact JSON selection and pagination to the
existing role readers. Each role authorizes its own resources and page limits;
the helper has no filesystem, category or scientific-policy dependency. Its
single-entry immutable byte-to-text/digest view avoids whole-resource decoding
and hashing on every page. Changed bytes replace the view; mutable byte arrays
are copied. JSON selection still parses and validates each request, and no
resource authorization, file, parsed document or scientific verdict is cached. The
numerical reader shares one page allowance across a batch and preserves each
selection's original binding, per-value limit and continuation. Unused space
from short selections is available to longer selections within that allowance.
Detached C includes this small utility in its declared numerical source
closure, without importing lattice research inputs.
`numerical_program.create_experiment` owns individual instance/method choices and freezes
solver allocations. `run` executes that choice; `measure` reuses retained states
on explicitly selected prefix counts and supports; `compare_sizes` freezes an
explicit comparison and optional declared scaling assumptions. Failed attempts
and unresolved windows remain available for further independent research.
`compare_measurements` compares retained ED/MPS region entropies and finite
TEE combinations through the same derived-evidence/history owner. It loads no
state, keeps fixed-problem refinement, same-state region contrasts and separate
boundary/size families distinct, and retains the original precision and sector
context. Empirical agreement is not a convergence or thermodynamic certificate.
The same owner compares retained physical actions, relative twists and generator
S candidates. Fixed geometry uses measured ray overlaps; cross-size modular data use an explicit
caller-justified column correspondence, preserving all vacuum branches and
original physical-action limitations. It never constructs overlaps between
different Hilbert spaces or fits labels to target modular data.
`analyze_correlations` consumes retained literal first and second moments in
the same owner. `observables` computes raw/connected finite structure factors
and optional conditional directional second moments, with explicit pure-state
or normalized-projector selection. Geometry supplies the physical positions;
no state loading, Hamiltonian compilation or automatic decay fit is involved.
`spectral_window` owns complete/partial prefix evidence; `finite_size` owns
geometry comparison, conditional spectral extrapolation and optional empirical
entropy area-law fitting through `compare_measurements`. The latter retains
original scalar/quality records and fit-range sensitivity without identifying
the intercept as TEE. `observables` owns
parity-even local/pair projections and ordinary EE/ES, including ordered
supports and fermionic grading. Measurements bind original run evidence;
selecting a prefix never certifies a complete ground manifold.
The numerical foundations increment adds explicit coherent state selection,
ordered products/strings and common TEE, MES and conditional S/T measurements.
`topological_observables` owns finite entropy subtraction, multi-start MES,
three-cut interferometry, projection of an explicit microscopic action and
discrete parallel transport of ordered subspaces with endpoint identification,
and determinant-link Chern measurements on periodic physical parameter grids.
It retains geometry, state, phase and overlap-conditioning obligations. The
public tool binds all prior MES dependencies while preserving compact spectral
references. No benchmark recipe reaches an agent.
`conserved_sectors` verifies exact diagonal charges and generates ordinary
sparse blocks in the geometry-owned product order. Direct selected-sector
generation avoids a full-space index array. `observables` can form Schmidt
blocks on explicit physical coordinates, including fermionic signs, without
lifting into the full space. The same blocks serve EE, finite TEE and MES.
Public plans, archives, frozen history and measurements retain verified-sector
coordinates and their conditional coverage. The ordinary measurement tool
binds every retained path point, sampled spectral assessment and endpoint
request. It preserves singular links, closure leakage and unresolved path/size
convergence; a computed holonomy does not identify a modular operation.
`translation_sectors` adds ordinary lattice characters jointly with the same
diagonal charges. Exact signed cycle counts determine block dimensions;
representative-row assembly and physical-state reconstruction share the
geometry, graded operator and archive owners. All other momenta remain visible
in sector comparison. Measurements can select a bound union, and
`compare_sizes` can consume those original unions without another solve.
The Chern consumer requires one physical parameter family and exact sampled
periodic seam identities. It keeps discrete integrality, link conditioning,
sampled spectral support and unresolved continuum/size limits separate.
`Session` retains text and bound array references; ordinary measurement loads
the original qualified frame without another eigensolve or physical
revalidation. Explicit `low_energy_run.reopen` remains the physical audit path.
`numerical_storage` resolves numerical study, history and C-output owners and
publishes atomic records. Continuation shares one study with one live writer;
execution still has private input/source snapshots and outputs. The existing
`study_handoff.export_numerical` boundary creates independent archives with an
explicit choice of ED/MPS states. Scientific records remain readable when an
archive deliberately omits a state; remeasurement requires its retained payload.
This is numerical artifact ownership, not a repository-wide retention service.
Numerical estimators account for the selected solver/probe/observation buffers,
runtime headroom and prior native allocation shapes within the worker process.
The [batch retirement](reports/numerical-batch-retirement-2026-09-11.md) removes
`first_round`, its policy/CLI, automatic observation bundle and C execution
branch. Historical batch reports retain read-only support in the existing
handoff readers. No replacement workflow module or compatibility wrapper is
added. The numerical agent selects explicit operations; inspection and final
freezing do not fit a size model.
The [numerical execution design](design/numerical-input.md#numerical-execution-and-scheduling)
separates scientific planning, a small execution tool and solver processes.
Long numerical jobs require compute-side ownership
independent of agent sessions, control connections and inference services;
prefer an adapter to an existing execution backend over a second scheduler.
`numerical_execution` owns the local tmux driver, shared CPU/memory admission,
one job's fixed stages, observations, controls and complete output collection.
It has no cross-job queue or inference service. A deferred request stays
prepared for an explicit later submission. Cross-job dependencies belong to
the numerical driver or an existing batch backend; the numerical agent/harness
owns review timing and interpretation. Private-memory observations avoid
double charging resident pages while full reservations remain charged to the
pool; missing observations grant no extra capacity.
`numerical_jobs` connects the physical research context to a trusted local
pool. The agent can select experiments after startup and submit a frozen solve
plan or selected retained-state measurement to one existing C job. Measurement
preflight uses saved dimensions, bonds and archive metadata; the producer reuses
the ordinary ED/MPS contraction, and collection preserves its original physical
sources. Its small local connection records submitted job
identities for reconnection; it stores no scientific judgment and schedules no
research. Collection
retains original producer outputs and private C requests, then exposes bound
results to the same numerical research context. `study_handoff` checks every
experiment/request/result/analysis join, including explicit research inputs and
original history. Historical collections retain their original assurance and bytes.
`study_handoff.reopen_numerical(stage="research")` reopens an unfinished study
checkpoint. The trusted launcher restores those original bytes into a fresh
numerical context; C still holds only job identities and operational state.
Inherited request errors remain available separately from the new worker's
errors, so repeated continuation preserves history without recounting failures.
The existing DSH run surface follows C's due times and requests output review
from the same numerical agent. It retries an unchanged prepared request after
temporary resource occupation; it does not select experiments, revise estimates,
acknowledge, collect or cancel jobs itself. Accepted computation survives
provider failure. While uncollected jobs remain, error-ended inference retries
with capped backoff in this same host; explicit interruption does not retry.
Host loss still requires a trusted relaunch from retained context. No separate
agent dispatcher is introduced.
Synchronous `run` remains available for bounded experiments. Each submitted
calculation is one whole stage for `stop`; there
is no solver resume, live parameter edit or reboot recovery. Subsequent
scientific choices belong to the numerical agent, within its authorized research scope.
`numerical_jobs.preview` proposes a fresh numerical policy from caller ceilings
and the local executor's numeric capacity/reservation observation. It performs
no submission or task mutation and separates feasibility from temporary
admission readiness. `numerical_program.create_experiment` and `method_request` retain method-specific resource
estimates and method availability. Numerical-policy memory values are prior
requirements, including dense preflight; they are not capacity or refusal thresholds.
`dense_reference` and `low_energy` own their representation-specific estimates.
This connection does not choose scientific shape families or forecast runtime.
`matrix_free.compile_local_products` exposes the same finite physical sum
without full-vector addressability. The optional `mps` adapter consumes it
through TeNPy's MPO, two-site DMRG, contractions and native HDF5 persistence.
It owns no second physical compiler, convergence policy or scheduling layer.
ED retains full-vector indexing checks. The numerical study exposes native
MPS solving and the physical-region, candidate-span and action measurements
described above. Sweep stability remains a native diagnostic, distinct from
state accuracy, spectral coverage and measured-observable convergence.

The live `matrix_free`, `low_energy` and `low_energy_run` owners provide the
D action, adaptive solver and original returned-state archive. Monomial action
uses row-contiguous blocks and disjoint row workers within the numerical thread
grant; event pacing and worker counts remain observations, not spectral evidence.
The same compiled local products can materialize a full standard SciPy CSR
matrix. Generic sparse assembly lives in `matrix_free.ProductOperator`, shared
by Hamiltonians, explicit conserved blocks and final observable restrictions.
`product_indices` owns exact physical product labels and their lossless archive
encoding, separately from native row indices of allocated selected matrices.
ED sectors, physical measurements and ED/MPS overlaps share that representation.
`low_energy.solve_iterative` retains one adaptive algorithm for both action
representations. The public auto choice uses assembly and native-workspace
estimates, including possible allocator retention and centered actions.
`slepc_solver` binds the standard Hermitian block LOBPCG/GD kernels.
`low_energy` selects default or robust and owns all physical, precision and
coverage checks; no project-owned recovery kernel is executed. `pauli_count` owns complete exact
commuting-reference interval counts with separate numerical subspace joins.
Its optional exact binary-local coordinate recognizer and isolated invariant
block API require complete local identities, reference counting, commutation
and exterior separation. The resulting Clifford coordinates need explicit
operator transport before original-space observables; they do not replace
the ordinary physical archive contract. The [ququart qualification](reports/numerical-invariant-ququart-band-2026-09-11.md)
retains that boundary and an independent full physical-band spectrum.
`numerical_precision` enforces real/complex double array and native boundaries,
including rejection before implicit widening can hide another floating format.
Dense and explicit sparse ED select real double for exact real symmetric
Hamiltonians; matrix-free real states also remain real through the numerical
archive. Historical complex double archives stay readable. The historical
[Hermitian solver audit](reports/ed-hermitian-solver-audit-2026-09-10.md) and
[requested-count qualification](reports/native-hermitian-requested-count-2026-09-10.md)
retain their original solver failures and comparisons. `arpack_solver` and
`primme_solver` are claim-scoped experimental controls; `block_ritz` is
historical source for frozen evidence. None belongs to the live job closure.
The native calling policy is qualified against full small spectra and scoped
larger requests; general ED release remains subject to the common scientific
and receiving checks.
`pauli_reference` supplies an optional complete Clifford-block inverse for
preconditioning; `pauli_block_counts` independently verifies exact threshold
counts in every reference block, using integer congruence and a perturbation
norm bound. Reference eigenvectors only propose verifier coordinates and
iterative acceleration. These owners use the physical tensor compiler and
never own scheduling or target data.
`majorana_reference` recognizes complete cubic Pauli bond graphs and counts
every gauge character with its required physical parity. Verified
single-particle intervals and complete parity order statistics provide finite
physical count bounds without stored many-body reference eigenbases. Its
[local proof](design/majorana-reference-counts.md) owns the domain and
denominator; `ed_bond_qualification` supplies independent full spin oracles
and retained adaptive-solver controls. Counts and physical-state computation
remain separate.
`spectral_window` owns scalar exploration, prefix eligibility and conditional
gap estimates, separating spectral-prefix support from state-subspace accuracy;
`spectral_guard` performs the independent full-complement polynomial probe.
Resolved cuts remain competing interpretations. The recorded probe is empirical,
with no certified floating-point miss probability or general index coverage.
Archive readers replay its scalar decisions without rerunning that kernel;
historical results retain their original producing policy.
Per-prefix state precision uses coverage-limited separation and normalized
residual leakage, independently of spectral-prefix support. The metadata
reader reconstructs those decisions without importing an iterative kernel.
`finite_size` owns conditional interval extrapolation of reopened per-prefix
size series, with explicitly declared geometric coordinates, inverse-power
models, remainder bounds and range checks. It retains missing coverage and all
candidate dimensions, and makes no unconditional bulk-gap or GSD selection.
`spectral_window` adapts complete dense gap estimates. The numerical role
explicitly requests and freezes an assessment with its raw series and declared
scaling assumptions. Completed studies are only read;
new code never retroactively fits or upgrades their original observations.
The claim-scoped `ed_size_controls` and `ed_size_qualification` generate matched
physical families and qualify this method with full occupation-action and
analytic spectra, independent of the ordinary solver's choices.
The [translated open-chain controls](reports/numerical-open-chain-scaling-controls-2026-09-11.md)
also exercise actual dense-to-matrix-free size studies against complete
free-mode spectra and independent state actions, with declared asymptotic
remainders. These qualification utilities remain outside the live solver.
The claim-scoped `ed_qualification` driver generates complete-spectrum and
finite local controls, retains counterexamples and compares policy revisions.
Its `ed_local_controls` fixtures supply spin-1, clock, mixed-dimension and
fermionic inputs with an independent full occupation-action oracle. Explicit
local representations continue to enter through the existing physical contract;
general relation-to-representation construction remains a separate design.
Its campaigns run through C; live solver and consumer modules do not depend
on this development driver. It neither chooses a physical study nor promotes
code automatically.
The shared spectral evidence and size series preserve the per-prefix gap
assessment, including one-sided terminal bounds and unresolved interior
subspaces. They do not convert counted bands into GSD or probe authorization.
The optional
numerical `low_energy` policy chooses dense pilots and partial frames. Bound
compatible complete summaries can inform the initial window, including from
original history; the solver owns subsequent expansion. Optional auxiliary
working columns are allocated independently of accepted returned states and
are included in memory/method checks. C freezes this same study
and retains typed solver progress. `numerical_program.read_result` checks the
original archive bindings and physical/coverage correspondence for both the
study handoff and history without loading arrays or repeating pair checks.
Sparse indexed-reference coverage and matrix-free empirical block stability
remain distinct methods. The live role uses the latter and preserves unresolved
lowest-index coverage. Existing local and EE/ES probes require explicit policy
permission to use an empirically stable partial subspace. The conditional
measurement guide uses the latest attempted frame, without inheriting a
complete pilot's coverage. No new numerical result format or scheduler is added.
The numerical agent may supervise through read-only progress views and separate
authorized job controls; its absence leaves the accepted plan running. The
[intervention boundary](design/numerical-input.md#live-supervision-and-interventions)
keeps control changes, method quality and frozen evidence distinct.
`study_handoff` reopens one original proposal and every attempted run in a
frozen numerical study, checks physical-model correspondence and prepares a
separate target-aware catalogue. It does not run numerical or category kernels.
`comparison_program` reads that catalogue and freezes scoped comparisons plus
a candidate summary using the existing four numerical-assessment axes; it
has no numerical execution or upstream-write capability. A continuation task
gives `lattice_program` the original numerical analysis, separate assessment and
bound predecessor. It can record a research decision without resubmitting an
unchanged model. These joins establish correspondence and integrity, not phase
identification, upstream access isolation or scientific admission.
`study_handoff` also reopens complete category-to-decision episodes and prepares
continue/revise/stop transitions. New numerical research must exclude preset
target answers and target-aware feedback; category predictions belong to the
separate comparison role. Preparation and direct worker intake enforce the
[first-release policy](ROADMAP.md#numerical-topological-extraction-release):
optional research packets explicitly declare no supplied target answers and
carry general references only. The disclosure override is removed, including
continuations. Question/resource packets and eligible numerical history carry
physical inputs and observed evidence. Retain historical exposure as declared; do not
turn informed history into blind evidence by changing its label. No
preliminary ED or later disclosure stage is required. Self-generated hypotheses
do not establish coverage, a ground space or a gap. Comparison retains separate
original-target and alternative assessments using the same axes. The execution
backend and solver methods keep their separate numerical owners.
`research_loop` is a bounded driver over these public handoffs and the shared
DSH launcher. It can start from an explicitly selected checked candidate via
`prepare_initial_task`, or continue a completed episode. Initial requests are
retained before preparation; only a complete frozen first study/comparison/
feedback join creates round zero. Optional candidate generation uses
`category_handoff.prepare_category_run_task` and the existing lattice proposer.
Alternatively, an existing prepared lattice task enters with its original
interpretation and research resources. `category_handoff.select_category`
resolves either a recorded worker validation or an explicit retained complete
category through the public reader. `study_handoff` and the driver share this
selection boundary; a direct retained source carries no invented worker ledger.
Prepared inputs must bind the same category before any model-provider launch.
Candidate selection is an explicit `respond` choice. `run_candidate_checks`
routes selected model/source bytes through `proposal_check_program` and fresh
lattice feedback, including selected revisions after numerical comparison.
The check reader reopens original inputs, calculations and bound report evidence;
it supplies no generated-checker qualification. The driver reopens each actual result
before launching the next isolated
role and imports prior lattice research through `construction_research`.
It records each completed candidate summary, research decision and pending
stage. An explicit round allocation, stop, required revision/check or incomplete
stage ends the invocation without an automatic retry or phase judgment. New
stops distinguish pause, candidate abandonment and episode completion. Numerical
policy and durable jobs remain separately owned; the driver is not a scheduler
or a scientific DB admission mechanism. An explicitly supplied completed next
study is reopened against the full prepared input before comparison, without a
new numerical launch. The DSH run surface bounds final host exit after terminal
accounting and graceful disposal; it does not terminate compute-side jobs.
The same `study_handoff` owner prepares pre-numerical check feedback from a
retained proposal and independently supplied scoped reports. `lattice_task`
validates their structure and exact subject; `lattice_program` binds responses
and revisions, including optional reuse of unchanged source bytes. Old checks
cannot qualify a changed candidate. The claim-scoped honeycomb checker is a
separate producer, never a dependency of these live owners.
The optional `integrations/dsh/packages/bundle/src/codex-home-auth.ts` supplies
a read-only local login to DSH's existing Codex model transport. It belongs to
host authentication, contributes no agent tools and imports no Codex context.
Account selection and model settings remain local operating choices.
The claim-scoped `reference_study` connects those live consumers to the existing
pointed interpretation, the lattice column action, `dense_reference` using
NumPy's complete eigensolver, and hu's pinned spectrum diagnostics. This
qualifies one concrete handoff; it is not a production numerical owner or a
general proposal framework. Live modules do not import either reference tool.
The claim-scoped `cyclic_double_example` generates explicit order-two/order-three
models and checks a supplied complete N/F/R coordinate/gauge witness. Its
separate integer-group action qualifies the finite transcription. It is a
[construction review sample](design/examples/cyclic-double-proposal-review.md),
not an added live backend, registry or physical-contract extension.

The lattice package owns geometry/support expansion, local operator action,
graded assembly, and a derived readable view under the
[v2 contract](design/lattice-model-contract-draft.md). It uses no theory
private helpers and implements no ED/DMRG solver. Numerical consumers own their
representations, basis transformations, checks, and observations; proposal and
verification own physical assessment. The
[first executable release guide](design/lattice-model-v2-release.md) identifies
the current grammar, public entry, compatibility and consumer obligations.
Historical v1 remains a structural validator; the named candidate predecessor
shares the physical interpreter while retaining its input version. No live
module imports the historical flat validator.
The separate claim-scoped `lattice.hu_worker_conformance` probe consumes a
pinned external test worker for complete small-Hamiltonian comparisons; no
live module depends on that probe or on a numerical contributor's checkout.
The claim-scoped `realization.reference_study` owns its exact pointed
interpretation and independent Pauli-action controls. Saved-example request
and region checks live with their qualification tests. The fixed two-record
S1/v2 exporter is retired; the generated example stays unchanged and its writer
remains in Git. Current category exports use `realization.category_input`,
not fixed-record hash pins.

Theory follows the six scientific stage packages below. The claim-scoped flat
corpus is not an additional execution architecture; its remaining consumers
must be contracted without erasing the propositions they still supply.

| Stage | Current ownership | Boundary |
|---|---|---|
| Proposal | `search.candidate`, exact family modules, public program bindings | Method-labelled parameters or complete supplied data; never validity |
| Completion | `completion.contract`, `completion.finite_symmetry`, exact constructors | Complete declared N/F or N/F/R and full origin accounting |
| Verification | `verification.closed_object`, `local_batch`, `receipt`, `scalar_coverage` | Exact predicates and explicit domains; independent evidence stays distinct |
| Identity | `identity.spine`, `lattice`, `complete_scalar`, `scalar_quotient` | Declared gauge/relabeling or source-orbit scope, not renewed validity |
| Evidence | `evidence.finite_symmetry`, `cyclic_near_group`, public category readers | One complete retention/reopen boundary; typed consumer output |
| Backend | `backends`, selected Julia/native kernels | Exact arithmetic/process transport; no scientific authority from engine choice |

The public worker uses `propose → validate`. The latter constructs once,
verifies the complete presentation, computes identity where supported, and
retains the result. Matrix NF/NFR and operationally unavailable scalar identity
retain complete category/construction evidence with null identity; they are not
identified search terminals. A malformed or disagreeing identity still rejects
and preserves a separately requested original proof. Missing or corrupt retained input is unavailable, not evidence
that no category exists. Unexpected programming/resource failures propagate.

`evidence.finite_symmetry.run_real` and `reopen` call their stage owners directly.
Single-construction results use the current v4 candidate: original
candidate/parameter, construction, complete spec/proof and optional identity,
with source mode recorded directly. Useful group coordinates and representation
data stay with the construction, not a second stratum/ruleset archive. The
[receiving decision](design/single-construction-retention-review.md) separates
direction approval from implementation acceptance. Generic multi-output and
finite-coverage accounting keep their existing owner. The old v3
request/bundle/origin reader and its exclusive controls are retired. Needed
older records are converted once with their producing source, preserving
complete mathematical data, proof bytes and identity scope. The current reader
neither reruns a constructor nor locks a result to today's source. Original
DBs are not rewritten; old storage alone does not require a permanent reader.
The unused pointed/TY/stacked construction-reference and current-source replay
facades are retired. Parameter validation and exact construction stay with
their existing owners; completion consumes fresh output without reconstructing
it for a reference. Full mathematical predicates belong to verification,
while the recorded-result reader checks saved artifacts and their joins.
Source provenance does not become a second mathematical verifier.
Full-subcategory parameters may additionally carry the parent's supplied
representation data. The same restriction owner checks its complete label and
channel denominator, preserves the selected original-gauge module/basis data,
and records it in the existing child construction. Retained-root selection
loads it only when requested by that operation. Missing old data stays missing;
no native construction, new schema or physical interpretation is introduced.
The same stacking parameter/completion owner also accepts explicit
`simple_pairs` from two retained factors. Its shared N-level selection boundary
requires the unit, duals and every positive tensor summand. Completion builds
only the child's entire F/R universe; ordinary verification and identity still
check the complete child. Omitting the field retains the old whole-product
parameter and SPEC bytes. A child neither proves the ambient product nor
inherits an invented construction group, representation or physical action.
`evidence.cyclic_near_group` owns `run`, `retain_completed`, `reopen` and
`inspect` for its complete cyclic and noncyclic matrix subjects. Complete N/F with a
positive proof is distinct from N/F/R, a source-orbit identity is not arbitrary
matrix GL equivalence, and a public theory read is not automatic lattice
acceptance.

`completion.contract` owns the four request quantifiers, plain typed proposal returns,
complete materialization and all raw-candidate occurrences. Each complete spec
is retained once; the bundle records its ordered occurrences, including byte
duplicates, and the complete certificate/witness inventory. Separate per-origin
artifacts and a producer-output artifact repeating every spec are retired.
Requests and returns have no inner content ID, canonicalizer envelope or
repeated authority flags. The existing immutable-artifact reference binds their
bytes at storage/proof joins; it does not prove a category or coverage. Native
scalar completion has one output schema with explicit mode and optional
coverage/emptiness data. Mathematical predicates and source modes are unchanged.
`evidence.scalar_batch` persists that complete batch through the existing
physical publisher; there is no v2 projection, replay receipt, bridge envelope
or selection-qualification protocol. Callers use completion, receipt and artifact-reference
owners directly; the legacy `solver_verifier_contract.py` facade is removed.
The unique archive inventory is address-sorted for storage, not search priority.
`search.scalar_attempt.find_braided_positive` uses the existing solver occurrence
order for both F-parent and R-child selection, while preserving full opened-batch
verification and recorded inventory ordinals. No additional ordering protocol
or old-archive conversion is needed.
The obsolete A1 direct-return producer, wire reconstruction and verifier
dispatch are retired. Current A1 construction and retained-result reading use
the general quantum-group materializer and public symmetry/evidence owners.
The old A1 direct-return protocol uses preserved source `71f03746`; old scalar
bridge archives use qualified pre-cut source `e687a31e`. Neither requires a
main-branch compatibility implementation or changes to its original evidence.
The old native ring-result producer and its duplicate query/materialization
collector are retired. Direct global F-emptiness candidates use the existing
scalar native driver and Python completion owner. Its original C4 kernel
retains every gauge-zero witness; the proposal has no downstream proof
authority. Find-one, global-empty and full-atlas queries stay distinct, with
all returned siblings retained before any existential verification stop.
The C4, coverage and quotient mathematical replay kernels remain at their current
owners. The obsolete native `ring_result@v2` replay command and exclusive test
use preserved pre-retirement source `eed34033`, not a compatibility wrapper in
main. The obsolete Python whole-ring-result/compact-grade reader and its
exclusive controls use qualified source `ad954dd7`. Current causal archives
use their recorded-protocol reader without current-code equality or an old
producer in main. Actual scalar/multiplicity spec and verdict contracts remain
in `evidence.category_contract`, together with the NOCAT pivot/witness checks
and shared schema definitions consumed by current global-empty completion.
`ExactIdeals.jl` owns the shared Singular/Nemo point extraction and sparse
tracked-basis primitives, explicitly loading Hecke's exact QQBar polynomial
root support. Matrix identity no longer imports the scalar
categorification, presolve, toric, chart or Witness stack to obtain them.
Scalar completion and coverage keep their full mathematics and consume the
same primitives. `SparsePoly.jl` remains engine-free replay arithmetic;
moving a proposer primitive does not make its output a proof or contract
the physical repository by itself.
Native isolated membership discovery has one owner in `Witness.jl` for
degree-bounded, exact and unit-ideal queries. It shares Singular transport,
timeout and child cleanup, not scientific acceptance. A hit still needs exact
cofactors and independent replay; a miss or timeout supplies no negative claim.
Direct and M1-localized routes share complete standard-basis execution with
native internal progress. `localized_m1_std` preserves every original
M1-backed nonzero condition, inverse and reconstruction obligation before
submitting the full localized ideal to Singular. The separate bounded
unit-ideal subset probe retains its complete fallback. Experimental incremental
batch scheduling and historical coverage-ordering / `mstd` branches use their
producing Git revisions; retired names are refused rather than silently
remapped. Their retirement does not remove cofactor reconstruction, any
gauge-zero stratum or independent replay.
The complete atlas/C8/quotient control uses the current causal archive owner.
Completed direct, atlas and per-parent
R-enumeration batches reopen through the same complete recorded-byte join;
reopening never invokes a solver or supplies validity authority.
Their scalar F/R supervisors select the existing prepared executor with an
explicit `full_domain` argument. Ordinary and full-domain requests may share
the same completion worker; the request, not process lifetime, fixes the query
quantifier. All family witnesses leave the worker before request cleanup. Complete
cohort traversal remains separate from stopping at one verified positive.
`verification.receipt` owns primary/dependent object, family/empty/accounting
and global-quotient receipts, `ReceiptEvidence` and the recorded-kernel join.
Ordinary read/reference calls default to strict
primary scope; a consumer of other declared roles must request scoped handling
explicitly. Recorded kernel bytes, outcome and reference must agree; a receipt
container alone grants no mathematical authority.
Primary assembly uses that same evidence store, not a second collision table.
`closed_object` owns both complete primary and parent-dependent proof contracts,
kernel validation, receipt assembly and recorded reading. Its dependent reader
resolves the full primary N/F proof, positive fusion scope and empty R before
joining the original child kernel, implementation and any complete native batch.
The fresh-child entry additionally checks the exact request occurrence. Both
roles share direct artifact loading and one fixed stage-trace checker: contract
then F (primary) or exact parent binding (dependent), then R when requested.
Known scalar or matrix indexing is required after the primary contract or the
dependent parent binding. A dependent input may fail that binding with unknown
indexing; a non-proof stops the route, and consumed/evaluated flags must match
its actual stages. The
mathematical propositions remain distinct. `local_batch` owns execution, not a second proof
implementation. Reading does not recompute C1/C4/C5 or compare recorded source
to today's checkout, and a positive label cannot replace the full kernel.
Unused independent/composite-assurance/state factories and the generic pair
receipt protocol are retired. Independent C6/C7 mathematics retains its own
qualified evidence; distinct implementation names or a fresh process are not
its substitute. Exact pairs use `identity.presentation_pair` and complete
original parent proofs. Matrix comparison and retained C7 reading dispatch by
the checked primary/dependent role, preserving the exact N/F or N/F/R proposition
and positive-outcome requirement. A proved dependent R endpoint is not forced
through the primary-only reader. Original R4 family-accounting receipts remain readable;
completed evidence is not reminted to match current source.

`verification.local_batch` is the live native execution owner for single
primary inputs, dependent children, disposable batches and persistent consumers.
They use one worker protocol, input staging, runtime observation and cleanup.
Python stages only exact subjects, parents and optional mathematical inputs.
The worker returns its actual runtime followed by one complete JSON response
per serial JSON request; internal mathematical progress stays on stderr.
There is no command envelope, request/result file, caller-selected output
path or separate close handshake. EOF closes an idle worker. Truncated or
malformed responses and interrupted requests poison the session; they cannot
publish a successful prefix. Complete native batch counters remain in their
results, without a second Python per-file/timer/outcome telemetry ledger.
A disposable call sends one immutable request and closes the worker; a
persistent consumer sends several. Selected Python inputs keep their ordinary
exact receipts. The separate single-object and one-shot batch native launchers
and result producers are retired.
Each eligible presentation still receives its complete C4/C5 checks; only the
same complete exact N domain within a batch can share C1. No proof cache crosses
batches. The C1 domain owns its label/coefficient vectors and arbitrary-precision
integers: rank-dependent tuple types must not turn domain lookup into a large
compilation, and later input mutation must not change an already proved key.
Every exact N coordinate, including zero-omission equivalence, remains compared.
A worker failure makes the operation unavailable, without a successful
prefix or manufactured per-item verdicts; the completed proposal archive remains
the retry input. A fresh worker for exactly one primary input retains the
ordinary primary proof; an operational failure after runtime observation retains
an implementation-failure non-proof. This cannot convert an existing shared
batch into fresh evidence. Actual shared-batch evidence is not relabelled as
historical one-shot evidence. Original records remain read-only at `verification.closed_object`,
which owns implementation reconstruction and receipt/evidence joining.
One implementation-record builder serves the current object/child/worker
profiles and the retained primary-batch reader. The unused historical
one-shot child producer and its broken standalone test entry are retired;
current batch tests retain its scientific and evidence assertions.

The common worker retains scalar cold specialization and single-input optional
matrix coefficient coordinates and complete splitting-basis proposals,
including exact input binding and retention. These share the existing staging,
worker and proof reader; there is no new public batch-auxiliary API or category
spec field. Generated methods pass the same optional coordinate object through their
ordinary parameter and retained-proof path, independently of a splitting
basis. Intake checks operational bounds; the existing native owner alone
checks field/embedding/image mathematics. No second coordinate decoder or
verifier is introduced. An invalid arithmetic proposal is a nonresult.
Complete F/R coefficient proposals also reach the hexagon owner; an F-only
proposal missing braiding phases retains ordinary joint-field
construction. Every used image and every equation still checks. Native
`Verify` owns the sufficient basis proof and unchanged
generic fallback: full input/C1/rigidity precede it, while F invertibility and
both requested hexagons remain mandatory. A rejected optional basis is not a
category refutation; an unexpected backend failure is not a safe fallback.
Without auxiliary data, the same native owner can prove fusion coherence by
complete tensor factorization. Object labels nominate a decomposition only;
the original full input/C1/rigidity checks, exact Cartesian N/F factorization
and complete factor verification supply the proof. This also proves F
invertibility; all requested R/hexagon checks remain unchanged. Explicit
coefficient/basis inputs keep their existing route. There is no new public
contract, certificate store, constructor replay or orchestration owner; see
the [mathematical boundary](design/multiplicity.md#complete-tensor-product-fusion-proof).
All native execution uses `backends.julia_process`;
persistent reuse is not algorithmic independence.
Independent C6/C7 remain separate. This retirement changes neither attempt
lifetime nor mathematical domains, and it does not make a disposable cold
worker universally cheaper than a warm persistent one.

`identity.spine` owns canonical N, complete unit-preserving tensor bijections
(including its full automorphism group), invertible objects, adjoint structure
and universal grading. Its product-guided integer search checks each newly
determined tensor cell, including all three positions and repeated indices;
callers retain their input validation and output codecs. These do not supply F/R,
physical symmetry actions, or a lattice model.
`identity.lattice` owns exact integer matrices, the full saturated kernel and
canonical HNF. Unit elimination and whole-equation content division preserve
the complete integer solution set. A lifted free-coordinate basis is normalized
once when necessary; a residual with no unit falls back to standard FLINT
row-HNF of `[M | I]`. Independent rank, annihilation, HNF and saturation checks
remain. After HNF independence and exact annihilation establish a rational
rank upper bound, a matching finite-prime rank lower bound closes the rank
proof; otherwise the complete sparse rational Gauss-Jordan check runs. This
is an exact certificate condition, not probabilistic rank or sampled equations.
Rational nullspaces with cleared denominators cannot substitute for the full
integer kernel.

`identity.complete_scalar` keeps full nonzero-support/gauge and relabeling
accounting. Its selected Python domains and independent native checks are
listed in section 6. Within one native exact-N operation, `ScalarIdentity`
reuses saturated integer kernels only for the same character matrix and selected
nonzero support. F and joint F/R have separate tables. Every presentation still
evaluates its own exact coordinates, invariant values and complete orbit
minimum; no identity, validity proof or state survives the operation.
`identity.scalar_quotient` consumes a complete declared
family and its evidence; pair identity, a selected partition and global family
coverage remain separate claims. Every class requires its complete distinct
anchors and spanning evidence. An absent pair edge proves neither distinctness
nor exhaustion.
The claim-scoped native refinement artifact owner calls `ScalarIdentity`
directly and reuses its canonical based-ring context. The obsolete short-ID
spine/edge producers and their identity forwarding module are retired; recorded
KB readers do not need them. `GaugeClasses` retains exact scalar reverse
braiding and arbitrary-precision residual slice-gauge index calculations.
Neither calculation certifies a category, merges it with its reverse, proves
coverage or writes catalogue edges. Complete verification and SP2 identity
still belong to their existing owners; original records are unchanged.
F and joint F/R quotient endpoints check their distinct complete prerequisites,
then share canonical classification, full replay and receipt assembly; sharing execution does not turn
a per-parent partition into global coverage.
Their native graph proposal and edge replay each have one owner in
`GaugeClasses`; F and joint coordinates, character matrices and signatures
remain distinct. Replay reconstructs its algebra and complete action set,
never accepting the proposal graph as proof.
The native scalar quotient driver invokes this complete classify-and-replay
operation once. The redundant standalone `propose` command and second external
replay are retired. Python binds the original C8 premises and retains the exact
claim in its existing evidence format; the claim record alone has no verdict.
Fixed-label gauge classes, all ring automorphisms and every orbit-membership
edge remain explicit. A final canonical identity cannot replace the check that
every automorphism image lies in this supplied family up to gauge. Incomplete
execution produces no quotient proof or nonexistence claim. Original completed
records remain readable without recomputation or current-source locks.

`verification.scalar_coverage` owns F coverage, per-F R coverage and empty-R
claims with different premises. Nonempty coverage directly binds the original
request and complete proposal bundle, exact domain, every positive object
receipt and an embedded or separate untrusted candidate. A negative or
nonterminal object cannot fill the exact positive root count; missing members,
byte-identical aliases and changed parent/profile bindings are refused before
algebra. F and R candidates carry plain scientific fields: the selected domain,
ordered members, parent references and complete witnesses. There is no inner
candidate ID, self-seal or constant authority declaration. The retained-artifact
reference binds bytes; its storage address is not a mathematical identity or
search priority. Their full-atlas/main-slice and fixed-parent hexagon proof
requirements remain distinct. Quotient candidates likewise record premises and
the exact claim; only actual replay supplies the scoped verdict.
The complete-chain qualification has one production-path owner in
`verification.scalar_coverage_integration_test`: atlas, main slice and empty R
use the actual causal proposal/archive boundary. The separate flat drivers and
Julia-only empty fixture are retired; Python supplies the untrusted strict
Vec(S3) associator, and ordinary native verification and empty-locus replay
still check it. The quotient consumer reopens these original C8 premises and the
recorded kernel, without rebuilding a second declaration, rechecking object
validity or repeating coverage. Julia retains the complete ideal, zero-stratum,
atlas and Aut(N)/gauge mathematics; Python owns intake and retained reading.
The internal C8 native driver consumes only the Python owner's validated,
isolated staging directory. It does not maintain another candidate-admission
protocol, authority policy, witness manifest or file-hash pass. Native exact
coordinate loading, distinct-point checks and complete mathematical replay
remain; standalone witness replay still binds its own generators and proof
references. The internal driver is not a public untrusted-input admission API.
`verification.receipt.SuppliedParents` checks supplied positive parents once
for C7 and terminal accounting. It replaces the separate family builder plus
two-map resolver: exact subject bytes, positive closed-object receipts, profile
strength and duplicate rejection remain mandatory. A C7 pair binds only its two
selected positive parents; the finite-member manifest remains for claims that
actually consume the whole set. Its read-only parser does not infer proof
validity or rebuild an execution. Such a supplied family is not an
exhaustive-domain proof.
Empty R still consumes the original zero-return bundle, complete F-parent
execution and untrusted candidate directly; absence of returned R values is
not itself a proof. Terminal accounting reopens every positive or empty premise
and partitions all supplied F parents without starting algebra. The redundant
domain declarations/schemas are retired; original nonempty envelopes use
qualified `6dfc22b6`, and older empty envelopes use `8b73bce6`. Completed
evidence is not rewritten and current-source equality is not a reading premise.
The generic matrix pair/selected
partition and cyclic source-theorem routes keep their different hypotheses.
`identity.complete_scalar` owns complete scalar comparison through its full
SP2 identities, individually or in one ordered batch. Fusion-only batches
require explicit complete N/F with empty R; braided batches retain their
complete F/R kernels. Qualified Python arithmetic and the shared native
fallback preserve every occurrence and reuse native context only for exactly
equal labelled N. Equality compares the complete identities, not just hashes.
The separate scalar pair driver/protocol is retired; historical results use
qualified `dc8e779f`. N-only exclusion remains a based-ring proposition, not a
complete-category result. No completed result is rewritten.
`identity.presentation_pair` owns matrix pair execution. It returns
the original pair, native kernel and runtime evidence with the two selected
subjects and positive receipts. Native drivers run from the caller's immutable
qualified checkout; actual Git source and environment are retained with the
run, not copied into every pair. The redundant generic C7 execution receipt
and per-call implementation/source-copy protocol are retired; qualified
`7d122cf1` can read that historical protocol. Matrix and independent scalar
mathematics remain separate. Complete parent proof closures are still
required; a positive parent label alone is insufficient.
The same Python owner handles saved C7 input bindings and receipt assembly.
`MatrixEquivalencePersistedReplay` retains only exact coordinate reconstruction,
complete witness checking, independent map enumeration and full negative
certificate replay. The existing pair engine first compares exact self-braiding
trace multisets at the braided profile: a count mismatch excludes all gauges
and relabellings, whereas equality leaves the other routes unchanged. Replay
reconstructs that complete necessary invariant without map enumeration or a
new receipt/identity protocol. It needs no ribbon structure and cannot exclude
fusion-only equivalence.
Its conditional kernel does not prove parents or produce a
retained receipt. The existing recorded receipt format and readers remain;
the retired second native receipt protocol uses producing revision `25d79599`.
The method-development `compare_matrix` verb in `search.programs.validate`
connects this owner to two complete presented matrix N/F or N/F/R candidates
in the same run, with the requested profile explicit. It replaces the former
fusion-only entry; there is no second braided-comparison pipeline.
It consumes original proofs and records one caller-budgeted C7 plus
certificate attempt, not another category-result format. Identical complete
subjects need no native call. Original parent roots are referenced, not copied;
only new pair artifacts are retained. `read_matrix_comparison` rejoins them
through the same original proof and pair readers. An optional complete exact
label/basis witness uses the existing dual-basis checker for all F/R equations;
it bypasses exhaustive map enumeration and gauge solving, not any equation or
invertibility premise. After all vertex gauges pass their GL checks, the native
witness owner compares cross-multiplied F/R equations. The path gauges inherit
invertibility by direct sums and tensor products; neither their inverses nor a
second witness checker are needed. Failure is nonterminal; all-map negative
evidence is unchanged. Python owns selection/evidence and Julia owns the existing exact
matrix check. Selected pair facts remain separate from global category
identities, terminal category yield and novelty.
The same worker evidence owner implements `read_matrix_partition`, exposed by
the existing method `feedback` through an explicit candidate-ID/NF-or-NFR
selection. It binds every selected occurrence to its complete original proof,
reads every terminal scoped pair (including redundant attempts), and delegates
all equivalence/separation graph mathematics to `identity.selected_partition`.
One operation shares its original candidate-proof joins; no persistent cache
or current-code lock is introduced. Equal complete subjects supply reflexivity,
and proven paths transport separation. The view reports a complete finite
partition or the next missing pair, without changing experiment outcomes,
global-identity counters or original evidence. Failed and unselected slots
remain in the surrounding method feedback; they do not disappear into the
selected denominator.
Matrix qualification inputs share one test-only
`jl/test_support/MatrixPresentationFixtures.jl` owner for exact F/R gauge
transforms, object-label pullbacks and literal serialization. The hexagon,
candidate-pair, persisted-C7, compatible-unitary and coordinate-intake controls
consume it. It invokes no checker and grants no mathematical authority.
Canonical equations, dual-basis witness checks and independent replayers remain
separate; multiple copies of the same input formula were not independent
assurance. Its per-document literal reuse changes no coordinate denominator.

The matrix owner invokes the existing persisted C7 replayer. It returns the
original pair/result/replay references and bytes, without a second identity or
pair-disposition envelope. Recorded reads check their exact subject, positive
parent, profile and terminal-result joins, never current source or new algebra.
An unrelated supplied parent changes neither the pair nor its retained evidence.
`plan_matrix_partition` checks the entire selected scope and all supplied pair
proofs before calling `identity.selected_partition`. That small owner contains
only finite equivalence-component and separation mathematics; it does not
authenticate category proofs. A distinct proof between any members separates
their components with the full equivalence paths, without another anchor solve
or an invented certificate. All supplied contradictions are checked.
`evidence.cyclic_near_group.selected_source_partition` consumes the original
canonical source-theorem proof for every selected complete normal-form parent.
The verification owner resolves all evidence and requires the actual source/F
binding; a generic positive pentagon proof is insufficient. The identity owner
compares complete tuples under every automorphism of the same finite abelian
group, including the qualified noncyclic domain. It no longer reconstructs
source/F or repeats a metric calculation: the canonical theorem proof already
discharges those premises. The separate native replay/report and double
fresh/read API are retired. These scientific views retain their original
proof dependencies; a view alone is not a portable evidence archive or an
upgrade of saved category identity/physical interpretation.
Generated-method feedback explicitly selects this same source consumer with
`identity_method=near_group_source` for N/F. `search.programs.validate` joins
one proof per distinct complete subject, maps theorem edges back to selected
candidate occurrences and checks every existing terminal C7 relation through
the ordinary reader. It does not add another pair store or comparison
certificate. Default feedback retains the recorded-comparison route; missing
source premises do not launch completion. Identical occurrences, nonresults
and full experiment accounting remain in the existing worker ledger.
The category-v2 registry, identity-envelope and selected-archive protocol is
retired. Existing archives use qualified pre-cut source `4c798992`; completed
data is unchanged. The ordinary SP2 owner and independent C7 remain separate.

The claim-scoped generic completion boundary is `completion.scalar`: exact
N-to-F and parent-bound F-to-R returns, with explicit find-one, global-empty
and full-domain requests. One persistent worker protocol carries every mode;
a disposable call uses it once and closes it. The standalone native result-on-
stdout protocol is retired. Typed unsupported inputs remain distinct from
worker failure; a crash or interruption cannot mint an empty normal return.
The retained session-profile identifier describes transport, not coverage;
the explicit request and independently checked proof fix scientific scope.
the mixed flat proposal adapter and separate persistent campaign owner are
retired, without compatibility facades. Native progress interpretation belongs
to `backends.singular_progress`, also used by the passive display tools.
One passive CLI, `scripts/watch_operational_progress.py`, owns both online
observation and persisted multi-window analysis. They share regular-log prefix
reading, native-stage analysis and display; no separate analyzer or compatibility
launcher remains. File replacement starts a new observation history, never a
scientific resume or a verdict.
Persistent source snapshots use the current component inventory when produced;
recorded snapshots are read by their own components, not today's source paths.
One-object proposal verification belongs to `verification.local_batch`;
covered F and joint F/R quotients belong to `identity.scalar_quotient`,
sharing the existing staged Julia input boundary but retaining their separate
coverage premises. Consumers call these stage owners directly, without a
compatibility facade or private cross-stage helper.
The native `Solve`/`ChildCharts` kernel retains full equations, zero strata,
determinant localization and independent witness replay. Pentagon generation
uses ordered admissible channels without changing its nonzero generator
stream. The proposal driver forwards existing atlas stages to stderr; it does
not assemble a terminal object verdict or project a legacy whole-ring report.
The dependent-R parent check also binds the original completion request's exact
F occurrence and positive receipt. Equal N/F values under another receipt do
not replace that request parent. Direct requests, causal coverage and survivor
identity share this check; standalone child verification without a completion
request retains its explicitly supplied parent. No parent algebra is replayed.
The claim-scoped enumeration consumer comprises `search.scalar_attempt`,
`evidence.scalar_batch` and
`search.bounded_scalar.BoundedCohort`. It preserves
one prelaunch request record, one complete batch, every returned origin, exact F-to-R
causality and every eligible verifier call. Its declared low-rank/R4 cohorts
and atomic occurrence-SP2 accounting are not general
rank coverage. One workflow owns the existing three input selections, complete
ring checkpoints, whole-cohort results and recorded reads. New rings reuse one
persistent proposer/verifier pair; recovered complete producer rings are
freshly verified in that verifier, before the single atomic occurrence-SP2
batch. A plan, one atomic completion record per ring and one final result
replace the separate cohort-v1 and rank-four-resume-v2 envelope graphs.
Conservative resume checks selected producer/control bytes and runtime, not a
clean detached Git commit or unrelated tests/documentation. Completed-result
reads are not resume operations and never check equality with current source.
Occurrence identity uses `search.scalar_attempt.reopen_braided_occurrences`
to reopen each original F/R archive once, check the complete recorded batch
and bind the exact original parent and positive C4/C5 receipts. The existing
`identity.complete_scalar` owner then computes one complete kernel per returned
occurrence, including repeats. Python and native batches return the same kernel
shape. There is no second survivor-specific identity producer or copied N/F/R
envelope. Recorded results retain original archive references and one selected
implementation provenance record; reading validates that recorded provenance,
not equality with current source, and runs no category algebra.
Obsolete protocols use qualified producing revisions; completed DBs stay intact.
An attempt's verification record contains only its original prelaunch-record
reference, complete-batch reference and ordered exact receipts. The reader
checks each receipt's structure, role, route and subject once, then compares
the entire subject list with the reopened batch's complete inventory. There is
no second proposal list, stored selection, role tag or all-verified Boolean.
The cohort derives F-to-R parent references from those receipts and checks
them against the original request; it does not trust a second parent summary.
Fresh and retained paths preserve complete invocation and occurrence accounting.
Obsolete intermediate cohort packaging uses its producing revision or a
one-time complete-value conversion, not a runtime compatibility dispatcher.
The result reader derives all fixed nonclaims and exact result fields; strict compact
reference semantics, physical reads and cross-document joins remain separate.
The complete read carries each surviving occurrence's original F/R bytes from
that same archive opening into identity validation. Fresh and recorded identity
paths share the complete logical N/F/R transport; a same-ring presentation with
different coordinates cannot replace the recorded input merely by reminting
outer identifiers. The recorded envelope is reconstructed against those inputs,
without another archive pass or a current-source lock. This validates input
binding and the stored character lattices, not an independent fresh evaluation
of the kernel's invariant values.
Its L0 source publication and complete canonical-ring read share
`autotqft.search.rings`. The separate canon module is retired. Python checks all
release members, all rank files and every independent based-ring/identity
join; exact reconstruction compares the entire canonical output without
revalidating schemas or identities just generated by the same owner. The
Julia subtree replay remains a separate mathematical obligation for a fresh
enumeration release. Ordinary completed reads do not rerun it or lock old
evidence to today's implementation. No selected-rank shortcut is introduced.
The same Python owner now holds finite plans, complete-subtree persistence,
conservative attempt recovery, replay assembly and the public command.
`RingSearch` is a process-local native partition/subtree worker. The independent
`Enumerate` reference recursion remains; `PrunedRingSearch` owns partial-canonical
search with orbit-affected incremental associativity and full leaf checks. The
superseded partial-canonical/full-scan execution option is retired, with no
alias or current-main compatibility path for its historical attempts.
It retains greedy native threading and ordinary native based-ring checking;
Python independently checks complete leaves and identities. Native workers do
not own files or release decisions. Fresh multi-rank release replay reuses one
operation-local process; it does not become a service or persistent cache.
The Julia campaign/fixture commands and `L0Exhaustion` control owner are
retired, not forwarded. Historical campaign replay uses its producing Git
source; original completed ring DBs remain readable without current-code locks.
New incremental plans do not reopen a historical performance-activation review.
Fresh cross-attempt comparison excludes that old execution annotation while
checking the complete mathematical workload; conservative attempt recovery
still requires the same current producer inputs, source and runtime. Unused
schema sources for retired experiment protocols are recovered with their
producing Git source, not maintained as a second current contract. Original
qualification records and completed databases are unchanged.
The completion contract owns the fixed request fields of the seven existing
direct routes, not a plugin registry. Their producer, individual verifier and
normal-return reader use that definition; causal batches reuse the same freshly
checked request while retaining selected-presentation and exact-parent joins.
The general request language remains extensible, and each execution boundary
still limits its own supported routes.
One scalar-return assembler retains ordinary F/R, full-atlas and global F-empty
outputs with their distinct premises and complete witness/accounting closure.
The causal executor uses that checked result before archive publication;
retained readers independently check their recorded bytes. Shared
assembly neither widens causal resume to F-empty queries nor merges quantifiers.
Normal-return reading checks the recorded request, complete specs, ordered
materializations and witness closure directly. It does not call today's return
assembler or recreate its coverage candidate. The process-local batch handle
stores those checked bytes, without another validation/reminting boundary.
The scalar-batch publisher stores every original artifact before a root-last
canonical list of their references. The original completion-bundle identity
locates that list; there is no second batch identity, graph or profile registry.
Exact reconstruction checks the complete inventory without a second root schema.
Parent-bound R request records retain the original F request record, complete
bundle, selected F reference and positive receipt. The record is durably written
before dispatch; the existing complete-batch archive is the sole return root.
Separate intent/terminal graphs and saved producer-source copies are retired.
The producer remains untrusted; recorded context does not establish process or
scientific authority. Selection is the original proposal row, not another proof
document. The R-count consumer reads solver order from the bundle's occurrences.
Every public attempt use freshly reads its request record and the whole batch,
including unselected siblings, and binds the original request and parent.
Readers never compare this recorded context with current source. Failure before
a complete batch remains nonterminal; a completed empty return is not an
empty-locus proof. Operational progress and worker-exit logs remain verdict-inert.
The direct scalar row-count convention is local to those routes; it does
not constrain generic solvers' internal candidate counts. Reconstructed
completion evidence owns its certificate list, not the caller's declaration.
Within one identity batch, the causal-attempt owner opens every distinct
physical archive completely once, then checks every occurrence against that
state. Repeated occurrences remain separate identity outputs; request,
selection, proposal, receipt and F-to-R joins are not omitted. There is no
persistent cache, and a later call rereads every selected archive, including
unselected sibling bytes.

`evidence.scalar_batch` owns this one scalar-return transaction, using the
shared evidence filesystem primitives. First publication and exact retry each
reconstruct the complete return once, then observe all physical bytes before
and after publishing its reference list. Unequal addresses preserve both
inputs in quarantine; missing or changed members beneath an existing root
cannot be repaired by this operation. Later public reads freshly reconstruct
all original bytes without a current-source lock or cached validation.
The generic closed-artifact graph, profile registry, archive-result envelope
and exclusive schemas/tests are retired. This scalar layout does not replace
historical CR-1 graph semantics or acquire scientific authority. Prior graph
archives remain unchanged and use their producing/qualified Git reader;
current main does not migrate or permanently interpret every old experiment.
Specifically needed older scalar-return packaging is converted once outside the
runtime, checking complete values, order, counts, proofs and consumer joins.
Completed C8/quotient evidence keeps its recorded request/bundle and producing
reader; the old nested completion protocol uses `7d395817`, and the subsequent
self-sealed coverage/quotient candidates use their producing reader through
`4800f3aa`. They are not implicitly rewritten into the current plain data.
A fresh current finite-domain
proof follows the ordinary complete C8/quotient path. The change does not impose
current address generation on completed N/F(/R) category data: their readers
check the original recorded subjects and bytes, without rematerialization.
`identity.domains` owns the one read-only indexed domain table for N/F/R,
scalar identities and refinement artifacts. The generic mutable Python
registry API, separate SP2 lookup and unconsumed metadata interface are
retired, without a compatibility facade. Original domain entries and recorded
artifact bindings remain unchanged; each identity still validates its full
preimage. The table's fixed data binding is checked on opening, not repeated
for every identity, and binds neither current code nor mathematical validity.
The native `CanonicalIdentity` owner likewise loads the bound table once into
immutable tuples. `ScalarIdentity` and `Spine` select
their existing profiles through that value; the separate mutable native
registry and its duplicate test entrypoints are retired. Both recorded domain
tables, every full identity preimage and native mathematical independence
remain. Neither language rechecks an unchanged table for each identity or
uses its data binding as a current-code lock or mathematical proof.

The selected native `ScalarRefinements` consumer composes complete scalar
pivotal/balancing enumeration, independent Smith/count checks, parent-stabilizer
quotient and Drinfeld lineage. It loads `Verify` directly, not the generic
`Solve` owner. `ExactIdeals.solve_character_system` owns untrusted Smith/root
point extraction, shared with the binomial hexagon consumer; each consumer
independently checks the complete labelled solution list in `Verify` before
reporting a solved or empty set. Input decoding is shared, not the independent
completeness algorithm. The character operation also accepts the existing
multiplicity-bearing equations; this does not extend scalar parent identity
or lineage to general matrix categories. `ScalarIdentity` owns the parent-bound
child keys and shares one canonical parent/minimizer calculation across all children
in that operation. The consumer returns full mathematical values directly.
The old `RefinementArtifacts` persistent bundle, dedicated writer/replayer and
extra lineage/completeness envelopes are retired, with original data untouched
and historical replay recoverable at producing Git. This is not a new live
Python controller, storage protocol, product writer or matrix refinement solver.

The retired atlas subject-registry succession, identity-domain overlays and
category-v2 scalar/A1 callback/release protocols no longer keep their 53
exclusive schema definitions on current main. These are obsolete submission
formats, not the current read-only domain tables or exact coordinate schemas.
Original registry/proof/release artifacts remain unchanged; their old protocol
readers and schemas are recoverable together at producing Git revisions.
The 23 generated scalar/A1 release-protocol snapshots also leave the current
tree: callback/profile/runtime bindings, occurrence manifests and layered
replay summaries are historical protocol outputs, not current category inputs.
Their exact original blobs remain recoverable from published `03681352`;
removal does not rewrite current identity-domain data, mathematical fixtures
or completed DBs. Historical replay still needs its producing source, not a
new compatibility reader on main.
Current C6/C7, complete results, coordinate/refinement mathematics and the
maintained scalar/matrix schema contracts retain their existing owners.

Supplied external scalar candidates use the native
`Verify.verify_modular_batch` kernel with at most one process-local proved
fusion parent. Exact labels/unit/N/F equality permits reusing only that lower
rung; every file is parsed and every applicable R/classification predicate is
checked anew. A different presentation starts a fresh fusion proof. Native
stage observations cannot affect results. The automatic corpus exporter,
chunk/retry scheduler, historical-tag compatibility layer and T-only round-trip
report protocol are retired together; their producing Git revision preserves
old experiments. High-precision source recognition, lossless occurrence intake,
exact classification and independent modular-datum comparison remain distinct
owners. Current search candidates use the ordinary local-batch verification
and retention path. No replacement scheduler, serialized proof cache or new
execution framework is introduced.

Physical bytes, complete coordinates, validity and category identity remain
different claims. Historical F/R coordinate-blob experiments and their replay
records are recoverable at the producing Git revision; current independent
C7 records retain the complete `spec@v3` input as `complete_presentation`.
No old DB or scientific result is rewritten to match the new input boundary.

Python `verification.matrix_polynomials` and native `MatrixFusionScheme.jl`
independently reconstruct the full polynomial problem and gauge paths.
Python joins the two supported fusion trees in the original coordinate order;
native construction uses the existing Nemo/FLINT rational polynomial ring.
Neither performs a Gröbner solve. The independent native contraction formulas
and their scalar-specialization comparison against Singular remain distinct.
The dedicated artifact protocol, schema and current-registry lock are retired;
the unchanged A4 fixture supplies mathematical expectations, not an active
artifact-admission contract. No coordinate, equation, inverse, rigidity
localization or independent mathematical check is removed. A reconstruction
result is neither a category nor a quotient or theorem certificate.
Scalar refinement retains its native complete parent checks, independent
Smith/count and stabilizer/lineage predicates, canonical child identities and
complete mathematical replay. The unused Python bundle-schema/structure mirror
is retired, with its semantic negative and canonical-byte controls at the
existing native consumer. It was not an independent category-theory verifier.
A new write builds the fully checked bundle once; a later load freshly replays
the original complete result. Original artifacts and identity domains remain
unchanged, and old structural-only reads use qualified Git source `82494170`.
Historical artifact serializers, grading/writer wrappers and unused
fixed trial launchers do not acquire retention authority merely from age.

External source work uses `source_universe` directly for three
sources, complete occurrence/rank/N windows and source-native assertions.
The current query reads the three original universes directly. The fixed
repository declaration supplies only the 110 AnyonWiki FC assertions absent
from the universe fields, with their actual universe binding. The source owner
derives roles from source-native record kinds and capabilities from checked
invariants. The separate policy implementation and its duplicate membership,
prose/producer checks, policy ID and reference-subject digest are retired;
there is no replacement facade, policy-submission API or self-mirroring schema.
The obsolete union-selection/membership producer's source binding remains
historical evidence, not an import or current-code lock. The shared universe
boundary returns its checked document and decoded artifacts by mapping ID;
both reference preparation and rank-window queries consume those values in
the same operation, without another file read or a persistent cache.
Source generation returns the checked document and encoded comparison bytes in
memory. Only explicit `save_source_universe` persists that extraction; the three
producer self-replay/temp-directory paths are retired. The three independent
source replayers remain and consume the once-decoded comparison values.
`validate_source_inventory` checks the declared occurrence structure without
opening derived artifacts; it does not authenticate extraction. Source-native
interpretation excludes `comparison_mappings` from its returned record and has
no derived-file resolver. Complete source qualification still includes the
source-specific independent replay and original snapshot/semantic evidence;
an envelope check alone is not that qualification.
Unknown ranks, missing N, ambiguity, incomplete mappings and unfavorable
dispositions remain in the denominator. Per-object FP evidence has an
independent native check; complete input is derived once per owning operation,
not repeatedly behind wrappers. Source occurrence, exact parse, datum validity,
category equivalence, reproduction, external error and union/novelty are
different claims. Full external reproduction does not gate trial search.

The pre-genesis own-reference catalog is a fixed historical reference, not the
current complete-category DB or a current positive inventory. Its producer,
independent replay, release wrapper and exclusive controls use qualified source
`d7de406f`; their schemas are not current submission protocols. The original
catalog, source definitions, KB assertions and counterexample evidence remain
unchanged. Current source-blind retained selection belongs to
`search.programs.retained` through `evidence.finite_symmetry`: it freshly checks
complete proof/identity joins, not the old catalog's classifications. Neither
inventory nor scoped identity equality establishes novelty or global coverage.

The AnyonWiki source interpreter returns the original record and snapshot plus
one process-local projection containing its original raw bytes and parsed
values. Ring/property fields use `source_assertion`: True is a source claim,
False is an explicit source nonexistence claim, and None is absence. Neither
Boolean proves the source correct. There is no second field/item graph, shared
item vocabulary, candidate serialization or per-field artifact envelope.
The primary and independent source projections remain distinct;
primary exact multiplication-table parsing has one owner in `db_anyonwiki`.
Source-only intake preserves integer N and raw tokens without float conversion,
duality inference or rational recognition. Numeric candidate construction is a
separate option; source interpretation does not assert mathematical validity.
Each interpreter validates its source universe and semantic/history inputs
once. Source bytes enter its private operation-local cache only after their
original binding passes; each use still checks record/item attachment. Failed
validation is not cached. Independent reconstruction compares the complete returned value,
including raw binary bytes and exact scalar types; Boolean/integer coercion
does not pass, then returns the checked source record ID rather than another
summary envelope. No mutable primary cache escapes through the returned value.
Producer source is not copied into every record or checked against today's
checkout. Historical native-profile and `anyonwiki-source-record@v1` experiments
use their producing revision, including `38cc20a6` for the latter;
original source captures, N/FP artifacts and completed data are not rewritten.
The retired S+h experiment's N/FP intermediate-artifact producer, transport and
exclusive expression kernel use qualified source `1f6bc662` or their producing
revision. Current FP assertions go directly through `anyonwiki_fp_dimensions`
and the separately implemented `anyonwiki_fp_dimensions_independent.jl`:
page/CSV equality, based-ring axioms, exact Perron roots, symbolic source
comparisons and strict decimal intervals remain. No replacement alias envelope
or universal exact S+h source reader is implied.

Complete N-fibre consumers reuse `verification.based_ring.check` for their
common input axioms, with a bijective temporary label transport for the
legacy codec. The primary uses `identity.spine`'s product-guided search; the
independent fixed-order search and its full leaf checks remain separate. The
legacy identity API and canonical-N automorphisms sharing the primary kernel
are not additional independent evidence. Original input labels,
multiplicities, complete mappings and historical result bytes are preserved;
the shared input check is not independent mathematical assurance.

Detailed measured cutovers and retired predecessors belong in
[the contraction report](reports/theory-execution-owner-contraction-2026-09-15.md)
and [the earlier scientific review](reports/fusion-closure-and-single-construction-2026-09-13.md),
not in a second chronological architecture.

## 3. Repository lifecycle

Every executable source has one class in
`scripts/source_lifecycle_inventory.csv`:

- `live-core`: a current scientific or repository owner;
- `claim-scoped`: a named experiment, qualification, mutation or milestone;
- `historical`: a supported frozen replay with no current import; or
- `retire`: a reviewed predecessor awaiting physical removal.

The gate rejects unclassified source and flat live Python owners. Dependency,
initializer, `sys.path` and cross-stage private-call checks cover live
`prototype/autotqft/`; the native include check covers its selected closure.
The obsolete debug dashboard and its validity/index/fixed-coverage reporting
cluster are retired. The actual released L0 reader remains at its mathematical
owner; current retained categories use their evidence owner. The two progress
scripts use the live backend telemetry owner. This cut does not establish
complete enforcement for every operational script. Remaining boundary gaps are not
permission for new live-to-claim dependencies.

Classification is not a reason to retain or delete code. Each physical cut maps
the whole affected responsibility, including dynamic includes, artifacts, gates,
active processes and supported recorded-result reads; qualifies the retained
scientific obligations; and removes the predecessor without a compatibility
wrapper.
Moving, relabelling, copying or compressing source is not physical contraction.
Independent mathematics and required adverse controls remain.

Original databases, completed scientific bytes, dated reports, ADRs and ledger
events keep their evidence boundaries. Producing commits can preserve obsolete
historical execution when no supported current scientific or consumer obligation
needs that code. Current main need not retain every old protocol, reader or
exclusive test; use the [retirement boundary](../PROJECT_CONTINUITY.md#retire-obsolete-experiments-without-perpetual-compatibility).
The already-retired Atlas component/runtime framework's numbered and
current-labelled source declarations and paired schemas are removed as well.
These were source-bound proposal configurations, not current APIs or completed
databases; their original contents remain in Git. This does not remove recorded
evidence embedded in a completed archive, mathematical kernels, independent
checks or the maintained identity-domain and closed-artifact owners.
Completed-result readers check recorded inputs and evidence, not equality with
today's implementation; a non-self-contained historical pair claim used by a
maintained consumer still requires its full exact replay. Hashes do not replace
mathematical checking.

The physical census is in [status](../STATUS.md#current-code-state).
The [P1-R roadmap](ROADMAP.md#p1-r--physical-repository-focus-and-usability)
owns the whole-repository target and unresolved work; neither the first extraction
wave nor documentation contraction closes it. Lean source generation remains
`GENERATED / NOT_CHECKED` without actual separate Lean evidence. Unavailable
historical G5 proof bytes remain unavailable, not silently regenerated authority.

## 4. Proposal lanes and methods

Scientific coordinates and proposal methods are orthogonal:

```text
coordinates: bounded enumeration/coverage | symmetry/structured construction
methods: deterministic | LLM | GAP | literature-informed | human | other
```

Complementary coordinates do not imply equal development priority. Symmetry
plus LLM category proposal and candidate-specific method research for high-rank/
multiplicity inputs drives P1-A; bounded enumeration supports explicit finite
questions and controls. The [roadmap](ROADMAP.md#next-execution-sequence) owns
whole-repository P1-A/P1-R delivery order, not the number of current constructors.

Immutable contracts retain their existing `category` and `symmetry`
coordinate identifiers. Both coordinates produce categories; neither exhausts
the other. Every accepted slot uses the same full materialization, verification,
identity, retention and reopen boundaries. Unsupported, unresolved and exhausted
attempts remain in outcome/cost accounting rather than becoming negatives.

Finite-family and composition verbs record method, ruleset and program for
failed slots as well as emitted candidates. Yield reporting and allocation
share one worker-ledger/manifest occurrence join; candidate-file counts stay
separate from complete recorded attempt counts. Failure occurrences have no
invented candidate artifact or verification. Missing or contradictory ledgers
remain unknown; allocation also requires attributable occurrences and one
comparable run-method label. This is operational accounting, not validity or
novelty evidence, and does not change the policy's emitted-candidate budget.
Available failed-run attempts and costs remain visible; a non-completed or
unreadable selected run cannot disappear from an automatic allocation
comparison. Such a comparison keeps calibration, without blocking research
or revoking complete proofs. A retried candidate's summary follows its current
attempt; prior successes remain in their original validation rows and roots,
not as stale identity/result fields attached to the new attempt.
Every validation request contributes its worker and child CPU, including
retries and nonresults. Allocation retains one final recorded disposition per
candidate; retries do not inflate its terminal denominator. Equal-yield CPU
comparisons use complete validation CPU, not the historical child-process-only
diagnostic. Missing measurements cannot supply a CPU tie-break. The yield
report separately counts all validation requests and their retained positives;
these operational views neither invalidate nor rewrite earlier complete proofs.

Negative feedback is bound to the original verification, not exception prose.
The evidence owner consumes the generic closed-object verifier directly and
checks its complete receipt/kernel join before accepting a bound outcome;
constructor selection belongs to completion, not a second verifier whitelist.
The existing evidence writer retains
that same complete negative or operational execution before returning the
rejection. The worker reports a typed outcome and receipt only after reopening
the fresh attempt's evidence. Method feedback reads the recorded kernel's
first failure without invoking a verifier again; the diagnostic summary is not
an independent proof. Wrong bindings and failed evidence retention remain
nonresults, and a supplied presentation's rejection never proves family
nonexistence. Positive complete-category and identity boundaries are unchanged.
The method program's public `candidate_outcome` function supplies one rule to
feedback and the yield report. Reporting maps its typed
classes to columns without parsing prose, re-verifying or granting a verdict.
Complete positive matrix proofs with unresolved identity have their own outcome
class and report column; they never increase identity-terminal yield. Handoff
uses `evidence.finite_symmetry.inspect_retained_result`
for the exact candidate/profile/proof join, without constructor replay or public
N-derived enrichment. Presented inputs bind their exact supplied spec; full
subcategories check every recorded child coordinate against the selected parent
coordinates, without materializing a replacement category. This establishes
provenance, not parent validity. The same original complete child proof reaches
selected matrix comparisons and downstream handoff. Method reuse is a separate
untrusted-source operation: select authorized source and assumptions, copy
once per receiving run, execute in confinement, verify each output. There is
no method qualification/revocation certificate or source/statement hash graph.
Keep counterexamples in the research history and honor explicit withdrawal.
Report-only methods use the same path without creating categories or verdicts.

The public program bindings share mathematical owners:

| Program | Current executable scope |
|---|---|
| `finite-symmetry` | Twelve registered constructor families below |
| `symmetry` | A1 WZW levels 1–4 and fixed SO(5) odd-metaplectic input |
| `extension` | Pointed quadratic Z/2 × Z/4 |
| `stacking` | Verified retained parents, complete products and embedded subcategories |
| `method-development` | Confined execution and scoped reuse of untrusted generated methods; every complete scalar/matrix N/F or N/F/R output crosses ordinary validation |
| `free-exploration` | Registry-owned view of supported constructors and method-development under one budget; no separate program-draft store |
| `gauging` | Parent-bound A4-in-S4 split C2 relative-center/equivariantization for original cyclic cocycle powers zero and one; complete matrix N/F/R, with projective graded splitting evidence for power one, not arbitrary gauging |
| `rings`, `orbifold` | Unsupported public execution; no fabricated completion |

The optional web `operator` is a separate human operations role, not part of
category exploration. It inventories run roots, prepares tasks with existing
writers and requests approval-panel dispatch to a separate role session.
Its retained-category row derives from one checked public category export;
it does not independently reopen the same evidence before that export.
It has no scientific verification, interpretation or admission authority and
does not own numerical solver lifetime. The category tool union and mounted
skills exclude it; autonomous research does not require its approval path.

The named `symmetry` program is a binding to existing finite-symmetry verbs,
not a second constructor or solver. Its public worker and actual DSH-host
scripted composition are qualified. General root-data/global-form sketches and
arbitrary metaplectic inputs are not silently translated into this window.
Scripted-host qualification does not demonstrate real-model usefulness.
Shared finite-family verbs derive their advertised family enum from the
selected program and actual verb capability. Thus `symmetry` advertises two
families, `extension` one, and finite `parameter_orbits` five. The registry
evaluates that parameter schema at advertisement time; it does not add
constructors or relax the execution-side domain checks.
The shared validation verb requires a nonempty candidate ID before ledger
lookup or any output allocation. Off-stratum proposal rows intentionally
have no ID and remain failed proposals, never implicit validation targets.

The method-development verbs freeze a proposed Python or explicitly granted
Julia method and use `backends.confined` / `backends.julia_process`. A launch-owned
JSON grant selects backends, per-execution time, sampled RSS and per-file output
bytes; tools cannot enlarge it, and later method reuse requires the destination's
own grant. Absent a grant, the Python-only 60-second/2-GiB/1-MiB method defaults
remain. Other research consumers keep their separate diagnostic defaults.
Generated code has copied inputs, installed mathematical libraries and a named
output, not shared-source, DB, credential, network or child-process authority.
Source revisions are experimental versions, not trusted installation. The
same owner lists authorized prior methods and reads one selected source,
helper set, rationale and recorded feedback without execution or proof replay.
`propose_method` can record a prior-run predecessor for an explicitly changed
local source/statement; the successor uses current helpers and its own grant,
not inherited outcomes or authority. No method registry, compatibility layer
or trusted-source update is involved. The
`run_method` / `apply_method` input-file map selects complete presentations by
ID through the existing retained-root reader, or a research report produced in
the current run. One checked read supplies the selected bytes to all slots of
that call. Files are read-only inside confinement; reports remain untrusted,
and no arbitrary host path or larger parameter limit is introduced. Julia
versions carry the existing `SpecIO.jl` / `Exact.jl` codec sources, reused with
the method rather than read through a host-checkout permission. These supply
arithmetic/IO only. Input selections stay in experiment/candidate provenance;
the complete output still requires ordinary verification. The
`search.presented` owner binds complete supplied scalar/matrix N/F or N/F/R
and its method/input provenance without proving it. The generated-method worker
selects the statement's explicit complete N/F or N/F/R profile; the existing
scalar contract and parameter bytes remain supported without a duplicate owner.
Generated-method and explicitly profiled supplied candidates carry their actual
scalar/matrix indexing and fusion/braided requested profile. These untrusted requests do not replace the
complete spec and proof as validity authority. The existing result writer
propagates the selected source mode through completion, origin and retention;
original-result reads use the recorded mode, not a source-blind constant.
Known external construction qualification therefore uses the same chain without
being labelled discovery. No new source-mode schema or completed-DB rewrite is
introduced.
The shared completion and
closed-object path retains a full matrix validity proof; absent qualified
identity it returns an identity-stage nonresult, never
a fabricated SP2 or GL class. Complete coordinate accounting shares the existing
category-contract owner: admissible unique keys plus exact block-dimension
counts avoid a second full expected-coordinate set. Only rejected bounded scalar
outputs build missing/extra examples; successful worker intake validates once
at parameter construction. This is not a coherence proof.
Typed feedback and revision never install generated code in trusted source or
change the tool roster. Authorized reuse copies source, helper kit and statement
once and uses the current confined driver. It accepts deliberate repeated inputs
and verifies every new category; neither old success nor a source fingerprint
admits an output. Original complete category proofs remain independently readable
without rerunning the method. Unresolved identity does not erase complete validity.
Matrix public reads/local lattice consumers work. Selected complete NF/NFR C7
pairs retain complete parent and certificate evidence separately from category
terminals, global identity and novelty. Native generated-method execution
has passed focused complete-proof/reuse controls; formal downstream acceptance
and substantive mathematical case-study usefulness remain separate obligations.
The worker ledger alone owns method history and conclusions. Source versions,
rationales and experiments remain; qualification/revocation certificates,
assembled-program duplicates and mutable method/index mirrors are retired.
Listing reports historical outcomes without reopening proofs; explicit withdrawal
blocks reuse. The [contract audit](reports/theory-contract-redundancy-audit-2026-09-23.md#end-to-end-reduction-follow-through)
records this reduction of the historical ADR 0057 mechanism.

The [case-study policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
governs isolated experimental revisions and selected exact-backend execution
through these same owners. Julia uses a copied project/manifest and read-only
installed package trees with package caches disabled; no new package installation
or arbitrary host execution is granted. Execution outcomes and internal JSON
progress remain diagnostic. Broader source/literature exposure still needs its
own declared study scope; backend access alone does not change the answer firewall.
Research code may propose or test a verifier change but cannot replace trusted
acceptance. Qualified candidate evidence and reviewed source adoption remain
separate. Scalar specializations and genuinely independent mathematics stay;
duplicate execution/evidence implementations should not grow a second matrix
stack.

The twelve finite families are V4 sign bicharacters; pointed quadratic V4,
Z/2 × Z/4 and Z/3 × Z/3; braided TY(V4) and TY((Z/2)^3);
Rep(D_n) for n=3..12; A1 levels 1–4; fixed SO(5); untwisted D(S3) and D(A4);
and the two specified S4-ring tensor constructions. The S4 domain chooses
ordinary representations or coherent three-fermion equivariantization:
the latter changes F, not just R on a fixed Rep(S4) tensor structure. Both
are nonmodular. Ordinary Rep(S4) retains its already computed 24-element group
and five exact modules through the existing optional construction-data owner.
The coherent variant is not mislabeled with that ordinary tensor action.
Neither is general equivariantization or a supplied physical symmetry action;
no S4 injection/metric record is inferred from its projection intertwiners.
Absent historical construction data remains absent.
`completion.finite_symmetry` has one supported constructor table.
`search.pointed_quadratic`, `braided_ty`, `quantum_group` and
`representation` own the relevant exact formulas/parameters.
General mathematical constructors may admit more than the public verified
window; construction alone does not widen verifier, identity or physical profiles.

`completion.representations` owns the common exact monomial Hom solver for
dihedral, dicyclic, A4 and affine representation constructors. It uses checked
generator permutations and phases, with exact charge support where available,
then complete tensor decomposition and the existing F/R construction. The
dense generic Hom equation assembler is retired, not kept behind a fallback.
The independent dense linear-system qualification remains in the existing
multiplicity control. Affine inputs use additive-charge coordinates over
Q(zeta_(p-1)); they intentionally have a new fusion gauge. Other retained
generator gauges and complete outputs are unchanged. No new public family
window, historical-data rewrite or second affine constructor is introduced.
For its projection route, the same owner proves a cyclic covector from exact
generator actions and evaluates each complete tree on that row. Untwisted
graded-double injections use the dual, checked cyclic-vector evaluation;
both share the same tree owner. Full tensor decomposition and intertwining
premises remain checked; twisted associators retain full tree matrices.
Nonsingularity uses exact sparse rank rather
than an unused determinant value. Python owns this qualified exact
construction arithmetic; the independent native category verifier is unchanged.
The [local injectivity argument](design/symmetry-native-proposal-lane.md#finite-group-route)
does not omit category equations or change a fusion basis.

The same module owns one Reynolds seed/basis implementation for ordinary and
coherent group projections and graded-double injections. Checked cyclic row
or column evaluation selects independent seeds and reconstructs each full
intertwiner; noncyclic modules use full averaging. Character/graded Hom counts,
all group and grade equations, complete splitting and the established gauges
remain at their mathematical owners. This is distinct from the generator
route's later tree-evaluation reduction. Full before/after data and independent
matrix-averaging controls qualify the shared Python implementation. The shared
`quantum_double` constructor now uses the same full-multiplicity induction,
Reynolds, F/R and metric owners for the selected S3, A4 and S4 groups. The old
S3-only constructor is retired, preserving its complete raw/normalized data.
The public A4 entry is fixed rank fourteen/multiplicity two, not arbitrary-group
classification. Independent full Hom and F/R reconstruction, ordinary exact
verification and actual local receiving qualify its own scope. No native
verifier shortcut or current-source DB lock is introduced.

The low-level S4 constructor additionally needs a matrix centralizer irrep:
its D8 induction replaces the former scalar-only assumption. S4 irreps are
shared with the existing representation path; every caller checks its own
complete module collection once. Its rank-21/multiplicity-two N/F/R and
measured vector-evaluation reduction have a complete public proof at the
[recorded scope](reports/fusion-closure-and-single-construction-2026-09-13.md#matrix-centralizer-double-and-quotient-gauging-baseline).
No fixed S4 family-menu alias is added. The `gauging` program instead binds
the original complete D(A4) parent and a transposition section. Its parameter
owner is `search.representation`; `completion.representations` checks the
parent coordinates, split action, crossed-module formulas and equivariant
restrictions before the same recoupling owner produces complete N/F/R.
Group/module and lineage data remain construction inputs, not independent
identity, physical or novelty certificates. Independent receiving is separate.

The evidence bridge supplies an available complete matrix splitting basis
from construction data to the existing qualified verifier, without copying
it into the parameter or a second construction envelope. Every basis/F
premise is checked; bad auxiliary premises retain the verifier's ordinary
fallback and never refute a category by themselves. On reopening, the recorded
proof selects whether such auxiliary data was used. Older ordinary proofs
remain ordinary; readers do not reconstruct, reverify or compare source versions.

Its optional `cyclic_cocycle` parameter inflates the stated cyclic cocycle along
S3 -> C2 or A4 -> C3; C2/C3 are small convention controls. One shared path checks
the quotient, cocycle and projective actions, uses weighted inverse actions in
the Reynolds projector, and includes both tensor-action and ambient-associator
changes before materializing every F/R coordinate. Zero retains the original
output. Nonzero projective modules are not exported as ordinary representation
or splitting-certificate data. The existing presented-data verifier and actual
lattice reader consume complete output without a new schema or family menu;
this does not implement general gauging or arbitrary group cohomology.

Parameter orbits use the full declared group, not a sample. They reduce
construction/search redundancy but are not verified category identity;
repeat parameters remain representable. Structural N and exact double-braiding
queries avoid unrelated full-subring work. Embedded subcategory selection
requires full closure and complete restricted N/F/R, followed by verification
and identity. Products retain their complete equation/accounting scope.

A frozen parameter load uses exactly one source: immutable supplied bytes or
a source root. The evidence reader passes the actual captured bytes onward;
a later path replacement cannot substitute another candidate. Current reads do
not reconstruct a saved category, and no persistent checked-input token is used.

LLM interaction has two distinct execution contracts: tool-using scientific DSH
programs and the zero-tool proposal transport in `backends.proposal` (local
development or API). `evidence.agent_run` reads completed proposal-run evidence.
The retired fixed S1 prompt/launcher is not a generic capability.
Credentials and account order remain machine-local. A model response supplies
an untrusted proposal, never validity or a completed category.

The next usefulness study must select a genuinely new supported scientific
question, a strong deterministic comparison, permitted blind information,
complete denominators and whole verification/identity/retention cost.
Previously exposed fixed questions are not rerun to manufacture improvement.
Report complete verified distinct yield, invalid/unsupported/unresolved results,
duplicates and cost; transport acceptance or constructor coverage is not a
model advantage. Current scope and remaining P1-A questions are in the roadmap.

Generic enumeration remains scientifically necessary for declared arbitrary-N
completion, emptiness and finite coverage; direct structured R4 construction
does not replace that route. A new bounded run needs an open named proposition,
complete denominator and mathematical/resource rationale. Closed R4/R5
diagnostics are not restarted by default, and incomplete higher-rank evidence
cannot become unrestricted coverage.

## 5. Trust boundaries

Trust attaches to a proposition and its frozen evidence, not to a language,
agent, package, or actor.

- Proposal engines are untrusted.
- Exact constructors establish completeness of the emitted coordinate set but
  do not establish coherence.
- The canonical verifier establishes only its declared exact predicates.
- The evidence owner invokes identity/equivalence only after exact verification
  of the same frozen subject; the identity kernel declares its transformation
  scope but does not re-prove validity.
- Independent implementations remain separate when their independence is
  evidence.
- Operational telemetry has scientific, execution, resume, and standalone
  authority false.
- Writer, admission, release, and product state require separate reviewed
  boundaries.

Failures remain typed: invalid, incomplete, unsupported, unresolved,
resource-exhausted, and implementation failure are not mathematical
disproofs. A search miss is not a nonexistence certificate.

## 6. Python, Julia, and native backends

Python owns new control, contracts, filesystem behavior, failure semantics and
evidence. A native backend remains for justified exact mathematics, a measured
kernel, independent evidence or a required historical replay. A language change
is qualified on one complete fixed workload and actual consumer before cutover;
solver experiments precede canonical-verifier migration.

| Selected Python domain | Primary exact verification | Complete scalar identity (SP2) |
|---|---|---|
| Rational scalar | Rank ≤9 | Rank ≤8 |
| Selected Q(zeta_16) scalar alphabets | Rank ≤9 | Rank ≤9 single input; ≤8 batch |
| Selected Q(zeta_24) scalar alphabets, including Q(sqrt(-3)) | Rank ≤9 | Rank ≤9 single input; ≤8 batch |
| Selected pointed, nonzero 24th-root coordinates | Rank ≤9 | Rank ≤9 |

These domains are explicit selection rules, not heuristic fallback acceptance.
The sixteenth-root selection admits canonical quadratic square classes
-1, 2 and -2, plus the complete roots of Phi_8 and Phi_16. The twenty-fourth
domain admits the quadratic classes -6, -3, -2, -1, 2, 3, 6 and selected even
quartics whose roots have real and imaginary parts in rational multiples of
1, sqrt(2), sqrt(3) or sqrt(6). Exact integer square-class tests establish
membership in Q(sqrt(2),sqrt(3),i), of degree eight. Every literal and root index
still passes canonical decoding. The selector intersects domains over the
whole alphabet: Phi_16 mixed with sqrt(3), for example, remains native.
These are sufficient selectors, not general field-membership algorithms.
SP2 serializes reduced number-field coordinates directly, without expanding
and rediscovering their minimal polynomials. Complete coherence, zero-support
and gauge-lattice checks remain unchanged. The normalized D(S3) public consumer
qualifies this arithmetic through full native/independent comparisons and
actual retained-category/lattice reads, not just a construction microbenchmark.
The complete TY(E3) comparison selects Python field arithmetic for verification
and single-input SP2, but keeps grouped rank-nine identity native: amortized
native startup is faster than separate Python identities over the full sixteen
parameter-orbit representatives. This dispatch distinction changes neither
the scientific workload nor the resulting identity.
Unselected scalar/matrix domains and explicit interruptible identity budgets
retain native execution. Rank-nine Rep(D12) Python identity remains unselected
after a slower measured complete path. Selected complete S3-double SP2 uses
Python. Shared FLINT arithmetic alone does not establish independent algorithms.

The scalar verifier accounts for unit-external pentagons and hexagons by
strict-unit reduction after complete based-ring and explicit unit-coordinate
checks. Each such equation is a formal identity in the remaining arbitrary
F/R coefficients, not an omitted sample. All nonunit equations, associator
invertibility and duality-bubble conditions remain in the exact kernel.

Native `Verify`/`ClosedScalar`, scalar/matrix drivers and `SpecIO` retain
their exact predicate/codec responsibilities. Atlas F/R C6 and independent C7
remain separate implementations. Runtime observations record the backend
actually used: a selected Python path need not launch Julia. Fresh native
execution checks its configured runtime; historical reads check their recorded
runtime evidence, not today's pin.

`verification/environment.py` owns the source-blind process environment for
object, dependent, coverage, quotient and pair checks. Both inherited and
explicitly supplied environments remove external-source, prior-product and
candidate-search controls; runtime selection, operational controls and stderr
diagnostics remain available. This is a direct execution rule, not a global
boundary registry, source-token inventory or an admission gate. Changes to a
kernel's actual environment inputs need affected behavioral checks.

The single/persistent local-verification, scalar F/R coverage and scalar
global-quotient workers report their own native environment once. Python
validates that observation before accepting a result or submitting a campaign
request, then binds the existing scoped runtime record. These paths need no
separate preflight Julia probe or runtime-input round trip. Missing or
inconsistent observations are execution nonresults, never category refutations;
historical readers and the independent scopes' runtime observations retain
their original contracts.
The canonical matrix hexagon contracts supported channel indices directly,
without constructing dense block-diagonal braiding maps. Both orientations use
one formula, with reversed arguments for inverse braiding. A right-hand row
prefix is reused across that row's columns and then discarded. Complete F
and its unit convention come from the checked fusion parent; exact N
commutativity fixes the intermediate dimensions. Unit R values, every nonunit
entry, invertibility, both hexagons and their full progress denominator remain
mandatory. The scalar specialization and independent C6 algorithm are separate.
The independent C6 batch driver owns input/parent/result accounting, not a
second hexagon implementation. It uses the same independent F reconstruction
and R predicates as standalone replay, retaining every occurrence and checking
complete N/F equality before reusing a proved parent. One invocation reuses
its parsed exact values; no state survives the call. Its matrix-block and
equation-entry progress reports actual checked work and failures. Ordinary
verification remains a separate implementation; public scalar scope and
recorded result formats do not change.
One native batch owner handles parent-bound R children, even for a single item;
there is no separate native child CLI or loader. The Python exact child kernel
remains in the same Python owner. Both consume a proved parent's complete N/F
without rerunning fusion verification. Old standalone receipts retain their
recorded topology, while fresh native receipts record the actual batch route.

Matrix C4 chooses exact coefficient-field arithmetic for a large associator
block, a large total pentagon workload, or explicitly supplied coordinates.
The sparse exact equation count is computed once and reused for progress;
one million predicates is a cost-selection heuristic, not an admissibility,
verification or resource cutoff. Faithful embeddings, every original value
and required conjugate are checked before field arithmetic decides equations.
The shared `CoefficientHome` constructor checks its field embedding and carries
the exact local image map, not a validity flag. Coordinates remain untrusted.
Decoding checks each field before constructing its successor; source and
matrix consumers use the unchanged home map to check every actual image.
A matrix-side change of field presentation requires a new embedding proof.
No tower proof repeats merely because the same home reaches another consumer;
the map is not serialized or accepted from a proposal. Fresh encoded inputs
still construct and check their own home.
The same complete equation loops run in QQBar or the checked field; isometry
certificates retain exact determinant fallback. This covers many small F
blocks as well as a single large block, without another producer-specific
verification path. The selected A4-double full-path comparison and ordinary
consumer qualification are recorded in the execution-owner report.

`Solve`, `Presolve`, `Toric` and `Witness` retain full exact ideals,
unit/nonzero localization, reversible elimination and completeness certificates.
`Witness` checks the ordinary-polynomial coefficient/exponent domain at intake;
only independently checked unit-backed traces admit Laurent exponents.
`SparsePolys` shares the finite leading-ideal box but separates exact interval
counting from full quotient-basis enumeration. Trace-form point counts still
use the complete basis and exact field arithmetic; a scheme count is not a
geometric-point or category count.
A hidden stratum cap, clipped equation set, finite sample or numeric fit is not
a valid optimization. `GaugeClasses` constructs genuine complete family
quotients. Its F-only and joint F/R paths share the exact support-restricted
integer-kernel monomial and classification loops. One operation reuses ordered
nonzero exponent terms; no support stratum, invariant or orbit is discarded.
Their character matrices and R sign convention remain distinct, as do the
independent identity/verification implementations. Both the scalar quotient
proposer and C7 replay thread its existing internal callbacks. The proposal
process emits verdict-inert reconstruction,
kernel/signature, automorphism and orbit-generation/replay phases; its Python
caller preserves stderr. Observer failure leaves complete results unchanged.
The existing C8 and R-count drivers forward witness callbacks through atlas
leaves, full-ideal replay and hexagon replay. Trace-form arithmetic translates
its emitter callback into the witness callback at that boundary. Exact finite
relation counts and arithmetic phases remain diagnostics; rank/kernel/Smith
calls with entry/return events do not acquire an internal percentage.

Cuntz/cyclic and noncyclic near-group work preserves source conditions, every
required conjugate/value, faithful coefficient embeddings and complete exact F.
The constructor now evaluates the eight normal-gauge tensor-word formulas
after complete source validation and the positive-dimension check. It emits
the entire N-determined F domain, including zeros. Exact phase grouping and
same-call amplitude products replace general Cuntz word multiplication,
operator/context replay and paired coefficient transport. Their implementation
and exclusive controls are retired, not retained as a second compiler. The
independent ordinary matrix verifier, source-equation arithmetic and public
evidence/identity consumers remain; formula generation grants no validity.
Relative-field/sector/LLL reductions must be checked exactly. A sufficient
isometry certificate can avoid a determinant calculation; unsupported
isometry input retains the exact fallback, not acceptance. The cyclic
Corollary-5 source-orbit theorem is not general matrix GL or physical TQFT
equivalence. Z13/Z14/Z15 source reductions retain complete certificates;
a reduction alone is not a complete category. The selected Z17 input now has
a [qualified complete source-theorem N/F proof](reports/source-question-admission-audit-2026-09-11.md#source-theorem-coherence-qualification).
The existing closed-object verifier accepts the exact source as an explicit
optional input. It shares complete matrix domain/unit/rigidity checks with the
direct route, checks every source premise, and binds all supplied normal-gauge
F coordinates. Complete binary-basis coherence then proves invertibility and
all pentagons. Construction and complete-input proof share one exact
normal-gauge formula stream. The proof uses its checked source coordinates
and existing local embedding checker, retaining exact QQBar multiplication
for factors absent from that checked set; it no longer materializes a second
expected F table. Every actual supplied value is still compared. Actual source
bytes and the complete subject use the ordinary
receipt and retained reader, not another proof protocol. Invalid source or a
different gauge returns a nonresult without a generic fallback. Requested R
keeps its ordinary complete checks; no identity or physical claim follows.
Generated methods pass the same optional source through presented intake,
validation, retention and feedback under their existing execution grants.
Formal independent receiving remains separate from sender qualification.

Ordinary/twisted representation constructors and independent classification
replays remain mathematical capabilities; retired fixed A4/GAP/finite trial
writers are not required to invoke them. GAP character/ring evidence does not
verify F/R. Adoption of a general finite-group backend requires its own complete
consumer study, not another language-branded fixed demonstration.
The Rep(A4)-ring theorem certificate is checked by its independent native
replayer, with both exact parents, theorem premises and exactly-once accounting.
Python supplies the one-fault consumer test and exposes native progress; it no
longer duplicates the declaration predicate or pins a stdout hash. The original
proposal artifact and schema remain; this is not a general matrix-GL quotient.
The native matrix verifier first checks N, all supplied unit entries, complete
F support and rigidity. Its unit-containing pentagon paths then collapse to the
same F coefficient by Kronecker identities, including multiplicity indices.
These predicates remain in the full traversal/count and are reported as
`strict_unit_identities`; nonunit equations still receive exact contraction.
The independent Python polynomial compiler checks this reduction with free
nonunit F coordinates, not only on previously successful categories.

Approximate physical numerical work belongs to the numerical-methods owner
and uses the separate binary64/complex128 policy. Exact algebra remains exact.
The current development budget is approximately 32 GB with time complexity
prioritized within safe aggregate headroom; 8 GiB is only a toy-machine
preference. Prior measured wall time follows a stage across wrapper renames.

## 7. Long computation, progress, and resume

Known-long work uses a frozen safe source and fresh external output root.
Main remains the primary development worktree; independent development owners
use isolation when needed. Local computation itself runs in visible `tmux`,
with one passive watcher per task. Batch numerical work follows the
[compute-side lifetime boundary](design/numerical-input.md#execution-lifetime-and-backend-choice).
Neither an agent heartbeat nor an observation connection owns a job's right
to continue. `tmux` does not protect against host shutdown.

Observation belongs inside the long phase: paired entry/return/failure events,
finite completed/total counts, or phase/basis/queue/degree/native movement when
total work is unknown. Reporting is task-relative and backs off appropriately;
no percentage or ETA is invented. Qualify a changed observation path using a
small representative input and failure before a known-long launch. An hour
without internal movement triggers investigation, not an automatic kill.

Counted Cuntz stages own their pacing; the shared stderr encoder must not
throttle them a second time. A paced callback still requires the kernel to
reach it. Cyclic exact validation announces each bounded x block and its finite
residual denominator before potentially long algebraic arithmetic.

One native scalar completion worker supports ordinary F/R, atlas, main-slice
and global-empty queries. The Python owner passes the mode and its private
input path; the worker returns one complete exact JSON document on stdout.
There is no command envelope, result-file/marker handshake or close message:
EOF ends the private stream. Mathematical witnesses still use the request's
fresh output directory and retain their ordinary independent replay.
Diagnostics and typed progress use stderr. Its finally block
flushes C stdio while diagnostic redirection is still active, including errors.
Before requests, the driver unwraps Julia's stderr context, drains queued Julia
writes and sets a pipe endpoint to blocking through libuv. This prevents the
reproduced native C short write without adding a spool or retry framework;
the caller must drain the diagnostic pipe. Regular-file diagnostics keep their
existing behavior. The Python owner drains the regular worker log into the
existing progress observer; disposable calls forward it to stderr, and archived
attempts retain their request progress. Observer failure has no scientific
effect. An opaque native call with only entry/return
events still does not expose its internal completion percentage.

Python owns process lifetime, one exact response reader and optional exit
diagnostics beside raw stderr. Observation failure cannot fabricate a response,
mask a process failure or mint a negative result. There is no diagnostic
authority envelope or generic durable supervisor. Optional native-tail parsing
and typed observation construction share this failure boundary: either may
fail without losing the raw progress tail or aborting the scientific request.
Diagnostic buffering is bounded; complete scientific returns are not clipped
to that display bound. The receiving owner validates each returned category
batch before retention, separately from the untrusted worker's mathematics.

Resume reuses only a whole independently validated/reopened unit under identical
scientific inputs, source/runtime/rules and denominator. Partial Singular bases,
Newton iterations, compiler or verifier state are not reusable units.
Completed results/databases are outside attempt-resume policy. Independently
closed candidate outcomes may be campaign inputs without creating a generic
batch persistence framework. See [operating guidance](INSTALL_AND_OPERATE.md).

## 8. Evidence and publication

Artifacts are immutable exact bytes with content references. A retained result
is published root-last:

1. write to a fresh staging directory;
2. validate every source, completion, verifier, and identity binding;
3. write the result last;
4. flush and atomically rename the root; and
5. reopen the public root through the same validation boundary.

Attempt resume never mutates a completed result. New evidence that invalidates
old code or data creates a successor claim; released historical bytes remain
read-only and explicitly scoped.

## 9. Validation architecture

Ordinary development runs G0/G1 only. `scripts/prepush_suites.sh` owns the
executable sequence, including the native Julia aggregate; there is no second
command inventory or literal wrapper-source mirror. The native push hook
enforces clean final-tip binding and propagates test failures. Layer selection
follows the [governance contract](REPOSITORY_GOVERNANCE.md#gate-applicability-contract).
Named G2--G6 work is selected by the proposition being changed or released,
never inferred from a path heuristic.
G5 has no universal command: a named milestone declares and runs its own exact
current evidence closure.

The ordinary gate retains one inexpensive complete scientific vertical plus
repository/kernel invariants. Heavy real computations run separately from a
frozen snapshot. A long test known from prior evidence must not be launched in
the main development worktree.

## 10. Realization, product, and knowledge boundaries

Realization consumes completed theory results through reviewed public
boundaries. The live owners above separate physical interpretation, model
definition, proposal, numerical planning/execution and frozen comparison.
Each interpretation and numerical method retains its qualified domain;
the independent examples and qualification controls remain claim-scoped.
Further capabilities are confirmed incrementally against concrete cases under
[ADR 0055](decisions/0055-category-to-lattice-research-and-incremental-ed-design.md).
Private theory helpers and mutable files in another worktree are outside that
consumer boundary. A suitable fixed category can support a study while theory
development continues; no whole-catalogue completion gate applies.

The knowledge base, external-source comparison, and product
planes are not on the immediate rapid-search critical path.
They consume only appropriately verified scientific
objects and preserve claim provenance, conflicts, invalidation, and release
scope. Current theory success does not activate public writer or product
state. No current-view or product-writer implementation is selected in the
current architecture. The unused fixed own-canon product-intake generator and
its exclusive test are also retired. Actual canon readers and enumeration
proofs remain, with no replacement product launcher. A later human-reviewed
product increment starts from the live retained-result boundary and implements
only its approved scope; it does not inherit a historical causal-package writer
or fixed intake contract by compatibility.

## 11. Architectural invariants

1. One current public owner per live stage.
2. No flat production owner, predecessor chain, or compatibility wrapper in
   the active graph.
3. No live cross-stage private call or `sys.path` mutation.
4. Complete exact data precedes a positive retained category claim.
5. Proposal method never becomes validity authority.
6. Verifier, identity, equivalence, novelty, admission, release, and product
   scopes remain distinct.
7. Historical evidence and completed databases are not rewritten.
8. Heavy computation remains isolated and observable without blocking
   development.
9. Performance changes require fixed scientific differentials.
10. Documentation must name the same current owners and priorities as code.
11. Claim-scoped code remains only for a named active proposition or selected
    independent evidence role; Git history and immutable artifacts, rather
    than duplicate current source, preserve completed obsolete experiments.
12. Repository usability is part of correctness: current science has direct
    documented entrypoints, and ordinary code search and validation are not
    dominated by inactive chronological implementations.

See [ADR 0053](decisions/0053-scientific-mainline-repository-contraction.md)
for the contraction completion conditions.
