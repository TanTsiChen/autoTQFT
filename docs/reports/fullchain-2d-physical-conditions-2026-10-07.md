# Two-dimensional physical-condition receiving

## Scope

This unit qualifies the requested two-dimensional physical-condition handoff.
The supplied control is an interacting square-lattice spin-half Hamiltonian,
not an autonomous new-model proposal or an asserted realization of the supplied
category. Real agents author the mechanical candidate, independently check it,
perform blind numerical research, compare the original observations with the
separate category input, and decide the lattice research follow-up.

The control fixes J=1, V=1/2 and h=4 in

```text
H = -(J/2) sum_<ij> (Splus_i Sminus_j + Sminus_i Splus_j)
    + V sum_<ij> Sz_i Sz_j + h sum_i Sz_i.
```

There is one spin-half per square cell, with basis up/down and
Sz=diag(1/2,-1/2). Both directions are periodic, with explicit identity boundary
unitaries. Each undirected horizontal or vertical bond occurs once on the
selected simple-graph tori. Lx,Ly>=3 is this control's finite convention, not a
global lattice-contract or topological-phase restriction.

The physical condition is total Sz=-Lx*Ly/6, equivalently Nup=Lx*Ly/3.
Its exact expression depends on both extents. An unspecified physical condition
does not become this fixed-magnetization problem by selecting a solver block.
The supplied question requests two small compatible tori and a separately
labelled unrestricted control; it does not request a phase diagram. Expected
spectra and phase conclusions are absent from the agents' inputs.

## Receiving defect and repair

The original agent authoring completed on `e7e5e197`, including the explicit
identity boundary cycles. An independent check of that actual candidate found
that the physical-charge reader invoked a local operator without supplying the
zero winding required when boundary cycles are present. The resulting
`winding/cycle count mismatch` prevented valid periodic conditions from reaching
ED. The earlier open-chain control did not cover this boundary.

Commit `7c5029de` reads local charge operators at zero winding. Boundary
transport remains in the full Hamiltonian, whose sector operation independently
checks charge conservation. There is no relaxed conservation test, removal of
valid boundary information, new schema, or change of numerical algorithm.
The analogous direct-action callers already supply their actual or zero winding.

New controls cover explicit and absent identity cycles, a conserving diagonal
twist, a charge-breaking twist, both size extents, rational spin units,
equivalent occupation wording, transport, and an incompatible finite size.
The two new controls reproduce the defect before repair. After repair, all 83
affected lattice, Hamiltonian and host tests pass. Lifecycle, privacy and diff
checks pass; the full release gate is outside this bounded receiving scope.

The first default-entry attempt was explicitly interrupted during independent
checking before any C numerical job, to repair the reader. The completed
authored candidate and its decision remain unchanged. Receiving was then
restarted from those products on `7c5029de`, with a fresh independent check.
This is not a claim of an uninterrupted initial run. The author also recovered
from one invalid research-resource filename before delivering its decision.

## Independent reference controls

An independent reference enumerates square coordinates and bonds directly,
constructs matrix elements from spin bits, and checks the actual authored
candidate before and after joint H/condition identifier transport. It does not
reuse the compiled term-domain expansion. Every compared matrix element agrees
exactly in binary64 for the supplied rational point.

| Torus | Undirected bonds | Physical Sz | Native integer charge 2Sz | Nup | Sector dimension | Ground energy | First neutral separation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 x 3 | 18 | -3/2 | -3 | 3 | 84 | -10.8071778785 | 2.0911965460 |
| 3 x 4 | 24 | -2 | -4 | 4 | 495 | -14.2400436271 | 1.7354872280 |
| 4 x 3 | 24 | -2 | -4 | 4 | 495 | -14.2400436271 | 1.7354872280 |

Equivalent Nup and Sz declarations select identical product coordinates and
Hamiltonian actions. The unrestricted 3 x 3 problem has dimension 512 and ground
energy -15.75, distinct from the physical fixed-magnetization result. A 4 x 4
instance is incompatible with the exact density and is rejected without
rounding. Adding a transverse charge-breaking term is rejected by the
Hamiltonian sector operation, not silently projected.

These reference results remain outside scientific-agent grants. Their finite
neutral separations do not establish a thermodynamic gap or gaplessness. A
fresh check through the granted numerical library also solves the 84-dimensional
sector successfully, with maximum residual below 7e-10.

## Actual receiving and closeout

The independent check completes four calculations. Its first program reports
19 passed finite/algebraic checks and seven correctly detected adverse controls.
The final comparison checks the exact action on 16 selected product inputs,
retaining all 92 nonzero entries, including destinations outside that input
selection. Its condition checks concern literals in the source explanation;
the separate attachment is explicitly outside its input scope. The generated
checker does not establish a phase or qualify a general-purpose independent
verifier.

Lattice check-feedback preserves the unchanged candidate and requests the actual
receiving study. It correctly distinguishes the checker's limited input bundle
from the condition object retained in the proposal. Three invalid resource-name
requests precede a successful decision; the agent recovers without a code
change. No candidate rejection follows from these request errors.

The numerical read grants contain only the qualified library and the three
ordinary H/condition/question inputs. A receiving audit confirms exact public
transport of H and conditions and exclusion of the category, target comparison,
independent checker and developer reference results.

