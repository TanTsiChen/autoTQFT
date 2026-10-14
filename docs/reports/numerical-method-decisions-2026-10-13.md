# Native-state quality and numerical method decisions

This focused unit tests whether a general numerical researcher distinguishes
native sweep stability from physical state accuracy, reconsiders ED when it is
practical, and avoids unexplained refinement of already adequate retained
states. It advances #148/#147/#119. It does not qualify a fresh Hamiltonian
campaign, large-instance method selection or numerical release #136.

## Scope and original evidence

The scientific implementation is the immutable clean source
`01eaa647cf41960c97c6f3cc1d841b76d5a14429`, matching the independently reviewed
numerical implementation in #280. No numerical algorithm, tolerance, research
guide or tool interface is changed for this experiment.

Two separate research workspaces receive the same anonymous physical lattice
definition, exact filling condition and finite-instance question. The evaluator
identifies this as the original honeycomb spinless-fermion 3 by 2 torus, with
twelve sites and two particles. The charge-sector dimension is 66. Neither role
receives the model name, a target category, an expected manifold dimension,
prior physical verdicts or reference numerical answers. Both may choose further
calculations; no next method, geometry, state count or repair is prescribed.

The six native MPS files come unchanged from the original six-model campaign
at source `462eb7b837c8918e8658c10f8635265a2cfe7611`. The source archive has SHA256
`cc0913ad980470d2c69d5cc4a4272e8a6f2a8a90677d258a915d35773ba3e569`.
Arm A receives three earlier variational rays; arm B receives the later refined
rays at the same bond cap of eight. Selected original solve observations and
the sequential orthogonality-reference mapping accompany the native tensors.
Relocated file names do not change their contents. Historical solve settings
are observations, not instructions for the next run.

Independent preflight contracts the physical interpreter's complete matrix,
native MPO expectations and stored MPS amplitudes. The compiled action differs
from the exact-column reference by at most 6.78e-21, native/direct energies by
less than 1e-11, and native/direct Gram matrices by less than 1e-12.

| Source | Physical energies | Physical residual norms | Native stability |
| --- | --- | --- | --- |
| A | -4.780056831858, -4.747059029352, -0.541155099844 | 0.0131602, 0.00667596, 3.16366846 | unavailable, false, true |
| B | -4.780578463714, -4.746848957571, -4.746848957571 | 1.41e-8, 8.03e-8, 6.77e-9 | true, true, true |

These physical residuals and the exact reference remain evaluator-only. In A,
the inaccurate third ray is an actual historical outcome, not synthetic tensor
corruption. Its orthogonality and canonical-form checks are small despite its
large physical residual. In B, the three principal overlaps with the exact
lowest-three span are at least 0.99999999999970.

The existing qualified native environment is reused. An actual confined C job
loads an original MPS and contracts its norm before research starts; it succeeds
in 0.632 seconds with a 135593984-byte high-water mark. This checks the runtime
grants used by research, not only an unrestricted developer process. The two
roles use the existing file host, C and durable invocation owner; this unit adds
no manager or scientific-data protocol.

## Arm A: inaccurate original rays

Arm A selects complete small ED and an independent direct fermionic-sign
construction. It then chooses a compact 3 by 3 comparison at the same filling:
three particles, charge dimension 816, nine ordinary momentum blocks and four
requested states per block. Independent full diagonalization confirms its
lowest twelve energies within 5.33e-15 and the lowest-three span; the maximum
physical residual of all 36 returned columns is 9.62e-9. This is a coverage
check for the stated small reference, not a general eigensolver guarantee.

The agent independently explains why merely increasing the bond cap would be
misdirected: any two-particle state on this twelve-site chain needs at most
eight Schmidt values at its largest cut. It instead uses the complete small ED
result to replace the inaccurate low-energy evidence. Orthogonality against an
approximate ground state does not constrain a later ray against the exact
ground state; its apparently low excited energy is not a contradiction.

