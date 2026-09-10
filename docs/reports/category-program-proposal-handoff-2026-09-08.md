# Category-program output to lattice-proposer input

P0/A connects an actual category-agent run to a complete, separately interpreted
lattice-proposer input. The qualified route is the existing constructor-backed
`finite-symmetry` program and the bounded strict pointed-V4 interpretation.
Known categories suffice. This increment neither produces a new Hamiltonian
nor closes the remaining proposal/check/numerical-feedback episode.

## Ownership and delivered behavior

The existing program still owns proposal and routes candidates through public
completion, exact verification, identity and evidence writers. Its validation
reply now includes immediate `identity_comparison`: `first_observed`,
`duplicate` or `not_computed`, scoped to earlier successful validations in the
same run and identity domain. The identity algorithm is unchanged. This fixes
a feedback gap: final host accounting was previously too late to inform the
agent's next proposal. A duplicate remains a usable known category, and no
comparison implies novelty.

[`category_handoff`](../../prototype/autotqft/realization/category_handoff.py)
reads a snapshot of the actual worker ledger. It reopens every recorded positive
through the public category exporter and checks its candidate bytes, retained
result and qualified identity. An explicit validation ordinal selects a target;
all proposals, validation outcomes, recorded errors and optional host policy
denials remain available. Host accounting adds provenance, not validity
authority or a guarantee that a producer has finished.

The handoff reuses `lattice_task` and its immutable input writer. Complete
N/F/R, conventions, constructor parameters, origin and evidence references
remain in `category.json`; the chosen physical interpretation and category
feedback are separate resources. The output must be outside the source run.
Unresolved, rejected or unsupported category outcomes create no task.
Unavailable interpretation preserves category validity and also creates no
task. Inconsistent inputs fail rather than creating partial success.