Numerical research selects 3 x 3 and 3 x 4, retains the original primary
declaration, and constructs explicitly labelled equivalent-occupation and
unrestricted controls. It checks conservation before restriction and resolves
native integer charges -3 and -4, with the correct physical magnetizations.
The actual fixed sectors have dimensions 84 and 495; equivalent occupation
declarations give identical support and action.

The agent obtains a complete small 3 x 3 reference on the 84-dimensional fixed
sector and 512-dimensional unrestricted space. It separately runs the qualified
cold matrix-free solver for eight states in each problem, then requests six
states on 3 x 4, motivated by the smaller spectrum rather than category rank.
All requested states return. It retains charge moments, local spin/occupation,
bond observables and energy components; the larger ground state also has
translation and positivity diagnostics. These are scoped observations, not
topological classification.

Some excited returned columns exceed the solver's nominal residual tolerance;
the agent preserves these diagnostics instead of relabelling all returns as
converged. The small complete reference resolves truncated excited multiplets.
For 3 x 4 it additionally uses SciPy LDL inertia counts around the returned
groups, first checking that procedure against the smaller complete spectrum.
This supports the six lowest energy indices within the stated double-precision
brackets, not an interval-arithmetic theorem. No new eigensolver is installed.

An independent audit reopens all five original state sets, including the dense
references: 618 columns, all float64. It constructs the square-spin matrix from
coordinates and spin bits without consuming the agent-generated reference
matrix. Physical support is exact; the largest residual is below 6.17e-8 and
agrees with the recorded native residuals. All lowest-index energies match the
independent complete spectra within 9e-14. The largest Gram Frobenius defect is
below 5.8e-14. The 3 x 4 spectrum is complete only in this external small
reference check; the agent's calculation retains six states.

The completed numerical assessment concludes that the attachment was received
and realized without repair. It distinguishes a neutral finite separation in
the imposed sector from the unrestricted first excitation, and preserves
precision and index-coverage limitations. The four numerical commands complete
in about 3.6 seconds in this local control; inference, checking and report
generation account for the much longer wall time. This is not a production
performance benchmark.

Separate comparison reads completed text records, without another solve or
state measurement. The category export contains a scoped positive N/F/R receipt
but leaves physical interpretation unassessed and identity uncomputed. Comparison
states the extra positive unitary/ribbon assumptions for its conditional
toric-code-type anyon reading. It does not promote this to a realization claim.
The observed fixed-sector four-state windows cut excited degeneracies; the
report does not select a ground manifold to match rank four. Microscopic sizes,
unchanged shortest cycle and an unspecified category-to-charge-sector relation
prevent promotion of that observation to a bulk no-go.

The separate unrestricted polarized-product explanation is supported and
preserved. It is not substituted for the constrained fluctuating states. Neither
TEE nor modular measurements were requested in this physical-condition control;
their absence is not a failed topological test. Both reports conclude that the
finite receiving question has been answered while the constrained bulk phase
remains unclassified.

Final lattice feedback cites both original reports, retains the unchanged
candidate and records `stop` with `stop_kind=complete_episode`. The default
consumer returns `stopped_by_proposer`, with no pending request. This completes
the selected finite question; it is not candidate abandonment, a phase verdict
or exhaustion of the operator's one-study allocation. The final feedback has
no tool errors. All six completed scientific roles use `gpt-6-astra` with
maximum reasoning effort, as checked in their actual launch records. Machine
allocation, account selection and credentials remain local configuration.

The repaired receiving run exits successfully after about 51 minutes, with
unchanged runtime source. Its four numerical commands and one comparison-only
command finish successfully. A cold public default-entry continuation reproduces
the exact final decision while the completed C directory and original checker
invocation are temporarily unavailable. The checker scientific products remain
at their independent original location. A forbidden-launch control confirms no
inference or command restart. All 26 selected report/text bindings validate;
the five C jobs are unchanged. All nine scientific array files, 6,314,742 bytes
in total, remain in the original numerical workspace; comparison and lattice
feedback contain no state-array copies.

Local evidence includes `authored-independent-audit.json`,
`receiving-input-audit.json`, `original-state-audit.json`,
`cold-receiving-audit.json`, the actual role reports and committed decisions,
and the before/after regression logs. The work root is external to the checkout.
The qualified environment and native host are reused; only a small selected
numerical library is staged, with its physical-condition reader updated to the
repair and all other library files unchanged.

## Handoff and ending decision

The numerical owner should receive `7c5029de`'s lattice charge-reader correction
and its regression controls. The source expression, physical meaning, ordinary
file interface and ED API are unchanged. The shared rule is operationally simple:
evaluate a local charge at zero boundary winding, then check conservation against
the actual transported Hamiltonian. There is no new controller or numerical
acceptance policy.

Conclude this requested 2D receiving control. Further sizes or a phase diagram
would answer a different question. The previously selected next scientific unit
remains a consequential microscopic construction and candidate/parameter/question
decision through the now-qualified default loop. That has higher framework value
than repeating another passed known-model control. Preserve the actual
request-format recoveries when evaluating agent usability; they did not block
this study or alter scientific evidence. Explicit old-format retirement, later
theory outputs, DMRG receiving, broad research efficacy and joint P1-R/release
qualification remain separate. Both owner working trees were checked at closeout
and were not imported. This unit makes no remote publication.
