# Lattice research decision and analytical-path cutover

This working increment implements the first usable part of the
[lattice replacement](../design/fullchain-p1r-replacement-plan.md#lattice-proposer-replacement)
on base `3fd8be078`. It changes the actual lattice proposer tools, their Worker
and DSH consumers, product reading and affected research/feedback routing. It
is not whole-repository P1-R completion or evidence of improved discovery yield.
No numerical solver, category verifier or physical model contract is replaced.

## Resulting responsibilities

| Owner | Responsibility in this increment |
| --- | --- |
| `lattice.research.decide` | One meaning for research, explicit check, selected candidate study and scoped stop, before and after feedback. It consumes checked references and does not call a Worker, provider or solver. |
| `lattice.products` | Read the original candidate/research products, selected decision and recovery checkpoint. This is the moved existing reader with the new decision view; it does not rerun verification or construction. |
| Lattice Worker adapter | Resolve selected resources, call operations, retain their original results and commit the decision reference. It keeps transport out of the direct decision operation. |
| DSH adapter | Expose the actual tools, end the turn on successful decision delivery and preserve a committed choice across acknowledgement loss. |
| Existing research routing | Dispatch explicitly selected work and return original checks to lattice research. Numerical planning and independent comparison retain their current owners. |

`decide` replaces the two live `respond`/`research_decision` interfaces. A study
selects its exact candidate record, including a new candidate selected after
older feedback. There is no intermediate requirement to respond to an alias
before selecting its successor. Every required original feedback source remains
cited; its authority does not transfer to a changed model or source.

`principle` retains a claim, derivation or finding. It no longer dispatches an
embedded check request. `decide(action=check)` explicitly selects each subject,
question and allowed material. A returned report can inform the next decision
without forcing an artificial new version of an unchanged principle. Optional
unresolved algebra or mechanism questions do not exclude numerical candidates.

The existing confined finite-algebra implementation is now directly callable
outside a Session; no new algebraic kernel or tool registry is introduced.
Existing retained programs can run with new explicit inputs, preserving their
original failures and limitations. A shared operation is reusable computation,
not inherited scientific qualification.

Original response and research-decision records remain readable without byte
rewriting. Their public view derives the selected action and candidate subject.
In particular, a historical revision's research question belongs to the selected
successor, not its predecessor. New analytical routing retains one decision
view instead of parallel candidate/research intent copies.

The receiving audit also reproduces and repairs a lost historical check request:
an old candidate `research` response and an old explicit principle check jointly
selected checking, but the first normalization kept only the response. The
reader now combines that original intent in one view. A public zero-allocation
control preserves its exact pending question, material and candidate instead of
silently continuing unchecked research. No old producer interface is restored.

## Qualification

The combined selected Python run reports 276 passing tests and two optional PDF
controls skipped, in 86.202 seconds. It covers construction checks, original
products, physical candidate repair, independent checks, numerical/comparison feedback, actual tiny
ED solves, question transfer, operator reads and category intake. Native Julia
controls are included where that suite requires them. After the final historical
check-request correction, all 163 affected construction, handoff and proposal
feedback tests pass in 17.785 seconds, including the regression that fails before
the correction and passes afterward. Across these runs, 277 distinct tests pass
and two optional controls skip. All nine operator controls also pass after
removing its obsolete instruction to always produce a model. Unique scientific
assertions are preserved; fixtures now select an explicit decision rather than
using the retired tool spellings.

Nine real DSH/Worker integration controls pass with a scripted model, covering
candidate revision, comparison feedback, independent-check delivery, interrupted
work, resource cursor recovery, lost calculation acknowledgement, and committed final-decision
delivery. The latter deliberately loses the tool acknowledgement, then exercises
recovery of an interrupted host-accounting record. The restored Worker retains
one original decision and makes no further model request. Original transcript
prefixes and research bytes remain unchanged. These are transport/recovery
controls, not autonomous scientific research. A completed independent-check
report also ends its turn; the same-batch mutation refusal remains tested.
Delivery does not rely on a redundant final prose response.

A fresh-process analytical read imports neither the Worker nor the lattice
Session implementation and refuses altered original bytes. The previous
physical-decision experiment's two real lattice archives also reopen unchanged.
A direct confined finite-algebra call, without a Worker or Session import,
returns both the valid and invalid clock relations and no phase assessment.
TypeScript build, source lifecycle, skill validation and diff checks pass.
No full release gate or independent review is claimed. Recovery controls use
the current tool roster. Older completed records remain readable; an interrupted
native session with retired tools requires its producing runtime, not automatic
transcript migration.

## Real-agent analytical qualification

One bounded analytical episode uses a separately recorded working-source
snapshot and maximum-effort `gpt-6-astra`, the original proved rank-seven,
maximum-multiplicity-two category and its supplied matrix TQFT interpretation.
The agent chooses its construction question and can request one independent
check/feedback round. Numerical execution is outside this particular test.
Original inputs, programs, results, failures and decisions are retained in
`WORK/fullchain-lattice-decision-3pdpho52`; authentication and host settings
remain external local configuration. The snapshot's file manifest records the
exact tested source. All 7,464 recorded source files remain unchanged.

The initial lattice role completes in 764.923 seconds. It performs one literature
search, two source fetches and four confined calculations, then retains a note
and principle on a proposed algebra on `1 + (2,2)`. It explicitly requests one
independent check of the multiplication, source conventions, complete relevant
multiplicity channels and conditional condensation consequences. It supplies no
microscopic Hamiltonian or phase claim.

The check role completes in 1,758.523 seconds, with 36 retained calculations
taking 56.530 seconds in total. Its 29 report rows distinguish twelve subject
claims, thirteen controls and four diagnostics. The reported subject checks are
positive under their stated premises. Three controls pass and ten deliberately
false controls fail; these are not ten refutations of the original construction.
The diagnostics retain two generated-program implementation defects and their
repairs, the unconstructed explicit module action, and the lack of separate
checker qualification. One mistaken JSON navigation request is corrected.

In particular, the checker develops three program versions: the first fails to
order an algebraic root; the second's simplification pipeline falsely rejects a
positive complex-gauge control; the third checks the original expanded
expressions and reruns the subject and thirteen controls. These records exhibit
autonomous method revision within the provided tools. They do not establish
general learning gains or promote the resulting program to a trusted verifier.
The report preserves `qualification=required_separately` and
`phase_assessment=not_assessed`. Conditional anti-semion and relative-center
claims retain their categorical premises; S/T consistency supplies no explicit
module action, microscopic model or numerical phase evidence.

The fresh lattice feedback invocation completes in 363.116 seconds. It retains
a response note, cites the original report in `decide`, and explicitly selects
`stop / complete_episode`. It retains the conditional construction without
changing its coefficients or minting an unnecessary principle version. It
preserves the implementation defects, negative-control subjects and qualification
limits, and leaves explicit module actions, microscopic implementation and phase
identification open. Its mistaken JSON navigation request is also retained and
corrected. There is no candidate submission or numerical job.

All three actual roles use `gpt-6-astra` with effort `max`. One feedback round
ends as `research_episode_completed`, with no pending request. This demonstrates
the analytical decision/check/feedback path, not a new lattice realization or a
full numerical E2E qualification.

The real agents ran the frozen working-source snapshot. Subsequent corrections
to historical decision reading, the routing result's duplicate intent fields,
check-report turn completion and the operator's task sentence have their focused
controls above. Current public readers reopen all three original role archives;
current routing recreates the same input bytes and consumes the retained role
outputs, again reaching `research_episode_completed`. This receiving replay
makes no model request or scientific calculation. All 597 original product files
and 7,464 frozen source files remain unchanged; its temporary receiving copies
are removed. The local `current-receiving.json` receipt records this scope.
Neither that replay nor the earlier frozen run is described as a fresh live-model
run of the entire final working tree.

## Remaining replacement work

This unit gives the analytical path and existing feedback consumers one live
lattice decision owner. The existing nested numerical/candidate routers,
construction-history packaging and the broader operation/product separation
are not all replaced. Their replacement must preserve the qualified scientific
propositions while shrinking the actual control path. Moving the original
reader into its domain does not count as a repository-size reduction.

Next qualify a tractable microscopic candidate and consequential parameter or
question revision with original numerical evidence. Receive the numerical
owner's coherent direct operation/result/research boundary when qualified;
only dependent integration waits for it. Theory's newer execution/proof changes
remain separately owned and require their own receiving cutoffs. No full-chain
agent is mandated or excluded by the workflow responsibility boundary.
