# Open lattice research and a checked scoped stop

This historical report records the first actual lattice-proposer episode with
public literature retrieval and confined proposal calculations. The proposer
investigated a microscopic implementation change, found that its selected
mechanism fails, and stopped without submitting a realization candidate.
Independent source and spectral checks support that scoped conclusion. No
finite-lattice phase, novelty, numerical handoff or DB admission is established.

The live owners are [lattice_program](../../prototype/autotqft/realization/lattice_program.py),
[lattice_research](../../prototype/autotqft/realization/lattice_research.py) and
the existing physical contract. The separate
[claim-scoped review](../../prototype/autotqft/realization/subdivision_shielding_check.py)
is a reviewed transcription and calculation for this note, not a general
formula parser or a live dependency of the proposer.

## Actual input and research question

The task reuses the actual [P0/A category episode](category-program-proposal-handoff-2026-09-08.md),
with complete retained N/F/R, conventions and provenance, and the separate
checked `strict-pointed-v4-positive-ribbon@v1` interpretation. The latter derives
the target's four dimension-one anyons, twists `(1,1,1,-1)`, total dimension two,
conditional genus counts and entropy constant; it does not assert a lattice
phase. No candidate Hamiltonian, constructor choice or fixed ansatz was supplied.
The normative contract and authoring guide contain ordinary syntax examples;
this was a literature-informed task, not a source-blind trial.

The [research brief](../design/examples/first-open-lattice-proposal-task.md)
asks the proposer to identify a specific implementation problem from actual
sources, propose and examine a microscopic change, and preserve unsuccessful
results. It does not require novelty, a positive model, or a numerical study.

The actual model selected an all-qubit, three-spin subdivision of square-lattice
star and face interactions. Its question was whether adding diagonal occupation
couplings between adjacent mediators could cancel a leading overlap correction
and support stronger mediator coupling. Availability of literal equilibrium
three-spin interactions was an assumption, not an established hardware result.

Four arXiv metadata searches and four PDF fetches were retained. Source-text
delivery was audited from the paginated tool calls:

