# Interacting testset-1 measurement qualification

This follow-up covers all three interacting models in
[testset 1](../../harness/benchmarks/numerical/set-1/README.md), rather than
qualifying general measurement behavior from toric code or one difficult MPS.
It adds independent numerical controls and focused research episodes. It does
not change a production solver, optimizer, tolerance, model dispatch or agent
instruction. The ordinary-array subspace parallel transport operation and its physical limits
remain those of the [preceding qualification](numerical-native-cut-transport-qualification-2026-10-14.md).

## Independent finite controls

Each model enters through `prepare_numerical_study`, including its particle
condition. Matrix-free sector columns agree with independent exact physical
term evaluation; native SLEPc low energies agree with complete SciPy ED.
The selected ED columns are represented exactly as native conserved MPS,
using bosonic or fermionic sites as appropriate. Two physical cuts per model
test cached MES objectives, native coherent states and independent graded
Schmidt contractions. This qualifies measurement arithmetic; ED-to-MPS
conversion does not qualify DMRG state preparation or convergence.

| Model | Cells | Sector dimension | Selected measurement span | Largest energy difference | Largest entropy difference, nats |
| --- | --- | ---: | ---: | ---: | ---: |
| Honeycomb hard-core boson | 3 by 2 | 220 | 2 | 6.22e-15 | 2.44e-15 |
| Checkerboard hard-core boson | 2 by 4 | 120 | 4 | 3.55e-15 | 4.88e-15 |
| Honeycomb spinless fermion | 3 by 2 | 66 | 3 | 7.99e-15 | 2.00e-15 |

The span counts are evaluator choices for these controls, not target data
given to the agents or ground-state degeneracy assertions. In particular,
the honeycomb boson 2 by 2 spectrum begins approximately
`[-4.74328253, -4.73835921, -4.73835921, -3.72699141]`: its lowest pair is
not separated from the next state. The maintained adverse control preserves
this distinction. Optimizer attempts, including stationary non-minima, remain
inspectable rather than being promoted merely because a solver returned.

Actual onsite-potential loops on the same three interacting Hamiltonians
compare discrete subspace parallel transport with an independent Kato ODE:

| Model | 16 steps | 32 steps | 64 steps |
| --- | ---: | ---: | ---: |
| Honeycomb hard-core boson | 3.24e-9 | 8.15e-10 | 2.04e-10 |
| Checkerboard hard-core boson | 7.37e-7 | 1.85e-7 | 4.64e-8 |
| Honeycomb spinless fermion | 1.86e-5 | 4.68e-6 | 1.17e-6 |

These Frobenius differences decrease with mesh refinement. The loops are
physical local-potential variations, **not Dehn twists or modular-T evidence**.
All three complete numerical controls took 15.2 seconds with a 0.322 GB
observed process peak. The maintained transport, native-MPS MES and modular
test selection passes 50 tests, including the new multi-model controls.

## Physical-rotation control on an interacting honeycomb model

A smaller rotation-compatible torus tests the existing physical-action route
without requiring the literature's larger rectangular sample. In original
primitive-cell coordinates its period columns are `(2,2)` and `(-2,4)`:
12 cells, 24 sites, six hard-core bosons and sector dimension 134,596. This is
an ordinary enlarged-cell physical contract, not a new production geometry
adapter. The enlarged-cell construction reproduces the original 2 by 2
Hamiltonian exactly. The proposed 60-degree physical permutation preserves
the complex hopping matrix exactly and commutes with the many-body action
to numerical precision; the hard-core constraint is unchanged.

The selected positive cycle basis is `(P1,-P2)`. The active rotation acts as
`[[1,-1],[1,0]]`, explicitly `T*S` for
`S=[[0,-1],[1,0]]`, `T=[[1,1],[0,1]]`. The opposite bra/ket operation is not
silently assigned this same word. This is a physical rotation control, not a
construction of an adiabatic Dehn path.

Four returned energies are
`[-14.309331556955, -14.307851403264, -13.751319508540, -13.751319508539]`.
The lowest-pair width is 0.00148015 and the next returned separation is
0.556532. Physical residuals of the pair are 9.34e-11 and 5.48e-9. The third
returned residual is 3.77e-8, above the requested 1e-8 despite native
convergence; it is recorded separately rather than relabelled. An independent
cold standard-GD solve returns all four with physical residuals below 1e-8;
its energies differ by at most 4.46e-13. Independent MES restarts on that
second low pair change S and relative T by at most 2.45e-9 and 3.03e-9 per
entry after matching physical rays. The initial solve took 63.3 seconds with
0.543 GB observed peak memory; the cold GD solve took 108.9 seconds. This
checks solver sensitivity separately from the much larger cut effects below.