The [input design](../design/category-proposal-input.md) and
[operating commands](../INSTALL_AND_OPERATE.md#category-program-handoff) define
the public interfaces. No category algebra, model inference or eigensolve runs
while preparing this handoff. Target data remain outside the physical lattice
contract and target-blind numerical inputs.

## Qualified physical interpretation

[`tqft_interpretation`](../../prototype/autotqft/realization/tqft_interpretation.py)
checks the actual fusion operation and braiding, preserving supplied labels and
their order. It does not dispatch on a category name, record ID or matrix code.
The supported presentation has V4 pointed fusion, supplied F=1 and real sign
braiding. The consumer checks bicharacter and balancing equations, trivial
transparent sector and exact modular relations under an explicit positive
unitary ribbon choice.

Outputs include fusion and duals, quantum dimensions and D, normalized S,
twists and topological T, the Gauss sum, central charge modulo eight, conditional
closed-surface ground-space counts, the entropy constant and Lagrangian
subgroups in this profile. Absolute central charge is unset; T has no absolute
framing phase. The finite-lattice exact degeneracy is not inferred. Entropy
predictions state vacuum, region and scale assumptions. These conventions
follow the pointed quadratic-form description and ribbon/modular identities
in [Braunling](https://arxiv.org/abs/2005.05243v1) and
[Tensor Categories](https://math.mit.edu/~etingof/egnobookfinal.pdf), with the
entropy constant interpreted as in
[Kitaev and Preskill](https://arxiv.org/abs/hep-th/0510092v2).

Other gauges or profiles return `unsupported`; failed checked premises return
`inapplicable`. Neither is a category rejection or a nonrealization theorem.
The existing finite-symmetry vocabulary already selects eight nondegenerate
points. Transparent and malformed presentations are boundary controls, not
additional outputs attributed to that vocabulary. The historical pointed
walkthrough and its source-bound results are unchanged.

## Actual agent episode and handoff

Work key `p0a-category-episode.Z9zv0d` identifies the external local archive.
The bounded run used the existing pinned DSH host and local-login adapter;
credentials and provider settings are not repository inputs. The category
agent was asked to exercise clearly labelled malformed and duplicate controls,
then use the observed feedback for another proposal. No desired phase or
Hamiltonian construction was required.

| Proposal | Recorded result | Immediate identity feedback |
| --- | --- | --- |
| `0000`, deliberate off-stratum control | No candidate ID; `malformed_or_off_stratum` retained | No validation |
| `0010`, corrected choice | Complete verification, identity and retention | `first_observed` |
| `0010`, deliberate repeat | Complete verification, identity and retention | `duplicate`, prior validation 1 |
| `1011`, subsequent choice | Complete verification, identity and retention | `first_observed` |

The model explicitly cited the duplicate feedback and changed the quadratic
profile of its final choice. These are three genuine positive retained
validations, with two scoped identities. No resource failure, unsupported
validation or budget denial occurred in this model run; those paths are tested
separately with explicit controls.

The accounting record is
`autotqft-dsh-run-sha256:8915b18ccfd376f55f31d6d74825894f267dfe300a1f30cd18b6afd4b9849928`.
Validation 1 was selected by ordinal before deriving target data. Its result is
`finite-symmetry-verified-category-sha256-82d65be07b9e973f9cc8d77e6f3cc1ad1d1e53dad31a531959a24888fca7e652`.
The prepared task manifest has SHA-256
`715e024b090c82d95e1f2c8c189084380905645744ab1db54c9a0b277552845b`.

A fresh real `lattice-proposal` Worker, driven by deterministic qualification
code, read all eight catalogue resources over 29 pages and reproduced every
input byte. It refused category validation. This checks the actual role input;
it is not a second LLM proposal. The archive retains the prepared task, complete
category feedback, all three qualified interpretations, reader checkpoint and
`handoff-check.json`, including source-file bindings. Original retained evidence,
worker ledger, session log and accounting bytes were unchanged by the handoff.
No backend process was started during interpretation or task preparation.
The actual CLI also prepared validation 3 as a separate task. The model launch
returned exit 0, removed its temporary host home and left no auth file in the
episode archive.

The first two interpretations have twists `[1,1,1,-1]`; the third has
`[1,-1,-1,-1]`, in the supplied order. Their common D, surface counts and entropy
constant do not erase that distinction. No lattice realization or measurement
is implied by these derived theory data.

## Qualification and remaining scope

The focused tests cover every point in the supported stratum, reordered and
renamed labels, transparent and broken-bicharacter controls, and an unsupported
nontrivial-associator presentation. Actual public verifier/identity/retention
fixtures exercise complete handoff and duplicate reuse. Resource and unsupported
validation exceptions are explicitly injected nonresults; no positive evidence
is fabricated. Other controls cover source substitution, path escapes,
output aliases, category/interpretation mismatch, CLI nonready output, optional
DSH accounting, policy denials and cross-role access.

The actual run exposed a mistaken `run_id` lookup at the optional DSH-accounting
join. It now uses the existing `run_record_id` field, with a focused regression
that also preserves denials and rejects a mismatched program. This was a
consumer error; category evidence and host accounting were unchanged.

Validation passes include 36 focused interpretation, category-handoff,
lattice-program and worker cases, the 10 existing category-export cases and
nine downstream study-handoff cases. The TypeScript build and all seven pinned
DSH composition controls pass. The ordinary development gate also exposed two
previously unregistered numerical CLI controls. Their existing spectral-probe
selection and observable-work-budget semantics are now classified in the
boundary registry, without changing numerical behavior. The registry check and
21 existing first-round tests pass. Scoped file-link and privacy checks pass.
After the registry correction, the full ordinary G0/G1 development gate passes,
including the cross-cutting Julia scientific kernel. No stronger scientific
release or assurance gate was requested or inferred.

Broader TQFT interpretation, general category-program qualification and open
lattice proposal checks remain separate work. P0/B is the next integration
step; the independent numerical execution and low-energy work packages retain
their own ownership. No new numerical capability or full-chain completion is
claimed here.