| Retained source | Extracted characters delivered / available | Role in the proposal |
| --- | ---: | --- |
| [Oliveira and Terhal, quant-ph/0504050v6](https://arxiv.org/abs/quant-ph/0504050v6) | 40,000 / 67,722 | Known mediator subdivision; the second-order baseline is not new |
| [Brell et al., 1011.1942v4](https://arxiv.org/abs/1011.1942v4) | 24,000 / 115,229 | Perturbative two-body realization benchmark |
| [Bravyi et al., 1207.1443v2](https://arxiv.org/abs/1207.1443v2) | 24,000 / 67,541 | Three-qubit subsystem-code benchmark |
| [Ocko and Yoshida, 1107.2697v3](https://arxiv.org/abs/1107.2697v3) | 36,483 / 36,483 | Non-perturbative gadget and shielding comparison |

These delivery counts do not certify comprehension or correct text extraction.
The original PDF bytes remain authoritative for source review. Three papers
were only partly read, and non-arXiv literature was not searched. No exhaustive
comparison or novelty finding follows. The mechanism result below is checked
against the explicit trial, not inferred from those sources.

## Trial and the failed cancellation mechanism

On a periodic square lattice with `Lx,Ly >= 2`, each cell has ordinary qubits
`h,v,u,w`: horizontal and vertical edge spins, a vertex mediator and a face
mediator. Their positions are `(1/2,0),(0,1/2),(0,0),(1/2,1/2)`, respectively.
Use Pauli X and Z, `n=(I-Z)/2`, and tensor order increasing y, x, then h,v,u,w.
Write

```text
P_r = X_h(r) X_h(r-ex),       Q_r = X_v(r) X_v(r-ey),
R_r = Z_h(r) Z_h(r+ey),       T_r = Z_v(r) Z_v(r+ex),
A_r = P_r Q_r,               B_r = R_r T_r.

H = Delta sum_r (n_u(r) + n_w(r))
    - g sum_r X_u(r) (P_r + Q_r)
    - g sum_r X_w(r) (R_r + T_r)
    + eta Delta sum_r sum_{d in {0,ex,ey,ex+ey}} n_u(r+d) n_w(r).
```

All occurrences are counted once with periodic reduction, without deduplication
or an extra Hermitian conjugate. `Delta > 0`, `g >= 0`, and eta is real. Uniform
couplings are an explicit choice of this trial, not a contract assumption.

The empty-mediator expansion reproduces the known second-order term
`-(2 g^2/Delta) sum_r [(I+A_r)+(I+B_r)]`. The research question concerns the
fourth-order interaction between an incident star and face. For the six-data,
two-mediator local cluster, define

```text
S = X1 X2 + X3 X4,           U = Z1 Z5 + Z3 Z6,
A = X1 X2 X3 X4,            B = Z1 Z3 Z5 Z6,
H_local = Delta(n_a+n_b+eta n_a n_b) - g(X_a S + X_b U).
```

The proposer's exact Pauli algebra and virtual-path diagnostics give a spectral
AB coefficient `8(eta+3)/(eta+2)` in units `g^4/Delta^3`. Independent review
derives this coefficient through a different calculation:

1. Construct the local Hamiltonian directly in the computational basis.
2. Block by the conserved operators `A Z_b` and `B Z_a`, checking both sector
   preservation and reconstruction of every projected amplitude.
3. Compute the characteristic polynomial of every vacuum-connected block.
   Each sector has 16 equivalent vacuum branches; the connected blocks have
   dimension three, or one in the `(-,-)` sector.
4. Expand the root starting at zero. In units `g^4/Delta^3`, the fourth-order
   coefficients in sectors `(++),(+-),(-+),(--)` are respectively
   `64, 16(eta+1)/(eta+2), 16(eta+1)/(eta+2), 0`.

Their signed combination gives `8(eta+3)/(eta+2)`. Its only zero is eta=-3;
eta=-2 is a singular denominator, not a cancellation point.

For the bare auxiliary Hamiltonian, let N be the occupied-mediator count and K
the occupied vertex-face incidence count. Degree four implies `K <= 2N`.
For negative eta, `H0/Delta >= (1+2 eta)N`; nonnegative eta is immediately
positive away from the empty state. The fully filled state's energy is
`2 Lx Ly Delta (1+2 eta)`. Thus the empty auxiliary ground sector is unique
exactly for eta>-1/2. At the proposed cancellation eta=-3, even the isolated
double excitation has energy `-Delta`; on the 2x2 auxiliary graph the fully
filled configuration has energy `-40 Delta`.

**The specified cancellation cannot occur in the chosen ground-sector
expansion.** This is a failure of that mechanism and ansatz, not a no-go for
three-spin realizations, a proof of a trivial phase, or a claim that the physical
Hamiltonian is undefined. A different vacuum, off-diagonal mediator interactions,
other partitions or a different construction needs its own analysis. The
proposer discussed a filled-vacuum alternative; the independent check here does
not qualify a complete effective model or phase for that alternative.

## Computation and authority

The actual native-model session completed in 1,001.567 seconds, with 64 recorded
tool calls including the deliberate policy canary. All seven prepared input
files were fully delivered. There were three scientific proposer diagnostics:
local perturbation/spectrum comparison, exact shielding algebra, and selected
ket-action comparisons. The largest full diagnostic matrix had dimension 256.
A fourth calculation merely froze the final note and trial files; it is not
an additional scientific check. There were zero submitted proposal versions,
zero revision-bound responses and no target-blind numerical study.

The independent review compares the contract interpreter's complete tensor-Pauli
expansion with a direct coordinate transcription on shapes `(2,2),(3,2),(2,3)`
at three exact parameter points each, including eta=-3. All nine complete finite
operators agree and are exactly Hermitian. Five separately injected,
definition-valid errors are detected: coupling sign, omitted incidence, onsite
normalization, extra adjoint and basis position. This is finite-instance
conformance, not an all-size or parameter-family proof.

These physical instances have 16 or 24 qubits, but their Hilbert matrices are
never allocated: only 41 or 61 nonzero Pauli words are compared. The independent
local calculation constructs 64-dimensional conserved blocks and solves exact
polynomials of degree at most three. This is bounded source/mechanism checking,
not an ED study of a large physical lattice. Full-lattice spectra, finite-size
scaling, TEE, ES, S/T and thermodynamic error control remain uncomputed.

The separate review uses the existing scoped proposal-check report vocabulary:
source fidelity and the selected local spectral calculation pass; the claimed
cancellation mechanism fails; the global phase/remainder remains `not_checked`.
`phase_assessment` remains `not_assessed`. The real proposer stopped before
this review existed. No second LLM feedback turn or use of the revision-bound
feedback route is claimed for this unsubmitted trial.

## Implemented capability and observed gap

The existing program gained `search`, `fetch` and `calculate`; no new agent host,
physical contract field or numerical-policy owner was introduced. Search has
explicit pagination. Fetch preserves source bytes and separately labelled text.
The first provider is arXiv-only, with no cookies, credentials or inherited proxy
configuration. Optional PDF extraction runs inside the confined calculation
backend. Requests are serialized with provider spacing and bounded retrieval.

The first calculation backend is macOS Seatbelt. It grants a selected trusted
Python runtime, copied inputs and declared outputs, with no network, child
processes, login files or other-session contents. CPU/wall/output budgets and a
sampled RSS threshold bound short diagnostics; transient memory overshoot is
possible. Other platforms return unavailable instead of executing unconfined.
This backend is neither a portable numerical executor nor production job
supervision. Local login selection and the separate optional-package runtime
remain machine-local; no authentication bytes or personal configuration are
project inputs.

The actual episode exposed that a pre-submission stop should not need a dummy
calculation to freeze its note. The existing `write` verb now accepts
`freeze=true`, retaining exact research bytes without a proposal or check
precondition. Controls verify that a later draft edit cannot change the retained
note, and that no calculation, revision or scientific response is fabricated.
This convenience was added after the real episode; its old retention operation
remains unchanged. A separate result-field cleanup preserves global proposer
authority while labelling research authority independently. The actual frozen
run used the earlier field spelling; both explicitly denied scientific authority.

## Retention, replay and qualification

The external episode root contains both the unsuccessful pre-inference launch
and the completed run. The first plain source copy lacked Git metadata required
by startup; it made no model call. The retry used a detached Git worktree
carrying the identical frozen project bytes. All 7,558 bound project files and
all 13 original category artifact files remained unchanged on final audit.
The run manifest retained its default checkout-kind label; the separate source
bindings and launch provenance identify the actual frozen copy. This is not a
claim that Git HEAD alone identifies dirty source bytes.

| Retained artifact | SHA256 |
| --- | --- |
| Run manifest | `07c90a8084d9ad96ef2c277058a92f9347be83ec818910ffa3da92c028d18b8a` |
| Final frozen research note | `172afa78e630a60c8936cbfc09ae92f747c22643afe4f903df8cd0539760c740` |
| Frozen trial definition | `daf72107503732dd8b0549fbbfc5c75046cb86e7596a134e44b261a468ee813b` |
| Independent scoped review | `29412eb35a3b8009670c6812d7a2c131a8a958ef46ed19dfe1829d37cb380f51` |

Hashes bind bytes; they do not establish the claims. All twelve research records
and their referenced source/input/output bytes were reopened. The replay
requires the retained trial and note, selected through local paths:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.subdivision_shielding_check \
  --model "$TRIAL_MODEL" --source "$RESEARCH_NOTE" --output "$NEW_REVIEW"
```

The checker supports only the explicitly reviewed note; other source bytes
return unsupported. Changed or malformed model inputs that cannot complete this
claim-scoped replay do not produce a successful report. A replay is not a new
independent algorithm: independence here is between the proposer's calculations
and the reviewed sector-polynomial implementation.

Focused qualification passes 38 Python controls and all 34 DSH tests, including
the actual pinned-CLI composition controls. The independent scientific replay
and injected transcription controls pass with the scoped failure above retained.
The ordinary G0/G1 gate passes on the frozen final executable source, as do the
structural inventories and privacy/document checks. Later prose corrections
clarify the shared theory-reader boundary without changing executable files.
The task ledger records this qualification. G2-G6 were not selected.

The concurrent theory worktree was inspected at the input and completion
checkpoints. Public retained-result reopening and inspection for this scalar
record agree between the integration tree and current theory code, including
bindings of the complete source/specification bytes. This checks the shared
theory interface; it does not assume that the realization exporter exists in
the theory checkout or qualify a combined tree. Theory's ongoing exact
field-reduction/full-C2 verification work has not supplied a complete new C2
receipt at this checkpoint; no such category is assumed here. Neither its
running source nor its environment was modified.

## Remaining work

This qualifies the first connected research capability and one honest negative
research unit. It does not close the integrated numerical episode or demonstrate
generality across models/categories. The next scientific trial should use the
retained criticism to select a materially different mechanism or implementation
constraint, then obtain fresh independent checks. A candidate with a reason to
continue can enter the existing physical-only numerical boundary. Numerical
execution, low-energy solver qualification and useful size scaling remain with
their numerical work packages; no ED run is required solely to turn this stop
into a nominally complete positive example.
