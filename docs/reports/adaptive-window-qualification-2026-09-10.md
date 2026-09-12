# Adaptive low-energy window qualification — 2026-09-10

## Proposition and scope

The numerical-methods worktree starts from merged PR #36, `c082fc8f`.
This work qualifies an adaptive finite-window policy on the retained F input
and on explicitly constructed complete spectra. Its question is whether a
returned candidate boundary has been adequately challenged for missing low
directions within the declared numerical allocation. It does not identify a
unique physical manifold, certify general lowest-index coverage, or supply a
blind finite-size/phase study. Full-chain owns those consumers and studies.

Persistent developer evidence is under
`autoTQFT-data/work/numerical-f-methods-n38bt2b3/`. Each C request freezes its
own source and inputs. Original D/F results, failed prototypes and completed
blind histories remain immutable. Source manifests and requests identify the
producing bytes; this report does not assign later edits to earlier results.

## Policy

A gap ratio is descriptive and cannot choose or close the adaptive window.
Every adjacent cut resolved relative to returned residuals, conversion error
and subtraction roundoff remains visible. Unresolved adjacent levels form a
resolution cluster. These clusters do not assert exact or physical degeneracy.
Eligibility additionally requires separation relative to residuals throughout
the prefix and its first exterior state. Accurate boundary vectors alone
cannot conceal a less accurate vector inside the proposed subspace.

The solver reaches the declared observation floor, then solves a larger window.
The previous whole subspace must persist; a boundary crossing a cluster extends
through it. Equal-dimensional subspace agreement and containment of an older
smaller frame are distinct comparisons. The enlarged boundary and its exterior
levels must reproduce across fresh starts. This prevents an early well-separated
singleton from terminating an otherwise unchecked low-energy search.

