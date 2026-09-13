# Perturbed entanglement and MES direction precision

Source `41bbd755` fixes an observed MES independence defect: inaccurate
approximations near one shallow minimum could be assembled into many formally
independent bases. The corrected method retains the finite optimization
results and checks direction precision before accepting a candidate basis.
Eight new physical perturbation cases, eight original topological controls,
sixty rotated-frame adversaries and the affected public consumers qualify this
increment. It does not complete thermodynamic TEE, general modular transport
or autonomous research qualification.

## Physical inputs and independent references

The external controls use the edge-spin Hamiltonian
`H = -sum(star X products) - sum(plaquette Z products) - hx sum(X) - hz sum(Z)`
on 2-by-2 and 2-by-3 tori. Both noncommuting fields are present at positive
coupling: `hx = 0, 1/20, 1/5, 4/5`, with `hz = 3 hx / 5` and both interaction
coefficients one. The geometry owns an axis-reversed chain order with reversed
edge-factor order. These are retained developer inputs; no construction helper
or expected answer enters the live numerical methods or proposer instructions.

This is the Hamiltonian convention in
[Vidal, Dusuel and Schmidt](https://arxiv.org/html/0807.0487#S2).
Their distinction between a finite torus pair excitation and a thermodynamic
single-quasiparticle gap matters when interpreting the zero-field gap. This
experiment does not reproduce their thermodynamic critical fields.

The ordinary adaptive CSR path receives initial/minimum/maximum counts
4/8/16, 240 iterations, basis limit 128, pair tolerance `1e-10`, subspace
tolerance `1e-7`, seed 98500 and a 2 GiB planning allocation. It returns 120
columns over the eight cases. All Hamiltonians and ED states are `float64`.

QuSpin independently constructs the Pauli Hamiltonians on every physical edge.
Every single-edge Z operator checks the physical coordinate permutation.
Complete real Hermitian EVD supplies all 17,408 reference levels and vectors;
complete residual and orthogonality audits accompany them. All 120 returned
columns pass the original complete-cluster/containment comparison at energy
tolerance `2e-9` and subspace tolerance `1e-7`. Maximum discrepancies are
`2.10e-13` in energy and `5.27e-9` in eigenspace. All 112 available gap intervals
contain the reference gaps, and unresolved degenerate cuts stay unsupported.

| hx | 2-by-2 first-four width / exterior gap | 2-by-3 first-four width / exterior gap |
| --- | ---: | ---: |
| 0 | 0 / 4 | 0 / 4 |
| 0.05 | 0.0106622 / 3.7175783 | 0.0102352 / 3.6613789 |
| 0.2 | 0.1782564 / 2.9108474 | 0.1730158 / 2.6050089 |
| 0.8 | 3.0329946 / 0.8197612 | 3.2995938 / unresolved zero gap |

The strong-field 2-by-3 q=4 cut is correctly unsupported. The positive q=4
gap on the smaller torus does not establish a common four-state manifold
across those geometries. A numerically isolated prefix and a physically useful
low-energy manifold are distinct questions.

## Entropy and minimum-search comparisons

Each actual retained four-column frame receives a recorded common complex
unitary rotation for finite-span measurement. These rotated vectors need not
be individual energy eigenstates when the levels split. Their q=4 spectral
evidence remains attached, including the unsupported strong-field cut.

Two thin-cylinder factor sets and one contractible edge each receive 48
independent native BFGS starts. An independent BFGS search evaluates QuSpin
Renyi-2 entropy directly, using numerical three-point derivatives and sixteen
starts for each cylinder. It shares neither the cached purity tensor nor the
analytic gradient. These finite searches do not certify global optimization.
The first two-start reference pilot misses a lower already observed minimum;
that failure survives before the full declared search is exercised.

Actual minimum entropies agree with direct QuSpin evaluation. Finite KP and
LW combinations on an explicit plaquette subdivision also agree, with maximum
discrepancy `6.36e-14`. These tiny regions do not satisfy the large-disk or
thick-annulus scale obligations, so thermodynamic gamma remains unset. Those
obligations follow the [KP construction](https://arxiv.org/abs/hep-th/0510092).
State and noncontractible-cut dependence is also essential to the
[MES method](https://arxiv.org/abs/1111.2342).

Both geometries retain four cylindrical minima at the three smaller fields.
The stronger field yields fewer than four discovered minima and no candidate
four-column MES basis. No expected count or matrix is inserted to repair this.

## Defect, correction and complete replay

At hx=0.05, the contractible-cut optimizer finds many nearby approximations
to a shallow minimum. On 2-by-2, accepted gradient norms range from `1.79e-10`
to `9.12e-9`, with tangent curvature about `8.56e-5`. Candidate-basis smallest
singular values are only `1.00e-8` to `1.61e-7`, below the implied direction
uncertainty. The old fixed rank test nevertheless emits 1,691 bases. The
2-by-3 control similarly emits 87,340 bases and a 259.9 MB measurement file.

The correction records a local gradient/positive-curvature direction estimate
with a binary64 gradient floor. Repeated samples retain the most accurately
localized representative. A candidate basis must have smallest singular value
above both the existing rank tolerance and twice the Frobenius aggregate of
its column-error estimates. This is conditional local precision evidence,
not a certified basin bound. It preserves genuinely nonorthogonal minima.

There is also a complete-set shortcut. If A contains all candidate columns
and B any selected q columns, `B B* <= A A*`, so `s_min(B) <= s_min(A)`.
The q smallest column-error estimates bound the most favorable subset error.
When even those bounds cannot resolve independence, every combination is
accounted for without enumerating its output. This imposes no combination cap.

Replaying all eight cases keeps the same archived frames, seeds, starts and
tolerances. All 1,152 original native attempt records are identical, field for
field; only the new precision information and basis assessment change. All
twelve previously available cylindrical bases survive. The two false-basis
controls return `unresolved_basis_direction_precision`, retaining all attempts
and complete rejected-combination accounting. Their output files become
42,996 and 54,833 bytes. All 152 original files remain unchanged.

Across the replay, direct QuSpin minimum-entropy discrepancy is at most
`1.70e-14`; best independently observed minimum entropy differs by at most
`7.11e-15`. The replay takes 10.91 seconds and peaks at 229 MB. The original
66.87-second experiment also includes ED and complete reference EVD, so those
two timings are not a before/after speed comparison.

## Other domains, consumers and retained evidence

All eight original topological controls pass again: seven finite local-space
encodings and the 3-by-3 spin-1/2 case of dimension 262,144. Original physical
inputs and state/reference arrays remain unchanged. Maximum entropy error is
`2.02e-12`, S error `1.34e-10` and T error `1.92e-10`. Contractible flat cuts
remain unresolved. These are the original supplied microscopic-action
conventions, not new perturbed-model or adiabatic modular results.

Sixty additional physical product-state controls vary the angle between
nearby minima, three independent complex frame rotations and real/imaginary
native errors. Every accurate nearby nonorthogonal pair survives; no
inaccurate copies of one ray become an independent basis. All 74 affected
kernel/public-consumer tests and ordinary G0/G1 pass. The numerical-study
skill now distinguishes additional basin searches from tighter optimization
on the same retained span; its validator passes.

Evidence roots are `perturbed-entropy-v4`, `mes-direction-replay-v1` and
`mes-direction-legacy-v1` in the external numerical-release work root, with
separate gap, native-attempt and sixty-case covariance audits. Launch manifests
bind frozen commits, drivers and original files. Earlier vector-reader,
undersampled-reference, region-order and JSON-boundary failures are retained.
Success and native/reference failure probes precede the main runs.

Shared receiving on frozen `d8ad76db` passes all 74 affected numerical tests,
all seven selected DSH numerical/persistent-experiment composition tests and
ordinary G0/G1. The nine other composition tests were outside this selected
run, not dependency failures. Existing full-chain lattice decision handling is
preserved; the numerical program and observation consumers match the producer.
Receiving logs are `mes-direction-receiving-focused-v1.log`,
`mes-direction-receiving-dsh.log` and `mes-direction-receiving-gates.log` in the
same external work root. Useful thicker-region TEE and broader physical
modular and research-yield qualification remain open.
