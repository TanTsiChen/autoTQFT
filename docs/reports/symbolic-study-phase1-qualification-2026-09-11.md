# Julia symbolic-study Phase 1 qualification

This report records the 2026-09-11--12 qualification of the finite research
program against the [Phase 1 PRD](../design/symbolic-study-prd.md). The subject is
a fixed finite operator with selected symbolic scalar couplings. No arbitrary-size theorem,
thermodynamic phase, category realization or general integrability result is
asserted. [Status](../../STATUS.md) owns current completion facts.

## Source and scope

The working change is based on `c082fc8f` on `docs/symbolic-study-prd`.
Persistent work key `symbolic-phase1-i80o8fn7` retains immutable source copies,
complete source manifests, prepared inputs, research records and execution
logs outside the checkout. The first actual episode uses the source manifest
with SHA-256 `72f5165bf22f146a5eb39d862c9febd3619bef687b160cabf0daa8c46b879648`.
These bindings identify the checked bytes; they are not mathematical proofs.
The final development-gate source manifest has SHA-256
`e5c1e1d920900a0121a04e01342cbd153e22d6635dd952ac7bdaea38bc950742`.
All executable and contract bytes in the development worktree equal that tested
snapshot; subsequent changes are documentation and task-ledger updates.

The selected runtime is Julia 1.12.6 with the existing pinned project and
manifest. No new CAS package is required. Python continues to own physical
preparation, process control and evidence; Nemo-backed Julia owns the selected
algebra. Confined calls disable package caches and include startup and
compilation in their cost. The existing Python finite operator API remains
the constant-domain comparison baseline.

## Requirement audit

| Requirement | Evidence and exact scope |
| --- | --- |
| R01: exact physical subject | Complete dimer, two-mode fermion and eight-edge toric actions; translated and explicit incidence give the same complete operator. Duplicate occurrences and changed winding remain observable. |
| R02: scalar domains and branches | Exact `Q(zeta8)` interchange; inverse restrictions survive cancellation; dimer exceptional points and `diag(g,0)` rank jumps; higher-degree unresolved loci; unsupported syntax and injected indeterminate scalar outcomes. |
| R03: finite relations | All two-mode CAR, pairing/parity and actual adjoints; finite oscillator boundary residual; exact commutator residuals on the declared domain. |
| R04: complete finite span | Complete dimer branch spaces, redundant and zero basis elements, affine inconsistency/particular solutions and complex conjugate-linear coefficients. Every returned direction replays against the original relations. |
| R05: transformations | Explicit dimer unitary, actual source-Hamiltonian correspondence, projection compression and leakage; incorrect normalization and unsupported antiunitary controls. |
| R06: stabilizers | Signed Bell dependency; rank-six toric family, all 64 characters and dimension 256; reordered/redundant descriptions; independent exact characteristic polynomials for all 32 eight-state blocks. |
| R07: spectral conclusions | Complete specialized histograms, all nine uniform-coupling sign branches and zero-Hamiltonian outcome. General coupled ordering remains unresolved when the Cartesian multiplicity argument does not apply. |
| R08: isolated execution | Actual Seatbelt read/write/network/child denials, fixed runtime loading, syntax/exception/malformed-output and bounded time/RSS controls. Generated checker-shaped output retains research authority. |
| R09: immutable tools | Exact source/dependency selection, v1 after v2, fresh-session imports, missing-version and physical-tampering rejection. Actual E1 reuse is audited separately below. |
| R10: context modes | Both actual DSH compositions; target markers in descriptions, comments, tests, outputs and indirect dependencies; physical-only import refusal. |
| R11: checked findings | Original subject/request/output/source bindings, stale-request refusal, changed assumptions/physical inputs, retained failures and no-execution reopening. Actual episode findings are audited separately below. |
| R12: costs and nonresults | Exact tiny character/branch budgets, internal finite progress, runtime failure and observer failures at entry/progress/return with equal scientific output bytes. |

The native foundation tests pass 105 assertions; the stabilizer tests pass 486.
The independent matrix oracle partitions all 256 occupation states, checks
each block's invariance and exact characteristic polynomial, and compares the
whole polynomial to the complete symbolic spectrum. No low-energy sample or
dense symbolic eigensolve substitutes for that denominator.