An independent complementary check addresses consistent omissions by those
starts. Eight complex Gaussian probes apply a Chebyshev polynomial of the
full complementary compression. They test a threshold without resolving each
external excitation. The [protocol](../design/first-round-numerical-protocol.md#adaptive-solver-and-candidate-evidence)
gives the construction, recurrence, probability assumptions, degree allocation,
coupling and finite-precision allowances. The ideal Gaussian/exact-arithmetic
union budget is `1e-12`; **the floating implementation does not have a certified
actual miss probability**. Negative or inconclusive evidence cannot become a
positive index claim. Probe columns never become archived eigenstates.

An applicable independent finite Pauli interval count plus a qualified stable
subspace can close its own interval. A count conflict overrides empirical
agreement. Elsewhere, only prefixes within the checked observation boundary
become eligible. Other cuts and the open upper edge remain recorded. The
output never selects a unique manifold dimension.

An allocation-limited exception is deliberately separate from early stopping.
After further growth fails, a stable prefix with the original expansion,
independent-start and exterior-state evidence can receive its own complementary
check. It remains a partial result with `whole_observation_window_checked:
false`. One fixed-operator polynomial norm event can be reassessed at smaller
eligible thresholds without another random draw; the archive binds those
observations to the original probe. Numerical failures cannot qualify this
reuse. This distinction is exercised by the real large-moderate case below.

## Adversaries and ordinary controls

| Construction | Failure mechanism challenged | Required behavior |
| --- | --- | --- |
| Twelve exact ground states, wider than the initial working block | Missing multiplicity despite small residuals | Grow, retain the full cluster and check an exterior boundary |
| Forty ground states beyond the requested cap | A truncated degenerate eigenspace masquerading as complete | Unresolved; no eligible candidate |
| Every unconstrained solve omits the same isolated ground state | Agreement of starts and expansions with the same systematic error | Independent probe finds an additional low direction |
| Seven returned members of an eightfold ground multiplet | Missing a direction exactly at the checked boundary | No positive complementary check |
| Nonuniform internal ladders and nested clusters | Largest-gap or fixed-ratio selection bias | Preserve competing cuts; changing the ratio does not change adaptive stopping |
| Complex rotations and small exterior gaps | Basis alignment or easy diagonal spectra hiding solver defects | Compare with full eigenvalues/subspaces, or retain unresolved evidence |
| Energy scaling and a very large scalar shift | Subtraction or tolerance artifacts manufacturing separation | Respect measured uncertainty; never promote an omitted-state frame |
| Failed later expansion, failed probe, unavailable memory, broken observer | Lost bindings or operational failure becoming evidence | Preserve the earlier frame; no false promotion or observer-dependent science |

The frozen 192-case complementary cohort uses six complete 128-dimensional
spectral families, 16 rotations/seeds each, and both retained and deliberately
omitted-low-state frames. Half also receive controlled subspace leakage.
Every recorded lower estimate is checked against the complete complementary
compression spectrum. There are zero false passes: 64 separated checks,
80 observed extra low directions and 48 unresolved checks. These frequencies
are properties of this selected cohort, not estimates of a universal miss rate.
The request is `nexec-b2e58fb6f951488fb5bb97301ce7337d`; elapsed time is 1.919 s.

## Fixed F input and cost

The physical input is the retained F model with its original parameters,
on 2×2 and 2×4 periodic instances. The 2×4 Hilbert dimension is 65,536.
The comparison fixes initial/minimum/maximum requested counts 4/8/32,
padding 8, two starts, tolerance `1e-8`, 200 native iterations and an 8 GiB,
one-thread C allocation. It is developer method qualification, not a new
blind scientific size selection.

| Frozen attempt | Four-stage result | Elapsed | Sampled peak RSS | Numerical outcome |
| --- | --- | ---: | ---: | --- |
| Merged baseline, `nexec-cd909d92e910425eb8d4caa578c38237` | Succeeded | 289.797 s | 1,172,553,728 B | 16 checked states; original candidate q=3 |
| First whole-window/native-complement prototype, `nexec-38de0330aead4892856a34d39ac31a90` | Failed during reopening | 1,237.972 s | 2,110,275,584 B | Exposed a stale retained-boundary binding after failed expansion; original failed archive retained |
| Revised native-complement prototype, `nexec-e6d0b4bb6bce485d8ddfe2b96078edcd` | Succeeded | 672.174 s | 2,262,794,240 B | 16 checked states; complement unresolved; failed expansions remain visible |
| Polynomial complementary check, `nexec-2bc747b2a75e428c9eedf85e866793ee` | Succeeded | 149.945 s | 1,151,238,144 B | 16 checked states; whole prefix 8 challenged; eligible competing cuts 3, 7, 8 |

The polynomial check completes at degree 272 in 9.769 s. The native
complement attempts struggled to converge a remote excited multiplet even
though its energies were far above the retained window. This is why the
threshold formulation matters. The roughly 1.93× complete-path improvement
over the merged baseline includes stronger exploration evidence, changed
fallback allocation and the matrix-free action improvement below. It is not
an isolated algorithm speedup or proof of a physical ground-state degeneracy.

Sixteen returned states and an eight-state checked observation prefix are
different claims. A physical interpretation involving all sixteen states
remains open: this run does not yet supply the requested exterior eigenstates
for that larger prefix. A study of it must request a larger window or qualify
additional exterior evidence. Neither the stopping status nor absence from
the eligible-prefix list refutes that interpretation.

The action groups qubit Pauli terms with the same bit permutation, summing
their diagonal signs before gathering the full vector block. General local
factors retain their existing action path. No physical term, sector, state or
Hamiltonian row is removed. On the same F inputs and 16 random columns,
five interleaved one-thread samples give median old/new action times:
2×2 0.000388/0.000175 s, 2×4 0.115960/0.039821 s, and
3×3 0.553303/0.191388 s. Maximum columnwise discrepancies are
`7.2e-15`, `3.6e-14` and `6.4e-14`; the small case also has an independent
dense-action comparison. `kernel-probe.json` binds both implementations.

The subsequent unchanged-input D/F regression completes all 34 declared
solve/reopen/independent-audit stages in 1,145.029 s, sampled peak RSS
2,388,918,272 B (`nexec-b750d6a07c374126bd0145a12f77bc18`). All seven original
physical D controls retain at least eight checked states. Tiny, weak,
rectangular and large-weak controls have applicable independent interval
counts; moderate and strong small controls expand to twelve states. The
one-iteration control retains zero states and the fixed difficult-start window
remains unresolved. The repeated F 2×4 solve takes 142.505 s and keeps the
same three eligible prefixes. Its 2×2 sixteen-state window matches a complete
NumPy spectrum with maximum energy error `3.56e-15`.

This regression exposed the conservative loss of a useful large-moderate
prefix: its eight-state frame passed, while the larger solve failed and the
whole-window check remained unresolved. The final allocation-limited policy
was then tested by a fresh production solve/reopen on precisely that input
(`nexec-d45ba490f75d40cfa0c5d92217fcded8`). It finishes in 277.026 s, sampled
peak RSS 2,397,700,096 B. The extra check uses degree 112 and 21.088 s. It
qualifies prefix 5 and the independently eligible smaller prefixes, including
4, while the whole observation window stays unchecked. Both physical and
eigenpair archive bytes equal the earlier eight-state result exactly; their
original independent action audit therefore still applies. Only the new
evidence and operational costs differ. `partial-boundary-equivalence.json`
binds this join. Across the D audits the independent-action discrepancy is at
most `3.57e-14`; complete small/rectangular energy comparisons differ by at
most `7.82e-14`.

## Integration and validation state

Scalar archive readers reconstruct the adaptive decisions and probability
allocation without importing the polynomial kernel or rerunning searches.
Historical archives retain their producing policy. Shared C progress includes
complementary degree movement; its costs stay separate from eigensolver
attempts. C inspection now reads the atomic driver state after its backend/log
observations, closing a reproduced submission-transition race.

The final ten affected suites pass 165 tests on a frozen source in 49.561 s
(`qualified-tests.log`).
The current public reopener checks 31 historical D/F archives in 3.629 s,
preserving every original summary and artifact byte with eigensolvers,
interval counting and the new spectral probe disabled. The C reader request
is `nexec-f47c8dc9c14b41a79cf7f6367c0ae8a3`.

The frozen ordinary G0/G1 gate passes in 292.67 s, maximum RSS 3,080,388,608 B,
zero swaps. Its source manifest is `gate-final-source.manifest.json`, digest
`d29b5102cfa14bfdee44e3ef5b3ea16f1ecc2df75040818491a281e99f003784`.
The first gate exposed a lexical email-pattern match in compact matrix-product
syntax; spacing that expression cleared the scan. Both gate attempts remain
retained. A later bounded overflow adversary adds finite-result checks to the
probe; the 35 selected guard/adaptive/archive tests pass, including serialization
of that numerical nonresult. This does not change the finite recorded checks.

The ordinary gate for the allocation-limited addition also passes, in
280.60 s with maximum RSS 3,133,243,392 B and zero swaps. Its source manifest is
`gate-qualified-source.manifest.json`, digest
`924deec7907be6a0f8955a38a610b9aa74e4a089fadcad32c5f941258d2bb2ae`.
Final review then adds the whole-prefix residual predicate described above.
All 63 selected adaptive/guard/archive/shared-consumer/Pauli tests pass in
14.131 s. An in-memory check of all twelve retained successful physical
frames leaves their candidate decisions unchanged; original archive bytes
are not rewritten (`prefix-residual-audit.json`). Structural, reference and
privacy checks cover the final files separately.

`handoff/numerical-source.patch` and `handoff/source.json` bind the final source
delivery against `c082fc8f`. A read-only apply check passes in the receiving
full-chain worktree at `77ea88fc`; no other worktree is modified. Documentation
and task events remain separately reviewable because the receiving session
owns its current status and ledger sequence. The selected numerical task is
complete locally; publication and receiving integration are separate actions.

General certified matrix-free index coverage, a justified F size/geometry
series, physical near-degeneracy interpretation and later DMRG/measurement
methods remain separate work. Difficult spectra may still consume the
declared allocation and remain unresolved.