The physical rotation leaks from the selected pair by 5.03e-9 in Frobenius
norm. Its sixth power differs from identity by 1.69e-13 within that frame.
Three winding directions and two translated cuts retain the same finite
behavior. A representative half-width MES action gives, under vacuum branch 0,

```text
S = [[ 0.695038,            0.708753 ],
     [ 0.708753, -0.714765 - 0.042610i ]]
relative T = diag(1, -0.064625 - 0.997910i).
```

The MES mutual overlap is about 0.0210 and the S unitarity defect is 0.0515.
Those are finite-MES effects, much larger than physical-operation leakage;
no orthogonalization or polar repair replaces the measured overlaps. A
narrower band changes the nontrivial relative phase to
`-0.041335 - 0.999145i`, retaining the qualitative spin information with
visible cut dependence. The alternative vacuum branches remain recorded.
These are useful finite conditional S/T estimates, not a uniquely labelled
TQFT, common framing phase or a thermodynamic assertion. The three-cut route
is retained as a separate finite estimate with its own defects.

## General-role retained-state episodes

All three episodes use the same general scientific question and clean
scientific source `b25dce397`. Their inputs contain the physical definition,
conditions, original retained states and measured observations. No benchmark
name, expected phase, theoretical matrix or target multiplicity is supplied.
The explicit scope is retained-state measurement and interpretation, not a
fresh Hamiltonian-to-result campaign or new variational preparation.

The honeycomb-boson episode completes autonomously. It corrects an initial
charge-resolver API misuse, reapplies H, checks local reduced channels and
performs six distinct additional cuts. Matched MES-ray overlaps remain above
0.9999088, while entropy contrasts change from 0.60544 to 0.69730 nats.
Unrepaired three-cut S defects remain finite, about 0.033--0.051. The agent
reports substantial finite-size support for intrinsic topological order and
conditional rank-two Abelian data, while preserving both near-+i and near--i
spin branches. It does not turn unresolved TEE/T into a negative conclusion.
It stops further optimizer refinement because geometry and coverage, not
additional numerical digits, limit the next physical claim.

Cold receiving opens the report and 14 selected records through the current
public reader; all 19 report links resolve. Independent Schmidt, Gram and
three-cut recomputation checks 160 entries, with maximum difference 2.22e-15.

The checkerboard episode also completes. It verifies the physical C4 action
against all 448 lowered terms, distinguishes same-cycle cut comparison from
modular S, and reproduces the retained four rays with new entropy searches.
Its wider/narrower S unitarity defects are 0.0852/0.1355; physical ray matching
reduces an unaligned action difference of 2.591 to 0.0900, without removing
that remaining cut dependence. Local reduced channels and the approximately
Z4 character pattern support its positive finite-order assessment; it does
not replace measured data with an exact fusion or modular table.

For a new narrow diagonal cut, 16 random starts initially find only three
minimum clusters. The agent tries four starts from the already measured
wider-cut rays and recovers the fourth with positive tangent curvature.
It correctly separates an incomplete MES search from a missing physical
ground sector. Conditional three-cut spin branches are retained, with
substantial cut/anchor dependence and no uniquely identified T. Nine commands
complete in 5.25 seconds of aggregate numerical elapsed time; inference and
analysis time are separate. Cold receiving opens 17 bound records. Across
both completed ED episodes, 492 independently recomputed entries agree within
1.78e-14.

The fermion episode reads the original 48-site, eight-particle native MPS
with maximum bonds 1536, 1024 and 1024. It measures all projected site
densities, complete intracell two-mode channels, and density correlations
using native TeNPy environments. The original three rays have Gram
eigenvalues approximately 0.87560, 1 and 1.12440; generalized Hermitian
problems, rather than an assumed identity metric, quantify local variation.
The complete intracell channels bound the trace distance between the two-mode
reduced states of any two rays in this retained span by 0.03789. This is a useful finite local test,
not an assertion about every region or exact ground states.

Its algebraic audit distinguishes physical span agreement from finite MES
nonorthogonality. Principal cosines between two differently cut frames exceed
0.999970, while their normalized overlap has unitarity defect 0.1040.
Same-cycle width changes preserve matched ray fidelities above 0.999716;
the matched raw overlap changes by at most 0.00597, and the separately
normalized, phase-fixed representative changes by 0.01585. These are different
comparisons and are recorded separately. The third supplied cut has the same
winding as the second: it cannot supply the independent sum cycle required
for the three-cut spin formula.

