# Blind numerical continuation and experiment memory, 2026-09-12

A real numerical role on receiving source `733f3097` continues the preceding
spin-1 study using its original frozen blind history. It receives no QuSpin
answers, desired multiplicities or specified follow-up recipe. Independent
assessment begins after its final analysis is frozen.

## Research decisions and finite results

The role investigates whether the earlier odd 3x3 periodic close pair persists
on even unfrustrated geometries. It chooses periodic 4x2 and 2x4 instances at
unchanged couplings. To obtain complete spectra within its memory allocation,
it independently selects both exact Rz(pi) product-charge sectors. After
inspecting the torus results, it opens the short direction of the 4x2 instance
to test the effect of removing doubled periodic bonds. These are six ordinary
dense-sector experiments, each with dimension 3,281 or 3,280.

Three `compare_sectors` calls account for both nonempty sectors and all 6,561
states of each physical Hamiltonian. Each result has a unique even-sector
ground level followed by an odd-sector doublet. The q=2 unrestricted prefix
cuts that doublet and has unresolved subspace precision despite complete
index coverage. The role preserves this distinction and all requested q=1..6
competitors; it does not use a gap-ratio threshold as a GSD rule.

| Geometry | Ground energy | First excitation gap | q=3 exterior gap |
| --- | ---: | ---: | ---: |
| Periodic 4x2 | -12.125414352 | 0.544587852 | 1.503811969 |
| Periodic 2x4 | -13.879328689 | 0.858263272 | 1.168601730 |
| Cylinder 4x2, periodic x | -9.822156874 | 0.470658100 | 1.293702593 |

The role explicitly distinguishes restricted-sector gaps from these global
gaps. Its six measurements include complete local-region transition algebras,
every site's Sz in the 4x2 excited doublet, and actual ordered magnetic
products in the three global ground states. It identifies locally measurable
quadrupolar transitions that diagonal reduced densities would miss. Summing
the measured Sz matrices resolves M=-1,+1 partners on the measured torus;
the role does not transfer that assignment to other doublets without testing.

The ground-state correlations show finite easy-plane antiferromagnetic
behavior and substantial geometry dependence. Length-two periodic bond
duplication, anisotropy, odd-cycle frustration and the absence of a cylinder
bulk interior remain explicit. The three same-volume geometries are not
fitted as a growing two-dimensional sequence. No TEE, MES, modular, bulk-gap
or phase conclusion is manufactured from those data.

These are useful decisions caused by earlier evidence. A single successful
continuation does not establish a general research success rate or justify
changing scientific criteria from model feedback alone.

## Independent assessment

Native QuSpin construction, explicit bond occurrences and the checked product
coordinate adapter supply an independent Hamiltonian. Complete standard real
Hermitian diagonalization supplies all reference columns in each parity block.
The physical construction is independent; the LAPACK backend is shared.

All **6/6 returns and 19,683 state columns** pass, as do all three complete
unions, all eighteen requested gap checks and all six measurements. Fixed
tolerances are energy 2e-10, subspace 1e-7 and cluster separation 2e-10;
measurement tolerance is 2e-10. Hamiltonian entries and ordered energies agree
exactly in the tested double representation. The largest subspace error is
1.36e-14, and the largest measurement error is 3.11e-15. All 148 original study
files remain unchanged. Reference work takes 14.41 seconds and peaks at 856 MB.

The role takes 982.15 seconds and makes 127 tool calls, including 77 reads.
It preserves an unregistered-resource lookup and a rejected smaller-memory
submission, then corrects both. There are no failed numerical solves in the
new complete-sector jobs; historical iterative failures remain in history.

## A resource defect found by the actual role

The original dense-sector plan inherits the research-wide 4 GiB ceiling in
its native solver options. Its estimated peak is about 2.306 GB, yet the role's
initial 3 GiB submission is refused because the immutable plan still specifies
4 GiB. That inherited ceiling prevents a reasonable smaller grant and can
exclude two otherwise feasible jobs from a 6 GiB pool.

Numerical source `17eb8742` adds optional `plan.memory_bytes` to the existing
planning operation. It freezes an experiment ceiling within the research
allocation, including for dense sectors. Inherited iterative defaults are
capped to it; an explicitly conflicting native memory request is refused.
The original study policy stays unchanged. No C scheduler or new management
module is introduced, and estimates remain distinct from runtime kill rules.
The progress projection also retains the existing `scipy_eigh` kernel label,
which had previously been dropped from those numerical events.

The reproducing persistent-C/reconnect control, 127 affected Python tests and
the actual scripted DSH sector-union control pass. The latter now supplies the
smaller plan budget through the real tool interface.

A subsequent real C control keeps the 4 GiB study ceiling and computes both
4x2 parity blocks with individual 3 GiB plans and grants in a 6 GiB/eight-thread
pool. Both four-thread jobs actually overlap. The complete batch, collection
and reopen take 5.71 seconds; the individual jobs take 3.49 and 3.52 seconds,
with sampled RSS peaks of 800 and 824 MB beneath their 2.306/2.304 GB upper
estimates. Every returned state still agrees with the independent references,
with maximum subspace error 1.30e-14. Original files, the two spectrum unions
and the research ceiling are unchanged. Allocation does not imply saturated
four-core utilization.

That control's copied driver initially expected four reopened unions from an
earlier two-boundary experiment. This experiment requested exactly two; both
were already retained and reopened. A separate corrected assessment verifies
the two requests and all numerical data without another solve. The original
failed harness report is unchanged; no numerical tolerance or scientific
denominator was altered.

Work key `numerical-ed-release-_jba1xca` retains the frozen role, all numerical
and reference arrays, requests, refusals, reviews and comparisons. The frozen
blind analysis hash is
`e9e21ee7f5b18e6f553ce6e4dc9aa50ece1d4aa5b1b730b4a224d3e1ec49960e`;
its independent reference driver hash is
`c77d901986ffb3c60282189069d998b34f0b4c99f8175094481978989d3ab97d`.

Next qualify larger genuinely two-dimensional ED and matched native costs,
continue fine-direction/reference precision work, and develop physical paths
beyond known rotations. The per-experiment memory increment still needs
receipt by the independently owned full-chain branch. These results do not
establish general numerical release or thermodynamic physics.
