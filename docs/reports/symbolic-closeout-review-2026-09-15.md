# Symbolic research at the full-chain closeout

## Assessment and release boundary

The reviewed baseline is integration `e7b62804`, after the earlier independent
audit and producer contraction. The scientific objective remains construction
of microscopic candidates from complete categories, followed by finite-size
evidence for their low-energy interpretation. A useful mathematical method can
advance that work without producing a new phase. A larger catalogue of exact
finite spectra does not by itself advance it.

The current architecture fits that objective: mathematical research is an
optional capability of the lattice proposer, using existing calculation,
retention, independent-context checking and feedback. It is no longer a
separate mandatory symbolic pipeline. The audit nevertheless reproduces a
generality defect in the remaining finite algebra, described below. The
correction, combined qualification and actual research checks are now received.
The reviewed tree is ready for the ordinary publication gate and PR #40 update. Publication
is followed by the planned construction, evidence and method-revision cycle;
it is not the end of that work.

## Reassessment against PR #39

| Question | Original design / earlier integration | Current disposition and remaining obligation |
| --- | --- | --- |
| Who selects the science? | A separate symbolic task starts from a supplied finite Hamiltonian and a feature-oriented analysis request. | The lattice proposer chooses a construction question from category data and retained experience. It can work before any Hamiltonian exists. Mathematical calculation is optional; numerical research retains its own planning and interpretation. |
| What defines permissible mathematics? | The scalar representation fixes `Q(zeta8)` and several operators assume a small accepted dimension range. | General library calculations and generated programs are the open research surface. Explicit finite tensor operations are particular methods with declared premises. Neither their JSON vocabulary nor linear solver defines the whole research space. |
| What scientific work is prioritized? | Complete stabilizer/quadratic spectra, parameter-ordering cells and selected projected paths became a feature roadmap. | Extend a tool for an observed construction obstacle and assess the complete research result. Exact and interacting constructions can exchange methods; neither exact solvability nor a named family is an admission condition. |
| What is worth learning from the contribution? | Retained implementations, selected map checks, conditions, negative results and reusable programs. | Preserve those ideas in existing research records and independent checks. A framework requires a usable construction rule and transfer evidence. A program that runs is not automatically an adopted or universally qualified tool. |
| What happens to the specialized code? | Fixed-field kernels, dedicated orchestration and a symbolic numerical entry. | Retired with their exclusive consumers. The shared native Pauli numerical primitive remains with its numerical owner. Specialized mathematics can return through an established library if a real question needs it; there is no obligation to rebuild every old feature. |
| What authority does a result carry? | Some historical requests labelled passed included obligations the operation ignored. | Current finite expansion refuses unevaluated constraints. Generated check reports explicitly require separate qualification. Historical bytes and original labels remain readable with scope defects exposed; neither hashes nor a second agent establish mathematical independence. |
| Does symbolic availability gate the chain? | A separate stage risked becoming an architectural dependency. | Candidate definition/checking, numerical study, comparison and feedback have no symbolic-role prerequisite. No new category or lattice contract is added. |

This is a judgment about code, mathematical scope and observed research value.
Original author identity supplies neither positive nor negative scientific
evidence. Jiaqi Cai's original commits remain in ancestry; the contraction
does not erase contribution credit or rewrite completed research.

The reviewed live surfaces are `backends/operator_algebra.py`,
`realization/lattice_program.py`, `lattice_research.py`,
`construction_research.py`, `proposal_check_program.py`, `research_loop.py`,
their DSH interfaces and agent instructions, and `symbolic_evidence.py`.
The last is a historical reader, not another live producer. The earlier
[scientific audit](symbolic-scientific-design-audit-2026-09-14.md) and
[consumer disposition](general-symbolic-research-contraction-2026-09-14.md)
record the removed kernels and historical-read obligations.

## Reproduced defect and minimal correction