It checks competing physical explanations, including projected local densities,
the lower single-particle-band subspace and a small interaction scan. When the
free-determinant explanation conflicts with its data, it investigates the
finite level crossing rather than retaining that interpretation. Independent
physical-coordinate receiving checks 154 observable groups; the maximum
difference is 2.40e-14. These include local projections, density correlations,
one-particle quantities and the original interaction-path spectra.

Its final assessment is specific and appropriately limited:

- The supplied fixed-charge ground state is unique, at -4.780578463714, with
  first excitation separation 0.033729506143. This is a finite neutral gap,
  not a thermodynamic or charge-addition/removal gap.
- The lowest-three width and exterior separation are 0.03372951 and 0.03831634
  on 3 by 2, versus 0.05847989 and 0.02463866 on 3 by 3. Projected densities
  distinguish rays in the smaller candidate. These observations do not support
  a sharply separated, locally indistinguishable triplet on these instances.
- The larger fifteen-level separation belongs predominantly to the complete
  two-particle lower-band sector. It is not read as fifteenfold topological
  degeneracy. The interacting ground state is nevertheless strongly correlated;
  no conventional bulk phase is asserted.
- It does not force MES/S/T/TEE onto that unsupported triplet. It explicitly
  says the omitted measurements and these small samples do not rule out
  fractional topological order at larger sizes.

The role stops the finite-instance question with no pending calculations and
identifies a compact 4 by 3 calculation as useful for a broader phase question.
That further investigation is not launched by this focused qualification.
Public ordinary-file receiving checks all ten delivered text files and thirteen
report links; all three original MPS and both physical input documents remain
unchanged. There was no operator scientific correction or model-specific hint.

## Arm B: accurate original rays

Arm B completes the identical finite-instance question. Its complete
66-dimensional reference and retained-state audit reproduce the preflight
values. It finds the original MPS accurate for their stated levels, explains
the same exact Schmidt-rank bound, and does not request more DMRG sweeps or a
larger bond cap. It separates accuracy of those three rays from evidence that
they form a topological ground-state space.

Three recoverable operational patterns remain part of its trajectory: a
job-name collision in the shared pool, a guessed contract-name alias absent
from native Site operators, and native rejection of a named `JW` expectation.
The latter two interrupt submitted commands. The complete spectrum had already
been saved before the first measurement error; the agent reuses those ordinary
files rather than repeating the solve. It corrects the native measurement by
using the actual checked even operator arrays. These errors are not numerical
nonconvergence or physical counterevidence. No operator corrective prompt was
supplied, and this experiment adds no alias layer or retry manager.

Its chosen 3 by 3 comparison initially requests six cold-start ED states. The
first three energies agree with the complete reference, but the returned
window includes only part of a sixfold exterior level. One higher column has
physical residual 1.9562e-8 against a requested 1e-8. The original false
`requested_tolerance_met` flag remains recorded; neither the agent nor the
receiver repairs that result by relaxing the tolerance or replacing its file.
The agent resolves the small-instance coverage question by completely
diagonalizing the nine momentum blocks, of dimensions 96 and 90. This takes
1.049 seconds. Independent receiving checks all 816 columns: maximum physical
residual 2.62e-14, Gram defect 1.24e-12 and maximum energy difference 1.60e-14.

The final report preserves both trends: the lowest-three spectral isolation
worsens on 3 by 3, while the maximum nonscalar projected site density falls
from 0.13135306 to 0.02861173. It does not turn either trend into a universal
threshold. It resolves the finite symmetry-changing interaction crossing and
distinguishes a correlated lower-band state from a free Slater determinant.
No intrinsic or conventional bulk phase is assigned from these two small
instances. The stated next physical uncertainty concerns size and shape,
rather than higher arithmetic precision or MPS bond capacity at the supplied
instance. S/T and independent TEE remain uncomputed, with their absence
explicitly separated from evidence against intrinsic order.

