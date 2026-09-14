# Finite construction checks and retained-study feedback

This work receives the two original honeycomb construction requests retained
in the [hypothesis-research increment](hypothesis-informed-research-2026-09-13.md)
and connects the newer [numerical analysis](numerical-blind-policy-receiving-2026-09-13.md)
to comparison and lattice proposer feedback. Current work order belongs in
the [roadmap](../ROADMAP.md#continuing-construction-and-supporting-work).

## Subject and execution boundary

The physical source and `lattice-model@v2` remain unchanged. On each declared
finite honeycomb quotient the microscopic Hilbert space is the full tensor
product of two ordinary qubits per cell. The selected physical point has
`Jz=1`, `Jx=Jy=1/4`, and `hz=1/262144`. Its previously computed numerical states
and measurements are immutable inputs, not recomputed reference answers.

The construction requests concern the formal finite-volume path

```text
H(lambda) = H0 + lambda V + lambda^4 F
H0 = -Jz sum Z_A(r) Z_B(r)
V  = -jx sum X_A(r) X_B(r-u) - jy sum Y_A(r) Y_B(r-v)
F  = -f sum [Z_A(r) + Z_B(r)]
```

Here the aligned-dimer projector is auxiliary. It is neither an imposed
physical constraint nor the projector onto a measured finite band. The path
matches the selected point at `lambda=1/4`, `jx=jy=Jz=1`, `f=1/1024`.
Changing the expansion path is not a new physical numerical study.

The original request checks and comparison run on qualified frozen `c7706ff2`;
the latest feedback and its continuation use `149aca47`. All use
`gpt-6-astra/max` through the existing isolated launcher. Numerical research
and comparison retain their
original input exposure. All work uses fresh persistent output roots and
visible compute/progress windows. No new solver, scheduler, physical contract
or mandatory verification stage is introduced. The next PR remains a separate
decision, provisionally coordinated with numerical ED release readiness.

## Independent mathematical receiving

The main workflow independently assembled full physical XX/YY sparse matrices,
diagonal H0, the aligned-dimer embedding and the full H0 resolvent. Sparse
matrix products sum physical-state amplitudes before projection. They do not
execute either original author's program, enumerate its ordered Pauli words,
or use its effective-word projection rule.

Exact integer common denominators represent all rational entries; an explicit
absolute bound prevents integer overflow. Physical assembly is also compared
with independently constructed Kronecker matrices. There is no eigensolver
or reduced-precision approximation. An initial diagonal-constructor dtype
failure is retained; explicit integer dtype repairs it before the successful
qualification. The complete corrected calculation takes 6.183 seconds and
peaks below 280 MB resident memory.

| Finite geometry | Physical dimension | Auxiliary dimension | Independently checked |
| --- | ---: | ---: | --- |
| Periodic 2x4 | 65,536 | 256 | Every order-two, order-three and order-four coupling coefficient; irreducible/folded parts; complete compact quartic expression; row restriction and direct field |
| Periodic 2x3 | 4,096 | 64 | All coefficients through fourth order; cubic row sign and scalar quartic row restriction |
| Periodic 3x3 | 262,144 | 512 | All coefficients through fourth order; opposite signed cubic windings, quartic face expression and all cubic characters |
| 2x4 open in the first coordinate | 65,536 | 256 | All coefficients through fourth order; absence of second-order winding in the open coordinate |
| Periodic 2x2 | 256 | 16 | All coefficients through fourth order, retaining both short periodic directions |

All 60 homogeneous coefficient matrices agree exactly with the original
complete tables, including zero coupling monomials. Irreducible and folded
quartic matrices are checked separately. Both original requests agree on
their common equal-coupling 2x4 and 3x3 subjects. Independently transcribing
the written compact formulas also gives exact equality. Deliberately omitted
folded terms or mixed winding partners, an incorrect cubic winding sign and
deduplicated short-quotient bonds are detected.

Expanding the Feshbach equation through fourth order gives the metric
`I + lambda^2 A`, where `A=PVR^2VP`. Symmetric orthonormalization contributes
`-(AB+BA)/2`, with `B=PVRVP`. A single weak bond reaches states costing `4Jz`,
so `A=-B/(4Jz)`; this does not change the full unperturbed cluster gap of `2Jz`.
No extra within-P unitary is included in the comparison.

The exact row restrictions give a sixteen-dimensional second-order minimum
on 2x4 and an eight-dimensional leading quartic minimum. The 2x3 cubic row
minimum has dimension four. Bare single-dimer compression remains nonscalar.
On 3x3, all 512 X-product characters give cubic coefficient energies
`-3/2, 0, 3/2` with multiplicities `96, 320, 96`. The direct field has zero
row compression at the stated order. None of these formal spaces is
identified with a measured three- or eighteen-state physical band.

The product-projection identity
`PDEP = (PDP)(PEP) + PD(1-P)EP` is checked with an adverse finite example:
both single compressions vanish while the full product is nonzero. The
complement of a measured band is distinct from the broken-dimer complement
used in the perturbation expansion.

## Actual check production and feedback

Both original check/feedback requests complete in 4,200.403 seconds. The first check role
completed after 2,144.246 seconds. It constructed a Bloch sparse computational-basis recurrence
with Gram-metric orthonormalization and retained explicit positive/adverse
controls. Main-workflow receiving matches 83 of its completed coefficient
matrices, comprising 7,258,880 entries, against the independent physical-matrix
calculation. This includes changed `Jz`, relabelled sites, short-bond deletion
and the selected geometry transfers. Receiving also checks the final report's
fourteen scoped subject claims and ten positive/adverse controls, preserving
four explicit unsupported or unchecked questions. The 2x3 cubic coefficient
commutes with every second-order row stabilizer, excluding a missing
cubic-mediated fourth-order row correction. The original checker qualification
label is unchanged; these findings qualify its stated finite subjects, not a
general generated tool. Its lattice proposer response completes after 552.287
seconds, retains the checked finite principle and explicitly pauses research
on the unchanged candidate. It does not revise the Hamiltonian or numerical
conclusions. The second original check completes after 1,006.564 seconds.
Its Gram-based calculation matches sixteen independently received matrices,
comprising 2,621,440 entries, on periodic 2x4 and 3x3. Receiving covers its
seventeen subject claims, twelve positive/adverse controls and explicit
qualification diagnostic. Twelve subject claims pass; three remain unchecked,
one unsupported and one unresolved. Its separate lattice feedback completes
after 496.482 seconds, retains the finite claims and explicitly pauses without
changing the candidate or requesting another study. It responds to all thirty
check entries while preserving every adverse control and missing claim.
Public reopening of both feedback runs takes 0.220 seconds; all 567 original
JSON files remain unchanged. This closes P0-1's two requested finite subjects
and their feedback, not the separate latest-study continuation.

The latest frozen numerical study's separate comparison completed on its
original prepared input. It retains mixed, analysis-sensitive evidence,
multiple compatible hypotheses and insufficient data. Original-target tension
and a post-data finite flux-pattern account remain separate; the latter is
not identified as another TQFT. The construction results will join subsequent
lattice feedback through existing research/history writers. No new ED solve
is allocated. Latest lattice feedback completes after 912.722 seconds on
`149aca47`, with both original
requests' independent mathematical receiving, the first completed check and
feedback, and the original second request. The still-running second generated
check was explicitly excluded because it was unfinished when those inputs
were frozen. The completed mathematical checks allow this next stage to
proceed. The lattice proposer chooses further construction research, whose
independent check is now running. Actual continuation scope remains pending.

The private launch script's post-run equality assertion omitted the explicit
comparison role and failed after the actual role had successfully frozen its
report. Explicit-role reopening and complete input equality now pass. The
failed launch terminal and original completed report remain separate records;
the model was not rerun to repair this receiving-script error.

## Complete-spectrum comparison compatibility

The actual comparator exposed a shared-consumer defect: two older complete
dense catalogues retain every ordered prefix and their diagnostic error
margins, but predate `gap_assessment`. The adapter returned unresolved coverage
solely because that later field was absent. The original report noticed the
discrepancy and reasoned directly from the bound complete spectra.

`149aca47` extracts the existing numerical complete-spectrum interval arithmetic
into a public function in its existing owner. Comparison uses it only for the
known old dense format and checks the complete catalogue against its bound
summary. Current and historical single-run and size-study consumers supply
that original summary. The derived view retains all prefixes and references;
it does not supply an allocation policy, state-leakage tolerance or ground-state
count. Modern assessments are never replaced, and sector/geometry limitations
remain. No solver, schema or orchestration service is added.

All 92 affected handoff and spectral-window tests pass in 8.394 seconds,
including actual tiny dense records, missing/incorrect evidence, unchanged
inputs, unresolved precision and both comparison entry paths. Reopening the
actual original comparison and replaying its four deterministic quantity
requests uses no arrays or eigensolver. Two modern records remain byte-identical;
the two old dense records now expose their finite spectral intervals. All 150
original files remain unchanged. Six old-summary/policy combinations produce
byte-identical screening output before and after the arithmetic extraction.
The original actual assessment and these separately derived corrections will
both reach lattice feedback; there is no second agent assessment or additional
physical evidence. The DSH build and ordinary G0/G1 pass on clean frozen
`149aca47`; the gate takes 248.210 seconds. This is reader/development
qualification, not a phase or general research-yield result.

## Further lattice proposer research: equal count, different flux content

The latest lattice proposer autonomously chooses to resolve the odd-torus
coefficient algebra. Its retained program enumerates signed commuting Pauli
characters, relates bare physical plaquette words to the auxiliary operators,
and resolves fourth-order exchange inside the 96-dimensional cubic minimum.
It finds an eighteen-dimensional lowest coefficient space. This numerical
coincidence with the observed band does not establish their identification.

Main-workflow receiving uses the earlier independently assembled physical
coefficients, tensor Hadamard conjugation, and exact polynomial spectral
projectors on the 96-dimensional restriction. It does not rerun the lattice
proposer's signed-character enumeration or diagonalize a physical Hamiltonian.
The complete spectral decomposition has eigenvalues `-19/32`, `-11/32`,
`-3/32` and ranks 18, 36, 42. Literal six-spin actions independently check the
bare plaquette projection and all reported first, pair and triple moments.

The lowest quartic space has two negative plaquettes and mean `5/9` for each
plaquette word. Its triple moments are `(1/3, 1/3, -1/3, -1/3)`. The earlier
numerically motivated four-negative-plaquette patterns instead lie in the
middle quartic coefficient space. In particular, the previously measured
plus-diagonal triple is near `+1`, not `-1/3`. Full joint projectors confirm
zero intersection of these two bare pattern sets.

Within the fixed cubic minimum, the compressed field has exact norm `3/512`.
Its effect retains a quartic coefficient isolation estimate of `61/256` and
bounds the negative-plaquette expectation in the resulting lowest eighteen
states between 2 and `67/32`. These are finite coefficient-space estimates,
not microscopic gap or dressed-observable bounds at `lambda=1/4`.
The independent receiving takes 3.482 seconds and peaks below 93 MB.

The calculation strengthens the conclusion that a matching finite count alone
does not explain the observed band. Higher-order terms, observable dressing
and a controlled finite-point comparison remain missing. The lattice proposer
retains a revised principle and requests an independent check of the complete
source coefficients, flux calibration and new restricted algebra. The existing
driver executes that selected continuation; no target or alternative TQFT is
established.

## Input discovery limitation

Receiving the actual first latest-feedback trace distinguishes available
inputs from used evidence. The role performs 44 reads and opens the first
catalogue page only: 50 of 383 resources. It does not read the appended
independent finite-mathematics note or complete-spectrum reader correction,
whose manifest positions start at 154. Its original task brief names neither
supplement. The response consequently preserves the older report's narrower
checking scope and the original adapter limitation. The conditional new
calculation remains valid in its stated scope, but file delivery alone has
not closed this part of the feedback connection.

The next prepared brief needs explicit references to these supplemental
inputs, using the existing task contract. This should make relevant evidence
discoverable without prescribing a physical explanation or treating a receiving
note as phase authority. The active frozen continuation is unchanged. Exact
tool-access records do not establish internal understanding, and this one run
does not justify a new retrieval or evidence-management framework.

## Scientific limits and evidence

The finite coefficient equalities do not supply a controlled remainder at
`lambda=1/4`, dressed observables, physical low-band attribution, a uniform
bulk gap or TQFT identification. Failure of a sufficient perturbative norm
bound is not a physical refutation. Retaining more programs or obtaining a
successful role terminal does not establish autonomous construction yield.

The original source binding is
`3dabe04c963ab4e0365c5ec2b5aab0e2b55f743e8dfd51c0595437d806aa9a8d`;
the original model binding is
`b94d326193cea0e35e83681123ae26e2ceee1999b9d67d537fab075f062437a3`.
The retained work key is `fullchain-p0-construction-yggkictl`. It contains the
original request selections, immutable role artifacts, independent sources,
complete coefficient matrices, adverse controls and explicit failed attempts.
Machine-local authentication and launch settings are not publication data.
