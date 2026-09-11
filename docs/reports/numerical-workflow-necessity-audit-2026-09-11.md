# Scientific necessity of the numerical workflow

This audit asks whether the realization workflow follows the scientific
question, and whether each module, tool and harness has a necessary, clear
responsibility. It examines the checked Hamiltonian handoff, numerical
experiment choice, execution, evidence, interpretation and feedback. It does
not requalify the internal category algorithms or claim that an executable
refactor is complete.

The reviewed numerical source is `df2bee41`; the full-chain source is
`d5a4a7e3`. The subsequent full-chain `716a3456` change clarifies and tests
per-job thread environments; its production delta is documentation/help text
and does not change the scientific restrictions reproduced here.

## Conclusion

The scientific responsibilities are justified, but the current interfaces do
not consistently follow them. In particular, `first_round` combines a fixed
research recipe with access to general numerical capabilities. Its fixed
ordering is a legitimate choice for one declared experiment, not a necessary
stage between receiving a Hamiltonian and doing numerical research.

The required change is to remove that compulsory coupling using existing
owners. Renaming `first_round`, making a second wrapper, or moving its policy
into C would preserve the problem. Line-count reduction and small duplicate
computations are secondary to restoring scientifically useful experiment
choice and evidence reuse.

## Scientific mainline and supporting mechanisms

```mermaid
flowchart TD
    T["Verified category and explicit physical target"] --> P["Lattice proposer: candidate and construction claims"]
    P --> H["Checked physical Hamiltonian"]
    H --> N["Blind numerical agent: question and experiment choice"]
    N --> J["Bound experiment: instance, method, allocation"]
    J --> D["Numerical calculation and validity checks"]
    D --> E["Spectrum, states, observations, errors and missing evidence"]
    E --> N
    E --> A["Frozen blind analysis"]
    A --> V["Target comparison and physical assessment"]
    T --> V
    V --> P
    C["C: launch, observe, control and collect jobs"] -. executes .-> J
    X["Harness: isolated context and typed tool access"] -. supports .-> N
```

These are logical responsibilities, not a request for one new module, process
or LLM per box. A numerical agent can select experiments, inspect progress and
interpret results in one blind research context across multiple sessions and
jobs. A prepared study is a bounded experiment within that research, not the
Hamiltonian-level research lifecycle itself.

Three distinct records need reproducibility: the physical subject; each
submitted experiment, including declared internal adaptation; and the
observations/initial analysis used for target comparison. Later experiments
can follow earlier observations without rewriting any of those records.
Target-blind numerical work still excludes predicted degeneracy and lattice
proposer rationale. Target comparison remains downstream of frozen evidence.

## Responsibility review

| Existing owner or interface | Necessary purpose and scientific boundary | Audit disposition |
| --- | --- | --- |
| Public category readers, target interpretation and `category_handoff` | Supply complete checked category data and explicitly qualified physical interpretation to lattice proposal. Category validity alone does not establish a physical realization. | Retain this upstream boundary; no new numerical theory reader. |
| `lattice_program`, physical contract and model checks | Produce an explicit Hamiltonian and distinguish source fidelity, physical consistency and proposed mechanism. A small residual for the wrong compiled operator would not validate the model. | Retain; numerical policies stay outside the physical contract. |
| `numerical_input` | Export the same physical definition without target metadata, preserving exact coefficients, operator order, grading and geometry. | Retain the information boundary; it is not a planning module. |
| `numerical_program` and the numerical agent | Express experiment requests and retain their outcomes and blind interpretation. | Make this the direct access point for useful numerical operations; its prepared-job path currently permits only the already selected study. |
| `dense_reference`, `matrix_free`, `low_energy` and qualified native solver adapters | Represent and solve the actual finite Hermitian problem using double precision. Dense reference and partial iterative methods have different storage and coverage roles. | Retain the qualified mathematics; this audit supplies no reason to replace solvers. |
| `spectral_window`, coverage counts, guards and frame checks | Distinguish returned-pair convergence, low-index/multiplicity coverage and subspace accuracy; preserve unresolved alternatives. | Retain these distinct checks. They are not redundant merely because they inspect the same eigensolve. |
| `first_round_observables` | Compute specified physical projections, correlations and ordinary EE/ES from appropriate retained states and physical partitions. | Retain the estimator mathematics; remove its compulsory coupling to one bundled measurement recipe. |
| `finite_size` and physical size/geometry comparison | Evaluate a declared finite-size question with explicit family, assumptions, error scope and missing points. | Retain explicit conditional analysis. A read-only guide should not silently initiate or repeat fitting. |
| `first_round` | Currently select methods/sizes, enforce ordering, allocate probes, compute observations, aggregate sizes and drive a complete batch. | Contract to an explicitly selected recipe/driver only if a remaining consumer needs it; remove it as a universal access prerequisite. Do not create separate frameworks for the extracted responsibilities. |
| `numerical_jobs` and `numerical_execution` (C) | Bind numerical requests to durable jobs, allocate resources, observe/log, control and collect original results. | Retain minimal execution. The hard-coded first-round stage is adapter policy, not a requirement of C or ED. |
| Program registration, `dshworker` and DSH worker bridge | Give a role typed tools and an isolated catalogue; transport calls and retain their outcomes. | Retain necessary access/transport. They have no scientific authority to choose a phase, a useful size, a manifold or a fit. |
| Claim-scoped qualification and cost drivers, including `ed_qualification` and `ed_size_controls` | Test numerical methods against independent spectra, adversarial cases and measured complete costs across physical families. | Retain experiments needed to qualify a proposed method change; they are not compulsory stages for every Hamiltonian. A completed experiment does not justify a permanent live wrapper. |
| `study_handoff` and `comparison_program` | Join the original physical model and all frozen attempts to a separate target-aware interpretation, then return evidence to lattice proposal. | Retain identity and exposure boundaries. Checked citations establish binding, not correctness of an agent's physical conclusion. |

