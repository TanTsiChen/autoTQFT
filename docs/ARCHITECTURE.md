# Software architecture

[autoTQFT](../README.md) · [Contents](README.md) · [Development](DEVELOPMENT.md)

<a id="current-architecture"></a>


The [system overview](SYSTEM_OVERVIEW.md#logical-flow) follows a study from its
inputs to the results. This guide maps each scientific responsibility to the
code that implements it. For individual files and tests, see the
[technical specifications](development/specifications.md). [Project status](../STATUS.md)
records the capabilities demonstrated so far.

<p align="center">
  <a href="assets/software.svg"><img src="assets/software.svg" width="723" alt="Agent sessions and scripts use Python operations backed by Julia, SLEPc and TeNPy."></a>
</p>

| Task and code | Design |
| :--- | :--- |
| **Construct or verify a category**<br>[Search](../prototype/autotqft/search/), [completion](../prototype/autotqft/completion/) and [verification](../prototype/autotqft/verification/) | [Theory package](#theory-package-boundary) |
| **Reopen a proof or interpret a braiding**<br>[Evidence](../prototype/autotqft/evidence/) and [qualification](../prototype/autotqft/verification/qualification.py) | [Physical interpretation](#physical-interpretation-and-observations) |
| **Specify a model and prepare a study**<br>[Lattice](../prototype/autotqft/lattice/) and [realization](../prototype/autotqft/realization/) | [Handoffs](#full-chain-and-numerical-owners) |
| **Solve and measure a finite system**<br>[Numerical operations](../prototype/autotqft/numerical/README.md) | [Numerical methods](design/first-round-numerical-protocol.md) |
| **Run a command or an agent**<br>[Execution](../prototype/autotqft/execution/README.md) and [DeepSeek Harness integration](../integrations/dsh/README.md) | [Execution and recovery](#7-long-computation-progress-and-resume) |

<details>
<summary><strong>Contents</strong></summary>

- [1. Scientific vertical](#1-scientific-vertical)
  - [Research systems and reusable tools](#research-systems-and-reusable-tools)
  - [Theory package boundary](#theory-package-boundary)
  - [Research products and maintained tools](#research-products-and-maintained-tools)
- [2. Live owners](#2-live-owners)
  - [One complete category through the actual owners](#one-complete-category-through-the-actual-owners)
  - [Mathematical verification and identity](#mathematical-verification-and-identity)
  - [Structured construction and composition](#structured-construction-and-composition)
  - [Bounded completion, coverage and independent evidence](#bounded-completion-coverage-and-independent-evidence)
  - [External/reference work and shared evidence utilities](#externalreference-work-and-shared-evidence-utilities)
  - [Full-chain and numerical owners](#full-chain-and-numerical-owners)
- [3. Repository lifecycle](#3-repository-lifecycle)
- [4. Proposal lanes and methods](#4-proposal-lanes-and-methods)
- [5. Trust boundaries](#5-trust-boundaries)
- [6. Python, Julia, and native backends](#6-python-julia-and-native-backends)
- [7. Long computation, progress, and resume](#7-long-computation-progress-and-resume)
- [8. Evidence and publication](#8-evidence-and-publication)
- [9. Validation architecture](#9-validation-architecture)
- [10. Realization, product, and knowledge boundaries](#10-realization-product-and-knowledge-boundaries)
- [11. Architectural invariants](#11-architectural-invariants)

</details>

<details>
<summary><strong>1. Scientific vertical</strong></summary>

## 1. Scientific vertical

<details>
<summary><strong>Research systems and reusable tools</strong></summary>

### Research systems and reusable tools

The three research systems exchange results through explicit inputs.

- **Category and TQFT research** develops constructions and checks exact
  mathematical claims. An optional interpretation step derives the
  supported physical predictions for a specified theory.
- **Lattice research** proposes microscopic models and investigates
  mechanisms. Its comparison role assesses the numerical report against
  the target and alternatives. Both reports inform subsequent proposals.
- **Numerical research** selects calculations and measures finite systems
  from a Hamiltonian and its physical constraints. The numerical assessment
  includes the interpretation, uncertainties and finite-size limitations.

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

Theory [P1-R rebuilds research-supporting structure](../PROJECT_CONTINUITY.md#p1-r-supports-scientific-research)
on the agreed line, completing scientific preservation and architectural
replacement together. Required science and use cases select its structure;
the old module list is not a migration checklist. The development session and
runtime research agents use the scientific owners below; needed abstractions
remain valid even when they add code. Research tests this framework; contributed
campaigns do not automatically become additional architecture layers. Adopt
useful mathematics or tools into the appropriate owner after qualification, while retaining
independent results separately. This is not a change of research mode or
responsibility.

</details>

<details>
<summary><strong>Theory package boundary</strong></summary>

### Theory package boundary

Theory is a **programmable category/TQFT research package backed by qualified
exact mathematics**. Deterministic acceptance does not prescribe a practical
construction or completion strategy. Agents and researchers may choose
ansatze, gauges, decompositions, algorithms and experiments, inspect failures
and revise methods. Their reasoning and experimental programs have no authority
to approve their own results. The package serves both that research loop and
direct mathematical calls from other consumers; a full-chain verification
request must not conceptually require a category-search campaign.

The trusted core is scientific acceptance, not a prescribed search algorithm.
Construction/completion and enumeration remain useful replaceable tools; their
reconstruction connects them to shared mathematics and products, not to a
mandatory research sequence. A verifier improvement is possible after its
affected predicates and premises are qualified; experimental self-checks do
not install a new trusted proof route.

Research freedom and interface restraint are complementary. Tools exchange the
mathematical inputs needed for their operation, not a compulsory route, producer
ledger or host session. Present task-relevant tools and sufficient failure
diagnostics; make further capabilities discoverable/readable on demand rather
than exposing every internal function or loading all history. Historical
records can inform, contradict or inspire a new method without becoming an
execution prerequisite. Complete-category publication requires qualified
verification; a conjecture, mathematical structure, conditional theorem or
experimental algorithm instead retains its own statement, premises and evidence.
Neither independent research output nor improved model capability requires a
new registered family, permanent module or research controller.

This is a reusable domain package, not the owner of every calculation mentioning
categories. Lattice construction and its analytical checking, target selection,
observation comparison and feedback remain full-chain research/consumer work;
numerical operations and empirical assessment remain numerical-owned. The
[theory implementation boundary](design/theory-development-execution-plan.md#implementation-and-receiving-ownership)
preserves the already assigned F-R2 mathematical producer without absorbing its
consumers. A public call or scientific co-review does not transfer the caller's
research question, implementation or controller to theory.

The reconstruction target separates four responsibilities, not four new
frameworks or a decided directory layout:

- **Mathematical data:** exact N/F(/R), supported coefficient fields, units,
  multiplicity coordinates, bases and gauge conventions, together with the
  inputs and witnesses required for a particular operation. Preserve these
  meanings when choosing or replacing their representation; a research-run
  envelope is not part of the mathematical object.
- **Mathematical operations:** construction, necessary completion, verification,
  supported derived structures and scoped comparison. Preserve qualified
  kernels and independent controls; do not couple mathematical validity to a
  particular research host, constructor catalogue or experiment history.
- **Research execution:** authorized method execution, intermediate
  results, failures and revision. A method may study a structure or produce a
  partial result without manufacturing a category candidate. New trusted
  algorithms require their own mathematical and implementation qualification.
- **Scientific products:** complete category data with proof and claim scope,
  and separately attributed research findings and method source with assumptions
  and supporting evidence. Preservation, scientific qualification and adoption
  into maintained tools are different decisions. Conjectures, derivations,
  exact certificates and numerical observations retain their evidence types.

Direct callers and research methods use the same mathematical operations and
product readers. Research execution adds authorized experiments, feedback and
revision; it does not own a second representation, verifier or DB. A direct
operation can use the native runtime and retain its evidence without requiring
a proposal campaign. Neither entry mode imposes a universal completion solver
or a fixed constructor-only research strategy.

Category DBs are scientific products independent of the active run that
generated them. Findings and methods are distinct products under the
[preservation and adoption boundary](#research-products-and-maintained-tools),
not automatic additions to the trusted core. These products do not activate the
future DB/writer, require a common memory service or promise generic category
reconstruction from numerical observations.

These boundaries are implemented in the independently reviewed and merged
theory reconstruction (#157), with the optional pointed fermionic interpretation
separately merged in #158. The [unit closeout](reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08)
records actual consumers and exclusions. The
[semantic reconstruction contract](design/theory-development-execution-plan.md#semantic-reconstruction-acceptance)
defines behavior and exclusion evidence without prescribing another package
layout, common runtime or wholesale rewrite of qualified mathematics.
Current owners below describe the maintained implementation, not a new migration
checklist. The [construction procedure](design/theory-development-execution-plan.md#construction-procedure-for-the-successor)
qualified the direct mathematical/product path and its actual research callers.
Further changes need a concrete gap; completing this theory unit does not settle
other owners' architecture or the joint repository structural/scale decision.
Ownership includes parsed/typed representations and their lifetimes, not only
module imports. Necessary exact checks and original evidence do not justify
retaining unused expanded data at every boundary. The
[complete-verifier qualification](design/theory-development-execution-plan.md#complete-verifier-path-qualification)
checks those responsibilities through actual callers; it does not prescribe
a new storage protocol, public interface or language-wide replacement.
Reusable algorithms do not carry an
automatic right to their old loader, environment policy, snapshot manifest or
execution wrapper. Necessary evidence/runtime mechanisms still belong to the
operations that use them. Isolation during development is not permanent
maintenance of two frameworks; exact APIs and file moves are not predetermined.
This does not introduce a new runtime layer, permission or data migration. The
[minimum mainline scope and concrete cutover](design/theory-development-execution-plan.md#minimum-mainline-scope)
separate scientific guarantees from replaceable protocols. Mathematical
operations and category products must not depend on research hosts, campaign
accounting or downstream consumers. Hosts and consumers call these owners,
not the reverse. Existing operation tests alone do not establish that cutover.

The current independent slice separates the actual calls: `verification.category.verify`
returns mathematical checks (NF, NFR, or conditional R-on-NF);
`backends.category_execution.verify_record` executes from its recorded source
and supplies the complete parent-proof join; `evidence.category_record` owns
publication and cold reading. These are responsibilities within the existing
line, not another research harness. Record construction is not a prerequisite
for direct mathematics, and retention does not repeat verification. Source bytes
are opaque execution evidence; they are not subject to mathematical-string
normalization. Input and kernel-result decoding preserves supplied strings while
rejecting duplicate keys and inexact mathematical numbers. Record text uses
ordinary JSON escaping, not the canonical-identity codec: diagnostics and runtime
metadata are not mathematical coordinates. Evidence still binds the original
subject, witnesses, sources and checks; labels are never silently normalized.
The shared Python/Julia exact JSON codecs likewise preserve every valid Unicode
string: deterministic key ordering/escaping does not impose NFC. Previously
admitted canonical bytes and identities stay unchanged. Ordinary research
parameters, construction annotations and diagnostics may contain finite floats;
N/F/R coefficients and derived exact TQFT predictions may not. Mathematical
owners check their selected fields, not an entire metadata envelope. Original
record and source-tree path conventions remain storage concerns, not category
validity conditions. In particular, opaque failure diagnostics retain original
escaped characters; a canonical UTF-8 string validator must not discard them.
Scalar completion likewise accepts ordinary exact JSON, including whitespace
and Unicode escapes, while its input references still bind the supplied bytes.
Both prepared N-to-F and F-to-R requests take mathematical input alone. R
completion requires complete scalar N/F coordinates, not a positive verifier
receipt. Its return and cold-archive readers use the shared same-gauge F view,
not literal equality of optional unit entries. Ordinary completion and return
reading do not load old proof or coverage owners. The optional attempt caller
keeps original-parent provenance separately; dependent verification checks the
positive proof, and C8 checks it as a coverage premise. A solver return confers
none of these claims. Archived attempts now call the independent batch verifier;
their occurrence provenance stays outside the mathematical operation.
The [current correction](reports/theory-p1r-owner-handoff-2026-09-30.md#verification-execution-and-retention-boundaries--2026-10-05)
does not by itself switch actual research/public callers or qualify all high-rank routes.
The subsequent structured CLI/public-product cutover now uses this execution
and `CATEGORY.json` directly. The public reader exposes original member roles
and bytes; task assembly no longer guesses them from a receipt schema. A compact
view summarizes scope/outcome and references the original complete record rather
than embedding its source bundle in every category view. Original receipt/compact
archives load their old reader only when that format is actually selected.
Subsequent caller cutovers connect research Worker validation, optional identity
and matrix comparison, the raw-input CLI and known-reference writer to this
same independent proof. The old `closed_object` CLI is removed. Optional scalar
attempts and finite cohorts also use `CategoryVerificationSession` and original
category records; they do not define the research entry or acceptance rules.
The unused legacy proposal-route dispatcher is removed: the search caller owns
proposal occurrences, while the verifier takes complete mathematical input and
an explicit scope. Current mathematical controls exercise that operation;
retained-product tests separately exercise evidence ownership. Current family
and public task/Worker controls consume the original category record. Only
explicit original-format test classes read captured compact-archive bytes.
There is no permanent fixture producer or fresh-record-to-old-receipt adapter.
The old object/batch executor and its dedicated native dispatcher are removed;
`verification.closed_object` only reads the original proofs. Current process
reuse belongs to the independent execution adapter; every F/R still crosses
complete mathematical checking.
Fresh matrix comparison takes exact input data and optional witnesses; its
consumer joins already checked category products. The old pair executor, native
parent-receipt dispatcher and unused supplied-family wrapper are removed.
Original pair/result/replay reads retain their own evidence checks without
algebra, current-source equality or conversion of new records to old receipts.
The native mathematical operation owns fusion/braiding stage outcomes, including
caught failures; its transport does not reconstruct the stage from an exception.
The execution adapter preserves selected source independently of success, without
inventing runtime observations or proofs after an abnormal exit. Default Python
zero decisions use SymPy; the optional Sage primitive requires explicit selection.
Optional matrix splitting bases and exact coefficient coordinates pass through
this same operation and frozen execution, not an old batch/receipt adapter.
The near-group sufficient theorem now follows that boundary too. Its auxiliary
input contains only finite-product group factors, the pairing and exact a/b/c;
the selected theorem derives positive dimension and multiplicity. The shared
`NearGroupSource` mathematical owner checks source equations and faithful
coefficient images; `Verify` binds every supplied N/F coordinate. The new route
loads neither the old invariant-artifact reader nor branch-search/completion
code. Current construction, verification and research consumers use these
mathematical fields and the complete category record. Necessary original-format
readers remain at the evidence boundary; historical source inputs are converted
by their callers, not taught to the mathematical operation as another protocol.
A failed source binding is UNRESOLVED without generic fallback;
R, identity and physical qualification remain distinct.
`Verify` owns their sufficient-premise and image checks and the complete generic
fallback for a false splitting proposal. The product retains the original
witness bytes alongside the exact subject; retention does not confer authority
on an unused or rejected witness. Proved NF plus R keeps the parent's original
witness inside the complete parent proof, without replaying it or duplicating it
as a child input. The source-theorem and actual-caller qualifications have
their separate evidence in the [completed theory cutover](reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08);
they do not establish whole-repository release acceptance.

The DSH adapter keeps authorization, method/research bookkeeping and feedback
through `dshworker.py` and `search.programs`. Those host duties are distinct
from independent mathematical operations, category-product reads, confined
execution and the persistent exact-verification backend. Current helpers are
captured for a new method version; recorded reuse uses the original helpers.
The [theory host boundary](design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
does not require extracting every host verb, a second method manager or a
uniform controller across the three domains. Adapter functions may depend on
their host; scientific operations and reusable category products may not depend
on a whole producing session. [Status](../STATUS.md#current-code-state) separates
qualified and received theory cutovers from still-open joint release acceptance.
The later [research-entry decision](design/theory-development-execution-plan.md#research-entry-and-route-choice)
does not change these dependencies: entry placement remains open, and humans
or research agents choose scientific routes rather than inheriting a host's
fixed search policy. Core reconstruction does not require a new launcher.

The target **complete-category acceptance path**, within rather than equal to
the research loop, is:

```text
complete supplied data --------------------------+
                                                v
proposal -> construction/completion -> exact verification -> retained evidence
            solve only missing data     complete NF/NFR        reopenable

scoped identity/equivalence and derived structures: optional separate operations
```

No stage may infer a stronger claim from a prior stage's success. In
particular, proposal success is not category existence, verifier success is not
novelty, and one pair decision is not a global quotient. The identity step is
not a retention prerequisite: the evidence owner retains complete positive
N/F or N/F/R with an explicit unresolved identity when no such proof exists.

</details>

<details>
<summary><strong>Research products and maintained tools</strong></summary>

### Research products and maintained tools

Research preservation, experimental reuse and adoption into maintained tools
are distinct decisions. Their storage follows the product, not the campaign
that happened to produce it:

| Content | Maintained location and meaning |
| --- | --- |
| Complete category | External data storage holds complete NF/NFR and its bound original proof, with optional separately scoped construction information. The public reader does not need the producing research ledger, constructor or host. This is not M4 writer activation. |
| Finding or experimental method | An authorized external research root holds actual source, necessary helpers, inputs, assumptions, conclusions and supporting or failed evidence. Per-method `METHOD.json` indexes existing version inputs and explicit withdrawal; a selected finding keeps `FINDING.json` context beside its original `report.json`. The optional run ledger owns attempts/accounting, not admission to these selected products. This concrete layout is not a universal product protocol or an independent proof of the method. |
| Maintained mathematical tool | Git holds the qualified implementation at its scientific owner, affected tests and instructions. A new useful function need not become a constructor family or host program. Adopt a replacement through the existing scientific qualification boundary, not a new registry. |
| Explanatory report | A concise repository report identifies the question, attribution, applicability, evidence location and recoverable source/environment. It does not replace original data, program bytes or mathematical proof. |

Ordinary mathematical input need not be a completed category or a finding.
The method adapter accepts explicitly selected JSON files within the current
run or an authorized research root, using its existing `input_files` and
relative-file boundary. This is data access, not a new product protocol or
scientific authority; needed original inputs remain creator-owned.

The [method-research policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
owns experimental authority and trusted adoption. A study can yield a category,
a partial result or reusable source without any change to the maintained core.
Conversely, a demonstrated capability or cost gap can justify a new tool on its
first use. Decide from its scientific responsibility and whole consumer, not
from a requirement to absorb every contributed campaign or preserve every old API.

The [research-proof boundary](design/agentic-theory-control-and-proposal-experiments.md#mechanically-checkable-research-claims)
governs automatic proved-claim acceptance, not permission to explore. Informal
derivations and conjectures may guide research; a saved report is not an
automatically accepted proof. Lean remains a selectively invoked tool, not a
default stage, mandatory theorem format or criterion for choosing research.
Exact certificate checks and selected formal proofs retain their actual
statements, premises and check results. They do not create a category carrier,
universal proof protocol, research registry or dependence of category validity
on Lean. Preservation and automatic proved-claim acceptance remain distinct.
The optional `backends.lean` operation owns selected-module execution and
retained check logs; `prototype/lean/ResearchAudit.lean` reads actual compiled
propositions and axioms after Lean's own kernel replay, checks the selected
declaration's safety and compares recognized axioms with their actual standard
library declarations/origins. It neither interprets
research prose nor promotes a `FINDING.json` to a category proof. Additional
axioms require their own trust review; source generation is not acceptance.

The optional [braid-capability mathematics](design/exact-braid-capability.md)
separates bounded witness proposals in `search.braid_capability` from exact
checks in `verification.braid_capability` and `verification.joint_control`.
`verification.fusion_braid_paths` derives complete ambient paths and braid
actions from selected N/F/R coordinates; `verification.encoded_braid` checks
the paired-SU(3) triple-register criterion using those derived controls.
`backends.cyclotomic` supplies their exact matrix arithmetic. Local
density, fixed-representation finite image, joint Lie span and universality
under a declared tensor gate model have different claim scopes. No saved
verdict or research narrative is a proof input. The encoded rule checks
reachability and register composition conditional on a globally unitary
braided parent. `verification.centre_braid` joins that rule to original compact
centre data through `verification.centre`: maintained complete parent NF,
positive vertex metrics, full centre coherence and tensor decompositions,
and exact binding of the computational F/R window. The thin
`backends.fusion_coordinates`, `quadratic_coordinates` and `centre_coordinates`
own coordinate arithmetic, without validity authority. The joined check
discharges that register rule's global category premise. Its conclusion is universality for
the declared encoding and operations, not a general category classifier.

The ordinary complete-N/F/R entry is `verification.category_braid`, with bounded
certificate proposals in `search.category_braid`. It invokes the maintained
complete category predicate, then the existing positive-metric and transparency
checks. `backends.category_braid` and `jl/category_braid.jl` reconstruct selected
braid matrices from all fusion channels, normalize their basis exactly and use
the shared algebraic coefficient-field recognizer. Saved results are not inputs
to acceptance. Global sufficient rules match a complete Fibonacci subcategory or
prove that all fixed-label fusion spaces of a pointed category have dimension at
most one. Other local density/finite-image results retain unresolved register
universality. This optional mathematical entry does not change host or database
admission policy.

Keep necessary evidence once and actual source recoverable; uncommitted generated
source must be retained explicitly. Git cannot recover data or programs never
committed to it. Retire a campaign ledger only after selecting the methods,
findings, failures and input dependencies still needed; independent reuse is not
permission to discard necessary scientific history. Follow the existing [storage lifecycle](guides/execution.md#close-completed-work-without-retaining-every-working-copy)
for staging, expanded checkouts and remaining consumers. No automatic archive,
memory service or permanent copy of each run is implied. The
[operating guide](guides/category-search.md#generated-category-method-research)
documents current source/report and category-root selectors.

Conditional modular/TQFT data are another scoped mathematical result bound to
the original category and required extra structure, not an expansion of the
category proof. The [first-release interpretation boundary](design/category-proposal-input.md#first-release-interpretation-boundary)
keeps their derivation with theory and observation comparison with full-chain.

Optional [category-property supplements](design/categorical-refinement-profiles.md#current-optional-property-supplement)
reuse exact metric, ribbon and transparency checks through `verification.properties`.
`evidence.category_properties` binds their results to the original complete proof and
checked witnesses, returning an immutable record for byte-preserving retention.
A shared consequence rule derives property summaries and tags from those original
predicates; no independent summary is stored or accepted by the writer. Cold reads
perform no native algebra. This is not a new category store or an NF/NFR admission condition. The
TQFT/category-input bridge is separately scoped in #538; it is not changed by #537.

</details>

</details>

<details>
<summary><strong>2. Live owners</strong></summary>

## 2. Live owners

The live Python code is under `prototype/autotqft/`:

| Package | Responsibility | Main public boundary |
| --- | --- | --- |
| `search` | research intake, execution and structured proposal methods | candidate/complete-input contracts, parameter resolution/CLI, and method/program verbs |
| `completion` | exact proposal materialization and necessary multi-output accounting | return the complete construction and useful mathematical metadata; retain request/bundle accounting only for genuine solver batches |
| `verification` | exact mathematical checks and qualified scoped predicates | `category.verify` returns NF/NFR or explicitly conditional R-on-NF checks, independent of storage; original receipt/archive reads remain without the old fresh object/batch executor |
| `identity` | based-ring spine, scalar SP2, scoped finite-abelian source orbits and exact matrix pair/finite-partition evidence | compute or validate the selected identity/equivalence claim for the same complete proofs; no implicit global matrix quotient |
| `evidence` | exact JSON, references, atomic files and original products | `category_record` stores/reads already computed proofs; `category.read` selects original formats; the thin `category` CLI connects files to the independent execution adapter |
| `backends` | runtime adapters and scoped exact kernels | observe the configured exact runtime; evaluate explicitly supplied finite operator questions without assigning category or phase evidence |
| `lattice` | v2 model-definition interpretation, independent of the theory loop | `Geometry`/`expand_domain`, `LocalSpace`, `resolve_terms`, and unified `interpret` |
| `realization` | category input, lattice proposal, physical handoff, numerical study and frozen comparison | Public readers; separate proposal, numerical and comparison roles; `study_handoff` joins; complete and partial numerical consumers with independent execution |

Development ownership follows the [session agreement](FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation),
not the number of runtime scientific agents. Numerical methods maintains
algorithms, scientific command drivers, demand estimates and numerical result
semantics. Shared execution maintains common local/PBS execution, process and
resource accounting, transport and qualified operational recovery. Full-chain
development integrates scientific workflow and historical-reader consumers
and organizes F research. Candidate-specific size and method selection, solve
scheduling and initial analysis remain with isolated numerical roles and their qualified
deterministic policies. Theory handoffs preserve complete N/F versus N/F/R,
verification and identity scope; physical interpretation is a separate consumer.
Public interfaces and physical representations may evolve through
[implemented, validated proposals](FULLCHAIN_PARALLEL_WORK.md#public-contract-evolution).
Full-chain coordinates acceptance and role exposure. Theory owns the
original-proof/supplied-witness mathematical interpretation; full-chain owns
its target, comparison and feedback consumers. Numerical methods co-reviews
consequential physical conventions and owns numerical observations. Scientific
co-review does not transfer downstream lattice or numerical implementation to
theory; preserve the [first-release interpretation boundary](design/category-proposal-input.md#first-release-interpretation-boundary).

The [first matrix research release](ROADMAP.md#first-matrix-research-release)
preserves these scientific responsibilities, not necessarily their current API
or module layout. A matrix proposal, candidate-local proof reduction or
necessary research-result output does not introduce another lane, verifier
framework or evidence registry. Python owns control and readable results;
selected native mathematics remains where justified by exactness, independence
or complete-path cost. A report channel is not currently a general classification
capability and cannot carry category-validity authority. Release work qualifies
real consumers and removes replaced responsibilities, not just adapters.

<details>
<summary><strong>One complete category through the actual owners</strong></summary>

### One complete category through the actual owners

The ordinary worker entry is `propose → validate`. The program registry in
[`search.programs`](../prototype/autotqft/search/programs/__init__.py)
binds manifests and advertises verbs; it owns no science. A supplied or
generated complete presentation joins a structured construction at the same
complete verifier, without a constructor call or an unnecessary missing-data solve.

| Step | Actual source boundary | Consumed and produced claim |
| --- | --- | --- |
| Propose | [`evidence.category_contract.complete_input`](../prototype/autotqft/evidence/category_contract.py) for complete method data; [`search.candidate`](../prototype/autotqft/search/candidate.py) and selected family/program verbs for structured proposals | Complete exact data and optional mathematical witnesses, or method-labelled constructor parameters. Coordinate accounting is not coherence. |
| Dispatch and account | [`search.programs.validate.validate_candidate`](../prototype/autotqft/search/programs/validate.py) | One attempted validation, its typed outcome, full proof location and optional retained category; failures and retries remain visible. |
| Execute the attempt | [`search.programs.validate`](../prototype/autotqft/search/programs/validate.py) resolves structured research parameters through `search.execution.resolve_parameter`, then uses the same checker/writer as complete method inputs | Research adapters account for attempts, not mathematical validity. Complete-data intake bypasses construction; neither Worker route needs a research-shaped RESULT. |
| Resolve complete data | [`completion.pointed`](../prototype/autotqft/completion/pointed.py), `tambara_yamagami`, `subcategory`, `deligne`, `representations` and `quantum_group` for mathematical operations; [`search.execution.complete_parameter`](../prototype/autotqft/search/execution.py) for research schema dispatch | Direct construction takes mathematical coordinates, not a candidate/parameter document. Complete inputs bypass construction and missing-data solving. Operations return complete data and applicable construction information, not validity. |
| Verify | [`verification.category.verify`](../prototype/autotqft/verification/category.py) and [`backends.category_execution.verify_record`](../prototype/autotqft/backends/category_execution.py) for structured/raw CLI, research Worker, known controls and optional scalar batches | Complete NF/NFR or explicitly conditional R checks; frozen retained execution records actual sources. No synthetic receipt joins the two paths. |
| Identify where supported | [`identity.complete_scalar`](../prototype/autotqft/identity/complete_scalar.py), [`identity.presentation_pair`](../prototype/autotqft/identity/presentation_pair.py) | Complete scalar SP2, or separately selected matrix pair evidence. No inferred global matrix quotient. |
| Retain and reopen | [`evidence.category_record`](../prototype/autotqft/evidence/category_record.py) owns successor products; [`evidence.category.read`](../prototype/autotqft/evidence/category.py) is the public selected-format reader; optional [`evidence.construction`](../prototype/autotqft/evidence/construction.py) information | One-pass proofs and proved N/F plus checked R retain their full original evidence. Storage neither relabels a child nor repeats verification. Original receipt readers and lossless original-proof persistence remain scoped, not an alternate fresh producer. Supplemental coordinates bind a mathematical subject, not an executor; they are not extra proof authority. |
| Deliver | [`realization.category_input`](../prototype/autotqft/realization/category_input.py), `category_handoff`, `lattice_task` | Read-only complete category view and actual prepared task/worker input. Physical interpretation remains separate. |

This table describes the implemented path, not whole-repository acceptance.
Complete method outputs and materialized Deligne products bypass presented-parameter/candidate wrappers and
the research-shaped RESULT writer. They are plain complete inputs (with optional
mathematical witnesses), verified and retained as independent category records.
Their method/input provenance stays in the experiment ledger and their
optional scalar identity kernel is retained separately. A proved category is
`verifier_positive` when identity is uncomputed; unknown identity is not a
category nonresult. Constructor schema dispatch now belongs to the research
executor; mathematical construction and restriction do not import search.
Structured Worker attempts now retain the same independent proof product.

Mathematical `spec@v3` intake does not require descriptive `ring`/`cat` fields.
When supplied, those strings remain original metadata, not constructor or
parent-selection authority. Fusion-parent and restriction checks compare the
validated coefficient map, independent of row order and explicit zero rows;
ordered bases, F/R values and exact original-evidence bindings remain significant.
The raw-input `evidence.category` CLI only connects files, explicit scope and
optional witnesses/parent to independent verification and record IO. Reopening
does not load an executor. It is not a research controller or a commitment to
the deferred local/global research entry. No old-CLI forwarding shim remains.
Useful group/module/fusion-basis information is separate recorded data without
another N/F/R copy; its presence does not prove representation laws or physical
symmetry. The public product reader needs no research modules or constructor.
Product selection belongs to `evidence.category`, not each consumer's directory
heuristic. A recorded `CATEGORY.json` selects the independent record; original
`RECEIPT.json` and then `RESULT.json` select their existing formats only in its
absence. A malformed selected product or missing bound member fails rather than
falling back to an old summary. This call-local read view introduces no stored contract or
second acceptance path. Research selection can skip unrequested IDs using
dispensable lookup hints; missing/stale hints fall back to original records.
Selected IDs and bytes must cross the complete evidence read. A hint supplies
no validity or identity claim.
The run consumer separately checks the original parameter occurrence, supplied
mathematical witnesses and any recorded restriction relation. The
[boundary reset](reports/p1r-release-target-review-2026-09-21.md#reconstruction-boundary-reset--2026-10-03)
motivated the now-completed replacement while preserving the qualified mathematics.
The known-category reference caller now constructs directly and retains the
independent complete proof, with optional construction information. Its selected
mathematical coordinates, not a research parameter identity, bind the control.
The structured CLI now resolves a parameter to `category_execution.verify_record`
and retains `category_record` directly, with optional construction information
bound to the mathematical input reference rather than an executor object.
It has no candidate/result wrapper, synthetic old receipt, second output or
required identity step. Known-reference and Worker producers use this same
proof path. `CandidateExecution` and the compact writer
are retired. `evidence.finite_symmetry` only reads needed original v4 archives;
their receipt/kernel joins need not include the entire independently reopenable
runtime/implementation closure. No read invents those missing bytes. Older
formats use their producing revision or an explicitly scoped conversion with
original evidence, not a permanent runtime compatibility stack.
The evidence writers accept already computed results, not execution authority.
The Worker consumes the attempt's stage, typed execution and successful writer
return without reopening its just-written proof or reading RESULT for identity.
Nested operational causes still distinguish constructor failures from invalid
inputs; they cannot mint a verifier verdict. Independent reads continue to check
the original evidence. Supplied complete Worker inputs retain their method and
input provenance but have no synthetic constructor route or CONSTRUCTION file.
Original structured archives retain their existing construction/proof joins.
New products use the independently readable proof plus optional construction
information; interrupted metadata or identity production cannot erase a proof
already retained successfully. Direct closed verification and category reads bypass the
research candidate entirely. The optional standalone closed-proof root preserves a
negative or operational execution as well as a positive one. A positive bare
proof can be consumed without invented constructor provenance. A malformed
identity or wrong proof binding is refused, not treated as ordinary unavailable
identity. The method feedback owner derives its mathematical counterexample
only from the retained verifier outcome, not an exception message. Worker
classification uses the retained record's typed outcome and the execution owner's
actual stage. A construction-domain stop uses `completion.ConstructionUnsupported`;
other runtime failures remain unresolved. Diagnostic wording selects neither
the outcome nor the stage, and recorded history is not reclassified on read.

One matrix comparison owns complete parent-evidence resolution, one native
runtime/decision/serialized-certificate invocation, and assembly of the existing
pair/result/replay evidence. The worker retains the result; it does not launch
a second certificate process or accept a bare terminal kernel as proof.
Mathematical replay and original-result reads remain separate responsibilities,
not separate process-authority layers.

The method execution owner records each input, typed outcome and reuse count
together in the worker ledger. Feedback, history and run summaries consume that
accounting; a preparation/ingestion failure remains an accounted nonresult.
Selected methods and findings retain their necessary context at the
[product boundary](#research-products-and-maintained-tools), so their reading
and authorized reuse do not require the producer ledger to survive. This does
not duplicate the run history: absent history leaves aggregate totals unknown.
Complete category proofs keep their separate exact-verification and
immutable-evidence boundary.
Current feedback and prior-method inspection share one history selection owner:
outcome counts and candidate membership stay complete, while experiment,
comparison and index views report page totals/positions. Only selected failures
or reports are opened. The host's full final-accounting ledger is not paginated.

`completion.tensor_basis` owns exact Reynolds intertwiner construction,
tensor-tree recoupling, full basis changes and sparse Kronecker coordinates for
the finite-dimensional representation
constructors. The existing confined Python helper freezes that same pure
module's source at method definition and loads it only when requested. This
shares mathematics, not runtime repository access or verifier authority.
Constructor-specific module laws, complete Hom dimensions, grading and
reconstructed-map checks, exact-literal encoding and
complete-spec assembly stay with their caller. The independent exact verifier
does not use this candidate-generation kernel. This selected vector-space
realization is not arbitrary-N completion or a method for every nonintegral
fusion category.

`completion.pentagon` owns coefficient-independent matrix-pentagon path
coordinates and signed F products. Direct research and the existing frozen
method kit can select a whole quadruple/output domain without building the full
polynomial ideal, gauge problem or solver. The older full polynomial
reconstruction reuses these equations; the native complete verifier remains
independent. Coefficient arithmetic, missing-value treatment, unit conventions
and solving stay with the experimental method. A selected-equation solution is
not a category proof. This is an optional tool, not a required completion route.

The same confined helper freezes `backends.exact_algebraic` for exact literal
decoding/encoding and common-field arithmetic. It is pure mathematics with no
repository import or category authority. `backends.scalar_alphabets` owns the
bounded scalar-domain selections used by verification and identity, including
their evidence-format literal keys; it is not embedded in research methods.
This keeps one exact codec and separates kernel selection from algebra,
without adding a method execution or verification path. Recorded method reuse
keeps its selected helper instead of reading today's kernel.

The existing Julia process owner also owns confined package loading. Its
disposable read-only depot view reuses installed code and selected compatible
package caches without a second runner, copied environment or cache writer.
Missing caches compile in-process under the same confinement; no scientific
result, verifier state or historical outcome is reused by that mechanism.

Retained method inputs keep recorded mathematics distinct from proof authority.
`evidence.category_contract` owns the mathematical input shape and optional-value
semantics shared by complete method outputs and structured research adapters.
An omitted or null witness is absent; an empty object is still a supplied witness.
Input selection does not rewrite the original research data. A supplied coherence
witness takes precedence over optional construction enrichment; two supplied
coherence witnesses remain an error. Fresh intake checks complete coordinates
before verification. Reopening compares the original selected inputs with the
retained proof, without repeating fresh intake or selecting a new witness.
`evidence.construction.splitting_basis` projects existing
construction data for fresh verification and research; it does not construct
missing modules or bases. The research reader may expose a recorded basis that
the original proof did not select. Reopening still checks only that proof's
bound inputs, and every new output must discharge its own auxiliary premises.
Ordinary and cyclic-twisted doubles share the existing constructor. Its optional
basis export carries the graded associator as `splitting_basis`, never
as ordinary `representation_data`; no second proof or research-input owner is
introduced.
The method `input_files` selector can also request a retained result's recorded
`representation_data` as a separate file through `search.programs.retained`.
Group actions, gradings and fusion bases retain their original conventions and
untrusted research status. Missing representations are unavailable, not inferred
from a category proof; ordinary complete inputs and output verification are
unchanged. This reuses the representation reader already used by stacking,
without a new constructor, evidence format or filesystem permission.

The independent based-ring oracle takes complete labels, unit, explicit duals
and dense integer coefficients directly. Its left-regular matrix mathematics
is separate from the ordinary sparse checker; the negative-test consumer
does not construct an Atlas physical/logical envelope. That unused N-only
decoder and schema are retired, not replaced by another serialization layer.

`evidence.category_contract` owns exact `spec@v3` shape and complete-coordinate
accounting for `scalar@v1` and `multiplicity@v2`. Canonical algebraic roots,
all admissible nonunit coordinates including zeros, and every supplied unit
entry remain checked. Strict units are identity matrices, not all-ones
blocks. Supported scalar external recognition still uses `spec@v1`; it is
not another current matrix format. The
[multiplicity contract](design/multiplicity.md) owns the F/R index convention,
full predicates and qualified sufficient-proof routes.

`completion.representations.group_representation` owns generator-derived
representation construction, including the public dihedral route and its
optional exact group/module/splitting data. Dihedral full construction and
the cheaper N-only character operation share one charge-module definition;
there is no separate complete dihedral constructor or label-remapping layer.
The full-group Reynolds and monomial-generator Hom methods retain their
different mathematical premises. Both feed the existing complete F/R owner;
neither constructor replaces independent exact verification.

The same contract owner counts complete scalar/matrix N/F and N/F/R domains
and reports bounded missing-channel examples on incomplete input. Method
feedback passes this diagnostic onward; it does not revalidate the rejected
table or rebuild a second expected-key universe. Counts cover the full domain,
and successful intake does not enumerate diagnostic examples. The optional
untrusted coordinate kit remains a construction aid, not this acceptance owner.

Single construction uses one current retained format. Structured parameters
are mathematical inputs; descriptive text, catalogue entries and current-code
hashes are not admission conditions. Completion does not manufacture generic
solver requests, stratum/ruleset sidecars or a second spec archive. Needed old
packaging is converted once at its producing revision with complete-value,
proof-subject and consumer checks; original DBs are not rewritten.

Whole and explicitly selected Deligne products share one fusion/materialization
owner, `completion.deligne`. It constructs only selected simple pairs and their complete fusion
outputs; escaping summands reject the selection rather than being clipped.
Stacking writes the already complete output through the same plain-input owner
as experimental methods, then uses the shared checker and independent proof.
Parent selection, deterministic construction origin and proposal cost remain
research records. No presented-parameter envelope, intermediate ambient product
category or second selection protocol is needed.

Reopening checks recorded bytes, full proof/identity and required construction
joins. It does not call today's constructor, re-prove coherence, reconstruct
the parameter catalogue or compare an old result to today's source. Explicit
subcategory relations still check all selected parent/child coordinates.
Fresh input and later independent reads validate at their own boundaries;
there is no persistent checked-input token or proof cache.
The [retention design](design/single-construction-retention-review.md) and
[category-input contract](design/category-proposal-input.md) own those formats
and consumers. Actual acceptance is recorded in [Status](../STATUS.md), not
in an accumulating architecture queue.

</details>

<details>
<summary><strong>Mathematical verification and identity</strong></summary>

### Mathematical verification and identity

`category.verify` owns exact check stages; `category_execution.verify_record`
joins the complete positive NF parent for a retained dependent proof.
`category_record` owns immutable original products and process-free reads.
`category_execution.CategoryVerificationSession` supplies the same verifier and
record to ordered finite batches. Its frozen Python process starts lazily;
native mathematics starts only for inputs requiring it and is reused until
close. The calling adapter directly owns both processes; the frozen worker
selects mathematical inputs and sources without owning a native child. The
same transport and proof-binding path also serves single retained checks.
The native kernel may reuse the complete exact N-domain check within
one batch, never F/R predicates or verdicts across batches. It returns every
input's record or fails the operation without publishing a successful prefix.
Progress is operational; deadlines and aborts terminate/reap the owned work,
including when it shares an external runner's group, without killing that runner.
This execution path does not own proposals, coverage, identity, resume or a
research host. Optional archived attempts now consume this same operation.
Each verification summary contains the original category-record bytes beside
the original proposal reference. Parent-dependent R records include the complete
positive NF proof. Attempt provenance separately binds its producing occurrence;
equal NF bytes from a different attempt do not replace that provenance.
The solver request itself carries only the NF input, not its proof.
Completed reads use original records and archives without executing verification.
Within a native verification, `EquationBlocks.jl` traverses independent exact
equation blocks using the ordinary Julia thread pool. `ClosedScalar.jl` and
`Verify.jl` still own their predicates, completeness and counterexamples; the
block executor owns only bounded iterator admission, private scratch and progress
publication. It introduces no process, queue, saved partial proof or scientific
policy. Mutable relative-field arithmetic stays serial. Input reconstruction,
coefficient-field preparation and qualified structural proofs retain their
existing owners; parallel generic equations do not replace those reductions.
Unfinished whole-ring reuse compares only its actual producing sources/runtime,
then re-verifies the imported complete return. It never applies that source
comparison to completed databases.

Historical object receipts retain their selected read path. Retirement of the
remaining old execution/receipt responsibilities requires capability and actual
consumer reconciliation; the new batch does not call or wrap those executors.

Exact input owners check every N row, including duplicate and malformed zeros,
then supply a positive sparse coefficient view. Explicit zeros and omitted
zeros are the same N function in parent binding and C1 reuse; original subject
bytes and proof references remain unchanged. The process-local C1 snapshot owns
that sparse function, not a dense rank-cubed expansion. A different N/F value,
label order, unit or requested parent occurrence cannot reuse the proof.

Complete matrix verification has the following existing mathematical choices,
not parallel acceptance frameworks:

- Generic exact fusion and braiding equations in `Verify.jl`, including
  domain, explicit units, rigidity, F invertibility and both hexagons.
- Optional checked coefficient fields change arithmetic only. Every faithful
  embedding, actual value and required conjugate is checked. One general
  relative-extension constructor also owns the fallback for scalar completion
  and matrix comparison after their cyclotomic preference misses. Recorded
  field descriptors rebuild their exact embeddings independently of that
  producer choice; the separate primitive-candidate search has retired.
- Complete splitting bases can discharge all pentagons through checked tree
  equations. Absent/false optional basis premises keep the generic route;
  backend failure is not a mathematical refutation or a safe fallback.
- Exact Cartesian N/F factorization can reduce an ordinary fusion proof to
  complete factor proofs. Labels alone cannot establish the factorization.
- The explicitly selected finite-abelian near-group source theorem checks
  every source premise and every supplied normal-gauge F value. Bad
  source/gauge is a nonresult without implicit generic fallback. It is
  mutually exclusive with a supplied splitting basis; any requested R still
  receives full ordinary checks. Construction, source comparison and this proof
  share the mathematical input owner; research-origin/firewall annotations are
  optional data, not mathematical prerequisites or authority.

The [complete-input proof contract](design/multiplicity.md#d32-checker-first-verify-before-solve)
owns the equations and proof premises. Constructor shortcuts and sufficient
proofs remain different. Scalar specialization, independent C6 F/R replay,
Python/native matrix-polynomial reconstruction and independent C7 are retained
where they establish genuinely different assurance. Ordinary candidates need
full canonical verification, not routine duplication of every qualified
algorithm. A fresh process, another language or an identical formula is not
algorithmic independence.

Independent scalar C6 transports one immutable exact request to the unchanged
Atlas F/R kernel and binds all returned occurrences to that same input. Source
F/R references and the exact parent join remain checked; unused request-side
digests, transport copies and implementation-snapshot generation are retired.
Original recorded input/kernel/source evidence remains readable independently
of today's implementation; this contraction changes no stored wire format.

`identity.spine` owns complete based-ring canonicalization/isomorphisms,
invertibles, adjoint structure and universal grading. Exact coloured tensor
graphs and igraph/BLISS supply automorphism generators; SymPy's permutation
groups supply exact order, orbits and stabilizers. The existing tensor
lexicographic minimum remains the identity convention, not a graph canonical
label. N-only callers keep the compact group; complete F/R context and
isomorphism-fibre callers expand every requested action. Independent fixed-order
and selected SAT/LRAT assurance remain separate algorithms. `identity.lattice`
owns saturated integer kernels and HNF; rational nullspaces with cleared
denominators are not substitutes. Complete scalar identity accounts for every
nonzero support, gauge character and ring automorphism, including joint F/R.
The independent scalar implementation has its own lattice/orbit algorithms.
Native `CanonicalGaugeLattice` owns the ordered scalar F/R coordinate universe
and integer gauge action shared by `ScalarIdentity`, finite-family
`GaugeClasses` and scalar refinement. Their different claims remain separate:
single-presentation canonical identity is not family coverage or refinement
lineage. The independent Python C7 path reconstructs its own coordinates,
action and character lattice; sharing the primary compiler does not qualify
an independent replay. This scalar action does not implement general matrix
basis changes.
The finite-family quotient includes this same compiler in its isolated source
set; its native controls exercise that set rather than relying on files present
only in the full checkout.
Stored identity domains are explicit constants in these actual owners and
native `ScalarIdentity`; there is no `identity.domains` loader, global domain
table, registry digest or table-count gate. Identity equality includes the
full mathematical payload, not only its hash.

`identity.spine` is also the primary N owner for native single/batch identities
and scalar refinement. `identity.complete_scalar` prepares each complete N
context from the staged input, then replaces that child process with the native
kernel. Preparation and Julia share one existing process-group deadline;
there is no Julia-to-Python callback, second primary search or public unchecked
context option. Native `ScalarIdentity` binds the complete source transport and
owns exact gauge-character evaluation and parent/child identities. The factorial
exhaustive layout reference and independent automorphism oracle remain in
`scalar_identity_canonical_layout_test.jl`; ordinary calls never fall back to
them. Its Python test adapter is not itself independent mathematical evidence.

Matrix `presentation_pair` binds two complete positive parents and an explicit
fusion or braided profile. It checks a supplied full label/basis witness or
uses bounded exact search and certificate replay. Witness failure is unresolved,
not DISTINCT. Exact self-braiding trace mismatch is a braided obstruction,
not a fusion-only decision; matching traces are inconclusive. Independent
map/certificate replay remains with `MatrixEquivalencePersistedReplay`,
and complete dual-basis witness equations with `MatrixGaugeWitnessDualBasis`.
The worker's `compare_matrix` accepts current candidate IDs or permitted
original product IDs through `presentation_ids`. The retained reader supplies
checked original category views, not an execution-object requirement. The
common comparison/recorded-reader
parent selector preserves same-run construction joins and cross-run original
proofs. This neither copies parents nor adds candidate occurrences. Result
summaries without their proof closure are insufficient, and the original
dependencies must remain available for reopening. The mathematical comparison
and serialized replay do not require parent receipts or reverify categories.
The compact comparison record joins those conditional checks to the original
products; it is not another verifier, parent proof or source store.

`identity.selected_partition` combines checked equivalence/separation facts
for an explicit finite selection. It uses complete paths, reports missing
pairs and refuses every supplied contradiction; it does not prove family
coverage. Method feedback binds these facts through original category proofs.
The optional finite-abelian source partition in
`identity.cyclic_near_group.selected_category_partition` requires the actual
canonical source/F theorem proof and full group automorphism action, not an
arbitrary positive pentagon proof. Both routes have actual method/public
consumers; source equivalence is not general GL or physical equivalence.
`identity.cyclic_near_group.inspect_source_parent` and its CLI consume the same
ordinary complete-product reader as the selected partition. The evidence owner
selects the proved source and normalizes necessary original source packaging;
one mathematical orbit implementation handles both. The separate N-only check
takes mathematical coordinates, not source/receipt references or canonical JSON.
The source view projects that proved source, its finite orbit and N-checked
invertible coordinates. Complete source,
N/F and evidence have one retained owner: the original category proof. New
source-theorem products use `CATEGORY.json`; necessary original archive reads
stop at their evidence reader, without re-execution or new legacy envelopes.
The constructor emits only unverified complete data; no generation receipt,
dedicated archive or second identity terminal mediates this chain. Original
source JSON and its annotations remain in the proof and original-input reuse.
Source operations select the five mathematical fields separately. Original
archived witness envelopes remain unchanged at readback; callers explicitly
extract mathematical coordinates before using them for a fresh proposal.
`NearGroupSource.construct_category` and the verifier share exact source
checks, including proposed coefficient-field image replay. The Cuntz module
owns the common normal-gauge formulas. Neither construction nor verification
depends on the old source-artifact codec; needed archive conversion stops at
the evidence reader. Fresh research helper bundles expose these mathematical
owners, not the old artifact protocol. Original
archives still supply their unchanged `verification` child to current readers;
their retired outer protocol is recoverable at its producing revision.
The native Corollary-5 control retains independently decoded source-automorphism
witnesses and canonical orbits. It emits no separate hashed pair verdict or
replay envelope; original-proof binding and selected partitions have the one
Python owner above. Source equations and actual retained proof formats remain.
Global identity, selected partitions, distinct yield and novelty stay separate.

</details>

<details>
<summary><strong>Structured construction and composition</strong></summary>

### Structured construction and composition

[Symmetry construction](design/symmetry-native-proposal-lane.md) owns family
premises, group/module conventions and exact recoupling. Relevant source
owners are `search.pointed_quadratic`, `braided_ty`, `quantum_group`,
`representation` and their selected `completion` kernels. Low-level
constructor scope, public family menus, verifier scope and physical scope
must not be conflated.

`completion.representations` shares exact monomial Hom solving,
Reynolds/induction and complete F/R recoupling. Charge/orbit and checked cyclic
row/column reductions preserve complete splitting and all action equations;
independent full linear-system controls remain. Projective cocycles change
actions and the ambient associator as well as R. Ordinary representation
metadata cannot certify a twisted/projective construction. Native A1 semisum
reuse preserves the full exact q-6j gauge and has independent formula checks.
None of these constructor improvements authorizes skipping verification.

`completion.subcategory` and `completion.deligne` own complete scalar/matrix
restriction and tensor products, callable without research modules.
`search.subcategory` only packages research selections.
Selection requires unit, duals and all tensor
summands. Subcategory proposals select `FUSION` or `BRAIDED` for either indexing;
scalar indexing does not require a separate proposal/constructor protocol.
Multiplicity indices and exact coordinates retain their conventions.
An N/F factor selects N/F; braiding requires both braided factors. Explicit
product subcategories need only materialize the whole selected child, not the
ambient product, but still require full parent inputs and child verification.
Selection order follows the parent labels; it does not reorder matrix bases.
`identity.spine` owns one exact Next-Closure traversal for full subcategories.
The agent's paged structural view consumes only a prefix plus lookahead, in
lectic parent-basis order; its total remains unknown until exhaustion.
Complete structural-evidence consumers sort the same full traversal in their
established rank/basis order. Neither interface keeps another mathematical
algorithm, cursor store or validity cache.
All product proposals, scalar or matrix, materialize once and enter the
existing `search.presented` NF/NFR boundary. The proposal records factor IDs,
the selected pairs when present, deterministic construction origin and cost;
it does not retain another copy of each factor or a scalar-only construction
protocol. Validation checks the unchanged complete output, not a reconstruction.
Original retained reads do not rerun these constructors.

The ordinary construction record may retain group definitions, vector-space
modules, injection bases, Gram matrices and coordinate metrics in the same
gauge as N/F/R. For injection Gram Lambda, the channel metric is its inverse
transpose, not an assumed identity. Public export never reconstructs absent
data or regauges old records. Underlying construction groups, invertible
objects, universal grading and optional double-braiding structure do not by
themselves define categorical actions or microscopic physical symmetries.
See [construction input semantics](design/category-proposal-input.md#construction-information-through-existing-owners).

The same public exporter accepts complete N/F or N/F/R proof roots, including
a checked R child with its complete proved N/F parent.
`category_handoff` joins actual worker outcomes; `lattice_task` stages
original construction members through the public reader. It creates no
second category store. A complete category with unknown identity is usable
construction input, not a proved new category or qualified physical target.
`verification.tqft` owns separately qualified scalar and F-R2 matrix
mathematics independently of research hosts and downstream category views:
a supplied presentation-bound metric/twist, one native composite check and
scoped modular output. It reuses `Verify` and the deadline-aware `julia_process` owner;
pointed/scalar and matrix routes share assembly of already checked data, not
their different qualification premises. No new category proof or store is
created. `realization.tqft_interpretation` only binds those operations to a
checked category-input view. Full-chain owns task/Worker/comparison integration and role exposure;
numerical methods co-reviews affected observable meaning. See the
[producer/consumer handoff](reports/theory-p1r-owner-handoff-2026-09-30.md).

#### Physical interpretation and observations

[`evidence.tqft.qualify`](../prototype/autotqft/evidence/tqft.py) reads the
original proof and any selected metric supplement. The
[qualification operation](../prototype/autotqft/verification/qualification.py)
calls the [exact backend](../prototype/jl/src/TQFTQualification.jl) and
derives `physical` from the checked mathematical branches. It classifies
the supplied braiding only. An N/F presentation without R cannot answer
that question. Its state-sum construction has a different bulk. A
nonunitary mathematical result remains available independently of the
direct physical decision.

When requested, a lattice task retains the original qualification report.
[`realization.tqft_qualification`](../prototype/autotqft/realization/tqft_qualification.py)
associates that report with the category and selects a branch for supported
consumers. The profile-based interpreter is a separate entry point.
Neither operation runs numerical measurements. The numerical role takes
the physical Hamiltonian and constraints. The comparison role sees the
target and assesses available observations, including their sector, basis
and finite-size limitations. See [the role boundaries](design/realization-protocol.md#agent-roles-and-information-boundaries).

`evidence.tqft.qualify_spin` joins two original complete N/F/R proofs and a
supplied same-basis embedding and the chosen fermion. `verification.qualification` checks that exact
association and reuses the same native qualification entry; `SpinTorus` owns
only the selected-extension torus mathematics. No extension search, new DB,
host dependency or downstream comparison is introduced. Odd RR S is derived
by tracing the supplied complete associator around the fermion puncture and
checking the exact mapping-class relations. Raw trivalent coordinates are not
assumed orthonormal. Failed blocks and higher-genus capabilities stay explicit; see the
[refinement boundary](design/categorical-refinement-profiles.md#selected-fermionic-torus-refinement).

</details>

<details>
<summary><strong>Bounded completion, coverage and independent evidence</strong></summary>

### Bounded completion, coverage and independent evidence

The claim-scoped generic route is `completion.scalar`, not a second main
research framework. `completion.contract` owns its request quantifiers and
seven direct routes; complete normal returns preserve all solver occurrences,
including duplicates, and every witness. `evidence.scalar_batch` retains
that full return before existential selection. Empty output, existence,
full F coverage, per-parent R coverage and global quotient are different claims.

`search.scalar_attempt` records the request before dispatch and binds each
selected F-to-R occurrence and positive parent. `search.bounded_scalar`
owns the finite cohort, whole completed-ring recovery and occurrence accounting.
Retained reads use original complete batches and category records without new algebra;
conservative attempt resume remains a different operation.

`verification.scalar_coverage` replays complete F or fixed-parent R
mathematics and all positive/empty prerequisites. Missing/aliased members or
an empty solver return cannot fill a proof denominator. `identity.scalar_quotient`
then consumes the actual full coverage and gauge/Aut(N) evidence; complete
single-presentation SP2 is not a substitute. Both consumers take original
`CategoryRecord` object proofs; C8/C7 keep their own coverage/quotient evidence.
The joint quotient's input is the complete positive union bound by C8 groups,
not a second supplied-family manifest. Terminal R accounting takes explicit
(subject reference, NF record) pairs and exactly one positive or proved-empty
terminal per parent. This proves no ambient F-domain coverage. Historical
experimental wrappers remain at their producing revision, not in the core.

Native `Solve`, `ChildCharts`, `Presolve`, `Toric`, `Witness` and
`GaugeClasses` retain full equations, gauge-zero strata, determinant
localization, reconstruction and independent replay. Untrusted sparse/direct
membership discovery and shared `ExactIdeals` extraction are not proof.
`SparsePoly` remains replay arithmetic; shared primitives do not collapse
independence. The [execution design](design/theory-development-execution-plan.md#r4--bounded-exact-algebra-research)
retains the exact unit, Bezout/back-substitution and zero-stratum conditions.
No hidden branch cap, clipped system or numerical fit is a reduction.

`search.rings` owns finite plans, complete-subtree persistence, public L0
reading and release assembly. Native `RingSearch`/`PrunedRingSearch` own
process-local search through one incremental kernel, not files or publication.
The reference recursion and separate candidate protocol are retired. Complete
leaf checks, independent Python based-ring checks and selected canonical-SAT/LRAT
reconstruction retain their distinct mathematical roles. A supported completed
ring DB is not an attempt checkpoint or proof of category completion.
SAT/LRAT normalization remains part of its independent evidence path; it does
not supply a second current scalar-identity intake. `ScalarIdentity` consumes
the Python owner's canonical layout, without a proposal-to-Spine adapter.
[Rings and coverage](design/ring-pipeline.md) define their actual denominators;
closed R4 work is not automatically restarted.

The public `identity.complete_scalar.compute_scalar_refinements` operation owns
scalar refinement intake and canonical N preparation. Its selected native
`ScalarRefinements`, `GaugeClasses` and `ExactIdeals` dependencies are maintained
core mathematics for that operation; this does not qualify every possible use
of those modules. `ScalarRefinements` retains complete pivotal/balancing equations,
independent Smith/count, stabilizer and Drinfeld-lineage checks.
Its verified scalar parent is lifted to blocks once; all refinement predicates
use the same `Verify` matrix entries as genuine-multiplicity inputs. Scalar
gauge/identity algorithms retain their distinct scalar data and domain.
`ExactIdeals.solve_character_system` shares untrusted point extraction with
binomial hexagon completion; `Verify` independently checks each complete
labelled list. `ScalarIdentity` owns parent-bound child identities.
Character equations admitting multiplicity do not supply general matrix
refinement identity or physical qualification. The
[refinement design](design/categorical-refinement-profiles.md) owns that scope.

</details>

<details>
<summary><strong>External/reference work and shared evidence utilities</strong></summary>

### External/reference work and shared evidence utilities

`source_universe` and the source-specific primary/independent readers own
read-only three-source occurrence accounting, original bytes and exact
interpretation. Source-only readers do not require derived comparison files;
actual comparison consumers check those artifacts. Unknown rank, missing
N, ambiguity, absent fields and negative source tokens remain in the
denominator. A source assertion, parsed datum, mathematical validity,
category mapping, external-error finding and union closure are different.

AnyonWiki interpretation preserves original tokens and integer N without
float coercion or duality inference. Source-local raw/parsed projections
replace the retired field/item graph; primary and independent interpretations
remain distinct. The source universe owns record/byte binding; both parsers
directly implement the reviewed source conventions. They do not replay Git
history or a configurable semantic policy on every read. The original source
interpretation evidence remains readable, not a current execution dependency.
FP comparisons use the existing primary/native-independent
owners. `db_numeric_categories` and `export_spec` supply finite-precision
diagnostics/recognition, not exact source equality. `verify_batch.jl` still
emits `verdicts@v1` through the exact classifier; that public external-input
contract remains supported. Current search uses the common proof/retention
path instead of the old exporter/chunk/retry campaign.

`characterize` consumes canonical scalar N/F/R modular projection for
exact invariants, factorization and twist-vector Galois information, not
category classification. The two-path modular-datum and complete based-ring
comparisons preserve their independent algorithms and full map denominators.
Matching fingerprints or a modular datum is not category equivalence.
A source-error/release claim additionally needs its selected independent
evidence and explicit admission decision; no generic dossier predicate
supplies it. External exhaustion is not a trial-search prerequisite.

`evidence.exact_json`, `files` and `reference` provide exact values,
physical storage and byte bindings. Owning consumers still check semantics.
Per-operation parsed values or exact kernels may be reused only over identical
checked inputs; no current-code locks, global registry self-seals or saved
verifier state acquire authority. Current checks operate on complete stored
preimages. Historical protocol recovery and measured retirements belong in
[the contraction report](reports/theory-execution-owner-contraction-2026-09-15.md)
and [current P1-R evidence](reports/p1r-release-target-review-2026-09-21.md),
not another active architecture.

</details>

<details>
<summary><strong>Full-chain and numerical owners</strong></summary>

### Full-chain and numerical owners

The following owners retain their own development scope. Changes to shared
category meaning require theory co-review; the numerical/lattice implementation
is not part of the theory rewrite.

`lattice.catalogue` owns the [research database](design/lattice-research-database.md):
immutable descriptions, original-source bindings, relations, scoped statements,
transactional ingestion and queries. It has no producer, model-family, solver
or scientific-verdict dependency. `realization.research_catalogue` adapts
reviewed literature and original project products to that common contract.
The task owner freezes selected snapshots; the proposer queries them and reads
their original descriptions through existing resources. Original evidence stays
with its producer. Identity, novelty and phase claims stay with their stated
assessments, while consuming roles enforce their own information boundaries.
The index does not own the full research trajectory or original material access.
Optional lookup is lazy; receiving a run indexes its outputs without recursively
copying all available catalogue context. Unindexed material remains usable
through the original research and resource owners.

The [task/handoff boundary](design/lattice-research-database.md#task-conversations-and-scientific-handoffs)
keeps native conversations within their original task and role. Reusable
scientific products have separate original owners and shared catalogue records.
`research_catalogue.inquiry_records` receives ordinary-file Host products through
`Program.read_episode_reports`, which checks the original episode association
using the same read-only binding reader as Host re-entry. `research_scope` selects purpose-specific frozen
handoffs for an owner task. These operations neither import native conversation
history nor confer investment or numerical input grants. Native host lifecycle,
role input preparation and Program receiving keep their existing responsibilities.

`proposal.prepare_proposal` binds the supplied formula, physical
model and assembly declarations without inferring source fidelity or a phase.
`lattice.numerical_input.prepare_numerical_input` transports the existing v2 definition
to neutral identifiers and excludes source metadata. It implements the physical
input boundary only; numerical algorithms and agent access controls remain
separate. Its dependency is the public lattice interpreter, with no theory or
numerical-reference imports.
`lattice.numerical_input.prepare_numerical_study` transfers explicit physical
conditions with H through that same identifier mapping.
`lattice.physical_conditions` interprets the finite diagonal-charge profile;
it neither projects H nor verifies conservation. Proposal retention preserves
the declaration, while a numerical consumer owns selection of unspecified sizes,
conservation and spectral interpretation. An H-only consumer cannot silently
discard imposed physical restrictions.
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
are unchanged. Original sources, selected immutable inputs, generated code, outputs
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
The direct `lattice.research.decide` operation gives initial and feedback
research one decision meaning: research, explicit check, selected candidate study,
or scoped stop. `lattice.products.read_candidate` reads a selected proposal and
its bound model/source independently of the producing Worker and target.
`realization.research_scope` prepares one external owner's selected scientific
task, keeping historical instructions as explicitly selected material. It reuses
material bindings and existing prepared category inputs. Program freezes that
selection with each inquiry; Host preserves it on original re-entry and exposes
the objective to comparison, outside blind NUM. Common operating guidance does
not carry a campaign target. It distinguishes grounds for an informative
investigation from evidence for a realization claim, while leaving investment
and justified stopping with the owner. A subordinate proposer's skill is not
the external owner's instruction channel. This input adapter adds no permission,
scientific verdict or mutable current-target registry; changing the owner's current task
does not rebind pending originals. See the [operator entry](guides/research-control.md#external-investment-control).
For explicitly continuing assignments, the same launch/re-entry prompt can
include a compact view of an existing Search alongside that selected objective.
It references pending original returns without importing report/history contents.
The adapter neither creates a Search nor selects, accepts or dispatches work;
scientific follow-through and scoped stopping remain owner decisions.

`realization.study_handoff` owns complete invocation recovery and cross-domain
joins; independent scientific product reading does not require those archives.
The [candidate receiving unit](https://github.com/TanTsiChen/autoTQFT/blob/f1e96cc7/docs/reports/lattice-candidate-product-boundary-2026-10-04.md)
qualifies their actual consumer separation. The [selected-check replacement](https://github.com/TanTsiChen/autoTQFT/blob/f1e96cc7/docs/reports/lattice-selected-check-boundary-2026-10-04.md)
adds independent `checks.read_check` and `research.read_decision` operations.
Named check subjects need no principle container. Actual analytical delivery now
selects materials and original reports without importing whole research history.
The host owns task packaging, discovery of committed decisions and invocation
recovery. Existing byte-binding validation remains at each selected read boundary. The Worker resolves
selected resources, calls operations and retains products; DSH exposes those
calls and ends the turn on a successful decision. It does not own another
scientific decision. Existing research routing sends explicitly selected checks
to the separate check role and returns original evidence to lattice research.
The shared `research_loop.run_lattice_research` consumes initial decisions and
analytical or numerical feedback through the same research/check/study/stop
semantics. The existing numerical handoff remains its own consumer;
`research_question` owns the shared target-exposure validation without importing
the numerical program. A supplied study callback may return independently
prepared scientific-file feedback. The optional `research_host` caller connects
that callback to ordinary scientific files and detached commands. Its
`research_invocation` helper owns caller exclusivity and scheduled re-entry,
not scientific state or jobs. The default registered numerical host remains
separate. `lattice.materials` separately owns local file
selection and retention:
new scientific bytes live outside the host invocation, while ordinary task,
calculation, checking and feedback views reference checked originals. A mutable
draft freezes at selection. Explicit independent export validates and writes
the selected scientific closure; ordinary references retain their original
dependencies. The scientific product readers still consume ordinary bytes.
Neither the locator index nor DSH state is a scientific contract or numerical
storage format. The [material qualification](https://github.com/TanTsiChen/autoTQFT/blob/f1e96cc7/docs/reports/lattice-material-ownership-2026-10-04.md)
records affected direct, host and real-agent controls.

For an explicitly controlled program, `realization.research_investment`
keeps the consumption owner's accepted question, purpose, scope and original
dispatch associations outside research grants. It enters the existing Host
once per selected original and returns delivered successor decisions to the
owner. The neutral `execution.investment` check admits new commands against
that protected decision; it neither ranks science nor owns job lifecycle.
Withdrawal preserves original receiving. Within-question method choices need
no new decision. Byte bindings authenticate inputs; physical same-work
associations require an explicit owner decision. A protected remote-file proxy
serializes submission with that authority and requires original-only receiving
at the remote owner after withdrawal. It does not copy decision state or own
remote job lifecycle. See the [deployment boundary](guides/research-control.md#external-investment-control)
and [qualification limits](reports/fullchain-external-investment-2026-11-03.txt).

Explicit owner receiving uses that same protected Program. At a substantive
original dispatch return, `realization.research_receiving` retains the actual
outcome and its acknowledgement in the Program database. An operator-selected
command can queue attention in the owner's existing native host; a human owner
can receive the visible pending obligation directly. Repeated observations of
the same return coalesce. Notification, acknowledgement and investment decisions
are separate transitions. The external host retains responsibility for active
turns, accounts, queueing and process recovery; this integration adds no model
lifecycle or scientific scheduler. Dispatch normally only publishes the return;
notification executes at the external host's authority boundary, with an
operator-selected command fixed outside the research workspace. The optional
native entry drains only its selected Program while the existing host lives.
It uses the shared `execution.files.FileGrants` namespace builder for database
access, independently of execution-pool configuration and the DSH adapter's
import path. A persistent confined child reads and updates that Program; the
external adapter executes its fixed notification command and returns the result.
The adapter does not inspect, delete or replace queued inputs. Native queue
entries remain editable under the same ID, so an earlier content check cannot
authorize an unconditional later deletion. Notices direct the owner to check
current Program returns before reading evidence: an already-received notice
ends its receiving action while preserving any outstanding investment decision.
This guidance can avoid repeated review, but does not prevent the native host
from starting a turn for a notice already in its queue.
This confinement covers SQLite sidecars and receipt/error updates when paths
change during a notification.
No Program database is opened by the external adapter. The selected root and
regular, singly linked database identities are retained; replacement makes
receiving unavailable until the original is restored. The adapter does not
execute a different command supplied through mutable Program data. A continuous
control-pipe reader binds the helper to its parent's lifetime, including abnormal
exit while idle; loss during an attempted send retains notification uncertainty.
Program's original dispatch lock orders Host observation through return
publication; different originals remain independent. A small retained operational
return precedes database publication, after original/owner validation; outstanding publication replays that
receipt without entering Host. The receipt's publication marker, the return and
any non-completed selected Search position commit in one transaction. Thus failure without a
scientific product is recoverable without another scientific attempt, while a
later explicit retry remains distinct. A Program publication can predate a
Search entry: a newly selected entry with no outcome still needs first receiving
of that retained return. Saved adoption and original re-entry complete this
receiving before Host entry, including after a receiving write failure. An
existing matching Program notice supplies the same token without changing its
send or acknowledgement state. An explicitly reselected entry already has an
outcome and is not first receiving. The notifier checks that
durable position, accepts only original identifiers, and confines lock opens to
the selected Program without following symlinks. A completed Search retains its
final position; genuine later Program returns have their own notification and
acknowledgement without reopening that Search. See
[owner receiving](guides/continuation.md#original-inquiry-owner-receiving)
for adoption, uncertain delivery and qualification limits.

Return identity distinguishes an explicitly reselected inquiry from cold
observation of its previous result. Program's top-level `owner_receiving_error`
and `owner_receiving_receipt` describe publication diagnostics and observation
provenance, excluded from adopted outcomes and their identity. A contended
dispatch has no receipt because it made no original observation. Saved-result
adoption reuses the current matching receipt; a different saved result cannot
replace it merely by arriving later. Explicit external observation or recovery
captures the current receipt before reviewing the evidence and checks it again
under the original lock. This uses the existing receipt, not a second clock,
state store or status-ranking rule. Other outcome fields and nested scientific
evidence are retained.
A substantive Search return has a
per-original serial and a token shared with Program receiving; acknowledgement
of an earlier identical failure cannot receive a later one. A standalone
Program also retains quiet progress before a recurring failure, without
notifying on quiet work or retaining every poll as an attention event. Unstarted
work returns its original disposition and evidence, not its mutable inspection
view; association and related-request bookkeeping cannot create an obligation.

The optional `realization.research_search` retains continuing-search receiving
in that same protected Program: explicit selected originals, their returns and
the consumption owner's next decision. It uses Program/Host for actual dispatch,
waiting and original recovery; it does not acquire investment authority. Inquiry
completion yields owner attention, while overall wait/pause/completion is explicit.
Receiving a selected original remains possible after investment withdrawal;
first selection requires accepted work. An available interrupted product is not
a completed return, and an unstarted paused inquiry is not overall completion.
Program supplies explicit terminal disposition; Host qualifies never-started
closure under the original lock using its existing context and delivery readers.
This includes reserved roots and preserves every earlier role in an episode.
Multiple selected inquiries remain possible. Search itself provides no mechanism
selection, native model wakeup, scientific evidence store or cluster scheduler;
the separately selected Program receiving command connects an original return
to an existing external host.

The lattice proposer owns method selection;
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
The independent `autotqft.numerical` package consumes the interpreted lattice
contract and ordinary state data. ED actions/solves, native finite MPS,
entropy/TEE, MES/modular observations and operation requirements have their own
inputs and implementations. They import no execution, Worker or research-host
owner. Research chooses and combines them; physical interpretation remains
separate from numerical validity. The retained hosted predecessor below is not
a dependency or compatibility interface for these independent operations.

The old Study producer is retired. Its `numerical-study` DSH profile requires
an explicit original checkpoint and only reads evidence, inspects/retries/collects
already submitted jobs, records controls, and finishes with analysis or pause.
It exposes no new experiment, solve, measurement or Study preparation. The old
operator cannot prepare or dispatch fresh numerical tasks. New research uses
ordinary physical files through `research_host` and `autotqft.numerical`.

The remaining predecessor implementation below supports original evidence and
already admitted calculation stages, not a second live research route. Its
fixture-only writers and old loop are retained in `legacy_study_test_support`
to qualify original-format readers and jobs. Readers preserve recorded bytes,
exposure, physical scope and nonresults; no conversion into a new Study is needed.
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
resource planning, retained-state history and C's previously prepared computation
closure remain readable and recoverable. New public operations belong to the
independent numerical package. Actual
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
`numerical_program.create_experiment` is retained for original-format test
fixtures; the recovery profile does not expose it. Original requests freeze
individual instance/method choices and solver allocations. `run` executes that choice; `measure` reuses retained states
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
Remote theory, numerical and full-chain commands share
[`execution.pbs`](../prototype/autotqft/execution/PBS.md), independent of these
scientific methods and of DSH. Each caller's execution policy supplies resource
and placement requirements; the adapter neither classifies scientific roles nor
owns their policies. Native PBS owns queueing and allocation. Full-chain
maintains this shared implementation and the single operator-owned local
cluster configuration authority used by all callers. Private site
settings are not another lane implementation, and host adapters must not add
their own scheduling or task-state authority.
For a genuinely new command, C obtains fresh compute-origin CPU/process/memory/pressure
facts and native PBS constraints, then selects within the command's authorized
input/runtime locations. Accepted originals are compared and reopened before
that path. A startup recheck precedes the payload; it never supervises or
terminates running science. Hosted adapters project these same operations.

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
`numerical_jobs.preview` reports caller ceilings and the local executor's
numeric capacity/reservation observation. It preserves the numerical policy
and leaves omitted ceilings absent when its allocation is passed to preparation.
It performs no submission, task mutation or admission decision. Caller ceilings
are not calculation requirements. `numerical_program.create_experiment` and `method_request` retain method-specific resource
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
`research_loop.run_lattice_research` is the current candidate research driver.
The predecessor `run_loop`, `run_cohort`, initial/follow-up Study writers and
fresh numerical CLI transitions are retired; their original-format test producers
are qualification code. The CLI retains preflight, episode inspection and
`continue-step` over an already completed numerical study. It cannot submit
fresh numerical research. Candidate generation continues to use
`category_handoff.prepare_category_run_task` and the existing lattice proposer.
Alternatively, an existing prepared lattice task enters with its original
interpretation and research resources. `category_handoff.select_category`
resolves either a recorded worker validation or an explicit retained complete
category through the public reader. `study_handoff` and the driver share this
selection boundary; a direct retained source carries no invented worker ledger.
Prepared inputs must bind the same category before any model-provider launch.
Candidate selection uses the exact record in `decide(action=study)`.
`run_lattice_research` consumes all research/check/study/stop decisions in one
loop, before a first study and after check or numerical feedback. Checks return
scoped evidence to lattice research; only that role chooses the next action.
The current ordinary-file research handoff carries the resulting candidate
to numerical research and returns its evidence to lattice feedback. It does
not require a predecessor Study or reinterpret the lattice proposer's action.
A research context can retain a candidate without supplied checks, while study
preparation still requires its own conformance evidence. The selected-check
reader follows original request and bound evidence, not every calculation in
the producer invocation, and grants no generated-checker qualification.
The driver reopens each actual result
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

</details>

</details>

<details>
<summary><strong>3. Repository lifecycle</strong></summary>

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
owner; current retained categories use their evidence owner. The single passive progress
CLI uses the live backend telemetry owner. This cut does not establish
complete enforcement for every operational script. Remaining boundary gaps are not
permission for new live-to-claim dependencies.

Classification is not a reason to retain or delete code. P1-R can reorganize
modules, clarify interfaces or add necessary support without removing a source.
When retirement is justified, map the affected responsibility, including dynamic
includes, artifacts, gates, active processes and supported recorded-result
reads; qualify the retained science before removing an obsolete or fully
replaced predecessor. Independent mathematics, useful extension points and
required adverse controls remain. Moving, relabelling or compressing source
does not demonstrate a smaller implementation or improved research usability.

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
checks or the actual identity and retained-result owners.
Completed-result readers check recorded inputs and evidence, not equality with
today's implementation; a non-self-contained historical pair claim used by a
maintained consumer still requires its full exact replay. Hashes do not replace
mathematical checking.

The physical census is in [status](../STATUS.md#current-code-state).
The [P1-R roadmap](ROADMAP.md#p1-r--physical-repository-focus-and-usability)
owns the finite reconstruction scope and unresolved joint scale disposition;
neither the first extraction wave nor documentation contraction closes it.
Lean source generation remains
`GENERATED / NOT_CHECKED` without actual separate Lean evidence. Unavailable
historical G5 proof bytes remain unavailable, not silently regenerated authority.

</details>

<details>
<summary><strong>4. Proposal lanes and methods</strong></summary>

## 4. Proposal lanes and methods

Coordinates and methods are orthogonal:

```text
coordinates: bounded enumeration/coverage | symmetry/structured construction
methods: deterministic | LLM | GAP | literature-informed | human | other
```

Both coordinates produce categories and neither exhausts the other.
High-rank/genuine-multiplicity symmetry plus LLM method research is the
scientific priority. Bounded enumeration answers selected finite questions,
not a prerequisite to structured search. Immutable coordinate identifiers
remain unchanged; [Roadmap](ROADMAP.md#next-execution-sequence) owns work order.

The program registry and each actual manifest/verb own advertised capability,
not a second copied family inventory in this document:

| Program | Boundary |
| --- | --- |
| `finite-symmetry`, `symmetry`, `extension` | Selected existing structured constructor subsets and parameter actions; no arbitrary root-data or extension promise |
| `stacking` | Complete retained scalar/matrix products and selected subcategories |
| `method-development` | Authorized isolated Python/Julia programs, revision and untrusted reuse; complete NF/NFR output or a research report |
| `free-exploration` | Registry-owned union under the same worker allocation, not another program store |
| `gauging` | Original-parent A4-in-S4 split-C2 construction for the qualified cyclic-cocycle powers zero and one, not arbitrary gauging |
| `rings`, `orbifold` | Unsupported public program execution; existing mathematical ring tools are separate |

Parameter orbits use the full declared action but are not category identities.
A constructor outside a public menu remains usable only through its actual
qualified interface, not a name-to-family guess. The web `operator` belongs
to human operations, not category research, scientific acceptance or solver
lifetime.

`search.programs.method_development.verbs` owns experimental versions,
statements, inputs, attempts and feedback in the existing worker ledger.
`run_method`/`apply_method` select authorized retained inputs or current/prior
research reports, execute through the existing confined backend, and admit
complete output through the shared mathematical input contract. The only category execution
profiles are complete N/F and complete N/F/R, each accepting scalar or
multiplicity indexing. A report produces no category or verdict.
Generated and reused methods share one execution/intake path. Their `validate`
entry delegates to `search.programs.validate` and the ordinary evidence/verifier
owners directly; complete outputs bypass the constructor table and never solve
missing coordinates. Actual method,
version and input provenance survives without a synthetic construction record.
Failure feedback reads the selected original receipt/kernel, whereas
report/history reads need no verifier. A revision or authorized source reuse
creates a fresh experimental output, never an inherited validity verdict.
Recorded helpers remain the method's actual mathematical source, not today's
helper bundle or an admission hash. Current helpers are captured only when
creating a method version; even a cold import or advertisement of recorded
method tools does not read that bundle. Local execution, authorized reuse and
history reads use the selected recorded inputs. These are research-specific consumers of
the shared operations, not a second mathematical pipeline or research store.

`search.programs.retained` owns the shared `list_retained` verb, served directly
by method-development, stacking and gauging. Standalone method research can
discover its permitted parent IDs without borrowing another program's tools.
The same owner yields one fully checked root at a time. Inventory
consumers project metadata before collecting it; selected construction/method
consumers retain their actual inputs. Default scalar pair allocation keeps only
the parent prefix needed for the requested slots, without skipping root checks
or changing its identity/result ordering. No persistent pool index or proof
cache is involved.

The launch-owned execution grant controls backend/time/RSS/output allocation;
a method cannot enlarge it or mutate trusted source, completed DBs, credentials
or other sessions. Absent a grant, the existing Python-only defaults remain
60 seconds /2 GiB /1 MiB. These are configurable execution defaults, not a
mathematical high-rank limit or the development machine budget.
Julia receives the selected project/package trees and a recorded helper bundle,
not arbitrary host-source access. The bundle reuses existing exact codecs,
coefficient fields and finite-abelian near-group construction mathematics.
The source reader and constructor depend on these mathematical owners, not on
`Verify`; complete source-to-N/F binding belongs to the verifier. In-memory
matrix assembly and file output share `SpecIO.matrix_spec`. Generated methods
still return complete data for ordinary verification; source checks are not
category verdicts. Reuse reads the original method's actual helpers, including
older codec-only bundles, without requiring today's source. Backend failure never authorizes unconfined
execution. The [case-study policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
owns precise grants and experimental-versus-trusted adoption.

History is inspectable as untrusted research, without re-executing methods or
reopening every proof. Reuse copies selected source/helpers once per run;
every new complete output is verified. Explicit withdrawal blocks reuse.
Adapting a retired execution profile means a new ordinary proposal with a
predecessor, not a compatibility runner or inherited success. No separate
memory, certified-method registry or source/statement hash graph is required.

Validation preserves every attempt, typed nonresult and actual cost.
The proposal and method owners publish each completed slot or experiment to
the existing atomic worker ledger before starting the next input. A later
interruption leaves that completed prefix readable; it does not complete the
remaining allocation, resume an unfinished process or grant category validity.
`candidate_outcome` supplies feedback/yield semantics from recorded proofs.
Complete verified but unidentified matrix output is not distinct-terminal
yield. Retried candidates keep earlier attempts in history rather than stale
identity fields; failed slots are not fabricated candidates. Automatic method
allocation requires complete comparable occurrence/outcome/cost evidence,
not candidate-file counts or missing-run exclusion. Allocation cannot revoke
a completed proof or change scientific acceptance.

The tool-using DSH research interface and zero-tool `backends.proposal`
transport have different information-access contracts. Local development/API
transport does not itself prove usable research or model advantage;
`evidence.agent_run` reads its original completed observations. Credentials
remain local. Reuse qualified studies and select a new question only for an
actual capability/scientific gap, with a strong mathematical baseline and full
verification/identity/retention costs. Known-family controls are not novelty
or a permanent model-share decision.

</details>

<details>
<summary><strong>5. Trust boundaries</strong></summary>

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

</details>

<details>
<summary><strong>6. Python, Julia, and native backends</strong></summary>

## 6. Python, Julia, and native backends

Python owns new control, contracts, filesystem behavior, failure semantics and
evidence. A native backend remains for justified exact mathematics, a measured
kernel, independent evidence or a required historical replay. A language change
follows the [fixed-workload qualification](../PROJECT_CONTINUITY.md#choose-languages-per-fixed-workload)
and solver-first migration order. That order does not make generic solver
completion a prerequisite to independent high-rank/multiplicity research.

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
actually used: a selected Python path need not launch Julia.

`verification/environment.py` owns the source-blind process environment for
object, dependent, coverage, quotient and pair checks. Both inherited and
explicitly supplied environments remove external-source, prior-product and
candidate-search controls; runtime selection, operational controls and stderr
diagnostics remain available. This is a direct execution rule, not a global
boundary registry, source-token inventory or an admission gate. Changes to a
kernel's actual environment inputs need affected behavioral checks.

The native worker reports its actual runtime in the same execution rather
than requiring a separate preflight probe. Historical reads validate recorded
runtime evidence without equality to today's pin. `backends.julia_process`
owns process/runtime selection and exact-response transport; source-blind
environment handling remains `verification.environment`.

The primary exact kernels are `Verify`/`ClosedScalar`, `SpecIO`/`Exact`
and `CoefficientFields`; identity and completion retain the separate
mathematical owners in section 2. Matrix hexagons contract supported channel
indices without dense block-diagonal maps. Full unit, value, inverse and
both-orientation checks remain, with independent C6 separate. Unit-containing
pentagons reduce by checked Kronecker identities and remain in the complete
denominator; the independent polynomial compiler tests the reduction with
free nonunit coordinates, not only known valid examples.

Field selection responds to actual block/equation cost or explicit coordinates.
A million-predicate heuristic is not a verification cap. Every equation runs
in QQBar or a faithfully checked field, including every actual coefficient
image and any conjugates required by that operation. Hexagon and splitting-basis
field equations need no added conjugates; row-isometry and metric consumers
retain their required conjugate images.
Exact trace-form dimension, scheme multiplicity and category counts must not
be conflated. Near-group normal-gauge formulas replace the retired Cuntz
word/context expansion; sufficient source proof still checks every premise
and binds all original F values. No arithmetic optimization grants a theorem
or changes the fallback/nonresult boundary.

Ordinary representation, exact source and selected GAP methods are proposal
capabilities, not additional verifier authorities. The finite Rep(A4) theorem
replayer retains both parents and every theorem premise; it is not a global
matrix quotient. Keep independent mathematics when replacing a kernel or
protocol. Fixed input, complete output/failure, original-read and whole-path
cost checks qualify a cutover; a smaller dependency graph alone is not physical
P1-R contraction.

Approximate physical numerics belongs to its numerical-methods owner and
uses binary64/complex128. Exact algebra remains exact. Memory capacity comes
from the execution host's authorized allocation and local configuration;
prioritize time within safe aggregate headroom. Historical small-machine
profiles are diagnostics, not production constraints. Prior measured stage
cost follows it across wrapper renames.

</details>

<details>
<summary><strong>7. Long computation, progress, and resume</strong></summary>

## 7. Long computation, progress, and resume

Known-long work uses immutable source and fresh external output. Reuse a
suitable frozen checkout/environment instead of copying one for each run;
keep development independent. Local compute itself runs in named `tmux`
with one passive watcher per task. Batch numerical work follows its
[compute-side lifetime boundary](design/numerical-input.md#execution-lifetime-and-backend-choice).
Neither inference nor a monitor connection owns compute lifetime.
`tmux` does not survive host shutdown.

Progress must come from inside the expensive phase: paired entry/return/failure,
finite completed/total, or actual basis/queue/degree movement when total work
is unknown. Native Singular and witness callbacks feed the existing
`backends.singular_progress` and passive
`scripts/watch_operational_progress.py`; no extra scheduler or authority
envelope is involved. A paced callback cannot report while its kernel never
reaches it. Qualify changed observation paths before heavy launch, preserve raw
diagnostics if observation fails, and invent no percentage or ETA. Hour-scale
silence prompts investigation, not automatic termination.

Both scalar proposal and category-verification workers use serial exact JSON
returns with diagnostics on stderr; mathematical witnesses retain their fresh
request directories and independent checking. EOF ends an idle worker.
Python owns draining, child cleanup and typed failures. Native scalar stdout
redirection drains Julia/C buffers while diagnostics remain separate.
Diagnostic display bounds never truncate a scientific return or mint a
negative from a crash.

Resume skips only independently validated/reopened whole attempt units under
identical scientific inputs, selected source/runtime/rules and denominator.
Partial Singular bases, Newton/compiler/verifier state are not resumable
results. Completed category/proof DBs are outside attempt-resume policy.
[Operating guidance](INSTALL_AND_OPERATE.md) owns commands, detailed process
handling and storage lifecycle; do not recreate a durable-supervisor framework.

</details>

<details>
<summary><strong>8. Evidence and publication</strong></summary>

## 8. Evidence and publication

Byte references identify retained inputs and evidence; they prove no mathematics.
Publish a result root only after its complete recorded inventory and joins
are checked. Single-construction retention reopens its staging result before
the atomic directory rename; later public reads validate freshly. Scalar
batch publication checks the entire physical inventory around its root-last
reference list and does not repair an already published damaged root.
These owners need not use an identical filesystem protocol.

Attempt recovery never mutates a completed result. Changed or disproved
science creates an explicitly scoped successor; original historical evidence
remains read-only. Method delivery, independent receiving, publication and
product activation are separate decisions.

</details>

<details>
<summary><strong>9. Validation architecture</strong></summary>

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

</details>

<details>
<summary><strong>10. Realization, product, and knowledge boundaries</strong></summary>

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

</details>

<details>
<summary><strong>11. Architectural invariants</strong></summary>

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

See the [P1-R roadmap](ROADMAP.md#p1-r--physical-repository-focus-and-usability)
for current acceptance. [ADR 0053](decisions/0053-scientific-mainline-repository-contraction.md)
records the original extraction/contraction decision, not a mandate to treat
every later refactoring unit as a deletion.

</details>