Both ordinary three- and five-dimensional clock/shift representations were
rejected as `Unresolved: Exact scalar zero test did not decide` on the reviewed
baseline. Their entries use the already accepted `phase_pi` grammar. For
`X|j> = |j+1 mod n>` and `Z|j> = exp(2 pi i j/n)|j>`, the complete finite
relation is `ZX = exp(2 pi i/n) XZ`; the periodic closing action is included.
No lattice model, phase assumption or completed category is needed for this
question. These inputs expose an actual failure of the general tool, not
missing support for a special model.

The cause is treating SymPy's undecided scalar zero predicate as the end of
exact algebraic calculation. The
[SymPy zero-testing documentation](https://docs.sympy.org/latest/tutorials/intro-tutorial/matrices.html#zero-testing)
also identifies elimination pivots as consumers of this decision. The fix
uses its existing [exact algebraic-number conversion](https://docs.sympy.org/latest/modules/polys/numberfields.html#sympy.polys.numberfields.subfield.to_number_field)
when ordinary simplification is undecided, and supplies the same predicate to
row reduction and nullspace computation. No field order, basis whitelist,
random substitution or floating-point threshold is introduced. Existing
process/term budgets and unresolved outcomes remain. A bounded expression
cache avoids repeating identical scalar work inside a calculation.

Focused backend and confined lattice-program controls pass: **39 tests in
10.076 seconds**. Added controls cover:

- complete correct and deliberately incorrect clock relations at orders three
  and five, with every residual retained;
- real-linear commutant spans and an impossible identity commutator RHS at
  both orders;
- a real root of `x^3-x-1`, using the backend's supplied scalar parser, so the
  correction is not qualified only on cyclotomic expressions;
- an actual confined three-state query before any model submission, retaining
  both the true relation and the false commutation claim.

Existing interacting JW, mixed local spaces, dimensions beyond the former
limit, long ordered supports, redundant spans, exceptional parameter and
malformed-request controls remain in that passing suite. The new controls
allocate at most a five-dimensional local matrix. They are qualification of
operator mathematics, not TQFT evidence or autonomous construction results.

## What the framework does and does not yet demonstrate

The earlier actual episodes show pre-Hamiltonian categorical calculation,
changed-method program reuse, independent-context feedback, and a finite
compression argument developed after numerical feedback. They also show
pauses, unqualified new programs and missing microscopic constructions. This
is evidence that the research cycle works, with some useful mathematical
output. It does not establish autonomous discovery of quantum-double,
Levin-Wen or a more general framework, or improved candidate yield.

The closeout experiment must therefore inspect consequential research, not
require a symbolic verb or count invocations as success. The selected
nonpointed continuation supplies the complete retained category and previous
research, including failures. The lattice proposer chooses its next question,
may revise or reject the old method, and may select an independent check or a
candidate. No JW transformation, condensation recipe, commuting-projector
ansatz or positive result is prescribed. A research pause is preserved as
such; it cannot be counted as an executed numerical E2E chain.

The complementary saved-state numerical continuation exercises numerical
measurements, target-aware comparison and lattice feedback through their
existing roles, with no repeated diagonalization. Together with earlier
complete episodes, this checks downstream availability independently of
whether the new construction inquiry produces a Hamiltonian. These distinct
experiments must not be presented as one uninterrupted autonomous discovery.

## Combined qualification and current-source receiving

On frozen `255d5568`, all **179 combined affected controls** pass in 25.507
seconds. Native G0/G1 passes in 230.871 seconds, with 2.61 GB peak child RSS.
TypeScript builds; four scripted-model DSH compositions pass in 35.919 seconds;
confined-calculation and PDF preflight passes. The composition tests exercise
the real host/tool wiring with scripted responses, not autonomous research.

The first local qualification driver mistakenly selects a nonexistent unittest
module. Its loader failure prevents the dependent model launch. The corrected
module selection and final combined run pass; the original failed driver and
its reason remain retained. This was a disposable test-driver error, not a
scientific nonresult or a concealed passing run.

The completed three-role numerical continuation on `e7b62804` also reopens on
`255d5568`: its entire public episode equals the original, including limited
coverage, failed MES starts, target-compatible but insufficient interpretation
and the lattice proposer's pause. The existing renderer produces a linked
local view without a new solver or model call. Actual numerical-owner MES
receiving separately preserves both a conditional projection and a failed
subspace check. The [public receiving report](fullchain-public-receiving-2026-09-15.md)
records these source boundaries and outcomes.

A final consumer search finds one unused DSH fixture patch referring to the
already deleted symbolic mock. Its exclusive test/launcher consumer is retired;
the orphan patch is removed too. Original Git history and frozen run sources
remain available. This does not remove a historical scientific reader or a
shared numerical primitive.

## Actual construction research and independent check

The actual lattice proposer receives the complete six-object category and
revisable prior research, with the existing open construction goal. It selects
a new neutral-module coherence question and writes two calculation programs.
The proposed result consists of 25 normalized relative-product maps, complete
neutral associator/braiding transport, and an induced order-two inversion
action. The lattice proposer requests its own independent check. It submits
no Hamiltonian at this stage.

The independent-context role completes two calculations and a 30-row report,
which reopens through `proposal_check_program.reopen_check_run`. Eleven subject
rows pass at their declared scope, while two remain not checked, one unresolved
and one unsupported. Five meaning-preserving/positive controls pass; seven
deliberately false controls fail; three diagnostic applications remain
unsupported. These are distinct propositions, not an aggregate confidence score.

The first checker derives the separability insertion and diagram transcription,
retains every intermediate channel and repeated direct-sum copy, and extracts
the transported scalar with a full coisometric contraction. It does not import
the author program or use its output as the expected answer. The supplementary
calculation subsequently compares author outputs and reuses the checker's own
code; it is not a second independent algorithm. The report retains both sources
and all declared inputs/outputs. The two confined calculations take 0.439 and
0.180 seconds; model research, source inspection and report preparation are
additional costs.

No residual mismatch is found in the selected finite neutral relations. The
checks support the proposed constant neutral associator, 25 braiding values
and inversion action **conditional on the stated positive local-module
framework and tree convention**. They do not prove that framework, revalidate
the whole ambient category or check the predecessor's entire 80-system search.
In particular, the base F matrices are self-inverse: passing base contractions
alone cannot decide an external convention's handedness. Covariant vertex-phase
controls and an inconsistent-conjugation control test the internal prescription;
external attribution remains unresolved.

This is also a useful test of the general-design boundary. The author decoder
and new check program each have an explicit restricted algebraic domain. The
check uses a rational-polynomial representation in `Q(zeta40)` for this selected
problem and refuses a supplied unsupported root. Neither program enters the
core, changes the accepted category domain or becomes a mandatory checker.
The previous quadratic decoder's actual refusal and an ineffective original
strictification experiment remain visible. Generality belongs to the open
research and reuse interface; applicability belongs to each selected program.

The report explicitly withholds defect-extension/equivariantization matching,
microscopic gaugeability, a local Hilbert space and Hamiltonian, gap/stability,
phase assessment and separate checker qualification.

The first lattice feedback completes after reading and addressing the full
current report. It preserves the conditional neutral claims and selects the
nonlocal module orbit as its next research question. Its first new calculation
fails because the generated decoder accepts only quadratic roots; a new
version extends its explicit domain with an established algebraic-field
library. The repaired calculation and a subsequent formula/basis-change
calculation complete. All three attempts, including the failure, remain in
history. No core kernel or category input is changed to repair this program.

The proposed successor supplies ordinary relative products and associators
for six right modules, including a nonlocal object. It compares those results
to a recalled Tambara--Yamagami template and explicitly disclaims discovery of
that known framework. The recorded new author calculation covers 216 linear
systems, 300 associator coordinates and 2,500 pentagon components under its
additional all-right-module assumptions. This extends the research question;
it is neither a newly verified category nor a microscopic realization.

Initial lattice research, the first independent check and that lattice feedback
take 829.349, 1,234.820 and 965.515 seconds respectively, as retained in their
terminal manifests. These complete-role costs are much larger than the short
algebra calls and must not be reported as a kernel speedup or improved candidate
yield. The lattice proposer requests a second independent check of the new
successor. That check and its final feedback now complete and reopen publicly.
This construction-only allocation is not a numerical E2E run.

The second check executes eleven retained calculations and produces 34 rows:
16 subject claims pass, three are not checked and one remains unresolved;
five positive or meaning-preserving controls pass and six false controls fail.
Two diagnostics are unsupported; one preserves the author's historical
implementation failure. The 1,168.531-second role remains an independently
authored check, not a separately qualified canonical verification algorithm.
Its categorical premises, SymPy polynomial arithmetic and standard elimination
overlap with the author implementation.

The checker independently constructs the balancing projector, tests the actual
algebra slice and all 216 joint product systems, and compares all 300 transported
associator coordinates. The repeated ambient output in the nonlocal object's
square requires two distinct module rows: deleting one leaves a normalized
row but fails the projector equality. Full transport, 2,500 component pentagons
and units pass for the retained maps. Wrong root indices and inconsistent
conjugation fail. Most instructively, the opposite sign of the three-nonlocal
associator still satisfies abstract pentagons and units, but fails transport
from the fixed original maps. Intrinsic coherence and correspondence to a
specified source are different propositions.

The report retains additional limitations. The positive semisimple
all-right-module framework is assumed, although its finite applications are
tested. The nonlocal module supports ordinary monoidal products under those
premises; ordinary braiding and ribbon descent are not established. Its
ambient twist is not module-linear. The checker accepts only the encountered
root domain and explicitly refuses others. External convention attribution,
crossed symmetry/braiding/twist, equivariantization and full target matching
remain open. These restrictions qualify this research program; they do not
narrow the repository's category or lattice contracts.

Final lattice feedback takes 477.756 seconds, answers every current report row,
and retains the conditional six-module result with all failures and premises.
It makes no Hamiltonian submission and records a research pause. The ordinary
module category has squared dimension ten, while the supplied target has
squared dimension twenty; neither it nor the neutral daughter is substituted
for the physical target. A direct interacting hypothesis remains possible
without finishing this symbolic route. No candidate is rejected or admitted.

Public receiving on `255d5568` reopens all five actual `gpt-6-astra/max` roles,
both check reports and the final disposition, then prepares a fresh research
input with all retained programs and evidence. This takes 0.689 seconds with
no model or calculation rerun. The active research chain takes 4,685.314 seconds;
the outer driver also waited for qualification. There are no rejected tool
requests in these five roles. The one failed calculation remains distinct from
the later successful revision. Original bytes and a linked evidence view stay
in local work storage; credentials and runtime configuration are not published.

## Closeout reflection and next scientific unit

The implemented generality is the ability to choose questions, use established
libraries, retain and revise programs, and obtain scoped criticism before or
after a microscopic proposal. It is not a claim that one finite kernel solves
all symbolic mathematics. Actual research demonstrates consequential program
revision and correction of a construction claim's authority. It has not yet
demonstrated a new microscopic model, autonomous discovery of the recalled TY
framework, or a general construction tool. The repeated restricted decoders
are research friction; the successful library-based repair does not yet
justify a second CAS or a new mandatory role.

No further symbolic platform is needed for this closeout. Publish the reviewed
baseline with original author history, then run P1-1 → P1-3 → P1-2 from the
retained evidence, focusing on microscopic construction or a decisive
correspondence obstacle. At the P1-4 boundary, judge changed physical content,
actual method use, failures and complete role cost. Another auxiliary category
calculation or a larger archive alone is insufficient progress. The numerical
and theory receiving results remain separate from this construction result.