The distinction between a tool and a scientific decision matters. `plan`
should bind and check the experiment requested by the numerical agent;
`submit` should launch that request. `inspect`/`progress` expose execution
facts; `collect` reopens the original output. `analyze` records an
interpretation; it does not prove it. A general `guide` can explain available
capabilities and missing evidence without being the authority that selects the
only permissible experiment.

## Reproduced restrictions on scientific work

Ten bounded checks retain actual public-worker calls and outputs under work
key `numerical-workflow-audit-dhef82c1`. Five dense calculations and one
matrix-free calculation use finite dimensions 4 through 32. Two injected
implementation failures test diagnosis and continuation. No model call or
large ED run was needed; the allocation is four threads, with tiny kernels
allowed to remain serial. The allocation is not a performance comparison.

1. **General capabilities require a fixed recipe.** A valid manual physical
   task is refused by `numerical_jobs.prepare`; enabling `low_energy` without
   `first_round` is also refused by policy validation. The manual worker does
   successfully solve an independently selected three-site massive fermion
   chain in `float64`; all eight energies agree with its independent complete
   spectrum to `2.22e-16`. The fixed recipe refuses that same size as the first
   experiment when its declared order starts at two sites. This is a policy
   restriction, not a failure of the requested physics or numerical method.

2. **One failed experiment ends the fixed sequence.** An injected failure at
   the first size produces `implementation_failure` and a next action of
   `analyze`, while the later size remains preflight-ready. The original
   failure is retained honestly. Stopping this batch can be a chosen policy;
   requiring a new whole study to choose any independent next experiment is
   not a universal scientific dependency. The same guide also stops growth
   after a wholly unresolved partial window.

3. **Measurements cannot be selected independently of the solve.** The role
   exposes no retained-state measurement operation. Its text `read` cannot
   substitute for an estimator on the archived arrays. The existing recipe
   chooses prefixes using its evidence/allocation policy and requests a whole
   onsite/pair or entropy bundle. An estimator-only 18-qubit control costs
   527,272 proxy elements for the q=1 local bundle and 9,489,344 for q=1 plus
   q=18. Against the default 1,000,000 proxy, the latter defers the whole local
   bundle although the former fits. No 18-qubit vectors were allocated in this
   check, and no claim is made that these q values describe that model's
   ground manifold. Explicit requested observables and subspaces should be
   assessable separately; silently dropping a requested q is not the remedy.

4. **Reading, computing and interpreting are mixed.** After actual sizes
   2, 3 and 4, two identical `guide` calls and `analyze` invoke the declared
   finite-size assessment three times, with unchanged scientific arrays. One
   actual partial solve also calls the spectral screen twice and serializes
   exactly equal prefix payloads in two places. These are direct signs of
   misplaced ownership, not evidence of a large measured runtime penalty.