## Shared Pauli qualification

`PauliAlgebra.jl` supplies the native Hermitian product phases, commutation and
signed generator reconstruction to both the symbolic kernel and the numerical
counter's explicit `pauli_backend="julia"` option. The numerical consumer still
owns coefficient-priority reference selection, complete energy counting and
perturbation norm bounds. Its default Python implementation remains the
supported qualification baseline.

Nine complete-output comparisons pass: six uniform toric coupling points,
the signed two-qubit dimer, the numerical perturbed reference, and a character
budget refusal. All scientific fields agree after excluding elapsed time and
the extra native execution receipt. The runs take 0.136 seconds in Python and
47.283 seconds through confined Julia, with maximum sampled Julia RSS
455,819,264 bytes. These measurements include physical interpretation and
startup. They support preserving the Python default, not a speedup claim.
Selected native failure does not fall back or become a mathematical negative.

## Actual research episodes

The actual episodes use `gpt-5.6-sol` with high reasoning effort through the
existing configured Responses route. The provider, model and environment API
credential match the working local Codex configuration. A subsequent bounded
Codex CLI probe succeeds with that model. This local setup uses API-key
authentication; the saved auth-file credential separately returns HTTP 401,
and no ChatGPT OAuth grant is available for the `openai-codex` adapter.
The completed episodes retain their original route and records.
Model requests, attempts, tool source,
self-authored tests, checks and findings remain in the existing DSH/session
and research records. Each Julia call has a declared 120-second and 2-GiB RSS
allocation; mathematical budgets are retained with each request.

E1 completes in 654.033 seconds with eight reopened research records. Its
selected tool is `e1-run/symbolic/research/0002/record.json`, with source SHA-256
`8a48e0503e093afd098ddb29cd4ff2083b765af48a4f15eb366ebcf0484f97e1`.
It constructs a full real traceless-Hermitian one-site basis, matches the
generated local matrices to supplied names, and proposes solutions at an exact
input specialization. The actual invocation at `g=2` gives `Z0+Z1`.
Separate checks establish the complete one-dimensional conserved space,
Hermiticity/conservation and linear independence of `I,H,Z0+Z1`. An additional
separate branch check recovers the full exceptional cases at `g=0,1,-1`.
The frozen findings retain all four checks and their exact domains.

The initial tool's inferred homogeneous Julia dictionary type could not accept
an imaginary scalar AST; its failed tests remain in `research/0001`. The model
revised it to use heterogeneous AST containers before successful retention and
invocation. Four earlier inline-source/draft-name errors also remain recorded.
Fresh-session E1 reuse completes in 428.210 seconds with seven research records
and no request errors. Its separately prepared physical anchor is `g=1`.
The selected tool source, explicit kernel dependencies, Project and Manifest
are byte-identical to the original version. Its output and the separate full
span solve give the three directions `X0+X1`, `Y0+Y1`, `Z0+Z1`. Fresh conservation
and independence checks are bound to this subject and retained with the findings.
An independent literal `4 x 4` matrix audit compares the entire solution spaces
at both anchors, checks every commutator and the full ranks of `I,H` plus the
returned charges. Both runs reopen with native execution disabled.

| Actual episode | Whole elapsed seconds | Sum of Julia-call seconds | Maximum sampled Julia RSS (bytes) | Retained records |
| --- | ---: | ---: | ---: | ---: |
| E1 development at `g=2` | 654.033 | 243.909 | 997,785,600 | 8 |
| E1 exact-version reuse at `g=1` | 428.210 | 214.529 | 1,024,475,136 | 7 |
| E2 finite stabilizer study | 592.620 | 158.351 | 1,036,713,984 | 8 |

The built-in checks in each episode observe at most 12 canonical tensor terms,
three scalar polynomial terms and one decimal digit per coefficient coordinate.
These are the reported intermediate-expression counters, not a many-body
scaling estimate. Complete-path time includes model calls, drafting, failed
attempts, runtime startup, separate checks and retention. The Julia-call sum
also includes startup and compilation with package caches disabled; reuse of
the source version does not imply a warm Julia process.