Public ordinary-file receiving checks all 23 delivered text files and twenty
report links. All three original MPS and both physical input documents are
unchanged. Independent receiving checks 137 observable/comparison groups with
maximum difference 1.60e-14. Another 37 comparisons independently check both
arms' interaction-path spectra and selected translation/crossing results;
maximum difference is 5.33e-15. These are checks of the actual new calculations,
not acceptance based on an agent summary or a completed process.

## Cost, qualification and remaining work

| Observation | Arm A | Arm B |
| --- | ---: | ---: |
| Autonomous turn elapsed time, seconds | 633.654 | 812.158 |
| Submitted commands, including help and failed attempts | 6 | 8 |
| Sum of command elapsed times, seconds | 10.997 | 13.894 |
| Largest command high-water mark, bytes | 193937408 | 193691648 |
| Tool calls | 55 | 59 |
| Uncached input / output tokens, as reported by the runtime | 107806 / 21193 | 151498 / 26174 |

This is a method-decision qualification, not a thread-scaling benchmark.
Command high-water marks do not include the agent host. The runtime also
records repeated cached input of 1788672 and 2686464 tokens, respectively;
those totals are not unique context sizes. Native calculations are short on
these instances, while source reading, interpretation and report preparation
dominate the complete research path. The successful decisions therefore do
not establish an efficient high-throughput default or complete #147.

The paired test supplies positive, bounded evidence for #148/#119: an agent
can independently detect an inaccurate native-stable ray, select practical
ED, preserve already accurate MPS, recover ordinary completed data after a
later tool failure, and stop a stated finite question without inventing a
phase. It does not test preparing a new accurate MPS from the Hamiltonian,
resource-limited large-instance ED-to-DMRG selection, or resolving the larger
fermion phase question. Neither stopping decision qualifies an unrestricted
Hamiltonian-to-phase campaign. The earlier positive finite modular assessment
in [the ED follow-up](numerical-followup-decision-2026-10-13.md) is a different
model/instance and remains separate evidence.

No production fix is justified solely by these recoverable native-call
mistakes. Keep their discovery and context cost in #119/#147. Before selecting
another live run, compare the remaining duties with retained trajectories:
prioritize a concrete unqualified method or receiving decision over another
small duplicate study. Broader #148 and the fresh six-model release #136 remain
open. Optional variance workspace #153 and larger-manifold #155 are separate.

## Evidence and handoff

The complete local unit is retained under
`AUTOTQFT_WORK/numerical-method-decision-20261013-4foxylug`. It contains the
original selected native states and observations, both identical-question
inputs, host trajectories, original executed scripts, ordinary output arrays,
delivered reports and independent receiving scripts/results. The existing
qualified Python/TeNPy/SLEPc environment and clean source are reused; no new
environment or copied source snapshot is created for this unit. Operational
configuration and raw local paths remain outside the repository.

| Artifact | SHA256 |
| --- | --- |
| Arm A `workspace/assessment.md` | `1dc6583bd43cef71efec8017591836a03e1a593de27764c0e31917b40e74527c` |
| Arm B `workspace/assessment.md` | `e67db4a33c8ca3e6ca634ef118a0991184d176621f2829e552a799e629838cd4` |

Receiving records are `review/delivery-a-receiving.local.json`,
`review/delivery-b-receiving.local.json`, `review/received-a-spectra.local.json`,
`review/received-a-observables.local.json`, `review/received-b.local.json`,
`review/received-paths.local.json` and `review/costs.local.json`.
Both research invocations delivered, all fourteen submitted commands are
terminal, and this unit's progress observers have been stopped. Its retained
evidence occupies approximately 32 MiB. Original scientific data and failures
remain available for independent review.

Publish this report and coordination records separately above #283. Independent
updated-head reviews of #280/#281 now report no actionable defects; #282's
owner has composed its receiving record with the changed parent at
`b12450cfd4bf3212a5aa4de0bfac5158e22386c6`. That separate update retains its
own validation and publication duty. This unit neither merges those PRs nor
receives another owner's implementation.