5. **Failure records lose the cause needed for review.** Injected solver and
   local-estimator exceptions retain generic failure status but neither the
   exception type nor detail reaches captured stdout/stderr. A failed local
   estimator leaves the state archive unchanged and allows the separate
   entropy result to survive. That preservation is correct; the missing cause
   prevents useful diagnosis. Trusted logs can retain diagnostic detail while
   the blind tool projects a safe typed failure. Adding a new review agent
   cannot recover information that the producer has discarded.

The probes do not establish a false accepted eigensystem or missed degeneracy.
The partial control returns `partially_stable`, not complete coverage. The
existing allocation ratio is not represented as proof of exact GSD. The
concern here is which scientific operations can be requested and how their
evidence is retained, not a new adjudication of the qualified adaptive solver.

## Contraction and verification boundary

Use the existing numerical-program owner to bind a selected finite experiment
with applicable solver options and resource estimates, and the existing C
adapter to execute it. A deterministic batch may still predeclare useful
internal adaptation and proceed without an LLM. Research decisions beyond
that batch must remain available to the numerical agent. Trusted preparation
is a transport/execution boundary; it does not imply that the lattice proposer
owns numerical policy.

Expose explicit retained-state observations and declared size analysis through
the existing numerical owners. Keep solver convergence and spectral coverage
checks with the calculation that produces them. Keep physical partitions,
operator applicability and uncertainty with observations. Reuse completed
results; additional analysis must not rewrite their original provenance.

Only then remove obsolete compulsory dispatch and duplicate aggregation from
`first_round`. Review dynamic stage invocations, frozen source closures,
collection and history readers before retiring any executable. Renaming the
module without removing those dependencies is not a contraction. The names
of the eventual tools are an implementation choice, not a reason for another
schema or manager.

The selected cut must demonstrate useful behavior as well as refusal:

- Receive a physical Hamiltonian, choose a dense or low-energy experiment,
  execute synchronously when bounded or through C when selected, and freeze
  its actual definition without a compulsory research recipe.
- Reuse qualified retained states for a newly selected physical observation
  without an eigensolve; preserve all requested q values, coverage and errors.
- Keep a failed or unresolved experiment while permitting a justified
  independent follow-up. A target-blind choice cannot use expected GSD.
- Perform explicit conditional size analysis without recomputation on mere
  inspection. Reopen original collections and all failed attempts unchanged.
- Preserve real/complex double arithmetic, physical-input binding and the
  separation of numerical evidence from target-aware interpretation.

Periodic review remains a supporting execution obligation. C already retains
startup/due-review information and samples execution. A small connection in
the existing harness can invoke the numerical agent; that agent reviews logs,
numerical checks and scientific progress. An autonomous wakeup is not currently
connected. It should not become a new scientific workflow stage, per-job LLM
manager or independent C research context. Settle the operations being
reviewed before expanding their orchestration.

No live implementation, dependency, completed scientific archive or solver
setting is changed by this audit. Current responsibilities and the selected
follow-up order are recorded in the existing architecture and roadmap.

## Retained evidence

The external audit contains the probe source, all actual inputs/outputs, two
injected-failure logs, the bounded result record and a 24-file source manifest.
Hashes bind this audit only; they are not mathematical verification:

- `audit_probes.py`: `c754cf6143e9ed75a79971a3522de2cd84fb3d926c00b8ceb3f552a3cd3d2643`
- `audit-probes.json`: `17de9f1350107ea579a3e231ed990b1e66e76ab0276887787bbbdea47c93299b`
- `audit-probes.log`: `ff4c8ec6aa86135d02c6aaa5a0276121108f6f77407d36fdc8e1bf385ef60397`
- `audit-manifest.json`: `7f08ae330e1027d6eb0d9dc7fd153efef81509024dd80e0855132bf05dc5de74`

Existing larger numerical assurance remains in the
[parallel solver comparison](parallel-matrix-free-policy-2026-09-11.md),
[physical chain controls](numerical-open-chain-scaling-controls-2026-09-11.md),
[original ququart band](numerical-invariant-ququart-band-2026-09-11.md) and
[minimal C qualification](minimal-numerical-execution-review-2026-09-11.md).
Those are evidence for their declared methods and physical subjects, not a
justification for keeping a compulsory fixed research sequence.