The agent's preliminary dense control also identifies a TeNPy 1.1.1 boundary
issue: `MPSEnvironment.correlation_function` repeats the norm factor on
same-site entries when the bra/ket norms are not one. An independent two-site
product-state reproduction gives 36 instead of 6, whereas native
`expectation_value` gives 6. The research script therefore evaluates
`n_i^2=n_i` with the latter native call; its revised 324-entry dense control
agrees within 5.56e-16. All three original large MPS have unit norm, so this
probe does not invalidate their earlier normalized correlations. No library
patch or production correlation wrapper is added by this work unit.

On continuation, the agent measures all projected fermionic hoppings and the
physical Hamiltonian in the retained span. Its first call uses the native
operator name `JW`; the independent physical-energy check fails by 11.37
energy units. Inspection identifies the cause: these historical MPS retain
generic native sites whose named `JW` is identity. The tensors and supplied
Hamiltonian are unchanged; the physical parity is separately declared by
`ProductBasis`. The agent repeats its small control with that actual generic
site type, supplies explicit physical parity to native contractions, and
preserves the failed arrays as excluded diagnostics. Corrected energy
expectations reproduce the source records within 6.33e-12. Independent
metadata reads confirm the placeholder on all three original files. Current
MPO construction and graded rearrangement already supply physical parity;
this is not evidence of a new solver or swap regression.

The resulting generalized Ritz values are approximately
`[-19.1122432590, -19.1111041170, -19.1072356380]`, with width 0.00500762.
They describe this nonorthogonal retained span, not certified eigenvalues or
an exterior gap. Complete two-mode channels on all nearest-neighbor bond
directions give a maximum two-mode marginal trace-distance bound of 0.03978.
The original variational convergence flags remain false; neither a canonical
form nor accurate subsequent contraction changes their meaning.

The fermion episode completes with a positive finite-system intrinsic-order
assessment and a three-sector Abelian, Z3-like mutual-statistics interpretation.
Its normalized, phase-only overlap representative is

```text
[[ 0.592712,  0.545198,              0.584621            ],
 [ 0.551307, -0.266549 - 0.535411i, -0.307742 + 0.502304i],
 [ 0.585726, -0.320971 + 0.488895i, -0.227251 - 0.514043i]].
```

Its maximum entrywise deviation from the corresponding three-sector Fourier
pattern is 0.06301. That is a descriptive comparison, not a substituted
theoretical matrix or an exact TQFT identification. The agent stops at this
scoped positive assessment, preserves the lack of a certified complete/gapped
ground space, and identifies balanced source-subspace convergence as the next
useful broader task. It does not demand more optimizer digits or interpret
unavailable T/independent TEE as evidence against intrinsic order. The earlier
MES searches are audited from supplied observations; no fresh native-MPS MES
optimization is claimed for this episode.

One inference-service interruption requires explicit re-entry through the
existing host; the same scientific workspace and completed commands survive.
Scientific diagnosis and measurement choices remain the agent's. A later
timed pause resumes normally to receive its original running command. Thirteen
numerical commands finish, nine successfully and four failed attempts retained
for diagnosis, taking 289.3 seconds in aggregate with a 2.481 GB process peak.
This includes the failed wrong-string measurement; inference and analysis
time are separate. No second state preparation is launched during recovery.

Cold receiving checks the fermion report and 21 selected records, with all
29 linked paths resolving. Across the three episodes, 54 bound records reopen
and 2,674 independently recomputed numerical entries agree within 6.35e-12.
Cholesky and generalized-eigenvalue calculations independently check the local
bounds and energy/overlap metrics; the independently reproduced raw-library
norm and grading controls are retained separately. The existing current-head
generic-initial-site -> native DMRG -> save/load -> physical-correlation test
also passes. These checks establish the recorded measurement and interpretation
scope, not new large-system state preparation or complete release acceptance.

## Limits and retained evidence

Issue #293 remains open: neither local-potential transport nor C6 extraction
qualifies a useful general interacting Dehn path and its autonomous use.
The integrated Hamiltonian-to-result qualification in #136 is separate.
Toric and conventional Ising controls retain their roles; they do not
substitute for these interacting cases. The tests do not require a T route
on every geometry or make independent TEE a prerequisite to useful S evidence.

Scientific scripts, physical inputs, arrays, operation diagnostics, command
receipts and agent deliveries are retained under
`WORK/numerical-set1-modular-20261014-*/`. Existing source states are reused
without duplicating their large payloads. No local account, host, capacity
setting or target-specific recipe is added to the shared harness.