E2 completes with four separately checked requests and frozen findings in
`e2-run/symbolic/research/0008/record.json`. With the single-edge field set to
zero, `research/0004` establishes rank six, all 64 characters of multiplicity
four, the nine labelled symbolic energies and all nine sign branches. A direct
audit of the supplied supports, all allowed eigenvalue tuples, each energy and
every symbolic ground/gap branch agrees with the finite projector/paired-defect
derivation. The denominator is exactly 256 throughout.

The separate `research/0005` request sets one uniform coupling to zero. It gives
rank three, eight characters of multiplicity 32 and the complete symbolic
histogram `(-4*p1,32), (0,192), (4*p1,32)`, with its own three sign branches.
The `p1=0` branch has one energy and no excited level. `research/0007` checks the
unit-coupling histogram `(-8,4), (-4,48), (0,152), (4,48), (8,4)` completely.
`research/0006` imposes nonzero star and single-edge field couplings and reports
the two anticommuting pairs. The finding retains that commuting-method
limitation without asserting global unsolvability.

The model also develops a small binary-Pauli exploratory tool. Its first
version fails because the identity dependency gives an empty reduction without
an initial value. The revised version passes its own tests and is invoked on
the zero-coupling case; its predicted histogram agrees with the separate check.
Those self-authored computations remain research. Four request errors and the
failed version are preserved. All E2 records reopen with execution disabled.
Its built-in checks observe at most nine canonical terms, three scalar terms
and one coefficient-coordinate decimal digit.

The first episode also exposed an interface ambiguity: source text submitted
as a draft name produced an unhelpful key error. Parameter descriptions, a
short skill example and the missing-draft diagnostic now explain the existing
write-then-execute contract. The original running episode keeps its frozen
source; no runtime was patched in place.

## Integration qualification

The TypeScript build and all 39 DSH tests pass, including actual confined
Julia calls in both context modes. All 31 combined Python controls pass in
233.255 seconds (233.958 seconds including startup), with maximum RSS
1,152,942,080 bytes and zero swaps. They cover physical correspondence,
confinement, research sessions and the numerical Pauli consumer. The repeated
complete Pauli comparison takes 0.141 seconds in Python and 48.553 seconds in
Julia; maximum sampled native RSS is 461,914,112 bytes.
Source inventories, scientific references, the skill validator and privacy
controls pass. Two preliminary G0/G1 attempts remain retained: the first stopped
on local dependency-directory symlink paths in the snapshot, and the second
identified the omitted CLI classification for `--memory-bytes`. The ignored
dependency layout is corrected, and the reviewed boundary registry now
classifies the symbolic limits as operational stops; its focused controls pass.
Ordinary G0/G1 passes on the corrected frozen qualification copy in 324.819
seconds, maximum RSS 2,321,956,864 bytes and zero swaps. Its source remains
unchanged after the run. Both symbolic DSH context controls also pass again
after the draft-interface clarification, in 21.66 seconds. This gate establishes
its declared development proposition; the actual E1/E2 records and complete
audits independently satisfy the research acceptance requirements.

## Completion and maintenance boundary

R01--R12, F1--F5, C1--C5 and actual E1/E2 now have their stated local evidence.
Phase 1 is complete for this finite qualified domain. All episode and gate
workers have ended; no partial algebra is resumable and no completed result is
rewritten. No commit, publication, category claim or product release follows
from this qualification.

One candidate follows the existing ownership path: public lattice preparation
produces the fixed subject; the worker selects frozen inputs; confined Julia
produces experimental candidates; the built-in kernel separately checks an
exact request; the existing research writer retains source, outputs and scoped
checks; reopening checks bindings without executing mathematics. The dimer and
toric fixtures require only finite data and direct independent matrix/character
arguments. They add no model registry, dispatcher or alternate agent framework.

The qualified runtime confinement is currently macOS Seatbelt; other platforms
return unavailable. General parameter stratification, coupled-spectrum ordering,
large-system performance and arbitrary-size/phase claims remain outside this
milestone. A numerical default cutover requires a separate measured decision;
the complete-path measurements here favor retaining its existing Python path.
