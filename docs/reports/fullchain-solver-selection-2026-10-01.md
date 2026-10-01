# Numerical solver selection in the existing research loop

## Baseline and responsibility

PRs #141–#144 are merged at `c23e371b`, whose tree equals reviewed
`a66aa608`. This unit starts from that published baseline. Supplied-witness
F-R2 and the bounded F-R3/F-R4 reader changes are closed at their recorded
scopes. Theory's `c553ba31` receiving record attributes its own 217 and 62
checks; it does not deliver new numerical code or close numerical issue #136.

The new optional `policy.solver_mode` selects `ed_only` or `ed_dmrg`, with
the latter preserving the existing omitted default. One policy travels through
the existing task, numerical role, detached calculation, checkpoint, comparison
and feedback owners. The physical lattice contract, numerical algorithms,
observables and scientific assessment rules are unchanged.

ED includes complete dense, iterative sparse/matrix-free and sector solves.
The numerical agent chooses among permitted methods. One shared method check
serves experiment preparation, direct planning and detached experiment intake;
excluded DMRG work is refused before native planning or state loading. This
does not add a scheduler, inference policy or second research pipeline.

The mode limits new solves. Explicitly supplied historical MPS results remain
readable and retain their method, state and evidence bindings. An informed ED
follow-up is not an independent ED-only validation. A fresh independent study
omits that history, while a continuation preserves the original bound policy.
Lack of accessible sizes or methods leaves physical questions unresolved; it
does not refute a candidate or exclude an alternative TQFT.

## Validation

All **310 tests** in the complete numerical-program, numerical-jobs and
study-handoff modules pass, without skips, in 263.24 seconds. Executable bytes
remain fixed during the run. New controls exercise actual iterative/sector ED,
native DMRG followed by ED-only research, retained MPS measurement without a
new solve, checkpoint continuation, detached request intake and two numerical /
comparison / lattice-feedback rounds. The latter use scripted role actions and
a synthetic category transport fixture; they are not autonomous phase research.
The five initial selected controls are included in this count.

The source lifecycle check and TypeScript build pass. Compact drivers, logs and
results are kept in `WORK/fullchain-solver-mode-sfo75kjp`; the qualified
environment is reused. No new lattice model, TQFT realization or general
parameter-search capability is claimed by these controls.

## Actual numerical-role control

A real `gpt-6-astra` / `max` numerical agent completes on clean source
`b293c106` in 564.01 seconds. Its physical input is the existing binary-cell
control, with no target category, expected phase or selected measurement list:
`H = sum_c (p0 n_A + p1 n_B + p2 n_A n_B)`, with two ungraded two-state factors
per cell and no intercell coupling. The question asks about its ground manifold
as geometry and declared couplings vary. A private six-solve test allocation
bounds this control; it is not a project default or production restriction.

The agent chooses six complete ED calculations at dimensions 16 and 256,
seven retained-state measurements and four size/correlation analyses:

| Selected calculation | Retained finite result |
| --- | --- |
| `(p0,p1,p2)=(2,5,3)`, 2x1 and 2x2 tori, plus 2x2 open geometry | Unique ground state and gap 2; open and periodic spectra agree. |
| `(0,5,3)`, 2x1 and 2x2 tori | Ground multiplicity grows from 4 to 16, with gap 5 above the complete manifold. A fixed four-state prefix on the larger size cuts through that manifold. |
| `(-2,5,3)`, 2x2 torus | Unique ground state, energy -8 and gap 2. |

The analysis distinguishes onsite degeneracy from topological degeneracy using
local operator witnesses, treats ordinary entropy separately from TEE, and
does not claim modular data or a TQFT from this decoupled control. Its general
cell-energy reasoning is recorded separately from the two sampled sizes.
All new solves use ED. No DMRG restriction is presented as physical rejection.

One catalogue read is refused because `keys_only` selects a JSON array; the
agent corrects the request and completes. This is within the already open
numerical discoverability work (#119), not a new solver-selection defect. Two
local launch attempts fail before inference: the driver initially lacks built
launcher output and then supplies an unsupported free-form numerical prompt.
Building the unchanged launcher and supplying its structured research input
resolves them. Their logs remain separate from the completed run.

A subsequent consumer audit reopens the completed study and prepares a fresh
`ed_dmrg` follow-up with all six original runs available as history. New solver
calls are disabled during this audit. All 54 original numerical files remain
byte-identical, and the historical policy stays `ed_only`. Native DMRG after
ED-only history is permitted, not executed by this audit; the 310-test suite
separately exercises actual ED and DMRG consumers. This qualifies method
selection and evidence handoff, not autonomous lattice construction or phase
identification. The full pre-push gate has not been rerun for publication.

## Receiving and next work

Numerical methods' uncommitted #119/#139/#140 corrections are not imported or
modified. Its receiving should preserve this small policy field and guard while
reviewing any overlapping edits to the shared numerical consumer and guide.
Numerical release qualification remains #136.

After this bounded interface unit, continue lattice proposer construction and
parameter-region research, independent checks and physical feedback, useful
method revision/transfer, and stage review. Supplied-witness interpretation and
completed reader traces are not a new receiving queue. The joint P1-R
structural/scale decision remains open without blocking that scientific work.
